"""Shinji Hirako, leader of the Visored, in his Visored-era clothes: a straight blond bob cut level at the jaw with
a blunt fringe straight across the brows, heavy-lidded brown eyes and his wide toothy grin; a white collared shirt
with a long black tie, dark braces, charcoal slacks and dark shoes, hands in his pockets; Sakanade sealed at his
left hip (the drawn blade forms in his hand only for an attack). His Hollow mask is the released model
(npc_visored_shinji_released.py); his misc.release clip is him dragging the mask down over his face."""
from humanoid import (npc, NpcModel, Mat, paint_skin, paint_hair, face_plane, box, d_rows, katana, scabbard, sleeves,
                      Hair, hair_crown, hair_lock, hair_back, ears, put)
from anims2 import track
from struct_kit import (check_face, cloth, paint_suit, shirt, tie, suspenders, trousers, shoes, belt, show_prop,
                        replace_clip)

FACE = check_face([
    "..bbbb....bbbb..",
    ".kkkkkk..kkkkkk.",
    "..kwiik..kiiwk..",
    "...eee....eee...",
    ".......dd.......",
    ".d............d.",
    ".dmmmmmmmmmmmmd.",
    "..mttttttttttm..",
    "...mtutututtm...",
])
FACE_MASKED = check_face([
    "..bbbb....bbbb..",
    ".kkkkkk..kkkkkk.",
    "..kxyyk..kyyxk..",
    "...eee....eee...",
    ".......dd.......",
    ".d............d.",
    ".dmmmmmmmmmmmmd.",
    "..mttttttttttm..",
    "...mtutututtm...",
])
PAL = {"u": "#c4b8a6", "b": "#b8963e", "i": "#5a3a22", "m": "#6a3a34", "x": "#0a080c", "y": "#e8c020"}
HAIR = Hair("#f0d06a", "#fae69a", "#c8a442", "#8a6a22", sheen="#fff6cc")


def d_strand_cols(col, step=2, keep_last=True):
    """Decal: straight vertical strand lines every `step` texels (a blunt, combed cut)."""
    def fn(fc):
        for x in range(1, fc.w, step):
            for y in range(fc.h - (1 if keep_last else 0)):
                if fc.get(x, y)[3]:
                    fc.px(x, y, col)
    return fn


def shinji_hair(m):
    H = HAIR
    head = m["head"]
    hair_crown(m, H, front=31.0, side=24.6, back=24.4, top=33.0, dome=0.6, side_front=-4.2, part=None)
    # the blunt fringe cut straight across just above the brows
    fr = box(head, (-4.95, 28.9, -5.1), (4.95, 31.6, -4.6), H.main)
    fr.decal("north", d_strand_cols(H.main.dark, 2))
    fr.decal("north", d_rows(H.main.edge, [-1]))
    fr.decal(("east", "west"), d_rows(H.main.edge, [-1]))
    # straight curtains down the sides to the jaw line, blunt ends (no taper)
    for sg in (-1, 1):
        for z, bot, mt in ((-3.6, 24.5, H.main), (-1.8, 24.3, H.shadow), (0.2, 24.2, H.main), (2.2, 24.3, H.shadow),
                           (3.9, 24.5, H.main)):
            hair_lock(m, (sg * 4.85, 31.2, z), (sg * 5.15, bot, z + 0.15), 1.9, 0.6, mt, n=2, w1=1.7,
                      sheen=H.sheen if z in (-1.8, 2.2) else None)
    hair_back(m, H, 31.6, 24.3, n=7, width=9.8, jag=0.12, flare=0.2, dz=0.35, seed="shinji", tips=False, backing=True)
    # the bob flicks very slightly out at the bottom edge all round
    box(head, (-5.3, 24.2, -4.4), (-4.7, 25.0, 4.9), H.shadow)
    box(head, (4.7, 24.2, -4.4), (5.3, 25.0, 4.9), H.shadow)
    return H


def shinji(m, masked=False):
    sk = m.skin
    skin = Mat("#f0d4b6", light="#fbe6d0", dark="#d2b092", edge="#a07e62")
    white = cloth("#eceae4", "#fbfbf7", "#c8c6be", "#94928a")
    tiem = cloth("#1e1c24", "#34323c", "#141218", "#08070a", style="smooth")
    braces = cloth("#2c2832", "#433e4a", "#1c1a20", "#0c0b0e", style="smooth")
    slacks = cloth("#3c3a42", "#55525c", "#2a2830", "#16151a")
    paint_skin(sk, skin)
    paint_suit(sk, white, slacks, skin, shoes="#2a201a", tie=tiem, belt="#1a1618", cuff=white.dark)
    paint_hair(sk, HAIR.main, side=[7, 7, 7, 7, 7, 7, 7, 6], back=8, fringe=(4, 4, 4, 4, 4, 4, 4, 4))
    face_plane(m, FACE_MASKED if masked else FACE, PAL, skin, y0=7)
    ears(m, skin, y=26.4, z=0.2)
    shinji_hair(m)
    # clothes: shirt, tie, braces, slacks, shoes, a fitted shirt sleeve with a buttoned cuff
    shirt(m, white)
    tie(m, tiem, tip_y=14.6)
    suspenders(m, braces)
    trousers(m, slacks)
    belt(m, Mat("#1a1618", style="smooth"), y0=13.6, y1=14.4)
    shoes(m, Mat("#2e221c", light="#4a3628", dark="#1e1612", edge="#0e0a08", style="smooth"))
    sleeves(m, white, "fitted", bottom=13.4, cuff=white.edge)
    # Sakanade sealed at the left hip; the drawn blade in his hand only shows in an attack
    scabbard(m, "left", sheath="#1c1a22", hilt="#3a2420", wrap="#d8c8a0", guard="#a89058", x=5.4, y=13.2)
    katana(m, hilt="#3a2420", wrap="#d8c8a0", guard="#a89058")

    def hook(mm, anims):
        anims = release_clip(mm, anims)
        return show_prop(anims, "sword", {"attack.strike": (0.0, None), "attack.cast": (0.0, None),
                                          "attack.special": (0.0, None)})
    m.params.update(grip="pockets", special="spin", walk_len=1.15, stride=24, arm_swing=8, anim_hook=hook,
                    pose={"*": {"body": (3, 0, 0), "head": (-2, 0, 6)}})
    return m


def release_clip(m, anims):
    """Shinji puts his mask on: right hand up over the crown, dragged down over the face, head snaps back."""
    if not any(a.name == "misc.release" for a in anims):
        return anims
    L = 1.6
    Z = (0, 0, 0)
    arm = track([(0, Z), (0.4, (-172, -10, 18), "out"), (0.6, (-168, -10, 18)), (0.85, (-70, -20, 8), "in"),
                 (1.15, (-40, 0, 4)), (L, Z)])
    hd = track([(0, Z), (0.4, (8, 0, 0)), (0.6, (14, 0, 0)), (0.85, (20, 0, 0), "in"), (1.0, (-18, 0, 0), "back"),
                (1.3, (-12, 0, 0)), (L, Z)])
    bod = track([(0, Z), (0.4, (4, 0, 0)), (0.85, (12, 0, 0), "in"), (1.0, (-8, 0, 0), "back"), (L, Z)])
    arml = track([(0, Z), (0.85, (0, 0, -6)), (1.0, (-14, 0, -38), "back"), (1.3, (-12, 0, -34)), (L, Z)])

    def fn(t):
        d = {}
        put(d, "right_arm", rot=arm(t))
        put(d, "left_arm", rot=arml(t))
        put(d, "head", rot=hd(t))
        put(d, "body", rot=bod(t))
        k = max(0.0, min(1.0, (t - 0.85) / 0.15)) * (1.0 if t < 1.3 else max(0.0, (L - t) / 0.3))
        put(d, "root", pos=(0, -0.8 * k, 0))
        return d
    return replace_clip(m, anims, "misc.release", "release", L, False, fn)


@npc("visored_shinji")
def build():
    m = NpcModel("visored_shinji", scale=0.95).build_rig()
    return shinji(m)
