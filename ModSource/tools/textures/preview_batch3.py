"""Labelled previews of the batch-3 textures (combat_new, forge_items, boss_drops).

    python ModSource/tools/textures/preview_batch3.py            -> tools/preview/items_batch3.png
                                                                     tools/preview/blocks_batch3.png
    python ModSource/tools/textures/preview_batch3.py forge_items --out DIR  (one module, sheets in DIR)

Items: every icon at 8x on inventory grey, labelled. Blocks: each texture at 8x beside a 3x3
tiling at 3x (seams show there); EXTRA textures (effects, armour layers, the bedroll) at 4x.
Reads the PNGs already written, so run the generators first (build_all.py does).
"""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from PIL import Image, ImageDraw  # noqa: E402
from pixlib import TEX, ITEM_DIR, BLOCK_DIR, PREVIEW_DIR  # noqa: E402

MODS = ["combat_new", "forge_items", "boss_drops"]
GREY = (139, 139, 139, 255)


def _load(p):
    return Image.open(p).convert("RGBA") if os.path.isfile(p) else None


def item_sheet(names, out, scale=8, cols=8):
    cell = 32 * scale
    lab, pad = 14, 6
    rows = max(1, (len(names) + cols - 1) // cols)
    im = Image.new("RGBA", (cols * (cell + pad) + pad, rows * (cell + lab + pad) + pad), GREY)
    d = ImageDraw.Draw(im)
    for k, n in enumerate(names):
        x = pad + (k % cols) * (cell + pad)
        y = pad + (k // cols) * (cell + lab + pad)
        d.text((x, y), n, fill=(0, 0, 0, 255))
        spr = _load(os.path.join(ITEM_DIR, n + ".png"))
        if spr is None:
            d.text((x, y + lab + 10), "MISSING", fill=(160, 0, 0, 255))
            continue
        f = cell // spr.width
        im.alpha_composite(spr.resize((spr.width * f, spr.height * f), Image.NEAREST), (x, y + lab))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    im.save(out)


def block_sheet(blocks, tiling, extras, out, cols=3):
    """blocks: ids under textures/block; tiling: ids previewed 3x3; extras: relpaths under textures/."""
    entries = [("block/" + b, b in tiling) for b in blocks] + [(e[:-4], False) for e in extras]
    cw, ch, lab, pad = 128 + 8 + 144, 160, 14, 8
    rows = max(1, (len(entries) + cols - 1) // cols)
    im = Image.new("RGBA", (cols * (cw + pad) + pad, rows * (ch + lab + pad) + pad), GREY)
    d = ImageDraw.Draw(im)
    for k, (rel, tile) in enumerate(entries):
        x = pad + (k % cols) * (cw + pad)
        y = pad + (k // cols) * (ch + lab + pad)
        d.text((x, y), rel, fill=(0, 0, 0, 255))
        spr = _load(os.path.join(TEX, rel + ".png"))
        if spr is None:
            d.text((x, y + lab + 10), "MISSING", fill=(160, 0, 0, 255))
            continue
        if spr.width > 32 or spr.height > 32:            # armour layers, bedroll: one view at 4x/2x
            f = max(1, min(cw // spr.width, ch // spr.height))
            im.alpha_composite(spr.resize((spr.width * f, spr.height * f), Image.NEAREST), (x, y + lab))
            continue
        f = 128 // spr.width
        im.alpha_composite(spr.resize((spr.width * f, spr.height * f), Image.NEAREST), (x, y + lab))
        if tile:
            t = Image.new("RGBA", (spr.width * 3, spr.height * 3))
            for ty in range(3):
                for tx in range(3):
                    t.paste(spr, (tx * spr.width, ty * spr.height))
            g = 144 // t.width
            im.alpha_composite(t.resize((t.width * g, t.height * g), Image.NEAREST), (x + 136, y + lab))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    im.save(out)


def mask_row(ids, out, scale=8):
    """The mask trophies side by side (as the item icon) at 8x."""
    cell = 16 * scale
    lab, pad = 14, 6
    cols = 10
    rows = (len(ids) + cols - 1) // cols
    im = Image.new("RGBA", (cols * (cell + pad) + pad, rows * (cell + lab + pad) + pad), GREY)
    d = ImageDraw.Draw(im)
    for k, n in enumerate(ids):
        x = pad + (k % cols) * (cell + pad)
        y = pad + (k // cols) * (cell + lab + pad)
        d.text((x, y), n.replace("_mask", ""), fill=(0, 0, 0, 255))
        spr = _load(os.path.join(BLOCK_DIR, n + ".png"))
        if spr is not None:
            im.alpha_composite(spr.resize((cell, cell), Image.NEAREST), (x, y + lab))
    im.save(out)


def run(mods, outdir=PREVIEW_DIR):
    items, blocks, tiling, extras = [], [], set(), []
    for m in mods:
        mod = importlib.import_module(m)
        items += list(getattr(mod, "ITEMS", {}))
        blocks += list(getattr(mod, "BLOCKS", {}))
        tiling |= set(getattr(mod, "TILING", ()))
        extras += list(getattr(mod, "EXTRA", {}))
    masks = [b for b in blocks if b.endswith("_mask")]
    other = [b for b in blocks if not b.endswith("_mask")]
    item_sheet(items, os.path.join(outdir, "items_batch3.png"))
    block_sheet(other, tiling, extras, os.path.join(outdir, "blocks_batch3.png"))
    if masks:
        mask_row(masks, os.path.join(outdir, "masks_batch3.png"))


def main():
    run(MODS)


if __name__ == "__main__":
    args = sys.argv[1:]
    out = PREVIEW_DIR
    if "--out" in args:
        i = args.index("--out")
        out = args[i + 1]
        del args[i:i + 2]
    run(args or MODS, out)
