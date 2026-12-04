"""Reusable sword parts for held models (see heldkit.py for the coordinate conventions).

blade(...)      curved or straight blade from short segments; each segment is several strips
                across the width (thick spine -> thin edge), chained and rotated to follow the sori
oct_hilt(...)   octagonal hilt core with raised octagonal wrap rings
chain(...)      interlocking links along a path, alternate links turned 90 degrees
crescent(...)   crescent blade from rotated arc segments, thick back, thin sharp outer edge
"""
import math

import numpy as np

import heldkit as hk
from heldkit import F, Frame


# ----------------------------------------------------------------------------- blade
def blade(m, base, length, width, thick, strips, segs=10, curve=0.0, kissaki=None,
          width_tip=None, thick_tip=None, overlap=0.06, name="blade", spine_off=0.0,
          point="spine", tip_bevel=None):
    """Build a blade standing on local +Y of frame `base` (base.t = centre of the blade root).

    width / thick        at the root; width_tip / thick_tip at the start of the kissaki
    strips               [(x_frac_end, thick_frac, mat), ...] from the spine (x = -w/2) to the
                         edge (x = +w/2); x_frac_end is cumulative (last must be 1.0)
    curve                sori: tip displacement toward the spine (-X), quadratic along the length
    kissaki              (fraction_of_length, slices, power): the edge sweeps up to meet the spine
    spine_off            shifts the spine line in x (lets a blade sit off-centre on its tang)
    point                "spine": the edge sweeps up to the spine (katana); "edge": the spine side is cut
                         back on a slant and the point is on the edge side (cleaver)
    tip_bevel            (width, thick_frac, mat): in the kissaki, a band of `mat` on the cut-back side
    Returns the frame at the tip and a list of (frame, half-width) along the blade.
    """
    width_tip = width if width_tip is None else width_tip
    thick_tip = thick if thick_tip is None else thick_tip
    kf, kn, kp = kissaki if kissaki else (0.0, 0, 1.0)
    body_len = length * (1 - kf)
    k_len = length - body_len

    def heading(s):          # s in [0, length]
        # derivative of x(s) = -curve * (s/length)^2  -> angle about Z (positive turns +Y to -X)
        dxds = -2 * curve * s / (length * length)
        return math.degrees(math.atan(-dxds))

    pieces = []
    fr = base
    seg_list = []
    for i in range(segs):
        s0, s1 = body_len * i / segs, body_len * (i + 1) / segs
        seg_list.append((s0, s1, False, i))
    for j in range(kn):
        s0 = body_len + k_len * j / kn
        s1 = body_len + k_len * (j + 1) / kn
        seg_list.append((s0, s1, True, j))

    prev_heading = 0.0
    for k, (s0, s1, in_k, j) in enumerate(seg_list):
        L = s1 - s0
        h = heading((s0 + s1) / 2)
        segf = fr @ F(rz=h - prev_heading)
        prev_heading = h
        sm = (s0 + s1) / 2
        if not in_k:
            f = sm / max(body_len, 1e-6)
            W = width + (width_tip - width) * f
            Tk = thick + (thick_tip - thick) * f
        else:
            W0 = width_tip
            g = (j + 0.5) / kn
            W = W0 * max(0.08, 1 - g ** kp)
            Tk = thick_tip * (1 - 0.55 * g)
        if in_k and point == "edge":
            x_sp = width_tip / 2 + spine_off - W
        elif in_k:
            x_sp = -width_tip / 2 + spine_off
        else:
            x_sp = -W / 2 + spine_off
        x_prev = x_sp
        alt = 1.0 + 0.035 * (k % 2)
        top = L + (overlap if k < len(seg_list) - 1 else 0)
        use = strips
        if in_k and tip_bevel:
            f0 = min(0.6, tip_bevel[0] / max(W, 1e-6))
            use = [(f0, tip_bevel[1], tip_bevel[2])] + [s_ for s_ in strips if s_[0] > f0 + 0.03]
        for (xf, tf, mat) in use:
            x_end = x_sp + W * xf
            if x_end - x_prev < 0.02:
                x_prev = x_end
                continue
            t = max(0.08, Tk * tf * alt)
            m.box((x_prev, 0, -t / 2), (x_end, top, t / 2), mat, segf, name)
            x_prev = x_end
        pieces.append((segf, W / 2))
        fr = segf @ F((0, L, 0))
        fr = Frame(fr.R, fr.t)
    return fr, pieces


# ----------------------------------------------------------------------------- hilt
def oct_hilt(m, fr, y0, y1, r, core, ring, rings=6, ring_len=0.55, raise_=0.18, taper=0.0,
             name="hilt"):
    """Octagonal hilt from y0 to y1 (local Y of fr) with evenly spaced raised wrap rings."""
    out = []
    if taper:
        mid = (y0 + y1) / 2
        out += m.octagon(fr, y0, mid + 0.01, r, core, name)
        out += m.octagon(fr, mid, y1, r * (1 - taper), core, name)
    else:
        out += m.octagon(fr, y0, y1, r, core, name)
    if rings:
        step = (y1 - y0) / rings
        for i in range(rings):
            c = y0 + step * (i + 0.5)
            rr = (r * (1 - taper) if (taper and c > (y0 + y1) / 2) else r) + raise_
            out += m.octagon(fr, c - ring_len / 2, c + ring_len / 2, rr, ring, name + "_ring")
    return out


# ----------------------------------------------------------------------------- chain
def basis_from(d, ref=(0, 0, 1)):
    y = hk.vnorm(d)
    ref = np.asarray(ref, float)
    if abs(np.dot(ref, y)) > 0.95:
        ref = np.array([1.0, 0, 0])
    x = hk.vnorm(np.cross(y, ref))
    z = np.cross(x, y)
    return np.stack([x, y, z], 1)


def link(m, fr, length, width, wire, mat, broken=False, name="link"):
    """One oval link in the local XY plane of fr, from y=0 to y=length."""
    w2 = width / 2
    c = wire * 0.4
    els = []
    # side bars
    els.append(m.box((-w2, c, -wire / 2), (-w2 + wire, length - c, wire / 2), mat, fr, name))
    if not broken:
        els.append(m.box((w2 - wire, c, -wire / 2), (w2, length - c, wire / 2), mat, fr, name))
    else:
        # broken link: the far side bar is a stub that stops short
        els.append(m.box((w2 - wire, length * 0.62, -wire / 2), (w2, length - c, wire / 2), mat, fr, name))
    # end bars
    els.append(m.box((-w2 + c, 0, -wire / 2), (w2 - c, wire, wire / 2), mat, fr, name))
    els.append(m.box((-w2 + c, length - wire, -wire / 2), (w2 - c, length, wire / 2), mat, fr, name))
    return els


def chain(m, pts, length, width, wire, mat, broken_last=False, ref=(0, 0, 1), twist0=0.0,
          name="chain"):
    """Links laid along a polyline `pts` (model coordinates); returns the frame of the last link's
    far end."""
    pts = [np.asarray(p, float) for p in pts]
    # resample the polyline at the link pitch
    pitch = length - 2 * wire * 0.95
    cum = [0.0]
    for a, b in zip(pts[:-1], pts[1:]):
        cum.append(cum[-1] + float(np.linalg.norm(b - a)))
    total = cum[-1]
    n = max(1, int(round(total / pitch)))

    def at(s):
        for k in range(len(pts) - 1):
            if s <= cum[k + 1] or k == len(pts) - 2:
                L = cum[k + 1] - cum[k]
                f = min(1.0, max(0.0, (s - cum[k]) / L))
                return pts[k] + (pts[k + 1] - pts[k]) * f
        return pts[-1]

    frames = []
    for i in range(n):
        p = at(i * pitch)
        d = at(i * pitch + length) - p
        B = basis_from(d, ref)
        twist = twist0 + (90.0 if i % 2 else 0.0)
        fr = Frame(B, p) @ F(ry=twist)
        frames.append(fr)
        link(m, fr, length, width if i % 2 == 0 else width * 0.92, wire, mat,
             broken=(broken_last and i == n - 1), name=name)
    last = frames[-1] @ F((0, length - wire, 0))
    return last, frames


# ----------------------------------------------------------------------------- crescent
def crescent(m, fr, radius, a0, a1, segs, w_mid, w_tip, t_back, t_edge, back, edge, name="crescent",
             edge_in=False):
    """Crescent in the local XY plane of fr, centred on fr.t, arc from angle a0 to a1 (degrees,
    0 = +X, counter-clockwise). Radial width tapers from w_mid (centre) to w_tip (horns); the
    inner part is thicker (back), the outer convex rim is the thin sharp edge (edge_in=True swaps
    them: thick convex back, sharp concave inner edge, like a sickle)."""
    for i in range(segs):
        g0, g1 = i / segs, (i + 1) / segs
        a = math.radians(a0 + (a1 - a0) * (g0 + g1) / 2)
        L = abs(math.radians(a1 - a0)) * radius / segs * 1.08
        mid = abs((g0 + g1) / 2 - 0.5) * 2         # 0 at centre, 1 at horns
        w = w_mid + (w_tip - w_mid) * mid ** 1.4
        t_b = t_back * (1 - 0.45 * mid)
        # segment frame: origin on the arc, local Y tangent, local X radial outward
        p = (radius * math.cos(a), radius * math.sin(a), 0)
        sf = fr @ F(p, rz=math.degrees(a))
        inner = w * 0.55
        if edge_in:
            m.box((0, -L / 2, -t_b / 2), (inner, L / 2, t_b / 2), back, sf, name)
            m.box((-(w - inner), -L / 2, -t_edge / 2), (0, L / 2, t_edge / 2), edge, sf, name)
        else:
            m.box((-inner, -L / 2, -t_b / 2), (0, L / 2, t_b / 2), back, sf, name)
            m.box((0, -L / 2, -t_edge / 2), (w - inner, L / 2, t_edge / 2), edge, sf, name)
