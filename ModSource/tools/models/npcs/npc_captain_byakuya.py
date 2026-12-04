"""Captain Byakuya Kuchiki (6th Division): pale and calm, half-lidded grey eyes under thin brows, long straight
black hair to the shoulders with a strand falling between the eyes, white kenseikan hairpieces, a pale silvery
scarf (Ginpaku Kazahana no Usuginu) wound round the neck with a long end down the back, a long-sleeved white haori
with the 6th Division number over the shihakusho, Senbonzakura sealed (bronze guard, lavender grip, white
sheath)."""
from humanoid import (npc, NpcModel, Mat, paint_skin, paint_hair, paint_shihakusho, haori, katana, scabbard,
                      chain_bones, d_stripes, shihakusho, face_plane, box, Hair, hair_crown, hair_fringe, hair_sides,
                      hair_back, hair_lock)

FACE = [
    "................",
    "..bbbbb..bbbbb..",
    "...ddd....ddd...",
    "..kkkkk..kkkkk..",
    "...wjjw..wjjw...",
    "................",
    "........d.......",
    "................",
    "......mmm.......",
    "................",
]


@npc("captain_byakuya")
def build():
    m = NpcModel("captain_byakuya", scale=0.95).build_rig()
    sk = m.skin
    skin = Mat("#f2dcc8", light="#fcece0", dark="#d6b8a2", edge="#a88a74")
    black = Mat("#24232a", light="#3c3b46", dark="#16151a", edge="#0a090e", style="cloth")
    white = Mat("#eae8e2", light="#fbfbf7", dark="#c6c4be", edge="#98968f", style="cloth")
    H = Hair("#1c1b22", "#34333e", "#100f14", "#050407", sheen="#5a6074")
    hair = H.main
    paint_skin(sk, skin)
    paint_shihakusho(sk, black, white, skin)
    paint_hair(sk, hair, side=[8, 8, 8, 7, 6, 5, 4, 3], back=8, fringe=(4, 2, 2, 4, 1, 2, 2, 4))
    face_plane(m, FACE, {"b": "#141218", "j": "#545866", "m": "#a07a70"}, skin, y0=6)
    shihakusho(m, black, white)
    haori(m, Mat("#ecebe6", light="#fbfbf8", dark="#c8c6c0", edge="#9a9892", style="cloth"), kanji=6, kanji_y=6,
          sleeves_kind="long", L=9.5)
    # long straight hair, neat: parted in the centre, the forehead clear apart from the locks threaded through the
    # kenseikan, the sides falling straight and even to the shoulders, a straight even fall down the back
    hair_crown(m, H, front=31.6, side=24.0, back=23.0, top=33.0, dome=0.6, side_front=-2.6, part=0.0)
    for sg in (-1, 1):                                  # the hair parts and sweeps down past the temples
        hair_lock(m, (sg * 0.8, 32.2, -5.0), (sg * 4.6, 29.4, -4.6), 2.0, 0.6, H.main, n=2, w1=1.4, tips=False)
    hair_sides(m, H, [(sg, z, 31.4, 22.2, 2.3, 0.3, 0.3, 0, "shadow" if k % 2 else "main") for sg in (-1, 1)
                      for k, z in enumerate((-2.2, -0.2, 1.8, 3.6))])
    hair_back(m, H, 31.6, 21.8, n=7, width=9.8, jag=0.0, flare=0.2, dz=0.4)
    head = m["head"]
    # kenseikan: white tubes clamping locks of hair - three in a row over the forehead (each lock bunched up
    # through its tube and falling forward), two on the NPC's left side above the ear
    ken = Mat("#f4f2ee", light="#ffffff", dark="#cfcbc4", edge="#9c968c", style="smooth")
    band = d_stripes("#cfcbc4", "#f4f2ee", 1, True)
    for x in (-2.4, 0.0, 2.4):
        hair_lock(m, (x, 33.6, -4.4), (x * 1.15, 29.4, -5.9), 1.2, 0.7, H.main, n=3, w1=0.5)
        head.cube((1.5, 3.2, 1.5), o=(x - 0.75, 32.0, -5.6), mat=ken, rot=(-28, 0, 0),
                  piv=(x, 32.0, -4.85)).decal("sides", band)
    for y in (31.6, 29.6):
        head.cube((1.4, 1.4, 3.2), o=(4.7, y, -3.0), mat=ken).decal("sides", d_stripes("#cfcbc4", "#f4f2ee", 1,
                                                                                        False))
    hair_lock(m, (5.4, 32.2, -1.4), (5.9, 26.4, -1.9), 1.3, 0.7, H.main, n=3, w1=0.6)
    # the scarf: wound round the neck over the haori collar, a fold at the front, a long end down the back
    scarf = Mat("#c6dccf", light="#e4f2ea", dark="#9fb8aa", edge="#6e8a7c", style="smooth")
    body = m["body"]
    box(body, (-5.3, 23.0, -3.9), (5.3, 24.9, 3.95), scarf)
    box(body, (-2.6, 20.8, -4.3), (-0.2, 23.4, -3.85), scarf)
    tail = chain_bones(m, "scarf", "body", (1.0, 23.5, 4.0), 5.0, 2, kind="hang")
    m[tail[0]].cube((6.0, 6.0, 0.6), o=(-2.0, 17.6, 3.95), mat=scarf)
    m[tail[1]].cube((5.0, 6.5, 0.5), o=(-1.4, 11.4, 4.0), mat=scarf)
    katana(m, hilt="#5c4f80", wrap="#a898d0", guard="#b08a48", blade_len=14)
    scabbard(m, "left", sheath="#e8e6e0", hilt="#5c4f80", wrap="#a898d0", guard="#b08a48", x=5.4)
    m.params.update(grip="one", special="spin", draw_from="hip")
    return m
