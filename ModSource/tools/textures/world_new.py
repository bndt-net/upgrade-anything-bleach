"""World lane batch 4: the black pine wood set, Soul Society building pieces (fusuma door, shoji screen,
kawara tiles, engawa boards, stone lantern, bonsai, koi pond, tea table, zabuton), the Hueco Mundo
resource set (menos ember, hierro, reishi geode, moon lily and their items) and the Structure lane's
pit gong and Las Noches vault blocks.

    python ModSource/tools/textures/world_new.py            textures + tools/preview/world_batch4.png

Blocks are 16x16. Leaves, sapling, moon lily stages and the pine door's window openings have transparent
gaps (alpha 0, cutout); the shoji screen's paper is alpha 200 (translucent); every other block tile is fully
opaque, the fusuma door included (solid painted panels). Doors are drawn whole (16x32) and cut into top/bottom halves; the vanilla door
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
import refresh as R  # noqa: E402  (texture refresh helpers, see STYLE.md)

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
    """Refresh (soft style): black pine plate bark. Three deep fissures wander down the log; the plates
    between them are shaded softly across their width and break twice at staggered heights. Two rusty
    inner-bark flecks show in the fissures."""
    bk = R.soft_ramp(R.dark_first(BARK)[2], 6, spread=0.5, at=2)
    s = R.bark_plates(bk, 3)
    for (y, x0) in ((4, 0), (12, 8)):                        # rusty inner bark showing in a fissure
        x = next(x for x in range(x0, x0 + N) if s.get(x, y) == bk[0])
        s.put(x, y, C("7a4026"))
        s.put(x, y + 1, C("5a2e1c"))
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
    """Refresh (soft style): clean growth rings round an off-centre pith, darker heartwood inside paler
    sapwood, one-pixel latewood rings, a drying check running out from the pith, and a 1px bark rim."""
    w = R.soft_ramp(R.dark_first(WOODR)[3], 6, spread=0.40, at=3)
    bk = R.soft_ramp(R.dark_first(BARK)[2], 6, spread=0.5, at=2)
    return R.rings(w, bk)


WOOD_R = R.soft_ramp("b87a4a", 6, spread=0.32, hue=0.03, sat=0.05, at=3)     # stripped black pine (reddish tan)
BARK_R = R.soft_ramp(R.dark_first(BARK)[2], 6, spread=0.5, at=2)
NEED_R = R.soft_ramp(R.dark_first(NEEDLE)[2], 6, spread=0.55, at=2)
PLANK_R = R.soft_ramp(R.dark_first(PLANK)[3], 6, spread=0.36, at=3)          # the pine_planks ramp


def stripped_pine_log():
    """Refresh (soft style): stripped black pine: smooth reddish-tan wood with soft lengthwise streaks (a field
    stretched along the log), three crisp latewood lines and one small tight knot."""
    f1 = R.field(31, N, ((1.0, 4), (0.5, 2)))
    f2 = R.field(33, N)
    vals = {(x, y): f1[(x, 0)] + 0.35 * f2[(x, y)] for y in range(N) for x in range(N)}
    s = R.quantise(R.Tile(N), vals, WOOD_R, (1, 2, 3, 4), (2, 4, 5, 3))
    for x in (3, 9, 13):
        for y in range(N):
            s.put(x, y, R.step(WOOD_R, s.get(x, y), -1))
    for (x, y, k) in [(7, 8, 2), (7, 9, 0), (8, 9, 1), (6, 9, 3), (7, 10, 1)]:
        s.put(x, y, WOOD_R[k])
    return s


def stripped_pine_log_top():
    """Refresh (soft style): stripped end grain: the pine rings with a pale wood rim in place of bark."""
    rim = R.soft_ramp("9a6440", 6, spread=0.3, at=3)
    return R.rings(R.soft_ramp(R.dark_first(WOODR)[3], 6, spread=0.40, at=3), rim, center=(8.0, 7.0))


def pine_planks():
    """Refresh (soft style): four boards streaked lengthwise in three close shades (the top row of each
    board leaning light, the bottom row dark), a dark seam under each, staggered butt joints with the
    next board's lit end grain and a nail head either side."""
    w = R.soft_ramp(R.dark_first(PLANK)[3], 6, spread=0.36, at=3)
    return R.planks(w, 41, [3, 11, 7, 14])


def pine_leaves():
    """Refresh (soft style): needle clumps with depth, drawn already coloured (no tint). Big dark clumps at
    the back, mid clumps, small lit clumps in front; each a spiky rosette shaded softly from its top-left,
    with a shaded under edge and bright needle tips. Uncovered pixels are transparent (cutout)."""
    g = R.soft_ramp(R.dark_first(NEEDLE)[2], 6, spread=0.55, at=2)
    return R.leaf_clumps(g, 5, [
        ([(3, 4), (11, 3), (7, 11), (15, 11), (2, 14)], 3.0, (0, 1)),
        ([(7, 2), (13, 8), (2, 9), (10, 14)], 2.8, (1, 3)),
        ([(4, 6), (11, 11), (14, 2), (6, 14)], 2.4, (3, 5)),
    ])


def pine_sapling():
    """Refresh (soft style), cutout: a young black pine: a dark crooked trunk with four flat needle pads in
    tiers (the Japanese pine shape), each pad lit from its top-left with bright needle tips along its top and a
    dark under edge."""
    s = Sprite(N)
    for (x, y) in [(7, 15), (7, 14), (7, 13), (8, 12), (8, 11), (7, 10), (7, 9), (8, 8), (8, 7), (8, 6), (7, 5)]:
        s.put(x, y, BARK_R[1])
        s.put(x + 1, y, BARK_R[0]) if y >= 12 else None
    s.put(7, 13, BARK_R[3])
    pads = [(4.5, 11.0, 3.2, 1.6), (11.0, 8.5, 3.0, 1.5), (5.0, 5.5, 2.6, 1.4), (8.5, 2.5, 2.4, 1.4)]
    for (cx, cy, rx, ry) in pads:
        pad = {(x, y) for (x, y) in ellipse_set(cx, cy, rx, ry) if 0 <= x < N and 0 <= y < N}
        R.soft_shade(s, pad, NEED_R, 1, 4)
        for (x, y) in pad:
            if (x, y + 1) not in pad:
                s.put(x, y, NEED_R[0])
            elif (x, y - 1) not in pad and (x + y) % 2 == 0:
                s.put(x, y, NEED_R[5])
    return s


# ============================================================================ doors (whole leaf, then halves)
# ---------------------------------------------------------------------------- doors (whole leaf, then halves)


def door_pine(w=16, h=32):
    """Refresh (soft style): black pine door. Darker stiles and rails lit along their top-left edges; an open
    kumiko lattice window up top (the openings alpha 0, cutout like the vanilla oak door), the bars lit on
    their upper side; vertical boards below, each lit on its left column and streaked softly, with a crisp
    seam and the rail's shadow across their top row; an iron handle."""
    s = Sprite(w, h)
    rail = lambda f: int(round(f * (h - 1)))  # noqa: E731
    top1, mid0, mid1, bot0 = rail(0.06), rail(0.42), rail(0.47), rail(0.93)
    f = R.field(51, 16)
    for y in range(h):
        for x in range(w):
            stile = x < 2 or x >= w - 2
            if stile or y <= top1 or mid0 <= y <= mid1 or y >= bot0:
                k = 2 if f[(x % 16, y % 16)] < 0.6 else 3
                if x == 0 or y == 0 or ((y == mid0) and not stile):
                    k = 4
                if x == w - 1 or y == h - 1 or ((y == mid1 or y == top1) and not stile):
                    k = 1
                s.put(x, y, PLANK_R[k])
            elif y < mid0:
                cx = (x - 2) % 4
                cy = (y - top1 - 1) % 4
                if cx == 3 or cy == 3:
                    s.put(x, y, PLANK_R[4] if cy == 3 and cx != 3 else PLANK_R[3])   # kumiko lattice
            else:
                bw = (x - 2) % 4
                k = 4 if bw == 0 else (3 if f[(x % 16, (y * 2) % 16)] > 0.4 else 2)
                if bw == 3:
                    k = 1
                if y == mid1 + 1 or y == mid1 + 2 and bw != 3:
                    k = max(1, k - 1) if y == mid1 + 2 else 1
                s.put(x, y, PLANK_R[k])
    hy = rail(0.53)
    iron = R.soft_ramp("5c606c", 4, spread=0.5)
    for (dx, dy, k) in [(0, 0, 3), (1, 0, 2), (0, 1, 2), (1, 1, 1), (0, 2, 1), (1, 2, 0)]:
        s.put(w - 5 + dx, hy + dy, iron[k])
    return s


LAC_W = R.soft_ramp("2a262e", 5, spread=0.5, hue=0.02, sat=0.04, at=2)        # black lacquer frame
PAPER_W = R.soft_ramp("f2ebda", 4, spread=0.06, hue=0.02, sat=0.04, at=2)
INK_W = R.soft_ramp("7c7f80", 5, spread=0.40, hue=0.02, sat=0.04, at=2)       # sumi wash
GILT_W = R.soft_ramp("e4c472", 4, spread=0.25, hue=0.03, sat=0.05, at=2)
BRZ_W = R.soft_ramp("9a6a2a", 5, spread=0.5, hue=0.03, sat=0.05, at=2)


def door_fusuma(w=16, h=32):
    """Refresh (soft style): fusuma: a black lacquer frame (two pixels, lit top-left), painted paper lit softly
    from the top-left, three gilt cloud bands (each lit along its top), a far range of pale ink mountains and a
    near range of darker ones whose ridges are crisp ink lines fading downward in three steps into the paper,
    a brushed water line and a round bronze pull. Fully opaque."""
    s = Sprite(w, h)
    fy = lambda f: f * (h - 1)  # noqa: E731
    for y in range(h):
        for x in range(w):
            if x < 2 or x >= w - 2 or y < 2 or y >= h - 2:
                k = 2
                if x == 0 or y == 0:
                    k = 4
                elif x == w - 1 or y == h - 1:
                    k = 0
                elif x == 1 or y == 1:
                    k = 3
                elif x == w - 2 or y == h - 2:
                    k = 1
                s.put(x, y, LAC_W[k])
                continue
            u = (x - 2) / max(1, w - 5)
            c = PAPER_W[3] if (x + y * 0.5) < w * 0.75 else PAPER_W[2]
            for (cy, x0, x1) in [(0.15, -0.1, 0.62), (0.22, 0.38, 1.1), (0.58, -0.1, 0.45)]:
                if abs(y - fy(cy)) < 1.0 and x0 <= u <= x1:
                    c = GILT_W[3] if y < fy(cy) else GILT_W[1]
                    if u < x0 + 0.08 or u > x1 - 0.08:
                        c = GILT_W[2]
            far = fy(0.36) - 3.0 * math.sin(u * 3.1 + 0.4) - 1.5 * math.sin(u * 7.0)
            near = fy(0.50) - 3.5 * max(0.0, math.sin(u * 2.4 - 0.5)) - 1.2 * math.sin(u * 9.0 + 1.0)
            if near <= y < fy(0.80):
                depth = (y - near) / max(1.0, fy(0.80) - near)
                c = INK_W[0] if y - near < 1.0 else INK_W[1] if depth < 0.3 else INK_W[2] if depth < 0.6 else INK_W[3] if depth < 0.85 else PAPER_W[1]
            elif far <= y < fy(0.56):
                depth = (y - far) / max(1.0, fy(0.56) - far)
                c = INK_W[2] if y - far < 1.0 else INK_W[3] if depth < 0.4 else INK_W[4] if depth < 0.7 else c
            if fy(0.86) <= y <= fy(0.88) and 0.15 < u < 0.7:
                c = INK_W[2]
            s.put(x, y, c)
    py = int(round(fy(0.5))) - 1
    px = w - 6
    pull = ["oaao", "abba", "abbx", "oxxo"]
    pal = {"o": BRZ_W[1], "a": BRZ_W[3], "b": C("120e0c"), "x": BRZ_W[0]}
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
    """Refresh (soft style): the door drawn at 14 x 30 and outlined in the ink of its own wood (R.finish_item);
    the window openings stay clear (only the outside gets the outline)."""
    s = Sprite(32)
    d = fn(14, 30)
    for (x, y), c in d.px.items():
        s.put(x + 9, y + 1, c)
    inside = {(x, y) for x in range(9, 23) for y in range(1, 31)}
    before = set(s.px)
    R.finish_item(s, PLANK_R, LAC_W, PAPER_W, INK_W, GILT_W, BRZ_W)
    for p in set(s.px) - before:
        if p in inside:
            s.put(*p, None)
    return s


def pine_trapdoor():
    """Refresh (soft style): a frame of darker stiles round vertical 3 px boards (lit left column, a crisp
    seam), two battens lit along their top with a shadow under them, iron nails in the battens. Opaque."""
    f = R.field(71, N)
    s = R.Tile(N)
    for y in range(N):
        for x in range(N):
            if x < 2 or x > 13 or y < 2 or y > 13:
                k = 2 if f[(x, y)] < 0.55 else 3
                if x == 0 or y == 0:
                    k = 4
                elif x == 15 or y == 15:
                    k = 1
                elif (x == 13 + 1 and 1 < y < 14) or (y == 14 and 1 < x < 15):
                    k = 2
                s.put(x, y, PLANK_R[k])
                continue
            if y in (5, 10):
                s.put(x, y, PLANK_R[5] if y == 5 else PLANK_R[4])
                continue
            if y in (6, 11) or y == 2 or x == 2:
                s.put(x, y, PLANK_R[1])
                continue
            b = (x - 2) % 3
            k = 1 if b == 2 else 4 if b == 0 else (3 if f[(x, (y * 3) % 16)] > 0.4 else 2)
            s.put(x, y, PLANK_R[k])
    iron = R.soft_ramp("5c606c", 4, spread=0.5)
    for (x, y) in [(3, 5), (12, 5), (3, 10), (12, 10)]:
        s.put(x, y, iron[2])
    return s


# ============================================================================ shoji, tiles, boards
SHOJI_PAPER_ALPHA = 200    # washi lets light through: partial alpha makes the pane render translucent


# ---------------------------------------------------------------------------- shoji, tiles, boards
SHOJI_R = R.soft_ramp("c8a470", 6, spread=0.32, hue=0.03, sat=0.05, at=3)     # pale hinoki
WASHI = R.soft_ramp("f4eedf", 4, spread=0.07, hue=0.02, sat=0.04, at=2)


def shoji_screen():
    """Refresh (soft style): washi on a hinoki lattice: the frame round the edge (lit top-left) and bars at
    x/y 5 and 10, opaque; the paper panes alpha SHOJI_PAPER_ALPHA, each lit softly from its top-left corner
    and a shade darker along the bars that shadow it."""
    s = R.Tile(N)
    for y in range(N):
        for x in range(N):
            if x in (0, 15) or y in (0, 15):
                k = 4 if (x == 0 or y == 0) else 2
                s.put(x, y, SHOJI_R[k])
                continue
            if x in (5, 10) or y in (5, 10):
                k = 2 if (x in (5, 10) and y in (5, 10)) else (4 if (y in (5, 10) and x not in (5, 10)) else 3)
                s.put(x, y, SHOJI_R[k])
                continue
            cx, cy = (x - 1) % 5, (y - 1) % 5
            k = 3 if cx + cy < 3 else 2
            if cx == 0 or cy == 0:
                k = 1
            c = WASHI[k]
            s.put(x, y, c[:3] + (SHOJI_PAPER_ALPHA,))
    return s


def shoji_screen_top():
    """Refresh (soft style): the pane edge strip (columns 7-8 used): the lattice frame end-on, alternate
    columns lit and shaded, drifting softly along the grain."""
    f = R.field(85, N)
    s = R.Tile(N)
    for y in range(N):
        for x in range(N):
            k = (4 if x % 2 else 2) + (1 if f[(x, y)] > 0.7 else -1 if f[(x, y)] < 0.3 else 0)
            s.put(x, y, SHOJI_R[max(1, min(5, k))])
    return s


def kawara(m, seed):
    """Refresh (soft style): round-tile roof: 4 px tile columns aligned from row to row (a lit crown, the face,
    a shaded flank and a dark channel), rows 8 px long, each row's rounded tile ends catching the light over a
    dark end face, the row below starting in the shadow of the lip. A few tiles sit a shade off."""
    prof = [4, 5, 3, 1]
    off = {(1, 0): -1, (3, 1): 1, (2, 1): -1}
    s = R.Tile(N)
    for y in range(N):
        for x in range(N):
            cx, ry = x % 4, y % 8
            k = prof[cx] + off.get((x // 4, y // 8), 0) * (cx != 3)
            if ry == 0:
                k -= 2
            elif ry == 1:
                k -= 1
            elif ry == 6:
                k = min(5, k + 1) if cx != 3 else 2
            elif ry == 7:
                k = 1 if cx != 3 else 0
            s.put(x, y, m[max(0, min(5, k))])
    return s


def blue_kawara_tiles():
    return kawara(R.soft_ramp("66788e", 6, spread=0.45, hue=0.02, sat=0.05, at=3), 91)


def orange_kawara_tiles():
    return kawara(R.soft_ramp("cc6a24", 6, spread=0.42, hue=0.03, sat=0.06, at=3), 93)


ENGA_R = R.soft_ramp("b0804c", 6, spread=0.30, hue=0.03, sat=0.05, at=3)


def engawa_planks():
    """Refresh (soft style): long polished veranda boards: four boards with long soft streaks (a field
    stretched along the board), tight dark seams, only two butt joints, and a waxed sheen: a diagonal band one
    shade lighter crossing the boards. No nails (distinct from pine and rukon planks)."""
    joints = {1: 9, 3: 3}
    f1 = R.field(101, N)
    s = R.Tile(N)
    for y in range(N):
        b, r = y // 4, y % 4
        for x in range(N):
            if r == 3:
                s.put(x, y, ENGA_R[0])
                continue
            g = f1[((x // 3) * 3 % N, (b * 4 + 1 + r // 2) % N)]
            k = 3 if g > 0.45 else 2
            if r == 0:
                k += 1
            if b % 2:
                k += 0 if g > 0.3 else -1
            sheen = (x - 2 * y) % 16
            if sheen in (4, 5, 6) and r in (0, 1):
                k += 1
            if joints.get(b) == x:
                k = 0
            elif joints.get(b) is not None and x == joints[b] + 1:
                k = 4
            s.put(x, y, ENGA_R[max(0, min(5, k))])
    return s


# ============================================================================ stone lantern
# ---------------------------------------------------------------------------- stone lantern
GRAN_R = R.soft_ramp("9e9d96", 6, spread=0.32, hue=0.02, sat=0.03, at=3)
LICHEN = (C("8e9670"), C("6e7a50"))


def stone_lantern():
    """Refresh (soft style): granite. Model rows: 0 finial, 1 cap, 2-3 roof edge, 8 fire-box shelf, 9-13 post,
    14-15 base; top faces use the centre. Soft blotches; roof row 2 lit, row 3 its shaded underside, the shelf
    lit, the post lit on x 6 and shaded on x 9, the base row darkened; a few two-tone lichen spots."""
    s = R.soft_tile(GRAN_R, 111, shades=(2, 3, 4), weights=(2, 5, 3))
    for x in range(N):
        s.put(x, 2, R.step(GRAN_R, s.get(x, 2), 1))
        s.put(x, 3, GRAN_R[1])
        s.put(x, 8, R.step(GRAN_R, s.get(x, 8), 1))
        s.put(x, 15, GRAN_R[1])
    for y in range(9, 14):
        s.put(6, y, GRAN_R[5])
        s.put(9, y, GRAN_R[1])
    for (x, y) in [(2, 12), (12, 6), (5, 4)]:
        s.put(x, y, LICHEN[0])
        s.put(x + 1, y, LICHEN[1])
    return s


WARM_R = R.soft_ramp("f8c870", 5, spread=0.45, hue=0.03, sat=0.05, at=2)


def stone_lantern_light():
    """Refresh (soft style): the fire box (model uses x 4-11, rows 4-7): granite posts at x 4 (lit) and 11
    (shaded) round a warm paper window bright at its heart in crisp quantised rings."""
    s = R.soft_tile(GRAN_R, 115, shades=(1, 2, 3), weights=(2, 5, 3))
    for y in range(N):
        for x in range(N):
            if 5 <= x <= 10 and 4 <= y <= 7:
                d = math.hypot((x - 7.5) / 3.0, (y - 5.5) / 2.0)
                s.put(x, y, WARM_R[max(0, 4 - int(d * 2.6))])
            elif 3 <= y <= 8 and x in (4, 11):
                s.put(x, y, GRAN_R[4] if x == 4 else GRAN_R[1])
    for y in (4, 7):
        s.put(7, y, WARM_R[2])
        s.put(8, y, WARM_R[2])
    return s


# ============================================================================ bonsai
# ---------------------------------------------------------------------------- bonsai
GLAZE_R = R.soft_ramp("7e4e2c", 6, spread=0.45, hue=0.03, sat=0.05, at=3)
SOIL_R = R.soft_ramp("3c2c1e", 4, spread=0.4, at=2)
TRUNK_R = R.soft_ramp("655442", 6, spread=0.45, hue=0.03, sat=0.04, at=3)
FOL_R = R.soft_ramp("52823a", 6, spread=0.5, hue=0.03, sat=0.05, at=3)


def bonsai_pot():
    """Refresh (soft style): top view in x/y 2-13 (a glazed rim lit top-left round dark soil with moss tufts and
    pale pebbles), side view in rows 13-15 (lit lip, glaze with a crisp highlight, dark foot)."""
    s = R.soft_tile(GLAZE_R, 127, shades=(2, 3), weights=(1, 1))
    soil = R.soft_tile(SOIL_R, 123, shades=(0, 1, 2), weights=(2, 4, 2))
    for y in range(N):
        for x in range(N):
            if 13 <= y <= 15:
                k = {13: 5, 14: 3, 15: 1}[y]
                if y == 14 and x in (4, 5):
                    k = 5
                if y == 15 and x in (3, 12):
                    k = 0
                s.put(x, y, GLAZE_R[k])
            elif 2 <= x <= 13 and 2 <= y <= 12:
                if x in (2, 13) or y in (2, 12):
                    s.put(x, y, GLAZE_R[5] if (x == 2 or y == 2) else GLAZE_R[2])
                else:
                    c = soil.get(x, y)
                    if x == 3 or y == 3:
                        c = SOIL_R[0]
                    s.put(x, y, c)
    for (x, y) in [(6, 6), (10, 9)]:
        s.put(x, y, C("aaa294"))
        s.put(x + 1, y, C("8a8274"))
    for (x, y) in [(8, 5), (4, 10), (11, 5)]:
        s.put(x, y, C("8aa04c"))
        s.put(x, y + 1, C("5e7034"))
    return s


def bonsai_trunk():
    """Refresh (soft style): gnarled bark: twisting diagonal ridges quantised softly onto five shades, each
    ridge lit on its upper side, and two knots (a dark eye with a lit rim above)."""
    f = R.field(131, N)
    vals = {(x, y): math.sin(2 * math.pi * (2 * x + y) / 16 + 2.4 * f[(x, y)]) for y in range(N) for x in range(N)}
    s = R.quantise(R.Tile(N), vals, TRUNK_R, (1, 2, 3, 4, 5), (1, 2, 3, 2, 1))
    for (cx, cy) in [(8, 5), (8, 11)]:
        for (x, y) in ellipse_set(cx, cy, 1.4, 1.1):
            s.put(x, y, TRUNK_R[1])
        s.put(cx, cy, TRUNK_R[0])
        s.put(cx - 1, cy - 1, TRUNK_R[5])
        s.put(cx, cy - 1, TRUNK_R[4])
    return s


def bonsai_foliage():
    """Refresh (soft style): dense opaque foliage pads with depth (R.leaf_clumps: dark pads behind, lit pads in
    front, bright tips on the lit side), the hollows between them the darkest green instead of gaps."""
    s = R.leaf_clumps(FOL_R, 141, [
        ([(3, 3), (10, 2), (7, 9), (14, 9), (2, 12), (11, 14)], 3.2, (0, 2)),
        ([(6, 5), (13, 5), (4, 9), (9, 12), (15, 14)], 2.6, (2, 4)),
    ])
    for y in range(N):
        for x in range(N):
            if not s.has(x, y):
                s.put(x, y, FOL_R[0])
    return s


# ============================================================================ koi pond
# ---------------------------------------------------------------------------- koi pond
BASIN_R = R.soft_ramp("939084", 6, spread=0.30, hue=0.02, sat=0.03, at=3)
MOSS_W = (C("6e7a50"), C("8e9670"))


def koi_pond_basin():
    """Refresh (soft style): weathered basin stone (whole tile on the floor, rows 8-13 on the walls, the border
    on the wall tops): soft blotches, three cracks with moss settled along their lower lip."""
    s = R.soft_tile(BASIN_R, 151, shades=(2, 3, 4), weights=(2, 5, 3))
    for k, pts in enumerate(([(0, 6), (4, 7), (7, 5), (11, 8), (16, 6)], [(9, 11), (10, 14), (13, 16)], [(3, 0), (2, 3)])):
        crack = _blocks._crack(s, pts, BASIN_R[0])
        for (x, y) in crack:
            p = ((x) % N, (y + 1) % N)
            if p not in crack:
                s.put(*p, MOSS_W[(x + y) % 2] if k == 0 else BASIN_R[5])
    R.dots(s, BASIN_R, 153, 4, k=(-1,))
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


KOI_WATER = R.soft_ramp("2c7270", 6, spread=0.45, hue=0.02, sat=0.05, at=3)


def koi_pond_water():
    """Refresh (soft style): still dark-teal water (model shows x/y 2-13), soft deep blotches, darker toward
    the pool wall, a kohaku and a mostly-orange koi each casting a shadow on the water below-right, and a few
    crisp ripple glints."""
    f = R.field(161, N)
    vals = {}
    for y in range(N):
        for x in range(N):
            e = min(x - 2, 13 - x, y - 2, 13 - y)
            vals[(x, y)] = f[(x, y)] - (0.6 if e <= 0 else 0.3 if e == 1 else 0)
    s = R.quantise(R.Tile(N), vals, KOI_WATER, (0, 1, 2, 3), (2, 3, 4, 2))
    for (x, y) in [(4, 10), (5, 10), (10, 4), (11, 4), (12, 5), (3, 3)]:
        s.put(x, y, KOI_WATER[5])
    pal = {"o": KOI_O, "w": KOI_W, "f": KOI_F}
    for rows, ox, oy in [(KOI_A, 3, 4), (KOI_B, 6, 7)]:
        body = set()
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch != ".":
                    body.add((ox + i, oy + j))
                    s.put(ox + i, oy + j, pal[ch])
        for (x, y) in body:
            p = (x + 1, y + 1)
            if p not in body and 2 <= p[0] <= 13 and 2 <= p[1] <= 13:
                s.put(*p, KOI_WATER[0])
    return s


# ============================================================================ tea table, zabuton
# ---------------------------------------------------------------------------- tea table, zabuton
LAQ_R = R.soft_ramp("6a2c1a", 6, spread=0.45, hue=0.02, sat=0.05, at=3)
PUR_R = R.soft_ramp("7e56a4", 6, spread=0.40, hue=0.03, sat=0.05, at=3)
GOLD_W = R.soft_ramp("d8a84a", 4, spread=0.4, at=2)


def tea_table_top():
    """Refresh (soft style): red-brown urushi: a deep even lacquer drifting softly, a long diagonal gloss
    reflection (two crisp bright steps), a lit rim at row/column 1 and a shaded rim at 14 on the top face."""
    f = R.field(171, N)
    s = R.quantise(R.Tile(N), f, LAQ_R, (2, 3), (1, 1))
    for y in range(N):
        for x in range(N):
            g = (x + y - 9) % 16
            if g in (0, 1):
                s.put(x, y, LAQ_R[5])
            elif g in (15, 2, 3):
                s.put(x, y, LAQ_R[4])
    for i in range(1, 15):
        s.put(i, 1, LAQ_R[5])
        s.put(1, i, LAQ_R[5])
        s.put(i, 14, LAQ_R[1])
        s.put(14, i, LAQ_R[1])
    return s


def tea_table_leg():
    """Refresh (soft style): legs use x 2-3 and 12-13, rows 10-15: lit left column, shaded right, a shadow under
    the top on row 10 and a darker foot."""
    s = R.soft_tile(LAQ_R, 173, shades=(2, 3), weights=(1, 1))
    for y in range(N):
        for x in (2, 12):
            s.put(x, y, LAQ_R[4])
        for x in (3, 13):
            s.put(x, y, LAQ_R[1])
    for x in range(N):
        s.put(x, 10, LAQ_R[0])
        s.put(x, 15, LAQ_R[1])
    return s


def zabuton_top():
    """Refresh (soft style): purple cushion from above (model uses 1-14): puffed, lit from the top-left in soft
    quantised steps, a sunken edge two shades down, a dimple under the gold tie knot (four tassel tufts)."""
    s = R.Tile(N)
    vals = {}
    for y in range(N):
        for x in range(N):
            e = min(x - 1, 14 - x, y - 1, 14 - y)
            dx, dy = x - 7.5, y - 7.5
            v = -(dx + dy) / 15.0 - (dx * dx + dy * dy) / 80.0
            if e <= 0:
                v -= 1.0
            elif e == 1:
                v -= 0.3
            if max(abs(dx), abs(dy)) < 1.6:
                v -= 0.5
            vals[(x, y)] = v
    R.quantise(s, vals, PUR_R, (0, 1, 2, 3, 4, 5), (2, 2, 4, 4, 3, 1))
    for (x, y, k) in [(7, 7, 3), (8, 7, 2), (7, 8, 2), (8, 8, 1), (6, 6, 2), (9, 6, 2), (6, 9, 1), (9, 9, 1)]:
        s.put(x, y, GOLD_W[k])
    return s


def zabuton_side():
    """Refresh (soft style): side band rows 13-15 (puffed top lit, a stitched seam, the tucked bottom dark); the
    rest (the underside) a plain soft purple."""
    s = R.soft_tile(PUR_R, 175, shades=(1, 2), weights=(1, 1))
    for x in range(N):
        s.put(x, 13, PUR_R[4])
        s.put(x, 14, PUR_R[2] if x % 4 else PUR_R[1])
        s.put(x, 15, PUR_R[0])
    return s


# ============================================================================ Hueco Mundo
# ---------------------------------------------------------------------------- Hueco Mundo
HOT_R = R.soft_ramp("f8dc8a", 5, spread=0.30, hue=0.03, sat=0.0, at=1)
HOT_WHITE = C("ffffff")


def menos_ember():
    """Refresh (soft style): quartz tree bark (blocks.quartz_tree_log) with a white-hot knot (quantised rings
    from white to amber), a charred lip round it (dark below-right, pale above-left) and glowing grain cracks
    running out of it, white near the knot."""
    s = _blocks.quartz_tree_log()
    q = _blocks.QUARTZ
    cx, cy = 7.5, 8.0
    for y in range(N):
        for x in range(N):
            d = math.hypot((x - cx) / 3.6, (y - cy) / 4.6)
            if d < 1.0:
                s.put(x, y, HOT_WHITE if d < 0.35 else HOT_R[4] if d < 0.6 else HOT_R[2] if d < 0.85 else HOT_R[1])
            elif d < 1.3:
                s.put(x, y, q[0] if lit(x, y, cx, cy, 4) < 0 else q[1])
            elif d < 1.6 and lit(x, y, cx, cy, 4) > 0.2:
                s.put(x, y, q[5])
    for pts in ([(7, 3), (6, 0)], [(8, 13), (9, 16)], [(4, 9), (2, 12), (1, 16)], [(11, 6), (13, 2)]):
        for i in range(len(pts) - 1):
            for k, (x, y) in enumerate(line_pts(*pts[i], *pts[i + 1])):
                if not (abs(x - cx) < 3.5 and abs(y - cy) < 4.5):
                    s.put(x % N, y % N, HOT_R[3] if k < 2 else HOT_R[1])
    return s


def hierro_ore():
    """Refresh (soft style): two chunky bone-white Hierro fragments, a flake and a nugget set into
    hueco_rock, each shaded from a lit top-left to a dark tip inside a dark rock socket."""
    s = _blocks.hueco_rock()
    b = R.dark_first(BONE)
    K = R.CHUNKS
    R.ore_chunks(s, [(1, 1, K["bone"]), (9, 7, K["bone_r"]), (10, 0, K["flake"]), (2, 10, K["nugget"])],
                 [b[1], b[2], b[3], b[4], b[5]], _blocks.HUECO_ROCK[0])
    return s


SHELL_R = R.soft_ramp("aecade", 6, spread=0.30, hue=0.02, sat=0.04, at=3)
CRY_R = R.soft_ramp("48b8f4", 7, spread=0.55, hue=0.02, sat=0.05, at=3)


def reishi_geode_shell():
    """Refresh (soft style): pale blue crust: soft blotches, five lit blisters (domes lit top-left, shaded
    bottom-right) and four glints of crystal showing through."""
    s = R.soft_tile(SHELL_R, 181, shades=(1, 2, 3, 4), weights=(2, 4, 4, 2))
    for (cx, cy) in [(3, 4), (11, 2), (8, 9), (14, 12), (3, 13)]:
        dome = {((cx + x) % N, (cy + y) % N) for y in range(-2, 3) for x in range(-2, 3) if math.hypot(x, y) <= 2.1}
        for (x, y) in dome:
            dx, dy = (x - cx + 8) % N - 8, (y - cy + 8) % N - 8
            l = -dx - dy
            s.put(x, y, SHELL_R[5] if l >= 2 else SHELL_R[4] if l >= 0 else SHELL_R[3] if l >= -2 else SHELL_R[1])
    for (x, y) in [(6, 3), (13, 7), (1, 9), (10, 14)]:
        s.put(x, y, CRY_R[5])
        s.put(x, (y + 1) % N, CRY_R[2])
    return s


def reishi_geode():
    """Refresh (soft style): bright blue crystal facets: a wrapped Voronoi of flat facets, each one tone lit across
    its surface from the top-left in two steps, facet edges lit on their upper-left side and dark on their
    lower-right, and a white sparkle on four facets."""
    seeds = [(2, 2), (8, 1), (13, 4), (5, 7), (11, 9), (1, 12), (7, 13), (14, 14), (9, 5)]
    tone = [4, 3, 4, 2, 4, 3, 2, 3, 3]
    s = R.Tile(N)
    for y in range(N):
        for x in range(N):
            ds = sorted((math.hypot(wd(x, sx), wd(y, sy)), i) for i, (sx, sy) in enumerate(seeds))
            (d0, i0), (d1, _) = ds[0], ds[1]
            sx, sy = seeds[i0]
            k = tone[i0] + (1 if (wd(x, sx) + wd(y, sy)) < -0.5 else 0)
            if d1 - d0 < 0.7:
                k = 1 if (wd(x, sx) + wd(y, sy)) > 0 else 6
            s.put(x, y, CRY_R[k])
    for (x, y) in [(2, 2), (9, 5), (11, 9), (7, 13)]:
        s.put(x, y, C("ffffff"))
    return s


# ---------------------------------------------------------------------------- moon lily (cross, cutout)
# ---------------------------------------------------------------------------- moon lily (cross, cutout)
STEM_R = R.soft_ramp("88a294", 5, spread=0.45, hue=0.02, sat=0.04, at=2)
BULB_R = R.soft_ramp("d8ccb8", 5, spread=0.30, hue=0.03, sat=0.04, at=2)
GLOW_W = R.soft_ramp("cdeeff", 5, spread=0.22, hue=0.0, sat=0.0, at=2)


def _stem(s, x, y0, y1):
    for y in range(y0, y1 + 1):
        s.put(x, y, STEM_R[3])
        s.put(x + 1, y, STEM_R[1]) if y > y1 - 3 else None


def _leaf(s, pts, m=None):
    m = m or STEM_R
    for k, (x, y) in enumerate(pts):
        s.put(x, y, m[4 - min(3, k * 3 // max(1, len(pts)))])
        if k < len(pts) - 1:
            s.put(x, y + 1, m[1])


def moon_lily_stage0():
    """Refresh (soft style), cutout: a papery bulb half in the sand (shaded softly from the top-left with a crisp
    dark base) sending up a pale shoot that curls to one side."""
    s = Sprite(N)
    bulb = {(x, y) for (x, y) in ellipse_set(7.5, 13.5, 2.6, 2.2) if y <= 15}
    R.soft_shade(s, bulb, BULB_R, 1, 4)
    for (x, y) in bulb:
        if (x, y + 1) not in bulb:
            s.put(x, y, BULB_R[0])
    s.put(7, 11, BULB_R[4])
    for (x, y, k) in [(7, 10, 2), (8, 10, 1), (7, 9, 3), (8, 8, 3), (8, 7, 4), (6, 9, 2), (5, 8, 3)]:
        s.put(x, y, STEM_R[k])
    return s


def moon_lily_stage1():
    """Refresh (soft style), cutout: stem, two arching leaves and a closed pale bud (lit left, shaded right) with a
    glowing tip."""
    s = Sprite(N)
    _stem(s, 7, 7, 15)
    _leaf(s, [(6, 15), (5, 14), (4, 13), (4, 12), (3, 11)])
    _leaf(s, [(9, 15), (10, 14), (11, 13), (11, 11), (11, 10)])
    bud = {(7, 1), (6, 2), (7, 2), (6, 3), (7, 3), (8, 3), (6, 4), (7, 4), (8, 4), (6, 5), (7, 5), (8, 5), (7, 6)}
    for (x, y) in bud:
        s.put(x, y, BULB_R[4] if x == 6 else BULB_R[1] if x == 8 else BULB_R[3])
    s.put(7, 6, STEM_R[2])
    s.put(7, 1, GLOW_W[4])
    s.put(6, 2, GLOW_W[3])
    return s


def moon_lily_stage2():
    """Refresh (soft style), cutout: the open six-petal bloom glowing pale blue-white, each petal lit toward the
    top-left in soft quantised steps with a crisp darker tip ring, a white heart; three leaves on the stem."""
    s = Sprite(N)
    _stem(s, 7, 8, 15)
    _leaf(s, [(6, 15), (5, 14), (4, 13), (3, 12), (3, 11), (2, 10)])
    _leaf(s, [(9, 15), (10, 14), (11, 13), (11, 12), (12, 10)])
    _leaf(s, [(9, 12), (10, 11), (11, 10)])
    cx, cy = 7.5, 4.5
    for y in range(0, 9):
        for x in range(2, 14):
            dx, dy = x - cx, (y - cy) * 1.15
            d = math.hypot(dx, dy)
            a = math.atan2(dy, dx)
            r = 3.0 + 1.9 * abs(math.cos(3 * a + 0.5))
            if d <= r:
                k = 4 if d / r < 0.45 else 3 if d / r < 0.75 else 2
                if lit(x, y, cx, cy, 4) < -0.3:
                    k -= 1
                if d > r - 0.9:
                    k = 1 if lit(x, y, cx, cy, 4) < 0.2 else 2
                s.put(x, y, GLOW_W[max(0, k)])
    for (x, y, c) in [(7, 4, C("ffffff")), (8, 4, C("fff6c8")), (7, 5, C("fff6c8")), (8, 5, GLOW_W[2])]:
        s.put(x, y, c)
    return s


# ============================================================================ structure blocks
# ---------------------------------------------------------------------------- structure blocks
DBONE_R = R.soft_ramp("5a5448", 6, spread=0.48, hue=0.02, sat=0.04, at=3)
BRZ_R = R.soft_ramp("c48e3c", 6, spread=0.48, hue=0.03, sat=0.06, at=3)


def pit_gong():
    """Refresh (soft style): a bronze gong hung by two red cords inside a dark bone frame (lit top-left, shaded
    bottom-right, bone knuckles at the corners) over deep shadow. The disc is lit from the top-left in soft
    quantised steps with a rolled rim, a hammered ring and a raised central boss; same art on every face."""
    s = R.Tile(N)
    f = R.field(191, N)
    for y in range(N):
        for x in range(N):
            if x < 2 or x > 13 or y < 2 or y > 14:
                k = 3 if f[(x, y)] > 0.5 else 2
                if x == 0 or y == 0:
                    k = 4
                elif x == 15 or y == 15:
                    k = 0
                elif (x == 14 and 2 <= y <= 14) or (y == 14 and 2 <= x <= 13):
                    k = 1
                s.put(x, y, DBONE_R[k])
            else:
                s.put(x, y, DBONE_R[0])
    for (x, y) in [(0, 0), (15, 0), (0, 15), (15, 15)]:
        s.put(x, y, DBONE_R[5] if (x, y) == (0, 0) else DBONE_R[3])
    for y in (2, 3):
        s.put(5, y, C("8a2a1e"))
        s.put(10, y, C("8a2a1e"))
    cx, cy, rr = 7.5, 8.8, 5.6
    for (x, y) in ellipse_set(cx, cy, rr, rr):
        if not (2 <= x <= 13 and 3 <= y <= 14):
            continue
        d = math.hypot(x - cx, y - cy)
        l = lit(x, y, cx, cy, rr)
        k = 4 if l > 0.35 else 3 if l > -0.2 else 2
        if d > rr - 1.0:
            k = 5 if l > 0.3 else 1 if l < -0.2 else 3
        elif abs(d - 3.4) < 0.5:
            k -= 1
        if d < 1.8:
            k = 5 if l > 0 else 2
        s.put(x, y, BRZ_R[max(0, k)])
    return s


IRONB_R = R.soft_ramp("4e525e", 6, spread=0.5, hue=0.02, sat=0.05, at=3)
LNS_R = R.soft_ramp("e2e5e9", 6, spread=0.13, hue=0.02, sat=0.03, at=3)       # Las Noches white
VIO_R = R.soft_ramp("9a78d8", 4, spread=0.35, hue=0.02, sat=0.04, at=2)


def vault_stone():
    """Refresh (soft style): heavy pale reinforced stone: soft white blotches, dark iron bands on rows 2-4 and
    10-12 (lit top, shaded base, rivets lit over a dark pixel), the band's shadow on the stone below and a
    staggered joint between the blocks; tiles cleanly."""
    s = R.soft_tile(LNS_R, 203, shades=(2, 3, 4), weights=(2, 5, 3))
    for y in range(N):
        r = y % 8
        for x in range(N):
            if 2 <= r <= 4:
                c = IRONB_R[{2: 4, 3: 3, 4: 1}[r]]
                if r == 3 and x % 4 == 1:
                    c = IRONB_R[5]
                elif r == 3 and x % 4 == 2:
                    c = IRONB_R[0]
                s.put(x, y, c)
            elif r == 5:
                s.put(x, y, LNS_R[1])
            elif r == 1:
                s.put(x, y, R.step(LNS_R, s.get(x, y), -1))
    for y in range(N):
        r = y % 8
        if r in (5, 6, 7, 0):
            jx = 8 if (y // 8) % 2 == 0 else 0
            if r in (6, 7):
                s.put(jx, y, LNS_R[0])
                s.put(jx + 1, y, LNS_R[5])
    return s


def vault_seal():
    """Refresh (soft style): Las Noches white stone with a carved gothic seal ring and a lancet in its heart, four
    numbered iron sockets (1-4 pips), the grey grooves glowing faint purple every third pixel with a lit lower-right lip; the grooves
    meet the edge midpoints so a 5x4 door reads as one lattice of seals."""
    s = R.soft_tile(LNS_R, 211, shades=(2, 3, 4, 5), weights=(1, 4, 4, 1))
    groove = set()
    cx, cy = 7.5, 7.5
    for y in range(N):
        for x in range(N):
            if abs(math.hypot(x - cx, y - cy) - 5.2) < 0.55:
                groove.add((x, y))
    for i in range(N):
        if i <= 2 or i >= 13:
            groove |= {(7, i), (i, 7)}
    for y in range(4, 12):
        hw = 1.6 if y >= 7 else 1.6 - (7 - y) * 0.5
        for x in range(N):
            if abs(abs(x - cx) - hw) < 0.5 and hw > 0:
                groove.add((x, y))
    groove |= {(6, 11), (7, 11), (8, 11), (9, 11)}
    for (x, y) in groove:
        s.put(x, y, VIO_R[2] if (x + y) % 3 == 0 else LNS_R[0])
    for (x, y) in groove:
        p = (x + 1, y + 1)
        if p not in groove and 0 <= p[0] < N and 0 <= p[1] < N:
            s.put(*p, LNS_R[5])
        q = (x - 1, y)
        if q not in groove and 0 <= q[0] < N:
            s.put(*q, LNS_R[1])
    for (x, y) in [(7, 4), (8, 4)]:
        s.put(x, y, VIO_R[3])
    for (sx, sy), n in [((2, 2), 1), ((12, 2), 2), ((12, 12), 3), ((2, 12), 4)]:
        for (dx, dy, c) in [(0, 0, IRONB_R[0]), (1, 0, IRONB_R[2]), (0, 1, IRONB_R[2]), (1, 1, VIO_R[0])]:
            s.put(sx + dx, sy + dy, c)
        s.put(sx - 1, sy - 1, LNS_R[1])
        px = 0 if sx < 8 else 15
        for k in range(n):
            s.put(px, sy + k, VIO_R[2])
    return s


# ============================================================================ items (32x32)
BONE_R = R.soft_ramp("e0dace", 6, spread=0.30, hue=0.03, sat=0.04, at=3)       # hierro bone white


def raw_hierro():
    """Refresh (soft style): raw Hierro: an angular chunk of broken bone-white armour, three sharp points along
    its top (not a round lump like the other raw ores). A lit left facet and a shaded right facet split by a
    crisp ridge, soft steps across each, a few pores (a dark pit with a lit lip) and a hairline crack."""
    s = Sprite(32)
    outline = [(5, 26), (3, 19), (7, 12), (10, 15), (13, 5), (17, 13), (21, 8), (24, 15), (28, 13), (27, 22),
               (23, 28), (12, 29)]
    body = poly_set(outline, 32, 32)
    ridge = set(line_pts(13, 5, 15, 28)) | set(line_pts(21, 8, 20, 18)) | set(line_pts(20, 18, 15, 28))
    left = {(x, y) for (x, y) in body if x < 14 + (y - 5) * 2 // 23}
    right = body - left
    R.soft_shade(s, left, BONE_R, 2, 5)
    R.soft_shade(s, right, BONE_R, 0, 3)
    for p in ridge:
        if p in body:
            s.put(*p, BONE_R[5])
            q = (p[0] + 1, p[1])
            if q in body and q not in ridge:
                s.put(*q, BONE_R[1])
    for (x, y) in [(8, 20), (18, 22), (23, 17), (10, 25)]:
        s.put(x, y, BONE_R[0])
        s.put(x, y + 1, BONE_R[4])
    for (x, y) in line_pts(6, 15, 9, 22):
        if (x, y) in body:
            s.put(x, y, BONE_R[1])
    R.rim_light(s, left, BONE_R)
    R.finish_item(s, BONE_R)
    return s


def hierro_plate():
    """Refresh (soft style): a plate of Hierro armour shaped like a scale (an arched top, straight sides, a point
    at the bottom), not a flat slab like the temper plates: bowed across its width (lit left half, a bright
    central ridge with its shadow beside it, the right half in shade), a rolled top lip, two rivet holes and a
    growth line."""
    s = Sprite(32)
    body = poly_set([(6, 7), (11, 5), (16, 4), (21, 5), (26, 7), (26, 17), (16, 28), (6, 17)], 32, 32)
    left = {(x, y) for (x, y) in body if x < 16}
    right = body - left
    R.soft_shade(s, left, BONE_R, 3, 5)
    R.soft_shade(s, right, BONE_R, 1, 3)
    for (x, y) in body:
        if x == 16:
            s.put(x, y, BONE_R[5])
        elif x == 17:
            s.put(x, y, BONE_R[1])
        if (x, y - 1) not in body or (x, y - 2) not in body:
            s.put(x, y, BONE_R[5] if x < 17 else BONE_R[3])           # rolled top lip
    for (x, y) in body:
        if (x, y - 3) not in body and (x, y - 2) in body and (x, y - 1) in body:
            s.put(x, y, BONE_R[1] if x > 16 else BONE_R[2])            # shadow under the lip
    for x in range(8, 25):
        y = 20 if x < 16 else 20
        p = (x, y + abs(x - 16) // 3)
        if p in body and x not in (16, 17):
            s.put(*p, R.step(BONE_R, s.get(*p), -1))
    for (x, y) in [(9, 10), (23, 10)]:
        s.put(x, y, BONE_R[0])
        s.put(x, y + 1, BONE_R[5] if x < 16 else BONE_R[3])
    R.finish_item(s, BONE_R)
    return s


CORE_R = R.soft_ramp("2a88d8", 7, spread=0.55, hue=0.02, sat=0.05, at=3)


def pure_reishi_core():
    """Refresh (soft style): a radiant blue orb: shaded in soft quantised bands from a white heart at its
    upper-left to deep blue at the lower-right, a crisp bright equator glint, outlined in its own darkest
    blue; four long and four short opaque rays and three cross sparkles."""
    s = Sprite(32)
    orb = ellipse_set(15.5, 15.5, 8.2, 8.2)
    for (x, y) in orb:
        d = math.hypot(x - 12.5, y - 12.5) / 13.0
        s.put(x, y, CORE_R[max(0, 6 - int(d * 7.5))])
    for (x, y) in [(12, 11), (11, 12), (12, 12), (13, 12), (12, 13), (13, 13), (13, 11)]:
        s.put(x, y, C("ffffff"))
    for x in range(10, 22):
        y = 18 + int(round(((x - 15.5) / 6) ** 2 * 1.5))
        if (x, y) in orb:
            s.put(x, y, CORE_R[5] if x < 16 else CORE_R[4])
    R.finish_item(s, CORE_R)
    for k in range(8):                                         # rays, drawn after the outline so they stay bare
        a = k * math.pi / 4
        for t in range(11, 15 if k % 2 == 0 else 13):
            s.put(int(round(15.5 + math.cos(a) * t)), int(round(15.5 + math.sin(a) * t)), CORE_R[5] if t < 13 else CORE_R[4])
    for (x, y) in [(4, 6), (27, 26), (26, 5)]:
        for (dx, dy) in [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]:
            s.put(x + dx, y + dy, CORE_R[5] if (dx, dy) != (0, 0) else C("ffffff"))
    return s


GLASS_R = R.soft_ramp("b4ccd8", 5, spread=0.35, hue=0.02, sat=0.03, at=2)
SAP_R = R.soft_ramp("e6dfcc", 5, spread=0.18, hue=0.03, sat=0.03, at=2)
CORK_R = R.soft_ramp("d6cebe", 4, spread=0.25, at=2)


def quartz_sap():
    """Refresh (soft style): a round glass flask of milky, softly glowing quartz-tree sap: glass lit on its
    left and dark on its right rim, the sap shaded in soft steps with a white glowing heart and a bright
    meniscus line, a crisp specular streak, a pale quartz-wood stopper; outlined in the glass's own ink."""
    s = Sprite(32)
    body = ellipse_set(15.5, 20.5, 8.5, 8.5)
    neck = {(x, y) for x in range(13, 19) for y in range(7, 13)}
    lip = {(x, y) for x in range(12, 20) for y in range(6, 8)}
    cork = {(x, y) for x in range(13, 19) for y in range(2, 6)}
    glass = body | neck | lip
    R.soft_shade(s, glass, GLASS_R, 1, 3)
    sap = {(x, y) for (x, y) in body if y >= 15 and math.hypot(x - 15.5, y - 20.5) < 7.6}
    R.soft_shade(s, sap, SAP_R, 0, 3)
    for (x, y) in ellipse_set(13.5, 21.0, 2.2, 2.0):
        if (x, y) in sap:
            s.put(x, y, C("ffffff") if math.hypot(x - 13.5, y - 21) < 1.2 else SAP_R[4])
    for x in range(9, 23):
        if (x, 15) in sap:
            s.put(x, 15, SAP_R[4])
    for (x, y) in glass:
        if (x - 1, y) not in glass or (x, y - 1) not in glass:
            s.put(x, y, GLASS_R[4])
        elif (x + 1, y) not in glass or (x, y + 1) not in glass:
            s.put(x, y, GLASS_R[0])
    for (x, y) in [(10, 17), (10, 18), (11, 16), (10, 19)]:
        s.put(x, y, C("ffffff"))
    R.soft_shade(s, cork, CORK_R, 0, 3)
    R.finish_item(s, GLASS_R, SAP_R, CORK_R)
    for (x, y) in [(6, 13), (25, 11)]:
        for (dx, dy) in [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]:
            s.put(x + dx, y + dy, C("ffffff") if (dx, dy) == (0, 0) else HOT_R[2])
    return s


def moon_lily_item():
    """Refresh (soft style): the moon lily bulb: papery pale layers shaded softly from the top-left, two crisp
    layer lines curving down it, a pale-green shoot curling from the top, root threads below and a glint of
    the bloom's blue-white light; outlined in the bulb's own ink."""
    s = Sprite(32)
    bulb = set()
    for y in range(8, 28):
        t = (y - 8) / 19.0
        hw = 8.2 * math.sin(math.pi * min(1.0, t * 0.95 + 0.05)) ** 0.8 if t > 0.12 else 1.5 + t * 10
        for x in range(32):
            if abs(x - 15.5) <= hw:
                bulb.add((x, y))
    R.soft_shade(s, bulb, BULB_R, 0, 4, curve=0.3)
    for (x, y) in bulb:
        for side in (-1, 1):
            if abs((x - 15.5) - side * (4.2 - (y - 18) * 0.05)) < 0.5 and 11 < y < 26:
                s.put(x, y, BULB_R[1] if side > 0 else BULB_R[2])
    for (x, y, k) in [(15, 7, 3), (16, 7, 2), (15, 6, 3), (16, 5, 3), (16, 4, 4), (17, 3, 3), (17, 2, 4)]:
        s.put(x, y, STEM_R[k])
    for pts in ([(13, 28), (11, 30)], [(15, 28), (15, 30)], [(18, 28), (20, 30)]):
        for (x, y) in line_pts(*pts[0], *pts[1]):
            s.put(x, y, BULB_R[2])
    R.rim_light(s, bulb, BULB_R)
    R.finish_item(s, BULB_R, STEM_R)
    for (x, y) in [(12, 15), (12, 16), (13, 14)]:
        s.put(x, y, GLOW_W[3])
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

CUTOUT = {"pine_leaves", "pine_sapling", "moon_lily_stage0", "moon_lily_stage1", "moon_lily_stage2",
          "pine_door_top"}
# Translucent on purpose: shoji paper. The fusuma stays opaque: its panels are heavy painted paper on a
# solid core, not see-through like shoji.
TRANSLUCENT = {"shoji_screen"}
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
        if n in CUTOUT or n in TRANSLUCENT:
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
