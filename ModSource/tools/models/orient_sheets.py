"""Orientation sheets for every GeckoLib mob model (reads the real output files).

Writes tools/preview/orientation/mobs_<n>.png. Each mob gets three views of its rest pose:
  FRONT  camera in front of the mob (the mob's file -Z side faces the camera)
  SIDE   camera on the mob's right; the mob's front points to the RIGHT of the panel
  TOP    camera above; the mob's front points UP the panel
Markers: green arrow = forward (file -Z, the way GeoEntityRenderer makes the mob face), red dot = the mob's own LEFT
(file +X), blue dot = in front of the face, yellow line = ground (y = 0), grey box = the hitbox from registry.HITBOX.
A correctly built mob has its face toward the blue dot, its *_left limbs by the red dot, and its feet on the yellow line.

Usage: python orient_sheets.py [id ...]
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from geo import MODEL_DIR, TEX_DIR, TOOLS  # noqa: E402
from preview import render, rx, ry, model_extent  # noqa: E402
from registry import HITBOX  # noqa: E402

OUT = os.path.join(TOOLS, "preview", "orientation")
CELL = 210
VIEWS = [("FRONT", 0.0, 0.0), ("SIDE (right)", -90.0, 0.0), ("TOP (front up)", 180.0, -90.0)]


def proj(V, p):
    return V @ np.asarray(p, dtype=float)


def panel(mid, geo, tex, label, yaw, pitch):
    lo, hi = model_extent(geo)
    hb = HITBOX.get(mid, (1, 2))
    hw = hb[0] * 8
    lo = np.minimum(lo, [-hw - 3, 0, -hw - 3])
    hi = np.maximum(hi, [hw + 3, hb[1] * 16, hw + 3])
    V = rx(math.radians(pitch))[:3, :3] @ ry(math.radians(yaw))[:3, :3]
    corners = [proj(V, (x, y, z)) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2] - 4, hi[2])]
    xs = [c[0] for c in corners]
    ys = [c[1] for c in corners]
    span = max(max(xs) - min(xs), max(ys) - min(ys)) * 1.12
    s = CELL * 0.86 / span
    cx = (max(xs) + min(xs)) / 2
    # render() maps screen y = H*0.92 - (p.y - cy)*s ; put the projected box bottom near the panel bottom
    cy = min(ys) - span * 0.02
    im = render(geo, tex, {}, yaw, pitch, (CELL, CELL), s, (cx, cy))
    d = ImageDraw.Draw(im)

    def scr(p):
        q = proj(V, p)
        return (CELL / 2 + (q[0] - cx) * s, CELL * 0.92 - (q[1] - cy) * s)

    mid_y = (lo[1] + hi[1]) / 2
    # hitbox
    hh = hb[1] * 16
    box = [(-hw, 0, -hw), (hw, 0, -hw), (hw, 0, hw), (-hw, 0, hw), (-hw, hh, -hw), (hw, hh, -hw), (hw, hh, hw), (-hw, hh, hw)]
    edges = [(0, 1), (1, 2), (2, 3), (3, 0), (4, 5), (5, 6), (6, 7), (7, 4), (0, 4), (1, 5), (2, 6), (3, 7)]
    for a, b in edges:
        d.line([scr(box[a]), scr(box[b])], fill=(120, 120, 130), width=1)
    # ground line
    if label != "TOP (front up)":
        g0, g1 = scr((lo[0] - 4, 0, 0)), scr((hi[0] + 4, 0, 0))
        if label.startswith("SIDE"):
            g0, g1 = scr((0, 0, lo[2] - 4)), scr((0, 0, hi[2] + 4))
        d.line([(0, g0[1]), (CELL, g1[1])], fill=(240, 210, 40), width=1)
    # forward arrow along -Z from the centre at ground level
    a0 = scr((0, 0.5, 0))
    a1 = scr((0, 0.5, lo[2] - 3))
    d.line([a0, a1], fill=(60, 230, 90), width=3)
    d.ellipse([a1[0] - 4, a1[1] - 4, a1[0] + 4, a1[1] + 4], fill=(60, 230, 90))
    # red = mob's left (+X), blue = in front of the face
    r = scr((hi[0] + 2, mid_y, 0))
    b = scr((0, mid_y, lo[2] - 2))
    d.ellipse([r[0] - 5, r[1] - 5, r[0] + 5, r[1] + 5], fill=(235, 50, 50))
    d.ellipse([b[0] - 5, b[1] - 5, b[0] + 5, b[1] + 5], fill=(60, 110, 255))
    d.text((3, 2), label, fill=(220, 220, 230))
    return im


def sheet(ids, n):
    per_row = 2
    rows = (len(ids) + per_row - 1) // per_row
    W = per_row * (CELL * 3 + 8)
    H = rows * (CELL + 16) + 4
    out = Image.new("RGB", (W, H), (14, 12, 18))
    d = ImageDraw.Draw(out)
    for i, mid in enumerate(ids):
        geo = json.load(open(os.path.join(MODEL_DIR, mid + ".geo.json")))
        tex = Image.open(os.path.join(TEX_DIR, mid + ".png"))
        x0 = (i % per_row) * (CELL * 3 + 8)
        y0 = (i // per_row) * (CELL + 16)
        d.text((x0 + 4, y0 + 2), mid, fill=(255, 255, 255))
        for j, (label, yaw, pitch) in enumerate(VIEWS):
            out.paste(panel(mid, geo, tex, label, yaw, pitch), (x0 + j * CELL, y0 + 14))
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, "mobs_%d.png" % n)
    out.save(p)
    print("wrote", p)


def main(ids):
    ids = ids or sorted(f[:-9] for f in os.listdir(MODEL_DIR) if f.endswith(".geo.json"))
    chunk = 8
    for k in range(0, len(ids), chunk):
        sheet(ids[k:k + chunk], k // chunk + 1)


if __name__ == "__main__":
    main(sys.argv[1:])
