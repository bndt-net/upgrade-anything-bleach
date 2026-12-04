"""Dordoni Alessandro Del Socaccio, Privaron Espada 103 (sealed): tall and flamboyant. Dark hair slicked straight
back from a widow's peak (combed locks running front to back, the ends flicking up at the nape), two thin curled
strands hanging over the forehead, long sideburns; a low flat bone plate across the forehead with a short horn
jutting outward from each end, arched brows, heavy-lidded smug eyes, a thin curled moustache and a pointed goatee; a white Arrancar
uniform with a big flared collar standing open behind the head, black-edged flared cuffs, a black sash, a short
jacket hem, white hakama, dark shoes, his sword sealed at the left hip."""
from humanoid import (npc, NpcModel, Mat, paint_skin, paint_hair, paint_uniform, scabbard, spike, arrancar_uniform,
                      face_plane, box, bell, d_rows, d_cracks, Hair, hair_crown, hair_back, hair_lock, sideburns, ears)

FACE = [
    "...bbb....bbb...",
    "..b...b..b...b..",
    "..kkkkk..kkkkk..",
    "..dwiiw..wiiwd..",
    "................",
    ".......dd.......",
    "..h...d..d...h..",
    "...hhhh..hhhh...",
    "......mmmm......",
    ".......gg.......",
    ".......gg.......",
]
PAL = {"b": "#1c1612", "i": "#4a2e1e", "h": "#1c1612", "g": "#241c16", "m": "#7a4a40"}

SKIN = dict(base="#dcb494", light="#ecccb0", dark="#ba9274", edge="#86664c")
HAIR = dict(base="#2a221c", light="#463a30", dark="#1a1410", edge="#0a0806")


def dordoni_head(m, horn=1.0):
    """Shared by the sealed and released forms: skin, face, slicked hair, the horned forehead fragment."""
    sk = m.skin
    skin = Mat(SKIN["base"], light=SKIN["light"], dark=SKIN["dark"], edge=SKIN["edge"])
    H = Hair(HAIR["base"], HAIR["light"], HAIR["dark"], HAIR["edge"], sheen="#7a6a5c")
    hair = H.main
    paint_skin(sk, skin)
    paint_hair(sk, hair, side=[7, 7, 6, 6, 5, 5, 4, 3], back=7, fringe=(2, 1, 1, 1, 1, 1, 1, 2))
    face_plane(m, FACE, PAL, skin, y0=5)
    head = m["head"]
    # slicked back: a high crown with a widow's peak, combed locks lying flat from the hairline over the top to
    # the nape, the ends flicking up and out; long sideburns
    hair_crown(m, H, front=31.3, side=26.8, back=25.2, top=33.0, dome=0.8, side_front=-2.4, peak=1.1, temple=29.8,
               temple_z=1.0)
    ears(m, skin, y=26.4, z=0.2)
    for i, x in enumerate((-3.6, -2.0, -0.5, 1.0, 2.5, 3.9)):
        mt = H.main if i % 2 else H.shadow
        hair_lock(m, (x * 0.85, 31.6, -4.95), (x * 1.08, 31.0, 5.0), 1.7, 0.7, mt, n=5, w1=1.3,
                  bend=(0, 5.0 - 0.25 * abs(x), 0), tips=False)
    hair_back(m, H, 32.8, 25.6, n=6, width=9.6, jag=0.3, flare=0.6, dz=1.6, seed="nape", wave=0.0)
    for x in (-3.0, -1.0, 1.0, 3.0):                                       # the ends flick up at the nape
        hair_lock(m, (x, 26.2, 5.6), (x * 1.2, 26.6, 7.0), 1.6, 0.6, H.main, n=2, w1=0.5)
    sideburns(m, H, 25.4, 29.8, z0=-1.9, z1=-1.0, t=0.5)
    # two thin strands curling down over the forehead from the hairline, each ending in a hooked curl
    for sg in (-1, 1):
        tip = (sg * 2.0, 28.9, -5.6)
        hair_lock(m, (sg * 1.1, 31.6, -5.0), tip, 0.8, 0.6, H.main, n=3, w1=0.5, bend=(sg * 0.9, 0, -0.4),
                  tips=False)
        hair_lock(m, tip, (sg * 1.3, 29.6, -5.7), 0.6, 0.5, H.main, n=1, w1=0.5, tips=False)
    # forehead fragment: a low, flat bone plate across the brow, notched in the middle, and a short horn
    # jutting outward from each end (tilted a little up)
    bone = Mat("#efebe0", light="#ffffff", dark="#cdc6b6", edge="#958c7a", style="bone")
    plate = box(head, (-3.3, 29.6, -5.0), (3.3, 30.7, -4.45), bone)
    plate.decal("north", d_cracks("#958c7a", "dordoni", 1))
    box(head, (-0.5, 29.3, -5.1), (0.5, 29.7, -4.5), bone)                  # the notch's point over the nose
    for sg in (-1, 1):
        a_, c_ = sorted((sg * 3.2, sg * 4.6))
        box(head, (a_, 29.7, -4.9), (c_, 30.6, -3.0), bone)                  # the plate wraps the temple
        spike(head, (sg * 4.3, 30.2, -4.0), 1.5 * horn, 1.6, -8, sg * 58, bone, tip=(1.1 * horn, 0.9, bone))
    return skin, hair, bone


def flared_collar(m, white, trim, h=5.2, flare=26):
    """A tall collar standing open behind the head, its two wings flaring out to the sides."""
    b = m["body"]
    box(b, (-3.8, 24.0, 3.6), (3.8, 24.0 + h, 4.3), white).decal("sides", d_rows(trim.base, [0]))
    for sg in (-1, 1):
        a, c = sorted((sg * 3.6, sg * 8.2))
        b.cube((c - a, h - 0.4, 0.6), o=(a, 24.2, 3.2), mat=white, rot=(0, -sg * 40, sg * flare),
               piv=(sg * 3.6, 24.2, 3.6)).decal("sides", d_rows(trim.base, [0]))
        a, c = sorted((sg * 4.4, sg * 5.0))
        box(b, (a, 24.0, -2.2), (c, 24.0 + h * 0.55, 3.6), white).decal("sides", d_rows(trim.base, [0]))


@npc("privaron_dordoni")
def build():
    m = NpcModel("privaron_dordoni", scale=(0.94, 1.0, 0.94)).build_rig()
    sk = m.skin
    white = Mat("#ecebe8", light="#fbfbfa", dark="#c8c8ca", edge="#92949a", style="cloth")
    trim = Mat("#202026", light="#3a3a44", dark="#141418", edge="#08080a", style="cloth")
    skin, hair, bone = dordoni_head(m)
    paint_uniform(sk, white, trim, skin)
    arrancar_uniform(m, white, trim, front="v", v_top=1.8, v_meet=20.0, collar=2.2, skirt=4.2)
    flared_collar(m, white, trim)
    # flared, black-edged cuffs over the hands
    for side, sg in (("right", -1), ("left", 1)):
        arm = m[side + "_arm"]
        cx = sg * 6.0
        walls = bell(arm, cx - 3.1, cx + 3.1, -3.1, 3.1, 12.2, 15.0, white, t=0.4)
        for w in walls:
            w.decal(("north", "south", "east", "west"), d_rows(trim.base, [-1]))
    # a black cravat knot at the throat
    box(m["body"], (-1.0, 22.2, -3.4), (1.0, 23.8, -2.9), trim)
    box(m["body"], (-0.6, 20.4, -3.3), (0.6, 22.2, -3.0), trim)
    scabbard(m, "left", sheath="#e2e2e0", hilt="#3a2a22", wrap="#c8a868", guard="#b89a5a", x=5.4, y=12.2)
    m.params.update(grip="none", special="spin", family="espada", walk_len=1.05, stride=30,
                    pose={"idle": {"body": (-3, 0, 0), "head": (-4, -10, 0), "left_arm": (0, 0, -6)}})
    return m
