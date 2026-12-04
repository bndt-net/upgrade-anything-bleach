"""Spawn eggs (16x16) for the faction mobs and NPCs, in the same egg as eggs.py
(body colour, spots, a small motif) but with a tiny face/hair motif instead of a
Hollow mask, because these are people.

    python ModSource/tools/textures/faction_eggs.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from pixlib import *  # noqa: E402,F401,F403
import eggs  # noqa: E402

eggs.MASKS.setdefault("none", [])

# Motif letters: W white, w white shade, k black, S skin, s skin shade, g gold,
# K dark patch, h hair (per mob), r accent (per mob), G second colour (per mob).
MOTIFS = {
    "soul_reaper": ["W....W", ".W..W.", "..WW..", "......", "WWWWWW"],
    "jidanbo": ["kkkkkk", "kSSSSk", "SkSSkS", "SSssSS", "SkkkkS", "k....k"],
    "soi_fon": ["kkkkkk", "kSSSSk", "kkSSkk", "W.SS.W", "W....W", "g....g"],
    "byakuya": ["WkWWkW", "kkkkkk", "kSSSSk", "kSkkSk", "kSSSSk", ".rrrr."],
    "hitsugaya": ["W.W.W.", "WWWWWW", "WSSSSW", "SrSSrS", "SSSSSS", "GGGGGG"],
    "kenpachi": ["g.g.g.", "kkkkkk", "kSSSSk", "KKSSkS", "SSSSSS", ".SssS."],
    "yamamoto": ["SSSSSS", "WWSSWW", "SkSSkS", "WWWWWW", ".WWWW.", "..WW.."],
    "arrancar": ["kkkkkk", "kSSSSk", "SkSSkS", "SSSWWW", "...kWk"],
    "grimmjow": ["hhhhhh", "hSSSSh", "SrSSrS", "SSSWWW", "...kWk"],
    "nnoitra": ["kkkkkk", "kSSSSk", "KKSSkS", "kSSSSk", "WkWkWk", "k....k"],
    "ulquiorra": ["WWkkkk", "WkSSSk", "WSkSSk", "WSrSSr", "kSrSSr", "k....k"],
    "starrk": ["hhhhhh", "hSSSSh", "SkSSkS", "SSssSS", "WkWkWk"],
    "kototsu": [".gggg.", "gGGGGg", "gGWWGg", "gGGGGg", ".gggg."],
    "urahara": [".GWGW.", "GWGWGW", "WWWWWW", "SkkkkS", "SSSSSS", ".hhhh."],
}

# id: (body, spot, motif, hair, accent, second)
MOBS = {
    "soul_reaper": ("1c1c22", "44444e", "soul_reaper", "121014", "ffffff", "ffffff"),
    "jidanbo": ("b07a4a", "2a2a32", "jidanbo", "121014", "ffffff", "ffffff"),
    "captain_soi_fon": ("1c1c22", "e8c040", "soi_fon", "121014", "ffffff", "ffffff"),
    "captain_byakuya": ("e6e6ec", "f2a0c0", "byakuya", "121014", "f2a0c0", "ffffff"),
    "captain_hitsugaya": ("2a9a8a", "e6f6ff", "hitsugaya", "ffffff", "2ad0a0", "1c1c22"),
    "captain_kenpachi": ("1c1c22", "f0d040", "kenpachi", "121014", "ffffff", "ffffff"),
    "captain_yamamoto": ("8a3018", "ffb030", "yamamoto", "ffffff", "ffffff", "ffffff"),
    "arrancar": ("e8e8ec", "2a2a30", "arrancar", "121014", "ffffff", "ffffff"),
    "espada_grimmjow": ("4aa8f0", "eeeef4", "grimmjow", "2a7ad0", "3ad0e8", "ffffff"),
    "espada_nnoitra": ("26262c", "f0d040", "nnoitra", "121014", "ffffff", "ffffff"),
    "espada_ulquiorra": ("e0e0da", "2aa860", "ulquiorra", "121014", "2aa860", "ffffff"),
    "espada_starrk": ("7a5a40", "4a6ac8", "starrk", "4a3020", "ffffff", "ffffff"),
    "kototsu": ("141418", "2c2c34", "kototsu", "121014", "ffffff", "fff07a"),
    "urahara": ("2e4430", "d8d8c8", "urahara", "e8d070", "ffffff", "3e7a3a"),
}


def faction_egg(body, spot, motif, hair, accent, second):
    s = eggs.egg(body, spot, "none", "ffffff")
    pal = {"W": C("f6f4ee"), "w": C("c4bfb4"), "k": C("121014"), "S": C("e8b890"), "s": C("c08c68"),
           "g": C("e8c040"), "K": C("26262c"), "h": C(hair), "r": C(accent), "G": C(second)}
    rows = MOTIFS[motif]
    oy = 4 if len(rows) <= 5 else 3
    m = Sprite(16)
    m.stamp(rows, pal, 5, oy)
    base = C(body)
    lum = sum(base[:3]) / 3
    for p, c in m.px.items():
        s.put(*p, c)
    if lum > 110:
        # keep pale motifs readable on a pale egg, as eggs.py does for masks
        for (x, y), c in list(m.px.items()):
            if sum(c[:3]) / 3 < 200:
                continue
            for dx, dy in N4:
                q = (x + dx, y + dy)
                inside = 1 <= q[1] <= 14 and abs(q[0] + 0.5 - 8) <= eggs.EGG_HW[q[1] - 1] - 0.5
                if q not in m.px and inside:
                    s.put(*q, darken(base, 0.66))
    return s


def main():
    for mob, args in MOBS.items():
        faction_egg(*args).save(os.path.join(ITEM_DIR, mob + "_spawn_egg.png"))


if __name__ == "__main__":
    main()
