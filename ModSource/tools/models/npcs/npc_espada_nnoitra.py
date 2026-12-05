"""Nnoitra Gilga, Quinta Espada (sealed): very tall and thin (height scale 1.2, width 0.9), long straight black hair
to the shoulders, a raised eyepatch over the left eye (his Hollow hole is under it), one narrow sinister eye and a
huge toothy grin; a long white jacket closed down the front with tails to the knees, a collar rising into a
spoon-shaped hood behind the head, white hakama, dark shoes, and Santa Teresa sealed: a huge double-crescent axe on
a pole with a chain at the butt."""
from humanoid import (npc, NpcModel, Mat, paint_skin, paint_hair, paint_uniform, eyepatch, mix_mat, d_hollow_ring,
                      arrancar_uniform, face_plane, box, Hair, hair_crown, hair_fringe, hair_sides, hair_back,
                      hair_long, d_rows)

FACE = [
    "..bb.....kkkkkk.",
    "....bbkkpppppppk",
    "..kkkk..kppppppk",
    "..wiiw...ppppppk",
    "..........pppp..",
    ".......d........",
    ".mmmmmmmmmmmmmm.",
    ".mttttttttttttm.",
    "..mtntntntntm...",
    "...mmmmmmmmm....",
]


def nnoitra_skin(m, hood=False):
    sk = m.skin
    skin = Mat("#e4c8ac", light="#f4dcc4", dark="#c2a486", edge="#8c705a")
    white = Mat("#e8e8e6", light="#fafafa", dark="#c4c6c8", edge="#90949a", style="cloth")
    trim = Mat("#202026", light="#3a3a44", dark="#141418", edge="#08080a", style="cloth")
    H = Hair("#1c1b22", "#34333e", "#100f14", "#050407", sheen="#4a4e60")
    hair = H.main
    paint_skin(sk, skin)
    paint_uniform(sk, white, trim, skin, long_jacket=True)
    eyepatch(sk, "left")
    paint_hair(sk, hair, side=[8, 8, 8, 7, 6, 5, 4, 3], back=8, fringe=(2, 2, 1, 1, 1, 1, 2, 2))
    face_plane(m, FACE, {"b": "#100f14", "i": "#6a5a7a", "p": "#141418", "m": "#5a2a2a"}, skin, y0=6)
    head = m["head"]
    patch = Mat("#18181c", light="#2a2a30", dark="#101014", edge="#060608", style="smooth")
    box(head, (0.5, 26.7, -4.65), (3.6, 28.8, -4.15), patch)
    arrancar_uniform(m, white, trim, front="closed", collar=1.4 if hood else 2.0, skirt=7.0)
    nnoitra_hair(m, H)
    tongue(m)
    return skin, white


GLYPH_5 = ["###", "#..", "##.", "..#", "##."]       # his Espada number, tattooed on the tongue


def tongue(m):
    """His long tongue with the 5 on it. It rests wholly inside the head (so it never shows in idle, walk or any
    other clip that does not move it); the attack clips slide it out of the mouth (npcs/attacks.py). The pivot is at
    its root, at the back, so a clip can slide it forward by its length and droop it from the lips."""
    t = m.bone("tongue", "head", (0.0, 25.05, 4.1))
    flesh = Mat("#b84a5a", light="#d8707e", dark="#8a2e3e", edge="#5a1824", style="smooth")

    def five(fc):
        if fc.face != "up":
            return
        for r, row in enumerate(GLYPH_5):
            for c, ch in enumerate(row):
                if ch == "#":
                    fc.px(c, fc.h - 7 + r, "#16141a")
    t.cube((3.0, 0.5, 8.0), o=(-1.5, 24.8, -3.9), mat=flesh).decal("up", five)
    return t


def nnoitra_hair(m, H):
    """Very long, lank, straight black hair: flat to the skull, parted on his right, a heavy curtain hanging over
    the left (eyepatch) side of the face, thin straight locks down the sides and a long fall far down the back
    (on two hanging bones)."""
    hair_crown(m, H, front=31.2, side=24.2, back=24.0, top=32.9, dome=0.3, side_front=-3.2, part=-1.6)
    # the curtain over his left eye region: long flat locks from the parting falling past the cheek
    hair_fringe(m, H, [(1.0, 4.2, 1.6, 8, 0.45), (2.4, 5.6, 1.6, 4, 0.45), (3.8, 6.4, 1.4, 2, 0.4),
                       (-0.6, 2.0, 1.2, -10), (-2.4, 1.8, 1.3, -14)], front=31.2)
    hair_sides(m, H, [(sg, z, 31.0, b, 1.9, 0.3, 0.8, 0, "shadow" if k % 2 else "main") for sg in (-1, 1)
                      for k, (z, b) in enumerate(((-3.0, 23.6), (-1.0, 23.2), (1.0, 23.4), (3.0, 23.0)))])
    hair_back(m, H, 31.6, 24.0, n=7, width=9.8, jag=0.2, flare=0.1, dz=0.3)
    hair_long(m, H, "hair_back", 24.6, [(6.0, 9.6), (6.5, 9.0)], n=7, z=4.75, jag=0.8, flare=0.3)


def crescent_axe(m, parent="right_arm", name="weapon", hand=(-6.0, 13.5, -3.6), length=30.0):
    """Santa Teresa sealed: a pole held upright in front of the fist, two crescent blades back to back at the top."""
    x, y, z = hand
    w = m.bone(name, parent, hand)
    steel = Mat("#c8ced4", light="#f4f8fa", dark="#8e969e", edge="#565e66", style="smooth")
    gold = Mat("#d8b040", light="#f6dc84", dark="#a07c1c", edge="#64480a", style="smooth")
    pole = Mat("#2a2a30", light="#44444e", dark="#1a1a1e", edge="#0c0c0e", style="smooth")
    top = y + length - 12
    # the butt end stops above the ground (the chain rings below it used to sink 3.5 px into the floor)
    w.cube((1.0, length - 4.0, 1.0), o=(x - 0.5, y - 8.5, z - 0.5), mat=pole)
    w.cube((1.6, 1.6, 1.6), o=(x - 0.8, top - 0.8, z - 0.8), mat=gold)
    for sg in (-1, 1):
        bx = x + sg * 3.2
        w.cube((1.2, 5.0, 0.6), o=(bx - 0.6, top - 2.5, z - 0.3), mat=steel)
        w.cube((1.2, 4.2, 0.6), o=(bx - 0.6, top + 2.2, z - 0.3), mat=steel, rot=(0, 0, sg * 38), piv=(bx, top + 2.4, z))
        w.cube((1.2, 4.2, 0.6), o=(bx - 0.6, top - 6.6, z - 0.3), mat=steel, rot=(0, 0, -sg * 38), piv=(bx, top - 2.4, z))
        w.cube((2.6, 1.0, 0.6), o=(x + (0.4 if sg > 0 else -3.0), top - 0.5, z - 0.3), mat=steel)
    for i in range(3):
        c = w.cube((0.4, 1.4, 1.0), o=(x - 0.2, y - 10.0 - 1.2 * i, z - 0.5), mat=gold)
        c.decal(("east", "west"), d_hollow_ring())
    return w


def spoon_hood(m):
    """His signature collar: it rises from the back of the jacket into a huge spoon-shaped bowl behind the head,
    taller than the head, wider than the shoulders at the top, concave toward the head, with a raised rim."""
    hood = m.bone("hood", "body", (0, 24, 3.6))
    hm = Mat("#ececea", light="#fcfcfc", dark="#c6c8ca", edge="#8e9298", style="cloth")
    inner = Mat("#cfd0d2", light="#e2e3e4", dark="#a8aaae", edge="#7a7e84", style="cloth")
    # the stem: rises from the collar at the nape, behind the hair
    box(hood, (-2.6, 20.6, 5.6), (2.6, 26.4, 7.8), hm)
    # the bowl: an oval of thick horizontal strips (widest near the top). Each strip is cupped: the middle sits
    # furthest back, the outer parts curve forward, and a rim stands forward round the edge - so from the side
    # it is a real bowl 2-3 px thick, not a sheet.
    rows = [(26.0, 4.2), (28.0, 5.4), (30.0, 6.3), (32.0, 6.9), (34.0, 7.2), (36.0, 7.0), (38.0, 6.2),
            (39.6, 4.6), (40.8, 2.4)]
    for i in range(len(rows) - 1):
        (y0, w0), (y1, w1) = rows[i], rows[i + 1]
        w = (w0 + w1) / 2
        cup = 1.4 * (1 - abs((y0 + y1) / 2 - 33.0) / 8.0)        # the bowl is deepest in the middle
        zb = 7.0 + cup
        box(hood, (-w * 0.45, y0, zb), (w * 0.45, y1 + 0.05, zb + 2.4), hm)                 # centre, furthest back
        box(hood, (-w * 0.45, y0, zb - 0.45), (w * 0.45, y1 + 0.05, zb), inner)              # inside face
        for sg in (-1, 1):
            a, c = sorted((sg * w * 0.42, sg * w * 0.8))
            box(hood, (a, y0, zb - 0.8), (c, y1 + 0.05, zb + 1.8), hm)                       # curving forward
            box(hood, (a, y0, zb - 1.2), (c, y1 + 0.05, zb - 0.8), inner)
            a, c = sorted((sg * w * 0.78, sg * w))
            box(hood, (a, y0, zb - 2.6), (c, y1 + 0.05, zb + 1.0), hm)                       # the rim
    box(hood, (-2.6, 40.2, 5.6), (2.6, 41.4, 9.0), hm)              # rim across the top


@npc("espada_nnoitra")
def build():
    m = NpcModel("espada_nnoitra", scale=(0.9, 1.2, 0.9)).build_rig()
    skin, white = nnoitra_skin(m, hood=True)
    spoon_hood(m)
    crescent_axe(m)
    m.params.update(grip="polearm", special="spin", family="espada", walk_len=1.15, stride=30,
                    pose={"*": {"body": (5, 0, 0), "head": (-6, 0, 0)}})
    return m
