"""Labelled 8x preview of the new item sprites (faction, path, projectile, charm,
armour icons and the faction spawn eggs).

    python ModSource/tools/textures/preview_new.py   -> tools/preview/items_new.png
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from PIL import Image, ImageDraw  # noqa: E402
from pixlib import ITEM_DIR, PREVIEW_DIR  # noqa: E402


def ids():
    import armor_sets
    import faction_eggs
    import faction_items
    out = list(faction_items.ALL) + list(armor_sets.ICONS)
    out += [m + "_spawn_egg" for m in faction_eggs.MOBS]
    return out


def sheet(names, out, scale=8, cols=7):
    cell = 32 * scale
    lab, pad = 16, 6
    rows = (len(names) + cols - 1) // cols
    W, H = cols * (cell + pad) + pad, rows * (cell + lab + pad) + pad
    im = Image.new("RGBA", (W, H), (139, 139, 139, 255))
    d = ImageDraw.Draw(im)
    for k, n in enumerate(names):
        x = pad + (k % cols) * (cell + pad)
        y = pad + (k // cols) * (cell + lab + pad)
        d.text((x, y), n, fill=(0, 0, 0, 255))
        p = os.path.join(ITEM_DIR, n + ".png")
        if not os.path.isfile(p):
            d.text((x, y + lab + 10), "MISSING", fill=(160, 0, 0, 255))
            continue
        spr = Image.open(p).convert("RGBA")
        f = scale                                   # every sprite at 8x (eggs are 16x16, so smaller)
        im.alpha_composite(spr.resize((spr.width * f, spr.height * f), Image.NEAREST), (x, y + lab))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    im.save(out)


def main():
    sheet(ids(), os.path.join(PREVIEW_DIR, "items_new.png"))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        sheet(sys.argv[1:], os.path.join(PREVIEW_DIR, "items_new.png"))
    else:
        main()
