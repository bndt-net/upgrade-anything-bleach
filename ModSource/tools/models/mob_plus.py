"""The Plus (second generation): a wandering human soul, drawn pale and washed-out blue-grey like a ghost, in a
plain shirt and trousers, with the broken Chain of Fate rooted in the middle of the chest and a few links
hanging from it. An ordinary person in build, a little shorter than a player.
Hitbox 0.6 x 1.8 blocks (9.6 x 28.8 px). Bones: root, body, head, arm_*(_lower), leg_*(_lower), chain_1..3.
Animations: misc.idle, move.walk, misc.konso (1.5 s, matches HollowKind.KONSO_TICKS = 30).
"""
import math

from geo import Model
from registry import mob
from sculpt import blob, limb, spike, rseg, oseg, smat, lerp, vadd
from anims2 import track, put, clip, wave
from kit_hollow import humanoid2, biped_gait, ramp


@mob("plus")
def plus():
    m = Model("plus", density=3.0, tex_max=512, rig="plus")
    skin = smat(m, "skin", "#d9e8f0", light="#f3fbff", dark="#aac1cf", edge="#7891a6", style="soft", ao=0.1)
    shirt = smat(m, "shirt", "#b9ccda", light="#dce9f2", dark="#8ca4b8", edge="#5f7891", style="soft", noise=0.015)
    pants = smat(m, "pants", "#8fa3b9", light="#afc1d3", dark="#6c8098", edge="#4b5d75", style="soft", noise=0.015)
    hair = smat(m, "hair", "#7a8ea3", light="#9fb1c4", dark="#5a6d83", edge="#3d4c60", style="shag")
    shoe = smat(m, "shoe", "#66778b", light="#8394a8", dark="#4c5a6b", edge="#323c48", style="soft")
    metal = smat(m, "metal", "#8a949f", light="#cfd6dd", dark="#5c6570", edge="#363c43", style="ivory", ao=0.0)
    dark = m.mat("dark", "#3a4a5c", style="flat")

    P = humanoid2(m, shirt, H=28.0, wide=0.95, lower_leg=pants, foot=shoe, claw_mat=skin, hand_mat=skin, dens=1.0)
    s = P["s"]
    # the upper legs are trousers, the neck is skin
    for side in ("left", "right"):
        for c in m.bones["leg_" + side].cubes:
            c.mat = pants
        for c in m.bones["leg_%s_lower" % side].cubes:
            if c.mat is shirt:
                c.mat = pants
            elif c.mat is skin:            # toe tips -> shoe caps
                c.mat = shoe
    head = m.bones["head"]
    for c in head.cubes:
        c.mat = skin
    body = m.bones["body"]
    # shirt details: collar, a belt, untucked hem
    rseg(body, (-1.4, 25.6 * s, -1.0), (0, 24.9 * s, -1.75), 0.6, 0.5, shirt, k=1.0)
    rseg(body, (1.4, 25.6 * s, -1.0), (0, 24.9 * s, -1.75), 0.6, 0.5, shirt, k=1.0)
    blob(body, (0, 15.9 * s, 0.1), (3.35 * 0.95, 0.5, 2.05 * s), pants, layers=1, ring=2)
    for i in range(3):
        body.cube((0.3, 0.3, 0.2), c=(0, (23.5 - i * 2.2) * s, -1.95 * s - 0.1), mat=dark, dens=3.0)

    # head: face, hair
    hc, hr = P["head_c"], P["head_r"]
    blob(head, hc, (hr[0] * 0.95, hr[1], hr[2]), skin, layers=3, dens=1.3)
    face = head.cube((2.6 * s, 2.2 * s, 0.25), c=(0, hc[1] - 0.1 * s, -hr[2] - 0.0), mat=skin, dens=4.0)

    def eyes(fc):
        for cx in (0.28, 0.72):
            fc.ellipse(cx, 0.4, 0.09, 0.09, "#3e4f63")
        fc.frect(0.2, 0.24, 0.38, 0.27, "#8aa0b3")
        fc.frect(0.62, 0.24, 0.8, 0.27, "#8aa0b3")
        fc.frect(0.38, 0.8, 0.62, 0.83, "#8aa0b3")          # small sad mouth
    face.decal("north", eyes)
    blob(head, (0, hc[1] - 0.25 * s, -hr[2] + 0.1), (0.35, 0.5, 0.4), skin, layers=1, ring=2, dens=2.0)  # nose
    blob(head, (0, hc[1] + 0.6 * s, hc[2] + 0.35), (hr[0] * 1.06, hr[1] * 0.92, hr[2] * 1.02), hair, layers=3,
         ylim=(0.35, 1.0))
    blob(head, (0, hc[1] + 0.0 * s, hc[2] + 0.9), (hr[0] * 1.02, hr[1] * 0.85, hr[2] * 0.75), hair, layers=2, ring=2)
    for x in (-1.2, -0.3, 0.7):
        spike(head, (x * s, hc[1] + 1.9 * s, -hr[2] + 0.5), (x * 1.15 * s, hc[1] + 1.15 * s, -hr[2] - 0.15), 0.9, hair,
              n=1)
    for sx in (-1, 1):
        oseg(head, (sx * 1.95 * s, hc[1] + 1.2 * s, -0.3), (sx * 2.0 * s, hc[1] - 0.6 * s, 0.0), 0.5, 1.4, hair)

    # Chain of Fate: a socket plate in the chest and three broken links hanging from it
    cy = 21.6 * s
    z0 = -1.95 * s - 0.2
    blob(body, (0, cy, z0 + 0.1), (1.0, 1.0, 0.45), metal, layers=2, ring=2, dens=2.0)
    body.cube((0.8, 0.8, 0.3), c=(0, cy, z0 - 0.3), mat=dark, dens=3.0)
    par, p = "body", (0, cy - 0.4, z0 - 0.5)
    for i in range(3):
        b = m.bone("chain_%d" % (i + 1), par, p)
        L = 1.5
        ring_xz = (i % 2 == 0)
        # an open link: two side bars and two end bars, alternating plane
        for sx in (-1, 1):
            if ring_xz:
                b.cube((0.25, L, 0.25), c=(sx * 0.4, p[1] - L / 2, p[2]), mat=metal, dens=3.0)
            else:
                b.cube((0.25, L, 0.25), c=(0, p[1] - L / 2, p[2] + sx * 0.4), mat=metal, dens=3.0)
        if ring_xz:
            b.cube((1.05, 0.25, 0.25), c=(0, p[1] - 0.1, p[2]), mat=metal, dens=3.0)
            b.cube((1.05, 0.25, 0.25), c=(0, p[1] - L + 0.1, p[2]), mat=metal, dens=3.0)
        else:
            b.cube((0.25, 0.25, 1.05), c=(0, p[1] - 0.1, p[2]), mat=metal, dens=3.0)
            if i < 2:
                b.cube((0.25, 0.25, 1.05), c=(0, p[1] - L + 0.1, p[2]), mat=metal, dens=3.0)
        par, p = b.name, (0, p[1] - L + 0.25, p[2])
    m.params.update(anims=plus_anims, hs=s)
    return m


def plus_anims(m):
    chain = ["chain_1", "chain_2", "chain_3"]
    out = []
    L = 4.0

    def idle(t):
        d = {}
        b = wave(t, L)
        put(d, "body", rot=(1.5 + 1.0 * b, 0, 0), pos=(0, 0.1 * b, 0))
        put(d, "head", rot=(6 - 1.5 * b, 6 * wave(t, L * 2, 0.2), 3 * wave(t, L * 2, 0.4)))
        for side, sg in (("left", 1), ("right", -1)):
            put(d, "arm_" + side, rot=(1.5 * wave(t, L, 0.1 * sg), 0, -sg * (2 + 0.6 * b)))
            put(d, "arm_%s_lower" % side, rot=(-8, 0, 0))
        for i, c in enumerate(chain):
            put(d, c, rot=(4 * wave(t, L / 2, -0.15 * i), 0, 5 * wave(t, L, -0.2 * i)))
        return d
    out.append(clip(m, "misc.idle", L, True, idle, fps=10))

    Lw = 1.4

    def walk(t):
        d = {}
        biped_gait(d, t, Lw, leg=22, knee=30, arm=14, elbow=8)
        put(d, "body", rot=(4, 3 * wave(t, Lw), 0))
        put(d, "head", rot=(4, -2 * wave(t, Lw), 0))
        put(d, "root", pos=(0, -0.3 * abs(wave(t, Lw)) + 0.1, 0))
        for i, c in enumerate(chain):
            put(d, c, rot=(-6 + 8 * wave(t, Lw / 2, -0.2 * i), 0, 6 * wave(t, Lw, -0.25 * i)))
        return d
    out.append(clip(m, "move.walk", Lw, True, walk, fps=10))

    # konso: the soul lets go - looks up, arms drift loose and out, rises onto its toes and fades (shrinks) away
    Lk = 1.5

    def konso(t):
        d = {}
        a = ramp(t, 0.0, 0.6)
        f = ramp(t, 0.9, Lk)
        sc = 1.0 - 0.95 * f
        put(d, "root", pos=(0, 3.0 * ramp(t, 0.2, Lk), 0), scl=(sc, sc, sc))
        put(d, "head", rot=(-28 * a, 0, 0))
        put(d, "body", rot=(-6 * a, 0, 0))
        for side, sg in (("left", 1), ("right", -1)):
            put(d, "arm_" + side, rot=(-12 * a, 0, -sg * 28 * a))
            put(d, "arm_%s_lower" % side, rot=(-15 * a, 0, 0))
            put(d, "leg_" + side, rot=(6 * a, 0, -sg * 3 * a))
            put(d, "leg_%s_lower" % side, rot=(10 * a, 0, 0))
        for i, c in enumerate(chain):
            put(d, c, rot=(-15 * a - 5 * i * a, 0, 8 * math.sin(t * 6 + i)))
        return d
    out.append(clip(m, "misc.konso", Lk, False, konso, fps=20))
    return out
