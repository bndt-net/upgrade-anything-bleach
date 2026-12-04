"""zanka_no_tachi: Yamamoto's Bankai - every flame drawn into the blade: a plain, thin, scorched katana, charred
black with ash-grey edge and ember flecks, a soot-dark guard and a burnt purple wrap; a few embers drift off it.
Katana length (1.0 m). The embers glow (light_emission)."""
import numpy as np

import heldkit as hk
import palettes as pl
import swordparts as sp
from heldkit import Mat

ID = "zanka_no_tachi"


def build():
    m = hk.HeldModel(ID, 128)
    mats = sp.katana_mats(pl.PURPLE_WRAP, pl.CHAR, fitting=pl.CHAR, blade=pl.CHAR, edge=pl.SEKKI, fit_tone=2.0)
    mats["wrap"] = pl.PURPLE_WRAP[3:] + pl.CHAR[4:]
    for k in ("spine", "flat"):
        mats[k].pattern = pl.speckle(0.07, 1.3, 2.2)
        mats[k].alts = [pl.EMBER]
    mats["spine"].tone = 3.4
    mats["flat"].tone = 2.6
    mats["ha"].ramp = pl.CHAR
    mats["ha"].tone = 1.4
    mats["ha"].alts = [pl.SEKKI[3:]]
    mats["edge"].tone = 3.0
    L = sp.katana(m, mats, blade_len=26.0, width=2.3, width_tip=1.8, thick=0.66, thick_tip=0.5, curve=1.0,
                  hilt_len=9.4, guard=lambda m_, b, y0, y1: sp.guard_oval(2.1, 1.7, 3)(m_, b, y0, y1, mats["fit"],
                                                                                         mats["fit_dk"]))
    ember = Mat("ember", pl.EMBER, tone=1.2, noise=0.1, hl=0.3, rim=0.2, ao=0, light=0.2, emit=15)
    ember2 = Mat("ember2", pl.FLAME, tone=2.4, noise=0.1, hl=0.3, rim=0.2, ao=0, light=0.2, emit=15)
    rng = np.random.default_rng(12)
    for i in range(9):
        s = rng.uniform(4, 27)
        p = (8.0 + rng.uniform(-2.8, 1.2), L.BLADE0 + s, 8.0 + rng.uniform(-1.8, 1.8))
        r = rng.uniform(0.15, 0.28)
        m.box((p[0] - r, p[1] - r, p[2] - r), (p[0] + r, p[1] + r * 1.6, p[2] + r), ember if i % 2 else ember2,
              None, "ember")
    hk.sword_display(m, L.GRIP, span=(L.POMMEL, L.TIP))
    return m
