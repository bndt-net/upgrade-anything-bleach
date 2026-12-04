"""Cirucci, Resurreccion Golondrina: the same face and twin tails, the hairpin grown into a swept feather crest; the
dress turns into a fitted white feather bodice over a skirt of layered pointed feathers; two great wings from the
shoulder blades whose feathers are ten steel crescent blades (three on each inner wing, two on each outer wing),
with a bone spar and a covert of white feathers along the top; long armoured forearms ending in three hooked claws;
a swallow tail of four long feathers. Wings are wing_<side> and wing_<side>_outer (flap on every clip); tail_1..3
sway; she always flies."""
from humanoid import (npc, NpcModel, Mat, spike, chain_bones, box, d_rows, arc_blade, hang_panels)
from npc_privaron_cirucci import mats, cirucci_skin, cirucci_head, boots

STEEL = Mat("#cfd6de", light="#f6f9fc", dark="#909aa6", edge="#56606c", style="metal")
FEATHER = Mat("#f0eef4", light="#ffffff", dark="#cac6d2", edge="#948ea0", style="plate")
SPAR = Mat("#e6e0d2", light="#fbf8f0", dark="#c0b8a6", edge="#867c6a", style="bone")


def blade_wings(m, y=21.6, z=3.6):
    for side, sg in (("left", 1), ("right", -1)):
        x0 = sg * 1.8
        inner = m.bone("wing_" + side, "body", (x0, y, z), rot=(0, 0, -sg * 24))
        a, b = 12.0, 10.0
        lo = x0 if sg > 0 else x0 - a
        inner.cube((a, 1.4, 1.2), o=(lo, y - 0.7, z - 0.6), mat=SPAR)
        inner.cube((a - 1.0, 1.6, 0.6), o=(lo + (0.0 if sg > 0 else 1.0), y + 0.4, z - 0.2), mat=FEATHER)
        for k in range(3):                                   # three crescent blades
            bx = x0 + sg * (3.2 + 3.6 * k)
            arc_blade(inner, (bx, y - 0.4), 9.0 + 1.2 * k, sg * 1.8, 2.0, z - 0.2, z + 0.25, STEEL, n=4,
                      drift=sg * 1.6, edge="#ffffff")
            inner.cube((1.4, 1.4, 1.0), c=(bx, y - 0.4, z), mat=FEATHER)              # blade root covert
        xo = x0 + sg * a
        outer = m.bone("wing_%s_outer" % side, "wing_" + side, (xo, y, z), rot=(0, 0, sg * 34))
        lo2 = xo if sg > 0 else xo - b
        outer.cube((b, 1.2, 1.0), o=(lo2, y - 0.6, z - 0.5), mat=SPAR)
        outer.cube((b - 1.0, 1.4, 0.6), o=(lo2 + (0.0 if sg > 0 else 1.0), y + 0.4, z - 0.2), mat=FEATHER)
        for k in range(2):                                   # two longer crescent blades
            bx = xo + sg * (3.0 + 4.6 * k)
            arc_blade(outer, (bx, y - 0.4), 11.0 + 2.0 * k, sg * 2.2, 2.2, z - 0.2, z + 0.25, STEEL, n=5,
                      drift=sg * 2.4, edge="#ffffff")
            outer.cube((1.4, 1.4, 1.0), c=(bx, y - 0.4, z), mat=FEATHER)
        spike(outer, (xo + sg * b, y, z), 3.0, 1.0, 0, -sg * 60, SPAR, tip=(1.6, 0.5, SPAR))   # wing tip hook
        m.add_sway("wing_" + side, "wing_" + side, 0)
        m.add_sway("wing_%s_outer" % side, "wing_" + side, 1)


@npc("privaron_cirucci_released")
def build():
    m = NpcModel("privaron_cirucci_released", scale=0.86).build_rig()
    skin, hair, white, black, bone = mats()
    cirucci_skin(m, skin, hair, white, black)
    cirucci_head(m, skin, hair, black, bone)
    head = m["head"]
    for k, (x, rz) in enumerate(((-1.6, -12), (0.0, 0), (1.6, 12))):           # feather crest on the crown
        spike(head, (x, 32.6, 0.0), 3.6 - 0.6 * abs(k - 1), 1.2, -50, rz, FEATHER, tip=(2.0, 0.6, FEATHER))
    body = m["body"]
    # feather bodice: overlapping rows of pointed plates
    for i, y in enumerate((21.0, 18.6, 16.2)):
        for sg in (-1, 1):
            a, c = sorted((sg * 0.2, sg * 4.6))
            p = box(body, (a, y, -2.9 - 0.15 * i), (c, y + 2.8, -2.4), FEATHER)
            p.decal("north", lambda fc: [fc.clear(x, fc.h - 1) for x in range(fc.w) if x % 2 == 0])
        box(body, (-4.5, y, 2.4), (4.5, y + 2.8, 2.9 + 0.15 * i), FEATHER)
    box(body, (-4.7, 14.4, -2.95), (4.7, 15.6, 2.95), black)
    # skirt of long pointed feathers
    panels = hang_panels(m, FEATHER, "skirt", "body", top_y=15.0, L=8.0, back_z=(3.0, 3.6),
                         side_x=(4.8, 5.4), front_z=(-3.9, -3.3), front_x=(0.0, 5.4))

    def points(fc):
        for x in range(fc.w):
            k = x % 3
            for yy in range(fc.h - (3 - k if k else 0), fc.h):
                fc.clear(x, yy)
            if k == 0:
                for yy in range(fc.h - 4):
                    fc.px(x, yy, "#b4aec0")
    for p in panels:
        p.decal(("north", "south", "east", "west"), points)
    # long armoured forearms with three hooked claws, feather cuffs at the shoulder
    for side, sg in (("right", -1), ("left", 1)):
        arm = m[side + "_arm"]
        cx = sg * 6.0
        box(arm, (cx - 2.8, 20.4, -2.8), (cx + 2.8, 24.4, 2.8), FEATHER).decal("sides", d_rows("#b4aec0", [-1]))
        box(arm, (cx - 2.5, 11.0, -2.5), (cx + 2.5, 18.0, 2.5), STEEL).decal("sides", d_rows("#56606c", [0, 3]))
        spike(arm, (cx + sg * 2.4, 16.0, 0.0), 3.0, 0.9, 0, sg * 70, STEEL)             # elbow spur
        box(arm, (cx - 2.2, 8.6, -2.4), (cx + 2.2, 11.2, 2.0), STEEL)                    # hand plate
        for k in (-1.2, 0.0, 1.2):
            spike(arm, (cx + k, 9.0, -1.6), 4.0, 0.7, 160, k * 6, STEEL, tip=(1.6, 0.4, STEEL))
    boots(m, black, heel=False)
    for side, sg in (("right", -1), ("left", 1)):                                     # talon toes
        for k in (-1.0, 1.0):
            spike(m[side + "_leg"], (sg * 2.0 + k, 0.4, -3.4), 1.8, 0.6, 100, 0, STEEL)
    # swallow tail: three hanging segments ending in four long forked feathers
    tb = chain_bones(m, "tail", "body", (0, 13.2, 3.4), 0, 3, kind="tail")
    z = 3.4
    for i, t in enumerate(tb):
        L = 3.6
        m.bones[t].pivot = (0, 13.2 - 1.2 * i, z)
        m.bones[t].rot = (-28 if i == 0 else -8, 0, 0)
        m[t].cube((2.4 - 0.4 * i, 1.2, L), o=(-(1.2 - 0.2 * i), 12.6 - 1.2 * i, z), mat=FEATHER)
        z += L
    last = m[tb[-1]]
    for k, (x, rz) in enumerate(((-1.4, -26), (-0.5, -8), (0.5, 8), (1.4, 26))):
        c = last.cube((0.8, 0.4, 8.0 + (2.0 if k in (0, 3) else 0.0)), o=(x - 0.4, 10.0, z - 1.0), mat=STEEL,
                      rot=(0, rz, 0), piv=(x, 10.2, z - 1.0))
        c.decal("up", d_rows("#ffffff", [0]))
    blade_wings(m)
    m.params.update(grip="none", special="flurry", family="espada", walk_len=0.9, stride=24, arm_swing=14,
                    pose={"*": {"right_arm": (-6, 0, 8), "left_arm": (-6, 0, -8)},
                          "fly": {"right_leg": (10, 0, 0), "left_leg": (-4, 0, 0), "body": (6, 0, 0)}})
    return m
