"""shinso_sealed: Gin's sealed sword - a plain wakizashi (0.6 m) with the silver four-ring tsuba and a pale wrap."""
import heldkit as hk
import palettes as pl
import swordparts as sp

ID = "shinso_sealed"


def build():
    m = hk.HeldModel(ID, 128)
    mats = sp.katana_mats(pl.SHINSO_BLUE, pl.CLOTH, fitting=pl.SILVER, fit_tone=3.0)
    L = sp.katana(m, mats, blade_len=17.0, width=2.3, width_tip=1.9, thick=0.68, curve=0.6, segs=7, hilt_len=6.6,
                  rings=4, kissaki=(0.14, 3, 1.7),
                  guard=lambda m_, b, y0, y1: sp.guard_quatrefoil(1.5, 0.85, 0.34)(m_, b, y0, y1, mats["fit"],
                                                                                    mats["fit_dk"]))
    hk.sword_display(m, L.GRIP, span=(L.POMMEL, L.TIP))
    return m
