"""Senjumaru Shutara of the Royal Guard (Squad Zero), "the Great Weaver": a slender, youthful woman, the shortest
of the five, with long straight black hair, straight-cut bangs and a large golden crescent-moon ornament with
radiating lines worn at the back of her head; the black shihakusho under the white long-sleeved Royal Guard haori
and over it a further long white robe fastened at the middle of the chest, very thick-soled okobo clogs, and six
long golden skeletal artificial arms folded on her back. (Bleach Wiki appearance notes; drawn by script.)"""
import math

from humanoid import (npc, NpcModel, Mat, paint_skin, paint_hair, paint_shihakusho, kosode, obi, hakama, sleeves,
                      face_plane, box, strip, d_rows, Hair, hair_crown, hair_fringe, hair_sides, hair_long, overlay)
from sculpt import rseg
from zero_kit import zero_haori, BLACK, UNDER, WHITE, GOLD

# k lash line, i iris, w eye white, n lips (painted dark plum)
FACE = [
    "................",
    "..kkkk....kkkk..",
    "..wiik....kiiw..",
    "...ii......ii...",
    "................",
    "........d.......",
    "................",
    "......nnnn......",
    "................",
]
PAL = {"k": "#141216", "i": "#3a2a3a", "n": "#5a1e3a"}
ARMS = [(-1, 21.6, 0), (-1, 19.4, 1), (-1, 17.2, 2), (1, 21.6, 0), (1, 19.4, 1), (1, 17.2, 2)]


def back_arms(m):
    """Six golden skeletal arms: from the shoulder blades up and out, the forearm folded back down, a claw hand."""
    jm = Mat("#a8801a", light="#e0b030", dark="#6a4c08", edge="#3a2804", style="smooth")
    for k, (sg, y, i) in enumerate(ARMS):
        name = "back_arm_%d" % (k + 1)
        root = (sg * 1.6, y, 3.6)
        bn = m.bone(name, "body", root)
        elbow = (sg * (6.2 + 1.2 * i), y + 6.0 - 1.4 * i, 5.4 + 0.5 * i)
        wrist = (sg * (8.4 + 1.0 * i), y - 5.0 - 1.6 * i, 4.6 + 0.4 * i)
        rseg(bn, root, elbow, 0.75, mat=GOLD, overlap=0.3)
        rseg(bn, elbow, wrist, 0.6, mat=GOLD, overlap=0.3)
        for p in (root, elbow, wrist):
            bn.cube((1.1, 1.1, 1.1), c=p, mat=jm)
        for dx, dz in ((-0.5, -0.5), (0.5, -0.5), (0.0, 0.6)):                      # three thin fingers
            tip = (wrist[0] + dx + sg * 0.4, wrist[1] - 2.2, wrist[2] + dz)
            rseg(bn, wrist, tip, 0.35, mat=GOLD, k=1.0, overlap=0.1)


def arms_hook(m, anims):
    """The artificial arms breathe in idle and walk, a little out of step with each other; tense in hurt."""
    def fn(name, t, L):
        out = {}
        for k, (sg, y, i) in enumerate(ARMS):
            ph = 2 * math.pi * (t / L) + k * 0.9
            if name in ("misc.idle", "move.walk"):
                out["back_arm_%d" % (k + 1)] = (2.5 * math.sin(ph), 0, sg * 3.0 * math.sin(ph + 1.3))
            elif name == "misc.hurt":
                out["back_arm_%d" % (k + 1)] = (-8 * math.sin(math.pi * min(1.0, t / L)), 0, 0)
        return out
    return overlay(anims, fn)


@npc("senjumaru_shutara")
def build():
    m = NpcModel("senjumaru_shutara", scale=(0.93, 0.87, 0.93)).build_rig()
    sk = m.skin
    skin = Mat("#f6e0ce", light="#fff0e4", dark="#dcbea8", edge="#a08470")
    H = Hair("#141218", "#2e2a36", "#0a090c", "#030204", sheen="#6a6a8a")
    paint_skin(sk, skin)
    paint_shihakusho(sk, BLACK, UNDER, skin)
    paint_hair(sk, H.main, side=8, back=8, fringe=(3, 3, 3, 3, 3, 3, 3, 3))
    face_plane(m, FACE, PAL, skin, y0=5)
    head = m["head"]
    # long straight hair with straight-cut bangs and side locks
    hair_crown(m, H, front=31.0, side=24.6, back=24.0, top=33.0, dome=0.6)
    hair_fringe(m, H, [(x, 2.2, 1.7, 0, 0.15) for x in (-3.4, -1.7, 0.0, 1.7, 3.4)], front=31.0)
    hair_sides(m, H, [(sg, -3.0, 30.6, 19.0, 1.6, 0.4, -0.6, 0.0, "main") for sg in (-1, 1)])
    hair_long(m, H, "hair", 26.0, [(6.0, 9.4), (6.0, 9.8)], n=6, jag=0.5, flare=0.4, seed="senju")
    box(head, (-0.6, 26.0, 4.6), (0.6, 27.6, 6.2), GOLD)                         # its stem into the hair
    # the golden crescent behind her head, horns up, with lines radiating out from it
    cx, cy, r = 0.0, 31.4, 6.0
    ang = [200 + 14 * i for i in range(11)]
    for a0, a1 in zip(ang, ang[1:]):
        p0 = (cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0)))
        p1 = (cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1)))
        mid = (a0 + a1) / 2.0
        w = 1.0 + 1.0 * math.sin(math.radians(mid - 180))                           # fattest at the bottom
        strip(head, p0, p1, w, 6.0, 6.6, GOLD)
    for a in range(196, 350, 12):
        rr0, rr1 = r + 1.0, r + 2.6 + (0.8 if a % 24 == 4 else 0.0)
        p0 = (cx + rr0 * math.cos(math.radians(a)), cy + rr0 * math.sin(math.radians(a)))
        p1 = (cx + rr1 * math.cos(math.radians(a)), cy + rr1 * math.sin(math.radians(a)))
        strip(head, p0, p1, 0.4, 6.1, 6.4, GOLD)
    # clothes: the shihakusho, the long-sleeved haori, a long white over-robe closed at the chest
    kosode(m, BLACK, UNDER)
    obi(m, UNDER, knot=None)
    hakama(m, BLACK, hem=2.6, foot="shoe")
    sleeves(m, BLACK, "wide", juban=UNDER)
    zero_haori(m, WHITE, L=10.6, open_w=0.9, hem=True)
    b = m["haori"]
    box(b, (-1.6, 19.2, -4.15), (1.6, 20.6, -3.6), GOLD)                         # the fastening at the chest
    box(b, (-0.6, 17.4, -4.1), (0.6, 19.4, -3.7), Mat("#7a1e2e", style="smooth"))
    # okobo: tall black lacquered clogs under the hem (replace the shoes hakama() put on)
    lac = Mat("#1e1a1e", light="#3a343a", dark="#120f12", edge="#060406", style="smooth")
    for side, sg in (("right", -1), ("left", 1)):
        leg = m[side + "_leg"]
        leg.cubes = [c for c in leg.cubes if not (c.o[1] < 2.1 and c.s[1] <= 1.6 and getattr(c, "skin", None) is None)]
        x0 = sg * 2.0
        box(leg, (x0 - 2.25, 0.0, -2.9), (x0 + 2.25, 2.7, 2.4), lac).decal(("north", "east", "west"),
                                                                           d_rows("#8a1e2a", [0]))
    back_arms(m)
    m.params.update(grip="none", walk_len=1.2, stride=18, arm_swing=8, anim_hook=arms_hook,
                    pose={"*": {"right_arm": (-24, 0, 12), "left_arm": (-24, 0, -12), "head": (-2, 0, 0)}})
    return m
