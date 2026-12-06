"""The pit master (our own, not a canon character): the heavy-set Arrancar who runs the proving pit's fights. A big,
broad-shouldered man about 2.3 blocks tall: head shaved at the sides under a short dark crest, a scar down through
his right brow, small hard yellow eyes; his Hollow mask's remnant is a jaw of bone over his mouth and chin, its
teeth bared, two short tusks rising at the corners. A sleeveless white jacket worn open with a popped collar over a
bare, scarred chest, the Hollow hole in the breastbone (raised rim); black sash, white hakama, dark shoes. Arms
built for presence: heavy shoulders, thick upper arms, black studded bracers on the forearms and white-wrapped
fists."""
from humanoid import (npc, NpcModel, Mat, paint_skin, paint_hair, paint_uniform, paint_hole, face_plane, box, d_rows,
                      arrancar_uniform, hole_rim, shift_limb, spike, Hair, hair_lock, ears, d_wrap)
from struct_kit import check_face

FACE = check_face([
    "................",
    ".bbbbbb..bbbbbb.",
    "..bcbb....bbbb..",
    "..kckk....kkkk..",
    "..wcik....kiiw..",
    "...c....s.......",
    ".......dd.......",
    "......dlld......",
    "................",
])
PAL = {"b": "#1a1210", "i": "#e0b020", "w": "#e8e0cc", "c": "#8a4a3a", "s": "#9a6e52"}
BONE = Mat("#eee8da", light="#fffdf6", dark="#ccc3b0", edge="#928874", style="bone")


def d_jaw_teeth(fc):
    """Teeth along the top of the jaw plate (drawn at 2x), the bone below."""
    for x in range(fc.w):
        fc.px(x, 0, "#3a2a24")
        for y in (1, 2):
            fc.px(x, y, "#3a2a24" if x % 3 == 0 else ("#fbf8f0" if y == 1 else "#e2dccf"))
        fc.px(x, 3, BONE.dark if x % 3 == 0 else BONE.base)


def d_studs(col):
    def fn(fc):
        for y in range(1, fc.h - 1, 2):
            for x in range(1 + (y // 2) % 2, fc.w - 1, 3):
                fc.px(x, y, col)
    return fn


def jaw_mask(m):
    head = m["head"]
    plate = box(head, (-3.9, 23.3, -5.05), (3.9, 26.1, -4.3), BONE, dens=2.0)
    plate.decal("north", d_jaw_teeth)
    plate.decal(("east", "west", "down"), d_rows(BONE.edge, [-1]))
    for sg in (-1, 1):
        a, c = sorted((sg * 3.9, sg * 4.7))
        box(head, (a, 23.3, -4.9), (c, 26.6, 0.6), BONE).decal(("east", "west"), d_rows(BONE.edge, [-1]))
        spike(head, (sg * 3.4, 25.9, -4.8), 1.5, 0.8, -18, -sg * 16, BONE, tip=(0.8, 0.45, BONE))    # tusk
    box(head, (-1.6, 22.7, -4.95), (1.6, 23.4, -2.8), BONE)                                        # chin point


@npc("pit_master")
def build():
    m = NpcModel("pit_master", scale=(1.2, 1.12, 1.2)).build_rig()
    sk = m.skin
    skin = Mat("#b98a62", light="#d4a67c", dark="#94684a", edge="#62422c")
    white = Mat("#e6e4de", light="#f8f8f4", dark="#c2c0ba", edge="#8e8c86", style="cloth")
    trim = Mat("#1e1d22", light="#36343c", dark="#141317", edge="#08080a", style="cloth")
    H = Hair("#2a1a16", "#4a2e24", "#1a0f0c", "#0a0504", sheen="#6a4436")
    stubble = Mat("#7a5a46", light="#8c6a52", dark="#6a4c3a", edge="#4a3426", style="hair")
    paint_skin(sk, skin)
    paint_uniform(sk, white, trim, skin, open_jacket=True, sleeves="none")
    f = sk.cv("body", "north", 0)
    paint_hole(f, 4, 6, r=1)
    for x, y in ((5, 3), (6, 4), (6, 5)):                         # an old scar across the chest
        f.px(x, y, skin.edge)
    paint_hair(sk, stubble, side=[3, 3, 3, 2, 2, 2, 1, 1], back=4, fringe=(1, 1, 1, 1, 1, 1, 1, 1))
    face_plane(m, FACE, PAL, skin, y0=5)
    ears(m, skin, y=26.2, z=0.0)
    # short dark crest from brow to nape
    head = m["head"]
    box(head, (-1.0, 32.0, -4.3), (1.0, 33.2, 4.4), H.main)
    for z in (-3.6, -1.8, 0.0, 1.8, 3.6):
        hair_lock(m, (0.0, 33.0, z), (0.0, 34.4 - abs(z) * 0.12, z + 0.8), 1.6, 1.0, H.main if z else H.hi, n=2,
                  w1=0.5)
    jaw_mask(m)
    # bare, heavy chest: pectorals, a stack of abdominals, the hole's rim
    for sg in (-1, 1):
        a, c = sorted((sg * 0.15, sg * 2.6))
        box(m["body"], (a, 19.6, -2.55), (c, 22.8, -2.0), skin).decal("north", d_rows(skin.dark, [-1]))
        for y in (13.6, 15.2):
            a, c = sorted((sg * 0.2, sg * 1.6))
            box(m["body"], (a, y, -2.4), (c, y + 1.3, -2.0), skin)
    hole_rim(m["body"], 0.0, 18.0, -2.25, r=1.5, mat=skin)
    arrancar_uniform(m, white, trim, front="open", open_w=2.7, collar=2.6, sleeves_kind=None, skirt=3.0)
    b = m["body"]
    for sg in (-1, 1):                                            # the jacket's armholes, a black edge
        a, c = sorted((sg * 4.6, sg * 5.2))
        box(b, (a, 18.4, -2.9), (c, 24.4, 2.75), white).decal("sides", d_rows(trim.base, [-1]))
    # the arms: big shoulders and upper arms, studded bracers, wrapped fists
    leather = Mat("#26201e", light="#40362e", dark="#181412", edge="#0a0808", style="smooth")
    wrap = Mat("#e8e2d2", light="#faf6ea", dark="#c4bca8", edge="#8e8672", style="cloth")
    for side, sg in (("right", -1), ("left", 1)):
        arm = m[side + "_arm"]
        cx = sg * 6.0
        box(arm, (cx - 2.75, 19.2, -2.75), (cx + 2.75, 24.6, 2.75), skin).decal("sides", d_rows(skin.dark, [-1]))
        box(arm, (cx - 1.7, 16.6, -2.6), (cx + 1.7, 19.4, -2.0), skin)                       # biceps
        br = box(arm, (cx - 2.8, 13.0, -2.8), (cx + 2.8, 17.0, 2.8), leather)
        br.decal("sides", d_studs("#b8b4ac"))
        br.decal("sides", d_rows("#4a3e34", [0, -1]))
        box(arm, (cx - 2.45, 11.4, -2.45), (cx + 2.45, 13.1, 2.45), wrap).decal("sides", d_wrap(wrap.dark, 3))
        shift_limb(m, side + "_arm", dx=sg * 0.8)
    m.params.update(grip="none", heavy=True, special="smash", family="espada", walk_len=1.4, stride=22,
                    arm_swing=14, pose={"*": {"body": (-2, 0, 0)}, "idle": {"right_arm": (0, 0, 10),
                                                                              "left_arm": (0, 0, -10)}})
    return m
