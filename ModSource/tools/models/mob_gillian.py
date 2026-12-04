"""Gillian (second generation): the Menos Grande silhouette.

A towering black cloak that hangs from narrow shoulders and widens steadily to the ground (stepped rings of
cubes, folds as vertical ridges), no visible legs, only the tips of pointed white feet under the hem; long thin
arms with big white hands; a ring of white spikes round the neck; a small white mask with a long pointed nose
and a hollow gaze.
Hitbox 4.0 x 10.0 blocks (64 x 160 px).
Bones: root, body (upper cloak, arms, head), cloak_1 (middle of the cloak, child of root), cloak_2 (hem, child
of cloak_1), head, jaw, cero, arm_*(_lower), leg_* / leg_*_lower (hidden stubs: only the feet have cubes).
"""
import math

from geo import Model
from parts import hole, cero_marker
from registry import mob
from sculpt import blob, limb, spike, rseg, oseg, smat, plate, vadd, vmul, vnorm, lerp
from anims2 import track, put, clip, follow, wave

TOP = 126.0           # shoulder line, where the cloak starts


def cloak_r(y):
    """Cloak half-width (x) at height y: narrow shoulders, widening steadily to a bell at the hem."""
    f = max(0.0, (TOP - y) / TOP)
    return 13.0 + 19.0 * f ** 1.35


ZK = 0.84             # the cloak is a little shallower front-to-back than wide


@mob("gillian")
def gillian():
    m = Model("gillian", density=0.6, tex_max=512, rig="giant")
    cloak = smat(m, "cloak", "#211e27", light="#47424f", dark="#110f15", edge="#060508", style="robe",
                 ao=0.2, hgrad=0.10)
    fold = smat(m, "fold", "#252229", light="#433e4d", dark="#151319", edge="#08070a", style="robe", ao=0.15)
    white = smat(m, "white", "#ece9df", light="#fbfaf4", dark="#c7c2b4", edge="#8c857a", style="ivory")
    mask = smat(m, "mask", "#e9e5d8", light="#fbf9f1", dark="#c2bcae", edge="#837c72", style="ivory",
                ao=0.06, hl=0.04, curve=0.05)
    dark = m.mat("dark", "#07050a", style="flat")
    mouth = m.mat("mouth", "#1c0c10", style="flat")

    body = m.bone("body", "root", (0, 84.0, 0))
    c1 = m.bone("cloak_1", "root", (0, 84.0, 0))
    c2 = m.bone("cloak_2", "cloak_1", (0, 42.0, 0))

    # ------------------------------------------------------------------ the cloak: stepped rings + folds
    def rings(bone, y0, y1, n, overlap=0.0):
        for i in range(n):
            a = y0 + (y1 - y0) * i / n
            b = y0 + (y1 - y0) * (i + 1) / n + overlap
            r = cloak_r(a + 0.35 * (b - a))
            lo = a if not (bone is c2 and i == 0) else 1.4
            for k, (ax, az) in enumerate(((1.0, 0.56), (0.56, 1.0), (0.86, 0.86))):
                e = 0.15 * k
                bone.cube((2 * r * ax, b - lo - 2 * e, 2 * r * ZK * az), o=(-r * ax, lo + e, -r * ZK * az), mat=cloak,
                          hide=() if (bone is c2 and i == 0) else ("down",))

    rings(body, 84.0, TOP, 6, overlap=0.0)
    rings(c1, 42.0, 84.0, 6, overlap=1.0)
    rings(c2, 0.0, 42.0, 6, overlap=1.0)
    nf = 16
    for k in range(nf):
        lam = 2 * math.pi * (k + 0.5) / nf
        sx, sz = math.sin(lam), -math.cos(lam)

        def sp(y, out=0.5):
            r = cloak_r(y) + out
            return (r * sx, y, r * ZK * sz)
        wid = 3.2 + 1.2 * (k % 2)
        for bone, ya, yb in ((body, TOP - 6, 84.0), (c1, 85.0, 42.0), (c2, 43.0, 0.0)):
            grow = (cloak_r(yb) / 20.0)
            out = 0.9 if k % 2 else 0.4
            oseg(bone, sp(ya, out * 0.6), sp(yb, out), wid * max(0.8, grow), 2.6, fold, overlap=0.6)

    # ------------------------------------------------------------------ shoulders, hole, spike collar
    blob(body, (0, 124.0, 0), (14.0, 6.0, 12.0), cloak, layers=3)
    hole(body, (0, 110.0, -cloak_r(110) * ZK - 0.6), (7.0, 7.0), "north", rim_mat=fold, rim=1.2, depth=1.2)
    blob(body, (0, 130.5, 0.5), (11.5, 2.4, 10.5), white, layers=2, ring=3, dens=1.4)
    ns = 14
    for k in range(ns):
        lam = 2 * math.pi * (k + 0.5) / ns
        d = (math.sin(lam), 0, -math.cos(lam))
        base = (10.0 * d[0], 130.0, 10.0 * d[2] + 0.5)
        L = 12.0 if k % 2 == 0 else 8.0
        dirv = vnorm((d[0], 0.95, d[2]))
        spike(body, base, vadd(base, vmul(dirv, L)), 3.4 if k % 2 == 0 else 2.6, white, n=2, dens=1.4)

    # ------------------------------------------------------------------ arms: long, thin, big white hands
    for side, sgn in (("left", 1), ("right", -1)):
        sh = (sgn * 13.0, 123.0, 0.0)
        el = (sgn * 19.0, 94.0, -1.5)
        wr = (sgn * 24.5, 64.0, -3.0)
        arm = m.bone("arm_" + side, "body", sh)
        blob(arm, (sgn * 14.0, 121.0, 0), (4.6, 4.6, 4.6), cloak, layers=2, ring=2)
        limb(arm, [sh, el], [8.0, 6.6], cloak, sub=2)
        low = m.bone("arm_%s_lower" % side, "arm_" + side, el)
        limb(low, [el, wr], [6.6, 5.2], cloak, sub=2)
        blob(low, (wr[0], 64.5, wr[2]), (4.2, 2.6, 4.2), fold, layers=2, ring=2)          # cuff
        blob(low, (wr[0] + sgn * 0.4, 57.0, -3.0), (3.6, 6.4, 6.0), white, layers=3, ring=2, dens=1.3)   # palm
        for i, dz in enumerate((-4.2, -1.4, 1.4, 4.2)):
            L = 16.0 if i in (1, 2) else 13.0
            b0 = (wr[0] + sgn * 0.4, 52.0, -3.0 + dz)
            spike(low, b0, (wr[0] + sgn * 1.6, 52.0 - L, -3.0 + dz * 1.15 - 2.0), 2.8, white, w1=1.0, n=3,
                  bend=(sgn * 0.8, 0, -1.2), dens=1.3)
        spike(low, (wr[0] - sgn * 2.4, 56.0, -7.5), (wr[0] - sgn * 3.4, 45.0, -11.5), 2.6, white, w1=1.0, n=2,
              dens=1.3)

    # ------------------------------------------------------------------ hidden leg stubs; feet peek under the hem
    for side, sgn in (("left", 1), ("right", -1)):
        x = sgn * 9.0
        m.bone("leg_" + side, "root", (x, 64.0, -2.0))
        low = m.bone("leg_%s_lower" % side, "leg_" + side, (x, 32.0, -2.0))
        spike(low, (x, 2.8, -14.0), (x + sgn * 2.5, 0.9, -42.0), 8.5, white, w1=1.2, h0=5.6, n=3,
              bend=(0, 0.8, 0), dens=1.2)

    # ------------------------------------------------------------------ head: black hood, small white mask
    head = m.bone("head", "body", (0, 132.0, 0))
    blob(head, (0, 146.0, 1.5), (12.0, 14.0, 11.5), cloak, layers=6)
    plate(head, (0, 145.0, -10.4), 20.0, 21.0, 3.4, mask, layers=7, bulge=1.6, dens=1.5)
    for sx in (-1, 1):
        ec = (sx * 4.8, 149.2, -13.6)
        for (a, b) in ((3.6, 2.2), (2.4, 3.0)):
            head.cube((a, b, 1.0), c=ec, mat=dark, dens=1.5)                              # small dark eye holes
        rseg(head, (sx * 1.5, 152.4, -14.2), (sx * 8.2, 151.4, -12.6), 2.4, 1.8, mask, k=0.75, dens=1.5)  # brow
        rseg(head, (sx * 9.2, 150.0, -11.5), (sx * 8.0, 139.0, -11.0), 1.6, 3.6, mask, k=1.0, dens=1.5)    # cheek
    # the long pointed nose: a ridge down from the brow, then a thick beak projecting forward and drooping to a
    # point - the Gillian's signature, built thick enough to read from far away and from the side
    rseg(head, (0, 153.0, -14.0), (0, 145.5, -14.6), 3.4, 2.4, mask, k=0.8, dens=1.5)
    spike(head, (0, 145.6, -13.0), (0, 134.5, -44.0), 7.0, mask, w1=0.9, h0=6.0, n=5, bend=(0, 3.2, 0), dens=1.5)
    # mouth: a dark slit with small upper teeth
    oseg(head, (-6.0, 138.2, -13.3), (6.0, 138.2, -13.3), 1.0, 2.4, mouth, dens=2.0)
    for i in range(8):
        x = -5.25 + 1.5 * i
        spike(head, (x, 139.2, -13.7), (x, 137.4, -13.9), 1.1, mask, w1=0.4, n=1, dens=2.0)
    jaw = m.bone("jaw", "head", (0, 138.5, -5.0))
    plate(jaw, (0, 135.0, -10.6), 15.0, 5.4, 3.0, mask, layers=3, bulge=1.0, dens=1.5)
    for i in range(7):
        x = -4.5 + 1.5 * i
        spike(jaw, (x, 136.8, -13.4), (x, 138.4, -13.6), 1.1, mask, w1=0.4, n=1, dens=2.0)
    cero_marker(m, "jaw", (0, 137.5, -18.0))

    m.params.update(anims=gillian_anims)
    return m


# ============================================================================= animations
def gillian_anims(m):
    out = []
    Z = (0, 0, 0)
    cl = ["cloak_1", "cloak_2"]

    # ---- idle: slow sway of the whole tower, the hem lagging behind, head turning slowly
    L = 4.8

    def idle(t):
        d = {}
        s, c = wave(t, L), wave(t, L, 0.25)
        put(d, "body", rot=(1.0 * c, 2.0 * wave(t, L * 2), 1.6 * s))
        put(d, "cloak_1", rot=(0.6 * wave(t, L, 0.15), 0, 0.8 * wave(t, L, -0.1)))
        put(d, "cloak_2", rot=(0.8 * wave(t, L, 0.05), 0, 1.4 * wave(t, L, -0.22)))
        put(d, "head", rot=(-1.2 * c, 5 * wave(t, L * 2, 0.15), -1.0 * s))
        put(d, "jaw", rot=(2 + 2 * wave(t, L, 0.3), 0, 0))
        for side, sg in (("left", 1), ("right", -1)):
            put(d, "arm_" + side, rot=(2.5 * wave(t, L, 0.1 + 0.1 * sg), 0, -sg * (1.5 + 1.2 * s * sg)))
            put(d, "arm_%s_lower" % side, rot=(-5 - 2 * wave(t, L, 0.2), 0, 0))
        return d
    out.append(clip(m, "misc.idle", L, True, idle, fps=8))

    # ---- walk: slow lumbering glide; feet step out under the hem, cloak swings with lag
    L = 2.4

    def walk(t):
        d = {}
        s, c = wave(t, L), wave(t, L, 0.25)
        put(d, "leg_left", rot=(-14 * s, 0, 0))
        put(d, "leg_right", rot=(14 * s, 0, 0))
        put(d, "leg_left_lower", rot=(max(0, 10 * wave(t, L, -0.2)), 0, 0))
        put(d, "leg_right_lower", rot=(max(0, 10 * wave(t, L, 0.3)), 0, 0))
        put(d, "root", pos=(0, -0.8 * abs(s) + 0.4, 0))
        put(d, "body", rot=(2.5, 4 * s, 3 * c))
        put(d, "cloak_1", rot=(1.5 + 1.0 * wave(t, L / 2, -0.1), 0, 2.0 * wave(t, L, 0.15)))
        put(d, "cloak_2", rot=(1.5 * wave(t, L / 2, -0.25), 0, 3.0 * wave(t, L, 0.05)))
        put(d, "head", rot=(-2, -4 * s, -2 * c))
        put(d, "arm_left", rot=(10 * s, 0, -2))
        put(d, "arm_right", rot=(-10 * s, 0, 2))
        put(d, "arm_left_lower", rot=(-6 - 6 * max(0, s), 0, 0))
        put(d, "arm_right_lower", rot=(-6 - 6 * max(0, -s), 0, 0))
        return d
    out.append(clip(m, "move.walk", L, True, walk, fps=12))

    # ---- strike: a slow, heavy backhand sweep with the right hand
    L = 1.4
    arm = track([(0, Z), (0.5, (-70, -10, 55), "out"), (0.8, (-75, 10, -40), "in"), (1.0, (-40, 0, -30), "out"),
                 (L, Z)])
    low = track([(0, Z), (0.5, (-40, 0, 0), "out"), (0.8, (-10, 0, 0), "in"), (L, Z)])
    bod = track([(0, Z), (0.5, (-3, 14, 0), "out"), (0.8, (5, -16, 0), "in"), (L, Z)])

    def strike(t):
        d = {}
        put(d, "arm_right", rot=arm(t))
        put(d, "arm_right_lower", rot=low(t))
        put(d, "body", rot=bod(t))
        put(d, "head", rot=(0, -bod(t)[1] * 0.5, 0))
        put(d, "jaw", rot=(2 + 12 * min(1, t / 0.6), 0, 0))
        follow(d, cl, lambda tt: (0, bod(tt)[1] * 0.25, -bod(tt)[1] * 0.12), t, lag=0.12, gain=0.8, t0=0)
        return d
    out.append(clip(m, "attack.strike", L, False, strike))

    # ---- cast: the Cero gathers at the open mouth (the nose rises a little), held, then fired
    L = 1.8
    hd = track([(0, Z), (0.4, (-12, 0, 0), "out"), (1.3, (-14, 0, 0)), (1.45, (6, 0, 0), "out"), (L, Z)])
    jw = track([(0, (2, 0, 0)), (0.4, (30, 0, 0), "out"), (1.3, (32, 0, 0)), (1.45, (38, 0, 0)), (L, (2, 0, 0))])
    bod = track([(0, Z), (0.4, (4, 0, 0)), (1.3, (5, 0, 0)), (1.45, (-4, 0, 0), "out"), (L, Z)])
    arms = track([(0, Z), (0.4, (-20, 0, 14), "out"), (1.3, (-22, 0, 16)), (L, Z)])

    def cast(t):
        d = {}
        tr = 0.6 * math.sin(t * 40) if 0.45 < t < 1.3 else 0
        put(d, "head", rot=vadd(hd(t), (tr, 0, tr)))
        put(d, "jaw", rot=jw(t))
        put(d, "body", rot=bod(t))
        a = arms(t)
        put(d, "arm_left", rot=(a[0], 0, -a[2]))
        put(d, "arm_right", rot=(a[0], 0, a[2]))
        follow(d, cl, lambda tt: (-bod(tt)[0] * 0.4, 0, 0), t, lag=0.15, gain=1.0, t0=0)
        return d
    out.append(clip(m, "attack.cast", L, False, cast))

    # ---- special: the slow stomp - leans back, lifts a foot under the cloak, slams it down; hem flares
    L = 2.0
    leg = track([(0, Z), (0.7, (-26, 0, 0), "out"), (0.95, (-28, 0, 0)), (1.12, (4, 0, 0), "in"), (L, Z)])
    legl = track([(0, Z), (0.7, (24, 0, 0), "out"), (1.12, (0, 0, 0), "in"), (L, Z)])
    bod = track([(0, Z), (0.7, (-6, 0, -3), "out"), (1.12, (7, 0, 2), "in"), (1.4, (5, 0, 1)), (L, Z)])
    rp = track([(0, Z), (0.7, (0, 2.0, 0), "out"), (1.12, (0, -1.5, -6), "in"), (1.35, (0, -0.5, -6)), (L, (0, 0, 0))])
    flare = track([(0, (1, 1, 1)), (1.1, (1, 1, 1)), (1.2, (1.08, 0.94, 1.08), "out"), (1.45, (0.98, 1.01, 0.98)),
                   (1.7, (1, 1, 1))])
    arms = track([(0, Z), (0.7, (-40, 0, 30), "out"), (1.12, (10, 0, 6), "in"), (L, Z)])

    def special(t):
        d = {}
        put(d, "leg_left", rot=leg(t))
        put(d, "leg_left_lower", rot=legl(t))
        put(d, "body", rot=bod(t))
        put(d, "root", pos=rp(t))
        put(d, "cloak_2", scl=flare(t))
        follow(d, cl, lambda tt: (-bod(tt)[0] * 0.5 + leg(tt)[0] * 0.08, 0, -bod(tt)[2] * 0.5), t, lag=0.12,
               gain=1.0, t0=0)
        a = arms(t)
        put(d, "arm_left", rot=(a[0], 0, -a[2]))
        put(d, "arm_right", rot=(a[0], 0, a[2]))
        put(d, "head", rot=(-bod(t)[0] * 0.6, 0, 0))
        put(d, "jaw", rot=(2 + 20 * max(0, min(1, (t - 0.9) / 0.25)) * (1 - max(0, min(1, (t - 1.5) / 0.4))), 0, 0))
        return d
    out.append(clip(m, "attack.special", L, False, special))

    # ---- hurt: the tower shudders and leans back
    L = 0.6
    f = track([(0, (0,)), (0.15, (1,), "out"), (L, (0,))])

    def hurt(t):
        k = f(t)[0]
        d = {}
        put(d, "body", rot=(-5 * k, 3 * k, 2 * k))
        put(d, "head", rot=(-10 * k, 8 * k, 0))
        put(d, "jaw", rot=(2 + 15 * k, 0, 0))
        put(d, "arm_left", rot=(-12 * k, 0, -6 * k))
        put(d, "arm_right", rot=(-12 * k, 0, 6 * k))
        follow(d, cl, lambda tt: (4 * f(tt)[0], 0, -2 * f(tt)[0]), t, lag=0.08, gain=0.8, t0=0)
        return d
    out.append(clip(m, "misc.hurt", L, False, hurt))

    # ---- roar: head thrown back, mask open, long arms spread wide
    L = 2.2
    hd = track([(0, Z), (0.5, (-28, 0, 0), "out"), (1.6, (-30, 0, 0)), (L, Z)])
    jw = track([(0, (2, 0, 0)), (0.5, (42, 0, 0), "out"), (1.6, (44, 0, 0)), (L, (2, 0, 0))])
    arms = track([(0, Z), (0.5, (-35, 0, 40), "out"), (1.6, (-38, 0, 44)), (L, Z)])
    bod = track([(0, Z), (0.5, (-6, 0, 0), "out"), (1.6, (-7, 0, 0)), (L, Z)])

    def roar(t):
        d = {}
        tr = 0.8 * math.sin(t * 45) if 0.5 < t < 1.6 else 0
        put(d, "head", rot=vadd(hd(t), (tr, tr, 0)))
        put(d, "jaw", rot=jw(t))
        put(d, "body", rot=bod(t))
        a = arms(t)
        put(d, "arm_left", rot=(a[0], 0, -a[2]))
        put(d, "arm_right", rot=(a[0], 0, a[2]))
        put(d, "arm_left_lower", rot=(-15 * a[2] / 44, 0, 0))
        put(d, "arm_right_lower", rot=(-15 * a[2] / 44, 0, 0))
        follow(d, cl, lambda tt: (-bod(tt)[0] * 0.4, 0, 0), t, lag=0.15, gain=1.0, t0=0)
        return d
    out.append(clip(m, "misc.roar", L, False, roar))

    # ---- die: sways, buckles and topples forward like a felled tower
    L = 2.6
    rr = track([(0, Z), (0.6, (-4, 0, 3), "out"), (1.2, (8, 0, -2), "in"), (2.2, (86, 0, -4), "in"),
                (L, (83, 0, -4), "bounce")])
    hd = track([(0, Z), (0.6, (-20, 0, 0), "out"), (1.4, (5, 0, 0)), (L, (20, 0, 10))])
    jw = track([(0, (2, 0, 0)), (0.6, (40, 0, 0), "out"), (L, (25, 0, 0))])
    arms = track([(0, Z), (0.6, (-50, 0, 30), "out"), (1.4, (-30, 0, 10)), (2.2, (-140, 0, 20), "in"),
                  (L, (-150, 0, 25), "bounce")])

    def die(t):
        d = {}
        put(d, "root", rot=rr(t))
        put(d, "head", rot=hd(t))
        put(d, "jaw", rot=jw(t))
        a = arms(t)
        put(d, "arm_left", rot=(a[0], 0, -a[2]))
        put(d, "arm_right", rot=(a[0] + 10, 0, a[2]))
        follow(d, cl, lambda tt: (-rr(tt)[0] * 0.08, 0, rr(tt)[2] * 0.5), t, lag=0.15, gain=1.0, t0=0)
        return d
    out.append(clip(m, "misc.die", L, "hold", die, fps=12))
    return out
