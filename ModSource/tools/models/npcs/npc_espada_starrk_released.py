"""Starrk, Resurreccion Los Lobos: a long white coat to the ankles, open at the front, with grey fur trim on the
hem and a big fur collar, over the jacket and hakama; black gloves, a bone eyepiece over the right eye, the jaw
necklace, and a pistol in each hand."""
from humanoid import npc, NpcModel, Mat, paint_uniform, mix_mat, d_hem, d_hollow_ring, arrancar_uniform, box, haori
from npc_espada_starrk import starrk_head, jaw_necklace


def pistol(m, side):
    sg = -1 if side == "right" else 1
    x, y, z = sg * 6.0, 13.0, -1.0
    b = m.bone("pistol_" + side, side + "_arm", (x, y, z))
    steel = Mat("#a8b0b8", light="#e0e6ec", dark="#707880", edge="#40464c", style="smooth")
    dark = Mat("#2c2c34", light="#44444e", dark="#1c1c22", edge="#0c0c10", style="smooth")
    b.cube((1.2, 2.6, 1.4), o=(x - 0.6, y - 1.2, z - 0.7), mat=dark)                    # grip in the fist
    b.cube((1.4, 1.8, 6.4), o=(x - 0.7, y + 0.6, z - 6.2), mat=steel)                   # slide/barrel forward
    b.cube((1.0, 0.8, 1.0), o=(x - 0.5, y + 2.4, z - 5.6), mat=steel)                   # front sight
    b.cube((1.6, 0.6, 2.0), o=(x - 0.8, y - 0.6, z - 2.6), mat=dark)                    # trigger guard
    return b


@npc("espada_starrk_released")
def build():
    m = NpcModel("espada_starrk_released", scale=0.95).build_rig()
    sk, skin = starrk_head(m)
    white = Mat("#e8e8e6", light="#fafafa", dark="#c4c6c8", edge="#90949a", style="cloth")
    trim = Mat("#202026", light="#3a3a44", dark="#141418", edge="#08080a", style="cloth")
    paint_uniform(sk, white, trim, skin, gloves="#2a2a30", open_jacket=True)
    arrancar_uniform(m, white, trim, front="v", v_top=2.6, v_meet=17.6, collar=0, skirt=0)
    jaw_necklace(m)
    fur = Mat("#9a8e80", light="#b8ac9c", dark="#74685a", edge="#4a4236", style="fur")
    cm = Mat("#ececea", light="#fcfcfc", dark="#c6c8ca", edge="#8e9298", style="cloth")
    # the long coat: a haori-like open shell with wide sleeves and tails to the ankles, fur along the hem
    panels = haori(m, cm, sleeves_kind="long", L=11.0, lapel=mix_mat("#202026", "cloth"), open_w=3.0)
    for p in panels:
        p.decal("sides", d_hem("#9a8e80", 2))
    body = m["body"]
    body.cube((11.6, 3.0, 8.0), o=(-5.8, 22.4, -4.0), mat=fur)          # big fur collar
    body.cube((10.6, 4.0, 1.6), o=(-5.3, 23.8, 4.0), mat=fur)
    for side, sg in (("right", -1), ("left", 1)):                       # black glove cuffs
        m[side + "_arm"].cube((4.7, 2.6, 4.7), o=(sg * 6.0 - 2.35, 12.0, -2.35), mat=mix_mat("#2a2a30", "smooth"))
    # eyepiece fragment over the right eye: a bone ring with a spur running back over the temple
    bone = Mat("#efebe0", light="#ffffff", dark="#cdc6b6", edge="#958c7a", style="bone")
    head = m["head"]
    ring = head.cube((3.2, 3.0, 0.6), o=(-3.8, 26.6, -5.2), mat=bone)
    ring.decal(("north", "south"), d_hollow_ring())
    head.cube((0.7, 1.0, 5.0), o=(-5.4, 28.2, -4.6), mat=bone)
    pistol(m, "right")
    pistol(m, "left")
    m.params.update(grip="pistols", special="spin", family="espada", pose={"idle": {"body": (3, 0, 0)}})
    return m
