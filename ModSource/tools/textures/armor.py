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


def resonance():
    s = Sprite(18)
    # small sword silhouette, hilt bottom-left
    for i in range(10):
        s.put(5 + i, 12 - i, C("e8eef4") if i > 2 else C("2b3f78"))
        if i > 2:
            s.put(6 + i, 12 - i, C("9aa6b2"))
    for (x, y) in [(6, 10), (8, 12), (7, 11)]:
        s.put(x, y, C("d6a83c"))
    s.put(4, 13, C("2b3f78"))
    s.put(3, 14, C("d6a83c"))
    # pale-blue reishi swirl (spiral around the blade)
    for k in range(0, 300):
        a = math.radians(k * 2.0)
        r = 3.0 + k / 300 * 5.0
        x = int(round(8.5 + r * math.cos(a)))
        y = int(round(8.5 + r * math.sin(a) * 0.9))
        if not s.has(x, y):
            s.put(x, y, C("bff0ff") if k % 40 < 28 else C("6ec8f0"))
    for (x, y) in [(2, 3), (15, 15), (16, 4)]:
        s.put(x, y, C("ffffff"))
    s.outline(C("1e4c80"))
    return s


def frozen():
    """Frozen effect: a small figure locked in a block of ice, snowflake over it."""
    s = Sprite(18)
    ice = ramp("ffffff", "dcf6ff", "a8e0f8", "6cb4e8", "3a78c8")
    block = poly_set([(3, 6), (6, 3), (13, 3), (13, 14), (11, 16), (3, 16)])
    for (x, y) in block:
        k = 2
        if x <= 4 or y <= 4:
            k = 1
        if x >= 12 or y >= 15:
            k = 3
        if (x + y) % 7 == 0 and 4 < x < 12:
            k = 1                              # diagonal ice glints
        s.put(x, y, ice[k])
    # the figure trapped inside (dark blue silhouette)
    fig = C("1e3c78")
    for (x, y) in ellipse_set(7.5, 7.5, 1.6, 1.6):
        s.put(x, y, fig)
    for (x, y) in [(6, 10), (7, 10), (8, 10), (9, 10), (5, 11), (6, 11), (7, 11), (8, 11), (9, 11), (10, 11),
                   (6, 12), (7, 12), (8, 12), (9, 12), (7, 13), (8, 13), (6, 14), (7, 14), (8, 14), (9, 14),
                   (6, 15), (9, 15), (6, 16), (9, 16)]:
        s.put(x, y, fig)
    s.put(4, 9, ice[0])
    s.put(4, 10, ice[0])
    s.put(11, 5, ice[0])
    s.outline(C("1e4c80"))
    # snowflake in the top right
    cx, cy = 13, 4
    arms = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)]
    flake = set()
    for dx, dy in arms:
        ln = 3 if dx == 0 or dy == 0 else 2
        for i in range(1, ln + 1):
            flake.add((cx + dx * i, cy + dy * i))
    flake.add((cx, cy))
    for p in flake:
        s.put(*p, C("ffffff"))
    s.outline(C("1e4c80"), only=flake)
    s.put(cx, cy, C("bff0ff"))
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
