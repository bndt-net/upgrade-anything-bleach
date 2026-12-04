"""ryujin_jakka_sealed: Yamamoto's sealed sword - hidden in his old wooden walking staff (1.35 m): dark oak with
hard-edged grain lines, knotty segments that wander a little off true, knuckled joints with a knot bulging out
of each segment, a rounded crown at the hilt end, and a hairline seam with a thin bronze collar where the staff
parts to show the katana inside. The hilt end is bound with dark purple cord (the katana's own wrap colour).
Held at the bound end, the staff points forward like a blade."""
import numpy as np

import heldkit as hk
import palettes as pl
import setb_parts as sb
from heldkit import F, Mat

ID = "ryujin_jakka_sealed"
CX, CZ = 8.0, 8.0
TOP = -15.6               # the hilt end (behind the hand)
GRIP = (CX, -11.0, CZ)


def build():
    m = hk.HeldModel(ID, 128)
    g = sb.grain(period=1.15, wave=0.3, freq=0.7, dark=1.3, knots=0.05)
    wood = Mat("wood", sb.OAK, tone=3.2, noise=0.05, hl=1.1, rim=0.8, pattern=g)
    wood_dk = Mat("wood_dk", sb.OAK, tone=4.8, noise=0.05, hl=1.0, rim=0.8, pattern=g)
    knot = Mat("knot", sb.OAK, tone=5.2, noise=0.05, hl=1.2, rim=0.8,
               pattern=sb.grain(period=0.8, wave=0.0, freq=0.0, dark=1.0, knots=0.0, duty=0.4))
    cord = Mat("cord", pl.PURPLE_WRAP, tone=3.4, noise=0.05, hl=1.0, rim=0.8, pattern=pl.cord_twist(CX, CZ, 2.2))
    bronze = Mat("collar", pl.BRONZE, tone=2.6, noise=0.05, hl=1.4, rim=0.9)
    seam = Mat("seam", sb.OAK, tone=7.0, noise=0.0, hl=0.0, rim=0.0)
    base = hk.Frame(t=(CX, 0, CZ))
    rng = np.random.default_rng(8)
    # crown: a rounded knob of root wood at the hilt end
    m.octagon(base, TOP, TOP + 0.5, 1.05, wood_dk, "crown")
    m.octagon(base, TOP + 0.45, TOP + 1.6, 1.45, wood_dk, "crown")
    m.octagon(base, TOP + 1.55, TOP + 2.1, 1.25, wood, "crown")
    m.octagon(base, TOP + 2.0, -6.6, 1.12, wood, "hilt")
    for y in np.arange(TOP + 2.6, -7.3, 0.9):
        m.octagon(base @ F((0, y, 0), rz=9), -0.27, 0.27, 1.3, cord, "cord")
    # where the staff parts: a bronze collar, then the hairline seam
    m.octagon(base, -7.2, -6.5, 1.32, bronze, "collar")
    m.octagon(base, -6.5, -6.38, 1.2, seam, "seam")
    m.octagon(base, -6.4, -5.6, 1.34, wood_dk, "joint")
    # the staff: segments of slightly changing heading, a knot and a knuckle at every joint
    fr = base @ F((0, -5.7, 0))
    segs = [5.6, 5.2, 6.0, 5.4, 5.8, 5.2]
    for i, L in enumerate(segs):
        r = 1.12 - 0.05 * i
        m.octagon(fr, 0, L + 0.1, r, wood, "staff")
        a = rng.uniform(0, 360)
        k = fr @ F((0, L * rng.uniform(0.3, 0.7), 0), ry=a)
        m.box((r - 0.5, -0.55, -0.55), (r + 0.4, 0.55, 0.55), knot, k, "knot")
        m.box((r + 0.35, -0.3, -0.3), (r + 0.55, 0.3, 0.3), knot, k, "knot")
        m.octagon(fr, L - 0.35, L + 0.45, r + 0.2, wood_dk, "node")
        fr = fr @ F((0, L, 0), rz=rng.uniform(-6, 6), rx=rng.uniform(-6, 6))
    m.octagon(fr, 0, 0.9, 0.92, wood_dk, "foot")
    m.octagon(fr, 0.85, 1.25, 0.7, wood_dk, "foot")
    hk.sword_display(m, GRIP)
    return m
