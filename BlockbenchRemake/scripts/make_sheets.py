"""Collects every mob's compare.png into one page per family, plus index.html.

Run from the project folder:  python BlockbenchRemake/scripts/make_sheets.py
Writes BlockbenchRemake/pictures/_sheets/<n>_<family>.png and BlockbenchRemake/index.html.
"""
import html
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
PICTURES = ROOT / "pictures"
SHEETS = PICTURES / "_sheets"

FAMILIES = [
    ("Hollows", ["fishbone_d", "hexapodus", "acidwire", "shrieker", "grand_fisher"]),
    ("Menos and giants", ["gillian", "forest_gillian", "evolving_gillian", "hooleer", "runuganga"]),
    ("Adjuchas", ["adjuchas_grimmjow", "adjuchas_shawlong", "adjuchas_yylfordt", "adjuchas_apacci",
                  "adjuchas_sung_sun"]),
    ("Vasto Lordes and the Plus", ["vasto_white", "vasto_horned", "vasto_ulquiorra", "vasto_harribel",
                                   "vasto_baraggan", "plus"]),
    ("Arrancar and Espada", ["arrancar", "espada_grimmjow", "espada_grimmjow_released", "espada_nnoitra",
                             "espada_nnoitra_released", "espada_starrk", "espada_starrk_released",
                             "espada_ulquiorra", "espada_ulquiorra_released", "espada_ulquiorra_segunda"]),
    ("Privaron Espada", ["privaron_dordoni", "privaron_dordoni_released", "privaron_cirucci",
                         "privaron_cirucci_released", "privaron_gantenbainne",
                         "privaron_gantenbainne_released"]),
    ("Soul Society", ["soul_reaper", "captain_byakuya", "captain_hitsugaya", "captain_kenpachi",
                      "captain_soi_fon", "captain_yamamoto", "jidanbo", "urahara"]),
    ("Exiles, traders and mod souls", ["exile_chispa", "exile_caparazon", "exile_pinto",
                                       "expedition_survivor", "rukongai_merchant", "mod_soul",
                                       "mod_soul_kon"]),
    ("Wildlife and the mount", ["hell_butterfly", "spirit_koi", "rukon_ayu", "bawabawa"]),
]

CELL_W = 1000          # width each compare.png is scaled to
COLUMNS = 2
GAP = 16
TITLE_H = 54
BACK = (139, 148, 166)


def font(size):
    for name in ("segoeui.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def sheet(index, title, ids):
    cells, missing = [], []
    for mob in ids:
        path = PICTURES / mob / "compare.png"
        if not path.exists():
            missing.append(mob)
            continue
        picture = Image.open(path).convert("RGB")
        height = round(picture.height * CELL_W / picture.width)
        cells.append(picture.resize((CELL_W, height), Image.LANCZOS))
    if not cells:
        return None, missing
    rows = [cells[i:i + COLUMNS] for i in range(0, len(cells), COLUMNS)]
    width = COLUMNS * CELL_W + (COLUMNS + 1) * GAP
    height = TITLE_H + sum(max(c.height for c in row) + GAP for row in rows)
    page = Image.new("RGB", (width, height), BACK)
    draw = ImageDraw.Draw(page)
    draw.text((GAP, 10), f"{title}: top row the mod's model, bottom row the Blockbench remake",
              fill=(20, 22, 30), font=font(28))
    y = TITLE_H
    for row in rows:
        for column, cell in enumerate(row):
            page.paste(cell, (GAP + column * (CELL_W + GAP), y))
        y += max(c.height for c in row) + GAP
    SHEETS.mkdir(parents=True, exist_ok=True)
    name = f"{index:02d}_{title.lower().replace(',', '').replace(' ', '_')}.png"
    page.save(SHEETS / name, optimize=True)
    return name, missing


def main():
    listed = {mob for _, ids in FAMILIES for mob in ids}
    extra = sorted(p.name for p in PICTURES.iterdir()
                   if p.is_dir() and not p.name.startswith("_") and p.name not in listed)
    families = FAMILIES + ([("Others", extra)] if extra else [])
    parts = ["<!doctype html><meta charset='utf-8'><title>Blockbench remake: every mob</title>",
             "<style>body{background:#8b94a6;font-family:Segoe UI,Arial,sans-serif;color:#14161e;margin:20px}"
             "img{max-width:100%;display:block;margin:6px 0 22px}h2{margin-top:36px}"
             "a{color:#14161e}</style>",
             "<h1>Blockbench remake: every mob</h1>",
             "<p>In each picture the top row is the model the mod uses and the bottom row is the remake, "
             "at the same scale: front, side, back, angled.</p>"]
    all_missing = []
    for index, (title, ids) in enumerate(families, 1):
        name, missing = sheet(index, title, ids)
        all_missing += missing
        parts.append(f"<h2>{html.escape(title)}</h2>")
        for mob in ids:
            if mob in missing:
                parts.append(f"<p>{mob}: no picture yet</p>")
                continue
            parts.append(f"<h3>{mob}</h3><img src='pictures/{mob}/compare.png' alt='{mob}'>"
                         f"<p><a href='pictures/{mob}/detail.png'>large picture of the remake</a></p>")
        print(f"{title}: {name or 'nothing'} ({len(ids) - len(missing)} of {len(ids)})")
    (ROOT / "index.html").write_text("\n".join(parts), encoding="utf-8")
    if all_missing:
        print("no compare.png yet:", ", ".join(all_missing))
    return 0


if __name__ == "__main__":
    sys.exit(main())
