"""Pinto, the leader of the wandering exiles (our own design): a spotted giant 3.2 blocks tall. A huge round body
(a stepped egg of yellow hide covered in brown polka dots, a pale belly patch with a small Hollow hole in the
navel), thick short arms with big round mitt hands, tiny stubby legs with round feet. His face is a tiki-like bone
mask over the whole head: a tall carved plank with a heavy brow, round deep-set eyes with gold pupils, a broad flat
nose, a wide rectangular grin full of square teeth, red-brown carved lines, and a fan crest of five carved plumes
on top. A bone-bead necklace, a woven strap across the belly with a gourd and a pouch."""
from humanoid import (npc, NpcModel, Mat, paint_skin, box, d_rows, d_cols, mix_mat, d_polka, shift_limb, strip)
from sculpt import blob

HIDE = Mat("#e8c24a", light="#f8dc78", dark="#c49a2a", edge="#8a6612", style="skin")
BELLY = Mat("#f4e4b0", light="#fff4d0", dark="#d8c48a", edge="#a08c58", style="skin")
DOT = "#9c5a1e"
BONE = Mat("#eee8d8", light="#fffcf0", dark="#cfc6b0", edge="#958a70", style="smooth")
PAINT = "#8a2e1e"


def dots_on_skin(sk, parts, seed):
    """Polka dots straight onto the painted player skin (2x2 texels), placed by hash."""
    for part in parts:
        d_polka(DOT, 4, seed + part)(sk.band(part, 0))


@npc("exile_pinto")
def build():
    m = NpcModel("exile_pinto", scale=(1.9, 1.5, 1.8)).build_rig()
    sk = m.skin
    paint_skin(sk, HIDE)
    dots_on_skin(sk, ("body", "right_arm", "left_arm", "right_leg", "left_leg", "head"), "pinto")
    sk.clear("head", 1)
    body = m["body"]
    # ---- the round body: an egg of hide with a pale belly patch and a navel hole
    for c in blob(body, (0, 16.4, -1.0), (6.6, 8.6, 6.2), HIDE, layers=6, ring=3):
        c.decal("all", d_polka(DOT, 4, "pinto_body"))
    for c in blob(body, (0, 14.6, -5.0), (4.2, 6.0, 2.4), BELLY, layers=4, ring=2):
        pass
    navel = box(body, (-0.9, 12.6, -7.7), (0.9, 14.4, -7.2), mix_mat("#140c10"))
    for (a, b) in (((-1.4, 14.4), (1.4, 15.0)), ((-1.4, 12.0), (1.4, 12.6))):
        box(body, (a[0], a[1], -7.8), (b[0], b[1], -7.2), BELLY)
    for sg in (-1, 1):
        a, c = sorted((sg * 0.9, sg * 1.4))
        box(body, (a, 12.6, -7.8), (c, 14.4, -7.2), BELLY)
    # shoulders blend the arms into the body
    for sg in (-1, 1):
        for c in blob(body, (sg * 6.0, 21.8, -0.4), (2.8, 2.6, 3.0), HIDE, layers=3, ring=2):
            c.decal("all", d_polka(DOT, 4, "pinto_sh%d" % sg))
    # ---- arms: thick, short, round mitts
    for side, sg in (("right", -1), ("left", 1)):
        arm = m[side + "_arm"]
        cx = sg * 6.4
        box(arm, (cx - 2.4, 14.0, -2.4), (cx + 2.4, 21.0, 2.4), HIDE).decal("sides", d_polka(DOT, 4, "pa" + side))
        for c in blob(arm, (cx, 11.4, -0.6), (2.8, 2.6, 2.8), HIDE, layers=3, ring=3):
            c.decal("all", d_polka(DOT, 4, "mitt" + side))
        box(arm, (cx - 0.8 * sg - 0.7, 11.0, -3.6), (cx - 0.8 * sg + 0.7, 12.6, -2.6), HIDE)     # thumb
        box(arm, (cx - 2.6, 15.6, -2.6), (cx + 2.6, 16.4, 2.6), BONE).decal("sides", d_cols(PAINT, [1, 3]))
        leg = m[side + "_leg"]
        lx = sg * 2.0
        for c in blob(leg, (lx, 1.2, -1.0), (2.4, 1.4, 3.0), HIDE, layers=2, ring=3):
            c.decal("all", d_polka(DOT, 4, "foot" + side))
        for k in (-1, 0, 1):                                                        # toes
            box(leg, (lx + k * 1.2 - 0.45, 0.0, -4.4), (lx + k * 1.2 + 0.45, 0.9, -3.6), BELLY)
    # ---- necklace of bone beads
    for k in range(9):
        x = -4.4 + 1.1 * k
        z = -5.6 - 0.9 * (1 - ((k - 4) / 4.0) ** 2)
        y = 23.0 - 1.4 * (1 - ((k - 4) / 4.0) ** 2)
        box(body, (x - 0.5, y - 0.5, z - 0.5), (x + 0.5, y + 0.5, z + 0.5), BONE)
    box(body, (-0.7, 19.8, -7.4), (0.7, 21.0, -6.6), mix_mat("#3a7ab8", "smooth"))  # blue charm stone
    # ---- woven strap across the belly, a gourd and a pouch on it
    strap = Mat("#7a5a34", light="#9a7a4c", dark="#5a4024", edge="#342410", style="straw")
    strip(body, (-5.0, 23.2), (5.4, 10.6), 1.4, -7.9, -7.3, strap)
    strip(body, (-5.0, 23.2), (5.4, 10.6), 1.4, 5.3, 5.9, strap)
    gourd = Mat("#c88a3a", light="#e4aa5a", dark="#9a6420", edge="#5e3a0c", style="smooth")
    for c in blob(body, (6.8, 10.4, -4.2), (1.6, 2.0, 1.6), gourd, layers=3, ring=2):
        pass
    box(body, (6.4, 12.2, -4.6), (7.2, 13.2, -3.8), strap)
    box(body, (-7.6, 9.4, -3.4), (-5.4, 11.8, 0.0), strap).decal("sides", d_rows("#342410", [0]))
    # ---- tiki mask: carved plank over the whole face, plume crest on top
    head = m["head"]
    box(head, (-4.8, 23.4, -5.2), (4.8, 33.0, -4.2), BONE).decal("north", d_rows(PAINT, [0, 2]))
    box(head, (-5.0, 29.0, -6.2), (5.0, 30.6, -5.0), BONE).decal("north", d_rows(PAINT, [-1]))   # brow
    for sg in (-1, 1):
        x = sg * 2.3
        e = box(head, (x - 1.4, 26.6, -5.5), (x + 1.4, 29.0, -5.1), mix_mat("#1a1210"))           # eye pit
        box(head, (x - 0.5, 27.3, -5.65), (x + 0.5, 28.3, -5.45), Mat("#ffc83a", light="#ffe890",
                                                                       style="smooth")).decal(
            "north", lambda fc: [fc.px(i, j, "#ffd84a", glow=True) for j in range(fc.h) for i in range(fc.w)])
        a, c = sorted((sg * 4.8, sg * 5.6))
        box(head, (a, 24.0, -4.8), (c, 32.0, 3.0), BONE).decal("sides", d_rows(PAINT, [2, 5]))    # side boards
        box(head, (x - 1.8, 25.4, -5.6), (x + 1.8, 26.0, -5.1), BONE).decal("north", d_rows(PAINT, [0]))  # cheek
    box(head, (-1.0, 25.4, -6.4), (1.0, 28.8, -5.1), BONE)                                       # nose
    box(head, (-1.4, 25.2, -6.6), (1.4, 26.0, -5.2), BONE)
    box(head, (-3.8, 23.4, -5.6), (3.8, 25.2, -5.0), mix_mat("#2a1214"))                          # mouth
    for k in range(7):
        x = -3.3 + 1.1 * k
        box(head, (x - 0.45, 24.4, -5.9), (x + 0.45, 25.3, -5.5), BONE)                         # upper teeth
        if k % 2 == 0:
            box(head, (x - 0.45, 23.3, -5.9), (x + 0.45, 24.2, -5.5), BONE)                     # lower teeth
    box(head, (-4.6, 22.8, -6.0), (4.6, 23.4, -4.6), BONE).decal("north", d_rows(PAINT, [0]))    # chin board
    for k, (x, h, rz) in enumerate(((-3.2, 3.0, -26), (-1.6, 4.2, -12), (0.0, 5.0, 0), (1.6, 4.2, 12),
                                    (3.2, 3.0, 26))):
        c = head.cube((1.4, h, 0.8), o=(x - 0.7, 32.6, -4.9), mat=BONE, rot=(0, 0, rz), piv=(x, 32.6, -4.5))
        c.decal("north", d_rows(PAINT if k % 2 == 0 else "#3a6a9a", [0, 1]))
    box(head, (-4.4, 32.0, -4.4), (4.4, 33.6, 4.4), HIDE).decal("sides", d_polka(DOT, 4, "pinto_crown"))
    for side, sg in (("right", -1), ("left", 1)):                     # set the arms out round the body
        shift_limb(m, side + "_arm", dx=sg * 2.0)
    m.params.update(grip="none", heavy=True, walk_len=1.6, stride=20, arm_swing=12,
                    pose={"idle": {"body": (-3, 0, 0), "head": (2, 0, 0), "right_arm": (0, 0, 12),
                                   "left_arm": (0, 0, -12)},
                          "walk": {"right_arm": (0, 0, 12), "left_arm": (0, 0, -12)}})
    return m
