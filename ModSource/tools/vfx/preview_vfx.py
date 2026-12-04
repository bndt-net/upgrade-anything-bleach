"""Offline previewer for the VFX graph: renders each effect's timeline as a strip of frames.

    python ModSource/tools/vfx/preview_vfx.py            # every effect + contact sheet
    python ModSource/tools/vfx/preview_vfx.py CERO_IMPACT SHUNPO

Writes ModSource/tools/preview/vfx/<KIND>.png (8 frames along the timeline, tick numbers on top) and
contact_sheet.png (the busiest frame of every effect). It reads the same definitions as the game (gen_vfx.load()) and
re-implements VfxGraph's emission rules and BleachParticle's motion, so what is wrong here is wrong in game.

Approximations (look only, not timing): meshes are drawn untextured with soft edges (the game scrolls the mesh-sheet
bands along them); sprites that face a plane or the body are drawn as squashed billboards; the ground is the plane
y = 0; the camera is a fixed three-quarter view; secondary layers are on, reducedMotion is off, third person.
"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_vfx  # noqa: E402

ROOT = gen_vfx.ROOT
TEX = os.path.join(ROOT, "src", "main", "resources", "assets", "bleachmod", "textures", "particle")
OUT = os.path.join(ROOT, "tools", "preview", "vfx")

SS = 2                      # supersampling
W = H = 256                 # final frame size
FRAMES = 8
BG_TOP = np.array([0.10, 0.11, 0.14])
BG_BOT = np.array([0.20, 0.20, 0.22])

EASE = {"LINEAR": lambda t: t,
        "OUT_CUBIC": lambda t: 1 - (1 - t) ** 3,
        "IN_CUBIC": lambda t: t ** 3,
        "SMOOTH": lambda t: t * t * (3 - 2 * t),
        "OUT_BACK": lambda t: 1 + 2.70158 * (t - 1) ** 3 + 1.70158 * (t - 1) ** 2,
        "OUT_QUART": lambda t: 1 - (1 - t) ** 4}


def ease(name, t):
    return EASE[name](min(1.0, max(0.0, t)))


# ------------------------------------------------------------------------------------------------ how each kind is
# played in the preview (mirrors VfxClient.preview): direction (its length is reach for beams and lashes), scale, colour

SETUP = {
    "ZABIMARU_LASH": dict(dir=(0, 0, 8), at=(0, 1.2, 0)),
    "SHINSO_EXTEND": dict(dir=(0, 0, 14), at=(0, 1.2, 0)),
    "HIKOTSU_TAIHO_BEAM": dict(dir=(0, 0, 16), at=(0, 1.2, 0)),
    "SHUNPO": dict(dir=(0, 0, 6)), "HIRENKYAKU": dict(dir=(0, 0, 6)), "BRINGER_LIGHT": dict(dir=(0, 0, 6)),
    "PETAL_STORM": dict(scale=5),
    "GETSUGA_TRAIL": dict(dir=(0, 0, 1.2), at=(0, 1.2, -6)),
    "CERO_TRAIL": dict(dir=(0, 0, 1.2), at=(0, 1.2, -6)),
    "ICE_DRAGON_TRAIL": dict(dir=(0, 0, 1.2), at=(0, 1.2, -6), scale=1.4),
    "FLAME_WAVE_TRAIL": dict(dir=(0, 0, 1.2), at=(0, 1.2, -6)),
    "RAIKOBEN_TRAIL": dict(dir=(0, 0, 1.2), at=(0, 1.2, -6), scale=1.2),
    "QUINCY_ARROW_TRAIL": dict(dir=(0, 0, 2.0), at=(0, 1.2, -8)),
    "CERO_CHARGE": dict(at=(0, 1.4, 0)), "HIKOTSU_TAIHO_CHARGE": dict(at=(0, 1.4, 0)),
    "SLASH": dict(at=(0, 1.2, 0)), "GETSUGA_IMPACT": dict(at=(0, 1.2, 0)), "GETSUGA_BLACK_IMPACT": dict(at=(0, 1.2, 0)),
    "CERO_IMPACT": dict(at=(0, 1.2, 0)), "ICE_IMPACT": dict(at=(0, 1.0, 0)), "NAKE_IMPACT": dict(at=(0, 1.0, 0)),
    "HOMONKA_MARK": dict(at=(0, 1.3, 0)), "HOMONKA_TRIGGER": dict(at=(0, 1.3, 0)),
    "IMPRINT_COMPLETE": dict(at=(0, 1.1, 0), dir=(0, 1, 0)), "NAME_SLIP": dict(at=(0, 1.1, 0)),
    "LICHT_REGEN": dict(at=(0, 1.4, 0)), "PETAL_CONE": dict(at=(0, 1.3, 0)),
    "GARGANTA_OPEN": dict(at=(0, 2, 0)), "GARGANTA_DRIFT": dict(at=(0, 2, 0)),
    "DANGAI_KORYU": dict(dir=(0, 0, 1)),
    "KOTOTSU_APPROACH": dict(dir=(0, 0, -1), at=(0, 0, 4)),
    "BONE_SPEAR_TRAIL": dict(dir=(0, 0, 1.6), at=(0, 1.2, -7)),
    "SHUNKO_BURST": dict(dir=(0, 0, 1)),
}
# extra strips: same effect, another colour (black energy, other spirits)
EXTRA = [("GETSUGA_TRAIL", "GETSUGA_TRAIL_black", dict(dir=(0, 0, 1.2), at=(0, 1.2, -6), color="BANKAI_BLACK", scale=1.3)),
         ("CERO_IMPACT", "CERO_IMPACT_black", dict(at=(0, 1.2, 0), color="CERO_BLACK")),
         ("RELEASE_SHIKAI", "RELEASE_SHIKAI_senbonzakura", dict(color=0xFFA6C9)),
         ("RELEASE_BANKAI", "RELEASE_BANKAI_benihime", dict(color=0xD0103A)),
         ("AURA", "AURA_bankai", dict(color="BANKAI_BLACK"))]


# ------------------------------------------------------------------------------------------------ colours

def rgb(c):
    return np.array([(c >> 16) & 255, (c >> 8) & 255, c & 255], dtype=np.float32) / 255.0


def mix(a, b, t):
    ra, ga, ba_ = (a >> 16) & 255, (a >> 8) & 255, a & 255
    rb, gb, bb = (b >> 16) & 255, (b >> 8) & 255, b & 255
    return (int(ra + (rb - ra) * t) << 16) | (int(ga + (gb - ga) * t) << 8) | int(ba_ + (bb - ba_) * t)


class Ctx:
    def __init__(self, palette, color):
        self.pal = palette
        self.c = color

    def col(self, code):
        """Mirrors VfxGraph.resolve; returns an int colour or None."""
        if code == "NONE" or code is None:
            return None
        c = self.c
        dark = ((c >> 16) & 255) + ((c >> 8) & 255) + (c & 255) < 90
        edge = self.pal["DARK_EDGE"]
        if code == "$c":
            return edge if dark else c
        if code == "$cd":
            return c if dark else mix(c, 0, 0.72)
        if code == "$cl":
            return mix(edge, 0xFFFFFF, 0.3) if dark else mix(c, 0xFFFFFF, 0.6)
        if code == "$cdeep":
            return mix(edge, 0, 0.4) if dark else mix(c, 0, 0.35)
        if code == "$core":
            return 0 if dark else 0xFFFFFF
        return self.pal[code]


# ------------------------------------------------------------------------------------------------ camera


class Camera:
    def __init__(self, target, dist, yaw=-38.0, pitch=24.0, fov=55.0):
        self.t = np.array(target, dtype=np.float64)
        y, p = math.radians(yaw), math.radians(pitch)
        offset = np.array([math.sin(y) * math.cos(p), math.sin(p), -math.cos(y) * math.cos(p)]) * dist
        self.pos = self.t + offset
        self.fwd = (self.t - self.pos) / np.linalg.norm(self.t - self.pos)
        self.right = np.cross(self.fwd, [0, 1, 0])
        self.right /= np.linalg.norm(self.right)
        self.up = np.cross(self.right, self.fwd)
        self.f = (W * SS / 2) / math.tan(math.radians(fov / 2))

    def project(self, p):
        d = np.asarray(p, dtype=np.float64) - self.pos
        z = d @ self.fwd
        if z < 0.1:
            return None
        x = d @ self.right
        y = d @ self.up
        return (W * SS / 2 + x / z * self.f, H * SS / 2 - y / z * self.f, z)

    def ppb(self, z):
        return self.f / z


# ------------------------------------------------------------------------------------------------ the canvas


class Canvas:
    def __init__(self):
        n = W * SS
        g = np.linspace(0, 1, n, dtype=np.float32)[:, None, None]
        self.img = np.broadcast_to(BG_TOP * (1 - g) + BG_BOT * g, (n, n, 3)).astype(np.float32).copy()
        self.add = np.zeros((n, n, 3), np.float32)

    def blend(self, x0, y0, rgba):
        """Alpha-composites an (h, w, 4) float tile at (x0, y0)."""
        self._apply(x0, y0, rgba, additive=False)

    def glow(self, x0, y0, rgba):
        self._apply(x0, y0, rgba, additive=True)

    def _apply(self, x0, y0, tile, additive):
        n = W * SS
        h, w = tile.shape[:2]
        x0, y0 = int(round(x0)), int(round(y0))
        ax0, ay0, ax1, ay1 = max(0, x0), max(0, y0), min(n, x0 + w), min(n, y0 + h)
        if ax0 >= ax1 or ay0 >= ay1:
            return
        t = tile[ay0 - y0:ay1 - y0, ax0 - x0:ax1 - x0]
        a = t[..., 3:4]
        if additive:
            self.add[ay0:ay1, ax0:ax1] += t[..., :3] * a
        else:
            region = self.img[ay0:ay1, ax0:ax1]
            region *= (1 - a)
            region += t[..., :3] * a

    def mask_tile(self, draw_fn, bbox, blur):
        """Rasterises a mask by draw_fn(ImageDraw, dx, dy) within bbox; returns (x0, y0, mask float)."""
        x0, y0, x1, y1 = [int(v) for v in bbox]
        pad = int(blur * 3) + 2
        x0, y0, x1, y1 = x0 - pad, y0 - pad, x1 + pad, y1 + pad
        n = W * SS
        x0c, y0c, x1c, y1c = max(-pad, x0), max(-pad, y0), min(n + pad, x1), min(n + pad, y1)
        if x1c - x0c < 1 or y1c - y0c < 1 or (x1c - x0c) * (y1c - y0c) > 4 * n * n:
            return None
        m = Image.new("L", (x1c - x0c, y1c - y0c), 0)
        draw_fn(ImageDraw.Draw(m), -x0c, -y0c)
        if blur > 0:
            m = m.filter(ImageFilter.GaussianBlur(blur))
        return x0c, y0c, np.asarray(m, np.float32) / 255.0

    def shape(self, draw_fn, bbox, color, alpha, additive, blur=1.5):
        r = self.mask_tile(draw_fn, bbox, blur)
        if r is None or color is None or alpha <= 0.003:
            return
        x0, y0, m = r
        tile = np.empty(m.shape + (4,), np.float32)
        tile[..., :3] = rgb(color)
        tile[..., 3] = np.clip(m * alpha, 0, 1)
        self._apply(x0, y0, tile, additive)

    def screen(self, color, alpha):
        self.add += rgb(color) * alpha

    def vignette(self, strength):
        n = W * SS
        yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) / n - 0.5
        d = np.clip((np.sqrt(xx * xx + yy * yy) - 0.25) / 0.45, 0, 1)
        self.img *= (1 - d * strength)[..., None]

    def final(self):
        out = np.clip(self.img + self.add, 0, 1)
        im = Image.fromarray((out * 255).astype(np.uint8), "RGB")
        return im.resize((W, H), Image.LANCZOS)


# ------------------------------------------------------------------------------------------------ sprites

_SPRITES = {}


def sprite(name, frame):
    key = (name, frame)
    if key not in _SPRITES:
        path = os.path.join(TEX, "%s_%d.png" % (name, frame))
        _SPRITES[key] = Image.open(path).convert("RGBA")
    return _SPRITES[key]


# ------------------------------------------------------------------------------------------------ simulation


def vec(*a):
    return np.array(a, dtype=np.float64)


def rng_range(r, v):
    if isinstance(v, (tuple, list)):
        return r.uniform(v[0], v[1] if len(v) > 1 else v[0])
    return float(v)


class Particle:
    __slots__ = ("pos", "old", "vel", "life", "age", "spr", "frames", "fmode", "fidx", "fticks", "s0", "s1", "ease",
                 "c0", "c1", "alpha", "fin", "fout", "glow", "drag", "grav", "curl", "phase", "attract", "ak",
                 "orbit", "orbit_spd", "oc", "orad", "orv", "oang", "orise", "roll", "spin", "facing", "dir", "flip", "byaw")


class Sim:
    def __init__(self, eff, palette, frames, setup, seed):
        self.e = eff
        self.r = random.Random(seed)
        self.frames = frames
        self.scale = setup.get("scale", 1.0)
        col = setup.get("color")
        if isinstance(col, str):
            col = palette[col]
        self.ctx = Ctx(palette, col if col is not None else palette[eff["color"]])
        d = vec(*setup.get("dir", (0, 0, 0)))
        self.dirlen = float(np.linalg.norm(d))
        self.F = d / self.dirlen if self.dirlen > 1e-4 else vec(0, 0, 1)
        h = math.hypot(self.F[0], self.F[2])
        self.S = vec(-self.F[2] / h, 0, self.F[0] / h) if h > 1e-4 else vec(1, 0, 0)
        self.U2 = np.cross(self.S, self.F)
        self.origin = vec(*setup.get("at", (0, 0, 0)))
        self.parts = []
        self.meshes = []
        self.ribbon = None
        self.acc = {}
        self.spawned = 0
        self.budget = palette["BUDGET_" + eff["budget"]]
        self.flash = []
        self.press = []
        self.clock = 0
        self.cycle = 0      # restarts of a looping effect (VfxInstance.cycle): "once" layers play in cycle 0 only

    def has_dir(self):
        return self.dirlen > 1e-4

    def beam_len(self):
        return min(self.dirlen, 64) if self.has_dir() else 4 * self.scale

    def at(self, a, face=False, end=False, ground=False):
        s = self.scale
        o = self.origin + (self.S * a[0] + vec(0, a[1], 0) + self.F * a[2]) * s
        if face:
            o = o + vec(0, 1.62 * s, 0)
        if end:
            o = o + self.F * self.beam_len()
        if ground:
            o[1] = 0.06
        return o

    # ---------------------------------------------------------------- one tick of the effect (VfxGraph.step)
    def step(self, age):
        e = self.e
        for layer in e["layers"]:
            if layer[0] == "M" and layer[2].get("t", 0) == age:
                self.mesh(layer[1], layer[2])
        for li, layer in enumerate(e["layers"]):
            if layer[0] != "P":
                continue
            p = layer[1]
            t0, t1 = p.get("t", (0, 1))
            every = p.get("every", 1)
            if age < t0 or age >= t1 or (age - t0) % every or p.get("onlyFirst"):
                continue
            if (p.get("once") and self.cycle > 0) or (p.get("later") and self.cycle == 0):
                continue
            if "rate" in p:
                a = self.acc.get(li, 0.0) + p["rate"] * every
                k = int(a)
                self.acc[li] = a - k
            else:
                n = p.get("n", 1)
                k = max(1, round(n))
                if n < 1 and self.r.random() >= n:
                    k = 0
            emission = (age - t0) // every
            for i in range(k):
                if self.spawned >= self.budget:
                    return
                self.emit(p, i, k, emission)
                self.spawned += 1

    def emit(self, p, i, k, emission):
        r_, s = self.r, self.scale
        F, S, U2 = self.F, self.S, self.U2
        c = self.at(p.get("at", (0, 0, 0)), p.get("face"), p.get("end"), p.get("ground"))
        shape = p.get("shape", ("point", 0, 0))
        kind, r0, r1 = shape
        rad = r_.uniform(r0, max(r0, r1)) * s
        even = "even" in p
        ang = (2 * math.pi * i / k + math.radians(p["even"]) * emission) if even else r_.random() * 2 * math.pi
        q = vec(0, 0, 0)
        tng = vec(0, 0, 0)

        def unit():
            z = r_.uniform(-1, 1)
            t = r_.random() * 2 * math.pi
            rr = math.sqrt(1 - z * z)
            return vec(rr * math.cos(t), z, rr * math.sin(t))

        if kind == "sphere":
            rv = unit()
            q = rv * rad
        elif kind in ("ring", "disc"):
            if kind == "disc":
                rad = max(r0, r1) * s * math.sqrt(r_.random())
            rv = vec(math.cos(ang), 0, math.sin(ang))
            h = p.get("h", (0, 0))
            q = rv * rad + vec(0, rng_range(r_, h) * s, 0)
            tng = vec(-rv[2], 0, rv[0])
        elif kind == "line":
            l0, l1 = p.get("l", (0, 1))
            f = i / (k - 1) if even and k > 1 else r_.random()
            d = f * -l1 * self.beam_len() if l1 < 0 else (l0 + (l1 - l0) * f) * s
            rv = F.copy()
            q = F * d + unit() * rad
        elif kind == "cone":
            ca = r_.random() * 2 * math.pi
            spread = math.sqrt(r_.random()) * math.sin(math.radians(p.get("cone", 30)))
            rv = F + (S * math.cos(ca) + U2 * math.sin(ca)) * spread
            rv /= np.linalg.norm(rv)
            q = rv * rad
        elif kind == "pring":
            cc, sn = math.cos(ang), math.sin(ang)
            rv = S * cc + U2 * sn
            q = rv * rad
            tng = np.cross(F, rv)
        elif kind == "box":
            side = r_.uniform(r0, r1) * (1 if r_.random() < 0.5 else -1)
            up = rng_range(r_, p.get("h", (0, 0)))
            fwd = rng_range(r_, p.get("l", (0, 0)))
            q = (S * side + F * fwd + vec(0, up, 0)) * s
            rv = S * math.copysign(1, side)
        else:
            rv = unit()
        pt = Particle()
        pt.pos = c + q
        pt.old = pt.pos.copy()
        v = rng_range(r_, p.get("v", 0)) * s
        vu = rng_range(r_, p.get("vu", 0)) * s
        vf = rng_range(r_, p.get("vf", 0)) * s
        vt = rng_range(r_, p.get("vt", 0)) * s
        pt.vel = rv * v + vec(0, vu, 0) + F * vf + tng * vt
        if p.get("vj"):
            pt.vel = pt.vel + vec(r_.uniform(-1, 1), r_.uniform(-1, 1), r_.uniform(-1, 1)) * p["vj"] * s
        life = p.get("life", 10)
        lo, hi = (life, life) if not isinstance(life, (tuple, list)) else life
        pt.life = r_.randint(int(lo), int(max(lo, hi)))
        pt.age = 0
        spr = p.get("spr", "GLOW").lower()
        pt.spr = spr
        pt.frames = self.frames[spr]
        fr = p.get("fr")
        pt.fticks = 4
        if fr is None or isinstance(fr, int):
            pt.fmode, pt.fidx = "fix", fr or 0
        elif fr == "rand":
            pt.fmode, pt.fidx = "fix", r_.randrange(pt.frames)
        elif fr == "age":
            pt.fmode, pt.fidx = "age", 0
        else:
            pt.fmode, pt.fidx, pt.fticks = fr[0], 0, fr[1]
        size = p.get("size", (0.2, 0.2, "LINEAR"))
        ss = 1 if p.get("ns") else s
        pt.s0, pt.s1, pt.ease = size[0] * ss, size[1] * ss, size[2] if len(size) > 2 else "LINEAR"
        col = p.get("col", "WHITE")
        ca, cb = (col, col) if isinstance(col, str) else col
        pt.c0 = self.ctx.col(ca)
        pt.c1 = self.ctx.col(cb)
        pt.alpha, pt.fin, pt.fout = p.get("a", (1, 0.1, 0.4))
        pt.glow = bool(p.get("glow"))
        pt.drag = p.get("drag", 1.0)
        pt.grav = p.get("grav", 0) * s
        pt.curl = p.get("curl", 0)
        pt.phase = r_.random() * 2 * math.pi
        pt.attract = p.get("attract", 0) != 0
        pt.ak = p.get("attract", 0)
        pt.oc = c
        ob = p.get("orbit")
        pt.orbit = ob is not None and ob[0] != 0
        pt.orbit_spd = ob[0] if ob else 0
        if pt.orbit:
            pt.orad = math.hypot(q[0], q[2])
            pt.orv = ob[1] * s
            pt.oang = math.atan2(q[2], q[0])
            pt.orise = ob[2] * s
        roll = p.get("roll", (False, 0, 0))
        pt.roll = math.radians(roll[1]) + (r_.random() * 2 * math.pi if roll[0] else 0)
        pt.spin = roll[2]
        pt.facing = "body" if "body" in p else p.get("fc", "camera")
        pt.dir = F
        pt.flip = bool(p.get("flip"))
        pt.byaw = float(p.get("body", 0))
        self.parts.append(pt)

    # ---------------------------------------------------------------- meshes (VfxGraph.mesh2)
    def mesh(self, kind, m):
        ctx = self.ctx
        s = self.scale
        cols = m.get("col", ("$c", "WHITE", "NONE"))
        ca, cb, cc = ctx.col(cols[0]), ctx.col(cols[1]), ctx.col(cols[2])
        F, S, U2 = self.F, self.S, self.U2
        if m.get("vertical"):
            F, U2 = vec(0, 1, 0), vec(-self.S[2], 0, self.S[0])
        o = self.at(m.get("at", (0, 0, 0)), ground=m.get("ground"))
        r0, r1 = gen_vfx.pair(m.get("r", (0, 1)))
        base = dict(kind=kind, age=0, life=m.get("life", 20), o=o, ca=ca, cb=cb if cb is not None else 0xFFFFFF,
                    cc=cc, alpha=m.get("alpha", 1.0), w=m.get("w", 0.3) * s, glow=not m.get("blend"))
        if kind == "ring":
            n = F if m.get("normal") else vec(0, 1, 0)
            base.update(n=n, r0=r0 * s, r1=r1 * s, ease=m.get("ease", "OUT_CUBIC"))
        elif kind == "beam":
            ln = m["len"] * s if m.get("len") else self.beam_len()
            base.update(end=o + F * ln, grow=max(1, m.get("grow", 2)))
        elif kind == "arc":
            roll = math.radians(m.get("roll", (0, 0))[0])
            pv = S * math.cos(roll) + U2 * math.sin(roll)
            span = math.radians(m.get("span", 150))
            start = math.pi / 2 - span / 2
            u = -pv * math.cos(start) + F * math.sin(start)
            v = pv * math.sin(start) + F * math.cos(start)
            base.update(u=u, v=v, radius=r1 * s, span=span, sweep=max(1, m.get("sweep", 4)))
            base["life"] = max(base["sweep"] + 1, base["life"])
        elif kind == "decal":
            if o[1] > 3.5:
                return
            o = o.copy()
            o[1] = 0.015
            base.update(o=o, size=r1 * s, rot=self.r.random() * 2 * math.pi, decal=m.get("decal", "scorch"))
        elif kind == "lash":
            ln = m["len"] * s if m.get("len") else self.beam_len()
            phase = self.r.random() * 2 * math.pi
            pts = []
            for i in range(36):
                f = i / 35
                wave = math.sin(f * 9 + phase) * 0.35 * s * math.sin(f * math.pi) * r1
                lift = math.sin(f * 4 + phase * 0.5) * 0.2 * s * math.sin(f * math.pi) * r1
                pts.append(o + F * ln * f + S * wave + U2 * lift)
            base.update(pts=pts, reveal=m.get("reveal", 3))
        elif kind == "ribbon":
            if self.ribbon is not None:
                return
            base.update(pts=[(o.copy(), self.clock)], plife=m.get("points", 6))
            base["life"] = 10 ** 6
            self.ribbon = base
        elif kind == "flash":
            self.flash.append(dict(age=0, life=m.get("life", 6), c=ca, a=m.get("alpha", 0.5)))
            return
        elif kind == "press":
            self.press.append(dict(age=0, life=m.get("life", 10), lvl=max(1, int(m.get("w", 1)))))
            return
        self.meshes.append(base)

    # ---------------------------------------------------------------- particle motion (BleachParticle.tick)
    def tick(self, moving):
        self.clock += 1
        for p in self.parts:
            p.old = p.pos.copy()
        keep = []
        for p in self.parts:
            p.age += 1
            if p.age <= p.life:
                keep.append(p)
        self.parts = keep
        for p in self.parts:
            self.move(p)
        for m in self.meshes:
            m["age"] += 1
        self.meshes = [m for m in self.meshes if m["age"] < m["life"]]
        for f in self.flash:
            f["age"] += 1
        self.flash = [f for f in self.flash if f["age"] < f["life"]]
        for f in self.press:
            f["age"] += 1
        self.press = [f for f in self.press if f["age"] < f["life"]]
        rb = self.ribbon
        if rb is not None:
            rb["pts"] = [(q, t) for q, t in rb["pts"] if self.clock - t <= rb["plife"]]

    def move(self, p):
        if p.orbit:
            p.oang += p.orbit_spd
            p.orad = max(0.0, p.orad + p.orv)
            y = p.pos[1] + p.orise + (math.sin(p.age * 0.5 + p.phase) * p.curl * 0.02 if p.curl else 0)
            p.pos = vec(p.oc[0] + math.cos(p.oang) * p.orad, y, p.oc[2] + math.sin(p.oang) * p.orad)
        else:
            if p.attract:
                p.vel = p.vel + (p.oc - p.pos) * p.ak
            p.vel[1] -= p.grav
            if p.curl:
                p.vel[1] += p.curl * 0.006
                w = p.age * 0.33 + p.phase
                p.vel[0] += math.sin(w) * p.curl * 0.004
                p.vel[2] += math.cos(w * 0.8) * p.curl * 0.004
            p.pos = p.pos + p.vel
            if p.pos[1] < 0:
                p.pos[1] = 0
                p.vel[1] = 0
                p.vel[0] *= 0.6
                p.vel[2] *= 0.6
            p.vel = p.vel * p.drag
        p.roll += p.spin

    def feed(self):
        rb = self.ribbon
        if rb is not None:
            rb["pts"].append((self.origin.copy(), self.clock))
            rb["pts"] = rb["pts"][-40:]


# ------------------------------------------------------------------------------------------------ drawing


def draw_particle(cv, cam, p, partial=0.0):
    pr = cam.project(p.pos)
    if pr is None:
        return
    x, y, z = pr
    t = min(1.0, max(0.0, p.age / max(1, p.life)))
    a = p.alpha
    if p.fin > 0 and t < p.fin:
        a *= EASE["SMOOTH"](t / p.fin)
    if p.fout > 0 and t > 1 - p.fout:
        a *= EASE["SMOOTH"]((1 - t) / p.fout)
    if a <= 0.01:
        return
    size = p.s0 + (p.s1 - p.s0) * ease(p.ease, t)
    px = 2 * size * cam.ppb(z)
    if px < 1.0:
        return
    if p.fmode == "age":
        frame = min(p.frames - 1, int(p.age * (p.frames - 1) / max(1, p.life) + 0.5))
    elif p.fmode == "loop":
        frame = (p.age // max(1, p.fticks)) % p.frames
    elif p.fmode == "open":
        frame = min(p.frames - 1, p.age * p.frames // max(1, p.fticks))
    else:
        frame = min(p.fidx, p.frames - 1)
    img = sprite(p.spr, frame)
    sx, sy = px, px
    rot = math.degrees(p.roll)
    if p.facing in ("vel", "dir"):
        d = p.pos - p.old if p.facing == "vel" else p.dir
        q = cam.project(p.pos + d * (1.0 if p.facing == "vel" else 0.5))
        if q is not None and (abs(q[0] - x) + abs(q[1] - y)) > 1e-3:
            rot += math.degrees(math.atan2(-(q[0] - x), -(q[1] - y)))
    elif p.facing == "flat":
        sy = px * 0.42
    elif p.facing == "body":
        draw_body_quad(cv, cam, p, img, size, rot, t, a)
        return
    elif p.facing == "plane":
        fwd = p.dir
        sx = px * max(0.25, abs(float(np.dot(np.cross(fwd, [0, 1, 0]), cam.right))))
    w, h = max(1, int(sx)), max(1, int(sy))
    im = img.resize((w, h), Image.BILINEAR)
    if p.flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if abs(rot) > 0.5:
        im = im.rotate(rot, resample=Image.BILINEAR, expand=True)
    arr = np.asarray(im, np.float32) / 255.0
    c0 = rgb(p.c0 if p.c0 is not None else 0xFFFFFF)
    c1 = rgb(p.c1 if p.c1 is not None else 0xFFFFFF)
    tint = c0 + (c1 - c0) * t
    tile = arr.copy()
    tile[..., :3] *= tint
    tile[..., 3] *= a
    if p.glow:
        cv.glow(x - tile.shape[1] / 2, y - tile.shape[0] / 2, tile)
    else:
        cv.blend(x - tile.shape[1] / 2, y - tile.shape[0] / 2, tile)


def _homography(src, dst):
    """Coefficients for PIL's PERSPECTIVE transform mapping output points `src` to input points `dst` (4 each)."""
    m, b = [], []
    for (x, y), (u, v) in zip(src, dst):
        m.append([x, y, 1, 0, 0, 0, -u * x, -u * y])
        m.append([0, 0, 0, x, y, 1, -v * x, -v * y])
        b += [u, v]
    return np.linalg.solve(np.array(m, np.float64), np.array(b, np.float64)).tolist()


def draw_body_quad(cv, cam, p, img, size, roll, t, a):
    """A FACE_BODY quad as the game builds it (BleachParticle.extract): rotationY(-(bodyYaw + yaw)) then rotateZ(roll),
    with the preview body facing +Z (yaw 0). Local +X of the quad is then the body's left; u0 is at local -X."""
    phi = -math.radians(p.byaw)
    ax = vec(math.cos(phi), 0, -math.sin(phi))
    ay = vec(0, 1, 0)
    r = math.radians(roll)
    corners = []
    for lx, ly in ((-1, 1), (1, 1), (1, -1), (-1, -1)):          # u0v0, u1v0, u1v1, u0v1
        rx, ry = lx * math.cos(r) - ly * math.sin(r), lx * math.sin(r) + ly * math.cos(r)
        q = cam.project(p.pos + (ax * rx + ay * ry) * size)
        if q is None:
            return
        corners.append((q[0], q[1]))
    xs, ys = [c[0] for c in corners], [c[1] for c in corners]
    x0, y0 = math.floor(min(xs)), math.floor(min(ys))
    w, h = math.ceil(max(xs)) - x0 + 1, math.ceil(max(ys)) - y0 + 1
    if w < 2 or h < 2 or w * h > 4 * (W * SS) ** 2:
        return
    src = img.transpose(Image.FLIP_LEFT_RIGHT) if p.flip else img
    sw, sh = src.size
    try:
        coeffs = _homography([(cx - x0, cy - y0) for cx, cy in corners], [(0, 0), (sw, 0), (sw, sh), (0, sh)])
    except np.linalg.LinAlgError:
        return                                                    # edge-on
    im = src.transform((w, h), Image.PERSPECTIVE, coeffs, resample=Image.BILINEAR)
    tile = np.asarray(im, np.float32) / 255.0
    c0 = rgb(p.c0 if p.c0 is not None else 0xFFFFFF)
    c1 = rgb(p.c1 if p.c1 is not None else 0xFFFFFF)
    tile = tile.copy()
    tile[..., :3] *= c0 + (c1 - c0) * t
    tile[..., 3] *= a
    (cv.glow if p.glow else cv.blend)(x0, y0, tile)


def poly_bbox(pts):
    xs = [q[0] for q in pts]
    ys = [q[1] for q in pts]
    return min(xs), min(ys), max(xs), max(ys)


def strip_poly(cam, centre, widths, side_fn):
    """Screen polygon of a strip through 3D points with per-point half widths, sides from side_fn(i)."""
    left, right = [], []
    for i, (c, w) in enumerate(zip(centre, widths)):
        sd = side_fn(i)
        a = cam.project(c + sd * w)
        b = cam.project(c - sd * w)
        if a is None or b is None:
            continue
        left.append(a[:2])
        right.append(b[:2])
    return left + right[::-1]


def camera_side(cam, pts, i):
    a = pts[max(0, i - 1)]
    b = pts[min(len(pts) - 1, i + 1)]
    t = b - a
    n = np.linalg.norm(t)
    if n < 1e-6:
        return cam.right
    t /= n
    view = pts[i] - cam.pos
    sd = np.cross(t, view)
    ln = np.linalg.norm(sd)
    return sd / ln if ln > 1e-6 else cam.right


def fill(cv, poly, color, alpha, glow, blur=1.5):
    if len(poly) < 3 or color is None:
        return
    cv.shape(lambda d, dx, dy: d.polygon([(q[0] + dx, q[1] + dy) for q in poly], fill=255), poly_bbox(poly), color,
             alpha, glow, blur)


def draw_strip(cv, cam, pts, widths, layers, side=None):
    """layers: (width multiplier, colour, alpha, glow)."""
    if len(pts) < 2:
        return
    for mul, col, a, glow in layers:
        if col is None or a <= 0:
            continue
        sidefn = (lambda i: side) if side is not None else (lambda i: camera_side(cam, pts, i))
        poly = strip_poly(cam, pts, [w * mul for w in widths], sidefn)
        fill(cv, poly, col, a, glow, blur=2.0 if glow else 1.2)


def catmull(pts, sub=4):
    if len(pts) < 3:
        return pts
    out = []
    for i in range(len(pts) - 1):
        p0 = pts[max(0, i - 1)]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[min(len(pts) - 1, i + 2)]
        for j in range(sub):
            t = j / sub
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(pts[-1])
    return out


_DECALS = {}


def decal_img(kind):
    if kind not in _DECALS:
        sheet = Image.open(os.path.join(TEX, "mesh", "vfx_sheet.png")).convert("RGBA")
        i = ("scorch", "frost", "crack", "sigil").index(kind)
        _DECALS[kind] = sheet.crop((i * 64, 160, i * 64 + 64, 224))
    return _DECALS[kind]


def draw_mesh(cv, cam, m, clock):
    kind, age, life = m["kind"], m["age"], m["life"]
    t = age / max(1, life)
    fade = 1 - EASE["SMOOTH"](max(0.0, (t - 0.55) / 0.45))
    if kind == "ring":
        r = m["r0"] + (m["r1"] - m["r0"]) * ease(m["ease"], t)
        n = m["n"]
        e1 = np.cross(n, [0, 0, 1] if abs(n[1]) > 0.9 else [0, 1, 0])
        e1 /= np.linalg.norm(e1)
        e2 = np.cross(n, e1)
        a = m["alpha"] * (1 - t) ** 0.8
        w = m["w"] * (1 - 0.4 * t)

        def band(r_in, r_out):
            outer, inner = [], []
            for i in range(41):
                th = 2 * math.pi * i / 40
                d = e1 * math.cos(th) + e2 * math.sin(th)
                po = cam.project(m["o"] + d * r_out)
                pi_ = cam.project(m["o"] + d * max(0.0, r_in))
                if po is None or pi_ is None:
                    return None
                outer.append(po[:2])
                inner.append(pi_[:2])
            return outer, inner

        def fill_band(b, col, alpha, glow):
            if b is None or col is None:
                return
            outer, inner = b
            cv.shape(lambda d, dx, dy: (d.polygon([(q[0] + dx, q[1] + dy) for q in outer], fill=255),
                                        d.polygon([(q[0] + dx, q[1] + dy) for q in inner], fill=0)),
                     poly_bbox(outer), col, alpha, glow, blur=2.0)

        fill_band(band(r - w, r - w * 0.3), m["cc"], a * 0.6, False)
        fill_band(band(r - w * 0.35, r + w * 0.15), m["ca"], a, m["glow"])
        fill_band(band(r - w * 0.12, r + w * 0.05), 0xFFFFFF, a * 0.5, m["glow"])
    elif kind == "beam":
        g = min(1.0, age / m["grow"])
        wmul = ease("OUT_BACK", g) * (1 - EASE["SMOOTH"](max(0.0, (t - 0.7) / 0.3)))
        wmul *= 1 + 0.08 * math.sin(age * 1.7)
        a = m["alpha"]
        n = 12
        pts = [m["o"] + (m["end"] - m["o"]) * (i / n) for i in range(n + 1)]
        taper = [m["w"] * wmul * min(1.0, (n - i) / 2.0 + 0.25) for i in range(n + 1)]
        draw_strip(cv, cam, pts, taper, [(1.45, m["cc"], a * 0.6, False), (2.4, m["ca"], a * 0.3, m["glow"]),
                                         (1.0, m["ca"], a * 0.9, m["glow"]), (0.42, m["cb"], a, m["glow"])])
    elif kind == "arc":
        head = m["span"] * ease("OUT_QUART", min(1.0, age / m["sweep"]))
        tail = 0.0
        if age > m["sweep"]:
            tail = m["span"] * ease("IN_CUBIC", (age - m["sweep"]) / max(1, life - m["sweep"]))
        if head - tail < 1e-3:
            return
        pts, ws = [], []
        for i in range(25):
            th = tail + (head - tail) * i / 24
            pts.append(m["o"] + (m["u"] * math.cos(th) + m["v"] * math.sin(th)) * m["radius"])
            f = i / 24
            ws.append(m["w"] * 0.5 * min(1.0, f * 3) * (0.35 + 0.65 * f))
        a = m["alpha"] * fade
        draw_strip(cv, cam, pts, ws, [(1.45, m["cc"], a * 0.7, False), (1.0, m["ca"], a * 0.95, m["glow"]),
                                      (0.38, m["cb"], a, m["glow"])])
    elif kind == "decal":
        a = m["alpha"] * (1 - EASE["SMOOTH"](max(0.0, (t - 0.6) / 0.4))) * min(1.0, age / 2 + 0.3)
        pr = cam.project(m["o"])
        if pr is None:
            return
        size = m["size"] * cam.ppb(pr[2]) * 2
        corners = [cam.project(m["o"] + vec(dx, 0, dz) * m["size"]) for dx, dz in ((-1, 0), (1, 0), (0, -1), (0, 1))]
        if any(c is None for c in corners):
            return
        wpx = max(2, int(abs(corners[1][0] - corners[0][0])))
        hpx = max(2, int(abs(corners[3][1] - corners[2][1]) + 1))
        wpx = max(wpx, int(size * 0.6))
        im = decal_img(m["decal"]).rotate(math.degrees(m["rot"]), resample=Image.BILINEAR).resize((wpx, hpx), Image.BILINEAR)
        arr = np.asarray(im, np.float32) / 255.0
        arr[..., :3] *= rgb(m["ca"] if m["ca"] is not None else 0xFFFFFF)
        arr[..., 3] *= a
        (cv.glow if m["glow"] else cv.blend)(pr[0] - wpx / 2, pr[1] - hpx / 2, arr)
    elif kind == "lash":
        shown = max(2, int(len(m["pts"]) * min(1.0, (age + 1) / max(1, m["reveal"]))))
        pts = m["pts"][:shown]
        ws = [m["w"] * min(1.0, (shown - i) / 4.0) for i in range(shown)]
        a = m["alpha"] * fade
        draw_strip(cv, cam, pts, ws, [(1.45, m["cc"], a * 0.7, False), (1.0, m["ca"], a, m["glow"]),
                                      (0.38, m["cb"], a, m["glow"])])


def draw_ribbon(cv, cam, rb, clock):
    pts = [q for q, _ in rb["pts"]]
    if len(pts) < 2:
        return
    sm = catmull(pts)
    n = len(sm)
    ws = [rb["w"] * (i / (n - 1)) ** 0.8 for i in range(n)]
    a = rb["alpha"]
    side = None
    draw_strip(cv, cam, sm, ws, [(1.45, rb["cc"], a * 0.6, False), (1.0, rb["ca"], a * 0.9, rb["glow"]),
                                 (0.38, rb["cb"], a, rb["glow"])], side)


def ground_grid(cv, cam, extent):
    n = int(extent) + 2
    for i in range(-n, n + 1, max(1, n // 6)):
        for a, b in (((i, 0, -n), (i, 0, n)), ((-n, 0, i), (n, 0, i))):
            pa, pb = cam.project(vec(*a)), cam.project(vec(*b))
            if pa is None or pb is None:
                continue
            poly = [pa[:2], pb[:2]]
            cv.shape(lambda d, dx, dy: d.line([(q[0] + dx, q[1] + dy) for q in poly], fill=255, width=SS),
                     poly_bbox(poly), 0x8090A0, 0.12, False, blur=0)
    # a standing figure for scale (2 blocks tall)
    base, top = cam.project(vec(0, 0, 0)), cam.project(vec(0, 1.8, 0))
    if base and top:
        w = 0.3 * cam.ppb(base[2])
        poly = [(base[0] - w, base[1]), (base[0] + w, base[1]), (top[0] + w * 0.8, top[1]), (top[0] - w * 0.8, top[1])]
        fill(cv, poly, 0x2A2C33, 0.85, False, blur=1)


def extent_of(eff, setup):
    s = setup.get("scale", 1.0)
    ext = 2.5
    for layer in eff["layers"]:
        kw = layer[1] if layer[0] == "P" else layer[2]
        if layer[0] == "M":
            if "r" in kw:
                ext = max(ext, gen_vfx.pair(kw["r"])[1] * s * (0.8 if layer[1] in ("ring", "decal") else 1))
            if "len" in kw:
                ext = max(ext, kw["len"] * s * 0.55)
        else:
            if "shape" in kw:
                ext = max(ext, kw["shape"][2] * s)
    d = setup.get("dir")
    if d:
        ext = max(ext, float(np.linalg.norm(d)) * 0.6)
    return min(ext, 22)


def render(eff, palette, frames, setup, name):
    sim = Sim(eff, palette, frames, setup, seed=sum(map(ord, name)))
    length = eff["length"]
    loop = eff["loop"]
    tail = 0 if loop else min(24, max(6, length // 2))
    total = (2 * length if loop else length + tail)
    first = length if loop else 0
    snaps = sorted(set(int(first + (total - 1 - first) * i / (FRAMES - 1)) for i in range(FRAMES)))
    ext = extent_of(eff, setup)
    target = sim.origin + vec(0, 1.0, 0) + (sim.F * min(ext, sim.beam_len()) * 0.4 if setup.get("dir") else 0)
    cam = Camera(target, ext * 1.7 + 4)
    images = []
    busiest, best = -1, None
    for tick in range(total):
        age = tick % length if loop else tick
        if tick > 0 and eff["moving"] and sim.has_dir():
            sim.origin = sim.origin + sim.F * min(max(sim.dirlen, 0.4), 3) * sim.scale
        if tick < (2 * length if loop else length):
            if loop and age == 0:
                sim.spawned = 0
                sim.cycle = tick // length
            sim.step(age)
            sim.feed()
        if tick in snaps:
            cv = Canvas()
            ground_grid(cv, cam, ext)
            for m in sorted(sim.meshes, key=lambda m: m["kind"] != "decal"):
                draw_mesh(cv, cam, m, sim.clock)
            if sim.ribbon is not None:
                draw_ribbon(cv, cam, sim.ribbon, sim.clock)
            order = sorted(sim.parts, key=lambda p: -(cam.project(p.pos) or (0, 0, 0))[2])
            for p in order:
                draw_particle(cv, cam, p)
            for f in sim.flash:
                cv.screen(f["c"] if f["c"] is not None else 0xFFFFFF, f["a"] * (1 - f["age"] / f["life"]) * 0.85)
            for f in sim.press:
                cv.vignette(0.35 * f["lvl"] / 3 * (1 - f["age"] / f["life"]))
            im = cv.final()
            images.append((tick, im, len(sim.parts)))
            score = len(sim.parts) + 20 * len(sim.meshes)
            if score > busiest:
                busiest, best = score, im
        sim.tick(eff["moving"])
    return images, best


def label(im, text, xy, fill=(230, 230, 230)):
    d = ImageDraw.Draw(im)
    d.text(xy, text, fill=fill, font=ImageFont.load_default())


def main(only):
    effects, palette, frames, kinds = gen_vfx.load()
    os.makedirs(OUT, exist_ok=True)
    jobs = []
    by = {e["kind"]: e for e in effects}
    for e in effects:
        if only and e["kind"] not in only:
            continue
        jobs.append((e, SETUP.get(e["kind"]) or {}, e["kind"]))
    for base, name, setup in EXTRA:
        if not only or base in only or name in only:
            jobs.append((by[base], setup, name))
    sheet_items = []
    for e, setup, name in jobs:
        images, best = render(e, palette, frames, setup, name)
        strip = Image.new("RGB", (W * len(images), H + 16), (16, 16, 20))
        for i, (tick, im, n) in enumerate(images):
            strip.paste(im, (i * W, 16))
            label(strip, "t=%d  p=%d" % (tick, n), (i * W + 4, 2))
        label(strip, name, (W * len(images) - 8 * len(name) - 4, 2), (255, 220, 140))
        strip.save(os.path.join(OUT, name + ".png"))
        sheet_items.append((name, best))
        print("rendered", name)
    if not only:
        cols = 8
        rows = (len(sheet_items) + cols - 1) // cols
        tw = 192
        sheet = Image.new("RGB", (cols * tw, rows * (tw + 14)), (12, 12, 16))
        for i, (name, im) in enumerate(sheet_items):
            x, y = (i % cols) * tw, (i // cols) * (tw + 14)
            sheet.paste(im.resize((tw, tw), Image.LANCZOS), (x, y + 14))
            label(sheet, name[:30], (x + 2, y + 1))
        sheet.save(os.path.join(OUT, "contact_sheet.png"))
        print("contact sheet:", len(sheet_items), "effects")


if __name__ == "__main__":
    main(set(sys.argv[1:]))
