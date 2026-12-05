"""High-detail repaint of a generated mob texture.

Usage:  python ModSource/tools/models/hd_paint.py [ids] [--k 3]     previews only: tools/preview/hd/<id>.png
        python ModSource/tools/models/hd_paint.py --write [ids]     textures into the mod (models untouched)
geo.Model.paint() calls factor() and paint_hd() for the mobs in HD_MOBS, so generate.py keeps them high-detail.

How it differs from the normal painter (geo.shade_face / sculpt.paint_soft):
  * same model, same UV layout: each face is painted K times finer and the picture is K times larger.
    GeckoLib divides UVs by the size written in the .geo.json, so the model file does not change.
  * shading is worked out in model space, not per cube: light from the face's true direction, a height
    gradient, and soft shadow wherever another cube stands close (creases, armpits, under plates).
    Cubes are no longer outlined one by one.
  * surface patterns (blotches, pores, cracks, strands) are 3D noise read at each texel's position in the
    model, so they run on across neighbouring cubes instead of restarting on each one.
  * colours are blended along the material's ramp, not snapped to its four steps.
  * everything a mob script draws itself (eyes, teeth lines, markings, cut-outs, glow) is kept: it is found
    by comparing the normal painter's result with and without those drawings, and laid over the new paint.
Deterministic.
"""
import os
import re
import sys
import zlib

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import geo  # noqa: E402
from preview import rot_file, tr  # noqa: E402

OUT = os.path.join(geo.TOOLS, "preview", "hd")

# ----------------------------------------------------------------------------- tuning
AO_RADII = ((1.0, 0.35), (4.0, 0.65))    # (reach in model pixels, weight)
AO_STRENGTH = 0.55                        # how far full occlusion pulls the tone down
GROUND_SHADE = 0.08                       # darkening of the lowest part of the model
FACE_GRAD = 0.20                          # light-to-dark run down each side face
BLOTCH = 0.10                             # large soft patches of tone
CHUNK = 0.055                             # crisp 2x2-texel mottling
GRAIN = 0.022                             # per-texel grain
HUE_SWING = 16.0                          # degrees the hue wanders across a surface
TONE_STEP = 0.25                          # tones are snapped to this fraction of a ramp step and dithered
EDGE_LIGHT = 0.10                         # lit upper edge of an exposed side face
EDGE_DARK = 0.06                          # shaded lower edge
EDGE_WIDTH = 0.5                          # width of those edges in model pixels

BAYER4 = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + 0.5) / 16.0


# ----------------------------------------------------------------------------- noise in model space
def _hash(ix, iy, iz, seed):
    v = (ix.astype(np.uint64) * np.uint64(374761393) + iy.astype(np.uint64) * np.uint64(668265263)
         + iz.astype(np.uint64) * np.uint64(2246822519) + np.uint64(seed & 0xFFFFFFFF)) & np.uint64(0xFFFFFFFF)
    v = ((v ^ (v >> np.uint64(13))) * np.uint64(1274126177)) & np.uint64(0xFFFFFFFF)
    v = v ^ (v >> np.uint64(16))
    return (v & np.uint64(0xFFFF)).astype(np.float64) / 32767.5 - 1.0


def vnoise(P, freq, seed):
    """Smooth value noise in [-1, 1] at points P (..., 3); freq may be a number or one per axis."""
    q = P * np.asarray(freq, dtype=np.float64)
    i = np.floor(q)
    f = q - i
    f = f * f * (3.0 - 2.0 * f)
    i = i.astype(np.int64)
    out = 0.0
    for dx in (0, 1):
        wx = f[..., 0] if dx else 1.0 - f[..., 0]
        for dy in (0, 1):
            wy = f[..., 1] if dy else 1.0 - f[..., 1]
            for dz in (0, 1):
                wz = f[..., 2] if dz else 1.0 - f[..., 2]
                out = out + wx * wy * wz * _hash(i[..., 0] + dx, i[..., 1] + dy, i[..., 2] + dz, seed)
    return out


def fbm(P, freq, seed, octaves=3):
    out, amp, tot = 0.0, 1.0, 0.0
    for o in range(octaves):
        out = out + amp * vnoise(P, np.asarray(freq, dtype=np.float64) * (2 ** o), seed + 101 * o)
        tot += amp
        amp *= 0.5
    return out / tot


def worley(P, size, seed):
    """Cells in model space. Returns (edge, tone, lift): edge = distance to the cell border in cells
    (0 on the border), tone = one random value per cell in [-1, 1], lift = how far above the cell's
    middle the point is (for a lit upper half)."""
    q = P / np.asarray(size, dtype=np.float64)
    base = np.floor(q).astype(np.int64)
    f1 = np.full(q.shape[:-1], 9.0)
    f2 = np.full(q.shape[:-1], 9.0)
    tone = np.zeros(q.shape[:-1])
    lift = np.zeros(q.shape[:-1])
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                cx, cy, cz = base[..., 0] + dx, base[..., 1] + dy, base[..., 2] + dz
                fp = np.stack([cx + 0.5 + 0.4 * _hash(cx, cy, cz, seed + 1),
                               cy + 0.5 + 0.4 * _hash(cx, cy, cz, seed + 2),
                               cz + 0.5 + 0.4 * _hash(cx, cy, cz, seed + 3)], axis=-1)
                d = np.linalg.norm(q - fp, axis=-1)
                closer = d < f1
                f2 = np.where(closer, f1, np.minimum(f2, d))
                tone = np.where(closer, _hash(cx, cy, cz, seed + 4), tone)
                lift = np.where(closer, q[..., 1] - fp[..., 1], lift)
                f1 = np.where(closer, d, f1)
    return (f2 - f1), tone, lift


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def line(n, width):
    """Hard line along the zero crossing of a noise field (1 on the line, else 0)."""
    return (np.abs(n) < width).astype(np.float64)


def detail(style, P, seed, mat):
    """Tone offset of the surface pattern at model-space points P. Patterns are hard-edged on purpose:
    at this texel size soft noise only reads as blur."""
    dv = getattr(mat, "mottle", 0.0) * fbm(P, 1 / 6.0, seed + 7)
    if style in ("hide", "scale"):
        edge, tone, lift = worley(P, 1.7, seed)                                           # skin plates
        dv = dv + 0.07 * tone
        dv = dv - 0.17 * (edge < 0.10)                                                    # dark seams
        dv = dv + 0.07 * ((lift > 0.12) & (edge >= 0.10))                                 # lit upper half
        spots = vnoise(P, 1 / 2.2, seed + 1)
        dv = dv - 0.10 * (spots > 0.42) + 0.06 * (spots < -0.5)                           # blotches
        dv = dv - 0.12 * line(vnoise(P * (1.0, 2.6, 1.0), 1 / 2.0, seed + 5), 0.07)       # wrinkles
    elif style in ("ivory", "bone"):
        stain = fbm(P, 1 / 3.0, seed + 9)
        dv = dv - 0.07 * (stain > 0.18) - 0.06 * (stain > 0.42)                           # stains, two tones
        n = vnoise(P, 1 / 2.8, seed + 1)
        where = vnoise(P, 1 / 6.0, seed + 2) > -0.15
        dv = dv - 0.34 * line(n, 0.045) * where                                           # cracks
        dv = dv + 0.08 * ((n > 0.045) & (n < 0.11)) * where                               # their lit lip
        pit = vnoise(P, 1.4, seed + 6)
        dv = dv - 0.12 * (pit > 0.72) + 0.04 * (pit < -0.78)                              # pits and nicks
    elif style in ("shag", "fur", "hair"):
        strand = vnoise(P * (3.0, 0.28, 3.0), 1.0, seed)
        dv = dv + 0.09 * np.sign(strand) * (np.abs(strand) > 0.18)                        # light / dark locks
        dv = dv - 0.14 * (vnoise(P * (3.6, 0.22, 3.6), 1.0, seed + 1) > 0.5)              # gaps between tufts
        dv = dv + 0.05 * fbm(P, 1 / 4.0, seed + 2)
    elif style in ("robe", "cloth"):
        fold = vnoise(P * (0.55, 0.06, 0.55), 1.0, seed)
        dv = dv + 0.12 * fold - 0.10 * (fold < -0.45) + 0.06 * (fold > 0.5)               # folds and creases
        dv = dv - 0.05 * line(vnoise(P * (0.5, 0.05, 0.5), 1.0, seed + 3), 0.03)
        weave = (np.floor(P[..., 1] * 3.0).astype(np.int64) % 2) * 0.02
        dv = dv + weave
    elif style in ("memb", "membrane"):
        dv = dv + 0.14 * line(vnoise(P, 1 / 3.0, seed), 0.03) + 0.04 * fbm(P, 1 / 4.0, seed + 1)
    else:   # soft, smooth, plain, plate, sand and anything new
        edge, tone, lift = worley(P, 2.4, seed)
        dv = dv + 0.04 * tone - 0.05 * (edge < 0.06)
        dv = dv + 0.04 * fbm(P, 1 / 4.0, seed + 1)
    return dv


def hue_turn(rgb, degrees):
    """Rotate colours about the grey axis by a per-texel angle (degrees)."""
    th = np.radians(degrees)[..., None]
    k = 1.0 / np.sqrt(3.0)
    dot = rgb.sum(axis=-1, keepdims=True) * k
    cross = k * np.stack([rgb[..., 2] - rgb[..., 1], rgb[..., 0] - rgb[..., 2], rgb[..., 1] - rgb[..., 0]], axis=-1)
    return rgb * np.cos(th) + cross * np.sin(th) + k * dot * (1.0 - np.cos(th))


# ----------------------------------------------------------------------------- geometry in model space
def bone_mats(m):
    mats = {}

    def mat(name):
        if name not in mats:
            b = m.bones[name]
            M = mat(b.parent) if b.parent else np.eye(4)
            if b.rot and any(b.rot):
                piv = np.array(b.pivot, dtype=float)
                M = M @ tr(piv) @ rot_file(b.rot) @ tr(-piv)
            mats[name] = M
        return mats[name]
    for n in m.order:
        mat(n)
    return mats


class Box:
    """One cube in model space (rest pose)."""

    def __init__(self, c, M):
        inf = c.inflate or 0.0
        self.lo = np.array(c.o, dtype=float) - inf
        self.hi = np.array(c.o, dtype=float) + np.array(c.s, dtype=float) + inf
        if c.rot and any(c.rot):
            piv = np.array(c.piv if c.piv is not None else [c.o[i] + c.s[i] / 2 for i in range(3)], dtype=float)
            M = M @ tr(piv) @ rot_file(c.rot) @ tr(-piv)
        self.M = M
        self.inv = np.linalg.inv(M)
        self.half = (self.hi - self.lo) / 2
        self.mid = (self.hi + self.lo) / 2
        self.centre = (M @ np.append(self.mid, 1.0))[:3]
        self.radius = float(np.linalg.norm(self.half))

    def corners(self, face):
        (x0, y0, z0), (x1, y1, z1) = self.lo, self.hi
        return {
            "north": ((x0, y1, z0), (x1, y1, z0), (x0, y0, z0)),
            "south": ((x1, y1, z1), (x0, y1, z1), (x1, y0, z1)),
            "east": ((x0, y1, z1), (x0, y1, z0), (x0, y0, z1)),
            "west": ((x1, y1, z0), (x1, y1, z1), (x1, y0, z0)),
            "up": ((x0, y1, z1), (x1, y1, z1), (x0, y1, z0)),
            "down": ((x0, y0, z0), (x1, y0, z0), (x0, y0, z1)),
        }[face]

    def sdf(self, Q):
        """Signed distance from model-space points Q (n, 3) to this box."""
        q = Q @ self.inv[:3, :3].T + self.inv[:3, 3]
        p = np.abs(q - self.mid) - self.half
        return np.linalg.norm(np.maximum(p, 0.0), axis=-1) + np.minimum(p.max(axis=-1), 0.0)


NORMALS = {"north": (0, 0, -1), "south": (0, 0, 1), "east": (-1, 0, 0), "west": (1, 0, 0), "up": (0, 1, 0),
           "down": (0, -1, 0)}


def face_points(box, face, W, H):
    tl, trr, bl = [np.array(p, dtype=float) for p in box.corners(face)]
    u = (np.arange(W) + 0.5) / W
    v = (np.arange(H) + 0.5) / H
    L = tl[None, None, :] + u[None, :, None] * (trr - tl)[None, None, :] + v[:, None, None] * (bl - tl)[None, None, :]
    P = L @ box.M[:3, :3].T + box.M[:3, 3]
    N = box.M[:3, :3] @ np.array(NORMALS[face], dtype=float)
    return P, N / max(1e-9, np.linalg.norm(N))


def occlusion(P, N, boxes, self_i, centres, radii):
    """0 = open, 1 = buried: how much nearby cubes close in on each point."""
    flat = P.reshape(-1, 3)
    mid = flat.mean(axis=0)
    reach = float(np.linalg.norm(flat - mid, axis=1).max()) + AO_RADII[-1][0] + 0.5
    near = np.nonzero(np.linalg.norm(centres - mid, axis=1) < radii + reach)[0]
    ao = np.zeros(len(flat))
    for r, wgt in AO_RADII:
        Q = flat + N * r
        best = np.full(len(flat), r)
        for j in near:
            if j != self_i:
                best = np.minimum(best, boxes[j].sdf(Q))
        ao += wgt * np.clip(1.0 - best / r, 0.0, 1.0)
    return ao.reshape(P.shape[:2])


# ----------------------------------------------------------------------------- colour
def ramp_colour(ramp, v):
    """Blend along edge, dark, base, light. v = 0.6 is the base colour (as in sculpt._ramp_pixels)."""
    p = np.clip(v * (2.0 / 0.6), 0.0, 3.0)
    lo = np.minimum(np.floor(p).astype(int), 2)
    f = (p - lo)[..., None]
    pal = np.array([c[:3] for c in ramp], dtype=np.float64)
    return pal[lo] * (1 - f) + pal[lo + 1] * f


def upscale_mask(mask, K):
    """Boolean mask K times larger with rounded instead of stair-stepped edges."""
    if not mask.any():
        return np.zeros((mask.shape[0] * K, mask.shape[1] * K), dtype=bool)
    pad = np.pad(mask, 1).astype(np.uint8) * 255
    big = Image.fromarray(pad, "L").resize((pad.shape[1] * K, pad.shape[0] * K), Image.BICUBIC)
    return (np.asarray(big)[K:-K, K:-K] >= 128)


def spread(rgba, mask):
    """Copy drawn colours one texel outward so the rounded mask never picks an undrawn neighbour."""
    out = rgba.copy()
    done = mask.copy()
    h, w = mask.shape
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx == 0 and dy == 0:
                continue
            ys0, ys1 = max(0, dy), min(h, h + dy)
            xs0, xs1 = max(0, dx), min(w, w + dx)
            src = mask[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]
            dst = ~done[ys0:ys1, xs0:xs1] & src
            out[ys0:ys1, xs0:xs1][dst] = rgba[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx][dst]
            done[ys0:ys1, xs0:xs1] |= dst
    return out


def nearest(a, K):
    return np.repeat(np.repeat(a, K, axis=0), K, axis=1)


# ----------------------------------------------------------------------------- limbs
LIMB = re.compile(r"(leg|arm|tail|wing|finger|tentacle|tendril|whip)")
LIMB_FADE = 0.20          # how much darker a limb is at its tip than at its root
GLOSS = 0.24              # lit streak along a glossy limb
RING_DARK, RING_LIGHT = 0.15, 0.06
GRIME = 0.17              # shadow gathered round eye sockets and mouths on a mask
GRIME_REACH = 1.5         # model pixels


def limb_table(m, mats, cubes, boxes):
    """bone name -> (root point in model space, limb length) for every bone of a limb chain."""
    root_of = {}
    for n in m.order:
        if LIMB.search(n):
            r = n
            while m.bones[r].parent and LIMB.search(m.bones[r].parent):
                r = m.bones[r].parent
            root_of[n] = r
    point, length = {}, {}
    for r in set(root_of.values()):
        b = m.bones[r]
        M = mats[b.parent] if b.parent else np.eye(4)
        point[r] = (M @ np.append(np.array(b.pivot, dtype=float), 1.0))[:3]
        length[r] = 1e-6
    for c, bx in zip(cubes, boxes):
        r = root_of.get(c.bone.name)
        if r is None:
            continue
        for x in (bx.lo[0], bx.hi[0]):
            for y in (bx.lo[1], bx.hi[1]):
                for z in (bx.lo[2], bx.hi[2]):
                    w = (bx.M @ np.array([x, y, z, 1.0]))[:3]
                    length[r] = max(length[r], float(np.linalg.norm(w - point[r])))
    return {n: (point[r], length[r]) for n, r in root_of.items()}


def long_axis(box, face):
    """For a long thin cube: ('u' or 'v', aspect) if the face runs along its long axis, else None."""
    order = np.argsort(box.half)
    if box.half[order[1]] <= 0 or box.half[order[2]] / max(box.half[order[1]], 1e-6) < 2.2:
        return None
    tl, trr, bl = [np.array(p, dtype=float) for p in box.corners(face)]
    if int(np.argmax(np.abs(trr - tl))) == order[2]:
        return "u"
    if int(np.argmax(np.abs(bl - tl))) == order[2]:
        return "v"
    return None


def nearness(P, boxes, idx, reach):
    """1 at the surface of the nearest listed box, 0 from `reach` model pixels away."""
    flat = P.reshape(-1, 3)
    best = np.full(len(flat), reach)
    mid = flat.mean(axis=0)
    span = float(np.linalg.norm(flat - mid, axis=1).max())
    for j in idx:
        if np.linalg.norm(boxes[j].centre - mid) < boxes[j].radius + span + reach:
            best = np.minimum(best, np.maximum(boxes[j].sdf(flat), 0.0))
    return np.clip(1.0 - best / reach, 0.0, 1.0).reshape(P.shape[:2])


# ----------------------------------------------------------------------------- markings, per mob
# In a rollout these would live in each mob's own script (m.params). mark(P, N, bone, material, along) returns a
# tone offset; `along` is the distance from the limb's root in model pixels (None off a limb).
def marks_hexapodus(P, N, bone, mat, along):
    if mat in ("skin", "skin_dk") and bone in ("abdomen", "body") and N[1] > -0.3:
        band = np.sin(2 * np.pi * (P[..., 2] + 0.5 * np.abs(P[..., 0])) / 2.6)           # chevron bands
        return -0.17 * (band > 0.45) + 0.08 * ((band > 0.2) & (band <= 0.45)) + 0.09 * (np.abs(P[..., 0]) < 0.5)
    return 0.0


def marks_acidwire(P, N, bone, mat, along):
    if mat == "belly":                                                                    # belly scutes
        ph = np.mod(P[..., 1], 1.3)
        return -0.22 * (ph < 0.2) + 0.07 * ((ph >= 0.2) & (ph < 0.42))
    if mat in ("scale", "scale_dk") and (bone == "body" or bone.startswith("tail")):       # dark saddles
        run = along if along is not None else P[..., 1]
        s = np.sin(2 * np.pi * run / 5.0 + 0.6 * np.sin(P[..., 0] * 0.9))
        return -0.19 * (s > 0.35) + 0.08 * ((s > 0.2) & (s <= 0.35))
    return 0.0


def marks_default(P, N, bone, mat, along):
    """Any mob without its own entry: plates across whatever its script calls the belly."""
    if mat == "belly":
        run = along if along is not None else P[..., 1]
        ph = np.mod(run, 1.3)
        return -0.20 * (ph < 0.2) + 0.07 * ((ph >= 0.2) & (ph < 0.42))
    return 0.0


def marks_runuganga(P, N, bone, mat, along):
    """Sand laid down in layers: dark bedding lines with a pale band under each, on the upright faces."""
    if mat in ("sand", "sand2") and abs(N[1]) < 0.7:
        ph = np.mod(P[..., 1] + 2.4 * vnoise(P * (1.0, 0.0, 1.0), 1 / 14.0, 901), 6.5)
        return -0.15 * (ph < 0.8) + 0.06 * ((ph >= 0.8) & (ph < 2.2))
    return 0.0


def marks_hooleer(P, N, bone, mat, along):
    """Tar: wet lit runs down the sides and dull patches between them."""
    if mat in ("tar", "tar2") and abs(N[1]) < 0.7:
        Q = P * (0.36, 0.05, 0.36)
        run = line(vnoise(Q, 1 / 1.5, 77), 0.07)
        return 0.20 * run - 0.09 * (vnoise(Q, 1 / 2.6, 78) > 0.3) * (1.0 - run)
    return 0.0


def marks_shrieker(P, N, bone, mat, along):
    """Veins across the wing skin."""
    if mat == "memb":
        n = vnoise(P, 1 / 2.4, 91)
        return -0.17 * line(n, 0.06) + 0.06 * ((n > 0.06) & (n < 0.14))
    return marks_default(P, N, bone, mat, along)


def seg(P, a, b):
    """Distance in the XY plane (model pixels) from points P to the line from a to b."""
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    t = np.clip(((P[..., 0] - ax) * dx + (P[..., 1] - ay) * dy) / (dx * dx + dy * dy), 0.0, 1.0)
    return np.hypot(P[..., 0] - (ax + t * dx), P[..., 1] - (ay + t * dy))


BLACK_INK = (22, 18, 24)


def ink_horned(P, N, bone, mat):
    """The black lines that run from the Hollow hole to the shoulders and down the flanks, front and back."""
    if bone == "body" and mat == "skin" and abs(N[2]) > 0.7:
        d = np.full(P.shape[:-1], 9.0)
        for sx in (-1.0, 1.0):
            d = np.minimum(d, seg(P, (sx * 1.3, 24.7), (sx * 4.9, 27.7)))
            d = np.minimum(d, seg(P, (sx * 1.3, 22.6), (sx * 3.9, 15.6)))
            d = np.minimum(d, seg(P, (sx * 3.9, 15.6), (sx * 2.2, 12.6)))
        return [(d < 0.34, BLACK_INK)]
    if bone.startswith(("arm_", "leg_")) and bone.endswith("_lower") and mat == "skin" and abs(N[1]) < 0.5:
        y0 = 20.3 if bone.startswith("arm_") else 5.2          # one black band above each red cuff
        return [(np.abs(P[..., 1] - y0) < 0.36, BLACK_INK)]
    return []


def ink_ulquiorra(P, N, bone, mat):
    """Black runs dripping from the Hollow hole down the chest."""
    if bone == "body" and mat in ("white", "shade") and N[2] < -0.5:
        m = np.zeros(P.shape[:-1], dtype=bool)
        for x, low, w in ((-0.7, 20.4, 0.17), (0.0, 17.6, 0.2), (0.62, 21.6, 0.15)):
            m |= (np.abs(P[..., 0] - x) < w) & (P[..., 1] < 24.1) & (P[..., 1] > low)
        return [(m, (14, 12, 16))]
    return []


def marks_ulquiorra(P, N, bone, mat, along):
    if mat == "memb":                                                                    # veins in the wing skin
        n = vnoise(P, 1 / 2.6, 93)
        return -0.20 * line(n, 0.06) + 0.07 * ((n > 0.06) & (n < 0.14))
    if mat == "white" and bone == "body" and N[2] < -0.5:                                # the lines of the chest
        rib = np.mod(P[..., 1], 1.9) < 0.22
        return -0.10 * rib * (np.abs(P[..., 0]) > 0.9) * (P[..., 1] < 22.5) - 0.10 * (np.abs(P[..., 0]) < 0.16)
    return 0.0


def marks_white(P, N, bone, mat, along):
    if mat == "black" and bone == "body" and abs(N[1]) < 0.5:                            # bands of muscle
        ph = np.mod(P[..., 1] + 0.35 * np.abs(P[..., 0]), 2.2)
        return -0.13 * (ph < 0.26) + 0.09 * ((ph >= 0.26) & (ph < 0.6))
    return 0.0


def marks_baraggan(P, N, bone, mat, along):
    if mat == "gold" and abs(N[1]) < 0.7:                                                # engraved bands
        ph = np.mod(P[..., 1], 1.5)
        return -0.22 * (ph < 0.22) + 0.12 * ((ph >= 0.22) & (ph < 0.5))
    if mat in ("cloak", "lining"):                                                       # a dusty, frayed hem
        low = np.clip(1.0 - (P[..., 1] - 1.0) / 6.0, 0.0, 1.0)
        fray = vnoise(P * (2.2, 0.35, 2.2), 1.0, 97)
        return 0.26 * low * (fray > -0.15) - 0.12 * low * (fray < -0.5)
    if mat == "bone" and bone == "body" and N[2] < -0.5 and along is None:               # shadow between the ribs
        return -0.08 * (np.mod(P[..., 1], 1.4) < 0.2)
    return 0.0


def marks_horned(P, N, bone, mat, along):
    if mat == "skin" and bone == "body" and N[2] < -0.5:                                 # the lines of the chest
        return -0.09 * (np.abs(P[..., 0]) < 0.16) * (P[..., 1] < 21.5) \
            - 0.08 * (np.mod(P[..., 1], 2.0) < 0.22) * (np.abs(P[..., 0]) > 0.8) * (P[..., 1] < 19.5)
    return 0.0


# hue: how much of HUE_SWING a material gets ("*" = every material not named). Gold and pale sand turn into
# other colours when their hue wanders, so they are held closer.
OPTS = {
    "hexapodus": dict(gloss=("skin", "skin_dk"), rings=2.4, marks=marks_hexapodus),
    "acidwire": dict(gloss=(), rings=None, marks=marks_acidwire),
    "runuganga": dict(marks=marks_runuganga, hue={"*": 0.35}),
    "hooleer": dict(marks=marks_hooleer),
    "shrieker": dict(marks=marks_shrieker),
    # The Vasto Lorde are small on screen and mostly white or black, so they are painted finer (k) and their
    # surface patterns stronger (punch).
    "vasto_baraggan": dict(marks=marks_baraggan, hue={"gold": 0.3}, k=3, punch=1.45),
    "vasto_horned": dict(marks=marks_horned, ink=ink_horned, k=3, punch=1.45),
    "vasto_ulquiorra": dict(marks=marks_ulquiorra, ink=ink_ulquiorra, k=3, punch=1.45),
    "vasto_white": dict(marks=marks_white, gloss=("black",), k=3, punch=1.45),
    "vasto_harribel": dict(marks=marks_default, k=3, punch=1.45),
}
DEFAULT_OPTS = dict(gloss=(), rings=None, marks=marks_default)
STYLE_HUE = {"shag": 0.55, "fur": 0.55, "hair": 0.55}       # fur keeps its colour; skin and hide wander


# ----------------------------------------------------------------------------- the painter
def paint_hd(m, K=4):
    """m: a packed geo.Model. Returns (texture, glow or None) as PIL images, K times the packed size."""
    mats = bone_mats(m)
    cubes = list(m.all_cubes())
    boxes = [Box(c, mats[c.bone.name]) for c in cubes]
    centres = np.array([b.centre for b in boxes])
    radii = np.array([b.radius for b in boxes])
    lo, hi = m.extent()
    model_h = max(1.0, hi[1])
    names = {id(v): k for k, v in m.mats.items()}
    opts = OPTS.get(m.id, DEFAULT_OPTS)
    # A colossus has few texels per model pixel; patterns sized in model pixels would fall between its texels
    # and read as noise. They are enlarged until a plate or a crack is a few texels across again.
    grain = min(1.0, m.used_density * K / PATTERN_TEXELS)
    limbs = limb_table(m, mats, cubes, boxes)
    sockets = [i for i, c in enumerate(cubes) if c.mat.style == "flat" and sum(c.mat.base[:3]) < 180]
    img = np.zeros((m.tex_h * K, m.tex_w * K, 4), dtype=np.uint8)
    glow = np.zeros_like(img)
    for ci, c in enumerate(cubes):
        mat = c.mat
        key = names.get(id(mat), "%s/%s" % (mat.style, mat.base))
        seed = zlib.crc32(("%s/%s" % (m.id, key)).encode())
        for face, (u, v, w, h) in c.uv.items():
            fseed = "%s/%d/%s" % (m.id, ci, face)
            # the normal painter, without and with what the mob script draws on top
            base = geo.FaceCanvas(c, face, w, h, mat.ramp)
            geo.shade_face(base, c, face, model_h, fseed)
            full = geo.FaceCanvas(c, face, w, h, mat.ramp)
            geo.shade_face(full, c, face, model_h, fseed)
            if c.paint is not None:
                c.paint(full, face)
            for faces, fn in c.decals:
                if face in faces or "all" in faces or ("sides" in faces and face in ("north", "south", "east", "west")):
                    fn(full)
            drawn = (full.rgba != base.rgba).any(axis=2)
            W, H = w * K, h * K
            P, N = face_points(boxes[ci], face, W, H)
            ao = occlusion(P, N, boxes, ci, centres, radii)
            Pd = P * grain          # where the surface patterns are looked up
            if mat.style == "hole":
                rgb = np.asarray(Image.fromarray(base.rgba, "RGBA").resize((W, H), Image.BILINEAR))[..., :3].astype(float)
            elif mat.style == "flat":
                rgb = np.broadcast_to(np.array(mat.base[:3], dtype=float), (H, W, 3)) * (1.0 - 0.35 * ao[..., None])
            else:
                tone = 0.63 + 0.19 * max(N[1], 0.0) + 0.30 * min(N[1], 0.0) - 0.05 * N[2] + 0.02 * N[0] \
                    - 0.015 * (1.0 - abs(N[1]))
                val = np.full((H, W), tone)
                val += getattr(mat, "hgrad", 0.16) * (P[..., 1] / model_h - 0.5)
                val -= GROUND_SHADE * np.clip(1.0 - P[..., 1] / (0.10 * model_h), 0.0, 1.0)
                if abs(N[1]) < 0.7 and h >= 2:      # a little roundness across each side face
                    fx = (np.arange(W) + 0.5) / W
                    fy = (np.arange(H) + 0.5) / H
                    val -= 0.5 * getattr(mat, "curve", 0.10) * (np.abs(2 * fx - 1) ** 3)[None, :]
                    val += FACE_GRAD * (0.5 - fy)[:, None]
                    tl_, _, bl_ = [np.array(p, dtype=float) for p in boxes[ci].corners(face)]
                    span = float(np.linalg.norm(boxes[ci].M[:3, :3] @ (bl_ - tl_)))     # face height, model pixels
                    if span > 2.5 * EDGE_WIDTH:
                        dist = fy * span
                        bare = np.clip(1.0 - 2.0 * ao, 0.0, 1.0)
                        val += EDGE_LIGHT * bare * np.clip(1.0 - dist / EDGE_WIDTH, 0.0, 1.0)[:, None]
                        val -= EDGE_DARK * np.clip(1.0 - (span - dist) / EDGE_WIDTH, 0.0, 1.0)[:, None]
                punch = opts.get("punch", 1.0)
                val -= AO_STRENGTH * (0.7 + 0.3 * punch) * (0.6 + 0.4 * min(1.0, getattr(mat, "ao", 0.14) / 0.14)) * ao
                val += BLOTCH * fbm(Pd, 1 / 5.0, seed + 31)
                val += punch * detail(mat.style, Pd, seed, mat)
                ys, xs = np.mgrid[0:H, 0:W]
                along = None
                limb = limbs.get(c.bone.name)
                if limb is not None:
                    along = np.linalg.norm(P - limb[0], axis=-1)
                    val -= LIMB_FADE * np.clip(along / limb[1], 0.0, 1.0) ** 1.2
                    if opts.get("rings") and mat.style not in ("ivory", "bone"):
                        ph = np.mod(along, opts["rings"])
                        val += -RING_DARK * (ph < 0.32) + RING_LIGHT * ((ph >= 0.32) & (ph < 0.62))
                    axis = long_axis(boxes[ci], face) if key in opts.get("gloss", ()) else None
                    if axis is not None and N[1] > -0.25:
                        across = ((ys + 0.5) / H) if axis == "u" else ((xs + 0.5) / W)
                        wide = max(2.0 / (H if axis == "u" else W), 0.18)
                        val += GLOSS * np.clip(1.0 - 1.5 * ao, 0.0, 1.0) * ((across > 0.2) & (across < 0.2 + wide))
                if opts.get("marks"):
                    val += opts["marks"](P, N, c.bone.name, key, along)
                if mat.style in ("ivory", "bone") and sockets:
                    val -= GRIME * nearness(P, boxes, sockets, GRIME_REACH) ** 1.3
                chunk = geo.noise_grid(fseed + "c", (W + 1) // 2 + 1, (H + 1) // 2 + 1)
                val += CHUNK * chunk[ys // 2, xs // 2]
                val += GRAIN * geo.noise_grid(fseed + "g", W, H)
                # snap to a few tones per ramp step with ordered dither: crisp texels, as pixel art has
                p = val * (2.0 / 0.6) / TONE_STEP
                val = np.floor(p + BAYER4[ys % 4, xs % 4]) * TONE_STEP * (0.6 / 2.0)
                rgb = ramp_colour(mat.ramp, val)
                hue = opts.get("hue", {})
                swing = HUE_SWING * hue.get(key, hue.get("*", 1.0)) * STYLE_HUE.get(mat.style, 1.0)
                turn = swing * (vnoise(Pd, 1 / 4.5, seed + 55) + 0.5 * chunk[ys // 2, xs // 2] - 0.5 * ao)
                rgb = hue_turn(rgb, turn)
                shade = np.clip((0.6 - val) / 0.45, 0.0, 1.0)[..., None]
                shine = np.clip((val - 0.7) / 0.3, 0.0, 1.0)[..., None]
                if mat.style in ("ivory", "bone"):       # old bone: brown-yellow in the shade
                    rgb = rgb * (1.0 + shade * np.array([0.01, -0.04, -0.12]))
                else:                                    # skin, fur, cloth: cool shade, warm light
                    b3 = np.array(mat.base[:3], dtype=float)
                    cool = min(1.0, 0.3 + 2.5 * (b3.max() - b3.min()) / max(1.0, b3.max()))   # white stays grey
                    rgb = rgb * (1.0 + cool * shade * np.array([-0.08, -0.04, 0.10])
                                 + shine * np.array([0.05, 0.02, -0.04]))
                if opts.get("ink"):                      # markings in their own colour (lines, runs, bands)
                    for inked, colour in opts["ink"](P, N, c.bone.name, key):
                        if np.any(inked):
                            rgb = np.where(inked[..., None], np.array(colour, dtype=float)
                                           * (1.0 - 0.3 * ao[..., None]) * (0.9 + 0.2 * chunk[ys // 2, xs // 2, None]), rgb)
            out = np.zeros((H, W, 4), dtype=np.uint8)
            out[..., :3] = np.clip(np.round(rgb), 0, 255)
            out[..., 3] = 255
            # A glowing mark may have the colour of the cube under it (an iris), so it counts as drawn as well.
            gl = full.glowa[..., 3] > 0
            drawn |= gl
            if drawn.any():
                big = upscale_mask(drawn, K)
                src = nearest(spread(full.rgba, drawn), K)
                lit = src.astype(float)
                lit[..., :3] *= (1.0 - 0.25 * ao[..., None])
                glbig = upscale_mask(gl, K)
                lit[glbig] = src[glbig]                                   # glowing texels keep their colour
                out[big] = np.clip(np.round(lit[big]), 0, 255).astype(np.uint8)
                if gl.any():
                    g = np.zeros((H, W, 4), dtype=np.uint8)
                    gsrc = nearest(spread(full.glowa, gl), K)
                    gm = upscale_mask(gl, K)
                    g[gm] = gsrc[gm]
                    glow[v * K:v * K + H, u * K:u * K + W] = g
            img[v * K:v * K + H, u * K:u * K + W] = out
    return Image.fromarray(img, "RGBA"), (Image.fromarray(glow, "RGBA") if glow[..., 3].any() else None)


def same_layout(m):
    """True if the model file in the mod has this model's UV layout (so the new texture fits it unchanged)."""
    import json
    p = os.path.join(geo.MODEL_DIR, m.id + ".geo.json")
    if not os.path.exists(p):
        return False
    with open(p, encoding="utf-8") as f:
        disk = json.load(f)["minecraft:geometry"][0]
    mine = m.geo_json()["minecraft:geometry"][0]
    if (disk["description"]["texture_width"], disk["description"]["texture_height"]) != (m.tex_w, m.tex_h):
        return False
    # by bone name: Blockbench may write the bones of a hand-edited model in another order
    import geo_patch                                  # a weapon bone geo_patch.py added to a hand-made model
    extra = geo_patch.WEAPONS.get(m.id, {}).get("bone")
    a = {b["name"]: [c.get("uv") for c in b.get("cubes", [])] for b in disk["bones"] if b["name"] != extra}
    b = {b["name"]: [c.get("uv") for c in b.get("cubes", [])] for b in mine["bones"]}
    return a == b


# ----------------------------------------------------------------------------- which mobs, how fine
# The Hollows of the roster. Not the Plus soul, not the player-shaped NPCs (hd_npc.py repaints those, with patterns
# for clothes, hair and faces) and not the small passive creatures, which are already painted finely.
HD_MOBS = {
    "fishbone_d", "hexapodus", "acidwire", "shrieker", "grand_fisher",
    "gillian", "forest_gillian", "evolving_gillian", "hooleer", "runuganga",
    "adjuchas_grimmjow", "adjuchas_shawlong", "adjuchas_yylfordt", "adjuchas_apacci", "adjuchas_sung_sun",
    "vasto_harribel", "vasto_baraggan", "vasto_ulquiorra", "vasto_white", "vasto_horned",
    "bawabawa",
}
PATTERN_TEXELS = 4.0      # the patterns are drawn for at least this many texels per model pixel
TARGET_DENSITY = 6.0      # texels per model pixel aimed for
MAX_SIDE = 1536           # largest texture side written


def factor(m):
    """How many times finer than its packed layout this model is painted (1 = the normal painter)."""
    if m.id not in HD_MOBS:
        return 1
    k = OPTS.get(m.id, {}).get("k") or int(round(TARGET_DENSITY / max(0.05, m.used_density)))
    k = min(k, 4, MAX_SIDE // max(m.tex_w, m.tex_h))
    return max(1, k)


def main(argv):
    """hd_paint.py [ids]            previews in tools/preview/hd (nothing in the mod changes)
    hd_paint.py --write [ids]    write the textures (and glow masks) into the mod; models and animations are
                                 left alone, and a mob whose shipped model has another UV layout is skipped."""
    import generate                                   # imports every mob module
    write = "--write" in argv
    k_arg = None
    ids = []
    it = iter(a for a in argv if a != "--write")
    for a in it:
        if a == "--k":
            k_arg = int(next(it))
        else:
            ids.append(a)
    ids = ids or sorted(HD_MOBS)
    handmade = geo.load_handmade()
    os.makedirs(OUT, exist_ok=True)
    bad = 0
    for mid in ids:
        m, _ = generate.build(mid)
        m.pack()
        K = k_arg or factor(m)
        fits = same_layout(m)
        if write and not fits:
            print("%-20s SKIPPED: the shipped model has another UV layout (regenerate it first)" % mid)
            bad += 1
            continue
        tex, glow = paint_hd(m, K)
        tdir = geo.TEX_DIR if write else OUT
        note = ""
        p = os.path.join(tdir, mid + ".png")
        if not write or geo.guarded(p, handmade):
            tex.save(p, optimize=False)
            import geo_patch
            if write and mid in geo_patch.WEAPONS:
                geo_patch.paint(mid)                  # the weapon geo_patch.py added keeps its pixels
        else:
            note = "  (texture is listed in handmade.txt: kept)"
        p = os.path.join(tdir, mid + "_glowmask.png")
        if glow is not None and (not write or geo.guarded(p, handmade)):
            glow.save(p, optimize=False)
        if not write:
            with open(os.path.join(OUT, mid + ".geo.json"), "w", encoding="utf-8", newline=chr(10)) as f:
                f.write(geo.dump_json(m.geo_json()))
        print("%-20s %dx%d x%d -> %dx%d  cubes=%d  fits shipped model: %s%s" % (
            mid, m.tex_w, m.tex_h, K, tex.width, tex.height, sum(1 for _ in m.all_cubes()), fits, note))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
