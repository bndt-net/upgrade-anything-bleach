"""asauchi: the nameless blade every Soul Reaper starts with - a plain katana (1.0 m), navy cord wrap over
white ray skin, a small round gold tsuba. Palette from the sprite (weapons.asauchi)."""
import heldkit as hk
import palettes as pl
import swordparts as sp

ID = "asauchi"


def build():
    m = hk.HeldModel(ID, 128)
    mats = sp.katana_mats(pl.NAVY, pl.CREAM, fitting=pl.GOLD)
    L = sp.katana(m, mats, blade_len=26.0, hilt_len=9.4, curve=1.1,
                  guard=lambda m_, b, y0, y1: sp.guard_oval(2.2, 2.0, 4)(m_, b, y0, y1, mats["fit"], mats["fit_dk"]))
    hk.sword_display(m, L.GRIP, span=(L.POMMEL, L.TIP))
    return m
