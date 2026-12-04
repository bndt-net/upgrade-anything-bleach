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


def put_shape(s, shape, c):
    for p in shape:
        s.put(*p, c)


def rivet(s, x, y):
    s.put(x, y, RIVET[1])
    if s.has(x + 1, y + 1):
        s.put(x + 1, y + 1, RIVET[3])


# ============================================================================ Kan money
GLYPHS = [["k.k", ".k.", "kkk"], ["kkk", "k.k", "kkk"], [".k.", "kkk", "k.k"], ["kk.", ".kk", "k.k"]]


def coin_face(s, cx, cy, R, m, hole=2, glyphs=True):
    """Round coin: raised rim, flat field, square hole with a raised border, four raised glyphs."""
    disc = ellipse_set(cx, cy, R, R)
    for (x, y) in disc:
        r = math.hypot(x - cx, y - cy)
        l = lit(x, y, cx, cy, R)
        if r > R - 1.5:
            s.put(x, y, T(m, 1.6 - l * 1.6))
        else:
            s.put(x, y, T(m, 2.4 - l * 0.8))
    hx0, hx1 = int(cx - hole + 0.5), int(cx + hole - 0.5)
    hy0, hy1 = int(cy - hole + 0.5), int(cy + hole - 0.5)
    for y in range(hy0 - 1, hy1 + 2):
        for x in range(hx0 - 1, hx1 + 2):
            edge = x in (hx0 - 1, hx1 + 1) or y in (hy0 - 1, hy1 + 1)
            if edge:
                s.put(x, y, m[1] if (x == hx0 - 1 or y == hy0 - 1) else m[3])
            else:
                s.put(x, y, None)
    # inner shadow on the lit (top-left) walls of the hole
    for x in range(hx0, hx1 + 1):
        pass
    if glyphs:
        for k, (gx, gy) in enumerate(((cx, cy - R * 0.56), (cx + R * 0.56, cy), (cx, cy + R * 0.56), (cx - R * 0.56, cy))):
            ox, oy = int(round(gx - 1)), int(round(gy - 1))
            g = {(i, j) for j, row in enumerate(GLYPHS[k]) for i, ch in enumerate(row) if ch == "k"}
            for (i, j) in g:
                if (i + 1, j + 1) not in g:
                    s.put(ox + i + 1, oy + j + 1, m[4])
            for (i, j) in g:
                s.put(ox + i, oy + j, m[0] if lit(ox + i, oy + j, cx, cy, R) > -0.3 else m[1])
    return disc


def kan_coin():
    s = Sprite(32)
    coin_face(s, 15.5, 15.5, 11.5, COPPER, hole=2)
    s.outline(OUT)
    return s


def kan_string():
    """A string of Kan: five holed coins threaded face-on on a red cord that sags between two knotted ends,
    each coin overlapping its neighbour, a tassel hanging from the right-hand knot."""
    s = Sprite(32)
    curve = bezier((3.0, 5.0), (15.5, 38.0), (28.0, 5.0), 400)
    for (x, y) in curve:                                 # the cord, mostly hidden behind the coins
        s.put(round(x), round(y), RED[2])
        s.put(round(x), round(y) + 1, RED[3])
    R = 3.6
    arc = [0.0]
    for a, b in zip(curve, curve[1:]):
        arc.append(arc[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    half = arc[-1] / 2
    for k in (-2, 2, -1, 1, 0):                          # outer coins first, the middle one in front
        i = min(range(len(arc)), key=lambda j: abs(arc[j] - (half + k * 7.4)))
        cx, cy = curve[i]
        cx, cy = round(cx * 2) / 2, round(cy * 2) / 2
        disc = ellipse_set(cx, cy, R, R)
        for (x, y) in disc:
            l = lit(x, y, cx, cy, R)
            edge = any((x + dx, y + dy) not in disc for dx, dy in N4)
            if edge:                                     # raised rim: lit top-left, dark bottom-right
                c = COPPER[0] if l > 0.3 else COPPER[1] if l > -0.25 else COPPER[3] if l > -0.65 else COPPER[4]
            else:                                        # flat field, a step darker than the rim
                c = COPPER[2] if l > -0.25 else COPPER[3]
            s.put(x, y, c)
        hx, hy = int(round(cx - 1)), int(round(cy - 1))  # 2x2 square hole with the cord running through it
        for (x, y) in ((hx, hy), (hx + 1, hy), (hx, hy + 1), (hx + 1, hy + 1)):
            s.put(x, y, COPPER[5])
        s.put(hx + 1, hy + 1, RED[3])                    # a glint of the cord through the hole
        for (x, y) in ((hx + 2, hy), (hx + 2, hy + 1), (hx, hy + 2), (hx + 1, hy + 2)):
            s.put(x, y, COPPER[1])                       # lit lower-right lip of the hole
    for (cx, cy) in ((3, 5), (28, 5)):                   # knots at both ends
        for (x, y), c in (((cx, cy - 1), RED[0]), ((cx - 1, cy), RED[1]), ((cx, cy), RED[1]), ((cx + 1, cy), RED[2]),
                          ((cx, cy + 1), RED[3])):
            s.put(x, y, c)
    for (x, y) in line_pts(28, 2, 28, 0) + line_pts(3, 2, 3, 0):
        s.put(x, y, RED[2])                              # the loop ends rising out of the knots
    for (x, y), c in (((29, 7), RED[1]), ((29, 8), RED[2]), ((30, 9), RED[1]), ((30, 10), RED[2]), ((29, 10), RED[1]),
                      ((31, 11), RED[2]), ((29, 11), RED[3]), ((30, 11), RED[1])):
        s.put(x, y, c)                                   # tassel
    s.outline(OUT)
    return s


def kan_ingot():
    """Boat-shaped sycee: flared upturned ends, a round dome in the middle stamped with a mark."""
    s = Sprite(32)
    hull = poly_set([(2, 13), (6, 16), (25, 16), (29, 13), (28, 18), (24, 24), (8, 24), (3, 18)])
    ears = poly_set([(2, 10), (6, 12), (9, 16), (3, 16)]) | poly_set([(29, 10), (25, 12), (22, 16), (28, 16)])
    dome = ellipse_set(15.5, 13.5, 6.5, 5.5)
    shade_set(s, hull, GOLD, base=2.6, cx=14, cy=17, r=8)
    shade_set(s, ears, GOLD, base=1.4, cx=15.5, cy=11, r=10)
    # the hollow of the boat, seen behind the dome
    for x in range(7, 25):
        s.put(x, 16, GOLD[4] if 9 <= x <= 22 else GOLD[3])
    shade_set(s, dome, GOLD, base=1.8, cx=15.5, cy=13.5, r=5.5)
    # stamped mark (a square cartouche with a cross stroke)
    for (x, y) in [(14, 11), (15, 11), (16, 11), (17, 11), (14, 12), (17, 12), (14, 13), (17, 13),
                   (14, 14), (15, 14), (16, 14), (17, 14)]:
        s.put(x, y, GOLD[4])
    s.put(15, 12, GOLD[3])
    s.put(16, 13, GOLD[3])
    for (x, y) in [(15, 15), (16, 15), (18, 12), (18, 13), (18, 14)]:
        s.put(x, y, GOLD[1])
    # sheen on the hull belly and the flared lips
    for x in range(9, 15):
        s.put(x, 19, GOLD[1])
    s.put(3, 11, GOLD[0])
    s.put(4, 11, GOLD[0])
    s.put(26, 11, GOLD[1])
    s.outline(C("2a1a06"))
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
    s = Sprite(32)
    shard = poly_set(TAG_EDGES[num])
    shade_set(s, shard, TAG, base=1.6, spread=1.2)
    for (x, y) in shard:
        if hval(x, y, int(num)) > 0.93 and s.get(x, y) in (TAG[1], TAG[2]):
            s.put(x, y, TAG[3])
    # number, black, with a lit edge so it reads as cut/printed into bone
    x0 = 16 - 9
    for k, d in enumerate(num):
        for j, row in enumerate(DIG[d]):
            for i, ch in enumerate(row):
                if ch == "#":
                    s.put(x0 + k * 6 + i, 12 + j, INK)
    # cracks running in from the broken edge
    cracks = {"103": [(25, 17), (24, 18), (23, 18), (22, 19)], "105": [(13, 5), (13, 6), (12, 7), (12, 8)],
              "107": [(20, 23), (19, 22), (18, 22), (17, 21)]}[num]
    for (x, y) in cracks:
        if (x, y) in shard:
            s.put(x, y, TAG[4])
    # cord hole
    s.put(7, 9, C("3a3028"))
    s.put(8, 9, TAG[4])
    s.outline(C("2a2420"))
    return s


DIG3 = {"3": ["##.", "..#", ".#.", "..#", "##."], "5": ["###", "#..", "##.", "..#", "##."],
        "7": ["###", "..#", ".#.", ".#.", ".#."]}


def exile_key():
    """The Exile Key: the three Privaron number plates (103, 105, 107) fused into the bow of one bone key,
    each still showing its last digit in black, cracked seams where they join; a bone shaft runs down to
    the lower right and ends in a stepped bit."""
    s = Sprite(32)
    # the shaft and bit first, so the plates lie over its top end
    shaft = {(x, y) for x in range(32) for y in range(32) if -1 <= x - y <= 1 and 12 <= x <= 27}
    shade_set(s, shaft, TAG, base=1.6, cx=20, cy=20, r=6)
    bit = {(x, y) for (x, y) in poly_set([(17, 24), (21, 20), (25, 24), (21, 28)]) if x - y < -1}
    shade_set(s, bit, TAG, base=2.0, cx=20, cy=25, r=3)
    for (x, y) in ((19, 25), (20, 26), (21, 27)):      # the notch cut in the bit
        s.put(x, y, None)
    for (x, y) in ((18, 24), (19, 26), (20, 27)):
        if s.has(x, y):
            s.put(x, y, TAG[4])
    for (x, y) in ((26, 27), (27, 27), (27, 26)):      # tip
        s.put(x, y, TAG[3])
    # collar where the shaft leaves the bow: a black band like the plates' ink
    for (x, y) in ((12, 14), (13, 13), (14, 12), (13, 14), (14, 13), (15, 14), (14, 15)):
        s.put(x, y, C("2a2622"))
    s.put(13, 12, TAG[0])
    # the three plates, each a broken bone tablet with one big digit
    plates = [("3", 1, 2, 9, 10), ("5", 10, 1, 9, 10), ("7", 2, 11, 9, 9)]
    for k, (d, px, py, w, h) in enumerate(plates):
        rect = {(x, y) for x in range(px, px + w) for y in range(py, py + h)}
        chip = [(px, py), (px + w - 1, py + h - 1), (px + w - 1, py), (px, py + h - 1)][k]
        rect.discard(chip)                              # one chipped corner each
        shade_set(s, rect, TAG, base=1.5 + 0.3 * k, spread=1.2)
        gx, gy = px + (w - 3) // 2, py + (h - 5) // 2
        for j, row in enumerate(DIG3[d]):
            for i, ch in enumerate(row):
                if ch == "#":
                    s.put(gx + i, gy + j, INK)
                    if not (i + 1 < 3 and row[i + 1] == "#") and s.get(gx + i + 1, gy + j) not in (INK, None):
                        s.put(gx + i + 1, gy + j, TAG[3])   # engraved: shadow to the right of each stroke
    # cracked seams where the plates fuse
    for (x, y) in ((10, 3), (10, 5), (10, 7), (9, 10), (8, 11), (6, 11), (4, 11), (11, 10), (11, 11)):
        s.put(x, y, TAG[4])
    s.outline(C("2a2420"))
    return s


# ============================================================================ mod soul pill
def mod_soul_pill():
    s = Sprite(32)
    # dispenser cap under the pill: a squat lidded cup
    cup = poly_set([(8, 20), (23, 20), (22, 28), (9, 28)])
    shade_set(s, cup, PLAST, base=2.0, cx=15, cy=23, r=6)
    lip = {(x, y) for x in range(7, 25) for y in (19, 20)}
    shade_set(s, lip, PLAST, base=1.0, cx=15, cy=19, r=8)
    for x in range(10, 22, 3):
        s.put(x, 24, PLAST[4])
        s.put(x, 25, PLAST[4])
    for x in range(12, 20):
        s.put(x, 28, PLAST[4])
    # the pill, round candy, sitting in the cap
    sphere(s, 15.5, 12.5, 8.6, list(reversed(PILL[:5])))
    # white skull face mark
    face = ["..wwww..", ".wwwwww.", "wwwwwwww", "wkkwwkkw", "wkkwwkkw", "wwwkkwww", ".wwwwww.", "..wkwk.."]
    for j, row in enumerate(face):
        for i, ch in enumerate(row):
            if ch == "w":
                s.put(12 + i, 8 + j, C("fbfbf4") if (i + j) < 9 else C("dcefd8"))
            elif ch == "k":
                s.put(12 + i, 8 + j, PILL[5])
    s.put(10, 7, PILL[0])
    s.put(11, 6, PILL[0])
    s.put(10, 8, PILL[1])
    s.outline(OUT)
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


def ginto():
    """Empty: the glass windows are dull grey, only a thin glint and a dry dark line inside."""
    s = Sprite(32)

    def empty(u, vv, w):
        if vv == -w + 1:
            return GLASS[0] if u % 7 in (1, 2) else GLASS[1]
        if vv >= w - 1:
            return GLASS[3]
        return GLASS[2] if (u + vv) % 9 else GLASS[1]
    G1 = _tube(30, 50, 2, -8, empty)
    G2 = _tube(12, 46, 3, 2, empty)
    paint_uv(s, G1)
    paint_uv(s, G2)
    s.outline(C("1a2230"))
    return s


def ginto_filled():
    """Filled: the same tubes with a bright pale-blue liquid core and a faint glow."""
    s = Sprite(32)

    def full(u, vv, w):
        if vv == -w + 1:
            return LIQ[0] if u % 5 else LIQ[1]
        if vv >= w - 1:
            return LIQ[4]
        return LIQ[2] if vv <= 0 else LIQ[3]
    paint_uv(s, _tube(30, 50, 2, -8, full))
    paint_uv(s, _tube(12, 46, 3, 2, full))
    s.outline(C("1a2a3e"))
    s.outline(C("9adcff", 90))
    return s


# ============================================================================ Hierro icons
def _hshade(s, shape, base=1.8, cx=None, cy=None, r=None, spread=1.4):
    shade_set(s, shape, HIERRO, base=base, cx=cx, cy=cy, r=r, spread=spread)


def hierro_helm():
    s = Sprite(32)
    dome = {p for p in ellipse_set(15.5, 14.0, 10.2, 10.4) if p[1] <= 20}
    face = poly_set([(6, 14), (25, 14), (24, 22), (20, 27), (11, 27), (7, 22)])
    shell = dome | face
    _hshade(s, shell, base=1.8, cx=15.5, cy=15, r=10)
    # mask-fragment crest: jagged bone ridge across the crown, leaning right
    crest = poly_set([(11, 6), (13, 2), (15, 4), (17, 0), (19, 3), (22, 1), (21, 6), (16, 7)])
    _hshade(s, crest, base=1.0, cx=17, cy=3, r=4)
    for (x, y) in [(14, 5), (17, 3), (20, 4)]:
        s.put(x, y, HIERRO[4])
    # brow seam and visor slit with a nose bar
    for x in range(7, 25):
        if (x, 13) in shell:
            s.put(x, 13, SEAM)
    for x in range(8, 24):
        if x in (15, 16):
            continue
        s.put(x, 15, INK)
        s.put(x, 16, INK if 9 <= x <= 22 else HIERRO[4])
    s.put(15, 15, HIERRO[1])
    s.put(16, 16, HIERRO[3])
    # cheek seams and breathing slits
    for (x, y) in line_pts(10, 18, 12, 26):
        s.put(x, y, SEAM)
    for (x, y) in line_pts(21, 18, 19, 26):
        s.put(x, y, SEAMD)
    for x in (14, 17):
        for y in (21, 22, 23):
            s.put(x, y, C("3a3840"))
    # crown seam
    for y in range(7, 13):
        s.put(15, y, SEAM if y % 2 else HIERRO[2])
    for (x, y) in [(7, 13), (24, 13), (9, 24), (22, 24)]:
        rivet(s, x, y)
    s.outline(C("2a2830"))
    return s


def hierro_cuirass():
    s = Sprite(32)
    chest = poly_set([(9, 5), (13, 4), (18, 4), (22, 5), (23, 12), (22, 26), (9, 26), (8, 12)])
    chest -= {(x, y) for x in range(14, 18) for y in range(4, 7)}
    _hshade(s, chest, base=1.9, cx=15.5, cy=13, r=9)
    for side in (-1, 1):
        for k, (cy, ry) in enumerate(((8.5, 4.2), (11.5, 3.0))):
            cxp = 15.5 + side * (10.5 - k * 0.8)
            pl = ellipse_set(cxp, cy, 5.2 - k * 0.6, ry)
            pl = {p for p in pl if p[1] <= cy + 1.5}
            _hshade(s, pl, base=1.4 + k * 0.6 + (0.5 if side > 0 else 0), cx=cxp, cy=cy, r=4)
            for p in pl:
                if (p[0], p[1] + 1) not in pl:
                    s.put(*p, HIERRO[4])
    # pectoral seams: centre line and curved lower edges
    for y in range(7, 15):
        s.put(15, y, SEAM)
        s.put(16, y, HIERRO[1] if y % 3 else HIERRO[2])
    for x in range(10, 22):
        if x in (15, 16):
            continue
        y = int(round(14 - abs(x - 15.5) * 0.35))
        s.put(x, y, SEAMD)
        s.put(x, y + 1, HIERRO[1])
    # abdominal lames
    for y in (19, 22, 25):
        for x in range(9, 23):
            if (x, y) in chest:
                s.put(x, y, SEAM)
                if (x, y + 1) in chest:
                    s.put(x, y + 1, HIERRO[1])
    # small Hollow hole at the sternum
    hole = ellipse_set(15.5, 16.5, 1.9, 1.9)
    for p in hole:
        s.put(*p, None)
    for (x, y) in hole:
        for dx, dy in N8:
            q = (x + dx, y + dy)
            if q not in hole and s.has(*q):
                s.put(*q, HIERRO[4] if (dx < 0 or dy < 0) else HIERRO[0])
    for (x, y) in [(10, 18), (21, 18), (10, 24), (21, 24), (5, 7), (26, 7)]:
        rivet(s, x, y)
    s.outline(C("2a2830"))
    return s


def hierro_greaves():
    """Hierro leggings: a black cloth waist with white plated faulds and a gold-riveted belt, two legs of
    black cloth armoured with hardened white plates (thigh, a rounded knee cop, shin), seams between."""
    s = Sprite(32)
    for lx, off in ((7, 0.0), (17, 0.6)):
        leg = {(x, y) for x in range(lx, lx + 8) for y in range(8, 29)}
        for (x, y) in leg:                              # cloth underneath, visible at the edges and joints
            s.put(x, y, T(CLOTH, 2.0 + off + (1.2 if x == lx + 7 else 0) - (0.8 if x == lx else 0)))
        thigh = {(x, y) for x in range(lx, lx + 8) for y in range(9, 16)} - {(lx, 15), (lx + 7, 15)}
        _hshade(s, thigh, base=1.4 + off, spread=1.3)
        knee = ellipse_set(lx + 3.5, 18.0, 3.6, 2.6)
        _hshade(s, knee, base=1.0 + off, spread=1.4)
        shin = {(x, y) for x in range(lx + 1, lx + 7) for y in range(21, 28)} - {(lx + 1, 27), (lx + 6, 27)}
        _hshade(s, shin, base=1.6 + off, spread=1.3)
        for x in range(lx + 1, lx + 7):
            s.put(x, 12, SEAM)                          # a seam across the thigh plate
        rivet(s, lx + 3, 18)
        for x in range(lx, lx + 8):
            s.put(x, 28, T(CLOTH, 4.0))                 # cuff
    waist = {(x, y) for x in range(7, 25) for y in range(3, 9)}
    _hshade(s, waist, base=1.6, spread=1.0)             # faulds: three plates across the hips
    for y in range(4, 9):
        for x in (12, 19):
            s.put(x, y, SEAMD)
    for x in range(7, 25):
        s.put(x, 3, T(CLOTH, 2.6 + (x % 2) * 0.6))     # black sash over the top
        s.put(x, 4, T(CLOTH, 3.6))
    for x in (9, 15, 16, 22):
        rivet(s, x, 6)
    for y in range(9, 29):                               # the gap between the legs
        for x in (15, 16):
            s.put(x, y, None)
    s.outline(C("1a1820"))
    return s


def hierro_sabatons():
    """Hierro boots on the shared boot silhouette: black cloth boots under white hardened plates (a shin
    plate with a gold rivet, two instep lames, a toe cap), black soles."""
    s = Sprite(32)
    for ox, oy, d in G.BOOT_PAIR:
        p = G.boot_parts(ox, oy)
        for (x, y) in p["all"]:
            s.put(x, y, T(CLOTH, 2.2 + d))
        shin = {(x, y) for (x, y) in p["shaft"] if y - oy >= 1 and x - ox <= 8}
        _hshade(s, shin, base=1.4 + d, spread=1.2)
        for (y0, y1, x0, x1) in ((8, 10, 2, 12), (11, 13, 2, 13)):
            _hshade(s, {(x, y) for (x, y) in p["foot"] if y0 <= y - oy <= y1 and x0 <= x - ox <= x1},
                    base=1.6 + d, spread=1.0)
        _hshade(s, p["toe"] | {(x, y) for (x, y) in p["foot"] if x - ox >= 13}, base=1.0 + d, spread=1.0)
        for x in range(ox + 2, ox + 9):
            s.put(x, oy, T(CLOTH, 3.0 + d))             # cloth cuff above the plate
        rivet(s, ox + 4, oy + 3)
        rivet(s, ox + 7, oy + 9)
        for x in range(ox, ox + 18):
            s.put(x, oy + 14, T(CLOTH, 4.4))
    s.outline(C("1a1820"))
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
