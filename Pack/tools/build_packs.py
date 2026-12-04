"""Builds the two shareable pack files for Upgrade Anything 2.5.0 + Bleach: Soul Reaper (fallback builder; the
owner's other session ships the official pack files, see Pack/README.md).

    python Pack/tools/build_packs.py           build both files
    python Pack/tools/build_packs.py --check   only check that every input resolves (writes nothing)

Outputs (in Pack/out/):
  Upgrade-Anything-<version>-CurseForge.zip   CurseForge import (manifest + overrides)
  Upgrade-Anything-<version>.mrpack           Modrinth-format pack (Prism, Modrinth App, ATLauncher)

Inputs:
  - BASE_ZIP, the 2.5.0-preview CurseForge pack (References/ModPacks): manifest (13 project/file ids), modlist.html,
    its overrides/config files
  - the Upgrade Arsenal jar from ModSource/libs (bundled in both formats, never fetched): the bleach-patched build
    when it exists, else the 1.5.0 preview
  - Pack/tools/modrinth_lookup.json: download URL + hashes per jar. It was made from the 2.4.1 instance's jars, so it
    is used only while the base manifest lists exactly the same 13 CurseForge files as LOOKUP_MANIFEST; the jars are
    hash-checked against the test instance's mods folder (read only). No network access.
  - UsableMod/bleachmod-*.jar: the mod built by `gradlew build` (refused if older than the sources)
  - Pack/overrides/: config files changed for this pack (copied over the base config)
"""
import glob
import hashlib
import json
import os
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
INSTANCE = os.path.expandvars(r"%USERPROFILE%\curseforge\minecraft\Instances\Upgrade Anything (PvP)")
BASE_ZIP = os.path.join(ROOT, "References", "ModPacks", "Upgrade-Anything-2.5.0-preview-CurseForge.zip")
# The pack whose jars modrinth_lookup.json was made from.
LOOKUP_MANIFEST = os.path.join(ROOT, "References", "ModPacks", "Upgrade-Anything-2.4.1-CurseForge (1).zip")
LIBS = os.path.join(ROOT, "ModSource", "libs")
ARSENAL_JARS = ["upgradearsenal-1.5.0-bleach.jar", "upgradearsenal-1.5.0-preview.jar"]
SOURCES = os.path.join(ROOT, "ModSource", "src")
OUT = os.path.join(ROOT, "Pack", "out")
PACK_NAME = "Upgrade Anything"
PACK_VERSION = "2.5.0-preview-bleach-0.1.0"
MINECRAFT = "26.3"
NEOFORGE = "26.3.0.118"


def arsenal_jar():
    """Path of the Upgrade Arsenal jar to bundle: the patched build first, else the preview."""
    for name in ARSENAL_JARS:
        path = os.path.join(LIBS, name)
        if os.path.isfile(path):
            return path
    raise SystemExit(f"No Upgrade Arsenal jar in {LIBS} (looked for {ARSENAL_JARS})")


def bleachmod_jar():
    """The built mod; refuses a jar older than any source file."""
    jars = glob.glob(os.path.join(ROOT, "UsableMod", "bleachmod-*.jar"))
    if len(jars) != 1:
        raise SystemExit(f"Expected one bleachmod jar in UsableMod, found {jars}")
    built = os.path.getmtime(jars[0])
    newer = [os.path.join(d, n) for d, _, ns in os.walk(SOURCES) for n in ns
             if os.path.getmtime(os.path.join(d, n)) > built]
    return jars[0], newer


def manifest_files(zip_path):
    m = json.loads(zipfile.ZipFile(zip_path).read("manifest.json"))
    return {f["projectID"]: f["fileID"] for f in m["files"]}


def lookup_problem():
    """None if modrinth_lookup.json still describes the base pack's mods, else why not."""
    base, old = manifest_files(BASE_ZIP), manifest_files(LOOKUP_MANIFEST)
    changed = [f"CurseForge project {p}: file {old.get(p)} -> {base.get(p)}"
               for p in sorted(set(base) | set(old)) if base.get(p) != old.get(p)]
    if changed:
        return "the base pack's mods differ from the ones modrinth_lookup.json was made from: " + "; ".join(changed)
    return None


def overrides(mod_jar):
    """Relative path -> bytes for everything that goes under overrides/ in both formats."""
    files = {}
    base = zipfile.ZipFile(BASE_ZIP)
    for name in base.namelist():
        # Base configs only: the base zip's own Upgrade Arsenal jar is replaced by ours below.
        if name.startswith("overrides/config/") and not name.endswith("/"):
            files[name[len("overrides/"):]] = base.read(name)
    ua = arsenal_jar()
    files["mods/" + os.path.basename(ua)] = open(ua, "rb").read()
    files["mods/" + os.path.basename(mod_jar)] = open(mod_jar, "rb").read()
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


def modrinth_files():
    """The .mrpack file list from the lookup, every jar hash-checked against the instance."""
    lookup = json.load(open(os.path.join(ROOT, "Pack", "tools", "modrinth_lookup.json")))
    files = []
    for jar, meta in sorted(lookup.items()):
        if jar.startswith("upgradearsenal-"):
            continue  # bundled in overrides/mods
        if not meta["url"]:
            raise SystemExit(f"{jar} is not on Modrinth; it would have to be bundled")
        on_disk = os.path.join(INSTANCE, "mods", jar)
        if not os.path.isfile(on_disk):
            raise SystemExit(f"{jar} is not in the instance, so its hash cannot be checked")
        if hashlib.sha1(open(on_disk, "rb").read()).hexdigest() != meta["sha1"]:
            raise SystemExit(f"{jar} changed since the lookup")
        files.append({"path": "mods/" + jar, "hashes": {"sha1": meta["sha1"], "sha512": meta["sha512"]},
                      "env": {"client": "required", "server": "required"},
                      "downloads": [meta["url"]], "fileSize": meta["size"]})
    return files


def modrinth(over, files):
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
    check = "--check" in sys.argv[1:]
    mod_jar, newer = bleachmod_jar()
    problem = lookup_problem()
    print(f"base pack:       {os.path.relpath(BASE_ZIP, ROOT)}")
    print(f"Upgrade Arsenal: {os.path.relpath(arsenal_jar(), ROOT)}")
    print(f"bleachmod:       {os.path.relpath(mod_jar, ROOT)}"
          + (f" (STALE: {len(newer)} source files are newer; run gradlew build first)" if newer else ""))
    print(f"overrides:       {sorted(os.path.relpath(os.path.join(d, n), os.path.join(ROOT, 'Pack', 'overrides')).replace(os.sep, '/') for d, _, ns in os.walk(os.path.join(ROOT, 'Pack', 'overrides')) for n in ns)}")
    files = None
    if problem:
        print(f".mrpack:         skipped, {problem}")
    else:
        files = modrinth_files()
        print(f".mrpack:         {len(files)} mods from modrinth_lookup.json, hashes match the instance")
    if check:
        return
    if newer:
        raise SystemExit("Refusing to build with a stale bleachmod jar.")
    os.makedirs(OUT, exist_ok=True)
    over = overrides(mod_jar)
    built = [curseforge(over)]
    if files is not None:
        built.append(modrinth(over, files))
    for path, count in built:
        print(f"{os.path.basename(path)}: {os.path.getsize(path) / 1048576:.1f} MB, {count} mods by reference, "
              f"{sum(1 for k in over if k.startswith('mods/'))} bundled, "
              f"{sum(1 for k in over if not k.startswith('mods/'))} other override files")
    for rel in sorted(over):
        print("  overrides/" + rel)


if __name__ == "__main__":
    main()
