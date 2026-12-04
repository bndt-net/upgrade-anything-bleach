"""bokken: the Academy's wooden practice sword - a one-piece curved oak katana (1.0 m), plain grip, a black
ring tsuba pushed on at the hilt. Palette from the sprite (items.bokken)."""
import heldkit as hk
import palettes as pl
import swordparts as sp
from heldkit import Mat

ID = "bokken"


def build():
    m = hk.HeldModel(ID, 128)
    w = lambda n, t: Mat(n, pl.WOOD_PALE, tone=t, noise=0.2, streak=0.6, hl=1.1, rim=0.8)
    mats = {"spine": w("spine", 3.6), "flat": w("flat", 2.6), "ha": w("ha", 2.0), "edge": w("edge", 1.6),
            "fit": Mat("fit", pl.BLACKS, tone=2.2, noise=0.15, hl=1.2, rim=0.5),
            "fit_dk": Mat("fit_dk", pl.BLACKS, tone=3.4, noise=0.15, hl=1.0, rim=0.5),
            "wrap": pl.WOOD_PALE[1:], "same": pl.WOOD_PALE[1:], "cord": pl.WOOD_PALE}
    L = sp.katana(m, mats, blade_len=26.0, width=2.7, width_tip=2.3, thick=1.2, thick_tip=0.9, curve=1.1,
                  hilt_len=9.6, rings=0, habaki=False, kashira=False, kissaki=(0.1, 4, 1.5),
                  guard=lambda m_, b, y0, y1: sp.guard_ring(1.9, 0.9, 8, 1.2)(m_, b, y0, y1, mats["fit"],
                                                                                 mats["fit_dk"]))
    m.octagon(L.base, L.HILT0 - 0.4, L.HILT0 + 0.2, 0.9, w("butt", 3.2), "butt")
    hk.sword_display(m, L.GRIP, span=(L.HILT0 - 0.4, L.TIP))
    return m
