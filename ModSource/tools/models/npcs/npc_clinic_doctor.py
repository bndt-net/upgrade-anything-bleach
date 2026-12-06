"""The town doctor of the abandoned clinic (our own, not a canon character): a tired, kind man in middle age, his
brown hair combed back and greying at the temples, a neat moustache, round wire glasses; a white lab coat to the
knees worn open (hip pockets, a pen in the breast pocket) over a pale blue shirt and a maroon tie, grey trousers,
brown shoes; a stethoscope round his neck and a clipboard in his left hand."""
from humanoid import (npc, NpcModel, Mat, paint_skin, paint_hair, face_plane, box, d_rows, d_hollow_ring, Hair,
                      hair_crown, hair_lock, hair_sides, hair_back, ears)
from struct_kit import check_face, cloth, paint_suit, shirt, tie, trousers, shoes, belt, long_coat

FACE = check_face([
    "..bbbb....bbbb..",
    "................",
    "................",
    "..ewij....jiwe..",
    "................",
    ".......dd.......",
    "................",
    "................",
    "......mmmm......",
    "................",
])
PAL = {"b": "#8a8278", "i": "#4a5a6a", "j": "#2a323c", "h": "#5a4a3e", "m": "#8a5a4e", "e": "#c49e82"}
WIRE = Mat("#8a8c90", light="#d0d2d6", dark="#5a5c60", edge="#2e3034", style="metal")
SILVER = Mat("#c8ccd2", light="#f2f4f8", dark="#8a9098", edge="#4e545c", style="metal")


def glasses(m):
    head = m["head"]
    for sg in (-1, 1):
        a, c = sorted((sg * 0.6, sg * 3.5))
        r = box(head, (a, 26.5, -4.5), (c, 28.5, -4.36), WIRE, dens=2.0)
        r.decal(("north", "south"), d_hollow_ring())
        a, c = sorted((sg * 3.5, sg * 4.12))
        box(head, (a, 27.9, -4.5), (c, 28.15, -4.36), WIRE)                     # hinge
        a, c = sorted((sg * 4.02, sg * 4.14))
        box(head, (a, 27.9, -4.4), (c, 28.15, 0.4), WIRE)                       # temple arm to the ear
    box(head, (-0.6, 27.9, -4.5), (0.6, 28.15, -4.36), WIRE)                     # bridge


def stethoscope(m):
    """Round the neck over the coat collar, both ends hanging down the front of the coat; ear tips on his right,
    the chest piece on his left."""
    b = m["body"]
    tube = Mat("#2a2a30", light="#44444c", dark="#1a1a1e", edge="#0a0a0c", style="smooth")
    box(b, (-4.75, 25.4, 4.6), (4.75, 25.9, 5.1), tube)                          # behind the neck
    for sg in (-1, 1):
        a, c = sorted((sg * 4.6, sg * 5.1))
        box(b, (a, 25.4, -3.4), (c, 25.9, 5.1), tube)                            # over the shoulders
        a, c = sorted((sg * 2.9, sg * 5.1))
        box(b, (a, 25.4, -3.9), (c, 25.9, -3.4), tube)                           # round to the front
    box(b, (-3.4, 19.4, -3.9), (-2.9, 25.6, -3.45), tube)                        # his right side: to the ear tips
    box(b, (-3.6, 18.6, -4.0), (-2.7, 19.5, -3.4), SILVER)
    box(b, (2.9, 16.6, -3.9), (3.4, 25.6, -3.45), tube)                          # his left side: to the chest piece
    box(b, (2.3, 15.0, -4.1), (4.0, 16.7, -3.5), SILVER).decal("north", lambda fc: [fc.px(fc.w // 2, fc.h // 2,
                                                                                         "#5a6068")])


def clipboard(m):
    """A clipboard held by its top edge at his left side, the paper facing out."""
    b = m.bone("clipboard", "left_arm", (6.0, 13.0, 0.0), rot=(-6, 0, 0))
    board = Mat("#8a6440", light="#a87e54", dark="#6a4a2c", edge="#3e2a16", style="wood")
    b.cube((0.35, 5.6, 4.0), o=(8.05, 8.4, -2.0), mat=board)
    paper = b.cube((0.12, 4.8, 3.4), o=(8.4, 8.7, -1.7), mat=Mat("#f2f0ea", style="plain"), dens=2.0)
    paper.decal("west", lambda fc: [fc.px(x, y, "#9aa4b4") for y in range(3, fc.h - 1, 2)
                                    for x in range(1, fc.w - 1 - (y % 3))])
    b.cube((0.5, 0.8, 1.8), o=(8.1, 13.4, -0.9), mat=SILVER)                     # the clip


@npc("clinic_doctor")
def build():
    m = NpcModel("clinic_doctor", scale=0.95).build_rig()
    sk = m.skin
    skin = Mat("#ecceb0", light="#f8e0c8", dark="#cca88a", edge="#9a7a5e")
    white = cloth("#f0f0ee", "#fdfdfc", "#cdd0d4", "#959aa2")
    blue = cloth("#a8c2de", "#c8dcf0", "#84a0c0", "#566e8c")
    tiem = cloth("#6e2430", "#8e3442", "#4e1820", "#2a0a10", style="smooth")
    grey = cloth("#5a5a62", "#74747c", "#44444a", "#26262a")
    H = Hair("#5e4c3e", "#7a6656", "#463830", "#241c16", sheen="#a8988a")
    G = Hair("#a8a29a", "#c8c2ba", "#86807a", "#5a5650", matte=True)
    paint_skin(sk, skin)
    paint_suit(sk, blue, grey, skin, shoes="#4a3424", tie=tiem, belt="#2a1e16", cuff=white.base)
    for arm in ("right_arm", "left_arm"):                  # the coat's sleeves on the skin
        sk.fill(arm, white, "cloth", rows=(0, 9), top=True, seed="coatsleeve")
    paint_hair(sk, H.main, side=[4, 4, 4, 3, 3, 2, 2, 2], back=6, fringe=(1, 1, 1, 0, 0, 1, 1, 1))
    face_plane(m, FACE, PAL, skin, y0=6)
    ears(m, skin, y=26.4, z=0.3)
    # hair combed straight back from a slightly high hairline, grey at the temples
    hair_crown(m, H, front=31.4, side=27.6, back=25.8, top=32.8, dome=0.5, side_front=-1.6, temple=29.6,
               temple_z=0.8)
    for x in (-3.2, -1.6, 0.0, 1.6, 3.2):
        hair_lock(m, (x, 32.2, -4.6), (x * 1.05, 33.0, 0.2), 1.8, 0.7, H.main if x else H.hi, n=2, w1=1.4)
    hair_sides(m, G, [(sg, z, 29.8, 27.4, 1.4, 0.08, 0.2) for sg in (-1, 1) for z in (-0.8, 1.2)])
    box(m["head"], (-1.9, 25.5, -4.5), (1.9, 26.1, -4.22), H.shadow).decal("north", d_rows(H.main.edge, [-1]))   # moustache
    hair_back(m, H, 31.6, 25.8, n=5, width=9.2, jag=0.2, flare=0.2, dz=0.3, seed="doc", tips=False)
    glasses(m)
    # shirt and tie, grey trousers, brown shoes, the white coat
    shirt(m, blue)
    tie(m, tiem, tip_y=15.0)
    trousers(m, grey)
    belt(m, Mat("#2a1e16", style="smooth"), y0=13.6, y1=14.4)
    shoes(m, Mat("#5a3e2a", light="#7a5638", dark="#3e2a1c", edge="#20140c", style="smooth"))
    long_coat(m, white, name="coat", open_w=2.0, L=6.8, cuff=white.dark, pockets="#a4a8b0", side_x=(4.85, 5.4))
    b = m["body"]
    box(b, (2.6, 20.4, -3.15), (4.4, 20.6, -3.05), Mat("#a4a8b0", style="plain"))       # breast pocket edge
    box(b, (3.0, 20.0, -3.35), (3.4, 22.0, -3.05), Mat("#2a4a9a", style="smooth"))      # pen
    box(b, (2.95, 21.6, -3.45), (3.45, 22.1, -3.3), SILVER)
    stethoscope(m)
    clipboard(m)
    m.params.update(grip="none", special="spin", walk_len=1.2, stride=24, arm_swing=14,
                    pose={"*": {"body": (3, 0, 0), "head": (2, 0, 0)}})
    return m
