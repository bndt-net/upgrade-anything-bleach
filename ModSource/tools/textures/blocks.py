"""Block textures (16x16, seamless). Every pattern wraps with modulo 16."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pixlib import *  # noqa: E402,F401,F403
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import refresh as R  # noqa: E402  (texture refresh helpers, see STYLE.md)

N = 16


def W(x, y):
    return x % N, y % N


def noise_tile(seed, pal, weights, blur=1):
    """Opaque tile from tileable noise quantised into pal (dark..light)."""
    rng = random.Random(seed)
    q = rank_quantize(tile_noise(rng, N, blur), weights)
    s = Sprite(N)
    for y in range(N):
        for x in range(N):
            s.put(x, y, pal[q[y][x]])
    return s, rng


def wrap_line(s, pts, c):
    for i in range(len(pts) - 1):
        for (x, y) in line_pts(*pts[i], *pts[i + 1]):
            s.put(*W(x, y), c)


# ---------------------------------------------------------------------------
HUECO_SAND = R.soft_ramp("d0d3da", 6, spread=0.16, hue=0.0, sat=0.02)     # refresh: pale grey-white sand


def hueco_sand():
    """Refresh (soft style): pale Hueco Mundo sand. Three soft wind ripples bent across the tile, a
    soft mottle over them, six close shades, and a few darker single grains."""
    s = R.ripples(HUECO_SAND, 19, waves=3)
    R.dots(s, HUECO_SAND, 3, 5, k=(-2,))
    return s


def _crack(s, pts, dark, lip=None):
    """A crisp wrapped crack through pts; with lip, the pixel under each crack pixel is lit."""
    crack = set()
    for i in range(len(pts) - 1):
        crack |= {W(x, y) for (x, y) in line_pts(*pts[i], *pts[i + 1])}
    for p in crack:
        s.put(*p, dark)
    if lip is not None:
        for (x, y) in crack:
            if W(x, y + 1) not in crack:
                s.put(*W(x, y + 1), lip)
    return crack


HUECO_SANDSTONE = R.soft_ramp("cdd0d8", 6, spread=0.20, hue=0.0, sat=0.02, at=3)


def hueco_sandstone():
    """Refresh (soft style): the pale Hueco sand pressed into three strata (5, 6 and 5 rows). Each stratum is
    lit along its top row and darkens softly toward its base, over a soft mottle; a crisp dark bedding seam
    under each, worn through in places, and a few pits."""
    pal = HUECO_SANDSTONE
    f = R.field(202, N, ((1.0, 8), (0.5, 4)))
    bands = [(0, 4), (5, 10), (11, 15)]
    vals = {}
    for y in range(N):
        b0, b1 = next(b for b in bands if b[0] <= y <= b[1])
        t = (y - b0) / float(b1 - b0)
        for x in range(N):
            vals[(x, y)] = -t * 0.9 + (f[(x, y)] - 0.5) * 0.9
    s = R.quantise(R.Tile(N), vals, pal, (1, 2, 3, 4), (2, 4, 5, 3))
    for (b0, b1) in bands:
        for x in range(N):
            s.put(x, b0, pal[5] if (x * 5 + b0) % 7 else pal[4])     # lit cap of the stratum
            s.put(x, b1, pal[0] if (x * 7 + b1) % 9 else pal[2])     # bedding seam, worn through here and there
    R.dots(s, pal, 202, 4, k=(-1,), where=lambda x, y: y not in (0, 4, 5, 10, 11, 15))
    return s


HUECO_ROCK = R.soft_ramp("3c4350", 6, spread=0.42, hue=0.02, sat=0.06)   # refresh: dark blue-grey rock


def hueco_rock():
    """Refresh (soft style): dark blue-grey rock. Soft blotches over five close shades, the three short
    cracks that make it Hueco rock (each with a lit lower lip) and a few single-pixel steps. The ores that
    sit in this rock (negacion_ore, hierro_ore) build on it and use HUECO_ROCK[0] for their sockets."""
    pal = HUECO_ROCK
    s = R.soft_tile(pal, 5, shades=(0, 1, 2, 3, 4), weights=(1, 3, 5, 3, 1), octaves=((1.0, 8), (0.6, 4), (0.25, 2)))
    for pts in ([(1, 3), (4, 5), (7, 4)], [(11, 9), (13, 12), (15, 12)], [(4, 12), (5, 14)]):
        crack = set()
        for i in range(len(pts) - 1):
            crack |= {W(x, y) for (x, y) in line_pts(*pts[i], *pts[i + 1])}
        for p in crack:
            s.put(*p, R.ink(pal[0], keep=0.7))
        for (x, y) in crack:
            if W(x, y + 1) not in crack:
                s.put(x, y + 1, pal[5])
    R.dots(s, pal, 8, 5)
    return s


QUARTZ = R.soft_ramp("d2cdc2", 6, spread=0.30, hue=0.02, sat=0.03, at=3)      # quartz-tree bark, pale
QUARTZ_WOOD = R.soft_ramp("ebe7de", 6, spread=0.16, hue=0.02, sat=0.03, at=3)
QUARTZ_GLINT = C("ffffff")


def quartz_tree_log():
    """Refresh (soft style): the white quartz tree's bark as pale crystalline plates between three
    wandering grey fissures, each plate lit on its left column and breaking twice; a few plates carry a
    two-pixel white facet glint. menos_ember (world_new.py) builds on this tile."""
    pal = QUARTZ
    s = R.bark_plates(pal, 404, fissures=(1, 6, 11), wave=1.1)
    for (x, y) in [(2, 3), (7, 10), (12, 6), (3, 13), (9, 1)]:
        while s.get(x, y) not in (pal[3], pal[4]):              # step right onto a lit part of a plate
            x += 1
        s.put(x, y, QUARTZ_GLINT)
        s.put(*W(x, y + 1), pal[5])
    return s


def quartz_tree_log_top():
    """Refresh (soft style): pale quartz end grain: clean rings round an off-centre pith inside the grey
    crystalline bark rim, a drying check."""
    return R.rings(QUARTZ_WOOD, QUARTZ, center=(8.0, 7.0), late=(2, 4, 6), check=((9, 8), (12, 10)))


def quartz_tree_branch():
    """Refresh (soft style), cross model: a forked quartz twig rising from the bottom centre, two pixels thick
    at the base thinning to one, lit on its left edge and shaded on its right, with pale crystal buds (a white
    point over a blue-white body) on the tips."""
    s = Sprite(N)
    pal = QUARTZ
    limbs = [([(7, 15), (7, 10), (6, 7), (4, 4), (3, 1)], 2), ([(7, 10), (10, 7), (12, 4), (13, 2)], 1),
             ([(6, 7), (8, 4), (9, 1)], 1), ([(7, 12), (4, 10), (2, 9)], 1), ([(10, 7), (13, 8)], 1)]
    body = set()
    for pts, w in limbs:
        for i in range(len(pts) - 1):
            for (x, y) in line_pts(*pts[i], *pts[i + 1]):
                body.add((x, y))
                if w == 2 and y >= 9:
                    body.add((x + 1, y))
    for (x, y) in body:
        c = pal[3]
        if (x - 1, y) not in body:
            c = pal[5]
        elif (x + 1, y) not in body:
            c = pal[1]
        s.put(x, y, c)
    for (x, y) in body:                                          # shadow side on the thin limbs
        if (x + 1, y) not in body and (x - 1, y) not in body and (x, y + 1) in body:
            s.put(x, y, pal[2])
    bud = R.soft_ramp("cfe6f4", 4, spread=0.35)
    for (x, y) in [(3, 0), (13, 1), (9, 0), (2, 8), (14, 8)]:
        s.put(x, y, QUARTZ_GLINT)
        s.put(x, y + 1, bud[2])
        s.put(x + 1, y + 1, bud[1])
    return s


def las_noches_stone():
    """Refresh (soft style): Las Noches white stone, polished. Light falls softly across the face from the
    top-left over five close shades with a faint marbled mottle; a lit top-left rim, a shaded bottom-right
    rim and the sunk inner panel seam (shaded upper lip, lit lower lip)."""
    pal = R.soft_ramp("dde0e6", 7, spread=0.16, hue=0.02, sat=0.03, at=4)
    s = R.Tile(N)
    f = R.field(31, N, ((1.0, 8), (0.4, 4)))
    vals = {(x, y): -(x + y) / 30.0 + f[(x, y)] * 0.45 for y in range(1, 15) for x in range(1, 15)}
    R.quantise(s, vals, pal, (2, 3, 4, 5, 6), (1, 2, 4, 4, 2))
    for i in range(N):
        s.put(i, 0, pal[6])
        s.put(0, i, pal[6])
        s.put(i, 15, pal[1])
        s.put(15, i, pal[1])
    s.put(15, 0, pal[3])
    s.put(0, 15, pal[3])
    for i in range(3, 13):
        s.put(i, 3, pal[2])
        s.put(3, i, pal[2])
        s.put(i, 12, pal[6])
        s.put(12, i, pal[6])
    s.put(12, 3, pal[4])
    s.put(3, 12, pal[4])
    return s


SEIREITEI_WHITE = R.soft_ramp("e8e4da", 6, spread=0.15, hue=0.02, sat=0.04, at=3)


def seireitei_wall():
    """Refresh (soft style): the great white walls of the Seireitei as two courses of big dressed stones
    (joints on rows 7 and 15, a vertical joint at x 11 above and x 3 below). Each stone is a soft warm-white
    face lit along its top row and left column and shaded above and left of the next joint."""
    pal = SEIREITEI_WHITE
    s = R.soft_tile(pal, 606, shades=(2, 3, 4), weights=(2, 5, 3), octaves=((1.0, 8), (0.5, 4)))
    for (y0, y1, vx) in ((0, 6, 11), (8, 14, 3)):
        for x in range(N):
            s.put(x, y0, pal[5])
            s.put(x, y1, pal[2])                                 # shade above the bed joint
        for y in range(y0, y1 + 1):
            s.put(vx + 1, y, pal[5] if y < y1 else pal[3])       # lit edge of the next stone
            s.put(vx - 1, y, pal[2] if y > y0 else pal[4])       # shaded edge before the head joint
            s.put(vx, y, pal[0])
        for x in range(N):
            s.put(x, y1 + 1, pal[0])
    R.dots(s, pal, 606, 4, k=(-1,), where=lambda x, y: y not in (0, 6, 7, 8, 14, 15))
    return s


ROOF = R.soft_ramp("c8823f", 6, spread=0.34, hue=0.03, sat=0.08, at=3)
ROOF_SHAPE = {0: range(0, 8), 1: range(0, 8), 2: range(0, 8), 3: range(1, 7)}
ROOF_CYL = [2, 4, 4, 4, 3, 3, 2, 1]                                             # rounded across the tile


def seireitei_roof():
    """Refresh (soft style): Seireitei roof tiles: overlapping rows of curved tiles (8 x 4 px, each row shifted
    half a tile). Every tile is rounded across its width (lit left of centre, shading to the right) and ends in a
    rounded lip; between the lips the deep shadow of the row underneath shows, and each row starts one shade
    darker where the lip above overhangs it. Reads as a tiled roof, not masonry; distinct from the long aligned
    kawara channels."""
    pal = ROOF
    tone = {(1, 0): -1, (0, 3): -1}
    s = R.Tile(N)
    for y in range(N):
        row, ry = y // 4, y % 4
        for x in range(N):
            xx = x + 4 * (row % 2)
            cx, ti = xx % 8, (xx // 8) % 2
            if cx not in ROOF_SHAPE[ry]:
                s.put(x, y, pal[0])                                  # shadow between the rounded lips
                continue
            k = ROOF_CYL[cx] + tone.get((ti, row), 0)
            if ry == 0:
                k = 1                                                # in the shadow of the row above
            elif ry == 1:
                k -= 1
            elif ry == 3:
                k = 5 if cx in (2, 3) else k                         # the rounded lip catches the light
            s.put(x, y, pal[max(1, min(5, k))])
    return s


FLOOR = R.soft_ramp("d9d5c9", 6, spread=0.20, hue=0.02, sat=0.04, at=3)


def seireitei_floor():
    """Refresh (soft style): pale square paving slabs, 8 px, every other row shifted half a slab. Each slab
    its own soft tone with a lit top-left edge, a shaded bottom-right edge and a crisp dark grout line."""
    pal = FLOOR
    base = R.soft_tile(pal, 808, shades=(2, 3, 4), weights=(2, 5, 2))
    tone = {(0, 0): 0, (1, 0): -1, (0, 1): 1, (1, 1): 0}
    s = R.Tile(N)
    for y in range(N):
        for x in range(N):
            off = 4 if (y // 8) % 2 else 0
            lx, ly = (x + off) % 8, y % 8
            k = tone[(((x + off) % N) // 8, y // 8)]
            c = R.step(pal, base.get(x, y), k)
            if lx == 7 or ly == 7:
                c = pal[0]
            elif lx == 0 or ly == 0:
                c = pal[5]
            elif lx == 6 or ly == 6:
                c = R.step(pal, c, -1)
            s.put(x, y, c)
    return s


def sekkiseki():
    """Sekkiseki, the spirit-sealing stone: pale, smooth grey-white with faint grey veining. Broad flat clouds of
    three close greys with hard edges (no blur, so it stays crisp), short veins that wander and break off rather than
    run across the block, each with a lit pixel along its upper side, and a few bright specks of polish. Seamless.
    Refresh (soft style): the same stone as soft blotches over three close greys of one soft ramp (the shades
    persimmon_rack_bars matches), the short veins in the ramp's two darkest shades with the lit pixel above."""
    pal = SEKKISEKI
    s = R.soft_tile(pal, 1909, shades=(2, 3, 4), weights=(3, 8, 4), octaves=((1.0, 8), (0.5, 4)))
    vein, vein_dark, glint = pal[1], pal[0], pal[5]
    for pts in ([(1, 12), (3, 10), (5, 10), (8, 7)], [(9, 7), (10, 5), (13, 4)],
                [(11, 1), (12, 3)], [(13, 12), (14, 14), (17, 15)], [(4, 1), (6, 3)]):
        for i in range(len(pts) - 1):
            for n, (x, y) in enumerate(line_pts(*pts[i], *pts[i + 1])):
                s.put(*W(x, y), vein_dark if n == 1 else vein)
                if s.get(*W(x, y - 1)) not in (vein, vein_dark):
                    s.put(*W(x, y - 1), glint)
    for (x, y) in [(2, 5), (14, 8), (8, 14), (6, 7)]:
        s.put(x, y, glint)
    return s


SEKKISEKI = R.soft_ramp("e2e3e7", 6, spread=0.13, hue=0.0, sat=0.02, at=3)
RUKON = R.soft_ramp("6e5640", 6, spread=0.34, hue=0.02, sat=0.05, at=3)
RUKON_BLEACH = R.soft_ramp("8c8070", 4, spread=0.12)                         # sun-bleached grey


def rukon_planks():
    """Refresh (soft style): weathered grey-brown Rukongai boards (R.planks), darker and greyer than the pine
    planks, with long sun-bleached grey streaks along some boards and a split at one board end."""
    pal = RUKON
    s = R.planks(pal, 1010, [11, 4, 14, 7])
    for (b, r, x0, ln) in [(0, 1, 1, 5), (1, 0, 7, 4), (2, 1, 3, 6), (3, 2, 10, 4), (1, 2, 13, 3)]:
        for i in range(ln):
            p = W(x0 + i, b * 4 + r)
            if s.get(*p) != pal[0]:
                s.put(*p, RUKON_BLEACH[2 if r == 0 else 1])
    for (x, y) in [(15, 9), (0, 9), (1, 10)]:                   # a split running from a butt joint
        s.put(x, y, pal[0])
    return s


def senkaimon_portal():
    """Refresh (soft style), translucent: warm white light behind a fine gold lattice (posts every 4 px, rails
    every 8), brightest in soft swells; quantised onto five close shades. (Unused by the current gate.)"""
    pal = R.soft_ramp("fff0c8", 5, spread=0.14, hue=0.02, sat=0.0, at=2)
    f = R.field(1212, N)
    s = Sprite(N)
    q = R.quantise(R.Tile(N), f, pal, (0, 1, 2, 3, 4), (1, 3, 4, 3, 1))
    for (x, y), c in q.px.items():
        k = R._nearest(pal, c)
        s.put(x, y, (c[0], c[1], c[2], 180 + 14 * k))
    for y in range(N):
        for x in range(N):
            if x % 4 == 0 or y % 8 == 0:
                c = GOLD_R[4] if (x % 4 == 0 and y % 8 == 0) else GOLD_R[3]
                s.put(x, y, (c[0], c[1], c[2], 240))
    return s


def garganta_portal():
    """Refresh (soft style), translucent: the black of a Garganta, softly mottled in three near-black violets,
    torn by crisp jagged streaks (teal and violet cores with a darker rim either side). (Unused.)"""
    void = R.soft_ramp("120a1c", 3, spread=0.5)
    f = R.field(1313, N)
    s = Sprite(N)
    q = R.quantise(R.Tile(N), f, void, (0, 1, 2), (3, 4, 2))
    for (x, y), c in q.px.items():
        s.put(x, y, (c[0], c[1], c[2], 235))
    tears = [((2, 0), [(0, 0), (1, 3), (0, 6), (1, 9), (2, 12), (1, 16)], "2aa4a8", "123c4a"),
             ((9, 0), [(0, 0), (-1, 4), (0, 7), (1, 10), (0, 13), (0, 16)], "7a34b0", "2a1244"),
             ((13, 5), [(0, 0), (1, 2), (0, 5), (1, 7)], "2aa4a8", "123c4a"),
             ((5, 9), [(0, 0), (1, 3), (0, 5)], "7a34b0", "2a1244")]
    for (ox, oy), pts, core, rim in tears:
        pts = [(ox + dx, oy + dy) for dx, dy in pts]
        line = set()
        for i in range(len(pts) - 1):
            line |= {W(x, y) for (x, y) in line_pts(*pts[i], *pts[i + 1])}
        for (x, y) in line:
            for dx in (-1, 1):
                if W(x + dx, y) not in line:
                    s.put(*W(x + dx, y), C(rim, 230))
        for p in line:
            s.put(*p, C(core, 230))
    for (x, y) in [(2, 6), (9, 11), (13, 7)]:
        s.put(x, y, C("d8ffff", 240))
    return s


GRASS = R.soft_ramp("3f8664", 6, spread=0.34, hue=0.03, sat=0.06, at=3)     # Soul Society teal-green grass
TUFTS = [(1, 2), (6, 1), (11, 3), (14, 7), (3, 7), (8, 9), (12, 12), (2, 13), (6, 14)]


def soul_grass_top():
    """Refresh (soft style): teal-green turf as soft blotches over four close shades (a fine third octave
    gives it the busier grain of vanilla grass), with lit blade tips (a light pixel over a dark one)."""
    s = R.soft_tile(GRASS, 1414, shades=(1, 2, 3, 4), weights=(2, 4, 4, 2),
                    octaves=((1.0, 8), (0.6, 4), (0.35, 2)))
    for (x, y) in TUFTS:
        s.put(x, y, GRASS[5])
        s.put(*W(x, y + 1), GRASS[1])
    return s


DIRT = R.soft_ramp("6e4c32", 6, spread=0.32, hue=0.03, sat=0.05, at=3)
PEBBLES = [(2, 3, 2), (9, 1, 1), (13, 6, 2), (5, 9, 1), (10, 12, 2), (1, 14, 1)]


def soul_dirt():
    """Refresh (soft style): rich brown soil as soft blotches with a fine grain, and small pebbles (a lit
    top-left pixel over the pebble face, a dark pixel under it)."""
    s = R.soft_tile(DIRT, 1515, shades=(1, 2, 3, 4), weights=(2, 4, 4, 2), octaves=((1.0, 8), (0.6, 4), (0.35, 2)))
    for (x, y, w) in PEBBLES:
        for i in range(w):
            s.put(*W(x + i, y), DIRT[5] if i == 0 else DIRT[4])
            s.put(*W(x + i, y + 1), DIRT[0])
    return s


def soul_grass_side():
    """Refresh (soft style): soul_dirt under a grass overhang taken from the top texture's rows, a crisp dark
    under edge and a few longer drips."""
    s = soul_dirt()
    top = soul_grass_top()
    depth = [3, 4, 3, 2, 3, 5, 4, 3, 2, 3, 4, 3, 5, 3, 2, 3]
    for x in range(N):
        for y in range(depth[x]):
            s.put(x, y, top.get(x, y))
        s.put(x, depth[x], GRASS[0])
        if depth[x] >= 4 and x % 3 != 1:
            s.put(x, depth[x] + 1, GRASS[0])
        s.put(x, depth[x] + (2 if depth[x] >= 4 and x % 3 != 1 else 1), DIRT[0])   # soil shaded under the turf
    return s


# ---------------------------------------------------------------------------
# Senkaimon gate parts, shoji door, spirit lantern, Reishi converter
VERM = ramp("4e100c", "7c1c12", "aa2c18", "cc4020", "e85e34")     # torii vermilion, dark..light
TILE = ramp("1e2028", "2e3038", "424652", "5c6270", "7c8494")     # roof tile grey
GOLD = ramp("8a6420", "d0a040", "f4d070")
STONE = ramp("8e9096", "a4a6ac", "b8babe", "caccd0", "dcdde0")
DWOOD = ramp("1a100a", "26180e", "342214", "443020", "5a4030")     # dark shoji wood
BRASS = ramp("4a320c", "7a5418", "b4842c", "e0b450", "fff0b0")
IRON = ramp("24272e", "3c404a", "5c626e", "868c98", "b8bec8")
GLOW = ramp("2a8ad0", "4ec8f0", "9ef0ff", "e0fcff", "ffffff")


def lacquer_grain(x, y, horizontal=False, seed=0):
    """Tileable lacquered grain value in -1..1 along x (vertical post) or y."""
    a, b = (y, x) if horizontal else (x, y)
    return (math.sin(a * 2.2 + seed + 0.9 * math.sin(2 * math.pi * b / N + a * 0.7))
            + 0.5 * math.sin(a * 5.1 + 2 * math.pi * 2 * b / N + seed))


VERM_R = R.soft_ramp("b83420", 6, spread=0.40, hue=0.02, sat=0.06, at=3)      # torii vermilion lacquer
TILE_R = R.soft_ramp("4c505c", 6, spread=0.48, hue=0.02, sat=0.05, at=3)      # dark roof tile
GOLD_R = R.soft_ramp("d8a640", 5, spread=0.40, hue=0.03, sat=0.06, at=2)
RING_R = R.soft_ramp("9a6a40", 6, spread=0.32, hue=0.03, sat=0.05, at=3)      # hinoki end grain under the lacquer
STONE_R = R.soft_ramp("b4b6bb", 6, spread=0.22, hue=0.02, sat=0.03, at=3)     # gate sill stone
POST = [1, 5, 5, 4, 4, 3, 3, 3, 3, 3, 2, 2, 2, 2, 1, 0]                       # lacquered post across its width


def _lacquer(prof, seed, horizontal=False, amount=0.45):
    """Lacquered wood: a fixed light profile across the member (prof, one shade per row or column), varied
    softly along the grain by a stretched field, plus faint grain: crisp lines of 3-7 px running with the grain
    one shade off the face (never speckle). Returns a Tile on VERM_R."""
    import random as _r
    f = R.field(seed, N, ((1.0, 8), (0.5, 4)), w=8 if horizontal else N, h=N if horizontal else 8)
    s = R.Tile(N)
    for y in range(N):
        for x in range(N):
            a, b = (y, x) if horizontal else (x, y)
            g = f[(a, b // 2)] if not horizontal else f[(b // 2, a)]          # stretched along the grain
            k = prof[a] + (1 if g > 0.5 + amount * 0.6 and 1 < prof[a] < 4 else -1 if g < 0.5 - amount * 0.6 and 1 < prof[a] < 5 else 0)
            s.put(x, y, VERM_R[k])
    rng = _r.Random(seed)
    for i in range(14):
        a = rng.randrange(N)
        if not 1 < prof[a] < 5:
            continue
        b0, ln = rng.randrange(N), rng.randint(3, 7)
        d = -1 if i % 3 else 1
        for j in range(ln):
            x, y = ((b0 + j) % N, a) if horizontal else (a, (b0 + j) % N)
            if horizontal and j == ln // 2 and i % 2:
                a2 = a + 1 if a < 14 else a
                y = a2
            s.put(x, y, R.step(VERM_R, s.get(x, y), d))
    return s


def senkaimon_frame():
    """Refresh (soft style): vermilion-lacquered gate post, rounded across its width (lit stripe at x 1-2,
    the face, then two shade steps to the dark right edge), the grain shifting softly along the post, and
    two crisp gloss streaks; tiles vertically."""
    s = _lacquer(POST, 1111)
    for (x, y0, ln) in [(4, 2, 4), (6, 10, 3)]:
        for y in range(y0, y0 + ln):
            s.put(x, y, VERM_R[5])
    return s


def senkaimon_frame_top():
    """Refresh (soft style): the cut end of the post: hinoki rings round an off-centre pith inside a two pixel
    vermilion lacquer rim (lit top-left, shaded bottom-right)."""
    s = R.rings(RING_R, VERM_R, center=(7.0, 8.0), late=(2, 4, 6), check=((9, 8), (12, 10)))
    for i in range(N):
        for t in (0, 1):
            s.put(i, t, VERM_R[5 - t])
            s.put(t, i, VERM_R[5 - t])
            s.put(i, 15 - t, VERM_R[t])
            s.put(15 - t, i, VERM_R[t])
    for t in (0, 1):
        s.put(15 - t, t, VERM_R[3])
        s.put(t, 15 - t, VERM_R[3])
    for i in range(2, 14):
        s.put(i, 13, RING_R[1])
        s.put(13, i, RING_R[1])
    return s


def _tile_cap(s, y0=0):
    """Front view of a row of dark round-ended roof tiles on rows y0..y0+4 (two rows of tile surface, three of
    round tile ends lit top-left), then a gold line; repeats every 4px so it tiles horizontally."""
    ends = {0: [1, 0, 0], 1: [4, 3, 1], 2: [3, 2, 1], 3: [1, 1, 0]}
    for x in range(N):
        cx = x % 4
        s.put(x, y0, TILE_R[3] if cx in (1, 2) else TILE_R[2])
        s.put(x, y0 + 1, TILE_R[2] if cx in (1, 2) else TILE_R[1])
        for j, k in enumerate(ends[cx]):
            s.put(x, y0 + 2 + j, TILE_R[k])
        s.put(x, y0 + 5, GOLD_R[4] if cx == 1 else GOLD_R[2] if cx in (0, 2) else GOLD_R[1])
    for x in range(1, N, 4):
        s.put(x, y0 + 2, TILE_R[5])


LINTEL = [0, 0, 0, 0, 0, 0, 0, 1, 5, 4, 4, 3, 3, 3, 2, 0]                        # beam rows 6..15


def senkaimon_lintel_front():
    """Refresh (soft style): the lacquered tie beam under its tile cap: a shadow under the cap, a lit upper
    arris, the face drifting softly along the grain, darker toward the underside; two gloss streaks."""
    s = _lacquer(LINTEL, 1414, horizontal=True)
    for (x0, y, ln) in [(2, 10, 4), (11, 12, 3)]:
        for x in range(x0, x0 + ln):
            s.put(x, y, VERM_R[5])
    _tile_cap(s, 0)
    return s


def senkaimon_lintel_end():
    """Refresh (soft style): beam end: the tile cap seen end-on (a wavy tile profile) over hinoki rings in a
    lacquer rim lit top-left."""
    s = Sprite(N)
    for y in range(6, N):
        for x in range(N):
            d = math.hypot(x - 7.5, y - 10.8)
            k = 2 if (d % 2.4) > 0.9 else 3
            if d < 1.0:
                k = 1
            c = RING_R[k + (1 if x + y < 17 else 0)]
            if x <= 1 or x >= 14 or y >= 14 or y in (6, 7):
                if y == 6:
                    c = VERM_R[0]
                elif x == 0 or y == 7 or x == 1:
                    c = VERM_R[4] if (x == 0 or y == 7) else VERM_R[3]
                elif x == 15 or y == 15:
                    c = VERM_R[0]
                else:
                    c = VERM_R[1]
            s.put(x, y, c)
    prof = [2, 1, 1, 2, 2, 1, 1, 2, 2, 1, 1, 2, 2, 1, 1, 2]
    for x in range(N):
        top = prof[x] - 1
        for y in range(0, 5):
            if y < top:
                s.put(x, y, TILE_R[0])
            elif y == top:
                s.put(x, y, TILE_R[5] if prof[x] == 1 else TILE_R[4])
            elif y == 4:
                s.put(x, y, TILE_R[0])
            else:
                s.put(x, y, TILE_R[3] if y < 3 else TILE_R[2])
        s.put(x, 5, GOLD_R[3] if 0 < x < 15 else GOLD_R[1])
    return s


def senkaimon_lintel_top():
    """Refresh (soft style): the roof tiles from above: four rows of tiles, each lit along its upper edge and
    darkening to a crisp shadow line under the next row, the overlaps between tiles staggered row to row."""
    s = R.Tile(N)
    for y in range(N):
        for x in range(N):
            ry, row = y % 4, y // 4
            k = {0: 4, 1: 3, 2: 2, 3: 0}[ry]
            jx = (x + row * 2) % 4
            if jx == 0 and ry in (1, 2):
                k = 1
            elif jx == 1 and ry in (0, 1):
                k += 1
            s.put(x, y, TILE_R[k])
    return s


def senkaimon_lintel_bottom():
    """Refresh (soft style): the underside of the beam: plain vermilion lacquer, a little darker, drifting
    softly along the grain."""
    return _lacquer([2] * N, 1616, horizontal=True, amount=0.5)


def senkaimon_threshold_side():
    """Refresh (soft style): smooth light-grey stone sill: soft blotches, a lit chamfer along the top edge over a
    crisp shadow line, a few chisel nicks under it and a dark bottom bed line."""
    pal = STONE_R
    s = R.soft_tile(pal, 1717, shades=(2, 3, 4), weights=(2, 5, 3))
    for x in range(N):
        s.put(x, 0, pal[5])
        s.put(x, 1, pal[4] if x % 5 else pal[5])
        s.put(x, 2, pal[1])
        s.put(x, 15, pal[0])
    for x in (2, 7, 12):
        s.put(x, 3, pal[1])
        s.put(x + 1, 4, pal[2])
    return s


def senkaimon_threshold_top():
    """Refresh (soft style): the worn flat top of the sill: soft blotches, two hairline cracks with a lit lower
    lip and three worn bright spots."""
    pal = STONE_R
    s = R.soft_tile(pal, 1818, shades=(2, 3, 4, 5), weights=(2, 5, 4, 1))
    for pts in ([(1, 5), (4, 6), (6, 5)], [(10, 11), (12, 13), (15, 13)]):
        _crack(s, pts, pal[0], pal[5])
    R.dots(s, pal, 1818, 3, k=(1,))
    return s


SHOJI_DOOR_PAPER_ALPHA = 200    # same as the shoji screen: partial alpha makes the paper render translucent


PAPER_R = R.soft_ramp("f2e6ca", 5, spread=0.12, hue=0.02, sat=0.04, at=2)    # washi
DWOOD_R = R.soft_ramp("3a2616", 6, spread=0.45, hue=0.02, sat=0.05, at=3)    # dark shoji wood


def shoji_door():
    """Refresh (soft style): washi paper behind a dark kumiko lattice, 3 x 4 panes, seamless. The paper is
    alpha SHOJI_DOOR_PAPER_ALPHA (translucent, like the shoji screen); within each pane it is lit softly, one
    shade darker along the lattice it sits under, a few fibre flecks; the lattice bars are lit on their top
    and left faces with darker joints."""
    s = Sprite(N)
    cols, rows = (0, 5, 11), (0, 4, 8, 12)
    for y in range(N):
        for x in range(N):
            dx = min((x - c) % N for c in cols)
            dy = min((y - r) % N for r in rows)
            k = 3
            if dx == 1 or dy == 1:
                k = 2
            if dx == 1 and dy == 1:
                k = 1
            elif k == 3 and (x * 7 + y * 3) % 23 == 0:
                k = 4
            c = PAPER_R[k]
            s.put(x, y, c[:3] + (SHOJI_DOOR_PAPER_ALPHA,))
    for y in range(N):
        for x in range(N):
            if x in cols or y in rows:
                c = DWOOD_R[3]
                if x in cols and y in rows:
                    c = DWOOD_R[1]
                elif y in rows and (x + 1) % N in cols:
                    c = DWOOD_R[2]
                elif x in cols and y % 4 == 1:
                    c = DWOOD_R[5]
                elif y in rows and (x - 1) % N in cols:
                    c = DWOOD_R[4]
                s.put(x, y, c)
    return s


def shoji_door_edge():
    """Refresh (soft style): the door's dark wood seen on edge: a lit left stripe, the face, darker toward the
    right, the grain drifting softly along it."""
    f = R.field(2020, N)
    prof = [4, 4, 3, 3, 3, 3, 2, 2, 3, 3, 3, 2, 2, 2, 1, 1]
    s = R.Tile(N)
    for y in range(N):
        for x in range(N):
            g = f[(x, (y // 2) * 2 % N)]
            s.put(x, y, DWOOD_R[max(1, min(5, prof[x] + (1 if g > 0.75 else -1 if g < 0.25 else 0)))])
    return s


LANTERN = R.soft_ramp("f2a24a", 7, spread=0.45, hue=0.03, sat=0.06, at=3)     # lit paper, orange to cream
LAC_R = R.soft_ramp("3a1e14", 6, spread=0.50, hue=0.02, sat=0.05, at=3)


def spirit_lantern_paper():
    """Refresh (soft style): the glowing paper side (used area x 4-11, y 3-13): bright cream at the heart
    falling in crisp quantised rings to warm orange at the rims, three bamboo ribs (crisp lines two shades
    down), the frame rows darkest, and a brush mark."""
    s = R.Tile(N)
    vals = {}
    for y in range(N):
        for x in range(N):
            dx, dy = abs(x - 7.5) / 4.0, abs(y - 7.5) / 5.5
            vals[(x, y)] = -(dx * dx + dy * dy) - (0.06 * (x + y) / 15.0)
    R.quantise(s, vals, LANTERN, (1, 2, 3, 4, 5, 6), (6, 6, 5, 4, 3, 2))
    for y in (5, 8, 11):
        for x in range(N):
            s.put(x, y, R.step(LANTERN, s.get(x, y), -2))
    for x in range(N):
        s.put(x, 3, LANTERN[0])
        s.put(x, 13, LANTERN[0])
    for y in range(3, 14):
        s.put(4, y, R.step(LANTERN, s.get(4, y), -1))
        s.put(11, y, R.step(LANTERN, s.get(11, y), -1))
    ink = C("4a2410")
    for p in [(7, 6), (8, 6), (7, 7), (8, 9), (7, 10), (6, 10)]:
        s.put(*p, ink)
    s.put(9, 7, C("7a3a18"))
    return s


def spirit_lantern_wood():
    """Refresh (soft style): dark lacquered wood for the lantern's cap and foot: a lit top band, the face drifting
    softly, a dark lower band; the flat faces carry a sheen ring round a dark centre lit at its top-left."""
    f = R.field(2121, N)
    s = R.quantise(R.Tile(N), f, LAC_R, (1, 2, 3), (2, 5, 2))
    for x in range(N):
        s.put(x, 0, LAC_R[5])
        s.put(x, 1, LAC_R[1])
        s.put(x, 14, LAC_R[3])
        s.put(x, 15, LAC_R[0])
    for (x, y) in ellipse_set(7.5, 7.5, 3.2, 3.2):
        s.put(x, y, LAC_R[4] if x + y < 15 else LAC_R[3])
    for (x, y) in ellipse_set(7.5, 7.5, 2.0, 2.0):
        s.put(x, y, LAC_R[1])
    s.put(6, 6, LAC_R[5])
    return s


IRON_R = R.soft_ramp("626874", 6, spread=0.48, hue=0.02, sat=0.05, at=3)
BRASS_R = R.soft_ramp("c08e34", 6, spread=0.45, hue=0.03, sat=0.06, at=3)
GLOW_R = R.soft_ramp("6cd2f4", 6, spread=0.55, hue=0.0, sat=0.05, at=2)


def _rivet(s, x, y):
    s.put(x, y, IRON_R[5])
    s.put(x + 1, y, IRON_R[3])
    s.put(x + 1, y + 1, IRON_R[0])


def _plates(seed, ramp_, shades=(2, 3)):
    return R.soft_tile(ramp_, seed, shades=shades, weights=(2, 3) if len(shades) == 2 else None)


def reishi_converter_side():
    """Refresh (soft style): hand-built riveted casing: an iron body with a crooked brass patch top-left, soft
    plate blotches, crisp seams, a vertical pipe (cylinder-lit) with brass collars, and a glowing Reishi window
    in a brass frame, bright at its heart and lit from the top-left."""
    s = _plates(2222, IRON_R)
    brass = _plates(2223, BRASS_R)
    for y in range(0, 7):
        for x in range(0, 8):
            s.put(x, y, brass.get(x, y))
    for x in range(0, 9):
        s.put(x, 7, IRON_R[0])
    for y in range(0, 7):
        s.put(8, y, IRON_R[0])
    for y in range(N):
        s.put(0, y, IRON_R[4] if y > 7 else BRASS_R[4])
        s.put(15, y, IRON_R[1])
    for x in range(N):
        s.put(x, 0, BRASS_R[5] if x < 8 else IRON_R[5])
        s.put(x, 15, IRON_R[0])
    for y in range(1, 15):
        s.put(11, y, IRON_R[1])
        s.put(12, y, IRON_R[5])
        s.put(13, y, IRON_R[3])
        s.put(14, y, IRON_R[2])
    for y in (3, 11):
        for x in (11, 12, 13, 14):
            s.put(x, y, BRASS_R[{11: 3, 12: 5, 13: 4, 14: 2}[x]])
        s.put(12, y + 1, BRASS_R[1])
    for y in range(4, 12):
        for x in range(3, 10):
            if x in (3, 9) or y in (4, 11):
                c = BRASS_R[5] if (x == 3 or y == 4) else BRASS_R[1]
            else:
                d = math.hypot(x - 5.6, y - 7.0) / 3.4
                c = GLOW_R[max(0, 5 - int(d * 5))]
            s.put(x, y, c)
    s.put(9, 4, BRASS_R[3])
    s.put(3, 11, BRASS_R[3])
    for (x, y) in [(1, 1), (6, 1), (1, 5), (1, 9), (1, 13), (6, 13), (9, 13), (9, 1)]:
        _rivet(s, x, y)
    return s


def reishi_converter_top():
    """Refresh (soft style): the emitter funnel from above: iron plate with a lit top-left frame, a brass ring
    lit on its upper-left arc, a dark throat and a blue glow quantised in crisp rings toward a white centre."""
    s = _plates(2323, IRON_R)
    for i in range(N):
        s.put(i, 0, IRON_R[5])
        s.put(0, i, IRON_R[5])
        s.put(i, 15, IRON_R[0])
        s.put(15, i, IRON_R[0])
    cx = cy = 7.5
    for y in range(N):
        for x in range(N):
            d = math.hypot(x - cx, y - cy)
            if d <= 6.6:
                if d > 5.2:
                    l = -(x - cx) - (y - cy)
                    s.put(x, y, BRASS_R[5] if l > 4 else BRASS_R[4] if l > 0 else BRASS_R[3] if l > -4 else BRASS_R[1])
                elif d > 3.4:
                    s.put(x, y, IRON_R[0] if d > 4.3 else C("1c3a5a"))
                else:
                    s.put(x, y, GLOW_R[min(5, int((3.4 - d) / 3.4 * 5 + 0.8))])
    for (x, y) in [(1, 1), (13, 1), (1, 13), (13, 13)]:
        _rivet(s, x, y)
    return s


def reishi_converter_bottom():
    """Refresh (soft style): plain riveted iron underside, a shade darker, framed."""
    s = _plates(2424, IRON_R, shades=(1, 2))
    for i in range(N):
        s.put(i, 0, IRON_R[4])
        s.put(0, i, IRON_R[4])
        s.put(i, 15, IRON_R[0])
        s.put(15, i, IRON_R[0])
    for (x, y) in [(2, 2), (12, 2), (2, 12), (12, 12)]:
        _rivet(s, x, y)
    return s


# ---------------------------------------------------------------------------
# Dangai, Kakaku cannon, healing spring, reforging pool
KORYU_R = R.soft_ramp("1a0d26", 4, spread=0.45, hue=0.0, sat=0.05, at=2)


def koryu():
    """Refresh (soft style): the Restrictive Current: dark violet-black matter softly mottled over four close
    shades, crossed by two crisp violet currents (one-pixel cores with a dimmer band either side) and one
    magenta current, all undulating and wrapping, and three bright vein pixels riding them."""
    f = R.field(2525, N)
    s = R.quantise(R.Tile(N), f, KORYU_R, (0, 1, 2, 3), (2, 4, 3, 1))
    vio, vio_d, mag, mag_d = C("5a32a0"), C("2e1a52"), C("8a3078"), C("4a1a48")
    for (y0, amp, ph, core, dim) in ((3, 1.2, 0.2, vio, vio_d), (11, 1.0, 2.6, vio, vio_d), (7, 1.4, 4.0, mag, mag_d)):
        for x in range(N):
            y = y0 + int(round(amp * math.sin(2 * math.pi * x / N + ph)))
            s.put(*W(x, y - 1), dim)
            s.put(*W(x, y + 1), dim)
        for x in range(N):
            y = y0 + int(round(amp * math.sin(2 * math.pi * x / N + ph)))
            if (x * 3 + y0) % 7:
                s.put(*W(x, y), core)
    for (x, y) in [(3, 4), (11, 12), (7, 8)]:
        s.put(x, y, C("c08ae8"))
    return s


def dangai_exit():
    """Refresh (soft style), translucent: bright white-gold light in soft quantised swells, the brightest shades
    the most opaque, with a few white sparks kept apart."""
    pal = R.soft_ramp("ffe6a8", 5, spread=0.18, hue=0.02, sat=0.0, at=2)
    f = R.field(2626, N)
    q = R.quantise(R.Tile(N), f, pal, (0, 1, 2, 3, 4), (1, 2, 4, 3, 2))
    s = Sprite(N)
    for (x, y), c in q.px.items():
        k = R._nearest(pal, c)
        s.put(x, y, (c[0], c[1], c[2], 190 + 15 * k))
    for (x, y) in [(3, 2), (11, 6), (6, 12), (14, 13)]:
        s.put(x, y, C("ffffff"))
    return s


CIRON = ramp("16171c", "202228", "2c2f36", "3a3e46", "50555e")


CIRON_R = R.soft_ramp("33363e", 6, spread=0.50, hue=0.02, sat=0.05, at=3)
CANNON_RIM = R.soft_ramp("d07a24", 5, spread=0.45, hue=0.03, sat=0.05, at=2)


def _iron_plate(seed):
    return R.soft_tile(CIRON_R, seed, shades=(1, 2, 3), weights=(2, 5, 2)), None


def kakaku_cannon_top():
    """Refresh (soft style): the cannon's muzzle face: dark iron plate framed lit top-left, a copper muzzle ring
    shaded round its arc from the top-left, a dark throat and a black bore, four rivets."""
    s, _ = _iron_plate(2727)
    for i in range(N):
        s.put(i, 0, CIRON_R[5])
        s.put(0, i, CIRON_R[5])
        s.put(i, 15, CIRON_R[0])
        s.put(15, i, CIRON_R[0])
    for y in range(N):
        for x in range(N):
            d = math.hypot(x - 7.5, y - 7.5)
            if d <= 6.4:
                if d > 5.0:
                    l = -(x - 7.5) - (y - 7.5)
                    s.put(x, y, CANNON_RIM[4] if l > 4 else CANNON_RIM[3] if l > 0 else CANNON_RIM[2] if l > -4 else CANNON_RIM[1])
                elif d > 4.2:
                    s.put(x, y, CANNON_RIM[0])
                else:
                    s.put(x, y, C("0a0a0c") if d < 2.6 else C("16161a"))
    for (x, y) in [(2, 2), (12, 2), (2, 12), (12, 12)]:
        s.put(x, y, CIRON_R[5])
        s.put(x + 1, y, CIRON_R[4])
        s.put(x + 1, y + 1, CIRON_R[0])
    return s


def kakaku_cannon_side():
    """Refresh (soft style): riveted dark iron barrel with two brass bands (lit upper row, shaded lower) and the
    red Shiba firework whirl painted on it."""
    s, _ = _iron_plate(2828)
    for (y0, y1) in ((2, 3), (12, 13)):
        for x in range(N):
            s.put(x, y0, BRASS_R[5] if x % 5 == 1 else BRASS_R[4])
            s.put(x, y1, BRASS_R[2])
    for x in range(N):
        s.put(x, 4, CIRON_R[0])
        s.put(x, 14, CIRON_R[0])
        s.put(x, 1, CIRON_R[4])
        s.put(x, 11, CIRON_R[4])
    for x in range(1, N, 5):
        s.put(x, 0, CIRON_R[5])
        s.put(x, 15, CIRON_R[5])
    red, red_d = C("d42828"), C("8a1414")
    whirl = []
    for i in range(70):
        t = i / 69
        a = t * 2.6 * math.pi
        r = 0.6 + t * 2.9
        whirl.append((int(round(7.5 + r * math.cos(a))), int(round(7.8 + r * math.sin(a)))))
    for p in whirl:
        s.put(*p, red)
    for (x, y) in [(11, 6), (11, 9), (10, 10), (4, 6)]:
        if s.get(x, y) != red:
            s.put(x, y, red_d)
    s.put(7, 8, C("ff6a4a"))
    return s


def kakaku_cannon_bottom():
    """Refresh (soft style): plain dark iron underside, framed."""
    s = R.soft_tile(CIRON_R, 2929, shades=(0, 1, 2), weights=(2, 5, 2))
    for i in range(N):
        s.put(i, 0, CIRON_R[4])
        s.put(0, i, CIRON_R[4])
        s.put(i, 15, CIRON_R[0])
        s.put(15, i, CIRON_R[0])
    return s


TRAV = R.soft_ramp("e3dccc", 6, spread=0.17, hue=0.02, sat=0.05, at=3)       # pale travertine


def healing_spring_stone():
    """Refresh (soft style): pale cream travertine round the hot spring: soft blotches, two wavy rimstone
    ledges (a lit lip over a crisp shaded line) where the mineral water has terraced it, and a few pores."""
    pal = TRAV
    s = R.soft_tile(pal, 3030, shades=(2, 3, 4), weights=(2, 5, 3))
    for (y0, amp, ph) in ((4, 1.2, 0.3), (11, 1.0, 2.2)):
        for x in range(N):
            y = y0 + int(round(amp * math.sin(2 * math.pi * x / N + ph) + 0.5 * math.sin(4 * math.pi * x / N + ph)))
            s.put(*W(x, y), pal[5])
            s.put(*W(x, y + 1), pal[1])
            s.put(*W(x, y + 2), pal[2])
    for (x, y) in [(3, 1), (12, 7), (6, 14), (14, 14)]:          # pores: a dark pit with a lit lower lip
        s.put(x, y, pal[0])
        s.put(x, y + 1, pal[4])
    return s


SPRING = R.soft_ramp("d2eeea", 7, spread=0.22, hue=0.0, sat=0.05, at=3)       # milky white-turquoise water
SPRING_FRAMES, SPRING_FRAMETIME = 32, 5


def healing_spring_water():
    """Refresh (soft style), animated: milky, mostly opaque white-turquoise hot-spring water, whiter toward the
    centre of the pool. A vertical strip of SPRING_FRAMES 16x16 frames (healing_spring_water.png.mcmeta, frametime
    SPRING_FRAMETIME): soft rings drift slowly out from two wrapped centres over a soft mottle, quantised onto
    seven close shades (so every frame is crisp), and three steam wisps (two opaque whites) rise and drift right,
    one pixel every second frame, wrapping. The side faces show rows 2-15, so the lower rows carry the rings too.
    The loop is seamless: every motion completes whole periods in the strip."""
    F = SPRING_FRAMES
    pal = SPRING
    fld = R.field(3131, N, ((1.0, 8), (0.5, 4)))
    s = Sprite(N, N * F)
    wisps = [(2, 3, ((0, 0), (1, 0), (1, -1), (2, -1))), (9, 10, ((0, 0), (0, -1), (1, -1), (1, -2))),
             (12, 1, ((0, 0), (1, -1), (2, -1)))]
    for t in range(F):
        ph = 2 * math.pi * t / F
        vals = {}
        for y in range(N):
            for x in range(N):
                cen = 1 - math.hypot(x - 7.5, y - 7.5) / 10.6         # whiter toward the centre
                r1 = math.hypot(min(abs(x - 4), N - abs(x - 4)), min(abs(y - 5), N - abs(y - 5)))
                r2 = math.hypot(min(abs(x - 12), N - abs(x - 12)), min(abs(y - 12), N - abs(y - 12)))
                ring = math.sin(r1 * 1.2 - ph) * 0.5 + math.sin(r2 * 1.1 - 2 * ph + 1.0) * 0.5
                vals[(x, y)] = cen * 1.1 + ring * 0.35 + (fld[(x, y)] - 0.5) * 0.5
        frame = R.quantise(R.Tile(N), vals, pal, (1, 2, 3, 4, 5, 6), (1, 2, 3, 4, 3, 2))
        for (x0, y0, shape) in wisps:
            ox, oy = x0 + t // 2, y0 - t // 2
            for k, (dx, dy) in enumerate(shape):
                frame.put(ox + dx, oy + dy, C("ffffff") if k < len(shape) - 1 else C("eaf6f4"))
        for (x, y), c in frame.px.items():
            k = R._nearest(pal, c)
            a = 250 if c[:3] in ((255, 255, 255), (234, 246, 244)) else 228 + 4 * k
            s.put(x, y + N * t, (c[0], c[1], c[2], a))
    return s


def healing_spring_water_mcmeta(path):
    import json
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps({"animation": {"frametime": SPRING_FRAMETIME, "interpolate": False}}, indent=2) + "\n")


FORGE_STONE = R.soft_ramp("3a3a42", 5, spread=0.30, hue=0.02, sat=0.04, at=2)
EMBER = R.soft_ramp("f08a2a", 5, spread=0.55, hue=0.04, sat=0.05, at=2)


def reforging_pool_stone():
    """Refresh (soft style): dark forge stone, softly blotched, split by crisp glowing ember cracks (an orange
    core inside a dark red rim) with white-hot points where they bend."""
    pal = FORGE_STONE
    s = R.soft_tile(pal, 3232, shades=(1, 2, 3, 4), weights=(2, 5, 4, 1))
    cracks = [[(0, 6), (3, 7), (5, 5), (8, 6), (10, 9), (13, 8), (16, 6)],
              [(5, 13), (7, 12), (6, 15), (5, 16)], [(12, 0), (11, 2), (13, 3)]]
    for pts in cracks:
        line = set()
        for i in range(len(pts) - 1):
            line |= {W(x, y) for (x, y) in line_pts(*pts[i], *pts[i + 1])}
        for (x, y) in line:
            for dx, dy in N4:
                q = W(x + dx, y + dy)
                if q not in line:
                    s.put(*q, EMBER[0])
        for p in line:
            s.put(*p, EMBER[2])
    for p in [(3, 7), (8, 6), (13, 8), (7, 12)]:
        s.put(*W(*p), EMBER[4])
    return s


FORGE_WATER = R.soft_ramp("5ab4ec", 6, spread=0.50, hue=0.0, sat=0.05, at=2)


def reforging_pool_water():
    """Refresh (soft style), translucent: glowing blue-white forging water: slow diagonal swells over a soft
    mottle, quantised onto six close shades (the bright crests more opaque), with a few white sparks."""
    pal = FORGE_WATER
    f = R.field(3333, N)
    vals = {(x, y): math.sin(2 * math.pi * (x + 2 * y) / N + 3.0 * f[(x, y)]) * 0.5 + f[(x, y)] * 0.6
            for y in range(N) for x in range(N)}
    q = R.quantise(R.Tile(N), vals, pal, (0, 1, 2, 3, 4, 5), (1, 3, 4, 4, 2, 1))
    s = Sprite(N)
    for (x, y), c in q.px.items():
        k = R._nearest(pal, c)
        s.put(x, y, (c[0], c[1], c[2], 200 + 6 * k))
    for (x, y) in [(2, 3), (9, 1), (13, 10), (6, 9), (11, 14)]:
        s.put(x, y, C("ffffff"))
        s.put(*W(x + 1, y), C("c4f0ff", 235))
    return s


ALL = {
    "hueco_sand": hueco_sand,
    "hueco_sandstone": hueco_sandstone,
    "hueco_rock": hueco_rock,
    "quartz_tree_log": quartz_tree_log,
    "quartz_tree_log_top": quartz_tree_log_top,
    "quartz_tree_branch": quartz_tree_branch,
    "las_noches_stone": las_noches_stone,
    "seireitei_wall": seireitei_wall,
    "seireitei_roof": seireitei_roof,
    "seireitei_floor": seireitei_floor,
    "sekkiseki": sekkiseki,
    "rukon_planks": rukon_planks,
    "senkaimon_frame": senkaimon_frame,
    "senkaimon_portal": senkaimon_portal,
    "garganta_portal": garganta_portal,
    "soul_grass_top": soul_grass_top,
    "soul_grass_side": soul_grass_side,
    "soul_dirt": soul_dirt,
    "senkaimon_frame_top": senkaimon_frame_top,
    "senkaimon_lintel_front": senkaimon_lintel_front,
    "senkaimon_lintel_end": senkaimon_lintel_end,
    "senkaimon_lintel_top": senkaimon_lintel_top,
    "senkaimon_lintel_bottom": senkaimon_lintel_bottom,
    "senkaimon_threshold_side": senkaimon_threshold_side,
    "senkaimon_threshold_top": senkaimon_threshold_top,
    "shoji_door": shoji_door,
    "shoji_door_edge": shoji_door_edge,
    "spirit_lantern_paper": spirit_lantern_paper,
    "spirit_lantern_wood": spirit_lantern_wood,
    "reishi_converter_side": reishi_converter_side,
    "reishi_converter_top": reishi_converter_top,
    "reishi_converter_bottom": reishi_converter_bottom,
    "koryu": koryu,
    "dangai_exit": dangai_exit,
    "kakaku_cannon_top": kakaku_cannon_top,
    "kakaku_cannon_side": kakaku_cannon_side,
    "kakaku_cannon_bottom": kakaku_cannon_bottom,
    "healing_spring_stone": healing_spring_stone,
    "healing_spring_water": healing_spring_water,
    "reforging_pool_stone": reforging_pool_stone,
    "reforging_pool_water": reforging_pool_water,
}


def main():
    for name, fn in ALL.items():
        fn().save(os.path.join(BLOCK_DIR, name + ".png"))
    healing_spring_water_mcmeta(os.path.join(BLOCK_DIR, "healing_spring_water.png.mcmeta"))


if __name__ == "__main__":
    main()
