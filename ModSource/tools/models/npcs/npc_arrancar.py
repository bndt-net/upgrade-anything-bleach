"""Arrancar grunt of Las Noches: white jacket open in a narrow V at the throat (the Hollow hole shows there, with a
raised rim), standing collar, black-edged cuffs, black sash knotted at the side, a short jacket hem, white hakama
and dark shoes; dark teal hair swept hard to his right from a parting over the fragment (a long side-swept
fringe over the right brow, the left side cut short behind the fragment), a broken mask fragment with a small horn on the left of the forehead, a plain hard
face with narrow yellow eyes, and a sheathed sword at the hip."""
from humanoid import (npc, NpcModel, Mat, paint_skin, paint_hair, paint_uniform, paint_hole, scabbard, spike,
                      arrancar_uniform, hole_rim, face_plane, Hair, hair_crown, hair_fringe, hair_sides, hair_back, ears)

FACE = [
    "...bb......bb...",
    "....bbb..bbb....",
    "...kkkk..kkkk...",
    "....wiw..wiw....",
    "....dd....dd....",
    "................",
    "........d.......",
    "................",
    ".....mmmmmm.....",
    ".....d....d.....",
]


@npc("arrancar")
def build():
    m = NpcModel("arrancar", scale=0.95).build_rig()
    sk = m.skin
    skin = Mat("#d2b296", light="#e6cab0", dark="#b08e72", edge="#7c624c")
    white = Mat("#e8e8e6", light="#fafafa", dark="#c4c6c8", edge="#90949a", style="cloth")
    trim = Mat("#202026", light="#3a3a44", dark="#141418", edge="#08080a", style="cloth")
    H = Hair("#2e4a50", "#4a6e74", "#1e3036", "#0e181c", sheen="#7a9a9c")
    hair = H.main
    paint_skin(sk, skin)
    paint_uniform(sk, white, trim, skin)
    f = sk.cv("body", "north", 0)
    shade_neck = skin
    for y in range(0, 4):                       # skin in the V, then the hole at the base of the throat
        for x in range(2, 6):
            f.px(x, y, shade_neck.base)
    paint_hole(f, 4, 2, r=1)
    paint_hair(sk, hair, side=[5, 5, 5, 4, 4, 3, 2, 2], back=7, fringe=(2, 3, 2, 1, 1, 2, 3, 2))
    face_plane(m, FACE, {"b": "#1c2428", "i": "#c8a838", "m": "#6a4a3e"}, skin, y0=6)
    arrancar_uniform(m, white, trim, front="v", v_top=2.4, v_meet=18.4, collar=1.6)
    hole_rim(m["body"], 0.0, 22.0, -2.25, r=1.5, mat=skin)
    hair_crown(m, H, front=31.0, side=27.4, back=25.4, top=33.0, dome=0.6, side_front=-2.2, part=2.4, temple=29.6,
               temple_z=0.8)
    ears(m, skin, y=26.4, z=0.2)
    hair_fringe(m, H, [(2.0, 3.6, 1.6, -58, 0.35), (0.8, 4.2, 1.7, -60, 0.45), (-0.6, 4.4, 1.7, -55, 0.5),
                       (-2.0, 4.2, 1.6, -40, 0.55), (-3.4, 3.4, 1.4, -22, 0.5)], front=31.2)
    hair_sides(m, H, [(-1, -2.0, 31.0, 27.8, 1.6, 1.0, -0.4), (-1, 1.2, 31.0, 26.8, 1.8, 0.9, 0.4),
                      (-1, 1.8, 31.0, 27.2, 1.7, 0.7, 0.6), (1, 0.0, 31.0, 28.4, 1.5, 0.2, 0.2),
                      (1, 2.2, 31.0, 28.0, 1.5, 0.2, 0.3)])
    hair_back(m, H, 31.4, 25.8, n=5, width=9.4, jag=0.4, flare=-0.6, dz=0.3, seed="arr")
    bone = Mat("#efebe0", light="#ffffff", dark="#cdc6b6", edge="#958c7a", style="bone")
    head = m["head"]
    frag = head.cube((4.0, 2.8, 0.8), o=(0.3, 29.0, -5.4), mat=bone)

    def cracks(fc):
        if fc.face == "north":
            fc.px(1, fc.h - 1, "#958c7a")
            fc.clear(fc.w - 1, fc.h - 1)
            fc.px(2, 1, "#2a2420")
    frag.decal("north", cracks)
    head.cube((0.8, 2.2, 4.2), o=(4.6, 29.0, -5.0), mat=bone)
    spike(head, (3.0, 31.6, -4.9), 2.6, 1.0, 22, 24, bone, tip=(1.4, 0.6, bone))
    scabbard(m, "left", sheath="#e2e2e0", hilt="#1c1c22", wrap="#6a6a74", guard="#a0a0a8", x=5.4, y=12.2)
    m.params.update(grip="none", special="spin", family="espada")
    return m
