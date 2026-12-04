"""Captain Kenpachi Zaraki (11th Division): tall (about 1.05 of the base rig), black hair set in spikes each tipped
with a small bell, a raised eyepatch over the right eye, a long scar down over the left eye, narrow fierce eyes and
a wide toothy grin; open-chested shihakusho with wide sleeves and hakama, a torn sleeveless haori with the 11th
Division number, and a long notched sword."""
from geo import mix
from humanoid import (npc, NpcModel, Mat, paint_skin, paint_hair, paint_shihakusho, haori, katana, spike, eyepatch,
                      shihakusho, hair_cap, face_plane, box)

# 16x16 face from texel row 4. p = eyepatch, x = scar (runs over the left eye, which still sees)
FACE = [
    "...........x....",
    "...........x....",
    "kkkkkkkk..bxbbb.",
    ".kppppppk.kxkkk.",
    "..pppppp..wxij..",
    "..pppppp...x....",
    "...pppp....x....",
    ".......d...x....",
    "......dd...x....",
    "...mttttttttm...",
    "....mtnnnntm....",
    "......mmmm......",
]


@npc("captain_kenpachi")
def build():
    m = NpcModel("captain_kenpachi", scale=(1.05, 1.06, 1.05)).build_rig()
    sk = m.skin
    skin = Mat("#dcb08a", light="#eec8a4", dark="#b88a66", edge="#86603e")
    black = Mat("#24232a", light="#3c3b46", dark="#16151a", edge="#0a090e", style="cloth")
    white = Mat("#eae8e2", light="#fbfbf7", dark="#c6c4be", edge="#98968f", style="cloth")
    hair = Mat("#1c1b20", light="#34333c", dark="#100f13", edge="#050406", style="hair")
    paint_skin(sk, skin)
    paint_shihakusho(sk, black, white, skin, open_chest=1)
    f = sk.cv("body", "north", 0)
    f.px(3, 2, skin.edge)                       # chest scars
    f.px(4, 3, skin.edge)
    eyepatch(sk, "right", col="#141418")
    paint_hair(sk, hair, side=[6, 6, 5, 5, 4, 3, 3, 2], back=7, fringe=(2, 1, 2, 1, 2, 1, 2, 2))
    face_plane(m, FACE, {"b": "#100f13", "i": "#7a6a40", "j": "#3a3020", "p": "#141418",
                         "x": mix(skin.edge, "#7a3030", 0.35), "m": "#5a2a26"}, skin, y0=4)
    head = m["head"]
    patch = Mat("#18181c", light="#2a2a30", dark="#101014", edge="#060608", style="smooth")
    box(head, (-3.0, 26.7, -4.65), (-0.6, 28.8, -4.15), patch)                       # raised eyepatch
    box(head, (-4.55, 28.3, -4.6), (-3.0, 28.7, -4.2), patch)                        # strap to the side
    box(head, (-0.6, 28.7, -4.55), (0.2, 29.1, -4.2), patch)
    shihakusho(m, black, white, open_chest=True)
    haori(m, Mat("#e6e4de", light="#f8f8f4", dark="#c0beb6", edge="#929088", style="cloth"), kanji=11,
          sleeves_kind="none", L=8.5, ragged=True)
    # hair: a crown, then eleven spikes radiating from the crown and the back, each with a bell at the tip
    hair_cap(m, hair, front=30.8, side=27.0, back=25.5)
    bell = Mat("#e0b030", light="#fbe07a", dark="#a8801a", edge="#6a4c08", style="smooth")
    spikes = ((-3, 32.4, -2.2, 6, -40), (0, 32.6, -2.4, 10, 0), (3, 32.4, -2.2, 6, 40), (-3.8, 31.6, 1.0, -10, -60),
              (3.8, 31.6, 1.0, -10, 60), (-2, 32.6, 2.5, -40, -30), (2, 32.6, 2.5, -40, 30), (0, 32.0, 3.8, -62, 0),
              (-3.8, 28.0, 3.8, -80, -45), (3.8, 28.0, 3.8, -80, 45), (0, 27.0, 4.3, -100, 0))
    for x, y, z, rx, rz in spikes:
        spike(head, (x, y, z), 4.0, 1.6, rx, rz, hair, tip=(1.8, 0.9, hair))
        tip = spike(head, (x, y, z), 6.4, 0.9, rx, rz, bell)    # bell sits past the tip
        tip[0].s = (0.9, 0.9, 0.9)
        tip[0].o = (x - 0.45, y + 5.6, z - 0.45)
    katana(m, hilt="#3a3026", wrap="#a89878", guard="#5a5a60", blade="#c4ccd2", blade_len=17, notched=True)
    m.params.update(grip="one", special="smash", draw_from="none", pose={"idle": {"body": (3, 0, 0), "head": (-4, 0, 0)}})
    return m
