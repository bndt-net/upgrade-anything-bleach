"""Ulquiorra, Resurreccion Segunda Etapa: bare white torso with the Hollow hole (raised rim), black fur from the
waist down (a raised fur skirt and shaggy fur legs flaring to clawed feet), black forearms with claws, very heavy
black-green tear lines, no helmet, two long horns from the temples, long black hair, larger bat wings and a long
thin tail ending in a tuft."""
import numpy as np

from humanoid import (npc, NpcModel, Mat, paint_hair, paint_hole, shade, spike, chain_bones, mix_mat, hole_rim,
                      hakama, box, d_rag)
from npc_espada_ulquiorra import ulq_skin, ulq_face, ulq_hair
from npc_espada_ulquiorra_released import bat_wings, long_hair


@npc("espada_ulquiorra_segunda")
def build():
    m = NpcModel("espada_ulquiorra_segunda", scale=0.9).build_rig()
    sk, skin, white, trim, hair = ulq_skin(m)
    fur = Mat("#1a1920", light="#2e2c38", dark="#101016", edge="#060508", noise=0.08)
    for leg in ("right_leg", "left_leg"):
        sk.fill(leg, fur, "fur", top=True, bottom=True, seed="fur")
    body = sk.band("body", 0, fur)
    msk = np.zeros((12, 24), bool)
    msk[9:12, :] = True
    shade(body, fur, sk.seed + "waist", "fur", mask=msk)
    for arm in ("right_arm", "left_arm"):           # black forearms and clawed hands
        sk.fill(arm, mix_mat("#1c1b22"), "smooth", rows=(7, 11), bottom=True, seed="claw")
    f = sk.cv("body", "north", 0)
    paint_hole(f, 4, 2, r=1)
    for y in range(4, 9):                            # black markings down the chest
        f.px(1, y, "#1c3a2c")
        f.px(6, y, "#1c3a2c")
    paint_hair(sk, hair, side=8, back=8, fringe=(3, 2, 1, 3, 2, 1, 2, 3))
    ulq_face(m, skin, lips="#101014", heavy=True)
    hole_rim(m["body"], 0.0, 22.0, -2.25, r=1.4, mat=skin)
    ulq_hair(m, hair, back=22.6, stage=2)
    long_hair(m, length=(9.0, 9.0), width=(11.6, 13.0), wild=1.8, front=(14.0, 4))
    # fur: shaggy legs flaring to the feet, a raised skirt round the hips with a ragged edge
    fm = Mat("#1a1920", light="#2e2c38", dark="#101016", edge="#060508", style="fur")
    hakama(m, fm, hem=1.0, foot="bare", tabi="#1c1b22", back_board=False, pleats=False)
    skirt = m.bone("fur_skirt", "body", (0, 12, 0))
    skirt.cube((9.6, 4.6, 5.8), o=(-4.8, 8.8, -2.9), mat=fm).decal("sides", d_rag(2, m.id + "/skirt"))
    for side, sg in (("right", -1), ("left", 1)):    # claws
        arm = m[side + "_arm"]
        for k in (-1.3, 0.0, 1.3):
            arm.cube((0.5, 2.0, 0.5), o=(sg * 6.0 + k - 0.25, 10.6, -1.8), mat=mix_mat("#101014", "smooth"),
                     rot=(-18, 0, 0), piv=(sg * 6.0 + k, 12.0, -1.6))
    bone = Mat("#efebe0", light="#ffffff", dark="#cdc6b6", edge="#958c7a", style="bone")
    head = m["head"]
    for sg in (-1, 1):
        spike(head, (sg * 4.6, 30.0, -1.0), 3.6, 1.6, 0, sg * 70, bone)
        spike(head, (sg * 7.9, 31.3, -1.0), 5.0, 1.3, -8, sg * 22, bone)
        spike(head, (sg * 9.7, 35.9, -1.6), 5.0, 0.8, -12, sg * 2, bone)
    bat_wings(m, span=(16.0, 14.0), height=(12.0, 15.0), y=22.0, membrane="#121116")
    tail = chain_bones(m, "tail", "body", (0, 11.0, 2.0), 0, 5, kind="tail")
    z = 2.9
    tm = mix_mat("#1a1920", "smooth")
    for i, t in enumerate(tail):
        L = 4.2
        m.bones[t].pivot = (0, 11.0, z)
        m.bones[t].rot = (-35 if i == 0 else 6, 0, 0)
        m[t].cube((0.8, 0.8, L), o=(-0.4, 10.6, z), mat=tm)
        z += L
    m[tail[-1]].cube((2.0, 2.0, 2.4), o=(-1.0, 10.0, z - 1.6), mat=fm)
    m.params.update(grip="none", special="spin", family="espada")
    return m
