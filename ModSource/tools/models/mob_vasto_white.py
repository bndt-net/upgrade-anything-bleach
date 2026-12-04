"""White, Vasto Lorde form (second generation).

A lean, human-proportioned figure in segmented black armour-hide with white accents (pauldrons, knee caps, claws),
a Hollow hole through the middle of the chest, and a white mask: a smooth skull face with narrow black eye slits
and yellow irises, a toothed jaw, a ridge down the forehead and two horns that sweep forward and up from the
temples. The right forearm grows into a long white bone blade.
Hitbox 0.9 x 2.1 blocks (14.4 x 33.6 px). Bones: root, body, head, jaw, cero, arm_*(_lower), leg_*(_lower), blade.
"""
import math

from geo import Model
from parts import hole, cero_marker
from registry import mob
from sculpt import blob, limb, spike, rseg, oseg, smat, plate, curve, lerp, vadd
from anims2 import track, put, clip, follow, wave
from kit_hollow import humanoid2, vasto_set, eye_socket, ramp

EYE = "#ffd23a"


@mob("vasto_white")
def vasto_white():
    m = Model("vasto_white", density=3.0, tex_max=512, rig="biped")
    blk = smat(m, "black", "#1b1a20", light="#3a3843", dark="#111015", edge="#060508", style="hide", noise=0.02,
               ao=0.12, hgrad=0.06)
    shade = smat(m, "shade", "#2a2832", light="#45424f", dark="#1a1920", edge="#0a090c", style="soft")
    white = smat(m, "white", "#eeebe2", light="#fdfcf8", dark="#c9c4b6", edge="#878174", style="ivory", ao=0.08)
    teeth = smat(m, "teeth", "#f6f3ea", light="#ffffff", dark="#d3cdbe", edge="#958d7f", style="ivory", ao=0.0)
    dark = m.mat("dark", "#07050a", style="flat")

    P = humanoid2(m, blk, H=32.0, wide=1.05, shade=shade, claw_mat=white, hand_mat=blk, dens=1.0)
    s = P["s"]
    body, head = m.bones["body"], m.bones["head"]
    # armour seams and white accents
    for i in range(3):
        y = (17.6 + i * 1.6) * s
        rseg(body, (-2.3, y, -1.5), (2.3, y, -1.5), 0.4, 0.4, shade, k=1.0)                    # abdominal plates
    hole(body, (0, 23.4 * s, -2.05), (2.0, 2.0), "north", rim_mat=white, rim=0.35, depth=0.4)
    for side, sgn in (("left", 1), ("right", -1)):
        a = m.bones["arm_" + side]
        blob(a, (sgn * 4.3, 25.5 * s, 0), (1.5, 1.0, 1.5), white, layers=2, ring=2)             # pauldron
        spike(a, (sgn * 4.8, 26.0 * s, 0.4), (sgn * 6.0, 27.6 * s, 1.8), 0.9, white, n=1)
        low = m.bones["leg_%s_lower" % side]
        blob(low, (sgn * 1.55 * 1.05, 8.7 * s, -0.9), (1.0, 0.9, 0.7), white, layers=2, ring=2)  # knee cap
    # blade on the right forearm
    wr, el = P["wr_right"], P["el_right"]
    bl = m.bone("blade", "arm_right_lower", wr)
    top = (wr[0] - 0.2, wr[1] + 2.4, wr[2] - 0.6)
    tip = (wr[0] - 0.4, wr[1] - 11.5, wr[2] - 2.6)
    for k in range(4):
        a, b = lerp(top, tip, k / 4), lerp(top, tip, (k + 1) / 4)
        wd = lerp(2.0, 0.9, (k + 0.5) / 4)
        if k < 3:
            oseg(bl, a, b, 0.5, wd, white, overlap=0.3, dens=1.5)
        else:
            spike(bl, a, b, 0.5, white, h0=wd, n=2, dens=1.5)

    # ------------------------------------------------------------------ mask
    hc, hr = P["head_c"], P["head_r"]
    blob(head, hc, (hr[0] * 1.02, hr[1], hr[2]), white, layers=4, dens=1.4)
    blob(head, (0, hc[1] - 1.4 * s, -0.5), (1.5 * s, 0.9 * s, 1.5 * s), white, layers=2, ring=2, dens=1.4)
    rseg(head, (0, hc[1] + 2.3 * s, -1.0), (0, hc[1] + 0.4 * s, -2.4), 0.7, 0.6, white, k=1.0)          # forehead ridge
    for sx in (-1, 1):
        eye_socket(head, (sx * 0.95 * s, hc[1] + 0.2 * s, -hr[2] - 0.05), (1.5 * s, 0.55 * s), EYE, iris_frac=0.45,
                   roll=sx * 12, depth=0.4)
        pts = curve((sx * 1.7 * s, hc[1] + 1.3 * s, -0.6), (sx * 3.2 * s, hc[1] + 2.4 * s, -1.4),
                    (sx * 3.8 * s, hc[1] + 4.2 * s, -3.0), (sx * 3.2 * s, hc[1] + 5.6 * s, -4.6), 4)
        for i in range(4):
            w = lerp(1.1, 0.35, i / 3)
            if i < 3:
                rseg(head, pts[i], pts[i + 1], w, w, white, k=0.75, overlap=0.25)
            else:
                spike(head, pts[i], pts[i + 1], w, white, n=1)
    oseg(head, (-1.2 * s, hc[1] - 1.0 * s, -hr[2] - 0.05), (1.2 * s, hc[1] - 1.0 * s, -hr[2] - 0.05), 0.4, 0.6, dark,
         dens=3.0)
    for i in range(6):
        x = (-1.0 + 0.4 * i) * s
        head.cube((0.25, 0.5, 0.3), tc=(x, hc[1] - 0.75 * s, -hr[2] - 0.2), mat=teeth, dens=3.0)
    jaw = m.bone("jaw", "head", (0, hc[1] - 1.0 * s, -0.2))
    blob(jaw, (0, hc[1] - 1.9 * s, -0.9), (1.3 * s, 0.6 * s, 1.2 * s), white, layers=1, ring=2, dens=1.4)
    for i in range(5):
        x = (-0.8 + 0.4 * i) * s
        jaw.cube((0.25, 0.5, 0.3), bc=(x, hc[1] - 1.5 * s, -hr[2] + 0.05), mat=teeth, dens=3.0)
    cero_marker(m, "jaw", (0, hc[1] - 1.0 * s, -4.0))

    m.params.update(anims=white_anims, hs=s)
    return m


def white_anims(m):
    Z = (0, 0, 0)
    # special: blade rush - sinks low, blurs forward with the blade thrust out, slides to a stop
    L = 1.3
    rp = track([(0, Z), (0.35, (0, -2.0, 1.5), "out"), (0.55, (0, -1.6, -14.0), "in"), (0.75, (0, -1.0, -16.0), "out"),
                (L, Z)])
    arm = track([(0, Z), (0.35, (-30, 0, 20), "out"), (0.55, (-95, -10, -5), "in"), (0.8, (-92, -10, -5)), (L, Z)])
    bod = track([(0, Z), (0.35, (18, 15, 0), "out"), (0.55, (25, -10, 0), "in"), (0.8, (20, -10, 0)), (L, Z)])
    legl = track([(0, Z), (0.35, (-40, 0, 0), "out"), (0.55, (-55, 0, 0)), (0.8, (-50, 0, 0)), (L, Z)])
    legr = track([(0, Z), (0.35, (30, 0, 0), "out"), (0.55, (45, 0, 0)), (0.8, (40, 0, 0)), (L, Z)])

    def special(t):
        d = {}
        put(d, "root", pos=rp(t))
        put(d, "arm_right", rot=arm(t))
        put(d, "arm_right_lower", rot=(-5, 0, 0))
        put(d, "body", rot=bod(t))
        put(d, "head", rot=(-bod(t)[0] * 0.7, -bod(t)[1] * 0.6, 0))
        put(d, "arm_left", rot=(30 * ramp(t, 0.3, 0.55) * (1 - ramp(t, 0.85, L)), 0, -20 * ramp(t, 0.3, 0.55)))
        put(d, "leg_left", rot=legl(t))
        put(d, "leg_left_lower", rot=(-legl(t)[0] * 0.9, 0, 0))
        put(d, "leg_right", rot=legr(t))
        put(d, "leg_right_lower", rot=(legr(t)[0] * 0.6, 0, 0))
        return d
    return vasto_set(m, clip(m, "attack.special", L, False, special))
