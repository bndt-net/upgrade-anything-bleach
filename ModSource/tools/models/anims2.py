"""Animation helpers for the second-generation models: keyed tracks evaluated as functions of time,
sampled into GeckoLib keyframes (via anims.Anim), plus follow-through for chains.

Sign conventions are the ones in geo.py / anims.py (file space, degrees):
  rx < 0 swings a hanging limb forward/up; rx > 0 leans a torso/head forward, opens a jaw, bends a knee back.
  ry > 0 turns toward the mob's right.   rz < 0 raises the LEFT (+X) arm/wing; rz > 0 raises the RIGHT.

Usage in a mob module:
    T = track([(0, (0,0,0)), (0.3, (-120,0,10), "out"), (0.5, (20,0,0), "in"), (0.9, (0,0,0))])
    def fn(t): d = {}; put(d, "arm_right", rot=T(t)); return d
    clip(m, "attack.strike", 0.9, False, fn)
"""
import math

from anims import Anim, ROT, POS, SCL, S

EASE = {
    "lin": lambda f: f,
    "io": lambda f: 0.5 - 0.5 * math.cos(math.pi * f),
    "in": lambda f: f * f * f,
    "out": lambda f: 1 - (1 - f) ** 3,
    "back": lambda f: 1 + 2.4 * (f - 1) ** 3 + 1.4 * (f - 1) ** 2,     # overshoot then settle
    "bounce": lambda f: 1 - abs(math.cos(f * math.pi * 2.5)) * (1 - f) ** 2,
}


def track(keys, default="io"):
    """keys: list of (t, vec) or (t, vec, ease); the ease belongs to the span ending at that key.
    Returns f(t) -> tuple. Before the first key the first value is held, after the last the last."""
    ks = []
    for k in keys:
        ks.append((float(k[0]), tuple(float(x) for x in k[1]), k[2] if len(k) > 2 else default))
    ks.sort(key=lambda k: k[0])

    def f(t):
        if t <= ks[0][0]:
            return ks[0][1]
        for i in range(len(ks) - 1):
            t0, v0, _ = ks[i]
            t1, v1, e = ks[i + 1]
            if t <= t1:
                u = 0.0 if t1 == t0 else (t - t0) / (t1 - t0)
                u = EASE[e](u)
                return tuple(v0[j] + (v1[j] - v0[j]) * u for j in range(len(v0)))
        return ks[-1][1]
    return f


def put(d, bone, rot=None, pos=None, scl=None):
    """Add rotation/position (summed) and scale (multiplied) to the pose dict d."""
    for ch, vec in ((ROT, rot), (POS, pos)):
        if vec is None:
            continue
        cur = d.setdefault(bone, {}).get(ch)
        d[bone][ch] = list(vec) if cur is None else [cur[i] + vec[i] for i in range(3)]
    if scl is not None:
        cur = d.setdefault(bone, {}).get(SCL)
        d[bone][SCL] = list(scl) if cur is None else [cur[i] * scl[i] for i in range(3)]


def follow(d, bones, src, t, lag=0.06, gain=1.0, grow=0.25, t0=None):
    """Follow-through: bone i takes src(t - lag*(i+1)) scaled by gain*(1 + grow*i). src(t) -> (rx, ry, rz).
    t0 clamps the delayed time (one-shot clips start from rest)."""
    for i, b in enumerate(bones):
        tt = t - lag * (i + 1)
        if t0 is not None:
            tt = max(t0, tt)
        v = src(tt)
        g = gain * (1 + grow * i)
        put(d, b, rot=(v[0] * g, v[1] * g, v[2] * g))


def clip(m, name, length, loop, fn, fps=20):
    """Sample fn(t) -> {bone: {channel: vec}} into an Anim. loop: True, False or 'hold'."""
    a = Anim(m, name, length, loop)
    steps = max(6, int(round(length * fps)))
    a.sample(fn, steps)
    return a


def wave(t, period, phase=0.0):
    return S(t, period, phase)
