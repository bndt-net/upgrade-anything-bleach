"""Acidwire (second generation): a humanoid torso rising from a serpent's body.

A thick brown-green serpent body lies in a curve on the ground behind and rises in front into a hunched,
broad-shouldered torso; pale belly plates run up its front. Long clawed arms hang forward. The head is a horned
skull mask: a heavy brow over acid-green eyes, a short muzzle with a toothed jaw (the acid comes from here), and
two horns sweeping up and back. Spines down the back, a Hollow hole in the chest.
Hitbox 1.2 x 2.6 blocks (19.2 x 41.6 px). Bones: root, body, head, jaw, cero, arm_*(_lower), tail_1..8.
"""
import math

from geo import Model
from parts import hole, cero_marker
from registry import mob
from sculpt import blob, limb, spike, rseg, oseg, smat, curve, lerp, vadd
from anims2 import track, put, clip, follow, wave
from kit_hollow import eye_socket, sway, ramp

EYE = "#c8ff3a"


@mob("acidwire")
def acidwire():
    m = Model("acidwire", density=2.0, tex_max=512, rig="serpent")
    sc = smat(m, "scale", "#5f6a3c", light="#7b8752", dark="#48512d", edge="#272c18", style="hide", mottle=0.06)
    sc_dk = smat(m, "scale_dk", "#4a4a2c", light="#63633d", dark="#373720", edge="#1c1c10", style="hide")
    belly = smat(m, "belly", "#b8ad7c", light="#d0c696", dark="#958b5e", edge="#5c5537", style="ivory")
    mask = smat(m, "mask", "#ebe7da", light="#fcfaf2", dark="#c6bfae", edge="#867e70", style="ivory", ao=0.1, curve=0.06)
    teeth = smat(m, "teeth", "#f4f1e7", light="#ffffff", dark="#d2ccbc", edge="#948c7e", style="ivory", ao=0.0)
    claw = smat(m, "claw", "#d8d0bf", light="#eee8da", dark="#a89e8a", edge="#625a4c", style="ivory")
    mouth = m.mat("mouth", "#24301a", style="flat")

    # ------------------------------------------------------------------ serpent body on the ground (tail chain)
    tp = curve((0, 3.2, 2.0), (0, 3.0, 12.0), (-10.0, 2.6, 16.0), (-12.0, 2.2, 4.0), 8)
    widths = [6.4, 6.0, 5.4, 4.8, 4.0, 3.2, 2.4, 1.6]
    par = "root"
    for i in range(8):
        b = m.bone("tail_%d" % (i + 1), par, tp[i])
        if i < 7:
            rseg(b, tp[i], tp[i + 1], widths[i], widths[i] * 0.8, sc, k=0.7, overlap=1.0)
            spike(b, vadd(lerp(tp[i], tp[i + 1], 0.5), (0, widths[i] * 0.35, 0)),
                  vadd(lerp(tp[i], tp[i + 1], 0.7), (0, widths[i] * 0.35 + 1.4, 0)), 0.9, sc_dk, n=1)
        else:
            spike(b, tp[i], tp[i + 1], widths[i], sc, n=2, h0=widths[i] * 0.8)
        par = b.name

    # ------------------------------------------------------------------ body: the rise, then a hunched torso
    body = m.bone("body", "root", (0, 4.0, 0))
    rise = [(0, 3.2, 2.0), (0, 3.6, -2.6), (0, 9.0, -3.6), (0, 15.0, -1.8), (0, 20.0, 0.0)]
    limb(body, rise, [6.6, 6.4, 6.0, 5.4, 5.0], sc, heights=[5.4, 6.0, 5.6, 5.0, 4.6])
    for i in range(4):                                                                   # belly plates
        a, b_ = rise[i + 1], rise[min(4, i + 2)]
        p = lerp(a, b_, 0.3)
        q = (p[0], p[1], p[2] - 2.7)
        oseg(body, vadd(q, (0, -1.4, 0.2)), vadd(q, (0, 1.4, -0.2)), 4.0 - 0.3 * i, 0.6, belly)
    blob(body, (0, 21.4, 0.2), (3.6, 2.6, 2.8), sc, layers=2, ring=2)                    # waist
    blob(body, (0, 27.0, 0.6), (5.2, 4.4, 3.6), sc, layers=4, rot=(10, 0, 0))          # rib cage, hunched
    blob(body, (0, 25.6, -2.7), (2.9, 3.0, 1.1), belly, layers=3, ring=2)                # chest plates
    for sx in (-1, 1):
        blob(body, (sx * 5.6, 29.0, 0.8), (2.4, 2.4, 2.6), sc, layers=2, ring=2)       # shoulders
    hole(body, (0, 25.4, -3.7), (2.4, 2.4), "north", rim_mat=sc_dk, rim=0.4, depth=0.4)
    for i in range(5):                                                                   # back spines
        y = 31.0 - i * 2.4
        z = 3.4 + 0.3 * math.sin(i)
        spike(body, (0, y, z - 0.8), (0, y + 1.6, z + 2.4), 1.2, sc_dk, n=2, h0=1.8)

    # ------------------------------------------------------------------ arms: long, clawed
    for side, sgn in (("left", 1), ("right", -1)):
        sh, el, wr = (sgn * 6.4, 29.0, 0.6), (sgn * 8.4, 21.2, -0.8), (sgn * 8.6, 14.0, -3.4)
        a = m.bone("arm_" + side, "body", sh)
        limb(a, [sh, el], [3.0, 2.4], sc, sub=2)
        low = m.bone("arm_%s_lower" % side, "arm_" + side, el)
        blob(low, el, (1.3, 1.2, 1.3), sc, layers=1, ring=2)
        limb(low, [el, wr], [2.4, 1.9], sc, sub=1)
        spike(low, lerp(el, wr, 0.3), vadd(lerp(el, wr, 0.3), (sgn * 1.2, 0.6, 2.2)), 0.9, sc_dk, n=1)
        blob(low, (wr[0], wr[1] - 0.8, wr[2] - 0.4), (1.3, 1.2, 1.5), sc_dk, layers=2, ring=2)
        for i, dz in enumerate((-0.9, 0.0, 0.9)):
            b0 = (wr[0] + dz * 0.6 * sgn, wr[1] - 1.6, wr[2] - 1.2 + dz * 0.3)
            spike(low, b0, (b0[0], b0[1] - 4.2, b0[2] - 1.8), 0.8, claw, n=2, w1=0.25, bend=(0, 0, -0.6))

    # ------------------------------------------------------------------ head: horned skull mask
    head = m.bone("head", "body", (0, 31.2, -0.6))
    limb(head, [(0, 30.4, 0.0), (0, 32.6, -1.4)], [2.6, 2.4], sc)                       # neck
    blob(head, (0, 34.6, -2.4), (3.0, 3.0, 3.0), mask, layers=3)                         # cranium
    limb(head, [(0, 33.6, -4.6), (0, 32.8, -7.6)], [4.4, 3.2], mask, heights=[2.8, 2.2], k=0.75)
    rseg(head, (-3.0, 35.8, -4.6), (3.0, 35.8, -4.6), 1.6, 1.4, mask, k=0.75)          # heavy brow
    for sx in (-1, 1):
        eye_socket(head, (sx * 1.6, 34.6, -5.2), (1.7, 1.1), EYE, yaw=-sx * 16, iris_frac=0.55, roll=-sx * 10)
        rseg(head, (sx * 2.9, 34.0, -1.6), (sx * 2.2, 32.4, -5.4), 0.9, 2.0, mask, k=1.0)   # cheek
        pts = curve((sx * 2.2, 36.6, -2.4), (sx * 3.6, 39.0, -2.0), (sx * 4.4, 41.0, 0.6), (sx * 4.2, 41.4, 3.6), 4)
        for i in range(4):
            w = lerp(1.5, 0.45, i / 3)
            if i < 3:
                rseg(head, pts[i], pts[i + 1], w, w, mask, k=0.75, overlap=0.3)
            else:
                spike(head, pts[i], pts[i + 1], w, mask, n=1)
        for i in range(3):
            z = -5.2 - i * 1.0
            spike(head, (sx * lerp(1.6, 0.8, i / 2), 31.7, z), (sx * lerp(1.6, 0.8, i / 2), 30.8, z), 0.5, teeth, n=1,
                  w1=0.2)
    oseg(head, (0, 31.9, -4.2), (0, 31.8, -7.8), 2.8, 0.3, mouth)
    jaw = m.bone("jaw", "head", (0, 31.6, -2.4))
    limb(jaw, [(0, 31.0, -2.6), (0, 30.4, -7.2)], [3.4, 2.4], mask, heights=[1.3, 1.0], k=0.8)
    for i in range(4):
        x = -1.2 + 0.8 * i
        spike(jaw, (x, 31.0, -7.0 + 0.4 * abs(x)), (x, 31.8, -7.0 + 0.4 * abs(x)), 0.45, teeth, n=1, w1=0.2)
    cero_marker(m, "jaw", (0, 31.6, -9.0))

    m.params.update(anims=acidwire_anims)
    return m


# ============================================================================= animations
def acidwire_anims(m):
    out = []
    Z = (0, 0, 0)
    tail = ["tail_%d" % i for i in range(1, 9)]

    # ---- idle: the torso sways on its serpent body, tail tip curls, claws flex
    L = 3.2

    def idle(t):
        d = {}
        b = wave(t, L)
        put(d, "body", rot=(1.2 * b, 2 * wave(t, L * 2), 2.0 * wave(t, L, 0.25)))
        put(d, "head", rot=(-1.2 * b, -3 * wave(t, L * 2, 0.2), -1.5 * wave(t, L, 0.25)))
        put(d, "jaw", rot=(2 + 2 * wave(t, L, 0.4), 0, 0))
        for side, sg in (("left", 1), ("right", -1)):
            put(d, "arm_" + side, rot=(-4 + 2 * wave(t, L, 0.1 * sg), 0, -sg * (2 + b)))
            put(d, "arm_%s_lower" % side, rot=(-12 - 3 * wave(t, L, 0.2), 0, 0))
        sway(d, tail[4:], t, L, amp=(0, 5, 0), phase=-0.12, grow=0.3)
        return d
    out.append(clip(m, "misc.idle", L, True, idle, fps=10))

    # ---- walk: slithering - a wave runs down the serpent body, the torso counter-sways
    L = 1.3

    def walk(t):
        d = {}
        s = wave(t, L)
        put(d, "body", rot=(4, 6 * s, 5 * wave(t, L, 0.25)))
        put(d, "head", rot=(-4, -5 * s, -4 * wave(t, L, 0.25)))
        sway(d, tail, t, L, amp=(0, 8, 0), phase=-0.12, grow=0.05)
        for side, sg in (("left", 1), ("right", -1)):
            put(d, "arm_" + side, rot=(-8 + 10 * s * sg, 0, -sg * 6))
            put(d, "arm_%s_lower" % side, rot=(-15, 0, 0))
        return d
    out.append(clip(m, "move.walk", L, True, walk))

    # ---- strike: a raking claw swipe with the right arm, body twisting into it
    L = 0.75
    arm = track([(0, Z), (0.28, (-130, 0, 30), "out"), (0.42, (-25, 0, -35), "in"), (0.55, (-10, 0, -25), "out"), (L, Z)])
    low = track([(0, Z), (0.28, (-40, 0, 0), "out"), (0.42, (-5, 0, 0), "in"), (L, Z)])
    bod = track([(0, Z), (0.28, (-6, 24, 0), "out"), (0.42, (12, -24, 0), "in"), (L, Z)])

    def strike(t):
        d = {}
        put(d, "arm_right", rot=arm(t))
        put(d, "arm_right_lower", rot=low(t))
        put(d, "body", rot=bod(t))
        put(d, "head", rot=(0, -bod(t)[1] * 0.4, 0))
        put(d, "jaw", rot=(2 + 20 * ramp(t, 0.1, 0.3) * (1 - ramp(t, 0.5, L)), 0, 0))
        put(d, "arm_left", rot=(15 * ramp(t, 0.1, 0.3) * (1 - ramp(t, 0.5, L)), 0, -15 * ramp(t, 0.1, 0.3)))
        follow(d, tail[:5], lambda tt: (0, -bod(tt)[1] * 0.3, 0), t, lag=0.05, t0=0)
        return d
    out.append(clip(m, "attack.strike", L, False, strike))

    # ---- cast: acid spit - rears back, throat swells, lunges and spits
    L = 1.2
    bod = track([(0, Z), (0.45, (-16, 0, 0), "out"), (0.65, (-17, 0, 0)), (0.78, (16, 0, 0), "in"), (0.9, (14, 0, 0)),
                 (L, Z)])
    hd = track([(0, Z), (0.45, (-10, 0, 0), "out"), (0.65, (-10, 0, 0)), (0.78, (12, 0, 0), "in"), (L, Z)])
    jw = track([(0, (2, 0, 0)), (0.45, (10, 0, 0)), (0.7, (14, 0, 0)), (0.8, (48, 0, 0), "out"), (0.95, (45, 0, 0)),
                (L, (2, 0, 0))])

    def cast(t):
        d = {}
        put(d, "body", rot=bod(t))
        put(d, "head", rot=hd(t), scl=(1 + 0.06 * ramp(t, 0.3, 0.65) * (1 - ramp(t, 0.78, 0.9)), 1, 1))
        put(d, "jaw", rot=jw(t))
        k = ramp(t, 0.2, 0.45) * (1 - ramp(t, 0.9, L))
        put(d, "arm_left", rot=(-20 * k, 0, -20 * k))
        put(d, "arm_right", rot=(-20 * k, 0, 20 * k))
        follow(d, tail[:4], lambda tt: (-bod(tt)[0] * 0.15, 0, 0), t, lag=0.05, t0=0)
        return d
    out.append(clip(m, "attack.cast", L, False, cast))

    # ---- special: tail lash - twists away, then the whole serpent body whips round
    L = 1.3
    tw = track([(0, Z), (0.45, (0, 30, 0), "out"), (0.7, (0, -35, 0), "in"), (0.9, (0, -30, 0)), (L, Z)])

    def special(t):
        d = {}
        v = tw(t)
        put(d, "body", rot=(4 * ramp(t, 0, 0.4), v[1] * 0.6, 0))
        put(d, "head", rot=(0, -v[1] * 0.3, 0))
        for i, b in enumerate(tail):
            vv = tw(max(0, t - 0.035 * i))
            put(d, b, rot=(0, vv[1] * (0.25 + 0.03 * i), 0))
        put(d, "jaw", rot=(2 + 20 * ramp(t, 0.4, 0.7) * (1 - ramp(t, 0.9, L)), 0, 0))
        return d
    out.append(clip(m, "attack.special", L, False, special))

    # ---- hurt
    L = 0.4
    f = track([(0, (0,)), (0.1, (1,), "out"), (L, (0,))])

    def hurt(t):
        k = f(t)[0]
        d = {}
        put(d, "body", rot=(-12 * k, 6 * k, 4 * k))
        put(d, "head", rot=(-12 * k, 10 * k, 0))
        put(d, "jaw", rot=(2 + 22 * k, 0, 0))
        put(d, "arm_left", rot=(-20 * k, 0, -10 * k))
        put(d, "arm_right", rot=(-20 * k, 0, 10 * k))
        return d
    out.append(clip(m, "misc.hurt", L, False, hurt))

    # ---- die: the torso sags and topples forward onto the ground, tail goes slack
    L = 1.7
    bod = track([(0, Z), (0.35, (-15, 0, 4), "out"), (1.25, (80, 0, -10), "in"), (L, (76, 0, -10), "bounce")])
    hd = track([(0, Z), (0.35, (-25, 10, 0), "out"), (1.0, (10, 0, 0)), (L, (20, 0, 15), "bounce")])
    arms = track([(0, Z), (0.35, (-40, 0, 20), "out"), (1.25, (-80, 0, 20), "in"), (L, (-85, 0, 24))])

    def die(t):
        d = {}
        put(d, "body", rot=bod(t))
        put(d, "head", rot=hd(t))
        put(d, "jaw", rot=(2 + 30 * ramp(t, 0, 0.35), 0, 0))
        a = arms(t)
        put(d, "arm_left", rot=(a[0], 0, -a[2]))
        put(d, "arm_right", rot=(a[0], 0, a[2]))
        for i, b in enumerate(tail):
            put(d, b, rot=(0, 3 * ramp(t, 0.6, 1.6) * (1 if i % 2 else -1), 0))
        return d
    out.append(clip(m, "misc.die", L, "hold", die))
    return out
