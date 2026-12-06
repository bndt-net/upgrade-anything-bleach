"""Non-weapon item textures (32x32): mask, Shihakusho, drops, materials."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pixlib import *  # noqa: E402,F401,F403

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import garments  # noqa: E402  (hakama and waraji icons match the worn layers)
import refresh as R  # noqa: E402  (texture refresh helpers, see STYLE.md)

BONE = ramp("ffffff", "efece4", "d2cdc2", "a9a397")      # hi, mid, shadow, deep
BLK = ramp("4a4a56", "2c2c34", "1c1c22", "101014")


def mirror_x(pts, w=32):
    return {(w - 1 - x, y) for x, y in pts}


def shade_level(x, y, cx, cy, rx, ry):
    """0 = highlight .. 3 = deep shadow, for a dome lit from the top-left."""
    dx, dy = (x - cx) / rx, (y - cy) / ry
    d = -0.62 * dx - 0.55 * dy + 0.35 * max(0.0, 1 - dx * dx - dy * dy) ** 0.5
    if d > 0.42:
        return 0
    if d > -0.12:
        return 1
    if d > -0.52:
        return 2
    return 3


def part(s, pts, ramp_, lo, hi, light=(1.0, 1.0), curve=0.3, rim=True, edge=True):
    """One sprite part in the refresh style: soft steps across it from the top-left (ramp_[hi] .. ramp_[lo]),
    then a single lit edge and a single shaded edge. Returns the pixel set."""
    pts = set(pts)
    R.soft_shade(s, pts, ramp_, lo, hi, light=light, curve=curve)
    if rim:
        R.rim_light(s, pts, ramp_)
    if edge:
        R.shade_edge(s, pts, ramp_)
    return pts


def ball(s, pts, ramp_, cx, cy, r, lo, hi, lx=-0.55, ly=-0.6):
    """A round part lit from the top-left, the light quantised into even bands of ramp_[lo..hi]."""
    n = hi - lo + 1
    lz = (1 - lx * lx - ly * ly) ** 0.5
    for (x, y) in pts:
        dx, dy = (x + 0.5 - cx) / r, (y + 0.5 - cy) / r
        dz = max(0.0, 1 - dx * dx - dy * dy) ** 0.5
        d = dx * lx + dy * ly + dz * lz
        f = max(0.0, min(0.999, (d + 0.25) / 1.25))
        s.put(x, y, ramp_[lo + int(f * n)])
    return set(pts)


def sparkle(s, x, y, c, arm=None):
    """A small opaque sparkle: a centre pixel and four arms."""
    s.put(x, y, c)
    for dx, dy in N4:
        s.put(x + dx, y + dy, arm or c)


# ---------------------------------------------------------------------------
MASK_HW = {1: 5, 2: 8, 3: 10, 4: 11, 5: 12, 6: 12, 7: 12, 8: 12, 9: 12, 10: 12, 11: 12, 12: 13, 13: 13, 14: 13,
           15: 12, 16: 11, 17: 10, 18: 10, 19: 10, 20: 10, 21: 10, 22: 10, 23: 10, 24: 9, 25: 9, 26: 8, 27: 6, 28: 4}
# half-width of Ichigo's Hollow mask per row (centre 15.5): cranium, cheekbones at rows 12..14, then the jaw


def hollow_mask():
    """Refresh (soft style) of Ichigo's first Hollow mask: a skull. A broad cranium, cheekbones standing
    out at eye level with a hollow under each, a narrower jaw; slanted black sockets under a brow ridge
    with yellow irises; nose slits; the grin (lip line, upper teeth, the bite, lower teeth, corners turned
    up); two red stripes down its left side (the viewer's right), tapering at both ends. The bone is lit
    as a dome over five close shades; one outline colour per part."""
    s = Sprite(32)
    bone = R.soft_ramp("e8e4da", 6, spread=0.30, hue=0.02, sat=0.04, at=3)     # 0 deep .. 5 white
    red = R.soft_ramp("c42222", 5, spread=0.36, hue=0.02, sat=0.05, at=2)
    void, yel, yel2 = C("0b0a0e"), C("f6d82a"), C("c08e12")
    gap = R.ink(bone[0], keep=0.55)
    shape = {(x, y) for y, hw in MASK_HW.items() for x in range(16 - hw, 16 + hw)}
    level = {}
    for (x, y) in shape:
        dx, dy = (x - 15.5) / 12.5, (y - 13.0) / 15.0
        d = -0.55 * dx - 0.6 * dy + 0.4 * max(0.0, 1 - dx * dx - dy * dy) ** 0.5
        level[(x, y)] = d
    vals = sorted(level.values())
    def k_of(v):                                            # dome light quantised onto five shades
        q = sum(v > vals[int(len(vals) * f)] for f in (0.12, 0.32, 0.6, 0.86))
        return 1 + q                                       # 1..5
    K = {p: k_of(v) for p, v in level.items()}
    for (x, y) in shape:
        k = K[(x, y)]
        side = abs(x - 15.5)
        if 15 <= y <= 19 and side >= 8.5:                  # cheek hollow under the cheekbone
            k = max(0, k - 1 - (1 if side >= 9.5 else 0))
        if y in (12, 13) and side >= 10.5:                 # cheekbone ridge catches the light
            k = min(5, k + 1)
        if (x - 1, y) not in shape or (x, y - 1) not in shape:
            k = min(5, k + 1)                              # one lit edge, top-left
        elif (x + 1, y) not in shape or (x, y + 1) not in shape:
            k = max(0, k - 1)
        K[(x, y)] = k
        s.put(x, y, bone[k])
    def both(x, y, c):
        s.put(x, y, c)
        s.put(31 - x, y, c)
    for x in range(6, 14):                                   # brow ridge: a shaded line over each socket
        both(x, 10 + (1 if x >= 11 else 0), bone[max(0, K[(x, 10)] - 2)])
    eye = {(x, 11) for x in range(6, 10)} | {(x, 12) for x in range(6, 13)} | {(x, 13) for x in range(8, 14)} | {(12, 14), (13, 14)}
    for (x, y) in eye:
        both(x, y, void)
    for (x, y) in eye:                                       # lower rim of the socket lit
        if (x, y + 1) not in eye:
            s.put(x, y + 1, bone[min(5, K[(x, y + 1)] + 1)])
    for (x, y, c) in ((9, 12, yel), (10, 12, yel), (10, 13, yel2)):
        both(x, y, c)
    for y in (17, 18):                                       # nose slits
        both(14, y, bone[0])
    # the grin: lip line, upper teeth, bite line, lower teeth, lip line; corners turned up
    for x in range(7, 25):
        s.put(x, 20, gap)
        s.put(x, 23, gap)
    for x in range(8, 24):
        s.put(x, 26, gap) if 9 <= x <= 22 else None
    s.put(6, 19, gap); s.put(25, 19, gap); s.put(7, 19, gap); s.put(24, 19, gap)
    for x in range(8, 24):
        tooth = (x - 8) % 3 != 2
        for y in (21, 22):
            s.put(x, y, (bone[5] if y == 21 else bone[4]) if tooth else gap)
        for y in (24, 25):
            if 9 <= x <= 22:
                s.put(x, y, (bone[4] if y == 24 else bone[3]) if (x - 9) % 3 != 2 else gap)
    # two red stripes down the mask's left side (the viewer's right), tapering at both ends
    for (x0, y0, y1) in ((19, 2, 27), (23, 3, 25)):
        for y in range(y0, y1 + 1):
            bend = 0 if y < 17 else (y - 17) // 4
            for i in (0, 1):
                x = x0 - bend + i
                c = s.get(x, y)
                if (x, y) not in shape or c in (void, gap, yel, yel2):
                    continue
                if y in (y0, y1) and i == 1:
                    continue
                kk = K.get((x, y), 3)
                if 21 <= y <= 25:
                    continue                                  # teeth stay bone
                s.put(x, y, red[max(1, min(4, kk - i))])
    R.finish_item(s, bone, red)
    return s


# ---------------------------------------------------------------------------
def kosode():
    """Refresh (soft style): the Shinigami kosode. Wide sleeves that hang lower than before with rounded
    outer corners, a sloping shoulder line, a dark inner opening and one long diagonal fold each (lit
    ridge over a shaded valley); the body lit on its left flank and turning away on its right; black
    lapels with a lit edge over the white shitagi collar converging at the sash; the white sash with a
    small knot and hanging ends; two pleats below. Black is hue-shifted (violet shadows, a cool grey
    sheen) so every fold reads; outline in the cloth's own ink."""
    s = Sprite(32)
    blk = R.soft_ramp("2e2c38", 6, spread=0.5, at=2)                 # 0 deep .. 5 sheen
    wht = R.soft_ramp("dfe2e8", 4, spread=0.22, at=1)                # 0 shade .. 3 white
    P = {"K": blk[0], "k": blk[1], "m": blk[2], "M": blk[3], "h": blk[4], "H": blk[5],
         "W": wht[3], "w": wht[2], "g": wht[1]}

    def lx(y):
        return 12 + (y - 3) * 0.3

    def rx(y):
        return 19 - (y - 3) * 0.3

    grid = {}
    for y in range(2, 30):
        for x in range(1, 31):
            left = 1 <= x <= 8
            right = 23 <= x <= 30
            if left or right:                                 # sleeves
                d = (8 - x) if left else (x - 23)             # 0 at the body .. 7 at the cuff
                top = 5 + d // 3                              # shoulder line slopes down to the cuff
                bot = 24 if d < 7 else 23                     # rounded outer corner
                if not (top <= y <= bot) or (d == 7 and y == top):
                    continue
                c = ("M" if y < 13 else "m" if y < 19 else "k") if left else ("m" if y < 13 else "k")
                if y == top:
                    c = "h" if left else "M"
                elif y >= bot - 1:
                    c = "k" if left else "K"
                elif d == 7:
                    c = "h" if left else "m"                  # the cuff edge
                if d == 0 and y >= 17:
                    c = "K"                                   # inner opening of the sleeve
                grid[(x, y)] = c
            elif 9 <= x <= 22 and 4 <= y <= 29:               # body
                c = "h" if x <= 10 else "M" if x <= 13 else "m" if x <= 18 else "k"
                if y == 29:
                    c = "K"
                grid[(x, y)] = c
            elif 2 <= y <= 3 and 12 <= x <= 19:
                grid[(x, y)] = "m" if y == 2 else "K"         # back of the collar
    for (x0, sgn, lit) in ((3, 1, True), (28, -1, False)):    # one long fold per sleeve
        for i, y in enumerate(range(9, 22)):
            xx = x0 + sgn * (i // 4)
            grid[(xx, y)] = "H" if lit else "m"
            grid[(xx + 1, y)] = "k" if lit else "K"
    for y in range(3, 18):                                    # V neck
        a, b = lx(y), rx(y)
        for x in range(9, 23):
            if int(a) == x:
                grid[(x, y)] = "W"                            # shitagi collar, left
            elif int(b + 0.5) == x and y <= 12:
                grid[(x, y)] = "w" if y > 8 else "W"          # shitagi collar, right (overlapped)
            elif int(a) - 1 == x:
                grid[(x, y)] = "H"                            # black lapel, lit edge
            elif int(a) - 2 == x:
                grid[(x, y)] = "h"
            elif int(b + 0.5) + 1 == x and y <= 12:
                grid[(x, y)] = "k"
            elif int(a) < x < int(b + 0.5) and y <= 12:
                grid[(x, y)] = "K"                            # the open V in shadow
    for x in range(9, 23):                                    # white sash
        grid[(x, 18)] = "W"
        grid[(x, 19)] = "w" if x < 20 else "g"
        grid[(x, 20)] = "g"
    for (x, y, c) in ((11, 21, "w"), (12, 21, "w"), (11, 22, "w"), (12, 23, "g"), (13, 22, "g")):
        grid[(x, y)] = c                                      # knot ends hanging from the sash
    for y in range(21, 29):                                   # pleats
        grid[(16, y)] = "h"
        grid[(17, y)] = "K"
        grid[(20, y)] = "K"
    for p, c in grid.items():
        s.put(*p, P[c])
    R.finish_item(s, blk, wht)
    return s


# ---------------------------------------------------------------------------
def hell_butterfly():
    s = Sprite(32)
    fore = poly_set([(15, 11), (9, 5), (3, 3), (1, 6), (3, 11), (7, 15), (14, 16)])
    hind = poly_set([(15, 16), (8, 16), (4, 19), (4, 23), (7, 25), (6, 30), (9, 27), (12, 24), (15, 20)])
    wings = fore | hind
    wings = {p for p in wings if p[0] <= 14}
    purple = ramp("e070e0", "a43cb4", "6a2280")
    for (x, y) in wings:
        c = C("17141c")
        # vein / edge shading
        if (x - 1, y) not in wings or (x, y - 1) not in wings:
            c = C("2e2838")
        if (x, y) in fore and (x + y) % 5 == 0 and x < 12:
            c = C("0c0a10")
        s.put(x, y, c)
        s.put(31 - x, y, c)
    # magenta markings: band along forewing tip, spots on hind wing
    marks = [(3, 5, 0), (4, 5, 1), (2, 7, 1), (3, 8, 2), (5, 4, 1), (6, 5, 2), (4, 9, 2),
             (6, 18, 0), (5, 20, 1), (6, 21, 2), (7, 19, 1), (6, 23, 1), (7, 24, 2), (6, 27, 2),
             (9, 12, 2), (10, 9, 2)]
    for x, y, k in marks:
        s.put(x, y, purple[k])
        s.put(31 - x, y, purple[k])
    # body
    for y in range(9, 25):
        w = 1 if y < 12 or y > 21 else 1
        s.put(15, y, C("3a3444"))
        s.put(16, y, C("17141c"))
    s.put(15, 8, C("3a3444"))
    s.put(16, 8, C("17141c"))
    # antennae
    s.line(15, 7, 12, 2, C("17141c"))
    s.line(16, 7, 19, 2, C("17141c"))
    s.put(11, 1, C("6a2280"))
    s.put(20, 1, C("6a2280"))
    s.outline(C("060508"))
    return s


def garganta_shard():
    """Refresh (soft style), adapted from the original design: a slim splinter of torn space with a dark
    jagged edge and one straight bright slit of cyan light down its middle. The body is dark violet-black
    glass in close soft shades that warm toward the slit (depth from the edge quantised onto the ramp, no
    speckle), lit along its top-left edge; the slit is a white-cyan core with two teal steps either side,
    fading out toward both tips. Outline in the glass's own darkest shade."""
    s = Sprite(32)
    obs = R.soft_ramp("2c2040", 6, spread=0.55, hue=0.03, at=2)                 # 0 deep .. 5 violet
    rift = R.soft_ramp("3cb4c4", 5, spread=0.5, hue=0.02, at=2)                 # 0 deep teal .. 4 white-cyan
    pts = [(14, 1), (17, 5), (16, 7), (20, 9), (19, 12), (23, 14), (21, 17), (24, 20),
           (20, 22), (21, 26), (17, 25), (15, 30), (13, 26), (9, 27), (11, 22), (7, 20),
           (10, 17), (8, 13), (12, 11), (10, 7), (13, 6)]
    shape = poly_set(pts)

    def depth(p):
        x, y = p
        for d in range(1, 8):
            for dx, dy in N8:
                if (x + dx * d, y + dy * d) not in shape:
                    return d
        return 8

    def slit_x(y):
        return 15.5 + (y - 15) * 0.05
    for p in shape:                                         # dark edge, violet, then the teal glow inside
        d = depth(p)
        x, y = p
        c = (obs[0], obs[2], obs[4], rift[1], rift[2], rift[2], rift[2], rift[2])[min(d, 8) - 1]
        s.put(x, y, c)
    R.rim_light(s, {p for p in shape if depth(p) == 1}, obs)
    for y in range(4, 28):
        xc = int(slit_x(y))
        mid = 9 <= y <= 21
        for dx in (-1, 1):
            if depth((xc + dx, y)) >= 3:
                s.put(xc + dx, y, rift[3])
        s.put(xc, y, rift[4] if mid else rift[3] if 6 <= y <= 24 else rift[2])
    R.finish_item(s, obs, rift)
    return s


def hollow_fragment():
    """Refresh (soft style): a broken-off piece of a Hollow mask, cut from the same skull as hollow_mask (the
    pilot): the left half of the face with its cranium, brow ridge and black eye socket, the cheekbone
    standing out over the cheek hollow, and the grin (lip lines, upper and lower teeth, the bite). The right
    side is a jagged break with a shaded fracture face; a crack runs up from it. One outline colour."""
    m = hollow_mask()
    bone = R.soft_ramp("e8e4da", 6, spread=0.30, hue=0.02, sat=0.04, at=3)
    zig = (0, 2, 1, 3, 1, 2, 0, 1)

    def cut(y):
        return 17 + zig[y % 8] - (1 if 9 <= y <= 14 else 0)
    keep = {p: c for p, c in m.px.items() if p[0] <= cut(p[1]) and c[3] > 0}
    inner = {p for p in keep if any(q in keep for q in ((p[0] + 1, p[1]), (p[0], p[1] + 1), (p[0] - 1, p[1]), (p[0], p[1] - 1)))}
    s = Sprite(32)
    dx = 4
    red = R.soft_ramp("c42222", 5, spread=0.36, hue=0.02, sat=0.05, at=2)
    ink_bone = R.ink(bone[0])
    for (x, y), c in keep.items():
        if c[:3] == ink_bone[:3] or (x, y) in ((6, 19), (7, 19)):
            continue                                         # drop the old outline; it is redrawn below
        if c in red:
            c = bone[2]                                      # the red stripes stayed on the other half
        s.put(x + dx, y, c)
    for (x, y) in list(s.px):                                # fracture face along the break
        if (x + 1, y) not in s.px and x - dx >= 12:
            c = s.get(x, y)
            if c in bone:
                s.put(x, y, bone[1])
    for (x, y) in line_pts(21, 6, 18, 9) + line_pts(18, 9, 19, 11):
        if s.get(x, y) in bone:
            s.put(x, y, bone[0])
            if s.get(x, y + 1) in bone:
                s.put(x, y + 1, bone[5])
    R.finish_item(s, bone)
    return s


def menos_shard():
    """Refresh (soft style): the long pointed nose of a Menos Grande torn off with a scrap of its black
    cloak. The nose is a white cone lit along its upper-left flank in close shades with two growth rings
    near the base and a sharp tip; the white spike collar sits where it meets the cloak; the cloak scrap
    has two folds (lit ridge over a shaded valley) and a ragged hem."""
    s = Sprite(32)
    bone = R.soft_ramp("e6e2d6", 6, spread=0.34, hue=0.02, sat=0.04, at=3)
    blk = R.soft_ramp("2e2c38", 6, spread=0.5, at=2)
    cloak = poly_set([(1, 19), (6, 16), (12, 18), (15, 24), (12, 30), (9, 28), (6, 31), (4, 27), (1, 29), (2, 24)])
    R.soft_shade(s, cloak, blk, 1, 3)
    for (x0, y0, x1, y1) in ((4, 19, 3, 27), (9, 19, 10, 27)):
        for (x, y) in line_pts(x0, y0, x1, y1):
            if (x, y) in cloak:
                s.put(x, y, blk[4])
                if (x + 1, y) in cloak:
                    s.put(x + 1, y, blk[0])
    R.rim_light(s, cloak, blk)
    nose = {}
    for y in range(32):
        for x in range(32):
            u, v = uv(x, y)
            if 20 <= u <= 60:
                f = (u - 20) / 40.0
                half = 4.8 * (1 - f) + 0.45
                vv = v + 0.5 * f
                if abs(vv) <= half:
                    nose[(x, y)] = (u, vv / half)
    for (x, y), (u, rel) in nose.items():
        k = 5 if rel < -0.6 else 4 if rel < -0.1 else 3 if rel < 0.35 else 2 if rel < 0.75 else 1
        if u in (25, 26) or u in (31, 32):
            k = max(0, k - 2) if u in (25, 31) else min(5, k + 1)   # growth rings: a dark groove, a lit lip
        s.put(x, y, bone[k])
    for (x, y, k) in ((8, 16, 4), (7, 15, 5), (12, 15, 4), (12, 14, 5), (14, 20, 3), (15, 20, 2), (13, 22, 2)):
        s.put(x, y, bone[k])                                 # spike collar
    R.finish_item(s, bone, blk)
    return s


def adjuchas_fang():
    """Refresh (soft style): a great curved Adjuchas fang with its root. Ivory with a cool blue sheen,
    shaded across its width (lit along the outer upper-left curve, turning away on the inner curve) in
    close steps; armour-plate seams across it (a dark groove with a lit lip); a broken root at the base,
    darker and warmer, with a crack."""
    s = Sprite(32)
    ivory = R.soft_ramp("cbd6e2", 6, spread=0.42, hue=0.02, sat=0.04, at=3)
    root = R.soft_ramp("a8967e", 5, spread=0.36, at=2)
    curve = bezier((8, 27), (9, 9), (27, 3))
    shape = {}
    for y in range(32):
        for x in range(32):
            t, dist, along = nearest_on_curve(curve, x + 0.5, y + 0.5)
            r = 4.6 * (1 - t) ** 0.85 + 0.35
            if abs(dist) <= r and not (t == 0 and along < -1.6) and not (t >= 1 and along > 0.3):
                shape[(x, y)] = (t, dist / r)
    for (x, y), (t, rel) in shape.items():
        if t < 0.1:
            k = 4 if rel < -0.45 else 3 if rel < 0.1 else 2 if rel < 0.6 else 1
            s.put(x, y, root[k])
            continue
        k = 5 if rel < -0.55 else 4 if rel < -0.05 else 3 if rel < 0.4 else 2 if rel < 0.75 else 1
        s.put(x, y, ivory[k])
    for (x, y), (t, rel) in shape.items():
        for t0 in (0.1, 0.32, 0.52, 0.7):
            if t0 <= t < t0 + 0.022:
                s.put(x, y, ivory[1] if t0 > 0.1 else root[0])
            elif t0 + 0.022 <= t < t0 + 0.045 and t0 > 0.1:
                s.put(x, y, ivory[min(5, ivory.index(s.get(x, y)) + 1)] if s.get(x, y) in ivory else s.get(x, y))
    for (x, y) in ((6, 28), (7, 27), (7, 26)):
        if (x, y) in shape:
            s.put(x, y, root[0])
    R.finish_item(s, ivory, root)
    return s


def vasto_core():
    """Refresh (soft style): the heart-core of a Vasto Lorde. A dark crimson sphere lit from the top-left in
    soft bands, a crisp spiral of bright red energy turning in it, a hot core; a bone ring circles it like a
    planet's ring, its back half behind the sphere, its front half lit along the top edge."""
    s = Sprite(32)
    red = R.soft_ramp("7a1424", 6, spread=0.5, hue=0.02, at=2)                   # 0 near-black .. 5 bright
    hot = R.soft_ramp("ff6a50", 3, spread=0.35)
    bone = R.soft_ramp("dcd6c8", 5, spread=0.32, hue=0.02, sat=0.04, at=2)
    cx, cy, r = 15.5, 15.5, 9.5
    ring = []
    for (x, y) in ellipse_set(cx, cy, 14.6, 4.4):
        if ((x + 0.5 - cx) / 12.0) ** 2 + ((y + 0.5 - cy) / 2.6) ** 2 > 1.0:
            ring.append((x, y))
    for (x, y) in ring:                                    # back half of the ring
        if y < cy:
            s.put(x, y, bone[1] if y < cy - 2 else bone[2])
    sph = ellipse_set(cx, cy, r, r)
    ball(s, sph, red, cx, cy, r, 0, 2)
    for (x, y) in sph:
        dx, dy = x + 0.5 - cx, y + 0.5 - cy
        rr = math.hypot(dx, dy) / r
        a = math.atan2(dy, dx)
        sw = math.sin(a * 2 + rr * 7.0)
        if sw > 0.45 and 0.22 < rr < 0.93:
            s.put(x, y, red[5] if sw > 0.8 and rr < 0.7 else red[4] if rr < 0.8 else red[3])
    for (x, y) in ((15, 14), (16, 14), (14, 15), (15, 15), (16, 15), (17, 15), (15, 16), (16, 16)):
        s.put(x, y, hot[2] if x + y < 31 else hot[1])
    R.rim_light(s, sph, red)
    for (x, y) in ring:                                    # front half: lit top edge, shaded underside
        if y >= cy:
            k = 4 if (x, y - 1) not in ring else 3 if (x, y + 1) in ring else 1
            if x < 6:
                k = min(4, k + 1) if k < 4 else k
            s.put(x, y, bone[k])
    R.finish_item(s, red, bone, hot)
    return s


def reishi_crystal():
    """Refresh redesign: condensed Reishi as a cluster of hexagonal prisms instead of one soft shard.
    A tall main prism leaning slightly right, two short ones at its foot; each shows three faces (lit
    left, face, shaded right) and a pointed termination whose faces are a step lighter because they
    look up at the light. A bright core line of spirit energy runs up the main prism; three opaque
    motes drift off its tip. Outline in the crystal's own deep blue."""
    s = Sprite(32)
    ice = R.soft_ramp("74c4ee", 6, spread=0.5, hue=0.02, at=2)                 # 0 deep .. 5 white

    def prism(cx, w, yt, ys, yb, lean):
        """Tip at yt, shoulders at ys, flat foot at yb; lean = px of sideways shift per 8 rows."""
        for y in range(yt, yb + 1):
            hw = w / 2.0 if y >= ys else (w / 2.0) * (y - yt + 1) / float(ys - yt + 1)
            c0 = cx + (yb - y) * lean / 8.0
            x0, x1 = int(round(c0 - hw)), int(round(c0 + hw))
            for x in range(x0, x1 + 1):
                r = (x - x0 + 0.5) / max(1.0, x1 - x0 + 1)
                face = 0 if r < 0.34 else 1 if r < 0.67 else 2
                if y < ys:
                    k = (5, 4, 2)[face]                       # termination faces look up at the light
                else:
                    k = (4, 3, 1)[face]
                    f = (y - ys) / float(max(1, yb - ys))     # each face darkens softly toward the foot
                    k -= 1 if f > 0.66 and face < 2 else 0
                    k += 1 if f < 0.2 and face > 0 else 0
                if y == yb:
                    k = max(0, k - 2)                         # the foot sits in its own shadow
                s.put(x, y, ice[k])

    prism(7.5, 5, 15, 19, 27, -1.2)                            # short prism leaning left
    prism(23.5, 4, 19, 22, 27, 1.0)                            # short prism leaning right
    prism(15.5, 8, 2, 9, 28, 1.6)                              # the main prism, drawn last, in front
    for y in range(10, 25):                                    # core line of spirit energy
        x = int(round(15.0 + (28 - y) * 1.6 / 8.0))
        s.put(x, y, ice[5] if 12 <= y <= 21 else ice[4])
    R.finish_item(s, ice)
    for (x, y, k) in ((21, 1, 5), (24, 3, 4), (18, 0, 3)):    # motes leaving the tip
        s.put(x, y, ice[k])
    return s


def spirit_thread():
    """Refresh (soft style): a wooden spool wound with red spirit thread. Two lathe-turned flanges (lit top
    rim, shaded underside), the thread between them in close horizontal windings shaded across the
    spool like a cylinder, a bright strand of spirit light caught on it; the loose end runs down and
    curls off to the right."""
    s = Sprite(32)
    red = R.soft_ramp("d0302e", 6, spread=0.45, hue=0.02, at=2)
    wood = R.soft_ramp("b07a46", 5, spread=0.36, at=2)
    bands = R.cylinder_bands(13, light=0.3)
    body = {(x, y) for x in range(10, 23) for y in range(8, 25)}
    for (x, y) in body:
        k = 3 + bands[x - 10] + (0 if y % 2 else -1)
        s.put(x, y, red[max(0, min(5, k))])
    for y in range(9, 24, 2):
        s.put(13, y, red[5])
    for (cy, top) in ((6.0, True), (26.0, False)):
        fl = ellipse_set(15.5, cy, 8.4, 2.6)
        for (x, y) in fl:
            k = 3 if y < cy else 1
            if (x, y - 1) not in fl:
                k = 4
            if x > 20:
                k = max(0, k - 1)
            s.put(x, y, wood[k])
        if top:
            for (x, y) in ellipse_set(15.5, 5.6, 2.2, 0.9):
                s.put(x, y, wood[0])                          # the spool's hole
    tail = [(22, 22), (24, 24), (25, 27), (27, 29), (29, 28), (30, 26)]
    for i in range(len(tail) - 1):
        for (x, y) in line_pts(*tail[i], *tail[i + 1]):
            if not s.has(x, y):
                s.put(x, y, red[3])
    R.finish_item(s, red, wood)
    return s


def tempering_stone():
    """Refresh (soft style): a whetstone block in three-quarter view. Three flat faces of blue-grey stone,
    each softly shaded on its own (top lightest, front mid, side darkest), a lit edge along the top
    corners; a rune carved in the top face glows Reishi blue (bright stroke, dark groove under it); a few
    soft blotches of grain. Two opaque sparkles off the edge."""
    s = Sprite(32)
    st = R.soft_ramp("4c566a", 6, spread=0.4, at=2)
    glow = R.soft_ramp("7ac8f4", 4, spread=0.4, at=1)
    top = poly_set([(4, 14), (19, 8), (28, 12), (13, 19)])
    front = poly_set([(4, 14), (13, 19), (13, 25), (4, 20)]) - top
    side = poly_set([(13, 19), (28, 12), (28, 18), (13, 25)]) - top - front
    f = R.field(11, 16)
    R.soft_shade(s, top, st, 3, 5, field_=f, amount=0.35)
    R.soft_shade(s, front, st, 2, 3, field_=f, amount=0.35)
    R.soft_shade(s, side, st, 0, 1, field_=f, amount=0.35)
    for (x, y) in line_pts(4, 14, 19, 8) + line_pts(19, 8, 28, 12):
        s.put(x, y, st[5])
    for (x, y) in line_pts(4, 14, 13, 19) + line_pts(13, 19, 28, 12):
        s.put(x, y, R.step(st, s.get(x, y) or st[4], 1))
    for (x, y) in line_pts(13, 19, 13, 25):
        s.put(x, y, st[3])
    glyph = [(14, 11), (15, 11), (16, 12), (17, 12), (18, 12), (16, 13), (16, 14),
             (13, 14), (14, 14), (15, 15), (17, 15), (18, 15), (19, 15), (12, 15)]
    for (x, y) in glyph:
        if (x, y + 1) not in glyph:
            s.put(x, y + 1, st[2])                           # the groove's shadow
    for (x, y) in glyph:
        s.put(x, y, glow[3] if x < 17 else glow[2])
    R.finish_item(s, st, glow)
    sparkle(s, 26, 5, glow[3], glow[1])
    s.put(4, 9, glow[2])
    return s


def tenshintai():
    """Refresh (soft style): the Tenshintai, Urahara's blank training doll. A plain cloth figure: round head,
    short neck, shoulders, arms hanging free at the sides (a gap between arm and body), a stitched seam down
    its middle and round the neck, a binding band of red cord at the waist. Soft cloth shades lit from the
    top-left; outline in the cloth's own ink."""
    s = Sprite(32)
    cloth = R.soft_ramp("e8e0d0", 6, spread=0.3, hue=0.02, sat=0.04, at=3)
    cord = R.soft_ramp("b8302c", 4, spread=0.4, at=1)
    head = ellipse_set(15.5, 6.5, 4.6, 5.0)
    neck = {(x, y) for x in range(14, 18) for y in range(11, 14)}
    torso = poly_set([(9, 14), (22, 14), (22, 30), (9, 30)])
    arm_l = poly_set([(5, 15), (8, 14), (8, 26), (6, 27), (4, 25)])
    arm_r = {(31 - x, y) for (x, y) in arm_l}
    part(s, arm_l, cloth, 1, 4)
    part(s, arm_r, cloth, 0, 2)
    part(s, torso | neck, cloth, 1, 4, curve=0.2)
    ball(s, head, cloth, 15.5, 7.0, 5.0, 1, 5)
    R.rim_light(s, head, cloth)
    for x in range(14, 18):
        s.put(x, 13, cloth[1])
    for y in range(2, 30):                                   # seam with stitches
        if (16, y) in s.px and y not in (11, 12):
            s.put(16, y, cloth[1] if y % 2 else cloth[2])
    for (x, y) in ((8, 15), (8, 16), (23, 15), (23, 16)):
        s.put(x, y, cloth[1])                                 # shoulder seams
    for x in range(9, 23):
        s.put(x, 21, cord[2] if x < 16 else cord[1])
        s.put(x, 22, cord[1] if x < 16 else cord[0])
    for (x, y, k) in ((16, 23, 2), (17, 24, 1), (15, 24, 1), (17, 25, 0)):
        s.put(x, y, cord[k])                                  # knot and hanging ends
    R.finish_item(s, cloth, cord)
    return s


def soul_handbook():
    """Refresh (soft style): the Soul Reaper's Handbook as a thick stab-bound book (yotsume toji) in a
    slight 3/4 turn. A thicker page block shows on the right and bottom in clean ruled lines; the
    indigo cloth cover is flat with one broad sheen toward the lit corner (no mottling), a lit top-left
    edge and a shaded bottom-right edge; a fold crease runs beside the binding, where white thread
    passes through four holes and wraps the spine; a vertical title slip carries three clear brush
    strokes; the round stamp shows a white skull over a flame; a red silk bookmark hangs out of the
    pages. One outline colour per part."""
    s = Sprite(32)
    ind = R.soft_ramp("2c386e", 6, spread=0.45, at=2)                           # 0 deep .. 5 lit
    paper = R.dark_first(ramp("f6efd8", "e2d6b4", "bcae8a"))                     # 0 shade .. 2 white
    silk = R.shade_ramp("c83a3a", 3, dark=0.45, light=0.4)
    cover = {(x, y) for x in range(4, 24) for y in range(2, 27)}
    pages = {(x, y) for x in range(5, 27) for y in range(3, 30)} - cover
    back = {(x, y) for x in range(6, 28) for y in range(4, 31)} - cover - pages
    for p in back:
        s.put(*p, ind[0])
    for (x, y) in pages:                                     # ruled page edges
        if x > 23:
            c = paper[2] if (x - 24) % 2 == 0 else paper[1]
        else:
            c = paper[2] if (y - 27) % 2 == 0 else paper[1]
        if (x + 1, y) not in pages and (x, y + 1) not in pages:
            c = paper[0]
        s.put(x, y, c)
    R.soft_shade(s, cover, ind, 1, 4, curve=0.4)               # cloth lit softly from the top-left
    for (x, y) in cover:
        if x == 4 or y == 2:
            s.put(x, y, ind[5])
        elif x == 23 or y == 26:
            s.put(x, y, ind[0])
    for y in range(3, 26):                                   # fold crease beside the binding
        s.put(9, y, R.step(ind, s.get(9, y), -1))
        s.put(10, y, R.step(ind, s.get(10, y), 1))
    th, th_sh = C("f4f0e4"), C("a6a298")
    for y in range(2, 27):                                   # thread along the spine
        s.put(6, y, th if y % 6 else th_sh)
    for hy in (5, 11, 17, 23):                               # four stab holes, thread wrapped round
        for x in range(4, 7):
            s.put(x, hy, th)
            s.put(x, hy + 1, th_sh)
        s.put(7, hy, C("0a0c1c"))
    for y in range(4, 16):                                   # vertical title slip
        for x in range(12, 17):
            c = paper[1]
            if x == 16 or y == 15:
                c = paper[0]
            elif x == 12 or y == 4:
                c = paper[2]
            s.put(x, y, c)
    ink_ = C("16141c")
    for p in ((13, 6), (14, 6), (15, 6), (14, 7), (13, 9), (14, 9), (15, 10), (14, 11), (14, 12),
              (13, 13), (15, 13)):
        s.put(*p, ink_)
    stamp = [
        "...rrrrr...",
        "..rdddFdr..",
        ".rdFddFFdr.",
        "rddFFfFFFdr",
        "rdFFWWWFFdr",
        "rdFWWWWWFdr",
        "rddWkWkWddr",
        "rddWWWWWddr",
        ".rddWkWddr.",
        "..rdWWWdr..",
        "...rrrrr...",
    ]
    s.stamp(stamp, {"r": C("4e4c66"), "d": C("1e1c30"), "F": C("8c8ea8"), "f": C("c4c6d8"),
                    "W": C("ffffff"), "k": C("08080e")}, 12, 15)
    for (x, y, k) in ((20, 27, 2), (20, 28, 1), (21, 28, 2), (20, 29, 1), (21, 30, 0), (20, 30, 1)):
        s.put(x, y, silk[k])                                 # bookmark hanging out of the pages
    R.finish_item(s, ind, paper, silk)
    return s


# ---------------------------------------------------------------------------
# Urahara Shop goods and converter parts
def name_slip():
    """Refresh (soft style): a paper talisman (ofuda) with a gentle curl. The strip is shaded across its
    width like a curled sheet (lit left edge, shaded right) in close cream shades; a red seal near the top
    with a white mark cut in it; a column of black brush strokes; the bottom-right corner folded forward
    (its back a darker warm tone, a crisp fold line). Two opaque blue sparkles of spirit light."""
    s = Sprite(32)
    paper = R.soft_ramp("eee4c4", 6, spread=0.3, hue=0.02, sat=0.05, at=3)
    back = R.soft_ramp("b49c6c", 3, spread=0.3)
    red = R.soft_ramp("c8202a", 4, spread=0.4, at=1)
    blue = R.soft_ramp("6ad0f4", 3, spread=0.35)

    def wave(y):
        return int(round(1.3 * math.sin((y - 2) / 5.0)))
    strip = {}
    for y in range(2, 30):
        x0 = 12 + wave(y)
        for x in range(x0, x0 + 9):
            strip[(x, y)] = x - x0
    x1b, yb = 20 + wave(29), 29
    for (x, y), i in strip.items():
        u = (x1b - x) + (yb - y)
        if u < 4:
            continue
        k = 5 if i == 0 else 4 if i <= 2 else 3 if i <= 5 else 2 if i <= 7 else 1
        s.put(x, y, paper[k])
    for (x, y) in list(strip):
        u = (x1b - x) + (yb - y)
        v = (x1b - x) - (yb - y)
        if 4 <= u < 8 and abs(v) <= 8 - u:
            s.put(x, y, back[1] if u < 7 else back[2])
        if u == 8 and abs(v) <= 1 and s.has(x, y):
            s.put(x, y, paper[0])
    for y in range(4, 9):
        for x in range(14, 19):
            c = red[2] if (x == 14 or y == 4) else red[0] if (x == 18 or y == 8) else red[1]
            s.put(x + wave(y), y, c)
    for (x, y) in ((16, 5), (16, 6), (15, 6), (17, 6), (16, 7)):
        s.put(x + wave(y), y, paper[4])
    ink_ = R.ink(paper[0], keep=0.3)
    strokes = [(15, 11), (16, 11), (17, 11), (18, 12), (16, 14), (16, 15), (15, 16), (17, 15),
               (15, 18), (16, 18), (17, 19), (17, 20), (16, 20), (16, 22), (17, 23), (15, 23), (16, 24)]
    for (x, y) in strokes:
        s.put(x + wave(y), y, ink_)
    R.finish_item(s, paper, back, red)
    sparkle(s, 7, 8, blue[2], blue[0])
    sparkle(s, 25, 16, blue[1], blue[0])
    return s


def soul_candy():
    """Refresh (soft style): a Soul Candy dispenser. A green stick shaded like a cylinder with two grip
    rings and a hinge band; a round yellow duck head (soft dome) with a feather tuft, an orange bill to the
    right, big eyes with a glint and a blush; one green candy pill beside it with a white shine."""
    s = Sprite(32)
    grn = R.soft_ramp("4cb848", 6, spread=0.42, hue=0.02, at=2)
    yel = R.soft_ramp("f4c430", 6, spread=0.4, hue=0.02, at=2)
    bill = R.soft_ramp("f08a20", 4, spread=0.35, at=1)
    bands = R.cylinder_bands(7, light=0.3)
    stick = {(x, y) for x in range(9, 16) for y in range(15, 30)} - {(9, 29), (15, 29)}
    for (x, y) in stick:
        k = 3 + bands[x - 9]
        if y in (20, 25):
            k -= 2
        elif y in (21, 26):
            k += 1
        s.put(x, y, grn[max(0, min(5, k))])
    for x in range(9, 16):
        s.put(x, 15, grn[1])
        s.put(x, 16, grn[2])
    head = ellipse_set(12.5, 9.5, 5.6, 5.6)
    ball(s, head, yel, 12.5, 9.5, 5.6, 1, 5)
    for (x, y, k) in ((12, 3, 4), (13, 2, 5), (14, 3, 3), (11, 2, 4)):
        s.put(x, y, yel[k])
    for (x, y) in ((17, 10), (18, 10), (19, 10), (20, 11), (17, 11), (18, 11), (19, 11)):
        s.put(x, y, bill[3] if y == 10 else bill[2])
    for (x, y) in ((17, 12), (18, 12), (19, 12)):
        s.put(x, y, bill[1])
    eye = R.ink(yel[0], keep=0.25)
    for (ex, ey) in ((11, 8), (15, 8)):
        for (dx, dy) in ((0, 0), (1, 0), (0, 1), (1, 1)):
            s.put(ex + dx, ey + dy, eye)
        s.put(ex, ey, C("ffffff"))
    s.put(10, 12, C("f0907c"))
    pill = ellipse_set(23.0, 24.0, 3.6, 3.6)
    ball(s, pill, grn, 23.0, 24.0, 3.6, 1, 4)
    s.put(22, 22, grn[5])
    s.put(21, 23, grn[5])
    R.finish_item(s, grn, yel, bill)
    return s


def substitute_badge():
    """Substitute Soul Reaper badge: pentagon wooden plaque, flaming skull, X."""
    s = Sprite(32)
    wood = ramp("f2cc92", "dcac6a", "b88248", "8a5a2c", "5e3a1a")
    shape = poly_set([(5, 8), (26, 8), (26, 20), (15.5, 29.5), (5, 20)])
    rng = random.Random(5)
    for (x, y) in shape:
        g = math.sin(y * 1.3 + math.sin(x * 0.45) * 1.6)
        k = 1 if g > -0.55 else 2
        if rng.random() < 0.05:
            k = 2
        s.put(x, y, wood[k])
    # bevelled rim: lit top-left, shaded bottom-right
    for (x, y) in shape:
        edge_tl = (x - 1, y) not in shape or (x, y - 1) not in shape
        edge_br = (x + 1, y) not in shape or (x, y + 1) not in shape
        if edge_br:
            s.put(x, y, wood[4])
        elif edge_tl:
            s.put(x, y, wood[0])
        elif ((x + 1, y + 1) not in shape) or ((x + 2, y) not in shape) or ((x, y + 2) not in shape):
            s.put(x, y, wood[3])
    burn, burn2, scorch = C("140a06"), C("4a2810"), C("8a5a2c")
    # X burned behind the skull (2px strokes)
    for p in line_pts(7, 11, 24, 26) + line_pts(24, 11, 7, 26):
        if p in shape:
            s.put(*p, burn2)
            if (p[0] + 1, p[1]) in shape:
                s.put(p[0] + 1, p[1], scorch)
    # flame tongues rising behind the skull (scorched brown, gaps between)
    flame = [
        "....f.....",
        "..f.ff..f.",
        "..ff.ff.f.",
        ".fff.fffff",
        ".ffffffff.",
    ]
    s.stamp(flame, {"f": burn2}, 11, 9)
    skull = [
        "..kkkkk..",
        ".kkkkkkk.",
        "kkkkkkkkk",
        "kkwwkwwkk",
        "kkwwkwwkk",
        "kkkkwkkkk",
        ".kkkkkkk.",
        "..kwkwk..",
        "..kkkkk..",
    ]
    s.stamp(skull, {"k": burn, "w": wood[1]}, 11, 13)
    s.outline(C("2e1a0a"))
    # short cord loop at the top
    cord = ramp("e05848", "a82a24", "641414")
    loop = [(13, 7), (13, 6), (13, 5), (14, 4), (14, 3), (15, 2), (16, 2), (17, 3), (17, 4), (18, 5), (18, 6), (18, 7)]
    for i, p in enumerate(loop):
        s.put(*p, cord[0] if p[0] < 16 else cord[1])
    for p in [(12, 6), (12, 5), (13, 4), (13, 3), (14, 2), (15, 1), (16, 1), (17, 2), (18, 3), (18, 4), (19, 5), (19, 6),
              (12, 7), (19, 7), (14, 5), (14, 6), (17, 5), (17, 6), (15, 3), (16, 3)]:
        if not s.has(*p):
            s.put(*p, cord[2])
    return s


def kikanshinki():
    """Refresh (soft style): the memory replacer, a silver flip-top lighter with a chick on a spring. The body
    is shaded across like a rounded case (lit left band, a seam band, a red push button), the lid flipped
    open on its hinge to the right; a coiled spring; a pink chick head (soft dome) with a tuft, eyes and
    a beak; a puff of smoke in two opaque tones."""
    s = Sprite(32)
    sil = R.soft_ramp("a6aebc", 6, spread=0.5, hue=0.02, at=2)
    pink = R.soft_ramp("f2a8c4", 5, spread=0.38, at=2)
    redb = R.soft_ramp("d23a3a", 3, spread=0.4)
    smoke = R.soft_ramp("d8dce6", 3, spread=0.2)
    bands = R.cylinder_bands(11, light=0.2)
    body = {(x, y) for x in range(8, 19) for y in range(16, 30)} - {(8, 29), (18, 29)}
    for (x, y) in body:
        s.put(x, y, sil[max(0, min(5, 3 + bands[x - 8] + (1 if y == 16 else 0)))])
    for x in range(8, 19):
        s.put(x, 20, sil[1])
        s.put(x, 21, sil[4] if x < 16 else sil[3])
    for (x, y, k) in ((13, 24, 2), (14, 24, 1), (13, 25, 1), (14, 25, 0)):
        s.put(x, y, redb[k])
    lid = poly_set([(18, 15), (19, 9), (24, 10), (23, 16)])
    part(s, lid, sil, 1, 4)
    s.put(18, 16, sil[0])
    for (x, y) in ((12, 15), (14, 14), (12, 13), (14, 12)):
        s.put(x, y, sil[2])
        s.put(x + 1 if x == 12 else x - 1, y, sil[4])
    head = ellipse_set(13.0, 7.5, 4.3, 4.3)
    ball(s, head, pink, 13.0, 7.5, 4.3, 1, 4)
    for (x, y) in ((12, 3), (13, 2), (14, 3)):
        s.put(x, y, pink[3])
    eye = R.ink(pink[0], keep=0.25)
    for (x, y) in ((11, 7), (15, 7)):
        s.put(x, y, eye)
        s.put(x, y - 1, C("ffffff"))
    for (x, y) in ((12, 9), (13, 9), (13, 10)):
        s.put(x, y, C("f6b032") if y == 9 else C("d87818"))
    R.finish_item(s, sil, pink, redb)
    for (cx, cy, rr) in ((5.0, 4.5, 1.9), (2.5, 2.0, 1.2), (7.5, 1.5, 1.0)):
        for (x, y) in ellipse_set(cx, cy, rr, rr):
            if not s.has(x, y):
                s.put(x, y, smoke[2] if x + y < cx + cy else smoke[1])
    return s


def reishi_dust():
    """Refresh (soft style): a small heap of glittering Reishi powder in the crystal's blue. The heap is
    lit from the top-left in soft steps with a gently mottled surface, a lit crest, a shaded foot; a few
    single-pixel glints, two opaque sparkles and motes rising off it."""
    s = Sprite(32)
    ice = R.soft_ramp("5aa8e4", 6, spread=0.5, hue=0.02, at=2)
    heap = set()
    for y in range(12, 29):
        for x in range(2, 30):
            dx = (x + 0.5 - 15.0) / 12.5
            top = 28.5 - 12.5 * max(0.0, 1 - dx * dx) ** 1.3 + 0.9 * math.sin(x * 0.9)
            if y + 0.5 >= top and abs(dx) < 1:
                heap.add((x, y))
    R.soft_shade(s, heap, ice, 1, 4, light=(1.0, 0.7), curve=0.2, field_=R.field(4, 16), amount=0.3)
    R.rim_light(s, heap, ice)
    for x in range(2, 30):
        if (x, 28) in heap:
            s.put(x, 28, ice[0] if x > 8 else ice[1])
    for (x0, y0, x1, y1) in ((9, 21, 14, 17), (17, 16, 22, 20), (6, 25, 10, 23), (20, 23, 25, 26)):
        for (x, y) in line_pts(x0, y0, x1, y1):            # little drifts: a lit crest over a shaded lee
            if (x, y) in heap and (x, y + 1) in heap:
                s.put(x, y, R.step(ice, s.get(x, y), 2))
                s.put(x, y + 1, R.step(ice, s.get(x, y + 1), -2))
    R.dots(s, ice, 9, 9, k=(2,), n=32, apart=3, where=lambda x, y: (x, y) in heap and y < 26)
    R.finish_item(s, ice)
    sparkle(s, 12, 9, ice[5], ice[3])
    sparkle(s, 21, 5, ice[4], ice[2])
    s.put(17, 2, ice[3])
    s.put(8, 6, ice[4])
    return s


def spirit_paper():
    """Refresh (soft style): a fanned stack of three sheets of spirit paper. Each sheet is a flat cream sheet
    with a lit top and left edge and a shaded bottom and right edge, a fine kumiko lattice printed on the
    front one, a thin dark line where each sheet lies on the one below; the front sheet carries a Reishi
    blue seal mark and a lit corner curl."""
    s = Sprite(32)
    paper = R.soft_ramp("e8e4d8", 5, spread=0.25, hue=0.02, sat=0.04, at=2)
    blue = R.soft_ramp("5aa8e4", 4, spread=0.4, at=1)
    sheets = [(11, 2, 27, 20), (7, 6, 24, 24), (4, 10, 20, 29)]
    for i, (x0, y0, x1, y1) in enumerate(sheets):
        pts = {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}
        R.soft_shade(s, pts, paper, 1 if i < 2 else 2, 2 if i < 2 else 3)
        for x in range(x0, x1 + 1):
            s.put(x, y0, paper[4] if i == 2 else paper[3])
            s.put(x, y1, paper[0])
        for y in range(y0, y1 + 1):
            s.put(x0, y, paper[4] if i == 2 else paper[3])
            s.put(x1, y, paper[0])
        if i > 0:
            for x in range(x0, x1 + 1):
                if s.has(x, y0 - 1):
                    s.put(x, y0 - 1, paper[0])
            for y in range(y0, y1 + 1):
                if s.has(x1 + 1, y):
                    s.put(x1 + 1, y, paper[1])
    x0, y0, x1, y1 = sheets[2]
    for y in range(y0 + 2, y1 - 1):
        for x in range(x0 + 2, x1 - 1):
            if (x - x0) % 5 == 2 or (y - y0) % 6 == 2:
                s.put(x, y, paper[1])
    for (x, y) in ((11, 18), (12, 18), (13, 18), (12, 17), (12, 19), (11, 20), (13, 20), (11, 16), (13, 16)):
        s.put(x, y, blue[1] if (x + y) % 2 else blue[2])
    for (x, y, k) in ((19, 28, 1), (18, 28, 2), (19, 27, 2), (17, 28, 3)):
        s.put(x, y, paper[k])                                 # curled corner
    R.finish_item(s, paper, blue)
    return s


def converter_core():
    """Refresh (soft style): the core of Urahara's Spirit Particle Converter. A brass ring shaded as a torus
    in soft brass shades, its lower right a mismatched iron patch joined by dark weld seams; a glowing
    Reishi orb inside lit in close bands with a hot centre, a dark rim between orb and housing; two steel
    hex bolts and two brass rivets; an iron mounting tab on top and a cable stub with frayed copper."""
    s = Sprite(32)
    brass = R.soft_ramp("c8963c", 6, spread=0.48, hue=0.02, at=2)
    iron = R.soft_ramp("6e7480", 5, spread=0.45, at=2)
    orb = R.soft_ramp("5ac4ec", 6, spread=0.5, hue=0.02, at=2)
    cable = R.soft_ramp("4a4054", 3, spread=0.35)
    copper = R.soft_ramp("d88444", 3, spread=0.35)
    cx, cy, Ro, r = 15.5, 15.0, 11.0, 6.2
    tab = poly_set([(12, 1), (19, 1), (19, 6), (12, 6)])
    part(s, tab, iron, 1, 3)
    for (x, y) in ((26, 16), (27, 16), (28, 17), (29, 18), (29, 19)):
        s.put(x, y, cable[2])
        s.put(x, y + 1, cable[0])
    for (x, y, k) in ((30, 21, 1), (28, 21, 2), (29, 22, 0), (31, 22, 2)):
        s.put(x, y, copper[k])
    for (x, y) in ellipse_set(cx, cy, Ro, Ro):
        d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
        if d < r:
            continue
        ang = math.degrees(math.atan2(y + 0.5 - cy, x + 0.5 - cx))
        m = (d - (Ro + r) / 2) / ((Ro - r) / 2)
        nx, ny = (x + 0.5 - cx) / d * m, (y + 0.5 - cy) / d * m
        l = -0.6 * nx - 0.7 * ny + 0.35 * max(0.0, 1 - m * m) ** 0.5
        if -10 < ang < 75:
            k = 4 if l > 0.55 else 3 if l > 0.2 else 2 if l > -0.15 else 1 if l > -0.45 else 0
            s.put(x, y, iron[k])
        else:
            k = 5 if l > 0.6 else 4 if l > 0.3 else 3 if l > 0.0 else 2 if l > -0.3 else 1
            s.put(x, y, brass[k])
    for a in (-10, 75):
        for t in range(int(r) + 1, int(Ro) + 1):
            s.put(int(cx + t * math.cos(math.radians(a))), int(cy + t * math.sin(math.radians(a))), brass[0])
    inner = ellipse_set(cx, cy, r - 0.3, r - 0.3)
    for (x, y) in inner:
        d = math.hypot(x + 0.5 - (cx - 1.2), y + 0.5 - (cy - 1.2)) / (r + 0.4)
        s.put(x, y, orb[5 - min(4, int(d * 5))])
    for (x, y) in ellipse_set(cx, cy, r + 0.6, r + 0.6):
        d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
        if r - 0.3 <= d <= r + 0.7:
            s.put(x, y, orb[0])
    for (ang, big) in ((-135, True), (-45, False), (45, True), (135, False)):
        bx = int(round(cx - 0.5 + (Ro + r) / 2 * math.cos(math.radians(ang))))
        by = int(round(cy - 0.5 + (Ro + r) / 2 * math.sin(math.radians(ang))))
        if big:
            for (dx, dy, k) in ((0, 0, 4), (1, 0, 3), (0, 1, 2), (1, 1, 1)):
                s.put(bx + dx, by + dy, iron[k])
        else:
            s.put(bx, by, brass[5])
            s.put(bx + 1, by + 1, brass[1])
    s.put(13, 4, iron[0])
    s.put(18, 4, iron[0])
    R.finish_item(s, brass, iron, orb, cable, copper)
    return s


def reishukaku():
    """Refresh (soft style): Reishukaku, a glass orb in a rope net. The glass is lit as a sphere in close blue
    shades with a bright spirit core inside (offset toward the light), a crescent highlight top-left; a
    rope net of two diagonal strand families with lighter knots where they cross; the rope gathers at the
    top into a hanging loop."""
    s = Sprite(32)
    glass = R.soft_ramp("4a8cc0", 6, spread=0.5, hue=0.02, at=2)
    core = R.soft_ramp("c8f2ff", 3, spread=0.25)
    rope = R.soft_ramp("b8945e", 4, spread=0.4, at=1)
    cx, cy, r = 15.5, 18.0, 10.5
    orb = ellipse_set(cx, cy, r, r)
    ball(s, orb, glass, cx, cy, r, 0, 3)
    for (x, y) in orb:
        dc = math.hypot(x + 0.5 - (cx - 1.0), y + 0.5 - (cy - 0.5)) / r
        if dc < 0.5:
            s.put(x, y, glass[4] if dc > 0.36 else core[0] if dc > 0.2 else core[2])
    for (x, y) in orb:
        u, v = (x + y + 1) % 7, (x - y) % 7
        if u == 0 or v == 0:
            d = math.hypot(x + 0.5 - cx, y + 0.5 - cy) / r
            k = 3 if u == 0 and v == 0 else (2 if x + y < 34 else 1)
            if d < 0.55 and not (u == 0 and v == 0):
                continue
            s.put(x, y, rope[k])
    for (x, y) in ((9, 12), (10, 11), (11, 10), (12, 10), (9, 13)):
        s.put(x, y, glass[5])
    R.rim_light(s, {p for p in orb if s.get(*p) in glass}, glass)
    loop = [(14, 7), (15, 6), (16, 6), (17, 7), (15, 5), (16, 5), (14, 4), (13, 3), (14, 2), (15, 1), (16, 1),
            (17, 2), (18, 3), (17, 4)]
    for (x, y) in loop:
        s.put(x, y, rope[2] if x < 16 else rope[1])
    R.finish_item(s, glass, rope, core)
    return s


ALL = {
    "hollow_mask": hollow_mask,
    "shihakusho_kosode": kosode,
    "shihakusho_hakama": garments.ICONS["shihakusho_hakama"],
    "shihakusho_waraji": garments.ICONS["shihakusho_waraji"],
    "hell_butterfly": hell_butterfly,
    "garganta_shard": garganta_shard,
    "hollow_fragment": hollow_fragment,
    "menos_shard": menos_shard,
    "adjuchas_fang": adjuchas_fang,
    "vasto_core": vasto_core,
    "reishi_crystal": reishi_crystal,
    "spirit_thread": spirit_thread,
    "tempering_stone": tempering_stone,
    "tenshintai": tenshintai,
    "soul_handbook": soul_handbook,
    "name_slip": name_slip,
    "soul_candy": soul_candy,
    "substitute_badge": substitute_badge,
    "kikanshinki": kikanshinki,
    "reishi_dust": reishi_dust,
    "spirit_paper": spirit_paper,
    "converter_core": converter_core,
    "reishukaku": reishukaku,
}


def main():
    for name, fn in ALL.items():
        fn().save(os.path.join(ITEM_DIR, name + ".png"))


if __name__ == "__main__":
    main()
