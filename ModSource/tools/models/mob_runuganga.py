"""Runuganga (second generation, redesign): a colossal hunched giant of white sand rising out of the desert.

No legs: a wide dune skirt slumps on the ground, wind-streaked drifts trailing off it, and a cone of sagging
sand climbs into a narrow waist. Above it the torso widens into a ribcage (ribs of hardened sand around a
Hollow hole) and a heavy hunched back with wind-carved ridges, the shoulders high and forward of the hips.
The head hangs low and forward on a thick neck: a rounded skull of sand behind a flat, wide bone mask with a
heavy angry brow, recessed glowing eye slits, cheek bars, side plates and a row of separate teeth over a
hinged jaw. Shoulders are layered shelves of sand; the right one is cracked and breaking apart. Huge arms
with thick forearms end in big hands resting on the sand, four separate fingers and a thumb that can close.
Curtains of sand stream from under the arms, from the elbows, down the back and off the broken shoulder.
(Weak to water: the texture is dry, pale sand.)
Hitbox 6.0 x 8.0 blocks (96 x 128 px).
Bones: root, mound, body, head, jaw, cero, arm_*(_lower), hand_*, finger_*_1..4, thumb_*, pour_1..7.
"""
import math

from geo import Model, Mat, h01
from parts import HOLE, cero_marker
from registry import mob
from sculpt import glow_dot, blob, limb, spike, rseg, oseg, smat, plate, lerp, vadd, vsub, vmul, vnorm
from anims2 import track, put, clip, wave
from kit_hollow import ramp

EYE = "#ffcf3a"
SLIT = Mat("#0b070d", style="flat")
SIDES = (("left", 1), ("right", -1))
FINGER_DX = (-7.4, -2.5, 2.5, 7.4)
RIB = (0, 59.0, -1.0)            # ribcage centre
RIB_T = 20.0                     # and its forward lean (deg)


def jit(*k, a=1.0):
    """Deterministic jitter in [-a, a]."""
    return (h01("rg", *k) - 0.5) * 2 * a


def rotx(p, c, deg):
    """Point p turned about the X axis through c the way a cube with rot=(deg, 0, 0) is (positive leans the top
    toward -Z)."""
    t = math.radians(deg)
    y, z = p[1] - c[1], p[2] - c[2]
    return (p[0], c[1] + y * math.cos(t) + z * math.sin(t), c[2] - y * math.sin(t) + z * math.cos(t))


def arm_pts(sgn):
    """Shoulder, elbow and wrist: elbows flared out and back, forearms reaching forward to the sand."""
    return (sgn * 33.0, 76.0, -6.0), (sgn * 49.0, 48.0, -1.0), (sgn * 42.0, 17.0, -31.0)


def tilted_hole(bone, c, size, sgn, rim_mat, rim):
    """Hollow hole on the tilted ribcage: black panel and raised rim, all turned with the ribcage (sgn -1 front)."""
    w, h = size
    kw = dict(rot=(RIB_T, 0, 0), piv=RIB)
    dz = sgn * 0.55
    bone.cube((w, h, 1.2), c=(c[0], c[1], c[2] + dz), mat=HOLE, **kw)
    z = c[2] + dz * 1.4
    bone.cube((w + 2 * rim, rim, 1.4), c=(c[0], c[1] + h / 2 + rim / 2, z), mat=rim_mat, **kw)
    bone.cube((w + 2 * rim, rim, 1.4), c=(c[0], c[1] - h / 2 - rim / 2, z), mat=rim_mat, **kw)
    bone.cube((rim, h, 1.4), c=(c[0] - w / 2 - rim / 2, c[1], z), mat=rim_mat, **kw)
    bone.cube((rim, h, 1.4), c=(c[0] + w / 2 + rim / 2, c[1], z), mat=rim_mat, **kw)


def eye_slit(bone, c, size, roll):
    """Recessed slanted eye slit: two dark crossed cubes (offset in depth so no faces share a plane) and a
    glowing iris in front of them."""
    w, h = size
    kw = dict(rot=(0, 0, roll), piv=c)
    bone.cube((w, h * 0.7, 0.5), c=c, mat=SLIT, dens=1.2, **kw)
    bone.cube((w * 0.7, h, 0.5), c=vadd(c, (0, 0, 0.08)), mat=SLIT, dens=1.2, **kw)
    ic = vadd(c, (0, 0, -0.2))
    bone.cube((w * 0.34, h * 0.34 + 0.2, 0.3), c=ic, mat=Mat(EYE, style="flat"), dens=1.4, rot=(0, 0, roll),
              piv=ic).decal("all", glow_dot(EYE, 0.7, 0.7))


def stream(bone, p, L, mat, mat2, w=3.0, d=1.6, lump=True):
    """One falling stream of sand: a lump where it leaves the body, a column that thins into a point."""
    q = vadd(p, (0, -L * 0.68, 0))
    if lump:
        oseg(bone, vadd(p, (0, 1.0, 0)), vadd(p, (0, -L * 0.2, 0)), w * 1.5, d * 1.4, mat2, overlap=0.0)
    oseg(bone, p, q, w, d, mat, overlap=0.3)
    spike(bone, q, vadd(p, (0, -L, 0)), w * 0.8, mat2, w1=0.5, n=1, h0=d * 0.8)


@mob("runuganga")
def runuganga():
    m = Model("runuganga", density=0.5, tex_max=512, rig="giant")
    sand = smat(m, "sand", "#e2d6b0", light="#f3ead0", dark="#c2b38a", edge="#857858", style="hide", mottle=0.07,
                hgrad=0.1)
    sand2 = smat(m, "sand2", "#d6c89f", light="#ebe0bf", dark="#b4a47a", edge="#766a4b", style="hide", mottle=0.07)
    sand3 = smat(m, "sand3", "#ece3c6", light="#faf4e0", dark="#cfc29c", edge="#91845f", style="soft", ao=0.1)
    crack = smat(m, "crack", "#7d6e4e", light="#93835f", dark="#5e5239", edge="#3a3122", style="hide", ao=0.0)
    mask = smat(m, "mask", "#f0ede3", light="#fefdf9", dark="#cbc5b6", edge="#8a8376", style="ivory", ao=0.06,
                curve=0.06)
    teeth = smat(m, "teeth", "#f4f1e7", light="#ffffff", dark="#d2ccbc", edge="#948c7e", style="ivory", ao=0.0)
    mouth = m.mat("mouth", "#1c0f0d", style="flat")

    # ================================================================== the dune it rises from
    # Built from layers turned against each other and tilted a little, so it slumps instead of stepping.
    mound = m.bone("mound", "root", (0, 0, 4))
    blob(mound, (0, 0.0, 9.0), (48.0, 14.0, 42.0), sand2, layers=6, ring=3, ylim=(0, 1))          # dune
    # drifts round the back and sides, each trailing a low wind-carved crest outward
    for i, deg in enumerate((62, 104, 145, 185, 225, 266, 302)):
        a = math.radians(deg + jit("a", i, a=8))
        rad = (math.sin(a), 0, -math.cos(a))
        c = (rad[0] * (37 + jit("r", i, a=3)), 0.3 + 0.03 * i, 9 + rad[2] * (33 + jit("q", i, a=3)))
        hh = 6.5 + 3.0 * h01("rg", "h", i)
        blob(mound, c, (10.0 + 3 * h01("rg", "w", i), hh, 12.0 + 4 * h01("rg", "d", i)), sand if i % 2 else sand2,
             layers=2, ring=2, rot=(0, round(-deg, 2), 0), ylim=(0, 1))
        top = vadd(c, (0, hh * 0.55, 0))
        L = 14 + 5 * h01("rg", "t", i)
        spike(mound, top, vadd(c, (rad[0] * L, 0.4, rad[2] * L)), 5.5, sand3, w1=1.2, n=1, h0=2.4)
    # the sand that slumps up into the waist, trailing behind it, sagging lumps sliding down it
    blob(mound, (0, 9.0, 12.0), (29.0, 6.5, 28.0), sand, layers=3, ring=3, rot=(-6, 30, 0))
    blob(mound, (0, 16.0, 11.0), (22.0, 6.5, 21.0), sand, layers=3, ring=3, rot=(5, 12, 3))
    for j in range(4):
        a = math.radians(j * 90 + 45 + jit("s", j, a=12))
        c = (math.sin(a) * 23.0, 12.0 + jit("sy", j, a=2), 11.0 - math.cos(a) * 20.0)
        blob(mound, c, (7.0, 8.5, 6.0), sand2 if j % 2 else sand, layers=2, ring=2,
             rot=(round(jit("sx", j, a=10), 2), round(-math.degrees(a), 2), 0), ylim=(-0.7, 1.0))

    # ================================================================== torso: narrow waist, ribcage, hunched back
    # The spine leans forward: each mass sits further forward than the one below and is tilted with it.
    body = m.bone("body", "root", (0, 20.0, 8.0))
    blob(body, (0, 30.0, 11.0), (19.0, 10.0, 17.0), sand, layers=3, ring=3, rot=(8, 0, 0))            # waist
    blob(body, (0, 44.0, 7.0), (23.0, 9.5, 19.0), sand, layers=3, ring=3, rot=(14, 22.5, 0))          # belly
    blob(body, RIB, (30.0, 13.0, 21.0), sand, layers=4, ring=3, rot=(RIB_T, 0, 0))                     # ribcage
    blob(body, (0, 72.0, -5.0), (36.0, 9.0, 19.0), sand, layers=3, ring=3, rot=(26, 0, 0))            # shoulder yoke
    blob(body, (0, 79.0, 6.0), (27.0, 11.0, 17.0), sand2, layers=3, ring=3, rot=(34, 0, 0))           # hunched back
    for sx in (-1, 1):
        limb(body, [(sx * 6.0, 85.0, 0.0), (sx * 27.0, 79.0, -4.0)], [13.0, 11.0], sand2, heights=[11.0, 10.0], k=0.7)
        blob(body, rotx((sx * 11.5, 70.0, -16.0), RIB, RIB_T), (11.0, 6.5, 5.5), sand2, layers=2, ring=2,
             rot=(RIB_T, 0, 0))                                                                       # pectorals
    # ribs of hardened sand hugging the ribcage, clear of the hole
    for i, y in enumerate((60.5, 53.5)):
        q = math.sqrt(max(0.0, 1 - ((y - RIB[1]) / 13.0) ** 2))
        for sx in (-1, 1):
            pts = []
            for th in (30, 52, 72, 92):
                t = math.radians(th)
                pts.append(rotx((sx * (30 * q + 0.8) * math.sin(t), y - 0.06 * th + 2.0,
                                 RIB[2] - (21 * q + 0.8) * math.cos(t)), RIB, RIB_T))
            for k in range(3):
                rseg(body, pts[k], pts[k + 1], 2.8 - 0.3 * i, 2.6, sand2 if (i + k) % 2 else sand3, k=1.0, overlap=0.6)
    # the Hollow hole, through and through
    tilted_hole(body, (0, 57.0, RIB[2] - 20.3), (12.0, 12.0), -1, sand3, 2.2)
    tilted_hole(body, (0, 57.0, RIB[2] + 20.3), (10.0, 10.0), 1, sand2, 2.0)
    # wind-carved fins down the hunched spine, swept up and back, and smaller ones beside them
    for i, (y, zb) in enumerate(((86.0, 15.0), (79.0, 22.5), (70.0, 23.0), (61.0, 20.5), (52.0, 23.0), (43.0, 25.0),
                                 (34.0, 26.5))):
        s = 1.0 - 0.07 * i
        spike(body, (jit("fx", i, a=0.4), y, zb - 3.0), (0, y + 6.0 * s, zb + 8.0 * s), 3.2 * s, sand3 if i % 2 else sand2,
              n=2 if i < 4 else 1, w1=0.8, h0=8.0 * s)
    for i, (y, zb) in enumerate(((80.0, 20.0), (71.0, 22.0))):
        for sx in (-1, 1):
            spike(body, (sx * 12.5, y, zb - 3.0), (sx * 16.0, y + 4.0, zb + 5.0), 2.6, sand3, n=1, w1=0.8, h0=5.0)

    # ================================================================== head: low and forward, the mask
    hx = (0, -7.0, -11.0)                        # the head hangs this far below / ahead of an upright pose

    def H(x, y, z):
        return (x + hx[0], y + hx[1], z + hx[2])
    head = m.bone("head", "body", H(0, 84.0, -6.0))
    rseg(head, (0, 72.0, -6.0), H(0, 95.0, -15.0), 15.0, 13.0, sand, k=0.7)                         # neck
    blob(head, H(0, 99.0, -14.0), (13.5, 10.5, 12.5), sand, layers=3, ring=3)                       # skull
    # sand crest swept back off the crown by the wind
    spike(head, H(0, 107.0, -17.0), H(0, 112.0, 0.0), 7.0, sand2, n=3, w1=1.6, h0=4.5, bend=(0, 2.0, 0))
    for sx in (-1, 1):
        spike(head, H(sx * 7.0, 106.0, -15.0), H(sx * 10.5, 109.5, -1.5), 4.5, sand3, n=2, w1=1.0, h0=3.0)
    # the mask: wide flat plate, heavy angry brow, nasal ridge, cheek bars, side plates
    plate(head, H(0, 101.0, -26.0), 30.0, 15.0, 4.0, mask, layers=5, bulge=1.2, round_=0.45, dens=0.9)
    for sx in (-1, 1):
        rseg(head, H(sx * 1.2, 104.4, -30.0), H(sx * 15.6, 106.6, -27.0), 3.2, 3.0, mask, k=0.75, dens=0.9)
        eye_slit(head, H(sx * 8.2, 101.3, -29.25), (9.0, 2.3), -sx * 7.0)
        oseg(head, H(sx * 4.2, 97.4, -30.0), H(sx * 15.2, 98.6, -27.4), 2.6, 3.2, mask, dens=0.9)   # cheek bar
        rseg(head, H(sx * 15.6, 107.2, -25.4), H(sx * 15.0, 92.4, -24.2), 3.0, 4.2, mask, k=0.8, dens=0.9)
    rseg(head, H(0, 104.6, -30.3), H(0, 96.6, -30.4), 3.0, 2.4, mask, k=0.8, dens=0.9)              # nasal ridge
    head.cube((27.0, 5.2, 1.6), c=H(0, 91.6, -27.4), mat=mouth)                                       # mouth cavity
    for i in range(10):
        x = (i - 4.5) * 2.6
        lo = 89.0 if i in (1, 8) else 90.4 + 0.3 * ((i * 7) % 3)
        spike(head, H(x, 94.6, -28.9), H(x * 1.01, lo, -29.1), 2.2, teeth, n=2, w1=0.9, h0=1.8, dens=1.2)
    jaw = m.bone("jaw", "head", H(0, 93.0, -14.0))
    plate(jaw, H(0, 87.6, -25.6), 25.0, 6.4, 3.4, mask, layers=2, bulge=0.8, round_=0.5, dens=0.9)
    for sx in (-1, 1):
        rseg(jaw, H(sx * 12.4, 92.0, -16.0), H(sx * 12.0, 87.6, -24.6), 2.8, 3.6, mask, k=0.8, dens=0.9)
    spike(jaw, H(0, 85.0, -26.8), H(0, 82.4, -28.2), 3.4, mask, n=1, h0=2.6)
    for i in range(9):
        x = (i - 4) * 2.6
        spike(jaw, H(x, 90.0, -27.9), H(x, 92.7, -28.0), 2.0, teeth, n=1, w1=0.9, h0=1.5, dens=1.2)
    cero_marker(m, "jaw", H(0, 90.0, -34.0))

    # ================================================================== arms, hands, fingers
    for side, sgn in SIDES:
        sh, el, wr = arm_pts(sgn)
        a = m.bone("arm_" + side, "body", sh)
        blob(a, vadd(sh, (sgn * 1.0, 1.0, 0.5)), (13.0, 12.0, 14.0), sand, layers=3, ring=2)       # shoulder
        limb(a, [sh, lerp(sh, el, 0.5), el], [18.0, 17.0, 14.0], sand, heights=[18.0, 16.0, 14.0], sub=1, k=0.7)
        blob(a, vadd(lerp(sh, el, 0.42), (-sgn * 1.0, 0, -6.0)), (7.0, 9.0, 5.5), sand, layers=2, ring=2)  # biceps
        # shoulder cap of packed sand sloping outward; the right one is cracked and breaking off
        cap = vadd(sh, (sgn * 5.0, 8.0, 0.5))
        blob(a, cap, (11.0, 6.0, 12.5), sand2, layers=2, ring=3, ylim=(-0.4, 1.0), rot=(0, 0, sgn * 14))
        if sgn < 0:
            # the top stratum broken into tilted slabs with gaps between them
            for k, (dx, dy, dz, sz, rot) in enumerate(((2.0, 13.5, -4.5, (6.5, 5.5, 5.5), (18, 12, -24)),
                                                       (-3.0, 12.5, 1.5, (5.5, 5.0, 5.0), (-14, -20, 30)),
                                                       (1.0, 12.0, 7.0, (4.5, 4.0, 4.5), (25, 35, -12)))):
                c = vadd(sh, (-6.0 + dx, dy, dz))
                a.cube(sz, c=c, mat=sand2 if k != 1 else sand, rot=rot, piv=c)
            # cracks running down the outside of the shoulder
            for p0, p1 in (((-12.0, 6.0, -7.0), (-14.5, -2.0, -5.0)), ((-14.0, 1.0, 8.5), (-14.0, -7.0, 6.0)),
                           ((-13.5, 8.0, 1.0), (-15.0, 0.0, 1.5))):
                oseg(a, vadd(sh, p0), vadd(sh, p1), 0.9, 0.9, crack, overlap=0.2)
            a.cube((4.5, 4.0, 5.0), c=vadd(sh, (-14.2, -4.0, -0.5)), mat=crack)                       # gouge
        low = m.bone("arm_%s_lower" % side, "arm_" + side, el)
        blob(low, el, (8.5, 8.5, 8.5), sand2, layers=2, ring=2)                                       # elbow
        limb(low, [el, lerp(el, wr, 0.45), wr], [15.0, 18.5, 12.0], sand, heights=[14.0, 17.0, 11.5], sub=2, k=0.7)
        spike(low, vadd(el, (sgn * 2.0, -1.0, 4.0)), vadd(el, (sgn * 5.0, -5.0, 14.0)), 6.5, sand3, n=2, w1=1.4)
        for t, L in ((0.35, 8.0),):                                                         # forearm fins
            b0 = vadd(lerp(el, wr, t), (sgn * 7.5, 0, 3.0))
            spike(low, b0, vadd(b0, (sgn * L * 0.6, L * 0.4, L * 0.7)), 4.5, sand2, n=1, w1=1.4, h0=3.0)
        hand = m.bone("hand_" + side, "arm_%s_lower" % side, wr)
        palm_c = (sgn * 42.0, 6.6, -40.5)
        limb(hand, [wr, (sgn * 42.0, 9.5, -36.0)], [12.0, 13.0], sand, heights=[11.0, 8.5], k=0.7)
        blob(hand, palm_c, (10.0, 4.2, 8.5), sand2, layers=2, ring=3)
        for fi, dx in enumerate(FINGER_DX):
            base = (sgn * (42.0 + dx), 7.0, -47.5)
            f = m.bone("finger_%s_%d" % (side, fi + 1), "hand_" + side, base)
            sp = abs(dx) / 7.4
            mid = (base[0] + sgn * dx * 0.22, 5.4, -53.5 + 0.8 * sp)
            limb(f, [base, mid], [3.8, 3.5], sand, heights=[3.6, 3.2], k=0.75)
            tip = (mid[0] + sgn * dx * 0.12, 0.8, mid[2] - 5.0 + 0.6 * sp)
            spike(f, mid, tip, 3.4, sand2, n=2, w1=1.0, h0=3.0, bend=(0, 1.2, -0.6))
        tb = (sgn * 33.5, 7.0, -38.0)
        th = m.bone("thumb_" + side, "hand_" + side, tb)
        tmid = (sgn * 28.0, 5.0, -44.0)
        limb(th, [tb, tmid], [4.2, 3.8], sand, heights=[4.0, 3.4], k=0.75)
        spike(th, tmid, (sgn * 25.5, 1.0, -48.0), 3.6, sand2, n=2, w1=1.0, h0=3.0, bend=(0, 1.0, 0))

    # ================================================================== curtains of falling sand
    pours = []

    def pour(parent, tops, lens, lump=True):
        b = m.bone("pour_%d" % (len(pours) + 1), parent, tops[0])
        for k, (p, L) in enumerate(zip(tops, lens)):
            stream(b, p, L, sand if k % 2 else sand2, sand2, lump=lump)
        pours.append(b.name)
        return b

    for side, sgn in SIDES:                                    # from under each upper arm
        sh, el, _ = arm_pts(sgn)
        tops = [vadd(lerp(sh, el, t), (-sgn * 6.5, -6.0, 1.5 + 0.4 * k)) for k, t in enumerate((0.3, 0.5, 0.7))]
        pour("arm_" + side, tops, [24.0 + 8 * h01("rg", "pa", side, k) for k in range(3)])
    for side, sgn in SIDES:                                    # from the elbows
        el = arm_pts(sgn)[1]
        tops = [vadd(el, (sgn * dx, -7.0 + 0.5 * k, 3.5 + dz)) for k, (dx, dz) in enumerate(((-2.5, -1.0), (0.4, 1.4), (2.6, -0.4)))]
        pour("arm_%s_lower" % side, tops, [14.0 + 9 * h01("rg", "pe", side, k) for k in range(3)], lump=False)
    for sx in (-1, 1):                                         # down the hunched back
        tops = [(sx * x, 84.0 - 1.5 * k, 20.0 + 1.2 * k) for k, x in enumerate((8.0, 13.0))]
        pour("body", tops, [30.0 + 10 * h01("rg", "pb", sx, k) for k in range(2)])
    sh = arm_pts(-1)[0]
    b = pour("arm_right", [vadd(sh, (-13.0, 4.0, 4.0)), vadd(sh, (-15.5, 2.0, 0.5))], [24.0, 18.0])   # off the broken shoulder
    for k in range(3):                                         # chunks falling with it
        c = vadd(sh, (-14.5 + jit("cx", k, a=1.2), -6.0 - 8.0 * k, 2.5 + jit("cz", k, a=1.5)))
        b.cube((2.6 - 0.4 * k, 2.4 - 0.4 * k, 2.6 - 0.4 * k), c=c, mat=sand3, rot=(20 + 15 * k, 35 * k, 25), piv=c)

    m.params.update(anims=runuganga_anims, pours=pours)
    return m


# ============================================================================= animations
def runuganga_anims(m):
    out = []
    Z = (0, 0, 0)
    pours = m.params["pours"]

    def trickle(d, t):
        for i, b in enumerate(pours):
            f = ((t * 1.3 + i * 0.37) % 1.0)
            put(d, b, scl=(1, 0.85 + 0.3 * f, 1))

    def fingers(d, side, k, spread=0.0):
        """k = 0 open (resting), 1 a closed fist."""
        for i in range(4):
            put(d, "finger_%s_%d" % (side, i + 1), rot=(75 * k + 4 * i * k, 0, 0))
        sg = 1 if side == "left" else -1
        put(d, "thumb_%s" % side, rot=(30 * k, sg * 35 * k, 0))

    # ---- idle: a slow breath through the whole mass, sand trickling, the head turning slowly, fingers kneading
    L = 4.0

    def idle(t):
        d = {}
        b = wave(t, L)
        put(d, "body", rot=(1.5 * b, 2 * wave(t, L * 2), 0), scl=(1 + 0.01 * b, 1 + 0.012 * b, 1))
        put(d, "head", rot=(-1.5 * b, 5 * wave(t, L * 2, 0.2), 0))
        put(d, "jaw", rot=(2 + 1.5 * b, 0, 0))
        for side, sg in SIDES:
            put(d, "arm_" + side, rot=(-1.5 * b, 0, 0))
            put(d, "arm_%s_lower" % side, rot=(1.5 * b, 0, 0))
            put(d, "hand_" + side, rot=(-1.0 * b, 0, 0))
            fingers(d, side, 0.08 + 0.06 * wave(t, L, 0.25 if sg > 0 else 0.6))
        trickle(d, t)
        return d
    out.append(clip(m, "misc.idle", L, True, idle, fps=8))

    # ---- walk: drags itself forward on its hands, the dune rippling under it
    L = 2.6

    def walk(t):
        d = {}
        s = wave(t, L)
        put(d, "body", rot=(4 + 3 * wave(t, L / 2, 0.25), 5 * s, 2 * s))
        put(d, "mound", scl=(1 + 0.03 * wave(t, L / 2), 1 - 0.05 * wave(t, L / 2), 1 + 0.03 * wave(t, L / 2)))
        put(d, "arm_left", rot=(-18 * s, 0, 0))
        put(d, "arm_right", rot=(18 * s, 0, 0))
        put(d, "arm_left_lower", rot=(-10 * max(0, s), 0, 0))
        put(d, "arm_right_lower", rot=(-10 * max(0, -s), 0, 0))
        put(d, "hand_left", rot=(14 * s, 0, 0))
        put(d, "hand_right", rot=(-14 * s, 0, 0))
        fingers(d, "left", 0.35 * max(0, -s))         # dig in while pulling
        fingers(d, "right", 0.35 * max(0, s))
        put(d, "head", rot=(-3, -4 * s, 0))
        trickle(d, t)
        return d
    out.append(clip(m, "move.walk", L, True, walk, fps=12))

    # ---- strike: balls the right hand into a fist, lifts it high and hammers it into the ground
    L = 1.6
    arm = track([(0, Z), (0.7, (-120, 0, 15), "out"), (0.85, (-125, 0, 16)), (1.05, (8, 0, 0), "in"), (1.2, (5, 0, 0)), (L, Z)])
    low = track([(0, Z), (0.7, (-50, 0, 0), "out"), (1.05, (10, 0, 0), "in"), (L, Z)])
    bod = track([(0, Z), (0.7, (-8, 12, 0), "out"), (1.05, (12, -6, 0), "in"), (L, Z)])
    fist = track([(0, (0,)), (0.35, (1,), "out"), (1.25, (1,)), (L, (0,))])

    def strike(t):
        d = {}
        put(d, "arm_right", rot=arm(t))
        put(d, "arm_right_lower", rot=low(t))
        put(d, "hand_right", rot=(-20 * fist(t)[0], 0, 0))
        fingers(d, "right", fist(t)[0])
        put(d, "body", rot=bod(t))
        put(d, "head", rot=(-bod(t)[0] * 0.5, -bod(t)[1] * 0.5, 0))
        put(d, "jaw", rot=(2 + 15 * ramp(t, 0.5, 1.0) * (1 - ramp(t, 1.2, L)), 0, 0))
        trickle(d, t)
        return d
    out.append(clip(m, "attack.strike", L, False, strike))

    # ---- cast: a blast of sand from the mouth - rears, the jaw drops, sprays forward
    L = 2.0
    bod = track([(0, Z), (0.7, (-10, 0, 0), "out"), (1.0, (10, 0, 0), "in"), (1.6, (9, 0, 0)), (L, Z)])
    jw = track([(0, (2, 0, 0)), (0.7, (10, 0, 0)), (1.0, (35, 0, 0), "out"), (1.6, (36, 0, 0)), (L, (2, 0, 0))])

    def cast(t):
        d = {}
        tr = 0.5 * math.sin(t * 40) if 1.0 < t < 1.6 else 0
        put(d, "body", rot=vadd(bod(t), (tr, 0, tr)))
        put(d, "jaw", rot=jw(t))
        put(d, "head", rot=(-bod(t)[0] * 0.3, 0, 0))
        k = ramp(t, 0.7, 1.0) * (1 - ramp(t, 1.6, L))
        for side, _ in SIDES:
            fingers(d, side, 0.5 * k)                  # brace: fingers dig into the sand
        trickle(d, t)
        return d
    out.append(clip(m, "attack.cast", L, False, cast))

    # ---- special: the sand grab - reaches far forward with the hand open, plunges it in, closes, drags back
    L = 2.6
    arm = track([(0, Z), (0.8, (-75, 0, 10), "out"), (1.05, (-30, 0, 5), "in"), (1.4, (-28, 0, 5)), (2.0, (-60, 0, 10), "io"),
                 (L, Z)])
    low = track([(0, Z), (0.8, (-10, 0, 0)), (1.05, (-35, 0, 0), "in"), (1.4, (-38, 0, 0)), (2.0, (-70, 0, 0)), (L, Z)])
    bod = track([(0, Z), (0.8, (16, -10, 0), "out"), (1.05, (22, -8, 0), "in"), (1.4, (20, -8, 0)), (2.0, (-6, 6, 0)), (L, Z)])
    grip = track([(0, (0,)), (0.8, (-0.25,), "out"), (1.05, (-0.15,)), (1.3, (1.0,), "in"), (2.1, (1.0,)), (L, (0,))])
    wrist = track([(0, Z), (0.8, (-25, 0, 0)), (1.05, (10, 0, 0)), (2.0, (25, 0, 0)), (L, Z)])

    def special(t):
        d = {}
        put(d, "arm_left", rot=arm(t))
        put(d, "arm_left_lower", rot=low(t))
        put(d, "hand_left", rot=wrist(t))
        fingers(d, "left", grip(t)[0])
        put(d, "body", rot=bod(t))
        put(d, "head", rot=(-bod(t)[0] * 0.5, 0, 0))
        put(d, "jaw", rot=(2 + 20 * ramp(t, 1.8, 2.1) * (1 - ramp(t, 2.3, L)), 0, 0))
        put(d, "mound", scl=(1 + 0.04 * ramp(t, 0.9, 1.1) * (1 - ramp(t, 1.4, 1.8)), 1, 1))
        trickle(d, t)
        return d
    out.append(clip(m, "attack.special", L, False, special))

    # ---- hurt
    L = 0.6
    f = track([(0, (0,)), (0.15, (1,), "out"), (L, (0,))])

    def hurt(t):
        k = f(t)[0]
        d = {}
        put(d, "body", rot=(-6 * k, 4 * k, 3 * k))
        put(d, "head", rot=(-10 * k, 8 * k, 0))
        put(d, "jaw", rot=(2 + 15 * k, 0, 0))
        for side, _ in SIDES:
            fingers(d, side, 0.4 * k)
        return d
    out.append(clip(m, "misc.hurt", L, False, hurt))

    # ---- roar: rises up out of the sand, arms spread, hands clawed, mask open
    L = 2.4
    k_ = track([(0, (0,)), (0.6, (1,), "out"), (1.8, (1,)), (L, (0,))])

    def roar(t):
        d = {}
        k = k_(t)[0]
        tr = 0.5 * math.sin(t * 40) * k
        put(d, "body", rot=(-10 * k + tr, 0, 0), pos=(0, 4 * k, 0))
        put(d, "head", rot=(-15 * k, 0, tr))
        put(d, "jaw", rot=(2 + 32 * k, 0, 0))
        put(d, "arm_left", rot=(-50 * k, 0, -35 * k))
        put(d, "arm_right", rot=(-50 * k, 0, 35 * k))
        for side, _ in SIDES:
            put(d, "hand_" + side, rot=(-20 * k, 0, 0))
            fingers(d, side, 0.45 * k)
        trickle(d, t)
        return d
    out.append(clip(m, "misc.roar", L, False, roar))

    # ---- die: crumbles - the torso slumps and sinks into the dune as it collapses, the hands go slack
    L = 3.0
    k_ = track([(0, (0,)), (0.5, (0.1,)), (2.6, (1,), "in"), (L, (1,))])

    def die(t):
        d = {}
        k = k_(t)[0]
        put(d, "body", rot=(20 * k, 0, 8 * k), pos=(0, -40 * k, 0), scl=(1 + 0.1 * k, 1 - 0.3 * k, 1 + 0.1 * k))
        put(d, "mound", scl=(1 + 0.25 * k, 1 + 0.2 * k, 1 + 0.25 * k))
        put(d, "head", rot=(25 * k, 0, 0))
        put(d, "jaw", rot=(2 + 30 * ramp(t, 0, 0.5), 0, 0))
        put(d, "arm_left", rot=(-20 * k, 0, -30 * k))
        put(d, "arm_right", rot=(-20 * k, 0, 30 * k))
        for side, _ in SIDES:
            fingers(d, side, -0.15 * k)
        return d
    out.append(clip(m, "misc.die", L, "hold", die, fps=12))
    return out
