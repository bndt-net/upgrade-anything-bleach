"""Spawn eggs (16x16): vanilla-style egg in each Hollow's body colour with a
tiny white mask motif that changes with the Hollow's tier."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pixlib import *  # noqa: E402,F401,F403

# egg half-widths for rows y = 1..14 (centre between x = 7 and 8)
EGG_HW = [2, 3, 4, 4, 5, 5, 5, 6, 6, 6, 6, 5, 5, 4]

# --- mask motifs (6 wide, drawn at x = 5, y = 4) ------------------------------
# W white, w shade, k black, r accent colour, g gold, o mask outline
MASKS = {
    "round": [".WWWW.", "WWWWWw", "WkWWkw", "WWWWWw", ".kWkw."],
    "fish": [".WWWW.", "WWWWWw", "WkWWkw", "WWWWWw", "WkWkWk", ".w.w.."],
    "horned_t1": ["W....W", "WWWWWW", "WkWWkw", "WWWWWw", ".kWkw."],
    "grin": [".WWWW.", "WWWWWw", "WkWWkw", "WkkkkW", ".WWWw."],
    "lure": ["...r..", "...k..", ".WWWW.", "WkWWkw", "WWWWWw", ".kWkw."],
    "gillian": ["WWWWWw", "WkWWkw", "WWWWWw", ".WWWw.", "..Ww..", "..W..."],
    "gillian_jaw": ["WWWWWw", "WkWWkw", "WWWWWw", ".kWWk.", "..Ww..", "..W..."],
    "gillian_horn": ["r....r", "WWWWWw", "WkrWkw", "WWWWWw", "..Ww..", "..W..."],
    "hooleer": ["..WWw.", ".WkWkw", "..ww..", ".gggg.", "ggkkgg", "ggkkgg", ".gggg."],
    "flat": ["......", "WWWWWW", "WkWWkw", "wwwwww"],
    "adj_cat": ["W....W", "WW..WW", "WWWWWw", "WrWWrw", ".WWWw.", "..kk.."],
    "adj_long": ["..WW..", ".WWWw.", ".WWWw.", "WkWWkw", ".WWWw.", "..Ww..", "..w..."],
    "adj_bull": ["W....W", ".W..W.", "WWWWWw", "WkWWkw", ".WWWw.", ".WkWw."],
    "adj_deer": ["W.WW.W", ".WW.W.", "..WW..", ".WWWw.", "WkWWkw", ".WWWw."],
    "adj_snake": [".WWWw.", "WWWWWw", "WkrWkr", ".WWWw.", "..rr.."],
    "v_harribel": ["g.gg.g", "gggggg", "WWWWWw", "WkWWkw", "kkkkkk", "WkWkWk"],
    "v_baraggan": ["g.gg.g", "gggggg", ".WWWw.", "WkWWkw", ".WkkW.", ".WkWk."],
    "v_ulquiorra": ["W.....", ".WWWw.", "WWWWWw", "WkWWkw", "WrWWrw", ".WWWw."],
    "v_white": ["W....W", ".W..W.", "WWWWWw", "WkWWkw", "WWWWWw", "WkWkWk"],
    "v_horned": ["W....W", "W....W", ".WWWW.", "WkWWkw", "WkWkWk", ".WWWw."],
    "plus": ["rrr...", "r.r...", "rrrrr.", "..r.r.", "..rrr."],
}

# id: (body, spot, motif, accent)
MOBS = {
    "fishbone_d": ("5d7a45", "3c5230", "fish", "ffffff"),
    "hexapodus": ("55394a", "2e2028", "round", "ffffff"),
    "acidwire": ("6b6a3a", "b4c83a", "horned_t1", "ffffff"),
    "shrieker": ("7c7c3c", "4a4a22", "grin", "ffffff"),
    "grand_fisher": ("74502e", "4a3018", "lure", "fff0a0"),
    "gillian": ("232328", "45454e", "gillian", "ffffff"),
    "forest_gillian": ("3c3c44", "24242a", "gillian_jaw", "ffffff"),
    "evolving_gillian": ("282024", "8a1820", "gillian_horn", "d42a2a"),
    "hooleer": ("161619", "34343c", "hooleer", "ffffff"),
    "runuganga": ("bfb08a", "b0a586", "flat", "ffffff"),
    "adjuchas_grimmjow": ("94a6b8", "6ab0e0", "adj_cat", "4ac0ff"),
    "adjuchas_shawlong": ("a09a8c", "8e877a", "adj_long", "ffffff"),
    "adjuchas_yylfordt": ("a29682", "7e705a", "adj_bull", "ffffff"),
    "adjuchas_apacci": ("aa9c84", "8a6e50", "adj_deer", "ffffff"),
    "adjuchas_sung_sun": ("ab97a2", "e07ea6", "adj_snake", "e05a90"),
    "vasto_harribel": ("a89c80", "e8c03a", "v_harribel", "ffffff"),
    "vasto_baraggan": ("3a2c26", "c8a040", "v_baraggan", "ffffff"),
    "vasto_ulquiorra": ("9c9ca0", "1e1e22", "v_ulquiorra", "2aa860"),
    "vasto_white": ("1c1c20", "e6e6e6", "v_white", "ffffff"),
    "vasto_horned": ("aca292", "e05020", "v_horned", "ffffff"),
    "plus": ("dde6ec", "aebcc8", "plus", "8a96a2"),
}

SPOTS = [(5, 12), (6, 12), (10, 11), (9, 13), (10, 13), (4, 9), (11, 8), (12, 9)]


def egg(body, spot, motif, accent):
    s = Sprite(16)
    base = C(body)
    hi = mix(base, C("ffffff"), 0.32)
    sh = darken(base, 0.72)
    lum = sum(base[:3]) / 3
    if lum < 60:
        hi = mix(base, C("8a8a9a"), 0.45)
        sh = darken(base, 0.6)
    if lum > 110:
        hi = mix(base, C("ffffff"), 0.14)
    outl = darken(base, 0.42) if lum > 60 else C("050506")
    shape = set()
    for i, hw in enumerate(EGG_HW):
        y = 1 + i
        for x in range(8 - hw, 8 + hw):
            shape.add((x, y))
    for (x, y) in shape:
        dx, dy = (x - 7.5) / 6.0, (y - 9.0) / 8.0
        d = -0.65 * dx - 0.6 * dy
        c = hi if d > 0.42 else base if d > -0.25 else sh
        s.put(x, y, c)
    for p in SPOTS:
        if p in shape:
            s.put(*p, C(spot))
    s.put(5, 3, mix(hi, C("ffffff"), 0.5))
    s.put(4, 4, mix(hi, C("ffffff"), 0.3))
    # mask motif
    rows = MASKS[motif]
    pal = {"W": C("f6f4ee"), "w": C("c4bfb4"), "k": C("121014"), "r": C(accent),
           "g": C("e8c040"), "o": outl}
    if motif == "plus":
        pal["r"] = C("6e7a86")
    oy = 4 if len(rows) <= 5 else 3
    ox = 5
    m = Sprite(16)
    m.stamp(rows, pal, ox, oy)
    for p, c in m.px.items():
        s.put(*p, c)
    if lum > 110 and motif != "plus":
        # separate the white mask from a pale body
        for (x, y), c in list(m.px.items()):
            for dx, dy in N4:
                q = (x + dx, y + dy)
                if q in shape and q not in m.px:
                    s.put(*q, darken(base, 0.66))
    s.outline(outl)
    return s


def main():
    for mob, args in MOBS.items():
        egg(*args).save(os.path.join(ITEM_DIR, mob + "_spawn_egg.png"))


if __name__ == "__main__":
    main()
