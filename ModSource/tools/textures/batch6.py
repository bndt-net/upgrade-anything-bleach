"""Batch 6 (Design/Expansion.md section 23): the tea set, the four ores and their goods, the Hollow bait
variants, the sewing kit and the Caja Negacion.

    python ModSource/tools/textures/batch6.py          -> textures + tools/preview/items_batch6.png

Items are 32x32 icons (art3 conventions: top-left light, dark 1px outline, no anti-aliasing).
Blocks are 16x16; ore and storage blocks tile. Stone and deepslate are drawn here, not copied.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from art3 import *  # noqa: E402,F401,F403
from art3 import T, lit, hval, shade_set, save_module  # noqa: E402
from pixlib import PREVIEW_DIR, BLOCK_DIR, ITEM_DIR, mix  # noqa: E402
import blocks as B  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

OUT = C("120e10")
# ----------------------------------------------------------------------------- palettes
IRON = ramp("9aa0aa", "767b86", "575c66", "40434c", "2c2e35", "1b1c21")       # cast iron, cool
IRONHI = C("c2c8d2")
CLAY = ramp("eeaa7a", "d4814e", "b05f34", "8a4422", "622d15", "3e1a0b")       # tokoname red clay
RAWCLAY = ramp("ece4d4", "d8ccb6", "bcae94", "9c8e74", "7a6e58", "5a503e")     # unfired, chalky
GLAZE = ramp("fbf8ee", "ece6d4", "d6ceb6", "b6ac92", "8e846c", "665e4a")       # cream glaze
BAND = ramp("8aa8d8", "4e74b4", "2e4c8a", "1c3060")                            # blue band
STEAM = C("ffffff", 200)
STEAM2 = C("e8eef4", 150)
LEAF_G = ramp("c8e07a", "98c04a", "6e9a30", "4a7220", "2e4c14")
LEAF_R = ramp("d6a064", "aa7038", "84501e", "5e3612", "3c2008")               # roasted, hojicha
LEAF_P = ramp("f0b860", "d88a34", "b0641e", "844414", "5a2c0c")               # dried persimmon
LEAF_L = ramp("ffffff", "e6eeff", "bcccf4", "8ea0d8", "6470b0", "3e4680")      # lunar, silvered
LEAF_H = ramp("b4d48a", "86ac5a", "5e8640", "40602c", "28401c")               # healing herb
TWINE = ramp("e8d2a0", "c4a870", "947a48")
TEA = {   # liquid ramps (light..dark) per cup
    "green": ramp("d8ec8e", "b4d460", "8cb43c", "668e28"),
    "hojicha": ramp("d89a5a", "b07034", "8a5020", "623412"),
    "kakinoha": ramp("f4d27a", "dcae48", "b88a2c", "8c6418"),
    "lunar": ramp("ffffff", "dce6ff", "b0c0f4", "8494d8"),
    "medicinal": ramp("a8c070", "7e9a48", "5a7430", "3c5020"),
    "bitter": ramp("968a4a", "74682e", "56481c", "3a2e10"),
}
HIDE = ramp("4a4652", "35323c", "26242c", "1a1920", "111015", "0a090c")         # Gillian black
BONE = ramp("ffffff", "f4f0e6", "e0d9c8", "c4bba6", "9c927e", "6e6654")
FLESH = ramp("e48a8a", "c45a5e", "9a3a44", "702632", "4a1622", "2c0c14")
TAGR = ramp("ff9a8a", "e84a3a", "b42a24", "7c1616")
SILV = ramp("ffffff", "eef3fa", "ccd6e4", "a2b0c4", "7686a0", "4e5a74")       # soul silver, blue-white
RAWS = ramp("e4ecf4", "bcc8d8", "94a2b8", "6e7c94", "4e5a70", "323a4c")
SEKK = ramp("ffffff", "eeeef2", "dadbe2", "c2bfd0", "a49cbc", "7e7498")      # sekkiseki, lilac shadow
NEG = ramp("ffffe0", "fff08a", "ffd84a", "e8b020", "b47e10", "7a520a")       # Negacion amber-yellow
REI = ramp("ffffff", "dcf8ff", "a6e8fc", "6ccaf0", "3c9cd0", "22689a")       # reishi pale cyan
CAJA = ramp("5a5866", "403e4a", "2c2a34", "1e1c24", "121118", "08080c")
WOOD = ramp("d8a870", "b48250", "8c6036", "684424", "462c16")
PIN = ramp("f08a8a", "d0525a", "a8323e", "7a1e2a")
THREAD = ramp("8ab4ff", "4a7ce0", "2c50a8")
NEEDLE = ramp("ffffff", "d8dee8", "9aa4b4")


def ink(s):
    s.outline(OUT)
    return s


def put_shape(s, shape, c):
    for p in shape:
        s.put(*p, c)


def box_set(x0, y0, x1, y1):
    return {(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)}


def steam(s, x, y, n=2):
    """Two curling wisps rising from (x, y), semi-transparent."""
    for k in range(n):
        ox = x + k * 4
        for i in range(6):
            px = ox + int(round(math.sin(i * 1.1 + k) * 1.2))
            s.put(px, y - i, STEAM if i < 3 else STEAM2)


# ============================================================================ tea set icons
def kettle_icon(m=IRON):
    """Tetsubin: squat round body with arare hobnails, short spout to the right, lid and knob, arched bail."""
    s = Sprite(32)
    body = ellipse_set(15.5, 20, 10.5, 8)
    body = {(x, y) for (x, y) in body if y <= 27}
    shade_set(s, body, m, base=2.3, spread=1.8)
    # hobnail grid: a lit dot with a dark under-pixel
    for (x, y) in body:
        if (x + (y // 3) % 2 * 1) % 3 == 0 and y % 3 == 1 and 13 < y < 27:
            r = ((x - 15.5) / 10.5) ** 2 + ((y - 20) / 8) ** 2
            if r < 0.8:
                l = lit(x, y, 15.5, 20, 10)
                s.put(x, y, T(m, 1.2 - l))
                if (x, y + 1) in body:
                    s.put(x, y + 1, T(m, 4.2))
    # shoulder ridge and lid
    s.hline(8, 23, 13, m[1])
    lid = box_set(10, 10, 21, 12)
    shade_set(s, lid, m, base=2.0)
    knob = ellipse_set(15.5, 8.5, 1.6, 1.4)
    shade_set(s, knob, m, base=1.5)
    # spout
    spout = set(line_pts(25, 19, 29, 14)) | set(line_pts(25, 20, 29, 15)) | set(line_pts(26, 20, 30, 15))
    shade_set(s, spout, m, base=2.5, edge=False)
    s.put(30, 14, m[1])
    # bail handle
    arc = []
    for i in range(41):
        a = math.pi * i / 40
        arc.append((int(round(15.5 - 11 * math.cos(a))), int(round(12 - 9 * math.sin(a)))))
    for (x, y) in arc:
        s.put(x, y, m[3] if x > 15 else m[2])
        if (x, y + 1) not in arc and y < 11:
            s.put(x, y + 1, m[5])
    for (x, y) in arc:
        if y < 6 and x < 16:
            s.put(x, y, m[1])
    s.put(5, 12, m[4]); s.put(26, 12, m[4])
    return ink(s)


def pot_icon(m):
    """Kyusu: round body, lid with knob, spout left, straight side handle out to the right-front."""
    s = Sprite(32)
    body = ellipse_set(15, 20, 9.5, 7.5)
    shade_set(s, body, m, base=2.2, spread=1.8)
    lid = ellipse_set(15, 12.5, 6, 1.8)
    shade_set(s, lid, m, base=1.6)
    s.hline(10, 20, 14, m[4])
    knob = ellipse_set(15, 10, 1.4, 1.2)
    shade_set(s, knob, m, base=1.4)
    spout = poly_set([(7, 17), (7, 23), (2, 15), (1, 13), (3, 13)])
    shade_set(s, spout, m, base=2.2, spread=1.2)
    s.put(2, 13, m[4]); s.put(1, 13, m[0])
    handle = set()
    for i in range(8):
        handle |= {(23 + i, 21 + i // 2), (23 + i, 22 + i // 2), (24 + i, 22 + i // 2)}
    shade_set(s, handle, m, base=2.8, edge=True)
    # a thin incised line round the belly
    for x in range(8, 23):
        if (x, 21) in body:
            s.put(x, 21, T(m, 3.6))
    return ink(s)


def cup_icon(m, band=True, liquid=None, tilt=True):
    """Yunomi seen slightly from above: tapering cylinder, rim ellipse; the liquid shows inside."""
    s = Sprite(32)
    body = set()
    for y in range(11, 28):
        t = (y - 11) / 16.0
        hw = 8.5 - t * 1.5
        for x in range(int(16 - hw), int(16 + hw) + 1):
            body.add((x, y))
    foot = box_set(11, 28, 20, 29)
    shade_set(s, body | foot, m, base=1.8, spread=1.4)
    for (x, y) in body:
        k = (x - 16) / 8.5
        s.put(x, y, T(m, 1.6 + k * 1.8 + (0.6 if y > 25 else 0)))
    for x in range(11, 21):
        s.put(x, 28, m[3]); s.put(x, 29, m[4])
    if band:
        for (x, y) in body:
            if y in (19, 20):
                k = (x - 16) / 8.5
                s.put(x, y, T(BAND, 1.2 + k * 1.6 + (y - 19)))
        for x in range(10, 23, 4):
            s.put(x, 18, BAND[2])
    rim = ellipse_set(16, 11, 8.5, 3)
    for (x, y) in rim:
        s.put(x, y, m[0] if y <= 10 else m[1])
    inner = ellipse_set(16, 11.3, 7, 2)
    for (x, y) in inner:
        if liquid is None:
            s.put(x, y, T(m, 3.4 - lit(x, y, 16, 11, 7) * 1.2))
        else:
            s.put(x, y, T(liquid, 1.6 + (x - 16) / 7.0 + (0.8 if y < 11 else 0)))
    if liquid is not None:
        s.put(12, 11, liquid[0]); s.put(13, 11, liquid[0])
    return ink(s)


def tea_cup():
    return cup_icon(GLAZE)


def unfired_tea_cup():
    return cup_icon(RAWCLAY, band=False)


def teapot():
    return pot_icon(CLAY)


def unfired_teapot():
    return pot_icon(RAWCLAY)


def iron_kettle():
    return kettle_icon()


def tea_cup_of(blend):
    def fn():
        s = cup_icon(GLAZE, liquid=TEA[blend])
        if blend == "bitter":
            # dark dregs and no steam
            for (x, y) in ((14, 12), (17, 11), (19, 12)):
                s.put(x, y, C("2a2008"))
        else:
            steam(s, 13, 8, 2)
        if blend == "lunar":
            for (x, y) in ((24, 4), (26, 2), (5, 6)):
                s.put(x, y, C("e8f0ff"))
        return s
    return fn


# ============================================================================ leaves
def leaf(s, cx, cy, ang, ln, wd_, m, curl=0.0):
    """One leaf: a pointed ellipse along ang, shaded, with a midrib."""
    ca, sa = math.cos(ang), math.sin(ang)
    pts = set()
    for y in range(int(cy - ln - 2), int(cy + ln + 3)):
        for x in range(int(cx - ln - 2), int(cx + ln + 3)):
            u = (x - cx) * ca + (y - cy) * sa
            v = -(x - cx) * sa + (y - cy) * ca - curl * (u / ln) ** 2 * wd_
            if abs(u) <= ln:
                half = wd_ * (1 - (u / ln) ** 2) ** 0.8
                if abs(v) <= half:
                    pts.add((x, y))
    shade_set(s, pts, m, base=1.8, spread=1.2)
    for t in range(-ln + 1, ln):
        x = int(round(cx + t * ca + curl * (t / ln) ** 2 * wd_ * -sa))
        y = int(round(cy + t * sa + curl * (t / ln) ** 2 * wd_ * ca))
        if (x, y) in pts:
            s.put(x, y, T(m, 3.2))
    return pts


def roasted_tea():
    s = Sprite(32)
    # a loose pile of twisted brown leaves and stems
    for (cx, cy, a, l, w) in ((10, 21, 0.4, 7, 2.2), (20, 22, -0.5, 7, 2.2), (15, 17, 0.1, 7, 2.4),
                               (9, 14, 1.0, 5, 1.8), (22, 15, -1.1, 5, 1.8), (15, 25, 0.0, 8, 2.0)):
        leaf(s, cx, cy, a, l, w, LEAF_R, curl=0.6)
    for (x0, y0, x1, y1) in ((5, 26, 9, 23), (24, 26, 27, 21), (14, 9, 16, 12)):
        s.line(x0, y0, x1, y1, LEAF_R[1])
    return ink(s)


def dried_persimmon_leaves():
    s = Sprite(32)
    leaf(s, 11, 17, -1.0, 9, 4.0, LEAF_P, curl=0.3)
    leaf(s, 21, 18, -0.4, 8, 3.6, ramp("f4c878", "e0a040", "bc7a26", "8e5416", "60360c"), curl=-0.3)
    s.line(6, 26, 7, 24, LEAF_P[3])
    s.line(14, 25, 13, 23, LEAF_P[3])
    return ink(s)


def lunar_tea_leaves():
    s = Sprite(32)
    for (cx, cy, a, l, w) in ((10, 20, -1.0, 7, 2.6), (17, 15, -1.5, 8, 2.8), (23, 21, -2.1, 7, 2.6)):
        leaf(s, cx, cy, a, l, w, LEAF_L, curl=0.0)
    s.line(13, 28, 17, 23, LEAF_L[4]); s.line(16, 28, 17, 23, LEAF_L[4])
    moon = ellipse_set(26, 6, 3.5, 3.5) - ellipse_set(27.5, 5, 3.0, 3.0)
    put_shape(s, moon, C("fff6c8"))
    for (x, y) in ((5, 6), (9, 3), (28, 13)):
        s.put(x, y, C("e8f0ff"))
    return ink(s)


def dried_healing_herb():
    s = Sprite(32)
    # a bundle of stems with dry leaves, tied with twine at the bottom
    for (x0, y0, x1, y1) in ((15, 28, 9, 6), (16, 28, 16, 4), (17, 28, 23, 7), (15, 28, 12, 5), (17, 28, 20, 5)):
        s.line(x0, y0, x1, y1, LEAF_H[3])
    for (cx, cy, a, l, w) in ((9, 8, -2.0, 4, 1.6), (12, 12, -2.4, 4, 1.6), (21, 9, -1.0, 4, 1.6),
                               (19, 13, -0.7, 4, 1.6), (16, 6, -1.6, 4, 1.6), (13, 17, -2.6, 3, 1.4),
                               (19, 18, -0.5, 3, 1.4)):
        leaf(s, cx, cy, a, l, w, LEAF_H, curl=0.3)
    for x in range(13, 20):
        s.put(x, 23, TWINE[1]); s.put(x, 24, TWINE[2])
    s.put(20, 24, TWINE[0]); s.put(21, 25, TWINE[1])
    return ink(s)


# ============================================================================ baits
def gillian_bait():
    s = Sprite(32)
    lump = ellipse_set(16, 21, 12, 7.5)
    shade_set(s, lump, HIDE, base=2.4, spread=1.6)
    for (x, y) in lump:
        if hval(x, y, 61) > 0.86:
            s.put(x, y, HIDE[1])
    # white mask shard on top with Gillian-style long nose spike
    mask = ellipse_set(15, 15, 7, 4.5)
    shade_set(s, mask, BONE, base=1.6)
    for (x, y) in ((12, 15), (13, 15), (17, 15), (18, 15)):
        s.put(x, y, C("0c0a10"))
    nose = set()
    for i in range(7):
        nose |= {(15, 17 + i), (16, 17 + i)} if i < 4 else {(15, 17 + i)}
    shade_set(s, nose, BONE, base=1.6)
    # small spikes
    for (x0, y0, x1, y1) in ((6, 16, 3, 10), (25, 16, 28, 10), (21, 13, 23, 7)):
        s.line(x0, y0, x1, y1, HIDE[1])
    return ink(s)


def adjuchas_bait():
    s = Sprite(32)
    flesh = ellipse_set(16, 20, 11, 7)
    shade_set(s, flesh, FLESH, base=2.2, spread=1.6)
    for (x, y) in flesh:
        if hval(x, y, 71) > 0.88:
            s.put(x, y, FLESH[1])
    # a jaw of fangs biting in from above
    jaw = box_set(6, 10, 25, 12)
    shade_set(s, jaw, BONE, base=2.0)
    for k, x in enumerate(range(7, 25, 3)):
        h = 5 if k % 2 == 0 else 3
        for i in range(h):
            for dx in (0, 1) if i < h - 2 else (0,):
                s.put(x + dx, 13 + i, T(BONE, 1.2 + i * 0.5 + dx))
    s.hline(6, 25, 9, BONE[1])
    # a drip of reishi-blue
    s.put(20, 27, REI[3]); s.put(20, 28, REI[2])
    return ink(s)


def keyed_hollow_bait():
    s = Sprite(32)
    # a bone with knobbed ends, a lump of flesh, and a red paper tag on a string
    bone = set(line_pts(6, 24, 22, 12)) | set(line_pts(6, 25, 22, 13)) | set(line_pts(7, 25, 23, 13))
    for (cx, cy) in ((5, 24), (6, 26), (22, 11), (24, 13)):
        bone |= ellipse_set(cx, cy, 2, 2)
    shade_set(s, bone, BONE, base=1.8)
    meat = ellipse_set(13, 20, 5, 3.5)
    shade_set(s, meat, FLESH, base=2.0)
    s.line(18, 17, 23, 22, TWINE[2])
    tag = box_set(21, 22, 28, 28)
    shade_set(s, tag, TAGR, base=1.4, spread=0.8)
    s.put(22, 23, OUT)
    for (x, y) in ((24, 24), (25, 24), (26, 24), (25, 25), (25, 26), (24, 27), (26, 27)):
        s.put(x, y, C("2a0808"))
    return ink(s)


# ============================================================================ tools and artefacts
def sewing_kit():
    s = Sprite(32)
    # a round pincushion with a bone needle and a spool of thread
    cush = ellipse_set(13, 20, 9, 6)
    shade_set(s, cush, PIN, base=1.6, spread=1.6)
    for a in range(6):
        x = int(13 + 8 * math.cos(a * 1.05)); y = int(20 + 5 * math.sin(a * 1.05))
        s.line(13, 20, x, y, PIN[3])
    base = box_set(5, 25, 21, 27)
    shade_set(s, base, WOOD, base=2.0)
    s.line(9, 9, 18, 20, NEEDLE[1]); s.put(9, 9, NEEDLE[0]); s.put(10, 10, NEEDLE[2])
    s.line(15, 12, 13, 18, NEEDLE[1])
    spool = box_set(22, 16, 29, 26)
    shade_set(s, spool, THREAD, base=1.2, spread=1.0)
    for y in range(17, 26, 2):
        s.hline(23, 28, y, THREAD[2])
    s.hline(21, 30, 15, WOOD[1]); s.hline(21, 30, 27, WOOD[3])
    s.line(21, 22, 17, 24, THREAD[1])
    return ink(s)


def caja_negacion():
    """A small black cube in three-quarter view, faint yellow seams (it opens into a Negacion beam)."""
    s = Sprite(32)
    top = {(x, y) for y in range(6, 15) for x in range(4, 29) if abs(x - 16) * 0.5 + abs(y - 10.5) <= 6.4}
    left = {(x, y) for x in range(4, 17) for y in range(10, 29) if y >= 10.5 + (x - 4) * 0.5 - 0.1 and y <= 23 + (x - 4) * 0.5}
    right = {(x, y) for x in range(16, 29) for y in range(10, 29) if y >= 10.5 + (28 - x) * 0.5 - 0.1 and y <= 23 + (28 - x) * 0.5}
    put_shape(s, left, CAJA[3])
    put_shape(s, right, CAJA[4])
    shade_set(s, top, CAJA, base=1.4, spread=1.0, edge=False)
    # seams
    for x in range(5, 28):
        y = int(round(10.5 + (-(x - 16) if x < 16 else (x - 16)) * -0.5 + 6)) if False else None
    for x in range(4, 17):
        s.put(x, int(round(16.5 + (x - 4) * 0.5)), NEG[4])
    for x in range(16, 29):
        s.put(x, int(round(16.5 + (28 - x) * 0.5)), NEG[5])
    s.line(16, 17, 16, 28, NEG[3])
    s.line(10, 10, 22, 10, NEG[3])
    s.put(16, 10, NEG[1])
    for (x, y) in top:
        if abs(x - 16) * 0.5 + abs(y - 10.5) > 5.6:
            s.put(x, y, CAJA[0] if y < 10.5 else CAJA[2])
    return ink(s)


def _rough_lump(m, seed, cx=16, cy=17, rx=10, ry=8):
    s = Sprite(32)
    pts = set()
    for (x, y) in ellipse_set(cx, cy, rx + 1, ry + 1):
        a = math.atan2(y - cy, x - cx)
        rr = 1 + 0.16 * math.sin(a * 5 + seed) + 0.1 * math.sin(a * 9 + seed * 2)
        if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= rr * rr:
            pts.add((x, y))
    shade_set(s, pts, m, base=2.2, spread=1.8)
    for (x, y) in pts:
        if hval(x, y, seed) > 0.85:
            s.put(x, y, T(m, 3.6 - lit(x, y, cx, cy, rx) * 1.5))
        elif hval(x, y, seed + 3) > 0.9:
            s.put(x, y, T(m, 1.0 - lit(x, y, cx, cy, rx)))
    return s, pts


def raw_sekkiseki():
    s, pts = _rough_lump(SEKK, 5)
    for (x0, y0, x1, y1) in ((8, 15, 14, 19), (14, 19, 22, 14), (17, 22, 21, 24)):
        s.line(x0, y0, x1, y1, SEKK[4])
    return ink(s)


def raw_soul_silver():
    s, pts = _rough_lump(RAWS, 9, rx=10, ry=7.5)
    for (x, y) in ((11, 13), (12, 13), (18, 16), (21, 20), (13, 20)):
        s.put(x, y, SILV[0])
    return ink(s)


def soul_silver_ingot():
    """Vanilla-style ingot in three-quarter view, blue-white silver."""
    s = Sprite(32)
    top = poly_set([(9, 10), (25, 10), (28, 15), (5, 15)])
    front = poly_set([(5, 16), (27, 16), (27, 22), (3, 22)])
    side = poly_set([(28, 15), (30, 14), (30, 20), (28, 22)]) - front
    shade_set(s, top, SILV, base=1.0, spread=1.0)
    shade_set(s, front, SILV, base=2.6, spread=0.8)
    shade_set(s, side, SILV, base=4.0, spread=0.3, edge=False)
    s.hline(6, 27, 15, SILV[0])
    s.line(11, 11, 22, 11, C("ffffff"))
    s.put(12, 13, C("d8e8ff")); s.put(13, 13, C("d8e8ff"))
    s.hline(5, 26, 21, SILV[4])
    return ink(s)


def negacion_crystal():
    s = Sprite(32)
    for (bx, by, h, w, tilt) in ((15, 28, 20, 4, 0.15), (9, 28, 12, 3, -0.45), (22, 28, 13, 3, 0.5)):
        pts = set()
        for i in range(h):
            y = by - i
            half = w if i < h - w else max(0, w - (i - (h - w)))
            cx = bx + tilt * i
            for x in range(int(math.floor(cx - half)), int(math.ceil(cx + half)) + 1):
                if abs(x - cx) <= half:
                    pts.add((x, y))
        for (x, y) in pts:
            cx = bx + tilt * (by - y)
            s.put(x, y, T(NEG, 1.0 if x < cx else 2.6 if x > cx + 0.5 else 0.2))
    for (x, y) in ((14, 12), (15, 11), (8, 20)):
        s.put(x, y, C("ffffff"))
    return ink(s)


# ============================================================================ block tiles
N16 = 16


def stone_base(seed=1):
    pal = ramp("9a9a9a", "8a8a8a", "7c7c7c", "6e6e6e", "606060")

    def f(x, y):
        v = 0.6 * vn(x, y, seed, 4, 4) + 0.4 * hval(x, y, seed + 2)
        return pal[min(4, int(v * 5))]
    return f


def deepslate_base(seed=2):
    pal = ramp("62626c", "54545d", "48484f", "3c3c43", "303036")

    def f(x, y):
        v = 0.5 * vn(x, y, seed, 8, 2) + 0.25 * vn(x, y, seed + 4, 4, 2) + 0.25 * hval(x, y, seed + 9)
        return pal[min(4, int(v * 5))]
    return f


def vn(x, y, seed, cx, cy, period=16):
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


def tile16(fn):
    s = Sprite(N16)
    for y in range(N16):
        for x in range(N16):
            s.put(x, y, fn(x, y))
    return s


# ore blob layouts (top-left pixel, shape rows); wrap on the tile edge
BLOBS = [
    (2, 2, [".##", "###", "##."]),
    (10, 3, ["##", "###", ".#"]),
    (5, 9, [".##.", "####", ".##"]),
    (12, 11, ["##", "##"]),
    (1, 13, ["#.", "##"]),
]


def ore(base, m, glow=None, blobs=BLOBS):
    s = tile16(base)
    for (ox, oy, rows) in blobs:
        pts = {((ox + i) % 16, (oy + j) % 16) for j, r in enumerate(rows) for i, ch in enumerate(r) if ch == "#"}
        for (x, y) in pts:
            tl = ((x - 1) % 16, y) not in pts or (x, (y - 1) % 16) not in pts
            br = ((x + 1) % 16, y) not in pts or (x, (y + 1) % 16) not in pts
            s.put(x, y, m[1] if tl and not br else m[3] if br else m[2])
        # dark seat under each blob
        for (x, y) in pts:
            p = (x, (y + 1) % 16)
            if p not in pts:
                s.put(*p, mix(s.get(*p), C("101014"), 0.35))
        hx, hy = min(pts)
        s.put(hx, hy, m[0])
    if glow:
        for (x, y) in ((4, 1), (14, 7), (8, 14)):
            s.put(x, y, glow)
    return s


def reishi_ore():
    return ore(stone_base(11), REI[1:], glow=REI[2])


def deepslate_reishi_ore():
    return ore(deepslate_base(12), REI[1:], glow=REI[3])


def soul_silver_ore():
    return ore(stone_base(13), SILV[0:], blobs=[(3, 3, ["##.", "###"]), (11, 2, [".#", "##", "#."]),
                                               (7, 10, ["###", ".##"]), (1, 12, ["##"]), (13, 12, ["#", "##"])])


def deepslate_soul_silver_ore():
    return ore(deepslate_base(14), SILV[0:], blobs=[(3, 3, ["##.", "###"]), (11, 2, [".#", "##", "#."]),
                                                   (7, 10, ["###", ".##"]), (1, 12, ["##"]), (13, 12, ["#", "##"])])


def sekkiseki_ore():
    s = ore(stone_base(15), SEKK[0:], blobs=[(2, 2, ["###", "###", ".#."]), (10, 4, ["####", ".##."]),
                                            (4, 10, ["##", "###", "##"]), (12, 11, [".##", "##."])])
    # lilac veins inside the white chunks
    for (x, y) in ((3, 3), (11, 4), (5, 11), (13, 11)):
        s.put(x, y, SEKK[4])
    return s


def negacion_ore():
    s = B.hueco_rock()
    blobs = [(3, 2, [".#", "##", "##", ".#"]), (11, 5, ["#", "##", "##"]), (6, 11, [".#.", "###"]), (13, 13, ["#"])]
    for (ox, oy, rows) in blobs:
        pts = {((ox + i) % 16, (oy + j) % 16) for j, r in enumerate(rows) for i, ch in enumerate(r) if ch == "#"}
        for (x, y) in pts:
            left = ((x - 1) % 16, y) not in pts
            s.put(x, y, NEG[1] if left else NEG[3])
        hx, hy = min(pts, key=lambda p: (p[1], p[0]))
        s.put(hx, hy, NEG[0])
    return s


def faceted_block(m, seed, glow=None):
    """Packed crystal facets: a few big tilted diamonds with lit top-left edges, dark seams between."""
    def f(x, y):
        best, second, idx = 99, 99, 0
        pts = [(2, 3), (10, 1), (6, 9), (14, 8), (2, 13), (11, 14)]
        for k, (px, py) in enumerate(pts):
            d = math.hypot(wd16(x, px), wd16(y, py) * 1.3)
            if d < best:
                second, best, idx = best, d, k
            elif d < second:
                second = d
        if second - best < 0.8:
            return m[5]
        px, py = pts[idx]
        l = -(wd16(x, px) + wd16(y, py)) / 5.0
        return T(m, 2.4 - l * 1.6 - (0.6 if (idx + seed) % 2 else 0))
    return tile16(f)


def wd16(a, b):
    return ((a - b + 8) % 16) - 8


def reishi_crystal_block():
    s = faceted_block(REI, 0)
    for (x, y) in ((3, 2), (11, 0), (7, 8), (15, 7)):
        s.put(x, y, C("ffffff"))
    return s


def negacion_crystal_block():
    s = faceted_block(NEG, 1)
    for (x, y) in ((3, 2), (11, 0), (7, 8)):
        s.put(x, y, C("ffffff"))
    return s


def metal_block(m):
    """Storage block: a bevelled plate with a raised rim, like the vanilla metal blocks."""
    def f(x, y):
        if x == 0 or y == 0:
            return m[1]
        if x == 15 or y == 15:
            return m[4]
        if x == 1 or y == 1:
            return m[0]
        if x == 14 or y == 14:
            return m[3]
        v = 2.0 - (15 - x - y) / 30.0 + (0.4 if hval(x, y, 77) > 0.85 else 0)
        if (x + y) % 9 == 0 and 3 < x < 12:
            return m[1]
        return T(m, v)
    return tile16(f)


def soul_silver_block():
    s = metal_block(SILV)
    for (x, y) in ((4, 4), (5, 4), (4, 5)):
        s.put(x, y, C("ffffff"))
    return s


def raw_soul_silver_block():
    def f(x, y):
        v = 0.6 * vn(x, y, 31, 4, 4) + 0.4 * vn(x, y, 37, 8, 8)
        k = 1 + v * 4.0
        if hval(x, y, 39) > 0.9:
            k -= 1.2
        return T(RAWS, k)
    s = tile16(f)
    for (x, y) in ((3, 4), (11, 2), (7, 11), (13, 13)):
        s.put(x, y, SILV[0])
    return s


def negacion_lamp():
    """Gold-bound lamp: dark iron frame and corner studs round a glowing amber core."""
    def f(x, y):
        edge = min(x, y, 15 - x, 15 - y)
        if edge == 0:
            return IRON[4]
        if edge == 1:
            return NEG[4] if (x + y) % 2 else NEG[5]
        if x in (7, 8) or y in (7, 8):
            return NEG[4]
        r = math.hypot(x - 7.5, y - 7.5)
        return T(NEG, r / 3.2 - 0.6)
    s = tile16(f)
    for (x, y) in ((1, 1), (14, 1), (1, 14), (14, 14)):
        s.put(x, y, NEG[2])
    return s


# ---- small model textures
def iron_kettle_body():
    def f(x, y):
        k = 2.6 - (7.5 - y) / 10.0 + (hval(x, y, 51) - 0.5) * 0.6
        if y % 3 == 1 and (x + (y // 3) % 2 * 1) % 3 == 0:
            return T(IRON, 1.0)
        if y % 3 == 2 and (x + ((y - 1) // 3) % 2 * 1) % 3 == 0:
            return T(IRON, 4.0)
        return T(IRON, k)
    return tile16(f)


def iron_kettle_iron():
    return tile16(lambda x, y: T(IRON, 2.6 + (hval(x, y, 53) - 0.5) * 1.2 - (0.5 if y < 2 else 0)))


def teapot_clay():
    def f(x, y):
        k = 2.2 + (hval(x, y, 55) - 0.5) * 0.9
        if hval(x, y, 56) > 0.93:
            return CLAY[4]
        if y == 10:
            return CLAY[3]
        return T(CLAY, k)
    return tile16(f)


def teapot_leaf():
    liq = TEA["green"]

    def f(x, y):
        if hval(x, y, 57) > 0.7:
            return T(LEAF_G, 2.5 + hval(x, y, 58))
        return T(liq, 2.0 + (hval(x, y, 59) - 0.5))
    return tile16(f)


def tea_cup_block():
    def f(x, y):
        if y in (9, 10):
            return BAND[1] if y == 9 else BAND[2]
        if y == 8 and x % 4 == 0:
            return BAND[2]
        return T(GLAZE, 1.4 + (hval(x, y, 60) - 0.5) * 0.8 + (0.6 if y > 13 else 0))
    return tile16(f)


def tea_cup_inside():
    return tile16(lambda x, y: T(GLAZE, 2.4 + (hval(x, y, 62) - 0.5) * 0.6))


def gillian_bait_hide():
    def f(x, y):
        k = 2.4 + (vn(x, y, 63, 4, 4) - 0.5) * 1.6
        if hval(x, y, 64) > 0.9:
            return HIDE[1]
        return T(HIDE, k)
    return tile16(f)


def gillian_bait_mask():
    def f(x, y):
        if hval(x, y, 65) > 0.94:
            return BONE[3]
        return T(BONE, 1.3 + (vn(x, y, 66, 4, 4) - 0.5) * 1.2)
    return tile16(f)


def adjuchas_bait_fang():
    def f(x, y):
        k = 1.4 + (vn(x, y, 67, 8, 4) - 0.5) * 1.2
        if y % 5 == 4:
            k += 1.2
        return T(BONE, k)
    return tile16(f)


def adjuchas_bait_flesh():
    def f(x, y):
        k = 2.2 + (vn(x, y, 68, 4, 4) - 0.5) * 2.0
        if hval(x, y, 69) > 0.92:
            return FLESH[0]
        return T(FLESH, k)
    return tile16(f)


def keyed_bait_tag():
    def f(x, y):
        if 4 <= x <= 11 and y in (5, 8, 11) and hval(x, y, 70) > 0.3:
            return C("2a0808")
        return T(TAGR, 1.3 + (hval(x, y, 71) - 0.5) * 0.5)
    return tile16(f)


# ---- effect icon
def negacion_effect():
    """18x18: a yellow light-box with a dark figure held inside."""
    s = Sprite(18)
    for y in range(1, 17):
        for x in range(2, 16):
            edge = x in (2, 15) or y in (1, 16)
            s.put(x, y, NEG[1] if edge and (x + y) % 2 == 0 else NEG[2] if edge else C("ffe880", 120))
    fig = ellipse_set(9, 5, 1.6, 1.6) | box_set(8, 7, 9, 12) | set(line_pts(7, 8, 6, 11)) | set(line_pts(10, 8, 11, 11)) \
        | {(8, 13), (8, 14), (9, 13), (9, 14)}
    put_shape(s, fig, C("3a2a08"))
    return s


ITEMS = {
    "iron_kettle": iron_kettle,
    "teapot": teapot,
    "unfired_teapot": unfired_teapot,
    "tea_cup": tea_cup,
    "unfired_tea_cup": unfired_tea_cup,
    "roasted_tea": roasted_tea,
    "dried_persimmon_leaves": dried_persimmon_leaves,
    "lunar_tea_leaves": lunar_tea_leaves,
    "dried_healing_herb": dried_healing_herb,
    "cup_of_green_tea": tea_cup_of("green"),
    "cup_of_hojicha": tea_cup_of("hojicha"),
    "cup_of_kakinoha_tea": tea_cup_of("kakinoha"),
    "cup_of_lunar_tea": tea_cup_of("lunar"),
    "cup_of_medicinal_tea": tea_cup_of("medicinal"),
    "cup_of_bitter_tea": tea_cup_of("bitter"),
    "gillian_bait": gillian_bait,
    "adjuchas_bait": adjuchas_bait,
    "keyed_hollow_bait": keyed_hollow_bait,
    "sewing_kit": sewing_kit,
    "caja_negacion": caja_negacion,
    "raw_sekkiseki": raw_sekkiseki,
    "raw_soul_silver": raw_soul_silver,
    "soul_silver_ingot": soul_silver_ingot,
    "negacion_crystal": negacion_crystal,
}

BLOCKS = {
    "iron_kettle_body": iron_kettle_body,
    "iron_kettle_iron": iron_kettle_iron,
    "teapot_clay": teapot_clay,
    "teapot_leaf": teapot_leaf,
    "tea_cup": tea_cup_block,
    "tea_cup_inside": tea_cup_inside,
    "gillian_bait_hide": gillian_bait_hide,
    "gillian_bait_mask": gillian_bait_mask,
    "adjuchas_bait_fang": adjuchas_bait_fang,
    "adjuchas_bait_flesh": adjuchas_bait_flesh,
    "keyed_bait_tag": keyed_bait_tag,
    "reishi_ore": reishi_ore,
    "deepslate_reishi_ore": deepslate_reishi_ore,
    "sekkiseki_ore": sekkiseki_ore,
    "soul_silver_ore": soul_silver_ore,
    "deepslate_soul_silver_ore": deepslate_soul_silver_ore,
    "negacion_ore": negacion_ore,
    "reishi_crystal_block": reishi_crystal_block,
    "soul_silver_block": soul_silver_block,
    "raw_soul_silver_block": raw_soul_silver_block,
    "negacion_crystal_block": negacion_crystal_block,
    "negacion_lamp": negacion_lamp,
}

TILING = {"reishi_ore", "deepslate_reishi_ore", "sekkiseki_ore", "soul_silver_ore", "deepslate_soul_silver_ore",
          "negacion_ore", "reishi_crystal_block", "soul_silver_block", "raw_soul_silver_block", "negacion_crystal_block"}

EXTRA = {"mob_effect/negacion.png": negacion_effect}


def preview(out):
    """Items at 8x on an inventory-grey sheet, then the blocks tiled 2x2 at 6x."""
    names = list(ITEMS)
    bnames = list(BLOCKS)
    cell, lab, pad, cols = 256, 14, 8, 6
    rows = (len(names) + cols - 1) // cols
    bcell, bcols = 192, 8
    brows = (len(bnames) + bcols - 1) // bcols
    W = max(cols * (cell + pad), bcols * (bcell + pad)) + pad
    H = rows * (cell + lab + pad) + brows * (bcell + lab + pad) + pad * 3
    sheet = Image.new("RGBA", (W, H), (139, 139, 139, 255))
    d = ImageDraw.Draw(sheet)
    for k, n in enumerate(names):
        x = pad + (k % cols) * (cell + pad)
        y = pad + (k // cols) * (cell + lab + pad)
        d.text((x, y), n, fill=(0, 0, 0, 255))
        im = Image.open(os.path.join(ITEM_DIR, n + ".png")).convert("RGBA")
        sheet.alpha_composite(im.resize((cell, cell), Image.NEAREST), (x, y + lab))
    y0 = pad * 2 + rows * (cell + lab + pad)
    for k, n in enumerate(bnames):
        x = pad + (k % bcols) * (bcell + pad)
        y = y0 + (k // bcols) * (bcell + lab + pad)
        d.text((x, y), n, fill=(0, 0, 0, 255))
        im = Image.open(os.path.join(BLOCK_DIR, n + ".png")).convert("RGBA")
        t = Image.new("RGBA", (32, 32))
        for ty in range(2):
            for tx in range(2):
                t.paste(im, (tx * 16, ty * 16))
        sheet.alpha_composite(t.resize((bcell, bcell), Image.NEAREST), (x, y + lab))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sheet.save(out)


def main():
    save_module(sys.modules[__name__])
    for n in TILING:
        bad = check_opaque(BLOCKS[n]())
        if bad:
            print("not opaque:", n, len(bad))
    preview(os.path.join(PREVIEW_DIR, "items_batch6.png"))


if __name__ == "__main__":
    main()
