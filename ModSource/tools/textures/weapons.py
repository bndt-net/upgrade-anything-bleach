"""Held Zanpakuto item textures (32x32). Hilt bottom-left, tip top-right.

Drawn in the diagonal (u, v) frame from pixlib.uv(): u runs hilt -> tip
(0..62), v runs across the blade (negative = top-left = lit side).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pixlib import *  # noqa: E402,F401,F403

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import refresh as R  # noqa: E402  (texture refresh helpers, see STYLE.md)


def asauchi():
    """Refresh (soft style): the nameless sealed blade drawn as a real katana. A wider blade with a dark
    back (mune), a steel body and a pale wavy hamon running to a bright edge; the kissaki set off by a
    yokote line; a gold habaki; an oval gold tsuba with a lit and a shaded rim; a longer tsuka with
    the classic diamond wrap (blue ito crossing over white same); a gold kashira. Hue-shifted ramps,
    outline in each part's own ink."""
    s = Sprite(32)
    steel = R.soft_ramp("9aa6b4", 6, spread=0.45, at=2)          # 0 dark .. 5 light
    gold = R.shade_ramp("d2a23a", 4, dark=0.45, light=0.6)
    blue = R.shade_ramp("2e4480", 4, dark=0.45, light=0.5)
    same = R.shade_ramp("dfe2e6", 2, dark=0.18, light=0.6)

    # u runs hilt -> tip in steps of 2 per pixel; for a given u only every other v exists, so a band
    # v in [-2, 1] is a 2 px wide diagonal blade: v=-2/-1 the lit back half, v=0/1 the edge half.
    end = {-2: 57, -1: 60, 0: 58, 1: 55}                          # kissaki: the edge sweeps up to the back

    def f(u, v):
        if 29 <= u <= end.get(v, -1):                             # blade
            if u in (52, 53) and v >= 0:
                return steel[1]                                   # yokote: where the point begins
            if v == -2:
                return steel[4] if 38 <= u <= 50 else steel[3]    # mune, catching the light
            if v == -1:                                           # the flat: a soft gleam
                return steel[5] if 43 <= u <= 46 else steel[4] if 39 <= u <= 50 else steel[3]
            if v == 0:
                return (steel[5], steel[4], steel[3], steel[4])[(u // 3) % 4]   # notare hamon, waving
            return steel[3] if u > 53 else steel[2] if u > 40 else steel[1]     # edge side, turned away
        if 27 <= u <= 28 and -2 <= v <= 1:                       # habaki
            return gold[3] if v < 0 else gold[1]
        tsuba = ((u - 25) / 1.5) ** 2 + ((v + 0.5) / 4.4) ** 2
        if tsuba <= 1.0:                                          # gold tsuba: lit rim, face, shaded rim
            if tsuba > 0.55:
                return gold[3] if v < 0 else gold[0]
            return gold[2] if v < 0 else gold[1]
        if 9 <= u <= 23 and -1 <= v <= 1:                        # tsuka
            if u == 23:
                return gold[2]                                    # fuchi collar
            if v == 0:
                return same[1] if u % 4 == 0 else blue[1]         # same diamonds between the crossings
            return blue[3] if v < 0 else blue[0]                  # ito: lit strand, shaded strand
        if 7 <= u <= 8 and -1 <= v <= 1:                         # kashira
            return gold[3] if v < 0 else gold[1]
        return None

    paint_uv(s, f)
    R.finish_item(s, steel, gold, blue, same)
    return s


# ===========================================================================
# Refresh (soft style, STYLE.md). Every sword below is built from parts (blade, habaki, tsuba, tsuka,
# kashira), each part shaded with its own hue-shifted ramp (dark..light, index 0 = darkest), lit along its
# top-left and turned away bottom-right, then outlined by R.finish_item in the ink of the part it touches.
# Nothing is translucent: petals, snow, fire and light streaks are opaque pixels drawn after the outline.
# The asauchi above is the pilot every blade here follows.
# ===========================================================================
WHITE = C("ffffff")


def rp(base, n=4, dark=0.45, light=0.6, hue=0.035):
    """A small part's ramp, dark..light: R.shade_ramp with steps wide enough for a 2 px part to read."""
    return R.shade_ramp(base, n, dark=dark, light=light, hue=hue)


STEEL = R.soft_ramp("9aa6b4", 6, spread=0.45, at=2)      # the asauchi's steel, 0 dark .. 5 light
BRONZE = rp("b98236")
GOLD = rp("d2a23a")


def at(u, v):
    """uv -> pixel (u and v must have the same parity)."""
    return (u + v) // 2, 31 - (u - v) // 2


def first(*fns):
    """Stack uv painters: the first one that returns a colour wins."""
    fns = [f for f in fns if f]

    def g(u, v):
        for f in fns:
            c = f(u, v)
            if c is not None:
                return c
        return None
    return g


def katana(u0, tip, st=STEEL, gleam=None, edge=None, hamon=True):
    """A katana blade after the asauchi pilot. v=-2 the mune catching the light, v=-1 the flat with one
    soft gleam, v=0 the hamon waving between light shades, v=1 the edge side turned from the light. The
    kissaki sweeps the edge up to the back; a yokote line marks where it begins. tip = last u of the
    blade; st a 6-shade ramp, dark..light. edge: a colour for the v=1 row instead of the steel."""
    end = {-2: tip - 3, -1: tip, 0: tip - 2, 1: tip - 5}
    mid = (u0 + tip) // 2
    g0, g1 = gleam or (mid - 1, mid + 2)
    yok = tip - 8

    def f(u, v):
        e = end.get(v)
        if e is None or not (u0 <= u <= e):
            return None
        if u in (yok, yok + 1) and v >= 0:
            return st[1]                                   # yokote
        if v == -2:
            return st[4] if g0 - 4 <= u <= g1 + 4 else st[3]
        if v == -1:
            return st[5] if g0 <= u <= g1 else st[4] if g0 - 4 <= u <= g1 + 4 else st[3]
        if v == 0:
            return (st[5], st[4], st[3], st[4])[(u // 3) % 4] if hamon else st[3]
        if edge is not None:
            return edge
        return st[3] if u > yok else st[2] if u > mid - 4 else st[1]
    return f


def habaki(u0, u1, m):
    """The collar at the root of the blade: lit half, shaded half."""
    def f(u, v):
        if u0 <= u <= u1 and -2 <= v <= 1:
            return m[-1] if v < 0 else m[1]
        return None
    return f


def wrap(u0, u1, ito, same, step=4, bend=None, collar=None):
    """Tsuka after the pilot: the ito (dark..light) crossing over the same (rayskin) so a light diamond
    shows every `step` u; the lit strand on top, the shaded strand below. collar: the fuchi colour at u1."""
    def f(u, v):
        if bend:
            v -= bend(u)
        if not (u0 <= u <= u1 and -1 <= v <= 1):
            return None
        if collar is not None and u == u1:
            return collar
        if v == 0:
            return same[-1] if u % step == 0 else ito[1]
        return ito[-1] if v < 0 else ito[0]
    return f


def cap(u0, u1, m, half=1):
    """Kashira / end cap: lit half, shaded half."""
    def f(u, v):
        if u0 <= u <= u1 and abs(v) <= half:
            return m[-1] if v < 0 else m[1]
        return None
    return f


def face_stamp(s, rows, u, m, sep=False, v=0):
    """A guard seen face-on, centred on the blade line at u. 'g' = metal (lit top-left edge m[-1], face
    m[2], shaded bottom-right edge m[1]), 'd' = a sunken detail (m[0]), 'o' = see-through hole (clears what
    is under it), '.' = untouched. sep=True rings the guard with its own ink where it overlaps the sword."""
    h, w = len(rows), len(rows[0])
    cx, cy = at(u, v)
    ox, oy = cx - w // 2, cy - h // 2
    shape, dark = set(), set()
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch in "gd":
                shape.add((ox + i, oy + j))
                if ch == "d":
                    dark.add((ox + i, oy + j))
            elif ch == "o":
                s.put(ox + i, oy + j, None)
    if sep:
        ink = R.ink(m[0])
        for (x, y) in shape:
            for dx, dy in N8:
                q = (x + dx, y + dy)
                if q not in shape and s.has(*q):
                    s.put(*q, ink)
    for (x, y) in shape:
        if (x, y) in dark:
            s.put(x, y, m[0])
            continue
        tl = (x - 1, y) not in shape or (x, y - 1) not in shape
        br = (x + 1, y) not in shape or (x, y + 1) not in shape
        c = m[2]
        if tl and not br:
            c = m[-1]
        elif br and not tl:
            c = m[1]
        s.put(x, y, c)
    return shape


def chain(s, pts, m):
    """Alternating ring / side-on links along a polyline: lit link, shaded link."""
    path = thick_path(pts)
    for i, (x, y) in enumerate(path):
        s.put(x, y, m[-1] if i % 2 == 0 else m[1])
    return path


def put_free(s, pts, c):
    """Opaque effect pixels drawn after the outline, only where nothing is drawn yet."""
    for (x, y) in pts:
        if s.inb(x, y) and not s.has(x, y):
            s.put(x, y, c)


def _rot(rows):
    """Turn a stamp a quarter turn clockwise."""
    return ["".join(rows[len(rows) - 1 - j][i] for j in range(len(rows))) for i in range(len(rows[0]))]


# cherry petal, 3x3: two lobes with the notch between them, pale centre, pointed base
_PETAL = ["m.m", "mcm", ".d."]
PETAL_SHAPES = [_PETAL, _rot(_PETAL), _rot(_rot(_PETAL)), _rot(_rot(_rot(_PETAL))),
                ["lm", ".d"],                    # 4: a petal turned edge-on
                ["l.", "md"]]                    # 5: edge-on, the other way
PETAL_CENTRE = C("fff0f6")
PINK = rp("f07cb0", 4, dark=0.4, light=0.65)


def petal(s, x, y, kind, pal=PINK):
    """Cherry-blossom petal with (x, y) its top-left corner; pal dark..light (4 shades).
    kind 0-3: notch up / right / down / left; 4-5: edge-on slivers. Opaque, drawn after the outline."""
    cols = {"l": pal[3], "m": pal[2], "d": pal[0], "c": PETAL_CENTRE}
    rows = PETAL_SHAPES[kind]
    first_m = True
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch == ".":
                continue
            c = cols[ch]
            if ch == "m" and first_m:            # the lobe facing the light
                c, first_m = pal[3], False
            s.put(x + i, y + j, c)


STAR4 = [
    "...g...",
    "...g...",
    "..ggg..",
    "ggggggg",
    "..ggg..",
    "...g...",
    "...g...",
]
WINDOW = [
    "ggggggg",
    "googoog",
    "googoog",
    "ggggggg",
    "googoog",
    "googoog",
    "ggggggg",
]
S_GUARD = [  # two slim swirls looping round the blade, an S lying across it
    ".gg....",
    "g..g...",
    "g...g..",
    ".g.....",
    ".....g.",
    "..g...g",
    "...g..g",
    "....gg.",
]
RING = [
    ".ggg.",
    "g...g",
    "g...g",
    "g...g",
    ".ggg.",
]
ROUND_GUARD = [".ggg.", "ggggg", "ggdgg", "ggggg", ".ggg."]
OCT_GUARD = [  # the standard issue tsuba: a broad round plate with a sunken ring round the blade
    "..ggg..",
    ".ggggg.",
    "ggdddgg",
    "ggdgdgg",
    "ggdddgg",
    ".ggggg.",
    "..ggg..",
]


# --- the standard sealed Zanpakuto, Zangetsu, Tensa Zangetsu ------------------
def zanpakuto_sealed():
    """Sealed (the standard issue Zanpakuto): a long plain katana, a broad round bronze tsuba with a
    sunken ring (the asauchi has a small gold oval), red-brown ito over cream same, bronze fittings."""
    s = Sprite(32)
    ito = rp("8c3a26", dark=0.5, light=0.55)
    same = rp("e2d2b0", 2, dark=0.18, light=0.5)
    paint_uv(s, first(katana(24, 61), habaki(23, 24, BRONZE),
                      wrap(6, 19, ito, same, collar=BRONZE[2]), cap(4, 5, BRONZE)))
    face_stamp(s, OCT_GUARD, 21, BRONZE, sep=True)
    R.finish_item(s, STEEL, BRONZE, ito, same)
    return s


def zangetsu():
    """Shikai Zangetsu: the huge khyber-knife cleaver. A black body with a lit spine and a soft sheen, a
    broad silver edge band (bright grind line where it meets the black, a lit and a shaded half), the tip
    cut on a slant, no guard, the tang bound in white bandage turns, a short loose end from the pommel."""
    s = Sprite(32)
    black = R.soft_ramp("2e2e3a", 5, spread=0.45)
    silver = rp("b4bcc4", 5, dark=0.35, light=0.9)
    cloth = rp("dad8dc", 4, dark=0.3, light=0.75)

    def v_lo(u):            # back (spine) edge, tapering toward the tip
        return -8 + (u - 18) * 0.1

    V_HI = 6                # cutting-edge side

    def u_end(v):           # slanted tip: spine ends first, edge runs longest
        return 49 + (v + 8) * 0.45

    def f(u, v):
        if 18 <= u <= u_end(v) and v_lo(u) <= v <= V_HI:
            tipd = u_end(v) - u
            if v > V_HI - 4 or tipd < 3.2:          # broad silver band (edge + tip)
                if v == V_HI - 3 or (v <= V_HI - 3 and 2.2 <= tipd < 3.2):
                    return silver[4]                # bright grind line along the band
                if v == V_HI or tipd < 0.9:
                    return silver[1]                # the very edge, turned away
                return silver[3] if v < V_HI - 1 and tipd > 1.6 else silver[2]
            if v < v_lo(u) + 1:
                return black[4]                     # lit spine
            if u == 18:
                return black[3]
            if v == V_HI - 4:
                return black[0]                     # shadow just above the grind
            if v < v_lo(u) + 3 and 22 <= u <= 44:
                return black[3]                     # soft sheen under the spine
            if v > 0 and u < 24:
                return black[1]                     # the heel, away from the light
            return black[2]
        if 7 <= u <= 17 and -2 <= v <= 1:          # bandaged tang
            if (u - v) % 4 == 0:
                return cloth[0]                     # the edge of each bandage turn
            return cloth[3] if v <= -1 else cloth[2] if v == 0 else cloth[1]
        if 5 <= u <= 6 and -2 <= v <= 1:
            return cloth[2] if v < 1 else cloth[1]
        return None

    paint_uv(s, f)
    # short loose bandage end hanging from the pommel
    for (x, y, c) in [(2, 29, 3), (3, 29, 2), (2, 30, 3), (3, 30, 1), (3, 31, 2), (4, 31, 1),
                      (1, 30, 2), (1, 31, 1)]:
        s.put(x, y, cloth[c])
    R.finish_item(s, black, silver, cloth)
    return s


# left-facing manji, as on Tensa Zangetsu's guard
MANJI = [
    "mmmm..m",
    "...m..m",
    "...m..m",
    "mmmmmmm",
    "m..m...",
    "m..m...",
    "m..mmmm",
]


def tensa_zangetsu():
    """Bankai: a slim black daito with a grey back line and a thin red edge, a left-facing manji guard
    (grey, lit and shaded), black hilt wrapped over red diamonds, a broken chain from the pommel."""
    s = Sprite(32)
    blk = R.soft_ramp("262630", 5, spread=0.45)
    grey = rp("9a9aaa", 4, dark=0.4, light=0.6)
    red = rp("d02a34", 4, dark=0.45, light=0.55)
    hilt = rp("2c2c34", 4, dark=0.35, light=0.6)
    steel = rp("9a9aa6", 4, dark=0.4, light=0.6)

    def f(u, v):
        end = {-2: 61, -1: 61, 0: 60, 1: 59, 2: 58}.get(v, -1)
        if 26 <= u <= end:
            if v == -2:
                return grey[3] if 40 <= u <= 46 else grey[2]     # grey back edge, one gleam
            if v == 2:
                return red[3] if u % 9 == 4 else red[2]          # thin red edge line
            if v == -1:
                return blk[4] if 38 <= u <= 48 else blk[3]       # the black flat, a dull sheen
            if v == 0:
                return blk[2]
            return blk[1]
        if 8 <= u <= 25 and abs(v) <= 1:
            if v == 0:
                return red[3] if u % 4 == 0 else hilt[1]         # red diamonds between the crossings
            return hilt[3] if v < 0 else hilt[0]
        if 6 <= u <= 7 and abs(v) <= 1:
            return steel[3] if v < 1 else steel[1]
        return None

    paint_uv(s, f)
    # three chain links curling from the pommel (side-on, ring, broken ring)
    for p in [(2, 28), (2, 29)]:
        s.put(*p, steel[2])
    s.put(2, 28, steel[3])
    for p in [(3, 30), (4, 30), (5, 30), (3, 31), (5, 31), (4, 31)]:
        s.put(*p, None)
    for p in [(1, 30), (2, 30), (3, 30), (1, 31), (3, 31)]:
        s.put(*p, steel[1])
    s.put(1, 30, steel[3])
    s.put(2, 30, steel[2])
    s.put(2, 31, None)
    for p in [(4, 29), (5, 28), (6, 28), (6, 29)]:   # broken link, curling up
        s.put(*p, steel[2])
    s.put(5, 28, steel[3])
    s.put(6, 29, steel[1])
    # manji guard (7x7), centred on the blade line, ringed in its own ink
    ox, oy = 9, 16
    g = Sprite(32)
    g.stamp(MANJI, {"m": WHITE}, ox, oy)
    shape = set(g.px)
    ink = R.ink(grey[0])
    for (x, y) in shape:
        for dx, dy in N8:
            q = (x + dx, y + dy)
            if q not in shape and s.has(*q):
                s.put(*q, ink)
    for (x, y) in shape:
        tl = (x - 1, y) not in shape or (x, y - 1) not in shape
        br = (x + 1, y) not in shape or (x, y + 1) not in shape
        s.put(x, y, grey[3] if tl and not br else grey[1] if br and not tl else grey[2])
    R.finish_item(s, blk, grey, red, hilt, steel)
    return s


# ===========================================================================
# The eight other Zanpakuto spirits: sealed / Shikai / Bankai.
# Look per sword: Research/ResearchLibrary.md, "Zanpakuto roster and Senkaimon".
# ===========================================================================

# --- Hyorinmaru --------------------------------------------------------------
HYO_ITO = rp("2ea6c4", dark=0.5, light=0.6)
HYO_SAME = rp("dcf8ff", 2, dark=0.15, light=0.6)
ICE = rp("78bede", 5, dark=0.5, light=0.92)              # 0 deep .. 4 near white
GOLD_STAR = rp("e0a848", 4, dark=0.45, light=0.6)


def _hyo_sword(frost=False):
    s = Sprite(32)
    blade = katana(24, 62)

    def blade_f(u, v):
        c = blade(u, v)
        if c is None:
            return None
        if frost and u <= 38 - abs(v) * 2:
            # white frost creeping up the lower blade from the guard, in hard rime bands
            return ICE[4] if v == -1 or (u + v) % 5 == 0 else ICE[3] if v <= 0 else ICE[2]
        return c

    # (u, v): shade -- small ice crystals jutting forward from both sides above the guard
    CRYSTALS = {(26, -3): 4, (27, -4): 3, (28, -5): 4, (31, -3): 4, (30, -4): 3, (32, -5): 4,
                (26, 2): 2, (27, 3): 3, (30, 2): 2, (31, 3): 2, (32, 4): 3}

    def rime(u, v):
        if frost and (u, v) in CRYSTALS:
            return ICE[CRYSTALS[(u, v)]]
        return None

    paint_uv(s, first(blade_f, rime, habaki(22, 23, BRONZE),
                      wrap(6, 19, HYO_ITO, HYO_SAME, collar=BRONZE[2]), cap(4, 5, BRONZE)))
    return s


def hyorinmaru_sealed():
    """Sealed: the longest of the sealed katana, a teal ito, a gold four-point star tsuba."""
    s = _hyo_sword()
    face_stamp(s, STAR4, 21, GOLD_STAR, sep=True)
    R.finish_item(s, STEEL, BRONZE, HYO_ITO, HYO_SAME, GOLD_STAR)
    return s


def hyorinmaru():
    """Shikai: frost and rime crystals up the lower blade, and a crescent blade on a long chain swinging
    from the pommel."""
    s = _hyo_sword(frost=True)
    face_stamp(s, STAR4, 21, GOLD_STAR, sep=True)
    chain(s, [(3, 29), (5, 31), (12, 31), (17, 29), (19, 28)], STEEL)
    # crescent blade (moon shape, horns up-right): a bright cutting edge on the inside curve
    outer = ellipse_set(24, 26, 5.2, 4.2)
    inner = ellipse_set(26.5, 23.5, 4.6, 4.0)
    moon = outer - inner
    for (x, y) in moon:
        edge = (x + 1, y) in inner or (x, y + 1) in inner or (x + 1, y - 1) in inner
        s.put(x, y, STEEL[5] if edge else (STEEL[3] if x + y < 49 else STEEL[2] if x + y < 52 else STEEL[1]))
    R.finish_item(s, STEEL, BRONZE, HYO_ITO, HYO_SAME, GOLD_STAR, ICE)
    return s


WING_ROOT = (7, 17)
WING_TIPS = [(6, 1), (1, 4), (0, 12)]            # three crystal fingers fanning up and back


def daiguren_hyorinmaru():
    """Bankai: an ice blade running out of an ice dragon's open jaws at the guard, a three-finger crystal
    wing spreading behind it, gold star guard. All one ice ramp, the dragon a step deeper than the blade."""
    s = Sprite(32)
    rx, ry = WING_ROOT
    dark = R.ink(ICE[0])
    red = rp("e0283a", 3, dark=0.4, light=0.6)
    # web between the fingers, close to the root
    web = poly_set([(rx, ry)] + [(round(rx + (tx - rx) * 0.45), round(ry + (ty - ry) * 0.45))
                                 for tx, ty in WING_TIPS])
    for p in web:
        s.put(*p, ICE[2])
    # the fingers: 2 px crystal shafts tapering to a white point
    for (tx, ty) in WING_TIPS:
        pts = line_pts(rx, ry, tx, ty)
        n = len(pts)
        for i, (x, y) in enumerate(pts):
            s.put(x, y, ICE[4] if i >= n - 2 else ICE[3])
            if i < n * 0.7:
                s.put(x + 1, y, ICE[1])          # shaded side of the shaft
                if i % 4 == 2:
                    s.put(x, y, ICE[4])          # glint on each joint

    def blade_f(u, v):
        e = {-1: 61, 0: 61, 1: 58}.get(v)
        if e is None or not (24 <= u <= e):
            return None
        if v == -1:
            return ICE[4] if 38 <= u <= 46 else ICE[3]
        return (ICE[3], ICE[2], ICE[1])[v + 1]

    SPIKES = {(36, -2), (37, -3), (44, -2), (45, -3), (52, -2), (40, 2), (48, 2)}

    def spikes(u, v):
        return (ICE[4] if v < -2 else ICE[3] if v < 0 else ICE[2]) if (u, v) in SPIKES else None

    def head(u, v):
        # dragon head round the base of the blade, jaws open toward the tip, the blade from its mouth
        if 19 <= u <= 25 and abs(v) <= 5 - (u == 19) - (u == 25):
            if (u, v) in ((22, -2), (23, -3)):
                return red[1] if u == 22 else red[2]      # Hyorinmaru's red eye
            if v <= -4 + (u == 19):
                return ICE[3]                    # lit brow
            return ICE[1] if v < 1 else ICE[0]
        if 26 <= u <= 34 and -5 <= v <= -2:      # upper jaw, long snout
            top = -5 + (u - 26) // 3
            if v < top:
                return None
            if v == -2:                          # the open mouth: dark gum, white fangs
                return ICE[4] if u % 4 == 0 else dark
            return ICE[4] if v == top else ICE[2]
        if 26 <= u <= 31 and 2 <= v <= 5:        # lower jaw, dropped open
            if v > 5 - (u - 26) // 2:
                return None
            if v == 2:
                return ICE[4] if u % 4 == 0 else dark
            return ICE[1] if v < 4 else ICE[0]
        return None

    paint_uv(s, first(spikes, blade_f, wrap(6, 15, HYO_ITO, HYO_SAME), cap(4, 5, GOLD_STAR)))
    hs = Sprite(32)
    paint_uv(hs, head)
    for (x, y) in hs.px:                         # keep the head apart from the wing
        for dx, dy in N4:
            q = (x + dx, y + dy)
            if q not in hs.px and s.has(*q) and uv(*q)[0] < 26 and abs(uv(*q)[1]) > 1:
                s.put(*q, dark)
    s.px.update(hs.px)
    face_stamp(s, STAR4, 17, GOLD_STAR, sep=True)
    R.finish_item(s, ICE, HYO_ITO, HYO_SAME, GOLD_STAR, red)
    return s


# --- Sode no Shirayuki -------------------------------------------------------
RUKIA_ITO = rp("7a2a3e", dark=0.45, light=0.6)
RUKIA_SAME = rp("ffe0ea", 2, dark=0.15, light=0.6)
SNOW = rp("c8d4e4", 5, dark=0.3, light=0.95)            # 0 shade .. 4 white
SNOW_BLUE = rp("8ccfee", 3, dark=0.35, light=0.5)


def sode_no_shirayuki_sealed():
    """Sealed: an ordinary katana with a short maroon tsuka and a pale gold bar guard, wide across the
    blade, its corners cut in and two curved slits either side of the blade."""
    s = Sprite(32)
    gold = rp("e2bc62", 4, dark=0.45, light=0.6)

    def guard(u, v):
        if 19 <= u <= 22 and abs(v) <= 7:
            if u in (19, 22) and abs(v) >= 6:
                return None                      # inward-cut corners
            if 20 <= u <= 21 and abs(v) == 4:
                return None                      # the slits
            if u == 19 or v >= 6:
                return gold[1]
            if v <= -6 or u == 22:
                return gold[3]
            return gold[2]
        return None

    paint_uv(s, first(katana(24, 60), habaki(23, 23, gold), guard,
                      wrap(8, 18, RUKIA_ITO, RUKIA_SAME), cap(6, 7, gold)))
    R.finish_item(s, STEEL, gold, RUKIA_ITO, RUKIA_SAME)
    return s


def _white_sword(s, ice=False):
    """Sode no Shirayuki's pure-white Shikai body (ice=True: Bankai glass). Returns its ramps."""
    body = rp("bfe2f4", 5, dark=0.3, light=0.95) if ice else SNOW
    ridge = rp("6cc4ee", 3, dark=0.35, light=0.5) if ice else SNOW_BLUE

    def blade_f(u, v):
        e = {-2: 59, -1: 61, 0: 61, 1: 59, 2: 57}.get(v)
        if e is None or not (24 <= u <= e):
            return None
        if v == 0 and u < e - 1:
            return ridge[2] if not ice else ridge[1]      # ice-blue ridge line (shinogi)
        if v == -2:
            return body[4] if 36 <= u <= 48 else body[3]
        if v == -1:
            return body[4] if 40 <= u <= 46 else body[3]
        return body[2] if v == 1 else body[1]

    paint_uv(s, first(blade_f, wrap(7, 19, SNOW, rp("ffffff", 2, dark=0.08, light=0.5)), cap(5, 6, SNOW)))
    face_stamp(s, RING, 22, SNOW, sep=True)
    return body, ridge


SNOWFLAKE_GUARD = [
    "g.....g",
    ".g...g.",
    "..g.g..",
    "ggggggg",
    "..g.g..",
    ".g...g.",
    "g.....g",
]
FLAKE = [".w.w.", "..w..", "wwcww", "..w..", ".w.w."]   # six arms: across and at +-60 degrees


def sode_no_shirayuki():
    """Shikai: all white, a ring guard, a long white ribbon from the pommel with an ice-blue hem."""
    s = Sprite(32)
    body, ridge = _white_sword(s)
    # ribbon trailing from the pommel, twisting as it waves out to the right
    pts = bezier((3, 28), (10, 34), (19, 26), 80) + bezier((19, 26), (25, 22), (31, 27), 60)
    for i, (fx, fy) in enumerate(pts):
        t = i / len(pts)
        w = 1 + int(round(1.0 + math.sin(t * math.pi * 3.2 + 0.6)))
        x, y = int(round(fx)), int(round(fy))
        for k in range(w + 1):
            if (x, y + k) in s.px and k == 0:
                continue
            s.put(x, y + k, SNOW[4] if k == 0 else SNOW[3] if k < w else SNOW_BLUE[2])   # ice-blue hem
    R.finish_item(s, body, ridge, SNOW, SNOW_BLUE)
    return s


def hakka_no_togame():
    """Bankai: a slim blade of clear ice with a pale blue core, a snowflake guard, a short frozen ribbon,
    and six-armed snowflakes hanging in the air (opaque, drawn after the outline)."""
    s = Sprite(32)
    glass = rp("8ccff0", 5, dark=0.45, light=0.95)

    def blade_f(u, v):
        e = {-1: 61, 0: 62, 1: 60}.get(v)
        if e is None or not (25 <= u <= e):
            return None
        if v == 0:
            return glass[2] if u < e - 1 else glass[4]   # pale blue core seen through the ice
        if v == -1:
            return glass[4] if 38 <= u <= 46 else glass[3]
        return glass[1]

    paint_uv(s, first(blade_f, wrap(8, 19, SNOW, rp("ffffff", 2, dark=0.08, light=0.5)), cap(6, 7, glass)))
    # short frozen ribbon from the pommel
    for (fx, fy) in bezier((3, 28), (6, 33), (12, 31), 40):
        x, y = int(round(fx)), int(round(fy))
        if not s.has(x, y):
            s.put(x, y, SNOW[4])
        if not s.has(x, y + 1):
            s.put(x, y + 1, SNOW_BLUE[2])
    face_stamp(s, SNOWFLAKE_GUARD, 21, glass, sep=True)
    R.finish_item(s, glass, SNOW, SNOW_BLUE)
    # six-armed snowflakes: white arms round a blue heart
    for (ox, oy) in [(14, 6), (24, 14), (26, 1)]:
        for j, row in enumerate(FLAKE):
            for i, ch in enumerate(row):
                if ch != ".":
                    s.put(ox + i, oy + j, glass[4] if ch == "w" else glass[1])
    return s


# --- Senbonzakura ------------------------------------------------------------
LAV = rp("9a84cc", dark=0.45, light=0.6)
LAV_SAME = rp("f4eeff", 2, dark=0.12, light=0.6)


def _byakuya_hilt():
    return first(habaki(22, 23, BRONZE), wrap(6, 19, LAV, LAV_SAME, collar=BRONZE[2]), cap(4, 5, BRONZE))


def senbonzakura_sealed():
    """Sealed: a katana with a lavender ito and Byakuya's square bronze guard pierced by four windows."""
    s = Sprite(32)
    paint_uv(s, first(katana(24, 60), _byakuya_hilt()))
    face_stamp(s, WINDOW, 21, BRONZE, sep=True)
    R.finish_item(s, STEEL, BRONZE, LAV, LAV_SAME)
    return s


PETALS = [  # (x, y, kind): a stream peeling off the broken end, rising and arcing right
    (21, 8, 4), (19, 4, 1), (22, 1, 0), (26, 0, 5), (27, 3, 2), (29, 7, 3), (24, 8, 5),
    (24, 4, 1), (15, 1, 3), (30, 12, 4),
]


def senbonzakura():
    """Shikai: the lower blade whole, its broken end blushing pink and peeling away into petals."""
    s = Sprite(32)
    blade = katana(24, 60)

    def blade_f(u, v):
        e = {-2: 38, -1: 40, 0: 42, 1: 37}.get(v)        # ragged break
        if e is None or not (24 <= u <= e):
            return None
        if u >= e - 1 or (u >= 36 and v == 1):
            return PINK[3] if v < 1 else PINK[2]          # steel blushing pink where it comes apart
        return blade(u, v)

    paint_uv(s, first(blade_f, _byakuya_hilt()))
    face_stamp(s, WINDOW, 21, BRONZE, sep=True)
    R.finish_item(s, STEEL, BRONZE, LAV, LAV_SAME, PINK)
    for (x, y, k) in PETALS:
        petal(s, x, y, k)
    return s


def senbonzakura_kageyoshi():
    """Bankai (Senkei): a white blade edged in pink, the window guard glowing pink inside, a few petals
    drifting round it."""
    s = Sprite(32)
    white = rp("e4dae4", 4, dark=0.2, light=0.9)

    def light_blade(u, v):
        e = {-2: 58, -1: 61, 0: 62, 1: 61, 2: 58}.get(v)
        if e is None or not (24 <= u <= e):
            return None
        if v == -2:
            return PINK[3]                       # pink edge, lit side
        if v == 2:
            return PINK[1]                       # pink edge, shade side
        if v == -1:
            return white[3] if 38 <= u <= 48 else white[2]
        return white[2] if v == 0 else white[1]

    paint_uv(s, first(light_blade, _byakuya_hilt()))
    face_stamp(s, WINDOW, 21, BRONZE, sep=True)
    cx, cy = at(21, 0)                           # the window guard glows pink inside
    for j, row in enumerate(WINDOW):
        for i, ch in enumerate(row):
            if ch == "o":
                s.put(cx - 3 + i, cy - 3 + j, PINK[3] if (i + j) % 3 else PETAL_CENTRE)
    R.finish_item(s, white, PINK, BRONZE, LAV, LAV_SAME)
    for (x, y, k) in [(4, 11, 1), (15, 5, 0), (24, 0, 4), (28, 8, 3), (22, 13, 2), (17, 20, 5)]:
        petal(s, x, y, k)
    return s


# --- Zabimaru ----------------------------------------------------------------
RENJI_ITO = rp("c0201e", dark=0.5, light=0.55)
RENJI_SAME = rp("3a2626", 2, dark=0.3, light=0.4)


def _zabimaru_guard(u, v):
    """A bronze bar guard with a sawtooth face and jagged points: Renji's guard."""
    if 19 <= u <= 22 and abs(v) <= 6:
        if abs(v) == 6 and u % 2 == 0:
            return None                          # jagged tips
        if u in (19, 22) and abs(v) <= 5 and v % 2 == 0:
            return BRONZE[1] if u == 19 else BRONZE[3]
        if u in (19, 22):
            return None                          # sawtooth faces
        return BRONZE[3] if v < 0 else BRONZE[2] if v < 4 else BRONZE[1]
    return None


def _renji_hilt():
    return first(_zabimaru_guard, wrap(6, 18, RENJI_ITO, RENJI_SAME), cap(4, 5, BRONZE))


def zabimaru_sealed():
    """Sealed: a broad katana (a row wider than the others), a red ito over dark diamonds, the sawtooth guard."""
    s = Sprite(32)
    blade = katana(23, 60)

    def wide(u, v):
        if v == 2 and 23 <= u <= 54:
            return STEEL[1]                      # the extra row: the broad edge, turned away
        return blade(u, v)

    paint_uv(s, first(wide, _renji_hilt()))
    R.finish_item(s, STEEL, BRONZE, RENJI_ITO, RENJI_SAME)
    return s


def zabimaru():
    """Shikai: a wide whip-sword of six segments, each wider than the last, a forward-hooked fang on the
    back of each; a red cord runs through the gaps."""
    s = Sprite(32)
    seg = rp("aab4c0", 5, dark=0.45, light=0.92)
    SEGS = [(23, 27), (30, 34), (37, 41), (44, 48), (51, 55), (58, 62)]

    def f(u, v):
        for k, (a, b) in enumerate(SEGS):
            if not (a <= u <= b + 2):
                continue
            back = 2 + (k + 1) // 2              # spine half-width grows
            edge = 2 + k // 3
            if k == 5:                           # pointed last segment
                edge = min(edge, (b - u) + 0)
                back = min(back, (b - u) + 1)
            if k < 5:
                # hooked fang at the front of the segment: rises over the back,
                # its point curling forward past the segment's end
                if u in (b + 1, b + 2) and v in (-back - 4, -back - 3):
                    return seg[4]                # the hook's point, curling forward
                fang = u - (b - 4)               # 1..4 rising toward the front
                if 0 < fang <= 4 and -back - fang <= v < -back:
                    return seg[4] if v == -back - fang else seg[2] if fang < 4 else seg[3]
            if u > b:
                continue
            if v == -back - 1 and (u // 2) % 2 == 0 and u < b - 2:
                return seg[2]                    # saw teeth along the back
            if -back <= v <= edge:
                if v == -back:
                    return seg[4]
                if v == edge or u == b:
                    return seg[0]
                if u == a:
                    return seg[3]
                return seg[3] if v < 0 else seg[2] if v < edge - 1 else seg[1]
        if 23 <= u <= 62 and abs(v) <= 1:
            return RENJI_ITO[2] if v < 1 else RENJI_ITO[1]   # red gaps: the cord between segments
        return None

    paint_uv(s, first(f, _renji_hilt()))
    R.finish_item(s, seg, BRONZE, RENJI_ITO, RENJI_SAME)
    return s


def hihio_zabimaru():
    """Bankai: a giant bone snake, vertebrae curling up to a skull with a red mane."""
    s = Sprite(32)
    bone = rp("d8cca8", 4, dark=0.4, light=0.8)       # 0 joint shadow .. 3 lit bone
    red = rp("d8281e", 3, dark=0.4, light=0.55)
    curve = bezier((3, 30), (4, 14), (17, 9), 400)
    # a full collar of red mane bristling behind the skull, tufts all round
    mcx, mcy = 17.5, 7.5
    mane = set(ellipse_set(mcx, mcy, 4.4, 5.6))
    tips = set()
    for ang in range(90, 320, 20):
        a = math.radians(ang)
        reach = 8 if ang % 40 == 10 else 7
        for k in range(4, reach + 1):
            p = (round(mcx + math.cos(a) * k), round(mcy - math.sin(a) * k * 1.1))
            mane.add(p)
            if k == reach:
                tips.add(p)
    for (x, y) in mane:
        if not (0 <= x < 32 and 0 <= y < 32):
            continue
        d = (x - mcx) + (y - mcy)
        c = red[2] if d < -4 else red[0] if d > 2 else red[1]
        s.put(x, y, red[2] if (x, y) in tips else c)
    # segmented spine: vertebrae with dark joints and a dorsal spike each
    arc = [0.0]
    for i in range(1, len(curve)):
        arc.append(arc[-1] + math.dist(curve[i], curve[i - 1]))
    for y in range(32):
        for x in range(20):
            t, d, _ = nearest_on_curve(curve, x, y)
            d = -d                                  # negative = outer, lit side
            sa = arc[int(t * (len(curve) - 1))]
            if curve[int(t * (len(curve) - 1))][0] > 15.5:
                continue
            r = 1.0 + sa / arc[-1] * 1.4
            phase = sa % 3.4
            if phase < 0.9:
                if abs(d) <= r - 0.6:
                    s.put(x, y, bone[0])
            elif abs(d) <= r + 0.3:
                s.put(x, y, bone[3] if d < -r * 0.35 else bone[1] if d > r * 0.45 else bone[2])
            elif 1.7 <= phase <= 2.6 and -(r + 2.0) <= d < 0:
                s.put(x, y, bone[2])
    # skull facing up-right: cranium, snout, open jaw, fangs, eye
    SKULL = [  # k socket, e glowing eye, g eye glint, f fang, m dark open mouth
        "....bbbbb.......",
        "..bbbbbbbbbb....",
        ".bbbkkkbbbbbbbb.",
        "bbbkegkbbbbbbbbb",
        "bbbbkkbbbbbbbbbf",
        "bbbbbbbfmmfmmmff",
        "bbbbbbbfmmfmmmf.",
        ".bbbbbmmmfmmmfm.",
        "..bbbbmfmfmmmf..",
        "...bbbbbbbbbbb..",
        ".....bbbbbbbb...",
    ]
    ox, oy = 16, 1
    pts = set()
    marks_ = {}
    for j, row in enumerate(SKULL):
        for i, ch in enumerate(row):
            if ch != ".":
                pts.add((ox + i, oy + j))
                marks_[(ox + i, oy + j)] = ch
    for (x, y), ch in marks_.items():
        if ch == "k":
            c = C("2a1a10")                     # eye socket (a void)
        elif ch == "e":
            c = C("ff3a1a")                     # glowing red eye
        elif ch == "g":
            c = C("ffd070")
        elif ch == "m":
            c = C("3a0c0c")                     # the open mouth
        elif ch == "f":
            c = bone[3]
        else:
            tl = (x - 1, y) not in pts or (x, y - 1) not in pts
            br = (x + 1, y) not in pts or (x, y + 1) not in pts
            c = bone[2]
            if tl and not br:
                c = bone[3]
            elif br:
                c = bone[1]
        s.put(x, y, c)
    R.finish_item(s, bone, red)
    return s


# --- Ryujin Jakka ------------------------------------------------------------
YAMA_ITO = rp("5a3478", dark=0.45, light=0.6)
YAMA_SAME = rp("c8a0e8", 2, dark=0.2, light=0.5)
FIRE = [C("b02a10"), C("f0641c"), C("ffa82a"), C("ffe066"), C("fffbd0")]   # dark..light (opaque)


def ryujin_jakka_sealed():
    """Sealed disguise: a gnarled wooden staff with knots, the hilt hidden at its foot under a purple
    cord binding and a thin bronze collar."""
    s = Sprite(32)
    oak = rp("70502e", 4, dark=0.5, light=0.45)
    cord = rp("7448a8", 4, dark=0.45, light=0.5)
    knots = {24: -1, 31: 1, 38: -1, 46: 1, 53: -1}

    def f(u, v):
        if not (1 <= u <= 61):
            return None
        lo, hi = -1, 1
        for ku, side in knots.items():
            if abs(u - ku) <= 1:
                if side < 0:
                    lo = -2 - (u == ku)
                else:
                    hi = 2 + (u == ku)
        if u <= 4:                               # the rounded butt knob
            lo, hi = -2, 2
            if u <= 1:
                lo, hi = -1, 1
        if not (lo <= v <= hi):
            return None
        if 5 <= u <= 15:                         # the hidden hilt: purple cord binding
            if u == 5:
                return oak[0]
            if (u + v) % 6 == 0:
                return cord[0]                   # cord turns
            return cord[3] if v < 0 else cord[2] if v == 0 else cord[1]
        if 16 <= u <= 17:                        # thin bronze collar
            return BRONZE[3] if v < 0 else BRONZE[2] if v == 0 else BRONZE[1]
        if u in knots and v in (lo, hi) and abs(v) >= 2:
            return oak[0] if v > 0 else oak[2]   # knot
        if u <= 4:
            return oak[3] if v < 0 else oak[1]
        if v == -1 and u % 8 == 3:
            return oak[3]                        # grain glint
        if v == 0 and u % 5 == 2:
            return oak[1]                        # grain line
        if v < 0:
            return oak[3] if v == -1 and u % 8 in (2, 4) else oak[2]
        if v >= 1:
            return oak[1]
        return oak[2]

    paint_uv(s, f)
    R.finish_item(s, oak, cord, BRONZE)
    return s


# (u at the root, height in v, lean toward the tip): separate tongues of flame
# hugging the blade, a little taller off the back than under the edge
FLAME_BACK = [(26, 5, 0.7), (31, 7, 0.8), (37, 6, 0.8), (42, 7, 0.7), (48, 6, 0.6), (53, 5, 0.5),
              (58, 3, 0.4)]
FLAME_EDGE = [(28, 4, 0.7), (34, 5, 0.7), (40, 4, 0.6), (46, 5, 0.6), (52, 3, 0.5)]


def _flame_tongue(u, d, root, h, lean, base_w=3.0):
    """Colour of a flame tongue at distance d (1..h) out from the blade, or None:
    white-yellow heart, then yellow, then orange, red only on the thin outer tip (hard bands)."""
    if not (1 <= d <= h):
        return None
    t = d / h
    cu = root + d * lean
    hw = base_w * (1 - t) + 0.4
    off = abs(u - cu)
    if off > hw:
        return None
    if d == h:
        return FIRE[0] if h >= 4 else FIRE[1]   # the thin tip
    if off <= hw * 0.4 and t < 0.5:
        return FIRE[4]                           # white-yellow heart
    if t < 0.7:
        return FIRE[3] if off <= hw * 0.7 else FIRE[2]
    return FIRE[2] if off <= hw * 0.5 else FIRE[1]


def ryujin_jakka():
    """Shikai: a clean bright-steel katana (white-hot edge, orange heat strip along it), a round bronze
    tsuba, purple grip, wreathed in separate tongues of flame drawn after the outline."""
    s = Sprite(32)
    bright = rp("c4ccd6", 4, dark=0.3, light=0.85)
    hot = rp("ffa82a", 3, dark=0.25, light=0.8)

    def flames(u, v):
        if v < -1:
            for root, h, lean in FLAME_BACK:
                c = _flame_tongue(u, -v - 1, root, h, lean)
                if c is not None:
                    return c
        if v > 2:
            for root, h, lean in FLAME_EDGE:
                c = _flame_tongue(u, v - 2, root, h, lean, 2.4)
                if c is not None:
                    return c
        return None

    def blade_f(u, v):
        e = {-1: 60, 0: 60, 1: 59, 2: 57}.get(v)
        if e is None or not (24 <= u <= e):
            return None
        if v == 2:
            return hot[2]                        # white-hot edge
        if v == 1:
            return hot[1]                        # orange heat strip along the edge
        if v == -1:
            return bright[3] if 38 <= u <= 48 else bright[2]
        return bright[1]

    paint_uv(s, first(blade_f, wrap(7, 20, YAMA_ITO, YAMA_SAME), cap(5, 6, BRONZE)))
    face_stamp(s, ROUND_GUARD, 22, BRONZE, sep=True)
    rim = R.finish_item(s, bright, hot, YAMA_ITO, YAMA_SAME, BRONZE)
    fire = Sprite(32)
    paint_uv(fire, flames)
    for p, c in fire.px.items():
        # fire sits round the sword, never over it; along the blade it may cover the outline so the
        # tongues rise straight off the steel
        if not s.has(*p) or (p in rim and uv(*p)[0] >= 27):
            s.put(*p, c)
    return s


def zanka_no_tachi():
    """Bankai: a thin, ancient, charred black blade with one thin white-hot edge line, a scorched guard
    and a burnt-purple grip."""
    s = Sprite(32)
    char = R.soft_ramp("2a2530", 4, spread=0.45)
    ember = rp("ffb060", 3, dark=0.3, light=0.8)
    scorched = rp("5a4224", 4, dark=0.45, light=0.55)
    ito = rp("3a2462", 4, dark=0.4, light=0.6)
    same = rp("8a6ab8", 2, dark=0.25, light=0.4)

    def blade_f(u, v):
        e = {-1: 59, 0: 60, 1: 59}.get(v)
        if e is None or not (25 <= u <= e):
            return None
        if v == 1:
            return ember[2] if u % 8 == 3 else ember[1]  # the white-orange edge line
        if v == -1:
            return char[3] if u % 9 == 4 else char[2]   # ash-grey flecks on the lit flat
        return char[1]

    def guard(u, v):
        if ((u - 22) / 1.7) ** 2 + (v / 3.4) ** 2 <= 1.0:
            return scorched[3] if v <= -2 else (scorched[1] if v >= 2 else scorched[2])
        return None
    paint_uv(s, first(blade_f, guard, wrap(7, 20, ito, same), cap(5, 6, scorched)))
    R.finish_item(s, char, ember, scorched, ito, same)
    return s


# --- Shinso ------------------------------------------------------------------
GIN_ITO = rp("6a9ae0", dark=0.45, light=0.6)
GIN_SAME = rp("ffffff", 2, dark=0.08, light=0.5)
GIN_STEEL = rp("b4bcc8", 4, dark=0.4, light=0.85)


def _gin_hilt():
    return first(habaki(22, 23, GIN_STEEL), wrap(10, 20, GIN_ITO, GIN_SAME), cap(8, 9, GIN_STEEL))


def shinso_sealed():
    """Sealed: Gin's short wakizashi (the shortest blade of the sealed swords), a silver S-scroll guard,
    a light-blue grip."""
    s = Sprite(32)
    paint_uv(s, first(katana(24, 47), _gin_hilt()))
    face_stamp(s, S_GUARD, 21, GIN_STEEL)
    R.finish_item(s, STEEL, GIN_STEEL, GIN_ITO, GIN_SAME)
    return s


def shinso():
    """Shikai: the same short blade, now lit from within: a white core, pale blue sides, a blue outline."""
    s = Sprite(32)
    core = rp("8cc4f0", 4, dark=0.35, light=0.95)

    def blade_f(u, v):
        e = {-2: 44, -1: 46, 0: 47, 1: 43}.get(v)
        if e is None or not (24 <= u <= e):
            return None
        return core[3] if v == 0 else core[2] if v < 0 else core[1]

    paint_uv(s, first(blade_f, _gin_hilt()))
    face_stamp(s, S_GUARD, 21, GIN_STEEL)
    R.finish_item(s, core, GIN_STEEL, GIN_ITO, GIN_SAME)
    return s


def kamishini_no_yari():
    """Bankai: Shinso's shape in silver-white, short streaks of light past the tip where the blade has
    shot out and back (opaque, drawn after the outline)."""
    s = Sprite(32)
    silver = rp("c4cad6", 4, dark=0.3, light=0.95)

    def blade_f(u, v):
        e = {-2: 44, -1: 46, 0: 47, 1: 43}.get(v)
        if e is None or not (24 <= u <= e):
            return None
        if v == -2:
            return silver[3]
        if v == -1:
            return silver[3] if 34 <= u <= 40 else silver[2]
        return silver[2] if v == 0 else silver[1]

    def dashes(u, v):                            # three short dashes, shrinking away from the tip
        if v == 0 and (50 <= u <= 54 or 56 <= u <= 58 or u == 61):
            return silver[3] if u not in (54, 58) else silver[1]
        return None

    paint_uv(s, first(blade_f, _gin_hilt()))
    face_stamp(s, S_GUARD, 21, GIN_STEEL)
    R.finish_item(s, silver, GIN_STEEL, GIN_ITO, GIN_SAME)
    fx = Sprite(32)
    paint_uv(fx, dashes)
    for p, c in fx.px.items():
        s.put(*p, c)
    return s


# --- Benihime ----------------------------------------------------------------
CANE = rp("6e4830", 4, dark=0.5, light=0.5)
CRIMSON = rp("d01c3a", 4, dark=0.45, light=0.55)


def benihime_sealed():
    """Sealed: Urahara's sword-cane, smooth dark varnished wood, a crooked handle with a silver cap,
    silver collar and foot."""
    s = Sprite(32)
    silver = rp("b4bcc6", 4, dark=0.4, light=0.85)

    def f(u, v):
        if 16 <= u <= 61 and -1 <= v <= 1:
            if u >= 59:
                return silver[3] if v < 0 else silver[2] if v == 0 else silver[1]   # silver foot
            if 20 <= u <= 22:
                if u == 21 and v == 0:
                    return silver[0]             # the seam the blade draws from
                return silver[3] if v < 0 else silver[2] if v == 0 else silver[1]   # silver collar
            if v == -1:
                return CANE[3] if u % 8 in (4, 5) else CANE[2]       # varnish gleams
            return CANE[1] if v == 0 else CANE[0]
        return None

    paint_uv(s, f)
    # the crook: a wide J, the shaft running on down, bottoming out and curling back up,
    # a silver cap on its end
    path = thick_path([(7, 24), (4, 27), (3, 28), (3, 29), (4, 30), (6, 30), (7, 29), (8, 28)])
    for (x, y) in path:
        if not s.has(x + 1, y):
            s.put(x + 1, y, CANE[1])
        if not s.has(x, y + 1):
            s.put(x, y + 1, CANE[0])
    for (x, y) in path:
        s.put(x, y, CANE[2] if y < 29 or x < 5 else CANE[1])
    for (x, y, c) in [(8, 27, 3), (9, 27, 2), (9, 28, 1)]:
        s.put(x, y, silver[c])
    R.finish_item(s, CANE, silver)
    return s


def _benihime_body(s, stitched=False):
    """Benihime's black blade with a silver edge, slanted tip, crimson-diamond hilt bent like a cane,
    crimson tassel, and the gold U guard lined with crimson. Returns the ramps used."""
    black = R.soft_ramp("2a2a34", 4, spread=0.45)
    edge = rp("c4ccd4", 3, dark=0.3, light=0.85)
    gold = rp("e8b830", 4, dark=0.45, light=0.6)
    hilt = rp("2e2e38", 3, dark=0.35, light=0.6)

    def blade_f(u, v):
        e = {-1: 61, 0: 60, 1: 59, 2: 58}.get(v)   # straight, tip cut on a slant
        if e is None or not (24 <= u <= e):
            return None
        if stitched and 29 <= u <= 57:
            # crimson seam down the black blade, closed by cross-stitches (an X every 4 u)
            if v == 0 and u % 8 == 0:
                return CRIMSON[3]                # crossing point
            if v in (-1, 1) and u % 8 in (1, 7):
                return CRIMSON[2]                # the arms of each X
            if v == 0:
                return CRIMSON[0]                # the seam itself, dark against the black
        if v == 2:
            return edge[2] if 36 <= u <= 46 else edge[1]
        if v == 1:
            return edge[0]
        return black[3] if v == -1 and 36 <= u <= 46 else black[2] if v == -1 else black[1]

    paint_uv(s, first(blade_f, wrap(12, 23, hilt, CRIMSON)))
    # the hilt's end bends down (a cane-like crook), grey pommel cap, crimson tassel
    for (x, y) in thick_path([(5, 26), (4, 27), (4, 29)]):
        s.put(x, y, hilt[2])
        s.put(x + 1, y, hilt[0] if y > 26 else hilt[1])
    s.put(4, 28, CRIMSON[2])
    s.put(4, 30, edge[2])
    s.put(5, 30, edge[0])
    for (x, y, c) in [(6, 30, 3), (6, 31, 2), (7, 31, 1), (5, 31, 2)]:
        s.put(x, y, CRIMSON[c])
    # gold U guard round the base of the blade, open toward the tip,
    # with a crimson band inlaid along its inside
    cx, cy = 12.0, 19.0
    for y in range(13, 26):
        for x in range(6, 19):
            dx, dy = x - cx, y - cy
            r = math.hypot(dx, dy)
            if not (2.0 <= r <= 3.75):
                continue
            if (dx - dy) / max(r, 0.01) > 0.75:      # the open mouth facing up-right
                continue
            if r < 2.8:
                s.put(x, y, CRIMSON[2] if dx + dy < 0 else CRIMSON[1])
            else:
                s.put(x, y, gold[3] if dx + dy < -1.0 else gold[1] if dx + dy > 2.0 else gold[2])
    return black, edge, gold, hilt


def benihime():
    """Shikai: black blade, silver edge, slanted tip, crimson U guard, red tassel."""
    s = Sprite(32)
    ramps = _benihime_body(s)
    R.finish_item(s, CRIMSON, *ramps)
    return s


def benihime_aratame():
    """Bankai: Benihime's black blade sewn with a crimson cross-stitched seam, gold guard."""
    s = Sprite(32)
    ramps = _benihime_body(s, stitched=True)
    R.finish_item(s, CRIMSON, *ramps)
    return s


# --- Suzumebachi -------------------------------------------------------------
HGOLD = rp("f4cc40", 4, dark=0.45, light=0.6)
HBLACK = rp("2a2a30", 3, dark=0.35, light=0.7)


def suzumebachi_sealed():
    """Sealed: a short wakizashi whose blade widens toward the tip like a dao, a small black oval guard,
    a yellow ito over black diamonds, and a black ring at the pommel."""
    s = Sprite(32)
    blade = katana(24, 47)

    def blade_f(u, v):
        if v == -3 and 36 <= u <= 44:
            return STEEL[4] if u < 42 else STEEL[3]      # the widening back
        if v == -2 and u < 36:
            return None
        return blade(u, v)

    def guard(u, v):
        if ((u - 22) / 1.4) ** 2 + (v / 2.8) ** 2 <= 1.0:
            return HBLACK[2] if v <= -1 else HBLACK[0]
        return None

    paint_uv(s, first(blade_f, guard, wrap(10, 20, HGOLD, rp("2a2a30", 2, dark=0.2, light=0.4)),
                      cap(8, 9, HGOLD)))
    # small black ring at the pommel (Chinese dao style)
    for (x, y) in [(2, 27), (3, 26), (4, 27), (2, 28), (4, 28), (3, 29)]:
        s.put(x, y, HBLACK[2] if y < 28 else HBLACK[0])
    R.finish_item(s, STEEL, HBLACK, HGOLD)
    return s


def suzumebachi():
    """Shikai: a black and gold armguard with gold V-stripes, a short link to a gold ring, and from the
    ring the long gold stinger banded in black."""
    s = Sprite(32)

    def armguard(u, v):
        # a chunky black armguard, gold rim, gold V-stripes pointing toward the stinger
        if not (2 <= u <= 21 and abs(v) <= 6):
            return None
        if (u <= 3 or u >= 20) and abs(v) == 6:
            return None                          # clipped corners
        if abs(v) >= 5 or u <= 3 or u >= 20:
            return HGOLD[3] if v < 0 and u > 3 else HGOLD[1] if v > 0 else HGOLD[2]
        if 6 <= u <= 18 and (u + abs(v)) % 6 in (0, 1):
            return HGOLD[2] if v < 0 else HGOLD[1]  # chevron
        return HBLACK[2] if v <= -4 else HBLACK[1] if v < 2 else HBLACK[0]

    def link(u, v):                              # short black link up to the ring
        if 22 <= u <= 24 and abs(v) <= 1:
            return HBLACK[2] if v < 0 else HBLACK[0]
        return None

    def stinger(u, v):
        if 29 <= u <= 62:
            hw = 1 if u < 52 else 0
            if abs(v) <= hw:
                if u in (36, 44, 52) or (u == 37 and v == 0) or (u == 45 and v == 0):
                    return HBLACK[1]             # thin black bands
                if v == -1 and 46 <= u <= 50:
                    return HGOLD[3]
                return HGOLD[2] if v < 0 else HGOLD[2] if v == 0 else HGOLD[1]
        return None

    paint_uv(s, first(stinger, link, armguard))
    face_stamp(s, RING, 26, HGOLD, sep=True)    # the ring the stinger hangs from
    R.finish_item(s, HGOLD, HBLACK)
    return s


def jakuho_raikoben():
    """Bankai: a giant pointed gold missile banded in black, swept fins, a small shield on top."""
    s = Sprite(32)
    body = rp("e0aa2a", 5, dark=0.5, light=0.75)        # 0 deep .. 4 light
    HW = 4

    def f(u, v):
        if 11 <= u <= 21 and HW < abs(v):        # swept fins at the back
            reach = HW + 1 + (21 - u) // 2
            if abs(v) <= reach:
                if abs(v) == reach:
                    return HGOLD[3] if v < 0 else HGOLD[1]
                return HBLACK[2] if v < 0 else HBLACK[1]
        if 29 <= u <= 39 and -8 <= v <= -5:      # small shield riding on top of the body
            if u in (29, 39) or v == -8:
                return HGOLD[3] if v < -6 else HGOLD[2]
            return HBLACK[2] if v == -7 else HBLACK[1]
        if 12 <= u <= 62:
            hw = HW if u <= 48 else max(0, round(HW * (62 - u) / 14))
            if abs(v) > hw:
                return None
            idx = {-4: 4, -3: 3, -2: 3, -1: 2, 0: 2, 1: 2, 2: 1, 3: 1, 4: 0}[v]
            if u >= 60:
                return HBLACK[2] if v < 0 else HBLACK[1]   # small black point
            if u >= 49:                          # pointed gold nose, stepped in rings
                if u in (52, 56):
                    return body[1] if v <= 0 else body[0]
                return body[min(4, idx + 1)] if v < 0 else body[idx]
            if u in (17, 18, 27, 28, 41, 42, 47, 48):
                return HBLACK[2] if v < -1 else HBLACK[1] if v < 2 else HBLACK[0]
            if u == 12:
                return HBLACK[0]                 # exhaust end
            if v == -3 and 30 <= u <= 38:
                return body[4]                   # one long gleam
            return body[idx]
        return None

    paint_uv(s, f)
    R.finish_item(s, body, HGOLD, HBLACK)
    return s


ALL = {
    "asauchi": asauchi,
    "zanpakuto_sealed": zanpakuto_sealed,
    "zangetsu": zangetsu,
    "tensa_zangetsu": tensa_zangetsu,
}

SWORDS = {  # spirit: (sealed, shikai, bankai)
    "hyorinmaru": (hyorinmaru_sealed, hyorinmaru, daiguren_hyorinmaru),
    "sode_no_shirayuki": (sode_no_shirayuki_sealed, sode_no_shirayuki, hakka_no_togame),
    "senbonzakura": (senbonzakura_sealed, senbonzakura, senbonzakura_kageyoshi),
    "zabimaru": (zabimaru_sealed, zabimaru, hihio_zabimaru),
    "ryujin_jakka": (ryujin_jakka_sealed, ryujin_jakka, zanka_no_tachi),
    "shinso": (shinso_sealed, shinso, kamishini_no_yari),
    "benihime": (benihime_sealed, benihime, benihime_aratame),
    "suzumebachi": (suzumebachi_sealed, suzumebachi, jakuho_raikoben),
}
for _forms in SWORDS.values():
    for _fn in _forms:
        ALL[_fn.__name__] = _fn


def swords_sheet(out=None, scale=8):
    """Contact sheet of the 24 spirit swords: each 8x on mid grey and on dark,
    one spirit per row (sealed, Shikai, Bankai), labelled with the item id."""
    from PIL import Image, ImageDraw, ImageFont
    out = out or os.path.join(PREVIEW_DIR, "swords.png")
    try:
        font = ImageFont.load_default(18)
    except TypeError:
        font = ImageFont.load_default()
    t = 32 * scale
    pad, label = 8, 26
    cw = 2 * t + 3 * pad
    rh = t + label + 2 * pad
    sheet = Image.new("RGBA", (cw * 3, rh * len(SWORDS)), (40, 40, 44, 255))
    d = ImageDraw.Draw(sheet)
    for r, forms in enumerate(SWORDS.values()):
        for c, fn in enumerate(forms):
            im = fn().image().resize((t, t), Image.NEAREST)
            ox, oy = c * cw + pad, r * rh + pad
            sheet.paste((139, 139, 139, 255), (ox, oy, ox + t, oy + t))
            sheet.paste((24, 24, 28, 255), (ox + t + pad, oy, ox + 2 * t + pad, oy + t))
            sheet.alpha_composite(im, (ox, oy))
            sheet.alpha_composite(im, (ox + t + pad, oy))
            d.text((ox, oy + t + 4), fn.__name__, fill=(235, 235, 235, 255), font=font)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sheet.save(out)
    return out


def main(only=None):
    for name, fn in ALL.items():
        if only is None or name in only:
            fn().save(os.path.join(ITEM_DIR, name + ".png"))


if __name__ == "__main__":
    # python weapons.py        -> the 24 spirit swords + preview/swords.png
    # python weapons.py --all  -> every held weapon texture
    new = None if "--all" in sys.argv else {f.__name__ for v in SWORDS.values() for f in v}
    main(new)
    print(swords_sheet())
