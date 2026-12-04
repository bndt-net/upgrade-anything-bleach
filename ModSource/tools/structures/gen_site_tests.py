"""Writes the game test files that let a vanilla Test Instance Block spawn each site (structure lane, SiteTest.java).

Run from anywhere:  python ModSource/tools/structures/gen_site_tests.py

For every site in structure/Site.java it writes
  data/bleachmod/test_instance/site/<id>.json     the test (type bleachmod:site)
  data/bleachmod/structure/site_test/<id>.nbt     an empty structure template that only carries the box size
and once data/bleachmod/test_environment/sites.json. Files of sites that no longer exist are removed.

Sizes are read from the Java source (the enum rows of Site.java, and the Site.Part lists of the multi-part sites), so
run this again after a site's reach or parts change. The game also resizes the templates at server start.
"""
import gzip
import json
import re
import struct
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent.parent
MAIN = TOOLS.parent / "src" / "main"
JAVA = MAIN / "java" / "com" / "bleachmod" / "structure"
DATA = MAIN / "resources" / "data" / "bleachmod"

# net.minecraft.SharedConstants.WORLD_VERSION for Minecraft 26.3
DATA_VERSION = 5023
MAX_TICKS = 12000

ROW = re.compile(r'^\s*([A-Z0-9_]+)\("([a-z0-9_]+)",\s*Placement\.\w+,\s*(\d+),\s*(\d+),\s*(\d+),\s*(\d+)\)', re.M)
CASE = re.compile(r'case\s+([A-Z0-9_]+)\s*->\s*(\w+)\.(\w+)\s*;')
PART = re.compile(r'new\s+Site\.Part\(\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*\)')


def parts_list(cls: str, name: str) -> list[tuple[int, ...]]:
    src = (JAVA / f"{cls}.java").read_text(encoding="utf-8")
    m = re.search(r'List<Site\.Part>\s+' + re.escape(name) + r'\s*=\s*List\.of\((.*?)\);', src, re.S)
    if not m:
        raise SystemExit(f"{cls}.java: no List<Site.Part> {name}")
    parts = [tuple(int(v) for v in p) for p in PART.findall(m.group(1))]
    if not parts:
        raise SystemExit(f"{cls}.{name}: no parts read")
    return parts


def sites() -> list[tuple[str, tuple[int, int, int]]]:
    src = (JAVA / "Site.java").read_text(encoding="utf-8")
    body = src[src.index("List<Part> parts()"):]
    body = body[:body.index("default ->")]
    multi = {const: (cls, name) for const, cls, name in CASE.findall(body)}
    out = []
    for const, sid, reach, below, above, _steep in ROW.findall(src):
        if const in multi:
            parts = parts_list(*multi[const])
        else:
            r, b, a = int(reach), int(below), int(above)
            parts = [(-r, -b, -r, r, a, r)]
        lo = [min(min(p[i], p[i + 3]) for p in parts) for i in range(3)]
        hi = [max(max(p[i], p[i + 3]) for p in parts) for i in range(3)]
        out.append((sid, tuple(h - l + 1 for l, h in zip(lo, hi))))
    if not out:
        raise SystemExit("Site.java: no sites read")
    return out


def nbt_name(name: str) -> bytes:
    raw = name.encode("utf-8")
    return struct.pack(">H", len(raw)) + raw


def template(size: tuple[int, int, int]) -> bytes:
    out = bytearray(b"\x0a" + nbt_name(""))
    out += b"\x03" + nbt_name("DataVersion") + struct.pack(">i", DATA_VERSION)
    out += b"\x09" + nbt_name("size") + b"\x03" + struct.pack(">i", 3) + struct.pack(">iii", *size)
    for empty in ("palette", "blocks", "entities"):
        out += b"\x09" + nbt_name(empty) + b"\x00" + struct.pack(">i", 0)
    out += b"\x00"
    return gzip.compress(bytes(out), mtime=0)


def write(path: Path, data: bytes) -> bool:
    if path.is_file() and path.read_bytes() == data:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return True


def main() -> int:
    tests = DATA / "test_instance" / "site"
    templates = DATA / "structure" / "site_test"
    changed = 0
    env = {"type": "minecraft:all_of", "definitions": []}
    changed += write(DATA / "test_environment" / "sites.json", (json.dumps(env, indent=2) + "\n").encode())
    found = sites()
    for sid, size in found:
        test = {
            "type": "bleachmod:site",
            "site": sid,
            "environment": "bleachmod:sites",
            "structure": f"bleachmod:site_test/{sid}",
            "max_ticks": MAX_TICKS,
            "required": False,
            "manual_only": True,
            "sky_access": True,
        }
        changed += write(tests / f"{sid}.json", (json.dumps(test, indent=2) + "\n").encode())
        changed += write(templates / f"{sid}.nbt", template(size))
        print(f"{sid:30} {size[0]}x{size[1]}x{size[2]}")
    keep = {sid for sid, _ in found}
    for folder, ext in ((tests, ".json"), (templates, ".nbt")):
        for old in folder.glob("*" + ext):
            if old.stem not in keep:
                old.unlink()
                changed += 1
                print("removed", old.name)
    print(f"{len(found)} sites, {changed} files changed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
