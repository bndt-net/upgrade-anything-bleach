"""Jidanbo Ikkanzaka, the giant gatekeeper of the White Road Gate: a wide, heavy player rig about 3.6 blocks tall,
a fez-like hat, a big round face with heavy brows, small eyes, a big raised nose, ruddy cheeks and sideburns
running into a short beard; a rough grey-brown gi (open chest, short wide sleeves, bare wrapped forearms) with a
rope belt, gi-coloured hakama, sandals, and two huge axes."""
from humanoid import (npc, NpcModel, Mat, paint_skin, paint_hair, paint_shihakusho, mix_mat, d_hem, d_stripes,
                      kosode, obi, hakama, sleeves, face_plane, box)

FACE = [
    "................",
    ".bbbbbb..bbbbbb.",
    ".bbbbbb..bbbbbb.",
    "..kkkk....kkkk..",
    "...wjw....wjw...",
    "......dlld......",
    ".rr..dllllld.rr.",
    ".....deeeed.....",
    "................",
    "...mmmmmmmmmm...",
    "..m..........m..",
]


@npc("jidanbo")
def build():
    m = NpcModel("jidanbo", scale=(1.95, 1.6, 1.7)).build_rig()
    sk = m.skin
    skin = Mat("#d8a47a", light="#ecc09a", dark="#b07c56", edge="#7c5232")
    gi = Mat("#5a5048", light="#776b60", dark="#40382f", edge="#26201a", noise=0.05, style="cloth")
    under = Mat("#d8cfba", light="#eee7d6", dark="#b2a890", edge="#857c66", style="cloth")
    rope = Mat("#c8a464", light="#e4c486", dark="#9c7c40", edge="#6c5226", style="straw")
    hair = Mat("#24201c", light="#3e3630", dark="#16120f", edge="#0a0807", style="hair")
    paint_skin(sk, skin)
    paint_shihakusho(sk, gi, under, skin, sash=rope, sleeves="short", hakama=gi, tabi="#c9b896",
                     sandal="#7a5a32", open_chest=1)
    # sideburns that run into a short beard around the jaw
    paint_hair(sk, hair, side=[6, 6, 5, 4, 7, 8, 8, 7], back=7, fringe=(1, 1, 0, 0, 0, 0, 1, 1))
    f = sk.cv("head", "north", 0, hair)
    for x, y in ((0, 5), (0, 6), (0, 7), (1, 7), (6, 7), (7, 5), (7, 6), (7, 7), (2, 7), (5, 7)):
        f.px(x, y, hair.base if (x + y) % 2 else hair.dark)
    face_plane(m, FACE, {"b": "#16120f", "j": "#2a1c12", "r": "#cc8a6a", "m": "#5a2e22"}, skin, y0=5)
    head = m["head"]
    box(head, (-0.9, 26.6, -5.0), (0.9, 28.4, -4.1), skin)                           # big nose
    box(head, (-4.6, 24.0, -3.0), (-4.1, 27.6, 3.0), hair)                          # sideburns
    box(head, (4.1, 24.0, -3.0), (4.6, 27.6, 3.0), hair)
    # gi: open chest, short wide sleeves; rope belt with a big knot; hakama; wrist wraps
    kosode(m, gi, under, v_top=3.0, v_meet=15.4)
    obi(m, rope, knot="front_right", tails=3.2)
    hakama(m, gi, tabi="#c9b896", sole="#7a5a32")
    sleeves(m, gi, "short", lining=gi)
    for side, sg in (("right", -1), ("left", 1)):
        box(m[side + "_arm"], (sg * 6.0 - 2.35, 14.6, -2.35), (sg * 6.0 + 2.35, 16.4, 2.35), under)
    # ---- fez-like hat with a band and a short top tassel
    hatm = Mat("#7a2a24", light="#9c3e34", dark="#5a1c18", edge="#38100c", style="cloth")
    hat = m.bone("hat", "head", (0, 32, 0))
    crown = hat.cube((7.0, 4.0, 7.0), bc=(0, 31.6, 0.2), mat=hatm)
    crown.decal("sides", d_hem("#2a1a16", 1))
    hat.cube((1.0, 1.2, 1.0), bc=(0, 35.6, 0.2), mat=Mat("#20181a", style="hair"))
    # ---- two huge axes, one in each hand: haft forward from the fist, blade hanging below its far end
    wood = Mat("#6a4a2c", light="#8a6640", dark="#4a321c", edge="#2c1c0e", style="plain")
    steel = Mat("#9aa2aa", light="#d8dee4", dark="#6c747c", edge="#40464c", style="smooth")
    for side, sg in (("right", -1), ("left", 1)):
        hx = sg * 6.0
        b = m.bone("axe_" + side, side + "_arm", (hx, 13.5, 0.0), rot=(-8, 0, 0))
        b.cube((1.2, 1.2, 17.0), o=(hx - 0.6, 12.9, -14.5), mat=wood).decal("sides", d_stripes("#4a321c", "#6a4a2c", 3, True))
        blade = b.cube((0.8, 7.0, 5.0), o=(hx - 0.4, 7.4, -15.0), mat=steel)

        def edge(fc):
            if fc.face in ("east", "west"):
                for y in range(fc.h):
                    fc.px(0 if fc.face == "west" else fc.w - 1, y, "#f0f4f8")
                for y in (2, 3, 4):                 # a curved notch in the back of the blade
                    fc.clear(fc.w - 1 if fc.face == "west" else 0, y)
        blade.decal("all", edge)
        b.cube((1.6, 2.0, 1.6), o=(hx - 0.8, 12.3, -14.0), mat=steel)          # socket
        b.cube((1.4, 1.4, 1.0), o=(hx - 0.7, 12.8, 2.5), mat=steel)            # butt cap
    m.params.update(grip="dual", heavy=True, special="smash", walk_len=1.5, stride=22, arm_swing=14)
    return m
