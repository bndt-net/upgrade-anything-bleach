"""hihio_zabimaru: Renji's Bankai - a giant snake skeleton of bone segments strung on glowing red spirit-thread, held
by the bone tail-hilt wrapped in red cord; the head section rises in an S (the full length lashes out in the game;
this is the part that reads in the hand). ~1.9 m.
  * each vertebra: a bone body with a dark suture ring, a forward-hooked dorsal fang (Zabimaru's Shikai fang grown
    into bone), two side ribs, and a tuft of red fur between the segments;
  * the skull: a baboon-snake skull - a broad cranium with flaring cheekbones, a heavy brow over deep sockets with
    glowing red eyes, a long two-step muzzle with ridges and nostril pits, a dark mouth line, two big curved canines
    above and below and rows of smaller teeth, the lower jaw dropped open;
  * the mane: a thick collar of red fur tufts radiating back from behind the skull, longest over the top so it
    streams back along the neck, and a second shorter ring over the first vertebra. Fur is drawn in hard strands.
Palette from the sprite (weapons.hihio_zabimaru): bone, red fur, dark sockets.
Glows: the eyes (15) and the spirit-thread (8)."""
import math

import heldkit as hk
import palettes as pl
import soulblade_parts as sb
import swordparts as sp
from heldkit import F, Mat

ID = "hihio_zabimaru"
CX, CZ = 8.0, 8.0
POMMEL = -15.6
GRIP = (CX, -11.0, CZ)


def vertebra(m, fr, L, W, mats):
    """One bone segment on local +Y of fr: a body, a suture ring, a hooked dorsal fang on the back (-X), two side
    ribs, a red tuft between segments and the glowing thread to the next."""
    bone, bone_dk, fur, thread, fang = mats
    m.box((-W / 2, 0, -W * 0.42), (W / 2, L, W * 0.42), bone, fr, "vert")
    m.box((-W / 2 - 0.3, L * 0.2, -W * 0.3), (W / 2 + 0.3, L * 0.55, W * 0.3), bone_dk, fr, "vert_ring")
    # dorsal fang: leans forward, then hooks
    f1 = fr @ F((-W / 2 + 0.1, L * 0.3, 0), rz=55)
    m.box((-0.5, 0, -0.42), (0.5, W * 0.55, 0.42), fang, f1, "dorsal")
    f2 = f1 @ F((0, W * 0.55 - 0.05, 0), rz=-38)
    m.box((-0.32, 0, -0.28), (0.3, W * 0.42, 0.28), fang, f2, "dorsal")
    for sz in (-1, 1):
        f = fr @ F((W * 0.2, L * 0.45, sz * W * 0.4), rx=sz * 70, rz=-25)
        m.box((-0.3, 0, -0.3), (0.3, W * 0.55, 0.3), bone_dk, f, "rib")
    # red fur tuft on the back between segments
    sb.spike(m, fr @ F((-W / 2 + 0.2, L - 0.3, 0), rz=118), W * 0.95, W * 0.75, W * 0.6, [fur], steps=3, curl=10,
             name="tuft")
    m.box((-0.35, L - 0.1, -0.35), (0.35, L + 0.75, 0.35), thread, fr, "thread")


def build():
    m = hk.HeldModel(ID, 128)
    bone = Mat("bone", sb.BONE_W, tone=2.4, noise=0.05, hl=1.4, rim=1.2, pattern=sb.seams(1.7, 1, 0.09, 1.8, 0.4))
    bone_sk = Mat("bone_sk", sb.BONE_W, tone=2.0, noise=0.05, hl=1.4, rim=1.2)
    bone_dk = Mat("bone_dk", sb.BONE_W, tone=4.6, noise=0.05, hl=1.2, rim=1.2)
    fang = Mat("fang", sb.BONE_W, tone=1.2, noise=0.0, hl=0.8, rim=1.4)
    fur = Mat("fur", sb.MANE, tone=3.0, noise=0.0, hl=0.6, rim=0.9, light=0.6, pattern=sb.strands(2.2, 1.1))
    fur_dk = Mat("fur_dk", sb.MANE, tone=4.4, noise=0.0, hl=0.6, rim=0.9, light=0.6, pattern=sb.strands(2.2, 1.1, 5.0))
    thread = Mat("thread", sb.RED_EDGE, tone=1.4, noise=0.05, hl=0.6, rim=0.5, emit=8)
    void = Mat("void", sb.SOCKET, tone=2.4, noise=0.0, hl=0.0, rim=0.0, ao=0.0)
    eye = Mat("eye", sb.EYE_RED, tone=2.0, noise=0.0, hl=0.0, rim=0.0, light=0.0, ao=0.0, emit=15)
    tooth = Mat("tooth", sb.BONE_W, tone=0.8, noise=0.0, hl=0.6, rim=1.4)
    mats = (bone, bone_dk, fur, thread, fang)
    base = hk.Frame(t=(CX, 0, CZ))
    # ---- hilt: the tail bone, wrapped in red cord
    wrap = Mat("wrap", pl.RENJI_WRAP, tone=2.8, noise=0.05, hl=0.9, rim=0.8, pattern=sb.diag_wrap(0.9, 0.25, 1.4))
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

    # ---- the skull (local +Y along the muzzle, -X the top, +X the jaw side: down when held)
    sk = fr @ F(rz=-10)
    m.box((-2.6, -0.4, -2.0), (1.6, 4.0, 2.0), bone_sk, sk, "cranium")
    m.box((-2.1, 0.4, -2.5), (1.2, 3.5, 2.5), bone_sk, sk, "cheeks")
    m.box((-3.1, 2.6, -2.3), (-2.1, 4.4, 2.3), bone_dk, sk, "brow")
    m.box((-2.9, -0.2, -1.0), (-2.4, 2.8, 1.0), bone_dk, sk, "crest")
    for sz in (-1, 1):
        m.box((-2.3, 2.3, sz * 2.25 - 0.32), (-0.7, 4.0, sz * 2.25 + 0.32), void, sk, "socket")
        m.box((-1.9, 2.8, sz * 2.45 - 0.16), (-1.2, 3.5, sz * 2.45 + 0.16), eye, sk, "eye")
    # muzzle: two steps, ridged, nostril pits, mouth line
    m.box((-2.2, 3.9, -1.7), (1.0, 8.0, 1.7), bone_sk, sk, "muzzle")
    m.box((-1.9, 7.9, -1.35), (0.85, 10.6, 1.35), bone_sk, sk, "muzzle2")
    m.box((-1.6, 10.5, -1.0), (0.55, 11.5, 1.0), bone_dk, sk, "nose")
    for sz in (-1, 1):
        m.box((-2.45, 4.2, sz * 1.0 - 0.3), (-2.0, 9.4, sz * 1.0 + 0.3), bone_dk, sk, "muzzle_ridge")
        m.box((-1.75, 10.7, sz * 0.48 - 0.2), (-1.45, 11.3, sz * 0.48 + 0.2), void, sk, "nostril")
    m.box((0.85, 4.0, -1.55), (1.1, 10.2, 1.55), void, sk, "mouth")
    for k in range(4):
        y = 5.0 + k * 1.1
        for sz in (-1, 1):
            sb.spike(m, sk @ F((1.0, y, sz * 1.05), rz=-90), 0.9, 0.5, 0.45, [tooth], steps=2, name="tooth")
    for sz in (-1, 1):       # upper canines: big, curving back
        sb.spike(m, sk @ F((0.9, 9.4, sz * 1.0), rz=-100), 3.1, 1.05, 0.8, [fang, tooth], steps=3, curl=-14,
                 name="canine")
    # lower jaw, dropped open
    jaw = sk @ F((1.4, 1.2, 0), rz=-30)
    m.box((0.0, 0, -1.6), (1.3, 6.0, 1.6), bone_sk, jaw, "jaw")
    m.box((0.1, 5.9, -1.25), (1.15, 8.6, 1.25), bone_sk, jaw, "jaw_front")
    m.box((0.6, 1.0, -1.75), (1.4, 4.0, 1.75), bone_dk, jaw, "jaw_hinge")
    for k in range(3):
        y = 3.0 + k * 1.3
        for sz in (-1, 1):
            sb.spike(m, jaw @ F((0.05, y, sz * 0.95), rz=90), 0.8, 0.45, 0.4, [tooth], steps=2, name="tooth")
    for sz in (-1, 1):       # lower canines
        sb.spike(m, jaw @ F((0.1, 7.6, sz * 0.8), rz=94), 2.0, 0.8, 0.7, [fang, tooth], steps=3, curl=12,
                 name="canine")

    # ---- the mane: a collar of red fur tufts behind the skull, longest over the top, and a shorter ring behind it
    for ring_y, r0, n, l0, l1 in ((0.6, 1.6, 10, 3.6, 7.6), (-2.6, 1.2, 8, 2.6, 4.8)):
        for i in range(n):
            a = 360.0 * i / n + (18.0 if ring_y < 0 else 0.0)
            top = (1 + math.cos(math.radians(a - 180))) / 2      # 1 over the top (-X), 0 under the jaw
            ln = l0 + (l1 - l0) * top
            f = sk @ F((0, ring_y, 0), ry=a) @ F((r0, 0, 0), rz=-140 - 25 * top)
            sb.spike(m, f, ln, 1.9 - 0.5 * (1 - top), 1.2, [fur if i % 2 == 0 else fur_dk, fur, fur_dk], steps=3,
                     curl=10, name="mane")
    hk.sword_display(m, GRIP, tp_rot=(0, 90, -10), fp_rot=(0, 105, 18), fp_nudge=(0, 1.5, 0))
    return m
