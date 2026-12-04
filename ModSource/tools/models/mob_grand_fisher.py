"""Grand Fisher (second generation): a round, hamster-shaped mass of shaggy brown fur.

Fur is geometry: a round core covered in rows of overlapping tapered tufts and a hanging fringe.
Almost no neck; a big round white mask with a wide flat-toothed grin and narrow eyes; thick arms half
hidden in fur; short bird-like clawed feet; hair tendrils on the back; the lure (a small human-shaped
decoy) dangling from a stalk on the head.
Hitbox 2.8 x 2.8 blocks (44.8 px). Bones: root, body, head, jaw, cero, arm_*(_lower), leg_*(_lower),
tendril_a..d_1..5, lure_1..3, lure_4 (the decoy).
"""
import math

from geo import Model, Mat, h01
from parts import hole, cero_marker
from registry import mob
from sculpt import blob, limb, spike, rseg, oseg, smat, glow_dot, plate, curve, vadd, vsub, vmul, vnorm, lerp
from anims2 import track, put, clip, follow, wave

EYE = "#ffd23a"
C = (0.0, 22.5, 1.0)          # centre of the fur mass
R = (18.5, 17.0, 16.5)        # its radii


def surf(phi, lam, extra=0.0):
    """Point and outward normal on the fur ellipsoid. phi from the top (deg), lam around (0 = front, 90 = left)."""
    p, l = math.radians(phi), math.radians(lam)
    n = (math.sin(p) * math.sin(l), math.cos(p), -math.sin(p) * math.cos(l))
    pt = (C[0] + (R[0] + extra) * n[0], C[1] + (R[1] + extra) * n[1], C[2] + (R[2] + extra) * n[2])
    nn = vnorm((n[0] / R[0], n[1] / R[1], n[2] / R[2]))
    return pt, nn


def tuft(bone, p, nrm, L, w, mat, droop=1.0, out=0.55, thick=1.6):
    """One lock of fur: starts just under the surface, hangs down and away from it, tapering to a point."""
    dn = vnorm(vadd(vmul((0, -1, 0), droop), vmul(nrm, out)))
    base = vsub(p, vmul(nrm, 0.8))
    mid = vadd(base, vmul(dn, L * 0.55))
    tip = vadd(base, vmul(dn, L))
    oseg(bone, base, mid, w, thick, mat, overlap=0.3)
    oseg(bone, mid, tip, w * 0.55, thick * 0.8, mat)


@mob("grand_fisher")
def grand_fisher():
    m = Model("grand_fisher", density=1.3, tex_max=512, rig="biped")
    furs = [smat(m, "fur_a", "#6e4a2b", light="#8f643c", dark="#53371f", edge="#2e1d10", style="shag", ao=0.2),
            smat(m, "fur_b", "#5d3e23", light="#7a5432", dark="#452d18", edge="#26180c", style="shag", ao=0.2),
            smat(m, "fur_c", "#7c5633", light="#9c7246", dark="#5d3f24", edge="#342212", style="shag", ao=0.2)]
    core = smat(m, "core", "#4a311b", light="#634427", dark="#382513", edge="#1e130a", style="shag")
    mask = smat(m, "mask", "#ece8dc", light="#fdfbf4", dark="#c9c2b1", edge="#8a8273", style="ivory", ao=0.05, hl=0.03, curve=0.05)
    teeth = smat(m, "teeth", "#f4f1e7", light="#ffffff", dark="#d2ccbc", edge="#948c7e", style="ivory", ao=0.05)
    claw = smat(m, "claw", "#ddd6c4", light="#f2eee2", dark="#a99f8b", edge="#62594b", style="ivory")
    scale = smat(m, "scale", "#7a6a4e", light="#978664", dark="#5c4f39", edge="#352d20", style="hide")
    skin = smat(m, "skin", "#e9cfb4", light="#f7e6d2", dark="#c9a98d", edge="#8d705a", style="soft")
    cloth = smat(m, "cloth", "#56627a", light="#6f7d97", dark="#3f485c", edge="#232838", style="soft")
    hair = smat(m, "hair", "#2b2018", light="#43342a", dark="#1d1510", style="shag")
    dark = m.mat("dark", "#0d080e", style="flat")
    mouth = m.mat("mouth", "#2a1014", style="flat")

    def fur(i, j):
        return furs[int(h01("gf", i, j) * 3) % 3]

    # ------------------------------------------------------------------ legs: short, bird-like
    for side, sgn in (("left", 1), ("right", -1)):
        hx = sgn * 8.0
        leg = m.bone("leg_" + side, "root", (hx, 9.0, 4.0))
        limb(leg, [(hx, 9.0, 4.0), (hx + sgn * 0.6, 5.0, 2.5)], [5.0, 3.8], scale, k=0.7)
        low = m.bone("leg_%s_lower" % side, "leg_" + side, (hx + sgn * 0.6, 5.0, 2.5))
        ax = hx + sgn * 0.6
        limb(low, [(ax, 5.2, 2.5), (ax, 1.8, 1.2)], [2.8, 2.2], scale, k=0.7)          # scaly tarsus
        blob(low, (ax, 1.3, 0.6), (1.8, 1.2, 1.8), scale, layers=1, ring=2)
        for k, dx in enumerate((-2.6, 0.0, 2.6)):                                        # three toes forward
            tip = (ax + dx * 1.3, 0.7, -5.6 + abs(dx) * 0.4)
            limb(low, [(ax + dx * 0.3, 1.2, 0.2), tip], [1.5, 1.1], scale, k=1.0)
            spike(low, tip, (ax + dx * 1.45, 0.05, tip[2] - 2.6), 1.1, claw, n=2, bend=(0, 0.6, 0))
        limb(low, [(ax, 1.2, 1.2), (ax, 0.7, 4.4)], [1.4, 1.1], scale, k=1.0)              # back toe
        spike(low, (ax, 0.7, 4.4), (ax, 0.05, 6.2), 1.0, claw, n=1)

    # ------------------------------------------------------------------ body: round core + fur tufts
    body = m.bone("body", "root", (0, 9.0, 3.0))
    blob(body, C, R, core, layers=7, ring=2)
    rows = [(28, 6, 6.5, 6.0, 0.45), (52, 10, 8.0, 6.4, 0.6), (76, 13, 8.5, 6.6, 0.55), (100, 14, 8.5, 6.6, 0.5),
            (124, 13, 8.0, 6.2, 0.45), (146, 9, 8.0, 6.4, 0.35)]
    for ri, (phi, n, L, w, outk) in enumerate(rows):
        for i in range(n):
            lam = (360.0 / n) * (i + 0.5 * (ri % 2))
            lw = ((lam + 180) % 360) - 180
            if phi < 95 and abs(lw) < 50:          # the mask covers the upper front
                continue
            if 108 <= phi <= 130 and abs(lw) < 16:  # keep the Hollow hole clear
                continue
            if abs(abs(lw) - 70) < 22 and 70 <= phi <= 110:   # shoulders: arm fur takes over
                continue
            jl = (h01("l", ri, i) - 0.5) * 2.0
            p, nrm = surf(phi + (h01("p", ri, i) - 0.5) * 6, lam)
            tuft(body, p, nrm, L + jl, w, fur(ri, i), out=outk)
    hole(body, surf(118, 0, 0.2)[0], (5.0, 5.0), "north", rim_mat=furs[1], rim=1.0, depth=1.0)

    # ------------------------------------------------------------------ hair tendrils on the back
    roots = {"a": (-5.5, 0.0), "b": (5.5, 0.0), "c": (-11.0, -5.0), "d": (11.0, -5.0)}
    for key, (x, dy) in roots.items():
        pts = [(x, 38.0 + dy, 9.0 + abs(dy) * 0.6), (x * 1.05, 35.5 + dy, 16.0), (x * 1.1, 31.0 + dy, 20.5),
               (x * 1.12, 25.5 + dy, 22.6), (x * 1.1, 19.5 + dy, 23.2), (x * 1.05, 14.0 + dy, 22.2)]
        par = "body"
        for i in range(5):
            b = m.bone("tendril_%s_%d" % (key, i + 1), par, pts[i])
            w = lerp(3.4, 1.2, i / 4)
            if i < 4:
                rseg(b, pts[i], pts[i + 1], w, w * 0.8, hair if i % 2 else furs[1], k=0.7, overlap=0.6)
            else:
                spike(b, pts[i], pts[i + 1], w, hair, n=2)
            par = b.name

    # ------------------------------------------------------------------ head: the upper front, round mask
    head = m.bone("head", "body", (0, 26.0, -6.0))
    MC = (0.0, 30.0, -15.6)
    # crown fur sweeping over the top edge of the mask
    for i, lam in enumerate((-60, -42, -24, -8, 8, 24, 42, 60)):
        p, nrm = surf(22 + abs(lam) * 0.35, lam)
        tuft(head, p, nrm, 7.0 - abs(lam) * 0.03, 5.0, fur(9, i), droop=0.55, out=0.9)
    for i, lam in enumerate((-35, -12, 12, 35)):
        p, nrm = surf(10, lam + 180)
        tuft(head, p, nrm, 6.0, 4.6, fur(10, i), droop=-0.4, out=1.0)               # tuft standing up at the back
    # mask face: an oval plate, bulging forward, plus cheek planes
    plate(head, (0, 31.0, -15.3), 24.0, 18.0, 4.0, mask, layers=8, bulge=1.6, dens=1.4)
    for sx in (-1, 1):
        rseg(head, (sx * 10.6, 35.0, -13.8), (sx * 10.8, 24.0, -14.2), 1.6, 3.8, mask, k=1.0, dens=1.4)
        # angry brow, slanting down to the middle
        rseg(head, (sx * 9.2, 35.6, -18.2), (sx * 1.8, 33.2, -19.6), 2.0, 1.6, mask, k=0.75, dens=1.4)
        # narrow eye: a dark slit under the brow with a small glowing pupil
        ec = (sx * 5.2, 32.8, -19.2)
        head.cube((5.0, 1.2, 0.5), c=ec, mat=dark, rot=(0, 0, -sx * 14), piv=ec, dens=2.5)
        head.cube((1.2, 0.8, 0.3), c=(ec[0] + sx * 0.4, ec[1] - 0.05, ec[2] - 0.3), mat=Mat(EYE, style="flat"),
                  dens=3.0).decal("all", glow_dot(EYE, 0.6, 0.6))
        head.cube((0.9, 1.2, 0.5), c=(sx * 1.0, 29.4, -19.9), mat=dark, dens=2.5)       # nostril slit
    # the grin: a dark curved mouth band, corners turned up, flat teeth along it
    def grin_y(x):
        return 25.2 + 4.0 * (x / 10.2) ** 2

    xs = [-10.4 + 20.8 * i / 11 for i in range(12)]
    for i in range(11):
        x0, x1 = xs[i], xs[i + 1]
        z = -18.6 + 2.0 * ((x0 + x1) / 20.8) ** 2
        oseg(head, (x0, grin_y(x0), z + 0.3), (x1, grin_y(x1), z + 0.3), 0.7, 3.8, mouth, overlap=0.3, dens=2.0)
    for i in range(13):
        x = -9.6 + 19.2 * i / 12
        z = -19.0 + 2.0 * (x / 10.2) ** 2
        head.cube((1.05, 1.7, 0.8), tc=(x, grin_y(x) + 1.7, z), mat=teeth, dens=2.0)
    # jaw: the chin below the grin, with the lower row of flat teeth
    jaw = m.bone("jaw", "head", (0, 24.8, -9.0))
    plate(jaw, (0, 21.6, -15.4), 19.0, 6.4, 3.4, mask, layers=3, bulge=1.2, dens=1.4)
    for i in range(12):
        x = -9.0 + 18.0 * i / 11
        z = -18.9 + 2.0 * (x / 10.2) ** 2
        jaw.cube((1.05, 1.5, 0.8), bc=(x, grin_y(x) - 1.7, z), mat=teeth, dens=2.0)
    cero_marker(m, "jaw", (0, 25.5, -21.0))

    # ------------------------------------------------------------------ the lure: stalk + dangling decoy
    st = [(0, 38.5, -11.0), (0, 44.0, -12.5), (0, 47.0, -17.0), (0, 46.0, -22.5)]
    par = "head"
    for i in range(3):
        b = m.bone("lure_%d" % (i + 1), par, st[i])
        rseg(b, st[i], st[i + 1], lerp(1.6, 0.9, i / 2), None, furs[1] if i < 2 else scale, k=0.7, overlap=0.5)
        par = b.name
    tip = st[3]
    doll = m.bone("lure_4", "lure_3", tip)
    oseg(doll, tip, (tip[0], tip[1] - 2.2, tip[2]), 0.3, 0.3, scale)                     # thread
    dx, dy, dz = tip[0], tip[1] - 2.2, tip[2]
    blob(doll, (dx, dy - 0.9, dz), (0.85, 0.9, 0.85), skin, layers=2, ring=2, dens=3.0)   # head
    doll.cube((1.8, 0.4, 1.8), c=(dx, dy - 0.2, dz), mat=hair, dens=3.0)                   # hair
    doll.cube((1.5, 2.2, 1.0), tc=(dx, dy - 1.8, dz), mat=cloth, dens=3.0)                  # torso
    for s in (-1, 1):
        oseg(doll, (dx + s * 0.9, dy - 2.0, dz), (dx + s * 1.4, dy - 3.8, dz - 0.2), 0.5, 0.5, skin, dens=3.0)
        oseg(doll, (dx + s * 0.4, dy - 4.0, dz), (dx + s * 0.5, dy - 6.2, dz + 0.1), 0.6, 0.6, cloth, dens=3.0)

    # ------------------------------------------------------------------ arms: thick, half hidden in fur
    for side, sgn in (("left", 1), ("right", -1)):
        sh = (sgn * 14.0, 25.0, -5.0)
        el = (sgn * 18.5, 14.0, -9.0)
        wr = (sgn * 18.0, 5.0, -13.0)
        arm = m.bone("arm_" + side, "body", sh)
        limb(arm, [sh, el], [7.0, 6.2], furs[0], sub=1)
        for i, lam in enumerate((-50, -20, 10, 40, 70, 100)):                           # shoulder fur mantle
            a = math.radians(lam)
            p = (sh[0] + sgn * 3.8 * math.cos(a) * 0.9 + sgn * 1.0, sh[1] + 2.6, sh[2] - 3.8 * math.sin(a) * 0.9)
            nrm = vnorm((sgn * math.cos(a), 0.15, -math.sin(a)))
            tuft(arm, p, nrm, 8.5, 5.0, fur(20 + sgn, i), out=0.35)
        low = m.bone("arm_%s_lower" % side, "arm_" + side, el)
        limb(low, [el, wr], [6.0, 5.0], furs[0], sub=1)
        for i, lam in enumerate((0, 90, 180, 270)):                                     # elbow / wrist fur
            a = math.radians(lam + 45)
            for (cc, L) in ((lerp(el, wr, 0.25), 6.5),):
                p = (cc[0] + 2.6 * math.cos(a), cc[1] + 1.0, cc[2] + 2.6 * math.sin(a))
                tuft(low, p, vnorm((math.cos(a), 0.1, math.sin(a))), L, 4.0, fur(30 + sgn, i), out=0.3)
        blob(low, (wr[0], 3.6, -14.0), (3.2, 2.0, 3.0), furs[1], layers=2, ring=2)       # hand
        for i, dx in enumerate((-2.0, 0.0, 2.0)):
            kn = (wr[0] + dx, 3.0, -16.2)
            spike(low, kn, (wr[0] + dx * 1.2, 0.4, -20.0), 1.6, claw, n=2, bend=(0, 0.9, -0.6))

    m.params.update(anims=fisher_anims)
    return m


# ============================================================================= animations
def _tendrils(m):
    return [["tendril_%s_%d" % (k, i) for i in range(1, 6)] for k in "abcd"]


def fisher_anims(m):
    out = []
    Z = (0, 0, 0)
    tends = _tendrils(m)
    lure = ["lure_1", "lure_2", "lure_3"]

    # ---- idle: the whole mass breathes, the lure bobs and swings, tendrils sway
    L = 3.0

    def idle(t):
        d = {}
        b = wave(t, L)
        put(d, "body", scl=(1 + 0.012 * b, 1 - 0.012 * b, 1 + 0.012 * b), rot=(1.2 * b, 0, 0))
        put(d, "head", rot=(-1.0 * b, 3 * wave(t, L * 2, 0.2), 1.5 * wave(t, L, 0.3)))
        put(d, "jaw", rot=(2 + 2 * wave(t, L, 0.15), 0, 0))
        for i, bn in enumerate(lure):
            put(d, bn, rot=(4 * wave(t, L, -0.1 * i), 0, 5 * wave(t, L / 1.5, -0.12 * i)))
        put(d, "lure_4", rot=(8 * wave(t, L / 1.5, -0.4), 0, 10 * wave(t, L / 1.5, -0.45)))
        for k, ch in enumerate(tends):
            for i, bn in enumerate(ch):
                put(d, bn, rot=(3 * wave(t, L, -0.08 * i + 0.2 * k), 0, (2 + i) * wave(t, L, -0.1 * i + 0.13 * k)))
        for side, s in (("left", 1), ("right", -1)):
            put(d, "arm_" + side, rot=(1.5 * wave(t, L, 0.1), 0, -s * 1.5 * b))
        return d
    out.append(clip(m, "misc.idle", L, True, idle, fps=10))

    # ---- walk: waddle on short bird legs, the mass rolls side to side, arms paddle
    L = 1.4

    def walk(t):
        d = {}
        s, c = wave(t, L), wave(t, L, 0.25)
        put(d, "leg_left", rot=(-30 * s, 0, 0))
        put(d, "leg_right", rot=(30 * s, 0, 0))
        put(d, "leg_left_lower", rot=(max(0, 35 * wave(t, L, -0.2)), 0, 0))
        put(d, "leg_right_lower", rot=(max(0, 35 * wave(t, L, 0.3)), 0, 0))
        put(d, "root", pos=(0, 0.8 * abs(c) - 0.2, 0))
        put(d, "body", rot=(3, 4 * s, 6 * s))
        put(d, "head", rot=(-2, -3 * s, -3 * s))
        put(d, "arm_left", rot=(18 * s, 0, -2))
        put(d, "arm_right", rot=(-18 * s, 0, 2))
        put(d, "arm_left_lower", rot=(-10 * max(0, s), 0, 0))
        put(d, "arm_right_lower", rot=(-10 * max(0, -s), 0, 0))
        for k, ch in enumerate(tends):
            for i, bn in enumerate(ch):
                put(d, bn, rot=(6 + 4 * wave(t, L, -0.1 * i), 0, -(3 + 2 * i) * wave(t, L, -0.12 * i)))
        for i, bn in enumerate(lure):
            put(d, bn, rot=(-4 + 6 * wave(t, L / 2, -0.15 * i), 0, -5 * wave(t, L, -0.15 * i)))
        put(d, "lure_4", rot=(12 * wave(t, L / 2, -0.5), 0, -14 * wave(t, L, -0.5)))
        return d
    out.append(clip(m, "move.walk", L, True, walk))

    # ---- strike: big swipe with the right arm, body twists into it
    L = 0.9
    arm = track([(0, Z), (0.32, (-120, 0, 35), "out"), (0.5, (-25, 0, -35), "in"), (0.62, (0, 0, -25), "out"),
                 (L, Z)])
    bod = track([(0, Z), (0.32, (-6, 22, 0), "out"), (0.5, (12, -25, 0), "in"), (L, Z)])
    jw = track([(0, (2, 0, 0)), (0.32, (22, 0, 0), "out"), (0.55, (28, 0, 0)), (L, (2, 0, 0))])

    def strike(t):
        d = {}
        put(d, "arm_right", rot=arm(t))
        put(d, "arm_right_lower", rot=(arm(t)[0] * 0.2, 0, 0))
        put(d, "body", rot=bod(t))
        put(d, "jaw", rot=jw(t))
        put(d, "arm_left", rot=(-bod(t)[1] * 0.6, 0, 0))
        src = lambda tt: (0, -bod(tt)[1] * 0.8, 0)
        for ch in tends:
            follow(d, ch, src, t, lag=0.05, gain=0.5, t0=0)
        follow(d, lure, lambda tt: (bod(tt)[0], 0, -bod(tt)[1] * 0.5), t, lag=0.06, gain=0.5, t0=0)
        return d
    out.append(clip(m, "attack.strike", L, False, strike))

    # ---- cast: dangles the lure forward (it glints), then the grin gapes for the Cero
    L = 1.5
    bod = track([(0, Z), (0.35, (12, 0, 0), "out"), (1.15, (14, 0, 0)), (1.3, (4, 0, 0), "out"), (L, Z)])
    hd = track([(0, Z), (0.35, (-18, 0, 0), "out"), (1.15, (-20, 0, 0)), (1.3, (-8, 0, 0)), (L, Z)])
    jw = track([(0, (2, 0, 0)), (0.35, (35, 0, 0), "out"), (1.15, (38, 0, 0)), (1.3, (42, 0, 0)), (L, (2, 0, 0))])
    lu = track([(0, Z), (0.35, (25, 0, 0), "out"), (1.15, (28, 0, 0)), (L, Z)])

    def cast(t):
        d = {}
        tr = 0.8 * math.sin(t * 55) if 0.4 < t < 1.15 else 0
        put(d, "body", rot=bod(t))
        put(d, "head", rot=vadd(hd(t), (tr, 0, tr)))
        put(d, "jaw", rot=jw(t))
        for i, bn in enumerate(lure):
            v = lu(max(0, t - 0.05 * i))
            put(d, bn, rot=(v[0] * (1 - 0.3 * i), 0, 0))
        put(d, "lure_4", rot=(-lu(t)[0] * 1.2, 0, 4 * math.sin(t * 9)))
        for side, s in (("left", 1), ("right", -1)):
            put(d, "arm_" + side, rot=(-20 * bod(t)[0] / 14, 0, -s * 12 * bod(t)[0] / 14))
        return d
    out.append(clip(m, "attack.cast", L, False, cast))

    # ---- special: the hair tendrils whip up over the head and lash forward at the target
    L = 1.4
    lift = track([(0, Z), (0.35, (45, 0, 0), "out"), (0.55, (40, 0, 0)), (0.75, (200, 0, 0), "in"),
                  (1.0, (185, 0, 0)), (L, Z)])
    bod = track([(0, Z), (0.35, (-10, 0, 0), "out"), (0.75, (16, 0, 0), "in"), (1.0, (14, 0, 0)), (L, Z)])
    jw = track([(0, (2, 0, 0)), (0.35, (30, 0, 0), "out"), (0.75, (40, 0, 0)), (L, (2, 0, 0))])
    spread = {"a": -1, "b": 1, "c": -2, "d": 2}

    def special(t):
        d = {}
        put(d, "body", rot=bod(t))
        put(d, "jaw", rot=jw(t))
        put(d, "head", rot=(-bod(t)[0] * 0.5, 0, 0))
        for k, ch in zip("abcd", tends):
            for i, bn in enumerate(ch):
                v = lift(max(0, t - 0.035 * i))
                f = [0.42, 0.32, 0.27, 0.22, 0.17][i]
                whip = 18 * math.sin(max(0, t - 0.75) * 22) * math.exp(-max(0, t - 0.75) * 6) if t > 0.75 else 0
                put(d, bn, rot=(v[0] * f - whip * (i / 4), spread[k] * 4 * (v[0] / 150), 0))
        for side, s in (("left", 1), ("right", -1)):
            put(d, "arm_" + side, rot=(-30 * bod(t)[0] / 16, 0, -s * 20 * max(0, bod(t)[0]) / 16))
        follow(d, lure, lambda tt: (bod(tt)[0] * 1.5, 0, 0), t, lag=0.07, gain=0.6, t0=0)
        return d
    out.append(clip(m, "attack.special", L, False, special))

    # ---- hurt
    L = 0.4
    f = track([(0, (0,)), (0.1, (1,), "out"), (L, (0,))])

    def hurt(t):
        k = f(t)[0]
        d = {}
        put(d, "body", rot=(-10 * k, 0, 6 * k), scl=(1 + 0.04 * k, 1 - 0.05 * k, 1 + 0.04 * k))
        put(d, "head", rot=(-12 * k, 8 * k, 0))
        put(d, "jaw", rot=(2 + 20 * k, 0, 0))
        follow(d, lure, lambda tt: (-25 * f(tt)[0], 0, 15 * f(tt)[0]), t, lag=0.04, gain=0.6, t0=0)
        for ch in tends:
            follow(d, ch, lambda tt: (12 * f(tt)[0], 0, 0), t, lag=0.04, gain=0.4, t0=0)
        return d
    out.append(clip(m, "misc.hurt", L, False, hurt))

    # ---- die: shudders, the mass sags and rolls onto its side
    L = 1.7
    bod = track([(0, Z), (0.35, (-12, 0, 0), "out"), (0.9, (10, 0, 10), "in"), (1.35, (20, 0, 82), "in"),
                 (L, (18, 0, 78), "bounce")])
    sc = track([(0, (1, 1, 1)), (0.35, (1.04, 1.04, 1.04)), (1.35, (1.08, 0.86, 1.08), "in"), (L, (1.1, 0.84, 1.1))])
    jw = track([(0, (2, 0, 0)), (0.35, (40, 0, 0), "out"), (L, (25, 0, 0))])
    rp = track([(0, Z), (1.35, (0, -2.5, 0), "in"), (L, (0, -2.5, 0))])

    def die(t):
        d = {}
        put(d, "body", rot=bod(t), scl=sc(t))
        put(d, "jaw", rot=jw(t))
        put(d, "root", pos=rp(t))
        put(d, "leg_left", rot=(-30 * min(1, t / 1.3), 0, 0))
        put(d, "leg_right", rot=(-20 * min(1, t / 1.3), 0, 0))
        put(d, "arm_left", rot=(-40 * min(1, t / 0.9), 0, -30 * min(1, t / 1.2)))
        put(d, "arm_right", rot=(-30 * min(1, t / 0.9), 0, 40 * min(1, t / 1.2)))
        for ch in tends:
            follow(d, ch, lambda tt: (10 * min(1, tt / 1.3), 0, 12 * min(1, tt / 1.3)), t, lag=0.08, gain=1.0, t0=0)
        follow(d, lure, lambda tt: (30 * min(1, tt / 1.35), 0, -25 * min(1, tt / 1.35)), t, lag=0.1, gain=0.7, t0=0)
        return d
    out.append(clip(m, "misc.die", L, "hold", die))
    return out
