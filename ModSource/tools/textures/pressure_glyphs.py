"""Spiritual pressure relation icons (Design/Expansion.md section 24), drawn pixel by pixel.

    python ModSource/tools/textures/pressure_glyphs.py

One shape for every relation; the strength reads from the COLOUR alone (owner, 2026-12-05: no arrows, no "=", no pips):
  0 Weaker blue-grey, 1 Even white, 2 Stronger yellow, 3 Far stronger orange, 4 Crushing red-orange,
  5 Overwhelming deep red (the HUD pulses it).

Shapes, all written, so switching is one constant (PressureHud.ICON_STYLE):
  flame  the reiatsu flame (in use, owner's pick 2026-12-05). It also grows with the tier, base fixed, and each tier
         has its own small mark: Weaker a single still ember; Even a steady teardrop; Stronger a flame with one lick;
         Far stronger two tongues; Crushing three tongues and rising sparks; Overwhelming a wide flame with a white-hot
         core and sparks (the HUD pulses it)
  ring   a pressure ring: a crisp circular shockwave around a bright core (rejected, kept for history)
  burst  a wave burst: a bright core with four long and four short rays (rejected, kept for history)
  seal   a soul-pressure seal: a diamond frame around a bright diamond core, notched at the corners (rejected)

Writes:
  assets/bleachmod/textures/gui/pressure/<style>_<relation>.png   16 x 16, 4 styles x 6 relations
  tools/preview/pressure_glyphs.png                               every icon at 4x on dark and light ground
Colours are baked in (the HUD blits them untinted) and every shape has a one-pixel near-black outline, so they read on
sky, snow and night alike. Hard edges, no anti-aliasing. Nothing is downloaded or traced.
"""
import math
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pixlib import TEX, PREVIEW_DIR  # noqa: E402

OUT = os.path.join(TEX, "gui", "pressure")
SIZE = 16
C = 7.5  # centre of the 16 x 16 grid
OUTLINE = (14, 12, 20, 235)
STYLES = ["flame", "ring", "burst", "seal"]
WHITE_HOT = (255, 248, 226)

# The three weakest flames, typed in (the three strongest are built from TONGUES below), 14 columns wide (x 1..14),
# the last row always on y = 14 so every flame stands on the same base and the stronger ones rise taller. '#' body,
# 'o' bright core, 'w' hot core, 's' a loose spark; the first pixel of each run of flame in a row is lit and the last
# one shaded (light from the top left), the base row is 'd'.
FLAMES = [
    [  # 0 Weaker: a single still ember
        "......#.......",
        "......##......",
        ".....####.....",
        ".....#o##.....",
        "......dd......",
    ],
    [  # 1 Even: a steady teardrop
        "......#.......",
        "......#.......",
        ".....###......",
        ".....###......",
        "....##o##.....",
        "....#ooo#.....",
        "....##o##.....",
        ".....ddd......",
    ],
    [  # 2 Stronger: a flame with one lick, the tip curling right
        "........#.....",
        ".......##.....",
        "......##......",
        "......###.....",
        ".....####.....",
        ".....#####....",
        "....###o##....",
        "....##oo##....",
        "....##oo##....",
        ".....dddd.....",
    ],
]
assert all(len(row) == 14 for art in FLAMES for row in art)

# Per relation: (light, body, shade). The body colour is PressureHud.REL_COLOR, the HUD's word colour.
PALETTE = [
    ((186, 212, 234), (112, 148, 182), (64, 92, 122)),     # 0 Weaker: calm blue-grey
    ((255, 255, 255), (214, 224, 236), (140, 154, 172)),   # 1 Even: white
    ((255, 246, 190), (242, 210, 90), (176, 138, 44)),     # 2 Stronger: yellow
    ((255, 214, 140), (240, 150, 46), (168, 90, 26)),      # 3 Far stronger: orange
    ((255, 170, 126), (229, 83, 43), (146, 44, 20)),       # 4 Crushing: red-orange
    ((255, 132, 126), (216, 32, 46), (114, 10, 22)),       # 5 Overwhelming: deep red
]


def lit(dx, dy):
    """Light from the top left: +1 lit, -1 shaded, 0 plain, by the direction of a pixel from the centre."""
    d = math.hypot(dx, dy) or 1.0
    k = (-dx - dy) / d / math.sqrt(2)
    return 1 if k > 0.55 else -1 if k < -0.55 else 0


def ring(dx, dy):
    d = math.hypot(dx, dy)
    if d <= 1.8:
        return "core"
    if 5.0 <= d <= 6.8:
        return {1: "light", 0: "body", -1: "shade"}[lit(dx, dy)]
    # four short spurs breaking outward through the ring: the wave pushing out
    if 6.8 < d <= 7.6 and min(abs(dx), abs(dy)) < 0.6:
        return "body"
    return None


def burst(dx, dy):
    d = math.hypot(dx, dy)
    ax, ay = abs(dx), abs(dy)
    if d <= 2.2:
        return "core"
    # four long rays, two pixels wide, one pixel at the tips
    if (ax < 1 and ay <= 5.5) or (ay < 1 and ax <= 5.5) or (ax < 0.6 and ay <= 7.5) or (ay < 0.6 and ax <= 7.5):
        return "light" if d <= 3.6 else "body"
    # four short diagonal rays
    if abs(ax - ay) < 0.8 and d <= 5.3:
        return "body" if lit(dx, dy) >= 0 else "shade"
    return None


def seal(dx, dy):
    m = abs(dx) + abs(dy)
    ax, ay = abs(dx), abs(dy)
    if m <= 2.0:
        return "core"
    if 4.5 <= m <= 6.6:
        if min(ax, ay) < 0.6:  # notches at the four points
            return None
        return {1: "light", 0: "body", -1: "shade"}[lit(dx, dy)]
    if m <= 7.6 and min(ax, ay) < 0.6:  # the points beyond the notches
        return "body"
    return None


SHAPES = {"ring": ring, "burst": burst, "seal": seal}


# The three strongest flames are built from tongues rather than typed in, so they keep a real flame's shape: each tongue
# is widest at its base and curls to a point. (base centre x, base row, half width at the base, height, lean of the
# tip). The first tongue is the main body; it also carries the lighter layer 'o' and the hot core 'w' inside.
TONGUES = {
    3: [(7.4, 14, 4.0, 12.0, 1.4), (4.2, 12, 1.4, 6.0, -1.4)],                                   # Far stronger
    4: [(7.6, 14, 4.6, 12.5, 0.6), (3.6, 12, 1.5, 6.5, -1.4), (11.6, 12, 1.4, 5.5, 1.2)],        # Crushing
    5: [(7.5, 14, 5.0, 13.0, 0.3), (3.6, 12, 1.6, 7.5, -1.2), (11.6, 12, 1.6, 7.0, 1.2)],        # Overwhelming
}
# Loose sparks, each kept clear of the flame (a spark closer than SPARK_GAP pixels to it is left out, so none merge
# into a tongue and read as a ragged tip).
SPARKS = {
    4: [(2, 2), (13, 3)],
    5: [(2, 1), (14, 2)],
}
SPARK_GAP = 2


def tongue(cells, cx, base, wb, h, lean, ch="#"):
    spine = None
    for y in range(base, -1, -1):
        t = (base - y) / h
        if t > 1:
            break
        # widest a quarter of the way up, rounded below, curling to a point above
        w = wb * (1 - t) ** 0.8 * (0.72 + 0.28 * min(1.0, t / 0.25))
        c = cx + lean * t * t
        for x in range(SIZE):
            if abs(x + 0.5 - c) <= w:
                cells[(x, y)] = ch
        # a solid one-pixel spine up the middle, stepping sideways only by whole sides, so the tip never breaks apart
        x = min(SIZE - 1, max(0, int(c)))
        cells[(x, y)] = cells.get((x, y), ch) if ch == "#" else ch
        if spine is not None and x != spine:
            cells[(spine, y)] = cells.get((spine, y), ch) if ch == "#" else ch
        spine = x


def tongue_flame(rel):
    cells = {}
    parts = TONGUES[rel]
    for (cx, base, wb, h, lean) in parts:
        tongue(cells, cx, base, wb, h, lean)
    cx, base, wb, h, lean = parts[0]
    # the inner layers stand straight up from the base: a lighter flame, and a hot core inside it
    tongue(cells, cx - 0.3, base - 1, wb * 0.5, h * 0.55, 0.0, "o")
    tongue(cells, cx - 0.3, base - 1, wb * 0.28, h * 0.3, 0.0, "w")
    bottom = max(y for (_, y) in cells)
    for (x, y), ch in list(cells.items()):
        if y == bottom:
            cells[(x, y)] = "d"
    body = list(cells)
    for (sx, sy) in SPARKS.get(rel, []):
        if all(max(abs(sx - x), abs(sy - y)) > SPARK_GAP for (x, y) in body):
            cells[(sx, sy)] = "s"
    return cells


def flame(rel):
    light, body, shade = PALETTE[rel]
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    px = img.load()
    if rel in TONGUES:
        cells = tongue_flame(rel)
    else:
        art = FLAMES[rel]
        top = 15 - len(art)
        cells = {}
        for y, row in enumerate(art):
            for x, ch in enumerate(row):
                if ch != ".":
                    cells[(x + 1, top + y)] = ch
    # light and shade on the edges of each run of flame in a row (a tongue apart from the body gets its own)
    for y in range(SIZE):
        x = 0
        while x < SIZE:
            if cells.get((x, y)) in ("#", "o", "w"):
                run = []
                while cells.get((x, y)) in ("#", "o", "w"):
                    run.append(x)
                    x += 1
                if cells[(run[0], y)] == "#":
                    cells[(run[0], y)] = "L"
                if len(run) >= 3 and cells[(run[-1], y)] == "#":
                    cells[(run[-1], y)] = "d"
            x += 1
    core = WHITE_HOT if rel == 1 else light
    hot = WHITE_HOT if rel == 5 else tuple(int((c + 255) / 2) for c in light)
    colours = {"#": body, "o": core, "w": hot, "d": shade, "L": light,
               "s": WHITE_HOT if rel == 5 else light}
    for p, ch in cells.items():
        px[p] = colours[ch] + (255,)
    solid = set(cells)
    for (x, y) in solid:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < SIZE and 0 <= ny < SIZE and (nx, ny) not in solid:
                px[nx, ny] = OUTLINE
    return img


def icon(style, rel):
    if style == "flame":
        return flame(rel)
    light, body, shade = PALETTE[rel]
    colours = {"core": (255, 255, 255) if rel == 1 else light, "light": light, "body": body, "shade": shade}
    if rel == 1:
        colours["light"] = (255, 255, 255)
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    px = img.load()
    shape = SHAPES[style]
    for y in range(SIZE):
        for x in range(SIZE):
            role = shape(x - C, y - C)
            if role:
                px[x, y] = colours[role] + (255,)
    solid = {(x, y) for y in range(SIZE) for x in range(SIZE) if px[x, y][3] > 0}
    for (x, y) in solid:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < SIZE and 0 <= ny < SIZE and (nx, ny) not in solid and px[nx, ny][3] == 0:
                px[nx, ny] = OUTLINE
    return img


def make_all():
    """Writes every style's icons; returns {style: [six images]}."""
    os.makedirs(OUT, exist_ok=True)
    out = {}
    for style in STYLES:
        out[style] = []
        for rel in range(len(PALETTE)):
            img = icon(style, rel)
            img.save(os.path.join(OUT, f"{style}_{rel}.png"))
            out[style].append(img)
        print("wrote", os.path.relpath(os.path.join(OUT, f"{style}_0..5.png")))
    return out


def main():
    icons = make_all()
    scale, pad = 4, 4
    cell = SIZE * scale + pad * 2
    sheet = Image.new("RGBA", (cell * 6, cell * 2 * len(STYLES)), (0, 0, 0, 255))
    for s, style in enumerate(STYLES):
        for row, bg in enumerate([(40, 44, 52, 255), (200, 205, 210, 255)]):
            for i, ic in enumerate(icons[style]):
                tile = Image.new("RGBA", (cell, cell), bg)
                tile.alpha_composite(ic.resize((SIZE * scale, SIZE * scale), Image.NEAREST), (pad, pad))
                sheet.paste(tile, (i * cell, (s * 2 + row) * cell))
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    prev = os.path.join(PREVIEW_DIR, "pressure_glyphs.png")
    sheet.save(prev)
    print("wrote", os.path.relpath(prev))


if __name__ == "__main__":
    main()
