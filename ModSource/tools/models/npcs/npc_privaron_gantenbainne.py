"""Gantenbainne Mosqueda, Privaron Espada 107 (sealed): tall and broad, dark brown skin, a huge round orange afro
(a stepped dome standing well clear of the head), his mask fragment as a bone visor across the forehead with a
five-pointed star in the middle, thick sideburns running into a short chin beard, a broad confident grin; a white
jacket worn open over a bare muscled chest (turned-back black-edged lapels, short sleeves, black wristbands), a
black sash, white hakama and dark shoes."""
import math

from humanoid import (npc, NpcModel, Mat, paint_skin, paint_hair, paint_uniform, arrancar_uniform, hair_cap,
                      face_plane, box, strip, d_rows)
from sculpt import blob

FACE = [
    "................",
    "..bbbbb..bbbbb..",
    "..kkkk....kkkk..",
    "..wiiw....wiiw..",
    "...........d....",
    ".......dd.......",
    "hh....d..d....hh",
    "hh.nttttttttn.hh",
    "hhh.nnnnnnnn.hhh",
    ".hhh..hhhh..hhh.",
]
PAL = {"b": "#1a0e08", "i": "#3a2010", "h": "#1a0e08", "n": "#4a1c16"}

SKIN = dict(base="#8a5838", light="#a8704c", dark="#6c4228", edge="#462a18")
AFRO = dict(base="#e8782a", light="#ffa050", dark="#bc5818", edge="#7c360a")


def gant_head(m, plates=False):
    sk = m.skin
    skin = Mat(SKIN["base"], light=SKIN["light"], dark=SKIN["dark"], edge=SKIN["edge"])
    afro = Mat(AFRO["base"], light=AFRO["light"], dark=AFRO["dark"], edge=AFRO["edge"], style="fur")
    paint_skin(sk, skin)
    paint_hair(sk, afro, side=[6, 6, 5, 5, 4, 4, 3, 3], back=7, fringe=(2, 2, 2, 2, 2, 2, 2, 2), style="fur")
    face_plane(m, FACE, PAL, skin, y0=6)
    head = m["head"]
    hair_cap(m, afro, front=30.8, side=26.0, back=25.0, side_front=-2.2)
    # the afro: a big stepped dome on top and behind the head
    blob(head, (0, 33.0, 1.0), (7.2, 5.4, 7.0), afro, layers=5, ring=3, ylim=(-0.42, 1.0))
    blob(head, (0, 30.0, 3.4), (6.2, 3.4, 3.6), afro, layers=3, ring=2)
    beard = Mat("#1a0e08", light="#2e1a10", dark="#100804", edge="#060302", style="hair")
    for sg in (-1, 1):
        a, c = sorted((sg * 4.3, sg * 4.9))
        box(head, (a, 24.4, -3.4), (c, 28.2, 0.4), beard)                            # sideburns
    box(head, (-1.4, 23.2, -4.7), (1.4, 24.6, -3.6), beard)                          # chin beard
    # mask fragment: a bone visor across the forehead with a star in the middle
    bone = Mat("#efebe0", light="#ffffff", dark="#cdc6b6", edge="#958c7a", style="bone")
    box(head, (-4.9, 29.6, -5.3), (4.9, 30.8, -4.4), bone).decal("north", d_rows("#958c7a", [-1]))
    for sg in (-1, 1):
        a, c = sorted((sg * 4.5, sg * 5.2))
        box(head, (a, 29.6, -4.6), (c, 30.6, -1.0), bone)                           # temple arms
    cx, cy = 0.0, 30.4
    box(head, (-1.0, 29.4, -5.9), (1.0, 31.4, -5.2), bone)
    for k in range(5):
        a = math.radians(90 + 72 * k)
        tip = (cx + 2.6 * math.cos(a), cy + 2.6 * math.sin(a))
        strip(head, (cx + 0.6 * math.cos(a), cy + 0.6 * math.sin(a)), tip, 1.0, -6.0, -5.3, bone)
    return skin, afro, bone


@npc("privaron_gantenbainne")
def build():
    m = NpcModel("privaron_gantenbainne", scale=(1.08, 1.04, 1.06)).build_rig()
    sk = m.skin
    white = Mat("#e8e8e6", light="#fafafa", dark="#c4c6c8", edge="#90949a", style="cloth")
    trim = Mat("#202026", light="#3a3a44", dark="#141418", edge="#08080a", style="cloth")
    skin, afro, bone = gant_head(m)
    paint_uniform(sk, white, trim, skin, open_jacket=True, sleeves="short")
    arrancar_uniform(m, white, trim, front="open", open_w=2.7, collar=1.8, skirt=3.0, sleeves_kind="short")
    body = m["body"]
    # chest and abs as raised muscle
    for sg in (-1, 1):
        a, c = sorted((sg * 0.2, sg * 2.6))
        box(body, (a, 20.6, -2.55), (c, 23.2, -2.0), skin).decal("north", d_rows(skin.dark, [-1]))
    for y in (19.0, 17.4, 15.8):
        for sg in (-1, 1):
            a, c = sorted((sg * 0.2, sg * 1.5))
            box(body, (a, y, -2.4), (c, y + 1.3, -2.0), skin)
    # bare forearms with black wristbands
    for side, sg in (("right", -1), ("left", 1)):
        arm = m[side + "_arm"]
        cx = sg * 6.0
        box(arm, (cx - 2.4, 12.6, -2.4), (cx + 2.4, 14.6, 2.4), trim).decal("sides", d_rows("#5a5a66", [0]))
    m.params.update(grip="none", special="smash", family="espada", walk_len=1.1, stride=28, arm_swing=22,
                    pose={"idle": {"body": (-2, 0, 0), "right_arm": (-8, 0, 6), "left_arm": (-8, 0, -6)}})
    return m
