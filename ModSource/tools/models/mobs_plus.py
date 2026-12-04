"""The Plus: a wandering human soul with a broken Chain of Fate on its chest."""
from geo import Model
from parts import humanoid, d_eyes, d_rect, d_many, chain
from registry import mob


@mob("plus")
def plus():
    m = Model("plus", density=2.0, rig="plus")
    skin = m.mat("skin", "#d7e6ee", light="#f2fbff", dark="#a9c0cf", edge="#7891a6", style="smooth", noise=0.03)
    shirt = m.mat("shirt", "#b7cad8", light="#dbe8f1", dark="#8aa2b6", edge="#5f7891", style="cloth")
    pants = m.mat("pants", "#8fa3b9", light="#afc1d3", dark="#6c8098", edge="#4b5d75", style="cloth")
    hair = m.mat("hair", "#7a8ea3", light="#9fb1c4", dark="#5a6d83", edge="#3d4c60", style="hair")
    metal = m.mat("metal", "#7c8691", light="#c3cbd3", dark="#565e68", edge="#353b42", style="smooth")
    shoe = m.mat("shoe", "#6b7c90", style="smooth")
    r = humanoid(m, 29, {"hip": pants, "body": shirt, "chest": shirt, "head": skin, "limb": shirt, "neck": skin},
                 shoulder_w=8.0, hip_w=5.8, torso_d=3.6, head=(5.4, 5.8, 5.2), arm_w=2.1, leg_w=2.6,
                 lower_leg_mat=pants, hand_mat=skin, foot_mat=shoe)
    # legs: upper legs are trousers too
    for side in ("left", "right"):
        m.bones["leg_" + side].cubes[0].mat = pants
    head = m.bones["head"]
    hy = r["head_y"]
    hc = r["head"]
    hc.decal("north", d_many(d_eyes(0.3, 0.7, 0.52, 0.08, 0.06, col="#3e4f63"),
                             d_rect(0.4, 0.78, 0.6, 0.8, "#8aa0b3")))
    head.cube((5.8, 1.6, 5.6), bc=(0, hy + 5.0, -0.2), mat=hair)
    head.cube((5.8, 3.2, 1.2), tc=(0, hy + 5.4, 2.4), mat=hair)
    head.cube((0.6, 2.2, 4.4), tc=(2.85, hy + 5.4, 0.3), mat=hair)
    head.cube((0.6, 2.2, 4.4), tc=(-2.85, hy + 5.4, 0.3), mat=hair)
    head.cube((3.0, 0.8, 0.6), tc=(-0.8, hy + 5.2, -2.95), mat=hair)     # fringe
    # Chain of Fate: plate on the chest + broken links hanging down
    body = m.bones["body"]
    cy = r["shoulder_y"] - 3.2
    body.cube((2.0, 2.0, 0.8), c=(0, cy, -r["torso_d"] / 2 - 0.3), mat=metal)
    chain(m, "chain", "body", (0, cy - 0.6, -r["torso_d"] / 2 - 0.6), 1.7, 3, (0.9, 0.6), (0.8, 0.5), metal, axis="-y")
    for i, b in enumerate(["chain_1", "chain_2", "chain_3"]):
        bb = m.bones[b]
        x, y, z = bb.pivot
        bb.cube((0.5, 1.2, 1.3), c=(0, y - 0.85, z), mat=metal)
    m.params.update(stride=20, arm_swing=12, walk_len=1.3, chain_amp=8)
    return m
