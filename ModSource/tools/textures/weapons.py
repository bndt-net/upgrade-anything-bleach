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
                return black[3]                     # shadow where black meets silver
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
        end = {-1: 61, 0: 60, 1: 58}.get(v, -1)
        if 26 <= u <= end:
            if v == -1:
                return C("c4c4d0") if u % 10 == 5 else blk[0]
            return blk[v + 1]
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
        s.put(x, y, C("aeaebe") if lit else C("5a5a68"))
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


def petal(s, x, y, kind, pal):
    """Tiny cherry-blossom petal; pal = light, mid, deep."""
    shapes = {
        0: [(0, 0, 0), (1, 0, 1)],
        1: [(0, 0, 0), (1, 1, 2)],
        2: [(0, 0, 0), (1, 0, 1), (0, 1, 2)],
        3: [(0, 0, 1)],
        4: [(1, 0, 0), (0, 1, 1)],
    }
    for dx, dy, c in shapes[kind]:
        s.put(x + dx, y + dy, pal[c])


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


def _hyo_sword(frost=False):
    s = Sprite(32)

    def blade_f(u, v):
        ends = {-1: 61, 0: 61, 1: 58}
        e = ends.get(v)
        if e is None or not (24 <= u <= e):
            return None
        if v == -1 and u >= 36 and u % 7 == 3:
            return WHITE
        if frost:
            # frosted steel: cold tint, rime along the edge
            return (ICE[1], ICE[1] if u % 6 == 2 else STEEL[1], ICE[2] if u % 4 else WHITE)[v + 1]
        return STEEL[v + 1]

    def rime(u, v):
        # small ice crystals jutting from the edge
        if frost and v == 2 and 28 <= u <= 56 and u % 8 == 4:
            return ICE[1]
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


WING = [(12, 18), (10, 9), (8, 1), (6, 6), (2, 3), (4, 9), (0, 9), (3, 13), (0, 16), (4, 19), (8, 20)]
WING_NOTCH = [(6, 6), (4, 9), (3, 13)]


def daiguren_hyorinmaru():
    """Bankai: eight-point star guard, hilt and lower blade sealed in ice,
    an ice wing spreading behind the guard."""
    s = Sprite(32)
    wing = poly_set(WING)
    for (x, y) in wing:
        lead = (x + 1, y) not in wing or (x + 1, y - 1) not in wing
        s.put(x, y, ICE[1] if lead else ICE[2])
    for n in WING_NOTCH:                       # feather splits from root to each notch
        for (x, y) in line_pts(11, 18, *n)[2:]:
            s.put(x, y, ICE[3])
    for (x, y) in line_pts(11, 17, 8, 2):      # leading-edge highlight
        s.put(x, y, ICE[0])

    def ice_case(u, v):
        if not (2 <= u <= 36):
            return None
        hw = 3 + (1 if (u // 3) % 3 == 1 else 0) - (1 if u > 31 else 0) - (1 if u > 34 else 0)
        if abs(v) > hw:
            return None
        inside = None
        if 6 <= u <= 19 and abs(v) <= 1:
            inside = HYO_WRAP[v + 1]
        elif u >= 24 and abs(v) <= 1:
            inside = STEEL[v + 1]
        elif u in (4, 5, 22, 23) and abs(v) <= 1:
            inside = BRONZE[1]
        if (u + v) % 8 == 0 and v < hw:
            return ICE[0]
        if inside is not None:
            return mix(inside, ICE[1], 0.45)
        if v <= -hw + 1:
            return ICE[1]
        if v >= hw - 1:
            return ICE[3]
        return ICE[2]

    def blade_f(u, v):
        e = {-1: 61, 0: 61, 1: 58}.get(v)
        if e is None or not (24 <= u <= e):
            return None
        if v == 1 and u % 4 == 0:
            return ICE[1]
        if v == -1 and u % 7 == 3:
            return WHITE
        return STEEL[v + 1]

    paint_uv(s, first(ice_case, blade_f))
    face_stamp(s, STAR8, 21, ramp("ffe8a0", "e0a848", "8a5a1a"))
    s.outline(keep=0.3)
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
        return body[min(3, abs(v) + (1 if v > 0 else 0))]

    paint_uv(s, first(blade_f, wrap(7, 19, SNOW[1:], C("ffffff"), SNOW[3]), cap(5, 6, SNOW[1], SNOW[3])))
    face_stamp(s, RING, 22, (SNOW[0], SNOW[1], SNOW[3]), sep=SNOW[3])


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
            s.put(x, y + k, SNOW[0] if k == 0 else SNOW[1] if k < w else SNOW[3])
    s.outline(C("6c7a8e"))
    return s


def hakka_no_togame():
    """Bankai: the white blade turned to clear ice, pale blue core, cold mist."""
    s = Sprite(32)
    _white_sword(s, ice=True)
    s.outline(C("4a8ab4"))
    aura(s, C("dff6ff", 95))
    # puffs of freezing mist drifting off the blade (soft, no outline)
    for (cx, cy) in [(11, 14), (15, 9), (21, 4), (21, 18), (26, 13), (30, 8), (8, 18)]:
        for (dx, dy, a) in [(0, 0, 215), (1, 0, 150), (-1, 0, 120), (0, 1, 120), (0, -1, 150),
                            (1, -1, 90), (-1, 1, 70)]:
            p = (cx + dx, cy + dy)
            if not s.has(*p) or s.px[p][3] < a:
                s.put(*p, C("eefaff", a))
    for (x, y) in [(12, 17), (24, 6), (23, 15)]:
        s.put(x, y, C("ffffff", 230))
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


PETALS = [  # (x, y, kind): a stream drifting up and right from the broken blade
    (20, 10, 0), (22, 10, 3), (21, 7, 2), (23, 8, 4), (24, 6, 0), (19, 8, 3),
    (25, 9, 3), (26, 5, 2), (23, 4, 1), (27, 7, 0), (28, 3, 4), (25, 2, 3),
    (29, 5, 3), (30, 1, 0), (27, 1, 3), (30, 8, 3), (18, 6, 3), (22, 2, 3),
    (21, 12, 3), (23, 11, 0), (20, 9, 3), (24, 12, 3), (26, 10, 1),
]


def senbonzakura():
    """Shikai: lower blade solid, the upper half scattering into petals."""
    s = Sprite(32)

    def blade_f(u, v):
        e = {-1: 39, 0: 41, 1: 37}.get(v)
        if e is None or not (24 <= u <= e):
            return None
        if u >= 35 and (u + v) % 3 == 0:
            return PINK[1]                       # blade turning to petals
        if v == -1 and u % 7 == 3:
            return WHITE
        return STEEL[v + 1]

    paint_uv(s, first(blade_f, _byakuya_hilt()))
    face_stamp(s, WINDOW, 21, BRONZE)
    s.outline(keep=0.3)
    # ragged broken end: a few loose shards just past the blade
    for (x, y) in [(20, 12), (21, 11)]:
        s.put(x, y, PINK[0])
    for (x, y, k) in PETALS:
        petal(s, x, y, k, PINK)
    return s


def senbonzakura_kageyoshi():
    """Bankai (Senkei): a sword of pink-white light, petals circling it."""
    s = Sprite(32)
    glow = ramp("ffffff", "ffe4f0", "ffaad0", "f070a8")

    def light_blade(u, v):
        e = {-2: 58, -1: 61, 0: 62, 1: 61, 2: 58}.get(v)
        if e is None or not (24 <= u <= e):
            return None
        if abs(v) == 0 or (v == -1 and u < e - 1):
            return glow[0]
        if abs(v) == 1:
            return glow[1]
        return glow[2]

    paint_uv(s, first(light_blade, _byakuya_hilt()))
    face_stamp(s, WINDOW, 21, BRONZE)
    s.outline(glow[3])
    aura(s, C("ff8cc0", 110))
    for (x, y, k) in [(14, 8, 0), (11, 11, 2), (9, 15, 3), (20, 4, 4), (25, 2, 3), (29, 9, 2),
                      (27, 13, 0), (23, 16, 1), (19, 19, 2), (16, 21, 3), (6, 12, 4), (30, 13, 3)]:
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
            if not (a <= u <= b):
                continue
            back = 2 + (k + 1) // 2              # spine half-width grows
            edge = 2 + k // 3
            if k == 5:                           # pointed last segment
                edge = min(edge, (b - u) + 0)
                back = min(back, (b - u) + 1)
            fang = u - (b - 3)                   # 1..3 rising toward the front
            if k < 5 and fang > 0 and -back - fang <= v < -back:
                return seg[0] if v == -back - fang else seg[2]
            if -back <= v <= edge:
                if v == -back:
                    return seg[0]
                if v == edge or u == b:
                    return seg[4]
                if u == a:
                    return seg[1]
                return seg[1] if v < 0 else seg[2] if v < edge - 1 else seg[3]
        if 23 <= u <= 62 and v == 0:
            return C("5a1414")                   # the thread between segments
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
    mane = set(ellipse_set(17.5, 7, 3.2, 4.6))
    for ang in range(100, 290, 28):
        a = math.radians(ang)
        for k in range(3, 7):
            mane.add((round(17.5 + math.cos(a) * k), round(7 - math.sin(a) * k * 1.2)))
    for (x, y) in mane:
        d = (x - 17.5) + (y - 7)
        s.put(x, y, red[0] if d < -3 else red[2] if d > 2 else red[1])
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
    SKULL = [
        "....bbbbb.......",
        "..bbbbbbbbbb....",
        ".bbbbekbbbbbbbb.",
        "bbbbbkkbbbbbbbbb",
        "bbbbbbbbbbbbbbf.",
        "bbbbbbb.f..f....",
        ".bbbb...........",
        "..bbbb.....f....",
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
            c = red[0]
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
    knots = {10: -1, 17: 1, 25: -1, 33: 1, 40: -1}

    def wobble(u):
        return round(math.sin(u * 0.33) * 0.9)

    def f(u, v):
        if not (1 <= u <= 61):
            return None
        v -= wobble(u)
        lo, hi = -1, 1
        for ku, side in knots.items():
            if abs(u - ku) <= 1:
                if side < 0:
                    lo = -2 - (u == ku)
                else:
                    hi = 2 + (u == ku)
        if u >= 55:                              # the knob at the head
            lo, hi = -2, 2
            if u >= 60:
                lo, hi = -1, 1
        if not (lo <= v <= hi):
            return None
        if 46 <= u <= 52:                        # concealed handle: worn purple cord
            if u in (46, 52):
                return C("2a1a10")
            if v == 0 and u % 3 == 0:
                return YAMA_WRAP[0]
            return YAMA_WRAP[0] if v < 0 else YAMA_WRAP[1] if v == 0 else YAMA_WRAP[2]
        if u in knots and v in (lo, hi) and abs(v) >= 2:
            return WOOD[3] if v > 0 else WOOD[2]  # knot eye
        if (u * 3 + v * 5) % 13 == 0:
            return WOOD[3]                       # bark cracks
        if v <= lo:
            return WOOD[0]
        if v >= hi:
            return WOOD[2]
        return WOOD[1] if (u + v) % 7 else WOOD[0]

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


def ryujin_jakka():
    """Shikai: plain katana wreathed in roaring flame."""
    s = Sprite(32)
    hot = ramp("fffbe0", "ffe08a", "e8a050")
    _yama_katana(s, blade(25, {-1: 60, 0: 60, 1: 57}, hot, WHITE))
    blade_px = [(x, y) for (x, y) in s.px if uv(x, y)[0] >= 25]
    top = {}
    for (x, y) in blade_px:
        top[x] = min(top.get(x, 99), y)
    heights = [3, 5, 2, 6, 4, 7, 3, 5, 8, 4, 6, 3]
    flame = {}
    for x, yt in top.items():
        if x < 13:
            continue
        h = heights[x % len(heights)] - (2 if x > 27 else 0)
        for d in range(1, h + 1):
            t = d / h
            c = FIRE[1] if t <= 0.35 else FIRE[2] if t <= 0.7 else FIRE[3]
            if d == h:
                c = FIRE[4]
            flame[(x, yt - d)] = c
        # flame licking under the blade too
        yb = max(y for (bx, y) in blade_px if bx == x)
        flame[(x, yb + 1)] = FIRE[2]
        if x % 3 == 0:
            flame[(x, yb + 2)] = FIRE[3]
    for p, c in flame.items():
        if not s.has(*p):
            s.put(*p[:2], c)
    for (x, y) in [(15, 7), (20, 2), (26, 4), (11, 13)]:
        s.put(x, y, FIRE[1])
    s.outline(C("4a1008"))
    return s


def zanka_no_tachi():
    """Bankai: a thin, ancient, scorched blade; no flame, heat haze and embers."""
    s = Sprite(32)
    char = ramp("6a5040", "3e2c22", "1e1410")
    ember = C("ff8a30")

    def blade_f(u, v):
        e = {-1: 59, 0: 60}.get(v)
        if e is None or not (25 <= u <= e):
            return None
        if u in (33, 47) and v == 0:
            return None                          # chips in the old edge
        if v == 0:
            return C("e0682a") if u % 10 == 4 else char[2]    # glowing cracks in the char
        return char[0] if u % 6 == 1 else char[1]

    scorched = ramp("8a6a3a", "5a4224", "33240f")

    def guard(u, v):
        if ((u - 22) / 1.7) ** 2 + (v / 3.4) ** 2 <= 1.0:
            return scorched[0] if v <= -2 else (scorched[2] if v >= 2 else scorched[1])
        return None
    paint_uv(s, first(blade_f, guard, wrap(7, 20, ramp("4e3446", "32202e", "1a1018"), C("6a4a5e"), C("120a10")),
                      cap(5, 6, scorched[1], scorched[2])))
    s.outline(C("1a0a06"))
    # heat haze along the edge side (soft, translucent)
    for u in range(27, 61):
        for v, a in ((1, 150), (2, 90), (3, 40)):
            if (u + v) % 2:
                continue
            x, y = at(u, v)
            if not s.has(x, y) or s.px[(x, y)][3] < 255 or s.px[(x, y)] == C("1a0a06"):
                s.put(x, y, C("ff7a2a", a))
    for (x, y, c) in [(22, 13, ember), (27, 8, C("ffd060")), (17, 16, ember), (29, 4, C("ff6a20")),
                      (24, 3, C("ffd060")), (13, 20, C("ff6a20"))]:
        s.put(x, y, c)
    return s


# --- Shinso ------------------------------------------------------------------
GIN_WRAP = ramp("d2e4fa", "98b8e8", "5e7cc0")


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
    """Shikai: the short blade shooting out to full length, a thin white-blue streak."""
    s = Sprite(32)
    core = ramp("ffffff", "d4eeff", "8cc8f4")

    def blade_f(u, v):
        if 24 <= u <= 46:                        # the wakizashi's own blade
            e = {-1: 46, 0: 46, 1: 43}.get(v)
            if e is not None and u <= e:
                return core[0] if v == 0 else core[1] if v < 0 else core[2]
            return None
        if 47 <= u <= 62 and (v == 0 or (v == -1 and u < 54)):
            return core[0] if v == 0 else core[1]   # the thrust, thinning out
        return None

    paint_uv(s, first(blade_f, _gin_hilt()))
    face_stamp(s, S_GUARD, 21, ramp("f4f6fa", "b4bcc8", "6a7282"))
    s.outline(C("2c5a96"))
    aura(s, C("a8dcff", 110))
    # speed lines alongside the thrust
    for (x, y) in [(19, 7), (20, 6), (23, 11), (24, 10), (25, 9), (28, 4), (29, 3)]:
        if not s.has(x, y) or s.px[(x, y)][3] < 255:
            s.put(x, y, C("eef8ff", 210))
    return s


def kamishini_no_yari():
    """Bankai: looks like the sealed wakizashi, a faint silver aura, a dark notch."""
    s = Sprite(32)

    def blade_f(u, v):
        e = {-1: 46, 0: 46, 1: 43}.get(v)
        if e is None or not (24 <= u <= e):
            return None
        if 27 <= u <= 30 and v == 1:
            return None                          # the notch bitten out of the edge
        if v == 0 and u == 28:
            return C("2a2e38")
        if v == -1 and u >= 28 and u % 7 == 3:
            return WHITE
        return STEEL[v + 1]

    paint_uv(s, first(blade_f, _gin_hilt()))
    face_stamp(s, S_GUARD, 21, ramp("f4f6fa", "b4bcc8", "6a7282"))
    s.outline(keep=0.3)
    aura(s, C("eef2ff", 120), ring=2)
    return s


# --- Benihime ----------------------------------------------------------------
CANE = ramp("a07450", "764e32", "4e321e", "2c1a0e")
CRIMSON = ramp("ff5a6a", "d01c3a", "820c22")


def benihime_sealed():
    """Sealed: Urahara's sword-cane, smooth dark wood, curved handle, silver fittings."""
    s = Sprite(32)
    silver = ramp("ffffff", "c4ccd4", "7c8590")

    def f(u, v):
        if 18 <= u <= 61 and -1 <= v <= 1:
            if u >= 60:
                return silver[1] if v < 1 else silver[2]     # tip ferrule
            if u <= 20:
                return silver[0] if v < 0 else silver[1] if v == 0 else silver[2]   # silver base
            if v == -1 and u > 24 and u % 8 == 5:
                return C("b08a60")               # varnish glint
            return CANE[v + 1]
        return None

    paint_uv(s, f)
    # the crook: the handle bends forward and curls back under the hand
    hook = [(9, 21), (8, 22), (7, 23), (6, 24), (5, 25), (4, 26), (4, 27), (4, 28), (5, 29), (6, 29), (7, 28)]
    for i, (x, y) in enumerate(hook):
        s.put(x, y, CANE[0])
        s.put(x + 1, y, CANE[1])
        s.put(x, y + 1, CANE[2] if i > 6 else CANE[1])
    s.put(3, 27, CANE[0])
    s.put(3, 28, CANE[1])
    for (x, y) in [(5, 25), (4, 27)]:
        s.put(x, y, C("a87a50"))
    s.outline(keep=0.3)
    return s


def _benihime_body(s, stitched=False):
    black = ramp("4a4a56", "2a2a32", "18181e")
    edge = ramp("ffffff", "d4dae0", "9aa4ae")

    def blade_f(u, v):
        e = {-1: 61, 0: 60, 1: 59, 2: 58}.get(v)   # straight, tip cut on a slant
        if e is None or not (25 <= u <= e):
            return None
        if stitched and 29 <= u <= 57:
            if v == 0 and u % 6 == 0:
                return CRIMSON[0]                # cross-stitches: an X every 3 px
            if v in (-1, 1) and u % 6 in (1, 5):
                return CRIMSON[1]
            if v == 0 and u % 6 == 3:
                return CRIMSON[2]
        if v == 2:
            return edge[0] if u % 7 == 2 else edge[1]
        if v == 1:
            return edge[2]
        return black[0] if v == -1 else black[1]

    def u_guard(u, v):
        # crimson U-shaped guard cupping the base of the blade, opening toward the tip
        if 22 <= u <= 29 and abs(v) <= 5:
            if u <= 23 and abs(v) <= 4:
                return CRIMSON[1] if v < 2 else CRIMSON[2]
            if 3 <= abs(v) <= 5 and (abs(v) <= 4 or u <= 26):
                if (u + v) % 4 == 0:
                    return C("ffb0bc")           # petal pattern
                return CRIMSON[0] if v < 0 else CRIMSON[2] if abs(v) == 5 else CRIMSON[1]
        return None

    def bend(u):
        return 1 if u <= 12 else 0

    hilt = wrap(9, 21, ramp("3a3a44", "22222a", "121216"), CRIMSON[1], CRIMSON[2], bend=bend)
    pommel = cap(6, 8, C("6a6a78"), C("2a2a32"), half=2)
    paint_uv(s, first(u_guard, blade_f, hilt, lambda u, v: pommel(u, v - 1)))
    # crimson tassel hanging from the pommel
    for (x, y, c) in [(4, 27, 1), (4, 28, 0), (3, 29, 1), (4, 29, 2), (3, 30, 0), (2, 31, 1), (4, 30, 2),
                      (3, 31, 2)]:
        s.put(x, y, CRIMSON[c])


def benihime():
    """Shikai: black blade, silver edge, slanted tip, crimson U guard, red tassel."""
    s = Sprite(32)
    _benihime_body(s)
    s.outline(keep=0.3)
    return s


def benihime_aratame():
    """Bankai: Benihime with crimson stitching up the blade and a red aura."""
    s = Sprite(32)
    _benihime_body(s, stitched=True)
    s.outline(C("4a0410"))
    aura(s, C("ff2a4a", 120), ring=2)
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
    # ring pommel (Chinese dao style)
    for (x, y) in [(2, 27), (3, 26), (4, 27), (2, 28), (4, 28), (3, 29)]:
        s.put(x, y, GOLD[1] if y < 28 else GOLD[2])
    s.outline(keep=0.3)
    return s


def suzumebachi():
    """Shikai: a black and gold vambrace and armoured hand, a long gold stinger
    over the middle finger, its ring joined to the gauntlet by a short chain."""
    s = Sprite(32)

    def gauntlet(u, v):
        if 1 <= u <= 17:                         # vambrace: black with hornet bands
            if abs(v) > 3:
                return None
            if u <= 2 or u >= 16 or u % 6 in (3, 4):
                return GOLD[0] if v < 0 else GOLD[2] if v >= 2 else GOLD[1]
            if v == -3:
                return HORNET_BLACK[0]
            return HORNET_BLACK[1] if v < 2 else HORNET_BLACK[2]
        if 18 <= u <= 19 and abs(v) <= 2:       # wrist
            return HORNET_BLACK[1] if v < 1 else HORNET_BLACK[2]
        if 20 <= u <= 29 and abs(v) <= 4:       # armoured fist, wider than the arm
            if u == 20 and abs(v) == 4 or u == 29 and abs(v) == 4:
                return None
            if u == 26:
                return HORNET_BLACK[1]           # knuckle seam
            return GOLD[0] if v < -1 else GOLD[1] if v < 2 else GOLD[2]
        if 30 <= u <= 31 and v in (-3, -1, 1, 3):   # finger tips
            return GOLD[1] if v < 0 else GOLD[2]
        return None

    def stinger(u, v):
        if 32 <= u <= 34 and abs(v) <= 2:       # black ring on the middle finger
            return HORNET_BLACK[0] if v < 0 else HORNET_BLACK[2] if u != 33 else GOLD[1]
        if 35 <= u <= 62:
            hw = 1 if u < 50 else 0
            if abs(v) <= hw:
                if v == -1 and u % 5 == 0:
                    return WHITE
                return GOLD[1 + max(0, v)] if v >= 0 else GOLD[0]
        return None

    paint_uv(s, first(stinger, gauntlet))
    s.outline(keep=0.3)
    # the small chain from the wrist to the stinger ring, hanging below the fist
    for i, u in enumerate(range(19, 34)):
        v = 6 if 21 <= u <= 31 else 5 if u in (20, 32) else 4
        if (u + v) % 2:
            continue
        x, y = at(u, v)
        s.put(x, y, GOLD[0] if i % 4 == 0 else C("9a8040"))
    return s


def jakuho_raikoben():
    """Bankai: a giant gold missile, black nose, hornet-striped base, swept fins."""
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
        if 12 <= u <= 62:
            hw = HW if u <= 49 else max(0, HW - (u - 49) * HW // 12)
            if abs(v) > hw:
                return None
            if u >= 50:                          # black nose cone
                if v == -hw and u % 5 == 1:
                    return C("8a8a96")
                return HORNET_BLACK[0] if v < -1 else HORNET_BLACK[1] if v < 2 else HORNET_BLACK[2]
            if 45 <= u <= 46:
                return HORNET_BLACK[1]           # black ring below the nose
            if u == 12:
                return HORNET_BLACK[2]           # exhaust end
            if 13 <= u <= 24 and (u // 3) % 2 == 1:  # hornet stripes at the base
                return HORNET_BLACK[0] if v < -1 else HORNET_BLACK[1] if v < 2 else HORNET_BLACK[2]
            if 27 <= u <= 39 and v == 1:
                return HORNET_BLACK[1]           # black marking along the body
            idx = {-4: 0, -3: 1, -2: 1, -1: 2, 0: 2, 1: 2, 2: 3, 3: 3, 4: 4}[v]
            if v == -3 and u % 6 == 2:
                return WHITE
            return body[idx]
        return None

    paint_uv(s, f)
    s.outline(keep=0.3)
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
