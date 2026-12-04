"""Menos Grande tier: the three Gillians, Hooleer and Runuganga."""
import math

from geo import Model, Mat
from parts import d_jagged, MASK, HOLE, TEETH, hole, limb, chain, cero_marker, d_eyes, d_teeth, d_rect, d_many, d_line, d_ellipse
from registry import mob


# ----------------------------------------------------------------------------- Gillian family
def gillian(mid, H, cloak_hex, variant):
    """Standard Menos Grande: tall black cloak, white spike collar, white long-nosed mask, white hands/feet."""
    m = Model(mid, density=0.5, rig="giant")
    k = H / 192.0
    cloak = m.mat("cloak", cloak_hex, style="cloth", noise=0.05)
    cloak_dk = m.mat("cloak_dk", Mat(cloak_hex).dark, style="cloth")
    white = m.mat("white", "#ece9df", light="#fbfaf4", dark="#c7c2b4", edge="#8c857a", style="bone", noise=0.03)
    mask = MASK
    red = "#b3131b"

    def K(v):
        return v * k

    foot_h = K(5)
    hip_y = K(64)
    waist_y = K(100)
    sh_y = K(146)
    # ---- legs: two robe columns that flare at the hem, white pointed feet
    for side, sgn in (("left", 1), ("right", -1)):
        x = sgn * K(10)
        ub = m.bone("leg_" + side, "root", (x, hip_y, 0))
        ub.cube((K(19), hip_y - K(34) + 1, K(24)), tc=(x, hip_y + 0.5, 0), mat=cloak)
        lb = m.bone("leg_%s_lower" % side, "leg_" + side, (x, K(34), 0))
        lb.cube((K(21), K(34) - foot_h + 0.5, K(26)), tc=(x + sgn * K(0.5), K(34), 0), mat=cloak)
        lb.cube((K(23), K(6), K(28)), bc=(x + sgn * K(0.6), foot_h, 0), mat=cloak_dk).decal("sides", d_jagged(0.5, seed=sgn))     # hem
        # foot: white, long and pointed
        lb.cube((K(9), foot_h, K(14)), bc=(x, 0, -K(4)), mat=white)
        lb.cube((K(6), foot_h * 0.75, K(8)), bc=(x, 0, -K(14)), mat=white)
        lb.cube((K(3), foot_h * 0.5, K(6)), bc=(x, 0, -K(20)), mat=white)
    # ---- body
    body = m.bone("body", "root", (0, hip_y, 0))
    body.cube((K(40), waist_y - hip_y + 2, K(30)), bc=(0, hip_y - 2, 0), mat=cloak)
    body.cube((K(44), sh_y - waist_y, K(34)), bc=(0, waist_y, 0), mat=cloak)
    body.cube((K(46), K(8), K(32)), tc=(0, sh_y + K(4), 0), mat=cloak)
    body.cube((K(42), K(6), K(30)), bc=(0, sh_y + K(4), 0), mat=cloak_dk)
    # hollow hole in the chest
    hole(body, (0, K(122), -K(17)), (K(12), K(12)), "north", rim_mat=cloak_dk, rim=K(1.5), depth=K(1.2))
    # ---- spike collar (white ring around the neck, spikes tilted outwards)
    collar_y = sh_y + K(8)
    n = 14
    for i in range(n):
        a = 2 * math.pi * i / n
        r = K(19)
        x, z = r * math.sin(a), -r * math.cos(a)
        hgt = K(18 if i % 2 == 0 else 12)
        deg = math.degrees(a)
        # tilt outward: rotate about the tangent; approximate with x/z rotations
        tilt = 28
        rx_ = tilt * math.cos(a)          # front spikes lean forward (+X rot = top forward)
        rz_ = tilt * math.sin(a)          # left spikes lean left (-Z rot raises +X side)
        body.cube((K(5), hgt, K(5)), bc=(x, collar_y - K(2), z), mat=white, rot=(rx_, 0, rz_),
                  piv=(x, collar_y - K(2), z))
    body.cube((K(40), K(5), K(40)), bc=(0, collar_y - K(3), 0), mat=white)
    # ---- arms: long black sleeves, white hands with long fingers
    for side, sgn in (("left", 1), ("right", -1)):
        ax = sgn * K(25)
        ub, lb = limb(m, "arm_" + side, "body", (ax, sh_y, 0), K(34), K(32), K(11), K(12), cloak)
        lb.cube((K(13), K(6), K(14)), tc=(ax, sh_y - K(60), 0), mat=cloak_dk)    # cuff
        hy = sh_y - K(66)
        lb.cube((K(8), K(8), K(9)), tc=(ax, hy, 0), mat=white)
        for j in range(3):
            fz = -K(3) + j * K(3)
            lb.cube((K(2), K(10), K(2)), tc=(ax + sgn * K(0.5), hy - K(7), fz), mat=white)
        lb.cube((K(2), K(7), K(2)), tc=(ax - sgn * K(3), hy - K(5), -K(4)), mat=white)   # thumb
    # ---- head: black hood with the white mask on the front
    head = m.bone("head", "body", (0, sh_y + K(6), 0))
    head.cube((K(36), K(42), K(34)), bc=(0, sh_y + K(4), K(2)), mat=cloak)
    mtop = H - 0.5
    face = head.cube((K(38), K(32), K(6)), tc=(0, mtop, -K(15)), mat=mask, dens=1.4)
    head.cube((K(35), K(6), K(30)), tc=(0, mtop + 0.5, K(1)), mat=mask, dens=1.0)    # brow cap
    # eye sockets
    eye_y = mtop - K(11)
    ex = K(9)
    ey_col = "#ffd23a" if variant != "evolving" else "#ff3a2a"
    for sx in (-1, 1):
        head.cube((K(10), K(9), K(1)), c=(sx * ex, eye_y, -K(18.2)), mat=Mat("#060408", style="flat"), dens=1.5)\
            .decal("north", d_ellipse(0.5, 0.5, 0.22, 0.22, ey_col, glow=True))
    # long pointed nose
    ny = eye_y - K(5)
    head.cube((K(10), K(10), K(10)), c=(0, ny, -K(22)), mat=white, dens=1.2)
    for sx in (-1, 1):
        head.cube((K(4), K(28), K(14)), tc=(sx * K(18), mtop - K(2), -K(9)), mat=mask, dens=1.0)   # cheek plates
    head.cube((K(7), K(7), K(12)), c=(0, ny - K(1), -K(32)), mat=white, dens=1.2, rot=(8, 0, 0), piv=(0, ny, -K(26)))
    head.cube((K(4.5), K(4.5), K(12)), c=(0, ny - K(3.5), -K(43)), mat=white, dens=1.2, rot=(16, 0, 0), piv=(0, ny - K(1), -K(38)))
    head.cube((K(2.5), K(2.5), K(9)), c=(0, ny - K(7), -K(53)), mat=white, dens=1.2, rot=(24, 0, 0), piv=(0, ny - K(3.5), -K(49)))
    # mouth / jaw
    jaw_y = mtop - K(30)
    jaw = m.bone("jaw", "head", (0, jaw_y + K(4), -K(8)))
    jw = jaw.cube((K(30), K(9), K(10)), tc=(0, jaw_y + K(3), -K(13.5)), mat=mask, dens=1.5)
    jw.decal("north", d_teeth(0.0, 0.35, n=8, gap="#120a10"))
    face.decal("north", d_teeth(0.86, 1.0, n=9, gap="#120a10"))
    if variant == "forest":
        # downturned jaw: a sagging lower lip + longer chin, sad drooping eye lines
        jaw.cube((K(18), K(6), K(8)), tc=(0, jaw_y - K(5), -K(12)), mat=mask, dens=1.5)
        face.decal("north", d_many(d_line(0.12, 0.38, 0.30, 0.48, "#2a2228"), d_line(0.88, 0.38, 0.70, 0.48, "#2a2228")))
    if variant == "evolving":
        # horns and red markings
        for sx in (-1, 1):
            hx = sx * K(12)
            head.cube((K(5), K(14), K(5)), bc=(hx, mtop - K(4), -K(8)), mat=white, rot=(-10, 0, sx * 30),
                      piv=(hx, mtop - K(4), -K(8)))
            head.cube((K(3.5), K(10), K(3.5)), bc=(hx + sx * K(6), mtop + K(7), -K(9)), mat=white,
                      rot=(-20, 0, sx * 55), piv=(hx + sx * K(6), mtop + K(7), -K(9)))
        face.decal("north", d_many(d_rect(0.12, 0.08, 0.2, 0.75, red), d_rect(0.8, 0.08, 0.88, 0.75, red),
                                   d_rect(0.42, 0.0, 0.58, 0.18, red)))
        m.bones["head"].cubes[2].decal("north", d_rect(0.05, 0.4, 0.95, 0.6, red))
    cero_marker(m, "jaw", (0, jaw_y + K(2), -K(20)))
    m.params.update(heavy=1.7, stride=12, arm_swing=8, walk_len=2.2, strike="double", cast="mouth",
                    bob=1.5, die_len=1.8, twist=0.5)
    return m


# The standard Gillian is rebuilt in mob_gillian.py (second generation); the two variants below still use
# this first-generation builder until they are converted.


@mob("forest_gillian")
def m_forest():
    return gillian("forest_gillian", 176, "#34323a", "forest")


@mob("evolving_gillian")
def m_evolving():
    return gillian("evolving_gillian", 200, "#141118", "evolving")


# ----------------------------------------------------------------------------- Hooleer (colossal blob)
@mob("hooleer")
def hooleer():
    from parts import d_spots, hole as _hole
    m = Model("hooleer", density=0.3, rig="blob")
    mass = m.mat("mass", "#151118", light="#2d2536", dark="#0d0a0f", edge="#050406", style="plain", noise=0.05)
    sheen = m.mat("sheen", "#1d1722", light="#3a2f47", dark="#120e15", edge="#070509", style="smooth")
    white = m.mat("white", "#ece9df", light="#fbfaf4", dark="#c7c2b4", edge="#8c857a", style="bone")
    body = m.bone("body", "root", (0, 0, 0))
    from parts import rounded
    for cb in rounded(body, (0, 0, 0), (124, 30, 116), mass, 14, top=False):
        cb.decal("sides", d_spots(10, "#2d2536", seed=1, size=(1, 3)))
    for cb in rounded(body, (0, 26, 0), (112, 40, 104), mass, 14):
        cb.decal("sides", d_spots(10, "#2d2536", seed=2, size=(1, 3)))
    # mouth across the lower front: dark maw, teeth along the upper lip
    mouth = body.cube((66, 14, 2), c=(0, 50, -52.6), mat=Mat("#0b070d", style="flat"), dens=1.5)
    mouth.decal("north", d_teeth(0.0, 0.5, n=12, gap="#0b070d"))
    jaw = m.bone("jaw", "body", (0, 46, -46))
    jaw.cube((70, 8, 12), tc=(0, 46, -50), mat=sheen, dens=1.2).decal("up", d_teeth(0.0, 0.4, n=12, gap="#151118"))
    # lobes bulging around the base (jiggle in idle/walk)
    lobes = [(52, 24, -30, 34, 36, 40), (-52, 22, -26, 32, 34, 38), (56, 20, 24, 30, 34, 42), (-54, 24, 28, 34, 38, 40),
             (0, 22, 56, 50, 36, 22), (30, 48, 44, 40, 30, 30)]
    for i, (x, y, z, sx, sy, sz) in enumerate(lobes):
        lb = m.bone("lobe_%d" % (i + 1), "body", (x * 0.6, y - sy / 2, z * 0.6))
        rounded(lb, (x, y - sy / 2, z), (sx, sy, sz), sheen if i % 2 else mass, min(sx, sz) * 0.22)
    top = m.bone("body_top", "body", (0, 66, 0))
    for cb in rounded(top, (0, 64, 2), (96, 34, 88), mass, 12):
        cb.decal("sides", d_spots(8, "#2d2536", seed=3, size=(1, 3)))
    rounded(top, (0, 96, 4), (72, 26, 66), mass, 10)
    rounded(top, (0, 120, 6), (40, 14, 38), sheen, 6)
    _hole(top, (-48, 84, 10), (14, 14), "east", rim_mat=sheen, rim=2.5, depth=2)
    # the huge eye
    eye = m.bone("eye", "body_top", (0, 82, -43))

    def eyeball(fc):
        fc.rect(0, 0, fc.w - 1, fc.h - 1, "#e8deb0")
        fc.ellipse(0.5, 0.5, 0.30, 0.42, "#e0661c", glow=True)
        fc.ellipse(0.5, 0.5, 0.22, 0.32, "#f2a331", glow=True)
        fc.frect(0.47, 0.12, 0.53, 0.88, "#120808", glow=True)
        for x in range(fc.w):
            for y in range(fc.h):
                dx = (x + 0.5) / fc.w - 0.5
                dy = (y + 0.5) / fc.h - 0.5
                if dx * dx / 0.25 + dy * dy / 0.25 > 0.95:
                    fc.px(x, y, "#a2946a")
        fc.frect(0.0, 0.0, 1.0, 0.08, "#7a6d4c")
    eye.cube((44, 30, 4), c=(0, 82, -45), mat=Mat("#e8deb0", style="flat"), dens=1.2).decal("north", eyeball)
    eye.cube((50, 5, 8), c=(0, 99, -44), mat=sheen)
    eye.cube((50, 4, 7), c=(0, 65.5, -44), mat=sheen)
    # small white mask perched above the eye
    mk = m.bone("mask", "body_top", (0, 108, -28))
    mm = mk.cube((26, 16, 6), c=(0, 112, -33), mat=MASK, dens=1.5)
    mm.decal("north", d_many(d_ellipse(0.3, 0.42, 0.11, 0.15, "#0b070d"), d_ellipse(0.7, 0.42, 0.11, 0.15, "#0b070d"),
                             d_ellipse(0.3, 0.44, 0.04, 0.05, EYE_YEL_, glow=True),
                             d_ellipse(0.7, 0.44, 0.04, 0.05, EYE_YEL_, glow=True),
                             d_teeth(0.72, 0.95, n=7, gap="#0b070d")))
    for sx in (-1, 1):
        mk.cube((4, 10, 4), bc=(sx * 11, 119, -32), mat=MASK, rot=(-15, 0, sx * 25), piv=(sx * 11, 119, -32))
    cero_marker(m, "jaw", (0, 52, -58))
    m.params.update(tail_amp=0)
    return m


# ----------------------------------------------------------------------------- Runuganga (sand giant)
@mob("runuganga")
def runuganga():
    from parts import d_spots, hole as _hole
    m = Model("runuganga", density=0.35, rig="ground_torso")
    sand = m.mat("sand", "#d6c9a3", light="#efe6c8", dark="#b19f78", edge="#7c6c4c", style="sand")
    body_m = m.mat("bodym", "#e4dcc5", light="#f6f1e2", dark="#bfb49a", edge="#867b62", style="sand")
    white = m.mat("white", "#ece9df", light="#fbfaf4", dark="#c7c2b4", edge="#8c857a", style="bone")
    base = m.bone("base", "root", (0, 0, 0))
    base.cube((96, 12, 92), bc=(0, 0, 0), mat=sand)
    base.cube((78, 10, 72), bc=(0, 11, 0), mat=sand)
    base.cube((58, 6, 52), bc=(0, 20, 0), mat=sand)
    for i in range(8):
        a = 2 * math.pi * i / 8 + 0.3
        base.cube((16, 5, 16), bc=(44 * math.sin(a), 8, 42 * math.cos(a)), mat=sand)
    body = m.bone("body", "root", (0, 24, 0))
    body.cube((42, 30, 30), bc=(0, 18, 0), mat=body_m)
    body.cube((64, 34, 38), bc=(0, 46, 0), mat=body_m)
    body.cube((74, 10, 36), bc=(0, 76, 0), mat=body_m)
    for sx in (-1, 1):
        body.cube((20, 14, 30), bc=(sx * 28, 66, 0), mat=body_m)
    _hole(body, (0, 60, -19), (14, 14), "north", rim_mat=sand, rim=2.5, depth=2)
    head = m.bone("head", "body", (0, 86, -2))
    head.cube((22, 8, 20), bc=(0, 82, 0), mat=body_m)
    head.cube((36, 30, 30), bc=(0, 88, -2), mat=body_m)
    fm = head.cube((38, 26, 4), c=(0, 104, -19), mat=MASK, dens=1.5)

    def flatmask(fc):
        fc.frect(0.16, 0.36, 0.40, 0.46, "#0b070d")
        fc.frect(0.60, 0.36, 0.84, 0.46, "#0b070d")
        fc.frect(0.24, 0.38, 0.30, 0.44, EYE_YEL_, glow=True)
        fc.frect(0.70, 0.38, 0.76, 0.44, EYE_YEL_, glow=True)
        fc.frect(0.1, 0.22, 0.9, 0.25, "#a39b8a")
        fc.frect(0.48, 0.0, 0.52, 0.2, "#a39b8a")
    fm.decal("north", flatmask)
    head.cube((40, 4, 8), c=(0, 117, -17), mat=MASK, dens=1.2)
    jaw = m.bone("jaw", "head", (0, 92, -12))
    jaw.cube((32, 8, 6), tc=(0, 92, -19), mat=MASK, dens=1.5).decal("north", d_teeth(0.0, 0.5, n=8, gap="#0b070d"))
    for side, sgn in (("left", 1), ("right", -1)):
        ax = sgn * 44
        ub, lb = limb(m, "arm_" + side, "body", (ax, 76, 0), 30, 30, 17, 17, body_m, lower_w=15, lower_d=15,
                      rot=(0, 0, -sgn * 8))
        hy = 76 - 60
        lb.cube((16, 8, 16), tc=(ax, hy + 1, 0), mat=body_m)
        for j in range(4):
            lb.cube((4, 12, 4), tc=(ax + sgn * 2, hy - 6, -6 + j * 4), mat=sand, rot=(-12, 0, 0))
    cero_marker(m, "jaw", (0, 94, -26))
    m.params.update(sink=48)
    return m


EYE_YEL_ = "#ffd23a"
