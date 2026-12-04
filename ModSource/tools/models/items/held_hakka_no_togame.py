"""hakka_no_togame: Rukia's Bankai, absolute zero - Sode no Shirayuki frozen through: the white blade cased in
blue ice with crystal spikes growing off back and edge, frost on the ring guard, the ribbon frozen stiff, and
ice motes hanging in the air around it. 1.05 m sword (heldkit.LENGTHS)."""
import numpy as np

import heldkit as hk
import palettes as pl
import swordparts as sp
from heldkit import F, Mat

ID = "hakka_no_togame"


def build():
    m = hk.HeldModel(ID, 128)
    mats = sp.katana_mats(pl.SNOW, pl.ICE, fitting=pl.ICE, blade=pl.ICE, edge=pl.SNOW, ha_alt=pl.WHITE_BLADE,
                          fit_tone=2.0, emit=3)
    mats["spine"].ramp = pl.ICE_DEEP
    L = sp.katana(m, mats, blade_len=27.0, width=2.7, width_tip=2.2, thick=0.9, curve=0.35, hilt_len=9.0,
                  guard=lambda m_, b, y0, y1: sp.guard_ring(2.7, 0.8, 10, 1.3)(m_, b, y0, y1, mats["fit"],
                                                                                  mats["fit_dk"]))
    cr = Mat("crystal", pl.ICE_DEEP, tone=1.6, noise=0.1, hl=1.3, rim=0.8, light=0.5, emit=4)
    cr2 = Mat("crystal2", pl.ICE, tone=2.4, noise=0.1, hl=1.3, rim=0.8, light=0.5, emit=4)
    mote = Mat("mote", pl.SNOW, tone=0.6, noise=0.05, hl=0.4, rim=0.2, ao=0, emit=8)
    rng = np.random.default_rng(4)
    for i in range(9):
        s = 3.0 + i * 2.6
        x = -0.35 * (s / 27.0) ** 2
        side = -1 if i % 2 == 0 else 1
        f = F((8.0 + x + side * 1.0, L.BLADE0 + s, 8.0 + rng.uniform(-0.3, 0.3)),
              rz=side * -(38 + rng.uniform(-10, 10)), rx=rng.uniform(-20, 20))
        sp.crystal(m, f, 2.6 + rng.uniform(0, 1.6) - 0.08 * i, 0.5, cr if i % 3 else cr2)
    # frozen ribbon: a stiff, short curl of ice
    rib = Mat("ribbon", pl.ICE, tone=1.6, noise=0.12, hl=1.0, rim=0.8, pattern=pl.bands_along_y(2.0, 0.15, 0.7))
    b = L.base
    m.octagon(b, L.POMMEL - 0.4, L.POMMEL + 0.5, 0.85, rib, "knot")
    fr = b @ F((0.4, L.POMMEL - 0.1, 0), rz=78, rx=-4)
    sp.ribbon(m, fr, [1.8, 1.8, 1.7, 1.7, 1.6, 1.5], 1.3, 0.9, 0.24, rib, bend=(6, -10, -4), wave=10)
    # ice motes
    for i in range(10):
        s = rng.uniform(2, 28)
        p = (8.0 + rng.uniform(-3.5, 3.5), L.BLADE0 + s, 8.0 + rng.uniform(-3.0, 3.0))
        r = rng.uniform(0.18, 0.32)
        m.box((p[0] - r, p[1] - r, p[2] - r), (p[0] + r, p[1] + r, p[2] + r), mote, F(ry=45), "mote")
    hk.sword_display(m, L.GRIP, span=(L.POMMEL, L.TIP))
    return m
