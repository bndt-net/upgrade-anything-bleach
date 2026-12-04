"""Forge lane textures (Design/Expansion.md sections 10 and 12): spirit steel materials, forging
workpieces (temper billets and plates, tsuba, hilt wrap, menuki, tool blanks), the polished spirit
steel tools, the Asauchi billet, and the Great Forge blocks.

    python ModSource/tools/textures/forge_items.py

Items are 32x32 icons; blocks are 16x16 and fully opaque. The soul forge, anvil, trough and bellows
textures are sampled in sub-rectangles by their block models (see models/block/*.json), so each is
painted so that the rows the model uses read correctly.
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from art3 import *  # noqa: E402,F401,F403
from art3 import T, lit, hval, shade_set, wrap, save_module, N  # noqa: E402

# ============================================================================ palettes (0 light .. n deep)
POL = ramp("ffffff", "e2f6ff", "b6e0f4", "8ac0e0", "6294bc", "42668c", "28405c")    # polished spirit steel
RAW = ramp("d2e8f2", "a6c6d8", "82a4bc", "62809a", "465e78", "2c3c52")              # raw ore lump
DULL = ramp("aab6c4", "8694a6", "687688", "4e5a6c", "384252", "222834")             # unpolished blank
IRON = ramp("eef0f4", "c4c8d2", "9aa0ae", "70768a", "4a4e60", "2c2e3c")
DARK = ramp("8a92a8", "646c84", "474e64", "32384a", "222634", "14161f")             # dark forge steel
WOOD = ramp("d6a66c", "ae7e4a", "865e34", "604022", "3c2814")
CYAN = ramp("ffffff", "c8fcff", "80f0ff", "38c8ec", "1a8cc4", "0e548a")
GOLD = ramp("fff4b0", "f4cc48", "c8961c", "86600e", "4a3406")
SHAKU = ramp("6a6e86", "4a4e66", "34374c", "24263a", "17182a", "0d0e1a")            # shakudo blue-black
GREY = [C("%02x%02x%02x" % (v, v, v)) for v in (250, 222, 190, 156, 120, 86, 56)]  # hilt wrap (dyed in game)
WHITE = ramp("ffffff", "f2f2f4", "dcdde6", "bfc2d2", "9aa0b8", "737a96")
OUT = C("0e1220")

TIER = {
    1: ramp("fffdf2", "efe9dc", "d2cbbb", "a49c8a", "6e6656"),      # Hollow bone white
    2: ramp("8a8c9a", "5c5e6e", "3c3e4c", "26262f", "141419"),      # grey-black Menos
    3: ramp("fff8e0", "f4e4b8", "dcc690", "b09a62", "7a6a40"),      # Adjuchas fang ivory
    4: ramp("dcc8f4", "ac8cdc", "8060bc", "583e94", "34225e"),      # Tempering Stone purple
    5: ramp("ee7070", "b42e3a", "7e1624", "500c18", "2a060e"),      # Vasto core dark red
}


def mixr(m, other, t):
    return [mix(m[min(i, len(m) - 1)], other[min(i, len(other) - 1)], t) for i in range(max(len(m), len(other)))]


# ============================================================================ geometry helpers
def iso_box(s, O, L, W, H, top, end, front):
    """Box seen from above-left: top face spanned by L (length, up-right) and W (depth, down-right),
    dropped by H pixels. Each face fn(a, b) -> colour gets face coords 0..1
    (top: a along L, b along W; end: a along W, b down; front: a along L, b down)."""
    ox, oy = O
    P0 = (ox, oy)
    P1 = (ox + L[0], oy + L[1])
    P3 = (ox + W[0], oy + W[1])
    P2 = (P1[0] + W[0], P1[1] + W[1])
    dn = lambda p: (p[0], p[1] + H)  # noqa: E731
    faces = [
        (end, [P0, P3, dn(P3), dn(P0)], P0, W, (0, H)),
        (front, [P3, P2, dn(P2), dn(P3)], P3, L, (0, H)),
        (top, [P0, P1, P2, P3], P0, L, W),
    ]
    shapes = {}
    for k, (fn, corners, org, e1, e2) in enumerate(faces):
        det = e1[0] * e2[1] - e1[1] * e2[0]
        shape = poly_set(corners)
        shapes[k] = shape
        for (x, y) in shape:
            dx, dy = x - org[0], y - org[1]
            a = (dx * e2[1] - dy * e2[0]) / det
            b = (e1[0] * dy - e1[1] * dx) / det
            c = fn(max(0.0, min(1.0, a)), max(0.0, min(1.0, b)))
            if c is not None:
                s.put(x, y, c)
    return shapes


def in_uv(fn, size=32):
    """Pixel set of a held-item canvas where fn(u, v) is true (u along the diagonal handle->tip,
    v across, negative = top-left)."""
    out = set()
    for y in range(size):
        for x in range(size):
            u, v = uv(x, y, size)
            if fn(u, v):
                out.add((x, y))
    return out


def shift(shape, dx, dy):
    return {(x + dx, y + dy) for (x, y) in shape}


def centre(shape, cx=15.5, cy=15.5):
    xs = [p[0] for p in shape]
    ys = [p[1] for p in shape]
    dx = int(round(cx - (min(xs) + max(xs)) / 2.0))
    dy = int(round(cy - (min(ys) + max(ys)) / 2.0))
    return shift(shape, dx, dy)


def paint_set(s, shape, fn):
    for (x, y) in shape:
        c = fn(x, y)
        if c is not None:
            s.put(x, y, c)


# ============================================================================ materials
def raw_spirit_steel():
    """Rough pale-blue ore lump (like vanilla raw iron), stony pits and icy glints."""
    s = Sprite(32)
    blob = set()
    for (cx, cy, rx, ry) in [(15, 17, 10, 8), (10, 13, 6, 5.5), (20, 12, 6.5, 5.5), (22, 20, 6, 5), (9, 21, 5.5, 4.5)]:
        blob |= ellipse_set(cx, cy, rx, ry)
    rng = random.Random(41)
    # chip the rim so it reads as broken rock
    rim = [p for p in blob if any((p[0] + dx, p[1] + dy) not in blob for dx, dy in N4)]
    for p in rim:
        if rng.random() < 0.3:
            blob.discard(p)
    shade_set(s, blob, RAW, base=2.2, cx=15, cy=15, r=9, spread=1.7)
    # lumps: lit top-left arcs on sub-nodules
    for (cx, cy, r) in [(10, 12, 3.5), (20, 11, 3.5), (15, 18, 4), (22, 20, 3)]:
        for (x, y) in ellipse_set(cx, cy, r, r):
            if (x, y) in blob and r - 1.2 < math.hypot(x - cx, y - cy) <= r:
                l = lit(x, y, cx, cy, r)
                if l > 0.3:
                    s.put(x, y, RAW[1])
                elif l < -0.4:
                    s.put(x, y, RAW[4])
    for _ in range(14):                                   # stony pits
        x, y = rng.choice(sorted(blob))
        if all((x + dx, y + dy) in blob for dx, dy in N4):
            s.put(x, y, C("4a5262"))
    for (x, y) in [(9, 11), (19, 10), (14, 17), (23, 18), (12, 22), (17, 14)]:   # icy crystal glints
        if (x, y) in blob:
            s.put(x, y, POL[0])
            if (x + 1, y + 1) in blob:
                s.put(x + 1, y + 1, CYAN[3])
    s.outline(OUT)
    return s


def ingot_faces(m, sheen=True):
    def top(a, b):
        lvl = 1.6 - 0.8 * (1 - a) + 0.6 * b
        if b > 0.85:
            lvl = 0.3                                     # lit front bevel
        elif a < 0.06:
            lvl = 0.6
        if sheen and abs((a * 1.0 - b * 0.55) - 0.32) < 0.06:
            lvl -= 1.2
        return T(m, lvl)

    def end(a, b):
        return T(m, 2.6 + 0.6 * b - (0.8 if a < 0.2 else 0))

    def front(a, b):
        return T(m, 3.4 + 0.6 * b + (0.5 if a > 0.85 else 0) - (0.4 if b < 0.2 else 0))
    return top, end, front


def spirit_steel_ingot():
    s = Sprite(32)
    t, e, f = ingot_faces(POL)
    iso_box(s, (3, 14), (16, -7), (8, 4), 5, t, e, f)
    s.outline(OUT)
    s.put(9, 13, POL[0])
    s.put(10, 13, POL[0])
    s.put(10, 12, POL[0])
    return s


def crystal(s, base, ang, length, w, m):
    """One hexagonal prism with a pointed tip. ang in degrees from straight up (positive = right)."""
    a = math.radians(ang)
    ax, ay = math.sin(a), -math.cos(a)          # along
    px, py = -ay, ax                             # across (to the right of travel)
    pts = {}
    for y in range(32):
        for x in range(32):
            dx, dy = x - base[0], y - base[1]
            t = dx * ax + dy * ay
            q = dx * px + dy * py
            if t < 0 or t > length:
                continue
            lim = w if t < length - w * 1.3 else (length - t) / 1.3
            if abs(q) <= lim + 0.25:
                pts[(x, y)] = (t / length, q / max(w, 0.5))
    for (x, y), (t, q) in pts.items():
        lvl = 2.2 + 0.7 * q - 0.6 * t
        if abs(q) < 0.22:
            lvl = 1.0 - 0.6 * t                # bright central ridge
        elif q < -0.6:
            lvl = 1.6
        if t > 0.93:
            lvl = 0.2
        s.put(x, y, T(m, lvl))
    return set(pts)


def condensed_reishi():
    s = Sprite(32)
    shape = set()
    shape |= crystal(s, (8, 27), -32, 15, 3.0, CYAN)
    shape |= crystal(s, (23, 27), 30, 14, 3.0, CYAN)
    shape |= crystal(s, (15, 28), 2, 24, 4.2, CYAN)
    shape |= crystal(s, (11, 28), -12, 10, 2.4, CYAN)
    shape |= crystal(s, (20, 28), 16, 9, 2.2, CYAN)
    # dense base: a dark rooted cluster
    for x in range(7, 25):
        for y in (27, 28):
            if abs(x - 15.5) < 9 - (y - 27) * 2:
                s.put(x, y, CYAN[5] if (x + y) % 3 else CYAN[4])
    s.outline(C("06243e"))
    s.outline(C("6ae8ff", 90))
    for (x, y) in [(5, 9), (26, 6), (27, 16), (4, 18)]:
        s.put(x, y, C("aaf6ff", 200))
    return s


def forge_tongs():
    """Long iron tongs held diagonally: two reins from the bottom-left, a rivet, curved jaws."""
    s = Sprite(32)
    arm1 = thick_path([(6, 30), (13, 21), (19, 14), (21, 9), (24, 4)])
    arm2 = thick_path([(1, 25), (10, 18), (19, 14), (25, 12), (29, 8)])
    for p in arm1:
        s.put(*p, IRON[2])
        s.put(p[0] + 1, p[1], IRON[4])
    for p in arm2:
        s.put(*p, IRON[1])
        s.put(p[0], p[1] + 1, IRON[3])
    # jaws: thicker, darkened by heat
    for (x, y) in [(22, 6), (23, 5), (24, 4), (25, 3), (26, 10), (27, 9), (28, 8), (29, 7)]:
        s.put(x, y, DARK[2])
        s.put(x + 1, y, DARK[4])
    for (x, y) in [(25, 4), (26, 4), (28, 7), (28, 6)]:
        s.put(x, y, C("e8743a"))                         # last of the heat on the tips
    # rivet
    for (x, y) in ellipse_set(19, 14, 1.6, 1.6):
        s.put(x, y, IRON[3])
    s.put(18, 13, IRON[0])
    s.put(19, 14, IRON[4])
    # leather grips on the reins
    for (x, y) in [(6, 29), (7, 28), (8, 27), (2, 24), (3, 23), (4, 22)]:
        s.put(x, y, WOOD[3])
        s.put(x + 1, y, WOOD[4])
    s.outline(OUT)
    return s


# ============================================================================ temper billets / plates
PIPS = {1: [0.5], 2: [0.38, 0.62], 3: [0.3, 0.5, 0.7], 4: [0.24, 0.41, 0.59, 0.76], 5: [0.2, 0.35, 0.5, 0.65, 0.8]}


def temper_billet(n):
    """Thick steel bar with a tier-material inlay along its top and n tier pips on its face."""
    s = Sprite(32)
    tm = TIER[n]
    pt, pe, pf = ingot_faces(IRON, sheen=False)

    def top(a, b):
        if 0.3 < b < 0.72 and 0.08 < a < 0.92:
            return T(tm, 1.0 + 1.2 * (b - 0.3) / 0.42 - 0.5 * (1 - a))
        return pt(a, b)

    def front(a, b):
        for c in PIPS[n]:
            if abs(a - c) < 0.035 and 0.3 < b < 0.75:
                return T(tm, 1.4)
        return pf(a, b)
    iso_box(s, (2, 16), (20, -9), (6, 3), 5, top, pe, front)
    s.outline(OUT)
    return s


def temper_plate(n):
    """Thin hammered plate, the tier material folded into the steel; n pips on its edge."""
    s = Sprite(32)
    tm = TIER[n]
    m = mixr(IRON, tm, 0.55)

    def top(a, b):
        lvl = 1.8 - 0.8 * (1 - a) + 0.8 * b
        # hammer dimples: a lit rim on their top-left, shadow bottom-right
        for (ca, cb) in [(0.2, 0.3), (0.45, 0.55), (0.7, 0.3), (0.3, 0.8), (0.8, 0.75), (0.58, 0.12)]:
            d = math.hypot((a - ca) * 2.2, b - cb)
            if d < 0.16:
                lvl += 1.0 if (a - ca) + (b - cb) > 0 else -0.9
        if b > 0.9:
            lvl = 0.4
        # folded-steel grain lines
        if abs(((a * 3 + b * 1.4) % 1.0) - 0.5) < 0.05:
            lvl += 0.6
        return T(m, lvl)

    def end(a, b):
        return T(m, 3.0)

    def front(a, b):
        for c in PIPS[n]:
            if abs(a - c) < 0.03:
                return T(tm, 0.6)
        return T(m, 3.6 + (0.6 if a > 0.85 else 0))
    iso_box(s, (2, 15), (18, -8), (11, 6), 2, top, end, front)
    s.outline(OUT)
    return s


# ============================================================================ fittings
def tsuba_blank():
    """Rough steel disc, gold flecks hammered in, a punched centre mark."""
    s = Sprite(32)
    rng = random.Random(77)
    cx, cy = 15.5, 15.5
    disc = set()
    for y in range(32):
        for x in range(32):
            a = math.atan2(y - cy, x - cx)
            r = 11.2 + 0.9 * math.sin(a * 5 + 1) + 0.5 * math.sin(a * 11)
            if math.hypot(x - cx, y - cy) <= r:
                disc.add((x, y))
    shade_set(s, disc, DULL, base=2.4, cx=cx, cy=cy, r=11, spread=1.4)
    for (x, y) in sorted(disc):
        h = hval(x, y, 5)
        if h < 0.1 and s.get(x, y) not in (DULL[0], DULL[5]):
            s.put(x, y, DULL[4])                          # scale pits
        elif h > 0.93:
            s.put(x, y, GOLD[1] if h > 0.97 else GOLD[2])  # gold flecks
    for _ in range(6):
        x, y = rng.randrange(8, 24), rng.randrange(8, 24)
        if (x, y) in disc:
            s.put(x, y, GOLD[1])
            s.put(x + 1, y + 1, GOLD[3])
    # punched slot outline (not yet cut)
    for y in range(12, 20):
        s.put(15, y, DULL[5])
        s.put(16, y, DULL[3])
    s.outline(OUT)
    return s


def tsuba():
    """Finished round guard: shakudo face, gold rim and inlaid wave ring, raised seppa-dai round the
    blade slot, two half-moon side holes."""
    s = Sprite(32)
    cx, cy, R = 15.5, 15.5, 13.0
    disc = ellipse_set(cx, cy, R, R)
    holes = set()
    for (x, y) in disc:
        r = math.hypot(x - cx, y - cy)
        l = lit(x, y, cx, cy, R)
        if r > R - 1.6:
            s.put(x, y, GOLD[0] if l > 0.5 else GOLD[1] if l > 0 else GOLD[2] if l > -0.55 else GOLD[3])
        elif r > R - 2.4:
            s.put(x, y, SHAKU[4])                       # shadow inside the rim
        else:
            s.put(x, y, T(SHAKU, 2.2 - l * 1.4))
    # inlaid gold wave ring
    for k in range(360):
        a = math.radians(k)
        rr = 8.0 + 0.9 * math.sin(a * 8)
        x, y = int(round(cx + rr * math.cos(a))), int(round(cy + rr * math.sin(a)))
        s.put(x, y, GOLD[1] if lit(x, y, cx, cy, R) > -0.2 else GOLD[2])
    # seppa-dai: lighter oval round the slot
    for (x, y) in ellipse_set(cx, cy, 3.6, 6.0):
        s.put(x, y, T(SHAKU, 1.0 - lit(x, y, cx, cy, 5) * 0.8))
    # blade slot (nakago-ana): a narrow wedge, cut through
    for y in range(11, 21):
        holes.add((15, y))
        if 12 <= y <= 19:
            holes.add((16, y))
    # half-moon side holes (hitsu-ana)
    for side in (-1, 1):
        hx = cx + side * 6.2
        for (x, y) in ellipse_set(hx, cy, 1.6, 2.8):
            if side * (x - hx) >= -0.5:
                holes.add((x, y))
    for p in holes:
        s.put(*p, None)
    # holes: dark inner walls on the lit side
    for (x, y) in holes:
        for dx, dy in N4:
            q = (x + dx, y + dy)
            if q not in holes and s.has(*q) and (dx > 0 or dy > 0):
                s.put(*q, GOLD[3] if math.hypot(q[0] - cx, q[1] - cy) > R - 1.6 else SHAKU[0])
    s.outline(OUT)
    return s


def hilt_wrap_blank():
    """A plain white bundle of thread: a long sheaf of strands tied round the middle with a cord,
    the ends loose and fanned."""
    s = Sprite(32)
    sh = in_uv(lambda u, v: 8 <= u <= 54 and abs(v) <= 5.5 + max(0.0, abs(u - 31) - 14) * 0.4)
    for (x, y) in sh:
        u, v = uv(x, y)
        lvl = 1.6 + v / 6.0 * 1.6
        if int(v + 20) % 4 == 0:
            lvl += 1.0                                    # strand grooves
        if u < 11 or u > 51:
            lvl += 0.6
            if (int(v) + int(u)) % 3 == 0:
                continue                                  # frayed ends
        s.put(x, y, T(WHITE, lvl))
    for (x, y) in sh:
        u, v = uv(x, y)
        if 28 <= u <= 33 and s.has(x, y):
            s.put(x, y, T(DARK, 1.5 + v / 6.0 + (1.0 if u in (28, 33) else 0)))   # tie cord
    s.outline(C("262a3a"))
    return s


def hilt_wrap():
    """Greyscale tsuka-ito: a short wrapped hilt section, the cord crossing in an X between diamond
    windows of rayskin. Pure greys only so the dye tint colours it in game."""
    s = Sprite(32)
    O = C("202020")
    sh = in_uv(lambda u, v: 6 <= u <= 56 and abs(v) <= 7)
    P = 12.0
    for (x, y) in sh:
        u, v = uv(x, y)
        k = (u - 6) / P
        f = k - math.floor(k)                             # 0..1 within one wrap
        d = abs(f - 0.5) * 2 + abs(v) / 9.0               # diamond distance from the window centre
        side = v / 7.0
        if d < 0.62:
            lvl = 4.2 + side * 0.8 - (1.4 if hval(x, y, 3) < 0.22 else 0)   # rayskin in the window
        elif d < 0.8:
            lvl = 5.6                                      # shadow under the cord edge
        else:
            # cord: two bands crossing at f=0; the upper band lit
            upper = (f < 0.5) == (v < 0)
            lvl = (0.8 if upper else 1.8) + side * 1.4
            if abs(abs(v) - 7) < 0.6:
                lvl += 1.0
        s.put(x, y, T(GREY, lvl))
    # cut ends with a thin collar line
    for (x, y) in sh:
        u, v = uv(x, y)
        if u <= 7 or u >= 55:
            s.put(x, y, T(GREY, 3.2 + v / 7.0))
    s.outline(O)
    return s


def menuki_blank():
    """A small rough steel nub with a raw Reishi crystal set in it."""
    s = Sprite(32)
    body = ellipse_set(15.5, 17, 9, 6)
    body |= ellipse_set(11, 15, 4.5, 4)
    shade_set(s, body, DULL, base=2.2, spread=1.5)
    for (x, y) in sorted(body):
        if hval(x, y, 9) < 0.08:
            s.put(x, y, DULL[4])
    # casting sprue stub
    for p in [(24, 19), (25, 19), (26, 19), (24, 20), (25, 20), (26, 20)]:
        s.put(*p, DULL[3] if p[1] == 19 else DULL[4])
    crystal(s, (16, 18), 18, 8, 2.2, CYAN)
    s.outline(OUT)
    s.outline(C("6ae8ff", 70), only={(x, y) for (x, y) in s.px if y < 12})
    return s


def blossom(s, fx, fy, r):
    """Five round petals set apart so the seams read, a dark heart with a spirit-blue stamen."""
    allp = set()
    for k in range(5):
        a = math.radians(-90 + 72 * k)
        px, py = fx + math.cos(a) * r * 0.6, fy + math.sin(a) * r * 0.6
        pet = ellipse_set(px, py, r * 0.42, r * 0.42)
        for (x, y) in pet:
            l = lit(x, y, px, py, r * 0.42)
            edge = math.hypot(x - px, y - py) > r * 0.42 - 1.0
            s.put(x, y, T(GOLD, (0.4 if l > 0.3 else 1.4 if l > -0.3 else 2.4) + (0.6 if edge and l < 0 else 0)))
        allp |= pet
    for (x, y) in ellipse_set(fx, fy, r * 0.3, r * 0.3):
        s.put(x, y, GOLD[3])
    s.put(int(round(fx)), int(round(fy)), C("6ae0ff"))
    return allp


def menuki():
    """Gold hilt ornament: a plum blossom and a bud on a sculpted branch with two leaves."""
    s = Sprite(32)
    branch = thick_path([(3, 24), (9, 22), (15, 20), (22, 16), (28, 11)])
    for (x, y) in branch:
        s.put(x, y - 1, GOLD[2])
        s.put(x, y, GOLD[3])
        s.put(x, y + 1, GOLD[4])
    for pts in ([(6, 23), (8, 27), (12, 28), (10, 24)], [(20, 18), (24, 22), (28, 22), (25, 18)]):
        leaf = poly_set(pts)
        for (x, y) in leaf:
            s.put(x, y, T(GOLD, 1.6 + (y - pts[0][1]) * 0.25))
        for p in line_pts(*pts[0], *pts[2]):
            s.put(*p, GOLD[3])
    s.outline(C("3a2804"))
    blossom(s, 14, 13, 8.0)
    blossom(s, 25, 9, 4.2)
    s.outline(C("3a2804"))
    return s


# ============================================================================ tools
def handle(s, u0, u1, binds=()):
    sh = in_uv(lambda u, v: u0 <= u <= u1 and -1 <= v <= 1)
    for (x, y) in sh:
        u, v = uv(x, y)
        lvl = 1.4 + v * 0.9 + (0.6 if (u // 6) % 2 else 0) * 0.5
        if any(abs(u - b) <= 1 for b in binds):
            s.put(x, y, T(DARK, 2 + v))
        else:
            s.put(x, y, T(WOOD, lvl))
    return sh


def head_shapes(th=0.0):
    pick = in_uv(lambda u, v: abs(v) <= 22 and abs(u - (45 - v * v / 36.0)) <= max(1.3, 3.8 - abs(v) / 9.0) + th)
    axe = in_uv(lambda u, v: (-15 - th <= v <= 0 and 40 - th - (-v) * 0.5 <= u <= 50 + th + (-v) * 0.35
                              - max(0, -v - 10) * 0.6) or (0 <= v <= 5 + th and 42 - th <= u <= 49 + th))
    shovel = in_uv(lambda u, v: (41 <= u <= 58 + th and abs(v) <= 7.5 + th - max(0.0, u - 51) * 1.1)
                   or (37 <= u <= 41 and abs(v) <= 3))
    hoe = in_uv(lambda u, v: (-14 - th <= v <= 4 + th and 43 - th <= u <= 49 + th)
                or (-14 - th <= v <= -8 and 35 - th <= u <= 49))
    return {"pickaxe": (pick, 44), "axe": (axe, 46), "shovel": (shovel, 40), "hoe": (hoe, 46)}


def head_light(shape, m, x, y, base=2.4):
    """Bevelled metal: lit top-left rim, dark bottom-right rim, a shadowed inner band."""
    tl = any((x + dx, y + dy) not in shape for dx, dy in ((-1, 0), (0, -1), (-1, -1)))
    br = any((x + dx, y + dy) not in shape for dx, dy in ((1, 0), (0, 1)))
    br2 = any((x + dx, y + dy) not in shape for dx, dy in ((2, 0), (0, 2), (1, 1)))
    if br:
        return T(m, len(m) - 1)
    if tl:
        return T(m, 0.4)
    if br2:
        return T(m, base + 1.4)
    return T(m, base)


def tool(kind):
    s = Sprite(32)
    shape, top = head_shapes()[kind]
    handle(s, 4, top + 2, binds=(top - 3,))
    xs = [p[0] + p[1] for p in shape]
    lo, hi = min(xs), max(xs)
    for (x, y) in shape:
        g = (x + y - lo) / max(1.0, hi - lo)               # 0 top-left .. 1 bottom-right
        s.put(x, y, head_light(shape, POL, x, y, base=1.2 + g * 2.6))
    # a bright specular glint near the lit edge
    pts = sorted(shape, key=lambda p: (p[0] + p[1]))
    for (x, y) in pts:
        if s.get(x, y) == POL[2] and all(s.get(x + dx, y + dy) in (POL[0], POL[2], POL[1]) for dx, dy in N4):
            pass
    s.outline(OUT)
    return s


def scale_shape(shape, f):
    xs = [p[0] for p in shape]
    ys = [p[1] for p in shape]
    cx, cy = (min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0
    out = set()
    for y in range(32):
        for x in range(32):
            sx, sy = int(round((x - 15.5) / f + cx)), int(round((y - 15.5) / f + cy))
            if (sx, sy) in shape:
                out.add((x, y))
    return out


def tool_blank(kind):
    """The rough forged head only: dull grey-blue, fire scale, uneven edges, the eye punched for
    the handle (no handle yet)."""
    s = Sprite(32)
    shape, top = head_shapes(th=1.0 if kind == "pickaxe" else 0.0)[kind]
    rng = random.Random(len(kind) * 31)
    shape = set(shape)
    if kind != "pickaxe":
        shape = scale_shape(shape, 1.45)
    for p in sorted(shape):
        nb = sum((p[0] + dx, p[1] + dy) in shape for dx, dy in N4)
        if nb <= 2 and rng.random() < 0.5:
            shape.discard(p)
    shape = centre(shape)
    xs = [p[0] + p[1] for p in shape]
    lo, hi = min(xs), max(xs)
    inner = set()
    for (x, y) in shape:
        g = (x + y - lo) / max(1.0, hi - lo)
        c = head_light(shape, DULL, x, y, base=1.4 + g * 2.4)
        s.put(x, y, c)
        if c not in (DULL[0], DULL[5]) and all((x + dx, y + dy) in shape for dx, dy in N8):
            inner.add((x, y))
    for (x, y) in sorted(inner):
        h = hval(x, y, 11)
        if h < 0.09:
            s.put(x, y, C("2e3440"))                      # black fire scale
        elif h > 0.9 and s.get(x, y) != DULL[5]:
            s.put(x, y, DULL[1])                          # hammer-bright spots
    s.outline(OUT)
    return s


def asauchi_billet():
    """Long dark steel billet with faint cyan glow lines folded through it."""
    s = Sprite(32)
    sh = in_uv(lambda u, v: 6 <= u <= 57 and abs(v) <= 4.5 and not (u > 54 and abs(v) > 57 - u + 1)
               and not (u < 9 and abs(v) > u - 4))
    for (x, y) in sh:
        u, v = uv(x, y)
        lvl = 2.6 + v * 0.45
        tl = any((x + dx, y + dy) not in sh for dx, dy in ((-1, 0), (0, -1)))
        br = any((x + dx, y + dy) not in sh for dx, dy in ((1, 0), (0, 1)))
        if br:
            lvl = 5
        elif tl:
            lvl = 1
        s.put(x, y, T(DARK, lvl))
    for (x, y) in sh:
        u, v = uv(x, y)
        w = 1.6 * math.sin(u * 0.32)
        if abs(v - w) < 0.6 and 10 < u < 53 and s.get(x, y) not in (DARK[5], DARK[1]):
            s.put(x, y, C("3cb8d8") if int(u) % 6 else C("9af4ff"))
        elif abs(v + 3 - w * 0.5) < 0.5 and 14 < u < 48 and (int(u) // 3) % 2 == 0 and s.get(x, y) != DARK[1]:
            s.put(x, y, C("2a6a88"))
    s.outline(OUT)
    s.outline(C("4ad8f0", 60))
    return s


# ============================================================================ blocks
def bricks(seed, pal, mortar, bw=8, bh=4, offset=4, mortar_lo=None):
    """Tileable running-bond bricks; each brick lit top-left. pal dark..light."""
    s = Sprite(N)
    rng = random.Random(seed)
    for y in range(N):
        row = y // bh
        ry = y % bh
        off = (row % 2) * offset
        for x in range(N):
            bx = (x + off) % bw
            if ry == bh - 1:
                s.put(x, y, mortar if (x + row) % 5 else (mortar_lo or mortar))
                continue
            if bx == bw - 1:
                s.put(x, y, mortar_lo or mortar)
                continue
            lvl = 2 + (hval(x, y, seed) - 0.5) * 1.6
            if ry == 0:
                lvl += 1.2
            elif ry == bh - 2:
                lvl -= 1.0
            if bx == 0:
                lvl += 0.6
            elif bx == bw - 2:
                lvl -= 0.6
            s.put(x, y, pal[max(0, min(len(pal) - 1, int(round(lvl))))])
    return s


DEEP = ramp("1e1e26", "2a2a33", "363640", "43434e", "53535e")          # deepslate brick, dark..light


def forge_brick():
    s = bricks(311, DEEP, C("5e92ba"), mortar_lo=C("3e6a8e"))
    # glints of steel in the mortar
    for (x, y) in [(3, 3), (12, 7), (7, 11), (14, 15)]:
        s.put(x, y, C("9cd0f0"))
    return s


def spirit_steel_block():
    s = Sprite(N)
    for y in range(N):
        for x in range(N):
            lvl = 2.4 + (x + y - 15) / 22.0
            if (y * 3 + x // 5) % 7 == 0:
                lvl += 0.4                                # brushed lines
            if x == 0 or y == 0:
                lvl = 0.6
            elif x == 15 or y == 15:
                lvl = 4.6
            elif x == 1 or y == 1:
                lvl = 1.4
            elif x == 14 or y == 14:
                lvl = 3.8
            s.put(x, y, T(POL, lvl))
    for (x, y) in [(3, 3), (12, 3), (3, 12), (12, 12)]:          # rivets
        s.put(x, y, POL[1])
        s.put(x + 1, y + 1, POL[4])
        s.put(x + 1, y, POL[2])
        s.put(x, y + 1, POL[2])
    for (x, y) in [(5, 8), (6, 7), (7, 6), (8, 5)]:              # sheen
        s.put(x, y, POL[1])
    return s


VEIN = [(0, 6), (3, 5), (5, 7), (8, 7), (10, 4), (13, 5), (16, 6)]
VEIN2 = [(9, 0), (8, 3), (10, 4)]
VEIN3 = [(8, 7), (7, 10), (9, 13), (8, 16)]
VEIN4 = [(0, 12), (3, 12), (7, 10)]
VEIN5 = [(13, 5), (14, 9), (12, 12), (16, 12)]


def forge_heart_core(kindled):
    base = ramp("0a0a12", "10101a", "161622", "1e1e2c") if not kindled else ramp("101828", "162236", "1c2c44", "243856")
    s, rng = noise_tile_local(707, base, [2, 5, 6, 3])
    glow = C("1e4a64") if not kindled else C("3a9ac0")
    core = C("2a8aa8") if not kindled else C("c8fcff")
    mid = C("1e6a86") if not kindled else C("7ef0ff")
    paths = [VEIN, VEIN2, VEIN3, VEIN4, VEIN5]
    pts = set()
    for pth in paths:
        for i in range(len(pth) - 1):
            for p in line_pts(*pth[i], *pth[i + 1]):
                pts.add(wrap(*p))
    for (x, y) in pts:                                   # halo
        for dx, dy in N4:
            q = wrap(x + dx, y + dy)
            if q not in pts:
                s.put(*q, glow)
    for (x, y) in pts:
        s.put(x, y, mid)
    for (x, y) in [(8, 7), (10, 4), (7, 10), (13, 5), (3, 12)]:   # vein nodes
        s.put(x, y, core)
    if kindled:
        for (x, y) in [(8, 7), (7, 10)]:
            s.put(x, y, C("ffffff"))
    return s


def noise_tile_local(seed, pal, weights, blur=1):
    rng = random.Random(seed)
    q = rank_quantize(tile_noise(rng, N, blur), weights)
    s = Sprite(N)
    for y in range(N):
        for x in range(N):
            s.put(x, y, pal[q[y][x]])
    return s, rng


def soul_forge_side():
    """Deepslate-brick hearth wall (the model uses rows 2-16): smaller bricks, dark mortar, a soot
    stain rising from the fire mouth, a plinth course at the bottom."""
    s = bricks(523, DEEP, C("14141a"), bw=8, bh=4, offset=4)
    for y in range(N):
        for x in range(N):
            if y == 15:
                s.put(x, y, DEEP[0] if x % 4 else C("0e0e12"))
    for (x, y) in [(5, 9), (11, 5), (2, 13)]:
        s.put(x, y, C("2c4a5e"))                          # cold blue soul-ash flecks
    return s


def soul_forge_top():
    s = Sprite(N)
    for y in range(N):
        for x in range(N):
            tx, ty = x % 8, y % 8
            lvl = 2 + (hval(x, y, 61) - 0.5) * 1.2
            if tx == 0 or ty == 0:
                lvl = 4.2
            elif tx == 7 or ty == 7:
                lvl = 0.2
            elif tx == 1 or ty == 1:
                lvl = 3.2
            s.put(x, y, DEEP[max(0, min(4, int(round(lvl))))])
    return s


def soul_forge_inner():
    pal = ramp("09090c", "0e0e12", "141418", "1b1b20", "24242a")
    s, rng = noise_tile_local(818, pal, [2, 4, 5, 3, 1], blur=1)
    for _ in range(7):
        x, y = rng.randrange(N), rng.randrange(N)
        s.put(x, y, C("3a3a40"))                          # grey ash
    for (x, y) in [(3, 4), (11, 9), (6, 13), (14, 2)]:
        s.put(x, y, C("2a6a8a"))                          # soul embers
    s.put(11, 10, C("5ab8e0"))
    return s


def forge_anvil():
    """Anvil sides: rows 5-7 face-slab edge (polished lip at row 5), rows 8-11 the waist, rows 12-15
    the foot with a chamfer at row 12. Rows 0-4 plain dark steel (seen only from below)."""
    s = Sprite(N)
    for y in range(N):
        for x in range(N):
            n = (hval(x, y, 91) - 0.5) * 0.8
            if y == 5:
                lvl = 0.4
            elif y in (6, 7):
                lvl = 2.0 + n + (0.8 if y == 7 else 0)
            elif 8 <= y <= 11:
                lvl = 3.4 + n + (0.6 if x in (4, 11) else 0) - (0.6 if x == 5 else 0)
            elif y == 12:
                lvl = 1.4
            elif y in (13, 14):
                lvl = 2.6 + n
            elif y == 15:
                lvl = 4.4
            else:
                lvl = 2.8 + n
            s.put(x, y, T(DARK, lvl))
    for x in (3, 12):                                     # rivets on the foot
        s.put(x, 13, DARK[1])
        s.put(x, 14, DARK[4])
    return s


def forge_anvil_top():
    """The polished striking face (the model samples x 1-15, y 3-13)."""
    s = Sprite(N)
    for y in range(N):
        for x in range(N):
            inner = 2 <= x <= 13 and 4 <= y <= 11
            if inner:
                lvl = 2.0 - (13 - x) * 0.05 + (y - 4) * 0.12
                if abs((x - y) - 2) < 1:
                    lvl -= 1.2                            # long sheen
                if hval(x, y, 33) < 0.07:
                    lvl += 1.0                            # hammer marks
                s.put(x, y, T(IRON, lvl))
            else:
                lvl = 3.0 + (hval(x, y, 34) - 0.5)
                if (x == 1 and 3 <= y <= 12) or (y == 3 and 1 <= x <= 14):
                    lvl = 1.6
                if (x == 14 and 3 <= y <= 12) or (y == 12 and 1 <= x <= 14):
                    lvl = 4.4
                s.put(x, y, T(DARK, lvl))
    s.put(4, 6, IRON[0])
    s.put(5, 6, IRON[0])
    return s


def planks(seed, pal, rows=4, nails=True):
    s = Sprite(N)
    rng = random.Random(seed)
    ends = {0: 11, 1: 4, 2: 14, 3: 7}
    for y in range(N):
        plank = (y // rows) % 4
        ry = y % rows
        for x in range(N):
            v = 2
            grain = math.sin((x + plank * 5) * 0.9 + ry * 1.7) + rng.random() * 0.8
            if grain > 1.1:
                v = 3
            elif grain < -0.6:
                v = 1
            if ry == 0:
                v = 4 if v >= 2 else 3
            if ry == rows - 1:
                v = 0
            if x == ends[plank]:
                v = 0
            s.put(x, y, pal[v])
    if nails:
        for plank, x in ends.items():
            s.put((x + 2) % N, plank * rows + 1, C("3a3e48"))
            s.put((x - 2) % N, plank * rows + 1, C("3a3e48"))
    return s


def quench_trough():
    """Water-darkened oak planks."""
    return planks(1414, ramp("3e2c1e", "54402c", "6a5038", "7c6044", "8c6e50"))


def quench_trough_water():
    pal = ramp("1c3c82", "24499a", "2c58ae", "3668c0", "4078cc")
    s, rng = noise_tile_local(1515, pal, [1, 3, 6, 4, 2], blur=2)
    for (y, x0, ln) in [(3, 2, 4), (7, 9, 5), (11, 1, 3), (13, 11, 4), (5, 13, 3)]:
        for i in range(ln):
            s.put((x0 + i) % N, y, C("6aa0e0") if i in (1, ln - 2) else C("5288d6"))
    s.put(4, 3, C("a8d0f6"))
    s.put(11, 7, C("a8d0f6"))
    return s


LEATH = ramp("9c6448", "7c4a36", "603828", "46281e", "2e1814")


def bellows_side():
    """Accordion leather: horizontal pleats two rows apart (the model shows rows 9-14)."""
    s = Sprite(N)
    for y in range(N):
        for x in range(N):
            ph = y % 2
            n = (hval(x, y, 55) - 0.5) * 0.7
            lvl = (1.0 if ph == 0 else 3.0) + n + (0.5 if x in (0, 15) else 0)
            s.put(x, y, T(LEATH, lvl))
    return s


def bellows_top():
    """Wooden board with iron studs."""
    s = planks(1616, ramp("4e3420", "66462a", "7c5834", "906a40", "a27c4c"), rows=4, nails=False)
    for (x, y) in [(3, 4), (12, 4), (3, 13), (12, 13)]:
        s.put(x, y, IRON[1])
        s.put(x + 1, y, IRON[3])
        s.put(x, y + 1, IRON[3])
        s.put(x + 1, y + 1, IRON[4])
    return s


def bellows_nozzle():
    """Iron pipe: rows 11-12 lit/shadowed along the pipe sides, columns 7-8 for its top, and the
    2x2 mouth at (7..8, 11..12) on the front."""
    s = Sprite(N)
    for y in range(N):
        for x in range(N):
            s.put(x, y, T(IRON, 3.0 + (hval(x, y, 77) - 0.5) * 0.8))
    for x in range(N):
        s.put(x, 11, IRON[1])
        s.put(x, 12, IRON[4])
    for y in range(0, 5):
        s.put(7, y, IRON[1])
        s.put(8, y, IRON[3])
    s.put(7, 11, IRON[2])
    s.put(8, 11, IRON[4])
    s.put(7, 12, IRON[4])
    s.put(8, 12, C("0e0e14"))
    return s


# ============================================================================ registry
ITEMS = {
    "raw_spirit_steel": raw_spirit_steel,
    "spirit_steel_ingot": spirit_steel_ingot,
    "condensed_reishi": condensed_reishi,
    "forge_tongs": forge_tongs,
}
for _n in range(1, 6):
    ITEMS["temper_billet_%d" % _n] = (lambda n=_n: temper_billet(n))
for _n in range(1, 6):
    ITEMS["temper_plate_%d" % _n] = (lambda n=_n: temper_plate(n))
ITEMS.update({
    "tsuba_blank": tsuba_blank, "tsuba": tsuba,
    "hilt_wrap_blank": hilt_wrap_blank, "hilt_wrap": hilt_wrap,
    "menuki_blank": menuki_blank, "menuki": menuki,
})
for _k in ("pickaxe", "axe", "shovel", "hoe"):
    ITEMS["spirit_steel_%s_blank" % _k] = (lambda k=_k: tool_blank(k))
for _k in ("pickaxe", "axe", "shovel", "hoe"):
    ITEMS["spirit_steel_%s" % _k] = (lambda k=_k: tool(k))
ITEMS["asauchi_billet"] = asauchi_billet

BLOCKS = {
    "soul_forge_side": soul_forge_side, "soul_forge_top": soul_forge_top, "soul_forge_inner": soul_forge_inner,
    "forge_anvil": forge_anvil, "forge_anvil_top": forge_anvil_top,
    "quench_trough": quench_trough, "quench_trough_water": quench_trough_water,
    "bellows_side": bellows_side, "bellows_top": bellows_top, "bellows_nozzle": bellows_nozzle,
    "forge_heart": lambda: forge_heart_core(False), "forge_heart_kindled": lambda: forge_heart_core(True),
    "forge_brick": forge_brick, "spirit_steel_block": spirit_steel_block,
}
TILING = {"forge_brick", "spirit_steel_block", "forge_heart", "forge_heart_kindled", "quench_trough_water",
          "quench_trough", "soul_forge_top", "soul_forge_inner", "soul_forge_side", "bellows_side"}
EXTRA = {}


def main():
    save_module(sys.modules[__name__])


if __name__ == "__main__":
    main()
