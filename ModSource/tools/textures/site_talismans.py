"""Item icons (32x32) for the three locator talismans of the one-per-world sites (structure lane, Talismans.java).

    python ModSource/tools/textures/site_talismans.py [--sheet OUT.png]

Our own pixel art in the refreshed item style (STYLE.md): light from the top left, soft ramps per part, a coloured
outline from each part's darkest shade, crisp edges. Three different silhouettes so they read apart in the hotbar:
  seireitei_talisman     an ofuda: a tall cream paper strip with Seireitei-orange bands, brush strokes and a red seal,
                         hung from a red cord
  royal_palace_talisman  a gabled plaque in a gold frame with a three-tier gold palace on white, a violet tassel below
  las_noches_talisman    a jagged white shard of Hollow bone carved with the crescent moon over a dome, on a dark cord
Writes only these three files; --sheet also writes an 8x preview sheet.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, TOOLS)

import refresh as R  # noqa: E402
from pixlib import ITEM_DIR, Sprite, C, contact_sheet, ellipse_set, line_pts, poly_set  # noqa: E402

PAPER = R.soft_ramp("eee4c8", 5, spread=0.22, hue=0.02, sat=0.04, at=2)
ORANGE = R.soft_ramp("e0782c", 5, spread=0.35, hue=0.02, at=2)
RED = R.soft_ramp("c22a26", 5, spread=0.4, hue=0.02, at=2)
INK = R.soft_ramp("2a2630", 4, spread=0.4, at=1)
GOLD = R.soft_ramp("d8a42c", 6, spread=0.5, hue=0.02, at=2)
WOOD = R.soft_ramp("f4efe2", 5, spread=0.2, hue=0.02, sat=0.03, at=2)
VIOLET = R.soft_ramp("7a4cb8", 5, spread=0.4, hue=0.02, at=2)
BONE = R.soft_ramp("ebe6da", 6, spread=0.3, hue=0.02, sat=0.04, at=3)
TEAL = R.soft_ramp("3fc4b4", 4, spread=0.4, at=1)
CORD = R.soft_ramp("3a3440", 4, spread=0.4, at=2)


def _part(s, pts, rp, lo, hi, curve=0.3, light=(1.0, 1.0)):
    pts = set(pts)
    R.soft_shade(s, pts, rp, lo, hi, light=light, curve=curve)
    R.rim_light(s, pts, rp)
    R.shade_edge(s, pts, rp)
    return pts


def _cord(s, pts, rp):
    out = []
    for i in range(len(pts) - 1):
        for p in line_pts(*pts[i], *pts[i + 1]):
            if p not in out:
                out.append(p)
    for k, p in enumerate(out):
        s.put(*p, rp[2] if k % 2 else rp[1])
    return out


def _loop(s, cx, cy, rx, ry, rp, below=None, w=0.75):
    """A thin cord loop: lit on its top-left arc."""
    top = len(rp) - 1
    for y in range(int(cy - ry - 2), int(cy + ry + 3)):
        for x in range(int(cx - rx - 2), int(cx + rx + 3)):
            d = math.hypot((x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry)
            if abs(d - 1.0) * min(rx, ry) <= w and (below is None or y <= below):
                lit = -(x + 0.5 - cx) / rx - (y + 0.5 - cy) / ry
                s.put(x, y, rp[top - 1] if lit > 0.5 else rp[2] if lit > -0.5 else rp[1])


def seireitei_talisman():
    s = Sprite(32)
    _loop(s, 15.5, 3.2, 2.4, 2.4, RED, below=5, w=0.5)
    strip = {(x, y) for x in range(11, 21) for y in range(6, 30)}
    _part(s, strip, PAPER, 1, 4, curve=0.1)
    for y in (6, 7, 8, 27, 28, 29):                       # the Seireitei-orange bands top and bottom
        band = {(x, y) for x in range(11, 21)}
        for (x, yy) in band:
            s.put(x, yy, ORANGE[3] if y in (6, 27) else ORANGE[2] if x < 19 else ORANGE[1])
    for x in range(11, 21):
        s.put(x, 9, PAPER[1])                              # the band's shadow on the paper
    s.put(15, 6, RED[1])                                   # the cord's hole
    s.put(16, 6, RED[1])
    # brush strokes: a thick spine with strokes of uneven length and a sweep at its foot, our own mark (no writing)
    ink, wet = INK[1], INK[2]
    for y in range(11, 21):
        s.put(15, y, ink)
        s.put(16, y, wet if y < 19 else ink)
    for (x0, x1, y) in ((12, 19, 12), (13, 18, 15), (12, 17, 18)):
        for x in range(x0, x1 + 1):
            s.put(x, y, ink)
        s.put(x1, y + 1, ink)                              # the brush lifts with a hook at each stroke's end
    for (x, y) in ((14, 20), (13, 21), (17, 20), (18, 21)):
        s.put(x, y, ink)
    # the red seal stamp: a square with a pale cross cut into it
    for x in range(14, 18):
        for y in range(22, 26):
            s.put(x, y, RED[2] if (x, y) != (17, 25) else RED[1])
    for (x, y) in ((15, 23), (16, 23), (15, 24), (16, 24)):
        s.put(x, y, PAPER[3])
    R.finish_item(s, PAPER, ORANGE, RED, INK)
    return s


def royal_palace_talisman():
    s = Sprite(32)
    _cord(s, [(15, 0), (15, 4)], GOLD)
    _cord(s, [(16, 0), (16, 4)], GOLD)
    frame = poly_set([(15.5, 4), (25, 10), (25, 25), (6, 25), (6, 10)], 32, 32)
    inner = poly_set([(15.5, 7), (23, 11.5), (23, 23), (8, 23), (8, 11.5)], 32, 32)
    _part(s, frame - inner, GOLD, 1, 5, curve=0.2)
    _part(s, inner, WOOD, 1, 4, curve=0.1)
    # the palace: three gold tiers with a spire, on a base line
    tiers = [(10, 21, 22, 22), (11, 18, 20, 19), (12, 15, 19, 16), (13, 12, 18, 13)]
    for (x0, y0, x1, y1) in tiers:
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                s.put(x, y, GOLD[4] if y == y0 else GOLD[2])
            if x == x1:
                s.put(x, y1, GOLD[1])
    for (x0, y0, x1, _) in tiers[1:]:
        for x in range(x0 + 1, x1):
            s.put(x, y0 + 2, GOLD[1])                      # the walls under each roof
    s.put(15, 10, GOLD[5])
    s.put(15, 11, GOLD[3])
    s.put(16, 11, GOLD[2])
    # the violet tassel below the plaque
    _cord(s, [(15, 26), (15, 27)], VIOLET)
    tassel = {(x, y) for x in range(14, 18) for y in range(28, 32)} - {(14, 31), (17, 31)}
    _part(s, tassel, VIOLET, 0, 3, curve=0.1)
    for y in range(28, 32):
        if (14, y) in tassel or (16, y) in tassel:
            s.put(16, y, VIOLET[1])
    for x in range(14, 18):
        s.put(x, 28, GOLD[3])                              # the gold collar over the tassel
    R.finish_item(s, GOLD, WOOD, VIOLET)
    return s


def las_noches_talisman():
    s = Sprite(32)
    _loop(s, 16.0, 2.6, 2.0, 2.0, CORD, below=4, w=0.5)
    shard = poly_set([(16, 4), (21, 7), (26, 6), (24, 12), (27, 18), (22, 22), (23, 29), (16, 25), (9, 29),
                      (10, 22), (4, 18), (8, 12), (5, 6), (11, 7)], 32, 32)
    _part(s, shard, BONE, 1, 5, curve=0.0)
    # cracks across the bone (lit lower lip)
    for (x, y) in line_pts(24, 18, 21, 20):
        s.put(x, y, BONE[0])
        s.put(x, y + 1, BONE[4])
    for (x, y) in line_pts(6, 17, 9, 16):
        s.put(x, y, BONE[0])
    # the crescent moon of Hueco Mundo carved in
    moon = ellipse_set(15.5, 11.5, 4.6, 4.6) - ellipse_set(17.6, 10.2, 3.8, 3.8)
    for (x, y) in moon:
        s.put(x, y, INK[1] if (x + y) > 27 else INK[2])
    # the dome of Las Noches below it, in Hollow teal, on a base line
    dome = {(x, y) for (x, y) in ellipse_set(16.0, 23.0, 5.5, 5.0) if y <= 22}
    _part(s, dome, TEAL, 0, 2, curve=0.3)
    for x in range(10, 23):
        s.put(x, 23, TEAL[0])
    s.put(16, 17, TEAL[2])                                 # the spire on the dome
    R.finish_item(s, BONE, INK, TEAL, CORD)
    return s


DRAW = {
    "seireitei_talisman": seireitei_talisman,
    "royal_palace_talisman": royal_palace_talisman,
    "las_noches_talisman": las_noches_talisman,
}


def main(argv):
    paths = []
    for name, fn in DRAW.items():
        path = os.path.join(ITEM_DIR, name + ".png")
        fn().save(path)
        paths.append(path)
        print("wrote", path)
    if "--sheet" in argv:
        out = argv[argv.index("--sheet") + 1]
        contact_sheet(paths, out, scale=8, cols=3)
        print("sheet", out)


if __name__ == "__main__":
    main(sys.argv[1:])
