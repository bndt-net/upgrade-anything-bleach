"""Private parts and patterns for one Modeler's set (Ryujin Jakka, Shinso, Benihime, Suzumebachi families and the
plain blades). Builds on heldkit / swordparts / palettes without changing them.

flame(...)        a licking tongue of fire: dark-red outline, orange body, yellow-white core, pointed dark tip
arc_bar(...)      a bar bent along a circular / spiral arc in the local XZ plane (tsuba swirls, rings)
grain(...)        crisp wood grain: wavy dark lines along local Y, a few knots
cracks(...)       short glowing heat cracks across a blade flat (alt ramp 1)
seam_stitch(...)  a running cross-stitch along a line (alt ramp 1)
Patterns return (tone_delta, alt_index) like the palettes ones; no soft gradients, every mark is a hard edge.
"""
import math

import numpy as np

import heldkit as hk
import palettes as pl
from heldkit import F, Mat, ramp

# ---- extra ramps (light -> dark)
FIRE_RED = ramp("ff6a28", "e8401a", "c42a10", "9a1a08", "6e0e04", "420602")
WHITE_HOT = ramp("ffffff", "fffbea", "fff0b8", "ffd878", "ffb040", "f08020")
CHARCOAL = ramp("4a4442", "34302e", "262322", "1c1a19", "141312", "0d0c0c", "070606")
HEAT = ramp("ffd070", "ff9a30", "e8601a", "b83a10", "7a200a", "4a1206")
OAK = ramp("d8a66c", "bc8a52", "a2723f", "885c31", "6e4826", "54361b", "3a2410", "241608")
BAMBOO_DARK = ramp("8a6a4a", "6e5238", "56402a", "40301f", "2c2015", "1c140c")
GOLD_HI = ramp("fffbd0", "ffe880", "f8cc38", "e0aa1c", "bc8810", "8e640a", "5e4004", "3a2802")
HORNET_BLACK = ramp("5c5a64", "3c3a44", "2a2830", "1e1c22", "141318", "0c0b0e")
SILVER_BLUE = ramp("ffffff", "eef4fb", "d8e4f0", "bccce0", "9cb0c8", "7c92ae", "5c7290", "40526c")
RED_THREAD = ramp("ff7a88", "f0405a", "d0203e", "a8142e", "7c0c20", "520614")
BONE_WARM = ramp("fffbf0", "f4ecda", "e8dcc2", "d6c6a6", "c0ae8c", "a49272", "84735a", "5e5040")


def crisp(mats, noise=0.04, streak=0.15):
    """Quieten the kit's katana_mats() noise so the surfaces read as hard-edged pixel art, not grain."""
    for k in ("spine", "flat", "ha", "edge", "fit", "fit_dk"):
        if k in mats:
            mats[k].noise = min(mats[k].noise, noise)
            mats[k].streak = min(mats[k].streak, streak)
    return mats


# ----------------------------------------------------------------------------- fire
def flame_mats(emit=15):
    """(rim, body, core, tip): the layers of one tongue from the outside in, and the dark top."""
    kw = dict(noise=0.05, hl=0.6, rim=0.5, light=0.15, ao=0.0, emit=emit)
    rim = Mat("fl_rim", FIRE_RED, tone=0.9, **kw)
    body = Mat("fl_body", pl.FLAME, tone=3.6, **kw)
    core = Mat("fl_core", pl.FLAME, tone=1.2, **kw)
    tip = Mat("fl_tip", FIRE_RED, tone=2.6, **kw)
    return rim, body, core, tip


PROFILE = (0.62, 0.92, 1.0, 0.8, 0.52, 0.26)


def flame(m, fr, length, width, mats, thick=0.45, sway=(-4, -9, 6, -12, 10, -8), steps=5, name="flame"):
    """A tongue of fire rising on local +Y of fr, flat in the local XY plane.

    The outline (rim colour) is `steps` stacked slabs following PROFILE (swells, then tapers to a point), each turned
    by the next `sway` angle about Z so the tongue licks in an S. Inside it, slightly thicker so they show on both
    faces, sit the orange body (lower 3/5) and the yellow-white core (lower 2/5); the top slab is the dark tip."""
    rim, body, core, tip = mats
    prof = PROFILE[:steps] if steps <= len(PROFILE) else PROFILE
    seg = length / steps
    f = fr
    frames = []
    for i in range(steps):
        w = width * prof[min(i, len(prof) - 1)]
        mat = tip if i == steps - 1 else rim
        m.box((-w / 2, 0, -thick / 2), (w / 2, seg + 0.08, thick / 2), mat, f, name)
        frames.append((f, w))
        f = f @ F((0, seg, 0), rz=sway[i % len(sway)])
    nb = max(1, int(round(steps * 0.6)))
    nc = max(1, int(round(steps * 0.4)))
    for i in range(nb):
        fi, w = frames[i]
        top = seg + 0.08 if i < nb - 1 else seg * 0.7
        m.box((-w * 0.31, 0.15 if i == 0 else 0, -thick / 2 - 0.1), (w * 0.31, top, thick / 2 + 0.1), body, fi,
              name + "_b")
    for i in range(nc):
        fi, w = frames[i]
        top = seg + 0.08 if i < nc - 1 else seg * 0.6
        m.box((-w * 0.14, 0.3 if i == 0 else 0, -thick / 2 - 0.2), (w * 0.14, top, thick / 2 + 0.2), core, fi,
              name + "_c")
    return f


# ----------------------------------------------------------------------------- geometry
def arc_bar(m, fr, r0, r1, a0, a1, segs, w, y0, y1, mat, cx=0.0, cz=0.0, name="arc"):
    """A flat bar of radial width w bent along a spiral in the local XZ plane of fr (radius r0 -> r1 while the angle
    goes a0 -> a1 degrees, 0 = +X, 90 = +Z), from local y0 to y1."""
    for i in range(segs):
        g0, g1 = i / segs, (i + 1) / segs
        gm = (g0 + g1) / 2
        a = math.radians(a0 + (a1 - a0) * gm)
        r = r0 + (r1 - r0) * gm
        L = abs(math.radians(a1 - a0)) * r / segs + 0.12
        p = (cx + r * math.cos(a), 0.0, cz + r * math.sin(a))
        # local X radial, local Z tangent: turn about Y by -a (Ry(+t) turns +X toward -Z)
        sf = fr @ F(p, ry=-math.degrees(a))
        m.box((-w / 2, y0, -L / 2), (w / 2, y1, L / 2), mat, sf, name)


# ----------------------------------------------------------------------------- patterns
def grain(period=1.1, wave=0.35, freq=0.9, dark=1.2, knots=0.06, seed=2.0, alt=None, duty=0.3):
    """Wood grain: hard dark lines running along local Y, wavering; sparse knots (dark rings). Keep period * texel
    density >= 3 so a line is a whole texel, not a dot."""
    def f(P, n, el, d):
        q = el.to_local(P)
        u = q[:, 0] + q[:, 2] * 0.7                      # across the grain
        v = q[:, 1]
        ph = (u + wave * np.sin(v * freq + u * 1.7)) / period
        line = (ph % 1.0) < duty
        cell = np.floor(np.stack([q[:, 0] * 0.5, q[:, 1] / 3.0, q[:, 2] * 0.5], 1))
        h = hk.hash3(cell + seed)
        kc = np.floor(v / 3.0) * 3.0 + 1.5
        kn = (h < knots) & (np.abs(v - kc) < 0.45)
        dt = np.where(line, dark, 0.0) + np.where(kn, dark * 1.2, 0.0)
        if alt is None:
            return dt, None
        return dt, np.where(line | kn, alt, 0)
    return f


def cracks(period=2.1, slope=0.9, width=0.13, reach=0.55, seed=4.0):
    """Short heat cracks running in from the edge side (+X end of the element) across a blade flat, alt ramp 1."""
    def f(P, n, el, d):
        q = el.to_local(P)
        x = (q[:, 0] - el.lo[0]) / max(1e-6, el.hi[0] - el.lo[0])       # 0 spine side .. 1 edge side
        y = q[:, 1]
        k = np.floor(y / period)
        h = hk.hash3(np.stack([k, k * 0.37 + seed, np.zeros_like(k)], 1))
        y0 = (k + 0.25 + 0.5 * h) * period
        start = 1.0 - reach * (0.5 + 0.5 * h)
        on_line = np.abs((y - y0) - slope * (1.0 - x) * (0.6 + h)) < width
        crk = on_line & (x > start)
        # a branch off each crack
        br = np.abs((y - y0) + 0.8 * slope * (1.0 - x) - 0.15) < width * 0.8
        crk |= br & (x > start + 0.12) & (x < start + 0.3)
        return np.where(crk, -0.5, 0.0), crk.astype(int)
    return f


def seam_stitch(axis_x, pitch=1.1, size=0.32, cz=8.0):
    """A cross-stitch (little X marks) along the model line x = axis_x(y), on any face; alt ramp 1."""
    def f(P, n, el, d):
        y = P[:, 1]
        dx = P[:, 0] - axis_x(y)
        k = ((y / pitch) % 1.0 - 0.5) * pitch
        on = (np.abs(np.abs(dx) - np.abs(k)) < 0.13) & (np.abs(dx) < size)
        return np.where(on, -0.3, 0.0), on.astype(int)
    return f


def stripes(axis, period, duty, offset=0.0, alt=1):
    """Hard stripes across a model axis, alt ramp `alt` (hornet bands)."""
    def f(P, n, el, d):
        v = ((P[:, axis] - offset) / period) % 1.0
        sel = v < duty
        return np.zeros(len(P)), np.where(sel, alt, 0)
    return f
