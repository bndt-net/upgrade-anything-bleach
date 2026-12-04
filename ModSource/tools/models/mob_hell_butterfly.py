"""Hell Butterfly (Jigokuchō): a small black swallowtail, the Soul Society messenger, as ambient wildlife.

A slim black body (round head with dark red eyes, a furry thorax, a ringed abdomen tapering to a point), two
clubbed antennae and six hair-thin legs. Two pairs of wings, each cut from many thin strips so the outline is
curved: long pointed forewings and rounded, scalloped hindwings that end in the short spatulate swallowtail
points. Wings are black with a faint violet sheen at the base, slightly lighter veins, a thin crimson-purple
margin, a row of small dim crimson spots inside it and a red crescent at the inner corner of each hindwing.
The glow mask holds only the faintest glow along the wing margins.

Hitbox 0.3 x 0.3 blocks (4.8 px). Wingspan about 9.4 px, so the wings leave the hitbox.
Bones: root, body, antenna_left/right, wing_fore_left/right, wing_hind_left/right (no `head` bone: the renderer
would turn it toward the look direction).
Animations: misc.idle (perched, wings held up, slowly opening and closing), move.fly (uneven flutter: quick
double beats and glides, the body bobbing and rolling), misc.die (wings fold, it drops).

    python ModSource/tools/models/generate.py hell_butterfly
"""
import math

import numpy as np

from geo import Model
from registry import mob
from sculpt import blob, oseg, smat
from anims2 import track, put, clip, wave
from kit_hollow import ramp
from passive_kit import (loft, flat_poly, paint_all, C, fill, blend, smooth, poly_dist, hashn)

S = 0.9                 # overall wing scale
BY = 1.3                # body centre height (perched on its short legs)
BIND = 35.0             # wings rest in a V (degrees above horizontal)
ROOT_X = 0.35           # wing roots, either side of the thorax

FORE = [(0.0, -1.5), (1.2, -2.3), (2.4, -2.9), (3.6, -3.3), (4.5, -3.55), (4.85, -3.3), (4.75, -2.6), (4.4, -1.7),
        (3.9, -0.8), (3.3, -0.15), (2.2, 0.05), (1.0, 0.0), (0.0, -0.3)]
FORE_MARGIN = [3, 4, 5, 6, 7, 8, 9]
HIND = [(0.0, -0.5), (1.6, -0.4), (2.8, -0.1), (3.5, 0.45), (3.65, 1.2), (3.35, 1.7), (3.25, 2.0), (2.9, 2.35),
        (2.75, 2.65), (2.3, 2.95), (2.4, 4.35), (2.15, 4.75), (1.75, 4.55), (1.65, 3.25), (1.2, 3.0), (0.6, 2.4),
        (0.2, 1.5), (0.0, 0.5)]
HIND_MARGIN = list(range(2, 14))

FORE = [(a * S, b * S) for a, b in FORE]
HIND = [(a * S, b * S) for a, b in HIND]
FORE_Y = BY + 0.32
HIND_Y = BY + 0.24
FORE_Z = -0.75
HIND_Z = -0.35

BLACK = C("#110d15")
SHEEN = C("#2a2040")
VEIN = C("#2c2532")
EDGE = C("#a3214f")
EDGE_IN = C("#3a0f22")
SPOT = C("#6e1a3d")
LUNULE = C("#b0263f")


def wing_col(poly, margin, root_z, hind):
    def colfn(x, y, z, face):
        a = np.abs(x) - ROOT_X
        b = z - root_z
        d = poly_dist(poly, a, b, margin)
        r = np.sqrt(a * a + (b - (0.3 if hind else -0.9) * S) ** 2)
        col = fill(a.shape, BLACK)
        col = blend(col, SHEEN, 0.55 * (1 - smooth(0.2, 2.6, r)))
        th = np.arctan2(b - (-0.2 if hind else -0.8), a + 0.3)
        vein = (np.abs(np.sin(th * (6.0 if hind else 7.0))) < 0.13) & (r > 0.7) & (d > 0.35)
        col = blend(col, VEIN, 0.8 * vein)
        # dim spots in a row inside the margin
        spot = (d > 0.45) & (d < 0.75) & (np.cos(th * (9.0 if hind else 10.0) + 0.6) > 0.55)
        col = blend(col, SPOT, 0.85 * spot)
        if hind:   # red crescent at the inner corner (anal angle), above the tail
            lu = ((a - 1.25 * S) / 0.55) ** 2 + ((b - 2.55 * S) / 0.32) ** 2
            col = blend(col, LUNULE, 0.9 * (lu < 1.0) * (d > 0.3))
        col = blend(col, EDGE_IN, 1.0 * (d < 0.36))
        col = blend(col, EDGE, 1.0 * (d < 0.2))
        col = col * (1.0 + 0.05 * hashn(a * 3, b * 3, 1.0))[..., None]
        if face == "down":          # underside: a touch duller and browner
            col = col * np.array([0.92, 0.85, 0.85])
        elif face not in ("up",):   # strip edges
            col = col * 0.85
        return col

    def glowfn(x, y, z, face):
        a = np.abs(x) - ROOT_X
        b = z - root_z
        d = poly_dist(poly, a, b, margin)
        mask = d < 0.16
        return fill(a.shape, EDGE * 0.32), mask
    return colfn, glowfn


@mob("hell_butterfly")
def hell_butterfly():
    m = Model("hell_butterfly", density=5.0, tex_max=256, rig="butterfly")
    body_m = smat(m, "body", "#1b1620", light="#3b3346", dark="#110e15", edge="#060508", style="soft", ao=0.05,
                  noise=0.02)
    fur = smat(m, "fur", "#211b27", light="#40374a", dark="#15111a", edge="#08060a", style="shag")
    eye = smat(m, "eye", "#4a1220", light="#8a2a3a", dark="#300a14", edge="#16040a", style="soft", ao=0.0)
    leg = smat(m, "leg", "#16121a", light="#2c2633", dark="#0e0b11", edge="#050406", style="soft")

    body = m.bone("body", "root", (0, BY, -0.6))
    # head, eyes, thorax, abdomen
    blob(body, (0, BY + 0.05, -1.85), (0.42, 0.4, 0.38), body_m, layers=2, ring=3, dens=0.6)
    for sx in (-1, 1):
        body.cube((0.24, 0.34, 0.34), c=(sx * 0.36, BY + 0.1, -1.95), mat=eye, dens=0.6)
    blob(body, (0, BY + 0.02, -0.95), (0.55, 0.5, 0.75), fur, layers=3, ring=3, dens=0.6)
    loft(body, [(-0.35, 0.45, 0.42, 0.42, BY - 0.04), (0.45, 1.25, 0.38, 0.38, BY - 0.1),
                (1.25, 2.05, 0.31, 0.31, BY - 0.15), (2.05, 2.75, 0.22, 0.23, BY - 0.19),
                (2.75, 3.2, 0.12, 0.13, BY - 0.22)], body_m, dens=0.6)
    # six thin legs from the underside of the thorax
    for sx in (-1, 1):
        for i, (z, dz, sp) in enumerate(((-1.35, -0.45, 0.7), (-0.95, 0.0, 0.8), (-0.55, 0.5, 0.75))):
            p0 = (sx * 0.22, BY - 0.35, z)
            kn = (sx * (sp * 0.8), BY - 0.25, z + dz * 0.6)
            ft = (sx * sp, 0.0, z + dz)
            oseg(body, p0, kn, 0.1, 0.1, leg, overlap=0.05, dens=0.6)
            oseg(body, kn, ft, 0.09, 0.09, leg, overlap=0.05, dens=0.6)

    # antennae: long and thin, ending in a club
    for side, sx in (("left", 1), ("right", -1)):
        p0 = (sx * 0.15, BY + 0.3, -2.05)
        a = m.bone("antenna_" + side, "body", p0)
        mid = (sx * 0.5, BY + 0.85, -3.0)
        tip = (sx * 0.85, BY + 1.25, -3.85)
        oseg(a, p0, mid, 0.1, 0.1, leg, overlap=0.05, dens=0.6)
        oseg(a, mid, tip, 0.1, 0.1, leg, overlap=0.05, dens=0.6)
        a.cube((0.22, 0.22, 0.34), c=tip, mat=body_m, dens=0.6)

    # wings: flat strips cut from the outline (forewing a hair above the hindwing so they never z-fight)
    wing_mats = []
    for side, sx in (("left", 1), ("right", -1)):
        fw = m.bone("wing_fore_" + side, "body", (sx * ROOT_X, FORE_Y, FORE_Z), rot=(0, 0, -sx * BIND))
        hw = m.bone("wing_hind_" + side, "body", (sx * ROOT_X, HIND_Y, HIND_Z), rot=(0, 0, -sx * BIND))
        fm = smat(m, "wing_fore_" + side, "#b4b4b4", style="flat", noise=0.0)
        hm = smat(m, "wing_hind_" + side, "#b4b4b4", style="flat", noise=0.0)
        flat_poly(fw, FORE, "xz", (sx * ROOT_X, FORE_Y, FORE_Z), 0.12, fm, step=0.34, sign=sx)
        flat_poly(hw, HIND, "xz", (sx * ROOT_X, HIND_Y, HIND_Z), 0.12, hm, step=0.34, sign=sx)
        wing_mats += [(fm, FORE, FORE_MARGIN, FORE_Z, False), (hm, HIND, HIND_MARGIN, HIND_Z, True)]
    for mt, poly, mg, rz, hind in wing_mats:
        colfn, glowfn = wing_col(poly, mg, rz, hind)
        paint_all(m, mt, colfn, glowfn)
    m.params.update(anims=butterfly_anims)
    return m


# ============================================================================= animations
def _wings(d, fore, hind):
    """fore / hind: angle of each wing above horizontal (degrees); 90 = upright, folded together over the back."""
    for side, sg in (("left", 1), ("right", -1)):
        put(d, "wing_fore_" + side, rot=(0, 0, -sg * (fore - BIND)))
        put(d, "wing_hind_" + side, rot=(0, 0, -sg * (hind - BIND)))


def butterfly_anims(m):
    out = []

    # ---- idle: perched, wings held up together; now and then they open slowly, rest, and close again
    L = 4.0
    U = track([(0, (86,)), (0.6, (86,)), (1.5, (42,), "io"), (2.0, (38,)), (2.9, (84,), "io"), (3.3, (86,)),
               (3.55, (70,), "io"), (3.8, (86,), "io"), (L, (86,))])

    def idle(t):
        d = {}
        u = U(t)[0]
        uh = U(max(0.0, t - 0.12))[0]
        _wings(d, u, uh - 2)
        put(d, "body", rot=(-4 + 1.0 * wave(t, L / 2), 0, 0))
        for side, sg in (("left", 1), ("right", -1)):
            tw = 6 * max(0.0, wave(t, 1.3, 0.2 if sg > 0 else 0.45)) ** 6
            put(d, "antenna_" + side, rot=(-4 + 3 * wave(t, L, 0.1 * sg) - tw, sg * 3 * wave(t, L / 2, 0.3), 0))
        return d
    out.append(clip(m, "misc.idle", L, True, idle, fps=20))

    # ---- fly: an uneven flutter - a quick double beat, a short glide, a single beat, a longer sinking glide
    L = 1.2
    F = track([(0, (78,)), (0.08, (-28,), "out"), (0.17, (74,), "io"), (0.25, (-32,), "out"), (0.36, (55,), "io"),
               (0.52, (24,), "io"), (0.62, (82,), "io"), (0.72, (-24,), "out"), (0.86, (38,), "io"),
               (1.06, (30,), "io"), (L, (78,), "io")])
    BOB = track([(0, (0, 0, 0)), (0.1, (0, 0.5, 0)), (0.28, (0, 1.4, 0), "out"), (0.55, (0, 0.8, 0)),
                 (0.76, (0, 1.6, 0), "out"), (1.08, (0, 0.4, 0)), (L, (0, 0, 0))])
    ROLL = track([(0, (6, 0, 0)), (0.25, (2, 6, -7)), (0.5, (9, 4, 4)), (0.78, (3, -5, 8)), (1.0, (8, -3, -3)),
                  (L, (6, 0, 0))])

    def fly(t):
        d = {}
        u = F(t)[0]
        uh = F((t - 0.035) % L)[0]
        _wings(d, u, uh * 0.92 + 4)
        put(d, "root", pos=BOB(t), rot=ROLL(t))
        put(d, "body", rot=(4 * wave(t, L / 3, 0.1), 0, 0))
        for side, sg in (("left", 1), ("right", -1)):
            put(d, "antenna_" + side, rot=(10 + 4 * wave(t, L / 3, 0.3), sg * -3, 0))
        return d
    out.append(clip(m, "move.fly", L, True, fly, fps=40))

    # ---- die: the wings snap shut over the back and it tips over onto its side
    L = 0.8

    def die(t):
        d = {}
        k = ramp(t, 0.0, 0.3)
        _wings(d, 38 + 50 * k, 34 + 52 * k)
        f = ramp(t, 0.2, 0.75)
        # it tips onto its side, closed wings lying flat on the ground. The mod's renderer has no death tip-over
        # (EntityClient.MobRenderer.getDeathMaxRotation = 0), so the roll is all here; the position keeps the
        # body centre over the feet and lowers it until it rests on its flank (body half-thickness 0.5 px).
        th = math.radians(82 * f)
        cy = BY + (0.5 - BY) * f
        put(d, "root", rot=(6 * f, 0, 82 * f), pos=(-BY * math.sin(th), cy - BY * math.cos(th), 0))
        put(d, "body", rot=(12 * k, 0, 0))
        for side in ("left", "right"):
            put(d, "antenna_" + side, rot=(25 * k, 0, 0))
        return d
    out.append(clip(m, "misc.die", L, "hold", die, fps=20))
    return out
