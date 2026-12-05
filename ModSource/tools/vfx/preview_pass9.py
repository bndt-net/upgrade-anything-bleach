"""Preview sheet of VFX pass 9: the same lit scene with particles only, and with the two post shaders on top.

    python ModSource/tools/vfx/preview_pass9.py            # Design/sheets/vfx_attack_shaders.png
    python ModSource/tools/vfx/preview_pass9.py --bankai   # ToTest/bankai_bursts.png: the nine Bankai bursts
    python ModSource/tools/vfx/preview_pass9.py --cero     # ToTest/cero_beam_charge.png: the Cero charge and beam

Writes Design/sheets/vfx_attack_shaders.png. Each row is one attack: the scene with the effect's particles and meshes
only (what passes 1 to 8 draw, as the offline previewer simulates them), then the same frame with the pass-9 shaders,
then a later frame with the shaders (the afterglow / fade).

The scene is ray-cast here (a dusk-lit ground of blocks, stone pillars, a wall, a tree, a 2-block figure at the
origin) so every pixel has a world position, a normal and a depth, like the game's depth buffer. The shaders are
numpy ports of assets/bleachmod/shaders/post/attack_light.fsh and big_moment.fsh, line for line where it matters (same
falloffs, envelopes, flags, shapes ray-marched the same way); the light and big-moment layers are collected from the
same effect definitions the game reads (gen_vfx.load()), with VfxLight's envelope and VfxBigMoment's slot rules.
Differences: exact normals instead of screen derivatives, nearest-texel sampling, no hit-stop, reduced motion off,
screen-edge treatments (VfxScreen) left out of both columns, particles are not hidden by terrain.
"""
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_vfx  # noqa: E402
import preview_vfx as pv  # noqa: E402

N = pv.W * pv.SS
TILE = 256
LIGHT_SHAPES = {v: k for k, v in gen_vfx.LIGHT_SHAPES.items()}
LIGHT_REDUCED, LIGHT_SCALE_MAX = 0.55, 2.5


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def crisp(x):
    f = np.clip(1.0 - x, 0.0, 1.0)
    soft = f * f
    steps = np.floor(soft * 5.0 + 0.5) / 5.0
    return (soft * 0.65 + steps * 0.35) * (1.0 - smoothstep(0.93, 1.0, x))


def norm(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


# ------------------------------------------------------------------------------------------------ the scene

BOXES = [  # (min, max, material)
    ((-0.3, 0, -0.3), (0.3, 1.8, 0.3), "figure"),
    ((-6, 0, 4), (-5, 3, 5), "stone"), ((5, 0, -4), (6, 4, -3), "stone"), ((7, 0, 3), (8, 2, 4), "stone"),
    ((-10, 0, 10), (10, 3, 11), "stone"),
    ((8, 0, 7), (9, 3, 8), "wood"), ((6.5, 3, 5.5), (10.5, 5, 9.5), "leaves"),
    ((2, 0, 6), (3, 1, 7), "stone"), ((-3, 0, -5), (-2, 1, -4), "stone"), ((10, 0, -9), (11, 5, -8), "stone"),
    ((-14, 0, -2), (-13, 4, -1), "stone"),
]
ALBEDO = {"grass": (0.33, 0.52, 0.22), "dirt": (0.45, 0.32, 0.2), "stone": (0.5, 0.5, 0.52), "wood": (0.4, 0.29, 0.17),
          "leaves": (0.2, 0.42, 0.16), "figure": (0.16, 0.17, 0.2)}
MATS = list(ALBEDO)
SUN = norm(np.array([0.45, 0.75, 0.35]))


def hash3(p):
    p = np.floor(p)
    h = np.sin(p[..., 0] * 12.9898 + p[..., 1] * 78.233 + p[..., 2] * 37.719) * 43758.5453
    return h - np.floor(h)


NIGHT = [False]     # the scene lit by the moon instead of the dusk sun (set per row)


def cast(cam):
    """Per pixel: world position, normal, colour, sky mask, unit ray."""
    ys, xs = np.mgrid[0:N, 0:N].astype(np.float64) + 0.5
    c = N / 2
    rd = cam.fwd[None, None, :] + cam.right[None, None, :] * ((xs - c) / cam.f)[..., None] \
        + cam.up[None, None, :] * ((c - ys) / cam.f)[..., None]
    rd = norm(rd)
    ro = cam.pos
    t = np.full((N, N), np.inf)
    nrm = np.zeros((N, N, 3))
    mat = np.full((N, N), -1)
    # ground y = 0
    with np.errstate(divide="ignore", invalid="ignore"):
        tg = np.where(rd[..., 1] < -1e-6, -ro[1] / rd[..., 1], np.inf)
    hitg = np.isfinite(tg)
    pg = ro + rd * np.where(hitg, tg, 0)[..., None]
    hitg &= (np.abs(pg[..., 0]) < 40) & (np.abs(pg[..., 2]) < 40)
    t = np.where(hitg, tg, t)
    nrm[hitg] = (0, 1, 0)
    mat[hitg] = MATS.index("grass")
    for lo, hi, m in BOXES:
        lo, hi = np.array(lo, float), np.array(hi, float)
        with np.errstate(divide="ignore", invalid="ignore"):
            inv = 1.0 / rd
            t1 = (lo - ro) * inv
            t2 = (hi - ro) * inv
        tmin = np.minimum(t1, t2)
        tmax = np.maximum(t1, t2)
        tn = np.max(tmin, axis=-1)
        tf = np.min(tmax, axis=-1)
        hit = (tn <= tf) & (tn > 0) & (tn < t)
        axis = np.argmax(tmin, axis=-1)
        t = np.where(hit, tn, t)
        for a in range(3):
            sel = hit & (axis == a)
            v = np.zeros(3)
            v[a] = 1
            nrm[sel] = -np.sign(rd[sel][:, a:a + 1]) * v
        mat[hit] = MATS.index(m)
    sky = ~np.isfinite(t)
    world = ro + rd * np.where(sky, 1000.0, t)[..., None]
    # colour: albedo with a crisp 16-texel grain, sun + ambient, dusk sky
    alb = np.zeros((N, N, 3))
    for i, m in enumerate(MATS):
        alb[mat == i] = ALBEDO[m]
    side = (mat == MATS.index("grass")) & False
    grain = 0.82 + 0.18 * hash3(world * 16.0 + nrm * 0.5)
    alb *= grain[..., None]
    night = NIGHT[0]
    ambient, sun = (0.1, 0.16) if night else (0.3, 0.42)
    lit = ambient + sun * np.clip(np.sum(nrm * SUN, axis=-1), 0, 1)
    col = alb * lit[..., None]
    if night:
        col *= np.array([0.75, 0.85, 1.15])      # moonlight: a cold cast
    g = np.clip(rd[..., 1], 0, 1)[..., None]
    if night:
        skyc = np.array([0.1, 0.1, 0.18]) * (1 - g) ** 3 + np.array([0.02, 0.03, 0.07]) * (1 - (1 - g) ** 3)
    else:
        skyc = np.array([0.62, 0.42, 0.36]) * (1 - g) ** 3 + np.array([0.16, 0.2, 0.34]) * (1 - (1 - g) ** 3)
    col = np.where(sky[..., None], skyc, col)
    del side
    return world - cam.pos, nrm, col.astype(np.float32), sky, rd


# ------------------------------------------------------------------------------------------------ layer collection


def collect(eff, sim, age, tick, fired):
    """Records the light and big layers that fire on this tick (VfxGraph.mesh2 MLIGHT / MBIG)."""
    for layer in eff["layers"]:
        if layer[0] != "M" or layer[1] not in ("light", "big"):
            continue
        kw = layer[2]
        if kw.get("t", 0) != age or (kw.get("once") and sim.cycle > 0) or sim.scale < kw.get("min", 0):
            continue
        fired.append(dict(kind=layer[1], kw=kw, tick=tick, pos=sim.at(kw.get("at", (0, 0, 0)), end=kw.get("end", False)),
                          F=sim.F.copy(), len=(kw["len"] * sim.scale if kw.get("len") else sim.beam_len())))


def lights_at(fired, sim, tick, campos, hold):
    out = []
    s = sim.scale
    k = min(max(s, 0.4), LIGHT_SCALE_MAX)
    for f in fired:
        if f["kind"] != "light":
            continue
        kw = f["kw"]
        grow = max(1, kw.get("grow", 2))
        life = max(1, kw.get("life", 20))
        age = tick - f["tick"]
        if kw.get("follow") and hold:
            age = min(age, grow)
        if age < grow:
            st = (max(0.0, age / grow)) ** 2
        else:
            st = max(0.0, 1 - (age - grow) / life) ** 2
        if st <= 0.003:
            continue
        pos = sim.at(kw.get("at", (0, 0, 0)), end=kw.get("end", False)) if kw.get("follow") else f["pos"]
        col = kw.get("col", ("$c",))[0]
        ring = min(1.0, max(0.0, age / (grow + life * 0.6)))
        out.append(dict(pos=pos - campos, r=kw["r"][1] * k, col=pv.rgb(sim.ctx.col(col)), p=kw.get("alpha", 1.0) * st,
                        d=f["F"], shape=gen_vfx.LIGHT_SHAPES[kw.get("fx", "point")], halo=kw.get("halo", 0) * k,
                        ring=1 - (1 - ring) ** 2, cos=math.cos(math.radians(max(5, min(80, kw.get("span", 150))))),
                        len=f["len"] if kw.get("fx") == "line" else 0.0))
    return out


def bigs_at(fired, sim, tick, campos, extra=()):
    out = []
    s = sim.scale
    for f in list(fired) + list(extra):
        if f["kind"] != "big" or f["kw"].get("fx") in ("beam", "vortex"):
            continue        # the riding Cero shapes are placed by the Cero sheet (cero_slots), as VfxBigMoment does
        kw = f["kw"]
        age = (tick - f["tick"]) / 20.0
        length = max(0.1, kw.get("life", 20) / 20.0)
        if age > length:
            continue
        body, rim = kw["col"][0], kw["col"][1]
        flags = sum(gen_vfx.BIG_FLAGS[x] for x in kw.get("flags", ()))
        shape = gen_vfx.BIG_SHAPES[kw.get("fx", "none")]
        # the Bankai shapes face the frame (the follower's look in game) even with no direction of their own
        facing = sim.has_dir() or shape >= gen_vfx.BIG_SHAPES["disc"]
        out.append(dict(pos=f["pos"] - campos, age=age, len=length, shape=gen_vfx.BIG_SHAPES[kw.get("fx", "none")],
                        body=pv.rgb(body if isinstance(body, int) else sim.ctx.col(body)),
                        rim=pv.rgb(0xFFFFFF if rim == "NONE" else rim if isinstance(rim, int) else sim.ctx.col(rim)),
                        radius=kw["r"][0] * s, height=kw["r"][1] * s, yaw=math.atan2(-f["F"][0], f["F"][2]) if facing else 0.0,
                        flags=flags))
    return out[:4]


# ------------------------------------------------------------------------------------------------ attack_light.fsh


def attack_light(scene, world, n, sky, rd, lights):
    add = np.zeros_like(scene)
    dist = np.linalg.norm(world, axis=-1)
    scene_dist = np.where(sky, 1000.0, dist)
    for L in lights[:8]:
        src, radius, col, power, d = L["pos"], max(L["r"], 0.5), L["col"], L["p"], L["d"]
        v = world - src
        to_light = -v
        if L["shape"] == 3:
            ln = max(L["len"], 0.1)
            t = np.clip(v @ d, 0, ln)
            near = src + t[..., None] * d
            to_light = near - world
            fall = crisp(np.linalg.norm(to_light, axis=-1) / radius) * (1 - 0.35 * smoothstep(ln * 0.7, ln, t))
        elif L["shape"] == 1:
            dd = np.linalg.norm(v, axis=-1)
            c = (v @ d) / np.maximum(dd, 1e-3)
            e = L["cos"]
            fall = crisp(dd / radius) * smoothstep(e, e + (1 - e) * 0.18, c) + crisp(dd / (radius * 0.22)) * 0.6
        elif L["shape"] == 2:
            ground = np.hypot(v[..., 0], v[..., 2])
            pr = L["ring"]
            front = radius * pr
            band = max(0.6, radius * 0.16)
            w = 1 - smoothstep(band * 0.55, band, np.abs(ground - front))
            fill = np.where(ground < front, 0.28 * (1 - pr) * crisp(ground / max(front, 0.5)), 0.0)
            fall = (w + fill) * (1 - smoothstep(1.5, 4.0, np.abs(v[..., 1])))
            to_light = np.stack([-v[..., 0], np.maximum(1.0, np.abs(v[..., 1])), -v[..., 2]], -1)
        else:
            fall = crisp(np.linalg.norm(v, axis=-1) / radius)
        lam = np.clip(np.sum(n * norm(to_light), -1), 0, 1)
        light = np.where(sky, 0.0, power * fall * (0.45 + 0.75 * lam))
        add += col * light[..., None] * (0.3 + 1.2 * scene)
        if L["halo"] > 0.01:
            t = rd @ src
            h = np.linalg.norm(src - rd * t[..., None], axis=-1)
            size = L["halo"]
            core = 1 - smoothstep(size * 0.55, size, h)
            wide = np.exp(-h / (size * 3.0))
            vis = (t > 0.05) & (t < scene_dist + 0.3)
            add += col * (min(power, 1.5) * (0.75 * core + 0.16 * wide) * vis)[..., None]
    a = np.clip(add, 0, 1.5)
    out = 1 - (1 - scene) * (1 - np.minimum(a, 1))
    out += np.maximum(a - 1, 0) * 0.5
    return np.minimum(out, 1).astype(np.float32)


# ------------------------------------------------------------------------------------------------ big_moment.fsh


TIME = [0.0]        # Params.z, the shader's clock (seconds), set per frame


def frac(x):
    return x - np.floor(x)


def gmod(x, y):
    """GLSL mod (the sign of y)."""
    return x - y * np.floor(x / y)


def sat(x):
    return np.clip(x, 0.0, 1.0)


def ease_out3(t):
    u = 1.0 - np.clip(t, 0.0, 1.0)
    return 1.0 - u * u * u


def ghash(p):
    """big_moment.fsh hash(vec3)."""
    p = frac(np.asarray(p, dtype=np.float64) * 0.3183099 + 0.1) * 17.0
    return frac(p[..., 0] * p[..., 1] * p[..., 2] * (p[..., 0] + p[..., 1] + p[..., 2]))


def hash2(x, y):
    a = x * 127.1 + y * 311.7
    b = x * 269.5 + y * 183.3
    return frac(np.sin(a) * 43758.5453), frac(np.sin(b) * 43758.5453)


def box2(px, py, bx, by):
    dx, dy = np.abs(px) - bx, np.abs(py) - by
    return np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0)


def sd_disc(q, r, age):
    x, y, z = q[..., 0], q[..., 1], q[..., 2]
    e = float(ease_out3((age - 0.05) / 0.7))
    rho = np.hypot(x, z)
    d = box2(rho - 2.4 * r * e, y, r * (0.22 + (0.06 - 0.22) * e), r * 0.05)
    if age > 0.22:
        e2 = float(ease_out3((age - 0.22) / 0.8))
        d = np.minimum(d, box2(rho - 1.7 * r * e2, y, r * 0.04, r * 0.03))
    pt = 0.5 * r * (1 - float(sat(age / 0.18)))
    if pt > 0:
        d = np.minimum(d, np.linalg.norm(q, axis=-1) - pt)
    return d


def blade_row(y, a, rho, n, ring_r, hgt, r, brk):
    sec = 2 * math.pi / n
    aa = gmod(a + sec * 0.5, sec) - sec * 0.5
    lx, ly = rho * np.cos(aa) - ring_r, rho * np.sin(aa)
    bw = r * 0.17 * (1 - 0.5 * brk) * sat((hgt - y) / (hgt * 0.35 + 0.01))
    d = np.maximum(np.maximum(np.abs(ly) - bw, np.abs(lx) - r * 0.03), np.maximum(-y, y - hgt))
    if brk > 0:
        seg = max(hgt / 6.0, 0.1)
        d = np.maximum(d, np.abs(gmod(y, seg) - seg * 0.5) - seg * 0.5 * (1 - 0.75 * brk))
    return d


def sd_blades(q, r, height, age):
    x, y, z = q[..., 0], q[..., 1], q[..., 2]
    a, rho = np.arctan2(z, x), np.hypot(x, z)
    brk = float(sat((age - 0.7) / 0.35))
    h1 = height * 0.8 * float(ease_out3(age / 0.45))
    h2 = height * float(ease_out3((age - 0.18) / 0.45))
    d = blade_row(y, a, rho, 10.0, r * (1.3 + 0.3 * brk), h1, r, brk)
    if h2 > 0.01:
        d = np.minimum(d, blade_row(y, a + 0.2243995, rho, 14.0, r * (2.1 + 0.4 * brk), h2, r, brk))
    return d


def sd_wings(q, r, height, age):
    th = -1.25 + (0.5 + 1.25) * float(ease_out_back(age / 0.35))
    c, s = math.cos(th), math.sin(th)
    xx, yy = np.abs(q[..., 0]) - 0.18 * r, q[..., 1]
    u = xx * c + yy * s
    v = -xx * s + yy * c
    span = 3.2 * r
    chord = height * (1 - 0.7 * sat(u / span))
    saw = np.abs(frac(u * 5.0 / span) - 0.5) * 2
    trail = -chord + height * 0.35 * saw
    lead = height * 0.12 * (1 - sat(u / span))
    d2 = np.maximum(np.maximum(-u, u - span), np.maximum(v - lead, (trail - v) * 0.45))
    w = q[..., 2] + 0.3 * r + 0.3 * np.maximum(u, 0) - 0.22 * np.abs(v + height * 0.45)
    return np.maximum(d2, np.abs(w) - r * 0.04)


def sd_serpent(q, r, height, age):
    coil, pitch = 1.5 * r, height / 2.25
    tau = 2 * math.pi
    s_max = tau * 2.25 * float(ease_out3(age / 0.6))
    a = np.arctan2(q[..., 2], q[..., 0])
    a = np.where(a < 0, a + tau, a)
    k = np.floor(q[..., 1] / pitch - a / tau + 0.5)
    s = np.clip(a + tau * k, 0.0, s_max)
    sb = np.minimum((np.floor(s / 0.42) + 0.5) * 0.42, s_max)

    def pt(t, lift=0.0):
        return np.stack([coil * np.cos(t), pitch * t / tau + lift, coil * np.sin(t)], -1)
    hq = q - pt(np.array(s_max), r * 0.3)
    d = np.minimum(np.linalg.norm(q - pt(sb), axis=-1) - r * 0.3, np.linalg.norm(q - pt(s), axis=-1) - r * 0.1)
    head = np.linalg.norm(hq * np.array([1.0, 1.4, 1.0]), axis=-1) / 1.4 - r * 0.62
    return np.minimum(d, head)


def sd_implode(q, r, age):
    c = float(sat(age / 0.5))
    ln = np.linalg.norm(q, axis=-1)
    d = np.abs(ln - 7.0 * r * (1 - c * c)) - r * 0.04
    return np.minimum(d, ln - r * 0.16 * float(smoothstep(0.3, 0.5, age)))


def sd_spear(q, r, height, age):
    x, y, z = q[..., 0], q[..., 1], q[..., 2]
    line_len = height * float(ease_out3(age / 0.1))
    d = np.sqrt(x * x + y * y + (z - np.clip(z, 0, line_len)) ** 2) - r * 0.24
    sp = height / 8.0
    n = math.floor(line_len / sp)
    if n >= 1:
        zi = np.clip(np.floor(z / sp + 0.5), 1, n)
        g = ease_out3((age - zi * 0.02) / 0.8)
        rr = r * (0.3 + 2.1 * g)
        d = np.minimum(d, np.hypot(np.hypot(x, y) - rr, z - zi * sp) - r * 0.06 * (1 - 0.6 * g))
    return d


def sd_missile(q, r, height, age):
    rad = 0.85 * r * float(ease_out_back(age / 0.18))
    y = q[..., 1] - height * 0.9 * float(sat((age - 0.35) / 1.1)) ** 2 - 0.2
    prof = rad * np.minimum(1.0, (height - y) / (height * 0.3)) * (0.82 + 0.18 * sat(y / (height * 0.08)))
    prof = prof + rad * 0.08 * (frac(y / (height / 7.0)) >= 0.8)
    rho = np.hypot(q[..., 0], q[..., 2])
    body = np.maximum((rho - prof) * 0.9, np.maximum(-y, y - height))
    aa = gmod(np.arctan2(q[..., 2], q[..., 0]) + 0.7853982, 1.5707963) - 0.7853982
    lx, ly = rho * np.cos(aa), rho * np.sin(aa)
    fin_h = height * 0.24
    fin = np.maximum(np.maximum(np.abs(ly) - rad * 0.07, lx - rad * (1.9 - 0.9 * sat(y / fin_h))), np.maximum(-y, y - fin_h))
    return np.minimum(body, fin)


def sd_frost(q, r, age):
    t = float(sat(age / 1.1))
    rad = 1.2 * r * (0.12 + 0.88 * (1 - (1 - t) * (1 - t)))
    a = np.abs(q)
    ax, ay, az = a[..., 0], a[..., 1], a[..., 2]
    poly = np.maximum(np.maximum(np.maximum(ax, az), ay * 1.15),
                      np.maximum((ax + ay + az) * 0.57735, np.maximum(np.maximum(ax + az, ax + ay), ay + az) * 0.70711))
    return np.maximum(poly - rad, -q[..., 1])


def sd_beam(q, r, length, tm, grand):
    x, y, z0 = q[..., 0], q[..., 1], q[..., 2]
    z = np.clip(z0, 0, length)
    d = np.sqrt(x * x + y * y + (z0 - z) ** 2) - r * (0.62 + 0.38 * z / max(length, 0.01))
    d = np.minimum(d, np.sqrt(x * x + y * y + (z0 - (length - 0.5 * r)) ** 2) - 1.5 * r)
    if grand:
        rl = min(length, 7.0 * r)
        zr = np.clip(z0, 0, rl)
        rho = np.hypot(x, y)
        sec = 2.0943951
        pa = gmod(np.arctan2(y, x) - zr * 2.0943951 / r - tm * 5.0, sec) - sec * 0.5
        thorn = np.abs(frac(z0 * 2.2 / r) - 0.5) * 2
        hw = r * (0.3 + 0.4 * thorn) * (1 - zr / max(rl, 0.01))
        band = r * (0.62 + 0.38 * zr / max(length, 0.01)) * 1.3 + 0.15 * r
        dr = np.maximum(np.maximum(np.abs(rho - band) - r * 0.05, (np.abs(pa) * rho - hw) * 0.5), np.maximum(-z0, z0 - rl))
        d = np.minimum(d, dr)
    return d


def shape_dist(kind, q, r, height, age):
    if kind == 1:
        swirl = 0.07 * r * np.sin(q[..., 1] * 1.1 - age * 9.0 + np.arctan2(q[..., 2], q[..., 0]) * 3.0)
        side = np.hypot(q[..., 0], q[..., 2]) - (r + swirl)
        cap = np.abs(q[..., 1] - height * 0.5) - height * 0.5
        return np.maximum(side, cap)
    if kind == 2:
        wob = 0.04 * r * np.sin(q[..., 0] * 2.1 + age * 7.0) * np.sin(q[..., 1] * 1.7 - age * 5.0)
        return np.linalg.norm(q, axis=-1) - (r + wob)
    if kind == 3:
        a = np.arctan2(q[..., 0], q[..., 2])
        span = 1.25
        thick = 0.16 * r * np.maximum(0, np.cos(a / span * 1.5707963))
        d = np.hypot(np.hypot(q[..., 0], q[..., 2]) - r, q[..., 1] * 1.6) - thick
        return np.maximum(d, (np.abs(a) - span) * r * 0.5)
    if kind == 5:
        return sd_disc(q, r, age)
    if kind == 6:
        return sd_blades(q, r, height, age)
    if kind == 7:
        return sd_wings(q, r, height, age)
    if kind == 8:
        return sd_serpent(q, r, height, age)
    if kind == 9:
        return sd_implode(q, r, age)
    if kind == 10:
        return sd_spear(q, r, height, age)
    if kind == 12:
        return sd_missile(q, r, height, age)
    if kind == 13:
        return sd_frost(q, r, age)
    if kind in (14, 16):
        return sd_beam(q, r, height, TIME[0], kind == 16)
    return np.maximum(np.hypot(q[..., 0], q[..., 1]) - r, np.abs(q[..., 2]) - 0.04 * r)


def ease_out_back(t):
    t = np.clip(t, 0, 1) - 1
    return 1 + 2.70158 * t ** 3 + 1.70158 * t ** 2


def sample(img, uv):
    x = np.clip((uv[..., 0] * N).astype(int), 0, N - 1)
    y = np.clip((uv[..., 1] * N).astype(int), 0, N - 1)
    return img[y, x]


def big_moment(scene_img, world, n, sky, rd, cam, slots):
    ys, xs = np.mgrid[0:N, 0:N].astype(np.float64) + 0.5
    uv = np.stack([xs / N, ys / N], -1)
    fc = np.abs(uv * 2 - 1)
    edge_mask = smoothstep(0.6, 0.97, np.maximum(fc[..., 0], fc[..., 1]))
    split = np.zeros((N, N))
    rip = np.zeros((N, N, 2))
    shock_col = np.zeros((N, N, 3))
    tm = TIME[0]
    for s in slots:
        if s["flags"] & 4:
            split = np.maximum(split, (1 - smoothstep(0, 0.55, s["age"])) * smoothstep(0, 0.04, s["age"]))
        if s["flags"] & 16:
            phase = s["age"] / max(0.1, s["len"])
            if phase < 1:
                c = uv - 0.5
                d = np.linalg.norm(c, axis=-1) * 2
                band = 1 - smoothstep(0.035, 0.06, np.abs(d - phase * 1.6))
                rip += norm(c + 1e-5) * (band * (1 - phase) * 0.014)[..., None]
        p = cam.project(s["pos"] + cam.pos)
        dist = float(np.linalg.norm(s["pos"]))
        if s["flags"] & 128:
            phase = s["age"] / min(s["len"], 1.3)
            if p is not None and 0 < phase < 1:
                world_r = s["age"] * (14.0 + s["radius"] * 3.0)
                ring_r = world_r / (1.4 * max(dist, 1.5))
                c = uv - np.array([p[0] / N, p[1] / N])
                d = np.linalg.norm(c, axis=-1)
                band = 1 - smoothstep(0.012, 0.03, np.abs(d - ring_r))
                rip += norm(c + 1e-5) * (band * (1 - phase) * 0.02)[..., None]
                shock_col += s["rim"] * (band * (1 - phase) * 0.35)[..., None]
        if s["flags"] & 2048:
            ln = max(0.1, s["len"])
            henv = float(smoothstep(ln * 0.2, ln * 0.35, s["age"]) * (1 - smoothstep(ln * 0.8, ln, s["age"])))
            reach_w = s["radius"] * 4.0 + 6.0
            if p is not None:
                rad = reach_w / (1.4 * max(dist, 1.5))
                fall = 1 - smoothstep(rad * 0.5, rad, np.linalg.norm(uv - np.array([p[0] / N, p[1] / N]), axis=-1))
            else:
                fall = np.full((N, N), float(1 - smoothstep(reach_w * 0.5, reach_w, dist)))
            if henv > 0:
                w = np.stack([np.sin(uv[..., 1] * 95.0 - tm * 6.0 + np.sin(uv[..., 0] * 31.0 + tm) * 2.0),
                              np.sin(uv[..., 0] * 70.0 + uv[..., 1] * 40.0 - tm * 9.0)], -1)
                w = np.floor(w * 2.0 + 0.5) * 0.5
                rip += w * np.array([0.0035, 0.006]) * (henv * fall * (0.45 + 0.55 * edge_mask))[..., None]
    if split.max() > 0 or np.abs(rip).max() > 0:
        c = uv - 0.5
        off = c * (np.sum(c * c, -1) * 0.09 * split)[..., None] + rip
        scene = np.stack([sample(scene_img, uv + off)[..., 0], sample(scene_img, uv + rip * 0.5)[..., 1],
                          sample(scene_img, uv - off)[..., 2]], -1)
    else:
        scene = scene_img.copy()
    color = scene.astype(np.float64)
    add = shock_col
    white = np.zeros((N, N))
    flash, flash_col = 0.0, np.zeros(3)
    desat = np.zeros((N, N))
    desat_tint = np.zeros((N, N, 3)) + np.array([0.9, 0.95, 1.06])
    scene_dist = np.where(sky, 1000.0, np.linalg.norm(world, axis=-1))
    for s in slots:
        src, age, kind, body, rim, ln = s["pos"], s["age"], s["shape"], s["body"], s["rim"], s["len"]
        radius, height, yaw, flags = s["radius"], s["height"], s["yaw"], s["flags"]
        env = float(smoothstep(0, 0.12, age) * (1 - smoothstep(ln * 0.75, ln, age)))
        since, fired = s.get("since", -1.0), s.get("fired", False)
        if kind in (14, 15):
            env = float(smoothstep(0, 0.06, age)) * (1.0 if since < 0 else 1 - min(1.0, since / 0.25))
            if kind == 14 and flags & 4096:
                kind = 16
        if env <= 0:
            continue
        src_dist = np.linalg.norm(world - src, axis=-1)
        if flags & 1:
            near = 1 - smoothstep(radius * 4, radius * 4 + 40, src_dist)
            color *= (1 - env * np.minimum(0.45, 0.2 + 0.35 * near) * edge_mask)[..., None]
        if flags & 64:
            lit = 1 - smoothstep(radius * 2, radius * 2 + 18, src_dist)
            dv = env * 0.7 * (1 - lit) * np.where(sky, 0.8, 1.0)
            tint = np.array([1.12, 0.96, 0.78]) if flags & 2048 else np.array([0.9, 0.95, 1.06])
            desat_tint = np.where((dv > desat)[..., None], tint, desat_tint)
            desat = np.maximum(desat, dv)
        if flags & 512:
            genv = float(smoothstep(0, 0.08, age) * (1 - smoothstep(ln * 0.25, ln, age)))
            fall = crisp(src_dist / (radius * 3 + 5))
            lam = np.clip(np.sum(n * norm(src - world), -1), 0, 1)
            add = add + rim * (np.where(sky, 0, genv * fall * (0.3 + 0.7 * lam)))[..., None] * (0.25 + 0.9 * scene) * 1.1
        if flags & 1024:
            f = float(smoothstep(0, 0.02, age) * (1 - smoothstep(0.04, 0.16, age)))
            nr = float(1 - smoothstep(radius * 3, radius * 3 + 48, np.linalg.norm(src)))
            amt = f * nr * 0.32
            if amt > flash:
                flash, flash_col = amt, rim * 0.65 + 0.35
        if flags & 8:
            ground = np.hypot(world[..., 0] - src[0], world[..., 2] - src[2])
            fade = float(1 - smoothstep(0, ln, age))
            speed = 14 + radius * 3
            lines = np.zeros((N, N))
            for k in range(3):
                wave = (age - k * 0.18) * speed
                if wave > 0:
                    lines += np.exp(-np.abs(ground - wave) * 2.2) * (1 - k * 0.3)
            lines *= fade * (1 - smoothstep(2, 10, np.abs(world[..., 1] - src[1]))) * (~sky)
            color *= (1 + lines * 0.8)[..., None]
            add = add + rim * (lines * 0.9)[..., None]
        if kind == 11:
            v = world - src
            reach = 2.4 * radius * float(ease_out3(age / 0.45))
            zone = (1 - smoothstep(reach - 1.0, reach, np.hypot(v[..., 0], v[..., 2]))) \
                * (1 - smoothstep(1.5, 3.5, np.abs(v[..., 1]))) * (~sky)
            cell = max(0.42 * radius, 0.5)
            gx, gz = v[..., 0] / cell, v[..., 2] / cell
            gix, giz = np.floor(gx), np.floor(gz)
            fx_, fz_ = gx - gix, gz - giz
            f1 = np.full((N, N), 9.0)
            f2 = np.full((N, N), 9.0)
            for iy in (-1, 0, 1):
                for ix in (-1, 0, 1):
                    hx, hz = hash2(gix + ix, giz + iy)
                    px_ = ix + 0.15 + 0.7 * hx - fx_
                    pz_ = iy + 0.15 + 0.7 * hz - fz_
                    dd = px_ * px_ + pz_ * pz_
                    f2 = np.where(dd < f1, f1, np.where(dd < f2, dd, f2))
                    f1 = np.minimum(f1, dd)
            seam_d = (np.sqrt(f2) - np.sqrt(f1)) * 0.5 * cell
            opn = float(smoothstep(0, 0.3, age) * (1 - smoothstep(ln * 0.45, ln * 0.8, age)))
            w = 0.12 * cell * opn
            slit = 1 - smoothstep(w * 0.85, w + 0.001, seam_d)
            lip = (1 - smoothstep(w, w + 0.08 * cell * opn + 0.001, seam_d)) * (1 - slit)
            sew = float(smoothstep(ln * 0.3, ln * 0.55, age))
            stitch = (frac((v[..., 0] + v[..., 2]) * 3.2 / cell) >= 0.72) * (seam_d < 0.1 * cell + w) * sew
            amt = (zone * env)[..., None]
            color = color * (1 - slit[..., None] * amt) + body * 0.22 * slit[..., None] * amt
            add = add + body * 1.5 * lip[..., None] * amt
            st = stitch[..., None] * amt
            color = color * (1 - st) + (rim * 0.5 + 0.5) * st
        cy, sy = math.cos(yaw), math.sin(yaw)
        pitch = s.get("pitch", 0.0) if kind >= 14 else 0.0
        fwd = np.array([-sy * math.cos(pitch), math.sin(pitch), cy * math.cos(pitch)])
        side = np.array([-cy, 0, -sy])
        upv = np.cross(side, fwd) if kind >= 14 else np.array([0.0, 1.0, 0.0])
        if kind >= 5:
            r = radius
        else:
            r = radius * float(ease_out_back(age / (0.18 if kind == 3 else 0.3)) * (1 - smoothstep(ln * 0.72, ln, age)))
        if kind == 4:
            r = radius * float(smoothstep(0, 0.6, age / ln * 3) * (1 - smoothstep(ln * 0.8, ln, age)))
        if kind == 15 and r > 0.01:
            denom = rd @ fwd
            with np.errstate(divide="ignore", invalid="ignore"):
                tp = np.where(np.abs(denom) > 1e-4, (src @ fwd) / denom, -1.0)
            ok = (tp > 0) & (tp < scene_dist)
            p3 = rd * tp[..., None] - src
            plx, ply = p3 @ side, p3 @ upv
            rho = np.hypot(plx, ply)
            lvl = s.get("level", 1.0)
            snap = min(1.0, since / 0.12) if fired and since >= 0 else 0.0
            ball = r * (0.09 + 0.07 * lvl) * (1 - 0.6 * snap)
            outer = ball + (r * (0.55 + 0.45 * math.sqrt(lvl)) * (1 - 0.25 * lvl) - ball) * (1 - snap)
            arms = 12.0 if flags & 4096 else 8.0
            wind = 1.3 + 1.7 * lvl
            phi = np.arctan2(ply, plx) + wind * np.log(np.maximum(rho, 1e-3) / ball) + tm * (2.5 + 5.0 * lvl)
            fa = phi * arms / (2 * math.pi)
            idx = np.floor(fa + 0.5)
            off = np.abs(fa - idx)
            tip = 1 - 0.3 * ghash(np.stack([gmod(idx, arms), np.full_like(idx, 7.0), np.ones_like(idx)], -1))
            x = sat((rho - ball) / max(outer - ball, 1e-3)) / tip
            wdt = 0.42 * (1 - x) * (1 - 0.55 * (x >= 0.55) * (frac(rho * 7.0 / r + idx * 0.37) >= 0.5))
            arm = ((rho > ball) & (x < 1) & (off < wdt)).astype(np.float64)
            looming = float(1 - smoothstep(r * 1.2, r * 3.0, np.linalg.norm(src)))
            amt = env * ((1 - looming) + looming * (0.35 + 0.65 * edge_mask)) * ok
            k = smoothstep(0.0, 0.45, x)[..., None]
            arm_col = (rim * 0.4 + 0.6) * (1 - k) + rim * k
            core_hit = (rho < ball).astype(np.float64)
            glow_c = crisp(rho / (ball * 3.2)) * (1 - core_hit)
            color = color * (1 - 0.3 * amt * (1 - smoothstep(outer * 0.6, outer, rho)))[..., None]
            m = (arm * (1 - 0.6 * x) * amt)[..., None]
            color = color * (1 - m) + arm_col * m
            add = add + rim * (arm * (1 - x) * (0.3 + 0.5 * lvl) * amt)[..., None]
            add = add + rim * (glow_c * (0.5 + 0.9 * lvl) * amt)[..., None]
            m = (core_hit * amt)[..., None]
            color = color * (1 - m) + (body * 0.88 + rim * 0.12) * m
        if r > 0.01 and kind >= 1 and kind not in (11, 15):
            def frame_q(v):
                return np.stack([v @ side, v @ upv, v @ fwd], -1)
            q0 = frame_q(-src)
            inside = float(1 - smoothstep(-0.6, 0.4, shape_dist(kind, q0[None], r, height, age)[0]))
            looming = float(1 - smoothstep(r * 1.5, r * 4 + 2, np.linalg.norm(src)))
            cover = (1 - inside) * ((1 - looming) + looming * (0.35 + 0.65 * edge_mask)) + inside * 0.8 * edge_mask
            if kind == 9:
                cover = cover * 0.55
            t = np.zeros((N, N))
            min_d = np.full((N, N), 1e9)
            hit = np.zeros((N, N), bool)
            q = np.zeros((N, N, 3))
            limit = np.minimum(scene_dist, np.linalg.norm(src) + radius * 2 + height + 4)
            active = np.ones((N, N), bool)
            for _ in range(64):
                qq = frame_q(rd * t[..., None] - src)
                d = shape_dist(kind, qq, r, height, age)
                min_d = np.where(active, np.minimum(min_d, d), min_d)
                newhit = active & (d < 0.02 * np.maximum(1, t * 0.02))
                q = np.where(newhit[..., None], qq, q)
                hit |= newhit
                active &= ~newhit
                t = np.where(active, t + np.maximum(d * 0.85, 0.03), t)
                active &= t <= limit
                if not active.any():
                    break
            hit &= t < scene_dist
            ev = 0.03 * max(1, r * 0.1)
            gx = shape_dist(kind, q + [ev, 0, 0], r, height, age) - shape_dist(kind, q - [ev, 0, 0], r, height, age)
            gy = shape_dist(kind, q + [0, ev, 0], r, height, age) - shape_dist(kind, q - [0, ev, 0], r, height, age)
            gz = shape_dist(kind, q + [0, 0, ev], r, height, age) - shape_dist(kind, q - [0, 0, ev], r, height, age)
            nn = norm(np.stack([gx, gy, gz], -1))
            vq = frame_q(rd)
            edge = (1 - np.abs(np.sum(nn * -vq, -1))) ** 2.2
            if kind == 4:
                edge = smoothstep(r * 0.72, r, np.hypot(q[..., 0], q[..., 1]))
            surf = body * (1 - edge[..., None]) + rim * 1.6 * edge[..., None]
            if flags & 256 and kind in (1, 3, 6, 10, 12):
                k = smoothstep(0.006, 0.02, edge)[..., None]
                surf = np.array([1.0, 0.98, 0.95]) * (1 - k) + surf * k
            if kind == 9:
                surf = np.where((np.linalg.norm(q, axis=-1) < r * 0.25)[..., None], np.array([1.0, 0.96, 0.86]), surf)
            if kind in (14, 16):
                k = smoothstep(0.12, 0.6, edge)[..., None]
                surf = body * (1 - k) + rim * 1.15 * k
                lane = np.floor(np.arctan2(q[..., 1], q[..., 0]) * 7.0)
                dash = frac(q[..., 2] * 0.15 + tm * 2.5 + ghash(np.stack([lane, np.ones_like(lane), np.full_like(lane, 2.0)], -1))) >= 0.55
                lines = (ghash(np.stack([lane, np.full_like(lane, 3.0), np.full_like(lane, 5.0)], -1)) >= 0.78) * dash \
                    * smoothstep(0.3, 0.45, edge)
                ink = np.maximum((edge >= 0.8).astype(np.float64), lines * 0.85)[..., None]
                surf = surf * (1 - ink) + np.array([0.03, 0.03, 0.05]) * ink
            if kind == 13:
                crk = (np.abs(np.sin(q[..., 0] * 2.3 + q[..., 1] * 1.7) + np.sin(q[..., 2] * 2.1 - q[..., 1] * 1.3)) < 0.07)
                k = (crk * float(smoothstep(1.2, 1.3, age)))[..., None]
                surf = surf * (1 - k) + rim * 0.45 * k
            m = (env * cover * hit)[..., None]
            color = color * (1 - m) + surf * m
            add = add * (1 - m * 0.5)
            g = np.exp(-np.maximum(min_d, 0) * 1.4 / (1.0 if kind >= 5 else max(1, r * 0.35)))
            gm = (0.3 if kind in (14, 16) else 0.9 if flags & 256 else 0.55) * env * (1 + (edge_mask - 1) * inside)
            add = add + rim * (np.where(hit, 0, g) * gm)[..., None]
        if flags & 2:
            w = float(smoothstep(0, 0.08, age) * (1 - smoothstep(0.2, ln * 0.6, age)))
            near = float(1 - smoothstep(radius * 3, radius * 3 + 48, np.linalg.norm(src)))
            pulse = float(smoothstep(0, 0.03, age) * (1 - smoothstep(0.08, 0.12, age)))
            white = np.maximum(white, near * (w * 0.75 * edge_mask + 0.22 * pulse))
    if desat.max() > 0:
        lum = color @ np.array([0.299, 0.587, 0.114])
        gray = lum[..., None] * desat_tint
        color = color * (1 - desat[..., None]) + gray * desat[..., None]
    color = color + add
    color = color * (1 - flash) + flash_col * flash
    color = color * (1 - white[..., None]) + white[..., None]
    for s in slots:
        if s["flags"] & 32 and s["age"] < 0.06:
            color = color * 0.15 + (1 - np.clip(color, 0, 1)) * 0.85
    return np.clip(color, 0, 1).astype(np.float32)


# ------------------------------------------------------------------------------------------------ the rows

HAND = (0, 1.42, 0.9)
ROWS = [  # kind, caption, setup, (tick, later tick), camera (distance, yaw, pitch), extra code-side big (VfxBigMoment.start)
    ("REL_TENSA_ZANGETSU", "A  Soul Reaper Bankai: Tensa Zangetsu", dict(dir=(0, 0, 1)), (22, 34), (16, -38, 16), None),
    ("GETSUGA_BLACK_IMPACT", "A  Bankai Getsuga Tensho (black) lands", dict(at=(0, 0.8, 4), dir=(0, 0, 1)), (2, 12),
     (15, -30, 18), None),
    ("GRAN_REY_CERO_IMPACT", "A  Hollow: Gran Rey Cero lands", dict(at=(0, 1.0, 3), dir=(0, 0, 1)), (5, 18),
     (18, -38, 18), None),
    ("CERO_IMPACT", "A  a Gillian's Cero (green, scale 2.5): tier A by scale", dict(at=(0, 1.0, 3), dir=(0, 0, 1),
                                                                                    color=0x3CFF6A, scale=2.5),
     (3, 12), (20, -38, 18), "gillian"),
    ("ZWINGER_PULSE", "A  Quincy: Sankt Zwinger", dict(at=(0, 4.0, 3), dir=(0, -1, 0), scale=1.2), (3, 12),
     (15, -38, 16), None),
    ("LA_MUERTE", "A  Fullbringer: La Muerte", dict(at=(0, 0, 3)), (3, 14), (15, -38, 18), None),
    ("BOSS_CASCADA", "A  Harribel: Cascada (strike at 24)", dict(at=(0, 0, 3)), (26, 34), (17, -38, 18), None),
    ("CERO_CHARGE", "B  Cero charge at the hand (ramps up)", dict(at=HAND, dir=(0, 0, 1)), (12, 19), (9, -60, 12),
     None),
    ("CERO_TRAIL", "B  a Cero in flight (Grimmjow's blue) lights the ground", dict(at=(0, 1.1, -6), dir=(0, 0, 1.2),
                                                                                   color=0x3FA9FF), (6, 10),
     (14, -70, 16), None),
    ("KIDO_BYAKURAI", "B  Kido: Byakurai (line light along the reach)", dict(at=(0, 1.5, 0), dir=(0, 0, 18)), (1, 5),
     (16, -55, 18), None),
    ("HAKUREN", "B  Hakuren (cone) at NIGHT, BEFORE: the old light", dict(dir=(0, 0, 1)), (2, 10), (14, -45, 22),
     "night before"),
    ("HAKUREN", "B  Hakuren (cone) at NIGHT, AFTER: brighter, halo, ground point", dict(dir=(0, 0, 1)), (2, 10),
     (14, -45, 22), "night"),
    ("HAKUREN", "B  Hakuren (cone) at dusk, AFTER", dict(dir=(0, 0, 1)), (2, 10), (14, -45, 22), None),
    ("DIRTY_BOOTS", "B  Dirty Boots (ring) at NIGHT, BEFORE: the old light", dict(scale=1.3), (3, 9), (13, -38, 26),
     "night before"),
    ("DIRTY_BOOTS", "B  Dirty Boots (ring) at NIGHT, AFTER: wider ring, kick flash", dict(scale=1.3), (3, 9),
     (13, -38, 26), "night"),
    ("DIRTY_BOOTS", "B  Dirty Boots (ring) at dusk, AFTER", dict(scale=1.3), (3, 9), (13, -38, 26), None),
    ("SKLAVEREI", "B  Quincy: Sklaverei (new) at NIGHT: Reishi threads pulled in", dict(color=0xBFE8FF), (14, 30),
     (12, -38, 24), "night"),
    ("SKLAVEREI", "B  Quincy: Sklaverei (new) at dusk", dict(color=0xBFE8FF), (14, 30), (12, -38, 24), None),
    ("GETSUGA_IMPACT", "B  Getsuga Tensho (Shikai) lands", dict(at=(0, 1.0, 3), dir=(0, 0, 1)), (1, 7), (12, -38, 18),
     None),
    ("EMPOWERED_HIT", "B  an Empowered Hit (small and quick)", dict(at=(0, 1.1, 1.2), dir=(0, 0, 1)), (0, 2),
     (6, -38, 16), None),
    ("EMPOWERED_HIT", "B  an Empowered Hit at NIGHT (stays small)", dict(at=(0, 1.1, 1.2), dir=(0, 0, 1)), (0, 2),
     (6, -38, 16), "night"),
]


def gillian_big(sim, tick0):
    """VfxBigMoment.start for a Cero impact of scale >= 1.9 (not dark): RAILGUN | SPLIT, sphere 1.8 x scale."""
    c = sim.ctx.c
    kw = dict(fx="sphere", r=(1.8, 0), life=28, col=(pv.mix(c, 0xFFFFFF, 0.2), pv.mix(c, 0xFFFFFF, 0.35), "NONE"),
              flags=("dim", "desat", "rings", "shock", "core", "glow", "flash", "split"))
    return dict(kind="big", kw=kw, tick=tick0, pos=sim.origin.copy(), F=sim.F.copy(), len=0)


def row(eff, palette, frames, setup, ticks, camset, extra):
    opts = (extra or "").split()
    NIGHT[0] = "night" in opts
    if "before" in opts:
        from vfx_pass9 import BEFORE_LIGHTS
        eff = dict(eff, layers=[l for l in eff["layers"] if not (l[0] == "M" and l[1] == "light")]
                   + BEFORE_LIGHTS[eff["kind"]])
    sim = pv.Sim(eff, palette, frames, setup, seed=9)
    dist, yaw, pitch = camset
    target = sim.origin + pv.vec(0, 0.6, 0) + (sim.F * min(4, sim.beam_len()) * 0.4 if sim.has_dir() else 0)
    if eff["kind"] == "CERO_TRAIL":
        target = pv.vec(0, 0.8, 0)
    cam = pv.Camera(target, dist, yaw=yaw, pitch=pitch)
    world, n, base, sky, rd = cast(cam)
    fired, extra_bigs, out = [], [], {}
    loop, length = eff["loop"], eff["length"]
    for tick in range(max(ticks) + 1):
        age = tick % length if loop else tick
        if tick > 0 and eff["moving"] and sim.has_dir():
            sim.origin = sim.origin + sim.F * min(max(sim.dirlen, 0.4), 3) * sim.scale
        if loop or tick < length:
            if loop and age == 0:
                sim.cycle = tick // length
            sim.travel_to(age)
            sim.step(age)
            sim.feed()
            collect(eff, sim, age, tick, fired)
            if "gillian" in opts and tick == 0:
                extra_bigs.append(gillian_big(sim, 0))
        if tick in ticks:
            TIME[0] = tick / 20.0
            cv = pv.Canvas()
            cv.img = base.copy()
            for m in sorted(sim.meshes, key=lambda m: m["kind"] != "decal"):
                pv.draw_mesh(cv, cam, m, sim.clock)
            if sim.ribbon is not None:
                pv.draw_ribbon(cv, cam, sim.ribbon, sim.clock)
            for p in sorted(sim.parts, key=lambda p: -(cam.project(p.pos) or (0, 0, 0))[2]):
                pv.draw_particle(cv, cam, p)
            plain = np.clip(cv.img + cv.add, 0, 1).astype(np.float32)
            lit = attack_light(plain, world, n, sky, rd, lights_at(fired, sim, tick, cam.pos, hold=eff["loop"] or eff["kind"].endswith("_TRAIL")))
            slots = bigs_at(fired, sim, tick, cam.pos, extra_bigs)
            shaded = big_moment(lit, world, n, sky, rd, cam, slots) if slots else lit
            out[tick] = (img(plain), img(shaded))
        sim.tick(eff["moving"])
    return out


def img(a):
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8), "RGB").resize((TILE, TILE), Image.LANCZOS)


# ------------------------------------------------------------------------------------------------ the Bankai sheet

TOTEST = os.path.normpath(os.path.join(gen_vfx.ROOT, "..", "ToTest"))
BANKAI_ROWS = [  # kind, what to look for, three ticks (the big layer's tick in brackets), camera (distance, yaw, pitch)
    ("REL_TENSA_ZANGETSU", "Tensa Zangetsu [20]: black point snaps shut, a flat black ring edged red races out at the waist",
     (21, 26, 32), (22, -38, 22)),
    ("REL_KAGEYOSHI", "Senbonzakura Kageyoshi [24]: two rows of giant pink blades rise round him, stand, come apart",
     (29, 36, 42), (22, -38, 20)),
    ("REL_DAIGUREN", "Daiguren Hyorinmaru [18]: two faceted ice wings snap open behind the back",
     (19, 23, 32), (13, -25, 14)),
    ("REL_HAKKA", "Hakka no Togame [22]: a cut-crystal frost dome creeps out, holds, cracks (white-out at the border)",
     (28, 42, 50), (20, -38, 22)),
    ("REL_HIHIO_ZABIMARU", "Hihio Zabimaru [20]: a bone serpent coils up round him, its skull at the head",
     (23, 28, 40), (18, -38, 14)),
    ("REL_ZANKA", "Zanka no Tachi [13]: a great shell collapses onto the blade, then heat haze and a warm drain",
     (16, 21, 34), (16, -38, 16)),
    ("REL_KAMISHINI", "Kamishini no Yari [14]: one line of light to the horizon along the facing, rings shed along it",
     (15, 18, 26), (20, -70, 14)),
    ("REL_BENIHIME_ARATAME", "Benihime Aratame [26]: no body; crimson seams open over the ground, then are stitched shut",
     (31, 38, 50), (17, -38, 38)),
    ("REL_JAKUHO_RAIKOBEN", "Jakuho Raikoben [19]: a plated gold missile slams into being behind him and rises",
     (21, 30, 44), (18, -150, 12)),
]


def bankai_sheet():
    effects, palette, frames, _ = gen_vfx.load()
    by = {e["kind"]: e for e in effects}
    head, top = 18, 40
    out = Image.new("RGB", (3 * TILE + 8, top + len(BANKAI_ROWS) * (TILE + head)), (12, 12, 16))
    pv.label(out, "The nine Bankai bursts (big_moment.fsh shapes 5-13), particles + attack lights + the big-moment shader.",
             (4, 4), (255, 220, 140))
    pv.label(out, "Three moments each; the wielder faces +z (away from most cameras). Numpy port, not in-game captures.",
             (4, 20), (255, 220, 140))
    for r, (kind, caption, ticks, camset) in enumerate(BANKAI_ROWS):
        y0 = top + r * (TILE + head)
        frames_ = row(by[kind], palette, frames, dict(dir=(0, 0, 1)), ticks, camset, None)
        pv.label(out, caption, (4, y0 + 2), (230, 230, 230))
        for i, t in enumerate(ticks):
            out.paste(frames_[t][1], (i * TILE + 4 * (i > 0), y0 + head))
            pv.label(out, "t=%d" % t, (i * TILE + 7, y0 + head + 3))
        print("row", kind)
    os.makedirs(TOTEST, exist_ok=True)
    path = os.path.join(TOTEST, "bankai_bursts.png")
    out.save(path)
    print("wrote", path)


# ------------------------------------------------------------------------------------------------ the Cero sheet


def cero_slots(kind, kw, sim, start, tick, campos, level=1.0, since=-1.0, fired=False):
    """VfxBigMoment's riding slot for a Cero layer: a beam from the shot's start to the shot, or a vortex at the charge."""
    s = sim.scale
    shape = gen_vfx.BIG_SHAPES[kw["fx"]]
    flags = sum(gen_vfx.BIG_FLAGS[x] for x in kw.get("flags", ()))
    d = sim.F
    pos, height = sim.origin.copy(), 0.0
    if shape == 14:
        v = sim.origin - start
        ln = float(np.linalg.norm(v))
        if ln > 0.05:
            d = v / ln
        pos, height = start.copy(), ln
    return [dict(pos=pos - campos, age=tick / 20.0, len=600.0, shape=shape, body=pv.rgb(sim.ctx.col(kw["col"][0])),
                 rim=pv.rgb(sim.ctx.col(kw["col"][1])), radius=kw["r"][0] * s, height=height,
                 yaw=math.atan2(-d[0], d[2]), pitch=math.asin(max(-1.0, min(1.0, float(d[1])))), flags=flags,
                 level=level, since=since, fired=fired)]


def cero_frame(eff, palette, frames, setup, tick, cam, level=None, fired_at=None):
    """One shaded frame of a Cero effect at graph tick {@code tick} (a charge: its level; fired_at: the release tick)."""
    sim = pv.Sim(eff, palette, frames, setup, seed=9)
    start = sim.origin.copy()
    world, n, base, sky, rd = cast(cam)
    fired, layer = [], next(l[2] for l in eff["layers"] if l[0] == "M" and l[1] == "big" and l[2].get("fx") in ("beam", "vortex"))
    for t in range(tick + 1):
        if t > 0 and eff["moving"] and sim.has_dir():
            sim.origin = sim.origin + sim.F * min(max(sim.dirlen, 0.4), 3) * sim.scale
        age = t % eff["length"] if eff["loop"] else t
        if eff["loop"] or t < eff["length"]:
            sim.step(age)
            sim.feed()
            collect(eff, sim, age, t, fired)
        if t < tick:
            sim.tick(eff["moving"])
    TIME[0] = tick / 20.0
    cv = pv.Canvas()
    cv.img = base.copy()
    for m in sorted(sim.meshes, key=lambda m: m["kind"] != "decal"):
        pv.draw_mesh(cv, cam, m, sim.clock)
    if sim.ribbon is not None:
        pv.draw_ribbon(cv, cam, sim.ribbon, sim.clock)
    for p in sorted(sim.parts, key=lambda p: -(cam.project(p.pos) or (0, 0, 0))[2]):
        pv.draw_particle(cv, cam, p)
    plain = np.clip(cv.img + cv.add, 0, 1).astype(np.float32)
    lit = attack_light(plain, world, n, sky, rd, lights_at(fired, sim, tick, cam.pos, hold=True))
    if level is None:
        level = min(1.0, tick / max(1, eff.get("charge", 0) or 1))
    since = (tick - fired_at) / 20.0 if fired_at is not None else -1.0
    slots = cero_slots(eff["kind"], layer, sim, start, tick, cam.pos, level, since, fired_at is not None)
    return img(big_moment(lit, world, n, sky, rd, cam, slots))


HAND_AT = (0.35, 1.35, 0.8)
CERO_ROWS = [  # caption, kind, setup, [(tick, camera (target, distance, yaw, pitch), level, fired_at, cell caption)]
    ("Cero charge (red, the player's): the vortex grows and draws in with the charge level, snaps shut on firing",
     "CERO_CHARGE", dict(at=HAND_AT, dir=(0, 0, 1), color=0xFF2A2A),
     [(5, (HAND_AT, 4.5, -30, 12), 0.25, None, "level 0.25"), (12, (HAND_AT, 4.5, -30, 12), 0.6, None, "level 0.6"),
      (19, (HAND_AT, 4.5, -30, 12), 1.0, None, "level 1 (held)"), (21, (HAND_AT, 4.5, -30, 12), 1.0, 20, "fired +1 tick")]),
    ("Gran Rey Cero charge (crimson, grand: 12 arms), from behind the caster and from the side",
     "GRAN_REY_CERO_CHARGE", dict(at=HAND_AT, dir=(0, 0, 1)),
     [(8, (HAND_AT, 6, -20, 12), 0.25, None, "level 0.25, behind"), (20, (HAND_AT, 6, -20, 12), 0.65, None, "level 0.65, behind"),
      (29, (HAND_AT, 6, -20, 12), 1.0, None, "level 1, behind"), (29, (HAND_AT, 6, 95, 8), 1.0, None, "level 1, side")]),
    ("Cero in flight (red, scale 1): a beam from the muzzle to a comet head, white core, ink outline and speed lines",
     "CERO_TRAIL", dict(at=(0.35, 1.35, 1.0), dir=(0, 0, 2.0), color=0xFF2A2A),
     [(4, ((0, 1.3, 6), 12, 90, 8), None, None, "side, 4 ticks"), (8, ((0, 1.3, 9), 16, 90, 8), None, None, "side, 8 ticks"),
      (4, ((0, 1.6, 6), 8.5, -8, 8), None, None, "behind the caster"), (8, ((0, 1.6, 8), 10, -8, 8), None, None, "behind, 8 ticks")]),
    ("Gran Rey Cero in flight (Grimmjow's cyan, size 2.4): wide beam, comet head, jagged ribbons twisting near the muzzle",
     "GRAN_REY_CERO_TRAIL", dict(at=(0.35, 1.35, 1.0), dir=(0, 0, 2 / 2.4), color=0x3FD8FF, scale=2.4),
     [(4, ((0, 1.5, 9), 20, 90, 8), None, None, "side, 4 ticks"), (8, ((0, 1.5, 12), 24, 90, 8), None, None, "side, 8 ticks"),
      (4, ((0, 2.0, 8), 10, -8, 8), None, None, "behind the caster"), (8, ((0, 2.0, 10), 12, -8, 6), None, None, "behind, 8 ticks")]),
    ("Mob Ceros keep their colours: a Gillian's green (scale 2.5), Cero Oscuras (black-green: a black beam edged green)",
     None, None,
     [(6, ((0, 2.0, 9), 22, 90, 8), None, None, "green Gillian, side", ("CERO_TRAIL", dict(at=(0, 3, 0), dir=(0, 0, 0.8), color=0x3CFF6A, scale=2.5))),
      (6, ((0, 2.5, 6), 11, -8, 8), None, None, "green Gillian, behind", ("CERO_TRAIL", dict(at=(0, 3, 0), dir=(0, 0, 0.8), color=0x3CFF6A, scale=2.5))),
      (6, ((0, 1.3, 7), 14, 90, 8), None, None, "Cero Oscuras, side", ("CERO_TRAIL", dict(at=(0, 1.3, 0), dir=(0, 0, 2.0), color=0x0E3A1E, scale=1.2))),
      (12, ((0.35, 1.35, 0.8), 4.5, -30, 12), None, None, "Oscuras charge, level 0.6", ("CERO_CHARGE", dict(at=(0.35, 1.35, 0.8), dir=(0, 0, 1), color=0x0E3A1E)))]),
]


def cero_sheet():
    effects, palette, frames, _ = gen_vfx.load()
    by = {e["kind"]: e for e in effects}
    head, top = 18, 40
    out = Image.new("RGB", (4 * TILE + 12, top + len(CERO_ROWS) * (TILE + head)), (12, 12, 16))
    pv.label(out, "Cero pass: the charge vortex (big_moment.fsh shape 15) and the beam with a comet head (shape 14), with "
                  "the particles and attack lights.", (4, 4), (255, 220, 140))
    pv.label(out, "The caster stands at the origin aiming +z. Numpy port, not in-game captures.", (4, 20), (255, 220, 140))
    for r, (caption, kind, setup, cells) in enumerate(CERO_ROWS):
        y0 = top + r * (TILE + head)
        pv.label(out, caption, (4, y0 + 2), (230, 230, 230))
        for i, cell in enumerate(cells):
            tick, (target, dist, yaw, pitch), level, fired_at, cap = cell[:5]
            k, st = cell[5] if len(cell) > 5 else (kind, setup)
            cam = pv.Camera(pv.vec(*target), dist, yaw=yaw, pitch=pitch)
            im = cero_frame(by[k], palette, frames, st, tick, cam, level, fired_at)
            out.paste(im, (i * (TILE + 4), y0 + head))
            pv.label(out, cap, (i * (TILE + 4) + 3, y0 + head + 3))
        print("row", r)
    os.makedirs(TOTEST, exist_ok=True)
    path = os.path.join(TOTEST, "cero_beam_charge.png")
    out.save(path)
    print("wrote", path)


def main():
    if "--bankai" in sys.argv:
        bankai_sheet()
        return
    if "--cero" in sys.argv:
        cero_sheet()
        return
    effects, palette, frames, _ = gen_vfx.load()
    by = {e["kind"]: e for e in effects}
    head = 18
    top = 40
    out = Image.new("RGB", (3 * TILE + 8, top + len(ROWS) * (TILE + head)), (12, 12, 16))
    pv.label(out, "VFX pass 9: attacks that change the picture. Left: particles and meshes only (passes 1-8). Middle: the "
                  "same frame with the pass-9 shaders.", (4, 4), (255, 220, 140))
    pv.label(out, "Right: a later frame with the shaders (afterglow, fade). A = big moment (railgun look), B = attack "
                  "light. Shaders: numpy ports, not in-game captures.", (4, 20), (255, 220, 140))
    for r, (kind, caption, setup, ticks, camset, extra) in enumerate(ROWS):
        y0 = top + r * (TILE + head)
        frames_ = row(by[kind], palette, frames, setup, ticks, camset, extra)
        pv.label(out, "%s   (%s)" % (caption, kind), (4, y0 + 2), (230, 230, 230))
        t0, t1 = ticks
        cells = [(frames_[t0][0], "particles only  t=%d" % t0), (frames_[t0][1], "+ shaders  t=%d" % t0),
                 (frames_[t1][1], "+ shaders  t=%d" % t1)]
        for i, (im, cap) in enumerate(cells):
            out.paste(im, (i * TILE + 4 * (i > 0), y0 + head))
            pv.label(out, cap, (i * TILE + 7, y0 + head + 3))
        print("row", kind)
    path = os.path.join(pv.SHEETS, "vfx_attack_shaders.png")
    os.makedirs(pv.SHEETS, exist_ok=True)
    out.save(path)
    print("wrote", os.path.relpath(path, gen_vfx.ROOT))


if __name__ == "__main__":
    main()
