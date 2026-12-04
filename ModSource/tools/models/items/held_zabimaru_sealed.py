"""zabimaru_sealed: Renji's sealed sword - a katana (1.0 m) with a red wrap and the rectangular bronze guard
with jagged ends (the same guard as the Shikai, held_zabimaru.jagged_guard)."""
import heldkit as hk
import palettes as pl
import swordparts as sp
from held_zabimaru import jagged_guard

ID = "zabimaru_sealed"


def build():
    m = hk.HeldModel(ID, 128)
    mats = sp.katana_mats(pl.RENJI_WRAP, pl.DARK, fitting=pl.BRONZE, fit_tone=2.0)
    L = sp.katana(m, mats, blade_len=26.0, curve=1.1, hilt_len=9.2,
                  guard=lambda m_, b, y0, y1: jagged_guard(m_, b, y0, y1, mats["fit"], mats["fit_dk"]))
    hk.sword_display(m, L.GRIP, span=(L.POMMEL, L.TIP))
    return m
