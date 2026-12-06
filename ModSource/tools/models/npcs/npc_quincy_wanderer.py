"""A wandering Quincy (our own, not a canon character): neat dark hair with a side parting, calm blue eyes; the white
Quincy uniform: a closed tunic with a tall stand collar and blue trim down the front, a long white coat to the ankles
lined in blue with the five-pointed Quincy cross on its back, white trousers, white boots with a blue band, and a
silver Quincy Cross pendant at the chest. His reishi bow forms in the left hand when he fights (bone `bow`, scale 0
at rest, shown in attack.cast and attack.special); attack.cast is his own clip, a draw and loose, with a glowing
arrow (bone `arrow`) that exists only between the draw and the loose."""
from humanoid import (npc, NpcModel, Mat, paint_skin, paint_hair, face_plane, box, d_rows, d_cols, sleeves, Hair,
                      hair_crown, hair_fringe, hair_sides, hair_back, ears, put)
from anims2 import track
from sculpt import oseg
from struct_kit import (check_face, cloth, paint_suit, shirt, trousers, shoes, long_coat, show_prop, replace_clip,
                        d_star5, d_glow_fill)

FACE = check_face([
    "................",
    "..bbbb....bbbb..",
    "..kkkkk..kkkkk..",
    "..kwiiq..qiiwk..",
    "................",
    "........d.......",
    ".......dd.......",
    "................",
    "......mmmm......",
    "................",
])
PAL = {"b": "#1e2230", "i": "#3a78c8", "m": "#9a6656"}
BLUE = Mat("#2a5ab0", light="#4a7ed8", dark="#1c3e80", edge="#0e2050", style="smooth")
REISHI = Mat("#a8ecff", light="#ffffff", dark="#5cc8f0", edge="#2a8cc8", style="smooth")


def reishi_bow(m):
    """Bow of blue spirit light in the left fist: an arc across the fist (the limbs curve back toward him), tips
    flared like wings, a straight string. Built so it stands upright when the arm points at the target."""
    b = m.bone("bow", "left_arm", (6.0, 12.6, 0.0))
    pts = []
    n = 8
    for i in range(n + 1):
        t = i / n
        pts.append((6.0, 12.3 + 3.4 * (2 * t - 1) ** 2, -7.6 + 15.2 * t))
    for i in range(n):
        c = oseg(b, pts[i], pts[i + 1], 0.5, 1.1 if 2 <= i <= 5 else 0.8, REISHI, overlap=0.3)
        c.decal("all", d_glow_fill(REISHI.base if i % 2 else REISHI.light))
    for sg in (-1, 1):                                                     # flared wing tips
        tip = pts[0] if sg < 0 else pts[-1]
        c = oseg(b, tip, (6.0, tip[1] + 2.0, tip[2] + sg * 1.6), 0.4, 0.7, REISHI)
        c.decal("all", d_glow_fill(REISHI.light))
    s = oseg(b, (6.0, 15.5, -7.4), (6.0, 15.5, 7.4), 0.2, 0.2, REISHI)      # the string
    s.decal("all", d_glow_fill("#e8fbff"))
    g = b.cube((1.0, 1.6, 1.6), c=(6.0, 12.6, 0.0), mat=REISHI)             # grip
    g.decal("all", d_glow_fill(REISHI.dark))
    a = m.bone("arrow", "left_arm", (6.0, 12.6, 0.0))
    ar = a.cube((0.3, 13.0, 0.3), o=(5.85, 2.4, -0.15), mat=REISHI)
    ar.decal("all", d_glow_fill("#e8fbff"))
    hd = a.cube((0.8, 1.4, 0.8), o=(5.6, 1.2, -0.4), mat=REISHI)
    hd.decal("all", d_glow_fill(REISHI.light))


def quincy_cross(m):
    """The silver Quincy Cross pendant: a five-pointed star on a short chain over the tunic."""
    b = m["body"]
    silver = Mat("#d4d8de", light="#ffffff", dark="#9aa0a8", edge="#5a6068", style="metal")
    for k in range(3):
        box(b, (-0.2, 21.8 - k * 0.8, -2.85), (0.2, 22.5 - k * 0.8, -2.65), silver)
    st = box(b, (-1.0, 17.8, -3.0), (1.0, 19.8, -2.7), silver, dens=4.0)
    st.decal("north", d_star5("#2a5ab0"))


def archer_cast(m, anims):
    """attack.cast: raise the bow arm at the target, draw to the cheek, loose at 0.42 s, recover."""
    L = 0.8
    Z = (0, 0, 0)
    arml = track([(0, Z), (0.2, (-86, -12, 0), "out"), (0.6, (-88, -12, 0)), (L, Z)])
    armr = track([(0, Z), (0.2, (-92, -30, 0), "out"), (0.4, (-84, -58, 6)), (0.44, (-70, -80, 14), "out"),
                  (0.6, (-66, -78, 12)), (L, Z)])
    bod = track([(0, Z), (0.2, (0, 28, 0)), (0.6, (0, 30, 0)), (L, Z)])
    hd = track([(0, Z), (0.2, (-2, -26, 0)), (0.6, (-2, -28, 0)), (L, Z)])
    rec = track([(0, Z), (0.42, Z), (0.46, (0, 0, 0.8), "out"), (0.6, (0, 0, 0.6)), (L, Z)])

    def fn(t):
        d = {}
        put(d, "left_arm", rot=arml(t))
        put(d, "right_arm", rot=armr(t))
        put(d, "body", rot=bod(t))
        put(d, "head", rot=hd(t))
        put(d, "root", pos=rec(t))
        k = min(1.0, t / 0.2) * (1.0 if t < 0.6 else max(0.0, (L - t) / 0.2))
        put(d, "left_leg", rot=(-14 * k, 0, -4 * k))
        put(d, "right_leg", rot=(12 * k, 0, 4 * k))
        return d
    return replace_clip(m, anims, "attack.cast", "cast", L, False, fn)


@npc("quincy_wanderer")
def build():
    m = NpcModel("quincy_wanderer", scale=0.95).build_rig()
    sk = m.skin
    skin = Mat("#f0d6bc", light="#fbe8d4", dark="#d2b498", edge="#a08066")
    white = cloth("#eeeeec", "#fcfcfb", "#cbcdd2", "#9396a0")
    H = Hair("#262836", "#3e4256", "#181a24", "#0a0b10", sheen="#6a74a0")
    paint_skin(sk, skin)
    paint_suit(sk, white, white, skin, shoes="#e8e8e6", tie=None, belt="#2a5ab0", cuff=BLUE.base)
    f = sk.cv("body", "north", 0, white)
    for y in range(0, 9):
        f.px(4, y, BLUE.base)
    paint_hair(sk, H.main, side=[5, 5, 5, 4, 4, 3, 3, 3], back=7, fringe=(2, 2, 3, 3, 2, 2, 1, 1))
    face_plane(m, FACE, PAL, skin, y0=6)
    ears(m, skin, y=26.4, z=0.3)
    # neat dark hair, parted on his left, the fringe swept to his right
    hair_crown(m, H, front=31.1, side=27.4, back=25.8, top=32.9, dome=0.5, side_front=-2.2, part=2.0, temple=29.4,
               temple_z=1.0)
    hair_fringe(m, H, [(1.6, 2.4, 1.6, -40, 0.4), (0.2, 3.2, 1.7, -32, 0.45), (-1.4, 3.6, 1.7, -22, 0.5),
                       (-3.0, 3.4, 1.6, -10, 0.5)], front=31.2)
    hair_sides(m, H, [(-1, -1.6, 31.0, 27.4, 1.6, 0.6, 0.4), (1, -1.0, 31.0, 28.2, 1.5, 0.3, 0.3),
                      (-1, 1.6, 31.0, 26.8, 1.6, 0.5, 0.4), (1, 1.8, 31.0, 27.2, 1.6, 0.4, 0.4)])
    hair_back(m, H, 31.2, 25.8, n=5, width=9.2, jag=0.3, flare=0.3, dz=0.3, seed="quincy")
    # the uniform: closed tunic with blue trim, stand collar, white trousers and boots
    tun = shirt(m, white, collar=False)
    tun.decal("north", d_cols(BLUE.base, [4]))
    trousers(m, white, crease=False)
    shoes(m, Mat("#eceef0", light="#ffffff", dark="#c4c8d0", edge="#8c909a", style="smooth"), boot=3.0, toe_cap=BLUE)
    for side, sg in (("right", -1), ("left", 1)):
        box(m[side + "_leg"], (sg * 2.0 - 2.45, 4.5, -2.6), (sg * 2.0 + 2.45, 5.2, 2.5), BLUE)       # boot band
    long_coat(m, white, name="coat", open_w=1.4, L=10.2, lapel=Mat("#dfe2e8", light="#fbfbfd", dark="#babec8",
                                                                       edge="#8a8e98", style="cloth"),
              trim=BLUE.base, cuff=BLUE.base, side_x=(4.85, 5.4), sleeves_kind=None)
    sleeves(m, white, "fitted", bottom=13.2, cuff=BLUE.base)
    b = m["body"]
    # tall stand collar round the neck, blue-edged
    box(b, (-4.6, 23.6, 4.05), (4.6, 26.8, 4.6), white).decal("sides", d_rows(BLUE.base, [0]))
    for sg in (-1, 1):
        a, c = sorted((sg * 4.05, sg * 4.6))
        box(b, (a, 23.6, -2.4), (c, 26.6, 4.6), white).decal("sides", d_rows(BLUE.base, [0]))
        a, c = sorted((sg * 0.6, sg * 4.6))
        box(b, (a, 23.6, -3.1), (c, 25.4, -2.6), white).decal("north", d_rows(BLUE.base, [0]))
    # the Quincy cross on the back of the coat, blue on white
    box(b,(-3.2, 16.5, 3.0), (3.2, 22.5, 3.15), white, dens=3.0).decal("south", d_star5(BLUE.base))
    quincy_cross(m)
    reishi_bow(m)

    def hook(mm, anims):
        anims = archer_cast(mm, anims)
        anims = show_prop(anims, "bow", {"attack.cast": (0.0, None), "attack.special": (0.0, None)})
        return show_prop(anims, "arrow", {"attack.cast": (0.16, 0.43)}, fade=0.04)
    m.params.update(grip="none", special="spin", walk_len=1.05, stride=28, arm_swing=20, anim_hook=hook)
    return m
