"""Chispa, the child of the wandering exiles (our own design): a small masked Arrancar child about 1.3 blocks tall
with an oversized head (grown 1.3x about the neck). A cracked bone skull-cap mask covers the crown and brow, a
chunk broken off over the right eye, a little horn nub on top; huge round green-gold eyes under it, freckles and a
gap-toothed grin; scruffy sand-coloured hair poking out at the sides; an oversized ragged green robe: sleeves far
too long (they hang past the hands), the hem dragging round the ankles, a rope belt with a bone bead charm;
bare feet."""
from humanoid import (npc, NpcModel, Mat, paint_skin, paint_hair, kosode, sleeves, hang_panels, face_plane, box,
                      d_rows, d_rag, d_cracks, grow_head, feet, strands)

FACE = [
    "................",
    "................",
    "................",
    "..kkkk....kkkk..",
    ".kwwqik..kiqwwk.",
    ".kwiiik..kiiiwk.",
    "..kkkk....kkkk..",
    "..f..f.dd.f..f..",
    "................",
    ".....nttnttn....",
    "......nnnnn.....",
]
PAL = {"i": "#6aa83a", "f": "#c8906a", "n": "#5a2a2a"}


@npc("exile_chispa")
def build():
    m = NpcModel("exile_chispa", scale=(0.66, 0.6, 0.66)).build_rig()
    sk = m.skin
    skin = Mat("#e8c8a6", light="#f6dcc0", dark="#c8a684", edge="#987658")
    robe = Mat("#4e7a3a", light="#6a9a50", dark="#385a28", edge="#1e3414", noise=0.02, style="cloth")
    rope = Mat("#b89a60", light="#d8ba80", dark="#8a7040", edge="#5a4622", style="straw")
    hair = Mat("#c8a46a", light="#e4c48a", dark="#a07c46", edge="#6a5026", style="hair")
    bone = Mat("#efebe0", light="#ffffff", dark="#d6d0c2", edge="#958c7a", style="smooth")
    paint_skin(sk, skin)
    sk.fill("body", robe, "cloth", top=True, bottom=True, seed="robe")
    for arm in ("right_arm", "left_arm"):
        sk.fill(arm, robe, "cloth", top=True, bottom=True, seed="slv")
    for leg in ("right_leg", "left_leg"):
        sk.fill(leg, robe, "cloth", rows=(0, 8), top=True, seed="hem")
    paint_hair(sk, hair, side=[6, 6, 5, 5, 4, 4, 3, 3], back=7, fringe=(3, 3, 2, 2, 2, 2, 3, 3))
    face_plane(m, FACE, PAL, skin, y0=5)
    head = m["head"]
    # scruffy hair tufts out from under the mask
    for sg in (-1, 1):
        a, c = sorted((sg * 4.2, sg * 5.0))
        box(head, (a, 25.6, -2.0), (c, 29.4, 4.2), hair).decal("sides", d_rag(2, "chispa_hair%d" % sg))
    box(head, (-4.4, 24.6, 4.2), (4.4, 29.0, 5.0), hair).decal("sides", d_rag(2, "chispa_hairb"))
    strands(m, hair, [(-2.6, 1.0, 28.6, -20), (2.8, 1.2, 28.4, 22)], front=29.6)
    # the skull-cap mask: dome, brow band, cheek guards, a broken corner over the right eye, a horn nub
    cap = [box(head, (-4.7, 29.4, -4.7), (4.7, 33.0, 4.7), bone),
           box(head, (-4.0, 33.0, -4.0), (4.0, 33.8, 4.0), bone),
           box(head, (-0.6, 29.0, -5.25), (4.7, 30.4, -4.55), bone),
           box(head, (-4.7, 29.6, -5.25), (-2.6, 30.4, -4.55), bone)]
    for i, c in enumerate(cap):
        c.decal(("north", "west", "up"), d_cracks("#5e574a", "chispa%d" % i, 2))
    for sg in (-1, 1):
        a, c = sorted((sg * 4.6, sg * 5.2))
        box(head, (a, 26.8, -4.4), (c, 29.6, -1.6), bone)                          # cheek guards
    box(head, (-0.6, 33.6, -2.6), (0.6, 35.0, -1.2), bone)                         # horn nub
    box(head, (-0.4, 34.8, -2.4), (0.4, 35.6, -1.6), bone)
    # oversized robe: kosode shell, long ragged sleeves past the hands, the hem dragging at the ankles
    kosode(m, robe, None, v_top=1.6, v_meet=20.0, lapel=Mat("#3e6a2c", light="#5a8a42", dark="#2c4c1e",
                                                             edge="#18300e", style="cloth"))
    sl = sleeves(m, robe, "wide", bottom=9.0, cap_bottom=19.0, top=24.6, z=3.4, out=3.2, inn=3.0, drop_back=1.4)
    for c in sl:
        c.decal(("north", "south", "east", "west"), d_rag(2, "chispa_sleeve"))
    box(m["body"], (-4.8, 12.0, -3.1), (4.8, 15.0, 3.1), robe)
    panels = hang_panels(m, robe, "robe", "body", top_y=12.6, L=10.8, back_z=(2.9, 3.5), side_x=(4.9, 5.5),
                         front_z=(-3.8, -3.2), front_x=(0.0, 5.5), ragged=True)
    for p in panels:
        p.decal(("north", "south", "east", "west"), d_rows("#2c4c1e", [-4]))
    box(m["body"], (-5.0, 14.4, -3.5), (5.0, 15.6, 3.5), rope)                       # rope belt
    charm = m.bone("charm", "body", (2.4, 14.4, -3.6))
    charm.cube((0.4, 2.4, 0.4), o=(2.2, 12.2, -3.9), mat=rope)
    charm.cube((1.4, 1.4, 1.4), c=(2.4, 11.6, -3.8), mat=bone)
    m.add_sway("charm", "hang")
    for side in ("right", "left"):
        feet(m, side, "bare", tabi="#e8c8a6")
    grow_head(m, 1.32)
    m.params.update(grip="none", walk_len=0.7, stride=34, arm_swing=30,
                    pose={"idle": {"head": (4, 12, 6), "body": (3, 0, 0), "right_arm": (-14, 0, 8)}})
    return m
