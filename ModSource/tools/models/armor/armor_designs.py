"""Shared garment pieces for the 3D armour parts (the sets themselves are in armor_sets.py). Bone coordinates (see armorkit.py): x = wearer's left, y = down,
z = back; one unit = one player pixel; every builder returns an ArmorModel.

Where the painted equipment shell sits (stay OUTSIDE it, or the shell hides the part):
  chest layer   body x +-5, y -1..13, z +-3   arms (arm space) x -4..2 (right) / -2..4 (left), y -3..11, z +-3
  leggings      body x +-4.5, z +-2.5         legs (leg space) x +-2.4, y -0.4..12.4, z +-2.4
  boots         legs x +-2.9, y -0.9..12.9
  helmet        head x +-5, y -9..1, z +-5; hat layer +-5.5
Each part's (bone, anchor) must match its row in client/armor/ArmorParts.java (generate_armor.py checks).
"""
import math

import numpy as np

import armorkit as ak
from armorkit import ArmorModel, Mat, ramp, bf, BF, ring, line, bpat, vnorm

# ----------------------------------------------------------------------------- palettes (light -> dark)
BLACK = ramp("6c7088", "4c4f66", "36384e", "27283c", "1b1c2b", "11111c", "09090f")
WHITE = ramp("ffffff", "f4f2ec", "e2e1e6", "c8cad8", "a8adc4", "8389a6", "62677f")
STRAW = ramp("f4e0a0", "dcc07a", "bc9a54", "93723a", "6a4e26", "44301a")
QBLUE = ramp("bcdcff", "84b6f6", "4f88de", "3264b6", "214686", "142c58")
ABLUE = ramp("9ab2f0", "6f8cd8", "5170bc", "3a5698", "283e74", "1a2a50")
VIOL = ramp("c0a6ec", "9a7cd0", "7a5cb2", "5e4294", "442c70", "2c1a4a")
GOLD = ramp("fff8c8", "ffe27a", "f0bc40", "c88e22", "966214", "623e0a")
BONE = ramp("ffffff", "fbf6ea", "ece2cc", "d6c8a8", "b8a682", "927e5e", "6a5a40")
MASKB = ramp("ffffff", "f6f4ec", "e4e0d4", "c8c2b4", "a49c8c", "7a7266")
UNDER = ramp("7a6a66", "5c4e4c", "443838", "302828", "201a1c", "130f12")
LEATH = ramp("c49464", "9c7048", "7a5434", "5a3c24", "3e2816", "24160c")
HIDE = ramp("b8c0cc", "98a0b0", "7c8496", "60687c", "485064", "32384a", "20242f")
FUR = ramp("c8ccd4", "a4aab8", "848c9e", "687084", "50566a", "3a3e50", "262a38")
RED = ramp("ff9a80", "f0604a", "c83434", "962024", "641418", "3a0a0e")
CORD = ramp("eeeef6", "c8c8d6", "a0a0b4", "7a7a92", "585870", "3a3a50")
LACQ = ramp("7a4a48", "5a3234", "422226", "2e171c", "1e0e12", "10070a")
NINJA = ramp("6a7080", "4a5062", "343848", "262836", "1a1b26", "0f1016")
YELLOW = ramp("fff4b0", "fad458", "e0aa2c", "b47c18", "7a500e", "4a3006")
SKY = ramp("ffffff", "eef8ff", "cfeaff", "a8d6fa", "80bcf0", "5a9ade", "3e78bc")
CLOUD = ramp("ffffff", "fbfdff", "eef4fa", "dbe6f0", "c2d0de", "a2b2c4")
VOIDC = ramp("3a2a30", "241820", "160e14", "0c060a", "050204")
CRIMSON = ramp("ff9ab0", "ff5a80", "e02c5c", "b41a44", "861232", "5a0a20")
JADE = ramp("e8fff4", "a8f0d0", "5cd8a8", "2eae80", "1a8060", "0e5440")


def cloth(name, rp, tone=2.0, **kw):
    a = dict(noise=0.05, streak=0.12, hl=0.5, rim=0.5, light=1.0, ao=0.8)
    a.update(kw)
    return Mat(name, rp, tone=tone, **a)


def hard(name, rp, tone=1.6, **kw):
    a = dict(noise=0.2, streak=0.0, hl=1.0, rim=0.8, light=0.9, ao=1.0)
    a.update(kw)
    return Mat(name, rp, tone=tone, **a)


def side_sign(side):
    """'r' -> -1 (the wearer's right is -x), 'l' -> +1."""
    return -1.0 if side == "r" else 1.0


def creases(period=1.6, amp=0.45, axis=0):
    """Soft vertical fold shading along a horizontal bone axis (0 = x, 2 = z)."""
    def fn(X, Y, Z, n):
        h = X if axis == 0 else Z
        h = np.where(np.abs(n[0]) > 0.6, Z, X) if axis is None else h
        return amp * np.sin(h * 2 * math.pi / period + Y * 0.15), None
    return fn


def hfold(X, Y, Z, n, period=1.8, amp=0.4):
    """Folds that run down the cloth whatever face we are on."""
    h = np.where(np.abs(n[0]) > 0.6, Z, X)
    return amp * np.sin(h * 2 * math.pi / period + 0.2 * Y)


# ----------------------------------------------------------------------------- shared garments
def hakama_leg(name, side, mat, pleat_mat=None, trim=None, trim_rows=1.0, slit=True, length=11.2,
               top_h=2.65, bot_out=4.4, bot_in=2.9, bot_z=3.9, n=16):
    """One leg of a divided, flaring, pleated hakama on its leg bone (anchor = leg pivot)."""
    s = side_sign(side)
    m = ArmorModel(name, "RIGHT_LEG" if side == "r" else "LEFT_LEG", (0, 0, 0))
    top_cx = 0.25 * s
    hx_b = (bot_out + bot_in) / 2
    cx_b = s * (bot_out - bot_in) / 2
    top = ring(-0.6, top_h, top_h, 0, 360, n, cx=top_cx, p=3.2)
    bot = ring(length, hx_b, bot_z, 0, 360, n, cx=cx_b, p=3.2)
    if slit:
        # the side opening (momodachi): the outer strips start lower, the leg shell shows in the gap
        for k, p in enumerate(top):
            ang = 360.0 * k / n
            outer = math.cos(math.radians(ang)) * s
            if outer > 0.82:
                top[k] = p + np.array([0, 4.2, 0]) + np.array([s * 0.25, 0, 0])
    mats = [mat]
    if trim is not None:
        y0 = length - trim_rows

        def pat(X, Y, Z, nn):
            return None, (Y > y0).astype(int)
        mat = mat.variant(mat.name + "_t", pattern=bpat(m, pat), alts=[trim])
        if pleat_mat is not None:
            pleat_mat = pleat_mat.variant(pleat_mat.name + "_t", pattern=bpat(m, pat), alts=[trim])
    m.loft(top, bot, 0.45, mat, pleat=0.4, pleat_mat=pleat_mat, centre=np.array([top_cx, 0, 0]))
    return m


def hakama_panel(name, front, mat, y0=11.0, y1=17.4, w_top=4.7, w_bot=5.1, z_top=3.05, z_bot=3.75, n=6,
                 pleat=0.35, pleat_mat=None):
    """The hip panel joining the two legs in front (or behind); hangs from its top edge (anchor) and
    swings with the leg that reaches furthest its way (Sway FRONT / BACK)."""
    sz = -1.0 if front else 1.0
    m = ArmorModel(name, "BODY", (0, y0, sz * z_top))
    top = line((-w_top, y0, sz * z_top), (w_top, y0, sz * z_top), n)
    bot = line((-w_bot, y1, sz * z_bot), (w_bot, y1, sz * z_bot), n)
    m.loft(top, bot, 0.45, mat, pleat=pleat, pleat_mat=pleat_mat, overlap=0.05,
           outward=lambda k, a: (0, 0, sz))
    return m


def waist_band(m, mat, y0, y1, hx=5.25, hz=3.25, t=0.4):
    """A band wrapping the waist (four boards), outside the chest shell."""
    m.bb((-hx, y0, -hz - t), (hx, y1, -hz), mat)
    m.bb((-hx, y0, hz), (hx, y1, hz + t), mat)
    m.bb((-hx - t, y0, -hz - t), (-hx, y1, hz + t), mat)
    m.bb((hx, y0, -hz - t), (hx + t, y1, hz + t), mat)


def bow(m, c, mat, size=1.0, tails=4.0, knot_mat=None, face=-1.0, droop=12.0):
    """A sash bow on a front (face=-1) or back (face=+1) surface: knot, two loops, two tails."""
    c = np.asarray(c, float)
    s = size
    km = knot_mat or mat
    m.bb(c + (-0.7 * s, -0.7 * s, -0.5), c + (0.7 * s, 0.7 * s, 0.5) + (0, 0, 0.3 * face), km)
    for sx in (-1, 1):
        f = bf(c + (sx * 0.6 * s, 0, face * 0.25 + sx * 0.03), rz=sx * -18)
        m.bb((min(0, sx * 2.4 * s), -0.95 * s, -0.35), (max(0, sx * 2.4 * s), 0.95 * s, 0.35), mat, f)
        # tails
        a = c + (sx * 0.5 * s, 0.4 * s, face * 0.3)
        b = a + (sx * 1.0 * s, tails, face * tails * math.sin(math.radians(droop)) * 0.25)
        m.strip(a, b, 0.95 * s, 0.3, mat, out=(0, 0, face), off=-0.15)


def kosode_sleeve(name, side, mat, lining=None, y_top=-2.7, y_bot=8.6, top_h=3.25, bot_hx=3.7, bot_hz=4.3,
                  n=12, band=None, band_rows=1.2, cuff_drop=1.4):
    """A wide kimono sleeve tube on an arm bone (anchor = shoulder pivot), open at the cuff.
    The back half of the cuff hangs lower (the tamoto bag's lower corner)."""
    s = side_sign(side)
    m = ArmorModel(name, "RIGHT_ARM" if side == "r" else "LEFT_ARM", (0, 0, 0))
    cx = -1.0 * (1 if side == "r" else -1)
    top = ring(y_top, top_h, top_h, 0, 360, n, cx=cx, p=3.4)
    bot = ring(y_bot, bot_hx, bot_hz, 0, 360, n, cx=cx - 0.35 * (1 if side == "r" else -1), p=4.0)
    for k, p in enumerate(bot):
        if p[2] > 0.5:
            bot[k] = p + np.array([0, cuff_drop * min(1.0, p[2] / bot_hz), 0])
    if band is not None:
        def pat(X, Y, Z, nn, _b=bot):
            return None, (Y > y_bot - band_rows + np.clip(Z, 0, None) / bot_hz * cuff_drop).astype(int)
        mat = mat.variant(mat.name + "_b", pattern=bpat(m, pat), alts=[band])
    m.loft(top, bot, 0.4, mat, centre=np.array([cx, 0, 0]))
    if lining is not None:
        # inner rim seen at the cuff
        inner_top = ring(y_bot - 1.2, bot_hx - 0.4, bot_hz - 0.4, 0, 360, n, cx=cx, p=4.0)
        inner_bot = [p + np.array([0, 1.1, 0]) for p in inner_top]
        m.loft(inner_top, inner_bot, 0.25, lining, centre=np.array([cx, 0, 0]))
    return m


def tamoto(name, side, mat, y0=3.0, y1=11.6, depth=4.6, width=3.4):
    """The hanging sleeve bag behind the forearm: two cloth walls and a rounded bottom, pivot at the elbow
    (Sway SLEEVE keeps it hanging when the arm rises)."""
    s = 1 if side == "l" else -1
    cx = s * 1.0 - s * 0.35
    m = ArmorModel(name, "RIGHT_ARM" if side == "r" else "LEFT_ARM", (cx, y0, 2.8))
    hw = width / 2 + 0.4
    for sx in (-1, 1):
        x = cx + sx * hw
        m.bb((min(x, x + sx * 0.4), y0, 2.6), (max(x, x + sx * 0.4), y1 - 1.0, depth), mat)
    # back wall and rounded bottom
    m.bb((cx - hw - 0.4, y0, depth), (cx + hw + 0.4, y1 - 1.0, depth + 0.4), mat)
    m.bb((cx - hw - 0.4, y1 - 1.0, 2.9), (cx + hw + 0.4, y1 - 0.4, depth + 0.2), mat)
    m.bb((cx - hw - 0.3, y1 - 0.4, 3.3), (cx + hw + 0.3, y1, depth - 0.3), mat)
    return m


def crossed_collar(m, outer, inner, y_cross=6.2, z=-3.05, w=1.3, iw=0.6):
    """Kimono collar: the left panel's collar over the right one, crossing at the chest, with the white
    under-collar (juban) showing on the neck side; a band round the back of the neck."""
    for sx, layer in ((-1, 0.0), (1, 0.25)):
        a = np.array([sx * 2.3, -1.25, z])
        b = np.array([-sx * 0.6, y_cross, z])
        m.strip(a, b, w, 0.35, outer, out=(0, 0, -1), off=-layer - 0.35, ext=0.2)
        ai = a + np.array([-sx * 0.75, 0.1, 0])
        bi = b + np.array([sx * 0.4, -1.4, 0])
        m.strip(ai, bi, iw, 0.3, inner, out=(0, 0, -1), off=-layer - 0.2)
    # round the back of the neck, standing a little
    m.bb((-2.0, -1.9, 2.4), (2.0, -0.8, 3.4), outer)
    for sx in (-1, 1):
        m.bb((min(sx * 2.0, sx * 2.9), -1.9, -3.4), (max(sx * 2.0, sx * 2.9), -0.8, 3.4), outer)


def sandal(name, side, sole, strap, tabi=None, toe=3.7, heel=2.7, hx=2.7, y=11.5, t=0.9, thong=True):
    """Waraji / zori: a sole under the foot reaching past the toes, thong and ankle straps."""
    m = ArmorModel(name, "RIGHT_LEG" if side == "r" else "LEFT_LEG", (0, 12, 0))
    m.bb((-hx, y + 0.35, -toe), (hx, y + t + 0.6, heel), sole)
    m.bb((-hx + 0.4, y + 0.1, -toe + 0.4), (hx - 0.4, y + 0.4, heel - 0.4), sole)
    if thong:
        tp = np.array([0.0, y + 0.3, -toe + 0.9])
        for sx in (-1, 1):
            m.rod(tp, (sx * 2.85, y - 1.4, -0.4), 0.5, strap)
        m.rod((-2.95, y - 1.8, 0.3), (2.95, y - 1.8, 0.3), 0.45, strap, side=(0, 1, 0))
        m.rod((-2.95, y - 1.8, 0.3), (-2.95, y - 1.8, 2.95), 0.45, strap, side=(0, 1, 0))
        m.rod((2.95, y - 1.8, 0.3), (2.95, y - 1.8, 2.95), 0.45, strap, side=(0, 1, 0))
        m.rod((-2.95, y - 1.8, 2.95), (2.95, y - 1.8, 2.95), 0.45, strap, side=(0, 1, 0))
        m.bb((-0.4, y - 0.5, -toe + 0.5), (0.4, y + 0.4, -toe + 1.3), strap)
    return m


