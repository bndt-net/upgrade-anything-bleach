"""kamishini_no_yari: Gin's Bankai - Shinso's short blade shining silver-white (it stretches 13 km in an instant
and turns to dust), the clover guard pale blue, motes of the dust trailing off the point. 0.6 m held.
The blade and dust glow (light_emission)."""
import numpy as np

import heldkit as hk
import palettes as pl
import swordparts as sp
from heldkit import Mat

ID = "kamishini_no_yari"


def build():
    m = hk.HeldModel(ID, 128)
    mats = sp.katana_mats(pl.SHINSO_BLUE, pl.CLOTH, fitting=pl.SHINSO_BLUE, blade=pl.SHINSO_BLUE,
                          edge=pl.EDGE, ha_alt=pl.EDGE, fit_tone=2.4, emit=12)
    for k, t in (("spine", 2.6), ("flat", 1.6), ("ha", 1.0), ("edge", 0.6)):
        mats[k].tone = t
        mats[k].light = 0.3
    L = sp.katana(m, mats, blade_len=17.0, width=2.1, width_tip=1.7, thick=0.6, curve=0.4, segs=7, hilt_len=6.6,
                  rings=4, kissaki=(0.14, 3, 1.7),
                  guard=lambda m_, b, y0, y1: sp.guard_quatrefoil(1.5, 0.85, 0.34)(m_, b, y0, y1, mats["fit"],
                                                                                    mats["fit_dk"]))
    dust = Mat("dust", pl.SHINSO_BLUE, tone=1.0, noise=0.1, hl=0.3, rim=0.2, ao=0, light=0.2, emit=14)
    rng = np.random.default_rng(21)
    for i in range(12):
        f = i / 12
        p = (8.0 + rng.normal(0, 0.6 + 1.2 * f), L.TIP - 3.0 + f * 9.0, 8.0 + rng.normal(0, 0.5 + 1.0 * f))
        r = 0.3 - 0.15 * f
        m.box((p[0] - r, p[1] - r, p[2] - r), (p[0] + r, p[1] + r, p[2] + r), dust, None, "dust")
    hk.sword_display(m, L.GRIP, span=(L.POMMEL, L.TIP))
    return m
