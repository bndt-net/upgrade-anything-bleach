"""Mask trophy blocks: each Hollow's own mask as a sculpted 3D block model (Design/Expansion.md section 13.1).

    python ModSource/tools/models/mask_blocks.py [kind ...]

For each of the 20 Hollow kinds this reads the mob's GeckoLib model and texture (the files the game uses), takes the
cubes of its head (the bone `head` and its children, minus hair, lures and tongues, minus flesh, fur and hood cubes
chosen per kind in CONFIG below), and rebuilds them as a vanilla block model:

  models/block/<kind>_mask.json        the mask on a small wooden stand (floor)
  models/block/<kind>_mask_wall.json   the mask on a wooden wall plaque
  models/item/<kind>_mask.json         the mask alone, with mob-head-like display transforms
  textures/block/<kind>_mask.png       the mask's own texture sheet (the mob's face paint, resampled)

Block models in 26.3 take a free x/y/z rotation per element (CuboidModelElement: "rotation": {"x", "y", "z", "origin"},
applied as Rz * Ry * Rx, see CuboidRotation.EulerXYZRotation), so every cube keeps the exact angle it has on the mob.
GeckoLib file space -> block space: x is mirrored (file +X is the mob's left, which a viewer in front of the north
face sees on the right, block -X), y and z are kept, the mask faces north like the blockstate expects.

Each cube face's texels are copied from the mob texture into a packed sheet, turned to the orientation the block
face's UV expects (FaceBakery / FaceInfo vertex order), resampled to DENSITY texels per 1/16 block and reduced to a
small per-mask palette (hard steps, no dithering, no noise).

The blockstates (written by the Creature lane) already pick <kind>_mask / <kind>_mask_wall by `wall` and turn them by
`facing`. Picture: tools/preview/models/_mask_blocks.png (block model, three-quarter view, next to the mob's head).
"""
import copy
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from geo import ASSETS, MODEL_DIR, TEX_DIR, TOOLS  # noqa: E402
import preview as PV  # noqa: E402  (GeckoLib bone maths and the software renderer)

NS = "bleachmod"
BLOCK_MODELS = os.path.join(ASSETS, "models", "block")
ITEM_MODELS = os.path.join(ASSETS, "models", "item")
BLOCK_TEX = os.path.join(ASSETS, "textures", "block")
SHEET = os.path.join(TOOLS, "preview", "models", "_mask_blocks.png")

ORDER = ["fishbone_d", "hexapodus", "acidwire", "shrieker", "grand_fisher",
         "gillian", "forest_gillian", "evolving_gillian", "hooleer", "runuganga",
         "adjuchas_grimmjow", "adjuchas_shawlong", "adjuchas_yylfordt", "adjuchas_apacci",
         "adjuchas_sung_sun", "vasto_harribel", "vasto_baraggan", "vasto_ulquiorra",
         "vasto_white", "vasto_horned"]

# ----------------------------------------------------------------------------- tunables
DENSITY = 3.0            # texels per 1/16 block on the mask (the mobs are painted at about 3)
TONES = 6                # colours per cube face after resampling (hard steps, vanilla-like shade ramp)
SKIP_BONES = ("hair", "braid", "lure", "tongue", "cero")
# Size: the mask's core (its cubes minus long thin ones: horns, antlers, spines, a Gillian's nose) is scaled so its
# face is FACE px across (wider of width and height). Horns and antlers may then reach OVERHANG px past the block on
# each side, like a dragon head; if they would reach further, or the core would not fit in the block, the scale drops.
FACE = 11.0             # the core is the middle 94% of the mass, so the face itself comes out ~12-14 px
OVERHANG = 7.5
MAX_SCALE = 1.75
STAND_TOP = 2.5          # floor: the mask's lowest point rests here, on the stand's post
PLAQUE_FRONT = 14.5      # wall: the core's back sits flush on the plaque's face
# (wall: horns that sweep back past the core's back go into the plaque and the wall behind it, out of sight)

# Per kind (all optional). roots: bones whose subtrees are the mask (default head). drop_near: [(rgb, tolerance)] cubes of
# these mean colours are left out. keep_bones: bones kept whole. keep_flesh / keep_dark: keep every coloured / dark cube.
# marks: False leaves out strongly coloured cubes (hair). dark_max: largest dark cube kept. y_cut: leave out cubes whose
# centre is below this file-space height (necks). face: this kind's FACE.
CONFIG = {
    "fishbone_d": dict(drop_near=[((53, 67, 50), 20)]),          # green hide at the back of the skull
    "hexapodus": dict(),
    "acidwire": dict(drop_near=[((50, 51, 33), 20)]),            # green throat
    "shrieker": dict(keep_bones=("tuft",)),                      # the black quills on its crown
    "grand_fisher": dict(),
    "gillian": dict(),
    "forest_gillian": dict(),
    "evolving_gillian": dict(),
    "hooleer": dict(),
    "runuganga": dict(drop_near=[((148, 137, 116), 8)]),         # the sand neck
    "adjuchas_grimmjow": dict(),
    "adjuchas_shawlong": dict(drop_near=[((42, 42, 53), 12)]),   # dark throat
    "adjuchas_yylfordt": dict(),
    "adjuchas_apacci": dict(),
    "adjuchas_sung_sun": dict(),
    "vasto_harribel": dict(marks=False),                        # the jaw mask only: no hair
    "vasto_baraggan": dict(keep_flesh=True, keep_dark=True, y_cut=28.95),   # tan skull, gold crown and rubies; no neck
    "vasto_ulquiorra": dict(dark_max=2.0, y_cut=24.0),             # leave the black hair and the neck out
    "vasto_white": dict(),
    "vasto_horned": dict(marks=False),                          # no orange hair
}

F = np.diag([-1.0, 1.0, 1.0])       # file space -> block space mirror

# file-space face corners (top-left, top-right, bottom-left) as preview.py and GeckoLib map a face's UV onto them
FILE_CORNERS = {
    "north": ((0, 1, 0), (1, 1, 0), (0, 0, 0)),
    "south": ((1, 1, 1), (0, 1, 1), (1, 0, 1)),
    "east": ((0, 1, 1), (0, 1, 0), (0, 0, 1)),
    "west": ((1, 1, 0), (1, 1, 1), (1, 0, 0)),
    "up": ((0, 1, 1), (1, 1, 1), (0, 1, 0)),
    "down": ((0, 0, 0), (1, 0, 0), (0, 0, 1)),
}
# block faces: the corners that get (u0,v0), (u1,v0), (u0,v1) (FaceInfo vertex 0, 3, 1); 1 = max extent
JAVA_CORNERS = {
    "north": ((1, 1, 0), (0, 1, 0), (1, 0, 0)),
    "south": ((0, 1, 1), (1, 1, 1), (0, 0, 1)),
    "west": ((0, 1, 0), (0, 1, 1), (0, 0, 0)),
    "east": ((1, 1, 1), (1, 1, 0), (1, 0, 1)),
    "up": ((0, 1, 0), (1, 1, 0), (0, 1, 1)),
    "down": ((0, 0, 1), (1, 0, 1), (0, 0, 0)),
}
# a file face lands on this block face after the x mirror (file "east" is the -X side, block east is +X)
FACE_MAP = {"north": "north", "south": "south", "east": "east", "west": "west", "up": "up", "down": "down"}
NORMALS = {"north": (0, 0, -1), "south": (0, 0, 1), "west": (-1, 0, 0), "east": (1, 0, 0),
           "up": (0, 1, 0), "down": (0, -1, 0)}


# ----------------------------------------------------------------------------- reading the mob
def bone_mats(g):
    bones = {b["name"]: b for b in g["bones"]}
    mats = {}

    def mat_of(name):
        if name not in mats:
            b = bones[name]
            parent = mat_of(b["parent"]) if b.get("parent") else np.eye(4)
            piv = np.array(b.get("pivot", [0, 0, 0]), dtype=float)
            rot = np.array(b.get("rotation", [0, 0, 0]), dtype=float)
            mats[name] = parent @ PV.tr(piv) @ PV.rot_file(rot) @ PV.tr(-piv)
        return mats[name]
    return {n: mat_of(n) for n in bones}


def subtree(g, roots):
    kids = {}
    for b in g["bones"]:
        kids.setdefault(b.get("parent"), []).append(b["name"])
    keep, st = [], list(roots)
    while st:
        n = st.pop()
        if n.startswith(SKIP_BONES):
            continue
        keep.append(n)
        st += kids.get(n, [])
    return keep


class Src:
    """One mob cube in file space."""

    def __init__(self, bone, c, M):
        o = np.array(c["origin"], dtype=float)
        s = np.array(c["size"], dtype=float)
        inf = c.get("inflate", 0)
        self.bone, self.lo, self.hi = bone, o - inf, o + s + inf
        CM = M
        if "rotation" in c:
            piv = np.array(c.get("pivot", o + s / 2), dtype=float)
            CM = M @ PV.tr(piv) @ PV.rot_file(c["rotation"]) @ PV.tr(-piv)
        self.M = CM
        self.uv = c.get("uv", {})

    def corner(self, k):
        p = self.lo + (self.hi - self.lo) * np.array(k, dtype=float)
        return p

    def world(self, p):
        return (self.M @ np.array([*p, 1.0]))[:3]

    def corners_world(self):
        return [self.world(self.corner((i, j, k))) for i in (0, 1) for j in (0, 1) for k in (0, 1)]

    def center_world(self):
        return self.world((self.lo + self.hi) / 2)


def face_patch(tex, su, sv, uvd):
    """The face's texels, [0,0] at the file face's top-left corner, columns toward its top-right."""
    u, v = uvd["uv"]
    us, vs = uvd["uv_size"]
    x0, x1 = sorted((u * su, (u + us) * su))
    y0, y1 = sorted((v * sv, (v + vs) * sv))
    x0, y0 = int(round(x0)), int(round(y0))
    x1, y1 = max(x0 + 1, int(round(x1))), max(y0 + 1, int(round(y1)))
    a = tex[y0:y1, x0:x1]
    if us < 0:
        a = a[:, ::-1]
    if vs < 0:
        a = a[::-1, :]
    return a


def classify(rgba):
    """Colour class of a cube from its mean texel colour."""
    a = rgba.reshape(-1, 4).astype(float)
    a = a[a[:, 3] > 25]
    if len(a) == 0:
        return "empty", (0, 0, 0)
    m = a[:, :3].mean(0)
    lum = 0.299 * m[0] + 0.587 * m[1] + 0.114 * m[2]
    mx, mn = m.max(), m.min()
    sat = (mx - mn) / (mx + 1e-6)
    if mx < 90 or lum < 45:
        return "dark", tuple(m)
    if sat < 0.30 and lum > 110:
        return "bone", tuple(m)
    if sat > 0.45 and mx > 120:
        return "mark", tuple(m)
    return "flesh", tuple(m)


def load(kind):
    geo = json.load(open(os.path.join(MODEL_DIR, kind + ".geo.json")))
    g = geo["minecraft:geometry"][0]
    tex_img = Image.open(os.path.join(TEX_DIR, kind + ".png")).convert("RGBA")
    tex = np.asarray(tex_img)
    su = tex.shape[1] / g["description"]["texture_width"]
    sv = tex.shape[0] / g["description"]["texture_height"]
    return geo, g, tex_img, tex, su, sv


def pick_cubes(kind, cfg, g, tex, su, sv):
    mats = bone_mats(g)
    bones = {b["name"]: b for b in g["bones"]}
    names = subtree(g, cfg.get("roots", ["head"]))
    cubes = []
    for n in names:
        for c in bones[n].get("cubes", []):
            s = Src(n, c, mats[n])
            pix = [face_patch(tex, su, sv, d).reshape(-1, 4) for d in s.uv.values()]
            s.cls, s.col = classify(np.concatenate(pix)) if pix else ("empty", (0, 0, 0))
            s.vol = float(np.prod(np.maximum(s.hi - s.lo, 0.05)))
            cubes.append(s)
    bone = [c for c in cubes if c.cls == "bone"]
    if bone:
        pts = np.array([p for c in bone for p in c.corners_world()])
        blo, bhi = pts.min(0), pts.max(0)
        bvol = float(np.prod(bhi - blo))
        pad = 0.1 * (bhi - blo) + 1.0
    keep = []
    for c in cubes:
        if c.cls == "empty":
            continue
        if any(np.abs(np.array(c.col) - np.array(col)).max() < tol for col, tol in cfg.get("drop_near", ())):
            continue
        ctr = c.center_world()
        inside = bool(bone) and bool(np.all(ctr >= blo - 0.2) and np.all(ctr <= bhi + 0.2))
        near = bool(bone) and bool(np.all(ctr >= blo - pad) and np.all(ctr <= bhi + pad))
        if c.bone in cfg.get("keep_bones", ()):
            keep.append(c)
            continue
        if c.cls == "mark" and (not near or cfg.get("marks") is False) and not cfg.get("keep_flesh"):
            continue                    # strongly coloured parts on or next to the bone: eyes, horn tips, crowns
        small_mark = inside and c.vol < 2.0 and max(c.col) > 180 and             (max(c.col) - min(c.col)) / max(c.col) > 0.3          # small pale-coloured eyes
        if c.cls == "flesh" and not cfg.get("keep_flesh") and not small_mark:
            continue
        if c.cls == "dark" and not cfg.get("keep_dark") and (
                not inside or c.vol > min(cfg.get("dark_frac", 0.02) * bvol, cfg.get("dark_max", 1e9))):
            continue
        y_cut = cfg.get("y_cut")
        if y_cut is not None and ctr[1] < y_cut:
            continue
        keep.append(c)
    return cubes, keep


# ----------------------------------------------------------------------------- maths
def euler_xyz(R):
    """x, y, z (degrees) with R = Rz(z) Ry(y) Rx(x), the order CuboidRotation.EulerXYZRotation applies."""
    sy = -R[2, 0]
    sy = max(-1.0, min(1.0, sy))
    y = math.asin(sy)
    if abs(sy) < 0.999999:
        x = math.atan2(R[2, 1], R[2, 2])
        z = math.atan2(R[1, 0], R[0, 0])
    else:                                    # gimbal lock: put it all in z
        x = 0.0
        z = math.atan2(-R[0, 1], R[1, 1])
    return tuple(math.degrees(a) for a in (x, y, z))


def mat_xyz(e):
    x, y, z = (math.radians(a) for a in e)
    return PV.rz(z)[:3, :3] @ PV.ry(y)[:3, :3] @ PV.rx(x)[:3, :3]


# ----------------------------------------------------------------------------- the sheet of face textures
class Atlas:
    def __init__(self):
        self.items = []          # (key, rgba array)

    def add(self, arr):
        self.items.append(arr)
        return len(self.items) - 1

    def pack(self):
        sizes = [(a.shape[1] + 2, a.shape[0] + 2) for a in self.items]
        area = sum(w * h for w, h in sizes)
        W = 64
        while True:
            while W * W < area * 1.15:
                W *= 2
            order = sorted(range(len(sizes)), key=lambda i: -sizes[i][1])
            pos, x, y, rowh = {}, 0, 0, 0
            ok = True
            for i in order:
                w, h = sizes[i]
                if w > W:
                    ok = False
                    break
                if x + w > W:
                    x, y, rowh = 0, y + rowh, 0
                pos[i] = (x, y)
                x += w
                rowh = max(rowh, h)
            if ok and y + rowh <= W:
                break
            W *= 2
        img = np.zeros((W, W, 4), dtype=np.uint8)
        self.rects = {}
        for i, a in enumerate(self.items):
            x, y = pos[i]
            h, w = a.shape[:2]
            padded = np.pad(a, ((1, 1), (1, 1), (0, 0)), mode="edge")
            img[y:y + h + 2, x:x + w + 2] = padded
            self.rects[i] = (x + 1, y + 1, x + 1 + w, y + 1 + h)
        self.size = W
        self.img = img
        return img

    def uv(self, i):
        x0, y0, x1, y1 = self.rects[i]
        k = 16.0 / self.size
        return [x0 * k, y0 * k, x1 * k, y1 * k]


def _palette(px, n):
    q = Image.fromarray(px.astype(np.uint8).reshape(1, -1, 3), "RGB").quantize(
        colors=min(n, len(px)), method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    used = sorted(set(np.asarray(q).ravel().tolist()))
    return np.array(q.getpalette()[:3 * (max(used) + 1)], dtype=float).reshape(-1, 3)[used]


def quantize(patch, n, n_mark=3):
    """One face's texels in a few hard tones, mapped without dithering, so speckle collapses into flat steps. The face's
    neutral (bone) texels get n tones and its coloured texels (eyes, tear lines, rubies, horn tips) n_mark tones of their
    own, so a few texels of a marking are never averaged into the bone."""
    a = patch.copy()
    op = a[:, :, 3] > 127
    a[:, :, 3] = np.where(op, 255, 0)
    if op.sum() <= n:
        return a
    px = a[:, :, :3][op].astype(float)
    mx, mn = px.max(1), px.min(1)
    col = ((mx - mn) / (mx + 1e-6) > 0.28) & (mx > 60)
    out = px.copy()
    for sel, k in ((~col, n), (col, n_mark)):
        if sel.sum() > k:
            pal = _palette(px[sel], k)
            out[sel] = pal[np.argmin(((px[sel][:, None, :] - pal[None, :, :]) ** 2).sum(-1), axis=1)]
    a[:, :, :3][op] = out.astype(np.uint8)
    return a


# ----------------------------------------------------------------------------- building
def core_bounds(cubes, keep=0.94):
    """Bounds of the mask's mass: the middle `keep` of its volume on each axis. Horns, antlers, spines and a Gillian's
    nose hold little volume, so they fall outside; skull, brow, jaw and face plates set the core."""
    rng = np.random.default_rng(7)
    pts = []
    for c in cubes:
        n = int(min(400, max(4, c.vol * 6)))
        loc = c.lo + rng.random((n, 3)) * (c.hi - c.lo)
        w = np.array([F @ c.world(p) for p in loc])
        pts.append((w, np.full(n, c.vol / n)))
    P = np.concatenate([p for p, _ in pts])
    W = np.concatenate([w for _, w in pts])
    lo, hi = np.empty(3), np.empty(3)
    for ax in range(3):
        o = np.argsort(P[:, ax])
        cw = np.cumsum(W[o]) / W.sum()
        lo[ax] = P[o[np.searchsorted(cw, (1 - keep) / 2)], ax]
        hi[ax] = P[o[min(len(o) - 1, np.searchsorted(cw, 1 - (1 - keep) / 2))], ax]
    return lo, hi


def bounds(cubes):
    pts = np.array([F @ p for c in cubes for p in c.corners_world()])
    return pts.min(0), pts.max(0)


def scale_for(kind, lo, hi, clo, chi):
    """Core face FACE px across, the core inside the block, everything within OVERHANG of it."""
    csz, sz = chi - clo, hi - lo
    face = CONFIG[kind].get("face", FACE)
    s = face / max(csz[0], csz[1])
    s = min(s, 15.0 / csz[0], (16.0 - STAND_TOP - 0.2) / csz[1], (PLAQUE_FRONT + OVERHANG) / csz[2], MAX_SCALE)
    # the floor form centres the core in x and z and stands on STAND_TOP: each side may reach OVERHANG past the block
    cc = (clo + chi) / 2
    for ax in (0, 2):
        reach = max(cc[ax] - lo[ax], hi[ax] - cc[ax])
        s = min(s, (8.0 + OVERHANG) / reach)
    s = min(s, (16.0 + OVERHANG - STAND_TOP) / sz[1])
    # the wall form: the core's back on the plaque, the rest no deeper than the plaque and no further out than OVERHANG
    s = min(s, (PLAQUE_FRONT + OVERHANG) / max(chi[2] - lo[2], 1e-6))
    return s


def build(kind):
    cfg = CONFIG[kind]
    geo, g, tex_img, tex, su, sv = load(kind)
    allc, cubes = pick_cubes(kind, cfg, g, tex, su, sv)
    lo, hi = bounds(cubes)                       # block space at scale 1 (x mirrored)
    clo, chi = core_bounds(cubes)
    s = scale_for(kind, lo, hi, clo, chi)

    atlas = Atlas()
    parts = []          # per cube: (center_block_unit_scale, half extents, euler, faces{name: atlas idx})
    for c in cubes:
        R = c.M[:3, :3]
        Rb = F @ R @ F
        e = euler_xyz(Rb)
        size = c.hi - c.lo
        faces = {}
        for fname, uvd in c.uv.items():
            tl, tr_, bl = (np.array(k, dtype=float) for k in FILE_CORNERS[fname])
            wv, hv = (tr_ - tl) * size, (bl - tl) * size
            wlen, hlen = np.linalg.norm(wv) * s, np.linalg.norm(hv) * s
            if wlen < 1e-4 or hlen < 1e-4:
                continue
            patch = face_patch(tex, su, sv, uvd)
            # corners in element space (mirrored x): which way the patch must turn for the block face
            jf = FACE_MAP[fname]
            jtl, jtr, jbl = (np.array(k, dtype=float) for k in JAVA_CORNERS[jf])
            ftl, ftr, fbl = (F @ ((k - 0.5)) for k in (tl, tr_, bl))
            jtl, jtr, jbl = jtl - 0.5, jtr - 0.5, jbl - 0.5
            pu, pv = ftr - ftl, fbl - ftl
            ju, jv = jtr - jtl, jbl - jtl
            arr = patch
            if abs(np.dot(ju, pu)) > 0.5:          # same axes
                if np.dot(ju, pu) < 0:
                    arr = arr[:, ::-1]
                if np.dot(jv, pv) < 0:
                    arr = arr[::-1, :]
                tw, th = wlen, hlen
            else:                                    # swapped axes
                arr = np.transpose(arr, (1, 0, 2))
                if np.dot(ju, pv) < 0:
                    arr = arr[:, ::-1]
                if np.dot(jv, pu) < 0:
                    arr = arr[::-1, :]
                tw, th = hlen, wlen
            W = max(1, int(round(tw * DENSITY)))
            H = max(1, int(round(th * DENSITY)))
            im = Image.fromarray(np.ascontiguousarray(arr), "RGBA")
            im = im.resize((W, H), Image.BOX)
            faces[jf] = atlas.add(quantize(np.asarray(im), TONES))
        if faces:
            parts.append((c, e, faces))
    img = atlas.pack()
    return dict(kind=kind, cubes=cubes, all=allc, parts=parts, atlas=atlas, img=img, lo=lo, hi=hi, clo=clo, chi=chi,
                s=s, geo=geo, tex=tex_img)


def elements(B, s, off, prefix="mask"):
    out = []
    for i, (c, e, faces) in enumerate(B["parts"]):
        ctr = F @ c.center_world() * s + off
        half = (c.hi - c.lo) * s / 2
        el = {"name": "%s_%d" % (prefix, i),
              "from": [r3(v) for v in ctr - half], "to": [r3(v) for v in ctr + half]}
        if any(abs(a) > 1e-3 for a in e):
            el["rotation"] = {"x": r3(e[0]), "y": r3(e[1]), "z": r3(e[2]), "origin": [r3(v) for v in ctr]}
        el["faces"] = {f: {"uv": [r4(v) for v in B["atlas"].uv(ix)], "texture": "#mask"} for f, ix in faces.items()}
        out.append(el)
    return out


def r3(v):
    v = round(float(v), 3)
    return 0.0 if v == 0 else v


def r4(v):
    return round(float(v), 5)


def wood(name, f, t, cull=()):
    faces = {}
    for d in ("north", "south", "east", "west", "up", "down"):
        faces[d] = {"uv": auto_uv(d, f, t), "texture": "#back"}
        if d in cull:
            faces[d]["cullface"] = d
    return {"name": name, "from": list(f), "to": list(t), "faces": faces}


def auto_uv(face, f, t):
    x1, y1, z1 = f
    x2, y2, z2 = t
    return {"down": [x1, 16 - z2, x2, 16 - z1], "up": [x1, z1, x2, z2],
            "north": [16 - x2, 16 - y2, 16 - x1, 16 - y1], "south": [x1, 16 - y2, x2, 16 - y1],
            "west": [z1, 16 - y2, z2, 16 - y1], "east": [16 - z2, 16 - y2, 16 - z1, 16 - y1]}[face]


def models(B):
    kind, s, lo, hi, clo, chi = B["kind"], B["s"], B["lo"], B["hi"], B["clo"], B["chi"]
    tex = {"particle": "%s:block/mask_trophy_back" % NS, "mask": "%s:block/%s_mask" % (NS, kind),
           "back": "%s:block/mask_trophy_back" % NS}
    cc = (clo + chi) / 2
    # floor: a two-step stand with a short post; the core centred over it, the lowest point on the post
    off = np.array([8.0 - s * cc[0], STAND_TOP - s * lo[1], 8.0 - s * cc[2]])
    floor = [wood("stand_base", (3, 0, 4), (13, 1, 12), cull=("down",)),
             wood("stand_top", (4, 1, 5), (12, 2, 11)),
             wood("stand_post", (7, 2, 7), (9, STAND_TOP + 1.5, 9))]
    floor += elements(B, s, off)
    # wall: a bevelled plaque against the wall; the core's back flush on its face, the core centred on it
    offw = np.array([8.0 - s * cc[0], 8.0 - s * cc[1], PLAQUE_FRONT - s * chi[2]])
    wall = [wood("plaque", (2, 1, 15), (14, 15, 16), cull=("south",)),
            wood("plaque_panel", (3, 2, 14.5), (13, 14, 15))]
    wall += elements(B, s, offw)
    # item: the mask alone at the block's scale, core centred; the display scale shrinks it to fit a slot
    offi = np.array([8.0, 8.0, 8.0]) - s * cc
    item = elements(B, s, offi)
    reach = max(np.abs(lo - cc).max(), np.abs(hi - cc).max()) * s * 2           # widest span through the centre
    k = min(1.0, 16.0 / reach) if reach > 0 else 1.0
    B["item_fit"] = k

    def model(els, textures, display=None):
        m = {"parent": "minecraft:block/block", "ambientocclusion": False, "textures": textures}
        if display:
            m["display"] = display
        m["elements"] = els
        return m
    disp = {
        "gui": {"rotation": [25, 205, 0], "translation": [0, 0, 0], "scale": [r3(0.8 * k)] * 3},
        "ground": {"rotation": [0, 0, 0], "translation": [0, 3, 0], "scale": [r3(0.4 * k)] * 3},
        "fixed": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [r3(0.7 * k)] * 3},
        "on_shelf": {"rotation": [0, 180, 0], "translation": [0, 0, 0], "scale": [1, 1, 1]},
        "thirdperson_righthand": {"rotation": [75, 45, 0], "translation": [0, 2.5, 0], "scale": [0.375, 0.375, 0.375]},
        "thirdperson_lefthand": {"rotation": [75, 45, 0], "translation": [0, 2.5, 0], "scale": [0.375, 0.375, 0.375]},
        "firstperson_righthand": {"rotation": [0, 45, 0], "translation": [0, 0, 0], "scale": [0.4, 0.4, 0.4]},
        "firstperson_lefthand": {"rotation": [0, 225, 0], "translation": [0, 0, 0], "scale": [0.4, 0.4, 0.4]},
    }
    itex = {"particle": "%s:block/%s_mask" % (NS, kind), "mask": "%s:block/%s_mask" % (NS, kind)}
    return model(floor, tex), model(wall, tex), model(item, itex, disp)


# ----------------------------------------------------------------------------- writing
def dump(obj):
    """Readable JSON: elements one per block, numbers inline."""
    def line(o):
        return json.dumps(o, separators=(", ", ": "))
    s = "{\n"
    keys = list(obj)
    for i, k in enumerate(keys):
        v = obj[k]
        comma = "," if i < len(keys) - 1 else ""
        if k == "elements":
            s += '  "elements": [\n'
            rows = []
            for e in v:
                parts = []
                for a, b in e.items():
                    if a == "faces":
                        parts.append('      "faces": {\n' + ",\n".join(
                            '        %s: %s' % (json.dumps(f), line(d)) for f, d in b.items()) + "\n      }")
                    else:
                        parts.append('      %s: %s' % (json.dumps(a), line(b)))
                rows.append("    {\n" + ",\n".join(parts) + "\n    }")
            s += ",\n".join(rows) + "\n  ]" + comma + "\n"
        elif k in ("textures", "display"):
            s += '  %s: {\n' % json.dumps(k) + ",\n".join(
                '    %s: %s' % (json.dumps(a), line(b)) for a, b in v.items()) + "\n  }" + comma + "\n"
        else:
            s += '  %s: %s%s\n' % (json.dumps(k), line(v), comma)
    return s + "}\n"


def write(path, text):
    with open(path, "w", newline="\n", encoding="utf-8") as fh:
        fh.write(text)


# ----------------------------------------------------------------------------- pictures (block model renderer)
def model_faces(model, textures):
    """A block model JSON as preview.py faces, in file space (x mirrored back) so preview's camera sees it as the game
    does. Independent of the builder: reads only the JSON (FaceInfo vertex order, Rz*Ry*Rx about origin)."""
    out = []
    for el in model["elements"]:
        f, t = np.array(el["from"], float), np.array(el["to"], float)
        R, o = np.eye(3), np.zeros(3)
        r = el.get("rotation")
        if r:
            if "axis" in r:
                e = [0, 0, 0]
                e["xyz".index(r["axis"])] = r["angle"]
            else:
                e = [r.get("x", 0), r.get("y", 0), r.get("z", 0)]
            R, o = mat_xyz(e), np.array(r["origin"], float)
        for fname, d in el["faces"].items():
            tl, tr_, bl = (f + (t - f) * np.array(k, float) for k in JAVA_CORNERS[fname])
            tl, tr_, bl = (R @ (p - o) + o for p in (tl, tr_, bl))
            n = R @ np.array(NORMALS[fname], float)
            u0, v0, u1, v1 = d["uv"]
            tkey = d["texture"].lstrip("#")
            out.append((F @ tl, F @ tr_, F @ bl, F @ n, (u0, v0), (u1 - u0, v1 - v0), tkey))
    return out


def raster(faces, texs, yaw, pitch, size, scale, center, bg=(34, 32, 42)):
    W, H = size
    V = PV.rx(math.radians(pitch))[:3, :3] @ PV.ry(math.radians(yaw))[:3, :3]
    img = np.zeros((H, W, 3))
    img[:] = bg
    zbuf = np.full((H, W), np.inf)
    light = np.array([-0.35, 0.75, -0.55])
    light /= np.linalg.norm(light)
    cx, cy = center
    for tl, trr, bl, n, uv, uvs, tk in faces:
        ta = texs[tk]
        th, tw = ta.shape[:2]
        P = [V @ p for p in (tl, trr, bl)]
        nv = V @ n
        if nv[2] > 1e-6:
            continue
        A, B, C = (np.array([W / 2 + (p[0] - cx) * scale, H / 2 - (p[1] - cy) * scale, p[2]]) for p in P)
        e1, e2 = B - A, C - A
        det = e1[0] * e2[1] - e1[1] * e2[0]
        if abs(det) < 1e-9:
            continue
        D = A + e1 + e2
        xs, ys = [A[0], B[0], C[0], D[0]], [A[1], B[1], C[1], D[1]]
        xa, xb = max(0, int(math.floor(min(xs)))), min(W - 1, int(math.ceil(max(xs))))
        ya, yb = max(0, int(math.floor(min(ys)))), min(H - 1, int(math.ceil(max(ys))))
        if xa > xb or ya > yb:
            continue
        gy, gx = np.mgrid[ya:yb + 1, xa:xb + 1]
        px, py = gx + 0.5 - A[0], gy + 0.5 - A[1]
        a = (px * e2[1] - py * e2[0]) / det
        b = (e1[0] * py - e1[1] * px) / det
        m = (a >= -1e-6) & (a <= 1 + 1e-6) & (b >= -1e-6) & (b <= 1 + 1e-6)
        if not m.any():
            continue
        z = A[2] + a * e1[2] + b * e2[2]
        uu = (uv[0] + np.clip(a, 0, 0.9999) * uvs[0]) / 16 * tw
        vv = (uv[1] + np.clip(b, 0, 0.9999) * uvs[1]) / 16 * th
        u = np.clip(np.floor(uu), 0, tw - 1).astype(int)
        v = np.clip(np.floor(vv), 0, th - 1).astype(int)
        texel = ta[v, u]
        m &= texel[:, :, 3] > 25
        m &= z < zbuf[ya:yb + 1, xa:xb + 1]
        if not m.any():
            continue
        nn = n / (np.linalg.norm(n) + 1e-9)
        lit = 0.72 + 0.28 * max(0.0, float(nn @ light))
        reg = img[ya:yb + 1, xa:xb + 1]
        reg[m] = texel[m][:, :3] * lit
        zbuf[ya:yb + 1, xa:xb + 1][m] = z[m]
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB")


def render_model(model, texs, yaw, pitch, size=240, center3=(8, 8, 8), span=20.0):
    faces = model_faces(model, texs)
    V = PV.rx(math.radians(pitch))[:3, :3] @ PV.ry(math.radians(yaw))[:3, :3]
    c = V @ (F @ np.array(center3, float))
    return raster(faces, texs, yaw, pitch, (size, size), size / span, (c[0], c[1]))


def render_head(B, yaw, pitch, size=240):
    """The mob's own head cubes (the whole head bone, unfiltered) with preview.py's renderer, for comparison."""
    geo = copy.deepcopy(B["geo"])
    g = geo["minecraft:geometry"][0]
    keep = set(subtree(g, CONFIG[B["kind"]].get("roots", ["head"])))
    for b in g["bones"]:
        if b["name"] not in keep:
            b["cubes"] = []
    pts = np.array([p for c in B["all"] for p in c.corners_world()])
    lo, hi = pts.min(0), pts.max(0)
    span = max(hi - lo) * 1.2
    ctr = (lo + hi) / 2
    V = PV.rx(math.radians(pitch))[:3, :3] @ PV.ry(math.radians(yaw))[:3, :3]
    cv = V @ ctr
    im = PV.render(geo, B["tex"], {}, yaw, pitch, (size, size), size / span, (cv[0], cv[1] - size / (size / span) * 0.42),
                   bg=(34, 32, 42))
    return im


def tile(B, floor, wall, size=240):
    texs = {"mask": B["img"], "back": np.asarray(Image.open(os.path.join(BLOCK_TEX, "mask_trophy_back.png")).convert("RGBA"))}
    yaw, pitch = -35, 18
    a = render_head(B, yaw, pitch, size)
    b = render_model(floor, texs, yaw, pitch, size, (8, 10, 8), 27)
    c = render_model(wall, texs, 30, 12, size, (8, 8, 8), 27)
    t = Image.new("RGB", (size * 3, size + 16), (16, 14, 20))
    for i, im in enumerate((a, b, c)):
        t.paste(im, (i * size, 16))
    ImageDraw.Draw(t).text((4, 2), "%s   mob head | floor | wall   (%d elements, %dpx sheet)" % (
        B["kind"], len(B["parts"]), B["atlas"].size), fill=(230, 230, 235))
    return t


def main(kinds):
    if not kinds:
        kinds = ORDER
    tiles = []
    for k in kinds:
        B = build(k)
        floor, wall, item = models(B)
        write(os.path.join(BLOCK_MODELS, k + "_mask.json"), dump(floor))
        write(os.path.join(BLOCK_MODELS, k + "_mask_wall.json"), dump(wall))
        write(os.path.join(ITEM_MODELS, k + "_mask.json"), dump(item))
        Image.fromarray(B["img"], "RGBA").save(os.path.join(BLOCK_TEX, k + "_mask.png"))
        print("%-18s cubes %3d/%3d  scale %.2f  sheet %d" % (k, len(B["parts"]), len(B["all"]), B["s"], B["atlas"].size))
        tiles.append(tile(B, floor, wall))
    cols = 2 if len(tiles) > 1 else 1
    tw, th = tiles[0].size
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (tw * cols, th * rows), (16, 14, 20))
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % cols) * tw, (i // cols) * th))
    os.makedirs(os.path.dirname(SHEET), exist_ok=True)
    sheet.save(SHEET)
    print("picture:", SHEET)


if __name__ == "__main__":
    main(sys.argv[1:])
