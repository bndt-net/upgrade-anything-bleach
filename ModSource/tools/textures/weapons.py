"""Held Zanpakuto item textures (32x32). Hilt bottom-left, tip top-right.

Drawn in the diagonal (u, v) frame from pixlib.uv(): u runs hilt -> tip
(0..62), v runs across the blade (negative = top-left = lit side).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pixlib import *  # noqa: E402,F401,F403


def asauchi():
    s = Sprite(32)
    steel = ramp("eef3f7", "bcc6cf", "8b97a3")
    gold = ramp("f8dc84", "d6a83c", "94661a")
    blue = ramp("4a68aa", "2b3f78", "19244a")
    same = C("dfe4ea")

    def f(u, v):
        # blade with angled kissaki
        end = {-1: 58, 0: 58, 1: 55}.get(v, -1)
        if 27 <= u <= end:
            if u >= 49 and u % 6 == 1 and v == -1:
                return C("ffffff")
            return steel[v + 1]
        # habaki (blade collar)
        if 25 <= u <= 26 and abs(v) <= 1:
            return gold[1] if v < 1 else gold[2]
        # oval tsuba
        if ((u - 23) / 1.6) ** 2 + (v / 3.7) ** 2 <= 1.0:
            return gold[0] if v <= -2 else (gold[2] if v >= 2 else gold[1])
        # wrapped hilt
        if 9 <= u <= 21 and abs(v) <= 1:
            if v == 0 and u % 4 == 1:
                return same
            if v != 0 and u % 4 == 3:
                return blue[0]
            return blue[v + 1]
        # kashira (pommel cap)
        if 7 <= u <= 8 and abs(v) <= 1:
            return gold[1] if v < 1 else gold[2]
        return None

    paint_uv(s, f)
    s.outline(keep=0.3)
    return s


def zanpakuto_sealed():
    s = Sprite(32)
    steel = ramp("f1f5f8", "ccd4db", "aab4be", "838e9a", "c6cfd7")
    bronze = ramp("e8b866", "b47a30", "7a4a18")
    red = ramp("b4573c", "84321f", "521a12")
    cream = C("e2d2b0")

    def f(u, v):
        end = {-2: 58, -1: 60, 0: 60, 1: 58, 2: 56}.get(v, -1)
        if 23 <= u <= end:
            if v == -2 and u % 7 == 3 and u > 40:
                return C("ffffff")
            return steel[v + 2]
        if 20 <= u <= 22 and abs(v) <= 5:
            if u == 20 or v >= 4:
                return bronze[2]
            if v <= -4 or u == 22 and v < 0:
                return bronze[0]
            return bronze[1]
        if 6 <= u <= 19 and abs(v) <= 1:
            if v == 0 and u % 4 == 0:
                return cream
            if v != 0 and u % 4 == 2:
                return red[0]
            return red[v + 1]
        if 4 <= u <= 5 and abs(v) <= 1:
            return bronze[1] if v < 1 else bronze[2]
        return None

    paint_uv(s, f)
    s.outline(keep=0.3)
    return s


def ribbon(s, pts, light, shade):
    path = thick_path(pts)
    for x, y in path:
        s.put(x, y, light)
        s.put(x, y + 1, shade)
    return path


def zangetsu():
    """Shikai Zangetsu: huge khyber-knife cleaver, black body, broad silver edge,
    no guard, bandaged tang, short loose ribbon from the pommel."""
    s = Sprite(32)
    black = ramp("5a5a66", "34343e", "24242c", "141418")
    silver = ramp("ffffff", "e2e6ea", "b4bcc4", "8a929c")
    cloth = ramp("f6f6f0", "dadad0", "a4a49a")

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
                    return silver[0]                # highlight line along the band
                if v == V_HI or tipd < 0.9:
                    return silver[3]
                return silver[1] if v < V_HI - 1 and tipd > 1.6 else silver[2]
            if v < v_lo(u) + 1:
                return black[0]                     # lit spine
            if u == 18:
                return black[1]
            if v == V_HI - 4:
                return C("aab2be")                  # light grind line where black meets silver
            if v == V_HI - 5:
                return black[3]                     # shadow just above the grind
            if (v == -5 and 22 <= u <= 40) or (v == -2 and u % 6 == 0):
                return black[1]                     # faint sheen
            return black[2]
        if 7 <= u <= 17 and -2 <= v <= 1:          # bandaged tang
            if (u - v) % 4 == 0:
                return cloth[2]
            return cloth[0] if v <= -1 else cloth[1] if v == 0 else cloth[2]
        if 5 <= u <= 6 and -2 <= v <= 1:
            return cloth[1] if v < 1 else cloth[2]
        return None

    paint_uv(s, f)
    # short loose ribbon hanging from the pommel
    for (x, y, c) in [(2, 29, 0), (3, 29, 1), (2, 30, 0), (3, 30, 2), (3, 31, 1), (4, 31, 2),
                      (1, 30, 1), (1, 31, 2)]:
        s.put(x, y, cloth[c])
    s.outline(keep=0.3)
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
    """Bankai: slim black daito, grey edge line, left-facing manji guard,
    red diamond wrap, three-link broken chain from the pommel."""
    s = Sprite(32)
    blk = [C("8e8e9c"), C("1a1a20"), C("0e0e12")]
    hilt = ramp("34343c", "1e1e23", "111114")
    red = C("d02a34")
    dred = C("7a141c")
    steel = ramp("d4d4de", "94949f", "56565f")

    def f(u, v):
        end = {-2: 61, -1: 61, 0: 60, 1: 59, 2: 58}.get(v, -1)
        if 26 <= u <= end:
            if v == -2:
                return C("c4c4d0") if u % 10 == 5 else blk[0]   # grey back edge
            if v == 2:
                return C("e0303c") if u % 9 else C("ff7a80")   # thin red edge line
            return blk[1] if v < 1 else blk[2]
        if 8 <= u <= 25 and abs(v) <= 1:
            if v == 0 and u % 4 == 0:
                return red
            if v != 0 and u % 4 == 2:
                return dred
            return hilt[v + 1]
        if 6 <= u <= 7 and abs(v) <= 1:
            return steel[1] if v < 1 else steel[2]
        return None

    paint_uv(s, f)
    # three chain links curling from the pommel (side-on, ring, broken ring)
    for p in [(2, 28), (2, 29)]:
        s.put(*p, steel[1])
    s.put(2, 28, steel[0])
    for p in [(3, 30), (4, 30), (5, 30), (3, 31), (5, 31), (4, 31)]:
        s.put(*p, None)
    ring = [(1, 30), (2, 30), (3, 30), (1, 31), (3, 31)]
    for p in ring:
        s.put(*p, steel[1])
    s.put(1, 30, steel[0])
    s.put(2, 31, None)
    for p in [(4, 29), (5, 28), (6, 28), (6, 29)]:   # broken link, curling up
        s.put(*p, steel[1])
    s.put(5, 28, steel[0])
    # manji guard (7x7), centred on the blade line
    ox, oy = 9, 16
    g = Sprite(32)
    g.stamp(MANJI, {"m": C("ffffff")}, ox, oy)
    shape = set(g.px)
    for (x, y) in shape:
        for dx, dy in N8:
            q = (x + dx, y + dy)
            if q not in shape and s.has(*q):
                s.put(*q, C("0a0a0d"))
    for (x, y) in shape:
        lit = (x - 1, y) not in shape or (x, y - 1) not in shape
        s.put(x, y, C("d2d2dc") if lit else C("80808e"))   # grey-edged guard
    s.outline(C("08080a"))
    return s


# ===========================================================================
# The eight other Zanpakuto spirits: sealed / Shikai / Bankai.
# Look per sword: Research/ResearchLibrary.md, "Zanpakuto roster and Senkaimon".
# ===========================================================================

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


def blade(u0, ends, pal, hl=None, every=7, phase=3, hl_from=36):
    """Straight blade: ends = {v: last u}; pal indexed from the lowest v."""
    vmin = min(ends)

    def f(u, v):
        e = ends.get(v)
        if e is None or not (u0 <= u <= e):
            return None
        if hl is not None and v == vmin and u >= hl_from and u % every == phase:
            return hl
        return pal[v - vmin]
    return f


def wrap(u0, u1, pal, diamond, cross, step=4, bend=None):
    """Cord-wrapped hilt, 2px wide; pal = lit, mid, shade."""
    def f(u, v):
        if bend:
            v -= bend(u)
        if u0 <= u <= u1 and -1 <= v <= 1:
            if v == 0 and u % step == 0:
                return diamond
            if v != 0 and u % step == 2:
                return cross
            return pal[v + 1]
        return None
    return f


def cap(u0, u1, lit, shade, half=1):
    def f(u, v):
        if u0 <= u <= u1 and abs(v) <= half:
            return lit if v < 1 else shade
        return None
    return f


def face_stamp(s, rows, u, pal, sep=None, v=0):
    """A guard seen face-on, centred on the blade line at u. 'g' = metal,
    'o' = see-through hole (clears what is under it), '.' = untouched."""
    h, w = len(rows), len(rows[0])
    cx, cy = at(u, v)
    ox, oy = cx - w // 2, cy - h // 2
    shape = set()
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch == "g":
                shape.add((ox + i, oy + j))
            elif ch == "o":
                s.put(ox + i, oy + j, None)
    if sep is not None:
        for (x, y) in shape:
            for dx, dy in N8:
                q = (x + dx, y + dy)
                if q not in shape and s.has(*q):
                    s.put(*q, sep)
    for (x, y) in shape:
        tl = (x - 1, y) not in shape or (x, y - 1) not in shape
        br = (x + 1, y) not in shape or (x, y + 1) not in shape
        c = pal[1]
        if tl and not br:
            c = pal[0]
        elif br and not tl:
            c = pal[2]
        s.put(x, y, c)
    return shape


def chain(s, pts, lit, dark, hole=None):
    """Alternating ring / side-on links along a polyline."""
    path = thick_path(pts)
    for i, (x, y) in enumerate(path):
        s.put(x, y, lit if i % 2 == 0 else dark)
    return path


def aura(s, col, ring=1):
    """Soft glow: rings of translucent colour around everything drawn."""
    for r in range(ring):
        a = col[3] if r == 0 else col[3] // 2
        add = {}
        for (x, y) in list(s.px):
            for dx, dy in N4:
                p = (x + dx, y + dy)
                if p not in s.px and s.inb(*p):
                    add[p] = col[:3] + (a,)
        s.px.update(add)


def _rot(rows):
    """Turn a stamp a quarter turn clockwise."""
    return ["".join(rows[len(rows) - 1 - j][i] for j in range(len(rows))) for i in range(len(rows[0]))]


# cherry petal, 3x3: two lobes with the notch between them, pale centre, pointed base
_PETAL = ["m.m", "mcm", ".d."]
PETAL_SHAPES = [_PETAL, _rot(_PETAL), _rot(_rot(_PETAL)), _rot(_rot(_rot(_PETAL))),
                ["lm", ".d"],                    # 4: a petal turned edge-on
                ["l.", "md"]]                    # 5: edge-on, the other way
PETAL_CENTRE = C("fff0f6")


def petal(s, x, y, kind, pal):
    """Cherry-blossom petal with (x, y) its top-left corner; pal = light, mid, deep.
    kind 0-3: notch up / right / down / left; 4-5: edge-on slivers."""
    cols = {"l": pal[0], "m": pal[1], "d": pal[2], "c": PETAL_CENTRE}
    rows = PETAL_SHAPES[kind]
    first_m = True
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch == ".":
                continue
            c = cols[ch]
            if ch == "m" and first_m:            # the lobe facing the light
                c, first_m = pal[0], False
            s.put(x + i, y + j, c)


STEEL = ramp("eef3f7", "bcc6cf", "8b97a3")
BRONZE = ramp("f0c070", "c08838", "7a5018")
WHITE = C("ffffff")

STAR4 = [
    "...g...",
    "...g...",
    "..ggg..",
    "ggggggg",
    "..ggg..",
    "...g...",
    "...g...",
]
STAR8 = [
    "g...g...g",
    ".g..g..g.",
    "..ggggg..",
    "..ggggg..",
    "ggggggggg",
    "..ggggg..",
    "..ggggg..",
    ".g..g..g.",
    "g...g...g",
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


# --- Hyorinmaru --------------------------------------------------------------
HYO_WRAP = ramp("8ae6f4", "3cb4d0", "1e7896")
HYO_DIAMOND = C("eaffff")
HYO_CROSS = C("145a72")
ICE = ramp("ffffff", "d6f4fc", "9edcf0", "5eaed0", "3a7ea8")
GOLD_STAR = ramp("ffe8a0", "e0a848", "8a5a1a")


def _hyo_sword(frost=False):
    s = Sprite(32)

    def blade_f(u, v):
        ends = {-1: 61, 0: 61, 1: 58}
        e = ends.get(v)
        if e is None or not (24 <= u <= e):
            return None
        if frost and u <= 38 - abs(v) * 2:
            # white frost creeping up the lower blade from the guard
            return WHITE if v == -1 or (u + v) % 5 == 0 else ICE[1] if v == 0 else ICE[2]
        if v == -1 and u >= 36 and u % 7 == 3:
            return WHITE
        return STEEL[v + 1]

    # (u, v): shade -- small ice crystals jutting forward from both sides above the guard
    CRYSTALS = {(26, -2): 1, (27, -3): 1, (28, -4): 0, (31, -3): 0, (30, -2): 1,
                (26, 2): 2, (27, 3): 1, (30, 2): 2, (31, 3): 2, (32, 4): 1}

    def rime(u, v):
        if frost and (u, v) in CRYSTALS:
            return (WHITE, ICE[1], ICE[3])[CRYSTALS[(u, v)]]
        return None

    paint_uv(s, first(blade_f, rime, cap(22, 23, BRONZE[0], BRONZE[2]),
                      wrap(6, 19, HYO_WRAP, HYO_DIAMOND, HYO_CROSS), cap(4, 5, BRONZE[1], BRONZE[2])))
    return s


def hyorinmaru_sealed():
    s = _hyo_sword()
    face_stamp(s, STAR4, 21, BRONZE)
    s.outline(keep=0.3)
    return s


def hyorinmaru():
    """Shikai: frosted blade, crescent blade on a long chain from the pommel."""
    s = _hyo_sword(frost=True)
    face_stamp(s, STAR4, 21, BRONZE)
    steel_c = ramp("d0d8e0", "7c8794")
    chain(s, [(3, 29), (5, 31), (12, 31), (17, 29), (19, 28)], steel_c[0], steel_c[1])
    # crescent blade (moon shape, horns up-right)
    outer = ellipse_set(24, 26, 5.2, 4.2)
    inner = ellipse_set(26.5, 23.5, 4.6, 4.0)
    moon = outer - inner
    for (x, y) in moon:
        edge = (x + 1, y) in inner or (x, y + 1) in inner or (x + 1, y - 1) in inner
        s.put(x, y, WHITE if edge else (STEEL[1] if x + y < 50 else STEEL[2]))
    s.outline(keep=0.3)
    return s


WING_ROOT = (7, 17)
WING_TIPS = [(6, 1), (1, 4), (0, 12)]            # three crystal fingers fanning up and back


def daiguren_hyorinmaru():
    """Bankai: an ice blade running out of an ice dragon's open jaws at the guard,
    a three-finger crystal wing spreading behind it, gold star guard."""
    s = Sprite(32)
    rx, ry = WING_ROOT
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
            s.put(x, y, WHITE if i >= n - 2 else ICE[1])
            if i < n * 0.7:
                s.put(x + 1, y, ICE[3])          # shaded side of the shaft
                if i % 4 == 2:
                    s.put(x, y, ICE[0])          # glint on each joint

    def blade_f(u, v):
        e = {-1: 61, 0: 61, 1: 58}.get(v)
        if e is None or not (24 <= u <= e):
            return None
        if v == -1 and u % 7 == 3:
            return WHITE
        return (ICE[1], ICE[2], ICE[3])[v + 1]

    SPIKES = {(36, -2), (37, -3), (44, -2), (45, -3), (52, -2), (40, 2), (48, 2)}

    def spikes(u, v):
        return (ICE[0] if v < -2 else ICE[1] if v < 0 else ICE[2]) if (u, v) in SPIKES else None

    DARK = C("143654")

    def head(u, v):
        # dragon head (deeper blue than the blade) round the base of the blade,
        # jaws open toward the tip, the blade running out of its mouth
        if 19 <= u <= 25 and abs(v) <= 5 - (u == 19) - (u == 25):
            if (u, v) in ((22, -2), (23, -3)):
                return C("e0283a") if u == 22 else C("ff8a94")   # Hyorinmaru's red eye
            if v <= -4 + (u == 19):
                return ICE[1]                    # lit brow
            return ICE[3] if v < 1 else ICE[4]
        if 26 <= u <= 34 and -5 <= v <= -2:      # upper jaw, long snout
            top = -5 + (u - 26) // 3
            if v < top:
                return None
            if v == -2:                          # the open mouth: dark gum, white fangs
                return WHITE if u % 4 == 0 else DARK
            return WHITE if v == top else ICE[2]
        if 26 <= u <= 31 and 2 <= v <= 5:        # lower jaw, dropped open
            if v > 5 - (u - 26) // 2:
                return None
            if v == 2:
                return WHITE if u % 4 == 0 else DARK
            return ICE[3] if v < 4 else ICE[4]
        return None

    paint_uv(s, first(spikes, blade_f, wrap(6, 15, HYO_WRAP, HYO_DIAMOND, HYO_CROSS),
                      cap(4, 5, GOLD_STAR[1], GOLD_STAR[2])))
    hs = Sprite(32)
    paint_uv(hs, head)
    for (x, y) in hs.px:                         # keep the head apart from the wing
        for dx, dy in N4:
            q = (x + dx, y + dy)
            if q not in hs.px and s.has(*q) and uv(*q)[0] < 26 and abs(uv(*q)[1]) > 1:
                s.put(*q, DARK)
    s.px.update(hs.px)
    face_stamp(s, STAR4, 17, GOLD_STAR, sep=DARK)
    s.outline(DARK)
    return s


# --- Sode no Shirayuki -------------------------------------------------------
RUKIA_WRAP = ramp("a84458", "7a2a3e", "4a1626")
SNOW = ramp("ffffff", "eef3fa", "ccd8e6", "9eb0c6")


def sode_no_shirayuki_sealed():
    """Sealed: ordinary katana, maroon-brown wrap, pale gold rectangular guard
    with cut-in corners and curved slits either side of the blade."""
    s = Sprite(32)
    gold = ramp("fff0b0", "e2bc62", "9a7228")

    def guard(u, v):
        if 18 <= u <= 23 and abs(v) <= 6:
            if u in (18, 23) and abs(v) >= 5:
                return None                      # inward-curved corners
            if 19 <= u <= 22 and abs(v) == 3:
                return None                      # curved slits
            if u == 18 or v >= 5:
                return gold[2]
            if v <= -5 or u == 23:
                return gold[0]
            return gold[1]
        return None

    paint_uv(s, first(blade(24, {-1: 60, 0: 60, 1: 57}, STEEL, WHITE), guard,
                      wrap(6, 17, RUKIA_WRAP, C("ffe8ee"), RUKIA_WRAP[2]),
                      cap(4, 5, gold[1], gold[2])))
    s.outline(keep=0.3)
    return s


def _white_sword(s, ice=False):
    """Sode no Shirayuki's pure-white Shikai body (ice=True: Bankai glass)."""
    if ice:
        body = ramp("ffffff", "e6f8ff", "bfe9fb", "8fd3f2")
        core = C("6cc4ee")
    else:
        body = SNOW
        core = None

    def blade_f(u, v):
        e = {-2: 59, -1: 61, 0: 61, 1: 59, 2: 57}.get(v)
        if e is None or not (24 <= u <= e):
            return None
        if ice:
            if v == 0 and u < e - 1:
                return core
            if v == -2 and u % 6 == 1:
                return WHITE
            return body[1] if v < 0 else body[2] if v == 1 else body[3]
        if v == -2 and u % 7 == 3:
            return WHITE
        if v == 0 and u < e - 1:
            return C("9fd6f0")                   # ice-blue ridge line (shinogi)
        return body[min(3, abs(v) + (1 if v > 0 else 0))]

    paint_uv(s, first(blade_f, wrap(7, 19, SNOW[1:], C("ffffff"), SNOW[3]), cap(5, 6, SNOW[1], SNOW[3])))
    face_stamp(s, RING, 22, (SNOW[0], SNOW[1], SNOW[3]), sep=SNOW[3])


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
    """Shikai: all white, ring guard, long white ribbon from the pommel."""
    s = Sprite(32)
    _white_sword(s)
    # ribbon trailing from the pommel, twisting as it waves out to the right
    pts = bezier((3, 28), (10, 34), (19, 26), 80) + bezier((19, 26), (25, 22), (31, 27), 60)
    for i, (fx, fy) in enumerate(pts):
        t = i / len(pts)
        w = 1 + int(round(1.0 + math.sin(t * math.pi * 3.2 + 0.6)))
        x, y = int(round(fx)), int(round(fy))
        for k in range(w + 1):
            if (x, y + k) in s.px and k == 0:
                continue
            s.put(x, y + k, SNOW[0] if k == 0 else SNOW[1] if k < w else C("8ccfee"))   # ice-blue hem
    s.outline(C("6c7a8e"))
    return s


def hakka_no_togame():
    """Bankai: a slim blade of clear ice, snowflake guard, a short frozen ribbon,
    six-armed snowflakes hanging in the air."""
    s = Sprite(32)
    glass = ramp("ffffff", "e6f8ff", "a8dcf4", "5aaed8")

    def blade_f(u, v):
        e = {-1: 61, 0: 62, 1: 60}.get(v)
        if e is None or not (25 <= u <= e):
            return None
        if v == 0:
            return glass[2] if u < e - 1 else WHITE   # pale blue core seen through the ice
        if v == -1:
            return WHITE if u % 6 == 1 else glass[1]
        return glass[3]

    paint_uv(s, first(blade_f, wrap(8, 19, SNOW[1:], C("ffffff"), glass[2]), cap(6, 7, SNOW[1], glass[3])))
    # short frozen ribbon from the pommel
    pts = bezier((3, 28), (6, 33), (12, 31), 40)
    for (fx, fy) in pts:
        x, y = int(round(fx)), int(round(fy))
        if not s.has(x, y):
            s.put(x, y, SNOW[0])
        if not s.has(x, y + 1):
            s.put(x, y + 1, C("8ccfee"))
    face_stamp(s, SNOWFLAKE_GUARD, 21, (WHITE, glass[1], glass[3]), sep=C("3a78a8"))
    s.outline(C("3a78a8"))
    # six-armed snowflakes
    for (ox, oy) in [(14, 6), (24, 14), (26, 1)]:
        for j, row in enumerate(FLAKE):
            for i, ch in enumerate(row):
                if ch != ".":
                    s.put(ox + i, oy + j, WHITE if ch == "w" else glass[3])
    return s


# --- Senbonzakura ------------------------------------------------------------
LAV = ramp("d4c2f2", "a08ad2", "64529c")
PINK = ramp("ffbcd8", "f27cb0", "b43c78")


def _byakuya_hilt():
    return first(cap(22, 23, BRONZE[0], BRONZE[2]),
                 wrap(6, 19, LAV, C("fbf6ff"), LAV[2]),
                 cap(4, 5, BRONZE[1], BRONZE[2]))


def senbonzakura_sealed():
    s = Sprite(32)
    paint_uv(s, first(blade(24, {-1: 60, 0: 60, 1: 57}, STEEL, WHITE), _byakuya_hilt()))
    face_stamp(s, WINDOW, 21, BRONZE)
    s.outline(keep=0.3)
    return s


PETALS = [  # (x, y, kind): a stream peeling off the broken end, rising and arcing right
    (21, 8, 4), (19, 4, 1), (22, 1, 0), (26, 0, 5), (27, 3, 2), (29, 7, 3), (24, 8, 5),
    (24, 4, 1), (15, 1, 3), (30, 12, 4),
]


def senbonzakura():
    """Shikai: the lower blade whole, its broken end peeling away into petals."""
    s = Sprite(32)

    def blade_f(u, v):
        e = {-1: 40, 0: 42, 1: 37}.get(v)        # ragged break
        if e is None or not (24 <= u <= e):
            return None
        if u >= e - 1 or (u >= 36 and v == 1):
            return PINK[0] if v < 1 else PINK[1]  # steel blushing pink where it comes apart
        if v == -1 and u % 7 == 3:
            return WHITE
        return STEEL[v + 1]

    paint_uv(s, first(blade_f, _byakuya_hilt()))
    face_stamp(s, WINDOW, 21, BRONZE)
    s.outline(keep=0.3)
    for (x, y, k) in PETALS:
        petal(s, x, y, k, PINK)
    return s


def senbonzakura_kageyoshi():
    """Bankai (Senkei): a white blade edged in pink, a few petals drifting round it."""
    s = Sprite(32)
    white = ramp("ffffff", "f4f0f4", "dcd2dc")

    def light_blade(u, v):
        e = {-2: 58, -1: 61, 0: 62, 1: 61, 2: 58}.get(v)
        if e is None or not (24 <= u <= e):
            return None
        if v == -2:
            return PINK[0]                       # pink edge, lit side
        if v == 2:
            return PINK[1]                       # pink edge, shade side
        if v == -1 and u % 7 == 3:
            return WHITE
        return white[v + 1]

    paint_uv(s, first(light_blade, _byakuya_hilt()))
    face_stamp(s, WINDOW, 21, BRONZE)
    cx, cy = at(21, 0)                           # the window guard glows pink inside
    for j, row in enumerate(WINDOW):
        for i, ch in enumerate(row):
            if ch == "o":
                s.put(cx - 3 + i, cy - 3 + j, PINK[0] if (i + j) % 3 else PETAL_CENTRE)
    s.outline(C("6a1a44"))
    for (x, y, k) in [(4, 11, 1), (15, 5, 0), (24, 0, 4), (28, 8, 3), (22, 13, 2), (17, 20, 5)]:
        petal(s, x, y, k, PINK)
    return s


# --- Zabimaru ----------------------------------------------------------------
RENJI_WRAP = ramp("f04a3a", "c0201e", "74100e")


def _zabimaru_guard(u, v):
    if 19 <= u <= 22 and abs(v) <= 6:
        if abs(v) == 6 and u % 2 == 0:
            return None                          # jagged tips
        if u in (19, 22) and abs(v) <= 5 and v % 2 == 0:
            return BRONZE[2] if u == 19 else BRONZE[0]
        if u in (19, 22):
            return None                          # sawtooth faces
        return BRONZE[0] if v < 0 else BRONZE[1] if v < 4 else BRONZE[2]
    return None


def _renji_hilt():
    return first(_zabimaru_guard, wrap(6, 18, RENJI_WRAP, C("1c1010"), RENJI_WRAP[2]),
                 cap(4, 5, BRONZE[1], BRONZE[2]))


def zabimaru_sealed():
    s = Sprite(32)
    paint_uv(s, first(blade(23, {-1: 60, 0: 60, 1: 57}, STEEL, WHITE), _renji_hilt()))
    s.outline(keep=0.3)
    return s


def zabimaru():
    """Shikai: wide whip-sword of six segments, each wider than the last,
    with a forward-hooked fang on the back; a thread runs through the gaps."""
    s = Sprite(32)
    seg = ramp("ffffff", "dfe5eb", "b4bec8", "8a96a2", "66707c")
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
                    return WHITE                 # the hook's point, curling forward
                fang = u - (b - 4)               # 1..4 rising toward the front
                if 0 < fang <= 4 and -back - fang <= v < -back:
                    return seg[0] if v == -back - fang else seg[2] if fang < 4 else seg[1]
            if u > b:
                continue
            if v == -back - 1 and (u // 2) % 2 == 0 and u < b - 2:
                return seg[2]                    # saw teeth along the back
            if -back <= v <= edge:
                if v == -back:
                    return seg[0]
                if v == edge or u == b:
                    return seg[4]
                if u == a:
                    return seg[1]
                return seg[1] if v < 0 else seg[2] if v < edge - 1 else seg[3]
        if 23 <= u <= 62 and abs(v) <= 1:
            return RENJI_WRAP[1] if v < 1 else RENJI_WRAP[2]   # red gaps: the cord between segments
        return None

    paint_uv(s, first(f, _renji_hilt()))
    s.outline(keep=0.3)
    return s


def hihio_zabimaru():
    """Bankai: a giant bone snake, vertebrae curling up to a skull with a red mane."""
    s = Sprite(32)
    bone = ramp("fbf4e2", "e0d4b4", "b4a480", "7a6a4c")
    red = ramp("ff6a4a", "d8281e", "8a1010")
    curve = bezier((3, 30), (4, 14), (17, 9), 400)
    # resample by arc length: one vertebra every ~3 px, growing toward the head
    marks, acc = [0], 0.0
    for i in range(1, len(curve)):
        acc += math.dist(curve[i], curve[i - 1])
        if acc >= 3.3:
            marks.append(i)
            acc = 0.0
    # red mane bristling behind the skull (drawn first, skull covers its root)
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
        c = red[0] if d < -4 else red[2] if d > 2 else red[1]
        s.put(x, y, red[0] if (x, y) in tips else c)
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
                    s.put(x, y, bone[3])
            elif abs(d) <= r + 0.3:
                s.put(x, y, bone[0] if d < -r * 0.35 else bone[2] if d > r * 0.45 else bone[1])
            elif 1.7 <= phase <= 2.6 and -(r + 2.0) <= d < 0:
                s.put(x, y, bone[1])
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
            c = C("2a1a10")
        elif ch == "e":
            c = C("ff3a1a")                     # glowing red eye
        elif ch == "g":
            c = C("ffd070")
        elif ch == "m":
            c = C("3a0c0c")
        elif ch == "f":
            c = bone[0]
        else:
            tl = (x - 1, y) not in pts or (x, y - 1) not in pts
            br = (x + 1, y) not in pts or (x, y + 1) not in pts
            c = bone[1]
            if tl and not br:
                c = bone[0]
            elif br:
                c = bone[2]
        s.put(x, y, c)
    s.outline(keep=0.3)
    return s


# --- Ryujin Jakka ------------------------------------------------------------
WOOD = ramp("c8a066", "9a7240", "6c4a26", "48301a")
YAMA_WRAP = ramp("7a4aa0", "52306e", "301a44")
FIRE = ramp("fffbd0", "ffe066", "ffa82a", "f0641c", "b02a10")


def ryujin_jakka_sealed():
    """Sealed disguise: a gnarled wooden staff; the hilt hides at the top."""
    s = Sprite(32)
    oak = ramp("9a7448", "70502e", "4c341c", "2c1c0e")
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
                return oak[3]
            if (u + v) % 6 == 0:
                return C("3a2010")               # cord turns
            return C("a070d0") if v < 0 else C("7448a8") if v == 0 else C("46286e")
        if 16 <= u <= 17:                        # thin bronze collar
            return BRONZE[0] if v < 0 else BRONZE[1] if v == 0 else BRONZE[2]
        if u in knots and v in (lo, hi) and abs(v) >= 2:
            return oak[3] if v > 0 else oak[2]   # knot
        if u <= 4:
            return oak[0] if v < 0 else oak[2]
        if v == -1 and u % 8 == 3:
            return oak[0]                        # grain glint
        if v == 0 and u % 5 == 2:
            return oak[2]                        # grain line
        if v <= lo:
            return oak[0] if v == -1 else oak[1]
        if v >= hi:
            return oak[2]
        return oak[1]

    paint_uv(s, f)
    s.outline(keep=0.3)
    return s


def _yama_katana(s, blade_f):
    def guard(u, v):
        if ((u - 22) / 1.7) ** 2 + (v / 3.7) ** 2 <= 1.0:
            return BRONZE[0] if v <= -2 else (BRONZE[2] if v >= 2 else BRONZE[1])
        return None
    paint_uv(s, first(blade_f, guard, wrap(7, 20, YAMA_WRAP, C("c8a0e8"), YAMA_WRAP[2]),
                      cap(5, 6, BRONZE[1], BRONZE[2])))


ROUND_GUARD = [".ggg.", "ggggg", "ggggg", "ggggg", ".ggg."]
# (u at the root, height in v, lean toward the tip): separate tongues of flame
# hugging the blade, a little taller off the back than under the edge
FLAME_BACK = [(26, 5, 0.7), (31, 7, 0.8), (37, 6, 0.8), (42, 7, 0.7), (48, 6, 0.6), (53, 5, 0.5),
              (58, 3, 0.4)]
FLAME_EDGE = [(28, 4, 0.7), (34, 5, 0.7), (40, 4, 0.6), (46, 5, 0.6), (52, 3, 0.5)]


def _flame_tongue(u, d, root, h, lean, base_w=3.0):
    """Colour of a flame tongue at distance d (1..h) out from the blade, or None:
    white-yellow heart, then yellow, then orange, red only on the thin outer tip."""
    if not (1 <= d <= h):
        return None
    t = d / h
    cu = root + d * lean
    hw = base_w * (1 - t) + 0.4
    off = abs(u - cu)
    if off > hw:
        return None
    if d == h:
        return FIRE[4] if h >= 4 else FIRE[3]   # the thin tip
    if off <= hw * 0.4 and t < 0.5:
        return FIRE[0]                           # white-yellow heart
    if t < 0.7:
        return FIRE[1] if off <= hw * 0.7 else FIRE[2]
    return FIRE[2] if off <= hw * 0.5 else FIRE[3]


def ryujin_jakka():
    """Shikai: a clean bright-steel katana (white-hot edge, orange heat strip along it),
    round bronze tsuba, purple grip, wreathed in separate tongues of flame.
    Only the sword itself gets a dark outline; the fire has none."""
    s = Sprite(32)
    bright = ramp("ffffff", "e8eef4", "c4ccd6")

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
            return C("fff8e0")                   # white-hot edge
        if v == 1:
            return FIRE[2] if u % 9 else FIRE[1]  # orange heat strip along the edge
        if v == -1:
            return WHITE if u % 7 == 3 else bright[1]
        return bright[2]

    paint_uv(s, first(blade_f, wrap(7, 20, YAMA_WRAP, C("c8a0e8"), YAMA_WRAP[2]),
                      cap(5, 6, BRONZE[1], BRONZE[2])))
    face_stamp(s, ROUND_GUARD, 22, BRONZE, sep=C("3a1e0c"))
    rim = s.outline(C("2a1408"))
    fire = Sprite(32)
    paint_uv(fire, flames)
    for p, c in fire.px.items():
        # fire sits round the sword, never over it; along the blade it may cover the
        # dark rim so the tongues rise straight off the steel
        if not s.has(*p) or (p in rim and uv(*p)[0] >= 27):
            s.put(*p, c)
    return s


def zanka_no_tachi():
    """Bankai: a thin, ancient, charred black blade; one thin white-hot edge line."""
    s = Sprite(32)
    char = ramp("4a4048", "26222a", "141216")

    def blade_f(u, v):
        e = {-1: 59, 0: 60, 1: 59}.get(v)
        if e is None or not (25 <= u <= e):
            return None
        if v == 1:
            return C("fff0d8") if u % 8 == 3 else C("ffb060")  # the white-orange edge line
        return char[0] if v == -1 and u % 9 == 4 else char[1] if v == -1 else char[2]

    scorched = ramp("8a6a3a", "5a4224", "33240f")

    def guard(u, v):
        if ((u - 22) / 1.7) ** 2 + (v / 3.4) ** 2 <= 1.0:
            return scorched[0] if v <= -2 else (scorched[2] if v >= 2 else scorched[1])
        return None
    paint_uv(s, first(blade_f, guard, wrap(7, 20, ramp("5a3a8a", "3a2462", "1e1238"), C("8a6ab8"), C("120a20")),
                      cap(5, 6, scorched[1], scorched[2])))
    s.outline(C("0c0808"))
    return s


# --- Shinso ------------------------------------------------------------------
GIN_WRAP = ramp("bcd8fa", "7eaae8", "4a6eb8")   # light-blue grip


def _gin_hilt():
    return first(cap(22, 23, STEEL[0], STEEL[2]), wrap(10, 20, GIN_WRAP, C("ffffff"), GIN_WRAP[2]),
                 cap(8, 9, STEEL[1], STEEL[2]))


def shinso_sealed():
    s = Sprite(32)
    paint_uv(s, first(blade(24, {-1: 46, 0: 46, 1: 43}, STEEL, WHITE, hl_from=28), _gin_hilt()))
    face_stamp(s, S_GUARD, 21, ramp("f4f6fa", "b4bcc8", "6a7282"))
    s.outline(keep=0.3)
    return s


def shinso():
    """Shikai: the same short blade, now lit from within: white core, pale blue edges,
    crisp blue outline."""
    s = Sprite(32)
    core = ramp("ffffff", "d4eeff", "7ab8ec")

    def blade_f(u, v):
        e = {-1: 46, 0: 47, 1: 43}.get(v)
        if e is None or not (24 <= u <= e):
            return None
        return core[0] if v == 0 else core[1] if v < 0 else core[2]

    paint_uv(s, first(blade_f, _gin_hilt()))
    face_stamp(s, S_GUARD, 21, ramp("f4f6fa", "b4bcc8", "6a7282"))
    s.outline(C("2c5a96"))
    return s


def kamishini_no_yari():
    """Bankai: Shinso's shape in silver-white, short streaks of light past the tip
    where the blade has shot out and back."""
    s = Sprite(32)
    silver = ramp("ffffff", "eef0f6", "c4cad6")

    def blade_f(u, v):
        e = {-1: 46, 0: 47, 1: 43}.get(v)
        if e is None or not (24 <= u <= e):
            return None
        if v == -1 and u % 7 == 3:
            return WHITE
        return silver[v + 1]

    def dashes(u, v):                            # three short dashes, shrinking away from the tip
        if v == 0 and (50 <= u <= 54 or 56 <= u <= 58 or u == 61):
            return WHITE if u not in (54, 58) else silver[1]
        return None

    paint_uv(s, first(blade_f, _gin_hilt()))
    face_stamp(s, S_GUARD, 21, ramp("ffffff", "d4d8e2", "7a8292"))
    s.outline(C("4a5262"))
    paint_uv(s, dashes)
    s.outline(C("6a7488"), only={p for p, c in s.px.items() if uv(*p)[0] >= 50})
    return s


# --- Benihime ----------------------------------------------------------------
CANE = ramp("a07450", "764e32", "4e321e", "2c1a0e")
CRIMSON = ramp("ff5a6a", "d01c3a", "820c22")


def benihime_sealed():
    """Sealed: Urahara's sword-cane, smooth dark wood, curved handle, silver fittings."""
    s = Sprite(32)
    silver = ramp("ffffff", "c4ccd4", "7c8590")

    def f(u, v):
        if 16 <= u <= 61 and -1 <= v <= 1:
            if u >= 59:
                return silver[0] if v < 0 else silver[1] if v == 0 else silver[2]   # silver foot
            if 20 <= u <= 22:
                if u == 21 and v == 0:
                    return C("3a4048")           # the seam the blade draws from
                return silver[0] if v < 0 else silver[1] if v == 0 else silver[2]   # silver collar
            if v == -1 and u > 24 and u % 8 == 5:
                return C("b08a60")               # varnish glint
            return CANE[v + 1]
        return None

    paint_uv(s, f)
    # the crook: a wide J, the shaft running on down, bottoming out and curling back up,
    # a silver cap on its end
    path = thick_path([(7, 24), (4, 27), (3, 28), (3, 29), (4, 30), (6, 30), (7, 29), (8, 28)])
    for (x, y) in path:
        if not s.has(x + 1, y):
            s.put(x + 1, y, CANE[1])
        if not s.has(x, y + 1):
            s.put(x, y + 1, CANE[2])
    for (x, y) in path:
        s.put(x, y, CANE[0] if y < 29 or x < 5 else CANE[1])
    for (x, y, c) in [(8, 27, 0), (9, 27, 1), (9, 28, 2)]:
        s.put(x, y, silver[c])
    s.outline(keep=0.3)
    return s


def _benihime_body(s, stitched=False):
    black = ramp("4a4a56", "2a2a32", "18181e")
    edge = ramp("ffffff", "d4dae0", "9aa4ae")

    def blade_f(u, v):
        e = {-1: 61, 0: 60, 1: 59, 2: 58}.get(v)   # straight, tip cut on a slant
        if e is None or not (24 <= u <= e):
            return None
        if stitched and 29 <= u <= 57:
            # crimson seam down the black blade, closed by cross-stitches (an X every 4 u)
            if v == 0 and u % 8 == 0:
                return CRIMSON[0]                # crossing point
            if v in (-1, 1) and u % 8 in (1, 7):
                return CRIMSON[1]                # the arms of each X
            if v == 0:
                return C("4a0a14")               # the seam itself, dark against the black
        if v == 2:
            return edge[0] if u % 7 == 2 else edge[1]
        if v == 1:
            return edge[2]
        return black[0] if v == -1 else black[1]

    gold = ramp("fff0a0", "e8b830", "a07010")

    hilt_pal = ramp("3a3a44", "22222a", "121216")
    paint_uv(s, first(blade_f, wrap(12, 23, hilt_pal, CRIMSON[1], CRIMSON[2])))
    # the hilt's end bends down (a cane-like crook), grey pommel cap, crimson tassel
    for (x, y) in thick_path([(5, 26), (4, 27), (4, 29)]):
        s.put(x, y, hilt_pal[0])
        s.put(x + 1, y, hilt_pal[2] if y > 26 else hilt_pal[1])
    s.put(4, 28, CRIMSON[1])
    for (x, y, c) in [(4, 30, C("9a9aa8")), (5, 30, C("4a4a56"))]:
        s.put(x, y, c)
    for (x, y, c) in [(6, 30, 0), (6, 31, 1), (7, 31, 2), (5, 31, 1)]:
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
                s.put(x, y, CRIMSON[1] if (x + y) % 2 else CRIMSON[0])
            else:
                lit = dx + dy < -1.0
                s.put(x, y, gold[0] if lit else gold[2] if dx + dy > 2.0 else gold[1])


def benihime():
    """Shikai: black blade, silver edge, slanted tip, crimson U guard, red tassel."""
    s = Sprite(32)
    _benihime_body(s)
    s.outline(keep=0.3)
    return s


def benihime_aratame():
    """Bankai: Benihime's black blade sewn with a crimson cross-stitched seam, gold guard."""
    s = Sprite(32)
    _benihime_body(s, stitched=True)
    s.outline(C("2a0408"))
    return s


# --- Suzumebachi -------------------------------------------------------------
GOLD = ramp("fff2a0", "f4cc40", "c8961c", "86600e")
HORNET_BLACK = ramp("4a4a50", "26262a", "121214")


def suzumebachi_sealed():
    """Sealed: short wakizashi, yellow wrap, dao-like widening blade, ring pommel."""
    s = Sprite(32)

    def blade_f(u, v):
        e = {-2: 44, -1: 47, 0: 47, 1: 45}.get(v)
        if e is None or not (24 <= u <= e):
            return None
        if v == -2 and u < 36:
            return None                          # widens toward the tip
        if v == -2 or (v == -1 and u < 36 and u % 6 == 3):
            return WHITE if v == -1 else STEEL[0]
        return STEEL[v + 1] if v >= -1 else STEEL[0]

    def guard(u, v):
        if ((u - 22) / 1.4) ** 2 + (v / 2.8) ** 2 <= 1.0:
            return HORNET_BLACK[0] if v <= -1 else HORNET_BLACK[2]
        return None

    paint_uv(s, first(blade_f, guard, wrap(10, 20, GOLD[1:], HORNET_BLACK[1], GOLD[3]),
                      cap(8, 9, GOLD[0], GOLD[2])))
    # small black ring at the pommel (Chinese dao style)
    for (x, y) in [(2, 27), (3, 26), (4, 27), (2, 28), (4, 28), (3, 29)]:
        s.put(x, y, HORNET_BLACK[0] if y < 28 else HORNET_BLACK[2])
    s.outline(keep=0.3)
    return s


def suzumebachi():
    """Shikai: a black and gold armguard with gold V-stripes, a short link to a
    gold ring, and from the ring the long gold stinger."""
    s = Sprite(32)

    def armguard(u, v):
        # a chunky black armguard, gold rim, gold V-stripes pointing toward the stinger
        if not (2 <= u <= 21 and abs(v) <= 6):
            return None
        if (u <= 3 or u >= 20) and abs(v) == 6:
            return None                          # clipped corners
        if abs(v) >= 5 or u <= 3 or u >= 20:
            return GOLD[0] if v < 0 and u > 3 else GOLD[2] if v > 0 else GOLD[1]
        if 6 <= u <= 18 and (u + abs(v)) % 6 in (0, 1):
            return GOLD[1] if v < 0 else GOLD[2]  # chevron
        return HORNET_BLACK[0] if v <= -4 else HORNET_BLACK[1] if v < 2 else HORNET_BLACK[2]

    def link(u, v):                              # short black link up to the ring
        if 22 <= u <= 24 and abs(v) <= 1:
            return HORNET_BLACK[0] if v < 0 else HORNET_BLACK[2]
        return None

    def stinger(u, v):
        if 29 <= u <= 62:
            hw = 1 if u < 52 else 0
            if abs(v) <= hw:
                if u in (36, 44, 52) or (u == 37 and v == 0) or (u == 45 and v == 0):
                    return HORNET_BLACK[1]       # thin black bands
                if v == -1 and u % 5 == 0:
                    return WHITE
                return GOLD[1 + max(0, v)] if v >= 0 else GOLD[0]
        return None

    paint_uv(s, first(stinger, link, armguard))
    face_stamp(s, RING, 26, GOLD[:3], sep=HORNET_BLACK[2])   # the ring the stinger hangs from
    s.outline(C("1a1408"))
    return s


def jakuho_raikoben():
    """Bankai: a giant pointed gold missile banded in black, swept fins, a small shield on top."""
    s = Sprite(32)
    body = ramp("fff6b8", "f8d850", "e0aa2a", "a8761a", "6a4a10")
    HW = 4

    def f(u, v):
        if 11 <= u <= 21 and HW < abs(v):        # swept fins at the back
            reach = HW + 1 + (21 - u) // 2
            if abs(v) <= reach:
                if abs(v) == reach:
                    return GOLD[1] if v < 0 else GOLD[2]
                return HORNET_BLACK[0] if v < 0 else HORNET_BLACK[1]
        if 29 <= u <= 39 and -8 <= v <= -5:      # small shield riding on top of the body
            if u in (29, 39) or v == -8:
                return GOLD[0] if v < -6 else GOLD[1]
            return HORNET_BLACK[0] if v == -7 else HORNET_BLACK[1]
        if 12 <= u <= 62:
            hw = HW if u <= 48 else max(0, round(HW * (62 - u) / 14))
            if abs(v) > hw:
                return None
            idx = {-4: 0, -3: 1, -2: 1, -1: 2, 0: 2, 1: 2, 2: 3, 3: 3, 4: 4}[v]
            if u >= 60:
                return HORNET_BLACK[0] if v < 0 else HORNET_BLACK[1]   # small black point
            if u >= 49:                          # pointed gold nose, stepped in rings
                if u in (52, 56):
                    return body[3] if v <= 0 else body[4]
                return body[max(0, idx - 1)] if v < 0 else body[idx]
            if u in (17, 18, 27, 28, 41, 42, 47, 48):
                return HORNET_BLACK[0] if v < -1 else HORNET_BLACK[1] if v < 2 else HORNET_BLACK[2]
            if u == 12:
                return HORNET_BLACK[2]           # exhaust end
            if v == -3 and u % 6 == 2:
                return WHITE
            return body[idx]
        return None

    paint_uv(s, f)
    s.outline(C("1a1408"))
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
