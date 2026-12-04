"""The expedition survivor (our own design): the last Soul Reaper of a lost camp in Hueco Mundo. A torn, sand-
stained shihakusho (the black faded to a dusty grey-brown, sand caked along the hems): the right sleeve ripped off
at the shoulder and that arm bandaged from the shoulder to the wrist (a stain on the upper arm), the left sleeve
ragged, the hakama hems in tatters; a sand-coloured scarf wound round the neck with a tail hanging down the back;
messy dark hair with a dirty headband; a tired, hollow-cheeked face with dark rings under the eyes and stubble.
A battered water gourd and his sheathed katana at the hip."""
from humanoid import (npc, NpcModel, Mat, paint_skin, paint_hair, paint_shihakusho, kosode, obi, hakama, sleeves,
                      face_plane, box, d_rows, d_rag, d_wrap, chain_bones, scabbard, mix_mat, Hair, hair_crown, hair_fringe, hair_sides,
                      hair_back, hair_tail, hair_spikes, ears)
from sculpt import blob

FACE = [
    "................",
    "..bbbb....bbbb..",
    "..kkkk....kkkk..",
    "..wiiw....wiiw..",
    "..eeee....eeee..",
    ".......dd.......",
    ".d....d..d.....d",
    ".du..........ud.",
    "..u.u.mmmm.u.u..",
    "...u.u.u.u.u.u..",
]
PAL = {"b": "#2a2018", "i": "#4a3a2a", "e": "#9a7460", "u": "#b08a6a", "m": "#6a4038"}


@npc("expedition_survivor")
def build():
    m = NpcModel("expedition_survivor", scale=0.95).build_rig()
    sk = m.skin
    skin = Mat("#d8b08c", light="#e8c4a2", dark="#b48c6a", edge="#80604a")
    cloth = Mat("#4a4038", light="#665a4e", dark="#342c26", edge="#1c1814", noise=0.05, style="cloth")
    under = Mat("#cfc4ae", light="#e2d8c4", dark="#ac9f86", edge="#7c705a", style="cloth")
    sand = Mat("#c8aa78", light="#e0c494", dark="#a48656", edge="#6e5834", style="cloth")
    H = Hair("#2a2018", "#44362a", "#1a140e", "#0a0806", sheen="#5a4a3a")
    hair = H.main
    bandage = Mat("#ece4d2", light="#fbf6ea", dark="#cabfa8", edge="#968a72", style="cloth")
    paint_skin(sk, skin)
    paint_shihakusho(sk, cloth, under, skin, sash=sand, tabi="#c8b896", sandal="#6a5034")
    for leg in ("right_leg", "left_leg"):                    # sand caked on the hems
        sk.fill(leg, sand, "cloth", rows=(7, 9), seed="dust")
    sk.fill("right_arm", bandage, "cloth", rows=(0, 11), seed="band")
    sk.clear("right_arm", 1)
    paint_hair(sk, hair, side=[5, 5, 5, 4, 4, 3, 3, 2], back=6, fringe=(3, 2, 3, 2, 1, 3, 2, 3), jag=1)
    face_plane(m, FACE, PAL, skin, y0=5)
    head = m["head"]
    # overgrown, unkempt hair: shaggy locks escaping under the headband over the brow and ears, flyaways over the
    # band, the rest dragged back into a loose short tail at the nape
    hair_crown(m, H, front=30.6, side=26.0, back=25.6, top=33.0, dome=0.7, side_front=-2.6, sheen=False,
               temple=29.0, temple_z=0.6)
    ears(m, skin, y=26.2, z=0.0)
    hair_fringe(m, H, [(-3.6, 2.8, 1.4, -18, 0.5), (-2.2, 2.2, 1.3, 12, 0.4), (-0.8, 3.0, 1.3, -6, 0.5),
                       (0.8, 2.0, 1.2, 20, 0.4), (2.2, 2.8, 1.4, -10, 0.5), (3.6, 2.4, 1.2, 14, 0.4)], front=30.4)
    hair_sides(m, H, [(sg, z, 30.6, b, 1.6, fl, 0.6, 0.5) for sg in (-1, 1)
                      for z, b, fl in ((-2.2, 27.8, 1.2), (1.0, 25.6, 1.6), (2.8, 25.4, 1.0))])
    hair_back(m, H, 30.8, 26.4, n=5, width=9.4, jag=0.8, flare=1.0, dz=0.6, seed="surv")
    hair_tail(m, H, (0.0, 28.0, 5.4), (0.2, 23.6, 7.2), 1.4, Mat("#6e5834", style="cloth"), n=3, spread=0.9,
              sway="hair_tail")
    hair_spikes(m, H, [((-2.4, 32.6, -1.0), (-4.2, 34.6, -2.2), 1.3), ((1.0, 33.2, 0.6), (1.8, 35.0, -0.6), 1.2),
                       ((3.0, 32.4, 2.4), (5.4, 33.6, 3.8), 1.2), ((-3.6, 32.0, 2.8), (-5.6, 32.6, 4.6), 1.1)])
    box(head, (-4.95, 30.6, -4.95), (4.95, 31.6, 4.95), sand).decal("sides", d_rows("#8a6e44", [-1]))   # headband
    hb = m.bone("headband_tail", "head", (1.0, 31.0, 5.0))
    hb.cube((1.2, 4.0, 0.4), o=(0.6, 27.2, 5.0), mat=sand, rot=(18, 0, 10), piv=(1.0, 31.0, 5.0))
    m.add_sway("headband_tail", "hang")
    # torn uniform: kosode, ragged left sleeve, no right sleeve, tattered hakama
    kosode(m, cloth, under, lapel=Mat("#5a5046", light="#766a5c", dark="#3e362e", edge="#201c18", style="cloth"))
    obi(m, sand, knot="front_left")
    hakama(m, cloth, tabi="#c8b896", sole="#6a5034", strap="#3a2a1c")
    for c in m["right_leg"].cubes + m["left_leg"].cubes:
        if getattr(c, "skin", None) is None and c.mat is cloth and c.o[1] < 3.0:
            c.decal(("north", "south", "east", "west"), d_rows("#a48656", [-2, -3]))
            c.decal(("north", "south", "east", "west"), d_rag(2, "surv_hem"))
    lsl = [c for c in sleeves(m, cloth, "wide", bottom=16.4, cap_bottom=19.6) if c.bone.name == "left_arm"]
    for c in m["right_arm"].cubes[:]:
        if getattr(c, "skin", None) is None:
            m["right_arm"].cubes.remove(c)
    for c in lsl:
        c.decal(("north", "south", "east", "west"), d_rag(2, "surv_sleeve"))
    # the torn shoulder seam and the bandaged arm: wraps as raised bands, a stain
    ra = m["right_arm"]
    box(ra, (-8.5, 22.4, -2.6), (-3.8, 24.6, 2.6), cloth).decal("sides", d_rag(2, "surv_shoulder"))
    for i, y in enumerate((20.6, 18.2, 15.8, 13.4)):
        w = box(ra, (-8.3, y, -2.3), (-3.7, y + 1.4, 2.3), bandage)
        w.decal("sides", d_wrap("#cabfa8", 3))
        if i == 0:
            w.decal("north", lambda fc: [fc.px(x, y_, "#8a3a2a") for y_ in range(1, fc.h) for x in range(1, 3)])
    # scarf: a thick wrap round the neck, a tail hanging down the back (sways)
    body = m["body"]
    box(body, (-3.6, 23.4, -3.4), (3.6, 25.4, 3.4), sand).decal("sides", d_rows("#8a6e44", [0]))
    box(body, (-3.0, 22.4, -3.6), (1.6, 23.6, -2.8), sand)
    sc = chain_bones(m, "scarf", "body", (1.4, 24.0, 3.4), 5.0, 2, kind="hang")
    m[sc[0]].cube((2.4, 5.4, 0.5), o=(0.2, 18.8, 3.4), mat=sand)
    m[sc[1]].cube((2.0, 4.4, 0.5), o=(0.4, 14.6, 3.5), mat=sand).decal("sides", d_rag(2, "surv_scarf"))
    # water gourd on a cord at the right hip, katana at the left
    gourd = Mat("#b88a4a", light="#d4a868", dark="#8a6430", edge="#5a3e18", style="smooth")
    g = m.bone("gourd", "body", (-4.6, 14.6, -0.6))
    for c in blob(g, (-5.4, 11.8, -0.6), (1.4, 1.6, 1.4), gourd, layers=2, ring=2):
        pass
    for c in blob(g, (-5.4, 14.0, -0.6), (0.9, 0.9, 0.9), gourd, layers=2, ring=2):
        pass
    g.cube((0.6, 0.8, 0.6), o=(-5.7, 14.8, -0.9), mat=mix_mat("#5a3e18"))
    m.add_sway("gourd", "hang")
    scabbard(m, "left", sheath="#3a342e", hilt="#2a2420", wrap="#b8a888", guard="#7a6a50", x=5.3)
    m.params.update(grip="none", walk_len=1.25, stride=24, arm_swing=12,
                    pose={"*": {"body": (6, 0, 0), "head": (2, 0, 0), "right_arm": (-6, 0, -2)}})
    return m
