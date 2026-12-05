"""Preview sheet of VFX pass 10: the Shikai releases and the Shikai attacks with their big-moment shapes.

    python ModSource/tools/vfx/preview_pass10.py            # ToTest/shikai_bursts.png: the nine Shikai releases
    python ModSource/tools/vfx/preview_pass10.py --attacks  # ToTest/shikai_attacks.png: the Shikai attacks

Built on preview_pass9.py (the same ray-cast scene, particles, attack lights and numpy port of big_moment.fsh): this file
adds numpy ports of shapes 17-32 to its shape_dist, the moon circle Sode no Shirayuki draws on the ground, and riding
slots for the shapes that follow a shot. Differences from the game besides pass 9's: the parts are not shaded apart
(Zangetsu's cleaver, the frozen dragon, Suzumebachi's crest and bands take the body and rim colours), a riding shape's
fade at the end is left out.
"""
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_vfx  # noqa: E402
import preview_pass9 as p9  # noqa: E402
import preview_vfx as pv  # noqa: E402
from preview_pass9 import sat, ease_out3, ease_out_back, box2, frac, gmod, ghash  # noqa: E402

TAU = 2 * math.pi
RIDES = [False]     # the slot being drawn rides its effect (big_moment.fsh gRides)
RIDING = {"getsuga", "ice_dragon", "flame_wave", "nake"}


def ln(v):
    return np.linalg.norm(v, axis=-1)


def v3(x, y, z):
    return np.stack(np.broadcast_arrays(x, y, z), -1)


def capsule(p, a, b, ra, rb):
    a, b = np.asarray(a, float), np.asarray(b, float)
    pa, ba = p - a, b - a
    h = sat(np.sum(pa * ba, -1) / max(float(np.dot(ba, ba)) if ba.ndim == 1 else 1e-6, 1e-6))
    return ln(pa - ba * h[..., None]) - (ra + (rb - ra) * h)


def petal_streams(p, n, pitch, rad0, rad_k, spin, w_max, seg, pr):
    d = np.full(p.shape[:-1], 1e9)
    ang = np.arctan2(p[..., 1], p[..., 0])
    s_max = TAU * w_max / pitch
    for j in range(int(n)):
        off = spin + j * TAU / n
        aj = gmod(ang - off, TAU)
        k = np.floor(p[..., 2] / pitch - aj / TAU + 0.5)
        s = aj + TAU * k
        sc = (np.floor(s / seg) + 0.5) * seg
        for m in range(2):
            si = sc + (0.0 if m == 0 else np.where(s > sc, seg, -seg))
            ok = (si >= 0) & (si <= s_max)
            w = pitch * si / TAU
            jit = ghash(np.stack([si * 3.1, np.full_like(si, float(j)), np.full_like(si, 5.0)], -1))
            rho = rad0 + rad_k * w + (jit - 0.5) * 2.5 * pr
            a2 = si + off
            e = p - v3(rho * np.cos(a2), rho * np.sin(a2), w + (jit - 0.5) * 2.0 * pr)
            dp = (ln(e / np.array([pr, pr, pr * 0.4])) - 1.0) * pr * 0.4
            d = np.where(ok, np.minimum(d, dp), d)
    hull = np.maximum(np.hypot(p[..., 0], p[..., 1]) - (rad0 + rad_k * max(w_max, 0.0) + 2.5 * pr),
                      np.maximum(-p[..., 2], p[..., 2] - w_max) - 2.0 * pr)
    return np.minimum(d, np.maximum(hull, 1.5 * pr))


def fang(p, t, n, hl, hw, ht):
    b = np.cross(t, n)
    b = b / np.maximum(ln(b)[..., None], 1e-9)
    x, y, z = np.sum(p * t, -1), np.sum(p * n, -1), np.sum(p * b, -1)
    plate = np.maximum(np.maximum(np.abs(x) - hl, np.abs(y) - hw), np.abs(z) - ht)
    u = sat((y - hw) / (hw * 1.4))
    f = np.maximum(np.maximum((np.abs(x - hl * 0.3 - u * hl * 0.5) - hl * 0.5 * (1 - u)) * 0.7, hw - y),
                   np.maximum(y - hw * 2.4, np.abs(z) - ht))
    return np.minimum(plate, f)


def sd_zangetsu(q, r, height, age):
    rise = height * ease_out3(age / 0.2)
    ang = np.arctan2(q[..., 2], q[..., 0])
    thin = 1.0 - 0.45 * p9.smoothstep(0.6, 1.0, age)
    tongue = 0.16 * np.sin(ang * 5 + q[..., 1] * 1.3 - age * 14) + 0.08 * np.sin(ang * 9 - q[..., 1] * 2.2 - age * 21)
    rc = r * (0.5 + 0.22 * sat(q[..., 1] / max(height, 0.1)) + tongue) * thin
    top = q[..., 1] - rise * (0.85 + 0.15 * np.sin(ang * 6 + age * 11))
    col = np.maximum((np.hypot(q[..., 0], q[..., 2]) - rc) * 0.7, np.maximum(top, -q[..., 1]))
    bh = height * 0.42 * float(ease_out_back((age - 0.06) / 0.18))
    if bh < 0.02:
        return col
    y0, bw = height * 0.12, 0.22 * r
    b = q - np.array([0.95 * r, y0, 0.15 * r])
    slab = box2(b[..., 0], b[..., 1] - bh * 0.5, bw, bh * 0.5)
    slab = np.maximum(slab, (b[..., 1] - (bh - (b[..., 0] + bw) * 0.9)) * 0.74)
    blade = np.maximum(slab, np.abs(b[..., 2]) - 0.05 * r)
    blade = np.minimum(blade, capsule(b, (0, -0.4 * r, 0), (0, 0, 0), 0.05 * r, 0.05 * r))
    return np.minimum(col, blade)


def sd_sakura(q, r, height, age):
    spread = r * (0.35 + 0.65 * float(ease_out3(age / 0.5))) * (1 + 1.6 * float(p9.smoothstep(0.75, 1.3, age)))
    w_max = height * float(ease_out3((age - 0.04) / 0.4))
    d = petal_streams(q[..., [0, 2, 1]], 3.0, height * 0.5, spread * 0.6, spread * 0.4 / max(height, 0.1), age * 3.2,
                      w_max, 0.38, 0.12 * r)
    bt = height * 0.55 * (1 - min(1.0, age / 0.2))
    if bt > 0.02:
        b = q - np.array([0, height * 0.2, 0.35 * r])
        d = np.minimum(d, np.maximum(box2(b[..., 0], b[..., 1] - bt * 0.5, 0.05 * r, bt * 0.5), np.abs(b[..., 2]) - 0.012 * r))
    return d


def sd_dragon_coil(q, r, height, age):
    coil, pitch = 1.3 * r, height / 1.25
    s_max = max(TAU * 1.25 * float(ease_out3(age / 0.45)), 0.05)
    a = np.arctan2(q[..., 2], q[..., 0])
    a = np.where(a < 0, a + TAU, a)
    k = np.floor(q[..., 1] / pitch - a / TAU + 0.5)
    s = np.clip(a + TAU * k, 0, s_max)
    cs = v3(coil * np.cos(s), pitch * s / TAU, coil * np.sin(s))
    f = s / s_max
    tube = r * (0.1 + 0.2 * f)
    dv = q - cs
    saw = np.abs(frac(s * 2) - 0.5) * 2
    d = (ln(dv) - tube * (1 + 0.7 * sat(dv[..., 1] / tube) * (1 - saw))) * 0.8
    hc = np.array([coil * math.cos(s_max), pitch * s_max / TAU, coil * math.sin(s_max)])
    tg = np.array([-coil * math.sin(s_max), pitch / TAU, coil * math.cos(s_max)])
    tg /= np.linalg.norm(tg)
    hd = tg * 0.6 + np.array([0, 0.75, 0]) + np.array([math.cos(s_max), 0, math.sin(s_max)]) * 0.45
    hd /= np.linalg.norm(hd)
    sd = np.cross(hd, [0, 1, 0]) + 1e-4
    sd /= np.linalg.norm(sd)
    u2 = np.cross(sd, hd)
    u2 /= np.linalg.norm(u2)
    hb = hc - hd * 0.1 * r + u2 * 0.18 * r
    head = capsule(q, hc, hc + hd * 0.95 * r, 0.32 * r, 0.1 * r)
    head = np.minimum(head, capsule(q, hb + sd * 0.12 * r, hb + sd * 0.32 * r - hd * 0.7 * r + u2 * 0.35 * r, 0.06 * r, 0.012 * r))
    head = np.minimum(head, capsule(q, hb - sd * 0.12 * r, hb - sd * 0.32 * r - hd * 0.7 * r + u2 * 0.35 * r, 0.06 * r, 0.012 * r))
    return np.minimum(d, head)


def sd_moon_column(q, r, height, age):
    hh = height * float(ease_out3((age - 0.5) / 0.2))
    w = 0.06 * r * (1 - 0.6 * min(1.0, max(0.0, (age - 0.8) / 0.6)))
    d = np.maximum(np.abs(np.hypot(q[..., 0], q[..., 2]) - r * 0.96) - w, np.maximum(-q[..., 1], q[..., 1] - hh))
    return np.maximum(d, 0.06 - hh)


def sd_zabimaru_sweep(q, r, height, age):
    big_r = 2.3 * r * float(ease_out_back(age / 0.12))
    lam = 2.4
    head = 0.5 + 5.0 * float(ease_out3((age - 0.06) / 0.5))
    y0 = height * 0.55
    phi = np.arctan2(q[..., 2], q[..., 0])
    dphi = gmod(head - phi, TAU)
    tt = np.where(dphi > lam + (TAU - lam) * 0.5, 1.0, 1.0 - np.minimum(dphi, lam) / lam)
    n_seg = 8.0
    idx = np.minimum(np.floor(tt * n_seg), n_seg - 1)
    d = np.full(q.shape[:-1], 1e9)
    for m in range(2):
        ii = np.clip(idx + (0.0 if m == 0 else np.where(frac(tt * n_seg) > 0.5, 1.0, -1.0)), 0, n_seg - 1)
        tc = (ii + 0.5) / n_seg
        th = head - lam * (1 - tc)
        rho = big_r * (0.3 + 0.7 * tc)
        c = v3(rho * np.cos(th), y0 - 0.15 * r * (1 - tc), rho * np.sin(th))
        tg = v3(0.7 * big_r * np.cos(th) - rho * lam * np.sin(th), 0.0, 0.7 * big_r * np.sin(th) + rho * lam * np.cos(th)) + 1e-5
        tg = tg / ln(tg)[..., None]
        spd = np.hypot(0.7 * big_r, rho * lam)
        up = np.zeros_like(tg)
        up[..., 1] = 1
        d = np.minimum(d, fang(q - c, tg, up, 0.42 * spd / n_seg, 0.13 * r, 0.04 * r))
    th2 = head - lam * (1 - tt)
    rho2 = big_r * (0.3 + 0.7 * tt)
    return np.minimum(d, ln(q - v3(rho2 * np.cos(th2), y0 - 0.15 * r * (1 - tt), rho2 * np.sin(th2))) - 0.035 * r)


def sd_flame_pillar(q, r, height, age):
    burst = float(ease_out_back((age - 0.05) / 0.16))
    hgt = height * float(ease_out3((age - 0.03) / 0.25))
    ang = np.arctan2(q[..., 2], q[..., 0])
    flick = 0.5 * np.sin(ang * 5 + q[..., 1] * 1.7 - age * 13) + 0.3 * np.sin(ang * 3 - q[..., 1] * 2.9 - age * 19)
    yy = sat(q[..., 1] / max(hgt, 0.1))
    rr = r * burst * (0.8 + 0.22 * flick) * (1 - 0.6 * yy * yy)
    top = q[..., 1] - hgt * (0.8 + 0.2 * np.sin(ang * 4 + age * 9))
    d = np.maximum((np.hypot(q[..., 0], q[..., 2]) - rr) * 0.6, np.maximum(top * 0.6, -q[..., 1]))
    if height >= 5 and age < 0.2:
        b = q - np.array([0, 0.25 * height, 0])
        d = np.minimum(d, np.maximum(box2(b[..., 0], b[..., 1] - 0.22 * height, 0.05 * r, 0.22 * height), np.abs(b[..., 2]) - 0.012 * r))
    return d


def sd_extend(q, r, length, age):
    ext = float(ease_out3(age / 0.07)) * (1 - float(p9.smoothstep(0.18, 0.36, age)))
    blade_l = max(length * ext, 0.02)
    tip_l = min(0.7 * r, blade_l)
    w = 0.1 * r * sat((blade_l - q[..., 2]) / max(tip_l, 1e-3))
    d = np.maximum(np.maximum(np.abs(q[..., 0]) - w, np.abs(q[..., 1]) - 0.025 * r), np.maximum(-q[..., 2], q[..., 2] - blade_l)) * 0.8
    g = float(ease_out3(age / 0.3))
    d = np.minimum(d, np.hypot(np.hypot(q[..., 0], q[..., 1]) - r * (0.25 + g), q[..., 2] - 0.2 * r) - 0.05 * r * (1 - g))
    tip_ring = 0.04 * r * (1 - min(1.0, max(0.0, (age - 0.08) / 0.12)))
    return np.minimum(d, np.hypot(np.hypot(q[..., 0], q[..., 1]) - 0.3 * r * min(1.0, age / 0.07), q[..., 2] - blade_l) - tip_ring)


def sd_net(q, r, hemi, age):
    rad = r * float(ease_out_back(age / 0.28))
    L = ln(q)
    shell = np.abs(L - rad) - 0.04 * r
    u = np.arctan2(q[..., 2], q[..., 0]) * 1.9098593
    v = np.arcsin(np.clip(q[..., 1] / np.maximum(L, 1e-3), -1, 1)) * 2.5464791
    line = np.minimum(0.5 - np.abs(frac(u + v) - 0.5), 0.5 - np.abs(frac(u - v) - 0.5)) * 0.4 * rad - 0.045 * r
    d = np.maximum(shell, line)
    if hemi > 0.5:
        d = np.maximum(d, np.maximum(-q[..., 1], q[..., 1] - rad * 1.1 * float(ease_out3(age / 0.4))))
    return d * 0.8


def sd_sting(q, r, height, age):
    sting_l = height * float(ease_out_back(age / 0.08))
    d = capsule(q, (0, 0, 0), (0, 0, sting_l), 0.11 * r, 0.004 * r) * 0.9
    opn = float(ease_out_back((age - 0.04) / 0.14)) * (1 - float(p9.smoothstep(0.35, 0.6, age)))
    c = q - np.array([0, 0, sting_l])
    ang = np.arctan2(c[..., 1], c[..., 0])
    rs = r * 0.75 * opn * (0.25 + 0.75 * np.abs(np.cos(2 * ang)) ** 3)
    crest = np.maximum((np.hypot(c[..., 0], c[..., 1]) - rs) * 0.6, np.abs(c[..., 2]) - 0.02 * r)
    crest = np.minimum(crest, np.hypot(np.hypot(c[..., 0], c[..., 1]) - 0.55 * r * opn, c[..., 2]) - 0.025 * r * (opn >= 0.01))
    return np.minimum(d, crest)


def sd_getsuga(q, r, age, rides):
    g = float(ease_out_back(age / 0.1)) if rides else 1 + 0.7 * float(ease_out3(age / 0.3))
    rad = max(r * g, 0.02)
    px = q[..., 0] * 0.819 - q[..., 1] * 0.574
    py = q[..., 0] * 0.574 + q[..., 1] * 0.819
    a = np.arctan2(px, py)
    span = 1.35
    k = sat(1 - np.abs(a) / span)
    zz = q[..., 2] + 0.5 * rad * (a / span) ** 2
    thick = 0.24 * rad * np.sqrt(k) * (1.0 if rides else 1 - 0.75 * min(1.0, age / 0.4))
    d = (np.hypot(np.hypot(px, py) - rad, zz * 2.5) - thick) / 2.5
    return np.maximum(d, (np.abs(a) - span) * rad * 0.5)


def sd_petal_cone(q, r, reach, age):
    return petal_streams(q, 4.0, 2.4, 0.18 * r, 0.3, -age * 10, reach * float(ease_out3(age / 0.22)), 0.45, 0.1 * r)


def sd_dragon_flight(q, r, length, age):
    z = np.clip(q[..., 2], -length, 0)
    f = -z / max(length, 0.01)
    ph = z * 1.4 / max(r, 0.1) + age * 10
    c = v3(0.5 * r * np.sin(ph) * f, 0.3 * r * np.sin(ph * 0.7 + 1.3) * f, z)
    tube = r * (0.3 + (0.05 - 0.3) * f)
    dv = q - c
    saw = np.abs(frac(z * 1.8 / max(r, 0.1)) - 0.5) * 2
    d = (ln(dv) - tube * (1 + 0.6 * sat(dv[..., 1] / tube) * (1 - saw))) * 0.7
    d = np.minimum(d, capsule(q, (0, 0.04 * r, -0.2 * r), (0, -0.04 * r, 0.8 * r), 0.34 * r, 0.1 * r))
    d = np.minimum(d, capsule(q, (0, -0.12 * r, -0.1 * r), (0, -0.4 * r, 0.62 * r), 0.14 * r, 0.05 * r))
    qa = np.concatenate([np.abs(q[..., :1]), q[..., 1:]], -1)
    return np.minimum(d, capsule(qa, (0.16 * r, 0.22 * r, -0.05 * r), (0.4 * r, 0.62 * r, -0.8 * r), 0.07 * r, 0.012 * r))


SPIKES = [(0.0, 1.0, 0.0), (0.8, 0.55, 0.2), (-0.75, 0.6, -0.1), (0.2, 0.5, 0.85), (-0.3, 0.45, -0.85), (0.65, 0.2, -0.7),
          (-0.6, 0.25, 0.7)]


def sd_ice_bloom(q, r, age):
    g = float(ease_out_back(age / 0.12))
    d = (np.abs(q[..., 0]) + np.abs(q[..., 1]) + np.abs(q[..., 2]) - 0.55 * r * g) * 0.57735
    for k, sp in enumerate(SPIKES):
        dr = np.array(sp) / np.linalg.norm(sp)
        length = r * g * (1.2 + 0.7 * float(ghash(np.array([float(k), 3.0, 7.0]))))
        d = np.minimum(d, capsule(q, (0, 0, 0), dr * length, 0.2 * r, 0.0) * 0.8)
    return d


def sd_whip(q, r, length, age):
    ext = float(ease_out3(age / 0.12)) * (1 - float(p9.smoothstep(0.3, 0.5, age)))
    whip_l = max(length * ext, 0.05)
    n_seg = max(4.0, math.floor(whip_l / (0.8 * r)))
    seg = whip_l / n_seg
    z = np.clip(q[..., 2], 0, whip_l)
    idx = np.minimum(np.floor(z / seg), n_seg - 1)
    d = np.full(q.shape[:-1], 1e9)
    for m in range(2):
        ii = np.clip(idx + (0.0 if m == 0 else np.where(frac(z / seg) > 0.5, 1.0, -1.0)), 0, n_seg - 1)
        zc = (ii + 0.5) * seg
        amp = 0.4 * r * np.sin(math.pi * zc / whip_l)
        ph = zc * 1.3 / r - age * 18
        tg = v3(amp * 1.3 / r * np.cos(ph), 0.0, 1.0)
        tg = tg / ln(tg)[..., None]
        up = np.zeros_like(tg)
        up[..., 1] = 1
        d = np.minimum(d, fang(q - v3(amp * np.sin(ph), 0.0, zc), tg, up, seg * 0.42, 0.13 * r, 0.04 * r))
    az = 0.4 * r * np.sin(math.pi * z / whip_l)
    return np.minimum(d, ln(q - v3(az * np.sin(z * 1.3 / r - age * 18), 0.0, z)) - 0.03 * r)


def sd_flame_wave(q, r, height, age):
    g = float(ease_out_back(age / 0.12))
    rad = max(r * 1.1 * g, 0.02)
    px, py = q[..., 0], q[..., 2] + rad
    a = np.arctan2(px, py)
    span = 1.25
    k = sat(1 - np.abs(a) / span)
    h_top = height * g * (0.35 + 0.65 * k) * (0.78 + 0.22 * np.sin(a * 9 + age * 17 + q[..., 1] * 1.5))
    thick = 0.16 * r * (0.4 + 0.6 * k) * (1 - 0.5 * sat(q[..., 1] / np.maximum(h_top, 0.01)))
    d = np.maximum(np.maximum(np.abs(np.hypot(px, py) - rad) - thick, (np.abs(a) - span) * rad * 0.5),
                   np.maximum(-q[..., 1] - height * 0.35, q[..., 1] - h_top))
    return d * 0.75


def sd_nake(q, r, age):
    g = max(float(ease_out_back(age / 0.08)), 0.02)
    a = np.abs(q - np.array([0, 0, -0.4 * r]))
    w, l_ = 0.32 * r * g, 0.95 * r * g
    d = (a[..., 0] / w + a[..., 1] / (w * 0.55) + a[..., 2] / l_ - 1) * w * 0.55 * 0.577
    ph = frac(age / 0.12)
    ring = np.hypot(np.hypot(q[..., 0], q[..., 1]) - r * (0.3 + 0.7 * ph), q[..., 2] + 0.4 * r + ph * 2.2 * r) - 0.05 * r * (1 - ph)
    return np.minimum(d, ring)


_BASE = p9.shape_dist


def shape_dist(kind, q, r, height, age):
    if kind < 17:
        return _BASE(kind, q, r, height, age)
    fn = {17: sd_zangetsu, 18: sd_sakura, 19: sd_dragon_coil, 20: sd_moon_column, 21: sd_zabimaru_sweep,
          22: sd_flame_pillar, 23: sd_extend, 24: sd_net, 25: sd_sting, 27: sd_petal_cone, 28: sd_dragon_flight,
          30: sd_whip, 31: sd_flame_wave}
    if kind in fn:
        return fn[kind](q, r, height, age)
    if kind == 26:
        return sd_getsuga(q, r, age, RIDES[0])
    if kind == 29:
        return sd_ice_bloom(q, r, age)
    return sd_nake(q, r, age)


p9.shape_dist = shape_dist      # big_moment() looks it up at call time


def moon_ground(img, world, sky, slot):
    """big_moment.fsh shape 20's circle on the terrain (drawn here on the picture before the pass, as an approximation)."""
    src, age, radius = slot["pos"], slot["age"], slot["radius"]
    env = float(p9.smoothstep(0, 0.12, age) * (1 - p9.smoothstep(slot["len"] * 0.75, slot["len"], age)))
    cy, sy = math.cos(slot["yaw"]), math.sin(slot["yaw"])
    fwd, side = np.array([-sy, 0, cy]), np.array([-cy, 0, -sy])
    v = world - src
    zone = (1 - p9.smoothstep(0.8, 2.0, np.abs(v[..., 1]))) * (~sky)
    rho = np.hypot(v[..., 0], v[..., 2])
    around = gmod(np.arctan2(v @ side, v @ fwd) + TAU, TAU)
    drawn = TAU * float(ease_out3(age / 0.35))
    drawn2 = TAU * float(ease_out3((age - 0.12) / 0.35))
    line = (1 - p9.smoothstep(0.05 * radius, 0.08 * radius, np.abs(rho - radius))) * (around <= drawn)
    line = np.maximum(line, 0.7 * (1 - p9.smoothstep(0.02 * radius, 0.04 * radius, np.abs(rho - 0.86 * radius))) * (around <= drawn2))
    fill = (1 - p9.smoothstep(radius * 0.9, radius, rho)) * (0.12 + 0.3 * float(p9.smoothstep(0.45, 0.55, age))) \
        * float(p9.smoothstep(0.2, 0.4, age))
    amt = (zone * env)[..., None]
    out = img * (1 - fill[..., None] * amt) + (slot["body"] * 0.4 + slot["rim"] * 0.6) * fill[..., None] * amt
    return out + slot["rim"] * (line[..., None] * 1.3 * amt)


def ride_slot(kw, sim, start_tick, tick, campos):
    """VfxBigMoment's riding slot for a Shikai trail shape: at the shot, facing (and pitched with) its travel."""
    s = sim.scale
    d = sim.F
    return dict(pos=sim.origin.copy() - campos, age=(tick - start_tick) / 20.0, len=600.0,
                shape=gen_vfx.BIG_SHAPES[kw["fx"]], body=pv.rgb(sim.ctx.col(kw["col"][0])),
                rim=pv.rgb(sim.ctx.col(kw["col"][1])), radius=kw["r"][0] * s, height=kw["r"][1] * s,
                yaw=math.atan2(-d[0], d[2]), pitch=math.asin(max(-1.0, min(1.0, float(d[1])))),
                flags=sum(gen_vfx.BIG_FLAGS[x] for x in kw.get("flags", ())))


def frame(eff, palette, frames, setup, tick, cam):
    """One shaded frame of an effect at graph tick {@code tick}: particles, meshes, lights and the big-moment pass."""
    sim = pv.Sim(eff, palette, frames, setup, seed=9)
    world, n, base, sky, rd = p9.cast(cam)
    fired = []
    for t in range(tick + 1):
        if t > 0 and eff["moving"] and sim.has_dir():
            sim.origin = sim.origin + sim.F * min(max(sim.dirlen, 0.4), 3) * sim.scale
        age = t % eff["length"] if eff["loop"] else t
        if eff["loop"] or t < eff["length"]:
            sim.travel_to(age)
            sim.step(age)
            sim.feed()
            p9.collect(eff, sim, age, t, fired)
        if t < tick:
            sim.tick(eff["moving"])
    p9.TIME[0] = tick / 20.0
    cv = pv.Canvas()
    cv.img = base.copy()
    for m in sorted(sim.meshes, key=lambda m: m["kind"] != "decal"):
        pv.draw_mesh(cv, cam, m, sim.clock)
    if sim.ribbon is not None:
        pv.draw_ribbon(cv, cam, sim.ribbon, sim.clock)
    for p in sorted(sim.parts, key=lambda p: -(cam.project(p.pos) or (0, 0, 0))[2]):
        pv.draw_particle(cv, cam, p)
    plain = np.clip(cv.img + cv.add, 0, 1).astype(np.float32)
    lit = p9.attack_light(plain, world, n, sky, rd, p9.lights_at(fired, sim, tick, cam.pos, hold=eff["kind"].endswith("_TRAIL")))
    riding = eff["moving"] and sim.has_dir()
    static = [f for f in fired if not (riding and f["kind"] == "big" and f["kw"].get("fx") in RIDING)]
    slots = p9.bigs_at(static, sim, tick, cam.pos)
    for f in fired:
        if riding and f["kind"] == "big" and f["kw"].get("fx") in RIDING:
            slots.append(ride_slot(f["kw"], sim, f["tick"], tick, cam.pos))
    for s in slots:
        if s["shape"] >= 17 and "pitch" not in s:
            # a standing aimed shape is pitched with the effect's direction (VfxBigMoment PITCH)
            aimed = s["shape"] in (23, 25, 26, 27, 28, 30, 31, 32)
            s["pitch"] = math.asin(max(-1.0, min(1.0, float(sim.F[1])))) if aimed and sim.has_dir() else 0.0
        if s["shape"] == 20:
            lit = moon_ground(lit, world, sky, s).astype(np.float32)
    RIDES[0] = riding
    shaded = p9.big_moment(lit, world, n, sky, rd, cam, slots) if slots else lit
    return p9.img(shaded)


TOTEST = p9.TOTEST
HAND_AT = (0.35, 1.35, 0.8)
SHIKAI_ROWS = [  # kind, caption, three ticks, camera (target, distance, yaw, pitch)
    ("REL_ZANGETSU", "Zangetsu [12]: a blue-white column of Reiatsu bursts up, the cleaver dark at his side",
     (14, 18, 28), ((0, 2.5, 0), 15, -150, 12)),
    ("REL_SENBONZAKURA", "Senbonzakura [13]: the blade comes apart into three petal streams spiralling up, then scattering",
     (15, 22, 33), ((0, 1.6, 0), 11, -150, 14)),
    ("REL_HYORINMARU", "Hyorinmaru [13]: a water dragon coils up round him, rears, and freezes from the tail",
     (17, 24, 34), ((0, 2.4, 0), 13, -150, 14)),
    ("REL_SHIRAYUKI", "Sode no Shirayuki [5]: the moon circle drawn from the front, a wall of light rising at 15",
     (9, 16, 26), ((0, 0.8, 0), 12, -150, 34)),
    ("REL_ZABIMARU", "Zabimaru [12]: the segments lash out and the tip sweeps round him at chest height",
     (14, 18, 22), ((0, 1.0, 0), 11, -150, 26)),
    ("REL_RYUJIN_JAKKA", "Ryujin Jakka [10]: the blade stands, then bursts into a pillar of flame",
     (12, 15, 26), ((0, 2.5, 0), 13, -150, 12)),
    ("REL_SHINSO", "Shinso [5]: one flat blade out along his facing and back, a ring thrown off the hilt",
     (6, 8, 11), ((0, 1.3, 6), 16, -80, 14)),
    ("REL_BENIHIME", "Benihime [12]: a crimson net thrown up round her from the ground",
     (15, 20, 30), ((0, 1.2, 0), 11, -150, 18)),
    ("REL_SUZUMEBACHI", "Suzumebachi [6]: the striped stinger at the hand, the crest flashing open at its point",
     (7, 9, 13), (HAND_AT, 3.2, -120, 8)),
]
ATTACK_ROWS = [  # kind, caption, setup, three ticks, camera
    ("GETSUGA_TRAIL", "Getsuga Tensho in flight: a slanted crescent rides the shot", dict(at=(0, 1.3, 0), dir=(0, 0, 1.2)),
     (2, 5, 8), ((0, 1.3, 5), 8, -150, 10)),
    ("GETSUGA_IMPACT", "Getsuga Tensho lands: a wider crescent that thins out, a slanted arc, rings",
     dict(at=(0, 1.0, 3), dir=(0, 0, 1)), (1, 4, 9), ((0, 1.0, 3), 10, -150, 14)),
    ("PETAL_CONE", "Senbonzakura's scatter: four petal streams wound round the aim", dict(at=(0, 1.5, 0.3), dir=(0, 0, 1)),
     (3, 8, 16), ((0, 1.5, 4), 11, -120, 16)),
    ("ICE_DRAGON_TRAIL", "Hyorinmaru's ice dragon in flight (scale 1.4 as attached)", dict(at=(0, 1.3, 0), dir=(0, 0, 0.9), scale=1.4),
     (3, 6, 10), ((0, 1.5, 6), 11, -120, 10)),
    ("ICE_IMPACT", "the ice dragon lands: an ice bloom that cracks at 7", dict(at=(0, 1.0, 3), dir=(0, 0, 1)), (1, 4, 10),
     ((0, 1.2, 3), 8, -150, 16)),
    ("TSUKISHIRO", "Tsukishiro: the moon circle on the ground, a wall of cold light up off it at 10", dict(at=(0, 0, 4)),
     (5, 12, 20), ((0, 1.5, 4), 14, -150, 26)),
    ("ZABIMARU_LASH", "Zabimaru's whip along the aim (reach 8)", dict(at=(0, 1.5, 0.3), dir=(0, 0, 8)), (1, 3, 7),
     ((0, 1.5, 4.5), 10, -90, 14)),
    ("FLAME_WAVE_TRAIL", "Ryujin Jakka's flame wave in flight", dict(at=(0, 1.0, 0), dir=(0, 0, 1.0)), (2, 5, 8),
     ((0, 1.2, 5), 8, -150, 10)),
    ("FLAME_IMPACT", "the flame wave lands: a pillar of flame", dict(at=(0, 1.0, 3), dir=(0, 0, 1)), (2, 5, 12),
     ((0, 1.6, 3), 10, -150, 12)),
    ("SHINSO_EXTEND", "Shinso: Shoot to Kill (reach 16)", dict(at=(0, 1.5, 0.3), dir=(0, 0, 16)), (1, 3, 6),
     ((0, 1.5, 8), 15, -80, 12)),
    ("NAKE_TRAIL", "Benihime's Nake in flight: a crimson bolt shedding rings", dict(at=(0, 1.3, 0), dir=(0, 0, 1.2)),
     (2, 5, 8), ((0, 1.3, 5), 7, -150, 10)),
    ("NAKE_IMPACT", "Nake lands: a crimson net bursts", dict(at=(0, 1.0, 3), dir=(0, 0, 1)), (1, 4, 9),
     ((0, 1.0, 3), 8, -150, 14)),
    ("FLASH_STING", "Flash Sting: the stinger and the crest where the dash ends (6 blocks)",
     dict(at=(0, 1.0, 0), dir=(0, 0, 6)), (1, 3, 7), ((0, 1.0, 6.5), 4, -120, 8)),
]


def sheet(rows, name, title, attacks):
    effects, palette, frames, _ = gen_vfx.load()
    by = {e["kind"]: e for e in effects}
    head, top, tile = 18, 40, p9.TILE
    out = Image.new("RGB", (3 * tile + 8, top + len(rows) * (tile + head)), (12, 12, 16))
    pv.label(out, title, (4, 4), (255, 220, 140))
    pv.label(out, "Numpy port of big_moment.fsh with the particles and attack lights, not in-game captures. [n] = the big "
                  "layer's tick.", (4, 20), (255, 220, 140))
    for i, row_ in enumerate(rows):
        if attacks:
            kind, caption, setup, ticks, (target, dist, yaw, pitch) = row_
        else:
            kind, caption, ticks, (target, dist, yaw, pitch) = row_
            setup = dict(dir=(0, 0, 1))
        y0 = top + i * (tile + head)
        pv.label(out, caption, (4, y0 + 2), (230, 230, 230))
        cam = pv.Camera(pv.vec(*target), dist, yaw=yaw, pitch=pitch)
        for c, t in enumerate(ticks):
            out.paste(frame(by[kind], palette, frames, setup, t, cam), (c * tile + 4 * (c > 0), y0 + head))
            pv.label(out, "t=%d" % t, (c * tile + 7, y0 + head + 3))
        print("row", kind)
    os.makedirs(TOTEST, exist_ok=True)
    path = os.path.join(TOTEST, name)
    out.save(path)
    print("wrote", path)


def main():
    if "--attacks" in sys.argv:
        sheet(ATTACK_ROWS, "shikai_attacks.png", "The Shikai attacks (big_moment.fsh shapes 26-32, with 20, 22, 23, 24, 25).",
              True)
        return
    only = [a for a in sys.argv[1:] if not a.startswith("--")]
    rows = [r for r in SHIKAI_ROWS if not only or r[0] in only]
    sheet(rows, "shikai_bursts.png", "The nine Shikai releases (big_moment.fsh shapes 17-25): smaller than the Bankai bursts.",
          False)


if __name__ == "__main__":
    main()
