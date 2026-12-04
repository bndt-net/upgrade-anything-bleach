"""Apacci, Adjuchas form (second generation): the white deer.

Preserved from the first-generation design (approved by the owner): a slender white deer on long thin legs with
dark hooves, the neck rising forward and up, a narrow skull mask with pink eyes on the sides of the head, ears
standing out sideways, tall antlers (main beam up and back with three forward tines each), a strip of armour
along the back, a Hollow hole on each flank and a short upturned tail. The Cero comes from between the antlers.
New finish: a deep chest and slim waist, tapered legs, a sculpted muzzle and jaw, antlers as curved tapering
chains; it now fits its hitbox (the first version was 2.7 blocks tall for a 2.2 box; the antlers still reach
out of it, as the roster allows).
Hitbox 1.2 x 2.2 blocks (35.2 px). Bones: root, body, neck, head, jaw, cero, ear_left/right,
leg_front_*/leg_back_* (+_lower), tail_1..2.
"""
import math

from geo import Model
from parts import hole, cero_marker
from registry import mob
from sculpt import blob, limb, spike, rseg, oseg, smat, curve, lerp, vadd
from anims2 import track, put, clip, follow, wave
from kit_hollow import chain_bones, hoof, eye_socket, sway, quad_gait, ramp

PINK = "#ff6fa8"


@mob("adjuchas_apacci")
def apacci():
    m = Model("adjuchas_apacci", density=2.6, tex_max=512, rig="quadruped")
    hide = smat(m, "hide", "#ece9e1", light="#fbfaf6", dark="#c9c4b7", edge="#8a8477", style="soft", ao=0.18)
    arm = smat(m, "armour", "#e8e4da", light="#f9f8f3", dark="#c3bdae", edge="#827b6e", style="ivory", ao=0.12)
    mask = smat(m, "mask", "#f0ede5", light="#fefdf9", dark="#cbc5b8", edge="#8a8376", style="ivory", ao=0.08,
                curve=0.06)
    ant = smat(m, "antler", "#efe9da", light="#fffaf0", dark="#c2b9a5", edge="#857c6a", style="ivory")
    hoofm = smat(m, "hoof", "#3a3740", light="#58545f", dark="#28262d", edge="#141317", style="soft")
    dark = m.mat("dark", "#2a2026", style="flat")

    # ------------------------------------------------------------------ torso: deep chest, slim waist
    body = m.bone("body", "root", (0, 17.0, 0))
    blob(body, (0, 17.4, -4.4), (3.2, 3.6, 4.0), hide, layers=4)                       # chest
    blob(body, (0, 17.8, 1.4), (2.8, 3.0, 3.8), hide, layers=3, ring=2)                # waist
    blob(body, (0, 17.8, 6.6), (3.1, 3.4, 3.2), hide, layers=3)                        # rump
    blob(body, (0, 14.6, -6.0), (2.2, 2.0, 1.8), arm, layers=2, ring=2)                # chest plate
    for i in range(6):                                                                  # back armour strip
        z = -7.0 + i * 3.0
        y = 21.0 - 0.15 * i + (0.3 if i == 0 else 0)
        c = (0, y, z)
        body.cube((5.2 - 0.3 * abs(i - 2), 1.0, 3.2), c=c, mat=arm, rot=(-6 + 3 * i, 0, 0), piv=c)
        body.cube((3.4, 0.8, 2.6), c=(0, y + 0.6, z + 0.2), mat=arm, rot=(-6 + 3 * i, 0, 0), piv=c)
    for sx in (-1, 1):
        hole(body, (sx * 3.15, 18.6, 4.6), (2.2, 2.2), "west" if sx > 0 else "east", rim_mat=arm, rim=0.35,
             depth=0.4)

    # ------------------------------------------------------------------ neck + head
    neck = m.bone("neck", "body", (0, 19.0, -6.8))
    limb(neck, [(0, 18.6, -6.4), (0, 23.6, -8.8), (0, 27.0, -10.2)], [3.4, 2.6, 2.2], hide,
         heights=[3.8, 2.8, 2.3])
    rseg(neck, (0, 18.0, -8.6), (0, 23.6, -10.4), 1.6, 1.6, arm, k=1.0)                # throat plate
    head = m.bone("head", "neck", (0, 27.0, -10.4))
    blob(head, (0, 28.0, -11.4), (2.2, 2.0, 2.4), mask, layers=3)                       # skull
    limb(head, [(0, 27.6, -12.8), (0, 26.4, -16.8)], [3.0, 1.9], mask, heights=[2.4, 1.6], k=0.75)   # muzzle
    rseg(head, (0, 29.6, -11.4), (0, 27.8, -16.2), 1.0, 0.6, mask, k=1.0)               # face ridge
    head.cube((1.2, 0.7, 0.4), c=(0, 26.8, -17.7), mat=dark, dens=3.0)                  # nose
    for sx in (-1, 1):
        eye_socket(head, (sx * 1.95, 28.4, -12.4), (1.4, 0.9), PINK, yaw=-sx * 72, iris_frac=0.6)
        ear = m.bone("ear_" + ("left" if sx > 0 else "right"), "head", (sx * 1.8, 29.2, -10.6))
        oseg(ear, (sx * 1.8, 29.2, -10.6), (sx * 4.8, 30.0, -10.2), 1.4, 0.6, hide)
        spike(ear, (sx * 4.6, 30.0, -10.2), (sx * 5.8, 30.3, -10.0), 1.0, hide, n=1, h0=0.5)
        # antlers: main beam up and back, three forward tines
        beam = curve((sx * 1.2, 29.8, -11.0), (sx * 3.0, 33.4, -10.4), (sx * 4.6, 37.6, -8.6),
                     (sx * 4.6, 42.0, -5.6), 5)
        for i in range(5):
            w = lerp(1.15, 0.5, i / 4)
            if i < 4:
                rseg(head, beam[i], beam[i + 1], w, w, ant, k=0.7, overlap=0.3)
            else:
                spike(head, beam[i], beam[i + 1], w, ant, n=1)
        for k, (i, L) in enumerate(((1, 3.6), (2, 3.2), (3, 2.6))):
            a = beam[i]
            spike(head, a, (a[0] + sx * 0.5, a[1] + L * 0.75, a[2] - L * 0.85), 0.75, ant, n=2, w1=0.3,
                  bend=(0, -0.3, -0.2))
    jaw = m.bone("jaw", "head", (0, 26.6, -11.8))
    limb(jaw, [(0, 26.2, -12.0), (0, 25.6, -16.2)], [2.2, 1.6], mask, heights=[1.0, 0.8], k=0.8)
    cero_marker(m, "head", (0, 41.0, -9.0))

    # ------------------------------------------------------------------ legs: long and thin
    for side, sgn in (("left", 1), ("right", -1)):
        sh, kn, an = (sgn * 2.2, 15.6, -5.4), (sgn * 2.3, 8.4, -5.0), (sgn * 2.3, 1.8, -5.5)
        leg = m.bone("leg_front_" + side, "body", sh)
        blob(leg, (sgn * 2.3, 14.4, -5.2), (1.4, 2.4, 1.8), hide, layers=2, ring=2)
        limb(leg, [sh, kn], [2.4, 1.5], hide)
        low = m.bone("leg_front_%s_lower" % side, "leg_front_" + side, kn)
        blob(low, kn, (0.85, 0.8, 0.9), hide, layers=1, ring=2)
        limb(low, [kn, an], [1.3, 1.0], hide)
        hoof(low, (sgn * 2.3, 0, -5.7), 1.5, 1.9, 1.9, hoofm)

        hp, hk, ha = (sgn * 2.3, 17.4, 7.0), (sgn * 2.4, 7.6, 9.6), (sgn * 2.4, 1.8, 8.4)
        back = m.bone("leg_back_" + side, "body", hp)
        blob(back, (sgn * 2.4, 15.0, 7.4), (1.6, 3.4, 2.6), hide, layers=3, ring=2)        # haunch
        limb(back, [hp, hk], [2.6, 1.5], hide)
        lowb = m.bone("leg_back_%s_lower" % side, "leg_back_" + side, hk)
        limb(lowb, [hk, ha], [1.2, 1.0], hide)
        hoof(lowb, (sgn * 2.4, 0, 8.2), 1.5, 1.9, 1.9, hoofm)

    # ------------------------------------------------------------------ short upturned tail
    chain_bones(m, "tail", "body", [(0, 20.0, 9.4), (0, 21.0, 11.0), (0, 21.2, 12.6)], [1.8, 1.2], hide,
                heights=[1.0, 0.8])

    m.params.update(anims=apacci_anims)
    return m


# ============================================================================= animations
def apacci_anims(m):
    out = []
    Z = (0, 0, 0)
    tail = ["tail_1", "tail_2"]

    # ---- idle: alert - ears flick, head lifts and turns to listen, tail flicks
    L = 3.6

    def idle(t):
        d = {}
        b = wave(t, L)
        put(d, "body", rot=(0.5 * b, 0, 0), pos=(0, 0.12 * b, 0))
        look = wave(t, L, 0.1)
        put(d, "neck", rot=(-2 * b, 0, 0))
        put(d, "head", rot=(2 * b, 10 * look, 3 * look))
        fl = max(0, wave(t, L / 2, 0.6)) ** 6
        put(d, "ear_left", rot=(0, 0, -20 * fl))
        put(d, "ear_right", rot=(0, 0, 14 * max(0, wave(t, L / 2, 0.1)) ** 6))
        put(d, "tail_1", rot=(-25 * max(0, wave(t, L, 0.4)) ** 8, 0, 0))
        return d
    out.append(clip(m, "misc.idle", L, True, idle, fps=10))

    # ---- walk: a light, springy trot, head steady
    L = 0.7

    def walk(t):
        d = {}
        quad_gait(d, t, L, "trot", amp=30, knee=55, back_amp=26, back_knee=40)
        put(d, "body", rot=(1.2 * wave(t, L / 2), 0, 0), pos=(0, 0.7 * abs(wave(t, L, 0.1)), 0))
        put(d, "neck", rot=(2 * wave(t, L / 2, 0.15), 0, 0))
        put(d, "head", rot=(-2 * wave(t, L / 2, 0.15), 0, 0))
        put(d, "tail_1", rot=(-10, 0, 0))
        return d
    out.append(clip(m, "move.walk", L, True, walk))

    # ---- strike: fast kicks - rises on the hind legs and strikes twice with the front hooves
    L = 0.85
    bd = track([(0, Z), (0.2, (-22, 0, 0), "out"), (0.6, (-20, 0, 0)), (L, Z)])
    rp = track([(0, Z), (0.2, (0, 1.5, 1.5), "out"), (0.6, (0, 1.2, 0.5)), (L, Z)])
    fl = track([(0, Z), (0.2, (-40, 0, 0), "out"), (0.32, (-5, 0, 0), "in"), (0.44, (-45, 0, 0), "out"), (0.56, (-10, 0, 0), "in"),
                (L, Z)])
    fr = track([(0, Z), (0.2, (-10, 0, 0), "out"), (0.32, (-55, 0, 0), "out"), (0.44, (-5, 0, 0), "in"), (0.56, (-50, 0, 0), "out"),
                (L, Z)])

    def strike(t):
        d = {}
        put(d, "body", rot=bd(t))
        put(d, "root", pos=rp(t))
        put(d, "leg_front_left", rot=fl(t))
        put(d, "leg_front_right", rot=fr(t))
        put(d, "leg_front_left_lower", rot=(-fl(t)[0] * 1.2, 0, 0))
        put(d, "leg_front_right_lower", rot=(-fr(t)[0] * 1.2, 0, 0))
        put(d, "leg_back_left", rot=(-bd(t)[0] * 0.9, 0, 0))
        put(d, "leg_back_right", rot=(-bd(t)[0] * 0.9, 0, 0))
        put(d, "neck", rot=(-bd(t)[0] * 0.6, 0, 0))
        put(d, "jaw", rot=(15 * ramp(t, 0.1, 0.3) * (1 - ramp(t, 0.6, L)), 0, 0))
        put(d, "tail_1", rot=(-20 * ramp(t, 0, 0.2), 0, 0))
        return d
    out.append(clip(m, "attack.strike", L, False, strike))

    # ---- cast: lowers the head so the antlers point forward, Cero gathers between them, fires
    L = 1.5
    nk = track([(0, Z), (0.4, (28, 0, 0), "out"), (1.1, (30, 0, 0)), (1.25, (20, 0, 0), "out"), (L, Z)])
    hd = track([(0, Z), (0.4, (22, 0, 0), "out"), (1.1, (24, 0, 0)), (1.25, (10, 0, 0), "out"), (L, Z)])

    def cast(t):
        d = {}
        tr = 0.6 * math.sin(t * 55) if 0.45 < t < 1.1 else 0
        put(d, "neck", rot=nk(t))
        put(d, "head", rot=vadd(hd(t), (tr, tr, 0)))
        k = ramp(t, 0, 0.4) * (1 - ramp(t, 1.25, L))
        put(d, "leg_front_left", rot=(-14 * k, 0, 0))
        put(d, "leg_front_right", rot=(-14 * k, 0, 0))
        put(d, "leg_back_left", rot=(8 * k, 0, 0))
        put(d, "leg_back_right", rot=(8 * k, 0, 0))
        put(d, "root", pos=(0, -0.8 * k, 1.5 * ramp(t, 1.1, 1.2) * (1 - ramp(t, 1.2, L))))
        put(d, "ear_left", rot=(0, 0, 20 * k))
        put(d, "ear_right", rot=(0, 0, -20 * k))
        return d
    out.append(clip(m, "attack.cast", L, False, cast))

    # ---- special: rears up high and slams both front hooves into the ground
    L = 1.4
    bd = track([(0, Z), (0.5, (-42, 0, 0), "out"), (0.62, (-44, 0, 0)), (0.82, (8, 0, 0), "in"), (1.0, (6, 0, 0)), (L, Z)])
    rp = track([(0, Z), (0.5, (0, 4.0, 3.0), "out"), (0.62, (0, 4.2, 3.0)), (0.82, (0, -1.0, -2.0), "in"), (1.0, (0, -0.8, -2.0)),
                (L, Z)])
    fr = track([(0, Z), (0.5, (-70, 0, 0), "out"), (0.62, (-75, 0, 0)), (0.82, (5, 0, 0), "in"), (L, Z)])

    def special(t):
        d = {}
        put(d, "body", rot=bd(t))
        put(d, "root", pos=rp(t))
        for s in ("left", "right"):
            put(d, "leg_front_" + s, rot=vadd(fr(t), (6 if s == "left" else 0, 0, 0)))
            put(d, "leg_front_%s_lower" % s, rot=(min(90, -fr(t)[0] * 1.2), 0, 0))
            put(d, "leg_back_" + s, rot=(-bd(t)[0] * 0.8, 0, 0))
            put(d, "leg_back_%s_lower" % s, rot=(bd(t)[0] * 0.3, 0, 0))
        put(d, "neck", rot=(-bd(t)[0] * 0.5, 0, 0))
        put(d, "jaw", rot=(18 * ramp(t, 0.3, 0.5) * (1 - ramp(t, 1.0, L)), 0, 0))
        put(d, "tail_1", rot=(-25 * ramp(t, 0, 0.5) * (1 - ramp(t, 1.0, L)), 0, 0))
        return d
    out.append(clip(m, "attack.special", L, False, special))

    # ---- hurt
    L = 0.4
    f = track([(0, (0,)), (0.1, (1,), "out"), (L, (0,))])

    def hurt(t):
        k = f(t)[0]
        d = {}
        put(d, "body", rot=(-6 * k, 0, 6 * k))
        put(d, "neck", rot=(-15 * k, 12 * k, 0))
        put(d, "root", pos=(0, 0.5 * k, 1.2 * k))
        put(d, "ear_left", rot=(20 * k, 0, 0))
        put(d, "ear_right", rot=(20 * k, 0, 0))
        return d
    out.append(clip(m, "misc.hurt", L, False, hurt))

    # ---- roar: head up and back, antlers tossed, a bellowing call
    L = 1.6
    nk = track([(0, Z), (0.4, (-25, 0, 0), "out"), (1.2, (-27, 0, 0)), (L, Z)])
    hd = track([(0, Z), (0.4, (-18, 0, 0), "out"), (1.2, (-20, 0, 0)), (L, Z)])

    def roar(t):
        d = {}
        tr = 0.7 * math.sin(t * 45) if 0.4 < t < 1.2 else 0
        put(d, "neck", rot=nk(t))
        put(d, "head", rot=vadd(hd(t), (tr, 0, tr)))
        put(d, "jaw", rot=(2 + 30 * ramp(t, 0.1, 0.4) * (1 - ramp(t, 1.2, L)), 0, 0))
        k = ramp(t, 0, 0.4) * (1 - ramp(t, 1.2, L))
        put(d, "body", rot=(-5 * k, 0, 0))
        put(d, "leg_front_right", rot=(-30 * k, 0, 0))
        put(d, "leg_front_right_lower", rot=(60 * k, 0, 0))
        return d
    out.append(clip(m, "misc.roar", L, False, roar))

    # ---- die: legs fold under, it sinks and lays its neck down on its side
    L = 1.8
    rp = track([(0, Z), (0.8, (0, -8.0, 0), "in"), (1.3, (0, -12.0, 0), "in"), (L, (0, -12.5, 0))])
    bd = track([(0, Z), (0.8, (4, 0, 0)), (1.3, (2, 0, 60), "in"), (L, (2, 0, 75), "bounce")])
    nk = track([(0, Z), (0.4, (-20, 0, 0), "out"), (1.3, (40, 0, 0)), (L, (50, 0, -20), "bounce")])

    def die(t):
        d = {}
        put(d, "root", pos=rp(t))
        put(d, "body", rot=bd(t))
        put(d, "neck", rot=nk(t))
        put(d, "jaw", rot=(20 * ramp(t, 0, 0.4), 0, 0))
        k = ramp(t, 0.2, 1.0)
        for s in ("left", "right"):
            put(d, "leg_front_" + s, rot=(-60 * k, 0, 0))
            put(d, "leg_front_%s_lower" % s, rot=(120 * k, 0, 0))
            put(d, "leg_back_" + s, rot=(50 * k, 0, 0))
            put(d, "leg_back_%s_lower" % s, rot=(-100 * k, 0, 0))
        return d
    out.append(clip(m, "misc.die", L, "hold", die))
    return out
