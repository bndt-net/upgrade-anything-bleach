"""zabimaru: Renji Abarai's Shikai - a wide whip-sword of six separate segments, each wider than the
one before it and each with a forward hook-tooth on the back, strung on a dark red thread that shows
in the thin gaps. Hilt as the sealed form: red wrap, rectangular bronze guard with jagged ends.
Palette from the sprite (weapons.zabimaru, _renji_hilt)."""
import heldkit as hk
import palettes as pl
import swordparts as sp
from heldkit import F, Mat

ID = "zabimaru"
CX, CZ = 8.0, 8.0

POMMEL = -12.6
HILT0, HILT1 = -12.0, -3.6
GUARD0, GUARD1 = -3.6, -2.9
BLADE0 = -2.6
SEG_LEN, GAP = 4.15, 0.55
WIDTHS = [2.5, 2.9, 3.25, 3.55, 3.85, 4.1]
THICK = 0.86
GRIP = (CX, -6.0, CZ)


def segment(m, fr, k, W, mats, last=False):
    """One segment on local +Y of fr (root centre at fr.t), spine toward -X."""
    spine, flat, bevel, edge, tooth = mats
    strips = [(0.22, 1.0, spine), (0.55, 0.84, flat), (0.82, 0.5, bevel), (1.0, 0.2, edge)]
    if not last:
        slices = [(0.0, 0.5, 0.84), (0.5, 1.0, 1.0)] if k < 2 else \
                 [(0.0, 0.34, 0.8), (0.34, 0.68, 0.9), (0.68, 1.0, 1.0)]
    else:
        # pointed last segment: full width then sweeping in from the edge side to the spine
        slices = [(0.0, 0.32, 0.93), (0.32, 0.5, 1.0), (0.5, 0.64, 0.84), (0.64, 0.76, 0.66),
                  (0.76, 0.86, 0.47), (0.86, 1.0, 0.24)]
    for (a, b, wf) in slices:
        w = W * wf
        x_sp = -W * 0.42                       # straight back line, the edge side widens forward
        x_prev = x_sp
        for (xf, tf, mat) in strips:
            x_end = x_sp + w * xf
            t = max(0.1, THICK * tf * (1 - 0.25 * a if last else 1))
            m.box((x_prev, SEG_LEN * a, -t / 2), (x_end, SEG_LEN * b + 0.02, t / 2), mat, fr, "seg")
            x_prev = x_end
    if not last:
        # forward hook-tooth on the back: a root block and a curved fang reaching past the front end
        xb = -W * 0.42
        m.box((xb - 0.75, SEG_LEN - 2.0, -0.36), (xb + 0.3, SEG_LEN, 0.36), tooth, fr, "tooth")
        f1 = fr @ F((xb - 0.6, SEG_LEN - 0.3, 0), rz=38)
        m.box((-0.42, 0, -0.27), (0.42, 1.1, 0.27), tooth, f1, "tooth")
        f2 = f1 @ F((0, 1.0, 0), rz=-34)
        m.box((-0.26, 0, -0.17), (0.26, 0.95, 0.17), tooth, f2, "tooth")


def jagged_guard(m, base, y0, y1, mat, mat_dk):
    """Rectangular tsuba (long on X), chamfered, with sawtooth ends."""
    m.box((-2.6, y0, -1.25), (2.6, y1, 1.25), mat, base, "tsuba")
    m.box((-2.25, y0, -1.6), (2.25, y1, 1.6), mat, base, "tsuba")
    for sx in (-1, 1):
        for i, z in enumerate((-1.05, 0.0, 1.05)):
            x0 = sx * 2.55
            x1 = sx * (3.15 if i != 1 else 3.35)
            m.box((min(x0, x1), y0 + 0.08, z - 0.3), (max(x0, x1), y1 - 0.08, z + 0.3), mat_dk, base, "tsuba_tooth")


def build():
    m = hk.HeldModel(ID, 128)
    spine = Mat("spine", pl.STEEL, tone=4.0, streak=0.3, hl=1.4, rim=0.7)
    flat = Mat("flat", pl.STEEL, tone=2.1, streak=0.3, hl=1.2, rim=0.7)
    bevel = Mat("bevel", pl.STEEL, tone=1.4, streak=0.2, hl=1.0, rim=0.6)
    edge = Mat("edge", pl.EDGE, tone=1.1, noise=0.1, hl=1.0, rim=0.6)
    tooth = Mat("tooth", pl.STEEL, tone=1.8, noise=0.12, hl=1.5, rim=0.9)
    thread = Mat("thread", pl.THREAD, tone=1.3, noise=0.15, hl=0.6, rim=0.5)
    bronze = Mat("bronze", pl.BRONZE, tone=2.0, noise=0.22, hl=1.4, rim=0.9)
    bronze_dk = Mat("bronze_dk", pl.BRONZE, tone=3.2, noise=0.2, hl=1.1, rim=0.9)
    ya, yb, rings = HILT0 + 0.45, HILT1 - 0.55, 5
    pitch = (yb - ya) / rings
    core = Mat("core", pl.RENJI_WRAP, tone=3.4, noise=0.12, hl=0.6,
               pattern=pl.wrap_core(pitch, ya + pitch / 2, ya, yb, 0.8), alts=[pl.DARK])
    cord = Mat("cord", pl.RENJI_WRAP, tone=2.2, noise=0.12, hl=1.1, pattern=pl.cord_twist())
    mats = (spine, flat, bevel, edge, tooth)

    # ---- six segments, each turned a little toward the spine (a gentle overall curve)
    fr = hk.Frame(t=(CX, BLADE0, CZ))
    for k, W in enumerate(WIDTHS):
        segment(m, fr, k, W, mats, last=(k == len(WIDTHS) - 1))
        if k < len(WIDTHS) - 1:
            # the thread across the gap, on the blade's centre line
            m.box((-0.2, SEG_LEN - 0.1, -0.2), (0.2, SEG_LEN + GAP + 0.1, 0.2), thread, fr, "thread")
        fr = fr @ F((0, SEG_LEN + GAP, 0), rz=2.2)

    base = hk.Frame(t=(CX, 0, CZ))
    # ---- habaki, guard, hilt
    m.box((-1.5, BLADE0 - 0.35, -0.56), (1.55, BLADE0 + 0.7, 0.56), bronze, base, "habaki")
    jagged_guard(m, base, GUARD0, GUARD1, bronze, bronze_dk)
    m.octagon(base, HILT1 - 0.7, HILT1, 1.04, bronze, "fuchi")
    sp.oct_hilt(m, base, ya, yb, 0.88, core, cord, rings=rings, ring_len=0.46, raise_=0.13)
    m.octagon(base, HILT0 - 0.35, HILT0 + 0.5, 1.04, bronze, "kashira")
    m.octagon(base, POMMEL, HILT0 - 0.3, 0.66, bronze_dk, "kashira_cap", sides=4)

    # ---- display
    hk.anchored(m, "thirdperson_righthand", (0, -90, 10), 0.6, GRIP)
    hk.anchored(m, "thirdperson_lefthand", (0, -90, 10), 0.6, GRIP)
    hk.anchored(m, "firstperson_righthand", (0, -75, -18), 0.45, GRIP, nudge=(0, 1.5, 0))
    hk.anchored(m, "firstperson_lefthand", (0, -75, -18), 0.45, GRIP, nudge=(0, 1.5, 0))
    return m
