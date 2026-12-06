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

Look (texture refresh, STYLE.md): each book has its own binding (FORMS: hardcover, stab-bound, clasped,
locked, chained, corded, tabbed, banded, thick tome, slim, ring-bound, lying open) and its own emblem, so no two
covers differ only in tint. The cover colour is the house style (tools/books/house_styles.py), built into a soft
ramp lit from the top-left; emblems are outlined in the cover's ink so they read at inventory size. The three
expedition journals are worn leather with a strap, a ribbon bookmark and a numeral plate (I, II, III), more
battered with each volume.
"""
import json
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import refresh as R  # noqa: E402  (texture refresh helpers, see STYLE.md)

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


# Every cover has its own binding as well as its own emblem (texture refresh, STYLE.md section 6), so the 21
# books never read as one cover in 21 tints:
#   hard     western hardcover, rounded spine with two bands, page block on the right
#   bones    hardcover whose spine is a column of vertebrae
#   gilt     hardcover with gilt page edges and a gold ribbon
#   ribbon   hardcover with metal corners on the open side and a ribbon hanging below
#   corners  hardcover with gold corner pieces on all four corners
#   clasp    hardcover held shut by a strap and clasp that stands out past the fore-edge
#   lock     hardcover with a strap and a hanging padlock
#   chain    hardcover with a chain hanging from the spine and off the bottom
#   cord     hardcover tied with a cord crossed in a knot over a paper talisman
#   tabs     hardcover with three coloured index tabs sticking out of the pages
#   obi      hardcover with a paper belly band round its lower third
#   stab     Japanese stab binding: square corners, thread through four holes, a title slip
#   thick    a fat tome in three-quarter view, its top page edge showing
#   slim     a narrow book with a ribbon
#   rings    a ring-bound notebook, steel rings down the left
#   open     a book lying open, a drawing on one page, text on the other
#   journal  the expedition journals: strap, numeral plate, wear growing with each volume
FORMS = {
    "asauchi_and_the_naming_of_swords": "stab", "shikai_and_bankai": "thick",
    "founding_of_the_gotei_13": "corners", "fullbring_the_soul_of_things": "slim",
    "hueco_mundo_and_las_noches": "bones", "kido_the_demon_arts": "cord", "on_souls_and_hollows": "tabs",
    "the_arrancar_and_the_espada": "clasp", "the_balance_of_souls": "gilt", "the_dangai": "chain",
    "the_menos_classes": "open", "the_quincy_and_the_great_purge": "ribbon", "the_royal_guard": "clasp",
    "the_shiba_clan_and_the_cannon": "obi", "the_soul_king": "lock", "the_thirteen_divisions": "stab",
    "the_visored": "thick", "urahara_field_notes": "rings",
}
PAPER = R.soft_ramp("e6dcbc", 4, spread=0.22, hue=0.02, sat=0.04, at=2)          # 0 shade .. 3 white
GILT = R.soft_ramp("d8a830", 4, spread=0.45, at=2)
STEEL = R.soft_ramp("a2aab6", 4, spread=0.45, at=2)
BONEB = R.soft_ramp("e2dccc", 4, spread=0.3, at=2)


def house_ramp(spec):
    """The house cover colour as a soft ramp, 0 deep .. 4 lit, and its outline ink."""
    rp = R.soft_ramp(spec["ramp"][1], 5, spread=0.42, hue=0.02, at=2)
    return rp, R.ink(C(spec["ramp"][2]), keep=0.62)      # never pure black, even on the dark grey house


def face(put, x0, y0, x1, y1, rp):
    """A cover board lit from the top-left in soft steps: lit top and left edge, shaded bottom and right."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            t = ((x - x0) / max(1, x1 - x0) + (y - y0) / max(1, y1 - y0)) / 2
            k = 3 if t < 0.28 else 2 if t < 0.72 else 1
            if y == y0 or x == x0:
                k = 4
            if y == y1 or x == x1:
                k = 0
            put(x, y, rp[k])


def hardcover(put, rp, ink, band, x0=1, x1=14, y0=0, y1=15, pages=PAPER, bands=True):
    """Outline with rounded corners, a rounded spine (two shades) with bands, the cover board, the page block."""
    for y in range(y0 + 1, y1):
        put(x0, y, ink)
        put(x1, y, ink)
    for x in range(x0 + 1, x1):
        put(x, y0, ink)
        put(x, y1, ink)
    for y in range(y0 + 1, y1):
        put(x0 + 1, y, rp[1])
        put(x0 + 2, y, rp[3])
    if bands:
        for y in (y0 + 3, y1 - 3):
            put(x0 + 1, y, band)
            put(x0 + 2, y, band)
    face(put, x0 + 3, y0 + 1, x1 - 2, y1 - 1, rp)
    for y in range(y0 + 1, y1):
        put(x1 - 1, y, pages[3 if y % 2 else 1] if y0 + 1 < y < y1 - 1 else rp[0])


def emblem(g, put, book_id, ink, ox=5, oy=None, x0=4, x1=12, y0=1, y1=14):
    """The book's emblem from EMBLEMS, auto-shaded, outlined in the cover's ink where it meets the board."""
    rows = EMBLEMS[book_id]
    pix = {}
    if rows is None:     # the thirteen divisions: 1 + 3 + 5 + 3 + 1 diamonds
        for r in range(-2, 3):
            for c in range(-2, 3):
                if abs(r) + abs(c) <= 2:
                    pix[(ox + 3 + 2 * c, (oy if oy is not None else 3) + 5 + 2 * r)] = P["y"] if (r, c) == (0, 0) else P["w"]
    else:
        h = len(rows)
        oy = 3 + (10 - h) // 2 if oy is None else oy
        for y, row in enumerate(rows):
            for x, ch in enumerate(row):
                if ch == ".":
                    continue
                r = row[x + 1] if x + 1 < len(row) else "."
                d = rows[y + 1][x] if y + 1 < h else "."
                if ch in SHADE and (r == "." or d == "."):
                    ch = SHADE[ch]
                pix[(ox + x, oy + y)] = P[ch]
    for (x, y) in list(pix):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if q not in pix and x0 <= q[0] <= x1 and y0 <= q[1] <= y1:
                put(q[0], q[1], ink)
    for (x, y), c in pix.items():
        put(x, y, c)


def cover(book_id):
    house = house_of(book_id)
    spec = COVERS[house]
    rp, ink = house_ramp(spec)
    band = C(spec["band"])
    form = "journal" if house.startswith("journal") else FORMS.get(book_id, "hard")
    g = {}

    def put(x, y, c):
        if 0 <= x < 16 and 0 <= y < 16:
            g[(x, y)] = c

    def cut(*pts):
        for p in pts:
            g.pop(p, None)

    if form in ("hard", "bones", "gilt", "ribbon", "corners", "clasp", "lock", "chain", "cord", "tabs", "obi", "journal"):
        hardcover(put, rp, ink, band, pages=GILT if form == "gilt" else PAPER, bands=form not in ("bones",))
        if "spine" in spec:
            sp = [C(h) for h in spec["spine"]]
            for y in range(1, 15):
                put(2, y, sp[1])
                put(3, y, sp[0])
            for y in (3, 12):
                put(2, y, band)
                put(3, y, band)
        if form == "journal":
            journal(g, put, int(house[-1]), rp[4], rp[2], rp[0], ink)
        else:
            oy = 2 if form == "obi" else None
            emblem(g, put, book_id, ink, ox=4 if form in ("clasp", "lock") else 5, oy=oy)
        if form == "bones":                                   # vertebrae down the spine
            for y in range(1, 15):
                k = (y - 1) % 3
                put(2, y, BONEB[1] if k == 2 else BONEB[2])
                put(3, y, ink if k == 2 else BONEB[3] if k == 0 else BONEB[2])
        elif form == "gilt":                                  # gold ribbon out of the gilt pages
            put(11, 15, GILT[2])
            put(11, 14, GILT[3])
        elif form == "ribbon":
            cc = C(spec["corners"])
            for (x, y) in ((11, 1), (12, 1), (12, 2), (11, 14), (12, 14), (12, 13)):
                put(x, y, cc)
            put(7, 14, band)                                  # ribbon hanging out below
            put(7, 15, band)
            put(8, 15, R.ink(band, keep=0.8))
        elif form == "corners":
            gd = GILT
            for (cx, cy, sx, sy) in ((4, 1, 1, 1), (12, 1, -1, 1), (4, 14, 1, -1), (12, 14, -1, -1)):
                put(cx, cy, gd[3])
                put(cx + sx, cy, gd[2])
                put(cx, cy + sy, gd[2])
        elif form in ("clasp", "lock"):
            mat = GILT if house == "royal" else BONEB
            for x in range(12, 15):
                put(x, 7, mat[2])
                put(x, 8, mat[0])
            put(15, 7, ink)
            put(15, 8, ink)
            if form == "clasp":
                for (x, y, k) in ((11, 6, 3), (12, 6, 3), (13, 6, 2), (11, 9, 1), (12, 9, 1), (13, 9, 0),
                                  (11, 7, 3), (13, 8, 1)):
                    put(x, y, mat[k])
                put(12, 7, ink)
                put(14, 6, ink)
                put(14, 9, ink)
            else:
                for (x, y, k) in ((12, 9, 2), (12, 10, 3), (13, 10, 3), (14, 10, 2), (12, 11, 2), (13, 11, 2), (14, 11, 1),
                                  (12, 12, 1), (13, 12, 1), (14, 12, 0), (13, 9, 1)):
                    put(x, y, GILT[k])
                put(13, 11, ink)
                for (x, y) in ((11, 10), (11, 11), (11, 12), (15, 10), (15, 11), (15, 12), (12, 13), (13, 13), (14, 13)):
                    put(x, y, ink)
        elif form == "chain":
            links = [(2, 8), (3, 9), (3, 10), (4, 11), (5, 12), (5, 13), (6, 14), (7, 15)]
            for i, (x, y) in enumerate(links):               # flat link, edge-on link, flat link ...
                put(x, y, STEEL[3] if i % 2 == 0 else STEEL[1])
                if i % 2 == 0:
                    put(x + 1, y, STEEL[2])
            put(8, 15, STEEL[3])
        elif form == "cord":
            tal = PAPER
            for y in range(2, 8):
                put(10, y, tal[3])
                put(11, y, tal[2])
            put(10, 4, C("c8302e"))
            cordc = R.soft_ramp("c8a050", 3, spread=0.35)
            for x in range(4, 13):
                put(x, 9, cordc[2] if x % 2 else cordc[1])
            for y in range(1, 15):
                put(9, y, cordc[2] if y % 2 else cordc[1])
            put(9, 9, cordc[0])
            put(10, 10, cordc[2])
            put(10, 11, cordc[1])
        elif form == "tabs":
            for (y, c) in ((3, "c8302e"), (7, "3468c0"), (11, "f0c040")):
                tr = R.soft_ramp(c, 3, spread=0.35)
                put(14, y, tr[2])
                put(14, y + 1, tr[1])
                put(15, y, tr[1])
                put(15, y + 1, tr[0])
        elif form == "obi":
            ob = PAPER
            for x in range(4, 14):
                put(x, 11, ob[3])
                put(x, 12, ob[2])
                put(x, 13, ob[1])
            for (x, y) in ((6, 12), (7, 12), (9, 12), (11, 12)):
                put(x, y, C("c8302e"))
    elif form == "stab":
        for y in range(1, 15):
            put(1, y, ink)
            put(14, y, ink)
        for x in range(1, 15):
            put(x, 0, ink)
            put(x, 15, ink)
        face(put, 2, 1, 13, 14, rp)
        for y in range(1, 15):
            put(4, y, rp[1])                                  # the fold beside the binding
        thread = (PAPER[3], PAPER[1])
        for y in range(1, 15):
            put(3, y, thread[0] if y % 3 else rp[2])
        for hy in (2, 5, 9, 12):
            put(2, hy, thread[0])
            put(3, hy, thread[0])
            put(2, hy + 1, thread[1])
        for y in range(2, 9):                                 # title slip
            put(12, y, PAPER[3] if y < 8 else PAPER[1])
            put(13, y, PAPER[2] if y < 8 else PAPER[0])
        for y in (3, 5, 6):
            put(12, y, ink)
        emblem(g, put, book_id, ink, ox=4, x0=5, x1=11, y0=1, y1=14)
    elif form == "thick":
        for y in range(3, 15):
            put(0, y, ink)
            put(13, y, ink)
        for x in range(1, 13):
            put(x, 15, ink)
        for x in range(2, 15):
            put(x, 0, ink)
        put(1, 1, ink)
        put(0, 2, ink)
        for y in range(1, 14):
            put(15, y, ink)
        for x in range(2, 15):                                # top page edge, receding
            put(x, 1, PAPER[3] if x % 2 else PAPER[2])
            put(x - 1, 2, PAPER[2] if x % 2 else PAPER[1])
        for y in range(2, 14):                                # right page side
            put(14, y, PAPER[1] if y % 2 else PAPER[0])
            put(13, y + 1, rp[0] if y > 1 else ink)
        put(14, 14, ink)
        put(13, 14, rp[0])
        for y in range(3, 15):
            put(1, y, rp[3])
        face(put, 2, 3, 12, 14, rp)
        for y in (5, 12):
            put(1, y, band)
        emblem(g, put, book_id, ink, ox=3, oy=4 if len(EMBLEMS[book_id] or "x" * 8) >= 8 else 5, x0=2, x1=12, y0=3, y1=14)
    elif form == "slim":
        for y in range(1, 15):
            put(2, y, ink)
            put(13, y, ink)
        for x in range(3, 13):
            put(x, 0, ink)
            put(x, 15, ink)
        sp = [C(h) for h in spec.get("spine", [spec["ramp"][2], spec["ramp"][1]])]
        for y in range(1, 15):
            put(3, y, sp[1])
        face(put, 4, 1, 11, 14, rp)
        for y in range(1, 15):
            put(12, y, PAPER[3 if y % 2 else 1] if 1 < y < 14 else rp[0])
        emblem(g, put, book_id, ink, ox=4, x0=4, x1=11)
        put(10, 15, band)
        put(10, 14, band)
        put(9, 15, R.ink(band, keep=0.8))
    elif form == "rings":
        for y in range(1, 15):
            put(14, y, ink)
        for x in range(3, 15):
            put(x, 0, ink)
            put(x, 15, ink)
        for y in range(1, 15):
            put(3, y, ink)
        face(put, 4, 1, 13, 14, rp)
        for y in range(2, 14, 2):                             # steel rings through the cover
            put(1, y, STEEL[2])
            put(2, y, STEEL[3])
            put(3, y, STEEL[3])
            put(4, y, STEEL[0])
            put(2, y + 1, STEEL[1])
        emblem(g, put, book_id, ink, ox=5)
    elif form == "open":
        for x in range(1, 15):
            put(x, 13, rp[1])
            put(x, 14, ink)
        for y in range(4, 14):
            put(0, y, ink)
            put(15, y, ink)
        put(0, 13, ink)
        for x in range(1, 15):
            top = 4 if x in (1, 2, 13, 14) else 3 if x in (3, 4, 11, 12) else 3
            put(x, top - 1, ink)
            for y in range(top, 13):
                k = 3 if x < 7 else 2
                if x in (7, 8):
                    k = 1
                put(x, y, PAPER[k])
        for (x, y) in ((7, 3), (8, 3)):
            put(x, y, PAPER[1])
        put(7, 2, ink)
        put(8, 2, ink)
        mask = [".kkkk.", "kwwwwk", "kwkkwk", "kwwwwk", ".kwwk.", "..kk.."]
        for j, row in enumerate(mask):
            for i, ch in enumerate(row):
                if ch != ".":
                    put(1 + i, 5 + j, ink if ch == "k" else PAPER[3])
        for y in (5, 7, 9, 11):
            for x in range(9, 14):
                if not (y == 11 and x > 11):
                    put(x, y, PAPER[0] if (x + y) % 3 else ink)
        put(4, 12, C("c8302e"))
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for (x, y), c in g.items():
        img.putpixel((x, y), c)
    return img


def journal(g, put, vol, light, base, dark, ink):
    """The expedition journals: a cream numeral plate (I, II, III) with a lit top-left, a strap with a brass
    buckle across the lower cover, a red ribbon bookmark; volume 2 scuffed and stained, volume 3 with a torn
    corner, a water stain and a frayed ribbon."""
    cream = PAPER
    num = R.ink(dark, keep=0.5)
    ribbon = R.soft_ramp("b8322a", 3, spread=0.35)
    for y in range(4, 11):
        for x in range(5, 12):
            k = 3 if x == 5 or y == 4 else 0 if x == 11 or y == 10 else 2
            put(x, y, cream[k])
    strokes = {1: [8], 2: [7, 9], 3: [6, 8, 10]}[vol]
    lo, hi = min(strokes), max(strokes)
    serif = 0 if vol == 3 else 1
    for x in range(lo - serif, hi + 1 + serif):
        put(x, 5, num)
        put(x, 9, num)
    for x in strokes:
        for y in range(5, 10):
            put(x, y, num)
    for x in range(4, 13):
        put(x, 12, dark)
        put(x, 13, base)
    put(12, 12, GILT[3])
    put(12, 13, GILT[1])
    put(10, 14, ribbon[2])
    put(10, 15, ribbon[1])
    put(11, 15, ribbon[0] if vol < 3 else (0, 0, 0, 0))
    if vol >= 2:
        for (x, y) in ((6, 2), (10, 11), (7, 11)):
            put(x, y, light)
        for (x, y) in (((8, 7), (10, 6)) if vol == 2 else ((7, 7), (9, 6))):
            put(x, y, cream[1])
        g.pop((9, 0), None)
        put(9, 1, dark)
        put(14, 6, cream[3])                                  # a loose page sticking out
        put(15, 6, cream[2])
        put(15, 5, ink)
        put(15, 7, ink)
    if vol >= 3:
        for (x, y) in ((12, 0), (13, 0), (13, 1), (12, 1), (14, 1), (14, 2), (13, 2)):
            g.pop((x, y), None)
        for (x, y) in ((11, 0), (11, 1), (12, 2), (13, 3), (14, 3)):
            put(x, y, ink)
        put(12, 3, cream[1])
        for (x, y) in ((6, 11), (7, 11), (5, 13), (8, 3), (4, 8)):
            put(x, y, dark)
        put(11, 15, ribbon[0])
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
