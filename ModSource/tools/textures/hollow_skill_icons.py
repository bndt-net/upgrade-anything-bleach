"""Skill icons for the Hollow (Arrancar) tab (Design/SkillTree.md, "Hollow (Arrancar)") and the Gran Rey Cero
projectile sprite.

    python ModSource/tools/textures/hollow_skill_icons.py

Writes
  textures/gui/skill/ar_<node>.png        nine 16x16 node icons, same framing as skill_icons.py
  textures/gui/skill/seal_arrancar.png    the tab seal (16x16)
  textures/item/gran_rey_cero.png         32x32 projectile: a black-red Cero with a pale rim
  tools/preview/hollow_skill_icons.png    all eleven at 8x on the skill screen's node colour, true size below

skill_icons.py merges ICONS and SEALS from here, so running either script gives the same files.
Palette: bone white EDE6D6, Cero red E0162B / deep B0181E, black, the rolled-role accent FF2A2A.
Crisp pixels only: every shape is a flat fill from a 3-4 shade ramp, light from the top left.
"""
import math
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from pixlib import C, Sprite, ellipse_set, poly_set, line_pts, ITEM_DIR, PREVIEW_DIR, TEX  # noqa: E402

OUT = os.path.join(TEX, "gui", "skill")

BONE = C("ede6d6")
BONE_M = C("c9bfa8")
BONE_D = C("8e846f")
CERO = C("e0162b")
CERO_D = C("b0181e")
CERO_DD = C("5c0a10")
ACCENT = C("ff2a2a")
HOT = C("ff9a8a")
INK = C("0c080a")
INK_M = C("2a1418")
GOLD = C("e4b64c")
GOLD_D = C("9a6f1e")
GREEN = C("6cdb7a")
STEEL = C("c9d2de")
STEEL_D = C("7d8898")
WHITE = C("ffffff")


def finish(s):
    s.outline(None, keep=0.3)
    return s


def minus(s, x, y, col=GOLD):
    s.hline(x, x + 2, y, col)


def plus(s, x, y, col):
    s.hline(x - 1, x + 1, y, col)
    s.vline(x, y - 1, y + 1, col)


def cero_orb(s, cx, cy, r):
    """Black-cored Arrancar Cero: deep-red ring, red body, hot top-left glint."""
    s.fill(ellipse_set(cx, cy, r, r), CERO_D)
    s.fill(ellipse_set(cx - 0.4, cy - 0.4, r - 1, r - 1), CERO)
    s.fill(ellipse_set(cx + 0.3, cy + 0.3, max(0.8, r - 2.4), max(0.8, r - 2.4)), INK_M)
    s.put(round(cx - r + 1.6), round(cy - r + 1.6), HOT)


# ---------------------------------------------------------------- node icons
def _devour(s):
    # a Hollow skull side-on, jaws apart round a red soul; the red plus: a meal gives back more
    s.stamp(["................",
             "...WWWWWWW......",
             "..WWWWWWWWWW....",
             "..WIIWWWWWWWW...",
             "..WIIWWWWWWWWW..",
             "..WWWWWWWWWWWWM.",
             "..MMMMMMMMMMMMM.",
             "...W.W..W..W.W..",
             "...W....W....W..",
             "......rRr.......",
             "...M..RHRr..M...",
             "...M.M.rr.M.M...",
             "..DMMMMMMMMMMD..",
             "...DDDDDDDDDD..."],
            {"W": BONE, "M": BONE_M, "D": BONE_D, "I": INK, "R": ACCENT, "r": CERO_D, "H": HOT}, 0, 1)
    s.hline(4, 9, 2, WHITE)
    plus(s, 14, 1, ACCENT)


def _regen(s):
    # a snapped bone knitting back together, a green plus: healing while unhurt
    s.fill(ellipse_set(3, 12, 1.6, 1.6), BONE)
    s.fill(ellipse_set(4.5, 13.5, 1.4, 1.4), BONE)
    s.fill(ellipse_set(12, 3, 1.6, 1.6), BONE)
    s.fill(ellipse_set(13.5, 4.5, 1.4, 1.4), BONE)
    for x, y in line_pts(4, 11, 7, 8):
        s.put(x, y, BONE)
        s.put(x + 1, y + 1, BONE_M)
    for x, y in line_pts(9, 6, 11, 4):
        s.put(x, y, BONE)
        s.put(x + 1, y + 1, BONE_M)
    s.put(8, 7, CERO)                      # the red seam where it knits
    s.put(8, 8, CERO_D)
    s.put(9, 7, CERO_D)
    s.put(11, 2, WHITE)
    s.put(2, 11, WHITE)
    plus(s, 12, 12, GREEN)


def _cero(s):
    # the Cero beam itself, widening from a charged orb at the lower left
    s.fill(poly_set([(4, 9), (6, 11), (15, 4), (15, 0), (11, 0)]), CERO_D)
    s.fill(poly_set([(5, 9), (6, 10), (14, 3), (14, 1), (12, 1)]), CERO)
    s.line(6, 9, 13, 2, HOT)
    cero_orb(s, 4, 11, 3.4)


def _cero_cost(s):
    # the orb alone with the gold minus every "costs less" node carries
    cero_orb(s, 7, 7, 4.6)
    minus(s, 11, 13, GOLD)
    minus(s, 11, 14, GOLD_D)


def _gonzui(s):
    # soul suction: a black gullet ringed with fangs, three pale souls spiralling in
    s.fill(ellipse_set(7.5, 7.5, 4.2, 4.2), BONE)
    s.fill(ellipse_set(7.5, 7.5, 3.2, 3.2), INK)
    for a in range(0, 360, 60):
        r = math.radians(a + 30)
        s.put(round(7.5 + 2.6 * math.cos(r)), round(7.5 + 2.6 * math.sin(r)), BONE_M)
    s.put(7, 7, CERO)
    s.put(8, 8, CERO_D)
    for arm in range(3):
        for k in range(7):
            ang = math.radians(arm * 120 - 40 + k * 11)
            rr = 7.4 - k * 0.35
            col = ACCENT if k == 6 else (CERO if k >= 4 else BONE)
            s.put(round(7.5 + rr * math.cos(ang)), round(7.5 + rr * math.sin(ang)), col)


def _bala(s):
    # three hardened bullets of red Reiatsu, pointed noses, fired fast to the right
    for (x, y) in ((8, 2), (4, 7), (8, 12)):
        s.stamp(["DDDDC..",
                 "CCCCHHW",
                 "DDDDC.."], {"D": CERO_D, "C": CERO, "H": HOT, "W": WHITE}, x, y - 1)
        s.hline(x - 4, x - 2, y, ACCENT)
        s.put(x - 3, y - 1 if y != 7 else y + 1, CERO_D)


def _hierro(s):
    # iron skin: a plated bone-white forearm a blade has just snapped on
    s.rect(3, 2, 9, 14, BONE)
    s.vline(3, 2, 14, WHITE)
    s.vline(8, 2, 14, BONE_M)
    s.vline(9, 3, 14, BONE_D)
    for y in (5, 9, 12):
        s.hline(4, 9, y, BONE_D)
    s.put(4, 6, WHITE)
    s.put(4, 10, WHITE)
    # the snapped blade, hilt off to the lower right, its tip spinning away
    s.line(11, 8, 15, 12, STEEL)
    s.line(11, 9, 14, 12, STEEL_D)
    s.line(12, 2, 14, 4, STEEL)
    # spark at the contact
    s.put(10, 7, WHITE)
    s.put(11, 6, ACCENT)
    s.put(10, 5, ACCENT)
    s.put(12, 7, ACCENT)


def _descorrer(s):
    # the Garganta: a jagged black tear in the air, red-lipped, opening down its middle
    edge_l = [(7, 0), (6, 2), (7, 4), (5, 6), (6, 8), (4, 10), (6, 12), (5, 14), (7, 15)]
    edge_r = [(8, 0), (10, 2), (9, 4), (11, 6), (10, 8), (12, 10), (10, 12), (11, 14), (8, 15)]
    s.fill(poly_set(edge_l + edge_r[::-1]), INK)
    for pts, col in ((edge_l, CERO), (edge_r, CERO_D)):
        for i in range(len(pts) - 1):
            s.line(*pts[i], *pts[i + 1], col)
    # pale bone teeth on the lips so it reads on a dark panel
    for x, y in ((6, 2), (5, 6), (4, 10), (5, 14)):
        s.put(x - 1, y, BONE)
    for x, y in ((10, 2), (11, 6), (12, 10), (11, 14)):
        s.put(x + 1, y, BONE_M)
    s.vline(8, 5, 10, CERO_DD)


def _granrey(s):
    # the king's Cero: a black-red orb with a pale rim under a bone crown, and the blood it costs
    cx, cy, r = 7.5, 8.5, 4.6
    s.fill(ellipse_set(cx, cy, r, r), BONE)
    s.fill(ellipse_set(cx, cy, r - 1, r - 1), CERO_D)
    s.fill(ellipse_set(cx + 0.3, cy + 0.3, r - 2.2, r - 2.2), INK)
    s.put(5, 6, ACCENT)
    s.put(4, 7, ACCENT)
    # crown
    s.stamp(["1.1.1",
             "11111"], {"1": GOLD}, 5, 1)
    s.hline(5, 9, 3, GOLD_D)
    s.put(7, 1, WHITE)
    # blood drop
    s.stamp([".1.",
             "121",
             "111"], {"1": CERO_D, "2": ACCENT}, 12, 12)
    s.put(13, 11, CERO_D)


ICONS = {
    "ar_devour": _devour,
    "ar_regen": _regen,
    "ar_cero": _cero,
    "ar_cero_cost": _cero_cost,
    "ar_gonzui": _gonzui,
    "ar_bala": _bala,
    "ar_hierro": _hierro,
    "ar_descorrer": _descorrer,
    "ar_granrey": _granrey,
}


# ---------------------------------------------------------------- seal
def _seal_arrancar(s):
    # a broken mask remnant: the left half of a fanged mask, snapped down a jagged line, shards flying off
    s.stamp(["....WWWWW.......",
             "...WWWWWWD......",
             "..WWWWWWWWD.....",
             "..RWWWWWWD......",
             "..RIIIWWWWD.....",
             "..RWIIIIWD......",
             "..RWWWWWWWWD....",
             "..WWWWWWWD......",
             "..MMMMMMMMD.....",
             "..MIMIMIMD......",
             "..MMMMMMMMD.....",
             "...DDDDDD......."],
            {"W": BONE, "M": BONE_M, "D": BONE_D, "I": INK, "R": CERO}, 0, 2)
    s.hline(5, 8, 2, WHITE)
    s.put(13, 4, BONE)
    s.put(13, 7, BONE_M)
    s.put(14, 8, BONE_D)
    s.put(12, 11, BONE_M)


SEALS = {"seal_arrancar": _seal_arrancar}


# ---------------------------------------------------------------- Gran Rey Cero projectile (32x32)
def gran_rey_cero():
    """Same build as projectiles.cero (r 10.5 orb, rim spikes, 1-px edge, faint glow) but black-red inside and
    pale outside: black core, deep-red body, red rim, then a bone-white edge."""
    s = Sprite(32)
    cx, cy, r = 15.5, 15.5, 10.5
    cols = [C("050103"), C("0c0204"), C("1e0408"), C("4a0a12"), C("8a0c18"), C("b0181e"), C("e0162b")]
    for (x, y) in ellipse_set(cx, cy, r, r):
        d = math.hypot(x - (cx + 1.2), y - (cy + 1.2)) / (r + 1.2)
        s.put(x, y, cols[min(len(cols) - 1, int(d * len(cols)))])
    # jagged spikes, longer and heavier than the plain Cero's
    for i, a in enumerate(range(0, 360, 24)):
        rr = r + (3 if i % 2 == 0 else 1.5)
        for t in (r - 0.5, (r + rr) / 2, rr):
            x = int(round(cx + t * math.cos(math.radians(a + 6))))
            y = int(round(cy + t * math.sin(math.radians(a + 6))))
            s.put(x, y, C("e0162b") if t < rr else C("ff2a2a"))
    # a few black veins crackling out of the core
    for a in (30, 150, 260):
        for t in range(2, 8):
            x = int(round(cx + 1 + t * math.cos(math.radians(a + t * 6))))
            y = int(round(cy + 1 + t * math.sin(math.radians(a + t * 6))))
            s.put(x, y, C("050103"))
    s.put(10, 10, C("ffd8d0"))
    s.put(11, 9, C("ffd8d0"))
    s.outline(C("ede6d6"))          # the pale rim
    s.outline(C("ff2a2a", 110))     # faint red glow
    return s


# ---------------------------------------------------------------- preview
def preview(paths, out, scale=8):
    bg = (16, 18, 34, 255)        # node_small's fill on the skill screen
    ims = [Image.open(p).convert("RGBA") for p in paths]
    cell = 32 * scale + 16
    cols = 6
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * cell, rows * (cell + 44)), bg)
    for k, im in enumerate(ims):
        ox, oy = (k % cols) * cell + 8, (k // cols) * (cell + 44) + 8
        big = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        sheet.alpha_composite(big, (ox, oy))
        sheet.alpha_composite(im, (ox, oy + im.height * scale + 8))
        sheet.alpha_composite(im.resize((im.width * 2, im.height * 2), Image.NEAREST),
                              (ox + im.width + 8, oy + im.height * scale + 8))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sheet.save(out)


def main():
    written = []
    for name, fn in list(ICONS.items()) + list(SEALS.items()):
        s = Sprite(16)
        fn(s)
        p = os.path.join(OUT, name + ".png")
        finish(s).save(p)
        written.append(p)
    p = os.path.join(ITEM_DIR, "gran_rey_cero.png")
    gran_rey_cero().save(p)
    written.append(p)
    preview(written, os.path.join(PREVIEW_DIR, "hollow_skill_icons.png"))
    print("hollow skill icons: %d files" % len(written))


if __name__ == "__main__":
    main()
