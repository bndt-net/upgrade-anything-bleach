"""Grimmjow, Adjuchas form (second generation): the white armoured panther.

Preserved from the first-generation design (approved by the owner): a lean white panther standing level, the
head carried forward at shoulder height, armour plates on the chest, back and shoulders (with a backward spike on
each shoulder), a ridge of small spines along the back, a blue-grey seam stripe down each flank, a Hollow hole on
each flank, pale blue eyes, small upright ears, dark claws, and a long tail.
New finish: a deep chest and a tucked-up waist, tapered legs with real paws, a sculpted cat skull mask (brow,
cheek plates, muzzle, separate jaw with fangs), segmented armour that follows the curve of the back.
Hitbox 1.4 x 1.4 blocks (22.4 px). Bones: root, body, neck, head, jaw, cero, ear_left/right,
leg_front_*/leg_back_* (+_lower), tail_1..7.
"""
import math

from geo import Model
from parts import hole, cero_marker
from registry import mob
from sculpt import blob, limb, spike, rseg, oseg, smat, curve, lerp, vadd
from anims2 import track, put, clip, follow, wave
from kit_hollow import chain_bones, paw, eye_socket, sway, quad_gait, ramp

BLUE = "#9fe8ff"


@mob("adjuchas_grimmjow")
def grimmjow():
    m = Model("adjuchas_grimmjow", density=2.4, tex_max=512, rig="quadruped")
    hide = smat(m, "hide", "#dcd9d0", light="#f1efe9", dark="#b5b0a4", edge="#77726a", style="soft", ao=0.18)
    arm = smat(m, "armour", "#ece9e0", light="#fdfcf8", dark="#c8c3b5", edge="#878174", style="ivory", ao=0.12)
    mask = smat(m, "mask", "#efece4", light="#fefdf9", dark="#cbc5b8", edge="#8a8376", style="ivory", ao=0.08,
                curve=0.06)
    seam = smat(m, "seam", "#4f5e70", light="#6a7b8e", dark="#3a4552", edge="#2c343d", style="soft")
    claw = smat(m, "claw", "#2a2c33", light="#4a4e57", dark="#1b1c21", edge="#0d0e11", style="soft")
    teeth = smat(m, "teeth", "#f6f3ea", light="#ffffff", dark="#d3cdbe", edge="#958d7f", style="ivory", ao=0.0)
    mouth = m.mat("mouth", "#2a141a", style="flat")

    # ------------------------------------------------------------------ torso: deep chest, tucked waist
    body = m.bone("body", "root", (0, 12.5, 0))
    blob(body, (0, 11.6, -5.6), (4.4, 4.3, 5.0), hide, layers=4)                      # chest
    blob(body, (0, 12.6, 2.0), (3.5, 3.1, 4.8), hide, layers=3, ring=2)               # waist
    blob(body, (0, 12.4, 8.6), (4.1, 4.0, 4.0), hide, layers=3)                      # haunches
    blob(body, (0, 9.4, -7.4), (3.2, 2.6, 2.8), arm, layers=2, ring=2)              # chest plate
    # armour along the back: overlapping curved plates, each with a small spine
    for i in range(7):
        z = -9.0 + i * 3.0
        y = 15.9 - 0.9 * math.sin(math.pi * (i + 0.5) / 7) * 0 + (0.4 if i < 2 else 0.0) - 0.25 * max(0, i - 4)
        w = 8.6 - 0.5 * abs(i - 1.5)
        tilt = -6 + i * 2.5
        c = (0, y, z)
        body.cube((w, 1.3, 3.4), c=c, mat=arm, rot=(tilt, 0, 0), piv=c)
        body.cube((w - 2.4, 1.0, 3.0), c=(0, y + 0.8, z + 0.2), mat=arm, rot=(tilt, 0, 0), piv=c)
        spike(body, (0, y + 1.0, z + 0.3), (0, y + 2.6 - 0.15 * i, z + 1.8), 1.0, arm, n=1, h0=1.4)
    for sx in (-1, 1):
        # side skirts of the back armour
        for i in range(3):
            z = -6.5 + i * 5.0
            c = (sx * 3.9, 13.8 - 0.2 * i, z)
            body.cube((1.0, 2.6, 4.6), c=c, mat=arm, rot=(0, 0, sx * -22), piv=c)
        # flank seam stripe, shoulder to haunch
        oseg(body, (sx * 4.45, 11.4, -7.5), (sx * 3.75, 12.2, 1.0), 0.5, 1.1, seam)
        oseg(body, (sx * 3.75, 12.2, 1.0), (sx * 4.3, 11.6, 9.0), 0.5, 1.1, seam)
        hole(body, (sx * 3.8, 13.6, 3.6), (2.4, 2.4), "west" if sx > 0 else "east", rim_mat=arm, rim=0.4, depth=0.4)

    # ------------------------------------------------------------------ neck + head: cat skull mask
    neck = m.bone("neck", "body", (0, 13.4, -9.0))
    limb(neck, [(0, 12.8, -8.6), (0, 15.0, -12.8)], [4.4, 3.8], hide, heights=[4.6, 3.8])
    rseg(neck, (0, 15.6, -9.0), (0, 16.9, -12.8), 3.6, 1.0, arm, k=1.0)                # neck armour
    head = m.bone("head", "neck", (0, 15.6, -13.0))
    blob(head, (0, 16.6, -15.8), (3.1, 2.6, 3.0), mask, layers=3)                     # cranium
    limb(head, [(0, 16.0, -17.6), (0, 15.4, -21.4)], [4.4, 3.2], mask, heights=[3.0, 2.2], k=0.75)   # muzzle
    rseg(head, (0, 18.3, -14.0), (0, 17.0, -20.6), 1.4, 0.8, mask, k=1.0)             # nose ridge
    head.cube((1.4, 0.8, 0.5), c=(0, 16.2, -22.4), mat=mouth, dens=3.0)             # nose
    for sx in (-1, 1):
        rseg(head, (sx * 0.8, 18.4, -18.0), (sx * 3.2, 18.0, -16.0), 1.2, 0.9, mask, k=0.8)    # brow
        rseg(head, (sx * 3.0, 16.6, -14.0), (sx * 2.4, 15.0, -18.8), 0.9, 2.2, mask, k=1.0)    # cheek plate
        eye_socket(head, (sx * 1.9, 17.2, -18.3), (1.8, 1.1), BLUE, yaw=-sx * 22, iris_frac=0.55)
        ear = m.bone("ear_" + ("left" if sx > 0 else "right"), "head", (sx * 2.0, 18.4, -15.0))
        spike(ear, (sx * 2.0, 18.2, -15.0), (sx * 2.9, 21.2, -14.0), 1.6, mask, n=2, h0=1.0)
        # upper fangs and teeth along the muzzle
        spike(head, (sx * 1.1, 14.6, -21.2), (sx * 1.1, 12.9, -21.4), 0.7, teeth, n=1, w1=0.25)
        for i in range(3):
            z = -18.0 - i * 1.0
            spike(head, (sx * 1.6, 14.8, z), (sx * 1.6, 14.0, z), 0.5, teeth, n=1, w1=0.25)
    oseg(head, (0, 14.7, -17.0), (0, 14.6, -21.6), 3.0, 0.4, mouth)                   # palate
    jaw = m.bone("jaw", "head", (0, 15.0, -15.0))
    limb(jaw, [(0, 14.2, -15.5), (0, 13.8, -21.0)], [3.6, 2.4], mask, heights=[1.6, 1.2], k=0.8)
    for sx in (-1, 1):
        for i in range(3):
            z = -17.6 - i * 1.1
            spike(jaw, (sx * 1.2, 14.4, z), (sx * 1.2, 15.2 + (0.4 if i == 2 else 0), z), 0.5, teeth, n=1, w1=0.25)
    cero_marker(m, "jaw", (0, 15.0, -23.0))

    # ------------------------------------------------------------------ legs: tapered, with paws
    for side, sgn in (("left", 1), ("right", -1)):
        sh = (sgn * 3.3, 12.2, -6.6)
        el = (sgn * 3.4, 6.8, -5.4)
        wr = (sgn * 3.3, 2.0, -6.4)
        leg = m.bone("leg_front_" + side, "body", sh)
        blob(leg, (sgn * 3.5, 11.0, -6.2), (1.9, 2.8, 2.4), hide, layers=2, ring=2)       # shoulder muscle
        limb(leg, [sh, el], [3.0, 2.3], hide, sub=1)
        c = (sgn * 4.1, 12.6, -6.6)
        leg.cube((1.4, 3.6, 3.8), c=c, mat=arm, rot=(0, 0, sgn * -14), piv=c)          # pauldron
        spike(leg, (sgn * 4.3, 13.6, -6.0), (sgn * 5.4, 15.6, -2.6), 1.2, arm, n=2)     # shoulder spike
        low = m.bone("leg_front_%s_lower" % side, "leg_front_" + side, el)
        limb(low, [el, wr], [2.2, 1.7], hide, sub=1)
        oseg(low, lerp(el, wr, 0.15), lerp(el, wr, 0.7), 2.4, 2.0, arm)                  # bracer
        paw(low, (sgn * 3.3, 1.0, -7.2), hide, claw, w=2.6, h=1.8, d=3.0, claw_len=1.4, claw_w=0.6)

        hip = (sgn * 3.3, 13.4, 9.0)
        kn = (sgn * 3.6, 8.2, 6.6)
        hk = (sgn * 3.5, 4.4, 10.6)
        back = m.bone("leg_back_" + side, "body", hip)
        blob(back, (sgn * 3.4, 11.0, 8.4), (2.2, 3.6, 3.2), hide, layers=3, ring=2)       # thigh
        limb(back, [hip, kn], [3.0, 2.4], hide)
        lowb = m.bone("leg_back_%s_lower" % side, "leg_back_" + side, kn)
        limb(lowb, [kn, hk], [2.2, 1.8], hide)
        limb(lowb, [hk, (sgn * 3.4, 1.6, 9.8)], [1.8, 1.6], hide)
        rseg(lowb, lerp(kn, hk, 0.1), lerp(kn, hk, 0.8), 2.4, 1.0, arm, k=1.0)          # shin plate
        paw(lowb, (sgn * 3.4, 1.0, 9.2), hide, claw, w=2.4, h=1.8, d=2.8, claw_len=1.3, claw_w=0.55)

    # ------------------------------------------------------------------ tail: long, lifting then drooping
    pts = curve((0, 14.4, 11.6), (0, 14.0, 18.0), (0, 9.0, 22.0), (0, 8.0, 30.0), 7)
    chain_bones(m, "tail", "body", pts, [1.9, 1.7, 1.5, 1.3, 1.1, 0.9, 1.1], hide,
                mats=[hide] * 6 + [arm])

    m.params.update(anims=grimmjow_anims)
    return m


# ============================================================================= animations
def grimmjow_anims(m):
    out = []
    Z = (0, 0, 0)
    tail = ["tail_%d" % i for i in range(1, 8)]
    ears = ["ear_left", "ear_right"]

    # ---- idle: slow breathing, prowling look around, tail tip flicking
    L = 3.2

    def idle(t):
        d = {}
        b = wave(t, L)
        put(d, "body", rot=(0.8 * b, 0, 0), scl=(1 + 0.015 * b, 1 + 0.015 * b, 1))
        put(d, "neck", rot=(-1.5 * b, 6 * wave(t, L * 2, 0.1), 0))
        put(d, "head", rot=(1.0 * b, 4 * wave(t, L * 2, 0.15), 2 * wave(t, L, 0.3)))
        put(d, "jaw", rot=(2 + 1.5 * b, 0, 0))
        flick = max(0, wave(t, L, 0.7)) ** 4
        put(d, "ear_left", rot=(-12 * flick, 0, 0))
        sway(d, tail, t, L, amp=(2, 7, 0), phase=-0.09, grow=0.2, base=(-4, 0, 0))
        return d
    out.append(clip(m, "misc.idle", L, True, idle, fps=10))

    # ---- walk (chase): a bounding run, spine flexing, head held steady on the prey
    L = 0.6

    def walk(t):
        d = {}
        quad_gait(d, t, L, "bound", amp=34, knee=40, back_amp=30, back_knee=36)
        flex = wave(t, L, 0.25)
        put(d, "body", rot=(5 * flex, 0, 0), pos=(0, 0.9 * abs(wave(t, L, 0.1)), 0))
        put(d, "neck", rot=(-5 * flex, 0, 0))
        put(d, "head", rot=(-2 * flex, 0, 0))
        put(d, "jaw", rot=(6 + 3 * abs(flex), 0, 0))
        put(d, "ear_left", rot=(15, 0, 0))
        put(d, "ear_right", rot=(15, 0, 0))
        sway(d, tail, t, L, amp=(6, 3, 0), phase=-0.08, grow=0.15, base=(4, 0, 0))
        return d
    out.append(clip(m, "move.walk", L, True, walk))

    # ---- strike: rapid bites - a lunge and two snaps, the right paw swiping in between
    L = 0.8
    nk = track([(0, Z), (0.14, (-14, 0, 0), "out"), (0.26, (22, 0, 0), "in"), (0.38, (4, 0, 0)), (0.5, (20, -8, 0), "in"),
                (0.62, (6, 0, 0)), (L, Z)])
    jw = track([(0, (2, 0, 0)), (0.14, (38, 0, 0), "out"), (0.26, (0, 0, 0), "in"), (0.38, (34, 0, 0), "out"),
                (0.5, (0, 0, 0), "in"), (0.62, (10, 0, 0)), (L, (2, 0, 0))])
    bd = track([(0, Z), (0.14, (-6, 0, 0), "out"), (0.26, (6, 0, 0), "in"), (0.5, (7, 6, 0)), (L, Z)])
    rp = track([(0, Z), (0.14, (0, 0, 1.2), "out"), (0.26, (0, 0, -2.0), "in"), (0.5, (0, 0, -2.2)), (L, Z)])
    pw = track([(0, Z), (0.26, (-10, 0, 0)), (0.36, (-70, 0, 15), "out"), (0.46, (-20, 0, -10), "in"), (L, Z)])

    def strike(t):
        d = {}
        put(d, "neck", rot=nk(t))
        put(d, "head", rot=(nk(t)[0] * 0.3, 0, 0))
        put(d, "jaw", rot=jw(t))
        put(d, "body", rot=bd(t))
        put(d, "root", pos=rp(t))
        put(d, "leg_front_right", rot=pw(t))
        put(d, "leg_front_right_lower", rot=(-pw(t)[0] * 0.5, 0, 0))
        put(d, "leg_back_left", rot=(-bd(t)[0], 0, 0))
        put(d, "leg_back_right", rot=(-bd(t)[0], 0, 0))
        for e in ears:
            put(d, e, rot=(25 * ramp(t, 0, 0.12) * (1 - ramp(t, 0.6, L)), 0, 0))
        follow(d, tail, lambda tt: (bd(tt)[0] * 1.5, bd(tt)[1] * 2, 0), t, lag=0.04, gain=0.8, t0=0)
        return d
    out.append(clip(m, "attack.strike", L, False, strike))

    # ---- cast: crouches, the jaws gape wide and a Cero gathers between the fangs, fired with a recoil
    L = 1.4
    bd = track([(0, Z), (0.35, (6, 0, 0), "out"), (1.05, (7, 0, 0)), (1.15, (-6, 0, 0), "out"), (L, Z)])
    nk = track([(0, Z), (0.35, (-8, 0, 0), "out"), (1.05, (-9, 0, 0)), (1.15, (-18, 0, 0), "out"), (L, Z)])
    jw = track([(0, (2, 0, 0)), (0.35, (45, 0, 0), "out"), (1.05, (47, 0, 0)), (1.15, (52, 0, 0)), (L, (2, 0, 0))])
    rp = track([(0, Z), (0.35, (0, -1.6, 0), "out"), (1.05, (0, -1.7, 0)), (1.15, (0, -0.6, 1.6), "out"), (L, Z)])

    def cast(t):
        d = {}
        tr = 0.6 * math.sin(t * 60) if 0.4 < t < 1.05 else 0
        put(d, "body", rot=bd(t))
        put(d, "neck", rot=vadd(nk(t), (tr, tr, 0)))
        put(d, "jaw", rot=jw(t))
        put(d, "root", pos=rp(t))
        k = ramp(t, 0, 0.35) * (1 - ramp(t, 1.15, L))
        for leg in ("front_left", "front_right"):
            put(d, "leg_" + leg, rot=(-12 * k, 0, 0))
            put(d, "leg_%s_lower" % leg, rot=(20 * k, 0, 0))
        for leg in ("back_left", "back_right"):
            put(d, "leg_" + leg, rot=(-18 * k, 0, 0))
            put(d, "leg_%s_lower" % leg, rot=(-22 * k, 0, 0))
        for e in ears:
            put(d, e, rot=(30 * k, 0, 0))
        sway(d, tail, t, 0.7, amp=(0, 4 * k, 0), phase=-0.1, base=(8 * k, 0, 0))
        return d
    out.append(clip(m, "attack.cast", L, False, cast))

    # ---- special: the pounce - sinks low, wiggles, springs forward claws first and lands
    L = 1.5
    rp = track([(0, Z), (0.45, (0, -3.0, 2.0), "out"), (0.6, (0, -3.0, 2.2)), (0.85, (0, 8.0, -6.0), "out"),
                (1.05, (0, 0.0, -10.0), "in"), (1.2, (0, -1.5, -10.0), "out"), (L, (0, 0, -10.0))])
    bd = track([(0, Z), (0.45, (4, 0, 0), "out"), (0.6, (4, 0, 0)), (0.75, (-22, 0, 0), "out"), (1.0, (14, 0, 0), "in"),
                (1.2, (4, 0, 0)), (L, Z)])
    fl = track([(0, Z), (0.45, (-10, 0, 0)), (0.6, (-10, 0, 0)), (0.85, (-75, 0, 0), "out"), (1.05, (-30, 0, 0), "in"),
                (1.2, (8, 0, 0)), (L, Z)])
    bl = track([(0, Z), (0.45, (-35, 0, 0), "out"), (0.6, (-35, 0, 0)), (0.8, (55, 0, 0), "out"), (1.05, (10, 0, 0)),
                (1.2, (-20, 0, 0)), (L, Z)])
    jw = track([(0, (2, 0, 0)), (0.6, (8, 0, 0)), (0.85, (40, 0, 0), "out"), (1.1, (10, 0, 0)), (L, (2, 0, 0))])

    def special(t):
        d = {}
        rpv = rp(t)
        # the jump travels forward in the animation; it blends back to the spot at the end
        back = ramp(t, 1.25, L)
        put(d, "root", pos=(rpv[0], rpv[1], rpv[2] * (1 - back)))
        put(d, "body", rot=vadd(bd(t), (0, 0, 3 * math.sin(t * 30) * (1 if 0.45 < t < 0.6 else 0))))
        put(d, "neck", rot=(-bd(t)[0] * 0.6, 0, 0))
        put(d, "jaw", rot=jw(t))
        f, b = fl(t), bl(t)
        put(d, "leg_front_left", rot=f)
        put(d, "leg_front_right", rot=vadd(f, (-6, 0, 0)))
        put(d, "leg_front_left_lower", rot=(-f[0] * 0.3 if f[0] < 0 else 10, 0, 0))
        put(d, "leg_front_right_lower", rot=(-f[0] * 0.3 if f[0] < 0 else 10, 0, 0))
        put(d, "leg_back_left", rot=b)
        put(d, "leg_back_right", rot=b)
        put(d, "leg_back_left_lower", rot=(b[0] * 0.6, 0, 0))
        put(d, "leg_back_right_lower", rot=(b[0] * 0.6, 0, 0))
        for e in ears:
            put(d, e, rot=(30 * ramp(t, 0.3, 0.6) * (1 - ramp(t, 1.1, L)), 0, 0))
        follow(d, tail, lambda tt: (bd(tt)[0] * 1.2, 6 * math.sin(tt * 20) * (1 if 0.4 < tt < 0.62 else 0), 0), t,
               lag=0.05, gain=0.7, t0=0)
        return d
    out.append(clip(m, "attack.special", L, False, special))

    # ---- hurt
    L = 0.4
    f = track([(0, (0,)), (0.1, (1,), "out"), (L, (0,))])

    def hurt(t):
        k = f(t)[0]
        d = {}
        put(d, "body", rot=(-6 * k, 0, 8 * k))
        put(d, "neck", rot=(-14 * k, 10 * k, 0))
        put(d, "jaw", rot=(2 + 25 * k, 0, 0))
        put(d, "root", pos=(0, 0, 1.4 * k))
        for e in ears:
            put(d, e, rot=(30 * k, 0, 0))
        follow(d, tail, lambda tt: (-15 * f(tt)[0], 0, 0), t, lag=0.03, gain=0.6, t0=0)
        return d
    out.append(clip(m, "misc.hurt", L, False, hurt))

    # ---- roar: rears the head up and back, jaws wide, front paws planted
    L = 1.6
    nk = track([(0, Z), (0.4, (-38, 0, 0), "out"), (1.2, (-40, 0, 0)), (L, Z)])
    jw = track([(0, (2, 0, 0)), (0.4, (50, 0, 0), "out"), (1.2, (52, 0, 0)), (L, (2, 0, 0))])
    bd = track([(0, Z), (0.4, (-8, 0, 0), "out"), (1.2, (-9, 0, 0)), (L, Z)])

    def roar(t):
        d = {}
        tr = 0.8 * math.sin(t * 50) if 0.4 < t < 1.2 else 0
        put(d, "neck", rot=vadd(nk(t), (tr, 0, tr)))
        put(d, "head", rot=(nk(t)[0] * 0.2, 0, 0))
        put(d, "jaw", rot=jw(t))
        put(d, "body", rot=bd(t))
        k = -bd(t)[0] / 9
        put(d, "leg_back_left", rot=(-10 * k, 0, 0))
        put(d, "leg_back_right", rot=(-10 * k, 0, 0))
        put(d, "leg_front_left", rot=(8 * k, 0, 0))
        put(d, "leg_front_right", rot=(8 * k, 0, 0))
        for e in ears:
            put(d, e, rot=(35 * k, 0, 0))
        follow(d, tail, lambda tt: (-20 * (-bd(tt)[0] / 9), 0, 0), t, lag=0.05, gain=0.6, t0=0)
        return d
    out.append(clip(m, "misc.roar", L, False, roar))

    # ---- die: legs give way, it rolls onto its side
    L = 1.6
    bd = track([(0, Z), (0.35, (-8, 0, 0), "out"), (0.9, (6, 0, 20), "in"), (1.3, (4, 0, 88), "in"),
                (L, (4, 0, 84), "bounce")])
    rp = track([(0, Z), (0.9, (0, -3, 0), "in"), (1.3, (0, -6, 0), "in"), (L, (0, -6.5, 0))])
    nk = track([(0, Z), (0.35, (-25, 0, 0), "out"), (1.0, (10, 0, 0)), (L, (20, 0, -15), "bounce")])
    jw = track([(0, (2, 0, 0)), (0.35, (40, 0, 0), "out"), (L, (22, 0, 0))])

    def die(t):
        d = {}
        put(d, "body", rot=bd(t))
        put(d, "root", pos=rp(t))
        put(d, "neck", rot=nk(t))
        put(d, "jaw", rot=jw(t))
        k = ramp(t, 0.3, 1.2)
        for leg in ("front_left", "front_right"):
            put(d, "leg_" + leg, rot=(-30 * k, 0, 0))
            put(d, "leg_%s_lower" % leg, rot=(30 * k, 0, 0))
        for leg in ("back_left", "back_right"):
            put(d, "leg_" + leg, rot=(25 * k, 0, 0))
            put(d, "leg_%s_lower" % leg, rot=(-20 * k, 0, 0))
        follow(d, tail, lambda tt: (10 * ramp(tt, 0.3, 1.3), 12 * ramp(tt, 0.3, 1.3), 0), t, lag=0.06, t0=0)
        return d
    out.append(clip(m, "misc.die", L, "hold", die))
    return out
