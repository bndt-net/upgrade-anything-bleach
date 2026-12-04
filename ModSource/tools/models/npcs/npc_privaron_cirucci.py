"""Cirucci Sanderwicci, Privaron Espada 105 (sealed): a small woman with dark purple hair in two long curling twin
tails tied high with black ribbons, a fringe cut straight, a spiked bone hairpin (her mask fragment) on the left of
the head, large lashed violet eyes with purple teardrop marks under them, dark lips; a short gothic white dress:
fitted bodice laced in black, a frilled standing collar, big puffed sleeves, black-edged cuffs, a two-tier flared
skirt with a black hem and white frill, black thigh-high stockings and heeled boots. Her whip-sword (Golondrina
sealed) hangs coiled at the right hip. She always hovers."""
from humanoid import (npc, NpcModel, Mat, paint_skin, paint_hair, mix_mat, spike, chain_bones, hang_panels,
                      hair_cap, strands, face_plane, box, d_rows, d_hollow_ring)

FACE = [
    "................",
    "..kkkkk..kkkkk..",
    ".kkwwqk..kqwwkk.",
    "..kwiik..kiiwk..",
    "...kkk....kkk...",
    "...p........p...",
    "...pp...d..pp...",
    "....p.......p...",
    "................",
    "......nnn.......",
    "................",
]
PAL = {"i": "#7a3aa8", "p": "#8a3ab8", "n": "#4a2240"}

SKIN = dict(base="#f2dccc", light="#fcece0", dark="#d8b8a6", edge="#a8887a")
HAIR = dict(base="#4a2a66", light="#6a4488", dark="#341c4a", edge="#1c0e2a")
WHITE = dict(base="#eeecf0", light="#fcfbfd", dark="#c8c4cc", edge="#948e9a")
BLACK = dict(base="#1e1a24", light="#36303e", dark="#121016", edge="#060508")


def mats():
    skin = Mat(SKIN["base"], light=SKIN["light"], dark=SKIN["dark"], edge=SKIN["edge"])
    hair = Mat(HAIR["base"], light=HAIR["light"], dark=HAIR["dark"], edge=HAIR["edge"], style="hair")
    white = Mat(WHITE["base"], light=WHITE["light"], dark=WHITE["dark"], edge=WHITE["edge"], style="cloth")
    black = Mat(BLACK["base"], light=BLACK["light"], dark=BLACK["dark"], edge=BLACK["edge"], style="cloth")
    bone = Mat("#efebe0", light="#ffffff", dark="#cdc6b6", edge="#958c7a", style="bone")
    return skin, hair, white, black, bone


def cirucci_skin(m, skin, hair, white, black):
    sk = m.skin
    paint_skin(sk, skin)
    sk.fill("body", white, "cloth", top=True, bottom=True, seed="dress")
    f = sk.cv("body", "north", 0)
    for y in range(0, 2):
        for x in range(2, 6):
            f.px(x, y, skin.base)
    for leg in ("right_leg", "left_leg"):
        sk.fill(leg, black, "knit", rows=(3, 11), top=False, bottom=True, seed="stock")
    for arm in ("right_arm", "left_arm"):
        sk.fill(arm, white, "cloth", rows=(0, 8), top=True, seed="slv")
    paint_hair(sk, hair, side=[7, 7, 7, 6, 5, 4, 4, 3], back=8, fringe=(3, 3, 3, 3, 3, 3, 3, 3))


def cirucci_head(m, skin, hair, black, bone, tails=True):
    face_plane(m, FACE, PAL, skin, y0=5)
    head = m["head"]
    hair_cap(m, hair, front=30.2, side=25.6, back=24.4, side_front=-3.4)
    strands(m, hair, [(-3.0, 2.0, 29.4), (-1.0, 2.0, 29.2), (1.0, 2.0, 29.2), (3.0, 2.0, 29.4)], front=30.4)
    # spiked bone hairpin (mask fragment) over the left temple: a bar and five spikes fanning up and back
    box(head, (2.8, 31.2, -3.6), (5.4, 32.4, 1.2), bone)
    for k, (z, rx, rz) in enumerate(((-3.0, -10, 50), (-1.6, 0, 40), (-0.2, 10, 30), (1.0, 22, 44), (-2.2, -18, 18))):
        spike(head, (4.6, 32.0, z), 2.4 + 0.4 * (k % 2), 0.8, rx, rz, bone, tip=(1.2, 0.4, bone))
    if not tails:
        return []
    # twin tails: tied high at the back of the head with black bows, hanging in curls
    out = []
    for side, sg in (("left", 1), ("right", -1)):
        x = sg * 4.6
        tb = chain_bones(m, "tail_" + side, "head", (x, 31.0, 2.6), 6.0, 3, kind="hang", rot=(-10, 0, -sg * 24))
        bow = m[tb[0]]
        box(bow, (x - 0.8, 30.2, 1.6), (x + 0.8, 31.8, 3.6), black)
        for e in (-1, 1):
            box(bow, (x - 0.5, 30.4 + e * 0.9 - 0.4, 0.6 + (e + 1) * 1.6), (x + 0.5, 31.6 + e * 0.9 - 0.4,
                                                                         1.6 + (e + 1) * 1.6), black)
        y = 30.6
        for i, b in enumerate(tb):
            w = 3.4 - 0.4 * i
            L = 6.8
            bb = m[b]
            # each curl is three offset blocks swinging out and back (a ringlet)
            for j in range(3):
                off = sg * (0.5 if j == 1 else -0.2) * (1 + 0.3 * i)
                zz = 2.4 + (0.6 if j == 1 else 0.0)
                bb.cube((w, L / 3 + 0.3, w), o=(x + off - w / 2, y - (j + 1) * L / 3, zz - w / 2), mat=hair)
            y -= L
        tipb = m[tb[-1]]
        tipb.cube((1.4, 1.6, 1.4), o=(x - 0.7 + sg * 0.6, y - 1.4, 2.0), mat=hair)
        out += tb
    return out


def dress(m, white, black, skin, flare=1.0, L=6.2):
    """Laced bodice, frilled standing collar, two-tier flared skirt (hanging panels) with black hem and frill."""
    body = m["body"]
    box(body, (-4.5, 15.0, -2.7), (4.5, 23.4, 2.7), white)
    lace = box(body, (-1.0, 15.2, -3.0), (1.0, 22.6, -2.7), black)
    lace.decal("north", lambda fc: [fc.px(x, y, "#e8e4ee") for y in range(fc.h) for x in range(fc.w)
                                    if (x + y) % 2 == 0 and y % 2 == 0])
    box(body, (-4.7, 14.4, -2.95), (4.7, 15.8, 2.95), black)                         # waistband
    box(body, (-0.8, 14.2, -3.4), (0.8, 16.0, -2.9), mix_mat("#7a3aa8", "smooth"))   # brooch
    # frilled collar: a ring standing up round the neck, spiked frill at the back
    box(body, (-2.6, 23.4, -2.6), (2.6, 25.2, -2.1), white).decal("north", d_rows(black.base, [0]))
    for sg in (-1, 1):
        a, c = sorted((sg * 2.6, sg * 3.1))
        box(body, (a, 23.4, -2.6), (c, 25.6, 2.8), white)
    box(body, (-3.1, 23.4, 2.8), (3.1, 26.4, 3.3), white).decal("south", d_rows(black.base, [0]))
    # skirt in two tiers: an upper shell on the hips, then the flared hanging panels
    box(body, (-5.0 * flare, 12.0, -3.2), (5.0 * flare, 15.0, 3.2), white)
    panels = hang_panels(m, white, "skirt", "body", top_y=12.4, L=L, back_z=(3.0, 3.6 * flare),
                         side_x=(5.2 * flare - 0.5, 5.2 * flare + 0.1), front_z=(-3.7 * flare, -3.1),
                         front_x=(0.0, 5.3 * flare))
    for p in panels:
        p.decal(("north", "south", "east", "west"), d_rows(black.base, [-2, -3]))
        p.decal(("north", "south", "east", "west"),
                lambda fc: [fc.clear(x, fc.h - 1) for x in range(fc.w) if x % 2 == 1])
    return panels


def puff_sleeves(m, white, black):
    for side, sg in (("right", -1), ("left", 1)):
        arm = m[side + "_arm"]
        cx = sg * 6.0
        box(arm, (cx - 2.9, 19.6, -2.9), (cx + 2.9, 24.4, 2.9), white)
        box(arm, (cx - 3.3, 20.6, -3.3), (cx + 3.3, 23.6, 3.3), white)
        box(arm, (cx - 2.6, 19.0, -2.6), (cx + 2.6, 19.8, 2.6), black)                # sleeve band
        cuff = box(arm, (cx - 2.5, 12.6, -2.5), (cx + 2.5, 14.4, 2.5), white)
        cuff.decal("sides", d_rows(black.base, [0, -1]))


def boots(m, black, heel=True):
    for side, sg in (("right", -1), ("left", 1)):
        leg = m[side + "_leg"]
        lx = sg * 2.0
        bm = Mat("#24202a", light="#3c3644", dark="#16141a", edge="#08070a", style="smooth")
        box(leg, (lx - 2.3, 0.6, -2.4), (lx + 2.3, 5.6, 2.3), bm).decal("sides", d_rows("#5a4a6a", [0]))
        box(leg, (lx - 1.9, 0.6, -3.6), (lx + 1.9, 2.0, -2.3), bm)                   # toe
        if heel:
            box(leg, (lx - 1.0, 0.0, 1.0), (lx + 1.0, 0.6, 2.2), bm)                 # heel
            box(leg, (lx - 1.8, 0.0, -3.5), (lx + 1.8, 0.6, -1.0), bm)
        box(leg, (lx - 2.4, 9.0, -2.4), (lx + 2.4, 9.6, 2.4), Mat("#2e2834", style="knit"))   # stocking top


@npc("privaron_cirucci")
def build():
    m = NpcModel("privaron_cirucci", scale=0.86).build_rig()
    skin, hair, white, black, bone = mats()
    cirucci_skin(m, skin, hair, white, black)
    cirucci_head(m, skin, hair, black, bone)
    dress(m, white, black, skin)
    puff_sleeves(m, white, black)
    boots(m, black)
    # Golondrina sealed: a coiled whip-blade on a ring at the right hip
    w = m.bone("whip", "body", (-5.0, 14.0, 0.0))
    steel = Mat("#c8ced6", light="#f2f6fa", dark="#8c949e", edge="#545c66", style="metal")
    for k in range(3):
        ring = w.cube((0.6, 3.6 - 0.6 * k, 3.6 - 0.6 * k), c=(-5.3 - 0.35 * k, 12.6, 0.4), mat=steel)
        ring.decal(("east", "west"), d_hollow_ring())
    w.cube((0.8, 2.4, 0.8), o=(-5.6, 14.0, -0.2), mat=mix_mat("#4a2a66", "smooth"))
    m.params.update(grip="none", special="flurry", family="espada", walk_len=0.9, stride=24, arm_swing=18,
                    pose={"idle": {"head": (2, -8, -4), "body": (0, 6, 0), "right_arm": (0, 0, 10)},
                          "fly": {"right_leg": (10, 0, 0), "left_leg": (-6, 0, 0)}})
    return m
