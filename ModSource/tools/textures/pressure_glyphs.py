"""Spiritual pressure outrank glyphs (Design/Expansion.md section 24), hand-drawn pixel by pixel.

    python ModSource/tools/textures/pressure_glyphs.py

Writes:
  assets/bleachmod/textures/gui/pressure/mark_1.png .. mark_4.png   13 x 13, one per gap tier
  tools/preview/pressure_glyphs.png                                 the four marks tinted as the game tints them

Each mark is a weight bar over a downward chevron (pressure bearing down) with 1 to 4 tick pips under it. The glyph is
white with a dark outline; the HUD (client/hud/PressureHud.java) tints it with the tier colour, so the outline stays
dark and the white takes the colour. Nothing is downloaded or traced.
"""
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pixlib import TEX, PREVIEW_DIR  # noqa: E402

OUT = os.path.join(TEX, "gui", "pressure")
SIZE = 13
# Tier colours, kept equal to PressureHud.TIER_COLOR (only used for the preview).
TIER_COLOR = [0xDCEAF6, 0xE8C860, 0xE07A3A, 0xE0303A]

# 11 x 8 body: '#' white, '+' light grey (shade on the chevron's lower edge).
BODY = [
    "###########",
    ".#########.",
    "...........",
    ".##.....##.",
    "..##...##..",
    "...##.##...",
    "....#+#....",
    ".....+.....",
]
WHITE = (255, 255, 255, 255)
SHADE = (196, 200, 208, 255)
OUTLINE = (12, 12, 18, 220)
TICK_Y = 10  # tick pips: 2 x 2 white squares on rows 10..11


def mark(tier):
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    px = img.load()
    solid = set()
    for y, row in enumerate(BODY):
        for x, ch in enumerate(row):
            if ch in "#+":
                px[x + 1, y + 1] = WHITE if ch == "#" else SHADE
                solid.add((x + 1, y + 1))
    # Tick pips, centred, 1 pixel apart.
    width = tier * 2 + (tier - 1)
    x0 = (SIZE - width) // 2
    for i in range(tier):
        for dx in range(2):
            for dy in range(2):
                p = (x0 + i * 3 + dx, TICK_Y + dy)
                px[p] = WHITE
                solid.add(p)
    # One-pixel dark outline around everything (4-neighbourhood), so the mark reads on sky and on snow.
    for (x, y) in list(solid):
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < SIZE and 0 <= ny < SIZE and (nx, ny) not in solid and px[nx, ny][3] == 0:
                px[nx, ny] = OUTLINE
    return img


def tint(img, rgb):
    r, g, b = (rgb >> 16) & 255, (rgb >> 8) & 255, rgb & 255
    out = Image.new("RGBA", img.size)
    src, dst = img.load(), out.load()
    for y in range(img.size[1]):
        for x in range(img.size[0]):
            pr, pg, pb, pa = src[x, y]
            dst[x, y] = (pr * r // 255, pg * g // 255, pb * b // 255, pa)
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    marks = []
    for tier in range(1, 5):
        img = mark(tier)
        path = os.path.join(OUT, f"mark_{tier}.png")
        img.save(path)
        marks.append(img)
        print("wrote", os.path.relpath(path))
    # Preview: each tier tinted, on dark and light backgrounds, at 8x.
    scale, pad = 8, 4
    cell = SIZE * scale + pad * 2
    sheet = Image.new("RGBA", (cell * 4, cell * 2), (0, 0, 0, 255))
    for row, bg in enumerate([(40, 44, 52, 255), (200, 205, 210, 255)]):
        for i, img in enumerate(marks):
            tile = Image.new("RGBA", (cell, cell), bg)
            big = tint(img, TIER_COLOR[i]).resize((SIZE * scale, SIZE * scale), Image.NEAREST)
            tile.alpha_composite(big, (pad, pad))
            sheet.paste(tile, (i * cell, row * cell))
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    prev = os.path.join(PREVIEW_DIR, "pressure_glyphs.png")
    sheet.save(prev)
    print("wrote", os.path.relpath(prev))


if __name__ == "__main__":
    main()
