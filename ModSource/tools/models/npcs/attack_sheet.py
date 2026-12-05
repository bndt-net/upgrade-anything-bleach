"""Pose sheet of the fighters' attacks: for every file, the pose at the hit time of strike, cast, special and
special2 (Jidanbo: slam), labelled with the fighter and the attack, on a plain background.

    python ModSource/tools/models/npcs/attack_sheet.py                 # all -> Design/sheets/attack_poses_npcs.png
    python ModSource/tools/models/npcs/attack_sheet.py --live ids...   # from the clips in memory (nothing written)
                                                                       #   -> tools/preview/models/_attacks_live.png
    --wind   also draws the wind-up pose (just before the hit) of each attack

Renders with tools/models/preview.py (imported, not changed).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = os.path.dirname(HERE)
for _p in (MODELS, HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

import geo  # noqa: E402
import preview as pv  # noqa: E402
import attacks  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MODELS)))        # project root
OUT = os.path.join(ROOT, "Design", "sheets", "attack_poses_npcs.png")
TW, TH = 230, 270
BG = (236, 234, 230)


def short(mid):
    return (mid.replace("captain_", "").replace("espada_", "").replace("privaron_", "")
            .replace("_released", " (rel.)").replace("_segunda", " (Segunda)"))


def tiles_for(mid, live, wind):
    with open(os.path.join(geo.MODEL_DIR, mid + ".geo.json"), encoding="utf-8") as f:
        g = json.load(f)
    tex = Image.open(os.path.join(geo.TEX_DIR, mid + ".png"))
    if live:
        import generate_npcs  # noqa: F401
        from humanoid import NPCS
        m = NPCS[mid]()
        anims = {c.name: c.json() for c in attacks.build_clips(m, mid)}
    else:
        with open(os.path.join(geo.ANIM_DIR, mid + ".animation.json"), encoding="utf-8") as f:
            anims = json.load(f)["animations"]
    lo, hi = pv.model_extent(g)
    span = max(hi[1] - min(0, lo[1]), (hi[0] - lo[0]) * 0.8) * 1.22
    s = TH * 0.80 / span
    out = []
    for mv in attacks.moves(mid):
        a = anims.get(mv.name)
        times = [("hit", mv.hit)]
        if getattr(mv, "hit_alt", None):
            times.append(("hit", mv.hit_alt))
        if wind:
            times.insert(0, ("wind", max(0.0, mv.hit - (0.2 if mv.cls != attacks.MOTION else 0.13))))
        for tag, t in times:
            im = pv.render(g, tex, pv.pose_at(a, t), 45, 8, (TW, TH), s, (0, -span * 0.06), bg=True)
            a_ = np.asarray(im).copy()          # plain background: the renderer leaves it black
            a_[(a_ == 0).all(axis=2)] = BG
            bgim = Image.fromarray(a_)
            d = ImageDraw.Draw(bgim)
            d.text((4, 3), short(mid), fill=(20, 20, 26))
            d.text((4, 15), "%s  %s" % (mv.name.replace("attack.", ""), mv.title), fill=(60, 40, 120))
            d.text((4, TH - 14), "%s %.2fs  %s, %.1fs" % (tag, t, mv.cls, mv.length), fill=(90, 90, 96))
            out.append(bgim)
    return out


def main(argv):
    live = "--live" in argv
    wind = "--wind" in argv
    ids = [a for a in argv if not a.startswith("--")] or list(attacks.ROSTER)
    rows = []
    for mid in ids:
        rows.append(tiles_for(mid, live, wind))
    per = max(len(r) for r in rows)
    pair = 2 if per <= 5 and len(rows) > 6 else 1           # two fighters side by side on the full sheet
    cols = per * pair
    nrows = (len(rows) + pair - 1) // pair
    sheet = Image.new("RGB", (cols * TW, nrows * TH), BG)
    d = ImageDraw.Draw(sheet)
    for i, r in enumerate(rows):
        y = (i // pair) * TH
        x0 = (i % pair) * per * TW
        for j, im in enumerate(r):
            sheet.paste(im, (x0 + j * TW, y))
        d.line([(x0, y), (x0 + per * TW, y)], fill=(180, 178, 172))
        d.line([(x0, y), (x0, y + TH)], fill=(120, 118, 112) if i % pair else (180, 178, 172), width=2 if i % pair else 1)
    out = OUT if not live else os.path.join(pv.OUT, "_attacks_live.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sheet.save(out)
    print(out)


if __name__ == "__main__":
    main(sys.argv[1:])
