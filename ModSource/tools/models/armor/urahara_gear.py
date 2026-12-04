"""Kisuke Urahara's outfit as 3D armour parts: the striped bucket hat, the dark haori and the wooden geta.

Usage:  python ModSource/tools/models/armor/urahara_gear.py            build, validate, preview
        python ModSource/tools/models/armor/urahara_gear.py --rows     print the ArmorParts.java rows
SUPERSEDED for the hat, the haori and the geta: those are built in Blockbench now (blockbench/urahara_*.js,
listed in tools/handmade.txt), and geo_armor.py skips them. The designs below remain as the source of their rows
in ArmorParts.java and of the samue's layer. It used to write
        assets/bleachmod/models/item/armor/urahara_*.json, textures/item/armor/urahara_*.png
        tools/preview/urahara_3d.png   (the set on a player figure, same views as armor_3d.png)

A separate entry point on top of generate_armor.py: it adds the set to that script's tables for this run only,
then uses its validation, its check against client/armor/ArmorParts.java and its preview, so nothing here is
drawn or placed differently from the other sets. Run tools/textures/urahara_gear.py first (the preview shows
the painted layers under the parts). The samue trousers have no 3D part: they are the painted layer alone.
Bone coordinates: x = wearer's left, y = down, z = back (armorkit.py). Deterministic.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import generate_armor as ga  # noqa: E402
import armor_sets as ad  # noqa: E402
from armor_designs import (ArmorModel, ring, bpat, cloth, hard, side_sign, hfold, kosode_sleeve, BLACK,  # noqa: E402
                           WHITE)
from heldkit import ramp  # noqa: E402
import heldkit as hk  # noqa: E402

SET = "urahara"
PIECES = [("urahara_hat", "head"), ("urahara_haori", "chest"), ("urahara_samue", "legs"), ("urahara_geta", "feet")]
PREVIEW = os.path.join(hk.TOOLS, "preview", "urahara_3d.png")

# palettes (light -> dark), matched to tools/textures/urahara_gear.py
UBLK = ramp("636b67", "4e5652", "3d4440", "2f3532", "232826", "191d1b", "101312")     # haori: black, green cast
GRN = ramp("a2d6ae", "74b286", "4c8c60", "346c48", "244e32", "163220")                # hat stripe, jacket lining
WOOD = ramp("f6e2b4", "e0c48c", "c2a064", "9a7848", "705432", "4a3620")               # paulownia


# ----------------------------------------------------------------------------- the hat
def hat_part():
    """Bucket hat, built from square-cut blocks so every edge is crisp. A crown a little wider than the head
    with a narrower cap on top, and a brim in two steps that comes down to just above the eyes, its corners
    cut. Sixteen stripes, green and white, run from the middle of the top down the crown and out over the
    brim; the corners of the crown are stripe edges."""
    h = ArmorModel("urahara_hat", "HEAD", (0, 0, 0)).row("urahara_hat")
    n = 16

    def stripes(X, Y, Z, nn):
        ang = np.degrees(np.arctan2(Z, X)) + 360.0
        return None, np.floor(ang / (360.0 / n)).astype(int) % 2
    G = cloth("hat", GRN, 2.0, streak=0.0).variant("hat_s", pattern=bpat(h, stripes), alts=[WHITE])
    h.bb((-4.8, -10.3, -4.8), (4.8, -6.5, 4.8), G, name="crown")
    h.bb((-4.1, -10.85, -4.1), (4.1, -10.3, 4.1), G, name="cap")
    h.bb((-5.9, -7.0, -5.9), (5.9, -6.4, 5.9), G, name="brim_in")                # the upper step of the brim
    a, c, y0, y1 = 7.1, 5.6, -6.55, -5.95                                        # the lower step, corners cut
    h.bb((-c, y0, -a), (c, y1, a), G, name="brim")
    h.bb((-a, y0, -c), (-c, y1, c), G, name="brim_r")
    h.bb((c, y0, -c), (a, y1, c), G, name="brim_l")
    return h


# ----------------------------------------------------------------------------- the haori
def haori_parts():
    """Open dark haori: boards round the torso, skirts that swing clear of the legs, wide sleeves. White
    lozenges run along the hem of the skirts; the front stands open on the green jacket (painted layer)."""
    item = "urahara_haori"
    out = []
    K = cloth("uhaori", UBLK, 3.0)
    Kd = cloth("uhaori_d", UBLK, 2.0)
    body = ArmorModel("urahara_haori_body", "BODY", (0, 0, 0)).row(item)

    def folds(X, Y, Z, n):
        return hfold(X, Y, Z, n), None
    Kb = K.variant("uhaori_b", pattern=bpat(body, folds))
    body.bb((-5.85, -1.35, 3.85), (5.85, 13.0, 4.3), Kb)
    for sx in (-1, 1):
        body.bb((min(sx * 5.8, sx * 6.25), -1.35, -4.3), (max(sx * 5.8, sx * 6.25), 13.0, 4.3), K)
        body.bb((min(sx * 2.2, sx * 5.85), -1.35, -4.3), (max(sx * 2.2, sx * 5.85), 13.0, -3.85), K)
        body.strip((sx * 2.75, -1.6, -4.3), (sx * 2.3, 12.9, -4.3), 1.05, 0.35, Kd, out=(0, 0, -1))
        body.bb((min(sx * 2.4, sx * 6.25), -1.85, -4.3), (max(sx * 2.4, sx * 6.25), -1.35, 4.3), K)
    body.bb((-2.4, -1.85, 2.4), (2.4, -1.35, 4.3), K)
    out.append(body)

    def skirt_mat(m):
        def pat(X, Y, Z, n):
            dt, a = ad.hishigata(17.5, 20.3, period=2.8)(X, Y, Z, n)
            return hfold(X, Y, Z, n, 2.4, 0.5), a
        return K.variant("uhaori_s", pattern=bpat(m, pat), alts=[WHITE])

    Z0, X0, Y0, Y1 = 3.85, 5.8, 12.4, 20.8
    for side in "rl":
        s = side_sign(side)
        m = ArmorModel("urahara_haori_front_" + side, "BODY", (0, Y0, -Z0))
        m.row(item, "FRONT_RIGHT" if side == "r" else "FRONT_LEFT", 1.0)
        top = [np.array([s * 2.2, Y0, -Z0]), np.array([s * 4.0, Y0, -Z0]), np.array([s * X0, Y0, -Z0]),
               np.array([s * X0, Y0, -1.9]), np.array([s * X0, Y0, -0.9])]
        bot = [np.array([s * 2.1, Y1, -4.9]), np.array([s * 4.3, Y1, -4.95]), np.array([s * 6.6, Y1, -4.8]),
               np.array([s * 6.95, Y1, -2.4]), np.array([s * 6.95, Y1, -1.0])]
        m.loft(top, bot, 0.45, skirt_mat(m), centre=np.array([0, Y0, 0]), overlap=0.25)
        out.append(m)
    m = ArmorModel("urahara_haori_back", "BODY", (0, Y0, Z0)).row(item, "BACK", 1.0)
    xs = [-X0, -3.8, -1.9, 0, 1.9, 3.8, X0]
    top = [np.array([-X0, Y0, -0.1]), np.array([-X0, Y0, 1.9])] + \
          [np.array([x, Y0, Z0]) for x in xs] + [np.array([X0, Y0, 1.9]), np.array([X0, Y0, -0.1])]
    bot = [np.array([-6.95, Y1, -0.1]), np.array([-6.95, Y1, 2.1])] + \
          [np.array([x * 1.15, Y1, 4.95]) for x in xs] + [np.array([6.95, Y1, 2.1]), np.array([6.95, Y1, -0.1])]
    m.loft(top, bot, 0.45, skirt_mat(m), centre=np.array([0, Y0, 0]), overlap=0.25)
    out.append(m)
    for side in "rl":
        sl = kosode_sleeve("urahara_haori_sleeve_" + side, side, K, lining=cloth("lin", GRN, 3.4),
                           y_top=-3.35, y_bot=8.0, top_h=3.45, bot_hx=3.9, bot_hz=4.6, cuff_drop=1.8)

        def pat(X, Y, Z, n):
            return hfold(X, Y, Z, n, 2.2, 0.35), None
        mt = K.variant("uhaori_sl", pattern=bpat(sl, pat))
        for el in sl.els:
            if el.mat is K:
                el.mat = mt
        out.append(sl.row(item))
    return out


# ----------------------------------------------------------------------------- the geta
def geta_part(side):
    """One geta: a board that reaches past the toes, two teeth under it, a black thong from between the toes
    to either side of the foot. The board stops at the body's centre line so the pair never overlaps."""
    s = side_sign(side)
    m = ArmorModel("urahara_geta_" + side, "RIGHT_LEG" if side == "r" else "LEFT_LEG", (0, 12, 0)).row("urahara_geta")
    Wd = hard("wood", WOOD, 1.5, streak=0.5, noise=0.1)
    Wk = hard("wood_d", WOOD, 2.7, streak=0.5, noise=0.1)
    K = cloth("thong", BLACK, 3.0)
    x0, x1 = sorted((s * 3.15, -s * 1.85))
    m.bb((x0, 10.1, -4.0), (x1, 10.9, 3.2), Wd)
    t0, t1 = sorted((s * 3.05, -s * 1.8))
    m.bb((t0, 10.9, -3.0), (t1, 12.0, -1.5), Wk)
    m.bb((t0, 10.9, 1.5), (t1, 12.0, 3.0), Wk)
    tp = np.array([0.0, 10.15, -3.1])
    for sx in (-1, 1):
        m.rod(tp, (sx * 2.8, 8.8, -0.4), 0.55, K)
    m.bb((-0.35, 9.5, -3.4), (0.35, 10.15, -2.8), K)
    return m


def urahara_parts():
    return [hat_part()] + haori_parts() + [geta_part("r"), geta_part("l")]


def register():
    """Adds the set to generate_armor's tables (in memory, this run only)."""
    ad.BUILDERS[SET] = urahara_parts
    ga.SETS[SET] = (SET, PIECES)


def main(argv):
    register()
    if "--rows" in argv:
        print(ga.java_rows([SET]))
        return True
    rows, _ = ga.read_table()
    by_model = {r["model"]: r for r in rows}
    ok = True
    for m in urahara_parts():
        n, T = m.write()
        errs = ga.validate(m.id)
        r = by_model.get(m.id)
        if r is None:
            errs.append("no row in ArmorParts.java")
        elif r["bone"] != m.bone or np.abs(r["anchor"] - m.anchor).max() > 1e-3:
            errs.append("row says %s %s, design built for %s %s" % (r["bone"], r["anchor"], m.bone, m.anchor))
        elif (r["item"], r["sway"]) != (m.item, m.sway) or abs(r["gain"] - m.gain) > 1e-3 or abs(r["cape"] - m.cape) > 1e-3:
            print("     note: row tuned away from the design default (%s %s %g %g)" % (m.item, m.sway, m.gain, m.cape))
        print("%-34s %4d elements  %3dpx  %s" % (m.id, n, T, "OK" if not errs else "ERRORS"))
        for e in errs[:6]:
            print("    ", e)
        ok &= not errs
    print("preview:", ga.preview([SET], out=PREVIEW))
    return ok


if __name__ == "__main__":
    sys.exit(0 if main(sys.argv[1:]) else 1)
