"""Item textures (32x32) for the Quincy and Fullbringer paths, the faction gear,
the charms and the projectile display items. Armour icons are in armor_sets.py.

    python ModSource/tools/textures/faction_items.py
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from pixlib import *  # noqa: E402,F401,F403
from projectiles import ab, ab_xy, wave_crescent, opaque, spark  # noqa: E402
import refresh as RF  # noqa: E402

SILVER = ramp("ffffff", "dfe6ee", "b4c0cc", "7e8a98", "4e5866")
QB = ramp("ffffff", "d8f4ff", "9adcff", "4aa8f0", "1e6ac8", "103a80")   # Quincy reishi, light -> dark
GOLD = ramp("fff4b0", "f4cc48", "c8961c", "86600e", "4a3406")
BONE = ramp("ffffff", "efe9dc", "d2cbbb", "a49c8a")
GREEN = ramp("f0ffe8", "b4ffa0", "5ee05a", "22a838", "0e6a24", "063a14")
INK = C("0a0a0e")


def lit(x, y, cx, cy, r):
    """-1..1, positive toward the top-left light."""
    return (-(x - cx) - (y - cy)) / (r * 1.414)


def glow(s, col):
    s.outline(col)


SOFT_GOLD = RF.soft_ramp(C("d8a830"), 6, 0.45)        # dark-first
SOFT_BONE = RF.soft_ramp(C("e2dac6"), 6, 0.26, at=3)
LACQ = RF.soft_ramp(C("2a1e26"), 6, 0.50)


def finish(s, *extra):
    """Refresh finish (STYLE.md): energy is opaque (no translucent glow); each part outlined in its own ink."""
    opaque(s)
    RF.finish_item(s, QB, SILVER, GOLD, BONE, GREEN, SOFT_GOLD, SOFT_BONE, LACQ, *extra)
    return s


# ============================================================================= Quincy
def quincy_cross():
    """The Quincy pentacle: a five-pointed star in a ring, on a bracelet chain."""
    s = Sprite(32)
    cx, cy, R = 15.5, 18.5, 10.2
    ring = {(x, y) for (x, y) in ellipse_set(cx, cy, R, R) if math.hypot(x - cx, y - cy) > R - 1.9}
    for (x, y) in ring:
        l = lit(x, y, cx, cy, R)
        s.put(x, y, SILVER[0] if l > 0.55 else SILVER[1] if l > 0.05 else SILVER[2] if l > -0.5 else SILVER[3])
    pts = [(cx + (R - 1.4) * math.cos(math.radians(-90 + 72 * k)),
            cy + (R - 1.4) * math.sin(math.radians(-90 + 72 * k))) for k in range(5)]
    star = set()
    for k in range(5):
        a, b = pts[k], pts[(k + 2) % 5]
        star.update(line_pts(round(a[0]), round(a[1]), round(b[0]), round(b[1])))
    for (x, y) in star:
        s.put(x, y, QB[1] if lit(x, y, cx, cy, R) > -0.2 else QB[2])
    s.put(int(cx), int(cy - 3), QB[0])
    # bail and bracelet chain rising to both corners
    for (x, y) in ellipse_set(15.5, 6.5, 1.6, 1.6):
        if math.hypot(x - 15.5, y - 6.5) > 0.8:
            s.put(x, y, SILVER[1] if y < 7 else SILVER[3])
    for side in (-1, 1):
        for i in range(6):
            x = int(round(15.5 + side * (2.5 + i * 2.0)))
            y = int(round(5 - i * 0.8 + (i * i) * 0.02))
            s.put(x, y, SILVER[1] if i % 2 == 0 else SILVER[3])
            if i % 2 == 0:
                s.put(x + side, y, SILVER[2])
    s.outline(C("1a2840"))
    s.outline(C("6ac8ff", 70), only=star | ring)
    return s


def bezier_bow(p0, p1, p2, t_mid, t_end):
    """Limb along a quadratic curve, thick in the middle, tapering to the tips.
    Returns {pixel: (t along limb, -1..1 across, negative = outer/lit side)}."""
    curve = bezier(p0, p1, p2, 400)
    out = {}
    for y in range(32):
        for x in range(32):
            t, sd, along = nearest_on_curve(curve, x + 0.5, y + 0.5)
            w = t_end + (t_mid - t_end) * math.sin(math.pi * t)
            if abs(sd) <= w / 2.0:
                out[(x, y)] = (t, sd / (w / 2.0 + 1e-6))
    return out, curve


def kojaku():
    """Uryu's Kojaku: a slim bow of blue-white reishi with a straight light string."""
    s = Sprite(32)
    p0, p2 = (5.5, 27.5), (27.5, 5.5)
    limb, curve = bezier_bow(p0, (5, 5), p2, 3.4, 1.2)
    cols = [QB[1], QB[0], QB[0], QB[2], QB[3]]
    for p, (t, across) in limb.items():
        k = int((across + 1) / 2.0 * (len(cols) - 0.01))
        s.put(*p, cols[k])
    for p in line_pts(7, 26, 26, 7):
        if p not in limb:
            s.put(*p, C("e8f8ff"))
    # grip: a small Quincy cross where the hand holds the bow
    gx, gy = 10, 10
    for (x, y) in [(gx, gy - 1), (gx, gy), (gx, gy + 1), (gx - 1, gy), (gx + 1, gy)]:
        s.put(x, y, QB[4] if (x, y) != (gx, gy) else QB[0])
    finish(s)
    spark(s, 29, 3, C("ffffff"), QB[2])
    return s


def ginrei_kojaku():
    """Ginrei Kojaku: the small Quincy bow of silver light. The grip is the Quincy cross itself, a five-pointed
    star in a ring; two short limbs of silver-white reishi sweep out of it to the tips, a straight string of
    light joins them, and a faint blue glow rims the whole bow."""
    s = Sprite(32)
    p0, p1, p2 = (26.5, 4.5), (5.0, 5.0), (4.5, 26.5)
    limb, curve = bezier_bow(p0, p1, p2, 3.4, 1.2)
    cols = [QB[0], SILVER[0], SILVER[1], SILVER[2], QB[3]]   # outer (lit) edge -> inner edge
    for p, (t, across) in limb.items():
        k = int((across + 1) / 2.0 * (len(cols) - 0.01))
        s.put(*p, cols[k])
    for p in line_pts(26, 5, 5, 26):                          # the string of light
        if p not in limb:
            s.put(*p, C("f0faff"))
    # the Quincy cross at the grip: a silver ring round a dark blue field with a solid five-pointed star
    cx, cy, R = 10.5, 10.5, 6.6
    disc = ellipse_set(cx, cy, R, R)
    for (x, y) in disc:
        r = math.hypot(x - cx, y - cy)
        l = lit(x, y, cx, cy, R)
        if r > R - 1.4:
            s.put(x, y, SILVER[0] if l > 0.35 else SILVER[1] if l > -0.25 else SILVER[3])
        else:
            s.put(x, y, QB[4] if l > -0.1 else QB[5])
    star_pts = []
    for k in range(10):
        rr = (R - 1.5) if k % 2 == 0 else (R - 1.5) * 0.45
        a = math.radians(-90 + 36 * k)
        star_pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    star = poly_set(star_pts) & disc
    for (x, y) in star:
        l = lit(x, y, cx, cy, R * 0.6)
        s.put(x, y, C("ffffff") if l > 0.2 else QB[0] if l > -0.4 else QB[1])
    # sparks of reishi gathering at the tips
    for (x, y) in ((28, 3), (29, 2), (3, 28), (2, 29)):
        s.put(x, y, QB[1])
    return finish(s)


def seele_schneider():
    s = Sprite(32)
    blade_core, blade_mid, blade_dark = QB[0], QB[2], QB[4]

    def f(u, v):
        # thin reishi blade with a buzzing (serrated) edge
        if 22 <= u <= 59 - abs(v) * 2:
            if v == 0:
                return blade_core
            if v == -1:
                return QB[1]
            if v == 1:
                return blade_mid
            if abs(v) == 2 and (u // 2) % 2 == 0 and 24 <= u < 56:
                return QB[1] if v < 0 else QB[3]          # saw teeth, notched between
            if abs(v) == 3 and u % 8 == 1 and 26 <= u < 54:
                return QB[2] if v < 0 else QB[4]          # tooth points
        # small silver guard
        if 19 <= u <= 21 and abs(v) <= 3:
            return SILVER[0] if v < -1 else SILVER[3] if v > 1 else SILVER[1]
        # silver cylindrical hilt with grip rings
        if 5 <= u <= 18 and abs(v) <= 1:
            if u % 4 == 0:
                return SILVER[3]
            return SILVER[0] if v == -1 else SILVER[1] if v == 0 else SILVER[2]
        if 3 <= u <= 4 and abs(v) <= 1:
            return QB[3] if v < 1 else QB[4]
        return None

    paint_uv(s, f)
    return finish(s)


def ginto():
    """Silver tubes of liquid reishi: one large, one small behind it."""
    s = Sprite(32)

    def tube(u0, u1, w, off):
        def f(u, v):
            vv = v - off
            if not (u0 <= u <= u1 and abs(vv) <= w):
                return None
            if u <= u0 + 2 or u >= u1 - 1:              # silver caps
                return SILVER[0] if vv < 0 else SILVER[2] if vv == 0 else SILVER[3]
            if abs(vv) == w:
                return SILVER[1] if vv < 0 else SILVER[3]
            # glass window with blue reishi inside
            return QB[0] if vv == -w + 1 and u % 5 else QB[2] if vv <= 0 else QB[3]
        return f

    paint_uv(s, tube(30, 50, 2, -8))
    paint_uv(s, tube(12, 46, 3, 2))
    s.outline(C("1a2a3e"))
    s.put(20, 10, C("ffffff"))
    return s


# ============================================================================= Fullbringer
def locket(s, cx, cy, body, inset, rim_dark):
    shape = ellipse_set(cx, cy, 7.2, 8.4)
    RF.soft_shade(s, shape, SOFT_GOLD, 1, 5, curve=0.3)
    for (x, y) in ellipse_set(cx, cy, 7.2, 8.4):
        if math.hypot((x - cx) / 7.2, (y - cy) / 8.4) > 0.86:
            pass
    ring = {(x, y) for (x, y) in ellipse_set(cx, cy, 5.2, 6.2) if math.hypot((x - cx) / 5.2, (y - cy) / 6.2) > 0.78}
    for (x, y) in ring:                                  # an engraved rim: beads every third pixel
        s.put(x, y, body[3] if (x * 2 + y) % 3 else rim_dark)
    for (x, y) in ellipse_set(cx, cy, 3.4, 4.2):
        s.put(x, y, inset[0] if lit(x, y, cx, cy, 4) > 0.3 else inset[1] if lit(x, y, cx, cy, 4) > -0.3 else inset[2])
    return shape


def memento():
    """A keepsake: a worn gold locket with a red stone, on a fine chain."""
    s = Sprite(32)
    gold = [GOLD[0], GOLD[1], GOLD[2], GOLD[3]]
    locket(s, 15.5, 19.5, gold, ramp("ff9a8a", "d83a3a", "8a1418"), GOLD[3])
    # bail, chain loop
    for (x, y) in [(15, 10), (16, 10), (15, 9), (16, 9)]:
        s.put(x, y, GOLD[1] if y == 9 else GOLD[2])
    for i in range(14):
        a = math.radians(200 + i * 10)
        x = int(round(15.5 + 11 * math.cos(a)))
        y = int(round(9 + 7 * math.sin(a)))
        s.put(x, y, GOLD[1] if i % 2 else GOLD[3])
    s.put(13, 18, C("ffffff"))
    return finish(s)


def fullbring_focus():
    """The Memento awakened: cased in bone-white Fullbring with black markings, green light."""
    s = Sprite(32)
    shape = locket(s, 15.5, 18.5, [BONE[0], BONE[1], BONE[2], BONE[3]], GREEN[1:4], C("161618"))
    # black markings flowing over the casing
    for (x, y) in [(10, 13), (11, 12), (12, 12), (20, 24), (21, 23), (21, 22), (9, 20), (9, 21), (10, 22),
                   (22, 15), (22, 16), (13, 26), (14, 26), (17, 26)]:
        s.put(x, y, C("161618"))
    # bone spikes / fins growing off the sides
    for side in (-1, 1):
        for (dx, dy) in [(8, -4), (9, -5), (10, -6), (8, 2), (9, 3), (10, 4), (8, -1), (9, -1)]:
            s.put(int(15.5 + side * dx), int(18.5 + dy), BONE[1] if side < 0 else BONE[2])
    # crown spike instead of the bail
    for (x, y) in [(15, 9), (16, 9), (15, 8), (16, 7), (16, 8), (15, 10), (16, 10)]:
        s.put(x, y, BONE[0] if x == 15 else BONE[2])
    s.put(13, 16, C("ffffff"))
    s.outline(C("0a1a0c"))
    s.outline(C("5ee05a", 110))
    for (x, y) in [(4, 6), (27, 9), (26, 28), (5, 27)]:
        s.put(x, y, GREEN[1])
    return s


# ============================================================================= projectiles
def heilig_pfeil():
    """A Holy Arrow: a bolt of blue-white Reishi with a sharp head and light fletching."""
    s = Sprite(32)
    for y in range(32):
        for x in range(32):
            a, b = ab(x, y)
            c = None
            if -14 <= a <= 6.5:
                if abs(b) <= 0.75:
                    c = QB[0]
                elif abs(b) <= 1.6:
                    c = QB[2] if b < 0 else QB[3]
            if 6.5 < a <= 15:
                w = 3.4 * (15 - a) / 8.5
                if abs(b) <= w:
                    c = QB[0] if abs(b) <= w * 0.35 else QB[1] if b < 0 else QB[3]
            if -15 <= a <= -9 and 1.6 < abs(b) <= 1.6 + (-9 - a) * 0.7:
                c = QB[2] if b < 0 else QB[4]                  # fletching
            if c is not None:
                s.put(x, y, c)
    finish(s)
    for (a, b) in [(-11, -5), (2, -5)]:
        spark(s, *ab_xy(a, b), C("ffffff"), QB[2])
    return s


def bringer_blast():
    """Black-edged green wave."""
    cols = [C("0a0e0a"), GREEN[4], GREEN[2], GREEN[0], GREEN[1], GREEN[3], C("0a140c")]
    s, pts = wave_crescent(cols, 1.4, 63)
    return finish(s, cols)


def bringer_blade():
    """The Clad Fullbring blade wave: a long, thin slash of white-green light, black edged."""
    s = Sprite(32)
    R, cxa = 19.0, -12.0
    for y in range(32):
        for x in range(32):
            a, b = ab(x, y)
            d = math.hypot(a - cxa, b * 0.9)
            w = 3.4 * max(0.0, 1 - (abs(b) / 15.5) ** 2)
            if R - w <= d <= R and abs(b) < 15.5:
                t = (R - d) / max(w, 0.01)
                c = C("0a140c") if t < 0.18 else GREEN[0] if t < 0.45 else GREEN[1] if t < 0.7 else GREEN[3]
                s.put(x, y, c)
    return finish(s)


def bala():
    """A Bala: a compressed bullet of crimson reiatsu fired from the fist, with speed lines."""
    s = Sprite(32)
    cols = [C("ffffff"), C("ffd8ea"), C("ff78b0"), C("e02a6a"), C("a00c44"), C("5a0626")]
    for y in range(32):
        for x in range(32):
            a, b = ab(x, y)
            r = math.hypot((a - 4.5) / 8.5, b / 5.0)
            if r <= 1.0 and a > -4.2:
                k = min(5, int((math.hypot((a - 6.5) / 8.5, (b + 0.8) / 5.0)) * 5.2))
                s.put(x, y, cols[k])
    finish(s, cols)
    for (bb, a0, a1) in [(-3.2, -13, -6), (0.0, -15, -6), (3.2, -12, -7), (-5.5, -9, -7), (5.6, -10, -8)]:
        for k in range(int(a0 * 2), int(a1 * 2)):
            p = ab_xy(k / 2.0, bb)
            if not s.has(*p):
                s.put(*p, cols[2] if abs(bb) < 4 else cols[3])
    return s


def luz_de_la_luna():
    """Ulquiorra's green javelin of light, with a small crossbar."""
    s = Sprite(32)
    for y in range(32):
        for x in range(32):
            a, b = ab(x, y)
            c = None
            if -15.5 <= a <= 5:
                if abs(b) <= 0.7:
                    c = GREEN[0]
                elif abs(b) <= 1.4:
                    c = GREEN[2] if b < 0 else GREEN[3]
            if 4 < a <= 15.5:
                w = 2.8 * math.sin(math.pi * (15.5 - a) / 11.5) ** 0.7 if a > 4 else 0
                w = min(w, 2.8)
                if abs(b) <= max(w, 0.6):
                    c = GREEN[0] if abs(b) <= w * 0.35 else GREEN[1] if b < 0 else GREEN[3]
            if 2.5 <= a <= 4 and abs(b) <= 4.2:
                c = GREEN[1] if b < 0 else GREEN[3]           # crossbar
            if c is not None:
                s.put(x, y, c)
    return finish(s)


# ============================================================================= faction gear
def lieutenants_badge():
    """Armband: a wooden badge plate with the division number and flower, on a white band."""
    s = Sprite(32)
    cx, cy = 15.5, 20
    band = set()
    for (x, y) in ellipse_set(cx, cy, 13.5, 6.5):
        if math.hypot((x - cx) / 13.5, (y - cy) / 6.5) > 0.58 or y > cy + 2:
            band.add((x, y))
    cloth = ramp("ffffff", "e8e8ee", "c8c8d2", "9a9aaa")
    for (x, y) in band:
        back = y < cy
        l = lit(x, y, cx, cy, 13)
        k = 2 if back else (0 if l > 0.4 else 1)
        if y >= cy + 5:
            k = 2
        s.put(x, y, cloth[k] if not back else cloth[3] if y < cy - 4 else cloth[2])
    # badge plate
    wood = ramp("f6e6c0", "e2c890", "b8945a", "7a5a30")
    for y in range(6, 24):
        for x in range(10, 22):
            c = wood[1]
            if x == 10 or y == 6:
                c = wood[0]
            if x == 21 or y == 23:
                c = wood[3]
            elif x == 20 or y == 22:
                c = wood[2]
            s.put(x, y, c)
    # division number (kanji-like strokes) and the flower crest
    for (x, y) in [(13, 9), (14, 9), (15, 9), (16, 9), (17, 9), (18, 9), (15, 8), (15, 10), (15, 11),
                   (15, 12), (14, 12), (16, 12), (13, 13), (17, 13)]:
        s.put(x, y, INK)
    for (x, y) in [(15, 16), (16, 16), (14, 17), (17, 17), (14, 18), (17, 18), (15, 19), (16, 19)]:
        s.put(x, y, C("c42a3a"))
    s.put(15, 17, C("f0c040"))
    s.put(16, 18, C("f0c040"))
    s.put(15, 18, C("f0c040"))
    s.put(16, 17, C("f0c040"))
    # red cords tying it on
    for (x, y) in [(9, 13), (8, 14), (22, 13), (23, 14), (9, 17), (22, 17)]:
        s.put(x, y, C("c42a3a"))
    s.outline(C("2a1e14"))
    return s


def kenpachi_eyepatch():
    s = Sprite(32)
    cx, cy = 15.5, 17.5
    patch = ellipse_set(cx, cy, 8.5, 7.2)
    blk = ramp("5a5a66", "34343c", "202026", "121216")
    for (x, y) in patch:
        l = lit(x, y, cx, cy, 8)
        s.put(x, y, blk[0] if l > 0.65 else blk[1] if l > 0.1 else blk[2] if l > -0.55 else blk[3])
    # stitched border
    for (x, y) in patch:
        r = math.hypot((x - cx) / 8.5, (y - cy) / 7.2)
        if 0.74 < r < 0.9 and (x + y) % 2 == 0:
            s.put(x, y, C("6a6a78"))
    # strap going off to both sides and up
    for side in (-1, 1):
        for i in range(12):
            x = int(round(cx + side * (8 + i * 0.6)))
            y = int(round(cy - 2 - i * 1.15))
            s.put(x, y, blk[2])
            s.put(x, y + 1, blk[3])
    s.outline(C("050506"))
    # Kenpachi's yellow reiatsu leaking out round the edges
    for (x, y) in [(6, 9), (25, 26), (4, 20), (27, 13), (9, 27), (22, 6)]:
        s.put(x, y, C("f8e060", 230))
    for (x, y) in [(5, 10), (26, 25)]:
        s.put(x, y, C("c8a020", 200))
    return s


DIGITS = {
    "1": ["..##.", ".###.", "#.##.", "..##.", "..##.", "..##.", "..##.", "#####"],
    "4": ["...##", "..###", ".#.##", "#..##", "#####", "...##", "...##", "...##"],
    "5": ["#####", "##...", "##...", "####.", "...##", "...##", "#..##", ".###."],
    "6": [".###.", "##...", "##...", "####.", "##.##", "##.##", "##.##", ".###."],
}
SIGIL_ACCENT = {"6": "4ab8f0", "5": "8a4ac0", "4": "2aa860", "1": "4a6ac8"}


def espada_sigil(n):
    """A diamond tablet of Las Noches stone with the Espada's number, rimmed in its colour."""
    s = Sprite(32)
    acc = C(SIGIL_ACCENT[n])
    acc_hi, acc_d = mix(acc, C("ffffff"), 0.45), darken(acc, 0.55)
    cx, cy = 15.5, 15.5
    shape = {(x, y) for y in range(32) for x in range(32) if abs(x - cx) + abs(y - cy) <= 14.5}
    inner = {(x, y) for (x, y) in shape if abs(x - cx) + abs(y - cy) <= 11.5}
    stone = ramp("ffffff", "eeece6", "d4d0c6", "a8a296")
    for (x, y) in shape:
        if (x, y) in inner:
            l = lit(x, y, cx, cy, 11)
            s.put(x, y, stone[0] if l > 0.6 else stone[1] if l > -0.2 else stone[2])
        else:
            l = (cx - x) + (cy - y)
            s.put(x, y, acc_hi if l > 4 else acc if l > -4 else acc_d)
    for (x, y) in inner:
        if abs(x - cx) + abs(y - cy) > 10.6:
            s.put(x, y, stone[3])
    # the number, tattoo-black, in the centre
    rows = DIGITS[n]
    ox, oy = 13, 12
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch == "#":
                s.put(ox + i, oy + j, INK)
    # crescent of Las Noches above, small gem below
    for (x, y) in [(14, 6), (15, 6), (16, 6), (17, 6), (13, 7), (18, 7)]:
        s.put(x, y, stone[3])
    for (x, y) in [(15, 23), (16, 23), (15, 24), (16, 24)]:
        s.put(x, y, acc_hi if (x, y) == (15, 23) else acc if y == 23 or x == 15 else acc_d)
    s.outline(C("14141a"))
    return s


def hogyoku():
    """A small violet orb, glowing from within, with a cross of light."""
    s = Sprite(32)
    cx, cy, r = 15.5, 16.5, 8.2
    cols = ramp("1a0a2e", "3a1a5e", "6a3aa0", "a070e0", "d8c0ff", "ffffff")
    for (x, y) in ellipse_set(cx, cy, r, r):
        d = math.hypot(x - (cx - 1.5), y - (cy - 1.5)) / (r + 1.5)
        k = 5 - min(5, int(d * 6.2))
        if math.hypot(x - cx, y - cy) > r - 1.2:
            k = min(k, 1)
        s.put(x, y, cols[max(0, k)])
    s.outline(C("0a0414"))
    # four-point flare
    for i in range(1, 7):
        al = 255 - i * 30
        for (dx, dy) in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            p = (int(cx - 1.5) + dx * (i + 1), int(cy - 1.5) + dy * (i + 1))
            if not s.has(*p):
                s.put(*p, C("e8d8ff", al))
    s.put(int(cx - 2), int(cy - 2), C("ffffff"))
    s.outline(C("a070e0", 70))
    for (x, y) in [(5, 6), (26, 25), (27, 8)]:
        s.put(x, y, C("d8c0ff"))
    return s


def royal_feast():
    """A black lacquer jubako (tiered box), lid off, heaped with a feast: rice with a nori band, salmon slices,
    a rolled omelette, a shiso leaf and pink fish cake. Lacquer and food softly shaded, no dither."""
    s = Sprite(32)
    red = RF.soft_ramp(C("b02a24"), 5, 0.40)
    rice = RF.soft_ramp(C("eeeae0"), 4, 0.18, at=2)
    salmon = RF.soft_ramp(C("f08458"), 4, 0.35)
    egg = RF.soft_ramp(C("f0c838"), 4, 0.35)
    leaf = RF.soft_ramp(C("3aa83a"), 4, 0.40)
    front = {(x, y) for y in range(15, 29) for x in range(4, 26)}
    side = {(x, y) for x in range(26, 30) for y in range(12, 29) if 12 + (x - 26) * -0.75 + 3 <= y + 0 and y <= 28 - (x - 26) * 0.75}
    RF.soft_shade(s, front, LACQ, 1, 4)
    RF.soft_shade(s, side, LACQ, 0, 2)
    for (x, y) in front:
        if y in (21, 22):
            s.put(x, y, SOFT_GOLD[4] if y == 21 else SOFT_GOLD[2])
        if x == 4:
            s.put(x, y, LACQ[5])
    for (x, y) in side:
        if 21 - (x - 26) * 0.75 <= y <= 22 - (x - 26) * 0.75:
            s.put(x, y, SOFT_GOLD[1])
    top = poly_set([(4, 14), (25, 14), (29, 10), (9, 10)])
    RF.soft_shade(s, top, red, 1, 3)
    for (x, y) in top:                                  # the red rim of the open tier
        if y == 14 or (x, y - 1) not in top:
            s.put(x, y, red[4] if y < 14 else red[0])
    rice_pts = ellipse_set(11.5, 10.0, 4.2, 2.8) | poly_set([(6, 13), (14, 13), (16, 11), (9, 11)])
    RF.soft_shade(s, rice_pts, rice, 0, 3)
    for y in range(8, 13):
        s.put(11, y, C("1a2a14"))
        s.put(12, y, C("24381c"))                       # nori band
    for i, x0 in enumerate((16, 19, 22)):              # three salmon slices, white fat lines
        sl = poly_set([(x0, 13), (x0 + 3, 13), (x0 + 4, 11), (x0 + 1, 11)])
        RF.soft_shade(s, sl, salmon, 1, 3)
        for (x, y) in sl:
            if (x - y) % 3 == 0:
                s.put(x, y, C("ffd8c4"))
    roll = {(x, y) for x in range(18, 23) for y in range(8, 11)}
    RF.soft_shade(s, roll, egg, 0, 3)
    s.put(18, 9, egg[0])
    s.put(18, 8, egg[1])
    lf = {(24, 7), (25, 7), (24, 8), (25, 8), (26, 8), (25, 9), (26, 9), (27, 9), (26, 10)}
    RF.soft_shade(s, lf, leaf, 0, 3)
    for (x, y) in [(15, 8), (16, 8), (15, 9), (16, 9)]:
        s.put(x, y, C("ffb4cc") if y == 8 else C("f07aa0"))  # pink fish cake
    for (x, y) in [(14, 17), (15, 17), (13, 18), (16, 18), (14, 19), (15, 19)]:
        s.put(x, y, SOFT_GOLD[4])                       # gold crests on each tier
    s.put(14, 18, SOFT_GOLD[5])
    s.put(15, 18, SOFT_GOLD[2])
    for (x, y) in [(14, 24), (15, 24), (13, 25), (16, 25), (14, 26), (15, 26)]:
        s.put(x, y, SOFT_GOLD[3])
    return finish(s, red, rice, salmon, egg, leaf)


def hollow_mask_shard():
    """A broken jaw piece of a Hollow mask with a row of teeth (an Arrancar's remnant): bone shaded softly from
    the top-left, a dark mouth line, square teeth, hard cracks running down from the broken top edge."""
    s = Sprite(32)
    rng = random.Random(5)
    shape = poly_set([(3, 14), (9, 9), (14, 12), (19, 8), (24, 11), (29, 9), (28, 17), (24, 23), (16, 27), (8, 25), (4, 20)])
    RF.soft_shade(s, shape, SOFT_BONE, 1, 5, curve=0.3)
    RF.shade_edge(s, shape, SOFT_BONE)
    mouth = C("2a1c1c")
    for x in range(8, 26):
        y = 16 + int(abs(x - 17) * 0.18)
        s.put(x, y, mouth)
        if x % 3 != 0:                                  # upper teeth: two-pixel blocks, lit on top
            s.put(x, y - 1, SOFT_BONE[5] if x % 3 == 1 else SOFT_BONE[3])
            s.put(x, y + 1, SOFT_BONE[4] if x % 3 == 1 else SOFT_BONE[2])
        else:
            s.put(x, y - 1, mouth)
            s.put(x, y + 1, mouth)
    for (x0, y0, n) in [(9, 10, 4), (19, 9, 5), (27, 11, 3)]:
        x, y = x0, y0
        for _ in range(n):
            s.put(x, y, SOFT_BONE[0])
            if s.has(x + 1, y):
                s.put(x + 1, y, SOFT_BONE[5])          # the crack's lit lip
            x += rng.choice((-1, 0, 1))
            y += 1
    return finish(s)


# ============================================================================= charms
def bone_charm():
    s = Sprite(32)
    cord = ramp("a07450", "6e4a2a", "4a2e18")
    # cord loop
    for i in range(40):
        a = math.radians(180 + i * 4.5)
        x = int(round(15.5 + 8 * math.cos(a)))
        y = int(round(10 + 8 * math.sin(a)))
        s.put(x, y, cord[0] if x < 16 else cord[1])
    for y in range(10, 13):
        s.put(7 + (y - 10), y, cord[1])
        s.put(24 - (y - 10), y, cord[2])
    # carved little skull
    cx, cy = 15.5, 18.5
    skull = ellipse_set(cx, cy - 1, 5.6, 5.0) | {(x, y) for x in range(12, 20) for y in range(19, 25)}
    for (x, y) in skull:
        l = lit(x, y, cx, cy, 6)
        s.put(x, y, BONE[0] if l > 0.4 else BONE[1] if l > -0.2 else BONE[2])
    for (x, y) in [(13, 18), (14, 18), (13, 19), (17, 18), (18, 18), (18, 19)]:
        s.put(x, y, INK)
    s.put(15, 21, BONE[3])
    s.put(16, 21, BONE[3])
    for x in range(12, 20):
        s.put(x, 23, BONE[3] if x % 2 else BONE[1])
    # beads of cord where it is tied, fangs hanging either side
    for (x, y) in [(10, 12), (21, 12)]:
        s.put(x, y, C("c42a3a"))
    for side in (-1, 1):
        for k in range(4):
            s.put(int(cx + side * 7.5), 15 + k, BONE[1] if k < 3 else BONE[3])
        s.put(int(cx + side * 7.5) - (side > 0), 14, cord[1])
    s.outline(C("2a1e14"))
    return s


def reishi_ward():
    """A ward talisman: a paper strip with a glowing blue seal circle and a red tassel."""
    s = Sprite(32)
    paper = ramp("fffbe8", "f2e8c4", "d8c898", "a8946a")
    for y in range(2, 25):
        for x in range(10, 22):
            c = paper[1]
            if x == 10 or y == 2:
                c = paper[0]
            if x == 21 or y == 24:
                c = paper[3]
            elif x == 20:
                c = paper[2]
            s.put(x, y, c)
    # glowing seal circle with a star in it
    cx, cy = 15.5, 11.5
    for (x, y) in ellipse_set(cx, cy, 4.6, 4.6):
        if math.hypot(x - cx, y - cy) > 3.5:
            s.put(x, y, QB[3])
    for (x, y) in [(15, 9), (16, 9), (14, 11), (17, 11), (15, 13), (16, 13), (15, 10), (16, 12), (15, 11), (16, 11)]:
        s.put(x, y, QB[2])
    s.put(15, 11, QB[0])
    # brush strokes below
    for (x, y) in [(13, 17), (14, 17), (15, 17), (16, 17), (17, 17), (18, 17), (15, 18), (15, 19), (16, 20),
                   (14, 21), (17, 21), (13, 22), (18, 22)]:
        s.put(x, y, INK)
    s.outline(C("3a2e1a"))
    # red tassel
    for (x, y) in [(15, 26), (16, 26), (15, 27), (16, 27), (14, 28), (15, 28), (16, 28), (17, 28), (14, 29), (15, 29),
                   (16, 29), (17, 29), (15, 30), (16, 30)]:
        s.put(x, y, C("e04a3a") if x < 16 else C("a01e1a"))
    s.put(15, 25, C("f0c040"))
    s.put(16, 25, C("c8961c"))
    s.outline(C("2a0806"), only={(x, y) for y in range(25, 31) for x in range(13, 19)})
    s.outline(C("6ac8ff", 60))
    return s


def soul_chain_link():
    """A length of the Chain of Fate: the round chest plate, links, and a broken end."""
    s = Sprite(32)
    iron = ramp("eef4fa", "bcc6d0", "8a96a4", "5a6472", "343a44")
    # links along the diagonal (a = along, b = across): face-on rings alternate with edge-on bars
    centres = [-12.0, -5.5, 1.0, 7.5, 13.0]
    for y in range(32):
        for x in range(32):
            a, b = ab(x, y)
            for i, a0 in enumerate(centres):
                da = a - a0
                if i % 2 == 0:
                    r = math.hypot(da / 4.0, b / 2.9)
                    broken = i == len(centres) - 1 and da > 1.2 and b < 0
                    if 0.5 < r <= 1.0 and not broken:
                        l = -b / 2.9 - da / 8.0
                        s.put(x, y, iron[0] if l > 0.45 else iron[1] if l > 0 else iron[2] if l > -0.5 else iron[3])
                else:
                    if abs(da) <= 3.6 and abs(b) <= 0.8:
                        s.put(x, y, iron[1] if b < 0 else iron[3])
    s.outline(C("12161c"))
    # a faint soul-blue sheen
    s.outline(C("8ad0ff", 70))
    return s


ALL = {
    "quincy_cross": quincy_cross, "kojaku": kojaku, "ginrei_kojaku": ginrei_kojaku,
    "seele_schneider": seele_schneider, "ginto": ginto,
    "memento": memento, "fullbring_focus": fullbring_focus,
    "lieutenants_badge": lieutenants_badge, "kenpachi_eyepatch": kenpachi_eyepatch,
    "espada_sigil_6": lambda: espada_sigil("6"), "espada_sigil_5": lambda: espada_sigil("5"),
    "espada_sigil_4": lambda: espada_sigil("4"), "espada_sigil_1": lambda: espada_sigil("1"),
    "hogyoku": hogyoku, "royal_feast": royal_feast, "hollow_mask_shard": hollow_mask_shard,
    "bone_charm": bone_charm, "reishi_ward": reishi_ward, "soul_chain_link": soul_chain_link,
    "heilig_pfeil": heilig_pfeil, "bringer_blast": bringer_blast, "bringer_blade": bringer_blade,
    "bala": bala, "luz_de_la_luna": luz_de_la_luna,
}


def main():
    for name, fn in ALL.items():
        fn().save(os.path.join(ITEM_DIR, name + ".png"))


if __name__ == "__main__":
    main()
