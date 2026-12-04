"""Shared helpers for the batch-3 texture scripts (combat_new.py, forge_items.py,
boss_drops.py) and their previews (preview_batch3.py).

Module contract for a batch-3 script:
    ITEMS  = {id: fn}          fn() -> Sprite(32)   saved to textures/item/<id>.png
    BLOCKS = {id: fn}          fn() -> Sprite(16)   saved to textures/block/<id>.png
    TILING = set of block ids that must tile seamlessly (previewed 3x3)
    EXTRA  = {relpath: fn}     fn() -> Sprite(any)  saved to textures/<relpath> (effects, armour, odd sizes)
    main() = save_module(sys.modules[__name__])

Conventions (match items_new.png / goods.png): light from the top-left, 4-6 tones per material with
shadows shifted toward blue/violet, a dark 1px outline round every item icon, no anti-aliasing.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from pixlib import *  # noqa: E402,F401,F403
from pixlib import TEX, ITEM_DIR, BLOCK_DIR, Sprite, C  # noqa: E402

N = 16


def T(m, lvl):
    """Tone of ramp m (0 = lightest) at a float level, rounded and clamped."""
    return m[max(0, min(len(m) - 1, int(math.floor(lvl + 0.5))))]


def lit(x, y, cx, cy, r):
    """-1..1, positive toward the top-left light."""
    return (-(x - cx) - (y - cy)) / (r * 1.414)


def hval(x, y, seed=0):
    n = (x * 374761393 + y * 668265263 + seed * 2246822519) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.0


def shade_set(s, shape, m, base=None, cx=None, cy=None, r=None, edge=True, spread=1.6):
    """Fill a pixel set with ramp m: soft top-left lighting over the whole shape plus a
    1px lit rim on top-left edges and a 1px dark rim on bottom-right edges."""
    shape = set(shape)
    if not shape:
        return
    xs = [p[0] for p in shape]
    ys = [p[1] for p in shape]
    if cx is None:
        cx = (min(xs) + max(xs)) / 2.0
        cy = (min(ys) + max(ys)) / 2.0
    if r is None:
        r = max(2.0, (max(xs) - min(xs) + max(ys) - min(ys)) / 4.0)
    if base is None:
        base = (len(m) - 1) / 2.0
    for (x, y) in shape:
        lvl = base - lit(x, y, cx, cy, r) * spread
        if edge:
            tl = ((x - 1, y) not in shape) or ((x, y - 1) not in shape)
            br = ((x + 1, y) not in shape) or ((x, y + 1) not in shape)
            if br:
                lvl += 1.0
            elif tl:
                lvl -= 1.0
        s.put(x, y, T(m, lvl))


def wrap(x, y, n=N):
    return x % n, y % n


def save_module(mod):
    for name, fn in getattr(mod, "ITEMS", {}).items():
        fn().save(os.path.join(ITEM_DIR, name + ".png"))
    for name, fn in getattr(mod, "BLOCKS", {}).items():
        fn().save(os.path.join(BLOCK_DIR, name + ".png"))
    for rel, fn in getattr(mod, "EXTRA", {}).items():
        fn().save(os.path.join(TEX, rel))


def check_opaque(spr):
    """Ids of pixels that are missing or translucent in a block tile (must be fully opaque)."""
    return [(x, y) for y in range(spr.h) for x in range(spr.w)
            if spr.get(x, y) is None or spr.get(x, y)[3] < 255]
