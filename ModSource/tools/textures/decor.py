"""Decoration and building-material textures (World lane's DecorBlocks, data by tools/decor_data.py).

    python ModSource/tools/textures/decor.py            textures + tools/preview/decor.png

Every tile is 16x16, in the soft refresh style of STYLE.md: each material is a soft ramp of close shades, a
surface moves through them gently (a smooth field quantised onto the ramp, wood grain in crisp runs), and edges,
seams, carvings and outlines stay pixel-crisp, lit from the top-left. The bricks (`bricks()` and the five *_bricks
tiles) are outside the refresh and keep their old drawing.

Tiles that must repeat seamlessly are in TILING. The other tiles are elevations for the multi-part models in
decor_data.py, which project their UVs from block coordinates (x across, 16 - y down); the comment on each
function says which rows and columns its model samples. hanging_scroll, shop_signboard and noren are also used
as the flat inventory icon, so the pixels their models never sample are left transparent.
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from art3 import *  # noqa: E402,F401,F403
from art3 import T, hval, save_module, N  # noqa: E402
import refresh as R  # noqa: E402  (texture refresh helpers, see STYLE.md)

# ============================================================================ palettes (0 light .. n deep)
CREAM = ramp("f8f6f1", "f2efe9", "ebe8e0", "e2ded5", "cdc9bf", "b3aea2", "938d80")   # Seireitei plaster and stone
LNW = ramp("fbfcfd", "eef0f2", "e2e5e9", "d4d8de", "c2c6ce", "a8aeb8", "8a909c")     # Las Noches white
HSS = ramp("eceef1", "e2e4e9", "d6d9df", "c9ccd3", "b8bcc4", "a2a7b2", "8a909c")     # Hueco sandstone
ROCK = ramp("6a7586", "56606e", "464e5c", "3a414e", "2f3540", "252a34", "161a21")    # Hueco rock
BONE = ramp("f6f1e2", "e8e0cc", "d6ccb2", "bcb094", "988c72", "6e6450", "4a4234")
QUI = ramp("f8fbff", "e9eff8", "d8e2f0", "c0cee2", "a2b4d0", "8094b8", "5e7198")     # Quincy white
QBL = ramp("b8e2ff", "6cb6f8", "3a84e0", "2458b4", "183a80")                         # Quincy blue inlay
STRAW = ramp("f0dc98", "dcc070", "c4a250", "a48238", "806028", "5a421a", "3a2a10")
EARTH = ramp("dcc094", "ccac7c", "b89666", "a08052", "84683e", "66502e")
GLOW = ramp("fffbe6", "fff0b8", "fbdc84", "eebc5a")
INK = C("1c1a1e")
SEAL = C("c8281e")
NONE = None

# refresh palettes (dark-first: 0 deep .. n-1 lit)
CRM = R.soft_ramp("e0dcd1", 6, spread=0.22, at=3)      # Seireitei plaster and stone
LNS = R.soft_ramp("dce0e6", 6, spread=0.24, at=3)      # Las Noches white
HSR = R.soft_ramp("d0d3da", 6, spread=0.20, at=3)      # Hueco sandstone
QS = R.soft_ramp("ccd8ea", 6, spread=0.24, at=3)       # Quincy white
QB = R.dark_first(QBL)                                  # Quincy blue inlay, 5 shades
STR = R.soft_ramp("c4a250", 6, spread=0.34)             # straw
STRD = R.soft_ramp("b49448", 6, spread=0.50)            # thatch: straw with deep shadows
SLT = R.soft_ramp("3c434e", 6, spread=0.36)             # namako tiles
ASP = R.soft_ramp("46484e", 6, spread=0.24)             # asphalt
BMR = R.soft_ramp("4a3828", 6, spread=0.42)             # dark pine beams and frames
PLK = R.soft_ramp("a06c40", 6, spread=0.32)             # pine boards
CED = R.soft_ramp("c89c68", 6, spread=0.26)             # pale cedar (barrel lid)
LQ = R.soft_ramp("6e381e", 6, spread=0.40)              # red-brown chest wood
IRD = R.soft_ramp("3a3d46", 5, spread=0.48)             # black iron fittings
BMB = R.soft_ramp("b8a460", 6, spread=0.32)             # split bamboo
GLZJ = R.soft_ramp("80542e", 6, spread=0.42)            # jar glaze
ASHJ = R.soft_ramp("d4ccac", 4, spread=0.18)            # ash-glaze drips
GRN = R.soft_ramp("9a9992", 6, spread=0.32)             # garden granite
BNR = R.soft_ramp("d8cdb2", 6, spread=0.28, at=3)       # loose bone
IND = R.soft_ramp("34427e", 6, spread=0.42)             # indigo cloth
PAP = R.soft_ramp("eee6d2", 5, spread=0.14, at=3)       # paper
GLW = R.dark_first(GLOW)                                 # lamp glow, 4 shades
VOID = C("0c0d12")                                       # the Hollow hole, eye holes
OCT = ((1.0, 8), (0.7, 4))


# ============================================================================ helpers
def tile(fn):
    s = Sprite(N)
    for y in range(N):
        for x in range(N):
            c = fn(x, y)
            if c is not None:
                s.put(x, y, c)
    return s


def rows(grid, pal):
    """A 16x16 string grid -> Sprite ('.' = transparent)."""
    s = Sprite(N)
    s.stamp(grid, pal)
    return s


def bricks(pal, seam, ch, bw, seed, stagger=None, pit=0.0, round_corners=False, base=2):
    """Running-bond bricks, ch high and bw wide (both divide 16). Each brick is one flat tone, stepped per brick,
    with a 1px lit top and left edge and a 1px shaded bottom and right edge; the mortar line is 1px."""
    stagger = bw // 2 if stagger is None else stagger

    def f(x, y):
        row = y // ch
        ox = (x + (stagger if row % 2 else 0)) % N
        col, rx, ry = ox // bw, ox % bw, y % ch
        if ry == ch - 1 or rx == bw - 1:
            return seam
        if round_corners and (rx in (0, bw - 2)) and (ry in (0, ch - 2)):
            return seam
        lvl = base + (1 if hval(col, row, seed) > 0.66 else 0) - (1 if hval(col, row, seed + 3) > 0.7 else 0)
        if ry == 0 or rx == 0:
            lvl -= 1
        elif ry == ch - 2 or rx == bw - 2:
            lvl += 1
        elif pit and hval(x, y, seed + 9) < pit:
            lvl += 2
        return T(pal, lvl)
    return tile(f)


def frame(s, x0, y0, x1, y1, hi, lo):
    """1px rectangle outline: top and left in hi, bottom and right in lo."""
    s.hline(x0, x1, y0, hi)
    s.vline(x0, y0, y1, hi)
    s.hline(x0, x1, y1, lo)
    s.vline(x1, y0, y1, lo)


def even_seed(seed, octaves=OCT):
    """The first seed from `seed` up whose field is about as busy across as down, so a tile's blotches do not
    line up into stripes (a 2x2 lattice can fall that way)."""
    while True:
        f = R.field(seed, N, octaves)
        gx = sum(abs(f[(x, y)] - f[((x + 1) % N, y)]) for x in range(N) for y in range(N))
        gy = sum(abs(f[(x, y)] - f[(x, (y + 1) % N)]) for x in range(N) for y in range(N))
        if 0.8 < gx / gy < 1.25:
            return seed
        seed += 1000


def fld(seed):
    return R.field(even_seed(seed), N, OCT)


def soft(ramp_, seed, shades, weights):
    """A soft tile like R.soft_tile, from an even field. Returns a Tile."""
    return R.quantise(R.Tile(N), fld(seed), ramp_, shades, weights)


def soft_in(t, pts, ramp_, seed, shades, weights):
    """Fill only `pts` of t with a soft field quantised onto shades."""
    f = fld(seed)
    return R.quantise(t, {p: f[(p[0] % N, p[1] % N)] for p in pts}, ramp_, shades, weights)


def grain(t, ramp_, x0, y0, x1, y1, seed, face, vertical=False):
    """Wood grain over a board: crisp runs 3..7 px long along the board (down it if vertical) in face-1, face and
    face+1, the way vanilla planks are streaked."""
    rng = random.Random(seed)
    lines = range(x0, x1 + 1) if vertical else range(y0, y1 + 1)
    a, b = (y0, y1) if vertical else (x0, x1)
    for li in lines:
        pos = a - rng.randrange(7)
        while pos <= b:
            ln = rng.randint(3, 7)
            k = max(0, min(len(ramp_) - 1, face + rng.choice((0, 0, -1, 1))))
            for i in range(ln):
                q = pos + i
                if a <= q <= b and vertical:
                    t.put(li, q, ramp_[k])
                elif a <= q <= b:
                    t.put(q, li, ramp_[k])
            pos += ln
    return t


def bevel(t, x0, y0, x1, y1, ramp_, hi, lo):
    """A 1px frame: top and left ramp_[hi], bottom and right ramp_[lo], the two mixed corners between."""
    for x in range(x0, x1 + 1):
        t.put(x, y0, ramp_[hi])
        t.put(x, y1, ramp_[lo])
    for y in range(y0, y1 + 1):
        t.put(x0, y, ramp_[hi])
        t.put(x1, y, ramp_[lo])
    t.put(x1, y0, ramp_[(hi + lo) // 2])
    t.put(x0, y1, ramp_[(hi + lo) // 2])


def sunk(t, pts, ramp_, face):
    """A carved, sunken shape lit from the top-left: its upper-left inner wall in shadow, its lower-right inner
    wall catching the light, the floor ramp_[face]."""
    pts = set(pts)
    top = len(ramp_) - 1
    for p in pts:
        t.put(*p, ramp_[face])
    for (x, y) in pts:
        if (x - 1, y) not in pts or (x, y - 1) not in pts:
            t.put(x, y, ramp_[max(0, face - 1)])
        elif (x + 1, y) not in pts or (x, y + 1) not in pts:
            t.put(x, y, ramp_[min(top, face + 2)])


def rope(t, y, ramp_, lit=5):
    """A twisted rope two rows tall across the tile at y: diagonal strands, lit on top, and the shadow it casts
    on the row under it."""
    for x in range(N):
        t.put(x, y, ramp_[(lit, lit, lit - 2)[x % 3]])
        t.put(x, y + 1, ramp_[(lit - 3, lit - 4, lit - 4)[(x + 1) % 3]])
        t.put(x, y + 2, ramp_[lit - 5])


def column(ramp_, prof, seed, joint=True, mottle=False):
    """A column shaft: prof gives the shade of each of the 16 columns (flutes or a round shaft), a soft mottle
    moves a blotch one shade (off by default:
    vanilla pillars read clean), and with joint a drum joint closes the block (lit row 0, dark row 15)."""
    f = fld(seed)
    t = R.Tile(N)
    top = len(ramp_) - 1
    for y in range(N):
        for x in range(N):
            k = prof[x]
            if mottle and f[(x, y)] > 0.78:
                k += 1
            elif mottle and f[(x, y)] < 0.18:
                k -= 1
            if joint and y == N - 1:
                k = 1
            elif joint and y == 0:
                k += 1
            t.put(x, y, ramp_[max(0, min(top, k))])
    return t


FLUTES = [4, 3, 3, 1] * 4                                 # lit lip, face, face, groove


def column_top(ramp_, seed, trim=None):
    """Column end: a square cap in a lit/shaded frame, a groove ring round the cut, and the round shaft end
    softly lit from the top-left inside it. trim (a ramp) paints the square ring inside the frame."""
    f = fld(seed)
    t = R.Tile(N)
    for y in range(N):
        for x in range(N):
            d2 = (x - 7.5) ** 2 + (y - 7.5) ** 2
            if d2 <= 22:
                k = 4 if -(x + y) / 30.0 + f[(x, y)] * 0.3 > -0.35 else 3
                if x + y < 12:
                    k += 1
            elif d2 <= 32:
                k = 0 if x + y < 15 else 1                  # groove ring: deep upper-left, shaded lower-right
            else:
                k = 3 if f[(x, y)] > 0.3 else 2
            t.put(x, y, ramp_[min(5, k)])
    bevel(t, 0, 0, 15, 15, ramp_, 5, 0)
    if trim:
        bevel(t, 1, 1, 14, 14, trim, 1, 3)
    return t


def ashlar(ramp_, seed, ch=8, bw=16, stagger=8):
    """Big dressed stone blocks in running bond: every block a soft face of its own, a lit top-left lip, a shaded
    bottom-right lip and a dark joint."""
    f = fld(seed)
    t = R.Tile(N)
    rng = random.Random(seed)
    lift = {}
    for y in range(N):
        for x in range(N):
            row = y // ch
            ox = (x + (stagger if row % 2 else 0)) % N
            col, rx, ry = ox // bw, ox % bw, y % ch
            key = (col, row)
            if key not in lift:
                lift[key] = rng.choice((0, 0, 1, -1))
            if ry == ch - 1 or rx == bw - 1:
                k = 0
            elif ry == 0 or rx == 0:
                k = 5
            elif ry == ch - 2 or rx == bw - 2:
                k = 2
            else:
                k = (4 if f[(x, y)] > 0.62 else 3) + lift[key]
            t.put(x, y, ramp_[max(1, min(5, k))] if k else ramp_[0])
    return t


# ============================================================================ Seireitei
def seireitei_bricks():
    return bricks(CREAM, CREAM[5], 4, 8, 101, pit=0.04, base=2)


def seireitei_pillar():
    """Refresh: a cream stone shaft cut in narrow flutes (lit lip, two face columns, a deep groove), a soft
    mottle across it and a drum joint at the end of each block."""
    return column(CRM, [5, 3, 3, 0] * 4, 102)


def seireitei_pillar_top():
    """Refresh: the column end, cream stone."""
    return column_top(CRM, 103)


def chiseled_seireitei_wall():
    """Refresh: a carved cream panel. A raised frame, a sunk border, and the rhombus every Gotei division's
    insignia sits in, cut as a deep groove round a raised lozenge with a slot at its heart."""
    t = soft(CRM, 111, (2, 3, 4), (2, 4, 2))
    bevel(t, 0, 0, 15, 15, CRM, 5, 0)
    bevel(t, 2, 2, 13, 13, CRM, 1, 5)
    groove = {(x, y) for y in range(N) for x in range(N) if 4.5 < abs(x - 7.5) + abs(y - 7.5) <= 5.5}
    for (x, y) in groove:
        t.put(x, y, C("6e685c") if x + y < 15 else C("8a8478"))
    for y in range(N):
        for x in range(N):
            d = abs(x - 7.5) + abs(y - 7.5)
            if d <= 4.5:
                t.put(x, y, CRM[5] if d > 3.5 and x + y < 15 else CRM[4] if d <= 3.5 else CRM[2])
    for x in range(6, 10):
        t.put(x, 7, CRM[0])
        t.put(x, 8, CRM[5])
    return t


def timbered_plaster():
    """Refresh: white plaster in a dark pine frame: a beam along the top (lit top edge, grain, shaded under edge),
    a post on the left, the shadow they cast on the plaster, and the plaster itself in soft close shades."""
    t = soft(CRM, 121, (3, 4, 5), (2, 5, 2))
    R.dots(t, CRM, 122, 3, k=(-1,), where=lambda x, y: x > 3 and y > 4)
    grain(t, BMR, 0, 1, 15, 1, 123, 3)
    for x in range(N):
        t.put(x, 0, BMR[4])
        t.put(x, 2, BMR[1])
        t.put(x, 3, CRM[1])
    grain(t, BMR, 0, 3, 1, 15, 124, 2, vertical=True)
    for y in range(3, N):
        t.put(0, y, BMR[4])
        t.put(2, y, CRM[1] if y > 3 else CRM[0])
    t.put(0, 2, BMR[0])
    t.put(1, 2, BMR[0])
    return t


def namako_wall():
    """Refresh: storehouse wall. Dark slate tiles set on the diagonal, each softly shaded, under raised white
    plaster beads (lit on the side toward the light) that cast a one-pixel shadow on the tile beside them."""
    f = fld(131)
    t = R.Tile(N)
    for y in range(N):
        for x in range(N):
            a, b = (x + y) % 8, (x - y) % 8
            if a == 0 or b == 0:
                t.put(x, y, CRM[5])
            elif a == 1:
                t.put(x, y, CRM[2])
            elif b == 1:
                t.put(x, y, CRM[3])
            else:
                k = 3 if f[(x, y)] > 0.5 else 2
                if a == 2 or b == 7:
                    k -= 1                                     # the bead's shadow
                elif a == 7:
                    k += 1
                t.put(x, y, SLT[k])
    return t


# ============================================================================ Rukongai
def thatch():
    """Refresh: bundled straw in two courses. Each strand runs down its course from the shadow under the course
    above to a bright cut end, bundles split by a darker gap, a ragged dark line under every course."""
    rng = random.Random(141)
    base = {(x, c): rng.choice((2, 3, 3, 4)) for x in range(N) for c in range(2)}
    drop = [1 if hval(x, 0, 141) > 0.55 else 0 for x in range(N)]
    t = R.Tile(N)
    for y in range(N):
        for x in range(N):
            yy = y - drop[x]
            r, c = yy % 8, (yy // 8) % 2
            if r == 7:
                k = 0
            elif r == 6:
                k = 5
            elif r == 0:
                k = 1
            else:
                k = base[(x, c)] + (1 if r >= 4 else 0) - (1 if r == 1 else 0)
                if x % 4 == 3:
                    k -= 1
            t.put(x, y, STRD[max(0, min(5, k))])
    return t


def earthen_plaster():
    """Refresh (soft style): mud plaster with chopped straw. A soft ochre mottle over five close shades,
    short pale straws (lit end, darker tail) each casting a one-pixel shadow, and four darker grit pixels."""
    E = R.soft_ramp(R.dark_first(EARTH)[3], 6, spread=0.18)
    S_ = R.dark_first(STRAW)
    s = R.soft_tile(E, 151, shades=(1, 2, 3, 4, 5), weights=(1, 3, 6, 3, 1), octaves=((1.0, 8), (0.5, 4)))
    for (x, y, dx, dy) in [(2, 3, 1, 0), (9, 1, 1, 1), (12, 6, 1, 0), (5, 9, 0, 1), (1, 13, 1, -1), (10, 12, 1, 0),
                           (14, 14, 0, 1)]:
        s.put(x, y, S_[5])
        s.put(x + dx, y + dy, S_[4])
        s.put(x + dx * 2, y + dy * 2, S_[3])
        s.put(x + dx * 2 + (1 if dx == 0 else 0), y + dy * 2 + (1 if dx else 0), E[1])
    R.dots(s, E, 152, 4, k=(-2,))
    return s


def rice_bale_side():
    """Refresh: straw running along the bale in crisp lengthwise streaks, three twisted rope bands round it."""
    t = R.Tile(N)
    grain(t, STR, 0, 0, 15, 15, 161, 3)
    for y in (2, 7, 12):
        rope(t, y, STR)
    return t


def rice_bale_end():
    """Refresh: the bale's end. Straw folded into square rings of cut ends, lit toward the top-left, tied with a
    twisted rope cross."""
    t = R.Tile(N)
    for y in range(N):
        for x in range(N):
            sq = int(max(abs(x - 7.5), abs(y - 7.5)))
            k = 2 + (2 if sq % 2 else 0) + (1 if x + y < 11 else -1 if x + y > 19 else 0)
            if sq == 7:
                k = 1
            t.put(x, y, STR[max(0, min(5, k))])
    for i in range(N):
        for (x, y, j) in ((7, i, 0), (8, i, 1), (i, 7, 0), (i, 8, 1)):
            t.put(x, y, STR[(5, 4, 1)[(i + j) % 3]] if j == 0 else STR[(3, 1, 0)[(i + j) % 3]])
    return t


def straw_mat():
    """Refresh: coarse basket weave in 4 px squares. Where strands run down, two 2 px strands lit on their left;
    where they run across, lit on top; the strand passing under casts a shade row; a braided bound edge."""
    t = R.Tile(N)
    for y in range(N):
        for x in range(N):
            over = ((x // 4) + (y // 4)) % 2 == 0
            if over:
                k = 4 if x % 2 == 0 else 2
            else:
                k = 4 if y % 2 == 0 else 2
                if y % 4 == 0 and ((x // 4) + ((y - 1) // 4)) % 2 == 0:
                    k = 1                                  # shade cast by the strand above
            t.put(x, y, STR[k])
    for i in range(N):
        for (x, y) in ((i, 0), (0, i), (i, 15), (15, i)):
            t.put(x, y, STR[(3, 1)[(i // 2) % 2]] if (x, y) != (i, 15) and (x, y) != (15, i) else STR[(1, 0)[(i // 2) % 2]])
    return t


# ============================================================================ Las Noches and Hueco Mundo
def las_noches_bricks():
    return bricks(LNW, LNW[5], 8, 16, 201, stagger=8, pit=0.02, base=2)


def las_noches_pillar():
    """Refresh: a smooth round white shaft, no flutes: soft vertical bands across it (a broad highlight left of
    centre, shading round to the right), a faint mottle, and no joints, so a stack reads as one column."""
    return column(LNS, [3, 4, 5, 5, 5, 4, 4, 4, 3, 3, 3, 2, 2, 2, 1, 1], 202, joint=False)


def las_noches_pillar_top():
    """Refresh: the column end, Las Noches white."""
    return column_top(LNS, 203)


def chiseled_las_noches_stone():
    """Refresh: a sunk white panel carrying the Hollow hole: a black void inside a dark iron ring, the panel lip
    lit on the lower-right, and four iron studs at the corners."""
    t = soft(LNS, 211, (3, 4, 5), (2, 4, 2))
    bevel(t, 0, 0, 15, 15, LNS, 5, 0)
    bevel(t, 2, 2, 13, 13, LNS, 1, 5)
    for y in range(N):
        for x in range(N):
            d2 = (x - 7.5) ** 2 + (y - 7.5) ** 2
            if d2 <= 5:
                t.put(x, y, VOID)
            elif d2 <= 13:
                t.put(x, y, IRD[1] if x + y < 15 else IRD[2])
            elif d2 <= 19:
                t.put(x, y, LNS[1] if x + y < 15 else LNS[5])
    for (x, y) in [(4, 4), (11, 4), (4, 11), (11, 11)]:
        t.put(x, y, IRD[3])
        t.put(x + 1, y + 1, LNS[1])
    return t


def las_noches_tiles():
    """Refresh: hall floor in 8 px squares, white and pale grey. Each square softly mottled, a lit top-left lip,
    a shaded bottom-right lip and a dark joint."""
    f = fld(221)
    t = R.Tile(N)
    for y in range(N):
        for x in range(N):
            dark = (x // 8 + y // 8) % 2 == 1
            rx, ry = x % 8, y % 8
            b = 2 if dark else 4
            if rx == 7 or ry == 7:
                k = 0
            elif rx == 0 or ry == 0:
                k = b + 1
            elif rx == 6 or ry == 6:
                k = b - 1
            else:
                k = b + (1 if f[(x, y)] > 0.75 else 0)
            t.put(x, y, LNS[min(5, k)])
    return t


def smooth_hueco_sandstone():
    """Refresh: rubbed flat. A pale soft field over three close shades and three short strata lines, each a
    darker run with a lit pixel row under it."""
    t = soft(HSR, 231, (3, 4, 5), (2, 6, 2))
    for (x0, y, ln) in ((2, 3, 5), (9, 8, 6), (4, 13, 4)):
        for x in range(x0, x0 + ln):
            t.put(x, y, HSR[1])
            t.put(x, y + 1, HSR[5])
    return t


def cut_hueco_sandstone():
    """Refresh: cut sandstone. A dressed band top and bottom, each with a shallow groove (dark line, lit lip),
    the face between them softly mottled."""
    t = soft(HSR, 241, (3, 4), (2, 5))
    bands = {0: 1, 1: 5, 2: 4, 3: 1, 4: 5, 11: 1, 12: 5, 13: 4, 14: 2, 15: 0}
    for y, k in bands.items():
        for x in range(N):
            t.put(x, y, HSR[k])
    return t


def chiseled_hueco_sandstone():
    """Refresh: cut sandstone carved with Hueco Mundo's crescent moon, cut deep into the face (its floor in
    shadow, darkest along the upper-left wall) with a lit lip on its lower-right."""
    t = cut_hueco_sandstone()
    moon = {(x, y) for y in range(4, 12) for x in range(N)
            if (x - 7.5) ** 2 + (y - 7.5) ** 2 <= 14 and not (x - 9.5) ** 2 + (y - 6.5) ** 2 <= 10}
    for (x, y) in moon:
        t.put(x, y, SLT[4] if (x - 1, y) not in moon or (x, y - 1) not in moon else SLT[5])
    for (x, y) in moon:
        for q in ((x + 1, y), (x, y + 1)):
            if q not in moon:
                t.put(*q, HSR[5])
    return t


def polished_hueco_rock():
    """Refresh (soft style): a polished slab of Hueco rock. Light falls softly across the face from the
    top-left over four close shades with a faint mottle; a lit rim top-left, a dark rim and a softer inner
    lip bottom-right, one polish glint near the lit corner."""
    K = R.soft_ramp("3e4552", 7, spread=0.36, hue=0.02, sat=0.05, at=3)
    s = R.Tile(N)
    f = R.field(33, N, ((1.0, 8), (0.4, 4)))
    vals = {(x, y): -(x + y) / 28.0 + f[(x, y)] * 0.35 for y in range(1, 15) for x in range(1, 15)}
    R.quantise(s, vals, K, (2, 3, 4, 5), (2, 4, 4, 2))
    for i in range(N):
        s.put(i, 0, K[6])
        s.put(0, i, K[6])
        s.put(i, 15, K[0])
        s.put(15, i, K[0])
    for i in range(1, 15):
        s.put(i, 14, K[1])
        s.put(14, i, K[1])
    s.put(15, 0, K[4])
    s.put(0, 15, K[4])
    for (x, y) in ((3, 3), (4, 3), (5, 3), (3, 4)):              # polish glint
        s.put(x, y, K[6])
    return s


def hueco_rock_bricks():
    return bricks(ROCK, ROCK[6], 4, 8, 261, pit=0.06, base=3)


def bone_bricks():
    """Sawn bone slabs: rounded ends, pores, brown marrow-stained joints."""
    s = bricks(BONE, BONE[5], 4, 8, 271, pit=0.0, round_corners=True, base=2)
    for (x, y) in [(3, 1), (12, 1), (6, 5), (14, 6), (2, 9), (10, 10), (7, 13), (15, 13)]:
        s.put(x, y, BONE[4])
    return s


def bone_pile():
    """Refresh: loose bone for the pile model. Rows alternate lit and shaded so every 2 px bone has a lit top and a
    shaded underside wherever its faces land, a soft mottle, knuckle lines at the ends and a few pores."""
    f = fld(281)
    t = R.Tile(N)
    for y in range(N):
        for x in range(N):
            k = 4 if y % 2 == 0 else 2
            if f[(x, y)] > 0.75:
                k += 1
            if x in (2, 13):
                k -= 1
            t.put(x, y, BNR[k])
    for (x, y) in ((5, 3), (10, 6), (7, 11), (12, 13)):
        t.put(x, y, BNR[1])
    return t


def bone_pile_skull():
    """Refresh: the skull's face. The model's skull box shows columns 5-9, rows 7-11 on its front: a lit brow,
    two void eye holes, a nose notch and a row of teeth; the bone around it softly lit from the top-left."""
    t = R.Tile(N)
    for y in range(N):
        for x in range(N):
            t.put(x, y, BNR[4] if x + y < 13 else BNR[3] if x + y < 19 else BNR[2])
    for x in range(5, 10):
        t.put(x, 7, BNR[5])
        t.put(x, 11, BNR[5] if x % 2 else BNR[1])
    for (x, y) in [(6, 8), (6, 9), (8, 8), (8, 9)]:
        t.put(x, y, VOID)
    t.put(7, 10, BNR[0])
    t.put(9, 9, BNR[2])
    return t


# ============================================================================ Human World
def asphalt():
    """Refresh: road asphalt. A dark soft field over three close shades and scattered single-pixel aggregate,
    lighter and darker, kept apart."""
    t = soft(ASP, 301, (1, 2, 3), (2, 5, 2))
    R.dots(t, ASP, 302, 16, k=(2, -1), apart=1)
    return t


def lined_asphalt():
    """Refresh: a painted road line, two pixels wide, lit on its left, worn through in three places."""
    t = asphalt()
    worn = {(8, 3), (8, 4), (7, 11), (7, 12), (8, 12)}
    for y in range(N):
        for (x, c) in ((7, C("e6e4da")), (8, C("c6c3b6"))):
            if (x, y) not in worn:
                t.put(x, y, c)
    return t


def dagashi_shelf_front():
    """Refresh: a sweet shop's shelves in a pine frame. Top shelf: candy jars with red lids, a lit glint down each
    jar; middle: bright boxes with a lit top and a shaded side; bottom: wrapped sweets on sticks. Shelves are lit
    boards with a shadow row under them, the backs dark."""
    t = R.Tile(N)
    for y in range(N):
        for x in range(N):
            t.put(x, y, BMR[0] if y % 5 != 0 else PLK[4])
    for y in range(N):
        if y % 5 == 1:
            for x in range(N):
                t.put(x, y, BMR[1])
    for y in (5, 10):
        for x in range(N):
            t.put(x, y, PLK[4])
    jars = [(C("d8f0f4"), C("f078a8")), (C("d8f0f4"), C("f8d848")), (C("d8f0f4"), C("58c8e8"))]
    for i, (glass, candy) in enumerate(jars):
        x0 = 2 + i * 4
        for x in range(x0, x0 + 3):
            t.put(x, 1, C("e0483a") if x < x0 + 2 else C("a02a22"))
            t.put(x, 2, candy)
            t.put(x, 3, candy if x != x0 + 1 else glass)
            t.put(x, 4, mix(candy, C("000000"), 0.25))
        t.put(x0, 2, glass)
        t.put(x0, 3, C("ffffff"))
    boxes = [C("ee6c9c"), C("f6cc3a"), C("5cb85c")]
    for i, col in enumerate(boxes):
        x0 = 2 + i * 4
        for y in range(6, 10):
            for x in range(x0, x0 + 3):
                t.put(x, y, col)
            t.put(x0 + 2, y, mix(col, C("000000"), 0.3))
        for x in range(x0, x0 + 3):
            t.put(x, 6, mix(col, C("ffffff"), 0.35))
        t.put(x0 + 1, 8, C("fdfaf0"))
    sweets = [C("e0483a"), C("48b0e0"), C("f49a36")]
    for i in range(6):
        x = 2 + i * 2
        col = sweets[i % 3]
        t.put(x, 12, mix(col, C("ffffff"), 0.3))
        t.put(x, 13, col)
        t.put(x, 14, C("fdfaf0"))
    for y in range(N):
        t.put(0, y, PLK[5])
        t.put(15, y, PLK[1])
    for x in range(N):
        t.put(x, 0, PLK[5])
        t.put(x, 15, PLK[0])
    return t


def dagashi_shelf_side():
    """Refresh: the shelf's side, three upright pine boards streaked lengthwise in a lit/shaded frame."""
    t = R.Tile(N)
    grain(t, PLK, 1, 1, 14, 14, 321, 3, vertical=True)
    for y in range(1, 15):
        for x in (5, 10):
            t.put(x, y, PLK[0])
        for x in (1, 6, 11):
            t.put(x, y, PLK[4])
    bevel(t, 0, 0, 15, 15, PLK, 5, 0)
    return t


def shop_signboard():
    """Refresh: a weathered dark board with three characters cut in and painted pale, each with a one-pixel
    shadow. The model shows rows 4-11; the rest is transparent."""
    t = Sprite(N)
    grain(t, BMR, 0, 5, 15, 10, 331, 2)
    for x in range(N):
        t.put(x, 4, BMR[4])
        t.put(x, 11, BMR[0])
    for y in range(4, 12):
        t.put(0, y, BMR[4])
        t.put(15, y, BMR[0])
    glyph = ["wwwbbwbwbwwwb", "bwbbbwwwbwbwb", "wwwbbbwbbwwwb", "wbwbbwbwbbwbb"]
    for j, r in enumerate(glyph):
        for i, ch in enumerate(r):
            if ch == "w":
                t.put(2 + i, 6 + j, PAP[4])
                if r[i + 1:i + 2] != "w" and (j + 1 >= len(glyph) or glyph[j + 1][i] != "w"):
                    t.put(3 + i, 7 + j, BMR[0])
    return t


def noren():
    """Refresh: a split door curtain. Indigo cloth hanging in soft folds (each panel shaded round from its lit
    left edge), a dark hem top and bottom, a white crest on the middle panel and a white stripe on the side
    panels. The model shows rows 0-9; the slits are open. A white wave band runs along the hem."""
    t = Sprite(N)
    for (x0, x1) in ((0, 4), (6, 9), (11, 15)):
        offs = R.cylinder_bands(x1 - x0 + 1, light=0.3)
        for y in range(10):
            for i, x in enumerate(range(x0, x1 + 1)):
                t.put(x, y, IND[3 + offs[i]])
    for x in range(N):
        t.put(x, 0, IND[1])
        t.put(x, 1, IND[4])
        t.put(x, 9, IND[1])
    for y in range(3, 10):
        for x in (5, 10):
            t.put(x, y, None)
    for x in (5, 10):
        t.put(x, 2, IND[2])
    for (x, y) in [(7, 3), (8, 3), (6, 4), (9, 4), (6, 5), (9, 5), (7, 6), (8, 6)]:
        t.put(x, y, PAP[4])
    for x in range(N):                                         # a white printed wave band near the hem
        if t.get(x, 8) is not None:
            t.put(x, 8, PAP[3] if x % 4 else PAP[4])
            if x % 4 in (1, 2) and not 6 <= x <= 9:
                t.put(x, 7, PAP[4])
    return t


# ============================================================================ Quincy
def quincy_stone():
    """Refresh: big dressed blocks of Quincy white, 16 x 8 in running bond, each with a soft face of its own."""
    return ashlar(QS, 401)


def quincy_bricks():
    s = bricks(QUI, QUI[5], 4, 8, 411, pit=0.03, base=2)
    return s


def quincy_pillar():
    """Refresh: a white fluted shaft between two blue bands (dark, bright, deep), no joints."""
    t = column(QS, FLUTES, 421, joint=False)
    for y, k in ((0, 1), (1, 3), (2, 0), (13, 0), (14, 3), (15, 1)):
        for x in range(N):
            t.put(x, y, QB[k])
    return t


def quincy_pillar_top():
    """Refresh: the column end in Quincy white with a blue trim ring."""
    return column_top(QS, 431, trim=QB)


def quincy_cross_tile():
    """Refresh: the five-pointed Quincy cross inlaid in blue on a soft white tile: lit upper-left facets, deep
    lower-right ones, a pale core; a white frame lit top-left round a blue border."""
    g = [
        "................",
        "................",
        ".......hh.......",
        ".......hb.......",
        "......hbbd......",
        "......hbbd......",
        "..hhhhbbbbbbbd..",
        "...hbbbbwwbbd...",
        "....hbbwwwbd....",
        ".....hbbbbd.....",
        ".....hbbbbd.....",
        "....hbbddbbd....",
        "....hbd..hbd....",
        "...hd......hd...",
        "................",
        "................",
    ]
    t = soft(QS, 441, (3, 4, 5), (2, 4, 2))
    bevel(t, 0, 0, 15, 15, QS, 5, 1)
    bevel(t, 1, 1, 14, 14, QB, 2, 1)
    t.stamp(g, {"h": QB[3], "b": QB[2], "d": QB[0], "w": QB[4]})
    return t


# ============================================================================ Seireitei furnishings
def pine_lattice():
    """Refresh: koshi lattice. Thin pine bars on a 5 px grid, open between them: the uprights lit with crisp
    grain runs, the rails a step darker, the joints darker still, the frame edge shaded."""
    t = R.Tile(N)
    grain(t, PLK, 0, 0, 15, 15, 501, 4, vertical=True)
    s = Sprite(N)
    for y in range(N):
        for x in range(N):
            v, h = x % 5 == 0, y % 5 == 0
            if v and h:
                s.put(x, y, PLK[2])
            elif v:
                s.put(x, y, t.get(x, y))
            elif h:
                s.put(x, y, PLK[3] if (x // 2) % 3 else PLK[2])
    for i in range(N):
        s.put(15, i, PLK[1])
        s.put(i, 15, PLK[1])
    return s


def pine_lattice_edge():
    """Refresh: the lattice's edge strip, pine grain down it with a lit middle pair of columns."""
    t = R.Tile(N)
    grain(t, PLK, 0, 0, 15, 15, 511, 2, vertical=True)
    for y in range(N):
        for x in (7, 8):
            t.put(x, y, PLK[4] if x == 7 else PLK[3])
    return t


def bamboo_blind():
    """Refresh: sudare. Split-bamboo slats 2 px tall (lit top row, shaded lower row) with a dark node in each slat,
    tied by three twisted cords."""
    t = R.Tile(N)
    for y in range(N):
        slat = y // 2
        node = (slat * 5 + 2) % N
        for x in range(N):
            k = 4 if y % 2 == 0 else 1
            if x == node and slat % 2 == 0:
                k = 1
            elif x == (node + 1) % N and y % 2 == 0 and slat % 2 == 0:
                k = 5
            t.put(x, y, BMB[k])
    for x in (3, 8, 12):
        for y in range(N):
            t.put(x, y, BMR[(3, 1)[y % 2]])
    return t


def bamboo_blind_edge():
    """Refresh: the blind's edge binding, bamboo grain down it with a lit middle pair of columns."""
    t = R.Tile(N)
    grain(t, BMB, 0, 0, 15, 15, 521, 2, vertical=True)
    for y in range(N):
        t.put(7, y, BMB[4])
        t.put(8, y, BMB[3])
    return t


def hanging_scroll():
    """Refresh: a kakejiku. Indigo brocade mount with gold flecks, cream paper lit down its left edge and shaded
    down its right, one bold brushed character, a red seal, and dark rods with lit knobs. The model shows
    columns 3-12 for the scroll and columns 2-13 of rows 0 and 15 for the rods; the rest is transparent."""
    t = Sprite(N)
    for y in range(1, 15):
        for x in range(3, 13):
            t.put(x, y, IND[3] if x + y < 16 else IND[2])
    for (x, y) in ((4, 2), (7, 2), (10, 2), (4, 13), (7, 13), (10, 13)):
        t.put(x, y, C("e4c472"))
    for y in range(3, 13):
        for x in range(4, 12):
            t.put(x, y, PAP[4] if x == 4 else PAP[1] if x == 11 else PAP[3] if y > 6 else PAP[4])
    g = ["........", "...k....", ".kkkkkk.", "...k....", "..kkkk..", ".k.k..k.", "...k..k.", "..kk.kk."]
    for j, r in enumerate(g):
        for i, ch in enumerate(r):
            if ch == "k":
                t.put(4 + i, 3 + j, INK)
    t.put(5, 11, SEAL)
    t.put(5, 12, C("901a14"))
    for y in (0, 15):
        for x in range(2, 14):
            t.put(x, y, BMR[2])
        t.put(2, y, BMR[5])
        t.put(13, y, BMR[0])
    return t


def andon_paper():
    """Refresh: the paper box of the floor lamp, lit from inside: four panes glowing out from the middle in soft
    steps, palest at the centre, in a dark pine frame lit on its top-left. The model shows columns 3-12, rows
    2-11."""
    t = R.Tile(N)
    for y in range(N):
        for x in range(N):
            t.put(x, y, BMR[2])
    vals = {(x, y): -math.hypot(x - 7.5, y - 6.5) for y in range(3, 11) for x in range(4, 12)}
    R.quantise(t, vals, GLW, (0, 1, 2, 3), (3, 3, 2, 1))
    for i in range(3, 13):
        t.put(i, 2, BMR[4])
        t.put(i, 11, BMR[1])
    for i in range(2, 12):
        t.put(3, i, BMR[4])
        t.put(12, i, BMR[1])
    for y in range(3, 11):
        t.put(6, y, BMR[3])
        t.put(9, y, BMR[3])
    for x in range(4, 12):
        t.put(x, 6, BMR[3])
    return t


def andon_wood():
    """Refresh: the lamp's dark pine legs and frame, grain down the wood, a lit arris every 4 columns."""
    t = R.Tile(N)
    grain(t, BMR, 0, 0, 15, 15, 531, 2, vertical=True)
    for y in range(N):
        for x in range(0, N, 4):
            t.put(x, y, BMR[4])
    return t


def tansu_front():
    """Refresh: a red-brown chest front, three drawers. Each drawer face streaked with grain inside a lit/shaded
    lip; black iron bail handles, a lock plate on the top drawer and iron corner plates."""
    t = R.Tile(N)
    for y in range(N):
        for x in range(N):
            t.put(x, y, LQ[0])
    for k, (y0, y1) in enumerate(((1, 4), (6, 9), (11, 14))):
        grain(t, LQ, 1, y0, 14, y1, 541 + k, 3)
        bevel(t, 1, y0, 14, y1, LQ, 5, 1)
        hy = y0 + 2
        t.put(6, hy, IRD[1])
        t.put(9, hy, IRD[1])
        t.put(7, hy, IRD[4])
        t.put(8, hy, IRD[3])
        for x in (1, 14):
            t.put(x, y0, IRD[2])
            t.put(x, y1, IRD[1])
    t.put(7, 2, IRD[2])
    t.put(8, 2, IRD[1])
    return t


def tansu_side():
    """Refresh: the chest's side panel, grain down the boards inside a lit/shaded frame, and an iron carrying
    handle."""
    t = R.Tile(N)
    grain(t, LQ, 2, 2, 13, 13, 551, 3, vertical=True)
    for y in range(N):
        for x in range(N):
            if x in (0, 15) or y in (0, 15):
                t.put(x, y, LQ[0])
    bevel(t, 1, 1, 14, 14, LQ, 5, 1)
    for (x, y) in [(6, 6), (9, 6), (6, 7), (9, 7), (6, 8), (7, 8), (8, 8), (9, 8)]:
        t.put(x, y, IRD[3] if x == 6 or y == 6 else IRD[1])
    t.put(6, 5, IRD[4])
    t.put(9, 5, IRD[2])
    return t


def tansu_top():
    """Refresh: the chest's lid, boards running across with lit edges and dark seams, iron corner brackets."""
    t = R.Tile(N)
    grain(t, LQ, 1, 1, 14, 14, 561, 3)
    for y in range(1, 15):
        for x in range(1, 15):
            if y % 5 == 0:
                t.put(x, y, LQ[1])
            elif y % 5 == 1:
                t.put(x, y, LQ[4])
    for i in range(N):
        for (x, y) in ((i, 0), (0, i), (i, 15), (15, i)):
            t.put(x, y, LQ[0])
    for (x, y) in [(1, 1), (14, 1), (1, 14), (14, 14), (2, 1), (1, 2), (13, 1), (14, 2), (1, 13), (2, 14), (14, 13), (13, 14)]:
        t.put(x, y, IRD[3] if x + y < 16 else IRD[1])
    return t


def scroll_shelf():
    """Refresh: pigeonholes, three rolled scrolls in each seen end-on (lit top-left, shaded bottom-right), a
    coloured tie on the top one; lit shelf boards over dark backs."""
    ties = [C("c8281e"), C("3a6ed0"), C("3c9c4c"), C("e0a020")]
    t = R.Tile(N)
    for y in range(N):
        for x in range(N):
            cx, cy = x % 5, y % 5
            if x == 15 or y == 15:
                c = PLK[1]
            elif cy == 0:
                c = PLK[4]
            elif cx == 0:
                c = PLK[2]
            else:
                ix, iy = cx - 1, cy - 1
                end = [[PAP[4], PAP[2]], [PAP[2], PAP[0]]]
                if iy >= 2:
                    c = end[iy - 2][ix % 2]
                elif ix in (1, 2):
                    c = end[iy][ix - 1]
                    if (ix, iy) == (1, 0):
                        c = ties[(x // 5 + 2 * (y // 5)) % 4]
                else:
                    c = BMR[0]
            t.put(x, y, c)
    return t


def sake_barrel_side():
    """Refresh: a komodaru. A cask wrapped in straw matting, shaded round the barrel in soft bands, two twisted
    rope bands, and a white paper label (lit edge, shaded edge) with a red sun and brushed strokes."""
    offs = R.cylinder_bands(N, light=0.25)
    t = R.Tile(N)
    for y in range(N):
        for x in range(N):
            t.put(x, y, STR[3 + offs[x] + (0 if x % 2 else 1) - (1 if offs[x] < -1 else 0)])
    for x in range(N):
        t.put(x, 0, STR[1])
        t.put(x, 15, STR[1])
    rope(t, 1, STR)
    rope(t, 12, STR)
    for y in range(4, 12):
        for x in range(3, 13):
            t.put(x, y, PAP[4] if x == 3 or y == 4 else PAP[1] if x == 12 or y == 11 else PAP[3])
    sun = {(x, y) for y in range(5, 10) for x in range(5, 11) if (x - 7.5) ** 2 + (y - 7) ** 2 <= 5.5}
    for p in sun:
        t.put(*p, SEAL)
    t.put(6, 6, C("e8584a"))
    t.put(7, 5, C("e8584a"))
    for (x, y) in [(4, 10), (5, 10), (7, 10), (8, 10), (9, 10), (11, 10), (4, 6), (11, 7), (11, 8)]:
        t.put(x, y, INK)
    return t


def sake_barrel_top():
    """Refresh: the lid. Pale cedar boards with grain and dark seams inside a twisted straw rim, the rope's knot in
    the middle."""
    t = R.Tile(N)
    grain(t, CED, 0, 0, 15, 15, 571, 3)
    for y in range(N):
        for x in range(N):
            sq = max(abs(x - 7.5), abs(y - 7.5))
            if sq > 7:
                t.put(x, y, STR[0])
            elif sq > 6:
                t.put(x, y, STR[(5, 4, 1)[(x + y) % 3]])
            elif sq > 5:
                t.put(x, y, STR[0] if x + y > 15 else STR[1])
            elif y in (5, 10):
                t.put(x, y, CED[0])
            elif y in (6, 11):
                t.put(x, y, CED[4])
    for (x, y, k) in [(7, 7, 5), (8, 7, 3), (7, 8, 3), (8, 8, 1)]:
        t.put(x, y, STR[k])
    return t


def clay_jar_side():
    """Refresh: storage jar elevation: knob row 0, lid row 1, neck rows 2-3, shoulder rows 4-5, belly rows 6-14,
    foot row 15. Dark brown glaze shaded round the jar in soft bands (a highlight left of centre), pale ash glaze
    run down from the shoulder in drips of different lengths."""
    offs = R.cylinder_bands(N, light=0.28)
    t = R.Tile(N)
    for y in range(N):
        for x in range(N):
            k = 3 + offs[x]
            if y in (0, 1):
                k = 3 if x < 9 else 1
            elif y in (2, 3):
                k -= 1
            elif y == 4:
                k += 1
            elif y == 14:
                k -= 1
            if y == 15:
                k = 0
            t.put(x, y, GLZJ[max(0, min(5, k))])
    drips = {3: 6, 4: 8, 5: 5, 6: 9, 7: 7, 8: 10, 9: 6, 10: 8, 11: 5, 12: 7}
    for x, end in drips.items():
        for y in range(4, end + 1):
            t.put(x, y, ASHJ[3] if x < 7 else ASHJ[2])
        t.put(x, end, ASHJ[1])
        t.put(x, end + 1, GLZJ[1])
    return t


def clay_jar_top():
    """Refresh: the jar from above: a round lid with a knob in the middle, lit on its top-left, a dark groove
    where the lid sits, and the glazed shoulder round it."""
    t = R.Tile(N)
    for y in range(N):
        for x in range(N):
            d = math.hypot(x - 7.5, y - 7.5)
            lit = x + y < 15
            if d < 1.6:
                k = 5 if lit else 3
            elif d < 4.2:
                k = 4 if lit else 2
            elif d < 5.2:
                k = 0
            elif d < 7.2:
                k = 3 if lit else 2
            else:
                k = 1
            t.put(x, y, GLZJ[k])
    return t


STONES = [(1, 2, 7, 7), (10, 1, 14, 5), (7, 10, 13, 14), (1, 10, 4, 13)]   # x0, z0, x1, z1 inclusive (decor_data.py)


def stepping_stones():
    """Refresh: four flat garden stones seen from above (the model's boxes are STONES); each softly shaded from the
    top-left with a lit rim, a shaded rim and knocked-off corners; row 15 is their side."""
    s = Sprite(N)
    for i, (x0, y0, x1, y1) in enumerate(STONES):
        pts = {(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)}
        R.soft_shade(s, pts, GRN, 2, 4)
        R.rim_light(s, pts, GRN)
        R.shade_edge(s, pts, GRN)
        for (x, y) in [(x0, y0), (x1, y0), (x0, y1), (x1, y1)]:
            s.put(x, y, GRN[2])                              # knocked-off corners
        s.put(x0 + 2, y0 + 2, GRN[2])
    for x in range(N):
        s.put(x, 15, GRN[1])
    return s


# ============================================================================ module contract
BLOCKS = {name: fn for name, fn in [
    ("seireitei_bricks", seireitei_bricks), ("seireitei_pillar", seireitei_pillar),
    ("seireitei_pillar_top", seireitei_pillar_top), ("chiseled_seireitei_wall", chiseled_seireitei_wall),
    ("timbered_plaster", timbered_plaster), ("namako_wall", namako_wall),
    ("thatch", thatch), ("earthen_plaster", earthen_plaster), ("rice_bale_side", rice_bale_side),
    ("rice_bale_end", rice_bale_end), ("straw_mat", straw_mat),
    ("las_noches_bricks", las_noches_bricks), ("las_noches_pillar", las_noches_pillar),
    ("las_noches_pillar_top", las_noches_pillar_top), ("chiseled_las_noches_stone", chiseled_las_noches_stone),
    ("las_noches_tiles", las_noches_tiles), ("smooth_hueco_sandstone", smooth_hueco_sandstone),
    ("cut_hueco_sandstone", cut_hueco_sandstone), ("chiseled_hueco_sandstone", chiseled_hueco_sandstone),
    ("polished_hueco_rock", polished_hueco_rock), ("hueco_rock_bricks", hueco_rock_bricks),
    ("bone_bricks", bone_bricks), ("bone_pile", bone_pile), ("bone_pile_skull", bone_pile_skull),
    ("asphalt", asphalt), ("lined_asphalt", lined_asphalt), ("dagashi_shelf_front", dagashi_shelf_front),
    ("dagashi_shelf_side", dagashi_shelf_side), ("shop_signboard", shop_signboard), ("noren", noren),
    ("quincy_stone", quincy_stone), ("quincy_bricks", quincy_bricks), ("quincy_pillar", quincy_pillar),
    ("quincy_pillar_top", quincy_pillar_top), ("quincy_cross_tile", quincy_cross_tile),
    ("pine_lattice", pine_lattice), ("pine_lattice_edge", pine_lattice_edge), ("bamboo_blind", bamboo_blind),
    ("bamboo_blind_edge", bamboo_blind_edge), ("hanging_scroll", hanging_scroll), ("andon_paper", andon_paper),
    ("andon_wood", andon_wood), ("tansu_front", tansu_front), ("tansu_side", tansu_side), ("tansu_top", tansu_top),
    ("scroll_shelf", scroll_shelf), ("sake_barrel_side", sake_barrel_side), ("sake_barrel_top", sake_barrel_top),
    ("clay_jar_side", clay_jar_side), ("clay_jar_top", clay_jar_top), ("stepping_stones", stepping_stones),
]}
TILING = {"seireitei_bricks", "seireitei_pillar", "timbered_plaster", "namako_wall", "thatch", "earthen_plaster",
          "rice_bale_side", "straw_mat", "las_noches_bricks", "las_noches_pillar", "las_noches_tiles",
          "smooth_hueco_sandstone", "cut_hueco_sandstone", "polished_hueco_rock", "hueco_rock_bricks", "bone_bricks",
          "asphalt", "lined_asphalt", "quincy_stone", "quincy_bricks", "quincy_pillar", "pine_lattice", "bamboo_blind",
          "scroll_shelf"}


def main():
    save_module(sys.modules[__name__])
    names = list(BLOCKS)
    tiling = [n for n in names if n in TILING]
    single = [n for n in names if n not in TILING]
    contact_sheet([os.path.join(BLOCK_DIR, n + ".png") for n in tiling], os.path.join(PREVIEW_DIR, "decor_tiling.png"),
                  scale=6, cols=6, tile=2, bg=(60, 62, 70, 255))
    contact_sheet([os.path.join(BLOCK_DIR, n + ".png") for n in single], os.path.join(PREVIEW_DIR, "decor_pieces.png"),
                  scale=10, cols=7, tile=1, bg=(60, 62, 70, 255))
    print("decor textures:", len(names))


if __name__ == "__main__":
    main()
