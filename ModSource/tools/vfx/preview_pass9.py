"""Preview sheet of VFX pass 9: the same lit scene with particles only, and with the two post shaders on top.

    python ModSource/tools/vfx/preview_pass9.py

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
        if f["kind"] != "big":
            continue
        kw = f["kw"]
        age = (tick - f["tick"]) / 20.0
        length = max(0.1, kw.get("life", 20) / 20.0)
        if age > length:
            continue
        body, rim = kw["col"][0], kw["col"][1]
        flags = sum(gen_vfx.BIG_FLAGS[x] for x in kw.get("flags", ()))
        out.append(dict(pos=f["pos"] - campos, age=age, len=length, shape=gen_vfx.BIG_SHAPES[kw.get("fx", "none")],
                        body=pv.rgb(body if isinstance(body, int) else sim.ctx.col(body)),
                        rim=pv.rgb(0xFFFFFF if rim == "NONE" else rim if isinstance(rim, int) else sim.ctx.col(rim)),
                        radius=kw["r"][0] * s, height=kw["r"][1] * s, yaw=math.atan2(-f["F"][0], f["F"][2]) if sim.has_dir() else 0.0,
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
    split = np.zeros((N, N))
    rip = np.zeros((N, N, 2))
    shock_col = np.zeros((N, N, 3))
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
        if s["flags"] & 128:
            p = cam.project(s["pos"] + cam.pos)
            phase = s["age"] / min(s["len"], 1.3)
            if p is not None and 0 < phase < 1:
                world_r = s["age"] * (14.0 + s["radius"] * 3.0)
                ring_r = world_r / (1.4 * max(float(np.linalg.norm(s["pos"])), 1.5))
                c = uv - np.array([p[0] / N, p[1] / N])
                d = np.linalg.norm(c, axis=-1)
                band = 1 - smoothstep(0.012, 0.03, np.abs(d - ring_r))
                rip += norm(c + 1e-5) * (band * (1 - phase) * 0.02)[..., None]
                shock_col += s["rim"] * (band * (1 - phase) * 0.35)[..., None]
    if split.max() > 0 or np.abs(rip).max() > 0:
        c = uv - 0.5
        off = c * (np.sum(c * c, -1) * 0.09 * split)[..., None] + rip
        scene = np.stack([sample(scene_img, uv + off)[..., 0], sample(scene_img, uv + rip * 0.5)[..., 1],
                          sample(scene_img, uv - off)[..., 2]], -1)
    else:
        scene = scene_img.copy()
    fc = np.abs(uv * 2 - 1)
    edge_mask = smoothstep(0.6, 0.97, np.maximum(fc[..., 0], fc[..., 1]))
    color = scene.astype(np.float64)
    add = shock_col
    white = np.zeros((N, N))
    flash, flash_col = 0.0, np.zeros(3)
    desat = np.zeros((N, N))
    scene_dist = np.where(sky, 1000.0, np.linalg.norm(world, axis=-1))
    for s in slots:
        src, age, kind, body, rim, ln = s["pos"], s["age"], s["shape"], s["body"], s["rim"], s["len"]
        radius, height, yaw, flags = s["radius"], s["height"], s["yaw"], s["flags"]
        env = float(smoothstep(0, 0.12, age) * (1 - smoothstep(ln * 0.75, ln, age)))
        if env <= 0:
            continue
        src_dist = np.linalg.norm(world - src, axis=-1)
        if flags & 1:
            near = 1 - smoothstep(radius * 4, radius * 4 + 40, src_dist)
            color *= (1 - env * np.minimum(0.45, 0.2 + 0.35 * near) * edge_mask)[..., None]
        if flags & 64:
            lit = 1 - smoothstep(radius * 2, radius * 2 + 18, src_dist)
            desat = np.maximum(desat, env * 0.7 * (1 - lit) * np.where(sky, 0.8, 1.0))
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
        cy, sy = math.cos(yaw), math.sin(yaw)
        fwd, side = np.array([-sy, 0, cy]), np.array([-cy, 0, -sy])
        r = radius * float(ease_out_back(age / (0.18 if kind == 3 else 0.3)) * (1 - smoothstep(ln * 0.72, ln, age)))
        if kind == 4:
            r = radius * float(smoothstep(0, 0.6, age / ln * 3) * (1 - smoothstep(ln * 0.8, ln, age)))
        if r > 0.01 and kind >= 1:
            q0 = np.array([(-src) @ side, -src[1], (-src) @ fwd])
            inside = float(1 - smoothstep(-0.6, 0.4, shape_dist(kind, q0[None], r, height, age)[0]))
            looming = float(1 - smoothstep(r * 1.5, r * 4 + 2, np.linalg.norm(src)))
            cover = (1 - inside) * ((1 - looming) + looming * (0.35 + 0.65 * edge_mask)) + inside * 0.8 * edge_mask
            t = np.zeros((N, N))
            min_d = np.full((N, N), 1e9)
            hit = np.zeros((N, N), bool)
            q = np.zeros((N, N, 3))
            limit = np.minimum(scene_dist, np.linalg.norm(src) + radius * 2 + height + 4)
            active = np.ones((N, N), bool)
            for _ in range(64):
                p = rd * t[..., None] - src
                qq = np.stack([p @ side, p[..., 1], p @ fwd], -1)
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
            vq = np.stack([rd @ side, rd[..., 1], rd @ fwd], -1)
            edge = (1 - np.abs(np.sum(nn * -vq, -1))) ** 2.2
            if kind == 4:
                edge = smoothstep(r * 0.72, r, np.hypot(q[..., 0], q[..., 1]))
            surf = body * (1 - edge[..., None]) + rim * 1.6 * edge[..., None]
            if flags & 256 and kind in (1, 3):
                k = smoothstep(0.006, 0.02, edge)[..., None]
                surf = np.array([1.0, 0.98, 0.95]) * (1 - k) + surf * k
            m = (env * cover * hit)[..., None]
            color = color * (1 - m) + surf * m
            add = add * (1 - m * 0.5)
            g = np.exp(-np.maximum(min_d, 0) * 1.4 / max(1, r * 0.35))
            gm = (0.9 if flags & 256 else 0.55) * env * (1 + (edge_mask - 1) * inside)
            add = add + rim * (np.where(hit, 0, g) * gm)[..., None]
        if flags & 2:
            w = float(smoothstep(0, 0.08, age) * (1 - smoothstep(0.2, ln * 0.6, age)))
            near = float(1 - smoothstep(radius * 3, radius * 3 + 48, np.linalg.norm(src)))
            pulse = float(smoothstep(0, 0.03, age) * (1 - smoothstep(0.08, 0.12, age)))
            white = np.maximum(white, near * (w * 0.75 * edge_mask + 0.22 * pulse))
    if desat.max() > 0:
        lum = color @ np.array([0.299, 0.587, 0.114])
        gray = lum[..., None] * np.array([0.9, 0.95, 1.06])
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


def main():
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
