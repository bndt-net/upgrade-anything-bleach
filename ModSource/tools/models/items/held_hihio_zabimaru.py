"""hihio_zabimaru: Renji's Bankai - a giant snake skeleton of bone segments strung on red spirit-thread, a red
mane along its neck and a huge snake skull with open jaws. Held by the bone hilt at its tail, the head section
rises in an S (the full length lashes out in the game; this is the part that reads in the hand). ~1.9 m.
Palette from the sprite (weapons.hihio_zabimaru): bone, red fur, dark sockets."""
import numpy as np

import heldkit as hk
import palettes as pl
import swordparts as sp
from heldkit import F, Mat

ID = "hihio_zabimaru"
CX, CZ = 8.0, 8.0
POMMEL = -15.6
GRIP = (CX, -11.0, CZ)


def vertebra(m, fr, L, W, mats):
    """One bone segment on local +Y of fr: a body, a dorsal spike on the back (-X), two side ribs, a red tuft."""
    bone, bone_dk, fur, thread = mats
    m.box((-W / 2, 0, -W * 0.42), (W / 2, L, W * 0.42), bone, fr, "vert")
    m.box((-W / 2 - 0.3, L * 0.15, -W * 0.3), (W / 2 + 0.3, L * 0.6, W * 0.3), bone_dk, fr, "vert_ring")
    sp.tongue(m, fr @ F((-W / 2, L * 0.35, 0), rz=50), W * 0.9, W * 0.45, [bone, bone, bone], curl=-18, steps=3)
    for sz in (-1, 1):
        f = fr @ F((W * 0.2, L * 0.45, sz * W * 0.4), rx=sz * 70, rz=-25)
        m.box((-0.3, 0, -0.3), (0.3, W * 0.55, 0.3), bone_dk, f, "rib")
    # red mane tuft on the back between segments
    sp.tongue(m, fr @ F((-W / 2 + 0.3, L - 0.2, 0), rz=62), W * 0.85, W * 0.6, [fur, fur, fur], curl=-14, steps=3,
              thick=W * 0.7)
    m.box((-0.35, L - 0.1, -0.35), (0.35, L + 0.75, 0.35), thread, fr, "thread")


def build():
    m = hk.HeldModel(ID, 128)
    bone = Mat("bone", pl.BONE, tone=2.6, noise=0.2, hl=1.2, rim=0.9)
    bone_dk = Mat("bone_dk", pl.BONE, tone=4.6, noise=0.2, hl=1.0, rim=0.9)
    fur = Mat("fur", pl.MASK_RED, tone=3.5, noise=0.3, streak=0.6, hl=0.6, rim=0.6)
    thread = Mat("thread", pl.THREAD, tone=1.2, noise=0.15, hl=0.6, rim=0.5, emit=6)
    void = Mat("void", pl.VOID, tone=1.6, noise=0.1, hl=0.0, rim=0.0, ao=0.0)
    tooth = Mat("tooth", pl.BONE, tone=1.4, noise=0.1, hl=0.8, rim=0.9)
    mats = (bone, bone_dk, fur, thread)
    base = hk.Frame(t=(CX, 0, CZ))
    # ---- hilt: the tail bone, wrapped in red cord
    wrap = Mat("wrap", pl.RENJI_WRAP, tone=2.8, noise=0.15, hl=0.8, rim=0.6, pattern=pl.bands_along_y(0.9, 0.3, 0.9))
    m.octagon(base, POMMEL, POMMEL + 1.0, 1.2, bone_dk, "tail_knob")
    m.octagon(base, POMMEL + 0.9, -7.6, 1.0, wrap, "hilt")
    m.octagon(base, -7.7, -6.6, 1.45, bone_dk, "hilt_collar")
    # ---- the segments: an S rising from the hilt, growing toward the head
    fr = base @ F((0, -6.6, 0))
    bends = [16, 8, -14, -20, -6, 18]
    sizes = [(3.4, 2.4), (3.7, 2.8), (3.9, 3.0), (4.0, 3.2), (3.9, 3.3), (3.6, 3.3)]
    for (L, W), bz in zip(sizes, bends):
        fr = fr @ F(rz=bz * 0.5)
        vertebra(m, fr, L, W, mats)
        fr = fr @ F((0, L + 0.6, 0), rz=bz * 0.5)
    # ---- the skull: long snout, heavy brow, open jaw (lower jaw toward the edge side, +X: down when held)
    sk = fr @ F(rz=-10)
    m.box((-2.3, 0, -2.0), (2.1, 4.6, 2.0), bone, sk, "cranium")
    m.box((-2.7, 2.6, -1.7), (-1.9, 5.4, 1.7), bone_dk, sk, "brow")
    m.box((-2.0, 4.5, -1.6), (1.0, 10.4, 1.6), bone, sk, "snout")
    m.box((-1.6, 10.3, -1.2), (0.5, 11.6, 1.2), bone, sk, "nose")
    for sz in (-1, 1):
        m.box((-2.45, 2.9, sz * 1.3 - 0.55), (-1.0, 4.4, sz * 1.3 + 0.55), void, sk, "eye")
        m.box((-1.4, 9.6, sz * 0.6 - 0.25), (-1.0, 10.4, sz * 0.6 + 0.25), void, sk, "nostril")
        # horn-crest of red mane behind the skull
        sp.tongue(m, sk @ F((-1.8, 1.0, sz * 1.2), rz=128, rx=-sz * 20), 6.0, 2.2, [fur, fur, fur], curl=10, steps=3,
                  thick=1.4)
    sp.tongue(m, sk @ F((-2.0, 1.6, 0), rz=110), 6.5, 2.4, [fur, fur, fur], curl=12, steps=3, thick=1.6)
    # upper teeth along the snout, mouth void behind them
    m.box((0.9, 4.6, -1.3), (1.15, 10.0, 1.3), void, sk, "mouth")
    for k in range(5):
        y = 5.0 + k * 1.15
        for sz in (-1, 1):
            m.box((1.0, y, sz * 1.0 - 0.25), (2.0, y + 0.55, sz * 1.0 + 0.25), tooth, sk, "tooth")
    # lower jaw hinged at the back, dropped open
    jaw = sk @ F((1.6, 1.6, 0), rz=-32)
    m.box((0.0, 0, -1.5), (1.2, 8.2, 1.5), bone, jaw, "jaw")
    for k in range(4):
        y = 2.6 + k * 1.3
        for sz in (-1, 1):
            m.box((-0.9, y, sz * 1.0 - 0.22), (0.05, y + 0.5, sz * 1.0 + 0.22), tooth, jaw, "tooth")
    hk.sword_display(m, GRIP, tp_rot=(0, 90, -10), fp_rot=(0, 105, 18), fp_nudge=(0, 1.5, 0))
    return m
