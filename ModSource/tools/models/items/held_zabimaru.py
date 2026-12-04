"""zabimaru: Renji Abarai's Shikai "Howl" - a wide whip-sword of six separate segments strung on a dark red thread.
Each segment's back flares out as it runs forward and ends in a forward-pointing fang, so the back of the sword is a
row of hooked teeth (the saw-back silhouette) while the edge runs straight; each segment has a dark fuller groove
near the back, a flat, a bevel and a bright edge, and the edge-side front corner is cut back so the gaps read as
small V notches with the red thread showing through. The last segment ends in a long point. Hilt as the sealed form:
red wrap, rectangular bronze guard with jagged ends. 1.4 m. Nothing glows."""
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
SEG_LEN, GAP = 4.2, 0.6
WIDTHS = [3.0, 3.15, 3.3, 3.45, 3.6, 3.7]
FLARE = 0.95                     # how far the back flares out over one segment
THICK = 0.9
GRIP = (CX, -6.0, CZ)


def segment(m, fr, k, W, mats, last=False):
    """One segment on local +Y of fr (root centre at fr.t), back toward -X, edge toward +X."""
    spine, groove, flat, bevel, edge, tooth = mats
    strips = [(0.12, 1.0, spine), (0.26, 0.62, groove), (0.56, 0.88, flat), (0.83, 0.5, bevel), (1.0, 0.2, edge)]
    x_edge = W * 0.5
    if not last:
        # (y0, y1, flare fraction of the back, edge cut back) : back flares out toward the front, the edge-side
        # front corner is cut back in one step
        slices = [(0.0, 0.3, 0.12, 0.0), (0.3, 0.58, 0.42, 0.0), (0.58, 0.82, 0.72, 0.0), (0.82, 1.0, 1.0, 0.45)]
    else:
        slices = [(0.0, 0.3, 0.1, 0.0), (0.3, 0.48, 0.3, 0.2), (0.48, 0.62, 0.4, 0.9), (0.62, 0.74, 0.5, 1.6),
                  (0.74, 0.85, 0.6, 2.3), (0.85, 0.94, 0.7, 2.95), (0.94, 1.0, 0.8, 3.45)]
    seg_len = SEG_LEN * (1.5 if last else 1.0)
    for (a, b, fl, cut) in slices:
        x_b = -W * 0.5 - FLARE * fl
        x_e = x_edge - cut
        w = x_e - x_b
        if w < 0.25:
            continue
        x_prev = x_b
        for (xf, tf, mat) in strips:
            x_end = x_b + w * xf
            t = max(0.12, THICK * tf * ((1 - 0.35 * a) if last else 1))
            m.box((x_prev, seg_len * a, -t / 2), (x_end, seg_len * b + 0.02, t / 2), mat, fr, "seg")
            x_prev = x_end
    if not last:
        # the fang: from the flared front corner of the back, hooking forward over the gap
        xb = -W * 0.5 - FLARE
        f1 = fr @ F((xb + 0.35, SEG_LEN - 0.9, 0), rz=10)
        m.box((-0.55, 0, -0.36), (0.45, 1.6, 0.36), tooth, f1, "fang")
        f2 = f1 @ F((0, 1.55, 0), rz=-32)
        m.box((-0.32, 0, -0.25), (0.26, 1.25, 0.25), tooth, f2, "fang")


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
    spine = Mat("spine", pl.STEEL, tone=4.8, noise=0.05, streak=0.2, hl=1.8, rim=1.0)
    groove = Mat("groove", pl.STEEL, tone=6.8, noise=0.05, hl=0.6, rim=0.4)
    flat = Mat("flat", pl.STEEL, tone=3.2, noise=0.05, streak=0.25, hl=1.5, rim=1.0)
    bevel = Mat("bevel", pl.STEEL, tone=1.8, noise=0.05, streak=0.2, hl=1.0, rim=0.9)
    edge = Mat("edge", pl.EDGE, tone=0.4, noise=0.05, hl=0.6, rim=1.0)
    tooth = Mat("tooth", pl.STEEL, tone=3.0, noise=0.05, hl=1.8, rim=1.3)
    thread = Mat("thread", pl.THREAD, tone=1.0, noise=0.1, hl=0.6, rim=0.5)
    bronze = Mat("bronze", pl.BRONZE, tone=2.0, noise=0.12, hl=1.5, rim=1.0)
    bronze_dk = Mat("bronze_dk", pl.BRONZE, tone=3.4, noise=0.12, hl=1.1, rim=1.0)
    ya, yb, rings = HILT0 + 0.45, HILT1 - 0.55, 5
    pitch = (yb - ya) / rings
    core = Mat("core", pl.RENJI_WRAP, tone=3.4, noise=0.08, hl=0.6,
               pattern=pl.wrap_core(pitch, ya + pitch / 2, ya, yb, 0.8), alts=[pl.DARK])
    cord = Mat("cord", pl.RENJI_WRAP, tone=2.0, noise=0.08, hl=1.3, pattern=pl.cord_twist())
    mats = (spine, groove, flat, bevel, edge, tooth)

    # ---- six segments, each turned a little toward the back (a gentle overall curve)
    fr = hk.Frame(t=(CX, BLADE0, CZ))
    for k, W in enumerate(WIDTHS):
        segment(m, fr, k, W, mats, last=(k == len(WIDTHS) - 1))
        if k < len(WIDTHS) - 1:
            # the thread across the gap, on the blade's centre line, and a knot on it
            m.box((-0.22, SEG_LEN - 0.1, -0.22), (0.22, SEG_LEN + GAP + 0.1, 0.22), thread, fr, "thread")
            m.box((-0.4, SEG_LEN + GAP * 0.5 - 0.18, -0.36), (0.4, SEG_LEN + GAP * 0.5 + 0.18, 0.36), thread, fr,
                  "thread_knot")
        fr = fr @ F((0, SEG_LEN + GAP, 0), rz=2.0)

    base = hk.Frame(t=(CX, 0, CZ))
    # ---- habaki, guard, hilt
    m.box((-1.65, BLADE0 - 0.35, -0.58), (1.7, BLADE0 + 0.7, 0.58), bronze, base, "habaki")
    jagged_guard(m, base, GUARD0, GUARD1, bronze, bronze_dk)
    m.octagon(base, HILT1 - 0.7, HILT1, 1.04, bronze, "fuchi")
    sp.oct_hilt(m, base, ya, yb, 0.88, core, cord, rings=rings, ring_len=0.46, raise_=0.13)
    m.octagon(base, HILT0 - 0.35, HILT0 + 0.5, 1.04, bronze, "kashira")
    m.octagon(base, POMMEL, HILT0 - 0.3, 0.66, bronze_dk, "kashira_cap", sides=4)

    # ---- display
    hk.sword_display(m, GRIP, tp_rot=(0, 90, -10), fp_rot=(0, 105, 18), fp_nudge=(0, 1.5, 0))
    return m
