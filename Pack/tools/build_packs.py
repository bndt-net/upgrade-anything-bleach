"""Builds the two shareable pack files for Upgrade Anything + Bleach: Soul Reaper.

    python Pack/tools/build_packs.py

Outputs (in Pack/out/):
  Upgrade-Anything-<version>-CurseForge.zip   CurseForge import (manifest + overrides)
  Upgrade-Anything-<version>.mrpack           Modrinth-format pack (Prism, Modrinth App, ATLauncher)

Inputs:
  - the CurseForge manifest of the released 2.4.1 pack (References/ModPacks), for the 13 project/file ids
  - the test instance's mods folder, for the Upgrade Arsenal jar and for hashing (read only)
  - Pack/tools/modrinth_lookup.json: download URL + hashes per jar (made by a Modrinth hash lookup)
  - UsableMod/bleachmod-*.jar: the mod built by `gradlew build`
  - Pack/overrides/: config files changed for this pack (copied over the base config)
"""
import glob
import hashlib
import json
import os
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
INSTANCE = os.path.expandvars(r"%USERPROFILE%\curseforge\minecraft\Instances\Upgrade Anything (PvP)")
BASE_ZIP = os.path.join(ROOT, "References", "ModPacks", "Upgrade-Anything-2.4.1-CurseForge (1).zip")
OUT = os.path.join(ROOT, "Pack", "out")
PACK_NAME = "Upgrade Anything"
PACK_VERSION = "2.4.1-pvp-bleach-0.1.0"
MINECRAFT = "26.3"
NEOFORGE = "26.3.0.118"
# Jars that are not fetched by id/URL and so travel inside the pack file.
BUNDLED_FROM_INSTANCE = ["upgradearsenal-1.4.1.jar"]


def overrides():
    """Relative path -> bytes for everything that goes under overrides/ in both formats."""
    files = {}
    base = zipfile.ZipFile(BASE_ZIP)
    for name in base.namelist():
        if name.startswith("overrides/config/") and not name.endswith("/"):
            files[name[len("overrides/"):]] = base.read(name)
    for jar in BUNDLED_FROM_INSTANCE:
        files["mods/" + jar] = open(os.path.join(INSTANCE, "mods", jar), "rb").read()
    mod_jars = glob.glob(os.path.join(ROOT, "UsableMod", "bleachmod-*.jar"))
    assert len(mod_jars) == 1, mod_jars
    files["mods/" + os.path.basename(mod_jars[0])] = open(mod_jars[0], "rb").read()
    extra = os.path.join(ROOT, "Pack", "overrides")
    for folder, _, names in os.walk(extra):
        for n in names:
            full = os.path.join(folder, n)
            files[os.path.relpath(full, extra).replace("\\", "/")] = open(full, "rb").read()
    return files


def write_zip(path, entries):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for name in sorted(entries):
            info = zipfile.ZipInfo(name, date_time=(2026, 12, 3, 0, 0, 0))
            jar = name.endswith(".jar")
            info.compress_type = zipfile.ZIP_STORED if jar else zipfile.ZIP_DEFLATED
            z.writestr(info, entries[name])


def curseforge(over):
    base = zipfile.ZipFile(BASE_ZIP)
    manifest = json.loads(base.read("manifest.json"))
    manifest["name"] = PACK_NAME
    manifest["version"] = PACK_VERSION
    entries = {"manifest.json": json.dumps(manifest, indent=2).encode(),
               "modlist.html": base.read("modlist.html")}
    for rel, data in over.items():
        entries["overrides/" + rel] = data
    path = os.path.join(OUT, f"Upgrade-Anything-{PACK_VERSION}-CurseForge.zip")
    write_zip(path, entries)
    return path, len(manifest["files"])


def modrinth(over):
    lookup = json.load(open(os.path.join(ROOT, "Pack", "tools", "modrinth_lookup.json")))
    files = []
    for jar, meta in sorted(lookup.items()):
        if jar in BUNDLED_FROM_INSTANCE:
            continue
        assert meta["url"], f"{jar} is not on Modrinth; add it to BUNDLED_FROM_INSTANCE"
        on_disk = open(os.path.join(INSTANCE, "mods", jar), "rb").read()
        assert hashlib.sha1(on_disk).hexdigest() == meta["sha1"], f"{jar} changed since the lookup"
        files.append({"path": "mods/" + jar, "hashes": {"sha1": meta["sha1"], "sha512": meta["sha512"]},
                      "env": {"client": "required", "server": "required"},
                      "downloads": [meta["url"]], "fileSize": meta["size"]})
    index = {"formatVersion": 1, "game": "minecraft", "versionId": PACK_VERSION, "name": PACK_NAME,
             "summary": "Upgrade Anything with Bleach: Soul Reaper",
             "files": files, "dependencies": {"minecraft": MINECRAFT, "neoforge": NEOFORGE}}
    entries = {"modrinth.index.json": json.dumps(index, indent=2).encode()}
    for rel, data in over.items():
        entries["overrides/" + rel] = data
    path = os.path.join(OUT, f"Upgrade-Anything-{PACK_VERSION}.mrpack")
    write_zip(path, entries)
    return path, len(files)


def main():
    os.makedirs(OUT, exist_ok=True)
    over = overrides()
    for path, count in (curseforge(over), modrinth(over)):
        print(f"{os.path.basename(path)}: {os.path.getsize(path) / 1048576:.1f} MB, {count} mods by reference, "
              f"{sum(1 for k in over if k.startswith('mods/'))} bundled, "
              f"{sum(1 for k in over if not k.startswith('mods/'))} other override files")
    for rel in sorted(over):
        print("  overrides/" + rel)


if __name__ == "__main__":
    main()
