"""heldkit: toolkit for 3D held-item models in the Minecraft 26.3 cuboid JSON format.

An item gets two looks: the drawn sprite (inventory, ground, item frame, shelf) and a model made of
many small cuboids for the hands and the head. This module builds that model, paints its texture
and writes the files. Checked against the 26.3 sources (see Research/ResearchLibrary.md,
"Held item models (26.3)"):

  * element from/to must lie in [-16, 32] on every axis (CuboidModelElement.Deserializer)
  * element rotation is free: {"origin", "x", "y", "z"} in degrees, applied as Rz * Ry * Rx about
    the origin (CuboidRotation.EulerXYZRotation, matrix rotationZYX); no 22.5 degree steps
  * face uv is [u0, v0, u1, v1] in 0..16 units of the texture; vertex order from FaceInfo
  * display transform: rotation (Rx * Ry * Rz), translation in 1/16 block clamped to +-80,
    scale clamped to +-4; ItemTransform.apply negates rotation y, z and translation x for a left hand, so
    a left-hand entry is written as (x, y - 180, -z) so the left hand is the mirror image (see anchored())

Held orientation (orientation audit, 2026-12-03): blades are held EDGE DOWN in third person (the attack swing cuts
with the edge, a katana's tip rises) and edge away from the camera in first person; things that hang (chains,
ribbons) are built on the edge side (+X) so they hang down.

Coordinates: model units (16 = one block). A sword is built standing on +Y (pommel low, tip high),
blade width on X (cutting edge toward +X), thickness on Z.

Building blocks
  Frame(R, t)                    a rigid placement; frames compose with  a @ b
  m.box(lo, hi, mat, fr)         one cuboid given in the frame's local coordinates
  m.octagon(fr, y0, y1, r, mat)  a regular octagonal prism along local Y (four planks)
  m.ellipse_disc(...)            stepped oval plate (tsuba)

Painting: every visible face gets its own rectangle in the texture. Each texel is shaded from its
3D position: material ramp, a soft baked light, bevel highlights on exposed convex edges, a dark rim
on the shadow side, contact shadow where other parts are close, fine noise, and the material's own
pattern (wrap diamonds, hamon line, stripes ...).
"""
import json
import math
import os

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(os.path.dirname(HERE))           # ModSource/tools
MODSRC = os.path.dirname(TOOLS)                           # ModSource
ASSETS = os.path.join(MODSRC, "src", "main", "resources", "assets", "bleachmod")
MODEL_DIR = os.path.join(ASSETS, "models", "item")
ITEMDEF_DIR = os.path.join(ASSETS, "items")
TEX_DIR = os.path.join(ASSETS, "textures", "item", "held")
SPRITE_DIR = os.path.join(ASSETS, "textures", "item")
PREVIEW_DIR = os.path.join(TOOLS, "preview", "held")

MIN_EXTENT, MAX_EXTENT = -16.0, 32.0      # CuboidModelElement.Deserializer
MAX_TRANSLATION = 80.0                    # ItemTransform: 5 blocks, in 1/16 units
MAX_SCALE = 4.0
SPRITE_CONTEXTS = ["gui", "ground", "fixed", "on_shelf"]   # keep the drawn sprite here


# ----------------------------------------------------------------------------- colours
def hexc(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def ramp(*hexes):
    """Palette from light to dark."""
    return [hexc(h) for h in hexes]


# ----------------------------------------------------------------------------- rotations
def Rx(a):
    a = math.radians(a)
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]], float)


def Ry(a):
    a = math.radians(a)
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], float)


def Rz(a):
    a = math.radians(a)
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], float)


def element_matrix(x, y, z):
    """26.3 element rotation: Matrix4f.rotationZYX(z, y, x) = Rz * Ry * Rx."""
    return Rz(z) @ Ry(y) @ Rx(x)


def transform_matrix(x, y, z):
    """26.3 display transform rotation: Quaternionf.rotationXYZ(x, y, z) = Rx * Ry * Rz."""
    return Rx(x) @ Ry(y) @ Rz(z)


def euler_zyx(R):
    """Angles (x, y, z) in degrees with R = Rz(z) Ry(y) Rx(x)."""
    sy = -R[2, 0]
    sy = max(-1.0, min(1.0, sy))
    y = math.asin(sy)
    if abs(math.cos(y)) < 1e-6:
        # y = +-90: only x - z (or x + z) is defined; put it all in z with x = 0
        return 0.0, math.degrees(y), math.degrees(math.atan2(-R[0, 1], R[1, 1]))
    x = math.atan2(R[2, 1], R[2, 2])
    z = math.atan2(R[1, 0], R[0, 0])
    return math.degrees(x), math.degrees(y), math.degrees(z)


def vnorm(v):
    v = np.asarray(v, float)
    n = np.linalg.norm(v)
    return v / n if n > 0 else v


class Frame:
    """Rigid placement: p_model = R @ p_local + t."""

    def __init__(self, R=None, t=(0, 0, 0)):
        self.R = np.eye(3) if R is None else np.asarray(R, float)
        self.t = np.asarray(t, float)

    def __matmul__(self, other):
        return Frame(self.R @ other.R, self.R @ other.t + self.t)

    def p(self, local):
        return self.R @ np.asarray(local, float) + self.t

    def d(self, local):
        return self.R @ np.asarray(local, float)


def F(t=(0, 0, 0), rx=0.0, ry=0.0, rz=0.0):
    """Frame at t, rotated by Rz Ry Rx (degrees)."""
    return Frame(Rz(rz) @ Ry(ry) @ Rx(rx), t)


# ----------------------------------------------------------------------------- faces
# direction: normal, corner at (u0, v0), u direction, v direction, (u length axis, v length axis)
# from FaceInfo (vertex 0 = (minU, minV), vertex 2 = (maxU, maxV)).
FACES = {
    "north": ((0, 0, -1), lambda a, b: (b[0], b[1], a[2]), (-1, 0, 0), (0, -1, 0), (0, 1)),
    "south": ((0, 0, 1), lambda a, b: (a[0], b[1], b[2]), (1, 0, 0), (0, -1, 0), (0, 1)),
    "west": ((-1, 0, 0), lambda a, b: (a[0], b[1], a[2]), (0, 0, 1), (0, -1, 0), (2, 1)),
    "east": ((1, 0, 0), lambda a, b: (b[0], b[1], b[2]), (0, 0, -1), (0, -1, 0), (2, 1)),
    "up": ((0, 1, 0), lambda a, b: (a[0], b[1], a[2]), (1, 0, 0), (0, 0, 1), (0, 2)),
    "down": ((0, -1, 0), lambda a, b: (a[0], a[1], b[2]), (1, 0, 0), (0, 0, -1), (0, 2)),
}


# ----------------------------------------------------------------------------- material
class Mat:
    """A paintable material.

    ramp     colours light -> dark
    tone     base index into the ramp (float; dithered between steps)
    noise    texel noise amplitude in ramp steps
    streak   streak noise along local Y (brushed metal, grain) in ramp steps
    hl       bevel highlight strength on lit exposed edges
    rim      darkening on the shadow-side exposed edges
    light    strength of the baked light term
    ao       contact-shadow strength
    pattern  optional fn(P, n, el, face) -> (tone_delta array, alt index array or None)
    alts     extra ramps selected by the pattern's alt index (1 = alts[0] ...)
    """

    def __init__(self, name, ramp_, tone=1.5, noise=0.18, streak=0.0, hl=1.0, rim=0.7,
                 light=0.6, ao=1.0, pattern=None, alts=None, emit=0):
        self.name = name
        self.emit = int(emit)          # element light_emission 0..15 (glowing parts stay lit in the dark)
        self.ramp = ramp_
        self.tone = tone
        self.noise = noise
        self.streak = streak
        self.hl = hl
        self.rim = rim
        self.light = light
        self.ao = ao
        self.pattern = pattern
        self.alts = alts or []

    def variant(self, name, **kw):
        m = Mat(name, self.ramp, self.tone, self.noise, self.streak, self.hl, self.rim, self.light,
                self.ao, self.pattern, self.alts, self.emit)
        for k, v in kw.items():
            setattr(m, k, v)
        return m


# ----------------------------------------------------------------------------- element
class El:
    def __init__(self, lo, hi, mat, R=None, origin=None, name=""):
        lo = np.asarray(lo, float)
        hi = np.asarray(hi, float)
        self.lo = np.minimum(lo, hi)
        self.hi = np.maximum(lo, hi)
        self.mat = mat
        self.name = name
        if R is not None and np.allclose(R, np.eye(3), atol=1e-9):
            R = None
        self.R = R
        self.origin = np.asarray(origin, float) if origin is not None else (self.lo + self.hi) / 2
        self.angles = euler_zyx(R) if R is not None else None
        if self.angles is not None:
            # write the rounded angles and use exactly those for everything else
            self.angles = tuple(round(a, 3) for a in self.angles)
            self.R = element_matrix(*self.angles)
        self.faces = {}          # dir -> rect (x0, y0, w, h) in texels
        self.hidden = set()

    def to_model(self, pts):
        pts = np.asarray(pts, float)
        if self.R is None:
            return pts
        return (pts - self.origin) @ self.R.T + self.origin

    def to_local(self, pts):
        pts = np.asarray(pts, float)
        if self.R is None:
            return pts
        return (pts - self.origin) @ self.R + self.origin

    def normal(self, d):
        n = np.asarray(FACES[d][0], float)
        return n if self.R is None else self.R @ n

    def contains(self, pts, eps=1e-3):
        q = self.to_local(pts)
        return np.all((q >= self.lo - eps) & (q <= self.hi + eps), axis=-1)

    def face_geom(self, d):
        """corner, u vector (full length), v vector (full length) in LOCAL coordinates."""
        n, corner, ud, vd, (ua, va) = FACES[d]
        size = self.hi - self.lo
        c = np.array(corner(self.lo, self.hi), float)
        return c, np.asarray(ud, float) * size[ua], np.asarray(vd, float) * size[va]


# ----------------------------------------------------------------------------- model
class HeldModel:
    def __init__(self, item_id, tex_size=128):
        self.id = item_id
        self.T = tex_size
        self.els = []
        self.display = {}
        self.light_dir = vnorm((-0.35, 0.8, 0.5))   # baked light, model space
        self.density = None
        self.notes = []

    # ---- geometry
    def box(self, lo, hi, mat, fr=None, name=""):
        """Cuboid [lo, hi] in the local coordinates of frame fr."""
        fr = fr or Frame()
        lo = np.asarray(lo, float)
        hi = np.asarray(hi, float)
        if np.allclose(fr.R, np.eye(3), atol=1e-9):
            el = El(lo + fr.t, hi + fr.t, mat, None, None, name)
        else:
            el = El(lo + fr.t, hi + fr.t, mat, fr.R, fr.t, name)
        self.els.append(el)
        return el

    def octagon(self, fr, y0, y1, r, mat, name="oct", sides=8):
        """Regular octagonal prism along local Y, inradius r, from y0 to y1.

        Four planks (0, 45, 90, 135 degrees about Y), each the rectangle between two opposite
        edges: their union is exactly the octagon. sides=4 gives a chamfered square (2 planks)."""
        k = r * math.tan(math.radians(22.5))
        angles = (0, 90) if sides == 4 else (0, 45, 90, 135)
        if sides == 4:
            k = r * 0.62
        out = []
        for a in angles:
            sub = fr @ F(ry=a) if a not in (0, 90) else fr
            if a == 90:
                out.append(self.box((-k, y0, -r), (k, y1, r), mat, sub, name))
            else:
                out.append(self.box((-r, y0, -k), (r, y1, k), mat, sub, name))
        return out

    def ellipse_disc(self, fr, y0, y1, rx, rz, mat, steps=4, name="disc"):
        """Stepped oval plate in the local XZ plane, thickness y0..y1."""
        out = []
        for i in range(steps):
            # band i reaches z = rz*(i+1)/steps; its x half-width is the ellipse at the band middle
            az = rz * (i + 1) / steps
            ax = rx * math.sqrt(max(0.0, 1 - ((i + 0.5) / steps) ** 2))
            out.append(self.box((-ax, y0, -az), (ax, y1, az), mat, fr, name))
        return out

    # ---- display
    def set_display(self, ctx, rotation, translation, scale, right_rotation=None):
        t = [float(max(-MAX_TRANSLATION, min(MAX_TRANSLATION, v))) for v in translation]
        s = float(max(-MAX_SCALE, min(MAX_SCALE, scale)))
        d = {"rotation": [round(float(v), 3) for v in rotation],
             "translation": [round(v, 3) for v in t],
             "scale": [round(s, 4)] * 3}
        if right_rotation:
            d["right_rotation"] = [round(float(v), 3) for v in right_rotation]
        self.display[ctx] = d

    # ---- hidden faces
    def _cull(self):
        for i, el in enumerate(self.els):
            el.hidden = set()
            others = [o for j, o in enumerate(self.els) if j != i]
            for d in FACES:
                c, U, V = el.face_geom(d)
                if np.linalg.norm(U) < 1e-6 or np.linalg.norm(V) < 1e-6:
                    el.hidden.add(d)       # degenerate (zero thickness) side
                    continue
                n_local = np.asarray(FACES[d][0], float)
                g = np.linspace(0.04, 0.96, 5)
                ss, tt = np.meshgrid(g, g)
                pts = c + ss.reshape(-1, 1) * U + tt.reshape(-1, 1) * V + n_local * 0.03
                pts = el.to_model(pts)
                inside = np.zeros(len(pts), bool)
                for o in others:
                    inside |= o.contains(pts, eps=1e-4)
                    if inside.all():
                        break
                if inside.all():
                    el.hidden.add(d)
        self.els = [e for e in self.els if len(e.hidden) < 6]

    # ---- texture atlas
    def _pack(self, D):
        rects = []
        for ei, el in enumerate(self.els):
            for d in FACES:
                if d in el.hidden:
                    continue
                c, U, V = el.face_geom(d)
                w = max(1, int(round(np.linalg.norm(U) * D)))
                h = max(1, int(round(np.linalg.norm(V) * D)))
                rects.append((ei, d, w, h))
        order = sorted(range(len(rects)), key=lambda i: (-rects[i][3], -rects[i][2]))
        T, g = self.T, 1
        x = y = shelf = 0
        place = {}
        for i in order:
            ei, d, w, h = rects[i]
            W, H = w + 2 * g, h + 2 * g
            if W > T:
                return None
            if x + W > T:
                x, y, shelf = 0, y + shelf, 0
            if y + H > T:
                return None
            place[(ei, d)] = (x + g, y + g, w, h)
            x += W
            shelf = max(shelf, H)
        return place

    def layout(self):
        self._cull()
        for D in [x / 4 for x in range(24, 1, -1)]:     # 6.0 .. 0.5 texels per unit
            place = self._pack(D)
            if place is not None:
                self.density = D
                for el in self.els:
                    el.faces = {}
                for (ei, d), r in place.items():
                    self.els[ei].faces[d] = r
                return D
        raise RuntimeError("texture atlas too small")

    # ---- painting
    def paint(self):
        if type(self).__name__ in REFRESH_MODELS:
            return self.paint_refresh()
        return self.paint_dithered()

    def paint_refresh(self):
        """The texture refresh (tools/textures/STYLE.md): every material on a soft ramp (its own shades with a
        midway shade between each pair), each face eased from its lit corner toward its far corner by about one
        shade, soft blotches from a smooth 3D value field (brushed-metal and grain streaks stretched along the
        part) in place of per-texel noise, and a plain rounding onto the ramp in place of the Bayer dither. Bevel
        highlights, rims, contact shadow and the hard-edged patterns (wrap diamonds, hamon, seams) are unchanged,
        so edges stay pixel-crisp. Same atlas, same rectangles: only the texels inside them change."""
        T = self.T
        img = np.zeros((T, T, 4), np.uint8)
        L = self.light_dir
        for el in self.els:
            mat = el.mat
            ramps = [soft_ramp_of(mat.ramp)] + [soft_ramp_of(a) for a in mat.alts]
            for d, (x0, y0, w, h) in el.faces.items():
                c, U, V = el.face_geom(d)
                n = el.normal(d)
                ii, jj = np.meshgrid(np.arange(w), np.arange(h))
                s = ((ii + 0.5) / w).reshape(-1)
                t = ((jj + 0.5) / h).reshape(-1)
                P_loc = c + s[:, None] * U + t[:, None] * V
                P = el.to_model(P_loc)
                tone = np.full(len(P), float(mat.tone))
                tone -= mat.light * float(np.dot(n, L))
                # one soft step across the face toward the light (no pillow: a plain lean, lit side lighter)
                Lp = L - n * float(np.dot(n, L))
                if np.linalg.norm(Lp) > 0.15 and len(P) > 1:
                    pr = (P - P.mean(0)) @ (Lp / np.linalg.norm(Lp))
                    span = float(pr.max() - pr.min())
                    if span > 1e-6:
                        tone -= FACE_LEAN * (pr - pr.min()) / span - FACE_LEAN * 0.5
                if mat.ao:
                    occ = np.zeros(len(P))
                    for dist, wgt in ((0.3, 0.9), (0.75, 0.5)):
                        q = P + n * dist
                        hit = np.zeros(len(P), bool)
                        for o in self.els:
                            if o is el:
                                continue
                            hit |= o.contains(q, eps=0)
                        occ += hit * wgt
                    tone += mat.ao * np.minimum(occ, 1.2)
                tone += self._bevel(el, d, c, U, V, s, t, w, h, n, mat)
                # soft blotches and streaks from smooth fields (no per-texel noise)
                if mat.noise:
                    tone += mat.noise * BLOTCH * (smooth3(P * 0.42 + 5.0) - 0.5) * 2
                if mat.streak:
                    lp = P_loc
                    tone += mat.streak * BLOTCH * (smooth3(np.stack([lp[:, 0] * 1.1 + 2.0, lp[:, 2] * 1.1,
                                                                     lp[:, 1] * 0.16], 1)) - 0.5) * 2
                alt = None
                if mat.pattern is not None:
                    res = mat.pattern(P, n, el, d)
                    if res is not None:
                        dt, alt = res
                        if dt is not None:
                            tone += dt
                cols = np.zeros((len(P), 3))
                altv = np.zeros(len(P), int) if alt is None else np.asarray(alt, int)
                for k, rp in enumerate(ramps):
                    sel = altv == k
                    if not sel.any():
                        continue
                    # ramp index i of the source ramp sits at 2 i on the soft ramp
                    idx = np.floor(tone[sel] * 2.0 + 0.5).astype(int)
                    idx = np.clip(idx, 0, len(rp) - 1)
                    cols[sel] = np.asarray(rp, float)[idx]
                img[y0:y0 + h, x0:x0 + w, :3] = cols.reshape(h, w, 3).astype(np.uint8)
                img[y0:y0 + h, x0:x0 + w, 3] = 255
                img[y0 - 1, x0:x0 + w] = img[y0, x0:x0 + w]
                img[y0 + h, x0:x0 + w] = img[y0 + h - 1, x0:x0 + w]
                img[y0 - 1:y0 + h + 1, x0 - 1] = img[y0 - 1:y0 + h + 1, x0]
                img[y0 - 1:y0 + h + 1, x0 + w] = img[y0 - 1:y0 + h + 1, x0 + w - 1]
        return img

    def paint_dithered(self):
        T = self.T
        img = np.zeros((T, T, 4), np.uint8)
        bayer = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0
        L = self.light_dir
        for el in self.els:
            mat = el.mat
            for d, (x0, y0, w, h) in el.faces.items():
                c, U, V = el.face_geom(d)
                n = el.normal(d)
                ii, jj = np.meshgrid(np.arange(w), np.arange(h))
                s = ((ii + 0.5) / w).reshape(-1)
                t = ((jj + 0.5) / h).reshape(-1)
                P_loc = c + s[:, None] * U + t[:, None] * V
                P = el.to_model(P_loc)
                tone = np.full(len(P), float(mat.tone))
                # baked light: up and toward the light lighter, down darker
                tone -= mat.light * float(np.dot(n, L))
                # contact shadow: other parts close in front of the face
                if mat.ao:
                    occ = np.zeros(len(P))
                    for dist, wgt in ((0.3, 0.9), (0.75, 0.5)):
                        q = P + n * dist
                        hit = np.zeros(len(P), bool)
                        for o in self.els:
                            if o is el:
                                continue
                            hit |= o.contains(q, eps=0)
                        occ += hit * wgt
                    tone += mat.ao * np.minimum(occ, 1.2)
                # bevel highlight / rim on exposed edges
                tone += self._bevel(el, d, c, U, V, s, t, w, h, n, mat)
                # noise
                if mat.noise:
                    tone += mat.noise * (hash3(P * 3.1 + 17.0) - 0.5) * 2
                if mat.streak:
                    lp = P_loc
                    tone += mat.streak * (hash3(np.stack([lp[:, 0] * 4.0, lp[:, 2] * 4.0,
                                                          np.floor(lp[:, 1] / 3.0)], 1)) - 0.5) * 2
                alt = None
                if mat.pattern is not None:
                    res = mat.pattern(P, n, el, d)
                    if res is not None:
                        dt, alt = res
                        if dt is not None:
                            tone += dt
                # dithered quantisation
                bx = (x0 + ii.reshape(-1)) % 4
                by = (y0 + jj.reshape(-1)) % 4
                cols = np.zeros((len(P), 3))
                ramps = [mat.ramp] + list(mat.alts)
                altv = np.zeros(len(P), int) if alt is None else np.asarray(alt, int)
                for k, rp in enumerate(ramps):
                    sel = altv == k
                    if not sel.any():
                        continue
                    idx = np.floor(tone[sel] + bayer[by[sel], bx[sel]]).astype(int)
                    idx = np.clip(idx, 0, len(rp) - 1)
                    cols[sel] = np.asarray(rp, float)[idx]
                img[y0:y0 + h, x0:x0 + w, :3] = cols.reshape(h, w, 3).astype(np.uint8)
                img[y0:y0 + h, x0:x0 + w, 3] = 255
                # 1 px gutter: copy edge texels outward (no bleeding under mipmaps)
                img[y0 - 1, x0:x0 + w] = img[y0, x0:x0 + w]
                img[y0 + h, x0:x0 + w] = img[y0 + h - 1, x0:x0 + w]
                img[y0 - 1:y0 + h + 1, x0 - 1] = img[y0 - 1:y0 + h + 1, x0]
                img[y0 - 1:y0 + h + 1, x0 + w] = img[y0 - 1:y0 + h + 1, x0 + w - 1]
        return img

    def _bevel(self, el, d, c, U, V, s, t, w, h, n, mat):
        out = np.zeros(len(s))
        L = self.light_dir
        Um = el.to_model(c + U) - el.to_model(c)
        Vm = el.to_model(c + V) - el.to_model(c)
        ul, vl = np.linalg.norm(Um), np.linalg.norm(Vm)
        if ul < 1e-6 or vl < 1e-6:
            return out
        ud, vd = Um / ul, Vm / vl
        # (texel mask, outward in-plane direction, sample points just past that border)
        borders = []
        if w >= 3:
            borders.append((s * w < 1, -ud, 0.0, None))
            borders.append((s * w > w - 1, ud, 1.0, None))
        if h >= 3:
            borders.append((t * h < 1, -vd, None, 0.0))
            borders.append((t * h > h - 1, vd, None, 1.0))
        for mask, outdir, su, tv in borders:
            if not mask.any():
                continue
            # is the edge exposed? (nothing continues the surface past it)
            g = np.array([0.2, 0.5, 0.8])
            if su is not None:
                pl = c + su * U + g[:, None] * V
            else:
                pl = c + g[:, None] * U + tv * V
            pm = el.to_model(pl) + outdir * 0.05 - n * 0.05
            cont = np.zeros(3, bool)
            for o in self.els:
                if o is el:
                    continue
                cont |= o.contains(pm, eps=0)
            if cont.sum() >= 2:
                continue
            lit = float(np.dot(outdir, L)) + 0.35 * float(np.dot(n, L))
            if lit > 0.05:
                out[mask] -= mat.hl
            elif lit < -0.25:
                out[mask] += mat.rim
        return out

    # ---- output
    def to_json(self):
        elements = []
        S = 16.0 / self.T
        for el in self.els:
            e = {"from": [r4(v) for v in el.lo], "to": [r4(v) for v in el.hi]}
            if el.angles is not None:
                x, y, z = el.angles
                e["rotation"] = {"origin": [r4(v) for v in el.origin], "x": x, "y": y, "z": z}
            faces = {}
            for d in FACES:
                if d in el.faces:
                    x0, y0, w, h = el.faces[d]
                    faces[d] = {"uv": [r4(x0 * S), r4(y0 * S), r4((x0 + w) * S), r4((y0 + h) * S)],
                                "texture": "#tex"}
            e["faces"] = faces
            if getattr(el.mat, "emit", 0):
                e["light_emission"] = int(max(0, min(15, el.mat.emit)))
            elements.append(e)
        return {
            "textures": {"tex": "bleachmod:item/held/" + self.id, "particle": "bleachmod:item/" + self.id},
            "elements": elements,
            "display": self.display,
        }

    def write(self):
        D = self.layout()
        img = self.paint()
        os.makedirs(TEX_DIR, exist_ok=True)
        Image.fromarray(img, "RGBA").save(os.path.join(TEX_DIR, self.id + ".png"))
        with open(os.path.join(MODEL_DIR, self.id + "_held.json"), "w", newline="\n") as f:
            f.write(compact_json(self.to_json()))
        write_item_definition(self.id)
        return D


# Held models with a second, glowing texture (#fire or #fx). Their 3D model is drawn through the mod's own item model
# type (client/held/GlowingItemModel.java), which shows the faces on that texture at full brightness whichever way
# they face; the plain item shader darkens faces turned from the light. Add an id here when a model gains such a texture.
GLOW_MODELS = {"ryujin_jakka", "senbonzakura", "senbonzakura_kageyoshi", "hakka_no_togame"}


def item_definition(item_id):
    """Trident pattern: sprite for gui/ground/fixed/on_shelf, the 3D model everywhere else."""
    held_type = "bleachmod:glowing_model" if item_id in GLOW_MODELS else "minecraft:model"
    cases = [{"when": SPRITE_CONTEXTS,
              "model": {"type": "minecraft:model", "model": "bleachmod:item/" + item_id}}]
    # An item worn on the head (worn_hollow_mask.py writes item/<id>_worn) keeps its "head" case first.
    if os.path.exists(os.path.join(os.path.dirname(ITEMDEF_DIR), "models", "item", item_id + "_worn.json")):
        cases.insert(0, {"when": "head", "model": {"type": "minecraft:model", "model": "bleachmod:item/" + item_id + "_worn"}})
    return {
        "model": {
            "type": "minecraft:select",
            "property": "minecraft:display_context",
            "cases": cases,
            "fallback": {"type": held_type, "model": "bleachmod:item/" + item_id + "_held"},
        }
    }


def write_item_definition(item_id):
    with open(os.path.join(ITEMDEF_DIR, item_id + ".json"), "w", newline="\n") as f:
        json.dump(item_definition(item_id), f, indent=2)
        f.write("\n")


def r4(v):
    v = round(float(v), 4)
    return int(v) if v == int(v) else v


def compact_json(obj):
    """Indented at the top, one line per element / display entry (readable and diffable)."""
    lines = ["{"]
    lines.append('  "textures": ' + json.dumps(obj["textures"]) + ",")
    lines.append('  "elements": [')
    els = obj["elements"]
    for i, e in enumerate(els):
        lines.append("    " + json.dumps(e, separators=(", ", ": ")) + ("," if i < len(els) - 1 else ""))
    lines.append("  ],")
    lines.append('  "display": {')
    ks = list(obj["display"].keys())
    for i, k in enumerate(ks):
        lines.append('    "%s": %s%s' % (k, json.dumps(obj["display"][k]), "," if i < len(ks) - 1 else ""))
    lines.append("  }")
    lines.append("}")
    return "\n".join(lines) + "\n"


# ----------------------------------------------------------------------------- noise
def hash3(P):
    P = np.asarray(P, float)
    q = np.floor(P)
    v = np.sin(q[:, 0] * 127.1 + q[:, 1] * 311.7 + q[:, 2] * 74.7) * 43758.5453
    return v - np.floor(v)


def smooth3(P):
    """Smooth 3D value noise 0..1 (smoothstep between hash3 lattice values): soft blotches, never speckle."""
    P = np.asarray(P, float)
    i = np.floor(P)
    f = P - i
    f = f * f * (3 - 2 * f)
    out = np.zeros(len(P))
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = ((f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1])
                     * (f[:, 2] if dz else 1 - f[:, 2]))
                out += w * hash3(i + np.array([dx, dy, dz], float))
    return out


# ----------------------------------------------------------------------------- the texture refresh
# Models painted the refreshed way (STYLE.md: soft close shades, crisp edges, no dither, no random noise): the
# held swords (HeldModel), the worn charms (worn_designs.WornModel) and the Shikai / Bankai looks
# (gen_looks.LookModel). Any other subclass keeps the dithered painter: the armour kit, and the Quincy bows
# (quincy_bow.BowModel), which are already flat crisp steps with no light or noise and are drawn through their
# copied <id>_fx atlas.
REFRESH_MODELS = {"HeldModel", "WornModel", "LookModel"}
FACE_LEAN = 0.7          # tone lean across one face toward the light (source-ramp steps, so one soft-ramp step)
BLOTCH = 1.6             # smooth-field amplitude per unit of a material's old noise / streak
DARKEST = 22             # no texel darker than this in every channel (STYLE.md: no pure black outside voids)
_SOFT = {}


def soft_ramp_of(rp):
    """A source ramp (light -> dark) with a midway shade between each neighbouring pair: 2n - 1 close shades,
    so a surface steps through them gently. Shades darker than DARKEST are lifted to it."""
    key = tuple(tuple(int(v) for v in c[:3]) for c in rp)
    if key in _SOFT:
        return _SOFT[key]
    out = []
    for k, c in enumerate(key):
        if k:
            a = key[k - 1]
            out.append(tuple(int(round((a[j] + c[j]) / 2.0)) for j in range(3)))
        out.append(c)
    lifted = []
    for c in out:
        m = max(c)
        if m < DARKEST:
            c = tuple(min(255, v + DARKEST - m) for v in c)
        lifted.append(c)
    _SOFT[key] = lifted
    return lifted


# ----------------------------------------------------------------------------- grip anchoring
# Where vanilla puts the hand on a handheld sprite: handle pixels around (3.5, 12.5) of 16, which is
# model point (3.5, 3.5, 8). We place our grip point at the same spot in the hand frame, so the
# fist closes on our hilt whatever rotation and scale we choose.
VANILLA_GRIP = np.array([3.5, 3.5, 8.0])
VANILLA_HANDHELD = {
    "thirdperson_righthand": ((0, -90, 55), (0, 4.0, 0.5), 0.85),
    "firstperson_righthand": ((0, -90, 25), (1.13, 3.2, 1.13), 0.68),
}


def hand_point(ctx):
    rot, tr, sc = VANILLA_HANDHELD[ctx]
    R = transform_matrix(*rot)
    return np.asarray(tr, float) / 16.0 + R @ (sc * (VANILLA_GRIP / 16.0 - 0.5))


def anchored(model, ctx, rotation, scale, grip, nudge=(0, 0, 0)):
    """Display entry whose `grip` model point lands where vanilla's sword grip lands.

    Pass the RIGHT-hand rotation (x, y, z) for both hands. A *_lefthand entry is written so the left hand shows the
    mirror image of the right hand (edge toward the same side, guard at the same end, curve the same way, the flat
    facing the camera in first person), using a proper rotation: the model is turned over its thickness (local Z,
    symmetric for blades) instead of being reflected, since an item transform cannot reflect without turning the faces
    inside out. ItemTransform.apply(leftHand = true) negates rotation y, z and translation x, so the applied left
    rotation is Rx(x) Ry(180 - y) Rz(z) = M R Ry(180)-on-the-model when the entry holds (x, y - 180, -z), and the
    applied translation is the mirror of the right one. A grip off the model's mid-thickness (z != 8) gets the
    matching translation correction.
    """
    base = "thirdperson_righthand" if ctx.startswith("thirdperson") else "firstperson_righthand"
    Fp = hand_point(base)
    R = transform_matrix(*rotation)
    g = np.asarray(grip, float) / 16.0 - 0.5
    T = Fp - R @ (scale * g)
    T = T * 16.0 + np.asarray(nudge, float)
    if ctx.endswith("lefthand"):
        T = T + 16.0 * (R @ (scale * np.array([0.0, 0.0, 2.0 * g[2]])))
        rotation = (rotation[0], rotation[1] - 180.0, -rotation[2])
    model.set_display(ctx, rotation, T, scale)


# ----------------------------------------------------------------------------- true scale
# Overall length in metres (1 block = 1 m; the player is 1.8 m), pommel to tip, of every held weapon in
# THIRD PERSON. One table, tuned against the wielder's proportions in the anime. sword_display() turns a
# length into the display scale. The player model is 32 px = 2 blocks before the entity scale 0.9375; we read
# those 2 blocks as 1.8 m, so in the same frame: length_m = (model span along Y in units) * scale / 16 * M_PER_BLOCK.
LENGTHS = {
    # Ichigo
    "zanpakuto_sealed": 1.05,         # ordinary katana: blade ~0.72, grip ~0.27
    "zangetsu": 1.78,                 # cleaver as tall as Ichigo, ~0.3 m wide
    "tensa_zangetsu": 1.35,           # long black daito, manji guard, short chain
    # Toshiro
    "hyorinmaru_sealed": 1.2,         # long katana carried on his back
    "hyorinmaru": 1.25,               # chain and crescent extra (measured on the sword only)
    "daiguren_hyorinmaru": 1.3,       # the sword; the ice wings and claw are extra
    # Rukia
    "sode_no_shirayuki_sealed": 1.0,
    "sode_no_shirayuki": 1.05,        # ribbon extra
    "hakka_no_togame": 1.05,
    # Byakuya
    "senbonzakura_sealed": 1.0,
    "senbonzakura": 1.0,              # hilt + stub + the petal cloud where the blade was
    "senbonzakura_kageyoshi": 1.0,
    # Renji
    "zabimaru_sealed": 1.0,
    "zabimaru": 1.4,                  # six-segment whip sword
    "hihio_zabimaru": 1.9,            # the bone snake's head section, huge
    # Yamamoto
    "ryujin_jakka_sealed": 1.35,      # walking staff, chest height on him
    "ryujin_jakka": 1.1,              # the flames are extra
    "zanka_no_tachi": 1.0,
    # Gin
    "shinso_sealed": 0.6,             # wakizashi
    "shinso": 0.6,
    "kamishini_no_yari": 0.6,
    # Urahara
    "benihime_sealed": 0.95,          # cane with a crook handle
    "benihime": 1.0,
    "benihime_aratame": 1.0,
    # Soi Fon
    "suzumebachi_sealed": 0.55,       # short wakizashi
    "suzumebachi": 0.38,              # gauntlet + stinger, fist to stinger point
    "jakuho_raikoben": 2.1,           # the missile launcher over the whole arm
    # other blades
    "asauchi": 1.0,
    "bokken": 1.0,
    "seele_schneider": 0.95,          # Quincy hilt + reishi blade
    "sekkiseki_dagger": 0.36,
    "bone_knife": 0.32,
}
M_PER_BLOCK = 0.9        # a 1.8 m player is 2 model blocks tall (32 px)
FP_SHRINK = 0.9          # first person: vanilla's 0.68 / 0.85
FP_MIN, FP_MAX0, FP_MAX_K = 10.0, 14.0, 0.25   # on-screen span limits in scaled units (see fp_span)


def extent_y(model):
    lo, hi = np.inf, -np.inf
    for el in model.els:
        c = np.array([[x, y, z] for x in (el.lo[0], el.hi[0]) for y in (el.lo[1], el.hi[1])
                      for z in (el.lo[2], el.hi[2])])
        ys = el.to_model(c)[:, 1]
        lo, hi = min(lo, ys.min()), max(hi, ys.max())
    return lo, hi


def true_scale(model, span=None, length=None):
    y0, y1 = span if span else extent_y(model)
    L = LENGTHS[model.id] if length is None else length
    return 16.0 * L / M_PER_BLOCK / (y1 - y0), (y1 - y0)


def fp_span(tp_span):
    """First person on-screen span (scaled model units): big swords still look big, but never cover the screen;
    small blades stay readable."""
    return max(FP_MIN, min(FP_SHRINK * tp_span, FP_MAX0 + FP_MAX_K * tp_span))


def sword_display(model, grip, tp_rot=(0, 90, -10), fp_rot=(0, 90, 20), span=None, length=None,
                  tp_nudge=(0, 0, 0), fp_nudge=(0, 0, 0), fp_scale=None):
    """Third person at true scale (LENGTHS), first person with its own scale (fp_span), both hands."""
    s, units = true_scale(model, span, length)
    fs = fp_scale if fp_scale is not None else fp_span(units * s) / units
    model.true_length = units * s / 16.0 * M_PER_BLOCK
    for side in ("right", "left"):
        anchored(model, "thirdperson_%shand" % side, tp_rot, s, grip, nudge=tp_nudge)
        anchored(model, "firstperson_%shand" % side, fp_rot, fs, grip, nudge=fp_nudge)
    return s, fs


# ----------------------------------------------------------------------------- worn on the arm
# Gauntlets and arm cannons are modelled in the ARM frame instead of being anchored at a sword grip:
# with display scale 1 and no rotation, one model unit is one pixel of the player's arm. Derived from the 26.3
# third-person chain (ItemInHandLayer rotX(-90) rotY(180) translate(+-1, 2, -10)/16): item space (x, y, z) maps
# to arm space (-x, -z, -y), so in the model
#   +Y  = forward (out of the front of the fist),  +Z = up the arm toward the shoulder,  X = across the arm,
# and with ARM_TRANSLATION the fist's centre (arm pixel (-1, 8.5, 0) from the shoulder pivot) is model (8, 8, 8);
# the arm box occupies x 6..10, y 6..10, z 6.5..18.5. Symmetric in X, so the left hand needs no extra turn.
ARM_FIST = (8.0, 8.0, 8.0)
ARM_TRANSLATION = (0.0, -2.0, 1.5)


def arm_display(model, fp_rot, fp_scale, fp_nudge=(0, 0, 0), fp_grip=ARM_FIST):
    for side in ("right", "left"):
        model.set_display("thirdperson_%shand" % side, (0, 0, 0), ARM_TRANSLATION, 1.0)
        anchored(model, "firstperson_%shand" % side, fp_rot, fp_scale, fp_grip, nudge=fp_nudge)


# ----------------------------------------------------------------------------- validation
def validate(item_id):
    """Parse the written files and check every rule the 26.3 loader enforces."""
    errs = []
    mp = os.path.join(MODEL_DIR, item_id + "_held.json")
    with open(mp) as f:
        m = json.load(f)
    with open(os.path.join(ITEMDEF_DIR, item_id + ".json")) as f:
        idef = json.load(f)
    for ref in _model_refs(idef["model"]):
        ns, path = ref.split(":")
        if not os.path.exists(os.path.join(ASSETS, "models", path + ".json")):
            errs.append("missing model " + ref)
    for k, ref in m["textures"].items():
        ns, path = ref.split(":")
        if not os.path.exists(os.path.join(ASSETS, "textures", path + ".png")):
            errs.append("missing texture %s=%s" % (k, ref))
    tex = Image.open(os.path.join(TEX_DIR, item_id + ".png"))
    frames = {}          # texture key -> alpha of each animation frame (only for faces not on #tex)
    for i, e in enumerate(m["elements"]):
        for key in ("from", "to"):
            if any(v < MIN_EXTENT or v > MAX_EXTENT for v in e[key]):
                errs.append("element %d %s out of range %s" % (i, key, e[key]))
        if any(a > b for a, b in zip(e["from"], e["to"])):
            errs.append("element %d from > to" % i)
        if not e["faces"]:
            errs.append("element %d has no faces" % i)
        for d, fc in e["faces"].items():
            if d not in FACES:
                errs.append("bad face " + d)
            if fc["texture"][1:] not in m["textures"]:
                errs.append("face texture %s unresolved" % fc["texture"])
            u0, v0, u1, v1 = fc["uv"]
            if not (0 <= u0 <= 16 and 0 <= u1 <= 16 and 0 <= v0 <= 16 and 0 <= v1 <= 16):
                errs.append("uv out of range in element %d" % i)
            key = fc["texture"][1:]
            if key != "tex" and key in m["textures"]:
                # another texture (an animated strip, a cutout sheet): judge the face against that texture.
                # Cutout faces may be clear (in some frames, or in all: the loader accepts that), but their
                # alpha must stay 0/255 or the quad is baked translucent.
                if key not in frames:
                    frames[key] = texture_frames(m["textures"][key])
                fa = frames[key]
                if fa is None:
                    continue
                S = fa.shape[2] / 16.0
                x0, x1 = sorted((int(round(u0 * S)), int(round(u1 * S))))
                y0, y1 = sorted((int(round(v0 * S)), int(round(v1 * S))))
                a = fa[:, y0:y1, x0:x1]
                if a.size == 0:
                    errs.append("face %s of element %d has an empty uv on #%s" % (d, i, key))
                elif not np.isin(a, (0, 255)).all():
                    errs.append("face %s of element %d samples translucent texels of #%s" % (d, i, key))
                continue
            # texels under the face must be opaque
            S = tex.size[0] / 16.0
            x0, y0, x1, y1 = int(round(u0 * S)), int(round(v0 * S)), int(round(u1 * S)), int(round(v1 * S))
            a = np.asarray(tex)[y0:y1, x0:x1, 3]
            if a.size == 0 or a.min() < 255:
                errs.append("face %s of element %d samples transparent texels" % (d, i))
        if "light_emission" in e and not (isinstance(e["light_emission"], int) and 0 <= e["light_emission"] <= 15):
            errs.append("element %d light_emission must be an int 0..15" % i)
        if "rotation" in e:
            r = e["rotation"]
            if not ({"x", "y", "z"} & set(r)) and not ({"axis", "angle"} <= set(r)):
                errs.append("element %d rotation incomplete" % i)
    for ctx, d in m.get("display", {}).items():
        if any(abs(v) > MAX_TRANSLATION for v in d.get("translation", [0, 0, 0])):
            errs.append("translation clamps in " + ctx)
        if any(abs(v) > MAX_SCALE for v in d.get("scale", [1, 1, 1])):
            errs.append("scale clamps in " + ctx)
    return errs, len(m["elements"])


def texture_rgba(ref, frame=0):
    """RGBA array of one frame of a bleachmod texture reference ("bleachmod:item/held/x"), or None if missing.
    A texture with a .mcmeta animation is a vertical strip of square frames (AnimationMetadataSection)."""
    path = os.path.join(ASSETS, "textures", ref.split(":")[1] + ".png")
    if not os.path.exists(path):
        return None
    img = np.asarray(Image.open(path).convert("RGBA"))
    if os.path.exists(path + ".mcmeta"):
        W = img.shape[1]
        n = max(1, img.shape[0] // W)
        return img[(frame % n) * W:(frame % n + 1) * W]
    return img


def texture_frames(ref):
    """Alpha of every animation frame of a texture reference: (frames, H, W), or None if missing."""
    path = os.path.join(ASSETS, "textures", ref.split(":")[1] + ".png")
    if not os.path.exists(path):
        return None
    a = np.asarray(Image.open(path).convert("RGBA"))[..., 3]
    if os.path.exists(path + ".mcmeta"):
        W = a.shape[1]
        return a[:(a.shape[0] // W) * W].reshape(-1, W, W)
    return a[None]


def _model_refs(node):
    out = []
    if isinstance(node, dict):
        if node.get("type") == "minecraft:model":
            out.append(node["model"])
        for v in node.values():
            out += _model_refs(v)
    elif isinstance(node, list):
        for v in node:
            out += _model_refs(v)
    return out
