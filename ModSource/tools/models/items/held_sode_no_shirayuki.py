"""sode_no_shirayuki: Rukia's Shikai, "the most beautiful Zanpakuto in Soul Society" - everything turns pure
white: a straight white blade, a white hilt, a round open ring for a guard and a long white ribbon flowing
from the pommel. 1.05 m (heldkit.LENGTHS), the ribbon extra."""
import heldkit as hk
import palettes as pl
import swordparts as sp
from heldkit import F, Mat

ID = "sode_no_shirayuki"


def build():
    m = hk.HeldModel(ID, 128)
    mats = sp.katana_mats(pl.SNOW, pl.WHITE_BLADE, fitting=pl.WHITE_BLADE, blade=pl.WHITE_BLADE, edge=pl.SNOW,
                          ha_alt=pl.SNOW, fit_tone=1.6)
    mats["spine"].tone = 2.6
    L = sp.katana(m, mats, blade_len=27.0, width=2.5, width_tip=2.1, curve=0.35, hilt_len=9.0,
                  guard=lambda m_, b, y0, y1: sp.guard_ring(2.6, 0.75, 10, 1.25)(m_, b, y0, y1, mats["fit"],
                                                                                   mats["fit_dk"]))
    # ---- the ribbon: knotted at the pommel, flowing out toward the edge side (down when held edge down)
    rib = Mat("ribbon", pl.SNOW, tone=1.4, noise=0.12, hl=0.9, rim=0.9, light=0.7,
              pattern=pl.bands_along_y(3.0, 0.1, 0.6))
    b = L.base
    m.octagon(b, L.POMMEL - 0.4, L.POMMEL + 0.5, 0.8, rib, "knot")
    fr = b @ F((0.4, L.POMMEL - 0.1, 0), rz=78, rx=-4)
    sp.ribbon(m, fr, [1.9, 1.9, 1.8, 1.8, 1.7, 1.7, 1.6, 1.6, 1.5, 1.5, 1.4, 1.4], 1.35, 0.9, 0.2, rib,
              bend=(4, -9, -5), wave=11)
    hk.sword_display(m, L.GRIP, span=(L.POMMEL, L.TIP))
    return m
