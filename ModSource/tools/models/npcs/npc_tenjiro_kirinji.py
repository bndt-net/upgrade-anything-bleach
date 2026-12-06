"""Tenjiro Kirinji of the Royal Guard (Squad Zero), "the Hot-Spring Demon": very tall, his black hair combed into an
outlandishly large pompadour (a "regent") jutting up and forward, slicked sides and tapered sideburns, wide eyes
tilting inward with pinprick pupils, a small stick chewed in the corner of his mouth; a sleeveless, cropped black
shihakusho opened on his chest, a short white Royal Guard jacket with short sleeves and the captain's patterned
hem, a yellow haramaki round his middle, black hakama and straw sandals on bare feet. (Bleach Wiki appearance
notes; drawn by script.)"""
from humanoid import (npc, NpcModel, Mat, paint_skin, paint_shihakusho, kosode, obi, hakama, sleeves, face_plane,
                      box, d_rows, Hair, hair_crown, hair_sides, mix_mat)
from sculpt import blob, oseg
from zero_kit import zero_haori, BLACK, WHITE

# b brow, k pupil / lash, w eye white, n mouth
FACE = [
    "................",
    "..bbbb....bbbb..",
    ".kkk.bb..bb.kkk.",
    ".wwwwk....kwwww.",
    "..wkwww..wwwkw..",
    "......d..d......",
    ".......dd.......",
    "................",
    ".....nnnnnn.....",
    "......dddd......",
]
PAL = {"b": "#141216", "k": "#141216", "n": "#5a2a26"}


@npc("tenjiro_kirinji")
def build():
    m = NpcModel("tenjiro_kirinji", scale=(1.05, 1.09, 1.03)).build_rig()
    sk = m.skin
    skin = Mat("#deb08a", light="#f0c8a2", dark="#bc8c66", edge="#86603e")
    yellow = Mat("#e8c030", light="#fbe070", dark="#b89418", edge="#705808", style="knit")
    straw = Mat("#c8a460", light="#e4c47c", dark="#9a7c3c", edge="#5e4a1e", style="straw")
    paint_skin(sk, skin)
    paint_shihakusho(sk, BLACK, BLACK, skin, sash=yellow, sleeves="none", tabi="#deb08a", sandal="#c8a460",
                     open_chest=1, sash_row=8)
    f = sk.cv("body", "north", 0)
    for y in range(0, 7):                                   # the kosode is open to the haramaki: chest and abs
        for x in range(2, 6):
            f.px(x, y, skin.base if (x + y) % 5 else skin.light)
    for x, y in ((3, 2), (4, 2), (3, 4), (4, 4), (3, 6), (4, 6)):
        f.px(x, y, skin.dark)
    sk.fill("body", yellow, "knit", rows=(6, 11), seed="haramaki")
    face_plane(m, FACE, PAL, skin, y0=5)
    head = m["head"]
    H = Hair("#1a181e", "#36343e", "#0e0d11", "#050406")
    hair_crown(m, H, front=31.2, side=26.2, back=24.6, top=33.0, temple=29.6, dome=0.4)
    # the pompadour: a great roll rising over the crown and jutting far out over the brow
    blob(head, (0, 33.4, -1.6), (4.6, 2.8, 5.4), H.main, layers=4, ring=3, ylim=(-0.6, 1.0))
    blob(head, (0, 33.4, -7.0), (4.3, 2.9, 3.3), H.main, layers=4, ring=3)
    box(head, (-3.0, 35.9, -8.4), (3.0, 36.4, 1.6), H.hi)                          # the sheen along the top
    box(head, (-3.8, 31.0, -9.6), (3.8, 31.8, -4.9), H.shadow)                     # under the overhang
    hair_sides(m, H, [(sg, z, 30.6, 26.2, 1.6, 0.15, 0.8, 0.0, "shadow") for sg in (-1, 1) for z in (0.8, 2.8)])
    for sg in (-1, 1):                                                              # tapered sideburns
        a, c = sorted((sg * 4.8, sg * 5.3))
        box(head, (a, 26.6, -2.6), (c, 30.0, -0.6), H.main)
        box(head, (a, 24.8, -2.4), (c, 26.8, -1.4), H.main)
    oseg(head, (1.2, 25.6, -4.3), (3.4, 25.2, -6.6), 0.4, 0.4, mix_mat("#b08a5a", "plain"))   # the chewed stick
    # clothes: an open, sleeveless, cropped kosode, a thick yellow haramaki, hakama, sandals on bare feet
    kosode(m, BLACK, None, v_top=3.1, v_meet=16.8, bottom=18.0)
    obi(m, yellow, y0=13.0, y1=18.2, knot=None, z=3.0, half_w=4.8)
    hakama(m, BLACK, foot="tabi", tabi="#deb08a", sole="#c8a460", strap="#5e4a1e")
    for side, sg in (("right", -1), ("left", 1)):                                   # big bare arms
        arm = m[side + "_arm"]
        cx = sg * 6.0
        box(arm, (cx - 2.35, 15.0, -2.35), (cx + 2.35, 21.0, 2.35), skin)
    # the short white jacket: sleeves to above the elbow, a short skirt with the captain's hem
    zero_haori(m, WHITE, sleeves_kind="none", L=2.2, open_w=3.2)
    sleeves(m, WHITE, "short", bottom=18.2, cap_bottom=21.0, top=25.0, z=3.7, out=3.35, inn=3.15, cuff="#1c1b22")
    m.params.update(grip="pockets", walk_len=1.15, stride=26, arm_swing=8,
                    pose={"*": {"body": (-3, 0, 0), "head": (4, 0, 0)},
                          "idle": {"right_arm": (6, 0, 6), "left_arm": (6, 0, -6)}})
    return m
