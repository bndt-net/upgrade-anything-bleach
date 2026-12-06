"""Kirio Hikifune of the Royal Guard (Squad Zero), "the Grain Goddess", in her usual plump form: a broad, round
woman with long purple hair done up in a big bun held by a large silver spoon-like pin, side locks framing her
face, squinted smiling eyes with red swirl marks under them, black lipstick; the black shihakusho with a white obi
under the white long-sleeved Royal Guard haori. (Bleach Wiki appearance notes; drawn by script.)"""
from humanoid import (npc, NpcModel, Mat, paint_skin, paint_hair, paint_shihakusho, kosode, hakama, sleeves, obi, face_plane,
                      box, d_rows, Hair, hair_crown, hair_sides, hair_fringe, hair_back)
from sculpt import blob, oseg
from zero_kit import zero_haori, BLACK, UNDER

# b brow, k closed-eye line, x red swirl mark, n black lips, r cheek
FACE = [
    "..bbb......bbb..",
    "................",
    ".kkkkk....kkkkk.",
    "..k..........k..",
    "..xxx......xxx..",
    ".x..x.dd..x..x..",
    ".rxx........xxr.",
    "......nnnn......",
    ".......mm.......",
    "................",
]
PAL = {"b": "#56306e", "k": "#2a1a2a", "x": "#c8282a", "n": "#141216", "m": "#4a2a3a", "r": "#ecaa98"}


@npc("kirio_hikifune")
def build():
    m = NpcModel("kirio_hikifune", scale=(1.24, 0.95, 1.22)).build_rig()
    sk = m.skin
    skin = Mat("#f2d4bc", light="#fde6d2", dark="#d2b098", edge="#9a7a64")
    H = Hair("#7c4a9c", "#a46cc4", "#56306e", "#341a46", sheen="#d8b8f0")
    paint_skin(sk, skin)
    paint_shihakusho(sk, BLACK, UNDER, skin)
    paint_hair(sk, H.main, side=[5, 5, 5, 4, 4, 3, 3, 3], back=7, fringe=(2, 2, 1, 1, 1, 1, 2, 2))
    face_plane(m, FACE, PAL, skin, y0=6)
    head = m["head"]
    # hair swept up from the brow into a great round bun, side locks framing the face
    hair_crown(m, H, front=31.2, side=27.0, back=25.6, top=33.0, dome=0.6)
    hair_fringe(m, H, [(-3.6, 2.2, 1.6, -8), (3.6, 2.2, 1.6, 8)], front=31.2)
    hair_sides(m, H, [(sg, -3.2, 30.8, 24.0, 1.7, 0.5, -0.4, 0.3, "main") for sg in (-1, 1)])
    hair_sides(m, H, [(sg, 0.4, 30.4, 25.0, 1.8, 0.5, 0.6, 0.0, "shadow") for sg in (-1, 1)])
    hair_back(m, H, 31.0, 25.0, n=4, width=8.4, jag=0.4, flare=0.6, dz=0.4, seed="hik")
    blob(head, (0, 35.6, 1.2), (4.8, 3.4, 4.6), H.main, layers=5, ring=3)
    blob(head, (0, 33.6, 1.6), (3.6, 1.2, 3.4), H.shadow, layers=2, ring=2)
    box(head, (-3.0, 38.6, -1.6), (3.0, 39.2, 3.6), H.hi)
    # the big silver spoon pinned through the bun, its bowl standing up over her left
    silver = Mat("#c8ccd4", light="#f2f4f8", dark="#9298a4", edge="#5a6070", style="metal")
    oseg(head, (-3.4, 34.2, 1.4), (5.6, 39.4, 1.4), 0.8, 0.5, silver)
    blob(head, (7.0, 40.4, 1.4), (1.5, 2.0, 0.55), silver, layers=3, ring=2, rot=(0, 0, -55))
    # round and plump: a full front under the kosode, the obi worn high over it
    body = m["body"]
    box(body, (-4.4, 12.8, -3.55), (4.4, 18.0, -2.7), BLACK).decal("north", d_rows(BLACK.light, [0]))
    kosode(m, BLACK, UNDER)
    hakama(m, BLACK)
    sleeves(m, BLACK, "wide", juban=UNDER)
    obi(m, UNDER, y0=15.0, y1=17.6, knot="back", z=3.85, half_w=4.95)
    zero_haori(m, L=10.0)
    m.params.update(grip="none", walk_len=1.25, stride=20, arm_swing=14,
                    pose={"*": {"head": (2, 0, 0)},
                          "idle": {"head": (0, 0, 4), "right_arm": (-14, 0, 10), "left_arm": (-14, 0, -10)}})
    return m
