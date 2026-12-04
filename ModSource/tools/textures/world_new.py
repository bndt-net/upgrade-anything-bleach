"""World lane batch 4: the black pine wood set, Soul Society building pieces (fusuma door, shoji screen,
kawara tiles, engawa boards, stone lantern, bonsai, koi pond, tea table, zabuton), the Hueco Mundo
resource set (menos ember, hierro, reishi geode, moon lily and their items) and the Structure lane's
pit gong and Las Noches vault blocks.

    python ModSource/tools/textures/world_new.py            textures + tools/preview/world_batch4.png

Blocks are 16x16. Leaves, sapling and moon lily stages have transparent gaps (cutout); every other block
tile is fully opaque. Doors are drawn whole (16x32) and cut into top/bottom halves; the vanilla door
model shows columns 0-2 of each half on the door's thin edge. The shoji pane follows the vanilla glass
pane templates: the pane face is the whole tile, the edge strip is columns 7-8 of shoji_screen_top.
Multi-part models (bonsai, koi pond, stone lantern, tea table, zabuton) sample sub-rectangles; each
texture is painted so the rows those models use read correctly (see the comments per function).
Items are 32x32 with a dark 1px outline, light from the top-left.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from art3 import *  # noqa: E402,F401,F403
from art3 import T, lit, hval, shade_set, save_module, N  # noqa: E402
from forge_items import iso_box  # noqa: E402
import blocks as _blocks  # noqa: E402

OUT = C("0e1220")

# ============================================================================ palettes (0 light .. n deep)
BARK = ramp("7a6c5e", "5e5246", "483e35", "362e28", "26201c", "171312")       # black pine bark
WOODR = ramp("ecb888", "d89c68", "c0804e", "a0653a", "7c4a2a", "583220")      # reddish-tan pine wood
PLANK = ramp("cf9a62", "b8834e", "9e6c3e", "825630", "664224", "4a2e18")      # warm brown planks
NEEDLE = ramp("7aa060", "558048", "3a6438", "2a4c2e", "1c3622", "122418")    # dark pine green
LAC = ramp("4a4448", "343036", "242128", "18161c", "0f0e12")                  # black lacquer frame
PAPER = ramp("fbf7ec", "f0e9d8", "e2d8c2", "cec2a8")
INK = ramp("b4b4ae", "989a96", "7c7f80", "60646a", "464a54")                  # sumi wash
GILT = ramp("f6e2a0", "e4c472", "c8a250")
SHOJI = ramp("ecd6a8", "d6b682", "b8925e", "927044", "6c5030")                # pale hinoki
KAWB = ramp("a2b2c2", "8494a8", "66788e", "4e5e74", "38465a", "242e3e")       # blue-grey roof tile
KAWO = ramp("f8b464", "e88c3a", "cc6a24", "a84e1a", "7c3614", "50220e")       # Seireitei orange
ENGA = ramp("e8bc84", "cc9c64", "b0804c", "92663a", "744e2c", "54361e")       # polished veranda boards
GRAN = ramp("d4d3cc", "b8b7b0", "9e9d96", "85847d", "6c6b65", "54534e")       # granite
GLAZE = ramp("c48c5c", "a06a40", "7e4e2c", "60381e", "442614", "2c180c")      # brown glazed pot
SOIL = ramp("6a5038", "523c28", "3c2c1e", "2a1e14")
TRUNK = ramp("a28c74", "826e58", "655442", "4c3e30", "342a20", "221a14")
FOL = ramp("9cbc64", "74a044", "52823a", "3a642e", "284a24", "1a321a")
STONE = ramp("c6c2b6", "aca89c", "939084", "7a776c", "625f56", "4a4842")      # weathered basin stone
WATER = ramp("5aaaa6", "3e8c8a", "2c7270", "1f5a5a", "164646", "0e3234")
KOI_O, KOI_W, KOI_F = C("ec6424"), C("fbf8f0"), C("f2b088")
LAQ = ramp("9a4a2c", "7a341e", "5e2616", "461a10", "30100a", "1e0a06")        # red-brown urushi
PUR = ramp("c098dc", "9c74c0", "7e56a4", "643e88", "4a2c68", "32204a")        # zabuton purple
BONE = ramp("ffffff", "f4f0e6", "e0dace", "c4bca8", "9c9480", "6e6654")       # hierro bone white
QTZ = ramp("ffffff", "f7f5f0", "ebe7df", "ddd8ce", "cac4b7", "a8a194", "878072")
HOT = ramp("ffffff", "fffcee", "fff2c4", "f8dc8a", "e8b860")                   # white-hot glow
SHELL = ramp("eef6fc", "cfe2f0", "aecade", "8eaecc", "7090b2", "547496")
CRY = ramp("ffffff", "c4f2ff", "86dcff", "48b8f4", "2a88d8", "1a5aa8", "123c78")
STEM = ramp("d4e2d0", "aec4b4", "88a294", "647c72", "48584f")
BULB = ramp("fffdf6", "f0eadc", "d8ccb8", "b4a690", "8a7c68")
GLOW = ramp("ffffff", "eefaff", "cdeeff", "a6dcf4")
DBONE = ramp("948a78", "766e5e", "5a5448", "423e34", "2c2a24", "1a1916")      # dark bone gong frame
BRZ = ramp("fde6a0", "e8b860", "c48e3c", "9a6a2a", "6e481a", "44290e")
LNS = ramp("fafbfc", "eef0f2", "e2e5e9", "d4d8de", "c2c6ce", "a8aeb8")        # Las Noches white
VIO = ramp("e6d8ff", "c2a6f4", "9a78d8", "6e52a8")                             # faint purple glow
IRONB = ramp("8c909c", "6a6e7a", "4e525e", "383b45", "24262e", "15161c")


# ============================================================================ helpers
def vnoise(x, y, seed, cx=4, cy=4, period=16):
    """Tileable value noise (0..1), lattice cells cx by cy pixels; period must be a multiple of both."""
    nx, ny = period // cx, period // cy
    gx, gy = x / cx, y / cy
    i0, j0 = int(math.floor(gx)), int(math.floor(gy))
    fx, fy = gx - i0, gy - j0
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)

    def h(i, j):
        return hval(i % nx, j % ny, seed)
    a = h(i0, j0) + (h(i0 + 1, j0) - h(i0, j0)) * fx
    b = h(i0, j0 + 1) + (h(i0 + 1, j0 + 1) - h(i0, j0 + 1)) * fx
    return a + (b - a) * fy


def fbm(x, y, seed):
    return 0.55 * vnoise(x, y, seed, 8, 8) + 0.3 * vnoise(x, y, seed + 7, 4, 4) + 0.15 * hval(x, y, seed + 13)


def tile(fn, n=N):
    s = Sprite(n)
    for y in range(n):
        for x in range(n):
            c = fn(x, y)
            if c is not None:
                s.put(x, y, c)
    return s


def wd(a, b, n=N):
    """Signed wrapped difference a-b in -n/2..n/2."""
    return ((a - b + n / 2) % n) - n / 2


def wrap_pts(s, pts, c):
    for i in range(len(pts) - 1):
        for (x, y) in line_pts(*pts[i], *pts[i + 1]):
            s.put(x % N, y % N, c)


def pane(s, x0, y0, x1, y1, fn):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            c = fn(x, y)
            if c is not None:
                s.put(x, y, c)


# ============================================================================ black pine
def pine_log():
    """Dark furrowed plate bark: three wavy vertical furrows, plates broken by short horizontal cracks."""
    furrows = (1.0, 6.5, 11.5)

    def f(x, y):
        u = x + 1.1 * math.sin(2 * math.pi * y / 16) + 0.6 * math.sin(2 * math.pi * (2 * y / 16 + 0.3))
        best, k = 99, 0
        for i, c in enumerate(furrows):
            d = wd(u, c)
            if 0 <= d < best:
                best, k = d, i
        nxt = furrows[(k + 1) % 3]
        width = (nxt - furrows[k]) % 16
        lvl = 1.9 + 1.4 * (fbm(x, y, 11) - 0.5)
        if best < 0.75:
            return T(BARK, 5)
        if best < 1.7:
            lvl -= 1.0                                       # lit left lip of the plate
        elif width - best < 1.4:
            lvl += 1.2                                       # shadowed side against the next furrow
        r = (y + k * 5) % 8
        if r == 0 and (k != 1 or y < 8):
            lvl = 4.2                                        # plate crack
        elif r == 1:
            lvl -= 0.7                                       # lit top of the plate below
        return T(BARK, lvl)
    s = tile(f)
    for (x, y) in [(4, 5), (9, 12), (14, 2)]:                # flecks of rusty inner bark in the furrows
        s.put(x, y, C("6e3a22"))
    return s


def _rings(rim_fn, seed):
    def f(x, y):
        dx, dy = x - 7.5, y - 7.5
        sq = max(abs(dx), abs(dy))
        if sq >= 6.6:
            return rim_fn(x, y, sq)
        d = math.hypot(dx, dy) * 0.6 + sq * 0.4 + 0.5 * (vnoise(x, y, seed, 4, 4) - 0.5)
        if d < 0.9:
            return WOODR[4]                                  # pith
        lvl = 1.4 if int(d * 0.9) % 2 else 2.2
        if int(d * 0.9) % 4 == 3:
            lvl = 3.0
        if sq >= 6.0:
            lvl = 3.6                                        # cambium line under the bark
        return T(WOODR, lvl - 0.4 * lit(x, y, 7.5, 7.5, 8))
    return tile(f)


def pine_log_top():
    def rim(x, y, sq):
        lvl = 2.6 + 1.6 * (hval(x, y, 21) - 0.5)
        if sq >= 7.4:
            lvl += 1.0
        return T(BARK, lvl)
    return _rings(rim, 23)


def stripped_pine_log():
    def f(x, y):
        g = (hval(x, 0, 31) * 2 + hval((x - 1) % N, 0, 31) + hval((x + 1) % N, 0, 31)) / 4 * 0.75 + vnoise(x, y, 33, 4, 16) * 0.25
        lvl = 1.0 + 2.4 * g
        if x in (3, 9, 13):
            lvl += 0.9                                       # latewood grain lines
        elif x in (4, 10):
            lvl -= 0.4
        return T(WOODR, lvl)
    s = tile(f)
    for (x, y, c) in [(7, 8, WOODR[3]), (7, 9, WOODR[4]), (8, 9, WOODR[3]), (6, 9, WOODR[2]), (7, 10, WOODR[3])]:
        s.put(x, y, c)                                       # small tight knot
    return s


def stripped_pine_log_top():
    def rim(x, y, sq):
        return T(WOODR, 2.6 if sq < 7.4 else 3.4)
    return _rings(rim, 37)


def pine_planks():
    """Four 4px boards, dark seam under each, staggered butt joints, horizontal grain."""
    joints = [3, 11, 7, 14]

    def f(x, y):
        b, r = y // 4, y % 4
        g = vnoise(x + b * 5, y, 41, 8, 1)
        lvl = 1.7 + 1.5 * (g - 0.5) + 0.25 * b % 2
        if r == 0:
            lvl -= 0.7
        if r == 3:
            return T(PLANK, 4.6)
        if x == joints[b]:
            return T(PLANK, 4.2)
        if x == (joints[b] + 1) % 16:
            lvl -= 0.6
        if hval(x, y, 43) > 0.93:
            lvl += 1.0
        return T(PLANK, lvl)
    return tile(f)


def pine_leaves():
    """Needle clumps (spiky rosettes) over transparent gaps; drawn already coloured, no tint."""
    clumps = [(3, 3, 0.2), (11, 2, 1.1), (7, 8, 2.0), (14, 9, 0.7), (2, 11, 1.6), (10, 14, 2.6), (6, 15, 0.4)]
    s = Sprite(N)
    for (cx, cy, ph) in clumps:
        for y in range(-5, 6):
            for x in range(-5, 6):
                d = math.hypot(x, y)
                if d < 0.01:
                    s.put((cx + x) % N, (cy + y) % N, NEEDLE[3])
                    continue
                a = math.atan2(y, x)
                spike = math.cos(6 * a + ph)
                rr = 3.0 + 1.3 * spike
                if d > rr:
                    continue
                lvl = 2.2 - 1.2 * ((-x - y) / 4.2) + 0.5 * d / rr
                if spike > 0.6 and d > 1.2:
                    lvl -= 0.9                                # bright needle tips along the spikes
                if d > rr - 0.8:
                    lvl += 0.6
                s.put((cx + x) % N, (cy + y) % N, T(NEEDLE, lvl))
    for (x, y) in [(5, 5), (13, 6), (8, 11), (1, 14)]:        # deep shadow knots inside clumps
        if s.has(x, y):
            s.put(x, y, NEEDLE[5])
    return s


def pine_sapling():
    s = Sprite(N)
    for y in range(6, 16):
        s.put(7, y, BARK[1] if y % 3 else BARK[0])
        s.put(8, y, BARK[3])
    tiers = [(12, 5), (9, 4), (6, 3), (3, 2)]
    for (ty, w) in tiers:
        for i in range(1, w + 1):
            lv = 1.2 + i * 0.35
            s.put(7 - i, ty - (i + 1) // 2, T(NEEDLE, lv))
            s.put(8 + i, ty - (i + 1) // 2, T(NEEDLE, lv + 0.8))
            s.put(7 - i, ty - (i + 1) // 2 + 1, T(NEEDLE, lv + 1.2))
            s.put(8 + i, ty - (i + 1) // 2 + 1, T(NEEDLE, lv + 1.8))
        s.put(7, ty, NEEDLE[1])
        s.put(8, ty, NEEDLE[2])
    for (x, y, c) in [(7, 0, NEEDLE[0]), (7, 1, NEEDLE[1]), (8, 1, NEEDLE[2]), (7, 2, NEEDLE[1]), (8, 2, NEEDLE[3])]:
        s.put(x, y, c)
    return s


# ============================================================================ doors (whole leaf, then halves)
def door_pine(w=16, h=32):
    """Black pine door: dark stiles and rails, a paper-backed lattice window up top, vertical boards below."""
    s = Sprite(w, h)
    rail = lambda f: int(round(f * (h - 1)))  # noqa: E731
    top1, win1, mid0, mid1, bot0 = rail(0.06), rail(0.40), rail(0.42), rail(0.47), rail(0.93)
    for y in range(h):
        for x in range(w):
            stile = x < 2 or x >= w - 2
            if stile or y <= top1 or mid0 <= y <= mid1 or y >= bot0:
                lvl = 2.6 + 1.2 * (vnoise(x, y, 51, 2, 8, 16 if h == 32 else 16) - 0.5)
                if x == 0 or y == 0:
                    lvl -= 0.8
                if x == w - 1 or y == h - 1:
                    lvl += 1.0
                if (y == top1 or y == mid1) and not stile:
                    lvl += 1.0
                if (y == mid0 or y == bot0) and not stile:
                    lvl -= 0.6
                s.put(x, y, T(PLANK, lvl + 0.8))
            elif y < mid0:
                cx = (x - 2) % 4
                cy = (y - top1 - 1) % 4
                if cx == 3 or cy == 3:
                    s.put(x, y, T(PLANK, 2.4 if cx == 3 else 1.8))    # kumiko lattice
                else:
                    s.put(x, y, PAPER[1] if (cx + cy) else PAPER[0])
                    if cx == 2 or cy == 2:
                        s.put(x, y, PAPER[2])
            else:
                bw = (x - 2) % 4
                lvl = 1.6 + 1.4 * (vnoise(x, y, 53, 1, 8) - 0.5)
                if bw == 3:
                    lvl = 4.2
                elif bw == 0:
                    lvl -= 0.7
                if y == mid1 + 1:
                    lvl += 1.0
                s.put(x, y, T(PLANK, lvl))
    hy = rail(0.53)
    for (dx, dy, c) in [(0, 0, IRONB[1]), (1, 0, IRONB[3]), (0, 1, IRONB[2]), (1, 1, IRONB[4]), (0, 2, IRONB[3]), (1, 2, IRONB[5])]:
        s.put(w - 5 + dx, hy + dy, c)
    return s


def door_fusuma(w=16, h=32):
    """Fusuma: black lacquer frame, painted paper (gilt cloud band, ink mountains, mist), round recessed pull."""
    s = Sprite(w, h)
    fy = lambda f: f * (h - 1)  # noqa: E731
    for y in range(h):
        for x in range(w):
            if x < 2 or x >= w - 2 or y < 2 or y >= h - 2:
                lvl = 2.0
                if x == 0 or y == 0:
                    lvl = 1.0
                if x == w - 1 or y == h - 1:
                    lvl = 4.0
                if (x == 1 and 1 <= y < h - 1) or (y == 1 and 1 <= x < w - 1):
                    lvl = 1.4
                if (x == w - 2 and 1 < y < h - 1) or (y == h - 2 and 1 < x < w - 1):
                    lvl = 3.0
                s.put(x, y, T(LAC, lvl))
                continue
            u = (x - 2) / max(1, w - 5)
            c = PAPER[0] if hval(x, y, 61) > 0.25 else PAPER[1]
            # gilt cloud bands (suyari-gasumi): long rounded bars
            for (cy, x0, x1) in [(0.15, -0.1, 0.62), (0.22, 0.38, 1.1), (0.58, -0.1, 0.45)]:
                if abs(y - fy(cy)) < 1.0 and x0 <= u <= x1:
                    c = GILT[1] if abs(y - fy(cy)) < 0.5 else GILT[0]
                    if u < x0 + 0.08 or u > x1 - 0.08:
                        c = GILT[0]
            # far range (pale) then near range (darker), ridges from sines
            far = fy(0.36) - 3.0 * math.sin(u * 3.1 + 0.4) - 1.5 * math.sin(u * 7.0)
            near = fy(0.50) - 3.5 * max(0.0, math.sin(u * 2.4 - 0.5)) - 1.2 * math.sin(u * 9.0 + 1.0)
            if y >= near and y < fy(0.80):
                depth = (y - near) / max(1.0, fy(0.80) - near)
                c = T(INK, 2.2 - 2.4 * depth - (0.6 if u > 0.7 else 0))
                if y - near < 1.0:
                    c = INK[3]
                if depth > 0.75 and hval(x, y, 63) > 0.5:
                    c = PAPER[1]                              # mist eating the base
            elif y >= far and y < fy(0.56):
                depth = (y - far) / max(1.0, fy(0.56) - far)
                c = T(INK, 0.9 - 1.4 * depth) if depth < 0.6 else PAPER[1]
                if y - far < 1.0:
                    c = INK[2]
            if fy(0.86) <= y <= fy(0.88) and 0.15 < u < 0.7:
                c = INK[1]                                    # a single brushed water line
            s.put(x, y, c)
    py = int(round(fy(0.5))) - 1
    px = w - 6
    pull = ["oaao", "abba", "abbx", "oxxo"]
    pal = {"o": BRZ[4], "a": BRZ[2], "b": C("120e0c"), "x": BRZ[5]}
    for j, row in enumerate(pull):
        for i, ch in enumerate(row):
            s.put(px + i, py + j, pal[ch])
    return s


def half(spr, top):
    s = Sprite(N)
    oy = 0 if top else 16
    for y in range(16):
        for x in range(16):
            c = spr.get(x, y + oy)
            if c is not None:
                s.put(x, y, c)
    return s


def door_icon(fn):
    s = Sprite(32)
    d = fn(14, 30)
    for (x, y), c in d.px.items():
        s.put(x + 9, y + 1, c)
    s.outline(OUT)
    return s


def pine_trapdoor():
    """Frame of dark stiles round four boards, two battens; fully opaque."""
    def f(x, y):
        if x < 2 or x > 13 or y < 2 or y > 13:
            lvl = 3.0 + 1.0 * (vnoise(x, y, 71, 8, 2) - 0.5)
            if x == 0 or y == 0:
                lvl -= 0.8
            if x == 15 or y == 15:
                lvl += 1.0
            return T(PLANK, lvl)
        if y in (5, 10):
            return T(PLANK, 2.6 if y == 5 else 2.2)            # battens
        if y in (6, 11):
            return T(PLANK, 4.0)
        b = (x - 2) % 3
        lvl = 1.5 + 1.4 * (vnoise(x, y, 73, 1, 8) - 0.5)
        if b == 2:
            lvl = 3.8
        elif b == 0:
            lvl -= 0.6
        return T(PLANK, lvl)
    s = tile(f)
    for (x, y) in [(3, 5), (12, 5), (3, 10), (12, 10)]:
        s.put(x, y, IRONB[1])
    return s


# ============================================================================ shoji, tiles, boards
def shoji_screen():
    """Paper on a hinoki lattice: frame round the edge, lattice at x 5/10 and y 5/10."""
    def f(x, y):
        if x in (0, 15) or y in (0, 15):
            lvl = 1.4 if (x == 0 or y == 0) else 3.2
            return T(SHOJI, lvl + 0.6 * (hval(x, y, 81) - 0.5))
        if x in (5, 10) or y in (5, 10):
            return T(SHOJI, 1.6 if (x in (5, 10) and y in (5, 10)) else 2.2)
        cx, cy = x % 5, y % 5
        c = PAPER[0]
        if cx == 4 or cy == 4:
            c = PAPER[1]
        if hval(x, y, 83) > 0.9:
            c = PAPER[2]                                     # paper fibre flecks
        return c
    return tile(f)


def shoji_screen_top():
    """Pane edge strip (columns 7-8 used): the lattice frame seen end-on."""
    def f(x, y):
        lvl = 1.8 + 1.0 * (vnoise(x, y, 85, 2, 8) - 0.5)
        if x % 2 == 0:
            lvl -= 0.5
        else:
            lvl += 0.6
        return T(SHOJI, lvl)
    return tile(f)


def kawara(m, seed):
    """Round-tile roof: 4px wide tile columns (lit crown, dark channel), rows 8px long, each row's lip
    throwing a shadow on the row below. Columns line up from row to row, as on a real roof."""
    prof = [1.0, 1.7, 2.5, 4.2]

    def f(x, y):
        cx, ry = x % 4, y % 8
        jitter = 0.5 * (hval(x // 4, y // 8, seed) - 0.5)
        if ry == 0:
            return T(m, 4.6 if cx == 3 else 3.8)               # shadow under the lip above
        if ry == 6:
            return T(m, max(0.0, prof[cx] - 1.0) + jitter)   # bright rounded tile end
        if ry == 7:
            return T(m, 3.0 if cx != 3 else 4.6)             # end face
        lvl = prof[cx] + jitter + 0.15 * (ry - 3)
        if hval(x, y, seed + 1) > 0.94:
            lvl += 0.8
        return T(m, lvl)
    return tile(f)


def blue_kawara_tiles():
    return kawara(KAWB, 91)


def orange_kawara_tiles():
    return kawara(KAWO, 93)


def engawa_planks():
    """Long polished veranda boards: tight seams, rare butt joints, a soft waxed sheen."""
    joints = [None, 9, None, 3]

    def f(x, y):
        b, r = y // 4, y % 4
        g = vnoise(x + b * 3, y, 101, 16, 1) * 0.6 + vnoise(x, y + b, 103, 4, 1) * 0.4
        lvl = 1.8 + 1.6 * (g - 0.5) + (0.3 if b % 2 else 0)
        if r == 3:
            return T(ENGA, 4.4)
        if r == 0:
            lvl -= 0.5
        if joints[b] is not None and x == joints[b]:
            return T(ENGA, 4.2)
        sheen = wd(x - 2 * y, 4)
        if abs(sheen) < 1.0 and r in (0, 1):
            lvl -= 1.0
        return T(ENGA, lvl)
    return tile(f)


# ============================================================================ stone lantern
def stone_lantern():
    """Granite. Model rows: 0 finial, 1 cap, 2-3 roof edge, 8 fire-box shelf, 9-13 post, 14-15 base;
    top faces use the centre. Roof row 3 is shaded (underside), base row 15 darkened."""
    def f(x, y):
        lvl = 2.2 + 1.1 * (vnoise(x, y, 111, 4, 4) - 0.5)
        h = hval(x, y, 113)
        if h > 0.965:
            lvl = 0.4
        elif h < 0.03:
            lvl = 4.6
        if y == 2:
            lvl -= 0.6
        if y == 3:
            lvl += 1.2
        if y == 8:
            lvl -= 0.4
        if y == 15:
            lvl += 1.0
        if 9 <= y <= 13 and x in (6, 9):
            lvl += -0.6 if x == 6 else 0.8
        return T(GRAN, lvl)
    s = tile(f)
    for (x, y) in [(2, 12), (3, 13), (12, 6), (5, 4)]:       # lichen
        s.put(x, y, C("8e9670"))
    return s


def stone_lantern_light():
    """The fire box (model uses x 4-11, rows 4-7): granite posts at x 4 and 11, warm paper window."""
    warm = ramp("fffbe0", "ffe9a8", "f8c870", "e09a48", "b06c2c")

    def f(x, y):
        if 5 <= x <= 10 and 4 <= y <= 7:
            d = math.hypot((x - 7.5) / 3.0, (y - 5.5) / 2.0)
            return T(warm, 0.2 + 2.2 * d)
        if 3 <= y <= 8 and x in (4, 11):
            return T(GRAN, 1.8 if x == 4 else 3.2)
        return T(GRAN, 2.6 + 1.2 * (fbm(x, y, 115) - 0.5))
    s = tile(f)
    for y in (4, 7):
        s.put(7, y, warm[2])
        s.put(8, y, warm[2])
    return s


# ============================================================================ bonsai
def bonsai_pot():
    """Top view in x/y 2-13 (rim and soil), side view in rows 13-15 (glaze, lit lip, dark foot)."""
    def f(x, y):
        if 13 <= y <= 15:
            lvl = {13: 0.8, 14: 2.0, 15: 3.6}[y]
            if y == 14 and x in (4, 5):
                lvl = 0.5                                     # glaze highlight
            if y == 15 and x in (3, 12):
                lvl = 4.8                                     # little feet
            return T(GLAZE, lvl + 0.3 * (hval(x, y, 121) - 0.5))
        if 2 <= x <= 13 and 2 <= y <= 12:
            if x in (2, 13) or y == 2 or y == 12:
                return T(GLAZE, 0.8 if (x == 2 or y == 2) else 2.6)
            lvl = 1.4 + 1.6 * (fbm(x, y, 123) - 0.5)
            if y == 3 or x == 3:
                lvl += 1.0                                    # rim shadow on the soil
            c = T(SOIL, lvl)
            hv = hval(x, y, 125)
            if hv > 0.9:
                c = C("aaa294")                               # pebbles
            elif hv < 0.12:
                c = C("6e8040")                               # moss
            return c
        return T(GLAZE, 2.0 + 0.6 * (fbm(x, y, 127) - 0.5))
    return tile(f)


def bonsai_trunk():
    """Gnarled bark: twisting diagonal ridges and two knots."""
    def f(x, y):
        v = math.sin(2 * math.pi * (2 * x + y) / 16 + 2.4 * vnoise(x, y, 131, 4, 4))
        lvl = 2.2 - 1.4 * v + 0.8 * (hval(x, y, 133) - 0.5)
        return T(TRUNK, lvl)
    s = tile(f)
    for (cx, cy) in [(8, 5), (8, 11)]:
        for (x, y) in ellipse_set(cx, cy, 1.4, 1.1):
            s.put(x, y, TRUNK[4])
        s.put(cx, cy, TRUNK[5])
        s.put(cx - 1, cy - 1, TRUNK[0])
    return s


def bonsai_foliage():
    """Dense opaque pads of foliage: lit top-left lobes with darker hollows between."""
    pads = [(3, 3), (10, 2), (7, 7), (14, 8), (2, 11), (10, 13), (5, 15)]

    def f(x, y):
        best, lvl = 99, 4.4
        for (cx, cy) in pads:
            dx, dy = wd(x, cx), wd(y, cy)
            d = math.hypot(dx, dy)
            if d < 3.4 and d < best:
                best = d
                lvl = 2.0 - 1.4 * ((-dx - dy) / 3.4) + 0.4 * d / 3.4
                if d > 2.7:
                    lvl += 0.9
        if hval(x, y, 141) > 0.88:
            lvl -= 0.9
        return T(FOL, lvl)
    return tile(f)


# ============================================================================ koi pond
def koi_pond_basin():
    """Weathered stone; the model uses the whole tile on the floor, rows 8-13 for the walls and the
    1-2px border rows/columns for the wall tops."""
    def f(x, y):
        lvl = 2.0 + 2.0 * (fbm(x, y, 151) - 0.5)
        if hval(x, y, 153) > 0.92:
            lvl -= 1.0
        return T(STONE, lvl)
    s = tile(f)
    for pts in ([(0, 6), (4, 7), (7, 5), (11, 8), (16, 6)], [(9, 11), (10, 14), (13, 16)], [(3, 0), (2, 3)]):
        wrap_pts(s, pts, STONE[5])
        for i in range(len(pts) - 1):
            for (x, y) in line_pts(*pts[i], *pts[i + 1]):
                p = (x % N, (y + 1) % N)
                if s.get(*p) != STONE[5]:
                    s.put(*p, C("6e7a50") if (x + y) % 3 else STONE[1])     # moss in the crack, lit lip
    return s


KOI_A = ["f...oo..",
         ".ffwwoow",
         "f...ww.."]
KOI_B = ["....ff",
         "...wf.",
         "..ow..",
         ".oo...",
         "ow....",
         "w....."]


def koi_pond_water():
    """Still dark-teal water (model shows x/y 2-13) with a kohaku and a mostly-orange koi."""
    def f(x, y):
        e = min(x - 2, 13 - x, y - 2, 13 - y)
        lvl = 2.6 + 1.0 * (fbm(x, y, 161) - 0.5) + (0.8 if e <= 0 else 0.4 if e == 1 else 0)
        return T(WATER, lvl)
    s = tile(f)
    for (x, y) in [(4, 10), (5, 10), (10, 4), (11, 4), (12, 5), (3, 3)]:
        s.put(x, y, WATER[0])                                 # ripple glints
    pal = {"o": KOI_O, "w": KOI_W, "f": KOI_F}
    for rows, ox, oy in [(KOI_A, 3, 4), (KOI_B, 6, 7)]:
        body = []
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch != ".":
                    body.append((ox + i, oy + j))
                    s.put(ox + i, oy + j, pal[ch])
        for (x, y) in body:                                   # soft shadow on the water below-right
            p = (x + 1, y + 1)
            if p not in body and 2 <= p[0] <= 13 and 2 <= p[1] <= 13:
                s.put(*p, WATER[5])
    return s


# ============================================================================ tea table, zabuton
def tea_table_top():
    """Red-brown urushi lacquer: faint grain, a long gloss streak, lit rim on the top face (1-14)."""
    def f(x, y):
        lvl = 2.2 + 0.5 * (vnoise(x, y, 171, 8, 1) - 0.5)
        g = abs(wd(x + y, 9))
        if g < 2.0:
            lvl -= 0.9 if g < 1.0 else 0.4                    # soft gloss reflection
        if x == 1 or y == 1:
            lvl -= 0.8
        if x == 14 or y == 14:
            lvl += 1.0
        return T(LAQ, lvl)
    return tile(f)


def tea_table_leg():
    """Legs use x 2-3 and 12-13, rows 10-15: lit left column, shaded right, darker foot."""
    def f(x, y):
        lvl = 2.8 + 0.8 * (vnoise(x, y, 173, 1, 8) - 0.5)
        if x in (2, 12):
            lvl -= 0.9
        if x in (3, 13):
            lvl += 0.6
        if y == 15:
            lvl += 1.0
        if y == 10:
            lvl += 0.8                                        # shadow under the top
        return T(LAQ, lvl)
    return tile(f)


def zabuton_top():
    """Purple cushion seen from above (model uses 1-14): puffed centre, sunken edge, central tie knot."""
    def f(x, y):
        dx, dy = x - 7.5, y - 7.5
        e = min(x - 1, 14 - x, y - 1, 14 - y)
        lvl = 2.0 - 0.9 * lit(x, y, 7.5, 7.5, 7)
        if e <= 0:
            lvl += 1.4
        elif e == 1:
            lvl += 0.5
        if max(abs(dx), abs(dy)) < 1.6:
            lvl += 1.2                                        # dimple under the knot
        if (x + y) % 2 == 0 and e > 1:
            lvl += 0.25
        return T(PUR, lvl)
    s = tile(f)
    gold = ramp("fff0b0", "e8c060", "b48a34")
    for (x, y, c) in [(7, 7, gold[0]), (8, 7, gold[1]), (7, 8, gold[1]), (8, 8, gold[2]),
                      (6, 6, gold[1]), (9, 6, gold[1]), (6, 9, gold[2]), (9, 9, gold[2])]:
        s.put(x, y, c)
    return s


def zabuton_side():
    """Side band rows 13-15 (puffed top, seam, tucked bottom); the rest (used for the underside) plain."""
    def f(x, y):
        lvl = 2.8 + 0.4 * ((x + y) % 2)
        if y == 13:
            lvl = 1.6
        elif y == 14:
            lvl = 2.4 if x % 4 else 3.0
        elif y == 15:
            lvl = 3.8
        return T(PUR, lvl)
    return tile(f)


# ============================================================================ Hueco Mundo
def menos_ember():
    """Quartz tree bark (the existing quartz_tree_log) with a white-hot knot and glowing grain cracks."""
    s = _blocks.quartz_tree_log()
    cx, cy = 7.5, 8.0
    for y in range(N):
        for x in range(N):
            d = math.hypot((x - cx) / 3.6, (y - cy) / 4.6)
            if d < 1.0:
                s.put(x, y, T(HOT, d * 3.4 - 0.3))
            elif d < 1.3:
                s.put(x, y, QTZ[6] if lit(x, y, cx, cy, 4) < 0 else QTZ[5])   # charred lip of the knot
            elif d < 1.6 and lit(x, y, cx, cy, 4) > 0.2:
                s.put(x, y, QTZ[1])
    for pts in ([(7, 3), (6, 0)], [(8, 13), (9, 16)], [(4, 9), (2, 12), (1, 16)], [(11, 6), (13, 2)]):
        for i in range(len(pts) - 1):
            for k, (x, y) in enumerate(line_pts(*pts[i], *pts[i + 1])):
                if not (abs(x - cx) < 3.5 and abs(y - cy) < 4.5):
                    s.put(x % N, y % N, HOT[2] if k < 2 else HOT[3])
    return s


def hierro_ore():
    """Bone-white Hierro veins and nodules in the existing hueco_rock."""
    s = _blocks.hueco_rock()
    frags = [((1, 1), [".bb..", "bbbb.", ".bbbb", "..bb."]),
             ((9, 2), ["...bb", ".bbbb", "bbbb.", ".b..."]),
             ((2, 9), ["bb...", "bbbb.", ".bbbb", "...bb"]),
             ((11, 11), [".bbb", "bbbb", ".bb."])]
    shape = set()
    for (ox, oy), rows in frags:
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch == "b":
                    shape.add((ox + i, oy + j))
    vein = set(line_pts(5, 4, 9, 5)) | set(line_pts(7, 11, 11, 12))
    for (x, y) in shape:                                      # dark seat on the rock below-right
        for p in ((x + 1, y + 1), (x, y + 1)):
            if p not in shape and p not in vein:
                s.put(p[0] % N, p[1] % N, C("1f242c"))
    for (x, y) in vein - shape:
        s.put(x, y, BONE[3])
    for (x, y) in shape:
        lvl = 1.8
        if (x - 1, y) not in shape or (x, y - 1) not in shape:
            lvl = 0.6
        if (x + 1, y) not in shape or (x, y + 1) not in shape:
            lvl = 3.4
        s.put(x, y, T(BONE, lvl))
    for (x, y) in [(2, 2), (11, 3), (3, 10), (12, 12)]:
        s.put(x, y, BONE[0])
    return s


def reishi_geode_shell():
    """Pale blue crust: lumpy noise, a few lit blisters, glints of crystal."""
    def f(x, y):
        return T(SHELL, 2.2 + 2.2 * (fbm(x, y, 181) - 0.5))
    s = tile(f)
    for (cx, cy) in [(3, 4), (11, 2), (8, 9), (14, 12), (3, 13)]:
        for y in range(-2, 3):
            for x in range(-2, 3):
                d = math.hypot(x, y)
                if d <= 2.1:
                    l = (-x - y) / 2.8
                    lvl = 2.0 - 1.6 * l if d > 1.0 else 1.6
                    s.put((cx + x) % N, (cy + y) % N, T(SHELL, lvl))
    for (x, y) in [(6, 3), (13, 7), (1, 9), (10, 14)]:
        s.put(x, y, CRY[2])
        s.put(x, (y + 1) % N, CRY[4])
    return s


def reishi_geode():
    """Bright blue crystal facets: a wrapped Voronoi of flat facets, lit on their top-left halves."""
    seeds = [(2, 2), (8, 1), (13, 4), (5, 7), (11, 9), (1, 12), (7, 13), (14, 14), (9, 5)]
    tone = [1.4, 2.4, 1.8, 2.8, 1.2, 2.2, 3.0, 1.6, 2.0]

    def f(x, y):
        ds = sorted((math.hypot(wd(x, sx), wd(y, sy)), i) for i, (sx, sy) in enumerate(seeds))
        (d0, i0), (d1, _) = ds[0], ds[1]
        sx, sy = seeds[i0]
        lvl = tone[i0] - 0.9 * ((-wd(x, sx) - wd(y, sy)) / 3.0)
        if d1 - d0 < 0.7:
            lvl = 4.4 if (wd(x, sx) + wd(y, sy)) > 0 else 0.4   # facet edges: dark below-right, lit up-left
        return T(CRY, lvl)
    s = tile(f)
    for (x, y) in [(2, 2), (9, 5), (11, 9), (7, 13)]:
        s.put(x, y, CRY[0])
    return s


# ---------------------------------------------------------------------------- moon lily (cross, cutout)
def _stem(s, x, y0, y1):
    for y in range(y0, y1 + 1):
        s.put(x, y, STEM[1] if y % 2 else STEM[2])


def _leaf(s, pts, m=STEM):
    for k, (x, y) in enumerate(pts):
        s.put(x, y, T(m, 1.2 + 0.5 * k))


def moon_lily_stage0():
    s = Sprite(N)
    for (x, y) in ellipse_set(7.5, 13.5, 2.6, 2.2):
        if y <= 15:
            l = lit(x, y, 7.5, 13.5, 2.5)
            s.put(x, y, T(BULB, 1.6 - 1.4 * l))
    s.put(7, 11, BULB[0])
    for (x, y) in [(7, 10), (8, 10), (7, 9), (8, 8), (8, 7)]:
        s.put(x, y, STEM[0] if y < 9 else STEM[1])
    s.put(6, 9, STEM[2])
    s.put(5, 8, STEM[1])
    return s


def moon_lily_stage1():
    s = Sprite(N)
    _stem(s, 7, 7, 15)
    _leaf(s, [(6, 15), (5, 14), (4, 13), (4, 12), (3, 11)])
    _leaf(s, [(8, 15), (9, 14), (10, 13), (11, 11), (11, 10)])
    bud = {(7, 1), (6, 2), (7, 2), (6, 3), (7, 3), (8, 3), (6, 4), (7, 4), (8, 4), (6, 5), (7, 5), (8, 5), (7, 6)}
    for (x, y) in bud:
        lvl = 1.2 + (0.8 if x == 8 else -0.6 if x == 6 else 0) + 0.3 * (y - 3)
        s.put(x, y, T(BULB, lvl))
    s.put(7, 6, STEM[0])
    s.put(7, 1, GLOW[2])
    return s


def moon_lily_stage2():
    s = Sprite(N)
    _stem(s, 7, 8, 15)
    _leaf(s, [(6, 15), (5, 14), (4, 13), (3, 12), (3, 11), (2, 10)])
    _leaf(s, [(8, 15), (9, 14), (10, 13), (11, 12), (12, 10)])
    _leaf(s, [(8, 12), (9, 11), (10, 10)])
    # six-petal bloom, open upward, centred on (7.5, 4.5)
    cx, cy = 7.5, 4.5
    for y in range(0, 9):
        for x in range(2, 14):
            dx, dy = x - cx, (y - cy) * 1.15
            d = math.hypot(dx, dy)
            a = math.atan2(dy, dx)
            r = 3.0 + 1.9 * abs(math.cos(3 * a + 0.5))
            if d <= r:
                lvl = 0.4 + 1.6 * (d / r) - 0.6 * lit(x, y, cx, cy, 4)
                if d > r - 0.9:
                    lvl += 0.6
                s.put(x, y, T(GLOW, lvl))
    for (x, y, c) in [(7, 4, C("ffffff")), (8, 4, C("fff6c8")), (7, 5, C("fff6c8")), (8, 5, GLOW[3]),
                      (6, 3, GLOW[1]), (9, 6, GLOW[3])]:
        s.put(x, y, c)
    return s


# ============================================================================ structure blocks
def pit_gong():
    """Bronze gong disc hung by two cords inside a dark bone frame; same art on every face."""
    def f(x, y):
        frame = x < 2 or x > 13 or y < 2 or y > 14
        if frame:
            lvl = 1.8 + 1.2 * (vnoise(x, y, 191, 2, 8) - 0.5)
            if x == 0 or y == 0:
                lvl -= 0.9
            if x == 15 or y == 15:
                lvl += 1.4
            if x == 1 and 2 <= y <= 14 or y == 1 and 1 <= x <= 14:
                lvl -= 0.4
            if x == 14 and 2 <= y <= 14 or y == 14 and 2 <= x <= 13:
                lvl += 1.0
            return T(DBONE, lvl)
        return T(DBONE, 4.6 + 0.4 * hval(x, y, 193))           # deep shadow behind the gong
    s = tile(f)
    for (x, y) in [(0, 0), (15, 0), (0, 15), (15, 15)]:        # bone knuckles at the corners
        s.put(x, y, DBONE[0] if (x, y) == (0, 0) else DBONE[2])
    for y in (2, 3):                                           # cords
        s.put(5, y, C("8a2a1e"))
        s.put(10, y, C("8a2a1e"))
    cx, cy, R = 7.5, 8.8, 5.6
    for (x, y) in ellipse_set(cx, cy, R, R):
        if not (2 <= x <= 13 and 3 <= y <= 14):
            continue
        d = math.hypot(x - cx, y - cy)
        l = lit(x, y, cx, cy, R)
        lvl = 2.2 - 1.2 * l
        if d > R - 1.0:
            lvl = 3.0 - 1.6 * l                                # rolled rim
        elif abs(d - 3.4) < 0.5:
            lvl += 1.0                                         # hammered ring
        if d < 1.8:
            lvl = 1.4 - 1.8 * l                                # central boss
        s.put(x, y, T(BRZ, lvl))
    s.put(6, 7, BRZ[0])
    return s


def vault_stone():
    """Heavy pale reinforced stone, dark iron bands (rows 2-4 and 10-12) with rivets; tiles cleanly."""
    def f(x, y):
        r = y % 8
        if 2 <= r <= 4:
            lvl = {2: 1.0, 3: 2.2, 4: 3.6}[r]
            if x % 4 == 1 and r == 3:
                return IRONB[0]                                # rivet head
            if x % 4 == 2 and r == 3:
                return IRONB[4]
            return T(IRONB, lvl + 0.4 * (hval(x, y, 201) - 0.5))
        lvl = 2.4 + 1.6 * (fbm(x, y, 203) - 0.5)
        if r == 5:
            lvl += 1.0                                         # band shadow on the stone below
        if r == 1:
            lvl += 0.4
        if r == 6 and x == (8 if y < 8 else 0):
            lvl += 1.6
        if r in (5, 6, 7, 0, 1) and x == (8 if (y // 8) % 2 == 0 else 0) and r != 1:
            lvl = 4.4                                          # staggered joint between blocks
        return T(LNS, lvl)
    return tile(f)


def vault_seal():
    """Las Noches white stone, a carved gothic seal ring with a lancet in its heart, four numbered sockets
    (1-4 pips), grooves glowing faint purple. Grooves meet the edge midpoints so a 5x4 door reads as one
    lattice of seals."""
    def f(x, y):
        lvl = 1.8 + 1.4 * (fbm(x, y, 211) - 0.5)
        return T(LNS, lvl)
    s = tile(f)
    groove = set()
    cx, cy = 7.5, 7.5
    for y in range(N):
        for x in range(N):
            d = math.hypot(x - cx, y - cy)
            if abs(d - 5.2) < 0.55:
                groove.add((x, y))
    for i in range(N):                                         # connecting channels to the edges
        if i <= 2 or i >= 13:
            groove |= {(7, i), (i, 7)}
    # lancet (pointed arch) inside the ring
    for y in range(4, 12):
        hw = 1.6 if y >= 7 else 1.6 - (7 - y) * 0.5
        for x in range(N):
            if abs(abs(x - cx) - hw) < 0.5 and hw > 0:
                groove.add((x, y))
    groove |= {(6, 11), (7, 11), (8, 11), (9, 11)}
    for (x, y) in groove:
        s.put(x, y, VIO[2] if (x + y) % 3 == 0 else LNS[5])
        p = (x + 1, y + 1)
        if p not in groove and 0 <= p[0] < N and 0 <= p[1] < N:
            s.put(*p, LNS[0])                                  # lit lower-right lip of the cut
        q = (x - 1, y)
        if q not in groove and 0 <= q[0] < N:
            s.put(*q, LNS[4])
    for (x, y) in [(7, 4), (8, 4)]:
        s.put(x, y, VIO[1])
    sockets = [((2, 2), 1), ((12, 2), 2), ((12, 12), 3), ((2, 12), 4)]
    for (sx, sy), n in sockets:
        for (dx, dy, c) in [(0, 0, IRONB[5]), (1, 0, IRONB[4]), (0, 1, IRONB[4]), (1, 1, VIO[3])]:
            s.put(sx + dx, sy + dy, c)
        s.put(sx - 1, sy - 1, LNS[5])
        px = 0 if sx < 8 else 15                               # number pips: a column on the outer side
        for k in range(n):
            s.put(px, sy + k, VIO[2])
    return s


# ============================================================================ items (32x32)
def raw_hierro():
    """Chalky bone-white chunk, broken rim, pores."""
    import random
    s = Sprite(32)
    blob = set()
    for (cx, cy, rx, ry) in [(15, 17, 10, 7.5), (10, 13, 6, 5.5), (20, 12, 6.5, 5), (22, 20, 6, 5), (9, 21, 5, 4.5)]:
        blob |= ellipse_set(cx, cy, rx, ry)
    rng = random.Random(77)
    for p in [p for p in sorted(blob) if any((p[0] + dx, p[1] + dy) not in blob for dx, dy in N4)]:
        if rng.random() < 0.3:
            blob.discard(p)
    shade_set(s, blob, BONE, base=2.0, cx=15, cy=15, r=9, spread=1.8)
    for (cx, cy, r) in [(10, 12, 3.5), (20, 11, 3.5), (15, 18, 4), (22, 20, 3)]:
        for (x, y) in ellipse_set(cx, cy, r, r):
            if (x, y) in blob and r - 1.2 < math.hypot(x - cx, y - cy) <= r:
                l = lit(x, y, cx, cy, r)
                if l > 0.3:
                    s.put(x, y, BONE[0])
                elif l < -0.4:
                    s.put(x, y, BONE[4])
    for _ in range(16):
        x, y = rng.choice(sorted(blob))
        if all((x + dx, y + dy) in blob for dx, dy in N4):
            s.put(x, y, BONE[4] if rng.random() < 0.6 else C("b8a890"))
    s.outline(OUT)
    return s


def hierro_plate():
    """Thin bone-white plate, an armour-like ridge down the middle and two rivet holes."""
    s = Sprite(32)

    def top(a, b):
        lvl = 1.6 - 0.8 * (1 - a) + 0.9 * b
        if abs(b - 0.45) < 0.07:
            lvl = 0.2                                          # raised ridge
        elif abs(b - 0.56) < 0.06:
            lvl += 1.2
        if b > 0.9:
            lvl = 0.6
        for ca in (0.15, 0.85):
            if abs(a - ca) < 0.04 and abs(b - 0.2) < 0.1:
                lvl = 4.4
        if abs(((a * 4 + b) % 1.0) - 0.5) < 0.04:
            lvl += 0.5                                         # faint growth lines
        return T(BONE, lvl)

    def end(a, b):
        return T(BONE, 3.2)

    def front(a, b):
        return T(BONE, 3.6 + (0.6 if a > 0.85 else 0))
    iso_box(s, (2, 15), (18, -8), (11, 6), 2, top, end, front)
    s.outline(OUT)
    return s


def pure_reishi_core():
    """Radiant blue orb: shaded sphere, a white heart, eight short rays and glints."""
    s = Sprite(32)
    rays = set()
    for k in range(8):
        a = k * math.pi / 4
        for t in range(10, 15 if k % 2 == 0 else 13):
            p = (int(round(15.5 + math.cos(a) * t)), int(round(15.5 + math.sin(a) * t)))
            rays.add(p)
    for p in rays:
        s.put(*p, CRY[2])
    orb = ellipse_set(15.5, 15.5, 8.2, 8.2)
    sphere(s, 15.5, 15.5, 8.2, [CRY[6], CRY[5], CRY[4], CRY[3], CRY[2], CRY[1]])
    for (x, y) in ellipse_set(14.5, 14.5, 3.2, 3.2):
        d = math.hypot(x - 14.5, y - 14.5)
        s.put(x, y, CRY[0] if d < 1.6 else CRY[1])
    s.outline(C("0a2a5a"), only=orb)
    for (x, y) in [(11, 11), (12, 10), (11, 12)]:
        s.put(x, y, C("ffffff"))
    for (x, y) in [(4, 6), (27, 25), (26, 6)]:
        for (dx, dy) in [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]:
            s.put(x + dx, y + dy, CRY[1] if (dx, dy) != (0, 0) else C("ffffff"))
    return s


def quartz_sap():
    """Round glass bottle of milky, softly glowing quartz-tree sap, pale quartz-wood stopper."""
    s = Sprite(32)
    body = ellipse_set(15.5, 20.5, 8.5, 8.5)
    neck = {(x, y) for x in range(13, 19) for y in range(7, 13)}
    lip = {(x, y) for x in range(12, 20) for y in range(6, 8)}
    cork = {(x, y) for x in range(13, 19) for y in range(2, 6)}
    glass = body | neck | lip
    for (x, y) in glass:
        s.put(x, y, C("c8dce4"))
    sap = ramp("ffffff", "fbf8ee", "ece6d6", "d8cfba", "bcb09a")
    for (x, y) in body:
        if y >= 15 and (x, y) in body:
            d = math.hypot(x - 15.5, y - 20.5)
            if d < 7.6:
                l = lit(x, y, 15.5, 20.5, 7.5)
                lvl = 1.8 - 1.6 * l + (0.8 if d > 6.6 else 0)
                if math.hypot(x - 14, y - 21) < 2.2:
                    lvl = 0                                    # glowing heart
                s.put(x, y, T(sap, lvl))
    for x in range(9, 23):                                     # meniscus
        if (x, 15) in body and math.hypot(x - 15.5, 15 - 20.5) < 7.6:
            s.put(x, 15, sap[0])
    for (x, y) in body | neck | lip:                           # glass rim shading
        if (x - 1, y) not in glass or (x, y - 1) not in glass:
            s.put(x, y, C("eef8fc"))
        elif (x + 1, y) not in glass or (x, y + 1) not in glass:
            s.put(x, y, C("7e98a8"))
    for (x, y) in [(10, 17), (10, 18), (11, 16), (10, 19)]:    # specular streak
        s.put(x, y, C("ffffff"))
    shade_set(s, cork, QTZ[2:], base=1.4)
    s.outline(OUT)
    for (x, y) in [(6, 13), (25, 12), (26, 24)]:
        s.put(x, y, HOT[1])
    return s


def moon_lily_item():
    """The bulb: papery pale layers, a pale-green shoot on top, root threads below, a glint of light."""
    s = Sprite(32)
    bulb = set()
    for y in range(8, 28):
        t = (y - 8) / 19.0
        hw = 8.2 * math.sin(math.pi * min(1.0, t * 0.95 + 0.05)) ** 0.8 if t > 0.12 else 1.5 + t * 10
        for x in range(32):
            if abs(x - 15.5) <= hw:
                bulb.add((x, y))
    shade_set(s, bulb, BULB, base=1.5, cx=15.5, cy=18, r=8, spread=1.6)
    for (x, y) in bulb:                                        # papery layer lines
        if abs(x - 15.5) > 1 and abs(abs(x - 15.5) - (4.2 - (y - 18) * 0.05)) < 0.45 and 11 < y < 26:
            s.put(x, y, BULB[3] if x > 15 else BULB[2])
    for (x, y) in [(15, 7), (16, 7), (15, 6), (16, 5), (16, 4), (17, 3), (17, 2)]:
        s.put(x, y, STEM[1] if x == 15 or y < 5 else STEM[2])
    for pts in ([(13, 28), (11, 30)], [(15, 28), (15, 30)], [(18, 28), (20, 30)], [(17, 28), (17, 29)]):
        for (x, y) in line_pts(*pts[0], *pts[1]):
            s.put(x, y, BULB[3])
    s.outline(OUT)
    for (x, y) in [(12, 15), (12, 16), (13, 14)]:
        s.put(x, y, GLOW[1])
    return s


# ============================================================================ tables
ITEMS = {
    "pine_door": lambda: door_icon(door_pine),
    "fusuma_door": lambda: door_icon(door_fusuma),
    "moon_lily": moon_lily_item,
    "raw_hierro": raw_hierro,
    "hierro_plate": hierro_plate,
    "pure_reishi_core": pure_reishi_core,
    "quartz_sap": quartz_sap,
}

BLOCKS = {
    "pine_log": pine_log, "pine_log_top": pine_log_top,
    "stripped_pine_log": stripped_pine_log, "stripped_pine_log_top": stripped_pine_log_top,
    "pine_planks": pine_planks, "pine_leaves": pine_leaves, "pine_sapling": pine_sapling,
    "pine_door_top": lambda: half(door_pine(), True), "pine_door_bottom": lambda: half(door_pine(), False),
    "pine_trapdoor": pine_trapdoor,
    "fusuma_door_top": lambda: half(door_fusuma(), True), "fusuma_door_bottom": lambda: half(door_fusuma(), False),
    "shoji_screen": shoji_screen, "shoji_screen_top": shoji_screen_top,
    "blue_kawara_tiles": blue_kawara_tiles, "orange_kawara_tiles": orange_kawara_tiles,
    "engawa_planks": engawa_planks,
    "stone_lantern": stone_lantern, "stone_lantern_light": stone_lantern_light,
    "bonsai_pot": bonsai_pot, "bonsai_trunk": bonsai_trunk, "bonsai_foliage": bonsai_foliage,
    "koi_pond_basin": koi_pond_basin, "koi_pond_water": koi_pond_water,
    "tea_table_top": tea_table_top, "tea_table_leg": tea_table_leg,
    "zabuton_top": zabuton_top, "zabuton_side": zabuton_side,
    "menos_ember": menos_ember, "hierro_ore": hierro_ore,
    "reishi_geode_shell": reishi_geode_shell, "reishi_geode": reishi_geode,
    "moon_lily_stage0": moon_lily_stage0, "moon_lily_stage1": moon_lily_stage1, "moon_lily_stage2": moon_lily_stage2,
    "pit_gong": pit_gong, "vault_seal": vault_seal, "vault_stone": vault_stone,
}

CUTOUT = {"pine_leaves", "pine_sapling", "moon_lily_stage0", "moon_lily_stage1", "moon_lily_stage2"}
TILING = {"pine_log", "stripped_pine_log", "pine_planks", "pine_leaves", "blue_kawara_tiles", "orange_kawara_tiles",
          "engawa_planks", "shoji_screen", "menos_ember", "hierro_ore", "reishi_geode_shell", "reishi_geode",
          "bonsai_foliage", "bonsai_trunk", "koi_pond_basin", "vault_seal", "vault_stone", "stone_lantern"}
EXTRA = {}


# ============================================================================ preview
def preview(out=None):
    from PIL import Image, ImageDraw
    from pixlib import ITEM_DIR, BLOCK_DIR, PREVIEW_DIR
    out = out or os.path.join(PREVIEW_DIR, "world_batch4.png")
    GREYC = (139, 139, 139, 255)

    def load(d, n):
        return Image.open(os.path.join(d, n + ".png")).convert("RGBA")

    def up(im, f):
        return im.resize((im.width * f, im.height * f), Image.NEAREST)

    def tiled(im, nx, ny):
        t = Image.new("RGBA", (im.width * nx, im.height * ny))
        for j in range(ny):
            for i in range(nx):
                t.paste(im, (i * im.width, j * im.height))
        return t

    cells = []          # (label, image)

    def block(n):
        im = load(BLOCK_DIR, n)
        if n in TILING:
            big = up(im, 8)
            t = up(tiled(im, 3, 3), 3)
            c = Image.new("RGBA", (128 + 8 + 144, 144), (0, 0, 0, 0))
            c.alpha_composite(big, (0, 0))
            c.alpha_composite(t, (136, 0))
            return c
        return up(im, 8)

    def door(n):
        im = Image.new("RGBA", (16, 32))
        im.paste(load(BLOCK_DIR, n + "_top"), (0, 0))
        im.paste(load(BLOCK_DIR, n + "_bottom"), (0, 16))
        return up(im, 8)

    rows = [
        ("Black pine set", [(n, block(n)) for n in ["pine_log", "pine_log_top", "stripped_pine_log",
                                                     "stripped_pine_log_top", "pine_planks"]]),
        ("", [(n, block(n)) for n in ["pine_leaves", "pine_trapdoor", "pine_sapling"]]
         + [("pine_door top/bottom", door("pine_door")), ("fusuma_door top/bottom", door("fusuma_door"))]),
        ("Pine log column + leaves on planks", []),
        ("Soul Society", [(n, block(n)) for n in ["shoji_screen", "shoji_screen_top", "blue_kawara_tiles",
                                                  "orange_kawara_tiles", "engawa_planks"]]),
        ("", [(n, block(n)) for n in ["stone_lantern", "stone_lantern_light", "bonsai_pot", "bonsai_trunk",
                                      "bonsai_foliage", "koi_pond_basin"]]),
        ("", [(n, block(n)) for n in ["koi_pond_water", "tea_table_top", "tea_table_leg", "zabuton_top",
                                      "zabuton_side"]]),
        ("Hueco Mundo", [(n, block(n)) for n in ["menos_ember", "hierro_ore", "reishi_geode_shell", "reishi_geode"]]),
        ("Moon lily stages", [(n, block(n)) for n in ["moon_lily_stage0", "moon_lily_stage1", "moon_lily_stage2"]]),
        ("Structure blocks", [(n, block(n)) for n in ["pit_gong", "vault_stone", "vault_seal"]]
         + [("vault_seal 5x4 door", up(tiled(load(BLOCK_DIR, "vault_seal"), 5, 4), 3))]),
        ("Items (8x)", [(n, up(load(ITEM_DIR, n), 8)) for n in ITEMS]),
    ]
    # composed pine scene: a 3-high log column with leaves beside it over planks
    scene = Image.new("RGBA", (64, 64), GREYC)
    for j in range(4):
        scene.alpha_composite(load(BLOCK_DIR, "pine_planks"), (0, 48) if j == 0 else (48, 48))
        scene.alpha_composite(load(BLOCK_DIR, "pine_planks"), (16 * j, 48))
    for j in range(3):
        scene.alpha_composite(load(BLOCK_DIR, "pine_log"), (16, 16 * j))
    for (i, j) in [(0, 0), (2, 0), (0, 1), (2, 1), (3, 0), (1, -1)]:
        if j >= 0:
            scene.alpha_composite(load(BLOCK_DIR, "pine_leaves"), (16 * i, 16 * j))
    scene.alpha_composite(load(BLOCK_DIR, "pine_trapdoor"), (48, 32))
    rows[2] = ("Pine scene (log column, leaves, planks floor, trapdoor) at 4x", [("scene", up(scene, 4))])

    pad, lab, head = 10, 14, 18
    width = 0
    heights = []
    for title, cs in rows:
        w = pad + sum(im.width + pad for _, im in cs)
        width = max(width, w)
        heights.append((head if title else 4) + lab + max([im.height for _, im in cs] or [0]) + pad)
    sheet = Image.new("RGBA", (width, sum(heights) + pad), GREYC)
    d = ImageDraw.Draw(sheet)
    y = pad
    for (title, cs), h in zip(rows, heights):
        if title:
            d.text((pad, y), title, fill=(20, 20, 60, 255))
            y += head
        else:
            y += 4
        x = pad
        for n, im in cs:
            d.text((x, y), n, fill=(0, 0, 0, 255))
            sheet.alpha_composite(im, (x, y + lab))
            x += im.width + pad
        y += h - (head if title else 4)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sheet.save(out)
    return out


def verify():
    """Opaque check for every non-cutout block tile."""
    bad = []
    for n, fn in BLOCKS.items():
        if n in CUTOUT:
            continue
        if check_opaque(fn()):
            bad.append(n)
    return bad


def main():
    save_module(sys.modules[__name__])
    preview()


if __name__ == "__main__":
    main()
    b = verify()
    print("opaque check:", "ok" if not b else b)
