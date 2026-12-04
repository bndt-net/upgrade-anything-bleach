"""Shared helpers for the small passive creatures (Soul Society wildlife): hell_butterfly, spirit_koi, rukon_ayu.

Same space as geo.py: 16 px = 1 block, feet at y = 0, the mob faces NORTH (-Z), +X is the mob's LEFT.

  loft(bone, sections, mat)        rounded body along Z: each section (z0, z1, half_w, half_h, y_centre) is a
                                   stepped octagon (three crossed cubes), so the outline is curved from above and
                                   from the side (fish bodies)
  flat_poly(bone, poly, ...)       a flat shape (wing, fin) cut from a 2D polygon into thin axis-aligned strips;
                                   the stepped strip ends follow the curved outline (forks and swallowtails show)
  texel_pos(fc)                    (x, y, z) arrays, the file-space position of every texel of a face
  tint_paint(colfn)                Cube.paint: keeps the soft shading of a neutral-grey material and recolours
                                   each texel with colfn(x, y, z, face) -> (r, g, b) (positional patterns: koi
                                   patches, the ayu's gill spot, the butterfly's wing margin)
  poly_dist(poly, a, b, segs)      distance from points to chosen polygon edges (wing margins)
"""
import math

import numpy as np

from sculpt import smat

# Neutral material: tint_paint divides the shaded pixel by this base and multiplies by the wanted colour.
NEUTRAL = 180.0


def neutral(m, name="tint", noise=0.02, **attrs):
    """Grey material whose soft shading tint_paint turns into any colour."""
    return smat(m, name, "#b4b4b4", light="#e1e1e1", dark="#878787", edge="#4d4d4d", style="soft", noise=noise,
                **attrs)


# ----------------------------------------------------------------------------- shapes
def loft(bone, sections, mat, dens=1.0, k=(0.62, 0.86)):
    """sections: list of (z0, z1, hw, hh, yc). Each becomes three crossed cubes (full width x k0 height,
    k0 width x full height, k1 x k1), a stepped octagon in cross-section."""
    out = []
    for i, (z0, z1, hw, hh, yc) in enumerate(sections):
        L = z1 - z0
        e = 0.02 * (i % 2)      # neighbouring sections differ a hair so end faces never sit coplanar
        for j, (fw, fh) in enumerate(((1.0, k[0]), (k[0], 1.0), (k[1], k[1]))):
            d = 0.01 * j
            out.append(bone.cube((2 * hw * fw, 2 * hh * fh, L + e), o=(-hw * fw, yc - hh * fh, z0 - d), mat=mat,
                                 dens=dens))
    return out


def _intervals(poly, b):
    """Scanline: the a-intervals where the horizontal line at b crosses the polygon [(a, b), ...]."""
    xs = []
    n = len(poly)
    for i in range(n):
        a0, b0 = poly[i]
        a1, b1 = poly[(i + 1) % n]
        if (b0 <= b < b1) or (b1 <= b < b0):
            t = (b - b0) / (b1 - b0)
            xs.append(a0 + (a1 - a0) * t)
    xs.sort()
    return [(xs[i], xs[i + 1]) for i in range(0, len(xs) - 1, 2)]


def flat_poly(bone, poly, plane, origin, thick, mat, step=0.4, sign=1, dens=1.0, min_len=0.15, brange=None):
    """Fill the 2D polygon poly [(a, b), ...] with strips `step` wide along b.
    plane 'xz': a = sideways distance (x = origin.x + sign * a), b = z offset; the strips lie flat (wings, side fins).
    plane 'yz': a = y offset, b = z offset; the strips stand upright, `thick` along x (dorsal fin, tail).
    Each strip is sampled at three heights so its length covers the outline over its whole width.
    brange=(lo, hi): keep only the strips whose middle lies in lo <= b < hi."""
    bs = [p[1] for p in poly]
    b_lo, b_hi = min(bs), max(bs)
    n = max(1, int(math.ceil((b_hi - b_lo) / step - 1e-6)))
    st = (b_hi - b_lo) / n
    ox, oy, oz = origin
    out = []
    for i in range(n):
        b0, b1 = b_lo + i * st, b_lo + (i + 1) * st
        bm = (b0 + b1) / 2
        if brange is not None and not (brange[0] <= bm < brange[1]):
            continue                # this strip belongs to another bone (a fin split over two bones)
        ivs = _intervals(poly, bm)
        for a0, a1 in ivs:
            # widen slightly toward the outline at the strip's edges (the outline between samples)
            for bb in (b0 + st * 0.2, b1 - st * 0.2):
                for c0, c1 in _intervals(poly, bb):
                    if c1 > a0 and c0 < a1:
                        a0, a1 = min(a0, (a0 + c0) / 2), max(a1, (a1 + c1) / 2)
            L = a1 - a0
            if L < min_len:
                continue
            if plane == "xz":
                x0 = ox + (a0 if sign > 0 else -a1)
                c = bone.cube((L, thick, st), o=(x0, oy - thick / 2, oz + b0), mat=mat, dens=dens)
            else:
                c = bone.cube((thick, L, st), o=(ox - thick / 2, oy + a0, oz + b0), mat=mat, dens=dens)
            out.append(c)
    return out


# ----------------------------------------------------------------------------- paint
def texel_pos(fc):
    """File-space (x, y, z) of every texel centre of face fc (cube must not be rotated). Face orientation as in
    geo.py / preview.py (GeckoLib's own corner order)."""
    c = fc.cube
    x0, y0, z0 = c.o
    x1, y1, z1 = c.hi
    sx, sy, sz = c.s
    ys, xs = np.mgrid[0:fc.h, 0:fc.w]
    fx = (xs + 0.5) / fc.w
    fy = (ys + 0.5) / fc.h
    f = fc.face
    one = np.ones_like(fx)
    if f == "north":
        return x0 + fx * sx, y1 - fy * sy, z0 * one
    if f == "south":
        return x1 - fx * sx, y1 - fy * sy, z1 * one
    if f == "east":
        return x0 * one, y1 - fy * sy, z1 - fx * sz
    if f == "west":
        return x1 * one, y1 - fy * sy, z0 + fx * sz
    if f == "up":
        return x0 + fx * sx, y1 * one, z1 - fy * sz
    return x0 + fx * sx, y0 * one, z0 + fy * sz      # down


def tint_paint(colfn, glowfn=None):
    """Cube.paint that recolours the soft-shaded neutral face: pixel * colfn(x, y, z, face) / NEUTRAL.
    colfn returns an (h, w, 3) float array. glowfn (optional) returns (rgb array, mask) for the glow mask."""
    def fn(fc, face):
        x, y, z = texel_pos(fc)
        shade = fc.rgba[:, :, :3].astype(np.float64).mean(axis=2) / NEUTRAL
        col = colfn(x, y, z, face)
        rgb = np.clip(col * shade[..., None], 0, 255)
        fc.rgba[:, :, :3] = np.round(rgb).astype(np.uint8)
        fc.rgba[:, :, 3] = 255
        if glowfn is not None:
            g, mask = glowfn(x, y, z, face)
            if mask is not None and mask.any():
                gl = np.zeros_like(fc.glowa)
                gl[..., :3] = np.clip(np.round(g), 0, 255).astype(np.uint8)
                gl[..., 3] = 255
                fc.glowa[mask] = gl[mask]
    return fn


def paint_all(m, mat, colfn, glowfn=None):
    """Give every cube of material mat the positional tint paint."""
    p = tint_paint(colfn, glowfn)
    for c in m.all_cubes():
        if c.mat is mat:
            c.paint = p


def C(hexcol):
    h = hexcol.lstrip("#")
    return np.array([int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)], dtype=np.float64)


def fill(shape, col):
    out = np.empty(shape + (3,), dtype=np.float64)
    out[...] = col
    return out


def blend(base, col, t):
    """Per-texel blend: base (h, w, 3), col (3,) or (h, w, 3), t (h, w) in 0..1."""
    t = np.clip(t, 0, 1)[..., None]
    return base * (1 - t) + col * t


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def poly_dist(poly, a, b, segs):
    """Distance from the points (a, b) (arrays) to the polygon edges whose start index is in segs."""
    d = np.full(np.shape(a), 1e9)
    n = len(poly)
    for i in segs:
        p0 = np.array(poly[i])
        p1 = np.array(poly[(i + 1) % n])
        e = p1 - p0
        L2 = max(1e-9, float(e @ e))
        t = np.clip(((a - p0[0]) * e[0] + (b - p0[1]) * e[1]) / L2, 0, 1)
        dx = a - (p0[0] + t * e[0])
        dy = b - (p0[1] + t * e[1])
        d = np.minimum(d, np.sqrt(dx * dx + dy * dy))
    return d


def hashn(a, b, seed=0.0):
    """Smooth deterministic value noise in about [-1, 1] at points (a, b)."""
    return (np.sin(a * 1.7 + seed) * np.cos(b * 1.3 - seed * 0.7) + np.sin((a + b) * 0.9 + seed * 2.1) * 0.6) / 1.6
