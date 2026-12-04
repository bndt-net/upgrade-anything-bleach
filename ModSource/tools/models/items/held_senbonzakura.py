"""senbonzakura: Byakuya's Shikai "Scatter" - the hilt with its square four-window tsuba and lilac wrap, the
blade breaking up a third of the way along into a stream of cherry-blossom petals (a thousand tiny
blades) that keeps the blade's line and spreads toward where the tip would be. 1.0 m incl. the petals."""
import numpy as np

import heldkit as hk
import palettes as pl
import swordparts as sp
from heldkit import Mat

ID = "senbonzakura"
BLADE_LEN = 26.0
STUB = 8.5


def build():
    m = hk.HeldModel(ID, 128)
    mats = sp.katana_mats(pl.LILAC, pl.CLOTH, fitting=pl.BRONZE)
    L = sp.katana(m, mats, blade_len=BLADE_LEN, stub=STUB, curve=0.9, hilt_len=9.4,
                  guard=lambda m_, b, y0, y1: sp.guard_windows(2.5, 0.55)(m_, b, y0, y1, mats["fit"], mats["fit_dk"]))
    # broken-off end of the stub: a few loose shards just leaving the steel
    shard = Mat("shard", pl.STEEL, tone=2.0, noise=0.1, hl=1.2)
    p1 = Mat("petal", pl.PETAL, tone=1.6, noise=0.1, hl=0.6, rim=0.4, light=0.4, ao=0.2, emit=6)
    p2 = Mat("petal2", pl.PINK, tone=2.4, noise=0.1, hl=0.6, rim=0.4, light=0.4, ao=0.2, emit=6)
    p3 = Mat("petal3", pl.PETAL, tone=0.8, noise=0.1, hl=0.5, rim=0.3, light=0.3, ao=0.2, emit=6)
    rng = np.random.default_rng(7)
    pts, sh = [], []
    n = 46
    for i in range(n):
        f = (i + 0.5) / n
        s = STUB + 0.5 + f * (BLADE_LEN + 3.0 - STUB)
        spread = 0.6 + 3.6 * f ** 1.2
        off = rng.normal(0, 1, 3) * np.array([spread, 0.5, spread * 0.8])
        x = -0.9 * (s / BLADE_LEN) ** 2           # follows the sori
        pts.append((8.0 + x + off[0], L.BLADE0 + s + off[1], 8.0 + off[2]))
    for i in range(5):
        sh.append((8.0 + rng.normal(0, 0.5), L.BLADE0 + STUB + 0.6 + i * 0.7, 8.0 + rng.normal(0, 0.3)))
    sp.petals(m, sh, [shard], size=(0.7, 0.9, 0.12), seed=3)
    sp.petals(m, pts, [p1, p2, p3], size=(1.2, 0.9, 0.14), seed=11)
    hk.sword_display(m, L.GRIP, span=(L.POMMEL, L.BLADE0 + BLADE_LEN))
    return m
