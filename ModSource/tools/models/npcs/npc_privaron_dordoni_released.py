"""Dordoni, Resurreccion Giralda: the same head with longer horns; the jacket closes into a fitted white suit,
the shoulders carry layered armour with three horn-like vents each, the shins sit in huge armoured boots (toe cap,
knee guard, vent ports up the back), and from each boot a whirlwind spirals up and out, ending in a bird head with
a hooked beak - the two cyclone birds. The cyclones are bones of their own (cyclone_left / _right, cyclone head
bones) that sway and twist on every clip."""
import math

from humanoid import (npc, NpcModel, Mat, paint_uniform, spike, arrancar_uniform, box, d_rows, d_hollow_ring,
                      spiral, overlay)
from npc_privaron_dordoni import dordoni_head, flared_collar

WIND = Mat("#dfeef2", light="#ffffff", dark="#a8c4cc", edge="#6c8c96", style="smooth")
WIND2 = Mat("#c4dde4", light="#eaf6f8", dark="#8eaeb8", edge="#56767e", style="smooth")


def cyclone(m, side, sg):
    """A whirlwind rising from the outside of the boot, leaning out, and a beaked bird head at its top."""
    name = "cyclone_" + side
    m.bone(name, side + "_leg", (sg * 3.2, 3.0, 0.8), rot=(-6, 0, sg * 10))
    lean = (sg * 5.8, 1.6)
    spiral(m[name], (sg * 3.6, 2.6, 0.8), 17.0, 1.2, 4.4, 2.6, 20, (3.6, 1.5, 1.4), WIND, phase=sg * 0.8, lean=lean)
    spiral(m[name], (sg * 3.6, 3.2, 0.8), 16.0, 0.8, 3.4, 2.6, 16, (2.4, 1.1, 1.0), WIND2,
           phase=sg * 0.8 + math.pi, lean=lean)
    m[name].cube((2.0, 16.0, 2.0), bc=(sg * 3.6 + lean[0] * 0.5, 2.6, 0.8 + lean[1] * 0.5), mat=WIND2,
                 rot=(0, 0, sg * 16), piv=(sg * 3.6, 2.6, 0.8))                            # the funnel's core
    hx, hy, hz = sg * 3.6 + lean[0], 21.6, 0.8 + lean[1]
    hb = m.bone(name + "_head", name, (hx, hy - 1.0, hz))
    hb.cube((4.0, 3.4, 4.2), c=(hx, hy, hz), mat=WIND)                                  # skull
    hb.cube((3.0, 2.2, 1.4), c=(hx, hy + 1.8, hz + 1.4), mat=WIND2)                     # crest
    spike(hb, (hx, hy + 2.4, hz + 2.0), 3.0, 1.0, 62, 0, WIND2, tip=(1.6, 0.6, WIND))   # crest plume
    beak = Mat("#d8b04a", light="#f4d27a", dark="#a8801c", edge="#6a4c0a", style="smooth")
    hb.cube((2.0, 1.6, 3.2), o=(hx - 1.0, hy - 0.4, hz - 5.2), mat=beak)                # upper beak
    hb.cube((1.4, 1.6, 1.2), o=(hx - 0.7, hy - 1.6, hz - 6.0), mat=beak)                # hooked tip
    hb.cube((1.6, 0.6, 2.6), o=(hx - 0.8, hy - 1.2, hz - 4.6), mat=beak)                # lower beak
    for e in (-1, 1):
        hb.cube((0.3, 1.0, 1.0), c=(hx + e * 2.05, hy + 0.5, hz - 1.0), mat=Mat("#1a1a22", style="smooth"))
    return name


@npc("privaron_dordoni_released")
def build():
    m = NpcModel("privaron_dordoni_released", scale=(0.94, 1.0, 0.94)).build_rig()
    sk = m.skin
    white = Mat("#ecebe8", light="#fbfbfa", dark="#c8c8ca", edge="#92949a", style="cloth")
    trim = Mat("#202026", light="#3a3a44", dark="#141418", edge="#08080a", style="cloth")
    skin, hair, bone = dordoni_head(m, horn=1.6)
    paint_uniform(sk, white, trim, skin)
    arrancar_uniform(m, white, trim, front="closed", collar=2.2, skirt=0)
    flared_collar(m, white, trim, h=5.8, flare=32)
    armor = Mat("#f2f0ea", light="#ffffff", dark="#cdc8bc", edge="#8e887a", style="bone")
    seam = "#8e887a"
    body = m["body"]
    # chest plate with a black diamond, banded abdomen
    box(body, (-4.2, 19.6, -3.4), (4.2, 23.6, -2.8), armor).decal("north", d_rows(seam, [-1]))
    box(body, (-0.9, 20.6, -3.6), (0.9, 22.6, -3.3), trim)
    for y in (17.8, 16.2):
        box(body, (-3.8, y, -3.2), (3.8, y + 1.3, -2.8), armor)
    for side, sg in (("right", -1), ("left", 1)):
        arm = m[side + "_arm"]
        ax = sg * 6.0
        # layered pauldron: cap, two lames, three horn vents raking back
        box(arm, (ax - 2.9, 22.0, -2.9), (ax + 2.9, 25.0, 2.9), armor).decal("sides", d_rows(seam, [-1]))
        box(arm, (ax - 3.1, 20.4, -3.0), (ax + 3.1, 22.2, 3.0), armor).decal("sides", d_rows(seam, [-1]))
        box(arm, (ax - 2.8, 19.0, -2.8), (ax + 2.8, 20.6, 2.8), armor)
        for k, (dz, ln) in enumerate(((-1.6, 3.0), (0.0, 3.8), (1.6, 3.0))):
            sp = spike(arm, (ax + sg * 1.2, 24.6, dz), ln, 1.0, 34, sg * 30, armor, tip=(1.6, 0.6, armor))
            sp[0].decal("up", d_hollow_ring())
        # bracers
        box(arm, (ax - 2.6, 13.0, -2.6), (ax + 2.6, 16.6, 2.6), armor).decal("sides", d_rows(seam, [0, -1]))
        leg = m[side + "_leg"]
        lx = sg * 2.0
        # armoured boot: shin shell, knee guard, toe cap, vent ports up the back
        box(leg, (lx - 2.7, 0.0, -3.0), (lx + 2.7, 7.6, 2.9), armor).decal("sides", d_rows(seam, [2, -1]))
        box(leg, (lx - 2.5, 0.0, -4.8), (lx + 2.5, 2.4, -2.9), armor)
        box(leg, (lx - 1.8, 0.0, -5.6), (lx + 1.8, 1.4, -4.7), armor)
        box(leg, (lx - 1.9, 6.6, -3.6), (lx + 1.9, 9.6, -2.7), armor)
        box(leg, (lx - 2.9, 7.4, -3.1), (lx + 2.9, 8.4, 3.0), armor)                  # boot rim
        for y in (2.2, 4.4):
            box(leg, (lx - 0.8, y, 2.8), (lx + 0.8, y + 1.4, 3.6), armor).decal("south", d_hollow_ring())
        cyclone(m, side, sg)

    def twist(name, t, L):
        k = 1.0 if name in ("misc.release", "misc.roar", "attack.special", "attack.special2", "attack.cast") else 0.5
        d = {}
        for side, sg in (("left", 1), ("right", -1)):
            ph = 0.0 if sg > 0 else 0.5
            s = math.sin(2 * math.pi * (t / L + ph))
            d["cyclone_" + side] = (3 * s * k, sg * 10 * s * k, sg * 4 * s * k)
            d["cyclone_%s_head" % side] = (-6 * s * k, -sg * 14 * s * k, 0)
        return d
    m.params.update(grip="none", special="spin", family="espada", walk_len=1.05, stride=26,
                    anim_hook=lambda mm, anims: overlay(anims, twist),
                    pose={"*": {"body": (2, 0, 0)}})
    return m
