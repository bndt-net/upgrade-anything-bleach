"""sekkiseki_dagger: a short dagger knapped from Sekkiseki, the spirit-sealing stone (0.36 m) - a leaf-shaped pale
grey blade with a ridge down the middle and flake scars on both faces (tilted facets, each edged by a crisp darker
line), a dark steel crossguard, a leather cord grip and a stone pommel. No glow."""
import numpy as np

import heldkit as hk
import palettes as pl
from heldkit import F, Mat

ID = "sekkiseki_dagger"
CX, CZ = 8.0, 8.0
GRIP = (CX, -4.0, CZ)


def build():
    m = hk.HeldModel(ID, 128)
    stone = Mat("stone", pl.SEKKI, tone=3.2, noise=0.03, hl=1.4, rim=1.0)
    facet = Mat("facet", pl.SEKKI, tone=2.3, noise=0.03, hl=1.6, rim=1.4)
    ridge = Mat("ridge", pl.SEKKI, tone=1.6, noise=0.03, hl=1.6, rim=1.0)
    edge = Mat("edge", pl.SEKKI, tone=1.2, noise=0.0, hl=1.0, rim=0.8)
    steel = Mat("steel", pl.BLACK_STEEL, tone=2.4, noise=0.03, hl=1.5, rim=0.6)
    leather = Mat("leather", pl.LEATHER, tone=2.4, noise=0.03, hl=0.9, rim=0.6, pattern=pl.cord_twist(CX, CZ, 1.8))
    base = hk.Frame(t=(CX, 0, CZ))
    # leaf blade: widening then tapering in steps
    prof = [(0.0, 1.6, 1.0), (1.6, 3.2, 1.25), (3.2, 5.0, 1.3), (5.0, 6.6, 1.15), (6.6, 8.0, 0.9), (8.0, 9.2, 0.6),
            (9.2, 10.2, 0.32)]
    for (y0, y1, hw) in prof:
        m.box((-hw, y0, -0.22), (hw, y1 + 0.02, 0.22), edge, base, "blade")
        m.box((-hw * 0.72, y0, -0.36), (hw * 0.72, y1 + 0.02, 0.36), stone, base, "blade")
        m.box((-0.18, y0, -0.46), (0.18, y1 + 0.02, 0.46), ridge, base, "ridge")
    # flake scars: tilted facets on both faces, alternating sides of the ridge
    rng = np.random.default_rng(3)
    for i, (y, hw) in enumerate(((1.2, 1.1), (2.8, 1.25), (4.3, 1.28), (5.8, 1.1), (7.2, 0.8), (8.5, 0.5))):
        for zs in (-1, 1):
            for xs in (-1, 1):
                if (i + (xs > 0) + (zs > 0)) % 2:
                    continue
                f = base @ F((xs * hw * 0.42, y, zs * 0.35), ry=-xs * zs * 7, rz=xs * rng.uniform(6, 14))
                m.box((-hw * 0.26, -0.5, -0.04), (hw * 0.26, 0.5, 0.04), facet, f, "flake")
    m.box((-2.0, -0.7, -0.55), (2.0, 0.0, 0.55), steel, base, "guard")
    m.box((-2.4, -0.55, -0.4), (2.4, -0.15, 0.4), steel, base, "guard")
    m.octagon(base, -6.0, -0.6, 0.62, leather, "grip")
    m.octagon(base, -7.0, -5.9, 0.85, stone, "pommel")
    m.octagon(base, -7.4, -6.9, 0.55, facet, "pommel")
    hk.sword_display(m, GRIP)
    return m
