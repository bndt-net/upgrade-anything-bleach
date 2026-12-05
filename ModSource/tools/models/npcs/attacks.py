"""Attack animations of the human-shaped fighters (Design/MobAttacks.md sections 1-4).

Every fighter gets attack.strike (its regular attack), attack.cast (the charge pose of its shot, then the release
kick), attack.special (first signature, or a regular mob's unique attack) and, for the true bosses,
attack.special2 (second signature). Jidanbo's slam is attack.slam and attack.special (the same move).

Timing is the contract with the server code (section 1). Hit = the pose of impact.
    Quick    hit 0.4 s, length 0.8 s          Heavy    hit 0.8 s, length 1.4 s
    Channel  hit 1.2 s, length 2.0 s          Motion   travelling pose by 0.25 s, held to 1.0 s (hold last frame)
attack.cast is a Channel clip: the charge pose is reached by 0.3 s and held, the shot leaves at 1.2 s.

Used two ways:
  * generate_npcs.py calls attacks.apply(m, anims) so a full regeneration writes these clips;
  * python ModSource/tools/models/npcs/patch_attacks.py [ids] writes only these clips into the existing animation
    files (every other clip in the file is kept as it is).

Sign conventions (file space, degrees; see anims.py): rx < 0 swings a hanging limb forward/up, rx > 0 leans the
torso/head forward; with an arm held forward, ry > 0 swings it out to the mob's right, ry < 0 across to its left;
rz > 0 raises the RIGHT arm sideways, rz < 0 the LEFT. Root position -z is forward.

Props that live on the body but must be in the hand for an attack (Hitsugaya's Hyorinmaru on his back, Cirucci's
coiled Golondrina at her hip) are carried by forward kinematics: every frame the bone's rotation and position are
solved so that it sits in the right hand (carry()).
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = os.path.dirname(HERE)
for _p in (MODELS, HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import geo  # noqa: E402
from anims import ROT, POS, SCL  # noqa: E402
from anims2 import track, put, clip  # noqa: E402
from humanoid import finish  # noqa: E402

Z = (0, 0, 0)
QUICK, HEAVY, CHANNEL, MOTION = "Quick", "Heavy", "Channel", "Motion"
LENGTH = {QUICK: 0.8, HEAVY: 1.4, CHANNEL: 2.0, MOTION: 1.0}
HIT = {QUICK: 0.4, HEAVY: 0.8, CHANNEL: 1.2, MOTION: 0.25}
POCKET_L = (10, 0, -3)          # a hand left in the pocket
POCKET_R = (10, 0, 3)

ROSTER = ["soul_reaper", "jidanbo", "arrancar",
          "captain_soi_fon", "captain_byakuya", "captain_hitsugaya", "captain_kenpachi", "captain_yamamoto",
          "espada_grimmjow", "espada_grimmjow_released", "espada_nnoitra", "espada_nnoitra_released",
          "espada_ulquiorra", "espada_ulquiorra_released", "espada_ulquiorra_segunda",
          "espada_starrk", "espada_starrk_released",
          "privaron_dordoni", "privaron_dordoni_released", "privaron_cirucci", "privaron_cirucci_released",
          "privaron_gantenbainne", "privaron_gantenbainne_released"]


# ============================================================================ key helpers per timing class
def q(a, h, f=None, a2=None):
    """Quick: wind-up at 0.22 (optionally a2 at 0.1), hit at 0.4, follow-through 0.52, rest at 0.8."""
    k = [(0, Z)]
    if a2 is not None:
        k.append((0.1, a2, "out"))
    k += [(0.22, a, "out"), (0.4, h, "in"), (0.52, f if f is not None else h, "out"), (0.8, Z, "io")]
    return k


def hv(a, h, f=None, a1=None):
    """Heavy: wind-up builds to 0.6 (a1 at 0.3 if given), hit 0.8, follow-through 0.95, settle to rest at 1.4."""
    k = [(0, Z)]
    if a1 is not None:
        k.append((0.3, a1, "io"))
    k += [(0.6, a, "out" if a1 is None else "io"), (0.8, h, "in"), (0.95, f if f is not None else h, "out"),
          (1.1, f if f is not None else h), (1.4, Z, "io")]
    return k


def ch(g, h, f=None, b=None):
    """Channel: gather pose by 0.35, built up to 1.05 (b), hit 1.2, follow-through 1.45, rest at 2.0."""
    return [(0, Z), (0.35, g, "out"), (1.05, b if b is not None else g, "io"), (1.2, h, "in"),
            (1.45, f if f is not None else h, "out"), (1.65, f if f is not None else h), (2.0, Z, "io")]


def mo(a, tr_, mid=None):
    """Motion: crouch/wind-up at 0.12, travelling pose at 0.25, held to 1.0 (the clip holds its last frame)."""
    k = [(0, Z), (0.12, a, "out"), (0.25, tr_, "in")]
    if mid is not None:
        k.append((0.62, mid, "io"))
    k.append((1.0, tr_, "io"))
    return k


def const(v, L):
    return [(0, v), (L, v)]


def ramp(t, t0, t1):
    if t1 <= t0:
        return 1.0 if t >= t1 else 0.0
    u = min(1.0, max(0.0, (t - t0) / (t1 - t0)))
    return u * u * (3 - 2 * u)


def env(t, L, cls, rise=0.12, fall=0.25):
    """0 at rest, 1 in the move: rises over the first `rise` s, falls over the last `fall` s (not for Motion)."""
    k = ramp(t, 0.0, rise)
    if cls != MOTION:
        k *= 1.0 - ramp(t, L - fall, L)
    return k


def wings(d, t, L, cls, open_=0.0, lift=0.0, outer=0.0):
    """Extra wing spread on top of the secondary motion: open_ > 0 unfolds, lift > 0 raises, outer opens the tips."""
    k = env(t, L, cls)
    for side, sg in (("left", 1), ("right", -1)):
        put(d, "wing_" + side, rot=(0, sg * open_ * k, -sg * lift * k))
        put(d, "wing_%s_outer" % side, rot=(0, sg * outer * k, -sg * outer * 0.5 * k))


# ============================================================================ forward kinematics (props carried)
def _rot_file(r):
    d = math.pi / 180
    cx, sx = math.cos(-r[0] * d), math.sin(-r[0] * d)
    cy, sy = math.cos(r[1] * d), math.sin(r[1] * d)
    cz, sz = math.cos(-r[2] * d), math.sin(-r[2] * d)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Rz @ Ry @ Rx


def _euler_file(R):
    """Inverse of _rot_file: R = Rz(-c) Ry(b) Rx(-a) -> (a, b, c) in degrees."""
    b = math.asin(max(-1.0, min(1.0, -R[2, 0])))
    A = math.atan2(R[2, 1], R[2, 2])
    C = math.atan2(R[1, 0], R[0, 0])
    return (-math.degrees(A), math.degrees(b), -math.degrees(C))


def _M(R=None, t=None):
    m = np.eye(4)
    if R is not None:
        m[:3, :3] = R
    if t is not None:
        m[:3, 3] = t
    return m


class Rig:
    """Bone pivots/rotations of a written .geo.json, for posing in model space (same maths as preview.py)."""

    def __init__(self, geo_json):
        self.bones = {b["name"]: b for b in geo_json["minecraft:geometry"][0]["bones"]}

    def world(self, name, pose, cache=None):
        cache = {} if cache is None else cache
        if name in cache:
            return cache[name]
        b = self.bones[name]
        parent = self.world(b["parent"], pose, cache) if b.get("parent") else np.eye(4)
        piv = np.array(b.get("pivot", [0, 0, 0]), dtype=float)
        rot = np.array(b.get("rotation", [0, 0, 0]), dtype=float)
        p = pose.get(name, {})
        rot = rot + np.array(p.get(ROT, [0, 0, 0]), dtype=float)
        pos = np.array(p.get(POS, [0, 0, 0]), dtype=float)
        m = parent @ _M(t=pos) @ _M(t=piv) @ _M(_rot_file(rot)) @ _M(t=-piv)
        cache[name] = m
        return m

    def solve(self, name, target, pose):
        """Animation rotation and position for bone `name` so that its world matrix equals `target`."""
        b = self.bones[name]
        P = self.world(b["parent"], pose) if b.get("parent") else np.eye(4)
        N = np.linalg.inv(P) @ target
        R = N[:3, :3]
        piv = np.array(b.get("pivot", [0, 0, 0]), dtype=float)
        pos = N[:3, 3] - piv + R @ piv
        e = _euler_file(R)
        base = b.get("rotation", [0, 0, 0])
        return [e[i] - base[i] for i in range(3)], [float(x) for x in pos]


def carry(rig, bone, holder, rel, L, cls, wrist_key=None):
    """Wrap a pose function: bone follows holder as world(holder) @ rel, blended in over the first 0.12 s and out
    over the last 0.2 s (not for Motion clips, which hold their last frame). rel is a matrix, or a function of the
    wrist angle (degrees) that the clip keys on the pseudo-bone `wrist_key` (removed from the pose)."""
    def wrap(fn):
        def g(t):
            d = fn(t)
            w = d.pop(wrist_key, {}).get(ROT, [0, 0, 0])[0] if wrist_key else 0.0
            k = env(t, L, cls, rise=0.12, fall=0.2)
            if k <= 0:
                return d
            pose = {b: dict(v) for b, v in d.items()}
            pose.pop(bone, None)
            target = rig.world(holder, pose) @ (rel(w) if callable(rel) else rel)
            r, p = rig.solve(bone, target, pose)
            put(d, bone, rot=[x * k for x in r], pos=[x * k for x in p])
            return d
        return g
    return wrap


def rest_rel(rig, bone, holder):
    """The bone kept where it is relative to the holder in the rest pose."""
    return np.linalg.inv(rig.world(holder, {})) @ rig.world(bone, {})


# ============================================================================ spec -> pose function
def spec_fn(spec, extra=None):
    """spec: {bone: keys} rotations, {'bone@pos': keys} positions. extra(d, t) adds anything else."""
    tracks = []
    for key, keys in spec.items():
        if key.endswith("@pos"):
            tracks.append((key[:-4], POS, track(keys)))
        else:
            tracks.append((key, ROT, track(keys)))

    def fn(t):
        d = {}
        for b, c, tr_ in tracks:
            v = tr_(t)
            if c == ROT:
                put(d, b, rot=v)
            else:
                put(d, b, pos=v)
        if extra:
            extra(d, t)
        return d
    return fn


class Move:
    def __init__(self, name, cls, spec, extra=None, title=""):
        self.name, self.cls, self.spec, self.extra, self.title = name, cls, spec, extra, title

    @property
    def length(self):
        return LENGTH[self.cls]

    @property
    def hit(self):
        return HIT[self.cls]


def lunge(k=1.0, fwd=1.5, low=0.8, lead="left"):
    """Leg and root offsets of a forward lunge (lead leg forward)."""
    a, b = (-24 * k, 18 * k) if lead == "left" else (18 * k, -24 * k)
    return {"left_leg": (a, 0, 0), "right_leg": (b, 0, 0), "root@pos": (0, -low * k, -fwd * k)}


def merge(*dicts):
    out = {}
    for d in dicts:
        out.update(d)
    return out


def legs_q(a, h, f=None):
    """Quick keys for the lunge dicts a/h(/f): {bone: keys}."""
    out = {}
    for b in set(a) | set(h):
        out[b] = q(a.get(b, Z), h.get(b, Z), (f or h).get(b, Z))
    return out


def legs_h(a, h, f=None):
    out = {}
    for b in set(a) | set(h):
        out[b] = hv(a.get(b, Z), h.get(b, Z), (f or h).get(b, Z))
    return out


def legs_c(g, h, f=None, b_=None):
    out = {}
    for b in set(g) | set(h):
        out[b] = ch(g.get(b, Z), h.get(b, Z), (f or h).get(b, Z), (b_ or g).get(b, Z))
    return out


def legs_m(a, tr_):
    out = {}
    for b in set(a) | set(tr_):
        out[b] = mo(a.get(b, Z), tr_.get(b, Z))
    return out


def stance(L, **kw):
    """Constant offsets (e.g. a pocketed hand) as keys over the whole clip, with a short blend in and out."""
    out = {}
    for b, v in kw.items():
        out[b.replace("__", "@")] = [(0, Z), (0.1, v), (L - 0.15, v), (L, Z)]
    return out


def stance_hold(**kw):
    """Constant offsets for a Motion clip (held to the end)."""
    return {b.replace("__", "@"): [(0, Z), (0.12, v), (1.0, v)] for b, v in kw.items()}


def tremble(bone, amp, t0, t1, hz=14.0, axis=0):
    """Small fast shake between t0 and t1 (a charge straining)."""
    def ex(d, t):
        if t0 < t < t1:
            k = math.sin(math.pi * (t - t0) / (t1 - t0))
            v = [0.0, 0.0, 0.0]
            v[axis] = amp * k * math.sin(2 * math.pi * hz * t)
            put(d, bone, rot=v)
    return ex


def chain(*fns):
    fns = [f for f in fns if f]

    def ex(d, t):
        for f in fns:
            f(d, t)
    return ex


# ============================================================================ the fighters
def soul_reaper():
    # strike: kesa-giri, a diagonal cut from over the right shoulder
    strike = Move("attack.strike", QUICK, merge({
        "right_arm": q((-160, 20, -5), (-45, -12, -26), (-30, -14, -30)),
        "sword": q((-25, 0, 0), (35, 0, 0), (30, 0, 0)),
        "body": q((-6, 20, 0), (12, -22, 0), (14, -26, 0)),
        "head": q((3, -12, 0), (-6, 13, 0), (-7, 15, 0)),
        "left_arm": q((-20, 0, -14), (-28, 0, -10), (-24, 0, -10)),
    }, legs_q(lunge(-0.2), lunge(1.0))), title="Kesa-giri")
    # special: Hado 31 Shakkaho - the chant with the left palm raised before the face, then thrust out
    special = Move("attack.special", HEAVY, merge({
        "left_arm": hv((-120, 25, 20), (-92, 6, -4), (-96, 6, -4), a1=(-60, 30, 30)),
        "right_arm": hv((5, 0, 22), (12, 0, 26), (10, 0, 24)),
        "sword": hv((40, 0, 0), (50, 0, 0)),
        "body": hv((-4, 18, 0), (6, -24, 0), (2, -20, 0)),
        "head": hv((8, -14, 0), (-4, 20, 0), (-2, 18, 0)),
    }, legs_h({"left_leg": (-6, 0, 0)}, lunge(1.0, fwd=1.0), lunge(0.9, fwd=0.4))), title="Shakkaho")
    # cast: the palm held out side-on while the fireball gathers, then the kick of the shot
    cast = Move("attack.cast", CHANNEL, merge({
        "left_arm": ch((-90, 10, -2), (-112, 10, -4), (-100, 10, -2)),
        "right_arm": ch((8, 0, 24), (10, 0, 26)),
        "sword": ch((50, 0, 0), (50, 0, 0)),
        "body": ch((2, -30, 0), (-6, -24, 0), (-2, -26, 0)),
        "head": ch((-2, 28, 0), (-6, 24, 0), (-4, 26, 0)),
        "root@pos": ch((0, -0.4, 0), (0, -0.2, 1.2), (0, -0.3, 0.6)),
    }, legs_c({"left_leg": (-16, 0, 0), "right_leg": (12, 0, 0)}, {"left_leg": (-12, 0, 0), "right_leg": (14, 0, 0)})),
        extra=tremble("left_arm", 1.5, 0.35, 1.15), title="Hado charge")
    return [strike, cast, special]


def jidanbo():
    strike = Move("attack.strike", QUICK, merge({
        "right_arm": q((-150, 10, 0), (-48, -8, -10), (-40, -10, -12)),
        "axe_right": q((-20, 0, 0), (45, 0, 0)),
        "body": q((-8, 18, 0), (16, -14, 0), (18, -16, 0)),
        "head": q((4, -10, 0), (-8, 10, 0)),
        "left_arm": q((-30, 0, -20), (-14, 0, -24)),
    }, legs_q({}, lunge(0.8, fwd=1.0))), title="Axe chop")

    def slam(name):
        return Move(name, HEAVY, merge({
            "right_arm": hv((-166, 0, -8), (-40, 0, 4), (-38, 0, 4), a1=(-120, 0, 6)),
            "left_arm": hv((-166, 0, 8), (-40, 0, -4), (-38, 0, -4), a1=(-120, 0, -6)),
            "axe_right": hv((-25, 0, 0), (50, 0, 0)),
            "axe_left": hv((-25, 0, 0), (50, 0, 0)),
            "body": hv((-14, 0, 0), (32, 0, 0), (34, 0, 0)),
            "head": hv((10, 0, 0), (-14, 0, 0)),
            "root@pos": hv((0, 1.0, 0.6), (0, -2.8, -1.2), (0, -3.0, -1.2)),
            "left_leg": hv((0, 0, 0), (-22, 0, -8)),
            "right_leg": hv((0, 0, 0), (18, 0, 8)),
        }), title="Banzai Jidanda Matsuri")
    # cast: axes thrown wide in a bellow, then clashed together in front
    cast = Move("attack.cast", CHANNEL, {
        "right_arm": ch((-40, 0, 70), (-88, -40, 0), (-84, -38, 0), b=(-46, 0, 76)),
        "left_arm": ch((-40, 0, -70), (-88, 40, 0), (-84, 38, 0), b=(-46, 0, -76)),
        "axe_right": ch((0, 0, 0), (40, 0, 0)), "axe_left": ch((0, 0, 0), (40, 0, 0)),
        "head": ch((-22, 0, 0), (6, 0, 0)),
        "body": ch((-10, 0, 0), (10, 0, 0)),
    }, extra=tremble("head", 1.2, 0.35, 1.1), title="Bellow and clash")
    return [strike, cast, slam("attack.special"), slam("attack.slam")]


def arrancar():
    # strike: a downward hand-knife chop (Hierro hand)
    strike = Move("attack.strike", QUICK, merge({
        "right_arm": q((-160, 20, 50), (-62, -22, -18), (-50, -26, -20)),
        "body": q((-4, 22, 0), (10, -20, 0)),
        "head": q((2, -14, 0), (-4, 14, 0)),
        "left_arm": q((-30, 0, -20), (12, 0, -10)),
    }, legs_q({}, lunge(0.7))), title="Hand-knife chop")

    # special: Bala volley, three Bala punched out one after another (right 0.4, left 0.5, right 0.6)
    def bala(d, t):
        for t0, side in ((0.4, "right"), (0.5, "left"), (0.6, "right")):
            u = (t - (t0 - 0.06)) / 0.14
            if 0 <= u <= 1:
                k = math.sin(math.pi * min(1.0, u * 1.6)) if u < 0.6 else max(0.0, 1 - (u - 0.6) / 0.4) * 0.9
                sg = 1 if side == "right" else -1
                put(d, side + "_arm", rot=(-80 * k, -sg * 8 * k, -sg * 10 * k))
                put(d, "body", rot=(0, -sg * 14 * k, 0))
    special = Move("attack.special", QUICK, merge({
        "right_arm": [(0, Z), (0.22, (-30, 0, 22), "out"), (0.66, (-30, 0, 22)), (0.8, Z)],
        "left_arm": [(0, Z), (0.22, (-30, 0, -22), "out"), (0.66, (-30, 0, -22)), (0.8, Z)],
        "body": [(0, Z), (0.22, (6, 10, 0), "out"), (0.66, (8, 0, 0)), (0.8, Z)],
        "head": [(0, Z), (0.22, (-6, -8, 0)), (0.66, (-6, 0, 0)), (0.8, Z)],
    }, {"left_leg": [(0, Z), (0.3, (-22, 0, 0)), (0.66, (-22, 0, 0)), (0.8, Z)],
        "right_leg": [(0, Z), (0.3, (16, 0, 0)), (0.66, (16, 0, 0)), (0.8, Z)],
        "root@pos": [(0, Z), (0.3, (0, -0.8, -1.4)), (0.66, (0, -0.8, -1.6)), (0.8, Z)]}), extra=bala, title="Bala volley")
    # cast: fist chambered at the hip, the other hand aiming, then one big Bala punched out
    cast = Move("attack.cast", CHANNEL, merge({
        "right_arm": ch((30, 0, 14), (-92, -6, -2), (-86, -6, -2)),
        "left_arm": ch((-88, 14, -4), (-20, 0, -24), (-16, 0, -20)),
        "body": ch((0, 26, 0), (8, -22, 0), (6, -18, 0)),
        "head": ch((0, -24, 0), (-6, 20, 0)),
    }, legs_c(lunge(0.4, fwd=0.0), lunge(1.0))), title="Bala")
    return [strike, cast, special]


# ---------------------------------------------------------------------------- captains
def launcher(d, t):
    """Jakuho Raikoben forms on the arm over the first 0.5 s, stays through the hit (1.2 s) and the recoil, and is
    gone again by the end of the clip."""
    k = ramp(t, 0.0, 0.5) * (1.0 - ramp(t, 1.6, 1.95))
    put(d, "raikoben", scl=(k, k, k))


def soi_fon():
    # strike: palm-heel strike from a deep front stance, the other fist pulled to the hip
    strike = Move("attack.strike", QUICK, merge({
        "right_arm": q((32, 0, 14), (-88, 4, -6), (-84, 4, -6)),
        "left_arm": q((-60, 10, -10), (24, 0, -12), (20, 0, -12)),
        "body": q((4, 26, 0), (10, -24, 0), (10, -26, 0)),
        "head": q((-2, -22, 0), (-8, 22, 0)),
    }, legs_q({"root@pos": (0, -0.6, 0.6)}, {"left_leg": (-34, 0, 0), "right_leg": (26, 0, 0),
                                             "root@pos": (0, -1.6, -2.4)})), title="Palm strike")
    # special: Nigeki Kessatsu - a long low lunge, the stinger finger straight out, the other arm swept back
    special = Move("attack.special", QUICK, merge({
        "right_arm": q((40, 0, 22), (-100, 2, 2), (-98, 2, 2)),
        "left_arm": q((-30, 0, -40), (58, 0, -24), (55, 0, -24)),
        "body": q((26, 18, 0), (32, -8, 0), (30, -8, 0)),
        "head": q((-20, -14, 0), (-34, 8, 0), (-32, 8, 0)),
        "left_leg": q((10, 0, 0), (-62, 0, 0), (-60, 0, 0)),
        "right_leg": q((-10, 0, 0), (44, 0, 0), (42, 0, 0)),
        "root@pos": q((0, -1.6, 1.2), (0, -3.2, -5.5), (0, -3.2, -5.8)),
    }), title="Nigeki Kessatsu")
    # special2: Jakuho Raikoben - braced under the launcher (right arm out, left hand gripping the right forearm),
    # then the recoil throws her back
    special2 = Move("attack.special2", CHANNEL, {
        "right_arm": ch((-86, -6, -2), (-128, -6, -2), (-112, -6, -2), b=(-88, -6, -2)),
        "left_arm": ch((-78, 34, 4), (-118, 30, 4), (-104, 30, 4), b=(-80, 34, 4)),
        "body": ch((10, -18, 0), (-24, -10, 0), (-16, -12, 0), b=(14, -18, 0)),
        "head": ch((-10, 16, 0), (8, 10, 0), (4, 12, 0)),
        "left_leg": ch((-28, 0, -12), (-10, 0, -10), (-14, 0, -12)),
        "right_leg": ch((26, 0, 12), (8, 0, 10), (12, 0, 12)),
        "root@pos": ch((0, -1.6, 0), (0, -0.6, 6.0), (0, -1.2, 7.5), b=(0, -1.8, -0.4)),
    }, extra=chain(tremble("right_arm", 2.0, 0.4, 1.18, hz=16), tremble("body", 1.0, 0.4, 1.18, hz=16, axis=2),
                   launcher), title="Jakuho Raikoben")
    # cast: Shunko gathering - arms crossed before the chest, then flung down and out
    cast = Move("attack.cast", CHANNEL, {
        "right_arm": ch((-72, -40, -10), (14, 0, 58), (10, 0, 54)),
        "left_arm": ch((-72, 40, 10), (14, 0, -58), (10, 0, -54)),
        "body": ch((14, 0, 0), (-8, 0, 0)),
        "head": ch((16, 0, 0), (-10, 0, 0)),
        "root@pos": ch((0, -1.4, 0), (0, 0.2, 0)),
        "left_leg": ch((-10, 0, -6), (0, 0, -10)), "right_leg": ch((10, 0, 6), (0, 0, 10)),
    }, extra=tremble("body", 1.0, 0.35, 1.15, axis=1), title="Shunko")
    return [strike, cast, special, special2]


def byakuya():
    # strike: a spare horizontal cut, the body barely turning
    strike = Move("attack.strike", QUICK, {
        "right_arm": q((-86, 52, 4), (-86, -46, 0), (-82, -56, 0)),
        "sword": q((70, 0, 0), (82, 0, 0)),
        "body": q((0, 12, 0), (2, -14, 0)),
        "head": q((0, -10, 0), (0, 12, 0)),
        "left_arm": q((-4, 0, -6), (-4, 0, -6)),
        "left_leg": q(Z, (-12, 0, 0)), "right_leg": q(Z, (8, 0, 0)),
    }, title="Sword cut")
    # special: Senbonzakura - blade raised upright before the face, then tipped toward the foe, held while the petals
    # fly (the hit pose is held from 0.8 s to 1.25 s: 0.8 is the sealed Heavy hit, 1.2 the released Channel hit)
    special = Move("attack.special", CHANNEL, {
        "right_arm": [(0, Z), (0.35, (-94, -16, -8), "out"), (0.6, (-96, -18, -8)), (0.8, (-88, 6, 0), "in"),
                      (1.25, (-88, 6, 0)), (1.5, (-84, 4, 0), "out"), (2.0, Z, "io")],
        "sword": [(0, Z), (0.35, (-6, 0, 0), "out"), (0.6, (-6, 0, 0)), (0.8, (84, 0, 0), "in"), (1.25, (84, 0, 0)),
                  (2.0, Z, "io")],
        "body": [(0, Z), (0.6, (-2, 8, 0)), (0.8, (2, -6, 0), "in"), (1.25, (2, -6, 0)), (2.0, Z)],
        "head": [(0, Z), (0.6, (4, -6, 0)), (0.8, (-2, 6, 0)), (1.25, (-2, 6, 0)), (2.0, Z)],
        "left_arm": [(0, Z), (0.6, (-2, 0, -4)), (1.25, (-2, 0, -4)), (2.0, Z)],
    }, title="Senbonzakura")
    special.hit_alt = 0.8
    # special2: Hado 4 Byakurai - side-on, two fingers of the left hand pointed at the foe, the sword held low
    special2 = Move("attack.special2", QUICK, merge({
        "left_arm": q((-62, 34, 20), (-90, 26, -2), (-94, 26, -2)),
        "right_arm": q((8, 0, 14), (12, 0, 16)),
        "sword": q((40, 0, 0), (60, 0, 0)),
        "body": q((0, -14, 0), (0, -34, 0), (-2, -34, 0)),
        "head": q((0, 12, 0), (0, 30, 0)),
    }, legs_q({}, {"left_leg": (-14, 0, 0), "right_leg": (8, 0, 0)})), title="Byakurai")
    # cast: Kageyoshi - the blade held point-down at arm's length, then let fall
    cast = Move("attack.cast", CHANNEL, {
        "right_arm": ch((-62, -8, 0), (-40, -4, 12), (-30, 0, 14)),
        "sword": ch((-82, 0, 0), (-60, 0, 0), (-50, 0, 0)),
        "body": ch((4, 0, 0), (0, 0, 0)),
        "head": ch((10, 0, 0), (4, 0, 0)),
        "left_arm": ch((-4, 0, -6), (-4, 0, -6)),
    }, title="Kageyoshi drop")
    return [strike, cast, special, special2]


WRIST = "hyorinmaru_wrist"     # pseudo-bone: the wrist angle of the carried sword
HYORINMARU = dict(grip=(0.0, 28.5, 4.7), axis=(0.0, -1.0, 0.0))     # in back_sword's unscaled cube space


def hitsugaya():
    # strike: a rising diagonal cut, the boy springing up into it
    strike = Move("attack.strike", QUICK, merge({
        "right_arm": q((-30, -40, -24), (-150, 24, -10), (-156, 28, -14)),
        WRIST: q((10, 0, 0), (50, 0, 0), (60, 0, 0)),
        "body": q((10, -22, 0), (-8, 20, 0), (-10, 22, 0)),
        "head": q((-6, 18, 0), (6, -16, 0)),
        "left_arm": q((-40, 0, -20), (10, 0, -30)),
        "root@pos": q((0, -1.0, 0), (0, 0.8, -1.2), (0, 0.9, -1.3)),
    }, {"left_leg": q((-10, 0, 0), (-20, 0, 0)), "right_leg": q((14, 0, 0), (12, 0, 0))}), title="Rising cut")
    # special: Hyorinmaru / Ryusenka - drawn back low at the hip, then a full lunging thrust
    special = Move("attack.special", HEAVY, merge({
        "right_arm": hv((8, 10, 28), (-88, 0, -2), (-90, 0, -2), a1=(-10, 10, 20)),
        WRIST: hv((0, 0, 0), (92, 0, 0), a1=(0, 0, 0)),
        "body": hv((6, 36, 0), (12, -18, 0), (12, -20, 0)),
        "head": hv((-6, -30, 0), (-10, 16, 0)),
        "left_arm": hv((-60, 20, -10), (30, 0, -28)),
    }, legs_h({"left_leg": (-6, 0, 0), "right_leg": (10, 0, 0), "root@pos": (0, -1.2, 0.8)},
              lunge(1.3, fwd=3.0, low=1.0))), title="Hyorinmaru / Ryusenka")
    # special2: Sennen Hyoro - the sword raised slowly to the sky as the pillars rise, then the fist closes
    special2 = Move("attack.special2", CHANNEL, {
        "right_arm": [(0, Z), (0.35, (-60, 0, 14), "out"), (1.05, (-170, 0, 10), "io"), (1.2, (-176, 0, 6), "in"),
                      (1.65, (-176, 0, 6)), (2.0, Z, "io")],
        WRIST: ch((60, 0, 0), (92, 0, 0), b=(92, 0, 0)),
        "left_arm": ch((-30, 0, -50), (-80, 30, 4), (-82, 30, 4), b=(-40, 0, -64)),
        "body": ch((0, 0, 0), (6, 0, 0), b=(-12, 0, 0)),
        "head": ch((-8, 0, 0), (2, 0, 0), b=(-24, 0, 0)),
        "root@pos": ch((0, -0.6, 0), (0, -0.8, 0), b=(0, 0.4, 0)),
    }, title="Sennen Hyoro")
    # cast: the sword cocked back over the right shoulder, then swung forward to loose the dragon
    cast = Move("attack.cast", CHANNEL, merge({
        "right_arm": ch((-150, 40, -10), (-56, -24, -20), (-50, -28, -22)),
        WRIST: ch((-20, 0, 0), (40, 0, 0)),
        "left_arm": ch((-80, -10, -10), (20, 0, -26)),
        "body": ch((-6, 28, 0), (14, -20, 0)),
        "head": ch((4, -24, 0), (-8, 16, 0)),
    }, legs_c(lunge(0.3, fwd=0), lunge(1.0))), title="Ice dragon")
    return [strike, cast, special, special2]


def kenpachi():
    # strike: a careless one-handed cut - leaning back, arm flung out and swung through, the other arm slack
    strike = Move("attack.strike", QUICK, {
        "right_arm": q((-118, 40, 72), (-58, -48, -8), (-40, -62, -22)),
        "sword": q((-10, 0, 0), (40, 0, 0)),
        "body": q((-10, 26, 4), (14, -28, 0), (16, -40, 0)),
        "head": q((-6, -18, 12), (4, 18, 8), (6, 26, 8)),
        "left_arm": q((14, 0, -18), (-10, 0, -26), (-6, 0, -30)),
        "right_leg": q(Z, (6, 0, 4)), "left_leg": q(Z, (-6, 0, -4)),
    }, title="One-handed cut")
    # special: both hands on the hilt overhead, then straight down
    special = Move("attack.special", HEAVY, {
        "right_arm": hv((-158, 0, 20), (-48, 0, -8), (-44, 0, -8), a1=(-130, 0, 10)),
        "left_arm": hv((-158, 0, -20), (-50, 24, 22), (-46, 24, 22), a1=(-128, 10, -10)),
        "sword": hv((-34, 0, 0), (42, 0, 0)),
        "body": hv((-14, 0, 0), (30, 0, 0), (32, 0, 0)),
        "head": hv((8, 0, 0), (-14, 0, 0)),
        "root@pos": hv((0, 1.0, 0.8), (0, -2.6, -1.6), (0, -2.8, -1.8)),
        "left_leg": hv(Z, (-26, 0, -6)), "right_leg": hv(Z, (20, 0, 6)),
    }, title="Kendo")
    # special2: Reiatsu flare - hunched, gathering, then thrown wide open with the head back (laughing)
    special2 = Move("attack.special2", CHANNEL, {
        "right_arm": ch((-16, 0, 14), (-40, 0, 92), (-36, 0, 88)),
        "left_arm": ch((-16, 0, -14), (-40, 0, -92), (-36, 0, -88)),
        "sword": ch((30, 0, 0), (-20, 0, 0)),
        "body": ch((22, 0, 0), (-20, 0, 0), (-16, 0, 0), b=(26, 0, 0)),
        "head": ch((18, 0, 0), (-34, 0, 0), (-30, 0, 0)),
        "root@pos": ch((0, -1.6, 0), (0, 0.8, 0), (0, 0.6, 0), b=(0, -2.0, 0)),
        "left_leg": ch((-8, 0, -4), (0, 0, -12)), "right_leg": ch((8, 0, 4), (0, 0, 12)),
    }, extra=chain(tremble("body", 1.6, 0.35, 1.15, hz=18, axis=2), tremble("head", 2.0, 1.2, 1.7, hz=12)),
        title="Reiatsu flare")
    # cast: points the blade at the foe with a grin - "come on"
    cast = Move("attack.cast", CHANNEL, {
        "right_arm": ch((-92, 10, 0), (-104, 6, 0), (-96, 8, 0)),
        "sword": ch((88, 0, 0), (80, 0, 0)),
        "body": ch((-6, 10, 0), (2, 0, 0)),
        "head": ch((-10, -8, 10), (4, 0, 6)),
        "left_arm": ch((12, 0, -16), (8, 0, -12)),
    }, title="Taunt")
    return [strike, cast, special, special2]


def yamamoto():
    # The staff is Ryujin Jakka: its long end runs along the arm from the fist, like a blade.
    strike = Move("attack.strike", QUICK, merge({
        "right_arm": q((-160, 16, -6), (-60, -14, -18), (-48, -16, -20)),
        "staff": q((-10, 0, 0), (30, 0, 0)),
        "body": q((-4, 16, 0), (12, -16, 0)),
        "head": q((4, -10, 0), (-6, 10, 0)),
        "left_arm": q((-12, 0, -10), (-4, 0, -12)),
    }, legs_q({}, lunge(0.6))), title="Burning cut")
    # special: Taimatsu - a rising sweep from low right to high left that fans three waves of fire
    special = Move("attack.special", HEAVY, merge({
        "right_arm": hv((-30, 70, 34), (-128, -52, -10), (-138, -60, -12), a1=(-20, 40, 24)),
        "staff": hv((40, 0, 0), (60, 0, 0)),
        "body": hv((8, 38, 0), (-6, -34, 0), (-8, -40, 0)),
        "head": hv((-6, -30, 0), (4, 26, 0)),
        "left_arm": hv((-30, 0, -30), (10, 0, -20)),
    }, legs_h({"left_leg": (-10, 0, 0), "right_leg": (12, 0, 0), "root@pos": (0, -1.2, 0)}, lunge(0.9, fwd=0.6))),
        title="Taimatsu")
    # special2: Ennetsu Jigoku - both hands on the hilt, blade straight down, driven into the ground
    special2 = Move("attack.special2", CHANNEL, {
        "right_arm": ch((-120, -18, -12), (-30, -10, -6), (-28, -10, -6), b=(-150, -18, -12)),
        "left_arm": ch((-120, 18, 12), (-30, 10, 6), (-28, 10, 6), b=(-150, 18, 12)),
        "staff": ch((120, 0, 0), (30, 0, 0), (28, 0, 0), b=(150, 0, 0)),
        "body": ch((-4, 0, 0), (26, 0, 0), b=(-10, 0, 0)),
        "head": ch((-4, 0, 0), (-8, 0, 0), b=(-12, 0, 0)),
        "root@pos": ch((0, 0.2, 0), (0, -2.6, -0.4), b=(0, 0.6, 0)),
        "left_leg": ch(Z, (-18, 0, -8)), "right_leg": ch(Z, (14, 0, 8)),
    }, title="Ennetsu Jigoku")
    # cast: the staff pointed at the foe like a blade, the left palm open beside it
    cast = Move("attack.cast", CHANNEL, {
        "right_arm": ch((-90, 4, 0), (-96, 4, 0)),
        "staff": ch((0, 0, 0), (0, 0, 0)),
        "left_arm": ch((-70, -20, -24), (-76, -20, -24)),
        "body": ch((2, 10, 0), (6, -4, 0)),
        "head": ch((-2, -8, 0), (-4, 2, 0)),
    }, title="Flame point")
    return [strike, cast, special, special2]


# ---------------------------------------------------------------------------- Espada
def grimmjow(released=False):
    out = []
    if not released:
        # strike: right cross at 0.4, then a front kick
        def kick(d, t):
            k = math.sin(math.pi * min(1.0, max(0.0, (t - 0.46) / 0.3)))
            put(d, "right_leg", rot=(-78 * k, 0, 0))
            put(d, "body", rot=(-10 * k, 0, 0))
        strike = Move("attack.strike", QUICK, {
            "right_arm": q((40, 0, 22), (-92, -12, -4), (-30, 0, 20)),
            "left_arm": q((-50, 10, -14), (10, 0, -16), (-40, 0, -20)),
            "body": q((4, 28, 0), (12, -26, 0), (0, -8, 0)),
            "head": q((-4, -24, 0), (-10, 22, 0), (0, 8, 0)),
            "left_leg": q((0, 0, 0), (-22, 0, 0), (6, 0, 0)),
            "root@pos": q((0, -0.6, 0.6), (0, -0.8, -2.0), (0, -0.2, -1.0)),
        }, extra=kick, title="Punch, kick")
        # special2: rush combo - flash step lean held, four fast blows
        def rush(d, t):
            for i, t0 in enumerate((0.34, 0.5, 0.66, 0.82)):
                u = (t - t0) / 0.14
                if 0 <= u <= 1:
                    k = math.sin(math.pi * u)
                    side = "right_arm" if i % 2 == 0 else "left_arm"
                    sg = 1 if i % 2 == 0 else -1
                    put(d, side, rot=(-122 * k, -sg * 14 * k, -sg * 30 * k))
                    put(d, "body", rot=(0, -sg * 18 * k, 0))
        special2 = Move("attack.special2", MOTION, merge({
            "body": mo((14, 0, 0), (36, 0, 0)),
            "head": mo((-10, 0, 0), (-30, 0, 0)),
            "right_arm": mo((30, 0, 14), (40, 0, 22)),
            "left_arm": mo((30, 0, -14), (40, 0, -22)),
        }, legs_m({"left_leg": (-10, 0, 0), "right_leg": (10, 0, 0), "root@pos": (0, -1.2, 0.6)},
                  {"left_leg": (-40, 0, 0), "right_leg": (38, 0, 0), "root@pos": (0, -2.2, -3.0)})),
            extra=rush, title="Rush combo")
    else:
        # strike: panther claw swipe from high and out, raking down across
        strike = Move("attack.strike", QUICK, merge({
            "right_arm": q((-150, 30, -20), (-40, -30, -30), (-28, -36, -34)),
            "left_arm": q((-60, 0, -30), (-30, 0, -24)),
            "body": q((10, 30, 10), (26, -26, 0), (28, -30, 0)),
            "head": q((-14, -24, 0), (-24, 22, 0)),
        }, legs_q({"root@pos": (0, -1.2, 0.4)}, lunge(1.2, fwd=2.2, low=1.4))), title="Claw swipe")
        # special2: Desgarron - both hands thrown high with all ten claws, then raked down and across
        special2 = Move("attack.special2", HEAVY, {
            "right_arm": hv((-160, 10, -30), (-36, -26, -34), (-22, -30, -40), a1=(-110, 0, -10)),
            "left_arm": hv((-160, -10, 30), (-36, 26, 34), (-22, 30, 40), a1=(-110, 0, 10)),
            "body": hv((-16, 0, 0), (30, 0, 0), (34, 0, 0)),
            "head": hv((-12, 0, 0), (-20, 0, 0)),
            "root@pos": hv((0, 1.0, 0.5), (0, -1.8, -1.6), (0, -2.0, -1.8)),
            "left_leg": hv(Z, (-24, 0, -10)), "right_leg": hv(Z, (20, 0, 10)),
        }, title="Desgarron")
    # special: Gran Rey Cero - the left hand cuts the right palm, then the bleeding palm is thrust out, held
    gr_body = (20, -14, 0) if released else (6, -14, 0)
    gr_low = (0, -2.2, -0.6) if released else (0, -1.0, -0.4)
    special = Move("attack.special", CHANNEL, {
        "right_arm": [(0, Z), (0.2, (-70, -30, -10), "out"), (0.45, (-74, -30, -10)), (0.75, (-94, 6, 0), "in"),
                      (1.05, (-94, 6, 0)), (1.2, (-110, 6, 0), "out"), (1.45, (-100, 6, 0)), (1.65, (-100, 6, 0)),
                      (2.0, Z, "io")],
        "left_arm": [(0, Z), (0.2, (-66, 40, 20), "out"), (0.32, (-66, -10, -4), "in"), (0.45, (-50, -20, -20)),
                     (0.75, (-84, 30, 6), "out" if released else "io"), (1.05, (-84, 30, 6) if released else (24, 0, -26)),
                     (1.65, (-84, 30, 6) if released else (24, 0, -26)), (2.0, Z, "io")],
        "body": ch((8, 0, 0), (-4, -14, 0), (0, -14, 0), b=gr_body),
        "head": ch((22, 0, 0), (-8, 12, 0), b=(-6, 12, 0)),
        "root@pos": ch((0, -0.4, 0), (0, -0.6, 1.6), (0, -0.8, 1.0), b=gr_low),
        "left_leg": ch((-6, 0, 0), (-26, 0, -8), b=(-32, 0, -10)),
        "right_leg": ch((6, 0, 0), (22, 0, 8), b=(26, 0, 10)),
    }, extra=tremble("right_arm", 1.8, 0.75, 1.18, hz=15), title="Gran Rey Cero")
    if not released:
        # cast: a casual one-armed palm thrust, the other hand in the pocket
        cast = Move("attack.cast", CHANNEL, merge({
            "right_arm": ch((-92, 0, 0), (-106, 0, 0), (-98, 0, 0)),
            "body": ch((-4, -10, 0), (-8, -8, 0)),
            "head": ch((4, 10, 6), (0, 8, 6)),
            "root@pos": ch(Z, (0, 0, 1.0)),
        }, stance(2.0, left_arm=POCKET_L)), title="Palm Cero")
    else:
        # cast: the forearm darts - both arms thrust forward together, then flicked out
        cast = Move("attack.cast", CHANNEL, merge({
            "right_arm": ch((-86, -16, -4), (-92, 26, 10), (-88, 30, 12)),
            "left_arm": ch((-86, 16, 4), (-92, -26, -10), (-88, -30, -12)),
            "body": ch((16, 0, 0), (10, 0, 0)),
            "head": ch((-14, 0, 0), (-10, 0, 0)),
        }, legs_c({"left_leg": (-16, 0, 0), "right_leg": (14, 0, 0), "root@pos": (0, -1.2, 0)},
                  {"left_leg": (-16, 0, 0), "right_leg": (14, 0, 0), "root@pos": (0, -1.2, 0.6)})), title="Darts")
    out += [strike, cast, special, special2]
    return out


def tongue_out(cls, out, droop, f=None):
    """Tongue keys (slide forward out of the mouth, droop from the lips) for a timing class: {spec key: keys}."""
    fn = {QUICK: q, HEAVY: hv, CHANNEL: ch}[cls]
    return {"tongue@pos": fn((0, 0, -out * 0.8), (0, 0, -out), (0, 0, -out * (f or 1.0))),
            "tongue": fn((droop * 0.6, 0, 0), (droop, 0, 0))}


def lick(d, t):
    """A short lick after the sweep lands: out to half length and back."""
    k = math.sin(math.pi * min(1.0, max(0.0, (t - 0.82) / 0.4)))
    put(d, "tongue", pos=(0, 0, -4.0 * k), rot=(12 * k, 8 * k, 0))


def tongue_wag(d, t):
    if 0.4 < t < 1.6:
        put(d, "tongue", rot=(4 * math.sin(2 * math.pi * 3 * t), 6 * math.sin(2 * math.pi * 2.2 * t), 0))


def nnoitra(released=False):
    if not released:
        # strike: the crescent axe swung flat in a huge sweep at arm's length
        strike = Move("attack.strike", HEAVY, merge({
            "right_arm": hv((-96, 84, 26), (-96, -22, 0), (-92, -72, 0), a1=(-60, 50, 20)),
            "weapon": hv((180, 0, 0), (180, 0, 0), a1=(90, 0, 0)),
            "weapon@pos": hv((0, -7, 0), (0, -7, 0), a1=(0, -3, 0)),
            "body": hv((4, 44, 0), (12, -22, 0), (12, -50, 0)),
            "head": hv((-4, -36, 0), (-10, 18, 0), (-10, 34, 0)),
            "left_arm": hv((-50, 0, -40), (-20, 0, -50)),
        }, legs_h({"left_leg": (-8, 0, 0), "right_leg": (10, 0, 0)}, lunge(1.0, fwd=1.6))), extra=lick,
            title="Crescent sweep")

        # special: Santa Teresa thrown on its chain and wrenched back
        def fling(d, t):
            k = 0.0
            if 0.7 <= t <= 1.25:
                u = (t - 0.7) / 0.55
                k = math.sin(math.pi * u) ** 0.7
            put(d, "weapon", pos=(0, -7 * env(t, 1.4, HEAVY, rise=0.5) - 14 * k, 0))
        special = Move("attack.special", HEAVY, merge({
            "right_arm": hv((-170, 8, -10), (-104, -4, -4), (-100, -4, -4)),
            "weapon": hv((180, 0, 0), (180, 0, 0), a1=(90, 0, 0)),
            "body": hv((-12, 22, 0), (20, -14, 0)),
            "head": hv((8, -16, 0), (-16, 10, 0)),
            "left_arm": hv((-60, 0, -30), (20, 0, -24)),
        }, legs_h({}, lunge(1.0, fwd=1.4))), extra=fling, title="Chain axe")
    else:
        # strike: six sweeps - the right arms then the left arms cut across in a cascade (the extra arms follow the
        # main pair with a lag, so each arm comes through a beat after the last)
        strike = Move("attack.strike", HEAVY, merge({
            "right_arm": [(0, Z), (0.6, (-92, 80, 20), "out"), (0.8, (-92, -50, 0), "in"), (0.95, (-90, -60, 0), "out"),
                          (1.1, (-60, -30, 0)), (1.4, Z, "io")],
            "left_arm": [(0, Z), (0.6, (-60, -40, -30), "out"), (0.8, (-92, -80, -20), "io"),
                         (0.95, (-92, 50, 0), "in"), (1.1, (-70, 40, 0)), (1.4, Z, "io")],
            "body": [(0, Z), (0.6, (4, 34, 0), "out"), (0.8, (10, -26, 0), "in"), (0.95, (10, 24, 0), "in"),
                     (1.1, (8, 10, 0)), (1.4, Z, "io")],
            "head": hv((-4, -26, 0), (-8, 20, 0), (-8, -18, 0)),
        }, legs_h({}, lunge(0.9, fwd=1.2))), extra=lick, title="Six sweeps")
        # special: chain axe adapted - the main right arm hurls its scythe overhand, the other arms spread
        special = Move("attack.special", HEAVY, merge({
            "right_arm": hv((-170, 8, -10), (-96, -4, -4), (-92, -4, -4)),
            "left_arm": hv((-40, 0, -70), (-10, 0, -60)),
            "body": hv((-12, 24, 0), (22, -16, 0)),
            "head": hv((8, -18, 0), (-18, 12, 0)),
        }, legs_h({}, lunge(1.0, fwd=1.4))), title="Chain axe")
    # special2: Tongue Cero - hunched forward, head thrown forward and up, arms flung back
    special2 = Move("attack.special2", CHANNEL, merge({
        "body": ch((24, 0, 0), (34, 0, 0), (30, 0, 0), b=(30, 0, 0)),
        "head": ch((-34, 0, 0), (-18, 0, 0), (-24, 0, 0), b=(-42, 0, 0)),
        "right_arm": ch((36, 0, 40), (44, 0, 50), b=(44, 0, 46)),
        "left_arm": ch((36, 0, -40), (44, 0, -50), b=(44, 0, -46)),
    }, {"weapon": ch((-20, 0, 0), (-30, 0, 0))} if not released else {},
        legs_c({"left_leg": (-22, 0, -10), "right_leg": (20, 0, 10), "root@pos": (0, -1.6, 0)},
               {"left_leg": (-26, 0, -10), "right_leg": (22, 0, 10), "root@pos": (0, -1.8, 0.8)}),
        tongue_out(CHANNEL, 7.6, 22)),
        extra=chain(tremble("head", 2.2, 0.4, 1.15, hz=11, axis=1), tongue_wag), title="Tongue Cero")
    # cast: the tongue out, head thrust forward from a lean, weapon arm low
    cast = Move("attack.cast", CHANNEL, merge({
        "body": ch((16, 0, 0), (22, 0, 0)),
        "head": ch((-26, 6, 8), (-12, 6, 8)),
        "right_arm": ch((-20, 0, 18), (-14, 0, 20)),
        "left_arm": ch((14, 0, -22), (20, 0, -26)),
    }, {"weapon": ch((-10, 0, 0), (-10, 0, 0))} if not released else {},
        {"root@pos": ch((0, -0.6, 0), (0, -0.6, 0.8))}, tongue_out(CHANNEL, 7.0, 30)), title="Cero (tongue)")
    return [strike, cast, special, special2]


def ulquiorra(form="sealed"):
    wing = form != "sealed"
    seg = form == "segunda"
    poc = {} if wing else stance(0.8, left_arm=POCKET_L)
    # strike: a straight stab with the fingers; nothing else moves
    strike = Move("attack.strike", QUICK, merge({
        "right_arm": q((24, 0, 8), (-82, 4, -2), (-84, 4, -2)),
        "body": q((0, 6, 0), (6, -8, 0)),
        "head": q((0, -4, 0), (-4, 6, 0)),
        "root@pos": q((0, 0, 0.4), (0, -0.2, -1.4)),
        "left_leg": q(Z, (-8, 0, 0)),
    }, poc, {"left_arm": q((-6, 0, -16), (-10, 0, -20))} if wing else {}),
        extra=(lambda d, t: wings(d, t, 0.8, QUICK, open_=8, lift=10)) if wing else None,
        title="Hand thrust")
    # special: Cero / Cero Oscuras - side-on, the arm raised slowly, the fingertip pointed, held
    sp_extra = tremble("right_arm", 0.8, 0.7, 1.15, hz=10)
    if wing:
        sp_extra = chain(sp_extra, lambda d, t: wings(d, t, 2.0, CHANNEL, open_=26, lift=24, outer=-14))
    special = Move("attack.special", CHANNEL, merge({
        "right_arm": [(0, Z), (0.6, (-90, 42, 0), "io"), (1.05, (-92, 42, 0)), (1.2, (-96, 42, 0), "in"),
                      (1.65, (-94, 42, 0)), (2.0, Z, "io")],
        "body": ch((0, -40, 0), (0, -42, 0)),
        "head": ch((-4, 36, 0), (-4, 38, 0)),
    }, stance(2.0, left_arm=POCKET_L) if not wing else {"left_arm": ch((4, 0, -10), (4, 0, -12))}),
        extra=sp_extra, title="Cero Oscuras" if wing else "Cero")
    # special2: Luz de la Luna (one sealed, three released) / Lanza del Relampago (Segunda Etapa)
    if not seg:
        ex = (lambda d, t: wings(d, t, 1.4, HEAVY, open_=18, lift=30, outer=-10)) if wing else None
        special2 = Move("attack.special2", HEAVY, merge({
            "right_arm": hv((-165, 14, -12), (-66, -10, -8), (-46, -16, -14), a1=(-120, 10, 0)),
            "left_arm": hv((-64, 0, -12), (16, 0, -18)),
            "body": hv((-8, 30, 0), (14, -24, 0), (16, -28, 0)),
            "head": hv((6, -26, 0), (-10, 20, 0)),
        }, legs_h({"left_leg": (-6, 0, 0), "right_leg": (10, 0, 0)}, lunge(0.8, fwd=1.2))), extra=ex,
            title="Luz de la Luna")
    else:
        def lanza_wings(d, t):
            wings(d, t, 2.0, CHANNEL, open_=30, lift=34 if t < 1.2 else 10, outer=-16)
        special2 = Move("attack.special2", CHANNEL, merge({
            "right_arm": ch((-160, 10, -10), (-48, -16, -14), (-36, -20, -18), b=(-172, 20, -14)),
            "left_arm": ch((-88, -10, -6), (20, 0, -30), b=(-96, -14, -6)),
            "body": ch((-8, 24, 0), (26, -22, 0), (28, -26, 0), b=(-18, 36, 0)),
            "head": ch((4, -22, 0), (-14, 18, 0), b=(8, -32, 0)),
            "root@pos": ch((0, 0.6, 0), (0, -1.4, -2.0), (0, -1.6, -2.2), b=(0, 1.2, 0.6)),
        }, legs_c({"left_leg": (-14, 0, 0), "right_leg": (16, 0, 0)}, {"left_leg": (-34, 0, 0), "right_leg": (26, 0, 0)},
                  b_={"left_leg": (-18, 0, 0), "right_leg": (22, 0, 0)})), extra=lanza_wings,
            title="Lanza del Relampago")
    # cast: the fingertip, square to the foe, raised quickly and held
    ca_extra = (lambda d, t: wings(d, t, 2.0, CHANNEL, open_=14, lift=14)) if wing else None
    cast = Move("attack.cast", CHANNEL, merge({
        "right_arm": ch((-88, 0, 0), (-94, 0, 0)),
        "head": ch((4, 0, -6), (2, 0, -6)),
    }, stance(2.0, left_arm=POCKET_L) if not wing else {"left_arm": ch((6, 0, -8), (6, 0, -8))}),
        extra=ca_extra, title="Cero (fingertip)")
    return [strike, cast, special, special2]


def starrk(released=False):
    out = []
    # strike: a lazy backhand - the arm swings out across from the left without the body bothering to turn
    strike = Move("attack.strike", QUICK, merge({
        "right_arm": q((-64, -52, -10), (-72, 70, 20), (-60, 80, 24)),
        "body": q((6, -8, 0), (6, 10, 0)),
        "head": q((4, 0, 10), (4, -4, 12)),
    }, stance(0.8, left_arm=POCKET_L) if not released else {"left_arm": q((-6, 0, -8), (-6, 0, -8))}),
        title="Lazy backhand")
    if released:
        def aim(d, t):        # the pistols stay level with the ground whatever the arm does
            for side in ("right", "left"):
                a = d.get(side + "_arm", {}).get(ROT, [0, 0, 0])
                put(d, "pistol_" + side, rot=(-a[0] * 0.95, 0, 0))
        # special: Cero Metralleta - both pistols up, a stream of shots (recoil pulses), held through the hit
        def stream(d, t):
            if 0.5 < t < 1.65:
                k = abs(math.sin(math.pi * 8 * (t - 0.5)))
                put(d, "right_arm", rot=(-8 * k, 0, 0))
                put(d, "left_arm", rot=(-8 * (1 - k), 0, 0))
                put(d, "body", rot=(-2 * k, 0, 0))
            aim(d, t)
        special = Move("attack.special", CHANNEL, merge({
            "right_arm": ch((-90, -6, 0), (-90, -6, 0)),
            "left_arm": ch((-90, 6, 0), (-90, 6, 0)),
            "body": ch((8, 0, 0), (6, 0, 0)),
            "head": ch((-6, 0, 0), (-6, 0, 0)),
        }, legs_c({"left_leg": (-14, 0, -8), "right_leg": (12, 0, 8), "root@pos": (0, -0.8, 0)},
                  {"left_leg": (-14, 0, -8), "right_leg": (12, 0, 8), "root@pos": (0, -0.8, 0.8)})),
            extra=stream, title="Cero Metralleta")
        # special2: Wolves - arms dropped wide, head bowed, then swept forward and out to send the pack
        special2 = Move("attack.special2", CHANNEL, {
            "right_arm": ch((8, 0, 48), (-70, 40, 4), (-64, 46, 6), b=(10, 0, 56)),
            "left_arm": ch((8, 0, -48), (-70, -40, -4), (-64, -46, -6), b=(10, 0, -56)),
            "head": ch((22, 0, 0), (-8, 0, 0), b=(26, 0, 0)),
            "body": ch((10, 0, 0), (-4, 0, 0), b=(14, 0, 0)),
            "root@pos": ch((0, -0.6, 0), (0, 0, -0.6)),
        }, extra=aim, title="Wolves")
        # cast: both pistols fired from the hip, no stance at all
        cast = Move("attack.cast", CHANNEL, {
            "right_arm": ch((-46, -8, 0), (-60, -8, 0), (-50, -8, 0)),
            "left_arm": ch((-46, 8, 0), (-60, 8, 0), (-50, 8, 0)),
            "body": ch((4, 0, 0), (0, 0, 0)),
            "head": ch((4, 0, 8), (2, 0, 8)),
        }, extra=aim, title="Cero (both pistols)")
        strike.extra = aim
    else:
        # special: a Cero fired without a stance - the arm comes up, the slouch does not change
        special = Move("attack.special", QUICK, merge({
            "right_arm": q((-50, 0, 4), (-88, 0, 0), (-92, 0, 0)),
            "body": q((6, 0, 0), (4, 0, 0)),
            "head": q((6, 0, 10), (2, 0, 10)),
        }, stance(0.8, left_arm=POCKET_L)), title="Cero (no stance)")
        # special2: counter step - a sidestep to his left, then a palm Cero point-blank
        special2 = Move("attack.special2", QUICK, merge({
            "root@pos": q((0, -0.6, 0), (0, -0.2, 0), a2=(0, -0.8, 0)),
            "body": q((0, -10, -12), (8, 24, -6), a2=(0, 0, -16)),
            "right_arm": q((-30, 0, 10), (-86, 30, 0), (-90, 30, 0)),
            "left_leg": q((0, 0, -16), (-8, 0, -12), a2=(0, 0, -20)),
            "right_leg": q((0, 0, -8), (10, 0, -4)),
            "head": q((0, 10, 10), (-4, -20, 0)),
        }, stance(0.8, left_arm=POCKET_L)), title="Counter step")

        def side(d, t):         # the sidestep itself: root slides to his left and back
            k = ramp(t, 0.02, 0.18) * (1 - ramp(t, 0.55, 0.8))
            put(d, "root", pos=(3.2 * k, 0, 0))
        special2.extra = side
        # cast: from the hip, no stance
        cast = Move("attack.cast", CHANNEL, merge({
            "right_arm": ch((-42, 0, 4), (-56, 0, 4), (-46, 0, 4)),
            "body": ch((6, 0, 0), (4, 0, 0)),
            "head": ch((6, 0, 10), (4, 0, 10)),
        }, stance(2.0, left_arm=POCKET_L)), title="Cero (from the hip)")
    out += [strike, cast, special, special2]
    return out


# ---------------------------------------------------------------------------- Privaron Espada
def dordoni(released=False):
    # strike: kick combo - a high right roundhouse at 0.4 off a leaning-back body, then the left heel
    def combo(d, t):
        u = (t - 0.5) / 0.26
        if 0 <= u <= 1:
            k = math.sin(math.pi * u)
            put(d, "left_leg", rot=(-70 * k, 0, -20 * k))
            put(d, "body", rot=(-8 * k, 0, 0))
    strike = Move("attack.strike", QUICK, {
        "right_leg": [(0, Z), (0.22, (-30, 0, 20), "out"), (0.4, (-96, 0, 34), "in"), (0.5, (-20, 0, 10), "out"),
                      (0.8, Z, "io")],
        "body": q((-6, 20, 0), (-18, -16, -10), (-6, -8, 0)),
        "head": q((4, -16, 0), (14, 16, 6), (4, 6, 0)),
        "right_arm": q((-30, 0, 40), (-20, 0, 70), (-20, 0, 30)),
        "left_arm": q((-30, 0, -40), (-20, 0, -70), (-20, 0, -30)),
        "root@pos": q((0, -0.4, 0), (0, 0.6, 0)),
    }, extra=combo, title="Kick combo")
    # special: Remolino - a low spinning sweep of the leg that whips up the cyclone(s)
    spin = [(0, Z), (0.6, (0, 50, 0), "out"), (0.8, (0, -200, 0), "in"), (0.95, (0, -330, 0), "out"),
            (1.1, (0, -360, 0)), (1.4, (0, -360, 0))]
    special = Move("attack.special", HEAVY, merge({
        "root": spin,
        "root@pos": hv((0, -1.0, 0), (0, -2.4, 0)),
        "right_leg": hv((10, 0, 10), (-40, 0, 64), (-30, 0, 50)),
        "left_leg": hv((-14, 0, 0), (40, 0, -6)),
        "body": hv((14, 0, 0), (20, 0, 18)),
        "right_arm": hv((-60, 0, 40), (-30, 0, 90)),
        "left_arm": hv((-60, 0, -40), (-30, 0, -90)),
        "head": hv((-10, 0, 0), (-12, 0, -10)),
    }), title="Remolino")
    special.spin_end = True
    # special2: Unico Tiro - a drilling flying kick: laid out flat, feet first at the foe, spinning about the long axis
    def drill(d, t):
        put(d, "root", rot=(0, 0, -720 * ramp(t, 0.25, 1.0)))
    special2 = Move("attack.special2", MOTION, {
        "root": mo((10, 0, 0), (-80, 0, 0)),
        "root@pos": mo((0, -1.6, 0.6), (0, 11.0, -2.0)),
        "right_leg": mo((-30, 0, 0), (0, 0, 2)),
        "left_leg": mo((20, 0, 0), (16, 0, -4)),
        "body": mo((16, 0, 0), (4, 0, 0)),
        "head": mo((-10, 0, 0), (34, 0, 0)),
        "right_arm": mo((20, 0, 30), (-176, 0, -6)),
        "left_arm": mo((20, 0, -30), (-176, 0, 6)),
    }, extra=drill, title="Unico Tiro")
    if released:
        # cast: the Cero from the sole of the foot - leg raised straight at the foe, held, then kicked out
        cast = Move("attack.cast", CHANNEL, {
            "right_leg": ch((-84, 0, 6), (-100, 0, 4), (-92, 0, 4)),
            "body": ch((-20, 0, 0), (-26, 0, 0)),
            "head": ch((22, 0, 0), (26, 0, 0)),
            "right_arm": ch((-20, 0, 60), (-20, 0, 66)),
            "left_arm": ch((-20, 0, -60), (-20, 0, -66)),
            "root@pos": ch((0, -0.4, 0.6), (0, -0.4, 1.6)),
        }, extra=tremble("right_leg", 1.4, 0.4, 1.15), title="Cero (from the foot)")
    else:
        # cast: a flamboyant palm Cero, the other hand on the hip
        cast = Move("attack.cast", CHANNEL, {
            "right_arm": ch((-90, 10, 0), (-102, 10, 0), (-94, 10, 0)),
            "left_arm": ch((14, 0, -30), (14, 0, -30)),
            "body": ch((-6, -20, 0), (-10, -16, 0)),
            "head": ch((4, 16, 6), (0, 14, 6)),
            "left_leg": ch((-10, 0, -6), (-10, 0, -6)),
        }, title="Cero (palm)")
    return [strike, cast, special, special2]


WHIP = "whip"


def cirucci(released=False):
    # strike: the disc whip cracked from overhead down and forward
    strike = Move("attack.strike", QUICK, merge({
        "right_arm": q((-165, 10, -15), (-70, -6, -6), (-50, -10, -10)),
        "body": q((-10, 14, 0), (14, -12, 0)),
        "head": q((6, -10, 0), (-6, 10, 0)),
        "left_arm": q((-20, 0, -40), (10, 0, -30)),
    }, legs_q({}, lunge(0.6))), title="Disc whip")
    # special: Golondrina - the arm whirls the disc round overhead, then casts it out on its cord
    def whirl(d, t):
        if t < 0.62:
            a = 2 * math.pi * 2.0 * t
            k = ramp(t, 0.05, 0.25)
            put(d, "right_arm", rot=(14 * math.sin(a) * k, 0, 14 * math.cos(a) * k))
    special = Move("attack.special", HEAVY, merge({
        "right_arm": hv((-160, 0, -25), (-88, -4, -2), (-84, -6, -4), a1=(-160, 0, -25)),
        "body": hv((-8, 18, 0), (14, -16, 0)),
        "head": hv((-6, -12, 0), (-4, 12, 0)),
        "left_arm": hv((-30, 0, -50), (16, 0, -30)),
    }, legs_h({}, lunge(0.9, fwd=1.2))), extra=whirl, title="Golondrina")
    if released:
        # special2: Ala Cortadora - the wings drawn back and up, then flung forward to loose the feather blades
        def fan(d, t):
            k1 = ramp(t, 0.1, 0.6) * (1 - ramp(t, 0.6, 0.8))
            k2 = ramp(t, 0.6, 0.8) * (1 - ramp(t, 1.0, 1.4))
            for side, sg in (("left", 1), ("right", -1)):
                put(d, "wing_" + side, rot=(0, sg * (30 * k1 - 40 * k2), -sg * (34 * k1 + 6 * k2)))
                put(d, "wing_%s_outer" % side, rot=(0, sg * (10 * k1 - 30 * k2), 0))
        special2 = Move("attack.special2", HEAVY, {
            "body": hv((-14, 0, 0), (20, 0, 0)),
            "head": hv((-12, 0, 0), (-10, 0, 0)),
            "right_arm": hv((10, 0, 50), (-60, 30, 30), (-56, 34, 30)),
            "left_arm": hv((10, 0, -50), (-60, -30, -30), (-56, -34, -30)),
            "root@pos": hv((0, 0.8, 0.6), (0, -0.6, -1.2)),
            "left_leg": hv(Z, (-14, 0, 0)), "right_leg": hv(Z, (10, 0, 0)),
        }, extra=fan, title="Ala Cortadora")
        # cast: the disc whip sent out underhand from the hip, wings half open
        cast = Move("attack.cast", CHANNEL, merge({
            "right_arm": ch((20, 0, 30), (-86, -6, 0), (-80, -6, 0)),
            "body": ch((6, 24, 0), (6, -14, 0)),
            "head": ch((-6, -18, 0), (-4, 12, 0)),
            "left_arm": ch((-50, 0, -30), (10, 0, -30)),
        }, legs_c({}, lunge(0.8))), extra=lambda d, t: wings(d, t, 2.0, CHANNEL, open_=16, lift=16),
            title="Disc throw")
    else:
        # special2: disc guard - the arm held high and circling, the disc whirling round her for the whole hold
        def guard(d, t):
            k = ramp(t, 0.1, 0.35) * (1 - ramp(t, 1.6, 2.0))
            a = 2 * math.pi * 2.5 * t
            put(d, "right_arm", rot=(10 * math.sin(a) * k, 0, 10 * math.cos(a) * k))
            put(d, "body", rot=(0, 10 * math.sin(a) * k, 0))
        special2 = Move("attack.special2", CHANNEL, {
            "right_arm": ch((-170, 0, -14), (-166, 0, -18)),
            "left_arm": ch((14, 0, -30), (14, 0, -30)),
            "head": ch((-8, 0, 0), (-6, 0, 0)),
            "left_leg": ch((-6, 0, -4), (-6, 0, -4)), "right_leg": ch((6, 0, 4), (6, 0, 4)),
        }, extra=guard, title="Disc guard")
        cast = Move("attack.cast", CHANNEL, merge({
            "right_arm": ch((20, 0, 30), (-86, -6, 0), (-80, -6, 0)),
            "body": ch((6, 24, 0), (6, -14, 0)),
            "head": ch((-6, -18, 0), (-4, 12, 0)),
            "left_arm": ch((-50, 0, -30), (10, 0, -30)),
        }, legs_c({}, lunge(0.8))), title="Disc throw")
    return [strike, cast, special, special2]


def gantenbainne(released=False):
    # strike: punch flurry - jab, cross, jab from a boxer's guard (the cross lands at 0.4)
    def flurry(d, t, times, amp=1.0):
        for i, t0 in enumerate(times):
            u = (t - t0) / 0.12
            if 0 <= u <= 1:
                k = math.sin(math.pi * u) * amp
                side = "left_arm" if i % 2 == 0 else "right_arm"
                sg = -1 if i % 2 == 0 else 1
                put(d, side, rot=(-60 * k, -sg * 8 * k, -sg * 22 * k))
                put(d, "body", rot=(0, -sg * 12 * k, 0))
    guard = {"right_arm": (-46, 0, 26), "left_arm": (-50, 0, -26)}
    strike = Move("attack.strike", QUICK, merge({
        "right_arm": [(0, Z), (0.12, guard["right_arm"], "out"), (0.66, guard["right_arm"]), (0.8, Z)],
        "left_arm": [(0, Z), (0.12, guard["left_arm"], "out"), (0.66, guard["left_arm"]), (0.8, Z)],
        "body": [(0, Z), (0.12, (10, 0, 0)), (0.66, (10, 0, 0)), (0.8, Z)],
        "head": [(0, Z), (0.12, (-8, 0, 0)), (0.66, (-8, 0, 0)), (0.8, Z)],
    }, {"left_leg": [(0, Z), (0.15, (-18, 0, 0)), (0.66, (-18, 0, 0)), (0.8, Z)],
        "right_leg": [(0, Z), (0.15, (14, 0, 0)), (0.66, (14, 0, 0)), (0.8, Z)],
        "root@pos": [(0, Z), (0.15, (0, -0.8, -0.6)), (0.66, (0, -0.8, -1.2)), (0.8, Z)]}),
        extra=lambda d, t: flurry(d, t, (0.16, 0.34, 0.5)), title="Punch flurry")
    # special: Uno Dos Cientos - dash in, upright guard, then the hundred punches (piston arms) as he arrives
    def hundred(d, t):
        if t > 0.3:
            k = ramp(t, 0.3, 0.38)
            ph = 2 * math.pi * 9 * (t - 0.3)
            a, b = max(0.0, math.sin(ph)), max(0.0, math.sin(ph + math.pi))
            put(d, "right_arm", rot=(-52 * a * k, 6 * a * k, -20 * a * k))
            put(d, "left_arm", rot=(-52 * b * k, -6 * b * k, 20 * b * k))
            put(d, "body", rot=(0, 8 * (a - b) * k, 0))
    special = Move("attack.special", MOTION, merge({
        "right_arm": mo((-30, 0, 30), (-48, 0, 26)),
        "left_arm": mo((-30, 0, -30), (-52, 0, -26)),
        "body": mo((20, 0, 0), (16, 0, 0)),
        "head": mo((-14, 0, 0), (-12, 0, 0)),
    }, legs_m({"left_leg": (-10, 0, 0), "right_leg": (10, 0, 0), "root@pos": (0, -1.4, 0.6)},
              {"left_leg": (-30, 0, 0), "right_leg": (26, 0, 0), "root@pos": (0, -1.4, -2.4)})), extra=hundred,
        title="Uno Dos Cientos")
    # special2: Rugir del Dragon - right fist drawn far back at the hip, left arm guiding, deep stance, then the punch
    special2 = Move("attack.special2", CHANNEL, {
        "right_arm": ch((48, 0, 18), (-94, -4, -4), (-90, -4, -4), b=(56, 6, 20)),
        "left_arm": ch((-84, 20, -6), (24, 0, -20), (20, 0, -20), b=(-88, 24, -6)),
        "body": ch((6, 34, 0), (16, -30, 0), (14, -28, 0), b=(8, 40, 0)),
        "head": ch((-6, -30, 0), (-14, 26, 0), b=(-8, -36, 0)),
        "left_leg": ch((-30, 0, -14), (-36, 0, -10), b=(-32, 0, -14)),
        "right_leg": ch((26, 0, 14), (30, 0, 8), b=(28, 0, 14)),
        "root@pos": ch((0, -2.0, 0.6), (0, -2.0, -2.6), (0, -2.0, -2.4), b=(0, -2.4, 0.8)),
    }, extra=tremble("right_arm", 2.0, 0.4, 1.15, hz=13), title="Rugir del Dragon")
    # cast: the dragon fist chambered (a shorter draw, square stance), then punched out
    cast = Move("attack.cast", CHANNEL, {
        "right_arm": ch((-30, 0, 30), (-92, 0, -2), (-88, 0, -2)),
        "left_arm": ch((-60, 0, -24), (10, 0, -20)),
        "body": ch((10, 18, 0), (12, -16, 0)),
        "head": ch((-10, -16, 0), (-12, 14, 0)),
        "left_leg": ch((-14, 0, -8), (-20, 0, -8)), "right_leg": ch((12, 0, 8), (16, 0, 8)),
        "root@pos": ch((0, -1.2, 0), (0, -1.2, -1.0)),
    }, title="Dragon fist charge")
    return [strike, cast, special, special2]


FIGHTERS = {
    "soul_reaper": soul_reaper, "jidanbo": jidanbo, "arrancar": arrancar,
    "captain_soi_fon": soi_fon, "captain_byakuya": byakuya, "captain_hitsugaya": hitsugaya,
    "captain_kenpachi": kenpachi, "captain_yamamoto": yamamoto,
    "espada_grimmjow": lambda: grimmjow(False), "espada_grimmjow_released": lambda: grimmjow(True),
    "espada_nnoitra": lambda: nnoitra(False), "espada_nnoitra_released": lambda: nnoitra(True),
    "espada_ulquiorra": lambda: ulquiorra("sealed"), "espada_ulquiorra_released": lambda: ulquiorra("released"),
    "espada_ulquiorra_segunda": lambda: ulquiorra("segunda"),
    "espada_starrk": lambda: starrk(False), "espada_starrk_released": lambda: starrk(True),
    "privaron_dordoni": lambda: dordoni(False), "privaron_dordoni_released": lambda: dordoni(True),
    "privaron_cirucci": lambda: cirucci(False), "privaron_cirucci_released": lambda: cirucci(True),
    "privaron_gantenbainne": lambda: gantenbainne(False), "privaron_gantenbainne_released": lambda: gantenbainne(True),
}


def moves(mid):
    return FIGHTERS[mid]()


PROPS = {"captain_soi_fon": ("raikoben", "attack.special2")}     # prop bone, the one clip that shows it


def hide_props(m, mid, clips, skip_attacks=False):
    """Scale 0 on a prop bone in every clip but its own (one key at 0: held for the whole clip)."""
    prop = PROPS.get(mid)
    if not prop or not m.has(prop[0]):
        return clips
    for a in clips:
        if a.name == prop[1] or (skip_attacks and a.name.startswith("attack.")):
            continue
        a.key(prop[0], SCL, 0.0, (0, 0, 0))
    return clips


def load_rig(mid):
    p = os.path.join(geo.MODEL_DIR, mid + ".geo.json")
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8") as f:
        return Rig(json.load(f))


def carrier(m, mid, rig, mv):
    """The carry() wrapper for this NPC's prop, if it has one and the written model has the bone."""
    if rig is None:
        return None
    if mid == "captain_hitsugaya" and "hyorinmaru" in rig.bones:
        s = m.scale
        grip = tuple(HYORINMARU["grip"][i] * s[i] for i in range(3))
        hand = (-6.0 * s[0], 13.5 * s[1], 0.0)
        return carry(rig, "hyorinmaru", "right_arm", lambda w: _hand_rel(hand, grip, HYORINMARU["axis"], w),
                     mv.length, mv.cls, wrist_key=WRIST)
    if mid == "privaron_cirucci" and WHIP in rig.bones:
        return carry(rig, WHIP, "right_arm", rest_rel(rig, WHIP, "right_arm"), mv.length, mv.cls)
    return None


def _hand_rel(hand, grip, axis, wrist=0.0):
    """Matrix taking the carried bone's cube space into the right hand's rest space (a katana grip, see
    humanoid.katana: blade forward out of the fist, tilted -12; `wrist` adds to that tilt like the sword bone's rx)."""
    H = _M(t=np.array(hand, dtype=float)) @ _M(_rot_file((-12.0 + wrist, 0, 0)))
    a = np.array(axis, dtype=float)
    a /= np.linalg.norm(a)
    # blade axis -> -Z (forward out of the fist); keep the sword's flat facing sideways
    tgt = np.array([0.0, 0.0, -1.0])
    v = np.cross(a, tgt)
    c = float(a @ tgt)
    vx = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    R = np.eye(3) + vx + vx @ vx * (1 / (1 + c))
    return H @ _M(R) @ _M(t=-np.array(grip, dtype=float))


def build_clips(m, mid, rig="load"):
    """Anim clips (anims.Anim) for every attack of this NPC, secondary motion and rig scale applied."""
    if rig == "load":
        rig = load_rig(mid)
    out = []
    for mv in moves(mid):
        L = mv.length
        loop = "hold" if mv.cls == MOTION else False
        kind = {"attack.strike": "strike", "attack.cast": "cast"}.get(mv.name, "special")
        fn = finish(m, spec_fn(mv.spec, mv.extra), kind, L, loop)
        wrap = carrier(m, mid, rig, mv)
        if wrap:
            fn = wrap(fn)
        a = clip(m, mv.name, L, loop, fn)
        wrap_turns(a, "root")
        out.append(a)
    hook = m.params.get("anim_hook")
    if hook:
        out = hook(m, out)
    return hide_props(m, mid, out)


def wrap_turns(a, bone):
    """Keep a spinning bone's angles within one turn of rest: where the sampled angle passes a multiple of 360, a
    key 0.1 ms earlier carries the old turn and the key itself the new one, so GeckoLib never blends a whole turn
    back (at the end of the clip or into the next one) and the spin itself looks the same."""
    keys = a.data.get(bone, {}).get(ROT)
    if not keys:
        return
    ts = sorted(keys)
    out = {}
    prev_off = [0.0, 0.0, 0.0]
    for t in ts:
        v, e = keys[t]
        off = [360.0 * round(x / 360.0) for x in v]
        if off != prev_off and t > ts[0]:
            out[round(t - 0.0001, 4)] = (tuple(v[i] - prev_off[i] for i in range(3)), None)
        out[t] = (tuple(v[i] - off[i] for i in range(3)), e)
        prev_off = off
    a.data[bone][ROT] = out


def apply(m, anims, mid=None):
    """Replace/add this NPC's attack clips in a standard_set() result (used by generate_npcs.build)."""
    mid = mid or m.id
    if mid not in FIGHTERS:
        return anims
    new = build_clips(m, mid)
    names = {a.name for a in new}
    keep = hide_props(m, mid, [a for a in anims if a.name not in names])
    return keep + new


def table():
    """(file, animation, title, class, length, hit) for the report and the pose sheet."""
    rows = []
    for mid in ROSTER:
        for mv in moves(mid):
            rows.append((mid, mv.name, mv.title, mv.cls, mv.length, mv.hit, getattr(mv, "hit_alt", None)))
    return rows
