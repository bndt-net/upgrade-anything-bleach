"""Shared pieces for batch 3, the NPCs who live in the generated structures (registry.NPC_STRUCT): Western clothes as
geometry (collared shirt, tie, suspenders, belt, trousers, shoes, long open coats) and their skin painting, plus
animation helpers (a prop that exists only in some clips, a clip mirrored left for right for a one-armed fighter).

Same rules as humanoid.py: unscaled rig units, feet at y 0, the face toward -Z, +X is the NPC's LEFT. Layers out
from the body: skin (z +-2) < skin overlay (+-2.25) < shirt (+-2.5) < tie, suspenders, collar points (-2.55..-3.0)
< coat (+-3.05) < lapels (-3.4).
"""
from humanoid import Mat, box, strip, sleeves, hang_panels, d_rows, d_cols, mix_mat, finish
from anims import ROT, POS, SCL
from anims2 import clip
from geo import mix


def check_face(rows):
    """face_plane rows must be 16 wide: a wrong width shifts a whole row of the drawing."""
    bad = [(i, len(r)) for i, r in enumerate(rows) if len(r) != 16]
    assert not bad, "face rows not 16 wide: %s" % bad
    return rows


def cloth(base, light, dark, edge, style="cloth", noise=0.035):
    return Mat(base, light=light, dark=dark, edge=edge, style=style, noise=noise)


# ----------------------------------------------------------------------------- skin painting
def paint_suit(sk, shirt, pants, skin, shoes="#1c1a1c", tie=None, belt=None, cuff=None, sleeves_="long",
               open_neck=False, belt_row=9):
    """The 64x64 skin under Western clothes: shirt on the body and arms (cuff row, bare hands), a tie down the front,
    a belt, trousers on the legs and shoes. The geometry (shirt(), trousers() ...) stands over it."""
    sk.fill("body", shirt, "cloth", top=True, bottom=True, seed="shirt")
    f = sk.cv("body", "north", 0, shirt)
    f.px(3, 0, skin.dark if not open_neck else skin.base)
    f.px(4, 0, skin.dark if not open_neck else skin.base)
    if open_neck:
        f.px(3, 1, skin.dark)
        f.px(4, 1, skin.dark)
    if tie is not None:
        for y in range(1, belt_row):
            f.px(3, y, tie.base if y % 3 else tie.dark)
            f.px(4, y, tie.dark if y < belt_row - 1 else tie.edge)
    bm = mix_mat(belt or "#2a2220", "smooth")
    sk.fill("body", pants, "cloth", rows=(belt_row + 1, 11), seed="pantstop")
    sk.fill("body", bm, "smooth", rows=(belt_row, belt_row), seed="belt")
    for leg in ("right_leg", "left_leg"):
        sk.fill(leg, pants, "cloth", rows=(0, 10), top=True, seed="pants")
        sm = mix_mat(shoes, "smooth")
        sk.fill(leg, sm, "smooth", rows=(11, 11), bottom=True, seed="shoe")
        f2 = sk.cv(leg, "north", 0, pants)
        for y in range(0, 10):
            f2.px(2 if leg == "left_leg" else 1, y, pants.dark)      # pressed crease
    for arm in ("right_arm", "left_arm"):
        if sleeves_ == "none":
            continue
        last = 9 if sleeves_ == "long" else 3
        sk.fill(arm, shirt, "cloth", rows=(0, last), top=True, seed="sleeve")
        ab = sk.band(arm, 0, shirt)
        for x in range(16):
            ab.px(x, last, cuff or shirt.dark)


# ----------------------------------------------------------------------------- geometry
def shirt(m, mat, top=24.3, bottom=12.4, half_w=4.45, z=2.5, collar=True, collar_mat=None, placket=None):
    """A shirt shell on the torso with a turned-down collar standing round the base of the head and two collar
    points on the chest. placket: colour of the button strip down the front (None: hidden under a tie)."""
    b = m["body"]
    sh = box(b, (-half_w, bottom, -z), (half_w, top, z), mat)
    if placket:
        sh.decal("north", d_cols(placket, [sh_w(half_w) // 2]))
    if collar:
        cm = collar_mat or mat
        box(b, (-4.45, 23.7, 4.05), (4.45, 25.0, 4.5), cm).decal("sides", d_rows(cm.dark, [-1]))      # back
        for sg in (-1, 1):
            a, c = sorted((sg * 4.05, sg * 4.5))
            box(b, (a, 23.7, -2.6), (c, 25.0, 4.5), cm).decal("sides", d_rows(cm.dark, [-1]))
            strip(b, (sg * 0.9, top + 0.1), (sg * 2.6, top - 1.6), 1.4, -z - 0.25, -z, cm)    # collar point
    return sh


def sh_w(half_w):
    return int(round(2 * half_w))


def tie(m, mat, knot_y=24.0, tip_y=15.0, z=-2.5, width=1.5):
    """A long tie: knot under the collar, blade down the front, a narrower point."""
    b = m["body"]
    box(b, (-0.6, knot_y - 1.2, z - 0.5), (0.6, knot_y + 0.15, z), mat)
    blade = box(b, (-width / 2, tip_y + 0.8, z - 0.3), (width / 2, knot_y - 1.2, z), mat)
    box(b, (-width / 2 + 0.35, tip_y, z - 0.3), (width / 2 - 0.35, tip_y + 0.8, z), mat)
    return blade


def suspenders(m, mat, z=2.5, x=2.5, waist=13.6, cross_y=19.0):
    """Braces: two straps up the front, over the shoulders, crossing in an X on the back, buttoned at the waist."""
    b = m["body"]
    for sg in (-1, 1):
        box(b, (sg * x - 0.4, waist, -z - 0.22), (sg * x + 0.4, 24.3, -z), mat)                  # front strap
        box(b, (sg * x - 0.45, 24.25, -z - 0.22), (sg * x + 0.45, 24.5, z + 0.22), mat)          # over the shoulder
        strip(b, (sg * x, 24.3), (-sg * 0.3, cross_y), 0.8, z, z + 0.22, mat)                     # back, to the X
        strip(b, (sg * 0.3, cross_y), (sg * 1.8, waist), 0.8, z, z + 0.22, mat)                  # X down to the waist
        box(b, (sg * x - 0.35, waist - 0.1, -z - 0.35), (sg * x + 0.35, waist + 0.6, -z - 0.2),
            mix_mat("#b8a070", "smooth"))                                                          # button


def belt(m, mat, y0=13.3, y1=14.3, buckle="#c8c0a8", z=2.62, half_w=4.6):
    b = m["body"]
    box(b, (-half_w, y0, -z), (half_w, y1, z), mat)
    box(b, (-0.7, y0 - 0.1, -z - 0.2), (0.7, y1 + 0.1, -z + 0.05), mix_mat(buckle, "smooth"))


def trousers(m, mat, top=14.0, hem=1.2, half=2.4, crease=True, cuff=None):
    """Trouser legs as shells round each leg (the seat as a band on the body), a pressed crease down the front."""
    box(m["body"], (-4.5, 12.0, -2.55), (4.5, top, 2.55), mat)
    out = []
    for side, sg in (("right", -1), ("left", 1)):
        leg = m[side + "_leg"]
        cx = sg * 2.0
        c = box(leg, (cx - half, hem, -half), (cx + half, 12.0, half), mat)
        if crease:
            c.decal("north", d_cols(mat.dark, [c_w(half) // 2]))
        if cuff:
            c.decal(("north", "south", "east", "west"), d_rows(cuff, [-1]))
        out.append(c)
    return out


def c_w(half):
    return int(round(2 * half))


def shoes(m, upper, sole="#141214", toe_cap=None, boot=0.0):
    """Leather shoes (boot > 0: a boot shaft that high over the ankle)."""
    um = upper if isinstance(upper, Mat) else Mat(upper, style="smooth")
    sm = mix_mat(sole, "plain")
    for side, sg in (("right", -1), ("left", 1)):
        leg = m[side + "_leg"]
        cx = sg * 2.0
        box(leg, (cx - 2.3, 0.0, -3.6), (cx + 2.3, 0.45, 2.5), sm)
        box(leg, (cx - 2.2, 0.45, -3.4), (cx + 2.2, 1.9 + boot, 2.35), um).decal("sides", d_rows(um.edge, [-1]))
        box(leg, (cx - 1.9, 0.45, -3.75), (cx + 1.9, 1.5, -3.3), toe_cap or um)


def long_coat(m, mat, name="coat", top=24.6, open_w=1.6, L=7.0, lapel=None, trim=None, sleeve_bottom=13.6,
              cuff=None, pockets=None, side_x=(4.75, 5.3), front=True, sleeves_kind="fitted"):
    """An open long coat: a torso shell (back and sides in one, two front panels leaving the middle open), turned-
    back lapels, fitted sleeves with a cuff and the skirt as hanging panels (<name>_back, skirt_front_left/right)
    that sway with the legs. pockets: colour of two hip pocket slits on the front skirt."""
    b = m["body"]
    box(b, (-4.85, 12.4, -1.0), (4.85, top, 3.0), mat)
    fronts = []
    for sg in (-1, 1):
        a, c = sorted((sg * open_w, sg * 4.85))
        fronts.append(box(b, (a, 12.4, -3.05), (c, top, -1.0), mat))
        lm = lapel or Mat(mix(mat.base, mat.light, 0.5), light=mat.light, dark=mat.base, edge=mat.dark,
                          style=mat.style)
        a, c = sorted((sg * (open_w - 0.1), sg * (open_w + 1.2)))
        lp = box(b, (a, 17.4, -3.4), (c, top + 0.2, -3.0), lm)
        if trim:
            lp.decal("north", d_cols(trim, [0 if sg > 0 else -1]))
    # collar round the back of the neck (outside the head), turned down
    cm = lapel or mat
    box(b, (-4.6, top - 0.8, 4.05), (4.6, top + 1.3, 4.6), cm).decal("sides", d_rows(cm.dark, [-1]))
    for sg in (-1, 1):
        a, c = sorted((sg * 4.05, sg * 4.6))
        box(b, (a, top - 0.8, -3.0), (c, top + 1.3, 4.6), cm).decal("sides", d_rows(cm.dark, [-1]))
    panels = hang_panels(m, mat, name, "body", top_y=12.6, L=L, back_z=(2.55, 3.05), side_x=side_x,
                         front_z=(-3.6, -3.05), front_x=(open_w, side_x[1]), trim=trim, front=front)
    if pockets:
        for p in panels[-2:] if front else []:
            p.decal("north", lambda fc, col=pockets: [fc.px(x, 2, col) for x in range(1, fc.w - 1)])
    if sleeves_kind:
        sleeves(m, mat, sleeves_kind, bottom=sleeve_bottom, cuff=cuff, cuff_mat=mat)
    return panels


# ----------------------------------------------------------------------------- animation helpers
def show_prop(anims, bone, clips, fade=0.06):
    """A prop that exists only in some clips (a drawn sword, a reishi bow): scale 0 in every other clip; in each of
    `clips` ({name: (t_in, t_out)}, t_out None = the clip's end) it grows in at t_in and shrinks away at t_out."""
    for a in anims:
        if not a.model.has(bone):
            continue
        if a.name not in clips:
            a.key(bone, SCL, 0.0, (0, 0, 0))
            continue
        t0, t1 = clips[a.name]
        t1 = a.length if t1 is None else min(t1, a.length)
        keys = {0.0: 0.0, t0: 0.0, min(t0 + fade, t1): 1.0, t1: 1.0 if t1 >= a.length else 0.0}
        if t1 < a.length:
            keys[max(t0 + fade, t1 - fade)] = 1.0
            keys[a.length] = 0.0
        if t0 <= 0.0:
            keys[0.0] = 0.0 if fade > 0 else 1.0
        for t in sorted(keys):
            s = keys[t]
            a.key(bone, SCL, t, (s, s, s))
    return anims


def _swap(name):
    if "left" in name:
        return name.replace("left", "right")
    if "right" in name:
        return name.replace("right", "left")
    return name


def mirror_clips(anims, names):
    """Mirror these clips left for right (rotations (x, -y, -z), positions (-x, y, z), left and right bones swapped):
    a one-armed fighter strikes with the arm she has."""
    for a in anims:
        if a.name not in names:
            continue
        new = {}
        for b, chs in a.data.items():
            mb = _swap(b) if a.model.has(_swap(b)) else b
            out = {}
            for ch, keys in chs.items():
                kk = {}
                for t, (v, e) in keys.items():
                    if ch == ROT:
                        v = (v[0], -v[1], -v[2])
                    elif ch == POS:
                        v = (-v[0], v[1], v[2])
                    kk[t] = (v, e)
                out[ch] = kk
            new[mb] = out
        a.data = new
    return anims


def replace_clip(m, anims, name, kind, L, loop, fn):
    """Swap a standard clip for an NPC's own (fn(t) -> pose dict), with the same secondary motion and scaling."""
    new = clip(m, name, L, loop, finish(m, fn, kind, L, loop))
    return [new if a.name == name else a for a in anims] + ([] if any(a.name == name for a in anims) else [new])


def d_star5(col, glow=False, cx=None, cy=None, r=None):
    """Decal: a five-pointed star outline (the Quincy cross) centred on a face."""
    import math

    def fn(fc):
        x0 = fc.w / 2.0 if cx is None else cx
        y0 = fc.h / 2.0 if cy is None else cy
        R = (min(fc.w, fc.h) / 2.0 - 0.5) if r is None else r
        pts = [(x0 + R * math.sin(2 * math.pi * k / 5), y0 - R * math.cos(2 * math.pi * k / 5)) for k in range(5)]
        for k in range(5):
            (ax, ay), (bx, by) = pts[k], pts[(k + 2) % 5]
            n = int(max(abs(bx - ax), abs(by - ay)) * 2) + 1
            for i in range(n + 1):
                t = i / n
                fc.px(int(ax + (bx - ax) * t), int(ay + (by - ay) * t), col, glow)
    return fn


def d_glow_fill(col):
    def fn(fc):
        for y in range(fc.h):
            for x in range(fc.w):
                fc.px(x, y, col, glow=True)
    return fn
