"""Review sheet for the hair pass and the three Gillians (reads the real output files).

    python ModSource/tools/models/npcs/sheet_hair_gillians.py          # -> tools/preview/models/_hair_and_gillians.png
    python ModSource/tools/models/npcs/sheet_hair_gillians.py npcs     # just the hair rows (faster while iterating)

Top: one tile per NPC whose hair was reworked: a front head close-up, a side close-up (from the NPC's left) and a
back close-up, all at the same scale per tile, so hair silhouettes can be compared across characters.
Bottom: gillian, forest_gillian and evolving_gillian side by side at one shared scale (3/4 and side views, then
a large mask close-up of each).
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = os.path.dirname(HERE)
sys.path.insert(0, MODELS)

import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

import preview as pv  # noqa: E402
from geo import MODEL_DIR, ANIM_DIR, TEX_DIR  # noqa: E402

HAIR_IDS = ["soul_reaper", "captain_byakuya", "captain_soi_fon", "espada_nnoitra", "espada_nnoitra_released",
            "espada_ulquiorra", "espada_ulquiorra_released", "espada_ulquiorra_segunda", "privaron_dordoni",
            "privaron_dordoni_released", "expedition_survivor", "arrancar", "rukongai_merchant", "espada_starrk",
            "espada_grimmjow", "espada_grimmjow_released", "mod_soul_kon"]
GILLIANS = ["gillian", "forest_gillian", "evolving_gillian"]


def load(mid):
    g = json.load(open(os.path.join(MODEL_DIR, mid + ".geo.json")))
    t = Image.open(os.path.join(TEX_DIR, mid + ".png"))
    a = json.load(open(os.path.join(ANIM_DIR, mid + ".animation.json")))["animations"]
    return g, t, a


def head_views(mid, size=210):
    """Front, side (NPC's left, i.e. seen from +X) and back close-ups of the head and shoulders."""
    g, tex, _ = load(mid)
    bones = {b["name"]: b for b in g["minecraft:geometry"][0]["bones"]}
    hy = bones["head"]["pivot"][1]
    sy = hy / 24.0
    span = 22.0 * sy                       # head + long hair + hood
    s = size * 0.92 / span
    out = []
    for yaw, lab in ((0, "front"), (90, "side"), (180, "back")):
        V = pv.rx(math.radians(4))[:3, :3] @ pv.ry(math.radians(yaw))[:3, :3]
        p = V @ np.array([0, hy + 5.0 * sy, 0])
        im = pv.render(g, tex, {}, yaw, 4, (size, size), s, (p[0], p[1] - (size * 0.42) / s))
        ImageDraw.Draw(im).text((4, size - 14), lab, fill=(190, 190, 200))
        out.append(im)
    return out


def hair_rows(ids, cols=3, size=210):
    tiles = []
    for mid in ids:
        views = head_views(mid, size)
        tw = size * len(views)
        t = Image.new("RGB", (tw, size + 16), (16, 14, 20))
        for i, v in enumerate(views):
            t.paste(v, (i * size, 16))
        ImageDraw.Draw(t).text((4, 2), mid, fill=(235, 235, 240))
        tiles.append(t)
    rows = (len(tiles) + cols - 1) // cols
    W = cols * tiles[0].width + (cols - 1) * 6
    out = Image.new("RGB", (W, rows * (tiles[0].height + 6)), (8, 8, 12))
    for i, t in enumerate(tiles):
        out.paste(t, ((i % cols) * (t.width + 6), (i // cols) * (t.height + 6)))
    return out


def gillian_rows(W):
    data = [(mid,) + load(mid) for mid in GILLIANS]
    tallest = max(pv.model_extent(g)[1][1] for _, g, _, _ in data)
    H = 620
    s = H * 0.86 / tallest
    cw = W // 6
    body = Image.new("RGB", (W, H + 18), (16, 14, 20))
    d = ImageDraw.Draw(body)
    for i, (mid, g, tex, an) in enumerate(data):
        pose = pv.pose_at(an["misc.idle"], 0.0)
        for j, yaw in enumerate((-32, -90)):
            im = pv.render(g, tex, pose, yaw, 6, (cw, H), s, (0, 0))
            body.paste(im, ((i * 2 + j) * cw, 18))
        d.text((i * 2 * cw + 6, 3), "%s  %.1f blocks (3/4, side)" % (mid, pv.model_extent(g)[1][1] / 16),
               fill=(235, 235, 240))
    # mask close-ups, all at one scale
    MH = 300
    mw = W // 3
    masks = Image.new("RGB", (W, MH), (16, 14, 20))
    for i, (mid, g, tex, an) in enumerate(data):
        bones = {b["name"]: b for b in g["minecraft:geometry"][0]["bones"]}
        hb = bones["head"]
        hy = hb["pivot"][1]
        hz = hb["pivot"][2]
        ms = MH * 0.9 / 46.0
        yaw = -28
        V = pv.rx(math.radians(4))[:3, :3] @ pv.ry(math.radians(yaw))[:3, :3]
        p = V @ np.array([hb["pivot"][0], hy + 10.0, hz])
        im = pv.render(g, tex, pv.pose_at(an["misc.idle"], 0.0), yaw, 4, (mw, MH), ms, (p[0], p[1] - (MH * 0.42) / ms))
        masks.paste(im, (i * mw, 0))
    out = Image.new("RGB", (W, body.height + MH), (16, 14, 20))
    out.paste(body, (0, 0))
    out.paste(masks, (0, body.height))
    return out


def main(argv):
    hair = hair_rows(HAIR_IDS)
    parts = [hair]
    if "npcs" not in argv:
        parts.append(gillian_rows(hair.width))
    W = max(p.width for p in parts)
    out = Image.new("RGB", (W, sum(p.height for p in parts) + 24), (8, 8, 12))
    ImageDraw.Draw(out).text((6, 6), "Hair pass (front / side / back head close-ups) and the three Gillians at one "
                             "scale", fill=(240, 220, 160))
    y = 24
    for p in parts:
        out.paste(p, (0, y))
        y += p.height
    path = os.path.join(pv.OUT, "_hair_and_gillians.png")
    out.save(path)
    print(path, out.size)


if __name__ == "__main__":
    main(sys.argv[1:])
