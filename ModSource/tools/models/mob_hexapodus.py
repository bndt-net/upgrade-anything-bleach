"""Hexapodus (second generation): the six-legged crawler.

A low, compact dark purple-brown body - a small thorax and a swollen abdomen tilted up behind it - carried
between six long spindly legs whose knees rise above the back and whose tips stab the ground well out to the
sides (a spider's stance, wide rather than tall). The face is one big round white mask filling the front of the
body: red eyes, a wide toothy grin split by a separate jaw. Bristles along the abdomen, a Hollow hole on its back.
Hitbox 1.8 x 1.4 blocks (28.8 x 22.4 px). Bones: root, body, head, jaw, cero, abdomen,
leg_left_1..3 / leg_right_1..3 (+_lower).
"""
import math

from geo import Model
from parts import hole, cero_marker
from registry import mob
from sculpt import blob, limb, spike, rseg, oseg, smat, plate, curve, lerp, vadd
from anims2 import track, put, clip, follow, wave
from kit_hollow import eye_socket, ramp

RED = "#ff3b30"
LEGS = [("1", -3.6, -30), ("2", 0.4, 0), ("3", 4.2, 32)]     # (index, z at the hip, splay angle in degrees)


@mob("hexapodus")
def hexapodus():
    m = Model("hexapodus", density=2.0, tex_max=512, rig="crawler")
    skin = smat(m, "skin", "#4e3746", light="#6b4f60", dark="#3a2834", edge="#1e141b", style="hide", mottle=0.05)
    skin_dk = smat(m, "skin_dk", "#35252f", light="#4a3542", dark="#271b23", edge="#120c10", style="hide")
    mask = smat(m, "mask", "#ece8dc", light="#fdfbf4", dark="#c9c2b1", edge="#8a8273", style="ivory", ao=0.08,
                curve=0.05)
    teeth = smat(m, "teeth", "#f4f1e7", light="#ffffff", dark="#d2ccbc", edge="#948c7e", style="ivory", ao=0.0)
    claw = smat(m, "claw", "#d8d0bf", light="#eee8da", dark="#a89e8a", edge="#625a4c", style="ivory")
    mouth = m.mat("mouth", "#2a1014", style="flat")

    body = m.bone("body", "root", (0, 12.0, 0))
    blob(body, (0, 12.2, 0.6), (5.0, 3.4, 5.2), skin, layers=3)                        # thorax
    blob(body, (0, 9.6, 0.4), (3.6, 1.6, 4.2), skin_dk, layers=2, ring=2)              # underside
    ab = m.bone("abdomen", "body", (0, 13.0, 5.0))
    blob(ab, (0, 14.6, 10.0), (5.6, 4.8, 6.2), skin, layers=4, rot=(-16, 0, 0))
    for i in range(5):                                                                   # dark bands
        z = 6.2 + i * 2.2
        y = 14.6 + 4.4 * math.sin(math.pi * (0.2 + 0.6 * i / 4)) * 0.95 - 0.4
        rseg(ab, (-4.6 + 0.4 * abs(i - 2), y - 1.4, z), (4.6 - 0.4 * abs(i - 2), y - 1.4, z), 1.0, 1.0, skin_dk, k=1.0)
    for i in range(6):                                                                   # bristles
        a = -50 + i * 20
        r = math.radians(a)
        base = (4.0 * math.sin(r) * 0.6, 18.6 - abs(i - 2.5) * 0.3, 10.0 + 4.2 * math.cos(r) * 0.5)
        spike(ab, base, vadd(base, (math.sin(r) * 1.4, 2.4, 1.2)), 0.9, skin_dk, n=1)
    hole(ab, (0, 19.0, 9.2), (2.8, 2.8), "up", rim_mat=skin_dk, rim=0.5, depth=0.5)

    # ------------------------------------------------------------------ the round mask face
    head = m.bone("head", "body", (0, 12.5, -3.5))
    blob(head, (0, 13.0, -4.6), (4.4, 4.2, 2.6), skin, layers=3, ring=2)
    plate(head, (0, 14.2, -6.4), 11.0, 9.6, 2.2, mask, layers=6, bulge=1.2)
    for sx in (-1, 1):
        rseg(head, (sx * 0.8, 18.2, -8.6), (sx * 4.2, 17.0, -8.0), 1.4, 1.0, mask, k=0.8)       # brow
        eye_socket(head, (sx * 2.4, 15.8, -8.9), (2.6, 1.8), RED, yaw=-sx * 14, iris_frac=0.5)
    # wide grin: dark band and pointed teeth
    for i in range(8):
        x0, x1 = -4.4 + 1.1 * i, -4.4 + 1.1 * (i + 1)
        y = lambda x: 12.4 + 0.08 * x * x
        oseg(head, (x0, y(x0), -8.3 + 0.03 * x0 * x0), (x1, y(x1), -8.3 + 0.03 * x1 * x1), 0.6, 1.8, mouth, overlap=0.3,
             dens=2.0)
    for i in range(7):
        x = -3.6 + 1.2 * i
        spike(head, (x, 13.2 + 0.08 * x * x, -8.8 + 0.03 * x * x), (x, 11.9 + 0.08 * x * x, -8.9 + 0.03 * x * x), 0.8,
              teeth, n=1, w1=0.25)
    jaw = m.bone("jaw", "head", (0, 11.6, -4.0))
    plate(jaw, (0, 10.0, -6.2), 8.4, 3.2, 1.8, mask, layers=2, bulge=0.8)
    for i in range(6):
        x = -3.0 + 1.2 * i
        spike(jaw, (x, 11.0 + 0.06 * x * x, -8.0), (x, 12.0 + 0.06 * x * x, -8.1), 0.7, teeth, n=1, w1=0.25)
    cero_marker(m, "jaw", (0, 12.0, -10.0))

    # ------------------------------------------------------------------ six spindly legs
    for side, sgn in (("left", 1), ("right", -1)):
        for idx, z0, spl in LEGS:
            r = math.radians(spl)
            hip = (sgn * 4.2, 12.6, z0)
            out_ = (sgn * math.cos(r), 0, math.sin(r))
            knee = (hip[0] + out_[0] * 7.0, 20.4 - abs(spl) * 0.02, hip[2] + out_[2] * 7.0)
            foot = (hip[0] + out_[0] * 13.5, 0.0, hip[2] + out_[2] * 13.5)
            leg = m.bone("leg_%s_%s" % (side, idx), "body", hip)
            blob(leg, hip, (1.4, 1.4, 1.4), skin, layers=1, ring=2)
            limb(leg, [hip, lerp(hip, knee, 0.5), knee], [1.9, 1.5, 1.2], skin, sub=1)
            low = m.bone("leg_%s_%s_lower" % (side, idx), "leg_%s_%s" % (side, idx), knee)
            blob(low, knee, (0.9, 0.9, 0.9), skin_dk, layers=1, ring=2)
            mid = lerp(knee, foot, 0.55)
            mid = (mid[0] + out_[0] * 1.0, mid[1] + 1.0, mid[2] + out_[2] * 1.0)
            limb(low, [knee, mid], [1.2, 0.95], skin)
            spike(low, mid, lerp(mid, foot, 0.7), 0.95, skin_dk, w1=0.6, n=1)
            spike(low, lerp(mid, foot, 0.68), foot, 0.65, claw, n=2, w1=0.2)

    m.params.update(anims=hexapodus_anims)
    return m


# ============================================================================= animations
def _legs():
    return [("left", i) for i in "123"] + [("right", i) for i in "123"]


def hexapodus_anims(m):
    out = []
    Z = (0, 0, 0)
    tripod_a = {("left", "1"), ("right", "2"), ("left", "3")}

    def leg(d, side, i, lift, swing):
        """lift > 0 raises the leg (rotates it up about the body axis); swing moves it forward/back."""
        sg = 1 if side == "left" else -1
        put(d, "leg_%s_%s" % (side, i), rot=(0, swing * sg, -sg * lift))
        put(d, "leg_%s_%s_lower" % (side, i), rot=(0, 0, sg * lift * 0.5))

    # ---- idle: twitchy - legs shift one at a time, the abdomen pulses, the jaw chatters
    L = 2.4

    def idle(t):
        d = {}
        put(d, "abdomen", rot=(2 * wave(t, L / 2), 0, 0), scl=(1 + 0.03 * wave(t, L / 2), 1 + 0.03 * wave(t, L / 2), 1))
        put(d, "body", pos=(0, 0.3 * wave(t, L), 0))
        put(d, "head", rot=(2 * wave(t, L, 0.2), 6 * max(0, wave(t, L, 0.6)) ** 6 - 6 * max(0, wave(t, L, 0.1)) ** 6, 0))
        put(d, "jaw", rot=(3 + 6 * abs(math.sin(t * 25)) * (1 if 1.0 < t < 1.3 else 0), 0, 0))
        for k, (side, i) in enumerate(_legs()):
            tw = max(0, wave(t, L, 0.17 * k)) ** 10
            leg(d, side, i, 10 * tw, 4 * tw)
        return d
    out.append(clip(m, "misc.idle", L, True, idle, fps=12))

    # ---- walk: alternating tripods, quick and skittering
    L = 0.5

    def walk(t):
        d = {}
        for side, i in _legs():
            ph = 0.0 if (side, i) in tripod_a else 0.5
            s = wave(t, L, ph)
            lift = max(0, wave(t, L, ph + 0.25))
            leg(d, side, i, 16 * lift, 18 * s)
        put(d, "body", pos=(0, 0.5 * abs(wave(t, L / 2)), 0), rot=(0, 2 * wave(t, L), 2 * wave(t, L, 0.25)))
        put(d, "abdomen", rot=(3 * wave(t, L / 2, 0.2), 0, 0))
        put(d, "jaw", rot=(6, 0, 0))
        return d
    out.append(clip(m, "move.walk", L, True, walk))

    # ---- strike: rears the front, both front legs stab down, then a bite
    L = 0.7
    bd = track([(0, Z), (0.25, (-18, 0, 0), "out"), (0.38, (8, 0, 0), "in"), (0.5, (6, 0, 0)), (L, Z)])
    fl = track([(0, (0,)), (0.25, (40,), "out"), (0.38, (-10,), "in"), (0.5, (-8,)), (L, (0,))])
    jw = track([(0, (3, 0, 0)), (0.3, (40, 0, 0), "out"), (0.45, (0, 0, 0), "in"), (L, (3, 0, 0))])

    def strike(t):
        d = {}
        put(d, "body", rot=bd(t))
        put(d, "abdomen", rot=(-bd(t)[0] * 0.5, 0, 0))
        put(d, "jaw", rot=jw(t))
        for side in ("left", "right"):
            leg(d, side, "1", fl(t)[0], -fl(t)[0] * 0.5)
            leg(d, side, "3", -bd(t)[0] * 0.4, 0)
        put(d, "root", pos=(0, 0, -2.0 * ramp(t, 0.25, 0.38) * (1 - ramp(t, 0.5, L))))
        return d
    out.append(clip(m, "attack.strike", L, False, strike))

    # ---- cast: (no ranged shot) a chittering threat display - legs raised, mask shaking
    L = 1.2
    k_ = track([(0, (0,)), (0.3, (1,), "out"), (0.9, (1,)), (L, (0,))])

    def cast(t):
        d = {}
        k = k_(t)[0]
        put(d, "body", rot=(-12 * k, 0, 0), pos=(0, 2 * k, 0))
        put(d, "head", rot=(0, 0, 4 * math.sin(t * 40) * k))
        put(d, "jaw", rot=(3 + 25 * k * abs(math.sin(t * 18)), 0, 0))
        for side in ("left", "right"):
            leg(d, side, "1", 45 * k, -10 * k)
            leg(d, side, "2", 15 * k, 0)
        return d
    out.append(clip(m, "attack.cast", L, False, cast))

    # ---- special: the leap - crouches flat, springs forward with legs splayed, lands
    L = 1.3
    rp = track([(0, Z), (0.4, (0, -3.0, 1.0), "out"), (0.55, (0, -3.2, 1.0)), (0.8, (0, 10.0, -7.0), "out"),
                (1.0, (0, 0.0, -10.0), "in"), (1.1, (0, -1.5, -10.0), "out"), (L, Z)])
    bd = track([(0, Z), (0.55, (4, 0, 0)), (0.75, (-20, 0, 0), "out"), (1.0, (12, 0, 0), "in"), (L, Z)])
    spread = track([(0, (0,)), (0.4, (-10,), "out"), (0.6, (-12,)), (0.8, (30,), "out"), (1.0, (5,), "in"), (L, (0,))])

    def special(t):
        d = {}
        put(d, "root", pos=rp(t))
        put(d, "body", rot=bd(t))
        put(d, "jaw", rot=(3 + 35 * ramp(t, 0.6, 0.8) * (1 - ramp(t, 1.0, 1.1)), 0, 0))
        for side, i in _legs():
            leg(d, side, i, spread(t)[0], (-15 if i == "1" else (15 if i == "3" else 0)) * ramp(t, 0.6, 0.8) *
                (1 - ramp(t, 1.0, L)))
        return d
    out.append(clip(m, "attack.special", L, False, special))

    # ---- hurt
    L = 0.35
    f = track([(0, (0,)), (0.08, (1,), "out"), (L, (0,))])

    def hurt(t):
        k = f(t)[0]
        d = {}
        put(d, "body", rot=(-10 * k, 8 * k, 6 * k))
        put(d, "jaw", rot=(3 + 25 * k, 0, 0))
        for side, i in _legs():
            leg(d, side, i, 15 * k, 0)
        return d
    out.append(clip(m, "misc.hurt", L, False, hurt))

    # ---- die: flips onto its back, legs curl in and twitch still
    L = 1.6
    rr = track([(0, Z), (0.3, (0, 0, -8), "out"), (0.8, (0, 0, 175), "in"), (L, (0, 0, 172), "bounce")])
    rp = track([(0, Z), (0.5, (0, 8.0, 0), "out"), (0.8, (0, 19.0, 0), "in"), (L, (0, 18.5, 0))])
    curl = track([(0, (0,)), (0.8, (20,)), (1.2, (55,), "out"), (L, (60,))])

    def die(t):
        d = {}
        put(d, "root", rot=rr(t), pos=rp(t))
        c = curl(t)[0]
        tw = 6 * math.sin(t * 30) * (1 - ramp(t, 0.9, L))
        for side, i in _legs():
            sg = 1 if side == "left" else -1
            put(d, "leg_%s_%s" % (side, i), rot=(0, 0, sg * (c * 0.5 + tw)))
            put(d, "leg_%s_%s_lower" % (side, i), rot=(0, 0, sg * c * 0.8))
        put(d, "jaw", rot=(3 + 30 * ramp(t, 0, 0.4), 0, 0))
        return d
    out.append(clip(m, "misc.die", L, "hold", die))
    return out
