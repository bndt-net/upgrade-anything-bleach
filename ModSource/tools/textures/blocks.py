"""Block textures (16x16, seamless). Every pattern wraps with modulo 16."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pixlib import *  # noqa: E402,F401,F403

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
def hueco_sand():
    pal = ramp("aeb2bd", "c8ccd5", "d6d9e1", "e2e5eb", "eef0f4")
    s, rng = noise_tile(101, pal, [1, 4, 6, 5, 2], blur=0)
    for _ in range(5):
        x, y = rng.randrange(N), rng.randrange(N)
        s.put(x, y, C("9ea3b0"))
    for _ in range(4):
        x, y = rng.randrange(N), rng.randrange(N)
        s.put(x, y, C("fbfcff"))
    return s


def hueco_sandstone():
    pal = ramp("b8bcc4", "c9ccd3", "d6d9df", "e2e4e9", "eceef1")
    s, rng = noise_tile(202, pal, [1, 3, 6, 5, 1], blur=1)
    # horizontal strata: lighter caps, darker seams
    for y, kind in [(0, "hi"), (4, "seam"), (5, "hi"), (10, "seam"), (11, "hi"), (15, "lo")]:
        for x in range(N):
            if kind == "seam":
                if (x * 7 + y) % 9 != 0:
                    s.put(x, y, C("aeb2bb"))
            elif kind == "hi":
                s.put(x, y, mix(s.get(x, y), C("f4f5f7"), 0.5))
            else:
                s.put(x, y, mix(s.get(x, y), C("b4b8c0"), 0.5))
    for _ in range(6):
        x, y = rng.randrange(N), rng.choice([2, 3, 7, 8, 13])
        s.put(x, y, C("bcc0c8"))
    return s


def hueco_rock():
    pal = ramp("252a34", "2f3540", "3a414e", "464e5c", "56606e")
    s, rng = noise_tile(303, pal, [2, 4, 5, 4, 1], blur=1)
    # cracks with a lit lower lip
    for pts in ([(2, 3), (5, 5), (8, 4), (10, 7)], [(12, 10), (14, 13), (17, 14)], [(4, 11), (6, 13), (5, 16)]):
        wrap_line(s, pts, C("161a21"))
        for i in range(len(pts) - 1):
            for (x, y) in line_pts(*pts[i], *pts[i + 1]):
                p = W(x, y + 1)
                if s.get(*p) != C("161a21"):
                    s.put(*p, C("5c6676"))
    return s


def quartz_tree_log():
    pal = ramp("a8a194", "cac4b7", "ddd8ce", "ebe7df", "f7f5f0")
    s = Sprite(N)
    rng = random.Random(404)
    col = [rng.random() for _ in range(N)]
    col = [(col[x] * 2 + col[(x - 1) % N] + col[(x + 1) % N]) / 4 for x in range(N)]
    for y in range(N):
        for x in range(N):
            v = col[x] + 0.18 * math.sin((y + x * 3) * 2 * math.pi / N) + rng.random() * 0.15
            k = 0 if v < 0.28 else 1 if v < 0.45 else 2 if v < 0.62 else 3 if v < 0.8 else 4
            s.put(x, y, pal[k])
    # crystalline facets: bright glints and dark vertical cracks
    for (x, y0, ln) in [(3, 2, 6), (9, 9, 7), (13, 0, 4), (13, 13, 3), (6, 12, 5)]:
        for y in range(y0, y0 + ln):
            s.put(*W(x + (1 if y - y0 > ln // 2 else 0), y), C("878072"))
    for (x, y) in [(1, 5), (7, 2), (11, 6), (5, 9), (15, 11), (10, 14)]:
        s.put(x, y, C("ffffff"))
    return s


def quartz_tree_log_top():
    s = Sprite(N)
    rings = ramp("d4cec2", "e6e1d7", "f2efe8")
    for y in range(N):
        for x in range(N):
            dx, dy = x - 7.5, y - 7.5
            d = max(abs(dx), abs(dy)) * 0.55 + math.hypot(dx, dy) * 0.45
            k = int(d) % 3
            c = [rings[2], rings[1], rings[0]][k] if d < 6.6 else None
            s.put(x, y, c if c else C("cac4b7"))
    # bark rim
    for i in range(N):
        for (x, y) in [(i, 0), (0, i), (i, 15), (15, i)]:
            s.put(x, y, C("ddd8ce") if (x + y) % 3 else C("a8a194"))
    for i in range(1, 15):
        for (x, y) in [(i, 1), (1, i)]:
            if s.get(x, y) == C("cac4b7"):
                s.put(x, y, C("f7f5f0"))
    s.put(7, 7, C("b8b1a3"))
    s.put(8, 8, C("b8b1a3"))
    return s


def quartz_tree_branch():
    s = Sprite(N)
    hi, mid, sh = C("f6f3ec"), C("dcd6ca"), C("aaa293")
    branches = [
        [(0, 4), (5, 6), (10, 5), (16, 4)],
        [(3, 0), (4, 6), (6, 11), (5, 16)],
        [(10, 5), (12, 9), (11, 13), (13, 16)],
        [(6, 11), (11, 13), (16, 12)],
    ]
    for pts in branches:
        for i in range(len(pts) - 1):
            for (x, y) in line_pts(*pts[i], *pts[i + 1]):
                s.put(*W(x, y), mid)
    # thicken downward-right as shadow, light the top-left
    base = dict(s.px)
    for (x, y) in base:
        p = W(x + 1, y + 1)
        if p not in base:
            s.put(*p, sh)
        if W(x - 1, y) not in base and W(x, y - 1) not in base:
            s.put(x, y, hi)
    # tiny crystal buds
    for (x, y) in [(8, 5), (5, 3), (12, 12), (2, 4)]:
        s.put(x, y, C("ffffff"))
    return s


def las_noches_stone():
    pal = ramp("d6d9de", "dfe2e6", "e7e9ec", "eef0f2")
    s, rng = noise_tile(505, pal, [2, 5, 6, 3], blur=2)
    for i in range(N):
        s.put(i, 0, C("f8f9fa"))
        s.put(0, i, C("f8f9fa"))
        s.put(i, 15, C("b9bdc4"))
        s.put(15, i, C("b9bdc4"))
    # inner panel seam
    for i in range(3, 13):
        s.put(i, 3, C("cdd0d6"))
        s.put(3, i, C("cdd0d6"))
        s.put(i, 12, C("f6f7f8"))
        s.put(12, i, C("f6f7f8"))
    return s


def seireitei_wall():
    pal = ramp("e2ded5", "ebe8e0", "f2efe9", "f8f6f1")
    s, rng = noise_tile(606, pal, [1, 5, 7, 3], blur=1)
    seam = C("cdc9bf")
    for x in range(N):
        s.put(x, 7, seam)
        s.put(x, 15, seam)
    for y in range(0, 7):
        s.put(11, y, seam)
    for y in range(8, 15):
        s.put(3, y, seam)
    return s


def seireitei_roof():
    s = Sprite(N)
    pal = {"g": C("6a3a1e"), "h": C("eab074"), "m": C("d08a4e"), "s": C("ac6a38"), "d": C("8a5028")}
    for y in range(N):
        for x in range(N):
            cx = x % 4
            ry = y % 4
            if ry == 3:
                c = "d" if cx != 0 else "g"
            elif cx == 0:
                c = "g"
            elif cx == 1:
                c = "h" if ry < 2 else "m"
            elif cx == 2:
                c = "m"
            else:
                c = "s"
            if ry == 0 and cx in (1, 2):
                c = "h"
            s.put(x, y, pal[c])
    rng = random.Random(707)
    for _ in range(6):
        x, y = rng.randrange(N), rng.randrange(N)
        if s.get(x, y) == pal["m"]:
            s.put(x, y, C("c47e44"))
    return s


def seireitei_floor():
    s = Sprite(N)
    rng = random.Random(808)
    tints = {}
    for y in range(N):
        for x in range(N):
            off = 4 if (y // 8) % 2 else 0
            sx, sy = ((x + off) % N) // 8, y // 8
            if (sx, sy) not in tints:
                tints[(sx, sy)] = rng.choice([C("dcd8cc"), C("e2ded3"), C("d6d2c6")])
            base = tints[(sx, sy)]
            lx, ly = (x + off) % 8, y % 8
            if lx == 7 or ly == 7:
                c = C("aaa597")
            elif lx == 0 or ly == 0:
                c = mix(base, C("f4f2ec"), 0.6)
            elif lx == 6 or ly == 6:
                c = mix(base, C("b8b3a6"), 0.4)
            else:
                c = base if rng.random() > 0.15 else mix(base, C("c8c3b6"), 0.5)
            s.put(x, y, c)
    return s


def sekkiseki():
    pal = ramp("cfd0d6", "d8d9de", "e0e1e5", "e8e9ec")
    s, rng = noise_tile(909, pal, [2, 5, 6, 3], blur=2)
    vein = C("bfb1d4")
    vein2 = C("d2c8e2")
    for pts in ([(0, 10), (4, 8), (8, 9), (12, 5), (16, 10)], [(6, 0), (7, 3), (5, 6), (6, 9)],
                [(11, 12), (13, 14), (12, 16)]):
        for i in range(len(pts) - 1):
            for (x, y) in line_pts(*pts[i], *pts[i + 1]):
                s.put(*W(x, y), vein)
                if s.get(*W(x, y - 1)) != vein:
                    s.put(*W(x, y - 1), vein2)
    return s


def rukon_planks():
    s = Sprite(N)
    rng = random.Random(1010)
    pal = ramp("4e3a26", "634a32", "76593c", "866848", "947656")
    ends = {0: 11, 1: 4, 2: 14, 3: 7}
    for y in range(N):
        plank = y // 4
        ry = y % 4
        for x in range(N):
            v = 2
            grain = math.sin((x + plank * 5) * 0.9 + ry * 1.7) + rng.random() * 0.8
            if grain > 1.1:
                v = 3
            elif grain < -0.6:
                v = 1
            if ry == 0:
                v = 4 if v >= 2 else 3
            if ry == 3:
                v = 0
            if x == ends[plank]:
                v = 0
            elif x == (ends[plank] + 1) % N and ry < 3:
                v = 3
            s.put(x, y, pal[v])
        # weathering: grey sun-bleached flecks and nail holes
    for _ in range(10):
        x, y = rng.randrange(N), rng.randrange(N)
        if y % 4 in (1, 2):
            s.put(x, y, C("8a7c6a"))
    for plank, x in ends.items():
        s.put((x + 2) % N, plank * 4 + 1, C("2e2218"))
    return s


def senkaimon_portal():
    s = Sprite(N)
    rng = random.Random(1212)
    for y in range(N):
        for x in range(N):
            if x % 4 == 0 or y % 8 == 0:
                c = C("e8c46a", 235)
                if x % 4 == 0 and y % 8 == 0:
                    c = C("fff0b0", 245)
            else:
                glow = 0.5 + 0.5 * math.sin((x + y * 0.7) * 0.6) * math.cos(y * 0.39)
                base = mix(C("fff4d6"), C("ffffff"), glow * 0.6)
                c = (base[0], base[1], base[2], 180 + int(glow * 40))
                if rng.random() < 0.08:
                    c = C("ffe9a8", 200)
            s.put(x, y, c)
    return s


def garganta_portal():
    s = Sprite(N)
    rng = random.Random(1313)
    g = tile_noise(rng, N, 2)
    for y in range(N):
        for x in range(N):
            s.put(x, y, C("050309", 235) if g[y][x] > 0.5 else C("0a0612", 232))
    # jagged tear streaks (wrap around the tile edges)
    tears = [((2, 0), [(0, 0), (1, 3), (0, 6), (1, 9), (2, 12), (1, 16)], C("2aa4a8", 225), C("123c4a", 228)),
             ((9, 0), [(0, 0), (-1, 4), (0, 7), (1, 10), (0, 13), (0, 16)], C("7a34b0", 220), C("2a1244", 228)),
             ((13, 5), [(0, 0), (1, 2), (0, 5), (1, 7)], C("2aa4a8", 225), C("123c4a", 228)),
             ((5, 9), [(0, 0), (1, 3), (0, 5)], C("7a34b0", 220), C("2a1244", 228))]
    for (ox, oy), pts, core, rim in tears:
        pts = [(ox + dx, oy + dy) for dx, dy in pts]
        for i in range(len(pts) - 1):
            for (x, y) in line_pts(*pts[i], *pts[i + 1]):
                s.put(*W(x, y), core)
                for dx in (-1, 1):
                    q = W(x + dx, y)
                    if s.get(*q)[:3] in ((5, 3, 9), (10, 6, 18)):
                        s.put(*q, rim)
    for (x, y) in [(2, 6), (9, 11), (13, 7)]:
        s.put(x, y, C("d8ffff", 240))
    return s


GRASS = ramp("2a6446", "347456", "3f8664", "4c9a74", "5cae86")


def soul_grass_top():
    s, rng = noise_tile(1414, GRASS, [1, 3, 5, 4, 2], blur=0)
    for _ in range(10):
        x, y = rng.randrange(N), rng.randrange(N)
        s.put(x, y, C("6ec496"))
        s.put(*W(x, y + 1), GRASS[1])
    return s


DIRT = ramp("4a3220", "5c3e28", "6e4c32", "7e5a3c", "8e6a48")


def soul_dirt():
    s, rng = noise_tile(1515, DIRT, [1, 4, 6, 4, 1], blur=0)
    for _ in range(6):
        x, y = rng.randrange(N), rng.randrange(N)
        s.put(x, y, C("9a8064"))
        s.put(*W(x + 1, y + 1), DIRT[0])
    return s


def soul_grass_side():
    s = soul_dirt()
    rng = random.Random(1616)
    top = soul_grass_top()
    depth = [3, 4, 3, 2, 3, 5, 4, 3, 2, 3, 4, 3, 5, 3, 2, 3]
    for x in range(N):
        for y in range(depth[x]):
            s.put(x, y, top.get(x, y))
        s.put(x, depth[x], GRASS[0])
        if depth[x] >= 4 and rng.random() < 0.7:
            s.put(x, depth[x] + 1, GRASS[0])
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


def senkaimon_frame():
    """Vermilion-lacquered post: vertical grain, darker edges; tiles vertically."""
    s = Sprite(N)
    rng = random.Random(1111)
    for y in range(N):
        for x in range(N):
            g = lacquer_grain(x, y) + rng.random() * 0.5
            k = 3 if g > 0.9 else 2 if g > -0.7 else 1
            if x == 0 or x == 15:
                k = 1 if x == 0 else 0
            elif x == 1:
                k = 4 if y % 5 else 3          # lit edge of the post
            elif x == 14:
                k = 1
            s.put(x, y, VERM[k])
    # a few long lacquer glints and worn spots running with the grain
    for (x, y0, ln) in [(4, 2, 4), (9, 10, 3), (6, 13, 2)]:
        for y in range(y0, y0 + ln):
            s.put(*W(x, y), VERM[4])
    for (x, y) in [(11, 5), (3, 11)]:
        s.put(x, y, C("5e2a1a"))
    return s


def senkaimon_frame_top():
    """Cut end of the post: wood rings inside a vermilion lacquer rim."""
    s = Sprite(N)
    ring = ramp("6a4428", "8a5c36", "a87648", "c49460")
    rng = random.Random(1313)
    for y in range(N):
        for x in range(N):
            d = math.hypot(x - 7.3, y - 7.8) + 0.4 * math.sin(math.atan2(y - 7.8, x - 7.3) * 3)
            k = 2 if (d % 2.6) > 1.0 else 1
            if d < 1.2:
                k = 0
            if rng.random() < 0.06:
                k = 3
            s.put(x, y, ring[k])
    for i in range(N):
        for t in (0, 1):
            s.put(i, t, VERM[4] if t == 0 else VERM[3])
            s.put(t, i, VERM[4] if t == 0 else VERM[3])
            s.put(i, 15 - t, VERM[0] if t == 0 else VERM[1])
            s.put(15 - t, i, VERM[0] if t == 0 else VERM[1])
    s.put(0, 15, VERM[2])
    s.put(15, 0, VERM[2])
    s.put(0, 0, VERM[3])
    # radial drying check
    for p in [(9, 8), (10, 9), (11, 9), (12, 10)]:
        s.put(*p, ring[0])
    return s


def _tile_cap(s, y0=0):
    """Front view of a row of dark round-ended roof tiles on rows y0..y0+4,
    then a gold line; repeats every 4px so it tiles horizontally."""
    for x in range(N):
        cx = x % 4
        # sloping tile surface above the round ends
        s.put(x, y0, TILE[3] if cx in (1, 2) else TILE[2])
        s.put(x, y0 + 1, TILE[2] if cx in (1, 2) else TILE[1])
        # round tile ends (tomoe caps)
        end = {0: [1, 1, 0], 1: [3, 4, 2], 2: [3, 3, 1], 3: [1, 0, 0]}[cx]
        for j, k in enumerate(end):
            s.put(x, y0 + 2 + j, TILE[k])
        s.put(x, y0 + 5, GOLD[2] if cx in (1, 2) else GOLD[1])
    # little highlight dot on each tile end
    for x in range(1, N, 4):
        s.put(x, y0 + 3, TILE[4])


def senkaimon_lintel_front():
    s = Sprite(N)
    rng = random.Random(1414)
    for y in range(6, N):
        for x in range(N):
            g = lacquer_grain(x, y, horizontal=True, seed=1) + rng.random() * 0.5
            k = 3 if g > 0.95 else 2 if g > -0.7 else 1
            if y == 6:
                k = 0                        # shadow under the tile cap
            elif y == 7:
                k = 1
            elif y == 8:
                k = 3 if k < 3 else 4
            elif y == 15:
                k = 0
            elif y == 14:
                k = 1
            s.put(x, y, VERM[k])
    for (x0, y, ln) in [(2, 10, 4), (11, 12, 3)]:
        for x in range(x0, x0 + ln):
            s.put(*W(x, y), VERM[4])
    _tile_cap(s, 0)
    return s


def senkaimon_lintel_end():
    """Beam end: the tile cap overhangs above a lacquer-rimmed cross-section."""
    s = Sprite(N)
    ring = ramp("6a4428", "8a5c36", "a87648", "c49460")
    for y in range(6, N):
        for x in range(N):
            d = math.hypot(x - 7.5, y - 10.8)
            k = 2 if (d % 2.4) > 0.9 else 1
            if d < 1.0:
                k = 0
            c = ring[k]
            if x <= 1 or x >= 14 or y >= 14 or y == 6 or y == 7:
                # lacquer rim
                if y == 6:
                    c = VERM[0]
                elif x == 0 or y == 15:
                    c = VERM[0] if y == 15 else VERM[2]
                elif x == 15:
                    c = VERM[0]
                elif x == 1 or y == 7:
                    c = VERM[3]
                else:
                    c = VERM[1]
            s.put(x, y, c)
    # tile cap seen end-on: wavy tile profile overhanging both sides
    prof = [2, 1, 1, 2, 2, 1, 1, 2, 2, 1, 1, 2, 2, 1, 1, 2]
    for x in range(N):
        top = prof[x] - 1
        for y in range(0, 5):
            if y < top:
                s.put(x, y, TILE[0])
            elif y == top:
                s.put(x, y, TILE[4] if prof[x] == 1 else TILE[3])
            elif y == 4:
                s.put(x, y, TILE[0])
            else:
                s.put(x, y, TILE[2] if y < 3 else TILE[1])
        s.put(x, 5, GOLD[1] if 0 < x < 15 else GOLD[0])
    return s


def senkaimon_lintel_top():
    """Roof tiles from above, rows running left to right; tiles horizontally."""
    s = Sprite(N)
    rng = random.Random(1515)
    for y in range(N):
        for x in range(N):
            ry = y % 4
            row = y // 4
            k = {0: 4, 1: 3, 2: 2, 3: 0}[ry]
            # overlapping tile joints, staggered per row
            if (x + row * 2) % 4 == 0 and ry in (1, 2):
                k = 1
            if k == 3 and rng.random() < 0.12:
                k = 2
            s.put(x, y, TILE[k])
    return s


def senkaimon_lintel_bottom():
    s = Sprite(N)
    rng = random.Random(1616)
    for y in range(N):
        for x in range(N):
            g = lacquer_grain(x, y, horizontal=True, seed=2) + rng.random() * 0.4
            k = 2 if g > -0.6 else 1
            if g > 1.2:
                k = 3
            s.put(x, y, VERM[k])
    return s


def senkaimon_threshold_side():
    """Smooth light-grey stone sill with a chiselled top edge."""
    s, rng = noise_tile(1717, STONE[1:4], [3, 8, 4], blur=2)
    for x in range(N):
        s.put(x, 0, STONE[4])
        s.put(x, 1, STONE[3] if x % 3 else STONE[4])
        s.put(x, 2, STONE[0])
        s.put(x, 15, STONE[0])
    # chisel marks just below the edge
    for x in (2, 7, 12):
        s.put(x, 3, STONE[0])
        s.put(x + 1, 4, STONE[1])
    return s


def senkaimon_threshold_top():
    """Worn flat stone; tiles."""
    s, rng = noise_tile(1818, STONE[1:], [2, 6, 6, 2], blur=2)
    for pts in ([(1, 5), (4, 6), (6, 5)], [(10, 11), (12, 13), (15, 13)]):
        wrap_line(s, pts, STONE[0])
    for (x, y) in [(8, 3), (3, 12), (13, 7)]:
        s.put(x, y, STONE[4])
    return s


def shoji_door():
    """Washi paper behind a dark kumiko lattice: 3 x 4 panes, seamless. The lattice is opaque; the paper is alpha
    SHOJI_DOOR_PAPER_ALPHA so the door renders translucent like the shoji screen and light shows through it."""
    s = Sprite(N)
    rng = random.Random(1919)
    paper = ramp("d9c8a2", "ead9b4", "f6ead0", "fff6e2")
    cols, rows = (0, 5, 11), (0, 4, 8, 12)
    for y in range(N):
        for x in range(N):
            dx = min((x - c) % N for c in cols)
            dy = min((y - r) % N for r in rows)
            k = 2                            # flat washi
            if dx == 1 or dy == 1:
                k = 1                        # one hard pixel of shadow along the lattice
            if dx == 1 and dy == 1:
                k = 0                        # darker in the pane corner
            elif k == 2 and rng.random() < 0.07:
                k = 3                        # bright paper fibre
            c = paper[k]
            s.put(x, y, c[:3] + (SHOJI_DOOR_PAPER_ALPHA,))
    for y in range(N):
        for x in range(N):
            if x in cols or y in rows:
                c = DWOOD[3]
                if x in cols and y in rows:
                    c = DWOOD[1]             # joint
                elif y in rows and (x + 1) % N in cols:
                    c = DWOOD[2]
                elif x in cols and y % 4 == 1:
                    c = DWOOD[4]             # lit top of each vertical bar segment
                s.put(x, y, c)
    return s


def shoji_door_edge():
    s = Sprite(N)
    rng = random.Random(2020)
SHOJI_DOOR_PAPER_ALPHA = 200    # same as the shoji screen: partial alpha makes the paper render translucent


    for y in range(N):
        for x in range(N):
            g = math.sin(y * 0.0 + x * 1.9 + math.sin(2 * math.pi * y / N) * 1.5) + rng.random() * 0.5
            s.put(x, y, DWOOD[3] if g > 0.9 else DWOOD[2] if g > -0.5 else DWOOD[1])
    return s


def spirit_lantern_paper():
    """Glowing paper lantern side (used area x 4-11, y 3-13)."""
    s = Sprite(N)
    lit = ramp("b85c24", "e08a3a", "f8b85a", "ffdc8a", "fff2c4", "fffbe8")
    for y in range(N):
        for x in range(N):
            dx = abs(x - 7.5) / 4.0
            dy = abs(y - 8.0) / 5.5
            d = dx * dx + dy * dy
            k = 5 if d < 0.12 else 4 if d < 0.35 else 3 if d < 0.7 else 2 if d < 1.1 else 1
            if y in (5, 8, 11):
                k = max(1, k - 2)            # bamboo ribs
            if y in (3, 13):
                k = 0
            if x in (4, 11):
                k = max(0, k - 1)
            s.put(x, y, lit[k])
    # small brush mark
    for p in [(7, 6), (8, 6), (7, 7), (8, 9), (7, 10), (6, 10)]:
        s.put(*p, C("4a2410"))
    s.put(9, 7, C("7a3a18"))
    return s


def spirit_lantern_wood():
    """Dark lacquered wood for the cap and foot (and their flat faces)."""
    s = Sprite(N)
    lac = ramp("140a08", "22120c", "321a12", "4a281a", "6e3e26")
    rng = random.Random(2121)
    for y in range(N):
        for x in range(N):
            k = 2 if rng.random() > 0.2 else 1
            s.put(x, y, lac[k])
    for x in range(N):
        s.put(x, 0, lac[4])
        s.put(x, 1, lac[1])
        s.put(x, 14, lac[3])
        s.put(x, 15, lac[0])
    # flat faces: a sheen ring around a dark centre
    for (x, y) in ellipse_set(7.5, 7.5, 3.2, 3.2):
        s.put(x, y, lac[3])
    for (x, y) in ellipse_set(7.5, 7.5, 2.0, 2.0):
        s.put(x, y, lac[1])
    s.put(6, 6, lac[4])
    return s


def _rivet(s, x, y):
    s.put(x, y, IRON[4])
    s.put(x + 1, y + 1, IRON[0])


def reishi_converter_side():
    """Hand-built riveted casing: mismatched plates, a pipe, a glowing window."""
    s = Sprite(N)
    rng = random.Random(2222)
    for y in range(N):
        for x in range(N):
            brass_plate = x < 8 and y < 7
            pal = BRASS if brass_plate else IRON
            k = 2 if rng.random() > 0.15 else 1
            if brass_plate and rng.random() < 0.1:
                k = 3
            s.put(x, y, pal[k])
    # plate seams (the brass patch is a little crooked)
    for x in range(0, 9):
        s.put(x, 7, IRON[0])
    for y in range(0, 7):
        s.put(8, y, IRON[0])
    s.put(7, 0, BRASS[0])
    for y in range(N):
        s.put(0, y, IRON[1] if y > 7 else BRASS[1])
        s.put(15, y, IRON[0])
    for x in range(N):
        s.put(x, 0, BRASS[3] if x < 8 else IRON[3])
        s.put(x, 15, IRON[0])
    # vertical pipe on the right
    for y in range(1, 15):
        s.put(12, y, IRON[3])
        s.put(13, y, IRON[2])
        s.put(14, y, IRON[1])
    for y in (3, 11):
        for x in (11, 12, 13, 14):
            s.put(x, y, BRASS[2] if x < 14 else BRASS[1])
        s.put(12, y, BRASS[4])
    # glowing Reishi window with a brass frame
    for y in range(4, 12):
        for x in range(3, 10):
            if x in (3, 9) or y in (4, 11):
                c = BRASS[3] if (x == 3 or y == 4) else BRASS[1]
            else:
                d = math.hypot(x - 5.6, y - 7.0) / 3.4
                c = GLOW[min(4, max(0, 4 - int(d * 4)))]
            s.put(x, y, c)
    s.put(4, 4, BRASS[4])
    for (x, y) in [(1, 1), (6, 1), (1, 5), (1, 9), (1, 13), (6, 13), (10, 13), (10, 1)]:
        _rivet(s, x, y)
    return s


def reishi_converter_top():
    """Emitter funnel from above: brass ring, dark throat, blue glow centre."""
    s = Sprite(N)
    rng = random.Random(2323)
    for y in range(N):
        for x in range(N):
            s.put(x, y, IRON[2] if rng.random() > 0.15 else IRON[1])
    for x in range(N):
        s.put(x, 0, IRON[3])
        s.put(0, x, IRON[3])
        s.put(x, 15, IRON[0])
        s.put(15, x, IRON[0])
    cx = cy = 7.5
    for y in range(N):
        for x in range(N):
            d = math.hypot(x - cx, y - cy)
            if d <= 6.6:
                if d > 5.2:
                    l = -(x - cx) - (y - cy)
                    s.put(x, y, BRASS[3] if l > 2 else BRASS[2] if l > -3 else BRASS[1])
                elif d > 3.4:
                    s.put(x, y, IRON[0] if d > 4.3 else C("1c3a5a"))
                else:
                    s.put(x, y, GLOW[min(4, int((3.4 - d) / 3.4 * 5 + 0.5))])
    for (x, y) in [(1, 1), (13, 1), (1, 13), (13, 13)]:
        _rivet(s, x, y)
    return s


def reishi_converter_bottom():
    s, rng = noise_tile(2424, IRON[0:3], [3, 8, 3], blur=1)
    for x in range(N):
        s.put(x, 0, IRON[3])
        s.put(0, x, IRON[3])
        s.put(x, 15, IRON[0])
        s.put(15, x, IRON[0])
    for (x, y) in [(2, 2), (12, 2), (2, 12), (12, 12)]:
        _rivet(s, x, y)
    return s


# ---------------------------------------------------------------------------
# Dangai, Kakaku cannon, healing spring, reforging pool
def koryu():
    """Restrictive Current: dark violet-black matter with horizontal currents.
    Long horizontal bands (integer frequencies) warped by tileable noise, so it
    is seamless without a single strong feature."""
    s = Sprite(N)
    rng = random.Random(2525)
    n1 = tile_noise(rng, N, 2)
    n2 = tile_noise(rng, N, 2)
    base = ramp("0a0510", "10071a", "170b22", "1e0f2a")
    ph = 2 * math.pi / N
    for y in range(N):
        for x in range(N):
            m = n1[y][x]
            k = 0 if m < 0.4 else 1 if m < 0.52 else 2 if m < 0.64 else 3
            c = base[k]
            # violet current: two bands per tile, gently undulating
            s1 = math.sin(ph * 2 * y + 0.9 * math.sin(ph * x + 1.0) + 3.0 * (n2[y][x] - 0.5))
            # magenta current: one band, drifting the other way
            s2 = math.sin(ph * y + 6.0 + 0.4 * math.sin(ph * x + 2.0) + 2.4 * (n1[y][x] - 0.5))
            if s1 > 0.92 and n1[y][x] > 0.3:
                c = C("4a2884") if n2[y][x] > 0.55 else C("362062")
            elif s1 > 0.78:
                c = mix(c, C("3a2068"), 0.45)
            if s2 > 0.95 and n2[y][x] > 0.35:
                c = C("7e2c6c") if n1[y][x] > 0.55 else C("5e2054")
            elif s2 > 0.86:
                c = mix(c, C("5e2054"), 0.35)
            s.put(x, y, c)
    # a few faint glowing vein pixels riding the currents
    for (x, y) in [(3, 4), (11, 12), (7, 9)]:
        s.put(x, y, C("b27ae0"))
    return s


def dangai_exit():
    """Bright white-gold light, brightest in the centre, softer translucent edges."""
    s = Sprite(N)
    rng = random.Random(2626)
    n = tile_noise(rng, N, 1)
    pal = ramp("f0be60", "f8d88a", "ffeab4", "fff6dc", "ffffff")
    for y in range(N):
        for x in range(N):
            cx = (1 - math.cos(2 * math.pi * (x + 0.5) / N)) / 2
            cy = (1 - math.cos(2 * math.pi * (y + 0.5) / N)) / 2
            v = 0.25 * cx * cy + 0.15 * (cx + cy) / 2 + 0.5 * n[y][x] + 0.12
            k = min(4, int(v * 5.2))
            a = int(170 + 85 * min(1.0, v * 1.4))
            c = pal[k]
            s.put(x, y, (c[0], c[1], c[2], a))
    for _ in range(5):
        x, y = rng.randrange(N), rng.randrange(N)
        s.put(x, y, C("ffffff"))
    return s


CIRON = ramp("16171c", "202228", "2c2f36", "3a3e46", "50555e")


def _iron_plate(seed):
    s, rng = noise_tile(seed, CIRON[1:4], [3, 7, 3], blur=1)
    return s, rng


def kakaku_cannon_top():
    s, rng = _iron_plate(2727)
    for x in range(N):
        s.put(x, 0, CIRON[4])
        s.put(0, x, CIRON[4])
        s.put(x, 15, CIRON[0])
        s.put(15, x, CIRON[0])
    rim = ramp("8a4a14", "d07a24", "f0a83a", "ffd27a")
    for y in range(N):
        for x in range(N):
            d = math.hypot(x - 7.5, y - 7.5)
            if d <= 6.4:
                if d > 5.0:
                    l = -(x - 7.5) - (y - 7.5)
                    s.put(x, y, rim[3] if l > 4 else rim[2] if l > -1 else rim[1] if l > -5 else rim[0])
                elif d > 4.2:
                    s.put(x, y, C("2a1606"))
                else:
                    s.put(x, y, C("0a0a0c") if d < 2.6 else C("121216"))
    for (x, y) in [(2, 2), (12, 2), (2, 12), (12, 12)]:
        s.put(x, y, CIRON[4])
        s.put(x + 1, y, CIRON[3])
        s.put(x + 1, y + 1, CIRON[0])
    return s


def kakaku_cannon_side():
    """Riveted dark iron, two brass bands, red Shiba whirl crest."""
    s, rng = _iron_plate(2828)
    brass = ramp("6a4a14", "b4842c", "e0b450", "fff0b0")
    for y in (2, 3, 12, 13):
        for x in range(N):
            k = 3 if y in (2, 12) and x % 5 == 1 else 2 if y in (2, 12) else 1
            s.put(x, y, brass[k])
    for x in range(N):
        s.put(x, 4, CIRON[0])
        s.put(x, 14, CIRON[0])
        s.put(x, 1, CIRON[4])
        s.put(x, 11, CIRON[3])
    for x in range(1, N, 5):
        s.put(x, 0, CIRON[4])
        s.put(x, 15, CIRON[4])
    # Shiba clan firework whirl painted in red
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
    s, rng = noise_tile(2929, CIRON[0:3], [3, 8, 3], blur=1)
    for x in range(N):
        s.put(x, 0, CIRON[3])
        s.put(0, x, CIRON[3])
        s.put(x, 15, CIRON[0])
        s.put(15, x, CIRON[0])
    return s


def healing_spring_stone():
    pal = ramp("d6cebe", "e4ddce", "eee8dc", "f6f2ea")
    s, rng = noise_tile(3030, pal, [2, 5, 6, 3], blur=2)
    for pts in ([(0, 4), (3, 5), (5, 4), (7, 6)], [(10, 10), (12, 12), (11, 14)], [(13, 2), (15, 3), (17, 3)]):
        wrap_line(s, pts, C("bdb3a0"))
    return s


def _ripple(x, y, cx, cy, f):
    dx = min(abs(x - cx), N - abs(x - cx))
    dy = min(abs(y - cy), N - abs(y - cy))
    return math.sin(math.hypot(dx, dy) * f)


def healing_spring_water():
    """Milky white-blue hot water, partly see-through, soft ripples and steam."""
    s = Sprite(N)
    rng = random.Random(3131)
    n = tile_noise(rng, N, 2)
    n2 = tile_noise(rng, N, 1)
    pal = ramp("bcdcec", "d2e8f2", "e4f1f7", "f6fbfd")
    ph = 2 * math.pi / N
    for y in range(N):
        for x in range(N):
            r = math.sin(ph * (x + y) + 4.0 * n2[y][x]) * math.sin(ph * (x - 2 * y) + 3.0 * n[y][x])
            v = 0.55 + 0.18 * r + 0.45 * (n[y][x] - 0.5)
            k = 0 if v < 0.35 else 1 if v < 0.55 else 2 if v < 0.75 else 3
            c = pal[k]
            s.put(x, y, (c[0], c[1], c[2], 215 if k < 3 else 235))
    for (x, y) in [(3, 2), (4, 1), (11, 7), (12, 6), (7, 12)]:
        s.put(x, y, C("ffffff", 230))       # steam wisps
    return s


def reforging_pool_stone():
    """Dark forge stone with glowing ember cracks."""
    pal = ramp("26262c", "303036", "3a3a42", "46464e")
    s, rng = noise_tile(3232, pal, [2, 6, 6, 2], blur=2)
    cracks = [[(0, 6), (3, 7), (5, 5), (8, 6), (10, 9), (13, 8), (16, 6)],
              [(5, 13), (7, 12), (6, 15), (5, 16)], [(12, 0), (11, 2), (13, 3)]]
    for pts in cracks:
        wrap_line(s, pts, C("ff8a2a"))
        for i in range(len(pts) - 1):
            for (x, y) in line_pts(*pts[i], *pts[i + 1]):
                for dx, dy in N4:
                    q = W(x + dx, y + dy)
                    if s.get(*q) in pal:
                        s.put(*q, C("6a2a12"))
    for p in [(3, 7), (8, 6), (13, 8), (7, 12)]:
        s.put(*W(*p), C("ffd070"))
    return s


def reforging_pool_water():
    """Glowing blue-white forging water with bright sparks, partly see-through."""
    s = Sprite(N)
    rng = random.Random(3333)
    n = tile_noise(rng, N, 2)
    pal = ramp("2a7ac8", "4aa8e8", "86d4f6", "c4f0ff", "f0fcff")
    for y in range(N):
        for x in range(N):
            w = math.sin(2 * math.pi * (x + 2 * y) / N + 6 * n[y][x]) * 0.5 + 0.5
            v = 0.3 * w + 0.55 * n[y][x] + 0.12
            k = min(3, 1 + int(v * 3.0))
            if w > 0.8 and n[y][x] > 0.45:
                k = 4                       # bright glowing crest
            elif w < 0.15:
                k = 0
            c = pal[k]
            s.put(x, y, (c[0], c[1], c[2], 205 if k < 3 else 225))
    for (x, y) in [(2, 3), (9, 1), (13, 10), (6, 9), (11, 14)]:
        s.put(x, y, C("ffffff"))
        s.put(*W(x + 1, y), C("c4f0ff", 230))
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


if __name__ == "__main__":
    main()
