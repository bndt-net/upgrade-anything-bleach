"""Runuganga (second generation): a colossal torso of white sand rising out of a dune.

No legs: a broad mound of sand spreads on the ground and a massive, round-shouldered torso grows out of it, leaning
forward, with two huge arms whose hands rest on the sand in front. The head sits low between the shoulders behind a
flat, wide mask - a broad plate with two narrow eye slits and a straight row of teeth. Sand pours from its
shoulders and forearms. A Hollow hole in the chest. (Weak to water: the texture is dry, pale sand.)
Hitbox 6.0 x 8.0 blocks (96 x 128 px). Bones: root, mound, body, head, jaw, cero, arm_*(_lower), pour_1..6.
"""
import math

from geo import Model, Mat
from parts import hole, cero_marker
from registry import mob
from sculpt import blob, limb, spike, rseg, oseg, smat, plate, curve, lerp, vadd
from anims2 import track, put, clip, follow, wave
from kit_hollow import eye_socket, ramp

EYE = "#ffcf3a"


@mob("runuganga")
def runuganga():
    m = Model("runuganga", density=0.5, tex_max=512, rig="giant")
    sand = smat(m, "sand", "#e2d6b0", light="#f3ead0", dark="#c2b38a", edge="#857858", style="hide", mottle=0.07,
                hgrad=0.1)
    sand2 = smat(m, "sand2", "#d6c89f", light="#ebe0bf", dark="#b4a47a", edge="#766a4b", style="hide", mottle=0.07)
    mask = smat(m, "mask", "#f0ede3", light="#fefdf9", dark="#cbc5b6", edge="#8a8376", style="ivory", ao=0.06)
    teeth = smat(m, "teeth", "#f4f1e7", light="#ffffff", dark="#d2ccbc", edge="#948c7e", style="ivory", ao=0.0)
    dark = m.mat("dark", "#120a0c", style="flat")

    # ------------------------------------------------------------------ the mound
    mound = m.bone("mound", "root", (0, 0, 0))
    blob(mound, (0, 6.0, 4.0), (46.0, 12.0, 42.0), sand2, layers=3, ylim=(-0.5, 1.0))
    for i in range(8):
        a = 2 * math.pi * (i + 0.25) / 8
        c = (math.sin(a) * 40.0, 4.0, 4.0 - math.cos(a) * 36.0)
        blob(mound, c, (14.0, 5.0, 12.0), sand, layers=2, ring=2, rot=(0, math.degrees(a), 0), ylim=(-0.4, 1.0))

    # ------------------------------------------------------------------ torso, leaning forward
    body = m.bone("body", "root", (0, 18.0, 4.0))
    blob(body, (0, 30.0, 6.0), (28.0, 16.0, 24.0), sand, layers=3, ring=2)              # waist into the mound
    blob(body, (0, 58.0, 4.0), (32.0, 20.0, 24.0), sand, layers=4)                      # belly / chest
    blob(body, (0, 82.0, 8.0), (38.0, 14.0, 24.0), sand, layers=3)                      # shoulder mass
    blob(body, (0, 70.0, -14.0), (22.0, 14.0, 6.0), sand2, layers=2, ring=2)            # pectorals
    for sx in (-1, 1):
        blob(body, (sx * 36.0, 80.0, 6.0), (16.0, 15.0, 17.0), sand, layers=3)         # shoulder balls
    hole(body, (0, 56.0, -19.4), (12.0, 12.0), "north", rim_mat=sand2, rim=2.0, depth=2.0)
    # ridges of hardened sand down the back
    for i in range(5):
        y = 90.0 - i * 13.0
        spike(body, (0, y, 26.0), (0, y + 6.0, 36.0), 7.0, sand2, n=2, w1=2.0)

    # ------------------------------------------------------------------ head: low between the shoulders, flat mask
    head = m.bone("head", "body", (0, 88.0, -8.0))
    blob(head, (0, 96.0, -4.0), (15.0, 12.0, 14.0), sand, layers=3)
    face = plate(head, (0, 98.0, -17.0), 36.0, 20.0, 4.0, mask, layers=5, bulge=0.8, round_=0.35, dens=0.9)
    rseg(head, (-18.0, 108.6, -18.6), (18.0, 108.6, -18.6), 3.0, 2.0, mask, k=0.8, dens=0.9)       # flat brow edge
    for sx in (-1, 1):
        eye_socket(head, (sx * 9.0, 101.4, -20.2), (10.0, 2.0), EYE, iris_frac=0.3, dens=1.2)
        rseg(head, (sx * 18.4, 108.0, -16.6), (sx * 17.0, 90.0, -16.6), 2.0, 4.0, mask, k=1.0, dens=0.9)
    oseg(head, (-14.0, 92.6, -20.0), (14.0, 92.6, -20.0), 1.4, 3.0, dark, dens=1.2)
    for i in range(10):
        x = -12.6 + 2.8 * i
        spike(head, (x, 94.0, -20.6), (x, 91.8, -20.8), 2.0, teeth, n=1, w1=0.8, dens=1.2)
    jaw = m.bone("jaw", "head", (0, 91.0, -8.0))
    plate(jaw, (0, 87.0, -16.4), 28.0, 6.0, 3.4, mask, layers=2, bulge=0.6, round_=0.35, dens=0.9)
    for i in range(9):
        x = -11.2 + 2.8 * i
        spike(jaw, (x, 89.6, -19.2), (x, 91.8, -19.4), 2.0, teeth, n=1, w1=0.8, dens=1.2)
    cero_marker(m, "jaw", (0, 92.0, -26.0))

    # ------------------------------------------------------------------ arms: huge, hands on the sand in front
    for side, sgn in (("left", 1), ("right", -1)):
        sh, el, wr = (sgn * 38.0, 80.0, 4.0), (sgn * 46.0, 46.0, -12.0), (sgn * 40.0, 14.0, -36.0)
        a = m.bone("arm_" + side, "body", sh)
        limb(a, [sh, lerp(sh, el, 0.5), el], [20.0, 18.0, 14.0], sand, sub=1)
        low = m.bone("arm_%s_lower" % side, "arm_" + side, el)
        blob(low, el, (8.0, 8.0, 8.0), sand, layers=2, ring=2)
        limb(low, [el, lerp(el, wr, 0.5), wr], [14.0, 15.0, 11.0], sand, sub=1)
        blob(low, (wr[0], 8.0, -42.0), (11.0, 6.0, 12.0), sand2, layers=2, ring=2)       # hand
        for i, dx in enumerate((-7.0, -2.4, 2.4, 7.0)):
            b0 = (wr[0] + dx, 7.0, -50.0)
            spike(low, b0, (wr[0] + dx * 1.2, 0.5, -60.0), 4.4, sand2, n=2, w1=1.6, bend=(0, 2.0, 0))
        spike(low, (wr[0] - sgn * 10.0, 9.0, -40.0), (wr[0] - sgn * 16.0, 2.0, -48.0), 4.0, sand2, n=2, w1=1.5)

    # ------------------------------------------------------------------ sand pouring off shoulders and forearms
    pours = [("body", (30.0, 92.0, -2.0), 30.0), ("body", (-30.0, 92.0, -2.0), 26.0), ("body", (14.0, 84.0, 24.0), 34.0),
             ("arm_left_lower", (48.0, 36.0, -20.0), 22.0), ("arm_right_lower", (-48.0, 36.0, -20.0), 22.0),
             ("body", (-16.0, 80.0, 26.0), 30.0)]
    for i, (par, p, L) in enumerate(pours):
        b = m.bone("pour_%d" % (i + 1), par, p)
        oseg(b, p, vadd(p, (0, -L * 0.6, 0)), 4.0, 3.0, sand, overlap=0.5)
        spike(b, vadd(p, (0, -L * 0.6, 0)), vadd(p, (0, -L, 0)), 3.0, sand2, n=1, w1=1.2)

    m.params.update(anims=runuganga_anims)
    return m


# ============================================================================= animations
def runuganga_anims(m):
    out = []
    Z = (0, 0, 0)
    pours = ["pour_%d" % i for i in range(1, 7)]

    def trickle(d, t):
        for i, b in enumerate(pours):
            f = ((t * 1.3 + i * 0.37) % 1.0)
            put(d, b, scl=(1, 0.85 + 0.3 * f, 1))

    # ---- idle: a slow breath through the whole mass, sand trickling, the head turning slowly
    L = 4.0

    def idle(t):
        d = {}
        b = wave(t, L)
        put(d, "body", rot=(1.5 * b, 2 * wave(t, L * 2), 0), scl=(1 + 0.01 * b, 1 + 0.012 * b, 1))
        put(d, "head", rot=(-1.5 * b, 5 * wave(t, L * 2, 0.2), 0))
        put(d, "jaw", rot=(2 + 1.5 * b, 0, 0))
        for side, sg in (("left", 1), ("right", -1)):
            put(d, "arm_" + side, rot=(-1.5 * b, 0, 0))
            put(d, "arm_%s_lower" % side, rot=(1.5 * b, 0, 0))
        trickle(d, t)
        return d
    out.append(clip(m, "misc.idle", L, True, idle, fps=8))

    # ---- walk: drags itself forward on its hands, the mound rippling under it
    L = 2.6

    def walk(t):
        d = {}
        s = wave(t, L)
        put(d, "body", rot=(4 + 3 * wave(t, L / 2, 0.25), 5 * s, 2 * s))
        put(d, "mound", scl=(1 + 0.03 * wave(t, L / 2), 1 - 0.05 * wave(t, L / 2), 1 + 0.03 * wave(t, L / 2)))
        put(d, "arm_left", rot=(-18 * s, 0, 0))
        put(d, "arm_right", rot=(18 * s, 0, 0))
        put(d, "arm_left_lower", rot=(-10 * max(0, s), 0, 0))
        put(d, "arm_right_lower", rot=(-10 * max(0, -s), 0, 0))
        put(d, "head", rot=(-3, -4 * s, 0))
        trickle(d, t)
        return d
    out.append(clip(m, "move.walk", L, True, walk, fps=12))

    # ---- strike: lifts the right fist high and hammers it into the ground
    L = 1.6
    arm = track([(0, Z), (0.7, (-120, 0, 15), "out"), (0.85, (-125, 0, 16)), (1.05, (8, 0, 0), "in"), (1.2, (5, 0, 0)), (L, Z)])
    low = track([(0, Z), (0.7, (-50, 0, 0), "out"), (1.05, (10, 0, 0), "in"), (L, Z)])
    bod = track([(0, Z), (0.7, (-8, 12, 0), "out"), (1.05, (12, -6, 0), "in"), (L, Z)])

    def strike(t):
        d = {}
        put(d, "arm_right", rot=arm(t))
        put(d, "arm_right_lower", rot=low(t))
        put(d, "body", rot=bod(t))
        put(d, "head", rot=(-bod(t)[0] * 0.5, -bod(t)[1] * 0.5, 0))
        put(d, "jaw", rot=(2 + 15 * ramp(t, 0.5, 1.0) * (1 - ramp(t, 1.2, L)), 0, 0))
        trickle(d, t)
        return d
    out.append(clip(m, "attack.strike", L, False, strike))

    # ---- cast: a blast of sand from the mouth - rears, the flat mask splits open, sprays forward
    L = 2.0
    bod = track([(0, Z), (0.7, (-10, 0, 0), "out"), (1.0, (10, 0, 0), "in"), (1.6, (9, 0, 0)), (L, Z)])
    jw = track([(0, (2, 0, 0)), (0.7, (10, 0, 0)), (1.0, (35, 0, 0), "out"), (1.6, (36, 0, 0)), (L, (2, 0, 0))])

    def cast(t):
        d = {}
        tr = 0.5 * math.sin(t * 40) if 1.0 < t < 1.6 else 0
        put(d, "body", rot=vadd(bod(t), (tr, 0, tr)))
        put(d, "jaw", rot=jw(t))
        put(d, "head", rot=(-bod(t)[0] * 0.3, 0, 0))
        trickle(d, t)
        return d
    out.append(clip(m, "attack.cast", L, False, cast))

    # ---- special: the sand grab - reaches far forward, plunges the hand into the sand, drags it back
    L = 2.6
    arm = track([(0, Z), (0.8, (-75, 0, 10), "out"), (1.05, (-30, 0, 5), "in"), (1.4, (-28, 0, 5)), (2.0, (-60, 0, 10), "io"),
                 (L, Z)])
    low = track([(0, Z), (0.8, (-10, 0, 0)), (1.05, (-35, 0, 0), "in"), (1.4, (-38, 0, 0)), (2.0, (-70, 0, 0)), (L, Z)])
    bod = track([(0, Z), (0.8, (16, -10, 0), "out"), (1.05, (22, -8, 0), "in"), (1.4, (20, -8, 0)), (2.0, (-6, 6, 0)), (L, Z)])

    def special(t):
        d = {}
        put(d, "arm_left", rot=arm(t))
        put(d, "arm_left_lower", rot=low(t))
        put(d, "body", rot=bod(t))
        put(d, "head", rot=(-bod(t)[0] * 0.5, 0, 0))
        put(d, "jaw", rot=(2 + 20 * ramp(t, 1.8, 2.1) * (1 - ramp(t, 2.3, L)), 0, 0))
        put(d, "mound", scl=(1 + 0.04 * ramp(t, 0.9, 1.1) * (1 - ramp(t, 1.4, 1.8)), 1, 1))
        trickle(d, t)
        return d
    out.append(clip(m, "attack.special", L, False, special))

    # ---- hurt
    L = 0.6
    f = track([(0, (0,)), (0.15, (1,), "out"), (L, (0,))])

    def hurt(t):
        k = f(t)[0]
        d = {}
        put(d, "body", rot=(-6 * k, 4 * k, 3 * k))
        put(d, "head", rot=(-10 * k, 8 * k, 0))
        put(d, "jaw", rot=(2 + 15 * k, 0, 0))
        return d
    out.append(clip(m, "misc.hurt", L, False, hurt))

    # ---- roar: rises up out of the sand, arms spread, mask open
    L = 2.4
    k_ = track([(0, (0,)), (0.6, (1,), "out"), (1.8, (1,)), (L, (0,))])

    def roar(t):
        d = {}
        k = k_(t)[0]
        tr = 0.5 * math.sin(t * 40) * k
        put(d, "body", rot=(-10 * k + tr, 0, 0), pos=(0, 4 * k, 0))
        put(d, "head", rot=(-15 * k, 0, tr))
        put(d, "jaw", rot=(2 + 32 * k, 0, 0))
        put(d, "arm_left", rot=(-50 * k, 0, -35 * k))
        put(d, "arm_right", rot=(-50 * k, 0, 35 * k))
        trickle(d, t)
        return d
    out.append(clip(m, "misc.roar", L, False, roar))

    # ---- die: crumbles - the torso slumps and sinks into the mound as it collapses
    L = 3.0
    k_ = track([(0, (0,)), (0.5, (0.1,)), (2.6, (1,), "in"), (L, (1,))])

    def die(t):
        d = {}
        k = k_(t)[0]
        put(d, "body", rot=(20 * k, 0, 8 * k), pos=(0, -40 * k, 0), scl=(1 + 0.1 * k, 1 - 0.3 * k, 1 + 0.1 * k))
        put(d, "mound", scl=(1 + 0.25 * k, 1 + 0.2 * k, 1 + 0.25 * k))
        put(d, "head", rot=(25 * k, 0, 0))
        put(d, "jaw", rot=(2 + 30 * ramp(t, 0, 0.5), 0, 0))
        put(d, "arm_left", rot=(-20 * k, 0, -30 * k))
        put(d, "arm_right", rot=(-20 * k, 0, 30 * k))
        return d
    out.append(clip(m, "misc.die", L, "hold", die, fps=12))
    return out
