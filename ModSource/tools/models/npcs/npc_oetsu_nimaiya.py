"""Oetsu Nimaiya of the Royal Guard (Squad Zero), "the Sword God", maker of every Asauchi: a lanky, flashy, dark-
skinned man, thick black dreadlocks bunched up on top, the sides of his head shaved and dyed green, small gold-
framed sunglasses with blue lenses; a black shihakusho with a green undergarment, a shortened hakama that shows
his shins, a white sleeveless puffer jacket with the Royal Guard mark on the back and the captain's patterned hem,
green gold-trimmed slippers, and an Asauchi at the hip. (Bleach Wiki appearance notes; drawn by script.)"""
from humanoid import (npc, NpcModel, Mat, paint_skin, paint_hair, paint_shihakusho, kosode, obi, sleeves, feet,
                      face_plane, box, bell, d_rows, d_kanji, Hair, hair_lock, mix_mat, scabbard)
from sculpt import blob
from zero_kit import BLACK, WHITE, ZERO, d_captain_hem

# g green stubble at the temples, k brow, n mouth, t teeth (a broad grin)
FACE = [
    "................",
    "..kkk....kkk....",
    "................",
    "................",
    "........d.......",
    ".......dd.......",
    "................",
    "....nttttttn....",
    ".....nnnnnn.....",
]
PAL = {"g": "#3a7a3a", "k": "#120e0c", "n": "#3a1612"}


@npc("oetsu_nimaiya")
def build():
    m = NpcModel("oetsu_nimaiya", scale=(1.02, 0.94, 1.02)).build_rig()
    sk = m.skin
    skin = Mat("#8a5a3c", light="#a8744e", dark="#6a4028", edge="#42261a")
    green = Mat("#3a8a3e", light="#5aae56", dark="#286a2c", edge="#144016", style="cloth")
    stub = Mat("#2e6e32", light="#46904a", dark="#1e4e22", edge="#0e2a10", style="hair")
    gold = Mat("#e0b030", light="#fbe07a", dark="#a8801a", edge="#6a4c08", style="smooth")
    paint_skin(sk, skin)
    paint_shihakusho(sk, BLACK, green, skin, sash=BLACK, tabi="#8a5a3c", sandal="#3a8a3e")
    for leg in ("right_leg", "left_leg"):                       # shortened hakama: bare shins below the knee
        sk.fill(leg, skin, "skin", rows=(6, 10), seed="shin")
        sk.clear(leg, 1)
    paint_hair(sk, stub, side=4, back=5, fringe=(1, 1, 1, 1, 1, 1, 1, 1), style="hair")
    face_plane(m, FACE, PAL, skin, y0=4)
    head = m["head"]
    # sunglasses: small blue lenses in gold frames, arms back to the ears
    blue = Mat("#3a6ad0", light="#7aa8f4", dark="#24449a", edge="#10204a", style="smooth")
    for sg in (-1, 1):
        a, c = sorted((sg * 0.7, sg * 3.3))
        box(head, (a, 27.9, -4.7), (c, 29.3, -4.3), blue).decal("north", d_rows("#c8e0ff", [0]))
        box(head, (a, 29.3, -4.75), (c, 29.7, -4.3), gold)
        a, c = sorted((sg * 4.0, sg * 4.4))
        box(head, (a, 28.9, -4.4), (c, 29.3, -0.6), gold)
    box(head, (-0.7, 28.9, -4.7), (0.7, 29.3, -4.3), gold)
    # dreadlocks: a crown cap and a bunch tied on top, the locks springing up and falling out all round
    H = Hair("#18141a", "#302a34", "#0c0a0e", "#040304", matte=True)
    box(head, (-3.6, 31.8, -3.8), (3.6, 33.0, 4.4), H.main).decal(("north", "south", "east", "west"),
                                                                    d_rows(H.main.dark, [-1]))
    box(head, (-1.4, 33.0, -0.6), (1.4, 34.6, 2.2), gold)                     # the gold tie
    blob(head, (0.0, 34.2, 0.6), (3.6, 1.8, 3.8), H.main, layers=3, ring=3)          # the bunch over the tie
    tips = [(-6.0, 31.6, -2.4), (-6.8, 30.6, 1.2), (-5.0, 29.6, 4.8), (-1.6, 29.0, 6.6), (1.6, 29.0, 6.6),
            (5.0, 29.6, 4.8), (6.8, 30.6, 1.2), (6.0, 31.6, -2.4), (-3.4, 33.0, -5.8), (3.4, 33.0, -5.8),
            (0.0, 32.6, -6.4), (-3.0, 39.4, 0.6), (3.0, 39.4, 0.6), (0.0, 40.0, 3.0)]
    for i, tp in enumerate(tips):
        root = (tp[0] * 0.25, 35.6, 0.6 + tp[2] * 0.25)
        lift = 2.6 if tp[1] < 36 else 1.0
        hair_lock(m, root, tp, 1.8, 1.5, H.main if i % 2 else H.shadow, n=3, w1=1.2, bend=(tp[0] * 0.15, lift, tp[2] * 0.1))
    # clothes: black kosode over the green undergarment, a black sash, wide sleeves
    kosode(m, BLACK, green)
    obi(m, BLACK, knot="side")
    sleeves(m, BLACK, "fitted", bottom=13.4, cuff="#3a8a3e")
    # the shortened hakama: a waistband and a wide bell ending below the knee
    b = m["body"]
    box(b, (-4.7, 12.0, -2.8), (4.7, 14.6, 2.8), BLACK)
    for side, sg in (("right", -1), ("left", 1)):
        leg = m[side + "_leg"]
        a, c = ((-4.7, 0.0) if sg < 0 else (0.0, 4.7))
        box(leg, (a, 8.6, -2.7), (c, 12.0, 2.7), BLACK)
        a, c = ((-5.1, 0.0) if sg < 0 else (0.0, 5.1))
        walls = bell(leg, a, c, -3.1, 3.1, 6.0, 8.8, BLACK)
        walls[0].decal("north", d_rows(BLACK.edge, [-1]))
        feet(m, side, "shoe", tabi="#3a8a3e", sole="#e0b030")
        x0 = sg * 2.0
        box(leg, (x0 - 2.0, 1.95, -3.35), (x0 + 2.0, 2.2, -1.55), gold)          # gold trim on the slippers
    # the white sleeveless puffer jacket: quilted panels, open front, a puffy collar, the mark on the back
    quilt = d_rows(WHITE.dark, [2, 5, 8, 11])
    back = box(b, (-5.3, 12.4, 0.8), (5.3, 24.8, 3.8), WHITE)
    back.decal(("south", "east", "west"), quilt)
    back.decal("south", d_kanji(ZERO, col="#1c1b22", y0=1))
    for sg in (-1, 1):
        a, c = sorted((sg * 2.0, sg * 5.3))
        p = box(b, (a, 12.4, -3.8), (c, 24.8, 0.8), WHITE)
        p.decal(("north", "east", "west"), quilt)
        p.decal(("north", "east", "west", "south"), d_captain_hem(rows=2))
        a, c = sorted((sg * 2.0, sg * 2.6))
        box(b, (a, 12.4, -4.1), (c, 24.9, -3.6), WHITE)                         # the zip edge
        a, c = sorted((sg * 3.0, sg * 5.5))
        box(b, (a, 24.6, -3.4), (c, 26.0, 3.9), WHITE)                          # puffy collar
    box(b, (-3.0, 24.6, 2.2), (3.0, 26.2, 4.1), WHITE)
    back.decal("south", d_captain_hem(rows=2))
    # an Asauchi through the sash on the left hip
    scabbard(m, "left", sheath="#24242c", hilt="#2a2a32", wrap="#d8d8d0", guard="#8a7040", length=12.0, y=13.4)
    m.params.update(grip="pockets", walk_len=1.0, stride=30, arm_swing=20,
                    pose={"*": {"head": (-4, 0, 0), "body": (-2, 0, 0)},
                          "idle": {"head": (-4, 10, 0)}})
    return m
