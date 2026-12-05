"""Builds the server pack for a dedicated server from the finished .mrpack, so the server gets exactly the release's
mods minus the client-only ones (the .mrpack marks them env.server "unsupported"; the CurseForge zip cannot).

    python Pack/tools/build_server_pack.py           build UsableModpack/<stem>-Server.zip
    python Pack/tools/build_server_pack.py --check   only list what would go in and what is missing

Input: UsableModpack/<stem>.mrpack (run build_packs.py first).
Each server jar is taken from a local copy whose sha1 matches the index (ModSource/run-pack, run-pack-server, the
Modrinth App profile of this version, read only); a jar with no local copy is downloaded from the pinned Modrinth URL
in the index into Pack/out/server-cache/ and checked against its sha512.
Output zip: mods/, config/, licenses/, the guides, SERVER-README.txt and client-only-mods.txt.
"""
import hashlib
import json
import os
import sys
import urllib.request
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_packs import FILE_STEM, MINECRAFT, NEOFORGE, PACK_NAME, PACK_VERSION, ROOT, USABLE  # noqa: E402

MRPACK = os.path.join(USABLE, f"{FILE_STEM}.mrpack")
OUT_ZIP = os.path.join(USABLE, f"{FILE_STEM}-Server.zip")
CACHE = os.path.join(ROOT, "Pack", "out", "server-cache")
LOCAL_DIRS = [
    os.path.join(ROOT, "ModSource", "run-pack", "mods"),
    os.path.join(ROOT, "ModSource", "run-pack-server", "mods"),
    os.path.expandvars(rf"%APPDATA%\ModrinthApp\profiles\{FILE_STEM}\mods"),
    CACHE,
]

README = f"""{PACK_NAME} {PACK_VERSION}: server files
=============================================

This zip holds the mods and configs for a dedicated server. The client-only mods are left out: a server that loads
one of them stops at start-up with an error such as
    NoClassDefFoundError: net/minecraft/client/KeyMapping$Category   (Zoomify)

1. The server needs Minecraft {MINECRAFT} with NeoForge {NEOFORGE}.
2. Stop the server. Delete the server's whole `mods` folder (an old one may still hold client-only jars).
3. Unzip this file into the server folder, so `mods/` and `config/` land next to the server jar. Let it overwrite.
4. Start the server.

Players join with the client pack of the same version (the .mrpack or the CurseForge zip).

A server installed from the CurseForge zip also starts: the pack's shonen-server-guard jar keeps the mods listed in
client-only-mods.txt from loading on a dedicated server. Deleting them from the server's `mods` folder does the same.
"""


def sha(path, algo):
    h = hashlib.new(algo)
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def find_local(name, sha1):
    for d in LOCAL_DIRS:
        p = os.path.join(d, name)
        if os.path.isfile(p) and sha(p, "sha1") == sha1:
            return p
    return None


def download(entry, name):
    os.makedirs(CACHE, exist_ok=True)
    dest = os.path.join(CACHE, name)
    url = entry["downloads"][0]
    req = urllib.request.Request(url, headers={"User-Agent": "shonen-awakening-server-pack-builder"})
    with urllib.request.urlopen(req, timeout=120) as r, open(dest + ".part", "wb") as f:
        f.write(r.read())
    if sha(dest + ".part", "sha512") != entry["hashes"]["sha512"]:
        os.remove(dest + ".part")
        raise SystemExit(f"{name}: downloaded file does not match the sha512 in the index ({url})")
    os.replace(dest + ".part", dest)
    return dest


def main():
    check = "--check" in sys.argv
    if not os.path.isfile(MRPACK):
        raise SystemExit(f"No {MRPACK}: run Pack/tools/build_packs.py first")
    src = zipfile.ZipFile(MRPACK)
    index = json.loads(src.read("modrinth.index.json"))

    server, client_only, missing = [], [], []
    for e in index["files"]:
        path = e["path"]
        if e.get("env", {}).get("server") == "unsupported":
            if path.startswith("mods/"):
                client_only.append(path[5:])
            continue
        name = path.split("/", 1)[1]
        local = find_local(name, e["hashes"]["sha1"])
        if local is None:
            missing.append((e, name))
        server.append((path, e, name, local))

    print(f"server files: {len(server)}  client-only mods left out: {len(client_only)}  "
          f"to download: {[n for _, n in missing]}")
    if check:
        return

    fetched = {name: download(e, name) for e, name in missing}
    os.makedirs(USABLE, exist_ok=True)
    tmp = OUT_ZIP + ".part"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as out:
        for path, e, name, local in server:
            out.write(local or fetched[name], path)
        for n in src.namelist():
            if n.startswith(("overrides/", "server-overrides/")) and not n.endswith("/"):
                rel = n.split("/", 1)[1]
                out.writestr(rel, src.read(n))
        out.writestr("SERVER-README.txt", README.replace("\n", "\r\n"))
        out.writestr("client-only-mods.txt", "\r\n".join(sorted(client_only, key=str.lower)) + "\r\n")
    os.replace(tmp, OUT_ZIP)
    with zipfile.ZipFile(OUT_ZIP) as z:
        mods = [n for n in z.namelist() if n.startswith("mods/")]
    print(f"wrote {OUT_ZIP}: {len(mods)} mods, {os.path.getsize(OUT_ZIP):,} bytes")


if __name__ == "__main__":
    main()
