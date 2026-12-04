"""Grimmjow, Resurreccion Pantera: a lean white armoured body (a smooth chest plate round the Hollow hole, a hip
belt, shoulder guards, knee plates - no stacked bands), black clawed hands and feet, curved white blade ridges
raking back from the forearms and calves, long flowing teal hair falling to the waist and flaring out, pointed
white cat ears, a forehead plate, longer teal markings and fangs, and a long thin whip of a tail."""
from humanoid import (npc, NpcModel, Mat, paint_skin, paint_hair, paint_hole, shade, spike, chain_bones, mix_mat,
                      d_hem, hole_rim, box, d_rows, hair_long, hair_lock)
from npc_espada_grimmjow import grimm_face, grimm_hair, GRIMM_HAIR

TAIL_LIFT = -12


@npc("espada_grimmjow_released")
def build():
    m = NpcModel("espada_grimmjow_released", scale=0.95).build_rig()
    sk = m.skin
    skin = Mat("#e6c4a2", light="#f6dcc0", dark="#c49e7c", edge="#8e6a4c")
    armor = Mat("#eeeeec", light="#ffffff", dark="#c8ccd0", edge="#8c94a0")
    hair = Mat("#58b2ec", light="#8ad2fa", dark="#3a86c4", edge="#205c94", style="hair")
    paint_skin(sk, skin)
    claw = Mat("#1c1c24", light="#34343e", dark="#121218", edge="#060608")
    # smooth white armour skin over torso, hips and legs; bare upper arms; black hands and feet
    sk.fill("body", armor, "smooth", top=True, bottom=True, seed="arm")
    for leg in ("right_leg", "left_leg"):
        sk.fill(leg, armor, "smooth", top=True, bottom=True, seed="leg")
        sk.fill(leg, claw, "smooth", rows=(9, 11), bottom=True, seed="foot")
    for arm in ("right_arm", "left_arm"):
        sk.fill(arm, armor, "smooth", rows=(5, 8), seed="gaunt")
        sk.fill(arm, claw, "smooth", rows=(9, 11), bottom=True, seed="hand")
    f = sk.cv("body", "north", 0)
    paint_hole(f, 4, 8, r=1)
    paint_hair(sk, hair, side=8, back=8, fringe=(3, 2, 2, 1, 1, 2, 2, 3))
    grimm_face(m, skin, released=True)
    H = grimm_hair(m, long=True)
    head = m["head"]
    # long flowing hair to the waist, on two hanging bones, flaring wide at the ends
    hair_long(m, H, "hair_back", 26.0, [(7.0, 9.6), (7.6, 10.4)], n=8, z=4.9, jag=1.6, flare=2.2, seed="pantera",
              wave=0.5)
    for sg in (-1, 1):                     # locks spilling forward over the shoulders
        hair_lock(m, (sg * 4.7, 29.0, 1.0), (sg * 6.2, 21.0, 2.6), 2.0, 0.8, H.main, n=3, bend=(sg * 0.6, 0, 0))
    # pointed cat ears: tapered white wedges with a dark inner face
    plate = mix_mat("#f4f4f2", "smooth")
    from sculpt import spike as taper
    for sg in (-1, 1):
        taper(head, (sg * 2.9, 32.8, 0.6), (sg * 4.4, 37.4, 1.0), 2.8, plate, w1=0.3, n=3, h0=1.4)
        taper(head, (sg * 2.9, 33.0, 0.0), (sg * 4.2, 36.4, 0.4), 1.6, mix_mat("#3a86c4", "smooth"), w1=0.2, n=2,
              h0=0.4)
    head.cube((3.0, 1.6, 0.8), o=(-1.5, 30.0, -5.4), mat=armor)
    seam = "#9aa2ac"
    body = m["body"]
    box(body, (-4.4, 19.4, -2.8), (4.4, 23.8, -2.25), plate).decal("north", d_rows(seam, [-1]))      # chest
    hole_rim(body, 0.0, 15.9, -2.25, r=1.5, mat=plate)
    box(body, (-4.6, 12.0, -2.75), (4.6, 13.6, 2.75), plate).decal("sides", d_rows(seam, [0]))       # hip belt
    blade = Mat("#f0f2f4", light="#ffffff", dark="#c4ccd4", edge="#8a94a0", style="smooth")
    for side, sg in (("right", -1), ("left", 1)):
        arm = m[side + "_arm"]
        ax = sg * 6.0
        arm.cube((5.0, 1.6, 4.8), o=(ax - 2.5 + sg * 0.2, 22.6, -2.4), mat=plate)                   # shoulder guard
        for k in (-1.3, 0.0, 1.3):           # black claws
            taper(arm, (ax + k, 12.2, -1.6), (ax + k * 1.2, 9.4, -3.4), 0.8, claw, w1=0.2, n=2)
        # forearm blade ridge: a curved fin raking back and out from the outside of the forearm
        taper(arm, (ax + sg * 2.0, 17.0, 0.0), (ax + sg * 3.8, 19.6, 4.6), 2.6, blade, w1=0.3, n=3, h0=0.6,
              bend=(sg * 0.4, -0.8, 0))
        taper(arm, (ax + sg * 2.0, 14.6, 0.4), (ax + sg * 3.2, 16.0, 3.8), 1.8, blade, w1=0.2, n=2, h0=0.5)
        leg = m[side + "_leg"]
        lx = sg * 2.0
        leg.cube((2.6, 1.8, 0.8), o=(lx - 1.3, 5.8, -2.9), mat=plate)                             # knee
        # calf blade: a fin sweeping back from the calf
        taper(leg, (lx, 7.0, 2.0), (lx + sg * 0.6, 3.0, 6.4), 2.8, blade, w1=0.3, n=3, h0=0.6, bend=(0, 1.0, 0))
        for k in (-1.2, 0.0, 1.2):           # toe claws
            taper(leg, (lx + k, 0.6, -2.0), (lx + k * 1.15, 0.0, -4.4), 0.8, claw, w1=0.2, n=2)
    # a long thin whip of a tail, black-tipped
    tail = chain_bones(m, "tail", "body", (0, 12.6, 2.2), 0, 7, kind="tail")
    tm = mix_mat("#f0f0ee", "smooth")
    z = 2.8
    for i, t in enumerate(tail):
        L = 3.6 - 0.15 * i
        m.bones[t].pivot = (0, 12.6, z)
        m.bones[t].rot = (TAIL_LIFT if i == 0 else 7, 0, 0)
        w = 0.9 - 0.06 * i
        m[t].cube((w, w, L), o=(-w / 2, 12.6 - w / 2, z), mat=tm if i < 6 else claw)
        z += L
    m.params.update(grip="none", special="pounce", family="espada",
                    pose={"*": {"body": (4, 0, 0), "head": (-4, 0, 0)}})
    return m
