"""suzumebachi_sealed: Soi Fon's sealed sword - a short wakizashi (0.55 m) with a hilt like a Chinese dao's: a
bright yellow wrap with black diamond windows, a small black oval guard, a black pommel cap with an open ring and a
short yellow cord hanging from it; a plain steel blade. Hornet colours, no glow."""
import heldkit as hk
import palettes as pl
import swordparts as sp
import setb_parts as sb
from heldkit import F, Mat

ID = "suzumebachi_sealed"
CLOSE_VIEW = (35.0, -24.0, -48.0)


def build():
    m = hk.HeldModel(ID, 128)
    mats = sp.katana_mats(pl.GOLD_WRAP, pl.BLACKS[2:], fitting=pl.BLACKS, fit_tone=1.8)
    mats["wrap"] = pl.GOLD_WRAP[1:]
    mats["cord"] = pl.GOLD_WRAP[1:]
    sb.crisp(mats)
    L = sp.katana(m, mats, blade_len=15.5, width=2.2, width_tip=1.8, thick=0.64, thick_tip=0.5, curve=0.45, segs=6,
                  hilt_len=6.8, rings=4, kissaki=(0.15, 4, 1.7),
                  guard=lambda m_, b, y0, y1: sp.guard_oval(2.0, 1.45, 3)(m_, b, y0, y1, mats["fit"], mats["fit_dk"]))
    # dao pommel: an open ring off the cap, a short yellow cord through it
    black = Mat("ring", pl.BLACKS, tone=1.6, noise=0.03, hl=1.5, rim=0.6)
    cord = Mat("tassel", pl.GOLD_WRAP, tone=2.0, noise=0.03, hl=0.8, rim=0.7)
    rf = L.base @ F((0, L.POMMEL - 1.0, 0))
    for k in range(8):
        a = 45 * k
        f = rf @ F(rz=a) @ F((0, 1.05, 0))
        m.box((-0.47, -0.2, -0.2), (0.47, 0.2, 0.2), black, f, "pommel_ring")
    hang = rf @ F((0.0, -1.05, 0), rz=150)
    sp.ribbon(m, hang, [0.9, 0.9, 0.8], 0.3, 0.26, 0.26, cord, bend=(10, 0, 0), wave=0, name="tassel")
    hk.sword_display(m, L.GRIP, span=(L.POMMEL - 2.2, L.TIP))
    return m
