"""Sculpting helpers for the second-generation (non-blocky) models.

Builds rounded and tapered shapes out of many small cubes, plus soft gradient paint styles.
Same coordinate space as geo.py (16 px = 1 block, feet at y = 0, mob faces -Z, +X = mob's left).

Shapes
  blob(bone, c, r, mat)          ellipsoid from stacked stepped-octagon slabs (2-3 cubes per slab)
  rseg(bone, p0, p1, w, h, mat)  rounded segment: two crossed cubes following p0 -> p1
  limb(bone, pts, widths, mat)   tapered rounded limb through points (stepped taper)
  spike(bone, p0, p1, w0, mat)   tapered point (horn tip, tooth, claw, spine) in n pieces
  curve(p0, p1, p2, p3, n)       cubic Bezier points, for horns / tails / tendrils / stalks
  plane_rect(...) / fan(...)     flat panels in the XY plane (bat-wing membrane, finger bones)

Paint styles (registered into geo.EXT_STYLES, used only by materials that name them):
  soft   smooth gradient, top-edge highlight, ambient shadow at the bottom of side faces
  hide   soft + mottled blotches and wrinkle marks (reptile / fish skin)
  shag   soft + strand streaks and dark gaps (fur tufts)
  robe   soft + vertical fold shading (cloaks)
  ivory  soft, warm, faint cracks (masks, bone)
  memb   dark membrane with veins
Tunables per material (set as attributes after creation): ao, hl, hgrad, curve, mottle.
"""
import math

import numpy as np

import geo
from geo import Mat, noise_grid, BAYER4, h01


# ----------------------------------------------------------------------------- vectors
def vadd(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def vsub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def vmul(a, s):
    return (a[0] * s, a[1] * s, a[2] * s)


def vlen(a):
    return math.sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2])


def vnorm(a):
    L = vlen(a) or 1.0
    return (a[0] / L, a[1] / L, a[2] / L)


def lerp(a, b, t):
    if isinstance(a, (int, float)):
        return a + (b - a) * t
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(len(a)))


def curve(p0, p1, p2, p3, n):
    """n+1 points on the cubic Bezier p0..p3."""
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        out.append(tuple(u * u * u * p0[k] + 3 * u * u * t * p1[k] + 3 * u * t * t * p2[k] + t * t * t * p3[k]
                         for k in range(3)))
    return out


# ----------------------------------------------------------------------------- oriented cubes
def _orient(d):
    """(rx, ry) so a cube's local -Z axis points along unit vector d (geo/preview file-space convention)."""
    ux, uy, uz = d
    rx = -math.degrees(math.asin(max(-1.0, min(1.0, uy))))
    if abs(ux) < 1e-6 and abs(uz) < 1e-6:
        ry = 0.0
    else:
        ry = math.degrees(math.atan2(-ux, -uz))
    return rx, ry


def oseg(bone, p0, p1, w, h, mat, overlap=0.0, dens=1.0, hide=(), roll=0.0):
    """Cube spanning p0 -> p1 with a w (local x) by h (local y) cross-section. roll turns it about its axis."""
    d = vsub(p1, p0)
    L = vlen(d)
    if L < 1e-6:
        return None
    rx, ry = _orient(vmul(d, 1 / L))
    c = vmul(vadd(p0, p1), 0.5)
    return bone.cube((w, h, L + overlap), c=c, mat=mat, rot=(round(rx, 3), round(ry, 3), round(roll, 3)),
                     piv=c, dens=dens, hide=hide)


def rseg(bone, p0, p1, w, h=None, mat=None, k=0.62, overlap=0.4, dens=1.0, roll=0.0):
    """Rounded segment: two crossed cubes (w x h*k and w*k x h). k=1 gives a single cube."""
    h = w if h is None else h
    out = [oseg(bone, p0, p1, w, h * k, mat, overlap, dens, roll=roll)]
    if k < 0.98:
        out.append(oseg(bone, p0, p1, w * k, h, mat, max(0.0, overlap - 0.12), dens, roll=roll))
    return [c for c in out if c is not None]


def limb(bone, pts, widths, mat, heights=None, k=0.62, overlap=0.5, sub=1, dens=1.0, roll=0.0):
    """Tapered rounded limb through pts. widths/heights give the cross-section at each point; every span
    is cut into `sub` pieces whose size steps down along the span."""
    heights = heights or widths
    out = []
    for i in range(len(pts) - 1):
        for j in range(sub):
            t0, t1 = j / sub, (j + 1) / sub
            a, b = lerp(pts[i], pts[i + 1], t0), lerp(pts[i], pts[i + 1], t1)
            tm = (t0 + t1) / 2
            w = lerp(widths[i], widths[i + 1], tm)
            h = lerp(heights[i], heights[i + 1], tm)
            out += rseg(bone, a, b, w, h, mat, k, overlap, dens, roll)
    return out


def spike(bone, p0, p1, w0, mat, w1=None, n=2, h0=None, overlap=0.25, dens=1.0, bend=None, roll=0.0):
    """Tapered point from p0 to p1 in n pieces (width w0 -> w1, default w0*0.35). bend=(dx,dy,dz) bows the
    middle of the spike (claws, horns)."""
    w1 = w0 * 0.35 if w1 is None else w1
    h0 = w0 if h0 is None else h0
    if bend is None:
        pts = [lerp(p0, p1, i / n) for i in range(n + 1)]
    else:
        mid = vadd(lerp(p0, p1, 0.5), bend)
        pts = curve(p0, lerp(p0, mid, 0.66), lerp(p1, mid, 0.66), p1, n)
    out = []
    for i in range(n):
        f = (i + 0.5) / n
        w = lerp(w0, w1, f)
        h = lerp(h0, h0 * w1 / w0, f)
        out.append(oseg(bone, pts[i], pts[i + 1], w, h, mat, overlap if i < n - 1 else 0.0, dens, roll=roll))
    return [c for c in out if c is not None]


def blob(bone, c, r, mat, layers=4, ring=3, rot=None, ylim=(-1.0, 1.0), dens=1.0, hide_down=False):
    """Ellipsoid (centre c, radii r) as stacked slabs. Each slab is a stepped octagon: two crossed cubes
    (ring=2) or three (ring=3, adds a 0.86 square). ylim crops it (e.g. (0, 1) = top half dome).
    rot rotates the whole blob about its centre. Slab cubes get slightly different heights so no two faces
    are coplanar (no z-fighting)."""
    cx, cy, cz = c
    rx, ry, rz = r
    out = []
    y_lo, y_hi = ylim
    for i in range(layers):
        f0 = y_lo + (y_hi - y_lo) * i / layers
        f1 = y_lo + (y_hi - y_lo) * (i + 1) / layers
        inner = 0.0 if f0 * f1 <= 0 else min(abs(f0), abs(f1))
        mid = abs((f0 + f1) / 2)
        s = 0.5 * (math.sqrt(max(0.0, 1 - inner * inner)) + math.sqrt(max(0.0, 1 - mid * mid)))
        s = max(s, 0.18)
        y0, y1 = cy + f0 * ry, cy + f1 * ry
        shapes = [(1.0, 0.58), (0.58, 1.0)]
        if ring >= 3:
            shapes.append((0.86, 0.86))
        for k, (ax, az) in enumerate(shapes):
            e = 0.06 * k
            hgt = (y1 - y0) - 2 * e
            if hgt <= 0.05:
                hgt = y1 - y0
                e = 0
            kw = {}
            if rot:
                kw = dict(rot=rot, piv=c)
            hide = ("down",) if (hide_down and i > 0) else ()
            out.append(bone.cube((2 * rx * s * ax, hgt, 2 * rz * s * az), o=(cx - rx * s * ax, y0 + e, cz - rz * s * az),
                                 mat=mat, dens=dens, hide=hide, **kw))
    return out


def bbox(bone, c, size, mat, r, dens=1.0, rot=None):
    """Chamfered box: three overlapping cubes, every edge stepped in by r."""
    sx, sy, sz = size
    kw = dict(rot=rot, piv=c) if rot else {}
    return [bone.cube((sx, sy - 2 * r, sz - 2 * r), c=c, mat=mat, dens=dens, **kw),
            bone.cube((sx - 2 * r, sy, sz - 2 * r), c=c, mat=mat, dens=dens, **kw),
            bone.cube((sx - 2 * r, sy - 2 * r, sz), c=c, mat=mat, dens=dens, **kw)]


def plate(bone, c, w, h, t, mat, layers=6, bulge=1.0, round_=1.0, dens=1.0, rot=None, rows=None):
    """Oval plate facing -Z (a mask): `layers` horizontal strips whose width follows an ellipse
    (round_=0 -> rectangle) and whose front bulges forward by up to `bulge` in the middle.
    rows: optional list of (row index -> extra kwargs) ignored; returns list of cubes in order top->bottom."""
    cx, cy, cz = c
    out = []
    for i in range(layers):
        f0 = -1 + 2 * i / layers
        f1 = -1 + 2 * (i + 1) / layers
        fm = (f0 + f1) / 2
        inner = 0.0 if f0 * f1 <= 0 else min(abs(f0), abs(f1))
        s = (1 - round_) + round_ * 0.5 * (math.sqrt(max(0, 1 - inner * inner)) + math.sqrt(max(0, 1 - fm * fm)))
        y0, y1 = cy + f1 * h / 2, cy + f0 * h / 2      # i = 0 is the top strip
        y0, y1 = min(y0, y1), max(y0, y1)
        b = bulge * (1 - fm * fm)
        kw = dict(rot=rot, piv=c) if rot else {}
        out.append(bone.cube((w * s, y1 - y0, t + b), o=(cx - w * s / 2, y0, cz - t / 2 - b), mat=mat, dens=dens, **kw))
    return out


# ----------------------------------------------------------------------------- flat panels (wings)
def plane_rect(bone, p0, p1, width, thick, mat, z=None, dens=1.0, overlap=0.0):
    """Flat strip in the XY plane from p0 to p1 (both (x, y) or (x, y, z)), `width` in-plane, `thick` along Z."""
    x0, y0 = p0[0], p0[1]
    x1, y1 = p1[0], p1[1]
    zz = z if z is not None else p0[2]
    L = math.hypot(x1 - x0, y1 - y0)
    if L < 1e-6:
        return None
    th = math.degrees(math.atan2(y1 - y0, x1 - x0))
    c = ((x0 + x1) / 2, (y0 + y1) / 2, zz)
    return bone.cube((L + overlap, width, thick), c=c, mat=mat, rot=(0, 0, round(-th, 3)), piv=c, dens=dens)


def _ray_hit(a, d, p, q):
    """Distance along ray a + s d to segment p-q (2D), and the segment parameter u; None if missed."""
    ex, ey = q[0] - p[0], q[1] - p[1]
    den = d[0] * ey - d[1] * ex
    if abs(den) < 1e-9:
        return None
    wx, wy = p[0] - a[0], p[1] - a[1]
    s = (wx * ey - wy * ex) / den
    u = (wx * d[1] - wy * d[0]) / den
    if s > 0 and -1e-6 <= u <= 1 + 1e-6:
        return s, u
    return None


def fan(bone, apex, boundary, z, mat, n=5, thick=0.2, scallop=None, dens=1.0, zstep=0.03):
    """Membrane filling the region seen from `apex` up to the polyline `boundary` (list of (x, y)), in the
    XY plane at depth z. Made of n radial strips, each in two pieces (narrow inner, wide outer) so they barely
    overlap. scallop[k] (0..1) pulls the free edge of boundary segment k inward in the middle (bat-wing
    trailing edge). Strips alternate a hair in Z so overlaps never z-fight."""
    scallop = scallop or [0.0] * (len(boundary) - 1)
    a0 = math.atan2(boundary[0][1] - apex[1], boundary[0][0] - apex[0])
    a1 = math.atan2(boundary[-1][1] - apex[1], boundary[-1][0] - apex[0])
    da = a1 - a0
    while da > math.pi:
        da -= 2 * math.pi
    while da < -math.pi:
        da += 2 * math.pi
    out = []

    def radius(th):
        d = (math.cos(th), math.sin(th))
        best = None
        for k in range(len(boundary) - 1):
            hit = _ray_hit(apex, d, boundary[k], boundary[k + 1])
            if hit:
                s, u = hit
                s *= 1 - scallop[k] * math.sin(math.pi * max(0, min(1, u)))
                if best is None or s < best:
                    best = s
        return best or 0.0

    step = da / n
    for i in range(n):
        th = a0 + step * (i + 0.5)
        R = min(radius(th), radius(a0 + step * (i + 0.15)), radius(a0 + step * (i + 0.85)))
        if R < 0.3:
            continue
        d = (math.cos(th), math.sin(th))
        zz = z + (zstep if i % 2 else 0.0)
        r_mid = R * 0.5
        w_in = 2 * r_mid * math.tan(abs(step) / 2) * 1.12 + 0.15
        w_out = 2 * R * math.tan(abs(step) / 2) * 1.08 + 0.15
        p_mid = (apex[0] + d[0] * r_mid, apex[1] + d[1] * r_mid)
        p_end = (apex[0] + d[0] * R, apex[1] + d[1] * R)
        out.append(plane_rect(bone, apex, p_mid, w_in, thick, mat, z=zz, dens=dens))
        out.append(plane_rect(bone, p_mid, p_end, w_out, thick, mat, z=zz + zstep * 0.5, dens=dens))
    return [c for c in out if c is not None]


# ----------------------------------------------------------------------------- paint
FACE_BIAS = {"north": 0.03, "west": 0.0, "east": -0.04, "south": -0.06, "up": 0.16, "down": -0.26}


def _lowfreq(seed, w, h, cell=3):
    gw, gh = w // cell + 2, h // cell + 2
    g = noise_grid(seed, gw, gh)
    g = np.kron(g, np.ones((cell, cell)))[:h, :w]
    # one box blur pass so blotches are soft
    p = np.pad(g, 1, mode="edge")
    return (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:] + p[1:-1, 1:-1]) / 5.0


def _ramp_pixels(ramp, v, ys, xs):
    """Continuous ramp lookup (edge, dark, base, light) with ordered dithering into half steps."""
    p = np.clip(v * (2.0 / 0.6) + BAYER4[ys % 4, xs % 4] * 0.45, 0, 3)
    q = np.clip(np.round(p * 2) / 2, 0, 3)
    lo = np.floor(q).astype(int)
    hi = np.minimum(lo + 1, 3)
    f = (q - lo)[..., None]
    pal = np.array(ramp, dtype=np.float64)
    col = pal[lo] * (1 - f) + pal[hi] * f
    return np.clip(np.round(col), 0, 255).astype(np.uint8)


def paint_soft(fc, cube, face, model_h, seed):
    mat = cube.mat
    style = mat.style
    w, h = fc.w, fc.h
    ys, xs = np.mgrid[0:h, 0:w]
    fy = (ys + 0.5) / h
    fx = (xs + 0.5) / w
    side = face in ("north", "south", "east", "west")
    v = np.full((h, w), 0.60 + FACE_BIAS[face])
    ao = getattr(mat, "ao", 0.14)
    hl = getattr(mat, "hl", 0.10)
    if side:
        v += 0.16 * (0.5 - fy)
        y_top, y_bot = cube.hi[1], cube.lo[1]
        wy = y_top - fy * (y_top - y_bot)
        v += getattr(mat, "hgrad", 0.16) * (wy / max(1.0, model_h) - 0.5)
        if h >= 3:
            v -= ao * np.clip((fy - 0.62) / 0.38, 0, 1) ** 1.5
            v += hl * (ys == 0)
        v -= getattr(mat, "curve", 0.10) * np.abs(2 * fx - 1) ** 3
    elif face == "up":
        r2 = (2 * fx - 1) ** 2 + (2 * fy - 1) ** 2
        v -= 0.07 * np.clip(r2 - 0.5, 0, 1)
    seedn = noise_grid(seed, w, h)
    v += mat.noise * seedn
    mot = getattr(mat, "mottle", 0.0)
    if mot:
        v += mot * _lowfreq(seed + "m", w, h)
    if style == "hide":
        lf = _lowfreq(seed + "b", w, h, 4)
        v -= 0.10 * (lf > 0.45)
        v += 0.05 * (lf < -0.5)
        wr = noise_grid(seed + "w", w, max(1, h // 3 + 1))
        rows = (ys % 3 == 1)
        v -= 0.07 * (rows & (wr[np.minimum(ys // 3, wr.shape[0] - 1), xs] > 0.55))
    elif style == "shag":
        col = noise_grid(seed + "c", w, 1)[0]
        v += 0.09 * col[None, :]
        v -= 0.11 * ((xs + (col[None, :] > 0).astype(int)) % 3 == 0) * (fy > 0.25)
        v += 0.06 * np.sin(ys * 1.1 + col[None, :] * 4.0)
    elif style == "robe":
        if side:
            ph = h01(seed) * 6.28
            v += 0.11 * np.sin(xs * 2 * math.pi / 5.0 + ph)
            v -= 0.06 * (np.sin(xs * 2 * math.pi / 5.0 + ph) < -0.85)
        v += 0.03 * _lowfreq(seed + "r", w, h, 4)
    elif style == "ivory":
        crack = noise_grid(seed + "k", w, h) > 0.95
        v -= 0.10 * crack
        v += 0.04 * _lowfreq(seed + "i", w, h)
    elif style == "memb":
        vein = (xs % 4 == 0) | (ys % 6 == 0)
        v += 0.08 * vein
    v = v - 0.06 * ((xs == 0) | (xs == w - 1)) * (1 if (w >= 4 and side) else 0)
    fc.rgba[:, :] = _ramp_pixels(mat.ramp, v, ys, xs)


for _s in ("soft", "hide", "shag", "robe", "ivory", "memb"):
    geo.EXT_STYLES[_s] = paint_soft


def smat(m, name, base, light=None, dark=None, edge=None, style="soft", noise=0.03, **attrs):
    """Register a material on model m with sculpt paint attributes (ao, hl, hgrad, curve, mottle)."""
    mt = m.mat(name, base, light=light, dark=dark, edge=edge, style=style, noise=noise)
    for k, v in attrs.items():
        setattr(mt, k, v)
    return mt


def glow_dot(col, rx=0.32, ry=0.36, cx=0.5, cy=0.5):
    """Decal: glowing oval (eye) in the middle of a face."""
    def fn(fc):
        fc.ellipse(cx, cy, rx, ry, col, glow=True)
    return fn
