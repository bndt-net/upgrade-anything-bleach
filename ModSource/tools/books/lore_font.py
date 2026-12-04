#!/usr/bin/env python3
"""The bleachmod:lore font: ornaments, emblems and drop capitals for the lore books. Every pixel is drawn here.

    python tools/books/lore_font.py      (build_books.py also calls build() itself)

Writes
  src/main/resources/assets/bleachmod/font/lore.json             the font definition
  src/main/resources/assets/bleachmod/textures/font/lore_*.png   four glyph sheets
  tools/books/lore_glyphs.json                                   name -> character, advance, sheet (for the builder)

Format checked against References/ModdingDocs/minecraft-sources-26.3:
  client/gui/font/providers/GlyphProviderType.java  "bitmap", "space" (and "reference", "ttf", "unihex")
  client/gui/font/providers/BitmapProvider.java     {"type":"bitmap","file":ns:path.png (under textures/),
      "height" (default 8),"ascent","chars":[equal-length rows, \\u0000 pads]}; cell = image / grid;
      advance = (int)(0.5 + rightmost used column * height/cellHeight) + 1
  com/mojang/blaze3d/font/SpaceProvider.java        {"type":"space","advances":{"<char>": float}} (negative allowed)
  com/mojang/blaze3d/font/GlyphBitmap.java          glyph top = 7 - ascent: ascent 7 puts a glyph's top row on the
      top of its text line, so a 16 px glyph covers its own line and the next one (book lines are 9 px apart).
  assets/minecraft/shaders/core/text.fsh            colour = texture * text colour: a white glyph takes the colour
      of its text component; a painted glyph keeps its own colours when the component colour is white.

Sheets
  marks    8x8 cells, tinted   (drawn in white and greys; the text colour paints them)   U+E100...
  rules    112x8 cells, painted (one divider per house)                                  U+E200...
  emblems  16x16 cells, painted (title-page emblems, two lines tall)                     U+E300...
  caps     16x16 cells, tinted  (drop capitals, two lines tall; "box" and "open" sets)   U+E400 / U+E440
  spaces   U+E001..U+E020 = 1..32 px, U+E040 = 64 px, U+E0F1 / U+E0F2 = -1 / -2 px      (exact padding)
"""
import json
import math
from pathlib import Path

from PIL import Image

import pixfont

HERE = Path(__file__).resolve().parent
RES = HERE.parent.parent / "src" / "main" / "resources" / "assets" / "bleachmod"
FONT_JSON = RES / "font" / "lore.json"
TEX_DIR = RES / "textures" / "font"
TABLE = HERE / "lore_glyphs.json"
NS = "bleachmod"

# ---------------------------------------------------------------- palette (painted sheets)
PAL = {
    "o": (26, 20, 16), "k": (18, 16, 20), "w": (242, 238, 226), "g": (190, 184, 170), "G": (128, 122, 112),
    "r": (178, 36, 40), "R": (104, 18, 20), "b": (58, 108, 186), "B": (28, 56, 108), "p": (122, 62, 150),
    "P": (62, 30, 86), "m": (196, 92, 196), "y": (228, 178, 58), "Y": (150, 110, 20), "n": (62, 138, 62),
    "N": (34, 82, 36), "c": (238, 226, 188), "t": (46, 140, 134), "T": (24, 78, 76), "f": (232, 118, 30),
    "F": (164, 72, 12), "s": (150, 160, 172), "S": (84, 94, 108), "h": (128, 84, 46), "H": (74, 48, 24),
    "e": (92, 66, 40), "E": (60, 40, 24),
}
SHADE = {"w": "g", "g": "G", "r": "R", "b": "B", "p": "P", "y": "Y", "n": "N", "c": "g", "t": "T", "f": "F",
         "s": "S", "h": "H", "m": "p"}
TINT = {"W": 255, "M": 168, "D": 96}   # tinted sheets: white, mid, dark grey


def grid(w, h):
    return [["." for _ in range(w)] for _ in range(h)]


def stamp(g, rows, ox=0, oy=0):
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != "." and 0 <= oy + y < len(g) and 0 <= ox + x < len(g[0]):
                g[oy + y][ox + x] = ch
    return g


def outline(g, ink="o"):
    """Adds a 1 px dark edge (4-neighbour) around everything painted."""
    h, w = len(g), len(g[0])
    add = []
    for y in range(h):
        for x in range(w):
            if g[y][x] == ".":
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and g[ny][nx] not in (".", ink):
                        add.append((x, y))
                        break
    for x, y in add:
        g[y][x] = ink
    return g


def shade(g):
    """Bottom-right rim: a light pixel whose right or lower neighbour is edge or empty takes the darker tone."""
    h, w = len(g), len(g[0])
    out = [row[:] for row in g]
    for y in range(h):
        for x in range(w):
            c = g[y][x]
            if c in SHADE:
                r = g[y][x + 1] if x + 1 < w else "."
                d = g[y + 1][x] if y + 1 < h else "."
                if r in (".", "o", "k") or d in (".", "o", "k"):
                    out[y][x] = SHADE[c]
    return out


# ---------------------------------------------------------------- marks (8x8, tinted)
MARKS = {}


def mark(name, rows, oy=0):
    g = grid(8, 8)
    stamp(g, rows, 0, oy)
    MARKS[name] = g


mark("rhombus", ["..W..", ".WWW.", "WWWWM", ".WWM.", "..M.."], 1)
mark("rhombus_open", ["..W..", ".W.W.", "W...W", ".W.W.", "..W.."], 1)
mark("dot", ["WW", "WM"], 3)
mark("bullet", ["WWW", "WWM", "WMM"], 2)
mark("star5", ["...W...", "..WWW..", "WWWWWWW", ".WWWWM.", "..WMW..", ".WM.MW."], 1)
mark("cross", ["..W..", "..W..", "WWWWW", "..W..", "..W..", "..M.."], 0)
mark("moon", ["..WWW", ".WW..", "WW...", "WW...", "WM...", ".MM..", "..MMM"], 0)
mark("hat", ["..WMWM.", ".WMWMWM", ".WMWMWM", "WWWWWWWW", ".MMMMMM."], 2)
mark("butterfly", ["WW...WW", "WMW.WMW", "WWWWWWW", ".WWWWW.", "WMW.WMW", "WW...WW"], 0)
mark("skull", [".WWWWW.", "WWWWWWW", "W..W..W", "WWW.WWW", ".WWWWM.", ".W.W.M."], 0)
mark("mask", [".WWWWW.", "WMWWWMW", "W..W..W", "WMWWWMW", ".WWWWM.", "..W.M.."], 0)
mark("crown", ["W..W..W", "WW.W.WW", "WWWWWWW", "WMWMWMW", "WWWWWWM"], 1)
mark("sun", ["W..W..W", ".W.W.W.", "..WWW..", "WWWWWWW", "..WWM..", ".W.W.M.", "W..W..M"], 0)
mark("flame", ["..W..", ".WW..", ".WWW.", "WWMWW", "WMMMW", ".WWM."], 0)
mark("lantern", ["..D..", ".WWW.", "WMMMW", "WWWWW", "WMMMW", ".WWW.", "..D.."], 0)
mark("candle", ["..W..", ".WMW.", "..D..", ".WWW.", ".WWM.", ".WWM.", "WWWWM"], 0)
mark("blot1", [".W..W.", "WWWWW.", ".WWWWW", "WWWWM.", "..W.M."], 1)
mark("blot2", ["..W....", ".WWW.W.", "WWWWWW.", ".WWWWWM", "..WWM..", ".M....."], 0)
mark("blot3", ["...W.", ".WWW.", "WWWWW", ".WWM.", "W..M."], 1)
mark("quill", ["......W", ".....WM", "....WM.", "...WM..", "..WM...", ".W.....", "W......"], 0)
mark("hook", ["W.....", "W.....", "W...W.", "WWWWWW", "....W."], 1)
mark("chevron", ["W...", ".W..", "..W.", ".W..", "W..."], 1)
mark("vbar", ["WW", "WW", "WW", "WW", "WW", "WW", "WM"], 0)
mark("tri", ["W...", "WW..", "WWW.", "WWWM", "WWM.", "WM..", "M..."], 0)
mark("qbar", ["W", "W", "W", "W", "W", "W", "W", "W"], 0)
mark("xmark", ["W...W", ".W.W.", "..W..", ".W.W.", "W...W"], 1)
mark("leaf", [".WW....", "W..W.W.", "W.WWWWW", "W..WWM.", ".W..M..", "..WW..."], 0)
mark("corner_tl", ["WWWWWW", "WM....", "W.W...", "W..M..", "W.....", "W....."], 0)
mark("corner_tr", ["WWWWWW", "....MW", "...W.W", "..M..W", ".....W", ".....W"], 0)
mark("corner_bl", ["W.....", "W.....", "W..M..", "W.W...", "WM....", "WWWWWW"], 1)
mark("corner_br", [".....W", ".....W", "..M..W", "...W.W", "....MW", "WWWWWW"], 1)
mark("wave", [".W...", "W.W.W", "...W."], 2)
mark("seal", [".WWW.", "WMWMW", "WWDWW", "WMWMW", ".WWW."], 1)


# ---------------------------------------------------------------- emblems (16x16, painted)
EMBLEMS = {}


def emblem(name, g, edge="o", shaded=True):
    if shaded:
        g = shade(g)
    EMBLEMS[name] = outline(g, edge)


def disc(g, cx, cy, r, ch, r_in=-1.0):
    for y in range(len(g)):
        for x in range(len(g[0])):
            d = math.hypot(x - cx, y - cy)
            if r_in < d <= r:
                g[y][x] = ch


def line(g, x0, y0, x1, y1, ch, w=1):
    n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
    for i in range(n + 1):
        t = i / n
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        for dx in range(w):
            for dy in range(w):
                xi, yi = int(round(x)) + dx, int(round(y)) + dy
                if 0 <= yi < len(g) and 0 <= xi < len(g[0]):
                    g[yi][xi] = ch


def diamond(g, cx, cy, r, ch):
    for y in range(len(g)):
        for x in range(len(g[0])):
            if abs(x - cx) + abs(y - cy) <= r:
                g[y][x] = ch


# Gotei 13: a crimson rhombus with a white inner rhombus and a crimson heart.
g = grid(16, 16)
diamond(g, 7.5, 7.5, 7, "r")
diamond(g, 7.5, 7.5, 4, "w")
diamond(g, 7.5, 7.5, 1, "r")
emblem("gotei", g)

# Hollow mask: bone white, slanted eye holes, red war stripes, a row of teeth.
emblem("hollow_mask", stamp(grid(16, 16), [
    "................",
    "................",
    "....wwwwwwww....",
    "...wwwwwwwwww...",
    "..wwrwwwwwwrww..",
    "..wwrwwwwwwrww..",
    "..wkkkwwwwkkkw..",
    "..wkkkkwwkkkkw..",
    "..wwrwwwwwwrww..",
    "...wrwwwwwwrw...",
    "...wwwwkkwwww...",
    "....wwwwwwww....",
    "....wkwkwkwk....",
    ".....kwkwkw.....",
]))

# Skull badge (the Espada): a bone skull on a dark teal disc.
g = grid(16, 16)
disc(g, 7.5, 7.5, 7.0, "T")
stamp(g, [
    ".....wwwwww.....",
    "...wwwwwwwwww...",
    "..wwwwwwwwwwww..",
    "..wwwwwwwwwwww..",
    "..wwkkkwwkkkww..",
    "..wkkkkwwkkkkw..",
    "..wwkkwwwwkkww..",
    "...wwwwkkwwww...",
    "....wwwwwwww....",
    "....wkwkwkwk....",
    "....wwwwwwww....",
    ".....wwwwww.....",
], 0, 2)
emblem("skull_badge", g)

# Quincy cross: a five-pointed star drawn as a pentagram of blue rays with a silver heart.
g = grid(16, 16)
pts = [(7.5 + 7 * math.sin(math.radians(a)), 8.2 - 7 * math.cos(math.radians(a))) for a in range(0, 360, 72)]
for i in range(5):
    a, b = pts[i], pts[(i + 2) % 5]
    line(g, a[0], a[1], b[0], b[1], "b")
diamond(g, 7.5, 8.2, 1, "s")
emblem("quincy_cross", g, shaded=False)

# Hell butterfly: black wings with violet eyes, two antennae.
emblem("hell_butterfly", stamp(grid(16, 16), [
    "................",
    ".....k....k.....",
    ".kkk..k..k..kkk.",
    ".kpkkk.kk.kkkpk.",
    ".kppkkkkkkkkppk.",
    ".kpmpkkkkkkpmpk.",
    "..kppkkkkkkppk..",
    "..kkkkkkkkkkkk..",
    "...kkkkkkkkkk...",
    "..kkpkkkkkkpkk..",
    "..kpmkk..kkmpk..",
    "..kkkk....kkkk..",
    "...kk......kk...",
]), edge="k")

# Crescent moon (Hueco Mundo): a pale crescent.
g = grid(16, 16)
disc(g, 7.5, 7.5, 6.6, "c")
for y in range(16):
    for x in range(16):
        if math.hypot(x - 10.4, y - 5.6) <= 5.6:
            g[y][x] = "."
emblem("crescent_moon", g)

# Urahara's hat: a bucket hat in dark green and cream stripes with a dark band and a wide brim.
g = grid(16, 16)
for y in range(3, 10):
    x0, x1 = (5, 10) if y == 3 else (4, 11)
    for x in range(x0, x1 + 1):
        g[y][x] = "n" if (x // 2) % 2 == 0 else "c"
for x in range(4, 12):
    g[9][x] = "N"
for x in range(1, 15):
    g[10][x] = "n"
for x in range(2, 14):
    g[11][x] = "N"
emblem("striped_hat", g, shaded=False)

# Crossed swords (Shikai and Bankai): two katana crossing, gold guards, dark grips.
g = grid(16, 16)
for mirror in (False, True):
    def put(x, y, c, m=mirror):
        g[y][15 - x if m else x] = c
    for k in range(8):
        put(14 - k, 1 + k, "w")
        put(14 - k, 2 + k, "s")
    for (x, y) in ((5, 9), (6, 10), (7, 11)):
        put(x, y, "y")
    for (x, y) in ((5, 11), (4, 12), (3, 13)):
        put(x, y, "P")
    put(2, 14, "y")
emblem("crossed_swords", g, shaded=False)

# Asauchi: one plain sealed sword, point up.
g = grid(16, 16)
for y in range(1, 10):
    g[y][7], g[y][8] = "w", "s"
g[0][8] = "w"
for x in range(5, 11):
    g[10][x] = "G"
for y in range(11, 15):
    g[y][7], g[y][8] = ("k", "G") if y % 2 else ("G", "k")
emblem("asauchi", g, shaded=False)

# Founding: the old commander's flame.
emblem("flame", stamp(grid(16, 16), [
    "................",
    ".......f........",
    "......ff........",
    "......fff.......",
    ".....ffff..f....",
    "....fffyf..ff...",
    "....ffyyff.ff...",
    "...ffyyyfffff...",
    "...ffyyyyfff....",
    "..ffyywyyyfff...",
    "..ffyywwyyfff...",
    "..ffyywwwyyff...",
    "...ffyywwyyf....",
    "....fffyyfff....",
    ".....ffffff.....",
]), edge="R")

# Kido: a binding seal, a blue ring crossed by six golden rods.
g = grid(16, 16)
disc(g, 7.5, 7.5, 6.6, "b", 5.0)
for a in range(0, 180, 60):
    dx, dy = 6.5 * math.cos(math.radians(a + 90)), 6.5 * math.sin(math.radians(a + 90))
    line(g, 7.5 - dx, 7.5 - dy, 7.5 + dx, 7.5 + dy, "y")
diamond(g, 7.5, 7.5, 1, "w")
emblem("kido_seal", g, shaded=False)

# The balance of souls: a pair of scales.
g = grid(16, 16)
for y in range(2, 14):
    g[y][7] = "h"
for x in range(1, 15):
    g[3][x] = "y"
for x in range(5, 11):
    g[14][x] = "h"
line(g, 2, 4, 1, 8, "G")
line(g, 2, 4, 4, 8, "G")
line(g, 13, 4, 11, 8, "G")
line(g, 13, 4, 15, 8, "G")
for x in range(0, 6):
    g[9][x] = "y"
for x in range(10, 16):
    g[9][x] = "y"
for x in range(1, 5):
    g[10][x] = "Y"
for x in range(11, 15):
    g[10][x] = "Y"
g[1][7] = "y"
emblem("scales", g, shaded=False)

# Gillian (the Menos): a long-nosed white mask in a black hood.
g = grid(16, 16)
disc(g, 7.5, 6.0, 7.0, "k")
for y in range(6, 16):
    for x in range(16):
        if abs(x - 7.5) <= 7.5 - (y - 6) * 0.35:
            g[y][x] = "k"
stamp(g, [
    "....wwwwwwww....",
    "...wwwwwwwwww...",
    "...wkkwwwwkkw...",
    "...kkkwwwwkkk...",
    "...wwwwwwwwww...",
    "....wwwwwwww....",
    ".....wwwwww.....",
    "......wwww......",
    "......wwww......",
    ".......ww.......",
    ".......ww.......",
], 0, 2)
emblem("gillian", g, edge="k")

# Visored: half a Hollow mask, broken down the middle.
g = stamp(grid(16, 16), [
    "................",
    "................",
    "....wwwwww......",
    "...wwwwwwww.....",
    "..wwrwwwwww.....",
    "..wwrwwwwwww....",
    "..wkkkwwwww.....",
    "..wkkkkwwww.....",
    "..wwrwwwwwww....",
    "...wrwwwwww.....",
    "...wwwwkkw......",
    "....wwwwwww.....",
    "....wkwkwk......",
    ".....kwkw.......",
])
emblem("half_mask", g)

# Expedition lantern: a paper lantern with ribs and a warm heart.
g = grid(16, 16)
for y in range(16):
    for x in range(16):
        if ((x - 7.5) / 5.2) ** 2 + ((y - 8.0) / 5.6) ** 2 <= 1:
            g[y][x] = "h" if y % 3 == 0 else ("y" if math.hypot(x - 7.5, y - 8) < 2.6 else "c")
for x in range(6, 10):
    g[1][x] = "k"
    g[14][x] = "k"
g[0][7] = g[0][8] = "k"
emblem("lantern", g)

# Fullbring memento: a cross pendant on a chain.
g = grid(16, 16)
for i, (x, y) in enumerate(((3, 0), (4, 1), (5, 2), (6, 3), (12, 0), (11, 1), (10, 2), (9, 3))):
    g[y][x] = "s" if i % 2 == 0 else "S"
g[4][7] = g[4][8] = "s"
for y in range(5, 15):
    g[y][7], g[y][8] = "f", "f"
for x in range(4, 12):
    g[8][x] = g[9][x] = "f"
g[8][7] = g[8][8] = g[9][7] = g[9][8] = "y"
emblem("memento", g)

# Soul King: a crown with three gems.
emblem("crown", stamp(grid(16, 16), [
    "................",
    "................",
    "................",
    "..y....y....y...",
    "..yy..yyy..yy...",
    "..yyy.yyy.yyy...",
    "..yyyyyyyyyyy...",
    "..yrryybyyrry...",
    "..yrryybyyrry...",
    "..yyyyyyyyyyy...",
    "..YYYYYYYYYYY...",
    "..yyyyyyyyyyy...",
], 1, 1))

# Royal Guard (Squad Zero): a gold ring around a white zero on violet.
g = grid(16, 16)
disc(g, 7.5, 7.5, 7.2, "y")
disc(g, 7.5, 7.5, 5.4, "P")
for y in range(16):
    for x in range(16):
        e = ((x - 7.5) / 2.6) ** 2 + ((y - 7.5) / 4.0) ** 2
        if 0.45 <= e <= 1.0:
            g[y][x] = "w"
emblem("squad_zero", g, shaded=False)

# Shiba cannon: a squat barrel aimed up and right, a wooden wheel, firework sparks.
g = grid(16, 16)
line(g, 3, 11, 10, 4, "S", w=3)
line(g, 4, 11, 10, 5, "s")
for (x, y) in ((11, 3), (12, 4), (11, 4), (12, 3)):
    g[y][x] = "y"
disc(g, 4.5, 12.0, 3.0, "h", 1.2)
g[12][4] = "H"
for (x, y, c) in ((14, 0, "y"), (13, 1, "f"), (15, 2, "f"), (14, 2, "y"), (12, 0, "f")):
    g[y][x] = c
emblem("cannon", g, shaded=False)

# Thirteen divisions: thirteen small diamonds set as one great rhombus (1 + 3 + 5 + 3 + 1).
g = grid(16, 16)
for r in range(-2, 3):
    for c in range(-2, 3):
        if abs(r) + abs(c) <= 2:
            diamond(g, 7 + 3 * c, 7 + 3 * r, 1, "r" if (r, c) == (0, 0) else "w")
emblem("thirteen", g, shaded=False)


# ---------------------------------------------------------------- rules (112x8, painted, one per house)
RULES = {}
RULE_W = 112


def rule(name, g):
    RULES["rule_" + name] = g


def rgrid():
    return grid(RULE_W, 8)


def rset(g, x, y, c):
    if 0 <= x < RULE_W and 0 <= y < 8:
        g[y][x] = c


# Archive: crimson double rule with small diamonds at the ends and the Gotei rhombus in the middle.
g = rgrid()
W = 90
for x in range(5, W - 5):
    if abs(x - W // 2) > 6:
        rset(g, x, 2, "R")
        rset(g, x, 5, "R")
for x0 in (2, W - 3):
    diamond(g, x0, 3.5, 2, "r")
diamond(g, W // 2, 3.5, 3.5, "r")
diamond(g, W // 2, 3.5, 1.5, "w")
rule("archive", g)

# Academy: a thin navy rule with a small katana laid across the middle.
g = rgrid()
W = 90
for x in range(0, W):
    if not 34 <= x <= 56:
        rset(g, x, 4, "B")
for x in range(36, 50):
    rset(g, x, 3, "w")
    rset(g, x, 4, "s")
rset(g, 50, 3, "w")
for y in range(1, 7):
    rset(g, 35, y, "y")
for x in range(31, 35):
    rset(g, x, 3 + (x % 2), "k")
    rset(g, x, 4 - (x % 2), "B")
rule("academy", g)

# Urahara: a hand-drawn green wave with a dot at either end.
g = rgrid()
W = 80
for x in range(3, W - 3):
    y = 3.5 + 1.6 * math.sin(x / 3.2)
    rset(g, x, int(round(y)), "N")
for x0 in (0, W - 2):
    rset(g, x0, 3, "n")
    rset(g, x0 + 1, 3, "n")
    rset(g, x0, 4, "N")
    rset(g, x0 + 1, 4, "N")
rule("urahara", g)

# Journal I: a neat dashed sepia rule with a small moon in the middle.
g = rgrid()
W = 80
for x in range(0, W):
    if (x // 4) % 2 == 0 and abs(x - W // 2) > 5:
        rset(g, x, 4, "E")
for y, row in enumerate(["..ccc", ".cc..", "cc...", "cc...", ".cc..", "..ccc"]):
    for i, ch in enumerate(row):
        if ch == "c":
            rset(g, W // 2 - 2 + i, 1 + y, "Y")
rule("journal1", g)

# Journal II: the hand shakes; a wobbly rule with an ink blot.
g = rgrid()
W = 76
wob = [0, 0, 1, 1, 0, -1, 0, 0, 1, 0, 0, 0, -1, -1, 0, 1]
for x in range(0, W):
    rset(g, x, 4 + wob[(x // 3) % len(wob)], "E")
for (x, y) in ((50, 2), (51, 2), (49, 3), (50, 3), (51, 3), (52, 3), (50, 4), (51, 4), (52, 4), (53, 5), (49, 5)):
    rset(g, x, y, "E")
rule("journal2", g)

# Journal III: torn and broken, pieces of rule with gaps, two blots.
g = rgrid()
W = 70
for x in range(0, W):
    if x % 13 in (9, 10, 11) or x in range(30, 36):
        continue
    rset(g, x, 4 + (1 if (x * 7) % 11 == 0 else 0), "e" if x % 5 else "E")
for (x, y) in ((20, 3), (21, 3), (20, 5), (19, 4), (22, 4), (21, 5), (55, 2), (56, 3), (55, 4), (57, 4), (56, 5), (58, 5)):
    rset(g, x, y, "E")
rule("journal3", g)

# Quincy: a blue rule, silver dots, a small star in the middle.
g = rgrid()
W = 90
for x in range(0, W):
    if abs(x - W // 2) > 6:
        rset(g, x, 3, "b" if x % 2 else "B")
        if x % 6 == 0:
            rset(g, x, 5, "S")
star = ["...b...", "..bbb..", "bbbbbbb", ".bbbbb.", "..b.b..", ".b...b."]
for y, row in enumerate(star):
    for i, ch in enumerate(row):
        if ch == "b":
            rset(g, W // 2 - 3 + i, 1 + y, "B" if y > 3 else "b")
rule("quincy", g)

# Hueco Mundo: a spine of bone segments with teal joints and a crescent in the middle.
g = rgrid()
W = 84
for x in range(0, W):
    if abs(x - W // 2) <= 5:
        continue
    seg = x % 6
    if seg in (1, 2, 3, 4):
        rset(g, x, 3, "c")
        rset(g, x, 4, "g")
        if seg in (2, 3):
            rset(g, x, 2, "c")
            rset(g, x, 5, "G")
    elif seg == 5:
        rset(g, x, 3, "T")
        rset(g, x, 4, "T")
for y, row in enumerate(["..ccc", ".cc..", "cc...", "cg...", ".gg..", "..ggg"]):
    for i, ch in enumerate(row):
        if ch != ".":
            rset(g, W // 2 - 2 + i, 1 + y, ch)
g = outline(g, "T")
rule("hueco", g)

# Fullbring: modern, a heavy orange bar, a gap and a thin dark bar.
g = rgrid()
for x in range(0, 44):
    for y in (3, 4, 5):
        rset(g, x, y, "f" if y < 5 else "F")
for x in range(48, 80):
    rset(g, x, 5, "E")
rule("fullbring", g)

# Royal: a gold chain of diamonds and beads with a sun in the middle.
g = rgrid()
W = 96
for x in range(0, W):
    if abs(x - W // 2) <= 6:
        continue
    k = x % 8
    if k == 0:
        diamond(g, x, 3.5, 1.5, "y")
    elif k in (3, 5):
        rset(g, x, 3, "Y")
        rset(g, x, 4, "Y")
    else:
        rset(g, x, 4, "Y")
for y, row in enumerate(["y..y..y", ".y.y.y.", "..yyy..", "yyyyyyy", "..yyy..", ".y.y.y.", "y..y..y"]):
    for i, ch in enumerate(row):
        if ch == "y":
            rset(g, W // 2 - 3 + i, y, "y" if y < 4 else "Y")
rule("royal", g)


# ---------------------------------------------------------------- drop capitals (16x16, tinted)
def cap_open(letter):
    """The letter at twice size in the text colour, each 2x2 block shaded a tone darker at its lower right."""
    rows = pixfont.glyph(letter)
    g = grid(16, 16)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == "#":
                for dx in (0, 1):
                    for dy in (0, 1):
                        g[1 + y * 2 + dy][x * 2 + dx] = "W" if dy == 0 or dx == 0 else "M"
    return g


def cap_box(letter):
    """A filled square in the text colour with the letter cut out of it (the page shows through)."""
    rows = pixfont.glyph(letter)
    w = len(rows[0])
    bw = w * 2 + 4
    g = grid(16, 16)
    for y in range(16):
        for x in range(bw):
            g[y][x] = "W"
    for (x, y) in ((0, 0), (bw - 1, 0), (0, 15), (bw - 1, 15)):
        g[y][x] = "."
    for y in range(1, 15):
        g[y][1] = "M" if g[y][1] == "W" else g[y][1]
        g[y][bw - 2] = "M" if g[y][bw - 2] == "W" else g[y][bw - 2]
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == "#":
                for dx in (0, 1):
                    for dy in (0, 1):
                        g[1 + y * 2 + dy][2 + x * 2 + dx] = "."
    return g


CAPS = {}
for L in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
    CAPS["cap_open_" + L] = cap_open(L)
    CAPS["cap_box_" + L] = cap_box(L)


# ---------------------------------------------------------------- spaces
SPACES = {f"sp{n}": n for n in range(1, 33)}
SPACES["sp64"] = 64
SPACES["neg1"] = -1
SPACES["neg2"] = -2


def space_char(name):
    n = SPACES[name]
    if n == 64:
        return chr(0xE040)
    if n < 0:
        return chr(0xE0F0 - n)
    return chr(0xE000 + n)


# ---------------------------------------------------------------- writing
SHEETS = [
    # name, glyph dict, cell w, cell h, columns, base codepoint, tinted, height, ascent
    ("marks", MARKS, 8, 8, 16, 0xE100, True, 8, 7),
    ("rules", RULES, RULE_W, 8, 1, 0xE200, False, 8, 7),
    ("emblems", EMBLEMS, 16, 16, 8, 0xE300, False, 16, 7),
    ("caps", CAPS, 16, 16, 13, 0xE400, True, 16, 7),
]


def pixel(ch, tinted):
    if ch == ".":
        return (0, 0, 0, 0)
    if tinted:
        v = TINT[ch]
        return (v, v, v, 255)
    r, g_, b = PAL[ch]
    return (r, g_, b, 255)


def advance(g, height, cell_h):
    used = 0
    for x in range(len(g[0]) - 1, -1, -1):
        if any(g[y][x] != "." for y in range(len(g))):
            used = x + 1
            break
    return int(0.5 + used * height / cell_h) + 1


def build(verbose=True):
    FONT_JSON.parent.mkdir(parents=True, exist_ok=True)
    TEX_DIR.mkdir(parents=True, exist_ok=True)
    providers = [{"type": "space", "advances": {space_char(n): float(v) for n, v in SPACES.items()}}]
    table = {n: {"char": space_char(n), "advance": float(v), "sheet": "space", "painted": False, "height": 0}
             for n, v in SPACES.items()}
    for sheet, glyphs, cw, ch, cols, base, tinted, height, ascent in SHEETS:
        names = list(glyphs)
        rows = math.ceil(len(names) / cols)
        img = Image.new("RGBA", (cw * cols, ch * rows), (0, 0, 0, 0))
        px = img.load()
        chars = []
        for r in range(rows):
            line_chars = ""
            for c in range(cols):
                i = r * cols + c
                if i >= len(names):
                    line_chars += "\u0000"
                    continue
                name = names[i]
                cp = chr(base + i)
                line_chars += cp
                g = glyphs[name]
                for y in range(ch):
                    for x in range(cw):
                        px[c * cw + x, r * ch + y] = pixel(g[y][x], tinted)
                table[name] = {"char": cp, "advance": float(advance(g, height, ch)), "sheet": sheet,
                               "painted": not tinted, "height": height}
            chars.append(line_chars)
        img.save(TEX_DIR / f"lore_{sheet}.png")
        providers.append({"type": "bitmap", "file": f"{NS}:font/lore_{sheet}.png", "height": height,
                          "ascent": ascent, "chars": chars})
    FONT_JSON.write_text(json.dumps({"providers": providers}, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
    TABLE.write_text(json.dumps(table, indent=1, ensure_ascii=True) + "\n", encoding="utf-8")
    if verbose:
        print(f"lore_font: {len(table)} glyphs ({len(MARKS)} marks, {len(RULES)} rules, {len(EMBLEMS)} emblems, "
              f"{len(CAPS)} capitals, {len(SPACES)} spaces) -> {FONT_JSON.name}, textures/font/lore_*.png")
    return table


def grids():
    """Every glyph grid by name with its sheet info, for the preview renderer."""
    out = {}
    for sheet, glyphs, cw, ch, cols, base, tinted, height, ascent in SHEETS:
        for name, g in glyphs.items():
            out[name] = (g, tinted)
    return out


if __name__ == "__main__":
    build()
