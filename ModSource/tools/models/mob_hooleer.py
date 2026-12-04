"""Hooleer (second generation): the colossal blob.

A mountain of black, tar-like flesh: a sagging dome made of overlapping lobes, its base spreading on the ground in
a ring of heavy folds. One huge eye fills the front (pale sclera, burning orange iris, black slit pupil) under a
thick brow-lid; below it a wide jagged mouth that breathes out its attack. A small white mask with two short horns
sits on the very top, too small for the body. Two thick tentacle-arms hang from its flanks. Hollow hole in the side.
Hitbox 8.0 x 9.0 blocks (128 x 144 px). Bones: root, body, lobe_left, lobe_right, skirt, eye, head, jaw, cero,
tent_left_1..4, tent_right_1..4.
"""
import math

from geo import Model, Mat
from parts import hole, cero_marker
from registry import mob
from sculpt import blob, limb, spike, rseg, oseg, smat, plate, curve, lerp, vadd, glow_dot
from anims2 import track, put, clip, follow, wave
from kit_hollow import chain_bones, sway, ramp

IRIS = "#ff8a1a"


@mob("hooleer")
def hooleer():
    m = Model("hooleer", density=0.42, tex_max=512, rig="blob")
    tar = smat(m, "tar", "#1d1a22", light="#3a3542", dark="#121016", edge="#060508", style="hide", mottle=0.08,
               hgrad=0.12)
    tar2 = smat(m, "tar2", "#24202a", light="#423c4c", dark="#16131a", edge="#08070a", style="hide", mottle=0.08)
    mask = smat(m, "mask", "#e9e5d8", light="#fbf9f1", dark="#c2bcae", edge="#837c72", style="ivory", ao=0.06)
    sclera = smat(m, "sclera", "#e8dfc8", light="#f8f1dd", dark="#c4b897", edge="#7d7359", style="soft", ao=0.25)
    teeth = smat(m, "teeth", "#e9e4d6", light="#fbf8ee", dark="#c3bcaa", edge="#857d6f", style="ivory", ao=0.0)
    mouth = m.mat("mouth", "#200a0e", style="flat")
    pupil = m.mat("pupil", "#060406", style="flat")

    body = m.bone("body", "root", (0, 20.0, 0))
    blob(body, (0, 58.0, 4.0), (54.0, 50.0, 46.0), tar, layers=7)                     # main dome
    blob(body, (0, 100.0, 8.0), (34.0, 20.0, 30.0), tar2, layers=3)                   # upper lobe
    blob(body, (0, 30.0, -20.0), (40.0, 22.0, 26.0), tar2, layers=3, ring=2)          # sagging belly
    hole(body, (52.0, 66.0, 14.0), (12.0, 12.0), "west", rim_mat=tar2, rim=2.0, depth=2.0)
    for side, sgn in (("left", 1), ("right", -1)):
        lb = m.bone("lobe_" + side, "body", (sgn * 36.0, 60.0, 4.0))
        blob(lb, (sgn * 44.0, 70.0, 10.0), (20.0, 26.0, 24.0), tar2, layers=4, ring=2)
        blob(lb, (sgn * 34.0, 92.0, 16.0), (18.0, 14.0, 18.0), tar, layers=2, ring=2)
    # base folds: a ring of heavy lumps spreading on the ground
    sk = m.bone("skirt", "root", (0, 0, 0))
    for i in range(10):
        a = 2 * math.pi * (i + 0.5) / 10
        r = 50.0 + 4.0 * (i % 2)
        c = (math.sin(a) * r, 8.0, 4.0 - math.cos(a) * r * 0.9)
        blob(sk, c, (17.0, 8.5 + 2 * (i % 2), 15.0), tar if i % 2 else tar2, layers=2, ring=2,
             rot=(0, math.degrees(a), 0))
    # drips running down the dome
    for i, (a, y0, L) in enumerate(((-40, 80, 26), (25, 86, 30), (60, 70, 20), (-70, 74, 24), (140, 84, 28),
                                    (200, 80, 22))):
        r = math.radians(a)
        x, z = math.sin(r) * 50, 4 - math.cos(r) * 43
        spike(body, (x, y0, z), (x * 1.04, y0 - L, z * 1.04 - (2 if abs(a) < 90 else -2)), 6.0, tar2, n=2, w1=2.4)

    # ------------------------------------------------------------------ the eye
    eye = m.bone("eye", "body", (0, 70.0, -40.0))
    blob(eye, (0, 70.0, -38.0), (22.0, 15.0, 9.0), sclera, layers=4)
    iris = plate(eye, (0, 70.0, -46.4), 20.0, 20.0, 1.6, Mat(IRIS, style="flat"), layers=5, bulge=0.8, dens=0.8)
    for c in iris:
        c.decal("north", glow_dot(IRIS, 0.6, 0.6))
    eye.cube((3.2, 16.0, 1.0), c=(0, 70.0, -48.6), mat=pupil, dens=0.8)
    eye.cube((5.0, 8.0, 1.0), c=(0, 70.0, -48.5), mat=pupil, dens=0.8)
    # lids: a heavy brow over it and a lower lid
    for k, (y, dy) in enumerate(((84.0, -1), (56.5, 1))):
        pts = [(-26.0, y + dy * 6, -36.0), (-12.0, y, -46.0), (12.0, y, -46.0), (26.0, y + dy * 6, -36.0)]
        limb(eye, pts, [7.0, 7.5, 7.0, 7.0], tar2, heights=[6.0, 6.5, 6.0, 6.0])

    # enlarge the whole eye group about its centre (one huge eye), pushing it a little out of the dome
    E0, f = (0, 70.0, -40.0), 1.25
    for c in eye.cubes:
        c.o = tuple(E0[i] + (c.o[i] - E0[i]) * f for i in range(3))
        c.s = tuple(v * f for v in c.s)
        if c.piv is not None:
            c.piv = tuple(E0[i] + (c.piv[i] - E0[i]) * f for i in range(3))

    # ------------------------------------------------------------------ the mouth below the eye
    for i in range(8):
        x0, x1 = -30.0 + 7.5 * i, -30.0 + 7.5 * (i + 1)
        y = lambda x: 40.0 + 0.006 * x * x
        z = lambda x: -46.0 + 0.012 * x * x
        oseg(body, (x0, y(x0), z(x0)), (x1, y(x1), z(x1)), 3.0, 6.0, mouth, overlap=1.0, dens=0.8)
    for i in range(9):
        x = -28.0 + 7.0 * i
        L = 9.0 if i % 2 else 6.0
        spike(body, (x, 43.0 + 0.006 * x * x, -47.0 + 0.012 * x * x), (x, 43.0 + 0.006 * x * x - L, -48.0 + 0.012 * x * x),
              3.6, teeth, n=2, w1=1.0, dens=0.8)
    jaw = m.bone("jaw", "body", (0, 38.0, -30.0))
    limb(jaw, [(-30.0, 35.0, -40.0), (-12.0, 33.0, -47.0), (12.0, 33.0, -47.0), (30.0, 35.0, -40.0)], [7.0, 7.5, 7.5, 7.0],
         tar2, heights=[7.0, 7.0, 7.0, 7.0])
    for i in range(8):
        x = -24.5 + 7.0 * i
        spike(jaw, (x, 36.0, -48.5 + 0.012 * x * x), (x, 42.0, -49.0 + 0.012 * x * x), 3.2, teeth, n=1, w1=1.0, dens=0.8)
    cero_marker(m, "jaw", (0, 40.0, -56.0))

    # ------------------------------------------------------------------ the small mask on top
    head = m.bone("head", "body", (0, 118.0, 0))
    blob(head, (0, 122.0, 2.0), (12.0, 8.0, 10.0), tar, layers=2, ring=2)
    plate(head, (0, 128.0, -8.0), 20.0, 15.0, 3.0, mask, layers=5, bulge=1.4, dens=0.9)
    for sx in (-1, 1):
        head.cube((4.4, 3.2, 1.0), c=(sx * 4.6, 130.0, -10.8), mat=pupil, dens=1.2)
        head.cube((3.0, 4.4, 1.0), c=(sx * 4.6, 130.0, -10.8), mat=pupil, dens=1.2)
        rseg(head, (sx * 1.0, 134.0, -10.6), (sx * 8.5, 133.0, -9.4), 2.4, 1.8, mask, k=0.8, dens=0.9)
        pts = curve((sx * 6.0, 134.0, -6.0), (sx * 9.0, 139.0, -6.0), (sx * 10.0, 143.0, -3.0), (sx * 9.0, 146.0, 1.0), 3)
        for i in range(3):
            w = lerp(3.4, 1.2, i / 2)
            oseg(head, pts[i], pts[i + 1], w, w, mask, overlap=0.6 if i < 2 else 0.0, dens=0.9)
    oseg(head, (-6.0, 123.6, -10.4), (6.0, 123.6, -10.4), 1.2, 2.0, mouth, dens=1.2)
    for i in range(6):
        x = -5.0 + 2.0 * i
        spike(head, (x, 124.6, -10.8), (x, 122.6, -11.0), 1.3, teeth, n=1, w1=0.4, dens=1.2)

    # ------------------------------------------------------------------ tentacle arms
    for side, sgn in (("left", 1), ("right", -1)):
        pts = curve((sgn * 46.0, 56.0, -10.0), (sgn * 64.0, 46.0, -18.0), (sgn * 66.0, 20.0, -28.0),
                    (sgn * 58.0, 3.0, -44.0), 4)
        chain_bones(m, "tent_" + side, "body", pts, [17.0, 14.0, 11.0, 9.0], tar2, k=0.7, overlap=3.0, dens=0.9)

    m.params.update(anims=hooleer_anims)
    return m


# ============================================================================= animations
def hooleer_anims(m):
    out = []
    Z = (0, 0, 0)
    tl = ["tent_left_%d" % i for i in range(1, 5)]
    tr_ = ["tent_right_%d" % i for i in range(1, 5)]

    def blink(t, at, dur=0.25):
        f = (t - at) / dur
        return max(0.0, 1 - abs(2 * f - 1)) if 0 <= f <= 1 else 0.0

    # ---- idle: the mass heaves slowly, the eye roams and blinks, tentacles drift
    L = 5.0

    def idle(t):
        d = {}
        b = wave(t, L)
        put(d, "body", scl=(1 + 0.015 * b, 1 - 0.012 * b, 1 + 0.015 * b))
        put(d, "lobe_left", rot=(0, 0, -2 * wave(t, L, 0.2)))
        put(d, "lobe_right", rot=(0, 0, 2 * wave(t, L, 0.35)))
        put(d, "eye", rot=(3 * wave(t, L, 0.1), 10 * wave(t, L / 2, 0.3), 0),
            scl=(1, 1 - 0.9 * blink(t, 3.2), 1))
        put(d, "head", rot=(2 * wave(t, L, 0.4), 6 * wave(t, L, 0.1), 0))
        put(d, "jaw", rot=(3 + 2 * b, 0, 0))
        sway(d, tl, t, L, amp=(3, 0, 2), phase=-0.08, grow=0.2)
        sway(d, tr_, t, L, amp=(3, 0, -2), phase=-0.08, grow=0.2, off=0.3)
        return d
    out.append(clip(m, "misc.idle", L, True, idle, fps=8))

    # ---- walk: a heaving lurch - squash, lean and surge forward, the base folds rippling, tentacles paddling
    L = 2.4

    def walk(t):
        d = {}
        s = wave(t, L)
        put(d, "body", rot=(4 + 4 * wave(t, L, 0.25), 0, 2 * s), scl=(1 + 0.03 * s, 1 - 0.03 * s, 1 + 0.03 * s))
        put(d, "skirt", scl=(1 + 0.04 * wave(t, L, 0.1), 1 - 0.06 * wave(t, L, 0.1), 1 + 0.04 * wave(t, L, 0.1)))
        put(d, "eye", rot=(-3, 0, 0))
        sway(d, tl, t, L, amp=(14, 0, 0), phase=-0.1, grow=0.2)
        sway(d, tr_, t, L, amp=(14, 0, 0), phase=-0.1, grow=0.2, off=0.5)
        return d
    out.append(clip(m, "move.walk", L, True, walk, fps=12))

    # ---- strike: the right tentacle rises and slams down in front
    L = 1.6
    lift = track([(0, Z), (0.65, (-70, 0, 30), "out"), (0.8, (-75, 0, 32)), (1.0, (25, 0, 0), "in"), (1.15, (20, 0, 0)), (L, Z)])
    bod = track([(0, Z), (0.65, (-5, 10, 0), "out"), (1.0, (6, -6, 0), "in"), (L, Z)])

    def strike(t):
        d = {}
        follow(d, tr_, lift, t, lag=0.05, gain=0.45, grow=0.1, t0=0)
        put(d, "body", rot=bod(t))
        put(d, "eye", rot=(0, -bod(t)[1], 0))
        put(d, "jaw", rot=(3 + 12 * ramp(t, 0.6, 1.0) * (1 - ramp(t, 1.2, L)), 0, 0))
        return d
    out.append(clip(m, "attack.strike", L, False, strike))

    # ---- cast: the breath - draws itself up (inhale), the mouth gapes and it lunges into a long exhale
    L = 2.2
    bod = track([(0, Z), (0.8, (-8, 0, 0), "out"), (1.0, (-9, 0, 0)), (1.2, (10, 0, 0), "in"), (1.9, (9, 0, 0)), (L, Z)])
    sc = track([(0, (1, 1, 1)), (0.8, (1.05, 1.06, 1.05), "out"), (1.0, (1.06, 1.07, 1.06)), (1.3, (0.97, 0.96, 0.97), "in"),
                (1.9, (0.98, 0.97, 0.98)), (L, (1, 1, 1))])
    jw = track([(0, (3, 0, 0)), (0.8, (8, 0, 0)), (1.15, (40, 0, 0), "out"), (1.9, (40, 0, 0)), (L, (3, 0, 0))])

    def cast(t):
        d = {}
        tr = 0.5 * math.sin(t * 40) if 1.2 < t < 1.9 else 0
        put(d, "body", rot=vadd(bod(t), (tr, 0, tr)), scl=sc(t))
        put(d, "jaw", rot=jw(t))
        put(d, "eye", scl=(1, 1 + 0.15 * ramp(t, 0.8, 1.1) * (1 - ramp(t, 1.9, L)), 1))
        return d
    out.append(clip(m, "attack.cast", L, False, cast))

    # ---- special: spawning Gillians - the mass convulses, the upper lobe swells and the flanks split open
    L = 3.0
    k_ = track([(0, (0,)), (0.6, (0.4,)), (1.6, (1,), "in"), (1.9, (1.1,)), (2.2, (0,), "out"), (L, (0,))])

    def special(t):
        d = {}
        k = k_(t)[0]
        sh = math.sin(t * 30) * k
        put(d, "body", rot=(sh * 1.2, 0, sh), scl=(1 + 0.05 * k, 1 + 0.08 * k, 1 + 0.05 * k))
        put(d, "lobe_left", rot=(0, 0, -14 * k), scl=(1 + 0.1 * k, 1 + 0.1 * k, 1 + 0.1 * k))
        put(d, "lobe_right", rot=(0, 0, 14 * k), scl=(1 + 0.1 * k, 1 + 0.1 * k, 1 + 0.1 * k))
        put(d, "jaw", rot=(3 + 30 * k, 0, 0))
        put(d, "head", rot=(-15 * k, 0, 0))
        put(d, "eye", scl=(1, 1 - 0.7 * k, 1))
        for b in tl:
            put(d, b, rot=(-10 * k, 0, -15 * k))
        for b in tr_:
            put(d, b, rot=(-10 * k, 0, 15 * k))
        return d
    out.append(clip(m, "attack.special", L, False, special))

    # ---- hurt
    L = 0.6
    f = track([(0, (0,)), (0.15, (1,), "out"), (L, (0,))])

    def hurt(t):
        k = f(t)[0]
        d = {}
        put(d, "body", rot=(-4 * k, 0, 3 * k), scl=(1 + 0.03 * k, 1 - 0.04 * k, 1 + 0.03 * k))
        put(d, "eye", scl=(1, 1 - 0.8 * k, 1))
        put(d, "jaw", rot=(3 + 18 * k, 0, 0))
        return d
    out.append(clip(m, "misc.hurt", L, False, hurt))

    # ---- roar: rears up, the eye bulges, the mouth splits wide, tentacles thrown out
    L = 2.4
    k_ = track([(0, (0,)), (0.6, (1,), "out"), (1.8, (1,)), (L, (0,))])

    def roar(t):
        d = {}
        k = k_(t)[0]
        tr = 0.6 * math.sin(t * 40) * k
        put(d, "body", rot=(-8 * k + tr, 0, tr), scl=(1, 1 + 0.05 * k, 1))
        put(d, "jaw", rot=(3 + 45 * k, 0, 0))
        put(d, "eye", scl=(1 + 0.1 * k, 1 + 0.15 * k, 1))
        put(d, "head", rot=(-20 * k, 0, 0))
        for b in tl:
            put(d, b, rot=(-20 * k, 0, -12 * k))
        for b in tr_:
            put(d, b, rot=(-20 * k, 0, 12 * k))
        return d
    out.append(clip(m, "misc.roar", L, False, roar))

    # ---- die: the eye rolls up and dims, the mass sags and melts outward into the ground
    L = 3.0
    sag = track([(0, (0,)), (0.6, (0.1,)), (2.4, (1,), "in"), (L, (1,))])

    def die(t):
        d = {}
        k = sag(t)[0]
        put(d, "body", scl=(1 + 0.25 * k, 1 - 0.55 * k, 1 + 0.25 * k), rot=(6 * k, 0, 0))
        put(d, "skirt", scl=(1 + 0.3 * k, 1 - 0.3 * k, 1 + 0.3 * k))
        put(d, "eye", rot=(-25 * ramp(t, 0, 0.8), 0, 0), scl=(1, 1 - 0.85 * ramp(t, 1.4, 2.2), 1))
        put(d, "jaw", rot=(3 + 35 * ramp(t, 0, 0.6), 0, 0))
        put(d, "head", rot=(30 * k, 0, 20 * k))
        for b in tl + tr_:
            put(d, b, rot=(20 * k, 0, 0))
        return d
    out.append(clip(m, "misc.die", L, "hold", die, fps=12))
    return out
