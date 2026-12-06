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


# ============================================================================ materials
# ---------------------------------------------------------------------------- materials
def raw_spirit_steel():
    """Refresh: a raw ore lump in the manner of vanilla raw iron. Rounded nodules of blue-grey rock, each
    lit from the top-left and set off from the one behind by its own shaded edge, a few pits, and three
    icy spirit-steel crystals jutting out of it (what tells it from the other raw ores at a glance)."""
    s = Sprite(32)
    for (cx, cy, rx, ry) in [(12, 12, 6.0, 5.0), (20, 11, 5.5, 4.6), (16, 19, 9.0, 6.0), (24.5, 20, 4.8, 4.2),
                             (8, 20, 4.6, 4.0)]:
        pts = {(x, y) for (x, y) in ellipse_set(cx, cy, rx, ry) if abs(x - cx) / rx + abs(y - cy) / ry <= 1.3}
        part(s, pts, RW, 1, 4, curve=0.3)
    for (x, y) in [(11, 13), (19, 12), (14, 21), (21, 20), (8, 21)]:      # pits: a dark dent, its lower lip lit
        s.put(x, y, RW[0])
        s.put(x + 1, y + 1, RW[4])
    rock = dict(s.px)
    prism(s, (10, 9), -38, 8, 1.8, CY)
    prism(s, (19, 8), 12, 9, 2.1, CY)
    prism(s, (25, 17), 62, 6.5, 1.6, CY)
    R.finish_item(s, RW, CY)
    del rock
    return recentre(s)


def spirit_steel_ingot():
    """Refresh: two pale polished spirit steel ingots stacked crosswise (the upper one turned a quarter), so the
    icon steps up in a silhouette none of the other ingots share. Each is lit on its top with a crisp bright
    arris and outlined on its own, so the two read apart; a stamped diamond and a glint on the upper one."""
    s = Sprite(32)
    top, front, end = slab((3, 22), (16, -8), (8, 4), 4, inset=0.8)
    ft, ff, fe = faces_fill(s, top, front, end, SP, top_k=(2, 4), front_k=(1, 1), end_k=(2, 2))
    for p in ft:
        if (p[0], p[1] + 1) in ff:
            s.put(*p, SP[4])
    up = Sprite(32)
    top2, front2, end2 = slab((7, 14), (5, -2.5), (12, 6), 4, inset=0.8)
    g2t, g2f, g2e = faces_fill(up, top2, front2, end2, SP, top_k=(3, 5), front_k=(1, 2), end_k=(2, 3))
    for p in g2t:
        if (p[0], p[1] + 1) in g2f or (p[0], p[1] + 1) in g2e:
            up.put(*p, SP[5])
    cx = int(round(sum(q[0] for q in top2) / 4.0))
    cy = int(round(sum(q[1] for q in top2) / 4.0))
    for (dx, dy) in [(-1, 0), (0, -1), (1, 0), (0, 1)]:
        up.put(cx + dx, cy + dy, SP[1] if dx + dy < 0 else SP[5])
    up.put(cx, cy, SP[3])
    R.finish_item(up, SP)
    s.px.update(up.px)
    R.finish_item(s, SP)
    return recentre(s)


def condensed_reishi():
    """Refresh: Reishi pressed into one dense double-pointed crystal (not the spray of the Reishi crystal),
    a bright core line down its length, and three small sparkles round it."""
    s = Sprite(32)
    prism(s, (16, 16), 38, 13, 4.6, CY, tip=1.1)
    prism(s, (16, 16), 218, 11, 4.6, CY, tip=1.1)
    # the condensed core: a pale line along the crystal's axis
    a = math.radians(38)
    for k in range(-7, 9):
        x, y = int(round(16 + math.sin(a) * k)), int(round(16 - math.cos(a) * k))
        if s.has(x, y):
            s.put(x, y, CY[5] if k % 4 else CY[4])
    R.finish_item(s, CY)
    for (x, y, b) in [(7, 8, True), (25, 23, False), (26, 7, False)]:
        sparkle(s, x, y, CY, b)
    return s


def forge_tongs():
    """Refresh: smith's tongs held diagonally, two iron reins crossing in an X at a rivet, leather-wrapped grips
    at the bottom-left and curved jaws at the top-right pinching a small glowing billet."""
    s = Sprite(32)

    def centre(u, sign):
        if u <= 34:
            return sign * 4.0 * (34 - u) / 30.0
        return -sign * min(3.0, (u - 34) / 5.0) + (sign * (u - 49) * 0.9 if u > 49 else 0)

    for sign, top_ in ((-1, False), (1, True)):
        sh = in_uv(lambda u, v, sg=sign: 4 <= u <= 56 and abs(v - centre(u, sg)) <= 1.0)
        for (x, y) in sh:
            u, v = uv(x, y)
            c = centre(u, sign)
            if u <= 14:
                s.put(x, y, LE[3] if v < c else LE[1] if (u % 3) else LE[0])
            elif u >= 48:
                s.put(x, y, DK[4] if v < c else DK[2])
            else:
                s.put(x, y, (IR[4] if top_ else IR[3]) if v < c else IR[1])
    billet = in_uv(lambda u, v: 52 <= u <= 60 and abs(v) <= 2)
    for (x, y) in billet:
        u, v = uv(x, y)
        s.put(x, y, HOT[4] if abs(v) < 1 and 54 <= u <= 58 else HOT[3] if v < 1 else HOT[2])
    rx, ry = xy(34, 0)
    for (x, y) in ((rx, ry), (rx + 1, ry), (rx, ry + 1), (rx + 1, ry + 1)):
        s.put(x, y, IR[2])
    s.put(rx, ry, IR[5])
    R.finish_item(s, IR, LE, DK, HOT)
    return s


# ============================================================================ temper billets / plates
PIPS = {1: [0.5], 2: [0.38, 0.62], 3: [0.3, 0.5, 0.7], 4: [0.24, 0.41, 0.59, 0.76], 5: [0.2, 0.35, 0.5, 0.65, 0.8]}


def temper_billet(n):
    """Refresh: a long, thick square-section steel bar. Its cut end shows the tier material folded into its
    core, and n thin bands of the tier material wrap round it, each standing a pixel proud of the bar, so
    the tier can be counted at a glance (1 band for Hollow bone up to 5 for the Vasto core)."""
    s = Sprite(32)
    tm = TIER_R[n]
    A, L, W, H = (3, 20), (23, -11.5), (5, 2.5), 5
    top, front, end = slab(A, L, W, H, inset=0.5)
    ft, ff, fe = faces_fill(s, top, front, end, IR, top_k=(3, 4), front_k=(1, 2), end_k=(2, 3))
    for p in ft:                                                   # crisp lit arris along the front edge
        if (p[0], p[1] + 1) in ff:
            s.put(*p, IR[5])
    core = {p for p in fe if all((p[0] + dx, p[1] + dy) in fe for dx, dy in N4)}
    R.soft_shade(s, core, tm, 2, 4)
    uL = _unit(L)
    ln = math.hypot(*L)
    for c in PIPS[n]:
        k = 3.0 + c * (ln - 6.0)
        x0, y0 = A[0] + uL[0] * k, A[1] + uL[1] * k - H - 1
        a = (round(x0), round(y0))
        b = (round(x0 + W[0]), round(y0 + W[1]))
        cc = (b[0], b[1] + H + 1)
        for q in line_pts(*a, *b):
            s.put(*q, tm[4] if q == a else tm[3])
        for q in line_pts(*b, *cc)[1:]:
            s.put(*q, tm[1])
    R.finish_item(s, IR, tm)
    return recentre(s)


def temper_plate(n):
    """Refresh: a thin hammered steel plate with the tier material folded through it (a light tint), one
    corner folded back so the tier core shows on the flap, and n round tier studs set in a row down its
    middle, so the tier can be counted at a glance."""
    s = Sprite(32)
    tm = TIER_R[n]
    base = mix(IR[3], tm[2], 0.3)
    pm = R.soft_ramp("%02x%02x%02x" % base[:3], 6, spread=0.42)
    A, L, W, H = (3, 15), (19, -9.5), (11, 5.5), 2
    top, front, end = slab(A, L, W, H)
    ft, ff, fe = faces_fill(s, top, front, end, pm, top_k=(3, 4), front_k=(1, 2), end_k=(2, 2))
    for p in ft:
        if (p[0], p[1] + 1) in ff:
            s.put(*p, pm[5])                                       # the lit front edge of the plate
    for (cx, cy) in [(9, 10), (15, 8), (12, 16), (20, 12)]:        # hammer dimples, concave
        for (dx, dy, k) in [(-1, 0, 2), (0, -1, 2), (1, 0, 4), (0, 1, 4)]:
            if (cx + dx, cy + dy) in ft:
                s.put(cx + dx, cy + dy, pm[k])
    Ct = top[2]
    uL, uW = _unit(L), _unit(W)
    P, Q = _add(Ct, uL, -8), _add(Ct, uW, -6)
    Cf = (P[0] + Q[0] - Ct[0], P[1] + Q[1] - Ct[1])
    edge = set(line_pts(round(P[0]), round(P[1]), round(Q[0]), round(Q[1])))
    cut = poly_set([Ct, P, Q]) - edge
    for p in list(s.px):
        if p in cut or (p not in ft and any((p[0], p[1] - k) in cut for k in range(1, H + 2))):
            s.put(*p, None)
    flap = poly_set([P, Q, Cf])
    R.soft_shade(s, flap, tm, 1, 3)
    for p in flap:                                                 # its shadow falls on the plate
        for q in ((p[0] + 1, p[1]), (p[0], p[1] + 1)):
            if q in ft and q not in flap and q not in edge and s.has(*q):
                s.put(*q, pm[1])
    for p in edge:
        s.put(*p, tm[4])                                           # the lit crease
    row = _add(top[0], uW, math.hypot(*W) * 0.32)
    k0 = (math.hypot(*L) - 2 - (n - 1) * 3.6) / 2.0
    for i in range(n):
        k = k0 + i * 3.6
        x, y = int(round(row[0] + uL[0] * k)), int(round(row[1] + uL[1] * k))
        s.put(x, y, tm[4])
        s.put(x + 1, y, tm[2])
        s.put(x, y + 1, tm[2])
        s.put(x + 1, y + 1, tm[1])
        for q in ((x + 2, y + 1), (x + 1, y + 2), (x + 2, y + 2)):
            if q in ft:
                s.put(*q, pm[1])
    R.finish_item(s, pm, tm)
    return recentre(s)


# ============================================================================ fittings
def tsuba_blank():
    """Refresh: a roughly forged disc, an uneven octagon with flat hammer facets round a domed middle and its
    thickness showing, gold flecks hammered in and the blade slot punched as a mark, not yet cut."""
    s = Sprite(32)
    cx, cy = 15.0, 14.5
    pts = []
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        r = 11.5 + (0.9, -0.6, 0.4, -0.8, 0.7, -0.4, 0.2, -0.9)[k]
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    disc = poly_set(pts)
    for p in {(x + 1, y + 2) for (x, y) in disc} - disc:             # the thickness, seen below-right
        s.put(*p, DL[1])
    for k in range(8):
        a0, a1 = pts[k], pts[(k + 1) % 8]
        mx, my = (a0[0] + a1[0]) / 2 - cx, (a0[1] + a1[1]) / 2 - cy
        f = (-mx - my) / (math.hypot(mx, my) * 1.414)
        wedge = poly_set([(cx, cy), a0, a1]) & disc
        sh = 4 if f > 0.5 else 3 if f > -0.1 else 2 if f > -0.7 else 1
        for p in wedge:
            s.put(*p, DL[sh])
    dome = {p for p in disc if math.hypot(p[0] - cx, p[1] - cy) < 6.5}
    R.soft_shade(s, dome, DL, 2, 4)
    R.rim_light(s, disc, DL)
    for (x, y) in [(10, 10), (19, 8), (21, 17), (11, 19), (7, 14), (17, 21)]:
        s.put(x, y, GD[5])
        s.put(x + 1, y + 1, GD[2])
    for y in range(11, 19):
        s.put(15, y, DL[0])
        s.put(16, y, DL[4])
    R.finish_item(s, DL, GD)
    return s


def tsuba():
    """Refresh: the finished round guard. A gold rim lit on its upper-left and shaded lower-right, a shakudo
    face, an inlaid gold wave ring, a raised seppa-dai round the blade slot and two half-moon side holes."""
    s = Sprite(32)
    cx, cy, Rr = 15.5, 15.5, 13.0
    disc = ellipse_set(cx, cy, Rr, Rr)
    rim = {p for p in disc if math.hypot(p[0] - cx, p[1] - cy) > Rr - 1.8}
    face = disc - rim
    R.soft_shade(s, rim, GD, 1, 5)
    for p in face:
        l = lit(p[0], p[1], cx, cy, Rr)
        s.put(*p, SKU[3] if l > 0.45 else SKU[2] if l > -0.35 else SKU[1])
    for p in face:                                                   # shadow under the rim's lit side
        if math.hypot(p[0] - cx, p[1] - cy) > Rr - 2.8 and lit(p[0], p[1], cx, cy, Rr) > 0:
            s.put(*p, SKU[0])
    for k in range(360):                                             # inlaid gold wave ring
        a = math.radians(k)
        rr = 8.0 + 0.9 * math.sin(a * 8)
        x, y = int(round(cx + rr * math.cos(a))), int(round(cy + rr * math.sin(a)))
        s.put(x, y, GD[4] if lit(x, y, cx, cy, Rr) > -0.2 else GD[2])
    seppa = ellipse_set(cx, cy, 3.6, 6.0)
    part(s, seppa, SKU, 2, 3)
    holes = set()
    for y in range(11, 21):
        holes.add((15, y))
        if 12 <= y <= 19:
            holes.add((16, y))
    for sd in (-1, 1):
        hx = cx + sd * 6.2
        for (x, y) in ellipse_set(hx, cy, 1.6, 2.8):
            if sd * (x - hx) >= -0.5:
                holes.add((x, y))
    for p in holes:
        s.put(*p, None)
    for (x, y) in holes:                                             # the far wall of each hole catches light
        for dx, dy in ((1, 0), (0, 1)):
            q = (x + dx, y + dy)
            if q not in holes and s.has(*q):
                s.put(*q, SKU[4] if q not in rim else GD[4])
    R.finish_item(s, GD, SKU)
    return s


def hilt_wrap_blank():
    """Refresh: a hank of plain white thread lying diagonally: long strands with a soft groove between each,
    tied round the middle with a dark cord, the loose ends fanning out unevenly at both tips."""
    s = Sprite(32)

    def inside(u, v):
        fan = max(0.0, abs(u - 31.5) - 15) * 0.35                    # the loose ends spread a little
        if abs(v) > 4 + fan:
            return False
        lo = 8 + (v * 5) % 5
        hi = 55 - (v * 3) % 5
        return lo <= u <= hi
    sh = in_uv(inside)
    for (x, y) in sh:
        u, v = uv(x, y)
        k = 3 if v < -1 else 2 if v < 3 else 1
        if v % 3 == 0:
            k -= 1                                                    # grooves between strands
        if v <= -4 and 13 < u < 50:
            k = 4
        s.put(x, y, WT[max(0, k)])
    for (x, y) in sh:
        u, v = uv(x, y)
        if 29 <= u <= 33:
            s.put(x, y, DK[4] if v < -2 else DK[3] if v < 2 else DK[2])
            if u == 33:
                s.put(x, y, DK[1])
    R.finish_item(s, WT, DK)
    return s


def hilt_wrap():
    """Refresh: greyscale tsuka-ito on a short hilt section, the cord crossing in an X between diamond windows
    of rayskin (regular round nodules). Pure greys only, so the dye tint colours it in game."""
    s = Sprite(32)
    g = GREYR
    sh = in_uv(lambda u, v: 6 <= u <= 56 and abs(v) <= 7)
    P = 12.0
    for (x, y) in sh:
        u, v = uv(x, y)
        f = ((u - 6) / P) % 1.0
        d = abs(f - 0.5) * 2 + abs(v) / 9.0
        lit_ = v < 0
        if d < 0.62:                                                 # rayskin in the window
            nod = (u % 4 == 0 and v % 4 == 0)
            k = (3 if lit_ else 2) + (1 if nod else 0)
        elif d < 0.8:
            k = 1                                                    # shadow under the cord's edge
        else:
            upper = (f < 0.5) == (v < 0)
            k = (6 if upper else 5) - (1 if v > 2 else 0) - (1 if v > 5 else 0)
            if v <= -6:
                k = 6
        s.put(x, y, g[k])
    for (x, y) in sh:                                                # cut ends with a collar line
        u, v = uv(x, y)
        if u <= 7 or u >= 55:
            s.put(x, y, g[4] if v < 0 else g[3])
    R.finish_item(s, g, outline_of=lambda c: C("202020"))
    return s


def menuki_blank():
    """Refresh: a small rough steel nub just out of the mould, its casting sprue still on, and a raw Reishi
    crystal set in its top."""
    s = Sprite(32)
    body = ellipse_set(15.5, 18, 9, 5.5) | ellipse_set(11, 16, 4.5, 4)
    part(s, body, DL, 1, 4, curve=0.2)
    sprue = {(x, y) for x in range(24, 28) for y in (18, 19)}
    part(s, sprue, DL, 1, 3)
    for (x, y) in [(10, 19), (18, 21), (20, 16)]:                    # casting pits
        s.put(x, y, DL[1])
        s.put(x + 1, y + 1, DL[4])
    prism(s, (15, 15), 16, 9, 2.4, CY)
    R.finish_item(s, DL, CY)
    return recentre(s)


def menuki():
    """Refresh: gold hilt ornament, a five-petal plum blossom and a bud on a sculpted branch with two leaves,
    every petal its own lit-from-the-top-left shape."""
    s = Sprite(32)
    branch = thick_path([(3, 24), (9, 22), (15, 20), (22, 16), (28, 11)])
    for (x, y) in branch:
        s.put(x, y - 1, GD[3])
        s.put(x, y, GD[2])
        s.put(x, y + 1, GD[1])
    for pts in ([(6, 23), (8, 27), (12, 28), (10, 24)], [(20, 18), (24, 22), (28, 22), (25, 18)]):
        leaf = poly_set(pts)
        part(s, leaf, GD, 1, 4)
        for p in line_pts(*pts[0], *pts[2]):
            s.put(*p, GD[1])
    for (fx, fy, r) in ((14, 13, 8.0), (25, 9, 4.2)):
        for k in range(5):
            a = math.radians(-90 + 72 * k)
            px_, py_ = fx + math.cos(a) * r * 0.6, fy + math.sin(a) * r * 0.6
            pet = ellipse_set(px_, py_, r * 0.42, r * 0.42)
            part(s, pet, GD, 1, 5, curve=0.2)
        for (x, y) in ellipse_set(fx, fy, r * 0.3, r * 0.3):
            s.put(x, y, GD[1])
        s.put(int(round(fx)), int(round(fy)), CY[4])
    R.finish_item(s, GD, CY)
    return s


# ============================================================================ tools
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
    """Refresh: the finished spirit steel tool. A polished pale-blue head shaded softly with a bright glint
    and a bevel band, on a two-tone wooden haft with a leather binding under the head."""
    s = Sprite(32)
    shape, top = head_shapes()[kind]
    haft(s, 4, top + 2, binds=(top - 3, 9))
    head_part(s, shape, SP, 1, 4)
    pts = sorted(shape, key=lambda p: (p[0] + p[1], p[0]))
    glint = [p for p in pts if all((p[0] + dx, p[1] + dy) in shape for dx, dy in N8)][:3]
    for p in glint:
        s.put(*p, SP[5])
    R.finish_item(s, SP, WD, LE)
    return s


def tool_blank(kind):
    """Refresh: the rough forged head only, no handle yet. Dull grey steel, a few dark patches of fire scale,
    a hammer-bright spot, and the eye punched right through where the haft will go."""
    s = Sprite(32)
    shape, top = head_shapes(th=1.0 if kind == "pickaxe" else 0.0)[kind]
    ex, ey = xy(top, 0)
    eye = {(ex, ey), (ex + 1, ey), (ex, ey + 1), (ex + 1, ey + 1)}
    shape = set(shape) | eye
    f = 1.0 if kind == "pickaxe" else 1.35
    xs = [p[0] for p in shape]
    ys = [p[1] for p in shape]
    ccx, ccy = (min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0

    def scale(pts):
        out = set()
        for y in range(32):
            for x in range(32):
                if (math.floor((x - 15.5) / f + ccx + 0.5), math.floor((y - 15.5) / f + ccy + 0.5)) in pts:
                    out.add((x, y))
        return out
    head, hole = scale(shape), scale(eye)
    head_part(s, head, DL, 1, 4)
    inner = sorted(p for p in head if all((p[0] + dx, p[1] + dy) in head for dx, dy in N8))
    for p in inner[len(inner) // 3::max(1, len(inner) // 3)][:2]:  # fire scale: short dark streaks
        for i in range(3):
            q = (p[0] + i, p[1] - i // 2)
            if q in head and q not in hole and all((q[0] + dx, q[1] + dy) in head for dx, dy in N4):
                s.put(*q, R.step(DL, s.get(*q), -1))
    if inner:
        p = inner[len(inner) // 6]
        s.put(*p, DL[5])                                             # hammer-bright spot
    for p in hole:
        s.put(*p, None)
    for (x, y) in hole:                                              # the eye's far wall lit, near wall dark
        for dx, dy in N4:
            q = (x + dx, y + dy)
            if q in head and q not in hole:
                s.put(*q, DL[4] if dx + dy > 0 else DL[0])
    R.finish_item(s, DL)
    return s


def asauchi_billet():
    """Refresh: a long billet of dark spirit steel, squared ends, lit along its back, with the cyan Reishi
    folded through it showing as a wavering line of light (opaque, no glow)."""
    s = Sprite(32)
    sh = in_uv(lambda u, v: 6 <= u <= 57 and -4 <= v <= 3)
    for (x, y) in sh:
        u, v = uv(x, y)
        s.put(x, y, DK[4] if v <= -3 else DK[3] if v < 0 else DK[2] if v < 2 else DK[1])
        if u <= 7:
            s.put(x, y, DK[3] if v < 0 else DK[2])                  # the squared end, facing the light
    for (x, y) in sh:
        u, v = uv(x, y)
        w = 1.6 * math.sin(u * 0.3)
        if abs(v - w) < 0.6 and 11 < u < 53:
            s.put(x, y, CY[5] if int(u) % 7 == 0 else CY[3])
        elif abs(v - w + 2.4) < 0.5 and 15 < u < 47 and (int(u) // 3) % 2 == 0:
            s.put(x, y, CY[1])
    R.finish_item(s, DK, CY)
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
    # Dressed deepslate ashlar: two courses of long blocks with dark, recessed joints, so a whole forge floor reads as
    # calm stone and the machine and its soul light stand out on it (the old small bricks had bright blue mortar on
    # every row, which made a 7x7 floor busy). Hard-edged: a lit top row and left column, a shaded lower row and right
    # column on each block, a few chisel chips.
    s = bricks(311, DEEP, C("16161d"), bw=16, bh=8, offset=8, mortar_lo=C("101016"))
    for (x, y) in [(3, 2), (4, 2), (11, 4), (6, 10), (13, 12), (14, 12), (2, 13)]:
        s.put(x, y, DEEP[0])                                     # chisel chips
    for (x, y) in [(3, 1), (11, 3), (6, 9), (13, 11)]:
        s.put(x, y, DEEP[4])                                     # their lit edge
    s.put(9, 7, C("3e6a8e"))                                     # one cold glint of steel in a joint
    s.put(1, 15, C("3e6a8e"))
    return s


def spirit_steel_block():
    """Refresh: two polished spirit steel plates, each a raised panel lit along its top-left edge with a soft
    gradient across its face, a short diagonal sheen, and two rivets."""
    t = R.Tile(16)
    for (y0, y1) in ((0, 7), (8, 15)):
        R.bevel_rect(t, 0, y0, 15, y1, SP, face=3, hi=2, lo=2)
        face = {(x, y) for y in range(y0 + 1, y1) for x in range(1, 15)}
        R.soft_shade(t, face, SP, 2, 4, light=(1.0, 0.6))
        for (x, y) in [(6, y0 + 4), (7, y0 + 3), (8, y0 + 2)]:
            t.put(x, y, SP[5])
        for x in (3, 12):
            t.put(x, y0 + 3, SP[5])
            t.put(x + 1, y0 + 3, SP[3])
            t.put(x, y0 + 4, SP[3])
            t.put(x + 1, y0 + 4, SP[1])
    return t


VEIN = [(0, 6), (3, 5), (5, 7), (8, 7), (10, 4), (13, 5), (16, 6)]
VEIN2 = [(9, 0), (8, 3), (10, 4)]
VEIN3 = [(8, 7), (7, 10), (9, 13), (8, 16)]
VEIN4 = [(0, 12), (3, 12), (7, 10)]
VEIN5 = [(13, 5), (14, 9), (12, 12), (16, 12)]


def forge_heart_core(kindled):
    # The Great Forge's Heart, sunk in the floor under the anvil: an iron-framed seat with four rivets, a diamond core
    # in an iron setting (the same diamond as the marks on the forge's hammer and cogwheel), and four veins of soul
    # light running out to the corners, the way the forge's floor veins run out to the pillars. Between the veins, a
    # small iron grate over a dark well on each side. Unlit it is cold and dim; kindled the core is white-hot and the
    # veins bright. Hard-edged: every part has a lit top-left and a shaded bottom-right pixel, no smooth ramps.
    IRON = ramp("15161d", "24272f", "353a46", "4c5361", "66707f")       # dark..light
    WELL = ramp("07080c", "0c0e14", "12141c")
    if kindled:
        halo, vein, bright, hot = C("2a7fa6"), C("6fe6fa"), C("bff8ff"), C("ffffff")
        well_glow = C("13283a")
    else:
        halo, vein, bright, hot = C("123447"), C("1f5f7c"), C("2d8aaa"), C("3fa6c4")
        well_glow = None
    s = Sprite(N)
    for y in range(N):
        for x in range(N):
            s.put(x, y, WELL[(x * 7 + y * 13) % 5 // 2])
    # the frame: two pixels of iron round the edge, lit top-left, shaded bottom-right
    for y in range(N):
        for x in range(N):
            edge = min(x, y, 15 - x, 15 - y)
            if edge == 0:
                s.put(x, y, IRON[3] if (x == 0 or y == 0) and x != 15 and y != 15 else IRON[0])
            elif edge == 1:
                s.put(x, y, IRON[2] if (x == 1 or y == 1) and x != 14 and y != 14 else IRON[1])
    for (x, y) in [(2, 2), (13, 2), (2, 13), (13, 13)]:               # rivets at the corners of the well
        s.put(x, y, IRON[4]); s.put(x + 1, y, IRON[2]); s.put(x, y + 1, IRON[2]); s.put(x + 1, y + 1, IRON[0])
    # a small grate on each side between the veins: three iron bars over the dark well
    for k in (6, 8, 10):
        for t in (3, 4):
            for (x, y) in [(k, t), (k, 15 - t), (t, k), (15 - t, k)]:
                s.put(x, y, IRON[2] if t == 3 else IRON[1])
            if well_glow:
                for (x, y) in [(k - 1, 4), (k - 1, 11), (4, k - 1), (11, k - 1)]:
                    if s.get(x, y) in [WELL[0], WELL[1], WELL[2]]:
                        s.put(x, y, well_glow)
    # the veins: the two diagonals, from the core's setting out to the rivets, with a halo beside them
    for i in range(3, 6):
        for (x, y) in [(i, i), (15 - i, i), (i, 15 - i), (15 - i, 15 - i)]:
            for (hx, hy) in [(x + 1, y), (x - 1, y)]:
                if s.get(hx, hy) in [WELL[0], WELL[1], WELL[2]]:
                    s.put(hx, hy, halo)
            s.put(x, y, vein)
    # the core: a diamond (|dx| + |dy| <= 3 round the centre) in an iron setting
    for y in range(N):
        for x in range(N):
            d = abs(x - 7.5) + abs(y - 7.5)
            if d <= 1:
                s.put(x, y, hot)
            elif d <= 2:
                s.put(x, y, bright)
            elif d <= 3:
                s.put(x, y, vein)
            elif d <= 4:                                          # the setting: lit on the upper left, shaded lower right
                s.put(x, y, IRON[4] if x + y < 15 else IRON[1])
    if kindled:
        s.put(6, 6, hot)                                          # a glint where the veins meet the setting
    return s


def soul_forge_side():
    """Refresh: the hearth wall in deepslate brick (the model shows rows 2-16): small bricks with a lit top
    and left edge, dark joints, soot darkening the bricks over the middle, a plinth course at the bottom
    and three cold blue flecks of soul-ash."""
    t = soft_bricks(523, DEEPR, 8, 4, 4, mortar=0, faces=(2, 3, 3))
    f = R.field(77)
    for y in range(15):
        for x in range(16):
            soot = f[(x, y)] * 0.6 + (1 - abs(x - 7.5) / 8.0) * 0.6 + (1 - y / 15.0) * 0.3
            if soot > 0.95 and t.get(x, y) != DEEPR[0]:
                t.put(x, y, R.step(DEEPR, t.get(x, y), -1))
    for x in range(16):
        t.put(x, 15, DEEPR[1] if x % 4 else DEEPR[0])
    for (x, y) in [(5, 9), (11, 5), (2, 13)]:
        t.put(x, y, CY[1])
    return t


def soul_forge_top():
    """Refresh: four dressed deepslate slabs, each a raised panel lit on its top-left edge with a soft face."""
    t = R.Tile(16)
    for (x0, y0) in ((0, 0), (8, 0), (0, 8), (8, 8)):
        R.bevel_rect(t, x0, y0, x0 + 7, y0 + 7, DEEPR, face=2, hi=2, lo=2)
        face = {(x, y) for y in range(y0 + 1, y0 + 7) for x in range(x0 + 1, x0 + 7)}
        R.soft_shade(t, face, DEEPR, 2, 3)
    R.dots(t, DEEPR, 61, 4, where=lambda x, y: x % 8 not in (0, 7) and y % 8 not in (0, 7))
    return t


def soul_forge_inner():
    """Refresh: the inside of the hearth, soft drifts of dark ash with a few grey flakes and soul embers."""
    pal = R.soft_ramp("1c1c22", 5, spread=0.45)
    t = R.soft_tile(pal, 818, shades=(0, 1, 2, 3), weights=(2, 4, 4, 2), octaves=((1.0, 8), (0.7, 4), (0.25, 2)))
    R.dots(t, pal, 819, 5, k=(1,))
    for (x, y) in [(3, 4), (11, 9), (6, 13), (14, 2)]:
        t.put(x, y, CY[1])
    t.put(11, 10, CY[3])
    return t


def forge_anvil():
    """Refresh (sides; rows the model samples): row 5 the polished lip, rows 6-7 the face slab's edge, rows
    8-11 the waist, row 12 the chamfer, rows 13-15 the foot with two rivets. Rows 0-4 plain dark steel."""
    t = R.Tile(16)
    rows = {5: 5, 6: 3, 7: 2, 8: 1, 9: 2, 10: 2, 11: 1, 12: 4, 13: 3, 14: 2, 15: 0}
    for y in range(16):
        for x in range(16):
            k = rows.get(y, 2)
            if 8 <= y <= 11 and x in (4, 11):
                k = min(5, k + 1)                                # the waist's own edges
            if y in (6, 7, 13, 14, 9, 10) and x >= 12:
                k = max(0, k - 1)                                # soft turn away from the light
            t.put(x, y, DK[k])
    for x in (3, 12):
        t.put(x, 13, DK[5])
        t.put(x, 14, DK[0])
    return t


def forge_anvil_top():
    """Refresh: the polished striking face (the model samples x 1-15, y 3-13) inside a dark steel rim, a long
    sheen and two hammer marks."""
    t = R.Tile(16)
    for y in range(16):
        for x in range(16):
            t.put(x, y, DK[2])
    for x in range(1, 15):
        t.put(x, 3, DK[4])
        t.put(x, 12, DK[0])
    for y in range(3, 13):
        t.put(1, y, DK[4])
        t.put(14, y, DK[0])
    face = {(x, y) for y in range(4, 12) for x in range(2, 14)}
    R.soft_shade(t, face, IR, 2, 4)
    for k in range(6):
        if (4 + k, 9 - k) in face:
            t.put(4 + k, 9 - k, IR[5])
    for (x, y) in [(9, 6), (6, 9)]:
        t.put(x, y, IR[1])
        t.put(x + 1, y + 1, IR[4])
    return t


def quench_trough():
    """Refresh: water-darkened oak planks."""
    return R.planks(R.soft_ramp("5a4430", 6, spread=0.35), 1414, joints=(11, 4, 14, 7))


def quench_trough_water():
    """Refresh: deep blue water in soft drifts, a few two-tone ripple dashes and two glints."""
    pal = R.soft_ramp("2c58ae", 5, spread=0.3)
    t = R.soft_tile(pal, 1515, shades=(0, 1, 2, 3), weights=(1, 4, 5, 2))
    for (y, x0, ln) in [(3, 2, 4), (7, 9, 5), (11, 1, 3), (13, 11, 4)]:
        for i in range(ln):
            t.put(x0 + i, y, pal[4] if 0 < i < ln - 1 else pal[3])
            t.put(x0 + i, y + 1, pal[1])
    t.put(4, 3, C("b8dcfa"))
    t.put(11, 7, C("b8dcfa"))
    return t


LEATH = ramp("9c6448", "7c4a36", "603828", "46281e", "2e1814")


def bellows_side():
    """Refresh: accordion leather, a pleat every two rows (the lit fold on top, the shaded fold under it),
    the folds lighter toward the left and darker at the stitched edges (the model shows rows 9-14)."""
    rp = R.soft_ramp("74462e", 6, spread=0.38)
    t = R.Tile(16)
    for y in range(16):
        for x in range(16):
            k = (4 if y % 2 == 0 else 1) - (1 if x >= 11 else 0)
            if x in (0, 15):
                k = max(0, k - 1)
            t.put(x, y, rp[k])
    return t


def bellows_top():
    """Refresh: a wooden board in streaked planks with four iron studs."""
    t = R.planks(R.soft_ramp("7c5834", 6, spread=0.35), 1616, joints=(12, 5, 9, 2), nails=False)
    for (x, y) in [(3, 4), (12, 4), (3, 13), (12, 13)]:
        t.put(x, y, IR[5])
        t.put(x + 1, y, IR[3])
        t.put(x, y + 1, IR[3])
        t.put(x + 1, y + 1, IR[1])
    return t


def bellows_nozzle():
    """Refresh: iron pipe. Rows 11-12 are the pipe's lit and shaded sides, columns 7-8 its top (rows 0-4),
    and the 2x2 mouth at (7..8, 11..12) on the front."""
    t = R.flat(IR, 2)
    R.dots(t, IR, 77, 5, k=(-1, 1))
    for x in range(16):
        t.put(x, 11, IR[4])
        t.put(x, 12, IR[0])
    for y in range(0, 5):
        t.put(7, y, IR[4])
        t.put(8, y, IR[2])
    t.put(7, 11, IR[2])
    t.put(8, 11, IR[0])
    t.put(7, 12, IR[0])
    t.put(8, 12, C("161820"))
    return t


def cells(seed, count):
    """Tileable Voronoi cells on the 16x16 tile: (cell index per pixel, cell centres). Hard edges, no blending."""
    rng = random.Random(seed)
    pts = [(rng.uniform(0, N), rng.uniform(0, N)) for _ in range(count)]
    owner = {}
    for y in range(N):
        for x in range(N):
            best, bi = 1e9, 0
            for i, (px, py) in enumerate(pts):
                dx = min(abs(x + 0.5 - px), N - abs(x + 0.5 - px))
                dy = min(abs(y + 0.5 - py), N - abs(y + 0.5 - py))
                d = dx * dx + dy * dy
                if d < best:
                    best, bi = d, i
            owner[(x, y)] = bi
    return owner, rng


def forge_iron():
    """Refresh: hammered dark forge iron, flat facets each with its own soft face, lit on the top-left edge
    and shadowed on the bottom-right, and a few bright scale specks. Tiles both ways."""
    owner, rng = cells(2027, 11)
    tone = {i: rng.choice((2, 3, 3)) for i in range(11)}
    t = R.Tile(16)
    for y in range(16):
        for x in range(16):
            i = owner[(x, y)]
            k = tone[i]
            if owner[((x + 1) % 16, y)] != i or owner[(x, (y + 1) % 16)] != i:
                k = 0
            elif owner[((x - 1) % 16, y)] != i or owner[(x, (y - 1) % 16)] != i:
                k = 4
            elif owner[((x + 2) % 16, y)] != i or owner[(x, (y + 2) % 16)] != i:
                k = k - 1
            t.put(x, y, DK[k])
    for (x, y) in [(2, 3), (9, 1), (13, 9), (6, 12)]:
        t.put(x, y, DK[5])
    return t


def soul_forge_coals():
    """Refresh: the hearth's bed of coals, black lumps split by cracks glowing soul-fire blue, a few lumps
    blue-hot on their lit face. Tiles both ways."""
    owner, rng = cells(4242, 9)
    hot = {i: rng.random() < 0.3 for i in range(9)}
    tone = {i: rng.choice((1, 2, 2)) for i in range(9)}
    coal = R.soft_ramp("24242c", 5, spread=0.45)
    t = R.Tile(16)
    for y in range(16):
        for x in range(16):
            i = owner[(x, y)]
            right = owner[((x + 1) % 16, y)] > i
            down = owner[(x, (y + 1) % 16)] > i
            up = owner[(x, (y - 1) % 16)] != i
            left = owner[((x - 1) % 16, y)] != i
            if right or down:
                c = CY[3] if (x * 3 + y * 5) % 7 < 2 else CY[1]
            elif up or left:
                c = CY[2] if hot[i] else coal[tone[i] + 1]
            else:
                c = coal[tone[i]]
            t.put(x, y, c)
    for (x, y) in [(4, 5), (12, 11)]:
        t.put(x, y, CY[5])
    return t


# STYLE.md: soft hue-shifted ramps, one lit and one shaded edge per part, part-coloured outlines, no noise.
# Every ramp below is dark..light (index 0 = darkest), unlike the art3 ramps above.
R = __import__("refresh")


SP = R.soft_ramp("86b6d6", 6, spread=0.5)            # polished spirit steel


RW = R.soft_ramp("62809a", 6, spread=0.42)           # raw spirit-steel ore rock


DL = R.soft_ramp("6c7a8e", 6, spread=0.4)            # dull, unpolished blank steel


IR = R.soft_ramp("8a90a0", 6, spread=0.45)           # iron


DK = R.soft_ramp("434a5e", 6, spread=0.42)           # dark forge steel


WD = R.soft_ramp("8c5e36", 6, spread=0.35)           # wood


LE = R.soft_ramp("74462e", 5, spread=0.35)           # leather


CY = R.soft_ramp("3cc6ec", 6, spread=0.5)            # Reishi cyan


GD = R.soft_ramp("cc9c2c", 6, spread=0.45)           # gold


SKU = R.soft_ramp("30344a", 5, spread=0.42)          # shakudo blue-black


WT = R.soft_ramp("d6d8e2", 5, spread=0.25)           # white thread


DEEPR = R.soft_ramp("3a3a46", 6, spread=0.4)         # deepslate of the hearth


HOT = [C("a82a12"), C("dc5418"), C("f88c2a"), C("ffc850"), C("fff2c0")]   # forge heat, dark..light


TIER_R = {
    1: R.soft_ramp("d8d0be", 5, spread=0.3),         # Hollow bone white
    2: R.soft_ramp("4c4e5e", 5, spread=0.42),        # grey-black Menos
    3: R.soft_ramp("dcc28a", 5, spread=0.32),        # Adjuchas fang ivory
    4: R.soft_ramp("8a66c6", 5, spread=0.42),        # Tempering Stone purple
    5: R.soft_ramp("a8263a", 5, spread=0.42),        # Vasto core dark red
}


# pure greys for the hilt wrap: the dye tint colours it in game, so no hue at all (dark..light)
GREYR = [C("%02x%02x%02x" % (v, v, v)) for v in (70, 98, 128, 158, 188, 214, 238)]


def part(s, pts, rp, lo, hi, light=(1.0, 1.0), curve=0.0, rim=True):
    """One part, shaded softly from rp[hi] at its top-left to rp[lo], with its lit and shaded edge."""
    pts = set(pts)
    R.soft_shade(s, pts, rp, lo, hi, light=light, curve=curve)
    if rim:
        R.rim_light(s, pts, rp)
        R.shade_edge(s, pts, rp)
    return pts


def recentre(s, cx=15.5, cy=15.5):
    """Move every pixel so the sprite's bounding box is centred on the canvas."""
    xs = [p[0] for p in s.px]
    ys = [p[1] for p in s.px]
    dx = int(round(cx - (min(xs) + max(xs)) / 2.0))
    dy = int(round(cy - (min(ys) + max(ys)) / 2.0))
    s.px = {(x + dx, y + dy): c for (x, y), c in s.px.items()}
    return s


def prism(s, base, ang, length, w, rp, tip=1.3):
    """A pointed crystal prism from base along ang (degrees from straight up, + = right): the face toward
    the top-left lit, a bright ridge, the far face in shade, a pale point. Returns its pixels."""
    a = math.radians(ang)
    ax, ay = math.sin(a), -math.cos(a)
    px, py = -ay, ax
    sgn = 1 if -(px + py) > 0 else -1                  # q * sgn > 0 is the side facing the light
    top = len(rp) - 1
    pts = {}
    for y in range(32):
        for x in range(32):
            dx, dy = x - base[0], y - base[1]
            t = dx * ax + dy * ay
            q = dx * px + dy * py
            if t < -0.3 or t > length:
                continue
            lim = w if t < length - w * tip else (length - t) / tip
            if abs(q) <= lim + 0.3:
                pts[(x, y)] = (t / length, q * sgn / max(w, 0.5))
    for p, (t, q) in pts.items():
        if t > 0.86:
            k = top
        elif abs(q) < 0.3:
            k = top - 1 if t > 0.25 else top - 2       # the ridge
        elif q > 0:
            k = top - 2 if t > 0.3 else top - 3        # lit face
        else:
            k = top - 4 if t < 0.5 else top - 3        # far face
        s.put(*p, rp[max(0, k)])
    return set(pts)


def sparkle(s, x, y, rp, big=False):
    """A small opaque sparkle cross, drawn after the outline: bright heart, mid arms."""
    s.put(x, y, rp[-1])
    for dx, dy in N4:
        s.put(x + dx, y + dy, rp[-3])
    if big:
        for dx, dy in N4:
            s.put(x + 2 * dx, y + 2 * dy, rp[-4])


def _add(p, q, k=1.0):
    return (p[0] + q[0] * k, p[1] + q[1] * k)


def _unit(v):
    ln = math.hypot(*v) or 1.0
    return (v[0] / ln, v[1] / ln)


def slab(A, L, W, H, inset=0.0):
    """Corners of a bar or slab seen from above-left: footprint A, A+L, A+L+W, A+W; the top face raised
    H px and inset `inset` px on every side (a cast, tapered bar). Returns (top, front, end) polygons:
    front = the near long side (faces down-right), end = the near short side (faces down-left)."""
    uL, uW = _unit(L), _unit(W)
    B, D = _add(A, L), _add(A, W)
    Cc = _add(B, W)
    up = (0, -H)
    At = _add(_add(_add(A, uL, inset), uW, inset), up)
    Bt = _add(_add(_add(B, uL, -inset), uW, inset), up)
    Ct = _add(_add(_add(Cc, uL, -inset), uW, -inset), up)
    Dt = _add(_add(_add(D, uL, inset), uW, -inset), up)
    return [At, Bt, Ct, Dt], [Dt, Ct, Cc, D], [At, Dt, D, A]


def faces_fill(s, top, front, end, rp, top_k=(3, 5), front_k=(1, 2), end_k=(2, 3)):
    """Fill the three visible faces of slab() softly (end, front, then top over them). Returns the sets."""
    fe, ff, ft = poly_set(end), poly_set(front), poly_set(top)
    fe -= ft
    ff -= ft
    R.soft_shade(s, fe, rp, *end_k)
    R.soft_shade(s, ff, rp, *front_k, light=(1.0, 0.3))
    R.soft_shade(s, ft, rp, *top_k)
    return ft, ff, fe


# ---------------------------------------------------------------------------- tools
def haft(s, u0, u1, binds=()):
    """Wooden haft along the diagonal, lit back, shaded front, leather bindings at `binds`."""
    sh = in_uv(lambda u, v: u0 <= u <= u1 and -1 <= v <= 1)
    for (x, y) in sh:
        u, v = uv(x, y)
        if any(abs(u - b) <= 1 for b in binds):
            s.put(x, y, LE[3] if v < 0 else LE[1])
        else:
            s.put(x, y, WD[4] if v < 0 else WD[2] if v == 0 else WD[1])
    for b in binds:
        x, y = xy(b + 2, 0)
        if (x, y) in sh:
            s.put(x, y, LE[0])
    return sh


def head_part(s, shape, rp, lo, hi):
    """A tool head: soft across its face from the top-left, lit and shaded edges, a bevel band inside."""
    shape = set(shape)
    R.soft_shade(s, shape, rp, lo, hi)
    inner = {p for p in shape if all((p[0] + dx, p[1] + dy) in shape for dx, dy in ((1, 0), (0, 1), (1, 1)))}
    edge2 = {p for p in inner if any((p[0] + dx, p[1] + dy) not in shape for dx, dy in ((2, 0), (0, 2), (2, 2)))}
    for p in edge2:
        s.put(*p, R.step(rp, s.get(*p), -1))
    R.rim_light(s, shape, rp)
    R.shade_edge(s, shape, rp)


# ---------------------------------------------------------------------------- blocks
def soft_bricks(seed, rp, bw, bh, offset, mortar=0, faces=(2, 3)):
    """Running-bond bricks on a wrapping Tile: each brick one face shade, a lit top row and left column,
    a shaded bottom row and right column, dark mortar joints (rp[mortar])."""
    rng = random.Random(seed)
    t = R.Tile(16)
    for row in range(16 // bh):
        off = (row % 2) * offset
        for b in range(16 // bw):
            face = rng.choice(faces)
            x0, y0 = b * bw + off, row * bh
            for y in range(y0, y0 + bh):
                for x in range(x0, x0 + bw):
                    lx, ly = x - x0, y - y0
                    if ly == bh - 1 or lx == bw - 1:
                        t.put(x, y, rp[mortar])
                    elif ly == 0 or lx == 0:
                        t.put(x, y, rp[min(len(rp) - 1, face + 1)])
                    elif ly == bh - 2 or lx == bw - 2:
                        t.put(x, y, rp[face - 1])
                    else:
                        t.put(x, y, rp[face])
    return t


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
    "forge_iron": forge_iron, "soul_forge_coals": soul_forge_coals,
}
TILING = {"forge_brick", "spirit_steel_block", "forge_heart", "forge_heart_kindled", "quench_trough_water",
          "quench_trough", "soul_forge_top", "soul_forge_inner", "soul_forge_side", "bellows_side",
          "forge_iron", "soul_forge_coals"}
EXTRA = {}


def main():
    save_module(sys.modules[__name__])


if __name__ == "__main__":
    main()
