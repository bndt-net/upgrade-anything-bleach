"""senbonzakura_sealed: Byakuya's sealed sword - a plain katana (1.0 m), lilac wrap, the bronze square tsuba
with four windows. Palette from the sprite (weapons.senbonzakura_sealed)."""
import heldkit as hk
import palettes as pl
import swordparts as sp

ID = "senbonzakura_sealed"


def build():
    m = hk.HeldModel(ID, 128)
    mats = sp.katana_mats(pl.LILAC, pl.CLOTH, fitting=pl.BRONZE)
    L = sp.katana(m, mats, blade_len=26.0, curve=1.0, hilt_len=9.4,
                  guard=lambda m_, b, y0, y1: sp.guard_windows(2.5, 0.55)(m_, b, y0, y1, mats["fit"], mats["fit_dk"]))
    hk.sword_display(m, L.GRIP, span=(L.POMMEL, L.TIP))
    return m
