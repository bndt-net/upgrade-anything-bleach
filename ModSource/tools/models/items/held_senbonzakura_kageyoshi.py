"""senbonzakura_kageyoshi: Byakuya's Bankai - the blade reformed out of the petal storm, glowing pink from end
to end, pink panes in the four windows of the tsuba, and a spiral of petals still circling it. 1.0 m.
The blade, panes and petals glow (light_emission)."""
import math

import numpy as np

import heldkit as hk
import palettes as pl
import swordparts as sp
from heldkit import Mat

ID = "senbonzakura_kageyoshi"


def build():
    m = hk.HeldModel(ID, 128)
    mats = sp.katana_mats(pl.LILAC, pl.CLOTH, fitting=pl.BRONZE, blade=pl.PINK_GLOW, edge=pl.PINK_GLOW,
                          ha_alt=pl.PINK_GLOW, emit=13)
    for k, t in (("spine", 4.2), ("flat", 2.6), ("ha", 1.6), ("edge", 0.6)):
        mats[k].tone = t
        mats[k].light = 0.3
    mats["ha"].pattern = None
    pane = Mat("pane", pl.PINK_GLOW, tone=3.0, noise=0.1, hl=0.4, light=0.2, emit=12)
    L = sp.katana(m, mats, blade_len=26.0, curve=0.9, hilt_len=9.4,
                  guard=lambda m_, b, y0, y1: sp.guard_windows(2.5, 0.55, pane)(m_, b, y0, y1, mats["fit"],
                                                                                 mats["fit_dk"]))
    p1 = Mat("petal", pl.PETAL, tone=1.4, noise=0.1, hl=0.5, rim=0.4, light=0.3, ao=0.1, emit=10)
    p2 = Mat("petal2", pl.PINK, tone=2.2, noise=0.1, hl=0.5, rim=0.4, light=0.3, ao=0.1, emit=10)
    rng = np.random.default_rng(9)
    pts = []
    n = 26
    for i in range(n):
        f = i / n
        a = f * 4.2 * math.pi
        r = 2.4 + 1.4 * f + rng.uniform(-0.4, 0.4)
        pts.append((8.0 + r * math.cos(a), L.BLADE0 + 1.0 + f * 26.0, 8.0 + r * math.sin(a)))
    sp.petals(m, pts, [p1, p2], size=(1.1, 0.85, 0.14), seed=5)
    hk.sword_display(m, L.GRIP, span=(L.POMMEL, L.TIP))
    return m
