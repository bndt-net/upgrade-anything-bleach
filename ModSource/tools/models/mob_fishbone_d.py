"""Fishbone D (second generation): hunched, wide brute with a fish-skull mask.

Silhouette: torso wider than tall, massive rounded shoulders and upper back, the head set low and thrust
forward between the shoulders, long thick arms whose claws nearly drag, short bent legs.
Hitbox 2.0 x 2.6 blocks (32 x 41.6 px). Bones: root, body, head, jaw, cero, arm_*(_lower), leg_*(_lower).
"""
import math

from geo import Model, Mat
from parts import hole, cero_marker
from registry import mob
from sculpt import blob, limb, spike, rseg, oseg, smat, glow_dot, curve, vadd, lerp
from anims2 import track, put, clip, follow, wave

EYE = "#ffd23a"


@mob("fishbone_d")
def fishbone_d():
    m = Model("fishbone_d", density=1.6, tex_max=512, rig="biped")
    skin = smat(m, "skin", "#5d7347", light="#7c935e", dark="#46583a", edge="#2a3524", style="hide", mottle=0.06)
    skin_dk = smat(m, "skin_dk", "#3f4f33", light="#56684a", dark="#2f3b26", edge="#1a2215", style="hide")
    belly = smat(m, "belly", "#7c8a59", light="#97a571", dark="#5f6c44", edge="#3c4529", style="hide")
    mask = smat(m, "mask", "#e6e1d2", light="#fbf8ee", dark="#c3bcaa", edge="#857d6f", style="ivory", ao=0.18)
    teeth = smat(m, "teeth", "#f1ede1", light="#ffffff", dark="#cdc6b4", edge="#8f877a", style="ivory", ao=0.05)
    claw = smat(m, "claw", "#d6cfbb", light="#eeead9", dark="#a39a86", edge="#5f574b", style="ivory")
    dark = m.mat("dark", "#0d080e", style="flat")
    mouth = m.mat("mouth", "#3a1a20", style="flat")

    # ------------------------------------------------------------------ legs: short, bent, thick
    for side, sgn in (("left", 1), ("right", -1)):
        hx, kx = sgn * 6.5, sgn * 7.8
        hip, knee, ankle = (hx, 15.0, 3.5), (kx, 8.2, -2.0), (kx, 2.6, 1.6)
        leg = m.bone("leg_" + side, "root", hip)
        blob(leg, (sgn * 7.0, 12.6, 1.6), (4.2, 4.4, 4.8), skin, layers=3, ring=2)            # thigh muscle
        limb(leg, [hip, knee], [6.6, 5.2], skin, sub=1)
        low = m.bone("leg_%s_lower" % side, "leg_" + side, knee)
        blob(low, knee, (2.9, 2.6, 2.9), skin, layers=2, ring=2)                     # knee
        limb(low, [knee, ankle], [4.8, 3.6], skin, sub=2)
        blob(low, (kx, 1.4, -0.6), (3.0, 1.4, 3.9), skin_dk, layers=2, ring=2)       # foot pad
        for i, dx in enumerate((-1.6, 0.0, 1.6)):
            base = (kx + dx, 1.4, -3.2)
            tip = (kx + dx * 1.35, 0.7, -6.6)
            limb(low, [base, tip], [1.7, 1.3], skin, k=1.0)
            spike(low, tip, (kx + dx * 1.45, 0.15, -8.6), 1.1, claw, n=2, bend=(0, 0.4, 0))
        spike(low, (kx, 1.4, 2.8), (kx, 0.3, 4.8), 1.1, claw, n=2)                    # back spur

    # ------------------------------------------------------------------ torso: wide, hunched
    body = m.bone("body", "root", (0, 15.0, 3.0))
    blob(body, (0, 16.0, 3.2), (8.8, 4.6, 6.0), skin, layers=2, ring=2)                       # pelvis
    blob(body, (0, 21.5, 0.3), (11.2, 6.5, 8.0), skin, layers=3)                       # belly / lower torso
    blob(body, (0, 20.5, -4.2), (7.4, 5.0, 4.4), belly, layers=3, ring=2)              # pale belly
    blob(body, (0, 31.5, 3.5), (12.6, 8.6, 9.8), skin, layers=5)                       # upper back hump
    blob(body, (0, 27.0, -2.5), (10.4, 6.0, 7.0), skin, layers=3, ring=2)                      # chest
    for sx in (-1, 1):
        blob(body, (sx * 11.0, 31.0, 0.0), (6.4, 6.2, 6.6), skin, layers=4)           # shoulder balls
        blob(body, (sx * 6.0, 34.0, -1.5), (5.0, 3.8, 5.2), skin, layers=2, ring=2)   # trapezius
        blob(body, (sx * 7.5, 26.0, -6.5), (4.2, 3.6, 2.6), belly, layers=2, ring=2)  # pectoral
    hole(body, (0, 25.5, -9.4), (4.2, 4.2), "north", rim_mat=skin_dk, rim=0.8, depth=0.8)
    # dark back ridges: a tall centre row and two lower side rows along the arch of the back
    cy, cz, ry, rz = 28.0, 4.5, 11.6, 10.0
    for row, (x, hscale, n) in enumerate(((0.0, 1.0, 8), (-4.8, 0.5, 4), (4.8, 0.5, 4))):
        for i in range(n):
            th = math.radians(108 - i * (124.0 / (n - 1)))
            yy = cy + ry * math.sin(th) * (1 - 0.12 * abs(x) / 4.6)
            zz = cz + rz * math.cos(th)
            nrm = (0, math.sin(th), math.cos(th))
            hgt = hscale * (3.6 - 1.6 * abs(i - n * 0.35) / n)
            base = (x, yy - nrm[1] * 0.8, zz - nrm[2] * 0.8)
            tip = (x, yy + nrm[1] * hgt + 0.0, zz + nrm[2] * hgt + 0.9)
            spike(body, base, tip, 1.2 if row == 0 else 1.0, skin_dk, n=2 if row == 0 else 1, h0=2.6)

    # ------------------------------------------------------------------ head: low and thrust forward
    head = m.bone("head", "body", (0, 29.0, -7.5))
    blob(head, (0, 29.0, -9.5), (5.0, 4.4, 4.2), skin, layers=2, ring=2)                       # neck
    blob(head, (0, 30.8, -14.0), (5.2, 4.4, 5.4), mask, layers=4, dens=1.3)            # cranium
    # snout (upper jaw): long, tapering forward, flat-topped
    sn = [(0, 30.2, -17.0), (0, 29.6, -22.5), (0, 28.9, -28.5)]
    limb(head, sn, [8.2, 6.4, 4.0], mask, heights=[4.6, 3.8, 2.6], k=0.7, dens=1.3)
    rseg(head, (0, 32.3, -16.5), (0, 30.4, -28.6), 1.8, 1.0, mask, k=1.0, dens=1.3)    # nasal ridge
    oseg(head, (0, 27.9, -17.0), (0, 27.7, -28.0), 6.0, 0.5, mouth)                     # palate
    # brow ridges over round sockets
    for sx in (-1, 1):
        rseg(head, (sx * 1.2, 34.0, -17.6), (sx * 5.6, 33.0, -14.6), 1.8, 1.3, mask, k=0.8, dens=1.3)
        rseg(head, (sx * 5.2, 31.0, -11.0), (sx * 4.3, 28.6, -18.5), 1.1, 3.6, mask, k=1.0, dens=1.3)  # cheek
        # socket: dark round hole facing forward-out, small yellow eye inside
        sc = (sx * 3.7, 31.7, -18.1)
        for (a, b) in ((2.9, 2.0), (2.0, 2.9)):
            head.cube((a, b, 0.6), c=sc, mat=dark, rot=(0, -sx * 28, 0), piv=sc, dens=2.0)
        head.cube((0.9, 0.9, 0.3), c=(sc[0], sc[1], sc[2] - 0.35), mat=Mat(EYE, style="flat"), rot=(0, -sx * 28, 0),
                  piv=sc, dens=3.0).decal("all", glow_dot(EYE, 0.6, 0.6))
    # bony crest: fin spines along the skull's midline, raking back
    for i in range(5):
        z = -17.5 + i * 2.6
        y = 34.6 - i * 0.55
        spike(head, (0, y - 0.8, z), (0, y + 3.6 - i * 0.45, z + 2.4), 1.0, mask, n=2, h0=1.8, dens=1.3)
    # upper teeth: jagged, hanging from both edges of the snout
    for sx in (-1, 1):
        for i in range(7):
            z = -18.0 - i * 1.6
            f = (i + 0.5) / 7
            x = sx * (lerp(3.7, 1.7, f))
            L = 2.4 if i % 2 == 0 else 1.6
            spike(head, (x, 28.2 - 0.4 * f, z), (x * 1.05, 28.2 - 0.4 * f - L, z - 0.3), 0.9, teeth, n=1, w1=0.35)
    spike(head, (0, 27.8, -28.9), (0, 25.9, -29.4), 1.0, teeth, n=1, w1=0.35)
    # lower jaw: hinged under the cranium, as long as the snout
    jaw = m.bone("jaw", "head", (0, 27.2, -12.0))
    limb(jaw, [(0, 26.0, -12.5), (0, 25.4, -21.0), (0, 24.8, -29.0)], [7.4, 5.6, 3.6], mask,
         heights=[2.8, 2.3, 1.8], k=0.7, dens=1.3)
    oseg(jaw, (0, 26.3, -14.0), (0, 25.7, -28.0), 4.6, 0.4, mouth)                       # tongue / floor
    for sx in (-1, 1):
        for i in range(7):
            z = -18.8 - i * 1.6
            f = (i + 0.5) / 7
            x = sx * lerp(3.0, 1.4, f)
            L = 2.2 if i % 2 else 1.5
            yb = 26.6 - 0.6 * f
            spike(jaw, (x, yb, z), (x * 1.05, yb + L, z - 0.2), 0.9, teeth, n=1, w1=0.35)
    cero_marker(m, "jaw", (0, 27.0, -30.0))

    # ------------------------------------------------------------------ arms: long, thick, claws near the ground
    for side, sgn in (("left", 1), ("right", -1)):
        sh = (sgn * 12.5, 31.0, -0.5)
        el = (sgn * 16.0, 19.0, -3.5)
        wr = (sgn * 16.3, 6.6, -5.2)
        arm = m.bone("arm_" + side, "body", sh)
        blob(arm, (sgn * 13.6, 28.0, -0.8), (3.9, 4.6, 4.0), skin, layers=3, ring=2)          # biceps / deltoid
        limb(arm, [sh, el], [6.8, 5.4], skin, sub=2)
        low = m.bone("arm_%s_lower" % side, "arm_" + side, el)
        blob(low, el, (2.9, 2.6, 3.0), skin, layers=2, ring=2)                        # elbow
        limb(low, [el, lerp(el, wr, 0.45), wr], [5.4, 6.0, 4.4], skin, sub=1)
        for i in range(2):                                                            # forearm ridge spines
            p = lerp(el, wr, 0.25 + 0.3 * i)
            spike(low, (p[0] + sgn * 1.2, p[1], p[2] + 2.2), (p[0] + sgn * 2.0, p[1] + 0.8, p[2] + 4.2), 0.9,
                  skin_dk, n=1)
        blob(low, (wr[0], 5.0, -6.0), (2.9, 2.1, 3.2), skin, layers=2, ring=2)        # hand
        for i, dx in enumerate((-1.9, -0.65, 0.65, 1.9)):
            kn = (wr[0] + dx, 4.4, -8.4)
            limb(low, [(wr[0] + dx * 0.8, 5.2, -6.5), kn], [1.5, 1.3], skin, k=1.0)
            L = 1.0 if i in (1, 2) else 0.85
            spike(low, kn, (wr[0] + dx * 1.1, 0.6 + (1 - L) * 3, -11.0 * L - 0.5), 1.3, claw, n=2,
                  bend=(0, 0.8, -0.9))
        spike(low, (wr[0] - sgn * 2.4, 5.0, -5.0), (wr[0] - sgn * 2.8, 2.4, -7.6), 1.1, claw, n=2)   # thumb claw

    m.params.update(anims=fishbone_anims)
    return m


# ============================================================================= animations
def fishbone_anims(m):
    out = []
    Z = (0, 0, 0)

    # ---- idle: heavy breathing, shoulders heave, the jaw chomps once per cycle
    L = 3.2

    def idle(t):
        d = {}
        b = wave(t, L)
        put(d, "body", rot=(1.5 * b, 0, 0.8 * wave(t, L, 0.25)), pos=(0, 0.35 * b, 0))
        put(d, "head", rot=(-1.5 * b, 4 * wave(t, L * 2, 0.1), 0))
        chomp = max(0.0, wave(t, L, 0.6)) ** 6
        put(d, "jaw", rot=(3 + 2 * b + 14 * chomp, 0, 0))
        for side, s in (("left", 1), ("right", -1)):
            put(d, "arm_" + side, rot=(2 * wave(t, L, 0.1), 0, -s * (1 + 1.5 * b)))
            put(d, "arm_%s_lower" % side, rot=(-4 - 2 * wave(t, L, 0.2), 0, 0))
        return d
    out.append(clip(m, "misc.idle", L, True, idle, fps=10))

    # ---- walk: lumbering, knuckle-heavy; arms swing wide opposite the legs, body rolls
    L = 1.3

    def walk(t):
        d = {}
        s, c = wave(t, L), wave(t, L, 0.25)
        put(d, "leg_left", rot=(-24 * s, 0, 0))
        put(d, "leg_right", rot=(24 * s, 0, 0))
        put(d, "leg_left_lower", rot=(max(0, 30 * wave(t, L, -0.2)), 0, 0))
        put(d, "leg_right_lower", rot=(max(0, 30 * wave(t, L, 0.3)), 0, 0))
        put(d, "root", pos=(0, -0.9 * abs(s) + 0.4, 0))
        put(d, "body", rot=(4 + 2 * abs(c), 7 * s, 4 * c))
        put(d, "head", rot=(-3 - 2 * abs(c), -6 * s, -3 * c))
        put(d, "jaw", rot=(5 + 3 * abs(s), 0, 0))
        put(d, "arm_left", rot=(26 * s, 0, -3))
        put(d, "arm_right", rot=(-26 * s, 0, 3))
        put(d, "arm_left_lower", rot=(-8 - 14 * max(0, s), 0, 0))
        put(d, "arm_right_lower", rot=(-8 - 14 * max(0, -s), 0, 0))
        return d
    out.append(clip(m, "move.walk", L, True, walk))

    # ---- strike: right-arm haymaker claw swipe across the body
    L = 0.8
    arm = track([(0, Z), (0.30, (-135, 0, 30), "out"), (0.46, (-20, 0, -40), "in"), (0.58, (5, 0, -30), "out"),
                 (L, Z)])
    low = track([(0, Z), (0.30, (-40, 0, 0), "out"), (0.46, (-5, 0, 0), "in"), (L, Z)])
    bod = track([(0, Z), (0.30, (-8, 25, 0), "out"), (0.46, (14, -28, 0), "in"), (0.6, (12, -22, 0)), (L, Z)])
    hd = track([(0, Z), (0.30, (-6, -14, 0), "out"), (0.46, (8, 14, 0), "in"), (L, Z)])
    jw = track([(0, (3, 0, 0)), (0.30, (25, 0, 0), "out"), (0.5, (32, 0, 0)), (L, (3, 0, 0))])
    la = track([(0, Z), (0.30, (25, 0, -10), "out"), (0.46, (-20, 0, -6), "in"), (L, Z)])

    def strike(t):
        d = {}
        put(d, "arm_right", rot=arm(t))
        put(d, "arm_right_lower", rot=low(t))
        put(d, "arm_left", rot=la(t))
        put(d, "body", rot=bod(t))
        put(d, "head", rot=hd(t))
        put(d, "jaw", rot=jw(t))
        put(d, "leg_left", rot=(-12 * max(0, min(1, t / 0.46)), 0, 0))
        put(d, "leg_right", rot=(10 * max(0, min(1, t / 0.46)) * (1 - max(0, t - 0.6) / 0.2), 0, 0))
        return d
    out.append(clip(m, "attack.strike", L, False, strike))

    # ---- cast: rears the head back, thrusts it forward with the jaw gaping, holds the Cero, fires
    L = 1.5
    hd = track([(0, Z), (0.3, (-22, 0, 0), "out"), (0.45, (10, 0, 0), "in"), (1.15, (12, 0, 0)),
                (1.3, (-6, 0, 0), "out"), (L, Z)])
    jw = track([(0, (3, 0, 0)), (0.3, (10, 0, 0)), (0.45, (50, 0, 0), "out"), (1.15, (52, 0, 0)),
                (1.3, (55, 0, 0)), (L, (3, 0, 0))])
    bod = track([(0, Z), (0.3, (-10, 0, 0), "out"), (0.45, (14, 0, 0), "in"), (1.15, (15, 0, 0)),
                 (1.3, (4, 0, 0), "out"), (L, Z)])
    arms = track([(0, Z), (0.45, (-25, 0, 18), "out"), (1.3, (-28, 0, 20)), (L, Z)])

    def cast(t):
        d = {}
        tr = 0.8 * math.sin(t * 60) if 0.5 < t < 1.15 else 0
        put(d, "head", rot=vadd(hd(t), (tr, tr, 0)))
        put(d, "jaw", rot=jw(t))
        put(d, "body", rot=bod(t))
        a = arms(t)
        put(d, "arm_left", rot=(a[0], 0, -a[2]))
        put(d, "arm_right", rot=(a[0], 0, a[2]))
        put(d, "arm_left_lower", rot=(a[0], 0, 0))
        put(d, "arm_right_lower", rot=(a[0], 0, 0))
        put(d, "leg_left", rot=(-10 * min(1, t / 0.45) * (1 - max(0, t - 1.3) / 0.2), 0, 0))
        return d
    out.append(clip(m, "attack.cast", L, False, cast))

    # ---- special: two-handed overhead claw smash
    L = 1.3
    arms = track([(0, Z), (0.45, (-170, 0, 14), "out"), (0.55, (-175, 0, 12)), (0.70, (-30, 0, 4), "in"),
                  (0.95, (-25, 0, 4)), (L, Z)])
    low = track([(0, Z), (0.45, (-40, 0, 0), "out"), (0.70, (-5, 0, 0), "in"), (L, Z)])
    bod = track([(0, Z), (0.45, (-18, 0, 0), "out"), (0.55, (-20, 0, 0)), (0.70, (30, 0, 0), "in"),
                 (0.95, (28, 0, 0)), (L, Z)])
    hd = track([(0, Z), (0.45, (-10, 0, 0)), (0.70, (-14, 0, 0), "in"), (L, Z)])
    jw = track([(0, (3, 0, 0)), (0.45, (35, 0, 0), "out"), (0.72, (45, 0, 0)), (L, (3, 0, 0))])
    rootp = track([(0, Z), (0.45, (0, 1.2, 1.5), "out"), (0.70, (0, -2.0, -3.0), "in"), (0.95, (0, -1.6, -3.0)),
                   (L, Z)])
    legs = track([(0, Z), (0.45, (-10, 0, 0)), (0.70, (-30, 0, 0), "in"), (0.95, (-28, 0, 0)), (L, Z)])
    legl = track([(0, Z), (0.45, (15, 0, 0)), (0.70, (40, 0, 0), "in"), (0.95, (38, 0, 0)), (L, Z)])

    def special(t):
        d = {}
        a, lo = arms(t), low(t)
        put(d, "arm_left", rot=(a[0], 0, -a[2]))
        put(d, "arm_right", rot=(a[0], 0, a[2]))
        put(d, "arm_left_lower", rot=lo)
        put(d, "arm_right_lower", rot=lo)
        put(d, "body", rot=bod(t))
        put(d, "head", rot=hd(t))
        put(d, "jaw", rot=jw(t))
        put(d, "root", pos=rootp(t))
        put(d, "leg_left", rot=legs(t))
        put(d, "leg_right", rot=legs(t))
        put(d, "leg_left_lower", rot=legl(t))
        put(d, "leg_right_lower", rot=legl(t))
        return d
    out.append(clip(m, "attack.special", L, False, special))

    # ---- hurt: flinch back, head jerks aside
    L = 0.4
    f = track([(0, (0,)), (0.1, (1,), "out"), (L, (0,), "io")])

    def hurt(t):
        k = f(t)[0]
        d = {}
        put(d, "body", rot=(-12 * k, 6 * k, 4 * k))
        put(d, "head", rot=(-14 * k, 12 * k, 6 * k))
        put(d, "jaw", rot=(3 + 22 * k, 0, 0))
        put(d, "arm_left", rot=(-20 * k, 0, -12 * k))
        put(d, "arm_right", rot=(-20 * k, 0, 12 * k))
        put(d, "root", pos=(0, 0, 1.5 * k))
        return d
    out.append(clip(m, "misc.hurt", L, False, hurt))

    # ---- die: rears up with a gasp, knees buckle, falls forward onto its arms and face
    L = 1.6
    bod = track([(0, Z), (0.35, (-18, 0, 5), "out"), (0.8, (20, 0, -4), "in"), (1.25, (70, 0, -6), "in"),
                 (L, (66, 0, -6), "bounce")])
    hd = track([(0, Z), (0.35, (-28, 10, 0), "out"), (0.9, (10, 0, 0)), (L, (25, 0, 14), "bounce")])
    jw = track([(0, (3, 0, 0)), (0.35, (40, 0, 0), "out"), (1.0, (30, 0, 0)), (L, (20, 0, 0))])
    legs = track([(0, Z), (0.35, (-8, 0, 0)), (0.9, (-60, 0, 0), "in"), (L, (-80, 0, 0), "out")])
    legl = track([(0, Z), (0.35, (12, 0, 0)), (0.9, (85, 0, 0), "in"), (L, (100, 0, 0), "out")])
    arms = track([(0, Z), (0.35, (-45, 0, 25), "out"), (0.9, (-20, 0, 10)), (1.25, (-75, 0, 20), "in"),
                  (L, (-80, 0, 28), "bounce")])
    rootp = track([(0, Z), (0.35, (0, 0.8, 0)), (0.9, (0, -3, -1), "in"), (L, (0, -4, -3), "bounce")])

    def die(t):
        d = {}
        put(d, "body", rot=bod(t))
        put(d, "head", rot=hd(t))
        put(d, "jaw", rot=jw(t))
        put(d, "leg_left", rot=legs(t))
        put(d, "leg_right", rot=vadd(legs(t), (8, 0, 0)))
        put(d, "leg_left_lower", rot=legl(t))
        put(d, "leg_right_lower", rot=legl(t))
        a = arms(t)
        put(d, "arm_left", rot=(a[0], 0, -a[2]))
        put(d, "arm_right", rot=(a[0] + 10, 0, a[2]))
        put(d, "root", pos=rootp(t))
        return d
    out.append(clip(m, "misc.die", L, "hold", die))
    return out
