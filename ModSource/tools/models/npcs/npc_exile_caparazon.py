"""Caparazon, the knight of the wandering exiles (our own design): a tall, stiff Arrancar whose mask is a beetle's
head - a domed helm over the crown with a visor slit (two amber eyes glow in it), mandible guards curving round the
jaw and one great curved horn rising forward from the brow with a forked tip. Below the mask a weathered jaw and a
set mouth. A white plated tunic: overlapping shell bands down the chest, a beetle's split wing-case (two domed
plates with a centre seam) over the back, layered rounded pauldrons, a dark sash, plated tassets over white
hakama, greaves and sabatons. A long lance with a cone guard is slung across his back."""
from sculpt import rseg, spike as sspike
from humanoid import (npc, NpcModel, Mat, paint_skin, paint_uniform, arrancar_uniform, face_plane, box,
                      d_rows, spike, mix_mat, hang_panels)

FACE = [
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    ".d............d.",
    "..d..........d..",
    ".....mmmmmm.....",
    "......dddd......",
]
PAL = {"m": "#4a2a22"}

SHELL = Mat("#eeece4", light="#ffffff", dark="#c8c2b2", edge="#8c8470", style="smooth")
DARK = Mat("#2e3440", light="#48505e", dark="#1e222a", edge="#0c0e12", style="smooth")


def eye_slit(fc):
    if fc.face != "north":
        return
    for x in range(fc.w):
        for y in range(fc.h):
            fc.px(x, y, "#141418")
    for x in (1, 2, fc.w - 3, fc.w - 2):
        for y in range(fc.h):
            fc.px(x, y, "#ffb030", glow=True)


@npc("exile_caparazon")
def build():
    m = NpcModel("exile_caparazon", scale=(1.0, 1.0, 1.0)).build_rig()
    sk = m.skin
    skin = Mat("#c8a488", light="#dcbaa0", dark="#a8846a", edge="#76584a")
    white = Mat("#e6e6e2", light="#f8f8f6", dark="#c2c4c6", edge="#8e9298", style="cloth")
    sash = Mat("#3a4458", light="#56627a", dark="#28303e", edge="#121620", style="cloth")
    paint_skin(sk, skin)
    paint_uniform(sk, white, sash, skin, sash=sash)
    face_plane(m, FACE, PAL, skin, y0=5)
    head = m["head"]
    # ---- beetle helm: dome, visor band with the eye slit, rim, mandible guards, horn
    box(head, (-4.8, 28.4, -4.8), (4.8, 33.2, 4.8), SHELL).decal(("east", "west", "south"), d_rows(SHELL.edge, [-1]))
    box(head, (-3.8, 33.2, -3.8), (3.8, 34.2, 4.2), SHELL)
    box(head, (-0.4, 29.0, 4.6), (0.4, 34.2, 5.2), DARK)                             # dorsal seam
    box(head, (-4.9, 27.6, -5.6), (4.9, 30.2, -4.6), SHELL)
    box(head, (-4.2, 28.3, -5.75), (4.2, 29.5, -5.55), DARK).decal("north", eye_slit)
    box(head, (-5.2, 30.0, -5.8), (5.2, 30.8, -4.6), SHELL)                          # brow ridge
    for sg in (-1, 1):
        # mandible guard: from the temple down round the jaw, curling forward
        a, c = sorted((sg * 4.7, sg * 5.5))
        box(head, (a, 24.6, -3.6), (c, 28.6, 1.4), SHELL)
        a, c = sorted((sg * 3.0, sg * 5.3))
        box(head, (a, 24.0, -5.2), (c, 25.4, -3.2), SHELL)
        spike(head, (sg * 3.2, 24.6, -5.2), 2.2, 0.8, 70, -sg * 40, SHELL)
    # the great horn: rises from the brow, curving forward, forked at the tip
    hb = m.bone("horn", "head", (0, 30.4, -5.2))
    pts = [(0, 29.8, -5.4), (0, 32.0, -6.9), (0, 34.2, -7.5), (0, 36.2, -7.0), (0, 37.6, -5.9)]
    ws = [2.6, 2.1, 1.7, 1.3]
    for i in range(4):
        rseg(hb, pts[i], pts[i + 1], ws[i], ws[i], SHELL, k=0.7, overlap=0.5)
    for sg in (-1, 1):
        sspike(hb, (0, 37.4, -6.0), (sg * 1.6, 38.6, -4.8), 0.9, SHELL, n=2)
    # ---- plated tunic
    arrancar_uniform(m, white, sash, front="closed", collar=1.4, skirt=0, sash=sash, knot="side")
    body = m["body"]
    for i, y in enumerate((21.2, 18.8, 16.4)):
        box(body, (-4.6 + 0.2 * i, y, -3.3 - 0.1 * i), (4.6 - 0.2 * i, y + 2.8, -2.8),
            SHELL).decal("north", d_rows(SHELL.edge, [-1]))
    # wing case over the back: two domed halves with a seam
    for sg in (-1, 1):
        a, c = sorted((sg * 0.25, sg * 5.0))
        box(body, (a, 13.6, 2.8), (c, 24.4, 3.6), SHELL).decal("south", d_rows(SHELL.edge, [-1]))
        a, c = sorted((sg * 0.6, sg * 4.4))
        box(body, (a, 14.6, 3.6), (c, 23.6, 4.2), SHELL)
        a, c = sorted((sg * 1.2, sg * 3.6))
        box(body, (a, 16.0, 4.2), (c, 22.4, 4.6), SHELL)
    box(body, (-0.25, 13.6, 2.8), (0.25, 24.4, 4.8), DARK)
    # tassets
    panels = hang_panels(m, SHELL, "tasset", "body", top_y=13.4, L=4.2, back_z=(3.0, 3.6), side_x=(5.0, 5.6),
                         front_z=(-3.9, -3.3), front_x=(0.3, 5.4))
    for p in panels:
        p.decal(("north", "south", "east", "west"), d_rows(SHELL.edge, [1, -1]))
    for side, sg in (("right", -1), ("left", 1)):
        arm = m[side + "_arm"]
        cx = sg * 6.0
        box(arm, (cx - 3.0, 21.8, -3.0), (cx + 3.0, 25.0, 3.0), SHELL).decal("sides", d_rows(SHELL.edge, [-1]))
        box(arm, (cx - 3.2, 20.0, -2.9), (cx + 3.2, 22.0, 2.9), SHELL).decal("sides", d_rows(SHELL.edge, [-1]))
        box(arm, (cx - 2.6, 25.0, -2.4), (cx + 2.6, 25.8, 2.4), SHELL)
        box(arm, (cx - 2.7, 12.2, -2.7), (cx + 2.7, 16.2, 2.7), SHELL).decal("sides", d_rows(SHELL.edge, [0]))
        box(arm, (cx - 2.2, 11.4, -2.4), (cx + 2.2, 12.4, 2.4), DARK)                  # gauntlet
        leg = m[side + "_leg"]
        lx = sg * 2.0
        box(leg, (lx - 2.8, 0.8, -3.0), (lx + 2.8, 6.0, 2.8), SHELL).decal("sides", d_rows(SHELL.edge, [0]))
        box(leg, (lx - 1.6, 5.4, -3.6), (lx + 1.6, 7.6, -2.9), SHELL)                  # poleyn
        box(leg, (lx - 2.3, 0.0, -4.2), (lx + 2.3, 1.4, 2.4), DARK)                    # sabaton
    # ---- lance slung across the back, point up over the right shoulder
    lance = m.bone("lance", "body", (0, 18.0, 5.4), rot=(0, 0, -32))
    wood = Mat("#5a4632", light="#7a6248", dark="#3e2e20", edge="#22180e", style="wood")
    lance.cube((1.1, 30.0, 1.1), o=(-0.55, 3.0, 4.9), mat=wood)
    lance.cube((2.6, 1.0, 2.6), o=(-1.3, 22.0, 4.2), mat=SHELL)
    lance.cube((2.0, 1.6, 2.0), o=(-1.0, 23.0, 4.5), mat=SHELL)                       # cone guard
    lance.cube((1.6, 3.0, 1.6), o=(-0.8, 33.0, 4.7), mat=mix_mat("#c8ced4", "metal"))
    lance.cube((1.0, 2.6, 1.0), o=(-0.5, 36.0, 5.0), mat=mix_mat("#c8ced4", "metal"))
    lance.cube((0.5, 1.6, 0.5), o=(-0.25, 38.6, 5.25), mat=mix_mat("#e4e8ec", "metal"))
    lance.cube((1.6, 0.6, 0.6), o=(-0.8, 10.0, 4.6), mat=mix_mat("#3a4458"))           # sling tie
    m.params.update(grip="none", walk_len=1.15, stride=24, arm_swing=14,
                    pose={"idle": {"body": (-3, 0, 0), "head": (-2, 0, 0)}})
    return m
