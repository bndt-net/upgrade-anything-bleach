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

import refresh as R  # noqa: E402

# ----------------------------------------------------------------------------- palettes
# Refresh (STYLE.md): every material is a soft ramp. The light-first 4-shade lists (0 light .. 3 dark) keep the
# older drawing code readable; the dark-first 6-shade S* ramps are for the soft-shaded parts.


def lf4(base, spread=0.32):
    """A soft ramp of 4 close shades, light-first (index 0 = lightest), as the older icon code expects."""
    return list(reversed(R.soft_ramp(C(base), 4, spread)))


BLK = lf4("2e2e38", 0.45)        # Shihakusho black
WHT = lf4("e4e5ec", 0.18)        # white cloth
BONE = lf4("e6dfcc", 0.22)
GOLD = lf4("e2b444", 0.40)
QBLUE = lf4("3a7ae0", 0.38)      # Quincy blue
ABLUE = lf4("3a5cb8", 0.36)      # Academy blue
VIOL = lf4("5e4290", 0.40)       # Royal violet
HIDE = lf4("5c6474", 0.36)       # Adjuchas ash hide
LEATH = lf4("4e3e32", 0.38)
YEL = lf4("f0c030", 0.38)        # Onmitsukido obi
RED = lf4("c42a2a", 0.38)
SKIN_EYE = C("08080a")

SBLK = R.soft_ramp(C("2e2e38"), 6, 0.45)
SWHT = R.soft_ramp(C("e2e3ea"), 6, 0.20, at=3)
SGOLD = R.soft_ramp(C("e2b444"), 6, 0.42)
SVIOL = R.soft_ramp(C("5e4290"), 6, 0.42)
SABLUE = R.soft_ramp(C("3a5cb8"), 6, 0.38)
SQBLUE = R.soft_ramp(C("3a7ae0"), 6, 0.40)
SRED = R.soft_ramp(C("c42a2a"), 6, 0.38)
SBONE = R.soft_ramp(C("e2dac6"), 6, 0.26, at=3)
SHIDE = R.soft_ramp(C("5c6474"), 6, 0.38)
SLEATH = R.soft_ramp(C("4e3e32"), 6, 0.40)
SYEL = R.soft_ramp(C("f0c030"), 6, 0.38)
ALL_RAMPS = (BLK, WHT, BONE, GOLD, QBLUE, ABLUE, VIOL, HIDE, LEATH, YEL, RED,
             SBLK, SWHT, SGOLD, SVIOL, SABLUE, SQBLUE, SRED, SBONE, SHIDE, SLEATH, SYEL)


def finish(s, *extra):
    """The refresh outline: each part's own ink (R.finish_item) instead of one near-black line."""
    R.finish_item(s, *(ALL_RAMPS + extra))
    return s


def fur(gx, gy, pal, seed=0):
    """Shaggy hide without noise: soft blotches (a smooth field) quantised onto the hide, and short darker
    strands hanging in every fifth column."""
    f = R.field(seed + 31, 32, ((1.0, 8), (0.5, 4)))[(gx % 32, gy % 32)]
    if (gx * 31 + seed) % 5 == 0 and gy % 3 != 0:
        return pal[2]
    return pal[0] if f > 0.75 else pal[2] if f < 0.3 else pal[1]


# ============================================================================= item icons
OUT_DARK = C("060608")
OUT_WHITE = C("3a3a46")

# Robe cuts: every robe in the family has its own silhouette (STYLE.md section 6).
#   kosode   the Shihakusho cut: sleeves to the waist, body to the knee
#   short    short sleeves ending above the sash (the Academy's student kosode)
#   hanging  a haori: long square sleeves hanging to the hem, a longer body
#   furisode deep sleeves that hang in a point below the hands (the Kido Corps robe)
#   fitted   narrow tailored sleeves with cuffs, a hem that flares out (the Arrancar jacket)
#   mantle   the kosode under a capelet that stands out past the shoulders (the Royal Guard)
CUTS = {"kosode": (2, 22, 27), "short": (2, 15, 27), "hanging": (1, 27, 29), "furisode": (1, 29, 28),
        "fitted": (4, 24, 26), "mantle": (2, 22, 28)}


def robe_shape(cut):
    """-> (left sleeve, right sleeve, body, collar) pixel sets for a cut."""
    out_x, sbot, bbot = CUTS[cut]
    L, Rr, body, collar = set(), set(), set(), set()
    for y in range(2, 31):
        for x in range(0, 32):
            flare = 0
            if cut == "fitted" and y >= 21:
                flare = (y - 20) // 2
            if cut == "hanging" and y >= 22:
                flare = 1
            if 9 - flare <= x <= 22 + flare and 4 <= y <= bbot:
                body.add((x, y))
            if 2 <= y <= 3 and 12 <= x <= 19:
                collar.add((x, y))
            sl_in = 8
            if cut == "fitted" and y > 8:
                out = 4 + (y - 8) // 6
            else:
                out = out_x
            bot = sbot
            if cut == "furisode":
                bot = 18 + int((x - out_x) * 1.6) if x <= 8 else 18 + int((31 - out_x - x) * 1.6)
                bot = min(sbot, bot)
            if 5 <= y <= bot and out <= x <= sl_in and not (x == out and y == bot and cut in ("kosode", "short")):
                L.add((x, y))
            if 5 <= y <= bot and 31 - sl_in <= x <= 31 - out and not (x == 31 - out and y == bot and cut in ("kosode", "short")):
                Rr.add((x, y))
            if y == 4 and out + 1 <= x <= 30 - out:
                (L if x < 9 else Rr if x > 22 else body).add((x, y))
    return L, Rr, body, collar


def robe_icon(cl, under=None, lapel=None, sash=None, cuff=None, vfill=None, outline=None, cut="kosode",
              haori=None, hem=None, extra=None):
    """Front view of a robe, refresh style. cl is the cloth's soft ramp (dark-first, 6 shades; a light-first
    4-shade list also works), shaded softly from the top-left part by part: the left sleeve lit, the body, the
    right sleeve a step darker, one fold down each sleeve and a crease at the hem. under = (light, shade) of the
    under-collar showing in the V, lapel = (colour,) beside it, sash = (light, shade), cuff = (light, shade),
    vfill = the colour inside the V. haori = a ramp for a haori worn over it (sleeves, side panels, shoulders);
    hem(s, parts) draws a hem pattern; extra(s, parts) anything else. Outlined with each part's own ink."""
    if len(cl) == 4:
        cl = R.soft_ramp(cl[1], 6, 0.36)
    s = Sprite(32)
    L, Rr, body, collar = robe_shape(cut)
    under = under or (SWHT[5], SWHT[3])
    sash = sash or (SWHT[5], SWHT[3])
    vfill = vfill or cl[0]
    out_x = CUTS[cut][0]
    hr = haori or cl
    panels = {(x, y) for (x, y) in body if (x <= 12 or x >= 19) and y >= 4} if haori else set()
    inner = body - panels
    R.soft_shade(s, L, hr, 2, 4)
    R.soft_shade(s, Rr, hr, 1, 3)
    R.soft_shade(s, inner, cl, 1, 4, light=(1.0, 0.6))
    if panels:
        R.soft_shade(s, {p for p in panels if p[0] <= 12}, hr, 2, 4)
        R.soft_shade(s, {p for p in panels if p[0] >= 19}, hr, 1, 3)
    for part_, rp in ((L, hr), (Rr, hr), (inner, cl)):
        R.rim_light(s, part_, rp)
        R.shade_edge(s, part_, rp)
    for (x, y) in collar:
        s.put(x, y, cl[4] if y == 2 else vfill)
    # one fold down each sleeve, a crease in the skirt
    fold = (out_x + 8) // 2 + 1
    for y in range(9, 30):
        for x in (fold, 31 - fold):
            if (x, y) in L or (x, y) in Rr:
                s.put(x, y, R.step(hr, s.get(x, y), -1))
                if (x - 1, y) in L | Rr:
                    s.put(x - 1, y, R.step(hr, s.get(x - 1, y), +1))
    bbot = max(y for (_, y) in body)
    for y in range(bbot - 5, bbot + 1):
        for x in (12, 19):
            if (x, y) in inner:
                s.put(x, y, R.step(cl, s.get(x, y), -1))
    # V collar
    for y in range(3, 18):
        a, b = 12 + (y - 3) * 0.3, 19 - (y - 3) * 0.3
        for x in range(32):
            if (x, y) not in body and (x, y) not in collar:
                continue
            if int(a) == x:
                s.put(x, y, under[0])
            elif int(b + 0.5) == x and y <= 12:
                s.put(x, y, under[1] if y > 9 else under[0])
            elif x in (int(a) - 1, int(a) - 2) and (x, y) in inner:
                s.put(x, y, lapel[0] if lapel else R.step(cl, s.get(x, y), 1))
            elif int(a) < x < int(b + 0.5) and y <= 12:
                s.put(x, y, vfill)
    # sash
    for (x, y) in inner:
        if 18 <= y <= 20:
            s.put(x, y, sash[0] if y < 20 else sash[1])
    # cuffs
    if cuff is not None:
        for part_ in (L, Rr):
            bot = {}
            for (x, y) in part_:
                bot[x] = max(bot.get(x, 0), y)
            for x, yb in bot.items():
                if yb >= 10:
                    s.put(x, yb - 1, cuff[0])
                    s.put(x, yb, cuff[1])
    parts = {"L": L, "R": Rr, "body": body, "inner": inner, "panels": panels, "collar": collar}
    if hem:
        hem(s, parts)
    if extra:
        extra(s, parts)
    return finish(s, cl, hr, [C("14100e")])


# --- individual icons ---------------------------------------------------------
def academy_kosode():
    """The student kosode: white, short sleeves, Academy blue on the collar, sash and cuffs."""
    return robe_icon(SWHT, under=(SABLUE[3], SABLUE[1]), lapel=(SABLUE[3],), sash=(SABLUE[3], SABLUE[1]),
                     cuff=(SABLUE[3], SABLUE[1]), vfill=SWHT[2], cut="short")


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
    sl_l = {p for p in shape if p[0] <= 8}
    sl_r = {p for p in shape if p[0] >= 23}
    R.soft_shade(s, sl_l, SWHT, 2, 5)
    R.soft_shade(s, sl_r, SWHT, 1, 3)
    R.soft_shade(s, shape - sl_l - sl_r, SWHT, 1, 5, light=(1.0, 0.5))
    for part_ in (sl_l, sl_r, shape - sl_l - sl_r):
        R.rim_light(s, part_, SWHT)
        R.shade_edge(s, part_, SWHT)
    for (x, y) in shape:
        c = s.get(x, y)
        if (x in (5, 26)) and 8 <= y <= 22:
            c = R.step(SWHT, c, -1)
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
    return finish(s)


def quincy_mantle():
    """White hooded mantle (cape) with blue Quincy crosses along the hem."""
    s = Sprite(32)
    # pointed hood on top of a cape that flares from the shoulders
    hood = poly_set([(15.5, 1), (22, 6), (23, 13), (8, 13), (9, 6)])
    cape = poly_set([(8, 11), (23, 11), (29, 29), (2, 29)])
    shape = hood | cape
    hood_top = {p for p in hood if p[1] < 13}
    R.soft_shade(s, hood_top, SWHT, 2, 5)
    R.soft_shade(s, shape - hood_top, SWHT, 1, 5, light=(1.0, 0.4))
    for (x, y) in shape - hood_top:
        half = 7.5 + (y - 11) * 0.36
        k = ((x - 15.5) / half) * 3.5
        frac = k - math.floor(k)
        if frac < 0.12 and y > 13:
            s.put(x, y, R.step(SWHT, s.get(x, y), -2))   # the cape falls in four soft folds
        elif frac < 0.28 and y > 13:
            s.put(x, y, R.step(SWHT, s.get(x, y), 1))
    R.shade_edge(s, shape, SWHT)
    for (x, y) in shape:
        if y >= 27:
            s.put(x, y, SQBLUE[3] if y == 27 else SQBLUE[1])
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
    return finish(s)


def shade_level(x, y, cx=13, cy=6, r=9):
    d = -0.65 * (x - cx) / r - 0.6 * (y - cy) / r
    return 0 if d > 0.35 else 1 if d > -0.35 else 2


def captains_haori():
    """The captain's white haori over the black kosode: long hanging sleeves, a black sawtooth band at the hem
    of the sleeves and body panels."""
    def hem(s, parts):
        for part_ in (parts["L"], parts["R"], parts["panels"]):
            bot = {}
            for (x, y) in part_:
                bot[x] = max(bot.get(x, 0), y)
            for x, yb in bot.items():
                k = x % 4
                s.put(x, yb, SBLK[1])
                s.put(x, yb - 1, SBLK[1] if k in (0, 1, 2) else s.get(x, yb - 1))
                s.put(x, yb - 2, SBLK[2] if k == 1 else s.get(x, yb - 2))
    return robe_icon(SBLK, cut="hanging", haori=SWHT, hem=hem)


def royal_guard_robe():
    """Royal Guard robe: white with gold collar and cuffs, a violet sash with a gold clasp, under a gold-edged
    white capelet that stands out past the shoulders."""
    def extra(s, parts):
        cape = set()
        for y in range(3, 11):
            half = 9 + (y - 3) * 1.6
            for x in range(32):
                if abs(x + 0.5 - 16) <= half and not (12 <= x <= 19 and y >= 4 and abs(x + 0.5 - 16) < 4.5 - (y - 4) * 0.2):
                    cape.add((x, y))
        R.soft_shade(s, cape, SWHT, 2, 5)
        for (x, y) in cape:
            if (x, y + 1) not in cape:
                s.put(x, y, SGOLD[3])
                s.put(x, y + 1, SGOLD[1]) if (x, y + 1) in s.px else None
        for (x, y) in [(15, 18), (16, 18), (15, 19), (16, 19)]:
            s.put(x, y, SGOLD[5] if y == 18 else SGOLD[3])
        for (x, y) in parts["body"]:
            if y == max(yy for (xx, yy) in parts["body"] if xx == x):
                s.put(x, y, SGOLD[2])
    return robe_icon(SWHT, under=(SGOLD[4], SGOLD[2]), lapel=(SGOLD[3],), sash=(SVIOL[3], SVIOL[1]),
                     cuff=(SGOLD[4], SGOLD[2]), vfill=SVIOL[1], cut="mantle", extra=extra)


def arrancar_jacket():
    """Arrancar jacket: white, fitted sleeves with black cuffs, a black-lined high collar standing up behind
    the neck, a black closure line and a hem that flares out."""
    def extra(s, parts):
        for (x, y) in [(11, 1), (12, 1), (19, 1), (20, 1), (11, 2), (20, 2)]:
            s.put(x, y, SWHT[5] if x < 16 else SWHT[3])
        for x in range(12, 20):
            s.put(x, 2, SBLK[3])
            s.put(x, 3, SBLK[1])
        for y in range(18, 27):
            if (16, y) in parts["body"]:
                s.put(16, y, SBLK[2])
        bot = {}
        for (x, y) in parts["body"]:
            bot[x] = max(bot.get(x, 0), y)
        for x, yb in bot.items():
            s.put(x, yb, SBLK[2])
    return robe_icon(SWHT, under=(SBLK[3], SBLK[1]), lapel=(SWHT[5],), sash=(SWHT[4], SWHT[2]),
                     cuff=(SBLK[3], SBLK[1]), vfill=SBLK[1], cut="fitted", extra=extra)


def kido_robe():
    """Kido Corps robe: black, with deep sleeves hanging in points below the hands, white cuff lines, a violet
    cord across the chest and a red seal tag at its knot."""
    def extra(s, parts):
        for i in range(10):
            s.put(20 - i, 6 + i, SVIOL[4])
            s.put(21 - i, 6 + i, SVIOL[2])
        for (x, y) in [(11, 16), (12, 16), (11, 17), (12, 17)]:
            s.put(x, y, SRED[4] if y == 16 else SRED[2])
        s.put(11, 21, SRED[3])
        s.put(11, 22, SRED[1])
    return robe_icon(SBLK, cuff=(SWHT[5], SWHT[3]), cut="furisode", extra=extra)


def kido_hood():
    s = Sprite(32)
    # tall pointed cowl falling onto the shoulders
    hood = poly_set([(15.5, 1), (22, 7), (25, 16), (29, 28), (2, 28), (6, 16), (9, 7)])
    R.soft_shade(s, hood, SBLK, 1, 5, light=(1.0, 0.7))
    R.shade_edge(s, hood, SBLK)
    for (x, y) in hood:
        if y >= 26:
            s.put(x, y, SVIOL[4] if y == 26 else SVIOL[2])
        elif x == 22 and 10 < y < 26 or (x == 21 and 7 < y <= 10):
            s.put(x, y, SBLK[1])                          # the fold where the cowl turns to the shoulder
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
    return finish(s)


def onmitsu_hood():
    s = Sprite(32)
    head = ellipse_set(15.5, 14, 10, 11)
    R.soft_shade(s, head, SBLK, 0, 5, curve=0.4)
    R.rim_light(s, head, SBLK)
    # wrap folds
    for x in range(7, 25):
        if s.has(x, 20):
            s.put(x, 20, SBLK[4] if x % 3 == 0 else SBLK[1])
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
        s.put(x, y, SBLK[3] if y < 22 else SBLK[2])
    return finish(s)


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
    # forearm guards floating beside (detached sleeves)
    for (x0, y0) in [(1, 10), (27, 10)]:
        for y in range(y0, y0 + 9):
            for x in range(x0, x0 + 4):
                s.put(x, y, BLK[0] if x == x0 else BLK[2] if x == x0 + 3 else (BLK[0] if (y + x) % 3 == 0 else BLK[1]))
    return finish(s)


def bone_helm():
    s = Sprite(32)
    skull = ellipse_set(15.5, 13, 10.5, 10) | poly_set([(7, 17), (24, 17), (22, 27), (9, 27)])
    R.soft_shade(s, skull, SBONE, 1, 5, curve=0.5)
    R.shade_edge(s, skull, SBONE)
    for (x, y) in skull:                                  # the cheekbone ridge throws a shadow under it
        if y == 19 and 8 <= x <= 23 and x not in (15, 16):
            s.put(x, y, R.step(SBONE, s.get(x, y), -1))
    # horns
    for side in (-1, 1):
        pts = [(15.5 + side * 8, 6), (15.5 + side * 12, 1), (15.5 + side * 11, 6), (15.5 + side * 9, 9)]
        R.soft_shade(s, poly_set(pts), SBONE, 2 if side < 0 else 1, 5 if side < 0 else 3)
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
    return finish(s)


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
    return finish(s)


def adjuchas_mask():
    s = Sprite(32)
    mask = poly_set([(5, 6), (11, 3), (20, 3), (26, 6), (27, 14), (23, 22), (19, 28), (12, 28), (8, 22), (4, 14)])
    R.soft_shade(s, mask, SBONE, 1, 5, curve=0.4)
    R.shade_edge(s, mask, SBONE)
    for y in range(5, 12):                                # the brow ridge down the middle
        s.put(15, y, SBONE[5])
        s.put(16, y, SBONE[2])
    # ears / horns swept back
    for side in (-1, 1):
        R.soft_shade(s, poly_set([(15.5 + side * 6, 4), (15.5 + side * 12, 0), (15.5 + side * 10, 7)]), SBONE,
                     2 if side < 0 else 1, 4 if side < 0 else 3)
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
    return finish(s)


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
    return finish(s)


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
