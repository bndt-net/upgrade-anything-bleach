"""Private helpers for the Zangetsu / Hyorinmaru / Sode no Shirayuki / Zabimaru held models (one Modeler's lane:
the held_zangetsu, held_tensa_zangetsu, held_hyorinmaru*, held_daiguren_hyorinmaru, held_sode_no_shirayuki*,
held_hakka_no_togame, held_zabimaru*, held_hihio_zabimaru and held_zanpakuto_sealed scripts). The shared kit
(heldkit, swordparts, palettes) is not changed; extra palettes and patterns live here.

Patterns follow the heldkit Mat.pattern contract  f(P, n, el, face) -> (tone_delta, alt_index)  and are drawn
hard-edged: whole texels switch ramp or step tone, nothing is blended, so they stay crisp at item scale."""
import json
import math
import os

import numpy as np
from PIL import Image

import heldkit as hk
import palettes as pl
from heldkit import F, ramp

# ----------------------------------------------------------------------------- extra palettes
ICE_CLEAR = ramp("ffffff", "e4faff", "c2f0fc", "98e0f6", "6cc8ec", "46a6da", "2e82bc", "1c5c92", "103c66")
FROST = ramp("ffffff", "f0fcff", "d8f6ff")
ICE_GLOW = ramp("ffffff", "e8fdff", "bff4ff", "8ce6fc", "5ccdf2", "36acdc")
RED_EDGE = ramp("ff6a6a", "e0303a", "b8182a", "8a0e1e", "5c0814", "38040c")
TZ_SILVER = ramp("c8c8d4", "a4a4b2", "84848f", "64646e", "4a4a54", "34343c")
MANE = ramp("ff9a6a", "f2603c", "dc3a26", "c0261c", "9c1a16", "781210", "520a0a", "300606")
BONE_W = ramp("ffffff", "fbf8ef", "f1ebdc", "e3dbc6", "d0c6ae", "b8ad93", "9a8f76", "766c56", "4e4636", "2e2a20")
SOCKET = ramp("5a1010", "3a0a0a", "240606", "140404", "080202")
EYE_RED = ramp("ffe0a0", "ffb040", "ff6a1c", "e0300c", "a01806")


# ----------------------------------------------------------------------------- patterns
def frost_creep(y0, y1, dmax=0.55, scale=2.6, seed=5.3, alt=1, dt=-0.8, power=1.4, bias=0.0):
    """Frost flecks (alt ramp) thick at y0 and thinning out by y1: frost creeping up from the guard. With
    dmax > 1 and a bias the lower part is a solid frost coat with a ragged upper edge, then loose flecks."""
    def f(P, n, el, d):
        g = np.clip((y1 - P[:, 1]) / max(1e-6, y1 - y0), 0.0, 1.0) ** power
        h = hk.hash3(P * scale + seed)
        sel = h < dmax * g - bias
        return np.where(sel, dt, 0.0), np.where(sel, alt, 0)
    return f


def combine(*fns):
    """Several patterns on one material: tone deltas add, the last non-zero alt index wins."""
    def f(P, n, el, d):
        tone = np.zeros(len(P))
        alt = np.zeros(len(P), int)
        for fn in fns:
            r = fn(P, n, el, d)
            if r is None:
                continue
            dt, a = r
            if dt is not None:
                tone = tone + dt
            if a is not None:
                a = np.asarray(a, int)
                alt = np.where(a > 0, a, alt)
        return tone, alt
    return f


def diag_wrap(period, duty, dark=1.0, slope=0.55, cx=8.0, cz=8.0, gap_alt=None):
    """Spiral cloth wrap: diagonal bands round the axis, a hard dark seam where one turn overlaps the next."""
    def f(P, n, el, d):
        a = pl.angle_about_y(P, cx, cz)
        v = (P[:, 1] / period + a / (2 * math.pi) * slope * 2) % 1.0
        seam = v < duty
        hi = (v > duty) & (v < duty + 0.12)
        dt = np.where(seam, dark, np.where(hi, -0.7, 0.0))
        if gap_alt is None:
            return dt, None
        return dt, np.where(seam, gap_alt, 0)
    return f


def facets(period=2.2, k=0.8, amp=0.55, axis=1):
    """Ice facets: crisp diagonal light / dark planes across the face."""
    def f(P, n, el, d):
        q = el.to_local(P)
        x = pl.frac_across(P, el, 0)
        v = np.floor((q[:, axis] + x * period * k + (q[:, 2] * 0.7)) / period)
        return np.where(v % 2 == 0, -amp, amp * 0.6), None
    return f


def strands(scale=1.6, amp=0.9, seed=2.1, axis_lo=0):
    """Fur / hair: strands along the element's local Y, each strand its own tone step, hard edges."""
    def f(P, n, el, d):
        q = el.to_local(P)
        s = np.floor(q[:, 0] * scale) + np.floor(q[:, 2] * scale) * 7.0
        h = np.sin(s * 12.9898 + seed) * 43758.5453
        h = h - np.floor(h)
        tip = pl.frac_across(P, el, 1)
        return (h - 0.5) * 2 * amp - (tip > 0.8) * 0.8, None
    return f


def seams(period, axis=1, width=0.16, dark=1.6, offset=0.0):
    """Dark hard lines every `period` units along a local axis (bone sutures, plate joins)."""
    def f(P, n, el, d):
        q = el.to_local(P)
        v = ((q[:, axis] + offset) / period) % 1.0
        return np.where(v < width, dark, 0.0), None
    return f


def hem(width=0.18, alt=1, axis=0):
    """Contrasting border on both long sides of a strip (ribbon hem), alt ramp."""
    def f(P, n, el, d):
        x = pl.frac_across(P, el, axis)
        span = max(1e-6, el.hi[axis] - el.lo[axis])
        sel = (x * span < width) | ((1 - x) * span < width)
        return np.where(sel, -0.3, 0.0), np.where(sel, alt, 0)
    return f


# ----------------------------------------------------------------------------- shapes
def spike(m, fr, length, w, t, mats, steps=3, curl=0.0, name="spike"):
    """Tapered flat spike along local +Y (claws, fangs, horns, crystal feathers): `steps` boxes each narrower,
    turned by `curl` degrees about Z; mats cycles per step."""
    seg = length / steps
    for i in range(steps):
        f = 1 - i / steps
        ww = max(0.14, w * f)
        tt = max(0.12, t * (1 - 0.5 * i / steps))
        m.box((-ww / 2, 0, -tt / 2), (ww / 2, seg + 0.06, tt / 2), mats[i % len(mats)], fr, name)
        fr = fr @ F((0, seg, 0), rz=curl)
    return fr


def crystal(m, fr, length, r, mat, tip_mat=None, name="crystal"):
    """Ice crystal: a square prism turned 45 degrees with a two-step point (tip_mat for the point)."""
    tip_mat = tip_mat or mat
    f = fr @ F(ry=45)
    m.box((-r, 0, -r), (r, length * 0.62, r), mat, f, name)
    m.box((-r * 0.62, length * 0.62 - 0.03, -r * 0.62), (r * 0.62, length * 0.86, r * 0.62), tip_mat, f, name)
    m.box((-r * 0.26, length * 0.86 - 0.03, -r * 0.26), (r * 0.26, length, r * 0.26), tip_mat, f, name)


def snowflake(m, fr, r, mat, t=0.14, branches=True, name="flake"):
    """Six-armed snowflake in the local XY plane of fr: three crossing bars and, on big flakes, a short cross
    tick near each arm end (the side branches)."""
    w = max(0.16, r * 0.2)
    for a in (0, 60, 120):
        f = fr @ F(rz=a)
        m.box((-w / 2, -r, -t / 2), (w / 2, r, t / 2), mat, f, name)
        if branches:
            for s in (-1, 1):
                m.box((-r * 0.32, s * r * 0.62 - w * 0.4, -t / 2 - 0.01), (r * 0.32, s * r * 0.62 + w * 0.4, t / 2 + 0.01),
                      mat, f, name)


def flowing_ribbon(m, fr, lengths, w0, w1, t, mat, bends, twists=None, name="ribbon"):
    """A cloth strip leaving fr along local -Y: segment i is lengths[i] long; between segments the strip folds by
    bends[i] = (rx, rz) degrees (rx about its width: the cloth waves; rz in its plane: the path swings) and twists by
    twists[i] about its length, so the flat turns and catches the light. Returns the end frame."""
    n = len(lengths)
    twists = twists or [0.0] * n
    for i, L in enumerate(lengths):
        w = w0 + (w1 - w0) * i / max(1, n - 1)
        m.box((-w / 2, -L - 0.06, -t / 2), (w / 2, 0.0, t / 2), mat, fr, name)
        rx, rz = bends[i % len(bends)]
        fr = fr @ F((0, -L, 0), rx=rx, rz=rz, ry=twists[i % len(twists)])
    return fr


def flake_cloud(m, mat, axis_x, y0, y1, n, r0, r1, size, seed, z=8.0, turns=1.3, branches_min=0.75):
    """n snowflakes drifting on a loose helix round the blade (x = axis_x(y)), each turned to face outward-ish."""
    rng = np.random.default_rng(seed)
    for i in range(n):
        f = (i + 0.5) / n
        a = 2 * math.pi * turns * f + rng.uniform(-0.5, 0.5)
        r = r0 + (r1 - r0) * f + rng.uniform(-0.4, 0.4)
        y = y0 + (y1 - y0) * f + rng.uniform(-0.6, 0.6)
        p = (axis_x(y) + r * math.cos(a), y, z + r * math.sin(a) * 0.8)
        s = size * (1.0 + rng.uniform(-0.3, 0.3))
        fr = F(p, ry=math.degrees(-a) + 90 + rng.uniform(-25, 25), rx=rng.uniform(-30, 30),
               rz=rng.uniform(0, 60))
        snowflake(m, fr, s, mat, branches=s >= branches_min, name="flake_%d" % i)


# ----------------------------------------------------------------------------- animation (texture frames)
# A plain item model cannot move its cuboids, but its texture can be an animated sprite (a .png.mcmeta strip,
# SpriteContents.AnimatedTexture in the 26.3 sources). Faces whose texels go fully transparent in a frame are cut out
# (BakedQuad picks the cutout item sheet when a sprite has only fully clear or fully opaque texels), so a part can
# twinkle (colour per frame) or appear in turn at a few positions along a path (a step-wise drift).
#
# animate() keeps the kit's single static atlas `#tex` untouched (the validator and the preview renderer use it, so
# the preview shows frame 0 with every position of a drifting part at once) and adds a second texture `#fx`: the
# same atlas, as a vertical strip of frames. Only the animated parts' faces are switched to `#fx`; their UV rects are
# the same in both. The item definition is not touched.
def animate(m, n_frames, frametime, effect, interpolate=False):
    """Make m.write() also write <id>_fx.png (+ .mcmeta) and point the faces of animated elements at it.

    effect(frame, el) -> None (unchanged), ("tint", (r, g, b), k) blend the element's texels toward a colour by k,
    or ("hide",) fully transparent in that frame."""
    write0 = m.write

    def write():
        D = write0()
        tex_path = os.path.join(hk.TEX_DIR, m.id + ".png")
        base = np.asarray(Image.open(tex_path).convert("RGBA")).copy()
        T = base.shape[0]
        frames = []
        used = set()
        for f in range(n_frames):
            img = base.copy()
            for ei, el in enumerate(m.els):
                e = effect(f, el)
                if e is None:
                    continue
                used.add(ei)
                for (x0, y0, w, h) in el.faces.values():
                    xa, ya, xb, yb = max(0, x0 - 1), max(0, y0 - 1), min(T, x0 + w + 1), min(T, y0 + h + 1)
                    if e[0] == "hide":
                        img[ya:yb, xa:xb, 3] = 0
                    elif e[0] == "tint":
                        c = np.asarray(e[1], float)
                        k = float(e[2])
                        reg = img[ya:yb, xa:xb, :3].astype(float)
                        img[ya:yb, xa:xb, :3] = np.clip(reg + (c - reg) * k, 0, 255).astype(np.uint8)
            frames.append(img)
        strip = np.concatenate(frames, 0)
        fx_id = m.id + "_fx"
        Image.fromarray(strip, "RGBA").save(os.path.join(hk.TEX_DIR, fx_id + ".png"))
        with open(os.path.join(hk.TEX_DIR, fx_id + ".png.mcmeta"), "w", newline="\n") as fh:
            json.dump({"animation": {"frametime": int(frametime), "interpolate": bool(interpolate)}}, fh, indent=2)
            fh.write("\n")
        # re-point the animated elements' faces at #fx
        mp = os.path.join(hk.MODEL_DIR, m.id + "_held.json")
        obj = m.to_json()
        obj["textures"]["fx"] = "bleachmod:item/held/" + fx_id
        for ei in used:
            for fc in obj["elements"][ei]["faces"].values():
                fc["texture"] = "#fx"
        with open(mp, "w", newline="\n") as fh:
            fh.write(hk.compact_json(obj))
        m.animated = (len(used), n_frames, frametime)
        return D

    m.write = write
    return m
