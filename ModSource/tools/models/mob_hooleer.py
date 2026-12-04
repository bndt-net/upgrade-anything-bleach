"""Hooleer (second generation, redesigned 2026-12-04): the colossal blob.

A mountain of black, tar-like flesh. The mass is pear-shaped and heavy at the bottom: four stacked bulks,
each sagging over the one below in a roll of flesh, the lowest spreading on the ground as a ring of drooping
lobes. Tar drips hang from the overhangs.
The face takes the front: one enormous eye sunk in a deep fleshy socket (heavy upper lid, lower lid, a hooded
brow fold above, bags below, creases fanning out from the corners) with a bulging bloodshot eyeball, a glowing
orange iris ring and a black slit pupil. Under it a wide mouth from which the rotting breath (and Gillians)
come: thick lips, wet red gums, a ragged row of uneven teeth above and below, a dark throat and a tongue; the
lower jaw hinges open. A small white skull mask with two curved horns sits on the crown, too small for the body.
Two long boneless arms hang from the flanks in three sagging segments and end in limp hands with many thin
fingers dragging on the ground. Hollow hole in the left flank.
Hitbox 8.0 x 9.0 blocks (128 x 144 px).
Bones: root, body, lobe_left, lobe_right, skirt, eye, eyeball, lid_upper, lid_lower, jaw, cero, head,
arm_left_1..3, hand_left, arm_right_1..3, hand_right.
"""
import math

from geo import Model, Mat, h01
from parts import hole, cero_marker
from registry import mob
from sculpt import blob, limb, spike, rseg, oseg, smat, plate, curve, lerp, vadd, glow_dot
from anims2 import track, put, clip, follow, wave
from kit_hollow import sway, ramp

IRIS = "#ff8a1a"
IRIS2 = "#ffcf4a"
VEIN = "#9c2a24"

E = (0.0, 77.5, -33.0)          # centre of the eyeball
ER = (25.0, 20.0, 14.5)         # its radii


def mz(x):
    """Depth of the mouth line at x (it wraps round the front of the mass)."""
    return -45.0 + 0.0105 * x * x


def my(x):
    """Height of the mouth line at x (corners turned slightly down)."""
    return 46.0 - 0.0022 * x * x


def ring_pt(lam, rx, rz, y, cz):
    a = math.radians(lam)
    return (math.sin(a) * rx, y, cz - math.cos(a) * rz)


def roll(bone, y, rx, rz, cz, lam0, lam1, n, w, h, mats, seed, sag=2.5):
    """A roll of flesh round the mass: a thick rounded band along an ellipse arc (lam in degrees, 0 = front,
    90 = the left flank), bulging out and sagging a little between the points."""
    pts, ws, hs = [], [], []
    for i in range(n + 1):
        lam = lam0 + (lam1 - lam0) * i / n
        j = h01(seed, i)
        pts.append(ring_pt(lam, rx * (1 + 0.04 * j), rz * (1 + 0.04 * j), y - sag * j, cz))
        ws.append(w * (0.85 + 0.3 * j))
        hs.append(h * (0.85 + 0.3 * h01(seed, i, 1)))
    out = []
    for i in range(n):
        out += rseg(bone, pts[i], pts[i + 1], (ws[i] + ws[i + 1]) / 2, (hs[i] + hs[i + 1]) / 2,
                    mats[i % len(mats)], k=0.7, overlap=2.4)
    return out


def drip(bone, top, L, w, mat, lean=(0.0, 0.0)):
    """A run of tar hanging from an overhang, swelling to a drop at the end."""
    mid = (top[0] + lean[0] * 0.4, top[1] - L * 0.55, top[2] + lean[1] * 0.4)
    end = (top[0] + lean[0], top[1] - L, top[2] + lean[1])
    oseg(bone, top, mid, w, w, mat, overlap=0.6)
    oseg(bone, mid, end, w * 0.62, w * 0.62, mat, overlap=0.4)
    blob(bone, (end[0], end[1] - w * 0.35, end[2]), (w * 0.62, w * 0.7, w * 0.62), mat, layers=1, ring=2)


def veins(seed, n=6):
    """Decal: thin red veins creeping in from the rim of the eyeball."""
    def fn(fc):
        if fc.w < 5 or fc.h < 4:
            return
        for k in range(n):
            a = 2 * math.pi * (k + h01(seed, k)) / n
            x0 = 0.5 + 0.5 * math.cos(a)
            y0 = 0.5 + 0.5 * math.sin(a)
            L = 0.22 + 0.18 * h01(seed, k, 1)
            x1 = x0 + (0.5 - x0) * L * 2 + 0.08 * (h01(seed, k, 2) - 0.5)
            y1 = y0 + (0.5 - y0) * L * 2 + 0.08 * (h01(seed, k, 3) - 0.5)
            fc.fline(min(1, max(0, x0)), min(1, max(0, y0)), x1, y1, VEIN)
            fc.fline(x1, y1, x1 + 0.08 * (h01(seed, k, 4) - 0.5), y1 + 0.08 * (h01(seed, k, 5) - 0.5), VEIN)
    return fn


@mob("hooleer")
def hooleer():
    m = Model("hooleer", density=0.42, tex_max=512, rig="blob")
    tar = smat(m, "tar", "#1c1921", light="#3e3848", dark="#110f15", edge="#060508", style="soft", mottle=0.05,
               hgrad=0.12, hl=0.16)
    tar2 = smat(m, "tar2", "#24202a", light="#423c4c", dark="#16131a", edge="#08070a", style="hide", mottle=0.08)
    lid = smat(m, "lid", "#2a2430", light="#4a4254", dark="#19151d", edge="#09080b", style="soft", ao=0.22,
               hl=0.14)
    mask = smat(m, "mask", "#e9e5d8", light="#fbf9f1", dark="#c2bcae", edge="#837c72", style="ivory", ao=0.06)
    sclera = smat(m, "sclera", "#e6dcc0", light="#f8f0d8", dark="#c2b38c", edge="#7d6e4e", style="soft", ao=0.3)
    teeth = smat(m, "teeth", "#e4dcc6", light="#f8f3e4", dark="#b9ae94", edge="#7e735f", style="ivory", ao=0.0)
    gum = smat(m, "gum", "#5e1a22", light="#8a2e36", dark="#3e0f16", edge="#22070b", style="soft", ao=0.2, hl=0.16)
    mouth = m.mat("mouth", "#1a070a", style="flat")
    pupil = m.mat("pupil", "#060406", style="flat")
    iris = Mat(IRIS, style="flat")
    iris2 = Mat(IRIS2, style="flat")
    shine = Mat("#fffbe8", style="flat")

    # ------------------------------------------------------------------ the mass
    body = m.bone("body", "root", (0, 20.0, 0))
    blob(body, (0, 27.0, 5.0), (58.0, 25.0, 51.0), tar, layers=4)                 # heavy bottom bulk
    blob(body, (0, 67.0, 6.0), (47.0, 30.0, 41.0), tar, layers=5)                 # middle bulk (the face)
    blob(body, (0, 99.0, 12.0), (37.0, 28.0, 31.0), tar2, layers=6, ylim=(-0.75, 1.0))  # upper bulk, domed
    blob(body, (2.0, 125.5, 14.0), (17.0, 4.0, 14.0), tar, layers=1, ring=3)            # rounded crown
    # sagging swellings on the back and flanks, so it is not the same all round
    blob(body, (16.0, 66.0, 40.0), (24.0, 22.0, 14.0), tar2, layers=2, rot=(0, -20, 0))
    blob(body, (-18.0, 36.0, 42.0), (30.0, 21.0, 14.0), tar, layers=2, rot=(0, 18, 0))
    blob(body, (-40.0, 88.0, 18.0), (12.0, 14.0, 16.0), tar, layers=2, ring=3)
    # rolls of flesh where one bulk sags over the next; at the front they become the brow, cheeks and chin
    roll(body, 16.0, 61.0, 54.0, 5.0, -180, 180, 10, 12.0, 12.0, (tar2, tar), "r0", sag=4.0)
    roll(body, 55.0, 52.0, 46.0, 5.0, 58, 302, 7, 10.0, 11.0, (tar, tar2), "r1", sag=6.0)
    roll(body, 90.0, 40.0, 35.0, 10.0, 48, 312, 7, 9.0, 10.0, (tar2, tar), "r2", sag=5.0)
    hole(body, (47.0, 76.0, 16.0), (11.0, 11.0), "west", rim_mat=tar2, rim=2.4, depth=2.5)

    # tar running off the overhangs
    for k, (lam, y, L, rx, rz, cz) in enumerate(((140, 47, 20, 55, 48, 5), (268, 47, 14, 55, 49, 5),
                                                 (120, 83, 14, 45, 39, 10), (230, 83, 18, 45, 39, 10))):
        p = ring_pt(lam, rx, rz, y, cz)
        drip(body, p, L, 3.8 - 0.04 * L, tar2 if k % 2 else tar,
             lean=(math.sin(math.radians(lam)) * 1.5, -math.cos(math.radians(lam)) * 1.5))

    # the face round the eye: a hooded brow (it carries roll r2 across the front), bags, creases, cheek folds
    limb(body, [(-40.0, 88.0, -20.0), (-25.0, 99.0, -32.0), (0.0, 102.0, -37.0), (25.0, 99.0, -32.0),
                (40.0, 88.0, -20.0)], [10.0, 12.0, 12.0, 10.0, 10.0], tar2, heights=[9.0, 10.0, 10.0, 9.0, 9.0])
    limb(body, [(-31.0, 62.0, -32.0), (-16.0, 57.0, -41.0), (16.0, 57.0, -41.0), (31.0, 62.0, -32.0)],
         [6.0, 7.0, 7.0, 6.0], tar, heights=[5.0, 6.0, 6.0, 5.0])
    for sgn in (-1, 1):
        for (dy, L) in ((8.0, 12.0), (-1.0, 14.0)):
            a = (sgn * 33.0, 78.0 + dy * 0.4, -30.0)
            b = (sgn * (33.0 + L * 0.8), 78.0 + dy * 1.5, -22.5)
            oseg(body, a, b, 3.0, 3.0, tar2, overlap=0.5)
        limb(body, [(sgn * 33.0, 61.0, -31.0), (sgn * 42.0, 49.0, -31.0), (sgn * 43.0, 36.0, -36.0)],
             [7.0, 8.0, 7.0], tar2, heights=[6.0, 7.0, 6.0])
    limb(body, [(-14.0, 112.0, -14.0), (0.0, 110.0, -20.0), (14.0, 112.0, -14.0)], [6.0, 6.0, 6.0], tar,
         heights=[5.0, 5.0, 5.0])                                                # the mask's seat

    # flanks: shoulder swellings the arms grow out of
    for side_, sgn in (("left", 1), ("right", -1)):
        lb = m.bone("lobe_" + side_, "body", (sgn * 40.0, 64.0, -4.0))
        blob(lb, (sgn * 45.0, 66.4, -5.0), (13.0, 13.0, 14.0), tar2, layers=3, ring=3)
        blob(lb, (sgn * 49.0, 54.7, -7.0), (9.0, 6.0, 10.0), tar, layers=1, ring=2)

    # ------------------------------------------------------------------ the ground: lobes pooling outward
    sk = m.bone("skirt", "root", (0, 0, 0))
    blob(sk, (0, 6.0, 4.0), (60.0, 6.5, 54.0), tar2, layers=2, ring=3, ylim=(-1.0, 0.6))
    for i, lam in enumerate((25, 68, 112, 158, 202, 246, 292, 335)):
        j = h01("lobe", i)
        r = 57.0 + 4.0 * j
        a = math.radians(lam)
        c = (math.sin(a) * r, 2.0, 4.0 - math.cos(a) * r * 0.9)
        blob(sk, c, (14.0 + 4 * j, 8.0 + 3.0 * j, 11.0), tar if i % 2 else tar2, layers=2, ring=3,
             rot=(0, round(-lam, 2), 0), ylim=(-0.25, 1.0))

    # ------------------------------------------------------------------ the eye
    eye = m.bone("eye", "body", E)
    # fleshy socket ring round the whole eye
    RA, RB = 33.0, 26.0
    ring = [(math.cos(2 * math.pi * k / 10) * RA, E[1] + math.sin(2 * math.pi * k / 10) * RB) for k in range(11)]
    for k in range(10):
        (x0, y0), (x1, y1) = ring[k], ring[k + 1]
        z0 = -36.0 + 0.0045 * x0 * x0
        z1 = -36.0 + 0.0045 * x1 * x1
        rseg(eye, (x0, y0, z0), (x1, y1, z1), 8.0, 7.0, tar2 if k % 2 else lid, k=0.7, overlap=2.0)
    eye.cube((51.0, 41.2, 2.0), c=(E[0], E[1], E[2] - 2.0), mat=pupil, dens=0.5)        # dark socket back

    ball = m.bone("eyeball", "eye", E)
    for i, c in enumerate(blob(ball, E, ER, sclera, layers=5, ring=3)):
        c.decal(("north", "east", "west"), veins("v%d" % i))
    zf = E[2] - ER[2]
    for c in plate(ball, (E[0], E[1], zf - 0.2), 23.0, 23.0, 1.4, iris, layers=6, bulge=0.6, dens=0.9):
        c.decal("north", glow_dot(IRIS, 0.55, 0.55))
    for c in plate(ball, (E[0], E[1], zf - 1.0), 13.0, 14.0, 1.0, iris2, layers=3, bulge=0.3, dens=1.0):
        c.decal("north", glow_dot(IRIS2, 0.5, 0.5))
    ball.cube((3.0, 18.0, 1.0), c=(E[0], E[1], zf - 1.9), mat=pupil, dens=1.0)
    ball.cube((5.0, 10.0, 1.0), c=(E[0], E[1], zf - 1.7), mat=pupil, dens=1.0)
    ball.cube((3.0, 3.0, 0.6), c=(E[0] - 6.5, E[1] + 5.2, zf - 1.75), mat=shine, dens=1.2)

    # heavy upper lid: a shell over the top of the ball with a thick overhanging edge; lower lid the same, smaller
    LU = E[1] + 0.56 * 23.0
    up = m.bone("lid_upper", "eye", E)
    blob(up, E, (30.0, 25.0, 20.5), lid, layers=2, ring=3, ylim=(0.5, 1.0))
    limb(up, [(-27.0, LU - 3.0, -37.0), (-14.0, LU, -47.0), (14.0, LU, -47.0), (27.0, LU - 3.0, -37.0)],
         [6.0, 7.0, 7.0, 6.0], lid, heights=[5.5, 6.5, 6.5, 5.5])
    LL = E[1] - 0.66 * 22.0
    lo_ = m.bone("lid_lower", "eye", E)
    blob(lo_, E, (29.0, 23.5, 19.5), lid, layers=1, ring=3, ylim=(-1.0, -0.62))
    limb(lo_, [(-26.0, LL + 2.5, -37.0), (-13.0, LL, -45.0), (13.0, LL, -45.0), (26.0, LL + 2.5, -37.0)],
         [4.5, 5.0, 5.0, 4.5], lid, heights=[4.0, 4.5, 4.5, 4.0])

    # ------------------------------------------------------------------ the mouth
    xs = [-38.0 + 76.0 * i / 6 for i in range(7)]
    for i in range(4):                                                         # dark throat behind the teeth
        x0, x1 = xs[0] + 19.0 * i, xs[0] + 19.0 * (i + 1)
        oseg(body, (x0, my(x0) - 2.5, mz(x0) + 4.5), (x1, my(x1) - 2.5, mz(x1) + 4.5), 5.0, 19.0, mouth,
             overlap=2.0, dens=0.6)
    limb(body, [(x, my(x) + 6.5, mz(x) - 1.5) for x in xs], [9.0, 7.5, 7.5, 8.0, 7.5, 7.5, 9.0], tar2,
         heights=[5.0, 6.0, 6.5, 7.0, 6.5, 6.0, 5.0])                          # upper lip
    for i in range(1, 5):                                                     # gum line under it
        x0, x1 = xs[i], xs[i + 1]
        oseg(body, (x0, my(x0) + 3.0, mz(x0) + 0.6), (x1, my(x1) + 3.0, mz(x1) + 0.6), 3.6, 2.6, gum,
             overlap=2.0, dens=0.8)
    n = 12
    for i in range(n):                                                        # upper teeth, ragged
        x = -32.0 + 64.0 * i / (n - 1)
        j = h01("ut", i)
        fang = i in (2, 9)
        L = 5.0 + 6.0 * j + (6.0 if fang else 0.0)
        w = 2.6 + 1.4 * h01("utw", i) + (0.8 if fang else 0.0)
        root = (x, my(x) + 3.6, mz(x) - 0.8)
        tip = (x + 1.2 * (h01("utx", i) - 0.5), root[1] - L, root[2] + 0.8)
        spike(body, root, tip, w, teeth, n=2, w1=w * 0.3, dens=0.9)

    jaw = m.bone("jaw", "body", (0, 44.0, -22.0))
    limb(jaw, [(x, my(x) - 10.5, mz(x) - 1.2) for x in xs], [9.0, 8.0, 8.0, 8.5, 8.0, 8.0, 9.0], tar2,
         heights=[5.0, 6.0, 7.0, 7.0, 7.0, 6.0, 5.0])                          # lower lip
    for i in range(1, 5):
        x0, x1 = xs[i], xs[i + 1]
        oseg(jaw, (x0, my(x0) - 7.4, mz(x0) + 0.5), (x1, my(x1) - 7.4, mz(x1) + 0.5), 3.4, 2.4, gum,
             overlap=2.0, dens=0.8)
    blob(jaw, (0, my(0) - 7.0, mz(0) + 5.0), (18.0, 2.4, 6.5), gum, layers=1, ring=3)           # tongue
    n = 12
    for i in range(n):                                                        # lower teeth
        x = -28.0 + 56.0 * i / (n - 1)
        j = h01("lt", i)
        L = 3.5 + 4.5 * j
        w = 2.4 + 1.2 * h01("ltw", i)
        root = (x, my(x) - 8.0, mz(x) - 0.6)
        tip = (x + 1.0 * (h01("ltx", i) - 0.5), root[1] + L, root[2] + 0.6)
        spike(jaw, root, tip, w, teeth, n=1, w1=w * 0.35, dens=0.9)
    limb(jaw, [(x, my(x) - 17.0, mz(x) + 1.0) for x in xs[1:-1]], [9.0, 10.0, 10.5, 10.0, 9.0], tar,
         heights=[7.0, 8.0, 8.5, 8.0, 7.0])                                     # sagging chin roll
    cero_marker(m, "jaw", (0, 45.0, -54.0))

    # ------------------------------------------------------------------ the small skull mask on the crown
    head = m.bone("head", "body", (0, 114.0, -12.0))
    MY, MZ = 6.0, -19.0                 # lift and depth of the whole mask from its first layout
    plate(head, (0, 117.0 + MY, MZ), 18.0, 13.0, 4.0, mask, layers=4, bulge=1.8, dens=1.0)            # forehead
    blob(head, (0, 120.0 + MY, MZ + 5.0), (9.5, 6.0, 7.0), mask, layers=2, ring=3, ylim=(0.0, 1.0), dens=1.0)
    for sx in (-1, 1):
        head.cube((4.6, 3.4, 1.0), c=(sx * 4.2, 115.15 + MY, MZ - 2.9), mat=pupil, dens=1.4)          # eye holes
        head.cube((3.4, 4.6, 1.0), c=(sx * 4.2, 115.0 + MY, MZ - 2.72), mat=pupil, dens=1.4)
        head.cube((1.0, 1.0, 0.4), c=(sx * 4.2, 115.1 + MY, MZ - 3.6), mat=iris, dens=2.0).decal(
            "all", glow_dot(IRIS, 0.7, 0.7))
        rseg(head, (sx * 1.2, 118.4 + MY, MZ - 3.0), (sx * 8.2, 117.4 + MY, MZ - 1.9), 2.2, 1.7, mask, k=0.8)
        rseg(head, (sx * 8.0, 114.0 + MY, MZ - 1.0), (sx * 6.4, 109.5 + MY, MZ - 1.4), 2.6, 2.6, mask, k=0.8)
        pts = curve((sx * 6.5, 121.0 + MY, MZ + 3.0), (sx * 10.0, 126.0 + MY, MZ + 3.0),
                    (sx * 13.5, 131.0 + MY, MZ + 6.0), (sx * 12.5, 135.0 + MY, MZ + 11.0), 3)
        for i in range(3):
            w = lerp(3.6, 1.2, i / 2)
            oseg(head, pts[i], pts[i + 1], w, w, mask, overlap=0.7 if i < 2 else 0.0)
    head.cube((2.0, 2.6, 1.0), c=(0, 111.6 + MY, MZ - 2.7), mat=pupil, dens=1.4)             # nasal hole
    head.cube((1.0, 1.2, 1.0), c=(0, 110.2 + MY, MZ - 2.5), mat=pupil, dens=1.4)
    plate(head, (0, 108.6 + MY, MZ + 0.3), 13.0, 4.0, 3.0, mask, layers=2, bulge=0.8)           # upper jaw
    head.cube((11.0, 4.0, 2.0), c=(0, 105.3 + MY, MZ + 1.6), mat=mouth)                         # gap behind teeth
    for i in range(6):
        x = -4.0 + 1.6 * i
        head.cube((1.2, 1.8 + 0.6 * (i % 2), 0.9), tc=(x, 106.8 + MY, MZ - 0.8), mat=teeth, dens=1.6)
    plate(head, (0, 102.4 + MY, MZ + 0.8), 11.0, 3.4, 3.0, mask, layers=2, bulge=0.6)           # lower jaw
    for i in range(5):
        x = -3.2 + 1.6 * i
        head.cube((1.2, 1.5, 0.9), bc=(x, 103.9 + MY, MZ - 0.5), mat=teeth, dens=1.6)

    # ------------------------------------------------------------------ the arms: long, boneless, sagging
    for side_, sgn in (("left", 1), ("right", -1)):
        P = [(sgn * 49.0, 64.0, -7.0), (sgn * 60.0, 50.0, -13.0), (sgn * 63.0, 31.0, -21.0),
             (sgn * 59.0, 13.0, -32.0)]
        W = [(13.0, 11.5), (11.0, 9.5), (9.0, 7.5)]
        par = "body"
        for s in range(3):
            b = m.bone("arm_%s_%d" % (side_, s + 1), par, P[s])
            limb(b, [P[s], lerp(P[s], P[s + 1], 0.5), P[s + 1]], [W[s][0], (W[s][0] + W[s][1]) / 2, W[s][1]],
                 tar2 if s % 2 else tar, k=0.68, overlap=1.4)
            blob(b, lerp(P[s], P[s + 1], 0.92), (W[s][1] * 0.62, W[s][1] * 0.5, W[s][1] * 0.62), tar,
                 layers=2, ring=2)                                              # a fold of slack skin
            par = b.name
        h = m.bone("hand_" + side_, par, P[3])
        wr = P[3]
        palm = (wr[0] - sgn * 1.0, 5.5, wr[2] - 7.0)
        oseg(h, wr, palm, 7.0, 6.0, tar2, overlap=1.0)
        blob(h, palm, (7.5, 3.6, 6.5), tar2, layers=1, ring=3)
        for f in range(5):
            ang = math.radians(-66 + 25 * f) * sgn                     # fanned from the inside to the outside
            dx, dz = math.sin(ang), -math.cos(ang)
            Lf = 15.0 + 5.0 * h01("fl", side_, f) - (3.0 if f in (0, 4) else 0.0)
            k0 = (palm[0] + dx * 5.0, 5.5, palm[2] + dz * 5.0)
            k1 = (palm[0] + dx * (5.0 + Lf * 0.5), 3.4, palm[2] + dz * (5.0 + Lf * 0.5))
            k2 = (palm[0] + dx * (5.0 + Lf), 0.8, palm[2] + dz * (5.0 + Lf) - 1.0)
            oseg(h, k0, k1, 2.4, 2.2, tar, overlap=1.2)
            spike(h, k1, k2, 2.0, tar2, n=2, w1=0.6, bend=(0, 0.9, 0))

    m.params.update(anims=hooleer_anims)
    return m


# ============================================================================= animations
def hooleer_anims(m):
    out = []
    Z = (0, 0, 0)
    al = ["arm_left_1", "arm_left_2", "arm_left_3", "hand_left"]
    ar = ["arm_right_1", "arm_right_2", "arm_right_3", "hand_right"]

    def blink(t, at, dur=0.3):
        f = (t - at) / dur
        return max(0.0, 1 - abs(2 * f - 1)) if 0 <= f <= 1 else 0.0

    def lids(d, k, wide=0.0):
        """k = 0 open .. 1 shut; wide > 0 pulls them back (rage)."""
        put(d, "lid_upper", rot=(58 * k - 10 * wide, 0, 0))
        put(d, "lid_lower", rot=(-34 * k + 8 * wide, 0, 0))

    # ---- idle: the mass heaves slowly, the eye roams and blinks, the arms drift
    L = 5.0

    def idle(t):
        d = {}
        b = wave(t, L)
        put(d, "body", scl=(1 + 0.015 * b, 1 - 0.012 * b, 1 + 0.015 * b))
        put(d, "skirt", scl=(1 + 0.01 * wave(t, L, 0.3), 1, 1 + 0.01 * wave(t, L, 0.3)))
        put(d, "lobe_left", rot=(0, 0, -2 * wave(t, L, 0.2)))
        put(d, "lobe_right", rot=(0, 0, 2 * wave(t, L, 0.35)))
        put(d, "eyeball", rot=(4 * wave(t, L, 0.1), 14 * wave(t, L / 2, 0.3), 0))
        lids(d, blink(t, 3.2) + 0.12 * (1 + wave(t, L, 0.6)) / 2)
        put(d, "head", rot=(2 * wave(t, L, 0.4), 6 * wave(t, L, 0.1), 0))
        put(d, "jaw", rot=(4 + 2 * b, 0, 0))
        sway(d, al, t, L, amp=(3, 0, 2), phase=-0.08, grow=0.25)
        sway(d, ar, t, L, amp=(3, 0, -2), phase=-0.08, grow=0.25, off=0.3)
        return d
    out.append(clip(m, "misc.idle", L, True, idle, fps=8))

    # ---- walk: a heaving lurch - squash, lean and surge forward, the base rippling, the arms paddling
    L = 2.4

    def walk(t):
        d = {}
        s = wave(t, L)
        put(d, "body", rot=(4 + 4 * wave(t, L, 0.25), 0, 2 * s), scl=(1 + 0.03 * s, 1 - 0.03 * s, 1 + 0.03 * s))
        put(d, "skirt", scl=(1 + 0.04 * wave(t, L, 0.1), 1 - 0.06 * wave(t, L, 0.1), 1 + 0.04 * wave(t, L, 0.1)))
        put(d, "eyeball", rot=(-3, 0, 0))
        put(d, "jaw", rot=(5, 0, 0))
        sway(d, al, t, L, amp=(14, 0, 0), phase=-0.1, grow=0.2)
        sway(d, ar, t, L, amp=(14, 0, 0), phase=-0.1, grow=0.2, off=0.5)
        return d
    out.append(clip(m, "move.walk", L, True, walk, fps=12))

    # ---- strike: the right arm rises and slams down in front
    L = 1.6
    lift = track([(0, Z), (0.65, (-70, 0, 30), "out"), (0.8, (-75, 0, 32)), (1.0, (25, 0, 0), "in"), (1.15, (20, 0, 0)), (L, Z)])
    bod = track([(0, Z), (0.65, (-5, 10, 0), "out"), (1.0, (6, -6, 0), "in"), (L, Z)])

    def strike(t):
        d = {}
        follow(d, ar, lift, t, lag=0.05, gain=0.45, grow=0.1, t0=0)
        put(d, "body", rot=bod(t))
        put(d, "eyeball", rot=(0, -bod(t)[1] * 1.5, 0))
        lids(d, 0, wide=ramp(t, 0.4, 0.8) * (1 - ramp(t, 1.2, L)))
        put(d, "jaw", rot=(4 + 12 * ramp(t, 0.6, 1.0) * (1 - ramp(t, 1.2, L)), 0, 0))
        return d
    out.append(clip(m, "attack.strike", L, False, strike))

    # ---- cast: the breath - draws itself up (inhale), the mouth gapes and it lunges into a long exhale
    L = 2.2
    bod = track([(0, Z), (0.8, (-8, 0, 0), "out"), (1.0, (-9, 0, 0)), (1.2, (10, 0, 0), "in"), (1.9, (9, 0, 0)), (L, Z)])
    sc = track([(0, (1, 1, 1)), (0.8, (1.05, 1.06, 1.05), "out"), (1.0, (1.06, 1.07, 1.06)), (1.3, (0.97, 0.96, 0.97), "in"),
                (1.9, (0.98, 0.97, 0.98)), (L, (1, 1, 1))])
    jw = track([(0, (4, 0, 0)), (0.8, (8, 0, 0)), (1.15, (40, 0, 0), "out"), (1.9, (40, 0, 0)), (L, (4, 0, 0))])

    def cast(t):
        d = {}
        tr = 0.5 * math.sin(t * 40) if 1.2 < t < 1.9 else 0
        put(d, "body", rot=vadd(bod(t), (tr, 0, tr)), scl=sc(t))
        g = (jw(t)[0] - 4) / 36.0
        put(d, "jaw", rot=jw(t), pos=(0, -2.0 * g, -4.0 * g))         # the lower lip slides out over the belly
        k = ramp(t, 0.8, 1.1) * (1 - ramp(t, 1.9, L))
        lids(d, 0, wide=k)
        put(d, "eyeball", scl=(1 + 0.06 * k, 1 + 0.06 * k, 1 + 0.06 * k))
        return d
    out.append(clip(m, "attack.cast", L, False, cast))

    # ---- special: spawning Gillians - the mass convulses, the flanks swell, the mouth gapes
    L = 3.0
    k_ = track([(0, (0,)), (0.6, (0.4,)), (1.6, (1,), "in"), (1.9, (1.1,)), (2.2, (0,), "out"), (L, (0,))])

    def special(t):
        d = {}
        k = k_(t)[0]
        sh = math.sin(t * 30) * k
        put(d, "body", rot=(sh * 1.2, 0, sh), scl=(1 + 0.05 * k, 1 + 0.08 * k, 1 + 0.05 * k))
        put(d, "lobe_left", rot=(0, 0, -14 * k), scl=(1 + 0.1 * k, 1 + 0.1 * k, 1 + 0.1 * k))
        put(d, "lobe_right", rot=(0, 0, 14 * k), scl=(1 + 0.1 * k, 1 + 0.1 * k, 1 + 0.1 * k))
        put(d, "jaw", rot=(4 + 30 * k, 0, 0), pos=(0, -1.5 * k, -3.5 * k))
        put(d, "head", rot=(-15 * k, 0, 0))
        lids(d, 0.7 * k)
        for b in al:
            put(d, b, rot=(-10 * k, 0, -12 * k))
        for b in ar:
            put(d, b, rot=(-10 * k, 0, 12 * k))
        return d
    out.append(clip(m, "attack.special", L, False, special))

    # ---- hurt
    L = 0.6
    f = track([(0, (0,)), (0.15, (1,), "out"), (L, (0,))])

    def hurt(t):
        k = f(t)[0]
        d = {}
        put(d, "body", rot=(-4 * k, 0, 3 * k), scl=(1 + 0.03 * k, 1 - 0.04 * k, 1 + 0.03 * k))
        lids(d, 0.9 * k)
        put(d, "jaw", rot=(4 + 18 * k, 0, 0))
        return d
    out.append(clip(m, "misc.hurt", L, False, hurt))

    # ---- roar: rears up, the eye glares wide, the mouth splits open, the arms thrown out
    L = 2.4
    k_ = track([(0, (0,)), (0.6, (1,), "out"), (1.8, (1,)), (L, (0,))])

    def roar(t):
        d = {}
        k = k_(t)[0]
        tr = 0.6 * math.sin(t * 40) * k
        put(d, "body", rot=(-8 * k + tr, 0, tr), scl=(1, 1 + 0.05 * k, 1))
        put(d, "jaw", rot=(4 + 45 * k, 0, 0), pos=(0, -2.5 * k, -5.0 * k))
        lids(d, 0, wide=k)
        put(d, "eyeball", scl=(1 + 0.08 * k, 1 + 0.08 * k, 1 + 0.08 * k))
        put(d, "head", rot=(-20 * k, 0, 0))
        for b in al:
            put(d, b, rot=(-18 * k, 0, -10 * k))
        for b in ar:
            put(d, b, rot=(-18 * k, 0, 10 * k))
        return d
    out.append(clip(m, "misc.roar", L, False, roar))

    # ---- die: the eye rolls up and the lids sink shut, the mass sags and melts outward into the ground
    L = 3.0
    sag = track([(0, (0,)), (0.6, (0.1,)), (2.4, (1,), "in"), (L, (1,))])

    def die(t):
        d = {}
        k = sag(t)[0]
        put(d, "body", scl=(1 + 0.25 * k, 1 - 0.55 * k, 1 + 0.25 * k), rot=(6 * k, 0, 0))
        put(d, "skirt", scl=(1 + 0.3 * k, 1 - 0.3 * k, 1 + 0.3 * k))
        put(d, "eyeball", rot=(-28 * ramp(t, 0, 0.8), 0, 0))
        lids(d, 0.85 * ramp(t, 1.2, 2.4))
        put(d, "jaw", rot=(4 + 35 * ramp(t, 0, 0.6), 0, 0))
        put(d, "head", rot=(30 * k, 0, 20 * k))
        for b in al + ar:
            put(d, b, rot=(20 * k, 0, 0))
        return d
    out.append(clip(m, "misc.die", L, "hold", die, fps=12))
    return out
