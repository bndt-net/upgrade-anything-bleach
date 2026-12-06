"""Spawn eggs (16x16) for the faction mobs and NPCs, in the same egg as eggs.py
(body colour, spots, a small motif) but with a tiny face/hair motif instead of a
Hollow mask, because these are people.

    python ModSource/tools/textures/faction_eggs.py [id ...]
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
    # Royal Guard (Zero Division)
    "ichibe": [".SSSS.", "kkSSkk", "SkSSkS", "SkkkkS", "kkkkkk", ".kkkk."],
    "tenjiro": ["hhhhh.", "hhhhhh", "hSSSSh", "SkSSkS", "SkkkkS", ".SSSS."],
    "kirio": ["..hh..", ".hhhh.", "hSSSSh", "SkSSkS", "SSrrSS", ".SSSS."],
    "oetsu": ["GGGGGG", "rrrrrr", "kkrrkk", "rrrrrr", "rWWWWr", ".rrrr."],
    "senjumaru": ["g.hh.g", "hhhhhh", "hSSSSh", "rkSSkr", "SSSSSS", ".SrrS."],
    # NPCs met in the world (structures and contacts)
    "shinji": ["hhhhhh", "hhhhhh", "hkSSkh", "hWWWWh", "hSSSSh", "wwkkww", "..kk.."],
    "ginjo": [".hhhh.", "hhhhhh", "hSSSSh", "hkSSkh", "SSssSS", "GGSSGG", "GGkrGG"],
    "quincy": ["hhhhhh", "hhSShh", "hrSSrh", "SSSSSS", "WWrrWW", "WrrrrW", "..rr.."],
    "pit_master": ["..hh..", ".hhhh.", "hkSSkh", "SrSSrS", "WWWWWW", "WkWkWk", "KK..KK"],
    "kukaku": ["WWWWWW", "rrrrrr", "kkkkkk", "kSSSSk", "SGSSGS", "kSSSSk", ".WSSW."],
    "clinic_doctor": ["hhhhhh", "hSSSSh", "wkwwkw", "SSSSSS", "ShhhhS", "WGrrGW", "W.rr.W"],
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
    # Royal Guard: white bodies with gold spots, each a slightly different white and gold
    "ichibe_hyosube": ("f4f2ec", "e8c040", "ichibe", "121014", "ffffff", "ffffff"),
    "tenjiro_kirinji": ("eeeef2", "f0d060", "tenjiro", "1e1c22", "ffffff", "ffffff"),
    "kirio_hikifune": ("f6eef2", "d8a828", "kirio", "b874b0", "d04060", "ffffff"),
    "oetsu_nimaiya": ("f0f0e6", "e8b848", "oetsu", "121014", "7a4a30", "2a2a30"),
    "senjumaru_shutara": ("f4f0ea", "c89a2a", "senjumaru", "121014", "c8283a", "ffffff"),
    # NPCs: Shinji in his white coat with blond spots, Ginjo's black coat with grey fur, the Quincy in white
    # and Quincy blue, the pit master's tan skin with dark bracers, Kukaku in indigo and red, the doctor's
    # white coat over a blue shirt and maroon tie
    "visored_shinji": ("e8e8ec", "f0c060", "shinji", "f0c060", "ffffff", "ffffff"),
    "xcution_ginjo": ("1c1c22", "a8a49a", "ginjo", "121014", "d8d8d8", "a8a49a"),
    "quincy_wanderer": ("eaecf2", "2a5ac8", "quincy", "1e2030", "2a5ac8", "ffffff"),
    "pit_master": ("c8956a", "3a2a22", "pit_master", "6a4a30", "e8b020", "ffffff"),
    "kukaku_shiba": ("2c3260", "c8283a", "kukaku", "121014", "c8283a", "3aa860"),
    "clinic_doctor": ("e8e8ec", "6a8ac8", "clinic_doctor", "5a4030", "8a1c28", "6a8ac8"),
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


def _inside(x, y):
    return 1 <= y <= 14 and abs(x + 0.5 - 8) <= eggs.EGG_HW[y - 1] - 0.5


def soul_reaper_egg():
    """A Soul Reaper: black shihakusho egg; a face under black hair, the white kosode collar crossing in a V
    under the black robe, and the hilt of a zanpakuto at the left hip."""
    s = eggs.egg("1c1c22", "2c2c34", "none", "ffffff")
    rows = [
        "...kKKk...",
        "..kKkkKk..",
        "..kSSSSk..",
        "..SkSSkS..",
        "...SssS...",
        ".W.....W..",
        "..W...W...",
        "...W.W....",
        "....W.....",
    ]
    pal = {"k": C("121014"), "K": C("3e3d48"), "S": C("e8c4a0"), "s": C("c99c78"), "W": C("f2f0ea")}
    m = Sprite(16)
    m.stamp(rows, pal, 3, 2)
    for (x, y), c in m.px.items():
        if _inside(x, y):
            s.put(x, y, c)
    hilt = (((2, 9), C("f2f0ea")), ((3, 10), C("4a3060")), ((3, 9), C("6a4a8a")), ((4, 10), C("f2f0ea")),
            ((4, 11), C("6a4a8a")), ((5, 11), C("4a3060")), ((5, 12), C("e8c040")), ((6, 11), C("e8c040")),
            ((6, 12), C("8a6a3a")))
    for (x, y), c in hilt:                                # zanpakuto hilt at the hip: wrapped grip, gold guard
        if _inside(x, y):
            s.put(x, y, c)
    return s


def kototsu_egg():
    """The Kototsu, the Dangai's Cleaner: a black, train-like mass filling the egg, ridged across like the
    front of a locomotive, with its single headlight glaring out of the middle."""
    s = eggs.egg("141418", "2c2c34", "none", "ffffff")
    body = ramp("4a4a58", "34343e", "24242c", "16161c", "0c0c10")
    for y in range(1, 15):
        for x in range(16):
            if not _inside(x, y):
                continue
            dx, dy = (x + 0.5 - 8) / 6.0, (y - 8.0) / 7.0
            d = -0.6 * dx - 0.7 * dy                      # rounded front, lit from the top left
            k = 1 if d > 0.35 else 2 if d > -0.25 else 3
            if y == 11:
                k = 0                                     # lit top edge of the bumper ridge
            elif y == 12:
                k = 4                                     # its shadow
            s.put(x, y, body[k])
    for (x, y) in ellipse_set(7.5, 7.5, 3.2, 3.2):
        if _inside(x, y):
            s.put(x, y, C("5a5230"))                      # faint glare round the lamp
    glow = [(6, 7), (7, 6), (8, 6), (9, 7), (9, 8), (8, 9), (7, 9), (6, 8)]
    for p in glow:
        s.put(*p, C("d8b840"))                            # halo
    for p in ((7, 7), (8, 7), (7, 8), (8, 8)):
        s.put(*p, C("fff07a"))                            # the one light
    s.put(7, 7, C("ffffff"))
    for x in range(4, 12):
        if _inside(x, 13):
            s.put(x, 13, body[0] if x % 2 else body[3])   # a grille at the bottom, like a cowcatcher
    return s


EGG_DRAW = {"soul_reaper": soul_reaper_egg, "kototsu": kototsu_egg}   # eggs drawn whole instead of from a motif


def main(only=None):
    """Draw every egg, or only the ids given on the command line."""
    for mob, args in MOBS.items():
        if only and mob not in only:
            continue
        spr = EGG_DRAW[mob]() if mob in EGG_DRAW else faction_egg(*args)
        spr.save(os.path.join(ITEM_DIR, mob + "_spawn_egg.png"))


if __name__ == "__main__":
    main(set(sys.argv[1:]))
