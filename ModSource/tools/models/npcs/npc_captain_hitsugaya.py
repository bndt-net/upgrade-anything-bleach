"""Captain Toshiro Hitsugaya (10th Division): short (rig scaled to about 0.7), spiky white hair as 3D spikes, large
teal eyes under scowling brows, a small frown; shihakusho under a long-sleeved white haori with the 10th Division
number, and Hyorinmaru sealed on his back (four-pointed star guard, light-blue grip, dark-blue sheath) held by a
green sash running over the right shoulder, across the chest to the left hip and back up behind."""
from humanoid import (npc, NpcModel, Mat, paint_skin, paint_hair, paint_shihakusho, haori, spike, mix_mat, d_wrap,
                      shihakusho, hair_cap, strands, face_plane, box, strip)

FACE = [
    "..bbb......bbb..",
    "....bbb..bbb....",
    "..kkkkk..kkkkk..",
    "..wiiqw..wqiiw..",
    "..wjjjw..wjjjw..",
    "................",
    "........d.......",
    "................",
    "......mmmm......",
    ".....m....m.....",
]


@npc("captain_hitsugaya")
def build():
    m = NpcModel("captain_hitsugaya", scale=0.7).build_rig()
    sk = m.skin
    skin = Mat("#f2d8c0", light="#fce8d6", dark="#d6b49a", edge="#a8866e")
    black = Mat("#24232a", light="#3c3b46", dark="#16151a", edge="#0a090e", style="cloth")
    white = Mat("#eae8e2", light="#fbfbf7", dark="#c6c4be", edge="#98968f", style="cloth")
    hair = Mat("#e6eaee", light="#ffffff", dark="#bcc4cc", edge="#8a96a2", style="hair")
    green = Mat("#3e8a4a", light="#5cae66", dark="#2a6634", edge="#16421e", style="cloth")
    paint_skin(sk, skin)
    paint_shihakusho(sk, black, white, skin)
    paint_hair(sk, hair, side=[6, 6, 5, 5, 4, 4, 3, 3], back=7, fringe=(3, 2, 3, 1, 2, 3, 2, 3))
    face_plane(m, FACE, {"b": "#7e8a96", "i": "#34c4bc", "j": "#16807a", "q": "#e8fffc", "m": "#a06a60"}, skin, y0=6)
    shihakusho(m, black, white)
    haori(m, Mat("#ecebe6", light="#fbfbf8", dark="#c8c6c0", edge="#9a9892", style="cloth"), kanji=10,
          sleeves_kind="long", L=7.5)
    # the green sash over everything: front diagonal, over the right shoulder, back diagonal
    body = m["body"]
    strip(body, (-4.2, 24.6), (4.6, 13.8), 1.7, -4.2, -3.75, green)
    box(body, (-5.1, 24.4, -4.1), (-2.9, 25.2, 4.1), green)
    strip(body, (-4.2, 24.6), (4.6, 13.8), 1.7, 3.6, 4.05, green)
    # spiky white hair: crown, jagged fringe spikes, spikes up and out
    hair_cap(m, hair, front=30.6, side=27.0, back=25.6)
    strands(m, hair, [(-3.0, 1.3, 28.6, -14), (-1.4, 1.2, 28.0, -6), (0.4, 1.3, 28.6, 4), (2.2, 1.2, 28.2, 10),
                      (3.6, 1.0, 28.8, 18)])
    head = m["head"]
    for (x, z, rx, rz, L) in ((-2.5, -2.6, 14, -26, 4.0), (0.0, -2.9, 18, 0, 4.5), (2.5, -2.5, 16, 28, 4.0),
                              (-3.2, 0.8, -6, -42, 4.0), (3.2, 0.8, -6, 44, 4.0), (-1.4, 1.6, -22, -12, 5.0),
                              (1.4, 1.6, -22, 14, 5.0), (0.0, 3.3, -48, 0, 4.0), (-4.0, -1.8, 4, -70, 3.0),
                              (4.0, -1.8, 4, 70, 3.0)):
        spike(head, (x, 32.4, z), L, 2.0, rx, rz, hair, tip=(1.6, 1.0, hair))
    # Hyorinmaru on the back: diagonal, hilt over the right shoulder. The sheath is back_sword; the sword itself
    # (hilt, star guard and a blade that sits hidden inside the sheath) is its own bone, hyorinmaru, on the same
    # pivot, so the attack clips can carry it into his right hand (npcs/attacks.py, carry()).
    sw = m.bone("back_sword", "body", (0, 18, 4.6), rot=(0, 0, -38))
    sw.cube((1.6, 17.0, 1.2), o=(-0.8, 8.5, 4.1), mat=mix_mat("#1e3a7a", "smooth"))          # sheath
    hy = m.bone("hyorinmaru", "body", (0, 18, 4.6), rot=(0, 0, -38))
    hy.cube((1.0, 5.0, 1.0), o=(-0.5, 26.0, 4.2), mat=mix_mat("#4ab4e0", "smooth")).decal("sides", d_wrap("#e8f6fc", 2))
    star = mix_mat("#b88a40", "smooth")
    hy.cube((3.2, 0.6, 1.0), o=(-1.6, 25.4, 4.2), mat=star)
    hy.cube((0.8, 1.8, 1.0), o=(-0.4, 24.8, 4.2), mat=star)
    blade = hy.cube((0.5, 16.0, 0.7), o=(-0.25, 9.0, 4.35), mat=Mat("#d8e4ee", light="#ffffff", style="smooth"))
    blade.hd = "blade"
    m.params.update(grip="none", special="spin", draw_from="back")
    return m
