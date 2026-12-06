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
import refresh as R  # noqa: E402  (texture refresh helpers, see STYLE.md)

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


# ============================================================================ Sekkiseki gear
# ---------------------------------------------------------------------------- Sekkiseki gear
def sekkiseki_shard():
    """Refresh: a tall broken shard of Sekkiseki, pointed at the top, cut in flat facets (one shade each, the
    ridges lit), lavender veins through it, and a small chip lying beside it."""
    s = Sprite(32)
    verts = [(17, 2), (23, 9), (26, 20), (21, 29), (11, 29), (6, 21), (10, 10)]
    shard = flat_facets(s, (16, 18), verts, SKR)
    vein(s, [(8, 20), (13, 18), (17, 22), (23, 19)], shard)
    vein(s, [(18, 7), (17, 12)], shard)
    chip = poly_set([(3, 26), (7, 24), (8, 29), (4, 30)])
    FI.part(s, chip, SKR, 1, 3)
    R.finish_item(s, SKR, VNR)
    return s


def sekkiseki_cuffs():
    """Refresh: a pair of Sekkiseki shackles, thick stone rings lit on their outer upper-left and inner
    lower-right, iron hinge plates, and a short iron chain between them."""
    s = Sprite(32)
    for k, (x, y) in enumerate(line_pts(13, 18, 19, 13)):
        if k % 3 == 1:
            s.put(x, y, IRR[2])
            s.put(x + 1, y + 1, IRR[1])
        else:
            s.put(x, y, IRR[4])
            s.put(x + 1, y, IRR[2])
    for (cx, cy) in ((8.5, 22.0), (23.0, 9.5)):
        ring, hole = ring_soft(s, cx, cy, 7.2, 6.0, 2.6, SKR)
        vein(s, [(int(cx) - 5, int(cy) - 2), (int(cx) - 3, int(cy) - 4), (int(cx) - 1, int(cy) - 5)], ring)
    for (x, y) in ((12, 17), (13, 18), (19, 13), (20, 14)):
        s.put(x, y, IRR[3])
    s.put(12, 17, IRR[5])
    s.put(19, 13, IRR[5])
    R.finish_item(s, SKR, IRR, VNR)
    return s


def sekkiseki_dagger():
    """Refresh: a knapped Sekkiseki blade, its lit face scalloped with flake scars and its shaded face plain,
    a central ridge, an iron collar guard, a leather-bound grip and an iron pommel cap."""
    s = Sprite(32)

    def f(u, v):
        if 28 <= u <= 58:
            w = 4 if u < 46 else max(0, round(4 * (58 - u) / 12.0))
            if abs(v) <= w:
                if v == -w:
                    return SKR[5]
                if v < 0:
                    return SKR[3] if (u - v) % 7 == 0 and u < 54 else SKR[4]     # flake scars
                if v == 0:
                    return SKR[3]
                if v == w:
                    return SKR[1]
                return SKR[2]
        if 25 <= u <= 27 and abs(v) <= 6:
            return IRR[4] if v < -2 else IRR[3] if v < 2 else IRR[2] if v < 5 else IRR[1]
        if 7 <= u <= 24 and abs(v) <= 2:
            if (u + abs(v)) % 4 == 0:
                return LER[1]
            return LER[4] if v < 0 else LER[3] if v == 0 else LER[2]
        if 4 <= u <= 6 and abs(v) <= 3:
            return IRR[4] if v < 0 else IRR[2]
        return None
    paint_uv(s, f)
    for (x, y) in ((17, 12), (18, 12), (21, 8)):
        if s.get(x, y) in SKR[2:5]:
            s.put(x, y, VNR[2])
    R.finish_item(s, SKR, IRR, LER, VNR)
    return s


def sekkiseki_buckler():
    """Refresh: a round buckler, a domed Sekkiseki face set in four segments inside an iron rim with eight
    rivets, an iron boss in the middle, lavender veins in the stone."""
    s = Sprite(32)
    cx, cy, Rr = 15.5, 15.5, 13.0
    disc = ellipse_set(cx, cy, Rr, Rr)
    for (x, y) in disc:
        r = math.hypot(x - cx, y - cy)
        l = lit(x, y, cx, cy, Rr)
        if r > Rr - 2.2:
            k = 5 if l > 0.55 else 4 if l > 0.1 else 3 if l > -0.35 else 2 if l > -0.7 else 1
            s.put(x, y, IRR[k])
        elif r > Rr - 3.0:
            s.put(x, y, SKR[1] if l > -0.2 else SKR[2])           # shadow line inside the rim
        else:
            k = 4 if l * 0.8 + (1 - r / Rr) * 0.5 > 0.55 else 3 if l > -0.25 else 2 if l > -0.65 else 1
            s.put(x, y, SKR[k])
    for ang in (45, 135, 225, 315):
        a = math.radians(ang)
        for t in range(4, 10):
            x, y = int(round(cx + math.cos(a) * t)), int(round(cy + math.sin(a) * t))
            s.put(x, y, SKR[1])
            s.put(x + 1, y, SKR[4] if math.cos(a) < 0 else SKR[3])
    for (x, y) in ((9, 21), (10, 21), (11, 20), (21, 9), (20, 10)):
        s.put(x, y, VNR[2])
    for k in range(8):
        a = math.radians(22.5 + k * 45)
        x, y = int(round(cx + math.cos(a) * (Rr - 1.1))), int(round(cy + math.sin(a) * (Rr - 1.1)))
        s.put(x, y, IRR[5])
        s.put(x + 1, y + 1, IRR[0])
    boss = ellipse_set(cx, cy, 3.6, 3.6)
    FI.part(s, boss, IRR, 1, 4, curve=0.3)
    s.put(14, 14, IRR[5])
    R.finish_item(s, IRR, SKR, VNR)
    return s


# ============================================================================ artifacts
def tentoken():
    """Refresh: the Heavenly Cloak hanging open from its clasp: sky-blue cloth in crisp vertical folds (lit
    crest, flank, shaded trough), the dark inside showing down the front opening, white cloud puffs along
    the hem and round the collar, cloud scrolls on the panels and a brass clasp."""
    s = Sprite(32)
    body = poly_set([(12, 4), (19, 4), (25, 9), (29, 27), (23, 29), (16, 28), (8, 29), (2, 27), (6, 9)])
    for (x, y) in body:
        ph = (x + 1) % 5
        k = 4 if ph == 0 else 3 if ph in (1, 4) else 2
        if x >= 22:
            k -= 1
        if x <= 6 and y > 9:
            k = min(5, k + 1)
        s.put(x, y, SKYR[max(0, k)])
    for y in range(9, 29):
        w = 1 + (y - 9) // 7
        for x in range(16 - w, 16 + w):
            if (x, y) in body:
                s.put(x, y, SKYR[0] if x >= 16 else SKYR[1])
    for cx_ in (4.5, 9.5, 14.0, 18.5, 23.0, 27.5):
        puff(s, cx_, 26.6 + (0.6 if cx_ in (9.5, 23.0) else 0), 2.6)
    for (x, y) in list(s.px):
        if y >= 29:
            s.put(x, y, None)
    for (x, y) in ((8, 15), (9, 14), (10, 14), (11, 15), (10, 16), (21, 18), (22, 17), (23, 17), (24, 18), (23, 19)):
        s.put(x, y, SKYR[5])
    for cx_, cy_ in ((11.5, 5.2), (15.5, 4.2), (19.5, 5.2)):
        puff(s, cx_, cy_, 2.6)
    s.put(15, 7, BRR[5])
    s.put(16, 7, BRR[3])
    s.put(15, 8, BRR[3])
    s.put(16, 8, BRR[1])
    R.finish_item(s, SKYR, CLDR, BRR)
    return s


def shunko_wraps():
    """Refresh: a cloth-wrapped forearm guard lying diagonally (hand end top-right), banded like a cylinder,
    the bandage turns as crisp slanted lines, two black straps, loose tails snapping out behind and opaque
    wind streaks round it."""
    s = Sprite(32)

    def inside(u, v):
        if 12 <= u <= 50 and abs(v) <= 5.5 - (u - 12) * 0.05:
            return True
        return 51 <= u <= 55 and -5 <= v <= 3
    body = in_uv(inside)
    for (x, y) in body:
        u, v = uv(x, y)
        k = 4 if v <= -3 else 3 if v <= 0 else 2 if v <= 3 else 1
        if 22 <= u <= 24 or 40 <= u <= 42:
            s.put(x, y, MENR[min(5, k + 1)])
            continue
        if (u + v * 0.5) % 5.0 < 1.0:
            k -= 1
        s.put(x, y, CLDR[max(0, k)])
    for pts, k in (([(6, 24), (3, 22), (1, 24)], 0), ([(7, 27), (4, 29), (1, 28)], 1)):
        for i in range(len(pts) - 1):
            for (x, y) in line_pts(*pts[i], *pts[i + 1]):
                if not s.has(x, y):
                    s.put(x, y, CLDR[3 - k])
                if not s.has(x, y + 1):
                    s.put(x, y + 1, CLDR[1])
    R.finish_item(s, CLDR, MENR)
    hi_, lo_ = C("c4f6ff"), C("6ccfee")
    for pts, c in (([(2, 10), (5, 7), (9, 5)], hi_), ([(4, 15), (7, 12)], lo_),
                   ([(18, 30), (23, 28), (27, 25)], hi_), ([(25, 30), (29, 27)], lo_), ([(26, 3), (29, 2)], hi_)):
        for i in range(len(pts) - 1):
            for (x, y) in line_pts(*pts[i], *pts[i + 1]):
                if not s.has(x, y):
                    s.put(x, y, c)
    return s


def reiraku_compass():
    """Refresh: a brass pocket compass on two twisting red spirit ribbons: a brass case lit upper-left, a
    paper face with ticks, a red north needle and a steel tail, a brass bail."""
    s = Sprite(32)
    cx, cy, Rr = 13.5, 18.5, 10.0
    for pts in ([(18, 9), (21, 5), (25, 4), (28, 7), (27, 11), (29, 15), (31, 17)], [(16, 8), (14, 4), (16, 1), (20, 1)]):
        for k, (x, y) in enumerate(thick_path(pts)):
            flip = (k // 5) % 2
            s.put(x, y, REDR[4] if not flip else REDR[2])
            s.put(x, y + 1, REDR[3] if not flip else REDR[1])
    for (x, y) in ellipse_set(cx, cy, Rr, Rr):
        r = math.hypot(x - cx, y - cy)
        l = lit(x, y, cx, cy, Rr)
        if r > Rr - 2.0:
            s.put(x, y, BRR[5 if l > 0.55 else 4 if l > 0.1 else 3 if l > -0.35 else 2 if l > -0.7 else 1])
        elif r > Rr - 2.8:
            s.put(x, y, BRR[1] if l > 0 else BRR[2])
        else:
            s.put(x, y, PAPR[4] if l > 0.3 else PAPR[3] if l > -0.4 else PAPR[2])
    for k in range(8):
        a = math.radians(k * 45)
        rr = Rr - 3.4 if k % 2 == 0 else Rr - 3.2
        s.put(int(round(cx + math.cos(a) * rr)), int(round(cy + math.sin(a) * rr)), PAPR[1] if k % 2 else INKC)
    for (x, y) in line_pts(14, 18, 19, 13):
        s.put(x, y, REDR[3])
        s.put(x, y + 1, REDR[1])
    for (x, y) in line_pts(13, 19, 9, 23):
        s.put(x, y, IRR[4])
        s.put(x + 1, y, IRR[2])
    s.put(19, 13, REDR[5])
    s.put(13, 18, BRR[5])
    s.put(14, 19, BRR[2])
    for (x, y) in ((12, 7), (13, 6), (14, 6), (15, 7)):
        s.put(x, y, BRR[4] if y == 6 else BRR[2])
    R.finish_item(s, BRR, PAPR, REDR, IRR)
    return s


def recall_talisman():
    """Refresh: a paper ofuda, lit down its left edge and shaded down its right, one corner curling, red border
    lines, the brush-ink seal glyphs, a red round stamp, a red cord at the top and two small spirit sparkles."""
    s = Sprite(32)
    paper = poly_set([(10, 3), (21, 3), (22, 28), (11, 29)])
    for (x, y) in paper:
        k = 4 if x <= 11 else 1 if x >= 21 else 2 if x >= 19 else 3
        s.put(x, y, PAPR[k])
    s.put(21, 28, None)
    s.put(22, 28, None)
    s.put(21, 27, PAPR[1])
    s.put(20, 28, PAPR[0])
    for x in range(11, 22):
        s.put(x, 5, REDR[3])
        s.put(x, 26, REDR[3])
    glyph = ["..#####..", "....#....", ".#######.", "...#.#...", "..#...#..", ".........", "...###...",
             "..#...#..", "..#####..", "....#....", "#########", "....#....", "...#.#...", "..#...#.."]
    for j, row in enumerate(glyph):
        for i, ch in enumerate(row):
            if ch == "#":
                s.put(12 + i, 7 + j, INKC)
    for (x, y) in ellipse_set(16.5, 23.5, 2.3, 2.0):
        s.put(x, y, REDR[3])
    s.put(16, 23, REDR[5])
    s.put(17, 24, PAPR[3])
    for (x, y) in ((16, 1), (15, 2), (17, 2), (16, 3)):
        s.put(x, y, REDR[2] if y != 1 else REDR[4])
    R.finish_item(s, PAPR, REDR)
    FI.sparkle(s, 6, 8, QBR)
    FI.sparkle(s, 26, 20, QBR)
    return s


def soul_forge_hammer():
    """Refresh (soft style): a smith's forge hammer. A block head with chamfered corners, lit along its top
    and its peen end, a darker iron collar with two rivets where the haft passes through, and the
    striking face white-hot: the heat creeps into the iron in three hard bands (yellow, orange, red)
    instead of a smooth gradient. The haft is two-tone wood with a leather grip bound in diagonal turns
    and an iron butt cap. No translucent glow; one outline colour per part."""
    s = Sprite(32)

    def f(u, v):
        if 41 <= u <= 53 and -11 <= v <= 11:                 # the head, across the haft
            if (u in (41, 53)) and (v <= -10 or v >= 10):
                return None                                   # chamfered corners
            if v >= 10:
                return FIRE[1] if u >= 47 else FIRE[2]        # striking face, white-hot
            if v >= 5:                                        # the heat fades into the iron in soft steps
                return (FIRE[5], FIRE[4], FIRE[3], FIRE[2], FIRE[2])[v - 5] if u < 52 or v >= 8 else IRON[4]
            if 45 <= u <= 49 and -3 <= v <= 3:                # collar round the eye
                if (u, v) in ((46, -2), (48, 2)):
                    return IRON[0]                            # rivet heads
                return IRON[3] if v < 0 else IRON[4]
            if u >= 52:
                return IRON[1]                                # lit top face
            if v <= -9:
                return IRON[1] if u >= 47 else IRON[2]        # peen end, toward the light
            if u <= 42:
                return IRON[4]                                # underside, away from the light
            return IRON[2] if v < -4 else IRON[3] if u >= 47 or v < 2 else IRON[4]   # soft turn away
        if 4 <= u <= 40 and -2 <= v <= 1:                    # haft
            if u <= 15:                                       # leather grip, bound in diagonal turns
                if (u + v) % 4 == 0:
                    return LEATH[4]
                return LEATH[1] if v < 0 else LEATH[2]
            return WOOD[1] if v < 0 else WOOD[2]
        if 1 <= u <= 3 and -2 <= v <= 2:                     # iron butt cap
            return IRON[1] if v < 0 else IRON[3]
        return None
    paint_uv(s, f)
    R.finish_item(s, IRON, FIRE, WOOD, LEATH)
    return s


def spirit_arrow_quiver():
    """Refresh: a leather quiver with a rolled rim, two straps with brass rivets and a base cap, three arrows
    of Reishi standing out of it with chevron fletching (opaque, no glow)."""
    s = Sprite(32)

    def arrows(u, v):
        for off in (-4, 0, 4):
            if 38 <= u <= 54 and v == off:
                return QBR[3] if (u // 2) % 2 else QBR[2]
            if 50 <= u <= 60 and abs(v - off) <= (60 - u) // 3 and abs(v - off) >= 1:
                return QBR[5] if v < off else QBR[4]
            if 55 <= u <= 60 and v == off:
                return QBR[5]
        return None
    paint_uv(s, arrows)

    def q(u, v):
        if 4 <= u <= 40 and abs(v) <= 6:
            if u >= 38:
                return LER[5] if v < 0 else LER[3]
            if 26 <= u <= 28 or 10 <= u <= 12:
                return BRR[4] if (u in (11, 27) and v in (-1, 1)) else LER[1]
            if v == -6:
                return LER[5]
            if v >= 5:
                return LER[1]
            return LER[4] if v < -2 else LER[3] if v < 2 else LER[2]
        if 1 <= u <= 3 and abs(v) <= 5:
            return LER[2] if v < 0 else LER[0]
        return None
    paint_uv(s, q)
    R.finish_item(s, LER, QBR, BRR)
    return s


# ============================================================================ Ginto variants
def ginto_base(content, cap=None):
    """Refresh: one fat silver tube of liquid Reishi lying diagonally: silver end caps banded like cylinders,
    the liquid lit along its upper side with a broken glint line, a short stopper."""
    s = Sprite(32)

    def f(u, v):
        if 10 <= u <= 50 and abs(v) <= 4:
            if u <= 13 or u >= 47:
                return SILR[4] if v < -1 else SILR[3] if v < 1 else SILR[2] if v < 3 else SILR[1]
            if u in (14, 46):
                return SILR[1]
            if abs(v) == 4:
                return SILR[4] if v < 0 else SILR[1]
            if v == -3 and u % 6:
                return content[4]
            return content[3] if v < 0 else content[2] if v < 2 else content[1]
        if 51 <= u <= 52 and abs(v) <= 2:
            return SILR[2]
        return None
    paint_uv(s, f)
    return s


def ginto_heizen():
    """Refresh: gold Ginto, a flat blade of light streaking out beside it (opaque, two tones)."""
    s = ginto_base(GOLDL)
    R.finish_item(s, SILR, GOLDL)
    for k, (x, y) in enumerate(line_pts(3, 22, 22, 3)):
        if not s.has(x, y):
            s.put(x, y, C("fff8d8") if k % 5 else C("ffffff"))
        if not s.has(x + 1, y):
            s.put(x + 1, y, C("ffd85a"))
    return s


def ginto_gritz():
    """Refresh: violet Ginto with a small five-point cage sigil beside it."""
    s = ginto_base(VIOL)
    R.finish_item(s, SILR, VIOL)
    cx, cy, Rr = 22.5, 22.5, 6.0
    pts = [(cx + Rr * math.cos(math.radians(-90 + 72 * k)), cy + Rr * math.sin(math.radians(-90 + 72 * k))) for k in range(5)]
    for k in range(5):
        a, b = pts[k], pts[(k + 2) % 5]
        for (x, y) in line_pts(round(a[0]), round(a[1]), round(b[0]), round(b[1])):
            s.put(x, y, VIOL[3])
    for (x, y) in pts:
        s.put(round(x), round(y), C("ffffff"))
    R.finish_item(s, SILR, VIOL)
    return s


def ginto_wolke():
    """Refresh: white Ginto with a soft cloud billowing out beside it."""
    s = ginto_base(WHTL)
    for cx_, cy_, r in ((20.5, 25.0, 3.2), (25.0, 23.5, 3.6), (28.0, 26.5, 2.6), (23.0, 27.5, 2.8)):
        puff(s, cx_, cy_, r)
    R.finish_item(s, SILR, WHTL, CLDR)
    return s


def ginto_sprenger():
    """Refresh: five small tubes stood in a pentagon, joined by an opaque line of Reishi."""
    s = Sprite(32)
    cx, cy, Rr = 15.5, 16.5, 10.5
    pts = [(cx + Rr * math.cos(math.radians(-90 + 72 * k)), cy + Rr * math.sin(math.radians(-90 + 72 * k))) for k in range(5)]
    for (px_, py_) in pts:
        x0, y0 = int(round(px_)) - 1, int(round(py_)) - 4
        for y in range(y0, y0 + 8):
            for x in range(x0, x0 + 3):
                k = 2 - (x - x0)
                if y <= y0 + 1 or y >= y0 + 6:
                    s.put(x, y, SILR[k + 2])
                else:
                    s.put(x, y, DEEPL[k + 1] if y > y0 + 2 else DEEPL[4])
    R.finish_item(s, SILR, DEEPL)
    for k in range(5):
        a, b = pts[k], pts[(k + 1) % 5]
        for (x, y) in line_pts(round(a[0]), round(a[1]), round(b[0]), round(b[1])):
            if not s.has(x, y):
                s.put(x, y, QBR[4])
    return s


# ============================================================================ training gear
# ---------------------------------------------------------------------------- training gear
def bokken():
    """Refresh: a wooden practice sword of pale oak, a long gentle curve, the back lit, a grain line down
    the flat, a rounded tip; a small black guard and a darker wooden handle."""
    s = Sprite(32)

    def f(u, v):
        if 22 <= u <= 59:
            w = 3 if u < 55 else max(0, 3 - (u - 55))
            vv = v + round(0.25 * ((u - 22) / 37.0) ** 2 * 6)
            if abs(vv) <= w:
                if vv == -w:
                    return LWR[5]
                if (vv == -1 and 27 <= u <= 45) or (vv == 1 and 36 <= u <= 53):
                    return LWR[3] if vv < 0 else LWR[1]
                return LWR[4] if vv < 0 else LWR[3] if vv == 0 else LWR[2] if vv < w else LWR[1]
        if 19 <= u <= 21 and abs(v) <= 5:
            return MENR[4] if v < 0 else MENR[2]
        if 4 <= u <= 18 and abs(v) <= 2:
            return WDR[4] if v < 0 else WDR[3] if v == 0 else WDR[1]
        return None
    paint_uv(s, f)
    R.finish_item(s, LWR, MENR, WDR)
    return s


def training_dummy():
    """Refresh: an Academy practice dummy: bundles of straw in crisp strands for its body and arms, rope
    bindings, a burlap sack head painted with a red target, on a wooden post and foot."""
    s = Sprite(32)
    for y in range(18, 29):
        for x in range(15, 18):
            s.put(x, y, WDR[4] if x == 15 else WDR[3] if x == 16 else WDR[1])
    for x in range(11, 22):
        s.put(x, 29, WDR[4] if x < 13 else WDR[3])
        s.put(x, 30, WDR[1])
    body = poly_set([(11, 11), (20, 11), (21, 21), (10, 21)])
    arms = poly_set([(4, 12), (27, 12), (27, 15), (4, 15)])
    straw = body | arms
    for (x, y) in straw:
        l = lit(x, y, 15.5, 15, 9)
        k = 4 if l > 0.35 else 3 if l > -0.3 else 2
        if (x in range(10, 22) and y > 11 and (x * 2 + 1) % 3 == 0) or ((x, y) in arms and (x, y) not in body and y == 13 and x % 3 == 0):
            k -= 1                                               # strands
        s.put(x, y, HAYR[max(0, k)])
    for x in (4, 27):
        for y in (11, 16):
            s.put(x, y, HAYR[3])
    for x in range(10, 22):
        s.put(x, 17, SACKR[1])
    for y in range(12, 16):
        s.put(8, y, SACKR[1])
        s.put(23, y, SACKR[1])
    head = ellipse_set(15.5, 6.0, 4.8, 4.6)
    FI.part(s, head, SACKR, 1, 4, curve=0.3)
    for (x, y) in ellipse_set(15.5, 6.5, 2.4, 2.4):
        if math.hypot(x - 15.5, y - 6.5) > 1.3:
            s.put(x, y, REDR[3] if x + y < 22 else REDR[2])
    s.put(15, 6, REDR[3])
    s.put(16, 6, REDR[2])
    s.put(15, 7, REDR[2])
    s.put(16, 7, REDR[1])
    for x in range(13, 19):
        s.put(x, 10, SACKR[1])
    R.finish_item(s, WDR, HAYR, SACKR, REDR)
    return s


def reiatsu_weights():
    """Refresh: a pair of heavy iron leg weights, thick rings lit outside upper-left and inside lower-right,
    glowing seal script on their top bands, bound together with spirit thread and a paper sealing tag."""
    s = Sprite(32)
    for (cx, cy) in ((11.0, 20.0), (21.0, 12.0)):
        ring, hole = ring_soft(s, cx, cy, 8.0, 5.2, 3.2, IRR)
        for (x, y) in ring:
            if y < cy - 3 and abs(x - cx) <= 4 and x % 2 == 0:
                s.put(x, y, QBR[5] if x % 4 == 0 else QBR[4])
    for (x, y) in line_pts(14, 16, 18, 13):
        s.put(x, y, CLDR[4])
    for (x, y) in poly_set([(20, 21), (24, 21), (24, 28), (20, 28)]):
        s.put(x, y, PAPR[4] if x < 22 else PAPR[3] if x < 24 else PAPR[1])
    for (x, y) in ((21, 23), (22, 23), (22, 24), (21, 25), (22, 26)):
        s.put(x, y, INKC)
    for (x, y) in line_pts(18, 17, 21, 21):
        s.put(x, y, CLDR[3])
    R.finish_item(s, IRR, PAPR, CLDR, QBR)
    return s


def menos_hide_bundle():
    """Refresh: a sack of black Menos hide, lit along its upper-left and folded in crisp creases, the neck
    gathered under a flared top, a bone cord with a bone toggle, a stitched seam and a white mask-bone patch."""
    s = Sprite(32)
    sack = ellipse_set(15.5, 20.5, 11.0, 9.0) | poly_set([(11, 9), (20, 9), (22, 13), (9, 13)])
    for (x, y) in sack:
        l = lit(x, y, 15.5, 19, 11)
        k = 4 if l > 0.55 else 3 if l > 0.1 else 2 if l > -0.4 else 1
        s.put(x, y, MENR[k])
    for (a, b) in (((12, 14), (9, 22)), ((19, 14), (23, 24)), ((15, 15), (15, 27))):
        for p in line_pts(*a, *b)[1:]:
            if p in sack:
                s.put(*p, R.step(MENR, s.get(*p), -1))
                q = (p[0] - 1, p[1])
                if q in sack:
                    s.put(*q, R.step(MENR, s.get(*q), 1))
    top = poly_set([(10, 4), (21, 4), (19, 8), (12, 8)])
    for (x, y) in top:
        s.put(x, y, MENR[4] if x % 3 == 1 else MENR[3] if x < 17 else MENR[2])
    for x in range(11, 21):
        s.put(x, 9, BONER[3] if x % 2 else BONER[2])
    for (x, y) in line_pts(18, 8, 23, 11):
        s.put(x, y, BONER[5])
        s.put(x, y + 1, BONER[2])
    for y in range(14, 27, 2):
        s.put(9 + (y // 4) % 2, y, MENR[5])
    for (x, y) in ellipse_set(20.0, 21.0, 2.4, 2.0):
        s.put(x, y, BONER[5] if lit(x, y, 20, 21, 2.4) > 0 else BONER[3])
    R.finish_item(s, MENR, BONER)
    return s


def meditation_mat():
    """Refresh (16x16 block): a thin mat of woven rush, the weave as crisp offset blocks in soft close shades,
    an indigo border lit on its top and left edge, and a faded ink enso brushed in the middle."""
    rush = R.soft_ramp("c4bc7a", 5, spread=0.22)
    indigo = R.soft_ramp("3e4c88", 5, spread=0.35)
    ink = R.soft_ramp("5e5846", 3, spread=0.25)
    t = R.Tile(16)
    for y in range(16):
        for x in range(16):
            if x in (0, 15) or y in (0, 15):
                t.put(x, y, indigo[3] if (x == 0 or y == 0) and not (x == 15 or y == 15) else indigo[1])
            elif x in (1, 14) or y in (1, 14):
                t.put(x, y, indigo[4] if (x == 1 or y == 1) and not (x == 14 or y == 14) else indigo[2])
            else:
                row = y // 2
                ph = (x + (row % 2) * 2) % 4
                t.put(x, y, rush[(3, 3, 2, 1)[ph]] if y % 2 == 0 else rush[(2, 2, 1, 1)[ph]])
    for k in range(30):
        a = math.radians(-70 + k * 10.5)
        for rr in (3.4, 4.2):
            x, y = int(round(7.5 + rr * math.cos(a))), int(round(7.5 + rr * math.sin(a)))
            if rr > 4 and k > 22:
                continue                                       # the stroke thins toward its end
            t.put(x, y, ink[1] if k < 18 else ink[2])
    return t


# ============================================================================ bone craft
BONE_HANDLE = OLDBONE


def bone_tool(kind):
    """Refresh: a Hollow-bone tool: an old-bone haft with knuckle joints, the head lashed on with red and black
    cord, and a head of fresh bone with its own silhouette for each tool, a few pores in it."""
    s = Sprite(32)
    shape, top = bone_head(kind)

    def h(u, v):
        if 4 <= u <= top + 2 and -1 <= v <= 1:
            if u in (4, 5) or u in (20, 21):
                return OLDR[5] if v < 0 else OLDR[3]             # knuckle joints
            if top - 5 <= u <= top - 1:
                return REDR[3] if u % 2 else MENR[2]             # red and black lashing
            return OLDR[4] if v < 0 else OLDR[3] if v == 0 else OLDR[1]
        if u in (4, 5, 20, 21) and abs(v) == 2:
            return OLDR[3] if v < 0 else OLDR[1]
        return None
    paint_uv(s, h)
    FI.head_part(s, shape, BONER, 1, 4)
    if kind == "axe":
        for u in range(30, 62):
            for v in (-16, -15):
                x, y = xy(u, v) if (u + v) % 2 == 0 else (None, None)
                if x is not None and (x, y) in shape and ((x - 1, y) not in shape or (x, y - 1) not in shape
                                                           or (x + 1, y) not in shape or (x, y + 1) not in shape):
                    s.put(x, y, BONER[5])                          # the ground cutting edge
    if kind == "shovel":
        for u in range(43, 58):
            x, y = xy(u, 0 if u % 2 == 0 else 1)
            if (x, y) in shape:
                s.put(x, y, BONER[5] if u % 2 == 0 else BONER[2])   # the scapula's ridge
    pores = sorted(p for p in shape if all((p[0] + dx, p[1] + dy) in shape for dx, dy in N8))
    for p in pores[2::9][:4]:
        s.put(*p, BONER[1])
    R.finish_item(s, BONER, OLDR, REDR, MENR)
    return s


def bone_knife():
    """Refresh: a bone knife, the blade lit along its back with serration notches on its spine, a red cord
    guard, an old-bone grip in black bindings and a knuckle pommel."""
    s = Sprite(32)

    def f(u, v):
        if 26 <= u <= 54:
            w = 3 if u < 44 else max(0, round(3 * (54 - u) / 10.0))
            if -w <= v <= w:
                if v == -w:
                    return BONER[5] if u % 6 else BONER[2]       # serrated back
                return BONER[4] if v < 0 else BONER[3] if v < 2 else BONER[1]
        if 23 <= u <= 25 and abs(v) <= 4:
            return REDR[3] if v < 0 else REDR[1]
        if 6 <= u <= 22 and abs(v) <= 2:
            if u % 4 == 0:
                return MENR[2]
            return OLDR[4] if v < 0 else OLDR[3] if v == 0 else OLDR[1]
        if 3 <= u <= 5 and abs(v) <= 3:
            return OLDR[5] if v < 0 else OLDR[2]
        return None
    paint_uv(s, f)
    R.finish_item(s, BONER, OLDR, REDR, MENR)
    return s


def bone_spear():
    """Refresh: a bone spear, a leaf-shaped bone point with a lit edge and a central ridge, red cord binding,
    a wooden shaft with old-bone rings."""
    s = Sprite(32)

    def f(u, v):
        if 44 <= u <= 61:
            w = round(4 * min(1.0, (u - 43) / 5.0)) if u < 50 else max(0, round(4 * (61 - u) / 11.0))
            if abs(v) <= w:
                if v == -w:
                    return BONER[5]
                if v == 0:
                    return BONER[3]
                return BONER[4] if v < 0 else BONER[2]
        if 39 <= u <= 43 and abs(v) <= 2:
            return REDR[3] if u % 2 else REDR[1]
        if 1 <= u <= 40 and -1 <= v <= 1:
            if u % 12 == 0:
                return OLDR[4]
            return WDR[4] if v < 0 else WDR[3] if v == 0 else WDR[1]
        return None
    paint_uv(s, f)
    R.finish_item(s, BONER, REDR, WDR, OLDR)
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


# ---------------------------------------------------------------------------- blocks
def sekkiseki_bars():
    """Refresh: Sekkiseki bars in vanilla iron_bars' alpha layout (three full-height 2 px bars and the short
    cross pieces): each bar lit on its left column and shaded on its right, the cross pieces lit on top,
    a few lavender veins."""
    t = R.Tile(16)
    for x in (2, 3, 7, 8, 12, 13):
        left = x in (2, 7, 12)
        for y in range(16):
            t.put(x, y, SKR[4] if left else SKR[2])
    for y, xs in ((2, (4, 5, 6)), (3, (4, 5, 6)), (7, (0, 1, 14, 15)), (8, (0, 1, 14, 15)),
                  (12, (9, 10, 11)), (13, (9, 10, 11))):
        for x in xs:
            t.put(x, y, SKR[4] if y in (2, 7, 12) else SKR[1])
    for (x, y) in ((2, 5), (7, 10), (12, 1), (13, 9)):
        t.put(x, y, VNR[2])
    return t


BRZ = ramp("7c7a88", "5e5c6c", "464454", "32303e", "22202c", "14121c")   # dark iron of the bowl


def summoning_brazier_side():
    """Refresh (rows the model samples): rows 2-6 the bowl, lit along its rim at row 2, pale blue runes cut
    round it; row 7 the shadow under the bowl; rows 8-12 the bone stem; rows 13-15 the iron foot."""
    t = R.Tile(16)
    for y in range(16):
        for x in range(16):
            if y <= 1:
                c = BRZR[2]
            elif y == 2:
                c = BRZR[5] if x % 4 else BRZR[4]
            elif y <= 6:
                c = BRZR[(4, 3, 3, 2)[y - 3]]
                if y in (4, 5) and (x % 5 == 1 or (x % 5 == 2 and y == 4)):
                    c = SPIRIT[3] if y == 4 else SPIRIT[1]
            elif y == 7:
                c = BONER[0]
            elif y <= 12:
                c = BONER[4] if x % 3 == 0 else BONER[3] if x % 3 == 1 else BONER[2]
            else:
                c = BRZR[(4, 2, 1)[y - 13]]
            t.put(x, y, c)
    return t


def summoning_brazier_top():
    """Refresh: the cold brazier from above: an iron rim (lit outer edge, dark inner lip) round a bed of grey
    ash in soft drifts, a few cinders and chips of charred bone."""
    t = R.Tile(16)
    brazier_frame(t)
    ash = R.soft_ramp("7c7a84", 5, spread=0.35)
    f = R.field(41, octaves=((1.0, 8), (0.6, 4)))
    inner = {(x, y): f[(x, y)] - math.hypot(x - 7.5, y - 7.5) * 0.06 for y in range(3, 13) for x in range(3, 13)}
    R.quantise(t, inner, ash, (1, 2, 3, 4), (2, 4, 4, 2))
    for (x, y) in ((6, 6), (9, 8), (7, 10)):
        t.put(x, y, ash[0])
    for (x, y) in ((5, 8), (10, 5)):
        t.put(x, y, BONER[3])
        t.put(x + 1, y, BONER[2])
    return t


def summoning_brazier_top_lit():
    """Refresh: the lit brazier from above: the same iron rim round a spirit flame, white at its heart and
    stepping out through pale and deep blue in crisp, slightly wavering rings."""
    t = R.Tile(16)
    brazier_frame(t)
    f = R.field(77, octaves=((1.0, 4),))
    for y in range(3, 13):
        for x in range(3, 13):
            d = math.hypot(x - 7.5, y - 7.5) + (f[(x, y)] - 0.5) * 1.6
            k = 5 if d < 1.4 else 4 if d < 2.6 else 3 if d < 3.6 else 2 if d < 4.6 else 1 if d < 5.6 else 0
            t.put(x, y, SPIRIT[k])
    return t


def summoning_brazier_bottom():
    """Refresh: the iron underside, a soft dark plate with a lit border, four corner rivets and a centre boss."""
    t = R.soft_tile(BRZR, 5, shades=(1, 2, 3), weights=(1, 3, 1))
    for i in range(16):
        t.put(i, 0, BRZR[4])
        t.put(0, i, BRZR[4])
        t.put(i, 15, BRZR[0])
        t.put(15, i, BRZR[0])
    for (x, y) in ((3, 3), (12, 3), (3, 12), (12, 12), (7, 7)):
        t.put(x, y, BRZR[5])
        t.put(x + 1, y, BRZR[3])
        t.put(x, y + 1, BRZR[3])
        t.put(x + 1, y + 1, BRZR[0])
    return t


# ============================================================================ mob effects (18x18)
# ---------------------------------------------------------------------------- mob effects (18x18)
def bound():
    """Refresh: two linked Sekkiseki shackle rings."""
    s = Sprite(18)
    for (cx, cy) in ((5.5, 11.5), (12.5, 6.0)):
        ring_soft(s, cx, cy, 4.6, 3.8, 1.8, SKR)
    for (x, y) in ((8, 9), (9, 8), (10, 8)):
        s.put(x, y, IRR[3])
    s.put(9, 8, IRR[5])
    R.finish_item(s, SKR, IRR)
    return s


def sealed():
    """Refresh: a blue spirit flame, white at its heart and stepping out to deep blue, struck through by a red
    bar lit along its upper edge."""
    s = Sprite(18)
    flame = poly_set([(9, 1), (13, 7), (14, 12), (11, 16), (6, 16), (3, 12), (5, 7), (7, 9)])
    for (x, y) in flame:
        d = math.hypot((x - 8.5) * 1.2, (y - 12) * 0.9)
        s.put(x, y, SPIRIT[5 if d < 1.6 else 4 if d < 3.0 else 3 if d < 4.4 else 1 if d < 6.4 else 0])
    R.rim_light(s, flame, SPIRIT)
    R.finish_item(s, SPIRIT)
    for (x, y) in line_pts(2, 15, 15, 2):
        s.put(x, y, REDR[4])
        s.put(x + 1, y, REDR[2])
    return s


def royal_feast_effect():
    """Refresh: a gold-trimmed red lacquer bowl heaped with white rice."""
    s = Sprite(18)
    lacq = R.soft_ramp("6a1c20", 5, spread=0.4)
    rice = ellipse_set(8.5, 9.0, 6.6, 3.4) | {(x, y) for (x, y) in ellipse_set(8.5, 8.0, 5.0, 3.6) if y <= 9}
    R.soft_shade(s, rice, PAPR, 2, 4, curve=0.3)
    for (x, y) in ((6, 6), (10, 7), (8, 9), (12, 9)):
        if (x, y) in rice:
            s.put(x, y, PAPR[2])
    bowl = {(x, y) for (x, y) in ellipse_set(8.5, 10.0, 7.5, 6.0) if y >= 10}
    for (x, y) in bowl:
        l = lit(x, y, 8.5, 12, 7)
        s.put(x, y, lacq[4] if l > 0.5 else lacq[3] if l > -0.1 else lacq[2] if l > -0.6 else lacq[1])
    for x in range(2, 16):
        s.put(x, 11, BRR[4] if x < 10 else BRR[2])
    R.finish_item(s, PAPR, lacq, BRR)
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


# STYLE.md: soft hue-shifted ramps, one lit and one shaded edge per part, part-coloured outlines, no noise
# and no translucent glow. Every ramp below is dark..light (index 0 = darkest), unlike the art3 ramps above.
FI = __import__("forge_items")                        # part(), prism(), sparkle(), recentre()


SKR = R.soft_ramp("c2c0d0", 6, spread=0.36)           # sekkiseki stone, pale lavender grey


VNR = R.soft_ramp("a48ccc", 4, spread=0.3)            # its lavender veins


IRR = R.soft_ramp("8a90a0", 6, spread=0.45)           # iron


WDR = R.soft_ramp("9a6e3e", 6, spread=0.35)           # wood


LWR = R.soft_ramp("c8a46c", 6, spread=0.3)            # pale oak (bokken)


LER = R.soft_ramp("7c5034", 6, spread=0.35)           # leather


REDR = R.soft_ramp("c42630", 6, spread=0.4)           # red cord, ribbon, paint


PAPR = R.soft_ramp("e2d6b4", 5, spread=0.22)          # paper


SKYR = R.soft_ramp("5ca8e8", 6, spread=0.38)          # Tentoken sky blue


CLDR = R.soft_ramp("dce6f4", 5, spread=0.22)          # cloud white


BRR = R.soft_ramp("c89a34", 6, spread=0.45)           # brass


QBR = R.soft_ramp("4aa8f0", 6, spread=0.45)           # Quincy Reishi blue


SILR = R.soft_ramp("b2bcc8", 5, spread=0.4)           # Ginto silver


BONER = R.soft_ramp("d8cfb6", 6, spread=0.3)          # fresh bone


OLDR = R.soft_ramp("bba880", 6, spread=0.32)          # old bone (handles)


HAYR = R.soft_ramp("d4ae48", 6, spread=0.33)          # straw


SACKR = R.soft_ramp("b49c74", 6, spread=0.3)          # burlap


MENR = R.soft_ramp("383a50", 6, spread=0.45)          # Menos hide, black


BRZR = R.soft_ramp("4a4858", 6, spread=0.42)          # the brazier's dark iron


SPIRIT = [C("2a64c0"), C("4aa0f0"), C("8ad4ff"), C("c4f0ff"), C("eefcff"), C("ffffff")]   # spirit flame


INKC = C("1e1824")                                    # brush ink


def ring_soft(s, cx, cy, rx, ry, th, rp):
    """A thick shackle ring: the outer surface lit top-left, the inner wall lit bottom-right (it faces the
    light from the other side), the outer top-left rim one step brighter. Returns (ring, hole)."""
    ring = set()
    for (x, y) in ellipse_set(cx, cy, rx, ry):
        if ((x - cx) / max(rx - th, 0.5)) ** 2 + ((y - cy) / max(ry - th, 0.5)) ** 2 > 1.0:
            ring.add((x, y))
    hole = ellipse_set(cx, cy, rx, ry) - ring
    for (x, y) in ring:
        l = lit(x, y, cx, cy, max(rx, ry))
        if any((x + dx, y + dy) in hole for dx, dy in N4):
            k = 1 if l > 0.3 else 2 if l > -0.3 else 3
        else:
            k = 4 if l > 0.4 else 3 if l > -0.15 else 2 if l > -0.6 else 1
            if l > 0.6 and any((x + dx, y + dy) not in ring and (x + dx, y + dy) not in hole for dx, dy in N4):
                k = 5
        s.put(x, y, rp[k])
    return ring, hole


def vein(s, pts, inside):
    """A lavender vein along a polyline, with a paler pixel above it, only where `inside` allows."""
    for i in range(len(pts) - 1):
        for (x, y) in line_pts(*pts[i], *pts[i + 1]):
            if (x, y) in inside:
                s.put(x, y, VNR[1])
                if (x, y - 1) in inside and s.get(x, y - 1) != VNR[1]:
                    s.put(x, y - 1, VNR[3])


def flat_facets(s, centre, verts, rp, bright=0):
    """Faceted stone: one flat shade per triangle centre->edge, picked by how the facet faces the light,
    and the ridges between facets one step lighter. Returns the pixels."""
    cx, cy = centre
    allpx = set()
    n = len(verts)
    for i in range(n):
        a, b = verts[i], verts[(i + 1) % n]
        tri = poly_set([centre, a, b]) - allpx
        mx, my = (a[0] + b[0]) / 2 - cx, (a[1] + b[1]) / 2 - cy
        f = (-mx - my) / ((math.hypot(mx, my) or 1) * 1.414)
        k = 4 if f > 0.55 else 3 if f > 0.05 else 2 if f > -0.5 else 1
        for p in tri:
            s.put(*p, rp[min(len(rp) - 1, k + bright)])
        allpx |= tri
    for v in verts:
        for p in line_pts(round(cx), round(cy), round(v[0]), round(v[1]))[1:-1]:
            if p in allpx:
                s.put(*p, R.step(rp, s.get(*p), 1))
    return allpx


# ---------------------------------------------------------------------------- artifacts
def puff(s, cx, cy, r, rp=None, lo=1, hi=4):
    rp = rp or CLDR
    pts = ellipse_set(cx, cy, r, r * 0.85)
    R.soft_shade(s, pts, rp, lo, hi, curve=0.4)
    return pts


# ---------------------------------------------------------------------------- Ginto variants
GOLDL = R.soft_ramp("f0c840", 5, spread=0.35)


VIOL = R.soft_ramp("a878f0", 5, spread=0.4)


WHTL = R.soft_ramp("c4e0f6", 5, spread=0.25)


DEEPL = R.soft_ramp("3a88e8", 5, spread=0.4)


def bone_head(kind):
    """Bone tool heads, their own silhouettes (not the spirit steel heads in bone colour): a curved fang
    pick with a knob behind, a scapula axe blade with a notched edge, a broad scapula spade with a ridge."""
    if kind == "pickaxe":
        def pick(u, v):
            if -20 <= v <= 0:                                      # the long curved fang
                return abs(u - (44 - v * v / 40.0)) <= max(0.9, 3.0 - abs(v) / 7.0)
            return 0 < v <= 8 and abs(u - 44 + v * 0.25) <= 2.2 - v * 0.22    # the short back spike
        return in_uv(pick), 44
    if kind == "axe":
        def axe(u, v):
            if 40 <= u <= 50 and -4 <= v <= 3:
                return True                                        # the socket round the haft
            if -16 <= v < -4:
                w = 2.6 + (-v - 4) * 0.42                          # the blade flares toward its edge
                notch = v <= -14 and 44 <= u <= 45
                return abs(u - 45) <= w and not notch
            return False
        return in_uv(axe), 45
    def spade(u, v):
        if 36 <= u <= 41 and abs(v) <= 2:
            return True
        return 41 < u <= 60 and abs(v) <= 6.5 * math.sin(math.pi * min(1.0, (u - 40) / 21.0)) ** 0.6 + 0.5
    return in_uv(spade), 39


def brazier_frame(t):
    for y in range(16):
        for x in range(16):
            if x in (0, 15) or y in (0, 15):
                t.put(x, y, BRZR[1])
            elif x in (1, 14) or y in (1, 14):
                t.put(x, y, BRZR[5] if (x == 1 or y == 1) and not (x == 14 or y == 14) else BRZR[2])
            elif x in (2, 13) or y in (2, 13):
                t.put(x, y, BRZR[0] if (x == 2 or y == 2) and not (x == 13 or y == 13) else BRZR[3])


def white_bone_hell():
    """Milky white steaming water (#F2EEE4) in a round pool with a dark stone lip, a pale rib bone arching up
    out of it, and two faint wisps of steam rising (opaque, two tones)."""
    s = Sprite(18)
    milk = R.soft_ramp("f2eee4", 5, spread=0.18, at=3)
    stone = R.soft_ramp("6a6670", 4, spread=0.35)
    bone = R.soft_ramp("d4c49c", 5, spread=0.35)
    lip = ellipse_set(8.5, 12.5, 8.4, 4.6)
    water = ellipse_set(8.5, 12.2, 6.6, 3.2)
    for (x, y) in lip - water:
        s.put(x, y, stone[3] if y < 12 else stone[1] if y > 13 else stone[2])
    for (x, y) in water:
        k = 4 if y <= 10 else 3
        if abs(math.hypot((x - 8.5) / 1.8, y - 12.2) - 2.2) < 0.5 and y >= 12:
            k = 2                                                  # ripple ring round the bone
        s.put(x, y, milk[k])
    rib = []
    for k in range(13):
        a = math.radians(195 + k * 12.5)
        rib.append((int(round(8.5 + 4.2 * math.cos(a))), int(round(12.0 + 7.0 * math.sin(a)))))
    for (x, y) in rib:
        if y <= 11:
            s.put(x + 1, y + 1, bone[0])                           # its shaded underside
    for (x, y) in rib:
        if y <= 11:
            s.put(x, y, bone[4] if x < 9 else bone[3])
    R.finish_item(s, stone, milk, bone)
    for pts, c in (([(4, 6), (3, 4), (4, 2), (3, 0)], C("f8f6f0")), ([(13, 5), (14, 3), (13, 1)], C("cfcac0"))):
        for i in range(len(pts) - 1):
            for (x, y) in line_pts(*pts[i], *pts[i + 1]):
                if not s.has(x, y):
                    s.put(x, y, c)
    return s


def reishi_infusion():
    """A pale blue (#A8E4FF) droplet of Reishi, lit at its upper left, with three small sparkles round it."""
    s = Sprite(18)
    drop = R.soft_ramp("a8e4ff", 6, spread=0.45, at=3)
    pts = set()
    for y in range(2, 17):
        for x in range(18):
            if y >= 10:
                if math.hypot(x - 8.5, y - 11.0) <= 5.0:
                    pts.add((x, y))
            else:
                if abs(x - 8.5) <= (y - 2) * 0.62:
                    pts.add((x, y))
    for (x, y) in pts:
        l = lit(x, y, 8.5, 11, 5)
        s.put(x, y, drop[4 if l > 0.45 else 3 if l > -0.15 else 2 if l > -0.6 else 1])
    for (x, y) in ((6, 9), (6, 10), (7, 8), (5, 11)):
        if (x, y) in pts:
            s.put(x, y, drop[5])
    R.finish_item(s, drop)
    FI.sparkle(s, 2, 4, drop)
    FI.sparkle(s, 15, 3, drop)
    s.put(15, 13, drop[5])
    return s


def hollow_ward():
    """A bone-white (#D9D6CC) ward shield with a dark rim and a raised ridge, crossed over a small cracked
    Hollow-mask fragment (a broken dome of whiter bone with a black eye hole) that shows behind its top-right."""
    s = Sprite(18)
    mask = R.soft_ramp("f4f2ec", 4, spread=0.2)
    frag = {(x, y) for (x, y) in ellipse_set(12.5, 6.5, 5.0, 5.6) if y <= 8 + (x % 3 == 0) - (x % 4 == 1)}
    R.soft_shade(s, frag, mask, 1, 3)
    for (x, y) in ((13, 5), (14, 5), (13, 6), (14, 6)):
        s.put(x, y, C("0c0a10"))                                   # eye hole
    for (x, y) in ((11, 2), (12, 3), (12, 4), (16, 7)):
        if (x, y) in frag:
            s.put(x, y, mask[0])                                   # crack
    ward = R.soft_ramp("d9d6cc", 6, spread=0.32, at=3)
    shield = set()
    for y in range(4, 18):
        for x in range(1, 13):
            if y <= 11:
                if not (y == 4 and x in (1, 12)):
                    shield.add((x, y))
            elif abs(x - 6.5) <= 5.5 - (y - 11) * 0.95:
                shield.add((x, y))
    for (x, y) in shield:
        edge = any((x + dx, y + dy) not in shield for dx, dy in N4)
        if edge:
            k = 3 if (x <= 1 or y <= 4) else 1
        else:
            k = 4 if x < 6 else 2
        s.put(x, y, ward[k])
    for y in range(6, 16):
        s.put(6, y, ward[5])
        s.put(7, y, ward[1] if y < 15 else ward[0])
    for x in range(3, 11):
        if (x, 9) in shield and x not in (6, 7):
            s.put(x, 9, ward[5] if x < 6 else ward[3])             # the ward's cross bar
    R.finish_item(s, ward, mask)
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
    "mob_effect/white_bone_hell.png": white_bone_hell, "mob_effect/reishi_infusion.png": reishi_infusion,
    "mob_effect/hollow_ward.png": hollow_ward,
    "entity/equipment/humanoid/tentoken.png": tentoken_layer,
    "entity/training_dummy.png": training_dummy_skin,
}


def main():
    save_module(sys.modules[__name__])


if __name__ == "__main__":
    main()
