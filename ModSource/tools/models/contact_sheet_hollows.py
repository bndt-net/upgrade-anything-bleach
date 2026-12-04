"""Hollow contact sheet: every roster mob side by side at true relative scale, one row per class.

python contact_sheet_hollows.py  ->  tools/preview/models/_hollow_contact_sheet.png
Each cell shows the idle pose from a 3/4 view on a shared ground line; the red bracket is the hitbox height.
"""
import json
import os

from PIL import Image, ImageDraw

import preview as pv
from geo import MODEL_DIR, ANIM_DIR, TEX_DIR
from registry import HITBOX

PPB = 30                      # pixels per block (16 model units)
GROUPS = [
    ("Hollow", ["fishbone_d", "hexapodus", "acidwire", "shrieker", "grand_fisher"]),
    ("Gillian", ["gillian", "forest_gillian", "evolving_gillian", "hooleer", "runuganga"]),
    ("Adjuchas", ["adjuchas_grimmjow", "adjuchas_shawlong", "adjuchas_yylfordt",
                  "adjuchas_apacci", "adjuchas_sung_sun"]),
    ("Vasto Lorde", ["vasto_harribel", "vasto_baraggan", "vasto_ulquiorra", "vasto_white", "vasto_horned"]),
    ("Plus", ["plus"]),
]
YAW, PITCH = -32, 8


def load(mid):
    geo = json.load(open(os.path.join(MODEL_DIR, mid + ".geo.json")))
    tex = Image.open(os.path.join(TEX_DIR, mid + ".png"))
    anims = json.load(open(os.path.join(ANIM_DIR, mid + ".animation.json")))["animations"]
    pose = pv.pose_at(anims["misc.idle"], 0.0) if "misc.idle" in anims else {}
    return geo, tex, pose


def main():
    s = PPB / 16.0
    rows = []
    for label, ids in GROUPS:
        cells, tallest = [], 0.0
        for mid in ids:
            geo, tex, pose = load(mid)
            lo, hi = pv.model_extent(geo)
            rx = max(abs(lo[0]), abs(hi[0]))
            rz = max(abs(lo[2]), abs(hi[2]))
            wpx = int(2 * max((rx * rx + rz * rz) ** 0.5, HITBOX[mid][0] * 8) * s) + 24
            tallest = max(tallest, hi[1], HITBOX[mid][1] * 16)
            cells.append((mid, geo, tex, pose, max(wpx, 130)))
        hpx = int(tallest * s / 0.88) + 30
        imgs = []
        for mid, geo, tex, pose, wpx in cells:
            im = pv.render(geo, tex, pose, YAW, PITCH, (wpx, hpx), s, (0, 0))
            d = ImageDraw.Draw(im)
            g = int(hpx * 0.92)
            hb = HITBOX[mid][1] * PPB
            d.line([(4, g), (4, g - hb)], fill=(200, 60, 60), width=2)
            d.line([(4, g - hb), (10, g - hb)], fill=(200, 60, 60), width=2)
            d.line([(0, g), (wpx, g)], fill=(90, 90, 100))
            d.text((12, hpx - 16), mid, fill=(220, 220, 220))
            imgs.append(im)
        rows.append((label, imgs, hpx))
    W = max(sum(i.width for i in imgs) for _, imgs, _ in rows) + 110
    H = sum(h for _, _, h in rows) + 40
    sheet = Image.new("RGB", (W, H), (18, 17, 24))
    d = ImageDraw.Draw(sheet)
    d.text((8, 8), "Hollow roster at true relative scale (%d px per block); red bar = hitbox height" % PPB,
           fill=(230, 230, 230))
    y = 30
    for label, imgs, h in rows:
        d.text((8, y + h // 2), label, fill=(240, 200, 120))
        x = 110
        for im in imgs:
            sheet.paste(im, (x, y))
            x += im.width
        y += h + 2
    out = os.path.join(pv.OUT, "_hollow_contact_sheet.png")
    sheet.save(out)
    print(out, sheet.size)


if __name__ == "__main__":
    main()
