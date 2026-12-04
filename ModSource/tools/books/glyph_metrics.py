#!/usr/bin/env python3
"""Advance widths of the vanilla default font, for laying out written-book pages.

Only numbers are stored (tools/books/vanilla_widths.json): no glyph pixels are copied into the project.
The table is derived from the read-only reference copy of the game assets the same way the game does it:

  References/ModdingDocs/minecraft-sources-26.3/
    assets/minecraft/font/default.json          -> include/space, include/default, include/unifont
    assets/minecraft/font/include/space.json    -> "space" provider: ' ' advances 4
    assets/minecraft/font/include/default.json  -> bitmap providers in order: nonlatin_european, accented, ascii
    net/minecraft/client/gui/font/providers/BitmapProvider.java
        glyphWidth = imageWidth / columns, scale = height / glyphHeight (height defaults to 8),
        actual = rightmost column with luminance-or-alpha != 0, +1;
        advance = (int)(0.5 + actual * scale) + 1;  the first provider that defines a codepoint wins.
    com/mojang/blaze3d/font/GlyphInfo.java       -> bold adds getBoldOffset() = 1 to every advance (spaces included)
    net/minecraft/client/StringSplitter.java     -> a line wraps only when its width > maxWidth (114 in a book)

    python tools/books/glyph_metrics.py          (re-derive the table; needs the References folder)
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TABLE = HERE / "vanilla_widths.json"
MC = HERE.parent.parent.parent / "References" / "ModdingDocs" / "minecraft-sources-26.3" / "assets" / "minecraft"

# Codepoints we keep: ASCII plus Latin-1/Latin Extended-A and general punctuation (quotes, dashes, ellipsis).
KEEP = [range(0x20, 0x7F), range(0xA0, 0x180), range(0x2010, 0x2027)]


def derive():
    from PIL import Image
    widths = {}
    space = json.loads((MC / "font/include/space.json").read_text(encoding="utf-8"))
    for p in space["providers"]:
        for ch, adv in p["advances"].items():
            widths.setdefault(ord(ch), float(adv))
    default = json.loads((MC / "font/include/default.json").read_text(encoding="utf-8"))
    for p in default["providers"]:
        if p["type"] != "bitmap":
            continue
        ns, path = p["file"].split(":", 1)
        img = Image.open(MC / "textures" / path).convert("RGBA")
        rows = p["chars"]
        cols = len(rows[0])
        gw, gh = img.width // cols, img.height // len(rows)
        scale = p.get("height", 8) / gh
        px = img.load()
        for gy, row in enumerate(rows):
            for gx, ch in enumerate(row):
                cp = ord(ch)
                if cp == 0 or cp in widths:
                    continue
                actual = 0
                for x in range(gw - 1, -1, -1):
                    if any(px[gx * gw + x, gy * gh + y][3] != 0 for y in range(gh)):
                        actual = x + 1
                        break
                widths[cp] = float(int(0.5 + actual * scale) + 1)
    keep = {}
    for r in KEEP:
        for cp in r:
            if cp in widths:
                keep[f"{cp:04X}"] = widths[cp]
    TABLE.write_text(json.dumps(keep, indent=0, sort_keys=True) + "\n", encoding="utf-8")
    print(f"glyph_metrics: {len(keep)} advances written to {TABLE.name}")


_cache = None


def vanilla():
    global _cache
    if _cache is None:
        if not TABLE.exists():
            derive()
        _cache = {int(k, 16): v for k, v in json.loads(TABLE.read_text(encoding="utf-8")).items()}
    return _cache


def char_width(ch, bold=False):
    w = vanilla().get(ord(ch))
    if w is None:
        raise KeyError(f"character {ch!r} (U+{ord(ch):04X}) has no measured width in the default font")
    return w + (1 if bold else 0)


if __name__ == "__main__":
    if not MC.exists():
        sys.exit("glyph_metrics: References/ModdingDocs/minecraft-sources-26.3 not found")
    derive()
    t = vanilla()
    print("sample:", {c: t[ord(c)] for c in "aiIlmW .,'!"})
