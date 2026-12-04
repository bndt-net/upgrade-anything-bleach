"""Rukongai merchant (our own design): a cheerful peasant trader from the outer districts. A wide conical straw hat
(kasa) on a chin cord, a round friendly face with happy closed-crescent eyes, rosy cheeks, a little moustache and a
big open smile; a patched brown kimono (sleeves tied up with a cord, patches in blue and ochre), a dark indigo
apron with a white mark, indigo leggings, straw sandals; on his back a wooden pack frame loaded with cloth-wrapped
bundles, a rolled straw mat and a little iron pot hanging from it."""
from humanoid import (npc, NpcModel, Mat, paint_skin, paint_hair, paint_shihakusho, kosode, obi, sleeves, face_plane,
                      box, d_rows, d_wrap, d_patch, mix_mat, feet, hair_cap, d_kanji, Hair, hair_sides, hair_back,
                      sideburns)
from sculpt import blob

FACE = [
    "................",
    "...bb......bb...",
    "................",
    "..kkkk....kkkk..",
    ".k....k..k....k.",
    "................",
    ".rr....dd....rr.",
    "...hhhh..hhhh...",
    ".....nnnnnn.....",
    "......tttt......",
]
PAL = {"b": "#3a2a1c", "r": "#e0907a", "h": "#3a2a1c", "n": "#6a2a24"}


@npc("rukongai_merchant")
def build():
    m = NpcModel("rukongai_merchant", scale=(0.96, 0.92, 0.96)).build_rig()
    sk = m.skin
    skin = Mat("#e4bc94", light="#f2d2b0", dark="#c49a74", edge="#8e6a4c")
    kimono = Mat("#7a5434", light="#98704c", dark="#5c3e24", edge="#362212", noise=0.03, style="cloth")
    under = Mat("#d8ccb4", light="#ece2ce", dark="#b4a88e", edge="#827660", style="cloth")
    indigo = Mat("#2e3a5e", light="#46547e", dark="#1e2842", edge="#0e1424", style="cloth")
    straw = Mat("#d4b064", light="#ecd088", dark="#aa8840", edge="#6e5424", style="straw")
    hair = Mat("#2e241c", light="#4a3c30", dark="#1e1812", edge="#0e0a08", style="hair")
    wood = Mat("#7a5a36", light="#9a7a50", dark="#5a4024", edge="#342410", style="wood")
    paint_skin(sk, skin)
    paint_shihakusho(sk, kimono, under, skin, sash=indigo, sleeves="short", hakama=indigo, tabi="#d8ccb4",
                     sandal="#b89050")
    paint_hair(sk, hair, side=[4, 4, 4, 3, 3, 2, 2, 2], back=5, fringe=(2, 1, 1, 1, 1, 1, 1, 2))
    face_plane(m, FACE, PAL, skin, y0=5)
    hair_cap(m, hair, front=31.0, side=27.6, back=25.8)
    # under the kasa only bushy tufts show: two sticking out over each ear, a short tuft at the nape
    H = Hair("#2e241c", "#4a3c30", "#1e1812", "#0e0a08")
    hair_sides(m, H, [(sg, z, 30.4, 27.6, 1.8, 1.6, 0.6, 0.6) for sg in (-1, 1) for z in (-0.4, 1.6)])
    sideburns(m, H, 26.8, 29.0, z0=-2.6, z1=-1.2, t=0.5)
    hair_back(m, H, 30.4, 26.0, n=4, width=7.6, jag=0.5, flare=1.6, dz=1.0, seed="merch")
    # patched kimono with sleeves tied up, an indigo sash, leggings
    kosode(m, kimono, under, v_top=2.0, v_meet=17.4)
    for c in m["body"].cubes:
        if getattr(c, "skin", None) is None and c.mat is kimono and c.s[1] > 4:
            c.decal("north", d_patch("#4a5a86", 0.1, 0.55, 0.3, 0.3, "#2a3456"))
            c.decal("south", d_patch("#b0904a", 0.55, 0.2, 0.35, 0.35, "#6e5424"))
    obi(m, indigo, knot="back", y0=14.2, y1=16.0)
    sl = sleeves(m, kimono, "short", bottom=18.0, cap_bottom=20.4)
    for c in sl:
        c.decal(("north", "south"), d_patch("#4a5a86", 0.2, 0.2, 0.4, 0.4, "#2a3456"))
    for side, sg in (("right", -1), ("left", 1)):
        arm = m[side + "_arm"]
        cx = sg * 6.0
        box(arm, (cx - 2.7, 18.6, -2.7), (cx + 2.7, 19.2, 2.7), straw)                 # tasuki cord
        leg = m[side + "_leg"]
        lx = sg * 2.0
        box(leg, (lx - 2.3, 1.6, -2.3), (lx + 2.3, 7.0, 2.3), indigo).decal("sides", d_wrap("#46547e", 3))
        box(leg, (lx - 2.5, 7.0, -2.5), (lx + 2.5, 12.0, 2.5), kimono)                  # kimono skirt over the thigh
        feet(m, side, "tabi", tabi="#d8ccb4", sole="#b89050", strap="#6e5424")
    # apron: an indigo panel on its own bone so it swings with the stride
    ap = m.bone("apron", "body", (0, 14.6, -3.3))
    box(ap, (-3.4, 5.4, -3.55), (3.4, 15.0, -3.15), indigo).decal("north", d_kanji(
        ["..#..", "#####", ".#.#.", "#...#"], col="#e8e4d8", y0=3))
    box(ap, (-3.6, 14.4, -3.6), (3.6, 15.2, -3.1), indigo)
    m.add_sway("apron", "skirt_left", gain=0.6)
    # kasa: a wide shallow cone in steps, a chin cord
    hat = m.bone("hat", "head", (0, 32.0, 0))
    for k, (r, y, h) in enumerate(((8.6, 31.4, 0.7), (6.8, 32.1, 0.9), (5.0, 33.0, 0.9), (3.2, 33.9, 0.8),
                                   (1.6, 34.7, 0.7))):
        c = hat.cube((2 * r, h, 2 * r), o=(-r, y, -r), mat=straw)
        c.decal("up", lambda fc: [fc.px(x, y_, "#aa8840") for y_ in range(fc.h) for x in range(fc.w)
                                  if (x + y_) % 3 == 0])
    hat.cube((0.6, 0.6, 0.6), o=(-0.3, 35.4, -0.3), mat=wood)
    for sg in (-1, 1):
        a, c = sorted((sg * 4.1, sg * 4.4))
        hat.cube((c - a, 6.6, 0.3), o=(a, 24.8, -2.6), mat=mix_mat("#5a4024"))
    # pack frame: two uprights, cross bars, shoulder straps, bundles, a rolled mat, a pot
    pf = m.bone("pack", "body", (0, 18.0, 3.0))
    for sg in (-1, 1):
        x = sg * 3.6
        pf.cube((1.0, 21.0, 1.0), o=(x - 0.5, 6.0, 3.4), mat=wood)
        a, c = sorted((sg * 2.2, sg * 3.4))
        pf.cube((c - a, 9.6, 0.5), o=(a, 15.0, -2.9), mat=wood)                         # straps over the chest
        pf.cube((c - a, 0.6, 6.2), o=(a, 24.0, -2.9), mat=wood)
    for y in (8.0, 15.0, 25.0):
        pf.cube((8.2, 0.9, 0.9), o=(-4.1, y, 3.45), mat=wood)
    cloth1 = Mat("#a8462e", light="#c8644a", dark="#7e2e1a", edge="#4a180c", style="cloth")
    cloth2 = Mat("#56784a", light="#729664", dark="#3c5632", edge="#1e2e18", style="cloth")
    b1 = pf.cube((7.4, 5.8, 4.6), o=(-3.7, 8.8, 4.4), mat=cloth1)
    b1.decal("sides", d_wrap("#e8d8b0", 5))
    b2 = pf.cube((6.4, 5.0, 4.0), o=(-3.2, 15.8, 4.4), mat=cloth2)
    b2.decal("sides", d_rows("#e8d8b0", [2]))
    pf.cube((9.6, 2.6, 2.6), o=(-4.8, 22.2, 4.6), mat=straw).decal(("east", "west"), d_wrap("#aa8840", 2))
    pot = m.bone("pot", "pack", (3.6, 8.0, 7.6))
    iron = Mat("#3a3a40", light="#56565e", dark="#26262a", edge="#101012", style="metal")
    for c in blob(pot, (3.6, 6.0, 8.6), (1.5, 1.2, 1.5), iron, layers=2, ring=2):
        pass
    pot.cube((0.3, 1.6, 0.3), o=(3.45, 7.0, 8.45), mat=iron)
    m.add_sway("pot", "hang")
    m.params.update(grip="none", walk_len=1.15, stride=24, arm_swing=18,
                    pose={"*": {"body": (5, 0, 0), "head": (-3, 0, 0)},
                          "idle": {"head": (-2, 6, 5), "right_arm": (-10, 0, 4), "left_arm": (-10, 0, -4)}})
    return m
