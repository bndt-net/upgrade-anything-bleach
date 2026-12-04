"""suzumebachi_sealed: Soi Fon's sealed sword - a short wakizashi (0.55 m) with a gold-yellow wrap over black and a
small black guard. Palette from the sprite (weapons.suzumebachi_sealed)."""
import heldkit as hk
import palettes as pl
import swordparts as sp

ID = "suzumebachi_sealed"


def build():
    m = hk.HeldModel(ID, 128)
    mats = sp.katana_mats(pl.GOLD_WRAP, pl.BLACKS, fitting=pl.BLACKS, fit_tone=1.6)
    L = sp.katana(m, mats, blade_len=15.5, width=2.2, width_tip=1.8, thick=0.66, curve=0.5, segs=6, hilt_len=6.8,
                  rings=4, kissaki=(0.15, 3, 1.7),
                  guard=lambda m_, b, y0, y1: sp.guard_oval(1.7, 1.4, 3)(m_, b, y0, y1, mats["fit"], mats["fit_dk"]))
    hk.sword_display(m, L.GRIP, span=(L.POMMEL, L.TIP))
    return m
