"""sode_no_shirayuki: Rukia's Shikai, "the most beautiful Zanpakuto in Soul Society" - everything turns pure white:
a straight white blade, a white hilt, a round open ring for a guard and a long white ribbon flowing from the pommel.
Pure white must still read as made of something, so every part is drawn with hard pale-blue shadow steps:
  * blade: white back, a thin ice-blue ridge line, a white flat with crisp frost glints (single bright ice-blue
    texels), a pale-blue bevel and a glowing white edge;
  * guard: a thick white ring with a blue-shadowed inner rim on four spokes;
  * hilt: white wrap with pale-blue diamonds;
  * ribbon: a long strip with ice-blue hems on both sides, knotted at the pommel and flowing in a loose S, twisting
    as it goes so the flat and the hem alternate.
1.05 m (heldkit.LENGTHS), the ribbon extra. Glows: the edge (light_emission 7) and the frost glints with the blade."""
import heldkit as hk
import palettes as pl
import soulblade_parts as sb
import swordparts as sp
from heldkit import F, Mat

ID = "sode_no_shirayuki"


def build():
    m = hk.HeldModel(ID, 128)
    glint = pl.speckle(0.05, 4.1, 2.5, alt=1, dark=1.4)
    back = Mat("back", pl.WHITE_BLADE, tone=2.6, noise=0.0, hl=1.6, rim=1.4, light=0.5)
    ridge = Mat("ridge", pl.ICE, tone=4.0, noise=0.0, hl=1.2, rim=1.0, light=0.4)
    flat = Mat("flat", pl.WHITE_BLADE, tone=0.5, noise=0.0, hl=1.0, rim=1.4, light=0.5, pattern=glint,
               alts=[sb.ICE_GLOW], emit=3)
    bevel = Mat("bevel", pl.SNOW, tone=3.0, noise=0.0, hl=1.2, rim=1.0, light=0.5, pattern=glint, alts=[sb.ICE_GLOW],
                emit=3)
    edge = Mat("edge", sb.FROST, tone=0.6, noise=0.0, hl=0.4, rim=0.8, light=0.2, emit=7)
    mats = sp.katana_mats(pl.SNOW, pl.ICE, fitting=pl.WHITE_BLADE, fit_tone=1.4)
    mats["fit"].rim, mats["fit"].hl, mats["fit"].noise = 1.8, 1.4, 0.0
    mats["fit_dk"] = Mat("fit_dk", pl.SNOW, tone=4.2, noise=0.0, hl=1.0, rim=1.2)
    mats["cord"] = pl.SNOW
    strips = [(0.18, 0.9, back), (0.28, 1.0, ridge), (0.62, 0.84, flat), (0.84, 0.5, bevel), (1.0, 0.22, edge)]
    L = sp.katana(m, mats, blade_len=27.0, width=2.5, width_tip=2.1, curve=0.35, hilt_len=9.0, strips=strips,
                  kissaki=(0.12, 5, 1.6),
                  guard=lambda m_, b, y0, y1: sp.guard_ring(2.7, 0.85, 10, 1.25)(m_, b, y0 - 0.1, y1 + 0.1,
                                                                                   mats["fit"], mats["fit_dk"]))
    # ---- the ribbon: knotted at the pommel, flowing out toward the edge side (down when held edge down)
    rib = Mat("ribbon", pl.SNOW, tone=0.9, noise=0.0, hl=0.8, rim=1.4, light=0.8, pattern=sb.hem(0.22, 1),
              alts=[pl.ICE])
    knot = Mat("knot", pl.SNOW, tone=1.6, noise=0.0, hl=1.0, rim=1.4, light=0.6,
               pattern=sb.diag_wrap(0.7, 0.2, 1.4))
    b = L.base
    m.octagon(b, L.POMMEL - 0.5, L.POMMEL + 0.55, 0.85, knot, "knot")
    # a short bow loop above the knot
    for s in (-1, 1):
        lf = b @ F((s * 0.5, L.POMMEL + 0.1, 0), rz=s * 55)
        sb.flowing_ribbon(m, lf, [1.2, 1.0], 0.9, 0.8, 0.18, rib, [(0, s * -70)], name="bow")
    fr = b @ F((0.5, L.POMMEL - 0.3, 0), rz=76, rx=-6)
    sb.flowing_ribbon(m, fr, [2.0, 2.0, 1.9, 1.9, 1.8, 1.8, 1.7, 1.7, 1.6, 1.6, 1.5, 1.5, 1.4],
                      2.2, 1.3, 0.2, rib,
                      bends=[(-14, 10), (-18, 12), (-10, 8), (8, -6), (18, -14), (16, -16), (6, -8), (-10, 6),
                             (-18, 14), (-14, 12), (-4, 4), (10, -6), (0, 0)],
                      twists=[0, 20, 24, 14, -8, -22, -26, -10, 14, 24, 18, 0, 0])
    hk.sword_display(m, L.GRIP, span=(L.POMMEL, L.TIP))
    return m
