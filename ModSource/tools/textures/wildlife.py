"""Soul Society wildlife items (Design/HollowRoster.md, "Passive creatures"): the two pond fish, their cooked
forms, their water buckets (32x32 like the mod's other items), and the 16x16 spawn eggs of the Hell Butterfly, the
Spirit Koi and the Rukongai Sweetfish. Hand-drawn in code in the house style (top-left light, shaded ramps, 1px dark outline, no anti-aliasing).

Writes only the textures listed in ITEMS and EGGS; nothing else is touched.

    python ModSource/tools/textures/wildlife.py     # also writes tools/preview/wildlife.png
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from pixlib import *  # noqa: E402,F401,F403
import eggs  # noqa: E402

eggs.MASKS.setdefault("none", [])



# =========================================================================== palettes
WHITE = ramp("fbfaf6", "ebe7df", "cac4b8", "9c9488")
RED = ramp("f6825c", "dc3e26", "aa2618", "781810")
SHEEN = C("e4f4ff")
KOI_OUT = C("3a2224")
EYE = C("141216")

GOLD = ramp("f6cc78", "dc9c4a", "b0702c", "7a4618")
CHAR = C("3e2010")
FLESH = ramp("fbf4e8", "e6d8c2")
GRILL_OUT = C("3a2010")

OLIVE = ramp("a8b47c", "808e56", "606c40", "434c2e")
SILVER = ramp("f2f4ee", "ccd0c8", "a4aaa0", "7a8076")
AYU_OUT = C("232a1e")
SPOT = C("f2d23a")

BROWN = ramp("e8bc72", "c48844", "905c28", "5e3614")
SALT = ramp("ffffff", "eceae2", "c8c2b6")
WOOD = ramp("ecd09a", "bc9258", "805c30")


# =========================================================================== fish (32x32)
# Every fish lies in the vanilla raw-fish pose: head top-right, tail bottom-left. In fish coordinates u runs
# tail -> head along the body and v runs across it; negative v is the top-left side, the back, which takes the
# light.
R2 = math.sqrt(2.0)


def fuv(x, y, cx, cy):
    dx, dy = x - cx, y - cy
    return (dx - dy) / R2, (dx + dy) / R2


def body_px(cx, cy, u0, u1, hw):
    """{(x, y): (u, v, vr)} of the pixels inside the body; vr = v / half-width, -1 back .. 1 belly."""
    out = {}
    for y in range(32):
        for x in range(32):
            u, v = fuv(x, y, cx, cy)
            if u0 <= u <= u1:
                w = hw(u)
                if w > 0.3 and abs(v) <= w:
                    out[(x, y)] = (u, v, v / w)
    return out


def ring_px(cx, cy, u0, u1, inner, outer, side):
    """Fin pixels between the body edge inner(u) and outer(u) on one side (-1 back, 1 belly)."""
    out = {}
    for y in range(32):
        for x in range(32):
            u, v = fuv(x, y, cx, cy)
            if u0 <= u <= u1 and inner(u) < v * side <= outer(u):
                out[(x, y)] = (u, v * side - inner(u))
    return out


def tail_px(cx, cy, root, length, w0, spread, fork):
    """Tail fan beyond the body's root (u = root), opening toward the bottom-left, with a forked end."""
    out = {}
    for y in range(32):
        for x in range(32):
            u, v = fuv(x, y, cx, cy)
            d = root - u
            if 0 <= d <= length:
                w = w0 + d * spread
                cut = (d - (length - fork)) * 1.3
                if abs(v) <= w and not (cut > 0 and abs(v) < cut):
                    out[(x, y)] = (d, v)
    return out


def k_of(vr, u=0.0, head=99.0, edge=False):
    if u > head:
        vr += (u - head) * 0.12          # the snout turns away from the light
    k = 0 if vr < -0.55 else 1 if vr < 0.12 else 2 if vr < 0.62 else 3
    return max(k, 2) if edge else k


def is_edge(shape, x, y):
    return (x + 1, y) not in shape or (x, y + 1) not in shape


# palettes
WHITE = ramp("fbfaf6", "ebe7df", "cac4b8", "9c9488")
RED = ramp("f6825c", "dc3e26", "aa2618", "781810")
FIN = ramp("e8e4dc", "d0c8bc", "b0a89a", "8a8276")
SHEEN = C("e4f4ff")
KOI_OUT = C("3a2224")
EYE = C("141216")

GOLD = ramp("f6cc78", "dc9c4a", "b0702c", "7a4618")
CHAR = ramp("5a3010", "34180a")
FLESH = ramp("fbf4e8", "e6d8c2", "c8b498")
GRILL_OUT = C("3a2010")

OLIVE = ramp("aab67e", "828f58", "626e42", "434c2e")
SILVER = ramp("f2f4ee", "cfd3ca", "a6aca2", "7a8076")
AYU_OUT = C("232a1e")
SPOT = ramp("fae27a", "eec230")

BROWN = ramp("eec27a", "c88a46", "94602a", "603816")
SCORCH = C("3e2410")
SALT = ramp("ffffff", "eeece6", "cdc8bc")
WOOD = ramp("f0d6a0", "c49a5e", "8a6434", "5a3e1e")

# --- koi --------------------------------------------------------------------
KOI_C = (15.0, 16.5)


def koi_hw(u):
    """Fat koi: deep shoulders, a round head, a narrow tail root."""
    if u > 9.0:
        return max(0.0, 5.0 - (u - 9.0) ** 1.6 * 0.35)
    if u > 0.0:
        return 5.0
    return max(1.4, 5.0 + u * 0.42)


def koi_parts():
    cx, cy = KOI_C
    body = body_px(cx, cy, -8.8, 14.6, koi_hw)
    tail = tail_px(cx, cy, -8.4, 6.6, 1.3, 0.72, 2.6)
    dorsal = ring_px(cx, cy, -4.5, 5.0, koi_hw, lambda u: koi_hw(u) + 2.6 - abs(u - 0.2) * 0.3, -1)
    pect = ring_px(cx, cy, 4.5, 8.4, koi_hw, lambda u: koi_hw(u) + (u - 4.5) * 0.85, 1)
    pelvic = ring_px(cx, cy, -3.5, -0.8, koi_hw, lambda u: koi_hw(u) + (u + 3.5) * 0.75, 1)
    fins = {**dorsal, **pect, **pelvic}
    for p in body:
        fins.pop(p, None)
        tail.pop(p, None)
    return body, tail, fins


def koi_red(u, vr):
    """Kohaku pattern in fish coordinates: a red cap on the head, a big saddle, a dab before the tail."""
    wob = 0.25 * math.sin(u * 1.3)
    if u > 10.6 and vr < 0.35 + wob:
        return True                                   # tancho-style cap over the head
    if -1.5 < u < 7.0 and vr < 0.45 + wob - max(0.0, u - 5.0) * 0.3:
        return True                                   # the saddle over the shoulders
    if -7.0 < u < -4.4 and vr < -0.1 + wob:
        return True                                   # a small patch before the tail
    return False


def koi_eye():
    cx, cy = KOI_C
    u, v = 11.6, -0.5
    return round(cx + (u + v) / R2 - 0.5), round(cy + (v - u) / R2 - 0.5)


def spirit_koi():
    """A raw kohaku koi: fat white body with red patches, a pale sheen on the back, flowing white fins."""
    s = Sprite(32)
    body, tail, fins = koi_parts()
    for p, (d, v) in tail.items():
        k = 1 if v < -0.5 else 2
        if abs(round(v * 1.4)) % 2 == 1 and d > 1.5:
            k += 1                                    # fin rays
        c = FIN[min(3, k)]
        if d > 5.2:
            c = RED[1] if v < 0 else RED[2]           # red-tipped lobes
        s.put(*p, c)
    for p, (u, dv) in fins.items():
        k = 1 if dv < 0.8 else 2
        if int(u * 1.5) % 2 == 0:
            k += 1
        s.put(*p, FIN[k])
    for (x, y), (u, v, vr) in body.items():
        k = k_of(vr, u, 11.5, is_edge(body, x, y))
        c = (RED if koi_red(u, vr) else WHITE)[k]
        if vr < -0.72 and -5.5 < u < 9.0:
            c = mix(c, SHEEN, 0.45 if koi_red(u, vr) else 0.7)   # the faint pale sheen along the back
        s.put(x, y, c)
    # scale rows: faint arcs on the flank
    for (x, y), (u, v, vr) in body.items():
        if -5 < u < 8 and -0.5 < vr < 0.75 and (x + 2 * y) % 5 == 0 and x % 2 == 0:
            s.put(x, y, darken(s.get(x, y), 0.9))
    # gill cover and mouth
    for (x, y), (u, v, vr) in body.items():
        if abs(u - (9.8 + vr * 0.8)) < 0.5 and -0.4 < vr < 0.85:
            s.put(x, y, WHITE[2] if not koi_red(u, vr) else RED[2])
    ex, ey = koi_eye()
    s.rect(ex, ey, ex + 1, ey + 1, EYE)
    s.put(ex, ey, WHITE[0])
    s.outline(KOI_OUT)
    return s


def grilled_spirit_koi():
    """The koi grilled: golden-brown, dark grill bars across it, the belly split showing white flesh."""
    s = Sprite(32)
    body, tail, fins = koi_parts()
    for p, (d, v) in tail.items():
        s.put(*p, GOLD[3] if d > 5.0 or v > 1.0 else GOLD[2])
    for p in fins:
        s.put(*p, GOLD[3])
    for (x, y), (u, v, vr) in body.items():
        s.put(x, y, GOLD[k_of(vr, u, 11.5, is_edge(body, x, y))])
    for (x, y), (u, v, vr) in body.items():
        for g in (-4.5, 1.0, 6.5):                    # three grill bars across the body
            if abs(u - g) < 0.5 and -0.9 < vr < 0.9:
                s.put(x, y, CHAR[0] if vr < 0 else CHAR[1])
        if -0.95 < vr < -0.72 and -5 < u < 9 and (x + y) % 3 == 0:
            s.put(x, y, C("fff0c0"))                  # crackled, glossy skin along the back
    for (x, y), (u, v, vr) in body.items():
        if 2.0 < u < 5.0 and 0.2 < vr < 0.75 - abs(u - 3.5) * 0.15:
            s.put(x, y, FLESH[0] if vr < 0.45 else FLESH[1])   # skin split open on the flank
        elif 1.6 < u < 5.4 and 0.75 <= vr < 0.95:
            s.put(x, y, FLESH[2])
    ex, ey = koi_eye()
    s.rect(ex, ey, ex + 1, ey + 1, FLESH[0])          # the eye cooked white
    s.put(ex + 1, ey + 1, FLESH[2])
    s.outline(GRILL_OUT)
    return s


# --- sweetfish ----------------------------------------------------------------
AYU_C = (15.5, 16.5)


def ayu_hw(u):
    """Slim sweetfish: long thin body, a pointed head."""
    if u > 7.5:
        return max(0.0, 3.2 - (u - 7.5) * 0.62)
    if u > -1.0:
        return 3.2
    return max(1.0, 3.2 + (u + 1.0) * 0.36)


def rukon_ayu():
    """A slim raw sweetfish: silver-olive back, pale belly, yellow spot behind the gill, forked tail."""
    s = Sprite(32)
    cx, cy = AYU_C
    body = body_px(cx, cy, -7.0, 12.6, ayu_hw)
    tail = tail_px(cx, cy, -6.6, 6.0, 1.1, 0.9, 2.8)
    dorsal = ring_px(cx, cy, -1.0, 3.6, ayu_hw, lambda u: ayu_hw(u) + 2.4 - (u + 1.0) * 0.45, -1)
    adipose = ring_px(cx, cy, -5.0, -4.0, ayu_hw, lambda u: ayu_hw(u) + 1.0, -1)
    anal = ring_px(cx, cy, -4.0, -1.8, ayu_hw, lambda u: ayu_hw(u) + 1.2, 1)
    for p, (d, v) in tail.items():
        k = 1 if v < -0.6 else 2
        if abs(round(v * 1.3)) % 2 == 1 and d > 1.5:
            k += 1                                    # fin rays
        s.put(*p, OLIVE[k])
    for fin in (dorsal, adipose):
        for p, (u, dv) in fin.items():
            if p not in body:
                s.put(*p, OLIVE[2] if int(u * 1.5) % 2 else OLIVE[3])
    for p in anal:
        if p not in body:
            s.put(*p, SILVER[2])
    for (x, y), (u, v, vr) in body.items():
        edge = is_edge(body, x, y)
        if vr < -0.2:
            c = OLIVE[0] if vr < -0.7 else OLIVE[1]
        elif vr < 0.15:
            c = SILVER[0]                             # the silver line along the flank
        elif vr < 0.6:
            c = SILVER[1]
        else:
            c = SILVER[2]
        if edge and vr > 0:
            c = SILVER[3]
        if u > 9.6:
            c = OLIVE[1] if vr < 0.0 else SILVER[2]   # the head
        s.put(x, y, c)
    for (x, y), (u, v, vr) in body.items():
        if abs(u - 6.6) < 0.9 and -0.55 < vr < 0.25:
            s.put(x, y, SPOT[1] if vr > -0.1 else SPOT[0])   # the yellow spot behind the gill
        if abs(u - (9.3 + vr * 0.6)) < 0.45 and -0.3 < vr < 0.9:
            s.put(x, y, SILVER[2])                    # gill cover
    s.put(23, 9, EYE)
    s.put(24, 9, EYE)
    s.put(23, 8, SILVER[0])
    s.outline(AYU_OUT)
    return s


# --- shioyaki -------------------------------------------------------------------
def salted_ayu():
    """Shioyaki: the sweetfish salt-grilled on a skewer, bent in the swimming S, salt-white tail and fins."""
    s = Sprite(32)
    tail_end, head_end = (6.0, 25.0), (24.5, 6.5)
    n = 160
    curve = []
    for i in range(n + 1):
        f = i / n
        bx = tail_end[0] + (head_end[0] - tail_end[0]) * f
        by = tail_end[1] + (head_end[1] - tail_end[1]) * f
        o = 3.2 * math.sin(f * 2 * math.pi)   # the swimming S, across the body
        curve.append((bx + o * 0.707, by + o * 0.707))

    def hw(f):
        if f > 0.86:
            return max(0.0, 2.4 - (f - 0.86) * 15)
        if f < 0.2:
            return 1.0 + (f / 0.2) * 1.4
        return 2.4

    # skewer under everything: in at the mouth, out below the tail
    for (x, y) in line_pts(2, 29, 29, 2):
        s.put(x, y, WOOD[1])
        s.put(x + 1, y, WOOD[2])
    body, tail, fins = {}, {}, {}
    for y in range(32):
        for x in range(32):
            f, d, along = nearest_on_curve(curve, x, y)
            if f <= 0.0 and along < 0:
                # tail fan past the end of the spine, forked
                dd = -along
                w = 1.2 + dd * 0.85
                if dd <= 5.0 and abs(d) <= w and not (dd > 2.6 and abs(d) < (dd - 2.6) * 1.2):
                    tail[(x, y)] = d
            elif abs(d) <= hw(f):
                body[(x, y)] = (f, d / max(0.4, hw(f)))
            elif 0.42 < f < 0.6 and d < 0 and abs(d) <= hw(f) + 1.8 - abs(f - 0.51) * 16:
                fins[(x, y)] = 0                      # dorsal
            elif 0.28 < f < 0.4 and d > 0 and abs(d) <= hw(f) + 1.6:
                fins[(x, y)] = 1                      # anal fin
            elif 0.7 < f < 0.76 and d > 0 and abs(d) <= hw(f) + 1.4:
                fins[(x, y)] = 1                      # pectoral fin
    for p, d in tail.items():
        s.put(*p, SALT[0] if d < 0 else SALT[1])
    for p, k in fins.items():
        s.put(*p, SALT[k])
    for (x, y), (f, vr) in body.items():
        s.put(x, y, BROWN[k_of(vr, edge=is_edge(body, x, y))])
    for (x, y), (f, vr) in body.items():
        if (abs(f - 0.45) < 0.012 or abs(f - 0.66) < 0.012) and -0.7 < vr < 0.8:
            s.put(x, y, SCORCH)                       # scorch from the coals
        if (x * 7 + y * 3) % 17 == 0 and -0.6 < vr < 0.4:
            s.put(x, y, SALT[0])                      # salt grains
    eye = min(body, key=lambda p: (body[p][0] - 0.84) ** 2 + (body[p][1] + 0.15) ** 2)
    s.rect(eye[0], eye[1], eye[0] + 1, eye[1] + 1, SALT[0])   # the eye cooked white
    s.put(eye[0] + 1, eye[1] + 1, SALT[2])
    s.outline(C("3a2210"))
    for (x, y) in line_pts(0, 31, 3, 28):             # the handle end sticks out past the outline
        s.put(x, y, WOOD[2])
        s.put(x + 1, y, WOOD[3])
    s.put(30, 1, WOOD[0])
    s.put(31, 0, WOOD[0])
    s.put(30, 2, WOOD[3])
    return s


# =========================================================================== buckets (32x32)
IRON = ramp("f6f6f8", "dadce2", "b4b7c0", "8e919c", "666974")
BUCKET_OUT = C("24252c")
WATER = ramp("9ccaff", "5a92ee", "3c6ad0", "244698")

RIM = (15.5, 11.0, 13.0, 5.0)          # cx, cy, rx, ry of the rim's outer edge
WATER_E = (15.5, 11.6, 10.6, 3.4)


def bucket():
    """A tin pail seen a little from above: rolled rim, open water, tapered sides with two hoops, a foot band.
    -> (sprite, water pixels)."""
    s = Sprite(32)
    cx, cy, rx, ry = RIM
    body = set()
    for y in range(int(cy), 30):
        t = (y - cy) / (29 - cy)
        hw = rx - t * 3.2
        for x in range(32):
            if abs(x + 0.5 - (cx + 0.5)) <= hw:
                body.add((x, y))
    bot = ellipse_set(cx, 28.4, rx - 3.2, 1.6)
    body |= {p for p in bot if p[1] >= 28}
    for (x, y) in body:
        f = (x - (cx - rx)) / (2 * rx)
        k = 0 if f < 0.14 else 1 if f < 0.42 else 2 if f < 0.72 else 3 if f < 0.9 else 4
        s.put(x, y, IRON[k])
    for hy in (17, 24):                               # two pressed hoops: lit ridge, shadow below
        for x in range(32):
            if (x, hy) in body:
                k = s.get(x, hy)
                s.put(x, hy, mix(k, IRON[0], 0.6))
            if (x, hy + 1) in body:
                s.put(x, hy + 1, darken(s.get(x, hy + 1), 0.82))
    rim = ellipse_set(cx, cy, rx, ry)
    inner = ellipse_set(cx, cy + 0.3, rx - 1.6, ry - 1.2)
    for (x, y) in rim:
        lit = (x - cx) / rx * 0.7 + (y - cy) / ry * 0.5
        s.put(x, y, IRON[0] if lit < -0.35 else IRON[1] if lit < 0.25 else IRON[2])
    for (x, y) in inner:
        s.put(x, y, IRON[3])                          # inside wall
    wcx, wcy, wrx, wry = WATER_E
    water = ellipse_set(wcx, wcy, wrx, wry)
    for (x, y) in water:
        s.put(x, y, WATER[1])
    for (x, y) in water:
        if (x, y - 1) not in water or (x, y - 2) not in water:
            s.put(x, y, WATER[3])                     # the far rim's shadow on the water
    for p in ((2, 13), (29, 13)):                     # handle lugs
        s.put(*p, IRON[3])
    # wire handle lying back over the far rim
    for (x, y) in bezier((3, 11), (15.5, -3.0), (28, 11), 80):
        x, y = round(x), round(y)
        if not s.has(x, y) or y < 7:
            if (x, y) not in rim or y < 7:
                s.put(x, y, IRON[3])
    s.outline(BUCKET_OUT)
    return s, water


def stamp_on(s, rows, pal, ox, oy):
    m = Sprite(32)
    m.stamp(rows, pal, ox, oy)
    for p, c in m.px.items():
        s.put(*p, c)
    return set(m.px)


def sticking_out(s, before):
    return [p for p in s.px if p not in before]


def spirit_koi_bucket():
    """A pail of water with the red-and-white back of a koi showing, its tail flicked up over the rim."""
    s, water = bucket()
    before = dict(s.px)
    # the koi from above, head to the right: white body, red saddle and cap, a fan tail out over the rim
    rows = [
        "..ff.ff.................",
        "..ffffff................",
        "...fff..................",
        "....ff..................",
        "....tWWWRRRRWWWWRRR.....",
        "...tWWWRRRRRRWWWRRRRw...",
        "...tWWWRRRRRWWWWRRRRek..",
        "....wwwwrrrwwwwwrrrw....",
        "......ff.......ff.......",
    ]
    pal = {"W": WHITE[0], "w": WHITE[2], "R": RED[1], "r": RED[2], "e": EYE, "k": KOI_OUT,
           "t": FIN[2], "f": FIN[1]}
    stamp_on(s, rows, pal, 4, 5)
    for p in ((7, 5), (11, 5), (8, 6), (9, 6)):
        s.put(*p, RED[1])                             # red tips on the tail fan
    for p in ((12, 10), (13, 10), (19, 10)):
        s.put(*p, mix(WHITE[0], SHEEN, 0.7))          # sheen on the back
    for p in ((5, 13), (25, 12), (26, 13)):
        s.put(*p, WATER[0])                           # ripples
    s.outline(BUCKET_OUT, only=sticking_out(s, before))
    return s


def rukon_ayu_bucket():
    """A pail of water with three slim silver-olive sweetfish, one leaping over the rim."""
    s, water = bucket()
    before = dict(s.px)
    fish_r = ["t.OOOOOOOk", ".tSSSSySSS", "t..........."]      # swimming right
    fish_l = ["kOOOOOOO.t", "SSSySSSSt.", "..........t"]
    pal = {"O": OLIVE[1], "S": SILVER[0], "y": SPOT[1], "k": EYE, "t": OLIVE[3]}
    stamp_on(s, fish_r, pal, 6, 10)
    stamp_on(s, fish_l, pal, 14, 13)
    # the leaper, arcing out of the water over the near-right rim
    leap = [
        "..OOOO.....",
        ".OOOOOOk...",
        "tSSSySSSS..",
        ".t..SSS....",
        "t..........",
    ]
    stamp_on(s, leap, pal, 18, 2)
    for p in ((9, 12), (24, 14), (5, 13)):
        s.put(*p, WATER[0])
    s.outline(BUCKET_OUT, only=sticking_out(s, before))
    return s


# =========================================================================== spawn eggs
# Same egg as eggs.py / batch5.py: body colour, speckles, a small motif ringed for contrast.
MOTIFS = {
    # a Hell Butterfly from above: black wings edged crimson-purple, swallowtails at the bottom
    "butterfly": ["r......r", "rkr..rkr", "rkkrrkkr", ".rkBBkr.", "..rBBr..", ".rkBBkr.", ".rk..kr.", ".r....r."],
    # a kohaku koi swimming right: red saddle and cap, white belly, flowing tail at the left
    "koi": ["...RR...", "w.RRRRR.", ".wRWWRRk", "w.WWWWW.", "...ww..."],
    # a slim sweetfish swimming right: olive back, silver belly, yellow gill spot, forked tail
    "ayu": ["........", "t..GGGG.", ".tGGGGyk", "t.WWWWW.", "........"],
}

# id: (body, spot, motif, accent, extra spots)
EGGS = {
    "hell_butterfly": ("18161c", "a8285e", "butterfly", "c02a52",
                       ((4, 10), (11, 11), (7, 13), (11, 6), (4, 6))),
    "spirit_koi": ("eeebe4", "d83a26", "koi", "d83a26",
                   ((4, 10), (11, 11), (7, 13), (4, 6), (11, 5))),
    "rukon_ayu": ("8e9a6a", "f2d23a", "ayu", "f2d23a",
                  ((4, 10), (11, 11), (7, 13), (4, 6), (11, 5))),
}


def _in_egg(x, y):
    return 1 <= y <= 14 and abs(x + 0.5 - 8) <= eggs.EGG_HW[y - 1] - 0.5


def wild_egg(body, spot, motif, accent, extra):
    s = eggs.egg(body, spot, "none", "ffffff")
    base = C(body)
    for p in extra:
        if _in_egg(*p):
            s.put(*p, C(spot))
    pal = {"W": C("f6f4ee"), "w": C("c4bfb4"), "k": C("121014"), "r": C(accent), "R": C(accent),
           "G": C("606c40"), "y": C("f2d23a"), "t": C("434c2e"), "B": C("4a4452")}
    if motif == "butterfly":
        pal["k"] = C("040406")
    if motif == "koi":
        pal["w"] = C("b8b0a4")
    rows = MOTIFS[motif]
    oy = 3 if len(rows) >= 7 else 4
    ox = 4 + (8 - len(rows[0])) // 2
    m = Sprite(16)
    m.stamp(rows, pal, ox, oy)
    mp = {p: c for p, c in m.px.items() if _in_egg(*p)}
    lum = sum(base[:3]) / 3
    ring = darken(base, 0.55) if lum > 60 else None      # the black egg needs no ring: the crimson edge reads
    for (x, y) in (mp if ring else ()):
        if lum > 110 and sum(mp[(x, y)][:3]) / 3 < 200:
            continue                                       # on a pale egg only the pale parts need a ring
        for dx, dy in N4:
            q = (x + dx, y + dy)
            if q not in mp and _in_egg(*q):
                s.put(*q, ring)
    for p, c in mp.items():
        s.put(*p, c)
    return s


ITEMS = {
    "spirit_koi": spirit_koi,
    "grilled_spirit_koi": grilled_spirit_koi,
    "rukon_ayu": rukon_ayu,
    "salted_ayu": salted_ayu,
    "spirit_koi_bucket": spirit_koi_bucket,
    "rukon_ayu_bucket": rukon_ayu_bucket,
}


def names():
    return list(ITEMS) + [e + "_spawn_egg" for e in EGGS]


def main():
    for name, fn in ITEMS.items():
        fn().save(os.path.join(ITEM_DIR, name + ".png"))
    for mob, args in EGGS.items():
        wild_egg(*args).save(os.path.join(ITEM_DIR, mob + "_spawn_egg.png"))
    contact_sheet([os.path.join(ITEM_DIR, n + ".png") for n in names()],
                  os.path.join(PREVIEW_DIR, "wildlife.png"), scale=8, cols=9)


if __name__ == "__main__":
    main()
