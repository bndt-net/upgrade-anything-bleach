"""Kon: the mod soul as his lion plush: the same player-shaped body and proportions as mod_soul, but all soft
orange-tan plush (a darker brown mane ring) with a cream belly patch and cream
paw pads, stitched seams, a shaggy brown lion mane collar standing round the neck, two round ears on the head,
a short tufted tail; the plush face - big round black eyes with a white glint, a cream muzzle, a brown nose and a
wide open grin with a red tongue."""
from humanoid import (npc, NpcModel, Mat, paint_skin, face_plane, box, chain_bones, mix_mat)
from sculpt import blob

KON = Mat("#e0a256", light="#f4c27e", dark="#bc7e38", edge="#8a5622", noise=0.012, style="cloth")
MANE = Mat("#7c4a24", light="#9c6638", dark="#5c3416", edge="#3a200a", noise=0.02, style="cloth")
CREAM = Mat("#fff6d0", light="#fffbe8", dark="#ecdcaa", edge="#c0a870", style="skin")
SEAM = "#8a5a26"

FACE = [
    "................",
    "................",
    "...KKK....KKK...",
    "..KwKKK..KwKKK..",
    "..KKKKK..KKKKK..",
    "...KKK....KKK...",
    ".....cccccc.....",
    "....ccc##ccc....",
    "...nccccccccn...",
    "....nnnnnnnn....",
    ".....rrrrrr.....",
]
PAL = {"K": "#141014", "w": "#ffffff", "c": "#fff6d0", "#": "#8a4a2a", "n": "#6a1a1a", "r": "#c03a3a"}


def stitch(fc):
    """Plush seam: a dashed line down the middle of the face."""
    x = fc.w // 2
    for y in range(0, fc.h, 2):
        fc.px(x, y, SEAM)


@npc("mod_soul_kon")
def build():
    m = NpcModel("mod_soul_kon", scale=0.92).build_rig()
    sk = m.skin
    paint_skin(sk, KON)
    for part in ("body", "right_arm", "left_arm", "right_leg", "left_leg", "head"):
        sk.fill(part, KON, "cloth", top=True, bottom=True, seed="plush")
    f = sk.cv("body", "north", 0)
    for y in range(3, 11):                                         # cream belly patch, seam down the middle
        for x in range(2, 6):
            f.px(x, y, CREAM.base if (x, y) not in ((2, 3), (5, 3), (2, 10), (5, 10)) else KON.base)
    for y in range(0, 12, 2):
        f.px(4, y, SEAM)
    face_plane(m, FACE, PAL, KON, y0=5)
    body = m["body"]
    # plush belly as a raised cushion with its seam
    box(body, (-2.6, 14.2, -2.6), (2.6, 21.0, -2.0), CREAM).decal("north", stitch)
    # mane collar: a shaggy ring round the neck under the chin, flaring up behind the head
    def tuft(fc):
        for x in range(1, fc.w, 3):
            for y in range(fc.h):
                fc.px(x, y, MANE.dark if (y + x) % 4 else MANE.edge)
    box(body, (-5.2, 21.8, -4.9), (5.2, 24.6, -2.4), MANE).decal(("north", "up"), tuft)
    box(body, (-5.2, 21.4, 2.4), (5.2, 24.6, 4.9), MANE).decal("south", tuft)
    for sg in (-1, 1):
        a, c = sorted((sg * 4.0, sg * 5.6))
        box(body, (a, 21.6, -4.9), (c, 24.8, 4.9), MANE).decal(("east", "west"), tuft)
        a, c = sorted((sg * 4.4, sg * 5.4))
        box(body, (a, 24.6, -0.6), (c, 28.4, 4.6), MANE).decal(("east", "west"), tuft)
    box(body, (-4.8, 24.6, 4.3), (4.8, 29.6, 5.3), MANE).decal("south", tuft)
    for x in (-3.0, -1.0, 1.0, 3.0):                                  # tufts hanging at the back
        box(body, (x - 0.8, 19.6, 4.0), (x + 0.8, 21.6, 4.7), MANE)
    for x in (-3.4, -1.2, 1.2, 3.4):                                  # tufts hanging over the chest
        box(body, (x - 0.8, 20.6, -4.7), (x + 0.8, 21.9, -4.1), MANE)
    head = m["head"]
    # round ears high on the sides, with darker inner discs; a little mane fringe on the crown
    for sg in (-1, 1):
        ex = sg * 3.6
        for c in blob(head, (ex, 33.0, 0.2), (1.6, 1.6, 0.9), MANE, layers=2, ring=2):
            pass
        box(head, (ex - 0.8, 32.4, -0.8), (ex + 0.8, 33.8, -0.6), mix_mat("#5c3416", "fur"))
    box(head, (-2.6, 32.0, -3.0), (2.6, 33.0, 2.6), MANE)
    # muzzle bump and paw pads
    box(head, (-0.9, 25.9, -4.75), (0.9, 26.7, -4.25), mix_mat("#8a4a2a", "smooth"))       # nose button
    for side, sg in (("right", -1), ("left", 1)):
        arm = m[side + "_arm"]
        cx = sg * 6.0
        box(arm, (cx - 2.3, 11.6, -2.3), (cx + 2.3, 13.8, 2.3), CREAM)
        box(arm, (cx - 2.2, 18.0, -2.2), (cx + 2.2, 18.5, 2.2), mix_mat(SEAM))         # arm seam
        leg = m[side + "_leg"]
        lx = sg * 2.0
        box(leg, (lx - 2.3, 0.0, -3.0), (lx + 2.3, 1.8, 2.3), CREAM)                     # foot pads
        box(leg, (lx - 2.2, 6.0, -2.2), (lx + 2.2, 6.5, 2.2), mix_mat(SEAM))
    # tail with a tuft (sways)
    tb = chain_bones(m, "tail", "body", (0, 13.6, 2.2), 0, 2, kind="tail")
    z = 2.2
    for i, t in enumerate(tb):
        m.bones[t].pivot = (0, 13.6, z)
        m.bones[t].rot = (-30 if i == 0 else -20, 0, 0)
        m[t].cube((1.0, 1.0, 3.0), o=(-0.5, 13.1, z), mat=KON)
        z += 3.0
    for c in blob(m[tb[-1]], (0, 13.6, z + 0.6), (1.2, 1.2, 1.2), MANE, layers=2, ring=2):
        pass
    m.params.update(grip="none", special="flurry", walk_len=0.8, stride=34, arm_swing=34,
                    pose={"idle": {"head": (-6, -8, 10), "body": (-2, 6, 0), "right_arm": (0, 0, 14),
                                   "left_arm": (0, 0, -14)}})
    return m
