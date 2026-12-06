"""Kugo Ginjo, leader of Xcution: short, spiky black hair falling in rough bangs over the brow, dark eyes and a sure
half-smile; a long dark coat worn open with a thick grey fur collar round the neck and down the lapels, a dark grey
shirt, black trousers and boots, and his Fullbring, the Cross of Scaffold: a silver cross on a chain at his chest.
In an attack (and his misc.release) it becomes the broadsword in his right hand, a bone of its own (`sword`, scale 0
at rest)."""
import math

from humanoid import (npc, NpcModel, Mat, paint_skin, paint_hair, face_plane, box, d_rows, Hair,
                      hair_crown, hair_lock, hair_fringe, hair_sides, hair_back, ears)
from struct_kit import check_face, cloth, paint_suit, shirt, trousers, shoes, belt, long_coat, show_prop

FACE = check_face([
    "..bbbbb..bbbbb..",
    "...bb......bb...",
    "..kkkkk..kkkkk..",
    "..kwiij..jiiwk..",
    "...ee......ee...",
    "........d.......",
    ".......dd.......",
    "................",
    ".....mmmmmmd....",
    "................",
])
def d_tufts(fur):
    """Decal: fur in tufts: a dark parting every third column, a light tip here and there."""
    def fn(fc):
        for x in range(fc.w):
            for y in range(fc.h):
                if not fc.get(x, y)[3]:
                    continue
                if (x + (y // 2)) % 3 == 0:
                    fc.px(x, y, fur.dark)
                elif (x * 7 + y * 3) % 11 == 0:
                    fc.px(x, y, fur.light)
    return fn


PAL = {"b": "#121014", "i": "#3a2a22", "j": "#1e1612", "m": "#6a4a3e", "e": "#b89478"}
SILVER = Mat("#c8ccd2", light="#f2f4f8", dark="#8a9098", edge="#4e545c", style="metal")


def cross_pendant(m):
    """Cross of Scaffold sealed: a silver cross on a fine chain."""
    b = m["body"]
    z = -2.62
    for k in range(4):                                   # the chain, from the neck down to the cross
        sg = -1 if k % 2 else 1
        box(b, (-0.25 + sg * 0.15, 22.0 - k * 0.9, z - 0.2), (0.25 + sg * 0.15, 22.8 - k * 0.9, z), SILVER)
    box(b, (-0.35, 16.0, z - 0.4), (0.35, 18.9, z), SILVER)                 # upright
    box(b, (-1.1, 17.6, z - 0.4), (1.1, 18.2, z), SILVER)                   # arms
    box(b, (-0.55, 18.6, z - 0.45), (0.55, 19.4, z), SILVER)                # bail


def fullbring_sword(m):
    """The Cross of Scaffold as a sword: broad silver blade forward from the fist, a cross-shaped guard, the chain
    hanging from the pommel."""
    x, y, z = -6.0, 13.5, 0.0
    b = m.bone("sword", "right_arm", (x, y, z), rot=(-12, 0, 0))
    grip = Mat("#2a2a30", light="#44444c", dark="#1a1a1e", edge="#0a0a0c", style="smooth")
    b.cube((1.0, 1.0, 4.2), c=(x, y, z + 0.2), mat=grip).decal("sides", d_rows("#5a5a64", [0]))
    b.cube((1.4, 4.6, 0.8), c=(x, y + 0.4, z - 2.2), mat=SILVER)                # guard: the cross upright
    b.cube((1.4, 1.2, 0.8), c=(x, y - 2.4, z - 2.2), mat=SILVER)
    b.cube((5.4, 1.2, 0.8), c=(x, y + 1.0, z - 2.2), mat=SILVER)                # and its arms
    blade = Mat("#d8dde4", light="#ffffff", dark="#9aa2ac", edge="#5e6670", style="smooth")
    bl = b.cube((0.6, 2.4, 15.0), o=(x - 0.3, y - 1.2, z - 2.6 - 15.0), mat=blade)
    bl.hd = "blade"
    bl.decal(("east", "west"), lambda fc: [fc.px(xx, fc.h // 2, "#7a828c") for xx in range(1, fc.w - 1)])
    b.cube((0.6, 1.4, 1.4), o=(x - 0.3, y - 0.7, z - 18.9), mat=blade, rot=(45, 0, 0), piv=(x, y, z - 18.0))   # tip
    for k in range(3):                                                             # chain from the pommel
        b.cube((0.4, 0.4, 0.9), o=(x - 0.2, y - 0.6 - 0.5 * k, z + 2.4 + 0.8 * k), mat=SILVER)
    return b


@npc("xcution_ginjo")
def build():
    m = NpcModel("xcution_ginjo", scale=(0.97, 0.98, 0.97)).build_rig()
    sk = m.skin
    skin = Mat("#e8c8a6", light="#f6dcc0", dark="#c8a280", edge="#94704e")
    coat = cloth("#26252c", "#3e3c48", "#18171d", "#0a0a0e")
    under = cloth("#4a4a52", "#62626c", "#36363c", "#1e1e22")
    pants = cloth("#1e1d22", "#34323a", "#141317", "#08080a")
    fur = Mat("#b8b2a6", light="#dcd6ca", dark="#8e887c", edge="#5c574e", style="fur")
    H = Hair("#18161c", "#2e2c36", "#0e0c10", "#040306", sheen="#5a5a6e")
    paint_skin(sk, skin)
    paint_suit(sk, under, pants, skin, shoes="#141214", belt="#141214", cuff=coat.edge, open_neck=True)
    for arm in ("right_arm", "left_arm"):                 # the coat's sleeves on the skin
        sk.fill(arm, coat, "cloth", rows=(0, 9), top=True, seed="coatsleeve")
    paint_hair(sk, H.main, side=[6, 6, 5, 5, 4, 3, 3, 3], back=7, fringe=(3, 3, 2, 2, 3, 2, 3, 3))
    face_plane(m, FACE, PAL, skin, y0=6)
    ears(m, skin, y=26.4, z=0.3)
    # short spiky black hair: rough bangs over the brow, spikes raking up and back, a ragged nape
    hair_crown(m, H, front=31.0, side=27.2, back=25.6, top=33.0, dome=0.6, side_front=-2.2, temple=29.4,
               temple_z=1.0)
    hair_fringe(m, H, [(-3.4, 2.8, 1.5, -20, 0.6), (-1.8, 3.4, 1.6, -6, 0.7), (-0.2, 3.0, 1.5, 10, 0.6),
                       (1.4, 3.6, 1.6, 4, 0.7), (3.0, 2.8, 1.5, 18, 0.6)], front=31.0)
    for x, ln, rz in ((-3.2, 3.6, -30), (-1.2, 4.4, -8), (1.0, 4.4, 10), (3.0, 3.6, 28)):
        dx = ln * math.sin(math.radians(rz)) * 0.5
        hair_lock(m, (x, 32.6, -3.0), (x + dx, 32.6 + ln * 0.3, -3.0 + ln * 0.95), 2.0, 1.2, H.main, n=2, w1=0.4)
    for x, ln in ((-2.4, 3.4), (0.4, 3.8), (2.6, 3.2)):
        hair_lock(m, (x, 32.8, 1.6), (x * 1.3, 33.4, 1.6 + ln), 1.6, 1.1, H.shadow, n=2, w1=0.4)
    hair_sides(m, H, [(sg, z, 31.0, b, 1.5, 0.9, 0.8) for sg in (-1, 1) for z, b in ((-1.4, 27.6), (1.6, 26.8))])
    hair_back(m, H, 31.4, 25.4, n=6, width=9.4, jag=0.6, flare=0.8, dz=0.7, seed="ginjo")
    # clothes: dark grey shirt, black trousers and boots, the long open coat
    shirt(m, under, collar=False)
    trousers(m, pants)
    belt(m, Mat("#141214", style="smooth"), y0=13.4, y1=14.2, buckle="#9aa0a8")
    shoes(m, Mat("#1a1818", light="#34302e", dark="#100e0e", edge="#060505", style="smooth"), boot=1.4)
    long_coat(m, coat, name="coat", open_w=1.9, L=6.4, lapel=fur, cuff=coat.edge, side_x=(4.85, 5.4))
    # the fur collar: a thick roll round the back and sides of the neck, over the shoulders
    b = m["body"]
    box(b, (-5.2, 23.2, 4.0), (5.2, 26.4, 5.6), fur).decal("sides", d_tufts(fur))
    for sg in (-1, 1):
        a, c = sorted((sg * 4.0, sg * 5.6))
        box(b, (a, 22.8, -3.4), (c, 26.0, 5.6), fur).decal("sides", d_tufts(fur))
        a, c = sorted((sg * 1.7, sg * 4.2))
        box(b, (a, 22.4, -3.8), (c, 24.9, -2.9), fur)                         # rolled over the collarbones
    cross_pendant(m)
    fullbring_sword(m)

    def hook(mm, anims):
        return show_prop(anims, "sword", {"attack.strike": (0.0, None), "attack.cast": (0.0, None),
                                          "attack.special": (0.0, None), "misc.release": (0.35, None)})
    m.params.update(grip="none", special="spin", walk_len=1.1, stride=28, arm_swing=18, anim_hook=hook,
                    pose={"idle": {"head": (-3, 6, 0)}})
    return m
