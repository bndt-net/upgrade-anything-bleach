"""Blocky-model toolkit for the Bleach mod's GeckoLib 5 mobs.

Coordinates are GeckoLib/Bedrock *file* space, the same space Blockbench exports:
  16 units = 1 block, feet at y = 0, the mob faces NORTH (-Z), +X is the mob's LEFT side.
Cube "origin" is the absolute minimum corner, bone "pivot" is absolute (verified against
GeckoLib 5.5.7 GeometryCube/GeometryBone and the Upgrade Arsenal models).

Rotation signs in file space (geo bind rotation and animation keyframes alike):
  X  negative = swing a hanging limb forward / raise it; positive = lean a torso or head forward,
     open a jaw that points forward, bend a knee backwards.
  Y  positive = turn toward the mob's right (-X).
  Z  negative = raise the LEFT (+X) arm/wing outward/up; positive = raise the RIGHT one.

UVs: written per face (the convention of every working reference model), laid out in the standard
box-UV pattern per cube and auto-packed. Every face is painted by this module from the cube's material
and decals, so paint and UVs always agree. Face texture orientation (seen from outside, unmirrored):
  north (front)  : left->right = -X -> +X        south (back): left->right = +X -> -X
  "east"  (= the -X side, mob's right): left->right = back -> front
  "west"  (= the +X side, mob's left) : left->right = front -> back
  up   : left->right = -X -> +X, top row = back      down: top row = front
"""
import json
import math
import os
import zlib

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
MODSRC = os.path.dirname(TOOLS)
ASSETS = os.path.join(MODSRC, "src", "main", "resources", "assets", "bleachmod")
MODEL_DIR = os.path.join(ASSETS, "geckolib", "models", "entity")
ANIM_DIR = os.path.join(ASSETS, "geckolib", "animations", "entity")
TEX_DIR = os.path.join(ASSETS, "textures", "entity")
HANDMADE = os.path.join(TOOLS, "handmade.txt")

FACES = ("north", "south", "east", "west", "up", "down")


# ----------------------------------------------------------------------------- colours
def rgb(c):
    """Accept '#rrggbb', 'rrggbb' or a tuple; return an (r, g, b, a) tuple."""
    if isinstance(c, str):
        h = c.lstrip("#")
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)
    if len(c) == 3:
        return (int(c[0]), int(c[1]), int(c[2]), 255)
    return tuple(int(v) for v in c)


def mix(a, b, t):
    a, b = rgb(a), rgb(b)
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3)) + (a[3],)


class Mat:
    """A material: a 4-step ramp [edge, dark, base, light] plus a surface style.

    style: plain | smooth | fur | scale | plate | cloth | bone | sand | membrane | hole | flat | hair
    """

    def __init__(self, base, light=None, dark=None, edge=None, style="plain", noise=0.035, tint=None):
        base = rgb(base)
        lum = (base[0] * 0.3 + base[1] * 0.59 + base[2] * 0.11) / 255.0
        warm = (255, 246, 220) if tint is None else rgb(tint)
        if lum < 0.15 and tint is None:
            warm = (110, 104, 130)
        self.light = rgb(light) if light else mix(base, warm, 0.30 if lum < 0.8 else 0.55)
        self.dark = rgb(dark) if dark else mix(base, (40, 30, 60), 0.30 if lum > 0.25 else 0.35)
        self.edge = rgb(edge) if edge else mix(base, (12, 8, 24), 0.55 if lum > 0.25 else 0.6)
        self.base = base
        self.style = style
        self.noise = noise

    @property
    def ramp(self):
        return [self.edge, self.dark, self.base, self.light]


# ----------------------------------------------------------------------------- hashing
def h01(*vals):
    """Deterministic hash -> float in [0, 1)."""
    s = ("|".join(str(v) for v in vals)).encode()
    return (zlib.crc32(s) & 0xFFFFFF) / float(0x1000000)


def noise_grid(seed, w, h):
    """Deterministic per-pixel noise in [-1, 1], shape (h, w)."""
    base = zlib.crc32(str(seed).encode()) & 0xFFFFFFFF
    ys, xs = np.mgrid[0:h, 0:w].astype(np.uint64)
    v = (xs * np.uint64(374761393) + ys * np.uint64(668265263) + np.uint64(base)) & np.uint64(0xFFFFFFFF)
    v = (v ^ (v >> np.uint64(13))) * np.uint64(1274126177) & np.uint64(0xFFFFFFFF)
    v = v ^ (v >> np.uint64(16))
    return (v & np.uint64(0xFFFF)).astype(np.float64) / 32767.5 - 1.0


BAYER4 = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0) - 0.47


# ----------------------------------------------------------------------------- face canvas
class FaceCanvas:
    """Drawing surface for one cube face. (0,0) is the top-left texel as seen from outside."""

    def __init__(self, cube, face, w, h, ramp):
        self.cube, self.face, self.w, self.h = cube, face, w, h
        self.rgba = np.zeros((h, w, 4), dtype=np.uint8)
        self.glowa = np.zeros((h, w, 4), dtype=np.uint8)
        self.ramp = ramp

    def col(self, c):
        if isinstance(c, int):
            return self.ramp[max(0, min(3, c))]
        return rgb(c)

    def px(self, x, y, c, glow=False):
        x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h:
            cc = self.col(c)
            self.rgba[y, x] = cc
            if glow:
                self.glowa[y, x] = cc

    def get(self, x, y):
        return tuple(int(v) for v in self.rgba[y, x])

    def rect(self, x0, y0, x1, y1, c, glow=False):
        """Inclusive pixel rectangle; negative coordinates count from the right/bottom."""
        x0, x1 = [v if v >= 0 else self.w + v for v in (x0, x1)]
        y0, y1 = [v if v >= 0 else self.h + v for v in (y0, y1)]
        for y in range(int(min(y0, y1)), int(max(y0, y1)) + 1):
            for x in range(int(min(x0, x1)), int(max(x0, x1)) + 1):
                self.px(x, y, c, glow)

    def fx(self, f):
        return int(round(f * (self.w - 1)))

    def fy(self, f):
        return int(round(f * (self.h - 1)))

    def frect(self, fx0, fy0, fx1, fy1, c, glow=False):
        """Rectangle in fractions of the face (0..1)."""
        self.rect(self.fx(fx0), self.fy(fy0), self.fx(fx1), self.fy(fy1), c, glow)

    def ellipse(self, fcx, fcy, frx, fry, c, glow=False):
        cx, cy = fcx * self.w, fcy * self.h
        rx, ry = max(0.6, frx * self.w), max(0.6, fry * self.h)
        for y in range(self.h):
            for x in range(self.w):
                dx, dy = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, c, glow)

    def line(self, x0, y0, x1, y1, c, glow=False):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(n):
            t = i / max(1, n - 1)
            self.px(round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t), c, glow)

    def fline(self, fx0, fy0, fx1, fy1, c, glow=False):
        self.line(self.fx(fx0), self.fy(fy0), self.fx(fx1), self.fy(fy1), c, glow)

    def clear(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.rgba[y, x] = (0, 0, 0, 0)

    def outline_dark(self, c=0):
        """Darken the border texels."""
        for x in range(self.w):
            self.px(x, 0, c)
            self.px(x, self.h - 1, c)
        for y in range(self.h):
            self.px(0, y, c)
            self.px(self.w - 1, y, c)


# ----------------------------------------------------------------------------- geometry
class Cube:
    def __init__(self, bone, o, s, mat, rot=None, piv=None, inflate=None, dens=1.0, decals=None,
                 paint=None, hide=(), name=None):
        self.bone, self.o, self.s, self.mat = bone, tuple(o), tuple(s), mat
        self.rot, self.piv, self.inflate, self.dens = rot, piv, inflate, dens
        self.decals = list(decals or [])
        self.paint = paint          # optional fn(canvas, face) that replaces default shading
        self.hide = set(hide)       # faces not written (never seen)
        self.name = name
        self.uv = {}                # face -> (u, v, w, h)

    def decal(self, faces, fn):
        if isinstance(faces, str):
            faces = (faces,)
        self.decals.append((tuple(faces), fn))
        return self

    @property
    def lo(self):
        return self.o

    @property
    def hi(self):
        return tuple(self.o[i] + self.s[i] for i in range(3))

    def texel_dims(self, dens):
        d = dens * self.dens

        def t(v):
            if v <= 0:
                return 0
            return max(1, int(round(v * d)))
        return t(self.s[0]), t(self.s[1]), t(self.s[2])


class Bone:
    def __init__(self, model, name, parent, pivot, rot=None):
        self.model, self.name, self.parent = model, name, parent
        self.pivot = tuple(float(v) for v in pivot)
        self.rot = rot
        self.cubes = []
        self.locators = {}

    def cube(self, s, o=None, c=None, bc=None, tc=None, mat=None, **kw):
        """Add a cube. Position by exactly one of:
        o  = min corner, c = centre, bc = bottom-centre, tc = top-centre (hanging limbs)."""
        sx, sy, sz = s
        if o is None:
            if c is not None:
                o = (c[0] - sx / 2, c[1] - sy / 2, c[2] - sz / 2)
            elif bc is not None:
                o = (bc[0] - sx / 2, bc[1], bc[2] - sz / 2)
            elif tc is not None:
                o = (tc[0] - sx / 2, tc[1] - sy, tc[2] - sz / 2)
            else:
                raise ValueError("cube needs a position")
        if mat is None:
            raise ValueError("cube needs a material")
        if isinstance(mat, str):
            mat = self.model.mats[mat]
        cb = Cube(self, o, s, mat, **kw)
        self.cubes.append(cb)
        return cb

    def locator(self, name, pos):
        self.locators[name] = tuple(pos)


class Model:
    def __init__(self, mid, density=1.0, tex_max=256, rig="biped"):
        self.id = mid
        self.density = density
        self.tex_max = tex_max
        self.rig = rig
        self.bones = {}
        self.order = []
        self.mats = {}
        self.params = {}            # free-form data for the animation generator
        self.bone("root", None, (0, 0, 0))

    def mat(self, name, *a, **kw):
        self.mats[name] = Mat(*a, **kw)
        return self.mats[name]

    def bone(self, name, parent, pivot, rot=None):
        if name in self.bones:
            raise ValueError("duplicate bone " + name)
        if parent is not None and parent not in self.bones:
            raise ValueError("unknown parent %s for %s" % (parent, name))
        b = Bone(self, name, parent, pivot, rot)
        self.bones[name] = b
        self.order.append(name)
        return b

    def __getitem__(self, name):
        return self.bones[name]

    def has(self, name):
        return name in self.bones

    def all_cubes(self):
        for n in self.order:
            for c in self.bones[n].cubes:
                yield c

    def extent(self):
        lo = [1e9] * 3
        hi = [-1e9] * 3
        for c in self.all_cubes():
            for i in range(3):
                lo[i] = min(lo[i], c.lo[i])
                hi[i] = max(hi[i], c.hi[i])
        return lo, hi

    # --------------------------------------------------------------- packing
    def _pack(self, dens, W, H):
        items = []
        for idx, c in enumerate(self.all_cubes()):
            tx, ty, tz = c.texel_dims(dens)
            bw, bh = 2 * (tz + tx), tz + ty
            items.append((bh, bw, idx, c, (tx, ty, tz)))
        items.sort(key=lambda it: (-it[0], -it[1], it[2]))
        x = y = shelf_h = 0
        placed = []
        for bh, bw, idx, c, dims in items:
            if bw > W:
                return None
            if x + bw > W:
                y += shelf_h
                x = 0
                shelf_h = 0
            if y + bh > H:
                return None
            placed.append((c, x, y, dims))
            x += bw
            shelf_h = max(shelf_h, bh)
        return placed

    def pack(self):
        sizes = [(64, 64), (128, 64), (128, 128), (256, 128), (256, 256), (512, 256), (512, 512)]
        sizes = [s for s in sizes if s[0] <= self.tex_max and s[1] <= self.tex_max]
        dens = self.density
        for _ in range(40):
            for W, H in sizes:
                placed = self._pack(dens, W, H)
                if placed is not None:
                    self.tex_w, self.tex_h, self.used_density = W, H, dens
                    for c, u, v, (tx, ty, tz) in placed:
                        c.uv = {}
                        faces = {
                            "east": (u, v + tz, tz, ty),
                            "north": (u + tz, v + tz, tx, ty),
                            "west": (u + tz + tx, v + tz, tz, ty),
                            "south": (u + 2 * tz + tx, v + tz, tx, ty),
                            "up": (u + tz, v, tx, tz),
                            "down": (u + tz + tx, v, tx, tz),
                        }
                        for f, r in faces.items():
                            if r[2] > 0 and r[3] > 0 and f not in c.hide:
                                c.uv[f] = r
                    return
            dens *= 0.9
        raise RuntimeError("could not pack texture for " + self.id)

    # --------------------------------------------------------------- painting
    def paint(self):
        img = np.zeros((self.tex_h, self.tex_w, 4), dtype=np.uint8)
        glow = np.zeros((self.tex_h, self.tex_w, 4), dtype=np.uint8)
        lo, hi = self.extent()
        H = max(1.0, hi[1])
        for ci, c in enumerate(self.all_cubes()):
            for face, (u, v, w, h) in c.uv.items():
                fc = FaceCanvas(c, face, w, h, c.mat.ramp)
                if c.paint is not None:
                    shade_face(fc, c, face, H, "%s/%d/%s" % (self.id, ci, face))
                    c.paint(fc, face)
                else:
                    shade_face(fc, c, face, H, "%s/%d/%s" % (self.id, ci, face))
                for faces, fn in c.decals:
                    if face in faces or "all" in faces or ("sides" in faces and face in ("north", "south", "east", "west")):
                        fn(fc)
                img[v:v + h, u:u + w] = fc.rgba
                glow[v:v + h, u:u + w] = fc.glowa
        self.texture = Image.fromarray(img, "RGBA")
        self.glow = Image.fromarray(glow, "RGBA") if glow[:, :, 3].any() else None
        # The mobs listed in hd_paint.HD_MOBS get a finer picture on the same UV layout (the model file is
        # unchanged: GeckoLib scales UVs by the size written in it). For every other model this does nothing.
        import hd_paint
        k = hd_paint.factor(self)
        if k > 1:
            self.texture, self.glow = hd_paint.paint_hd(self, k)

    # --------------------------------------------------------------- JSON
    def geo_json(self):
        lo, hi = self.extent()
        half_w = max(abs(lo[0]), abs(hi[0]), abs(lo[2]), abs(hi[2]))
        vbw = round(2 * half_w / 16 + 0.5, 2)
        vbh = round(hi[1] / 16 + 0.5, 2)
        bones = []
        for n in self.order:
            b = self.bones[n]
            jb = {"name": n}
            if b.parent:
                jb["parent"] = b.parent
            jb["pivot"] = r3(b.pivot)
            if b.rot and any(b.rot):
                jb["rotation"] = r3(b.rot)
            if b.cubes:
                jc = []
                for c in b.cubes:
                    cj = {"origin": r3(c.o), "size": r3(c.s)}
                    if c.rot and any(c.rot):
                        piv = c.piv if c.piv is not None else tuple(c.o[i] + c.s[i] / 2 for i in range(3))
                        cj["pivot"] = r3(piv)
                        cj["rotation"] = r3(c.rot)
                    if c.inflate:
                        cj["inflate"] = rnum(c.inflate)
                    cj["uv"] = {f: {"uv": [c.uv[f][0], c.uv[f][1]], "uv_size": [c.uv[f][2], c.uv[f][3]]}
                                for f in FACES if f in c.uv}
                    jc.append(cj)
                jb["cubes"] = jc
            if b.locators:
                jb["locators"] = {k: r3(v) for k, v in b.locators.items()}
            bones.append(jb)
        return {
            "format_version": "1.12.0",
            "minecraft:geometry": [{
                "description": {
                    "identifier": "geometry." + self.id,
                    "texture_width": self.tex_w,
                    "texture_height": self.tex_h,
                    "visible_bounds_width": vbw,
                    "visible_bounds_height": vbh,
                    "visible_bounds_offset": [0, round(vbh / 2, 2), 0],
                },
                "bones": bones,
            }],
        }


def rnum(v):
    v = round(float(v), 4)
    if v == int(v):
        return int(v)
    return v


def r3(v):
    return [rnum(x) for x in v]


# ----------------------------------------------------------------------------- shading
FACE_BIAS = {"north": 0.03, "west": 0.0, "east": -0.05, "south": -0.07, "up": 0.20, "down": -0.30}


EXT_STYLES = {}     # style name -> painter(fc, cube, face, model_h, seed); filled by sculpt.py (new models only)


def shade_face(fc, cube, face, model_h, seed):
    w, h = fc.w, fc.h
    mat = cube.mat
    style = mat.style
    ramp = mat.ramp
    if style in EXT_STYLES:
        EXT_STYLES[style](fc, cube, face, model_h, seed)
        return
    if style == "flat":
        fc.rgba[:, :] = mat.base
        return
    if style == "hole":
        _paint_hole(fc, mat)
        return
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float64)
    v = np.full((h, w), 0.60 + FACE_BIAS[face])
    side = face in ("north", "south", "east", "west")
    if side:
        fy = (ys + 0.5) / h
        v += 0.16 * (0.5 - fy)
        y_top, y_bot = cube.hi[1], cube.lo[1]
        wy = y_top - fy * (y_top - y_bot)
        v += 0.10 * (wy / model_h - 0.5)
    n = noise_grid(seed, w, h)
    v += mat.noise * n
    if style == "fur" or style == "hair":
        col = noise_grid(seed + "c", w, 1)[0]
        streak = np.sin((ys + col[None, :] * 3.0) * (1.2 if style == "fur" else 0.6)) * 0.5
        v += 0.10 * col[None, :] + 0.06 * streak
        if style == "hair" and side:
            v += 0.08 * np.where((xs.astype(int) % 3) == 0, -1.0, 0.3)
    elif style == "scale":
        yi, xi = ys.astype(int), xs.astype(int)
        row = yi // 3
        pat = ((xi + (row % 2) * 2) % 4 == 0) & (yi % 3 != 0)
        v -= 0.07 * pat
        v -= 0.11 * ((yi % 3 == 2) & ((xi + (row % 2) * 2) % 4 != 0))
        v += 0.06 * ((yi % 3 == 0) & ((xi + (row % 2) * 2) % 4 == 2))
    elif style == "plate":
        seam = (ys.astype(int) % 5 == 4)
        v -= 0.17 * seam
        v += 0.05 * (ys.astype(int) % 5 == 0)
    elif style == "cloth":
        v += 0.08 * np.sin(xs * 2 * math.pi / 6.0 + (h01(seed) * 6))
    elif style == "bone":
        crack = noise_grid(seed + "k", w, h) > 0.93
        v -= 0.14 * crack
    elif style == "sand":
        v += 0.07 * noise_grid(seed + "s", w, h)
        v += 0.05 * np.sin(ys * 1.3 + xs * 0.4)
    elif style == "membrane":
        vein = (xs.astype(int) % 5 == 0)
        v += 0.10 * vein
        v -= 0.05 * ((ys / max(1, h - 1)))
    elif style == "smooth":
        v = v - mat.noise * n * 0.7
    # edges
    if w >= 4 and h >= 4:
        border = (xs == 0) | (xs == w - 1) | (ys == 0) | (ys == h - 1)
        v -= 0.15 * border
    elif h >= 3 and side:
        v -= 0.12 * (ys == h - 1)
    v += BAYER4[ys.astype(int) % 4, xs.astype(int) % 4] * 0.06
    idx = np.clip(np.floor(v * 4.0), 0, 3).astype(int)
    pal = np.array(ramp, dtype=np.uint8)
    fc.rgba[:, :] = pal[idx]


def _paint_hole(fc, mat):
    """Hollow hole: black core, dark purple ring, faint bone-coloured lip on the border."""
    w, h = fc.w, fc.h
    for y in range(h):
        for x in range(w):
            dx = (x + 0.5 - w / 2) / (w / 2)
            dy = (y + 0.5 - h / 2) / (h / 2)
            r = max(abs(dx), abs(dy)) * 0.6 + math.hypot(dx, dy) * 0.4
            if r < 0.55:
                c = (6, 4, 10, 255)
            elif r < 0.85:
                c = (24, 14, 32, 255)
            else:
                c = mat.dark
            fc.rgba[y, x] = c


# ----------------------------------------------------------------------------- output
def load_handmade():
    out = set()
    if os.path.exists(HANDMADE):
        with open(HANDMADE, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                out.add(line.replace("\\", "/").lstrip("./"))
    return out


def rel(path):
    return os.path.relpath(path, MODSRC).replace("\\", "/")


def guarded(path, handmade):
    r = rel(path)
    if r in handmade or ("ModSource/" + r) in handmade:
        print("  skip (handmade):", r)
        return False
    return True


def dump_json(obj):
    return json.dumps(obj, separators=(",", ":"), sort_keys=False)


def write_model(model, anims, handmade):
    """Pack, paint and write geo, animation, texture and optional glowmask. Returns written paths."""
    model.pack()
    model.paint()
    os.makedirs(MODEL_DIR, exist_ok=True)
    os.makedirs(ANIM_DIR, exist_ok=True)
    os.makedirs(TEX_DIR, exist_ok=True)
    written = []
    p = os.path.join(MODEL_DIR, model.id + ".geo.json")
    if guarded(p, handmade):
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(dump_json(model.geo_json()))
        written.append(p)
    p = os.path.join(ANIM_DIR, model.id + ".animation.json")
    if guarded(p, handmade):
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(dump_json(anims))
        written.append(p)
    p = os.path.join(TEX_DIR, model.id + ".png")
    if guarded(p, handmade):
        model.texture.save(p, optimize=False)
        written.append(p)
    p = os.path.join(TEX_DIR, model.id + "_glowmask.png")
    if model.glow is not None and guarded(p, handmade):
        model.glow.save(p, optimize=False)
        written.append(p)
    elif model.glow is None and os.path.exists(p) and guarded(p, handmade):
        os.remove(p)                # stale glowmask from an older version of this model
    return written
