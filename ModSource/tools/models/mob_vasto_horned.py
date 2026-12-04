"""The Horned One, Vasto Lorde form (second generation, final boss).

A tall, lean figure with chalk-white skin, tufts of red fur at the neck, wrists and ankles, very long ragged orange
hair falling to the waist, a Hollow hole in the middle of the chest, and a white skull mask with black stripes
running down from the eyes and two long horns sweeping out sideways and then forward. Cero gathers between the
horn tips. Hitbox 0.9 x 2.1 blocks (14.4 x 33.6 px); the horns reach outside it.
Bones: root, body, head, jaw, cero, horn_left/right, arm_*(_lower), leg_*(_lower), hair_1..4.
From memory, unverified.
"""
import math

from geo import Model
from parts import hole, cero_marker
from registry import mob
from sculpt import blob, limb, spike, rseg, oseg, smat, plate, curve, lerp, vadd
from anims2 import track, put, clip, follow, wave
from kit_hollow import humanoid2, vasto_set, eye_socket, ramp

EYE = "#f0d04a"


@mob("vasto_horned")
def vasto_horned():
    m = Model("vasto_horned", density=3.0, tex_max=512, rig="biped")
    skin = smat(m, "skin", "#ecebe6", light="#fbfaf7", dark="#c8c6be", edge="#86837a", style="soft", ao=0.12, hgrad=0.06)
    fur = smat(m, "fur", "#b0231c", light="#d8402f", dark="#7c140f", edge="#420806", style="shag")
    hair = smat(m, "hair", "#e2742a", light="#f69a48", dark="#b2521a", edge="#6c2f0b", style="shag")
    mask = smat(m, "mask", "#f3f1ea", light="#ffffff", dark="#cfcabe", edge="#8a8476", style="ivory", ao=0.08)
    horn = smat(m, "horn", "#e9e4d6", light="#faf7ef", dark="#bfb7a3", edge="#7b725e", style="ivory")
    teeth = smat(m, "teeth", "#f6f3ea", light="#ffffff", dark="#d3cdbe", edge="#958d7f", style="ivory", ao=0.0)
    claw = smat(m, "claw", "#2a2426", light="#45393b", dark="#171214", edge="#060405", style="soft")
    dark = m.mat("dark", "#0b080a", style="flat")

    P = humanoid2(m, skin, H=33.0, wide=1.0, claw_mat=claw, dens=1.0)
    s = P["s"]
    body, head = m.bones["body"], m.bones["head"]
    hole(body, (0, 23.0 * s, -2.0), (2.2, 2.2), "north", rim_mat=skin, rim=0.3, depth=0.4)
    # ribs and abdominal lines, faint grey
    for i in range(3):
        y = (17.4 + i * 1.5) * s
        rseg(body, (-2.0, y, -1.45), (2.0, y, -1.45), 0.35, 0.35, mask, k=1.0)
    # red fur: a ragged collar, wrist cuffs and ankle cuffs
    for i in range(8):
        a = i / 8 * 2 * math.pi
        c = (math.cos(a) * 2.2, 26.6 * s, math.sin(a) * 1.9)
        spike(body, c, (c[0] * 1.45, 25.4 * s - 0.6 * (i % 2), c[2] * 1.45), 1.4, fur, n=1)
    blob(body, (0, 26.7 * s, 0.1), (2.6, 0.9, 2.2), fur, layers=1, ring=2)
    for side, sgn in (("left", 1), ("right", -1)):
        wr = P["wr_" + side]
        low = m.bones["arm_%s_lower" % side]
        blob(low, vadd(wr, (0, 1.0, 0)), (1.25, 0.9, 1.25), fur, layers=1, ring=2)
        for k in range(3):
            a = k / 3 * 2 * math.pi
            c = vadd(wr, (math.cos(a) * 0.9, 1.3, math.sin(a) * 0.9))
            spike(low, c, vadd(c, (math.cos(a) * 0.8, -1.4, math.sin(a) * 0.8)), 0.8, fur, n=1)
        leg = m.bones["leg_%s_lower" % side]
        ax = sgn * 1.55
        blob(leg, (ax, 2.4, 0), (1.35, 1.0, 1.35), fur, layers=1, ring=2)
        for k in range(4):
            a = k / 4 * 2 * math.pi + 0.4
            c = (ax + math.cos(a) * 1.0, 2.6, math.sin(a) * 1.0)
            spike(leg, c, (c[0] + math.cos(a) * 0.7, 1.0, c[2] + math.sin(a) * 0.7), 0.8, fur, n=1)

    # ------------------------------------------------------------------ mask
    hc, hr = P["head_c"], P["head_r"]
    blob(head, hc, (hr[0] * 1.03, hr[1] * 1.02, hr[2]), mask, layers=4, dens=1.4)
    face = head.cube((2.8 * s, 2.6 * s, 0.25), c=(0, hc[1] + 0.1 * s, -hr[2] - 0.05), mat=mask, dens=4.0)

    def stripes(fc):
        for cx in (0.27, 0.73):
            fc.frect(cx - 0.06, 0.0, cx + 0.06, 0.45, "#141012")      # stripe over the brow
            fc.frect(cx - 0.05, 0.55, cx + 0.05, 1.0, "#141012")      # stripe down the cheek
            fc.ellipse(cx, 0.52, 0.15, 0.11, "#0b080a")
            fc.ellipse(cx, 0.52, 0.07, 0.07, EYE, glow=True)
    face.decal("north", stripes)
    oseg(head, (-1.3 * s, hc[1] - 1.1 * s, -hr[2] - 0.1), (1.3 * s, hc[1] - 1.1 * s, -hr[2] - 0.1), 0.35, 0.5, dark,
         dens=3.0)
    for i in range(7):
        x = (-1.2 + 0.4 * i) * s
        head.cube((0.25, 0.45, 0.3), tc=(x, hc[1] - 0.9 * s, -hr[2] - 0.25), mat=teeth, dens=3.0)
    jaw = m.bone("jaw", "head", (0, hc[1] - 1.1 * s, -0.2))
    blob(jaw, (0, hc[1] - 1.9 * s, -0.9), (1.35 * s, 0.6 * s, 1.25 * s), mask, layers=1, ring=2, dens=1.4)
    for i in range(6):
        x = (-1.0 + 0.4 * i) * s
        jaw.cube((0.25, 0.45, 0.3), bc=(x, hc[1] - 1.55 * s, -hr[2] + 0.0), mat=teeth, dens=3.0)
    # horns: out sideways from the temples, then curving forward, with black bands near the base
    tips = []
    for side, sx in (("left", 1), ("right", -1)):
        base = (sx * 2.0 * s, hc[1] + 1.2 * s, -0.3)
        hb = m.bone("horn_" + side, "head", base)
        pts = curve(base, (sx * 5.0, hc[1] + 2.0 * s, 0.2), (sx * 7.6, hc[1] + 2.6 * s, -1.8),
                    (sx * 8.2, hc[1] + 3.2 * s, -6.2), 6)
        for i in range(6):
            w = lerp(1.5, 0.4, i / 5)
            mt = claw if i == 1 else horn
            if i < 5:
                rseg(hb, pts[i], pts[i + 1], w, w, mt, k=0.75, overlap=0.25)
            else:
                spike(hb, pts[i], pts[i + 1], w, horn, n=1)
        tips.append(pts[-1])
    cero_marker(m, "head", (0, hc[1] + 1.4 * s, -hr[2] - 3.0))

    # ------------------------------------------------------------------ hair: long ragged mane down the back
    hcap = blob(head, (0, hc[1] + 0.5 * s, hc[2] + 0.5), (hr[0] * 1.12, hr[1] * 0.95, hr[2] * 1.0), hair, layers=3,
                ylim=(0.35, 1.0))
    blob(head, (0, hc[1] - 0.2 * s, hc[2] + 1.3), (hr[0] * 1.1, hr[1] * 0.9, hr[2] * 0.7), hair, layers=2, ring=2)
    for x in (-1.6, -0.6, 0.6, 1.6):
        spike(head, (x * s, hc[1] + 2.0 * s, -hr[2] + 0.6), (x * 1.3 * s, hc[1] + 1.1 * s, -hr[2] - 0.2), 0.9, hair, n=1)
    y0 = hc[1] - 0.4 * s
    par = "head"
    prev = (0, y0, hr[2] * 0.9)
    for k in range(4):
        nxt = (0, y0 - (k + 1) * 4.0, hr[2] * 0.9 + 0.3 + k * 0.25)
        b = m.bone("hair_%d" % (k + 1), par, prev)
        w = lerp(5.6, 3.6, k / 3)
        oseg(b, prev, nxt, 1.4, w, hair, overlap=0.5)
        for j, dx in enumerate((-0.4, 0.0, 0.4)):
            if k == 3 or j != 1:
                spike(b, (dx * w, nxt[1] + 0.8, nxt[2]), (dx * w * 1.25, nxt[1] - 1.6, nxt[2] + 0.3), 1.0, hair, n=1)
        par, prev = b.name, nxt

    m.params.update(anims=horned_anims, hs=s)
    return m


def horned_anims(m):
    Z = (0, 0, 0)
    hair = ["hair_1", "hair_2", "hair_3", "hair_4"]

    def extra(d, t, name):
        for i, b in enumerate(hair):
            put(d, b, rot=(2 + 2 * wave(t, 1.8, -0.25 * i), 0, 2.5 * wave(t, 2.3, -0.3 * i)))

    # cast: Cero between the horns - head lowers, horns aimed forward, charges, then recoils with the blast
    Lc = 1.6
    hd = track([(0, Z), (0.4, (22, 0, 0), "out"), (1.1, (24, 0, 0)), (1.2, (-14, 0, 0), "out"), (Lc, Z)])
    bod = track([(0, Z), (0.4, (12, 0, 0), "out"), (1.1, (14, 0, 0)), (1.2, (-8, 0, 0), "out"), (Lc, Z)])

    def cast(t):
        d = {}
        tr = 0.6 * math.sin(t * 60) if 0.4 < t < 1.1 else 0
        put(d, "head", rot=vadd(hd(t), (tr, 0, 0)))
        put(d, "body", rot=bod(t))
        put(d, "jaw", rot=(18 * ramp(t, 0.3, 0.6) * (1 - ramp(t, 1.25, Lc)), 0, 0))
        k = ramp(t, 0.2, 0.5) * (1 - ramp(t, 1.3, Lc))
        put(d, "arm_left", rot=(10 * k, 0, -25 * k))
        put(d, "arm_right", rot=(10 * k, 0, 25 * k))
        put(d, "leg_left", rot=(-14 * k, 0, 0))
        put(d, "leg_right", rot=(10 * k, 0, 0))
        extra(d, t, "attack.cast")
        for i, b in enumerate(hair):
            put(d, b, rot=(4 + 9 * ramp(t, 1.1, 1.25) * (1 - ramp(t, 1.25, Lc)), 0, 0))
        return d
    cast_clip = clip(m, "attack.cast", Lc, False, cast)

    # special: teleport dash - crouch, vanish (scaled to nothing), reappear far ahead mid-slash, recover
    L = 1.4
    rp = track([(0, Z), (0.3, (0, -2.0, 0), "out"), (0.4, (0, -2.0, 0)), (0.42, (0, 0, -18.0)), (0.75, (0, -1.0, -18.0)),
                (1.0, (0, 0, -18.0), "out"), (L, Z)])
    arm = track([(0, Z), (0.3, (-40, 0, 30), "out"), (0.45, (-130, 0, 30)), (0.65, (-20, 0, -30), "in"), (1.0, (-10, 0, -20)),
                 (L, Z)])

    def special(t):
        d = {}
        sc = 1.0
        if 0.32 < t < 0.46:
            sc = max(0.05, 1 - (t - 0.32) / 0.04) if t < 0.38 else min(1.0, (t - 0.42) / 0.04) if t > 0.42 else 0.05
        put(d, "root", pos=rp(t), scl=(sc, sc, sc))
        put(d, "arm_right", rot=arm(t))
        put(d, "arm_right_lower", rot=(-25 * ramp(t, 0.3, 0.45) * (1 - ramp(t, 0.6, 0.9)), 0, 0))
        k = ramp(t, 0.1, 0.3) * (1 - ramp(t, 1.0, L))
        put(d, "body", rot=(15 * k, 20 * ramp(t, 0.3, 0.45) - 35 * ramp(t, 0.45, 0.65) + 15 * ramp(t, 0.9, L), 0))
        put(d, "leg_left", rot=(-35 * k, 0, 0))
        put(d, "leg_left_lower", rot=(40 * k, 0, 0))
        put(d, "leg_right", rot=(20 * k, 0, 0))
        put(d, "leg_right_lower", rot=(30 * k, 0, 0))
        put(d, "arm_left", rot=(25 * k, 0, -15 * k))
        extra(d, t, "attack.special")
        for b in hair:
            put(d, b, rot=(10 * ramp(t, 0.42, 0.6) * (1 - ramp(t, 0.8, L)), 0, 0))
        return d
    special_clip = clip(m, "attack.special", L, False, special)
    return vasto_set(m, special_clip, cast=cast_clip, extra=extra)
