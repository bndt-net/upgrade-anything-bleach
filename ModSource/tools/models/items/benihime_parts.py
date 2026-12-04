"""Shared build for Urahara's Benihime (Shikai) and Benihime Aratame (Bankai).

From the anime (Research/ResearchLibrary.md, Benihime): a sleek medium sword; a straight black blade with a silver
edge and a slanted, razor-like tip; instead of a tsuba a U-shaped guard with a flower-petal design that rises a hand's
width up the blade; a black-wrapped hilt that bends forward at the end, a pommel like three overlapping rings and a
crimson tassel; a red cord wrapped three times round the hilt, tied in a three-loop bow on the back, with a folded
paper streamer on the front.

Coordinates as in heldkit: blade on +Y, edge toward +X. The hilt's bend and the tassel go toward +X (down when held).
"""
import math

import numpy as np

import heldkit as hk
import palettes as pl
import swordparts as sp
import setb_parts as sb
from heldkit import F, Mat

CX, CZ = 8.0, 8.0
POMMEL_BEND = 24.0            # the lower hilt turns this far toward the edge side
GUARD0, GUARD1 = 0.0, 0.8
BLADE0 = 0.8
BLADE_LEN = 26.5
BLADE_W, BLADE_T = 2.3, 0.62
HILT_UP = 6.2                 # straight part of the hilt below the guard
HILT_LOW = 3.0                # bent part


def blade_mats(edge_emit=0):
    return {"spine": Mat("spine", pl.BLACK_STEEL, tone=3.2, noise=0.04, streak=0.25, hl=1.5, rim=0.5),
            "flat": Mat("flat", pl.BLACKS, tone=2.6, noise=0.03, streak=0.12, hl=1.3, rim=0.5),
            "ha": Mat("ha", pl.SILVER, tone=4.2, noise=0.03, streak=0.2, hl=1.2, rim=0.6),
            "edge": Mat("edge", pl.SILVER, tone=1.2, noise=0.0, hl=1.0, rim=0.4, emit=edge_emit)}


def u_guard(m, base, metal, metal_dk, flower, height=4.4):
    """The U-shaped guard in the blade's plane: a bar under the blade, an arm rising up each side that swells out
    like a petal and curls back in to a point beside the blade; a five-petal flower boss on the centre, both faces.
    Returns the frames of the two arm tips (for the Bankai's stitching)."""
    hw = BLADE_W / 2
    # the cross bar the blade sits in
    m.box((-hw - 0.75, GUARD0, -0.55), (hw + 0.75, GUARD1, 0.55), metal, base, "u_bar")
    m.box((-hw - 0.4, GUARD0 - 0.25, -0.42), (hw + 0.4, GUARD0 + 0.05, 0.42), metal_dk, base, "u_bar")
    tips = []
    for s in (-1, 1):
        # arm: segments bending out then in, a petal swell in the middle
        fr = base @ F((s * (hw + 0.5), GUARD1 - 0.1, 0), rz=-s * 22)
        widths = (0.7, 0.95, 1.1, 1.0, 0.72, 0.4)
        bends = (s * 2, s * 12, s * 15, s * 17, s * 20, 0)
        seg = height / len(widths)
        for i, w in enumerate(widths):
            m.box((-w / 2, 0, -0.36), (w / 2, seg + 0.06, 0.36), metal, fr, "u_arm")
            if i in (1, 2, 3):                 # the petal inlay on both faces
                m.box((-w / 2 + 0.16, 0.05, -0.42), (w / 2 - 0.16, seg, 0.42), flower, fr, "u_petal")
            fr = fr @ F((0, seg, 0), rz=bends[i])
        tips.append(fr)
    # five-petal flower boss on the centre of the bar, both faces
    for zs in (-1, 1):
        c = base @ F((0, (GUARD0 + GUARD1) / 2, zs * 0.6))
        m.box((-0.22, -0.22, -0.1), (0.22, 0.22, 0.1), metal_dk, c, "boss")
        for k in range(5):
            pf = c @ F(rz=72 * k) @ F((0, 0.22, 0))
            m.box((-0.2, 0, -0.07), (0.2, 0.42, 0.07), flower, pf, "boss_petal")
    return tips


def build(m, bm, tassel_len=1.0, cord_ramp=None, guard_ramp=None, flower_mat=None):
    """The whole sword. bm: blade_mats(). Returns (grip, span, layout dict)."""
    hilt = Mat("hilt", pl.BLACKS, tone=2.6, noise=0.04, hl=1.0, rim=0.5,
               pattern=pl.wrap_core(1.1, -1.2, -HILT_UP + 0.3, -0.7, 0.8, CX, CZ), alts=[pl.BLACK_STEEL[1:]])
    ring = Mat("ring", pl.BLACK_STEEL, tone=2.0, noise=0.04, hl=1.4, rim=0.7)
    gr = guard_ramp or pl.GOLD
    metal = Mat("guard", gr, tone=2.8, noise=0.04, hl=1.6, rim=1.0)
    metal_dk = Mat("guard_dk", gr, tone=4.4, noise=0.04, hl=1.2, rim=0.9)
    flower = flower_mat or Mat("flower", pl.CRIMSON, tone=2.4, noise=0.03, hl=1.0, rim=0.6)
    cr = cord_ramp or pl.CRIMSON
    cord = Mat("cord", cr, tone=2.6, noise=0.04, hl=0.9, rim=0.8, pattern=pl.cord_twist(CX, CZ, 2.6))
    cord_flat = Mat("cord_bow", cr, tone=2.4, noise=0.04, hl=0.9, rim=0.8)
    tass = Mat("tassel", cr, tone=2.2, noise=0.04, hl=0.6, rim=0.7, pattern=sb.grain(0.35, 0.0, 0.0, 1.0, 0.0))
    paper = Mat("paper", pl.CLOTH, tone=1.2, noise=0.03, hl=0.8, rim=0.8)
    base = hk.Frame(t=(CX, 0, CZ))
    # ---- blade: straight, black, silver edge; the point a straight slant from the edge up to the spine
    strips = [(0.26, 1.0, bm["spine"]), (0.66, 0.84, bm["flat"]), (0.86, 0.5, bm["ha"]), (1.0, 0.22, bm["edge"])]
    tip, pieces = sp.blade(m, hk.Frame(t=(CX, BLADE0, CZ)), BLADE_LEN, BLADE_W, BLADE_T, strips, segs=4, curve=0.0,
                           kissaki=(0.15, 5, 1.0), width_tip=2.05, thick_tip=0.52)
    m.box((-BLADE_W / 2 - 0.15, BLADE0, -0.48), (BLADE_W / 2 + 0.2, BLADE0 + 1.0, 0.48), ring, base, "habaki")
    tips = u_guard(m, base, metal, metal_dk, flower)
    # ---- hilt: straight upper part, then bent toward the edge side like a cane handle
    y_bend = GUARD0 - HILT_UP
    m.octagon(base, GUARD0 - 0.6, GUARD0, 0.98, ring, "fuchi")
    m.octagon(base, y_bend, GUARD0 - 0.5, 0.84, hilt, "tsuka")
    low = base @ F((0, y_bend, 0), rz=POMMEL_BEND)
    m.octagon(low, -HILT_LOW, 0.3, 0.82, hilt, "tsuka_low")
    m.octagon(base, y_bend - 0.2, y_bend + 0.3, 0.92, ring, "joint")
    # ---- pommel: three overlapping rings, each a little turned
    for k, (dy, rz_, r) in enumerate(((0.0, 0, 1.0), (-0.55, 12, 0.92), (-1.05, 24, 0.8))):
        pf = low @ F((0.12 * k, -HILT_LOW + dy, 0), rz=rz_)
        m.octagon(pf, -0.42, 0.12, r, ring if k != 1 else metal_dk, "pommel")
    end = low @ F((0.35, -HILT_LOW - 1.3, 0), rz=24)
    # ---- the red cord wrapped three times round the hilt, a three-loop bow on the back (spine, -X),
    # a folded paper streamer on the front (+X)
    for y in (-1.6, -2.5, -3.4):
        m.octagon(base @ F((0, y, 0), rz=8), -0.2, 0.2, 0.98, cord, "cord")
    knot = base @ F((-1.0, -2.5, 0))
    m.box((-0.35, -0.3, -0.3), (0.1, 0.3, 0.3), cord_flat, knot, "bow_knot")
    for a in (-55, 0, 55):                    # three loops fanned out from the knot
        lf = knot @ F(rz=90 + a)
        for (x0, y0, x1, y1) in ((-0.42, 0.1, -0.24, 1.3), (0.24, 0.1, 0.42, 1.3), (-0.42, 1.12, 0.42, 1.3)):
            m.box((x0, y0, -0.12), (x1, y1, 0.12), cord_flat, lf, "bow_loop")
    for i, (dx, dy, rz_) in enumerate(((1.0, -2.2, -30), (1.32, -2.75, 25), (1.22, -3.35, -25))):
        m.box((-0.22, -0.32, -0.05), (0.22, 0.32, 0.05), paper, base @ F((dx, dy, 0.2 * (i - 1)), rz=rz_), "shide")
    # ---- crimson tassel off the pommel: a short cord, a knot and a fat tuft, hanging toward +X
    c = end @ F((0, 0, 0), rz=40)
    c2 = sp.ribbon(m, c, [0.7, 0.7], 0.32, 0.32, 0.32, cord_flat, bend=(12, 0, 0), wave=0)
    m.octagon(c2, -0.75, 0.0, 0.5, cord, "tassel_knot")
    for k in range(6):
        fr = c2 @ F((0, -0.6, 0), ry=60 * k) @ F((0.26, 0, 0), rz=-5)
        m.box((-0.26, -3.6 * tassel_len, -0.26), (0.26, 0.0, 0.26), tass, fr, "tassel")
    grip = (CX, GUARD0 - 2.6, CZ)
    span = (y_bend - HILT_LOW - 1.2, BLADE0 + BLADE_LEN)
    return grip, span, {"pieces": pieces, "tip": tip, "guard_tips": tips, "base": base}
