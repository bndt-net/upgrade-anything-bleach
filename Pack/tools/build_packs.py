"""Builds the two shareable pack files for Shonen Awakening 2.5.7 (formerly Upgrade Anything), with Bleach: Soul
Reaper (fallback builder; the owner's other session ships the official pack files, see Pack/README.md).

    python Pack/tools/build_packs.py           build both files
    python Pack/tools/build_packs.py --check   only check that every input resolves (writes nothing)
    python Pack/tools/build_packs.py --allow-missing-curseforge
                                               build even though some extra files have no CurseForge ids: they are
                                               left out of the CurseForge manifest (and listed), the .mrpack keeps them

Outputs (in Pack/out/), named from PACK_NAME and PACK_VERSION:
  Shonen-Awakening-<version>-CurseForge.zip   CurseForge import (manifest + overrides)
  Shonen-Awakening-<version>.mrpack           Modrinth-format pack (Prism, Modrinth App, ATLauncher)

Inputs:
  - BASE_ZIP, the 2.5.0-preview CurseForge pack (References/ModPacks; its file name keeps the old pack name): manifest
    (13 project/file ids), modlist.html, its overrides/config files
  - the Upgrade Arsenal jar from ModSource/libs (bundled in both formats, never fetched): the bleach-patched build
    when it exists, else the 1.5.0 preview
  - Pack/tools/modrinth_lookup.json: download URL + hashes per jar. It was made from the 2.4.1 instance's jars, so it
    is used only while the base manifest lists exactly the same 13 CurseForge files as LOOKUP_MANIFEST; the jars are
    hash-checked against the test instance's mods folder (read only). No network access.
  - Pack/tools/extra_mods.json: the client mods and resource packs added on top of the base pack. One entry per file:
    a pinned Modrinth file (url, size, sha1, sha512, env) for the .mrpack, and a CurseForge projectID/fileID for the
    CurseForge manifest. Resource packs are ordinary entries in both formats (path resourcepacks/<file> in the
    .mrpack; in the CurseForge manifest the launcher puts a texture-pack project in resourcepacks/ by its class).
    Nothing in it is bundled: every file is downloaded by the launcher from Modrinth or CurseForge.
  - UsableMod/bleachmod-*.jar: the mod built by `gradlew build` (refused if older than the sources)
  - Pack/overrides/: config files and the Player Guide / Owner Notes (copied over the base overrides)
"""
import glob
import hashlib
import json
import os
import shutil
import sys
import zipfile

# The pack's own name, author and version: change them here only. The output file names are made from them.
# (Upgrade Arsenal and Upgrader are mods inside the pack and keep their names.)
PACK_NAME = "Shonen Awakening"
PACK_AUTHOR = "Bands"
PACK_VERSION = "2.5.7"
PACK_SUMMARY = (f"{PACK_NAME} by {PACK_AUTHOR}: awaken one anime power (Cursed Energy, Heaven's Pact, Nen or "
                f"Spiritual Pressure) and play through its worlds and arcs. Formerly Upgrade Anything.")
FILE_STEM = f"{PACK_NAME.replace(' ', '-')}-{PACK_VERSION}"
MINECRAFT = "26.3"
NEOFORGE = "26.3.0.118"

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# Folder names on this PC and the input zips keep the old pack name; they are not renamed.
INSTANCE = os.path.expandvars(r"%USERPROFILE%\curseforge\minecraft\Instances\Upgrade Anything (PvP)")
BASE_ZIP = os.path.join(ROOT, "References", "ModPacks", "Upgrade-Anything-2.5.0-preview-CurseForge.zip")
# The pack whose jars modrinth_lookup.json was made from.
LOOKUP_MANIFEST = os.path.join(ROOT, "References", "ModPacks", "Upgrade-Anything-2.4.1-CurseForge (1).zip")
EXTRA_MODS = os.path.join(ROOT, "Pack", "tools", "extra_mods.json")
LIBS = os.path.join(ROOT, "ModSource", "libs")
ARSENAL_JARS = ["upgradearsenal-1.5.0-bleach.jar", "upgradearsenal-1.5.0-preview.jar"]
SOURCES = os.path.join(ROOT, "ModSource", "src")
OVERRIDES = os.path.join(ROOT, "Pack", "overrides")
OUT = os.path.join(ROOT, "Pack", "out")
# The finished pack files are also copied here, where the owner looks for them (git-ignored except its README).
USABLE = os.path.join(ROOT, "UsableModpack")
EXTRA_FOLDERS = ("mods/", "resourcepacks/")
ENV_VALUES = ("required", "optional", "unsupported")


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
    for folder, _, names in os.walk(OVERRIDES):
        for n in names:
            full = os.path.join(folder, n)
            files[os.path.relpath(full, OVERRIDES).replace("\\", "/")] = open(full, "rb").read()
    return files


def override_names():
    return sorted(os.path.relpath(os.path.join(d, n), OVERRIDES).replace(os.sep, "/")
                  for d, _, ns in os.walk(OVERRIDES) for n in ns)


def write_zip(path, entries):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for name in sorted(entries):
            info = zipfile.ZipInfo(name, date_time=(2026, 12, 3, 0, 0, 0))
            jar = name.endswith(".jar")
            info.compress_type = zipfile.ZIP_STORED if jar else zipfile.ZIP_DEFLATED
            z.writestr(info, entries[name])


# ---- extra client mods and resource packs (Pack/tools/extra_mods.json) ----

def extra_entries():
    """The checked entries of extra_mods.json ([] when the file does not exist). Stops on a malformed entry."""
    if not os.path.isfile(EXTRA_MODS):
        return []
    entries = json.load(open(EXTRA_MODS, encoding="utf-8"))["files"]
    problems, paths = [], set()
    for e in entries:
        name = e.get("project") or e.get("path")
        for key in ("path", "url", "size", "sha1", "sha512", "client", "server"):
            if not e.get(key):
                problems.append(f"{name}: no {key}")
        path = e.get("path", "")
        if not path.startswith(EXTRA_FOLDERS) or "/" in path.split("/", 1)[1]:
            problems.append(f"{name}: path {path!r} must be mods/<file> or resourcepacks/<file>")
        if path in paths:
            problems.append(f"{name}: {path} is listed twice")
        paths.add(path)
        if not str(e.get("url", "")).startswith("https://cdn.modrinth.com/"):
            problems.append(f"{name}: url is not a cdn.modrinth.com download")
        if len(e.get("sha1", "")) != 40 or len(e.get("sha512", "")) != 128:
            problems.append(f"{name}: sha1/sha512 have the wrong length")
        if e.get("client") not in ENV_VALUES or e.get("server") not in ENV_VALUES:
            problems.append(f"{name}: client/server must be one of {ENV_VALUES}")
    if problems:
        raise SystemExit("extra_mods.json has problems:\n  " + "\n  ".join(problems))
    return entries


def curseforge_ids(e):
    cf = e.get("curseforge") or {}
    return cf.get("projectID"), cf.get("fileID")


def extra_mrpack_files(entries):
    """.mrpack index entries; env keeps the client mods off the Modrinth-hosted server."""
    return [{"path": e["path"], "hashes": {"sha1": e["sha1"], "sha512": e["sha512"]},
             "env": {"client": e["client"], "server": e["server"]},
             "downloads": [e["url"]], "fileSize": e["size"]} for e in entries]


def extra_curseforge(entries):
    """(manifest file entries, entries with no CurseForge ids). Stops on a project already in the base manifest."""
    base = manifest_files(BASE_ZIP)
    files, missing, seen = [], [], set()
    for e in entries:
        project, file_id = curseforge_ids(e)
        if not project or not file_id:
            missing.append(e)
            continue
        if project in base or project in seen:
            raise SystemExit(f"{e.get('project')}: CurseForge project {project} is already in the manifest")
        seen.add(project)
        files.append({"projectID": project, "fileID": file_id, "required": True})
    return files, missing


def describe(e):
    return f"{e.get('project') or e['path']} {e.get('version', '')} ({e['path']})"


# ---- the two formats ----

def modlist_html(base_html, entries):
    """The base modlist plus one line per extra file (CurseForge shows it on the pack page)."""
    lines = []
    for e in entries:
        title = (e.get("title") or e.get("project") or e["path"]).replace("&", "&amp;").replace("<", "&lt;")
        page = (e.get("curseforge") or {}).get("page")
        kind = " (resource pack)" if e["path"].startswith("resourcepacks/") else ""
        lines.append(f'<li><a href="{page}">{title}</a>{kind}</li>' if page else f"<li>{title}{kind}</li>")
    html = base_html.decode("utf-8")
    if lines and "</ul>" in html:
        html = html.replace("</ul>", "\n".join(lines) + "\n</ul>", 1)
    return html.encode("utf-8")


def curseforge(over, extra_cf, entries):
    base = zipfile.ZipFile(BASE_ZIP)
    manifest = json.loads(base.read("manifest.json"))
    manifest["name"] = PACK_NAME
    manifest["version"] = PACK_VERSION
    manifest["author"] = PACK_AUTHOR
    manifest["files"] = manifest["files"] + extra_cf
    entries_out = {"manifest.json": json.dumps(manifest, indent=2).encode(),
                   "modlist.html": modlist_html(base.read("modlist.html"), entries)}
    for rel, data in over.items():
        entries_out["overrides/" + rel] = data
    path = os.path.join(OUT, f"{FILE_STEM}-CurseForge.zip")
    write_zip(path, entries_out)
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
             "summary": PACK_SUMMARY,
             "files": files, "dependencies": {"minecraft": MINECRAFT, "neoforge": NEOFORGE}}
    entries = {"modrinth.index.json": json.dumps(index, indent=2).encode()}
    for rel, data in over.items():
        entries["overrides/" + rel] = data
    path = os.path.join(OUT, f"{FILE_STEM}.mrpack")
    write_zip(path, entries)
    return path, len(files)


def publish(paths):
    """Copies the pack files just built to UsableModpack/ and removes older pack files there (its README stays)."""
    os.makedirs(USABLE, exist_ok=True)
    keep = {os.path.basename(p) for p in paths}
    for name in os.listdir(USABLE):
        if name.endswith((".zip", ".mrpack")) and name not in keep:
            os.remove(os.path.join(USABLE, name))
    for path in paths:
        shutil.copy2(path, os.path.join(USABLE, os.path.basename(path)))
    print(f"copied to:       {os.path.relpath(USABLE, ROOT)}{os.sep} ({', '.join(sorted(keep))})")


def main():
    args = sys.argv[1:]
    check = "--check" in args
    allow_missing_cf = "--allow-missing-curseforge" in args
    mod_jar, newer = bleachmod_jar()
    problem = lookup_problem()
    print(f"pack:            {PACK_NAME} {PACK_VERSION} by {PACK_AUTHOR} -> {FILE_STEM}-CurseForge.zip, {FILE_STEM}.mrpack")
    print(f"base pack:       {os.path.relpath(BASE_ZIP, ROOT)}")
    print(f"Upgrade Arsenal: {os.path.relpath(arsenal_jar(), ROOT)}")
    print(f"bleachmod:       {os.path.relpath(mod_jar, ROOT)}"
          + (f" (STALE: {len(newer)} source files are newer; run gradlew build first)" if newer else ""))
    print(f"overrides:       {override_names()}")
    if "options.txt" in override_names():
        print("                 note: options.txt is only applied on a fresh install; launchers keep an existing "
              "instance's options on update")

    extras = extra_entries()
    extra_cf, missing_cf = extra_curseforge(extras)
    mods = sum(1 for e in extras if e["path"].startswith("mods/"))
    print(f"extra set:       {len(extras)} files from extra_mods.json ({mods} mods, {len(extras) - mods} resource "
          f"packs); {len(extra_cf)} with CurseForge ids")
    for e in missing_cf:
        print(f"  CurseForge: missing  {describe(e)}; license {e.get('license', '?')}")

    files = None
    if problem:
        print(f".mrpack:         skipped, {problem}")
    else:
        files = modrinth_files()
        print(f".mrpack:         {len(files)} mods from modrinth_lookup.json, hashes match the instance; "
              f"+{len(extras)} extra files")
        files += extra_mrpack_files(extras)

    if check:
        if missing_cf:
            raise SystemExit(f"--check: {len(missing_cf)} extra file(s) have no CurseForge ids (listed above as "
                             f"'CurseForge: missing'); everything else resolves")
        return
    if newer:
        raise SystemExit("Refusing to build with a stale bleachmod jar.")
    if missing_cf and not allow_missing_cf:
        raise SystemExit("Refusing to build: some extra files have no CurseForge ids (see 'CurseForge: missing'). "
                         "Rerun with --allow-missing-curseforge to leave them out of the CurseForge zip only.")
    os.makedirs(OUT, exist_ok=True)
    over = overrides(mod_jar)
    cf_entries = [e for e in extras if e not in missing_cf]
    built = [curseforge(over, extra_cf, cf_entries)]
    if files is not None:
        built.append(modrinth(over, files))
    publish([path for path, _ in built])
    for path, count in built:
        print(f"{os.path.basename(path)}: {os.path.getsize(path) / 1048576:.1f} MB, {count} files by reference, "
              f"{sum(1 for k in over if k.startswith('mods/'))} bundled jars, "
              f"{sum(1 for k in over if not k.startswith('mods/'))} other override files")
    if missing_cf:
        print("Left out of the CurseForge zip (no CurseForge ids): " + ", ".join(describe(e) for e in missing_cf))
    for rel in sorted(over):
        print("  overrides/" + rel)


if __name__ == "__main__":
    main()
