"""Builds the Shonen Awakening server guard jar (Pack/serverguard) into Pack/overrides/mods/, so both pack formats ship it.

    python Pack/tools/build_server_guard.py

On a dedicated server the guard keeps the pack's client-only mods from loading (see ClientOnlyModGuard.java); on a
client it does nothing. The list of client-only mod ids is made here from Pack/tools/extra_mods.json (every mods/ entry
with "server": "unsupported"), reading each jar's [[mods]] ids from a local copy (ModSource/run-pack/mods or the
Modrinth App profile of this version, read only). Compiled with the JDK in %USERPROFILE%\\.jdks against the FML loader
jar in the Gradle cache.
"""
import glob
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import tomllib
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_packs import EXTRA_MODS, FILE_STEM, OVERRIDES, ROOT  # noqa: E402

VERSION = "1.0.0"
SRC = os.path.join(ROOT, "Pack", "serverguard", "src")
OUT = os.path.join(OVERRIDES, "mods", f"shonen-server-guard-{VERSION}.jar")
JDK = os.path.expandvars(r"%USERPROFILE%\.jdks\jdk-25.0.5.1+2")
LOADER = glob.glob(os.path.expandvars(
    r"%USERPROFILE%\.gradle\caches\modules-2\files-2.1\net.neoforged.fancymodloader\loader\12.0.17\*\loader-12.0.17.jar"))
JAR_DIRS = [os.path.join(ROOT, "ModSource", "run-pack", "mods"),
            os.path.expandvars(rf"%APPDATA%\ModrinthApp\profiles\{FILE_STEM}\mods")]
SERVICE = "net.neoforged.neoforgespi.locating.IModFileReader"
CLASS = "com.shonenawakening.serverguard.ClientOnlyModGuard"


def client_only_ids():
    ids, missing = [], []
    for e in json.load(open(EXTRA_MODS, encoding="utf-8"))["files"]:
        if e["server"] != "unsupported" or not e["path"].startswith("mods/"):
            continue
        name = e["path"][5:]
        jar = next((os.path.join(d, name) for d in JAR_DIRS if os.path.isfile(os.path.join(d, name))), None)
        if jar is None:
            missing.append(name)
            continue
        toml = tomllib.loads(zipfile.ZipFile(jar).read("META-INF/neoforge.mods.toml").decode("utf-8"))
        ids += [m["modId"] for m in toml.get("mods", [])]
    if missing:
        raise SystemExit(f"No local copy of {missing}: cannot read their mod ids")
    return sorted(set(ids))


def main():
    if len(LOADER) != 1:
        raise SystemExit(f"Expected one FML loader 12.0.17 jar in the Gradle cache, found {LOADER}")
    ids = client_only_ids()
    with tempfile.TemporaryDirectory() as tmp:
        sources = glob.glob(os.path.join(SRC, "**", "*.java"), recursive=True)
        subprocess.run([os.path.join(JDK, "bin", "javac.exe"), "--release", "25", "-nowarn", "-cp", LOADER[0],
                        "-d", tmp] + sources, check=True)
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        manifest = ("Manifest-Version: 1.0\r\nFMLModType: LIBRARY\r\nAutomatic-Module-Name: shonen.serverguard\r\n"
                    f"Implementation-Title: Shonen Awakening server guard\r\nImplementation-Version: {VERSION}\r\n\r\n")
        listing = "# [[mods]] ids the server guard keeps from loading on a dedicated server\n" + "\n".join(ids) + "\n"
        with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("META-INF/MANIFEST.MF", manifest)
            z.writestr(f"META-INF/services/{SERVICE}", CLASS + "\n")
            z.writestr("client-only-mods.txt", listing)
            for folder, _, names in os.walk(tmp):
                for n in names:
                    full = os.path.join(folder, n)
                    z.write(full, os.path.relpath(full, tmp).replace(os.sep, "/"))
    print(f"wrote {OUT}: {len(ids)} client-only mod ids")


if __name__ == "__main__":
    main()
