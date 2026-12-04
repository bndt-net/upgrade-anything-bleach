"""Ulquiorra, Resurreccion Murcielago: long black hair, a white helmet with two long horns, a long white robe to
the ankles with a high collar and wide sleeves flaring at the wrist, the hole at the throat, heavier tear lines and
dark lips, and large black bat wings from the shoulder blades (two segments each, so they can fold and flap)."""
from humanoid import (npc, NpcModel, Mat, paint_hair, paint_uniform, paint_hole, spike, chain_bones, mix_mat, d_hem,
                      arrancar_uniform, sleeves, hole_rim, hair_long, hair_spikes,
                      hair_lock, h01)
from npc_espada_ulquiorra import ulq_skin, ulq_face, ulq_hair, ULQ_HAIR


def bat_wings(m, span=(13.0, 11.0), height=(10.0, 12.0), y=21.0, z=4.0, membrane="#16151c", spar="#2a2832"):
    """Two-segment bat wings: wing_<side> at the shoulder blade, wing_<side>_outer at the wrist joint.
    Membranes hang below the spars with a scalloped lower edge."""
    mem = Mat(membrane, light="#2e2c3a", dark="#0e0d12", edge="#060508", style="membrane")
    sp = Mat(spar, light="#44424e", dark="#1a1920", edge="#0a0a0e", style="smooth")

    def scallop(fc):
        if fc.face not in ("north", "south"):
            return
        w, h = fc.w, fc.h
        for x in range(w):
            u = (x % 6) / 5.0
            depth = int(round(4 * (1 - (2 * u - 1) ** 2)))
            for yy in range(h - depth, h):
                fc.clear(x, yy)
        for x in range(0, w, 6):
            for yy in range(h - 1):
                fc.px(x, yy, "#2a2834")
    for side, sg in (("left", 1), ("right", -1)):
        x0 = sg * 1.6
        inner = m.bone("wing_" + side, "body", (x0, y, z), rot=(0, 0, -sg * 22))
        a, b = span
        h1, h2 = height
        lo = x0 if sg > 0 else x0 - a
        inner.cube((a, 1.0, 1.0), o=(lo, y - 0.5, z - 0.5), mat=sp)
        inner.cube((a, h1, 0.3), o=(lo, y - h1, z - 0.15), mat=mem).decal("all", scallop)
        xo = x0 + sg * a
        outer = m.bone("wing_%s_outer" % side, "wing_" + side, (xo, y, z), rot=(0, 0, sg * 30))
        lo2 = xo if sg > 0 else xo - b
        outer.cube((b, 0.8, 0.8), o=(lo2, y - 0.4, z - 0.4), mat=sp)
        outer.cube((b, h2, 0.3), o=(lo2, y - h2, z - 0.15), mat=mem).decal("all", scallop)
        outer.cube((1.0, 2.0, 0.8), o=(xo + sg * b - 0.5, y - 0.2, z - 0.4), mat=sp)       # wing claw
        m.add_sway("wing_" + side, "wing_" + side, 0)
        m.add_sway("wing_%s_outer" % side, "wing_" + side, 1)


def long_hair(m, hm=None, n=2, top=25.0, length=(9.0, 8.0), width=(7.6, 6.4), wild=1.0, front=(17.0, 2)):
    """Hair down the back on the hanging bones hair_back_1.. : a curtain of uneven locks, wilder (more jagged,
    flaring wider) as `wild` grows; and long locks falling forward over the shoulders and down the front, so the
    length reads from the front too: front = (lowest y of the front locks, locks per side)."""
    H = ULQ_HAIR
    segs = list(zip(length[:n], width[:n]))
    hb = hair_long(m, H, "hair_back", top, segs, n=7, z=4.8, jag=1.4 * wild, flare=1.2 * wild, seed="ulqlong",
                   wave=0.25 * wild)
    lowest, k = front
    for sg in (-1, 1):
        for i in range(k):
            f = i / max(1, k - 1)
            x0 = sg * (4.9 + 0.3 * f)
            z0 = -2.6 + 2.6 * f
            spread = 1.2 + 1.6 * wild * f
            low = lowest + 1.8 * f + (h01(m.id, "fl", sg, i) - 0.5) * 2.0 * wild
            hair_lock(m, (x0, 29.0, z0), (sg * (5.4 + spread), low, z0 - 1.6 - 0.6 * wild), 2.0 + 0.2 * wild, 0.8,
                      H.main if i % 2 == 0 else H.shadow, n=4, w1=0.5, bend=(sg * 0.8 * wild, 0, -1.2))
    return hb


@npc("espada_ulquiorra_released")
def build():
    m = NpcModel("espada_ulquiorra_released", scale=0.9).build_rig()
    sk, skin, white, trim, hair = ulq_skin(m)
    paint_uniform(sk, white, trim, skin, long_jacket=True)
    f = sk.cv("body", "north", 0)
    for y in range(0, 4):
        for x in range(2, 6):
            f.px(x, y, skin.base)
    paint_hole(f, 4, 2, r=1)
    paint_hair(sk, hair, side=8, back=8, fringe=(3, 2, 1, 3, 2, 1, 2, 3))
    ulq_face(m, skin, lips="#18171c", heavy=True)
    arrancar_uniform(m, white, trim, front="v", v_top=1.9, v_meet=20.2, collar=3.4, skirt=11.0, sleeves_kind=None)
    sleeves(m, white, "wide", bottom=13.6, cap_bottom=18.0, z=3.0, out=2.85, inn=2.7, drop_back=0.0, cuff="#202026")
    hole_rim(m["body"], 0.0, 22.0, -2.25, r=1.4, mat=skin)
    ulq_hair(m, hair, back=23.0, stage=1)
    long_hair(m, length=(8.0, 6.0), width=(9.6, 9.6), wild=1.0, front=(18.0, 3))
    # helmet over the crown with two long horns sweeping out and up
    bone = Mat("#efebe0", light="#ffffff", dark="#cdc6b6", edge="#958c7a", style="bone")
    head = m["head"]
    head.cube((10.2, 2.4, 10.2), o=(-5.1, 31.2, -5.1), mat=bone)
    head.cube((10.2, 1.0, 1.0), o=(-5.1, 30.2, -5.5), mat=bone)
    for sg in (-1, 1):
        spike(head, (sg * 4.4, 32.2, -0.5), 4.0, 1.8, 0, sg * 62, bone)
        spike(head, (sg * 7.8, 33.9, -0.5), 5.0, 1.2, -6, sg * 14, bone, tip=(2.6, 0.7, bone))
    bat_wings(m)
    m.params.update(grip="none", special="spin", family="espada")
    return m
