"""hollow_mask: Ichigo's Hollow mask - a white skull-like face shell with two red stripes down the
wearer's left side, open eye holes, a row of teeth, brow ridges. Built as a curved shell of tiles
(columns across the face, each split by height), so the inside is hollow and it reads as a mask.
Palette from the sprite (items.hollow_mask): BONE, red stripes, dark mouth.

Coordinates: worn with an identity `head` transform, the model's [0, 16] cube maps onto the head
(CustomHeadLayer scale 0.625): the head spans 1.6..14.4 on X and Y, the face is the plane z = 1.6 and
looks toward -Z. Low X is the WEARER'S LEFT (entity model: right arm at -X)."""
import math

import numpy as np

import heldkit as hk
import palettes as pl
from heldkit import F, Mat

ID = "hollow_mask"
CXM = 8.0
COLS = [-6.5, -5.2, -3.9, -2.6, -1.3, 0.0, 1.3, 2.6, 3.9, 5.2, 6.5]
CW = 1.3
FACE_Z = 1.6
BULGE = 2.1
T = 0.55                       # shell thickness

# zone boundaries (model y, top to bottom)
TOP, BROW, EYE_LO, MOUTH_HI, MOUTH_MID, MOUTH_LO, BOT = 15.6, 10.9, 8.7, 5.7, 4.55, 3.4, 0.5
EYES = {2.6: (8.9, 10.5), 3.9: (9.3, 10.9)}     # |dx| -> eye hole (lo, hi), slanted
TEETH = {0.0, 1.3, 2.6, 3.9}
GRIP = (14.6, 7.0, 2.0)          # the mask is held by its right-hand edge
CLOSE_VIEW = (205.0, -15.0, 0.0)      # preview: front three-quarter


def z_at(dx, y):
    """Front surface: forward bulge in the middle, wrapping back at the sides, top and chin."""
    u = dx / 7.4
    v = (y - 8.6) / 7.6
    z = FACE_Z - BULGE * (1 - u * u) * (1 - 0.55 * v * v)
    z += 0.3 * max(0.0, abs(dx) - 4.6) ** 2
    return z


def slope(dx, y, h=0.05):
    return ((z_at(dx + h, y) - z_at(dx - h, y)) / (2 * h),
            (z_at(dx, y + h) - z_at(dx, y - h)) / (2 * h))


def col_top(dx):
    """Rounded crown: outer columns stop lower."""
    return 12.2 + (TOP - 12.2) * math.sqrt(max(0.0, 1 - (dx / 7.2) ** 2))


def col_bot(dx):
    """Jaw narrows toward the chin."""
    return BOT + 3.4 * (dx / 7.0) ** 2


def stripes():
    """Two red stripes on the wearer's left (low X), bending in toward the chin; nose slits dark."""
    def f(P, n, el, d):
        x, y = P[:, 0], P[:, 1]
        bend = np.where(y < 8.0, (8.0 - y) * 0.16, 0.0)
        s1 = (x > 4.75 + bend) & (x < 5.95 + bend)
        s2 = (x > 2.25 + bend) & (x < 3.45 + bend)
        alt = ((s1 | s2) & (y > 1.0)).astype(int)
        nose = (np.abs(x - CXM) > 0.6) & (np.abs(x - CXM) < 1.05) & (y > 6.6) & (y < 7.4)
        alt = np.where(nose, 2, alt)
        # cheekbone shadow below the eyes and a soft groove down the middle
        dt = np.where((y > 7.6) & (y < 8.4) & (np.abs(x - CXM) > 1.6), 0.8, 0.0)
        return dt, alt
    return f


def iris():
    """Yellow iris with a dark pupil in each eye socket (Hollow eyes: black sclera)."""
    def f(P, n, el, d):
        ex = np.where(P[:, 0] < CXM, CXM - 3.3, CXM + 3.3)
        r = np.hypot(P[:, 0] - ex, (P[:, 1] - 9.75) * 1.2)
        alt = ((r < 0.62) & (r > 0.22)).astype(int)
        return np.where(alt == 1, 0.0, 0.0), alt
    return f


def tile(m, dx, y0, y1, mat, fwd=0.0, w=None, t=T):
    yc = (y0 + y1) / 2
    sx, sy = slope(dx, yc)
    ry = -math.degrees(math.atan(sx))
    rx = math.degrees(math.atan(sy))
    if w is None:          # wide enough along the slope that neighbouring columns overlap
        w = min(CW * 1.5, CW / math.cos(math.radians(ry)) + 0.35)
    fr = F((CXM + dx, yc, z_at(dx, yc) - fwd), ry=ry, rx=rx)
    h = (y1 - y0) / math.cos(math.radians(rx)) + 0.06
    return m.box((-w / 2, -h / 2, 0), (w / 2, h / 2, t), mat, fr, "shell")


def build():
    m = hk.HeldModel(ID, 128)
    m.light_dir = hk.vnorm((-0.3, 0.7, -0.65))     # the face looks toward -Z: light it from the front
    bone = Mat("bone", pl.BONE, tone=2.0, noise=0.16, hl=1.0, rim=0.9, light=0.9,
               pattern=stripes(), alts=[pl.MASK_RED, pl.VOID])
    brow = Mat("brow", pl.BONE, tone=1.5, noise=0.14, hl=1.4, rim=1.1, light=1.0,
               pattern=stripes(), alts=[pl.MASK_RED, pl.VOID])
    tooth = Mat("tooth", pl.BONE, tone=1.4, noise=0.12, hl=0.9, rim=1.2, light=0.8)
    void = Mat("void", pl.VOID, tone=1.6, noise=0.1, hl=0.0, rim=0.0, light=0.3, ao=0.0)
    socket = Mat("socket", pl.VOID, tone=2.2, noise=0.08, hl=0.0, rim=0.0, light=0.2, ao=0.0,
                 pattern=iris(), alts=[pl.GOLD])

    for dx in COLS:
        a = abs(dx)
        top, bot = col_top(dx), col_bot(dx)
        # forehead in two rows (it curves back toward the crown)
        mid = (top + BROW) / 2 + 0.4
        tile(m, dx, mid, top, bone)
        if a in EYES:
            lo, hi = EYES[a]
            # brow ridge right over the eye: thicker and stands forward
            tile(m, dx, hi, mid, brow, fwd=0.3, t=T + 0.3)
            tile(m, dx, EYE_LO - 0.2, lo, bone)          # under-eye rim
            # dark socket set back inside the hole (black sclera, yellow iris)
            tile(m, dx, lo - 0.1, hi + 0.1, socket, fwd=-0.75, t=0.25)
        else:
            tile(m, dx, BROW, mid, bone)
            tile(m, dx, EYE_LO, BROW, bone)
        if a in TEETH:
            tile(m, dx, MOUTH_HI, EYE_LO, bone)                    # cheeks and nose
            # mouth: dark recess behind, an upper and a lower tooth in front with a gap between
            tile(m, dx, MOUTH_LO, MOUTH_HI, void, fwd=-0.45, w=CW + 0.12, t=0.3)
            tile(m, dx, MOUTH_MID + 0.08, MOUTH_HI - 0.05, tooth, fwd=0.08, w=CW - 0.38, t=T)
            tile(m, dx, MOUTH_LO + 0.05, MOUTH_MID - 0.08, tooth, fwd=0.08, w=CW - 0.38, t=T)
            if bot < MOUTH_LO - 0.2:
                tile(m, dx, bot, MOUTH_LO, bone)                     # chin
        else:
            low = max(bot, BOT)
            tile(m, dx, MOUTH_HI, EYE_LO, bone)
            if low < MOUTH_HI - 0.2:
                tile(m, dx, low, MOUTH_HI, bone)                     # jaw side
    # lip ridges above and below the teeth
    for y0, y1 in ((MOUTH_HI - 0.05, MOUTH_HI + 0.45), (MOUTH_LO - 0.45, MOUTH_LO + 0.05)):
        for dx in (-3.9, -2.6, -1.3, 0.0, 1.3, 2.6, 3.9):
            tile(m, dx, y0, y1, brow, fwd=0.12, w=CW + 0.1, t=T)

    # ---- display: worn as is; in the hand held by its side like a mask, face out
    m.set_display("head", (0, 0, 0), (0, 0, 0), 1.0)
    grip = GRIP
    hk.anchored(m, "thirdperson_righthand", (0, 90, 0), 0.42, grip, nudge=(0, 0, 0))
    hk.anchored(m, "thirdperson_lefthand", (0, 90, 0), 0.42, grip, nudge=(0, 0, 0))
    hk.anchored(m, "firstperson_righthand", (0, 185, -10), 0.42, grip, nudge=(-3, 5, -2))
    hk.anchored(m, "firstperson_lefthand", (0, 185, -10), 0.42, grip, nudge=(-3, 5, -2))
    return m
