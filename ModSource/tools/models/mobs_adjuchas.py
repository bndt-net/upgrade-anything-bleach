"""Tier 3 Adjuchas: Grimmjow (panther), Shawlong, Yylfordt (bull), Apacci (deer), Sung-Sun (snake)."""
import math

from geo import Model, Mat
from parts import (MASK, HOLE, TEETH, hole, limb, chain, claws, cero_marker, seg, polyline, humanoid, d_eyes,
                   d_teeth, d_rect, d_many, d_line, d_ellipse, d_fill, d_spots, d_jagged)
from registry import mob

DARK = "#0b070d"


def eye(bone, c, s, iris, face="north", glow=True, ir=(0.3, 0.35)):
    cb = bone.cube(s, c=c, mat=Mat(DARK, style="flat"), dens=2.0)
    cb.decal(face, d_ellipse(0.5, 0.5, ir[0], ir[1], iris, glow=glow))
    return cb


def armour(m, name="armour"):
    return m.mat(name, "#e9e6dd", light="#fbfaf5", dark="#c4bfb2", edge="#868073", style="plate", noise=0.03)


def quad_leg(m, name, parent, pivot, upper, lower, w, d, mat, hoof=None, hoof_mat=None, thigh=None, z_back=0.0):
    """Quadruped leg: upper + lower bones, optional thick thigh and hoof/paw."""
    x, y, z = pivot
    ub = m.bone(name, parent, pivot)
    if thigh:
        ub.cube(thigh, tc=(x, y + 1.0, z + z_back), mat=mat)
    ub.cube((w, upper + 0.4, d), tc=(x, y + 0.2, z), mat=mat)
    lb = m.bone(name + "_lower", name, (x, y - upper, z))
    lb.cube((w * 0.8, lower, d * 0.8), tc=(x, y - upper, z), mat=mat)
    if hoof:
        lb.cube(hoof, bc=(x, 0, z - hoof[2] * 0.15), mat=hoof_mat or mat)
    return ub, lb


# ----------------------------------------------------------------------------- Grimmjow (panther)
@mob("adjuchas_grimmjow")
def grimmjow():
    m = Model("adjuchas_grimmjow", density=2.0, rig="quadruped")
    arm = armour(m)
    hide = m.mat("hide", "#d7d4cc", light="#ecebe5", dark="#aeaa9f", edge="#6e6a61", style="plain")
    seam = m.mat("seam", "#5d6a78", style="plain")
    claw = m.mat("claw", "#2b2d33", light="#4a4d55", style="smooth")
    blue = "#9fe8ff"
    body = m.bone("body", "root", (0, 14, 0))
    body.cube((10, 9, 12), bc=(0, 10, -3.5), mat=arm)                  # chest
    body.cube((8.6, 7.6, 11), bc=(0, 11, 7.5), mat=hide)               # waist / haunches
    body.cube((9.4, 8.2, 5), bc=(0, 10.6, 12), mat=arm)                # hips
    body.cube((10.6, 1.2, 11), bc=(0, 19, -3.5), mat=arm)              # back plate
    body.cube((9.2, 1.0, 9), bc=(0, 18.6, 7.5), mat=arm)
    for i in range(5):
        z = -7 + i * 4.2
        body.cube((1.2, 1.6, 2.2), bc=(0, 19.6 if i < 3 else 19.2, z), mat=arm, rot=(-20, 0, 0),
                  piv=(0, 19.6, z))                                     # spine ridges
    for sx in (-1, 1):
        body.cube((1.4, 3, 1.6), bc=(sx * 5.0, 17.5, -6.5), mat=arm, rot=(-30, 0, sx * 25), piv=(sx * 5, 17.5, -6.5))
        body.cube((0.4, 5, 8), c=(sx * 4.35, 14.5, 7.5), mat=seam)       # flank stripe
    hole(body, (4.3, 14.6, 4.0), (3, 3), "west", rim_mat=arm, rim=0.5)
    hole(body, (-4.3, 14.6, 4.0), (3, 3), "east", rim_mat=arm, rim=0.5)
    # neck + head (panther skull mask, pale blue eyes)
    neck = m.bone("neck", "body", (0, 16, -9))
    neck.cube((6, 6, 6), c=(0, 16.5, -10.5), mat=hide)
    neck.cube((6.6, 1, 5.6), c=(0, 19.8, -10.5), mat=arm)
    head = m.bone("head", "neck", (0, 17.5, -13))
    hd = head.cube((7.4, 6.4, 7), c=(0, 18, -16.2), mat=MASK, dens=1.6)
    head.cube((5.2, 3.6, 5), c=(0, 17.2, -21.6), mat=MASK, dens=1.6).decal("north", d_rect(0.35, 0.1, 0.65, 0.3, "#2a2328"))
    head.cube((6, 1.2, 6), c=(0, 21.6, -16.6), mat=MASK, dens=1.6)
    hd.decal(("east", "west"), d_line(0.1, 0.75, 0.95, 0.55, "#5d6a78"))
    for sx in (-1, 1):
        eye(head, (sx * 2.1, 19.4, -19.8), (2.4, 1.4, 0.4), blue, ir=(0.35, 0.4))
        e = m.bone("ear_" + ("left" if sx > 0 else "right"), "head", (sx * 2.6, 21.2, -15.5))
        e.cube((1.6, 2.6, 1.4), bc=(sx * 2.6, 21.2, -15.5), mat=MASK, rot=(-15, 0, sx * 12), piv=(sx * 2.6, 21.2, -15.5))
    head.cube((5.4, 1.4, 5), tc=(0, 15.6, -21.4), mat=TEETH).decal(("north", "east", "west"), d_teeth(0, 1, n=5, gap=DARK))
    jaw = m.bone("jaw", "head", (0, 15.6, -14))
    jaw.cube((5, 1.8, 8), tc=(0, 15.4, -18.5), mat=MASK, dens=1.6).decal(("north", "east", "west"),
                                                                       d_teeth(0, 0.6, n=5, gap=DARK))
    cero_marker(m, "jaw", (0, 16, -23))
    # legs
    for side, sgn in (("left", 1), ("right", -1)):
        ub, lb = quad_leg(m, "leg_front_" + side, "body", (sgn * 3.6, 13, -6), 5.5, 6.5, 3, 3.4, arm,
                          hoof=(3.2, 1.4, 4.2), hoof_mat=hide)
        claws(lb, (sgn * 3.6, 1.0, -8.0), 3, 1.4, claw, spread=0.9, thick=0.5, down=False)
        ub.cube((3.6, 2.4, 4), tc=(sgn * 3.6, 13.5, -6), mat=arm)
        ub2, lb2 = quad_leg(m, "leg_back_" + side, "body", (sgn * 3.4, 14, 11), 6, 7, 3, 3.4, hide,
                            hoof=(3.2, 1.4, 4.2), thigh=(4, 7, 6), z_back=0.5)
        claws(lb2, (sgn * 3.4, 1.0, 9.0), 3, 1.4, claw, spread=0.9, thick=0.5, down=False)
    chain(m, "tail", "body", (0, 17, 14), 3.4, 6, (2, 2), (0.9, 0.9), hide, axis="+z", rot0=(-30, 0, 0),
          curl=(10, 0, 0), mats=[hide, hide, arm])
    m.params.update(stride=32, walk_len=0.7, strike="pounce", cast="roar", tail_amp=14)
    return m


# ----------------------------------------------------------------------------- Shawlong
@mob("adjuchas_shawlong")
def shawlong():
    m = Model("adjuchas_shawlong", density=1.5, rig="biped")
    arm = armour(m)
    joint = m.mat("joint", "#4a4550", light="#68626f", dark="#332f38", edge="#1e1b22", style="plain")
    claw = m.mat("claw", "#efece3", dark="#b9b2a2", edge="#77705f", style="smooth")
    r = humanoid(m, 51, {"hip": arm, "body": joint, "chest": arm, "head": MASK, "limb": joint, "neck": joint},
                 shoulder_w=10, hip_w=6, torso_d=4, head=(5, 6, 6), arm_w=2.2, leg_w=2.6, leg_frac=0.5,
                 arm_len=25, neck=2.0, hand=False, foot=False)
    sh, hip, hy = r["shoulder_y"], r["hip_y"], r["head_y"]
    body, head = m.bones["body"], m.bones["head"]
    # bone armour plates over joints
    body.cube((10.6, 6, 4.6), tc=(0, sh + 0.4, 0), mat=arm).decal("north", d_many(
        d_line(0.5, 0.1, 0.5, 0.9, "#9e978a"), d_line(0.2, 0.55, 0.8, 0.55, "#9e978a")))
    for i in range(3):
        body.cube((6.4 - i * 0.6, 0.9, 4.4), c=(0, hip + 4.5 + i * 1.6, 0), mat=arm)     # rib bands on waist
    hole(body, (0, sh - 4, -2.4), (2.6, 2.6), "north", rim_mat=joint, rim=0.5)
    for side, sgn in (("left", 1), ("right", -1)):
        ax = sgn * r["ax"]
        ab = m.bones["arm_" + side]
        ab.cube((3.6, 3.2, 3.8), tc=(ax + sgn * 0.3, sh + 0.6, 0), mat=arm)              # pauldron
        polyline(ab, [(ax + sgn * 1.2, sh + 1.6, 0), (ax + sgn * 2.4, sh + 4.6, 0.6)], [1.0], arm)
        lb = m.bones["arm_%s_lower" % side]
        lb.cube((2.6, 6, 2.6), tc=(ax, sh - 0.6 - 12.5, 0), mat=arm)                     # bracer
        ey = sh - 0.6 - 25
        lb.cube((2.2, 1.6, 2.4), tc=(ax, ey + 0.4, 0), mat=joint)
        for j, (fx, fz) in enumerate(((-0.7, -0.8), (0.0, -1.0), (0.7, -0.8), (sgn * 1.1, 0.6))):
            polyline(lb, [(ax + fx, ey - 1.0, fz), (ax + fx * 1.3, ey - 5.5, fz - 1.4), (ax + fx * 1.4, ey - 9.5, fz - 3.2)],
                     [0.7, 0.5], claw)
        lg = m.bones["leg_" + side]
        lx = sgn * r["lx"]
        lg.cube((3.2, 4, 3.4), tc=(lx, hip + 0.2, 0), mat=arm)
        ll = m.bones["leg_%s_lower" % side]
        ll.cube((3.0, 3, 3.4), tc=(lx, hip / 2 + 0.4, -0.2), mat=arm)                     # knee guard
        ll.cube((2.4, 6, 2.8), bc=(lx, 3, 0), mat=arm)                                    # greave
        ll.cube((2.4, 1.2, 5.0), bc=(lx, 0, -1.2), mat=arm)
        claws(ll, (lx, 0.6, -3.7), 3, 1.6, claw, spread=0.8, thick=0.5, down=False)
    # long tapering mask: skull + forward cone + crest
    mk = r["head"]
    mk.decal("north", d_many(d_rect(0.15, 0.30, 0.38, 0.40, DARK), d_rect(0.62, 0.30, 0.85, 0.40, DARK),
                             d_rect(0.22, 0.32, 0.30, 0.38, "#ffe14a", glow=True),
                             d_rect(0.70, 0.32, 0.78, 0.38, "#ffe14a", glow=True)))
    top = hy + 6
    polyline(head, [(0, top - 2.5, -3.0), (0, top - 3.5, -7.5), (0, top - 4.8, -11.0), (0, top - 6.2, -13.5)],
             [4.0, 2.8, 1.6], MASK, dens=1.6, overlap=1.0)
    head.cube((1.2, 2.5, 6), bc=(0, top - 0.2, 0.6), mat=MASK, rot=(-12, 0, 0))
    for sx in (-1, 1):
        polyline(head, [(sx * 2.0, top - 0.5, 1.5), (sx * 3.2, top + 2.0, 4.0), (sx * 3.6, top + 3.0, 7.0)],
                 [1.2, 0.8], MASK)
    jaw = m.bone("jaw", "head", (0, hy + 1.8, -2.0))
    jaw.cube((4, 1.6, 7), tc=(0, hy + 1.8, -5.5), mat=MASK, dens=1.6).decal(("north", "east", "west"),
                                                                           d_teeth(0, 0.6, n=5, gap=DARK))
    cero_marker(m, "jaw", (0, hy + 2.5, -12))
    m.params.update(stride=26, arm_swing=14, walk_len=1.3, strike="claw", cast="mouth")
    return m


# ----------------------------------------------------------------------------- Yylfordt (bull)
@mob("adjuchas_yylfordt")
def yylfordt():
    m = Model("adjuchas_yylfordt", density=1.5, rig="quadruped")
    arm = armour(m)
    hide = m.mat("hide", "#d9d5cb", light="#eeece6", dark="#b1ab9e", edge="#716b60", style="plain")
    hoofm = m.mat("hoof", "#3a3740", light="#5a5662", style="smooth")
    tuft = m.mat("tuft", "#3c3a44", style="fur")
    body = m.bone("body", "root", (0, 18, 0))
    body.cube((17, 15, 15), bc=(0, 12, -5), mat=arm)                   # forequarters
    body.cube((13, 6, 11), bc=(0, 26.5, -6), mat=arm)                  # shoulder hump
    body.cube((14, 12, 14), bc=(0, 13, 8.5), mat=hide)                 # hindquarters
    body.cube((14.6, 1.4, 13), bc=(0, 25, 8.5), mat=arm)
    for i, z in enumerate((-9, -5, -1)):
        body.cube((14, 1, 2), bc=(0, 32, z), mat=arm)                  # hump ridges
    hole(body, (7.0, 19, 9), (3.6, 3.6), "west", rim_mat=arm, rim=0.6)
    hole(body, (-7.0, 19, 9), (3.6, 3.6), "east", rim_mat=arm, rim=0.6)
    neck = m.bone("neck", "body", (0, 21, -12))
    neck.cube((9, 9, 5), c=(0, 19.5, -13.5), mat=hide)
    head = m.bone("head", "neck", (0, 20, -15))
    hd = head.cube((10, 10, 8), c=(0, 18, -19), mat=MASK, dens=1.4)
    head.cube((8, 6, 5), c=(0, 15.5, -24.5), mat=MASK, dens=1.4).decal("north", d_many(
        d_ellipse(0.3, 0.55, 0.1, 0.12, "#1d1318"), d_ellipse(0.7, 0.55, 0.1, 0.12, "#1d1318")))
    hd.decal("north", d_line(0.5, 0.0, 0.5, 0.5, "#a39b8a"))
    for sx in (-1, 1):
        eye(head, (sx * 3.0, 20.5, -23.1), (2.4, 1.6, 0.4), "#ff5a3a")
        # long horns: out sideways, then sweeping forward and up
        polyline(head, [(sx * 4.5, 21.5, -18.5), (sx * 9.5, 22.5, -18.0), (sx * 13.0, 24.5, -20.5),
                        (sx * 14.0, 27.5, -24.5), (sx * 13.0, 30.0, -27.0)], [2.6, 2.0, 1.5, 1.0], MASK, dens=1.4,
                 tip_mat=Mat("#bdb6a5", style="smooth"))
        e = m.bone("ear_" + ("left" if sx > 0 else "right"), "head", (sx * 5, 20.5, -16.5))
        e.cube((2.5, 1, 1.6), c=(sx * 6.2, 20.5, -16.5), mat=hide)
    jaw = m.bone("jaw", "head", (0, 14.5, -18))
    jaw.cube((7, 2, 7), tc=(0, 14.2, -23), mat=MASK, dens=1.4).decal("north", d_teeth(0, 0.6, n=5, gap=DARK))
    cero_marker(m, "jaw", (0, 15, -28))
    for side, sgn in (("left", 1), ("right", -1)):
        ub, lb = quad_leg(m, "leg_front_" + side, "body", (sgn * 5.8, 14, -7), 7, 7, 5, 5.5, arm,
                          hoof=(5, 2.2, 5.5), hoof_mat=hoofm, thigh=(6, 6, 7))
        ub2, lb2 = quad_leg(m, "leg_back_" + side, "body", (sgn * 5.0, 15, 11), 8, 7, 4.6, 5, hide,
                            hoof=(4.8, 2.2, 5.2), hoof_mat=hoofm, thigh=(5.8, 8, 7.5), z_back=0.6)
    chain(m, "tail", "body", (0, 23, 15.5), 4, 3, (1.4, 1.4), (1.0, 1.0), hide, axis="+z", rot0=(-60, 0, 0),
          curl=(-10, 0, 0))
    m.bones["tail_3"].cube((2.4, 2.4, 3.5), c=(0, 23, 15.5 + 12.5), mat=tuft)
    m.params.update(stride=24, walk_len=1.0, strike="horn", cast="roar", tail_amp=8)
    return m


# ----------------------------------------------------------------------------- Apacci (deer)
@mob("adjuchas_apacci")
def apacci():
    m = Model("adjuchas_apacci", density=2.0, rig="quadruped")
    hide = m.mat("hide", "#ece9e1", light="#fbfaf6", dark="#c9c4b7", edge="#8a8477", style="plain")
    arm = armour(m)
    hoofm = m.mat("hoof", "#3a3740", light="#5a5662", style="smooth")
    ant = m.mat("antler", "#efe9da", light="#fffaf0", dark="#c2b9a5", edge="#857c6a", style="bone")
    by = 17
    body = m.bone("body", "root", (0, by, 0))
    body.cube((7.6, 7.6, 10), bc=(0, by - 2.5, -3), mat=hide)
    body.cube((7.0, 7.0, 9), bc=(0, by - 2.0, 6.5), mat=hide)
    body.cube((8.0, 1.0, 16), bc=(0, by + 5.0, 1.5), mat=arm)
    body.cube((5, 2.6, 4), bc=(0, by - 3.6, -5), mat=hide)              # chest
    hole(body, (3.6, by + 1.5, 4.5), (2.4, 2.4), "west", rim_mat=arm, rim=0.4)
    hole(body, (-3.6, by + 1.5, 4.5), (2.4, 2.4), "east", rim_mat=arm, rim=0.4)
    neck = m.bone("neck", "body", (0, by + 2.5, -7), rot=(28, 0, 0))
    neck.cube((3.6, 10, 3.8), bc=(0, by + 1, -7.5), mat=hide)
    neck.cube((3.8, 2, 4.2), bc=(0, by + 3, -7.6), mat=arm)
    hy = by + 11
    head = m.bone("head", "neck", (0, hy, -7.5), rot=(-28, 0, 0))
    hk = head.cube((4.6, 4.4, 5.5), c=(0, hy + 1.6, -8.8), mat=MASK, dens=1.8)
    head.cube((3.2, 2.8, 4.2), c=(0, hy + 0.9, -13.2), mat=MASK, dens=1.8).decal("north", d_rect(0.3, 0.6, 0.7, 0.8, "#2a2026"))
    for sx in (-1, 1):
        eye(head, (sx * 2.35, hy + 2.3, -10.4), (0.4, 1.4, 2.0), "#ff6fa8", face="west" if sx > 0 else "east")
        e = m.bone("ear_" + ("left" if sx > 0 else "right"), "head", (sx * 2.2, hy + 3.4, -7.5))
        e.cube((3, 1.2, 0.8), c=(sx * 3.4, hy + 3.8, -7.5), mat=hide, rot=(0, 0, -sx * 25))
        # antlers: main beam up and back, with three forward tines
        p = [(sx * 1.5, hy + 3.6, -8), (sx * 2.8, hy + 7.0, -7.4), (sx * 4.0, hy + 10.5, -6.0), (sx * 4.6, hy + 13.5, -3.8),
             (sx * 4.4, hy + 15.5, -1.5)]
        polyline(head, p, [1.1, 0.9, 0.8, 0.6], ant, dens=1.5)
        for k, (i, L) in enumerate(((1, 3.4), (2, 3.0), (3, 2.4))):
            a = p[i]
            polyline(head, [a, (a[0] + sx * 0.6, a[1] + L * 0.7, a[2] - L * 0.9)], [0.6], ant, dens=1.5)
    jaw = m.bone("jaw", "head", (0, hy - 0.4, -9.5))
    jaw.cube((2.6, 1.0, 3.8), tc=(0, hy - 0.4, -13.0), mat=MASK, dens=1.8)
    cero_marker(m, "head", (0, hy + 12, -6))
    for side, sgn in (("left", 1), ("right", -1)):
        quad_leg(m, "leg_front_" + side, "body", (sgn * 2.6, by - 1, -5), 7.5, 7.8, 2.2, 2.4, hide,
                 hoof=(2.0, 1.6, 2.4), hoof_mat=hoofm, thigh=(3.0, 4, 3.4))
        quad_leg(m, "leg_back_" + side, "body", (sgn * 2.5, by - 0.5, 8), 8, 8.3, 2.2, 2.6, hide,
                 hoof=(2.0, 1.6, 2.4), hoof_mat=hoofm, thigh=(3.4, 6.5, 5), z_back=0.4)
    chain(m, "tail", "body", (0, by + 3.5, 11), 1.8, 2, (2.0, 1.2), (1.5, 1.0), hide, axis="+z", rot0=(25, 0, 0),
          curl=(-20, 0, 0))
    m.params.update(stride=30, walk_len=0.8, strike="kick", cast="antlers", rear_lift=4)
    return m


# ----------------------------------------------------------------------------- Sung-Sun (snake)
@mob("adjuchas_sung_sun")
def sung_sun():
    m = Model("adjuchas_sung_sun", density=2.0, rig="serpent")
    sk = m.mat("skin", "#efecef", light="#fdfcfd", dark="#cbc5cf", edge="#8d8594", style="scale", noise=0.03)
    belly = m.mat("belly", "#e2d9cf", style="plate")
    pink = "#e886b4"
    pink_dk = "#b85688"

    def diamonds(fc):
        step = max(4, fc.w // 2)
        for x0 in range(-step, fc.w + step, step):
            cx = x0 + step // 2
            for y in range(fc.h):
                for x in range(fc.w):
                    if abs(x - cx) + abs(y - fc.h / 2) * (step / max(1.0, fc.h)) < step * 0.32:
                        fc.px(x, y, pink if (abs(x - cx) + abs(y - fc.h / 2)) > 1 else pink_dk)
    n = 9
    chain(m, "seg", "root", (0, 2.8, 0), 4.4, n, (7.0, 5.4), (1.6, 1.4), sk, axis="+z", rot0=(0, 25, 0), curl=(0, 33, 0),
          overlap=0.6)
    for i in range(n):
        m.bones["seg_%d" % (i + 1)].cubes[0].decal("up", diamonds).decal(("east", "west"), d_spots(2, pink, seed=i))
    m.bones["seg_%d" % n].cube((0.9, 0.9, 2.5), c=(0, 2.8, 4.4 * n + 1), mat=sk)
    # raised neck rising from the front of the coil, head held level
    neck = m.bone("neck", "root", (0, 2, -1), rot=(-6, 0, 0))
    neck.cube((6.2, 8, 5.4), bc=(0, 0.5, -1.5), mat=sk).decal("sides", d_spots(3, pink, seed=31, size=(1, 2)))
    neck.cube((5.4, 8, 4.8), bc=(0, 8, -2.4), mat=sk).decal(("east", "west", "south"), diamonds)
    nk = neck.cube((4.8, 6.5, 4.2), bc=(0, 15.5, -3.2), mat=sk)
    for i, y in enumerate((1.5, 15.5)):
        neck.cube((3.6, 5, 0.6), bc=(0, y, -4.2 + (0.2 if i == 0 else -0.6 * 2)), mat=belly)
    nk.decal("south", diamonds)
    hole(neck, (0, 11, -4.8), (2.6, 2.6), "north", rim_mat=sk, rim=0.5)
    hy = 22
    head = m.bone("head", "neck", (0, hy, -3), rot=(6, 0, 0))
    hd = head.cube((7.6, 4.4, 8.5), c=(0, hy + 0.6, -7.0), mat=MASK, dens=1.8)
    hd.decal("up", d_many(d_line(0.5, 0.1, 0.5, 0.9, pink), d_line(0.25, 0.5, 0.25, 0.95, pink),
                          d_line(0.75, 0.5, 0.75, 0.95, pink)))
    head.cube((5.4, 3.0, 3.4), c=(0, hy + 0.2, -12.6), mat=MASK, dens=1.8)
    head.cube((6.6, 1.4, 7.5), c=(0, hy + 3.3, -7.0), mat=MASK, dens=1.8)          # brow plate
    for sx in (-1, 1):
        eye(head, (sx * 3.85, hy + 1.6, -9.5), (0.4, 1.6, 2.4), "#ff4f9a", face="west" if sx > 0 else "east")
        head.cube((0.7, 2.6, 0.7), tc=(sx * 1.7, hy - 1.0, -13.6), mat=TEETH)        # fangs
    jaw = m.bone("jaw", "head", (0, hy - 1.0, -3.5))
    jaw.cube((6.6, 1.6, 9.5), tc=(0, hy - 1.1, -8.9), mat=MASK, dens=1.8).decal("north", d_teeth(0, 0.7, n=4, gap=DARK))
    cero_marker(m, "jaw", (0, hy, -13))
    m.params.update(tail_amp=0)
    return m
