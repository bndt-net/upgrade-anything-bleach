"""Captain-Commander Genryusai Shigekuni Yamamoto (1st Division): bald with a crossed scar on the forehead and
scalp, eyes squeezed shut, long drooping white brows (raised), a drooping white moustache and a very long white
beard tied with a purple band; shihakusho with wide sleeves and hakama, the long-sleeved white haori with the 1st
Division number worn draped over the shoulders (its empty sleeves hang behind the arms), and his gnarled staff
(Ryujin Jakka sealed)."""
from geo import mix
from humanoid import (npc, NpcModel, Mat, paint_skin, paint_shihakusho, haori, chain_bones, mix_mat, d_stripes,
                      shihakusho, face_plane, box, strip)

# W = white brow/beard hair, x = scar, closed eyes are creased lines
FACE = [
    "................",
    "......x..x......",
    ".......xx.......",
    ".......xx.......",
    "......x..x......",
    "..dddd....dddd..",
    ".WWWWW....WWWWW.",
    "WWWe..d..d..eWWW",
    "WW.ekkk..kkke.WW",
    "W...ddd..ddd...W",
    ".d.....dd.....d.",
    "......deed......",
    "...WWWWWWWWWW...",
    "..WWWWnnnnWWWW..",
    ".WWWWWWWWWWWWWW.",
    "WWWWWWWWWWWWWWWW",
]


@npc("captain_yamamoto")
def build():
    m = NpcModel("captain_yamamoto", scale=0.95).build_rig()
    sk = m.skin
    skin = Mat("#d8ac88", light="#ecc6a4", dark="#b48664", edge="#7e5a3e")
    black = Mat("#24232a", light="#3c3b46", dark="#16151a", edge="#0a090e", style="cloth")
    white = Mat("#eae8e2", light="#fbfbf7", dark="#c6c4be", edge="#98968f", style="cloth")
    beard = Mat("#eeece6", light="#ffffff", dark="#c8c4bc", edge="#9a958c", style="hair")
    paint_skin(sk, skin)
    paint_shihakusho(sk, black, white, skin)
    scar = mix(skin.dark, "#9a5a48", 0.3)
    top = sk.cv("head", "up", 0)
    for i in range(8):                          # the crossed scar continues over the scalp
        top.px(i, i, scar)
        top.px(7 - i, i, scar)
    hb = sk.band("head", 0, beard)              # white sideburns into the beard
    for x in list(range(5, 8)) + list(range(16, 19)):
        for y in range(4, 8):
            hb.px(x, y, beard.base if (x + y) % 2 else beard.dark)
    face_plane(m, FACE, {"W": beard.light, "x": scar, "k": skin.edge, "n": "#5a3a30"}, skin, y0=0)
    head = m["head"]
    # raised brows drooping past the eyes, and the moustache
    for sg in (-1, 1):
        a, c = sorted((sg * 0.8, sg * 3.6))
        box(head, (a, 28.6, -4.75), (c, 29.3, -4.2), beard)
        strip(head, (sg * 3.4, 29.0), (sg * 4.9, 26.4), 0.8, -4.7, -4.2, beard)
        strip(head, (sg * 0.3, 26.6), (sg * 3.0, 24.3), 1.0, -4.8, -4.2, beard)
    shihakusho(m, black, white)
    haori(m, Mat("#ecebe6", light="#fbfbf8", dark="#c8c6c0", edge="#9a9892", style="cloth"), kanji=1,
          sleeves_kind="draped", L=10)
    # the beard: two hanging segments from the chin, tied near the end with a purple band
    bones = chain_bones(m, "beard", "head", (0, 24.2, -4.4), 7.5, 2, kind="hang")
    m[bones[0]].cube((6.0, 8.0, 1.8), o=(-3.0, 16.6, -5.4), mat=beard)
    m[bones[0]].cube((3.6, 3.0, 1.2), o=(-1.8, 21.0, -6.0), mat=beard)
    m[bones[1]].cube((3.6, 8.0, 1.4), o=(-1.8, 9.2, -5.2), mat=beard)
    m[bones[1]].cube((4.0, 1.2, 1.8), o=(-2.0, 13.0, -5.4), mat=mix_mat("#6a3c8a", "smooth"))
    m[bones[1]].cube((2.2, 2.0, 1.0), o=(-1.1, 7.4, -5.0), mat=beard)
    # the staff: a gnarled wooden cane, held upright in front of the right fist
    wood = Mat("#7a5a3a", light="#9a7a52", dark="#5a3e24", edge="#3a2614", style="plain")
    st = m.bone("staff", "right_arm", (-6.0, 13.5, -3.7))
    st.cube((1.3, 19.0, 1.3), o=(-6.65, 0.4, -4.35), mat=wood).decal("sides", d_stripes("#5a3e24", "#7a5a3a", 3, False))
    st.cube((1.9, 1.8, 1.9), o=(-6.95, 19.2, -4.65), mat=wood)
    m.params.update(grip="staff", special="smash", draw_from="none", walk_len=1.15, stride=26, arm_swing=10,
                    pose={"*": {"body": (4, 0, 0), "head": (-3, 0, 0)}})
    return m
