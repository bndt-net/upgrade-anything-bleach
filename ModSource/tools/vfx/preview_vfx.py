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
FAR_VIEW = 40               # blocks: the far-view frame of each release (beyond SECONDARY_DISTANCE, so no sec layers)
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
    # pass 4
    "REL_TENSA_ZANGETSU": dict(light=True), "REL_ZANKA": dict(light=True),
    "GETSUGA_BLACK_IMPACT": dict(at=(0, 1.2, 0), light=True),
    "GETSUGA_BLACK_TRAIL": dict(dir=(0, 0, 1.2), at=(0, 1.9, -6), scale=1.25, light=True),
    "RYUSENKA_TRAIL": dict(dir=(0, 0, 1.6), at=(0, 1.2, -7)),
    "HIKOTSU_TRAIL": dict(dir=(0, 0, 1.2), at=(0, 1.4, -6), scale=1.3),
    "NAKE_TRAIL": dict(dir=(0, 0, 1.2), at=(0, 1.4, -6)),
    "FLASH_STING": dict(dir=(0, 0, 6), at=(0, 1.0, 0)),
    "KAMISHINI_EXTEND": dict(dir=(0, 0, 24), at=(0, 1.2, 0)),
    "RAIKOBEN_LAUNCH": dict(dir=(0, 0, 1), at=(0, 1.4, 0)),
    "FREEZE_ENCASE": dict(at=(0, 1.0, 0)),
    "HIKOTSU_IMPACT": dict(at=(0, 1.0, 0)), "FLAME_IMPACT": dict(at=(0, 0.9, 0), dir=(0, 0, 1)),
    "RAIKOBEN_EXPLOSION": dict(at=(0, 1.0, 0)),
    "TERRAIN_DEBRIS": dict(at=(0, 0.1, 0), color=0x7A7A7A), "TERRAIN_SCORCH": dict(at=(0, 0.1, 0)),
    "TERRAIN_FROST": dict(at=(0, 0.1, 0)), "TERRAIN_CUT": dict(at=(0, 0.1, 0), dir=(0, 0, 1), scale=1.5),
    "TERRAIN_DUST": dict(at=(0, 0.1, 0), color=0xB8AE9F, scale=1.5),
    "ICE_ERUPTION": dict(at=(0, 0.05, 0)), "ICE_SHATTER": dict(at=(0, 0.5, 0)), "FROST_SPREAD": dict(at=(0, 0.05, 0)),
    "SCORCH_EMBERS": dict(at=(0, 0.05, 0)), "PETAL_SETTLE": dict(at=(0, 0.05, 0)),
    # empowered hits: at a target's chest, at a mid-level strike scale (the role is the game's direction length; the
    # previewer picks the variant by name, so the direction here is a unit one)
    "EMPOWERED_HIT": dict(at=(0, 1.1, 0), dir=(0, 0, 1), scale=0.7, color=0x9FE6FF,
                          snaps=[0, 1, 2, 3, 4, 5, 6, 8]),
    "EMPOWERED_HIT_MASKED": dict(at=(0, 1.1, 0), dir=(0, 0, 1), scale=0.7, color=0xFF2A2A, light=True,
                                 snaps=[0, 1, 2, 3, 4, 5, 6, 8]),
    "EMPOWERED_HIT_QUINCY": dict(at=(0, 1.1, 0), dir=(0, 0, 1), scale=0.7, color=0xBFE8FF,
                                 snaps=[0, 1, 2, 3, 4, 5, 6, 8]),
    "EMPOWERED_HIT_BRINGER": dict(at=(0, 1.1, 0), dir=(0, 0, 1), scale=0.7, color=0x4CFF7A,
                                  snaps=[0, 1, 2, 3, 4, 5, 6, 8]),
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

    def dark(self):
        """Mirrors VfxGraph.dark: the tint is drawn as dark energy."""
        c = self.c
        r, g, b = (c >> 16) & 255, (c >> 8) & 255, c & 255
        return r + g + b < 90 or max(r, g, b) < 72

    def col(self, code):
        """Mirrors VfxGraph.resolve; returns an int colour or None."""
        if code == "NONE" or code is None:
            return None
        c = self.c
        r, g, b = (c >> 16) & 255, (c >> 8) & 255, c & 255
        dark = r + g + b < 90
        edge = self.pal["DARK_EDGE"]
        if not dark and max(r, g, b) < 72:
            # pass 8: a deep colour (black-green) is dark energy with an edge in its own hue at full strength
            dark = True
            k = 230.0 / max(1, r, g, b)
            edge = (min(255, int(r * k)) << 16) | (min(255, int(g * k)) << 8) | min(255, int(b * k))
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
    light = False       # a daylight backdrop, for black energy (set per effect with SETUP light=True)

    def __init__(self):
        n = W * SS
        g = np.linspace(0, 1, n, dtype=np.float32)[:, None, None]
        top, bot = (BG_TOP * 3.6, BG_BOT * 2.4) if Canvas.light else (BG_TOP, BG_BOT)
        self.img = np.broadcast_to(top * (1 - g) + bot * g, (n, n, 3)).astype(np.float32).copy()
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


# ------------------------------------------------------------------------------------------------ pass 7: field + wind
# The field emitter and the shared wind, as VfxField.java does them (same formulas; constants read from VfxTune).

def _tune_floats():
    import re
    src = open(gen_vfx.TUNE, encoding="utf-8").read()
    return {m.group(1): float(m.group(2)) for m in
            re.finditer(r"public static final float (\w+) = (-?[\d.]+)f;", src)}


TUNEF = _tune_floats()
FIELD_WEIGHT = (1.0, 0.75, 0.55, 0.4, 0.3)
FIELD_SPREAD = (1.2, 0.8, 1.0, 0.6, 0.9)


def wind_at(t):
    """(push x, lift, push z, heading x, heading z, gust) at tick t (VfxField.wind)."""
    angle = TUNEF["WIND_BASE"] + 0.9 * math.sin(t * 0.0045) + 0.5 * math.sin(t * 0.0113 + 1.3)
    gust = 0.55 + 0.3 * math.sin(t * 0.031) + 0.15 * math.sin(t * 0.077 + 2.1)
    dx, dz = math.cos(angle), math.sin(angle)
    lift = TUNEF["WIND_LIFT"] * gust * max(0.0, math.sin(t * 0.043 + 0.7))
    return dx * gust, lift, dz * gust, dx, dz, gust


def field_anchor(sim):
    """VfxField.anchor: the anchor chases the wielder (the origin) with a lag."""
    if getattr(sim, "field_tick", -1) == sim.wclock:
        return
    o = sim.origin
    if getattr(sim, "field_tick", -1) < 0:
        sim.field_seed = sim.r.randrange(4000)
        sim.anchor = [o[0], o[2]]
    else:
        dx, dz = o[0] - sim.anchor[0], o[2] - sim.anchor[1]
        if dx * dx + dz * dz > TUNEF["FIELD_SNAP"] ** 2:
            sim.anchor = [o[0], o[2]]
        else:
            sim.anchor[0] += dx * TUNEF["FIELD_LAG"]
            sim.anchor[1] += dz * TUNEF["FIELD_LAG"]
    sim.field_tick = sim.wclock


def field_sample(sim, spread, radius, st0, st1):
    """VfxField.sample: world (x, z) of one particle of a field, or None (kept clear in first person)."""
    field_anchor(sim)
    r_ = sim.r
    t = sim.wclock + sim.field_seed
    _, _, _, dx, dz, gust = wind_at(sim.wclock)
    if r_.random() < TUNEF["FIELD_LOOSE"]:
        a, rr = r_.random() * 2 * math.pi, radius * math.sqrt(r_.random())
        x, z = math.cos(a) * rr, math.sin(a) * rr
    else:
        w = [FIELD_WEIGHT[j] * (0.55 + 0.45 * math.sin(t * 0.02 + j * 1.9)) for j in range(5)]
        pick = r_.random() * sum(w)
        j = 0
        while j < 4:
            pick -= w[j]
            if pick < 0:
                break
            j += 1
        ph = j * 2.399
        ox = 0.62 * math.sin(t * (0.011 + 0.004 * j) + ph) + 0.28 * math.sin(t * (0.027 + 0.003 * j) + 1.7 * ph)
        oz = 0.62 * math.cos(t * (0.009 + 0.005 * j) + 1.3 * ph) + 0.28 * math.sin(t * (0.023 + 0.002 * j) + 0.6 * ph)
        ox += dx * gust * TUNEF["FIELD_SKEW"]
        oz += dz * gust * TUNEF["FIELD_SKEW"]
        sp = spread * FIELD_SPREAD[j]
        d = st0 + r_.random() * (st1 - st0)

        def tri():
            return (r_.random() + r_.random() + r_.random() - 1.5) / 1.5
        x = ox * radius + tri() * sp + dx * d
        z = oz * radius + tri() * sp + dz * d
    px, pz = sim.anchor[0] + x, sim.anchor[1] + z
    if getattr(sim, "first_person", False):
        hx, hz = px - sim.origin[0], pz - sim.origin[2]
        if hx * hx + hz * hz < TUNEF["FIELD_CLEAR_FP"] ** 2:
            return None
    return px, pz


class Particle:
    __slots__ = ("wind", "pos", "old", "vel", "life", "age", "spr", "frames", "fmode", "fidx", "fticks", "s0", "s1", "ease",
                 "c0", "c1", "alpha", "fin", "fout", "glow", "drag", "grav", "curl", "phase", "attract", "ak",
                 "orbit", "orbit_spd", "oc", "orad", "orv", "oang", "orise", "roll", "spin", "facing", "dir", "flip", "byaw",
                 "aoff")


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
        if eff.get("flat") and math.hypot(d[0], d[2]) > 1e-4:
            ln = float(np.linalg.norm(d))
            d = vec(d[0], 0, d[2])
            d = d / np.linalg.norm(d) * ln
        self.dirlen = float(np.linalg.norm(d))
        self.F = d / self.dirlen if self.dirlen > 1e-4 else vec(0, 0, 1)
        h = math.hypot(self.F[0], self.F[2])
        self.S = vec(-self.F[2] / h, 0, self.F[0] / h) if h > 1e-4 else vec(1, 0, 0)
        self.U2 = np.cross(self.S, self.F)
        self.origin = vec(*setup.get("at", (0, 0, 0)))
        self.start = self.origin.copy()
        self.parts = []
        self.meshes = []
        self.ribbon = None
        self.acc = {}
        self.spawned = 0
        self.budget = palette["BUDGET_" + eff["budget"]]
        self.flash = []
        self.press = []
        self.secondary = True   # false beyond VfxTune.SECONDARY_DISTANCE: layers marked sec are not played
        self.screens = []   # screen treatments running (VfxScreen)
        self.sounds = []    # (tick, id) of every sound beat, for the strip's caption
        self.peak_parts = 0
        self.peak_quads = 0
        self.clock = 0
        self.cycle = 0      # restarts of a looping effect (VfxInstance.cycle): "once" layers play in cycle 0 only
        self.wclock = setup.get("wind_t0", 0)     # VfxField.clock: the shared wind's time
        self.first_person = bool(setup.get("first_person"))
        self.density = setup.get("density", 1.0)  # VfxInstance.density (rate layers only)

    def has_dir(self):
        return self.dirlen > 1e-4

    def travel_to(self, age):
        """Pass 8 (VfxGraph.Effect.travelAt): a travelling origin, along the whole reach and back."""
        tr = self.e.get("travel")
        if not tr or not self.has_dir():
            return
        frm, out, back = tr
        t = age - frm
        if t <= 0:
            f = 0.0
        elif t < out:
            f = t / out
        elif back <= 0:
            f = 1.0
        elif t - out < back:
            f = 1.0 - (t - out) / back
        else:
            f = 0.0
        self.origin = self.start + self.F * min(self.dirlen, 64) * f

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
        self.age = age
        tone = "dark" if self.ctx.dark() else "bright"
        for layer in e["layers"]:
            if layer[0] == "M" and layer[2].get("t", 0) == age and not (layer[2].get("once") and self.cycle > 0):
                if layer[2].get("sec") and not self.secondary:
                    continue
                if layer[2].get("tone") not in (None, tone):
                    continue
                saved = self.turn(layer[2].get("turn", 0))
                self.mesh(layer[1], layer[2])
                self.F, self.S, self.U2 = saved
        for li, layer in enumerate(e["layers"]):
            if layer[0] != "P":
                continue
            p = layer[1]
            if p.get("sec") and not self.secondary:
                continue
            if p.get("tone") not in (None, tone):
                continue
            t0, t1 = p.get("t", (0, 1))
            every = p.get("every", 1)
            fp = self.first_person
            if age < t0 or age >= t1 or (age - t0) % every or (p.get("onlyFirst") and not fp)                     or ((p.get("noFirst") or p.get("nofirst")) and fp):
                continue
            if (p.get("once") and self.cycle > 0) or (p.get("later") and self.cycle == 0):
                continue
            if "rate" in p:
                a = self.acc.get(li, 0.0) + p["rate"] * every * self.density
                k = int(a)
                self.acc[li] = a - k
            else:
                n = p.get("n", 1)
                k = max(1, round(n))
                if n < 1 and self.r.random() >= n:
                    k = 0
            emission = (age - t0) // every
            saved = self.turn(p.get("turn", 0))
            for i in range(k):
                if self.spawned >= self.budget:
                    self.F, self.S, self.U2 = saved
                    return
                if self.emit(p, i, k, emission) is not False:
                    self.spawned += 1
            self.F, self.S, self.U2 = saved

    def turn(self, deg):
        """Pass 8 (VfxGraph.turn): the frame turned about the world up toward S; returns the frame to restore."""
        saved = (self.F, self.S, self.U2)
        if deg:
            a = math.radians(deg)
            c, sn = math.cos(a), math.sin(a)
            F = vec(self.F[0] * c - self.F[2] * sn, self.F[1], self.F[0] * sn + self.F[2] * c)
            h = math.hypot(F[0], F[2])
            S = vec(-F[2] / h, 0, F[0] / h) if h > 1e-4 else self.S
            self.F, self.S, self.U2 = F, S, np.cross(S, F)
        return saved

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
            if l1 < 0:
                d = ((-l0 + (l0 - l1) * f) if l0 < 0 else f * -l1) * self.beam_len()
            else:
                d = (l0 + (l1 - l0) * f) * s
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
        elif kind == "field":
            smp = field_sample(self, r0 * s, r1 * s, gen_vfx.pair(p.get("l", (0, 0)))[0] * s,
                               gen_vfx.pair(p.get("l", (0, 0)))[1] * s)
            if smp is None:
                return False
            hy = rng_range(r_, p.get("h", (0, 0))) * s
            q = vec(smp[0] - c[0], hy + (0.06 - c[1] if p.get("ground") else 0), smp[1] - c[2])
            hx, hz = smp[0] - self.origin[0], smp[1] - self.origin[2]
            hl = math.hypot(hx, hz)
            rv = vec(hx / hl, 0, hz / hl) if hl > 1e-3 else vec(1, 0, 0)
            tng = vec(-rv[2], 0, rv[0])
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
        pt.aoff = r_.randrange(pt.frames * pt.fticks) if p.get("phase") else 0
        size = p.get("size", (0.2, 0.2, "LINEAR"))
        ss = 1 if p.get("ns") else s
        pt.s0, pt.s1, pt.ease = size[0] * ss, size[1] * ss, size[2] if len(size) > 2 else "LINEAR"
        if p.get("swell"):
            # a charge's orb: sized by how far the wind-up has run, held for its short life (VfxGraph.emit)
            ch = self.e.get("charge") or 0
            f = min(1.0, getattr(self, "age", 0) / ch) if ch else 1.0
            sz = pt.s0 + (pt.s1 - pt.s0) * ease(pt.ease, f)
            pt.s0, pt.s1, pt.ease = sz, sz, "LINEAR"
        col = p.get("col", "WHITE")
        ca, cb = (col, col) if isinstance(col, str) else col
        pt.c0 = self.ctx.col(ca)
        pt.c1 = self.ctx.col(cb)
        pt.alpha, pt.fin, pt.fout = p.get("a", (1, 0.1, 0.4))
        pt.glow = bool(p.get("glow"))
        pt.drag = p.get("drag", 1.0)
        pt.grav = p.get("grav", 0) * s
        pt.curl = p.get("curl", 0)
        pt.wind = p.get("wind", 0)
        pt.phase = r_.random() * 2 * math.pi
        pt.attract = p.get("attract", 0) != 0
        pt.ak = p.get("attract", 0)
        pt.oc = self.at(p.get("at", (0, 0, 0)), p.get("face"), True) if p.get("home") else c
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
        o = self.at(m.get("at", (0, 0, 0)), end=m.get("end"), ground=m.get("ground"))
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
        elif kind == "blade":
            roll = math.radians(m.get("roll", (0, 0))[0])
            pv = S * math.cos(roll) + U2 * math.sin(roll)
            follow = bool(m.get("follow"))
            base.update(F=F, P=pv, N=np.cross(pv, F), r0=r0 * s, r1=r1 * s, span=math.radians(m.get("span", 150)),
                        sweep=m.get("sweep", 0), grow=max(1, m.get("grow", 1)), ease=m.get("ease", "OUT_CUBIC"),
                        pivot=bool(m.get("pivot")), follow=follow, at=m.get("at", (0, 0, 0)))
            base["life"] = 10 ** 6 if follow else max(2, base["life"])
            if follow and any(x["kind"] == "blade" and x.get("follow") and x["key"] is m for x in self.meshes):
                return
            base["key"] = m
        elif kind == "helix":
            ln = m.get("len", 2.0) * s
            a0 = math.radians(m.get("roll", (0, 0))[0])
            axis = F if m.get("normal") else vec(0, 1, 0)
            b = np.cross(self.S, axis) * -1.0 if m.get("normal") else vec(self.S[2], 0, -self.S[0])
            pts = []
            for i in range(36):
                f = i / 35
                ang = a0 + m.get("turns", 1.0) * 2 * math.pi * f
                rad = (r0 + (r1 - r0) * f) * s
                pts.append(o + axis * ln * f + self.S * math.cos(ang) * rad + b * math.sin(ang) * rad)
            base.update(kind="lash", pts=pts, reveal=m.get("reveal", 3), quads=3 * 35)
        elif kind == "dome":
            base.update(r0=r0 * s, r1=r1 * s, ease=m.get("ease", "OUT_CUBIC"), half=bool(m.get("ground")))
        elif kind == "screen":
            self.screens.append(dict(fx=m["fx"], age=0, life=m.get("life", 20), c=ca, a=m.get("alpha", 1.0)))
            return
        elif kind == "sound":
            self.sounds.append((self.clock, m["snd"][0]))
            return
        elif kind in ("shake", "fov", "big", "light"):
            return              # camera beats and the post shaders (big moments, pass-9 lights) are not drawn here
        elif kind == "flash":
            # the old full-screen flash is now the edge pulse (VfxScreen.flashNear)
            self.screens.append(dict(fx="pulse", age=0, life=m.get("life", 6) + 4, c=ca, a=m.get("alpha", 0.5) * 0.6))
            return
        elif kind == "press":
            self.press.append(dict(age=0, life=m.get("life", 10), lvl=max(1, int(m.get("w", 1)))))
            return
        self.meshes.append(base)

    # ---------------------------------------------------------------- particle motion (BleachParticle.tick)
    def tick(self, moving):
        self.clock += 1
        self.wclock += 1
        self.wnow = wind_at(self.wclock)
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
        self.peak_parts = max(self.peak_parts, len(self.parts))
        self.peak_quads = max(self.peak_quads, sum(mesh_quads(m) for m in self.meshes)
                              + (100 if self.ribbon is not None else 0))
        for m in self.meshes:
            m["age"] += 1
            if m.get("follow"):
                m["o"] = self.at(m["at"])
        self.meshes = [m for m in self.meshes if m["age"] < m["life"]]
        for f in self.screens:
            f["age"] += 1
        self.screens = [f for f in self.screens if f["age"] < f["life"]]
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
            if p.wind:
                wx, wy, wz = self.wnow[:3]
                p.vel = p.vel + vec(wx, wy, wz) * p.wind
            if p.curl:
                p.vel[1] += p.curl * 0.006
                w = p.age * 0.33 + p.phase
                p.vel[0] += math.sin(w) * p.curl * 0.004
                p.vel[2] += math.cos(w * 0.8) * p.curl * 0.004
            p.pos = p.pos + p.vel
            # particles have no physics in game; only falling pieces are stopped at the ground here so the strip
            # shows them landing. Everything else may start below ground (rising blades) and is cut off at y = 0.
            if p.pos[1] < 0 and p.grav > 0:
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
    if px < 1.0 or p.pos[1] + size < 0:
        return
    if p.fmode == "age":
        frame = min(p.frames - 1, int(p.age * (p.frames - 1) / max(1, p.life) + 0.5))
    elif p.fmode == "loop":
        frame = ((p.age + p.aoff) // max(1, p.fticks)) % p.frames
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
    if p.pos[1] - size < 0 and p.facing != "flat":
        # the ground hides what is below it
        g = cam.project(vec(p.pos[0], 0, p.pos[2]))
        if g is not None:
            cut = int(g[1] - (y - tile.shape[0] / 2))
            if cut < tile.shape[0]:
                tile[max(0, cut):, :, 3] = 0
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


def mesh_quads(m):
    """Quads the game draws for one live mesh (VfxMesh), for the cost table."""
    k = m["kind"]
    if k == "blade":
        return 140 if m["glow"] else 100          # 20 segments x (flat, core, two walls, rim flat, rim wall)
    if k == "dome":
        full = 180 * (2 if m["cc"] is not None else 1)
        return full // 2 if m["half"] else full
    return {"ring": 48, "beam": 24, "arc": 48, "decal": 1, "lash": 108, "ribbon": 100}.get(k, 0)


def draw_blade(cv, cam, m):
    age = m["age"]
    radius = m["r0"] + (m["r1"] - m["r0"]) * ease(m["ease"], age / m["grow"])
    life = m["life"]
    fade_from = life if m["follow"] else round(life * 0.55)
    fade = 1.0 if age <= fade_from else 1 - EASE["SMOOTH"](min(1.0, (age - fade_from) / max(1, life - fade_from)))
    a = m["alpha"] * fade * min(1.0, 0.4 + age * 0.6)
    shown = ease("OUT_QUART", age / m["sweep"]) if m["sweep"] > 0 else 1.0
    if a <= 0.01 or radius <= 0.01 or shown <= 0.02:
        return
    F, Pv, N = m["F"], m["P"], m["N"]
    centre = m["o"] - (0 if m["pivot"] else F * radius)
    lo = -m["span"] / 2
    hi = lo + m["span"] * shown
    w = m["w"]

    def lens(outer_k, inner_k):
        outer, inner = [], []
        for i in range(25):
            th = lo + (hi - lo) * i / 24
            tp = max(0.0, math.cos(min(1.0, abs(th) / (m["span"] / 2)) * math.pi / 2)) ** 0.75
            d = F * math.cos(th) + Pv * math.sin(th)
            po = cam.project(centre + d * (radius + w * tp * outer_k))
            pi_ = cam.project(centre + d * (radius - w * tp * inner_k))
            if po is None or pi_ is None:
                return None
            outer.append(po[:2])
            inner.append(pi_[:2])
        return outer + inner[::-1]

    def wall(height_k):
        up, down = [], []
        for i in range(25):
            th = lo + (hi - lo) * i / 24
            tp = max(0.0, math.cos(min(1.0, abs(th) / (m["span"] / 2)) * math.pi / 2)) ** 0.75
            d = F * math.cos(th) + Pv * math.sin(th)
            c = centre + d * (radius - w * tp * 0.35)
            pu = cam.project(c + N * w * tp * height_k)
            pd = cam.project(c - N * w * tp * height_k)
            if pu is None or pd is None:
                return None
            up.append(pu[:2])
            down.append(pd[:2])
        return up + down[::-1]

    def put(poly, col, alpha, glow, blur=1.6):
        if poly is not None:
            fill(cv, poly, col, alpha, glow, blur)

    if m["glow"]:
        put(lens(0.4, 1.35), m["cc"], a * 0.8, False)
        put(wall(0.8), m["cc"], a * 0.6, False)
        put(lens(0.12, 1.0), m["ca"], a, True)
        put(wall(0.55), m["ca"], a * 0.75, True)
        put(lens(0.06, 0.4), m["cb"], a, True, 1.0)
        put(wall(0.2), m["cb"], a * 0.85, True, 1.0)
    else:
        body = m["cc"] if m["cc"] is not None else 0
        put(lens(0.2, 1.0), body, a, False)
        put(wall(0.55), body, a, False)
        put(lens(0.32, 0.1), m["ca"], a, True, 1.0)
        put(lens(-0.8, 1.12), m["ca"], a * 0.7, True, 1.0)
        put(wall(0.68), m["ca"], a * 0.5, True)


def draw_dome(cv, cam, m):
    t = min(1.0, m["age"] / max(1, m["life"]))
    radius = m["r0"] + (m["r1"] - m["r0"]) * ease(m["ease"], t)
    a = m["alpha"] * min(1.0, t * 10) * (1.0 if t < 0.55 else 1 - EASE["SMOOTH"]((t - 0.55) / 0.45))
    pr = cam.project(m["o"])
    if pr is None or a <= 0.01 or radius <= 0.01:
        return
    rp = radius * cam.ppb(pr[2])
    cx, cy = pr[0], pr[1]
    # the horizon of a ground dome: nothing of it is drawn below the ground line through its centre
    box = (cx - rp, cy - rp, cx + rp, cy + rp)
    n = int(rp * 2) + 8
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    d = np.sqrt((xx - n / 2) ** 2 + (yy - n / 2) ** 2) / max(1.0, rp)
    inside = d <= 1.0
    facing = np.sqrt(np.clip(1 - d * d, 0, 1))              # 1 at the middle of the disc, 0 at the limb

    def shell(col, power, mul, glow):
        if col is None:
            return
        al = np.where(inside, (0.1 + 0.9 * (1 - facing) ** power) * a * mul, 0.0)
        if m["half"]:
            al = np.where(yy > n / 2 + rp * 0.18 * (1 - ((xx - n / 2) / max(1.0, rp)) ** 2).clip(0, 1) ** 0.5, 0.0, al)
        tile = np.empty((n, n, 4), np.float32)
        tile[..., :3] = rgb(col)
        tile[..., 3] = np.clip(al, 0, 1)
        (cv.glow if glow else cv.blend)(box[0] - 4, box[1] - 4, tile)

    if m["glow"]:
        shell(m["cc"], 2.6, 0.6, False)
        shell(m["ca"], 1.6, 1.0, True)
    else:
        shell(m["ca"], 1.6, 1.0, False)
        shell(m["cc"], 2.6, 0.6, True)


def draw_mesh(cv, cam, m, clock):
    kind, age, life = m["kind"], m["age"], m["life"]
    t = age / max(1, life)
    fade = 1 - EASE["SMOOTH"](max(0.0, (t - 0.55) / 0.45))
    if kind == "blade":
        draw_blade(cv, cam, m)
        return
    if kind == "dome":
        draw_dome(cv, cam, m)
        return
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
            if layer[1] in ("screen", "sound", "shake", "fov", "big", "press", "flash", "light"):
                continue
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


_PETAL_SPOTS = [(0.04, 0.10), (0.12, 0.03), (0.30, 0.05), (0.52, 0.02), (0.74, 0.06), (0.93, 0.04), (0.97, 0.22),
                (0.94, 0.45), (0.98, 0.70), (0.92, 0.92), (0.72, 0.96), (0.50, 0.98), (0.27, 0.95), (0.08, 0.93),
                (0.03, 0.74), (0.06, 0.52), (0.02, 0.30), (0.16, 0.14)]


def overlay_screens(im, screens, tick=0):
    """The screen treatments running at this tick, laid over a finished frame the way VfxScreen.render does: the
    texture's frame by progress, strength by a short fade in and a longer fade out. The middle of the frame is
    never touched (the textures are empty there)."""
    if not screens:
        return im
    import draw_screen
    looks = draw_screen.frames_wanted()
    scene = np.asarray(im, np.float32) / 255.0
    for f in screens:
        p = f["age"] / max(1, f["life"])
        env = min(1.0, 0.3 + f["age"] / max(1.0, f["life"] * 0.15)) * (1.0 if p < 0.65 else max(0.0, (1 - p) / 0.35))
        c = f["c"] if f["c"] is not None else 0xFFFFFF
        tint = ((c >> 16) & 255, (c >> 8) & 255, c & 255)
        fx = f["fx"]
        if fx == "pulse":
            if f["age"] < 2:
                scene = scene * (1 - 0.22 * f["a"]) + np.array(tint, np.float32) / 255.0 * 0.22 * f["a"]
            scene = draw_screen.composite("iris", 0, scene, tint, 0.6 * f["a"] * env)
        elif fx == "petals":
            h, w = scene.shape[:2]
            out = Image.fromarray((np.clip(scene, 0, 1) * 255).astype(np.uint8), "RGB")
            for i, (u, v) in enumerate(_PETAL_SPOTS):
                spr = sprite("petal" if i % 3 else "petal2", (i * 3 + (tick + f["age"]) // 3) % 8)
                s = int(w * (0.05 + 0.03 * (i % 3)))
                tile = spr.resize((s, s), Image.NEAREST)
                drift = (f["age"] * (1.5 + i % 4)) % (w * 0.08)
                al = tile.getchannel("A").point(lambda q: int(q * min(1.0, f["a"] * env)))
                out.paste(tile, (int(u * w - s / 2 + drift * (1 if v < 0.5 else -1)), int(v * h - s / 2 + drift * 0.4)), al)
            scene = np.asarray(out, np.float32) / 255.0
        else:
            n = looks.get(fx, 1)
            idx = min(n - 1, int(p * n)) if fx in ("frost", "ink", "mist", "crack", "fangs") else (f["age"] // 2) % n
            scene = draw_screen.composite(fx, idx, scene, None if fx == "ink" else tint, f["a"] * env)
    return Image.fromarray((np.clip(scene, 0, 1) * 255).astype(np.uint8), "RGB")


def beat_snaps(eff):
    """Frames at the beats of a routine instead of evenly spaced: two of the wind-up, the still beat, the release tick
    (the layer with the strongest shake), then the release and afterglow at widening steps. None when it has no beat."""
    shakes = [(l[2].get("alpha", 0), l[2].get("t", 0)) for l in eff["layers"] if l[0] == "M" and l[1] == "shake"]
    if not shakes:      # a quiet release has no shake: its first screen treatment marks the beat
        shakes = [(0, l[2].get("t", 0)) for l in eff["layers"] if l[0] == "M" and l[1] == "screen"][:1]
    if not shakes:
        return None
    r = max(shakes)[1]
    if r < 6:
        return None
    end = eff["length"]
    snaps = [max(0, r // 3), max(1, 2 * r // 3), r - 2, r, r + 2, r + 5, r + 11, min(end + 6, r + 26)]
    snaps = sorted(set(snaps))
    extra = r + 8
    while len(snaps) < 8 and extra < end + 6:       # a short wind-up gave two frames the same tick: fill the row
        if extra not in snaps:
            snaps.append(extra)
        extra += 3
    return sorted(snaps)


def render(eff, palette, frames, setup, name, far=False):
    if setup.get("light"):
        Canvas.light = True
    try:
        return _render(eff, palette, frames, setup, name, far)
    finally:
        Canvas.light = False


def _render(eff, palette, frames, setup, name, far=False):
    sim = Sim(eff, palette, frames, setup, seed=sum(map(ord, name)))
    sim.secondary = not far
    length = eff["length"]
    loop = eff["loop"]
    tail = 0 if loop else min(24, max(6, length // 2))
    total = (2 * length if loop else length + tail)
    first = length if loop else 0
    snaps = sorted(set(int(first + (total - 1 - first) * i / (FRAMES - 1)) for i in range(FRAMES)))
    beats = setup.get("snaps") or (None if loop else beat_snaps(eff))
    if beats:
        snaps = sorted(beats)
        total = max(total, snaps[-1] + 1)
    ext = extent_of(eff, setup)
    target = sim.origin + vec(0, 1.0, 0) + (sim.F * min(ext, sim.beam_len()) * 0.4 if setup.get("dir") else 0)
    cam = Camera(target, FAR_VIEW if far else ext * 1.7 + 4)
    images = []
    busiest, best, best_tick = -1, None, 0
    for tick in range(total):
        age = tick % length if loop else tick
        if tick > 0 and eff["moving"] and sim.has_dir():
            sim.origin = sim.origin + sim.F * min(max(sim.dirlen, 0.4), 3) * sim.scale
        if tick < (2 * length if loop else length):
            sim.travel_to(age)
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
            score = len(sim.parts) + 20 * len(sim.meshes)
            im = cv.final()
            if not far:
                im = overlay_screens(im, sim.screens, tick)
            images.append((tick, im, len(sim.parts)))
            if score > busiest:
                busiest, best, best_tick = score, im, tick
        sim.tick(eff["moving"])
    stats = dict(spawned=sim.spawned, parts=sim.peak_parts, quads=sim.peak_quads, budget=sim.budget,
                 sounds=len(sim.sounds), length=length, best_tick=best_tick)
    return images, best, stats


def label(im, text, xy, fill=(230, 230, 230)):
    d = ImageDraw.Draw(im)
    d.text(xy, text, fill=fill, font=ImageFont.load_default())


# ------------------------------------------------------------------------------------------------ the pass 4 sheets
# One sheet per group in Design/sheets: a row per effect, frames in time order, tick numbers on each frame.

SHEETS = os.path.normpath(os.path.join(ROOT, "..", "Design", "sheets"))
GROUPS = {
    "vfx_releases_shikai": ["REL_ZANGETSU", "REL_SENBONZAKURA", "REL_HYORINMARU", "REL_SHIRAYUKI", "REL_ZABIMARU",
                            "REL_RYUJIN_JAKKA", "REL_SHINSO", "REL_BENIHIME", "REL_SUZUMEBACHI", "REL_QUINCY",
                            "REL_FULLBRING"],
    "vfx_releases_bankai": ["REL_TENSA_ZANGETSU", "REL_KAGEYOSHI", "REL_DAIGUREN", "REL_HAKKA", "REL_HIHIO_ZABIMARU",
                            "REL_ZANKA", "REL_KAMISHINI", "REL_BENIHIME_ARATAME", "REL_JAKUHO_RAIKOBEN",
                            "REL_VOLLSTANDIG", "REL_FULLBRING_COMPLETE"],
    "vfx_attacks": ["SLASH", "SHUNPO", "GETSUGA_TRAIL", "GETSUGA_IMPACT", "GETSUGA_BLACK_TRAIL",
                    "GETSUGA_BLACK_IMPACT", "CERO_CHARGE", "CERO_TRAIL", "CERO_IMPACT", "PETAL_CONE", "PETAL_STORM",
                    "SENKEI_CAST", "ICE_DRAGON_TRAIL", "RYUSENKA_TRAIL", "ICE_IMPACT", "FREEZE_ENCASE", "TSUKISHIRO",
                    "HAKUREN", "HAKKA_NO_TOGAME", "ZABIMARU_LASH", "HIKOTSU_TAIHO_BEAM", "HIKOTSU_TRAIL",
                    "HIKOTSU_IMPACT", "FLAME_WAVE_TRAIL", "FLAME_IMPACT", "KYOKUJITSUJIN", "SHINSO_EXTEND",
                    "KAMISHINI_EXTEND", "NAKE_TRAIL", "NAKE_IMPACT", "BLOOD_MIST_SHIELD", "FLASH_STING",
                    "HOMONKA_TRIGGER", "RAIKOBEN_LAUNCH", "RAIKOBEN_EXPLOSION", "TERRAIN_DEBRIS", "TERRAIN_SCORCH",
                    "TERRAIN_FROST", "TERRAIN_CUT", "TERRAIN_DUST", "ICE_ERUPTION", "ICE_SHATTER", "FROST_SPREAD",
                    "SCORCH_EMBERS", "PETAL_SETTLE", "SENKEI_AURA"],
}
RELEASE_SHEETS = ("vfx_releases_shikai", "vfx_releases_bankai")


def group_sheet(name, rows, strips, fars, stats):
    """rows: effect names; strips[name] = [(tick, image, particles)]; fars[name] = the far-view frame (releases)."""
    release = name in RELEASE_SHEETS
    tile = 168 if release else 124
    per_row = FRAMES + (1 if release else 0)
    cols = 1 if release else 2
    row_h = tile + 15
    col_w = per_row * tile + 6
    lines = (len(rows) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * col_w, lines * row_h + 4), (12, 12, 16))
    for i, kind in enumerate(rows):
        if kind not in strips:
            continue
        x0, y0 = (i // lines) * col_w, (i % lines) * row_h
        st = stats[kind]
        label(sheet, "%s   %d ticks, peak %d particles, %d mesh quads" % (kind, st["length"], st["parts"], st["quads"]),
              (x0 + 3, y0 + 2), (255, 220, 140))
        for j, (tick, im, n) in enumerate(strips[kind][:FRAMES]):
            sheet.paste(im.resize((tile, tile), Image.LANCZOS), (x0 + j * tile, y0 + 15))
            label(sheet, "t=%d" % tick, (x0 + j * tile + 3, y0 + 17))
        if release and kind in fars:
            sheet.paste(fars[kind].resize((tile, tile), Image.LANCZOS), (x0 + FRAMES * tile, y0 + 15))
            label(sheet, "from %d blocks" % FAR_VIEW, (x0 + FRAMES * tile + 3, y0 + 17), (150, 220, 255))
    os.makedirs(SHEETS, exist_ok=True)
    sheet.save(os.path.join(SHEETS, name + ".png"))
    print("sheet:", name)


def fake_view(w, h):
    """A plain first-person view to lay the screen treatments over: sky, ground, a far wall, a target, a crosshair."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    v = yy / h
    sky = np.array([0.42, 0.56, 0.74]) * (1 - v[..., None] * 0.9) + np.array([0.75, 0.80, 0.84]) * v[..., None] * 0.9
    ground = np.array([0.33, 0.42, 0.26]) * (0.6 + 0.8 * (v[..., None] - 0.55))
    img = np.where((v > 0.55)[..., None], ground, sky).astype(np.float32)
    rnd = np.random.RandomState(7)
    img += (rnd.rand(h // 6 + 1, w // 6 + 1).repeat(6, 0).repeat(6, 1)[:h, :w, None] - 0.5) * 0.05 * (v[..., None] > 0.55)
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(im)
    d.rectangle([w * 0.08, h * 0.36, w * 0.3, h * 0.55], fill=(96, 92, 88))            # a far wall
    d.rectangle([w * 0.72, h * 0.3, w * 0.9, h * 0.55], fill=(74, 96, 60))             # a tree line
    d.rectangle([w * 0.47, h * 0.42, w * 0.53, h * 0.62], fill=(40, 42, 50))           # the opponent
    d.rectangle([w * 0.48, h * 0.37, w * 0.52, h * 0.42], fill=(190, 160, 130))
    d.line([w / 2 - 5, h / 2, w / 2 + 5, h / 2], fill=(255, 255, 255))
    d.line([w / 2, h / 2 - 5, w / 2, h / 2 + 5], fill=(255, 255, 255))
    return im


def screen_sheet():
    """Design/sheets/vfx_screen.png: every screen treatment at three moments over a first-person view, with the
    protected middle outlined; and the cherry petal sprites enlarged."""
    import draw_screen
    looks = draw_screen.frames_wanted()
    names = ["pulse", "iris", "frost", "ink", "petals", "heat", "shimmer", "speed", "mist", "crack", "rays", "lightfall",
             "fangs", "pixels"]
    demo = {"pulse": 0xBFE9FF, "iris": 0x6FC8FF, "frost": 0x8FE3FF, "ink": 0x0A0A0E, "petals": 0xFFA6C9,
            "heat": 0xFF7A1A, "shimmer": 0xFFB060, "speed": 0xE8E8F0, "mist": 0x8A0A24, "crack": 0xD0103A,
            "rays": 0xFFD23A, "lightfall": 0xEAF7FF, "fangs": 0xF1EBDD, "pixels": 0x5CFF8A}
    used = {"pulse": "the release tick of most swords (2 ticks of 22% tint, then an edge glow)",
            "iris": "Kageyoshi, Daiguren, Shirayuki, Hakka, Vollstandig; the pressure vignette",
            "frost": "Hyorinmaru, Daiguren, Hakka no Togame, Tsukishiro", "ink": "Tensa Zangetsu, black Getsuga",
            "petals": "Senbonzakura, Kageyoshi, Senkei, inside a petal storm", "heat": "Ryujin Jakka, flame wave",
            "shimmer": "Zanka no Tachi, Kyokujitsujin", "speed": "Zangetsu, Shinso, Kamishini, Shunpo",
            "mist": "Benihime, Nake", "crack": "Benihime Aratame, Hollow mask", "rays": "Suzumebachi, Jakuho Raikoben",
            "lightfall": "Quincy bow, Vollstandig", "fangs": "Zabimaru, Hihio Zabimaru, Hikotsu Taiho",
            "pixels": "Fullbring"}
    vw, vh = 384, 216
    pad, lab = 6, 14
    cols = 2
    cell_w = 3 * (vw + pad) + pad
    cell_h = vh + lab + pad
    lines = (len(names) + cols - 1) // cols
    petal_h = 150
    sheet = Image.new("RGB", (cols * cell_w, lines * cell_h + petal_h + 20), (12, 12, 16))
    base = fake_view(vw, vh)
    for i, fx in enumerate(names):
        x0, y0 = (i // lines) * cell_w, (i % lines) * cell_h
        label(sheet, "%s   -   %s" % (fx.upper(), used[fx]), (x0 + pad, y0 + 2), (255, 220, 140))
        life = 30
        for j, age in enumerate((1, 12, 24)):
            im = overlay_screens(base.copy(), [dict(fx=fx, age=age, life=life, c=demo[fx], a=1.0)], 0)
            d = ImageDraw.Draw(im)
            bx, by = vw * 0.2, vh * 0.2
            for k in range(0, int(vw * 0.6), 8):                      # the protected middle, dashed
                d.line([bx + k, by, bx + k + 3, by], fill=(255, 255, 255))
                d.line([bx + k, vh - by, bx + k + 3, vh - by], fill=(255, 255, 255))
            for k in range(0, int(vh * 0.6), 8):
                d.line([bx, by + k, bx, by + k + 3], fill=(255, 255, 255))
                d.line([vw - bx, by + k, vw - bx, by + k + 3], fill=(255, 255, 255))
            sheet.paste(im, (x0 + pad + j * (vw + pad), y0 + lab))
            label(sheet, "tick %d of %d" % (age, life), (x0 + pad + j * (vw + pad) + 4, y0 + lab + 3))
    # the petals, enlarged
    y0 = lines * cell_h + 4
    label(sheet, "Cherry petal sprites (16 px): 'petal' and the slender 'petal2', eight rotation frames each; they play "
                 "as a loop from a random frame so a stream tumbles and turns edge-on. Left: 8x. Right: at the sizes "
                 "seen in game (1x, 2x).", (pad, y0), (255, 220, 140))
    for k, fam in enumerate(("petal", "petal2")):
        for fr in range(8):
            spr = sprite(fam, fr)
            big_ = spr.resize((64, 64), Image.NEAREST)
            sheet.paste(big_, (pad + fr * 68 + k * 560, y0 + 16), big_)
            for z, s in enumerate((16, 32)):
                sm = spr.resize((s, s), Image.NEAREST)
                sheet.paste(sm, (pad + 1130 + fr * 36 + k * 0, y0 + 16 + k * 60 + z * 20), sm)
    os.makedirs(SHEETS, exist_ok=True)
    sheet.save(os.path.join(SHEETS, "vfx_screen.png"))
    print("sheet: vfx_screen")


def main(only):
    effects, palette, frames, kinds = gen_vfx.load()
    os.makedirs(OUT, exist_ok=True)
    if "--screen" in only:
        screen_sheet()
        return
    sheets_only = "--sheets" in only
    only = {o for o in only if not o.startswith("--")}
    if sheets_only:
        only = {k for rows in GROUPS.values() for k in rows}
    jobs = []
    by = {e["kind"]: e for e in effects}
    for e in effects:
        if only and e["kind"] not in only:
            continue
        jobs.append((e, SETUP.get(e["kind"]) or {}, e["kind"]))
    for base, name, setup in EXTRA:
        if not sheets_only and (not only or base in only or name in only):
            jobs.append((by[base], setup, name))
    sheet_items = []
    strips, fars, stats = {}, {}, {}
    releases = {k for g in RELEASE_SHEETS for k in GROUPS[g]}
    for e, setup, name in jobs:
        images, best, st = render(e, palette, frames, setup, name)
        strip = Image.new("RGB", (W * len(images), H + 16), (16, 16, 20))
        for i, (tick, im, n) in enumerate(images):
            strip.paste(im, (i * W, 16))
            label(strip, "t=%d  p=%d" % (tick, n), (i * W + 4, 2))
        label(strip, name, (W * len(images) - 8 * len(name) - 4, 2), (255, 220, 140))
        strip.save(os.path.join(OUT, name + ".png"))
        sheet_items.append((name, best))
        strips[name], stats[name] = images, st
        if name in releases:
            far_setup = dict(setup, snaps=[st["best_tick"]])
            fars[name] = render(e, palette, frames, far_setup, name, far=True)[1]
        print("rendered %-26s spawned %3d/%3d  peak particles %3d  peak mesh quads %4d  sounds %d"
              % (name, st["spawned"], st["budget"], st["parts"], st["quads"], st["sounds"]))
    for group, rows in GROUPS.items():
        if any(r in strips for r in rows) and (not only or sheets_only or all(r in strips for r in rows)):
            group_sheet(group, rows, strips, fars, stats)
    if not only or sheets_only:
        screen_sheet()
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
