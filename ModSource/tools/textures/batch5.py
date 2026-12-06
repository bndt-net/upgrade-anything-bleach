"""Batch 5: the last missing sprites. Kan money, Privaron number shards and the exile key, the mod
soul pill, the Ginto tubes (empty redrawn, filled new), ten spawn eggs, and the Hierro armour set
(four icons plus both worn layers).

    python ModSource/tools/textures/batch5.py          -> textures + tools/preview/items_batch5.png

Items are 32x32 icons (art3 conventions: top-left light, dark 1px outline, no anti-aliasing).
Eggs are 16x16 on eggs.egg() with a face/hair/mask motif up to 8 wide, ringed so it reads.
Worn layers are 64x32 vanilla humanoid layout built with garments.py's painters (imported only).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from art3 import *  # noqa: E402,F401,F403
from art3 import T, lit, hval, shade_set, save_module  # noqa: E402
import eggs  # noqa: E402
import garments as G  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

eggs.MASKS.setdefault("none", [])
OUT = C("120e10")
COPPER = ramp("ffd8a8", "e8a066", "c47438", "924c22", "5e2c14", "381808")
GOLD = ramp("fff8c8", "fde07a", "eab83a", "b8861a", "7a540c", "462e06")
RED = ramp("ff8a70", "e8402e", "b8201e", "7a1014", "4a080c")
TAG = ramp("ffffff", "f6f2e8", "e4ddcc", "c8bfa8", "9e947e", "6e6452")       # bone-white number tag
INK = C("141014")
SILVER = ramp("ffffff", "dfe6ee", "b4c0cc", "7e8a98", "4e5866")
GLASS = ramp("c8ccd2", "a6acb6", "868c98", "666b78")                          # empty, dull glass
LIQ = ramp("ffffff", "e4f8ff", "b8ecff", "84d4f4", "4aa8dc")                  # pale-blue reishi
PILL = ramp("e4ffd8", "a6f08a", "62d24e", "2ea23a", "167028", "0a4418")
PLAST = ramp("ffffff", "f0eef4", "d4d0de", "aaa4ba", "7c7690", "524c64")       # dispenser cap
HIERRO = ramp("ffffff", "f6f4ee", "e6e2d8", "cdc8bc", "a8a398", "7a766e")      # hardened Arrancar skin
SEAM = C("8c8a90")
SEAMD = C("6a6872")
RIVET = ramp("fff6cc", "f0d888", "c8a858", "8a7038")
CLOTH = ramp("6a6670", "4e4a56", "3a3642", "2a2732", "1c1a24", "121018")

# refresh (soft style, STYLE.md): dark-first soft ramps for the item icons. The light-first ramps above stay
# as they are for the Hierro worn layers and the spawn eggs.
import refresh as R  # noqa: E402
COPPER_S = R.soft_ramp("c47438", 6, spread=0.45, hue=0.02, at=2)
RED_S = R.soft_ramp("c82a24", 5, spread=0.45, at=2)
GOLD_S = R.soft_ramp("dcaa30", 6, spread=0.5, hue=0.02, at=2)
TAG_S = R.soft_ramp("e2dccc", 6, spread=0.3, hue=0.02, sat=0.04, at=3)
SILVER_S = R.soft_ramp("aab4c2", 5, spread=0.5, at=2)
GLASS_S = R.soft_ramp("8c929e", 4, spread=0.28, at=1)
LIQ_S = R.soft_ramp("88d4f4", 5, spread=0.4, at=2)
PILL_S = R.soft_ramp("4cc048", 6, spread=0.5, hue=0.02, at=2)
PLAST_S = R.soft_ramp("d0ccda", 6, spread=0.32, at=3)
HIERRO_S = R.soft_ramp("e2ded2", 6, spread=0.3, hue=0.02, sat=0.04, at=3)
CLOTH_S = R.soft_ramp("2e2a36", 6, spread=0.5, at=2)
RIVET_S = R.soft_ramp("d8b860", 4, spread=0.45, at=2)


def _soft(s, pts, ramp_, lo, hi, curve=0.3):
    """One part shaded softly from the top-left (ramp_[hi] .. ramp_[lo]) with one lit and one shaded edge."""
    pts = set(pts)
    R.soft_shade(s, pts, ramp_, lo, hi, curve=curve)
    R.rim_light(s, pts, ramp_)
    R.shade_edge(s, pts, ramp_)
    return pts


def _ball(s, pts, ramp_, cx, cy, r, lo, hi, lx=-0.55, ly=-0.6):
    """A round part lit from the top-left, quantised into even bands of ramp_[lo..hi]."""
    n = hi - lo + 1
    lz = (1 - lx * lx - ly * ly) ** 0.5
    for (x, y) in pts:
        dx, dy = (x + 0.5 - cx) / r, (y + 0.5 - cy) / r
        dz = max(0.0, 1 - dx * dx - dy * dy) ** 0.5
        d = dx * lx + dy * ly + dz * lz
        f = max(0.0, min(0.999, (d + 0.25) / 1.25))
        s.put(x, y, ramp_[lo + int(f * n)])
    return set(pts)


def put_shape(s, shape, c):
    for p in shape:
        s.put(*p, c)


def _cl(v):
    """Hierro cloth shade for an old art3 level (0 = lightest)."""
    return CLOTH_S[max(0, min(5, int(round(5 - v))))]


def rivet(s, x, y):
    s.put(x, y, RIVET_S[3])
    if s.has(x + 1, y + 1):
        s.put(x + 1, y + 1, RIVET_S[0])


# ============================================================================ Kan money
GLYPHS = [["k.k", ".k.", "kkk"], ["kkk", "k.k", "kkk"], [".k.", "kkk", "k.k"], ["kk.", ".kk", "k.k"]]


def coin_face(s, cx, cy, R_, m, hole=2, glyphs=True):
    """Refresh (soft style): a round holed coin. m is a dark-first soft ramp. A raised rim lit along its
    top-left and shaded at the bottom-right, a flat field one step down shaded softly across, a square hole
    with its far (lower-right) wall lit, four raised glyphs each with a crisp shadow pixel."""
    disc = ellipse_set(cx, cy, R_, R_)
    field = {p for p in disc if math.hypot(p[0] + 0.5 - cx - 0.5, p[1] + 0.5 - cy - 0.5) <= R_ - 1.6}
    rim = disc - field
    for (x, y) in rim:
        l = lit(x, y, cx, cy, R_)
        s.put(x, y, m[5] if l > 0.45 else m[4] if l > 0.0 else m[2] if l > -0.45 else m[1])
    R.soft_shade(s, field, m, 2, 3)
    for (x, y) in field:                                    # the field sinks under the rim: a thin inner shadow
        if (x - 1, y) in rim or (x, y - 1) in rim:
            s.put(x, y, m[1])
    hx0, hx1 = int(cx - hole + 0.5), int(cx + hole - 0.5)
    hy0, hy1 = int(cy - hole + 0.5), int(cy + hole - 0.5)
    for y in range(hy0 - 1, hy1 + 2):
        for x in range(hx0 - 1, hx1 + 2):
            if x in (hx0 - 1, hx1 + 1) or y in (hy0 - 1, hy1 + 1):
                s.put(x, y, m[4] if (x == hx1 + 1 or y == hy1 + 1) else m[1])
            else:
                s.put(x, y, None)
    if glyphs:
        for k, (gx, gy) in enumerate(((cx, cy - R_ * 0.56), (cx + R_ * 0.56, cy), (cx, cy + R_ * 0.56), (cx - R_ * 0.56, cy))):
            ox, oy = int(round(gx - 1)), int(round(gy - 1))
            g = {(i, j) for j, row in enumerate(GLYPHS[k]) for i, ch in enumerate(row) if ch == "k"}
            for (i, j) in g:
                if (i + 1, j + 1) not in g:
                    s.put(ox + i + 1, oy + j + 1, m[1])
            for (i, j) in g:
                s.put(ox + i, oy + j, m[4])
    return disc


def kan_coin():
    """Refresh (soft style): one Kan coin, copper, face-on (see coin_face)."""
    s = Sprite(32)
    coin_face(s, 15.5, 15.5, 11.5, COPPER_S, hole=2)
    R.finish_item(s, COPPER_S)
    return s


def kan_string():
    """Refresh (soft style): a string of Kan. Five holed copper coins threaded face-on on a red cord that
    sags between two knotted ends, each coin overlapping its neighbour (raised rim lit top-left, field a
    step down, the cord glinting through the square hole), a tassel hanging from the right-hand knot."""
    s = Sprite(32)
    cs, rd = COPPER_S, RED_S
    curve = bezier((3.0, 5.0), (15.5, 38.0), (28.0, 5.0), 400)
    for (x, y) in curve:
        s.put(round(x), round(y), rd[2])
        s.put(round(x), round(y) + 1, rd[1])
    Rr = 3.6
    arc = [0.0]
    for a, b in zip(curve, curve[1:]):
        arc.append(arc[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    half = arc[-1] / 2
    for k in (-2, 2, -1, 1, 0):
        i = min(range(len(arc)), key=lambda j: abs(arc[j] - (half + k * 7.4)))
        cx, cy = curve[i]
        cx, cy = round(cx * 2) / 2, round(cy * 2) / 2
        disc = ellipse_set(cx, cy, Rr, Rr)
        for (x, y) in disc:
            l = lit(x, y, cx, cy, Rr)
            if any((x + dx, y + dy) not in disc for dx, dy in N4):
                c = cs[5] if l > 0.3 else cs[4] if l > -0.25 else cs[2] if l > -0.65 else cs[1]
            else:
                c = cs[3] if l > -0.25 else cs[2]
            s.put(x, y, c)
        hx, hy = int(round(cx - 1)), int(round(cy - 1))
        for (x, y) in ((hx, hy), (hx + 1, hy), (hx, hy + 1), (hx + 1, hy + 1)):
            s.put(x, y, cs[0])
        s.put(hx + 1, hy + 1, rd[1])
        for (x, y) in ((hx + 2, hy), (hx + 2, hy + 1), (hx, hy + 2), (hx + 1, hy + 2)):
            s.put(x, y, cs[4])
    for (cx, cy) in ((3, 5), (28, 5)):
        for (x, y), c in (((cx, cy - 1), rd[4]), ((cx - 1, cy), rd[3]), ((cx, cy), rd[3]), ((cx + 1, cy), rd[2]),
                          ((cx, cy + 1), rd[1])):
            s.put(x, y, c)
    for (x, y) in line_pts(28, 2, 28, 0) + line_pts(3, 2, 3, 0):
        s.put(x, y, rd[2])
    for (x, y), c in (((29, 7), rd[3]), ((29, 8), rd[2]), ((30, 9), rd[3]), ((30, 10), rd[2]), ((29, 10), rd[3]),
                      ((31, 11), rd[2]), ((29, 11), rd[1]), ((30, 11), rd[3])):
        s.put(x, y, c)
    R.finish_item(s, cs, rd)
    return s


def kan_ingot():
    """Refresh (soft style): a boat-shaped sycee of Kan gold. Flared upturned ends lit on their lips, the
    hollow of the boat in shadow behind a round dome, the dome lit as a sphere in close gold shades and
    stamped with a square cartouche (a dark groove with a lit lip), a bright glint on the belly."""
    s = Sprite(32)
    g = GOLD_S
    hull = poly_set([(2, 13), (6, 16), (25, 16), (29, 13), (28, 18), (24, 24), (8, 24), (3, 18)])
    ears = poly_set([(2, 10), (6, 12), (9, 16), (3, 16)]) | poly_set([(29, 10), (25, 12), (22, 16), (28, 16)])
    dome = ellipse_set(15.5, 13.5, 6.5, 5.5)
    _soft(s, hull, g, 1, 3)
    _soft(s, ears, g, 2, 5)
    for x in range(7, 25):
        s.put(x, 16, g[0] if 9 <= x <= 22 else g[1])
    _ball(s, dome, g, 15.5, 13.5, 6.0, 1, 5)
    R.rim_light(s, dome, g)
    box = [(14, 11), (15, 11), (16, 11), (17, 11), (14, 12), (17, 12), (14, 13), (17, 13), (14, 14), (15, 14), (16, 14), (17, 14)]
    for (x, y) in box:
        s.put(x, y, g[1])
    for (x, y) in ((15, 15), (16, 15), (18, 12), (18, 13), (18, 14)):
        s.put(x, y, g[5])
    for x in range(9, 15):
        s.put(x, 19, g[4])
    R.finish_item(s, g)
    return s


# ============================================================================ Privaron tags
DIG = {
    "0": [".###.", "##.##", "##.##", "##.##", "##.##", "##.##", ".###."],
    "1": ["..##.", ".###.", "#.##.", "..##.", "..##.", "..##.", ".####"],
    "3": ["####.", "#..##", "...##", "..##.", "...##", "#..##", "####."],
    "5": ["#####", "##...", "####.", "...##", "...##", "#..##", "####."],
    "7": ["#####", "#..##", "...#.", "..##.", "..##.", ".##..", ".##.."],
}

TAG_EDGES = {
    "103": [(5, 7), (12, 5), (17, 6), (21, 4), (27, 6), (28, 13), (26, 17), (28, 22), (25, 26), (17, 25),
            (13, 28), (9, 25), (4, 24), (5, 17), (3, 12)],
    "105": [(4, 6), (10, 6), (13, 3), (16, 6), (27, 5), (28, 11), (25, 14), (29, 19), (27, 25), (20, 26),
            (8, 26), (4, 23), (6, 18), (3, 14)],
    "107": [(3, 8), (8, 4), (24, 5), (28, 9), (27, 16), (29, 21), (23, 27), (20, 24), (16, 27), (11, 25),
            (6, 27), (3, 20), (5, 15)],
}


def privaron_tag(num):
    """Refresh (soft style): the number tag of a Privaron Espada, a piece of bone with its number cut in
    black. The three are cut differently so they never read as one tag in three numbers:
    103 hangs from a red cord through a drilled hole; 105 is snapped in two, the pieces a pixel apart;
    107 carries its number in a sunken cartouche with a lit lower lip and has a notched tail.
    Bone in close shades lit from the top-left, the digits crisp."""
    s = Sprite(32)
    tg = TAG_S
    rd = RED_S
    shard = poly_set(TAG_EDGES[num])
    if num == "103":                                       # a neat rounded tag, not a shard
        shard = {(x, y) for x in range(4, 28) for y in range(8, 25)}
        shard -= {(4, 8), (5, 8), (4, 9), (27, 8), (26, 8), (27, 9), (4, 24), (5, 24), (4, 23), (27, 24), (26, 24), (27, 23)}
    R.soft_shade(s, shard, tg, 2, 4, curve=0.2)
    R.rim_light(s, shard, tg)
    R.shade_edge(s, shard, tg)
    if num == "107":
        for y in range(10, 21):
            for x in range(6, 26):
                if (x, y) in shard:
                    s.put(x, y, tg[2] if y < 19 else tg[3])
        for x in range(6, 26):
            s.put(x, 10, tg[1])
            s.put(x, 20, tg[5])
        for y in range(10, 21):
            s.put(6, y, tg[1])
            s.put(25, y, tg[5])
        for (x, y) in ((14, 26), (15, 26), (16, 26), (15, 25), (15, 27)):
            s.put(x, y, None)
    x0 = 16 - 9
    for k, d in enumerate(num):
        for j, row in enumerate(DIG[d]):
            for i, ch in enumerate(row):
                if ch == "#":
                    s.put(x0 + k * 6 + i, 12 + j, INK)
    for k, d in enumerate(num):                            # a lit lip under each stroke: cut into the bone
        for j, row in enumerate(DIG[d]):
            for i, ch in enumerate(row):
                p = (x0 + k * 6 + i, 13 + j)
                if ch == "#" and s.get(*p) not in (INK, None) and (j + 1 >= len(DIG[d]) or DIG[d][j + 1][i] != "#"):
                    s.put(*p, tg[5])
    if num == "103":                                       # drilled hole and the red cord loop above the tag
        for (x, y) in ((15, 10), (16, 10)):
            s.put(x, y, None)
        s.put(15, 11, tg[5])
        s.put(16, 11, tg[5])
        loop = [(15, 9), (14, 8), (13, 7), (12, 5), (12, 3), (13, 1), (15, 0), (16, 0), (18, 1), (19, 3), (19, 5),
                (18, 7), (17, 8), (16, 9)]
        for i in range(len(loop) - 1):
            for (x, y) in line_pts(*loop[i], *loop[i + 1]):
                if not s.has(x, y) or y >= 9:
                    s.put(x, y, rd[3] if x < 16 else rd[2])
    if num == "105":                                       # snapped in two, the right half slipped down
        def cut(x, y):
            return (x - 17) - (y - 15) * 0.55 + (1 if y % 4 < 2 else 0)
        whole = dict(s.px)
        s.px = {p: c for p, c in whole.items() if cut(*p) < -0.5}
        right = {(x + 2, y + 2): c for (x, y), c in whole.items() if cut(x, y) > 0.5}
        s.px.update(right)
        for (x, y) in right:                               # each half lit along its own broken edge
            if (x - 1, y) not in right and s.get(x, y) in tg:
                s.put(x, y, tg[5])
        for (x, y) in list(s.px):
            if (x, y) not in right and (x + 1, y) not in s.px and cut(x, y) > -2.5 and s.get(x, y) in tg:
                s.put(x, y, tg[1])
    R.finish_item(s, tg, rd)
    return s


DIG3 = {"3": ["##.", "..#", ".#.", "..#", "##."], "5": ["###", "#..", "##.", "..#", "##."],
        "7": ["###", "..#", ".#.", ".#.", ".#."]}


def exile_key():
    """Refresh (soft style): the Exile Key. The three Privaron number plates (103, 105, 107) fused into the
    bow of one bone key, each a chipped tablet in close bone shades showing its last digit in black with a
    lit lip under each stroke, cracked seams between them; a black collar; a bone shaft, shaded across,
    runs to the lower right and ends in a stepped bit."""
    s = Sprite(32)
    tg = TAG_S
    shaft = {(x, y) for x in range(32) for y in range(32) if -1 <= x - y <= 1 and 12 <= x <= 27}
    for (x, y) in shaft:
        s.put(x, y, tg[4] if x - y == -1 else tg[3] if x - y == 0 else tg[2])
    bit = {(x, y) for (x, y) in poly_set([(17, 24), (21, 20), (25, 24), (21, 28)]) if x - y < -1}
    R.soft_shade(s, bit, tg, 1, 3)
    for (x, y) in ((19, 25), (20, 26), (21, 27)):
        s.put(x, y, None)
    for (x, y) in ((18, 24), (19, 26), (20, 27)):
        if s.has(x, y):
            s.put(x, y, tg[1])
    for (x, y) in ((26, 27), (27, 27), (27, 26)):
        s.put(x, y, tg[2])
    col = R.ink(tg[0], keep=0.5)
    for (x, y) in ((12, 14), (13, 13), (14, 12), (13, 14), (14, 13), (15, 14), (14, 15)):
        s.put(x, y, col)
    s.put(13, 12, tg[5])
    plates = [("3", 1, 2, 9, 10), ("5", 10, 1, 9, 10), ("7", 2, 11, 9, 9)]
    for k, (d, px, py, w, h) in enumerate(plates):
        rect = {(x, y) for x in range(px, px + w) for y in range(py, py + h)}
        rect.discard([(px, py), (px + w - 1, py + h - 1), (px + w - 1, py), (px, py + h - 1)][k])
        R.soft_shade(s, rect, tg, 2 - (1 if k == 2 else 0), 4)
        R.rim_light(s, rect, tg)
        R.shade_edge(s, rect, tg)
        gx, gy = px + (w - 3) // 2, py + (h - 5) // 2
        for j, row in enumerate(DIG3[d]):
            for i, ch in enumerate(row):
                if ch == "#":
                    s.put(gx + i, gy + j, INK)
                    below = (gx + i, gy + j + 1)
                    if (j + 1 >= len(DIG3[d]) or DIG3[d][j + 1][i] != "#") and s.get(*below) not in (INK, None):
                        s.put(*below, tg[5])
    for (x, y) in ((10, 3), (10, 5), (10, 7), (9, 10), (8, 11), (6, 11), (4, 11), (11, 10), (11, 11)):
        s.put(x, y, tg[0])
    R.finish_item(s, tg)
    return s


# ============================================================================ mod soul pill
def mod_soul_pill():
    """Refresh (soft style): a Mod Soul pill in its dispenser cap. A squat lidded cup in close cool-white
    plastic shades with a lit lip and ribbed sides; the round green pill lit as a sphere in soft bands, a
    white skull face printed on it (eyes and nose in the pill's darkest green), a crisp glint."""
    s = Sprite(32)
    pl, gr = PLAST_S, PILL_S
    cup = poly_set([(8, 20), (23, 20), (22, 28), (9, 28)])
    _soft(s, cup, pl, 1, 3)
    lip = {(x, y) for x in range(7, 25) for y in (19, 20)}
    for (x, y) in lip:
        s.put(x, y, pl[5] if y == 19 else pl[3])
    for x in range(10, 22, 3):
        s.put(x, 23, pl[1])
        s.put(x, 24, pl[1])
        s.put(x + 1, 23, pl[4])
    pill = ellipse_set(15.5, 12.5, 8.6, 8.6)
    _ball(s, pill, gr, 15.5, 12.5, 8.6, 0, 4)
    face = ["..wwww..", ".wwwwww.", "wwwwwwww", "wkkwwkkw", "wkkwwkkw", "wwwkkwww", ".wwwwww.", "..wkwk.."]
    for j, row in enumerate(face):
        for i, ch in enumerate(row):
            if ch == "w":
                s.put(12 + i, 8 + j, C("f6f6ee") if (i + j) < 9 else C("d6ead2"))
            elif ch == "k":
                s.put(12 + i, 8 + j, gr[0])
    for (x, y) in ((10, 7), (11, 6), (10, 8)):
        s.put(x, y, gr[5])
    R.finish_item(s, pl, gr)
    return s


# ============================================================================ Ginto
def _tube(u0, u1, w, off, window):
    def f(u, v):
        vv = v - off
        if not (u0 <= u <= u1 and abs(vv) <= w):
            return None
        if u <= u0 + 2 or u >= u1 - 1:
            return SILVER[0] if vv < 0 else SILVER[2] if vv == 0 else SILVER[3]
        if u in (u0 + 3, u1 - 2):
            return SILVER[3]
        if abs(vv) == w:
            return SILVER[1] if vv < 0 else SILVER[3]
        return window(u, vv, w)
    return f


def _gtube(u0, u1, w, off, window):
    """One Ginto tube on the diagonal: silver end caps (a lit and a shaded band), a dark collar, the glass
    window filled by window(u, vv, w)."""
    sv = SILVER_S

    def f(u, v):
        vv = v - off
        if not (u0 <= u <= u1 and abs(vv) <= w):
            return None
        if u <= u0 + 2 or u >= u1 - 1:
            return sv[4] if vv < 0 else sv[3] if vv == 0 else sv[1]
        if u in (u0 + 3, u1 - 2):
            return sv[0]
        if abs(vv) == w:
            return sv[4] if vv < 0 else sv[1]
        return window(u, vv, w)
    return f


def ginto():
    """Refresh (soft style): two empty Ginto tubes. Silver caps, the glass windows a dull grey in close
    steps across (a lit streak on the upper side, a shaded lower side), nothing inside."""
    s = Sprite(32)
    gl = GLASS_S

    def empty(u, vv, w):
        if vv == -w + 1:
            return gl[3]
        if vv >= w - 1:
            return gl[0]
        return gl[2] if vv <= 0 else gl[1]
    paint_uv(s, _gtube(30, 50, 2, -8, empty))
    paint_uv(s, _gtube(12, 46, 3, 2, empty))
    R.finish_item(s, SILVER_S, gl)
    return s


def ginto_filled():
    """Refresh (soft style): the same two Ginto tubes filled with pale-blue Reishi liquid (a bright streak, a
    deeper lower side, a meniscus line at each cap), and the added sparkles of the charged liquid round
    them, so the filled tubes differ in outline as well as colour."""
    s = Sprite(32)
    lq = LIQ_S

    def full(u, vv, w):
        if u in (16, 34):
            return lq[4]                                   # meniscus by the cap
        if vv == -w + 1:
            return lq[4]
        if vv >= w - 1:
            return lq[0]
        return lq[3] if vv <= 0 else lq[2]
    paint_uv(s, _gtube(30, 50, 2, -8, full))
    paint_uv(s, _gtube(12, 46, 3, 2, full))
    R.finish_item(s, SILVER_S, lq)
    for (x, y, c, a) in ((5, 10, lq[4], lq[2]), (26, 23, lq[3], lq[1])):
        s.put(x, y, c)
        for dx, dy in N4:
            s.put(x + dx, y + dy, a)
    s.put(28, 3, lq[3])
    s.put(9, 27, lq[2])
    return s


# ============================================================================ Hierro icons
def _hshade(s, shape, base=1.8, cx=None, cy=None, r=None, spread=1.4):
    """Refresh (soft style): one Hierro plate in close soft shades from the top-left, with its lit edge and
    shaded edge. base (old art3 level, 0 = lightest) picks how bright the plate sits."""
    shape = set(shape)
    hi = max(2, min(5, int(round(6.0 - base))))
    lo = max(0, hi - 3)
    R.soft_shade(s, shape, HIERRO_S, lo, hi, curve=0.2)
    R.rim_light(s, shape, HIERRO_S)
    R.shade_edge(s, shape, HIERRO_S)


def hierro_helm():
    """Refresh (soft style): the Hierro helm. A rounded shell of hardened white Arrancar skin in close
    shades with a lit crown and a shaded jaw, a jagged mask-fragment crest across the top, a brow seam, a
    black visor slit with a nose bar, cheek seams and breathing slits, gold rivets."""
    s = Sprite(32)
    H = HIERRO_S
    dome = {p for p in ellipse_set(15.5, 14.0, 10.2, 10.4) if p[1] <= 20}
    face = poly_set([(6, 14), (25, 14), (24, 22), (20, 27), (11, 27), (7, 22)])
    shell = dome | face
    _hshade(s, shell, base=1.3)
    crest = poly_set([(11, 6), (13, 2), (15, 4), (17, 0), (19, 3), (22, 1), (21, 6), (16, 7)])
    _hshade(s, crest, base=0.5)
    for (x, y) in ((14, 5), (17, 3), (20, 4)):
        s.put(x, y, H[1])
    for x in range(7, 25):
        if (x, 13) in shell:
            s.put(x, 13, H[1])
            if (x, 12) in shell:
                s.put(x, 12, H[5])
    for x in range(8, 24):
        if x in (15, 16):
            continue
        s.put(x, 15, INK)
        s.put(x, 16, INK if 9 <= x <= 22 else H[1])
    s.put(15, 15, H[4])
    s.put(16, 16, H[2])
    for (x, y) in line_pts(10, 18, 12, 26):
        s.put(x, y, H[1])
    for (x, y) in line_pts(21, 18, 19, 26):
        s.put(x, y, H[0])
    for x in (14, 17):
        for y in (21, 22, 23):
            s.put(x, y, R.ink(H[0], keep=0.6))
    for y in range(7, 13):
        s.put(15, y, H[1] if y % 2 else H[3])
    for (x, y) in ((7, 13), (24, 13), (9, 24), (22, 24)):
        rivet(s, x, y)
    R.finish_item(s, H, RIVET_S)
    return s


def hierro_cuirass():
    """Refresh (soft style): the Hierro cuirass. A white breastplate in close soft shades with two layered
    pauldrons on each shoulder (each with its lit top edge and a shaded rim under it), pectoral seams (a
    dark groove, a lit lip), three abdominal lames, a small Hollow hole at the sternum with its far wall
    lit, gold rivets."""
    s = Sprite(32)
    H = HIERRO_S
    chest = poly_set([(9, 5), (13, 4), (18, 4), (22, 5), (23, 12), (22, 26), (9, 26), (8, 12)])
    chest -= {(x, y) for x in range(14, 18) for y in range(4, 7)}
    _hshade(s, chest, base=1.4)
    for side in (-1, 1):
        for k, (cy, ry) in enumerate(((8.5, 4.2), (11.5, 3.0))):
            cxp = 15.5 + side * (10.5 - k * 0.8)
            pl = {p for p in ellipse_set(cxp, cy, 5.2 - k * 0.6, ry) if p[1] <= cy + 1.5}
            _hshade(s, pl, base=0.8 + k * 0.6 + (0.6 if side > 0 else 0))
            for p in pl:
                if (p[0], p[1] + 1) not in pl:
                    s.put(*p, H[0])
    for y in range(7, 15):
        s.put(15, y, H[1])
        s.put(16, y, H[5] if y % 3 else H[4])
    for x in range(10, 22):
        if x in (15, 16):
            continue
        y = int(round(14 - abs(x - 15.5) * 0.35))
        s.put(x, y, H[0])
        s.put(x, y + 1, H[5])
    for y in (19, 22, 25):
        for x in range(9, 23):
            if (x, y) in chest:
                s.put(x, y, H[1])
                if (x, y + 1) in chest:
                    s.put(x, y + 1, H[5])
    hole = ellipse_set(15.5, 16.5, 1.9, 1.9)
    for p in hole:
        s.put(*p, None)
    for (x, y) in hole:
        for dx, dy in N8:
            q = (x + dx, y + dy)
            if q not in hole and s.has(*q):
                s.put(*q, H[1] if (dx < 0 or dy < 0) else H[5])
    for (x, y) in ((10, 18), (21, 18), (10, 24), (21, 24), (5, 7), (26, 7)):
        rivet(s, x, y)
    R.finish_item(s, H, RIVET_S)
    return s


def hierro_greaves():
    """Refresh (soft style): Hierro leggings. A black cloth waist under three white plated faulds and a
    gold-riveted sash; two legs of black cloth armoured with hardened white plates (thigh, a rounded knee
    cop, shin), each plate in close shades with its own lit and shaded edge, the cloth showing at the joints."""
    s = Sprite(32)
    for lx, off in ((7, 0.0), (17, 0.6)):
        leg = {(x, y) for x in range(lx, lx + 8) for y in range(8, 29)}
        for (x, y) in leg:
            s.put(x, y, _cl(2.0 + off + (1.2 if x == lx + 7 else 0) - (0.8 if x == lx else 0)))
        thigh = {(x, y) for x in range(lx, lx + 8) for y in range(9, 16)} - {(lx, 15), (lx + 7, 15)}
        _hshade(s, thigh, base=1.2 + off)
        knee = ellipse_set(lx + 3.5, 18.0, 3.6, 2.6)
        _hshade(s, knee, base=0.6 + off)
        shin = {(x, y) for x in range(lx + 1, lx + 7) for y in range(21, 28)} - {(lx + 1, 27), (lx + 6, 27)}
        _hshade(s, shin, base=1.4 + off)
        for x in range(lx + 1, lx + 7):
            s.put(x, 12, HIERRO_S[1])
            s.put(x, 13, HIERRO_S[4])
        rivet(s, lx + 3, 18)
        for x in range(lx, lx + 8):
            s.put(x, 28, _cl(4.0))
    waist = {(x, y) for x in range(7, 25) for y in range(3, 9)}
    _hshade(s, waist, base=1.2)
    for y in range(4, 9):
        for x in (12, 19):
            s.put(x, y, HIERRO_S[0])
            s.put(x + 1, y, HIERRO_S[5])
    for x in range(7, 25):
        s.put(x, 3, _cl(2.0 + (x % 4 == 0) * 0.8))
        s.put(x, 4, _cl(3.6))
    for x in (9, 15, 16, 22):
        rivet(s, x, 6)
    for y in range(9, 29):
        for x in (15, 16):
            s.put(x, y, None)
    R.finish_item(s, HIERRO_S, CLOTH_S, RIVET_S)
    return s


def hierro_sabatons():
    """Refresh (soft style): Hierro boots on the shared boot silhouette. Black cloth boots under hardened
    white plates (a shin plate with a gold rivet, two instep lames, a toe cap), each plate in close shades
    with a lit edge, black soles."""
    s = Sprite(32)
    for ox, oy, d in G.BOOT_PAIR:
        p = G.boot_parts(ox, oy)
        for (x, y) in p["all"]:
            s.put(x, y, _cl(2.2 + d))
        shin = {(x, y) for (x, y) in p["shaft"] if y - oy >= 1 and x - ox <= 8}
        _hshade(s, shin, base=1.0 + d)
        for (y0, y1, x0, x1) in ((8, 10, 2, 12), (11, 13, 2, 13)):
            _hshade(s, {(x, y) for (x, y) in p["foot"] if y0 <= y - oy <= y1 and x0 <= x - ox <= x1}, base=1.4 + d)
        _hshade(s, p["toe"] | {(x, y) for (x, y) in p["foot"] if x - ox >= 13}, base=0.8 + d)
        for x in range(ox + 2, ox + 9):
            s.put(x, oy, _cl(3.0 + d))
        rivet(s, ox + 4, oy + 3)
        rivet(s, ox + 7, oy + 9)
        for x in range(ox, ox + 18):
            s.put(x, oy + 14, _cl(4.4))
    R.finish_item(s, HIERRO_S, CLOTH_S, RIVET_S)
    return s


# ============================================================================ Hierro worn layers
FL = G.FACE_LVL


def set_hierro():
    main = Sprite(64, 32)
    H, U = HIERRO, CLOTH
    gold = RIVET[1]

    def head(f, x, y, fw, fh):
        if f == "bottom":
            return None
        if f == "front":
            if y == 4 and x in (1, 2, 5, 6):
                return INK                                 # visor slit
            if y == 4 and x in (0, 7):
                return gold                                # rivets at the temples
            if y == 3:
                return SEAM                                # brow seam
            if y == 6 and x in (3, 4):
                return C("3a3840")                         # breathing holes
            if x in (0, 7) and y >= 5:
                return T(H, 2.6)
            if y >= 5 and x in (1, 6):
                return SEAMD if y == 5 else T(H, 2.0)
            return T(H, 0.8 + 0.18 * y + (0.6 if x >= 5 else 0) - (0.4 if x in (3, 4) and y < 3 else 0))
        if f == "top":
            return T(H, 0.6 + (0.8 if x >= 5 else 0) + (0.6 if y >= 6 else 0))
        if y == 3:
            return SEAM
        if f in ("right", "left") and y == 5 and x == (5 if f == "right" else 2):
            return gold
        return T(H, 1.2 + FL[f] + 0.14 * y)
    G.paint(main, G.HEAD, head)

    def shell(f, x, y, fw, fh):
        # mask-fragment crest on the outer hat layer: a jagged ridge front to back, off centre
        if f == "top":
            if x == 4:
                return T(H, 0.4 + (0.8 if y % 3 == 2 else 0))
            if x == 5:
                return T(H, 2.6)
            return None
        if f == "front":
            if (x, y) in ((4, 0), (5, 0), (3, 0)):
                return T(H, 0.2 if x == 4 else 1.6)
            if (x, y) == (4, 1):
                return T(H, 2.4)
            return None
        if f == "back":
            if (x, y) in ((3, 0), (2, 0)):
                return T(H, 1.8)
            return None
        return None
    G.paint(main, G.HAT, shell)

    def body(f, x, y, fw, fh):
        if f == "bottom":
            return None
        if f == "top":
            return T(H, 0.8 + (0.6 if x >= 4 else 0))
        if f in ("front", "back"):
            if f == "front":
                if (x, y) in ((3, 5), (4, 5), (3, 6), (4, 6)):
                    return INK if (x, y) != (4, 6) else C("2a2830")     # Hollow hole
                if (x, y) in ((2, 5), (2, 6), (3, 4), (4, 4)):
                    return T(H, 3.6)
            if y <= 4:                                      # pectoral plates
                if x in (3, 4) and f == "front":
                    return SEAM if x == 3 else T(H, 1.4)
                if y == 4:
                    return SEAMD
                return T(H, 0.6 + 0.25 * y + (0.8 if x >= 5 else 0) + FL[f])
            if y in (7, 9):
                return SEAM                                 # lame seams
            if y == 10:
                return gold if x in (1, 6) else T(U, 2.4 + FL[f])     # belt with rivets
            if y == 11:
                return T(U, 3.2 + FL[f])
            if f == "back" and x in (3, 4):
                return SEAM if x == 3 else T(H, 1.8)
            return T(H, 1.2 + (0.6 if y in (6, 8) else 0) + (0.7 if x >= 5 else 0) + FL[f])
        if y in (4, 7, 9):
            return SEAM
        if y >= 10:
            return T(U, 2.6 + FL[f] + (y - 10))
        return T(H, 1.6 + FL[f] + 0.1 * y)
    G.paint(main, G.BODY, body)

    def arm(f, x, y, fw, fh):
        if f == "bottom" or y > 10:
            return None
        if f == "top":
            return T(H, 0.4 if x < 2 else 1.2)
        if y <= 4:                                          # two layered pauldron plates
            if y in (2, 4):
                return SEAMD
            if f == "right" and (x, y) == (1, 1):
                return gold
            return T(H, (0.4 if y in (0, 3) else 1.2) + FL[f])
        if y in (5, 6):
            return T(U, 2.4 + FL[f] + (0.8 if y == 6 else 0))
        if y == 7:
            return SEAM
        if f == "front" and (x, y) == (1, 9):
            return gold
        return T(H, 1.0 + 0.4 * (y - 8) + FL[f])          # vambrace
    G.paint(main, G.ARM, arm)

    def foot(f, x, y, fw, fh):
        if y < 7:
            return None
        if f == "bottom":
            return T(U, 3.4)
        if f == "top":
            return None
        if y == 7:
            return T(H, 0.6 + FL[f]) if not (f == "back" and x in (0, 3)) else None
        if y == 8:
            return SEAM
        if f == "front" and (x, y) == (1, 9):
            return gold
        if y == 11:
            return T(H, 1.0 + FL[f]) if f == "front" else T(U, 3.0 + FL[f])
        if y == 10 and f == "front":
            return SEAMD if x in (0, 3) else T(H, 0.8)
        return T(H, 1.2 + FL[f] + 0.3 * (y - 9))
    G.paint(main, G.LEG, foot)

    legs = Sprite(64, 32)

    def leg(f, x, y, fw, fh):
        if f == "bottom":
            return None
        if f == "top":
            return T(U, 3)
        cloth = T(U, 2.2 + FL[f] + 0.05 * y)
        if f in ("front", "right"):
            if y <= 3:                                      # thigh plate
                if f == "front" and x == 3 and y == 3:
                    return cloth
                if y == 0:
                    return T(H, 0.6 + FL[f])
                return T(H, 1.2 + 0.3 * y + FL[f] + (0.6 if x == 3 and f == "front" else 0))
            if y == 4:
                return SEAMD
            if 5 <= y <= 6:                                 # knee plate
                if f == "front":
                    return gold if (x, y) == (1, 5) else T(H, [0.6, 1.6][y - 5] + (0.6 if x == 3 else 0))
                return T(H, 1.4 + (y - 5) * 0.8 + FL[f]) if x >= 1 else cloth
            if y == 7:
                return T(U, 4.2)
            if 8 <= y <= 10:                                # shin plate (sabatons cover it when worn)
                return T(H, 1.2 + 0.4 * (y - 8) + FL[f] + (0.5 if x == 3 and f == "front" else 0))
            return cloth
        if y in (2, 6):
            return T(U, 3.6 + FL[f] * 0.5)
        if y == 11:
            return None
        return G.T(U, G.creases(x + 0.5, [2.0], 2.2 + FL[f]) if f == "back" else 2.2 + FL[f])
    G.paint(legs, G.LEG, leg)

    def waist(f, x, y, fw, fh):
        if f == "top" or y < 7:
            return None
        if f == "bottom":
            return T(U, 3)
        if y == 7:
            return T(U, 2.0 + FL[f]) if x % 4 else gold
        if f in ("front", "right", "left", "back"):          # faulds
            seg = x % 4
            if seg == 0 and f in ("front", "back"):
                return SEAM
            return T(H, 0.8 + 0.4 * (y - 8) + FL[f] + (1.0 if y == 11 else 0))
        return None
    G.paint(legs, G.BODY, waist)
    return main, legs


def _hierro_layers():
    main, legs = set_hierro()
    return main, legs


EXTRA = {
    "entity/equipment/humanoid/hierro.png": lambda: set_hierro()[0],
    "entity/equipment/humanoid_leggings/hierro.png": lambda: set_hierro()[1],
}

# ============================================================================ spawn eggs
# Motif letters: W white, w white shade, k black, S skin, s skin shade, g gold, K dark, h hair,
# r accent, G second colour. Up to 8 wide, drawn at x = 4.
MOTIFS = {
    "dordoni": ["W.......", "WWkkkk..", "kWkkkkk.", "kSSSSSk.", "SkSSSkS.", "SSSSSSS.", "SkkkkkS.", ".SSSSS.."],
    "cirucci": ["..gWWg..", "hhhhhhhh", "hhSSSShh", "hSkSSkSh", "hSSSSSSh", "h.SssS.h", "h......h", "hh....hh"],
    "gantenbainne": [".hhhhhh.", "hhhhhhhh", "hhhhhhhh", "hSSSSSSh", "WWWgWWWW", "WWgggWWW", "SSSSSSSS", ".SkkkS.."],
    "bawabawa": [".k....k.", "........", "rkkkkkkr", "kWkWkWkW", "kkkkkkkk", ".rkkkkr."],
    "chispa": ["..WWWW..", ".WWkWWw.", "WWWWkWWw", "WkkWWkkw", ".WWWWWw.", "..kWkW.."],
    "caparazon": ["...W....", "...WW...", "..WWW...", ".WWWWWw.", "WkWWWkWw", "WWWWWWWw", ".WkWkWw."],
    "pinto": [".WWWWw.", "WkWWkWw", "WWWWWWw", ".kWkWk."],
    "survivor": [".hhhhhh.", "WWWWWWWW", "hSSSSSSh", "SWWSSkSS", "SSSSSSSS", ".SsssS..", ".SSSSS.."],
    "merchant": ["...hh...", "..hhhh..", ".hhhhhh.", "hhhhhhhh", "GGGGGGGG", ".SkSSkS.", ".SSSSSS.", "..SssS.."],
}

# id: (body, spot, motif, hair, accent, second, extra spots)
EGGS = {
    "privaron_dordoni": ("e4e0d6", "2a2a30", "dordoni", "1a1418", "ffffff", "ffffff", ()),
    "privaron_cirucci": ("ece8f0", "8a4ac0", "cirucci", "7a3ab0", "ffffff", "ffffff", ()),
    "privaron_gantenbainne": ("e4e0d6", "e07020", "gantenbainne", "e8701c", "ffffff", "ffffff", ()),
    "bawabawa": ("d8cfc0", "a89a88", "bawabawa", "121014", "d86a6a", "ffffff", ()),
    "exile_chispa": ("4a9a3c", "2a5a24", "chispa", "121014", "ffffff", "ffffff", ()),
    "exile_caparazon": ("3e3448", "7a6a8e", "caparazon", "121014", "ffffff", "ffffff", ()),
    "exile_pinto": ("e8c030", "7a4a10", "pinto", "121014", "ffffff", "ffffff",
                    ((4, 10), (11, 11), (7, 13), (5, 7), (11, 6), (8, 11))),
    "expedition_survivor": ("1c1c22", "44444e", "survivor", "2e2620", "ffffff", "ffffff", ()),
    "rukongai_merchant": ("7a5a3a", "5a4028", "merchant", "e0c070", "ffffff", "9a7838", ()),
}


def _in_egg(x, y):
    return 1 <= y <= 14 and abs(x + 0.5 - 8) <= eggs.EGG_HW[y - 1] - 0.5


def egg5(body, spot, motif, hair, accent, second, extra):
    s = eggs.egg(body, spot, "none", "ffffff")
    base = C(body)
    for p in extra:
        if _in_egg(*p):
            s.put(*p, C(spot))
    pal = {"W": C("f6f4ee"), "w": C("c4bfb4"), "k": C("121014"), "S": C("e8b890"), "s": C("c08c68"),
           "g": C("e8c040"), "K": C("26262c"), "h": C(hair), "r": C(accent), "G": C(second)}
    if motif == "gantenbainne":
        pal["S"], pal["s"] = C("a06a44"), C("7a4c30")
    rows = MOTIFS[motif]
    oy = 3 if len(rows) >= 7 else 4
    ox = 4 + (8 - len(rows[0])) // 2
    m = Sprite(16)
    m.stamp(rows, pal, ox, oy)
    mp = {p: c for p, c in m.px.items() if _in_egg(*p)}
    lum = sum(base[:3]) / 3
    ring = darken(base, 0.55) if lum > 60 else mix(base, C("9a9aaa"), 0.45)
    for (x, y) in mp:
        for dx, dy in N4:
            q = (x + dx, y + dy)
            if q not in mp and _in_egg(*q):
                s.put(*q, ring)
    for p, c in mp.items():
        s.put(*p, c)
    return s


def chispa_egg():
    """Chispa: a green robe egg; the child's face looks out from it: a cracked bone skull-cap with a horn
    nub and a chip broken off over one eye, scruffy sand hair at the sides, huge green-gold eyes, a grin."""
    s = eggs.egg("4e7a3a", "2c4c1e", "none", "ffffff")
    rows = [
        "....W.....",
        "..wWWWWw..",
        ".hWWWkWWh.",
        "hhWwWWwWhh",
        "hSkkSSkkSh",
        "hSkgSSkgSh",
        ".SSSssSSS.",
        "..SkWkWS..",
        "...SSSS...",
    ]
    pal = {"W": C("efebe0"), "w": C("c8bfa8"), "k": C("121014"), "S": C("e8c8a6"), "s": C("c8906a"),
           "g": C("8ac04a"), "h": C("c8a46a")}
    m = Sprite(16)
    m.stamp(rows, pal, 3, 2)
    for (x, y), c in m.px.items():
        if _in_egg(x, y):
            s.put(x, y, c)
    return s


EGG_DRAW = {"exile_chispa": chispa_egg}     # eggs drawn whole instead of from a motif


ITEMS = {
    "kan_coin": kan_coin, "kan_string": kan_string, "kan_ingot": kan_ingot,
    "privaron_number_103": lambda: privaron_tag("103"),
    "privaron_number_105": lambda: privaron_tag("105"),
    "privaron_number_107": lambda: privaron_tag("107"),
    "exile_key": exile_key, "mod_soul_pill": mod_soul_pill,
    "ginto": ginto, "ginto_filled": ginto_filled,
    "hierro_helm": hierro_helm, "hierro_cuirass": hierro_cuirass,
    "hierro_greaves": hierro_greaves, "hierro_sabatons": hierro_sabatons,
}


# ============================================================================ preview
def preview(out):
    GREY = (139, 139, 139, 255)
    names = list(ITEMS) + [e + "_spawn_egg" for e in EGGS]
    cols, cell, lab, pad = 8, 256, 14, 6
    rows = (len(names) + cols - 1) // cols
    grid_h = rows * (cell + lab + pad) + pad
    cw, ch = 230, 360
    W = cols * (cell + pad) + pad
    sheet = Image.new("RGBA", (W, grid_h + ch + 40), GREY)
    d = ImageDraw.Draw(sheet)
    for k, n in enumerate(names):
        x = pad + (k % cols) * (cell + pad)
        y = pad + (k // cols) * (cell + lab + pad)
        d.text((x, y), n, fill=(0, 0, 0, 255))
        im = Image.open(os.path.join(ITEM_DIR, n + ".png")).convert("RGBA")
        f = cell // im.width
        sheet.alpha_composite(im.resize((im.width * f, im.height * f), Image.NEAREST), (x, y + lab))
    skin = G.mannequin_skin()
    main = Image.open(os.path.join(TEX, "entity/equipment/humanoid/hierro.png")).convert("RGBA")
    legs = Image.open(os.path.join(TEX, "entity/equipment/humanoid_leggings/hierro.png")).convert("RGBA")
    slots = ("head", "chest", "legs", "feet")
    y0 = grid_h + 20
    d.text((pad, y0 - 16), "hierro on a test player (front, 3/4 right, 3/4 left, back, legs only) + layers", fill=(0, 0, 0, 255))
    x = pad
    for yaw, lo in ((0, False), (-40, False), (40, False), (200, False), (-60, True)):
        sheet.alpha_composite(G.render(G._parts(skin, main, legs, slots, legs_only=lo), yaw), (x, y0))
        x += cw
    for i, L in enumerate((main, legs)):
        box = Image.new("RGBA", (64, 32), (96, 98, 106, 255))
        box.alpha_composite(L)
        sheet.alpha_composite(box.resize((320, 160), Image.NEAREST), (x + 10, y0 + i * 170))
    for k, yaw in enumerate((0, 38, 215)):
        im = G.render(G._parts(skin, main, legs, slots), yaw, scale=2.2, size=(48, 86))
        sheet.alpha_composite(im, (x + 340 + (k % 2) * 54, y0 + (k // 2) * 92))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sheet.save(out)


def main():
    save_module(sys.modules[__name__])
    for mob, args in EGGS.items():
        spr = EGG_DRAW[mob]() if mob in EGG_DRAW else egg5(*args)
        spr.save(os.path.join(ITEM_DIR, mob + "_spawn_egg.png"))
    preview(os.path.join(PREVIEW_DIR, "items_batch5.png"))


if __name__ == "__main__":
    main()
