"""Mod soul in its borrowed body (our own design of the body): a plain teenage figure in a simple school uniform -
a grey blazer worn open (lapels, breast pocket, cuffs) over a white shirt with the collar loose and a red tie
pulled askew, grey trousers, brown shoes. Messy chestnut hair with a cowlick. The face is pure mischief: one
eyebrow cocked, narrowed sly eyes glancing sideways, a lopsided grin with a tooth showing."""
from humanoid import (npc, NpcModel, Mat, paint_skin, paint_hair, face_plane, box, d_rows, strip, hair_cap, strands,
                      spike, feet, mix_mat, sleeves, hang_panels)

FACE = [
    "...........bb...",
    "..bbbb....b..b..",
    "..kkkk....kkkk..",
    "..wwii....wwii..",
    "..kkkk....kkkk..",
    "................",
    ".......dd.......",
    "...........m....",
    "....m.....mm....",
    ".....mttttm.....",
    "......mmm.......",
]
PAL = {"b": "#3a2214", "i": "#5a3a1e", "m": "#7a3a32"}


def school_body(m, skin):
    """The school-uniform body (blazer, shirt, tie, trousers, shoes) used by the plain mod soul."""
    sk = m.skin
    blazer = Mat("#6c6e76", light="#8a8c94", dark="#50525a", edge="#2e3036", noise=0.015, style="cloth")
    shirt = Mat("#eeeeea", light="#fbfbf8", dark="#cacac4", edge="#94948e", style="cloth")
    trou = Mat("#4e5058", light="#686a74", dark="#3a3c42", edge="#1e2024", noise=0.015, style="cloth")
    tie = Mat("#b8282a", light="#d84a44", dark="#8a1a1c", edge="#4e0a0c", style="smooth")
    sk.fill("body", shirt, "cloth", top=True, bottom=True, seed="shirt")
    for leg in ("right_leg", "left_leg"):
        sk.fill(leg, trou, "cloth", top=True, bottom=True, seed="trou")
    for arm in ("right_arm", "left_arm"):
        sk.fill(arm, blazer, "cloth", rows=(0, 9), top=True, seed="slv")
    body = m["body"]
    # shirt (front visible between the lapels), loose collar, tie askew
    box(body, (-4.3, 12.0, -2.45), (4.3, 24.1, 2.45), shirt)
    for sg in (-1, 1):
        a, c = sorted((sg * 0.3, sg * 2.4))
        box(body, (a, 23.4, -2.9), (c, 24.6, -2.3), shirt)                              # collar points
    strip(body, (0.2, 23.6), (0.9, 18.8), 1.2, -2.95, -2.5, tie)
    strip(body, (0.9, 18.8), (1.6, 16.2), 1.6, -2.95, -2.5, tie)
    box(body, (-0.4, 22.8, -3.1), (0.8, 23.8, -2.6), tie)                                 # knot
    # blazer: back and sides, two open front panels with lapels, breast pocket, buttons, short skirt
    box(body, (-4.6, 13.4, -1.0), (4.6, 24.3, 2.75), blazer)
    for sg in (-1, 1):
        a, c = sorted((sg * 2.0, sg * 4.6))
        box(body, (a, 13.4, -2.85), (c, 24.3, -1.0), blazer)
        a, c = sorted((sg * 2.0, sg * 3.0))
        box(body, (a, 18.8, -3.15), (c, 24.4, -2.8), blazer).decal("north", d_rows("#3e4046", [-1]))   # lapel
    box(body, (2.6, 20.0, -3.05), (4.2, 21.4, -2.8), blazer).decal("north", d_rows("#3e4046", [0]))  # pocket
    for y in (16.0, 18.0):
        box(body, (-2.6, y, -3.05), (-1.8, y + 0.8, -2.8), mix_mat("#2a2a2e", "smooth"))
    hang_panels(m, blazer, "blazer", "body", top_y=13.6, L=2.4, back_z=(2.75, 3.25), side_x=(4.65, 5.15),
                front_z=(-3.35, -2.85), front_x=(2.0, 5.15))
    sleeves(m, blazer, "fitted", bottom=13.0, top=24.4, cuff="#3e4046")
    for side, sg in (("right", -1), ("left", 1)):
        leg = m[side + "_leg"]
        lx = sg * 2.0
        box(leg, (lx - 2.35, 1.6, -2.35), (lx + 2.35, 12.0, 2.35), trou).decal("sides", d_rows("#3a3c42", [-1]))
        feet(m, side, "shoe", tabi="#6a4428", sole="#3a2214")
    box(body, (-4.5, 12.4, -2.6), (4.5, 13.4, 2.6), mix_mat("#2a2420", "smooth"))       # belt


@npc("mod_soul")
def build():
    m = NpcModel("mod_soul", scale=0.92).build_rig()
    sk = m.skin
    skin = Mat("#ecccaa", light="#f8e0c4", dark="#ccaa88", edge="#9a7a5e")
    hair = Mat("#7a4a26", light="#9a6638", dark="#5a3418", edge="#341c0a", style="hair")
    paint_skin(sk, skin)
    paint_hair(sk, hair, side=[5, 5, 5, 4, 4, 3, 3, 2], back=6, fringe=(2, 3, 2, 1, 2, 1, 2, 3), jag=1)
    face_plane(m, FACE, PAL, skin, y0=5)
    school_body(m, skin)
    hair_cap(m, hair, front=30.8, side=27.4, back=25.4)
    strands(m, hair, [(-3.0, 1.4, 29.0, -16), (-1.0, 1.4, 29.6, 10), (1.2, 1.2, 29.2, -6), (3.2, 1.4, 29.4, 18)])
    head = m["head"]
    for x, rz, rx in ((-2.4, -30, -30), (0.6, 14, -40), (2.8, 36, -20)):                  # messy spikes
        spike(head, (x, 32.8, 0.6), 2.4, 1.4, rx, rz, hair, tip=(1.2, 0.7, hair))
    spike(head, (0.4, 33.0, -2.2), 2.6, 1.0, -70, 10, hair, tip=(1.4, 0.6, hair))         # cowlick
    m.params.update(grip="none", special="flurry", walk_len=0.95, stride=30, arm_swing=28,
                    pose={"idle": {"head": (-4, -12, 8), "body": (0, 6, -2), "right_arm": (0, 0, 6),
                                   "left_arm": (8, 0, -4)}})
    return m
