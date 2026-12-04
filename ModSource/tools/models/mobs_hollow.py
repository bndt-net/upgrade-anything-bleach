"""Tier 1 Hollows (first generation): Hexapodus, Acidwire, Shrieker."""
import math

from geo import Model, Mat
from parts import (d_grin, MASK, HOLE, TEETH, hole, limb, chain, claws, cero_marker, d_eyes, d_teeth, d_rect, d_many,
                   d_line, d_ellipse, d_scallop, d_jagged, d_spots, d_fill)
from registry import mob

EYE_YEL = "#ffd23a"
EYE_RED = "#ff3b2e"
DARK = "#0b070d"


def socket(bone, c, s, iris=EYE_YEL, face="north", glow=True):
    """Dark eye socket cube (slightly proud of the mask) with a glowing pupil."""
    hx = (0, 0, 0)
    cb = bone.cube(s, c=c, mat=Mat(DARK, style="flat"), dens=2.0)
    cb.decal(face, d_ellipse(0.5, 0.5, 0.25, 0.3, iris, glow=glow))
    return cb


# Fishbone D: rebuilt in mob_fishbone_d.py (second generation).


# ----------------------------------------------------------------------------- Hexapodus
@mob("hexapodus")
def hexapodus():
    m = Model("hexapodus", density=2.0, rig="hexapod")
    skin = m.mat("skin", "#4d3540", light="#6d4f5a", dark="#36242d", edge="#1f141a", style="plate")
    leg = m.mat("leg", "#5a4048", light="#7a5c63", dark="#3d2a31", edge="#22161b", style="plain")
    claw = m.mat("claw", "#d9d2bf", dark="#9f9682", edge="#5f574b", style="smooth")
    by = 11
    body = m.bone("body", "root", (0, by, 0))
    body.cube((12, 8, 11), bc=(0, by - 3, -3), mat=skin)                  # thorax
    body.cube((15, 10, 15), bc=(0, by - 2.5, 9), mat=skin)                # abdomen
    body.cube((11, 3, 12), bc=(0, by + 7.5, 9.5), mat=skin)               # abdomen hump
    body.cube((9, 2, 4), bc=(0, by + 7.5, 18.5), mat=skin)
    for i in range(3):
        body.cube((16, 1.2, 1), c=(0, by + 2 + i * 2.6, 16.6), mat=leg)   # carapace ridges at the back
    hole(body, (0, by + 10.5, 9.5), (4.5, 4.5), "up", rim_mat=leg, rim=0.6)
    # head + round mask
    head = m.bone("head", "body", (0, by + 1, -8))
    head.cube((8, 7, 5), bc=(0, by - 2.5, -9.5), mat=skin)
    mk = head.cube((11, 10, 3), c=(0, by + 2, -13.3), mat=MASK, dens=1.6)
    head.cube((9, 1, 3), c=(0, by + 7.5, -13.3), mat=MASK, dens=1.6)
    head.cube((1, 8, 3), c=(-6, by + 2, -13.3), mat=MASK, dens=1.6)
    head.cube((1, 8, 3), c=(6, by + 2, -13.3), mat=MASK, dens=1.6)
    for sx in (-1, 1):
        socket(head, (sx * 2.6, by + 3.8, -14.9), (3, 2.6, 0.4), iris=EYE_RED)
    mk.decal("north", d_many(d_line(0.5, 0.05, 0.5, 0.25, "#9c9484"), d_rect(0.45, 0.48, 0.55, 0.52, "#2b2028")))
    jaw = m.bone("jaw", "head", (0, by - 1, -12))
    jaw.cube((9, 3, 3.5), tc=(0, by - 0.6, -13.5), mat=MASK, dens=1.6).decal("north", d_teeth(0.0, 0.6, n=6, gap=DARK))
    cero_marker(m, "jaw", (0, by - 1, -16))
    # six spindly legs: femur out and up, tibia down to a claw tip
    for name, z in (("front", -5), ("mid", 1.5), ("back", 8)):
        for side, sgn in (("left", 1), ("right", -1)):
            px = sgn * 5.5
            py = by + 1
            ub = m.bone("leg_%s_%s" % (name, side), "body", (px, py, z))
            kx = sgn * 14
            ky = py + 4
            ln = math.hypot(kx - px, ky - py)
            ang = math.degrees(math.atan2(ky - py, abs(kx - px)))
            ub.cube((ln + 1, 1.8, 1.8), c=((px + kx) / 2, (py + ky) / 2, z), mat=leg, rot=(0, 0, -sgn * ang))
            lb = m.bone("leg_%s_%s_lower" % (name, side), "leg_%s_%s" % (name, side), (kx, ky, z))
            lb.cube((1.4, ky + 0.5, 1.4), tc=(kx + sgn * 1.0, ky + 0.5, z), mat=leg, rot=(0, 0, -sgn * 8),
                    piv=(kx, ky, z))
            lb.cube((1.0, 2.5, 1.0), tc=(kx + sgn * 2.0, 2.2, z), mat=claw)
    m.params.update(stride=18, walk_len=0.7, strike="pounce", cast="roar")
    return m


# ----------------------------------------------------------------------------- Acidwire
@mob("acidwire")
def acidwire():
    m = Model("acidwire", density=1.6, rig="naga")
    sc = m.mat("scale", "#5d5a33", light="#7e7a49", dark="#433f24", edge="#2a2716", style="scale")
    belly = m.mat("belly", "#8c8350", light="#aaa069", dark="#6d653c", style="plate")
    claw = m.mat("claw", "#d9d2bf", dark="#9f9682", edge="#5f574b", style="smooth")
    # coiled snake base on the root
    root = m.bones["root"]
    root.cube((12, 7, 13), bc=(0, 0, 1), mat=sc)
    root.cube((10, 4, 10), bc=(0, 7, 0), mat=sc)
    chain(m, "tail", "root", (0, 3.5, 6), 5.0, 6, (9, 6), (2.5, 2), sc, axis="+z", rot0=(0, 25, 0), curl=(0, 32, 0))
    m.bones["tail_6"].cube((1.2, 1.2, 3), c=(0, 3.5, 6 + 30 + 1), mat=claw)                     # tail spike
    # torso
    hip = 10
    body = m.bone("body", "root", (0, hip, 0))
    body.cube((9, 9, 8), bc=(0, hip, 0.5), mat=sc)
    body.cube((6, 8, 1), bc=(0, hip + 1, -3.8), mat=belly)
    body.cube((13, 11, 8), bc=(0, hip + 9, 0), mat=sc)
    body.cube((15, 3, 8), bc=(0, hip + 19, 0.3), mat=sc)
    hole(body, (0, hip + 14, -4.0), (3.4, 3.4), "north", rim_mat=Mat("#3b3920", style="plain"), rim=0.6)
    sh = hip + 21
    # head: horned skull mask
    head = m.bone("head", "body", (0, sh, -0.5))
    head.cube((4, 3, 4), bc=(0, sh - 0.5, 0), mat=sc)
    sk = head.cube((8, 7, 8), bc=(0, sh + 2, -1), mat=MASK, dens=1.8)
    head.cube((6, 3, 3), bc=(0, sh + 2.2, -6.3), mat=MASK, dens=1.8).decal("north", d_teeth(0.4, 1.0, n=5, gap=DARK))
    for sx in (-1, 1):
        socket(head, (sx * 2.0, sh + 6.2, -5.15), (2.4, 2.0, 0.4), iris="#c8ff3a")
        x = sx * 4.0
        head.cube((1.6, 4, 1.6), bc=(x, sh + 7.5, -1), mat=MASK, rot=(15, 0, sx * 35), piv=(x, sh + 7.5, -1))
        head.cube((1.1, 3.5, 1.1), bc=(x + sx * 2.3, sh + 10.6, -0.2), mat=MASK, rot=(45, 0, sx * 10),
                  piv=(x + sx * 2.3, sh + 10.6, -0.2))
    sk.decal("north", d_many(d_line(0.5, 0.0, 0.5, 0.35, "#a39b8a")))
    jaw = m.bone("jaw", "head", (0, sh + 2.5, -2))
    jaw.cube((5.6, 2, 5), tc=(0, sh + 2.4, -5.3), mat=MASK, dens=1.8).decal("north", d_teeth(0.0, 0.6, n=5, gap=DARK))
    cero_marker(m, "jaw", (0, sh + 2, -8))
    for side, sgn in (("left", 1), ("right", -1)):
        ax = sgn * 8.5
        ub, lb = limb(m, "arm_" + side, "body", (ax, sh - 1, 0), 7, 7, 3.4, 3.4, sc, lower_w=3, lower_d=3)
        lb.cube((3.4, 2, 3.4), tc=(ax, sh - 15, 0), mat=sc)
        claws(lb, (ax, sh - 16.5, -0.6), 3, 3.5, claw, spread=1.1, thick=0.7, forward=15)
    m.params.update(serpent_tail=True, arm_swing=14, walk_len=1.4, strike="bite", cast="spit", tail_amp=8,
                    fall="back")
    return m


# ----------------------------------------------------------------------------- Shrieker
@mob("shrieker")
def shrieker():
    m = Model("shrieker", density=2.0, rig="winged")
    skin = m.mat("skin", "#6b6c3a", light="#8b8b52", dark="#4d4e29", edge="#2f3018", style="plain")
    memb = m.mat("memb", "#3d3a26", light="#57533a", dark="#2a271a", edge="#18160e", style="membrane")
    hair = m.mat("hair", "#22201a", light="#3a3628", dark="#15130f", style="hair")
    claw = m.mat("claw", "#d9d2bf", dark="#9f9682", edge="#5f574b", style="smooth")
    hip = 6
    for side, sgn in (("left", 1), ("right", -1)):
        x = sgn * 4
        ub, lb = limb(m, "leg_" + side, "root", (x, hip + 1, 1), 3.5, 3.5, 3.4, 3.4, skin)
        lb.cube((3.4, 1.2, 4.5), bc=(x, 0, 0), mat=skin)
        claws(lb, (x, 0.8, -1.2), 3, 1.6, claw, spread=1.0, thick=0.6, down=False)
    body = m.bone("body", "root", (0, hip, 0))
    body.cube((13, 11, 12), bc=(0, hip, 0.5), mat=skin)
    body.cube((11, 3, 10), bc=(0, hip + 11, 1), mat=skin)
    body.cube((9, 2, 9), bc=(0, hip - 1, 0.5), mat=skin)
    hole(body, (0, hip + 6, -5.6), (3.2, 3.2), "north", rim_mat=Mat("#3f401f", style="plain"), rim=0.6)
    # big head with wide-grin mask, sits on the front of the body
    hy = hip + 11
    head = m.bone("head", "body", (0, hy, -2))
    mk = head.cube((14, 9, 9), bc=(0, hy - 1, -4), mat=MASK, dens=1.6)
    mk.decal("north", d_grin(0.72, 0.47, 0.25, 0.3, n=9))
    mk.decal(("east", "west"), d_teeth(0.62, 0.92, n=3, gap=DARK, both=True))
    head.cube((6, 2, 3), bc=(0, hy + 2.2, -9.6), mat=MASK, dens=1.6)                    # nose ridge
    for sx in (-1, 1):
        socket(head, (sx * 3.6, hy + 5.2, -8.7), (3.4, 2.0, 0.6), iris=EYE_YEL)
        head.cube((2, 2, 2), bc=(sx * 6.5, hy + 7.5, -5), mat=MASK, rot=(0, 0, sx * 30), piv=(sx * 6.5, hy + 7.5, -5))
    jaw = m.bone("jaw", "head", (0, hy + 0.5, -4))
    jaw.cube((12, 2.2, 8), tc=(0, hy + 0.8, -4.6), mat=MASK, dens=1.6).decal("north", d_teeth(0.0, 0.5, n=8, gap=DARK))
    tuft = chain(m, "tuft", "head", (0, hy + 8, -3), 2.5, 2, (3.5, 3), (2.5, 2), hair, axis="+y", rot0=(-15, 0, 0), curl=(-20, 0, 0))
    m.bones["tuft_2"].cube((1.5, 2, 1.5), bc=(0.8, hy + 12.5, -3.2), mat=hair, rot=(0, 0, -25), piv=(0.8, hy + 12.5, -3.2))
    cero_marker(m, "jaw", (0, hy, -10))
    # small clawed arms
    for side, sgn in (("left", 1), ("right", -1)):
        ax = sgn * 7.5
        ub, lb = limb(m, "arm_" + side, "body", (ax, hy - 1, -1), 3.5, 3.5, 2.6, 2.6, skin)
        claws(lb, (ax, hy - 8, -0.4), 3, 1.8, claw, spread=0.8, thick=0.5)
    # bat wings: arm strut + membrane plane with scalloped trailing edge; outer section is its own bone
    for side, sgn in (("left", 1), ("right", -1)):
        px, py, pz = sgn * 4.5, hy + 1, 4.5
        w = m.bone("wing_" + side, "body", (px, py, pz))
        L1 = 13
        x0 = px if sgn > 0 else px - L1
        w.cube((L1, 1.4, 1.4), o=(x0, py - 0.7, pz - 0.7), mat=skin)
        w.cube((L1, 11, 0), o=(x0, py - 11, pz), mat=memb, dens=1.5).decal(("north", "south"), d_scallop(2, 0.35))
        wo = m.bone("wing_%s_outer" % side, "wing_" + side, (px + sgn * L1, py, pz))
        L2 = 12
        x1 = px + sgn * L1
        xo = x1 if sgn > 0 else x1 - L2
        wo.cube((L2, 1.2, 1.2), o=(xo, py - 0.6, pz - 0.6), mat=skin, rot=(0, 0, -sgn * 18), piv=(x1, py, pz))
        wo.cube((L2, 10, 0), o=(xo, py - 9.5, pz), mat=memb, dens=1.5, rot=(0, 0, -sgn * 18), piv=(x1, py, pz)).decal(
            ("north", "south"), d_scallop(3, 0.45))
        wo.cube((0.8, 2.5, 0.8), bc=(x1 + sgn * (L2 - 0.6) * math.cos(math.radians(18)),
                                     py + (L2 - 0.6) * math.sin(math.radians(18)), pz), mat=claw)
    m.params.update(flier=True, stride=20, arm_swing=10, walk_len=0.9, strike="bite", cast="spit", tuft_amp=10)
    return m


# Grand Fisher: rebuilt in mob_grand_fisher.py (second generation).
