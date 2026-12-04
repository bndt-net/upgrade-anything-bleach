"""hollow_mask: Ichigo's Hollow mask - a white bone face shell: rounded skull outline (crown narrower than the
cheeks, the jaw tapering to the chin), curved across the face and front to back, deep eye sockets with black
sclera and yellow irises under a heavy brow, a nose ridge with two slits, a grinning row of separate teeth over
a dark mouth, and the two red stripes down the wearer's left side. Palette from the sprite (items.hollow_mask).

Built as a grid of bone plates: 7 columns on an arc around the face (each turned to face outward) x 7 rows
(each tilted to follow the profile: crown leaning back, brow standing forward, chin tucked in).

Coordinates: worn with an identity `head` transform, the model's [0, 16] cube maps onto the head
(CustomHeadLayer scale 0.625): the head spans 1.6..14.4 on X and Y (0.5 m), the face is the plane z = 1.6 and
looks toward -Z. Low X is the WEARER'S LEFT (entity model: right arm at -X). The mask spans x 1.9..14.1, just
inside the head (0.48 m), curving back to z 3 at its sides so it sits on the face like a mask."""
import math

import numpy as np

import heldkit as hk
import palettes as pl
from heldkit import F, Mat

ID = "hollow_mask"
CXM = 8.0
R = 7.6                         # radius of the face arc
Z0 = 0.35                       # front of the mask at the centre column (the face is at z = 1.6)
STEP = 20.0                     # degrees between columns
COLS = [-2, -1, 0, 1, 2]
T = 0.6                         # shell thickness
# rows: name, y0, y1, z offset at y0, z offset at y1 (positive = further back)
ROWS = [("chin", 1.0, 3.5, 1.5, 0.35), ("mouth", 3.5, 5.9, 0.35, 0.0), ("cheek", 5.9, 7.6, 0.0, -0.25),
        ("eye", 7.6, 9.9, -0.25, -0.25), ("brow", 9.9, 10.9, -0.7, -0.7), ("forehead", 10.9, 12.9, -0.3, 0.35),
        ("crown", 12.9, 14.3, 0.35, 1.5)]
# per column: lowest and highest row index present (rounded skull outline)
SPAN = {0: (0, 6), 1: (0, 6), 2: (1, 6)}
EYE_COLS = (-1, 1)
GRIP = (14.6, 7.0, 3.0)          # the mask is held by its right-hand edge
CLOSE_VIEW = (205.0, -15.0, 0.0)  # preview: front three-quarter


def col_frame(i, zoff=0.0):
    th = math.radians(i * STEP)
    x = CXM + R * math.sin(th)
    z = Z0 + R * (1 - math.cos(th)) + zoff
    return x, z, -i * STEP


def col_width(i):
    return 2 * R * math.sin(math.radians(STEP / 2)) + 0.5


def stripes():
    """Two red stripes on the wearer's left (low X), bending in toward the chin; nose slits dark."""
    def f(P, n, el, d):
        x, y = P[:, 0], P[:, 1]
        bend = np.where(y < 7.0, (7.0 - y) * 0.22, 0.0)
        s1 = (x > 2.9 + bend) & (x < 3.9 + bend)
        s2 = (x > 4.9 + bend) & (x < 5.8 + bend)
        alt = ((s1 | s2) & (y > 1.6)).astype(int)
        nose = (np.abs(x - CXM) > 0.35) & (np.abs(x - CXM) < 0.85) & (y > 6.2) & (y < 7.2)
        alt = np.where(nose, 2, alt)
        dt = np.where((y > 7.4) & (y < 7.9) & (np.abs(x - CXM) > 1.8), 0.8, 0.0)     # under-eye shadow
        return dt, alt
    return f


def iris():
    """Yellow iris with a dark pupil in each eye socket (Hollow eyes: black sclera)."""
    def f(P, n, el, d):
        ex = np.where(P[:, 0] < CXM, CXM - 2.6, CXM + 2.6)
        r = np.hypot(P[:, 0] - ex, (P[:, 1] - 8.7) * 1.1)
        alt = ((r < 0.75) & (r > 0.28)).astype(int)
        return np.zeros(len(P)), alt
    return f


def plate(m, i, y0, y1, zb, zt, mat, w=None, x_off=0.0, fwd=0.0, t=T, name="shell"):
    x, z, ry = col_frame(i)
    w = col_width(i) if w is None else w
    h = y1 - y0
    rx = math.degrees(math.atan2(zt - zb, h))
    L = math.hypot(h, zt - zb) + 0.08
    fr = F((x, y0, z + zb - fwd), ry=ry) @ F((x_off, 0, 0), rx=rx)
    return m.box((-w / 2, -0.04, 0), (w / 2, L, t), mat, fr, name)


def build():
    m = hk.HeldModel(ID, 128)
    m.light_dir = hk.vnorm((-0.3, 0.7, -0.65))     # the face looks toward -Z: light it from the front
    bone = Mat("bone", pl.BONE, tone=2.0, noise=0.14, hl=1.0, rim=0.9, light=0.9,
               pattern=stripes(), alts=[pl.MASK_RED, pl.VOID])
    brow = Mat("brow", pl.BONE, tone=1.4, noise=0.12, hl=1.4, rim=1.1, light=1.0,
               pattern=stripes(), alts=[pl.MASK_RED, pl.VOID])
    tooth = Mat("tooth", pl.BONE, tone=1.3, noise=0.1, hl=0.9, rim=1.2, light=0.8)
    void = Mat("void", pl.VOID, tone=1.8, noise=0.08, hl=0.0, rim=0.0, light=0.3, ao=0.0)
    socket = Mat("socket", pl.VOID, tone=2.4, noise=0.06, hl=0.0, rim=0.0, light=0.2, ao=0.0,
                 pattern=iris(), alts=[pl.GOLD])

    for i in COLS:
        lo, hi = SPAN[abs(i)]
        for k, (name, y0, y1, zb, zt) in enumerate(ROWS):
            if k < lo or k > hi:
                continue
            if name == "eye" and i in EYE_COLS:
                # the socket: an open hole in the shell with a dark recessed back plate
                plate(m, i, y0 - 0.1, y1 + 0.1, zb + 1.0, zt + 1.0, socket, t=0.3, name="socket")
                continue
            if name == "mouth" and abs(i) <= 1:
                # dark mouth recessed behind, a row of upper and lower teeth in front
                plate(m, i, y0, y1, zb + 0.7, zt + 0.7, void, t=0.3, name="mouth")
                w = col_width(i) - 0.5
                for x_off in (-w / 3, 0.0, w / 3):
                    plate(m, i, 4.75, 5.85, 0.05, 0.0, tooth, w=w / 3 - 0.28, x_off=x_off, name="tooth")
                    plate(m, i, 3.55, 4.6, 0.3, 0.12, tooth, w=w / 3 - 0.28, x_off=x_off, name="tooth")
                continue
            mat = brow if name == "brow" else bone
            t = T + 0.25 if name == "brow" else T
            plate(m, i, y0, y1, zb, zt, mat, t=t)
    # brow ridge slanting down toward the nose over each eye (Ichigo's angry slant)
    for s in (-1, 1):
        x, z, ry = col_frame(s)
        fr = F((x, 9.9, z - 0.9), ry=ry) @ F((-s * 0.6, 0, 0), rz=s * 16)
        m.box((-1.7, -0.55, 0), (1.7, 0.25, 0.7), brow, fr, "brow_slant")
    # nose ridge
    x, z, ry = col_frame(0)
    m.box((CXM - 0.45, 6.1, z - 0.55), (CXM + 0.45, 9.7, z + 0.2), brow, None, "nose")

    # ---- display: worn as is; in the hand held by its side like a mask, face out, at its real size (0.5 m)
    m.set_display("head", (0, 0, 0), (0, 0, 0), 1.0)
    for side in ("right", "left"):
        hk.anchored(m, "thirdperson_%shand" % side, (0, 90, 0), 0.62, GRIP)
        hk.anchored(m, "firstperson_%shand" % side, (0, 185, -10), 0.42, GRIP, nudge=(-3, 5, -2))
    m.true_length = None
    return m
