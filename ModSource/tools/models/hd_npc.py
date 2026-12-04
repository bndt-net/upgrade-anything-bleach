"""High-detail repaint of the player-shaped NPCs (npcs/humanoid.py), in the way hd_paint.py repaints the Hollows.

Usage:  python ModSource/tools/models/hd_npc.py [ids] [--k 4]      previews only: tools/preview/hd/<id>.png
        python ModSource/tools/models/hd_npc.py --sheet [ids]      tools/preview/hd/_npc_before_after.png
The textures in the mod are written by npcs/generate_npcs.py: NpcModel.paint() calls factor() and paint() here.

Same idea as hd_paint.py (it supplies the noise, the boxes in model space, the occlusion and the ramp blend):
the UV layout and the model file stay as they are, every face is painted K times finer, light and shadow are
worked out in model space and the surface patterns are hard-edged. What is different for characters:
  * an NPC texture is a 64x64 player skin plus box-UV packed gear. The skin is painted region by region
    (Skin.fill, shade), so the Skin remembers which material lies under every texel (Skin.lab) and what the
    shading alone put there (Skin.sh). Regions are repainted from their material; whatever differs from the
    shading alone was drawn by the NPC's script (eyes, collars, stripes) and is laid back on top, clean.
  * regions and drawings are enlarged with rounded outlines, colour by colour (upscale_labels), never blended.
  * patterns suit clothes and people: cloth hangs in folds with a dark crease and a lit lip and ends in a
    stitched hem, hair runs in strands along each lock, skin is flat with hard shadow bands (no dither, no
    grain: a face stays clean), bone keeps the cracks of the Hollow masks, blades get a temper line.
  * patterns are looked up in each cube's own unscaled space, so they follow a tilted lock or lapel and keep
    their texel size on a giant (Jidanbo) or a child-sized head.
Deterministic.
"""
import os
import sys
import zlib

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import geo  # noqa: E402
import hd_paint as hd  # noqa: E402

# ----------------------------------------------------------------------------- tuning
K_NPC = 4                 # texels per skin texel (a 64x64 skin becomes 256x256)
PUNCH = 1.6               # strength of the surface patterns
AO_SCALE = 0.9            # share of hd_paint.AO_STRENGTH used on characters
HEM_BAND = 0.55           # width of a hem in model pixels
SKIP = set()              # NPC ids left to the normal painter

# per style: blotch / chunk / grain = the three sizes of mottling, hue = share of hd.HUE_SWING, step = tone
# snap in ramp steps, dither = ordered dither between snapped tones, grad = light-to-dark run down a side face,
# curve = darkening toward the left and right edge of a side face, ao = share of the occlusion shadow
STYLE = {
    "skin": dict(blotch=0.0, chunk=0.0, grain=0.0, hue=0.0, step=0.5, dither=None, grad=0.0, curve=0.34,
                 hgrad=0.03, ao=1.1, edge=0.0),
    "cloth": dict(blotch=0.0, chunk=0.0, grain=0.0, hue=0.0, step=0.25, dither="twill", grad=0.09, curve=0.10,
                  hgrad=0.12, ao=1.0, edge=0.7),
    "hair": dict(blotch=0.0, chunk=0.0, grain=0.0, hue=0.0, step=0.25, dither="strand", grad=0.14, curve=0.10,
                 hgrad=0.08, ao=0.9, edge=0.5),
    "bone": dict(blotch=0.04, chunk=0.03, grain=0.012, hue=0.4, step=0.25, dither="bayer", grad=0.12, curve=0.10,
                 hgrad=0.10, ao=1.0, edge=1.0),
    "smooth": dict(blotch=0.0, chunk=0.0, grain=0.0, hue=0.0, step=0.25, dither="soft", grad=0.12, curve=0.12,
                   hgrad=0.10, ao=1.0, edge=1.0),
}
STYLE["pleat"] = STYLE["knit"] = STYLE["straw"] = STYLE["membrane"] = STYLE["cloth"]
STYLE["fur"] = STYLE["hair"]
STYLE["plate"] = STYLE["wood"] = STYLE["metal"] = STYLE["blade"] = STYLE["smooth"]
# Dither between two snapped tones. Scattered speckle on a big white coat reads as dirt, so each material is
# dithered with its own figure: cloth in the diagonal of a twill weave, hair strand by strand, smooth things
# only in a narrow strip where two tones meet.
TWILL4 = (np.array([[(x + y) % 4 for x in range(4)] for y in range(4)]) + 0.5) / 4.0
CLOTH = ("cloth", "pleat", "knit", "membrane")


# ----------------------------------------------------------------------------- enlarging without blending
def upscale_labels(lab, K):
    """Integer label image K times larger; every label's region gets rounded instead of stair-stepped outlines.
    Regions that reach the border of the image run straight on to it."""
    ids = np.unique(lab)
    h, w = lab.shape
    if len(ids) == 1:
        return np.full((h * K, w * K), ids[0], dtype=lab.dtype)
    pad = np.pad(lab, 1, mode="edge")
    best = np.full((h * K, w * K), -1.0)
    out = np.zeros((h * K, w * K), dtype=lab.dtype)
    for i in ids:
        ind = Image.fromarray(((pad == i) * 255).astype(np.uint8), "L")
        big = np.asarray(ind.resize((pad.shape[1] * K, pad.shape[0] * K), Image.BICUBIC), dtype=np.float64)[K:-K, K:-K]
        win = big > best
        out[win] = i
        best[win] = big[win]
    return out


def pack_rgba(a):
    a = a.astype(np.int64)
    return a[..., 0] | (a[..., 1] << 8) | (a[..., 2] << 16) | (a[..., 3] << 24)


def unpack_rgba(code):
    return np.stack([(code >> s) & 255 for s in (0, 8, 16, 24)], axis=-1).astype(np.uint8)


# ----------------------------------------------------------------------------- which way a surface runs
def flow(box, style, face, rot):
    """Scale of the pattern coordinates along the cube's own x, y, z: (across, along) -> one value per axis.
    Folds and strands run down, along a long thin cube (a lock, a lapel, a blade), or round a flat band (a sash)."""
    half = box.half
    order = np.argsort(half)
    long_, mid = half[order[2]], half[order[1]]
    if style in CLOTH + ("smooth",) and not rot and half[1] < 0.5 * min(half[0], half[2]) and half[0] > 3.0             and half[2] > 1.5:
        return "band", 1                 # goes round the body: a sash, a collar over the shoulders
    if style in CLOTH and not rot:
        return "axis", 1                 # a panel of a garment, however it was cut into cubes: it hangs
    if mid < 1e-6 or long_ / max(mid, 1e-6) >= 2.0:
        return "axis", int(order[2])
    return "axis", 1


def aniso(q, fl, across, along):
    kind, ax = fl
    s = [across, across, across]
    if kind == "axis":
        s[ax] = along
    else:               # band: the pattern is stretched round the body, fine in height
        s = [along, across, along]
    return q * np.array(s, dtype=np.float64)


# ----------------------------------------------------------------------------- surface patterns
def pattern(style, q, fl, seed, mat, box, face):
    """Tone offset at pattern coordinates q (cube space, unscaled model pixels). Hard-edged throughout."""
    b3 = mat.base
    lum = (b3[0] * 0.3 + b3[1] * 0.59 + b3[2] * 0.11) / 255.0
    # A dark line hardly shows on black cloth or black hair and a light one hardly on white, so the weight goes
    # to the lit side on dark materials and to the dark side on light ones.
    dk, lt = 0.5 + 0.9 * lum, 0.6 + 1.3 * (1.0 - lum)
    if style in ("cloth", "membrane"):
        # a fold: one dark crease, a lit lip on its upper side, a soft shadow on the other
        n = hd.vnoise(aniso(q, fl, 0.66, 0.045), 1.0, seed)
        where = hd.vnoise(aniso(q, fl, 0.22, 0.05), 1.0, seed + 4) > -0.6        # folds come in groups
        dv = -0.30 * dk * hd.line(n, 0.075) * where
        dv = dv + 0.10 * lt * ((n > 0.075) & (n < 0.22)) * where
        dv = dv - 0.07 * ((n < -0.075) & (n > -0.36)) * where
        deep = hd.vnoise(aniso(q, fl, 0.36, 0.035), 1.0, seed + 7)               # broad hanging folds
        dv = dv - 0.07 * (deep < -0.5) + 0.06 * (deep > 0.58)
        if face == "south" and fl == ("axis", 1) and box.half[0] > 3.0:          # the seam down the middle of a back
            x = q[..., 0] - box_mid(None, q, 0)
            dv = np.where(np.abs(x) < 0.13, -0.26 * dk, np.where((x > 0.13) & (x < 0.4), 0.07 * lt, dv))
        return dv
    if style in ("hair", "fur"):
        S = strand_coords(q, fl, face, style)
        fade = 1.0
        if isinstance(S, tuple):
            S, fade = S
        n = hd.vnoise(S, 1.0, seed)
        dv = -0.17 * dk * (n < -0.38) + 0.12 * lt * (n > 0.44)                   # dark gaps, light locks
        dv = dv + 0.13 * lt * hd.line(hd.vnoise(S * 0.83, 1.0, seed + 2), 0.07)  # single lit strands
        dv = dv - 0.12 * dk * hd.line(hd.vnoise(S * 1.21, 1.0, seed + 3), 0.06)  # and dark ones
        return dv * fade
    if style == "bone":
        return 0.5 * hd.detail("bone", q, seed, mat)
    if style == "pleat":                 # hakama: pressed pleats at even steps, a few loose folds between them
        s = q[..., 0] if face in ("north", "south", "up", "down") else q[..., 2]
        ph = np.mod(s / 1.34 + 0.13, 1.0)
        dv = -0.30 * dk * (ph < 0.19) + 0.10 * lt * ((ph >= 0.19) & (ph < 0.42)) - 0.06 * (ph > 0.8)
        n = hd.vnoise(aniso(q, fl, 0.45, 0.04), 1.0, seed + 5)
        return dv - 0.08 * (n < -0.45) + 0.05 * (n > 0.55)
    if style == "knit":
        rib = np.mod((q[..., 0] + q[..., 2]) * 2.0, 1.0) < 0.3
        row = (np.floor(q[..., 1] * 2.0).astype(np.int64) % 2) == 0
        return -0.10 * rib + 0.05 * (row & ~rib)
    if style == "straw":
        A = aniso(q, fl, 2.0, 0.5)
        kind, ax = fl
        t = A[..., ax if kind == "axis" else 1]
        o = [i for i in range(3) if i != (ax if kind == "axis" else 1)]
        row = np.floor((A[..., o[0]] + A[..., o[1]])).astype(np.int64)
        ph = np.mod(t + 0.5 * (row % 2), 1.0)
        return -0.16 * (np.mod(A[..., o[0]] + A[..., o[1]], 1.0) < 0.25) - 0.10 * (ph < 0.2) + 0.05 * (ph > 0.6)
    if style == "wood":
        n = hd.vnoise(aniso(q, fl, 1.7, 0.11), 1.0, seed)
        return -0.17 * hd.line(n, 0.06) + 0.06 * ((n > 0.06) & (n < 0.16)) - 0.06 * (n < -0.55)
    if style == "metal":
        n = hd.vnoise(aniso(q, fl, 2.4, 0.08), 1.0, seed)
        return 0.14 * (n > 0.5) - 0.09 * (n < -0.5)
    if style == "plate":
        kind, ax = fl
        ph = np.mod(q[..., ax if kind == "axis" else 1], 2.0)
        return -0.19 * (ph < 0.25) + 0.08 * ((ph >= 0.25) & (ph < 0.55))
    return 0.0          # skin, smooth, blade: clean


def strand_coords(q, fl, face, style):
    """Coordinates in which hair is long thin cells: along the lock, or out from the whorl on top of a crown
    (then also how far the pattern is faded in toward the whorl, where the strands would be thinner than a texel)."""
    along = 0.11 if style == "hair" else 0.4
    if fl == ("axis", 1) and face == "up":
        x, z = q[..., 0] - box_mid(None, q, 0), q[..., 2] - box_mid(None, q, 2) - 0.8
        r = np.hypot(x, z)
        a = np.arctan2(z, x)
        return np.stack([4.6 * np.cos(a), along * r, 4.6 * np.sin(a)], axis=-1), hd.smooth(0.8, 1.8, r)
    return aniso(q, fl, 1.55, along)


def dark_weight(mat):
    """A material made without its own ramp (geo.Mat's default) has a much darker `dark` and `edge` than the
    hand-set ramps of the uniforms, so the same shadow would turn a pale coat grey. Weigh a light material's
    shadows by how far its ramp drops from base to dark (a drop of 17 % counts as 1)."""
    lum = [c[0] * 0.3 + c[1] * 0.59 + c[2] * 0.11 for c in (mat.base, mat.dark)]
    if lum[0] < 90:
        return 1.0
    drop = (lum[0] - lum[1]) / lum[0]
    return float(np.clip(0.17 / max(drop, 1e-3), 0.45, 1.25))


def box_mid(box, q, axis):
    """Middle of the face's pattern coordinates along an axis (a crown's whorl sits over the head's middle)."""
    return 0.5 * (float(q[..., axis].min()) + float(q[..., axis].max()))


def blade_tone(q, fl, face, H, W, seed):
    """A sword blade seen from the side: dark back, a hard light line under it, the wavy temper line and a
    bright edge. The edge is the lower side of the face (the scripts paint it there)."""
    fy = ((np.arange(H) + 0.5) / H)[:, None]
    run = q[..., fl[1]]
    wave = 0.07 * np.sin(run * 2.4 + (seed % 13)) + 0.05 * np.sin(run * 5.1 + (seed % 5))
    dv = np.zeros((H, W))
    dv = dv - 0.20 * (fy < 0.18)                                                 # the back of the blade
    dv = dv + 0.22 * ((fy >= 0.18) & (fy < 0.34))                                # light line along the ridge
    dv = dv - 0.10 * ((fy >= 0.34) & (fy < 0.62 + wave))                         # the flat
    dv = dv + 0.26 * (fy >= 0.62 + wave)                                         # tempered edge
    return dv


# ----------------------------------------------------------------------------- one material on one face
def material_rgb(ctx, c, box, face, N, P, q, ao, mat, style, W, H, free):
    K = ctx["K"]
    st = STYLE.get(style, STYLE["smooth"])
    key = "%s/%s" % (style, mat.base)
    seed = zlib.crc32(("%s/%s" % (ctx["id"], key)).encode())
    fseed = "%s/%d/%s/%s" % (ctx["id"], ctx["ci"], face, key)
    model_h = ctx["model_h"]
    ys, xs = np.mgrid[0:H, 0:W]
    if style == "skin":
        tone = 0.60 + 0.10 * max(N[1], 0.0) + 0.22 * min(N[1], 0.0) - 0.04 * N[2] + 0.01 * N[0]
    else:
        tone = 0.63 + 0.19 * max(N[1], 0.0) + 0.30 * min(N[1], 0.0) - 0.05 * N[2] + 0.02 * N[0] \
            - 0.015 * (1.0 - abs(N[1]))
    val = np.full((H, W), tone)
    val += st["hgrad"] * (P[..., 1] / model_h - 0.5)
    val -= hd.GROUND_SHADE * np.clip(1.0 - P[..., 1] / (0.10 * model_h), 0.0, 1.0)
    fl = flow(box, style, face, bool(c.rot and any(c.rot)))
    side = abs(N[1]) < 0.7
    if side and H >= 2 * K:
        fx = (np.arange(W) + 0.5) / W
        fy = (np.arange(H) + 0.5) / H
        val -= 0.5 * st["curve"] * (np.abs(2 * fx - 1) ** 3)[None, :]
        val += st["grad"] * (0.5 - fy)[:, None]
        tl_, _, bl_ = [np.array(p, dtype=float) for p in box.corners(face)]
        span = float(np.linalg.norm(box.M[:3, :3] @ (bl_ - tl_)))
        if st["edge"] and span > 2.5 * hd.EDGE_WIDTH:
            dist = fy * span
            bare = np.clip(1.0 - 2.0 * ao, 0.0, 1.0)
            val += st["edge"] * hd.EDGE_LIGHT * bare * np.clip(1.0 - dist / hd.EDGE_WIDTH, 0.0, 1.0)[:, None]
            val -= st["edge"] * hd.EDGE_DARK * np.clip(1.0 - (span - dist) / hd.EDGE_WIDTH, 0.0, 1.0)[:, None]
        if style in CLOTH and free is not None and span >= 2.5:              # a stitched hem where cloth ends
            nb = max(2, int(round(HEM_BAND * H / span)))
            if H > nb + 3:
                hem = np.zeros((H, W))
                hem[H - nb:, :] = 0.06
                hem[H - nb - 1, :] = -0.22
                hem[H - 1, :] = -0.13
                val += hem * free[None, :]
    val -= hd.AO_STRENGTH * AO_SCALE * st["ao"] * ao
    if st["blotch"]:
        val += st["blotch"] * hd.fbm(q, 1 / 5.0, seed + 31)
    if style == "blade":
        val += blade_tone(q, fl, face, H, W, seed) if side else 0.0
    else:
        pat = PUNCH * pattern(style, q, fl, seed, mat, box, face)
        val += np.where(pat < 0, pat * dark_weight(mat), pat) if isinstance(pat, np.ndarray) else pat
    chunk = 0.0
    if style == "smooth" and fl[0] == "axis" and fl[1] != 1 and N[1] > -0.25 and min(W, H) >= K:
        # a hard light line along a sheath, a grip, a pole
        tl_, tr_, bl_ = [np.array(p, dtype=float) for p in box.corners(face)]
        if int(np.argmax(np.abs(tr_ - tl_))) == fl[1]:
            across = (ys + 0.5) / H
        else:
            across = (xs + 0.5) / W
        val += 0.16 * np.clip(1.0 - 1.5 * ao, 0.0, 1.0) * ((across > 0.2) & (across < 0.2 + max(1.0 / min(W, H), 0.14)))
    if st["chunk"]:
        chunk = geo.noise_grid(fseed + "c", (W + 1) // 2 + 1, (H + 1) // 2 + 1)[ys // 2, xs // 2]
        val += st["chunk"] * chunk
    if st["grain"]:
        val += st["grain"] * geo.noise_grid(fseed + "g", W, H)
    p = val * (2.0 / 0.6) / st["step"]
    d = st["dither"]
    if d == "bayer":
        th = hd.BAYER4[ys % 4, xs % 4]
    elif d == "twill":
        th = TWILL4[ys % 4, xs % 4]
    elif d == "strand":                 # tones change strand by strand
        th = 0.5 + 0.5 * hd.vnoise(strand_coords(q, fl, "side", style) * 1.9, 1.0, seed + 71)
    elif d == "soft":
        th = 0.5 + 0.3 * (hd.BAYER4[ys % 4, xs % 4] - 0.5)
    else:
        th = 0.5
    val = np.floor(p + th) * st["step"] * (0.6 / 2.0)
    rgb = hd.ramp_colour(mat.ramp, val)
    if st["hue"]:
        swing = hd.HUE_SWING * st["hue"]
        rgb = hd.hue_turn(rgb, swing * (hd.vnoise(q, 1 / 4.5, seed + 55) + 0.5 * chunk - 0.5 * ao))
    if style == "skin":
        return rgb
    shade = np.clip((0.6 - val) / 0.45, 0.0, 1.0)[..., None]
    shine = np.clip((val - 0.7) / 0.3, 0.0, 1.0)[..., None]
    if style == "bone":
        return rgb * (1.0 + shade * np.array([0.01, -0.04, -0.12]))
    b3 = np.array(mat.base[:3], dtype=float)
    cool = min(1.0, 0.3 + 2.5 * (b3.max() - b3.min()) / max(1.0, b3.max()))
    return rgb * (1.0 + cool * shade * np.array([-0.08, -0.04, 0.10]) + shine * np.array([0.05, 0.02, -0.04]))


# ----------------------------------------------------------------------------- eyes
def eye_detail(out, code, full, drawn, K):
    """On a face plane (npcs/humanoid.face_plane): give every iris a shaded upper rim, a pupil, a lighter lower
    half and one white glint, and the eye white the shadow of the lid. An iris is a drawn run of one colour
    beside the eye white. Nothing else on the face is touched."""
    import humanoid
    white = int(pack_rgba(np.array(geo.rgb(humanoid.FACE_COLS["w"]), dtype=np.uint8)))
    low = pack_rgba(full)
    h, w = low.shape
    isw = low == white
    if not isw.any():
        return
    lum = full[..., :3].astype(int).sum(axis=-1)
    for y in range(h):                                   # the lid's shadow on the white
        for x in range(w):
            if isw[y, x] and not (y > 0 and isw[y - 1, x]):
                sel = code[y * K, x * K:(x + 1) * K] == white
                out[y * K, x * K:(x + 1) * K][sel, :3] = (out[y * K, x * K:(x + 1) * K][sel, :3] * 0.8).astype(np.uint8)
    seen = np.zeros((h, w), dtype=bool)
    for y in range(h):
        for x in range(w):
            if seen[y, x] or isw[y, x] or not drawn[y, x] or full[y, x, 3] == 0 or lum[y, x] < 110:
                continue
            x0 = x1 = x
            while x0 > 0 and low[y, x0 - 1] == low[y, x]:
                x0 -= 1
            while x1 < w - 1 and low[y, x1 + 1] == low[y, x]:
                x1 += 1
            beside = (x0 > 0 and isw[y, x0 - 1]) or (x1 < w - 1 and isw[y, x1 + 1])
            if not beside or x1 - x0 > 3:
                continue
            y1 = y
            while y1 < h - 1 and (low[y1 + 1, x0:x1 + 1] == low[y, x]).all():
                y1 += 1
            seen[y:y1 + 1, x0:x1 + 1] = True
            X0, X1, Y0, Y1 = x0 * K, (x1 + 1) * K, y * K, (y1 + 1) * K
            R = out[Y0:Y1, X0:X1]
            M = code[Y0:Y1, X0:X1] == low[y, x]
            col = R[..., :3].astype(np.float64)
            yy, xx = np.mgrid[0:Y1 - Y0, 0:X1 - X0]
            new = col.copy()
            new[yy == 0] = col[yy == 0] * 0.6                                    # under the lid
            new[yy == Y1 - Y0 - 1] = np.minimum(255, col[yy == Y1 - Y0 - 1] * 1.2 + 14)   # lit lower rim
            pw = max(2, int(round(0.34 * (X1 - X0))))
            px0 = (X1 - X0 - pw) // 2
            pupil = (xx >= px0) & (xx < px0 + pw) & (yy >= 1) & (yy < Y1 - Y0 - 1)
            new[pupil] = col[pupil] * 0.26
            gl = (yy == 1) & (xx >= max(0, px0 - 1)) & (xx < max(0, px0 - 1) + (1 if Y1 - Y0 <= K else 2))
            new[gl] = 255
            R[M, :3] = np.clip(np.round(new[M]), 0, 255).astype(np.uint8)


# ----------------------------------------------------------------------------- the painter
def free_hem(P, N, occ, self_j):
    """Per column of a side face: 1 where nothing stands just under its lower edge (cloth that hangs free)."""
    Q = P[-1] + np.array([0.0, -0.45, 0.0]) + 0.15 * N
    best = np.full(len(Q), 9.0)
    mid = Q.mean(axis=0)
    span = float(np.linalg.norm(Q - mid, axis=1).max())
    for j, b in enumerate(occ):
        if j != self_j and np.linalg.norm(b.centre - mid) < b.radius + span + 0.5:
            best = np.minimum(best, b.sdf(Q))
    return (best > 0.2).astype(np.float64)


def paint(m, K=K_NPC):
    """m: a packed and painted NpcModel (its 1x texture supplies the script's drawings).
    Returns (texture, glow or None), K times the packed size."""
    import humanoid
    sk = m.skin
    mats = hd.bone_mats(m)
    cubes = list(m.all_cubes())
    boxes = [hd.Box(c, mats[c.bone.name]) for c in cubes]
    # what casts shadow: everything but the skin's second layer (mostly empty) and flat face planes
    occ_i = [i for i, c in enumerate(cubes)
             if not (getattr(c, "skin", None) and c.skin[1] == 1) and min(c.s) > 1e-6]
    occ = [boxes[i] for i in occ_i]
    occ_of = {i: j for j, i in enumerate(occ_i)}
    centres = np.array([b.centre for b in occ])
    radii = np.array([b.radius for b in occ])
    lo, hi = m.extent()
    scale = np.array(m.scale, dtype=float)
    ctx = dict(K=K, id=m.id, model_h=max(1.0, hi[1]))
    img = np.zeros((m.tex_h * K, m.tex_w * K, 4), dtype=np.uint8)
    glow = np.zeros_like(img)
    table = list(sk.mats)                      # label -> (material, style); gear materials are added behind
    head_n = sk.rect("head", "north", 0)
    for ci, c in enumerate(cubes):
        ctx["ci"] = ci
        part = getattr(c, "skin", None)
        for face, (u, v, w, h) in c.uv.items():
            if part is not None:               # a skin cube: the Skin knows what lies where
                full = sk.a[v:v + h, u:u + w]
                shd = sk.sh[v:v + h, u:u + w]
                lab = sk.lab[v:v + h, u:u + w].astype(np.int64)
                gl = sk.g[v:v + h, u:u + w]
                pd = 1.0 / max(1e-6, (c.s[1] / scale[1]) / humanoid.SKIN_BOX[part[0]][2][1])
            else:
                base, fc = m.face_canvases(ci, c, face, w, h)
                full, gl = fc.rgba, fc.glowa
                if c.name == "face":           # the face plane: an enlarged copy of the skin's face, drawn over
                    hu, hv, hw, hh = head_n
                    f = max(1, w // hw)
                    shd = hd.nearest(sk.sh[hv:hv + hh, hu:hu + hw], f)[:h, :w]
                    lab = hd.nearest(sk.lab[hv:hv + hh, hu:hu + hw], f)[:h, :w].astype(np.int64)
                else:
                    shd = base
                    style = humanoid.PART_STYLE.get(c.mat.style, c.mat.style)
                    style = getattr(c, "hd", None) or style
                    table.append((c.mat, style))
                    lab = np.full((h, w), len(table) - 1, dtype=np.int64)
                pd = c.dens
            W, H = w * K, h * K
            box = boxes[ci]
            P, N = hd.face_points(box, face, W, H)
            ao = hd.occlusion(P, N, occ, occ_of.get(ci, -1), centres, radii)
            q = (P @ box.inv[:3, :3].T + box.inv[:3, 3]) / scale * pd
            lab = np.where(shd[..., 3] > 0, lab, -1)
            big = upscale_labels(lab, K)
            out = np.zeros((H, W, 4), dtype=np.uint8)
            free = None
            for mid in np.unique(big):
                if mid < 0:
                    continue
                mat, style = table[mid]
                if style in CLOTH and free is None and abs(N[1]) < 0.3 and box.M[1, 1] > 0.9:
                    free = free_hem(P, N, occ, occ_of.get(ci, -1))
                rgb = material_rgb(ctx, c, box, face, N, P, q, ao, mat, style, W, H, free)
                sel = big == mid
                out[sel, :3] = np.clip(np.round(rgb[sel]), 0, 255)
                out[sel, 3] = 255
            # what the script drew: every colour enlarged on its own, laid over the new paint unblended
            glm = gl[..., 3] > 0
            drawn = (full != shd).any(axis=2) | glm
            if getattr(c, "hd", None) == "blade":      # painted whole here; only the notches are the script's
                drawn &= full[..., 3] == 0
            if drawn.any():
                code = upscale_labels(np.where(drawn, pack_rgba(full), -1), K)
                on = code >= 0
                lit = unpack_rgba(np.where(on, code, 0)).astype(np.float64)
                glbig = hd.upscale_mask(glm, K) & on if glm.any() else np.zeros((H, W), dtype=bool)
                dim = 1.0 - 0.25 * ao
                lit[..., :3] *= np.where(glbig, 1.0, dim)[..., None]
                out[on] = np.clip(np.round(lit[on]), 0, 255).astype(np.uint8)
                if c.name == "face":
                    eye_detail(out, code, full, drawn, K)
                if glbig.any():
                    g = np.zeros((H, W, 4), dtype=np.uint8)
                    g[glbig] = out[glbig]
                    g[glbig, 3] = 255
                    g[out[..., 3] == 0] = 0
                    glow[v * K:v * K + H, u * K:u * K + W] = g
            img[v * K:v * K + H, u * K:u * K + W] = out
    return Image.fromarray(img, "RGBA"), (Image.fromarray(glow, "RGBA") if glow[..., 3].any() else None)


def factor(m):
    """How many times finer than its packed layout an NPC is painted (1 = the normal painter)."""
    k = os.environ.get("BLEACH_NPC_HD")           # BLEACH_NPC_HD=1 writes the old 1x textures (for comparing)
    if k:
        return max(1, int(k))
    return 1 if m.id in SKIP else K_NPC


# ----------------------------------------------------------------------------- previews
OUT = hd.OUT


def build(mid):
    sys.path.insert(0, os.path.join(HERE, "npcs"))
    import generate_npcs
    m, _ = generate_npcs.build(mid)
    m.pack()
    return m


GECKOBENCH = os.environ.get("GECKOBENCH", r"D:\ResourceLibraries\geckobench.cmd")


def sheet(ids, name="_npc_before_after.png", cols=4, size=(420, 525)):
    """Every NPC twice, rendered by GeckoBench from the model in the mod: left with the texture the normal
    painter makes (built here, written nowhere in the mod), right with the texture in the mod."""
    import subprocess
    import tempfile
    from PIL import ImageDraw
    tmp = tempfile.mkdtemp(prefix="npc_sheet_")
    tiles = []
    for mid in ids:
        m = build(mid)
        os.environ["BLEACH_NPC_HD"] = "1"
        m.paint()
        del os.environ["BLEACH_NPC_HD"]
        old = os.path.join(tmp, mid + ".png")
        m.texture.save(old, optimize=False)
        if m.glow is not None:
            m.glow.save(os.path.join(tmp, mid + "_glowmask.png"), optimize=False)
        pair = []
        for tag, tex in (("old", old), ("new", os.path.join(geo.TEX_DIR, mid + ".png"))):
            out = os.path.join(tmp, "%s_%s_r.png" % (mid, tag))
            subprocess.run([GECKOBENCH, "render", os.path.join(geo.MODEL_DIR, mid + ".geo.json"), "--texture", tex,
                            "--angle", "isometric_right", "--width", "1280", "--height", "1600",
                            "--margin", "1.04", "-o", out], check=True, capture_output=True)
            pair.append(Image.open(out).convert("RGBA"))
        # both pictures cut to the same frame round the model, so it fills its tile
        a, b = pair[0].getbbox(), pair[1].getbbox()
        bb = (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))
        f = min((size[0] - 8) / (bb[2] - bb[0]), (size[1] - 8) / (bb[3] - bb[1]))
        fit = []
        for im in pair:
            im = im.crop(bb)
            im = im.resize((max(1, int(im.width * f)), max(1, int(im.height * f))), Image.LANCZOS)
            tile = Image.new("RGBA", size, (0, 0, 0, 0))
            tile.alpha_composite(im, ((size[0] - im.width) // 2, (size[1] - im.height) // 2))
            fit.append(tile)
        tiles.append((mid, fit))
        print("rendered", mid)
    rows = (len(tiles) + cols - 1) // cols
    cw, ch = size[0] * 2 + 16, size[1] + 22
    img = Image.new("RGBA", (cols * cw, rows * ch), (30, 28, 36, 255))
    d = ImageDraw.Draw(img)
    for i, (mid, pair) in enumerate(tiles):
        x, y = (i % cols) * cw, (i // cols) * ch
        img.alpha_composite(pair[0], (x, y + 22))
        img.alpha_composite(pair[1], (x + size[0], y + 22))
        d.text((x + 6, y + 5), "%s   before | after" % mid, fill=(236, 236, 240, 255))
        d.line([(x + cw - 8, y), (x + cw - 8, y + ch)], fill=(60, 58, 70, 255))
    os.makedirs(OUT, exist_ok=True)
    img.convert("RGB").save(os.path.join(OUT, name))
    print("wrote", os.path.join(OUT, name))


def main(argv):
    import registry
    k = None
    ids = []
    do_sheet = False
    it = iter(argv)
    for a in it:
        if a == "--k":
            k = int(next(it))
        elif a == "--sheet":
            do_sheet = True
        else:
            ids.append(a)
    ids = ids or list(registry.NPC_ROSTER) + list(registry.NPC_BATCH2)
    if do_sheet:
        sheet(ids)
        return 0
    os.makedirs(OUT, exist_ok=True)
    for mid in ids:
        m = build(mid)
        os.environ["BLEACH_NPC_HD"] = "1"
        m.paint()
        del os.environ["BLEACH_NPC_HD"]
        m.texture.save(os.path.join(OUT, mid + "_1x.png"), optimize=False)
        tex, glow = paint(m, k or K_NPC)
        tex.save(os.path.join(OUT, mid + ".png"), optimize=False)
        if glow is not None:
            glow.save(os.path.join(OUT, mid + "_glowmask.png"), optimize=False)
        with open(os.path.join(OUT, mid + ".geo.json"), "w", encoding="utf-8", newline=chr(10)) as f:
            f.write(geo.dump_json(m.geo_json()))
        print("%-30s %dx%d -> %dx%d  cubes=%d" % (mid, m.tex_w, m.tex_h, tex.width, tex.height,
                                                    sum(1 for _ in m.all_cubes())))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
