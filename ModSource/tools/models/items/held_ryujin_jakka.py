"""ryujin_jakka: Yamamoto's Shikai "Reduce all creation to ash".

The sword first: a clean katana of bright steel with an orange heat tint running up the ha and a glowing white-hot
edge, a round bronze tsuba and a purple-wrapped hilt. It reads on its own with the fire deleted.

The fire is thin sheets, not blocks: zero-thickness cutout planes (a north and a south face each, since item quads
are back-face culled) carrying a hard-pixel flame texture drawn here, frame by frame:
  * the blade plane (flames off the spine and the edge, tallest along the spine and the outer half),
  * the plane across it (flames off the flats), two 45-degree planes over the outer half,
  * three sheets off the edge that sweep back toward the guard, and a plume streaming past the point.
White-yellow cores, yellow and orange bodies, red only at the thin outer tips; no outline. Every sheet glows
(light_emission 15), as does the edge.

Animated: <id>_fire.png is a strip of FRAMES square frames (+ .mcmeta, FRAMETIME ticks each). Each tongue grows,
licks from side to side, sheds its tip as a blob that rises and shrinks, and grows again; neighbouring tongues and
sheets run out of phase, and one-texel embers rise off the tongues and go out.

The kit writes and validates the sword; m.write() is wrapped (as soulblade_parts.animate does) so any generator
that builds this model also writes the fire. validate() runs the kit check (each face against its own texture)
plus fire-specific checks.

Brightness: item quads always get the item shader's diffuse term (light.glsl minecraft_mix_light, 0.4 .. 1.0 by
normal); no model JSON field turns it off in 26.3, so sheets seen side-on in first person render at about half."""
import json
import math
import os

import numpy as np
from PIL import Image, ImageDraw

import heldkit as hk
import palettes as pl
import setb_parts as sb
import swordparts as sp
from heldkit import F, Mat

ID = "ryujin_jakka"
FIRE = ID + "_fire"
BLADE_LEN = 26.5
CURVE = 1.0
WIDTH, WIDTH_TIP = 2.5, 2.0
THICK, THICK_TIP = 0.76, 0.58
KISSAKI = (0.12, 3, 1.8)
CLOSE_VIEW = (30.0, -18.0, -48.0)

FRAMES, FRAMETIME = 16, 2           # 16 frames x 0.1 s = a 1.6 s loop
FT = 128                            # fire frame size (square frames, as AnimationMetadataSection expects)
TOP = 31.9                          # model y limit for the plume (MAX_EXTENT 32)
EMIT = 15

# hard colour steps, hottest first: (minimum intensity, rgb)
FIRE_STEPS = [(0.80, (255, 250, 222)),      # white-yellow core
              (0.62, (255, 226, 92)),       # yellow
              (0.42, (255, 166, 40)),       # orange
              (0.24, (247, 110, 24)),       # deep orange
              (0.0, (212, 50, 20))]         # red, the outer tips only


# ============================================================================ the sword
def build():
    m = hk.HeldModel(ID, 128)
    mats = sp.katana_mats(pl.PURPLE_WRAP, pl.LILAC, fitting=pl.BRONZE, fit_tone=2.2)
    mats["wrap"] = pl.PURPLE_WRAP[2:]
    sb.crisp(mats)
    spine = Mat("spine", pl.STEEL, tone=3.4, noise=0.03, streak=0.15, hl=1.4, rim=0.6)
    flat = Mat("flat", pl.STEEL, tone=1.3, noise=0.03, streak=0.2, hl=1.2, rim=0.5)
    ha = Mat("ha", sb.HEAT, tone=1.0, noise=0.03, hl=0.8, rim=0.3, light=0.3, emit=EMIT)
    edge = Mat("edge", sb.WHITE_HOT, tone=0.7, noise=0.02, hl=0.5, rim=0.2, light=0.2, emit=EMIT)
    strips = [(0.22, 1.0, spine), (0.6, 0.82, flat), (0.84, 0.5, ha), (1.0, 0.22, edge)]
    L = sp.katana(m, mats, blade_len=BLADE_LEN, width=WIDTH, width_tip=WIDTH_TIP, thick=THICK, thick_tip=THICK_TIP,
                  curve=CURVE, segs=6, hilt_len=9.2, rings=4, kissaki=KISSAKI, strips=strips,
                  guard=lambda m_, b, y0, y1: sp.guard_oval(2.4, 2.4, 4)(m_, b, y0, y1, mats["fit"], mats["fit_dk"]))
    hk.sword_display(m, L.GRIP, span=(L.POMMEL, L.TIP))
    m.L = L
    write0 = m.write

    def write():
        D = write0()
        m.fire = write_fire(L)
        return D

    m.write = write
    return m


# ============================================================================ blade shape (for the fire roots)
def cx(s):
    return 8.0 - CURVE * (s / BLADE_LEN) ** 2


def profile(s):
    """-> spine x, edge x (relative to the axis) and half thickness, at blade position s (arrays)."""
    kf, kn, kp = KISSAKI
    body = BLADE_LEN * (1 - kf)
    f = np.clip(s / body, 0, 1)
    W = WIDTH + (WIDTH_TIP - WIDTH) * f
    g = np.clip((s - body) / (BLADE_LEN - body), 0, 1)
    Wk = WIDTH_TIP * np.maximum(0.08, 1 - g ** kp)
    xs = np.where(s <= body, -W / 2, -WIDTH_TIP / 2)
    xe = np.where(s <= body, W / 2, -WIDTH_TIP / 2 + Wk)
    ht = np.where(s <= body, (THICK + (THICK_TIP - THICK) * f) / 2, THICK_TIP * (1 - 0.55 * g) / 2)
    return xs, xe, ht


def inside_blade(P, blade0):
    s = P[..., 1] - blade0
    xs, xe, ht = profile(s)
    bx = P[..., 0] - cx(s)
    return (s >= 0) & (s <= BLADE_LEN) & (bx >= xs - 0.02) & (bx <= xe + 0.02) & (np.abs(P[..., 2] - 8.0) <= ht + 0.02)


def reach(s, kind):
    """How far (sideways, model units) a full tongue reaches out of the blade at position s."""
    u = np.clip(s / BLADE_LEN, 0, 1) ** 0.85
    return {"spine": 1.6 + 2.9 * u, "edge": 1.25 + 1.95 * u, "flat": 0.9 + 1.6 * u}[kind]


# ============================================================================ planes and tongues
class Plane:
    """A flat sheet of fire in the local XY plane of frame fr (a = local x, b = local y), cut into sections
    (one element each) at the b values in `cuts`."""

    def __init__(self, name, fr, a0, a1, b0, b1, cuts):
        self.name, self.fr = name, fr
        self.a0, self.a1, self.b0, self.b1, self.cuts = a0, a1, b0, b1, cuts
        self.tongues, self.embers = [], []
        self.skin = False


class Tongue:
    def __init__(self, ra, rb, ang, length, w, phase, amp, p2):
        self.ra, self.rb, self.L, self.w, self.phase, self.amp, self.p2 = ra, rb, length, w, phase, amp, p2
        self.da, self.db = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        self.na, self.nb = -self.db, self.da


def planes(L):
    b0 = L.BLADE0
    top = TOP - b0
    tilt = math.degrees(math.atan(CURVE / BLADE_LEN))          # follow the sori's chord
    root = (8.0, b0, 8.0)
    ps = [Plane("blade", F(root), -6.5, 6.5, 0.0, top, [9.0, 18.0]),
          Plane("flats", F(root, rz=tilt) @ F(ry=90), -4.5, 4.5, 0.0, top, [13.0]),
          Plane("diag_a", F(root, rz=tilt) @ F(ry=45), -5.0, 5.0, 8.0, top, [18.0]),
          Plane("diag_b", F(root, rz=tilt) @ F(ry=-45), -5.0, 5.0, 8.0, top, [18.0])]
    xs, xe, _ = profile(np.array([11.0, 17.0, 22.5]))
    for k, (s, x_e) in enumerate(zip((11.0, 17.0, 22.5), xe)):
        p = (cx(s) + float(x_e) - 0.15, b0 + s, 8.0)
        ps.append(Plane("sweep_%d" % k, F(p, rz=tilt) @ F(ry=(28, -30, 26)[k]), -0.9, 4.2, -6.0, 2.0, []))
    return ps


def grid(pl_, D, blade0):
    """Texel centres of the whole plane at density D (extents snapped to whole texels), their model points and
    the blade footprint."""
    W = int(math.ceil((pl_.a1 - pl_.a0) * D))
    H = int(math.floor((pl_.b1 - pl_.b0) * D))           # never past b1 (the plume stops under MAX_EXTENT)
    pl_.a1, pl_.b1 = pl_.a0 + W / D, pl_.b0 + H / D
    pl_.W, pl_.H, pl_.D = W, H, D
    el = hk.El(np.array((pl_.a0, pl_.b0, 0.0)) + pl_.fr.t, np.array((pl_.a1, pl_.b1, 0.0)) + pl_.fr.t,
               None, pl_.fr.R, pl_.fr.t)
    pl_.el = el
    ii, jj = np.meshgrid(np.arange(W), np.arange(H))
    pl_.A = pl_.a0 + (ii + 0.5) / D
    pl_.B = pl_.b1 - (jj + 0.5) / D                      # row 0 = top (south face V runs down local Y)
    loc = np.stack([pl_.A, pl_.B, np.zeros_like(pl_.A)], -1) + pl_.fr.t
    P = el.to_model(loc.reshape(-1, 3)).reshape(H, W, 3)
    pl_.P = P
    pl_.inside = inside_blade(P, blade0)
    # per row: footprint interval in a (nan where the row misses the blade)
    lo = np.full(H, np.nan)
    hi = np.full(H, np.nan)
    for j in range(H):
        c = np.nonzero(pl_.inside[j])[0]
        if len(c):
            lo[j], hi[j] = pl_.A[j, c[0]] - 0.5 / D, pl_.A[j, c[-1]] + 0.5 / D
    pl_.lo, pl_.hi = lo, hi


def add_tongues(pl_, rng, blade0, kinds, scale=1.0, s_min=1.4, s_max=None, spacing=2.3, lean=(38, 58),
                sides=(-1, 1), phase0=0.0):
    """Tongues rooted along the footprint's two sides. kinds = (kind of side -1, kind of side +1)."""
    D = pl_.D
    s_max = BLADE_LEN - 2.2 if s_max is None else s_max
    rows = [j for j in range(pl_.H) if not np.isnan(pl_.lo[j])]
    if not rows:
        return
    n = 0
    for si, side in enumerate((-1, 1)):
        if side not in sides:
            continue
        kind = kinds[si]
        b = max(pl_.B[rows[-1], 0], pl_.b0) + 0.3 + (spacing / 2 if side > 0 else 0)
        while b < pl_.B[rows[0], 0]:
            j = int(round((pl_.b1 - b) * D - 0.5))
            b_next = b + spacing * rng.uniform(0.85, 1.15)
            if 0 <= j < pl_.H and not np.isnan(pl_.lo[j]):
                ra = pl_.lo[j] if side < 0 else pl_.hi[j]
                c = int(np.clip(round((ra - pl_.a0) * D - 0.5), 0, pl_.W - 1))
                s = pl_.P[j, c, 1] - blade0
                if s_min <= s <= s_max:
                    u = s / BLADE_LEN
                    phi = lean[0] + (lean[1] - lean[0]) * u
                    big = n % 2 == 0
                    rch = reach(s, kind) * scale * (1.0 if big else 0.68) * rng.uniform(0.88, 1.08)
                    length = rch / max(0.25, math.cos(math.radians(phi)))
                    ang = phi if side > 0 else 180 - phi
                    w = (0.8 + 0.35 * u) * (1.0 if big else 0.78)
                    pl_.tongues.append(Tongue(ra + side * 0.1, b, ang, length, w,
                                              (phase0 + 0.37 * n + rng.uniform(-0.05, 0.05)) % 1.0,
                                              0.12 + 0.035 * length, rng.uniform(0, 1)))
                    n += 1
            b = b_next


def add_sweeps(pl_, rng, k):
    """Sheets off the edge: tongues on the outer side only, trailing back toward the guard."""
    D = pl_.D
    for i, b in enumerate((1.0, -0.8, -2.6)):
        j = int(round((pl_.b1 - b) * D - 0.5))
        if not (0 <= j < pl_.H) or np.isnan(pl_.hi[j]):
            continue
        length = (3.4 - 0.5 * i) * (0.85 if k == 0 else 1.0)
        pl_.tongues.append(Tongue(pl_.hi[j] + 0.05, b, -36 - 7 * i, length, 0.8 - 0.08 * i,
                                  (0.21 * k + 0.37 * i) % 1.0, 0.12 + 0.035 * length, rng.uniform(0, 1)))


def add_plume(pl_, rng, blade0, scale, phase0):
    """Tongues streaming up off the point."""
    rows = [j for j in range(pl_.H) if not np.isnan(pl_.lo[j])]
    if not rows:
        return
    j = rows[0]
    a_tip = (pl_.lo[j] + pl_.hi[j]) / 2
    b_tip = pl_.B[j, 0]
    room = (TOP - blade0) - b_tip - 0.2
    for i, (da, ang, f) in enumerate(((0.0, 92, 1.0), (-0.5, 104, 0.7), (0.45, 80, 0.62))):
        length = room / 1.25 * f * scale
        pl_.tongues.append(Tongue(a_tip + da, b_tip - 0.9 - 0.3 * i, ang, length + 0.9, 0.95 - 0.12 * i,
                                  (phase0 + 0.31 * i) % 1.0, 0.12 + 0.035 * length, rng.uniform(0, 1)))


def add_embers(pl_, rng, n, phase0):
    if not pl_.tongues:
        return
    for i in range(n):
        t = pl_.tongues[int(rng.integers(len(pl_.tongues)))]
        pl_.embers.append((t, (phase0 + i / n + rng.uniform(-0.04, 0.04)) % 1.0, rng.uniform(-0.6, 0.6)))


def build_planes(L, D):
    ps = planes(L)
    for p in ps:
        grid(p, D, L.BLADE0)
    rng = np.random.default_rng(31)
    blade, flats, da, db = ps[:4]
    blade.skin = True
    add_tongues(blade, rng, L.BLADE0, ("spine", "edge"), phase0=0.0)
    add_plume(blade, rng, L.BLADE0, 1.0, 0.15)
    add_tongues(flats, rng, L.BLADE0, ("flat", "flat"), scale=0.95, spacing=2.6, phase0=0.5)
    add_plume(flats, rng, L.BLADE0, 0.8, 0.65)
    add_tongues(da, rng, L.BLADE0, ("flat", "spine"), scale=0.72, s_min=10.0, spacing=2.9, phase0=0.25)
    add_tongues(db, rng, L.BLADE0, ("spine", "flat"), scale=0.72, s_min=10.0, spacing=2.9, phase0=0.75)
    for k, p in enumerate(ps[4:]):
        add_sweeps(p, rng, k)
    for p, n, ph in zip(ps, (7, 4, 3, 3, 1, 1, 1), (0.0, 0.5, 0.2, 0.7, 0.1, 0.4, 0.8)):
        add_embers(p, rng, n, ph)
    return ps


# ============================================================================ drawing
def life(phi):
    """Stem length (fraction of the full tongue) through one cycle: grows, sheds its tip at 0.6, grows again."""
    return 0.5 + 0.5 * phi / 0.6 if phi < 0.6 else 0.62 - 0.12 * (phi - 0.6) / 0.4


def draw(pl_, f):
    """-> intensity field (H, W) of the plane in frame f; 0 = empty."""
    A, B = pl_.A, pl_.B
    I = np.zeros(A.shape)
    for tg in pl_.tongues:
        phi = (f / FRAMES + tg.phase) % 1.0
        Lc = tg.L * life(phi)
        qa, qb = A - tg.ra, B - tg.rb
        along = qa * tg.da + qb * tg.db
        across = qa * tg.na + qb * tg.nb
        t = along / Lc
        tp = np.clip(t, 0, 1)
        sw = tg.amp * tp ** 1.3 * np.sin(2 * math.pi * (phi * 2 + 1.1 * tp + tg.p2))
        hw = tg.w * np.clip(1 - t, 0, 1) ** 0.6 * (1 + 0.35 * np.sin(math.pi * np.clip(t, 0, 0.5)))   # bulge low
        rel = np.abs(across - sw) / np.maximum(hw, 1e-6)
        m = (t >= -0.3) & (t <= 1) & (rel <= 1)
        val = (1 - 0.85 * tp ** 1.4) * (1 - 0.55 * np.minimum(rel, 1) ** 2)
        I = np.where(m, np.maximum(I, val), I)
        if phi >= 0.6:              # the shed tip: a blob that rises, shrinks and goes out
            k = (phi - 0.6) / 0.4
            tc = (0.81 + 0.45 * k) * tg.L
            swc = tg.amp * min(1.0, tc / tg.L) ** 1.3 * math.sin(2 * math.pi * (phi * 2 + 1.1 + tg.p2))
            ra = 0.19 * tg.L * (1 - 0.6 * k)
            rb = 0.55 * tg.w * (1 - 0.65 * k)
            r2 = ((along - tc) / ra) ** 2 + ((across - swc) / rb) ** 2
            val = (0.55 * (1 - r2) + 0.14) * (1 - 0.45 * k)
            I = np.where(r2 <= 1, np.maximum(I, val), I)
    if pl_.skin:                    # a thin burning skin hugging the spine and the edge
        lo, hi = pl_.lo[:, None], pl_.hi[:, None]
        d = np.where(A < lo, lo - A, A - hi)
        flick = 0.28 + 0.22 * (np.sin(2 * math.pi * (2 * f / FRAMES + B * 0.31)) > 0)
        I = np.where(~np.isnan(d) & (d > 0) & (d <= flick), np.maximum(I, 0.66), I)
    D = pl_.D
    for tg, ph, drift in pl_.embers:
        psi = (f / FRAMES + ph) % 1.0
        if psi >= 0.4:
            continue
        k = psi / 0.4
        along = tg.L * (1.05 + 0.75 * k)
        across = drift * k + 0.3 * math.sin(2 * math.pi * k)
        a = tg.ra + along * tg.da + across * tg.na
        b = tg.rb + along * tg.db + across * tg.nb
        i, j = int(math.floor((a - pl_.a0) * D)), int(math.floor((pl_.b1 - b) * D))
        if 0 <= i < pl_.W and 0 <= j < pl_.H:
            I[j, i] = max(I[j, i], 0.7 if k < 0.35 else 0.45 if k < 0.7 else 0.2)
    I[pl_.inside] = 0.0
    return I


def colour(I):
    img = np.zeros(I.shape + (4,), np.uint8)
    for lo, rgb in reversed(FIRE_STEPS):
        m = I > lo if lo > 0 else I > 0
        img[m, :3] = rgb
    img[I > 0, 3] = 255
    return img


# ============================================================================ sections, packing, writing
def sections(pl_, frames):
    """Cut the plane at its b cuts and crop each piece to the texels that ever burn."""
    D = pl_.D
    alive = np.zeros((pl_.H, pl_.W), bool)
    for fr in frames:
        alive |= fr[..., 3] > 0
    edges = [pl_.b1] + [c for c in sorted(pl_.cuts, reverse=True) if pl_.b0 < c < pl_.b1] + [pl_.b0]
    rows = [int(round((pl_.b1 - b) * D)) for b in edges]
    out = []
    for r0, r1 in zip(rows[:-1], rows[1:]):
        sub = alive[r0:r1]
        if not sub.any():
            continue
        ys, xs = np.nonzero(sub)
        j0, j1 = r0 + ys.min(), r0 + ys.max() + 1
        i0, i1 = xs.min(), xs.max() + 1
        out.append({"plane": pl_, "rows": (j0, j1), "cols": (i0, i1),
                    "a": (pl_.a0 + i0 / D, pl_.a0 + i1 / D), "b": (pl_.b1 - j1 / D, pl_.b1 - j0 / D)})
    return out


def pack(rects, T=FT, g=1):
    order = sorted(range(len(rects)), key=lambda i: (-rects[i][1], -rects[i][0]))
    x = y = shelf = 0
    place = [None] * len(rects)
    for i in order:
        w, h = rects[i]
        W, H = w + 2 * g, h + 2 * g
        if W > T:
            return None
        if x + W > T:
            x, y, shelf = 0, y + shelf, 0
        if y + H > T:
            return None
        place[i] = (x + g, y + g)
        x += W
        shelf = max(shelf, H)
    return place


def make_fire(L):
    for D in [x / 8 for x in range(32, 7, -1)]:          # 4.0 .. 1.0 texels per unit
        ps = build_planes(L, D)
        frames = {p.name: [colour(draw(p, f)) for f in range(FRAMES)] for p in ps}
        secs = [s for p in ps for s in sections(p, frames[p.name])]
        place = pack([(s["cols"][1] - s["cols"][0], s["rows"][1] - s["rows"][0]) for s in secs])
        if place is not None:
            break
    else:
        raise RuntimeError("fire atlas too small")
    strip = np.zeros((FT * FRAMES, FT, 4), np.uint8)
    for s, (x, y) in zip(secs, place):
        s["xy"] = (x, y)
        (j0, j1), (i0, i1) = s["rows"], s["cols"]
        for f in range(FRAMES):
            strip[f * FT + y:f * FT + y + (j1 - j0), x:x + (i1 - i0)] = frames[s["plane"].name][f][j0:j1, i0:i1]
    return D, secs, strip


def fire_elements(secs):
    S = 16.0 / FT
    out = []
    for s in secs:
        p = s["plane"]
        (a0, a1), (b0, b1) = s["a"], s["b"]
        x, y = s["xy"]
        w, h = s["cols"][1] - s["cols"][0], s["rows"][1] - s["rows"][0]
        u0, v0, u1, v1 = (hk.r4(v) for v in (x * S, y * S, (x + w) * S, (y + h) * S))
        lo = np.array((a0, b0, 0.0)) + p.fr.t
        hi = np.array((a1, b1, 0.0)) + p.fr.t
        e = {"from": [hk.r4(v) for v in lo], "to": [hk.r4(v) for v in hi]}
        if p.el.angles is not None:
            ax, ay, az = p.el.angles
            e["rotation"] = {"origin": [hk.r4(v) for v in p.el.origin], "x": ax, "y": ay, "z": az}
        # one drawing, both sides: the north face reads it mirrored in U so both land on the same spot
        e["faces"] = {"north": {"uv": [u1, v0, u0, v1], "texture": "#fire"},
                      "south": {"uv": [u0, v0, u1, v1], "texture": "#fire"}}
        e["light_emission"] = EMIT
        out.append(e)
    return out


def write_fire(L):
    D, secs, strip = make_fire(L)
    Image.fromarray(strip, "RGBA").save(os.path.join(hk.TEX_DIR, FIRE + ".png"))
    with open(os.path.join(hk.TEX_DIR, FIRE + ".png.mcmeta"), "w", newline="\n") as fh:
        json.dump({"animation": {"frametime": FRAMETIME, "interpolate": False}}, fh, indent=2)
        fh.write("\n")
    mp = os.path.join(hk.MODEL_DIR, ID + "_held.json")
    with open(mp) as fh:
        obj = json.load(fh)
    obj["textures"] = {"tex": obj["textures"]["tex"], "fire": "bleachmod:item/held/" + FIRE,
                       "particle": obj["textures"]["particle"]}
    obj["elements"] += fire_elements(secs)
    with open(mp, "w", newline="\n") as fh:
        fh.write(hk.compact_json(obj))
    return {"density": D, "sheets": len(secs), "tongues": sum(len(p.tongues) for p in {s["plane"] for s in secs}),
            "planes": sorted({s["plane"].name for s in secs})}


# ============================================================================ validation
def validate():
    """The kit's validation (every face against its own texture) plus the fire's own checks."""
    errs = list(hk.validate(ID)[0])
    with open(os.path.join(hk.MODEL_DIR, ID + "_held.json")) as fh:
        m = json.load(fh)
    path = os.path.join(hk.TEX_DIR, FIRE + ".png")
    if m["textures"].get("fire") != "bleachmod:item/held/" + FIRE or not os.path.exists(path):
        return errs + ["fire texture missing"]
    strip = np.asarray(Image.open(path).convert("RGBA"))
    if strip.shape[:2] != (FT * FRAMES, FT):
        errs.append("fire strip is %s, want %dx%d" % (strip.shape[:2], FT, FT * FRAMES))
    with open(path + ".mcmeta") as fh:
        meta = json.load(fh)["animation"]
    if meta.get("frametime") != FRAMETIME:
        errs.append("mcmeta frametime")
    a = strip[..., 3]
    if not np.isin(a, (0, 255)).all():
        errs.append("fire alpha is not 0/255 (would go translucent)")
    n_fire = 0
    for i, e in enumerate(m["elements"]):
        tex = {fc["texture"] for fc in e["faces"].values()}
        if "#fire" not in tex:
            continue
        n_fire += 1
        if tex != {"#fire"} or set(e["faces"]) != {"north", "south"}:
            errs.append("fire element %d: want exactly north+south on #fire" % i)
        if abs(e["from"][2] - e["to"][2]) > 1e-6:
            errs.append("fire element %d is not a zero-thickness sheet" % i)
        for key in ("from", "to"):
            if any(v < hk.MIN_EXTENT or v > hk.MAX_EXTENT for v in e[key]):
                errs.append("fire element %d %s out of range" % (i, key))
        if e.get("light_emission") != EMIT:
            errs.append("fire element %d light_emission" % i)
        s, n = e["faces"]["south"]["uv"], e["faces"]["north"]["uv"]
        if n != [s[2], s[1], s[0], s[3]]:
            errs.append("fire element %d: north face is not the mirrored south face" % i)
        if not all(0 <= v <= 16 for v in s):
            errs.append("fire element %d uv out of range" % i)
        k = FT / 16.0
        x0, y0, x1, y1 = (int(round(v * k)) for v in s)
        frames = a.reshape(FRAMES, FT, FT)[:, y0:y1, x0:x1]
        if not frames.any():
            errs.append("fire element %d never shows a flame" % i)
        if not frames.all(axis=0).any() and frames.sum() == 0:
            errs.append("fire element %d empty" % i)
    if n_fire == 0:
        errs.append("no fire elements")
    return errs


# ============================================================================ preview
def load(frame):
    """Model quads with the fire at one animation frame (heldrender draws each face with its own texture)."""
    import heldrender as hr
    return hr.load_model(ID, frame)


def preview(frame=5):
    """The four-panel sheet (fire at one frame), first-person cover over every frame, and a frame strip."""
    import heldrender as hr
    covers = []
    for f in range(FRAMES):
        m, tex, quads = load(f)
        covers.append(hr.panel_first_person(m, tex, quads)[1])
    m, tex, quads = load(frame)
    fp, st = hr.panel_first_person(m, tex, quads)
    tp = hr.panel_third_person(m, tex, quads)
    cl = hr.panel_close(m, tex, quads, yaw=CLOSE_VIEW[0], pitch=CLOSE_VIEW[1], roll=CLOSE_VIEW[2])
    spr = hr.panel_sprite(ID)
    mx = max(c["screen"] for c in covers)
    mz = max(c["zone"] for c in covers)
    hr.label(fp, "first person (frame %d)  covers %.1f%% of screen (max %.1f%% over %d frames), %.1f%% of the "
                 "crosshair zone" % (frame, 100 * st["screen"], 100 * mx, FRAMES, 100 * mz))
    hr.label(tp, "third person, side (ticks = 1 block)")
    hr.label(cl, "three-quarter close-up")
    hr.label(spr, "inventory sprite (32x32)")
    out = Image.new("RGB", (fp.width + tp.width, fp.height + cl.height + 40), (24, 24, 28))
    d = ImageDraw.Draw(out)
    d.text((10, 8), "%s   %d elements   texture %dx%d + fire %dx%d x %d frames @ %.2f s" % (
        ID, len(m["elements"]), FT, FT, FT, FT, FRAMES, FRAMETIME / 20), fill=(255, 255, 255), font=hr.font(22))
    out.paste(fp, (0, 40))
    out.paste(tp, (fp.width, 40))
    out.paste(cl, (0, 40 + fp.height))
    out.paste(spr, (fp.width, 40 + fp.height))
    os.makedirs(hk.PREVIEW_DIR, exist_ok=True)
    out.save(os.path.join(hk.PREVIEW_DIR, ID + ".png"))
    # frame strip: close-ups of every other frame, then first person at four frames
    tiles = []
    for f in range(0, FRAMES, 2):
        m, tex, quads = load(f)
        im = hr.panel_close(m, tex, quads, 480, 300, yaw=CLOSE_VIEW[0], pitch=CLOSE_VIEW[1], roll=CLOSE_VIEW[2])
        hr.label(im, "frame %d" % f, 16)
        tiles.append(im)
    for f in range(0, FRAMES, 4):
        m, tex, quads = load(f)
        im = hr.panel_first_person(m, tex, quads)[0].resize((480, 270), Image.NEAREST)
        hr.label(im, "first person, frame %d" % f, 16)
        tiles.append(im)
    strip = Image.new("RGB", (480 * 4, 300 * 2 + 270), (24, 24, 28))
    for k, im in enumerate(tiles):
        strip.paste(im, ((k % 4) * 480, (k // 4) * 300))
    strip.save(os.path.join(hk.PREVIEW_DIR, ID + "_frames.png"))
    return {"screen": mx, "zone": mz, "mean": float(np.mean([c["screen"] for c in covers]))}, len(m["elements"])
