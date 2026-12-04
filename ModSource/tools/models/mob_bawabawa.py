"""Bawabawa (mount, Design/Expansion.md 21.2): a giant, good-natured sand-eel Hollow lying on the sand.

A long pale body in rounded, stepped segments (each segment a bone, with a raised darker band at every joint and
a small bone nub on the spine) running from a broad flat head to a thin tapering tail; a hump behind the neck
carries a bony saddle (pommel ridge in front, cantle behind) where its rider sits. The head is a wide, flat white
mask: small round dark eyes with a glint under little brow ridges, two nostril slits, warm orange markings on the
cheeks and brow, and a huge friendly grin - a dark mouth line curving up at both corners with a row of square
upper teeth and a lower jaw (its own bone) with a few lower teeth. Small fins behind the head.

Hitbox 1.8 wide x 1.5 tall (24 px). The rider (vanilla passenger point = top of the hitbox) sits at y 24: the
empty bone `seat` marks it (BawabawaEntity uses the vanilla point; the bone is there for previews / later use).
Bones: root, body (hump), neck_1, neck_2, head, jaw, fin_left/right, seat, tail_1..tail_5.
Animations: exactly the names BawabawaEntity plays: misc.idle, move.walk (a slither wave along the segments),
misc.sit (curled up, resting), misc.hurt, misc.die.

    python ModSource/tools/models/mob_bawabawa.py      # preview only (after generate.py bawabawa):
                                                       # tools/preview/models/bawabawa.png
"""
import json
import math
import os
import sys

from geo import Model
from registry import mob
from sculpt import blob, rseg, oseg, spike, smat, bbox
from anims2 import track, put, clip, wave
from kit_hollow import ramp

H_SEAT = 24.0       # the vanilla passenger point: top of the 1.5-block hitbox (a seated player's hips ~1.5 px above)

# (bone, parent, pivot z, front z, back z, width, height): front is -Z. The hump segment is the root of the chain.
SEGS = [
    ("body", "root", 0.0, -6.5, 6.5, 17.0, 11.4),
    ("neck_1", "body", -6.0, -12.5, -5.5, 16.0, 10.6),
    ("neck_2", "neck_1", -12.0, -17.5, -11.5, 16.4, 9.8),
    ("tail_1", "body", 6.0, 5.5, 12.5, 15.0, 10.0),
    ("tail_2", "tail_1", 12.0, 11.5, 18.0, 13.0, 8.6),
    ("tail_3", "tail_2", 17.5, 17.0, 23.0, 10.8, 7.2),
    ("tail_4", "tail_3", 22.5, 22.0, 27.4, 8.6, 5.8),
    ("tail_5", "tail_4", 27.0, 26.6, 31.4, 6.4, 4.6),
]
ORANGE = "#e2783c"


def segment(b, z0, z1, w, h, hide, band, nub, first=True):
    """One rounded body segment lying on the ground (flat underside), a raised band at its front joint and a
    bone nub on the spine."""
    ry = h / 1.8
    cy = 0.8 * ry
    zc = (z0 + z1) / 2
    blob(b, (0, cy, zc), (w / 2, ry, (z1 - z0) / 2 + 0.9), hide, layers=4, ring=3, ylim=(-0.8, 1.0))
    if first:
        blob(b, (0, cy, z0 + 0.2), (w / 2 + 0.45, ry + 0.35, 1.0), band, layers=3, ring=2, ylim=(-0.75, 1.0))
    spike(b, (0, h - 0.4, zc), (0, h + 1.6, zc + 1.2), 1.6, nub, n=2)


@mob("bawabawa")
def bawabawa():
    m = Model("bawabawa", density=2.0, tex_max=512, rig="serpent")
    hide = smat(m, "hide", "#e2d6ba", light="#f6eedc", dark="#bcac8a", edge="#7a6a4e", style="hide", ao=0.24,
                mottle=0.06)
    band = smat(m, "band", "#a89474", light="#c4b08e", dark="#867254", edge="#544430", style="hide", ao=0.1)
    mask = smat(m, "mask", "#f6f3ea", light="#ffffff", dark="#d6d0c2", edge="#958c7c", style="ivory", ao=0.1,
                curve=0.06)
    bone = smat(m, "bone", "#ece6d6", light="#fbf8ee", dark="#cbc2ac", edge="#8a8068", style="ivory")
    teeth = smat(m, "teeth", "#fbf8f0", light="#ffffff", dark="#ddd6c6", edge="#a09888", style="ivory", ao=0.0)
    jawm = smat(m, "jaw", "#ece2ca", light="#faf2e0", dark="#cabe9e", edge="#8a7e62", style="soft")
    mouth = m.mat("mouth", "#3a1822", style="flat")
    eye = m.mat("eye", "#16121a", style="flat")
    paint = m.mat("paint", ORANGE, light="#f4a066", dark="#b85a26", edge="#7a3412", style="flat")

    # ------------------------------------------------------------------ the segmented body
    for name, parent, pz, z0, z1, w, h in SEGS:
        b = m.bone(name, parent, (0, h * 0.45, pz))
        segment(b, z0, z1, w, h, hide, band, bone, first=name != "body")
    tip = m.bones["tail_5"]
    spike(tip, (0, 2.0, 31.0), (0, 1.6, 37.0), 3.6, hide, n=3, h0=3.0)              # tail tip
    for sg in (-1, 1):                                                                # tail fins
        oseg(tip, (sg * 1.0, 2.6, 30.0), (sg * 4.2, 1.2, 34.6), 2.0, 0.4, bone)

    # ------------------------------------------------------------------ the hump and the saddle
    body = m.bones["body"]
    blob(body, (0, 11.6, 0.4), (8.0, 5.0, 9.0), hide, layers=4, ring=3)                # the hump, in steps
    blob(body, (0, 16.4, 0.4), (6.6, 3.8, 7.0), hide, layers=3, ring=3)
    blob(body, (0, 20.2, 0.4), (5.2, 2.6, 5.4), band, layers=2, ring=3)
    blob(m.bones["neck_1"], (0, 10.2, -8.6), (6.8, 3.4, 4.2), hide, layers=2, ring=3)   # slopes into the neck
    blob(m.bones["tail_1"], (0, 9.8, 8.8), (6.6, 3.2, 4.4), hide, layers=2, ring=3)    # ... and the tail
    bbox(body, (0, 23.0, 0.4), (10.0, 1.3, 10.0), bone, 0.45)                          # saddle plate
    rseg(body, (-3.4, 24.0, -4.6), (3.4, 24.0, -4.6), 2.2, 2.0, bone, k=0.7)           # pommel ridge
    spike(body, (0, 24.6, -4.8), (0, 26.2, -5.6), 1.6, bone, n=2)                      # pommel horn
    rseg(body, (-4.2, 24.2, 5.4), (4.2, 24.2, 5.4), 2.4, 2.8, bone, k=0.7)             # cantle
    for sg in (-1, 1):                                                                # saddle flaps
        oseg(body, (sg * 5.0, 22.6, 0.4), (sg * 7.4, 15.0, 0.4), 6.6, 0.6, bone)
        for k in range(3):                                                            # ribs down the flanks
            z = -3.6 + 3.6 * k
            oseg(body, (sg * 6.6, 15.4, z), (sg * 8.4, 9.0, z), 1.0, 1.0, band)
    m.bone("seat", "body", (0, H_SEAT, 0.4))
    m.bones["body"].locator("rider", (0, H_SEAT, 0.4))

    # ------------------------------------------------------------------ the head: wide flat mask, big grin
    head = m.bone("head", "neck_2", (0, 5.2, -17.0))
    blob(head, (0, 5.6, -24.2), (10.0, 4.6, 7.6), hide, layers=3, ring=3, ylim=(-0.75, 1.0))   # skull
    blob(head, (0, 6.8, -24.6), (10.2, 4.2, 7.8), mask, layers=3, ring=3, ylim=(0.0, 1.0))     # mask top
    bbox(head, (0, 6.4, -31.2), (18.0, 6.0, 2.6), mask, 0.7)                                   # snout plate
    bbox(head, (0, 8.6, -29.4), (14.0, 2.6, 3.0), mask, 0.6)                                   # upper snout
    # the grin: dark mouth line following a smile curve, upper teeth hanging from it
    def smile(x):
        return 3.4 + 2.0 * (x / 8.6) ** 2
    xs = [-8.6 + 1.72 * i for i in range(11)]
    for i in range(10):
        xa, xb = xs[i], xs[i + 1]
        ya, yb = smile(xa), smile(xb)
        oseg(head, (xa, ya, -32.6), (xb, yb, -32.6), 1.0, 0.6, mouth, overlap=0.3, roll=0.0)
        oseg(head, (xa, ya, -32.1), (xb, yb, -32.1), 1.6, 0.8, mouth, overlap=0.3)
    for i in range(9):
        x = -6.8 + 1.7 * i
        y = smile(x)
        head.cube((1.2, 1.3, 0.8), o=(x - 0.6, y - 1.5, -32.9), mat=teeth)
    for sg in (-1, 1):                                                                         # cheek corners
        head.cube((1.0, 1.0, 1.4), c=(sg * 9.0, smile(8.6) + 0.4, -31.6), mat=mouth)
    # eyes: small and dark with a glint, under little brow ridges
    for sg in (-1, 1):
        ex = sg * 4.4
        e = head.cube((2.2, 2.2, 0.8), c=(ex, 9.8, -30.5), mat=eye, dens=4.0)
        e.decal("north", lambda fc: (fc.px(fc.w - 3, 1, "#ffffff"), fc.px(fc.w - 2, 1, "#ffffff"),
                                     fc.px(fc.w - 3, 2, "#ffffff")))
        rseg(head, (ex - 1.6, 11.0, -30.0), (ex + 1.6, 11.3 + 0.2 * sg, -30.0), 1.0, 1.0, mask, k=0.7)  # brow
        head.cube((0.6, 0.4, 0.8), c=(sg * 1.4, 9.6, -31.0), mat=mouth)                         # nostril
        # warm markings: a stripe under each eye, a dot on the cheek, a chevron on the brow
        oseg(head, (ex - sg * 0.8, 8.2, -32.0), (ex + sg * 2.6, 7.2, -31.6), 2.6, 0.5, paint, overlap=0.0)
        head.cube((1.2, 1.2, 0.4), c=(sg * 8.4, 7.8, -31.0), mat=paint)
        oseg(head, (0, 11.6, -28.4), (sg * 2.6, 11.0, -29.0), 1.0, 0.5, paint)
    # small fins behind the head
    for side, sg in (("left", 1), ("right", -1)):
        fb = m.bone("fin_" + side, "head", (sg * 9.0, 5.0, -18.6))
        oseg(fb, (sg * 9.0, 5.0, -19.0), (sg * 13.6, 6.4, -15.4), 3.6, 0.5, bone)
        oseg(fb, (sg * 9.4, 4.0, -18.0), (sg * 12.6, 4.2, -14.0), 2.4, 0.5, bone)

    # ------------------------------------------------------------------ lower jaw
    jaw = m.bone("jaw", "head", (0, 3.0, -18.0))
    blob(jaw, (0, 1.6, -25.0), (8.8, 1.6, 7.2), jawm, layers=2, ring=3, ylim=(-0.6, 1.0))
    bbox(jaw, (0, 1.6, -31.4), (16.4, 2.6, 2.0), jawm, 0.5)
    for i in range(6):
        x = -5.0 + 2.0 * i
        jaw.cube((1.0, 1.0, 0.7), o=(x - 0.5, smile(x) - 2.4, -32.5), mat=teeth)
    m.params.update(anims=bawabawa_anims)
    return m


# ============================================================================= animations
FRONT = ["head", "neck_2", "neck_1"]                 # s = 0, 1, 2 along the body from the head
BACK = ["tail_1", "tail_2", "tail_3", "tail_4", "tail_5"]


def bawabawa_anims(m):
    out = []
    Z = (0, 0, 0)

    def slither(d, t, L, amp, k=0.2, head_amp=None):
        """A wave travelling from the head down to the tail: yaw on every segment, growing toward the tail."""
        put(d, "body", rot=(0, amp * 0.35 * wave(t, L, -3 * k), 0))
        for i, b in enumerate(("neck_1", "neck_2")):
            put(d, b, rot=(0, -amp * 0.55 * wave(t, L, -(2 - i) * k), 0))
        put(d, "head", rot=(0, -(head_amp if head_amp is not None else amp * 0.4) * wave(t, L, 0.0), 0))
        for i, b in enumerate(BACK):
            put(d, b, rot=(0, amp * (0.7 + 0.25 * i) * wave(t, L, -(4 + i) * k), 0))

    # ---- idle: slow breathing on the hump, a lazy sway of head and tail, the grin opens a little
    L = 4.0

    def idle(t):
        d = {}
        br = wave(t, L)
        put(d, "body", pos=(0, 0.25 * br, 0))
        put(d, "neck_1", rot=(-1.5 * br, 2 * wave(t, L * 2), 0))
        put(d, "head", rot=(-1.0 * wave(t, L, 0.2), -3 * wave(t, L * 2, 0.15), 1.5 * wave(t, L * 2, 0.3)))
        put(d, "jaw", rot=(2 + 3 * max(0.0, wave(t, L, 0.6)), 0, 0))
        for i, b in enumerate(BACK):
            put(d, b, rot=(0, (2 + 1.5 * i) * wave(t, L, -0.1 * i), 0))
        for side, sg in (("left", 1), ("right", -1)):
            put(d, "fin_" + side, rot=(0, sg * 6 * wave(t, L / 2), 0))
        return d
    out.append(clip(m, "misc.idle", L, True, idle, fps=10))

    # ---- walk: the slither - a travelling wave down the segments, the body bobs with each push
    L = 1.4

    def walk(t):
        d = {}
        slither(d, t, L, 14)
        put(d, "body", pos=(0, 0.3 * abs(wave(t, L, 0.1)), 0))
        put(d, "jaw", rot=(3, 0, 0))
        for side, sg in (("left", 1), ("right", -1)):
            put(d, "fin_" + side, rot=(0, sg * (10 + 8 * wave(t, L / 2)), 0))
        return d
    out.append(clip(m, "move.walk", L, True, walk))

    # ---- sit: curled up in a C and resting, chin on the sand, slow breathing
    L = 4.0

    def sit(t):
        d = {}
        br = wave(t, L)
        put(d, "body", rot=(0, -8, 0), pos=(0, -0.4 + 0.2 * br, 0))
        put(d, "neck_1", rot=(4, -14, 0))
        put(d, "neck_2", rot=(5, -14, 0))
        put(d, "head", rot=(4 - 1.0 * br, -10, 3))
        put(d, "jaw", rot=(1, 0, 0))
        for i, b in enumerate(BACK):
            put(d, b, rot=(0, -(16 + 2 * i) + 1.5 * wave(t, L, -0.15 * i), 0))
        for side, sg in (("left", 1), ("right", -1)):
            put(d, "fin_" + side, rot=(0, -sg * 14, 0))
        return d
    out.append(clip(m, "misc.sit", L, True, sit, fps=10))

    # ---- hurt: the head jerks up, the grin gapes, the tail whips
    L = 0.45
    f = track([(0, (0,)), (0.1, (1,), "out"), (L, (0,))])

    def hurt(t):
        k = f(t)[0]
        d = {}
        put(d, "neck_1", rot=(-8 * k, 0, 0))
        put(d, "neck_2", rot=(-6 * k, 0, 0))
        put(d, "head", rot=(-10 * k, 8 * k, 4 * k))
        put(d, "jaw", rot=(2 + 22 * k, 0, 0))
        for i, b in enumerate(BACK):
            kk = f(max(0.0, t - 0.04 * (i + 1)))[0]
            put(d, b, rot=(0, (8 + 4 * i) * kk, 0))
        return d
    out.append(clip(m, "misc.hurt", L, False, hurt))

    # ---- die: a last shudder, then the head drops to the sand and the long body slumps onto its side
    L = 2.2
    fall = track([(0, (0,)), (0.4, (-0.15,), "out"), (1.4, (1,), "in"), (L, (0.96,), "bounce")])

    def die(t):
        d = {}
        k = max(0.0, fall(t)[0])
        sh = 1.5 * math.sin(t * 50) * (1 - ramp(t, 0.2, 0.6)) if t < 0.6 else 0.0
        put(d, "root", rot=(0, 0, 22 * k), pos=(-2.2 * k, -1.2 * k, 0))
        put(d, "neck_1", rot=(6 * k, sh, 0))
        put(d, "neck_2", rot=(6 * k, -sh, 0))
        put(d, "head", rot=(6 * k, 0, 10 * k))
        put(d, "jaw", rot=(2 + 26 * ramp(t, 0, 0.5) - 14 * ramp(t, 1.2, L), 0, 0))
        for i, b in enumerate(BACK):
            put(d, b, rot=(0, (6 - 2 * i) * k + sh, 0))
        for side, sg in (("left", 1), ("right", -1)):
            put(d, "fin_" + side, rot=(0, -sg * 20 * k, 0))
        return d
    out.append(clip(m, "misc.die", L, "hold", die))
    return out


# ============================================================================= preview with hitbox and rider
def render_preview():
    import numpy as np
    from PIL import Image, ImageDraw
    import preview as pv
    from geo import MODEL_DIR, ANIM_DIR, TEX_DIR
    from registry import HITBOX

    g = json.load(open(os.path.join(MODEL_DIR, "bawabawa.geo.json")))
    anims = json.load(open(os.path.join(ANIM_DIR, "bawabawa.animation.json")))["animations"]
    tex = Image.open(os.path.join(TEX_DIR, "bawabawa.png"))
    hb_w, hb_h = HITBOX["bawabawa"]
    lo, hi = pv.model_extent(g)
    big = 420
    CY = -12.0
    s = big * 0.80 / 72.0

    def project(p, yaw, pitch, W, H):
        V = pv.rx(math.radians(pitch))[:3, :3] @ pv.ry(math.radians(yaw))[:3, :3]
        q = V @ np.array(p, dtype=float)
        return (W / 2 + q[0] * s, H * 0.92 - (q[1] - CY) * s)

    def marks(im, yaw, pitch):
        d = ImageDraw.Draw(im)
        W, H = im.size
        # hitbox: the 1.8 x 1.5 box as a wire frame (red), its height as a bar at the left
        r = hb_w * 8
        corners = [(x, y, z) for y in (0, hb_h * 16) for x in (-r, r) for z in (-r, r)]
        edges = [(0, 1), (0, 2), (1, 3), (2, 3), (4, 5), (4, 6), (5, 7), (6, 7), (0, 4), (1, 5), (2, 6), (3, 7)]
        P = [project(c, yaw, pitch, W, H) for c in corners]
        for a, b in edges:
            d.line([P[a], P[b]], fill=(210, 60, 60), width=1)
        gy = H * 0.92 + CY * s
        d.line([(6, gy), (6, gy - hb_h * 16 * s)], fill=(210, 60, 60), width=3)
        # rider: passenger point (blue cross) and a seated player-sized ghost (0.6 wide, hips at the point)
        sp = project((0, H_SEAT, 0.4), yaw, pitch, W, H)
        d.line([(sp[0] - 8, sp[1]), (sp[0] + 8, sp[1])], fill=(80, 150, 255), width=2)
        d.line([(sp[0], sp[1] - 8), (sp[0], sp[1] + 8)], fill=(80, 150, 255), width=2)
        torso = [project(p, yaw, pitch, W, H) for p in ((-4, H_SEAT, 0.4), (4, H_SEAT, 0.4), (4, H_SEAT + 20, 0.4),
                                                         (-4, H_SEAT + 20, 0.4))]
        d.polygon(torso, outline=(80, 150, 255))
        legs = [project(p, yaw, pitch, W, H) for p in ((0, H_SEAT, 0.4), (0, H_SEAT, -8.0), (0, H_SEAT - 10, -10.0))]
        d.line(legs, fill=(80, 150, 255), width=2)
        d.text((12, 4), "red: hitbox %.1f x %.1f   blue: rider point y=%.1f px (%.2f blocks), seated ghost" % (
            hb_w, hb_h, H_SEAT, H_SEAT / 16), fill=(230, 230, 235))

    panels = []
    for yaw, pitch, label in ((-35, 18, "3/4"), (-90, 0, "side"), (0, 8, "front"), (150, 25, "back 3/4")):
        im = pv.render(g, tex, {}, yaw, pitch, (big, big), s, (0, CY))
        marks(im, yaw, pitch)
        ImageDraw.Draw(im).text((12, big - 18), label, fill=(200, 200, 210))
        panels.append(im)
    for yaw, pitch, at, label in ((-30, 14, (0, 7, -24), "head"), (-60, 30, (0, 18, 0), "saddle")):
        V = pv.rx(math.radians(pitch))[:3, :3] @ pv.ry(math.radians(yaw))[:3, :3]
        q = V @ np.array(at, dtype=float)
        s2 = s * 2.6
        im = pv.render(g, tex, {}, yaw, pitch, (big, big), s2, (q[0], q[1] - (big * 0.42) / s2))
        ImageDraw.Draw(im).text((12, big - 18), label, fill=(200, 200, 210))
        panels.append(im)
    poses = []
    small = 280
    for name, tt in (("misc.idle", 1.0), ("move.walk", 0.35), ("move.walk", 1.05), ("misc.sit", 1.0),
                     ("misc.hurt", 0.1), ("misc.die", 0.9), ("misc.die", None)):
        a = anims[name]
        L = a.get("animation_length", 1)
        t = L if tt is None else min(L, tt)
        im = pv.render(g, tex, pv.pose_at(a, t), -55, 35, (small, small), s * small / big, (0, -22))
        ImageDraw.Draw(im).text((4, 2), "%s %.2f" % (name, t), fill=(200, 200, 210))
        poses.append(im)
    W = max(big * len(panels), small * len(poses))
    sheet = Image.new("RGB", (W, big + small + 18), (16, 14, 20))
    for i, p in enumerate(panels):
        sheet.paste(p, (i * big, 18))
    for i, p in enumerate(poses):
        sheet.paste(p, (i * small, big + 18))
    gg = g["minecraft:geometry"][0]
    nc = sum(len(b.get("cubes", [])) for b in gg["bones"])
    ImageDraw.Draw(sheet).text((4, 3), "bawabawa  bones %d  cubes %d  tex %dx%d  height %.2f b  length %.2f b  "
                               "width %.2f b" % (len(gg["bones"]), nc, gg["description"]["texture_width"],
                                                 gg["description"]["texture_height"], hi[1] / 16,
                                                 (hi[2] - lo[2]) / 16, (hi[0] - lo[0]) / 16), fill=(235, 235, 240))
    os.makedirs(pv.OUT, exist_ok=True)
    out = os.path.join(pv.OUT, "bawabawa.png")
    sheet.save(out)
    print(out)


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    render_preview()
