"""Batch-3 Combat textures: Sekkiseki gear, the summoning brazier, the craftable artifacts
(Design/Expansion.md 9), the Ginto variants (14), training gear (16), bone craft (17), the
Bound / Sealed / Royal Feast effect icons and the Tentoken cloak layer.

    python ModSource/tools/textures/combat_new.py
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from art3 import *  # noqa: E402,F401,F403
from art3 import T, lit, hval, shade_set, wrap, save_module  # noqa: E402
import garments as G  # noqa: E402
from forge_items import head_shapes, head_light  # noqa: E402

# ============================================================================ palettes (0 light .. deep)
SK = ramp("ffffff", "eeeef2", "dcdce4", "c4c3d0", "a29fb4", "7a7690", "54506a")   # sekkiseki stone
VEIN = C("b6a6d2")
VEIN_HI = C("d6cce6")
SK_OUT = C("2a2638")
IRON = ramp("e6e9f0", "b8bdc9", "8a90a0", "62687a", "424656", "272a36")
WOOD = ramp("e2bc84", "c49660", "9c7040", "74502c", "4e341c", "2e1e10")
LIGHTWOOD = ramp("f4e2b8", "e2c690", "c8a46c", "a2804e", "785a34", "4c3820")
LEATH = ramp("c89466", "a2704a", "7c5034", "5a3624", "3c2218", "22140e")
RED = ramp("ffb4a0", "ff6a50", "e02c2c", "a81a26", "701020", "400818")
PAPER = ramp("fffdf4", "f6efd8", "e6dab8", "c8b890", "9c8a66")
INK = C("16121a")
SKY = ramp("f2faff", "c8e8ff", "94d0fa", "62aeec", "3e86d2", "285fa8", "1a3e78")
CLOUD = ramp("ffffff", "f4f8ff", "dce8f8", "b8cce8", "8ea8d0")
BRASS = ramp("fff2b4", "f0cc68", "c89a34", "946a1c", "5e400e", "3a260a")
QB = ramp("ffffff", "d8f4ff", "9adcff", "4aa8f0", "1e6ac8", "103a80")
SILVER = ramp("ffffff", "dfe6ee", "b4c0cc", "7e8a98", "4e5866")
BONE = ramp("ffffff", "f4eede", "ddd3bb", "bdb092", "938668", "6a5e46")
OLDBONE = ramp("f0e6cc", "dccca6", "bfac84", "9a8664", "72624a", "4a3e30")
FIRE = ramp("ffffff", "fff6c0", "ffd866", "ffa030", "f06418", "b02c10")
HAY = ramp("fff2a8", "f2d670", "d8b24a", "b08a30", "84641e", "553e12")
SACK = ramp("f0e2c4", "d8c49c", "b8a078", "907a58", "68563c", "403422")
MENOS = ramp("6a6c82", "4c4e64", "36384c", "26283a", "1a1b2a", "0f101a")
OUT = C("0e0c16")


def in_uv(test):
    return {(x, y) for y in range(32) for x in range(32) if test(*uv(x, y))}


def glow_ring(s, col, shape=None):
    s.outline(col, only=shape)


# ============================================================================ Sekkiseki gear
def facet_fill(s, centre, verts, m, base=2.6, veins=()):
    """Faceted stone: triangles centre->edge, each facet lit by its outward direction."""
    cx, cy = centre
    allpx = set()
    n = len(verts)
    for i in range(n):
        a, b = verts[i], verts[(i + 1) % n]
        tri = poly_set([centre, a, b])
        mx, my = (a[0] + b[0]) / 2 - cx, (a[1] + b[1]) / 2 - cy
        ln = math.hypot(mx, my) or 1
        l = (-mx - my) / (ln * 1.414)                      # 1 = faces the top-left light
        for (x, y) in tri:
            if (x, y) in allpx:
                continue
            d = math.hypot(x - cx, y - cy) / (ln + 0.01)
            s.put(x, y, T(m, base - l * 2.6 + d * 0.3))
        allpx |= tri
    # edges of the facets catch light
    for i in range(n):
        a = verts[i]
        for (x, y) in line_pts(round(cx), round(cy), round(a[0]), round(a[1])):
            if (x, y) in allpx and (x, y) != (round(a[0]), round(a[1])):
                c = s.get(x, y)
                s.put(x, y, m[max(0, m.index(c) - 1)] if c in m else c)
    for pts in veins:
        for i in range(len(pts) - 1):
            for (x, y) in line_pts(*pts[i], *pts[i + 1]):
                if (x, y) in allpx:
                    s.put(x, y, VEIN)
                    if (x, y - 1) in allpx and s.get(x, y - 1) != VEIN:
                        s.put(x, y - 1, VEIN_HI)
    return allpx


def sekkiseki_shard():
    s = Sprite(32)
    verts = [(9, 7), (17, 3), (25, 9), (27, 19), (21, 28), (11, 27), (5, 18)]
    facet_fill(s, (14, 13), verts, SK, base=2.9, veins=[[(8, 19), (13, 17), (16, 20), (21, 18)], [(18, 6), (17, 10)]])
    # a chipped notch and a pale highlight spark on the top facet
    s.put(13, 8, SK[0]); s.put(14, 8, SK[0]); s.put(12, 9, SK[0])
    s.outline(SK_OUT)
    return s


def stone_ring(s, cx, cy, rx, ry, th, m=SK):
    """A thick stone shackle ring: outer surface lit top-left, inner wall lit bottom-right."""
    ring = set()
    for (x, y) in ellipse_set(cx, cy, rx, ry):
        if ((x - cx) / max(rx - th, 0.5)) ** 2 + ((y - cy) / max(ry - th, 0.5)) ** 2 > 1.0:
            ring.add((x, y))
    hole = ellipse_set(cx, cy, rx, ry) - ring
    for (x, y) in ring:
        l = lit(x, y, cx, cy, max(rx, ry))
        near_hole = any((x + dx, y + dy) in hole for dx, dy in N4)
        lvl = 2.6 - l * 1.8
        if near_hole:
            lvl = 2.0 + l * 2.2                            # inner wall: reversed light
        outer = any((x + dx, y + dy) not in ring and (x + dx, y + dy) not in hole for dx, dy in N4)
        if outer and l > 0.2:
            lvl -= 0.8
        s.put(x, y, T(m, lvl))
    return ring, hole


def chain(s, pts, m=IRON):
    """Alternating flat / edge-on links along a polyline."""
    path = []
    for i in range(len(pts) - 1):
        for p in line_pts(*pts[i], *pts[i + 1]):
            if p not in path:
                path.append(p)
    for k, (x, y) in enumerate(path):
        if k % 4 in (0, 1):
            s.put(x, y, m[1] if k % 4 == 0 else m[3])
            s.put(x + 1, y + 1, m[4])
        else:
            s.put(x, y, m[2])
    return path


def sekkiseki_cuffs():
    s = Sprite(32)
    chain(s, [(13, 18), (16, 16), (19, 14)])
    for (cx, cy) in ((8.5, 22.0), (23.0, 9.5)):
        ring, hole = stone_ring(s, cx, cy, 7.2, 6.0, 2.6)
        # iron hinge and lock plate where the chain attaches
    for (x, y) in ((12, 18), (13, 19), (19, 13), (20, 14)):
        s.put(x, y, IRON[3])
    s.put(12, 18, IRON[1]); s.put(19, 13, IRON[1])
    # lavender veins in the stone
    for (x, y) in ((4, 19), (5, 18), (6, 18), (26, 7), (27, 8), (22, 14), (23, 14)):
        if s.get(x, y) in SK:
            s.put(x, y, VEIN)
    s.outline(SK_OUT)
    return s


def sekkiseki_dagger():
    s = Sprite(32)

    def f(u, v):
        # blade: pale stone, flat lit side, chisel edge on the dark side
        if 28 <= u <= 58:
            w = 4 if u < 46 else max(0, round(4 * (58 - u) / 12.0))
            if abs(v) <= w:
                if v == -w:
                    return SK[0]
                if v < 0 and 31 <= u <= 52 and (u - v) % 10 in (0, 1):
                    return SK[4] if v > -3 else SK[3]     # darker facet marks on the chipped face
                if v > 0 and v < w and 34 <= u <= 50 and (u + v) % 12 == 0:
                    return SK[5]                          # facet on the shaded face
                if v < 0:
                    return SK[1] if (u + v) % 9 else SK[0]
                if v == 0:
                    return SK[3]
                if v == w:
                    return SK[5]
                return SK[4]
        if 25 <= u <= 27 and abs(v) <= 6:                 # iron collar guard
            return IRON[1] if v < 0 else IRON[3] if v < 4 else IRON[4]
        if 7 <= u <= 24 and abs(v) <= 2:                  # cord-wrapped stick hilt
            if (u + abs(v)) % 4 == 0:
                return LEATH[4]
            return (LEATH[1] if v < 0 else LEATH[2]) if (u // 2) % 2 else (LEATH[2] if v < 0 else LEATH[3])
        if 4 <= u <= 6 and abs(v) <= 3:                   # iron pommel cap
            return IRON[1] if v < 0 else IRON[3]
        return None
    paint_uv(s, f)
    # veins across the blade
    for (x, y) in ((17, 12), (18, 12), (21, 8), (22, 9)):
        if s.get(x, y) in SK[1:5]:
            s.put(x, y, VEIN)
    s.outline(SK_OUT)
    return s


def sekkiseki_buckler():
    s = Sprite(32)
    cx, cy, R = 15.5, 15.5, 13.0
    disc = ellipse_set(cx, cy, R, R)
    for (x, y) in disc:
        r = math.hypot(x - cx, y - cy)
        l = lit(x, y, cx, cy, R)
        if r > R - 2.2:                                   # iron rim
            s.put(x, y, T(IRON, 2.2 - l * 2.4 + (0.6 if r > R - 0.9 else 0)))
        elif r > R - 3.0:                                 # shadow line inside the rim
            s.put(x, y, T(SK, 4.6 - l * 1.4))
        else:                                             # domed stone face
            s.put(x, y, T(SK, 2.4 - l * 1.7))
    # radial seams (stone set in four segments)
    for ang in (45, 135, 225, 315):
        a = math.radians(ang)
        for t in range(4, 10):
            x, y = int(round(cx + math.cos(a) * t)), int(round(cy + math.sin(a) * t))
            s.put(x, y, SK[4])
            s.put(x - 1 if math.cos(a) > 0 else x + 1, y, SK[1])
    for (x, y) in ((9, 21), (10, 21), (11, 20), (21, 9), (20, 10)):
        s.put(x, y, VEIN)
    # rivets round the rim
    for k in range(8):
        a = math.radians(22.5 + k * 45)
        x, y = int(round(cx + math.cos(a) * (R - 1.1))), int(round(cy + math.sin(a) * (R - 1.1)))
        s.put(x, y, IRON[0] if (math.cos(a) + math.sin(a)) < 0 else IRON[2])
        s.put(x + 1, y + 1, IRON[5])
    # iron boss
    for (x, y) in ellipse_set(cx, cy, 3.6, 3.6):
        l = lit(x, y, cx, cy, 3.6)
        s.put(x, y, T(IRON, 2.2 - l * 2.6))
    s.put(14, 14, IRON[0]); s.put(13, 14, IRON[0])
    s.outline(C("161824"))
    return s


# ============================================================================ artifacts
def cloud_puff(s, cx, cy, r, m=CLOUD, base=1.2):
    for (x, y) in ellipse_set(cx, cy, r, r * 0.85):
        l = lit(x, y, cx, cy, r)
        s.put(x, y, T(m, base - l * 1.6))


def tentoken():
    """The Heavenly Cloak hanging open from its clasp: sky-blue folds, a white cloud collar and
    a band of cloud scrolls along the hem."""
    s = Sprite(32)
    body = poly_set([(12, 4), (19, 4), (25, 9), (29, 27), (23, 29), (16, 28), (8, 29), (2, 27), (6, 9)])
    for (x, y) in body:
        fold = math.sin((x - 2) * 0.85 + y * 0.08)
        lvl = 2.4 + fold * 0.9 + (y - 4) * 0.035 - (0.8 if x < 10 and y < 14 else 0)
        if x >= 23:
            lvl += 0.6
        s.put(x, y, T(SKY, lvl))
    # the inside of the cloak shows down the front opening
    for y in range(9, 29):
        w = 1 + (y - 9) // 7
        for x in range(16 - w, 16 + w):
            if (x, y) in body:
                s.put(x, y, T(SKY, 5.2 if x >= 16 else 4.6))
    # cloud trim along the hem
    for cx in (4.5, 9.5, 14.0, 18.5, 23.0, 27.5):
        cloud_puff(s, cx, 26.6 + (0.6 if cx in (9.5, 23.0) else 0), 2.6)
    for (x, y) in list(s.px):
        if y >= 29:
            s.put(x, y, None)
    # small cloud scrolls on the panels
    for (x, y) in ((8, 15), (9, 14), (10, 14), (11, 15), (10, 16), (21, 18), (22, 17), (23, 17), (24, 18), (23, 19)):
        s.put(x, y, SKY[1])
    # cloud collar and the clasp
    for cx, cy in ((11.5, 5.2), (15.5, 4.2), (19.5, 5.2)):
        cloud_puff(s, cx, cy, 2.6)
    s.put(15, 7, BRASS[1]); s.put(16, 7, BRASS[2]); s.put(15, 8, BRASS[3]); s.put(16, 8, BRASS[4])
    s.outline(C("142a5a"))
    return s


def shunko_wraps():
    """A cloth-wrapped forearm guard lying diagonally (hand end top-right), black straps, the
    loose wrap tails snapping out behind and wind streaks round it."""
    s = Sprite(32)
    body = set()

    def f(u, v):
        if 12 <= u <= 50:
            r = 5.5 - (u - 12) * 0.05                     # tapers toward the hand
            if abs(v) <= r:
                return True
        if 51 <= u <= 55 and -5 <= v <= 3:                # the wrapped knuckles
            return True
        return False
    for y in range(32):
        for x in range(32):
            u, v = uv(x, y)
            if f(u, v):
                body.add((x, y))
    for (x, y) in body:
        u, v = uv(x, y)
        cyl = -0.9 if v <= -3 else -0.3 if v <= 0 else 0.5 if v <= 3 else 1.3   # round cylinder light
        band = (u + v * 0.5) % 5.0                        # bandage turns, slanted across the arm
        lvl = 1.4 + cyl + (1.0 if band < 1.0 else 0.0)
        if 22 <= u <= 24 or 40 <= u <= 42:                # black straps
            s.put(x, y, T(MENOS, 1.6 + cyl))
            continue
        if u >= 51:
            lvl += 0.3
        s.put(x, y, T(CLOUD, lvl))
    s.outline(C("1c2438"))
    # loose tails trailing from the elbow end
    for pts, k in (([(6, 24), (3, 22), (1, 24)], 0), ([(7, 27), (4, 29), (1, 28)], 1)):
        for i in range(len(pts) - 1):
            for (x, y) in line_pts(*pts[i], *pts[i + 1]):
                if not s.has(x, y):
                    s.put(x, y, CLOUD[1 + k])
                if not s.has(x, y + 1):
                    s.put(x, y + 1, CLOUD[3 + k])
    streak = C("bff4ff", 230)
    streak2 = C("7adcf4", 180)
    for pts, c in (([(2, 10), (5, 7), (9, 5)], streak), ([(4, 15), (7, 12)], streak2),
                   ([(18, 30), (23, 28), (27, 25)], streak), ([(25, 30), (29, 27)], streak2),
                   ([(26, 3), (29, 2)], streak)):
        for i in range(len(pts) - 1):
            for (x, y) in line_pts(*pts[i], *pts[i + 1]):
                if not s.has(x, y):
                    s.put(x, y, c)
    return s


def ribbon(s, pts, m=RED, w=2):
    """A flat ribbon along a polyline; the side alternates every few steps to show twists."""
    path = thick_path(pts)
    for k, (x, y) in enumerate(path):
        flip = (k // 5) % 2
        s.put(x, y, m[1] if not flip else m[3])
        s.put(x, y + 1, m[2] if not flip else m[4])


def reiraku_compass():
    s = Sprite(32)
    cx, cy, R = 13.5, 18.5, 10.0
    ribbon(s, [(18, 9), (21, 5), (25, 4), (28, 7), (27, 11), (29, 15), (31, 17)])
    ribbon(s, [(16, 8), (14, 4), (16, 1), (20, 1)])
    for (x, y) in ellipse_set(cx, cy, R, R):
        r = math.hypot(x - cx, y - cy)
        l = lit(x, y, cx, cy, R)
        if r > R - 2.0:
            s.put(x, y, T(BRASS, 2.0 - l * 2.4))
        elif r > R - 2.8:
            s.put(x, y, BRASS[4])
        else:
            s.put(x, y, T(PAPER, 1.2 - l * 1.2))
    for k in range(8):                                    # ticks
        a = math.radians(k * 45)
        rr = R - 3.4 if k % 2 == 0 else R - 3.2
        s.put(int(round(cx + math.cos(a) * rr)), int(round(cy + math.sin(a) * rr)), PAPER[4] if k % 2 else INK)
    # needle: red north toward the top-right, steel tail
    for (x, y) in line_pts(14, 18, 19, 13):
        s.put(x, y, RED[2]); s.put(x, y + 1, RED[3])
    for (x, y) in line_pts(13, 19, 9, 23):
        s.put(x, y, IRON[2]); s.put(x + 1, y, IRON[3])
    s.put(19, 13, RED[1]); s.put(13, 18, BRASS[1]); s.put(14, 19, BRASS[3])
    # bail at the top
    for (x, y) in ((12, 7), (13, 6), (14, 6), (15, 7)):
        s.put(x, y, BRASS[2])
    s.outline(C("2a1408"))
    # the spirit ribbon glows faintly
    for (x, y) in list(s.px):
        pass
    return s


def recall_talisman():
    s = Sprite(32)
    paper = poly_set([(10, 3), (21, 3), (22, 28), (11, 29)])
    for (x, y) in paper:
        lvl = 1.0 + (0.9 if x >= 20 else 0) - (0.6 if x <= 11 else 0) + (y / 40.0)
        s.put(x, y, T(PAPER, lvl))
    # curled bottom corner
    s.put(21, 28, None); s.put(22, 28, None); s.put(21, 27, PAPER[3]); s.put(20, 28, PAPER[4])
    # red border lines top and bottom
    for x in range(11, 22):
        s.put(x, 5, RED[2])
        s.put(x, 26, RED[2])
    # brush-ink seal glyphs down the middle
    glyph = ["..#####..",
             "....#....",
             ".#######.",
             "...#.#...",
             "..#...#..",
             ".........",
             "...###...",
             "..#...#..",
             "..#####..",
             "....#....",
             "#########",
             "....#....",
             "...#.#...",
             "..#...#.."]
    for j, row in enumerate(glyph):
        for i, ch in enumerate(row):
            if ch == "#":
                s.put(12 + i, 7 + j, INK)
    # red round seal stamp
    for (x, y) in ellipse_set(16.5, 23.5, 2.3, 2.0):
        s.put(x, y, RED[2])
    s.put(16, 23, PAPER[1]); s.put(17, 24, PAPER[1])
    # cord through a hole at the top
    for (x, y) in ((16, 1), (15, 2), (17, 2), (16, 3)):
        s.put(x, y, RED[3])
    s.outline(C("2a2010"))
    s.outline(C("9adcff", 90))                             # faint spirit glow
    return s


def soul_forge_hammer():
    s = Sprite(32)

    def f(u, v):
        if 40 <= u <= 53 and -11 <= v <= 12:              # the head, across the shaft
            face = v >= 9                                 # striking face (bottom-right end)
            peen = v <= -9
            if face:
                return FIRE[1] if u <= 43 else FIRE[2] if u <= 47 else FIRE[3] if u <= 50 else FIRE[4]
            heat = (v + 11) / 23.0                        # 0 at the peen .. 1 at the face
            if u == 40:
                return T(IRON, 1.2 + (1 - heat))
            if u >= 52:
                return T(IRON, 4.6)
            base = 3.2 - (0.8 if u <= 43 else 0) + (0.7 if u >= 49 else 0)
            if heat > 0.55:
                return T(FIRE, 5.2 - (heat - 0.55) * 4.0 + (0.5 if u >= 49 else 0))
            if peen and u <= 44:
                return IRON[1]
            return T(IRON, base)
        if 4 <= u <= 41 and abs(v) <= 2:                  # shaft
            if u <= 16:                                   # leather grip
                if u % 3 == 0:
                    return LEATH[4]
                return LEATH[1] if v < 0 else LEATH[2] if v == 0 else LEATH[3]
            return WOOD[1] if v < 0 else WOOD[2] if v == 0 else WOOD[3]
        if 1 <= u <= 3 and abs(v) <= 3:
            return IRON[2] if v <= 0 else IRON[4]
        return None
    paint_uv(s, f)
    s.outline(C("1a0e08"))
    head = {p for p in s.px if s.px[p] in FIRE}
    s.outline(C("ff8a2a", 150), only=head)
    s.outline(C("ffb050", 70), only={p for p in s.px if s.px[p][3] == 150})
    return s


def spirit_arrow_quiver():
    s = Sprite(32)

    def arrows(u, v):
        for off in (-4, 0, 4):
            if 38 <= u <= 54 and v == off:
                return QB[2] if (u // 2) % 2 else QB[3]
            # fletching: a chevron of Reishi at the end of each shaft
            if 50 <= u <= 60 and abs(v - off) <= (60 - u) // 3 and abs(v - off) >= 1:
                return QB[0] if v < off else QB[1]
            if 55 <= u <= 60 and v == off:
                return QB[0]
        return None
    paint_uv(s, arrows)

    def q(u, v):
        if 4 <= u <= 40 and abs(v) <= 6:
            if u >= 38:                                   # rolled rim
                return LEATH[0] if v < 0 else LEATH[2]
            if 26 <= u <= 28 or 10 <= u <= 12:            # straps with brass rivets
                return BRASS[2] if (u in (11, 27) and v in (-1, 1)) else LEATH[4]
            if v == -6:
                return LEATH[0]
            if v >= 5:
                return LEATH[4]
            return LEATH[1] if v < -2 else LEATH[2] if v < 2 else LEATH[3]
        if 1 <= u <= 3 and abs(v) <= 5:                   # base cap
            return LEATH[3] if v < 0 else LEATH[5]
        return None
    paint_uv(s, q)
    s.outline(C("1a0e08"))
    arrows_px = {p for p in s.px if s.px[p] in QB}
    s.outline(C("6ac8ff", 130), only=arrows_px)
    return s


# ============================================================================ Ginto variants
def ginto_base(content, cap=SILVER):
    """One fat silver tube of liquid Reishi across the icon (the variants' shared body)."""
    s = Sprite(32)

    def f(u, v):
        if 10 <= u <= 50 and abs(v) <= 4:
            if u <= 13 or u >= 47:
                return cap[0] if v < -1 else cap[1] if v < 1 else cap[2] if v < 3 else cap[3]
            if u in (14, 46):
                return cap[3]
            if abs(v) == 4:
                return cap[1] if v < 0 else cap[3]
            if v == -3 and u % 6:
                return content[0]
            return content[1] if v < 0 else content[2] if v < 2 else content[3]
        if 51 <= u <= 52 and abs(v) <= 2:                 # stopper
            return cap[2]
        return None
    paint_uv(s, f)
    return s


def ginto_heizen():
    gold = ramp("ffffff", "fff8d0", "ffe680", "e0b030")
    s = ginto_base(gold)
    # a flat blade of light streaking out beside it
    for (x, y) in line_pts(4, 30, 29, 5):
        pass
    for k, (x, y) in enumerate(line_pts(3, 22, 22, 3)):
        s.put(x, y, C("fffbe0") if k % 5 else C("ffffff"))
        if not s.has(x + 1, y):
            s.put(x + 1, y, C("ffe680", 200))
    s.outline(C("1a2a3e"))
    s.outline(C("fff0a0", 80))
    return s


def ginto_gritz():
    vio = ramp("f4e8ff", "d4b4ff", "a878f0", "6a3cc0")
    s = ginto_base(vio)
    # a small five-point cage sigil
    cx, cy, R = 22.5, 22.5, 6.0
    pts = [(cx + R * math.cos(math.radians(-90 + 72 * k)), cy + R * math.sin(math.radians(-90 + 72 * k))) for k in range(5)]
    for k in range(5):
        a, b = pts[k], pts[(k + 2) % 5]
        for (x, y) in line_pts(round(a[0]), round(a[1]), round(b[0]), round(b[1])):
            s.put(x, y, vio[1])
    for (x, y) in pts:
        s.put(round(x), round(y), C("ffffff"))
    s.outline(C("1a1a3e"))
    return s


def ginto_wolke():
    wh = ramp("ffffff", "eef8ff", "c4e4f8", "8ab8e0")
    s = ginto_base(wh)
    for cx, cy, r in ((20.5, 25.0, 3.2), (25.0, 23.5, 3.6), (28.0, 26.5, 2.6), (23.0, 27.5, 2.8)):
        cloud_puff(s, cx, cy, r)
    s.outline(C("1a2a3e"))
    return s


def ginto_sprenger():
    """Five small tubes stood in a pentagon, joined by a thin Reishi line."""
    s = Sprite(32)
    deep = ramp("e8f4ff", "8ac8ff", "3a88e8", "1a4aa8")
    cx, cy, R = 15.5, 16.5, 10.5
    pts = [(cx + R * math.cos(math.radians(-90 + 72 * k)), cy + R * math.sin(math.radians(-90 + 72 * k))) for k in range(5)]
    for k in range(5):
        a, b = pts[k], pts[(k + 1) % 5]
        for (x, y) in line_pts(round(a[0]), round(a[1]), round(b[0]), round(b[1])):
            s.put(x, y, C("8adcff", 200))
    for (px, py) in pts:
        x0, y0 = int(round(px)) - 1, int(round(py)) - 4
        for y in range(y0, y0 + 8):
            for x in range(x0, x0 + 3):
                if y <= y0 + 1 or y >= y0 + 6:
                    c = SILVER[0] if x == x0 else SILVER[2] if x == x0 + 1 else SILVER[3]
                else:
                    c = deep[1] if x == x0 else deep[2] if x == x0 + 1 else deep[3]
                s.put(x, y, c)
    s.outline(C("1a2a3e"))
    return s


# ============================================================================ training gear
def bokken():
    s = Sprite(32)

    def f(u, v):
        if 22 <= u <= 59:
            w = 3 if u < 54 else max(0, 3 - (u - 54))
            c = 0.25 * ((u - 22) / 37.0) ** 2 * 6        # slight curve toward the back
            vv = v + round(c)
            if abs(vv) <= w:
                if vv == -w:
                    return LIGHTWOOD[0]
                # a few long, darker grain lines running down the blade
                if (vv == -1 and 27 <= u <= 45) or (vv == 1 and 36 <= u <= 55) or (vv == 0 and 24 <= u <= 31):
                    return LIGHTWOOD[3] if vv < 1 else LIGHTWOOD[4]
                return LIGHTWOOD[1] if vv < 0 else LIGHTWOOD[2] if vv < 2 else LIGHTWOOD[3]
        if 19 <= u <= 21 and abs(v) <= 5:                 # simple black guard
            return MENOS[1] if v < 0 else MENOS[3]
        if 4 <= u <= 18 and abs(v) <= 2:                  # plain handle, darker wood
            return LIGHTWOOD[2] if v < 0 else LIGHTWOOD[3] if v == 0 else LIGHTWOOD[4]
        return None
    paint_uv(s, f)
    s.outline(C("2a1a0c"))
    return s


def training_dummy():
    s = Sprite(32)
    # post
    for y in range(18, 31):
        for x in range(15, 18):
            s.put(x, y, WOOD[1] if x == 15 else WOOD[2] if x == 16 else WOOD[4])
    for x in range(11, 22):
        s.put(x, 30, WOOD[3] if x < 20 else WOOD[4])
        s.put(x, 29, WOOD[2])
    # straw body and arms
    body = poly_set([(11, 11), (20, 11), (21, 21), (10, 21)])
    arms = poly_set([(4, 12), (27, 12), (27, 15), (4, 15)])
    for (x, y) in body | arms:
        stripe = (x * 3 + y * 7) % 5
        lvl = 1.8 + (0.8 if stripe == 0 else -0.4 if stripe == 2 else 0) - lit(x, y, 15.5, 15, 9) * 1.2
        s.put(x, y, T(HAY, lvl))
    for x in (4, 27):
        for y in (11, 16):
            s.put(x, y, HAY[2])
    # rope bindings
    for x in range(10, 22):
        s.put(x, 17, SACK[4])
    for y in range(12, 16):
        s.put(8, y, SACK[4]); s.put(23, y, SACK[4])
    # sack head with a painted target
    head = ellipse_set(15.5, 6.0, 4.8, 4.6)
    for (x, y) in head:
        s.put(x, y, T(SACK, 1.6 - lit(x, y, 15.5, 6, 4.8) * 1.6))
    for (x, y) in ellipse_set(15.5, 6.5, 2.4, 2.4):
        if math.hypot(x - 15.5, y - 6.5) > 1.3:
            s.put(x, y, RED[2])
    s.put(15, 6, RED[2]); s.put(16, 6, RED[3]); s.put(15, 7, RED[3]); s.put(16, 7, RED[3])
    for x in range(13, 19):
        s.put(x, 10, SACK[4])
    s.outline(C("2a1a08"))
    return s


def reiatsu_weights():
    """A pair of heavy iron leg weights bound with Spirit Thread and a sealing tag."""
    s = Sprite(32)
    for (cx, cy) in ((11.0, 20.0), (21.0, 12.0)):
        ring, hole = stone_ring(s, cx, cy, 8.0, 5.2, 3.2, m=IRON)
        for (x, y) in ring:
            if y < cy - 3 and abs(x - cx) <= 4 and (x % 2 == 0):
                s.put(x, y, C("8ae0ff"))                  # glowing seal script on the top band
    # thread binding between them and the paper tag
    for (x, y) in line_pts(14, 16, 18, 13):
        s.put(x, y, CLOUD[1])
    tag = [(20, 21), (24, 21), (24, 28), (20, 28)]
    for (x, y) in poly_set(tag):
        s.put(x, y, PAPER[1] if x < 23 else PAPER[3])
    for (x, y) in ((21, 23), (22, 23), (22, 24), (21, 25), (22, 26)):
        s.put(x, y, INK)
    for (x, y) in line_pts(18, 17, 21, 21):
        s.put(x, y, CLOUD[2])
    s.outline(C("12141e"))
    return s


def menos_hide_bundle():
    """A sack of black Menos hide, cinched with cord and pinned with a bone toggle."""
    s = Sprite(32)
    sack = ellipse_set(15.5, 20.5, 11.0, 9.0) | poly_set([(11, 9), (20, 9), (22, 13), (9, 13)])
    for (x, y) in sack:
        fold = math.sin(x * 0.9 + y * 0.2) * 0.5
        s.put(x, y, T(MENOS, 2.6 + fold - lit(x, y, 15.5, 19, 11) * 1.8))
    # the gathered neck and the flared top
    top = poly_set([(10, 4), (21, 4), (19, 8), (12, 8)])
    for (x, y) in top:
        s.put(x, y, T(MENOS, 2.0 + (x % 3 == 0) * 1.2 - lit(x, y, 15.5, 6, 6)))
    for x in range(11, 21):
        s.put(x, 9, BONE[3] if x % 2 else BONE[2])        # cord
    # bone toggle
    for (x, y) in line_pts(18, 8, 23, 11):
        s.put(x, y, BONE[1]); s.put(x, y + 1, BONE[3])
    # a stitched seam and a white mask-bone patch
    for y in range(14, 27, 2):
        s.put(9 + (y // 4) % 2, y, MENOS[0])
    for (x, y) in ellipse_set(20.0, 21.0, 2.4, 2.0):
        s.put(x, y, BONE[1] if lit(x, y, 20, 21, 2.4) > 0 else BONE[3])
    s.outline(C("06060c"))
    return s


def meditation_mat():
    """Carpet-thin mat (block texture, 16x16): woven rush with an indigo border and a faded
    ink enso in the middle."""
    s = Sprite(16)
    rush = ramp("dcd49a", "c8c080", "b0a868", "948c52")
    indigo = ramp("5a6aa8", "3e4c88", "2c386a", "1e284c")
    for y in range(16):
        for x in range(16):
            if x in (0, 15) or y in (0, 15):
                s.put(x, y, indigo[2] if (x in (0, 15) and y in (0, 15)) else indigo[1] if (x == 0 or y == 0) else indigo[3])
            elif x in (1, 14) or y in (1, 14):
                s.put(x, y, indigo[0] if (x == 1 or y == 1) else indigo[2])
            else:
                w = (x + (y // 2) % 2) % 2
                s.put(x, y, rush[1 + w] if y % 2 else rush[0 + w])
    for k in range(26):
        a = math.radians(-60 + k * 12.5)
        x, y = int(round(7.5 + 3.6 * math.cos(a))), int(round(7.5 + 3.6 * math.sin(a)))
        s.put(x, y, C("6a6450"))
    return s


# ============================================================================ bone craft
BONE_HANDLE = OLDBONE


def bone_tool(kind):
    s = Sprite(32)
    shape, top = head_shapes()[kind]
    # handle: an aged bone shaft with knuckle joints and a red-black binding at the head
    def h(u, v):
        if 4 <= u <= top + 2 and -1 <= v <= 1:
            if u in (4, 5) or u in (20, 21):
                return OLDBONE[0] if v < 0 else OLDBONE[2]
            if top - 4 <= u <= top - 1:
                return RED[3] if (u % 2) else RED[4]
            return OLDBONE[1] if v < 0 else OLDBONE[2] if v == 0 else OLDBONE[3]
        return None
    paint_uv(s, h)
    xs = [p[0] + p[1] for p in shape]
    lo, hi = min(xs), max(xs)
    for (x, y) in shape:
        g = (x + y - lo) / max(1.0, hi - lo)
        c = head_light(shape, BONE, x, y, base=1.0 + g * 2.6)
        s.put(x, y, c)
    # bone texture: pores and a dark Hollow-fragment inlay
    for (x, y) in sorted(shape):
        if hval(x, y, 7) < 0.08 and s.get(x, y) not in (BONE[0], BONE[5]):
            s.put(x, y, BONE[4])
    s.outline(C("1e180e"))
    return s


def bone_knife():
    s = Sprite(32)

    def f(u, v):
        if 26 <= u <= 54:
            w = 3 if u < 44 else max(0, round(3 * (54 - u) / 10.0))
            if -w <= v <= w:
                if v == -w:
                    return BONE[0]
                if v > 0 and (u % 6 == 0):
                    return BONE[4]                        # serration notches on the back
                return BONE[1] if v < 0 else BONE[2] if v < 2 else BONE[3]
        if 23 <= u <= 25 and abs(v) <= 4:
            return RED[3] if v < 0 else RED[4]
        if 6 <= u <= 22 and abs(v) <= 2:
            if u % 4 == 0:
                return MENOS[3]
            return OLDBONE[1] if v < 0 else OLDBONE[2] if v == 0 else OLDBONE[3]
        if 3 <= u <= 5 and abs(v) <= 3:
            return OLDBONE[0] if v < 0 else OLDBONE[3]
        return None
    paint_uv(s, f)
    s.outline(C("1e180e"))
    return s


def bone_spear():
    s = Sprite(32)

    def f(u, v):
        if 44 <= u <= 61:                                 # leaf point of bone
            w = round(4 * min(1.0, (u - 43) / 5.0)) if u < 50 else max(0, round(4 * (61 - u) / 11.0))
            if abs(v) <= w:
                if v == -w:
                    return BONE[0]
                if v == 0:
                    return BONE[2]
                return BONE[1] if v < 0 else BONE[3]
        if 39 <= u <= 43 and abs(v) <= 2:                 # binding
            return RED[2] if (u % 2) else RED[4]
        if 1 <= u <= 40 and -1 <= v <= 1:
            if u % 12 == 0:
                return OLDBONE[0]
            return WOOD[1] if v < 0 else WOOD[2] if v == 0 else WOOD[3]
        return None
    paint_uv(s, f)
    s.outline(C("1e180e"))
    return s


# ============================================================================ blocks
def sekkiseki_bricks():
    s = Sprite(16)
    mortar, mortar2 = C("9a96ac"), C("b4b0c4")
    for y in range(16):
        row = y // 4
        ry = y % 4
        off = 0 if row % 2 == 0 else 4
        for x in range(16):
            bx = (x + off) % 8
            if ry == 3 or bx == 7:
                s.put(x, y, mortar if (ry == 3) else mortar2)
                continue
            lvl = 2.4 + (hval(x // 2, y + row * 3, 3) - 0.5) * 1.2
            if ry == 0 or bx == 0:
                lvl = 1.2
            elif ry == 2 or bx == 6:
                lvl = 3.4
            s.put(x, y, T(SK[1:], lvl))
    for (x, y) in ((3, 1), (4, 1), (5, 2), (11, 5), (12, 6), (9, 9), (10, 9), (2, 13), (3, 14)):
        if s.get(x, y) not in (mortar, mortar2):
            s.put(x, y, VEIN)
    return s


def sekkiseki_bars():
    """Same alpha layout as vanilla iron_bars: three full-height bars and the short cross pieces
    (rows 2-3 between the left bars, 7-8 at the edges, 12-13 between the right bars)."""
    s = Sprite(16)
    m = SK
    for x in (2, 3, 7, 8, 12, 13):
        left = x in (2, 7, 12)
        for y in range(16):
            lvl = (1.6 if left else 4.0) + (0.6 if (y * 5 + x) % 7 == 0 else 0)
            s.put(x, y, T(m, lvl))
    for y, xs in ((2, (4, 5, 6)), (3, (4, 5, 6)), (7, (0, 1, 14, 15)), (8, (0, 1, 14, 15)),
                  (12, (9, 10, 11)), (13, (9, 10, 11))):
        top = y in (2, 7, 12)
        for x in xs:
            s.put(x, y, T(m, 2.0 if top else 4.6))
    for (x, y) in ((2, 5), (7, 10), (12, 1), (12, 9)):
        s.put(x, y, VEIN)
    return s


BRZ = ramp("7c7a88", "5e5c6c", "464454", "32303e", "22202c", "14121c")   # dark iron of the bowl


def summoning_brazier_side():
    """Rows 2-6: the bowl (rim lit at row 2); rows 7-12: bone stem; rows 13-15: iron foot."""
    s = Sprite(16)
    for y in range(16):
        for x in range(16):
            if y <= 1:
                s.put(x, y, BRZ[2])
            elif y == 2:
                s.put(x, y, BRZ[0] if x % 4 else BRZ[1])
            elif y <= 6:
                lvl = 2.0 + (y - 3) * 0.5
                c = T(BRZ, lvl)
                # pale blue runes engraved round the bowl
                if y in (4, 5) and (x % 5 == 1 or (x % 5 == 2 and y == 4)):
                    c = C("9ad8ff") if y == 4 else C("5aa0e0")
                s.put(x, y, c)
            elif y <= 12:
                lvl = 1.4 + (0.9 if x % 3 == 2 else 0) + (y - 7) * 0.15
                if y == 7:
                    lvl = 4.0                             # shadow under the bowl
                s.put(x, y, T(BONE, lvl))
            else:
                s.put(x, y, BRZ[1] if y == 13 else BRZ[3] if y == 14 else BRZ[4])
    return s


def brazier_rim(s):
    for y in range(16):
        for x in range(16):
            if x in (0, 15) or y in (0, 15):
                s.put(x, y, BRZ[3])
            elif x in (1, 14) or y in (1, 14):
                s.put(x, y, BRZ[0] if (x == 1 or y == 1) else BRZ[2])
            elif x in (2, 13) or y in (2, 13):
                s.put(x, y, BRZ[4] if (x == 2 or y == 2) else BRZ[3])


def summoning_brazier_top():
    s = Sprite(16)
    brazier_rim(s)
    ash = ramp("a8a6ac", "8c8a92", "6e6c76", "54525c", "3c3a44")
    for y in range(3, 13):
        for x in range(3, 13):
            h = hval(x, y, 41)
            d = math.hypot(x - 7.5, y - 7.5)
            s.put(x, y, T(ash, 1.2 + d * 0.25 + (h - 0.5) * 2.0))
    for (x, y) in ((6, 6), (9, 8), (7, 10)):
        s.put(x, y, C("2a2830"))
    for (x, y) in ((5, 8), (6, 8), (10, 5)):
        s.put(x, y, BONE[2])                              # charred bone chips
    return s


def summoning_brazier_top_lit():
    s = Sprite(16)
    brazier_rim(s)
    flame = ramp("ffffff", "eefcff", "c4f0ff", "8ad4ff", "4aa0f0", "2a64c0")
    for y in range(3, 13):
        for x in range(3, 13):
            d = math.hypot(x - 7.5, y - 7.5)
            h = hval(x, y, 77)
            s.put(x, y, T(flame, d * 0.75 + (h - 0.5) * 1.6))
    return s


def summoning_brazier_bottom():
    s = Sprite(16)
    for y in range(16):
        for x in range(16):
            lvl = 2.2 + (hval(x, y, 5) - 0.5) * 0.8
            if x in (0, 15) or y in (0, 15):
                lvl = 3.4
            s.put(x, y, T(BRZ, lvl))
    for (x, y) in ((3, 3), (12, 3), (3, 12), (12, 12), (7, 7), (8, 8)):
        s.put(x, y, BRZ[0])
        s.put(x + 1, y + 1, BRZ[5])
    return s


# ============================================================================ mob effects (18x18)
def bound():
    s = Sprite(18)
    for (cx, cy) in ((5.5, 11.5), (12.5, 6.0)):
        stone_ring(s, cx, cy, 4.6, 3.8, 1.8)
    for (x, y) in ((8, 9), (9, 8), (10, 8)):
        s.put(x, y, IRON[2])
    s.outline(SK_OUT)
    return s


def sealed():
    """A blue spirit flame struck through by a red bar."""
    s = Sprite(18)
    flame = poly_set([(9, 1), (13, 7), (14, 12), (11, 16), (6, 16), (3, 12), (5, 7), (7, 9)])
    for (x, y) in flame:
        d = math.hypot((x - 8.5) * 1.2, y - 12)
        s.put(x, y, T(QB, d * 0.55))
    s.outline(C("0e2a60"))
    for (x, y) in line_pts(2, 15, 15, 2):
        s.put(x, y, RED[2]); s.put(x + 1, y, RED[3])
    for (x, y) in line_pts(1, 15, 14, 2):
        if not s.get(x, y) in (RED[2], RED[3]):
            s.put(x, y, RED[1])
    return s


def royal_feast_effect():
    """A gold-trimmed lacquer bowl of rice."""
    s = Sprite(18)
    lacq = ramp("8a3030", "6a1c20", "4a1016", "300a0e")
    for (x, y) in ellipse_set(8.5, 9.5, 7.2, 2.6):
        s.put(x, y, T(PAPER, 0.6 - lit(x, y, 8.5, 9.5, 7) * 0.8))
    for (x, y) in ellipse_set(8.5, 8.0, 5.5, 3.0):
        if y <= 9:
            s.put(x, y, T(PAPER, 0.2 - lit(x, y, 8.5, 8, 5)))
    bowl = {(x, y) for (x, y) in ellipse_set(8.5, 10.0, 7.5, 6.0) if y >= 10}
    for (x, y) in bowl:
        s.put(x, y, T(lacq, 1.4 - lit(x, y, 8.5, 12, 7) * 1.6))
    for x in range(2, 16):
        s.put(x, 11, BRASS[1] if x < 10 else BRASS[2])
    s.outline(C("1a0808"))
    return s


# ============================================================================ Tentoken cloak layer
def tentoken_layer():
    """Chest layer (body + arms): the sky-blue cloak worn like a mantle, white cloud trim at the
    hem and cuffs, cloud collar round the neck."""
    s = Sprite(64, 32)
    G.paint(s, G.BODY, G.kosode_body(SKY, CLOUD, CLOUD, base=2.2, last=11, v_skin=False))
    G.paint(s, G.ARM, G.kosode_arm(SKY, CLOUD, base=2.2, cuff=11))

    def trim_body(f, x, y, fw, fh):
        if f in ("top", "bottom"):
            return None
        gx = {"right": 0, "front": 4, "left": 12, "back": 16}[f] + x
        ph = gx % 4
        edge = 9 if ph in (1, 2) else 10                 # scalloped cloud hem
        if y >= edge:
            return T(CLOUD, 1.0 + G.FACE_LVL[f] + (y - 9) * 0.5 + (0.8 if ph == 3 else 0))
        if y == edge - 1 and ph in (0, 3):
            return T(SKY, 1.0)
        return None
    G.paint(s, G.BODY, trim_body)

    def trim_arm(f, x, y, fw, fh):
        if f in ("top", "bottom"):
            return None
        gx = {"right": 0, "front": 4, "left": 8, "back": 12}[f] + x
        ph = gx % 4
        if y >= (9 if ph in (1, 2) else 10) and y <= 11:
            return T(CLOUD, 1.0 + G.FACE_LVL[f] + (y - 9) * 0.5)
        if y == 0:
            return T(CLOUD, 0.8 + G.FACE_LVL[f])         # cloud shoulder roll
        return None
    G.paint(s, G.ARM, trim_arm)
    # cloud scroll motifs on the back
    fx, fy, fw, fh = G.faces(G.BODY)["back"]
    for (x, y) in ((2, 3), (3, 2), (4, 2), (5, 3), (4, 4), (3, 5), (4, 6), (5, 6)):
        s.put(fx + x, fy + y, SKY[1])
    return s


# ============================================================================ Training Dummy entity skin
# The dummy renders with the vanilla armour stand model (64x64, CombatClient.DummyRenderer); each box below is
# (u, v, w, h, d) from ArmorStandModel.createBodyLayer, unwrapped in the standard box UV layout.
STAND_BOXES = {
    "head": (0, 0, 2, 7, 2), "right_leg": (8, 0, 2, 11, 2), "right_body_stick": (16, 0, 2, 7, 2),
    "right_arm": (24, 0, 2, 12, 2), "left_arm": (32, 16, 2, 12, 2), "left_leg": (40, 16, 2, 11, 2),
    "left_body_stick": (48, 16, 2, 7, 2), "body": (0, 26, 12, 3, 3), "base_plate": (0, 32, 12, 1, 12),
    "shoulder_stick": (0, 48, 8, 2, 2),
}
STAND_FACE_LVL = {"top": -0.6, "bottom": 0.9, "right": 0.35, "front": 0.0, "left": 0.35, "back": 0.6}


def stand_box(s, box, paint):
    """Calls paint(face, x, y, fw, fh) for every texel of one armour stand box and puts the colour it returns."""
    u, v, w, h, d = STAND_BOXES[box]
    faces = {"top": (u + d, v, w, d), "bottom": (u + d + w, v, w, d), "right": (u, v + d, d, h),
             "front": (u + d, v + d, w, h), "left": (u + d + w, v + d, d, h), "back": (u + 2 * d + w, v + d, w, h)}
    for f, (fx, fy, fw, fh) in faces.items():
        for y in range(fh):
            for x in range(fw):
                c = paint(f, x, y, fw, fh)
                if c is not None:
                    s.put(fx + x, fy + y, c)


def training_dummy_skin():
    """Straw bundles lashed with rope on a wooden frame, a burlap sack head with a painted red target dot,
    on a plank base: the Academy practice dummy in the armour stand's UV layout."""
    rnd = random.Random(1603)
    s = Sprite(64, 64)

    def straw(rope_rows=()):
        def paint(f, x, y, fw, fh):
            lvl = 1.7 + STAND_FACE_LVL[f] + rnd.choice((-0.6, 0, 0, 0.4, 0.8))
            if f in ("top", "bottom"):
                return T(HAY, lvl + 0.6)                                   # cut straw ends
            if y in rope_rows:
                return T(SACK, 3.2 + STAND_FACE_LVL[f])
            if (x + y * 2) % 5 == 0:
                lvl += 0.9                                                 # dark strand between stalks
            return T(HAY, lvl)
        return paint

    def wood(f, x, y, fw, fh):
        lvl = 2.2 + STAND_FACE_LVL[f] + rnd.choice((-0.3, 0, 0, 0.3))
        if f in ("top", "bottom"):
            return T(WOOD, lvl + 0.4 if (x + y) % 2 else lvl)              # end grain
        if (y * 3 + x) % 7 == 0:
            lvl += 0.8                                                     # grain streak
        return T(WOOD, lvl)

    # Sack head: burlap weave, a rope tie at the neck, the red target on the front.
    def head(f, x, y, fw, fh):
        lvl = 1.6 + STAND_FACE_LVL[f] + (0.4 if (x + y) % 2 else 0) + rnd.choice((-0.3, 0, 0.3))
        if f in ("top", "bottom"):
            return T(SACK, lvl + 0.3)
        if y >= fh - 2:
            return T(SACK, 3.4 + STAND_FACE_LVL[f])                        # rope tie
        if f == "front" and y in (2, 3):
            return RED[2] if y == 2 else RED[3]                            # painted target dot
        if f == "back" and y == 2:
            return T(SACK, lvl + 1.2)                                      # stitched seam
        return T(SACK, lvl)
    stand_box(s, "head", head)
    for arm in ("right_arm", "left_arm"):
        stand_box(s, arm, straw(rope_rows=(2, 3, 9)))
    for stick in ("right_body_stick", "left_body_stick"):
        stand_box(s, stick, straw(rope_rows=(0, 5)))
    stand_box(s, "body", straw(rope_rows=()))
    # rope binding round the middle of the shoulder bundle
    u, v, w, h, d = STAND_BOXES["body"]
    for y in range(v + d, v + d + h):
        for x in (u + d + 5, u + d + 6, u + 2 * d + w + 5, u + 2 * d + w + 6):
            s.put(x, y, SACK[3])
    for leg in ("right_leg", "left_leg"):
        stand_box(s, leg, wood)
    stand_box(s, "shoulder_stick", wood)

    def plank(f, x, y, fw, fh):
        lvl = 2.0 + STAND_FACE_LVL[f] + rnd.choice((-0.3, 0, 0, 0.3))
        if f in ("top", "bottom"):
            if x % 4 == 3:
                return T(WOOD, lvl + 1.4)                                  # plank seam
            if (x * 5 + y) % 9 == 0:
                lvl += 0.7
            return T(WOOD, lvl)
        return T(WOOD, lvl + 0.5)
    stand_box(s, "base_plate", plank)
    return s


# ============================================================================ registry
ITEMS = {
    "sekkiseki_shard": sekkiseki_shard, "sekkiseki_cuffs": sekkiseki_cuffs,
    "sekkiseki_dagger": sekkiseki_dagger, "sekkiseki_buckler": sekkiseki_buckler,
    "tentoken": tentoken, "shunko_wraps": shunko_wraps, "reiraku_compass": reiraku_compass,
    "recall_talisman": recall_talisman, "soul_forge_hammer": soul_forge_hammer,
    "spirit_arrow_quiver": spirit_arrow_quiver,
    "ginto_heizen": ginto_heizen, "ginto_gritz": ginto_gritz, "ginto_wolke": ginto_wolke,
    "ginto_sprenger": ginto_sprenger,
    "bokken": bokken, "training_dummy": training_dummy, "reiatsu_weights": reiatsu_weights,
    "menos_hide_bundle": menos_hide_bundle,
    "bone_knife": bone_knife, "bone_spear": bone_spear,
    "bone_pickaxe": lambda: bone_tool("pickaxe"), "bone_axe": lambda: bone_tool("axe"),
    "bone_shovel": lambda: bone_tool("shovel"),
}
BLOCKS = {
    "sekkiseki_bricks": sekkiseki_bricks, "sekkiseki_bars": sekkiseki_bars,
    "summoning_brazier_side": summoning_brazier_side, "summoning_brazier_top": summoning_brazier_top,
    "summoning_brazier_top_lit": summoning_brazier_top_lit, "summoning_brazier_bottom": summoning_brazier_bottom,
    "meditation_mat": meditation_mat,
}
TILING = {"sekkiseki_bricks", "sekkiseki_bars", "summoning_brazier_bottom", "meditation_mat"}
EXTRA = {
    "mob_effect/bound.png": bound, "mob_effect/sealed.png": sealed,
    "mob_effect/royal_feast.png": royal_feast_effect,
    "entity/equipment/humanoid/tentoken.png": tentoken_layer,
    "entity/training_dummy.png": training_dummy_skin,
}


def main():
    save_module(sys.modules[__name__])


if __name__ == "__main__":
    main()
