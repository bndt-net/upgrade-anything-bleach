"""Kukaku Shiba, head of the Shiba house and its fireworks expert: black hair tied up under a white head wrap (a red
band round its edge, knotted at the back with two tails hanging), bangs and side locks loose at the front, sharp
green eyes and a brash grin. A loose dark indigo top worn open over a white chest wrap, a dark red sash knotted at
the back, a long slim charcoal skirt-hakama, tabi and sandals. Her right arm is gone: a bandaged stump under the
short right sleeve, which hangs mostly empty. A long kiseru pipe in her left hand, a firework shell at her left hip.
She fights with the hand she has: every attack clip is mirrored left for right."""
from humanoid import (npc, NpcModel, Mat, paint_skin, paint_hair, paint_shihakusho, face_plane, box, d_rows, d_wrap,
                      kosode, obi, hakama, sleeves, chain_bones, mix_mat, Hair, hair_crown, hair_fringe, hair_sides,
                      hair_back, hair_tail, ears)
from struct_kit import check_face, cloth, mirror_clips

FACE = check_face([
    "................",
    "..bbbb....bbbb..",
    ".kkkkkk..kkkkkk.",
    ".kkwiiq..qiiwkk.",
    "..e..........e..",
    "........d.......",
    "................",
    "......rrrrr.d...",
    "................",
    "................",
])
PAL = {"b": "#141016", "i": "#3e8a5a", "r": "#a84848", "e": "#c49a80"}


def head_wrap(m, H):
    """The white head wrap over the crown, a red band round its lower edge, a knot at the back, two tails."""
    head = m["head"]
    cloth_w = Mat("#f0ece4", light="#fdfbf6", dark="#ccc6ba", edge="#948c7e", style="cloth")
    red = "#b42a2a"
    w = box(head, (-4.95, 30.5, -4.95), (4.95, 33.1, 4.95), cloth_w)
    w.decal(("north", "south", "east", "west"), d_rows(red, [-1]))
    w.decal(("north", "south", "east", "west"), lambda fc: [fc.px(x, 0, cloth_w.dark) for x in range(0, fc.w, 3)])
    box(head, (-3.6, 33.1, -3.4), (3.6, 33.6, 3.8), cloth_w)
    box(head, (-1.2, 30.6, 5.0), (1.2, 32.4, 5.9), cloth_w).decal("sides", d_rows(red, [-1]))       # knot
    tails = chain_bones(m, "wrap_tail", "head", (0.0, 31.0, 5.6), 3.0, 2, kind="hang")
    m[tails[0]].cube((1.4, 3.4, 0.4), o=(-1.4, 27.8, 5.5), mat=cloth_w, rot=(0, 0, -12), piv=(-0.7, 31.0, 5.7))
    m[tails[0]].cube((1.4, 3.0, 0.4), o=(0.1, 28.2, 5.5), mat=cloth_w, rot=(0, 0, 14), piv=(0.8, 31.0, 5.7))
    m[tails[1]].cube((1.2, 2.6, 0.4), o=(-1.9, 25.4, 5.6), mat=cloth_w).decal("sides", d_rows(red, [-1]))
    return w


def stump(m, skin):
    """Take the right arm away below the shoulder: a short bandaged stump under the sleeve."""
    arm = m["right_arm"]
    for c in arm.cubes[:]:
        if getattr(c, "skin", None) is not None:
            arm.cubes.remove(c)
    box(arm, (-8.0, 19.2, -2.0), (-4.0, 24.0, 2.0), skin)
    band = Mat("#ece4d2", light="#fbf6ea", dark="#cabfa8", edge="#968a72", style="cloth")
    box(arm, (-8.2, 18.5, -2.2), (-3.8, 21.0, 2.2), band).decal("sides", d_wrap(band.dark, 3))
    box(arm, (-7.6, 18.2, -1.6), (-4.4, 18.6, 1.6), band)


def kiseru(m):
    """A long kiseru pipe held in the left fist, its brass bowl forward and up."""
    b = m.bone("pipe", "left_arm", (6.0, 13.0, 0.0), rot=(-20, 0, 0))
    brass = Mat("#c89a3a", light="#f0c868", dark="#94701e", edge="#5a420c", style="metal")
    stem = Mat("#3a2418", light="#5a3a26", dark="#26160e", edge="#120a06", style="wood")
    b.cube((0.45, 0.45, 9.0), o=(5.78, 12.8, -6.6), mat=stem)
    b.cube((0.7, 0.7, 1.4), o=(5.65, 12.67, -8.0), mat=brass)
    b.cube((0.9, 1.2, 0.9), o=(5.55, 13.0, -8.1), mat=brass).decal("up", lambda fc: [fc.px(1, 1, "#2a1a12")])
    b.cube((0.6, 0.6, 1.4), o=(5.7, 12.72, 2.4), mat=brass)


def firework(m):
    """A firework shell tied at her left hip: red paper tube, gold bands, a fuse."""
    b = m.bone("firework", "body", (5.2, 14.0, 0.0))
    red = Mat("#c43a2e", light="#e4624a", dark="#962418", edge="#5a120a", style="smooth")
    c = b.cube((2.0, 3.6, 2.0), o=(4.6, 10.6, -1.6), mat=red)
    c.decal("sides", d_rows("#e0b040", [0, 2, -1]))
    b.cube((2.2, 0.4, 2.2), o=(4.5, 14.2, -1.7), mat=mix_mat("#e0b040", "smooth"))
    b.cube((0.3, 1.4, 0.3), o=(5.45, 14.6, -0.75), mat=mix_mat("#3a2a1a"), rot=(0, 0, -20), piv=(5.6, 14.6, -0.6))
    m.add_sway("firework", "hang")


@npc("kukaku_shiba")
def build():
    m = NpcModel("kukaku_shiba", scale=0.92).build_rig()
    sk = m.skin
    skin = Mat("#f0d0b2", light="#fbe4cc", dark="#d2ae90", edge="#a27c5e")
    top = cloth("#2a2a3e", "#424460", "#1c1c2a", "#0c0c14")
    wrapm = cloth("#ece8e0", "#fbf9f4", "#c8c2b6", "#928a7c")
    sash = cloth("#7a1e22", "#a03238", "#561418", "#30080a")
    skirt = cloth("#2e2c32", "#46434c", "#201e24", "#0e0d10")
    H = Hair("#16131a", "#2e2a36", "#0c0a0e", "#040306", sheen="#5a5672")
    paint_skin(sk, skin)
    paint_shihakusho(sk, top, wrapm, skin, sash=sash, sleeves="short", hakama=skirt, open_chest=1, tabi="#e8e2d6",
                     sandal="#5a3a26")
    f = sk.cv("body", "north", 0, top)
    for y in range(2, 6):                                  # the chest wrap in the open V
        for x in range(2, 6):
            f.px(x, y, wrapm.base if y % 2 else wrapm.dark)
    paint_hair(sk, H.main, side=[6, 6, 6, 6, 6, 5, 5, 5], back=8, fringe=(3, 3, 2, 2, 2, 2, 3, 3))
    face_plane(m, FACE, PAL, skin, y0=6)
    ears(m, skin, y=26.4, z=0.3)
    hair_crown(m, H, front=30.6, side=26.0, back=25.0, top=32.6, dome=0.0, side_front=-2.4, sheen=False)
    hair_fringe(m, H, [(-3.4, 2.4, 1.6, -14, 0.5), (-1.8, 2.0, 1.6, 4, 0.55), (-0.2, 1.6, 1.5, -8, 0.5),
                       (1.4, 2.0, 1.6, 10, 0.55), (3.2, 2.4, 1.5, 18, 0.5)], front=30.6)
    hair_sides(m, H, [(-1, -3.0, 30.6, 24.6, 1.6, 0.5, -0.4), (1, -3.0, 30.6, 24.8, 1.6, 0.5, -0.4),
                      (-1, 0.2, 30.6, 26.0, 1.6, 0.6, 0.4), (1, 0.4, 30.6, 26.2, 1.6, 0.6, 0.4)])
    hair_back(m, H, 30.6, 25.6, n=5, width=9.2, jag=0.5, flare=0.6, dz=0.4, seed="kukaku")
    hair_tail(m, H, (0.0, 29.6, 5.4), (0.4, 26.4, 7.6), 2.0, Mat("#b42a2a", style="cloth"), n=3, spread=1.1)
    head_wrap(m, H)
    # clothes: a loose open top over the chest wrap, sash knotted behind, long slim skirt-hakama
    kosode(m, top, None, v_top=3.0, v_meet=16.6)
    box(m["body"], (-2.6, 18.4, -2.3), (2.6, 21.6, -2.05), wrapm).decal("north", d_rows(wrapm.dark, [1]))
    obi(m, sash, knot="back")
    hakama(m, skirt, tabi="#e8e2d6", sole="#5a3a26", slim=True)
    sleeves(m, top, "short", lining=top)
    stump(m, skin)
    box(m["left_arm"], (3.7, 12.6, -2.3), (8.3, 14.2, 2.3), wrapm).decal("sides", d_wrap(wrapm.dark, 3))  # wrist
    kiseru(m)
    firework(m)

    def hook(mm, anims):
        return mirror_clips(anims, {"attack.strike", "attack.cast", "attack.special"})
    m.params.update(grip="none", special="smash", walk_len=0.95, stride=28, arm_swing=18, anim_hook=hook,
                    pose={"*": {"head": (-3, 0, 0)}, "idle": {"left_arm": (-8, 0, -4), "body": (-1, 0, 2)}})
    return m
