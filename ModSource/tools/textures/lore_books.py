#!/usr/bin/env python3
"""Inventory icons for the 21 lore books: 16x16 covers, every pixel drawn here.

    python tools/textures/lore_books.py        (from ModSource)

Writes, per book <id> (the stems of tools/books/*.md):
  assets/bleachmod/textures/item/lore/<id>.png     the cover
  assets/bleachmod/models/item/lore_book_<id>.json parent minecraft:item/generated, layer0 bleachmod:item/lore/<id>
  assets/bleachmod/items/lore_book_<id>.json       {"model": {"type": "minecraft:model", "model": ...}}
The books stay vanilla written books; their loot tables (tools/books/build_books.py) set the
"minecraft:item_model" component to bleachmod:lore_book_<id>, which the client resolves through
assets/bleachmod/items/ (minecraft-sources-26.3 ItemModelResolver / ClientItemInfoLoader; format as
assets/minecraft/items/written_book.json).

Look: a closed book seen from the front. Spine on the left with two bands, cover face with a top-left light and
bottom-right shade, page edges on the right, dark outline with rounded corners. The cover colour is the house
style (tools/books/house_styles.py); each book has its own emblem, outlined in the cover's darkest tone so it
reads at inventory size. The three expedition journals are worn leather with a ribbon bookmark and a numeral
plate (I, II, III), more battered with each volume.
"""
import json
from pathlib import Path

from PIL import Image

TOOLS = Path(__file__).resolve().parent.parent
RES = TOOLS.parent / "src" / "main" / "resources" / "assets" / "bleachmod"
TEX = RES / "textures" / "item" / "lore"
MODELS = RES / "models" / "item"
ITEMS = RES / "items"
BOOKS = TOOLS / "books"


def C(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


# cover ramps per house: light, base, dark, outline, spine band, page edge light/dark
COVERS = {
    "archive":  dict(ramp=["#C2473F", "#8E2424", "#5E1414", "#260707"], band="#D9A441", corners="#D9A441"),
    "academy":  dict(ramp=["#5C7EC2", "#2E4A86", "#1C2D57", "#0A1226"], band="#C9CED8", corners=None),
    "urahara":  dict(ramp=["#F4EACB", "#DDCB98", "#B49F6C", "#3A3220"], band="#3E8A3E", corners=None,
                     spine=["#3E8A3E", "#245224"]),
    "journal1": dict(ramp=["#A8774A", "#7A4D2C", "#53321C", "#22140A"], band="#C9A25E", corners=None),
    "journal2": dict(ramp=["#9C7452", "#734D33", "#4E3422", "#22150C"], band="#A88A58", corners=None),
    "journal3": dict(ramp=["#8F7560", "#6A523E", "#4A3829", "#20160E"], band="#8A7656", corners=None),
    "quincy":   dict(ramp=["#F2F6FB", "#C9D5E4", "#8D9FB8", "#1F2A40"], band="#2F5FAE", corners="#2F5FAE"),
    "hueco":    dict(ramp=["#3F9A92", "#22625D", "#143E3B", "#061A19"], band="#E6DDC6", corners=None),
    "fullbring": dict(ramp=["#66605B", "#45403C", "#2D2926", "#100E0D"], band="#F07A1E", corners=None,
                      spine=["#F07A1E", "#A64A0C"]),
    "royal":    dict(ramp=["#8E61BE", "#603A8C", "#3E225E", "#170A26"], band="#E8B83A", corners="#E8B83A"),
}
PAGE = (C("#F3EBD2"), C("#CFC2A0"))

# emblem palette
P = {
    "w": C("#F4F0E6"), "g": C("#BDB6A6"), "k": C("#141216"), "r": C("#C8302E"), "R": C("#7A1616"),
    "y": C("#F0C040"), "Y": C("#A87C18"), "f": C("#F07A1E"), "F": C("#B04A0A"), "b": C("#3468C0"),
    "B": C("#1D3C78"), "s": C("#C4CCD6"), "S": C("#6E7886"), "p": C("#9A4CC8"), "P": C("#4A2468"),
    "n": C("#3E8A3E"), "N": C("#245224"), "c": C("#F1E6C4"), "h": C("#8A5A30"), "H": C("#5A3818"),
    "m": C("#E6DDC6"), "t": C("#7FD6C8"),
}
SHADE = {"w": "g", "y": "Y", "f": "F", "b": "B", "s": "S", "r": "R", "p": "P", "n": "N", "c": "g", "h": "H"}

EMBLEMS = {
    "asauchi_and_the_naming_of_swords": [
        "...w....",
        "...ws...",
        "...ws...",
        "...ws...",
        "...ws...",
        "..yyyy..",
        "...kS...",
        "...Sk...",
        "...kS...",
    ],
    "shikai_and_bankai": [
        "w......w",
        ".w....w.",
        "..s..s..",
        "...ss...",
        "...ss...",
        "..y..y..",
        ".k.yy.k.",
        "k......k",
    ],
    "founding_of_the_gotei_13": [
        "...f....",
        "..ff....",
        "..fyf.f.",
        ".ffyf.f.",
        ".fywyff.",
        ".fywwyf.",
        ".fyywyf.",
        "..fffF..",
    ],
    "fullbring_the_soul_of_things": [
        ".S....S.",
        "..s..s..",
        "...SS...",
        "...ff...",
        ".ffyyff.",
        "...ff...",
        "...ff...",
        "...fF...",
    ],
    "hueco_mundo_and_las_noches": [
        "...mmmm.",
        "..mmm...",
        ".mmm....",
        ".mm.....",
        ".mm.....",
        ".mmm....",
        "..mmm...",
        "...mmmm.",
    ],
    "kido_the_demon_arts": [
        "..bbbb..",
        ".by..yb.",
        "b..yy..b",
        "b.ywwy.b",
        "b..yy..b",
        ".by..yb.",
        "..bbbb..",
    ],
    "on_souls_and_hollows": [
        ".wwwwww.",
        "wwwwwwww",
        "wkkwwkkw",
        "wwkwwkww",
        "wwwwwwww",
        ".wwkkww.",
        ".wkwkwk.",
        "..wwww..",
    ],
    "the_balance_of_souls": [
        "...yy...",
        "yyyyyyyy",
        ".y.yy.y.",
        "y.yyy.y.",
        "yyyyyyyy",
        "...yy...",
        "...yy...",
        "..yyyy..",
    ],
    "the_dangai": [
        "kk....kk",
        "kpk..kpk",
        "kkpkkpkk",
        ".kkkkkk.",
        ".kpkkpk.",
        "kpk..kpk",
        "kk....kk",
    ],
    "the_menos_classes": [
        "..kkkk..",
        ".kwwwwk.",
        "kwkwwkwk",
        "kwwwwwwk",
        ".kwwwwk.",
        "..kwwk..",
        "..kwwk..",
        "...ww...",
    ],
    "the_thirteen_divisions": None,   # drawn in code: 13 diamonds as one great rhombus
    "the_quincy_and_the_great_purge": [
        "...bb...",
        "...bb...",
        "bbbbbbbb",
        ".bbbbbb.",
        "..bbbb..",
        ".bb..bb.",
        "bb....bb",
    ],
    "the_royal_guard": [
        "..yyyy..",
        ".y....y.",
        "y..ww..y",
        "y.w..w.y",
        "y.w..w.y",
        "y..ww..y",
        ".y....y.",
        "..yyyy..",
    ],
    "the_soul_king": [
        "y..yy..y",
        "yy.yy.yy",
        "yyyyyyyy",
        "yryybyry",
        "yyyyyyyy",
        "YYYYYYYY",
    ],
    "the_shiba_clan_and_the_cannon": [
        "......fy",
        ".....SSf",
        "....SSS.",
        "...SSS..",
        "..SSS...",
        ".hhS....",
        "hHhh....",
        ".hh.....",
    ],
    "urahara_field_notes": [
        "..ncnc..",
        ".ncncnc.",
        ".ncncnc.",
        ".NNNNNN.",
        "nnnnnnnn",
        ".NNNNNN.",
    ],
    "the_arrancar_and_the_espada": [
        ".wwwwww.",
        "wwwwwwww",
        "wkkwwkkw",
        "wkkwwkkw",
        "wwwkkwww",
        ".wwwwww.",
        ".wkwkwk.",
        "..wwww..",
    ],
    "the_visored": [    # the left half of a mask, broken off down the middle in a jagged line
        ".wwww...",
        "wwrwww..",
        "wkkkww..",
        "wwrww...",
        "wwrwww..",
        "wwwww...",
        ".wkwkw..",
        "..www...",
    ],
}


def house_of(book_id):
    for ln in (BOOKS / f"{book_id}.md").read_text(encoding="utf-8").splitlines()[:12]:
        if ln.startswith("house:"):
            return ln.split(":", 1)[1].strip()
    raise SystemExit(f"lore_books: {book_id}.md has no house")


def cover(book_id):
    house = house_of(book_id)
    spec = COVERS[house]
    light, base, dark, ink = (C(h) for h in spec["ramp"])
    band = C(spec["band"])
    g = {}

    def put(x, y, c):
        if 0 <= x < 16 and 0 <= y < 16:
            g[(x, y)] = c

    # outline with rounded corners
    for y in range(1, 15):
        put(1, y, ink)
        put(14, y, ink)
    for x in range(2, 14):
        put(x, 0, ink)
        put(x, 15, ink)
    # spine
    sp = [C(h) for h in spec.get("spine", [spec["ramp"][2], spec["ramp"][1]])]
    for y in range(1, 15):
        put(2, y, sp[1] if "spine" in spec else dark)
        put(3, y, sp[0] if "spine" in spec else base)
    for y in (3, 12):
        put(2, y, band)
        put(3, y, band)
    # cover face
    for y in range(1, 15):
        for x in range(4, 13):
            c = base
            if y == 1 or x == 4:
                c = light
            if y == 14 or x == 12:
                c = dark
            put(x, y, c)
    # page edges
    for y in range(1, 15):
        put(13, y, PAGE[y % 2] if 1 < y < 14 else dark)
    # metal corners
    if spec["corners"]:
        cc = C(spec["corners"])
        for (x, y) in ((11, 1), (12, 1), (12, 2), (11, 14), (12, 14), (12, 13)):
            put(x, y, cc)

    if house.startswith("journal"):
        journal(g, put, int(house[-1]), light, base, dark, ink)
    else:
        emblem(g, put, book_id, ink)
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for (x, y), c in g.items():
        img.putpixel((x, y), c)
    return img


def emblem(g, put, book_id, ink):
    rows = EMBLEMS[book_id]
    pix = {}
    if rows is None:     # the thirteen divisions: 1 + 3 + 5 + 3 + 1 diamonds
        for r in range(-2, 3):
            for c in range(-2, 3):
                if abs(r) + abs(c) <= 2:
                    pix[(8 + 2 * c, 8 + 2 * r)] = P["y"] if (r, c) == (0, 0) else P["w"]
    else:
        h = len(rows)
        oy = 3 + (10 - h) // 2
        for y, row in enumerate(rows):
            for x, ch in enumerate(row):
                if ch == ".":
                    continue
                r = row[x + 1] if x + 1 < len(row) else "."
                d = rows[y + 1][x] if y + 1 < h else "."
                if ch in SHADE and (r == "." or d == "."):
                    ch = SHADE[ch]
                pix[(5 + x, oy + y)] = P[ch]
    # outline the emblem in the cover's ink where it meets the face, so it reads at 16 px
    for (x, y) in list(pix):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if q not in pix and 4 <= q[0] <= 12 and 1 <= q[1] <= 14:
                put(q[0], q[1], ink)
    for (x, y), c in pix.items():
        put(x, y, c)


def journal(g, put, vol, light, base, dark, ink):
    cream, cream_d, num = C("#EDE0BC"), C("#BFAE84"), C("#3A2414")
    ribbon, ribbon_d = C("#B8322A"), C("#7A1C16")
    # numeral plate x 5..11, y 4..10
    for y in range(4, 11):
        for x in range(5, 12):
            edge = x in (5, 11) or y in (4, 10)
            put(x, y, cream_d if edge else cream)
    strokes = {1: [8], 2: [7, 9], 3: [6, 8, 10]}[vol]
    lo, hi = min(strokes), max(strokes)
    serif = 0 if vol == 3 else 1
    for x in range(lo - serif, hi + 1 + serif):
        put(x, 5, num)
        put(x, 9, num)
    for x in strokes:
        for y in range(5, 10):
            put(x, y, num)
    # a strap across the lower cover
    for x in range(4, 13):
        put(x, 12, dark)
    put(12, 12, C("#C9A25E"))
    # ribbon bookmark hanging below
    put(10, 14, ribbon)
    put(10, 15, ribbon)
    put(11, 15, ribbon_d if vol < 3 else (0, 0, 0, 0))
    if vol >= 2:
        # wear: scuffs and a stain on the plate, a nick in the top edge
        for (x, y) in ((6, 2), (10, 13), (7, 13)):
            put(x, y, light)
        for (x, y) in (((8, 7), (10, 6)) if vol == 2 else ((7, 7), (9, 6))):   # stains between the strokes
            put(x, y, cream_d)
        g.pop((9, 0), None)
        put(9, 1, dark)
    if vol >= 3:
        # torn top-right corner, a water stain, frayed ribbon
        for (x, y) in ((12, 0), (13, 0), (13, 1), (12, 1), (14, 1), (14, 2), (13, 2)):
            g.pop((x, y), None)
        for (x, y) in ((11, 0), (11, 1), (12, 2), (13, 3), (14, 3)):
            put(x, y, ink)
        put(12, 3, PAGE[1])
        for (x, y) in ((6, 11), (7, 11), (5, 12), (8, 3), (4, 8)):
            put(x, y, dark)
        put(11, 15, ribbon_d)
        g.pop((10, 15), None)


def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")


def book_ids():
    return sorted(p.stem for p in BOOKS.glob("*.md"))


def build_all(write=True):
    out = {}
    for bid in book_ids():
        if bid not in EMBLEMS and not house_of(bid).startswith("journal"):
            raise SystemExit(f"lore_books: no emblem for {bid}")
        img = cover(bid)
        out[bid] = img
        if write:
            TEX.mkdir(parents=True, exist_ok=True)
            img.save(TEX / f"{bid}.png")
            write_json(MODELS / f"lore_book_{bid}.json",
                       {"parent": "minecraft:item/generated", "textures": {"layer0": f"bleachmod:item/lore/{bid}"}})
            write_json(ITEMS / f"lore_book_{bid}.json",
                       {"model": {"type": "minecraft:model", "model": f"bleachmod:item/lore_book_{bid}"}})
    if write:
        print(f"lore_books: {len(out)} covers -> textures/item/lore/, models/item/lore_book_*.json, items/lore_book_*.json")
    return out


if __name__ == "__main__":
    build_all()
