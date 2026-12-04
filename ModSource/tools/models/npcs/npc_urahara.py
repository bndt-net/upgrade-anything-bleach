"""Kisuke Urahara, shopkeeper: shaggy blond hair falling over his eyes from under a green-and-white striped bucket
hat, grey eyes glinting in the brim's shadow, stubble and a lazy smirk; a dark green-black kosode and hakama
under a long-sleeved dark green haori with a white diamond pattern along the hem, wooden geta with tall teeth,
and his cane (Benihime sealed) in the right hand."""
from humanoid import (npc, NpcModel, Mat, paint_skin, paint_hair, paint_shihakusho, haori, mix_mat, d_stripes,
                      shihakusho, hair_cap, strands, face_plane, box)

# D = the brim's shadow, u = stubble
FACE = [
    "DDDDDDDDDDDDDDDD",
    "DDDDDDDDDDDDDDDD",
    "DDDDDDDDDDDDDDDD",
    "DDbbbDDDDDDbbbDD",
    "DDkkkkDDDDkkkkDD",
    "dd.wiq....qiw.dd",
    "dd............dd",
    "........d.......",
    ".......dd.......",
    ".........mm.....",
    "...u.mmmm...u...",
    "....u..u..u.....",
]


def d_diamonds(col="#eef0e8"):
    """White diamond pattern along the lower edge of a face."""
    def fn(fc):
        h = fc.h
        cy = h - 3
        for x in range(fc.w):
            k = x % 4
            if k == 1:
                fc.px(x, cy - 1, col)
                fc.px(x, cy + 1, col)
            elif k in (0, 2):
                fc.px(x, cy, col)
        for x in range(fc.w):
            fc.px(x, h - 1, "#16261a")
    return fn


@npc("urahara")
def build():
    m = NpcModel("urahara", scale=0.975).build_rig()
    sk = m.skin
    skin = Mat("#ecd0b4", light="#f8e2cc", dark="#ccac90", edge="#9a7a60")
    dark = Mat("#2a302c", light="#424a44", dark="#1c201d", edge="#0e100e", style="cloth")
    under = Mat("#4a524c", light="#646e66", dark="#343a36", edge="#1e221f", style="cloth")
    hair = Mat("#e8d28a", light="#f8e8b0", dark="#c4a85e", edge="#8a7236", style="hair")
    paint_skin(sk, skin)
    paint_shihakusho(sk, dark, under, skin, sash=dark, tabi="#ecd0b4", sandal="#8a6a46")
    paint_hair(sk, hair, side=[6, 6, 6, 5, 5, 4, 3, 3], back=7, fringe=(3, 3, 2, 3, 2, 3, 2, 3))
    face_plane(m, FACE, {"D": "#9a7e66", "b": "#a88a4a", "i": "#7c8478", "q": "#e8ecef", "m": "#8a5e4e",
                         "u": "#c2a284"}, skin, y0=4)
    shihakusho(m, dark, under, sash=dark, foot="geta", tabi="#e8e2d4", sole="#8a6a46")
    green = Mat("#2e5a3a", light="#467a52", dark="#1e4028", edge="#10261a", style="cloth")
    panels = haori(m, green, sleeves_kind="long", L=9.5, lapel=Mat("#1e3a26", style="cloth"))
    for p in panels:
        p.decal(("north", "south", "east", "west"), d_diamonds())
    # shaggy hair under the hat: sides and back, strands over the eyes
    hair_cap(m, hair, front=30.7, side=26.0, back=25.2, top=31.4)
    strands(m, hair, [(-3.3, 1.3, 27.4, -6), (-1.7, 1.1, 28.0), (0.4, 1.2, 27.2, 4), (2.1, 1.1, 28.2), (3.5, 1.2, 27.6, 8)],
            front=30.8)
    # bucket hat: striped crown and a drooping brim, on its own bone so he can tip it
    hat = m.bone("hat", "head", (0, 31.0, -1.0))
    crown = hat.cube((9.4, 3.6, 9.4), o=(-4.7, 31.2, -4.7), mat=Mat("#3a6a46", style="plain"))
    crown.decal("sides", d_stripes("#3a6a46", "#eef0e8", 2, True))
    crown.decal("up", d_stripes("#3a6a46", "#2e5a3a", 3, True))
    brim = Mat("#2e5a3a", light="#467a52", style="plain")
    hat.cube((11.8, 0.6, 11.8), o=(-5.9, 30.7, -6.1), mat=brim).decal(("up",), d_stripes("#3a6a46", "#eef0e8", 2, True))
    hat.cube((9.0, 0.5, 1.4), o=(-4.5, 30.3, -6.4), mat=brim)                        # front lip dips over the eyes
    # cane: dark wood with a curved handle, held upright in front of the right fist (clear of the sleeve)
    cw = Mat("#3a2a20", light="#5a4232", dark="#2a1c14", edge="#140c08", style="plain")
    st = m.bone("staff", "right_arm", (-6.0, 13.5, -4.0))
    st.cube((1.1, 15.0, 1.1), o=(-6.55, 0.0, -4.55), mat=cw)
    st.cube((1.1, 1.1, 3.0), o=(-6.55, 14.4, -4.55), mat=cw)
    st.cube((1.1, 2.0, 1.1), o=(-6.55, 13.5, -2.65), mat=cw)
    st.cube((1.3, 0.6, 1.3), o=(-6.65, 0.4, -4.65), mat=mix_mat("#b8bcc0", "smooth"))       # silver base ring
    m.params.update(grip="cane", walk_len=1.1, stride=26, pose={"idle": {"head": (-3, 0, 4), "body": (2, 0, 0)}})
    return m
