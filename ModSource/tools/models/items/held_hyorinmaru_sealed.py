"""hyorinmaru_sealed: Toshiro's sealed sword - a long katana (1.2 m, carried across his back) with the bronze
four-pointed star guard and the light-blue wrap with white diamonds; no chain until released."""
import heldkit as hk
import palettes as pl
import swordparts as sp
from held_hyorinmaru import star_guard
from heldkit import F, Mat

ID = "hyorinmaru_sealed"


def build():
    m = hk.HeldModel(ID, 128)
    mats = sp.katana_mats(pl.HYO_WRAP, pl.HYO_SAME, fitting=pl.BRONZE, fit_tone=2.1)
    bronze_hi = Mat("bronze_hi", pl.BRONZE, tone=1.2, noise=0.18, hl=1.2, rim=0.8)
    L = sp.katana(m, mats, blade_len=29.0, width=2.5, width_tip=2.0, thick=0.74, curve=1.1, hilt_len=8.6, rings=5,
                  guard=lambda m_, b, y0, y1: star_guard(m_, b @ F(ry=45), y0, y1, mats["fit"], bronze_hi))
    hk.sword_display(m, L.GRIP, span=(L.POMMEL, L.TIP), fp_rot=(0, 105, 18), fp_nudge=(0, 1.5, 0))
    return m
