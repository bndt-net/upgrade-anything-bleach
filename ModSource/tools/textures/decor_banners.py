"""Banner cloths in the style of Upgrade Arsenal's flags (World lane's FlagBlock, models by tools/decor_data.py).

    python ModSource/tools/textures/decor_banners.py     textures + tools/preview/decor_banners.png

Each cloth is 28x56 pixels in the top-left of a 64x64 texture (the model maps UV 0..7 x 0..14 onto a 14x28 cloth,
two pixels to the model unit, as UA's flags do). Refresh style (STYLE.md): the cloth hangs in soft vertical folds
(a smooth fold profile quantised onto a soft ramp, lit from the top-left), with a crisp two-line border and one
crest. Every banner has its own cut (swallow tail, point, fringe, torn hem, noren strips, three tails, scallops)
so the inventory icons differ in silhouette, not only colour. The thirteen Gotei banners carry the squad numeral
in the rhombus, the squad flower under it and a border in the flower's colour, so each squad reads at a glance.
The 32x32 inventory icon is the same cloth at half size under its own rail. Hard pixels only.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from art3 import *  # noqa: E402,F401,F403
import refresh as R  # noqa: E402

CW, CH = 28, 56


def sr(base, n=6, spread=0.30, at=None, hue=0.03):
    return R.soft_ramp(C(base), n, spread, hue=hue, at=at)


INK = C("1c1a22")
WHITE = sr("e9e4d6", 6, 0.22, at=3)        # dark..light cloth shades
COOL = sr("e3eaf4", 6, 0.22, at=3)
GREEN = sr("3f8a4c", 6, 0.30)
NAVY = sr("2a3466", 6, 0.32)
BLACK = sr("2e2e38", 6, 0.35)
RED = sr("b0302c", 6, 0.30, hue=0.008)
BLUE = sr("3a84e0", 6, 0.40)
GOLD = sr("e0bc66", 6, 0.35)
BONE = sr("e2d8c0", 6, 0.25)
WOOD = sr("5a4532", 5, 0.35)
BRASS = sr("d8a850", 6, 0.45)
MAGENTA = C("d8408c")


# ---------------------------------------------------------------------------- cuts
def cloth_mask(cut="swallow"):
    """The cloth's outline. Every banner has its own cut so the icons differ in silhouette."""
    m = set()
    for y in range(CH):
        for x in range(CW):
            fx = x - 13.5
            if cut == "swallow":                       # inverted V out of the bottom edge
                ok = y <= CH - 1 - max(0.0, 8.0 - abs(fx) * 0.62)
            elif cut == "point":                       # one point at the bottom
                ok = y <= CH - 10 + (9 - abs(fx) * 0.66)
            elif cut == "fringe":                      # straight hem, then a fringe of cords
                ok = y <= CH - 7 or (y <= CH - 2 and x % 3 != 2 and 1 <= x <= CW - 2)
            elif cut == "torn":                        # ragged, torn hem
                ok = y <= CH - 8 + [0, -2, 1, 3, 2, -1, -3, 0, 2, 4, 1, -2, 0, 3, 3, 0, -2, 1, 4, 2, -1, -3, -1, 2, 3, 0, -2, 0][x]
            elif cut == "noren":                       # a shop curtain split into three strips
                ok = y <= CH - 5 and not (y >= 39 and x in (9, 18))
            elif cut == "tails":                       # three short tails
                ph = (x % 9.33) / 9.33
                ok = y <= CH - 7 + int(round(6 * (1 - abs(ph - 0.5) * 2)))
            elif cut == "scallop":                     # a scalloped hem
                ok = (x - (x // 7) * 7 - 3.0) ** 2 + (y - (CH - 9)) ** 2 <= 16 or y <= CH - 9
            else:
                ok = True
            if ok:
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


def fold_value(x, y):
    """Soft folds: a smooth profile across the width (ridges every ~7 px), lit from the top-left."""
    v = 0.5 + 0.5 * math.cos(2 * math.pi * (x - 2.0) / 7.0 + 0.35 * math.sin(y / 9.0))
    return v - 0.55 * x / CW - 0.45 * y / CH


def cloth(base, trim, trim2, crest, stripes=None, cut="swallow"):
    """base: a soft ramp, dark..light. trim: the border's outer line, trim2 its inner line.
    stripes(x, y) may return another ramp for some pixels. crest(s) paints the emblem."""
    s = Sprite(64)
    mask = cloth_mask(cut)
    edge = ring(mask, 2)
    vals = {p: fold_value(*p) for p in mask}
    groups = {}
    for p in mask:
        rp = stripes(*p) if stripes else base
        groups.setdefault(id(rp), (rp, {}))[1][p] = vals[p]
    for rp, vs in groups.values():
        R.quantise(s, vs, rp, (1, 2, 3, 4, 5), (1, 3, 5, 4, 2))
    s.base = {c for rp, _ in groups.values() for c in rp}
    plain = Sprite(64)
    plain.px = dict(s.px)
    crest(s)
    for spr in (s, plain):
        for (x, y), d in edge.items():
            spr.put(x, y, trim if d == 1 else trim2)
        for x in range(CW):                                   # the hem that wraps the rail
            if (x, 3) in mask and edge.get((x, 3)) is None:
                spr.put(x, 3, base[1])
        for p in list(spr.px):
            if p not in mask:
                spr.put(p[0], p[1], None)
    s.plain = plain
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


def disc_set(cx, cy, r, r0=0.0):
    return {(x, y) for y in range(int(cy - r - 1), int(cy + r + 2)) for x in range(int(cx - r - 1), int(cx + r + 2))
            if r0 * r0 <= (x - cx) ** 2 + (y - cy) ** 2 <= r * r}


def bars(s, y0, c, widths=(12, 8, 12)):
    for i, w in enumerate(widths):
        x0 = 14 - w // 2
        s.hline(x0, x0 + w - 1, y0 + i * 3, c)


def part(s, pts, rp, lo=1, hi=4):
    """One crest part, softly shaded from the top-left on its own ramp, with its lit and shaded edge."""
    pts = set(pts)
    R.soft_shade(s, pts, rp, lo, hi)
    R.rim_light(s, pts, rp)
    R.shade_edge(s, pts, rp)
    return pts


def ink_ring(s, parts):
    """Crisp outline around crest parts, drawn on the cloth: each part's own ink."""
    allp = set()
    for pts, _ in parts:
        allp |= pts
    for pts, rp in parts:
        ic = R.ink(rp[0])
        for (x, y) in pts:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (x + dx, y + dy)
                if q not in allp:
                    s.put(q[0], q[1], ic)


# ---------------------------------------------------------------------------- Gotei 13: numeral, rhombus and flower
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
TEN_SMALL = ["...#...", "...#...", "#######", "...#...", "..."]
UNITS_SMALL = {1: ["#######"], 2: ["..###..", ".......", "#######"], 3: [".#####.", "..###..", "#######"]}

LEAF = sr("4f8a3a", 6, 0.35)
# Squad flowers (the division insignia): petal colour, second colour, border colour.
SQUAD = {
    1: ("chrysanthemum", sr("e0b040", 6, 0.40), sr("b87420", 6, 0.35), C("b8862a")),
    2: ("pasque flower", sr("9a78d0", 6, 0.38), sr("f0cc40", 6, 0.35), C("7a5ab0")),
    3: ("marigold", sr("f08a2a", 6, 0.38), sr("8a4a1c", 6, 0.35), C("d8701c")),
    4: ("gentian", sr("3a5ad0", 6, 0.40), sr("f4f0e0", 6, 0.25), C("2c46b0")),
    5: ("lily of the valley", sr("f2efe4", 6, 0.28), LEAF, C("3c8a3a")),
    6: ("camellia", sr("d0302c", 6, 0.38), sr("f2cc40", 6, 0.35), C("b8242a")),
    7: ("iris", sr("5a3ea0", 6, 0.40), sr("f2c83a", 6, 0.35), C("4a2e90")),
    8: ("bird of paradise", sr("f2862a", 6, 0.38), sr("3a6ad0", 6, 0.40), C("d8487a")),
    9: ("white poppy", sr("f0ede4", 6, 0.28), sr("3a3a48", 6, 0.40), C("525868")),
    10: ("daffodil", sr("f6e070", 6, 0.32), sr("f0a020", 6, 0.38), C("e0b81c")),
    11: ("yarrow", sr("eec8c8", 6, 0.30), sr("9a4a4a", 6, 0.35), C("8a3a2a")),
    12: ("thistle", sr("b048b8", 6, 0.40), sr("5a8a3a", 6, 0.35), C("8a2a98")),
    13: ("snowdrop", sr("f4f6fa", 6, 0.26), LEAF, C("4aaac8")),
}

# Flowers as grids: p/q petals (q one step darker), c centre or second colour, g/h leaf and stem (h darker).
FLOWER_GRID = {
    2: ["....c..c.c.....",
        "...p.ccccc.q...",
        "..pp..ccc..qq..",
        "..ppp.ccc.qqq..",
        "..pppp.c.qqqq..",
        "...pppp.qqqq...",
        "...ppppqqqqq...",
        "....pppqqqq....",
        ".....ppqqq.....",
        ".......g.......",
        ".g.....g.....h.",
        ".gg....g....hh.",
        "..gg...g...hh..",
        "...ggggggggh..."],
    4: ["..p.p.....p.p..",
        "..ppq.....ppq..",
        "..ppq.p.p.ppq..",
        "..ppq.ppq.ppq..",
        "...pq.ppq.pq...",
        "...pq.ppq.pq...",
        "...gg.ppq.gg...",
        "....g.ppq.h....",
        "....g.ggh.h....",
        ".gg.g..g..h.hh.",
        "..ggg..g..hhh..",
        "...ggg.g.hhh...",
        ".....ggghh....."],
    5: ["...ggggg.......",
        "..g.....gg.....",
        ".g..p.....g....",
        ".g.ppp.p...g...",
        ".g.p.p.pq..p...",
        "g..p.p.p.qppq..",
        "gh......q.pq...",
        "ghh.......p.q..",
        ".ghh...........",
        ".ghhh..........",
        "..ghhh.........",
        "..gghh.........",
        "...ghh.........",
        "....gh........."],
    7: ["......pq.......",
        ".....ppqq......",
        "..p..ppqq..q...",
        ".ppp.ppqq.qqq..",
        "pppcc.pq.ccqqq.",
        "pppccc..cccqqq.",
        ".ppp.cccc..qq..",
        "..pp..pq...q...",
        "...p..g....q...",
        ".g....g....h...",
        ".gg...g...hh...",
        "..g...g...h....",
        "..gg..g..hh....",
        "...g..g..h....."],
    8: ["........p......",
        ".......ppq.....",
        "......ppqq..p..",
        "...p..pqq..pq..",
        "...ppppqq.ppq..",
        "....pppqqpqq...",
        "..ccccccccccc..",
        ".cccccccccccc..",
        "..hhhhhhhhh....",
        "....hhg........",
        "......g........",
        "......g........",
        "......g........",
        "......g........"],
    9: ["...pp...qq.....",
        "..pppp.qqqq....",
        ".ppppp.qqqqq...",
        ".pppp.c.qqqq...",
        ".ppp.ccc.qqq...",
        ".pppp.c.qqqq...",
        "..pppp.qqqq....",
        "...ppppqqq.....",
        ".....ppqq......",
        ".......g.......",
        ".......g.......",
        "..gg...g...hh..",
        "...gg..g..hh...",
        "....gggggh....."],
    10: ["......pp.......",
         "..p...pq...q...",
         "..pp..pq..qq...",
         "...ppcccccqq...",
         "....ccccccc....",
         ".ppcccccccccqq.",
         "pppcccccccccqqq",
         ".ppcccccccccqq.",
         "....ccccccc....",
         "...pp.ccc.qq...",
         "..pp...g...qq..",
         ".......g.......",
         ".gg....g....hh.",
         "..ggg..g..hhh.."],
    11: ["....p.p.q......",
         "..p.ppcpqq.q...",
         ".ppcpppqqcqqq..",
         "pppppcpqqqqqcq.",
         ".pcpppqqcqqqq..",
         "..ppp.qq..qq...",
         "....g..g..h....",
         ".....g.g.h.....",
         "......ggh......",
         ".......g.......",
         "..g.g..g..h.h..",
         "...ggg.g.hhh...",
         "....g.ggh..h...",
         ".......g......."],
    12: ["..p...p...q....",
         "...p..pq.q.....",
         ".p.pp.pqqq.q...",
         "..ppppppqqqq...",
         "...pppppqqq....",
         "...cccccccc....",
         "..cccccccccc...",
         ".c.cccccccc.c..",
         "...cccccccc....",
         "....cccccc.....",
         "......g........",
         ".gg...g....hh..",
         "..ggg.g..hhh...",
         "....gggghh....."],
    13: [".......ggg.....",
         "......g...g....",
         ".....g.....g...",
         "....g.......g..",
         "....g.......pq.",
         "....g......ppqq",
         "....g......ppqq",
         "...hg.....pppqq",
         "..hhg.....pp.qq",
         "..hhg.....p.c.q",
         ".hhhg..........",
         ".hhgg..........",
         ".hhg...........",
         "..hg..........."],
}


def flower(s, n, ox, oy):
    """Paint squad n's flower with its top-left corner at (ox, oy) (15x14 box)."""
    _, pet, sec, _ = SQUAD[n]
    pts = {"p": set(), "q": set(), "c": set(), "g": set(), "h": set()}
    if n == 5:                                          # lily of the valley: bells hanging off an arched stem
        stem = [(3, y) for y in range(3, 14)] + [(4, 2), (4, 1), (5, 0), (6, 0), (7, 0), (8, 0), (9, 1), (10, 1),
                                                 (11, 2), (12, 3), (12, 4), (6, 1), (9, 2), (9, 3), (9, 4)]
        stem += [(12, 5), (12, 6), (12, 7)]
        pts["g"] |= {(ox + x, oy + y) for (x, y) in stem}
        for (bx, by) in ((5, 2), (8, 5), (11, 8)):
            for (dx, dy) in ((0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1), (0, 2), (2, 2)):
                pts["p" if dx < 2 else "q"].add((ox + bx + dx, oy + by + dy))
        leaf = [(0, 6), (1, 5), (1, 6), (1, 7), (0, 7), (0, 8), (1, 8), (2, 8), (0, 9), (1, 9), (2, 9), (0, 10), (1, 10),
                (2, 10), (1, 11), (2, 11), (2, 12), (2, 7), (2, 6), (2, 13)]
        pts["h"] |= {(ox + x, oy + y) for (x, y) in leaf}
    elif n in (1, 3, 6, 9):
        cx, cy = ox + 7.0, oy + 6.5
        for y in range(oy, oy + 14):
            for x in range(ox, ox + 15):
                dx, dy = x - cx, y - cy
                r = math.hypot(dx, dy)
                a = math.atan2(dy, dx)
                if n == 1:                              # chrysanthemum: a scalloped disc of 16 petals
                    edge = 6.7 - 1.0 * abs(math.sin(8 * a))
                    if r <= 1.6:
                        pts["c"].add((x, y))
                    elif r <= edge:
                        pts["p" if int((a + math.pi) / (2 * math.pi) * 16) % 2 == 0 else "q"].add((x, y))
                elif n == 3:                            # marigold: a dark eye and pointed rays
                    if r <= 2.4:
                        pts["c"].add((x, y))
                    else:
                        k = (a + math.pi) / (2 * math.pi) * 12
                        off = abs(k - math.floor(k) - 0.5)
                        if r <= 7.0 and off < 0.40 - (r - 2.4) * 0.065:
                            pts["p" if int(k) % 2 == 0 else "q"].add((x, y))
                elif n == 9:                            # white poppy: four broad petals round a dark seed head
                    cy2 = oy + 5.5
                    r = math.hypot(dx, y - cy2)
                    a = math.atan2(y - cy2, dx)
                    k = (a + math.pi / 4) / (2 * math.pi) * 4
                    off = abs(k - math.floor(k) - 0.5)
                    if r <= 1.8:
                        pts["c"].add((x, y))
                    elif y <= oy + 10 and r <= 4.0 + 1.6 * math.cos(off * math.pi):
                        pts["p" if int(k) % 2 == 0 else "q"].add((x, y))
                else:                                   # camellia: five broad round petals, gold boss
                    if r <= 2.0:
                        pts["c"].add((x, y))
                    else:
                        k = (a + math.pi / 2) / (2 * math.pi) * 5
                        off = abs(k - math.floor(k) - 0.5)
                        if r <= 5.2 + 1.4 * math.cos(off * math.pi):
                            pts["p" if int(k) % 2 == 0 else "q"].add((x, y))
        if n == 9:                                      # stem and two leaves under the poppy
            for y in range(oy + 11, oy + 14):
                pts["g"].add((ox + 7, y))
            pts["g"] |= {(ox + 4, oy + 12), (ox + 5, oy + 12), (ox + 5, oy + 13), (ox + 6, oy + 13)}
            pts["h"] |= {(ox + 10, oy + 12), (ox + 9, oy + 12), (ox + 9, oy + 13), (ox + 8, oy + 13)}
        if n == 6:                                      # two leaves under the camellia
            for (x, y) in [(ox + 1, oy + 12), (ox + 2, oy + 12), (ox + 2, oy + 13), (ox + 3, oy + 13), (ox + 4, oy + 13)]:
                if all((x, y) not in v for v in pts.values()):
                    pts["g"].add((x, y))
            for (x, y) in [(ox + 13, oy + 12), (ox + 12, oy + 12), (ox + 12, oy + 13), (ox + 11, oy + 13), (ox + 10, oy + 13)]:
                if all((x, y) not in v for v in pts.values()):
                    pts["h"].add((x, y))
    else:
        for j, row in enumerate(FLOWER_GRID[n]):
            for i, ch in enumerate(row):
                if ch in pts:
                    pts[ch].add((ox + i, oy + j))
    ramps = {"p": pet, "q": pet, "c": sec, "g": LEAF, "h": LEAF}
    span = {"p": (3, 5), "q": (1, 3), "c": (1, 4), "g": (2, 4), "h": (1, 3)}
    if n in (5, 13):
        ramps["c"] = LEAF
    parts = []
    for k in ("g", "h", "p", "q", "c"):
        if pts[k]:
            lo, hi = span[k]
            R.soft_shade(s, pts[k], ramps[k], lo, hi)
            parts.append((pts[k], ramps[k]))
    allp = set().union(*[p for p, _ in parts])
    R.rim_light(s, pts["p"] | pts["q"], pet)
    ink_ring(s, parts)
    return allp


def gotei(n):
    _, _, _, border = SQUAD[n]

    def crest(s):
        cx, cy = 13.5, 15.5
        for y in range(3, 30):
            for x in range(2, 26):
                d = abs(x - cx) / 10.0 + abs(y - cy) / 12.0
                if d <= 1.0:
                    s.put(x, y, INK if d > 0.83 else WHITE[5] if d < 0.62 else WHITE[4])
        if n <= 10:
            glyph(s, NUM[n], 9, 11, INK)
        else:
            unit = UNITS_SMALL[n - 10]
            top = 15 - (5 + 1 + len(unit)) // 2
            glyph(s, TEN_SMALL, 10, top, INK)
            glyph(s, unit, 10, top + 6, INK)
        flower(s, n, 6, 31)
    bord = R.soft_ramp(border, 4, 0.30)
    return cloth(WHITE, INK, bord[2], crest, cut="swallow")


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
        part(s, star, BLUE, 1, 4)
        for (x, y) in star:                                   # facets: the lower right of each point is deep
            if (x + 1, y) not in star or (x, y + 1) not in star:
                s.put(x, y, BLUE[1])
        ink_ring(s, [(star, BLUE)])
        disc(s, cx, cy, 2.2, COOL[5])
        bars(s, 37, BLUE[2], widths=(12, 8))
    return cloth(COOL, BLUE[1], BLUE[3], crest, cut="point")


def las_noches():
    def crest(s):
        cx, cy = 13.5, 23.0
        disc(s, cx, cy, 9.6, INK, r0=8.2)                     # the ring
        hole = disc_set(cx, cy, 6.0)
        for (x, y) in hole:                                   # the Hollow hole: a void with a shaded lip
            s.put(x, y, C("0c0b10") if (x - cx + 0.7) ** 2 + (y - cy + 0.7) ** 2 <= 24 else INK)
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
    return cloth(WHITE, INK, BONE[1], crest, cut="torn")


SHOP_GLYPHS = [["###", ".#.", "###", "#.#"], ["#.#", "###", ".#.", "#.#"], ["###", "#.#", "###", ".#."]]


def urahara_shop():
    """Green and white stripes, as on the shopkeeper's hat, a label with three brushed characters, and the
    lower half split into a shop curtain's three strips."""
    def stripes(x, y):
        return GREEN if (x // 4) % 2 == 0 else WHITE

    def crest(s):
        lab = {(x, y) for x in range(7, 21) for y in range(6, 38)}
        part(s, lab, WHITE, 3, 5)
        for y in range(6, 38):
            s.put(7, y, INK)
            s.put(20, y, INK)
        s.hline(7, 20, 6, INK)
        s.hline(7, 20, 37, INK)
        for i, g in enumerate(SHOP_GLYPHS):
            glyph(s, g, 11, 9 + i * 9, INK, scale=2)
    return cloth(GREEN, INK, GREEN[1], crest, stripes=stripes, cut="noren")


def shiba():
    """The whirlpool crest of the Shiba clan in white on indigo, a gold fringe below."""
    def crest(s):
        cx, cy = 13.5, 21.0
        ringp, swirl = set(), set()
        for y in range(8, 35):
            for x in range(1, 27):
                dx, dy = x - cx, y - cy
                r = math.hypot(dx, dy)
                if r > 10.6:
                    continue
                if r > 9.4:
                    ringp.add((x, y))
                    continue
                t = (r - 3.0 * (math.atan2(dy, dx) / (2 * math.pi))) % 3.0
                if r < 1.2 or (t < 1.4 and r < 8.6):
                    swirl.add((x, y))
        part(s, ringp, GOLD, 2, 4)
        part(s, swirl, WHITE, 3, 5)
        bars(s, 37, GOLD[3], widths=(12, 8))
    return cloth(NAVY, GOLD[1], GOLD[3], crest, cut="fringe")


def substitute():
    """The Substitute's mark: a skull over crossed bars in a pentagon."""
    def crest(s):
        cx, cy = 13.5, 22.0
        pts = [(cx, cy - 13), (cx + 11, cy - 4), (cx + 7, cy + 12), (cx - 7, cy + 12), (cx - 11, cy - 4)]
        inner = [(cx, cy - 11), (cx + 9, cy - 3), (cx + 6, cy + 10), (cx - 6, cy + 10), (cx - 9, cy - 3)]
        outer_set, inner_set = poly_set(pts), poly_set(inner)
        part(s, outer_set - inner_set, BONE, 2, 5)
        xbar = set()
        for i in range(-7, 8):                                # crossed bars
            for w in (0, 1):
                for (x, y) in ((cx + i, cy + i + w), (cx + i, cy - i + w)):
                    if (int(round(x)), int(round(y))) in inner_set:
                        xbar.add((int(round(x)), int(round(y))))
        part(s, xbar, BONE, 1, 3)
        skull = disc_set(cx, cy - 1.5, 4.6) | {(x, y) for x in range(11, 17) for y in range(23, 27)}
        part(s, skull, BONE, 2, 5)
        for (x, y) in [(11, 20), (12, 20), (11, 21), (12, 21), (15, 20), (16, 20), (15, 21), (16, 21), (13, 23), (14, 23)]:
            s.put(x, y, INK)
        for x in (12, 14, 16):
            s.put(x, 26, INK)
            s.put(x, 25, INK)
        bars(s, 39, BONE[2], widths=(10,))
    return cloth(BLACK, BONE[3], BONE[1], crest, cut="tails")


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
        wing = sr("2c2230", 4, 0.35)
        for j, row in enumerate(BUTTERFLY):
            for i, ch in enumerate(row):
                if ch == ".":
                    continue
                if ch == "#":
                    c = wing[0]
                    if j < len(BUTTERFLY) - 1 and i > 0 and (j == 0 or BUTTERFLY[j - 1][i] == "."):
                        c = wing[2]
                else:
                    c = MAGENTA
                s.put(14 + i, 13 + j, c)
                s.put(13 - i, 13 + j, c)
        bars(s, 36, INK, widths=(12, 8))
    return cloth(RED, INK, GOLD[3], crest, cut="scallop")


# ---------------------------------------------------------------------------- fittings and icons
def banner_brass():
    """Polished brass plate: a soft gradient from the top-left inside a crisp lit and shaded frame."""
    s = R.Tile(16)
    vals = {(x, y): -(x + y) + 3.0 * R.field(71)[(x, y)] for y in range(16) for x in range(16)}
    R.quantise(s, vals, BRASS, (1, 2, 3, 4), (2, 4, 4, 2))
    for i in range(16):
        s.put(i, 0, BRASS[5])
        s.put(0, i, BRASS[5])
        s.put(i, 15, BRASS[0])
        s.put(15, i, BRASS[0])
    s.put(15, 0, BRASS[3])
    s.put(0, 15, BRASS[3])
    for (x, y) in ((3, 3), (12, 3), (3, 12), (12, 12)):        # four rivets
        s.put(x, y, BRASS[5])
        s.put(x + 1, y, BRASS[3])
        s.put(x, y + 1, BRASS[3])
        s.put(x + 1, y + 1, BRASS[1])
    return s


def banner_stone():
    """Dressed stone base: soft blotches inside a lit and shaded frame."""
    pal = sr("9e9d96", 6, 0.30)
    s = R.soft_tile(pal, 73, shades=(1, 2, 3, 4), weights=(2, 4, 4, 2))
    R.dots(s, pal, 74, 4)
    for i in range(16):
        s.put(i, 0, pal[5])
        s.put(0, i, pal[5])
        s.put(i, 15, pal[0])
        s.put(15, i, pal[0])
        s.put(i, 1, pal[4]) if 0 < i < 15 else None
        s.put(14, i, pal[1]) if 0 < i < 15 else None
    return s


RAILS = {   # icon rail per banner: (ramp, end-cap ramp)
    "quincy_banner": (sr("c8d4e4", 5, 0.4), BLUE),
    "las_noches_banner": (BONE, BONE),
    "shiba_banner": (GOLD, GOLD),
    "substitute_banner": (BLACK, BONE),
}


def _mini(rows, pal, s, ox, oy):
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch in pal:
                s.put(ox + i, oy + j, pal[ch])


def _icon_crest(s, name, ox, oy):
    """The crest redrawn at icon size (the cloth is 14x28 here, origin ox, oy): crisp strokes that read at 1x."""
    if name == "gotei_banner":
        for y in range(1, 15):
            for x in range(0, 14):
                d = abs(x - 6.5) / 5.6 + abs(y - 7.5) / 6.6
                if d <= 1.0:
                    s.put(ox + x, oy + y, INK if d > 0.78 else WHITE[5])
        _mini(["..#..", "#####", "..#..", ".###.", "#####"], {"#": INK}, s, ox + 5, oy + 5)
        s.hline(ox + 3, ox + 10, oy + 17, INK)
        s.hline(ox + 4, ox + 9, oy + 19, INK)
        cl = {(x, y) for (x, y) in s.px if ox <= x < ox + 14 and y >= oy}
        acc = R.soft_ramp(SQUAD[13][3], 4, 0.30)[2]
        for (p_, d) in ring(cl, 2).items():
            if d == 2:
                s.put(p_[0], p_[1], acc)
    elif name == "hell_butterfly_banner":
        wing = sr("2c2230", 4, 0.35)
        _mini(["..#.....#..",
               "...#...#...",
               "####.#.####",
               "#mm##l##mm#",
               "#mm##l##mm#",
               ".####l####.",
               "..###l###..",
               ".####l####.",
               ".##..l..##."], {"#": wing[0], "m": MAGENTA, "l": wing[2]}, s, ox + 1, oy + 5)
        s.hline(ox + 3, ox + 10, oy + 18, INK)
        s.hline(ox + 4, ox + 9, oy + 20, INK)
    elif name == "las_noches_banner":
        disc(s, ox + 6.5, oy + 10.5, 4.8, INK, r0=3.9)
        disc(s, ox + 6.5, oy + 10.5, 2.6, C("0c0b10"))
        _mini(["#....#", ".####."], {"#": INK}, s, ox + 4, oy + 3)
        _mini(["##.##.##", "##.##.##", ".#..#..#"], {"#": INK}, s, ox + 3, oy + 17)
    elif name == "quincy_banner":
        pts = []
        for k in range(10):
            a = math.radians(-90 + 36 * k)
            r = 5.6 if k % 2 == 0 else 2.3
            pts.append((ox + 6.5 + r * math.cos(a), oy + 10.5 + r * math.sin(a)))
        star = poly_set(pts)
        part(s, star, BLUE, 1, 4)
        s.hline(ox + 4, ox + 9, oy + 18, BLUE[2])
    elif name == "shiba_banner":
        disc(s, ox + 6.5, oy + 10.5, 5.6, GOLD[4], r0=4.7)
        _mini(["wwwww.",
               "....w.",
               ".ww.w.",
               ".w..w.",
               ".wwww."], {"w": WHITE[5]}, s, ox + 4, oy + 8)
        s.hline(ox + 4, ox + 9, oy + 18, GOLD[3])
    elif name == "substitute_banner":
        _mini(["......B......",
               "....BB.BB....",
               "..BB.....BB..",
               "BB....s....BB",
               ".B..sssss..B.",
               ".B..skssk..B.",
               ".B..sssss..B.",
               "..B..sts..B..",
               "..B..s.s..B..",
               "..BBBBBBBBB.."], {"B": BONE[4], "s": BONE[5], "k": INK, "t": BONE[2]}, s, ox, oy + 5)
    elif name == "urahara_shop_banner":
        for y in range(3, 19):
            for x in range(3, 11):
                edge_ = x in (3, 10) or y in (3, 18)
                s.put(ox + x, oy + y, INK if edge_ else WHITE[5 if x + y < 14 else 4])
        glyph(s, ["###", ".#.", "###"], ox + 5, oy + 5, INK)
        glyph(s, ["#.#", "###", "#.#"], ox + 5, oy + 9, INK)
        glyph(s, ["###", "#.#", ".#."], ox + 5, oy + 13, INK)


def icon(spr, name=""):
    """32x32 inventory icon: the plain cloth (no crest) at half size hung under a rail, then the crest redrawn
    at icon size so it reads at 1x. Of each 2x2 block, border pixels win; plain cloth keeps its top-left
    shade, so the folds stay soft bands."""
    s = Sprite(32)
    base = getattr(spr, "base", set())
    src = getattr(spr, "plain", spr)
    for y in range(CH // 2):
        for x in range(CW // 2):
            block = [src.get(2 * x + dx, 2 * y + dy) for dy in (0, 1) for dx in (0, 1)]
            solid = [c for c in block if c is not None]
            if len(solid) < 2:
                continue
            feat = [c for c in solid if c not in base]
            if feat:
                counts = {c: feat.count(c) for c in feat}
                pick = max(counts, key=lambda c: (counts[c], -sum(c[:3])))
            else:
                pick = solid[0]
            s.put(9 + x, 3 + y, pick)
    _icon_crest(s, name, 9, 3)
    rail, cap = RAILS.get(name, (WOOD, BRASS))
    s.hline(7, 24, 1, rail[3])
    s.hline(7, 24, 2, rail[1])
    for x in (6, 25):
        s.put(x, 1, cap[4])
        s.put(x, 2, cap[2])
    R.finish_item(s, WOOD, BRASS, BONE, BLACK, GOLD, BLUE, rail)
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
    icons = {name: icon(spr, name) for name, spr in cloths.items() if not name.startswith("gotei_banner_")}
    icons["gotei_banner"] = icon(cloths["gotei_banner_13"], "gotei_banner")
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
