"""Sung-Sun, Adjuchas form (second generation): the long white snake.

Preserved from the first-generation design (approved by the owner): a long white snake lying in a coil, the front
of the body raised straight up like a cobra with the head held level, pink diamond markings down the back and
pink spots on the sides, pale belly plates on the front of the raised neck, a Hollow hole in the throat, a flat
snake-skull mask with a brow plate and pink lines on top, pink eyes on the sides of the head, two fangs and a
toothed lower jaw.
New finish: the coil is a real tapering spiral of round segments (each a bone, so it slithers), an S-curved neck,
a sculpted head with a snout, cheek plates and separate jaw.
Hitbox 1.2 x 1.6 blocks (25.6 px). Bones: root, coil_1..14, neck_1..4, head, jaw, cero.
"""
import math

from geo import Model
from parts import hole, cero_marker
from registry import mob
from sculpt import blob, limb, spike, rseg, oseg, smat, curve, lerp, vadd
from anims2 import track, put, clip, follow, wave
from kit_hollow import eye_socket, sway, ramp

PINK = "#e886b4"
PINK_DK = "#b85688"
EYE = "#ff4f9a"


def diamonds(fc):
    """Pink diamond chain down the middle of a face (top of each segment)."""
    w, h = fc.w, fc.h
    cx = (w - 1) / 2.0
    for y in range(h):
        f = ((y + 0.5) / h * 2) % 1.0
        half = (0.5 - abs(f - 0.5)) * w * 0.7
        for x in range(w):
            dx = abs(x - cx)
            if dx <= half:
                fc.px(x, y, PINK if dx < half - 0.8 else PINK_DK)


def spots(seed):
    def fn(fc):
        for i in range(2):
            x = int((0.25 + 0.5 * i + 0.1 * math.sin(seed + i)) * fc.w)
            y = int((0.35 + 0.25 * math.cos(seed * 1.7 + i)) * fc.h)
            fc.rect(x, y, x + max(0, fc.w // 10), y + max(0, fc.h // 4), PINK)
    return fn


@mob("adjuchas_sung_sun")
def sung_sun():
    m = Model("adjuchas_sung_sun", density=2.6, tex_max=512, rig="serpent")
    skin = smat(m, "skin", "#efecef", light="#fdfcfd", dark="#cbc5cf", edge="#8d8594", style="soft", ao=0.16)
    belly = smat(m, "belly", "#e4dccf", light="#f4eee4", dark="#c2b8a8", edge="#857b6c", style="ivory")
    mask = smat(m, "mask", "#f0ede5", light="#fefdf9", dark="#cbc5b8", edge="#8a8376", style="ivory", ao=0.08,
                curve=0.06)
    teeth = smat(m, "teeth", "#f6f3ea", light="#ffffff", dark="#d3cdbe", edge="#958d7f", style="ivory", ao=0.0)
    mouth = m.mat("mouth", "#2a1420", style="flat")

    # ------------------------------------------------------------------ the coil: a tapering spiral on the ground
    n = 14
    turns = 1.45
    pts = []
    for i in range(n + 1):
        f = i / n
        th = 2 * math.pi * turns * f
        r = lerp(7.4, 2.4, f ** 0.9)
        y = lerp(2.9, 4.6, f ** 2)
        pts.append((-r * math.sin(th), y, 3.0 - r * math.cos(th)))
    widths = [lerp(5.8, 1.6, i / (n - 1)) for i in range(n)]
    par = "root"
    for i in range(n):
        b = m.bone("coil_%d" % (i + 1), par, pts[i])
        w = widths[i]
        if i < n - 1:
            cs = rseg(b, pts[i], pts[i + 1], w, w * 0.8, skin, k=0.7, overlap=1.2)
        else:
            cs = rseg(b, pts[i], pts[i + 1], w, w * 0.8, skin, k=0.7, overlap=0.4)
            spike(b, pts[i + 1], vadd(pts[i + 1], (pts[i + 1][0] - pts[i][0], 0.8, pts[i + 1][2] - pts[i][2])),
                  w * 0.7, skin, n=2)
        cs[-1].decal("up", diamonds)
        cs[0].decal(("east", "west"), spots(i))
        par = b.name

    # ------------------------------------------------------------------ raised neck: an S rising from the coil front
    np_ = [(0, 2.6, -4.4), (0, 8.4, -5.6), (0, 14.0, -4.8), (0, 18.6, -3.6), (0, 21.4, -5.4)]
    nw = [5.4, 4.8, 4.2, 3.8]
    par = "root"
    for i in range(4):
        b = m.bone("neck_%d" % (i + 1), par, np_[i])
        cs = rseg(b, np_[i], np_[i + 1], nw[i], nw[i] * 0.85, skin, k=0.7, overlap=0.8)
        cs[0].decal("south", diamonds).decal(("east", "west"), spots(20 + i))
        # pale belly plates on the front
        a, c = np_[i], np_[i + 1]
        for j in range(2):
            p = lerp(a, c, 0.25 + 0.5 * j)
            q = (p[0], p[1], p[2] - nw[i] * 0.42)
            oseg(b, vadd(q, (0, -1.1, 0)), vadd(q, (0, 1.1, 0)), nw[i] * 0.62, 0.5, belly)
        par = b.name
    hole(m.bones["neck_2"], (0, 11.2, -7.45), (2.2, 2.2), "north", rim_mat=skin, rim=0.4, depth=0.4)

    # ------------------------------------------------------------------ head: flat snake-skull mask
    head = m.bone("head", "neck_4", (0, 21.4, -5.4))
    blob(head, (0, 22.4, -8.4), (3.3, 1.9, 3.6), mask, layers=3)                     # skull
    limb(head, [(0, 22.4, -10.6), (0, 22.1, -14.2)], [5.0, 3.4], mask, heights=[2.6, 2.0], k=0.75)   # snout
    top = head.cube((5.4, 0.8, 6.4), c=(0, 24.4, -9.2), mat=mask)                     # brow plate

    def lines(fc):
        x = fc.fx(0.5)
        for y in range(fc.h):
            fc.px(x, y, PINK)
        for xx in (fc.fx(0.22), fc.fx(0.78)):
            for y in range(fc.fy(0.45), fc.h):
                fc.px(xx, y, PINK)
    top.decal("up", lines)
    for sx in (-1, 1):
        rseg(head, (sx * 2.6, 24.0, -6.6), (sx * 2.0, 23.6, -12.0), 1.4, 1.2, mask, k=0.8)     # brow ridge
        rseg(head, (sx * 3.2, 22.4, -6.2), (sx * 2.2, 21.4, -11.8), 0.9, 1.8, mask, k=1.0)     # cheek plate
        eye_socket(head, (sx * 2.85, 23.0, -10.0), (1.7, 1.0), EYE, yaw=-sx * 70, iris_frac=0.55)
        spike(head, (sx * 1.3, 21.2, -13.6), (sx * 1.3, 18.8, -14.0), 0.8, teeth, n=2, w1=0.25)  # fangs
    oseg(head, (0, 21.2, -8.0), (0, 21.1, -13.8), 3.6, 0.4, mouth)
    jaw = m.bone("jaw", "head", (0, 21.2, -6.4))
    limb(jaw, [(0, 20.6, -6.8), (0, 20.4, -13.6)], [4.6, 2.8], mask, heights=[1.4, 1.0], k=0.8)
    for sx in (-1, 1):
        for i in range(3):
            z = -9.0 - i * 1.4
            x = sx * lerp(1.6, 1.0, i / 2)
            spike(jaw, (x, 21.0, z), (x, 21.8, z), 0.5, teeth, n=1, w1=0.2)
    cero_marker(m, "jaw", (0, 21.4, -15.5))

    m.params.update(anims=sung_sun_anims)
    return m


# ============================================================================= animations
def sung_sun_anims(m):
    out = []
    Z = (0, 0, 0)
    coil = [b for b in m.order if b.startswith("coil_")]
    neck = ["neck_%d" % i for i in range(1, 5)]

    # ---- idle: the raised neck sways slowly from side to side, head stays level; tail tip curls
    L = 4.0

    def idle(t):
        d = {}
        for i, b in enumerate(neck):
            put(d, b, rot=(1.5 * wave(t, L, -0.08 * i), 0, (2.0 - 0.4 * i) * wave(t, L, -0.1 * i)))
        put(d, "head", rot=(-1.0 * wave(t, L, -0.4), 4 * wave(t, L * 2, 0.2), -2 * wave(t, L, -0.4)))
        put(d, "jaw", rot=(1.5 + 1.5 * max(0, wave(t, L, 0.7)) ** 8 * 10, 0, 0))
        sway(d, coil[-3:], t, L, amp=(0, 6, 0), phase=-0.15, grow=0.4)
        return d
    out.append(clip(m, "misc.idle", L, True, idle, fps=10))

    # ---- walk: slithering - a wave runs back through the coil, the neck weaves
    L = 1.2

    def walk(t):
        d = {}
        sway(d, coil, t, L, amp=(0, 5, 0), phase=-0.08, grow=0.04)
        for i, b in enumerate(neck):
            put(d, b, rot=(4 + 2 * wave(t, L / 2, -0.1 * i), 0, (5 - i) * wave(t, L, 0.25 - 0.1 * i)))
        put(d, "head", rot=(-14, 0, -3 * wave(t, L, -0.2)))
        put(d, "root", pos=(0, 0, 0))
        return d
    out.append(clip(m, "move.walk", L, True, walk))

    # ---- strike: coils back, then snaps forward and bites
    L = 0.75
    nb = track([(0, Z), (0.3, (-14, 0, 0), "out"), (0.42, (32, 0, 0), "in"), (0.52, (30, 0, 0)), (L, Z)])
    hd = track([(0, Z), (0.3, (-10, 0, 0), "out"), (0.42, (-30, 0, 0), "in"), (0.52, (-28, 0, 0)), (L, Z)])
    jw = track([(0, (2, 0, 0)), (0.3, (50, 0, 0), "out"), (0.42, (55, 0, 0)), (0.5, (0, 0, 0), "in"), (L, (2, 0, 0))])

    def strike(t):
        d = {}
        v = nb(t)
        for i, b in enumerate(neck):
            put(d, b, rot=(v[0] * [0.5, 0.35, 0.15, -0.1][i], 0, 0))
        put(d, "head", rot=hd(t))
        put(d, "jaw", rot=jw(t))
        put(d, "root", pos=(0, 0, -3.0 * ramp(t, 0.3, 0.42) * (1 - ramp(t, 0.55, L))))
        follow(d, coil[-4:], lambda tt: (0, 10 * ramp(tt, 0.25, 0.42), 0), t, lag=0.04, t0=0)
        return d
    out.append(clip(m, "attack.strike", L, False, strike))

    # ---- cast: rears back, the jaws gape and venom / Cero gathers, then sprays forward
    L = 1.4
    nb = track([(0, Z), (0.4, (-10, 0, 0), "out"), (1.05, (-11, 0, 0)), (1.18, (12, 0, 0), "out"), (L, Z)])
    jw = track([(0, (2, 0, 0)), (0.4, (60, 0, 0), "out"), (1.05, (62, 0, 0)), (1.2, (66, 0, 0)), (L, (2, 0, 0))])

    def cast(t):
        d = {}
        tr = 0.6 * math.sin(t * 55) if 0.45 < t < 1.05 else 0
        v = nb(t)
        for i, b in enumerate(neck):
            put(d, b, rot=(v[0] * 0.4, 0, tr))
        put(d, "head", rot=(-v[0] * 1.0 - 12 * ramp(t, 0, 0.4) * (1 - ramp(t, 1.2, L)), 0, 0))
        put(d, "jaw", rot=jw(t))
        return d
    out.append(clip(m, "attack.cast", L, False, cast))

    # ---- special: the coil - the body winds tight, the neck lunges out and wraps round the target
    L = 1.8
    wind = track([(0, (0,)), (0.5, (1,), "in"), (0.7, (1,)), (0.9, (-0.6,), "out"), (1.4, (-0.6,)), (L, (0,))])
    lunge = track([(0, Z), (0.5, (-15, 0, 0), "out"), (0.9, (35, 0, 0), "out"), (1.4, (34, 0, 0)), (L, Z)])
    wrap = track([(0, (0,)), (0.9, (0,)), (1.15, (1,), "out"), (1.4, (1,)), (L, (0,))])

    def special(t):
        d = {}
        w = wind(t)[0]
        for i, b in enumerate(coil):
            put(d, b, rot=(0, -6.5 * w, 0))
        v = lunge(t)
        wr = wrap(t)[0]
        for i, b in enumerate(neck):
            put(d, b, rot=(v[0] * [0.45, 0.3, 0.2, 0.05][i], -22 * wr * (i / 3), 0))
        put(d, "head", rot=(-v[0] * 0.7, -30 * wr, 0))
        put(d, "jaw", rot=(2 + 40 * ramp(t, 0.6, 0.9) * (1 - ramp(t, 1.0, 1.15)), 0, 0))
        put(d, "root", pos=(0, 0, -4 * ramp(t, 0.7, 0.9) * (1 - ramp(t, 1.4, L))))
        return d
    out.append(clip(m, "attack.special", L, False, special))

    # ---- hurt
    L = 0.4
    f = track([(0, (0,)), (0.1, (1,), "out"), (L, (0,))])

    def hurt(t):
        k = f(t)[0]
        d = {}
        for i, b in enumerate(neck):
            put(d, b, rot=(-6 * k, 0, 5 * k))
        put(d, "head", rot=(-10 * k, 12 * k, 0))
        put(d, "jaw", rot=(2 + 25 * k, 0, 0))
        follow(d, coil[-4:], lambda tt: (0, 12 * f(tt)[0], 0), t, lag=0.03, t0=0)
        return d
    out.append(clip(m, "misc.hurt", L, False, hurt))

    # ---- roar: a hiss - rises higher, head tilts up, fangs bared
    L = 1.6
    up = track([(0, (0,)), (0.4, (1,), "out"), (1.2, (1,)), (L, (0,))])

    def roar(t):
        d = {}
        k = up(t)[0]
        tr = 0.7 * math.sin(t * 50) * k
        for i, b in enumerate(neck):
            put(d, b, rot=([-8, -6, -4, -2][i] * k, 0, tr))
        put(d, "head", rot=(-20 * k, 0, 0))
        put(d, "jaw", rot=(2 + 55 * k, 0, 0))
        put(d, "root", pos=(0, 1.0 * k, 0))
        sway(d, coil[-3:], t, 0.3, amp=(0, 10 * k, 0), phase=-0.2)
        return d
    out.append(clip(m, "misc.roar", L, False, roar))

    # ---- die: the neck sways, then topples to the ground; the coil goes slack
    L = 1.8
    fall = track([(0, (0,)), (0.4, (-0.2,), "out"), (1.3, (1,), "in"), (L, (0.95,), "bounce")])

    def die(t):
        d = {}
        k = fall(t)[0]
        for i, b in enumerate(neck):
            put(d, b, rot=([70, 15, 5, 0][i] * k, 0, [10, 4, 0, 0][i] * k))
        put(d, "head", rot=(-30 * k, 0, 25 * k))
        put(d, "jaw", rot=(2 + 30 * ramp(t, 0, 0.4), 0, 0))
        for i, b in enumerate(coil):
            put(d, b, rot=(0, 3 * ramp(t, 0.5, 1.6), 0))
        return d
    out.append(clip(m, "misc.die", L, "hold", die))
    return out
