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


# ----------------------------------------------------------------------------- generic katana
class Layout:
    """Positions along local Y of a katana built by katana(); all in model units."""
    pass


def katana_mats(wrap, same, fitting=None, blade=None, edge=None, ha_alt=None, cord=None, emit=0, fit_tone=2.2):
    """Standard material set. wrap / same: cord and ray-skin ramps, fitting: guard / collar metal."""
    import palettes as pl
    from heldkit import Mat
    blade = blade or pl.STEEL
    edge = edge or pl.EDGE
    fitting = fitting or pl.BRONZE
    cord = cord or wrap
    d = {
        "spine": Mat("spine", blade, tone=3.3, streak=0.35, hl=1.3, rim=0.6, emit=emit),
        "flat": Mat("flat", blade, tone=2.4, streak=0.3, hl=1.2, emit=emit),
        "ha": Mat("ha", blade, tone=2.0, streak=0.25, hl=1.0, pattern=pl.hamon(), alts=[ha_alt or edge], emit=emit),
        "edge": Mat("edge", edge, tone=1.2, noise=0.1, hl=1.0, emit=emit),
        "fit": Mat("fit", fitting, tone=fit_tone, noise=0.22, hl=1.4, rim=0.9),
        "fit_dk": Mat("fit_dk", fitting, tone=fit_tone + 1.3, noise=0.2, hl=1.0, rim=0.9),
        "wrap": wrap, "same": same, "cord": cord,
    }
    return d


def katana(m, mats, blade_len=26.0, width=2.6, width_tip=2.05, thick=0.76, thick_tip=0.58, curve=1.2,
           kissaki=(0.12, 4, 1.8), segs=10, hilt_len=9.5, hilt_r=0.9, rings=6, guard=None, guard_t=0.7,
           y_pommel=None, cx=8.0, cz=8.0, blade=True, strips=None, habaki=True, kashira=True, stub=None,
           hilt_rings=True):
    """A complete katana standing on +Y: kashira, wrapped hilt, fuchi, guard (callable
    guard(m, base, y0, y1)), habaki and blade. Returns a Layout with POMMEL, HILT0, HILT1, GUARD0, GUARD1,
    BLADE0, TIP, GRIP and base (the frame on the axis)."""
    import palettes as pl
    from heldkit import Mat
    L = Layout()
    total = 0.9 + hilt_len + guard_t + 0.05 + (blade_len if blade else 0)
    L.POMMEL = y_pommel if y_pommel is not None else max(-15.9, 8.0 - total / 2)
    L.HILT0 = L.POMMEL + 0.9
    L.HILT1 = L.HILT0 + hilt_len
    L.GUARD0, L.GUARD1 = L.HILT1, L.HILT1 + guard_t
    L.BLADE0 = L.GUARD1 + 0.05
    L.TIP = L.BLADE0 + blade_len
    L.GRIP = (cx, L.HILT1 - 2.3, cz)
    L.base = hk.Frame(t=(cx, 0, cz))
    base = L.base
    if blade:
        st = strips or [(0.27, 1.0, mats["spine"]), (0.52, 0.82, mats["flat"]), (0.80, 0.5, mats["ha"]),
                        (1.0, 0.2, mats["edge"])]
        if stub:      # only the first `stub` units of the blade (the rest has scattered / gone)
            f = stub / blade_len
            L.tip_frame, L.pieces = blade_fn(m, hk.Frame(t=(cx, L.BLADE0, cz)), stub, width, thick, st,
                                             segs=max(1, int(segs * f + 0.5)), curve=curve * f * f, kissaki=None,
                                             width_tip=width + (width_tip - width) * f,
                                             thick_tip=thick + (thick_tip - thick) * f)
        else:
            L.tip_frame, L.pieces = blade_fn(m, hk.Frame(t=(cx, L.BLADE0, cz)), blade_len, width, thick, st,
                                             segs=segs, curve=curve, kissaki=kissaki, width_tip=width_tip,
                                             thick_tip=thick_tip)
        if habaki:
            hw = width / 2
            m.box((-hw - 0.2, L.BLADE0, -thick * 0.75), (hw + 0.25, L.BLADE0 + 1.25, thick * 0.75), mats["fit"], base,
                  "habaki")
    if guard:
        guard(m, base, L.GUARD0, L.GUARD1)
    ya, yb = L.HILT0 + 0.45, L.HILT1 - 0.55
    pitch = (yb - ya) / max(1, rings)
    core = Mat("core", mats["wrap"], tone=3.0, noise=0.14, hl=0.6,
               pattern=pl.wrap_core(pitch, ya + pitch / 2, ya, yb, 0.8, cx, cz), alts=[mats["same"]])
    cord = Mat("cord", mats["cord"], tone=2.0, noise=0.14, hl=1.0, pattern=pl.cord_twist(cx, cz))
    m.octagon(base, L.HILT1 - 0.7, L.HILT1, hilt_r + 0.16, mats["fit"], "fuchi")
    oct_hilt(m, base, ya, yb, hilt_r, core, cord, rings=rings if hilt_rings else 0, ring_len=0.46, raise_=0.13)
    if kashira:
        m.octagon(base, L.HILT0 - 0.35, L.HILT0 + 0.5, hilt_r + 0.16, mats["fit"], "kashira")
        m.octagon(base, L.POMMEL, L.HILT0 - 0.3, hilt_r * 0.75, mats["fit_dk"], "kashira_cap", sides=4)
    return L


blade_fn = blade


# ----------------------------------------------------------------------------- guards
def guard_oval(rx=2.9, rz=2.15, steps=4, seppa=True):
    def g(m, base, y0, y1, mat, mat_dk):
        if seppa:
            m.ellipse_disc(base, y1, y1 + 0.12, rx * 0.6, rz * 0.53, mat_dk, steps=2, name="seppa")
            m.ellipse_disc(base, y0 - 0.12, y0, rx * 0.55, rz * 0.53, mat_dk, steps=2, name="seppa")
        m.ellipse_disc(base, y0, y1, rx, rz, mat, steps=steps, name="tsuba")
    return g


def ring_xz(m, fr, y0, y1, r, w, mat, n=8, name="ring"):
    """A flat ring in the local XZ plane: n plates on a circle of radius r, radial width w."""
    side = 2 * (r + w / 2) * math.tan(math.pi / n) + 0.05
    for i in range(n):
        a = 360.0 * i / n
        f = fr @ F(ry=a)
        m.box((r - w / 2, y0, -side / 2), (r + w / 2, y1, side / 2), mat, f, name)


def guard_ring(r=2.3, w=0.7, n=8, hub=1.3):
    """Round open ring tsuba (Sode no Shirayuki): an outer ring joined to the hub by four short spokes."""
    def g(m, base, y0, y1, mat, mat_dk):
        ring_xz(m, base, y0, y1, r, w, mat, n, "tsuba_ring")
        m.octagon(base, y0 - 0.05, y1 + 0.05, hub, mat_dk, "tsuba_hub")
        for a in (45, 135, 225, 315):
            f = base @ F(ry=a)
            m.box((hub - 0.1, y0 + 0.05, -0.28), (r - w / 2 + 0.1, y1 - 0.05, 0.28), mat, f, "tsuba_spoke")
    return g


def guard_windows(h=2.5, bar=0.55, mat_win=None):
    """Square tsuba with four windows (Senbonzakura): outer frame, a cross through the centre."""
    def g(m, base, y0, y1, mat, mat_dk):
        f = base @ F(ry=45)
        for sx in (-1, 1):
            m.box((sx * h - bar / 2, y0, -h - bar / 2), (sx * h + bar / 2, y1, h + bar / 2), mat, f, "tsuba")
            m.box((-h + bar / 2, y0, sx * h - bar / 2), (h - bar / 2, y1, sx * h + bar / 2), mat, f, "tsuba")
        m.box((-h, y0 + 0.04, -bar / 2), (h, y1 - 0.04, bar / 2), mat_dk, f, "tsuba_x")
        m.box((-bar / 2, y0 + 0.04, -h), (bar / 2, y1 - 0.04, h), mat_dk, f, "tsuba_x")
        m.octagon(base, y0 - 0.06, y1 + 0.06, 1.15, mat, "tsuba_hub")
        if mat_win is not None:     # thin coloured panes in the windows (Kageyoshi)
            for sx in (-1, 1):
                for sz in (-1, 1):
                    c = (sx * h / 2, sz * h / 2)
                    m.box((c[0] - h / 2 + bar / 2, (y0 + y1) / 2 - 0.08, c[1] - h / 2 + bar / 2),
                          (c[0] + h / 2 - bar / 2, (y0 + y1) / 2 + 0.08, c[1] + h / 2 - bar / 2), mat_win, f, "pane")
    return g


def guard_quatrefoil(r=1.45, lobe=0.85, w=0.36):
    """Four small open rings around the hub (Shinso's tsuba)."""
    def g(m, base, y0, y1, mat, mat_dk):
        m.octagon(base, y0 - 0.05, y1 + 0.05, 1.0, mat_dk, "tsuba_hub")
        for a in (45, 135, 225, 315):
            f = base @ F(ry=a) @ F((r, 0, 0))
            ring_xz(m, f, y0, y1, lobe, w, mat, 6, "lobe")
    return g


def guard_bar(hx=2.4, hz=1.1, teeth=True):
    """Rectangular bar tsuba, long across the blade (Zabimaru sealed)."""
    def g(m, base, y0, y1, mat, mat_dk):
        m.box((-hx, y0, -hz), (hx, y1, hz), mat, base, "tsuba")
        m.box((-hx + 0.35, y0, -hz - 0.35), (hx - 0.35, y1, hz + 0.35), mat, base, "tsuba")
        if teeth:
            for sx in (-1, 1):
                for z in (-0.6, 0.6):
                    x0, x1 = sx * hx, sx * (hx + 0.5)
                    m.box((min(x0, x1), y0 + 0.08, z - 0.3), (max(x0, x1), y1 - 0.08, z + 0.3), mat_dk, base, "tooth")
    return g


def blade_point(L, s):
    """Model point on the (straightened) blade centre line, s units from the blade root."""
    return np.array([8.0, L.BLADE0 + s, 8.0])


def guard_none():
    def g(m, base, y0, y1, mat, mat_dk):
        m.octagon(base, y0, y1, 1.25, mat_dk, "collar")
    return g


def petals(m, pts, mats, size=(0.7, 0.55, 0.12), seed=1):
    """Sakura petals: small thin plates at the given points, tumbled at random."""
    rng = np.random.default_rng(seed)
    for i, p in enumerate(pts):
        w, h, t = size
        k = 0.75 + 0.5 * rng.random()
        fr = F(tuple(p), rx=rng.uniform(-80, 80), ry=rng.uniform(0, 180), rz=rng.uniform(-80, 80))
        m.box((-w * k / 2, -h * k / 2, -t / 2), (w * k / 2, h * k / 2, t / 2), mats[i % len(mats)], fr, "petal")


def ribbon(m, fr, segs, w0, w1, t, mat, bend=(6, -7, -6), wave=9.0, name="ribbon"):
    """Flat cloth strip hanging down from fr along local -Y; segs = list of segment lengths."""
    n = len(segs)
    for i, L in enumerate(segs):
        w = w0 + (w1 - w0) * i / max(1, n - 1)
        m.box((-w / 2, -L - 0.05, -t / 2), (w / 2, 0.0, t / 2), mat, fr, name)
        rz, rx, ry = bend
        fr = fr @ F((0, -L, 0), rz=rz + 3 * (i % 2), rx=rx if i < n * 0.55 else wave, ry=ry)
    return fr


def tongue(m, fr, length, width, mats, curl=14.0, steps=3, thick=None, name="flame"):
    """A flame tongue / spike rising on local +Y of fr: `steps` stacked boxes, each narrower and turned by
    `curl` degrees about Z; mats[i] for step i (outer colour first)."""
    thick = width * 0.6 if thick is None else thick
    seg = length / steps
    for i in range(steps):
        f = 1 - i / steps
        w = width * f
        t = max(0.12, thick * f)
        m.box((-w / 2, 0, -t / 2), (w / 2, seg + 0.05, t / 2), mats[min(i, len(mats) - 1)], fr, name)
        fr = fr @ F((0, seg, 0), rz=curl)
    return fr


def crystal(m, fr, length, r, mat, name="crystal"):
    """An ice crystal spike along local +Y: square prism turned 45 degrees with a stepped point."""
    f = fr @ F(ry=45)
    m.box((-r, 0, -r), (r, length * 0.6, r), mat, f, name)
    m.box((-r * 0.6, length * 0.6 - 0.02, -r * 0.6), (r * 0.6, length * 0.85, r * 0.6), mat, f, name)
    m.box((-r * 0.28, length * 0.85 - 0.02, -r * 0.28), (r * 0.28, length, r * 0.28), mat, f, name)
