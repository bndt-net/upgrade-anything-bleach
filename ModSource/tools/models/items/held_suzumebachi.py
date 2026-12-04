"""suzumebachi: Soi Fon's Shikai "Sting all enemies to death" - not a blade at all: a black-and-gold vambrace on the
forearm, coloured like a hornet, with a chain running down the back of the hand to a ring over the fingers, and on
the ring a long gold stinger (about twice a finger long) pointing out of the fist.

Built in the arm frame (heldkit.arm_display): one unit = one pixel of the player's arm; +Y forward out of the fist,
+Z up the arm, the arm box x 6..10, y 6..10, z 6.5..18.5. Symmetric in X (the left hand needs no extra turn), so
the hand plates and the chain are on both sides.

The vambrace is articulated: a flared black cuff at the wrist, four overlapping gold lames with black lower rims
(the hornet bands), a black elbow rim, a raised gold ridge down the front and back, pointed gold plates over the
back of the hand, the finger ring with a black socket, and the stinger: a flat, ridged, double-edged gold spike in
four tapering sections with black joints, ending in a fine point. ~0.38 m fist to point. No glow."""
import numpy as np

import heldkit as hk
import palettes as pl
import swordparts as sp
import setb_parts as sb
from heldkit import F, Mat

ID = "suzumebachi"
CLOSE_VIEW = (55.0, -25.0, -30.0)


def build():
    m = hk.HeldModel(ID, 128)
    gold = Mat("gold", sb.GOLD_HI, tone=2.4, noise=0.03, hl=1.6, rim=1.0)
    gold_dk = Mat("gold_dk", sb.GOLD_HI, tone=3.6, noise=0.03, hl=1.3, rim=1.0)
    black = Mat("black", sb.HORNET_BLACK, tone=2.6, noise=0.03, hl=1.4, rim=0.5)
    black_hi = Mat("black_hi", sb.HORNET_BLACK, tone=1.6, noise=0.03, hl=1.6, rim=0.6)
    sting = Mat("sting", sb.GOLD_HI, tone=2.6, noise=0.02, streak=0.2, hl=1.5, rim=0.8)
    sting_edge = Mat("sting_edge", sb.GOLD_HI, tone=1.3, noise=0.0, hl=0.8, rim=0.6)
    C = 8.0                                     # arm axis x = y = 8

    def band(z0, z1, h, mat, name):
        m.box((C - h, C - h, z0), (C + h, C + h, z1), mat, None, name)

    # ---- vambrace: a black sleeve, a flared gold wrist cuff, a black elbow rim with a gold edge
    top = 15.6
    band(9.9, top, 2.3, black, "sleeve")
    band(9.25, 10.15, 2.62, gold, "cuff")
    band(9.1, 9.35, 2.5, black, "cuff_rim")
    band(top - 0.7, top, 2.45, black_hi, "elbow_rim")
    band(top - 0.95, top - 0.65, 2.52, gold_dk, "elbow_rim")
    # hornet chevrons on all four faces: gold V-plates pointing down the arm toward the fist, black between
    for k in range(3):
        zc = 11.0 + 1.35 * k
        ln, w, alpha = 2.1 - 0.15 * k, 0.6, 58.0
        for face in range(4):
            R = hk.Rz(90 * face)
            for s in (-1, 1):
                # a bar in the face plane from the V's point, up the arm and out to one side
                th = 90.0 - alpha if s > 0 else 90.0 + alpha
                fr = hk.Frame(R, (C, C, 0)) @ F((2.28, 0.0, zc), rx=th)
                m.box((0.0, -0.25, -w / 2), (0.3, ln, w / 2), gold, fr, "chevron")
    # ---- hand plates over the back of the hand: pointed, both X sides
    for xs in (-1, 1):
        x0, x1 = (C + 2.0, C + 2.42) if xs > 0 else (C - 2.42, C - 2.0)
        m.box((x0, C - 1.6, 8.0), (x1, C + 1.6, 9.4), gold, None, "hand_plate")
        m.box((x0, C - 1.05, 7.2), (x1, C + 1.05, 8.05), gold, None, "hand_plate")
        m.box((x0, C - 0.5, 6.6), (x1, C + 0.5, 7.25), gold_dk, None, "hand_plate")
        m.box((x0 + xs * 0.1, C - 1.7, 9.35), (x1 + xs * 0.1, C + 1.7, 9.6), black, None, "hand_rim")
    # ---- the finger ring round the front of the fist, and the stinger's socket on it
    m.box((C - 2.25, C + 1.75, 6.7), (C + 2.25, C + 2.3, 7.7), black, None, "ring")
    m.box((C - 2.25, C - 2.3, 6.7), (C + 2.25, C - 1.75, 7.7), black, None, "ring")
    m.box((C - 2.3, C - 1.8, 6.7), (C - 1.75, C + 1.8, 7.7), black, None, "ring")
    m.box((C + 1.75, C - 1.8, 6.7), (C + 2.3, C + 1.8, 7.7), black, None, "ring")
    sf = F((C, C + 2.25, 7.2), rx=-6)           # local +Y = forward along the stinger
    m.octagon(sf, 0.0, 0.9, 0.78, black_hi, "socket")
    m.octagon(sf, 0.85, 1.25, 0.95, gold_dk, "socket")
    # ---- the stinger: flat (wide in X, thin in Z), a raised ridge, four sections with black joints
    secs = [(1.25, 2.6, 1.5, 1.2), (3.85, 2.3, 1.2, 0.9), (6.15, 2.0, 0.9, 0.6), (8.15, 1.7, 0.6, 0.3)]
    for i, (y0, ln, w0, w1) in enumerate(secs):
        n = 2
        for k in range(n):
            ya, yb = y0 + ln * k / n, y0 + ln * (k + 1) / n
            w = w0 + (w1 - w0) * (k + 0.5) / n
            m.box((-w / 2, ya, -0.18), (w / 2, yb + 0.02, 0.18), sting_edge, sf, "sting")
            m.box((-w * 0.32, ya, -0.32), (w * 0.32, yb + 0.02, 0.32), sting, sf, "sting_ridge")
        if i < len(secs) - 1:
            m.box((-w1 * 0.45, y0 + ln - 0.02, -0.36), (w1 * 0.45, y0 + ln + 0.17, 0.36), black, sf, "sting_joint")
    m.box((-0.13, 9.83, -0.13), (0.13, 10.9, 0.13), sting_edge, sf, "sting_point")
    # ---- the chain: from the cuff down the side of the hand to the ring, sagging out a little; both sides
    for xs in (-1, 1):
        pts = [(C + xs * 2.75, C + 1.2, 9.35), (C + xs * 2.95, C + 1.9, 8.4), (C + xs * 2.7, C + 2.2, 7.7)]
        sp.chain(m, pts, 0.85, 0.5, 0.15, gold_dk, ref=(1, 0, 0), name="chain")
    hk.arm_display(m, (-20, 0, 0), 0.62, fp_nudge=(0, 1, 0))
    m.true_length = 0.38
    return m
