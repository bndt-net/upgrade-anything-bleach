"""Gantenbainne, Resurreccion Dragra: the same head (afro, star visor, grin) with bone horn plates at the temples;
the jacket is gone - bare dark chest under armadillo armour: overlapping curved bands of bone-white plate over the
back and shoulders, banded plates down both arms, and each forearm ends in a huge dragon-headed gauntlet (brow
horns, glowing eyes, a toothed upper and lower jaw round the fist); plated hip guards over the hakama, armoured
shins, and a long segmented tail of shrinking plates (tail_1..5 sway)."""
from humanoid import (npc, NpcModel, Mat, paint_uniform, box, d_rows, spike, chain_bones, mix_mat,
                      hakama, obi)
from npc_privaron_gantenbainne import gant_head

PLATE = Mat("#e8e0cc", light="#fbf6e8", dark="#c2b69c", edge="#867a60", style="plate")
BAND = Mat("#b8643a", light="#d8824e", dark="#8a4426", edge="#552612", style="smooth")
TOOTH = Mat("#f6f2e6", light="#ffffff", dark="#d6cfbe", edge="#958d7c", style="bone")


def dragon_fist(m, side, sg):
    """A dragon head round the fist: snout block, brow ridge with horns, jaws with teeth, glowing eyes."""
    arm = m[side + "_arm"]
    cx = sg * 6.0
    box(arm, (cx - 3.2, 8.4, -3.6), (cx + 3.2, 13.6, 3.2), PLATE).decal("sides", d_rows(PLATE.edge, [0, -1]))
    box(arm, (cx - 2.6, 9.0, -6.4), (cx + 2.6, 12.2, -3.4), PLATE)                     # snout
    box(arm, (cx - 2.0, 9.4, -7.4), (cx + 2.0, 11.6, -6.2), PLATE)                     # muzzle tip
    box(arm, (cx - 3.4, 12.2, -4.6), (cx + 3.4, 13.8, -1.2), BAND)                     # brow ridge
    for e in (-1, 1):
        spike(arm, (cx + e * 2.4, 13.4, -2.2), 3.0, 1.1, 50, e * 20, TOOTH, tip=(1.6, 0.6, TOOTH))
        eye = box(arm, (cx + e * 1.4 - 0.5, 11.6, -6.6), (cx + e * 1.4 + 0.5, 12.4, -6.3),
                  Mat("#ffb22a", light="#ffe08a", style="smooth"))
        eye.decal("north", lambda fc: [fc.px(x, y, "#ffd24a", glow=True) for y in range(fc.h) for x in range(fc.w)])
    box(arm, (cx - 2.4, 7.4, -6.6), (cx + 2.4, 8.8, -3.2), PLATE)                      # lower jaw
    for k in range(4):                                                                  # teeth
        x = cx - 1.8 + 1.2 * k
        box(arm, (x - 0.3, 8.6, -7.0), (x + 0.3, 9.6, -6.6), TOOTH)
    for e in (-1, 1):                                                                   # nostrils
        box(arm, (cx + e * 0.9 - 0.3, 11.0, -7.6), (cx + e * 0.9 + 0.3, 11.4, -7.3), mix_mat("#2a1810"))


@npc("privaron_gantenbainne_released")
def build():
    m = NpcModel("privaron_gantenbainne_released", scale=(1.08, 1.04, 1.06)).build_rig()
    sk = m.skin
    white = Mat("#e8e8e6", light="#fafafa", dark="#c4c6c8", edge="#90949a", style="cloth")
    trim = Mat("#202026", light="#3a3a44", dark="#141418", edge="#08080a", style="cloth")
    skin, afro, bone = gant_head(m)
    paint_uniform(sk, white, trim, skin, open_jacket=True, sleeves="none")
    f = sk.cv("body", "north", 0)
    for y in range(0, 7):
        for x in range(1, 7):
            f.px(x, y, skin.base if (x, y) not in ((3, 2), (4, 2), (3, 4), (4, 4)) else skin.dark)
    head = m["head"]
    for sg in (-1, 1):                                                         # temple horn plates
        a, c = sorted((sg * 4.8, sg * 5.6))
        box(head, (a, 27.0, -3.0), (c, 30.4, 1.6), PLATE)
        spike(head, (sg * 5.2, 30.0, 0.6), 3.2, 1.2, -40, sg * 30, PLATE, tip=(1.8, 0.6, PLATE))
    body = m["body"]
    # chest: bare muscle with a plated collar; back: armadillo bands, each overlapping the one below
    for sg in (-1, 1):
        a, c = sorted((sg * 0.2, sg * 2.6))
        box(body, (a, 20.6, -2.55), (c, 23.2, -2.0), skin).decal("north", d_rows(skin.dark, [-1]))
    box(body, (-4.8, 23.0, -2.9), (4.8, 24.8, 2.9), PLATE)
    for i in range(6):
        y = 22.8 - 1.9 * i
        z = 3.0 + 0.6 * min(i, 5 - i)
        p = box(body, (-4.9 + 0.1 * i, y - 2.2, 1.0), (4.9 - 0.1 * i, y, z), PLATE)
        p.decal(("south", "east", "west"), d_rows(BAND.base, [-1]))
        for sg in (-1, 1):                                                         # band wraps the flank
            a, c = sorted((sg * 4.6, sg * 5.3))
            box(body, (a, y - 2.0, -1.2), (c, y, 1.2), PLATE)
    box(body, (-0.8, 12.8, 3.6), (0.8, 24.4, 4.6), BAND)                              # spine ridge
    for i in range(4):
        spike(body, (0, 22.0 - 2.6 * i, 4.2), 1.6, 1.0, -60, 0, TOOTH)
    obi(m, trim, y0=12.8, y1=14.6, knot=None)
    hakama(m, white, foot="shoe", tabi="#1c1c22", sole="#1c1c22", back_board=False)
    for side, sg in (("right", -1), ("left", 1)):
        arm = m[side + "_arm"]
        cx = sg * 6.0
        box(arm, (cx - 3.2, 21.4, -3.2), (cx + 3.2, 25.2, 3.2), PLATE).decal("sides", d_rows(BAND.base, [-1]))
        box(arm, (cx - 3.4, 19.4, -3.0), (cx + 3.4, 21.6, 3.0), PLATE).decal("sides", d_rows(BAND.base, [-1]))
        for y in (17.4, 15.6):
            box(arm, (cx - 2.8, y, -2.8), (cx + 2.8, y + 2.0, 2.8), PLATE).decal("sides", d_rows(BAND.base, [-1]))
        dragon_fist(m, side, sg)
        leg = m[side + "_leg"]
        lx = sg * 2.0
        hip = box(leg, (lx - 2.9, 8.0, -3.2), (lx + 2.9, 12.2, 3.0), PLATE)
        hip.decal("sides", d_rows(BAND.base, [-1]))
        box(leg, (lx - 2.7, 1.2, -3.4), (lx + 2.7, 5.6, 2.8), PLATE).decal("sides", d_rows(BAND.base, [0]))
        box(leg, (lx - 1.6, 5.0, -3.8), (lx + 1.6, 7.0, -3.0), PLATE)                  # knee cap
    # segmented tail of shrinking plates
    tb = chain_bones(m, "tail", "body", (0, 13.0, 3.4), 0, 5, kind="tail")
    z = 3.4
    for i, t in enumerate(tb):
        L = 4.2 - 0.4 * i
        w = 4.2 - 0.6 * i
        y = 13.0 - 0.9 * i
        m.bones[t].pivot = (0, y, z)
        m.bones[t].rot = (-22 if i == 0 else 7, 0, 0)
        m[t].cube((w, w * 0.75, L), o=(-w / 2, y - w * 0.35, z), mat=PLATE).decal(("up", "east", "west"),
                                                                                   d_rows(BAND.base, [0]))
        m[t].cube((w * 0.5, 0.8, L * 0.7), o=(-w * 0.25, y + w * 0.4, z + 0.3), mat=BAND)
        z += L
    spike(m[tb[-1]], (0, 13.0 - 0.9 * 4, z), 3.0, 1.4, -95, 0, TOOTH)
    m.params.update(grip="none", special="smash", family="espada", walk_len=1.25, stride=24, arm_swing=16,
                    heavy=True, pose={"*": {"body": (6, 0, 0), "head": (-6, 0, 0), "right_arm": (-10, 0, 8),
                                            "left_arm": (-10, 0, -8)}})
    return m
