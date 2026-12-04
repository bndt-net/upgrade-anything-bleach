"""hyorinmaru: Toshiro Hitsugaya's Shikai - a long katana with a four-pointed bronze star guard,
light-blue hilt wrap with white diamonds, an icy hamon, and a chain from the pommel ending in a
crescent blade. Palette from the sprite (weapons.hyorinmaru: HYO_WRAP, ICE, BRONZE)."""
import math

import numpy as np

import heldkit as hk
import palettes as pl
import swordparts as sp
from heldkit import F, Mat

ID = "hyorinmaru"
CX, CZ = 8.0, 8.0

POMMEL = -12.4
HILT0, HILT1 = -11.7, -3.4
GUARD0, GUARD1 = -3.4, -2.75
BLADE0 = -2.7
BLADE_LEN = 30.2
GRIP = (CX, -5.6, CZ)


def star_guard(m, base, y0, y1, mat, mat_hi, r_in=1.55, r_pt=3.6):
    """Four-pointed star tsuba lying across the blade (local XZ plane): a chamfered centre plate and
    four points along +-X and +-Z, each tapering in three steps; a raised ridge runs out each point."""
    t = y1 - y0
    # centre plate: two crossed squares make an octagon
    m.octagon(base, y0, y1, r_in, mat, "tsuba")
    for a in (0, 90, 180, 270):
        fr = base @ F(ry=a)
        # a point runs along local +X; three tapering steps (concave flanks between the points)
        steps = [(r_in * 0.7, r_in + 0.6, 0.95), (r_in + 0.6, r_in + 1.4, 0.62),
                 (r_in + 1.4, r_pt, 0.3)]
        for (x0, x1, hw) in steps:
            m.box((x0, y0 + 0.02, -hw), (x1, y1 - 0.02, hw), mat, fr, "star")
        # ridge on both faces running out the point
        m.box((r_in * 0.5, y0 - 0.12, -0.24), (r_pt - 0.5, y1 + 0.12, 0.24), mat_hi, fr, "star_ridge")


def build():
    m = hk.HeldModel(ID, 128)
    spine = Mat("spine", pl.STEEL, tone=3.2, streak=0.35, hl=1.3, rim=0.6)
    flat = Mat("flat", pl.ICE, tone=2.4, streak=0.3, hl=1.2)
    ha = Mat("ha", pl.STEEL, tone=1.8, streak=0.25, hl=1.0, pattern=pl.hamon(0.2, 1.0, 0.18), alts=[pl.ICE])
    edge = Mat("edge", pl.ICE, tone=1.0, noise=0.1, hl=1.0)
    bronze = Mat("bronze", pl.BRONZE, tone=2.1, noise=0.22, hl=1.4, rim=0.9)
    bronze_hi = Mat("bronze_hi", pl.BRONZE, tone=1.2, noise=0.18, hl=1.2, rim=0.8)
    steel = Mat("steel", pl.STEEL, tone=3.0, noise=0.15, hl=1.4, rim=0.9)
    cres_back = Mat("cres_back", pl.STEEL, tone=3.2, noise=0.15, streak=0.2, hl=1.4, rim=0.8)
    cres_edge = Mat("cres_edge", pl.ICE, tone=1.2, noise=0.1, hl=1.0, rim=0.6)
    ya, yb, rings = HILT0 + 0.45, HILT1 - 0.55, 5
    pitch = (yb - ya) / rings
    core = Mat("core", pl.HYO_WRAP, tone=3.2, noise=0.12, hl=0.6,
               pattern=pl.wrap_core(pitch, ya + pitch / 2, ya, yb, 0.8), alts=[pl.HYO_SAME])
    cord = Mat("cord", pl.HYO_WRAP, tone=2.0, noise=0.12, hl=1.1, pattern=pl.cord_twist())

    # ---- blade: long katana, gentle sori, icy hamon toward the edge
    strips = [(0.26, 1.0, spine), (0.52, 0.82, flat), (0.80, 0.5, ha), (1.0, 0.2, edge)]
    sp.blade(m, hk.Frame(t=(CX, BLADE0, CZ)), BLADE_LEN, 2.55, 0.74, strips, segs=8, curve=1.1,
             kissaki=(0.11, 3, 1.6), width_tip=2.0, thick_tip=0.56)

    base = hk.Frame(t=(CX, 0, CZ))
    # ---- habaki
    m.box((-1.45, BLADE0, -0.55), (1.5, BLADE0 + 1.2, 0.55), bronze, base, "habaki")
    m.box((-1.3, BLADE0 + 1.2, -0.47), (1.35, BLADE0 + 1.5, 0.47), bronze, base, "habaki")
    # ---- star guard, turned 45 degrees so the points sit between the edge and the flats
    star_guard(m, base @ F(ry=45), GUARD0, GUARD1, bronze, bronze_hi)
    # ---- hilt
    m.octagon(base, HILT1 - 0.7, HILT1, 1.04, bronze, "fuchi")
    sp.oct_hilt(m, base, ya, yb, 0.88, core, cord, rings=rings, ring_len=0.46, raise_=0.13)
    m.octagon(base, HILT0 - 0.35, HILT0 + 0.5, 1.04, bronze, "kashira")
    m.octagon(base, POMMEL, HILT0 - 0.3, 0.66, bronze, "kashira_cap", sides=4)

    # ---- chain from the pommel, drooping toward the spine side (down when held), crescent at the end
    pts = [(CX - 0.1, POMMEL + 0.2, CZ), (CX - 1.8, POMMEL - 2.7, CZ + 0.3),
           (CX - 4.6, POMMEL - 3.4, CZ + 0.6), (CX - 7.4, POMMEL - 2.8, CZ + 0.8),
           (CX - 9.4, POMMEL - 1.2, CZ + 0.9)]
    last, _ = sp.chain(m, pts, 2.6, 1.15, 0.3, steel, name="chain")
    # crescent: hangs from the last link, horns pointing away from the chain
    # the convex back faces the chain; horns and the sharp concave edge point onward
    c = last.t
    d = hk.vnorm(np.asarray(pts[-1]) - np.asarray(pts[-2]))
    am = math.degrees(math.atan2(-d[1], -d[0]))
    R_, wm = 2.8, 1.45
    cf = hk.Frame(t=c + d * (R_ + wm * 0.45 + 0.2))
    sp.crescent(m, cf, R_, am - 118, am + 118, 7, wm, 0.3, 0.75, 0.22, cres_back, cres_edge,
                edge_in=True)
    # socket where the chain meets the crescent
    m.box((c[0] - 0.55, c[1] - 0.15, c[2] - 0.4), (c[0] + 0.45, c[1] + 0.75, c[2] + 0.4), steel, None, "socket")

    # ---- display
    hk.anchored(m, "thirdperson_righthand", (0, -90, 10), 0.6, GRIP)
    hk.anchored(m, "thirdperson_lefthand", (0, -90, 10), 0.6, GRIP)
    hk.anchored(m, "firstperson_righthand", (0, -75, -18), 0.45, GRIP, nudge=(0, 1.5, 0))
    hk.anchored(m, "firstperson_lefthand", (0, -75, -18), 0.45, GRIP, nudge=(0, 1.5, 0))
    return m
