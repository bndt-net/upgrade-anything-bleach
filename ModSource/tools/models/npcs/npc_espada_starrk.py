"""Coyote Starrk, Primera Espada (sealed): wavy brown hair to the shoulders, sleepy heavy-lidded grey-blue eyes,
drooping brows, stubble, a thin moustache and goatee; the lower-jaw mask fragment worn like a necklace, a white
jacket open in a V at the neck under a grey-brown fur collar, white gloves, white hakama, dark shoes, a lazy slouch,
sword at the left hip."""
from humanoid import (npc, NpcModel, Mat, paint_skin, paint_hair, paint_uniform, scabbard, spike, mix_mat, d_teeth,
                      arrancar_uniform, face_plane, Hair, hair_crown, hair_fringe, hair_sides, hair_back)

FACE = [
    "................",
    "..bbbb....bbbb..",
    ".b.ddd....ddd.b.",
    "..kkkkk..kkkkk..",
    "...wiiw..wiiw...",
    "................",
    ".......dd.......",
    "......HHHH......",
    "...u..mmmm..u...",
    "....u..HH..u....",
]


def starrk_head(m):
    sk = m.skin
    skin = Mat("#e2c09e", light="#f2d6b8", dark="#c09c7a", edge="#8a6a4e")
    H = Hair("#6a4a32", "#8a664a", "#4c3422", "#2c1c10", sheen="#b08c68")
    hair = H.main
    paint_skin(sk, skin)
    paint_hair(sk, hair, side=[7, 7, 7, 6, 5, 5, 4, 3], back=8, fringe=(3, 2, 3, 1, 2, 3, 2, 3), jag=1)
    face_plane(m, FACE, {"b": "#3c2818", "i": "#6a7a8c", "H": "#4c3422", "u": "#a08262", "m": "#8a5a4a"}, skin, y0=6)
    # wavy shoulder-length hair with volume: parted off-centre, loose waves falling round the face, the sides
    # puffing out and curling to the shoulders, a wavy fall at the back
    hair_crown(m, H, front=30.8, side=25.0, back=24.6, top=33.2, dome=0.8, side_front=-2.8, part=-1.2)
    hair_fringe(m, H, [(-3.4, 3.6, 1.6, -12, 0.5), (-2.0, 2.6, 1.4, 14, 0.4), (-0.4, 3.0, 1.5, -10, 0.45),
                       (1.2, 2.4, 1.4, 16, 0.4), (2.6, 3.2, 1.5, -6, 0.45), (3.8, 4.0, 1.4, 8, 0.5)])
    hair_sides(m, H, [(sg, z, 31.2, b, 2.1, 1.5, 0.8, bx, "shadow" if k % 2 else "main") for sg in (-1, 1)
                      for k, (z, b, bx) in enumerate(((-2.8, 24.2, 0.9), (-0.8, 23.4, -0.8), (1.2, 23.8, 0.9),
                                                      (3.1, 23.2, -0.7)))])
    hair_back(m, H, 31.8, 23.0, n=7, width=10.4, jag=0.7, flare=1.4, dz=0.9, seed="starrk", wave=0.9)
    return sk, skin


def jaw_necklace(m, bone_name="body"):
    bone = Mat("#efebe0", light="#ffffff", dark="#cdc6b6", edge="#958c7a", style="bone")
    b = m[bone_name]
    front = b.cube((5.4, 1.4, 0.8), o=(-2.7, 20.6, -3.9), mat=bone)
    front.decal("north", d_teeth(down=False))
    b.cube((0.8, 1.4, 1.6), o=(-3.4, 21.0, -3.6), mat=bone)
    b.cube((0.8, 1.4, 1.6), o=(2.6, 21.0, -3.6), mat=bone)


@npc("espada_starrk")
def build():
    m = NpcModel("espada_starrk", scale=0.95).build_rig()
    sk, skin = starrk_head(m)
    white = Mat("#e8e8e6", light="#fafafa", dark="#c4c6c8", edge="#90949a", style="cloth")
    trim = Mat("#202026", light="#3a3a44", dark="#141418", edge="#08080a", style="cloth")
    paint_uniform(sk, white, trim, skin, gloves="#e8e8e6", open_jacket=True)
    arrancar_uniform(m, white, trim, front="v", v_top=2.6, v_meet=17.6, collar=0, skirt=3.0)
    jaw_necklace(m)
    fur = Mat("#8a7c6c", light="#a89a88", dark="#665a4c", edge="#40382e", style="fur")
    body = m["body"]
    body.cube((11.0, 2.6, 7.2), o=(-5.5, 22.4, -3.4), mat=fur)          # fur collar on the shoulders
    body.cube((9.6, 3.2, 1.6), o=(-4.8, 23.6, 3.6), mat=fur)            # rising at the back of the neck
    for side, sg in (("right", -1), ("left", 1)):                       # glove cuffs
        body_arm = m[side + "_arm"]
        body_arm.cube((4.7, 2.6, 4.7), o=(sg * 6.0 - 2.35, 12.0, -2.35), mat=mix_mat("#ececea", "smooth"))
    scabbard(m, "left", sheath="#e2e2e0", hilt="#2a2a30", wrap="#8a8a92", guard="#c8c8c0", x=5.4, y=12.2)
    m.params.update(grip="pockets", special="flurry", family="espada", arm_swing=8, walk_len=1.25, stride=26,
                    pose={"*": {"body": (6, 0, 2), "head": (4, 0, 6)}})
    return m
