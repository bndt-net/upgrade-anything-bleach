"""Ulquiorra Cifer, Cuarta Espada (sealed): chalk-white skin, black hair to the jaw with spiky bangs, large green
eyes under heavy black lids, thin teal-green tear lines running straight down the cheeks, small dark lips, no
expression; a broken half-helmet on the left of the head with one horn; a long white coat to the knees, closed
with a black trim line and open in a small V at the throat to show the Hollow hole (raised rim), a high standing
collar, white hakama, dark shoes, hands in his pockets, Murcielago sealed at the left hip."""
from humanoid import (npc, NpcModel, Mat, paint_skin, paint_hair, paint_uniform, paint_hole, scabbard, spike,
                      arrancar_uniform, hole_rim, face_plane, box, Hair, hair_crown, hair_fringe, hair_sides,
                      hair_back, hair_spikes)

PALE = dict(base="#eef0ea", light="#fcfdfa", dark="#cfd4cc", edge="#9aa29a")

FACE = [
    "................",
    "................",
    "..kkkkk..kkkkk..",
    "..wiiiw..wiiiw..",
    "....g......g....",
    "....g......g....",
    "....g......g....",
    "....g..mm..g....",
    "....g......g....",
    "................",
]
FACE_HEAVY = [
    "................",
    "................",
    "..kkkkk..kkkkk..",
    "..wiiiw..wiiiw..",
    "...ggg....ggg...",
    "...gg......gg...",
    "...gg......gg...",
    "...gg..mm..gg...",
    "...gg......gg...",
    "....g......g....",
]


def ulq_face(m, skin, lips="#3a3a40", heavy=False):
    face_plane(m, FACE_HEAVY if heavy else FACE,
               {"i": "#28b46a", "g": "#14603c" if heavy else "#1e8a56", "m": lips, "k": "#101012"}, skin, y0=6)


def ulq_skin(m):
    sk = m.skin
    skin = Mat(PALE["base"], light=PALE["light"], dark=PALE["dark"], edge=PALE["edge"])
    white = Mat("#e8e8e6", light="#fafafa", dark="#c4c6c8", edge="#90949a", style="cloth")
    trim = Mat("#202026", light="#3a3a44", dark="#141418", edge="#08080a", style="cloth")
    hair = Mat("#18171c", light="#2e2d36", dark="#0e0d11", edge="#040305", style="hair")
    paint_skin(sk, skin)
    return sk, skin, white, trim, hair


ULQ_HAIR = Hair("#151417", "#25242a", "#0c0b0e", "#040305", matte=True)


def ulq_hair(m, hair=None, back=24.6, stage=0):
    """Wild, uneven, matte black hair: a bulky crown, strands hanging across the nose (one lock straight down
    between the eyes), the hair longer on his right side than his left, ragged ends, flyaways. stage 1
    (Murcielago) and 2 (Segunda Etapa) let it fall further: see long_hair in the released module."""
    H = ULQ_HAIR
    if stage == 0:     # bulky crown; the half-helmet sits on top of it (see build)
        hair_crown(m, H, front=30.8, side=25.6, back=24.8, top=33.4, r=5.1, dome=1.1, side_front=-3.2, sheen=False)
    else:              # under the full helmet the crown has to stay inside it
        hair_crown(m, H, front=30.8, side=25.6, back=24.8, top=32.9, r=4.85, dome=0, side_front=-3.2, sheen=False)
    hair_fringe(m, H, [(0.0, 5.0, 1.5, 0, 0.35), (-1.4, 4.6, 1.3, 12, 0.45), (1.4, 4.2, 1.3, -14, 0.45),
                       (-2.8, 4.0, 1.3, -6, 0.4), (-4.0, 5.6, 1.2, 2, 0.4), (2.8, 3.0, 1.2, 10, 0.4),
                       (4.0, 3.4, 1.1, -4, 0.35)], front=30.9, z=-5.2)
    # longer on his right (-X), shorter and lifted on his left
    hair_sides(m, H, [(-1, z, 31.0, b, 1.8, fl, 0.5, 0, "main") for z, b, fl in
                      ((-2.8, 23.2, 0.7), (-0.9, 24.4, 1.2), (1.0, 23.0, 0.9), (2.9, 24.2, 1.3))]
               + [(1, z, 31.0, b, 1.6, fl, 0.6, 0, "shadow") for z, b, fl in
                  ((-2.6, 26.0, 1.1), (-0.8, 26.8, 1.5), (1.0, 25.6, 1.0), (2.9, 26.4, 1.6))], r=5.1)
    hair_back(m, H, 31.8, back - 0.6, n=7, width=10.0, jag=1.4, flare=1.4, dz=0.8, seed="ulq")
    if stage == 0:
            hair_spikes(m, H, [((-1.6, 33.6, 2.0), (-3.4, 35.2, 4.6), 1.4), ((1.2, 33.8, 2.6), (2.4, 35.0, 5.4), 1.3),
                           ((-4.6, 32.6, 1.0), (-6.6, 33.0, 2.4), 1.2), ((-0.4, 34.0, -1.0), (-1.6, 35.6, -2.6),
                                                                         1.2)])
    return H


@npc("espada_ulquiorra")
def build():
    m = NpcModel("espada_ulquiorra", scale=0.9).build_rig()
    sk, skin, white, trim, hair = ulq_skin(m)
    paint_uniform(sk, white, trim, skin, gloves=None)
    f = sk.cv("body", "north", 0)
    for y in range(0, 4):
        for x in range(2, 6):
            f.px(x, y, skin.base)
    paint_hole(f, 4, 2, r=1)
    paint_hair(sk, hair, side=[7, 7, 7, 7, 6, 6, 6, 5], back=8, fringe=(3, 2, 1, 3, 2, 1, 2, 3))
    ulq_face(m, skin)
    arrancar_uniform(m, white, trim, front="v", v_top=1.9, v_meet=20.2, collar=3.0, skirt=8.5)
    hole_rim(m["body"], 0.0, 22.0, -2.25, r=1.4, mat=skin)
    ulq_hair(m, hair)
    # broken half-helmet over the left of the head, one horn
    bone = Mat("#efebe0", light="#ffffff", dark="#cdc6b6", edge="#958c7a", style="bone")
    head = m["head"]
    head.cube((5.2, 2.4, 10.8), o=(0.5, 32.4, -5.5), mat=bone)
    head.cube((0.8, 4.4, 9.0), o=(5.3, 28.6, -4.2), mat=bone)
    head.cube((3.8, 1.4, 0.8), o=(0.8, 31.2, -5.8), mat=bone)
    spike(head, (3.2, 34.6, -1.2), 3.2, 1.4, 12, 12, bone, tip=(2.4, 0.8, bone))
    scabbard(m, "left", sheath="#e2e2e0", hilt="#1a5a3a", wrap="#2a8a5a", guard="#c8c8c0", x=5.4, y=12.2)
    m.params.update(grip="pockets", special="flurry", family="espada", arm_swing=6)
    return m
