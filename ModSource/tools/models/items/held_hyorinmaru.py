"""hyorinmaru: Toshiro Hitsugaya's Shikai - a long katana with the four-pointed gold star guard, light-blue hilt wrap
with white diamonds, and the long chain from the pommel ending in a crescent blade. Released, the sword is cold:
frost creeps up the blade from the guard (white frost flecks over the lower half, thinning out), clear ice crystals
grow from the collar and along the back of the blade, and the edge carries a pale ice-blue glow line. The crescent's
sharp inner edge glows the same way.
Glows: the blade's edge line, the crystals, the crescent edge (light_emission 5-8)."""
import math

import numpy as np

import heldkit as hk
import palettes as pl
import soulblade_parts as sb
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
FROST_TO = BLADE0 + 15.0          # frost reaches about half way up


def star_guard(m, base, y0, y1, mat, mat_hi, r_in=1.5, r_pt=4.1):
    """Four-pointed star tsuba lying across the blade (local XZ plane): an octagonal centre plate and four
    long points along +-X and +-Z with concave flanks (four tapering steps), a raised ridge out each point and
    a dark hub ring."""
    m.octagon(base, y0, y1, r_in, mat, "tsuba")
    n = 4
    for a in (0, 90, 180, 270):
        fr = base @ F(ry=a)
        x = r_in * 0.6
        for i in range(n):
            x1 = r_in + (r_pt - r_in) * (i + 1) / n
            hw = 1.05 * (1 - i / n) ** 1.3 + 0.1
            m.box((x, y0 + 0.02, -hw), (x1, y1 - 0.02, hw), mat, fr, "star")
            x = x1 - 0.02
        m.box((r_in * 0.4, y0 - 0.13, -0.2), (r_pt - 0.45, y1 + 0.13, 0.2), mat_hi, fr, "star_ridge")


def build():
    m = hk.HeldModel(ID, 128)
    frost = sb.frost_creep(BLADE0 - 0.5, FROST_TO, dmax=1.9, scale=1.3, power=1.0, bias=0.35)
    spine = Mat("spine", pl.STEEL, tone=3.0, streak=0.25, hl=1.4, rim=0.8, pattern=frost, alts=[sb.FROST])
    flat = Mat("flat", pl.STEEL, tone=3.4, noise=0.04, streak=0.2, hl=1.2, rim=0.6, pattern=frost, alts=[sb.FROST])
    ha = Mat("ha", pl.STEEL, tone=1.8, noise=0.08, streak=0.2, hl=1.0,
             pattern=sb.combine(pl.hamon(0.2, 1.0, 0.3), frost), alts=[pl.ICE])
    edge = Mat("edge", sb.ICE_GLOW, tone=2.0, noise=0.05, hl=1.0, rim=0.5, emit=6)
    gold = Mat("gold", pl.GOLD, tone=2.0, noise=0.1, hl=1.5, rim=1.1)
    gold_hi = Mat("gold_hi", pl.GOLD, tone=0.9, noise=0.08, hl=1.2, rim=0.9)
    gold_dk = Mat("gold_dk", pl.GOLD, tone=4.2, noise=0.1, hl=1.0, rim=0.8)
    steel = Mat("steel", pl.STEEL, tone=3.4, noise=0.08, hl=1.5, rim=1.0)
    cres_back = Mat("cres_back", pl.STEEL, tone=3.0, noise=0.08, streak=0.2, hl=1.5, rim=1.0)
    cres_edge = Mat("cres_edge", sb.ICE_GLOW, tone=2.2, noise=0.05, hl=1.0, rim=0.6, emit=7)
    ice = Mat("ice", sb.ICE_CLEAR, tone=2.4, noise=0.0, hl=1.6, rim=1.4, light=0.4, emit=5,
              pattern=sb.facets(1.6, 0.9, 0.6))
    ice_tip = Mat("ice_tip", sb.ICE_CLEAR, tone=1.0, noise=0.0, hl=1.0, rim=1.2, light=0.3, emit=7)
    ya, yb, rings = HILT0 + 0.45, HILT1 - 0.55, 5
    pitch = (yb - ya) / rings
    core = Mat("core", pl.HYO_WRAP, tone=3.4, noise=0.08, hl=0.6,
               pattern=pl.wrap_core(pitch, ya + pitch / 2, ya, yb, 0.8), alts=[pl.HYO_SAME])
    cord = Mat("cord", pl.HYO_WRAP, tone=1.8, noise=0.08, hl=1.3, pattern=pl.cord_twist())

    # ---- blade: long katana, gentle sori, frosted lower half, icy hamon, glowing edge line
    strips = [(0.24, 1.0, spine), (0.52, 0.84, flat), (0.82, 0.5, ha), (1.0, 0.22, edge)]
    sp.blade(m, hk.Frame(t=(CX, BLADE0, CZ)), BLADE_LEN, 2.6, 0.76, strips, segs=9, curve=1.15,
             kissaki=(0.11, 4, 1.6), width_tip=2.05, thick_tip=0.58)

    def axis_x(s):
        return CX - 1.15 * (s / BLADE_LEN) ** 2

    base = hk.Frame(t=(CX, 0, CZ))
    # ---- habaki
    m.box((-1.5, BLADE0, -0.56), (1.55, BLADE0 + 1.2, 0.56), gold, base, "habaki")
    m.box((-1.35, BLADE0 + 1.2, -0.48), (1.4, BLADE0 + 1.5, 0.48), gold_dk, base, "habaki")
    # ---- star guard, turned 45 degrees so the points sit between the edge and the flats
    star_guard(m, base @ F(ry=45), GUARD0, GUARD1, gold, gold_hi)

    # ---- ice: a crown of crystals round the collar leaning up the blade, then smaller ones up the back
    rng = np.random.default_rng(7)
    for i, (ang, ln, r, lean) in enumerate([(-150, 3.4, 0.42, 18), (-110, 2.6, 0.34, 26), (150, 3.0, 0.4, 20),
                                             (110, 2.2, 0.3, 28), (-30, 2.0, 0.28, 30), (30, 2.4, 0.3, 24)]):
        a = math.radians(ang)
        p = (CX + 1.25 * math.cos(a), BLADE0 + 0.9, CZ + 0.75 * math.sin(a))
        fr = F(p, ry=-ang) @ F(rz=-lean)          # lean outward from the blade, rising up it
        sb.crystal(m, fr, ln, r, ice, ice_tip)
    for k, s in enumerate((3.4, 5.6, 7.4, 9.6, 12.0)):
        x = axis_x(s) - 1.3 + 0.02 * s
        side = 1 if k % 2 else -1
        fr = F((x, BLADE0 + s, CZ + side * 0.15), rz=38 + rng.uniform(-6, 6), rx=side * rng.uniform(8, 18))
        sb.crystal(m, fr, 1.9 - 0.22 * k, 0.32 - 0.03 * k, ice, ice_tip)

    # ---- hilt
    m.octagon(base, HILT1 - 0.7, HILT1, 1.05, gold, "fuchi")
    sp.oct_hilt(m, base, ya, yb, 0.88, core, cord, rings=rings, ring_len=0.46, raise_=0.13)
    m.octagon(base, HILT0 - 0.35, HILT0 + 0.5, 1.05, gold, "kashira")
    m.octagon(base, POMMEL, HILT0 - 0.3, 0.66, gold_dk, "kashira_cap", sides=4)

    # ---- chain from the pommel, drooping toward the edge side (down when held edge down), crescent at the end
    pts = [(CX + 0.1, POMMEL + 0.2, CZ), (CX + 1.8, POMMEL - 2.7, CZ + 0.3),
           (CX + 4.6, POMMEL - 3.4, CZ + 0.6), (CX + 7.4, POMMEL - 2.8, CZ + 0.8),
           (CX + 9.4, POMMEL - 1.2, CZ + 0.9)]
    last, _ = sp.chain(m, pts, 2.6, 1.2, 0.32, steel, name="chain")
    # crescent: convex back toward the chain, horns and the glowing concave edge pointing onward
    c = last.t
    d = hk.vnorm(np.asarray(pts[-1]) - np.asarray(pts[-2]))
    am = math.degrees(math.atan2(-d[1], -d[0]))
    R_, wm = 3.1, 1.6
    cf = hk.Frame(t=c + d * (R_ + wm * 0.45 + 0.2))
    sp.crescent(m, cf, R_, am - 120, am + 120, 9, wm, 0.3, 0.8, 0.24, cres_back, cres_edge, edge_in=True)
    m.box((c[0] - 0.55, c[1] - 0.15, c[2] - 0.42), (c[0] + 0.45, c[1] + 0.8, c[2] + 0.42), gold, None, "socket")

    # ---- display
    hk.sword_display(m, GRIP, tp_rot=(0, 90, -10), fp_rot=(0, 105, 18), span=(POMMEL, BLADE0 + BLADE_LEN),
                     fp_nudge=(0, 1.5, 0))
    return m
