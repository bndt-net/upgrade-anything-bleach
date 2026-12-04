"""Shared helpers for the second-generation Hollow rework (Adjuchas, ordinary Hollows, Gillian variants, Vasto
Lordes, Plus). Builds on sculpt.py / anims2.py; adds nothing to their behaviour.

Geometry
  chain_bones(m, prefix, parent, pts, widths, mat)   bone chain prefix_1..n along pts (tails, necks, hair)
  paw(bone, c, sgn, mat, claw_mat, ...)              rounded paw with forward claws
  hoof(bone, c, w, h, d, mat)                        chamfered hoof
  eye_socket(bone, c, size, iris, yaw)               dark socket with a glowing iris (glowmask)

Animation (pose dict helpers, see anims2.put)
  sway(d, bones, t, L, amp, phase)                   travelling wave down a chain
  quad_gait(d, t, L, kind, ...)                      walk / trot / bound leg cycles for leg_front_* / leg_back_*
  biped_gait(d, t, L, ...)                           leg / arm swing for leg_* / arm_*
  ramp(t, a, b)                                      0..1 smooth ramp between times a and b
"""
import math

from geo import Mat
from sculpt import blob, limb, spike, rseg, oseg, glow_dot, lerp, vadd
from anims2 import put, wave


# ----------------------------------------------------------------------------- geometry
def chain_bones(m, prefix, parent, pts, widths, mat, heights=None, k=0.7, overlap=0.5, tip=True, mats=None,
                dens=1.0):
    """Bones prefix_1..n (n = len(pts) - 1), each pivoting at pts[i] and holding the segment to pts[i+1].
    The last segment is a tapered spike when tip=True. Returns the bone names."""
    heights = heights or widths
    names = []
    par = parent
    n = len(pts) - 1
    for i in range(n):
        b = m.bone("%s_%d" % (prefix, i + 1), par, pts[i])
        mt = mats[i] if mats else mat
        w, h = widths[min(i, len(widths) - 1)], heights[min(i, len(heights) - 1)]
        if tip and i == n - 1:
            spike(b, pts[i], pts[i + 1], w, mt, n=2, h0=h, dens=dens)
        else:
            rseg(b, pts[i], pts[i + 1], w, h, mt, k=k, overlap=overlap, dens=dens)
        names.append(b.name)
        par = b.name
    return names


def paw(bone, c, mat, claw_mat, w=3.0, h=1.6, d=3.4, claws=3, claw_len=1.6, claw_w=0.7, dens=1.0):
    """Rounded paw centred at c (bottom at c.y - h/2) with claws pointing forward and down."""
    blob(bone, c, (w / 2, h / 2, d / 2), mat, layers=2, ring=2, dens=dens)
    out = []
    for i in range(claws):
        dx = (i - (claws - 1) / 2) * (w / max(1, claws)) * 0.9
        base = (c[0] + dx, c[1] - h * 0.15, c[2] - d * 0.42)
        tip = (c[0] + dx * 1.1, c[1] - h / 2 + 0.05, c[2] - d * 0.42 - claw_len)
        out += spike(bone, base, tip, claw_w, claw_mat, n=1, dens=dens)
    return out


def hoof(bone, c, w, h, d, mat, dens=1.0):
    """Chamfered hoof: bottom-centre c."""
    x, y, z = c
    bone.cube((w, h * 0.7, d), bc=(x, y, z), mat=mat, dens=dens)
    bone.cube((w * 0.8, h, d * 0.8), bc=(x, y, z + d * 0.06), mat=mat, dens=dens)


def eye_socket(bone, c, size, iris, yaw=0.0, iris_frac=0.5, dark="#0b070d", depth=0.5, dens=2.5, roll=0.0):
    """Dark socket (two crossed cubes = rounded) with a glowing iris cube in front of it."""
    w, h = size
    dk = Mat(dark, style="flat")
    rot = (0, yaw, roll) if (yaw or roll) else None
    kw = dict(rot=rot, piv=c) if rot else {}
    bone.cube((w, h * 0.7, depth), c=c, mat=dk, dens=dens, **kw)
    bone.cube((w * 0.7, h, depth), c=c, mat=dk, dens=dens, **kw)
    ic = (c[0] - math.sin(math.radians(yaw)) * 0.2, c[1], c[2] - math.cos(math.radians(yaw)) * 0.2)
    kw = dict(rot=rot, piv=ic) if rot else {}
    bone.cube((max(0.4, w * iris_frac), max(0.4, h * iris_frac), 0.3), c=ic, mat=Mat(iris, style="flat"),
              dens=dens * 1.2, **kw).decal("all", glow_dot(iris, 0.7, 0.7))


# ----------------------------------------------------------------------------- animation
def ramp(t, a, b):
    if t <= a:
        return 0.0
    if t >= b:
        return 1.0
    f = (t - a) / (b - a)
    return 0.5 - 0.5 * math.cos(math.pi * f)


def sway(d, bones, t, L, amp=(0, 5, 0), phase=-0.1, grow=0.15, base=None, off=0.0):
    """Travelling wave down a chain; amp is the per-axis amplitude of bone 0, growing by `grow` per bone.
    base (optional) is a constant rotation added to every bone."""
    for i, b in enumerate(bones):
        s = wave(t, L, off + phase * i)
        g = 1 + grow * i
        v = (amp[0] * s * g, amp[1] * s * g, amp[2] * s * g)
        if base:
            v = (v[0] + base[0], v[1] + base[1], v[2] + base[2])
        put(d, b, rot=v)


GAITS = {
    # phase offsets (fraction of the cycle) per leg: front_left, front_right, back_left, back_right
    "walk": (0.25, 0.75, 0.0, 0.5),
    "trot": (0.0, 0.5, 0.5, 0.0),
    "bound": (0.0, 0.08, 0.5, 0.58),
}


def quad_gait(d, t, L, kind="walk", amp=26.0, knee=32.0, back_amp=None, back_knee=None, prefix="leg_"):
    """Legs named <prefix>front_left / _right, <prefix>back_left / _right (+ _lower). Front knees fold back
    (rx > 0 on the lower bone) while the leg swings forward; back hocks fold the other way."""
    back_amp = amp if back_amp is None else back_amp
    back_knee = knee if back_knee is None else back_knee
    ph = GAITS[kind]
    for (leg, p) in zip(("front_left", "front_right", "back_left", "back_right"), ph):
        s = wave(t, L, p)
        lift = max(0.0, wave(t, L, p + 0.25))        # lifting while swinging forward
        a = amp if leg.startswith("front") else back_amp
        k = knee if leg.startswith("front") else back_knee
        put(d, prefix + leg, rot=(-a * s, 0, 0))
        if leg.startswith("front"):
            put(d, prefix + leg + "_lower", rot=(k * lift, 0, 0))
        else:
            put(d, prefix + leg + "_lower", rot=(-k * lift, 0, 0))


def biped_gait(d, t, L, leg=26.0, knee=36.0, arm=12.0, elbow=8.0, arms=True):
    s = wave(t, L)
    put(d, "leg_left", rot=(-leg * s, 0, 0))
    put(d, "leg_right", rot=(leg * s, 0, 0))
    put(d, "leg_left_lower", rot=(max(0, knee * wave(t, L, -0.2)), 0, 0))
    put(d, "leg_right_lower", rot=(max(0, knee * wave(t, L, 0.3)), 0, 0))
    if arms:
        put(d, "arm_left", rot=(arm * s, 0, 0))
        put(d, "arm_right", rot=(-arm * s, 0, 0))
        put(d, "arm_left_lower", rot=(-elbow - elbow * max(0, s), 0, 0))
        put(d, "arm_right_lower", rot=(-elbow - elbow * max(0, -s), 0, 0))


def scale_model(m, f):
    """Scale every bone pivot, cube and locator of a built model about the origin (feet stay on the ground)."""
    def s3(v):
        return tuple(x * f for x in v)
    for b in m.bones.values():
        b.pivot = s3(b.pivot)
        b.locators = {k: s3(v) for k, v in b.locators.items()}
        for c in b.cubes:
            c.o, c.s = s3(c.o), s3(c.s)
            if c.piv is not None:
                c.piv = s3(c.piv)


# ----------------------------------------------------------------------------- lean humanoid (Vasto Lorde, Plus)
def humanoid2(m, skin, H=32.0, wide=1.0, female=False, shade=None, lower_leg=None, foot=None, claw_mat=None,
              hand_mat=None, fingers=True, dens=1.0):
    """Human-proportioned body (about 7 heads tall at H px to the top of the head) after the approved Vasto
    Ulquiorra build. Creates bones body, head (neck only - add the face), arm_*(_lower), leg_*(_lower).
    lower_leg / foot: optional materials for the shin from mid-calf down and the foot (fur, armour).
    Returns a dict of key points: hip, shoulder (y), neck, head_c (skull centre), head_r, wr_l/wr_r, ank."""
    s = H / 32.0
    w = s * wide
    shade = shade or skin
    lower_leg = lower_leg or skin
    foot = foot or lower_leg
    claw_mat = claw_mat or skin
    hand_mat = hand_mat or skin
    Y = lambda v: v * s
    hip_y, sh_y = Y(15.6), Y(25.0)
    for side, sgn in (("left", 1), ("right", -1)):
        hx = sgn * (1.75 if female else 1.65) * w
        hip, knee, ank = (hx, hip_y, 0.0), (sgn * 1.55 * w, Y(8.6), -0.25 * s), (sgn * 1.5 * w, Y(1.9), 0.35 * s)
        leg = m.bone("leg_" + side, "root", hip)
        tw = 3.3 if female else 3.1
        limb(leg, [hip, lerp(hip, knee, 0.45), knee], [tw * w, 2.7 * w, 2.0 * w], skin,
             heights=[3.3 * s, 2.8 * s, 2.1 * s], dens=dens)
        low = m.bone("leg_%s_lower" % side, "leg_" + side, knee)
        blob(low, knee, (1.05 * w, 0.9 * s, 1.1 * s), skin, layers=2, ring=2, dens=dens)
        mid = lerp(knee, ank, 0.4)
        limb(low, [knee, mid], [2.0 * w, 2.15 * w], skin, heights=[2.1 * s, 2.3 * s], dens=dens)
        limb(low, [mid, ank], [2.2 * w, 1.5 * w], lower_leg, heights=[2.4 * s, 1.6 * s], sub=2, dens=dens)
        limb(low, [ank, (sgn * 1.5 * w, Y(0.6), -1.6 * s)], [1.7 * w, 1.3 * w], foot, heights=[1.4 * s, 1.0 * s],
             dens=dens)
        for dx in (-0.55, 0.0, 0.55):
            spike(low, (sgn * 1.5 * w + dx * w, Y(0.6), -2.2 * s), (sgn * 1.5 * w + dx * 1.3 * w, 0.05, -3.4 * s),
                  0.5 * w, claw_mat, n=1, dens=dens)
    body = m.bone("body", "root", (0, hip_y, 0))
    blob(body, (0, Y(16.4), 0.1), ((3.4 if female else 3.2) * w, 2.0 * s, 1.95 * s), skin, layers=3, dens=dens)
    blob(body, (0, Y(19.2), 0.15), ((2.2 if female else 2.45) * w, 1.9 * s, 1.6 * s), skin, layers=2, ring=2, dens=dens)
    blob(body, (0, Y(22.9), 0.0), ((3.3 if female else 3.65) * w, 3.0 * s, 2.05 * s), skin, layers=4, dens=dens)
    for sx in (-1, 1):
        if female:
            blob(body, (sx * 1.3 * w, Y(23.0), -1.5 * s), (1.35 * w, 1.15 * s, 0.9 * s), skin, layers=2, ring=2,
                 dens=dens)
        else:
            blob(body, (sx * 1.35 * w, Y(23.5), -1.45 * s), (1.45 * w, 1.0 * s, 0.65 * s), skin, layers=2, ring=2,
                 dens=dens)
        rseg(body, (sx * 0.5 * w, Y(25.6), -1.3 * s), (sx * 3.5 * w, Y(25.7), -0.6 * s), 0.55 * s, 0.5 * s, shade,
             k=1.0, dens=dens)
        blob(body, (sx * 4.0 * w, Y(25.0), 0.0), (1.2 * w, 1.25 * s, 1.25 * s), skin, layers=2, ring=2, dens=dens)
    blob(body, (0, Y(25.2), 0.3), (2.8 * w, 1.0 * s, 1.6 * s), skin, layers=1, ring=2, dens=dens)
    out = {"hip": hip_y, "shoulder": sh_y, "s": s, "w": w}
    for side, sgn in (("left", 1), ("right", -1)):
        sh = (sgn * 4.1 * w, sh_y, 0.0)
        el = (sgn * 4.6 * w, Y(20.4), 0.25 * s)
        wr = (sgn * 4.9 * w, Y(16.3), -0.2 * s)
        arm = m.bone("arm_" + side, "body", sh)
        limb(arm, [sh, lerp(sh, el, 0.4), el], [2.0 * w, 1.85 * w, 1.45 * w], skin, sub=1, dens=dens)
        low = m.bone("arm_%s_lower" % side, "arm_" + side, el)
        limb(low, [el, lerp(el, wr, 0.35), wr], [1.5 * w, 1.5 * w, 1.05 * w], skin,
             heights=[1.5 * s, 1.6 * s, 1.0 * s], sub=1, dens=dens)
        if fingers:
            blob(low, (wr[0], wr[1] - 0.8 * s, wr[2]), (0.5 * w, 0.85 * s, 0.75 * s), hand_mat, layers=2, ring=2,
                 dens=dens * 1.5)
            for i, dz in enumerate((-0.6, -0.2, 0.2, 0.6)):
                L = (1.9 if i in (1, 2) else 1.6) * s
                b0 = (wr[0] + sgn * 0.05, wr[1] - 1.5 * s, wr[2] + dz * s)
                t0 = (wr[0] + sgn * 0.15, wr[1] - 1.5 * s - L, wr[2] + dz * 1.1 * s - 0.25 * s)
                oseg(low, b0, t0, 0.36 * w, 0.36 * s, hand_mat, overlap=0.15, dens=dens * 1.5)
                spike(low, t0, vadd(t0, (0, -0.55 * s, -0.15 * s)), 0.32 * w, claw_mat, n=1, dens=dens * 1.5)
            oseg(low, (wr[0] - sgn * 0.3, wr[1] - 0.9 * s, wr[2] - 0.7 * s),
                 (wr[0] - sgn * 0.45, wr[1] - 2.1 * s, wr[2] - 1.0 * s), 0.38 * w, 0.38 * s, hand_mat, dens=dens * 1.5)
        out["wr_" + side] = wr
        out["el_" + side] = el
    head = m.bone("head", "body", (0, Y(26.0), 0))
    limb(head, [(0, Y(25.3), 0.2 * s), (0, Y(28.0), 0.0)], [1.45 * w, 1.3 * w], skin, dens=dens)
    out["head_c"] = (0, Y(29.7), 0.05 * s)
    out["head_r"] = (2.0 * s, 2.3 * s, 2.15 * s)
    return out


def vasto_set(m, special, strike=None, cast=None, roar_fn=None, extra=None):
    """Lean-humanoid animation set (idle, walk, strike, cast, hurt, roar, die) shared by the Vasto Lordes; each
    mob passes its own attack.special clip (and may replace strike/cast). extra(d, t, clip_name) adds secondary
    motion (hair, cloak, tail) to every clip."""
    from anims2 import track, clip
    Z = (0, 0, 0)
    ex = extra or (lambda d, t, name: None)
    out = []

    L = 3.6

    def idle(t):
        d = {}
        b = wave(t, L)
        put(d, "body", rot=(0.8 * b, 1.5 * wave(t, L * 2), 0), pos=(0, 0.12 * b, 0))
        put(d, "head", rot=(-0.8 * b, -3 * wave(t, L * 2, 0.2), 0))
        put(d, "jaw", rot=(1 + 1 * b, 0, 0))
        for side, sg in (("left", 1), ("right", -1)):
            put(d, "arm_" + side, rot=(1.5 * wave(t, L, 0.1), 0, -sg * (2 + 0.8 * b)))
            put(d, "arm_%s_lower" % side, rot=(-6, 0, 0))
        ex(d, t, "misc.idle")
        return d
    out.append(clip(m, "misc.idle", L, True, idle, fps=10))

    Lw = 1.2

    def walk(t):
        d = {}
        biped_gait(d, t, Lw, leg=26, knee=38, arm=10, elbow=6)
        s, c = wave(t, Lw), wave(t, Lw, 0.25)
        put(d, "root", pos=(0, -0.35 * abs(s) + 0.15, 0))
        put(d, "body", rot=(2, 4 * s, 1.2 * c))
        put(d, "head", rot=(-2, -4 * s, -1.2 * c))
        ex(d, t, "move.walk")
        return d
    out.append(clip(m, "move.walk", Lw, True, walk))

    if strike is None:
        Ls = 0.7
        arm = track([(0, Z), (0.2, (-115, -20, 50), "out"), (0.36, (-55, 25, -45), "in"), (0.48, (-40, 15, -35), "out"),
                     (Ls, Z)])
        low = track([(0, Z), (0.2, (-55, 0, 0), "out"), (0.36, (-5, 0, 0), "in"), (Ls, Z)])
        bod = track([(0, Z), (0.2, (-3, 20, 0), "out"), (0.36, (8, -24, 0), "in"), (Ls, Z)])

        def strike_fn(t):
            d = {}
            put(d, "arm_right", rot=arm(t))
            put(d, "arm_right_lower", rot=low(t))
            put(d, "body", rot=bod(t))
            put(d, "head", rot=(0, -bod(t)[1] * 0.6, 0))
            put(d, "arm_left", rot=(10, 0, -8))
            put(d, "leg_left", rot=(-16 * min(1, t / 0.36) * (1 - ramp(t, 0.5, Ls)), 0, 0))
            put(d, "leg_right", rot=(10 * min(1, t / 0.36) * (1 - ramp(t, 0.5, Ls)), 0, 0))
            ex(d, t, "attack.strike")
            return d
        out.append(clip(m, "attack.strike", Ls, False, strike_fn))
    else:
        out.append(strike)

    if cast is None:
        Lc = 1.5
        hd = track([(0, Z), (0.35, (-14, 0, 0), "out"), (1.1, (-15, 0, 0)), (1.25, (6, 0, 0), "out"), (Lc, Z)])
        jw = track([(0, (1, 0, 0)), (0.35, (28, 0, 0), "out"), (1.1, (30, 0, 0)), (1.25, (34, 0, 0)), (Lc, (1, 0, 0))])
        arms = track([(0, Z), (0.35, (-25, 0, 30), "out"), (1.1, (-26, 0, 32)), (Lc, Z)])

        def cast_fn(t):
            d = {}
            tr = 0.5 * math.sin(t * 55) if 0.4 < t < 1.1 else 0
            put(d, "head", rot=(hd(t)[0] + tr, tr, 0))
            put(d, "jaw", rot=jw(t))
            put(d, "body", rot=(-hd(t)[0] * 0.25, 0, 0))
            a = arms(t)
            put(d, "arm_left", rot=(a[0], 0, -a[2]))
            put(d, "arm_right", rot=(a[0], 0, a[2]))
            ex(d, t, "attack.cast")
            return d
        out.append(clip(m, "attack.cast", Lc, False, cast_fn))
    else:
        out.append(cast)

    out.append(special)

    Lh = 0.4
    f = track([(0, (0,)), (0.1, (1,), "out"), (Lh, (0,))])

    def hurt(t):
        k = f(t)[0]
        d = {}
        put(d, "body", rot=(-8 * k, 6 * k, 0))
        put(d, "head", rot=(-10 * k, 8 * k, 0))
        put(d, "jaw", rot=(1 + 15 * k, 0, 0))
        put(d, "arm_left", rot=(-14 * k, 0, -8 * k))
        put(d, "arm_right", rot=(-14 * k, 0, 8 * k))
        put(d, "root", pos=(0, 0, 0.9 * k))
        ex(d, t, "misc.hurt")
        return d
    out.append(clip(m, "misc.hurt", Lh, False, hurt))

    Lr = 2.0
    k_ = track([(0, (0,)), (0.45, (1,), "out"), (1.5, (1,)), (Lr, (0,))])

    def roar(t):
        d = {}
        k = k_(t)[0]
        tr = 0.5 * math.sin(t * 45) * k
        put(d, "head", rot=(-24 * k + tr, 0, tr))
        put(d, "jaw", rot=(1 + 38 * k, 0, 0))
        put(d, "body", rot=(-7 * k, 0, 0))
        put(d, "arm_left", rot=(-25 * k, 0, -55 * k))
        put(d, "arm_right", rot=(-25 * k, 0, 55 * k))
        put(d, "arm_left_lower", rot=(-25 * k, 0, 0))
        put(d, "arm_right_lower", rot=(-25 * k, 0, 0))
        if roar_fn:
            roar_fn(d, t, k)
        ex(d, t, "misc.roar")
        return d
    out.append(clip(m, "misc.roar", Lr, False, roar))

    Ld = 2.0
    bod = track([(0, Z), (0.4, (-10, 0, 4), "out"), (1.0, (10, 0, 0)), (1.6, (70, 0, 0), "in"), (Ld, (66, 0, 0), "bounce")])
    hd = track([(0, Z), (0.4, (-15, 8, 0), "out"), (1.2, (12, 0, 0)), (Ld, (20, 0, 12), "bounce")])
    legs = track([(0, Z), (0.4, (-8, 0, 0)), (1.0, (-70, 0, 0), "in"), (Ld, (-85, 0, 0), "out")])
    legl = track([(0, Z), (1.0, (100, 0, 0), "in"), (Ld, (110, 0, 0), "out")])
    k0 = 5.5 * m.params.get("hs", 1.0)
    rp = track([(0, Z), (1.0, (0, -k0, 0), "in"), (Ld, (0, -k0 - 2.0, -1), "bounce")])
    arms = track([(0, Z), (0.4, (-30, 0, 20), "out"), (1.2, (0, 0, 5)), (1.6, (-60, 0, 15), "in"), (Ld, (-65, 0, 18))])

    def die(t):
        d = {}
        put(d, "body", rot=bod(t))
        put(d, "head", rot=hd(t))
        put(d, "jaw", rot=(1 + 25 * ramp(t, 0, 0.4), 0, 0))
        put(d, "leg_left", rot=legs(t))
        put(d, "leg_right", rot=(legs(t)[0] + 6, 0, 0))
        put(d, "leg_left_lower", rot=legl(t))
        put(d, "leg_right_lower", rot=legl(t))
        put(d, "root", pos=rp(t))
        a = arms(t)
        put(d, "arm_left", rot=(a[0], 0, -a[2]))
        put(d, "arm_right", rot=(a[0], 0, a[2]))
        ex(d, t, "misc.die")
        return d
    out.append(clip(m, "misc.die", Ld, "hold", die))
    return out
