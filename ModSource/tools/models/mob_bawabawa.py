"""Bawabawa (mount, Design/Expansion.md 21.2): a giant, good-natured sand-eel Hollow of the Hueco Mundo dunes.

Design (second generation): a long, thick, round eel body that swims through the sand in a vertical wave - the
head held up off the sand, the neck dipping, the body arching up into a broad hump where the rider sits, the tail
running down into the sand and lifting again into a tall fin. The body is a chain of round tapering segments
(each a bone, so it undulates): pale sandy hide, a darker back stripe, a pale segmented belly of plates, soft
joint rings and a ridge of small bone plates down the neck and tail (none at the seat).
The head is broad and rounded: a domed white bone mask with a centre crest, arched brow ridges over small round
sockets with glowing gold eyes, a bulging snout plate with nostril slits, warm orange painted markings (tear
stripes, cheek dots, a brow chevron), and a huge wide grin that curves up at the corners - a row of upper teeth on
the mask lip, a lower jaw on its own bone with its own teeth and a tongue. Drooping barbels at the mouth corners and
fan fins behind the head.
The rider's touch: a woven blanket (teal with orange and cream bands) over the hump, rolled at both ends and held by
a rope girth, and a rope bit through the mouth corners with reins looping back over the neck.

Hitbox 1.8 wide x 1.5 tall (24 px). The rider (vanilla passenger point = top of the hitbox) sits at y 24 on the
blanket (top 23.6): the empty bone `seat` and the locator `rider` mark it.
Bones: root, body (hump), neck_1, neck_2, head, jaw, fin_left/right, barbel_left/right, seat, tail_1..tail_6.
Animations: exactly the names BawabawaEntity plays: misc.idle, move.walk (a slither wave along the segments),
misc.sit (curled up, resting), misc.hurt, misc.die.

    python ModSource/tools/models/mob_bawabawa.py      # preview only (after generate.py bawabawa):
                                                       # tools/preview/models/bawabawa.png
"""
import json
import math
import os
import sys

from geo import Model
from registry import mob
from sculpt import blob, rseg, oseg, spike, smat, bbox, plate, lerp, vadd, vsub, vmul, vnorm, vlen
from anims2 import track, put, clip, wave
from kit_hollow import ramp

H_SEAT = 24.0       # the vanilla passenger point: top of the 1.5-block hitbox
SEAT_Z = 0.0
ORANGE = "#e2783c"
CREAM = "#f1e4c6"
GOLD = "#ffc93a"

# the spine: (z, centre y, width, height) of the body's cross-section at each joint, head to tail (front is -Z)
NODES = [
    (-17.0, 9.8, 14.4, 12.8),    # 0  head joint
    (-11.0, 11.4, 15.8, 15.0),   # 1  neck_2 | neck_1
    (-5.5, 12.8, 17.2, 18.6),    # 2  neck_1 | body
    (0.0, 13.3, 17.8, 19.4),     # 3  middle of the hump (seat)
    (5.5, 12.7, 17.0, 18.4),     # 4  body | tail_1
    (11.0, 10.6, 15.4, 15.2),    # 5
    (16.5, 8.0, 13.4, 12.6),     # 6
    (21.5, 6.0, 11.0, 10.2),     # 7
    (26.0, 4.7, 8.8, 8.0),       # 8
    (30.0, 4.5, 6.6, 6.0),       # 9
    (33.6, 5.4, 4.6, 4.2),       # 10 tail tip
]
# (bone, parent, pivot node, node span): the hump is the root of the chain
SEGS = [
    ("body", "root", 3, (2, 4)),
    ("neck_1", "body", 2, (1, 2)),
    ("neck_2", "neck_1", 1, (0, 1)),
    ("tail_1", "body", 4, (4, 5)),
    ("tail_2", "tail_1", 5, (5, 6)),
    ("tail_3", "tail_2", 6, (6, 7)),
    ("tail_4", "tail_3", 7, (7, 8)),
    ("tail_5", "tail_4", 8, (8, 9)),
    ("tail_6", "tail_5", 9, (9, 10)),
]
RING = ((1.0, 0.52), (0.52, 1.0), (0.88, 0.72), (0.72, 0.88))      # stepped 12-sided cross-section
PLATES = {"neck_2": ((3.4, 0.35),), "tail_1": ((3.4, 0.75),), "tail_2": ((4.4, 0.3), (3.8, 0.8)),
          "tail_3": ((3.6, 0.35), (3.2, 0.85)), "tail_4": ((2.8, 0.5),), "tail_5": ((2.2, 0.5),)}        # dorsal bone plates: height, where along the segment


def P(i):
    z, y, w, h = NODES[i]
    return (0.0, y, z)


def up_of(a, b):
    """Unit vector perpendicular to a->b in the YZ plane, pointing up."""
    d = vsub(b, a)
    n = vnorm((0.0, d[2], -d[1]))
    return n if n[1] >= 0 else vmul(n, -1)


def tube_piece(bn, a, b, w, h, hide, back, scute, k):
    """One rounded piece of the body from a to b (centres): three crossed cubes, a darker cap along the back and a
    pale belly plate underneath."""
    for j, (ax, ay) in enumerate(RING):
        oseg(bn, a, b, w * ax, h * ay, hide, overlap=0.74 - 0.14 * j)
    n = up_of(a, b)
    L = vlen(vsub(b, a))
    sc = vmul(n, -(h / 2 - 0.45))
    t0, t1 = 0.2 / L, 1 - 0.2 / L
    oseg(bn, vadd(lerp(a, b, t0), sc), vadd(lerp(a, b, t1), sc), w * (0.70 + 0.012 * k), 1.1 + 0.04 * k, scute)


def back_cap(bn, i, back, dots=False):
    """The darker stripe along the back over node span i+1 -> i, following the top line of the taper."""
    zA, yA, wA, hA = NODES[i]
    zB, yB, wB, hB = NODES[i + 1]
    n = up_of(P(i + 1), P(i))
    ch = 0.2 * max(hA, hB)
    a = vadd(P(i + 1), vmul(n, hB / 2 - ch / 2 + 0.12))
    b = vadd(P(i), vmul(n, hA / 2 - ch / 2 + 0.12))
    c = oseg(bn, a, b, 0.56 * (wA + wB) / 2 + 0.02 * (i % 2), ch, back, overlap=0.9 + 0.06 * (i % 2))
    if dots:
        c.decal("up", spots)
    return c


def spots(fc):
    """Two pairs of small orange marks on the back."""
    for fy in (0.3, 0.7):
        for fx in (0.3, 0.7):
            x, y = fc.fx(fx), fc.fy(fy)
            fc.rect(x - 1, y - 1, x, y, ORANGE)


def ring_band(bn, p, d, w, h, mat, length=1.0):
    """A soft raised ring round the body at a joint (d = unit direction of the body there)."""
    a, b = vadd(p, vmul(d, -length / 2)), vadd(p, vmul(d, length / 2))
    for j, (ax, ay) in enumerate(RING):
        oseg(bn, a, b, (w + 0.5) * ax, (h + 0.12) * ay, mat, overlap=-0.08 * j)


# ----------------------------------------------------------------------------- decals
def woven(fc):
    """Blanket weave: an orange band and a cream zigzag across the face, dark edges."""
    w, h = fc.w, fc.h
    for x in range(w):
        fc.px(x, 0, "#22384a")
        fc.px(x, h - 1, "#22384a")
    if h >= 4:
        for x in range(w):
            for y in (fc.fy(0.22), fc.fy(0.78)):
                fc.px(x, y, ORANGE)
            zz = fc.fy(0.5) + (1 if (x // 2) % 2 else -1) * (1 if h >= 8 else 0)
            fc.px(x, zz, CREAM)
    elif h >= 2:
        for x in range(0, w, 2):
            fc.px(x, h // 2, ORANGE)


def woven_top(fc):
    """Top of the blanket: bands running across the back with a cream zigzag."""
    w, h = fc.w, fc.h
    for y in range(h):
        fc.px(0, y, "#22384a")
        fc.px(w - 1, y, "#22384a")
    for x in range(w):
        f = (x + 0.5) / w
        if 0.14 < f < 0.2 or 0.8 < f < 0.86:
            for y in range(h):
                fc.px(x, y, ORANGE)
    cx = (w - 1) / 2.0
    for y in range(h):
        off = 2 if (y // 2) % 2 else 0
        for s in (-1, 1):
            fc.px(int(round(cx + s * (2 + off))), y, CREAM)


def rope(fc):
    """Twisted rope: diagonal dark strands."""
    for y in range(fc.h):
        for x in range(fc.w):
            if (x + y) % 3 == 0:
                fc.px(x, y, 1)


def glint(fc):
    fc.px(fc.w - 2, 1, "#ffffff", glow=True)


# ----------------------------------------------------------------------------- the model
@mob("bawabawa")
def bawabawa():
    m = Model("bawabawa", density=2.0, tex_max=512, rig="serpent")
    hide = smat(m, "hide", "#ecdcbc", light="#faf0da", dark="#cdb48e", edge="#80684a", style="soft", ao=0.22,
                mottle=0.05)
    back = smat(m, "back", "#b39672", light="#ccb18c", dark="#8f7454", edge="#57432d", style="hide", ao=0.12,
                mottle=0.08)
    band = smat(m, "band", "#d6bf98", light="#e8d4b0", dark="#b09874", edge="#6a5840", style="soft", ao=0.1)
    scute = smat(m, "scute", "#f4ecda", light="#fffaee", dark="#d8ccb2", edge="#8e826a", style="ivory", ao=0.1)
    mask = smat(m, "mask", "#f6f3ea", light="#ffffff", dark="#d6d0c2", edge="#958c7c", style="ivory", ao=0.1,
                curve=0.06)
    bone = smat(m, "bone", "#ece6d6", light="#fbf8ee", dark="#cbc2ac", edge="#8a8068", style="ivory")
    teeth = smat(m, "teeth", "#fbf8f0", light="#ffffff", dark="#ddd6c6", edge="#a09888", style="ivory", ao=0.0)
    jawm = smat(m, "jaw", "#efe5cd", light="#fbf4e2", dark="#cdbf9f", edge="#8a7e62", style="soft")
    fin = smat(m, "fin", "#e6c7a0", light="#f4dcbc", dark="#c4a27a", edge="#7a5c3c", style="soft", ao=0.08)
    cloth = smat(m, "cloth", "#3d6178", light="#557d94", dark="#2c4a5e", edge="#1a2c3a", style="robe", ao=0.12)
    ropem = smat(m, "rope", "#a5814f", light="#c09c68", dark="#7e5f36", edge="#4a3620", style="soft", ao=0.05)
    mouth = m.mat("mouth", "#3a1822", style="flat")
    tongue = smat(m, "tongue", "#c8606e", light="#de7c88", dark="#a04654", edge="#5e2430", style="soft")
    eye = m.mat("eye", "#120c14", style="flat")
    iris = m.mat("iris", GOLD, style="flat")
    paint = m.mat("paint", ORANGE, light="#f4a066", dark="#b85a26", edge="#7a3412", style="flat")

    # ------------------------------------------------------------------ the segmented body
    for name, parent, pn, (i0, i1) in SEGS:
        b = m.bone(name, parent, P(pn))
        k = 0
        for i in range(i0, i1):
            zA, yA, wA, hA = NODES[i]
            zB, yB, wB, hB = NODES[i + 1]
            # front piece / back piece; pieces run back -> front so the cubes face forward
            for half in (0, 1):
                f0, f1 = half / 2, (half + 1) / 2
                a, bb = lerp(P(i + 1), P(i), 1 - f1), lerp(P(i + 1), P(i), 1 - f0)
                fm = (f0 + f1) / 2
                w = lerp(wA, wB, fm) * (1 + 0.012 * (k % 2))
                h = lerp(hA, hB, fm) * (1 + 0.010 * (k % 2))
                tube_piece(b, a, bb, w, h, hide, back, scute, k)
                k += 1
            back_cap(b, i, back, dots=name in ("tail_2", "tail_3", "tail_4"))
        # a soft ring at the joint where this segment meets its parent (not under the blanket)
        if name != "body":
            j = pn
            d = vnorm(vsub(P(min(j + 1, 10)), P(max(j - 1, 0))))
            z, y, w, h = NODES[j]
            ring_band(b, P(j), d, w, h, band)
        for ph, at in PLATES.get(name, ()):
            z0, z1 = NODES[i0][0], NODES[i1][0]
            zc = lerp(z0, z1, at)
            yc = lerp(NODES[i0][1], NODES[i1][1], at)
            hc = lerp(NODES[i0][3], NODES[i1][3], at)
            base = (0, yc + hc / 2 - 0.3, zc)
            spike(b, base, (0, base[1] + ph, zc + ph * 0.7), 0.85, bone, w1=0.4, h0=min(4.2, ph + 1.0), n=3,
                  bend=(0, 0.3, -0.5))
    # the tail tip and the tall tail fin
    tip = m.bones["tail_6"]
    spike(tip, P(10), (0, 6.6, 37.0), 4.2, hide, w1=1.2, h0=3.9, n=2)
    spike(tip, (0, 6.6, 31.0), (0, 13.4, 37.6), 0.7, fin, w1=0.4, h0=4.6, n=3)          # upper lobe
    spike(tip, (0, 4.0, 33.0), (0, 0.9, 37.8), 0.6, fin, w1=0.4, h0=3.0, n=2)           # lower lobe
    spike(tip, (0, 12.0, 36.9), (0, 14.4, 38.4), 0.8, paint, w1=0.45, h0=1.6, n=1)     # orange fin tips
    spike(tip, (0, 1.9, 37.3), (0, 0.4, 38.4), 0.7, paint, w1=0.45, h0=1.2, n=1)
    for p1 in ((0, 13.0, 37.2), (0, 10.6, 37.6), (0, 1.3, 37.4)):                     # fin rays
        oseg(tip, (0, 6.0, 32.6), p1, 0.95, 0.5, bone, overlap=0.0)
    for sg in (-1, 1):                                                                # little side fins
        oseg(tip, (sg * 2.2, 4.6, 31.4), (sg * 4.6, 3.6, 34.6), 1.8, 0.4, fin)

    # ------------------------------------------------------------------ the blanket and girth (rider's touch)
    body = m.bones["body"]
    yt = 22.55                                     # top of the hump under the blanket
    top = body.cube((11.8, 1.15, 10.0), c=(0, yt + 0.5, SEAT_Z), mat=cloth)
    top.decal("up", woven_top).decal(("north", "south"), woven)
    for zc in (-5.0, 5.0):                                                            # rolled ends
        r = rseg(body, (-6.2, yt + 0.7, zc), (6.2, yt + 0.7, zc), 1.9, 1.9, cloth, k=0.72, overlap=0.0)
        for c in r:
            c.decal(("north", "south", "up"), woven)
    for sg in (-1, 1):
        a = oseg(body, (sg * 5.6, yt + 0.95, SEAT_Z), (sg * 9.25, 20.4, SEAT_Z), 9.6, 0.8, cloth, overlap=0.6)
        b2 = oseg(body, (sg * 9.6, 21.0, SEAT_Z), (sg * 9.6, 10.2, SEAT_Z), 0.8, 9.2, cloth, overlap=0.0)
        a.decal(("east", "west"), woven)
        b2.decal(("east", "west"), woven)
        # tassels on the lower corners
        for dz in (-4.2, 4.2):
            oseg(body, (sg * 9.7, 10.4, dz), (sg * 9.8, 8.4, dz), 0.5, 0.5, ropem)
        # rope girth: down the drape and under the belly
        g1 = oseg(body, (sg * 10.12, 20.6, SEAT_Z), (sg * 10.12, 10.0, SEAT_Z), 0.5, 1.5, ropem)
        g2 = oseg(body, (sg * 10.05, 10.4, SEAT_Z), (sg * 8.35, 5.5, SEAT_Z), 1.45, 0.5, ropem, overlap=0.4)
        g3 = oseg(body, (sg * 8.4, 5.6, SEAT_Z), (sg * 5.0, 3.0, SEAT_Z), 1.42, 0.5, ropem, overlap=0.4)
        for g in (g1, g2, g3):
            g.decal("all", rope)
    body.cube((10.6, 0.55, 1.4), c=(0, 3.05, SEAT_Z), mat=ropem).decal("all", rope)
    m.bone("seat", "body", (0, H_SEAT, SEAT_Z))
    body.locator("rider", (0, H_SEAT, SEAT_Z))

    # ------------------------------------------------------------------ the head
    head = m.bone("head", "neck_2", P(0))
    blob(head, (0, 11.4, -23.6), (9.0, 5.6, 7.4), hide, layers=3, ring=3)               # skull
    for sg in (-1, 1):
        blob(head, (sg * 7.6, 8.8, -24.4), (2.6, 2.9, 5.2), hide, layers=2, ring=3)     # cheeks
    blob(head, (0, 11.7, -24.6), (9.8, 5.6, 8.0), mask, layers=3, ring=3, ylim=(0.05, 1.0))   # mask dome
    plate(head, (0, 11.5, -31.6), 16.6, 4.6, 2.0, mask, layers=3, bulge=0.6, round_=0.55)     # snout / eye plate
    for sg in (-1, 1):                                                                         # mask side guards
        bbox(head, (sg * 9.05, 10.9, -27.2), (1.9, 3.4, 9.0), mask, 0.4)
    rseg(head, (0, 16.9, -30.0), (0, 17.5, -19.0), 1.8, 1.5, mask, k=0.7)                     # centre crest
    # a raised rim round the back edge of the mask
    rim = [(9.9, 8.6), (10.1, 12.0), (8.9, 14.9), (6.4, 16.6), (3.2, 17.3), (0.0, 17.5)]
    for sg in (-1, 1):
        for i in range(len(rim) - 1):
            (x0, y0), (x1, y1) = rim[i], rim[i + 1]
            rseg(head, (sg * x0, y0, -17.4 - 0.03 * i), (sg * x1, y1, -17.4 - 0.03 * (i + 1)), 1.4, 1.2, bone,
                 k=0.75, overlap=0.35)
    for z in (-27.0, -22.4):
        spike(head, (0, 17.8, z), (0, 19.2, z + 1.1), 1.4, bone, n=2, h0=1.8)

    # the grin: upper lip columns (mask) over a dark mouth, the lower lip on the jaw, both following a smile curve
    def low(x):
        return 5.2 + 2.6 * (x / 9.0) ** 2

    def upp(x):
        return low(x) + 2.4
    head.cube((18.6, 4.8, 7.4), o=(-9.3, 5.0, -31.2), mat=mouth)                       # inside of the mouth
    cols = [-9.0 + 1.8 * i for i in range(11)]
    for i, x in enumerate(cols):
        zf = -32.9 - 0.06 * (i % 2)
        y0 = upp(x)
        y1 = max(9.4 + 0.07 * (i % 2), y0 + 0.9)
        head.cube((1.9, y1 - y0, 2.0), o=(x - 0.95, y0, zf), mat=mask)
        if 0 < i < 10:                                                                         # upper teeth
            spike(head, (x, y0 + 0.2, -32.35), (x, y0 - 1.05, -32.35), 1.3, teeth, w1=0.95, h0=0.8, n=1)
    # eyes: small round sockets with a glowing gold iris, under arched brow ridges
    for sg in (-1, 1):
        ex, ey, ez = sg * 5.0, 12.4, -33.05
        head.cube((2.7, 1.9, 0.6), c=(ex, ey, ez), mat=eye, dens=3.0)
        head.cube((1.9, 2.7, 0.62), c=(ex, ey, ez - 0.01), mat=eye, dens=3.0)
        head.cube((1.3, 1.3, 0.3), c=(ex + sg * 0.1, ey + 0.05, ez - 0.27), mat=iris, dens=4.0).decal(
            "all", lambda fc: fc.rect(0, 0, fc.w - 1, fc.h - 1, GOLD, glow=True)).decal("north", glint)
        rseg(head, (ex - 2.7, 13.8, -32.5), (ex, 15.0, -32.7), 2.0, 1.6, bone, k=0.75, overlap=0.5)   # brow
        rseg(head, (ex, 15.0, -32.7), (ex + 2.7, 13.8, -32.5), 2.0, 1.6, bone, k=0.75, overlap=0.5)
        rseg(head, (ex - 1.6, 10.85, -33.2), (ex + 1.6, 10.85, -33.2), 0.9, 0.7, mask, k=0.8)       # lower lid
        head.cube((0.75, 0.5, 0.4), c=(sg * 1.5, 10.4, -33.35), mat=mouth)                 # nostril
        # warm markings: a tear stripe under each eye, a cheek dot, a chevron on the brow
        oseg(head, (ex - sg * 0.7, 10.6, -33.3), (ex + sg * 2.3, 9.9, -33.25), 0.75, 0.4, paint, roll=0.0)
        head.cube((1.3, 1.3, 0.4), c=(sg * 7.6, 10.4, -33.1), mat=paint)
        oseg(head, (0, 14.4, -31.85), (sg * 2.0, 15.3, -31.85), 0.8, 0.4, paint)
    # barbels at the mouth corners
    for side, sg in (("left", 1), ("right", -1)):
        bb = m.bone("barbel_" + side, "head", (sg * 9.6, 8.9, -30.2))
        pts = [(sg * 9.6, 8.9, -30.2), (sg * 11.6, 8.3, -29.4), (sg * 13.2, 6.4, -28.2), (sg * 13.7, 4.0, -27.4)]
        ws = [1.1, 0.85, 0.6]
        for i in range(3):
            rseg(bb, pts[i], pts[i + 1], ws[i], ws[i], hide if i < 2 else paint, k=0.8, overlap=0.3)
    # fan fins behind the head
    for side, sg in (("left", 1), ("right", -1)):
        fb = m.bone("fin_" + side, "head", (sg * 9.2, 8.4, -19.2))
        root = (sg * 9.2, 8.4, -19.2)
        tips = [(sg * 14.0, 11.6, -15.4), (sg * 14.8, 8.6, -14.0), (sg * 13.6, 5.6, -14.8)]
        for j in range(2):
            mid = lerp(tips[j], tips[j + 1], 0.5)
            oseg(fb, root, mid, 0.32 + 0.06 * j, 3.6, fin, overlap=0.0)
        for t in tips:
            oseg(fb, root, t, 0.6, 0.55, bone, overlap=0.0)
            spike(fb, t, vadd(t, vmul(vnorm(vsub(t, root)), 1.4)), 0.62, paint, w1=0.4, h0=0.6, n=1)
    # rope bit through the mouth corners, reins looping back over the neck
    for sg in (-1, 1):
        head.cube((0.9, 1.6, 1.6), c=(sg * 10.0, 8.6, -30.2), mat=ropem).decal("all", rope)     # bit ring
        r1 = oseg(head, (sg * 10.1, 8.8, -29.6), (sg * 9.4, 15.6, -17.4), 0.45, 0.45, ropem)
        r2 = oseg(head, (sg * 9.4, 15.6, -17.4), (sg * 6.0, 21.5, -8.2), 0.45, 0.45, ropem, overlap=0.3)
        r1.decal("all", rope)
        r2.decal("all", rope)
    oseg(head, (-6.2, 21.55, -8.2), (6.2, 21.55, -8.2), 0.5, 0.5, ropem).decal("all", rope)

    # ------------------------------------------------------------------ lower jaw
    jaw = m.bone("jaw", "head", (0, 6.0, -19.5))
    blob(jaw, (0, 3.8, -24.4), (8.6, 2.6, 6.8), jawm, layers=3, ring=3, ylim=(-1.0, 0.38))
    jaw.cube((9.0, 0.7, 7.6), o=(-4.5, 4.55, -30.4), mat=tongue)
    for i, x in enumerate(cols):
        zf = -32.7 - 0.06 * (i % 2)
        y1 = low(x)
        y0 = 1.7 + 2.0 * (x / 9.0) ** 2 + 0.05 * (i % 2)                    # rounded chin
        jaw.cube((1.9, y1 - y0, 2.2), o=(x - 0.95, y0, zf), mat=jawm)
    for i in range(6):
        x = -4.5 + 1.8 * i
        y = low(x)
        spike(jaw, (x, y - 0.2, -32.15), (x, y + 0.8, -32.15), 1.1, teeth, w1=0.8, h0=0.7, n=1)

    m.params.update(anims=bawabawa_anims)
    return m


# ============================================================================= animations
BACK = ["tail_1", "tail_2", "tail_3", "tail_4", "tail_5", "tail_6"]


def bawabawa_anims(m):
    out = []

    def slither(d, t, L, amp, k=0.18, head_amp=None, lift=3.0):
        """A wave travelling from the head down to the tail: yaw on every segment, growing toward the tail, and
        a small vertical swell (the eel swimming through sand)."""
        put(d, "body", rot=(0, amp * 0.3 * wave(t, L, -3 * k), 0))
        for i, b in enumerate(("neck_1", "neck_2")):
            put(d, b, rot=(lift * 0.5 * wave(t, L, -(2 - i) * k + 0.25), -amp * 0.5 * wave(t, L, -(2 - i) * k), 0))
        put(d, "head", rot=(-lift * 0.4 * wave(t, L, 0.25),
                            -(head_amp if head_amp is not None else amp * 0.35) * wave(t, L, 0.0), 0))
        for i, b in enumerate(BACK):
            put(d, b, rot=(lift * wave(t, L, -(4 + i) * k + 0.25), amp * (0.6 + 0.22 * i) * wave(t, L, -(4 + i) * k), 0))

    def fins(d, t, L, base, amp):
        for side, sg in (("left", 1), ("right", -1)):
            put(d, "fin_" + side, rot=(0, sg * (base + amp * wave(t, L)), 0))
            put(d, "barbel_" + side, rot=(4 * wave(t, L, 0.2), 0, -sg * 6 * wave(t, L, 0.1)))

    # ---- idle: slow breathing on the hump, a lazy sway of head and tail, the grin opens a little
    L = 4.0

    def idle(t):
        d = {}
        br = wave(t, L)
        put(d, "body", pos=(0, 0.25 * br, 0))
        put(d, "neck_1", rot=(-1.5 * br, 2 * wave(t, L * 2), 0))
        put(d, "head", rot=(-1.0 * wave(t, L, 0.2), -3 * wave(t, L * 2, 0.15), 1.5 * wave(t, L * 2, 0.3)))
        put(d, "jaw", rot=(2 + 4 * max(0.0, wave(t, L, 0.6)), 0, 0))
        for i, b in enumerate(BACK):
            put(d, b, rot=(0.8 * wave(t, L, -0.1 * i + 0.3), (1.5 + 1.2 * i) * wave(t, L, -0.1 * i), 0))
        fins(d, t, L / 2, 0, 6)
        return d
    out.append(clip(m, "misc.idle", L, True, idle, fps=10))

    # ---- walk: the slither - a travelling wave down the segments, the body bobs with each push
    L = 1.4

    def walk(t):
        d = {}
        slither(d, t, L, 13)
        put(d, "body", pos=(0, 0.3 * abs(wave(t, L, 0.1)), 0))
        put(d, "jaw", rot=(3, 0, 0))
        fins(d, t, L / 2, 10, 8)
        return d
    out.append(clip(m, "move.walk", L, True, walk))

    # ---- sit: curled up in a C and resting, chin lowered to the sand, slow breathing
    L = 4.0

    def sit(t):
        d = {}
        br = wave(t, L)
        put(d, "body", rot=(0, -8, 0), pos=(0, -0.4 + 0.2 * br, 0))
        put(d, "neck_1", rot=(4, -14, 0))
        put(d, "neck_2", rot=(6, -14, 0))
        put(d, "head", rot=(5 - 1.0 * br, -10, 3))
        put(d, "jaw", rot=(1, 0, 0))
        for i, b in enumerate(BACK):
            put(d, b, rot=(0, -(14 + 2 * i) + 1.5 * wave(t, L, -0.15 * i), 0))
        for side, sg in (("left", 1), ("right", -1)):
            put(d, "fin_" + side, rot=(0, -sg * 14, 0))
            put(d, "barbel_" + side, rot=(6, 0, 0))
        return d
    out.append(clip(m, "misc.sit", L, True, sit, fps=10))

    # ---- hurt: the head jerks up, the grin gapes, the tail whips
    L = 0.45
    f = track([(0, (0,)), (0.1, (1,), "out"), (L, (0,))])

    def hurt(t):
        k = f(t)[0]
        d = {}
        put(d, "neck_1", rot=(-8 * k, 0, 0))
        put(d, "neck_2", rot=(-6 * k, 0, 0))
        put(d, "head", rot=(-10 * k, 8 * k, 4 * k))
        put(d, "jaw", rot=(2 + 24 * k, 0, 0))
        for i, b in enumerate(BACK):
            kk = f(max(0.0, t - 0.04 * (i + 1)))[0]
            put(d, b, rot=(0, (7 + 3.5 * i) * kk, 0))
        for side, sg in (("left", 1), ("right", -1)):
            put(d, "fin_" + side, rot=(0, sg * 20 * k, 0))
            put(d, "barbel_" + side, rot=(-12 * k, 0, -sg * 10 * k))
        return d
    out.append(clip(m, "misc.hurt", L, False, hurt))

    # ---- die: a last shudder, then the head drops to the sand and the long body slumps onto its side
    L = 2.2
    fall = track([(0, (0,)), (0.4, (-0.15,), "out"), (1.4, (1,), "in"), (L, (0.96,), "bounce")])

    def die(t):
        d = {}
        k = max(0.0, fall(t)[0])
        sh = 1.5 * math.sin(t * 50) * (1 - ramp(t, 0.2, 0.6)) if t < 0.6 else 0.0
        put(d, "root", rot=(0, 0, 22 * k), pos=(-2.2 * k, -1.6 * k, 0))
        put(d, "neck_1", rot=(6 * k, sh, 0))
        put(d, "neck_2", rot=(6 * k, -sh, 0))
        put(d, "head", rot=(6 * k, 0, 10 * k))
        put(d, "jaw", rot=(2 + 26 * ramp(t, 0, 0.5) - 14 * ramp(t, 1.2, L), 0, 0))
        for i, b in enumerate(BACK):
            put(d, b, rot=(-2 * k, (6 - 2 * i) * k + sh, 0))
        for side, sg in (("left", 1), ("right", -1)):
            put(d, "fin_" + side, rot=(0, -sg * 20 * k, 0))
            put(d, "barbel_" + side, rot=(10 * k, 0, 0))
        return d
    out.append(clip(m, "misc.die", L, "hold", die))
    return out


# ============================================================================= preview with hitbox and rider
def render_preview():
    import numpy as np
    from PIL import Image, ImageDraw
    import preview as pv
    from geo import MODEL_DIR, ANIM_DIR, TEX_DIR
    from registry import HITBOX

    g = json.load(open(os.path.join(MODEL_DIR, "bawabawa.geo.json")))
    anims = json.load(open(os.path.join(ANIM_DIR, "bawabawa.animation.json")))["animations"]
    tex = Image.open(os.path.join(TEX_DIR, "bawabawa.png"))
    hb_w, hb_h = HITBOX["bawabawa"]
    lo, hi = pv.model_extent(g)
    big = 420
    CY = -12.0
    s = big * 0.80 / 72.0

    def project(p, yaw, pitch, W, H):
        V = pv.rx(math.radians(pitch))[:3, :3] @ pv.ry(math.radians(yaw))[:3, :3]
        q = V @ np.array(p, dtype=float)
        return (W / 2 + q[0] * s, H * 0.92 - (q[1] - CY) * s)

    def marks(im, yaw, pitch):
        d = ImageDraw.Draw(im)
        W, H = im.size
        r = hb_w * 8
        corners = [(x, y, z) for y in (0, hb_h * 16) for x in (-r, r) for z in (-r, r)]
        edges = [(0, 1), (0, 2), (1, 3), (2, 3), (4, 5), (4, 6), (5, 7), (6, 7), (0, 4), (1, 5), (2, 6), (3, 7)]
        Pp = [project(c, yaw, pitch, W, H) for c in corners]
        for a, b in edges:
            d.line([Pp[a], Pp[b]], fill=(210, 60, 60), width=1)
        gy = H * 0.92 + CY * s
        d.line([(6, gy), (6, gy - hb_h * 16 * s)], fill=(210, 60, 60), width=3)
        sp = project((0, H_SEAT, SEAT_Z), yaw, pitch, W, H)
        d.line([(sp[0] - 8, sp[1]), (sp[0] + 8, sp[1])], fill=(80, 150, 255), width=2)
        d.line([(sp[0], sp[1] - 8), (sp[0], sp[1] + 8)], fill=(80, 150, 255), width=2)
        torso = [project(p, yaw, pitch, W, H) for p in ((-4, H_SEAT, SEAT_Z), (4, H_SEAT, SEAT_Z),
                                                         (4, H_SEAT + 20, SEAT_Z), (-4, H_SEAT + 20, SEAT_Z))]
        d.polygon(torso, outline=(80, 150, 255))
        legs = [project(p, yaw, pitch, W, H) for p in ((0, H_SEAT, SEAT_Z), (0, H_SEAT, -8.0), (0, H_SEAT - 10, -10.0))]
        d.line(legs, fill=(80, 150, 255), width=2)
        d.text((12, 4), "red: hitbox %.1f x %.1f   blue: rider point y=%.1f px (%.2f blocks), seated ghost" % (
            hb_w, hb_h, H_SEAT, H_SEAT / 16), fill=(230, 230, 235))

    panels = []
    for yaw, pitch, label in ((-35, 18, "3/4"), (-90, 0, "side"), (0, 8, "front"), (150, 25, "back 3/4")):
        im = pv.render(g, tex, {}, yaw, pitch, (big, big), s, (0, CY))
        marks(im, yaw, pitch)
        ImageDraw.Draw(im).text((12, big - 18), label, fill=(200, 200, 210))
        panels.append(im)
    for yaw, pitch, at, label in ((-30, 14, (0, 9, -24), "head"), (-60, 30, (0, 20, 0), "saddle")):
        V = pv.rx(math.radians(pitch))[:3, :3] @ pv.ry(math.radians(yaw))[:3, :3]
        q = V @ np.array(at, dtype=float)
        s2 = s * 2.6
        im = pv.render(g, tex, {}, yaw, pitch, (big, big), s2, (q[0], q[1] - (big * 0.42) / s2))
        ImageDraw.Draw(im).text((12, big - 18), label, fill=(200, 200, 210))
        panels.append(im)
    poses = []
    small = 280
    for name, tt in (("misc.idle", 1.0), ("move.walk", 0.35), ("move.walk", 1.05), ("misc.sit", 1.0),
                     ("misc.hurt", 0.1), ("misc.die", 0.9), ("misc.die", None)):
        a = anims[name]
        Lr = a.get("animation_length", 1)
        t = Lr if tt is None else min(Lr, tt)
        im = pv.render(g, tex, pv.pose_at(a, t), -55, 35, (small, small), s * small / big, (0, -22))
        ImageDraw.Draw(im).text((4, 2), "%s %.2f" % (name, t), fill=(200, 200, 210))
        poses.append(im)
    W = max(big * len(panels), small * len(poses))
    sheet = Image.new("RGB", (W, big + small + 18), (16, 14, 20))
    for i, p in enumerate(panels):
        sheet.paste(p, (i * big, 18))
    for i, p in enumerate(poses):
        sheet.paste(p, (i * small, big + 18))
    gg = g["minecraft:geometry"][0]
    nc = sum(len(b.get("cubes", [])) for b in gg["bones"])
    ImageDraw.Draw(sheet).text((4, 3), "bawabawa  bones %d  cubes %d  tex %dx%d  height %.2f b  length %.2f b  "
                               "width %.2f b" % (len(gg["bones"]), nc, gg["description"]["texture_width"],
                                                 gg["description"]["texture_height"], hi[1] / 16,
                                                 (hi[2] - lo[2]) / 16, (hi[0] - lo[0]) / 16), fill=(235, 235, 240))
    os.makedirs(pv.OUT, exist_ok=True)
    out = os.path.join(pv.OUT, "bawabawa.png")
    sheet.save(out)
    print(out)


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    render_preview()
