"""Preview sheets of VFX pass 6 (vfx_pass6.py): the moves that had stand-ins, Shakkaho, and the punched-up impacts.

    python ModSource/tools/vfx/preview_pass6.py            # every sheet
    python ModSource/tools/vfx/preview_pass6.py moves      # or: swords, impacts

Writes Design/sheets/vfx_moves_pass6.png (Zanjutsu, Kido, Hyorinmaru, Shirayuki, Senbonzakura), vfx_swords_pass6.png
(Zabimaru, Ryujin Jakka, Shinso, Suzumebachi, the Quincy arrow strike) and vfx_impacts_pass6.png (the big impacts with
the pass-6 punch). One row per kind, set up the way Combat plays it.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from preview_pass5 import sheet  # noqa: E402

CHEST = 1.1
EYE = 1.62
Z = (0, 0, 1)

MOVES = [
    ("COUNTER_GUARD", "feet", dict(cam=3.2), [0, 1, 2, 4, 8, 14, 19]),
    ("COUNTER_FLASH", "defender's chest, dir = to the attacker", dict(at=(0, CHEST, 0), dir=Z, cam=3), [0, 1, 2, 3, 5, 8, 11]),
    ("ZANJUTSU_CUT", "chest, dir = look, scale 1.1", dict(at=(0, CHEST, 0), dir=Z, scale=1.1, cam=4.5), [0, 1, 2, 3, 5, 8, 11]),
    ("SENKA_STRIKE", "start, dir = the step (5)", dict(dir=(0, 0, 5), cam=6), [0, 1, 2, 3, 5, 8, 12]),
    ("RUSHING_CUT", "start, dir = the dash (8)", dict(dir=(0, 0, 8), cam=8), [0, 1, 2, 3, 5, 8, 12]),
    ("SHAKKAHO_TRAIL", "rides the ball", dict(at=(0, CHEST, 0), dir=(0, 0, 1.8), cam=7), [1, 3, 5, 7, 9, 10, 11]),
    ("SHAKKAHO_IMPACT", "where it lands", dict(at=(0, 1.0, 0), dir=Z, cam=5), [0, 1, 2, 4, 7, 12, 20]),
    ("TSURARA_VOLLEY", "feet, dir = flat look (one of three volleys)", dict(dir=Z, cam=6), [0, 1, 2, 4, 6, 9, 13]),
    ("SENNEN_HYORO_MARK", "the spot, scale = radius / 2.5 (1.4)", dict(scale=1.4, cam=9), [0, 2, 4, 8, 12, 18, 23]),
    ("SENNEN_HYORO_CLOSE", "the spot, scale = radius / 2 (1.75)", dict(scale=1.75, cam=11), [0, 1, 3, 4, 6, 12, 24]),
    ("SHIRAFUNE_BLADE", "eye, dir = to the end (14)", dict(at=(0, EYE, 0), dir=(0, 0, 14), cam=9), [0, 1, 2, 3, 5, 8, 12]),
    ("GOKEI_SPHERE", "the spot, scale = radius (3)", dict(scale=3, cam=10), [1, 3, 5, 8, 10, 14, 22]),
]

SWORDS = [
    ("WHIP_SWEEP", "chest, dir = look, scale = reach / 3.5 (2)", dict(at=(0, CHEST, 0), dir=Z, scale=2, cam=9),
     [0, 1, 2, 3, 5, 8, 12]),
    ("HIGA_ZEKKO", "1 above the spot, scale 0.8 (one of three)", dict(at=(0, 1, 0), scale=0.8, cam=7), [0, 1, 2, 3, 4, 8, 14]),
    ("JOKAKU_ENJO", "centre, scale = radius / 3 (2)", dict(scale=2, cam=13), [0, 2, 5, 10, 15, 20, 23]),
    ("TENCHI_KAIJIN_CUT", "chest, dir = to the end (16), scale 1.2", dict(at=(0, CHEST, 0), dir=(0, 0, 16), scale=1.2, cam=12),
     [0, 1, 2, 4, 7, 11, 16]),
    ("EXTENDING_SWEEP", "eye, dir = to one edge's end (10)", dict(at=(0, EYE, 0), dir=(0, 0, 10), cam=10), [0, 1, 2, 3, 5, 7, 10]),
    ("NIGEKI_FIRST", "the target", dict(at=(0, CHEST, 0), cam=2.6), [0, 1, 2, 4, 8, 16, 24]),
    ("NIGEKI_SECOND", "the target, six ticks later", dict(at=(0, CHEST, 0), cam=3.2), [0, 1, 2, 3, 5, 9, 14]),
    ("SHUNKO_STRIKE", "feet, dir = flat look, scale 1.2", dict(dir=Z, scale=1.2, cam=8), [0, 1, 2, 3, 5, 9, 15]),
    ("REISHI_IMPACT", "a Heilig Pfeil striking", dict(at=(0, 1.2, 0), dir=Z, cam=2.6), [0, 1, 2, 3, 5, 7, 9]),
]

IMPACTS = [
    ("GETSUGA_IMPACT", "Getsuga Tensho", dict(at=(0, 1.2, 0), dir=Z, cam=7), [0, 1, 2, 4, 7, 11, 17]),
    ("GETSUGA_BLACK_IMPACT", "black Getsuga (+ inverted frame on screen)", dict(at=(0, 1.2, 0), dir=Z, cam=8),
     [0, 1, 2, 4, 7, 12, 19]),
    ("ICE_IMPACT", "Hyorinmaru dragon, Ryusenka", dict(at=(0, 1.2, 0), dir=Z, cam=7), [0, 1, 2, 4, 7, 12, 21]),
    ("HIKOTSU_IMPACT", "Hikotsu Taiho", dict(at=(0, 1.2, 0), dir=Z, cam=11), [0, 1, 2, 4, 7, 14, 25]),
    ("RAIKOBEN_EXPLOSION", "Jakuho Raikoben", dict(at=(0, 1.2, 0), dir=Z, cam=22), [0, 2, 3, 5, 9, 20, 40]),
    ("KAMISHINI_EXTEND", "Kamishini no Yari (end of a 30-block line)", dict(at=(0, EYE, 0), dir=(0, 0, 30), cam=20),
     [0, 1, 2, 4, 6, 10, 15]),
    ("KYOKUJITSUJIN", "Kyokujitsujin", dict(dir=Z, cam=12), [3, 4, 5, 7, 10, 18, 30]),
    ("FULLBRING_IMPACT", "Bringer blast / blade striking (client)", dict(at=(0, 1.2, 0), dir=Z, color=0x5CFF8A, cam=3.5),
     [0, 1, 2, 3, 5, 8, 11]),
    ("CERO_IMPACT", "Cero", dict(at=(0, 1.2, 0), dir=Z, cam=8), [0, 1, 2, 4, 7, 12, 22]),
    ("GRAN_REY_CERO_IMPACT", "Gran Rey Cero (+ inverted frame on screen)", dict(at=(0, 1.2, 0), dir=Z, cam=16),
     [0, 2, 3, 5, 9, 18, 40]),
]


def main(which):
    if not which or "moves" in which:
        sheet("vfx_moves_pass6", "Pass 6: moves with their own effect (Zanjutsu, Kido Shakkaho, Hyorinmaru, Shirayuki, "
                                 "Senbonzakura), set up as Combat plays them.", MOVES)
    if not which or "swords" in which:
        sheet("vfx_swords_pass6", "Pass 6: Zabimaru, Ryujin Jakka, Shinso, Suzumebachi, the Quincy arrow strike.", SWORDS)
    if not which or "impacts" in which:
        sheet("vfx_impacts_pass6", "Pass 6: the big impacts with the punch (hard shock ring, shards in the material, "
                                   "lingering mark).", IMPACTS)


if __name__ == "__main__":
    main(set(sys.argv[1:]))
