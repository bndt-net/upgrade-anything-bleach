"""Projectile display sprites (32x32): Getsuga Tensho, Cero orbs, acid, leech.

Refresh (STYLE.md): no translucent glows. Energy is opaque pixels: soft ramps quantised across each shape (a
white-hot core, the colour, a deep rim), one ink outline in the shape's own darkest hue, sparks as small opaque
crosses. The four orbs differ in silhouette: the Cero has a spiked corona, the green Cero a charge ring around
it, the black Cero crackling arcs, and Shakkaho a flame tail.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pixlib import *  # noqa: E402,F401,F403

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import refresh as RF  # noqa: E402


def opaque(s, keep=140):
    """No translucent pixels: faint ones go, the rest become solid."""
    for p, c in list(s.px.items()):
        if c[3] < keep:
            del s.px[p]
        elif c[3] < 255:
            s.px[p] = (c[0], c[1], c[2], 255)
    return s


def spark(s, x, y, hi, lo):
    """A small opaque sparkle cross."""
    for (dx, dy) in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        if not s.has(x + dx, y + dy):
            s.put(x + dx, y + dy, hi if (dx, dy) == (0, 0) else lo)


def ink_of(c):
    return lambda col: RF.ink(c)


def crescent(rp, core, jag=0.0, seed=0, trail=None):
    """Crescent wave bulging to the right, refresh style: rp is the energy's soft ramp (dark-first); the shading
    runs from the white-hot leading edge (core) through the ramp's lights to its deep trailing edge. jag > 0
    makes the leading edge ragged (spikes); trail(s) draws opaque wisps behind it."""
    s = Sprite(32)
    rng = random.Random(seed)
    spikes = [rng.uniform(0, 1) for _ in range(40)]
    o = (9.0, 15.5, 15.5)    # outer circle cx, cy, r
    i = (3.0, 15.5, 15.0)    # inner circle
    shades = [core] + list(reversed(rp))
    for y in range(32):
        for x in range(32):
            d1 = math.hypot(x - o[0], y - o[1])
            d2 = math.hypot(x - i[0], y - i[1])
            extra = jag * spikes[y % 40] * (1 if (y % 4) < 2 else 0)
            if d1 <= o[2] + extra and d2 > i[2]:
                dout = max(0.0, o[2] - d1)
                din = d2 - i[2]
                t = dout / (dout + din + 1e-6)
                t += 0.06 * (y - 15.5) / 15.5             # the lower tip a little darker
                k = max(0, min(len(shades) - 1, int(t * len(shades))))
                s.put(x, y, shades[k])
    if trail:
        trail(s)
    RF.finish_item(s, rp, outline_of=ink_of(rp[0]))
    return s


def getsuga_tensho():
    """Ichigo's Getsuga: a pale blue-white crescent, two thin echo arcs trailing behind it."""
    rp = RF.soft_ramp(C("4aa8f0"), 6, 0.45)

    def trail(s):
        for k, (cx, r) in enumerate(((-2.5, 13.0), (-6.5, 11.5))):
            for a in range(-60, 61, 2):
                t = math.radians(a)
                x, y = int(round(cx + r * math.cos(t))), int(round(15.5 + r * 1.05 * math.sin(t)))
                if not s.has(x, y) and abs(a) < 52 - k * 10:
                    s.put(x, y, rp[3 - k])
    return crescent(rp, C("ffffff"), trail=trail)


def getsuga_tensho_black():
    """The Hollowfied Getsuga: black with a red rim, a ragged, spiking leading edge."""
    rp = [C("080204"), C("1a0408"), C("3a0810"), C("6a0c18"), C("a8101e"), C("e02a30")]
    return crescent(rp, C("ff5a4a"), jag=2.6, seed=5)


def orb(rp, core, cx=15.5, cy=15.5, r=9.5):
    """A sphere of energy: soft shades from the white-hot heart (up and left of centre) out to the ramp's deep
    rim. rp = dark-first soft ramp, core = the heart's colour. Returns (sprite, orb pixels)."""
    s = Sprite(32)
    shades = [core] + list(reversed(rp))
    pts = ellipse_set(cx, cy, r, r)
    for (x, y) in pts:
        d = math.hypot(x - (cx - 1.8), y - (cy - 1.8)) / (r + 1.8)
        k = min(len(shades) - 1, int((d ** 0.9) * len(shades)))
        s.put(x, y, shades[k])
    return s, pts


def cero():
    """Red Cero: a red orb inside a corona of eight sharp spikes."""
    rp = RF.soft_ramp(C("e02a22"), 6, 0.45)
    s, pts = orb(rp, C("fff4ec"), r=8.5)
    for k in range(8):
        a = math.radians(k * 45 + 22.5)
        tip = (15.5 + 14.5 * math.cos(a), 15.5 + 14.5 * math.sin(a))
        side = [(15.5 + 8.0 * math.cos(a + d), 15.5 + 8.0 * math.sin(a + d)) for d in (-0.28, 0.28)]
        for p in poly_set([side[0], tip, side[1]]):
            if p not in pts:
                s.put(*p, rp[3] if math.cos(a) + math.sin(a) < 0 else rp[1])
    RF.finish_item(s, rp, outline_of=ink_of(rp[0]))
    return s


def cero_green():
    """Green Cero: a green orb wrapped by a tilted charge ring that passes in front of it."""
    rp = RF.soft_ramp(C("3cd03a"), 6, 0.45)
    s, pts = orb(rp, C("f4ffe8"), r=8.0)
    ring = ramp("f4ffe8", "b8f0a0", "6ad060")
    for k in range(0, 360, 2):
        t = math.radians(k)
        x = 15.5 + 14.0 * math.cos(t)
        y = 15.5 + 5.0 * math.sin(t) - 3.0 * math.cos(t)
        p = (int(round(x)), int(round(y)))
        front = math.sin(t) > 0
        if front or p not in pts:
            s.put(*p, ring[0] if front and math.cos(t) < 0.3 else ring[1] if front else ring[2])
    RF.finish_item(s, rp, ring, outline_of=ink_of(rp[0]))
    return s


def cero_black():
    """Black Cero: a black orb with a red rim, red lightning arcs crackling off it."""
    rp = [C("050103"), C("0c0306"), C("1a050a"), C("2a0810"), C("4a0a14"), C("6a0c18")]
    s, pts = orb(rp, C("3a0a12"), r=9.0)
    for (x, y) in pts:
        if math.hypot(x - 15.5, y - 15.5) > 8.0:
            s.put(x, y, C("c41020") if x + y < 31 else C("8a0a18"))
    arcs = [[(5, 6), (3, 4), (4, 2), (1, 0)], [(26, 6), (28, 4), (27, 2), (30, 1)], [(26, 26), (28, 27), (27, 29), (31, 30)],
            [(6, 26), (3, 27), (4, 29), (1, 31)], [(15, 4), (16, 2), (15, 0)], [(27, 15), (29, 14), (31, 16)]]
    for arc in arcs:
        for i in range(len(arc) - 1):
            for p in line_pts(*arc[i], *arc[i + 1]):
                if p not in pts:
                    s.put(*p, C("ff5a4a") if i == 0 else C("e02a30"))
    RF.finish_item(s, outline_of=lambda c: C("2a0408"))
    return s


def acid_spit():
    """A glob of corrosive fluid flying to the upper right, droplets trailing."""
    s = Sprite(32)
    # olive deep .. sickly green .. yellow .. wet white (hue drifts yellow as it brightens)
    acid = ramp("3a4a10", "5c7618", "8aa820", "bad62a", "e2f468", "fbffe0")
    hx, hy, R = 19.5, 11.5, 6.8            # round leading end of the teardrop
    ax, ay = -0.7071, 0.7071               # axis pointing back along the tail
    L = 11.5                               # tail length past the head centre
    lx, ly, lz = -0.5, -0.66, 0.56         # light from the top-left, towards viewer
    body = {}
    for y in range(32):
        for x in range(32):
            px, py = x + 0.5 - hx, y + 0.5 - hy
            a = px * ax + py * ay              # along the tail
            b = -px * ay + py * ax             # across (+ = lower right side)
            if a <= 0:
                wob = 0.15 * math.sin(math.atan2(py, px) * 3 + 1.0)
                if math.hypot(a, b) <= R + wob:
                    body[(x, y)] = (px / R, py / R)
            else:
                w = math.sqrt(max(0.0, R * R - a * a)) if a < R * 0.55 else 0
                w = max(w, R * 0.8 * max(0.0, 1 - a / L) ** 0.85)
                if a < L and abs(b) <= w:
                    m = b / (w + 0.5)
                    # across the tail; the forward part still bulges like the head
                    f = max(0.0, 1 - a / (R * 0.9))
                    nxx = -ay * m * (1 - f) + (px / R) * f
                    nyy = ax * m * (1 - f) + (py / R) * f
                    body[(x, y)] = (nxx, nyy)
    for (x, y), (nx, ny) in body.items():
        nz = max(0.0, 1 - nx * nx - ny * ny) ** 0.5
        d = nx * lx + ny * ly + nz * lz
        k = 4 if d > 0.86 else 3 if d > 0.55 else 2 if d > 0.18 else 1 if d > -0.2 else 0
        s.put(x, y, acid[k])
    # separated droplets behind it (lower left), shrinking
    drops = [(8.2, 24.0, 1.75), (3.9, 27.9, 1.1), (1.5, 30.5, 0.5)]
    for (cx, cy, r) in drops:
        for (x, y) in ellipse_set(cx, cy, r, r) | {(int(cx), int(cy))}:
            dx, dy = (x + 0.5 - cx) / (r + 0.4), (y + 0.5 - cy) / (r + 0.4)
            d = -0.6 * dx - 0.7 * dy
            k = 4 if d > 0.45 else 3 if d > -0.1 else 2
            s.put(x, y, acid[k])
    s.put(7, 23, acid[5])
    s.put(3, 27, acid[4])
    # bubbles: little lighter discs with a glint on the upper-left
    for (x, y) in [(15, 14), (20, 15), (13, 17)]:
        s.put(x, y, acid[5])
        s.put(x + 1, y, acid[3])
        s.put(x, y + 1, acid[3])
        s.put(x + 1, y + 1, acid[2])
    # darker sizzle specks eaten into the surface
    for p in [(23, 13), (18, 17), (11, 19)]:
        if p in body:
            s.put(*p, C("24320a"))
    RF.finish_item(s, acid)
    # wet highlight: bright arc riding the leading (upper right) curve + spec dot
    for (x, y), _ in body.items():
        dx, dy = x + 0.5 - hx, y + 0.5 - hy
        ang = math.degrees(math.atan2(dy, dx))
        r = math.hypot(dx, dy)
        if R - 2.1 < r <= R - 0.9 and -125 < ang < -20:
            s.put(x, y, acid[5] if -105 < ang < -40 else acid[4])
    s.put(15, 8, acid[5])
    s.put(16, 8, acid[4])
    s.put(15, 9, acid[4])
    # a few fizzing fumes lifting off the glob
    spark(s, 28, 4, acid[5], acid[3])                  # fizzing fumes: opaque sparkles
    s.put(12, 3, acid[4])
    return opaque(s)


def leech_bomb():
    """Fat segmented leech, curled, Hollow mask on the head, glowing cracks."""
    s = Sprite(32)
    # dusky purple shadow .. grey-pink flesh .. slime highlight (warmer as it brightens)
    flesh = ramp("2c1a36", "4a3058", "6e4c72", "9a7490", "c29eae", "f4e0e6")
    curve = bezier((3.5, 25.0), (11.0, 2.5), (24.0, 14.0))

    def rad(t):
        r = 1.6 + 5.2 * min(1.0, t / 0.5) ** 0.75
        if t > 0.75:
            r -= 1.6 * ((t - 0.75) / 0.25) ** 2
        return r

    body = {}
    for y in range(32):
        for x in range(32):
            t, dist, along = nearest_on_curve(curve, x + 0.5, y + 0.5)
            r = rad(t)
            if abs(dist) <= r:
                body[(x, y)] = (t, -dist / r)
    nseg = 7
    for (x, y), (t, rel) in body.items():
        # rel < 0 is the outer (top) side = lit back, rel > 0 the inner belly
        d = -rel * 0.95 - 0.2 * (x - 14) / 14 + 0.05
        k = 4 if d > 0.55 else 3 if d > 0.1 else 2 if d > -0.4 else 1
        f = (t * nseg + 0.3) % 1.0
        if 0.08 < t < 0.85:
            if f < 0.14:
                k = max(0, k - 2)          # segment ring groove
            elif f < 0.3:
                k = min(4, k + 1)          # bulge just behind each groove
        s.put(x, y, flesh[k])
    # slimy highlight streak along the back
    for (x, y), (t, rel) in body.items():
        f = (t * nseg + 0.3) % 1.0
        if -0.78 < rel < -0.45 and 0.15 < t < 0.8 and 0.28 < f < 0.9:
            s.put(x, y, flesh[5])
    # glowing cracks leaking through the belly (inner side): jagged, hot core
    hot = ramp("4a1408", "c8500e", "ffa828", "fff4b0")
    cracks = [
        [(9, 20), (8, 19), (8, 18), (7, 17)],
        [(14, 17), (14, 16), (15, 15), (15, 14)],
        [(20, 17), (20, 16), (21, 15)],
    ]
    for cr in cracks:
        for p in cr[1:-1]:
            for dx, dy in N4:
                q = (p[0] + dx, p[1] + dy)
                if q in body and q not in cr:
                    s.put(*q, hot[1])
        for i, p in enumerate(cr):
            s.put(*p, hot[3] if 0 < i < len(cr) - 1 else hot[2])
        s.put(*cr[-1], hot[1])
    # bone-white Hollow mask on the head end, facing right
    mask = [
        ".obbbo.",
        "obWWWWo",
        "bWWWWWW",
        "WWkkWkk",
        "WWkkWkk",
        "wWWWWWW",
        "wWkWkWk",
        ".wWwWwW",
    ]
    s.stamp(mask, {"W": C("f2ede0"), "b": C("ffffff"), "w": C("bdb4a2"),
                   "k": C("100810"), "o": C("140a16")}, 22, 9)
    RF.finish_item(s, flesh, hot)
    return opaque(s)


# ---------------------------------------------------------------------------
# Diagonal frame for sprites travelling to the upper right:
# a = along the flight direction (+ = upper right), b = across (+ = lower right,
# so negative b is the lit, top-left side).
R2 = math.sqrt(0.5)


def ab(x, y, cx=15.5, cy=15.5):
    dx, dy = x + 0.5 - cx, y + 0.5 - cy
    return (dx - dy) * R2, (dx + dy) * R2


def ab_xy(a, b, cx=15.5, cy=15.5):
    return int(math.floor(cx + (a + b) * R2)), int(math.floor(cy + (b - a) * R2))


ICE = ramp("ffffff", "dcf6ff", "a8e0f8", "6cb4e8", "3a78c8", "1e4690")


def dragon(big):
    """Ice dragon head and neck lunging to the upper right (Hyorinmaru).
    Side-profile head tilted up ~25 degrees, neck rising from the lower left."""
    s = Sprite(32)
    sc = 1.04 if big else 0.9
    ox, oy = (-3.0, 2.0) if big else (-2.2, 2.2)
    rot = math.radians(-28)
    pc = (19.0, 9.0)                       # pivot of the head drawing
    deep = C("2456b0")

    def T(pts):
        out = []
        for (x, y) in pts:
            dx, dy = (x - pc[0]) * sc, (y - pc[1]) * sc
            rx = dx * math.cos(rot) - dy * math.sin(rot)
            ry = dx * math.sin(rot) + dy * math.cos(rot)
            out.append((pc[0] + rx + ox, pc[1] + ry + oy))
        return out

    def TP(p):
        return tuple(int(round(v)) for v in T([p])[0])

    head = poly_set(T([(13, 7), (16, 4), (21, 3.4), (28, 5.0), (30.5, 6.6), (30, 8.6), (21, 9.6), (15.5, 11.5)]))
    mouth = poly_set(T([(18.5, 9.4), (29.5, 8.4), (28.5, 13.6), (18.5, 10.8)]))
    jaw = poly_set(T([(15.5, 11.0), (19, 10.8), (28.5, 13.6), (27.6, 15.0), (20, 14.4), (15, 13.2)]))
    horns = poly_set(T([(16, 4.6), (6.5, 0.6), (8.0, 2.4), (15.5, 6.6)])) | \
        poly_set(T([(19, 3.8), (12.5, -1.6), (13.5, 0.4), (18.5, 5.2)]))
    # neck: thick curve from the lower left corner up into the back of the skull
    curve = bezier((0.5, 31.5), (5.0 + ox, 17.0), (15.0 + ox, 10.5 + oy))
    neck = {}
    for y in range(32):
        for x in range(32):
            t, dist, along = nearest_on_curve(curve, x + 0.5, y + 0.5)
            w = (2.4 + 2.6 * t) * sc
            if abs(dist) <= w and not (t >= 1 and along > 0.5):
                neck[(x, y)] = (t, dist / w)
    spikes = set()
    for k, t in enumerate([0.28, 0.5, 0.72, 0.9][:(4 if big else 3)]):
        i = int(t * (len(curve) - 1))
        cx_, cy_ = curve[i]
        tx = curve[min(len(curve) - 1, i + 5)][0] - curve[max(0, i - 5)][0]
        ty = curve[min(len(curve) - 1, i + 5)][1] - curve[max(0, i - 5)][1]
        ln = math.hypot(tx, ty) or 1
        tx, ty = tx / ln, ty / ln
        nx, ny = ty, -tx                       # outward = upper-left side
        w = (2.4 + 2.6 * t) * sc
        h = (3.4 if big else 2.8)
        tri = [(cx_ + nx * (w - 0.5) + tx * 1.6, cy_ + ny * (w - 0.5) + ty * 1.6),
               (cx_ + nx * (w + h) - tx * 2.2, cy_ + ny * (w + h) - ty * 2.2),
               (cx_ + nx * (w - 0.5) - tx * 1.4, cy_ + ny * (w - 0.5) - ty * 1.4)]
        spikes |= poly_set(tri)
    # paint back to front
    for p in horns:
        s.put(*p, ICE[2])
    for p in spikes:
        s.put(*p, ICE[1])
    for (x, y), (t, rel) in neck.items():
        # rel<0 = upper-left (lit) side; faceted scale bands along the neck
        k = 1 if rel < -0.5 else 2 if rel < 0.1 else 3 if rel < 0.6 else 4
        if int(t * 9) % 2 and 1 < k:
            k -= 1
        if big and abs(rel) < 0.3 and t < 0.9:
            s.put(x, y, deep)
            continue
        s.put(x, y, ICE[k])
    for p in mouth:
        s.put(*p, ICE[5])
    for p in jaw:
        s.put(*p, ICE[3])
    jaw_low = T([(16, 13.4), (27.5, 14.8)])
    for p in line_pts(*[int(round(v)) for v in jaw_low[0]], *[int(round(v)) for v in jaw_low[1]]):
        if p in jaw:
            s.put(*p, ICE[4])
    # head shading: lit top, mid cheek, darker underside of the upper jaw
    top_line = T([(15, 5.0), (29, 6.2)])
    cheek = T([(15, 9.4), (29, 8.2)])
    for (x, y) in head:
        def side(l):
            (x0, y0), (x1, y1) = l
            return (x1 - x0) * (y + 0.5 - y0) - (y1 - y0) * (x + 0.5 - x0)
        k = 1 if side(top_line) < 0 else 2 if side(cheek) < 0 else 3
        s.put(x, y, ICE[k])
    # brow ridge highlight, eye, nostril, teeth
    for p in line_pts(*TP((15.5, 4.6)), *TP((22, 4.0))):
        if p in head:
            s.put(*p, ICE[0])
    ex, ey = TP((19.6, 6.2))
    s.put(ex, ey, C("ff2030"))
    s.put(ex - 1, ey, ICE[5])
    s.put(ex, ey + 1, ICE[4])
    if big:
        s.put(ex + 1, ey, C("ff7080"))
    s.put(*TP((28.6, 6.6)), ICE[5])
    for tx_ in ([21.5, 24.5, 27.5] if not big else [20.5, 23, 25.5, 28]):
        s.put(*TP((tx_, 9.6 - (tx_ - 19) * 0.08)), C("ffffff"))
        s.put(*TP((tx_ - 1, 11.6 + (tx_ - 19) * 0.22)), C("ffffff"))
    RF.finish_item(s, ICE)
    # whisker streaming back from the snout
    for i in range(11):
        t = i / 10
        p = TP((27 - t * 12, 9.2 + t * 6 + 1.5 * math.sin(t * 3.2)))
        if not s.has(*p):
            s.put(*p, C("dcf6ff", 230 - i * 12))
    # frost trailing behind the neck
    rng = random.Random(77 if big else 76)
    for _ in range(12):
        x, y = rng.randint(0, 12), rng.randint(20, 31)
        if not s.has(x, y) and x + (31 - y) > 4:
            s.put(x, y, C("dcf6ff", rng.choice([110, 160, 210])))
    if big:
        # spray of ice shards bursting ahead of the jaws
        for (x, y, dx, dy, ln) in [(27, 1, 1, -1, 3), (29, 6, 1, -1, 2), (24, 0, 1, 0, 2), (30, 10, 1, -1, 2), (30, 2, 1, -1, 1)]:
            for i in range(ln):
                p = (x + dx * i, y + dy * i)
                if not s.has(*p):
                    s.put(*p, ICE[0] if i == ln - 1 else ICE[2])
    return opaque(s)


def ice_dragon():
    return dragon(False)


def ryusenka():
    return dragon(True)


def wave_crescent(cols, ragged, seed):
    """Crescent bulging toward the upper right; cols = leading .. trailing.
    Returns (sprite, membership dict -> (t, b))."""
    s = Sprite(32)
    rng = random.Random(seed)
    jag = [rng.uniform(-1, 1) for _ in range(64)]
    o = (-2.0, 0.0, 12.6)
    i = (-7.4, 0.0, 12.2)
    pts = {}
    for y in range(32):
        for x in range(32):
            a, b = ab(x, y)
            d1 = math.hypot(a - o[0], b - o[1])
            d2 = math.hypot(a - i[0], b - i[1])
            jb = jag[int(b * 1.5 + 32) % 64] * ragged
            tongue = ragged * 1.6 * max(0.0, math.sin(b * 1.1 + 0.5)) ** 3
            if d1 <= o[2] + jb * 0.3 and d2 > i[2] - tongue - jb:
                dout = o[2] - d1
                din = d2 - (i[2] - tongue - jb)
                t = dout / (dout + din + 1e-6)
                pts[(x, y)] = (t, b)
    # keep only the largest connected piece (drop stray islands)
    seen, best = set(), set()
    for p0 in pts:
        if p0 in seen:
            continue
        comp, stack = set(), [p0]
        while stack:
            p = stack.pop()
            if p in comp or p not in pts:
                continue
            comp.add(p)
            stack.extend((p[0] + dx, p[1] + dy) for dx, dy in N4)
        seen |= comp
        if len(comp) > len(best):
            best = comp
    pts = {p: v for p, v in pts.items() if p in best}
    for p, (t, b) in pts.items():
        s.put(*p, cols[min(len(cols) - 1, int(t * len(cols)))])
    return s, pts


def flame_wave():
    cols = [C("fffbe0"), C("ffe866"), C("ffb22a"), C("ff8a1e"), C("f0601a"), C("c03a14"), C("7a2410")]
    s, pts = wave_crescent(cols, 2.2, 31)
    RF.finish_item(s, cols)
    for p in [(27, 12), (22, 2), (11, 6)]:
        if not s.has(*p):
            spark(s, p[0], p[1], C("fffbe0"), C("ffb22a"))
    return s


def nake():
    """Benihime's crimson blast: ragged crescent with a pink-white core line."""
    cols = [C("8a0a20"), C("c4142e"), C("ff5070"), C("ffe0ec"), C("ff6a88"), C("c4142e"), C("6a0618")]
    s, pts = wave_crescent(cols, 1.8, 47)
    rng = random.Random(48)
    for (x, y), (t, b) in pts.items():
        if 0.4 < t < 0.6 and abs(b) < 9:
            s.put(x, y, C("ffffff") if abs(b) < 5 else C("ffe0ec"))
    RF.finish_item(s, cols)
    # black flecks scattered off the ragged edges
    edge = [p for p in s.px]
    for _ in range(16):
        x, y = rng.choice(edge)
        for dx, dy in N8:
            q = (x + dx * 2, y + dy * 2)
            if not s.has(*q) and s.inb(*q):
                s.put(*q, C("0a0204"))
                break
    return s


def hikotsu_taiho():
    """Dense red-white beam head: blunt round front, white-hot core, shock rings."""
    s = Sprite(32)
    cols = [C("ffffff"), C("ffe6e6"), C("ff9a9a"), C("f04050"), C("b81228"), C("700a18")]
    front, R = 7.0, 7.2
    for y in range(32):
        for x in range(32):
            a, b = ab(x, y)
            if a > front:
                inside = math.hypot(a - front, b) <= R
                rel = math.hypot(a - front, b) / R
            else:
                w = R - max(0.0, front - a) * 0.05
                inside = abs(b) <= w and a > -24
                rel = abs(b) / w
            if inside:
                rel += 0.12 * (1 if b > 0 else 0)          # shadow on the lower right
                k = 0 if rel < 0.22 else 1 if rel < 0.42 else 2 if rel < 0.62 else 3 if rel < 0.82 else 4
                s.put(x, y, cols[min(5, k)])
    RF.finish_item(s, cols)
    # shock rings behind the head
    for a0, rb, al in [(-4.0, 11.5, 255), (-12.0, 13.0, 210)]:
        for k in range(0, 360, 3):
            t = math.radians(k)
            a, b = a0 + 2.2 * math.cos(t), rb * math.sin(t)
            p = ab_xy(a, b)
            if not s.has(*p):
                s.put(*p, C("ffe8ec", al) if math.cos(t) > 0 else C("ff6070", al))
    return opaque(s)


def raikoben_missile():
    """Jakuho Raikoben missile: gold body, black tip, hornet bands, fins, exhaust."""
    s = Sprite(32)
    gold = ramp("fff4b0", "f8d040", "d8a020", "9a6a10", "5a3c08")
    blk = ramp("6a6a74", "3a3a42", "222228", "111114")
    tail, nose0, nose1, hw = -9.0, 6.0, 13.5, 4.2
    shape = {}
    for y in range(32):
        for x in range(32):
            a, b = ab(x, y)
            if tail <= a <= nose0:
                w = hw
            elif nose0 < a <= nose1:
                w = hw * math.sqrt(max(0.0, 1 - ((a - nose0) / (nose1 - nose0)) ** 2))
            else:
                continue
            if abs(b) <= w:
                shape[(x, y)] = (a, b / max(w, 0.5))
    for (x, y), (a, rel) in shape.items():
        k = 0 if rel < -0.55 else 1 if rel < 0.0 else 2 if rel < 0.55 else 3
        if a > nose0 + 0.6:
            s.put(x, y, blk[min(3, k)])
        elif -1.0 < a < 1.2 or -5.5 < a < -3.3:
            s.put(x, y, blk[min(3, k)])          # hornet stripes
        else:
            s.put(x, y, gold[k])
    # small swept fins at the tail
    for side in (-1, 1):
        for (a, b) in [(-9.5, 5.0), (-8.5, 5.2), (-10.5, 5.8), (-9.5, 6.2), (-11.2, 6.8), (-8.0, 4.6), (-10.2, 4.6)]:
            p = ab_xy(a, side * b)
            s.put(*p, blk[1] if side < 0 else blk[2])
    RF.finish_item(s, gold, blk)
    # short exhaust flame
    for y in range(32):
        for x in range(32):
            a, b = ab(x, y)
            if -15.5 < a < -9.3:
                w = 2.8 * (a + 15.5) / 6.2
                if abs(b) <= w + 0.3 and not s.has(x, y):
                    rel = abs(b) / (w + 0.3)
                    s.put(x, y, C("ffffff") if rel < 0.35 and a > -12.5 else C("fff07a") if rel < 0.7 else C("ffa020"))
    return s


def shakkaho():
    """Kido Hado 31 Shakkaho: a red ball of Reiatsu with an orange-white heart, its flame tail streaming back to
    the lower left (it flies to the upper right)."""
    rp = RF.soft_ramp(C("ff3a1e"), 6, 0.42)
    s, pts = orb(rp, C("fff4d8"), cx=18.5, cy=13.5, r=8.0)
    fire = ramp("ffc078", "ff7a3a", "d0180e")
    for y in range(32):
        for x in range(32):
            if (x, y) in pts:
                continue
            a, b = ab(x, y, 18.5, 13.5)
            if -21 < a < -4:
                w = 7.6 * (1 - (-a - 4) / 17.0) ** 0.8 + 1.2 * math.sin(a * 0.9)
                if abs(b) <= w:
                    rel = abs(b) / max(1.0, w)
                    s.put(x, y, fire[0] if rel < 0.3 and a > -12 else fire[1] if rel < 0.7 else fire[2])
    RF.finish_item(s, rp, fire, outline_of=ink_of(rp[0]))
    return s


ALL = {
    "getsuga_tensho": getsuga_tensho,
    "getsuga_tensho_black": getsuga_tensho_black,
    "cero": cero,
    "cero_green": cero_green,
    "cero_black": cero_black,
    "acid_spit": acid_spit,
    "leech_bomb": leech_bomb,
    "ice_dragon": ice_dragon,
    "ryusenka": ryusenka,
    "flame_wave": flame_wave,
    "nake": nake,
    "hikotsu_taiho": hikotsu_taiho,
    "raikoben_missile": raikoben_missile,
    "shakkaho": shakkaho,
}


def main():
    for name, fn in ALL.items():
        fn().save(os.path.join(ITEM_DIR, name + ".png"))


if __name__ == "__main__":
    main()
