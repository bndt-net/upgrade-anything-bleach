"""ryujin_jakka_sealed: Yamamoto's sealed sword - hidden in his gnarled wooden walking staff (1.35 m): knotty
segments that wander a little off true, knuckled joints, and the hilt end bound with purple cord. Held at the
bound end, the staff points forward like a blade."""
import numpy as np

import heldkit as hk
import palettes as pl
from heldkit import F, Mat

ID = "ryujin_jakka_sealed"
CX, CZ = 8.0, 8.0
TOP = -15.6               # the hilt end (behind the hand)
GRIP = (CX, -11.0, CZ)


def build():
    m = hk.HeldModel(ID, 128)
    wood = Mat("wood", pl.WOOD, tone=3.0, noise=0.25, streak=0.6, hl=1.0, rim=0.7)
    wood_dk = Mat("wood_dk", pl.WOOD, tone=4.6, noise=0.25, streak=0.4, hl=0.9, rim=0.7)
    cord = Mat("cord", pl.PURPLE_WRAP, tone=2.6, noise=0.15, hl=1.0, rim=0.8, pattern=pl.cord_twist(CX, CZ, 2.2))
    base = hk.Frame(t=(CX, 0, CZ))
    rng = np.random.default_rng(8)
    # hilt end: rounded knob, purple cord bindings
    m.octagon(base, TOP, TOP + 1.2, 1.3, wood_dk, "knob")
    m.octagon(base, TOP + 1.1, -6.6, 1.15, wood, "hilt")
    for y in np.arange(TOP + 2.0, -7.0, 0.95):
        m.octagon(base @ F((0, y, 0), rz=10), -0.28, 0.28, 1.32, cord, "cord")
    # the joint where the sheath meets the hilt
    m.octagon(base, -6.8, -5.6, 1.4, wood_dk, "joint")
    # the staff: segments of slightly changing heading, knots between them
    fr = base @ F((0, -5.7, 0))
    segs = [5.6, 5.2, 6.0, 5.4, 5.8, 5.2]
    for i, L in enumerate(segs):
        r = 1.1 - 0.05 * i
        m.octagon(fr, 0, L + 0.1, r, wood, "staff")
        # a knot bulge to one side
        a = rng.uniform(0, 360)
        k = fr @ F((0, L * rng.uniform(0.3, 0.7), 0), ry=a)
        m.box((r - 0.4, -0.5, -0.5), (r + 0.35, 0.5, 0.5), wood_dk, k, "knot")
        m.octagon(fr, L - 0.35, L + 0.45, r + 0.22, wood_dk, "node")
        fr = fr @ F((0, L, 0), rz=rng.uniform(-6, 6), rx=rng.uniform(-6, 6))
    m.octagon(fr, 0, 0.8, 0.95, wood_dk, "ferrule")
    hk.sword_display(m, GRIP)
    return m
