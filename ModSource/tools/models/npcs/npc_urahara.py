"""Kisuke Urahara, shopkeeper: shaggy blond hair falling over his eyes from under a green-and-white striped bucket
hat, grey eyes glinting in the brim's shadow, stubble and a lazy smirk; a dark green-black kosode and hakama
under a long-sleeved dark green haori with a white diamond pattern along the hem, wooden geta with tall teeth,
and his cane (Benihime sealed) in the right hand."""
from humanoid import npc, NpcModel, Mat, paint_skin, paint_hair, paint_shihakusho, mix_mat, hair_cap, strands, face_plane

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
    # His hat, haori and geta are the mod's own armour items (tools/models/armor/blockbench/urahara_*.js), put on
    # him by wear.py after this model is written, so he and a player in his outfit look the same. Under them he
    # is a plain figure: his clothes are painted on the skin, and no cube of his own stands where the armour
    # goes. The hair is kept: it sits inside the hat's crown and shows below the brim.
    hair_cap(m, hair, front=30.7, side=26.0, back=25.2, top=31.4)
    strands(m, hair, [(-3.3, 1.3, 27.4, -6), (-1.7, 1.1, 28.0), (0.4, 1.2, 27.2, 4), (2.1, 1.1, 28.2), (3.5, 1.2, 27.6, 8)],
            front=29.5)        # the fringe starts under the brim; any higher and it would poke through the hat
    # the bones his animations move: he tips the hat when trading, the skirts sway as he walks
    m.bone("hat", "head", (0, 31.0, -1.0))
    m.bone("haori_back", "body", (0, 12, 2.5))
    m.add_sway("haori_back", "cloth_back")
    for side, sg in (("left", 1), ("right", -1)):
        m.bone("skirt_front_" + side, "body", (sg * 3.0, 12, -2.5))
        m.add_sway("skirt_front_" + side, "skirt_" + side)
    m.params["wear"] = dict(items=["urahara_hat", "urahara_haori", "urahara_geta"],
                            onto={"urahara_hat": "hat", "urahara_haori_back": "haori_back",
                                  "urahara_haori_front_l": "skirt_front_left",
                                  "urahara_haori_front_r": "skirt_front_right"})
    # cane: dark wood with a curved handle, held upright in front of the right fist (clear of the sleeve)
    cw = Mat("#3a2a20", light="#5a4232", dark="#2a1c14", edge="#140c08", style="plain")
    st = m.bone("staff", "right_arm", (-6.0, 13.5, -4.0))
    st.cube((1.1, 15.0, 1.1), o=(-6.55, 0.0, -4.55), mat=cw)
    st.cube((1.1, 1.1, 3.0), o=(-6.55, 14.4, -4.55), mat=cw)
    st.cube((1.1, 2.0, 1.1), o=(-6.55, 13.5, -2.65), mat=cw)
    st.cube((1.3, 0.6, 1.3), o=(-6.65, 0.4, -4.65), mat=mix_mat("#b8bcc0", "smooth"))       # silver base ring
    m.params.update(grip="cane", walk_len=1.1, stride=26, pose={"idle": {"head": (-3, 0, 4), "body": (2, 0, 0)}})
    return m
