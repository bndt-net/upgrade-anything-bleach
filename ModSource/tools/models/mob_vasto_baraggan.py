"""Baraggan, Vasto Lorde form (second generation): the skeleton king.

A tall skeleton - skull, spine, open rib cage, pelvis, long thin limb bones with knobbed joints - wearing a heavy
dark cloak that hangs from the shoulders to the ankles, open at the front, with a thick pale fur trim round the
collar and down both front edges. A gold crown with points and red gems sits on the skull; gold chains hang in
loops across the ribs. Hollow hole: the empty rib cage itself, with a dark core behind the sternum.
Hitbox 1.3 x 2.3 blocks (20.8 x 36.8 px); the cloak gives the width.
Bones: root, body, head, jaw, cero, arm_*(_lower), leg_*(_lower), cloak_back, cloak_left, cloak_right.
"""
import math

from geo import Model, Mat
from parts import hole, cero_marker
from registry import mob
from sculpt import blob, limb, spike, rseg, oseg, smat, plate, curve, lerp, vadd, glow_dot
from anims2 import track, put, clip, follow, wave
from kit_hollow import vasto_set, eye_socket, ramp

S = 1.15                      # scale against the 32 px Ulquiorra template
PURPLE = "#b04cff"


def Y(v):
    return v * S


@mob("vasto_baraggan")
def vasto_baraggan():
    m = Model("vasto_baraggan", density=2.4, tex_max=512, rig="biped")
    bone = smat(m, "bone", "#e4ddc8", light="#f6f1e2", dark="#bdb39a", edge="#7c735e", style="ivory", ao=0.14)
    cloak = smat(m, "cloak", "#1e1a22", light="#3c3544", dark="#121015", edge="#060508", style="robe", ao=0.2)
    lining = smat(m, "lining", "#4a1e2e", light="#64283e", dark="#33141f", edge="#180a0f", style="robe")
    fur = smat(m, "fur", "#d8d2c4", light="#efeadf", dark="#aea697", edge="#6d665a", style="shag")
    gold = smat(m, "gold", "#d4a634", light="#f2cf62", dark="#a07a20", edge="#5e4510", style="soft", ao=0.05, noise=0.02)
    gem = Mat("#d0203a", style="flat")
    dark = m.mat("dark", "#0a070c", style="flat")

    # ------------------------------------------------------------------ legs: long thin bones
    for side, sgn in (("left", 1), ("right", -1)):
        hip, knee, ank = (sgn * 1.9, Y(15.6), 0.0), (sgn * 1.8, Y(8.6), -0.3), (sgn * 1.7, Y(1.6), 0.4)
        leg = m.bone("leg_" + side, "root", hip)
        blob(leg, hip, (1.1, 1.1, 1.1), bone, layers=1, ring=2)
        limb(leg, [hip, knee], [1.3, 1.0], bone)
        low = m.bone("leg_%s_lower" % side, "leg_" + side, knee)
        blob(low, knee, (1.0, 0.9, 1.0), bone, layers=2, ring=2)
        limb(low, [knee, ank], [1.1, 0.8], bone)
        blob(low, (sgn * 1.7, 1.0, -0.4), (1.0, 0.7, 1.6), bone, layers=1, ring=2)
        for dx in (-0.6, 0.0, 0.6):
            oseg(low, (sgn * 1.7 + dx * 0.6, 0.6, -1.4), (sgn * 1.7 + dx, 0.3, -3.4), 0.4, 0.4, bone)

    # ------------------------------------------------------------------ torso: pelvis, spine, rib cage
    body = m.bone("body", "root", (0, Y(15.6), 0))
    blob(body, (0, Y(16.0), 0.2), (2.8, 1.4, 1.6), bone, layers=2, ring=2)                     # pelvis
    for i in range(5):                                                                          # spine
        y = Y(17.4) + i * 1.3
        body.cube((1.0, 0.9, 1.0), c=(0, y, 1.0), mat=bone)
    blob(body, (0, Y(23.0), 0.4), (2.0, 2.4, 1.2), dark, layers=2, ring=2)                     # dark core
    for i in range(5):                                                                          # ribs
        y = Y(26.2) - i * 1.35
        r = 3.6 - 0.25 * abs(i - 1)
        for sx in (-1, 1):
            pts = [(0, y, -2.0), (sx * r * 0.8, y + 0.2, -1.4), (sx * r, y + 0.4, 0.2), (sx * r * 0.6, y + 0.5, 1.4)]
            for a, b in zip(pts, pts[1:]):
                oseg(body, a, b, 0.5, 0.55, bone, overlap=0.3)
    oseg(body, (0, Y(26.8), -2.1), (0, Y(20.4), -1.9), 0.9, 0.7, bone)                          # sternum
    for sx in (-1, 1):
        rseg(body, (sx * 0.5, Y(27.2), -1.2), (sx * 4.0, Y(27.2), -0.4), 0.6, 0.6, bone, k=1.0)  # collarbone
        blob(body, (sx * 4.3, Y(26.8), 0), (1.2, 1.1, 1.2), bone, layers=2, ring=2)            # shoulder joint
    # gold chains in loops across the ribs
    for k, (y0, sag) in enumerate(((Y(25.4), 2.0), (Y(23.2), 2.4))):
        pts = [(x, y0 - sag * (1 - (x / 3.6) ** 2), -2.6 - 0.2 * (1 - (x / 3.6) ** 2)) for x in
               [-3.6 + 7.2 * i / 8 for i in range(9)]]
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            oseg(body, a, b, 0.5 if i % 2 else 0.35, 0.35 if i % 2 else 0.5, gold, overlap=0.15, dens=2.0)

    # ------------------------------------------------------------------ the cloak
    cb = m.bone("cloak_back", "body", (0, Y(27.0), 1.6))
    for i in range(5):                                                                          # back panel in strips
        y0, y1 = Y(27.6) - i * Y(5.0), Y(27.6) - (i + 1) * Y(5.0) - 0.4
        w = 9.4 + 1.2 * i
        z = 2.2 + 0.5 * i
        cb.cube((w, y0 - y1, 1.0), o=(-w / 2, y1, z), mat=cloak)
    for side, sgn in (("left", 1), ("right", -1)):
        cs = m.bone("cloak_" + side, "body", (sgn * 4.6, Y(27.0), 0))
        for i in range(5):                                                                      # side panels
            y0, y1 = Y(27.6) - i * Y(5.0), Y(27.6) - (i + 1) * Y(5.0) - 0.4
            x = sgn * (4.8 + 0.6 * i)
            cs.cube((1.0, y0 - y1, 4.8 + 0.4 * i), o=(x - 0.5, y1, -2.2 - 0.3 * i), mat=cloak)
            cs.cube((0.4, y0 - y1 - 0.2, 4.4 + 0.4 * i), o=(x - sgn * 0.6 - 0.2, y1 + 0.1, -2.0 - 0.3 * i), mat=lining)
            # fur trim down the front edge
            blob(cs, (x - sgn * 0.2, (y0 + y1) / 2, -2.6 - 0.3 * i), (0.9, (y0 - y1) / 2 + 0.3, 0.9), fur, layers=1,
                 ring=2)
        blob(cs, (sgn * 4.4, Y(27.4), 0.0), (2.2, 1.4, 2.6), cloak, layers=2, ring=2)           # shoulder drape
    # fur collar round the neck
    for i in range(9):
        a = math.radians(-130 + 260 * i / 8)
        c = (math.sin(a) * 3.6, Y(28.4), 0.6 - math.cos(a) * 2.6)
        blob(body, c, (1.4, 1.2, 1.4), fur, layers=1, ring=2)

    # ------------------------------------------------------------------ arms: thin bones, bony hands
    for side, sgn in (("left", 1), ("right", -1)):
        sh, el, wr = (sgn * 4.4, Y(26.6), 0.0), (sgn * 5.0, Y(20.6), 0.3), (sgn * 5.3, Y(15.6), -0.4)
        a = m.bone("arm_" + side, "body", sh)
        limb(a, [sh, el], [1.1, 0.9], bone)
        blob(a, (sgn * 4.6, Y(26.4), 0), (2.0, 1.2, 2.0), cloak, layers=1, ring=2)               # sleeve top
        low = m.bone("arm_%s_lower" % side, "arm_" + side, el)
        blob(low, el, (0.75, 0.7, 0.75), bone, layers=1, ring=2)
        oseg(low, el, wr, 0.5, 0.6, bone, overlap=0.2)
        oseg(low, (el[0] + sgn * 0.4, el[1], el[2]), (wr[0] + sgn * 0.3, wr[1], wr[2]), 0.45, 0.5, bone, overlap=0.2)
        blob(low, (wr[0], wr[1] - 0.7, wr[2]), (0.6, 0.8, 0.8), bone, layers=1, ring=2)
        for i, dz in enumerate((-0.7, -0.25, 0.25, 0.7)):
            b0 = (wr[0], wr[1] - 1.4, wr[2] + dz)
            L = 2.4 if i in (1, 2) else 2.0
            oseg(low, b0, (b0[0] + sgn * 0.1, b0[1] - L, b0[2] + dz * 0.3 - 0.5), 0.32, 0.32, bone, overlap=0.1)
        oseg(low, (wr[0] - sgn * 0.3, wr[1] - 0.9, wr[2] - 0.8), (wr[0] - sgn * 0.5, wr[1] - 2.4, wr[2] - 1.4), 0.34,
             0.34, bone)

    # ------------------------------------------------------------------ head: skull and crown
    head = m.bone("head", "body", (0, Y(28.2), 0))
    oseg(head, (0, Y(27.6), 0.8), (0, Y(29.4), 0.4), 0.9, 0.9, bone)                              # neck vertebrae
    blob(head, (0, Y(31.4), 0.2), (2.1, 2.3, 2.3), bone, layers=3, dens=1.4)                      # cranium
    blob(head, (0, Y(30.0), -1.2), (1.7, 1.1, 1.2), bone, layers=2, ring=2, dens=1.4)            # cheekbones
    for sx in (-1, 1):
        eye_socket(head, (sx * 0.85, Y(31.0), -2.0), (1.3, 1.3), PURPLE, iris_frac=0.35, depth=0.6)
    head.cube((0.7, 0.7, 0.4), c=(0, Y(30.0), -2.35), mat=dark, dens=3.0)                         # nose hole
    for i in range(5):
        x = -1.0 + 0.5 * i
        head.cube((0.4, 0.6, 0.3), c=(x, Y(29.2), -2.05), mat=bone, dens=3.0)                    # upper teeth
    # crown: a gold band and points with gems
    blob(head, (0, Y(33.0), 0.2), (2.4, 0.6, 2.5), gold, layers=1, ring=3)
    for i in range(8):
        a = 2 * math.pi * i / 8
        base = (math.sin(a) * 2.2, Y(33.3), 0.2 - math.cos(a) * 2.3)
        L = 2.6 if i % 2 == 0 else 1.6
        spike(head, base, vadd(base, (math.sin(a) * 0.4, L, -math.cos(a) * 0.4)), 0.8, gold, n=2)
        if i % 2 == 0:
            head.cube((0.6, 0.6, 0.3), c=(math.sin(a) * 2.5, Y(33.0), 0.2 - math.cos(a) * 2.6), mat=gem,
                      rot=(0, -math.degrees(a), 0), piv=(math.sin(a) * 2.5, Y(33.0), 0.2 - math.cos(a) * 2.6), dens=3.0)
    jaw = m.bone("jaw", "head", (0, Y(29.6), 0.0))
    blob(jaw, (0, Y(28.6), -0.9), (1.4, 0.6, 1.2), bone, layers=1, ring=2, dens=1.4)
    for i in range(4):
        x = -0.75 + 0.5 * i
        jaw.cube((0.4, 0.5, 0.3), c=(x, Y(28.95), -2.0), mat=bone, dens=3.0)
    cero_marker(m, "jaw", (0, Y(29.0), -4.0))

    m.params.update(anims=baraggan_anims, hs=S)
    return m


def baraggan_anims(m):
    Z = (0, 0, 0)

    def extra(d, t, name):
        put(d, "cloak_back", rot=(2 + 2 * wave(t, 2.6), 0, 0))
        put(d, "cloak_left", rot=(1.5 * wave(t, 2.6, 0.2), 0, -1.5 * wave(t, 2.6, 0.1)))
        put(d, "cloak_right", rot=(1.5 * wave(t, 2.6, 0.3), 0, 1.5 * wave(t, 2.6, 0.15)))

    # special: Respira - holds out the right hand, palm forward; the cloak billows as the aging aura spreads
    L = 2.2
    arm = track([(0, Z), (0.5, (-85, 15, 0), "out"), (1.8, (-88, 15, 0)), (L, Z)])
    low = track([(0, Z), (0.5, (-10, 0, 0), "out"), (1.8, (-12, 0, 0)), (L, Z)])
    bill = track([(0, (0,)), (0.6, (1,), "out"), (1.8, (1,)), (L, (0,))])

    def special(t):
        d = {}
        k = bill(t)[0]
        put(d, "arm_right", rot=arm(t))
        put(d, "arm_right_lower", rot=low(t))
        put(d, "body", rot=(-4 * k, 10 * k, 0))
        put(d, "head", rot=(-6 * k, -8 * k, 0))
        put(d, "jaw", rot=(1 + 20 * k, 0, 0))
        put(d, "arm_left", rot=(6 * k, 0, -12 * k))
        put(d, "cloak_back", rot=(-25 * k + 3 * math.sin(t * 9) * k, 0, 0))
        put(d, "cloak_left", rot=(-10 * k, 0, -18 * k + 2 * math.sin(t * 8) * k))
        put(d, "cloak_right", rot=(-10 * k, 0, 18 * k + 2 * math.sin(t * 8 + 1) * k))
        return d
    return vasto_set(m, clip(m, "attack.special", L, False, special), extra=extra)
