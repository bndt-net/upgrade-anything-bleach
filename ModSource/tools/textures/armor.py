"""Worn Shihakusho armour layers (drawn by garments.set_shihakusho) and the
Resonance / Frozen mob-effect icons (18x18).

Vanilla 64x32 layer layout used here (box UVs):
  leg  u=0,  v=16 : top 4..8, bottom 8..12 (y16..20); sides y20..32:
                    outer 0..4, front 4..8, inner 8..12, back 12..16
  body u=16, v=16 : top 20..28, bottom 28..36 (y16..20); sides y20..32:
                    right 16..20, front 20..28, left 28..32, back 32..40
  arm  u=40, v=16 : top 44..48, bottom 48..52 (y16..20); sides y20..32:
                    outer 40..44, front 44..48, inner 48..52, back 52..56
  head (0..32, 0..16) is left fully transparent.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pixlib import *  # noqa: E402,F401,F403

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import garments  # noqa: E402

EQUIP = os.path.join(TEX, "entity", "equipment")
EFFECT_DIR = os.path.join(TEX, "mob_effect")


import refresh as R  # noqa: E402

STEEL = R.soft_ramp(C("b8c2cc"), 5, 0.45)
REISHI = R.soft_ramp(C("6ec8f0"), 5, 0.45)
ICE = R.soft_ramp(C("9cd8f4"), 6, 0.40)
HILT = R.soft_ramp(C("2b3f78"), 4, 0.40)
BRASS = R.soft_ramp(C("d6a83c"), 4, 0.40)


def resonance():
    """Resonance (refresh style): a small sword pointing up-right, a clean two-tone spiral of pale reishi wound
    round it, sparkles as tiny crosses; each part outlined in its own ink."""
    s = Sprite(18)
    for i in range(3, 11):                                     # blade: lit upper edge, shaded lower edge
        s.put(5 + i, 12 - i, STEEL[4] if i < 9 else STEEL[3])
        s.put(6 + i, 12 - i, STEEL[2])
    s.put(15, 3, STEEL[4])
    for (x, y) in [(6, 10), (7, 11), (8, 12)]:
        s.put(x, y, BRASS[3] if x == 6 else BRASS[2] if x == 7 else BRASS[1])     # guard
    for (x, y) in [(5, 12), (4, 13)]:
        s.put(x, y, HILT[2] if x == 5 else HILT[1])
    s.put(3, 14, BRASS[2])
    spiral = []
    for k in range(0, 260):
        a = math.radians(k * 2.4)
        r = 2.6 + k / 260 * 5.0
        p = (int(round(8.5 + r * math.cos(a))), int(round(8.5 + r * math.sin(a) * 0.9)))
        if p not in spiral:
            spiral.append(p)
    for i, p in enumerate(spiral):
        if not s.has(*p):
            s.put(*p, REISHI[4] if (i // 6) % 3 else REISHI[2])
    for (x, y) in [(2, 3), (16, 15)]:
        s.put(x, y, C("ffffff"))
    R.finish_item(s, STEEL, REISHI, HILT, BRASS)
    return s


def frozen():
    """Frozen (refresh style): a small figure locked in a block of ice: the ice shaded softly from the top-left
    with two crisp glint lines, the figure a dark silhouette inside, a snowflake over the corner."""
    s = Sprite(18)
    block = poly_set([(3, 6), (6, 3), (13, 3), (13, 14), (11, 16), (3, 16)])
    R.soft_shade(s, block, ICE, 1, 5)
    R.rim_light(s, block, ICE)
    R.shade_edge(s, block, ICE)
    for (x, y) in R.line_pts(5, 13, 10, 8) + R.line_pts(6, 15, 11, 10):
        if (x, y) in block:
            s.put(x, y, ICE[5])                                # two glint lines across the face
    fig = C("1e3c78")
    for (x, y) in ellipse_set(7.5, 7.5, 1.6, 1.6):
        s.put(x, y, fig)
    for (x, y) in [(6, 10), (7, 10), (8, 10), (9, 10), (5, 11), (6, 11), (7, 11), (8, 11), (9, 11), (10, 11),
                   (6, 12), (7, 12), (8, 12), (9, 12), (7, 13), (8, 13), (6, 14), (7, 14), (8, 14), (9, 14),
                   (6, 15), (9, 15), (6, 16), (9, 16)]:
        s.put(x, y, fig)
    R.finish_item(s, ICE)
    cx, cy = 14, 4
    flake = {(cx, cy)}
    for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)]:
        ln = 3 if dx == 0 or dy == 0 else 2
        for i in range(1, ln + 1):
            flake.add((cx + dx * i, cy + dy * i))
    for p in flake:
        s.put(*p, C("ffffff"))
    for p in flake:
        for dx, dy in N4:
            q = (p[0] + dx, p[1] + dy)
            if q not in flake and s.inb(*q) and (not s.has(*q) or q not in block):
                s.put(*q, R.ink(ICE[0]))
    s.put(cx, cy, ICE[4])
    return s


def main():
    garments.save_set("shihakusho")
    resonance().save(os.path.join(EFFECT_DIR, "resonance.png"))
    frozen().save(os.path.join(EFFECT_DIR, "frozen.png"))
    contact_sheet([os.path.join(EQUIP, "humanoid", "shihakusho.png"),
                   os.path.join(EQUIP, "humanoid_leggings", "shihakusho.png"),
                   os.path.join(EFFECT_DIR, "resonance.png"),
                   os.path.join(EFFECT_DIR, "frozen.png")],
                  os.path.join(PREVIEW_DIR, "extras.png"), scale=8, cols=4)


if __name__ == "__main__":
    main()
