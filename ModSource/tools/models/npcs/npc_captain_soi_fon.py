"""Captain Soi Fon (2nd Division): small and quick, sharp grey eyes under thin high brows. Sleeveless black
Onmitsukido-style shihakusho with bare shoulders and long black arm guards, a yellow sash tied in a bow at the
back, slim hakama, a short sleeveless white haori with the 2nd Division number, a short blue-black cut (blunt fringe,
ears showing), two long white-wrapped braids over the shoulders
ending in gold rings, Suzumebachi sealed across the small of the back."""
from humanoid import (npc, NpcModel, Mat, paint_skin, paint_hair, paint_shihakusho, haori, chain_bones, d_wrap,
                      d_hollow_ring, mix_mat, shihakusho, face_plane, box, d_rows, Hair, hair_crown, hair_fringe,
                      hair_sides, hair_back, ears, sideburns)

FACE = [
    "..bb........bb..",
    "....bb....bb....",
    "..kkkkk..kkkkk..",
    "..kwiiw..wiiwk..",
    "...k........k...",
    "................",
    "........d.......",
    "................",
    "......rrr.......",
    "................",
]


def raikoben(m):
    """Bankai Jakuho Raikoben: the huge gold missile launcher that encases her right arm, a black-banded armoured
    tube from behind the shoulder to past the fist, a wide muzzle at the hand end, fins at the back and a chain from
    the tube down to the wrist band. It is a prop: scale 0 in every clip except attack.special2, where it forms on
    the arm during the wind-up and fades after the recoil (npcs/attacks.py, PROPS)."""
    r = m.bone("raikoben", "right_arm", (-5.0, 22.0, 0.0))
    gold = Mat("#e2b23c", light="#fbe39a", dark="#a8781a", edge="#6a4808", style="metal")
    dark = Mat("#202024", light="#3a3a42", dark="#141418", edge="#060608", style="metal")
    r.cube((6.8, 22.0, 6.8), o=(-10.4, 5.0, -3.4), mat=gold).decal("sides", d_rows("#202024", [3, 4, 12, 13]))
    muzzle = r.cube((8.0, 3.0, 8.0), o=(-11.0, 2.0, -4.0), mat=gold)
    muzzle.decal("sides", d_rows("#202024", [0]))
    muzzle.decal("down", d_bore("#0c0c10"))
    r.cube((5.6, 2.2, 5.6), o=(-9.8, 27.0, -2.8), mat=dark)                       # rear cap behind the shoulder
    r.cube((2.4, 1.0, 2.4), o=(-8.2, 29.2, -1.2), mat=gold)
    r.cube((2.0, 6.0, 0.8), o=(-12.4, 19.0, -0.4), mat=dark)                       # fins: outer side and back
    r.cube((0.8, 6.0, 2.0), o=(-7.4, 19.0, 3.4), mat=dark)
    for k in range(4):                                                              # the chain to the wrist band
        r.cube((0.8, 1.2, 0.8), o=(-7.4, 9.0 - 1.3 * k, -4.4), mat=gold if k % 2 else dark)


def d_bore(col):
    """Decal: a dark bore in the middle of the muzzle face, a 2-texel gold rim left round it."""
    def fn(fc):
        for y in range(2, fc.h - 2):
            for x in range(2, fc.w - 2):
                fc.px(x, y, col)
    return fn


@npc("captain_soi_fon")
def build():
    m = NpcModel("captain_soi_fon", scale=0.85).build_rig()
    sk = m.skin
    skin = Mat("#f0d2b8", light="#fae6d4", dark="#d4b096", edge="#a88068")
    black = Mat("#24232a", light="#3c3b46", dark="#16151a", edge="#0a090e", style="cloth")
    white = Mat("#eae8e2", light="#fbfbf7", dark="#c6c4be", edge="#98968f", style="cloth")
    sash = Mat("#d8a83a", light="#f0c85a", dark="#a87c22", edge="#6c4e10", style="cloth")
    H = Hair("#1a2134", "#2f3c5e", "#0e1322", "#04060e", sheen="#5a6c9a")
    hair = H.main
    paint_skin(sk, skin)
    paint_shihakusho(sk, black, white, skin, sash=sash, sleeves="none")
    paint_hair(sk, hair, side=[6, 6, 6, 5, 4, 4, 3, 3], back=7, fringe=(3, 2, 2, 1, 1, 2, 2, 3))
    face_plane(m, FACE, {"b": "#121018", "i": "#6a6a7a", "r": "#c07a78"}, skin, y0=6)
    shihakusho(m, black, white, sash=sash, sleeves_kind="none", knot="back", slim=True)
    # long black arm guards from below the elbow to the knuckles, with a raised top band
    for side, sg in (("right", -1), ("left", 1)):
        arm = m[side + "_arm"]
        cx = sg * 6.0
        box(arm, (cx - 2.45, 13.0, -2.45), (cx + 2.45, 19.0, 2.45), black).decal("sides", d_rows(black.edge, [-1]))
        box(arm, (cx - 2.7, 18.4, -2.7), (cx + 2.7, 19.4, 2.7), black)
    haori(m, Mat("#ecebe6", light="#fbfbf8", dark="#c8c6c0", edge="#9a9892", style="cloth"), kanji=2,
          sleeves_kind="none", L=6.0)
    # short and tight to the head: a blunt fringe cut straight across above the brows, the sides cut short so the
    # ears show, a short nape
    hair_crown(m, H, front=31.0, side=27.4, back=26.6, top=32.6, dome=0.3, r=4.6, side_front=-2.8, temple=29.2,
               temple_z=1.2)
    fr = box(m["head"], (-4.75, 29.7, -5.0), (4.75, 31.4, -4.5), H.main)
    fr.decal(("north",), lambda fc: [fc.px(x, y, H.main.dark) for x in range(1, fc.w, 2) for y in range(fc.h)
                                     if (x // 2) % 2 == 0 and y < fc.h - 1])
    fr.decal(("north",), d_rows(H.main.edge, [-1]))
    ears(m, skin, y=26.6, z=0.4)
    sideburns(m, H, 27.6, 29.6, z0=-1.4, z1=-0.6, t=0.35, r=4.6)
    hair_back(m, H, 31.0, 26.4, n=6, width=9.2, jag=0.2, flare=0.2, dz=0.3)
    # two braids from the nape, wrapped in white cloth, ending in gold rings
    wrap = Mat("#eeeae2", light="#fcfaf6", dark="#c8c2b6", edge="#948c80", style="plain")
    gold = Mat("#e0b23a", light="#fbe08a", dark="#a87c1c", edge="#6a4a08", style="smooth")
    from sculpt import oseg
    for side, sg in (("left", 1), ("right", -1)):
        bones = chain_bones(m, "braid_" + side, "head", (sg * 4.5, 24.6, -3.6), 6.0, 2, kind="hang")
        b0, b1, b2 = m["head"], m[bones[0]], m[bones[1]]
        b0.cube((1.6, 1.4, 1.6), o=(sg * 3.0 - 0.8, 25.6, 3.6), mat=hair)             # hair knot at the nape
        oseg(b0, (sg * 3.0, 26.0, 3.6), (sg * 4.7, 25.0, 0.0), 1.2, 1.2, hair).decal("sides", d_wrap("#eeeae2", 3))
        oseg(b0, (sg * 4.7, 25.0, 0.4), (sg * 4.5, 24.4, -3.6), 1.2, 1.2, hair).decal("sides", d_wrap("#eeeae2", 3))
        b1.cube((1.3, 6.6, 1.3), o=(sg * 4.5 - 0.65, 18.4, -4.3), mat=hair).decal("sides", d_wrap("#eeeae2", 2))
        b2.cube((1.1, 5.6, 1.1), o=(sg * 4.5 - 0.55, 13.0, -4.2), mat=wrap).decal("sides", d_wrap("#b8b0a2", 3))
        ring = b2.cube((0.6, 2.6, 2.6), o=(sg * 4.5 - 0.3, 10.5, -5.0), mat=gold)
        ring.decal(("east", "west"), d_hollow_ring())
    # Suzumebachi sealed: across the lower back over the haori, hilt to her right, tied on with a rope
    sw = m.bone("wakizashi", "body", (0, 13.0, 4.4))
    sw.cube((9.0, 1.2, 1.0), o=(-3.0, 12.4, 3.9), mat=mix_mat("#1a1a20", "smooth"))
    sw.cube((0.5, 2.0, 2.0), o=(-3.5, 12.0, 3.4), mat=mix_mat("#b89040", "smooth"))
    sw.cube((3.0, 1.0, 1.0), o=(-6.5, 12.5, 3.9), mat=mix_mat("#e8c030", "smooth")).decal("sides", d_wrap("#a07c10", 2))
    sw.cube((0.4, 1.8, 1.4), o=(1.0, 12.1, 3.7), mat=mix_mat("#8a7a5a"))
    raikoben(m)
    m.params.update(grip="none", special="flurry", draw_from="back", walk_len=0.85, stride=30)
    return m
