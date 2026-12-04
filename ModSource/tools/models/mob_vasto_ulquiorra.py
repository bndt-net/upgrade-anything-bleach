"""Ulquiorra, Resurreccion Segunda Etapa (second generation).

Lean, human-proportioned (about 7 heads tall), not stretched: all-white smooth body, black fur on the lower legs
ending in clawed feet, large black bat wings with visible finger bones and membrane panels between them, a long
thin tail, long black hair, a half helmet with two long horns sweeping up and back, and a smooth mouthless face
with large dark-rimmed green eyes and tear-line markings. Hollow hole at the base of the throat.
Hitbox 0.8 x 2.0 blocks (12.8 x 32 px); wings, horns and tail reach outside it.
Bones: root, body, head, cero, arm_*(_lower), leg_*(_lower), wing_left/right(+_outer), tail_1..8, hair_1..3.
No jaw (the face is mouthless).
"""
import math

from geo import Model, Mat
from parts import hole, cero_marker
from registry import mob
from sculpt import (blob, limb, spike, rseg, oseg, smat, plate, curve, fan, plane_rect, vadd, vsub, vmul, lerp)
from anims2 import track, put, clip, follow, wave

GREEN = "#4dff8a"
TEAL = "#1fa77a"


@mob("vasto_ulquiorra")
def vasto_ulquiorra():
    m = Model("vasto_ulquiorra", density=3.0, tex_max=512, rig="winged")
    white = smat(m, "white", "#f1f0eb", light="#fdfdfb", dark="#d3d0c7", edge="#9a968c", style="soft", noise=0.015,
                 ao=0.10, hl=0.06, hgrad=0.06)
    shade = smat(m, "shade", "#dedbd2", light="#f3f1ec", dark="#bfbbb1", edge="#8a867c", style="soft", noise=0.015)
    helm = smat(m, "helm", "#ebe7dc", light="#fbf9f3", dark="#c9c2b4", edge="#857e70", style="ivory", ao=0.06)
    black = smat(m, "black", "#18161c", light="#35313d", dark="#0e0c11", edge="#050407", style="shag")
    hair = smat(m, "hair", "#141217", light="#2e2a35", dark="#0b0a0d", edge="#040305", style="shag")
    bonec = smat(m, "wbone", "#3a3542", light="#5a5466", dark="#26222c", edge="#100e13", style="soft", noise=0.01)
    memb = smat(m, "memb", "#17151b", light="#26232c", dark="#0f0d12", edge="#070609", style="soft", noise=0.008, ao=0.0, hl=0.0, curve=0.0, hgrad=0.0)
    claw = smat(m, "claw", "#121015", light="#34303a", dark="#09080b", style="soft")

    # ------------------------------------------------------------------ legs: long, slim, tapering
    for side, sgn in (("left", 1), ("right", -1)):
        hip = (sgn * 1.65, 15.6, 0.0)
        knee = (sgn * 1.55, 8.6, -0.25)
        ank = (sgn * 1.5, 1.9, 0.35)
        leg = m.bone("leg_" + side, "root", hip)
        limb(leg, [hip, lerp(hip, knee, 0.45), knee], [3.1, 2.7, 2.0], white, heights=[3.3, 2.8, 2.1], sub=1)
        low = m.bone("leg_%s_lower" % side, "leg_" + side, knee)
        blob(low, knee, (1.05, 0.9, 1.1), white, layers=2, ring=2)
        mid = lerp(knee, ank, 0.4)
        limb(low, [knee, mid], [2.0, 2.15], white, heights=[2.1, 2.3])
        limb(low, [mid, ank], [2.3, 1.5], black, heights=[2.5, 1.6], sub=2)                 # black fur from mid-shin
        for i, a in enumerate((0, 72, 144, 216, 288)):                                     # fur fringe at the border
            r = math.radians(a + 20)
            p = (mid[0] + 1.0 * math.cos(r), mid[1] + 0.5, mid[2] + 1.0 * math.sin(r))
            spike(low, p, (p[0] + 0.5 * math.cos(r), p[1] - 1.6, p[2] + 0.5 * math.sin(r)), 0.9, black, n=1)
        limb(low, [ank, (sgn * 1.5, 0.6, -1.6)], [1.7, 1.3], black, heights=[1.4, 1.0])      # foot
        for dx in (-0.55, 0.0, 0.55):
            spike(low, (sgn * 1.5 + dx, 0.6, -2.2), (sgn * 1.5 + dx * 1.3, 0.05, -3.6), 0.5, claw, n=1)

    # ------------------------------------------------------------------ torso: narrow waist, defined chest
    body = m.bone("body", "root", (0, 15.6, 0))
    blob(body, (0, 16.4, 0.1), (3.2, 2.0, 1.95), white, layers=3)                          # pelvis
    blob(body, (0, 19.2, 0.15), (2.45, 1.9, 1.6), white, layers=2, ring=2)                 # waist
    blob(body, (0, 22.9, 0.0), (3.65, 3.0, 2.05), white, layers=4)                         # rib cage
    for sx in (-1, 1):
        blob(body, (sx * 1.35, 23.5, -1.45), (1.45, 1.0, 0.65), white, layers=2, ring=2)  # pectorals
        rseg(body, (sx * 0.5, 25.6, -1.3), (sx * 3.5, 25.7, -0.6), 0.55, 0.5, shade, k=1.0)   # collarbones
        blob(body, (sx * 4.0, 25.0, 0.0), (1.2, 1.25, 1.25), white, layers=2, ring=2)     # deltoids
        rseg(body, (sx * 0.4, 18.2, -1.45), (sx * 1.4, 21.0, -1.6), 0.3, 0.3, shade, k=1.0)    # abdominal line
    blob(body, (0, 25.2, 0.3), (2.8, 1.0, 1.6), white, layers=1, ring=2)                   # trapezius
    hole(body, (0, 24.9, -1.95), (1.4, 1.4), "north", rim_mat=shade, rim=0.3, depth=0.3)

    # ------------------------------------------------------------------ arms: thin, tapered, long-fingered hands
    for side, sgn in (("left", 1), ("right", -1)):
        sh = (sgn * 4.1, 25.0, 0.0)
        el = (sgn * 4.6, 20.4, 0.25)
        wr = (sgn * 4.9, 16.3, -0.2)
        arm = m.bone("arm_" + side, "body", sh)
        limb(arm, [sh, lerp(sh, el, 0.4), el], [2.0, 1.85, 1.45], white, sub=1)
        low = m.bone("arm_%s_lower" % side, "arm_" + side, el)
        limb(low, [el, lerp(el, wr, 0.35), wr], [1.5, 1.5, 1.05], white, heights=[1.5, 1.6, 1.0], sub=1)
        blob(low, (wr[0], wr[1] - 0.8, wr[2]), (0.5, 0.85, 0.75), white, layers=2, ring=2, dens=1.5)
        for i, dz in enumerate((-0.6, -0.2, 0.2, 0.6)):
            L = 1.9 if i in (1, 2) else 1.6
            if side == "right" and i == 0:
                L = 2.2
            b0 = (wr[0] + sgn * 0.05, wr[1] - 1.5, wr[2] + dz)
            t0 = (wr[0] + sgn * 0.15, wr[1] - 1.5 - L, wr[2] + dz * 1.1 - 0.25)
            oseg(low, b0, t0, 0.36, 0.36, white, overlap=0.15, dens=1.5)
            spike(low, t0, vadd(t0, (0, -0.55, -0.15)), 0.32, claw, n=1)
        oseg(low, (wr[0] - sgn * 0.3, wr[1] - 0.9, wr[2] - 0.7), (wr[0] - sgn * 0.45, wr[1] - 2.1, wr[2] - 1.0), 0.38,
             0.38, white, dens=1.5)
    cero_marker(m, "arm_right_lower", (-4.9 - 0.15, 16.3 - 1.5 - 2.2 - 0.6, -0.2 - 0.6))

    # ------------------------------------------------------------------ head: smooth face, half helmet, horns
    head = m.bone("head", "body", (0, 26.0, 0))
    limb(head, [(0, 25.3, 0.2), (0, 28.0, 0.0)], [1.45, 1.3], white)                       # neck
    blob(head, (0, 29.7, 0.05), (2.0, 2.3, 2.15), white, layers=4, dens=1.3)               # skull
    blob(head, (0, 28.1, -0.5), (1.45, 0.95, 1.45), white, layers=2, ring=2, dens=1.3)     # jaw line / chin
    face = head.cube((2.9, 2.6, 0.25), c=(0, 28.95, -2.12), mat=white, dens=3.0)

    def paint_face(fc):
        W, H = fc.w, fc.h
        for cx in (0.25, 0.75):
            fc.ellipse(cx, 0.36, 0.19, 0.12, "#1b1820")                    # dark rim
            fc.ellipse(cx, 0.36, 0.13, 0.08, "#0c1a12")
            fc.ellipse(cx, 0.36, 0.07, 0.07, GREEN, glow=True)               # green iris
            x = fc.fx(cx)
            for y in range(fc.fy(0.48), fc.fy(0.98) + 1):                   # tear lines
                fc.px(x, y, TEAL, glow=True)
                if y > fc.fy(0.8):
                    fc.px(x + (1 if cx > 0.5 else -1), y, TEAL, glow=True)
    face.decal("north", paint_face)
    blob(head, (0, 30.15, 0.15), (2.25, 2.05, 2.35), helm, layers=3, ylim=(0.0, 1.0), dens=1.3)   # half helmet
    for sx in (-1, 1):
        rseg(head, (sx * 0.2, 30.35, -2.2), (sx * 2.0, 30.15, -1.3), 0.6, 0.6, helm, k=1.0, dens=1.3)   # helmet rim
        pts = curve((sx * 1.7, 31.2, 0.2), (sx * 2.9, 33.8, 0.6), (sx * 3.3, 37.0, 2.4), (sx * 2.5, 39.8, 5.6), 5)
        for i in range(5):
            w = lerp(1.25, 0.35, i / 4)
            oseg(head, pts[i], pts[i + 1], w, w, helm, overlap=0.3 if i < 4 else 0.0, dens=1.3)
        oseg(head, (sx * 2.15, 30.6, -0.6), (sx * 2.2, 27.6, -0.9), 0.5, 1.3, hair)       # side locks
    blob(head, (0, 29.4, 1.0), (2.15, 2.0, 1.5), hair, layers=2, ring=2)                    # hair at the back
    par = "head"
    hp = [(0, 29.0, 2.0), (0, 25.8, 2.7), (0, 22.6, 2.9), (0, 19.6, 2.7)]
    for i in range(3):
        b = m.bone("hair_%d" % (i + 1), par, hp[i])
        oseg(b, hp[i], hp[i + 1], lerp(3.4, 2.2, i / 2), 0.7, hair, overlap=0.4)
        par = b.name
    spike(m.bones["hair_3"], hp[3], (0, 18.0, 2.5), 2.2, hair, n=1, h0=0.6)

    # ------------------------------------------------------------------ tail: long and thin
    tp = curve((0, 16.6, 1.8), (0, 11.0, 9.0), (0, 0.6, 11.5), (0, 3.0, 21.5), 8)
    par = "body"
    for i in range(8):
        b = m.bone("tail_%d" % (i + 1), par, tp[i])
        w = lerp(1.3, 0.45, i / 7)
        if i < 7:
            rseg(b, tp[i], tp[i + 1], w, w, white, k=0.7, overlap=0.4)
        else:
            spike(b, tp[i], tp[i + 1], w, white, n=2)
        par = b.name

    # ------------------------------------------------------------------ wings: finger bones + membrane panels
    for side, sgn in (("left", 1), ("right", -1)):
        S = (sgn * 1.3, 24.6, 2.3)
        z = S[2] + 0.2

        def P(u, v):
            return (S[0] + sgn * u, S[1] + v, z)
        E, W = P(6.5, 3.2), P(13.0, 5.6)
        wing = m.bone("wing_" + side, "body", S, rot=(0, -26 * sgn, -6 * sgn))
        rseg(wing, S, E, 1.15, 1.15, bonec, k=0.7, overlap=0.4)
        rseg(wing, E, W, 0.9, 0.9, bonec, k=0.7, overlap=0.3)
        blob(wing, E, (0.65, 0.6, 0.6), bonec, layers=1, ring=2)
        fingers = [(28, 12.5), (-8, 16.5), (-44, 17.0), (-80, 14.5)]

        def tip(a, L, frac=1.0):
            r = math.radians(a)
            return (W[0] + sgn * math.cos(r) * L * frac, W[1] + math.sin(r) * L * frac, z)
        tips = [tip(a, L) for a, L in fingers]
        # the last finger and the membrane down to the body belong to the inner bone
        a4, L4 = fingers[3]
        spike(wing, W, tips[3], 0.62, bonec, w1=0.3, n=2, bend=(sgn * 0.6, 0, 0))
        B = P(0.2, -10.0)
        fan(wing, (W[0], W[1]), [(tips[3][0], tips[3][1]), (B[0], B[1]), (S[0], S[1] - 1.0), (E[0], E[1])], z - 0.05,
            memb, n=6, scallop=[0.32, 0.0, 0.0], dens=0.5)
        outer = m.bone("wing_%s_outer" % side, "wing_" + side, W, rot=(0, 0, -10 * sgn))
        blob(outer, W, (0.6, 0.6, 0.6), bonec, layers=1, ring=2)
        spike(outer, W, vadd(W, (sgn * -0.4, 2.4, 0)), 0.6, claw, n=2, bend=(sgn * -0.5, 0, 0))   # thumb claw
        for (a, L), tp_ in zip(fingers[:3], tips[:3]):
            j = tip(a, L, 0.5)
            rseg(outer, W, j, 0.62, 0.62, bonec, k=0.75, overlap=0.25)
            spike(outer, j, tp_, 0.5, bonec, w1=0.22, n=2, bend=(0, -0.4 if a > 0 else 0.3, 0))
        spans = [(tips[0], tips[1], 0.22), (tips[1], tips[2], 0.30), (tips[2], tips[3], 0.30)]
        for i, (p, q, sc) in enumerate(spans):
            fan(outer, (W[0], W[1]), [(p[0], p[1]), (q[0], q[1])], z + (0.04 if i % 2 else 0.0), memb, n=4,
                scallop=[sc], dens=0.5)

    m.params.update(anims=ulquiorra_anims)
    return m


# ============================================================================= animations
def ulquiorra_anims(m):
    out = []
    Z = (0, 0, 0)
    tail = ["tail_%d" % i for i in range(1, 9)]
    hair = ["hair_1", "hair_2", "hair_3"]

    def wings(d, open_, flap=0.0, fold=0.0):
        """open_ > 0 spreads (raises) both wings, flap adds a beat, fold > 0 folds the outer parts back."""
        for side, sg in (("left", 1), ("right", -1)):
            put(d, "wing_" + side, rot=(0, sg * (10 * fold - 6 * open_), -sg * (12 * open_ + 34 * flap)))
            put(d, "wing_%s_outer" % side, rot=(0, sg * 20 * fold, -sg * (8 * open_ + 22 * flap)))

    # ---- idle: calm, upright; slow breathing, wings half-open drifting, tail swaying
    L = 4.0

    def idle(t):
        d = {}
        b = wave(t, L)
        put(d, "body", rot=(0.8 * b, 1.5 * wave(t, L * 2), 0), pos=(0, 0.12 * b, 0))
        put(d, "head", rot=(-0.8 * b, -2.5 * wave(t, L * 2, 0.2), 0))
        for side, sg in (("left", 1), ("right", -1)):
            put(d, "arm_" + side, rot=(1.5 * wave(t, L, 0.1), 0, -sg * (2 + 0.8 * b)))
            put(d, "arm_%s_lower" % side, rot=(-6, 0, 0))
        wings(d, 0.25 * wave(t, L, 0.1), 0.05 * wave(t, L, 0.2))
        for i, bn in enumerate(tail):
            put(d, bn, rot=(1.5 * wave(t, L, -0.06 * i), (2 + 1.2 * i) * wave(t, L, -0.08 * i), 0))
        for i, bn in enumerate(hair):
            put(d, bn, rot=(1.5 * wave(t, L, -0.1 * i), 0, 1.0 * wave(t, L, -0.12 * i + 0.3)))
        return d
    out.append(clip(m, "misc.idle", L, True, idle, fps=10))

    # ---- walk: measured, unhurried stride; small arm swing; wings folded back
    L = 1.3

    def walk(t):
        d = {}
        s, c = wave(t, L), wave(t, L, 0.25)
        put(d, "leg_left", rot=(-26 * s, 0, 0))
        put(d, "leg_right", rot=(26 * s, 0, 0))
        put(d, "leg_left_lower", rot=(max(0, 38 * wave(t, L, -0.2)), 0, 0))
        put(d, "leg_right_lower", rot=(max(0, 38 * wave(t, L, 0.3)), 0, 0))
        put(d, "root", pos=(0, -0.35 * abs(s) + 0.15, 0))
        put(d, "body", rot=(1.5, 4 * s, 1.2 * c))
        put(d, "head", rot=(-1.5, -4 * s, -1.2 * c))
        put(d, "arm_left", rot=(9 * s, 0, -2))
        put(d, "arm_right", rot=(-9 * s, 0, 2))
        put(d, "arm_left_lower", rot=(-8, 0, 0))
        put(d, "arm_right_lower", rot=(-8, 0, 0))
        wings(d, -0.2, 0.0, fold=0.6 + 0.08 * c)
        for i, bn in enumerate(tail):
            put(d, bn, rot=(2 * wave(t, L, -0.08 * i), (3 + 2 * i) * wave(t, L, -0.1 * i), 0))
        for i, bn in enumerate(hair):
            put(d, bn, rot=(4 + 2 * wave(t, L / 2, -0.15 * i), 0, -2 * s))
        return d
    out.append(clip(m, "move.walk", L, True, walk))

    # ---- fly: strong wing beats, body tilted forward, legs trailing, tail streaming
    L = 0.9

    def fly(t):
        d = {}
        s = wave(t, L)
        put(d, "root", pos=(0, 1.2 * wave(t, L, 0.3), 0))
        put(d, "body", rot=(18 + 3 * wave(t, L, 0.25), 0, 0))
        put(d, "head", rot=(-14, 0, 0))
        put(d, "leg_left", rot=(16 + 4 * wave(t, L, 0.1), 0, -2))
        put(d, "leg_right", rot=(22 + 4 * wave(t, L, 0.15), 0, 2))
        put(d, "leg_left_lower", rot=(22, 0, 0))
        put(d, "leg_right_lower", rot=(30, 0, 0))
        put(d, "arm_left", rot=(16, 0, -10))
        put(d, "arm_right", rot=(16, 0, 10))
        put(d, "arm_left_lower", rot=(-15, 0, 0))
        put(d, "arm_right_lower", rot=(-15, 0, 0))
        for side, sg in (("left", 1), ("right", -1)):
            put(d, "wing_" + side, rot=(0, sg * (-6 + 10 * wave(t, L, 0.25)), -sg * (14 + 40 * s)))
            put(d, "wing_%s_outer" % side, rot=(0, sg * 8 * wave(t, L, 0.1), -sg * (6 + 30 * wave(t, L, -0.12))))
        for i, bn in enumerate(tail):
            put(d, bn, rot=(-6 + 3 * wave(t, L, -0.1 * i), 3 * wave(t, L * 2, -0.1 * i), 0))
        for i, bn in enumerate(hair):
            put(d, bn, rot=(10 + 3 * wave(t, L, -0.15 * i), 0, 0))
        return d
    out.append(clip(m, "move.fly", L, True, fly))

    # ---- strike: quick, precise claw slash with the right hand
    L = 0.7
    arm = track([(0, Z), (0.2, (-110, -20, 50), "out"), (0.36, (-60, 25, -45), "in"), (0.48, (-40, 15, -35), "out"),
                 (L, Z)])
    low = track([(0, Z), (0.2, (-50, 0, 0), "out"), (0.36, (-5, 0, 0), "in"), (L, Z)])
    bod = track([(0, Z), (0.2, (-2, 18, 0), "out"), (0.36, (6, -22, 0), "in"), (L, Z)])

    def strike(t):
        d = {}
        put(d, "arm_right", rot=arm(t))
        put(d, "arm_right_lower", rot=low(t))
        put(d, "body", rot=bod(t))
        put(d, "head", rot=(0, -bod(t)[1] * 0.6, 0))
        put(d, "arm_left", rot=(8, 0, -6))
        put(d, "leg_left", rot=(-14 * min(1, t / 0.36), 0, 0))
        put(d, "leg_right", rot=(10 * min(1, t / 0.36), 0, 0))
        put(d, "leg_right_lower", rot=(15 * min(1, t / 0.36), 0, 0))
        wings(d, 0.4 * math.sin(math.pi * min(1, t / L)), 0)
        follow(d, tail, lambda tt: (0, -bod(tt)[1] * 0.4, 0), t, lag=0.03, gain=0.6, grow=0.1, t0=0)
        follow(d, hair, lambda tt: (0, 0, bod(tt)[1] * 0.3), t, lag=0.04, gain=0.6, t0=0)
        return d
    out.append(clip(m, "attack.strike", L, False, strike))

    # ---- cast: Cero from the extended right index finger; wings flare, the other arm stays relaxed
    L = 1.5
    arm = track([(0, Z), (0.35, (-88, 8, 0), "out"), (1.15, (-89, 8, 0)), (1.3, (-95, 8, 0), "out"), (L, Z)])
    bod = track([(0, Z), (0.35, (0, 14, 0), "out"), (1.3, (-2, 14, 0)), (L, Z)])
    wf = track([(0, (0,)), (0.4, (1,), "back"), (1.2, (1,)), (L, (0,))])

    def cast(t):
        d = {}
        tr = 0.4 * math.sin(t * 50) if 0.4 < t < 1.15 else 0
        put(d, "arm_right", rot=vadd(arm(t), (tr, 0, 0)))
        put(d, "body", rot=bod(t))
        put(d, "head", rot=(2, -bod(t)[1] * 0.75, 0))
        put(d, "arm_left", rot=(6, 0, -6))
        put(d, "leg_right", rot=(8 * wf(t)[0], 0, 0))
        put(d, "leg_left", rot=(-6 * wf(t)[0], 0, 0))
        wings(d, 1.2 * wf(t)[0], 0)
        follow(d, tail, lambda tt: (-6 * wf(tt)[0], 8 * wf(tt)[0], 0), t, lag=0.04, gain=0.6, t0=0)
        return d
    out.append(clip(m, "attack.cast", L, False, cast))

    # ---- special: Lanza del Relampago - the javelin throw. Wind up far back, step, hurl, follow through.
    L = 1.6
    arm = track([(0, Z), (0.55, (-160, -20, 25), "out"), (0.8, (-170, -25, 30)), (0.95, (-40, 10, -10), "in"),
                 (1.15, (10, 15, -15), "out"), (L, Z)])
    low = track([(0, Z), (0.55, (-70, 0, 0), "out"), (0.8, (-80, 0, 0)), (0.95, (-5, 0, 0), "in"), (L, Z)])
    bod = track([(0, Z), (0.55, (-10, 35, 0), "out"), (0.8, (-12, 40, 0)), (0.95, (18, -30, 0), "in"),
                 (1.15, (22, -32, 0)), (L, Z)])
    la = track([(0, Z), (0.55, (-70, 0, -20), "out"), (0.95, (20, 0, -10), "in"), (L, Z)])
    ll = track([(0, Z), (0.55, (8, 0, 0)), (0.95, (-35, 0, 0), "in"), (1.15, (-32, 0, 0)), (L, Z)])
    lr = track([(0, Z), (0.55, (-6, 0, 0)), (0.95, (25, 0, 0), "in"), (L, Z)])
    lrl = track([(0, Z), (0.95, (35, 0, 0), "in"), (L, Z)])
    rp = track([(0, Z), (0.55, (0, 0, 1.0), "out"), (0.95, (0, -0.6, -2.5), "in"), (1.15, (0, -0.6, -2.8)), (L, Z)])
    wf = track([(0, (0,)), (0.55, (1.1,), "out"), (0.95, (-0.2,), "in"), (L, (0,))])

    def special(t):
        d = {}
        put(d, "arm_right", rot=arm(t))
        put(d, "arm_right_lower", rot=low(t))
        put(d, "arm_left", rot=la(t))
        put(d, "body", rot=bod(t))
        put(d, "head", rot=(-bod(t)[0] * 0.4, -bod(t)[1] * 0.7, 0))
        put(d, "leg_left", rot=ll(t))
        put(d, "leg_right", rot=lr(t))
        put(d, "leg_right_lower", rot=lrl(t))
        put(d, "root", pos=rp(t))
        wings(d, wf(t)[0], 0)
        follow(d, tail, lambda tt: (0, -bod(tt)[1] * 0.5, 0), t, lag=0.04, gain=0.5, grow=0.1, t0=0)
        follow(d, hair, lambda tt: (bod(tt)[0] * -0.5, 0, bod(tt)[1] * 0.2), t, lag=0.05, gain=0.7, t0=0)
        return d
    out.append(clip(m, "attack.special", L, False, special))

    # ---- hurt: a small recoil; he barely reacts
    L = 0.4
    f = track([(0, (0,)), (0.1, (1,), "out"), (L, (0,))])

    def hurt(t):
        k = f(t)[0]
        d = {}
        put(d, "body", rot=(-7 * k, 5 * k, 0))
        put(d, "head", rot=(-8 * k, 6 * k, 0))
        put(d, "root", pos=(0, 0, 0.8 * k))
        wings(d, 0.6 * k, 0)
        follow(d, tail, lambda tt: (6 * f(tt)[0], 0, 0), t, lag=0.03, gain=0.5, t0=0)
        return d
    out.append(clip(m, "misc.hurt", L, False, hurt))

    # ---- roar: arms out, head back, wings thrown wide open (shown on first sight and at half health)
    L = 2.0
    hd = track([(0, Z), (0.45, (-20, 0, 0), "out"), (1.5, (-22, 0, 0)), (L, Z)])
    arms = track([(0, Z), (0.45, (-20, 0, 55), "out"), (1.5, (-22, 0, 58)), (L, Z)])
    wf = track([(0, (0,)), (0.45, (1.6,), "back"), (1.5, (1.6,)), (L, (0,))])
    bod = track([(0, Z), (0.45, (-6, 0, 0), "out"), (1.5, (-7, 0, 0)), (L, Z)])

    def roar(t):
        d = {}
        tr = 0.5 * math.sin(t * 45) if 0.45 < t < 1.5 else 0
        put(d, "head", rot=vadd(hd(t), (tr, 0, 0)))
        put(d, "body", rot=bod(t))
        a = arms(t)
        put(d, "arm_left", rot=(a[0], 0, -a[2]))
        put(d, "arm_right", rot=(a[0], 0, a[2]))
        wings(d, wf(t)[0], 0)
        follow(d, tail, lambda tt: (-10 * wf(tt)[0] / 1.6, 0, 0), t, lag=0.05, gain=0.6, t0=0)
        return d
    out.append(clip(m, "misc.roar", L, False, roar))

    # ---- die: staggers, sinks to the knees, wings droop and he falls forward
    L = 2.0
    bod = track([(0, Z), (0.4, (-10, 0, 4), "out"), (1.0, (10, 0, 0)), (1.6, (70, 0, 0), "in"), (L, (66, 0, 0), "bounce")])
    hd = track([(0, Z), (0.4, (-15, 8, 0), "out"), (1.2, (12, 0, 0)), (L, (20, 0, 12), "bounce")])
    legs = track([(0, Z), (0.4, (-8, 0, 0)), (1.0, (-70, 0, 0), "in"), (L, (-85, 0, 0), "out")])
    legl = track([(0, Z), (1.0, (100, 0, 0), "in"), (L, (110, 0, 0), "out")])
    rp = track([(0, Z), (1.0, (0, -5.5, 0), "in"), (L, (0, -7.5, -1), "bounce")])
    wf = track([(0, (0,)), (0.4, (0.8,), "out"), (1.2, (-0.6,)), (L, (-1.0,), "bounce")])
    arms = track([(0, Z), (0.4, (-30, 0, 20), "out"), (1.2, (0, 0, 5)), (1.6, (-60, 0, 15), "in"), (L, (-65, 0, 18))])

    def die(t):
        d = {}
        put(d, "body", rot=bod(t))
        put(d, "head", rot=hd(t))
        put(d, "leg_left", rot=legs(t))
        put(d, "leg_right", rot=vadd(legs(t), (6, 0, 0)))
        put(d, "leg_left_lower", rot=legl(t))
        put(d, "leg_right_lower", rot=legl(t))
        put(d, "root", pos=rp(t))
        a = arms(t)
        put(d, "arm_left", rot=(a[0], 0, -a[2]))
        put(d, "arm_right", rot=(a[0], 0, a[2]))
        wings(d, wf(t)[0], 0, fold=max(0, -wf(t)[0]))
        follow(d, tail, lambda tt: (8 * min(1, tt / 1.6), 12 * min(1, tt / 1.6), 0), t, lag=0.06, gain=1.0,
               grow=0.1, t0=0)
        return d
    out.append(clip(m, "misc.die", L, "hold", die))
    return out
