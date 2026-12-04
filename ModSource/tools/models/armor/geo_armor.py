"""GeckoLib armour: one model and one texture per armour item, built from the armour part designs.

Usage:  python ModSource/tools/models/armor/geo_armor.py [item ...]        build (default: every item), then preview
        python ModSource/tools/models/armor/geo_armor.py --rows            print the ArmorParts.java rows
        python ModSource/tools/models/armor/geo_armor.py --write-rows      rewrite them in ArmorParts.java (run this
                                                                           after moving an anchor or changing a fit)
        python ModSource/tools/models/armor/geo_armor.py --preview-only    redraw tools/preview/armor_geo.png
Writes, per armour item that has 3D parts:
  src/main/resources/assets/bleachmod/geckolib/models/armor/<item>.geo.json
  src/main/resources/assets/bleachmod/textures/armor/<item>.png
and tools/preview/armor_geo.png (every set worn: front, three-quarter, back, side, stride, sneak).

How a model is laid out (GeckoLib 5.5.7 GeoArmorRenderer; GeckoLib does not draw vanilla's painted layer for
a piece it draws, so the model holds the whole garment):
  armorHead / armorBody / armorRightArm / armorLeftArm / armorRightLeg / armorLeftLeg (boots: armorRightBoot /
  armorLeftBoot)    follow the wearer's body parts; each holds the painted layer of that part as inflated cubes
  <part>            one child bone per design part (armor_sets.py), pivot = the part's anchor
  <part>_s2, _s3    hanging cloth is cut into segments, each a child of the one above, pivot on the cut; the
                    renderer (client/armor/SoulArmorRenderer.java) turns them each frame
Parts, anchors, sway and the number of segments come from client/armor/ArmorParts.java (the single table).

Spaces. Designs are in BONE space (armorkit.py: x = wearer's left, y = down, z = back, origin = the body
part's pivot). The file is GeckoLib / Bedrock space: y up, feet at 0, +x = wearer's left, front = -z, so
file = pivot + (x, -y, z). Cube rotation in the file: the cube turns by Rz(-rz) Ry(ry) Rx(-rx) about its pivot
(GeometryCube.bake negates x and y angles and the x axis). Face textures (GeometryQuadUvs, checked against
VertexSet): seen from outside, north runs -x -> +x, south +x -> -x, west (+x side) front -> back, east back ->
front, up -x -> +x with the back edge on top, down -x -> +x with the front edge on top.
Deterministic: same input, same files.
"""
import json
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import armorkit as ak  # noqa: E402
import armor_sets as ad  # noqa: E402
import heldkit as hk  # noqa: E402
import urahara_gear as ug  # noqa: E402

ug.register()

GEO_DIR = os.path.join(hk.ASSETS, "geckolib", "models", "armor")
TEX_DIR = os.path.join(hk.ASSETS, "textures", "armor")
EQUIP = os.path.join(hk.ASSETS, "textures", "entity", "equipment")
PARTS_JAVA = os.path.join(hk.MODSRC, "src", "main", "java", "com", "bleachmod", "client", "armor", "ArmorParts.java")
PREVIEW = os.path.join(hk.TOOLS, "preview", "armor_geo.png")

G = np.diag([1.0, -1.0, 1.0])          # bone space <-> file space (about the body part's pivot)
MIRROR = ak.MIRROR

# body part -> its pivot in the file (the GeckoLib armour template)
PIVOT = {"HEAD": (0, 24, 0), "BODY": (0, 24, 0), "RIGHT_ARM": (-5, 22, 0), "LEFT_ARM": (5, 22, 0),
         "RIGHT_LEG": (-2, 12, 0), "LEFT_LEG": (2, 12, 0)}
PARENT = {"HEAD": "bipedHead", "BODY": "bipedBody", "RIGHT_ARM": "bipedRightArm", "LEFT_ARM": "bipedLeftArm",
          "RIGHT_LEG": "bipedRightLeg", "LEFT_LEG": "bipedLeftLeg"}


def armor_bone(bone, slot):
    """The GeckoLib bone a design bone is drawn on. Boots have their own leg bones."""
    if bone in ("RIGHT_LEG", "LEFT_LEG") and slot == "feet":
        return "armorRightBoot" if bone == "RIGHT_LEG" else "armorLeftBoot"
    return {"HEAD": "armorHead", "BODY": "armorBody", "RIGHT_ARM": "armorRightArm", "LEFT_ARM": "armorLeftArm",
            "RIGHT_LEG": "armorRightLeg", "LEFT_LEG": "armorLeftLeg"}[bone]


# set -> (equipment asset, [(item, slot)]). An item's painted layer comes from the first set that lists it.
SETS = {
    "shihakusho": ("shihakusho", [("shihakusho_kosode", "chest"), ("shihakusho_hakama", "legs"),
                                  ("shihakusho_waraji", "feet")]),
    "captains_haori": ("captains_haori", [("captains_haori", "chest")]),
    "academy_uniform": ("academy_uniform", [("academy_kosode", "chest"), ("academy_hakama", "legs")]),
    "kido_corps": ("kido_corps", [("kido_hood", "head"), ("kido_robe", "chest"), ("kido_sash", "legs")]),
    "arrancar_uniform": ("arrancar_uniform", [("arrancar_jacket", "chest"), ("arrancar_hakama", "legs")]),
    "royal_guard_robes": ("royal_guard_robes", [("royal_guard_robe", "chest"), ("royal_guard_hakama", "legs"),
                                                ("royal_guard_zori", "feet")]),
    "quincy_uniform": ("quincy_uniform", [("quincy_mantle", "head"), ("quincy_tunic", "chest"),
                                          ("quincy_trousers", "legs")]),
    "hollow_bone": ("hollow_bone", [("bone_helm", "head"), ("bone_cuirass", "chest"), ("bone_greaves", "legs"),
                                    ("bone_sabatons", "feet")]),
    "onmitsukido": ("onmitsukido", [("onmitsu_hood", "head"), ("onmitsu_garb", "chest"), ("onmitsu_leggings", "legs"),
                                    ("onmitsu_tabi", "feet")]),
    "adjuchas_hide": ("adjuchas_hide", [("adjuchas_mask", "head"), ("adjuchas_mantle", "chest"),
                                        ("adjuchas_leggings", "legs"), ("adjuchas_claws", "feet")]),
    "menos_cloak": ("menos_cloak", [("menos_cloak", "chest")]),
    "tentoken": ("tentoken", [("tentoken", "chest")]),
    "crown_of_hueco_mundo": ("crown_of_hueco_mundo", [("crown_of_hueco_mundo", "head")]),
    "hierro": ("hierro", [("hierro_helm", "head"), ("hierro_cuirass", "chest"), ("hierro_greaves", "legs"),
                          ("hierro_sabatons", "feet")]),
    "urahara": ("urahara", [("urahara_hat", "head"), ("urahara_haori", "chest"), ("urahara_samue", "legs"),
                            ("urahara_geta", "feet")]),
}
# how closely each set is worn (armorkit.FITS); sets not listed are cloth
PLATE = ("hollow_bone", "adjuchas_hide", "hierro", "crown_of_hueco_mundo")


def fit_of(set_name):
    return "plate" if set_name in PLATE else "cloth"


ITEM_SET = {}
for _s, _v in SETS.items():
    for _i, _ in _v[1]:
        ITEM_SET.setdefault(_i, _s)

# what is worn together in the preview and the overlap check (a set may borrow pieces of another)
OUTFITS = dict({s: [i for i, _ in v[1]] for s, v in SETS.items()},
               captains_haori=["captains_haori", "shihakusho_hakama", "shihakusho_waraji"])

ITEMS = {}      # item -> (asset, slot)
for _asset, _items in SETS.values():
    for _item, _slot in _items:
        ITEMS.setdefault(_item, (_asset, _slot))

# the painted layer of each slot: (bone, box min, box size, inflation, texture, texture offset, mirrored)
# (HumanoidModel.createArmorMeshSet: outer 1.0, inner 0.5, legs 0.1 less, the hat part 0.5 more)
SHELL = {
    "head": [("HEAD", (-4, -8, -4), (8, 8, 8), 1.0, "main", (0, 0), False),
             ("HEAD", (-4, -8, -4), (8, 8, 8), 1.5, "main", (32, 0), False)],
    "chest": [("BODY", (-4, 0, -2), (8, 12, 4), 1.0, "main", (16, 16), False),
              ("RIGHT_ARM", (-3, -2, -2), (4, 12, 4), 1.0, "main", (40, 16), False),
              ("LEFT_ARM", (-1, -2, -2), (4, 12, 4), 1.0, "main", (40, 16), True)],
    "legs": [("BODY", (-4, 0, -2), (8, 12, 4), 0.5, "legs", (16, 16), False),
             ("RIGHT_LEG", (-2, 0, -2), (4, 12, 4), 0.4, "legs", (0, 16), False),
             ("LEFT_LEG", (-2, 0, -2), (4, 12, 4), 0.4, "legs", (0, 16), True)],
    "feet": [("RIGHT_LEG", (-2, 0, -2), (4, 12, 4), 0.9, "main", (0, 16), False),
             ("LEFT_LEG", (-2, 0, -2), (4, 12, 4), 0.9, "main", (0, 16), True)],
}

# face -> (which corner holds texel (0, 0): 0 = min, 1 = max per axis; u direction; v direction), bone space
CANON = {
    "north": ((0, 0, 0), (1, 0, 0), (0, 1, 0)),
    "south": ((1, 0, 1), (-1, 0, 0), (0, 1, 0)),
    "west": ((1, 0, 0), (0, 0, 1), (0, 1, 0)),
    "east": ((0, 0, 1), (0, 0, -1), (0, 1, 0)),
    "up": ((0, 0, 1), (1, 0, 0), (0, 0, -1)),
    "down": ((0, 1, 0), (1, 0, 0), (0, 0, 1)),
}
NORMAL = {"north": (0, 0, -1), "south": (0, 0, 1), "west": (1, 0, 0), "east": (-1, 0, 0), "up": (0, -1, 0),
          "down": (0, 1, 0)}
FACES = ("north", "south", "east", "west", "up", "down")


# ----------------------------------------------------------------------------- the Java table
import re  # noqa: E402

ROW = re.compile(r'row\("(\w+)",\s*"(\w+)",\s*Bone\.(\w+),\s*([-\d.]+)f,\s*([-\d.]+)f,\s*([-\d.]+)f,\s*'
                 r'Sway\.(\w+),\s*([-\d.]+)f,\s*([-\d.]+)f,\s*([-\d.]+)f(?:,\s*(\d+))?\);')
CONST = re.compile(r'static final float (\w+) = ([-\d.]+)f;')


def read_table():
    """([row], {constant: value}) from ArmorParts.java."""
    rows, consts = [], {}
    with open(PARTS_JAVA, encoding="utf-8") as f:
        for line in f:
            m = ROW.search(line)
            if m:
                g = m.groups()
                rows.append(dict(item=g[0], model=g[1], bone=g[2],
                                 anchor=np.array([float(g[3]), float(g[4]), float(g[5])]),
                                 sway=g[6], gain=float(g[7]), cape=float(g[8]), slim=float(g[9]),
                                 segments=int(g[10]) if g[10] else None))
            c = CONST.search(line)
            if c:
                consts[c.group(1)] = float(c.group(2))
    return rows, consts


def designs():
    """item -> [ArmorModel] from every set builder, in design order."""
    out = {}
    for s in ad.BUILDERS:
        ak.FIT = fit_of(s)
        try:
            for m in ad.BUILDERS[s]():
                out.setdefault(m.item, []).append(m)
                out[m.item] += onto_arms(m)
        finally:
            ak.FIT = None
    return out


ARM_PIVOT = {"r": np.array([-5.0, 2.0, 0.0]), "l": np.array([5.0, 2.0, 0.0])}


def onto_arms(m):
    """A fixed part on the body that covers an arm (a mantle over the shoulder, the side of a cloak) is cut
    by that arm every time it swings. Its boxes that lie wholly beside the chest, round the upper arm, are
    taken off the body and hung on the arm instead, as <part>_arm_r / _arm_l: shoulder caps that turn with the arm.
    The boxes keep their place and their paint (the new part's anchor is chosen so nothing moves)."""
    if m.bone != "BODY" or m.sway != "NONE":
        return []
    moved = {"r": [], "l": []}
    keep = []
    for el in m.els:
        C = ak.to_bone(m, el.to_model(np.array(box_corners(el.lo, el.hi))))
        lo, hi = C.min(0), C.max(0)
        side = "l" if lo[0] > 0 else "r" if hi[0] < 0 else None
        near = min(abs(lo[0]), abs(hi[0]))
        # beside the chest (not on its front or back), level with the arm, and touching the arm's own space
        if side and near >= 4.3 and hi[1] > -1.0 and hi[1] <= 6.5 and (lo[1] + hi[1]) / 2 <= 4.5 and lo[2] < 2.4 and hi[2] > -2.4:
            moved[side].append(el)
        else:
            keep.append(el)
    out = []
    for side, els in moved.items():
        if not els:
            continue
        a = ak.ArmorModel("%s_arm_%s" % (m.id, side), "RIGHT_ARM" if side == "r" else "LEFT_ARM", (0, 0, 0))
        a.fit = None
        a.anchor = m.anchor - ARM_PIVOT[side]
        a.els = els
        a.row(m.item)
        out.append(a)
    m.els = keep
    return out


# ----------------------------------------------------------------------------- hanging cloth: cut into segments
def bone_y(m, el, pts):
    """Bone-space height (down) of points given in the element's local model coordinates."""
    pm = el.to_model(np.asarray(pts, float))
    return m.anchor[1] - (pm[..., 1] - 8.0)


def default_segments(m):
    if m.sway in ("NONE", "SIDE_LEFT", "SIDE_RIGHT"):
        return 1
    ys = [bone_y(m, el, corner) for el in m.els for corner in box_corners(el.lo, el.hi)]
    length = max(ys) - m.anchor[1]
    return int(max(1, min(3, round(length / 3.3))))


def box_corners(lo, hi):
    return [np.array([(lo, hi)[i][0], (lo, hi)[j][1], (lo, hi)[k][2]]) for i in (0, 1) for j in (0, 1) for k in (0, 1)]


SEGMENT_INSET = 0.06


def slim_piece(m, piece, d):
    """Draws a piece d px in toward the part's middle (x and z). A bent segment's sides would otherwise lie in
    the same planes as the sides of the segment above it and flicker where they overlap at the fold."""
    def pull(v, c):
        return v - d * np.clip((v - c) / 0.5, -1.0, 1.0)
    c = (8.0, None, 8.0)                 # the part's anchor in model space
    if piece.R is None:
        for a in (0, 2):
            piece.lo[a], piece.hi[a] = pull(piece.lo[a], c[a]), pull(piece.hi[a], c[a])
    else:
        mid = piece.to_model(((piece.lo + piece.hi) / 2)[None])[0]
        v = np.array([pull(mid[0], 8.0) - mid[0], 0.0, pull(mid[2], 8.0) - mid[2]])
        piece.lo, piece.hi = piece.lo + v, piece.hi + v          # the whole turned box moves: box and pivot
        piece.origin = np.asarray(piece.origin, float) + v


def split_segments(m, n):
    """Cut the part's boxes at n - 1 heights below its anchor. Sets el.seg and m.joints (bone space)."""
    for el in m.els:
        el.seg = 0
    m.joints = [m.anchor.copy()]
    if n <= 1:
        return
    y0 = m.anchor[1]
    y1 = max(bone_y(m, el, c) for el in m.els for c in box_corners(el.lo, el.hi))
    bounds = [y0 + (y1 - y0) * k / n for k in range(1, n)]
    cut_pts = [[] for _ in bounds]
    out = []
    for el in m.els:
        R = el.R if el.R is not None else np.eye(3)
        j = int(np.argmax(np.abs(R[1, :])))                  # local axis that runs most nearly up-down
        centre = (el.lo + el.hi) / 2

        def at(s, _c=centre, _j=j):
            c = _c.copy()
            c[_j] = s
            return c
        s0, s1 = el.lo[j], el.hi[j]
        ya, yb = float(bone_y(m, el, at(s0))), float(bone_y(m, el, at(s1)))
        cuts = []
        if abs(R[1, j]) >= 0.5 and abs(yb - ya) > 1e-6:
            for bi, b in enumerate(bounds):
                if min(ya, yb) + 0.3 < b < max(ya, yb) - 0.3:
                    s = s0 + (b - ya) / (yb - ya) * (s1 - s0)
                    cuts.append(s)
                    pm = el.to_model(at(s))
                    width = float(np.prod([el.hi[a] - el.lo[a] for a in range(3) if a != j]))
                    cut_pts[bi].append((ak.to_bone(m, pm[None])[0], width))
        edges = [s0] + sorted(cuts) + [s1]
        for a, b in zip(edges[:-1], edges[1:]):
            lo, hi = el.lo.copy(), el.hi.copy()
            lo[j], hi[j] = a, b
            piece = hk.El(lo, hi, el.mat, el.R, el.origin if el.R is not None else None, el.name)
            ym = float(bone_y(m, piece, (lo + hi) / 2))
            piece.seg = int(sum(1 for bd in bounds if ym > bd))
            out.append(piece)
    m.els = out
    for piece in out:
        if piece.seg:
            slim_piece(m, piece, SEGMENT_INSET * piece.seg)
    for bi, b in enumerate(bounds):
        if cut_pts[bi]:
            w = np.array([c[1] for c in cut_pts[bi]])
            z = float(np.sum(np.array([c[0][2] for c in cut_pts[bi]]) * w) / np.sum(w))
        else:
            z = float(m.joints[-1][2])
        m.joints.append(np.array([m.anchor[0], b, z]))


# ----------------------------------------------------------------------------- boxes (bone space)
class Box:
    """One cube: an axis-aligned box [lo, hi] turned by R about o, all in the bone space of `bone`."""

    def __init__(self, bone, part, seg, lo, hi, R=None, o=None, kind="part"):
        self.bone, self.part, self.seg, self.kind = bone, part, seg, kind
        lo, hi = np.asarray(lo, float), np.asarray(hi, float)
        self.lo, self.hi = np.minimum(lo, hi), np.maximum(lo, hi)
        self.R = None if R is None or np.allclose(R, np.eye(3), atol=1e-9) else np.asarray(R, float)
        self.o = np.zeros(3) if o is None else np.asarray(o, float)
        self.patch = {}       # face -> RGBA array in the face's own orientation
        self.uv = {}          # face -> (x, y, w, h) in the item texture

    def world(self, q):
        q = np.asarray(q, float)
        return q if self.R is None else (q - self.o) @ self.R.T + self.o

    def face_quad(self, f):
        """The four corners of face f (bone space): texel corners (0,0), (w,0), (w,h), (0,h)."""
        sel, ud, vd = CANON[f]
        size = self.hi - self.lo
        c = np.array([(self.lo, self.hi)[sel[a]][a] for a in range(3)])
        U = np.asarray(ud, float) * size
        V = np.asarray(vd, float) * size
        return self.world(np.array([c, c + U, c + U + V, c + V]))

    def normal(self, f):
        n = np.asarray(NORMAL[f], float)
        return n if self.R is None else self.R @ n


def part_boxes(m, img):
    """Boxes of a painted design part, with the texture patch of every face that is drawn."""
    out = []
    for el in m.els:
        lo = m.anchor + MIRROR @ (el.lo - 8.0)
        hi = m.anchor + MIRROR @ (el.hi - 8.0)
        R = None if el.R is None else MIRROR @ el.R @ MIRROR
        o = m.anchor + MIRROR @ (el.origin - 8.0)
        b = Box(m.bone, m.id, getattr(el, "seg", 0), lo, hi, R, o)
        for d, (x0, y0, w, h) in el.faces.items():
            p = img[y0:y0 + h, x0:x0 + w].copy()
            if d in ("up", "down"):
                p = p[::-1, ::-1].copy()       # heldkit paints these two faces turned half round
            b.patch[d] = p
        if b.patch:
            out.append(b)
    return out


def vanilla_polygons(lo, size, grow, tex, mirror):
    """ModelPart.Cube: [(4 corners, 4 texture points)], in Java model units (y down)."""
    x0, y0, z0 = (lo[i] - grow for i in range(3))
    x1, y1, z1 = (lo[i] + size[i] + grow for i in range(3))
    w, h, d = size
    if mirror:
        x0, x1 = x1, x0
    t0, t1, t2, t3 = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    l0, l1, l2, l3 = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    u0, v0 = tex
    u1, u2, u22, u3, u4 = u0 + d, u0 + d + w, u0 + d + w + w, u0 + d + w + d, u0 + d + w + d + w
    v1, v2 = v0 + d, v0 + d + h
    polys = [((l1, l0, t0, t1), (u1, v0, u2, v1)), ((t2, t3, l3, l2), (u2, v1, u22, v0)),
             ((t0, l0, l3, t3), (u0, v1, u1, v2)), ((t1, t0, t3, t2), (u1, v1, u2, v2)),
             ((l1, t1, t2, l2), (u2, v1, u3, v2)), ((l0, l1, l2, l3), (u3, v1, u4, v2))]
    out = []
    for verts, (ua, va, ub, vb) in polys:
        out.append((np.array(verts, float), np.array([(ub, va), (ua, va), (ua, vb), (ub, vb)], float)))
    return out


def shell_boxes(asset, slot, fit=None):
    """The painted equipment layer of a slot as boxes (faces with nothing painted on them are left out),
    worn as closely as the set's fit says."""
    out = []
    cache = {}
    for bone, lo, size, grow, which, tex, mirror in SHELL[slot]:
        path = os.path.join(EQUIP, "humanoid" if which == "main" else "humanoid_leggings", asset + ".png")
        if not os.path.exists(path):
            continue
        if path not in cache:
            cache[path] = np.asarray(Image.open(path).convert("RGBA"))
        src = cache[path]
        vlo = np.array(lo, float) - grow
        vhi = np.array(lo, float) + np.array(size, float) + grow
        blo = ak.fit_point(fit, bone, vlo, shell=True)
        bhi = ak.fit_point(fit, bone, vhi, shell=True)
        # a shell stops short of the neighbouring body parts (vanilla's reach a pixel into them)
        if bone == "HEAD":
            bhi[1] = min(bhi[1], 0.62 if grow <= 1.0 else 0.68)
        elif bone == "BODY":
            blo[1], bhi[1] = max(blo[1], -0.75), min(bhi[1], 12.75)
        elif bone.endswith("LEG"):
            blo[1] = max(blo[1], -0.75 if grow > 0.5 else -0.7)
        b = Box(bone, "shell", 0, blo, bhi, kind="shell")
        for P, UV in vanilla_polygons(lo, size, grow, tex, mirror):
            axis = int(np.argmin(np.ptp(P, 0)))
            high = P[0, axis] > (blo[axis] + bhi[axis]) / 2
            f = (("east", "west"), ("up", "down"), ("north", "south"))[axis][int(high)]
            w = int(round(abs(UV[0, 0] - UV[1, 0])))
            h = int(round(abs(UV[2, 1] - UV[1, 1])))
            q = Box(bone, "shell", 0, vlo, vhi).face_quad(f)      # sample where vanilla draws this face
            e1, e2 = P[1] - P[0], P[3] - P[0]
            ii, jj = np.meshgrid((np.arange(w) + 0.5) / w, (np.arange(h) + 0.5) / h)
            pts = q[0] + ii[..., None] * (q[1] - q[0]) + jj[..., None] * (q[3] - q[0])
            a = ((pts - P[0]) @ e1) / float(e1 @ e1)
            c = ((pts - P[0]) @ e2) / float(e2 @ e2)
            uv = UV[0] + a[..., None] * (UV[1] - UV[0]) + c[..., None] * (UV[3] - UV[0])
            px = np.clip(np.floor(uv[..., 0]).astype(int), 0, src.shape[1] - 1)
            py = np.clip(np.floor(uv[..., 1]).astype(int), 0, src.shape[0] - 1)
            patch = src[py, px]
            if patch[..., 3].max() == 0:
                continue
            b.patch[f] = patch.copy()
        if b.patch:
            out.append(b)
    return out


# ----------------------------------------------------------------------------- the item texture
def pack(boxes):
    """Places every face patch in one texture (1 px gutter). Returns (image, width, height)."""
    rects = [(b, f, b.patch[f].shape[1], b.patch[f].shape[0]) for b in boxes for f in FACES if f in b.patch]
    rects.sort(key=lambda r: (-r[3], -r[2]))
    best = None
    for W in (64, 128, 256, 512, 1024):
        x = y = shelf = 0
        place = []
        ok = True
        for b, f, w, h in rects:
            if w + 2 > W:
                ok = False
                break
            if x + w + 2 > W:
                x, y, shelf = 0, y + shelf, 0
            place.append((b, f, x + 1, y + 1, w, h))
            x += w + 2
            shelf = max(shelf, h + 2)
        if not ok:
            continue
        H = int(math.ceil((y + shelf) / 16.0) * 16)
        if H > 2 * W:
            continue
        if best is None or W * H < best[1] * best[2]:
            best = (place, W, H)
    if best is None:
        raise RuntimeError("item texture does not fit in 1024 x 2048")
    place, W, H = best
    img = np.zeros((H, W, 4), np.uint8)
    for b, f, x, y, w, h in place:
        p = b.patch[f]
        img[y:y + h, x:x + w] = p
        img[y - 1, x:x + w] = p[0]
        img[y + h, x:x + w] = p[-1]
        img[y - 1:y + h + 1, x - 1] = img[y - 1:y + h + 1, x]
        img[y - 1:y + h + 1, x + w] = img[y - 1:y + h + 1, x + w - 1]
        b.uv[f] = (x, y, w, h)
    return img, W, H


# ----------------------------------------------------------------------------- the file
def r4(v):
    v = round(float(v), 4)
    return int(v) if v == int(v) else v


def cube_json(b):
    P = np.asarray(PIVOT[b.bone], float)
    lo, hi = P + G @ b.lo, P + G @ b.hi
    lo, hi = np.minimum(lo, hi), np.maximum(lo, hi)
    c = {"origin": [r4(v) for v in lo], "size": [r4(v) for v in hi - lo]}
    if b.R is not None:
        x, y, z = hk.euler_zyx(G @ b.R @ G)
        c["pivot"] = [r4(v) for v in P + G @ b.o]
        c["rotation"] = [r4(-x), r4(y), r4(-z)]
    c["uv"] = {f: {"uv": [b.uv[f][0], b.uv[f][1]], "uv_size": [b.uv[f][2], b.uv[f][3]]} for f in FACES if f in b.uv}
    return c


def seg_name(part, seg):
    return part if seg == 0 else "%s_s%d" % (part, seg + 1)


def geo_json(item, slot, boxes, joints, W, H):
    """joints: part -> (bone, [pivot per segment, bone space])."""
    bones, seen = [], set()

    def root(bone):
        name = armor_bone(bone, slot)
        if name not in seen:
            if PARENT[bone] not in seen:
                bones.append({"name": PARENT[bone], "pivot": list(PIVOT[bone])})
                seen.add(PARENT[bone])
            bones.append({"name": name, "parent": PARENT[bone], "pivot": list(PIVOT[bone]), "cubes": []})
            seen.add(name)
        return next(b for b in bones if b["name"] == name)

    for b in boxes:
        if b.kind == "shell":
            root(b.bone)["cubes"].append(cube_json(b))
    for part, (bone, pivots) in joints.items():
        parent = root(bone)["name"]
        P = np.asarray(PIVOT[bone], float)
        for k, pv in enumerate(pivots):
            name = seg_name(part, k)
            cubes = [cube_json(b) for b in boxes if b.part == part and b.seg == k]
            bones.append({"name": name, "parent": parent, "pivot": [r4(v) for v in P + G @ pv], "cubes": cubes})
            parent = name
    for b in bones:
        if "cubes" in b and not b["cubes"]:
            del b["cubes"]
    return {
        "format_version": "1.12.0",
        "minecraft:geometry": [{
            "description": {"identifier": "geometry." + item, "texture_width": W, "texture_height": H,
                            "visible_bounds_width": 4, "visible_bounds_height": 3.5,
                            "visible_bounds_offset": [0, 1.25, 0]},
            "bones": bones,
        }],
    }


def dump(js):
    """One bone per block, one cube per line."""
    geo = js["minecraft:geometry"][0]
    lines = ['{', '  "format_version": %s,' % json.dumps(js["format_version"]), '  "minecraft:geometry": [{',
             '    "description": %s,' % json.dumps(geo["description"]), '    "bones": [']
    for i, b in enumerate(geo["bones"]):
        head = {k: v for k, v in b.items() if k != "cubes"}
        s = "      " + json.dumps(head)
        if "cubes" in b:
            s = s[:-1] + ', "cubes": [\n' + ",\n".join("        " + json.dumps(c) for c in b["cubes"]) + "\n      ]}"
        lines.append(s + ("," if i < len(geo["bones"]) - 1 else ""))
    lines += ['    ]', '  }]', '}']
    return "\n".join(lines) + "\n"


# ----------------------------------------------------------------------------- build one item
NUDGES = os.path.join(HERE, "nudges.json")
HANDMADE = os.path.join(HERE, "..", "..", "handmade.txt")


def handmade():
    """Items whose model was made by hand (Blockbench) and is listed in tools/handmade.txt: never written here."""
    out = set()
    if os.path.exists(HANDMADE):
        with open(HANDMADE, encoding="utf-8") as f:
            for ln in f:
                ln = ln.strip()
                if ln.endswith(".geo.json") and "/geckolib/models/armor/" in ln and not ln.startswith("#"):
                    out.add(os.path.basename(ln)[:-len(".geo.json")])
    return out


def nudges():
    """item -> [[bone, cube number, axis, side, amount], ...]: faces armor_check.py --fix found lying in the same
    plane as another face. Each is sunk by its amount (below zero: moved outward), so only one of the two is
    drawn on top."""
    if not os.path.exists(NUDGES):
        return {}
    with open(NUDGES, encoding="utf-8") as f:
        return json.load(f)


def nudge(js, todo):
    bones = {b["name"]: b for b in js["minecraft:geometry"][0]["bones"]}
    for bone, ci, axis, side, amount in todo:
        cubes = bones.get(bone, {}).get("cubes", [])
        if ci >= len(cubes) or cubes[ci]["size"][axis] - amount < 0.1:
            continue
        c = cubes[ci]
        c["size"][axis] = r4(c["size"][axis] - amount)
        if side < 0:
            c["origin"][axis] = r4(c["origin"][axis] + amount)


def build_item(item):
    if item in handmade():
        return item, 0, 0, 0, []
    asset, slot = ITEMS[item]
    rows, _ = read_table()
    by_model = {r["model"]: r for r in rows}
    boxes = shell_boxes(asset, slot, fit_of(ITEM_SET[item]))
    joints = {}
    notes = []
    for m in designs().get(item, []):
        r = by_model.get(m.id)
        if r is not None:
            if r["bone"] != m.bone or np.abs(r["anchor"] - m.anchor).max() > 1e-3:
                notes.append("%s: table says %s %s, design is built for %s %s" % (m.id, r["bone"], r["anchor"],
                                                                                 m.bone, m.anchor))
            m.sway = r["sway"]
        else:
            notes.append("%s: no row in ArmorParts.java" % m.id)
        n = r["segments"] if r is not None and r["segments"] else default_segments(m)
        split_segments(m, n)
        m.layout()
        img = m.paint()
        boxes += part_boxes(m, img)
        joints[m.id] = (m.bone, m.joints)
    if not boxes:
        return item, 0, 0, 0, notes + ["nothing to draw"]
    img, W, H = pack(boxes)
    os.makedirs(GEO_DIR, exist_ok=True)
    os.makedirs(TEX_DIR, exist_ok=True)
    Image.fromarray(img, "RGBA").save(os.path.join(TEX_DIR, item + ".png"))
    with open(os.path.join(GEO_DIR, item + ".geo.json"), "w", newline="\n") as f:
        js = geo_json(item, slot, boxes, joints, W, H)
        nudge(js, nudges().get(item, []))
        f.write(dump(js))
    return item, len(boxes), W, H, notes


def kept_rows():
    """item -> the row lines ArmorParts.java has for it now, exactly as written."""
    out = {}
    with open(PARTS_JAVA, encoding="utf-8") as f:
        for ln in f.read().split("\n"):
            m = ROW.search(ln)
            if m:
                out.setdefault(m.group(1), []).append(ln)
    return out


def java_rows():
    """The ArmorParts.java rows the designs expect, keeping what the table has tuned. The rows of a hand-made
    item (tools/handmade.txt) are not derived from a design: its Blockbench script decides its bones, so its
    rows are kept as they stand in the file."""
    rows, _ = read_table()
    by_model = {r["model"]: r for r in rows}
    made, kept = handmade(), kept_rows()
    lines = []
    last = None
    for s in SETS:
        for item, _ in SETS[s][1]:
            if item in made:
                if kept.get(item) and s != last:
                    lines.append("        // ---- " + s)
                    last = s
                lines += kept.get(item, [])
                continue
            for m in designs().get(item, []):
                r = by_model.get(m.id, dict(sway=m.sway, gain=m.gain, cape=m.cape, slim=m.slim, segments=None))
                m.sway = r["sway"]
                n = r["segments"] or default_segments(m)
                if s != last:
                    lines.append("        // ---- " + s)
                    last = s
                a = ["%gf" % (0.0 if abs(v) < 1e-9 else round(float(v), 4)) for v in m.anchor]
                lines.append('        row(%-22s %-32s Bone.%-10s %-7s %-7s %-7s Sway.%-12s %-6s %-6s %-6s %d);' % (
                    '"%s",' % item, '"%s",' % m.id, m.bone + ",", a[0] + ",", a[1] + ",", a[2] + ",",
                    r["sway"] + ",", "%gf," % r["gain"], "%gf," % r["cape"], "0f,", n))    # armour does not move on slim arms
    return "\n".join(lines)


def write_rows():
    """Rewrites the rows of ArmorParts.java from the designs (anchors move with the fit); what the table
    has tuned (sway, gain, cape, slim shift, segments) is kept."""
    new = java_rows().split("\n")
    with open(PARTS_JAVA, encoding="utf-8") as f:
        lines = f.read().split("\n")
    idx = [i for i, ln in enumerate(lines) if ROW.search(ln) or ln.startswith("        // ---- ")]
    lines[idx[0]:idx[-1] + 1] = new
    with open(PARTS_JAVA, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(lines))
    return len(new)


def main(argv):
    if "--rows" in argv:
        print(java_rows())
        return True
    if "--write-rows" in argv:
        print("ArmorParts.java: %d lines of rows written" % write_rows())
        return True
    items = [a for a in argv if not a.startswith("--")] or list(ITEMS)
    ok = True
    if "--preview-only" not in argv:
        with ProcessPoolExecutor() as ex:
            for item, n, W, H, notes in ex.map(build_item, items):
                print("%-24s %4d cubes  %4d x %-4d %s" % (item, n, W, H, "OK" if not notes else "NOTES"))
                for t in notes:
                    print("     ", t)
                ok &= not notes
    if "--preview-only" not in argv and "--plain" not in argv:
        import hd_armor  # noqa: E402  (the high-detail pass over what was just written; --plain leaves it out)
        hd_armor.main([i for i in items if i not in handmade()])
    import geo_view  # noqa: E402  (reads the written files back)
    print("preview:", geo_view.preview(list(OUTFITS), PREVIEW))
    return ok


if __name__ == "__main__":
    sys.exit(0 if main(sys.argv[1:]) else 1)
