"""Harribel, Vasto Lorde form (third generation: redesigned 2026-12-04, squat proportions of 2026-12-03).

A sturdy, feminine Vasto Lorde about 2 blocks tall: tan skin, long blonde hair (a full fringe framing green eyes,
side locks over the cheeks, layered locks down the back), white bone armour that stands proud of the skin.
  * mask: a high collar that covers the neck and the lower face like a shark's jaw, a row of teeth on its top
    edge, cheek guards wrapping back to the ears and a flared collar ring behind
  * shark-fin pauldrons (the right fin taller), a breastplate shaped over the bust with a row of downward teeth
    along its lower edge, a back plate with a spine ridge, side plates over the ribs
  * a bare midriff with the Hollow hole low on the torso, a bone belt, front and back loin plates, layered tassets
    on the hips; bare thighs; kneecaps with a forward spike, greaves with a front ridge, pointed sabatons
  * left forearm: bone bracer and a hand; right forearm: a bone gauntlet that grows a long, broad, flat blade
    (shark-fin profile: straight raised spine, curved bevelled edge, tip below the knee)
Proportions after the user's 2026-12-03 reshape: shorter, wider, the head about a fifth larger than realistic.
Hitbox 0.8 x 2.0 blocks (12.8 x 32 px); blade and fins reach outside it.
Bones: root, body, head, jaw, arm_*(_lower), leg_*(_lower), blade, cero, braid_1..3 (the three long back locks).
Materials: skin, armour, armour_dk, teeth, blade, edge, hair, hair_dk.
"""
import math

from geo import Model
from parts import hole, cero_marker
from registry import mob
from sculpt import blob, limb, spike, rseg, oseg, smat, plate, curve, lerp, vadd, vsub, vmul, vnorm
from anims2 import track, put, clip, wave
from kit_hollow import vasto_set, ramp, eye_socket, scale_model

GREEN = "#3ee08e"

# ------------------------------------------------------------------ key points (model px, feet at y = 0)
HIP_Y = 13.9                    # leg pivots / body pivot
SHOULDER = (5.4, 22.3, 0.0)     # arm pivot (x mirrored)
ELBOW = (6.0, 18.2, 0.3)
WRIST = (6.4, 14.4, -0.2)
KNEE = (2.05, 7.5, -0.3)
ANKLE = (1.95, 1.7, 0.3)
HEAD_C = (0.0, 27.1, 0.05)      # skull centre
HEAD_R = (2.45, 2.75, 2.55)     # skull radii (about 1.2 x realistic)
SCALE = 1.06                    # uniform scale applied after building (feet stay on the ground)


def mx(p, sx):
    """Mirror a +X point to side sx (1 = left, -1 = right)."""
    return (p[0] * sx, p[1], p[2])


@mob("vasto_harribel")
def vasto_harribel():
    m = Model("vasto_harribel", density=3.0, tex_max=512, rig="biped")
    skin = smat(m, "skin", "#c48d5e", light="#d9a777", dark="#a06c43", edge="#6a4326", style="soft", ao=0.12,
                hgrad=0.05)
    arm = smat(m, "armour", "#eeeae0", light="#fdfcf8", dark="#cdc6b6", edge="#8a8273", style="soft", ao=0.1, noise=0.02)
    armd = smat(m, "armour_dk", "#d8d1c1", light="#ebe6da", dark="#b7ae9c", edge="#776f61", style="soft", ao=0.06, noise=0.02)
    teeth = smat(m, "teeth", "#f8f5ec", light="#ffffff", dark="#d6d0c1", edge="#958d7f", style="soft", ao=0.0)
    steel = smat(m, "blade", "#d6d6d0", light="#ebebe6", dark="#b2b1a8", edge="#6f6d61", style="soft", ao=0.0, noise=0.015,
                 hgrad=0.02)
    edge = smat(m, "edge", "#f7fcff", light="#ffffff", dark="#d8e6ee", edge="#9fb4c2", style="soft", ao=0.0,
                noise=0.01, hgrad=0.0)
    hair = smat(m, "hair", "#e8c55c", light="#f8de86", dark="#c69e3a", edge="#7d5f1b", style="shag")
    gum = smat(m, "gum", "#3a1c1e", light="#55292a", dark="#261113", edge="#120708", style="soft", ao=0.0, hgrad=0.0)
    hdk = smat(m, "hair_dk", "#d3ad46", light="#e9c868", dark="#ad8630", edge="#6a4f15", style="shag")

    # ================================================================== legs
    for side, sx in (("left", 1), ("right", -1)):
        hip, knee, ank = (sx * 2.3, HIP_Y, 0.0), mx(KNEE, sx), mx(ANKLE, sx)
        x = knee[0]
        leg = m.bone("leg_" + side, "root", hip)
        limb(leg, [hip, lerp(hip, knee, 0.45), knee], [3.9, 3.5, 2.7], skin, heights=[4.0, 3.5, 2.8])   # bare thigh
        low = m.bone("leg_%s_lower" % side, "leg_" + side, knee)
        blob(low, knee, (1.4, 1.0, 1.4), skin, layers=2, ring=2)
        mid = lerp(knee, ank, 0.4)
        limb(low, [knee, mid, ank], [2.7, 3.0, 2.0], skin, heights=[2.8, 3.2, 2.1])                     # calf
        # greave: armour over the front and sides, the back of the calf stays bare
        g0, g1, g2 = (x, 6.6, -0.75), (sx * 2.0, 4.6, -0.5), (sx * 1.95, 1.9, -0.05)
        limb(low, [g0, g1, g2], [3.25, 3.4, 2.55], arm, heights=[2.6, 2.9, 2.15])
        oseg(low, (x, 6.5, -2.15), (sx * 1.95, 2.5, -1.25), 0.7, 0.55, armd)                         # front ridge
        blob(low, (x, 6.95, -1.45), (1.1, 0.8, 0.65), arm, layers=2, ring=2)                            # kneecap
        blob(low, (x, 6.55, -0.6), (1.75, 0.35, 1.6), armd, layers=1, ring=2)                           # greave rim
        blob(low, (sx * 1.95, 1.75, 0.15), (1.4, 0.5, 1.45), armd, layers=1, ring=3)                    # ankle ring
        # sabaton: pointed bone foot
        limb(low, [(sx * 1.95, 1.15, 0.25), (sx * 1.95, 0.7, -2.4)], [2.3, 1.8], arm, heights=[1.6, 1.1])
        spike(low, (sx * 1.95, 0.6, -2.5), (sx * 1.95, 0.35, -3.8), 1.3, arm, n=1, h0=0.8)
        low.cube((2.1, 1.25, 1.5), bc=(sx * 1.95, 0.0, 1.0), mat=armd)                                  # heel
        low.cube((2.25, 0.45, 4.3), bc=(sx * 1.95, 0.02, -0.85), mat=armd)                              # sole

    # ================================================================== torso
    body = m.bone("body", "root", (0, HIP_Y, 0))
    blob(body, (0, 14.6, 0.2), (3.9, 1.9, 2.4), skin, layers=3)                       # pelvis
    blob(body, (0, 17.0, 0.25), (2.9, 1.5, 2.0), skin, layers=2, ring=2)              # narrow waist (bare midriff)
    blob(body, (0, 20.3, 0.1), (3.9, 2.6, 2.4), skin, layers=3)                       # rib cage
    blob(body, (0, 22.4, 0.4), (3.6, 0.9, 2.0), skin, layers=1, ring=2)               # trapezius
    for sx in (-1, 1):
        blob(body, (sx * 5.0, 21.9, 0.1), (1.5, 1.5, 1.6), skin, layers=2, ring=2)    # deltoid
    # breastplate shaped over the bust
    plate(body, (0, 20.5, -1.9), 7.0, 4.6, 1.2, arm, layers=4, bulge=0.5, round_=0.6)
    for sx in (-1, 1):
        blob(body, (sx * 1.6, 20.6, -2.55), (1.75, 1.45, 1.0), arm, layers=2, ring=3)
        body.cube((0.8, 3.6, 3.4), c=(sx * 3.95, 20.2, -0.2), mat=armd, rot=(0, 0, -sx * 5), piv=(sx * 3.95, 20.2, -0.2))
    oseg(body, (0, 22.4, -3.05), (0, 18.6, -2.85), 0.55, 0.6, armd)                   # sternum keel
    for i, x in enumerate((-2.6, -1.55, -0.5, 0.5, 1.55, 2.6)):                       # teeth along the lower edge
        L = 1.25 if i in (1, 4) else 0.95
        spike(body, (x, 18.55, -2.5), (x * 0.96, 18.55 - L, -2.6), 0.62, teeth, n=1, h0=0.5, w1=0.16)
    # back plate and spine ridge
    plate(body, (0, 20.6, 2.15), 6.6, 4.4, 1.0, arm, layers=3, bulge=0.5, round_=0.6, rot=(0, 180, 0))
    oseg(body, (0, 22.6, 3.0), (0, 18.0, 2.75), 0.6, 0.6, armd)
    # Hollow hole low on the torso
    hole(body, (0, 16.35, -1.72), (1.3, 1.4), "north", rim_mat=arm, rim=0.3, depth=0.3)
    # belt, loin plates, tassets
    blob(body, (0, 15.2, 0.2), (4.15, 0.55, 2.65), armd, layers=1, ring=3)
    for i, (w, y) in enumerate(((3.4, 14.1), (2.6, 13.0), (1.6, 11.95), (0.8, 11.0))):           # front loin plate
        body.cube((w, 1.15, 0.75 + 0.05 * (i % 2)), c=(0, y, -2.55 - 0.08 * i), mat=arm if i % 2 == 0 else armd)
    for i, (w, y) in enumerate(((3.6, 14.1), (2.6, 13.0), (1.4, 12.0))):                         # back loin plate
        body.cube((w, 1.15, 0.75 + 0.05 * (i % 2)), c=(0, y, 2.85 + 0.08 * i), mat=arm if i % 2 == 0 else armd)
    for sx in (-1, 1):
        c1, c2, c3 = (sx * 4.2, 13.7, -0.1), (sx * 4.6, 12.1, -0.2), (sx * 4.95, 10.7, -0.3)
        body.cube((0.8, 2.6, 3.6), c=c1, mat=arm, rot=(0, 0, -sx * 16), piv=c1)
        body.cube((0.7, 2.2, 3.1), c=c2, mat=armd, rot=(0, 0, -sx * 19), piv=c2)
        body.cube((0.6, 1.8, 2.5), c=c3, mat=arm, rot=(0, 0, -sx * 22), piv=c3)

    # ================================================================== arms
    for side, sx in (("left", 1), ("right", -1)):
        sh, el, wr = mx(SHOULDER, sx), mx(ELBOW, sx), mx(WRIST, sx)
        a = m.bone("arm_" + side, "body", sh)
        limb(a, [sh, lerp(sh, el, 0.4), el], [2.5, 2.35, 2.0], skin, heights=[2.6, 2.4, 2.0])          # bare upper arm
        # shark-fin pauldron: domed shell, a stepped lower rim, a swept dorsal fin
        blob(a, (sx * 5.65, 22.5, 0.1), (1.95, 1.35, 2.15), arm, layers=2, ring=3, ylim=(-0.3, 1.0))
        blob(a, (sx * 5.85, 21.4, 0.1), (1.7, 0.45, 1.9), armd, layers=1, ring=2)
        top = 29.2 if sx < 0 else 27.6
        pts = curve((sx * 5.95, 23.2, 0.5), (sx * 6.1, 24.8, 0.9), (sx * 6.2, top - 1.4, 2.2), (sx * 6.35, top, 3.8), 4)
        for i in range(4):
            chord = lerp(4.4, 1.3, i / 3)
            oseg(a, pts[i], pts[i + 1], 0.55 + 0.04 * (i % 2), chord, arm, overlap=0.35)
        spike(a, pts[4], vadd(pts[4], (sx * 0.1, 0.8, 1.2)), 0.5, arm, n=1, h0=0.9)
        low = m.bone("arm_%s_lower" % side, "arm_" + side, el)
        if side == "left":
            limb(low, [el, lerp(el, wr, 0.35), wr], [2.0, 2.0, 1.5], skin, heights=[2.0, 2.1, 1.4])
            rseg(low, lerp(el, wr, 0.2), lerp(el, wr, 0.95), 2.4, 2.45, arm, k=0.7)                     # bracer
            oseg(low, vadd(lerp(el, wr, 0.2), (sx * 1.2, 0, 0)), vadd(lerp(el, wr, 0.9), (sx * 1.15, 0, 0)), 0.45,
                 0.7, armd)
            spike(low, vadd(el, (0, -0.4, 0.8)), vadd(el, (sx * 0.1, -1.0, 2.5)), 0.85, arm, n=1)        # elbow spur
            blob(low, (wr[0], wr[1] - 0.9, wr[2]), (0.65, 1.0, 0.95), skin, layers=2, ring=2, dens=1.5)   # hand
            for i, dz in enumerate((-0.65, -0.22, 0.22, 0.65)):
                L = 1.9 if i in (1, 2) else 1.6
                b0 = (wr[0] + sx * 0.05, wr[1] - 1.7, wr[2] + dz)
                t0 = (wr[0] + sx * 0.12, wr[1] - 1.7 - L, wr[2] + dz * 1.1 - 0.3)
                oseg(low, b0, t0, 0.42, 0.42, skin, overlap=0.2, dens=1.5)
            oseg(low, (wr[0] - sx * 0.35, wr[1] - 1.0, wr[2] - 0.8), (wr[0] - sx * 0.5, wr[1] - 2.2, wr[2] - 1.15),
                 0.44, 0.44, skin, dens=1.5)                                                           # thumb
        else:
            limb(low, [el, lerp(el, wr, 0.3)], [2.0, 2.0], skin, heights=[2.0, 2.1])
            g = [lerp(el, wr, 0.12), lerp(el, wr, 0.6), vadd(wr, (0, -0.4, 0))]
            limb(low, g, [2.5, 2.8, 3.1], arm, heights=[2.5, 2.9, 3.3])                                 # gauntlet
            oseg(low, vadd(g[0], (sx * 1.3, 0, 0)), vadd(g[2], (sx * 1.62, 0, 0)), 0.45, 0.75, armd)    # outer ridge
            oseg(low, vadd(g[0], (0, 0, -1.3)), vadd(g[2], (0, 0, -1.7)), 0.75, 0.45, armd)            # front ridge
            spike(low, vadd(el, (0, -0.4, 0.8)), vadd(el, (sx * 0.1, -1.2, 2.8)), 1.0, arm, n=1)        # elbow spur
            blob(low, (wr[0], wr[1] - 0.35, wr[2]), (1.8, 0.55, 1.95), armd, layers=1, ring=3)            # wrist flare
            blade(m, wr, steel, edge, armd)

    # ================================================================== head
    head = m.bone("head", "body", (0, 23.2, 0))
    hc, hr = HEAD_C, HEAD_R
    limb(head, [(0, 22.4, 0.3), (0, 25.0, 0.1)], [2.2, 2.0], skin)                               # neck
    blob(head, hc, hr, skin, layers=4, dens=1.3)                                                 # skull
    oseg(head, (-1.75, 28.5, -2.5), (1.75, 28.5, -2.5), 0.55, 0.45, skin, dens=1.5)              # brow
    head.cube((0.55, 0.9, 0.5), c=(0, 27.15, -2.7), mat=skin, dens=2.0)                           # nose bridge
    for sx in (-1, 1):
        eye_socket(head, (sx * 0.95, 27.75, -2.5), (1.15, 0.8), GREEN, iris_frac=0.55, depth=0.3, dark="#160d10",
                   dens=3.0)

    # mask: lower face and neck, a high collar with a row of teeth on top
    jaw = m.bone("jaw", "head", (0, 26.4, 0.6))
    front = plate(jaw, (0, 24.9, -1.95), 4.9, 3.2, 1.4, arm, layers=4, bulge=0.6, round_=0.7, dens=1.5)

    def seams(fc):
        fc.fline(0.5, 0.0, 0.5, 1.0, 1)
    for c in front[2:]:
        c.decal("north", seams)
    jaw.cube((4.0, 0.6, 0.4), c=(0, 26.45, -2.6), mat=gum, dens=2.0)                             # gum behind the teeth
    for sx in (-1, 1):
        cg = oseg(jaw, (sx * 2.2, 26.4, -1.75), (sx * 2.45, 23.6, -1.0), 0.8, 2.6, arm, dens=2.0)  # cheek guard

        def gills(fc):
            for k in range(3):
                fc.fline(0.25 + 0.2 * k, 0.25, 0.38 + 0.2 * k, 0.75, 0)
        cg.decal("west" if sx > 0 else "east", gills)
        oseg(jaw, (sx * 2.55, 26.3, -0.6), (sx * 2.7, 24.0, 0.3), 0.6, 1.6, armd, dens=1.5)        # ear plate
    for i in range(8):
        x = -1.75 + 3.5 * i / 7
        L = 0.85 if i in (0, 3, 4, 7) else 0.6
        spike(jaw, (x, 26.2, -2.85), (x * 0.97, 26.2 + L, -2.9), 0.5, teeth, n=1, w1=0.12, dens=2.5)
    blob(head, (0, 23.9, 0.4), (2.95, 1.05, 2.75), arm, layers=2, ring=3, dens=1.2)              # collar ring

    # hair: cap, back mass, fringe, side locks, layered back locks, three long locks (bones braid_1..3)
    blob(head, (0, 27.85, 0.45), (2.8, 2.55, 2.75), hair, layers=3, ylim=(0.1, 1.0), dens=1.2)
    blob(head, (0, 26.4, 1.5), (2.85, 2.7, 1.95), hdk, layers=3, ring=2)
    fringe = [(0.0, 27.15, 0.75), (-0.95, 28.45, 0.9), (0.95, 28.5, 0.9), (-1.75, 27.35, 0.95), (1.75, 27.4, 0.95),
              (-2.45, 25.9, 1.0), (2.45, 26.0, 1.0)]
    for x, yb, w in fringe:
        z1 = -2.95 if abs(x) < 2.0 else -2.4
        spike(head, (x * 0.9, 29.75, -2.2), (x, yb, z1), w, hair, n=2, h0=0.6, w1=0.3, bend=(0, 0, -0.3))
    for sx in (-1, 1):
        oseg(head, (sx * 2.75, 28.6, -0.9), (sx * 2.95, 24.4, -0.6), 0.9, 1.7, hair)
        spike(head, (sx * 2.95, 24.5, -0.6), (sx * 3.0, 22.9, -0.4), 0.9, hair, n=1, h0=1.7)
    for x, dz in ((-1.0, 0.2), (0.0, -0.1), (1.0, 0.3)):                                       # top tufts
        spike(head, (x, 30.0, dz - 0.6), (x * 1.3, 30.35, dz + 1.8), 1.3, hair, n=1, h0=0.8)
    for x, yb in ((-2.15, 23.0), (-0.75, 22.4), (0.75, 22.6), (2.15, 23.2)):                  # layered back locks
        spike(head, (x, 26.6, 2.95), (x * 1.08, yb, 3.4), 1.35, hair, n=2, h0=0.85)
    for sx in (-1, 1):                                                                           # outer long locks
        spike(head, (sx * 2.45, 25.6, 2.5), (sx * 3.0, 20.2, 3.0), 1.5, hdk, n=2, h0=0.9, bend=(sx * 0.3, 0, 0.3))
    for k, (x, yb) in enumerate(((-1.55, 17.4), (0.0, 16.0), (1.55, 17.8))):
        p0 = (x, 25.8, 3.15)
        p1 = (x * 1.1, 21.6, 3.6)
        p2 = (x * 1.18, lerp(21.6, yb, 0.6), 3.55)
        b = m.bone("braid_%d" % (k + 1), "head", p0)
        oseg(b, p0, p1, 2.0, 0.95, hair if k != 1 else hdk, overlap=0.3)
        oseg(b, p1, p2, 1.7, 0.85, hair, overlap=0.3)
        spike(b, p2, (x * 1.25, yb, 3.4), 1.4, hair, n=2, h0=0.75)

    scale_model(m, SCALE)                   # built at 30.5 px to the crown; shown at about 32.3 px
    m.params.update(anims=harribel_anims, hs=0.9 * SCALE)
    return m


def blade(m, wr, steel, edge, trim):
    """The right forearm blade on bone `blade` at the wrist: a flat bone sword with a shark-fin profile.
    Spine straight along D, the cutting edge curving from broad near the gauntlet to the tip; the flat is turned
    30 degrees toward the front so it reads from the front as well as the side."""
    bl = m.bone("blade", "arm_right_lower", wr)
    head = math.radians(35)
    hvec = (-math.sin(head), 0.0, -math.cos(head))          # forward and outward (mob's right is -X)
    D = vnorm(vadd((0, -1.0, 0), vmul(hvec, 0.16)))
    hd = sum(hvec[i] * D[i] for i in range(3))
    W = vnorm(vsub(hvec, vmul(D, hd)))                      # across the blade, toward the edge
    Lb = 14.0
    S0 = vadd(vadd(wr, (0, 2.2, 0)), vmul(W, -1.0))

    def S(u):
        return vadd(S0, vmul(D, Lb * u))

    def width(u):                                           # shark-fin profile
        pts = [(0.0, 2.3), (0.16, 3.3), (0.5, 3.1), (0.76, 2.7), (0.9, 1.5), (1.0, 0.0)]
        for (u0, w0), (u1, w1) in zip(pts, pts[1:]):
            if u <= u1:
                f = (u - u0) / (u1 - u0)
                return lerp(w0, w1, f)
        return 0.0

    us = [0.0, 0.16, 0.32, 0.48, 0.64, 0.78, 0.9]
    for i in range(len(us) - 1):
        u0, u1 = us[i], us[i + 1]
        wmax = max(width(u0), width(u1)) - 0.1
        a = vadd(S(u0), vmul(W, wmax / 2))
        b = vadd(S(u1), vmul(W, wmax / 2))
        oseg(bl, a, b, 0.6 + 0.06 * (i % 2), wmax, steel, overlap=0.08, dens=1.2)
        # bevelled edge: a thinner, brighter strip along the curved edge
        e0 = vadd(S(u0), vmul(W, width(u0) + 0.12))
        e1 = vadd(S(u1), vmul(W, width(u1) + 0.12))
        oseg(bl, e0, e1, 0.34, 0.7, edge, overlap=0.15, dens=1.5)
    # the tip
    u = us[-1]
    spike(bl, vadd(S(u), vmul(W, width(u) / 2)), vadd(S(1.0), vmul(W, 0.15)), 0.62, steel, h0=width(u), w1=0.2, n=2)
    spike(bl, vadd(S(u), vmul(W, width(u) + 0.12)), vadd(S(1.0), vmul(W, 0.25)), 0.32, edge, h0=0.5, w1=0.12, n=1)
    # raised spine along the back and a ridge down the middle of the flat
    for u0, u1 in ((0.0, 0.32), (0.32, 0.64), (0.64, 0.92)):
        oseg(bl, vadd(S(u0), vmul(W, 0.3)), vadd(S(u1), vmul(W, 0.3)), 1.15 - 0.15 * u0, 0.8, trim, overlap=0.1)
    for u0, u1 in ((0.04, 0.36), (0.36, 0.7)):
        a = vadd(S(u0), vmul(W, width(u0) * 0.5))
        b = vadd(S(u1), vmul(W, width(u1) * 0.5))
        oseg(bl, a, b, 0.86, 0.35, trim, overlap=0.1)
    cero_marker(m, "blade", S(1.0))
    return bl


def harribel_anims(m):
    Z = (0, 0, 0)
    braids = ["braid_1", "braid_2", "braid_3"]

    def extra(d, t, name):
        for i, b in enumerate(braids):
            put(d, b, rot=(2 * wave(t, 2.0, -0.1 * i), 0, 2 * wave(t, 2.4, 0.2 * i)))

    # cast: Ola Azul - the blade raised level, energy gathers along it, then a hard forward slash
    Lc = 1.5
    arm = track([(0, Z), (0.4, (-85, 25, 0), "out"), (1.05, (-88, 26, 0)), (1.2, (-70, -30, 0), "in"), (Lc, Z)])
    bod = track([(0, Z), (0.4, (0, 22, 0), "out"), (1.05, (0, 24, 0)), (1.2, (6, -18, 0), "in"), (Lc, Z)])

    def cast(t):
        d = {}
        tr = 0.4 * math.sin(t * 55) if 0.4 < t < 1.05 else 0
        put(d, "arm_right", rot=vadd(arm(t), (tr, 0, 0)))
        put(d, "body", rot=bod(t))
        put(d, "head", rot=(0, -bod(t)[1] * 0.7, 0))
        put(d, "arm_left", rot=(8, 0, -10))
        put(d, "leg_left", rot=(-12 * ramp(t, 0, 0.4) * (1 - ramp(t, 1.25, Lc)), 0, 0))
        extra(d, t, "attack.cast")
        return d
    cast_clip = clip(m, "attack.cast", Lc, False, cast)

    # special: La Gota - a spinning double slash, the blade sweeping a full circle at waist height
    L = 1.6
    spin = track([(0, Z), (0.45, (0, 40, 0), "out"), (1.05, (0, -320, 0), "io"), (1.25, (0, -360, 0), "out"),
                  (L, (0, -360, 0))])
    arm = track([(0, Z), (0.45, (-80, 0, 40), "out"), (1.05, (-90, 0, 60)), (1.3, (-40, 0, 20), "out"), (L, Z)])
    rp = track([(0, Z), (0.45, (0, -1.5, 0), "out"), (1.05, (0, -0.5, -3.0)), (L, Z)])

    def special(t):
        d = {}
        v = spin(t)
        put(d, "root", rot=(0, v[1], 0), pos=rp(t))
        put(d, "arm_right", rot=arm(t))
        k = ramp(t, 0.3, 0.5) * (1 - ramp(t, 1.2, L))
        put(d, "arm_left", rot=(-30 * k, 0, -40 * k))
        put(d, "body", rot=(10 * ramp(t, 0.3, 0.6) * (1 - ramp(t, 1.2, L)), 0, 0))
        put(d, "leg_left", rot=(-20 * k, 0, -8 * k))
        put(d, "leg_right", rot=(15 * k, 0, 8 * k))
        put(d, "leg_right_lower", rot=(25 * k, 0, 0))
        for b in braids:
            put(d, b, rot=(-25 * k, 0, 15 * k))
        return d
    special_clip = clip(m, "attack.special", L, False, special)
    return vasto_set(m, special_clip, cast=cast_clip, extra=extra)
