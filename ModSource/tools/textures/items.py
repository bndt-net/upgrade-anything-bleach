"""Non-weapon item textures (32x32): mask, Shihakusho, drops, materials."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pixlib import *  # noqa: E402,F401,F403

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import garments  # noqa: E402  (hakama and waraji icons match the worn layers)

BONE = ramp("ffffff", "efece4", "d2cdc2", "a9a397")      # hi, mid, shadow, deep
BLK = ramp("4a4a56", "2c2c34", "1c1c22", "101014")


def mirror_x(pts, w=32):
    return {(w - 1 - x, y) for x, y in pts}


def shade_level(x, y, cx, cy, rx, ry):
    """0 = highlight .. 3 = deep shadow, for a dome lit from the top-left."""
    dx, dy = (x - cx) / rx, (y - cy) / ry
    d = -0.62 * dx - 0.55 * dy + 0.35 * max(0.0, 1 - dx * dx - dy * dy) ** 0.5
    if d > 0.42:
        return 0
    if d > -0.12:
        return 1
    if d > -0.52:
        return 2
    return 3


# ---------------------------------------------------------------------------
def hollow_mask():
    s = Sprite(32)
    hw = [5, 8, 9, 10, 10, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 10, 10, 10, 10, 9, 9, 9, 8, 8, 7, 7, 6, 5]
    shape = set()
    for i, w in enumerate(hw):
        y = 2 + i
        for x in range(16 - w, 16 + w):
            shape.add((x, y))
    red = ramp("f04a3c", "d22626", "a81818", "781010")

    def stripe(x, y):
        # two bold red stripes on the viewer's right half, bending with the face
        bend = 0 if y < 16 else (y - 16) // 4
        c1 = 19 - bend
        c2 = 23 - bend
        return c1 <= x <= c1 + 1 or c2 <= x <= c2 + 1

    for (x, y) in shape:
        lv = shade_level(x, y, 15.5, 13, 11, 15)
        # bevel the silhouette edge
        if (x + 1, y) not in shape or (x, y + 1) not in shape:
            lv = max(lv, 2)
        elif (x - 1, y) not in shape or (x, y - 1) not in shape:
            lv = min(lv, 1) if lv < 3 else 2
        s.put(x, y, (red if stripe(x, y) and y < 27 else BONE)[lv])

    # brow ridges and cheekbones (shadow lines)
    for x in range(8, 14):
        s.put(x, 11, BONE[2] if not stripe(x, 11) else red[2])
        s.put(31 - x, 11, BONE[2] if not stripe(31 - x, 11) else red[2])
    # eye holes: black sclera, yellow iris
    eye = poly_set([(8, 12), (14, 13), (13, 15), (9, 14)])
    for (x, y) in eye:
        s.put(x, y, C("08080a"))
        s.put(31 - x, y, C("08080a"))
    for (x, y, c) in [(11, 13, "f6d82a"), (12, 13, "f6d82a"), (12, 14, "c89a10"), (11, 14, "1a1408")]:
        s.put(x, y, C(c))
        s.put(31 - x, y, C(c))
    # highlight under eyes
    for x in range(9, 13):
        s.put(x, 16, BONE[0])
    # nose slits
    for p in [(14, 18), (17, 18), (14, 19), (17, 19)]:
        s.put(*p, BONE[3] if p[0] < 16 else red[3])
    # mouth: lip line, upper teeth, gap, lower teeth
    for x in range(10, 22):
        s.put(x, 21, C("2a1c1c"))
        s.put(x, 24, C("2a1c1c"))
    for x in range(11, 21):
        s.put(x, 25, C("2a1c1c") if x in (11, 20) else None) if False else None
    for x in range(10, 22):
        for y in (22, 23):
            if x % 2 == 1:
                s.put(x, y, C("6a6258"))
            else:
                s.put(x, y, BONE[0] if y == 22 else BONE[1])
    for x in range(11, 21):
        s.put(x, 25, C("6a6258") if x % 2 == 1 else BONE[2])
    for x in range(12, 20):
        s.put(x, 26, C("2a1c1c"))
    s.outline(keep=0.28)
    return s


# ---------------------------------------------------------------------------
def kosode():
    s = Sprite(32)
    P = {"h": BLK[0], "m": BLK[1], "d": BLK[2], "k": BLK[3], "W": C("ffffff"), "w": C("cfd0d6")}

    def lx(y):
        return 12 + (y - 3) * 0.3

    def rx(y):
        return 19 - (y - 3) * 0.3

    for y in range(2, 29):
        for x in range(1, 31):
            body = 9 <= x <= 22 and 4 <= y <= 27
            sleeve = (2 <= x <= 8 or 23 <= x <= 29) and 5 <= y <= 22 and not (
                (x in (2, 29) and y == 22))
            shoulder = 4 <= y and (3 <= x <= 28) and y <= 5
            collar_back = 2 <= y <= 3 and 12 <= x <= 19
            if not (body or sleeve or shoulder or collar_back):
                continue
            c = "m"
            if collar_back:
                c = "h" if y == 2 else "k"
            # sleeve folds and shading
            if sleeve and not body:
                if x in (2, 23):
                    c = "h"
                elif x in (8, 29) or y == 22:
                    c = "d"
                elif x in (5, 26) and 9 <= y <= 20:
                    c = "d"
                elif x in (4, 25) and 9 <= y <= 20:
                    c = "h"
            if body:
                if x == 9:
                    c = "h"
                if x == 22:
                    c = "d"
                if y >= 22 and x in (12, 19):
                    c = "d"
                if y >= 22 and x in (11, 18):
                    c = "h"
                if y == 27:
                    c = "d"
            # V neck: white under-collar lines converging at the sash, black lapels outside
            if 3 <= y <= 17:
                a, b = lx(y), rx(y)
                if int(a) == x and y <= 17:
                    c = "W"
                elif int(b + 0.5) == x and y <= 12:
                    c = "w" if y > 9 else "W"
                elif int(a) - 1 == x or int(a) - 2 == x:
                    c = "h"
                elif int(a) < x < int(b + 0.5) and y <= 12:
                    c = "k"
            # white sash
            if 9 <= x <= 22 and 18 <= y <= 20:
                c = "W" if y < 20 else "w"
                if x == 22:
                    c = "w"
            s.put(x, y, P[c])
    s.outline(C("060608"))
    return s


# ---------------------------------------------------------------------------
def hell_butterfly():
    s = Sprite(32)
    fore = poly_set([(15, 11), (9, 5), (3, 3), (1, 6), (3, 11), (7, 15), (14, 16)])
    hind = poly_set([(15, 16), (8, 16), (4, 19), (4, 23), (7, 25), (6, 30), (9, 27), (12, 24), (15, 20)])
    wings = fore | hind
    wings = {p for p in wings if p[0] <= 14}
    purple = ramp("e070e0", "a43cb4", "6a2280")
    for (x, y) in wings:
        c = C("17141c")
        # vein / edge shading
        if (x - 1, y) not in wings or (x, y - 1) not in wings:
            c = C("2e2838")
        if (x, y) in fore and (x + y) % 5 == 0 and x < 12:
            c = C("0c0a10")
        s.put(x, y, c)
        s.put(31 - x, y, c)
    # magenta markings: band along forewing tip, spots on hind wing
    marks = [(3, 5, 0), (4, 5, 1), (2, 7, 1), (3, 8, 2), (5, 4, 1), (6, 5, 2), (4, 9, 2),
             (6, 18, 0), (5, 20, 1), (6, 21, 2), (7, 19, 1), (6, 23, 1), (7, 24, 2), (6, 27, 2),
             (9, 12, 2), (10, 9, 2)]
    for x, y, k in marks:
        s.put(x, y, purple[k])
        s.put(31 - x, y, purple[k])
    # body
    for y in range(9, 25):
        w = 1 if y < 12 or y > 21 else 1
        s.put(15, y, C("3a3444"))
        s.put(16, y, C("17141c"))
    s.put(15, 8, C("3a3444"))
    s.put(16, 8, C("17141c"))
    # antennae
    s.line(15, 7, 12, 2, C("17141c"))
    s.line(16, 7, 19, 2, C("17141c"))
    s.put(11, 1, C("6a2280"))
    s.put(20, 1, C("6a2280"))
    s.outline(C("060508"))
    return s


def garganta_shard():
    s = Sprite(32)
    pts = [(14, 1), (17, 5), (16, 7), (20, 9), (19, 12), (23, 14), (21, 17), (24, 20),
           (20, 22), (21, 26), (17, 25), (15, 30), (13, 26), (9, 27), (11, 22), (7, 20),
           (10, 17), (8, 13), (12, 11), (10, 7), (13, 6)]
    shape = poly_set(pts)
    rng = random.Random(7)
    # distance to edge
    def depth(p):
        x, y = p
        for d in range(1, 8):
            for dx, dy in N8:
                if (x + dx * d, y + dy * d) not in shape:
                    return d
        return 8
    glow = [C("10080f"), C("1e1030"), C("3a1e5e"), C("287e8c"), C("6ee0e0"), C("d8ffff")]
    for p in shape:
        d = depth(p)
        x, y = p
        core = abs((x - 15.5) - (y - 15) * -0.05) < 1.2 and 5 < y < 26
        if d == 1:
            c = C("1c1a24") if ((p[0] - 1, p[1]) not in shape or (p[0], p[1] - 1) not in shape) else C("06050a")
        elif d == 2:
            c = glow[1]
        elif d == 3:
            c = glow[2] if (x + y) % 3 else glow[3]
        else:
            c = glow[3] if not core else glow[4]
        if core and d >= 3 and 10 < y < 21 and abs(x - 15.5) < 0.6:
            c = glow[5]
        s.put(x, y, c)
    # crack line through the middle
    for (x, y) in line_pts(15, 5, 16, 26):
        if (x, y) in shape and s.get(x, y) not in (glow[5],):
            s.put(x, y, glow[4] if 8 < y < 23 else glow[3])
    s.outline(C("030205"))
    return s


def hollow_fragment():
    s = Sprite(32)
    pts = [(6, 7), (12, 4), (19, 4), (24, 6), (22, 10), (26, 13), (23, 16), (25, 21), (22, 26),
           (6, 26), (8, 21), (4, 18), (7, 15), (4, 11)]
    shape = poly_set(pts)
    for (x, y) in shape:
        lv = shade_level(x, y, 15, 14, 11, 12)
        if (x + 1, y) not in shape or (x, y + 1) not in shape:
            lv = max(lv, 2)
        elif (x - 1, y) not in shape or (x, y - 1) not in shape:
            lv = 0
        s.put(x, y, BONE[lv])
    # half an eye hole near the break
    for p in poly_set([(14, 10), (21, 10), (20, 13), (15, 13)]):
        s.put(*p, C("0a0a0c"))
    for x in range(14, 21):
        s.put(x, 9, BONE[2])
    # cracks
    for p in line_pts(9, 6, 11, 11) + line_pts(11, 11, 9, 14):
        s.put(*p, BONE[3])
    # tooth edge along the bottom
    for x in range(7, 22):
        s.put(x, 22, C("2a1c1c"))
        if x % 2 == 0:
            s.put(x, 23, BONE[0])
            s.put(x, 24, BONE[1])
            s.put(x, 25, BONE[2])
        else:
            s.put(x, 23, C("6a6258"))
            s.put(x, 24, C("2a1c1c"))
            s.put(x, 25, None)
    for x in range(6, 23):
        if s.get(x, 26) is not None and x % 2 == 1:
            s.put(x, 26, None)
    s.outline(keep=0.3)
    return s


def menos_shard():
    s = Sprite(32)
    # black cloak scrap at the base (bottom-left)
    cloak = poly_set([(1, 20), (6, 17), (12, 19), (14, 25), (11, 30), (8, 28), (6, 31), (4, 27), (1, 29), (2, 25)])
    for (x, y) in cloak:
        c = BLK[1]
        if (x - 1, y) not in cloak or (x, y - 1) not in cloak:
            c = BLK[0]
        if (x + y) % 4 == 0 and 2 < x < 12:
            c = BLK[2]
        s.put(x, y, c)
    # long pointed nose, base (wide) bottom-left, tip top-right
    def f(u, v):
        if 20 <= u <= 60:
            half = 4.6 * (1 - (u - 20) / 41.0) + 0.4
            if abs(v + 0.5 * (u - 20) / 40.0) <= half:
                rel = (v + 0.5 * (u - 20) / 40.0) / half
                if rel < -0.45:
                    return BONE[0]
                if rel < 0.25:
                    return BONE[1]
                if rel < 0.7:
                    return BONE[2]
                return BONE[3]
        return None
    paint_uv(s, f)
    # spike collar teeth where the nose meets the cloak
    for p in [(9, 17), (8, 16), (13, 21), (14, 21), (12, 15)]:
        s.put(*p, BONE[1])
    s.outline(keep=0.3)
    return s


def adjuchas_fang():
    s = Sprite(32)
    sheen = ramp("ffffff", "e6eef6", "bccad8", "8a9cb0")
    curve = bezier((6, 27), (10, 8), (27, 3))
    shape = {}
    for y in range(32):
        for x in range(32):
            t, dist, along = nearest_on_curve(curve, x + 0.5, y + 0.5)
            r = 4.2 * (1 - t) ** 0.9 + 0.3
            if abs(dist) <= r and not (t == 0 and along < -0.5) and not (t >= 1 and along > 0.3):
                shape[(x, y)] = (t, dist / r)
    for (x, y), (t, rel) in shape.items():
        seg = int(t * 7)
        c = sheen[1]
        if rel < -0.45:
            c = sheen[0]
        elif rel > 0.45:
            c = sheen[3]
        elif rel > 0.0:
            c = sheen[2]
        # armour plate seams
        if t * 7 - seg < 0.07 and t < 0.85:
            c = sheen[3]
        s.put(x, y, c)
    # pale-blue sheen streak
    for p in [(9, 18), (9, 17), (10, 15), (11, 13), (12, 12)]:
        if p in shape:
            s.put(*p, C("cfe8ff"))
    s.outline(C("3a4656"))
    return s


def vasto_core():
    s = Sprite(32)
    cx, cy, r = 15.5, 15.5, 9.5
    ring = []
    for (x, y) in ellipse_set(cx, cy, 14.6, 4.6):
        if ((x - cx) / 12.4) ** 2 + ((y - cy) / 2.9) ** 2 > 1.0:
            ring.append((x, y))
    # ring behind (upper half)
    for (x, y) in ring:
        if y < cy:
            s.put(x, y, BONE[2] if y < cy - 3 else BONE[1])
    dark = [C("12060a"), C("2a0a10"), C("4a0e16")]
    for (x, y) in ellipse_set(cx, cy, r, r):
        dx, dy = x - cx, y - cy
        rr = math.hypot(dx, dy) / r
        ang = math.atan2(dy, dx)
        sw = math.sin(ang * 2 + rr * 7.0)
        lv = shade_level(x, y, cx, cy, r, r)
        c = dark[2 - min(2, lv)]
        if sw > 0.55 and rr < 0.92:
            c = C("c01822") if rr < 0.55 else C("7a0c14")
        if rr < 0.22:
            c = C("ff5a4a")
        s.put(x, y, c)
    s.put(11, 11, C("8a3a40"))
    s.put(12, 10, C("8a3a40"))
    for (x, y) in ring:
        if y >= cy:
            s.put(x, y, BONE[0] if y < cy + 2 else BONE[2])
    s.outline(C("080305"))
    return s


def reishi_crystal():
    """One tall faceted shard of condensed spirit particles, tilted ~15 degrees
    and slowly dissolving into motes at the top."""
    s = Sprite(32)
    # deep blue shadow .. cyan .. pale .. white (hue shifts from blue to cyan-white)
    ice = ramp("2a4aa6", "3c80d4", "68bcee", "a4e4fa", "d8f8ff", "ffffff")
    th = math.radians(15)
    cx, cy = 14.8, 17.6

    def rot(u, v):
        return (cx + u * math.cos(th) - v * math.sin(th), cy + u * math.sin(th) + v * math.cos(th))

    def local(x, y):
        dx, dy = x + 0.5 - cx, y + 0.5 - cy
        return (dx * math.cos(th) + dy * math.sin(th), -dx * math.sin(th) + dy * math.cos(th))

    # outline of the shard in its own upright frame (u across, v down), asymmetric
    outline = [(0.8, -14.0), (3.7, -6.0), (3.9, 5.0), (0.9, 13.0), (-3.0, 8.5), (-3.8, -2.5), (-1.8, -8.5)]
    shape = poly_set([rot(u, v) for (u, v) in outline])
    ridge_top, ridge_bot = (0.8, -14.0), (0.9, 13.0)
    for (x, y) in shape:
        u, v = local(x, y)
        # ridge running tip to tip; left of it is lit, right of it in shadow
        rt = (v - ridge_top[1]) / (ridge_bot[1] - ridge_top[1])
        ru = ridge_top[0] + (ridge_bot[0] - ridge_top[0]) * rt + 0.3
        if u < ru:
            # lit side, split into an upper and a lower facet
            if v < -3.5 + 0.5 * u:
                k = 4
            else:
                k = 3
            if u < -2.9 and v > -3:
                k -= 1
        else:
            # shadow side: a near facet and a darker back facet
            k = 2 if u < ru + 1.6 else 1
            if v > 6.5 - 0.8 * u:
                k = 0 if k == 1 else 1
        s.put(x, y, ice[k])
    # bright core line of spirit energy running through the shard
    for i in range(-10, 10):
        v = i + 0.5
        t = (v - ridge_top[1]) / (ridge_bot[1] - ridge_top[1])
        u = ridge_top[0] + (ridge_bot[0] - ridge_top[0]) * t - 0.7
        x, y = rot(u, v)
        p = (int(x), int(y))
        if p in shape:
            s.put(*p, ice[5] if -7 < i < 6 else ice[4])
    s.outline(C("0e2464"))
    # soft semi-transparent glow fringe
    s.outline(C("7ee4ff", 80))
    # the tip dissolving: its rim softens into light instead of a hard outline
    tip = rot(0.8, -14.0)
    for (x, y) in list(s.px):
        c = s.get(x, y)
        if y <= int(tip[1]) + 2 and c in (C("0e2464"), C("7ee4ff", 80)):
            s.put(x, y, C("a4e4fa", 150) if c == C("0e2464") else None)
    s.put(int(tip[0]), int(tip[1]), C("ffffff"))
    # motes of light drifting up off the tip (small squares, fading as they rise)
    motes = [((17, 2), C("ffffff")), ((23, 3), C("d8f8ff", 230)), ((15, 0), C("a4e4fa", 170)),
             ((25, 0), C("a4e4fa", 140))]
    for (p, c) in motes:
        s.put(*p, c)
    # one 2x2 mote just leaving the tip
    for p, c in [((20, 0), C("ffffff", 220)), ((21, 0), C("d8f8ff", 200)),
                 ((20, 1), C("d8f8ff", 200)), ((21, 1), C("a4e4fa", 180))]:
        s.put(*p, c)
    return s


def spirit_thread():
    s = Sprite(32)
    red = ramp("ffb0a0", "f04038", "b81c24", "6c0c14")
    glow = C("ff6058", 70)
    loops = [(15.5, 9, 9, 3.2), (15.5, 14, 10, 3.4), (15.5, 19, 9.5, 3.3), (15.5, 24, 8.5, 3)]
    pix = {}
    for i, (cx, cy, rx, ry) in enumerate(loops):
        for k in range(360):
            a = math.radians(k)
            x, y = int(round(cx + rx * math.cos(a))), int(round(cy + ry * math.sin(a)))
            front = math.sin(a) > 0
            for t in (0, 1):
                p = (x, y + t)
                lv = 1 if t == 0 else 2
                if not front:
                    lv = 3 if t else 2
                elif math.cos(a) < -0.3 and t == 0:
                    lv = 0
                if p not in pix or front:
                    pix[p] = lv
    for p, lv in pix.items():
        s.put(*p, red[lv])
    # loose end trailing down to the right
    for p in thick_path([(24, 24), (26, 27), (25, 29), (28, 30)]):
        s.put(*p, red[1])
        s.put(p[0], p[1] + 1, red[2])
    s.outline(red[3])
    # faint glow halo
    halo = s.outline(glow)
    return s


def tempering_stone():
    s = Sprite(32)
    top = poly_set([(4, 14), (19, 8), (28, 12), (13, 19)])
    front = poly_set([(4, 14), (13, 19), (13, 25), (4, 20)])
    side = poly_set([(13, 19), (28, 12), (28, 18), (13, 25)])
    for p in side:
        s.put(*p, C("262a34"))
    for p in front:
        s.put(*p, C("343a48"))
    for p in top:
        s.put(*p, C("4a5262"))
    rng = random.Random(3)
    for p in sorted(top | front | side):
        if rng.random() < 0.12:
            c = s.get(*p)
            s.put(*p, mix(c, C("6a7486"), 0.5))
    # forge glow along the top edges
    for p in line_pts(4, 14, 19, 8) + line_pts(19, 8, 28, 12):
        s.put(*p, C("bfe4ff"))
    for p in line_pts(4, 14, 13, 19) + line_pts(13, 19, 28, 12):
        s.put(*p, C("7aa8d8"))
    for p in line_pts(13, 19, 13, 25):
        s.put(*p, C("4c6a90"))
    # carved kanji-like mark glowing on the top face
    glyph = [(14, 11), (15, 11), (16, 12), (17, 12), (18, 12), (16, 11), (16, 13), (16, 14),
             (13, 13), (14, 13), (15, 14), (17, 15), (18, 14), (19, 14), (12, 14), (13, 15)]
    for p in glyph:
        s.put(*p, C("e8f6ff"))
    s.outline(C("0e1016"))
    for p in [(3, 9), (29, 7), (24, 4)]:
        s.put(*p, C("d8f0ff", 210))
    return s


def tenshintai():
    s = Sprite(32)
    pal = ramp("fbf6ec", "ebe2d2", "cdc2ae", "a29682")
    head = ellipse_set(15.5, 7, 4.8, 5.4)
    neck = {(x, y) for x in range(14, 18) for y in range(11, 15)}
    torso = poly_set([(5, 16), (10, 14), (21, 14), (26, 16), (27, 22), (24, 23), (23, 31), (8, 31), (7, 23), (4, 22)])
    arms_gap = set()
    for y in range(20, 32):
        arms_gap.add((7, y))
        arms_gap.add((24, y))
    body = head | neck | torso
    for (x, y) in body:
        if (x, y) in head:
            lv = shade_level(x, y, 15.5, 7, 4.8, 5.4)
        else:
            lv = shade_level(x, y, 15.5, 22, 11, 10)
        s.put(x, y, pal[min(3, lv)])
    for p in arms_gap:
        if p in body:
            s.put(*p, pal[3])
    # seam line down the middle and around the neck
    for y in range(2, 32):
        if (15, y) in body and y % 3 != 2:
            s.put(16, y, pal[3])
    for x in range(14, 18):
        s.put(x, 14, pal[2])
    s.outline(C("6a6050"))
    return s


def soul_handbook():
    """Soul Reaper's Handbook: a Japanese stab-bound book (yotsume toji), indigo
    soft cover, white title slip, Substitute-badge stamp; slight 3/4 turn."""
    s = Sprite(32)
    ind = ramp("5a6cb4", "3a4888", "29346a", "1c244e", "121834")   # hi .. deep
    paper = ramp("f6efd8", "e2d6b4", "bcae8a")
    cover_q = [(5, 3), (24, 3), (24, 27), (5, 27)]

    def shifted(q, dx, dy):
        return [(x + dx, y + dy) for (x, y) in q]

    back = poly_set(shifted(cover_q, 3, 2))
    pages = poly_set(shifted(cover_q, 2, 1))
    cover = poly_set(cover_q)
    for p in back:
        s.put(*p, ind[4])
    # page block: fine lines parallel to the edges
    for (x, y) in pages - cover:
        right = x > 24
        c = paper[0]
        if right and x % 2 == 0:
            c = paper[1]
        if not right and y % 2 == 1:
            c = paper[1]
        if (x + 1, y) not in pages or (x, y + 1) not in pages:
            c = paper[2]
        s.put(x, y, c)
    rng = random.Random(7)
    for (x, y) in cover:
        # soft paper-cloth cover lit from the top-left, slightly mottled
        c = ind[2]
        r = rng.random()
        if r < 0.07:
            c = ind[3]
        elif r < 0.11:
            c = ind[1]
        if (x, y - 1) not in cover or (x - 1, y) not in cover:
            c = ind[0]
        elif (x + 1, y) not in cover or (x, y + 1) not in cover:
            c = ind[3]
        s.put(x, y, c)
    # crease where the cover folds at the binding
    for (x, y) in cover:
        if x == 9 and (x, y - 1) in cover and (x, y + 1) in cover:
            s.put(x, y, ind[3])
        if x == 10 and (x, y - 1) in cover and (x, y + 1) in cover:
            s.put(x, y, ind[1])
    # yotsume toji: white thread through four holes, wrapping the spine edge
    th, th_sh = C("f4f0e4"), C("a6a298")
    holes = [6, 12, 18, 24]
    for (x, y) in cover:
        if x == 7 and (x, y - 1) in cover and (x, y + 1) in cover:
            s.put(x, y, th)
            s.put(8, y, ind[3])
    for hy in holes:
        for x in range(5, 8):
            s.put(x, hy, th)
            s.put(x, hy + 1, th_sh if x < 7 else s.get(x, hy + 1))
        s.put(8, hy, C("0a0c1c"))         # the stab hole
    s.put(7, 3, th)
    s.put(7, 27, th)
    # vertical title slip (daisen) with abstract brush strokes
    for y in range(5, 17):
        for x in range(11, 16):
            c = paper[0]
            if x == 15 or y == 16:
                c = paper[2]
            elif x == 11 or y == 5:
                c = C("fffcf0")
            s.put(x, y, c)
    ink = C("16141c")
    strokes = [(12, 7), (13, 7), (14, 7), (14, 8),
               (13, 10), (12, 11), (13, 11), (14, 12),
               (13, 13), (13, 14), (12, 14), (14, 13)]
    for p in strokes:
        s.put(*p, ink)
    # round stamp: white skull before a rising flame on a black disc
    stamp = [
        "...rrrrr...",
        "..rdddFdr..",
        ".rdFddFFdr.",
        "rddFFfFFFdr",
        "rdFFWWWFFdr",
        "rdFWWWWWFdr",
        "rddWkWkWddr",
        "rddWWWWWddr",
        ".rddWkWddr.",
        "..rdWWWdr..",
        "...rrrrr...",
    ]
    s.stamp(stamp, {"r": C("4e4c66"), "d": C("08080e"), "F": C("8c8ea8"), "f": C("c4c6d8"),
                    "W": C("ffffff"), "k": C("08080e")}, 13, 16)
    s.outline(C("07081a"))
    return s


# ---------------------------------------------------------------------------
# Urahara Shop goods and converter parts
def name_slip():
    """Paper talisman (ofuda): tall cream strip, red seal, brush strokes."""
    s = Sprite(32)
    paper = ramp("fdf8e8", "efe4c4", "d6c49a", "a8926a")
    back = ramp("b49c6c", "86704a")
    strip = {}
    for y in range(2, 30):
        off = int(round(1.3 * math.sin((y - 2) / 5.0)))
        x0, x1 = 12 + off, 20 + off
        for x in range(x0, x1 + 1):
            strip[(x, y)] = (x - x0, x1 - x0)
    for (x, y), (i, w) in strip.items():
        k = 1
        if i == 0:
            k = 0
        elif i >= w - 1:
            k = 2 if i == w - 1 else 3
        elif i == 1 and y % 4 != 0:
            k = 0
        s.put(x, y, paper[k])
    # bottom right corner curls forward into a small dog-ear fold
    def wave(y):
        return int(round(1.3 * math.sin((y - 2) / 5.0)))
    x1b, yb = 20 + wave(29), 29
    for (x, y) in list(strip):
        u = (x1b - x) + (yb - y)
        if u < 4:
            s.put(x, y, None)
    for (x, y) in list(strip):
        u = (x1b - x) + (yb - y)
        v = (x1b - x) - (yb - y)
        if 4 <= u < 8 and abs(v) <= 8 - u:
            s.put(x, y, back[0] if u < 7 else back[1])
        elif u == 4 or (u == 8 and abs(v) <= 0):
            pass
    # crisp fold edge on the flap and a shadow it casts on the paper
    for (x, y) in list(strip):
        u = (x1b - x) + (yb - y)
        v = (x1b - x) - (yb - y)
        if u == 4 and s.has(x, y):
            s.put(x, y, paper[1])
        if 8 <= u <= 8 and abs(v) <= 1 and s.has(x, y):
            s.put(x, y, paper[3])
    # red seal stamp near the top
    red = ramp("f05848", "c8202a", "8c1018")
    sx, sy = 14, 4
    for y in range(sy, sy + 5):
        for x in range(sx, sx + 5):
            ox = int(round(1.3 * math.sin((y - 2) / 5.0)))
            c = red[1]
            if x == sx or y == sy:
                c = red[0]
            if x == sx + 4 or y == sy + 4:
                c = red[2]
            s.put(x + ox, y, c)
    for (x, y) in [(16, 5), (16, 6), (15, 7), (17, 7), (16, 7)]:
        ox = int(round(1.3 * math.sin((y - 2) / 5.0)))
        s.put(x + ox, y, paper[1])
    # vertical column of abstract brush strokes
    ink, ink2 = C("14121a"), C("3c3640")
    strokes = [(15, 11), (16, 11), (17, 11), (18, 12),
               (16, 14), (16, 15), (15, 16), (17, 15),
               (15, 18), (16, 18), (17, 19), (17, 20), (16, 20),
               (16, 22), (17, 23), (15, 23)]
    for (x, y) in strokes:
        ox = int(round(1.3 * math.sin((y - 2) / 5.0)))
        s.put(x + ox, y, ink)
    for (x, y) in [(18, 11), (15, 15), (18, 20)]:
        ox = int(round(1.3 * math.sin((y - 2) / 5.0)))
        s.put(x + ox, y, ink2)
    s.outline(C("4a3a22"))
    # faint blue Reishi glow on the left edge
    for y in range(3, 28):
        ox = int(round(1.3 * math.sin((y - 2) / 5.0)))
        s.put(10 + ox, y, C("7ee4ff", 120 if y % 3 else 170))
        if y % 4 == 1:
            s.put(9 + ox, y, C("7ee4ff", 60))
    return s


def soul_candy():
    """Gikongan dispenser: green stick with a cartoon duck head, one pill."""
    s = Sprite(32)
    grn = ramp("b4f890", "62d052", "34a03a", "1c6c28")
    yel = ramp("fff8b0", "ffdc3c", "e8a420", "a86814")
    stick = {(x, y) for x in range(9, 16) for y in range(15, 30)}
    stick -= {(9, 29), (15, 29)}
    for (x, y) in stick:
        k = 1
        if x == 9 or x == 10 and y > 15:
            k = 0 if x == 10 else 1
        if x == 14:
            k = 2
        if x == 15:
            k = 3
        if y in (20, 25):
            k = min(3, k + 1)        # grip rings
        s.put(x, y, grn[k])
    # neck / hinge band
    for x in range(9, 16):
        s.put(x, 15, grn[3])
        s.put(x, 16, grn[2] if x > 12 else grn[1])
    # duck head
    sphere(s, 12.5, 9.5, 5.6, [yel[3], yel[2], yel[1], yel[0]])
    # tuft of feathers
    for p in [(12, 3), (13, 2), (14, 3)]:
        s.put(*p, yel[1])
    # bill pointing right
    bill = ramp("ffc070", "ff8a1c", "c85a0c")
    for (x, y) in [(17, 10), (18, 10), (19, 10), (20, 11), (17, 11), (18, 11), (19, 11)]:
        s.put(x, y, bill[0] if y == 10 else bill[1])
    for (x, y) in [(17, 12), (18, 12), (19, 12)]:
        s.put(x, y, bill[2])
    # round eyes with a glint
    for (ex, ey) in [(11, 8), (15, 8)]:
        s.put(ex, ey, C("101018"))
        s.put(ex, ey + 1, C("101018"))
        s.put(ex + 1, ey, C("101018"))
        s.put(ex + 1, ey + 1, C("101018"))
        s.put(ex, ey, C("ffffff"))
    s.put(10, 12, C("ffa0a0"))      # blush
    # one round green pill beside it
    sphere(s, 23.0, 24.0, 3.6, [grn[3], grn[2], grn[1], grn[0]])
    s.put(22, 22, C("ffffff"))
    s.outline(C("173214"))
    return s


def substitute_badge():
    """Substitute Soul Reaper badge: pentagon wooden plaque, flaming skull, X."""
    s = Sprite(32)
    wood = ramp("f2cc92", "dcac6a", "b88248", "8a5a2c", "5e3a1a")
    shape = poly_set([(5, 8), (26, 8), (26, 20), (15.5, 29.5), (5, 20)])
    rng = random.Random(5)
    for (x, y) in shape:
        g = math.sin(y * 1.3 + math.sin(x * 0.45) * 1.6)
        k = 1 if g > -0.55 else 2
        if rng.random() < 0.05:
            k = 2
        s.put(x, y, wood[k])
    # bevelled rim: lit top-left, shaded bottom-right
    for (x, y) in shape:
        edge_tl = (x - 1, y) not in shape or (x, y - 1) not in shape
        edge_br = (x + 1, y) not in shape or (x, y + 1) not in shape
        if edge_br:
            s.put(x, y, wood[4])
        elif edge_tl:
            s.put(x, y, wood[0])
        elif ((x + 1, y + 1) not in shape) or ((x + 2, y) not in shape) or ((x, y + 2) not in shape):
            s.put(x, y, wood[3])
    burn, burn2, scorch = C("140a06"), C("4a2810"), C("8a5a2c")
    # X burned behind the skull (2px strokes)
    for p in line_pts(7, 11, 24, 26) + line_pts(24, 11, 7, 26):
        if p in shape:
            s.put(*p, burn2)
            if (p[0] + 1, p[1]) in shape:
                s.put(p[0] + 1, p[1], scorch)
    # flame tongues rising behind the skull (scorched brown, gaps between)
    flame = [
        "....f.....",
        "..f.ff..f.",
        "..ff.ff.f.",
        ".fff.fffff",
        ".ffffffff.",
    ]
    s.stamp(flame, {"f": burn2}, 11, 9)
    skull = [
        "..kkkkk..",
        ".kkkkkkk.",
        "kkkkkkkkk",
        "kkwwkwwkk",
        "kkwwkwwkk",
        "kkkkwkkkk",
        ".kkkkkkk.",
        "..kwkwk..",
        "..kkkkk..",
    ]
    s.stamp(skull, {"k": burn, "w": wood[1]}, 11, 13)
    s.outline(C("2e1a0a"))
    # short cord loop at the top
    cord = ramp("e05848", "a82a24", "641414")
    loop = [(13, 7), (13, 6), (13, 5), (14, 4), (14, 3), (15, 2), (16, 2), (17, 3), (17, 4), (18, 5), (18, 6), (18, 7)]
    for i, p in enumerate(loop):
        s.put(*p, cord[0] if p[0] < 16 else cord[1])
    for p in [(12, 6), (12, 5), (13, 4), (13, 3), (14, 2), (15, 1), (16, 1), (17, 2), (18, 3), (18, 4), (19, 5), (19, 6),
              (12, 7), (19, 7), (14, 5), (14, 6), (17, 5), (17, 6), (15, 3), (16, 3)]:
        if not s.has(*p):
            s.put(*p, cord[2])
    return s


def kikanshinki():
    """Memory replacer: silver flip-top lighter with a chick on a spring."""
    s = Sprite(32)
    sil = ramp("ffffff", "dfe3ea", "aeb4c2", "767c8e", "4a5062")
    body = {(x, y) for x in range(8, 19) for y in range(16, 30)} - {(8, 29), (18, 29)}
    for (x, y) in body:
        k = 1
        if x == 9:
            k = 0
        elif x == 8:
            k = 1
        elif x >= 16:
            k = 3 if x == 18 else 2
        if y == 16:
            k = 0 if x < 16 else 2
        if y == 29:
            k = 3
        s.put(x, y, sil[k])
    # seam band and a push button
    for x in range(8, 19):
        s.put(x, 20, sil[3] if x > 9 else sil[2])
    s.put(13, 24, C("e04848"))
    s.put(14, 24, C("a02020"))
    s.put(13, 25, C("a02020"))
    s.put(14, 25, C("701010"))
    # lid flipped open to the right on a hinge
    lid = poly_set([(18, 15), (19, 9), (24, 10), (23, 16)])
    for (x, y) in lid:
        k = 2
        if (x - 1, y) not in lid:
            k = 1
        if (x + 1, y) not in lid:
            k = 3
        s.put(x, y, sil[k])
    s.put(20, 11, sil[0])
    s.put(20, 12, sil[0])
    s.put(18, 16, sil[4])
    # spring
    for (x, y) in [(12, 15), (14, 14), (12, 13), (14, 12)]:
        s.put(x, y, sil[2])
        s.put(x + 1 if x == 12 else x - 1, y, sil[1])
    # chick head popping out
    pink = ramp("fff8fa", "ffd8e4", "f0a0bc", "c06888")
    sphere(s, 13.0, 7.5, 4.3, [pink[3], pink[2], pink[1], pink[0]])
    for p in [(12, 3), (13, 2), (14, 3)]:
        s.put(*p, pink[2])
    s.put(11, 7, C("181018"))
    s.put(11, 6, C("181018"))
    s.put(15, 7, C("181018"))
    s.put(15, 6, C("181018"))
    s.put(11, 6, C("ffffff"))
    s.put(15, 6, C("ffffff"))
    for (x, y) in [(13, 9), (12, 9), (13, 10)]:
        s.put(x, y, C("ffb83a") if y == 9 else C("e07a1a"))
    s.put(10, 9, C("ff90b0"))
    s.put(16, 9, C("ff90b0"))
    s.outline(C("262a36"))
    # tiny puff of smoke
    for (cx, cy, r) in [(5.5, 4.5, 1.8), (3.0, 2.5, 1.2), (7.5, 2.0, 1.0)]:
        for (x, y) in ellipse_set(cx, cy, r, r):
            if not s.has(x, y):
                s.put(x, y, C("e8eaf0", 190) if (x + y) % 3 else C("b8bcc8", 170))
    return s


def reishi_dust():
    """Small heap of glittering spirit powder, palette of the reishi crystal."""
    s = Sprite(32)
    ice = ramp("2a4aa6", "3c80d4", "68bcee", "a4e4fa", "d8f8ff", "ffffff")
    heap = {}
    for y in range(14, 29):
        for x in range(2, 30):
            dx = (x + 0.5 - 16.0) / 12.5
            top = 28.5 - 11.5 * max(0.0, 1 - dx * dx) ** 1.4 + 0.8 * math.sin(x * 1.7)
            if y + 0.5 >= top and abs(dx) < 1:
                heap[(x, y)] = (dx, (y + 0.5 - top))
    rng = random.Random(9)
    for (x, y), (dx, depth) in heap.items():
        d = -dx * 0.9 + (0.6 if depth < 1.5 else 0) - (y - 20) * 0.06
        k = 4 if d > 0.35 else 3 if d > -0.3 else 2
        r = rng.random()
        if r < 0.1:
            k = 5
        elif r < 0.14:
            k = max(0, k - 1)
        s.put(x, y, ice[k])
    for x in range(3, 29):
        if s.has(x, 28):
            s.put(x, 28, ice[2] if x > 9 else ice[3])
    s.outline(C("0e2464"))
    s.outline(C("7ee4ff", 70))
    # glints on the heap and motes rising off it
    for p in [(13, 17), (17, 19), (10, 23), (20, 22)]:
        s.put(*p, C("ffffff"))
    for (p, c) in [((15, 11), C("ffffff")), ((19, 8), C("d8f8ff", 220)), ((12, 6), C("a4e4fa", 170)),
                   ((17, 3), C("d8f8ff", 140))]:
        s.put(*p, c)
    for p in [(21, 12), (22, 12), (21, 13)]:
        s.put(*p, C("e8fcff", 230))
    s.put(22, 13, C("a4e4fa", 200))
    return s


def spirit_paper():
    """Two or three offset translucent shoji sheets with a lattice shadow."""
    s = Sprite(32)
    sheets = [(10, 3, 27, 21), (7, 6, 24, 24), (4, 10, 21, 28)]
    tone = [C("c8ccd8", 235), C("dfe2ea", 240), C("f6f7fa", 245)]
    lat = [C("b4b8c6", 235), C("c6cad6", 240), C("d8dce6", 245)]
    for i, (x0, y0, x1, y1) in enumerate(sheets):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                c = tone[i]
                if (x - x0) % 6 == 3 or (y - y0) % 6 == 3:
                    c = lat[i]
                if x == x0 or y == y0:
                    c = C("ffffff", 250) if i == 2 else mix(tone[i], C("ffffff"), 0.5)
                if x == x1 or y == y1:
                    c = C("9ca2b4", 250)
                s.put(x, y, c)
        # outline each sheet so they separate
        for x in range(x0 - 1, x1 + 2):
            for y in (y0 - 1, y1 + 1):
                if not s.has(x, y) or i == 2 or True:
                    pass
    s.outline(C("4e566c"))
    # dark edge between stacked sheets
    for (x0, y0, x1, y1) in sheets[1:]:
        for x in range(x0, x1 + 1):
            if s.has(x, y0 - 1) and s.get(x, y0 - 1)[3] > 0:
                s.put(x, y0 - 1, C("8a92a6"))
        for y in range(y0, y1 + 1):
            if s.has(x1 + 1, y):
                s.put(x1 + 1, y, C("8a92a6"))
    # thin cyan shimmer along the front sheet's right edge
    x0, y0, x1, y1 = sheets[2]
    for y in range(y0 + 1, y1):
        s.put(x1, y, C("8eeaff") if y % 5 else C("e0fcff"))
    s.put(x1 + 1, y0 + 5, C("8eeaff", 120))
    s.put(x1 + 1, y0 + 11, C("8eeaff", 120))
    return s


def converter_core():
    """Urahara's Spirit Particle Converter core: brass/iron ring, glowing orb."""
    s = Sprite(32)
    brass = ramp("fff0b0", "e8bc58", "b4842c", "7a5418", "4a320c")
    iron = ramp("b8bec8", "868c98", "5c626e", "3c404a", "24272e")
    orb = ramp("ffffff", "e0fcff", "9ef0ff", "4ec8f0", "2a8ad0")
    cx, cy, R, r = 15.5, 15.0, 11.0, 6.2
    # mounting tab bolted on top (iron, a bit crooked)
    tab = poly_set([(12, 1), (19, 2), (19, 6), (12, 6)])
    for (x, y) in tab:
        s.put(x, y, iron[1] if y < 3 or x == 12 else iron[2])
    s.put(15, 3, iron[0])
    s.put(16, 4, iron[3])
    # short cable stub leaving the right side, frayed copper at the end
    for p in [(26, 16), (27, 16), (28, 17), (29, 18), (29, 19)]:
        s.put(*p, C("4a4054"))
        s.put(p[0], p[1] + 1, C("2a2430"))
    for p in [(30, 21), (28, 21), (29, 22)]:
        s.put(*p, C("e08a40"))
    s.put(31, 22, C("ffb070"))
    s.put(29, 21, C("b0602a"))
    for (x, y) in ellipse_set(cx, cy, R, R):
        d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
        if d < r:
            continue
        ang = math.degrees(math.atan2(y + 0.5 - cy, x + 0.5 - cx))
        # torus cross-section shading lit from the top-left
        m = (d - (R + r) / 2) / ((R - r) / 2)          # -1 inner .. +1 outer
        nx = (x + 0.5 - cx) / d * m
        ny = (y + 0.5 - cy) / d * m
        l = -0.6 * nx - 0.7 * ny + 0.35 * max(0.0, 1 - m * m) ** 0.5
        k = 0 if l > 0.62 else 1 if l > 0.2 else 2 if l > -0.25 else 3
        # the lower-right arc is a mismatched iron patch
        pal = iron if -10 < ang < 75 else brass
        s.put(x, y, pal[k])
    # weld seams where the iron patch meets the brass
    for a in (-10, 75):
        for t in range(int(r) + 1, int(R) + 1):
            x = int(cx + t * math.cos(math.radians(a)))
            y = int(cy + t * math.sin(math.radians(a)))
            s.put(x, y, C("2a2018"))
    # glowing orb inside
    for (x, y) in ellipse_set(cx, cy, r - 0.3, r - 0.3):
        d = math.hypot(x + 0.5 - (cx - 1.2), y + 0.5 - (cy - 1.2)) / (r + 0.6)
        s.put(x, y, orb[min(4, int(d * 5))])
    # inner rim shadow ring between orb and housing
    for (x, y) in ellipse_set(cx, cy, r + 0.6, r + 0.6):
        d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
        if r - 0.4 <= d <= r + 0.6:
            s.put(x, y, C("3a6c9a"))
    # four mismatched bolts (two steel hex heads, two brass rivets)
    for (ang, big) in [(-135, True), (-45, False), (45, True), (135, False)]:
        bx = int(round(cx - 0.5 + (R + r) / 2 * math.cos(math.radians(ang))))
        by = int(round(cy - 0.5 + (R + r) / 2 * math.sin(math.radians(ang))))
        if big:
            for dx, dy in [(-1, 0), (2, 0), (0, -1), (1, -1), (0, 2), (1, 2)]:
                s.put(bx + dx, by + dy, C("201810"))
            s.put(bx, by, C("f4f4f0"))
            s.put(bx + 1, by, C("aeb0b6"))
            s.put(bx, by + 1, C("8a8c94"))
            s.put(bx + 1, by + 1, C("4a4c54"))
        else:
            for dx, dy in N4:
                s.put(bx + dx, by + dy, C("3a2408"))
            s.put(bx, by, C("fff4c0"))
    # rivets on the top mounting tab
    s.put(13, 4, C("201810"))
    s.put(18, 4, C("201810"))
    s.outline(C("1a140c"))
    s.outline(C("7ee4ff", 50), only=[p for p in s.px if p[1] < 6])
    return s


def reishukaku():
    """Glass orb held in a rope net with a pale blue spirit core."""
    s = Sprite(32)
    cx, cy, r = 15.5, 18.0, 10.5
    glass = ramp("2a5a86", "4a88b4", "8cc4e4", "c8ecfa")
    core = ramp("6cc8f0", "a8e8fa", "e0fcff", "ffffff")
    for (x, y) in ellipse_set(cx, cy, r, r):
        d = math.hypot(x + 0.5 - cx, y + 0.5 - cy) / r
        dc = math.hypot(x + 0.5 - (cx - 0.5), y + 0.5 - (cy + 0.5)) / r
        if dc < 0.58:
            c = core[min(3, int((0.58 - dc) / 0.58 * 4.4))]
        else:
            l = -(x - cx) - (y - cy)
            k = 1 if d > 0.85 else 2
            if l < -6:
                k = 0 if d > 0.85 else 1
            c = glass[k]
            c = (c[0], c[1], c[2], 215 if d < 0.85 else 245)
        s.put(x, y, c)
    # rope net: two families of diagonal strands, knots where they cross
    rope, rope_d, knot = C("d2b07a"), C("8a6a3a"), C("f0d6a0")
    for (x, y) in list(s.px):
        u, v = (x + y + 1) % 8, (x - y) % 8
        d = math.hypot(x + 0.5 - cx, y + 0.5 - cy) / r
        if (u == 0 or v == 0) and not (d < 0.42 and (u + v) % 2):
            s.put(x, y, knot if (u == 0 and v == 0) else (rope if (x + y) < 34 else rope_d))
    # glass highlight (after the net so it reads on top)
    for p in [(10, 11), (11, 10), (12, 9), (10, 12), (13, 9)]:
        s.put(*p, C("ffffff"))
    s.put(11, 12, C("e8f8ff"))
    s.outline(C("1a2c40"))
    # rope gathered at the top into a hanging loop
    for p in [(14, 7), (15, 6), (16, 6), (17, 7), (15, 5), (16, 5), (14, 4), (13, 3), (14, 2), (16, 1), (17, 2), (18, 3), (17, 4)]:
        s.put(*p, rope if p[1] > 4 else rope_d)
    s.outline(C("3a2a14"), only=[(14, 2), (16, 1), (17, 2), (18, 3), (13, 3), (14, 4), (17, 4)])
    return s


ALL = {
    "hollow_mask": hollow_mask,
    "shihakusho_kosode": kosode,
    "shihakusho_hakama": garments.ICONS["shihakusho_hakama"],
    "shihakusho_waraji": garments.ICONS["shihakusho_waraji"],
    "hell_butterfly": hell_butterfly,
    "garganta_shard": garganta_shard,
    "hollow_fragment": hollow_fragment,
    "menos_shard": menos_shard,
    "adjuchas_fang": adjuchas_fang,
    "vasto_core": vasto_core,
    "reishi_crystal": reishi_crystal,
    "spirit_thread": spirit_thread,
    "tempering_stone": tempering_stone,
    "tenshintai": tenshintai,
    "soul_handbook": soul_handbook,
    "name_slip": name_slip,
    "soul_candy": soul_candy,
    "substitute_badge": substitute_badge,
    "kikanshinki": kikanshinki,
    "reishi_dust": reishi_dust,
    "spirit_paper": spirit_paper,
    "converter_core": converter_core,
    "reishukaku": reishukaku,
}


def main():
    for name, fn in ALL.items():
        fn().save(os.path.join(ITEM_DIR, name + ".png"))


if __name__ == "__main__":
    main()
