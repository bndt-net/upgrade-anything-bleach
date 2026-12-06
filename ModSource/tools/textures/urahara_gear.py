"""Kisuke Urahara's outfit and fan: worn layers, inventory icons, item JSON and previews.

    python ModSource/tools/textures/urahara_gear.py

Pieces (equipment asset bleachmod:urahara, Combat lane items):
  urahara_hat    head   green-and-white striped bucket hat
  urahara_haori  chest  dark haori, white diamonds along the hem, open over the green samue jacket
  urahara_samue  legs   green samue trousers, cut off at the shin
  urahara_geta   feet   wooden geta on two teeth, black thong, bare feet
  urahara_fan    held   white folding fan
His cane is the sealed Benihime (weapons.py draws it), so there is no separate cane here.

Writes
  textures/entity/equipment/humanoid/urahara.png, humanoid_leggings/urahara.png   (64x32 worn layers)
  textures/item/urahara_*.png                                                      (32x32 icons)
  equipment/urahara.json, items/urahara_*.json, models/item/urahara_*.json
  tools/preview/urahara_layers.png, tools/preview/urahara_icons.png

The true 3D parts worn on a player (hat crown and brim, haori skirts and sleeves, geta boards) are built by
tools/models/armor/urahara_gear.py; the layers drawn here are what shows under them, and all that shows on an
armour stand or a mob. Not listed in build_all.py's MODULES. Deterministic.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from pixlib import *  # noqa: E402,F401,F403

import garments as g  # noqa: E402
from garments import (T, BODY, ARM, LEG, HEAD, FACE_LVL, WHITE, BLACK, paint, fstamp, fput, creases,  # noqa: E402
                      kosode_body, kosode_arm)

ASSETS = os.path.dirname(TEX)
PIECES = ["urahara_hat", "urahara_haori", "urahara_samue", "urahara_geta", "urahara_fan"]

# ----------------------------------------------------------------------------- palettes (0 light .. 5 deep)
GREEN = ramp("86b890", "5f976c", "447852", "315c3e", "22412c", "15291c")     # samue
GCOL = ramp("447852", "315c3e", "22412c", "15291c", "0e1c13", "0a140e")      # samue collar band
HATG = ramp("96cca2", "6aa87c", "48845a", "326642", "22482e", "142c1c")      # hat stripe
UBLK = ramp("626a66", "474f4b", "333a36", "252a27", "191d1b", "0e110f")      # haori: black with a green cast
WOOD = ramp("f6e2b4", "e0c48c", "c2a064", "9a7848", "705432", "4a3620")      # paulownia
PAPER = ramp("ffffff", "f6f3ea", "e6e1d4", "cfc9bc", "b0aa9e", "8a8478")
RIB = ramp("8a6a4a", "6a4e34", "4e3824", "36261a", "241810", "140c08")       # dark bamboo
SHADE = C("2a1e14")                                                          # under the geta board
OUT = C("08080c")


def _finish(s):
    """Refresh outline: each part's own ink (refresh.finish_item) instead of one near-black line."""
    import refresh as R
    R.finish_item(s, GREEN, GCOL, HATG, UBLK, WOOD, PAPER, RIB, WHITE, BLACK)
    return s


def diamond(gx, y, y0):
    """White lozenges three texels tall from row y0, one texel apart; a tone or None."""
    r = y - y0
    k = gx % 4
    if r == 1 and k in (0, 1, 2):
        return T(WHITE, 0.6 if k == 1 else 1.6)
    if r in (0, 2) and k == 1:
        return T(WHITE, 0.4 if r == 0 else 2.2)
    return None


# ============================================================================= worn layers
def set_urahara():
    main = Sprite(64, 32)
    legs = Sprite(64, 32)

    # ---- chest: the samue jacket (seen in the open front), the haori round it
    ko = kosode_body(GREEN, GCOL, GREEN, base=2.0, last=11)

    def body(f, x, y, fw, fh):
        if f == "bottom":
            return None
        if f == "front" and 2 <= x <= 5:
            return ko(f, x, y, fw, fh)
        if f == "top":
            if 2 <= x <= 5:
                return ko(f, x, y, fw, fh)
            return T(UBLK, 1.2)
        lvl = 2.2 + FACE_LVL[f] + 0.06 * y
        px = x + 0.5
        if f == "front":
            if x in (1, 6):
                lvl -= 1.0                            # lapel edge, lit
            else:
                lvl += 0.5
        elif f == "back":
            lvl = creases(px, [2.0, 6.0], lvl) if y >= 2 else lvl
            if y <= 1:
                lvl -= 0.5
        else:
            if y <= 2:
                lvl += 0.8
            lvl = creases(px, [1.5], lvl) if y >= 4 else lvl
        if 8 <= y <= 10:
            gx = {"right": 0, "front": 4, "left": 12, "back": 16}[f] + x
            d = diamond(gx, y, 8)
            if d is not None:
                return d
        if y == 11:
            lvl += 0.9
        return T(UBLK, lvl)
    paint(main, BODY, body)
    # below the chest the jacket is plain: the tie cord at the waist, then the wrap's edge down to the hem
    for y in range(7, 12):
        for x in range(2, 6):
            lvl = 2.0 + 0.06 * y + (-0.4 if x == 2 else 0.5 if x == 5 else 0.0)
            if y == 7:
                lvl += 1.3                            # under the cord
            elif x == 3:
                lvl += 0.9                            # the edge of the upper panel
            if y == 11:
                lvl += 0.9
            fput(main, BODY, "front", x, y, T(GREEN, lvl))
    fput(main, BODY, "front", 3, 7, T(GREEN, 0.4))    # the knot

    sl = kosode_arm(UBLK, GREEN, base=2.2)

    def arm(f, x, y, fw, fh):
        return sl(f, x, y, fw, fh)
    paint(main, ARM, arm)

    # ---- head: the hat's crown as a painted cap (the 3D hat covers it on a player)
    def crown(f, x, y, fw, fh):
        if f == "bottom" or (f != "top" and y > 1):
            return None
        if f == "top":
            stripe = (x // 1) % 2 == 0
            lvl = 1.4 + 0.12 * (x + y) - 0.8
        else:
            gx = {"right": 0, "front": 8, "left": 16, "back": 24}[f] + x
            stripe = gx % 2 == 0
            lvl = 1.6 + FACE_LVL[f] + (0.9 if y == 1 else 0)
        return T(HATG, lvl + 0.6) if stripe else T(WHITE, lvl - 0.2)
    paint(main, HEAD, crown)

    # ---- feet: bare feet in geta. The 3D part is the board and the teeth; this is the thong over the
    # instep and what lies in shadow under the board (rows 10-11 sit below the board).
    w0, w1, w2 = T(WOOD, 2.6), T(WOOD, 3.4), T(WOOD, 4.2)
    k = {"k": T(BLACK, 3), "j": T(BLACK, 4), "s": SHADE, "a": w0, "b": w1, "c": w2}
    fstamp(main, LEG, "front", [".kk.", "abbc", "abbc"], k, y0=9)
    fstamp(main, LEG, "right", ["...k", "bssa", "bssa"], k, y0=9)       # outer side: x3 = toes
    fstamp(main, LEG, "left", ["j...", "cssc", "cssc"], k, y0=9)   # inner side: x0 = toes
    fstamp(main, LEG, "back", ["....", "bccb", "bccb"], k, y0=9)
    fstamp(main, LEG, "bottom", ["bbbb", "ssss", "ssss", "cccc"], k)

    # ---- leggings layer: the trousers' waist on the body, the legs to the shin
    def waist(f, x, y, fw, fh):
        if f in ("top", "bottom") or y < 7:
            return None
        lvl = 2.2 + FACE_LVL[f] + 0.1 * (y - 7)
        if y == 7:
            return T(GREEN, 3.6 + FACE_LVL[f] * 0.5)          # drawstring channel
        if f == "front" and x in (3, 4) and y == 8:
            return T(PAPER, 2.0 if x == 3 else 3.0)          # the knot of the cord
        return T(GREEN, lvl)
    paint(legs, BODY, waist)

    def leg(f, x, y, fw, fh):
        if f == "bottom":
            return None
        if f == "top":
            return T(GREEN, 3.4)
        if y > 8:
            return None                                # bare shins
        px = x + 0.5
        lvl = 2.0 + FACE_LVL[f] + 0.05 * y
        if f == "front":
            lvl = creases(px, [1.6], lvl)
            if x == 3 and y > 1:
                lvl += 0.5
        elif f == "back":
            lvl = creases(px, [2.4], lvl)
        elif f == "right":
            lvl = creases(px, [2.0], lvl) if y >= 2 else lvl - 0.3
        else:
            lvl += 0.5
        if y == 4:
            lvl += 0.6                                # fold at the knee
        if y == 8:
            lvl += 1.4                                # hem in shadow
        elif y == 7:
            lvl -= 0.5
        return T(GREEN, lvl)
    paint(legs, LEG, leg)
    return main, legs


# ============================================================================= icons (32x32)
def hat_icon():
    """Bucket hat from the front and a little above: a flat top, a low crown, a wide drooping brim. Sixteen
    stripes run from the middle of the top down the crown and out over the brim, as on the worn model."""
    s = Sprite(32)
    cx = 15.5
    ty, trx, try_ = 8.5, 7.4, 2.5                       # top of the crown
    fy, crx, cry = 18.0, 9.0, 2.7                       # foot of the crown
    by, brx, bry = 19.5, 14.2, 6.0                      # brim

    def striped(phi):
        return int(math.floor(phi / (math.pi / 8) + 0.5)) % 2 == 0

    def tone(st, lvl):
        return T(HATG, lvl + 0.5) if st else T(WHITE, lvl - 0.4)

    for y in range(32):
        for x in range(32):
            px, py = x + 0.5, y + 0.5
            dx = px - cx
            c = None
            if (dx / brx) ** 2 + ((py - by) / bry) ** 2 <= 1.0:              # brim
                phi = math.atan2(dx / brx, (py - by) / bry)
                lvl = 1.7 + dx / brx * 1.0
                if py < fy:
                    lvl += 1.1                          # the far side, behind the crown
                if (dx / brx) ** 2 + ((py + 1 - by) / bry) ** 2 > 1.0:
                    lvl += 1.4                          # the lip turns down
                c = tone(striped(phi), lvl)
            t = (py - ty) / (fy - ty)
            if t >= 0.0 and abs(dx) <= crx:                                   # crown wall
                w = trx + (crx - trx) * min(1.0, t)
                foot = fy + cry * math.sqrt(max(0.0, 1 - (dx / crx) ** 2))
                if abs(dx) <= w and py <= foot:
                    phi = math.asin(max(-1.0, min(1.0, dx / w)))
                    lvl = 1.5 + dx / w * 1.5 + (1.0 if py > foot - 1.0 else 0.0)
                    c = tone(striped(phi), lvl)
                elif c is not None and py <= foot + 1.2 and abs(dx) <= crx + 1:
                    c = tone(striped(math.atan2(dx / brx, (py - by) / bry)), 3.4)   # the crown's shadow on the brim
            if (dx / trx) ** 2 + ((py - ty) / try_) ** 2 <= 1.0:              # top
                phi = math.atan2(dx / trx, (py - ty) / try_)
                c = tone(striped(phi), 0.8 + dx / trx * 0.8 + (py - ty) / try_ * 0.4)
            if c is not None:
                s.put(x, y, c)
    return _finish(s)


def haori_icon():
    """The dark haori open over the green jacket: the haori cut of the robe icons (long hanging sleeves), white
    lozenges along the hem of the sleeves and body panels, the jacket's green cuffs inside the sleeves."""
    import armor_sets as icons
    R = icons.R
    hr = R.soft_ramp(UBLK[2], 6, 0.42)
    gr = R.soft_ramp(GREEN[2], 6, 0.38)

    def hem(s, parts):
        for part_ in (parts["L"], parts["R"], parts["panels"]):
            bot = {}
            for (x, y) in part_:
                bot[x] = max(bot.get(x, 0), y)
            for x, yb in bot.items():
                k = x % 4
                if k == 1:
                    s.put(x, yb - 4, PAPER[0])
                    s.put(x, yb - 2, PAPER[3])
                if k in (0, 1, 2):
                    s.put(x, yb - 3, PAPER[0] if k == 1 else PAPER[2])

    def extra(s, parts):
        for part_ in (parts["L"], parts["R"]):
            xs = sorted({x for (x, _) in part_})
            for x in xs[2:-1]:
                if s.has(x, 21):
                    s.put(x, 21, gr[2] if x > 16 else gr[3])
    return icons.robe_icon(gr, under=(gr[5], gr[3]), lapel=(gr[4],), sash=(gr[2], gr[1]), vfill=C("14100e"),
                           cut="hanging", haori=hr, hem=hem, extra=extra)


def samue_icon():
    """Loose green trousers that stop at the shin, a pale cord at the waist."""
    s = Sprite(32)
    for y in range(5, 26):
        for x in range(7, 25):
            if y >= 12 and 15 <= x <= 16:
                continue
            leg_x = x - 7 if x < 16 else 24 - x           # 0 outer .. 8 inner
            if leg_x == 0 and y < 8:
                continue
            lvl = 2.0 + 0.03 * y
            if leg_x in (0, 1):
                lvl -= 0.8
            if leg_x == 4:
                lvl -= 0.6                             # soft fold down the leg
            if leg_x == 5:
                lvl += 0.7
            if leg_x >= 7:
                lvl += 0.8
            if y in (15, 16):
                lvl += 0.7 if y == 16 else -0.3
            if x >= 16:
                lvl += 0.5
            if y == 25:
                lvl += 1.5
            elif y == 24:
                lvl -= 0.6
            s.put(x, y, T(GREEN, lvl))
    for x in range(8, 24):
        s.put(x, 5, T(GREEN, 1.0))
        s.put(x, 6, T(GREEN, 3.8))
    s.stamp([".a.a.", "abbba", ".c.c.", ".c.d."], {"a": PAPER[0], "b": PAPER[2], "c": PAPER[3], "d": PAPER[5]}, 13, 5)
    return _finish(s)


def geta_icon():
    """A pair of geta from the side and above: board, two teeth, black thong."""
    s = Sprite(32)
    for ox, oy, d in ((12, 6, 0.8), (1, 18, 0.0)):
        top = set()
        for r, (a, b) in enumerate(((3, 17), (2, 16), (1, 15))):
            for x in range(a, b + 1):
                top.add((ox + x, oy + r))
        for (x, y) in top:
            lit = (x - 1, y) not in top or (x, y - 1) not in top
            lvl = 0.9 + d + (-0.7 if lit else 0) + (0.7 if (x + 2 * y) % 5 == 0 else 0)   # grain
            s.put(x, y, T(WOOD, lvl))
        for x in range(ox + 1, ox + 16):
            s.put(x, oy + 3, T(WOOD, 2.6 + d))
            s.put(x, oy + 4, T(WOOD, 3.8 + d))
        s.put(ox + 16, oy + 2, T(WOOD, 3.0 + d))
        s.put(ox + 17, oy + 1, T(WOOD, 3.0 + d))
        s.put(ox + 16, oy + 3, T(WOOD, 4.2 + d))
        for a in (3, 10):                                  # the two teeth
            for x in range(ox + a, ox + a + 3):
                for y in range(oy + 5, oy + 9):
                    s.put(x, y, T(WOOD, 2.4 + d + (x - ox - a) * 0.9 + (0.8 if y == oy + 5 else 0)))
        cord = T(BLACK, 3.2 + d)
        hi = T(BLACK, 1.2 + d)
        for (x, y) in line_pts(ox + 14, oy + 1, ox + 10, oy - 2) + line_pts(ox + 10, oy - 2, ox + 6, oy) \
                + line_pts(ox + 10, oy - 2, ox + 5, oy + 2):
            s.put(x, y, cord)
        s.put(ox + 10, oy - 2, hi)
        s.put(ox + 12, oy - 1, hi)
    return _finish(s)


def fan_icon():
    """An open folding fan held by its rivet: white pleated paper on dark bamboo ribs."""
    s = Sprite(32)
    px0, py0 = 5.5, 27.5
    a0, a1 = 3.0, 87.0
    n = 10
    for y in range(32):
        for x in range(32):
            dx, dy = x + 0.5 - px0, py0 - (y + 0.5)
            r = math.hypot(dx, dy)
            if r < 0.01:
                continue
            a = math.degrees(math.atan2(dy, dx))
            if a < a0 or a > a1 or r > 25.2:
                continue
            f = (a - a0) / (a1 - a0) * n
            seg = int(min(n - 1, f))
            frac = f - seg
            guard = seg in (0, n - 1) and (frac < 0.45 if seg == 0 else frac > 0.55)
            if r >= 11.0:
                lvl = 1.0 + (1.1 if seg % 2 else 0.0) + (0.9 if frac > 0.82 else 0) + (a1 - a) / (a1 - a0) * 0.8
                if r > 24.0:
                    lvl += 1.4                          # the paper's upper edge
                elif r < 12.2:
                    lvl += 1.0                          # lower edge, glued to the ribs
                c = T(PAPER, lvl)
                if guard and r < 24.4:
                    c = T(RIB, 1.4 if seg == n - 1 else 2.6)
            elif r >= 2.0:
                on_rib = abs(frac - 0.5) < (0.5 * 1.3 / max(1.0, r * math.radians((a1 - a0) / n)))
                if not (on_rib or guard):
                    continue
                c = T(RIB, 1.6 + (1.2 if seg % 2 else 0) + (0.8 if a < 30 else 0))
            else:
                c = T(RIB, 3.0)
            s.put(x, y, c)
    for (x, y) in ((5, 27), (6, 27), (5, 26), (6, 26)):
        s.put(x, y, T(RIB, 3.4))
    s.put(5, 26, C("d8c070"))                           # brass rivet
    s.put(6, 27, C("8a7430"))
    return _finish(s)


ICONS = {"urahara_hat": hat_icon, "urahara_haori": haori_icon, "urahara_samue": samue_icon,
         "urahara_geta": geta_icon, "urahara_fan": fan_icon}


# ============================================================================= JSON
def write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="\n") as f:
        f.write(json.dumps(obj, indent=2) + "\n")


def write_data():
    write_json(os.path.join(ASSETS, "equipment", "urahara.json"),
               {"layers": {"humanoid": [{"texture": "bleachmod:urahara"}],
                           "humanoid_leggings": [{"texture": "bleachmod:urahara"}]}})
    for name in PIECES:
        write_json(os.path.join(ASSETS, "items", name + ".json"),
                   {"model": {"type": "minecraft:model", "model": "bleachmod:item/" + name}})
        parent = "minecraft:item/handheld" if name == "urahara_fan" else "minecraft:item/generated"
        write_json(os.path.join(ASSETS, "models", "item", name + ".json"),
                   {"parent": parent, "textures": {"layer0": "bleachmod:item/" + name}})


def main():
    main_layer, legs_layer = set_urahara()
    main_layer.save(os.path.join(g.EQUIP, "humanoid", "urahara.png"))
    legs_layer.save(os.path.join(g.EQUIP, "humanoid_leggings", "urahara.png"))
    for name, fn in ICONS.items():
        fn().save(os.path.join(ITEM_DIR, name + ".png"))
    write_data()
    g.SETS["urahara"] = (set_urahara, ("head", "chest", "legs", "feet"))    # this run only, for the preview
    g.preview(os.path.join(PREVIEW_DIR, "urahara_layers.png"), ["urahara"])
    contact_sheet([os.path.join(ITEM_DIR, n + ".png") for n in PIECES], os.path.join(PREVIEW_DIR, "urahara_icons.png"),
                  scale=8, cols=5)
    print("urahara: 2 layers, %d icons, %d json" % (len(ICONS), 1 + 2 * len(PIECES)))


if __name__ == "__main__":
    main()
