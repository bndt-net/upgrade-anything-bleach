"""Before/after contact sheet for the audit redraw (kan_string, exile_key, the Hierro greaves, Ginrei Kojaku,
the soul glove, every footwear icon, three spawn eggs and the Kon plush block,
the pine door window cutout and the translucent shoji paper), 8x nearest neighbour, on a faint check.

    python ModSource/tools/textures/preview_audit_redraw.py   -> tools/preview/audit_redraw.png

The "before" sprites are the textures as committed before the redraw, kept in tools/preview/audit_before/.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from pixlib import ITEM_DIR, BLOCK_DIR, PREVIEW_DIR  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

NAMES = ["kan_string", "exile_key", "hierro_greaves", "ginrei_kojaku", "soul_glove", "shihakusho_waraji",
         "royal_guard_zori", "onmitsu_tabi", "bone_sabatons", "adjuchas_claws", "hierro_sabatons",
         "exile_chispa_spawn_egg", "soul_reaper_spawn_egg", "kototsu_spawn_egg", "kon_plush_block",
         "pine_door", "pine_door_top_block", "shoji_screen_block"]


def main():
    cell, pad, lab = 256, 8, 16
    W = pad + 4 * (cell + pad)
    H = ((len(NAMES) + 1) // 2) * (cell + lab + pad) + pad
    sheet = Image.new("RGBA", (W, H), (139, 139, 139, 255))
    for yy in range(0, H, 16):                       # a faint check so transparent / translucent pixels show
        for xx in range(0, W, 16):
            if (xx // 16 + yy // 16) % 2:
                sheet.paste((122, 122, 128, 255), (xx, yy, xx + 16, yy + 16))
    d = ImageDraw.Draw(sheet)
    for k, n in enumerate(NAMES):
        if n.endswith("_block"):
            after = os.path.join(BLOCK_DIR, n[:-len("_block")] + ".png")
        else:
            after = os.path.join(ITEM_DIR, n + ".png")
        before = os.path.join(PREVIEW_DIR, "audit_before", n + ".png")
        x0 = pad + (k % 2) * 2 * (cell + pad)
        y0 = pad + (k // 2) * (cell + lab + pad)
        for j, (tag, path) in enumerate((("before", before), ("after", after))):
            im = Image.open(path).convert("RGBA")
            f = cell // im.width
            x = x0 + j * (cell + pad)
            d.text((x, y0), "%s  %s" % (n, tag), fill=(0, 0, 0, 255))
            sheet.alpha_composite(im.resize((im.width * f, im.height * f), Image.NEAREST), (x, y0 + lab))
    out = os.path.join(PREVIEW_DIR, "audit_redraw.png")
    sheet.save(out)
    print(out)


if __name__ == "__main__":
    main()
