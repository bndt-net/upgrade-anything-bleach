"""wornkit: sculpting helpers for the worn charm models (generate_worn.py / worn_designs.py).

Everything here works in VIEWER coordinates, the way a person facing the wearer sees the charm:
    u  to the viewer's right   (= the wearer's left  = model -X)
    v  up                      (= model +Y)
    w  depth, AWAY from the viewer (front faces have the smallest w; = model +Z)
with (0, 0, 0) at the model centre (8, 8, 8), which CharmLayer puts on the anchor point. One unit is
one player pixel. The mirror between viewer and model space is handled here, so builders never
think about it.

Tools
  VF(t, rx, ry, rz)              a rigid placement in viewer space (compose with @)
  vbox(m, lo, hi, mat, vf)       one cuboid
  slab(m, sdf, ..., w0, w1)      extrude a 2D shape (signed-distance function of u, v) through w0..w1,
                                 rasterised on a px grid and greedily merged into few boxes.
                                 Stack several slabs at different depths for carved relief.
  rod(m, a, b, t, mat)           square bar between two 3D points (cords, struts, wire)
  cord(m, pts, t, mat)           poly-line of rods with knot cubes at the joints
  link(m, centre, d, side, ...)  one rounded chain link along direction d
  chain(m, pts, ...)             interlocked links (alternating 90 degrees) along a poly-line
  shapes: circle, rect, poly, ngon, union, inter, diff, offset (all sdf(U, V) -> array, < 0 inside)
  patterns (painting, viewer space): ink, grain, glow, stripes, combine
"""
import math

import numpy as np

import heldkit as hk
from heldkit import Frame, Mat, ramp  # noqa: F401  (re-exported for the designs)

C = 8.0
MIR = np.diag([-1.0, 1.0, 1.0])


# ----------------------------------------------------------------------------- frames
class VF:
    """Rigid placement in viewer space: p_world = R @ p_local + t."""

    def __init__(self, R=None, t=(0, 0, 0)):
        self.R = np.eye(3) if R is None else np.asarray(R, float)
        self.t = np.asarray(t, float)

    def __matmul__(self, o):
        return VF(self.R @ o.R, self.R @ o.t + self.t)

    def p(self, q):
        return self.R @ np.asarray(q, float) + self.t

    def model(self):
        """The same placement as a heldkit Frame in model space (local coords mirrored on x)."""
        return Frame(MIR @ self.R @ MIR, MIR @ self.t + C)


def vf(t=(0, 0, 0), rx=0.0, ry=0.0, rz=0.0):
    """Viewer-space frame at t rotated by Rz Ry Rx (degrees). rz > 0 turns +u toward +v
    (counter-clockwise as the viewer sees it); rx > 0 tips the top away from the viewer."""
    return VF(hk.Rz(rz) @ hk.Ry(ry) @ hk.Rx(rx), t)


ID = VF()


def to_model(p):
    p = np.asarray(p, float)
    return np.array([C - p[0], C + p[1], C + p[2]])


def vbox(m, lo, hi, mat, f=None, name=""):
    lo = np.asarray(lo, float)
    hi = np.asarray(hi, float)
    lo, hi = np.minimum(lo, hi), np.maximum(lo, hi)
    f = f or ID
    return m.box((-hi[0], lo[1], lo[2]), (-lo[0], hi[1], hi[2]), mat, f.model(), name)


def cube(m, c, r, mat, f=None, name="cube"):
    c = np.asarray(c, float)
    r = np.broadcast_to(np.asarray(r, float), (3,))
    return vbox(m, c - r, c + r, mat, f, name)


# ----------------------------------------------------------------------------- 2D shapes (sdf)
def circle(cu, cv, r):
    return lambda U, V: np.hypot(U - cu, V - cv) - r


def ellipse(cu, cv, ru, rv):
    return lambda U, V: (np.hypot((U - cu) / ru, (V - cv) / rv) - 1) * min(ru, rv)


def rect(u0, v0, u1, v1):
    cu, cv, hu, hv = (u0 + u1) / 2, (v0 + v1) / 2, abs(u1 - u0) / 2, abs(v1 - v0) / 2

    def f(U, V):
        dx, dy = np.abs(U - cu) - hu, np.abs(V - cv) - hv
        return np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0)
    return f


def _seg(U, V, a, b):
    ab = np.subtract(b, a)
    t = np.clip(((U - a[0]) * ab[0] + (V - a[1]) * ab[1]) / max(1e-12, ab @ ab), 0, 1)
    return np.hypot(U - (a[0] + t * ab[0]), V - (a[1] + t * ab[1]))


def poly(pts):
    """Any simple polygon (list of (u, v))."""
    pts = [tuple(map(float, p)) for p in pts]
    n = len(pts)

    def f(U, V):
        d = np.full(np.shape(U), np.inf)
        inside = np.zeros(np.shape(U), bool)
        for i in range(n):
            a, b = pts[i], pts[(i + 1) % n]
            d = np.minimum(d, _seg(U, V, a, b))
            cond = (a[1] > V) != (b[1] > V)
            xint = a[0] + (V - a[1]) * (b[0] - a[0]) / ((b[1] - a[1]) or 1e-12)
            inside ^= cond & (U < xint)
        return np.where(inside, -d, d)
    return f


def ngon(cu, cv, r, n, rot=90.0):
    return poly([(cu + r * math.cos(math.radians(rot + 360.0 * k / n)),
                  cv + r * math.sin(math.radians(rot + 360.0 * k / n))) for k in range(n)])


def stroke(pts, width):
    """A thick poly-line."""
    def f(U, V):
        d = np.full(np.shape(U), np.inf)
        for a, b in zip(pts[:-1], pts[1:]):
            d = np.minimum(d, _seg(U, V, a, b))
        return d - width / 2
    return f


def union(*fs):
    return lambda U, V: np.min([f(U, V) for f in fs], axis=0)


def inter(*fs):
    return lambda U, V: np.max([f(U, V) for f in fs], axis=0)


def diff(a, *bs):
    return lambda U, V: np.max([a(U, V)] + [-b(U, V) for b in bs], axis=0)


def offset(f, d):
    """Grow (d > 0) or shrink (d < 0) a shape."""
    return lambda U, V: f(U, V) - d


def xform2(f, cu=0.0, cv=0.0, ang=0.0, su=1.0, sv=1.0):
    """The shape f moved to (cu, cv), rotated by ang degrees (ccw) and scaled."""
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))

    def g(U, V):
        x, y = U - cu, V - cv
        return f((c * x + s * y) / su, (-s * x + c * y) / sv) * min(su, sv)
    return g


def mirror_u(f):
    return lambda U, V: np.minimum(f(U, V), f(-U, V))


# ----------------------------------------------------------------------------- extrusion
def _greedy(mask):
    """Rectangles (r0, c0, r1, c1) exclusive that exactly cover the True cells."""
    mask = mask.copy()
    H, W = mask.shape
    out = []
    for r in range(H):
        c = 0
        while c < W:
            if not mask[r, c]:
                c += 1
                continue
            c1 = c
            while c1 < W and mask[r, c1]:
                c1 += 1
            r1 = r + 1
            while r1 < H and mask[r1, c:c1].all():
                r1 += 1
            mask[r:r1, c:c1] = False
            out.append((r, c, r1, c1))
            c = c1
    return out


def slab(m, sdf, bounds, px, w0, w1, mat, f=None, name="slab", inset=0.0):
    """Extrude the region sdf < -inset of bounds (u0, v0, u1, v1) through depth w0..w1."""
    u0, v0, u1, v1 = bounds
    nc = max(1, int(round((u1 - u0) / px)))
    nr = max(1, int(round((v1 - v0) / px)))
    pu = (u1 - u0) / nc
    pv = (v1 - v0) / nr
    cu = u0 + (np.arange(nc) + 0.5) * pu
    cv = v1 - (np.arange(nr) + 0.5) * pv
    U, V = np.meshgrid(cu, cv)
    mask = sdf(U, V) < -inset
    els = []
    for r0, c0, r1, c1 in _greedy(mask):
        els.append(vbox(m, (u0 + c0 * pu, v1 - r1 * pv, w0), (u0 + c1 * pu, v1 - r0 * pv, w1), mat, f, name))
    return els


# ----------------------------------------------------------------------------- bars, cords, chains
def _basis(d, side=None):
    """Rotation whose columns are (x, y, z) with y along d; x roughly along `side`."""
    y = hk.vnorm(d)
    s = np.asarray(side if side is not None else (1, 0, 0), float)
    if abs(np.dot(hk.vnorm(s), y)) > 0.95:
        s = np.array([0.0, 0.0, 1.0]) if abs(y[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
    x = hk.vnorm(s - np.dot(s, y) * y)
    z = np.cross(x, y)
    return np.stack([x, y, z], 1)


def rod(m, a, b, t, mat, f=None, name="rod", side=None, tz=None, ext=0.0):
    """Bar of cross-section t x (tz or t) from a to b (viewer coords, through frame f)."""
    f = f or ID
    a, b = f.p(a), f.p(b)
    d = b - a
    L = float(np.linalg.norm(d))
    if L < 1e-6:
        return None
    side = f.R @ np.asarray(side, float) if side is not None else None
    R = _basis(d, side)
    mid = (a + b) / 2
    h, hz = t / 2, (tz if tz is not None else t) / 2
    return vbox(m, (-h, -L / 2 - ext, -hz), (h, L / 2 + ext, hz), mat, VF(R, mid), name)


def cord(m, pts, t, mat, f=None, name="cord", knots=True, side=None):
    pts = [np.asarray(p, float) for p in pts]
    for a, b in zip(pts[:-1], pts[1:]):
        rod(m, a, b, t, mat, f, name, side=side, ext=t * 0.35)
    return pts


def bez(p0, p1, p2, n):
    p0, p1, p2 = (np.asarray(p, float) for p in (p0, p1, p2))
    return [(1 - s) ** 2 * p0 + 2 * s * (1 - s) * p1 + s * s * p2 for s in np.linspace(0, 1, n + 1)]


def link(m, c, d, side, L, W, t, mat, f=None, name="link"):
    """Rounded chain link centred at c, long axis d, lying in the plane of (d, side):
    two long bars, two short bars and four corner cubes (cut corners read as round)."""
    R = _basis(d, side)
    F0 = (f or ID) @ VF(R, c)
    hl, hw, ht = L / 2, W / 2, t / 2
    k = t * 0.55
    vbox(m, (-hw, -hl + k, -ht), (-hw + t, hl - k, ht), mat, F0, name)
    vbox(m, (hw - t, -hl + k, -ht), (hw, hl - k, ht), mat, F0, name)
    vbox(m, (-hw + k, hl - t, -ht * 0.98), (hw - k, hl, ht * 0.98), mat, F0, name)
    vbox(m, (-hw + k, -hl, -ht * 0.98), (hw - k, -hl + t, ht * 0.98), mat, F0, name)


def chain(m, pts, L, W, t, mat, f=None, name="chain", start_side=(0, 0, 1), skip=(), bars=False):
    """Links along a poly-line, spaced so each one threads through the last (pitch L - 2t)."""
    pts = [np.asarray(p, float) for p in pts]
    seg = [(a, b) for a, b in zip(pts[:-1], pts[1:])]
    total = sum(np.linalg.norm(b - a) for a, b in seg)
    pitch = L - 2.2 * t
    n = max(1, int(total // pitch))
    k = 0
    out = []
    for i in range(n):
        s = (i + 0.5) * total / n
        acc = 0.0
        for a, b in seg:
            ln = np.linalg.norm(b - a)
            if acc + ln >= s or (a is seg[-1][0]):
                q = (s - acc) / max(ln, 1e-9)
                c = a + (b - a) * min(1.0, q)
                d = b - a
                break
            acc += ln
        side0 = np.asarray(start_side, float)
        side = side0 if k % 2 == 0 else np.cross(hk.vnorm(d), side0)
        if i not in skip:
            if bars and k % 2 == 1:
                # edge-on link: one slim bar (saves elements on long chains)
                rod(m, c - hk.vnorm(d) * (L / 2 - t / 2), c + hk.vnorm(d) * (L / 2 - t / 2), t, mat, f, name,
                    side=np.cross(hk.vnorm(d), side), tz=t * 1.1)
            else:
                link(m, c, d, side, L, W, t, mat, f, name)
        out.append(c)
        k += 1
    return out


# ----------------------------------------------------------------------------- painting (viewer space)
def vp(P):
    """Model points -> viewer (u, v, w)."""
    return C - P[:, 0], P[:, 1] - C, P[:, 2] - C


def vn(n):
    return np.array([-n[0], n[1], n[2]])


def front(n, lim=-0.5):
    return n[2] < lim


def ink(sdf, alt=1, only_front=True, lim=-0.5):
    """Paint alt ramp where the 2D shape covers (front faces by default)."""
    def f(P, n, el, d):
        if only_front and not front(n, lim):
            return None
        U, V, W = vp(P)
        return None, (sdf(U, V) < 0).astype(int) * alt
    return f


def tone(fn):
    """Tone delta from fn(U, V, W, n_viewer)."""
    def f(P, n, el, d):
        U, V, W = vp(P)
        return fn(U, V, W, vn(n)), None
    return f


def glow(cu, cv, cw, r, strength):
    """Lighter toward a point (inner light)."""
    return tone(lambda U, V, W, n: -strength * np.clip(1 - np.sqrt((U - cu) ** 2 + (V - cv) ** 2 + (W - cw) ** 2) / r, 0, 1))


def grain(freq=2.6, amp=0.7, axis="v"):
    """Wavy wood grain lines running along u (axis 'v' = lines stacked vertically)."""
    def fn(U, V, W, n):
        a, b = (V, U) if axis == "v" else (U, V)
        q = np.sin(a * freq * math.pi + 0.9 * np.sin(b * 1.3 + a * 0.7) + 0.4 * np.sin(b * 3.1))
        return np.where(q > 0.72, amp, np.where(q < -0.85, -amp * 0.5, 0.0))
    return tone(fn)


def stripes(period, duty, dt=0.8, along="v", phase=0.0):
    def fn(U, V, W, n):
        a = {"u": U, "v": V, "w": W}[along]
        return np.where(((a + phase) / period) % 1.0 < duty, dt, 0.0)
    return tone(fn)


def combine(*fs):
    """First pattern to paint an alt wins; tone deltas add."""
    def f(P, n, el, d):
        dt = np.zeros(len(P))
        alt = np.zeros(len(P), int)
        for g in fs:
            r = g(P, n, el, d)
            if r is None:
                continue
            a, b = r
            if a is not None:
                dt = dt + a
            if b is not None:
                alt = np.where(alt == 0, b, alt)
        return dt, alt
    return f


def along_el(period, duty, dt):
    """Bands along an element's own long (local Y) axis: twisted cord, bead rows."""
    def f(P, n, el, d):
        q = el.to_local(P)[:, 1]
        return np.where((q / period) % 1.0 < duty, dt, 0.0), None
    return f


def local_ink(sdf, frame, alt=1):
    """Paint alt where a 2D shape (in the local u, v of `frame`, a VF) covers; every face."""
    Rt = frame.R.T

    def f(P, n, el, d):
        U, V, W = vp(P)
        q = (np.stack([U, V, W], 1) - frame.t) @ Rt.T
        return None, (sdf(q[:, 0], q[:, 1]) < 0).astype(int) * alt
    return f


def spots(scale, thresh, alt=1, seed=0.0):
    """Blotches (rust, lichen): alt where a coarse hash is above thresh."""
    def f(P, n, el, d):
        U, V, W = vp(P)
        q = np.stack([U * scale + seed, V * scale, W * scale], 1)
        h = (hk.hash3(q) + hk.hash3(q * 0.5 + 3.3)) * 0.5
        return None, (h > thresh).astype(int) * alt
    return f
