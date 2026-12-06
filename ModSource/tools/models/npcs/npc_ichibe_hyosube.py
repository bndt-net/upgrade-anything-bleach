"""Ichibe Hyosube, leader of the Royal Guard (Squad Zero), "the Monk Who Calls the Real Name": a large, broad,
cheerful man with a bald head, small red eyes under thick bushy black brows, a round nose and a long, wide black
beard and moustache; a black shihakusho worn open on a hairy chest under the white long-sleeved Royal Guard haori,
a long string of big red prayer beads round the neck, single-toothed tengu geta, and his Zanpakuto Ichimonji, a
giant calligraphy brush, held upright in the right hand. (Bleach Wiki appearance notes; drawn by script.)"""
from humanoid import (npc, NpcModel, Mat, paint_skin, paint_shihakusho, shihakusho, face_plane, box, strip, chain_bones,
                      d_rows, d_wrap)
from sculpt import spike, rseg
from zero_kit import zero_haori, beads, single_geta, BLACK, UNDER

# b brow, k lash line, i red iris, h beard, r rosy cheek, n mouth, t teeth
FACE = [
    "................",
    "..bbbbb..bbbbb..",
    "...kkk....kkk...",
    "...kik....kik...",
    ".......ll.......",
    "h.....dlld.....h",
    "hrr..dssssd..rrh",
    "hh...dddddd...hh",
    "hhh.hhh..hhh.hhh",
    "hhh.nttttttn.hhh",
    "hhhh.nnnnnn.hhhh",
    "hhhhh......hhhhh",
]
PAL = {"b": "#141216", "i": "#c02a20", "h": "#16141a", "r": "#d88a6a", "n": "#4a1c1c"}


@npc("ichibe_hyosube")
def build():
    m = NpcModel("ichibe_hyosube", scale=(1.3, 1.03, 1.24)).build_rig()
    sk = m.skin
    skin = Mat("#d6a27a", light="#ecbe96", dark="#b2805a", edge="#7c5638")
    beard = Mat("#1a181e", light="#34323c", dark="#0e0d11", edge="#050406", style="hair")
    paint_skin(sk, skin)
    paint_shihakusho(sk, BLACK, UNDER, skin, open_chest=1)
    chest = sk.cv("body", "north", 0)
    for x, y in ((3, 1), (4, 2), (2, 3), (5, 3), (3, 4)):       # chest hair in the open collar
        chest.px(x, y, "#3a2a22")
    top = sk.cv("head", "up", 0)                                # a bald crown with one highlight
    top.px(3, 3, skin.light)
    top.px(4, 3, skin.light)
    face_plane(m, FACE, PAL, skin, y0=4)
    head = m["head"]
    # bushy brows standing off the face, a round nose, the moustache
    for sg in (-1, 1):
        a, c = sorted((sg * 0.7, sg * 4.0))
        box(head, (a, 29.7, -4.85), (c, 30.6, -4.15), beard).decal("north", d_rows(beard.light, [0]))
        a, c = sorted((sg * 3.0, sg * 4.3))
        box(head, (a, 29.2, -4.75), (c, 29.8, -4.15), beard)                         # brow ends droop
        strip(head, (sg * 0.3, 26.7), (sg * 3.9, 24.9), 1.1, -4.95, -4.15, beard)    # moustache
    box(head, (-0.9, 26.6, -4.95), (0.9, 28.0, -4.15), skin)                         # round nose
    # beard: thick sideburns down the cheeks, then a wide beard on two hanging bones down to the belly
    for sg in (-1, 1):
        a, c = sorted((sg * 3.9, sg * 4.7))
        box(head, (a, 24.0, -4.4), (c, 29.0, -0.6), beard)
    bones = chain_bones(m, "beard", "head", (0, 24.4, -4.6), 6.5, 2, kind="hang", gain=0.8)
    b1, b2 = m[bones[0]], m[bones[1]]
    box(b1, (-4.6, 17.6, -5.9), (4.6, 24.3, -4.15), beard).decal(("north", "east", "west"), d_rows(beard.light, [1]))
    box(b1, (-3.6, 17.0, -6.3), (3.6, 22.6, -5.7), beard)
    box(b2, (-3.6, 12.6, -5.8), (3.6, 18.2, -4.4), beard)
    box(b2, (-2.2, 10.8, -5.5), (2.2, 12.8, -4.6), beard)
    box(b2, (-0.9, 9.8, -5.2), (0.9, 11.0, -4.8), beard)
    shihakusho(m, BLACK, UNDER, open_chest=True)
    single_geta(m, Mat("#6e5034", light="#8e6c48", dark="#4e3820", edge="#2c1e10", style="wood"))
    zero_haori(m, L=9.5)
    # big red prayer beads over the shoulders and round the chest, a tassel at the bottom
    red = Mat("#b02a22", light="#d84a3a", dark="#801a16", edge="#4c0c0a", style="smooth")
    body = m["body"]
    loop = [(-4.0, 25.0, 3.0), (-5.0, 25.0, 0.0), (-4.9, 23.2, -4.3), (-4.7, 19.0, -4.6), (-3.2, 15.4, -4.6),
            (0.0, 14.4, -4.7), (3.2, 15.4, -4.6), (4.7, 19.0, -4.6), (4.9, 23.2, -4.3), (5.0, 25.0, 0.0),
            (4.0, 25.0, 3.0), (0.0, 25.2, 4.0), (-4.0, 25.0, 3.0)]
    beads(body, loop, 1.6, red, gap=0.1)
    box(body, (-0.5, 11.8, -4.6), (0.5, 14.0, -4.0), Mat("#e0b030", style="smooth"))
    # Ichimonji: a giant brush, black lacquered shaft with gold rings, a white tuft dipped in black ink, held upright
    lac = Mat("#22181a", light="#3e2c2e", dark="#140c0e", edge="#060304", style="smooth")
    gold = Mat("#d8a830", light="#f4d070", dark="#a07818", edge="#5e4406", style="smooth")
    tuft = Mat("#ece8de", light="#ffffff", dark="#c8c2b4", edge="#8a8478", style="fur")
    ink = Mat("#141216", light="#2a2830", dark="#0a090c", edge="#000000", style="fur")
    st = m.bone("staff", "right_arm", (-6.0, 13.5, -3.9))
    st.cube((1.5, 26.0, 1.5), o=(-6.75, 0.0, -4.65), mat=lac).decal("sides", d_rows("#5a2a2a", [3, 4, 20]))
    for y in (5.0, 20.6):
        st.cube((1.9, 0.6, 1.9), o=(-6.95, y, -4.85), mat=gold)
    st.cube((2.4, 1.4, 2.4), o=(-7.2, 25.6, -5.1), mat=gold).decal("sides", d_wrap("#a07818", 3))
    spike(st, (-6.0, 26.8, -3.9), (-6.0, 31.6, -3.9), 3.4, tuft, w1=2.6, n=2, h0=3.4)
    spike(st, (-6.0, 31.2, -3.9), (-6.0, 35.6, -3.9), 2.6, ink, w1=0.6, n=3, h0=2.6)
    rseg(st, (-6.0, 0.0, -3.9), (-6.0, -0.6, -3.9), 1.8, mat=gold, overlap=0.0)
    m.params.update(grip="staff", special="smash", draw_from="none", walk_len=1.3, stride=22, arm_swing=12,
                    pose={"*": {"body": (-2, 0, 0), "head": (2, 0, 0)},
                          "idle": {"left_arm": (-6, 0, -8)}})
    return m
