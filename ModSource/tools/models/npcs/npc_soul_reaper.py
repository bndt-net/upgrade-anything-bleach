"""Unseated Soul Reaper: black shihakusho (kosode with raised lapels over a white juban, wide open sleeves, white
obi, flared pleated hakama), tabi and zori, short plain cropped dark hair (a low crown, a short uneven fringe,
neat sideburns and a tidy nape: the ordinary cut the named characters are measured against), a plain young face,
a plain katana."""
from humanoid import (npc, NpcModel, Mat, paint_skin, paint_hair, paint_shihakusho, katana, scabbard, shihakusho,
                      face_plane, Hair, hair_crown, hair_fringe, hair_back, sideburns, ears)

FACE = [
    "................",
    "...bbbb..bbbb...",
    "...kkkk..kkkk...",
    "...wiij..jiiw...",
    "................",
    "........d.......",
    ".......dd.......",
    "................",
    "......mmmm......",
    "................",
]


@npc("soul_reaper")
def build():
    m = NpcModel("soul_reaper", scale=0.95).build_rig()
    sk = m.skin
    skin = Mat("#e8c4a0", light="#f6dcc0", dark="#c99c78", edge="#9c7050")
    black = Mat("#26252c", light="#3e3d48", dark="#18171d", edge="#0c0b10", style="cloth")
    white = Mat("#e8e6e0", light="#fafaf6", dark="#c4c2bc", edge="#96948e", style="cloth")
    H = Hair("#2c2420", "#4a3c32", "#1a1412", "#0c0908", sheen="#6a5a4c")
    hair = H.main
    paint_skin(sk, skin)
    paint_shihakusho(sk, black, white, skin)
    paint_hair(sk, hair, side=[4, 4, 4, 3, 2, 1, 1, 1], back=6, fringe=(2, 2, 1, 1, 1, 2, 2, 2))
    face_plane(m, FACE, {"b": "#1e1814", "i": "#5a3c26", "j": "#3a2618", "m": "#8a5a4a"}, skin, y0=6)
    # clothing, inside out
    shihakusho(m, black, white)
    # hair: short and cropped, close to the head
    hair_crown(m, H, front=31.1, side=27.6, back=26.2, top=32.8, dome=0.4, side_front=-2.2, temple=29.4,
               temple_z=1.4)
    hair_fringe(m, H, [(-3.3, 1.2, 1.5, -8), (-1.8, 1.5, 1.6, 6), (-0.2, 1.1, 1.5, -4), (1.4, 1.4, 1.6, 8),
                       (3.0, 1.0, 1.5, 12)])
    sideburns(m, H, 27.2, 29.6, z0=-1.6, z1=-0.9, t=0.4)
    ears(m, skin, y=26.6, z=0.3)
    hair_back(m, H, 31.0, 25.8, n=5, width=9.2, jag=0.3, flare=0.1, dz=0.2)
    katana(m)
    scabbard(m, "left", x=5.3)
    m.params.update(grip="one", special="spin")
    return m
