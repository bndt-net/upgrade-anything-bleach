"""Reusable body parts and rigs built on geo.py.

Standard bone names (the Creature Engineer relies on these):
  every model : root
  biped-like  : body, head, jaw, arm_left, arm_left_lower, arm_right, arm_right_lower,
                leg_left, leg_left_lower, leg_right, leg_right_lower, cero (empty marker bone)
  extras      : tail_1..n, hair_<x>_1..n, cloak_<x>_1..n, wing_left(+_outer), wing_right(+_outer), blade ...
"""
from geo import Mat, rgb, mix

MASK = Mat("#e9e5d8", light="#fbf9f1", dark="#c2bcae", edge="#837c72", style="bone", noise=0.04)
HOLE = Mat("#140a1a", dark="#3a2a3a", style="hole")
BLACK = Mat("#0c0a0e", style="flat")
TEETH = Mat("#f4f1e6", light="#ffffff", dark="#cfc8b8", edge="#8f877a", style="smooth", noise=0.02)


# ----------------------------------------------------------------------------- decals
def d_eyes(cx_l, cx_r, cy, rx, ry, col="#050307", iris=None, iris_r=0.45, glow=False, slant=0.0):
    """Two eye sockets on a face. Coordinates are fractions of the face; iris drawn as a pixel cluster."""
    def fn(fc):
        for i, cx in enumerate((cx_l, cx_r)):
            fc.ellipse(cx, cy + (slant if i == 0 else -slant) * 0, rx, ry, col)
            if iris:
                fc.ellipse(cx, cy, rx * iris_r, ry * iris_r, iris, glow=glow)
    return fn


def d_teeth(y0, y1, n=6, x0=0.06, x1=0.94, gap="#140a12", tooth="#f6f3ea", jag=True, both=False):
    """A dark mouth band with a row of pointed teeth hanging down (and pointing up if both)."""
    def fn(fc):
        ya, yb = fc.fy(y0), fc.fy(y1)
        xa, xb = fc.fx(x0), fc.fx(x1)
        fc.rect(xa, ya, xb, yb, gap)
        span = max(1, xb - xa + 1)
        tw = max(1, span // max(1, n))
        hgt = yb - ya + 1
        for k in range(n):
            tx = xa + k * tw
            for j in range(tw):
                depth = hgt // 2 + 1 if not jag else max(1, int((1 - abs(j - (tw - 1) / 2) / max(1, tw / 2)) * (hgt * 0.6)) + 1)
                for dy in range(min(depth, hgt)):
                    fc.px(tx + j, ya + dy, tooth)
                if both:
                    for dy in range(min(depth - 1, hgt // 2)):
                        fc.px(tx + j, yb - dy, tooth)
    return fn


def d_vstripes(xs, y0, y1, w, col):
    def fn(fc):
        for x in xs:
            fc.frect(x - w / 2, y0, x + w / 2, y1, col)
    return fn


def d_rect(x0, y0, x1, y1, col, glow=False):
    def fn(fc):
        fc.frect(x0, y0, x1, y1, col, glow)
    return fn


def d_ellipse(cx, cy, rx, ry, col, glow=False):
    def fn(fc):
        fc.ellipse(cx, cy, rx, ry, col, glow)
    return fn


def d_line(x0, y0, x1, y1, col, glow=False):
    def fn(fc):
        fc.fline(x0, y0, x1, y1, col, glow)
    return fn


def d_fill(col, glow=False):
    def fn(fc):
        fc.rect(0, 0, fc.w - 1, fc.h - 1, col, glow)
    return fn


def d_many(*fns):
    def fn(fc):
        for f in fns:
            f(fc)
    return fn


# ----------------------------------------------------------------------------- limbs
def limb(m, name, parent, pivot, upper, lower, w, d, mat, lower_w=None, lower_d=None, lower_mat=None,
         z_off=0.0, lower_z_off=0.0, rot=None, lower_rot=None, inflate_upper=0.0):
    """Two-segment limb hanging down from `pivot`. Returns (upper_bone, lower_bone)."""
    px, py, pz = pivot
    ub = m.bone(name, parent, pivot, rot)
    ub.cube((w, upper + 0.4, d), tc=(px, py + 0.2, pz + z_off), mat=mat)
    lw = lower_w if lower_w is not None else w * 0.85
    ld = lower_d if lower_d is not None else d * 0.85
    lb = m.bone(name + "_lower", name, (px, py - upper, pz + z_off), lower_rot)
    lb.cube((lw, lower, ld), tc=(px, py - upper, pz + z_off + lower_z_off), mat=lower_mat or mat)
    return ub, lb


def claws(bone, base, n, length, mat, spread=1.0, thick=0.6, down=True, forward=0.0, zdir=-1):
    """Row of thin claw cubes along X centred on base=(x,y,z); hanging down (down=True) or forward."""
    bx, by, bz = base
    out = []
    for i in range(n):
        x = bx + (i - (n - 1) / 2) * spread
        if down:
            c = bone.cube((thick, length, thick), tc=(x, by, bz), mat=mat,
                          rot=(-forward, 0, 0) if forward else None, piv=(x, by, bz))
        else:
            c = bone.cube((thick, thick, length), o=(x - thick / 2, by - thick / 2, bz if zdir > 0 else bz - length),
                          mat=mat)
        out.append(c)
    return out


def hole(bone, center, size, face="north", rim_mat=None, rim=0.5, depth=0.3):
    """A Hollow hole: black recessed panel with a raised rim, on the given face plane.
    center = point on the body surface."""
    cx, cy, cz = center
    w, h = size
    if face in ("north", "south"):
        sgn = -1 if face == "north" else 1
        bone.cube((w, h, depth), c=(cx, cy, cz + sgn * (depth / 2 - 0.05)), mat=HOLE, hide=("south" if sgn < 0 else "north",))
        if rim_mat is not None:
            t = rim
            z = cz + sgn * (depth / 2 + 0.05)
            bone.cube((w + 2 * t, t, depth + 0.2), c=(cx, cy + h / 2 + t / 2, z), mat=rim_mat)
            bone.cube((w + 2 * t, t, depth + 0.2), c=(cx, cy - h / 2 - t / 2, z), mat=rim_mat)
            bone.cube((t, h, depth + 0.2), c=(cx - w / 2 - t / 2, cy, z), mat=rim_mat)
            bone.cube((t, h, depth + 0.2), c=(cx + w / 2 + t / 2, cy, z), mat=rim_mat)
    elif face in ("east", "west"):   # east = -X side, west = +X side
        sgn = -1 if face == "east" else 1
        bone.cube((depth, h, w), c=(cx + sgn * (depth / 2 - 0.05), cy, cz), mat=HOLE)
        if rim_mat is not None:
            t = rim
            x = cx + sgn * (depth / 2 + 0.05)
            bone.cube((depth + 0.2, t, w + 2 * t), c=(x, cy + h / 2 + t / 2, cz), mat=rim_mat)
            bone.cube((depth + 0.2, t, w + 2 * t), c=(x, cy - h / 2 - t / 2, cz), mat=rim_mat)
            bone.cube((depth + 0.2, h, t), c=(x, cy, cz - w / 2 - t / 2), mat=rim_mat)
            bone.cube((depth + 0.2, h, t), c=(x, cy, cz + w / 2 + t / 2), mat=rim_mat)
    elif face == "up":
        bone.cube((w, depth, h), c=(cx, cy + depth / 2 - 0.05, cz), mat=HOLE)
        if rim_mat is not None:
            t = rim
            y = cy + depth / 2 + 0.05
            bone.cube((w + 2 * t, depth + 0.2, t), c=(cx, y, cz - h / 2 - t / 2), mat=rim_mat)
            bone.cube((w + 2 * t, depth + 0.2, t), c=(cx, y, cz + h / 2 + t / 2), mat=rim_mat)
            bone.cube((t, depth + 0.2, h), c=(cx - w / 2 - t / 2, y, cz), mat=rim_mat)
            bone.cube((t, depth + 0.2, h), c=(cx + w / 2 + t / 2, y, cz), mat=rim_mat)


AXES = {"-y": (0, -1, 0), "+y": (0, 1, 0), "+z": (0, 0, 1), "-z": (0, 0, -1), "+x": (1, 0, 0), "-x": (-1, 0, 0)}


def chain(m, prefix, parent, start, seg_len, n, size0, size1, mat, axis="-y", rot0=None, curl=None, mats=None,
          overlap=0.3):
    """Chain of bones <prefix>_1..n laid straight along `axis` from `start` (in rest space), one cube each.
    size0/size1 = (w, d) cross-section at the start/end. rot0 = bind rotation of the first bone (orients the
    whole chain); curl = bind rotation added on every following bone (curls it)."""
    d = AXES[axis]
    x, y, z = start
    par = parent
    bones = []
    for i in range(n):
        f = i / max(1, n - 1)
        w = size0[0] + (size1[0] - size0[0]) * f
        dd = size0[1] + (size1[1] - size0[1]) * f
        name = "%s_%d" % (prefix, i + 1)
        rot = rot0 if i == 0 else curl
        b = m.bone(name, par, (x, y, z), rot)
        mt = mats[i % len(mats)] if mats else mat
        ex, ey, ez = x + d[0] * seg_len, y + d[1] * seg_len, z + d[2] * seg_len
        c = ((x + ex) / 2, (y + ey) / 2, (z + ez) / 2)
        L = seg_len + overlap
        if d[1]:
            size = (w, L, dd)
        elif d[2]:
            size = (w, dd, L)
        else:
            size = (L, dd, w)
        b.cube(size, c=c, mat=mt)
        bones.append(b)
        par = name
        x, y, z = ex, ey, ez
    return bones


def chain_end(m, prefix, n, seg_len, start, axis):
    d = AXES[axis]
    return tuple(start[i] + d[i] * seg_len * n for i in range(3))


def cero_marker(m, parent, pos):
    """Empty bone the Creature Engineer can use as the Cero / projectile origin, plus a locator."""
    b = m.bone("cero", parent, pos)
    m.bones[parent].locator("cero_origin", pos)
    return b


# ----------------------------------------------------------------------------- humanoid rig
def humanoid(m, H, mats, shoulder_w=9.0, hip_w=6.0, torso_d=4.0, head=(6, 6, 6), arm_w=2.4, leg_w=2.8,
             leg_frac=0.47, arm_len=None, neck=0.8, chest_frac=0.55, waist_w=None, foot=True, hand=True,
             lower_leg_mat=None, lower_arm_mat=None, hand_mat=None, foot_mat=None):
    """Human-proportioned biped (Vasto Lordes, Shawlong, the Plus). mats: dict with body/limb/head keys."""
    hip_y = H * leg_frac
    head_h = head[1]
    shoulder_y = H - head_h - neck
    torso_h = shoulder_y - hip_y
    arm_len = arm_len or torso_h * 1.05 + 1.5
    body = m.bone("body", "root", (0, hip_y, 0))
    wst = waist_w or hip_w * 0.95
    # pelvis, waist, chest
    body.cube((hip_w, torso_h * 0.28, torso_d * 0.95), bc=(0, hip_y - 0.5, 0), mat=mats["hip"])
    body.cube((wst, torso_h * 0.3, torso_d * 0.85), bc=(0, hip_y + torso_h * 0.25 - 0.5, 0), mat=mats["body"])
    body.cube((shoulder_w * 0.82, torso_h * chest_frac, torso_d), tc=(0, shoulder_y + 0.2, 0), mat=mats["chest"])
    body.cube((shoulder_w, 1.6, torso_d * 0.9), tc=(0, shoulder_y + 0.3, 0), mat=mats["chest"])
    headb = m.bone("head", "body", (0, shoulder_y, 0))
    headb.cube((head[0] * 0.42, neck + 0.8, head[2] * 0.42), bc=(0, shoulder_y - 0.4, 0), mat=mats.get("neck", mats["body"]))
    hb = headb.cube(head, bc=(0, shoulder_y + neck, -0.2), mat=mats["head"])
    ax = shoulder_w / 2 + arm_w / 2 - 0.2
    up = arm_len * 0.5
    lo = arm_len * 0.5
    al = limb(m, "arm_left", "body", (ax, shoulder_y - 0.6, 0), up, lo, arm_w, arm_w, mats["limb"],
              lower_mat=lower_arm_mat)
    ar = limb(m, "arm_right", "body", (-ax, shoulder_y - 0.6, 0), up, lo, arm_w, arm_w, mats["limb"],
              lower_mat=lower_arm_mat)
    if hand:
        for side, sgn in (("left", 1), ("right", -1)):
            lb = m.bones["arm_%s_lower" % side]
            lb.cube((arm_w * 0.8, 1.6, arm_w * 0.9), tc=(sgn * ax, shoulder_y - 0.6 - arm_len + 0.2, 0),
                    mat=hand_mat or mats["limb"])
    lx = hip_w / 2 - leg_w / 2 + 0.1
    ul = hip_y * 0.5
    ll = hip_y * 0.5
    limb(m, "leg_left", "root", (lx, hip_y, 0), ul, ll, leg_w, leg_w, mats["limb"], lower_mat=lower_leg_mat)
    limb(m, "leg_right", "root", (-lx, hip_y, 0), ul, ll, leg_w, leg_w, mats["limb"], lower_mat=lower_leg_mat)
    if foot:
        for side, sgn in (("left", 1), ("right", -1)):
            lb = m.bones["leg_%s_lower" % side]
            lb.cube((leg_w * 0.95, 1.2, leg_w * 1.5), bc=(sgn * lx, 0, -leg_w * 0.35), mat=foot_mat or mats["limb"])
    return {"hip_y": hip_y, "shoulder_y": shoulder_y, "head_y": shoulder_y + neck, "head": hb, "ax": ax,
            "lx": lx, "arm_len": arm_len, "torso_d": torso_d}


def d_scallop(n=3, depth=0.35, flip=False):
    """Cut bat-wing scallops out of the bottom edge (transparent texels; GeckoLib renders cutout)."""
    import math as _m

    def fn(fc):
        seg = fc.w / float(n)
        for x in range(fc.w):
            xx = (fc.w - 1 - x) if flip else x
            ph = (xx + 0.5) / seg % 1.0
            cut = depth * fc.h * _m.sin(_m.pi * ph)
            for y in range(fc.h):
                if y > fc.h - 1 - cut:
                    fc.clear(x, y)
    return fn


def d_jagged(depth=0.4, seed=0, period=2):
    """Ragged fur / cloth fringe along the bottom edge (transparent cut-outs)."""
    from geo import h01

    def fn(fc):
        for x in range(fc.w):
            k = (x // period)
            cut = int(round(depth * fc.h * (0.35 + 0.65 * h01(seed, k))))
            if (x // period) % 2 == 0:
                cut = cut // 2
            for y in range(fc.h - cut, fc.h):
                fc.clear(x, y)
    return fn


def d_spots(n, col, seed=0, size=(1, 2)):
    from geo import h01

    def fn(fc):
        for i in range(n):
            x = int(h01(seed, i, "x", fc.face) * fc.w)
            y = int(h01(seed, i, "y", fc.face) * fc.h)
            s = size[0] + int(h01(seed, i, "s") * (size[1] - size[0] + 1))
            for dx in range(s):
                for dy in range(max(1, s - 1)):
                    fc.px(x + dx, y + dy, col)
    return fn


def d_grin(y_mid, half_w=0.46, curve=0.16, open_=0.16, n=9, gap="#160a0c", tooth="#f6f3ea"):
    """Wide curved grin (corners turned up) with interlocking pointed teeth."""
    import math as _m

    def fn(fc):
        W, H = fc.w, fc.h
        cx = (W - 1) / 2.0
        tw = max(2, int(round(2 * half_w * W / n)))
        for x in range(W):
            u = (x - cx) / (half_w * W)
            if abs(u) > 1:
                continue
            mid = (y_mid - curve * (u * u)) * (H - 1)
            half = open_ * H * (1 - 0.65 * u * u) / 2 + 0.5
            y0, y1 = int(round(mid - half)), int(round(mid + half))
            for y in range(y0, y1 + 1):
                fc.px(x, y, gap)
            k = (x - int(cx - half_w * W)) % tw
            tip = 1 - abs(k - (tw - 1) / 2) / (tw / 2.0)
            hgt = int(round((y1 - y0 + 1) * 0.55 * tip))
            for dy in range(hgt):
                fc.px(x, y0 + dy, tooth)
            k2 = (x - int(cx - half_w * W) + tw // 2) % tw
            tip2 = 1 - abs(k2 - (tw - 1) / 2) / (tw / 2.0)
            hgt2 = int(round((y1 - y0 + 1) * 0.5 * tip2))
            for dy in range(hgt2):
                fc.px(x, y1 - dy, tooth)
            fc.px(x, y0 - 1, 1)
            fc.px(x, y1 + 1, 1)
    return fn


def seg(bone, p0, p1, w, h=None, mat=None, dens=1.0, decal=None, overlap=0.0):
    """Cube spanning p0 -> p1 (w x h cross-section), rotated to follow the segment.
    Uses the file-space convention: a cube's -Z axis maps to (-cos rx sin ry, -sin rx, -cos rx cos ry)."""
    import math as _m
    h = w if h is None else h
    dx, dy, dz = (p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2])
    L = _m.sqrt(dx * dx + dy * dy + dz * dz)
    ux, uy, uz = dx / L, dy / L, dz / L
    rx = -_m.degrees(_m.asin(max(-1, min(1, uy))))
    ry = _m.degrees(_m.atan2(-ux, -uz))
    c = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2)
    cb = bone.cube((w, h, L + overlap), c=c, mat=mat, rot=(round(rx, 3), round(ry, 3), 0), piv=c, dens=dens)
    if decal:
        cb.decal(*decal)
    return cb


def polyline(bone, pts, widths, mat, dens=1.0, overlap=0.4, tip_mat=None):
    """Tapered curved piece (horn, antler, claw) through the given points."""
    out = []
    for i in range(len(pts) - 1):
        w = widths[min(i, len(widths) - 1)]
        mt = tip_mat if (tip_mat is not None and i == len(pts) - 2) else mat
        out.append(seg(bone, pts[i], pts[i + 1], w, w, mt, dens=dens, overlap=overlap))
    return out


def hand(bone, x, y, z, sgn, mat, claw_mat=None, w=1.8, finger=1.7, claw=0.7, point=False, fw=0.45):
    """Articulated-looking hand hanging below y: palm, four fingers (front to back), thumb, optional claws.
    point=True extends the index (front) finger - Ulquiorra's Cero pose."""
    bone.cube((w * 0.72, 1.5, w), tc=(x, y, z), mat=mat)
    fy = y - 1.4
    for i in range(4):
        fz = z - w / 2 + fw / 2 + 0.05 + i * (w - fw - 0.1) / 3
        L = finger * (1.0 if i in (1, 2) else 0.82)
        if point and i == 0:
            L = finger * 1.9
        bone.cube((fw, L, fw), tc=(x + sgn * 0.1, fy, fz), mat=mat)
        if claw_mat is not None:
            bone.cube((fw * 0.8, claw, fw * 0.8), tc=(x + sgn * 0.1, fy - L + 0.05, fz - 0.05), mat=claw_mat)
    tz = z - w / 2 - 0.15
    bone.cube((fw, 1.3, fw), tc=(x - sgn * 0.45, y - 0.4, tz), mat=mat, rot=(-30, 0, 0), piv=(x - sgn * 0.45, y - 0.4, tz))
    return fy


def fur_band(bone, c, size, mat, depth=0.5, seed=0):
    """Ring of fur (one cube, ragged bottom edge on all sides)."""
    cb = bone.cube(size, c=c, mat=mat, hide=())
    cb.decal("sides", d_jagged(depth, seed=seed))
    return cb


def rounded(bone, bc, size, mat, r, top=True, **kw):
    """Box with chamfered vertical edges (and top edges): two crossed cubes plus a smaller cap.
    bc = bottom-centre. Returns the list of cubes."""
    x, y, z = bc
    sx, sy, sz = size
    h = sy - (r if top else 0)
    out = [bone.cube((sx, h, sz - 2 * r), bc=(x, y, z), mat=mat, **kw),
           bone.cube((sx - 2 * r, h, sz), bc=(x, y, z), mat=mat, **kw)]
    if top:
        out.append(bone.cube((sx - 2 * r, r, sz - 2 * r), bc=(x, y + h, z), mat=mat, **kw))
    return out
