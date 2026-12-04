"""Grimmjow Jaegerjaquez, Sexta Espada (sealed): light-blue swept-back hair with a few strands falling forward,
cyan eyes with teal markings under the outer corners, a cocky toothy smirk, the raised jaw-bone mask fragment on
his right cheek; a short white jacket worn wide open (turned-back lapels, popped collar) over a bare chest with the
Hollow hole in the abdomen (raised rim), black sash, white hakama, dark shoes, Pantera sealed at the left hip."""
import math

from humanoid import (npc, NpcModel, Mat, paint_skin, paint_hair, paint_uniform, paint_hole, scabbard, spike,
                      d_teeth, arrancar_uniform, hole_rim, face_plane, Hair, hair_crown, hair_lock, hair_sides,
                      hair_back, ears)

FACE = [
    "..bbbb....bbbb..",
    "................",
    "..kkkkk..kkkkk..",
    ".gkwiiw..wiiwkg.",
    ".gg..........gg.",
    "..g....d.....g..",
    ".......dd.......",
    ".....m......m...",
    "......mttttm....",
    "................",
]
FACE_RELEASED = [
    "..bbbb....bbbb..",
    "..b..........b..",
    "..kkkkk..kkkkk..",
    ".gkwiiw..wiiwkg.",
    ".gg..........gg.",
    ".gg....d.....gg.",
    "..g....dd....g..",
    ".....mmmmmmm....",
    ".....mtnnntm....",
    "......t...t.....",
]


def grimm_face(m, skin, released=False):
    face_plane(m, FACE_RELEASED if released else FACE,
               {"b": "#2a6aa8", "i": "#28c0f0", "g": "#1e9a84", "m": "#7a4a40"}, skin, y0=6)


GRIMM_HAIR = Hair("#58b2ec", "#8ad2fa", "#3a86c4", "#205c94", sheen="#c8f0ff")


def grimm_hair(m, hm=None, long=False):
    """Swept-back spiky hair: a row of thick spikes rising from the hairline and raking back over the crown, a
    second row behind them, a few short strands falling forward over the brow, short spikes at the sides."""
    H = GRIMM_HAIR
    hair_crown(m, H, front=31.0, side=27.4, back=26.0 if not long else 24.5, top=33.0, dome=0.6, side_front=-2.0,
               temple=29.6, temple_z=1.0)
    for x, ln, rz in ((-3.4, 4.6, -24), (-1.8, 5.6, -10), (0.0, 6.2, 0), (1.8, 5.6, 10), (3.4, 4.6, 24)):
        dx = ln * math.sin(math.radians(rz)) * 0.5
        hair_lock(m, (x, 31.2, -4.6), (x + dx, 31.2 + ln * 0.62, -4.6 + ln * 0.85), 2.0, 1.4, H.main, n=3, w1=0.4)
    for x, ln in ((-2.6, 4.4), (0.0, 5.0), (2.6, 4.4)):
        hair_lock(m, (x, 32.8, -0.6), (x * 1.3, 34.4, -0.6 + ln), 1.8, 1.2, H.shadow, n=2, w1=0.4)
    for x, ln, a in ((-1.4, 2.2, -16), (0.6, 1.8, 12), (2.2, 2.0, 22)):
        hair_lock(m, (x, 31.4, -5.0), (x + ln * math.sin(math.radians(a)), 31.4 - ln, -5.4), 1.0, 0.6, H.main,
                  n=2, w1=0.4)
    hair_sides(m, H, [(sg, z, 31.0, 28.6, 1.5, 1.4, 1.8) for sg in (-1, 1) for z in (0.4, 2.4)])
    if not long:
        hair_back(m, H, 31.6, 26.4, n=5, width=9.4, jag=0.5, flare=1.0, dz=1.6, seed="grimm")
    return H


@npc("espada_grimmjow")
def build():
    m = NpcModel("espada_grimmjow", scale=0.95).build_rig()
    sk = m.skin
    skin = Mat("#e6c4a2", light="#f6dcc0", dark="#c49e7c", edge="#8e6a4c")
    white = Mat("#e8e8e6", light="#fafafa", dark="#c4c6c8", edge="#90949a", style="cloth")
    trim = Mat("#202026", light="#3a3a44", dark="#141418", edge="#08080a", style="cloth")
    hm = Mat("#58b2ec", light="#8ad2fa", dark="#3a86c4", edge="#205c94", style="hair")
    paint_skin(sk, skin)
    paint_uniform(sk, white, trim, skin, open_jacket=True)
    paint_hole(sk.cv("body", "north", 0), 4, 6, r=1)
    paint_hair(sk, hm, side=[6, 6, 5, 4, 3, 3, 2, 2], back=6, fringe=(2, 1, 1, 0, 1, 1, 1, 2))
    grimm_face(m, skin)
    arrancar_uniform(m, white, trim, front="open", open_w=2.5, collar=2.4, skirt=0)
    hole_rim(m["body"], 0.0, 18.0, -2.25, r=1.5, mat=skin)
    grimm_hair(m, hm)
    ears(m, skin, y=26.4, z=0.3)
    head = m["head"]
    # jaw-bone fragment along the right cheek: jaw plate on the side and a row of teeth at the front corner
    bone = Mat("#efebe0", light="#ffffff", dark="#cdc6b6", edge="#958c7a", style="bone")
    head.cube((0.8, 2.4, 4.6), o=(-5.4, 24.6, -4.8), mat=bone)
    jaw = head.cube((3.4, 1.4, 0.8), o=(-5.4, 25.0, -5.4), mat=bone)
    jaw.decal("north", d_teeth())
    head.cube((0.8, 1.2, 1.2), o=(-5.4, 26.8, -1.2), mat=bone)
    scabbard(m, "left", sheath="#e2e2e0", hilt="#2a6aa8", wrap="#8ad2fa", guard="#c8c8d0", x=5.4, y=12.2)
    m.params.update(grip="none", special="pounce", family="espada", pose={"idle": {"body": (-2, 0, 0), "head": (2, 8, 0)}})
    return m
