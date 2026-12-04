"""The fourteen armour sets as 3D part models (shared garment pieces live in armor_designs.py).

Each builder returns a list of ArmorModel; each model carries the ArmorParts.java row it needs
(item, sway, gain, cape) via .row(...), which generate_armor.py checks against the Java table.
Bone coordinates: x = wearer's left, y = down, z = back (see armorkit.py).
"""
import math

import numpy as np

from armor_designs import (ArmorModel, ring, line, bpat, cloth, hard, side_sign, hfold, hakama_leg, hakama_panel,
                           waist_band, bow, kosode_sleeve, tamoto, crossed_collar, sandal, BLACK, WHITE, STRAW,
                           QBLUE, ABLUE, VIOL, GOLD, BONE, MASKB, LACQ, NINJA, YELLOW, SKY, CLOUD, VOIDC, CRIMSON,
                           JADE, FUR, RED)
from heldkit import ramp


# ----------------------------------------------------------------------------- generic garments
def kosode_parts(item, prefix, body, lining, collar, band=None, band_rows=1.2, tamoto_mat=None, **sleeve_kw):
    """Kimono top: wide sleeves (on the arms), hanging tamoto bags (sway with the arm), crossed collar."""
    out = []
    for side in "rl":
        out.append(kosode_sleeve(prefix + "_sleeve_" + side, side, body, lining=lining, band=band,
                                 band_rows=band_rows, **sleeve_kw).row(item))
        out.append(tamoto(prefix + "_tamoto_" + side, side, tamoto_mat or body).row(item, "SLEEVE", 0.6))
    col = ArmorModel(prefix + "_collar", "BODY", (0, 0, 0)).row(item)
    crossed_collar(col, *collar)
    out.append(col)
    return out


def hakama_parts(item, prefix, mat, pleat_mat, waist, trim=None, trim_rows=1.0, front_n=6, back_n=4, **leg_kw):
    """Divided hakama: a flaring leg on each leg bone, hip panels in front and behind that swing clear of the
    striding legs, and the waist (bands, knot, board) drawn by waist(m)."""
    out = []
    for side in "rl":
        out.append(hakama_leg(prefix + "_hakama_" + side, side, mat, pleat_mat=pleat_mat, trim=trim,
                              trim_rows=trim_rows, **leg_kw).row(item))
    out.append(hakama_panel(prefix + "_hakama_front", True, mat, pleat_mat=pleat_mat, n=front_n)
               .row(item, "FRONT", 1.0))
    out.append(hakama_panel(prefix + "_hakama_back", False, mat, y0=10.0, n=back_n, pleat_mat=pleat_mat)
               .row(item, "BACK", 1.0))
    w = ArmorModel(prefix + "_waist", "BODY", (0, 0, 0)).row(item)
    waist(w)
    out.append(w)
    return out


def hood(m, mat, crown_y=-10.3, hx=6.0, hz=6.2, cz=0.4, bottom=1.2, front_open=52.0, n=16, tip=None):
    """A hood with volume round the head (outside the helmet shell): a domed (or pointed) crown and walls
    that fall to the shoulders, open at the face."""
    mid = ring(-7.0, hx, hz, 0, 360, n, cz=cz, p=3.0)
    low = ring(bottom, hx + 0.2, hz + 0.3, 0, 360, n, cz=cz + 0.3, p=3.0)
    if tip is None:
        top = ring(crown_y, hx * 0.62, hz * 0.66, 0, 360, n, cz=cz + 0.5, p=3.0)
        m.loft(top, mid, 0.45, mat, centre=np.array([0, -6, cz]))
        m.bb((-hx * 0.66, crown_y - 0.45, cz + 0.5 - hz * 0.7), (hx * 0.66, crown_y + 0.05, cz + 0.5 + hz * 0.7), mat)
    else:
        ty, tz = tip
        top = ring(ty, 0.55, 0.55, 0, 360, n, cz=tz, p=2.0)
        m.loft(top, mid, 0.45, mat, centre=np.array([0, -6, cz]), overlap=0.35)
        m.bb((-0.6, ty - 0.7, tz - 0.6), (0.6, ty + 0.2, tz + 0.6), mat)
    skip = [k for k in range(n) if abs(360.0 * (k + 0.5) / n - 270.0) < front_open]
    m.loft(mid, low, 0.45, mat, centre=np.array([0, -3, cz]), skip=skip)
    return m


def rim_pattern(cz, front_open, width=14.0):
    """alt 1 along the hood's face opening and across the brow."""
    def fn(X, Y, Z, n):
        ang = (np.degrees(np.arctan2(Z - cz, X)) + 360.0) % 360.0
        d = np.abs(ang - 270.0)
        band = (d > front_open - 22) & (d < front_open + width - 22) & (Y > -7.6)
        brow = (d < front_open + 6) & (Y > -8.4) & (Y < -6.4) & (Z < cz - 3)
        return None, (band | brow).astype(int)
    return fn


def mantle(m, mat, y0=-1.6, y1=5.0, top=(5.3, 3.6), bot=(8.6, 5.3), n=16, front_open=40.0, rag=None, cz=0.0):
    """A shoulder cape (shawl) falling over the upper arms, open at the front; rag(k) = extra length of point k."""
    t = ring(y0, top[0], top[1], 0, 360, n, cz=cz, p=2.6)
    b = ring(y1, bot[0], bot[1], 0, 360, n, cz=cz, p=2.6)
    if rag is not None:
        b = [p + np.array([0, rag(k), 0]) for k, p in enumerate(b)]
    skip = [k for k in range(n) if abs(360.0 * (k + 0.5) / n - 270.0) < front_open]
    m.loft(t, b, 0.5, mat, centre=np.array([0, y0, cz]), skip=skip)
    return m


def back_drape(m, mat, y0, y1, half=7.4, z=3.5, n=12, flare=1.15, zflare=1.6, rag=None, wrap=True):
    """A cape hanging behind the body from the shoulders; its edges wrap forward over the shoulders."""
    top, bot = [], []
    for i in range(n + 1):
        x = -half + 2 * half * i / n
        e = max(0.0, (abs(x) - 4.6) / (half - 4.6)) if wrap else 0.0
        top.append(np.array([x, y0 - e * 1.0, z - e * (z - 0.6)]))
        yb = y1 + (rag(i) if rag else 0.0)
        bot.append(np.array([x * flare, yb, z + zflare - e * (z - 0.6) * 0.6]))
    m.loft(top, bot, 0.45, mat, outward=lambda k, a: (0, -0.2, 1))
    return m


def remat(m, mat):
    for el in m.els:
        el.mat = mat
    return m


def disc(m, c, r, z0, z1, mat, steps=4):
    """A stepped round plate in the XY plane (a crest) between depths z0..z1."""
    for i in range(steps):
        az = r * (i + 1) / steps
        ax = r * math.sqrt(max(0.0, 1 - ((i + 0.5) / steps) ** 2))
        m.bb((c[0] - ax, c[1] - az, z0), (c[0] + ax, c[1] + az, z1), mat)
        m.bb((c[0] - az, c[1] - ax, z0), (c[0] + az, c[1] + ax, z1), mat)


def arm_tube(m, side, y0, y1, r0, r1, mat, t=0.4, n=12):
    cx = -1.0 if side == "r" else 1.0
    m.loft(ring(y0, r0, r0, 0, 360, n, cx=cx, p=3.4), ring(y1, r1, r1, 0, 360, n, cx=cx, p=3.4), t, mat,
           centre=np.array([cx, 0, 0]))


def arm_bone(side):
    return "RIGHT_ARM" if side == "r" else "LEFT_ARM"


def leg_bone(side):
    return "RIGHT_LEG" if side == "r" else "LEFT_LEG"


# ----------------------------------------------------------------------------- shihakusho
def shihakusho_parts():
    blk = cloth("black", BLACK, 2.6)
    blk_p = cloth("black_p", BLACK, 2.1)
    wht = cloth("white", WHITE, 1.3)
    out = kosode_parts("shihakusho_kosode", "shihakusho", blk, cloth("lin", BLACK, 3.6), (blk_p, wht))

    def waist(w):
        waist_band(w, wht, 9.3, 10.6)                       # white obi
        waist_band(w, blk_p, 10.6, 11.5, hx=5.35, hz=3.35)  # black himo over it
        w.strip((0, 7.4, 3.65), (0, 11.2, 3.65), 4.4, 0.6, blk_p, out=(0, 0, 1))   # koshiita board
        w.strip((0, 7.2, 3.7), (0, 7.9, 3.7), 3.4, 0.7, blk, out=(0, 0, 1))
        bow(w, (0.9, 10.6, -3.75), blk_p, size=0.8, tails=3.2)
    out += hakama_parts("shihakusho_hakama", "shihakusho", blk, blk_p, waist)
    for side in "rl":
        out.append(sandal("shihakusho_waraji_" + side, side, hard("straw", STRAW, 2.0, streak=0.6),
                          cloth("strap", WHITE, 1.6)).row("shihakusho_waraji"))
    return out


# ----------------------------------------------------------------------------- captain's haori
def hishigata(y0, y1, period=2.0):
    """Black lozenges touching point to point on white, between rows y0 and y1 (bone y)."""
    mid = (y0 + y1) / 2
    half = (y1 - y0) / 2

    def fn(X, Y, Z, n):
        h = np.where(np.abs(n[0]) > 0.6, Z, X)
        f = np.abs(((h / period) % 1.0) - 0.5) * 2 * half
        inside = (Y >= y0) & (Y <= y1) & (f + np.abs(Y - mid) <= half + 0.05)
        return None, inside.astype(int)
    return fn


def haori_parts():
    item = "captains_haori"
    out = []
    W = cloth("haori", WHITE, 1.4)
    Wd = cloth("haori_d", WHITE, 2.0)
    body = ArmorModel("captains_haori_body", "BODY", (0, 0, 0)).row(item)

    def crest(X, Y, Z, n):
        on_back = (n[2] > 0.6) & (Z > 4.0)
        r = np.abs(X) + np.abs(Y - 4.6) * 0.9
        ring_ = (r > 2.3) & (r < 3.1)
        mark = (np.abs(X) < 0.35) & (np.abs(Y - 4.6) < 1.3) | (np.abs(Y - 4.3) < 0.3) & (np.abs(X) < 1.0)
        return hfold(X, Y, Z, n), (on_back & (ring_ | mark)).astype(int)
    Wc = W.variant("haori_c", pattern=bpat(body, crest), alts=[BLACK])
    body.bb((-5.85, -1.35, 3.85), (5.85, 13.0, 4.3), Wc)
    for sx in (-1, 1):
        body.bb((min(sx * 5.8, sx * 6.25), -1.35, -4.3), (max(sx * 5.8, sx * 6.25), 13.0, 4.3), W)
        body.bb((min(sx * 1.3, sx * 5.85), -1.35, -4.3), (max(sx * 1.3, sx * 5.85), 13.0, -3.85), W)
        body.strip((sx * 1.75, -1.6, -4.3), (sx * 1.35, 12.9, -4.3), 1.05, 0.35, Wd, out=(0, 0, -1))
        body.bb((min(sx * 2.0, sx * 6.25), -1.85, -4.3), (max(sx * 2.0, sx * 6.25), -1.35, 4.3), W)
    body.bb((-2.0, -1.85, 2.4), (2.0, -1.35, 4.3), W)
    out.append(body)

    def skirt_mat(m):
        def pat(X, Y, Z, n):
            dt, a = hishigata(18.6, 20.6)(X, Y, Z, n)
            return hfold(X, Y, Z, n, 2.4, 0.5), a
        return W.variant("haori_s", pattern=bpat(m, pat), alts=[BLACK])

    Z0, X0, Y0, Y1 = 3.85, 5.8, 12.4, 20.8
    for side in "rl":
        s = side_sign(side)
        m = ArmorModel("captains_haori_front_" + side, "BODY", (0, Y0, -Z0))
        m.row(item, "FRONT_RIGHT" if side == "r" else "FRONT_LEFT", 1.0)
        top = [np.array([s * 1.3, Y0, -Z0]), np.array([s * 3.5, Y0, -Z0]), np.array([s * X0, Y0, -Z0]),
               np.array([s * X0, Y0, -1.9]), np.array([s * X0, Y0, -0.9])]
        bot = [np.array([s * 1.1, Y1, -4.9]), np.array([s * 3.8, Y1, -4.95]), np.array([s * 6.6, Y1, -4.8]),
               np.array([s * 6.95, Y1, -2.4]), np.array([s * 6.95, Y1, -1.0])]
        m.loft(top, bot, 0.45, skirt_mat(m), centre=np.array([0, Y0, 0]), overlap=0.25)
        out.append(m)
    m = ArmorModel("captains_haori_back", "BODY", (0, Y0, Z0)).row(item, "BACK", 1.0)
    xs = [-X0, -3.8, -1.9, 0, 1.9, 3.8, X0]
    top = [np.array([-X0, Y0, -0.1]), np.array([-X0, Y0, 1.9])] + \
          [np.array([x, Y0, Z0]) for x in xs] + [np.array([X0, Y0, 1.9]), np.array([X0, Y0, -0.1])]
    bot = [np.array([-6.95, Y1, -0.1]), np.array([-6.95, Y1, 2.1])] + \
          [np.array([x * 1.15, Y1, 4.95]) for x in xs] + [np.array([6.95, Y1, 2.1]), np.array([6.95, Y1, -0.1])]
    m.loft(top, bot, 0.45, skirt_mat(m), centre=np.array([0, Y0, 0]), overlap=0.25)
    out.append(m)
    for side in "rl":
        sl = kosode_sleeve("captains_haori_sleeve_" + side, side, W, lining=cloth("lin", BLACK, 3.2),
                           y_top=-3.35, y_bot=8.0, top_h=3.45, bot_hx=3.9, bot_hz=4.6, cuff_drop=1.8)

        def pat(X, Y, Z, n):
            y0 = 5.6 + np.clip(Z, 0, None) / 4.6 * 1.8
            dt, a = hishigata(0, 2.0)(X, Y - y0, Z, n)
            return hfold(X, Y, Z, n, 2.2, 0.35), a
        mt = W.variant("haori_sl", pattern=bpat(sl, pat), alts=[BLACK])
        for el in sl.els:
            if el.mat is W:
                el.mat = mt
        out.append(sl.row(item))
    return out


# ----------------------------------------------------------------------------- academy uniform
def academy_parts():
    wht = cloth("white", WHITE, 1.4)
    blue = cloth("blue", ABLUE, 2.2)
    blue_p = cloth("blue_p", ABLUE, 1.7)
    out = kosode_parts("academy_kosode", "academy", wht, cloth("lin", ABLUE, 2.6), (blue_p, wht), band=ABLUE,
                       band_rows=1.0, bot_hx=3.5, bot_hz=3.9, cuff_drop=1.0)

    def waist(w):
        waist_band(w, cloth("navy", ABLUE, 3.4), 9.6, 11.5)
        bow(w, (-1.0, 10.5, -3.75), cloth("navy_b", ABLUE, 3.0), size=0.75, tails=2.8)
        w.strip((0, 7.8, 3.65), (0, 11.2, 3.65), 4.0, 0.55, blue_p, out=(0, 0, 1))
    out += hakama_parts("academy_hakama", "academy", blue, blue_p, waist, bot_out=4.1, bot_z=3.6)
    return out


# ----------------------------------------------------------------------------- kido corps
def kido_parts():
    blk = cloth("black", BLACK, 2.7)
    blk_p = cloth("black_p", BLACK, 2.2)
    wht = cloth("white", WHITE, 1.4)
    out = []
    h = ArmorModel("kido_hood", "HEAD", (0, 0, 0)).row("kido_hood")
    hood(h, blk, hx=6.0, hz=6.2, cz=0.6, bottom=1.4, front_open=50, tip=(-16.2, 3.4))

    def seal(X, Y, Z, n):
        r = np.hypot(X, Y + 1.4)
        fr = n[2] < -0.6
        circle = fr & (((r < 1.35) & (r > 0.55)) | (r < 0.35))
        stripe = fr & (np.abs(X) < 0.3) & (Y > 0.2)
        return None, np.where(circle, 1, np.where(stripe, 2, 0))
    face = blk_p.variant("seal", pattern=bpat(h, seal), alts=[RED, WHITE])
    h.bb((-4.9, -4.4, -6.5), (4.9, 2.6, -6.05), face)          # the cloth seal over the lower face
    h.bb((-5.6, -4.8, -6.5), (5.6, -4.3, -5.9), blk)           # its upper hem tucked into the hood
    out.append(h)
    out += kosode_parts("kido_robe", "kido", blk, cloth("lin", WHITE, 2.0), (blk_p, wht), band=WHITE,
                        band_rows=0.9)
    tails = ArmorModel("kido_sash_tails", "BODY", (0, 10.2, 3.4)).row("kido_robe", "CAPE", 0.45, 0.6)

    def stripe(X, Y, Z, n):
        return None, ((np.abs(np.abs(X) - 1.7) < 0.35) & (Y > 12)).astype(int)
    tm = cloth("tail", WHITE, 1.5).variant("tail_s", pattern=bpat(tails, stripe), alts=[VIOL])
    tails.bb((-2.2, 9.4, 3.3), (2.2, 11.0, 4.1), cloth("knot", VIOL, 2.4))
    for sx in (-1, 1):
        tails.strip((sx * 1.0, 10.2, 3.9), (sx * 2.3, 23.2, 4.9), 1.9, 0.35, tm, out=(0, 0, 1))
    out.append(tails)

    def waist(w):
        waist_band(w, cloth("viol", VIOL, 2.4), 9.3, 10.4)
        waist_band(w, wht, 10.4, 11.4, hx=5.35, hz=3.35)
        bow(w, (0.0, 10.4, -3.75), cloth("viol_b", VIOL, 2.0), size=0.9, tails=3.6)
    out += hakama_parts("kido_sash", "kido", blk, blk_p, waist, trim=WHITE, trim_rows=0.8)
    return out


# ----------------------------------------------------------------------------- arrancar uniform
def arrancar_parts():
    item = "arrancar_jacket"
    W = cloth("white", WHITE, 1.3)
    Wd = cloth("white_d", WHITE, 2.1)
    K = cloth("black", BLACK, 3.0)
    out = []
    c = ArmorModel("arrancar_collar", "BODY", (0, 0, 0)).row(item)
    lo = ring(-0.4, 4.75, 4.35, 0, 360, 16, cz=0.5, p=2.5)
    hi = ring(-3.4, 5.05, 4.7, 0, 360, 16, cz=0.6, p=2.5)
    skip = [k for k in range(16) if abs(360.0 * (k + 0.5) / 16 - 270.0) < 26]
    c.loft(lo, hi, 0.45, W, centre=np.array([0, -1, 0.5]), skip=skip)
    lo2 = [p * np.array([0.93, 1, 0.92]) for p in lo]
    hi2 = [p * np.array([0.93, 1, 0.92]) + np.array([0, 0.5, 0]) for p in hi]
    c.loft(lo2, hi2, 0.25, K, centre=np.array([0, -1, 0.5]), skip=skip)
    for sx in (-1, 1):   # lapel edges of the open front
        c.strip((sx * 1.4, -0.6, -3.35), (sx * 1.2, 11.8, -3.35), 0.9, 0.35, Wd, out=(0, 0, -1), off=-0.35)
    out.append(c)
    for side in "rl":
        m = ArmorModel("arrancar_sleeve_" + side, arm_bone(side), (0, 0, 0)).row(item)
        arm_tube(m, side, -2.9, 7.2, 3.2, 3.3, W)
        arm_tube(m, side, 7.0, 9.6, 3.35, 3.95, K)
        out.append(m)
    t = ArmorModel("arrancar_coat_tails", "BODY", (0, 12.2, 3.35)).row(item, "BACK", 0.95)

    def tail(X, Y, Z, n):
        return hfold(X, Y, Z, n, 2.6, 0.4), ((Y > 19.0) | (np.abs(X) < 0.75)).astype(int)
    tm = W.variant("tail", pattern=bpat(t, tail), alts=[BLACK])
    for sx in (-1, 1):
        top = line((sx * 0.3, 12.2, 3.35), (sx * 5.2, 12.2, 3.35), 3)
        bot = line((sx * 0.5, 20.0, 4.5), (sx * 6.2, 19.4, 4.3), 3)
        t.loft(top, bot, 0.45, tm, outward=lambda k, a: (0, 0, 1), overlap=0.1)
    out.append(t)
    for side in "rl":
        s = side_sign(side)
        f = ArmorModel("arrancar_front_" + side, "BODY", (0, 12.2, -3.35))
        f.row(item, "FRONT_RIGHT" if side == "r" else "FRONT_LEFT", 1.0)
        f.loft(line((s * 1.3, 12.2, -3.35), (s * 5.2, 12.2, -3.35), 2),
               line((s * 1.1, 15.4, -3.9), (s * 5.7, 15.4, -3.8), 2),
               0.45, W, outward=lambda k, a: (0, 0, -1), overlap=0.1)
        out.append(f)
    wh = cloth("white_h", WHITE, 1.5)
    wh_p = cloth("white_hp", WHITE, 1.0)

    def waist(w):
        waist_band(w, K, 9.4, 11.3)
        bow(w, (3.6, 10.4, -3.75), cloth("black_b", BLACK, 2.6), size=1.0, tails=4.8)
    out += hakama_parts("arrancar_hakama", "arrancar", wh, wh_p, waist, bot_out=4.9, bot_in=3.0, bot_z=4.4)
    return out


# ----------------------------------------------------------------------------- royal guard robes
def royal_parts():
    item = "royal_guard_robe"
    W = cloth("white", WHITE, 1.2)
    G = hard("gold", GOLD, 1.6, streak=0.2)

    def trimmed(m, base, y_hem, rows=0.8):
        def pat(X, Y, Z, n):
            return hfold(X, Y, Z, n, 2.4, 0.4), (Y > y_hem - rows).astype(int)
        return base.variant(base.name + "_tr", pattern=bpat(m, pat), alts=[GOLD])
    out = []
    sh = ArmorModel("royal_guard_mantle", "BODY", (0, 0, 0)).row(item)
    mantle(sh, trimmed(sh, W, 4.6), y0=-1.6, y1=4.6, top=(5.3, 3.6), bot=(8.8, 5.4), front_open=36)
    mantle(sh, trimmed(sh, cloth("w2", WHITE, 1.0), 2.4), y0=-2.1, y1=2.4, top=(5.65, 3.95), bot=(9.2, 5.95),
           front_open=40)
    # the great crest on the back: a stepped golden disc with a violet jewel and rays
    disc(sh, (0, 8.0), 3.8, 3.2, 3.8, G)
    disc(sh, (0, 8.0), 2.6, 3.8, 4.25, hard("gold2", GOLD, 2.4))
    disc(sh, (0, 8.0), 1.2, 4.25, 4.75, hard("jewel", VIOL, 1.2, hl=1.6), steps=2)
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        sh.rod((math.cos(a) * 3.4, 8.0 + math.sin(a) * 3.4, 3.5), (math.cos(a) * 5.0, 8.0 + math.sin(a) * 5.0, 3.5),
               0.6, G, tz=0.5, side=(0, 0, 1))
    out.append(sh)
    out += kosode_parts(item, "royal_guard", W, cloth("lin", VIOL, 2.4), (G, W), band=GOLD, band_rows=1.0,
                        bot_hx=4.5, bot_hz=5.3, cuff_drop=2.2, y_bot=9.0)
    V = cloth("viol", VIOL, 2.2)
    Vp = cloth("viol_p", VIOL, 1.7)

    def waist(w):
        waist_band(w, W, 9.2, 10.4)
        waist_band(w, G, 10.4, 11.4, hx=5.35, hz=3.35)
        bow(w, (0.0, 10.4, -3.75), G, size=0.9, tails=3.4)
        w.strip((0, 7.0, 3.65), (0, 11.2, 3.65), 4.8, 0.6, Vp, out=(0, 0, 1))
    out += hakama_parts("royal_guard_hakama", "royal_guard", V, Vp, waist, trim=GOLD, trim_rows=1.1,
                        bot_out=5.0, bot_in=3.0, bot_z=4.5)
    for side in "rl":
        out.append(sandal("royal_guard_zori_" + side, side, hard("lacq", LACQ, 2.0, hl=1.3), G,
                          t=1.3, y=11.1, toe=3.9).row("royal_guard_zori"))
    return out


# ----------------------------------------------------------------------------- quincy uniform
SILVER = ramp("ffffff", "e6ecf2", "c4ced8", "9ea8b6", "76808e", "525a66")


def quincy_parts():
    W = cloth("white", WHITE, 1.2)
    B = cloth("blue", QBLUE, 2.0)
    out = []
    h = ArmorModel("quincy_hood", "HEAD", (0, 0, 0)).row("quincy_mantle")
    hood(h, W.variant("hood", pattern=bpat(h, rim_pattern(0.5, 52)), alts=[QBLUE]), hx=6.0, hz=6.3, cz=0.5,
         bottom=1.2, front_open=52)
    out.append(h)
    c = ArmorModel("quincy_cape", "BODY", (0, 0, 0)).row("quincy_mantle")

    def cape_pat(X, Y, Z, n):
        hem = Y > 6.2
        back = (n[2] > 0.3) & (Z > 3.0)
        cross = back & (((np.abs(X) < 0.55) & (Y > -0.4) & (Y < 5.6)) | ((np.abs(Y - 1.6) < 0.5) & (np.abs(X) < 2.1)))
        return hfold(X, Y, Z, n, 2.4, 0.35), (hem | cross).astype(int)
    mantle(c, W.variant("cape", pattern=bpat(c, cape_pat), alts=[QBLUE]), y0=-1.7, y1=7.2, top=(5.35, 3.7),
           bot=(8.7, 5.6), front_open=30)
    out.append(c)
    t = ArmorModel("quincy_belt", "BODY", (0, 0, 0)).row("quincy_tunic")
    waist_band(t, B, 9.3, 10.7)
    t.bb((-1.3, 9.0, -3.95), (1.3, 11.0, -3.55), hard("silver", SILVER, 1.4))
    t.bb((-0.8, 9.5, -4.2), (0.8, 10.5, -3.9), B)
    out.append(t)

    def tunic(m, y1):
        def pat(X, Y, Z, n):
            return hfold(X, Y, Z, n, 2.4, 0.3), (Y > y1 - 0.9).astype(int)
        return W.variant("tunic", pattern=bpat(m, pat), alts=[QBLUE])
    for front, name, sway in ((True, "quincy_tunic_front", "FRONT"), (False, "quincy_tunic_back", "BACK")):
        p = hakama_panel(name, front, W, y0=11.0, y1=16.4, w_top=5.0, w_bot=5.9, z_top=3.25, z_bot=4.2, n=4, pleat=0.0)
        p.row("quincy_tunic", sway, 1.0)
        out.append(remat(p, tunic(p, 16.4)))
    for side in "rl":
        m = ArmorModel("quincy_cuff_" + side, arm_bone(side), (0, 0, 0)).row("quincy_tunic")
        arm_tube(m, side, -2.6, 1.2, 3.4, 3.25, W)
        arm_tube(m, side, 6.6, 9.4, 3.15, 3.9, B)
        out.append(m)
        g = ArmorModel("quincy_boot_cuff_" + side, leg_bone(side), (0, 0, 0)).row("quincy_trousers")

        def bc(X, Y, Z, n):
            return None, (Y < 7.9).astype(int)
        g.loft(ring(7.2, 2.75, 2.75, 0, 360, 12, p=3.4), ring(10.6, 3.5, 3.6, 0, 360, 12, p=3.4), 0.45,
               W.variant("bc", pattern=bpat(g, bc), alts=[QBLUE]), centre=np.array([0, 0, 0]))
        out.append(g)
    return out


# ----------------------------------------------------------------------------- hollow bone
def bone_parts():
    Bn = hard("bone", BONE, 1.7)
    Bd = hard("bone_d", BONE, 2.6)
    out = []
    h = ArmorModel("bone_helm", "HEAD", (0, 0, 0)).row("bone_helm")

    def face(X, Y, Z, n):
        fr = n[2] < -0.6
        eyes = fr & (np.abs(np.abs(X) - 2.0) < 1.1) & (np.abs(Y + 4.6) < 0.9)
        mouth = fr & (Y > -1.6) & (Y < -0.6) & (np.abs(X) < 3.0) & ((np.floor(X * 1.25) % 2) == 1)
        return None, (eyes | mouth).astype(int)
    mm = hard("mask", MASKB, 1.3).variant("mask_f", pattern=bpat(h, face), alts=[VOIDC])
    h.bb((-4.7, -9.0, -6.3), (4.7, -2.0, -5.6), mm)
    h.bb((-3.9, -2.0, -6.1), (3.9, 0.9, -5.6), mm)
    h.bb((-1.0, -9.6, -6.0), (1.0, -5.2, -5.4), Bn)           # brow ridge / nose crest
    for sx in (-1, 1):
        h.bb((min(sx * 5.6, sx * 6.2), -8.6, -5.9), (max(sx * 5.6, sx * 6.2), -1.0, 1.5), Bd)   # cheek plates
        h.horn(np.array([sx * 5.8, -7.8, -2.0]),
               [(sx * 0.7, -1, 0.1), (sx * 0.45, -1, -0.3), (sx * 0.15, -1, -0.7), (-sx * 0.1, -0.7, -1)],
               2.3, 1.7, 0.6, Bn, side=(0, 0, 1))
    for k in range(5):   # crest ridge front to back
        h.rod((0, -9.9 - (0.6 if k == 2 else 0), -4.0 + 2.0 * k), (0, -10.8 - 0.5 * (k % 2), -3.4 + 2.0 * k), 0.8, Bn)
    out.append(h)
    c = ArmorModel("bone_ribs", "BODY", (0, 0, 0)).row("bone_cuirass")
    c.bb((-0.75, 0.3, -4.4), (0.75, 9.4, -3.3), Bn)            # sternum
    for i, y in enumerate((1.6, 3.4, 5.2, 7.0)):
        for sx in (-1, 1):
            pts = [(sx * 0.6, y, -4.0), (sx * 3.0, y + 0.5, -4.25), (sx * 5.0, y + 1.1, -3.4), (sx * 5.7, y + 1.7, -1.2)]
            for a, b in zip(pts[:-1], pts[1:]):
                c.rod(a, b, 0.85 - 0.08 * i, Bn, tz=0.7, ext=0.3)
    for k in range(6):   # spine with spurs on the back
        y = 0.6 + 1.9 * k
        c.bb((-0.9, y, 3.2), (0.9, y + 1.3, 4.1), Bn)
        c.rod((0, y + 0.3, 4.0), (0, y - 0.7, 5.6 - 0.15 * k), 0.6, Bd)
    out.append(c)
    for side in "rl":
        s = side_sign(side)
        p = ArmorModel("bone_pauldron_" + side, arm_bone(side), (0, 0, 0)).row("bone_cuirass")
        cx = -1.0 if side == "r" else 1.0
        for j in range(3):
            a = np.array([cx - s * 2.2 + s * 0.7 * j, -3.7 + 1.5 * j, 0])
            b = np.array([cx + s * 3.6, -1.2 + 1.7 * j, 0])
            p.strip(a, b, 6.8 - 0.7 * j, 0.8, Bn if j % 2 == 0 else Bd, out=(s * 0.6, -1, 0), side=(0, 0, 1))
        p.horn(np.array([cx + s * 2.4, -3.4, 0]), [(s * 0.6, -1, 0), (s * 0.9, -0.6, 0.1)], 1.4, 1.0, 0.45, Bn)
        out.append(p)
        g = ArmorModel("bone_knee_" + side, leg_bone(side), (0, 0, 0)).row("bone_greaves")
        g.strip((0, 3.6, -2.75), (0, 7.6, -2.95), 4.6, 0.9, Bn, out=(0, 0, -1))
        g.rod((0, 4.0, -3.7), (0, 7.4, -3.9), 0.8, Bd)
        g.rod((0, 6.0, -3.6), (0, 5.4, -5.0), 0.7, Bn)
        g.strip((s * 2.65, 4.2, 0), (s * 2.8, 7.4, 0), 3.4, 0.6, Bd, out=(s, 0, 0))
        g.strip((0, 9.0, -2.7), (0, 11.4, -2.8), 3.6, 0.5, Bd, out=(0, 0, -1))
        out.append(g)
        # thigh guards: they hang from just below the hand, so the arm never sits inside them
        t = ArmorModel("bone_tasset_" + side, "BODY", (s * 4.6, 12.5, 0))
        t.row("bone_greaves", "SIDE_RIGHT" if side == "r" else "SIDE_LEFT", 1.0)
        t.strip((s * 4.6, 12.5, 0), (s * 5.3, 16.6, 0), 4.8, 0.8, Bn, out=(s, 0, 0))
        t.strip((s * 5.1, 14.6, 0), (s * 5.8, 18.2, 0), 4.0, 0.7, Bd, out=(s, 0, 0))
        out.append(t)
        f = ArmorModel("bone_sabaton_" + side, leg_bone(side), (0, 12, 0)).row("bone_sabatons")
        f.bb((-3.05, 9.4, -3.9), (3.05, 12.6, -1.4), Bn)
        f.bb((-3.05, 8.2, -3.2), (3.05, 9.4, 3.1), Bd)
        for x in (-1.8, 0.0, 1.8):
            f.horn((x, 11.9, -3.7), [(0, 0.1, -1), (0, 0.55, -1)], 1.3, 0.75, 0.35, Bn)
        f.horn((0, 11.0, 3.0), [(0, 0.3, 1)], 1.4, 0.7, 0.35, Bn)
        out.append(f)
    return out


# ----------------------------------------------------------------------------- onmitsukido
def onmitsu_parts():
    K = cloth("ninja", NINJA, 2.6)
    Kp = cloth("ninja_p", NINJA, 2.0)
    Y = cloth("sash", YELLOW, 1.8)
    out = []
    h = ArmorModel("onmitsu_hood", "HEAD", (0, 0, 0)).row("onmitsu_hood")
    hood(h, K, hx=5.85, hz=6.0, cz=0.3, bottom=0.6, front_open=50, crown_y=-9.9)
    h.bb((-5.6, -2.8, -6.1), (5.6, 1.0, -5.7), Kp)            # mask scarf over the lower face (eyes free)
    h.bb((-1.0, -5.4, 6.0), (1.0, -3.4, 7.2), Kp)             # knot at the back of the head
    for sx in (-1, 1):
        h.strip((sx * 0.5, -4.6, 6.7), (sx * 1.9, 3.2, 7.4), 1.1, 0.3, Kp, out=(0, 0, 1))
    out.append(h)
    sc = ArmorModel("onmitsu_scarf_tail", "BODY", (0, -0.5, 3.45)).row("onmitsu_hood", "CAPE", 0.5, 1.0)
    sc.strip((0.3, -0.5, 3.45), (1.3, 15.5, 3.75), 1.8, 0.35, Kp, out=(0, 0, 1))
    sc.strip((-0.7, -0.5, 3.6), (-0.9, 10.5, 4.15), 1.6, 0.35, K, out=(0, 0, 1))
    out.append(sc)
    g = ArmorModel("onmitsu_sash", "BODY", (0, 0, 0)).row("onmitsu_garb")
    waist_band(g, Y, 8.8, 11.0, hx=5.2, hz=3.2, t=0.5)
    bow(g, (0, 9.9, 3.85), cloth("sash_b", YELLOW, 1.4), size=1.35, tails=5.0, face=1.0)
    out.append(g)
    for side in "rl":
        s = side_sign(side)
        a = ArmorModel("onmitsu_guard_" + side, arm_bone(side), (0, 0, 0)).row("onmitsu_garb")
        arm_tube(a, side, 3.8, 9.2, 3.15, 3.35, Kp, t=0.45, n=10)
        for y in (4.6, 8.4):
            arm_tube(a, side, y, y + 0.6, 3.6, 3.6, Y, t=0.3, n=10)
        out.append(a)
        l = ArmorModel("onmitsu_wraps_" + side, leg_bone(side), (0, 0, 0)).row("onmitsu_leggings")
        for k, y in enumerate(np.arange(5.0, 11.0, 1.45)):
            r = 2.65 + 0.05 * k
            l.loft(ring(y, r, r, 0, 360, 8, p=3.6), ring(y + 0.9, r + 0.12, r + 0.12, 0, 360, 8, p=3.6), 0.3,
                   K if k % 2 else Kp, centre=np.array([0, 0, 0]), overlap=0.3)
        out.append(l)
        t = ArmorModel("onmitsu_tabi_" + side, leg_bone(side), (0, 12, 0)).row("onmitsu_tabi")
        inner = -s
        t.bb((-3.0, 9.4, -3.55), (3.0, 12.7, -1.2), K)
        t.bb((inner * 0.2 - 0.25, 9.7, -3.75), (inner * 0.2 + 0.25, 12.7, -3.5), cloth("gap", NINJA, 4.4))
        t.bb((-3.05, 8.0, -3.0), (3.05, 8.8, 3.05), hard("clasp", GOLD, 1.8))
        out.append(t)
    return out


# ----------------------------------------------------------------------------- adjuchas hide
def adjuchas_parts():
    Mk = hard("mask", MASKB, 1.2)
    F = cloth("fur", FUR, 2.4, streak=0.6, noise=0.2)
    Fd = cloth("fur_d", FUR, 3.4, streak=0.6, noise=0.2)
    Bn = hard("bone", BONE, 1.7)
    out = []
    h = ArmorModel("adjuchas_mask", "HEAD", (0, 0, 0)).row("adjuchas_mask")

    def face(X, Y, Z, n):
        fr = n[2] < -0.6
        eyes = fr & (np.abs(np.abs(X) - 2.1) < 1.1) & (np.abs(Y + 5.0) < 0.85)
        mark = fr & (np.abs(np.abs(X) - 2.1) < 0.35) & (Y > -4.2) & (Y < -2.2)
        teeth = fr & (Y > -0.6) & (Y < 0.6) & ((np.floor(X * 1.4) % 2) == 0) & (np.abs(X) < 3.0)
        return None, np.where(eyes | teeth, 1, np.where(mark, 2, 0))
    mm = Mk.variant("mask_f", pattern=bpat(h, face), alts=[VOIDC, RED])
    h.bb((-4.8, -9.2, -6.3), (4.8, -2.8, -5.6), mm)
    h.bb((-3.6, -2.8, -7.2), (3.6, 1.0, -5.6), mm)             # snout and jaw
    h.bb((-3.0, -3.6, -7.0), (3.0, -2.8, -6.2), Mk)
    for sx in (-1, 1):
        h.horn((sx * 4.4, -8.6, -4.0), [(sx * 0.4, -1, 0.1), (sx * 0.5, -0.8, 0.6), (sx * 0.3, -0.3, 1.0),
                                        (sx * 0.1, 0.25, 1.0), (0, 0.6, 0.8)], 2.5, 1.9, 0.6, Bn, side=(0, 0, 1))
    rag = [0.0, 1.6, 0.5, 2.2, 0.8, 1.9, 0.2, 1.4, 0.0]
    top = ring(-8.4, 5.9, 6.0, 0, 180, 8, p=3.0)
    bot = [p + np.array([0, 9.6 + rag[k], 0.7 if p[2] > 2 else 0]) for k, p in enumerate(top)]
    h.loft(top, bot, 0.5, F, centre=np.array([0, -8, 0]), pleat=0.35, pleat_mat=Fd)
    out.append(h)
    m = ArmorModel("adjuchas_fur_mantle", "BODY", (0, 0, 0)).row("adjuchas_mantle")
    ragv = [0.0, 1.3, 0.3, 1.8, 0.6, 1.1, 0.0, 1.6, 0.4, 1.9, 0.2, 1.2, 0.5, 1.7, 0.1, 1.0, 0.0]
    mantle(m, F, y0=-1.8, y1=4.8, top=(5.5, 3.8), bot=(9.0, 5.6), front_open=34, rag=lambda k: ragv[k])
    mantle(m, Fd, y0=-2.2, y1=1.6, top=(5.7, 4.1), bot=(8.0, 5.5), front_open=44,
           rag=lambda k: ragv[(k + 5) % 17] * 0.6)
    out.append(m)
    cp = ArmorModel("adjuchas_fur_cape", "BODY", (0, 1.0, 3.7)).row("adjuchas_mantle", "CAPE", 0.6, 0.8)
    rg = [0.0, 1.8, 0.6, 2.4, 0.2, 1.5, 0.9, 2.2, 0.3]
    back_drape(cp, F, 1.0, 14.0, half=5.4, z=3.7, n=8, wrap=False, rag=lambda i: rg[i])
    out.append(cp)
    for side in "rl":
        g = ArmorModel("adjuchas_leg_" + side, leg_bone(side), (0, 0, 0)).row("adjuchas_leggings")
        rr = [0.0, 1.4, 0.4, 1.9, 0.7, 1.2, 0.1, 1.7, 0.5, 1.5, 0.2, 1.0, 0.0]
        top = ring(-0.5, 2.75, 2.75, 0, 360, 12, p=3.4)
        bot = [p * np.array([1.25, 1, 1.25]) + np.array([0, 4.0 + rr[k], 0]) for k, p in enumerate(top)]
        g.loft(top, bot, 0.5, F, centre=np.array([0, 0, 0]), pleat=0.3, pleat_mat=Fd)
        g.strip((0, 5.0, -2.75), (0, 8.4, -2.95), 4.4, 0.9, Bn, out=(0, 0, -1))
        g.rod((0, 5.6, -3.7), (0, 4.2, -5.0), 0.8, Bn)
        out.append(g)
        c = ArmorModel("adjuchas_claws_" + side, leg_bone(side), (0, 12, 0)).row("adjuchas_claws")
        c.bb((-3.0, 9.6, -3.4), (3.0, 12.4, -1.0), F)
        for x in (-1.9, 0.0, 1.9):
            c.horn((x, 11.6, -3.2), [(0, -0.1, -1), (0, 0.4, -1), (0, 0.9, -0.6)], 1.3, 0.9, 0.35, Bn)
        c.horn((0, 11.3, 2.9), [(0, 0.2, 1), (0, 0.8, 0.6)], 1.2, 0.8, 0.35, Bn)
        out.append(c)
    return out


# ----------------------------------------------------------------------------- menos cloak
def menos_parts():
    item = "menos_cloak"
    C1 = cloth("cloak", BLACK, 3.0, streak=0.4)
    C2 = cloth("cloak_d", BLACK, 3.8, streak=0.4)
    Bn = hard("bone", BONE, 1.6)
    out = []
    rg = [0.0, -2.6, -0.4, -3.4, -1.0, -0.2, -2.8, -0.6, -3.6, -0.8, -1.9, -0.1, -2.4, 0.0]
    cp = ArmorModel("menos_cloak_back", "BODY", (0, -0.4, 3.5)).row(item, "CAPE", 0.55, 1.0)

    def folds(X, Y, Z, n):
        return hfold(X, Y, Z, n, 2.0, 0.6), None
    back_drape(cp, C1.variant("cl", pattern=bpat(cp, folds)), -0.4, 23.4, half=7.6, z=3.5, n=13,
               rag=lambda i: rg[i], flare=1.12, zflare=1.4)
    out.append(cp)
    sh = ArmorModel("menos_cloak_collar", "BODY", (0, 0, 0)).row(item)
    mantle(sh, C2, y0=-1.7, y1=3.4, top=(5.3, 3.6), bot=(8.7, 5.2), front_open=38)
    for k in range(11):
        a = math.radians(-20 + 22 * k)           # from the front-left round the back to the front-right
        d = np.array([math.cos(a), 0, math.sin(a)])
        base = np.array([d[0] * 5.4, -1.6, d[2] * 3.9 + 0.2])
        L = 1.8 if k % 2 else 2.6
        sh.horn(base, [d * 0.5 + np.array([0, -1, 0]), d * 0.9 + np.array([0, -0.7, 0])], L, 1.0, 0.4, Bn,
                side=(d[2], 0, -d[0]))
    out.append(sh)
    return out


# ----------------------------------------------------------------------------- tentoken
def tentoken_parts():
    item = "tentoken"
    S = cloth("sky", SKY, 2.4)
    Cl = hard("cloud", CLOUD, 1.2, hl=0.8, rim=0.4, streak=0.0, noise=0.05)
    out = []
    cp = ArmorModel("tentoken_cloak", "BODY", (0, -0.6, 3.5)).row(item, "CAPE", 0.5, 1.4)
    back_drape(cp, S, -0.6, 15.0, half=7.0, z=3.5, n=10, flare=1.25, zflare=2.4)
    for i in range(9):   # cloud puffs along the hem
        x = -7.6 + 1.9 * i
        y = 15.0 + (0.6 if i % 2 else 0.0)
        z = 5.9 - max(0.0, (abs(x / 1.25) - 4.6)) * 0.9
        r = 1.15 if i % 2 else 1.45
        cp.bb((x - r, y - r * 0.8, z - 0.5), (x + r, y + r * 0.8, z + 0.7), Cl)
        cp.bb((x - r * 0.6, y - r * 1.2, z - 0.3), (x + r * 0.6, y + r * 1.15, z + 0.9), Cl)
    out.append(cp)
    c = ArmorModel("tentoken_collar", "BODY", (0, 0, 0)).row(item)
    for k in range(10):
        a = math.radians(-30 + 24 * k)
        x, z = math.cos(a) * 5.4, math.sin(a) * 3.9 + 0.2
        r = 1.3 if k % 2 else 1.6
        c.bb((x - r, -2.6, z - r * 0.8), (x + r, -0.4, z + r * 0.8), Cl)
        c.bb((x - r * 0.7, -3.2, z - r * 0.5), (x + r * 0.7, -1.6, z + r * 0.5), Cl)
    out.append(c)
    return out


# ----------------------------------------------------------------------------- crown of hueco mundo
def crown_parts():
    Bn = hard("bone", BONE, 1.5)
    Bd = hard("bone_d", BONE, 2.5)
    h = ArmorModel("crown_of_hueco_mundo", "HEAD", (0, 0, 0)).row("crown_of_hueco_mundo")
    waist_band(h, Bd, -9.0, -7.2, hx=5.6, hz=5.6, t=0.55)
    waist_band(h, Bn, -9.4, -9.0, hx=5.7, hz=5.7, t=0.5)
    pts = [((0.0, -6.15), 6.6, CRIMSON), ((-4.0, -6.15), 4.4, JADE), ((4.0, -6.15), 4.4, JADE),
           ((-6.15, -1.0), 3.6, None), ((6.15, -1.0), 3.6, None)]
    for (x, z), H, jewel in pts:
        o = np.array([x, 0, z]) / max(1e-6, math.hypot(x, z))
        base = np.array([x, -9.2, z])
        w = 1.9
        side = (o[2], 0, -o[0])
        up = np.array([0, -1.0, 0])
        h.rod(base, base + up * H * 0.45 + o * 0.3, w, Bn, tz=0.8, side=side)
        h.rod(base + up * H * 0.42 + o * 0.3, base + up * H * 0.8 + o * 0.6, w * 0.62, Bn, tz=0.7, side=side)
        h.rod(base + up * H * 0.78 + o * 0.6, base + up * H + o * 0.9, w * 0.3, Bn, tz=0.5, side=side)
        if jewel is not None:
            c = base + np.array([0, 1.0, 0]) + o * 0.55
            h.bb(c - (0.6, 0.6, 0.35), c + (0.6, 0.6, 0.35), hard("jewel", jewel, 1.2, hl=1.6))
    return [h]


# ----------------------------------------------------------------------------- hierro
def hierro_parts():
    """Hierro: Arrancar plate forged from Hueco Mundo ore. Bone-white plates over the white uniform, black trim,
    gold rivets, a mask fragment on the helm (jaw on the right, a horn stub on the left) and a hollow hole on the
    breastplate."""
    Bn = hard("bone", BONE, 1.4)
    Bd = hard("bone_d", BONE, 2.3)
    K = hard("black", BLACK, 3.0, hl=0.6)
    Kc = cloth("black_c", BLACK, 2.8)
    W = cloth("white", WHITE, 1.3)
    out = []

    def rivets(pts, r=0.42):
        def fn(X, Y, Z, n):
            on = np.zeros(X.shape, bool)
            for px, py in pts:
                on |= (X - px) ** 2 + (Y - py) ** 2 < r * r
            return None, on.astype(int)
        return fn

    # ---- helm: bone cap, black brow band, mask fragment
    h = ArmorModel("hierro_helm", "HEAD", (0, 0, 0)).row("hierro_helm")
    waist_band(h, Bn, -9.0, -7.1, hx=5.6, hz=5.6, t=0.45)
    waist_band(h, K, -7.1, -6.2, hx=5.65, hz=5.65, t=0.45)
    h.bb((-5.6, -9.55, -5.6), (5.6, -9.0, 5.6), Bn)
    h.bb((-4.2, -10.0, -4.4), (4.2, -9.55, 4.6), Bd)
    for k in range(5):   # low crest ridge, front to back
        h.rod((0, -9.9, -4.6 + 2.2 * k), (0, -10.6 - 0.25 * (k % 2), -3.6 + 2.2 * k), 0.75, Bn)
    nk = Bn.variant("neck", pattern=bpat(h, lambda X, Y, Z, n: (None, (Y > -0.2).astype(int))), alts=[BLACK])
    h.bb((-4.8, -6.2, 5.6), (4.8, 0.6, 6.15), nk)                 # neck guard
    for sx in (-1, 1):
        h.bb((min(sx * 5.6, sx * 6.1), -6.2, 2.0), (max(sx * 5.6, sx * 6.1), -2.4, 6.15), Bd)   # ear guards

    def jaw(X, Y, Z, n):
        fr = n[2] < -0.6
        teeth = fr & (Y > -1.3) & (Y < -0.1) & ((np.floor(X * 1.4) % 2) == 0)
        return None, teeth.astype(int)
    jm = Bn.variant("jaw", pattern=bpat(h, jaw), alts=[VOIDC])
    h.bb((-5.6, -2.4, -6.3), (-0.5, 0.9, -5.6), jm)              # jaw fragment over the right half of the mouth
    h.bb((-6.2, -5.0, -5.95), (-5.6, 0.9, -0.8), Bd)              # along the right cheek to the ear
    h.rod((-5.9, -5.0, -5.95), (-5.9, -5.4, -1.2), 0.7, Bn)        # cheekbone ridge
    h.horn(np.array([4.0, -8.6, -5.4]), [(0.25, -1, -0.3), (0.45, -1, 0.2), (0.35, -0.7, 0.8)], 1.6, 1.3, 0.5,
           Bn, side=(0, 0, 1))
    out.append(h)

    # ---- cuirass: breastplate, back plate, abdominal lames, Arrancar stand collar
    item = "hierro_cuirass"
    c = ArmorModel("hierro_breastplate", "BODY", (0, 0, 0)).row(item)

    def chest(X, Y, Z, n):
        fr = n[2] < -0.6
        r = np.hypot(X - 1.2, Y - 2.4)
        hole = fr & (r < 0.95)
        rim = fr & (r >= 0.95) & (r < 1.4)
        riv = rivets([(-3.9, 0.5), (3.9, 0.5), (-3.9, 4.6), (3.9, 4.6)])(X, Y, Z, n)[1].astype(bool) & fr
        return None, np.where(hole, 1, np.where(rim | (Y > 5.0), 2, np.where(riv, 3, 0)))
    pm = Bn.variant("plate", pattern=bpat(c, chest), alts=[VOIDC, BLACK, GOLD])
    c.bb((-4.7, -0.7, -3.95), (4.7, 5.5, -3.35), pm)
    for sx in (-1, 1):   # side wraps of the breastplate
        c.bb((min(sx * 4.7, sx * 5.35), -0.7, -3.95), (max(sx * 4.7, sx * 5.35), 5.5, -0.6), Bd)
        c.bb((min(sx * 1.9, sx * 4.9), -1.5, -3.95), (max(sx * 1.9, sx * 4.9), -0.7, 3.95), Bn)   # shoulder straps
    for i, y in enumerate((5.9, 7.35, 8.8)):   # three lames, each a little narrower
        w = 4.5 - 0.25 * i
        lm = Bn.variant("lame%d" % i, pattern=bpat(c, lambda X, Y, Z, n, _y=y: (None, (Y > _y + 1.05).astype(int))),
                        alts=[BLACK])
        c.bb((-w, y, -3.85 + 0.05 * i), (w, y + 1.35, -3.35), lm)
    def back(X, Y, Z, n):
        return None, ((Y > 6.1) | ((np.abs(X) < 0.35) & (n[2] > 0.6))).astype(int)
    c.bb((-4.7, -0.7, 3.35), (4.7, 6.6, 3.95), Bn.variant("back", pattern=bpat(c, back), alts=[BLACK]))
    c.rod((0, 0.0, 4.05), (0, 5.8, 4.05), 0.8, Bd, tz=0.6)
    lo = ring(-0.4, 4.75, 4.35, 0, 360, 16, cz=0.5, p=2.5)
    hi = ring(-3.4, 5.05, 4.7, 0, 360, 16, cz=0.6, p=2.5)
    skip = [k for k in range(16) if abs(360.0 * (k + 0.5) / 16 - 270.0) < 26]
    c.loft(lo, hi, 0.45, W, centre=np.array([0, -1, 0.5]), skip=skip)
    lo2 = [p * np.array([0.93, 1, 0.92]) for p in lo]
    hi2 = [p * np.array([0.93, 1, 0.92]) + np.array([0, 0.5, 0]) for p in hi]
    c.loft(lo2, hi2, 0.25, Kc, centre=np.array([0, -1, 0.5]), skip=skip)
    out.append(c)
    for side in "rl":
        s = side_sign(side)
        cx = -1.0 if side == "r" else 1.0
        a = ArmorModel("hierro_arm_" + side, arm_bone(side), (0, 0, 0)).row(item)
        a0, a1 = (90.0, 270.0) if side == "r" else (-90.0, 90.0)
        for j in range(3):   # three overlapping shoulder lames, top one widest
            y0 = -3.4 + 1.55 * j
            r0 = 3.45 + 0.12 * j
            top = ring(y0, r0, r0, a0, a1, 8, cx=cx, p=3.0)
            bot = ring(y0 + 2.1, r0 + 0.45, r0 + 0.45, a0, a1, 8, cx=cx, p=3.0)
            if j == 2:
                def edge(X, Y, Z, n, _y=y0 + 2.1):
                    return None, (Y > _y - 0.55).astype(int)
                mt = Bn.variant("lame_e", pattern=bpat(a, edge), alts=[BLACK])
            else:
                mt = Bn if j == 0 else Bd
            a.loft(top, bot, 0.5, mt, centre=np.array([cx, y0, 0]))
        a.bb((cx - 3.0, -3.95, -3.45), (cx + 3.0, -3.35, 3.45), Bn)            # cap over the shoulder
        a.horn(np.array([cx + s * 3.0, -3.8, 0]), [(s * 0.6, -1, 0), (s * 1.0, -0.5, 0)], 0.8, 0.8, 0.4, Bd)
        arm_tube(a, side, 4.6, 7.6, 3.25, 3.4, Bn.variant("brace", pattern=bpat(a, rivets(
            [(cx + s * 3.3, 5.0), (cx + s * 3.3, 7.1)], r=0.5)), alts=[GOLD]), t=0.45)
        arm_tube(a, side, 7.4, 9.6, 3.45, 3.95, Kc)                            # black Arrancar cuff
        out.append(a)
    t = ArmorModel("hierro_coat_tails", "BODY", (0, 12.2, 3.45)).row(item, "BACK", 0.95)

    def tail(X, Y, Z, n):
        return hfold(X, Y, Z, n, 2.6, 0.4), ((Y > 18.9) | (np.abs(X) < 0.6)).astype(int)
    tm = W.variant("tail", pattern=bpat(t, tail), alts=[BLACK])
    for sx in (-1, 1):
        top = line((sx * 0.3, 12.2, 3.45), (sx * 5.0, 12.2, 3.45), 3)
        bot = line((sx * 0.5, 19.8, 4.6), (sx * 5.9, 19.2, 4.4), 3)
        t.loft(top, bot, 0.45, tm, outward=lambda k, a: (0, 0, 1), overlap=0.1)
    out.append(t)

    # ---- greaves: black sash with bone buckle, side tassets, leg plates
    item = "hierro_greaves"
    b = ArmorModel("hierro_belt", "BODY", (0, 0, 0)).row(item)
    waist_band(b, Kc, 9.4, 11.3)

    def buckle(X, Y, Z, n):
        r = np.hypot(X, Y - 10.35)
        return None, ((n[2] < -0.6) & (r < 0.55)).astype(int)
    b.bb((-1.5, 9.1, -4.1), (1.5, 11.6, -3.65), Bn.variant("buckle", pattern=bpat(b, buckle), alts=[VOIDC]))
    bow(b, (3.6, 10.4, -3.75), cloth("black_b", BLACK, 2.6), size=0.9, tails=4.4)
    out.append(b)
    for side in "rl":
        s = side_sign(side)
        # thigh guards: they hang from just below the hand, so the arm never sits inside them
        ts = ArmorModel("hierro_tasset_" + side, "BODY", (s * 4.6, 12.5, 0))
        ts.row(item, "SIDE_RIGHT" if side == "r" else "SIDE_LEFT", 1.0)
        ts.strip((s * 4.6, 12.5, 0), (s * 5.2, 16.0, 0), 4.6, 0.7, Bn, out=(s, 0, 0))

        def tedge(X, Y, Z, n):
            return None, (Y > 17.6).astype(int)
        ts.strip((s * 5.0, 14.7, 0), (s * 5.6, 18.3, 0), 4.0, 0.65, Bd.variant("tedge", pattern=bpat(ts, tedge),
                                                                             alts=[BLACK]), out=(s, 0, 0))
        out.append(ts)
        g = ArmorModel("hierro_greave_" + side, leg_bone(side), (0, 0, 0)).row(item)
        g.strip((0, 0.8, -2.7), (0, 4.0, -2.85), 4.6, 0.6, Bn, out=(0, 0, -1))           # thigh plate
        g.strip((s * 2.6, 1.0, 0), (s * 2.75, 4.4, 0), 3.8, 0.5, Bd, out=(s, 0, 0))     # outer thigh
        g.strip((0, 3.9, -2.95), (0, 6.6, -3.05), 4.9, 0.75, Bn, out=(0, 0, -1))         # knee cop
        g.rod((0, 4.4, -3.75), (0, 6.2, -3.95), 0.9, Bd)
        g.rod((0, 5.2, -3.8), (0, 4.6, -4.8), 0.7, Bn)                                    # knee spur
        sh = Bn.variant("shin", pattern=bpat(g, rivets([(-1.5, 7.4), (1.5, 7.4)], r=0.45)), alts=[GOLD])
        g.strip((0, 6.6, -3.05), (0, 10.0, -3.15), 4.4, 0.6, sh, out=(0, 0, -1))           # upper shin
        for y in (3.95, 6.55):   # black straps behind the plates
            g.loft(ring(y - 0.35, 2.6, 2.6, 0, 360, 10, p=3.6), ring(y + 0.35, 2.6, 2.6, 0, 360, 10, p=3.6), 0.3,
                   K, centre=np.array([0, 0, 0]), overlap=0.3)
        out.append(g)

    # ---- sabatons: plated boots, black soles and cuff trim
    for side in "rl":
        f = ArmorModel("hierro_sabaton_" + side, leg_bone(side), (0, 12, 0)).row("hierro_sabatons")

        def cuff(X, Y, Z, n):
            return None, (Y < 7.8).astype(int)
        f.loft(ring(7.1, 3.0, 3.0, 0, 360, 12, p=3.4), ring(9.9, 3.2, 3.25, 0, 360, 12, p=3.4), 0.45,
               Bn.variant("cuff", pattern=bpat(f, cuff), alts=[BLACK]), centre=np.array([0, 0, 0]))
        f.bb((-3.1, 9.9, -4.3), (3.1, 12.0, -1.0), Bn)                  # toe cap
        f.bb((-2.5, 9.5, -4.0), (2.5, 9.9, -1.3), Bd)
        f.rod((0, 9.6, -4.45), (0, 11.7, -4.55), 0.8, Bd)               # toe ridge
        f.bb((-3.15, 12.0, -4.5), (3.15, 12.6, 3.3), K)                 # sole
        f.bb((-3.1, 10.4, 2.4), (3.1, 12.0, 3.3), Bd)                   # heel plate
        out.append(f)
    return out


BUILDERS = {
    "shihakusho": shihakusho_parts,
    "captains_haori": haori_parts,
    "academy_uniform": academy_parts,
    "kido_corps": kido_parts,
    "arrancar_uniform": arrancar_parts,
    "royal_guard_robes": royal_parts,
    "quincy_uniform": quincy_parts,
    "hollow_bone": bone_parts,
    "onmitsukido": onmitsu_parts,
    "adjuchas_hide": adjuchas_parts,
    "menos_cloak": menos_parts,
    "tentoken": tentoken_parts,
    "crown_of_hueco_mundo": crown_parts,
    "hierro": hierro_parts,
}
