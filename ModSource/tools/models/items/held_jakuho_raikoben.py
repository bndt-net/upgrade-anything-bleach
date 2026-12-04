"""jakuho_raikoben: Soi Fon's Bankai - a gold armour launcher on her right arm that rises over her shoulder into a
face shield with aiming slits, carrying a huge pointed gold missile with black markings (~2.1 m, twice her size).

Built in the arm frame (heldkit.arm_display): one unit = one pixel of the player's arm, +Y forward out of the fist,
+Z up the arm, the arm box x 6..10, y 6..10, z 6.5..18.5; smaller x is toward the player's head (world check:
item (8, 8, 8) is the fist, item x 2..6, y ~15, z 19..26 is just in front of the right half of the face).

  missile   along +Y through the fist: black flared nozzle and four swept fins at the back, a long gold body with
            black bands and four black stripes running its length, a stepped pointed warhead with a black ring and a
            black tip
  launcher  a gold forearm sleeve with black rims that the forearm goes into, two gold clamp rings round the missile,
            a pauldron over the shoulder and a strut up to the face shield: a gold plate with a black frame and three
            horizontal aiming slits, beside the right eye
No glow (it is a weapon of armour plate, not energy)."""
import math

import numpy as np

import heldkit as hk
import palettes as pl
import setb_parts as sb
from heldkit import F, Mat

ID = "jakuho_raikoben"
AXZ = 9.2
AX = hk.Frame(t=(8.0, 0.0, AXZ))        # missile axis along +Y, just above the fist
CLOSE_VIEW = (40.0, -20.0, -35.0)


def stripes4(width=0.16):
    """Four black stripes along the missile (angle about its axis near 0, 90, 180, 270 degrees), alt ramp 1."""
    def f(P, n, el, d):
        a = np.arctan2(P[:, 2] - AXZ, P[:, 0] - 8.0)
        fa = (a / (math.pi / 2)) % 1.0
        sel = (np.minimum(fa, 1 - fa) < width)
        return np.zeros(len(P)), sel.astype(int)
    return f


def build():
    m = hk.HeldModel(ID, 128)
    gold = Mat("gold", sb.GOLD_HI, tone=2.4, noise=0.02, streak=0.0, hl=1.5, rim=0.9, pattern=stripes4(),
               alts=[sb.HORNET_BLACK[1:]])
    gold_pl = Mat("gold_plain", sb.GOLD_HI, tone=2.4, noise=0.02, streak=0.0, hl=1.5, rim=0.9)
    gold_dk = Mat("gold_dk", sb.GOLD_HI, tone=3.8, noise=0.03, hl=1.3, rim=0.9)
    black = Mat("black", sb.HORNET_BLACK, tone=2.4, noise=0.03, hl=1.4, rim=0.5)
    black_hi = Mat("black_hi", sb.HORNET_BLACK, tone=1.4, noise=0.03, hl=1.5, rim=0.6)
    o = m.octagon
    # ---- missile: nozzle and fins
    o(AX, -8.4, -7.6, 3.6, black_hi, "nozzle")
    o(AX, -7.7, -6.6, 3.1, black, "nozzle")
    o(AX, -6.7, -5.4, 3.7, black, "tail")
    for a in (45, 135, 225, 315):
        f = AX @ F(ry=a)
        m.box((3.3, -7.9, -0.28), (6.0, -5.2, 0.28), gold_dk, f, "fin")
        m.box((5.9, -8.3, -0.22), (6.6, -6.4, 0.22), black, f, "fin_tip")
    # ---- body: three gold sections with black bands
    secs = [(-5.5, 1.4), (2.6, 8.6), (9.8, 15.8)]
    for y0, y1 in secs:
        o(AX, y0, y1, 4.5, gold, "body")
    for y0, y1 in ((1.3, 2.7), (8.5, 9.9), (15.7, 16.6)):
        o(AX, y0, y1, 4.65, black, "band")
    # ---- warhead: stepped cone to a point, a black ring, a black tip
    cone = [(16.5, 18.3, 4.55, gold_pl), (18.2, 19.8, 4.35, gold_pl), (19.7, 21.0, 4.0, black),
            (20.9, 22.3, 3.6, gold_pl), (22.2, 23.5, 3.1, gold_pl), (23.4, 24.6, 2.55, gold_pl),
            (24.5, 25.6, 1.95, gold_pl), (25.5, 26.5, 1.35, black_hi), (26.4, 27.3, 0.8, black), (27.2, 27.9, 0.35, black)]
    for y0, y1, r, mat in cone:
        o(AX, y0, y1, r, mat, "warhead")
    # ---- launcher: clamp rings round the missile, the forearm sleeve rising out of it
    for y in (-3.6, 4.4):
        o(AX, y, y + 1.4, 4.95, gold_dk, "clamp")
    m.box((5.5, 5.5, AXZ + 3.6), (10.5, 10.5, 16.0), gold_pl, None, "sleeve")
    m.box((5.3, 5.3, 15.6), (10.7, 10.7, 16.4), black, None, "sleeve_rim")
    m.box((5.3, 5.3, AXZ + 3.3), (10.7, 10.7, AXZ + 4.0), black, None, "sleeve_rim")
    # pauldron over the shoulder (arm top ~18.5) and the strut forward to the face shield
    m.box((5.0, 5.0, 17.6), (11.0, 11.0, 19.4), gold_pl, None, "pauldron")
    m.box((5.4, 5.4, 19.3), (10.6, 10.6, 20.0), black, None, "pauldron")
    m.box((4.0, 9.8, 19.6), (6.0, 15.0, 20.6), gold_dk, None, "strut")
    m.box((4.4, 6.5, 16.4), (5.4, 10.2, 19.8), gold_dk, None, "strut")
    # face shield: a gold plate with a black frame and three aiming slits, beside the right eye
    sh = F((3.6, 15.0, 22.0), rz=-14)
    m.box((-2.6, -0.3, -3.6), (2.6, 0.3, 3.6), gold_pl, sh, "shield")
    m.box((-2.9, -0.2, -3.9), (2.9, 0.2, -3.4), black, sh, "shield_rim")
    m.box((-2.9, -0.2, 3.4), (2.9, 0.2, 3.9), black, sh, "shield_rim")
    m.box((-2.9, -0.2, -3.4), (-2.45, 0.2, 3.4), black, sh, "shield_rim")
    m.box((2.45, -0.2, -3.4), (2.9, 0.2, 3.4), black, sh, "shield_rim")
    for z in (1.1, 0.0, -1.1):
        m.box((-2.0, -0.36, z - 0.22), (2.0, 0.36, z + 0.22), black_hi, sh, "slit")
    m.box((-0.5, 0.2, -3.6), (0.5, 0.55, 3.6), gold_dk, sh, "shield_ridge")
    hk.arm_display(m, (-62, -8, 0), 0.42, fp_nudge=(3, 2, -2))
    m.true_length = (27.9 + 8.4) / 16.0 * hk.M_PER_BLOCK
    return m
