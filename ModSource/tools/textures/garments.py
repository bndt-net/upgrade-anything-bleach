"""Worn armour layers for every bleachmod equipment asset, the leggings/footwear
inventory icons, and a shaded 3D mock-up preview.

    python ModSource/tools/textures/garments.py

Layers are 64x32, vanilla humanoid armour box-UV layout:
  head (0,0,8,8,8)   hat (32,0,8,8,8; helmet only, 0.5 further out than the head)
  body (16,16,8,12,4)  arm (40,16,4,12,4)  leg (0,16,4,12,4)
Faces of a box: top (u+d, v), bottom (u+d+w, v); on row v+d: right (u), front (u+d),
left (u+d+w), back (u+2d+w). Left limbs reuse the right limb's UVs mirrored, so on
a limb: front x0 = outer edge, x3 = inner; "right" face = outer side (x3 touches the
front); "left" face = inner side (x0 touches the front); back x0 = inner, x3 = outer.

Slots (HumanoidModel.ADULT_ARMOR_PARTS_PER_SLOT): head -> head + hat, chest -> body +
arms, legs -> body + legs (humanoid_leggings texture, drawn 0.5 closer than chest),
feet -> legs (humanoid texture). The chest layer is drawn outside the leggings layer,
so the hakama sets end the kosode at body row 6: the hakama waist, himo and knot
(rows 7-11 of the leggings body) show below it.

Light comes from the upper left. Every material is a 6-tone ramp (0 = highlight,
5 = deepest), shadows hue-shifted toward blue/violet. Deterministic output.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from pixlib import *  # noqa: E402,F401,F403
from PIL import Image, ImageDraw  # noqa: E402

EQUIP = os.path.join(TEX, "entity", "equipment")

# ============================================================================ palettes (0 light .. 5 deep)
BLACK = ramp("666a80", "474a5e", "33354a", "25263a", "1a1a29", "0f0f18")    # shihakusho / kido black
NINJA = ramp("5e6474", "41465a", "2e3242", "212433", "171926", "0d0e16")    # onmitsukido black
WHITE = ramp("ffffff", "f2f0ea", "dedde3", "c3c6d6", "a2a7c0", "7d83a0")
STRAW = ramp("f4e0a0", "dcc07a", "bc9a54", "93723a", "6a4e26", "44301a")
QBLUE = ramp("a8d0ff", "66a2f2", "3d78d8", "2856aa", "1b3b7c", "112550")
ABLUE = ramp("8aa6ec", "5f7fd2", "4462b4", "304890", "21336c", "152248")
VIOL = ramp("b096dc", "8a6cc0", "6a4ea2", "503884", "382462", "22143e")
GOLD = ramp("fff6b8", "f8d66a", "e0ae36", "b4821c", "805812", "4c320a")
BONE = ramp("fffdf2", "f2ebd8", "ddd2b6", "bfb08e", "978766", "6a5a40")
UNDER = ramp("7a6a66", "5c4e4c", "443838", "302828", "201a1c", "130f12")    # dark cloth under bone
LEATH = ramp("b08458", "8a6440", "684a2e", "4a3420", "322214", "1e140c")
HIDE = ramp("a8b0bc", "8890a0", "6c7486", "52586c", "3c4052", "272a38")
RED = ramp("ff8a70", "e8503c", "c02c2c", "8a1a1e", "5a1014", "34080c")
CORD = ramp("e4e2ec", "bcbccc", "9696aa", "72728a", "52526a", "34344a")    # grey binding cord
LACQ = ramp("6a4040", "4a2a2c", "341c20", "241418", "180c10", "0e0608")    # zori lacquer
MASKB = ramp("ffffff", "f4f2ea", "e0dcd0", "c4beb0", "a09888", "746c60")   # hollow mask bone (cooler)
BOID = C("08070c")                                                             # hollow eye void


def T(m, lvl):
    """Tone of ramp m at a float level (rounded, clamped)."""
    return m[max(0, min(len(m) - 1, int(math.floor(lvl + 0.5))))]


# ============================================================================ box helpers
HEAD = (0, 0, 8, 8, 8)
HAT = (32, 0, 8, 8, 8)
BODY = (16, 16, 8, 12, 4)
ARM = (40, 16, 4, 12, 4)
LEG = (0, 16, 4, 12, 4)


def faces(box):
    u, v, w, h, d = box
    return {
        "top": (u + d, v, w, d), "bottom": (u + d + w, v, w, d),
        "right": (u, v + d, d, h), "front": (u + d, v + d, w, h),
        "left": (u + d + w, v + d, d, h), "back": (u + 2 * d + w, v + d, w, h),
    }


def paint(s, box, fn, only=None):
    """fn(face, x, y, fw, fh) -> colour or None, in face-local coordinates."""
    for name, (fx, fy, fw, fh) in faces(box).items():
        if only and name not in only:
            continue
        for y in range(fh):
            for x in range(fw):
                c = fn(name, x, y, fw, fh)
                if c is not None:
                    s.put(fx + x, fy + y, c)


def fstamp(s, box, face, rows, pal, y0=0, x0=0):
    """Stamp a string grid on one face; '.' skips, '_' clears (transparent)."""
    fx, fy, fw, fh = faces(box)[face]
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch == ".":
                continue
            if ch == "_":
                s.put(fx + x0 + i, fy + y0 + j, None)
            else:
                s.put(fx + x0 + i, fy + y0 + j, pal[ch])


def fget(s, box, face, x, y):
    fx, fy, fw, fh = faces(box)[face]
    return s.get(fx + x, fy + y)


def fput(s, box, face, x, y, c):
    fx, fy, fw, fh = faces(box)[face]
    s.put(fx + x, fy + y, c)


def keys(**ramps):
    """Stamp palette from ramps in order: the first ramp's tones are '0'..'5', the
    second 'A'..'F', third 'a'..'f', fourth 'p'..'u', fifth 'v'..'z' and '!'."""
    out = {}
    sets = ["012345", "ABCDEF", "abcdef", "pqrstu", "vwxyz!"]
    for chars, (name, m) in zip(sets, ramps.items()):
        for ch, col in zip(chars, m):
            out[ch] = col
    return out


def hval(x, y, seed=0):
    n = (x * 374761393 + y * 668265263 + seed * 2246822519) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.0


def smooth_noise(x, y, cell=3.0, seed=0):
    """Low-frequency value noise in 0..1 (bilinear between hashed lattice points)."""
    fx, fy = x / cell, y / cell
    ix, iy = int(math.floor(fx)), int(math.floor(fy))
    tx, ty = fx - ix, fy - iy
    tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
    a, b = hval(ix, iy, seed), hval(ix + 1, iy, seed)
    c, d = hval(ix, iy + 1, seed), hval(ix + 1, iy + 1, seed)
    return (a + (b - a) * tx) + ((c + (d - c) * tx) - (a + (b - a) * tx)) * ty


# ============================================================================ shared garment painters
FACE_LVL = {"front": 0.0, "right": 0.35, "left": 0.9, "back": 0.45, "top": -0.6}


def creases(px, cs, lvl):
    """Apply knife-pleat creases at x positions cs: dark crease, lit ridge on its left,
    soft shadow on its right. Returns adjusted level."""
    best = 0.0
    for c in cs:
        d = px - c
        if abs(d) < 0.5:
            e = 1.8
        elif -1.5 < d <= -0.5:
            e = -0.9
        elif 0.5 <= d < 1.5:
            e = 0.45
        else:
            continue
        if abs(e) > abs(best):
            best = e
    return lvl + best


def hakama_leg(M, U, base=2.0, hem_trim=None, slit=True, last=10):
    """Pleated hakama on a leg box. M = cloth ramp, U = under-layer seen in the hip
    slit, hem_trim = optional ramp for a 1-row trim at the hem."""
    def fn(f, x, y, fw, fh):
        if f == "bottom":
            return None
        if f == "top":
            return T(M, base + 1.5)
        if y > last:
            return None
        t = y / float(last)
        px = x + 0.5
        lvl = base + FACE_LVL[f] + 0.07 * y
        if f == "front":
            # one pleat per leg running from the crotch out toward the hem
            lvl = creases(px, [3.45 - 2.7 * t], lvl)
            if x == 3 and y > 1:
                lvl += 0.6                            # gap between the legs
        elif f == "back":
            lvl = creases(px, [0.6 + 2.6 * t], lvl) if y >= 2 else lvl
            if y <= 1:
                lvl += 0.9                            # under the koshi-ita
        elif f == "right":                            # outer side; x3 = front edge
            if slit and y <= 3:
                w = {0: (1, 2), 1: (1, 2), 2: (2, 2), 3: (2, 2)}[y]
                if w[0] <= x <= w[1]:
                    if y == 3:
                        return T(M, base + 2.4)        # bottom of the slit: crease
                    return T(U, 1.2 + (1.0 if y == 0 else 0.0) + (0.6 if x == w[0] else 0))
                if x == w[1] + 1:
                    lvl -= 1.0                        # front panel lip, lit
                if x == w[0] - 1:
                    lvl += 1.0                        # back panel edge, shadowed
            elif y >= 4:
                lvl = creases(px, [3.3 - 2.2 * (y - 4) / float(last - 4)], lvl)
        else:                                          # inner side: in the shadow of the other leg
            lvl += 0.3 if y > 2 else 0.9
        if y == last:
            lvl += 1.4                                # hem shadow
        elif y == last - 1:
            lvl -= 0.5                                # hem fold catches light
        if hem_trim is not None and y == last:
            return T(hem_trim, 2.0 + FACE_LVL[f] * 0.8 + (0.6 if f == "front" and x == 3 else 0))
        return T(M, lvl)
    return fn


def hakama_waist(s, M, H, U, base=2.0, knot="front", board=True, himo_rows=(7, 8), trim=None):
    """Waist of the hakama on the leggings body box: himo bands with a knot, the
    pleat tops converging under them, the side slits and the stiff koshi-ita."""
    top = himo_rows[0]
    bot = himo_rows[-1]

    def fn(f, x, y, fw, fh):
        if f == "top":
            return None
        if f == "bottom":
            return T(M, base + 2.5)
        if y < top:
            return None
        if y in himo_rows:
            k = y - top
            lvl = 1.0 + 1.2 * k / max(1, len(himo_rows) - 1) + FACE_LVL[f] * 0.8
            if f in ("right", "left") and k == 0:
                lvl -= 0.3
            return T(H, lvl)
        lvl = base + FACE_LVL[f] + 0.07 * (y + 0)
        px = x + 0.5
        if y == bot + 1:
            lvl += 0.9                                # shadow under the himo
        if f == "front":
            # the leg pleats converge to the centre under the knot
            lvl += {2: -0.9, 3: 1.6, 4: 1.6, 5: -0.9}.get(x, 0)
        elif f == "back":
            pass
        else:
            # side: the hip slit (aligns with the leg slit)
            cols = (1, 2)
            if cols[0] <= x <= cols[1]:
                return T(U, 1.0 + (0.8 if y == bot + 1 else 0) + (0.6 if x == (1 if f == "right" else 2) else 0))
            front_lip = 3 if f == "right" else 0
            if x == front_lip:
                lvl -= 1.0
            else:
                lvl += 1.0
        return T(M, lvl)
    paint(s, BODY, fn)
    # knot and tails on the front
    if knot == "front":
        k = keys(m=M, h=H)
        fstamp(s, BODY, "front", [
            "...AA...",
            "..ABCB..",
            "...BC4..",
            "...C4...",
            "...4....",
        ], {**k, "4": T(M, base + 2.4)}, y0=top)
    elif knot == "side":                               # tied at the wearer's right hip
        k = keys(m=M, h=H)
        fstamp(s, BODY, "front", ["ABB.....", "BC......", "C.......", "D......."], k, y0=top)
        fstamp(s, BODY, "right", ["..BA", "..CB", "..BC", "..CD", "..D."], k, y0=top)
    if board:
        # koshi-ita: stiff trapezoid board on the back, its top above the himo line
        kb = {"a": T(M, base - 1.6), "b": T(M, base - 0.8), "c": T(M, base - 0.2), "d": T(M, base + 0.6),
              "e": T(M, base + 1.6), "f": T(M, base + 2.6)}
        if trim is not None:
            kb["a"] = T(trim, 1)
            kb["e"] = T(trim, 3)
        fstamp(s, BODY, "back", [
            ".aaaaaa.",
            ".bcccce.",
            "..bcce..",
            "..eeee..",
            "..ffff..",
        ], kb, y0=top - 1)


def kosode_body(M, E, S, base=2.2, last=6, v_skin=True, open_front=None, eri=0.9):
    """Kosode on the body box: left-over-right collar (eri) with the white shitagi
    under-collar, overlap shadow, blousing above the waist, darker under-arms.
    open_front(x, y) -> True clears that pixel (e.g. coat openings)."""
    def L1(py):
        return 6.4 - 0.6 * py                         # top (wearer's left) panel edge

    def L2(py):
        return 1.6 + 0.6 * py                         # under panel edge

    def fn(f, x, y, fw, fh):
        if f == "bottom":
            return None
        if y > last and f != "top":
            return None
        px, py = x + 0.5, y + 0.5
        if f == "top":                                # shoulders, collar round the neck
            if 3 <= x <= 4 and y >= 2:
                return None
            if (x in (2, 5) and y >= 1) or (y == 1 and 2 <= x <= 5):
                return T(E, 1.0)
            return T(M, base - 1.0)
        lvl = base + FACE_LVL[f] + 0.06 * y
        if f == "front":
            if open_front and open_front(x, y):
                return None
            d1 = px - L1(py)
            d2 = L2(py) - px
            if d1 < 0 and d2 < 0:                     # the V opening
                if d1 > -1.15:
                    return T(S, 2.0)
                if d2 > -1.15:
                    return T(S, 1.0)
                return None if v_skin else T(S, 3.0)
            if 0 <= d1 < 1.05:
                return T(E, eri + 0.15 * y)            # top-panel collar band, lit
            if 0 <= d2 < 1.05 and d1 < 0:
                return T(E, eri + 1.2)                 # under-panel collar
            if -1.05 < d1 < 0:
                lvl += 1.3                            # shadow cast by the overlapping panel
            if d1 > 0:
                lvl += -0.6 if y <= 2 else 0          # chest catches light
            else:
                lvl += 0.3
        elif f == "back":
            if y == 0 and 2 <= x <= 5:
                return T(E, 2.0)                       # collar round the back of the neck
            if y <= 2 and x in (1, 2, 5, 6):
                lvl -= 0.6                            # shoulder blades
            if y >= 3 and abs(px - (1.0 + 0.5 * y)) < 0.5 or y >= 3 and abs(px - (7.0 - 0.5 * y)) < 0.5:
                lvl += 1.0                            # drag folds toward the tied waist
        else:
            if y <= 2:
                lvl += 0.9                            # under the arm
            if (f == "right" and x == 3) or (f == "left" and x == 0):
                lvl -= 0.4
        if y == last - 1:
            lvl -= 0.6                                # blousing over the obi catches light
        elif y == last:
            lvl += 1.2                                # tucked under the hakama
        return T(M, lvl)
    return fn


def kosode_arm(M, S, base=2.2, cuff=9, band=None, band_rows=()):
    """Wide kosode sleeve on an arm box: lit shoulder, diagonal drape, elbow fold,
    hanging sleeve pocket in shadow, white under-sleeve at the cuff."""
    def fn(f, x, y, fw, fh):
        if f == "bottom":
            return None
        if f == "top":
            return T(M, base - 1.0)
        if y > cuff:
            return None
        px, py = x + 0.5, y + 0.5
        lvl = base + FACE_LVL[f] + 0.05 * y
        if band is not None and y in band_rows:
            return T(band, 1.5 + FACE_LVL[f] + (0.8 if y == band_rows[-1] else 0))
        if y == cuff:
            if (f == "front" and x >= 2) or (f == "left" and x <= 1):
                return T(S, 2.0 if f == "front" else 3.0)   # under-sleeve peeks out
            return T(M, lvl - 0.9)                     # cuff edge lip
        if f == "front":
            lvl += 0.8 if (3 <= y <= 7 and abs(px - (0.2 + 0.45 * py)) < 0.5) else 0
        elif f == "right":
            if y <= 2:
                lvl -= 0.8
            elif y >= 5:
                lvl = creases(px, [1.6], lvl)
        elif f == "back":
            lvl += 0.4 if y >= 6 else 0               # hanging sleeve pocket
            lvl += 1.0 if (y >= 3 and x == 2) else (-0.6 if y >= 3 and x == 1 else 0)
        else:
            lvl += 0.3
        if y == 5:
            lvl -= 0.5
        elif y == 6:
            lvl += 0.7                                # elbow fold
        return T(M, lvl)
    return fn


# ============================================================================ footwear (feet slot, humanoid texture)
def waraji(s, tabi=WHITE, straw=STRAW):
    """White tabi with straw waraji: ankle cord, toe thong, woven sole (leg rows 9-11)."""
    k = {"w": T(tabi, 1), "v": T(tabi, 2), "x": T(tabi, 3), "y": T(tabi, 4),
         "s": T(straw, 0), "t": T(straw, 1), "u": T(straw, 2), "k": T(straw, 3), "z": T(straw, 4)}
    fstamp(s, LEG, "front", ["wwvx", "wstx", "tsuk"], k, y0=9)
    fstamp(s, LEG, "right", ["vwww", "uwsw", "kutt"], k, y0=9)
    fstamp(s, LEG, "left", ["xvvx", "xuxy", "zkuk"], k, y0=9)
    fstamp(s, LEG, "back", ["xvvx", "xttx", "kuuk"], k, y0=9)
    fstamp(s, LEG, "bottom", ["tuku", "utuk", "kutu", "ukut"], k)


def zori(s):
    """Royal zori: lacquered platform sole with gold edge, violet hanao thong, white tabi."""
    k = {"w": T(WHITE, 1), "v": T(WHITE, 2), "x": T(WHITE, 3), "y": T(WHITE, 4),
         "p": T(VIOL, 1), "q": T(VIOL, 2), "r": T(VIOL, 3),
         "g": T(GOLD, 1), "h": T(GOLD, 2), "j": T(GOLD, 3),
         "l": T(LACQ, 1), "m": T(LACQ, 2), "n": T(LACQ, 3)}
    fstamp(s, LEG, "front", ["wwvx", "pqqr", "ghhj"], k, y0=8)
    fput(s, LEG, "front", 2, 8, T(VIOL, 2))
    fstamp(s, LEG, "front", ["lmmn"], k, y0=11)
    fstamp(s, LEG, "right", ["vwwv", "vwqp", "ghhg", "lmml"], k, y0=8)
    fstamp(s, LEG, "left", ["xvvx", "rxxx", "hjjh", "mnnm"], k, y0=8)
    fstamp(s, LEG, "back", ["xgvx", "xhvx", "hjjh", "mnnm"], k, y0=8)
    fstamp(s, LEG, "bottom", ["mmmm", "mnnm", "mnnm", "mmmm"], k)


def tabi_boots(s, M, clasp=GOLD, sole=CORD, top=9):
    """Onmitsukido jika-tabi: split toe, gold kohaze clasps up the inner side, kyahan
    shin wrap with crossed binding above."""
    k = {"0": T(M, 0), "1": T(M, 1), "2": T(M, 2), "3": T(M, 3), "4": T(M, 4), "5": T(M, 5),
         "g": T(clasp, 1), "h": T(clasp, 3), "c": T(CORD, 2), "d": T(CORD, 3), "e": T(CORD, 4),
         "s": T(sole, 3), "t": T(sole, 4)}
    rows_front = ["1112",       # 9 top of the tabi
                  "1253",       # 10 split toe
                  "sstt"]       # 11 rubber sole
    rows_outer = ["1123", "2223", "stts"]
    rows_inner = ["3g33", "3h34", "tsst"]
    rows_back = ["3223", "3443", "tsst"]
    fstamp(s, LEG, "front", rows_front, k, y0=top)
    fstamp(s, LEG, "right", rows_outer, k, y0=top)
    fstamp(s, LEG, "left", rows_inner, k, y0=top)
    fstamp(s, LEG, "back", rows_back, k, y0=top)
    fstamp(s, LEG, "bottom", ["ssst", "stts", "stts", "ttts"], k)


def bone_sabatons(s):
    """Overlapping bone plates over the foot: shin plate with chipped edge, ankle
    plate, pointed toe cap, leather lashing; dark cloth in the gaps."""
    k = {"0": T(BONE, 0), "1": T(BONE, 1), "2": T(BONE, 2), "3": T(BONE, 3), "4": T(BONE, 4),
         "5": T(BONE, 5), "a": T(UNDER, 2), "b": T(UNDER, 3), "c": T(UNDER, 4),
         "l": T(LEATH, 1), "m": T(LEATH, 2), "n": T(LEATH, 3), "r": T(BONE, 1)}
    fstamp(s, LEG, "front", [
        "_10_",          # 7 chipped top of the shin plate
        "1012",          # 8
        "2r23",          # 9 rivet
        "lmml",          # 10 lashing
        "0012",          # 11 toe cap
    ], k, y0=7)
    fstamp(s, LEG, "right", ["_12.", "b123", "a2r3", "nmml", "4321"], k, y0=7)
    fstamp(s, LEG, "left", [".23_", "3b34", "3a44", "nnmn", "4334"], k, y0=7)
    fstamp(s, LEG, "back", ["__._", "cba_", "b23b", "nmnn", "4334"], k, y0=7)
    fstamp(s, LEG, "bottom", ["4334", "3443", "3443", "4334"], k)


def claws(s):
    """Adjuchas claws: fur cuff with a ragged top, hide foot, three bone claws at the toe."""
    k = {"0": T(HIDE, 0), "1": T(HIDE, 1), "2": T(HIDE, 2), "3": T(HIDE, 3), "4": T(HIDE, 4),
         "5": T(HIDE, 5), "w": T(BONE, 0), "x": T(BONE, 2), "y": T(BONE, 3), "z": T(BONE, 4)}
    fstamp(s, LEG, "front", [
        "1_0_",          # 7 ragged fur top
        "1012",          # 8 fur
        "2123",          # 9
        "3234",          # 10
        "wxwy",          # 11 claws over the toes
    ], k, y0=7)
    fstamp(s, LEG, "right", ["_1_0", "0122", "1232", "2343", "3z4y"], k, y0=7)
    fstamp(s, LEG, "left", ["2_1_", "2334", "3443", "3444", "y445"], k, y0=7)
    fstamp(s, LEG, "back", ["_2_2", "3233", "3343", "4344", "4z44"], k, y0=7)
    fstamp(s, LEG, "bottom", ["4444", "4554", "4554", "yzzy"], k)


# ============================================================================ sets
def set_shihakusho():
    main = Sprite(64, 32)
    paint(main, BODY, kosode_body(BLACK, BLACK, WHITE, base=2.5, eri=0.2))
    paint(main, ARM, kosode_arm(BLACK, WHITE, base=2.5))
    waraji(main)
    legs = Sprite(64, 32)
    paint(legs, LEG, hakama_leg(BLACK, BLACK, base=2.6))
    hakama_waist(legs, BLACK, WHITE, ramp(*["5c5f76", "4a4d62", "3c3e52", "2e3042", "222333", "171824"]), base=2.6)
    return main, legs


def set_academy():
    main = Sprite(64, 32)
    paint(main, BODY, kosode_body(WHITE, ABLUE, WHITE, base=1.4))
    paint(main, ARM, kosode_arm(WHITE, WHITE, base=1.4, band=ABLUE, band_rows=(7, 8)))
    legs = Sprite(64, 32)
    paint(legs, LEG, hakama_leg(ABLUE, WHITE, base=2.2))
    hakama_waist(legs, ABLUE, ramp("c2d2fa", "9cb4ee", "7a94dc", "5e78c4", "465ea6", "304280"), WHITE, base=2.2)
    return main, legs


def set_kido():
    main = Sprite(64, 32)
    paint(main, BODY, kosode_body(BLACK, WHITE, WHITE, base=2.5))
    paint(main, ARM, kosode_arm(BLACK, WHITE, base=2.5, band=WHITE, band_rows=(8,)))
    # Kido Corps emblem on the back: red disc in a white ring
    k = {"w": T(WHITE, 1), "v": T(WHITE, 3), "r": T(RED, 1), "s": T(RED, 2), "t": T(RED, 3)}
    fstamp(main, BODY, "back", ["..wwww..", ".wrrsrw.", ".wrsstv.", ".vrsttv.", "..vvvv.."], k, y0=1)
    # zukin hood: inner head layer = mask cloth over the lower face and brow
    def head(f, x, y, fw, fh):
        if f in ("bottom",):
            return None
        if f == "front":
            if 3 <= y <= 4 and 1 <= x <= 6:
                return None                           # eye slit
            if y == 2 or y == 5:
                return T(BLACK, 3.6)                  # shadow edge round the slit
            if y >= 6:
                return T(BLACK, 2.4 + (0.8 if x in (0, 7) else 0) - (0.7 if y == 6 and 2 <= x <= 5 else 0))
            return T(BLACK, 2.6)
        return T(BLACK, 2.8 + FACE_LVL[f])
    paint(main, HEAD, head)
    fstamp(main, HEAD, "front", ["...rs..."], k, y0=1)
    def hood(f, x, y, fw, fh):                        # outer hood shell (hat layer)
        if f == "bottom":
            return None
        if f == "front":
            if x in (0, 7) or y == 0:
                return T(WHITE, 2) if (x in (0, 7) and y > 0) else T(BLACK, 1.8)
            return None
        lvl = 2.2 + FACE_LVL[f] + 0.12 * y
        if f == "top":
            lvl = 1.2 + (0.6 if x in (3, 4) else 0)
        elif f == "back":
            lvl = creases(x + 0.5, [3.0, 6.0], lvl) if y >= 2 else lvl
        elif y >= 4:
            lvl = creases(x + 0.5, [1.5], lvl)
        if f in ("right", "left") and ((f == "right" and x == 3) or (f == "left" and x == 0)):
            return T(WHITE, 2.4)                      # white trim round the face opening
        return T(BLACK, lvl)
    paint(main, HAT, hood)
    legs = Sprite(64, 32)
    paint(legs, LEG, hakama_leg(BLACK, BLACK, base=2.6))
    hakama_waist(legs, BLACK, WHITE, ramp("5c5f76", "4a4d62", "3c3e52", "2e3042", "222333", "171824"),
                 base=2.6, himo_rows=(7, 8, 9), knot=None)
    # violet cord crossing the white sash, tied with a red bead
    kk = {"p": T(VIOL, 1), "q": T(VIOL, 2), "r": T(VIOL, 3), "o": T(RED, 1), "s": T(RED, 3)}
    fstamp(legs, BODY, "front", ["pq....qp", "..pqoq..", "....s...", "...r.q..", "...q..r."], kk, y0=7)
    fstamp(legs, BODY, "right", ["qrqr"], kk, y0=8)
    fstamp(legs, BODY, "left", ["rqrq"], kk, y0=8)
    fstamp(legs, BODY, "back", [".", "qrqqrqqr"], kk, y0=7)
    fstamp(legs, LEG, "front", ["...q", "...r", "..r."], kk, y0=0)
    return main, legs


def set_arrancar():
    main = Sprite(64, 32)
    K = BLACK

    def body(f, x, y, fw, fh):
        if f == "bottom" or (y > 6 and f != "top"):
            return None
        if f == "top":
            return T(K, 2) if (x in (2, 5) or (y == 1 and 2 <= x <= 5)) else (None if 3 <= x <= 4 and y >= 2 else T(WHITE, 0.6))
        lvl = 1.4 + FACE_LVL[f] + 0.07 * y
        px = x + 0.5
        if f == "front":
            # open stand-collar with black lining, closure line down the centre
            if y == 0:
                return T(K, 2.0) if x in (1, 2, 5, 6) else (None if x in (3, 4) else T(WHITE, 1))
            if y == 1 and x in (2, 5):
                return T(K, 3.0)
            if y == 1 and x in (3, 4):
                return T(WHITE, 2.6)
            if x == 3 and y >= 2:
                return T(K, 2.6)                       # black front edge (top panel)
            if x == 4 and y >= 2:
                lvl += 1.4                            # shadow beside the edge
            if x <= 2:
                lvl -= 0.3
            lvl = creases(px, [1.2 + 0.15 * y], lvl) if y >= 3 and x < 3 else lvl
            lvl = creases(px, [6.6 - 0.15 * y], lvl) if y >= 3 and x > 4 else lvl
        elif f == "back":
            if y == 0 and 2 <= x <= 5:
                return T(K, 2.4)
            if y <= 2 and x in (1, 2, 5, 6):
                lvl -= 0.6
            lvl = creases(px, [4.0], lvl) if y >= 2 else lvl
        else:
            if y <= 2:
                lvl += 0.9
        if y == 5:
            lvl -= 0.5
        if y == 6:
            lvl += 1.2
        return T(WHITE, lvl)
    paint(main, BODY, body)
    paint(main, ARM, kosode_arm(WHITE, BLACK, base=1.4, band=BLACK, band_rows=(9,)))
    legs = Sprite(64, 32)
    paint(legs, LEG, hakama_leg(WHITE, ramp("e8e8f0", "d0d2e0", "b4b8cc", "9a9eb6", "7e84a0", "626884"), base=1.5))
    hakama_waist(legs, WHITE, BLACK, ramp("e8e8f0", "d0d2e0", "b4b8cc", "9a9eb6", "7e84a0", "626884"),
                 base=1.5, himo_rows=(7, 8, 9), knot="side")
    return main, legs


def set_royal():
    main = Sprite(64, 32)
    paint(main, BODY, kosode_body(WHITE, GOLD, VIOL, base=1.4, v_skin=False))
    paint(main, ARM, kosode_arm(WHITE, VIOL, base=1.4, band=GOLD, band_rows=(7,)))
    # violet band below the gold cuff, gold sun-disc crest on the back
    for f in ("front", "right", "left", "back"):
        for x in range(4):
            fput(main, ARM, f, x, 8, T(VIOL, 1.8 + FACE_LVL[f]))
    k = {"a": T(GOLD, 0), "b": T(GOLD, 1), "c": T(GOLD, 2), "d": T(GOLD, 3), "e": T(GOLD, 4)}
    fstamp(main, BODY, "back", ["..bbc...", ".babcd..", ".bbcdd..", "..cdd..."], k, y0=1, x0=1)
    zori(main)
    legs = Sprite(64, 32)
    paint(legs, LEG, hakama_leg(VIOL, WHITE, base=2.2, hem_trim=GOLD))
    hakama_waist(legs, VIOL, GOLD, WHITE, base=2.2, trim=GOLD)
    return main, legs


def set_haori():
    """Captain's haori: open white coat over the black kosode, hishigata diamond band
    at the hem, kosode sleeve rims inside the white sleeves."""
    main = Sprite(64, 32)
    ko = kosode_body(BLACK, BLACK, WHITE, base=2.5, last=11)

    def band(gx, y):
        # black lozenges touching point to point, rows 8..10; returns tone or None
        r = y - 8
        k = gx % 4
        if r == 1:
            return T(BLACK, 3.2) if k in (0, 3) else T(BLACK, 2.4)
        if r in (0, 2):
            return (T(BLACK, 2.0) if r == 0 else T(BLACK, 3.4)) if k in (1, 2) else None
        return None

    def body(f, x, y, fw, fh):
        if f == "bottom":
            return None
        if f == "front" and 2 <= x <= 5:
            if y >= 8:
                return None                           # open front: the hakama shows through
            return ko(f, x, y, fw, fh)
        if f == "top":
            return T(WHITE, 0.8)
        lvl = 1.3 + FACE_LVL[f] + 0.06 * y
        px = x + 0.5
        if f == "front":
            if x in (1, 6):
                lvl -= 0.9                            # lapel edge, lit
                if y <= 6:
                    return T(WHITE, lvl + 0.2)
            if x in (0, 7):
                lvl += 0.5
        elif f == "back":
            lvl = creases(px, [2.0, 6.0], lvl) if y >= 2 else lvl
            if y <= 1:
                lvl -= 0.4
        else:
            if y <= 2:
                lvl += 0.8
            lvl = creases(px, [1.5], lvl) if y >= 4 else lvl
        if 8 <= y <= 10:
            gx = {"right": 0, "front": 4, "left": 12, "back": 16}[f] + x
            b = band(gx, y)
            if b is not None:
                return b
        if y == 11:
            lvl += 0.9
        return T(WHITE, lvl)
    paint(main, BODY, body)
    # the black kosode collar rim shows inside the haori lapels on the front
    for y in range(0, 8):
        fput(main, BODY, "front", 2, y, fget(main, BODY, "front", 2, y) or T(BLACK, 3))
        fput(main, BODY, "front", 2, y, T(BLACK, 4.0)) if y >= 4 else None
        fput(main, BODY, "front", 5, y, T(BLACK, 4.0)) if y >= 4 else None
    # division crest outline on the back (empty rhombus)
    k = {"k": T(BLACK, 3), "l": T(BLACK, 2)}
    fstamp(main, BODY, "back", ["...kl...", "..k..l..", ".k....l.", "..l..k..", "...lk..."], k, y0=1)

    sl = kosode_arm(WHITE, BLACK, base=1.2)

    def arm(f, x, y, fw, fh):
        c = sl(f, x, y, fw, fh)
        if c is None or f in ("top", "bottom"):
            return c
        if y == 9:
            return T(BLACK, 3.0 + FACE_LVL[f])         # kosode sleeve rim inside the haori sleeve
        if 7 <= y <= 8:
            gx = {"right": 0, "front": 4, "left": 8, "back": 12}[f] + x
            b = band(gx, y + 1)
            if b is not None:
                return b
        return c
    paint(main, ARM, arm)
    return main, None


def set_quincy():
    main = Sprite(64, 32)
    W, B = WHITE, QBLUE
    # head: inner layer only shades the face opening, the hood shell is on the hat layer
    def head(f, x, y, fw, fh):
        if f != "front":
            return None
        if y == 0 or x in (0, 7):
            return T(B, 4.2) if y == 0 else T(W, 4.4)
        if y == 1 and 1 <= x <= 6:
            return T(W, 4.0) if x in (1, 6) else None
        if x in (1, 6) and y <= 3:
            return T(W, 3.6)
        return None
    paint(main, HEAD, head)

    def hood(f, x, y, fw, fh):
        if f == "bottom":
            return None
        px = x + 0.5
        if f == "front":
            if y == 0 or x in (0, 7):
                if y == 0 or (x in (0, 7) and y < 7):
                    return T(B, 1.0) if (y == 0 and 1 <= x <= 6) else T(W, 1.3 + 0.1 * y)
                return T(W, 2.0)
            if y == 1 and 1 <= x <= 6:
                return T(B, 1.6)                       # blue trim inside the rim
            if x in (1, 6):
                return T(B, 1.8)
            return None
        lvl = 1.3 + FACE_LVL[f] + 0.12 * y
        if f == "top":
            lvl = 0.4 + (0.8 if x in (3, 4) else 0)    # centre seam
        elif f == "back":
            if x in (3, 4) and 1 <= y <= 6 or (y == 3 and 1 <= x <= 6):
                return T(B, 1.6 + (0.8 if x == 4 or y == 3 and x > 4 else 0))
            lvl = creases(px, [1.4, 7.0], lvl) if y >= 3 else lvl
        else:
            lvl = creases(px, [1.5 + 0.2 * y], lvl) if y >= 3 else lvl
            if (f == "right" and x == 3) or (f == "left" and x == 0):
                lvl -= 0.6
        if y == 7:
            lvl += 0.8
        return T(W, lvl)
    paint(main, HAT, hood)

    def body(f, x, y, fw, fh):
        if f == "bottom":
            return None
        if f == "top":
            return T(B, 1.4) if (x in (2, 5) or (y == 1 and 2 <= x <= 5)) else (None if 3 <= x <= 4 and y >= 2 else T(W, 0.6))
        lvl = 1.3 + FACE_LVL[f] + 0.05 * y
        px = x + 0.5
        if y <= 1:                                     # stand collar, blue top edge
            if f == "front" and y == 1 and x in (3, 4):
                return T(B, 2.0)
            return T(B, 1.2 + FACE_LVL[f]) if y == 0 else T(W, 1.0 + FACE_LVL[f] + 0.6)
        if f == "front":
            # coat skirt splits below the belt line: belt buckle (leggings) shows through
            if (y == 9 and x in (3, 4)) or (y >= 10 and 2 <= x <= 5):
                return None
            if y == 8:
                return T(B, 2.0 + (0.8 if x > 4 else 0))    # blue piping at the waist seam
            if x == 3:
                return T(B, 1.6)                       # closure placket piping
            if x == 4:
                lvl += 1.0
            if (x, y) in ((1, 3), (0, 4), (1, 4), (2, 4), (1, 5)):
                return T(B, 1.0 if (x, y) != (1, 5) else 2.0)   # small cross on the breast
            if y >= 9 and x in (1, 6):
                return T(B, 2.2)                       # piping down the skirt edges
        elif f == "back":
            # cape: blue Quincy cross, lit edges, the cape hangs a little apart
            if (x in (3, 4) and 2 <= y <= 9) or (y == 4 and 1 <= x <= 6):
                return T(B, 1.4 + (0.8 if x == 4 or (y == 4 and x > 4) else 0))
            if x in (0, 7):
                lvl += 0.7 if x == 7 else -0.4
            lvl = creases(px, [2.2, 5.8], lvl) if y >= 6 else lvl
        else:
            if y <= 3:
                lvl += 0.8
            if (f == "right" and x == 0) or (f == "left" and x == 3):
                lvl += 1.2                            # shadow cast by the cape onto the sides
        if y == 11:
            return T(B, 2.0 + FACE_LVL[f])             # blue hem
        return T(W, lvl)
    paint(main, BODY, body)

    def arm(f, x, y, fw, fh):
        if f == "bottom" or y > 9:
            return None
        if f == "top":
            return T(W, 0.6) if x != 1 else T(B, 1.4)
        lvl = 1.3 + FACE_LVL[f] + 0.05 * y
        if y >= 8:
            return T(B, 1.4 + FACE_LVL[f] + (0.9 if y == 9 else 0))   # blue cuff
        if f == "right" and x == 1:
            return T(B, 1.6 + (0.4 if y > 4 else 0))   # piping down the outer sleeve
        if y == 4:
            lvl -= 0.4
        if y == 5:
            lvl += 0.8                                # elbow
        if f == "front":
            lvl = creases(x + 0.5, [2.6 - 0.1 * y], lvl) if y >= 6 else lvl
        return T(W, lvl)
    paint(main, ARM, arm)

    legs = Sprite(64, 32)

    def leg(f, x, y, fw, fh):
        if f == "bottom":
            return None
        if f == "top":
            return T(W, 2)
        px = x + 0.5
        lvl = 1.4 + FACE_LVL[f] + 0.05 * y
        if y >= 9:                                     # white boots with a blue cuff
            if y == 9:
                return T(B, 1.6 + FACE_LVL[f])
            if y == 11:
                return T(B, 3.6 + FACE_LVL[f] * 0.5)   # sole
            return T(W, 0.8 + FACE_LVL[f] + (0.8 if (f == "front" and x == 3) else 0))
        if f == "right" and x == 1:
            return T(B, 1.4 + 0.1 * y)                  # blue piping on the outer seam
        if f == "right" and x == 2:
            lvl -= 0.5
        if f == "front":
            if x == 1:
                lvl -= 0.8                            # pressed crease, lit
            if x == 2:
                lvl += 0.6
            if x == 3:
                lvl += 0.6
        if y == 4 and f in ("front", "back"):
            lvl -= 0.5
        if y == 5 and f in ("front", "back"):
            lvl += 1.0                                # knee creases
        if y == 8:
            lvl += 0.8                                # trouser break over the boot
        return T(W, lvl)
    paint(legs, LEG, leg)

    def waist(f, x, y, fw, fh):
        if f == "top" or y < 7:
            return None
        if f == "bottom":
            return T(W, 3)
        if y == 8:
            return T(B, 2.0 + FACE_LVL[f] + (0.6 if x % 3 == 2 else 0))   # belt
        lvl = 1.4 + FACE_LVL[f] + (0.9 if y == 9 else 0)
        if f == "front":
            lvl = creases(x + 0.5, [2.5, 5.5], lvl) if y >= 10 else lvl
        return T(W, lvl)
    paint(legs, BODY, waist)
    # five-point silver buckle on the belt
    k = {"a": C("ffffff"), "b": T(CORD, 0), "c": T(CORD, 2), "d": T(CORD, 3)}
    fstamp(legs, BODY, "front", ["..cab...", "..cbcd..", "...dd..."], k, y0=7, x0=1)
    return main, legs


def set_bone():
    main = Sprite(64, 32)
    U, Bn = UNDER, BONE

    # helm: bone mask on the face (inner layer), plated bone shell on the hat layer
    def head(f, x, y, fw, fh):
        if f == "bottom":
            return None
        if f == "front":
            if y in (3, 4) and x in (1, 2, 5, 6):
                return BOID if not (y == 3 and x in (2, 5)) else T(U, 4)
            if y == 6 and 1 <= x <= 6:
                return T(Bn, 0.6) if x % 2 else T(Bn, 3.6)      # teeth
            if y == 7 and 1 <= x <= 6:
                return T(Bn, 2.4) if x % 2 else BOID
            if x in (0, 7):
                return T(Bn, 3.0 + 0.1 * y)
            lvl = 1.0 + 0.12 * y + (0.8 if x == 4 and y in (1, 2) else 0)
            if y == 5 and x in (3, 4):
                lvl += 1.8                            # nose ridge shadow
            return T(Bn, lvl)
        return T(U, 2.6 + FACE_LVL[f])
    paint(main, HEAD, head)

    def shell(f, x, y, fw, fh):
        if f == "bottom":
            return None
        if f == "front":
            if y == 0:
                return T(Bn, 0.6 if 2 <= x <= 5 else 1.6)
            if y == 1 and x in (0, 1, 6, 7):
                return T(Bn, 2.2)
            return None
        if f == "top":
            if x in (3, 4):
                return T(Bn, 0.3 if x == 3 else 1.6)    # ridge crest
            return T(Bn, 1.2 + (0.6 if y % 3 == 2 else 0))
        # overlapping plates: each plate lit at its top edge, shadow at its lower edge
        plate = (y + (1 if f == "back" else 0)) % 3
        lvl = 1.4 + FACE_LVL[f] + (-0.8 if plate == 0 else 0.0 if plate == 1 else 1.2)
        if f in ("right", "left") and y >= 6 and ((f == "right" and x <= 1) or (f == "left" and x >= 2)):
            return T(U, 3.0)                           # gap behind the cheek plate
        if (f, x, y) in (("right", 2, 1), ("right", 3, 2), ("left", 5, 4), ("back", 2, 2), ("back", 3, 3)):
            return T(Bn, 4.4)                          # cracks
        return T(Bn, lvl)
    paint(main, HAT, shell)

    # cuirass: sternum + ribs over dark cloth, each rib casting a shadow below it
    def body(f, x, y, fw, fh):
        if f == "bottom":
            return None
        if f == "top":
            return T(Bn, 1.0) if x not in (3, 4) else T(U, 3)
        lvl_u = 2.4 + FACE_LVL[f] + 0.05 * y
        if f in ("front", "back"):
            mid = x in (3, 4)
            if mid and y <= 9:
                return T(Bn, (0.8 if x == 3 else 2.0) + (1.4 if y % 3 == 2 else 0) + FACE_LVL[f] * 0.6)  # sternum / spine
            if y in (1, 3, 5, 7) and y <= 7:
                span = {1: 3, 3: 3, 5: 2, 7: 2}[y]
                dx = (2 - x) if x < 4 else (x - 5)
                if dx < span:
                    return T(Bn, 1.0 + 0.3 * dx + FACE_LVL[f] * 0.8 + (0.3 if x > 4 else 0))
            if y in (2, 4, 6, 8):
                above = {2: 3, 4: 3, 6: 2, 8: 2}[y]
                dx = (2 - x) if x < 4 else (x - 5)
                if dx < above:
                    return T(U, 4.2)                    # rib shadow
            if y >= 10:
                return T(LEATH, 2.0 + FACE_LVL[f] + (1.0 if y == 11 else 0))   # belt
            return T(U, lvl_u)
        # sides: ribs wrap round
        if y in (1, 3, 5, 7):
            return T(Bn, 2.0 + FACE_LVL[f])
        if y in (2, 4, 6, 8):
            return T(U, 4.2)
        if y >= 10:
            return T(LEATH, 2.3 + FACE_LVL[f] + (1.0 if y == 11 else 0))
        return T(U, lvl_u)
    paint(main, BODY, body)

    def arm(f, x, y, fw, fh):
        if f == "bottom" or y > 10:
            return None
        if f == "top":
            return T(Bn, 0.4 if x < 3 else 1.2)
        if y <= 3:                                     # layered pauldron
            if y == 2:
                return T(Bn, 0.6 + FACE_LVL[f])
            if y == 3:
                return T(Bn, 3.0 + FACE_LVL[f])
            return T(Bn, 1.4 + FACE_LVL[f] + (0.4 if y == 1 else 0))
        if y == 4:
            return T(U, 4.4)                           # pauldron shadow
        if 7 <= y <= 9:                                 # bracer
            if y == 7:
                return T(Bn, 0.8 + FACE_LVL[f])
            if f == "front" and x == 1 and y == 8:
                return T(LEATH, 1)                     # lashing knot
            return T(Bn, 1.8 + FACE_LVL[f] + (1.2 if y == 9 else 0))
        if y == 10:
            return T(LEATH, 2.5 + FACE_LVL[f])
        return T(U, 2.3 + FACE_LVL[f] + (0.6 if y == 6 else 0))
    paint(main, ARM, arm)
    bone_sabatons(main)

    # greaves: dark cloth, thigh plate, knee cap, two shin plates, lashings
    legs = Sprite(64, 32)

    def leg(f, x, y, fw, fh):
        if f == "bottom":
            return None
        if f == "top":
            return T(U, 3)
        lvl_u = 2.4 + FACE_LVL[f] + 0.05 * y
        if f in ("front", "right"):
            edge_in = 3 if f == "front" else 0
            if y <= 2:                                  # thigh plate
                if x == edge_in:
                    return T(U, lvl_u)
                return T(Bn, 1.0 + 0.5 * y + FACE_LVL[f] + (0.5 if x == 2 else 0))
            if y == 3:
                return T(LEATH, 1.8 + FACE_LVL[f] + (0 if x % 2 else 0.8))     # strap
            if 4 <= y <= 5:                             # knee cap, rounded
                if f == "front":
                    row = ["1001", "2112"][y - 4]
                    return T(Bn, int(row[x]) + 0.4 * (x == 3))
                return T(Bn, 1.8 + (y - 4) * 0.8) if x >= 2 else T(U, lvl_u)
            if y == 6:
                return T(U, 4.4)                        # knee shadow
            if 7 <= y <= 10:                            # overlapping shin plates
                if f == "front" and (x, y) == (1, 8):
                    return T(Bn, 0.0)                   # rivet
                if (x, y) in ((3, 7), (0, 10)) and f == "front":
                    return T(U, 3.4)                    # chipped corner
                k = (y - 7) % 2
                return T(Bn, (0.8 if k == 0 else 1.8) + FACE_LVL[f] + (1.4 if y == 9 else 0)
                         + (0.4 if x == 3 and f == "front" else 0))
            return T(U, lvl_u + 0.6)
        # inner side and back: cloth with the straps
        if y == 3 or y == 8:
            return T(LEATH, 2.6 + FACE_LVL[f] * 0.6)
        if y == 11:
            return None
        lvl = lvl_u + (0.6 if y == 6 else 0)
        lvl = creases(x + 0.5, [2.0], lvl) if f == "back" and y >= 4 else lvl
        return T(U, lvl)
    paint(legs, LEG, leg)
    # crack lines on the thigh plates
    fput(legs, LEG, "front", 1, 1, T(Bn, 4.0))
    fput(legs, LEG, "front", 2, 2, T(Bn, 4.4))
    fput(legs, LEG, "right", 2, 0, T(Bn, 4.0))

    def waist(f, x, y, fw, fh):
        if f == "top" or y < 7:
            return None
        if f == "bottom":
            return T(U, 3)
        if y == 7:
            return T(LEATH, 1.6 + FACE_LVL[f] + (0.8 if x % 3 == 0 else 0))  # belt
        if f in ("front", "right", "left"):            # faulds: plates hanging from the belt
            seg = x % 3 if f == "front" else (x + 1) % 3
            if seg == 2 and f == "front":
                return T(U, 4.0)
            return T(Bn, 0.8 + 0.4 * (y - 8) + FACE_LVL[f] + (0.6 if seg == 1 else 0) + (1.2 if y == 11 else 0))
        return T(U, 2.6 + FACE_LVL[f])
    paint(legs, BODY, waist)
    return main, legs


def set_onmitsu():
    main = Sprite(64, 32)
    N = NINJA

    def head(f, x, y, fw, fh):                        # face mask over the lower face
        if f == "bottom":
            return None
        if f == "front":
            if y <= 2:
                return T(N, 2.4 + (0.8 if y == 2 else 0))
            if y in (3, 4) and 1 <= x <= 6:
                return None
            if y in (3, 4):
                return T(N, 3.4)
            lvl = 2.0 + (0.8 if y == 5 else 0) + 0.2 * (y - 5)
            if y == 6 and x in (3, 4):
                lvl -= 0.8                            # mask stretched over the nose
            return T(N, lvl)
        return T(N, 2.6 + FACE_LVL[f])
    paint(main, HEAD, head)

    def hood(f, x, y, fw, fh):
        if f == "bottom":
            return None
        if f == "front":
            if y == 0 or (x in (0, 7) and y <= 5):
                return T(N, 1.6 + (0.6 if y > 0 else 0))
            return None
        lvl = 2.0 + FACE_LVL[f] + 0.1 * y
        if f == "back" and y >= 4 and x in (3, 4):
            return T(N, 3.6 if x == 4 else 2.6)          # knot tails of the hood tie
        if f == "back" and y == 3:
            return T(N, 1.2 if 2 <= x <= 5 else 3.0)    # the tie band
        if f in ("right", "left") and y == 3:
            return T(N, 1.6)
        if f == "top":
            lvl = 1.4 + (0.6 if x in (3, 4) else 0)
        return T(N, lvl)
    paint(main, HAT, hood)

    def body(f, x, y, fw, fh):
        if f == "bottom":
            return None
        if f == "top":
            return T(N, 1.6) if not (3 <= x <= 4 and y >= 2) else None
        if f == "back" and 2 <= y <= 7 and 1 <= x <= 6:
            if (y == 2 and x in (1, 6)) or (y == 7 and x in (1, 6)):
                return T(N, 2.4)
            return None                                # backless (Soi Fon's cut)
        lvl = 2.2 + FACE_LVL[f] + 0.05 * y
        px = x + 0.5
        if 8 <= y <= 10:                               # gold obi
            if f == "back" and 2 <= x <= 5 and y in (8, 9, 10):
                bow = ["acca", "bddb", "c..c"][y - 8]
                ch = bow[x - 2]
                return {"a": T(YELLOW, 0), "b": T(YELLOW, 1), "c": T(YELLOW, 2), "d": T(YELLOW, 4)}.get(ch, T(YELLOW, 3))
            return T(YELLOW, 1.0 + (y - 8) * 0.9 + FACE_LVL[f])
        if y == 11:
            return T(N, 3.2 + FACE_LVL[f])
        if f == "front":
            # crossed neckline, left over right, no shitagi
            d1 = px - (5.4 - 0.65 * (y + 0.5))
            if y <= 1 and 3 <= x <= 4:
                return None
            if 0 <= d1 < 1.0:
                return T(N, 1.0)
            if -1.0 < d1 < 0:
                lvl += 1.3
            if y == 7:
                lvl += 0.9
        else:
            if y <= 2:
                lvl += 0.8
        return T(N, lvl)
    paint(main, BODY, body)

    def arm(f, x, y, fw, fh):                          # bare shoulders, bound forearm sleeves
        if f == "bottom" or y < 4 or y > 9:
            return None
        if f == "top":
            return None
        if y == 4:
            return T(N, 1.2 + FACE_LVL[f])             # top edge of the arm wrap
        lvl = 2.3 + FACE_LVL[f]
        if (x + y) % 3 == 0:
            lvl += 1.0                                # spiral wrap seams
        if y == 9:
            lvl -= 0.5
        return T(N, lvl)
    paint(main, ARM, arm)
    tabi_boots(main, N)

    legs = Sprite(64, 32)

    def leg(f, x, y, fw, fh):                          # tight wraps, crossed binding on the shins
        if f == "bottom":
            return None
        if f == "top":
            return T(N, 3)
        if y > 10:
            return None
        if f == "right" and y <= 2 and 1 <= x <= 2 + (1 if y == 0 else 0) - (1 if y == 2 else 0):
            return None                                # bare-hip cut-out
        lvl = 2.2 + FACE_LVL[f] + 0.05 * y
        if y in (1, 3) or y == 10:
            lvl += 0.8                                # edges of the wrap turns
        if y == 4:
            lvl -= 0.7                                # knee
        if 6 <= y <= 9 and f == "front":
            # crossed binding cord: one X down the shin
            row = ["c..c", ".cd.", ".dc.", "c..d"][y - 6]
            if row[x] != ".":
                return T(CORD, 2.2 if row[x] == "c" else 3.2)
        if 6 <= y <= 9 and f in ("right", "left", "back") and y in (6, 9):
            return T(CORD, 2.4 + FACE_LVL[f])         # the cord wraps round
        return T(N, lvl)
    paint(legs, LEG, leg)

    def waist(f, x, y, fw, fh):
        if f == "top" or y < 7:
            return None
        if f == "bottom":
            return T(N, 3)
        if f in ("right", "left") and y >= 10 and 1 <= x <= 2:
            return None                                # hip cut-out continues
        if y in (7, 8):
            return T(YELLOW, 1.2 + (y - 7) + FACE_LVL[f])   # under-sash
        lvl = 2.2 + FACE_LVL[f] + (1.0 if y == 9 else 0)
        return T(N, lvl)
    paint(legs, BODY, waist)
    # gold sash ends hanging down the front of the right hip
    k = {"a": T(YELLOW, 0), "b": T(YELLOW, 1), "c": T(YELLOW, 2), "d": T(YELLOW, 3), "e": T(YELLOW, 4)}
    fstamp(legs, BODY, "front", ["bc", "bd", "cd"], k, y0=9, x0=0)
    fstamp(legs, LEG, "front", ["bd", "cd", "d_", "e."], k, y0=0, x0=0)
    return main, legs


YELLOW = ramp("fff0a0", "f6cc48", "d8a224", "a87414", "744c0c", "463006")   # Onmitsukido gold sash


def set_adjuchas():
    main = Sprite(64, 32)
    H = HIDE

    def hide(gx, gy, f, y, base=2.2):
        n = smooth_noise(gx, gy, 2.6, 3)
        lvl = base + FACE_LVL[f] + 0.05 * y + (-0.9 if n > 0.68 else 0.9 if n < 0.3 else 0)
        return T(H, lvl)

    def gfx(box, f, x, y):
        fx, fy, fw, fh = faces(box)[f]
        return fx + x, fy + y

    # mask: the face plate on the inner head layer, horns/crest on the hat layer
    def head(f, x, y, fw, fh):
        if f == "bottom":
            return None
        if f == "front":
            if y in (3, 4) and x in (1, 2, 5, 6):
                return T(RED, 1.6) if (y == 4 and x in (1, 6)) or (y == 3 and x in (2, 5)) else BOID
            if y == 5 and x in (1, 6):
                return T(RED, 2.4)                      # red tear marks
            if y == 7 and 1 <= x <= 6:
                return T(MASKB, 0.6) if x % 2 else BOID   # jagged teeth
            if y == 6 and x in (0, 7):
                return T(MASKB, 3.4)
            lvl = 1.0 + 0.12 * y + (1.2 if x in (0, 7) else 0) + (0.8 if (x, y) in ((3, 2), (4, 2)) else 0)
            return T(MASKB, lvl)
        gx, gy = gfx(HEAD, f, x, y)
        return hide(gx, gy, f, y, 2.4)
    paint(main, HEAD, head)

    def crest(f, x, y, fw, fh):
        if f in ("bottom", "front"):
            if f == "front" and y == 0 and x in (0, 1, 6, 7):
                return T(MASKB, 1.0 if x in (0, 7) else 2.4)   # horn roots
            return None
        if f == "top":
            if x in (0, 7) and y >= 4:
                return T(MASKB, 1.0)
            return None
        if f in ("right", "left") and y <= 2:
            hx = 3 - y if f == "right" else y
            if x == hx:
                return T(MASKB, 0.8 + y * 0.6)          # horn sweeping back
            return None
        return None
    paint(main, HAT, crest)

    # mantle: hide over the shoulders and body, bone collar plates, fur trim
    def body(f, x, y, fw, fh):
        if f == "bottom":
            return None
        gx, gy = gfx(BODY, f, x, y)
        if f == "top":
            return T(MASKB, 1.0 if x % 2 else 2.2)
        if y == 0:
            return T(MASKB, 0.8 + (1.4 if x % 2 else 0) + FACE_LVL[f])   # bone collar spikes
        if y == 1:
            return T(MASKB, 3.0 + FACE_LVL[f] * 0.5) if x % 2 == 0 else T(H, 4)
        if y >= 10:
            if (x * 5 + y + (3 if f == "back" else 0)) % 4 == 0 and y == 11:
                return None                            # ragged fur hem
            return T(H, 1.0 + FACE_LVL[f] + (0.8 if (x + y) % 2 else 0))
        if f == "front" and 4 <= y <= 6 and 3 <= x <= 4:
            return BOID if y == 5 else T(H, 4.6)         # Hollow hole, shadowed rim
        return hide(gx, gy, f, y)
    paint(main, BODY, body)

    def arm(f, x, y, fw, fh):
        if f == "bottom" or y > 9:
            return None
        gx, gy = gfx(ARM, f, x, y)
        if f == "top":
            return T(MASKB, 1.0)
        if y <= 1:                                     # bone shoulder plate
            return T(MASKB, 0.8 + y * 1.6 + FACE_LVL[f])
        if y == 2:
            return T(H, 4.6)
        if y == 9:
            if (x + (1 if f in ("back", "left") else 0)) % 2 == 0:
                return None                            # ragged cuff
            return T(H, 1.2 + FACE_LVL[f])
        return hide(gx, gy, f, y)
    paint(main, ARM, arm)
    claws(main)

    legs = Sprite(64, 32)

    def leg(f, x, y, fw, fh):
        if f == "bottom":
            return None
        if f == "top":
            return T(H, 3)
        gx, gy = gfx(LEG, f, x, y)
        if y >= 9:                                      # ragged fur hem with light tips
            notch = (x * 3 + y + {"front": 0, "right": 1, "left": 2, "back": 3}[f]) % 4
            if y == 11 or (y == 10 and notch == 0):
                return None
            return T(H, 0.8 + FACE_LVL[f] + (0.9 if (x + y) % 2 else 0))
        if f in ("front", "right") and 4 <= y <= 6:     # bone knee plate
            if f == "front":
                row = ["2112", "1001", "3223"][y - 4]
                return T(MASKB, int(row[x]) + (0.5 if x == 3 else 0))
            if x >= 2:
                return T(MASKB, 2.0 + (y - 4) * 0.7)
        if f in ("front", "right") and y == 7:
            return T(H, 4.6) if (f == "front" or x >= 2) else hide(gx, gy, f, y)
        return hide(gx, gy, f, y)
    paint(legs, LEG, leg)

    def waist(f, x, y, fw, fh):
        if f == "top" or y < 7:
            return None
        if f == "bottom":
            return T(H, 3)
        gx, gy = gfx(BODY, f, x, y)
        if y == 7:
            return T(MASKB, 1.0 + FACE_LVL[f] + (1.2 if x % 3 == 2 else 0))  # bone girdle
        if y == 8:
            return T(H, 4.4)
        return hide(gx, gy, f, y)
    paint(legs, BODY, waist)
    return main, legs


def set_menos():
    """Menos cloak (chest only): heavy black cloak with broad drapes, bone-spike collar,
    tattered hem and cuffs."""
    main = Sprite(64, 32)
    K = BLACK

    def body(f, x, y, fw, fh):
        if f == "bottom":
            return None
        if f == "top":
            return T(MASKB, 1.0) if (x + y) % 2 == 0 else T(MASKB, 2.6)
        px = x + 0.5
        if y == 0:
            return T(MASKB, 0.8 + (1.6 if x % 2 else 0) + FACE_LVL[f] * 0.6)   # collar spikes
        if y == 1:
            return T(MASKB, 2.4 + FACE_LVL[f] * 0.6) if x % 2 == 0 else T(K, 4.6)
        if y == 2:
            return T(K, 4.6)                           # shadow under the collar
        lvl = 2.4 + FACE_LVL[f] + 0.06 * y
        if f in ("front", "back"):
            # broad drapes: two big folds per face
            ph = (px + (0.0 if f == "front" else 1.0)) % 4.0
            lvl += [-0.8, -0.2, 0.4, 1.2][int(ph)]
        else:
            lvl += 0.4 if x in (1, 2) else -0.2
        if y >= 10:
            gx = {"right": 0, "front": 4, "left": 12, "back": 16}[f] + x
            cut = (gx * 7) % 5
            if (y == 11 and cut < 3) or (y == 10 and cut == 0):
                return None                            # tattered hem
            lvl += 0.6
        return T(K, lvl)
    paint(main, BODY, body)

    def arm(f, x, y, fw, fh):
        if f == "bottom":
            return None
        if f == "top":
            return T(MASKB, 1.4)
        if y == 0:
            return T(MASKB, 1.2 + FACE_LVL[f])
        lvl = 2.4 + FACE_LVL[f] + 0.06 * y
        ph = (x + y // 4) % 4
        lvl += [-0.7, 0, 0.6, 0.2][ph]
        if y >= 9:
            gx = {"right": 0, "front": 4, "left": 8, "back": 12}[f] + x
            cut = (gx * 5 + 1) % 4
            if (y >= 11 and cut != 1) or (y == 10 and cut == 0) or y > 11:
                return None                            # ragged sleeve end
            lvl += 0.6
        return T(K, lvl)
    paint(main, ARM, arm)
    return main, None


# ============================================================================ registry
SETS = {   # asset: (painter, slots that render it)
    "shihakusho": (set_shihakusho, ("chest", "legs", "feet")),
    "quincy_uniform": (set_quincy, ("head", "chest", "legs")),
    "captains_haori": (set_haori, ("chest",)),
    "royal_guard_robes": (set_royal, ("chest", "legs", "feet")),
    "arrancar_uniform": (set_arrancar, ("chest", "legs")),
    "academy_uniform": (set_academy, ("chest", "legs")),
    "hollow_bone": (set_bone, ("head", "chest", "legs", "feet")),
    "onmitsukido": (set_onmitsu, ("head", "chest", "legs", "feet")),
    "kido_corps": (set_kido, ("head", "chest", "legs")),
    "adjuchas_hide": (set_adjuchas, ("head", "chest", "legs", "feet")),
    "menos_cloak": (set_menos, ("chest",)),
}


def save_set(name):
    main, legs = SETS[name][0]()
    main.save(os.path.join(EQUIP, "humanoid", name + ".png"))
    if legs is not None:
        legs.save(os.path.join(EQUIP, "humanoid_leggings", name + ".png"))
    return main, legs


# ============================================================================ inventory icons (32x32)
OUT = C("08080c")
sys.path.insert(0, HERE)
import refresh as R  # noqa: E402

# Refresh (STYLE.md): the icons draw on soft ramps (close, even steps, hue-shifted) made from the layer palettes,
# and each part is outlined in its own ink. The worn layers keep the palettes above; while an icon is drawn the
# palette names point at their soft versions (_soft_icon).
_PAL_NAMES = ("BLACK", "NINJA", "WHITE", "STRAW", "QBLUE", "ABLUE", "VIOL", "GOLD", "BONE", "UNDER", "LEATH",
              "HIDE", "RED", "CORD", "LACQ", "MASKB", "YELLOW")
_SPREAD = {"WHITE": 0.22, "BONE": 0.24, "MASKB": 0.24, "CORD": 0.34, "BLACK": 0.45, "NINJA": 0.45, "LACQ": 0.45}


def _soft6(r, spread):
    """Light-first 6-shade soft ramp around the middle of a light-first 6-shade palette."""
    return list(reversed(R.soft_ramp(r[2], 6, spread, at=3)))


def _soft_icon(fn):
    def wrapped():
        g = globals()
        saved = {k: g[k] for k in _PAL_NAMES}
        try:
            for k in _PAL_NAMES:
                g[k] = _soft6(saved[k], _SPREAD.get(k, 0.38))
            return fn()
        finally:
            g.update(saved)
    wrapped.__name__ = fn.__name__
    wrapped.__doc__ = fn.__doc__
    return wrapped


def _ink(s):
    g = globals()
    R.finish_item(s, *[g[k] for k in _PAL_NAMES])
    return s


def hakama_icon(M, H, base=2.2, trim=None, knot="front", stripe=None, profile=None, after=None, bot=27):
    """Front view of a hakama: himo band with knot, 5 pleats fanning from the waist, split legs, heavy hem.
    profile(t) -> half width at height t (0 waist .. 1 hem) gives each set its own silhouette; after(s) draws
    what stands outside it (ties, sash tails, a front board)."""
    s = Sprite(32)
    top = 6
    cx = 15.5
    profile = profile or (lambda t: 7.5 + 4.5 * t)
    shape = set()
    for y in range(top, bot + 1):
        t = (y - top) / float(bot - top)
        half = profile(t)
        for x in range(32):
            if abs(x + 0.5 - cx) <= half:
                shape.add((x, y))
    # gap between the legs
    for y in range(15, bot + 1):
        w = 0.6 + (y - 15) * 0.16
        for x in range(32):
            if abs(x + 0.5 - cx - 0.0) < w:
                shape.discard((x, y))
    for (x, y) in shape:
        t = (y - top) / float(bot - top)
        u = (x + 0.5 - cx) / profile(t)                 # -1..1 across
        lvl = base + 0.03 * (y - top)
        # 5 pleat creases fanning out from the waist
        cs = [-0.62, -0.28, 0.06, 0.38, 0.7]
        for c in cs:
            cpos = c * (0.55 + 0.45 * t)
            d = (u - cpos) * profile(t)
            if abs(d) < 0.5:
                lvl += 1.8
                break
            if -1.5 < d <= -0.5:
                lvl -= 0.9
                break
            if 0.5 <= d < 1.5:
                lvl += 0.4
                break
        if u > 0.75:
            lvl += 0.6
        if y >= bot - 1:
            lvl += 1.2 if y == bot else -0.4
        s.put(x, y, T(M, lvl))
        if trim is not None and y == bot:
            s.put(x, y, T(trim, 2 + (0.8 if u > 0.4 else 0)))
    # himo band and knot
    for x in range(8, 24):
        s.put(x, 5, T(H, 0.8))
        s.put(x, 6, T(H, 1.8))
        s.put(x, 7, T(H, 3.0))
    for x in range(8, 24):
        s.put(x, 8, T(M, base + 2.0))
    if knot == "front":
        s.stamp(["kabk", "abcb", "kcdk", ".cdk", ".dk.", ".ek."],
                {"a": T(H, 0), "b": T(H, 1), "c": T(H, 2), "d": T(H, 3), "e": T(H, 4), "k": T(M, base + 2.8)}, 14, 4)
    elif knot == "side":
        s.stamp(["ab", "bc", "bc", "cd", "c.", "d."],
                {"a": T(H, 0), "b": T(H, 1), "c": T(H, 2), "d": T(H, 3)}, 8, 5)
    if stripe is not None:
        stripe(s)
    if after is not None:
        after(s)
    _ink(s)
    return s


def _ties(side_x, length, ramp_, dx=-1):
    """Two cloth ties hanging from a bow at (side_x, 7), drifting outward."""
    def draw(s):
        for k, off in enumerate((0, 2)):
            for i in range(length - k * 3):
                x = side_x + dx * (off + i // 4)
                y = 8 + i
                s.put(x, y, T(ramp_, 1.0 + (i / max(1, length)) * 2.4))
                s.put(x - dx, y, T(ramp_, 2.6 + (i / max(1, length)) * 2.0)) if not s.has(x - dx, y) else None
        s.stamp(["ab", "bc"], {"a": T(ramp_, 0), "b": T(ramp_, 1), "c": T(ramp_, 3)}, side_x - 1, 5)
    return draw


def _sash_tails(s):
    """The Kido sash: a broad white band whose two tails fly out past the hips to either side."""
    for side in (-1, 1):
        for i in range(9):
            x0 = 15.5 + side * (8 + i)
            for w in range(3):
                y = 7 + i // 2 + w
                s.put(int(x0), y, T(WHITE, 0.6 + w * 0.9 + (1.0 if side > 0 else 0)))
        s.put(int(15.5 + side * 16), 12, T(VIOL, 1.4))


def _koshi_ita(s):
    """The Royal Guard hakama's stiff gold back-board, standing up above the waist band."""
    for y in range(1, 5):
        half = 3 + (4 - y) * 0.6
        for x in range(32):
            if abs(x + 0.5 - 15.5) <= half:
                s.put(x, y, T(GOLD, 0.4 + (y - 1) * 0.55 + (0.8 if x > 15 else 0)))
    s.put(15, 2, T(VIOL, 1.0))
    s.put(16, 2, T(VIOL, 2.0))


def trousers_icon():
    """Quincy trousers: tailored white legs, blue outer piping, star buckle, blue-cuffed boots."""
    s = Sprite(32)
    W, B = WHITE, QBLUE
    for y in range(5, 28):
        for x in range(8, 24):
            if y >= 12 and 15 <= x <= 16:
                continue
            leg_x = x - 8 if x < 16 else 23 - x            # 0 outer .. 7 inner
            lvl = 1.3 + 0.03 * y
            if leg_x == 3:
                lvl -= 0.8                               # pressed crease, lit
            if leg_x == 4:
                lvl += 0.7
            if leg_x == 7:
                lvl += 0.8
            if y in (16, 17):
                lvl += 0.8 if y == 17 else -0.4         # knee crease
            if x >= 16:
                lvl += 0.3
            c = T(W, lvl)
            if leg_x == 0:
                c = T(B, 1.6)
            if y >= 23:
                c = T(B, 1.6 + (0.6 if x >= 16 else 0)) if y == 23 else T(W, 0.8 + (0.8 if x >= 16 else 0))
            if y == 27:
                c = T(B, 3.6)
            s.put(x, y, c)
    for x in range(8, 24):
        s.put(x, 5, T(B, 1.4))
        s.put(x, 6, T(B, 2.6))
    s.stamp(["..a..", ".abc.", "abbcd", ".c.d."], {"a": C("ffffff"), "b": T(CORD, 1), "c": T(CORD, 2), "d": T(CORD, 4)},
            13, 4)
    _ink(s)
    return s


def greaves_icon():
    s = Sprite(32)
    for lx in (8, 17):
        flip = lx > 16
        for y in range(5, 28):
            for i in range(7):
                x = lx + i
                o = (6 - i) if flip else i                 # 0 = outer side
                c = T(UNDER, 2.6 + (0.6 if flip else 0))
                if y <= 10:
                    c = T(BONE, 1.0 + 0.3 * (y - 5) + (0.8 if o >= 5 else 0) + (0.5 if flip else 0))
                elif y == 11:
                    c = T(LEATH, 1.8 + (i % 2))
                elif 12 <= y <= 15:
                    r = ((y - 12) ** 2 + (o - 3) ** 2)
                    c = T(BONE, (0.3 if r < 3 else 1.2 if r < 7 else 2.4) + (0.5 if flip else 0)) if r < 11 else c
                elif y == 16:
                    c = T(UNDER, 4.4)
                elif 17 <= y <= 25:
                    k = (y - 17) % 4
                    c = T(BONE, [0.6, 1.2, 1.8, 3.6][k] + (0.5 if flip else 0) + (0.6 if o >= 5 else 0))
                elif y >= 26:
                    c = T(LEATH, 2.2 + (y - 26))
                s.put(x, y, c)
    # cracks, rivets, chipped edge
    for p in ((10, 7), (11, 8), (11, 9), (20, 19), (21, 20)):
        s.put(p[0], p[1], T(BONE, 4.4))
    for p in ((9, 18), (22, 22)):
        s.put(p[0], p[1], C("ffffff"))
    s.put(14, 17, None)
    s.put(17, 21, None)
    for x in range(8, 24):
        s.put(x, 4, T(LEATH, 1.6 + (x % 2)))
    _ink(s)
    return s


def wraps_icon():
    """Onmitsukido leggings: tight black wraps, crossed grey binding, gold sash ends."""
    s = Sprite(32)
    N = NINJA
    for lx in (9, 17):
        flip = lx > 16
        for y in range(6, 28):
            for i in range(6):
                x = lx + i
                o = (5 - i) if flip else i
                if y <= 8 and o <= 1 and not flip:
                    continue                            # bare-hip cut-out
                lvl = 2.2 + (0.5 if flip else 0) + (0.9 if (y + (i // 3)) % 3 == 0 else 0)
                if o == 5:
                    lvl += 0.6
                c = T(N, lvl)
                if 15 <= y <= 25:
                    yy = (y - 15) % 5
                    a, b = yy, 5 - yy
                    if o in (a, b) or (o in (a + 1,) and yy < 2):
                        c = T(CORD, 2.0 + (0.6 if flip else 0))
                s.put(x, y, c)
    for x in range(9, 23):
        s.put(x, 5, T(YELLOW, 1))
        s.put(x, 6, T(YELLOW, 2.6))
    s.stamp(["ab", "bc", "bc", "cd", "c.", "d."],
            {"a": T(YELLOW, 0), "b": T(YELLOW, 1), "c": T(YELLOW, 2), "d": T(YELLOW, 3)}, 10, 7)
    _ink(s)
    return s


def hide_leggings_icon():
    s = Sprite(32)
    for lx in (8, 17):
        flip = lx > 16
        for y in range(5, 28):
            for i in range(7):
                x = lx + i
                o = (6 - i) if flip else i
                n = smooth_noise(x, y, 2.6, 7)
                lvl = 2.2 + (0.5 if flip else 0) + (-0.9 if n > 0.68 else 0.9 if n < 0.3 else 0) + (0.7 if o >= 5 else 0)
                c = T(HIDE, lvl)
                if 12 <= y <= 15:
                    r = (y - 13) ** 2 + (o - 3) ** 2
                    if r < 8:
                        c = T(MASKB, 0.5 if r < 2 else 1.4 if r < 5 else 2.6)
                if y >= 23:
                    notch = (x * 3 + y) % 4
                    if y >= 26 and notch != 1 or (y == 25 and notch == 0):
                        continue
                    c = T(HIDE, 0.6 + ((x + y) % 2) * 0.9)
                s.put(x, y, c)
    for x in range(8, 24):
        s.put(x, 4, T(MASKB, 1.0 if x % 3 else 2.6))
        s.put(x, 5, T(HIDE, 4.4))
    _ink(s)
    return s


def _sole_shape(cx, cy, rx=4.6, ry=11.0, tilt=0.0):
    pts = set()
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 3), int(cx + rx + 4)):
            dy = (y + 0.5 - cy) / ry
            # a little wider at the toe than at the heel, tilted
            w = rx * (1.0 - 0.18 * max(0.0, dy))
            dx = (x + 0.5 - cx - tilt * (y + 0.5 - cy))
            if dy * dy + (dx / w) ** 2 <= 1.0:
                pts.add((x, y))
    return pts


def _sandal_top(s, cx, cy, top, side, tilt=0.0, weave=False):
    """A sandal sole seen from above at a slant: platform side visible below the top."""
    shape = _sole_shape(cx, cy, tilt=tilt)
    for (x, y) in shape:
        s.put(x, y + 2, T(side, 3.0))
        s.put(x, y + 1, T(side, 1.8))
    for (x, y) in shape:
        edge = (x - 1, y) not in shape or (x, y - 1) not in shape
        edge2 = (x + 1, y) not in shape or (x, y + 1) not in shape
        lvl = 1.2 + (0.0 if not edge else -0.8) + (0.9 if edge2 else 0)
        if weave:
            lvl += 0.6 if (y % 2 == 0) else 0
        s.put(x, y, T(top, lvl))
    return shape


# ---------------------------------------------------------------- footwear icons (shared side-view boot)
# Every footwear icon is a pair of boots in side view facing right, like the vanilla boots icon: the back
# boot up and to the right, one tone darker, the front boot below-left. Both are built on BOOT_ROWS so the
# silhouettes line up across the sets; each set then paints its own materials and details over them.
BOOT_ROWS = {0: (2, 8), 1: (2, 8), 2: (2, 8), 3: (2, 8), 4: (2, 8), 5: (2, 8), 6: (2, 9),
             7: (2, 10), 8: (2, 12), 9: (1, 14), 10: (1, 15), 11: (1, 16), 12: (1, 17), 13: (1, 17)}
BOOT_PAIR = ((12, 1, 0.7), (1, 13, 0.0))       # (ox, oy, extra shade) back boot first


def boot_parts(ox, oy, top=0):
    """Pixel sets of one boot at (ox, oy): shaft (leg tube), foot (ankle to toe), toe (front cap),
    heel (back corner) and sole (one row under the foot)."""
    shaft, foot = set(), set()
    for y, (a, b) in BOOT_ROWS.items():
        if y < top:
            continue
        for x in range(a, b + 1):
            (shaft if y <= 6 else foot).add((ox + x, oy + y))
    toe = {(x, y) for (x, y) in foot if x - ox >= 13}
    heel = {(x, y) for (x, y) in foot if x - ox <= 3 and y - oy >= 11}
    sole = {(ox + x, oy + 14) for x in range(0, 18)}
    return {"shaft": shaft, "foot": foot, "toe": toe, "heel": heel, "sole": sole, "all": shaft | foot}


def shade_part(s, shape, m, base, spread=1.3, rim=True):
    """Ramp m over a pixel set: soft top-left light, lit top-left rim, dark bottom-right rim."""
    shape = set(shape)
    if not shape:
        return
    xs = [p[0] for p in shape]
    ys = [p[1] for p in shape]
    cx, cy = (min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0
    r = max(2.0, (max(xs) - min(xs) + max(ys) - min(ys)) / 4.0)
    for (x, y) in shape:
        lvl = base + ((x - cx) + (y - cy)) / (r * 1.414) * spread
        if rim:
            if (x + 1, y) not in shape or (x, y + 1) not in shape:
                lvl += 1.0
            elif (x - 1, y) not in shape or (x, y - 1) not in shape:
                lvl -= 1.0
        s.put(x, y, T(m, lvl))


def _pair(paint):
    s = Sprite(32)
    for ox, oy, d in BOOT_PAIR:
        paint(s, ox, oy, d)
    _ink(s)
    return s


def _tabi_sock(s, ox, oy, d, top, m=WHITE, base=1.0, clasps=False):
    """A split-toe tabi sock: the shaft to `top`, a notch between the big toe and the rest."""
    p = boot_parts(ox, oy, top)
    shade_part(s, p["shaft"], m, base + d)
    shade_part(s, p["foot"], m, base + 0.4 + d)
    for y in range(oy + 11, oy + 14):                         # the split between big toe and the rest
        s.put(ox + 14, y, T(m, 3.6 + d))
    s.put(ox + 15, oy + 10, T(m, 0.0 + d))
    for y in range(top, 9):                                   # kohaze clasp line up the back of the ankle
        if clasps and (y - top) % 2 == 1:
            s.put(ox + 2, oy + y, T(GOLD, 1.0 + d))
    return p


def waraji_icon():
    """Shihakusho waraji: white tabi socks on thick straw sandals, dark cord thong over the instep and
    tied twice round the ankle."""
    def paint(s, ox, oy, d):
        p = _tabi_sock(s, ox, oy, d, top=3)
        for x in range(ox, ox + 18):                         # woven straw sole, two rows
            s.put(x, oy + 14, T(STRAW, 0.6 + d + (0.9 if x % 2 else 0)))
            s.put(x, oy + 15, T(STRAW, 3.0 + d + (0.6 if x % 2 == 0 else 0)))
        cord = T(BLACK, 3.0)
        for (x, y) in line_pts(ox + 14, oy + 13, ox + 9, oy + 8) + line_pts(ox + 9, oy + 8, ox + 4, oy + 13):
            s.put(x, y, cord)                                 # thong from the toes up over the instep, back to the heel
        for x in range(ox + 1, ox + 9):
            s.put(x, oy + 6, cord)                            # ankle ties
            if x % 2 == 0:
                s.put(x, oy + 7, T(BLACK, 1.6))
        s.put(ox + 9, oy + 6, T(BLACK, 1.0))                  # knot
        s.put(ox + 10, oy + 7, cord)
    return _pair(paint)


def zori_icon():
    """Royal Guard zori: white tabi on a tall black-lacquer platform edged in gold, violet hanao thong."""
    def paint(s, ox, oy, d):
        _tabi_sock(s, ox, oy - 1, d, top=3)
        for x in range(ox, ox + 18):
            s.put(x, oy + 13, T(GOLD, 0.6 + d + (0.8 if x > ox + 12 else 0)))   # gold edge under the sock
            s.put(x, oy + 14, T(LACQ, 1.0 + d))
            s.put(x, oy + 15, T(LACQ, 2.6 + d))
        for x in range(ox + 1, ox + 17, 4):
            s.put(x, oy + 14, T(GOLD, 2.0 + d))               # gold studs on the lacquer
        for (x, y) in line_pts(ox + 14, oy + 11, ox + 10, oy + 6) + line_pts(ox + 10, oy + 6, ox + 5, oy + 12):
            s.put(x, y, T(VIOL, 1.0 + d))
            s.put(x, y + 1, T(VIOL, 3.4 + d))
        s.put(ox + 10, oy + 6, T(GOLD, 0.0))                  # gold knot where the thongs meet
    return _pair(paint)


def tabi_icon():
    """Onmitsukido jika-tabi: black split-toe boots to mid-calf, gold kohaze clasps up the back,
    grey binding crossed over the shin, thin grey rubber sole."""
    def paint(s, ox, oy, d):
        p = boot_parts(ox, oy)
        shade_part(s, p["shaft"], NINJA, 1.4 + d)
        shade_part(s, p["foot"], NINJA, 1.8 + d)
        for y in range(oy + 10, oy + 14):
            s.put(ox + 14, y, T(NINJA, 5))                    # split toe
        s.put(ox + 15, oy + 10, T(NINJA, 0))
        for (a, b) in (((ox + 2, oy + 1), (ox + 7, oy + 5)), ((ox + 7, oy + 1), (ox + 2, oy + 5))):
            for (x, y) in line_pts(*a, *b):
                s.put(x, y, T(CORD, 1.0 + d))
        for x in range(ox + 1, ox + 9):
            s.put(x, oy, T(CORD, 0.6 + d))                    # binding round the top
        for y in (oy + 2, oy + 4, oy + 6, oy + 8, oy + 10):
            s.put(ox + 1, y, T(GOLD, 1 + d))                  # kohaze clasps
        for x in range(ox, ox + 18):
            s.put(x, oy + 14, T(CORD, 3.0 + d))
    return _pair(paint)


def sabatons_icon():
    """Hollow bone sabatons: a ringed bone cuff, overlapping lames down the foot to a claw-pointed toe,
    dark cloth showing in the gaps."""
    def paint(s, ox, oy, d):
        p = boot_parts(ox, oy)
        for (x, y) in p["all"]:
            s.put(x, y, T(UNDER, 3.0 + d))                    # dark cloth: shows as the gaps between plates
        for (y0, y1) in ((0, 1), (3, 4), (6, 7)):             # three cuff rings
            shade_part(s, {(x, y) for (x, y) in p["all"] if y0 <= y - oy <= y1 and x - ox <= 9}, BONE,
                       1.0 + d, spread=0.9)
        for (y0, y1, x1) in ((9, 10, 12), (12, 13, 13)):      # two instep lames
            shade_part(s, {(x, y) for (x, y) in p["foot"] if y0 <= y - oy <= y1 and x - ox <= x1}, BONE,
                       1.2 + d, spread=0.9)
        claw = poly_set([(ox + 11, oy + 8), (ox + 15, oy + 10), (ox + 19, oy + 14), (ox + 12, oy + 13)])
        shade_part(s, claw, BONE, 0.6 + d, spread=1.0)
        s.put(ox + 4, oy + 3, T(BONE, 4.2))                   # crack across a ring
        s.put(ox + 5, oy + 4, T(BONE, 4.2))
        s.put(ox + 7, oy + 0, T(BONE, 0.0))
        for x in range(ox, ox + 18):
            s.put(x, oy + 14, T(UNDER, 4.4))
    return _pair(paint)


def claws_icon():
    """Adjuchas claws: grey hide boots with a ragged fur cuff, ending in a beast's paw with three
    long hooked bone claws."""
    def paint(s, ox, oy, d):
        p = boot_parts(ox, oy)
        paw = {(x, y) for (x, y) in p["all"] if x - ox <= 13}
        for (x, y) in paw:
            n = smooth_noise(x, y, 2.4, 11)
            s.put(x, y, T(HIDE, 1.6 + d + (-0.8 if n > 0.66 else 0.8 if n < 0.3 else 0)
                          + (1.2 if (x + 1, y) not in paw or (x, y + 1) not in paw else 0)
                          - (0.8 if (x - 1, y) not in paw or (x, y - 1) not in paw else 0)))
        for x in range(ox + 1, ox + 10):                      # ragged fur cuff
            for k in range(2 + (x * 7) % 3):
                s.put(x, oy - 1 + k, T(HIDE, 0.0 + k * 0.9 + d))
        for ty in (oy + 10, oy + 12):
            s.put(ox + 12, ty, T(HIDE, 4.4))                  # knuckle gaps
        for (cy, ln) in ((8, 6), (10, 6), (12, 5)):           # three claws: thick at the root, hooking down
            for i in range(ln):
                x, y = ox + 14 + i, oy + cy + (i * i) // 8
                s.put(x, y, T(BONE, 0.2 + i * 0.35 + d))
                if i < ln - 2:
                    s.put(x, y + 1, T(BONE, 2.8 + d))
        for x in range(ox + 1, ox + 13):
            s.put(x, oy + 14, T(HIDE, 4.6))                   # dark pads
    return _pair(paint)


def _kido_sash_stripe(s):
    for y in range(5, 9):
        for x in range(8, 24):
            s.put(x, y, T(WHITE, 0.8 + (y - 5) * 0.7))
    s.stamp(["pq......qp", "..pqoq....", "....s.....", "...r..q...", "...q...r.."],
            {"p": T(VIOL, 1), "q": T(VIOL, 2), "r": T(VIOL, 3), "o": T(RED, 1), "s": T(RED, 3)}, 11, 6)


# Every hakama has its own silhouette (STYLE.md section 6): the Shihakusho's even flare with a front knot, the
# Academy's narrow straight legs with long ties at the hip, the Arrancar's ballooning legs gathered at the ankle,
# the Royal Guard's bell flare under a gold back-board, the Kido Corps' slim legs under a sash flying out.
ICONS = {
    "shihakusho_hakama": lambda: hakama_icon(BLACK, WHITE, base=2.6),
    "academy_hakama": lambda: hakama_icon(ABLUE, _soft6(ramp("c2d2fa", "9cb4ee", "7a94dc", "5e78c4", "465ea6", "304280"), 0.3),
                                          knot="side", profile=lambda t: 6.6 + 1.6 * t,
                                          after=_ties(8, 13, _soft6(ramp("c2d2fa", "9cb4ee", "7a94dc", "5e78c4", "465ea6", "304280"), 0.3))),
    "arrancar_hakama": lambda: hakama_icon(WHITE, BLACK, base=1.5, knot="side",
                                           profile=lambda t: 7.5 + 6.2 * math.sin(math.pi * min(1.0, t * 0.78))
                                           - (2.2 * (t - 0.85) / 0.15 if t > 0.85 else 0)),
    "royal_guard_hakama": lambda: hakama_icon(VIOL, GOLD, trim=GOLD, profile=lambda t: 7.5 + 7.6 * t ** 1.6,
                                              after=_koshi_ita),
    "kido_sash": lambda: hakama_icon(BLACK, WHITE, base=2.6, knot=None, stripe=_kido_sash_stripe,
                                     profile=lambda t: 6.6 + 1.2 * t, after=_sash_tails),
    "quincy_trousers": trousers_icon,
    "bone_greaves": greaves_icon,
    "onmitsu_leggings": wraps_icon,
    "adjuchas_leggings": hide_leggings_icon,
    "shihakusho_waraji": waraji_icon,
    "royal_guard_zori": zori_icon,
    "onmitsu_tabi": tabi_icon,
    "bone_sabatons": sabatons_icon,
    "adjuchas_claws": claws_icon,
}
ICONS = {k: _soft_icon(f) for k, f in ICONS.items()}


# ============================================================================ 3D preview
def mannequin_skin():
    """64x64 neutral test skin (Steve-like layout): skin, grey shirt, blue-grey trousers."""
    im = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    px = im.load()
    sk, skd, hair = C("d8a882"), C("b8875f"), C("3a2a1e")
    shirt, shirt_d, pants, pants_d, shoe = C("6f8f8c"), C("5a7572"), C("44507e"), C("39436a"), C("4a4a50")

    def fill(box, fn):
        for name, (fx, fy, fw, fh) in faces(box).items():
            for y in range(fh):
                for x in range(fw):
                    px[fx + x, fy + y] = fn(name, x, y)
    fill(HEAD, lambda f, x, y: hair if (f in ("top", "back") or y < 2 or (f in ("right", "left") and y < 4))
         else (C("ffffff") if (f == "front" and y == 4 and x in (1, 6)) else
               C("3a5a9a") if (f == "front" and y == 4 and x in (2, 5)) else
               skd if (f == "front" and y == 6 and x in (3, 4)) else sk))
    fill(BODY, lambda f, x, y: shirt if (x + y) % 5 else shirt_d)
    fill(ARM, lambda f, x, y: shirt if y < 4 and f != "bottom" else sk)
    fill(LEG, lambda f, x, y: shoe if y >= 10 else (pants if (x + y) % 4 else pants_d))
    return im


def _face_imgs(tex, box, mirror):
    out = {}
    for name, (x, y, w, h) in faces(box).items():
        out[name] = tex.crop((x, y, x + w, y + h))
    if mirror:
        out = {k: v.transpose(Image.FLIP_LEFT_RIGHT) for k, v in out.items()}
        out["right"], out["left"] = out["left"], out["right"]
    return out


def _parts(skin, main, legs, slots, legs_only=False):
    """List of (texture, box_uv, centre xyz, half-size xyz, mirror)."""
    P = []

    def add(tex, box, c, size, g, mirror=False):
        P.append((tex, box, c, (size[0] / 2 + g, size[1] / 2 + g, size[2] / 2 + g), mirror))
    # world: x = wearer's left, y up (feet 0), z forward
    head_c, body_c = (0, 28, 0), (0, 18, 0)
    rarm, larm, rleg, lleg = (-6, 18, 0), (6, 18, 0), (-1.9, 6, 0), (1.9, 6, 0)
    if not legs_only:
        add(skin, HEAD, head_c, (8, 8, 8), 0)
        add(skin, BODY, body_c, (8, 12, 4), 0)
        add(skin, ARM, rarm, (4, 12, 4), 0)
        add(skin, ARM, larm, (4, 12, 4), 0, True)
    add(skin, LEG, rleg, (4, 12, 4), 0)
    add(skin, LEG, lleg, (4, 12, 4), 0, True)
    if legs is not None and "legs" in slots:
        add(legs, BODY, body_c, (8, 12, 4), 0.5)
        add(legs, LEG, rleg, (4, 12, 4), 0.4)
        add(legs, LEG, lleg, (4, 12, 4), 0.4, True)
    if legs_only:
        return P
    if "chest" in slots:
        add(main, BODY, body_c, (8, 12, 4), 1.0)
        add(main, ARM, rarm, (4, 12, 4), 1.0)
        add(main, ARM, larm, (4, 12, 4), 1.0, True)
    if "feet" in slots:
        add(main, LEG, rleg, (4, 12, 4), 0.9)
        add(main, LEG, lleg, (4, 12, 4), 0.9, True)
    if "head" in slots:
        add(main, HEAD, head_c, (8, 8, 8), 1.0)
        add(main, HAT, head_c, (8, 8, 8), 1.5)
    return P


def render(parts, yaw_deg, pitch_deg=12, scale=9, size=(230, 360), arm_out=0.0):
    import numpy as np
    W, H = size
    yaw, pitch = math.radians(yaw_deg), math.radians(pitch_deg)
    # camera basis: f = toward the viewer, r = screen right, u = screen up
    f = np.array([math.sin(yaw) * math.cos(pitch), math.sin(pitch), math.cos(yaw) * math.cos(pitch)])
    r = np.array([math.cos(yaw), 0.0, -math.sin(yaw)])
    u = np.cross(f, r)
    u = -u if u[1] < 0 else u
    light = np.array([-0.45, 0.75, 0.55])
    light /= np.linalg.norm(light)
    ys, xs = np.mgrid[0:H, 0:W]
    sx = (xs + 0.5 - W / 2) / scale
    sy = (H * 0.5 - ys - 0.5) / scale + 16
    P0 = sx[..., None] * r + sy[..., None] * u      # points on the view plane through the origin
    zbuf = np.full((H, W), -1e9)
    out = np.zeros((H, W, 4), dtype=np.uint8)
    for tex, box, c, hs, mirror in parts:
        imgs = _face_imgs(tex, box, mirror)
        cx, cy, cz = c
        hx, hy, hz = hs
        fd = {
            "front": ((cx - hx, cy + hy, cz + hz), (2 * hx, 0, 0), (0, -2 * hy, 0), (0, 0, 1)),
            "back": ((cx + hx, cy + hy, cz - hz), (-2 * hx, 0, 0), (0, -2 * hy, 0), (0, 0, -1)),
            "right": ((cx - hx, cy + hy, cz - hz), (0, 0, 2 * hz), (0, -2 * hy, 0), (-1, 0, 0)),
            "left": ((cx + hx, cy + hy, cz + hz), (0, 0, -2 * hz), (0, -2 * hy, 0), (1, 0, 0)),
            "top": ((cx - hx, cy + hy, cz - hz), (2 * hx, 0, 0), (0, 0, 2 * hz), (0, 1, 0)),
        }
        for name, (o, U, V, n) in fd.items():
            n = np.array(n, float)
            if n @ f <= 1e-6:
                continue
            im = np.array(imgs[name].convert("RGBA"))
            th, tw = im.shape[:2]
            if im[..., 3].max() == 0:
                continue
            M = np.array([U, V, -f]).T
            Minv = np.linalg.inv(M)
            rhs = P0 - np.array(o)
            abt = rhs @ Minv.T
            a, b, t = abt[..., 0], abt[..., 1], -abt[..., 2]
            ok = (a >= 0) & (a < 1) & (b >= 0) & (b < 1)
            ti = np.clip((b * th).astype(int), 0, th - 1)
            tj = np.clip((a * tw).astype(int), 0, tw - 1)
            col = im[ti, tj]
            ok &= col[..., 3] > 0
            depth = -t
            ok &= depth > zbuf
            shade = 0.5 + 0.5 * max(0.0, float(n @ light))
            if name == "top":
                shade = min(1.0, shade + 0.05)
            zbuf[ok] = depth[ok]
            out[ok, :3] = (col[ok, :3] * shade).astype(np.uint8)
            out[ok, 3] = 255
    return Image.fromarray(out, "RGBA")


def flat_view(skin, main, legs, slots, back=False):
    """Orthographic front/back 16x32 mock-up (no shading), as a game-scale check."""
    return render(_parts(skin, main, legs, slots), 180 if back else 0, pitch_deg=0, scale=2, size=(40, 70))


def preview(out, names=None):
    skin = mannequin_skin()
    names = names or list(SETS)
    views = [("front", 0), ("3/4 right side", -40), ("3/4 left side", 40), ("back 3/4", 200), ("legs only, outer side", -60)]
    cw, ch = 230, 360
    lab = 16
    tex_w = 64 * 5
    W = tex_w + 12 + len(views) * cw + 120
    rows = []
    for name in names:
        main = Image.open(os.path.join(EQUIP, "humanoid", name + ".png")).convert("RGBA")
        lp = os.path.join(EQUIP, "humanoid_leggings", name + ".png")
        legs = Image.open(lp).convert("RGBA") if os.path.isfile(lp) else None
        rows.append((name, main, legs, SETS[name][1]))
    H = len(rows) * (ch + lab + 6) + 6
    sheet = Image.new("RGBA", (W, H), (120, 124, 132, 255))
    d = ImageDraw.Draw(sheet)
    y = 6
    for name, main, legs, slots in rows:
        d.text((6, y), "%s   slots: %s" % (name, ", ".join(slots)), fill=(0, 0, 0, 255))
        y0 = y + lab
        for i, L in enumerate((main, legs)):
            box = Image.new("RGBA", (64, 32), (96, 98, 106, 255))
            if L is not None:
                box.alpha_composite(L)
            sheet.alpha_composite(box.resize((tex_w, 160), Image.NEAREST), (6, y0 + i * 170))
        x = 6 + tex_w + 12
        for label, yaw in views:
            if label.startswith("legs") and legs is None:
                x += cw
                continue
            im = render(_parts(skin, main, legs, slots, legs_only=label.startswith("legs")), yaw)
            sheet.alpha_composite(im, (x, y0))
            d.text((x + 4, y0 + ch - 14), label, fill=(20, 20, 20, 255))
            x += cw
        # game-scale (about what a player at a few blocks sees)
        for k, yaw in enumerate((0, 38, 215)):
            im = render(_parts(skin, main, legs, slots), yaw, scale=2.2, size=(48, 86))
            sheet.alpha_composite(im, (x + 4 + (k % 2) * 54, y0 + (k // 2) * 92))
        y = y0 + ch + 6
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sheet.save(out)


def main():
    for name in SETS:
        save_set(name)
    for name, fn in ICONS.items():
        fn().save(os.path.join(ITEM_DIR, name + ".png"))
    preview(os.path.join(PREVIEW_DIR, "armor_new.png"))


if __name__ == "__main__":
    args = sys.argv[1:]
    if args:
        for n in args:
            save_set(n)
        preview(os.path.join(PREVIEW_DIR, "armor_new.png"), args)
    else:
        main()
