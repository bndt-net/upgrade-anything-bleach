"""Shrieker (second generation): a squat, pot-bellied flier.

A round olive body with no neck - the white mask sits on the upper front of the body like a face on a ball - on
short bowed legs with three-toed claws and small clawed arms. Bat wings on its back. The mask is all grin: a wide
mouth of pointed teeth across its whole width, narrow yellow eyes under a frowning brow and a dark tuft of hair
standing on top. Leeches (the exploding ones it throws) cling to its shoulders and back. Hollow hole in the belly.
Hitbox 1.4 x 1.6 blocks (22.4 x 25.6 px); the wings reach outside it.
Bones: root, body, head, jaw, cero, arm_*(_lower), leg_*(_lower), wing_left/right(+_outer), tuft.
"""
import math

from geo import Model
from parts import hole, cero_marker
from registry import mob
from sculpt import blob, limb, spike, rseg, oseg, smat, plate, curve, fan, lerp, vadd
from anims2 import track, put, clip, follow, wave
from kit_hollow import eye_socket, biped_gait, ramp

EYE = "#ffd23a"


@mob("shrieker")
def shrieker():
    m = Model("shrieker", density=2.2, tex_max=512, rig="winged")
    skin = smat(m, "skin", "#6b6a3a", light="#868553", dark="#52512b", edge="#2c2b16", style="hide", mottle=0.06)
    skin_dk = smat(m, "skin_dk", "#4d4c29", light="#65643a", dark="#3a391e", edge="#1c1b0e", style="hide")
    mask = smat(m, "mask", "#ebe7da", light="#fcfaf2", dark="#c6bfae", edge="#867e70", style="ivory", ao=0.08, curve=0.05)
    teeth = smat(m, "teeth", "#f4f1e7", light="#ffffff", dark="#d2ccbc", edge="#948c7e", style="ivory", ao=0.0)
    claw = smat(m, "claw", "#d8d0bf", light="#eee8da", dark="#a89e8a", edge="#625a4c", style="ivory")
    tuftm = smat(m, "tuft", "#22201a", light="#3a372d", dark="#16140f", edge="#0a0907", style="shag")
    leech = smat(m, "leech", "#5a2f4e", light="#7a4469", dark="#42213a", edge="#20101c", style="hide")
    bonec = smat(m, "wbone", "#4b4a2a", light="#64633b", dark="#36351e", edge="#1a1a0e", style="soft")
    memb = smat(m, "memb", "#3d3c25", light="#4f4e31", dark="#2e2d1b", edge="#16150d", style="soft", noise=0.01, ao=0.0,
                hl=0.0, curve=0.0, hgrad=0.0)
    mouth = m.mat("mouth", "#2a1014", style="flat")

    # ------------------------------------------------------------------ legs: short, bowed
    for side, sgn in (("left", 1), ("right", -1)):
        hip, kn, an = (sgn * 3.4, 7.4, 1.0), (sgn * 4.8, 4.2, -0.6), (sgn * 4.4, 1.4, 0.6)
        leg = m.bone("leg_" + side, "root", hip)
        limb(leg, [hip, kn], [3.2, 2.4], skin)
        low = m.bone("leg_%s_lower" % side, "leg_" + side, kn)
        limb(low, [kn, an], [2.2, 1.7], skin)
        blob(low, (sgn * 4.4, 0.8, -0.2), (1.4, 0.8, 1.6), skin_dk, layers=1, ring=2)
        for dx in (-1.0, 0.0, 1.0):
            spike(low, (sgn * 4.4 + dx * 0.7, 0.8, -1.4), (sgn * 4.4 + dx * 1.2, 0.1, -3.6), 0.7, claw, n=2)

    # ------------------------------------------------------------------ body: a round pot belly
    body = m.bone("body", "root", (0, 8.0, 1.0))
    blob(body, (0, 12.6, 1.0), (6.6, 6.4, 6.0), skin, layers=5)
    blob(body, (0, 10.2, -2.8), (4.6, 3.6, 2.6), skin_dk, layers=2, ring=2)             # belly
    hole(body, (0, 9.8, -5.3), (2.6, 2.6), "north", rim_mat=skin, rim=0.5, depth=0.5)
    # leeches clinging to shoulders and back
    for i, (x, y, z, a) in enumerate(((4.6, 17.0, 2.0, 30), (-4.8, 16.4, 3.0, -30), (1.6, 17.6, 5.4, 10),
                                     (-2.0, 14.0, 6.6, -10), (5.4, 12.0, 4.6, 60))):
        c = (x, y, z)
        blob(body, c, (1.2, 1.0, 1.8), leech, layers=2, ring=2, rot=(20, a, 0))
        spike(body, vadd(c, (0, 0, 1.4)), vadd(c, (math.sin(math.radians(a)) * 1.6, -0.6, 3.0)), 0.9, leech, n=1)

    # ------------------------------------------------------------------ head: mask on the upper front + tuft
    head = m.bone("head", "body", (0, 15.0, -1.0))
    plate(head, (0, 16.6, -4.6), 11.4, 8.6, 2.0, mask, layers=6, bulge=1.4)
    rseg(head, (-5.2, 20.0, -5.4), (5.2, 20.0, -5.4), 1.4, 1.2, mask, k=0.8)          # frowning brow
    for sx in (-1, 1):
        rseg(head, (sx * 0.4, 19.0, -6.8), (sx * 3.6, 20.2, -6.2), 1.4, 1.2, mask, k=0.8)
        eye_socket(head, (sx * 2.4, 18.6, -7.0), (2.6, 1.0), EYE, yaw=-sx * 12, iris_frac=0.45, roll=sx * 14)
        rseg(head, (sx * 5.6, 19.0, -3.6), (sx * 5.2, 13.6, -3.4), 1.2, 2.6, mask, k=1.0)   # cheek
    # wide grin with upper teeth
    gy = lambda x: 15.4 + 0.07 * x * x
    for i in range(10):
        x0, x1 = -5.0 + i, -4.0 + i
        oseg(head, (x0, gy(x0), -7.0 + 0.05 * x0 * x0), (x1, gy(x1), -7.0 + 0.05 * x1 * x1), 0.6, 1.8, mouth,
             overlap=0.3, dens=2.0)
    for i in range(9):
        x = -4.0 + i
        spike(head, (x, gy(x) + 0.6, -7.4 + 0.05 * x * x), (x, gy(x) - 1.0, -7.5 + 0.05 * x * x), 0.8, teeth, n=1, w1=0.25)
    tuft = m.bone("tuft", "head", (0, 20.6, -1.0))
    for i, (dx, dz, a) in enumerate(((0, -2.4, 0), (-1.6, -1.0, -20), (1.6, -1.0, 20), (-0.8, 0.8, -10), (0.9, 0.6, 12),
                                    (0, 2.2, 0))):
        base = (dx, 19.4, dz - 1.0)
        tip = (dx + math.sin(math.radians(a)) * 4.0, 24.6 - abs(dx) * 0.6, dz + 1.4)
        spike(tuft, base, tip, 1.6, tuftm, n=2, bend=(0, 0, 0.8))
    jaw = m.bone("jaw", "head", (0, 14.6, -2.0))
    plate(jaw, (0, 13.0, -4.6), 9.6, 2.8, 1.8, mask, layers=2, bulge=1.0)
    for i in range(8):
        x = -3.5 + i
        spike(jaw, (x, gy(x) - 2.0, -6.6 + 0.05 * x * x), (x, gy(x) - 0.6, -6.8 + 0.05 * x * x), 0.7, teeth, n=1, w1=0.25)
    cero_marker(m, "jaw", (0, 14.6, -9.0))

    # ------------------------------------------------------------------ small clawed arms
    for side, sgn in (("left", 1), ("right", -1)):
        sh, el, wr = (sgn * 6.0, 13.6, -1.2), (sgn * 7.6, 10.0, -3.0), (sgn * 7.2, 7.4, -5.0)
        a = m.bone("arm_" + side, "body", sh)
        limb(a, [sh, el], [2.4, 1.9], skin)
        low = m.bone("arm_%s_lower" % side, "arm_" + side, el)
        limb(low, [el, wr], [1.9, 1.5], skin)
        for dz in (-0.6, 0.0, 0.6):
            spike(low, (wr[0] + dz, wr[1] - 0.4, wr[2] - 0.4), (wr[0] + dz * 1.4, wr[1] - 2.6, wr[2] - 1.6), 0.6, claw, n=1)

    # ------------------------------------------------------------------ bat wings
    for side, sgn in (("left", 1), ("right", -1)):
        S = (sgn * 3.0, 16.6, 5.2)
        z = S[2] + 0.2

        def P(u, v):
            return (S[0] + sgn * u, S[1] + v, z)
        E, W = P(4.6, 3.0), P(9.0, 4.0)
        wing = m.bone("wing_" + side, "body", S, rot=(0, -22 * sgn, -8 * sgn))
        rseg(wing, S, E, 1.3, 1.3, bonec, k=0.7, overlap=0.4)
        rseg(wing, E, W, 1.0, 1.0, bonec, k=0.7, overlap=0.3)
        fingers = [(30, 7.5), (-10, 9.5), (-50, 9.0), (-85, 7.0)]

        def tip(a, L, frac=1.0):
            r = math.radians(a)
            return (W[0] + sgn * math.cos(r) * L * frac, W[1] + math.sin(r) * L * frac, z)
        tips = [tip(a, L) for a, L in fingers]
        spike(wing, W, tips[3], 0.7, bonec, w1=0.3, n=2)
        B = P(0.4, -6.0)
        fan(wing, (W[0], W[1]), [(tips[3][0], tips[3][1]), (B[0], B[1]), (S[0], S[1] - 0.6), (E[0], E[1])], z - 0.05,
            memb, n=5, scallop=[0.3, 0.0, 0.0], dens=0.6)
        outer = m.bone("wing_%s_outer" % side, "wing_" + side, W, rot=(0, 0, -8 * sgn))
        blob(outer, W, (0.7, 0.7, 0.7), bonec, layers=1, ring=2)
        spike(outer, W, vadd(W, (sgn * -0.3, 1.8, 0)), 0.6, claw, n=1)
        for (a, L), tp_ in zip(fingers[:3], tips[:3]):
            spike(outer, W, tp_, 0.6, bonec, w1=0.25, n=2)
        for i, (p, q, sc) in enumerate([(tips[0], tips[1], 0.25), (tips[1], tips[2], 0.3), (tips[2], tips[3], 0.3)]):
            fan(outer, (W[0], W[1]), [(p[0], p[1]), (q[0], q[1])], z + (0.04 if i % 2 else 0.0), memb, n=3,
                scallop=[sc], dens=0.6)

    m.params.update(anims=shrieker_anims)
    return m


# ============================================================================= animations
def shrieker_anims(m):
    out = []
    Z = (0, 0, 0)

    def wings(d, open_, flap=0.0, fold=0.0):
        for side, sg in (("left", 1), ("right", -1)):
            put(d, "wing_" + side, rot=(0, sg * (12 * fold - 6 * open_), -sg * (12 * open_ + 38 * flap)))
            put(d, "wing_%s_outer" % side, rot=(0, sg * 25 * fold, -sg * (8 * open_ + 24 * flap)))

    # ---- idle: the belly heaves, wings twitch half-folded, the grin chatters now and then
    L = 2.6

    def idle(t):
        d = {}
        b = wave(t, L)
        put(d, "body", scl=(1 + 0.025 * b, 1 - 0.02 * b, 1 + 0.025 * b))
        put(d, "head", rot=(-1.5 * b, 4 * wave(t, L * 2, 0.2), 2 * wave(t, L, 0.4)))
        put(d, "jaw", rot=(3 + 8 * abs(math.sin(t * 22)) * (1 if 1.6 < t < 1.9 else 0), 0, 0))
        put(d, "tuft", rot=(3 * wave(t, L, -0.2), 0, 4 * wave(t, L, -0.3)))
        wings(d, 0.2 * wave(t, L, 0.1), 0.06 * max(0, wave(t, L, 0.5)) ** 4, fold=0.5)
        for side, sg in (("left", 1), ("right", -1)):
            put(d, "arm_" + side, rot=(-6 + 3 * wave(t, L, 0.1), 0, -sg * 2))
        return d
    out.append(clip(m, "misc.idle", L, True, idle, fps=10))

    # ---- walk: a waddle on its short legs, rocking side to side
    L = 0.8

    def walk(t):
        d = {}
        biped_gait(d, t, L, leg=30, knee=30, arm=10, elbow=6)
        s = wave(t, L)
        put(d, "body", rot=(2, 4 * s, 7 * s), pos=(0, 0.6 * abs(s), 0))
        put(d, "head", rot=(0, 0, -3 * s))
        put(d, "tuft", rot=(0, 0, 8 * wave(t, L, -0.1)))
        wings(d, -0.1, 0.0, fold=0.7)
        return d
    out.append(clip(m, "move.walk", L, True, walk))

    # ---- fly: fast wing beats, legs tucked up, body bobbing
    L = 0.5

    def fly(t):
        d = {}
        s = wave(t, L)
        put(d, "root", pos=(0, 1.0 * wave(t, L, 0.3), 0))
        put(d, "body", rot=(10 + 3 * wave(t, L, 0.25), 0, 0))
        put(d, "head", rot=(-8, 0, 0))
        for side in ("left", "right"):
            put(d, "leg_" + side, rot=(30, 0, 0))
            put(d, "leg_%s_lower" % side, rot=(-20, 0, 0))
            put(d, "arm_" + side, rot=(-20, 0, 0))
        for side, sg in (("left", 1), ("right", -1)):
            put(d, "wing_" + side, rot=(0, sg * 8 * wave(t, L, 0.25), -sg * (18 + 45 * s)))
            put(d, "wing_%s_outer" % side, rot=(0, 0, -sg * (6 + 30 * wave(t, L, -0.12))))
        put(d, "tuft", rot=(12, 0, 0))
        return d
    out.append(clip(m, "move.fly", L, True, fly))

    # ---- strike: hops forward into a two-claw rake and a snap of the grin
    L = 0.7
    arms = track([(0, Z), (0.25, (-90, 0, 30), "out"), (0.4, (-10, 0, -10), "in"), (L, Z)])
    rp = track([(0, Z), (0.25, (0, 2.0, 0), "out"), (0.4, (0, 0, -3.0), "in"), (0.5, (0, 0, -3.0)), (L, Z)])
    jw = track([(0, (3, 0, 0)), (0.25, (40, 0, 0), "out"), (0.42, (0, 0, 0), "in"), (L, (3, 0, 0))])

    def strike(t):
        d = {}
        a = arms(t)
        put(d, "arm_left", rot=(a[0], 0, -a[2]))
        put(d, "arm_right", rot=(a[0], 0, a[2]))
        put(d, "root", pos=rp(t))
        put(d, "jaw", rot=jw(t))
        put(d, "body", rot=(10 * ramp(t, 0.25, 0.4) * (1 - ramp(t, 0.5, L)), 0, 0))
        wings(d, 0.8 * ramp(t, 0, 0.25) * (1 - ramp(t, 0.4, L)), 0)
        return d
    out.append(clip(m, "attack.strike", L, False, strike))

    # ---- cast: plucks a leech off its shoulder and lobs it overhand
    L = 1.1
    arm = track([(0, Z), (0.35, (-150, 0, -20), "out"), (0.5, (-160, 0, -25)), (0.68, (-40, 0, 10), "in"), (0.8, (-30, 0, 10)),
                 (L, Z)])
    low = track([(0, Z), (0.35, (-70, 0, 0), "out"), (0.5, (-80, 0, 0)), (0.68, (0, 0, 0), "in"), (L, Z)])
    bod = track([(0, Z), (0.5, (-10, 15, 0), "out"), (0.68, (10, -15, 0), "in"), (L, Z)])

    def cast(t):
        d = {}
        put(d, "arm_right", rot=arm(t))
        put(d, "arm_right_lower", rot=low(t))
        put(d, "body", rot=bod(t))
        put(d, "jaw", rot=(3 + 25 * ramp(t, 0.55, 0.7) * (1 - ramp(t, 0.85, L)), 0, 0))
        wings(d, 0.5 * ramp(t, 0.4, 0.68) * (1 - ramp(t, 0.8, L)), 0, fold=0.4)
        return d
    out.append(clip(m, "attack.cast", L, False, cast))

    # ---- special: the shriek - wings flare wide, the grin gapes, the whole body shakes
    L = 1.5
    k_ = track([(0, (0,)), (0.35, (1,), "back"), (1.15, (1,)), (L, (0,))])

    def special(t):
        d = {}
        k = k_(t)[0]
        sh = math.sin(t * 70) * k
        put(d, "body", rot=(-10 * k, 0, 1.5 * sh), scl=(1 + 0.04 * k, 1 + 0.04 * k, 1 + 0.04 * k))
        put(d, "head", rot=(-12 * k + sh, 0, 0))
        put(d, "jaw", rot=(3 + 45 * k, 0, 0))
        put(d, "tuft", rot=(-20 * k, 0, 2 * sh))
        wings(d, 1.6 * k, 0.1 * sh)
        for side, sg in (("left", 1), ("right", -1)):
            put(d, "arm_" + side, rot=(-30 * k, 0, -sg * 40 * k))
        return d
    out.append(clip(m, "attack.special", L, False, special))

    # ---- hurt
    L = 0.35
    f = track([(0, (0,)), (0.08, (1,), "out"), (L, (0,))])

    def hurt(t):
        k = f(t)[0]
        d = {}
        put(d, "body", rot=(-12 * k, 8 * k, 6 * k), scl=(1 + 0.05 * k, 1 - 0.06 * k, 1 + 0.05 * k))
        put(d, "jaw", rot=(3 + 25 * k, 0, 0))
        wings(d, 0.8 * k, 0)
        return d
    out.append(clip(m, "misc.hurt", L, False, hurt))

    # ---- die: wings crumple, it tips over backwards onto its round back
    L = 1.5
    rr = track([(0, Z), (0.3, (8, 0, 4), "out"), (1.0, (-85, 0, 10), "in"), (L, (-80, 0, 10), "bounce")])
    rp = track([(0, Z), (1.0, (0, 2.0, 3.0), "in"), (L, (0, 2.0, 3.0))])

    def die(t):
        d = {}
        put(d, "root", rot=rr(t), pos=rp(t))
        put(d, "jaw", rot=(3 + 35 * ramp(t, 0, 0.3), 0, 0))
        k = ramp(t, 0.3, 1.1)
        wings(d, -0.6 * k, 0, fold=1.2 * k)
        for side, sg in (("left", 1), ("right", -1)):
            put(d, "leg_" + side, rot=(-40 * k, 0, -sg * 10 * k))
            put(d, "arm_" + side, rot=(-50 * k, 0, -sg * 30 * k))
        return d
    out.append(clip(m, "misc.die", L, "hold", die))
    return out
