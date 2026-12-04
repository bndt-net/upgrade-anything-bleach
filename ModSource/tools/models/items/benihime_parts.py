"""Shared build for Urahara's Benihime (Shikai) and Benihime Aratame (Bankai): a straight blade with a dark
back, a small crimson guard of pointed petals, a black hilt whose lower end bends like the handle of his cane,
and a crimson tassel hanging from the end."""
import numpy as np

import heldkit as hk
import palettes as pl
import swordparts as sp
from heldkit import F, Mat

POMMEL_BEND = 28.0            # the lower hilt turns this far toward the edge side


def build(m, blade_mats, tassel_len=1.0, stitches=None, length_key=None):
    CX, CZ = 8.0, 8.0
    hilt = Mat("hilt", pl.BLACKS, tone=2.4, noise=0.16, hl=1.0, rim=0.5,
               pattern=pl.bands_along_y(1.2, 0.2, 0.8))
    ring = Mat("ring", pl.CRIMSON, tone=2.4, noise=0.15, hl=1.2, rim=0.8)
    guard = Mat("guard", pl.CRIMSON, tone=2.0, noise=0.15, hl=1.4, rim=0.9)
    guard_dk = Mat("guard_dk", pl.CRIMSON, tone=3.6, noise=0.15, hl=1.0, rim=0.8)
    cord = Mat("cord", pl.CRIMSON, tone=2.6, noise=0.2, hl=0.6, rim=0.7, pattern=pl.bands_along_y(0.7, 0.3, 0.8))
    tass = Mat("tassel", pl.CRIMSON, tone=2.2, noise=0.3, streak=0.6, hl=0.5, rim=0.6)

    GUARD0, GUARD1 = 0.0, 0.7
    BLADE0 = 0.75
    BLADE_LEN = 27.0
    HILT_UP = 6.0             # straight part of the hilt below the guard
    HILT_LOW = 3.6            # bent part
    base = hk.Frame(t=(CX, 0, CZ))
    # ---- blade: straight, back dark, a narrow pale edge; point cut on the spine side
    strips = [(0.22, 1.0, blade_mats["spine"]), (0.55, 0.85, blade_mats["flat"]), (0.82, 0.5, blade_mats["ha"]),
              (1.0, 0.2, blade_mats["edge"])]
    tip, pieces = sp.blade(m, hk.Frame(t=(CX, BLADE0, CZ)), BLADE_LEN, 2.5, 0.72, strips, segs=4, curve=0.0,
                           kissaki=(0.1, 4, 1.4), width_tip=2.3, thick_tip=0.6)
    m.box((-1.45, BLADE0, -0.55), (1.5, BLADE0 + 1.2, 0.55), guard_dk, base, "habaki")
    # ---- guard: a hub and six pointed petals, crimson
    m.octagon(base, GUARD0 - 0.1, GUARD1 + 0.1, 1.2, guard_dk, "hub")
    for k in range(6):
        fr = base @ F(ry=30 + 60 * k)
        m.box((0.9, GUARD0, -0.55), (2.0, GUARD1, 0.55), guard, fr, "petal")
        m.box((1.95, GUARD0 + 0.08, -0.28), (2.6, GUARD1 - 0.08, 0.28), guard, fr, "petal")
    # ---- hilt: straight upper part, then bent toward the edge side like a cane handle
    y_top = GUARD0
    y_bend = y_top - HILT_UP
    m.octagon(base, y_top - 0.55, y_top, 1.0, ring, "fuchi")
    m.octagon(base, y_bend, y_top - 0.5, 0.86, hilt, "tsuka")
    m.octagon(base, y_bend - 0.25, y_bend + 0.35, 0.98, ring, "joint")
    low = base @ F((0, y_bend, 0), rz=POMMEL_BEND)
    m.octagon(low, -HILT_LOW, 0.1, 0.84, hilt, "tsuka_low")
    m.octagon(low, -HILT_LOW - 0.6, -HILT_LOW + 0.15, 0.98, ring, "kashira")
    end = low @ F((0, -HILT_LOW - 0.6, 0))
    # ---- crimson tassel: a cord loop off the end and a fat tuft, hanging toward +X (down when held)
    c = end @ F((0.4, 0, 0), rz=60)
    c2 = sp.ribbon(m, c, [0.9, 0.9, 0.8], 0.36, 0.36, 0.36, cord, bend=(10, 0, 0), wave=0)
    knot = c2
    m.octagon(knot, -0.8, 0.0, 0.55, cord, "tassel_knot")
    for k in range(6):
        fr = knot @ F((0, -0.6, 0), ry=60 * k) @ F((0.28, 0, 0), rz=-6)
        m.box((-0.24, -3.2 * tassel_len, -0.24), (0.24, 0.0, 0.24), tass, fr, "tassel")
    if stitches is not None:
        for i in range(7):
            y = BLADE0 + 3.0 + i * 3.3
            for a in (35, -35):
                fr = base @ F((-0.7, y, 0), rz=a)
                m.box((-0.12, -0.9, -0.5), (0.12, 0.9, 0.5), stitches, fr, "stitch")
    pommel_y = (end.t[1])
    grip = (CX, GUARD0 - 2.4, CZ)
    return grip, (min(pommel_y, y_bend - HILT_LOW), BLADE0 + BLADE_LEN)
