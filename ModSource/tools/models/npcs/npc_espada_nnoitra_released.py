"""Nnoitra, Resurreccion Santa Teresa: the same tall, thin player shape and clothes (long closed jacket, hakama)
with two extra pairs of arms growing from behind the shoulders (each pair fanned further out, in fitted sleeves),
a scythe-like crescent blade in every hand, and crescent horns rising from the head."""
from humanoid import npc, NpcModel, Mat, spike, mix_mat, box, d_rows
from npc_espada_nnoitra import nnoitra_skin

ARM_SETS = (("arm2", 1.4, 22, 20.5, 0.07), ("arm3", 2.8, 46, 19.0, 0.14))   # name, z offset, fan angle, pivot y, lag


@npc("espada_nnoitra_released")
def build():
    m = NpcModel("espada_nnoitra_released", scale=(0.9, 1.2, 0.9)).build_rig()
    skin, white = nnoitra_skin(m)
    steel = Mat("#c8ced4", light="#f4f8fa", dark="#8e969e", edge="#565e66", style="smooth")
    bone = Mat("#efebe0", light="#ffffff", dark="#cdc6b6", edge="#958c7a", style="bone")

    def scythe(arm_bone, x, y, z):
        b = m[arm_bone]
        b.cube((0.8, 1.0, 3.0), o=(x - 0.4, y - 0.5, z - 3.0), mat=mix_mat("#2a2a30", "smooth"))
        b.cube((0.6, 5.0, 1.2), o=(x - 0.3, y - 0.5, z - 4.2), mat=steel, rot=(-30, 0, 0), piv=(x, y, z - 3.0))
        b.cube((0.6, 3.6, 1.0), o=(x - 0.3, y - 4.0, z - 4.0), mat=steel, rot=(30, 0, 0), piv=(x, y, z - 3.0))

    for name, dz, fan, py, lag in ARM_SETS:
        for side, sg in (("right", -1), ("left", 1)):
            bn = "%s_%s" % (name, side)
            m.bone(bn, "body", (sg * 5.0, py, dz), rot=(8 + dz * 4, 0, -sg * fan))
            ox = sg * 6.0
            m.skin_cube(side + "_arm", bn, 0, origin=(ox - 2, py - 10.0, dz - 2.0), size=(4, 12, 4))
            m.skin_cube(side + "_arm", bn, 1, origin=(ox - 2, py - 10.0, dz - 2.0), size=(4, 12, 4))
            box(m[bn], (ox - 2.5, py - 7.0, dz - 2.5), (ox + 2.5, py + 2.3, dz + 2.5), white)      # sleeve
            box(m[bn], (ox - 2.75, py - 8.4, dz - 2.75), (ox + 2.75, py - 7.0, dz + 2.75),
                white).decal("sides", d_rows("#202026", [-1]))
            scythe(bn, ox, py - 8.5, dz - 2.0)
            m.extra_arms.append((bn, side + "_arm", lag))
    for side, sg in (("right", -1), ("left", 1)):
        scythe(side + "_arm", sg * 6.0, 13.5, -2.0)
    head = m["head"]
    for sg in (-1, 1):
        spike(head, (sg * 2.6, 32.6, -1.0), 3.2, 1.4, 8, sg * 28, bone)
        spike(head, (sg * 4.0, 35.2, -0.6), 3.0, 1.2, 4, sg * 4, bone)
        spike(head, (sg * 4.2, 37.9, -0.4), 2.6, 0.9, 0, -sg * 30, bone)
    m.params.update(grip="dual", special="spin", family="espada", walk_len=1.15, stride=30,
                    pose={"*": {"body": (5, 0, 0), "head": (-6, 0, 0)}})
    return m
