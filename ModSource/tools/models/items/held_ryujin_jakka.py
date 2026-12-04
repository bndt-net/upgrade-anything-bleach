"""ryujin_jakka: Yamamoto's Shikai "Reduce all creation to ash" - a katana with a purple-wrapped hilt and a dark
guard whose blade is wrapped in flame: a white-hot core and layered tongues of fire licking up both sides and
both flats, swept toward the tip. 1.1 m sword (heldkit.LENGTHS), the flames extra. Flames glow (light_emission)."""
import numpy as np

import heldkit as hk
import palettes as pl
import swordparts as sp
from heldkit import F, Mat

ID = "ryujin_jakka"
BLADE_LEN = 26.5


def build():
    m = hk.HeldModel(ID, 128)
    hot = Mat("hot", pl.FLAME, tone=1.4, noise=0.15, streak=0.3, hl=0.6, rim=0.3, light=0.25, ao=0.2, emit=15)
    mats = sp.katana_mats(pl.PURPLE_WRAP, pl.LILAC, fitting=pl.DARK, blade=pl.FLAME, edge=pl.FLAME, emit=15,
                          fit_tone=1.2)
    for k, t in (("spine", 2.6), ("flat", 1.8), ("ha", 1.2), ("edge", 0.6)):
        mats[k].tone = t
        mats[k].light = 0.3
    mats["ha"].pattern = None
    L = sp.katana(m, mats, blade_len=BLADE_LEN, width=2.6, curve=1.0, hilt_len=9.4,
                  guard=lambda m_, b, y0, y1: sp.guard_oval(2.5, 2.0, 4)(m_, b, y0, y1, mats["fit"], mats["fit_dk"]))
    outer = Mat("f_out", pl.FLAME_RED, tone=2.2, noise=0.2, hl=0.4, rim=0.3, light=0.25, ao=0.1, emit=15)
    mid = Mat("f_mid", pl.FLAME, tone=4.2, noise=0.2, hl=0.4, rim=0.3, light=0.25, ao=0.1, emit=15)
    inner = Mat("f_in", pl.FLAME, tone=2.2, noise=0.15, hl=0.4, rim=0.3, light=0.25, ao=0.1, emit=15)
    tipc = Mat("f_tip", pl.FLAME, tone=3.2, noise=0.15, hl=0.4, rim=0.3, light=0.25, ao=0.1, emit=15)
    rng = np.random.default_rng(5)
    # tongues of fire from the blade: around it (spine, edge and both flats), leaning toward the tip
    stations = 11
    for i in range(stations):
        f = (i + 0.3) / stations
        s = 0.8 + f * (BLADE_LEN - 2.0)
        x = -1.0 * (s / BLADE_LEN) ** 2
        p = (8.0 + x, L.BLADE0 + s, 8.0)
        size = 1.05 - 0.4 * f
        sides = ["spine", "edge"] + (["flat+"] if i % 2 == 0 else ["flat-"])
        for side in sides:
            Lg = (5.2 + rng.uniform(-1.4, 1.8)) * size
            w = (2.1 + rng.uniform(-0.4, 0.5)) * size
            if side == "spine":
                fr = F((p[0] - 0.9, p[1], p[2] + rng.uniform(-0.3, 0.3)), rz=28 + rng.uniform(-8, 10))
                curl = -9
            elif side == "edge":
                fr = F((p[0] + 0.9, p[1], p[2] + rng.uniform(-0.3, 0.3)), rz=-24 + rng.uniform(-10, 8))
                curl = 9
            else:
                sz = 1 if side == "flat+" else -1
                fr = F((p[0] + rng.uniform(-0.6, 0.6), p[1], p[2] + sz * 0.3), rx=sz * 30 + rng.uniform(-8, 8),
                       rz=rng.uniform(-12, 12))
                curl = 0
                Lg *= 0.8
            sp.tongue(m, fr, Lg, w, [outer, mid, inner], curl=curl, steps=3, thick=w * 0.6)
    # licking flame over the point
    fr = F((8.0 - 1.0, L.TIP - 1.0, 8.0), rz=8)
    sp.tongue(m, fr, 4.0, 1.6, [outer, mid, tipc], curl=-10, steps=3)
    hk.sword_display(m, L.GRIP, span=(L.POMMEL, L.TIP))
    return m
