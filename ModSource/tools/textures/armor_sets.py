"""Armour icons (32x32) for the faction and expansion sets.

    python ModSource/tools/textures/armor_sets.py

Sets (equipment asset -> pieces):
  quincy_uniform     quincy_mantle (head hood), quincy_tunic, quincy_trousers
  captains_haori     captains_haori (chest only)
  royal_guard_robes  royal_guard_robe, royal_guard_hakama, royal_guard_zori
  arrancar_uniform   arrancar_jacket, arrancar_hakama
  academy_uniform    academy_kosode, academy_hakama
  hollow_bone        bone_helm, bone_cuirass, bone_greaves, bone_sabatons
  onmitsukido        onmitsu_hood, onmitsu_garb, onmitsu_leggings, onmitsu_tabi
  kido_corps         kido_hood, kido_robe, kido_sash
  adjuchas_hide      adjuchas_mask, adjuchas_mantle, adjuchas_leggings, adjuchas_claws

The worn equipment layers of every set (and the leggings / footwear icons) are drawn
by garments.py; this script draws the head, chest and the remaining icons, then calls
garments to write the layers, the leg/foot icons and tools/preview/armor_new.png.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pixlib import *  # noqa: E402,F401,F403
from PIL import Image  # noqa: E402

import garments  # noqa: E402

# ----------------------------------------------------------------------------- palettes
BLK = ramp("4a4a56", "2c2c34", "1c1c22", "101014")          # Shihakusho black: h m d k
WHT = ramp("ffffff", "eeeef0", "cfd0d8", "a6a8b4")          # white cloth
BONE = ramp("ffffff", "efe9dc", "d2cbbb", "a49c8a")
GOLD = ramp("fff2a0", "f0c848", "c8961c", "86600e")
QBLUE = ramp("7ab4ff", "3a7ae0", "2452a8", "16326e")         # Quincy blue
ABLUE = ramp("6a8ce0", "3a5cb8", "26408a", "182a5c")         # Academy blue
VIOL = ramp("8a6ab8", "5e4290", "422c6a", "2a1a46")          # Royal violet
HIDE = ramp("7e8796", "5c6474", "424856", "2a2e38")          # Adjuchas ash hide
LEATH = ramp("6e5a4a", "4e3e32", "382c24", "221a14")
YEL = ramp("ffe680", "f0c030", "c08a10", "7a5408")            # Onmitsukido obi
RED = ramp("f05a4a", "c42a2a", "8a1414", "520a0a")
SKIN_EYE = C("08080a")


def fur(gx, gy, pal, seed=0):
    """Shaggy hide: hashed noise with short darker vertical strands."""
    h = ((gx * 73856093) ^ (gy * 19349663) ^ (seed * 83492791)) & 0xffff
    k = (h >> 3) % 9
    if (gx * 31 + seed) % 5 == 0 and gy % 3 != 0:
        return pal[2]
    return pal[0] if k == 0 else pal[2] if k in (1, 2) else pal[1]


# ============================================================================= item icons
OUT_DARK = C("060608")
OUT_WHITE = C("3a3a46")


def robe_icon(cl, under=None, lapel=None, sash=None, cuff=None, vfill=None, outline=OUT_DARK):
    """Kosode front view (same cut as shihakusho_kosode). cl = cloth ramp h m d k;
    under = under-collar (light, shade); lapel = lapel colour beside the V; sash =
    (light, shade); cuff = sleeve-end colour; vfill = colour inside the V."""
    s = Sprite(32)
    P = {"h": cl[0], "m": cl[1], "d": cl[2], "k": cl[3]}
    under = under or (WHT[0], WHT[2])
    sash = sash or (WHT[0], WHT[2])
    vfill = vfill or cl[3]

    def lx(y):
        return 12 + (y - 3) * 0.3

    def rx(y):
        return 19 - (y - 3) * 0.3

    for y in range(2, 29):
        for x in range(1, 31):
            body = 9 <= x <= 22 and 4 <= y <= 27
            sleeve = (2 <= x <= 8 or 23 <= x <= 29) and 5 <= y <= 22 and not (x in (2, 29) and y == 22)
            shoulder = 4 <= y <= 5 and 3 <= x <= 28
            collar_back = 2 <= y <= 3 and 12 <= x <= 19
            if not (body or sleeve or shoulder or collar_back):
                continue
            c = P["m"]
            if collar_back:
                c = P["h"] if y == 2 else vfill
            if sleeve and not body:
                if x in (2, 23):
                    c = P["h"]
                elif x in (8, 29) or y == 22:
                    c = P["d"]
                elif x in (5, 26) and 9 <= y <= 20:
                    c = P["d"]
                elif x in (4, 25) and 9 <= y <= 20:
                    c = P["h"]
                if cuff is not None and y in (20, 21):
                    c = cuff[0] if y == 20 else cuff[1]
            if body:
                if x == 9:
                    c = P["h"]
                if x == 22:
                    c = P["d"]
                if y >= 22 and x in (12, 19):
                    c = P["d"]
                if y >= 22 and x in (11, 18):
                    c = P["h"]
                if y == 27:
                    c = P["d"]
            if 3 <= y <= 17:
                a, b = lx(y), rx(y)
                if int(a) == x:
                    c = under[0]
                elif int(b + 0.5) == x and y <= 12:
                    c = under[1] if y > 9 else under[0]
                elif int(a) - 1 == x or int(a) - 2 == x:
                    c = lapel[0] if lapel else P["h"]
                elif int(a) < x < int(b + 0.5) and y <= 12:
                    c = vfill
            if 9 <= x <= 22 and 18 <= y <= 20:
                c = sash[0] if y < 20 else sash[1]
                if x == 22:
                    c = sash[1]
            s.put(x, y, c)
    s.outline(outline)
    return s


# --- individual icons ---------------------------------------------------------
def academy_kosode():
    return robe_icon(WHT, under=(ABLUE[1], ABLUE[2]), lapel=(ABLUE[1],), sash=(ABLUE[1], ABLUE[2]),
                     cuff=(ABLUE[1], ABLUE[2]), vfill=WHT[2], outline=OUT_WHITE)


def quincy_tunic():
    s = Sprite(32)
    # high-collared white tunic, blue trim and cross; straight sleeves
    shape = set()
    for y in range(3, 29):
        for x in range(2, 30):
            body = 9 <= x <= 22 and 4 <= y <= 28
            sleeve = (3 <= x <= 8 or 23 <= x <= 28) and 5 <= y <= 24
            collar = 11 <= x <= 20 and 2 <= y <= 4
            if body or sleeve or collar:
                shape.add((x, y))
    shape |= {(x, 2) for x in range(11, 21)}
    for (x, y) in shape:
        c = WHT[1]
        if x in (3, 23, 9):
            c = WHT[0]
        if x in (8, 28, 22):
            c = WHT[2]
        if (x in (5, 26)) and 8 <= y <= 22:
            c = WHT[2]
        if y <= 4 and 11 <= x <= 20:
            c = QBLUE[1] if y > 2 else QBLUE[0]     # blue high collar
        if 15 <= x <= 16 and y >= 5:
            c = QBLUE[1] if x == 15 else QBLUE[2]   # closure
        if y in (26, 27, 28) and 9 <= x <= 22:
            c = QBLUE[1] if y < 28 else QBLUE[2]
        if y in (23, 24) and not (9 <= x <= 22):
            c = QBLUE[1] if y == 23 else QBLUE[2]   # cuffs
        s.put(x, y, c)
    # Quincy cross on the chest
    for (x, y) in [(12, 8), (12, 9), (12, 10), (12, 11), (12, 12), (11, 9), (13, 9), (10, 9), (14, 9)]:
        s.put(x, y, QBLUE[1])
    s.put(12, 8, QBLUE[0])
    s.outline(OUT_WHITE)
    return s


def quincy_mantle():
    """White hooded mantle (cape) with blue Quincy crosses along the hem."""
    s = Sprite(32)
    # pointed hood on top of a cape that flares from the shoulders
    hood = poly_set([(15.5, 1), (22, 6), (23, 13), (8, 13), (9, 6)])
    cape = poly_set([(8, 11), (23, 11), (29, 29), (2, 29)])
    shape = hood | cape
    for (x, y) in shape:
        if (x, y) in hood and y < 13:
            d = -0.7 * (x - 15.5) - 0.5 * (y - 7)
            c = WHT[0] if d > 2 else WHT[1] if d > -2.5 else WHT[2]
        else:
            half = 7.5 + (y - 11) * 0.36
            k = ((x - 15.5) / half) * 3.5
            frac = k - math.floor(k)
            c = WHT[2] if frac < 0.15 else WHT[0] if frac < 0.32 else WHT[1]
            if x - 15.5 > half - 1.2:
                c = WHT[3]
        if y >= 27:
            c = QBLUE[1] if y == 27 else QBLUE[2]
        s.put(x, y, c)
    # shadowed opening of the hood, trimmed in blue
    opening = poly_set([(15.5, 5), (19, 8), (19, 13), (12, 13), (12, 8)])
    for (x, y) in opening:
        s.put(x, y, C("2a3242") if y < 8 else C("161a24"))
    for (x, y) in opening:
        for dx, dy in N4:
            q = (x + dx, y + dy)
            if q in shape and q not in opening and q[1] <= 13:
                s.put(*q, QBLUE[1])
    # clasp at the throat and crosses along the hem band
    for (x, y) in [(15, 14), (16, 14), (15, 15), (16, 15)]:
        s.put(x, y, QBLUE[0] if y == 14 else QBLUE[2])
    for cx in (6, 11, 20, 25):
        for (x, y) in [(cx, 21), (cx, 22), (cx, 23), (cx, 24), (cx - 1, 22), (cx + 1, 22)]:
            s.put(x, y, QBLUE[1])
    s.outline(OUT_WHITE)
    return s


def shade_level(x, y, cx=13, cy=6, r=9):
    d = -0.65 * (x - cx) / r - 0.6 * (y - cy) / r
    return 0 if d > 0.35 else 1 if d > -0.35 else 2


def captains_haori():
    s = robe_icon(BLK)
    # white haori over it: wide sleeves and the outer body panels
    for (x, y), c in list(s.px.items()):
        if c == OUT_DARK:
            continue
        sleeve = (x <= 8 or x >= 23)
        panel = (9 <= x <= 11 or 20 <= x <= 22) and y >= 4
        shoulder = y in (4, 5)
        if sleeve or panel or shoulder:
            if c in (BLK[0],):
                n = WHT[0]
            elif c in (BLK[2], BLK[3]):
                n = WHT[2]
            else:
                n = WHT[1]
            if (x, y) in ((11, y),) or x == 20:
                n = WHT[2]
            s.put(x, y, n)
    # haori lapel lines and hem diamonds
    for y in range(4, 28):
        s.put(12, y, WHT[0]) if y > 17 else None
        s.put(19, y, WHT[2]) if y > 12 else None
    # black sawtooth (hishigata) hem on the haori body panels and sleeves
    for x in range(9, 23):
        if 12 < x < 19:
            continue
        k = x % 4
        s.put(x, 25, BLK[3] if k == 1 else s.get(x, 25))
        s.put(x, 26, BLK[3] if k in (0, 1, 2) else s.get(x, 26))
        s.put(x, 27, BLK[3])
    for x in list(range(2, 9)) + list(range(23, 30)):
        k = x % 4
        if s.has(x, 20):
            s.put(x, 20, BLK[3] if k == 1 else s.get(x, 20))
            s.put(x, 21, BLK[3] if k in (0, 1, 2) else s.get(x, 21))
            if s.has(x, 22):
                s.put(x, 22, BLK[3])
    s.outline(OUT_WHITE)
    return s


def royal_guard_robe():
    s = robe_icon(WHT, under=(GOLD[1], GOLD[2]), lapel=(GOLD[1],), sash=(VIOL[1], VIOL[2]),
                  cuff=(GOLD[1], GOLD[2]), vfill=VIOL[2], outline=OUT_WHITE)
    for (x, y) in [(15, 18), (16, 18), (15, 19), (16, 19)]:
        s.put(x, y, GOLD[0] if y == 18 else GOLD[1])
    for x in range(9, 23):
        s.put(x, 27, GOLD[2])
    return s


def arrancar_jacket():
    s = robe_icon(WHT, under=(BLK[1], BLK[2]), lapel=(WHT[0],), sash=(WHT[1], WHT[2]),
                  cuff=(BLK[1], BLK[2]), vfill=BLK[2], outline=OUT_WHITE)
    # black high collar lining at the back of the neck, black closure line below the V
    for x in range(12, 20):
        s.put(x, 2, BLK[1])
        s.put(x, 3, BLK[2])
    for y in range(18, 28):
        s.put(16, y, BLK[2])
    for x in range(9, 23):
        s.put(x, 27, BLK[2])
    return s


def kido_robe():
    s = robe_icon(BLK, cuff=(WHT[0], WHT[2]))
    # violet cord across the chest and a red seal tag at the knot
    for i in range(10):
        s.put(20 - i, 6 + i, VIOL[0])
        s.put(21 - i, 6 + i, VIOL[2])
    for (x, y) in [(11, 16), (12, 16), (11, 17), (12, 17)]:
        s.put(x, y, RED[1])
    s.put(11, 21, RED[1])
    s.put(11, 22, RED[2])
    return s


def kido_hood():
    s = Sprite(32)
    # tall pointed cowl falling onto the shoulders
    hood = poly_set([(15.5, 1), (22, 7), (25, 16), (29, 28), (2, 28), (6, 16), (9, 7)])
    for (x, y) in hood:
        d = -0.7 * (x - 15.5) - 0.45 * (y - 12)
        c = BLK[0] if d > 3 else BLK[1] if d > -3 else BLK[2]
        if y >= 26:
            c = VIOL[1] if y == 26 else VIOL[2]
        s.put(x, y, c)
    # violet trim down the front edges
    for y in range(8, 26):
        s.put(int(9.5 - (y - 8) * 0.25), y, VIOL[0]) if y > 16 else None
    face = poly_set([(15.5, 8), (20, 12), (20, 20), (15.5, 23), (11, 20), (11, 12)])
    for (x, y) in face:
        s.put(x, y, BLK[3])
    # paper seal hanging from the brow: white strip, red circle and stroke
    for y in range(8, 21):
        for x in (15, 16):
            s.put(x, y, WHT[0] if x == 15 else WHT[2])
    for (x, y) in [(15, 11), (16, 11), (15, 13), (16, 13), (15, 15), (15, 16), (16, 17), (15, 18)]:
        s.put(x, y, RED[1])
    s.put(15, 12, RED[2])
    s.put(16, 12, RED[2])
    # two faint eyes glowing in the dark either side of the seal
    s.put(13, 15, C("8a7ad0"))
    s.put(18, 15, C("8a7ad0"))
    s.outline(OUT_DARK)
    return s


def onmitsu_hood():
    s = Sprite(32)
    head = ellipse_set(15.5, 14, 10, 11)
    for (x, y) in head:
        lv = 0 if (x - 15.5) * -0.6 + (y - 14) * -0.6 > 5 else 1 if (x - 15.5) * -0.6 + (y - 14) * -0.6 > -3 else 2
        s.put(x, y, BLK[lv])
    # wrap folds
    for x in range(7, 25):
        if s.has(x, 20):
            s.put(x, 20, BLK[0] if x % 3 == 0 else BLK[2])
    # eye slit with skin and eyes
    for x in range(8, 24):
        for y in (13, 14, 15):
            if (x, y) in head:
                s.put(x, y, C("e8b890") if y < 15 else C("c08c68"))
    for (x, y) in [(11, 14), (12, 14), (19, 14), (20, 14)]:
        s.put(x, y, C("2a1a10"))
    s.put(11, 13, C("ffffff"))
    s.put(19, 13, C("ffffff"))
    # knot tails flying from the back of the head
    for (x, y) in [(25, 18), (26, 19), (27, 20), (28, 21), (26, 21), (27, 22), (28, 23), (29, 24)]:
        s.put(x, y, BLK[1])
    s.outline(OUT_DARK)
    return s


def onmitsu_garb():
    """Sleeveless black top with the yellow obi (Soi Fon's style)."""
    s = Sprite(32)
    shape = poly_set([(9, 3), (13, 3), (16, 9), (19, 3), (23, 3), (25, 7), (24, 27), (8, 27), (7, 7)])
    for (x, y) in shape:
        c = BLK[1]
        if x <= 9 or (x, y) in shape and (x - 1, y) not in shape:
            c = BLK[0]
        if (x + 1, y) not in shape:
            c = BLK[2]
        if 9 <= y <= 25 and x in (12, 20):
            c = BLK[2]
        if 19 <= y <= 21:
            c = YEL[1] if y < 21 else YEL[2]
        s.put(x, y, c)
    # crossed collar seam
    for i in range(7):
        s.put(13 + i // 2, 3 + i, BLK[0])
        s.put(19 - i // 2, 3 + i, BLK[3])
    # obi bow ends
    for (x, y) in [(22, 22), (23, 23), (21, 23), (22, 24), (23, 25)]:
        s.put(x, y, YEL[0] if y < 24 else YEL[2])
    s.outline(OUT_DARK)
    # forearm guards floating beside (detached sleeves)
    for (x0, y0) in [(1, 10), (27, 10)]:
        for y in range(y0, y0 + 9):
            for x in range(x0, x0 + 4):
                s.put(x, y, BLK[0] if x == x0 else BLK[2] if x == x0 + 3 else (BLK[0] if (y + x) % 3 == 0 else BLK[1]))
    s.outline(OUT_DARK)
    return s


def bone_helm():
    s = Sprite(32)
    skull = ellipse_set(15.5, 13, 10.5, 10) | poly_set([(7, 17), (24, 17), (22, 27), (9, 27)])
    for (x, y) in skull:
        lv = 0 if (x - 13) * -0.6 + (y - 8) * -0.6 > 3 else 1 if (x - 15.5) * -0.6 + (y - 14) * -0.6 > -4 else 2
        if (x + 1, y) not in skull or (x, y + 1) not in skull:
            lv = 3
        s.put(x, y, BONE[lv])
    # horns
    for side in (-1, 1):
        pts = [(15.5 + side * 8, 6), (15.5 + side * 12, 1), (15.5 + side * 11, 6), (15.5 + side * 9, 9)]
        for (x, y) in poly_set(pts):
            s.put(x, y, BONE[0] if side < 0 else BONE[2])
    # ridge
    for y in range(3, 11):
        s.put(15, y, BONE[2])
    # eye sockets
    for (x, y) in poly_set([(9, 14), (14, 15), (13, 18), (10, 17)]) | poly_set([(22, 14), (17, 15), (18, 18), (21, 17)]):
        s.put(x, y, SKIN_EYE)
    s.put(15, 20, BONE[3])
    s.put(16, 20, BONE[3])
    # teeth
    for x in range(10, 22):
        s.put(x, 23, C("2a1c1c"))
        s.put(x, 24, BONE[0] if x % 2 else BONE[2])
        s.put(x, 25, C("2a1c1c") if x % 2 == 0 else BONE[1])
    s.outline(keep=0.28)
    return s


def bone_cuirass():
    s = Sprite(32)
    shape = poly_set([(3, 5), (11, 3), (20, 3), (28, 5), (28, 11), (24, 11), (23, 27), (8, 27), (7, 11), (3, 11)])
    for (x, y) in shape:
        c = LEATH[1]
        if x < 8 or x > 23:
            c = BONE[0] if y < 7 else BONE[1] if y < 10 else BONE[3]  # pauldrons
        s.put(x, y, c)
    # ribs
    for i, y in enumerate(range(8, 24, 3)):
        for x in range(9, 23):
            if 15 <= x <= 16:
                continue
            curve = int(abs(x - 15.5) * 0.25)
            s.put(x, y + curve, BONE[0] if x < 15 else BONE[1])
            s.put(x, y + curve + 1, BONE[2])
    for y in range(5, 26):
        s.put(15, y, BONE[1] if y % 3 else BONE[2])
        s.put(16, y, BONE[2] if y % 3 else BONE[3])
    # Menos Shard inset
    for (x, y), c in {(15, 12): "6a4a8a", (16, 12): "3a2050", (15, 13): "3a2050", (16, 13): "1a0e2a"}.items():
        s.put(x, y, C(c))
    for x in range(8, 24):
        s.put(x, 26, BONE[2])
        s.put(x, 27, BONE[3])
    s.outline(C("2a2018"))
    return s


def adjuchas_mask():
    s = Sprite(32)
    mask = poly_set([(5, 6), (11, 3), (20, 3), (26, 6), (27, 14), (23, 22), (19, 28), (12, 28), (8, 22), (4, 14)])
    for (x, y) in mask:
        lv = 0 if (x - 12) * -0.6 + (y - 8) * -0.6 > 2 else 1 if (x - 15.5) * -0.6 + (y - 15) * -0.6 > -5 else 2
        if (x + 1, y) not in mask or (x, y + 1) not in mask:
            lv = 3
        s.put(x, y, BONE[lv])
    # ears / horns swept back
    for side in (-1, 1):
        for (x, y) in poly_set([(15.5 + side * 6, 4), (15.5 + side * 12, 0), (15.5 + side * 10, 7)]):
            s.put(x, y, BONE[1] if side < 0 else BONE[2])
    # slanted eyes with red glow
    for side in (-1, 1):
        eye = poly_set([(15.5 + side * 2, 13), (15.5 + side * 9, 10), (15.5 + side * 8, 14), (15.5 + side * 3, 15)])
        for p in eye:
            s.put(*p, SKIN_EYE)
        s.put(int(15.5 + side * 6), 12, C("ff3040"))
    # red marking stripes
    for i in range(5):
        s.put(7 + i // 2, 16 + i, RED[1])
        s.put(24 - i // 2, 16 + i, RED[1])
    # fanged jaw
    for x in range(10, 22):
        s.put(x, 21, SKIN_EYE)
    for x in (10, 13, 18, 21):
        s.put(x, 22, BONE[0])
        s.put(x, 21, BONE[0])
    for x in (11, 12, 14, 15, 16, 17, 19, 20):
        s.put(x, 22, SKIN_EYE)
    s.outline(keep=0.28)
    return s


def adjuchas_mantle():
    s = Sprite(32)
    rng = random.Random(7)
    shape = poly_set([(4, 6), (12, 3), (19, 3), (27, 6), (29, 26), (2, 26)])
    # ragged hem
    hem = {x: 26 + rng.randint(-2, 3) for x in range(0, 32)}
    shape = {(x, y) for (x, y) in shape if y <= hem[x]} | {(x, y) for x in range(3, 29) for y in range(24, hem[x] + 1)}
    for (x, y) in shape:
        c = fur(x, y, HIDE)
        if (x - 1, y) not in shape:
            c = HIDE[0]
        if (x + 1, y) not in shape or (x, y + 1) not in shape:
            c = HIDE[3]
        s.put(x, y, c)
    # bone shoulder plates
    for side in (-1, 1):
        for (x, y) in ellipse_set(15.5 + side * 9, 6.5, 5, 3.2):
            s.put(x, y, BONE[0] if y < 6 else BONE[1] if y < 8 else BONE[3])
        for k in range(3):
            x = int(15.5 + side * (6 + k * 3))
            s.put(x, 2 - (k == 1), BONE[0])
            s.put(x, 3, BONE[1])
    # collar gap and Hollow hole
    for (x, y) in ellipse_set(15.5, 5, 3, 2):
        s.put(x, y, HIDE[3])
    for (x, y) in ellipse_set(15.5, 15.5, 2.6, 2.6):
        s.put(x, y, SKIN_EYE)
    s.outline(C("12141a"))
    return s


ICONS = {
    "academy_kosode": academy_kosode,
    "quincy_mantle": quincy_mantle, "quincy_tunic": quincy_tunic,
    "captains_haori": captains_haori,
    "royal_guard_robe": royal_guard_robe,
    "arrancar_jacket": arrancar_jacket,
    "bone_helm": bone_helm, "bone_cuirass": bone_cuirass,
    "onmitsu_hood": onmitsu_hood, "onmitsu_garb": onmitsu_garb,
    "kido_hood": kido_hood, "kido_robe": kido_robe,
    "adjuchas_mask": adjuchas_mask, "adjuchas_mantle": adjuchas_mantle,
}
# leggings and footwear icons come from garments.py (matched to the worn layers)
ICONS.update({k: f for k, f in garments.ICONS.items() if k not in ("shihakusho_hakama", "shihakusho_waraji")})


def main():
    for name, fn in ICONS.items():
        fn().save(os.path.join(ITEM_DIR, name + ".png"))
    garments.main()


if __name__ == "__main__":
    main()
