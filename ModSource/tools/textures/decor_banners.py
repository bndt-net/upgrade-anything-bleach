"""Banner cloths in the style of Upgrade Arsenal's flags (World lane's FlagBlock, models by tools/decor_data.py).

    python ModSource/tools/textures/decor_banners.py     textures + tools/preview/decor_banners.png

Each cloth is 28x56 pixels in the top-left of a 64x64 texture (the model maps UV 0..7 x 0..14 onto a 14x28 cloth,
two pixels to the model unit, as UA's flags do): a pale stitched border, hard-edged fold bands, a swallow-tail cut
and one crest. Every crest is drawn here from scratch. The 32x32 inventory icon is the same cloth at half size
under its rail. Hard pixels only: no blur, no anti-aliasing.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from art3 import *  # noqa: E402,F401,F403
from art3 import hval  # noqa: E402

CW, CH = 28, 56
INK = C("17161a")
WHITE = ramp("fbf9f2", "eeeadf", "d9d4c6")
COOL = ramp("f8fbff", "e6edf7", "ccd8ea")
GREEN = ramp("4e9a58", "3a7e46", "2a6236")
NAVY = ramp("34427e", "262f5e", "1a2042")
BLACK = ramp("3a3a44", "26262e", "17171c")
RED = ramp("c8362e", "a62624", "821a1e")
BLUE = ramp("6cb6f8", "3a84e0", "2458b4", "183a80")
GOLD = ramp("f6e2a0", "e4c472", "b8923e")
BONE = ramp("f6f1e2", "dcd2ba", "b0a488")
WOOD = ramp("6a5442", "54412f", "403022", "2e2218")
BRASS = ramp("fde6a0", "e8b860", "c48e3c", "8a5e22")
MAGENTA = C("d8408c")
OUT = C("0e1220")

# Fold bands across the cloth: -1 lit ridge, 0 flat, 1 shaded valley.
FOLDS = [0, 0, 0, 1, 1, 0, 0, -1, -1, 0, 0, 0, 1, 1, 1, 0, 0, 0, -1, -1, 0, 0, 0, 1, 1, 0, 0, 0]


def cloth_mask():
    """The cloth's outline: full width, an inverted V cut out of the bottom edge."""
    m = set()
    for y in range(CH):
        for x in range(CW):
            notch = max(0.0, 8.0 - abs(x - 13.5) * 0.62)
            if y <= CH - 1 - notch:
                m.add((x, y))
    return m


def ring(mask, depth):
    """Pixels of mask within `depth` steps (4-neighbour) of its edge -> {pixel: distance 1..depth}."""
    out, frontier = {}, set()
    for (x, y) in mask:
        if any((x + dx, y + dy) not in mask for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            out[(x, y)] = 1
            frontier.add((x, y))
    for d in range(2, depth + 1):
        nxt = set()
        for (x, y) in frontier:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                p = (x + dx, y + dy)
                if p in mask and p not in out:
                    out[p] = d
                    nxt.add(p)
        frontier = nxt
    return out


def cloth(base, trim, trim2, crest, stripes=None):
    """base: 3 tones light..dark. trim: the border's outer line, trim2 its inner line. crest(s) paints the emblem."""
    s = Sprite(64)
    mask = cloth_mask()
    edge = ring(mask, 2)
    for (x, y) in mask:
        pal = stripes(x, y) if stripes else base
        s.put(x, y, pal[1 + FOLDS[x]])
    crest(s)
    for (x, y), d in edge.items():
        s.put(x, y, trim if d == 1 else trim2)
    for x in range(CW):                                       # the hem that wraps the rail
        if (x, 2) in mask and edge.get((x, 2)) is None:
            s.put(x, 2, base[2])
    for p in list(s.px):
        if p not in mask:
            s.put(p[0], p[1], None)
    return s


def glyph(s, rows, ox, oy, c, scale=1):
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch == "#":
                for dy in range(scale):
                    for dx in range(scale):
                        s.put(ox + i * scale + dx, oy + j * scale + dy, c)


def disc(s, cx, cy, r, c, r0=0.0):
    for y in range(int(cy - r - 1), int(cy + r + 2)):
        for x in range(int(cx - r - 1), int(cx + r + 2)):
            d2 = (x - cx) ** 2 + (y - cy) ** 2
            if r0 * r0 <= d2 <= r * r:
                s.put(x, y, c)


def bars(s, y0, c, widths=(12, 8, 12)):
    for i, w in enumerate(widths):
        x0 = 14 - w // 2
        s.hline(x0, x0 + w - 1, y0 + i * 3, c)


# ---------------------------------------------------------------------------- Gotei 13: numerals in the rhombus
NUM = {
    1: [".........", ".........", ".........", ".........", "#########", ".........", ".........", ".........", "........."],
    2: [".........", ".#######.", ".........", ".........", ".........", ".........", ".........", "#########", "........."],
    3: [".#######.", ".........", ".........", "..#####..", ".........", ".........", ".........", "#########", "........."],
    4: ["#########", "#..#.#..#", "#..#.#..#", "#..#.#..#", "#.#..##.#", "##.....##", "#.......#", "#########", "........."],
    5: ["#########", "....#....", "....#....", ".#######.", "...#...#.", "...#...#.", "..#....#.", "#########", "........."],
    6: ["....#....", "....#....", "#########", ".........", "..#...#..", "..#...#..", ".#.....#.", "#.......#", "........."],
    7: ["...#.....", "...#.....", "...#..###", "######...", "...#.....", "...#.....", "...#....#", "....#####", "........."],
    8: [".........", "...#.#...", "...#.#...", "...#..#..", "..#...#..", "..#....#.", ".#.....#.", "#.......#", "........."],
    9: ["...#.....", "...#.....", "#######..", "...#..#..", "...#..#..", "..#...#..", ".#....#.#", "#.....###", "........."],
    10: ["....#....", "....#....", "....#....", "#########", "....#....", "....#....", "....#....", "....#....", "........."],
}
TEN_SMALL = ["...#...", "...#...", "#######", "...#...", "...#..."]
UNITS_SMALL = {1: ["#######"], 2: ["..###..", ".......", "#######"], 3: [".#####.", ".......", "..###..", ".......", "#######"]}


def gotei(n):
    def crest(s):
        cx, cy = 13.5, 22.0
        for y in range(4, 42):
            for x in range(2, 26):
                d = abs(x - cx) / 11.0 + abs(y - cy) / 16.0
                if d <= 1.0:
                    s.put(x, y, INK if d > 0.80 else WHITE[0])
        if n <= 10:
            glyph(s, NUM[n], 9, 18, INK)
        else:
            unit = UNITS_SMALL[n - 10]
            top = 22 - (5 + 1 + len(unit)) // 2
            glyph(s, TEN_SMALL, 10, top, INK)
            glyph(s, unit, 10, top + 6, INK)
        bars(s, 41, INK, widths=(12, 8))
    return cloth(WHITE, INK, WHITE[2], crest)


# ---------------------------------------------------------------------------- the other crests
def quincy():
    def crest(s):
        cx, cy = 13.5, 21.0
        pts = []
        for k in range(10):
            a = math.radians(-90 + 36 * k)
            r = 10.5 if k % 2 == 0 else 4.2
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        star = poly_set(pts)
        for (x, y) in star:
            s.put(x, y, BLUE[1])
        for (x, y) in star:                                   # hard two-tone facets: the lower right of each point is deep
            if (x + 1, y) not in star or (x, y + 1) not in star:
                s.put(x, y, BLUE[3])
            elif (x - 1, y) not in star or (x, y - 1) not in star:
                s.put(x, y, BLUE[0])
        disc(s, cx, cy, 2.2, COOL[0])
        bars(s, 37, BLUE[2])
    return cloth(COOL, BLUE[2], BLUE[0], crest)


def las_noches():
    def crest(s):
        cx, cy = 13.5, 23.0
        disc(s, cx, cy, 9.6, INK, r0=8.2)                     # the ring
        disc(s, cx, cy, 6.0, INK)                             # the Hollow hole
        disc(s, cx, cy, 3.4, C("05050a"))
        for y in range(6, 13):                                # the crescent moon over it
            for x in range(8, 20):
                a = (x - 13.5) ** 2 + (y - 9.5) ** 2 <= 10.5
                b = (x - 13.5) ** 2 + (y - 7.6) ** 2 <= 9.5
                if a and not b:
                    s.put(x, y, INK)
        for i, x0 in enumerate((7, 12, 17)):                  # three fangs under it
            for j in range(6):
                w = 4 - (j * 2 + 1) // 3
                for x in range(x0 + (4 - w) // 2, x0 + (4 - w) // 2 + w):
                    s.put(x, 36 + j, INK)
    return cloth(WHITE, INK, BONE[2], crest)


SHOP_GLYPHS = [["###", ".#.", "###", "#.#"], ["#.#", "###", ".#.", "#.#"], ["###", "#.#", "###", ".#."]]


def urahara_shop():
    """Green and white stripes, as on the shopkeeper's hat, and a label with three brushed characters."""
    def stripes(x, y):
        return GREEN if (x // 4) % 2 == 0 else WHITE

    def crest(s):
        s.rect(7, 9, 20, 41, WHITE[0])
        for y in range(9, 42):
            s.put(7, y, INK)
            s.put(20, y, INK)
        s.hline(7, 20, 9, INK)
        s.hline(7, 20, 41, INK)
        for i, g in enumerate(SHOP_GLYPHS):
            glyph(s, g, 11, 12 + i * 10, INK, scale=2)
    return cloth(GREEN, WHITE[0], GREEN[2], crest, stripes=stripes)


def shiba():
    """The whirlpool crest of the Shiba clan in white on indigo."""
    def crest(s):
        cx, cy = 13.5, 21.0
        for y in range(8, 35):
            for x in range(1, 27):
                dx, dy = x - cx, y - cy
                r = math.hypot(dx, dy)
                if r > 10.6:
                    continue
                if r > 9.4:
                    s.put(x, y, GOLD[1])
                    continue
                if r < 1.2:
                    s.put(x, y, WHITE[0])
                    continue
                t = (r - 3.0 * (math.atan2(dy, dx) / (2 * math.pi))) % 3.0
                if t < 1.4 and r < 8.6:
                    s.put(x, y, WHITE[0])
        bars(s, 37, GOLD[1])
    return cloth(NAVY, GOLD[1], GOLD[2], crest)


def substitute():
    """The Substitute's mark: a skull over crossed bars in a pentagon."""
    def crest(s):
        cx, cy = 13.5, 22.0
        pts = [(cx, cy - 13), (cx + 11, cy - 4), (cx + 7, cy + 12), (cx - 7, cy + 12), (cx - 11, cy - 4)]
        inner = [(cx, cy - 11), (cx + 9, cy - 3), (cx + 6, cy + 10), (cx - 6, cy + 10), (cx - 9, cy - 3)]
        outer_set, inner_set = poly_set(pts), poly_set(inner)
        for p in outer_set - inner_set:
            s.put(p[0], p[1], BONE[0])
        for i in range(-7, 8):                                # crossed bars
            for w in (0, 1):
                for (x, y) in ((cx + i, cy + i + w), (cx + i, cy - i + w)):
                    if (int(round(x)), int(round(y))) in inner_set:
                        s.put(int(round(x)), int(round(y)), BONE[1])
        disc(s, cx, cy - 1.5, 4.6, BONE[0])                   # the skull
        s.rect(11, 23, 16, 26, BONE[0])
        for (x, y) in [(11, 20), (12, 20), (11, 21), (12, 21), (15, 20), (16, 20), (15, 21), (16, 21), (13, 23), (14, 23)]:
            s.put(x, y, INK)
        for x in (12, 14, 16):
            s.put(x, 26, INK)
            s.put(x, 25, INK)
        bars(s, 39, BONE[1], widths=(10,))
    return cloth(BLACK, BONE[0], BONE[2], crest)


BUTTERFLY = [
    "..#.......",
    "...#......",
    "#..#####..",
    "#.#######.",
    "##########",
    "##########",
    "###rr#####",
    "##rrr####.",
    "########..",
    "#######...",
    "######....",
    "#####.....",
    "#.####....",
    "#.#####...",
    "#..####...",
    "....##....",
    "....#.....",
]


def hell_butterfly():
    def crest(s):
        for j, row in enumerate(BUTTERFLY):
            for i, ch in enumerate(row):
                if ch == ".":
                    continue
                c = INK if ch == "#" else MAGENTA
                s.put(14 + i, 13 + j, c)
                s.put(13 - i, 13 + j, c)
        bars(s, 36, INK)
    return cloth(RED, INK, GOLD[1], crest)


# ---------------------------------------------------------------------------- fittings and icons
def banner_brass():
    s = Sprite(16)
    for y in range(16):
        for x in range(16):
            lvl = 1 + (1 if (x + y) > 15 else 0) + (1 if hval(x // 2, y // 2, 71) > 0.8 else 0)
            if x == 0 or y == 0:
                lvl = 0
            if x == 15 or y == 15:
                lvl = 3
            s.put(x, y, BRASS[min(3, lvl)])
    return s


def banner_stone():
    pal = ramp("b8b7b0", "9e9d96", "85847d", "6c6b65", "54534e")
    s = Sprite(16)
    for y in range(16):
        for x in range(16):
            h = hval(x, y, 73)
            lvl = 2 + (1 if h < 0.15 else 0) - (1 if h > 0.85 else 0)
            if x == 0 or y == 0:
                lvl = 0
            if x == 15 or y == 15:
                lvl = 4
            s.put(x, y, pal[lvl])
    return s


def icon(spr):
    """32x32 inventory icon: the cloth at half size (the pixel of each 2x2 that stands out most from its neighbours
    is kept, so 1px crest strokes survive) hung under a rail."""
    s = Sprite(32)
    for y in range(CH // 2):
        for x in range(CW // 2):
            block = [spr.get(2 * x + dx, 2 * y + dy) for dy in (0, 1) for dx in (0, 1)]
            solid = [c for c in block if c is not None]
            if len(solid) < 2:
                continue
            avg = [sum(c[i] for c in solid) / len(solid) for i in range(3)]
            best = max(solid, key=lambda c: sum(abs(c[i] - avg[i]) for i in range(3)))
            counts = {c: solid.count(c) for c in solid}
            common = max(counts, key=counts.get)
            s.put(9 + x, 3 + y, common if counts[common] >= 3 else best)
    s.hline(7, 24, 1, WOOD[0])
    s.hline(7, 24, 2, WOOD[2])
    for x in (6, 25):
        s.put(x, 1, BRASS[0])
        s.put(x, 2, BRASS[2])
    s.outline(OUT)
    return s


BANNERS = {"quincy_banner": quincy, "las_noches_banner": las_noches, "urahara_shop_banner": urahara_shop,
           "shiba_banner": shiba, "substitute_banner": substitute, "hell_butterfly_banner": hell_butterfly}


def main():
    cloths = {name: fn() for name, fn in BANNERS.items()}
    for n in range(1, 14):
        cloths[f"gotei_banner_{n}"] = gotei(n)
    for name, spr in cloths.items():
        spr.save(os.path.join(BLOCK_DIR, name + ".png"))
    banner_brass().save(os.path.join(BLOCK_DIR, "banner_brass.png"))
    banner_stone().save(os.path.join(BLOCK_DIR, "banner_stone.png"))
    icons = {name: icon(spr) for name, spr in cloths.items() if not name.startswith("gotei_banner_")}
    icons["gotei_banner"] = icon(cloths["gotei_banner_13"])
    for name, spr in icons.items():
        spr.save(os.path.join(ITEM_DIR, name + ".png"))

    from PIL import Image
    order = list(BANNERS) + [f"gotei_banner_{n}" for n in range(1, 14)]
    scale, pad = 5, 8
    cols = 10
    rows_n = (len(order) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * (CW * scale + pad) + pad, rows_n * (CH * scale + pad) + pad + 32 * 4 + pad), (60, 62, 70, 255))
    for k, name in enumerate(order):
        im = cloths[name].image().crop((0, 0, CW, CH)).resize((CW * scale, CH * scale), Image.NEAREST)
        sheet.alpha_composite(im, (pad + (k % cols) * (CW * scale + pad), pad + (k // cols) * (CH * scale + pad)))
    for k, (name, spr) in enumerate(icons.items()):
        im = spr.image().resize((32 * 4, 32 * 4), Image.NEAREST)
        sheet.alpha_composite(im, (pad + k * (32 * 4 + pad), rows_n * (CH * scale + pad) + pad))
    sheet.save(os.path.join(PREVIEW_DIR, "decor_banners.png"))
    print("banner textures:", len(cloths), "icons:", len(icons))


if __name__ == "__main__":
    main()
