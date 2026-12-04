"""Yylfordt, Adjuchas form (second generation): the white armoured bull.

Preserved from the first-generation design (approved by the owner): a heavy white bull with massive armoured
forequarters and a shoulder hump crossed by armour ridges, lighter hindquarters, the head carried low and forward,
long horns that run out sideways then sweep forward and up (darker tips), red eyes, two dark nostrils, a toothed
jaw, small ears, dark hooves, a Hollow hole on each flank and a tail ending in a dark tuft.
New finish: rounded muscle masses instead of boxes, tapered legs with chamfered hooves, segmented armour on the
hump and shoulders, a sculpted skull mask with a heavy brow and broad muzzle, horns as tapering curved chains.
Hitbox 1.8 x 2.0 blocks (32 px). Bones: root, body, neck, head, jaw, cero, ear_left/right,
leg_front_*/leg_back_* (+_lower), tail_1..4.
"""
import math

from geo import Model
from parts import hole, cero_marker
from registry import mob
from sculpt import blob, limb, spike, rseg, oseg, smat, curve, lerp, vadd
from anims2 import track, put, clip, follow, wave
from kit_hollow import chain_bones, hoof, eye_socket, sway, quad_gait, ramp

RED = "#ff5a3a"


@mob("adjuchas_yylfordt")
def yylfordt():
    m = Model("adjuchas_yylfordt", density=1.9, tex_max=512, rig="quadruped")
    hide = smat(m, "hide", "#dbd7cd", light="#efede7", dark="#b3ad9f", edge="#736d62", style="soft", ao=0.2)
    arm = smat(m, "armour", "#ebe8df", light="#fcfbf7", dark="#c6c1b3", edge="#858073", style="ivory", ao=0.14)
    mask = smat(m, "mask", "#eeebe3", light="#fefdf9", dark="#cac4b6", edge="#8a8376", style="ivory", ao=0.1,
                curve=0.06)
    horn = smat(m, "horn", "#e6e1d4", light="#f7f4ec", dark="#bdb6a6", edge="#7c7567", style="ivory")
    horn_tip = smat(m, "horn_tip", "#9e9686", light="#b8b1a2", dark="#7c7567", edge="#4b463d", style="ivory")
    hoofm = smat(m, "hoof", "#3a3740", light="#58545f", dark="#28262d", edge="#141317", style="soft")
    tuft = smat(m, "tuft", "#3c3a44", light="#57545f", dark="#2a2830", edge="#141317", style="shag")
    teeth = smat(m, "teeth", "#f6f3ea", light="#ffffff", dark="#d3cdbe", edge="#958d7f", style="ivory", ao=0.0)
    dark = m.mat("dark", "#1d1318", style="flat")

    # ------------------------------------------------------------------ torso
    body = m.bone("body", "root", (0, 18.0, 0))
    blob(body, (0, 19.0, -4.5), (7.6, 7.4, 7.0), hide, layers=5)                       # forequarters
    blob(body, (0, 25.8, -5.5), (6.0, 3.6, 5.4), arm, layers=3)                        # hump
    blob(body, (0, 19.2, 3.5), (6.2, 6.0, 5.0), hide, layers=3, ring=2)                # barrel
    blob(body, (0, 19.6, 10.0), (6.0, 6.0, 5.0), hide, layers=4)                       # hindquarters
    blob(body, (0, 15.0, -9.6), (4.6, 4.2, 2.4), arm, layers=2, ring=2)                # breast plate
    for i in range(4):                                                                  # hump ridges
        z = -10.0 + i * 3.2
        y = 28.4 - 0.5 * abs(i - 1.2)
        c = (0, y, z)
        body.cube((10.5 - 1.0 * abs(i - 1.5), 1.2, 1.8), c=c, mat=arm, rot=(-10 + 6 * i, 0, 0), piv=c)
        body.cube((7.0 - 0.8 * abs(i - 1.5), 1.2, 1.4), c=(0, y + 0.9, z), mat=arm, rot=(-10 + 6 * i, 0, 0), piv=c)
    for sx in (-1, 1):
        for i in range(3):                                                              # shoulder plates
            c = (sx * 7.4, 21.5 - i * 2.4, -5.5 + i * 0.4)
            body.cube((1.2, 2.6, 7.0 - i * 1.2), c=c, mat=arm, rot=(0, 0, sx * (-18 + 4 * i)), piv=c)
        rseg(body, (sx * 6.2, 24.0, 9.0), (sx * 6.2, 24.0, 14.0), 2.4, 1.0, arm, k=1.0)    # rump plate
        hole(body, (sx * 6.75, 19.5, 8.5), (3.2, 3.2), "west" if sx > 0 else "east", rim_mat=arm, rim=0.6, depth=0.5)

    # ------------------------------------------------------------------ neck + head, carried low
    neck = m.bone("neck", "body", (0, 21.0, -10.0))
    limb(neck, [(0, 21.0, -9.0), (0, 18.6, -14.6)], [8.4, 7.0], hide, heights=[8.6, 7.2])
    head = m.bone("head", "neck", (0, 18.5, -15.0))
    blob(head, (0, 18.2, -18.4), (4.6, 4.2, 3.8), mask, layers=3)                       # cranium
    limb(head, [(0, 16.6, -20.0), (0, 14.8, -24.8)], [7.0, 6.0], mask, heights=[5.6, 4.6], k=0.75)   # muzzle
    rseg(head, (0, 21.6, -18.0), (0, 18.4, -24.6), 2.4, 1.0, mask, k=1.0)                # face ridge
    rseg(head, (-4.4, 21.6, -19.4), (4.4, 21.6, -19.4), 2.0, 1.8, mask, k=0.75)          # heavy brow
    for sx in (-1, 1):
        eye_socket(head, (sx * 3.0, 19.6, -21.4), (2.0, 1.2), RED, yaw=-sx * 18, iris_frac=0.55, roll=-sx * 8)
        rseg(head, (sx * 4.4, 18.6, -17.0), (sx * 3.6, 15.4, -22.0), 1.0, 2.6, mask, k=1.0)   # cheek
        head.cube((1.4, 1.2, 0.5), c=(sx * 1.6, 15.4, -27.4), mat=dark, dens=3.0)            # nostril
        # horns: out sideways, then sweeping forward and up
        pts = curve((sx * 3.8, 21.0, -18.2), (sx * 10.0, 21.6, -17.6), (sx * 14.4, 25.0, -21.6),
                    (sx * 12.6, 30.0, -27.0), 6)
        for i in range(6):
            w = lerp(3.0, 0.9, i / 5)
            mt = horn if i < 4 else horn_tip
            if i < 5:
                rseg(head, pts[i], pts[i + 1], w, w, mt, k=0.7, overlap=0.4)
            else:
                spike(head, pts[i], pts[i + 1], w, mt, n=1)
        blob(head, (sx * 4.2, 21.0, -18.2), (1.8, 1.6, 1.8), horn, layers=1, ring=2)    # horn base
        ear = m.bone("ear_" + ("left" if sx > 0 else "right"), "head", (sx * 4.6, 19.4, -16.6))
        oseg(ear, (sx * 4.6, 19.4, -16.6), (sx * 7.0, 18.6, -16.2), 2.0, 0.8, hide)
        for i in range(3):                                                               # upper teeth
            spike(head, (sx * (1.0 + 0.9 * i), 12.8, -26.0 + 0.6 * i), (sx * (1.0 + 0.9 * i), 11.9, -26.0 + 0.6 * i),
                  0.6, teeth, n=1, w1=0.25)
    jaw = m.bone("jaw", "head", (0, 13.6, -18.0))
    limb(jaw, [(0, 13.0, -18.4), (0, 12.0, -25.4)], [5.0, 4.6], mask, heights=[2.0, 1.8], k=0.8)
    oseg(jaw, (0, 13.0, -20.0), (0, 12.6, -25.6), 3.6, 0.3, dark)
    for i in range(4):
        x = -1.8 + 1.2 * i
        spike(jaw, (x, 12.8, -25.6), (x, 13.6, -25.6), 0.55, teeth, n=1, w1=0.25)
    cero_marker(m, "jaw", (0, 13.6, -29.0))

    # ------------------------------------------------------------------ legs: thick, tapering, hooves
    for side, sgn in (("left", 1), ("right", -1)):
        sh, kn, an = (sgn * 5.4, 15.0, -7.0), (sgn * 5.6, 7.6, -7.4), (sgn * 5.6, 2.2, -7.2)
        leg = m.bone("leg_front_" + side, "body", sh)
        blob(leg, (sgn * 5.6, 13.0, -7.0), (2.8, 4.0, 3.2), hide, layers=3, ring=2)
        limb(leg, [sh, kn], [5.0, 3.8], hide)
        rseg(leg, (sgn * 5.7, 14.0, -8.6), (sgn * 5.7, 8.8, -8.8), 4.0, 1.2, arm, k=1.0)        # knee armour
        low = m.bone("leg_front_%s_lower" % side, "leg_front_" + side, kn)
        blob(low, kn, (1.9, 1.6, 2.0), hide, layers=1, ring=2)
        limb(low, [kn, an], [3.4, 2.8], hide)
        hoof(low, (sgn * 5.6, 0, -7.4), 3.8, 2.4, 4.2, hoofm)

        hp, hk, ha = (sgn * 4.6, 17.0, 10.0), (sgn * 4.9, 8.2, 13.0), (sgn * 4.9, 2.2, 11.8)
        back = m.bone("leg_back_" + side, "body", hp)
        blob(back, (sgn * 4.8, 15.0, 10.4), (2.6, 4.6, 3.8), hide, layers=3, ring=2)       # thigh
        limb(back, [hp, hk], [4.6, 3.0], hide)
        lowb = m.bone("leg_back_%s_lower" % side, "leg_back_" + side, hk)
        limb(lowb, [hk, ha], [2.8, 2.5], hide)
        hoof(lowb, (sgn * 4.9, 0, 11.6), 3.4, 2.4, 3.8, hoofm)

    # ------------------------------------------------------------------ tail with a dark tuft
    pts = [(0, 23.6, 14.6), (0, 21.8, 17.0), (0, 18.4, 17.8), (0, 15.0, 17.6), (0, 12.4, 17.2)]
    names = chain_bones(m, "tail", "body", pts, [1.5, 1.3, 1.1, 1.0], hide, tip=False)
    blob(m.bones[names[-1]], (0, 11.4, 17.2), (1.3, 2.2, 1.3), tuft, layers=2, ring=2)

    m.params.update(anims=yylfordt_anims)
    return m


# ============================================================================= animations
def yylfordt_anims(m):
    out = []
    Z = (0, 0, 0)
    tail = ["tail_%d" % i for i in range(1, 5)]

    # ---- idle: heavy breathing (the barrel heaves), head tosses once, tail swishes
    L = 3.4

    def idle(t):
        d = {}
        b = wave(t, L)
        put(d, "body", scl=(1 + 0.02 * b, 1 + 0.015 * b, 1), rot=(0.6 * b, 0, 0))
        toss = max(0, wave(t, L, 0.6)) ** 5
        put(d, "neck", rot=(-1.5 * b - 10 * toss, 4 * wave(t, L * 2, 0.1), 6 * toss))
        put(d, "jaw", rot=(2 + 1.5 * b, 0, 0))
        put(d, "ear_left", rot=(0, 0, -10 * toss))
        put(d, "ear_right", rot=(0, 0, 10 * toss))
        sway(d, tail, t, L / 2, amp=(0, 0, 8), phase=-0.12, grow=0.3)
        return d
    out.append(clip(m, "misc.idle", L, True, idle, fps=10))

    # ---- walk: a heavy trot, head nodding with each step
    L = 1.0

    def walk(t):
        d = {}
        quad_gait(d, t, L, "trot", amp=24, knee=34, back_amp=22, back_knee=26)
        put(d, "body", rot=(1.5 * wave(t, L / 2), 0, 2 * wave(t, L)), pos=(0, 0.6 * abs(wave(t, L, 0.1)), 0))
        put(d, "neck", rot=(3 * wave(t, L / 2, 0.15), 0, 0))
        put(d, "jaw", rot=(3, 0, 0))
        sway(d, tail, t, L, amp=(4, 0, 8), phase=-0.12, grow=0.2)
        return d
    out.append(clip(m, "move.walk", L, True, walk))

    # ---- strike: horn hook - drops the head, then rips it up and sideways
    L = 0.8
    nk = track([(0, Z), (0.3, (24, 10, 0), "out"), (0.45, (-28, -14, -14), "in"), (0.58, (-24, -12, -12)), (L, Z)])
    bd = track([(0, Z), (0.3, (5, 0, 0), "out"), (0.45, (-6, -8, 0), "in"), (L, Z)])
    rp = track([(0, Z), (0.3, (0, -0.8, 0.8), "out"), (0.45, (0, 0.6, -3.0), "in"), (0.58, (0, 0.4, -3.0)), (L, Z)])

    def strike(t):
        d = {}
        put(d, "neck", rot=nk(t))
        put(d, "body", rot=bd(t))
        put(d, "root", pos=rp(t))
        put(d, "jaw", rot=(3 + 12 * ramp(t, 0.3, 0.45) * (1 - ramp(t, 0.6, L)), 0, 0))
        k = ramp(t, 0.1, 0.3) * (1 - ramp(t, 0.6, L))
        put(d, "leg_back_left", rot=(-10 * k, 0, 0))
        put(d, "leg_back_right", rot=(-10 * k, 0, 0))
        put(d, "leg_front_left", rot=(8 * k, 0, 0))
        follow(d, tail, lambda tt: (-12 * ramp(tt, 0.25, 0.45), 0, 8 * ramp(tt, 0.25, 0.45)), t, lag=0.05, t0=0)
        return d
    out.append(clip(m, "attack.strike", L, False, strike))

    # ---- cast: braces, mouth opens, a Cero builds in the jaws and fires
    L = 1.5
    nk = track([(0, Z), (0.4, (-12, 0, 0), "out"), (1.1, (-13, 0, 0)), (1.25, (-22, 0, 0), "out"), (L, Z)])
    jw = track([(0, (2, 0, 0)), (0.4, (35, 0, 0), "out"), (1.1, (36, 0, 0)), (1.25, (42, 0, 0)), (L, (2, 0, 0))])
    rp = track([(0, Z), (0.4, (0, -1.0, 0), "out"), (1.1, (0, -1.0, 0)), (1.25, (0, -0.6, 2.0), "out"), (L, Z)])

    def cast(t):
        d = {}
        tr = 0.6 * math.sin(t * 50) if 0.45 < t < 1.1 else 0
        put(d, "neck", rot=vadd(nk(t), (tr, tr, 0)))
        put(d, "jaw", rot=jw(t))
        put(d, "root", pos=rp(t))
        k = ramp(t, 0, 0.4) * (1 - ramp(t, 1.25, L))
        put(d, "leg_front_left", rot=(-12 * k, 0, 0))
        put(d, "leg_front_right", rot=(-12 * k, 0, 0))
        put(d, "leg_back_left", rot=(10 * k, 0, 0))
        put(d, "leg_back_right", rot=(10 * k, 0, 0))
        follow(d, tail, lambda tt: (-15 * ramp(tt, 0, 0.4), 0, 0), t, lag=0.05, t0=0)
        return d
    out.append(clip(m, "attack.cast", L, False, cast))

    # ---- special: the charge - paws the ground twice, drops the horns and drives forward
    L = 1.8
    paw_ = track([(0, Z), (0.18, (-35, 0, 0), "out"), (0.32, (25, 0, 0), "in"), (0.48, (-35, 0, 0), "out"),
                  (0.62, (25, 0, 0), "in"), (0.75, Z)])
    nk = track([(0, Z), (0.6, (14, 0, 0)), (0.85, (30, 0, 0), "out"), (1.25, (30, 0, 0)), (1.4, (-25, 0, 0), "in"),
                (L, Z)])
    rp = track([(0, Z), (0.85, (0, -1.5, 1.5), "out"), (1.25, (0, -0.5, -12.0), "in"), (1.4, (0, 0.6, -13.0)),
                (L, Z)])

    def special(t):
        d = {}
        put(d, "leg_front_right", rot=paw_(t))
        put(d, "leg_front_right_lower", rot=(max(0, -paw_(t)[0]) * 1.2, 0, 0))
        put(d, "neck", rot=nk(t))
        put(d, "root", pos=rp(t))
        run = ramp(t, 0.85, 0.95) * (1 - ramp(t, 1.25, 1.4))
        if run > 0:
            dd = {}
            quad_gait(dd, t, 0.4, "bound", amp=36 * run, knee=40 * run)
            for b, ch in dd.items():
                put(d, b, rot=ch["rotation"])
        put(d, "body", rot=(6 * ramp(t, 0.6, 0.85) * (1 - ramp(t, 1.3, L)), 0, 0))
        put(d, "jaw", rot=(3 + 20 * ramp(t, 1.2, 1.4) * (1 - ramp(t, 1.5, L)), 0, 0))
        follow(d, tail, lambda tt: (-30 * ramp(tt, 0.85, 1.0) * (1 - ramp(tt, 1.4, L)), 0, 0), t, lag=0.05, t0=0)
        return d
    out.append(clip(m, "attack.special", L, False, special))

    # ---- hurt
    L = 0.45
    f = track([(0, (0,)), (0.12, (1,), "out"), (L, (0,))])

    def hurt(t):
        k = f(t)[0]
        d = {}
        put(d, "body", rot=(-5 * k, 0, 5 * k))
        put(d, "neck", rot=(-16 * k, 10 * k, 0))
        put(d, "jaw", rot=(2 + 18 * k, 0, 0))
        put(d, "root", pos=(0, 0, 1.2 * k))
        follow(d, tail, lambda tt: (-15 * f(tt)[0], 0, 0), t, lag=0.03, t0=0)
        return d
    out.append(clip(m, "misc.hurt", L, False, hurt))

    # ---- roar: rears the front up a little, head thrown back, bellows
    L = 1.8
    bd = track([(0, Z), (0.45, (-12, 0, 0), "out"), (1.35, (-13, 0, 0)), (L, Z)])
    nk = track([(0, Z), (0.45, (-30, 0, 0), "out"), (1.35, (-32, 0, 0)), (L, Z)])
    jw = track([(0, (2, 0, 0)), (0.45, (40, 0, 0), "out"), (1.35, (42, 0, 0)), (L, (2, 0, 0))])

    def roar(t):
        d = {}
        tr = 0.8 * math.sin(t * 45) if 0.45 < t < 1.35 else 0
        put(d, "body", rot=bd(t))
        put(d, "neck", rot=vadd(nk(t), (tr, 0, tr)))
        put(d, "jaw", rot=jw(t))
        k = -bd(t)[0] / 13
        put(d, "leg_front_left", rot=(-15 * k, 0, 0))
        put(d, "leg_front_right", rot=(-25 * k, 0, 0))
        put(d, "leg_front_right_lower", rot=(35 * k, 0, 0))
        put(d, "leg_back_left", rot=(12 * k, 0, 0))
        put(d, "leg_back_right", rot=(12 * k, 0, 0))
        follow(d, tail, lambda tt: (-25 * (-bd(tt)[0] / 13), 0, 0), t, lag=0.05, t0=0)
        return d
    out.append(clip(m, "misc.roar", L, False, roar))

    # ---- die: front knees buckle first, then it rolls onto its side
    L = 1.9
    bd = track([(0, Z), (0.5, (14, 0, 0), "in"), (1.0, (10, 0, 10)), (1.5, (6, 0, 85), "in"), (L, (6, 0, 80), "bounce")])
    rp = track([(0, Z), (0.5, (0, -4.0, 0), "in"), (1.0, (0, -5.0, 0)), (1.5, (0, -9.0, 0), "in"), (L, (0, -9.5, 0))])
    nk = track([(0, Z), (0.5, (20, 0, 0)), (1.0, (-15, 0, 0)), (L, (15, 0, -20), "bounce")])

    def die(t):
        d = {}
        put(d, "body", rot=bd(t))
        put(d, "root", pos=rp(t))
        put(d, "neck", rot=nk(t))
        put(d, "jaw", rot=(2 + 30 * ramp(t, 0, 0.5), 0, 0))
        k = ramp(t, 0, 0.5)
        for leg in ("front_left", "front_right"):
            put(d, "leg_" + leg, rot=(-40 * k, 0, 0))
            put(d, "leg_%s_lower" % leg, rot=(90 * k, 0, 0))
        k2 = ramp(t, 0.8, 1.4)
        for leg in ("back_left", "back_right"):
            put(d, "leg_" + leg, rot=(30 * k2, 0, 0))
        follow(d, tail, lambda tt: (10 * ramp(tt, 0.5, 1.5), 0, 15 * ramp(tt, 0.5, 1.5)), t, lag=0.06, t0=0)
        return d
    out.append(clip(m, "misc.die", L, "hold", die))
    return out
