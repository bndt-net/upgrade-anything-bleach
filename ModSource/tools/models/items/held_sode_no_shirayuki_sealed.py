"""sode_no_shirayuki_sealed: Rukia's sealed sword - an ordinary katana (1.0 m) with a deep red wrap over white
ray skin and a squared, rounded gold tsuba. Palette from the sprite (weapons.sode_no_shirayuki_sealed)."""
import heldkit as hk
import palettes as pl
import swordparts as sp

ID = "sode_no_shirayuki_sealed"


def squared(m, b, y0, y1, mat, mat_dk):
    m.box((-2.3, y0, -1.75), (2.3, y1, 1.75), mat, b, "tsuba")
    m.box((-1.85, y0, -2.2), (1.85, y1, 2.2), mat, b, "tsuba")
    m.ellipse_disc(b, y1, y1 + 0.12, 1.5, 1.0, mat_dk, steps=2, name="seppa")


def build():
    m = hk.HeldModel(ID, 128)
    mats = sp.katana_mats(pl.MAROON, pl.CLOTH, fitting=pl.GOLD, fit_tone=2.0)
    L = sp.katana(m, mats, blade_len=26.0, curve=1.0, hilt_len=9.2,
                  guard=lambda m_, b, y0, y1: squared(m_, b, y0, y1, mats["fit"], mats["fit_dk"]))
    hk.sword_display(m, L.GRIP, span=(L.POMMEL, L.TIP))
    return m
