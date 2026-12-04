"""Shawlong, Adjuchas form (second generation): the tall, thin armoured biped.

Preserved from the first-generation design (approved by the owner): a tall lean biped in two tones - white bone
armour plates over a dark grey body - with a chest plate and Hollow hole in the chest, rib bands across the waist,
shoulder pauldrons with an upward spike, bracers, knee guards and greaves, long claw blades hanging from each hand
(the long reach), clawed feet, and a long mask that tapers forward like a beak, with a crest, two back-swept horns,
narrow yellow eyes and a toothed jaw.
New finish: it fits its hitbox (the first version was 3.4 blocks for a 2.7 box), tapered limbs, a sculpted
mask, armour plates that wrap the limbs instead of boxes.
Hitbox 0.9 x 2.7 blocks (43.2 px). Bones: root, body, head, jaw, cero, arm_*(_lower), leg_*(_lower).
"""
import math

from geo import Model
from parts import hole, cero_marker
from registry import mob
from sculpt import blob, limb, spike, rseg, oseg, smat, plate, curve, lerp, vadd
from anims2 import track, put, clip, follow, wave
from kit_hollow import eye_socket, biped_gait, ramp

EYE = "#ffe14a"


@mob("adjuchas_shawlong")
def shawlong():
    m = Model("adjuchas_shawlong", density=2.6, tex_max=512, rig="biped")
    arm = smat(m, "armour", "#ebe8df", light="#fcfbf7", dark="#c6c1b3", edge="#858073", style="ivory", ao=0.14)
    mask = smat(m, "mask", "#eeebe3", light="#fefdf9", dark="#cac4b6", edge="#8a8376", style="ivory", ao=0.08,
                curve=0.06)
    joint = smat(m, "joint", "#4a4550", light="#67616f", dark="#34303a", edge="#1d1a21", style="soft", ao=0.16)
    claw = smat(m, "claw", "#f0ede4", light="#ffffff", dark="#bcb5a5", edge="#77705f", style="ivory", ao=0.0)
    teeth = smat(m, "teeth", "#f6f3ea", light="#ffffff", dark="#d3cdbe", edge="#958d7f", style="ivory", ao=0.0)
    mouth = m.mat("mouth", "#1e1016", style="flat")

    # ------------------------------------------------------------------ legs: long, armoured
    for side, sgn in (("left", 1), ("right", -1)):
        hip, knee, ank = (sgn * 2.1, 20.0, 0.0), (sgn * 2.3, 10.6, -0.7), (sgn * 2.2, 2.2, 0.5)
        leg = m.bone("leg_" + side, "root", hip)
        limb(leg, [hip, knee], [3.0, 2.2], joint, sub=2)
        rseg(leg, (sgn * 2.35, 18.8, -0.7), (sgn * 2.4, 13.6, -1.1), 2.7, 2.4, arm, k=0.6)     # thigh plate
        low = m.bone("leg_%s_lower" % side, "leg_" + side, knee)
        blob(low, (sgn * 2.3, 10.6, -1.0), (1.6, 1.5, 1.5), arm, layers=2, ring=2)              # knee guard
        spike(low, (sgn * 2.3, 11.2, -2.0), (sgn * 2.4, 13.0, -3.0), 1.0, arm, n=1)
        limb(low, [knee, ank], [2.1, 1.5], joint, sub=1)
        rseg(low, (sgn * 2.25, 8.4, -1.1), (sgn * 2.2, 3.6, -0.4), 2.1, 2.0, arm, k=0.6)       # greave
        limb(low, [(sgn * 2.2, 1.4, 0.8), (sgn * 2.2, 0.8, -2.2)], [2.0, 1.6], arm, heights=[1.6, 1.2])  # foot
        for dx in (-0.6, 0.0, 0.6):
            spike(low, (sgn * 2.2 + dx, 0.7, -2.6), (sgn * 2.2 + dx * 1.4, 0.1, -4.4), 0.55, claw, n=1)
        spike(low, (sgn * 2.2, 0.8, 1.6), (sgn * 2.2, 0.15, 3.0), 0.6, claw, n=1)

    # ------------------------------------------------------------------ torso: narrow, plated
    body = m.bone("body", "root", (0, 20.0, 0))
    blob(body, (0, 20.6, 0.1), (3.2, 1.8, 2.0), joint, layers=2, ring=2)                    # pelvis
    plate(body, (0, 20.2, -1.6), 5.6, 3.0, 0.8, arm, layers=3, bulge=0.4)                    # hip guard
    blob(body, (0, 24.0, 0.2), (2.3, 2.4, 1.6), joint, layers=3, ring=2)                    # waist
    for i in range(3):                                                                       # rib bands
        y = 22.6 + i * 1.5
        rseg(body, (-2.4 + 0.2 * i, y, -1.2), (2.4 - 0.2 * i, y, -1.2), 0.8, 0.8, arm, k=1.0)
        rseg(body, (-2.5, y, -1.0), (-2.4, y, 1.3), 0.7, 0.7, arm, k=1.0)
        rseg(body, (2.5, y, -1.0), (2.4, y, 1.3), 0.7, 0.7, arm, k=1.0)
    blob(body, (0, 29.4, 0.2), (3.6, 3.4, 2.2), joint, layers=3)                            # rib cage
    plate(body, (0, 29.8, -1.9), 7.4, 6.2, 1.0, arm, layers=5, bulge=0.7)                   # chest plate
    plate(body, (0, 29.6, 2.0), 6.6, 5.6, 0.8, arm, layers=4, bulge=0.0)                     # back plate
    rseg(body, (0, 32.6, -2.8), (0, 27.4, -2.9), 0.4, 0.4, joint, k=1.0)                    # sternum line
    hole(body, (0, 28.2, -2.8), (2.2, 2.2), "north", rim_mat=joint, rim=0.4, depth=0.4)
    blob(body, (0, 32.6, 0.3), (3.4, 1.0, 1.8), arm, layers=1, ring=2)                      # collar

    # ------------------------------------------------------------------ arms: long, claw blades past the knee
    for side, sgn in (("left", 1), ("right", -1)):
        sh = (sgn * 4.6, 31.6, 0.2)
        el = (sgn * 5.4, 23.2, 0.6)
        wr = (sgn * 5.7, 15.4, 0.0)
        a = m.bone("arm_" + side, "body", sh)
        limb(a, [sh, el], [1.9, 1.6], joint, sub=2)
        blob(a, (sgn * 5.0, 31.8, 0.2), (2.0, 1.6, 1.9), arm, layers=2)                    # pauldron
        c = (sgn * 5.6, 30.6, 0.2)
        a.cube((1.0, 2.8, 3.6), c=c, mat=arm, rot=(0, 0, sgn * -18), piv=c)
        spike(a, (sgn * 5.6, 32.8, 0.4), (sgn * 6.9, 36.0, 1.4), 1.1, arm, n=2, bend=(sgn * 0.4, 0, 0))
        low = m.bone("arm_%s_lower" % side, "arm_" + side, el)
        blob(low, el, (0.95, 0.9, 0.95), joint, layers=1, ring=2)
        limb(low, [el, wr], [1.6, 1.3], joint, sub=1)
        rseg(low, lerp(el, wr, 0.25), lerp(el, wr, 0.85), 1.9, 1.8, arm, k=0.6)             # bracer
        blob(low, (wr[0], wr[1] - 0.6, wr[2]), (0.9, 1.0, 1.1), joint, layers=2, ring=2)   # hand
        for j, (fx, fz) in enumerate(((-0.55, -0.75), (0.0, -0.95), (0.55, -0.75), (sgn * 0.9, 0.5))):
            b0 = (wr[0] + fx * (1 if j < 3 else 1), wr[1] - 1.2, wr[2] + fz)
            L = 8.6 if j < 3 else 5.0
            spike(low, b0, (b0[0] + fx * 0.8, b0[1] - L, b0[2] + fz * 0.4 - 1.6), 0.75, claw, w1=0.25, n=3,
                  bend=(0, 0, -0.6))

    # ------------------------------------------------------------------ head: long beak-like mask
    head = m.bone("head", "body", (0, 33.4, 0))
    limb(head, [(0, 32.6, 0.3), (0, 35.0, 0.0)], [1.6, 1.4], joint)                          # neck
    blob(head, (0, 36.6, 0.2), (2.2, 2.4, 2.5), mask, layers=3)                              # cranium
    sn = [(0, 36.6, -1.8), (0, 35.9, -5.4), (0, 35.0, -8.8), (0, 34.2, -11.2)]
    limb(head, sn, [3.8, 2.8, 1.8, 0.8], mask, heights=[3.0, 2.2, 1.5, 0.8], k=0.75)
    rseg(head, (0, 38.4, -1.0), (0, 36.6, -9.0), 1.0, 0.8, mask, k=1.0)                    # ridge
    for sx in (-1, 1):
        rseg(head, (sx * 0.4, 38.0, -2.6), (sx * 2.2, 37.4, -1.2), 1.0, 0.7, mask, k=1.0)  # brow
        eye_socket(head, (sx * 1.35, 36.9, -3.4), (1.4, 0.6), EYE, yaw=-sx * 30, iris_frac=0.6, roll=sx * 10)
        rseg(head, (sx * 2.0, 36.0, -0.4), (sx * 1.6, 34.8, -3.8), 0.7, 1.4, mask, k=1.0)  # cheek
        pts = curve((sx * 1.4, 38.4, 0.6), (sx * 2.4, 40.0, 2.0), (sx * 3.0, 41.0, 3.6), (sx * 3.4, 41.4, 6.0), 3)
        for i in range(3):
            w = lerp(1.0, 0.4, i / 2)
            oseg(head, pts[i], pts[i + 1], w, w, mask, overlap=0.25 if i < 2 else 0.0)
        for i in range(4):                                                                   # upper teeth
            z = -3.6 - i * 1.4
            x = sx * lerp(1.3, 0.6, i / 3)
            spike(head, (x, 34.6 - 0.25 * i, z), (x, 33.6 - 0.25 * i, z), 0.45, teeth, n=1, w1=0.2)
    spike(head, (0, 38.6, -0.4), (0, 41.6, 2.6), 1.2, mask, n=2, h0=0.8)                   # crest
    jaw = m.bone("jaw", "head", (0, 34.6, -0.8))
    limb(jaw, [(0, 34.2, -1.2), (0, 33.4, -5.4), (0, 33.0, -8.6)], [2.6, 1.8, 0.9], mask,
         heights=[1.2, 1.0, 0.7], k=0.8)
    oseg(jaw, (0, 34.0, -2.0), (0, 33.6, -7.4), 1.6, 0.3, mouth)
    for sx in (-1, 1):
        for i in range(3):
            z = -3.0 - i * 1.5
            spike(jaw, (sx * lerp(0.9, 0.5, i / 2), 33.9, z), (sx * lerp(0.9, 0.5, i / 2), 34.7, z), 0.4, teeth, n=1,
                  w1=0.2)
    cero_marker(m, "jaw", (0, 34.0, -11.0))

    m.params.update(anims=shawlong_anims)
    return m


# ============================================================================= animations
def shawlong_anims(m):
    out = []
    Z = (0, 0, 0)

    # ---- idle: composed, upright; claws hang still, slight weight shift
    L = 3.6

    def idle(t):
        d = {}
        b = wave(t, L)
        put(d, "body", rot=(0.8 * b, 0, 0.6 * wave(t, L * 2)), pos=(0, 0.15 * b, 0))
        put(d, "head", rot=(-0.8 * b, 5 * wave(t, L * 2, 0.15), 0))
        put(d, "jaw", rot=(1.5 + 1.5 * wave(t, L, 0.3), 0, 0))
        for side, sg in (("left", 1), ("right", -1)):
            put(d, "arm_" + side, rot=(1.5 * wave(t, L, 0.1), 0, -sg * (2 + 0.8 * b)))
            put(d, "arm_%s_lower" % side, rot=(-5, 0, 0))
        return d
    out.append(clip(m, "misc.idle", L, True, idle, fps=10))

    # ---- walk: long measured strides, claws swinging
    L = 1.4

    def walk(t):
        d = {}
        biped_gait(d, t, L, leg=24, knee=34, arm=14, elbow=6)
        s, c = wave(t, L), wave(t, L, 0.25)
        put(d, "root", pos=(0, -0.4 * abs(s) + 0.2, 0))
        put(d, "body", rot=(3, 5 * s, 1.5 * c))
        put(d, "head", rot=(-3, -5 * s, -1.5 * c))
        return d
    out.append(clip(m, "move.walk", L, True, walk))

    # ---- strike: a long-reach thrust - draws the right claws back, lunges and stabs straight ahead
    L = 0.8
    arm = track([(0, Z), (0.28, (-30, 0, -10), "out"), (0.42, (-95, -5, 5), "in"), (0.55, (-92, -5, 5)), (L, Z)])
    low = track([(0, Z), (0.28, (-80, 0, 0), "out"), (0.42, (-2, 0, 0), "in"), (0.55, (-4, 0, 0)), (L, Z)])
    bod = track([(0, Z), (0.28, (-4, 22, 0), "out"), (0.42, (12, -18, 0), "in"), (0.55, (11, -16, 0)), (L, Z)])
    rp = track([(0, Z), (0.28, (0, 0, 1.0), "out"), (0.42, (0, -1.0, -3.0), "in"), (0.55, (0, -1.0, -3.0)), (L, Z)])
    ll = track([(0, Z), (0.42, (-30, 0, 0), "in"), (0.55, (-30, 0, 0)), (L, Z)])
    lr = track([(0, Z), (0.42, (20, 0, 0), "in"), (0.55, (20, 0, 0)), (L, Z)])

    def strike(t):
        d = {}
        put(d, "arm_right", rot=arm(t))
        put(d, "arm_right_lower", rot=low(t))
        put(d, "arm_left", rot=(15 * ramp(t, 0.1, 0.42) * (1 - ramp(t, 0.55, L)), 0, -10 * ramp(t, 0.1, 0.42)))
        put(d, "body", rot=bod(t))
        put(d, "head", rot=(-bod(t)[0] * 0.5, -bod(t)[1] * 0.6, 0))
        put(d, "jaw", rot=(2 + 18 * ramp(t, 0.2, 0.42) * (1 - ramp(t, 0.55, L)), 0, 0))
        put(d, "root", pos=rp(t))
        put(d, "leg_left", rot=ll(t))
        put(d, "leg_left_lower", rot=(-ll(t)[0] * 0.8, 0, 0))
        put(d, "leg_right", rot=lr(t))
        return d
    out.append(clip(m, "attack.strike", L, False, strike))

    # ---- cast: the beak opens, Cero charges at its tip, fired with a jolt
    L = 1.5
    hd = track([(0, Z), (0.35, (-14, 0, 0), "out"), (1.1, (-15, 0, 0)), (1.25, (8, 0, 0), "out"), (L, Z)])
    jw = track([(0, (2, 0, 0)), (0.35, (34, 0, 0), "out"), (1.1, (36, 0, 0)), (1.25, (40, 0, 0)), (L, (2, 0, 0))])
    arms = track([(0, Z), (0.35, (-15, 0, 25), "out"), (1.1, (-16, 0, 28)), (L, Z)])

    def cast(t):
        d = {}
        tr = 0.6 * math.sin(t * 55) if 0.4 < t < 1.1 else 0
        put(d, "head", rot=vadd(hd(t), (tr, tr, 0)))
        put(d, "jaw", rot=jw(t))
        put(d, "body", rot=(-hd(t)[0] * 0.2, 0, 0))
        a = arms(t)
        put(d, "arm_left", rot=(a[0], 0, -a[2]))
        put(d, "arm_right", rot=(a[0], 0, a[2]))
        return d
    out.append(clip(m, "attack.cast", L, False, cast))

    # ---- special: both claw sets raised wide, then a crossing double slash with a lunge
    L = 1.2
    arms = track([(0, Z), (0.4, (-150, 0, 40), "out"), (0.5, (-155, 0, 42)), (0.66, (-60, 0, -25), "in"),
                  (0.85, (-50, 0, -22)), (L, Z)])
    low = track([(0, Z), (0.4, (-40, 0, 0), "out"), (0.66, (0, 0, 0), "in"), (L, Z)])
    bod = track([(0, Z), (0.4, (-12, 0, 0), "out"), (0.66, (18, 0, 0), "in"), (0.85, (16, 0, 0)), (L, Z)])
    rp = track([(0, Z), (0.4, (0, 0.5, 1.5), "out"), (0.66, (0, -1.5, -5.0), "in"), (0.85, (0, -1.5, -5.0)), (L, Z)])

    def special(t):
        d = {}
        a, lo = arms(t), low(t)
        put(d, "arm_left", rot=(a[0], 0, -a[2]))
        put(d, "arm_right", rot=(a[0] + 4, 0, a[2]))
        put(d, "arm_left_lower", rot=lo)
        put(d, "arm_right_lower", rot=lo)
        put(d, "body", rot=bod(t))
        put(d, "head", rot=(-bod(t)[0] * 0.6, 0, 0))
        put(d, "jaw", rot=(2 + 25 * ramp(t, 0.3, 0.66) * (1 - ramp(t, 0.85, L)), 0, 0))
        put(d, "root", pos=rp(t))
        k = ramp(t, 0.4, 0.66) * (1 - ramp(t, 0.85, L))
        put(d, "leg_left", rot=(-35 * k, 0, 0))
        put(d, "leg_left_lower", rot=(30 * k, 0, 0))
        put(d, "leg_right", rot=(25 * k, 0, 0))
        put(d, "leg_right_lower", rot=(15 * k, 0, 0))
        return d
    out.append(clip(m, "attack.special", L, False, special))

    # ---- hurt
    L = 0.4
    f = track([(0, (0,)), (0.1, (1,), "out"), (L, (0,))])

    def hurt(t):
        k = f(t)[0]
        d = {}
        put(d, "body", rot=(-8 * k, 6 * k, 0))
        put(d, "head", rot=(-12 * k, 10 * k, 0))
        put(d, "jaw", rot=(2 + 18 * k, 0, 0))
        put(d, "arm_left", rot=(-15 * k, 0, -10 * k))
        put(d, "arm_right", rot=(-15 * k, 0, 10 * k))
        put(d, "root", pos=(0, 0, 1.0 * k))
        return d
    out.append(clip(m, "misc.hurt", L, False, hurt))

    # ---- roar: head back, beak open, claws spread out to the sides
    L = 1.8
    hd = track([(0, Z), (0.45, (-32, 0, 0), "out"), (1.35, (-34, 0, 0)), (L, Z)])
    jw = track([(0, (2, 0, 0)), (0.45, (40, 0, 0), "out"), (1.35, (42, 0, 0)), (L, (2, 0, 0))])
    arms = track([(0, Z), (0.45, (-20, 0, 50), "out"), (1.35, (-22, 0, 54)), (L, Z)])

    def roar(t):
        d = {}
        tr = 0.6 * math.sin(t * 45) if 0.45 < t < 1.35 else 0
        put(d, "head", rot=vadd(hd(t), (tr, 0, tr)))
        put(d, "jaw", rot=jw(t))
        put(d, "body", rot=(hd(t)[0] * 0.2, 0, 0))
        a = arms(t)
        put(d, "arm_left", rot=(a[0], 0, -a[2]))
        put(d, "arm_right", rot=(a[0], 0, a[2]))
        put(d, "arm_left_lower", rot=(-20 * a[2] / 54, 0, 0))
        put(d, "arm_right_lower", rot=(-20 * a[2] / 54, 0, 0))
        return d
    out.append(clip(m, "misc.roar", L, False, roar))

    # ---- die: stiffens, drops to the knees, topples forward
    L = 1.8
    bod = track([(0, Z), (0.35, (-12, 0, 3), "out"), (0.9, (12, 0, 0)), (1.45, (75, 0, 0), "in"), (L, (70, 0, 0), "bounce")])
    hd = track([(0, Z), (0.35, (-20, 8, 0), "out"), (1.1, (10, 0, 0)), (L, (20, 0, 12), "bounce")])
    legs = track([(0, Z), (0.35, (-6, 0, 0)), (0.9, (-75, 0, 0), "in"), (L, (-85, 0, 0), "out")])
    legl = track([(0, Z), (0.9, (100, 0, 0), "in"), (L, (110, 0, 0), "out")])
    rp = track([(0, Z), (0.9, (0, -9.0, 0), "in"), (L, (0, -10.5, -1), "bounce")])
    arms = track([(0, Z), (0.35, (-30, 0, 15), "out"), (1.0, (0, 0, 6)), (1.45, (-70, 0, 12), "in"), (L, (-75, 0, 14))])

    def die(t):
        d = {}
        put(d, "body", rot=bod(t))
        put(d, "head", rot=hd(t))
        put(d, "jaw", rot=(2 + 25 * ramp(t, 0, 0.35), 0, 0))
        put(d, "leg_left", rot=legs(t))
        put(d, "leg_right", rot=vadd(legs(t), (6, 0, 0)))
        put(d, "leg_left_lower", rot=legl(t))
        put(d, "leg_right_lower", rot=legl(t))
        put(d, "root", pos=rp(t))
        a = arms(t)
        put(d, "arm_left", rot=(a[0], 0, -a[2]))
        put(d, "arm_right", rot=(a[0], 0, a[2]))
        return d
    out.append(clip(m, "misc.die", L, "hold", die))
    return out
