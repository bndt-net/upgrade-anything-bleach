"""Player-shaped NPC toolkit: the vanilla player rig with a 64x64 skin, raised 3D gear, and the shared animation set.

Shape (unscaled, GeckoLib file pixels, feet at y = 0, facing north/-Z, +X = the NPC's LEFT):
  head 8x8x8 on y 24..32, body 8x12x4 on y 12..24, arms 4x12x4 at x +-4..8, legs 4x12x4 at x 0..+-4.
  Every base part has a second, inflated "overlay" cube using the skin's second layer (hat 0.5 px, the rest
  0.25 px, as vanilla). The texture is 128 px wide (or 128x128): the left 64x64 is a standard player skin,
  the 3D parts are box-UV packed into the rest. Parts are painted with geo.shade_face (materials + decals).
  The whole rig is scaled at the end (NpcModel(scale=(sx, sy, sz))); animation positions are scaled with it.

Bones: root > body (pivot at the waist) > head, right_arm, left_arm; root > right_leg, left_leg; plus named
bones for gear that sways (see SWAY kinds below).

Skin painting: Skin.cv(part, face, layer) and Skin.band(part, layer) give geo.FaceCanvas views straight into
the 64x64 image. A band is the four side faces in a row: [east = right side | north = front | west = left side |
south = back], so hems and sashes wrap around. Skin.fill() shades a region from a Mat ramp.
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = os.path.dirname(HERE)
if MODELS not in sys.path:
    sys.path.insert(0, MODELS)

import geo  # noqa: E402
from geo import Model, Mat, FaceCanvas, shade_face, rgb, mix, noise_grid, BAYER4, h01  # noqa: E402
from anims import ROT, POS, SCL, S  # noqa: E402
from anims2 import track, put, clip  # noqa: E402

NPCS = {}          # id -> builder() -> NpcModel


def npc(mid):
    def deco(fn):
        NPCS[mid] = fn
        return fn
    return deco


# ============================================================================ skin layout
SKIN_BOX = {
    #  part        base uv    overlay uv  (w, h, d)
    "head": ((0, 0), (32, 0), (8, 8, 8)),
    "body": ((16, 16), (16, 32), (8, 12, 4)),
    "right_arm": ((40, 16), (40, 32), (4, 12, 4)),
    "left_arm": ((32, 48), (48, 48), (4, 12, 4)),
    "right_leg": ((0, 16), (0, 32), (4, 12, 4)),
    "left_leg": ((16, 48), (0, 48), (4, 12, 4)),
}
PART_BONE = {"head": "head", "body": "body", "right_arm": "right_arm", "left_arm": "left_arm",
             "right_leg": "right_leg", "left_leg": "left_leg"}
# unscaled geometry of the base cubes (min corner)
PART_ORIGIN = {
    "head": (-4, 24, -4), "body": (-4, 12, -2), "right_arm": (-8, 12, -2), "left_arm": (4, 12, -2),
    "right_leg": (-4, 0, -2), "left_leg": (0, 0, -2),
}
OVERLAY_INFLATE = {"head": 0.5}
LIMB_INFLATE = 0.25


def box_faces(u, v, w, h, d):
    return {"east": (u, v + d, d, h), "north": (u + d, v + d, w, h), "west": (u + d + w, v + d, d, h),
            "south": (u + 2 * d + w, v + d, w, h), "up": (u + d, v, w, d), "down": (u + d + w, v, w, d)}


SIDE_BIAS = {"east": -0.06, "north": 0.04, "west": 0.0, "south": -0.08, "up": 0.14, "down": -0.25}


class Skin:
    """The 64x64 player skin, painted in place through FaceCanvas views."""

    def __init__(self, seed):
        self.a = np.zeros((64, 64, 4), dtype=np.uint8)
        self.g = np.zeros((64, 64, 4), dtype=np.uint8)
        self.seed = seed
        # for the high-detail painter (hd_npc.py): which material shade() last put under each texel (an index
        # into mats, -1 = none) and the colour it put there. A texel whose final colour differs was drawn on top.
        self.lab = np.full((64, 64), -1, dtype=np.int16)
        self.sh = np.zeros((64, 64, 4), dtype=np.uint8)
        self.mats = []              # (Mat, style)

    def mat_id(self, mat, style):
        for i, (mm, st) in enumerate(self.mats):
            if mm is mat and st == style:
                return i
        self.mats.append((mat, style))
        return len(self.mats) - 1

    def rect(self, part, face, layer=0):
        uv0, uv1, dims = SKIN_BOX[part]
        u, v = uv0 if layer == 0 else uv1
        return box_faces(u, v, *dims)[face]

    def _view(self, u, v, w, h, mat=None, face="north"):
        fc = FaceCanvas(None, face, w, h, (mat or GREY).ramp)
        fc.rgba = self.a[v:v + h, u:u + w]
        fc.glowa = self.g[v:v + h, u:u + w]
        fc.lab = self.lab[v:v + h, u:u + w]
        fc.shd = self.sh[v:v + h, u:u + w]
        fc.owner = self
        return fc

    def cv(self, part, face, layer=0, mat=None):
        u, v, w, h = self.rect(part, face, layer)
        return self._view(u, v, w, h, mat, face)

    def band(self, part, layer=0, mat=None):
        uv0, uv1, (w, h, d) = SKIN_BOX[part]
        u, v = uv0 if layer == 0 else uv1
        return self._view(u, v + d, 2 * (w + d), h, mat, "band")

    def dims(self, part):
        return SKIN_BOX[part][2]

    def col_bias(self, part):
        w, h, d = self.dims(part)
        out = np.zeros(2 * (w + d))
        spans = [("east", 0, d), ("north", d, d + w), ("west", d + w, 2 * d + w), ("south", 2 * d + w, 2 * d + 2 * w)]
        for f, a, b in spans:
            out[a:b] = SIDE_BIAS[f]
            out[a] -= 0.05
            out[b - 1] -= 0.05
        return out

    def fill(self, part, mat, style="cloth", layer=0, rows=None, cols=None, top=False, bottom=False, seed="",
             mask=None, grad=0.16):
        """Shade band rows (inclusive (r0, r1)) of a part with mat; optionally its top/bottom faces."""
        w, h, d = self.dims(part)
        fc = self.band(part, layer, mat)
        r0, r1 = rows if rows else (0, h - 1)
        c0, c1 = cols if cols else (0, fc.w - 1)
        m = np.zeros((fc.h, fc.w), bool)
        m[r0:r1 + 1, c0:c1 + 1] = True
        if mask is not None:
            m &= mask
        shade(fc, mat, "%s/%s/%s/%d%s" % (self.seed, part, style, layer, seed), style, bias=self.col_bias(part)[None, :],
              grad=grad, mask=m)
        if top:
            shade(self.cv(part, "up", layer, mat), mat, "%s/%s/up%d%s" % (self.seed, part, layer, seed), style,
                  bias=SIDE_BIAS["up"], grad=0.0)
        if bottom:
            shade(self.cv(part, "down", layer, mat), mat, "%s/%s/dn%d%s" % (self.seed, part, layer, seed), style,
                  bias=SIDE_BIAS["down"], grad=0.0)
        return fc

    def face_fill(self, part, face, mat, style="cloth", layer=0, mask=None, seed="", grad=0.16):
        fc = self.cv(part, face, layer, mat)
        shade(fc, mat, "%s/%s/%s/%d%s" % (self.seed, part, face, layer, seed), style, bias=SIDE_BIAS[face], grad=grad,
              mask=mask)
        return fc

    def clear(self, part, layer=1):
        for f in ("north", "south", "east", "west", "up", "down"):
            u, v, w, h = self.rect(part, f, layer)
            self.a[v:v + h, u:u + w] = 0


GREY = Mat("#808080")
PART_STYLE = {"plain": "smooth", "membrane": "cloth", "scale": "plate", "sand": "cloth", "flat": "smooth"}


def shade(fc, mat, seed, style="cloth", bias=0.0, grad=0.16, mask=None):
    """Fill a canvas from mat's 4-step ramp with light, folds and dither. style: skin | cloth | pleat | hair | fur |
    plate | smooth | knit | bone | wood | metal | straw."""
    h, w = fc.h, fc.w
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float64)
    xi, yi = xs.astype(int), ys.astype(int)
    v = np.full((h, w), 0.60) + bias
    v = v + grad * (0.5 - (ys + 0.5) / max(1, h))
    n = noise_grid(seed, w, h)
    ph = h01(seed) * 6.28
    if style == "skin":
        v += 0.025 * n
    elif style == "smooth" or style == "metal":
        v += 0.02 * n
        if style == "metal":
            v += 0.12 * ((xi + yi) % 5 == 0)
    elif style == "cloth":
        v += mat.noise * 0.6 * n + 0.05 * np.sin(xs * 2 * math.pi / 6.0 + ph) + 0.015 * np.sin(ys * 1.7 + ph)
    elif style == "pleat":
        v += mat.noise * n * 0.7
        k = (xi + int(ph)) % 3
        v -= 0.17 * (k == 0)
        v += 0.06 * (k == 1)
    elif style == "hair":
        col = noise_grid(seed + "c", w, 1)[0]
        v += 0.12 * col[None, :] + 0.07 * np.sin(ys * 0.9 + col[None, :] * 4.0)
        v -= 0.11 * ((xi + int(ph)) % 3 == 0)
    elif style == "fur":
        col = noise_grid(seed + "c", w, 1)[0]
        v += 0.10 * n + 0.10 * col[None, :] + 0.08 * np.sin(ys * 1.4 + col[None, :] * 5.0)
    elif style == "plate":
        v += 0.02 * n
        v -= 0.18 * (yi % 4 == 3)
        v += 0.07 * (yi % 4 == 0)
    elif style == "knit":
        v += 0.04 * n - 0.08 * ((xi + yi) % 2)
    elif style == "bone":
        v += 0.03 * n - 0.12 * (noise_grid(seed + "k", w, h) > 0.9)
    elif style == "wood":
        v += 0.05 * n + 0.10 * np.sin(xs * 1.9 + noise_grid(seed + "g", w, 1)[0][None, :] * 2.0)
    elif style == "straw":
        v += 0.05 * n - 0.14 * (yi % 2 == 1)
    v += BAYER4[yi % 4, xi % 4] * 0.06
    idx = np.clip(np.floor(v * 4.0), 0, 3).astype(int)
    pal = np.array(mat.ramp, dtype=np.uint8)
    out = pal[idx]
    if mask is None:
        fc.rgba[:, :] = out
    else:
        fc.rgba[mask] = out[mask]
    owner = getattr(fc, "owner", None)
    if owner is not None:           # a view into a Skin: remember the material for hd_npc.py
        i = owner.mat_id(mat, style)
        if mask is None:
            fc.lab[:, :] = i
            fc.shd[:, :] = out
        else:
            fc.lab[mask] = i
            fc.shd[mask] = out[mask]


# ============================================================================ common skin painters
def paint_skin(sk, skin):
    """Bare skin on every base part (clothes go over it)."""
    for p in SKIN_BOX:
        sk.fill(p, skin, "skin", top=True, bottom=True, seed="base")


def paint_face(sk, skin, iris="#4a3220", white="#f4f2ee", brow=None, mouth="line", closed=False, brows="flat",
               lash=None, nose=True, eye_row=4, wide=False):
    """Readable 8x8 face. mouth: line | grin | teeth | frown | none. brows: flat | angry | thin | heavy | none."""
    f = sk.cv("head", "north", 0, skin)
    sd = skin.dark
    brow = brow or skin.edge
    er = eye_row
    # cheek and jaw shading
    f.px(0, er + 2, skin.dark)
    f.px(7, er + 2, skin.dark)
    f.px(0, 7, skin.dark)
    f.px(7, 7, skin.dark)
    if nose:
        f.px(3, er + 1, mix(skin.base, skin.dark, 0.6))
        f.px(4, er + 1, skin.base)
    if closed:
        for x in (1, 2, 5, 6):
            f.px(x, er, mix(skin.edge, (0, 0, 0), 0.2))
        f.px(1, er - 1 if brows != "none" else er, skin.dark)
    else:
        f.px(1, er, white)
        f.px(2, er, iris)
        f.px(5, er, iris)
        f.px(6, er, white)
        if wide:
            f.px(1, er + 1, mix(white, skin.base, 0.5))
            f.px(6, er + 1, mix(white, skin.base, 0.5))
        if lash:
            for x in (1, 2, 5, 6):
                f.px(x, er - 1, lash)
    if brows == "flat":
        for x in (1, 2, 5, 6):
            f.px(x, er - 1, brow)
    elif brows == "heavy":
        for x in (0, 1, 2, 5, 6, 7):
            f.px(x, er - 1, brow)
    elif brows == "angry":
        f.px(1, er - 2, brow)
        f.px(2, er - 1, brow)
        f.px(3, er - 1, brow)
        f.px(6, er - 2, brow)
        f.px(5, er - 1, brow)
        f.px(4, er - 1, brow)
    elif brows == "thin":
        f.px(1, er - 1, brow)
        f.px(2, er - 1, brow)
        f.px(5, er - 1, brow)
        f.px(6, er - 1, brow)
    mr = min(7, er + 2)
    lip = mix(skin.dark, "#a04848", 0.35)
    if mouth == "line":
        f.px(3, mr, lip)
        f.px(4, mr, lip)
    elif mouth == "frown":
        f.px(2, mr + 1 if mr < 7 else mr, lip)
        f.px(3, mr, lip)
        f.px(4, mr, lip)
        f.px(5, mr + 1 if mr < 7 else mr, lip)
    elif mouth == "grin":
        f.px(2, mr, lip)
        f.px(3, mr, "#f4f0e8")
        f.px(4, mr, "#f4f0e8")
        f.px(5, mr, lip)
    elif mouth == "teeth":
        for x in range(1, 7):
            f.px(x, mr, "#f6f2ea" if x not in (1, 6) else lip)
        if mr + 1 <= 7:
            for x in range(2, 6):
                f.px(x, mr + 1, "#d8d0c4" if x % 2 else "#f6f2ea")
            f.px(1, mr + 1, lip)
            f.px(6, mr + 1, lip)
    return f


def paint_hair(sk, hair, side=4, back=6, fringe=(2, 2, 2, 1, 1, 2, 2, 2), top=True, layer=0, style="hair",
               seed="", jag=0):
    """Hair on the head. side: rows covered on the sides (int, or 8 values from back to front);
    back: rows on the back (int or 8 values left to right as seen from behind); fringe: rows per front column."""
    hb = sk.band("head", layer, hair)
    m = np.zeros((8, 32), bool)

    def col_rows(v, i):
        return v[i] if isinstance(v, (list, tuple)) else v
    for i in range(8):
        jg = int(h01(sk.seed, seed, i, "j") * (jag + 1)) if jag else 0
        r_e = col_rows(side, i) + jg                 # east: left->right = back->front
        m[:r_e, i] = True
        r_f = fringe[i] + (int(h01(sk.seed, seed, i, "f") * (jag + 1)) if jag else 0)
        m[:r_f, 8 + i] = True
        r_w = col_rows(side, 7 - i) + (int(h01(sk.seed, seed, i, "w") * (jag + 1)) if jag else 0)   # west: front->back
        m[:r_w, 16 + i] = True
        r_b = col_rows(back, i) + (int(h01(sk.seed, seed, i, "b") * (jag + 1)) if jag else 0)
        m[:r_b, 24 + i] = True
    shade(hb, hair, "%s/hair%d%s" % (sk.seed, layer, seed), style, bias=sk.col_bias("head")[None, :], grad=0.22, mask=m)
    if top:
        shade(sk.cv("head", "up", layer, hair), hair, "%s/hairtop%d%s" % (sk.seed, layer, seed), style, bias=0.12,
              grad=0.0)
    # dark tips along the lower edge of the hair
    for x in range(32):
        rows = np.nonzero(m[:, x])[0]
        if len(rows) and rows[-1] < 7 and (x % 2 == 0):
            hb.px(x, rows[-1], hair.dark)
    return m


def paint_hole(fc, cx, cy, r=1, ring="#2a1a30"):
    """A Hollow hole: black core, dark ring. (cx, cy) in canvas pixels; r = 1 makes a 2x2 core."""
    for y in range(cy - r - 1, cy + r + 1):
        for x in range(cx - r - 1, cx + r + 1):
            dx = x + 0.5 - cx
            dy = y + 0.5 - cy
            d = max(abs(dx), abs(dy))
            if d <= r:
                fc.px(x, y, "#050308")
            elif d <= r + 1 and (abs(dx) < r + 0.6 or abs(dy) < r + 0.6):
                fc.px(x, y, ring)


COLLAR = ["BlWSSWkB", "BlWSSWkB", "BBlWSWkB", "BBBlWkBB", "BBBBlkBB", "BBBBBkBB", "BBBBBBkB"]
COLLAR_OPEN = ["BWSSSSWB", "BWSSSSWB", "BlWSSWkB", "BBWSSWkB", "BBlWSWBB", "BBBlWkBB", "BBBBkBBB"]


def paint_shihakusho(sk, black, white, skin, sash=None, sleeves="long", hakama=None, tabi="#eeeae0",
                     sandal="#8a6a3e", open_chest=0, sash_row=7, sleeve_overlay=True, hem_overlay=True):
    """Black kosode over a white under-robe (V collar), sash, black hakama with pleats, white tabi and sandals.
    sleeves: long | short | none (bare arms)."""
    hakama = hakama or black
    sash = sash or white
    # ---- body
    b = sk.fill("body", black, "cloth", top=True, bottom=True, seed="kosode")
    # collar V on the front (left->right = the NPC's right->left); W under-robe, S skin, k fold line
    f = sk.cv("body", "north", 0, black)
    pat = COLLAR_OPEN if open_chest else COLLAR
    for y, row in enumerate(pat):
        for x, ch in enumerate(row):
            if ch == "W":
                f.px(x, y, white.base if y < 2 else white.dark)
            elif ch == "S":
                f.px(x, y, skin.base if y else skin.dark)
            elif ch == "k":
                f.px(x, y, black.edge)
            elif ch == "l":
                f.px(x, y, black.light)
    # sash
    sk.fill("body", sash, "cloth", rows=(sash_row, sash_row + 1), seed="sash")
    bb = sk.band("body", 0, sash)
    for x in range(24):
        bb.px(x, sash_row + 1, sash.dark if x % 3 else sash.edge)
    # ---- legs: hakama
    for leg in ("right_leg", "left_leg"):
        sk.fill(leg, hakama, "pleat", rows=(0, 9), top=True, seed="hakama")
        sk.fill(leg, mix_mat(tabi), "smooth", rows=(10, 11), bottom=True, seed="tabi")
        lb = sk.band(leg, 0, hakama)
        for x in range(16):
            lb.px(x, 9, hakama.edge if x % 2 else hakama.dark)
        # sandal straps (front) and sole
        f2 = sk.cv(leg, "north", 0, hakama)
        f2.px(1, 11, sandal)
        f2.px(2, 11, sandal)
        f2.px(1, 10, mix(sandal, "#000000", 0.2))
        for x in range(16):
            lb.px(x, 11, mix(tabi, sandal, 0.55) if x % 4 == 1 else lb.get(x, 11))
        d = sk.cv(leg, "down", 0, hakama)
        shade(d, Mat(sandal, style="plain"), sk.seed + leg + "sole", "straw", bias=-0.1, grad=0)
        if hem_overlay:
            ob = sk.band(leg, 1, hakama)
            m = np.zeros((12, 16), bool)
            m[7:10, :] = True
            shade(ob, hakama, sk.seed + leg + "hem", "pleat", bias=-0.04, mask=m)
            for x in range(16):
                ob.px(x, 9, hakama.edge)
    # ---- arms
    for arm in ("right_arm", "left_arm"):
        if sleeves == "none":
            continue
        last = 8 if sleeves == "long" else 3
        sk.fill(arm, black, "cloth", rows=(0, last), top=True, seed="sleeve")
        ab = sk.band(arm, 0, black)
        for x in range(16):
            ab.px(x, last, black.edge)
            if sleeves == "long":
                ab.px(x, last - 1, white.dark if x % 4 in (1, 2) else black.dark)
        if sleeve_overlay and sleeves == "long":
            ob = sk.band(arm, 1, black)
            m = np.zeros((12, 16), bool)
            m[1:last + 1, :] = True
            m[0, :] = False
            shade(ob, black, sk.seed + arm + "slv", "cloth", bias=-0.02, mask=m)
            for x in range(16):
                ob.px(x, last, black.edge)
            # the wide sleeve hangs open: inner (east/west) faces cut short to show the arm
            for y in range(1, 4):
                for x in range(0, 4):
                    ob.clear(x + (0 if arm == "left_arm" else 8), y)
    return b


def paint_uniform(sk, white, trim, skin, sash=None, open_jacket=False, pants=None, shoes="#202024", collar=True,
                  sleeves="long", sash_row=7, gloves=None, long_jacket=False):
    """Arrancar uniform: white jacket with black trim and black sash, white hakama, dark shoes."""
    pants = pants or white
    sash = sash or trim
    sk.fill("body", white, "cloth", top=True, bottom=True, seed="jacket")
    f = sk.cv("body", "north", 0, white)
    tr = trim.base if isinstance(trim, Mat) else rgb(trim)
    if open_jacket:
        shade(f, skin, sk.seed + "chest", "skin", bias=0.04, mask=_rect_mask(8, 12, 2, 0, 5, sash_row - 1))
        # pecs and abs
        f.px(3, 2, skin.dark)
        f.px(4, 2, skin.dark)
        f.px(3, 4, skin.dark)
        f.px(4, 4, skin.dark)
        f.px(3, 5, skin.base)
        f.px(4, 5, skin.base)
        f.px(3, 6, skin.dark)
        f.px(4, 6, skin.dark)
        for y in range(0, sash_row):
            f.px(1, y, tr)
            f.px(6, y, tr)
    else:
        for y in range(0, sash_row):
            f.px(4, y, tr if y < 6 else white.dark)
        f.px(3, 0, skin.base)
        f.px(4, 0, skin.base)
        f.px(2, 0, tr)
        f.px(5, 0, tr)
    # sash
    sk.fill("body", sash if isinstance(sash, Mat) else mix_mat(sash), "cloth", rows=(sash_row, sash_row + 1), seed="sash")
    # jacket skirt below the sash
    bb = sk.band("body", 0, white)
    for x in range(24):
        bb.px(x, 11, white.dark)
    for leg in ("right_leg", "left_leg"):
        sk.fill(leg, pants, "pleat", rows=(0, 10), top=True, seed="pants")
        lb = sk.band(leg, 0, pants)
        for x in range(16):
            lb.px(x, 11, shoes)
            lb.px(x, 10, mix(rgb(shoes), pants.dark, 0.5) if x % 4 == 1 else pants.dark)
        shade(sk.cv(leg, "down", 0, pants), mix_mat(shoes), sk.seed + leg + "sole", "smooth", bias=-0.1, grad=0)
        ob = sk.band(leg, 1, pants)
        m = np.zeros((12, 16), bool)
        m[7:10, :] = True
        shade(ob, pants, sk.seed + leg + "hem", "pleat", bias=-0.02, mask=m)
        if long_jacket:
            m2 = np.zeros((12, 16), bool)
            m2[0:5, :] = True
            shade(ob, white, sk.seed + leg + "coat", "cloth", bias=0.0, mask=m2)
            for x in range(16):
                ob.px(x, 4, trim.base if isinstance(trim, Mat) else tr)
            # open front: no coat on the inner front columns
            for y in range(0, 5):
                ob.clear(4 + (3 if leg == "right_leg" else 0), y)
    for arm in ("right_arm", "left_arm"):
        if sleeves == "none":
            continue
        last = 9 if sleeves == "long" else 3
        sk.fill(arm, white, "cloth", rows=(0, last), top=True, seed="sleeve")
        ab = sk.band(arm, 0, white)
        for x in range(16):
            ab.px(x, last, tr)
        if gloves:
            sk.fill(arm, mix_mat(gloves), "smooth", rows=(last + 1, 11), bottom=True, seed="glove")
        ob = sk.band(arm, 1, white)
        m = np.zeros((12, 16), bool)
        m[last - 2:last + 1, :] = True
        shade(ob, white, sk.seed + arm + "cuff", "cloth", bias=-0.03, mask=m)
        for x in range(16):
            ob.px(x, last, tr)
    if collar:
        # raised collar on the jacket layer (back and sides of the neck)
        jo = sk.band("body", 1, white)
        for x in range(24):
            if 5 <= x <= 10 and open_jacket:
                continue
            jo.px(x, 0, white.light)
            jo.px(x, 1, white.base if x % 5 else white.dark)
        for x in (4, 11):
            jo.px(x, 0, tr)
            jo.px(x, 1, tr)


def _rect_mask(w, h, x0, y0, x1, y1):
    m = np.zeros((h, w), bool)
    m[y0:y1 + 1, x0:x1 + 1] = True
    return m


def mix_mat(c, style="plain"):
    if isinstance(c, Mat):
        return c
    return Mat(c, style=style)


# ============================================================================ the model
class NpcModel(Model):
    def __init__(self, mid, scale=(1.0, 1.0, 1.0), seed=None):
        super().__init__(mid, density=1.0, tex_max=256, rig="npc")
        if isinstance(scale, (int, float)):
            scale = (scale, scale, scale)
        self.scale = tuple(float(s) for s in scale)
        self.skin = Skin(seed or mid)
        self.sway = []              # (bone, kind, index, gain)
        self.extra_arms = []        # (bone, source bone, lag seconds)
        self.params.update(grip="one", heavy=False, walk_len=1.0, stride=32, arm_swing=26, special="spin",
                           draw_from="hip", pose={}, family="soul_reaper")

    # --------------------------------------------------------------- rig
    def build_rig(self):
        self.bone("body", "root", (0, 12, 0))
        self.bone("head", "body", (0, 24, 0))
        self.bone("right_arm", "body", (-5, 22, 0))
        self.bone("left_arm", "body", (5, 22, 0))
        self.bone("right_leg", "root", (-2, 12, 0))
        self.bone("left_leg", "root", (2, 12, 0))
        for part in SKIN_BOX:
            self.skin_cube(part, part, 0)
            self.skin_cube(part, part, 1)
        return self

    def skin_cube(self, part, bone, layer, origin=None, size=None, rot=None, piv=None):
        w, h, d = SKIN_BOX[part][2]
        o = origin or PART_ORIGIN[part]
        s = size or (w, h, d)
        inf = None if layer == 0 else OVERLAY_INFLATE.get(part, LIMB_INFLATE)
        c = self[bone].cube(s, o=o, mat=GREY, inflate=inf, rot=rot, piv=piv)
        c.skin = (part, layer)
        return c

    def add_sway(self, bone, kind, index=0, gain=1.0):
        self.sway.append((bone, kind, index, gain))

    # --------------------------------------------------------------- texture
    def pack(self):
        parts = [c for c in self.all_cubes() if getattr(c, "skin", None) is None]
        for W, H in [(128, 64), (128, 128), (256, 128), (256, 256)]:
            regions = [(64, 0, W, 64)] + ([(0, 64, W, H)] if H > 64 else [])
            placed = _pack_regions(parts, regions)
            if placed is not None:
                break
        else:
            raise RuntimeError("could not pack " + self.id)
        self.tex_w, self.tex_h, self.used_density = W, H, 1.0
        for c in self.all_cubes():
            sk = getattr(c, "skin", None)
            if sk is not None:
                part, layer = sk
                uv0, uv1, dims = SKIN_BOX[part]
                u, v = uv0 if layer == 0 else uv1
                c.uv = dict(box_faces(u, v, *dims))
        for c, u, v, (tx, ty, tz) in placed:
            faces = box_faces(u, v, tx, ty, tz)
            c.uv = {f: r for f, r in faces.items() if r[2] > 0 and r[3] > 0 and f not in c.hide}
        self._apply_scale()

    def _apply_scale(self):
        sx, sy, sz = self.scale
        if (sx, sy, sz) == (1.0, 1.0, 1.0):
            return
        avg = (sx + sy + sz) / 3.0
        for n in self.order:
            b = self.bones[n]
            b.pivot = (b.pivot[0] * sx, b.pivot[1] * sy, b.pivot[2] * sz)
            for c in b.cubes:
                c.o = (c.o[0] * sx, c.o[1] * sy, c.o[2] * sz)
                c.s = (c.s[0] * sx, c.s[1] * sy, c.s[2] * sz)
                if c.piv is not None:
                    c.piv = (c.piv[0] * sx, c.piv[1] * sy, c.piv[2] * sz)
                if c.inflate:
                    c.inflate = c.inflate * avg

    def paint(self):
        W, H = self.tex_w, self.tex_h
        img = np.zeros((H, W, 4), dtype=np.uint8)
        glow = np.zeros((H, W, 4), dtype=np.uint8)
        img[0:64, 0:64] = self.skin.a
        glow[0:64, 0:64] = self.skin.g
        lo, hi = self.extent()
        Hm = max(1.0, hi[1])
        for ci, c in enumerate(self.all_cubes()):
            if getattr(c, "skin", None) is not None:
                continue
            for face, (u, v, w, h) in c.uv.items():
                fc = self.face_canvases(ci, c, face, w, h)[1]
                img[v:v + h, u:u + w] = fc.rgba
                glow[v:v + h, u:u + w] = fc.glowa
        from PIL import Image
        self.texture = Image.fromarray(img, "RGBA")
        self.glow = Image.fromarray(glow, "RGBA") if glow[:, :, 3].any() else None
        # The same picture K times finer on the same UV layout (the model file does not change: GeckoLib scales
        # UVs by the size written in it). See hd_npc.py.
        import hd_npc
        k = hd_npc.factor(self)
        if k > 1:
            self.texture, self.glow = hd_npc.paint(self, k)

    def face_canvases(self, ci, c, face, w, h):
        """One face of a 3D part at 1x: (shading alone as an RGBA array, the finished FaceCanvas with what the
        NPC's script paints and draws on it). hd_npc.py lays the difference over its own paint."""
        fc = FaceCanvas(c, face, w, h, c.mat.ramp)
        st = PART_STYLE.get(c.mat.style, c.mat.style)
        shade(fc, c.mat, "%s/%d/%s" % (self.id, ci, face), st, bias=SIDE_BIAS[face] + 0.04,
              grad=0.12 if face not in ("up", "down") else 0.0)
        if w >= 3 and h >= 3 and face not in ("up", "down"):
            for x in range(w):
                fc.px(x, h - 1, c.mat.dark if fc.get(x, h - 1)[3] else (0, 0, 0, 0))
        base = fc.rgba.copy()
        if c.paint is not None:
            c.paint(fc, face)
        for faces, fn in c.decals:
            if face in faces or "all" in faces or ("sides" in faces and face in ("north", "south", "east", "west")):
                fn(fc)
        return base, fc


def _pack_regions(cubes, regions):
    items = []
    for idx, c in enumerate(cubes):
        tx, ty, tz = c.texel_dims(1.0)
        items.append((tz + ty, 2 * (tz + tx), idx, c, (tx, ty, tz)))
    items.sort(key=lambda it: (-it[0], -it[1], it[2]))
    placed = []
    ri = 0
    x0, y0, x1, y1 = regions[0]
    x, y, shelf = x0, y0, 0
    for bh, bw, idx, c, dims in items:
        while True:
            if bw > x1 - x0 or bh > y1 - y0:
                # does not fit this region at all: try the next
                ri += 1
                if ri >= len(regions):
                    return None
                x0, y0, x1, y1 = regions[ri]
                x, y, shelf = x0, y0, 0
                continue
            if x + bw > x1:
                y += shelf
                x, shelf = x0, 0
            if y + bh > y1:
                ri += 1
                if ri >= len(regions):
                    return None
                x0, y0, x1, y1 = regions[ri]
                x, y, shelf = x0, y0, 0
                continue
            break
        placed.append((c, x, y, dims))
        x += bw
        shelf = max(shelf, bh)
    return placed


# ============================================================================ 3D gear helpers
def d_kanji(rows, col="#1a1a1e", y0=1):
    """Decal: a pixel glyph (list of strings, '#' = ink) centred on a face."""
    def fn(fc):
        gw = max(len(r) for r in rows)
        xo = (fc.w - gw) // 2
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch == "#":
                    fc.px(xo + i, y0 + j, col)
    return fn


KANJI = {
    1: ["", "#####"],
    2: [".###.", "", "#####"],
    6: ["..#..", "#####", "", ".#.#.", "#...#"],
    10: ["..#..", "#####", "..#..", "..#.."],
    11: ["..#..", "#####", "..#..", "..#..", "", "#####"],
}


def d_rag(depth=3, seed="rag"):
    """Decal: ragged, torn bottom edge (transparent notches)."""
    def fn(fc):
        for x in range(fc.w):
            k = int(h01(seed, fc.face, x) * (depth + 1))
            if x % 3 == 0:
                k = max(k, depth - 1)
            for y in range(fc.h - k, fc.h):
                fc.clear(x, y)
    return fn


def d_hem(col, rows=1):
    def fn(fc):
        for y in range(fc.h - rows, fc.h):
            for x in range(fc.w):
                fc.px(x, y, col)
    return fn


def d_edge_band(col, side="left", width=1):
    def fn(fc):
        for y in range(fc.h):
            for k in range(width):
                fc.px(k if side == "left" else fc.w - 1 - k, y, col)
    return fn


def d_fill(col):
    def fn(fc):
        fc.rgba[:, :] = rgb(col)
    return fn


def d_stripes(c1, c2, period=2, vertical=True):
    def fn(fc):
        for y in range(fc.h):
            for x in range(fc.w):
                k = (x if vertical else y) // period % 2
                fc.px(x, y, c1 if k == 0 else c2)
    return fn


def d_wrap(col, step=2):
    """Diagonal cord wrap (sword grips, braids)."""
    def fn(fc):
        for y in range(fc.h):
            for x in range(fc.w):
                if (x + y) % step == 0:
                    fc.px(x, y, col)
    return fn


def coat(m, mat, length=7, kanji=None, ragged=False, name="haori", front=True, trim=None, front_w=2.3,
         lower_front=True, side_w=4.6, inner=None, back_w=9.0, top=24.4, back_extra=0.0, kanji_y=1):
    """Captain's haori / long coat: a thin shell 0.5 px outside the torso (back panel + two front strips, open
    front) and three hanging lower panels: <name>_back (back and sides) and skirt_front_left/right."""
    h = m.bone(name, "body", (0, 24, 0))
    up = top - 12.0
    bk = h.cube((8.0, up, 0.5), o=(-4.0, 12.0, 2.35), mat=mat)
    if kanji:
        bk.decal("south", d_kanji(KANJI[kanji], y0=kanji_y))
    if front:
        lf = h.cube((front_w, up, 0.5), o=(4.25 - front_w, 12.0, -2.85), mat=mat)
        rf = h.cube((front_w, up, 0.5), o=(-4.25, 12.0, -2.85), mat=mat)
        if trim:
            lf.decal("north", d_edge_band(trim, "left"))
            rf.decal("north", d_edge_band(trim, "right"))
    L = length
    hb = m.bone(name + "_back", name, (0, 12, 2.6))
    back = hb.cube((back_w, L + back_extra, 0.5), o=(-back_w / 2, 12 - L - back_extra, 2.35), mat=mat)
    sides = [hb.cube((0.5, L, side_w), o=(4.3, 12 - L, 2.35 - side_w), mat=mat),
             hb.cube((0.5, L, side_w), o=(-4.8, 12 - L, 2.35 - side_w), mat=mat)]
    m.add_sway(name + "_back", "cloth_back")
    panels = [back] + sides
    if lower_front:
        fl = m.bone("skirt_front_left", name, (3.0, 12, -2.6))
        fr = m.bone("skirt_front_right", name, (-3.0, 12, -2.6))
        pl = fl.cube((2.9, L, 0.5), o=(1.9, 12 - L, -2.85), mat=mat)
        pr = fr.cube((2.9, L, 0.5), o=(-4.8, 12 - L, -2.85), mat=mat)
        if trim:
            pl.decal("north", d_edge_band(trim, "left"))
            pr.decal("north", d_edge_band(trim, "right"))
        panels += [pl, pr]
        m.add_sway("skirt_front_left", "skirt_left")
        m.add_sway("skirt_front_right", "skirt_right")
    if ragged:
        for i, p in enumerate(panels):          # seed by panel index (id() changed every run)
            p.decal("sides", d_rag(3, "%s/rag%d" % (m.id, i)))
    return panels


def katana(m, parent="right_arm", name="sword", hand=(-6.0, 13.5, 0.0), blade_len=14.0, hilt="#2a2a32",
           wrap="#d8d8d0", guard="#8a7040", blade="#d4dbe2", rot=(-12, 0, 0), width=1.2, guard_size=2.4,
           notched=False, pommel=None, glow=False):
    """A katana in the hand: grip along Z through the fist, guard, blade pointing forward (-Z)."""
    b = m.bone(name, parent, hand, rot=rot)
    x, y, z = hand
    g = b.cube((1.0, 1.0, 4.4), c=(x, y, z + 0.2), mat=mix_mat(hilt, "smooth"))
    g.decal("sides", d_wrap(wrap, 2))
    b.cube((guard_size, guard_size, 0.5), c=(x, y, z - 2.25), mat=mix_mat(guard, "smooth"))
    bm = Mat(blade, light="#ffffff", style="smooth")
    bl = b.cube((0.5, width, blade_len), o=(x - 0.25, y - width / 2, z - 2.5 - blade_len), mat=bm)
    bl.hd = "blade"           # hd_npc.py paints it as steel: back, ridge line, temper line, edge

    def edge(fc):
        if fc.face in ("east", "west"):
            for xx in range(fc.w):
                fc.px(xx, fc.h - 1, "#ffffff")
                if notched and xx % 3 == 1:
                    fc.clear(xx, fc.h - 1)
                    if fc.h > 1:
                        fc.clear(xx, 0) if xx % 6 == 4 else None
    bl.decal("all", edge)
    if pommel:
        b.cube((1.2, 1.2, 0.5), c=(x, y, z + 2.6), mat=mix_mat(pommel, "smooth"))
    return b


def scabbard(m, side="left", sheath="#1e1e26", hilt="#2a2a32", wrap="#d8d8d0", guard="#8a7040", length=13.0,
             bone="body", name=None, y=12.6, angle=-24, x=None):
    """A sheathed sword through the sash at the hip: hilt forward-up, scabbard sloping back-down."""
    sg = 1 if side == "left" else -1
    xx = x if x is not None else sg * 4.85
    b = m.bone(name or ("scabbard_" + side), bone, (xx, y, -2.6), rot=(angle, 0, 0))
    b.cube((1.0, 1.0, 4.0), o=(xx - 0.5, y - 0.5, -6.6), mat=mix_mat(hilt, "smooth")).decal("sides", d_wrap(wrap, 2))
    b.cube((2.0, 2.0, 0.5), c=(xx, y, -2.35), mat=mix_mat(guard, "smooth"))
    b.cube((1.0, 1.4, length), o=(xx - 0.5, y - 0.7, -2.1), mat=mix_mat(sheath, "smooth"))
    return b


def chain_bones(m, prefix, parent, start, seg_len, n, kind="hang", gain=1.0, rot=None):
    """n bones hanging downwards from start, each seg_len long; returns the bone list."""
    out = []
    x, y, z = start
    p = parent
    for i in range(n):
        name = "%s_%d" % (prefix, i + 1)
        m.bone(name, p, (x, y - i * seg_len, z), rot=rot if i == 0 else None)
        m.add_sway(name, kind, i, gain)
        out.append(name)
        p = name
    return out


# ============================================================================ animation set
Z = (0, 0, 0)


def _get(d, bone, ch=ROT):
    return d.get(bone, {}).get(ch, [0, 0, 0])


def finish(m, fn, kind, L, loop):
    """Wrap a pose function: add secondary motion (cloth, chains, wings, extra arms), constant pose offsets,
    and scale positions to the rig scale."""
    sx, sy, sz = m.scale
    pose_add = m.params.get("pose", {})

    def lagged(t, lag):
        tt = t - lag
        if loop is True:
            tt %= L
        else:
            tt = max(0.0, tt)
        return fn(tt)

    def g(t):
        d = fn(t)
        dl = lagged(t, 0.1)
        dl2 = lagged(t, 0.2)
        for b, rot in pose_add.get("*", {}).items():
            put(d, b, rot=rot)
        for b, rot in pose_add.get(kind, {}).items():
            put(d, b, rot=rot)
        secondary(m, d, dl, dl2, t, kind, L)
        for bone, src, lag in m.extra_arms:
            dd = lagged(t, lag)
            put(d, bone, rot=_get(dd, src))
        for b, chs in d.items():
            if POS in chs:
                p = chs[POS]
                chs[POS] = [p[0] * sx, p[1] * sy, p[2] * sz]
        return d
    return g


def secondary(m, d, dl, dl2, t, kind, L):
    lr = _get(d, "left_leg")[0]
    rr = _get(d, "right_leg")[0]
    b1 = _get(dl, "body")
    b2 = _get(dl2, "body")
    r1 = _get(dl, "root")
    moving = kind in ("walk", "fly")
    per = L if kind in ("idle", "walk", "fly") else 1.0
    for bone, sk, i, gain in m.sway:
        if sk == "cloth_back":
            rx = 3 + max(0.0, lr, rr) * 0.85 - b1[0] * 0.6 - r1[0] * 0.5
            if kind == "walk":
                rx += 6 + 3 * S(t, L / 2)
            elif kind == "fly":
                rx += 38 + 5 * S(t, L)
            elif kind == "idle":
                rx += 1.2 * S(t, L, 0.2)
            put(d, bone, rot=(rx * gain, -b1[1] * 0.3, -b1[2] * 0.6))
        elif sk in ("skirt_left", "skirt_right"):
            leg = lr if sk == "skirt_left" else rr
            other = rr if sk == "skirt_left" else lr
            rx = min(0.0, leg) * 0.95 - b1[0] * 0.5 - r1[0] * 0.5 - 1.5
            rx += max(0.0, -other) * 0.0
            if kind == "fly":
                rx += 28 + 4 * S(t, L, 0.3)
            rz = 4 if sk == "skirt_left" else -4
            put(d, bone, rot=(rx * gain, 0, (rz if kind == "fly" else 0)))
        elif sk == "hang":
            src = b1 if i == 0 else b2
            sw = 0.0
            if kind == "walk":
                sw = 4 * S(t, L / 2, -0.1 * i)
            elif kind == "fly":
                sw = 30 / (i + 1) + 4 * S(t, L, -0.15 * i)
            elif kind == "idle":
                sw = 1.0 * S(t, L, -0.1 * i)
            rx = (-src[0] * 0.6 - r1[0] * 0.4) / (i + 1) + sw
            put(d, bone, rot=(rx * gain, 0, -src[2] * 0.5 * gain + (2 * S(t, per, 0.1 * i) if moving else 0)))
        elif sk == "hang_side":
            src = b1 if i == 0 else b2
            sw = 3 * S(t, L / 2, -0.1 * i) if kind == "walk" else (1.0 * S(t, L, -0.1 * i) if kind == "idle" else 0)
            put(d, bone, rot=((-src[0] * 0.5 + sw) * gain, 0, -src[2] * 0.6 * gain))
        elif sk == "tail":
            amp = 7 + 3 * i
            if kind == "walk":
                ry = amp * 1.4 * S(t, L, -0.12 * i)
            elif kind == "idle":
                ry = amp * S(t, L, -0.12 * i)
            elif kind == "fly":
                ry = amp * 0.6 * S(t, L, -0.12 * i)
            else:
                ry = -_get(dl if i < 2 else dl2, "body")[1] * 0.5 + 0.6 * amp * S(t, per, -0.12 * i)
            rx = 3 * S(t, per, 0.25 - 0.1 * i) + (8 if kind == "fly" else 0)
            put(d, bone, rot=(rx * gain, ry * gain, 0))
        elif sk in ("wing_left", "wing_right"):
            sg = 1 if sk == "wing_left" else -1
            if kind == "fly":
                flap = 12 + 38 * S(t, L, 0.0)
                fold = 10 - 8 * S(t, L, 0.25)
            elif kind == "idle":
                flap = 4 + 3 * S(t, L, 0.1)
                fold = 28 + 2 * S(t, L, 0.3)
            elif kind == "walk":
                flap = 3 + 2 * S(t, L / 2)
                fold = 34
            elif kind in ("release", "roar"):
                k = min(1.0, t / 0.5) * (1 if t < L - 0.3 else max(0.0, (L - t) / 0.3))
                flap = 4 + 40 * k
                fold = 28 - 26 * k
            elif kind == "die":
                k = min(1.0, t / 1.2)
                flap = 4 - 30 * k
                fold = 28 + 10 * k
            else:
                k = math.sin(math.pi * min(1.0, t / max(0.01, L)))
                flap = 4 + 24 * k
                fold = 28 - 20 * k
            if i == 1:          # outer wing segment: follows with a lag
                flap = flap * 0.5 + 8
                fold = fold * 0.4
            put(d, bone, rot=(0, -sg * fold * gain, -sg * flap * gain))
        elif sk == "ear":
            put(d, bone, rot=(3 * S(t, per, 0.1) - (12 if kind in ("hurt", "die") else 0), 0, 0))


def pose_fn(parts):
    """Combine {bone: track or (track, ch)} into a pose function."""
    def fn(t):
        d = {}
        for bone, spec in parts.items():
            if isinstance(spec, tuple):
                tr_, ch = spec
            else:
                tr_, ch = spec, ROT
            v = tr_(t)
            if ch == ROT:
                put(d, bone, rot=v)
            else:
                put(d, bone, pos=v)
        return d
    return fn


def standard_set(m, extra=()):
    """The shared animation set. m.params:
    grip: one | two | none | staff | dual | polearm | pistols | cane | pockets
    heavy: bool; special: spin | smash | pounce | flurry; walk_len; stride; arm_swing; draw_from: hip | back | none
    pose: {clip kind or '*': {bone: rot}} constant additions.  extra: names to add (challenge, yield, release, roar,
    fly, slam, trade)."""
    p = m.params
    out = []
    grip = p["grip"]
    heavy = p["heavy"]

    def add(name, kind, L, loop, fn):
        out.append(clip(m, name, L, loop, finish(m, fn, kind, L, loop)))

    def arms_hold(d, k=1.0):
        """Resting arm offsets that hold the weapon."""
        if grip == "one":
            put(d, "right_arm", rot=(-12 * k, 0, 2 * k))
        elif grip == "two":
            put(d, "right_arm", rot=(-30 * k, -10 * k, -6 * k))
            put(d, "left_arm", rot=(-30 * k, 14 * k, 18 * k))
        elif grip == "staff":
            put(d, "right_arm", rot=(-14 * k, 0, 4 * k))
        elif grip == "cane":
            put(d, "right_arm", rot=(-12 * k, 0, 6 * k))
        elif grip == "dual":
            put(d, "right_arm", rot=(-14 * k, 0, 6 * k))
            put(d, "left_arm", rot=(-14 * k, 0, -6 * k))
        elif grip == "polearm":
            put(d, "right_arm", rot=(-22 * k, 0, 6 * k))
        elif grip == "pistols":
            put(d, "right_arm", rot=(-10 * k, 0, 8 * k))
            put(d, "left_arm", rot=(-10 * k, 0, -8 * k))
        elif grip == "pockets":
            put(d, "right_arm", rot=(10 * k, 0, 3 * k))
            put(d, "left_arm", rot=(10 * k, 0, -3 * k))

    # ---------------------------------------------------------------- idle
    L = 3.2 if not heavy else 4.0

    def idle(t):
        d = {}
        br = S(t, L)
        put(d, "body", rot=(1.0 * br, 0, -1.0 * S(t, L, 0.25)))
        put(d, "root", pos=(0.35 * S(t, L, 0.25), 0, 0))
        put(d, "head", rot=(-1.2 * br, 3 * S(t, L, 0.6), 1.0 * S(t, L, 0.25)))
        put(d, "right_arm", rot=(1.5 * br, 0, 2.5 + 1.5 * br))
        put(d, "left_arm", rot=(-1.5 * br, 0, -2.5 - 1.5 * br))
        put(d, "right_leg", rot=(0, 0, 1.0 + 0.8 * S(t, L, 0.25)))
        put(d, "left_leg", rot=(0, 0, -1.0 + 0.8 * S(t, L, 0.25)))
        arms_hold(d)
        for b in ("sword", "staff", "axe_right", "axe_left", "weapon"):
            put(d, b, rot=(1.5 * br, 0, 0))
        return d
    add("misc.idle", "idle", L, True, idle)

    # ---------------------------------------------------------------- walk
    L = p["walk_len"]
    st = p["stride"]
    sw = p["arm_swing"]

    def walk(t):
        d = {}
        s = S(t, L)
        put(d, "right_leg", rot=(st * s, 0, 0))
        put(d, "left_leg", rot=(-st * s, 0, 0))
        k_r = 0.35 if grip in ("one", "staff", "cane", "polearm", "two") else 1.0
        k_l = 0.35 if grip in ("two",) else 1.0
        if grip == "pockets":
            k_r = k_l = 0.15
        put(d, "right_arm", rot=(-sw * s * k_r, 0, 2))
        put(d, "left_arm", rot=(sw * s * k_l, 0, -2))
        put(d, "root", pos=(0, 0.45 * S(t, L / 2, 0.25) - 0.2, 0))
        put(d, "body", rot=(3 + (3 if heavy else 0), 4 * s, (2.5 * s if heavy else 0)))
        put(d, "head", rot=(-2, -3 * s, 0))
        arms_hold(d)
        return d
    add("move.walk", "walk", L, True, walk)

    # ---------------------------------------------------------------- strike: overhead diagonal slash, ~0.5 s
    sp = 1.3 if heavy else 1.0
    L = 0.5 * sp
    T = lambda a: a * sp  # noqa: E731
    if grip == "polearm":
        arm = track([(0, Z), (T(0.18), (-95, 0, 30), "out"), (T(0.3), (-80, 0, -10), "in"), (T(0.38), (-70, 0, -18)),
                     (L, Z)])
        bod = track([(0, Z), (T(0.18), (0, 45, 0), "out"), (T(0.3), (8, -40, 0), "in"), (T(0.38), (8, -48, 0)), (L, Z)])
    else:
        arm = track([(0, Z), (T(0.17), (-160, 10, 22), "out"), (T(0.27), (-38, -10, -24), "in"),
                     (T(0.35), (-22, -14, -28), "out"), (L, Z)])
        bod = track([(0, Z), (T(0.17), (-6, 22, 0), "out"), (T(0.27), (12, -24, 0), "in"), (T(0.35), (14, -28, 0)),
                     (L, Z)])
    wrist = track([(0, Z), (T(0.17), (-20, 0, 0), "out"), (T(0.27), (35, 0, 0), "in"), (T(0.35), (30, 0, 0)), (L, Z)])
    leg = track([(0, (0,)), (T(0.17), (-0.3,)), (T(0.27), (1,), "in"), (T(0.38), (1,)), (L, (0,))])

    def strike(t):
        d = {}
        a = arm(t)
        put(d, "right_arm", rot=a)
        b = bod(t)
        put(d, "body", rot=b)
        put(d, "head", rot=(-b[0] * 0.5, -b[1] * 0.6, 0))
        k = leg(t)[0]
        put(d, "left_leg", rot=(-22 * k, 0, 0))
        put(d, "right_leg", rot=(16 * k, 0, 0))
        put(d, "root", pos=(0, -0.8 * max(0.0, k), -1.5 * k))
        if grip in ("two", "polearm"):
            put(d, "left_arm", rot=(a[0] * 0.95, a[1] + 18, -a[2] * 0.2 + 22))
        elif grip == "dual":
            aa = arm(max(0.0, t - T(0.09)))
            put(d, "left_arm", rot=(aa[0], -aa[1], -aa[2]))
        else:
            put(d, "left_arm", rot=(-10 - 15 * max(0.0, k), 0, -12))
        w = wrist(t)
        for bn in ("sword", "weapon", "staff", "axe_right"):
            put(d, bn, rot=w)
        if grip == "dual":
            put(d, "axe_left", rot=wrist(max(0.0, t - T(0.09))))
        return d
    add("attack.strike", "strike", L, False, strike)

    # ---------------------------------------------------------------- cast: arm thrust forward, ~0.8 s
    L = 0.8
    arm = track([(0, Z), (0.22, (-55, 0, 18), "out"), (0.34, (-98, -6, -2), "in"), (0.42, (-90, -6, -2), "out"),
                 (0.62, (-92, -6, -2)), (L, Z)])
    bod = track([(0, Z), (0.22, (-4, 14, 0), "out"), (0.34, (6, -16, 0), "in"), (0.62, (5, -14, 0)), (L, Z)])
    rp = track([(0, Z), (0.22, (0, 0, 0.5)), (0.34, (0, 0, -1.2), "in"), (0.42, (0, 0, -0.9)), (0.62, (0, 0, -1)),
                (L, Z)])

    def cast(t):
        d = {}
        a = arm(t)
        put(d, "right_arm", rot=a)
        if grip in ("pistols", "dual"):
            put(d, "left_arm", rot=(a[0], -a[1], -a[2]))
        else:
            put(d, "left_arm", rot=(12 * min(1.0, t / 0.34) * (1 if t < 0.62 else (L - t) / 0.18), 0, -10))
        b = bod(t)
        put(d, "body", rot=b)
        put(d, "head", rot=(-b[0], -b[1] * 0.8, 0))
        put(d, "root", pos=rp(t))
        k = min(1.0, t / 0.34) * (1 if t < 0.62 else max(0.0, (L - t) / 0.18))
        put(d, "left_leg", rot=(-12 * k, 0, 0))
        put(d, "right_leg", rot=(10 * k, 0, 0))
        for bn in ("sword", "weapon", "staff"):
            put(d, bn, rot=(70 * k if grip in ("one", "two") else 0, 0, 0))
        return d
    add("attack.cast", "cast", L, False, cast)

    # ---------------------------------------------------------------- special, ~0.9 s
    L = 0.9 * (1.25 if heavy else 1.0)
    mode = p["special"]
    if mode == "spin":
        spin = track([(0, Z), (0.15 * L / 0.9, (0, 30, 0), "out"), (0.62 * L / 0.9, (0, -360, 0), "io"), (L, (0, -360, 0))])
        armr = track([(0, Z), (0.15, (-60, 0, 70), "out"), (0.6, (-70, 0, 80)), (0.75, (-30, 0, 20)), (L, Z)])
        arml = track([(0, Z), (0.15, (-40, 0, -60), "out"), (0.6, (-40, 0, -65)), (0.75, (-10, 0, -15)), (L, Z)])
        crouch = track([(0, Z), (0.15, (0, -1.2, 0), "out"), (0.62, (0, -1.2, 0)), (0.8, Z)])

        def special(t):
            d = {}
            put(d, "root", rot=spin(t), pos=crouch(t))
            put(d, "right_arm", rot=armr(t))
            put(d, "left_arm", rot=arml(t))
            put(d, "body", rot=(8 * math.sin(math.pi * min(1.0, t / 0.75)), 0, 0))
            put(d, "right_leg", rot=(-8, 0, 6 * min(1, t / 0.15)))
            put(d, "left_leg", rot=(8, 0, -6 * min(1, t / 0.15)))
            put(d, "sword", rot=(30 * math.sin(math.pi * min(1.0, t / 0.75)), 0, 0))
            if grip == "dual":
                put(d, "axe_left", rot=(30 * math.sin(math.pi * min(1.0, t / 0.75)), 0, 0))
            return d
    elif mode == "smash":
        armr = track([(0, Z), (0.38 * L, (-175, 0, 10), "out"), (0.52 * L, (-40, 0, -8), "in"), (0.75 * L, (-35, 0, -8)),
                      (L, Z)])
        bod = track([(0, Z), (0.38 * L, (-12, 0, 0), "out"), (0.52 * L, (30, 0, 0), "in"), (0.75 * L, (28, 0, 0)), (L, Z)])
        rp = track([(0, Z), (0.38 * L, (0, 1.0, 0.5), "out"), (0.52 * L, (0, -2.5, -1.5), "in"), (0.75 * L, (0, -2.5, -1.5)),
                    (L, Z)])
        wr = track([(0, Z), (0.38 * L, (-30, 0, 0)), (0.52 * L, (40, 0, 0), "in"), (0.75 * L, (40, 0, 0)), (L, Z)])

        def special(t):
            d = {}
            a = armr(t)
            put(d, "right_arm", rot=a)
            put(d, "left_arm", rot=(a[0], 0, -a[2]) if grip in ("dual",) else (a[0], 14, 24))
            put(d, "body", rot=bod(t))
            put(d, "head", rot=(-bod(t)[0] * 0.4, 0, 0))
            put(d, "root", pos=rp(t))
            k = max(0.0, -rp(t)[1] / 2.5)
            put(d, "left_leg", rot=(-25 * k, 0, -4 * k))
            put(d, "right_leg", rot=(20 * k, 0, 4 * k))
            for bn in ("sword", "weapon", "staff", "axe_right", "axe_left"):
                put(d, bn, rot=wr(t))
            return d
    elif mode == "pounce":
        rp = track([(0, Z), (0.25, (0, -2.5, 1), "out"), (0.45, (0, 3.0, -7), "out"), (0.62, (0, -1.0, -9), "in"),
                    (0.75, (0, -1.0, -9)), (L, Z)])
        bod = track([(0, Z), (0.25, (25, 0, 0), "out"), (0.45, (35, 0, 0)), (0.62, (20, 0, 0)), (L, Z)])
        arms = track([(0, Z), (0.25, (20, 0, 10), "out"), (0.45, (-150, 0, 25), "out"), (0.62, (-60, 0, 10), "in"),
                      (L, Z)])

        def special(t):
            d = {}
            put(d, "root", pos=rp(t))
            b = bod(t)
            put(d, "body", rot=b)
            put(d, "head", rot=(-b[0] * 0.8, 0, 0))
            a = arms(t)
            put(d, "right_arm", rot=a)
            put(d, "left_arm", rot=(a[0], 0, -a[2]))
            k = math.sin(math.pi * min(1.0, t / 0.62))
            put(d, "right_leg", rot=(30 * k, 0, 0))
            put(d, "left_leg", rot=(-35 * k, 0, 0))
            return d
    else:  # flurry: three fast slashes
        def special(t):
            d = {}
            for i, (t0, sgn) in enumerate(((0.0, 1), (0.27, -1), (0.54, 1))):
                u = (t - t0) / 0.27
                if 0 <= u <= 1:
                    k = math.sin(math.pi * u)
                    put(d, "right_arm", rot=(-90 - 40 * k * (1 - u), sgn * 40 * (u - 0.5), 0))
                    put(d, "body", rot=(5, -sgn * 30 * (u - 0.5), 0))
            put(d, "left_arm", rot=(-20, 0, -15))
            put(d, "left_leg", rot=(-15, 0, 0))
            put(d, "right_leg", rot=(10, 0, 0))
            return d
    add("attack.special", "special", L, False, special)

    # ---------------------------------------------------------------- hurt: 0.15 s flinch
    L = 0.15
    f = track([(0, (0,)), (0.05, (1,), "out"), (L, (0,))])

    def hurt(t):
        k = f(t)[0]
        d = {}
        put(d, "body", rot=(-9 * k, 4 * k, 0))
        put(d, "head", rot=(-12 * k, 6 * k, 0))
        put(d, "right_arm", rot=(-10 * k, 0, 12 * k))
        put(d, "left_arm", rot=(-10 * k, 0, -12 * k))
        put(d, "root", pos=(0, 0, 0.7 * k))
        arms_hold(d)
        return d
    add("misc.hurt", "hurt", L, False, hurt)

    # ---------------------------------------------------------------- die: to the knees, then forward
    L = 1.7
    rp = track([(0, Z), (0.15, (0, 0, 0.6)), (0.55, (0, -6.0, 0.4), "in"), (0.8, (0, -6.0, 0.4)),
                (1.35, (0, 3.2, -1.0), "in"), (1.5, (0, 3.6, -1.0), "out"), (L, (0, 3.2, -1.0), "in")])
    rr = track([(0, Z), (0.8, Z), (1.35, (86, 0, 0), "in"), (1.5, (82, 0, 0), "out"), (L, (86, 0, 0), "in")])
    legs = track([(0, Z), (0.15, (-6, 0, 0)), (0.55, (60, 0, 0), "in"), (0.8, (60, 0, 0)), (1.35, (8, 0, 0)), (L, (4, 0, 0))])
    bod = track([(0, Z), (0.15, (-12, 0, 0), "out"), (0.55, (14, 0, 0)), (0.8, (20, 0, 4)), (1.35, (4, 0, 0)), (L, (0, 0, 0))])
    hd = track([(0, Z), (0.15, (-15, 0, 0), "out"), (0.55, (20, 0, 0)), (0.8, (25, 0, 0)), (1.35, (-10, 30, 0)),
                (L, (-12, 35, 0))])
    arms = track([(0, Z), (0.15, (-20, 0, 15), "out"), (0.55, (-8, 0, 6)), (0.8, (-5, 0, 4)), (1.35, (-15, 0, 8)),
                  (L, (-10, 0, 6))])

    def die(t):
        d = {}
        put(d, "root", pos=rp(t), rot=rr(t))
        lg = legs(t)
        put(d, "right_leg", rot=lg)
        put(d, "left_leg", rot=(lg[0] * 0.95, 0, 0))
        put(d, "body", rot=bod(t))
        put(d, "head", rot=hd(t))
        a = arms(t)
        put(d, "right_arm", rot=a)
        put(d, "left_arm", rot=(a[0], 0, -a[2]))
        return d
    add("misc.die", "die", L, "hold", die)

    # ---------------------------------------------------------------- optional clips
    if "challenge" in extra:
        L = 1.8
        df = p["draw_from"]
        if df == "back":
            reach = (-170, 0, -15)
        elif df == "hip":
            reach = (-35, 30, -38)
        else:
            reach = (-60, 0, 0)
        arm = track([(0, Z), (0.35, reach, "out"), (0.7, (-92, 0, 4), "io"), (1.0, (-90, 0, 4)), (1.25, (-30, 0, 0)),
                     (1.55, (-25, 0, 0)), (L, Z)])
        bod = track([(0, Z), (0.35, (4, -12, 0)), (0.7, (-2, 6, 0)), (1.0, (0, 0, 0)), (1.25, (32, 0, 0), "io"),
                     (1.55, (32, 0, 0)), (L, Z)])
        hd = track([(0, Z), (1.0, (-4, 0, 0)), (1.25, (18, 0, 0)), (1.55, (18, 0, 0)), (L, Z)])

        def challenge(t):
            d = {}
            put(d, "right_arm", rot=arm(t))
            put(d, "body", rot=bod(t))
            put(d, "head", rot=hd(t))
            k = min(1.0, max(0.0, (t - 1.0) / 0.25)) * (1 if t < 1.55 else max(0.0, (L - t) / 0.25))
            put(d, "left_arm", rot=(-10 * k, 0, -4))
            return d
        add("misc.challenge", "challenge", L, False, challenge)

    if "yield" in extra:
        L = 1.3
        rp = track([(0, Z), (0.6, (0, -5.1, 0), "in"), (L, (0, -5.1, 0))])
        lgr = track([(0, Z), (0.6, (55, 0, 0), "in"), (L, (55, 0, 0))])
        lgl = track([(0, Z), (0.6, (-55, 0, 0), "in"), (L, (-55, 0, 0))])
        bod = track([(0, Z), (0.6, (14, 0, 0)), (0.9, (22, 0, 0)), (L, (22, 0, 0))])
        hd = track([(0, Z), (0.6, (15, 0, 0)), (0.9, (28, 0, 0)), (L, (28, 0, 0))])
        armr = track([(0, Z), (0.4, (-60, 0, 0)), (0.7, (-48, 0, -4), "in"), (L, (-48, 0, -4))])
        arml = track([(0, Z), (0.6, (-38, 0, 4)), (L, (-40, 0, 4))])
        sw = track([(0, Z), (0.4, (90, 0, 0)), (0.7, (132, 0, 0), "in"), (L, (132, 0, 0))])

        def yld(t):
            d = {}
            put(d, "root", pos=rp(t))
            put(d, "right_leg", rot=lgr(t))
            put(d, "left_leg", rot=lgl(t))
            put(d, "body", rot=bod(t))
            put(d, "head", rot=hd(t))
            put(d, "right_arm", rot=armr(t))
            put(d, "left_arm", rot=arml(t))
            put(d, "sword", rot=sw(t))
            put(d, "staff", rot=(sw(t)[0] * 0.0, 0, 0))
            return d
        add("misc.yield", "yield", L, "hold", yld)

    if "release" in extra:
        L = 1.6
        fam = p["family"]
        if fam == "espada":
            arms = track([(0, Z), (0.45, (-30, 0, -20), "out"), (0.8, (-40, 0, -25)), (1.05, (-20, 0, 70), "back"),
                          (1.35, (-15, 0, 65)), (L, Z)])
            bod = track([(0, Z), (0.45, (12, 0, 0), "out"), (0.8, (14, 0, 0)), (1.05, (-14, 0, 0), "back"),
                         (1.35, (-12, 0, 0)), (L, Z)])
            hd = track([(0, Z), (0.45, (15, 0, 0)), (0.8, (15, 0, 0)), (1.05, (-25, 0, 0), "back"), (1.35, (-22, 0, 0)),
                        (L, Z)])
            rp = track([(0, Z), (0.45, (0, -1.0, 0)), (0.8, (0, -1.2, 0)), (1.05, (0, 0.6, 0), "back"), (L, Z)])

            def release(t):
                d = {}
                a = arms(t)
                put(d, "right_arm", rot=a)
                put(d, "left_arm", rot=(a[0], 0, -a[2]))
                put(d, "body", rot=bod(t))
                put(d, "head", rot=hd(t))
                put(d, "root", pos=rp(t))
                return d
        else:
            arm = track([(0, Z), (0.45, (-95, 0, 0), "out"), (0.95, (-100, 0, 0)), (1.15, (-60, 0, 55), "back"),
                         (1.4, (-55, 0, 50)), (L, Z)])
            sw = track([(0, Z), (0.45, (-80, 0, 0), "out"), (0.95, (-82, 0, 0)), (1.15, (0, 0, 0)), (L, Z)])
            bod = track([(0, Z), (0.45, (-6, 0, 0)), (0.95, (-8, 0, 0)), (1.15, (6, -20, 0), "back"), (1.4, (6, -18, 0)),
                         (L, Z)])
            arml = track([(0, Z), (0.45, (-60, 20, -10)), (0.95, (-62, 20, -10)), (1.15, (-10, 0, -40)), (L, Z)])

            def release(t):
                d = {}
                put(d, "right_arm", rot=arm(t))
                put(d, "sword", rot=sw(t))
                put(d, "staff", rot=sw(t))
                put(d, "left_arm", rot=arml(t))
                put(d, "body", rot=bod(t))
                put(d, "head", rot=(-bod(t)[0], -bod(t)[1] * 0.5, 0))
                return d
        add("misc.release", "release", L, False, release)

    if "roar" in extra:
        L = 1.5
        hd = track([(0, Z), (0.3, (-26, 0, 0), "out"), (1.1, (-28, 0, 0)), (L, Z)])
        bod = track([(0, Z), (0.3, (-10, 0, 0), "out"), (1.1, (-11, 0, 0)), (L, Z)])
        arms = track([(0, Z), (0.3, (10, 0, 38), "out"), (1.1, (12, 0, 40)), (L, Z)])

        def roar(t):
            d = {}
            tr = 0.8 * math.sin(t * 60) if 0.3 < t < 1.1 else 0
            put(d, "head", rot=(hd(t)[0] + tr, 0, 0))
            put(d, "body", rot=bod(t))
            a = arms(t)
            put(d, "right_arm", rot=(a[0], 0, a[2] + tr))
            put(d, "left_arm", rot=(a[0], 0, -a[2] - tr))
            put(d, "root", pos=(0, -0.5 * min(1.0, t / 0.3) * (1 if t < 1.1 else (L - t) / 0.4), 0))
            return d
        add("misc.roar", "roar", L, False, roar)

    if "fly" in extra:
        L = 1.2

        def fly(t):
            d = {}
            put(d, "body", rot=(16 + 2 * S(t, L), 0, 0))
            put(d, "head", rot=(-14, 0, 0))
            put(d, "right_leg", rot=(18 + 6 * S(t, L), 0, 2))
            put(d, "left_leg", rot=(26 + 6 * S(t, L, 0.5), 0, -2))
            put(d, "right_arm", rot=(18 + 4 * S(t, L, 0.1), 0, 12))
            put(d, "left_arm", rot=(18 + 4 * S(t, L, 0.1), 0, -12))
            put(d, "root", pos=(0, 1.0 + 0.8 * S(t, L, 0.25), 0))
            arms_hold(d, 0.6)
            return d
        add("move.fly", "fly", L, True, fly)

    if "slam" in extra:
        L = 1.0
        arms = track([(0, Z), (0.4, (-172, 0, 8), "out"), (0.52, (-45, 0, 4), "in"), (0.72, (-42, 0, 4)), (L, Z)])
        bod = track([(0, Z), (0.4, (-12, 0, 0), "out"), (0.52, (30, 0, 0), "in"), (0.72, (30, 0, 0)), (L, Z)])
        rp = track([(0, Z), (0.4, (0, 0.8, 0.4), "out"), (0.52, (0, -2.6, -1.0), "in"), (0.72, (0, -2.6, -1.0)), (L, Z)])
        wr = track([(0, Z), (0.4, (-20, 0, 0)), (0.52, (50, 0, 0), "in"), (0.72, (50, 0, 0)), (L, Z)])

        def slam(t):
            d = {}
            a = arms(t)
            put(d, "right_arm", rot=a)
            put(d, "left_arm", rot=(a[0], 0, -a[2]))
            put(d, "body", rot=bod(t))
            put(d, "head", rot=(-bod(t)[0] * 0.5, 0, 0))
            put(d, "root", pos=rp(t))
            k = max(0.0, -rp(t)[1] / 2.6)
            put(d, "left_leg", rot=(-20 * k, 0, -6 * k))
            put(d, "right_leg", rot=(16 * k, 0, 6 * k))
            put(d, "axe_right", rot=wr(t))
            put(d, "axe_left", rot=wr(t))
            return d
        add("attack.slam", "slam", L, False, slam)

    if "trade" in extra:
        L = 1.6
        arm = track([(0, Z), (0.4, (-150, 0, -14), "out"), (1.0, (-152, 0, -16)), (1.35, (-10, 0, 0)), (L, Z)])
        hat = track([(0, Z), (0.4, Z), (0.6, (16, 0, 0), "out"), (1.0, (16, 0, 0)), (1.25, Z), (L, Z)])
        hd = track([(0, Z), (0.45, (2, 0, 0)), (0.65, (14, 0, 6), "out"), (1.0, (14, 0, 6)), (1.3, Z), (L, Z)])

        def trade(t):
            d = {}
            a = arm(t)
            put(d, "left_arm", rot=(a[0], 0, -a[2]))
            put(d, "hat", rot=hat(t))
            put(d, "head", rot=hd(t))
            put(d, "body", rot=(hd(t)[0] * 0.4, 0, 0))
            arms_hold(d)
            return d
        add("misc.trade", "trade", L, False, trade)
    return out


# ============================================================================ more gear helpers
def spike(bone, base, length, thick, rx=0.0, rz=0.0, mat=None, ry=0.0, tip=None):
    """A spike/horn/strand: a cube rising (+Y) from base, tilted by rx (forward) / rz (to the NPC's left, +X).
    tip: optional (length, thick, mat) of a thinner cube continuing it."""
    x, y, z = base
    c = bone.cube((thick, length, thick), o=(x - thick / 2, y, z - thick / 2), mat=mat, rot=(rx, ry, rz), piv=base)
    out = [c]
    if tip:
        tl, tt, tm = tip
        out.append(bone.cube((tt, tl, tt), o=(x - tt / 2, y + length - 0.2, z - tt / 2), mat=tm or mat,
                             rot=(rx, ry, rz), piv=base))
    return out


def d_hollow_ring(col=None):
    """Decal: clear the middle of a face, leaving a 1-texel frame (rings, eyepieces)."""
    def fn(fc):
        for y in range(1, fc.h - 1):
            for x in range(1, fc.w - 1):
                fc.clear(x, y)
    return fn


def d_teeth(col="#f4f0e6", gap="#3a2a28", down=True):
    def fn(fc):
        for x in range(fc.w):
            for y in range(fc.h):
                fc.px(x, y, col if (x % 2 == 0 or (y == (fc.h - 1 if down else 0))) else gap)
    return fn


def eyepatch(sk, side="right", col="#141418", strap="#1c1c22", eye_row=4):
    """Eyepatch on the NPC's right (viewer-left, cols 1-2) or left eye, strap round the head."""
    f = sk.cv("head", "north", 0)
    xs = (0, 1, 2, 3) if side == "right" else (4, 5, 6, 7)
    for x in xs[1:3] if False else xs:
        for y in (eye_row - 1, eye_row, eye_row + 1):
            if (x in (0, 7)) and y != eye_row:
                continue
            f.px(x, y, col)
    hb = sk.band("head", 0)
    for x in range(32):
        if 8 <= x < 16:
            continue
        hb.px(x, eye_row - 1 if x < 8 or x >= 24 else eye_row - 2, strap)


# ============================================================================ layered 3D clothing
# Everything below builds clothing as real geometry standing 0.25-1 px proud of the body, in layers:
#   skin (z +-2) < skin overlay (+-2.25) < kosode / jacket (+-2.65..2.85) < lapels, obi (+-3.1..3.4)
#   < haori shell (+-3.45) < haori lapel, sashes worn over it (+-3.6..3.9)
# Sleeves and hakama legs end in open bells built from four thin walls, so the cuff and hem are real openings.
def box(bone, lo, hi, mat, **kw):
    """A cube from min corner lo to max corner hi (unscaled rig units)."""
    return bone.cube(tuple(hi[i] - lo[i] for i in range(3)), o=tuple(lo), mat=mat, **kw)


def strip(bone, p0, p1, width, z0, z1, mat, **kw):
    """A flat band in the X-Y plane from p0=(x, y) to p1=(x, y), width wide, z0..z1 thick (a cube turned about Z)."""
    (x0, y0), (x1, y1) = p0, p1
    if y1 < y0:
        (x0, y0), (x1, y1) = (x1, y1), (x0, y0)
    L = math.hypot(x1 - x0, y1 - y0)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    rz = math.degrees(math.atan2(x1 - x0, y1 - y0))
    return bone.cube((width, L, z1 - z0), o=(cx - width / 2.0, cy - L / 2.0, z0), mat=mat, rot=(0, 0, rz),
                     piv=(cx, cy, (z0 + z1) / 2.0), **kw)


def bell(bone, x0, x1, z0, z1, y0, y1, mat, t=0.45, drop_back=0.0, inner_mat=None):
    """An open-ended tube (four walls, no top or bottom): sleeve cuffs and hakama hems you can see into.
    drop_back lets the back wall hang lower (a sleeve pouch)."""
    im = inner_mat or mat
    out = [box(bone, (x0, y0, z0), (x1, y1, z0 + t), mat),                         # front
           box(bone, (x0, y0 - drop_back, z1 - t), (x1, y1, z1), mat),              # back
           box(bone, (x0, y0, z0 + t), (x0 + t, y1, z1 - t), im),                   # east (-X)
           box(bone, (x1 - t, y0, z0 + t), (x1, y1, z1 - t), im)]                   # west (+X)
    return out


def d_rows(col, rows):
    """Decal: paint the given texel rows (negative = from the bottom) of a face."""
    def fn(fc):
        for r in rows:
            y = r if r >= 0 else fc.h + r
            for x in range(fc.w):
                if fc.get(x, y)[3]:
                    fc.px(x, y, col)
    return fn


def d_cols(col, cols):
    def fn(fc):
        for c in cols:
            x = c if c >= 0 else fc.w + c
            for y in range(fc.h):
                if fc.get(x, y)[3]:
                    fc.px(x, y, col)
    return fn


def kosode(m, mat, juban=None, top=24.3, bottom=14.6, v_top=2.3, v_meet=17.8, steps=3, lapel=None,
           lapel_w=1.3, juban_w=0.8, half_w=4.6, z_back=2.65):
    """The kosode (or gi) torso: back and sides as one shell, the front as two stepped panels leaving a V open
    over the under-robe, a raised lapel band along each edge of the V (the wearer's left crossing over the right)
    and the white juban collar showing inside the V."""
    b = m["body"]
    lm = lapel or Mat(mix(mat.base, mat.light, 0.55), light=mat.light, dark=mat.base, edge=mat.dark, style="smooth")
    box(b, (-half_w, bottom, -1.0), (half_w, top, z_back), mat)
    ys = [top + (v_meet - top) * i / steps for i in range(steps + 1)]
    for i in range(steps):
        y1, y0 = ys[i], ys[i + 1]
        half = max(0.0, v_top * ((y0 + y1) / 2.0 - v_meet) / (top - v_meet))
        box(b, (-half_w, y0, -2.85), (-half, y1, -1.0), mat)
        box(b, (half, y0, -2.85), (half_w, y1, -1.0), mat)
    box(b, (-half_w, bottom, -2.85), (half_w, v_meet, -1.0), mat)
    if juban is not None:
        strip(b, (-(v_top - 0.45), top + 0.05), (0.15, v_meet + 0.4), juban_w, -3.05, -2.55, juban)
        strip(b, (v_top - 0.45, top + 0.05), (-0.15, v_meet + 0.4), juban_w, -3.05, -2.55, juban)
    strip(b, (-(v_top + 0.35), top + 0.1), (0.2, v_meet - 0.2), lapel_w, -3.3, -2.75, lm)
    strip(b, (v_top + 0.35, top + 0.1), (-0.7, v_meet - 1.2), lapel_w, -3.4, -2.8, lm)
    # collar band over the shoulders and round the back of the neck
    box(b, (-v_top - 1.0, top - 0.4, -1.0), (v_top + 1.0, top + 0.5, z_back + 0.35), lm)


def obi(m, mat, y0=14.4, y1=16.6, knot="front_left", knot_mat=None, z=3.1, half_w=4.85, tails=2.6):
    """A sash as a raised band round the waist, with a knot (front_left | front_right | back | side | None)."""
    b = m["body"]
    km = knot_mat or mat
    box(b, (-half_w, y0, -z), (half_w, y1, z - 0.2), mat)
    if knot is None:
        return
    if knot == "back":
        box(b, (-2.4, y0 - 0.3, z - 0.2), (2.4, y1 + 0.5, z + 0.7), km)           # bow
        box(b, (-0.8, y0 - 0.1, z + 0.6), (0.8, y1 + 0.1, z + 1.0), km)            # knot
        box(b, (-1.9, y0 - tails, z - 0.1), (-0.9, y0, z + 0.4), km)               # tails
        box(b, (0.9, y0 - tails - 0.6, z - 0.1), (1.9, y0, z + 0.4), km)
        return
    if knot == "side":
        box(b, (half_w - 0.2, y0 - 0.2, -1.4), (half_w + 0.6, y1 + 0.2, 0.6), km)
        box(b, (half_w - 0.1, y0 - tails, -1.0), (half_w + 0.4, y0, -0.2), km)
        box(b, (half_w - 0.1, y0 - tails - 0.8, 0.0), (half_w + 0.4, y0, 0.6), km)
        return
    sg = 1 if knot == "front_left" else -1
    x = sg * 2.2
    box(b, (x - 1.1, y0 - 0.2, -z - 0.6), (x + 1.1, y1 + 0.2, -z + 0.2), km)       # knot
    box(b, (x - 0.9, y0 - tails, -z - 0.45), (x - 0.1, y0, -z), km)                # two hanging ends
    box(b, (x + 0.1, y0 - tails - 0.7, -z - 0.45), (x + 0.9, y0, -z), km)


def hakama(m, mat, pleat=None, hem=2.0, waist_top=14.6, back_board=True, foot="tabi", tabi="#eeeae0",
           sole="#8a6a3e", strap="#3a2a20", flare=(0.55, 0.85, 1.25), pleats=True, slim=False):
    """Hakama: a waistband on the body, then each leg as three tiers widening to the ankle (the last an open bell)
    with raised pleat ridges, and feet: tabi + zori (foot='tabi'), shoes (foot='shoe'), geta (foot='geta')."""
    b = m["body"]
    pm = pleat or Mat(mix(mat.base, mat.dark, 0.45), light=mat.base, dark=mat.dark, edge=mat.edge, style="smooth")
    box(b, (-4.7, 12.0, -2.8), (4.7, waist_top, 2.8), mat)
    if back_board:
        box(b, (-2.8, 12.4, 2.8), (2.8, waist_top + 1.0, 3.2), mat)                  # koshi-ita
    if slim:
        flare = (0.4, 0.55, 0.75)
    f0, f1, f2 = flare
    for side, sg in (("right", -1), ("left", 1)):
        leg = m[side + "_leg"]
        cx = sg * 2.0

        def xr(f):
            return (-(4.0 + f), 0.0) if sg < 0 else (0.0, 4.0 + f)
        a, c = xr(f0)
        tiers = [box(leg, (a, 8.0, -(2.0 + f0)), (c, 12.0, 2.0 + f0), mat)]
        a, c = xr(f1)
        tiers.append(box(leg, (a, 4.5, -(2.0 + f1)), (c, 8.0, 2.0 + f1), mat))
        a, c = xr(f2)
        walls = bell(leg, a, c, -(2.0 + f2), 2.0 + f2, hem, 4.6, mat)
        walls[0].decal("north", d_rows(mat.edge, [-1]))
        if pleats:
            for t in tiers + walls:
                t.hd = "pleat"          # hd_npc.py draws pressed pleats down these
        if pleats:
            for px in (cx - sg * 0.9, cx + sg * 1.1):
                box(leg, (px - 0.2, 4.5, -(2.0 + f1) - 0.25), (px + 0.2, 8.0, -(2.0 + f1)), pm)
                box(leg, (px - 0.2, hem, -(2.0 + f2) - 0.25), (px + 0.2, 4.6, -(2.0 + f2)), pm)
            box(leg, (cx - 0.2, 8.0, -(2.0 + f0) - 0.25), (cx + 0.2, 12.0, -(2.0 + f0)), pm)
        feet(m, side, foot, tabi, sole, strap)


def feet(m, side, foot="tabi", tabi="#eeeae0", sole="#8a6a3e", strap="#3a2a20"):
    sg = -1 if side == "right" else 1
    leg = m[side + "_leg"]
    cx = sg * 2.0
    tm = mix_mat(tabi, "smooth")
    sm = Mat(sole, style="plain")
    if foot == "geta":
        box(leg, (cx - 2.2, 1.3, -3.6), (cx + 2.2, 1.9, 2.3), sm)
        box(leg, (cx - 2.1, 0.0, -2.9), (cx + 2.1, 1.3, -1.9), sm)
        box(leg, (cx - 2.1, 0.0, 0.6), (cx + 2.1, 1.3, 1.6), sm)
        box(leg, (cx - 1.7, 1.9, -3.4), (cx + 1.7, 2.9, -1.9), tm)
        box(leg, (cx - 0.3, 1.9, -3.5), (cx + 0.3, 3.1, -3.0), mix_mat(strap))
        return
    if foot == "shoe":
        box(leg, (cx - 2.15, 0.0, -3.5), (cx + 2.15, 0.5, 2.3), sm)
        box(leg, (cx - 1.9, 0.5, -3.3), (cx + 1.9, 2.0, -1.6), tm)
        return
    if foot == "bare":
        box(leg, (cx - 1.8, 0.0, -3.2), (cx + 1.8, 1.4, -1.8), tm)
        return
    box(leg, (cx - 2.1, 0.0, -3.5), (cx + 2.1, 0.45, 2.25), sm)                      # zori sole
    box(leg, (cx - 1.75, 0.45, -3.3), (cx + 1.75, 1.8, -1.6), tm)                     # tabi toe
    box(leg, (cx - 0.25, 0.45, -3.45), (cx + 0.25, 1.95, -2.9), mix_mat(strap))       # thong


def sleeves(m, mat, kind="wide", juban=None, bottom=14.6, cap_bottom=19.6, top=24.5, z=3.25, out=2.95, inn=2.75,
            t=0.45, drop_back=1.0, cuff=None, cuff_mat=None, bone_of=None, lining=None):
    """Sleeves on the arm bones. kind: wide (open bell hanging from a shoulder cap) | short (bell ending above the
    elbow) | fitted (a jacket sleeve with a raised cuff). Returns the cubes."""
    out_cubes = []
    for side, sg in (("right", -1), ("left", 1)):
        arm = m[(bone_of or {}).get(side, side + "_arm")]
        cx = sg * 6.0
        if kind == "fitted":
            out_cubes.append(box(arm, (cx - 2.5, bottom + 1.0, -2.5), (cx + 2.5, top, 2.5), mat))
            cm = cuff_mat or mat
            c = box(arm, (cx - 2.75, bottom, -2.75), (cx + 2.75, bottom + 1.4, 2.75), cm)
            if cuff:
                c.decal("sides", d_rows(cuff, [-1]))
            out_cubes.append(c)
            continue
        xo, xi = cx + sg * out, cx - sg * inn
        x0, x1 = min(xo, xi), max(xo, xi)
        co, ci = cx + sg * (out - t), cx - sg * (inn - t)
        cap = box(arm, (min(co, ci), cap_bottom, -(z - t)), (max(co, ci), top, z - t), mat)
        out_cubes.append(cap)
        if kind == "short":
            bottom = max(bottom, 17.4)
        walls = bell(arm, x0, x1, -z, z, bottom, cap_bottom + 0.3, mat, t=t, drop_back=drop_back,
                     inner_mat=lining)
        for w in walls:
            w.decal(("north", "south", "east", "west"), d_rows(cuff or mat.edge, [-1]))
        out_cubes += walls
        if juban is not None and kind == "wide":
            out_cubes.append(box(arm, (cx - 2.4, bottom + 0.3, -2.4), (cx + 2.4, bottom + 1.2, 2.4), juban))
    return out_cubes


def hang_panels(m, mat, name="haori", parent="body", top_y=12.6, L=8.0, back_z=(2.85, 3.45), side_x=(5.15, 5.7),
                front_z=(-4.0, -3.4), front_x=(2.3, 5.7), ragged=False, trim=None, front=True, sides=True,
                hem=None):
    """Lower hanging panels (haori skirt, coat tails, jacket hem): <name>_back (back + sides) and
    skirt_front_left/right, each swaying with the legs. Returns the panels."""
    hb = m.bone(name + "_back", parent, (0, top_y, back_z[1]))
    panels = [box(hb, (-side_x[1], top_y - L, back_z[0]), (side_x[1], top_y, back_z[1]), mat)]
    if sides:
        for sg in (-1, 1):
            a, c = sorted((sg * side_x[0], sg * side_x[1]))
            panels.append(box(hb, (a, top_y - L, front_z[1]), (c, top_y, back_z[0]), mat))
    m.add_sway(name + "_back", "cloth_back")
    if front:
        for side, sg in (("left", 1), ("right", -1)):
            fb = m.bone("skirt_front_" + side, parent, (sg * 3.0, top_y, front_z[0]))
            a, c = sorted((sg * front_x[0], sg * front_x[1]))
            p = box(fb, (a, top_y - L, front_z[0]), (c, top_y, front_z[1]), mat)
            if trim:
                p.decal("north", d_edge_band(trim, "left" if sg > 0 else "right"))
            panels.append(p)
            m.add_sway("skirt_front_" + side, "skirt_" + side)
    for i, p in enumerate(panels):
        if ragged:
            p.decal("sides", d_rag(3, "%s/%s/rag%d" % (m.id, name, i)))
        if hem:
            p.decal("sides", d_rows(hem, [-1, -2]))
    return panels


def haori(m, mat, kanji=None, sleeves_kind="long", L=9.0, ragged=False, kanji_y=2, top=24.8, trim=None,
          lapel=None, open_w=2.9, draped=False):
    """A captain's haori as an outer shell: back + two front panels (open front) standing out from the kosode,
    a raised collar band down both front edges, hanging lower panels, and sleeves:
    long (wide open sleeves over the kosode sleeves), none (sleeveless), draped (worn over the shoulders like a
    cape, its empty sleeves hanging behind the arms)."""
    h = m.bone("haori", "body", (0, 24, 0))
    lm = lapel or Mat(mat.dark, light=mat.base, dark=mat.edge, edge=mat.edge, style="cloth")
    bk = box(h, (-5.0, 12.6, 1.1), (5.0, top, 3.45), mat)
    if kanji:
        bk.decal("south", d_kanji(KANJI[kanji], y0=kanji_y))
    box(h, (-5.0, 12.6, -3.45), (-open_w, top, 1.1), mat)
    box(h, (open_w, 12.6, -3.45), (5.0, top, 1.1), mat)
    # collar band down the front edges and over the shoulders
    for sg in (-1, 1):
        a, c = sorted((sg * open_w, sg * (open_w + 0.9)))
        box(h, (a, 12.6, -3.75), (c, top + 0.05, -3.35), lm)
    box(h, (-open_w - 0.9, top - 0.3, -3.4), (open_w + 0.9, top + 0.35, 3.7), lm)
    panels = hang_panels(m, mat, "haori", "haori", L=L, ragged=ragged, trim=trim)
    if sleeves_kind == "long":
        sleeves(m, mat, "wide", bottom=15.8, cap_bottom=19.4, top=24.95, z=3.8, out=3.45, inn=3.25, drop_back=1.2,
                lining=mat)
    elif sleeves_kind == "draped":
        for sg in (-1, 1):
            a, c = sorted((sg * 4.4, sg * 9.0))
            box(h, (a, 19.5, -3.3), (c, 25.0, 3.6), mat)                          # over the shoulder
            a, c = sorted((sg * 4.8, sg * 9.2))
            box(h, (a, 10.5, 2.0), (c, 19.6, 5.4), mat).decal("sides", d_rows(mat.edge, [-1]))   # empty sleeve
    elif sleeves_kind == "none":
        for sg in (-1, 1):                                                         # armhole edge thickness
            a, c = sorted((sg * 4.6, sg * 5.25))
            box(h, (a, 19.0, -3.45), (c, top, 3.45), mat).decal("sides", d_rows(mat.edge, [-1]))
    return panels


def jacket(m, mat, trim, front="closed", v_top=2.2, v_meet=19.0, top=24.3, bottom=12.6, collar=1.6,
           collar_mat=None, open_w=2.4, steps=3):
    """Arrancar jacket: torso shell with a raised centre trim (closed), a narrow V, or wide open lapels (open),
    and a standing collar round the back and sides of the neck (collar = height above the shoulders)."""
    b = m["body"]
    tm = trim if isinstance(trim, Mat) else mix_mat(trim, "smooth")
    box(b, (-4.6, bottom, -1.0), (4.6, top, 2.65), mat)
    if front == "closed":
        box(b, (-4.6, bottom, -2.8), (4.6, top, -1.0), mat)
        box(b, (-0.3, bottom, -3.0), (0.3, top, -2.8), tm)
    elif front == "v":
        ys = [top + (v_meet - top) * i / steps for i in range(steps + 1)]
        for i in range(steps):
            y1, y0 = ys[i], ys[i + 1]
            half = max(0.0, v_top * ((y0 + y1) / 2.0 - v_meet) / (top - v_meet))
            box(b, (-4.6, y0, -2.8), (-half, y1, -1.0), mat)
            box(b, (half, y0, -2.8), (4.6, y1, -1.0), mat)
        box(b, (-4.6, bottom, -2.8), (4.6, v_meet, -1.0), mat)
        box(b, (-0.3, bottom, -3.0), (0.3, v_meet, -2.8), tm)
        strip(b, (-(v_top + 0.3), top + 0.1), (0.0, v_meet - 0.1), 0.9, -3.1, -2.7, mat)
        strip(b, (v_top + 0.3, top + 0.1), (0.0, v_meet - 0.1), 0.9, -3.1, -2.7, mat)
    else:   # open
        for sg in (-1, 1):
            a, c = sorted((sg * open_w, sg * 4.6))
            box(b, (a, bottom, -2.8), (c, top, -1.0), mat)
            a, c = sorted((sg * open_w, sg * (open_w + 1.0)))
            lp = box(b, (a, bottom + 1.5, -3.1), (c, top + 0.3, -2.75), mat)          # turned-back lapel
            lp.decal("north", d_edge_band(trim.base if isinstance(trim, Mat) else trim,
                                          "right" if sg > 0 else "left"))
    if collar:
        cm = collar_mat or mat
        box(b, (-4.6, top - 1.8, 1.0), (4.6, top + 0.2, 5.0), cm)                      # shoulder yoke at the back
        box(b, (-5.1, top - 0.2, 4.55), (5.1, top + collar, 5.15), cm).decal("sides", d_rows(tm.base, [0]))
        for sg in (-1, 1):
            a, c = sorted((sg * 4.55, sg * 5.15))
            box(b, (a, top - 0.2, -2.4), (c, top + collar * 0.85, 4.55), cm).decal("sides", d_rows(tm.base, [0]))


def hole_rim(bone, cx, cy, z, r=1.6, mat=None, t=0.35):
    """A raised ring of skin round a painted Hollow hole, so the hole reads as a recess. (cx, cy) in rig units."""
    mm = mat
    box(bone, (cx - r, cy + r - 0.5, z - t), (cx + r, cy + r, z), mm)
    box(bone, (cx - r, cy - r, z - t), (cx + r, cy - r + 0.5, z), mm)
    box(bone, (cx - r, cy - r + 0.5, z - t), (cx - r + 0.5, cy + r - 0.5, z), mm)
    box(bone, (cx + r - 0.5, cy - r + 0.5, z - t), (cx + r, cy + r - 0.5, z), mm)


# ----------------------------------------------------------------------------- hair volumes
def hair_cap(m, mat, front=30.4, side=27.0, back=25.0, top=33.1, r=4.85, t=0.55, side_front=-1.6, bone="head"):
    """Hair as volume: a crown shell over the top of the head (down to `front` on the forehead), side slabs down
    to `side`, a back slab down to `back` (below 24 it falls over the neck)."""
    hd = m[bone]
    out = [box(hd, (-r, front, -r), (r, top, r), mat)]
    if back < front:
        out.append(box(hd, (-r, back, r - t), (r, front, r), mat))
    if side < front:
        for sg in (-1, 1):
            a, c = sorted((sg * (r - t), sg * r))
            out.append(box(hd, (a, side, side_front), (c, front, r - t), mat))
    for c in out:
        c.decal(("north", "south", "east", "west"), d_rows(mat.dark, [-1]))
    return out


def strands(m, mat, specs, front=30.6, z=-5.05, t=0.5, bone="head"):
    """Bangs: strands hanging over the forehead. specs: (x centre, width, bottom y[, rz tilt])."""
    hd = m[bone]
    out = []
    for sp in specs:
        x, w, yb = sp[:3]
        rz = sp[3] if len(sp) > 3 else 0
        c = hd.cube((w, front - yb, t), o=(x - w / 2.0, yb, z), mat=mat,
                    rot=(0, 0, rz) if rz else None, piv=(x, front, z + t / 2.0))
        c.decal(("north", "east", "west"), d_rows(mat.dark, [-1]))
        out.append(c)
    return out


# ----------------------------------------------------------------------------- faces at double resolution
FACE_COLS = {"w": "#f2f0ea", "k": "#181418", "q": "#ffffff", "t": "#f4f0e6", "n": "#4a2026"}


def face_plane(m, rows, pal, skin, y0=0, clear_hat=True):
    """Each NPC's own face, drawn by hand at 2x (16x16 texels on the 8x8 face) on a plane 0.2 px in front of the
    head. The plane starts as an enlarged copy of the painted skin face (so hair and skin match), then `rows`
    (strings, from texel row y0) are drawn on it: '.' keeps, '_' clears, other characters index `pal`.
    Built-in keys: s/l/d/e = skin base/light/dark/edge, w eye white, k lash line, q highlight, t teeth, n mouth.
    The hat layer's front is cleared (hair over the face is real geometry now)."""
    sk = m.skin
    if clear_hat:
        u, v, w, h = sk.rect("head", "north", 1)
        sk.a[v:v + h, u:u + w] = 0
    P = {"s": skin.base, "l": skin.light, "d": skin.dark, "e": skin.edge}
    P.update({k: rgb(c) for k, c in FACE_COLS.items()})
    P.update({k: (c if isinstance(c, tuple) else rgb(c)) for k, c in pal.items()})
    c = m["head"].cube((8.0, 8.0, 0.0), o=(-4.0, 24.0, -4.2), mat=GREY, dens=2.0, hide=("south",))
    c.name = "face"

    def fn(fc):
        u, v, w, h = sk.rect("head", "north", 0)
        src = sk.a[v:v + h, u:u + w]
        fc.rgba[:, :] = np.repeat(np.repeat(src, 2, axis=0), 2, axis=1)
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch in ". ":
                    continue
                if ch == "_":
                    fc.clear(i, y0 + j)
                else:
                    fc.px(i, y0 + j, P[ch])
    c.decal("north", fn)
    return c


def shihakusho(m, black, white, sash=None, sleeves_kind="wide", open_chest=False, hakama_mat=None, foot="tabi",
               tabi="#eeeae0", sole="#8a6a3e", knot="front_left", slim=False, juban=True):
    """The whole Soul Reaper uniform as geometry: kosode + juban collar, obi with knot, hakama, sleeves, feet."""
    if open_chest:
        kosode(m, black, white if juban else None, v_top=3.0, v_meet=15.6)
    else:
        kosode(m, black, white if juban else None)
    obi(m, sash or white, knot=knot)
    hakama(m, hakama_mat or black, foot=foot, tabi=tabi, sole=sole, slim=slim)
    if sleeves_kind != "none":
        sleeves(m, black, sleeves_kind, juban=white if juban else None)


def arrancar_uniform(m, white, trim, front="closed", collar=1.6, sleeves_kind="fitted", sash=None, v_top=2.2,
                     v_meet=19.0, open_w=2.4, shoes="#1c1c22", skirt=2.6, knot="side", bottom=12.6):
    """Arrancar whites as geometry: jacket (closed / v / open) with standing collar, black sash, short jacket hem
    panels (skirt = length, 0 for none), white hakama, dark shoes, fitted sleeves with black-edged cuffs."""
    tm = trim if isinstance(trim, Mat) else mix_mat(trim, "smooth")
    jacket(m, white, tm, front=front, collar=collar, v_top=v_top, v_meet=v_meet, open_w=open_w, bottom=bottom)
    obi(m, sash or Mat(tm.base, light=tm.light, dark=tm.dark, edge=tm.edge, style="cloth"), y0=13.4, y1=15.4,
        knot=knot)
    if skirt:
        hang_panels(m, white, "jacket", "body", top_y=13.4, L=skirt, back_z=(2.75, 3.3), side_x=(5.0, 5.5),
                    front_z=(-3.75, -3.2), front_x=(0.35, 5.5), trim=tm.base)
    hakama(m, white, foot="shoe", tabi=shoes, sole=shoes, back_board=False, pleats=True)
    if sleeves_kind:
        sleeves(m, white, sleeves_kind, cuff=tm.base)


# ============================================================================ batch 2 helpers (additions only)
def overlay(anims, fn, fps=20):
    """Add keys for extra bones to clips already built by standard_set: fn(clip name, t, length) ->
    {bone: (rx, ry, rz)}. Use only for bones the standard set does not animate (cyclones, crests, tassels)."""
    for a in anims:
        steps = max(6, int(round(a.length * fps)))
        for i in range(steps + 1):
            t = a.length * i / steps
            tt = 0.0 if i == steps and a.loop is True else t
            for b, rot in fn(a.name, tt, a.length).items():
                a.key(b, ROT, t, rot)
    return anims


def grow_head(m, f, pivot=(0.0, 24.0, 0.0)):
    """Make the head bone (and every bone under it) f times bigger about the neck, keeping texel counts: a child's
    or chibi head. Call after everything on the head is built and before the model is packed."""
    px, py, pz = pivot

    def sp(p):
        return (px + (p[0] - px) * f, py + (p[1] - py) * f, pz + (p[2] - pz) * f)
    under = {"head"}
    for n in m.order:
        if m.bones[n].parent in under:
            under.add(n)
    for n in m.order:
        if n not in under:
            continue
        b = m.bones[n]
        if n != "head":
            b.pivot = sp(b.pivot)
        for c in b.cubes:
            c.o = sp(c.o)
            c.s = tuple(v * f for v in c.s)
            if c.piv is not None:
                c.piv = sp(c.piv)
            if c.inflate:
                c.inflate = c.inflate * f
            if getattr(c, "skin", None) is None:
                c.dens = c.dens / f


def arc_blade(bone, top, length, bow, width, z0, z1, mat, n=4, drift=0.0, edge=None):
    """A crescent blade hanging from `top` (x, y) in the X-Y plane: n tapered strips along a bow (bow > 0 bulges
    toward +X), `drift` moves the tip sideways. edge: colour painted along the outer edge (a glint)."""
    x0, y0 = top
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + bow * math.sin(math.pi * t) + drift * t, y0 - length * t))
    out = []
    for i in range(n):
        t = (i + 0.5) / n
        w = max(0.45, width * (0.35 + 0.9 * math.sin(math.pi * min(1.0, t * 1.15))))
        c = strip(bone, pts[i], pts[i + 1], w, z0, z1, mat)
        if edge:
            c.decal(("north", "south"), d_edge_band(edge, "right" if bow >= 0 else "left"))
        out.append(c)
    return out


def spiral(bone, base, rise, r0, r1, turns, n, size, mat, phase=0.0, lean=(0.0, 0.0)):
    """A twisting column (whirlwind, drill): n slabs climbing `rise` from base while the radius goes r0 -> r1 and
    the slabs turn `turns` times round the axis. lean = (dx, dz) offset of the top."""
    x, y, z = base
    out = []
    for i in range(n):
        f = i / max(1, n - 1)
        a = phase + 2 * math.pi * turns * f
        r = r0 + (r1 - r0) * f
        cx = x + lean[0] * f + r * math.cos(a)
        cz = z + lean[1] * f + r * math.sin(a)
        cy = y + rise * f
        sx, sy, sz = size
        k = 0.6 + 0.4 * (r / max(r0, r1, 1e-6))
        c = bone.cube((sx * k, sy, sz), c=(cx, cy, cz), mat=mat, rot=(0, round(-math.degrees(a) - 90, 2), 0),
                      piv=(cx, cy, cz))
        out.append(c)
    return out


def d_spots(col, seed, n=3, r=1):
    """Decal: n round spots per face, placed by hash (polka-dot hides)."""
    def fn(fc):
        k = max(1, int(n * fc.w * fc.h / 64.0)) if fc.w * fc.h > 16 else 1
        for i in range(k):
            cx = int(h01(seed, fc.face, i, "x") * fc.w)
            cy = int(h01(seed, fc.face, i, "y") * fc.h)
            for y in range(cy - r, cy + r + 1):
                for x in range(cx - r, cx + r + 1):
                    if (x - cx) ** 2 + (y - cy) ** 2 <= r * r + r and 0 <= x < fc.w and 0 <= y < fc.h \
                            and fc.get(x, y)[3]:
                        fc.px(x, y, col)
    return fn


def d_patch(col, x0, y0, w, h, stitch=None):
    """Decal: a sewn-on patch (fractions of the face) with stitch marks round it."""
    def fn(fc):
        a, b = int(x0 * fc.w), int(y0 * fc.h)
        c, d = max(a + 1, int((x0 + w) * fc.w)), max(b + 1, int((y0 + h) * fc.h))
        for y in range(b, min(d, fc.h)):
            for x in range(a, min(c, fc.w)):
                edge = x in (a, c - 1) or y in (b, d - 1)
                if fc.get(x, y)[3]:
                    fc.px(x, y, (stitch or col) if edge and (x + y) % 2 == 0 else col)
    return fn


def d_cracks(col, seed, n=2):
    """Decal: thin zig-zag cracks running down from the top edge (broken masks)."""
    def fn(fc):
        for i in range(n):
            x = int(h01(seed, fc.face, i) * fc.w)
            for y in range(0, max(1, int(fc.h * (0.4 + 0.4 * h01(seed, i, "l"))))):
                x += (1 if h01(seed, fc.face, i, y) > 0.55 else (-1 if h01(seed, fc.face, i, y) < 0.3 else 0))
                if 0 <= x < fc.w and fc.get(x, y)[3]:
                    fc.px(x, y, col)
    return fn


def d_polka(col, period=4, seed="", r=0):
    """Decal: an even polka-dot grid (alternate rows offset by half a period), phase set by seed."""
    def fn(fc):
        ox = int(h01(seed, fc.face, "x") * period)
        oy = int(h01(seed, fc.face, "y") * period)
        for y in range(fc.h):
            for x in range(fc.w):
                row = (y + oy) // period
                xx = (x + ox + (period // 2 if row % 2 else 0)) % period
                yy = (y + oy) % period
                if (xx <= r and yy <= r) and fc.get(x, y)[3]:
                    fc.px(x, y, col)
    return fn


def shift_limb(m, bone, dx=0.0, dy=0.0, dz=0.0):
    """Move a limb bone and everything on it (cubes, child bones) by (dx, dy, dz): wider shoulders, set-out legs."""
    under = {bone}
    for n in m.order:
        if m.bones[n].parent in under:
            under.add(n)
    for n in m.order:
        if n not in under:
            continue
        b = m.bones[n]
        b.pivot = (b.pivot[0] + dx, b.pivot[1] + dy, b.pivot[2] + dz)
        for c in b.cubes:
            c.o = (c.o[0] + dx, c.o[1] + dy, c.o[2] + dz)
            if c.piv is not None:
                c.piv = (c.piv[0] + dx, c.piv[1] + dy, c.piv[2] + dz)


# ============================================================================ hair kit: layered locks
# Hair as many separate tapered locks over a thin crown shell, so every character gets their own outline.
# Coordinates are unscaled rig units on the head (x -4..4, y 24..32, z -4..4, the face looks toward -Z, +X is the
# NPC's LEFT). Three tones per colour (Hair): `main` for most locks, `shadow` for the under-layer and the back,
# `sheen` for the highlight band across the crown and the roots of the front locks.
class Hair:
    def __init__(self, base, light, dark, edge, sheen=None, style="hair", matte=False):
        self.matte = matte
        self.main = Mat(base, light=light, dark=dark, edge=edge, style=style)
        self.shadow = Mat(mix(rgb(base), rgb(dark), 0.55), light=base, dark=edge,
                          edge=mix(rgb(edge), (0, 0, 0), 0.4), style=style)
        sh = rgb(sheen) if sheen else mix(rgb(light), (236, 240, 255), 0.35)
        self.sheen = None if matte else mix(sh, rgb(light), 0.35)
        self.hi = Mat(mix(rgb(light), sh, 0.5), light=sh, dark=base, edge=dark, style=style)


def _taper_lock(bone, p0, p1, w0, mat, w1, n, h0, bend):
    from sculpt import spike as _sp
    return _sp(bone, p0, p1, w0, mat, w1=w1, n=n, h0=h0, bend=bend, overlap=0.3)


def hair_lock(m, root, tip, w, t=0.7, mat=None, n=2, w1=None, bend=None, bone="head", sheen=None, tips=True):
    """One tapered lock from root to tip (n pieces, width w -> w1, thickness t). bend=(dx, dy, dz) bows its
    middle. The width lies across the lock's horizontal heading (straight down: across X), so a lock that
    flares out sideways turns its flat side to face out. sheen: colour painted on the root piece's top row."""
    w1 = w * 0.42 if w1 is None else w1
    cubes = _taper_lock(m[bone], root, tip, w, mat, w1, n, t, bend)
    if cubes and tips:
        cubes[-1].decal(("north", "south", "east", "west", "up", "down"), _d_lock_tip(mat.dark))
    if sheen is not None and cubes:
        k = int(h01(m.id, root, tip) * len(cubes) * 0.99)
        cubes[min(k, len(cubes) - 1)].decal(("north", "south", "east", "west"),
                                            d_glint(sheen, (m.id, root, tip)))
    return cubes


def d_strands(mat, seed):
    """Decal: vertical strand lines on a hair shell (base / dark columns, a light texel here and there), so its
    side faces never read as one flat light band."""
    def fn(fc):
        for x in range(fc.w):
            k = int(h01(seed, fc.face, x) * 6)
            for y in range(fc.h):
                if not fc.get(x, y)[3]:
                    continue
                if k < 2:
                    c = mat.dark
                elif k == 5 and y == int(h01(seed, fc.face, x, "y") * fc.h):
                    c = mat.light
                else:
                    c = mat.base
                fc.px(x, y, c)
    return fn


def d_glint(col, seed, rows=(0.15, 0.7)):
    """Decal: a short highlight dash (2 texels) on a lock, at a height picked by hash between rows[0] and rows[1]
    of the face - so neighbouring locks catch the light at different heights instead of one band."""
    def fn(fc):
        if fc.face not in ("north", "south", "east", "west") or fc.h < 2:
            return
        f = rows[0] + (rows[1] - rows[0]) * h01(seed, fc.face, "y")
        y = min(fc.h - 1, int(f * fc.h))
        x0 = int(h01(seed, fc.face, "x") * max(1, fc.w - 1))
        for x in (x0, x0 + 1):
            if x < fc.w and fc.get(x, y)[3]:
                fc.px(x, y, col)
            if y + 1 < fc.h and x == x0 and fc.get(x, y + 1)[3]:
                fc.px(x, y + 1, col)
    return fn


def d_sheen(col, row):
    """Decal: a broken highlight line on one texel row (the anime 'ring' of light on dark hair)."""
    def fn(fc):
        y = row if row >= 0 else fc.h + row
        for x in range(fc.w):
            if (x + y) % 4 != 3 and fc.get(x, y)[3]:
                fc.px(x, y, col)
    return fn


def _d_lock_tip(col):
    """Darken the last texel row of a lock face, so the locks separate from each other."""
    def fn(fc):
        if fc.h >= 3:
            for x in range(fc.w):
                if fc.get(x, fc.h - 1)[3] and (x % 2 == 0):
                    fc.px(x, fc.h - 1, col)
    return fn


def hair_crown(m, H, front=31.0, side=27.0, back=25.0, top=33.0, r=4.8, t=0.5, side_front=-2.0, dome=0.6,
               part=None, peak=None, sheen=True, bone="head", temple=None, temple_z=0.6):
    """The shell under the locks: a crown over the head down to `front` on the forehead, side slabs down to
    `side`, a back slab down to `back`; `dome` adds a narrower raised slab on top so the crown is round, not a
    box. part: x of a parting line drawn on top (a dark groove front to back). peak: depth of a widow's peak
    (a V of hair dipping into the forehead at the middle)."""
    hd = m[bone]
    out = [box(hd, (-r, front, -r), (r, top, r), H.main)]
    out[0].decal(("north", "south", "east", "west"), d_strands(H.main, m.id))
    if dome:
        out.append(box(hd, (-r + 0.9, top, -r + 1.0), (r - 0.9, top + dome, r - 0.7), H.main))
    if back < front:
        out.append(box(hd, (-r, back, r - t), (r, front, r), H.shadow))
    if side < front:
        for sg in (-1, 1):
            a, c = sorted((sg * (r - t), sg * r))
            if temple is None:
                out.append(box(hd, (a, side, side_front), (c, front, r - t), H.shadow))
            else:           # cut high over the ear (temple), only the part behind the ear comes down to `side`
                out.append(box(hd, (a, temple, side_front), (c, front, temple_z), H.shadow))
                out.append(box(hd, (a, side, temple_z), (c, front, r - t), H.shadow))
    if sheen and H.sheen is not None:
        for i in range(5):
            x = -r + 0.6 + (2 * r - 1.6) * h01(m.id, "glint", i)
            y = front + 0.2 + (top - front - 0.8) * h01(m.id, "glinty", i)
            box(hd, (x, y, -r - 0.03), (x + 0.7 + 0.5 * h01(m.id, "gw", i), y + 0.5, -r + 0.1),
                Mat(H.sheen, style="smooth"))
    if part is not None:
        groove = Mat(H.main.edge, style="smooth")
        box(hd, (part - 0.2, top + (dome or 0) - 0.15, -r - 0.02), (part + 0.2, top + (dome or 0) + 0.04, 1.4), groove)
        box(hd, (part - 0.2, front + 0.4, -r - 0.04), (part + 0.2, top + (dome or 0), -r + 0.2), groove)
    if peak:
        box(hd, (-1.3, front - peak * 0.5, -r - 0.05), (1.3, front + 0.1, -r + 0.6), H.main)
        box(hd, (-0.6, front - peak, -r - 0.1), (0.6, front - peak * 0.45, -r + 0.6), H.main)
    return out


def hair_fringe(m, H, specs, front=31.0, z=-4.95, bone="head"):
    """Front locks over the forehead. specs: (x, length, width[, angle, tilt, mat]): angle in degrees leans the
    lock toward +X (the NPC's left), tilt pushes the tip out in front of the face, mat 'shadow'/'hi' picks a tone."""
    out = []
    for sp in specs:
        x, L, w = sp[:3]
        a = math.radians(sp[3] if len(sp) > 3 else 0.0)
        tilt = sp[4] if len(sp) > 4 else 0.25
        mt = {"main": H.main, "shadow": H.shadow, "hi": H.hi}[sp[5] if len(sp) > 5 else "main"]
        root = (x, front + 0.5, z)
        tip = (x + L * math.sin(a), front + 0.5 - L * math.cos(a), z - tilt)
        sh = H.sheen if h01(m.id, "fr", x, L) < 0.6 else None
        out += hair_lock(m, root, tip, w, 0.6, mt, n=2 if L < 3 else 3, bone=bone, sheen=sh)
    return out


def hair_sides(m, H, specs, r=4.8, bone="head"):
    """Locks down the sides of the head. specs: (side +-1, z, top, bottom, width[, flare, dz, bend_x, mat]):
    flare moves the tip out from the head, dz moves it back (+) or forward (-)."""
    out = []
    for sp in specs:
        sg, z, top, bot, w = sp[:5]
        flare = max(0.08, sp[5] if len(sp) > 5 else 0.4)
        dz = sp[6] if len(sp) > 6 else 0.0
        bx = sp[7] if len(sp) > 7 else 0.0
        mt = {"main": H.main, "shadow": H.shadow, "hi": H.hi}[sp[8] if len(sp) > 8 else "main"]
        root = (sg * (r + 0.05), top, z)
        tip = (sg * (r + 0.05 + flare), bot, z + dz)
        bend = (sg * bx, 0, 0) if bx else None
        sh = H.sheen if h01(m.id, "sd", sg, z, top) < 0.5 else None
        out += hair_lock(m, root, tip, w, 0.6, mt, n=2 if top - bot < 4 else 3, bend=bend, bone=bone, sheen=sh)
    return out


def hair_back(m, H, top, bottom, n=6, width=9.4, z=4.95, jag=0.8, flare=0.5, dz=0.4, seed="back", wave=0.0,
              bone="head", lock_w=None, t=0.7, backing=False, tips=True):
    """A curtain of n locks down the back from `top` to about `bottom`; each length is moved by up to +-jag
    (by hash, so it is the same every run), tips flare out sideways by `flare` per unit of x and hang back by dz.
    wave bows alternate locks sideways (wavy hair). Alternate locks use the shadow tone."""
    out = []
    lw = lock_w or (width / n) * 1.35
    for i in range(n):
        x = -width / 2 + width * (i + 0.5) / n
        j = (h01(m.id, seed, i) * 2 - 1) * jag
        tip = (x + x * flare / 4.0, bottom + j, z + dz)
        bend = ((1 if i % 2 else -1) * wave, 0, 0.2) if wave else None
        mt = H.shadow if i % 2 else H.main
        sh = H.sheen if h01(m.id, seed, i, "g") < 0.45 else None
        out += hair_lock(m, (x, top, z), tip, lw, t, mt, n=2 if top - bottom < 5 else 3, bend=bend, bone=bone,
                         w1=lw * (0.42 if tips else 0.8), tips=tips, sheen=sh)
    if backing:      # an under-layer so no clothing shows between the locks
        bw = width * 0.5 + abs(flare) * width / 16.0
        out.append(box(m[bone], (-bw, bottom + (jag + 0.6 if tips else -0.2), z - 0.15), (bw, top, z + 0.25),
                       H.shadow))
    return out


def hair_long(m, H, prefix, top, segs, n=6, z=4.9, jag=1.0, flare=0.6, seed="long", wave=0.0, parent="head",
              gain=1.0):
    """Hair falling past the neck, on hanging bones (prefix_1, prefix_2, ...) that sway: segs = [(length, width)],
    each segment a curtain of n locks, the last one ragged. Returns the bone names."""
    names = []
    y = top
    p = parent
    for i, (L, wd) in enumerate(segs):
        name = "%s_%d" % (prefix, i + 1)
        m.bone(name, p, (0, y, z))
        m.add_sway(name, "hang", i, gain)
        last = i == len(segs) - 1
        hair_back(m, H, y + 0.9, y - L - (0 if last else 0.9), n=n, width=wd, z=z + 0.12 * i,
                  jag=jag if last else 0.0, flare=flare if last else flare * 0.4, dz=0.3 if last else 0.15,
                  seed="%s%d" % (seed, i), wave=wave, bone=name, backing=True, tips=last)
        names.append(name)
        p = name
        y -= L
    return names


def hair_tail(m, H, root, tip, w, tie, n=3, spread=0.9, bone="head", sway=None):
    """A tied tail: a tie at root and n locks fanning a little from it to about tip. sway: a bone name to put
    the tail on a hanging bone of its own (it swings)."""
    b = bone
    if sway:
        m.bone(sway, bone, root)
        m.add_sway(sway, "hang")
        b = sway
    tie_c = m[b].cube((w + 0.5, 0.9, w + 0.5), c=root, mat=tie)
    out = [tie_c]
    for i in range(n):
        k = (i - (n - 1) / 2.0)
        tp = (tip[0] + k * spread, tip[1] + abs(k) * 0.6, tip[2] + 0.2 * abs(k))
        out += hair_lock(m, root, tp, w, w * 0.8, H.main if i % 2 == 0 else H.shadow, n=2, bone=b)
    return out


def hair_spikes(m, H, specs, bone="head"):
    """Flyaways and spikes: specs (root, tip, width[, mat])."""
    out = []
    for sp in specs:
        mt = {"main": H.main, "shadow": H.shadow, "hi": H.hi}[sp[3] if len(sp) > 3 else "main"]
        out += hair_lock(m, sp[0], sp[1], sp[2], sp[2] * 0.8, mt, n=2, w1=0.3, bone=bone)
    return out


def ears(m, skin, y=26.4, z=-0.2, bone="head"):
    """Small ears on the sides of the head (for cuts that leave them showing)."""
    out = []
    for sg in (-1, 1):
        a, c = sorted((sg * 4.0, sg * 4.6))
        out.append(box(m[bone], (a, y, z - 0.6), (c, y + 2.0, z + 0.7), Mat(mix(skin.base, skin.dark, 0.45),
                                                                                  light=skin.base, dark=skin.dark,
                                                                                  edge=skin.edge, style="skin")))
        a, c = sorted((sg * 4.55, sg * 4.68))
        out.append(box(m[bone], (a, y + 0.5, z - 0.3), (c, y + 1.5, z + 0.3), Mat(skin.edge, style="skin")))
    return out


def sideburns(m, H, y0, y1, z0=-1.9, z1=-0.5, r=4.8, t=0.45, bone="head"):
    out = []
    for sg in (-1, 1):
        a, c = sorted((sg * r, sg * (r + t)))
        out.append(box(m[bone], (a, y0, z0), (c, y1, z1), H.main))
    return out
