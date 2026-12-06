"""Batch 6 (Design/Expansion.md section 23): the tea set, the four ores and their goods, the Hollow bait
variants, the sewing kit and the Caja Negacion.

    python ModSource/tools/textures/batch6.py          -> textures + tools/preview/items_batch6.png

Items are 32x32 icons (art3 conventions: top-left light, dark 1px outline, no anti-aliasing).
Blocks are 16x16; ore and storage blocks tile. Stone and deepslate are drawn here, not copied.
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from art3 import *  # noqa: E402,F401,F403
from art3 import T, lit, hval, shade_set, save_module  # noqa: E402
from pixlib import PREVIEW_DIR, BLOCK_DIR, ITEM_DIR, mix  # noqa: E402
import blocks as B  # noqa: E402
import refresh as R  # noqa: E402  (texture refresh helpers, see STYLE.md)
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


STEAM_R = (C("c8d0da"), C("eef2f6"))                 # opaque steam: shaded strand, lit strand


def steam(s, x, y, n=2, h=6, curl=1.2):
    """Refresh: n opaque steam wisps rising from (x, y): a lit strand with a shaded strand beside it,
    curling as they rise. Drawn after finish_item so the wisps carry no outline (no translucency)."""
    for k in range(n):
        ox = x + k * 5
        for i in range(h):
            px = ox + int(round(math.sin(i * 1.0 + k * 2) * curl))
            if s.get(px, y - i) is None:
                s.put(px, y - i, STEAM_R[1])
            if i % 2 and s.get(px + 1, y - i) is None:
                s.put(px + 1, y - i, STEAM_R[0])


# ============================================================================ tea set icons
# refresh ramps for the item icons (dark-first: 0 deep .. n-1 lit)
IRK = R.soft_ramp("565a66", 6, spread=0.44, hue=0.02, sat=0.05)      # tetsubin cast iron
CLAYI = R.soft_ramp("b8683c", 6, spread=0.36)                        # fired tokoname clay
RAWI = R.soft_ramp("cfc2a8", 6, spread=0.30, at=3)                   # unfired, chalky


def part(s, pts, ramp_, lo, hi, light=(1.0, 1.0), curve=0.0, rim=True, edge=True):
    """One sprite part: soft shading from ramp_[hi] at the top-left to ramp_[lo], then its one lit edge and
    its one shaded edge (STYLE.md section 2). Returns the pixel set."""
    pts = set(pts)
    R.soft_shade(s, pts, ramp_, lo, hi, light=light, curve=curve)
    if rim:
        R.rim_light(s, pts, ramp_)
    if edge:
        R.shade_edge(s, pts, ramp_)
    return pts


def kettle_icon(m=IRK):
    """Refresh: tetsubin. A squat round iron body in soft steps with regular rows of raised arare hobnails,
    a shoulder ring, a flat lid with a round knob on a stem, a thick up-turned spout to the right, and an arched
    bail handle on two lugs."""
    s = Sprite(32)
    bail = {(x, y) for y in range(0, 13) for x in range(32)
            if 0.68 <= ((x - 15.5) / 11.5) ** 2 + ((y - 13) / 10.5) ** 2 <= 1.0}
    part(s, bail, m, 1, 4, edge=False)
    spout = set()
    for i in range(6):                                       # a tapered tube rising to the right
        x, y = 25 + i, 21 - i
        spout |= {(x, y), (x, y + 1), (x - 1, y + 1)} | ({(x, y + 2)} if i < 3 else set())
    body = {(x, y) for (x, y) in ellipse_set(15.5, 20.5, 11, 7.5) if y <= 27}
    part(s, spout - body, m, 1, 4)
    s.put(30, 15, m[0])                                      # the spout's dark mouth
    part(s, body, m, 0, 4, curve=0.3)
    for y in (17, 20, 23):                                   # arare: one lit bump every 3 px, in straight rows
        for x in range(7, 26, 3):
            if (x - 1, y) in body and (x + 1, y + 1) in body:
                s.put(x, y, R.step(m, s.get(x, y), 2))
    for x in range(8, 24):                                   # shoulder ring
        s.put(x, 14, m[5] if x < 13 else m[4] if x < 19 else m[3])
    lid = box_set(10, 11, 21, 13)
    part(s, lid, m, 1, 4)
    part(s, box_set(15, 9, 16, 10), m, 1, 3, rim=False)       # knob stem
    part(s, ellipse_set(15.5, 7.5, 2.0, 1.6), m, 1, 5)        # knob
    for p in ((4, 12), (5, 12), (26, 12), (27, 12), (4, 13), (27, 13)):   # lugs
        s.put(*p, m[2])
    R.finish_item(s, m)
    return s


def pot_icon(m, unfired=False):
    """Refresh: kyusu. A squat round clay body softly lit from the top-left, a lid with a lit rim and a round
    knob, a tapered spout rising to the left with a dark mouth, and the straight cylinder handle out to the
    right with a lit top and a darker end cap. unfired: chalky raw clay with throwing rings, the handle not yet
    luted on and the lid sitting proud of the rim (a gap shows under it)."""
    s = Sprite(32)
    body = ellipse_set(15, 21, 10.5, 6.8)
    if not unfired:
        handle = poly_set([(23, 18), (30, 21), (29, 24), (23, 21)]) - body
        part(s, handle, m, 1, 4)
        for (x, y) in ((30, 21), (30, 22), (29, 23), (29, 24)):
            s.put(x, y, m[1])                                # the handle's end cap
    spout = poly_set([(7, 18), (7, 24), (3, 17), (1, 13), (4, 12)]) - body
    part(s, spout, m, 1, 4)
    s.put(2, 13, m[0])                                       # the spout's dark mouth
    s.put(1, 13, m[1])
    part(s, body, m, 0, 5, curve=0.35)
    if unfired:
        for y in (18, 21, 24):                               # throwing rings
            for x in range(4, 26):
                if (x, y) in body and (x, y - 1) in body:
                    s.put(x, y, R.step(m, s.get(x, y), -1))
    else:
        for x in range(5, 26):                               # incised line round the belly
            if (x, 22) in body and (x, 23) in body:
                s.put(x, 22, R.step(m, s.get(x, 22), -2))
    ly = 12.5 if unfired else 13.5
    lid = ellipse_set(15, ly, 6.5, 2.0)
    part(s, lid, m, 2, 5)
    for (x, y) in lid:
        if (x, y - 1) not in lid:
            s.put(x, y, m[5])                                # the lid's lit rim
    if unfired:
        for x in range(9, 22):
            s.put(x, 15, None)                               # the gap under the unfitted lid
        for x in range(9, 22):
            if (x, 16) in body:
                s.put(x, 16, m[1])
    part(s, ellipse_set(15, ly - 2.8, 1.8, 1.5), m, 1, 5)     # knob
    R.finish_item(s, m)
    return s


# ---- refresh: the tea family. Each cup has its own vessel so the family reads apart in the hotbar
# (STYLE.md "Distinct at a glance"): tall yunomi (tea cup, unfired cup, sencha), squat Hagi cup
# (hojicha), cup on a wooden saucer with a persimmon leaf (kakinoha), slim celadon cup with sparkles
# (moon lily), round earthenware bowl with a herb sprig (medicinal), conical tenmoku bowl (bitter).
GLZ = R.soft_ramp("e6dfcc", 6, spread=0.32, at=3)            # cream glaze, 0 deep .. 5 lit
RAWR = R.soft_ramp("cfc2a8", 6, spread=0.28, at=3)           # unfired clay, chalky
FOOT = R.soft_ramp("b88a5e", 5, spread=0.36, at=2)           # unglazed clay foot
HAGI = R.soft_ramp("e0bea2", 6, spread=0.32, at=3)           # Hagi glaze, pink-beige
CELA = R.soft_ramp("b8d2e4", 6, spread=0.32, at=3)           # celadon, pale blue
EARTHEN = R.soft_ramp("7a5e48", 6, spread=0.42, at=3)        # rough brown earthenware
TENM = R.soft_ramp("3e2a22", 6, spread=0.55, at=2)           # tenmoku, black-brown
HARE = R.soft_ramp("a8642e", 4, spread=0.35, at=1)           # tenmoku hare's-fur streaks
SAUCER = R.soft_ramp("7a3a22", 5, spread=0.42, at=2)         # lacquered wooden chataku
BANDR = R.dark_first(BAND)                                    # 0 deep .. 3 pale


def cup_body(s, rows, m, base=3, foot=None, band=None, lean=0.0):
    """Paint a vessel from rows = {y: (x0, x1)}: soft cylinder shading across each row (lit band left of
    centre, darker steps to the right), a step darker on the lowest rows. foot = (y_from, ramp) paints
    the rows from y_from with an unglazed ramp; band = (rows, ramp) a brushed band. Returns the pixels."""
    pts = set()
    ys = sorted(rows)
    for y in ys:
        x0, x1 = rows[y]
        dx = int(round((ys[-1] - y) * lean))
        offs = R.cylinder_bands(x1 - x0 + 1, light=0.26)
        for i, x in enumerate(range(x0, x1 + 1)):
            o = offs[i] - (1 if y >= ys[-1] - 2 else 0)
            r = m
            k = base
            if foot and y >= foot[0]:
                r, k = foot[1], 2
            elif band and y in band[0]:
                r, k = band[1], 2 - (1 if band[0].index(y) % 2 else 0)
            s.put(x + dx, y, r[max(0, min(len(r) - 1, k + o))])
            pts.add((x + dx, y))
    return pts


def cup_mouth(s, cx, cy, rx, ry, m, liquid=None, wall=1):
    """The rim seen from above: a ring lit along the back, the inside wall in two tones, or a liquid
    surface (soft ramp, lit at the back left) with one glint."""
    for (x, y) in ellipse_set(cx, cy, rx, ry):
        s.put(x, y, m[5] if y <= cy - 0.5 else m[4])
    inner = ellipse_set(cx, cy + 0.2, rx - 1.5, max(0.8, ry - 1.0))
    if liquid is None:
        for (x, y) in inner:
            s.put(x, y, m[2] if x < cx else m[3])
        return inner
    R.soft_shade(s, inner, liquid, 1, len(liquid) - 2, light=(1.0, 0.6))
    gx = int(cx - rx * 0.45)
    s.put(gx, int(cy), liquid[-1])
    s.put(gx + 1, int(cy), liquid[-1])
    return inner


def rows_of(y0, y1, hw):
    """{y: (x0, x1)} centred on 15.5 with half-width hw(y)."""
    return {y: (int(round(15.5 - hw(y))), int(round(15.5 + hw(y)))) for y in range(y0, y1 + 1)}


def yunomi(m, band=True, liquid=None, foot=True, lean=0.0, rings=False):
    s = Sprite(32)
    rows = rows_of(11, 28, lambda y: 7.5 - max(0, y - 14) * 0.12)
    cup_body(s, rows, m, foot=(26, FOOT) if foot else None, band=((17, 18, 20), BANDR) if band else None, lean=lean)
    if rings:                                                 # throwing rings on raw clay
        for y in (14, 17, 20, 23, 26):
            for x in range(*rows[y]):
                c = s.get(x + int(round((28 - y) * lean)), y)
                if c is not None:
                    s.put(x + int(round((28 - y) * lean)), y, R.step(m, c, -1))
    cup_mouth(s, 15.5 + 17 * lean, 11, 7.6, 2.6, m, liquid)
    return s


def tea_liquid(blend):
    return R.dark_first(TEA[blend])


def lunar_cup():
    """Moon lily tea: a slim celadon cup, a crescent moon brushed on it, silvery tea, three sparkles."""
    s = Sprite(32)
    rows = rows_of(9, 28, lambda y: 4.6 - max(0, y - 24) * 0.3)
    cup_body(s, rows, CELA, foot=(27, FOOT))
    for (x, y) in ((13, 16), (13, 17), (13, 18), (14, 19), (14, 15), (15, 20)):   # crescent moon
        s.put(x, y, R.step(CELA, CELA[5], 0) if y in (15, 20) else C("fff6c8"))
    cup_mouth(s, 15.5, 9, 4.8, 1.6, CELA, tea_liquid("lunar"))
    R.finish_item(s, CELA, FOOT, tea_liquid("lunar"))
    for (x, y) in ((6, 7), (25, 12), (23, 4)):                # four-point sparkles
        s.put(x, y, C("ffffff"))
        for (dx, dy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            s.put(x + dx, y + dy, C("cfe0ff"))
    return s


def hojicha_cup():
    """Hojicha: a squat, wide Hagi cup (pink-beige glaze running thin at the rim), brown tea, one
    thick curl of steam."""
    s = Sprite(32)
    rows = rows_of(15, 27, lambda y: 11.0 - max(0, y - 23) * 0.9)
    cup_body(s, rows, HAGI, foot=(26, FOOT))
    cup_mouth(s, 15.5, 15, 11.0, 3.2, HAGI, tea_liquid("hojicha"))
    R.finish_item(s, HAGI, FOOT, tea_liquid("hojicha"))
    steam(s, 14, 12, 1, h=9, curl=1.6)
    return s


def kakinoha_cup():
    """Persimmon leaf tea: a plain white cup standing on a lacquered wooden saucer, golden tea, and an
    orange persimmon leaf lying on the saucer beside it."""
    s = Sprite(32)
    sauc = ellipse_set(15.5, 26, 13.2, 3.4)
    R.soft_shade(s, sauc, SAUCER, 0, 4, light=(1.0, 1.4))
    for (x, y) in sauc:
        if (x, y - 1) not in sauc:
            s.put(x, y, SAUCER[4])                             # the saucer's lit rim
    cupm = R.soft_ramp("eeece6", 6, spread=0.26, at=3)
    rows = rows_of(13, 25, lambda y: 6.2)
    cup_body(s, rows, cupm)
    cup_mouth(s, 15.5, 13, 6.3, 2.2, cupm, tea_liquid("kakinoha"))
    leafr = R.dark_first(LEAF_P)
    lf = {(x, y) for (x, y) in ellipse_set(24.5, 25, 4.6, 2.0)}
    R.soft_shade(s, lf, leafr, 1, 4)
    for x in range(21, 28):
        s.put(x, 25, leafr[1])                                 # midrib
    s.put(29, 24, leafr[0])                                    # stalk
    R.finish_item(s, SAUCER, cupm, tea_liquid("kakinoha"), leafr)
    return s


def medicinal_bowl():
    """Medicinal tea: a round, rough earthenware bowl on a small foot, murky green tea, and a sprig of
    the healing herb leaning out over the rim."""
    s = Sprite(32)
    rows = rows_of(16, 27, lambda y: 11.5 * max(0.0, 1 - ((y - 15.5) / 13.0) ** 2) ** 0.5)
    cup_body(s, rows, EARTHEN, base=3)
    for (x, y) in ((9, 19), (20, 22), (13, 24), (23, 18)):     # rough grit in the clay
        s.put(x, y, EARTHEN[1])
    for y in (28,):
        for x in range(12, 20):
            s.put(x, y, EARTHEN[1])
    cup_mouth(s, 15.5, 16, 11.5, 3.2, EARTHEN, tea_liquid("medicinal"))
    herb = R.dark_first(LEAF_H)
    for (x, y) in line_pts(13, 16, 8, 5):
        s.put(x, y, herb[1])
    for (cx, cy, ang) in ((9, 6, -2.2), (11, 10, 2.6), (8, 11, -2.6)):
        leaf(s, cx, cy, ang, 3, 1.6, LEAF_H)
    R.finish_item(s, EARTHEN, tea_liquid("medicinal"), herb, LEAF_H)
    return s


def bitter_bowl():
    """Bitter tea: a conical tenmoku bowl, black-brown glaze with rust hare's-fur streaks running down,
    nearly black tea with dregs. No steam."""
    s = Sprite(32)
    rows = rows_of(14, 27, lambda y: 11.5 - (y - 14) * 0.62)
    cup_body(s, rows, TENM, base=2, foot=(27, FOOT))
    for (x0, ln) in ((8, 5), (12, 7), (16, 6), (20, 7), (24, 4)):   # hare's-fur streaks, thin
        for i in range(ln):
            y = 16 + i
            x = int(round(x0 + (15.5 - x0) * i / 14.0))
            if s.get(x, y) in TENM:
                s.put(x, y, HARE[2] if i == 0 else HARE[1])
    cup_mouth(s, 15.5, 14, 11.5, 3.2, TENM, tea_liquid("bitter"))
    for (x, y) in ((12, 14), (17, 15), (19, 14)):
        s.put(x, y, C("2a2008"))                               # dregs
    R.finish_item(s, TENM, HARE, FOOT, tea_liquid("bitter"))
    return s


def tea_cup():
    """Refresh: the empty yunomi. Tall cylinder narrowing a little to the foot, cream glaze in soft
    cylinder bands, the brushed blue band, a clay foot, the rim ring lit along the back."""
    s = yunomi(GLZ)
    R.finish_item(s, GLZ, BANDR, FOOT)
    return s


def unfired_tea_cup():
    """Refresh: the yunomi before firing. Chalky raw clay with throwing rings, no glaze, no band, no foot
    colour, and a dip in the hand-thrown rim."""
    s = yunomi(RAWR, band=False, foot=False, rings=True)
    for (x, y) in ((19, 9), (20, 9), (21, 9)):
        s.put(x, y, None)                                     # a dip in the hand-thrown rim
    R.finish_item(s, RAWR)
    return s


def teapot():
    return pot_icon(CLAYI)


def unfired_teapot():
    return pot_icon(RAWI, unfired=True)


def iron_kettle():
    return kettle_icon()


def tea_cup_of(blend):
    """Refresh: every blend has its own vessel (see the tea family note above)."""
    def sencha():
        s = yunomi(GLZ, liquid=tea_liquid("green"))
        R.finish_item(s, GLZ, BANDR, FOOT, tea_liquid("green"))
        steam(s, 12, 8, 2)
        return s
    return {"green": sencha, "hojicha": hojicha_cup, "kakinoha": kakinoha_cup, "lunar": lunar_cup,
            "medicinal": medicinal_bowl, "bitter": bitter_bowl}[blend]


# ============================================================================ leaves
def leaf(s, cx, cy, ang, ln, wd_, m, curl=0.0):
    """One leaf: a pointed ellipse along ang, shaded, with a midrib. (Pre-refresh; the refreshed medicinal bowl's
    herb sprig still uses it. New leaves use leaf2.)"""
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


def leaf_pts(cx, cy, ang, ln, wd_, curl=0.0):
    """Pixels of a pointed leaf along ang (radians), and its midrib pixels."""
    ca, sa = math.cos(ang), math.sin(ang)
    pts, rib = set(), []
    for y in range(int(cy - ln - 2), int(cy + ln + 3)):
        for x in range(int(cx - ln - 2), int(cx + ln + 3)):
            u = (x - cx) * ca + (y - cy) * sa
            v = -(x - cx) * sa + (y - cy) * ca - curl * (u / ln) ** 2 * wd_
            if abs(u) <= ln and abs(v) <= wd_ * (1 - (u / ln) ** 2) ** 0.8:
                pts.add((x, y))
    for t in range(-ln + 1, ln):
        p = (int(round(cx + t * ca - curl * (t / ln) ** 2 * wd_ * sa)), int(round(cy + t * sa + curl * (t / ln) ** 2 * wd_ * ca)))
        if p in pts:
            rib.append(p)
    return pts, rib


def leaf2(s, cx, cy, ang, ln, wd_, m, curl=0.0, lo=1, hi=4, veins=False):
    """Refresh leaf: soft shading over the leaf from its top-left, a lit edge, a crisp darker midrib and, with
    veins, a few side veins leaning toward the tip."""
    pts, rib = leaf_pts(cx, cy, ang, ln, wd_, curl)
    part(s, pts, m, lo, hi, edge=False)
    for p in rib:
        s.put(*p, m[lo])
    if veins:
        ca, sa = math.cos(ang), math.sin(ang)
        for k, p in enumerate(rib[1:-1]):
            if k % 3 == 1:
                for side in (-1, 1):
                    q = (int(round(p[0] + ca - side * sa * 1.6)), int(round(p[1] + sa + side * ca * 1.6)))
                    if q in pts:
                        s.put(*q, m[lo])
    return pts


ROAST = R.soft_ramp("8c5a2c", 6, spread=0.42)          # hojicha-roasted leaves and stems
PERS = R.soft_ramp("d08236", 6, spread=0.40)           # dried persimmon leaves
PERS2 = R.soft_ramp("b86a2a", 6, spread=0.40)          # the second, browner leaf
LUNL = R.soft_ramp("bcc8ee", 6, spread=0.40, at=3)     # silvered lunar leaves
HERBD = R.soft_ramp("74904c", 6, spread=0.38)          # dried healing herb
TWN = R.soft_ramp("c4a870", 5, spread=0.34)            # twine
SMOKE_R = (C("9a948c"), C("c8c2b8"))                   # roasting smoke: shaded strand, lit strand
MOONC = C("fff2b8")


def sparkle(s, x, y, c=C("ffffff"), arm=C("cfe0ff")):
    s.put(x, y, c)
    for (dx, dy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        s.put(x + dx, y + dy, arm)


def wisp(s, x, y, h, cols, curl=1.3, ph=0.0):
    """One opaque wisp (steam or smoke) rising from (x, y), drawn after the outline: a lit strand with a shaded
    strand beside it on alternate rows."""
    for i in range(h):
        px = x + int(round(math.sin(i * 0.9 + ph) * curl))
        if s.get(px, y - i) is None:
            s.put(px, y - i, cols[1])
        if i % 2 and s.get(px + 1, y - i) is None:
            s.put(px + 1, y - i, cols[0])


HORO = R.soft_ramp("76665a", 6, spread=0.40)             # horoku: unglazed grey-brown earthenware


def roasted_tea():
    """Refresh: hojicha leaves still in the horoku, the shallow clay roasting pan with a hollow handle. The
    roast-brown twisted leaves heap above its rim, lit along their tops, and two curls of roasting smoke rise."""
    s = Sprite(32)
    handle = set(line_pts(22, 21, 29, 15)) | set(line_pts(22, 22, 29, 16)) | set(line_pts(23, 22, 30, 16))
    part(s, handle, HORO, 1, 4)
    pan = {(x, y) for y in range(21, 28) for x in range(32)
           if abs(x - 13.5) <= 11.5 - max(0, y - 23) * 1.4}
    part(s, pan, HORO, 0, 3, light=(1.0, 0.3))
    for x in range(2, 26):                                      # the rim, lit
        if (x, 21) in pan:
            s.put(x, 21, HORO[5] if x < 14 else HORO[4])
    heap = {(x, y) for (x, y) in ellipse_set(13.5, 21, 9.5, 5.5) if y <= 20}
    part(s, heap, ROAST, 0, 3, curve=0.2)
    rng = random.Random(77)
    for k in range(16):                                         # twisted leaf strands over the heap
        x, y = rng.randint(5, 22), rng.randint(16, 20)
        d = rng.choice((-1, 1))
        strand = [(x, y), (x + d, y), (x + 2 * d, y - 1)]
        if all(p in heap for p in strand):
            for n, p in enumerate(strand):
                s.put(*p, ROAST[5] if n == 0 else ROAST[4])
            for p in strand:
                q = (p[0], p[1] + 1)
                if q in heap and q not in strand:
                    s.put(*q, ROAST[1])
    R.finish_item(s, ROAST, HORO)
    wisp(s, 10, 14, 8, SMOKE_R, curl=1.4)
    wisp(s, 17, 13, 7, SMOKE_R, curl=1.2, ph=2.0)
    return s


def dried_persimmon_leaves():
    """Refresh: two big dried kaki leaves laid across each other, orange to russet, veined, stalks out."""
    s = Sprite(32)
    for p in line_pts(3, 28, 6, 25):
        s.put(*p, PERS[1])
    leaf2(s, 12, 18, -0.85, 9, 4.2, PERS, curl=0.3, veins=True)
    for p in line_pts(13, 29, 15, 27):
        s.put(*p, PERS2[1])
    leaf2(s, 21, 19, -1.05, 9, 4.0, PERS2, curl=-0.4, veins=True)
    R.finish_item(s, PERS, PERS2)
    return s


def lunar_tea_leaves():
    """Refresh: moon-lily tea leaves. Three slim silvered leaves fanned up from one stem, a cream crescent moon
    above them and two sparkles."""
    s = Sprite(32)
    for p in line_pts(15, 29, 15, 22):
        s.put(*p, LUNL[1])
    for (cx, cy, a) in ((10, 18, -2.2), (15, 14, -1.57), (21, 18, -0.95)):
        leaf2(s, cx, cy, a, 8, 2.6, LUNL, lo=1, hi=5)
    moon = ellipse_set(26, 6, 3.6, 3.6) - ellipse_set(27.6, 4.8, 3.0, 3.0)
    put_shape(s, moon, MOONC)
    R.finish_item(s, LUNL, (MOONC, C("c8a860")))
    sparkle(s, 5, 7)
    sparkle(s, 28, 15)
    return s


def dried_healing_herb():
    """Refresh: a hanging bundle of dried healing herb. Stems fanning up from a twine binding, dry grey-green
    leaves along them, the cut stem ends below the twine."""
    s = Sprite(32)
    for (x1, y1) in ((8, 6), (12, 4), (16, 3), (20, 4), (24, 6)):
        for p in line_pts(16, 25, x1, y1):
            s.put(*p, HERBD[1])
    for (cx, cy, a) in ((9, 9, -2.3), (12, 13, -2.6), (13, 7, -1.9), (19, 7, -1.2), (20, 13, -0.6), (23, 9, -0.85),
                        (16, 10, -1.57), (14, 17, -2.8), (18, 17, -0.35)):
        leaf2(s, cx, cy, a, 3, 1.6, HERBD, curl=0.4, lo=1, hi=4)
    for p in line_pts(14, 29, 16, 25) + line_pts(16, 29, 16, 25) + line_pts(18, 29, 16, 25):
        s.put(*p, HERBD[2])
    tw = box_set(13, 23, 19, 24)
    part(s, tw, TWN, 1, 4)
    s.put(20, 25, TWN[2])
    s.put(21, 26, TWN[1])
    R.finish_item(s, HERBD, TWN)
    return s


# ============================================================================ baits
HIDEI = R.soft_ramp("38363f", 6, spread=0.50, hue=0.02, sat=0.04)    # Gillian hide
BONEI = R.soft_ramp("e2dac6", 6, spread=0.32, at=3)                  # mask bone and fangs
FLESHI = R.soft_ramp("b24c54", 6, spread=0.38)                       # raw flesh
FATI = R.soft_ramp("eab4ac", 4, spread=0.18)                         # fat marbling
TAGI = R.soft_ramp("d0402e", 5, spread=0.32)                         # red paper tag
VOID = C("0e0c12")                                                   # Hollow eye holes


def gillian_bait():
    """Refresh: a bundle of black Gillian hide with the white Gillian mask on top: long nose spike, two slit
    eyes, and three black spikes out of the hide."""
    s = Sprite(32)
    for (x0, y0, x1, y1) in ((6, 18, 2, 11), (26, 18, 29, 11), (21, 14, 24, 7)):
        sp = set(line_pts(x0, y0, x1, y1)) | set(line_pts(x0 + 1, y0, x1, y1))
        part(s, sp, HIDEI, 1, 4, edge=False)
    lump = ellipse_set(16, 21.5, 12, 7.5)
    part(s, lump, HIDEI, 0, 3, curve=0.2)
    for (x0, y0, x1, y1) in ((7, 23, 12, 26), (19, 26, 25, 22)):   # hide folds: dark crease, lit lip under it
        for (x, y) in line_pts(x0, y0, x1, y1):
            s.put(x, y, HIDEI[0])
            if (x, y + 1) in lump:
                s.put(x, y + 1, HIDEI[3])
    mask = ellipse_set(15.5, 14.5, 7, 4.5)
    part(s, mask, BONEI, 1, 5)
    nose = {(15, 18 + i) for i in range(8)} | {(16, 18 + i) for i in range(4)}
    part(s, nose, BONEI, 2, 4, rim=False)
    for (x, y) in ((11, 14), (12, 14), (13, 15), (18, 15), (19, 14), (20, 14)):
        s.put(x, y, VOID)
    R.finish_item(s, HIDEI, BONEI)
    return s


def adjuchas_bait():
    """Refresh: a slab of raw red Hollow flesh marbled with fat, pinned under a bone jaw whose fangs bite in from
    above, and a drop of reishi-blue running off it."""
    s = Sprite(32)
    flesh = ellipse_set(16, 21, 11.5, 7)
    part(s, flesh, FLESHI, 0, 4, curve=0.2)
    for pts in (((8, 21), (12, 19), (16, 21)), ((17, 24), (21, 22), (25, 23)), ((10, 25), (13, 26))):
        for i in range(len(pts) - 1):
            for (x, y) in line_pts(*pts[i], *pts[i + 1]):
                if (x, y) in flesh:
                    s.put(x, y, FATI[3])
                if (x, y + 1) in flesh:
                    s.put(x, y + 1, FATI[1])
    jaw = box_set(6, 10, 25, 12)
    part(s, jaw, BONEI, 1, 5)
    for k, x in enumerate(range(7, 25, 3)):
        h = 6 if k % 2 == 0 else 4
        fang = {(x, 13 + i) for i in range(h)} | {(x + 1, 13 + i) for i in range(h - 2)}
        part(s, fang, BONEI, 1, 4, edge=False)
    drip = {(20, 28), (20, 29), (21, 29)}
    rei = R.dark_first(REI)
    for p in drip:
        s.put(*p, rei[3] if p == (20, 28) else rei[2])
    R.finish_item(s, FLESHI, FATI, BONEI, rei)
    return s


def keyed_hollow_bait():
    """Refresh: a knobbed bone with a lump of flesh bound to it, and a red paper key-tag tied on by a string."""
    s = Sprite(32)
    bone = set(line_pts(6, 24, 22, 12)) | set(line_pts(6, 25, 22, 13)) | set(line_pts(7, 25, 23, 13))
    for (cx, cy) in ((5, 24), (6, 26), (22, 11), (24, 13)):
        bone |= ellipse_set(cx, cy, 2, 2)
    part(s, bone, BONEI, 1, 5)
    meat = ellipse_set(13, 20, 5, 3.5)
    part(s, meat, FLESHI, 0, 4)
    for x in range(10, 16):
        if (x, 21) in meat:
            s.put(x, 21, FATI[2])
    for p in line_pts(18, 17, 23, 22):
        s.put(*p, TWN[2])
    tag = box_set(21, 22, 28, 29)
    part(s, tag, TAGI, 0, 4)
    s.put(22, 23, TAGI[0])
    for (x, y) in ((24, 25), (25, 25), (26, 25), (25, 26), (25, 27), (24, 28), (26, 28)):
        s.put(x, y, C("2a0808"))
    R.finish_item(s, BONEI, FLESHI, TAGI, TWN)
    return s


# ============================================================================ tools and artefacts
PINI = R.soft_ramp("c8404c", 6, spread=0.36)            # pincushion silk
WOODI = R.soft_ramp("9a6a3c", 6, spread=0.36)           # wooden base and spool
THR = R.soft_ramp("3c64c8", 5, spread=0.40)             # blue thread
STEELI = R.soft_ramp("b8c0cc", 4, spread=0.40)          # needle
CAJAI = R.soft_ramp("2c2a34", 6, spread=0.55, hue=0.02, sat=0.04)


def sewing_kit():
    """Refresh: a red silk pincushion on a little wooden stand, quilted in segments, with a needle stuck in it,
    and a spool of blue thread beside it trailing a loose end."""
    s = Sprite(32)
    spool = box_set(22, 17, 29, 26)
    part(s, spool, THR, 0, 4, light=(1.0, 0.0))
    for y in range(18, 26, 2):
        for x in range(23, 29):
            s.put(x, y, R.step(THR, s.get(x, y), -1))
    for y in (15, 16, 27, 28):
        for x in range(21, 31):
            s.put(x, y, WOODI[4] if y in (15, 27) else WOODI[2])
    base = box_set(4, 25, 20, 28)
    part(s, base, WOODI, 1, 4)
    cush = {(x, y) for (x, y) in ellipse_set(12, 20, 8.5, 6) if y <= 24}
    part(s, cush, PINI, 0, 4, curve=0.2)
    for ang in (-2.4, -1.57, -0.75):                          # quilting seams from the button
        for i in range(1, 9):
            p = (int(round(12 + i * math.cos(ang))), int(round(20 + i * 0.7 * math.sin(ang))))
            if p in cush:
                s.put(*p, PINI[1])
    s.put(12, 20, PINI[5])
    for p in line_pts(7, 8, 15, 18):
        s.put(*p, STEELI[3])
    s.put(7, 8, STEELI[1])
    for p in line_pts(18, 10, 15, 17):                         # a pin with a yellow head
        s.put(*p, STEELI[2])
    s.put(18, 10, C("f0c840"))
    s.put(19, 10, C("f0c840"))
    for p in line_pts(21, 22, 17, 24):
        s.put(*p, THR[3])
    R.finish_item(s, THR, WOODI, PINI, STEELI, (C("f0c840"), C("b08a20")))
    return s


def caja_negacion():
    """Refresh: a small black lidded box in three-quarter view. Each face softly lit (top palest, right darkest),
    a lit near edge, the lid line running round it in gold with a gold clasp at the front corner, and a gold
    diamond inlaid on the lid (it opens into a Negacion beam)."""
    s = Sprite(32)
    top = {(x, y) for y in range(6, 15) for x in range(4, 29) if abs(x - 16) * 0.5 + abs(y - 10.5) <= 6.4}
    left = {(x, y) for x in range(4, 17) for y in range(10, 29) if y >= 10.5 + (x - 4) * 0.5 - 0.1 and y <= 23 + (x - 4) * 0.5}
    right = {(x, y) for x in range(16, 29) for y in range(10, 29) if y >= 10.5 + (28 - x) * 0.5 - 0.1 and y <= 23 + (28 - x) * 0.5}
    left -= top
    right -= top | left
    part(s, left, CAJAI, 1, 3, light=(1.0, 0.6), edge=False)
    part(s, right, CAJAI, 0, 1, light=(1.0, 0.6), rim=False, edge=False)
    part(s, top, CAJAI, 3, 5, edge=False)
    ng = R.dark_first(NEG)
    for x in range(4, 17):                                     # lid line, lit on the left face
        s.put(x, int(round(13.5 + (x - 4) * 0.5)), ng[3])
    for x in range(16, 29):
        s.put(x, int(round(13.5 + (28 - x) * 0.5)), ng[1])
    for y in range(17, 29):                                    # the near vertical edge, lit
        if (16, y) in left:
            s.put(15, y, CAJAI[4])
    for (x, y) in ((15, 19), (16, 19), (15, 20), (16, 20), (15, 21), (16, 21)):   # clasp
        s.put(x, y, ng[4] if x == 15 else ng[2])
    s.put(15, 21, ng[1])
    dia = {(x, y) for (x, y) in top if abs(x - 16) * 0.5 + abs(y - 10.5) <= 3.2}
    inner = {(x, y) for (x, y) in top if abs(x - 16) * 0.5 + abs(y - 10.5) <= 2.1}
    for (x, y) in dia - inner:
        s.put(x, y, ng[4] if y < 10.5 else ng[2])
    R.finish_item(s, CAJAI, ng)
    return s


SEKI = R.soft_ramp("d6d2de", 6, spread=0.34, hue=0.04, sat=0.06, at=3)   # sekkiseki, chalk white, lilac shade
RSIL = R.soft_ramp("9eacc0", 6, spread=0.46, hue=0.02, sat=0.05)         # raw soul silver
SILI = R.soft_ramp("c6d2e4", 6, spread=0.46, at=3)                        # refined soul silver


def raw_sekkiseki():
    """Refresh: a raw sekkiseki block knocked from the seam: an angular, flat-faced chunk standing on end, its
    broken top face palest, the front face chalk white with layered strata, the side face in lilac shadow, and
    a jagged broken crown."""
    s = Sprite(32)
    topf = poly_set([(9, 8), (16, 4), (24, 7), (17, 11)])
    front = poly_set([(9, 9), (17, 12), (17, 29), (8, 25)])
    side = poly_set([(17, 12), (24, 8), (25, 24), (17, 29)])
    for (x, y) in ((11, 7), (12, 6), (19, 5), (20, 5), (22, 6)):  # the jagged crown
        topf.add((x, y))
    front -= topf
    side -= topf | front
    part(s, side, SEKI, 0, 1, light=(1.0, 0.4), rim=False)
    part(s, front, SEKI, 2, 4, light=(1.0, 0.4), edge=False)
    part(s, topf, SEKI, 4, 5, edge=False)
    for k in range(4):                                         # strata across the front and side
        for x in range(8, 26):
            y = 14 + k * 4 + (int(round((x - 8) * 0.45)) if x < 17 else int(round(4 - (x - 17) * 0.5)))
            for (sh, d) in ((front, -1), (side, -1)):
                if (x, y) in sh and (x, y + 1) in sh:
                    s.put(x, y, R.step(SEKI, s.get(x, y), d))
    for y in range(12, 29):                                    # the lit edge where front meets side
        if (17, y) in side:
            s.put(17, y, SEKI[4])
    for y in range(32):                                        # close pinholes between the faces
        for x in range(32):
            if s.get(x, y) is None and all(s.get(x + dx, y + dy) for (dx, dy) in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                s.put(x, y, s.get(x - 1, y))
    R.finish_item(s, SEKI)
    return s


def raw_soul_silver():
    """Refresh: raw soul silver as a cluster of five small rounded nuggets heaped together, each blue-grey
    metal with a near-white glint at its top-left and a shaded seam where it sits on the next."""
    s = Sprite(32)
    for (cx, cy, r) in ((11, 15, 3.6), (19, 13, 4.0), (24, 19, 3.4), (8, 22, 3.8), (16, 21, 4.6)):
        n = ellipse_set(cx, cy, r, r * 0.9)
        part(s, n, RSIL, 0, 5, curve=0.4)
        for (x, y) in n:
            if (x + 1, y + 1) not in n and (x, y + 1) not in n:
                s.put(x, y, RSIL[0])
        gx, gy = int(round(cx - r * 0.4)), int(round(cy - r * 0.45))
        s.put(gx, gy, C("ffffff"))
        s.put(gx + 1, gy, RSIL[5])
    R.finish_item(s, RSIL)
    return s


def soul_silver_ingot():
    """Refresh: a cast soul silver bar seen from the front, wide at the foot and narrow at the top like a mint
    bar: a pale top face, a front face lit from the left, a stamped ring in the middle, and a sparkle."""
    s = Sprite(32)
    front = poly_set([(6, 15), (26, 15), (29, 23), (3, 23)])
    top = poly_set([(9, 10), (23, 10), (26, 14), (6, 14)])
    part(s, front, SILI, 0, 3, light=(1.0, 0.2))
    part(s, top, SILI, 3, 5, light=(1.0, 0.3))
    for x in range(6, 27):
        s.put(x, 14, SILI[5])                                    # the lit front edge of the top
    ring = ellipse_set(16, 19, 3.2, 2.2) - ellipse_set(16, 19, 2.0, 1.1)
    for (x, y) in ring:
        s.put(x, y, R.step(SILI, s.get(x, y), -1 if x + y < 35 else 1))
    R.finish_item(s, SILI)
    sparkle(s, 8, 8)
    return s


def negacion_crystal():
    """Refresh: a single Negacion crystal cut as a double point (an octahedron) stood on end: four facets lit
    from the top-left (pale gold upper-left, deep amber lower-right), a crisp girdle, and two sparkles."""
    s = Sprite(32)
    ng = R.dark_first(NEG)
    gem = poly_set([(16, 3), (25, 15), (16, 29), (7, 15)])
    for (x, y) in gem:
        upper = y < 15 + (x - 16) * 0.15
        leftside = x < 16
        k = (5 if leftside else 3) if upper else (3 if leftside else 1)
        if upper and leftside and (x - 7) + (y - 3) > 22:
            k = 4
        if not upper and not leftside and (x - 16) + (y - 15) > 10:
            k = 0
        s.put(x, y, ng[k])
    for x in range(8, 25):
        y = int(round(15 + (x - 16) * 0.15))
        if (x, y) in gem:
            s.put(x, y, ng[4] if x < 16 else ng[2])
    for y in range(5, 28):
        if (16, y) in gem:
            s.put(16, y, ng[4] if y < 15 else ng[2])
    R.finish_item(s, ng)
    sparkle(s, 6, 6, arm=C("fff0a0"))
    sparkle(s, 26, 25, arm=C("fff0a0"))
    return s


# ============================================================================ block tiles
N16 = 16
STONE_R = R.soft_ramp("7f7f7f", 6, spread=0.30, hue=0.02, sat=0.04)   # refresh: plain stone for ores
DEEP_R = R.soft_ramp("4a4a53", 6, spread=0.34, hue=0.03, sat=0.05)    # refresh: deepslate, cool dark grey
K = R.CHUNKS


def stone_refresh(seed=11):
    """Refresh (soft style) of stone_base: the plain grey stone every overworld ore sits in. Soft blotches
    over five close shades and a few single-pixel steps. Every overworld ore uses the same stone (seed 11)."""
    t = R.soft_tile(STONE_R, seed, shades=(0, 1, 2, 3, 4), weights=(1, 3, 5, 3, 1),
                    octaves=((1.0, 8), (0.6, 4), (0.3, 2)))
    R.dots(t, STONE_R, seed + 1, 5)
    return t


def deepslate_refresh(seed=12):
    """Refresh: deepslate the way the 2021 texture reads, dark cool grey in soft layers. A smooth field bent
    into three wavy horizontal beds, quantised onto five close shades, and a few single-pixel steps."""
    f = R.field(seed, N16, ((1.0, 8), (0.5, 4)))
    vals = {(x, y): math.sin(2 * math.pi * 3 * (y + 0.9 * math.sin(2 * math.pi * x / 16 + 1.3)) / 16) * 0.55
            + (f[(x, y)] - 0.5) * 1.1 for y in range(N16) for x in range(N16)}
    t = R.quantise(R.Tile(N16), vals, DEEP_R, (0, 1, 2, 3, 4), (1, 3, 5, 4, 2))
    R.dots(t, DEEP_R, seed + 1, 4)
    return t


def chunk_ramp(light_first, pick):
    """The five ore shades X, D, M, L, H picked from a light-first art3 ramp (indices into its dark-first flip)."""
    r = R.dark_first(light_first)
    return [r[i] for i in pick]


REI5 = chunk_ramp(REI, (0, 1, 2, 3, 5))
SILV5 = chunk_ramp(SILV, (0, 1, 2, 3, 5))
SEKK5 = chunk_ramp(SEKK, (0, 1, 2, 3, 5))

# ore piece layouts: reishi grows as upright prisms and shards, soul silver as flat nuggets and flakes,
# sekkiseki as squat white blocks of stone
SLAB = [".ssss.", "sHLLMs", "sLMMDs", ".sDDXs", "..sss."]
LUMP = [".sss.", "sHLMs", "sLMDs", "sMDXs", ".sss."]
REISHI_PIECES = [(1, 1, K["prism"]), (9, 0, K["shard"]), (5, 7, K["gem"]), (12, 9, K["prism"]), (1, 11, K["flake"])]
REISHI_DEEP = [(2, 2, K["shard"]), (10, 1, K["prism"]), (6, 8, K["prism"]), (13, 10, K["gem"]), (0, 12, K["flake"])]
SILVER_PIECES = [(2, 2, K["nugget"]), (10, 1, K["flake"]), (6, 8, K["flake"]), (11, 10, K["nugget"]), (1, 12, K["flake"])]
SILVER_DEEP = [(1, 1, K["flake"]), (9, 3, K["nugget"]), (3, 8, K["nugget"]), (12, 10, K["flake"]), (6, 12, K["flake"])]


def reishi_ore():
    """Refresh (soft style): five chunky pale-cyan Reishi crystals (two prisms, a shard, a gem, a flake) set
    into plain stone, each lit white at its top-left and deep blue at its foot, in a dark stone socket."""
    t = stone_refresh(11)
    rei = R.dark_first(REI)                   # 0 deep blue .. 5 white
    R.ore_chunks(t, [(1, 1, K["prism"]), (9, 0, K["shard"]), (5, 7, K["gem"]), (12, 9, K["prism"]), (1, 11, K["flake"])],
                 [rei[0], rei[1], rei[2], rei[3], rei[5]], STONE_R[0])
    return t


def deepslate_reishi_ore():
    """Refresh: the reishi prisms and shards in deepslate, a new layout, in a socket of the deepslate's darkest shade."""
    return R.ore_chunks(deepslate_refresh(12), REISHI_DEEP, REI5, DEEP_R[0])


def soul_silver_ore():
    """Refresh: flat blue-white soul silver nuggets and flakes in the same plain stone as reishi ore."""
    return R.ore_chunks(stone_refresh(11), SILVER_PIECES, SILV5, STONE_R[0])


def deepslate_soul_silver_ore():
    return R.ore_chunks(deepslate_refresh(14), SILVER_DEEP, SILV5, DEEP_R[0])


def sekkiseki_ore():
    """Refresh: three squat blocks of chalk-white sekkiseki with lilac shadows, set into plain stone."""
    return R.ore_chunks(stone_refresh(11), [(1, 1, SLAB), (9, 5, LUMP), (3, 9, LUMP), (11, 11, SLAB)],
                        SEKK5, STONE_R[0])


def negacion_ore():
    """Refresh (soft style): chunky amber-gold Negacion nuggets set into hueco_rock, each lit pale at its
    top-left and dark amber at its foot, in a dark rock socket."""
    s = B.hueco_rock()
    ng = R.dark_first(NEG)
    R.ore_chunks(s, [(2, 1, K["nugget"]), (10, 4, K["gem"]), (5, 10, K["nugget"]), (13, 12, K["flake"])],
                 [ng[0], ng[1], ng[3], ng[4], ng[5]], B.HUECO_ROCK[0])
    return s


def facets(ramp_, seed, sites, glints, squash=(1.0, 1.15), levels=(1, 2, 2, 3), seam=0):
    """Packed crystal faces (amethyst-block style): a wrapped Voronoi of facets, each split in a lit and
    a shaded half, a lit top-left lip, a shaded bottom-right lip and a dark seam
    between facets. Each facet is cut in two along a line through its centre: the half toward the light
    one shade lighter. glints = [(x, y)] get a two-pixel white glint. ramp_ dark..light, 6 shades."""
    rng = random.Random(seed)
    pts = [(rng.uniform(0, 16), rng.uniform(0, 16), squash[0], squash[1]) for _ in range(sites)]
    own, gap = R._wrapped_voronoi(pts, N16)
    dirs = [(math.cos(a), math.sin(a)) for a in (rng.uniform(0.6, 2.6) for _ in range(sites))]
    lvl0 = [rng.choice(levels) for _ in range(sites)]
    t = R.Tile(N16)
    for y in range(N16):
        for x in range(N16):
            k = own[y][x]
            if gap[y][x] < 0.45:
                t.put(x, y, ramp_[seam])
                continue
            sx, sy = pts[k][0], pts[k][1]
            dx = ((x - sx + 8) % 16) - 8
            dy = ((y - sy + 8) % 16) - 8
            v = lvl0[k] + (0 if dx * dirs[k][0] + dy * dirs[k][1] > 0.5 else 1)
            up, left = own[(y - 1) % 16][x], own[y][(x - 1) % 16]
            if up != k or left != k or gap[(y - 1) % 16][x] < 0.45 or gap[y][(x - 1) % 16] < 0.45:
                v += 1
            elif own[(y + 1) % 16][x] != k or own[y][(x + 1) % 16] != k:
                v -= 1
            t.put(x, y, ramp_[max(1, min(4, v))])
    for (x, y) in glints:
        t.put(x, y, C("ffffff"))
        t.put(x + 1, y + 1, ramp_[5])
    return t


def reishi_crystal_block():
    """Refresh: packed pale-cyan facets, each lit its own way, dark blue seams, three white glints."""
    return facets(R.dark_first(REI), 7, 7, [(3, 2), (11, 6), (6, 11)])


def negacion_crystal_block():
    """Refresh: fewer, bigger amber facets than the reishi block (Negacion grows coarse), two glints."""
    return facets(R.dark_first(NEG), 5, 5, [(4, 3), (12, 10)], squash=(1.15, 1.0), levels=(2, 2, 3), seam=1)


SILB = R.soft_ramp("c4cede", 6, spread=0.40, hue=0.02, sat=0.05, at=3)    # soul silver block, 0 deep .. 5 lit


def soul_silver_block():
    """Refresh: a storage block of soul silver in the manner of the vanilla metal blocks. One plate softly lit
    from the top-left inside a crisp lit/shaded frame, two brushed bands across it (a lit row over a shaded
    row), a rivet in each corner and one polish glint."""
    s = R.Tile(N16)
    f = fld(41)
    vals = {(x, y): -(x + y) / 30.0 + f[(x, y)] * 0.25 for y in range(1, 15) for x in range(1, 15)}
    R.quantise(s, vals, SILB, (2, 3, 4), (3, 4, 3))
    for y in (5, 10):
        for x in range(2, 14):
            s.put(x, y, R.step(SILB, s.get(x, y), 1))
            s.put(x, y + 1, R.step(SILB, s.get(x, y + 1), -1))
    for i in range(N16):
        s.put(i, 0, SILB[5])
        s.put(0, i, SILB[5])
        s.put(i, 15, SILB[0])
        s.put(15, i, SILB[0])
    for i in range(1, 15):
        s.put(i, 14, SILB[1])
        s.put(14, i, SILB[1])
    s.put(15, 0, SILB[3])
    s.put(0, 15, SILB[3])
    for (x, y) in ((2, 2), (12, 2), (2, 12), (12, 12)):         # rivets: lit head, shaded foot
        s.put(x, y, SILB[5])
        s.put(x + 1, y + 1, SILB[1])
    for (x, y) in ((4, 3), (5, 3), (4, 4)):
        s.put(x, y, C("ffffff"))
    return s


RAWB = R.soft_ramp("9ca6b4", 6, spread=0.36, hue=0.03, sat=0.04)


def raw_soul_silver_block():
    """Refresh: raw soul silver packed into lumps (vanilla raw iron block style): rounded lumps with lit tops and
    shaded undersides in dark gaps, a few bright metal flecks."""
    t = R.stone_cells(RAWB, 31, sites=5, mortar=0, squash=(1.0, 1.1), face_shades=(2, 3, 4), mortar_w=0.6)
    R.dots(t, RAWB, 32, 7, k=(2,), where=lambda x, y: t.get(x, y) not in (RAWB[1],))
    return t


def negacion_lamp():
    """Refresh (soft style): gold-bound lamp. Dark iron frame, a solid gold bezel (lit top-left, shaded
    bottom-right), a gold cross mullion with studs at the corners, and four panes of amber light that glow
    out from the lamp's centre in five soft steps, palest where the panes meet."""
    ng = R.dark_first(NEG)                    # 0 dark amber .. 5 pale
    ir = R.dark_first(IRON)
    s = R.Tile(N16)
    vals = {(x, y): -math.hypot(x - 7.5, y - 7.5) for y in range(2, 14) for x in range(2, 14)}
    R.quantise(s, vals, ng, (1, 2, 3, 4, 5), (2, 3, 3, 2, 1))
    for i in range(N16):
        s.put(i, 0, ir[3])
        s.put(0, i, ir[3])
        s.put(i, 15, ir[0])
        s.put(15, i, ir[0])
    for i in range(1, 15):
        s.put(i, 1, ng[4])
        s.put(1, i, ng[4])
        s.put(i, 14, ng[1])
        s.put(14, i, ng[1])
    s.put(14, 1, ng[2])
    s.put(1, 14, ng[2])
    for i in range(2, 14):                                    # cross mullion: lit left/top, shaded right/bottom
        s.put(7, i, ng[3])
        s.put(8, i, ng[1])
        s.put(i, 7, ng[3])
        s.put(i, 8, ng[1])
    s.put(7, 7, ng[4])
    s.put(8, 8, ng[1])
    s.put(8, 7, ng[2])
    s.put(7, 8, ng[2])
    for (x, y) in ((2, 2), (13, 2), (2, 13), (13, 13)):          # corner studs
        s.put(x, y, ng[5])
    return s


# ---- small model textures (the models sample them with block-coordinate UVs; see batch6_data.py)
IRN = R.soft_ramp("4c505a", 6, spread=0.36, hue=0.02, sat=0.05)          # cast iron, 0 deep .. 5 lit
CLY = R.soft_ramp("b4643a", 6, spread=0.30)                              # tokoname clay
GLZB = R.soft_ramp("e6dfcc", 6, spread=0.26, at=3)                       # cream glaze (as the cup icon)
HID = R.soft_ramp("2c2a33", 6, spread=0.45, hue=0.02, sat=0.04)           # Gillian hide
BON = R.soft_ramp("ddd4c0", 6, spread=0.26, at=3)                         # mask bone
FLS = R.soft_ramp("a0404a", 6, spread=0.34)                               # raw flesh
TAGP = R.soft_ramp("c8362c", 6, spread=0.28)                              # red paper tag
TEAL = R.soft_ramp("7e9e3a", 6, spread=0.30)                              # steeping tea
LEAFB = R.soft_ramp("4e7a26", 6, spread=0.34)                             # wet tea leaves
OCT = ((1.0, 8), (0.7, 4))                                                # soft blotches, no long streaks


def even_seed(seed, octaves=OCT):
    """The first seed from `seed` up whose field is about as busy across as down, so a tile's blotches do not
    line up into stripes (a 2x2 lattice can fall that way)."""
    while True:
        f = R.field(seed, N16, octaves)
        gx = sum(abs(f[(x, y)] - f[((x + 1) % 16, y)]) for x in range(16) for y in range(16))
        gy = sum(abs(f[(x, y)] - f[(x, (y + 1) % 16)]) for x in range(16) for y in range(16))
        if 0.8 < gx / gy < 1.25:
            return seed
        seed += 1000


def fld(seed):
    return R.field(even_seed(seed), N16, OCT)


def soft(ramp_, seed, shades, weights):
    """A soft tile like R.soft_tile, from an even field."""
    return R.quantise(R.Tile(N16), fld(seed), ramp_, shades, weights)


def iron_kettle_body():
    """Refresh: arare cast iron. Soft dark iron lit toward the top, rows of raised hobnails (a lit pixel with
    its shaded foot below-right), offset on alternate rows."""
    f = fld(51)
    t = R.quantise(R.Tile(N16), {(x, y): f[(x, y)] * 0.6 - y / 22.0 for y in range(N16) for x in range(N16)},
                   IRN, (0, 1, 2), (2, 4, 2))
    for y in range(1, 16, 3):
        for x in range(((y // 3) % 2) * 2, 16, 4):
            t.put(x, y, IRN[5] if y < 8 else IRN[4])
            t.put(x + 1, y + 1, IRN[0])
            t.put(x, y + 1, IRN[1])
    return t


def iron_kettle_iron():
    """Refresh: plain cast iron for the foot, lid, spout and bail. Soft mottle, a lit lip along the top rows and
    a faint arare grid (one shade up, every 4 px on every third row) to match the body."""
    t = soft(IRN, 53, (1, 2, 3), (2, 4, 2))
    for y in range(2, 16, 3):
        for x in range(((y // 3) % 2) * 2, 16, 4):
            t.put(x, y, R.step(IRN, t.get(x, y), 1))
    for x in range(N16):
        t.put(x, 0, IRN[4])
        t.put(x, 1, IRN[3])
    return t


def teapot_clay():
    """Refresh: smooth tokoname red clay. A soft warm mottle, one incised line round the belly (row 13, where
    the model's body shows it) with its lit lower lip, a few darker iron-spot pixels."""
    t = soft(CLY, 55, (1, 2, 3, 4), (2, 4, 4, 2))
    for x in range(N16):
        t.put(x, 13, CLY[0])
        t.put(x, 14, CLY[4])
    R.dots(t, CLY, 56, 5, k=(-2,), where=lambda x, y: y not in (13, 14))
    return t


def teapot_leaf():
    """Refresh: steeping tea seen under the lifted lid. Green tea liquor in soft steps, with unrolled tea leaves
    floating in it (dark leaf, lit edge on its top-left, a midrib)."""
    f = fld(57)
    t = R.quantise(R.Tile(N16), f, TEAL, (1, 2, 3, 4), (2, 4, 4, 2))
    for (cx, cy, dx, dy) in ((3, 3, 1, 0), (10, 2, 1, 1), (6, 9, 1, -1), (13, 11, 0, 1), (1, 13, 1, 0)):
        pts = set()
        for i in range(-2, 3):
            pts.add((cx + dx * i, cy + dy * i))
            if abs(i) < 2:
                pts.add((cx + dx * i - dy, cy + dy * i + dx))
        for (x, y) in pts:
            t.put(x, y, LEAFB[2])
        for (x, y) in pts:
            if (x - 1, y) not in pts or (x, y - 1) not in pts:
                t.put(x, y, LEAFB[4])
        for i in range(-1, 2):
            t.put(cx + dx * i, cy + dy * i, LEAFB[1])
    return t


def tea_cup_block():
    """Refresh: the placed cup's cream glaze. Soft glaze, and the brushed blue band where the cup's 3 px wall
    shows it (rows 12-14: lit rim row, band, glaze); the foot row a clay tone."""
    band = R.dark_first(BAND)
    f = fld(60)
    t = R.quantise(R.Tile(N16), f, GLZB, (2, 3, 4), (2, 4, 2))
    for x in range(N16):
        t.put(x, 12, GLZB[5])
        t.put(x, 13, band[2] if x % 4 else band[1])
        t.put(x, 14, GLZB[2])
        t.put(x, 15, FOOT[2])
    return t


def tea_cup_inside():
    """Refresh: the inside of the cup, the glaze a step deeper, softly mottled."""
    return soft(GLZB, 62, (1, 2, 3), (2, 4, 2))


def gillian_bait_hide():
    """Refresh: black Gillian hide. Soft dark folds with a lit top edge on each ridge, no speckle."""
    f = fld(63)
    vals = {(x, y): math.sin(2 * math.pi * 2 * (y + 1.2 * math.sin(2 * math.pi * x / 16)) / 16) * 0.6 + f[(x, y)]
            for y in range(N16) for x in range(N16)}
    t = R.quantise(R.Tile(N16), vals, HID, (0, 1, 2, 3, 4), (1, 3, 4, 3, 1))
    return t


def gillian_bait_mask():
    """Refresh: Hollow mask bone. Soft off-white with two fine hairline cracks (dark line, lit lower lip)."""
    t = soft(BON, 66, (2, 3, 4, 5), (1, 4, 4, 2))
    for path in (((2, 4), (5, 6), (6, 9)), ((11, 10), (13, 12), (14, 15))):
        for i in range(len(path) - 1):
            for (x, y) in line_pts(*path[i], *path[i + 1]):
                t.put(x, y, BON[0])
                if t.get(x, y + 1) not in (BON[0],):
                    t.put(x, y + 1, BON[5])
    return t


def adjuchas_bait_fang():
    """Refresh: fang ivory in growth ridges every 5 rows, each ridge a lit row over a shaded groove."""
    f = fld(67)
    t = R.quantise(R.Tile(N16), f, BON, (2, 3, 4), (2, 4, 2))
    for y in range(N16):
        if y % 5 == 4:
            for x in range(N16):
                t.put(x, y, BON[1])
                t.put(x, y + 1, BON[5])
    return t


def adjuchas_bait_flesh():
    """Refresh: raw red flesh with pale fat marbling (crisp streaks, lit on top) and darker sinew."""
    f = fld(68)
    t = R.quantise(R.Tile(N16), f, FLS, (1, 2, 3, 4), (2, 4, 4, 2))
    fat = R.soft_ramp("e8b4a8", 4, spread=0.2)
    for pts in (((0, 3), (4, 2), (8, 4)), ((9, 9), (12, 8), (15, 10)), ((2, 12), (5, 13), (7, 12))):
        for i in range(len(pts) - 1):
            for (x, y) in line_pts(*pts[i], *pts[i + 1]):
                t.put(x, y, fat[3])
                t.put(x, y + 1, fat[1])
    R.dots(t, FLS, 69, 4, k=(-2,))
    return t


def keyed_bait_tag():
    """Refresh: a red paper tag. Soft paper, a darker torn foot row, and three brushed ink glyphs down the middle."""
    t = soft(TAGP, 71, (2, 3, 4), (2, 4, 2))
    ink_ = C("2a0808")
    glyphs = [["#.##", "####", ".#.#"], ["###.", "..#.", "####"], ["#..#", ".##.", "##.#"]]
    for k, g in enumerate(glyphs):
        for j, r in enumerate(g):
            for i, ch in enumerate(r):
                if ch == "#":
                    t.put(6 + i, 3 + k * 4 + j, ink_)
    for x in range(N16):
        t.put(x, 15, TAGP[1])
        t.put(x, 0, TAGP[5])
    return t


# ---- effect icon
def negacion_effect():
    """Refresh, 18x18: a column of Negacion light, palest at its top and centre, with a dark figure held inside,
    in a gold frame lit top-left; all opaque."""
    s = Sprite(18)
    ng = R.dark_first(NEG)
    box = {(x, y) for y in range(1, 17) for x in range(3, 15)}
    vals = {(x, y): -abs(x - 8.5) * 1.4 - y * 0.35 for (x, y) in box}
    R.quantise(s, vals, ng, (2, 3, 4, 5), (2, 3, 3, 2))
    for y in range(1, 17):
        s.put(3, y, ng[4])
        s.put(14, y, ng[1])
    for x in range(3, 15):
        s.put(x, 1, ng[5])
        s.put(x, 16, ng[1])
    fig = ellipse_set(8.5, 5, 1.4, 1.4) | box_set(8, 7, 9, 12) | set(line_pts(7, 8, 6, 11)) | set(line_pts(10, 8, 11, 11)) \
        | {(8, 13), (8, 14), (9, 13), (9, 14)}
    put_shape(s, fig, C("3a2608"))
    R.finish_item(s, ng)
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
