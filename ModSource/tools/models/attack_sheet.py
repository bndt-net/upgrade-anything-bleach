"""Pose sheet of the Hollows' attack animations (Design/MobAttacks.md).

For each mob of the roster: the rest pose, then the pose at the hit time of attack.strike, attack.cast,
attack.special and attack.special2 (whichever the animation file has), read from the real files on disk and
drawn with preview.render. Hit times come from attacks_hollow.HITS (the timing class of each attack).

    python ModSource/tools/models/attack_sheet.py [id ...]       # default: the 20 Hollows
Writes Design/sheets/attack_poses_hollows.png (or, with ids, tools/preview/attacks/<ids>.png).
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from geo import MODEL_DIR, ANIM_DIR, TEX_DIR, TOOLS  # noqa: E402
import preview as pv  # noqa: E402
import attacks_hollow as ah  # noqa: E402
from anim_patch import GeoRig  # noqa: E402

PROJECT = os.path.dirname(os.path.dirname(TOOLS))
SHEET = os.path.join(PROJECT, "Design", "sheets", "attack_poses_hollows.png")
CELL = 230
BG = (196, 198, 204)
NAMES = ("attack.strike", "attack.cast", "attack.special", "attack.special2")


def font(size):
    for f in ("arialbd.ttf", "arial.ttf", "DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            pass
    return ImageFont.load_default()


def plain(img):
    """preview.render draws a dark gradient; swap it for the plain sheet colour."""
    a = np.asarray(img).astype(np.int16)
    out = a.copy()
    H = a.shape[0]
    gy = np.linspace(0, 1, H)[:, None]
    grad = (np.array([46, 44, 58]) * (1 - gy) + np.array([22, 20, 28]) * gy)
    grad = np.floor(grad + 1e-9).astype(np.int16)
    m = np.all(np.abs(a - grad[:, None, :]) <= 1, axis=2)
    out[m] = BG
    return Image.fromarray(out.astype(np.uint8), "RGB")


def cells_for(mid, yaw=-58, pitch=10):
    geo = json.load(open(os.path.join(MODEL_DIR, mid + ".geo.json"), encoding="utf-8"))
    anims = json.load(open(os.path.join(ANIM_DIR, mid + ".animation.json"), encoding="utf-8"))["animations"]
    tex = Image.open(os.path.join(TEX_DIR, mid + ".png"))
    lo, hi = pv.model_extent(geo)
    span = max(hi[1] - min(0, lo[1]), hi[0] - lo[0], hi[2] - lo[2]) * 1.35
    cy = min(0, lo[1]) - span * 0.05
    scale = CELL * 0.86 / span
    if mid in ah.BUILDERS and mid not in ah.HITS:
        ah.build(GeoRig(mid), mid)          # fills HITS and TITLES
    hits = ah.HITS.get(mid, {})
    rest = pv.pose_at(anims["misc.idle"], 0) if "misc.idle" in anims else {}     # idle hides an attack-only weapon
    out = [("idle", pv.render(geo, tex, rest, yaw, pitch, (CELL, CELL), scale, (0, cy)))]
    for name in NAMES:
        if name not in anims or (hits and name not in hits):
            continue                        # (a mob without a ranged shot keeps its old attack.cast; not shown)
        cls, t = hits.get(name, ("?", anims[name].get("animation_length", 1) * 0.5))
        im = pv.render(geo, tex, pv.pose_at(anims[name], t), yaw, pitch, (CELL, CELL), scale, (0, cy))
        title = ah.TITLES.get(mid, {}).get(name, "")
        out.append(("%s  %s %.2fs" % (name, cls, t), im, title))
    return out


def main(ids):
    ids = ids or list(ah.ROSTER)
    f1, f2 = font(15), font(12)
    rows = []
    for mid in ids:
        cells = cells_for(mid)
        row = Image.new("RGB", (5 * (CELL + 4) + 150, CELL + 40), BG)
        d = ImageDraw.Draw(row)
        d.text((8, CELL // 2 - 10), mid, fill=(20, 20, 26), font=f1)
        x = 150
        for c in cells:
            label, im = c[0], plain(c[1])
            row.paste(im, (x, 36))
            d.text((x + 4, 2), label, fill=(20, 20, 26), font=f2)
            if len(c) > 2 and c[2]:
                d.text((x + 4, 18), c[2], fill=(90, 30, 30), font=f2)
            x += CELL + 4
        rows.append(row)
    sheet = Image.new("RGB", (rows[0].width, sum(r.height + 6 for r in rows)), (150, 152, 160))
    y = 0
    for r in rows:
        sheet.paste(r, (0, y))
        y += r.height + 6
    if ids == list(ah.ROSTER):
        out = SHEET
    else:
        out = os.path.join(TOOLS, "preview", "attacks", "_".join(ids)[:80] + ".png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sheet.save(out)
    print(out)
    return out


if __name__ == "__main__":
    main(sys.argv[1:])
