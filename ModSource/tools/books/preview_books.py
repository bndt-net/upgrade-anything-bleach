#!/usr/bin/env python3
"""Preview sheet of the lore books, rendered without the game: Design/sheets/lore_books.png

    python tools/books/preview_books.py        (from ModSource; runs the book layout and the cover script)

Top: every cover large, then at inventory size on slot squares. Below: for one book of each house, the title
page and one inner page as the layout will set them: the same lines, advances and colours that go into the loot
tables, the bleachmod:lore glyphs from lore_font.py, on a book page drawn here. The body letters are this
project's own approximate 5x7 alphabet (pixfont.py), placed on the real vanilla advance widths, so the line
breaks and line widths are true; the letter shapes are only close to the game's.
"""
import importlib.util
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_books  # noqa: E402
import lore_font  # noqa: E402
import pixfont  # noqa: E402
from house_styles import PAGE_WIDTH, PAGE_LINES  # noqa: E402

ROOT = HERE.parent.parent.parent
SHEET = ROOT / "Design" / "sheets" / "lore_books.png"
COVERS = HERE.parent / "textures" / "lore_books.py"

PAGE_BG = (236, 226, 198, 255)
PAGE_EDGE = (198, 182, 146, 255)
PAGE_SHADE = (222, 209, 176, 255)
SHEET_BG = (52, 46, 50, 255)
LABEL = (232, 224, 210, 255)
SCALE = 3

SAMPLES = [  # (book id, inner page index): one per house
    ("founding_of_the_gotei_13", 1),
    ("shikai_and_bankai", 1),
    ("urahara_field_notes", 3),
    ("expedition_journal_1", 1),
    ("expedition_journal_3", 6),
    ("the_quincy_and_the_great_purge", 1),
    ("the_arrancar_and_the_espada", 1),
    ("fullbring_the_soul_of_things", 1),
    ("the_soul_king", 1),
]


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def put(img, x, y, c):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)


def draw_text_glyph(img, ch, x, y, color, bold, italic):
    rows = pixfont.glyph(ch)
    for gy, row in enumerate(rows):
        shear = 1 if italic and gy < 4 else 0
        for gx, p in enumerate(row):
            if p == "#":
                put(img, x + gx + shear, y + gy, color)
                if bold:
                    put(img, x + gx + shear + 1, y + gy, color)


def draw_lore_glyph(img, grid, tinted, x, y, color):
    for gy, row in enumerate(grid):
        for gx, p in enumerate(row):
            if p == ".":
                continue
            if tinted:
                v = lore_font.TINT[p] / 255
                c = tuple(int(color[i] * v) for i in range(3)) + (255,)
            else:
                c = lore_font.PAL[p] + (255,)
            put(img, x + gx, y + gy, c)


def draw_page(lines, index, total):
    """One book page at 1x: 150 x 170 with the text area at (18, 26)."""
    W, H = 150, 168
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for y in range(H):
        for x in range(W):
            edge = x in (0, W - 1) or y in (0, H - 1)
            img.putpixel((x, y), PAGE_EDGE if edge else (PAGE_SHADE if x < 5 or y > H - 4 else PAGE_BG))
    ox, oy = 18, 26
    # page indicator, right aligned like the game's "Page 1 of 9"
    ind = f"Page {index + 1} of {total}"
    iw = sum(build_books.width_of(c, ()) for c in ind)
    x = ox + PAGE_WIDTH + 12 - iw
    for c in ind:
        draw_text_glyph(img, c, int(x), 12, (40, 32, 26, 255), False, False)
        x += build_books.width_of(c, ())
    grids = lore_font.grids()
    by_char = {g["char"]: n for n, g in build_books.GLYPHS.items()}
    for li, line in enumerate(lines[:PAGE_LINES]):
        x = ox
        y = oy + li * 9
        for ch, sty in line:
            s = dict(sty)
            adv = build_books.width_of(ch, sty)
            color = hexrgb(s.get("color", "#000000")) + (255,)
            if s.get("font") == build_books.FONT:
                name = by_char[ch]
                if name in grids:
                    g, tinted = grids[name]
                    draw_lore_glyph(img, g, tinted, int(x), y, color)
            else:
                draw_text_glyph(img, ch, int(x), y, color, s.get("bold"), s.get("italic"))
                if s.get("underlined"):
                    for k in range(int(adv)):
                        put(img, int(x) + k, y + 8, color)
                if s.get("strikethrough"):
                    for k in range(int(adv)):
                        put(img, int(x) + k, y + 3, color)
            x += adv
    return img


def label(img, s, x, y, color=LABEL, scale=2):
    for c in s:
        g = pixfont.glyph(c)
        for gy, row in enumerate(g):
            for gx, p in enumerate(row):
                if p == "#":
                    for dx in range(scale):
                        for dy in range(scale):
                            put(img, x + gx * scale + dx, y + gy * scale + dy, color)
        x += (len(g[0]) + 1 if g else 3) * scale
    return x


def load_covers():
    if not COVERS.exists():
        return {}
    spec = importlib.util.spec_from_file_location("lore_books", COVERS)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.build_all(write=False)


def main():
    books = {b.id: (b, pages) for b, pages in build_books.load_books()}
    covers = load_covers()
    page_w, page_h = 150 * SCALE, 168 * SCALE
    cols = 3
    rows = (len(SAMPLES) + cols - 1) // cols
    cell_w = page_w * 2 + 24
    cell_h = page_h + 40
    cover_cols = 7
    cover_rows = (len(books) + cover_cols - 1) // cover_cols
    cover_cell = 200
    W = max(cols * cell_w + 40, cover_cols * cover_cell + 40)
    top = 60
    covers_h = cover_rows * (cover_cell + 10) + 120 if covers else 0
    H = top + covers_h + rows * cell_h + 40
    sheet = Image.new("RGBA", (W, H), SHEET_BG)
    label(sheet, "Shonen Awakening: Bleach - lore books (covers, title pages, inner pages)", 20, 20, scale=3)
    y = top
    if covers:
        ids = sorted(books)
        for i, bid in enumerate(ids):
            cx = 20 + (i % cover_cols) * cover_cell
            cy = y + (i // cover_cols) * (cover_cell + 10)
            big = covers[bid].resize((128, 128), Image.NEAREST)
            frame = Image.new("RGBA", (136, 136), (139, 139, 139, 255))
            sheet.alpha_composite(frame, (cx + 26, cy))
            sheet.alpha_composite(big, (cx + 30, cy + 4))
            name = bid.replace("the_", "").replace("_and_", " & ").replace("_", " ")
            label(sheet, name[:26], cx + 4, cy + 144, scale=1)
        y += cover_rows * (cover_cell + 10)
        # inventory size: 1x and 2x on slot squares
        label(sheet, "inventory size (1x, 2x):", 20, y + 4, scale=2)
        y += 26
        for i, bid in enumerate(ids):
            sx = 20 + i * 40
            slot = Image.new("RGBA", (18, 18), (139, 139, 139, 255))
            for k in range(18):
                slot.putpixel((k, 0), (55, 55, 55, 255))
                slot.putpixel((0, k), (55, 55, 55, 255))
                slot.putpixel((k, 17), (255, 255, 255, 255))
                slot.putpixel((17, k), (255, 255, 255, 255))
            sheet.alpha_composite(slot, (sx, y))
            sheet.alpha_composite(covers[bid], (sx + 1, y + 1))
            slot2 = slot.resize((36, 36), Image.NEAREST)
            sheet.alpha_composite(slot2, (sx, y + 24))
            sheet.alpha_composite(covers[bid].resize((32, 32), Image.NEAREST), (sx + 2, y + 26))
        y += 80
    for i, (bid, inner) in enumerate(SAMPLES):
        b, pages = books[bid]
        cx = 20 + (i % cols) * cell_w
        cy = y + (i // cols) * cell_h
        label(sheet, f"{bid}  [{b.meta['house']}]", cx, cy, scale=2)
        p0 = draw_page(pages[0], 0, len(pages)).resize((page_w, page_h), Image.NEAREST)
        inner = min(inner, len(pages) - 1)
        p1 = draw_page(pages[inner], inner, len(pages)).resize((page_w, page_h), Image.NEAREST)
        sheet.alpha_composite(p0, (cx, cy + 22))
        sheet.alpha_composite(p1, (cx + page_w + 12, cy + 22))
    SHEET.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(SHEET)
    print(f"preview_books: {SHEET} ({sheet.width}x{sheet.height})")


if __name__ == "__main__":
    main()
