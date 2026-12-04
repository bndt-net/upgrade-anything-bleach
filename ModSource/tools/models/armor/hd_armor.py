"""High-detail pass for the armour textures: the pass tools/models/hd_paint.py gives the Hollows, for armour.

Usage:  python ModSource/tools/models/armor/hd_armor.py [item ...] [--k 4]        (default: every armour item)
Run it after geo_armor.py or after a Blockbench script has written an item (both write the plain texture, 2 pixels
per model unit). The model file is not touched: GeckoLib scales the picture by the size the model states, so only
the PNG grows, K times in each direction.

The plain texture is kept in tools/models/armor/base/<item>.png and is what this pass starts from. When the
picture in the mod has the size the model states it is a new plain one: it replaces the copy in base/. So the
pass can be run again at any time and gives the same result.

What it does to every face of every cube:
  * enlarges what is drawn there colour by colour, with rounded instead of stair-stepped outlines (a lozenge
    becomes a lozenge, a stripe stays straight); nothing is blended, so no new in-between colours appear;
  * lays a hard-edged surface pattern over it, looked up in model space so it runs on from cube to cube:
    cloth hangs in folds (a dark crease with a lit lip, broad light and dark lengths) and shows its weave; bone
    and ivory (the Hollow sets) get growth plates a shade apart, cracks along their borders with a lit lip,
    stains and pits; anything else a faint crisp mottle;
  * darkens, in two hard-edged bands, what lies close under another part of the same item (a collar on a
    chest, a sash on a robe);
  * snaps the result to a few tone steps with a 4 x 4 ordered dither, the way hd_paint.py does.
Smooth gradients and soft noise are left out on purpose: at this size they only read as blur.
Deterministic.
"""
import os
import sys
import zlib
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, ".."))

import geo_armor as gx  # noqa: E402
import geo_view as gv  # noqa: E402
import hd_paint as hd  # noqa: E402  (noise, lines, cells: shared with the Hollows)
import hd_npc  # noqa: E402  (upscale_labels)

BASE_DIR = os.path.join(HERE, "base")

# ----------------------------------------------------------------------------- tuning
K_ARMOR = 4              # texels per plain texel: 8 per model unit, the same fineness as the NPCs
TONE_STEP = 0.03         # tones are snapped to steps of this size and dithered between them
LIFT = 105.0             # how many of 255 one whole unit of tone moves a dark colour ...
LIFT_BY_LIGHT = 0.55     # ... plus this share of the colour's own lightness
FOLD_TONE = (0.05, 0.065)        # lit and shaded lengths of a fold
CREASE = (0.14, 0.07)            # the dark line of a crease, its lit lip
WEAVE = 0.026                    # over-and-under of the threads, 2 x 2 texels
THREAD = 0.02                    # a darker row every fourth texel
MOTTLE = 0.02                    # crisp 2 x 2 mottle on plain surfaces
AO_REACH = 0.7                   # model units over which a neighbouring part casts its shadow
AO_BANDS = ((0.3, 0.045), (0.72, 0.055))     # (how close 0..1, how much darker): two hard-edged bands
PLATE_SIZE = 3.4                 # bone: model units across one growth plate
PLATE_TONE = 0.02                # plates differ by a shade
CRACK = (0.07, 0.20, 0.06)       # bone: half width of a crack in plates, its dark, its lit lip
STAIN = 0.035
PIT = (0.988, 0.11, 0.05)        # bone: share of 2 x 2 spots left alone, the pit's dark, the light under it
MAX_COLOURS = 40                 # a face with more colours than this is noise already: enlarged as it is
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + 0.5) / 16.0
PLATE_ITEMS = {i for i, s in gx.ITEM_SET.items() if s in gx.PLATE}


def plain_texture(item):
    """The item's plain texture as an RGBA array, refreshing the copy in base/ when the mod holds a new one."""
    it = gv.item(item)
    asset = os.path.join(gx.TEX_DIR, item + ".png")
    kept = os.path.join(BASE_DIR, item + ".png")
    im = Image.open(asset).convert("RGBA")
    if im.size == (it.tex_w, it.tex_h):
        os.makedirs(BASE_DIR, exist_ok=True)
        im.save(kept, optimize=False)
    elif os.path.exists(kept):
        im = Image.open(kept).convert("RGBA")
        if im.size != (it.tex_w, it.tex_h):
            raise SystemExit("%s: base/%s.png does not fit the model; write the item again first" % (item, item))
    else:
        raise SystemExit("%s: no plain texture to start from; write the item again first" % item)
    return np.asarray(im)


def enlarge(tile, K):
    """A piece of the plain texture K times larger, outlines rounded, colours untouched."""
    code = hd_npc.pack_rgba(tile)
    if len(np.unique(code)) > MAX_COLOURS:
        return hd.nearest(tile, K)
    return hd_npc.unpack_rgba(hd_npc.upscale_labels(code, K))


def kinds(rgb, plate):
    """0 cloth, 1 bone or ivory, 2 plain (metal, wood, gems) for every texel."""
    c = rgb.astype(np.float64) / 255.0
    hi, lo = c.max(-1), c.min(-1)
    sat = (hi - lo) / np.maximum(hi, 1e-6)
    lum = c.mean(-1)
    out = np.zeros(rgb.shape[:2], np.int8)
    warm = (c[..., 0] >= c[..., 1]) & (c[..., 1] >= c[..., 2])
    out[(sat > 0.5) & warm & (lum > 0.3)] = 2                          # gold, brass, wood
    if plate:
        out[(lum > 0.5) & (sat < 0.38)] = 1
    return out


def cloth(P, N, ii, jj, seed):
    side = np.abs(N[1]) < 0.7                                           # cloth hangs: folds run down the sides only
    dv = np.zeros(P.shape[:2])
    if side:
        fold = hd.vnoise(P * (0.5, 0.07, 0.5), 1.0, seed)
        dv += FOLD_TONE[0] * (fold > 0.4) - FOLD_TONE[1] * (fold < -0.4)
        m = hd.vnoise(P * (0.42, 0.05, 0.42), 1.0, seed + 3)
        dv += -CREASE[0] * (np.abs(m) < 0.03) + CREASE[1] * ((m >= 0.03) & (m < 0.075))
    dv += WEAVE * (((ii // 2 + jj // 2) % 2) - 0.5)
    dv -= THREAD * (jj % 4 == 3)
    return dv


def bone(P, ii, jj, seed):
    edge, tone, lift = hd.worley(P, PLATE_SIZE, seed)
    dv = PLATE_TONE * np.sign(tone) * (np.abs(tone) > 0.45)
    where = hd.vnoise(P, 1 / 4.5, seed + 2) > 0.12                     # cracks run along plate borders, in places
    crack = (edge < CRACK[0]) & where
    dv = dv - CRACK[1] * crack + CRACK[2] * ((edge >= CRACK[0]) & (edge < 2.2 * CRACK[0]) & where & (lift < 0))
    dv = dv - STAIN * (hd.vnoise(P, 1 / 2.6, seed + 9) > 0.42)
    zero = np.zeros_like(ii)
    dv = dv - PIT[1] * (hd._hash(ii // 2, jj // 2, zero, seed + 6) > PIT[0])
    dv = dv + PIT[2] * (hd._hash(ii // 2, (jj - 2) // 2, zero, seed + 6) > PIT[0])
    return dv


def plain(P, ii, jj, seed):
    return MOTTLE * np.sign(hd._hash(ii // 2, jj // 2, np.zeros_like(ii), seed + 17)) * 0.5


def shadow(Pm, N, boxes, self_i):
    """0..1: how close another part of the item lies over each point."""
    Q = Pm + N * (AO_REACH * 0.5)
    flat = Q.reshape(-1, 3)
    mid = flat.mean(0)
    reach = np.linalg.norm(flat - mid, axis=1).max() + AO_REACH
    best = np.full(len(flat), AO_REACH)
    me = boxes[self_i]
    for j, b in enumerate(boxes):
        if j == self_i or b["part"] == me["part"] or np.linalg.norm(b["mid"] - mid) > b["rad"] + reach:
            continue
        q = (flat - b["pivot"]) @ gx.G                       # into the bone space of that box
        if b["R"] is not None:
            q = (q - b["o"]) @ b["R"] + b["o"]
        d = np.maximum(b["lo"] - q, q - b["hi"])
        dist = np.linalg.norm(np.maximum(d, 0.0), axis=1) + np.minimum(d.max(1), 0.0)
        best = np.minimum(best, np.maximum(dist, 0.0))
    return (1.0 - best / AO_REACH).reshape(Pm.shape[:2])


def paint(item, K=K_ARMOR):
    it = gv.item(item)
    base = plain_texture(item)
    out = hd.nearest(base, K).copy()
    seed = zlib.crc32(item.split("_")[0].encode()) & 0xFFFF          # one cloth for the pieces of a set
    plate = item in PLATE_ITEMS
    boxes = []
    for b in it.boxes:
        piv = np.asarray(gx.PIVOT[b.bone], float)
        mid = piv + gx.G @ b.world((b.lo + b.hi) / 2)
        boxes.append(dict(part=b.chain[0] if b.chain else "shell:" + b.bone, pivot=piv, R=b.R, o=b.o, lo=b.lo, hi=b.hi,
                          mid=mid, rad=float(np.linalg.norm(b.hi - b.lo)) / 2))
    faces = 0
    for bi, b in enumerate(it.boxes):
        piv = np.asarray(gx.PIVOT[b.bone], float)
        for f, (x, y, w, h) in b.uv.items():
            x0, y0 = int(round(min(x, x + w))), int(round(min(y, y + h)))
            wi, hi = int(round(abs(w))), int(round(abs(h)))
            if wi <= 0 or hi <= 0:
                continue
            tile = base[y0:y0 + hi, x0:x0 + wi]
            if tile.shape[:2] != (hi, wi) or not tile[..., 3].any():
                continue
            big = enlarge(tile, K).astype(np.float64)
            ii, jj = np.meshgrid(np.arange(wi * K), np.arange(hi * K))
            a = ((x0 + (ii + 0.5) / K) - x) / w
            c = ((y0 + (jj + 0.5) / K) - y) / h
            q = b.face_quad(f)
            Pk = q[0] + a[..., None] * (q[1] - q[0]) + c[..., None] * (q[3] - q[0])
            Pm = piv + Pk @ gx.G
            N = gx.G @ b.normal(f)
            gi, gj = ii + x0 * K, jj + y0 * K                            # the weave keeps to the picture's own grid
            kind = kinds(big[..., :3], plate)
            dv = np.where(kind == 0, cloth(Pm, N, gi, gj, seed), plain(Pm, gi, gj, seed))
            if (kind == 1).any():
                dv = np.where(kind == 1, bone(Pm, gi, gj, seed), dv)
            near = shadow(Pm, N, boxes, bi)
            for close, dark in AO_BANDS:
                dv = dv - dark * (near > close)
            t = dv / TONE_STEP
            lo = np.floor(t)
            dv = (lo + ((t - lo) > BAYER[gj % 4, gi % 4])) * TONE_STEP
            rgb = big[..., :3]
            lum = np.maximum(rgb.mean(-1, keepdims=True), 1.0)
            tint = rgb / lum if rgb.max() > 0 else np.ones_like(rgb)
            rgb = rgb + dv[..., None] * (LIFT + LIFT_BY_LIGHT * lum) * np.where(lum > 8, tint, 1.0)
            big[..., :3] = np.clip(np.round(rgb), 0, 255)
            out[y0 * K:(y0 + hi) * K, x0 * K:(x0 + wi) * K] = big.astype(np.uint8)
            faces += 1
    Image.fromarray(out, "RGBA").save(os.path.join(gx.TEX_DIR, item + ".png"), optimize=False)
    return item, faces, out.shape[1], out.shape[0]


def _one(args):
    return paint(*args)


def main(argv):
    K = K_ARMOR
    if "--k" in argv:
        K = int(argv[argv.index("--k") + 1])
        argv = [a for i, a in enumerate(argv) if a != "--k" and (i == 0 or argv[i - 1] != "--k")]
    items = [a for a in argv if not a.startswith("--")] or list(gx.ITEMS)
    with ProcessPoolExecutor() as ex:
        for item, faces, w, h in ex.map(_one, [(i, K) for i in items]):
            print("%-24s %4d faces  %4d x %-4d" % (item, faces, w, h))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
