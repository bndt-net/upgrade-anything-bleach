"""Tier 4 Vasto Lorde bosses: Harribel, Baraggan, Ulquiorra, White and the Horned Hollow.

All are human-sized (about 2.2-2.6 blocks), built on parts.humanoid and then detailed by hand.
They use a higher texel density (2.5-3 texels per pixel) so masks and fingers read clearly.
"""
import math

from geo import Model, Mat
from parts import (MASK, HOLE, TEETH, hole, limb, chain, claws, cero_marker, seg, polyline, humanoid, hand, fur_band,
                   d_eyes, d_teeth, d_rect, d_many, d_line, d_ellipse, d_fill, d_spots, d_jagged, d_scallop,
                   d_vstripes)
from registry import mob

DARK = "#0b070d"


def lines(*segs, col="#a8a294"):
    return d_many(*[d_line(a, b, c, d, col) for a, b, c, d in segs])


def mask_eyes(fc, y, lx, rx, w, h, sclera=DARK, iris="#ffd23a", glow=True, slant=0.0):
    for cx, sl in ((lx, slant), (rx, -slant)):
        fc.ellipse(cx, y, w, h, sclera)
        fc.ellipse(cx, y + 0.01, w * 0.38, h * 0.55, iris, glow=glow)


def wing(m, side, sgn, root, strut, memb, claw, L1=11, L2=12, H1=11, H2=14, bind=(0, -12, -18), outer_rz=-22):
    """Two-part bat wing on the back: inner arm + membrane, outer hand with finger struts + scalloped membrane."""
    px, py, pz = root
    w = m.bone("wing_" + side, "body", root, rot=(bind[0], bind[1] * sgn, bind[2] * sgn))
    x0 = px if sgn > 0 else px - L1
    w.cube((L1, 1.3, 1.3), o=(x0, py - 0.65, pz - 0.65), mat=strut)
    w.cube((L1, H1, 0), o=(x0, py - H1, pz), mat=memb, dens=1.2).decal(("north", "south"), d_scallop(2, 0.25))
    jx = px + sgn * L1
    wo = m.bone("wing_%s_outer" % side, "wing_" + side, (jx, py, pz), rot=(0, 0, outer_rz * sgn))
    xo = jx if sgn > 0 else jx - L2
    wo.cube((L2, 1.1, 1.1), o=(xo, py - 0.55, pz - 0.55), mat=strut)
    wo.cube((L2, H2, 0), o=(xo, py - H2, pz), mat=memb, dens=1.2).decal(("north", "south"), d_scallop(3, 0.35))
    for k, (dx, dy) in enumerate(((0.35, 0.95), (0.62, 0.9), (0.9, 0.75))):
        seg(wo, (jx + sgn * 0.3, py, pz), (jx + sgn * L2 * dx, py - H2 * dy, pz), 0.6, 0.6, strut)
    wo.cube((0.8, 2.2, 0.8), bc=(jx + sgn * 0.2, py + 0.3, pz), mat=claw, rot=(0, 0, -sgn * 20))   # thumb claw
    wo.cube((0.7, 1.8, 0.7), bc=(jx + sgn * L2, py - 0.2, pz), mat=claw, rot=(0, 0, -sgn * 40))
    return w, wo


# ============================================================================= Horned Hollow (final boss)
@mob("vasto_horned")
def vasto_horned():
    m = Model("vasto_horned", density=3.0, rig="biped")
    white = m.mat("white", "#efede6", light="#fdfcf8", dark="#cfcabd", edge="#8f897c", style="smooth", noise=0.025)
    shade = m.mat("shade", "#dcd8cd", light="#f2efe7", dark="#b9b3a5", edge="#7c766a", style="smooth")
    fur = m.mat("fur", "#b3241b", light="#d9432f", dark="#7f1711", edge="#4c0c09", style="fur")
    hair = m.mat("hair", "#e7792b", light="#ffa152", dark="#b85618", edge="#7a3609", style="hair")
    claw = m.mat("claw", "#1b1719", light="#3d3639", style="smooth")
    hornm = m.mat("horn", "#ebe7dc", light="#fbf9f3", dark="#c6bfb0", edge="#857e70", style="bone")
    horn_tip = m.mat("horn_tip", "#3a3236", light="#5a5055", style="smooth")
    r = humanoid(m, 37, {"hip": shade, "body": white, "chest": white, "head": MASK, "limb": white, "neck": white},
                 shoulder_w=8.8, hip_w=5.6, waist_w=4.6, torso_d=3.9, head=(5.8, 6.2, 5.8), arm_w=2.3, leg_w=2.5,
                 leg_frac=0.48, neck=1.4, hand=False, foot_mat=white)
    sh, hip, hy = r["shoulder_y"], r["hip_y"], r["head_y"]
    body, head = m.bones["body"], m.bones["head"]
    td = r["torso_d"]
    # chest / abs musculature lines
    body.cubes[2].decal("north", lines((0.5, 0.15, 0.5, 0.95), (0.15, 0.62, 0.85, 0.62), (0.2, 0.95, 0.8, 0.95),
                                       col="#c9c3b5"))
    body.cubes[1].decal("north", lines((0.5, 0.0, 0.5, 1.0), (0.2, 0.5, 0.8, 0.5), col="#c9c3b5"))
    hole(body, (0, sh - 5.0, -td / 2), (3.2, 3.2), "north", rim_mat=shade, rim=0.45)
    # red fur ruff around the neck (front, back, shoulders)
    fur_band(body, (0, sh + 0.3, -td / 2 - 0.4), (6.4, 2.2, 1.6), fur, seed=1)
    fur_band(body, (0, sh + 0.6, td / 2 + 0.4), (7.0, 2.8, 1.8), fur, seed=2)
    for sx in (-1, 1):
        fur_band(body, (sx * 3.5, sh + 0.6, 0), (2.4, 2.4, 5.0), fur, seed=3 + sx)
    # arms: red fur at the wrists, clawed hands
    for side, sgn in (("left", 1), ("right", -1)):
        ax = sgn * r["ax"]
        ey = sh - 0.6 - r["arm_len"]
        lb = m.bones["arm_%s_lower" % side]
        fur_band(lb, (ax, ey + 1.9, 0), (2.9, 2.3, 2.9), fur, seed=10 + sgn)
        hand(lb, ax, ey + 0.4, 0, sgn, white, claw, w=1.9, finger=1.8, claw=0.8)
        ab = m.bones["arm_" + side]
        ab.cube((2.6, 2.4, 2.8), tc=(ax, sh + 0.3, 0), mat=white)          # deltoid
        ll = m.bones["leg_%s_lower" % side]
        lx = sgn * r["lx"]
        fur_band(ll, (lx, 2.6, 0), (3.2, 2.4, 3.2), fur, seed=20 + sgn)
        claws(ll, (lx, 0.7, -2.6), 3, 1.2, claw, spread=0.75, thick=0.45, down=False)
    # mask: black sclera, yellow eyes, black stripes, teeth
    hc = r["head"]

    def face(fc):
        for x in (0.27, 0.73):
            fc.frect(x - 0.03, 0.0, x + 0.03, 0.72, "#231c22")
        mask_eyes(fc, 0.47, 0.27, 0.73, 0.11, 0.07, sclera="#050304")
        fc.frect(0.47, 0.55, 0.53, 0.66, "#a39b8a")
    hc.decal("north", face)
    hc.decal(("east", "west"), d_many(d_rect(0.15, 0.0, 0.3, 0.55, "#141015")))
    jaw = m.bone("jaw", "head", (0, hy + 1.6, -1.6))
    jw = jaw.cube((5.0, 1.8, 2.0), tc=(0, hy + 1.8, -2.0), mat=MASK, dens=1.2)
    jw.decal("north", d_many(d_fill("#efe9dc"), *[d_line(x, 0.0, x, 1.0, "#3a3036") for x in (0.15, 0.3, 0.45, 0.6, 0.75, 0.9)]))
    hc.decal("north", d_many(*[d_line(x, 0.78, x, 1.0, "#3a3036") for x in (0.15, 0.3, 0.45, 0.6, 0.75, 0.9)],
                             d_line(0.08, 0.78, 0.92, 0.78, "#3a3036")))
    # horns: out from the temples, curving forward
    for sx in (-1, 1):
        pts = [(sx * 2.5, hy + 4.4, -0.4), (sx * 4.6, hy + 5.3, -0.1), (sx * 6.1, hy + 6.1, -1.8),
               (sx * 6.4, hy + 6.4, -4.4), (sx * 5.7, hy + 6.1, -7.0), (sx * 4.4, hy + 5.4, -9.0)]
        polyline(head, pts, [1.7, 1.45, 1.2, 0.95, 0.65], hornm, dens=1.0, tip_mat=horn_tip)
    # long orange hair: cap, back mane chain to the waist, side locks
    head.cube((5.9, 1.6, 4.4), bc=(0, hy + 5.4, 0.9), mat=hair)
    head.cube((5.9, 4.0, 1.4), tc=(0, hy + 6.6, 3.2), mat=hair)
    chain(m, "hair_back", "head", (0, hy + 3.0, 3.3), 3.6, 4, (6.0, 1.6), (3.6, 1.0), hair, axis="-y",
          rot0=(-8, 0, 0), curl=(-3, 0, 0))
    m.bones["hair_back_4"].cubes[0].decal("sides", d_jagged(0.5, seed=7))
    for side, sx in (("left", 1), ("right", -1)):
        chain(m, "hair_" + side, "head", (sx * 2.9, hy + 4.6, 1.4), 3.2, 2, (1.3, 2.0), (1.0, 1.4), hair, axis="-y",
              rot0=(-6, 0, sx * -6))
    cero_marker(m, "head", (0, hy + 5.6, -9.8))
    m.params.update(boss=True, stride=32, arm_swing=20, walk_len=1.0, strike="claw", cast="horns", hair_amp=6,
                    strike_len=0.75)
    return m


# Ulquiorra: rebuilt in mob_vasto_ulquiorra.py (second generation).


# ============================================================================= White (black armour, blade arm)
@mob("vasto_white")
def vasto_white():
    m = Model("vasto_white", density=3.0, rig="biped")
    arm = m.mat("arm", "#24232b", light="#3d3c48", dark="#17161c", edge="#08080b", style="plate")
    under = m.mat("under", "#141318", light="#26242c", dark="#0c0b0f", edge="#050407", style="plain")
    bonew = m.mat("bonew", "#ece8dd", light="#fdfcf7", dark="#c6c0b1", edge="#857e70", style="bone")
    blade = m.mat("blade", "#e4e3e0", light="#ffffff", dark="#a9a7a2", edge="#5f5d58", style="smooth", noise=0.015)
    red = "#c3161d"
    r = humanoid(m, 35, {"hip": arm, "body": under, "chest": arm, "head": MASK, "limb": under, "neck": under},
                 shoulder_w=8.8, hip_w=5.8, waist_w=4.6, torso_d=3.9, head=(5.2, 5.8, 5.4), arm_w=2.3, leg_w=2.6,
                 leg_frac=0.47, neck=1.0, hand=False, foot_mat=arm)
    sh, hip, hy = r["shoulder_y"], r["hip_y"], r["head_y"]
    body, head = m.bones["body"], m.bones["head"]
    td = r["torso_d"]
    body.cube((7.6, 4.6, 4.5), tc=(0, sh - 0.6, -0.1), mat=arm).decal("north", lines((0.5, 0.0, 0.5, 1.0), col="#4b4a58"))
    for i in range(3):
        body.cube((5.0 - i * 0.3, 1.0, 4.3), c=(0, hip + 3.4 + i * 1.5, 0), mat=arm)          # ab plates
    hole(body, (0, sh - 3.6, -2.25), (2.8, 2.8), "north", rim_mat=under, rim=0.4)
    for side, sgn in (("left", 1), ("right", -1)):
        ax = sgn * r["ax"]
        ab = m.bones["arm_" + side]
        ab.cube((3.4, 3.0, 3.6), tc=(ax + sgn * 0.3, sh + 0.5, 0), mat=arm)                     # pauldron
        polyline(ab, [(ax + sgn * 1.0, sh + 1.4, 0.4), (ax + sgn * 2.6, sh + 3.8, 1.4)], [1.0], bonew)
        lb = m.bones["arm_%s_lower" % side]
        ey = sh - 0.6 - r["arm_len"]
        lb.cube((2.6, 4.2, 2.7), tc=(ax, ey + 6.5, 0), mat=arm)                                  # vambrace
        hand(lb, ax, ey + 0.4, 0, sgn, under, bonew, w=1.9, finger=1.7, claw=0.8)
        lx = sgn * r["lx"]
        m.bones["leg_" + side].cube((3.1, 4.5, 3.2), tc=(lx, hip - 0.4, -0.1), mat=arm)          # thigh plate
        ll = m.bones["leg_%s_lower" % side]
        ll.cube((3.0, 2.4, 3.2), tc=(lx, hip / 2 + 0.3, -0.25), mat=arm)                         # knee
        ll.cube((2.6, 5.0, 2.9), bc=(lx, 1.2, -0.1), mat=arm)                                    # greave
        claws(ll, (lx, 0.7, -2.6), 3, 1.3, bonew, spread=0.8, thick=0.5, down=False)
    # blade growing from the right forearm
    ax = -r["ax"]
    elbow = sh - 0.6 - r["arm_len"] * 0.5
    bl = m.bone("blade", "arm_right_lower", (ax, elbow, 0))
    bl.cube((0.7, 4, 2.8), tc=(ax - 1.35, elbow - 1.0, 0), mat=arm)
    bl.cube((0.5, 17, 2.4), tc=(ax - 1.5, elbow - 2.0, -0.3), mat=blade, dens=1.0).decal(
        ("east", "west"), d_many(d_rect(0.0, 0.0, 0.18, 1.0, "#ffffff"), d_rect(0.85, 0.0, 1.0, 1.0, "#7d7b76")))
    bl.cube((0.4, 2.4, 1.4), tc=(ax - 1.5, elbow - 18.8, -0.8), mat=blade)
    # mask: white with short horns, red stripes on the left, black sclera / yellow eyes, teeth
    hc = r["head"]

    def face(fc):
        fc.frect(0.62, 0.0, 0.70, 0.75, red)
        fc.frect(0.76, 0.05, 0.84, 0.70, red)
        mask_eyes(fc, 0.47, 0.29, 0.71, 0.13, 0.08, iris="#ffd23a")
        fc.frect(0.12, 0.8, 0.88, 0.84, "#3a3036")
        for x in (0.2, 0.32, 0.44, 0.56, 0.68, 0.8):
            fc.frect(x - 0.01, 0.8, x + 0.01, 1.0, "#3a3036")
    hc.decal("north", face)
    hc.decal("west", d_rect(0.05, 0.0, 0.2, 0.7, red))
    for sx in (-1, 1):
        polyline(head, [(sx * 1.8, hy + 5.2, -1.8), (sx * 2.6, hy + 7.4, -2.6), (sx * 2.7, hy + 9.0, -4.6),
                        (sx * 2.3, hy + 9.6, -6.4)], [1.4, 1.0, 0.6], MASK)
    jaw = m.bone("jaw", "head", (0, hy + 1.4, -1.8))
    jaw.cube((4.6, 1.4, 1.6), tc=(0, hy + 1.6, -2.3), mat=MASK).decal(
        "north", d_many(*[d_line(x, 0.0, x, 1.0, "#3a3036") for x in (0.2, 0.4, 0.6, 0.8)]))
    cero_marker(m, "arm_right_lower", (ax, sh - 0.6 - r["arm_len"] - 1.5, -1.5))
    m.params.update(boss=True, stride=32, arm_swing=18, walk_len=1.0, strike="blade", cast="palm", strike_len=1.0)
    return m


# ============================================================================= Harribel (shark)
@mob("vasto_harribel")
def vasto_harribel():
    m = Model("vasto_harribel", density=3.0, rig="biped")
    skin = m.mat("skin", "#a86b47", light="#c58660", dark="#83512f", edge="#55321b", style="smooth", noise=0.02)
    arm = m.mat("arm", "#eee9dc", light="#fdfbf4", dark="#cbc4b2", edge="#8b8371", style="plate", noise=0.025)
    hair = m.mat("hair", "#e8cd68", light="#fbe79a", dark="#bf9c3d", edge="#7f6420", style="hair")
    blade = m.mat("blade", "#eceae2", light="#ffffff", dark="#b5b1a4", edge="#6d6a60", style="bone", noise=0.02)
    claw = m.mat("claw", "#2b2427", style="smooth")
    r = humanoid(m, 35, {"hip": arm, "body": skin, "chest": skin, "head": skin, "limb": skin, "neck": skin},
                 shoulder_w=7.6, hip_w=6.0, waist_w=4.0, torso_d=3.4, head=(4.8, 5.4, 5.0), arm_w=1.9, leg_w=2.4,
                 leg_frac=0.5, neck=1.1, hand=False, foot_mat=arm, lower_leg_mat=arm)
    sh, hip, hy = r["shoulder_y"], r["hip_y"], r["head_y"]
    body, head = m.bones["body"], m.bones["head"]
    td = r["torso_d"]
    # bone armour: bust plate, collar, hip skirt plates, thigh plates
    body.cube((6.4, 3.8, 1.4), tc=(0, sh - 1.2, -td / 2 + 0.2), mat=arm, dens=1.2).decal("north", lines(
        (0.5, 0.0, 0.5, 1.0), col="#b5ad99"))
    body.cube((7.0, 1.2, 3.8), tc=(0, sh + 0.3, 0), mat=arm)
    hole(body, (0, hip + 6.2, -td * 0.425), (1.9, 1.9), "north", rim_mat=skin, rim=0.3)
    for i, (x, z, w, d) in enumerate(((0, -2.0, 4.6, 0.7), (0, 2.0, 5.0, 0.7), (3.2, 0, 0.7, 3.4), (-3.2, 0, 0.7, 3.4))):
        body.cube((w, 5.0, d), tc=(x, hip + 1.2, z), mat=arm).decal("sides", d_jagged(0.3, seed=i, period=1))
    for side, sgn in (("left", 1), ("right", -1)):
        lx = sgn * r["lx"]
        m.bones["leg_" + side].cube((2.8, 5.5, 2.8), tc=(lx, hip - 1.0, 0), mat=arm)
        claws(m.bones["leg_%s_lower" % side], (lx, 0.7, -2.4), 3, 1.0, claw, spread=0.7, thick=0.4, down=False)
    # left arm: shark-fin pauldron, bracer, hand
    ax = r["ax"]
    ey = sh - 0.6 - r["arm_len"]
    al = m.bones["arm_left"]
    al.cube((2.8, 2.6, 3.0), tc=(ax + 0.2, sh + 0.4, 0), mat=arm)
    fin = [(ax + 0.6, sh + 1.6, 1.0), (ax + 0.9, sh + 5.5, 2.8), (ax + 1.1, sh + 8.2, 5.2)]
    seg(al, (ax + 0.5, sh + 1.0, -0.6), (ax + 0.5, sh + 5.6, 1.6), 0.7, 3.6, arm)
    seg(al, (ax + 0.6, sh + 4.6, 1.2), (ax + 0.7, sh + 8.0, 4.4), 0.6, 2.2, arm)
    seg(al, (ax + 0.7, sh + 7.2, 3.6), (ax + 0.8, sh + 8.8, 6.0), 0.5, 1.2, arm)
    lb = m.bones["arm_left_lower"]
    lb.cube((2.2, 4.0, 2.3), tc=(ax, ey + 5.0, 0), mat=arm)
    hand(lb, ax, ey + 0.4, 0, 1, skin, claw, w=1.6, finger=1.5, claw=0.5)
    # right arm: the broad blade (Tiburon: hollow centre)
    rb = m.bones["arm_right"]
    rb.cube((2.6, 2.4, 2.8), tc=(-ax - 0.2, sh + 0.3, 0), mat=arm)
    elbow = sh - 0.6 - r["arm_len"] * 0.5
    bl = m.bone("blade", "arm_right_lower", (-ax, elbow, 0))
    bl.cube((2.3, 4.2, 2.4), tc=(-ax, elbow + 0.2, 0), mat=arm)

    def tiburon(fc):
        # hollow centre slot + darker cutting edge
        for y in range(fc.h):
            for x in range(fc.w):
                if 0.32 * (fc.w - 1) <= x <= 0.68 * (fc.w - 1) and 0.18 * (fc.h - 1) <= y <= 0.78 * (fc.h - 1):
                    fc.clear(x, y)
        fc.frect(0.0, 0.0, 0.1, 1.0, "#8e8a7d")
    bl.cube((0.7, 15, 5.0), tc=(-ax - 0.2, elbow - 1.5, -0.8), mat=blade, dens=1.2).decal(("east", "west"), tiburon)
    bl.cube((0.7, 2.4, 3.0), tc=(-ax - 0.2, elbow - 16.4, -1.6), mat=blade)
    # face: green eyes, lower-face shark mask, blonde spiky hair
    hc = r["head"]

    def face(fc):
        fc.ellipse(0.3, 0.42, 0.1, 0.05, "#f4f1ea")
        fc.ellipse(0.7, 0.42, 0.1, 0.05, "#f4f1ea")
        fc.ellipse(0.3, 0.42, 0.05, 0.05, "#3fbf6a", glow=True)
        fc.ellipse(0.7, 0.42, 0.05, 0.05, "#3fbf6a", glow=True)
        fc.frect(0.18, 0.34, 0.42, 0.35, "#6b3f24")
        fc.frect(0.58, 0.34, 0.82, 0.35, "#6b3f24")
    hc.decal("north", face)
    jaw = m.bone("jaw", "head", (0, hy + 2.6, -1.6))
    jm = jaw.cube((5.2, 2.4, 1.4), tc=(0, hy + 2.5, -2.0), mat=MASK, dens=1.2)
    jm.decal("north", d_teeth(0.45, 0.70, n=7, gap="#1a1014", both=True))
    jaw.cube((0.6, 2.4, 4.0), tc=(2.6, hy + 2.5, -0.4), mat=MASK)
    jaw.cube((0.6, 2.4, 4.0), tc=(-2.6, hy + 2.5, -0.4), mat=MASK)
    head.cube((5.2, 1.6, 5.4), bc=(0, hy + 5.0, 0.1), mat=hair)
    head.cube((5.2, 3.6, 1.2), tc=(0, hy + 6.0, 2.7), mat=hair)
    for i, x in enumerate((-1.8, -0.4, 1.0, 2.0)):
        polyline(head, [(x, hy + 5.8, -2.0), (x * 1.15, hy + 5.0, -3.0), (x * 1.25, hy + 3.6, -3.1)], [1.2, 0.7], hair)
    for sx in (-1, 1):
        polyline(head, [(sx * 2.4, hy + 6.0, 0.0), (sx * 3.4, hy + 6.6, 1.2), (sx * 3.8, hy + 4.8, 2.0)], [1.3, 0.8], hair)
    chain(m, "hair_back", "head", (0, hy + 2.8, 2.7), 2.6, 2, (4.6, 1.2), (3.0, 0.9), hair, axis="-y", rot0=(-10, 0, 0))
    m.bones["hair_back_2"].cubes[0].decal("sides", d_jagged(0.6, seed=5))
    cero_marker(m, "blade", (-ax - 0.2, elbow - 17, -1.6))
    m.params.update(boss=True, stride=28, arm_swing=16, walk_len=1.1, strike="blade", cast="raise", hair_amp=5,
                    strike_len=1.0)
    return m


# ============================================================================= Baraggan (skeleton king)
@mob("vasto_baraggan")
def vasto_baraggan():
    m = Model("vasto_baraggan", density=2.5, rig="biped")
    bone_ = m.mat("bone", "#e3dbc7", light="#f8f2e2", dark="#bdb29a", edge="#7d735f", style="bone", noise=0.03)
    void = m.mat("void", "#1b1520", light="#2a2131", dark="#110d14", edge="#08060a", style="plain")
    cloak = m.mat("cloak", "#2c1f38", light="#43305a", dark="#1d1426", edge="#0e0913", style="cloth")
    furm = m.mat("fur", "#d8d1c6", light="#f4efe7", dark="#aea597", edge="#6f685d", style="fur")
    gold = m.mat("gold", "#d4a12a", light="#f7d76c", dark="#9a6c12", edge="#5c3e06", style="smooth", noise=0.02)
    r = humanoid(m, 42, {"hip": bone_, "body": bone_, "chest": void, "head": MASK, "limb": bone_, "neck": bone_},
                 shoulder_w=9.4, hip_w=6.2, waist_w=1.8, torso_d=3.8, head=(5.6, 6.2, 5.8), arm_w=1.6, leg_w=1.8,
                 leg_frac=0.46, neck=1.2, hand=False, foot=False)
    sh, hip, hy = r["shoulder_y"], r["hip_y"], r["head_y"]
    body, head = m.bones["body"], m.bones["head"]
    td = r["torso_d"]
    th = sh - hip
    # ribcage: dark void with bone ribs and sternum, the hole glowing faintly inside
    cy0 = sh - th * 0.55
    for i in range(4):
        y = sh - 1.6 - i * 1.5
        w = 7.4 - i * 0.5
        body.cube((w, 0.7, 0.6), c=(0, y, -td / 2 - 0.25), mat=bone_)
        for sx in (-1, 1):
            body.cube((0.6, 0.7, td * 0.9), c=(sx * (w / 2 - 0.1), y, 0), mat=bone_)
        body.cube((w, 0.7, 0.6), c=(0, y, td / 2 + 0.25), mat=bone_)
    body.cube((1.0, th * 0.55, 0.8), tc=(0, sh - 0.4, -td / 2 - 0.4), mat=bone_)               # sternum
    body.cube((1.2, th, 1.2), bc=(0, hip, td / 2 - 0.4), mat=bone_)                             # spine
    hole(body, (0, sh - 4.0, -td / 2 + 0.6), (2.6, 2.6), "north")
    for i in range(3):
        body.cube((1.0, 0.8, 1.0), c=(0, hip + 2 + i * 1.4, td / 2 - 0.2), mat=bone_)
    # gold chains: diagonal across the chest and a belt
    for i in range(7):
        t0, t1 = i / 7.0, (i + 0.8) / 7.0
        p0 = (3.6 - 7.2 * t0, sh - 0.6 - (th * 0.7) * t0, -td / 2 - 0.75)
        p1 = (3.6 - 7.2 * t1, sh - 0.6 - (th * 0.7) * t1, -td / 2 - 0.75)
        seg(body, p0, p1, 0.6 if i % 2 else 0.9, 0.9 if i % 2 else 0.5, gold)
    body.cube((6.6, 0.9, 4.6), c=(0, hip + 1.2, 0), mat=gold).decal("sides", d_many(
        *[d_line(x, 0.0, x, 1.0, "#9a6c12") for x in (0.1, 0.25, 0.4, 0.55, 0.7, 0.85)]))
    # fur collar and cloak
    furc = body.cube((10.6, 3.0, 2.6), c=(0, sh + 0.8, td / 2 + 0.6), mat=furm)
    furc.decal("sides", d_jagged(0.4, seed=1))
    for sx in (-1, 1):
        body.cube((3.2, 2.6, 5.4), c=(sx * 4.4, sh + 0.6, 0.2), mat=furm).decal("sides", d_jagged(0.45, seed=2 + sx))
        body.cube((1.5, th * 0.95, 1.2), tc=(sx * 4.2, sh, -td / 2 - 0.3), mat=furm)              # front trim
    chain(m, "cloak", "body", (0, sh + 0.4, td / 2 + 1.1), 9.6, 3, (11.0, 0.8), (13.5, 0.8), cloak, axis="-y",
          rot0=(-6, 0, 0), curl=(-2, 0, 0))
    m.bones["cloak_3"].cube((14.2, 1.8, 1.4), c=(0, sh + 0.4 - 28.2, td / 2 + 1.1), mat=furm).decal(
        "sides", d_jagged(0.5, seed=9))
    # bony limbs with joint knobs, skeletal hands and feet
    for side, sgn in (("left", 1), ("right", -1)):
        ax = sgn * r["ax"]
        ab, lb = m.bones["arm_" + side], m.bones["arm_%s_lower" % side]
        ab.cube((2.6, 2.2, 2.6), tc=(ax, sh + 0.4, 0), mat=bone_)
        el = sh - 0.6 - r["arm_len"] * 0.5
        lb.cube((2.0, 1.4, 2.0), c=(ax, el, 0), mat=bone_)
        ey = sh - 0.6 - r["arm_len"]
        lb.cube((1.0, r["arm_len"] * 0.5, 0.8), tc=(ax, el, 0.7), mat=bone_)                     # second forearm bone
        lb.cube((2.4, 1.4, 2.4), c=(ax, ey + 0.8, 0), mat=gold)                                    # gold bracelet
        hand(lb, ax, ey + 0.2, 0, sgn, bone_, None, w=1.7, finger=2.2, fw=0.4)
        lx = sgn * r["lx"]
        ll = m.bones["leg_%s_lower" % side]
        ll.cube((2.2, 1.6, 2.2), c=(lx, hip / 2, 0), mat=bone_)
        ll.cube((0.8, hip / 2 - 1, 0.7), tc=(lx + sgn * 0.6, hip / 2, 0.5), mat=bone_)
        ll.cube((2.0, 1.0, 3.4), bc=(lx, 0, -0.9), mat=bone_)
        claws(ll, (lx, 0.5, -2.6), 3, 1.2, bone_, spread=0.6, thick=0.4, down=False)
    # skull, jaw, crown
    hc = r["head"]

    def face(fc):
        fc.ellipse(0.29, 0.42, 0.14, 0.12, DARK)
        fc.ellipse(0.71, 0.42, 0.14, 0.12, DARK)
        fc.ellipse(0.29, 0.43, 0.04, 0.04, "#c45cff", glow=True)
        fc.ellipse(0.71, 0.43, 0.04, 0.04, "#c45cff", glow=True)
        for dy in range(3):
            fc.frect(0.46 + dy * 0.02, 0.58 + dy * 0.04, 0.54 - dy * 0.02, 0.6 + dy * 0.04, DARK)
        fc.frect(0.15, 0.82, 0.85, 1.0, "#2a2025")
        for x in (0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8):
            fc.frect(x - 0.035, 0.82, x + 0.035, 0.97, "#efe8d6")
        fc.fline(0.1, 0.2, 0.25, 0.28, "#9c927e")
    hc.decal("north", face)
    hc.decal(("east", "west"), d_ellipse(0.55, 0.42, 0.14, 0.12, "#3a2f36"))
    jaw = m.bone("jaw", "head", (0, hy + 1.2, -0.6))
    jaw.cube((4.6, 1.6, 4.6), tc=(0, hy + 1.2, -0.7), mat=MASK).decal("north", d_teeth(0.0, 0.5, n=7, gap="#2a2025"))
    ct = hy + 6.2
    head.cube((6.2, 1.4, 6.4), bc=(0, ct - 0.6, 0), mat=gold).decal("sides", d_many(
        d_ellipse(0.5, 0.5, 0.06, 0.3, "#c0182a"), d_ellipse(0.2, 0.5, 0.04, 0.25, "#2b6fd1"),
        d_ellipse(0.8, 0.5, 0.04, 0.25, "#2b6fd1")))
    for i in range(10):
        a = 2 * math.pi * i / 10
        x, z = 2.8 * math.sin(a), -2.9 * math.cos(a)
        hgt = 2.6 if i % 2 == 0 else 1.6
        head.cube((0.8, hgt, 0.8), bc=(x, ct + 0.7, z), mat=gold, rot=(10 * math.cos(a), 0, 10 * math.sin(a)))
    cero_marker(m, "arm_right_lower", (-r["ax"], sh - 0.6 - r["arm_len"] - 2.5, -0.5))
    m.params.update(boss=True, stride=22, arm_swing=12, walk_len=1.4, strike="claw", cast="palm", heavy=1.1,
                    cloak_amp=4, strike_len=0.85)
    return m
