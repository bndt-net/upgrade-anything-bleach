"""Skill icons for the Hollow (Arrancar) tab (Design/SkillTree.md, "Hollow (Arrancar)") and the Gran Rey Cero
projectile sprite.

    python ModSource/tools/textures/hollow_skill_icons.py

Writes
  textures/gui/skill/<node>.png           the Hollow tab's 16x16 node icons (ar_, hb_, ha_, hr_), same framing as
                                          skill_icons.py
  textures/gui/skill/seal_<section>.png   its four section seals (arrancar, beast, adjuchas, resurreccion)
  textures/item/gran_rey_cero.png         32x32 projectile: a black-red Cero with a pale rim
  tools/preview/hollow_skill_icons.png    all of them at 8x on the skill screen's node colour, true size below

skill_icons.py merges ICONS and SEALS from here, so running either script gives the same files.
Palette: bone white EDE6D6, Cero red E0162B / deep B0181E, black, the rolled-role accent FF2A2A; the section
nodes add their branch colour: Adjuchas hide brown B0703A, Resurreccion violet 8A3BE0.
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


# ---------------------------------------------------------------- the stage sections (SkillBranch colours)
# Hollow (beast) Cero red, Adjuchas hide brown, Arrancar bone white, Resurreccion violet
HIDE = C("b0703a")
HIDE_L = C("d89a5c")
HIDE_D = C("6a3e1a")
VIOLET = C("8a3be0")
VIOLET_L = C("c49af5")
VIOLET_D = C("4a1a80")


def _lunge(s):
    # Beast Lunge: three claw rakes torn forward out of a Sonido, speed lines behind, the gold minus
    for k in range(3):
        pts = line_pts(4 + 4 * k, 1 + k, 6 + 4 * k, 12)
        for i, (x, y) in enumerate(pts):
            s.put(x, y, BONE if i < 2 else CERO if i < len(pts) - 3 else CERO_D)
    for y, x1 in ((5, 2), (8, 1), (11, 2)):
        s.hline(0, x1, y, BONE_M)
    minus(s, 12, 14, GOLD)


def _hide(s):
    # Thick Hide: overlapping plates of scaled hide, each with a lit rim, and the green plus of more health
    area = ellipse_set(7.5, 7.5, 7, 7)
    for row in range(4, -1, -1):
        cy = 1 + row * 3
        for col in range(-1, 5):
            cx = col * 4 + (2 if row % 2 else 0) + 1
            for x, y in ellipse_set(cx, cy, 2.3, 2.3):
                if (x, y) not in area or y < cy - 1:
                    continue
                d = (x - cx) + (y - cy)
                s.put(x, y, HIDE_D if y >= cy + 2 or (x - cx) >= 2 else HIDE_L if d <= -1 else HIDE)
    plus(s, 13, 13, GREEN)


def _ravenous(s):
    # Ravenous: a pair of jaws flung wide, fangs top and bottom round a red maw
    s.rect(2, 4, 13, 11, CERO_DD)
    s.rect(4, 6, 11, 9, INK_M)
    s.hline(5, 10, 9, CERO_D)
    s.rect(1, 1, 14, 3, BONE)
    s.hline(1, 14, 1, WHITE)
    s.rect(1, 12, 14, 14, BONE_M)
    s.hline(1, 14, 14, BONE_D)
    for x, y in ((1, 1), (14, 1), (1, 14), (14, 14)):
        s.put(x, y, None)
    s.put(1, 4, BONE)
    s.put(14, 4, BONE)
    s.put(1, 11, BONE_M)
    s.put(14, 11, BONE_M)
    for x, ln in ((2, 4), (5, 2), (7, 2), (9, 2), (12, 4)):
        s.vline(x, 4, 3 + ln, BONE)
        if ln == 4:                                   # the two long fangs are two pixels wide
            s.vline(x + 1 if x < 12 else x - 1, 4, 3 + ln - 1, BONE_M)
    for x, ln in ((3, 3), (6, 2), (9, 2), (11, 3)):
        s.vline(x, 12 - ln, 11, BONE_M)
    s.put(8, 7, ACCENT)


def _pesquisa(s):
    # Pesquisa: sonar arcs rolling out from the Arrancar in the corner, two foes caught glowing red in them
    for r, col in ((4, BONE), (7.5, BONE_M), (11, BONE_D)):
        for a in range(-92, 3, 3):
            t = math.radians(a)
            s.put(round(2 + r * math.cos(t)), round(13 + r * math.sin(t)), col)
    s.fill(ellipse_set(2, 13, 1.2, 1.2), WHITE)
    for x, y in ((9, 5), (12, 10)):
        s.put(x, y, ACCENT)
        s.put(x + 1, y, CERO_D)
        s.put(x, y + 1, CERO_D)


def _unchained(s):
    # Unchained Form: a violet chain snapped apart, sparks at the break, and the gold minus of "drains less"
    def link(cx, cy, flat):
        rx, ry = (2.6, 1.6) if flat else (1.6, 2.6)
        for a in range(0, 360, 8):
            t = math.radians(a)
            s.put(round(cx + rx * math.cos(t)), round(cy + ry * math.sin(t)), VIOLET_L if a > 180 else VIOLET)
    link(3, 11, True)
    s.line(5, 10, 6, 9, VIOLET)
    link(7, 7, False)
    link(12, 3, True)
    s.line(10, 4, 9, 5, VIOLET)
    for x, y in ((9, 7), (10, 6), (11, 8)):
        s.put(x, y, ACCENT if (x + y) % 2 else HOT)
    minus(s, 12, 14, GOLD)


def _released_speed(s):
    # Released Speed: three violet chevrons driving forward, each brighter than the one behind, bone-tipped
    for i, col in enumerate((VIOLET_D, VIOLET, VIOLET_L)):
        x0 = 1 + i * 4
        for k in range(5):
            s.put(x0 + k, 3 + k, col)
            s.put(x0 + k + 1, 3 + k, col)
            s.put(x0 + k, 12 - k, col)
            s.put(x0 + k + 1, 12 - k, col)
        s.put(x0 + 5, 8, BONE)
        s.put(x0 + 6, 7, BONE)


def _roar(s):
    # Release Roar: a horned mask roaring with its jaw thrown open, violet sound waves rolling off it
    s.stamp(["D.......D",
             "WD.....DW",
             ".WWWWWWW.",
             "WWIIWIIWW",
             "WWWWWWWWW",
             "WMIIIIIMW",
             "WMIRRRIMW",
             ".MIIIIIM.",
             "..MMMMM.."], {"W": BONE, "M": BONE_M, "D": BONE_D, "I": INK, "R": CERO_D}, 0, 3)
    s.put(2, 6, ACCENT)
    s.put(6, 6, ACCENT)
    for r, col in ((3.5, VIOLET_L), (5.5, VIOLET), (7.5, VIOLET_D)):
        for a in range(-50, 51, 6):
            t = math.radians(a)
            s.put(round(7 + r * math.cos(t)), round(8 + r * math.sin(t)), col)


ICONS = {
    "hb_lunge": _lunge,
    "ha_hide": _hide,
    "ha_ravenous": _ravenous,
    "ar_pesquisa": _pesquisa,
    "hr_upkeep": _unchained,
    "hr_speed": _released_speed,
    "hr_roar": _roar,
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


def _seal_beast(s):
    # a whole beast mask snarling head-on: no horns, red-lit eye holes, fangs hanging over the jaw
    s.stamp(["...WWWWWWWWW...",
             "..WWWWWWWWWWW..",
             ".WWWWWWWWWWWWW.",
             ".WIIIWWWWWIIIW.",
             ".WWIIWWWWWIIWW.",
             "WWWWWWWDWWWWWWW",
             "MWWWWWDDDWWWWWM",
             "MMMMMMMMMMMMMMM",
             ".MW.W.W.W.W.WM.",
             ".M.W.......W.M.",
             "..MMMMMMMMMMM..",
             "...DDDDDDDDD..."],
            {"W": BONE, "M": BONE_M, "D": BONE_D, "I": INK}, 0, 2)
    s.put(3, 5, ACCENT)
    s.put(11, 5, ACCENT)
    s.line(3, 8, 5, 10, CERO)
    s.line(11, 8, 9, 10, CERO)
    s.hline(5, 9, 2, WHITE)


def _seal_adjuchas(s):
    # an animal skull in profile, long snout to the left, a hide-brown horn swept back over the crown
    s.stamp([".......WWWWW....",
             ".....WWWWWWWWD..",
             "...WWWWWWWWWWWD.",
             "..WWWIIWWWWWWWWD",
             ".WWWWIIWWWWWWWD.",
             "WWWWWWWWWWWWWD..",
             "MWMWMWWWWWWD....",
             ".M.M.M.MMMD.....",
             "M.M.M.MMD.......",
             "MMMMMMMD........",
             ".DDDDDD........."],
            {"W": BONE, "M": BONE_M, "D": BONE_D, "I": INK}, 0, 3)
    s.line(9, 3, 13, 0, HIDE)
    s.line(10, 4, 14, 1, HIDE_D)
    s.put(14, 0, HIDE_L)
    s.line(2, 7, 7, 4, HIDE)                  # a brown marking down the snout
    s.put(5, 6, CERO)


def _seal_resurreccion(s):
    # the released form: a horned bone helmet rising out of a violet flame
    s.fill(poly_set([(7.5, 0), (12, 5), (14, 10), (12, 15), (3, 15), (1, 10), (3, 5)]), VIOLET_D)
    s.fill(poly_set([(7.5, 3), (11, 7), (12, 11), (10, 14), (5, 14), (3, 11), (4, 7)]), VIOLET)
    s.fill(poly_set([(7.5, 7), (9.5, 10), (9, 13), (6, 13), (5.5, 10)]), VIOLET_L)
    helm = {(x, y) for x, y in ellipse_set(7.5, 9, 4.6, 3.6) if y <= 9}
    s.fill(helm, BONE)
    s.hline(3, 12, 9, BONE_M)
    s.hline(4, 6, 10, INK)
    s.hline(9, 11, 10, INK)
    for flip in (False, True):
        def X(x):
            return 15 - x if flip else x
        s.line(X(4), 7, X(1), 3, BONE)
        s.line(X(1), 3, X(1), 0, BONE_M)
        s.put(X(2), 6, BONE_M)
    s.hline(6, 9, 6, WHITE)


SEALS = {"seal_arrancar": _seal_arrancar, "seal_beast": _seal_beast, "seal_adjuchas": _seal_adjuchas,
         "seal_resurreccion": _seal_resurreccion}


# ---------------------------------------------------------------- Gran Rey Cero projectile (32x32)
def gran_rey_cero():
    """Refresh (STYLE.md): a black-red Cero orb with a bone-white rim, set on a four-pointed flare (long beams up,
    down and to the sides, short ones between) so it reads apart from the spiked red Cero and the crackling black
    Cero at a glance. All opaque: a soft dark-red ramp from the black core out, a crisp ink outline."""
    import refresh as RF
    s = Sprite(32)
    cx, cy, r = 15.5, 15.5, 8.0
    body = [C("050103"), C("12030a"), C("2a0610"), C("4a0a12"), C("8a0c18"), C("b0181e")]
    flare = RF.soft_ramp(C("e0162b"), 4, 0.40)
    for k in range(8):
        a = math.radians(k * 45)
        ln = 15.0 if k % 2 == 0 else 10.5
        tip = (cx + ln * math.cos(a), cy + ln * math.sin(a))
        side = [(cx + 4.0 * math.cos(a + d), cy + 4.0 * math.sin(a + d)) for d in (-0.5, 0.5)]
        lit = math.cos(a) + math.sin(a) < 0
        for (x, y) in poly_set([side[0], tip, side[1]]):
            s.put(x, y, flare[3] if lit else flare[1])
        for (x, y) in line_pts(int(round(cx)), int(round(cy)), int(round(tip[0] - 0.5 * math.cos(a))),
                               int(round(tip[1] - 0.5 * math.sin(a)))):
            if k % 2 == 0:
                s.put(x, y, C("ffd8d0"))                 # the hot spine of each long beam
    orb = ellipse_set(cx, cy, r, r)
    for (x, y) in orb:
        d = math.hypot(x - (cx + 1.0), y - (cy + 1.0)) / (r + 1.0)
        s.put(x, y, body[min(len(body) - 1, int(d * len(body)))])
    for (x, y) in orb:
        if math.hypot(x - cx, y - cy) > r - 1.0:
            s.put(x, y, C("ede6d6") if x + y < 32 else C("c8bca6"))   # the pale bone rim
    for a in (30, 150, 260):                             # black veins crackling out of the core
        for t in range(2, 6):
            s.put(int(round(cx + 1 + t * math.cos(math.radians(a + t * 6)))),
                  int(round(cy + 1 + t * math.sin(math.radians(a + t * 6)))), C("050103"))
    RF.finish_item(s, flare, outline_of=lambda c: C("2a0408"))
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
