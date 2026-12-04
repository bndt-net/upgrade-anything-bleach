"""armorkit: building blocks for the 3D armour part models (generate_armor.py / armor_designs.py).

Every part is designed in BONE coordinates, the space of the player-model part it is attached to
(HumanoidModel units, one unit = one player pixel):
    x  toward the wearer's LEFT        (body is x -4..4, z -2..2, y 0..12; head y -8..0)
    y  DOWN                            (arms pivot at the shoulder, y -2..10; legs pivot at the hip, y 0..12)
    z  toward the wearer's BACK        (the front is -z)
A part declares its bone and its ANCHOR (pivot) in that bone's space. ArmorGeometryLayer translates to
the anchor, applies the part's sway pitch there, then the CharmLayer flip, so the model centre
(8, 8, 8) sits on the anchor and   model = 8 + M (bone - anchor),  M = diag(-1, -1, 1).
This module does that conversion; designs never think in model space. Element extents must stay
within [-16, 32] model units, i.e. within 24 px of the anchor on every axis.

Tools (all bone space)
  BF(R, t) / bf(t, rx, ry, rz)   rigid frames (R = Ry Rz Rx: tilt, then twist, then turn around the body)
  m.bb(lo, hi, mat, f)           one cuboid
  m.strip(a, b, width, t, mat)   a cloth strip / plank from point a to point b, its face turned to `out`
  m.loft(top, bot, t, mat)       a skirt / tube / panel between two poly-lines of matching length;
                                 pleat > 0 pushes every other strip outward (box pleats)
  ring(...)                      points on a rounded rectangle at height y (angles: 0 = +x (left),
                                 90 = back, -90 = front)
  m.rod(a, b, t, mat)            square bar (cords, horns, spikes) from a to b
  m.horn(...)                    tapering curved horn made of shrinking segments
Painting: bone-space patterns  bpat(fn(X, Y, Z, n) -> (tone delta, alt index))  (heldkit Mat.pattern).
"""
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ITEMS = os.path.join(os.path.dirname(HERE), "items")
sys.path.insert(0, ITEMS)

import heldkit as hk  # noqa: E402
from heldkit import Mat, ramp  # noqa: E402,F401

MODEL_DIR = os.path.join(hk.ASSETS, "models", "item", "armor")
TEX_DIR = os.path.join(hk.ASSETS, "textures", "item", "armor")
MIRROR = np.diag([-1.0, -1.0, 1.0])
DENSITY = 2.0          # texels per player pixel (the skin is 1; 2 keeps folds and trims crisp)


def Rx(a):
    return hk.Rx(a)


def Ry(a):
    return hk.Ry(a)


def Rz(a):
    return hk.Rz(a)


class BF:
    """Rigid placement in bone space: p = R @ q + t."""

    def __init__(self, R=None, t=(0, 0, 0)):
        self.R = np.eye(3) if R is None else np.asarray(R, float)
        self.t = np.asarray(t, float)

    def __matmul__(self, o):
        return BF(self.R @ o.R, self.R @ o.t + self.t)

    def p(self, q):
        return self.R @ np.asarray(q, float) + self.t


def bf(t=(0, 0, 0), rx=0.0, ry=0.0, rz=0.0):
    """Frame at t. rx > 0 swings the lower end BACK (+z); rz > 0 swings the lower end toward -x
    (the wearer's right); ry turns around the vertical axis (+x toward -z)."""
    return BF(Ry(ry) @ Rz(rz) @ Rx(rx), t)


ID = BF()


def vnorm(v):
    return hk.vnorm(v)


def basis(y, side):
    """Rotation with columns (x, y, z): y along `y`, x as close to `side` as possible."""
    y = vnorm(y)
    s = np.asarray(side, float)
    s = s - np.dot(s, y) * y
    if np.linalg.norm(s) < 1e-6:
        s = np.array([1.0, 0, 0]) if abs(y[0]) < 0.9 else np.array([0, 0, 1.0])
        s = s - np.dot(s, y) * y
    x = vnorm(s)
    z = np.cross(x, y)
    return np.stack([x, y, z], 1)


def ring(y, hx, hz, a0=0.0, a1=360.0, n=16, cx=0.0, cz=0.0, p=3.0, closed=None):
    """Points on a rounded rectangle (superellipse exponent p) at height y.
    Angles in degrees: 0 = +x (left), 90 = +z (back), -90 / 270 = front."""
    full = abs(a1 - a0) >= 359.999
    k = n if full else n + 1
    out = []
    for i in range(k):
        a = math.radians(a0 + (a1 - a0) * i / n)
        c, s = math.cos(a), math.sin(a)
        x = cx + hx * math.copysign(abs(c) ** (2.0 / p), c)
        z = cz + hz * math.copysign(abs(s) ** (2.0 / p), s)
        out.append(np.array([x, y, z]))
    if full:
        out.append(out[0])
    return out


def line(a, b, n):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return [a + (b - a) * i / n for i in range(n + 1)]


# ----------------------------------------------------------------------------- how closely a set is worn
# The designs below were drawn round vanilla's armour shell, which stands 1 px off the body (0.5 for the
# leggings' waist, 0.4 / 0.9 on the legs). A GeckoLib armour model carries its own shell, so a set can be
# worn closer. FITS says how: per body part, [(old distance from the skin, new distance)], straight lines
# between and a plain shift beyond the last pair. Everything a design places goes through fit_point(), the
# painted shell too (geo_armor.py), so parts keep sitting on the shell they were drawn against. A list of
# three lists gives x, y and z their own.
#   cloth  hugs the body: chest 0.62, sleeves 0.46, waist 0.36, legs 0.31, boots 0.56, hood 0.75. All stay
#          outside the skin's own overlay layer (0.25, the head's 0.5), and no two layers share a distance.
#   plate  keeps vanilla's bulk; only the arms and the chest's sides come in, so the arm and chest shells
#          are no longer in one plane and reach less far into each other.
FITS = {
    "cloth": {"HEAD": [(1.0, 0.75), (1.5, 1.15)], "BODY": [(0.5, 0.36), (1.0, 0.62)],
              "ARM": [(1.0, 0.46)], "LEG": [(0.4, 0.31), (0.9, 0.56)]},
    "plate": {"HEAD": [], "BODY": [[(1.0, 0.75)], [], []], "ARM": [(1.0, 0.9)], "LEG": []},
}
SKIN = {"HEAD": ((-4, -8, -4), (4, 0, 4)), "BODY": ((-4, 0, -2), (4, 12, 2)),
        "RIGHT_ARM": ((-3, -2, -2), (1, 10, 2)), "LEFT_ARM": ((-1, -2, -2), (3, 10, 2)),
        "RIGHT_LEG": ((-2, 0, -2), (2, 12, 2)), "LEFT_LEG": ((-2, 0, -2), (2, 12, 2))}
# A limb's inner side faces the body or the other leg: (sign of x, furthest x a shell may reach, a part).
# Past it armour would be cut by the neighbouring body part whenever the limb moves.
INNER = {"RIGHT_ARM": (1.0, 1.6, 1.6), "LEFT_ARM": (-1.0, 1.6, 1.6), "RIGHT_LEG": (1.0, 2.5, 2.44),
         "LEFT_LEG": (-1.0, 2.5, 2.44)}
# The two legs' armour overlaps down the middle. Set the left leg's a hair lower and deeper so the two
# never lie in one plane (which flickers).
LEFT_LEG_OFFSET = 0.06
FIT = None          # the fit of the set being built; None = as designed (vanilla shell)


def _fit_kind(bone):
    return "ARM" if bone.endswith("ARM") else "LEG" if bone.endswith("LEG") else bone


def _stretch(d, pairs):
    """Distances from the skin d (array) -> their new distances (pairs = [(old, new)], rising)."""
    xs = [0.0] + [o for o, _ in pairs]
    ys = [0.0] + [n for _, n in pairs]
    xs.append(xs[-1] + 1000.0)
    ys.append(ys[-1] + 1000.0)
    return np.interp(d, xs, ys)


def fit_points(fit, bone, P, shell=False, back=False):
    """Design points (N, 3; bone space) where the fit puts them. back=True undoes it (for patterns, which
    are written in design coordinates)."""
    P = np.array(P, float)
    if fit is None:
        return P
    spec = FITS[fit][_fit_kind(bone)]
    lo, hi = SKIN[bone]
    left_leg = bone == "LEFT_LEG"
    if back and left_leg:
        P[:, 1] -= LEFT_LEG_OFFSET
        P[:, 2] -= LEFT_LEG_OFFSET * np.clip(P[:, 2] / (1.0 + LEFT_LEG_OFFSET), -1, 1)
    for a in range(3):
        pairs = spec[a] if spec and isinstance(spec[0], list) else spec
        if back:
            pairs = [(n, o) for o, n in pairs]
        v = P[:, a]
        P[:, a] = np.where(v > hi[a], hi[a] + _stretch(v - hi[a], pairs),
                           np.where(v < lo[a], lo[a] - _stretch(lo[a] - v, pairs), v))
    if back:
        return P
    if bone in INNER:
        s, shell_max, part_max = INNER[bone]
        lim = shell_max if shell else part_max
        P[:, 0] = np.where(s * P[:, 0] > lim, s * lim, P[:, 0])
    if left_leg:
        P[:, 1] += LEFT_LEG_OFFSET
        P[:, 2] += LEFT_LEG_OFFSET * np.clip(P[:, 2], -1, 1)
    return P


def fit_point(fit, bone, p, shell=False, back=False):
    return fit_points(fit, bone, np.asarray(p, float)[None], shell, back)[0]


def inner_room(bone, p, need):
    """Pulls a point of a limb part in from the limb's inner side so `need` px of cloth still fit."""
    if bone in INNER:
        s, _, part_max = INNER[bone]
        if s * p[0] > part_max - need:
            p = p.copy()
            p[0] = s * (part_max - need)
    return p


# ----------------------------------------------------------------------------- the model
class ArmorModel(hk.HeldModel):
    def __init__(self, name, bone, anchor):
        super().__init__(name, 64)
        self.bone = bone
        self.fit = FIT
        self.anchor = self.fp(anchor)
        # the ArmorParts.java row this part needs (printed by generate_armor.py --rows)
        self.item = None
        self.sway, self.gain, self.cape = "NONE", 0.0, 0.0
        self.slim = {"RIGHT_ARM": 0.5, "LEFT_ARM": -0.5}.get(bone, 0.0)

    def row(self, item, sway="NONE", gain=0.0, cape=0.0):
        self.item, self.sway, self.gain, self.cape = item, sway, gain, cape
        return self
        # baked light from above, in front and a little from the wearer's right (model space)
        self.light_dir = hk.vnorm((0.3, 0.85, -0.45))

    def fp(self, p):
        """A design point, where this model's fit puts it."""
        return fit_point(self.fit, self.bone, p)

    # ---- geometry (bone space). The public builders take DESIGN coordinates and fit them; the _raw ones
    # take fitted coordinates.
    def bb(self, lo, hi, mat, f=None, name=""):
        if f is None or f is ID:
            return self._bb(self.fp(lo), self.fp(hi), mat, None, name)
        return self._bb(lo, hi, mat, BF(f.R, self.fp(f.t)), name)       # a turned box keeps its size

    def _bb(self, lo, hi, mat, f=None, name=""):
        f = f or ID
        lo, hi = np.asarray(lo, float), np.asarray(hi, float)
        lm, hm = MIRROR @ lo, MIRROR @ hi
        Rm = MIRROR @ f.R @ MIRROR
        tm = 8.0 + MIRROR @ (f.t - self.anchor)
        return self.box(np.minimum(lm, hm), np.maximum(lm, hm), mat, hk.Frame(Rm, tm), name)

    def strip(self, a, b, width, t, mat, out=None, side=None, off=0.0, ext=0.0, name="strip", depth_in=None):
        """A board of `width` x `t` from a to b. Its thickness axis points along `out` (outward);
        the cloth lies from the a-b line outward by t (or centred on it if depth_in is given)."""
        return self._strip(self.fp(a), self.fp(b), width, t, mat, out, side, off, ext, name, depth_in)

    def _strip(self, a, b, width, t, mat, out=None, side=None, off=0.0, ext=0.0, name="strip", depth_in=None):
        a, b = np.asarray(a, float), np.asarray(b, float)
        d = b - a
        L = float(np.linalg.norm(d))
        if L < 1e-6:
            return None
        out = np.asarray(out if out is not None else (0, 0, -1), float)
        if side is None:
            side = np.cross(d, out)
        R = basis(d, side)
        if np.dot(R[:, 2], out) < 0:
            R = basis(d, -np.asarray(side, float))
        z0 = off if depth_in is None else off - depth_in
        z1 = off + t if depth_in is None else off - depth_in + t
        return self._bb((-width / 2, -ext, z0), (width / 2, L + ext, z1), mat, BF(R, a), name)

    def loft(self, top, bot, t, mat, pleat=0.0, pleat_mat=None, overlap=0.15, centre=None, name="loft",
             skip=(), outward=None):
        """Strips between matching poly-lines top[i] -> bot[i]. Strip k spans points k..k+1.
        Outward = away from `centre` (default: the centroid of top), horizontally."""
        need = t + pleat
        top = [inner_room(self.bone, self.fp(p), need) for p in top]
        bot = [inner_room(self.bone, self.fp(p), need) for p in bot]
        if centre is None:
            centre = np.mean(top, 0)
        else:
            centre = self.fp(centre)
        els = []
        for k in range(len(top) - 1):
            if k in skip:
                continue
            ta, tb, ba, bb_ = top[k], top[k + 1], bot[k], bot[k + 1]
            a = (ta + tb) / 2
            b = (ba + bb_) / 2
            side = (tb - ta) + (bb_ - ba)
            w = max(np.linalg.norm(tb - ta), np.linalg.norm(bb_ - ba)) + overlap
            o = a - np.asarray(centre, float)
            o[1] = 0
            if outward is not None:
                o = np.asarray(outward(k, a), float)
            if np.linalg.norm(o) < 1e-6:
                o = np.array([0, 0, -1.0])
            push = pleat if (pleat and k % 2 == 1) else 0.0
            m = (pleat_mat or mat) if push else mat
            els.append(self._strip(a, b, w, t, m, out=o, side=side, off=push, name=name))
        return els

    def rod(self, a, b, t, mat, tz=None, side=(1, 0, 0), ext=0.0, name="rod"):
        a, b = self.fp(a), self.fp(b)
        d = b - a
        L = float(np.linalg.norm(d))
        if L < 1e-6:
            return None
        R = basis(d, side)
        hz = (tz if tz is not None else t) / 2
        return self._bb((-t / 2, -ext, -hz), (t / 2, L + ext, hz), mat, BF(R, a), name)

    def horn(self, base, dirs, seg, t0, t1, mat, side=(1, 0, 0), name="horn"):
        """A tapering horn: segments along successive directions, thickness t0 -> t1."""
        p = np.asarray(base, float)
        n = len(dirs)
        for i, d in enumerate(dirs):
            t = t0 + (t1 - t0) * i / max(1, n - 1)
            q = p + vnorm(d) * seg
            self.rod(p, q, t, mat, side=side, ext=t * 0.3, name=name)
            p = q
        return p

    # ---- texture layout: fixed density, smallest texture that fits
    def layout(self):
        self._cull()
        for T in (32, 64, 128, 256, 512):
            self.T = T
            place = self._pack(DENSITY)
            if place is not None:
                break
        else:
            self.T = 512
            for D in [x / 8 for x in range(15, 3, -1)]:
                place = self._pack(D)
                if place is not None:
                    break
            else:
                raise RuntimeError("texture atlas too small for " + self.id)
        self.density = DENSITY
        for el in self.els:
            el.faces = {}
        for (ei, d), r in place.items():
            self.els[ei].faces[d] = r
        return self.density

    def build(self):
        self.layout()
        img = self.paint()
        js = self.to_json()
        js["textures"] = {"tex": "bleachmod:item/armor/" + self.id, "particle": "bleachmod:item/armor/" + self.id}
        js["display"] = {}
        return js, img

    def write(self):
        js, img = self.build()
        os.makedirs(TEX_DIR, exist_ok=True)
        os.makedirs(MODEL_DIR, exist_ok=True)
        Image.fromarray(img, "RGBA").save(os.path.join(TEX_DIR, self.id + ".png"))
        with open(os.path.join(MODEL_DIR, self.id + ".json"), "w", newline="\n") as f:
            f.write(hk.compact_json(js))
        return len(self.els), self.T


# ----------------------------------------------------------------------------- painting in bone space
def to_bone(m, P):
    """Model points (N, 3) -> bone coordinates of model m."""
    return (P - 8.0) @ MIRROR.T + m.anchor


def bpat(model, fn):
    """Mat pattern from fn(X, Y, Z, n_bone) -> (tone delta or None, alt array or None), bone space."""
    def f(P, n, el, d):
        B = to_bone(model, P)
        if model.fit is not None:
            B = fit_points(model.fit, model.bone, B, back=True)
        return fn(B[:, 0], B[:, 1], B[:, 2], MIRROR @ n)
    return f


def local_pat(fn):
    """Pattern in the element's own local box coordinates (fractions s along x, t along y of the box):
    fn(s, t, el) -> (tone delta, alt)."""
    def f(P, n, el, d):
        q = el.to_local(P)
        size = np.maximum(el.hi - el.lo, 1e-6)
        r = (q - el.lo) / size
        return fn(r[:, 0], r[:, 1], r[:, 2], el)
    return f
