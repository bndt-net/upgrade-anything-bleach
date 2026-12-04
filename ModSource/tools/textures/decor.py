"""Decoration and building-material textures (World lane's DecorBlocks, data by tools/decor_data.py).

    python ModSource/tools/textures/decor.py            textures + tools/preview/decor.png

Every tile is 16x16, drawn pixel by pixel in hard steps: no blur, no dithered gradients. Stone and wood are
3 to 6 flat tones with a lit top-left edge and a shaded bottom-right edge per brick, board or panel.

Tiles that must repeat seamlessly are in TILING. The other tiles are elevations for the multi-part models in
decor_data.py, which project their UVs from block coordinates (x across, 16 - y down); the comment on each
function says which rows and columns its model samples. hanging_scroll, shop_signboard and noren are also used
as the flat inventory icon, so the pixels their models never sample are left transparent.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from art3 import *  # noqa: E402,F401,F403
from art3 import T, hval, save_module, N  # noqa: E402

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
BEAM = ramp("6a5442", "54412f", "403022", "2e2218", "1e160f")                        # dark pine frame
SLATE = ramp("6a7482", "525b68", "404752", "30363f", "22262d", "16191e")
ASPH = ramp("6a6c72", "54565c", "44464c", "383a40", "2c2e33", "202125")
PAPER = ramp("fbf7ec", "f0e9d8", "e2d8c2", "cec2a8", "b0a488")
GLOW = ramp("fffbe6", "fff0b8", "fbdc84", "eebc5a")
INDIGO = ramp("6478c0", "46589e", "34427e", "262f5e", "1a2042")
PLANK = ramp("cf9a62", "b8834e", "9e6c3e", "825630", "664224", "4a2e18")             # black pine planks
LAQ = ramp("a8623a", "8a4a2a", "6e381e", "542a16", "3c1c0e", "261008")               # red-brown chest wood
IRON = ramp("5a5e68", "3c3f48", "26282e", "141519")
BAMB = ramp("e6d898", "ccba74", "ae9a56", "8a783c", "62542a", "3e3418")
GLAZE = ramp("c89868", "a87444", "86562e", "663e1e", "482a12", "2e1a0a")             # jar glaze
ASH = ramp("e8e0c4", "ccc4a0", "a8a07c")                                             # ash-glaze drips
GRAN = ramp("d4d3cc", "b8b7b0", "9e9d96", "85847d", "6c6b65", "54534e")
INK = C("1c1a1e")
SEAL = C("c8281e")
NONE = None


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


def fluted(pal, period=4, joint=True, band=None):
    """A column shaft: vertical flutes (lit left lip, flat, flat, deep groove), an optional drum joint on the last row
    and an optional (tone list) band of trim rows at the top and bottom."""
    prof = {4: (0, 1, 2, 4), 8: (0, 0, 1, 1, 2, 2, 3, 5)}[period]

    def f(x, y):
        if band and y < len(band):
            return band[y]
        if band and y >= N - len(band):
            return band[N - 1 - y]
        lvl = prof[x % period]
        if joint and y == N - 1:
            lvl += 1
        if joint and y == 0:
            lvl = max(0, lvl - 1)
        return T(pal, lvl)
    return tile(f)


def pillar_top(pal, trim=None):
    """Column end: square cap, a stepped ring and the round shaft section in the middle."""
    def f(x, y):
        sq = max(abs(x - 7.5), abs(y - 7.5))
        d2 = (x - 7.5) ** 2 + (y - 7.5) ** 2
        if sq > 7:
            return T(pal, 4) if (x == 15 or y == 15) else T(pal, 1)
        if sq > 6:
            return trim if trim else T(pal, 3)
        if d2 > 30:
            return T(pal, 2)
        if d2 > 22:
            return T(pal, 4)                                  # groove round the shaft
        if d2 > 14:
            return T(pal, 0 if (x + y) < 15 else 2)
        return T(pal, 1)
    return tile(f)


def frame(s, x0, y0, x1, y1, hi, lo):
    """1px rectangle outline: top and left in hi, bottom and right in lo."""
    s.hline(x0, x1, y0, hi)
    s.vline(x0, y0, y1, hi)
    s.hline(x0, x1, y1, lo)
    s.vline(x1, y0, y1, lo)


def speckle(pal, seed, base=2, lo=0.12, hi=0.88, lo2=0.03):
    def f(x, y):
        h = hval(x, y, seed)
        if h < lo2:
            return T(pal, base + 2)
        if h < lo:
            return T(pal, base + 1)
        if h > hi:
            return T(pal, base - 1)
        return T(pal, base)
    return tile(f)


# ============================================================================ Seireitei
def seireitei_bricks():
    return bricks(CREAM, CREAM[5], 4, 8, 101, pit=0.04, base=2)


def seireitei_pillar():
    return fluted(CREAM, 4)


def seireitei_pillar_top():
    return pillar_top(CREAM)


def chiseled_seireitei_wall():
    """A carved panel with the rhombus every Gotei division's insignia sits in, and a single bar at its heart."""
    s = speckle(CREAM, 111, base=2, lo=0.06, hi=0.94, lo2=0.0)
    frame(s, 0, 0, 15, 15, CREAM[0], CREAM[5])
    frame(s, 2, 2, 13, 13, CREAM[5], CREAM[0])
    for y in range(N):
        for x in range(N):
            d = abs(x - 7.5) + abs(y - 7.5)
            if 4.5 < d <= 5.5:
                s.put(x, y, INK)
            elif d <= 4.5:
                s.put(x, y, CREAM[0] if d > 3.5 and (x - 7.5) + (y - 7.5) < 0 else CREAM[1])
    s.hline(6, 9, 7, INK)
    s.hline(6, 9, 8, C("46424a"))
    return s


def timbered_plaster():
    """White plaster panel set in a dark pine frame: a post on the left edge and a beam along the top, so a wall of
    these reads as a grid of posts and beams."""
    def f(x, y):
        if y < 3:
            if y == 0:
                return BEAM[0]
            if y == 2:
                return BEAM[4]
            return BEAM[1] if hval(x // 3, 0, 121) > 0.4 else BEAM[2]
        if x < 2:
            return BEAM[1] if x == 0 else BEAM[3]
        if y == 3 or x == 2:
            return CREAM[5]                                   # shadow the frame throws on the plaster
        h = hval(x, y, 123)
        if h < 0.05:
            return CREAM[4]
        return CREAM[1] if h < 0.8 else CREAM[0]
    s = tile(f)
    s.put(0, 1, BEAM[4])                                      # the joint where post meets beam
    s.put(1, 1, BEAM[4])
    return s


def namako_wall():
    """Storehouse wall: dark square tiles set on the diagonal, raised white plaster beads over the joints."""
    def f(x, y):
        a, b = (x + y) % 8, (x - y) % 8
        if a == 0 or b == 0:
            return CREAM[0]
        if a == 1 or b == 1:
            return CREAM[4]                                   # the bead's shaded side
        if a == 7 or b == 7:
            return SLATE[5]
        t = hval((x + y) // 8, (x - y) // 8, 131)
        lvl = 2 if t < 0.5 else 3
        if a == 2 or b == 2:
            lvl -= 1
        return T(SLATE, lvl)
    return tile(f)


# ============================================================================ Rukongai
def thatch():
    """Bundled straw in two courses: bright cut ends under each ragged shadow line."""
    def f(x, y):
        drop = 1 if hval(x, 0, 141) > 0.55 else 0
        r = (y - drop) % 8
        strand = hval(x, (y - drop) // 8, 143)
        lvl = 2 + (1 if strand > 0.6 else 0) - (1 if strand < 0.25 else 0)
        if r == 7:
            return STRAW[6]
        if r == 6:
            return STRAW[5]
        if r == 0:
            return STRAW[0]
        if r == 1:
            lvl -= 1
        if x % 4 == 3 and r > 1:
            lvl += 1                                          # gap between bundles
        return T(STRAW, lvl)
    return tile(f)


def earthen_plaster():
    """Mud plaster with chopped straw: short pale straws and dark grit in an ochre field."""
    s = speckle(EARTH, 151, base=2, lo=0.10, hi=0.90, lo2=0.02)
    for (x, y, horiz) in [(2, 3, 1), (9, 1, 0), (12, 6, 1), (5, 9, 0), (1, 12, 1), (10, 12, 1), (14, 14, 0), (7, 5, 1)]:
        for i in range(3):
            s.put((x + (i if horiz else 0)) % N, (y + (0 if horiz else i)) % N, EARTH[0] if i < 2 else STRAW[1])
    for (x, y) in [(4, 6), (13, 2), (8, 14), (15, 10), (0, 7)]:
        s.put(x, y, EARTH[5])
    return s


def rice_bale_side():
    """Straw running along the bale, three rope bands round it."""
    def f(x, y):
        if y in (2, 7, 12):
            return STRAW[0] if x % 2 == 0 else STRAW[2]       # twisted rope, lit strand
        if y in (3, 8, 13):
            return STRAW[5] if x % 2 == 0 else STRAW[4]       # its shadow strand
        h = hval(x, 0, 161)
        lvl = 2 + (1 if h > 0.6 else 0) - (1 if h < 0.2 else 0)
        if hval(x, y, 163) < 0.06:
            lvl += 1
        return T(STRAW, lvl)
    return tile(f)


def rice_bale_end():
    """The bale's end: straw folded into square rings, tied with a rope cross."""
    def f(x, y):
        sq = int(max(abs(x - 7.5), abs(y - 7.5)))
        if x in (7, 8) or y in (7, 8):
            return STRAW[0] if (x + y) % 2 == 0 else STRAW[4]
        if sq == 7:
            return STRAW[5]
        return T(STRAW, 1 + sq % 2 * 2 + (1 if (x + y) > 15 else 0))
    return tile(f)


def straw_mat():
    """Coarse basket weave in 2x2 tufts, a darker bound edge."""
    def f(x, y):
        if x in (0, 15) or y in (0, 15):
            return STRAW[5] if (x + y) % 2 else STRAW[4]
        over = ((x // 2) + (y // 2)) % 2 == 0
        if over:
            return STRAW[1] if x % 2 == 0 else STRAW[2]       # strand running down, lit on its left
        return STRAW[2] if y % 2 == 0 else STRAW[4]           # strand running across, lit on top
    return tile(f)


# ============================================================================ Las Noches and Hueco Mundo
def las_noches_bricks():
    return bricks(LNW, LNW[5], 8, 16, 201, stagger=8, pit=0.02, base=2)


def las_noches_pillar():
    return fluted(LNW, 8)


def las_noches_pillar_top():
    return pillar_top(LNW)


def chiseled_las_noches_stone():
    """A sunk panel carrying the Hollow hole: a black ring round a void, four studs in the corners."""
    s = speckle(LNW, 211, base=1, lo=0.05, hi=1.1, lo2=0.0)
    frame(s, 0, 0, 15, 15, LNW[0], LNW[5])
    frame(s, 2, 2, 13, 13, LNW[5], LNW[0])
    for y in range(N):
        for x in range(N):
            d2 = (x - 7.5) ** 2 + (y - 7.5) ** 2
            if d2 <= 5:
                s.put(x, y, C("0c0d12"))
            elif d2 <= 13:
                s.put(x, y, IRON[2] if (x + y) < 15 else IRON[1])
            elif d2 <= 19:
                s.put(x, y, LNW[4] if (x + y) < 15 else LNW[0])
    for (x, y) in [(4, 4), (11, 4), (4, 11), (11, 11)]:
        s.put(x, y, IRON[2])
    return s


def las_noches_tiles():
    """Hall floor: white and grey squares, each with a lit and a shaded edge."""
    def f(x, y):
        dark = (x // 8 + y // 8) % 2 == 1
        rx, ry = x % 8, y % 8
        pal, b = (LNW, 4) if dark else (LNW, 1)
        if rx == 7 or ry == 7:
            return LNW[6]
        if rx == 0 or ry == 0:
            return T(pal, b - 1)
        if rx == 6 or ry == 6:
            return T(pal, b + 1)
        return T(pal, b + (1 if hval(x, y, 221) < 0.06 else 0))
    return tile(f)


def smooth_hueco_sandstone():
    """Rubbed flat: a pale field with a few short strata dashes."""
    def f(x, y):
        h = hval(x // 3, y, 231)
        if h < 0.10:
            return HSS[3]
        if h > 0.90:
            return HSS[0]
        return HSS[1] if hval(x, y, 233) > 0.08 else HSS[2]
    return tile(f)


def cut_hueco_sandstone():
    def f(x, y):
        if y in (0, 15):
            return HSS[4]
        if y in (1, 14):
            return HSS[0] if y == 1 else HSS[5]
        if y in (3, 12):
            return HSS[4] if y == 3 else HSS[0]               # a shallow groove under the top band and over the bottom
        return HSS[2] if hval(x, y, 241) > 0.1 else HSS[3]
    return tile(f)


def chiseled_hueco_sandstone():
    """Cut sandstone carved with Hueco Mundo's crescent moon."""
    s = cut_hueco_sandstone()
    for y in range(4, 12):
        for x in range(N):
            a = (x - 7.5) ** 2 + (y - 7.5) ** 2 <= 14
            b = (x - 9.5) ** 2 + (y - 6.5) ** 2 <= 10
            if a and not b:
                s.put(x, y, HSS[6])
    for y in range(4, 12):                                    # lit lower-right rim of the carving
        for x in range(N):
            if s.get(x, y) == HSS[6] and s.get(x + 1, y + 1) not in (HSS[6], None) and s.get(x + 1, y) != HSS[6]:
                s.put(x + 1, y, HSS[0])
    return s


def polished_hueco_rock():
    s = speckle(ROCK, 251, base=3, lo=0.07, hi=0.93, lo2=0.0)
    frame(s, 0, 0, 15, 15, ROCK[1], ROCK[6])
    frame(s, 1, 1, 14, 14, ROCK[2], ROCK[5])
    s.put(15, 0, ROCK[4])
    s.put(0, 15, ROCK[4])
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
    """Loose bone for the pile model: light and shade alternate by row so every 2px-thick bone has a lit top and a
    shaded underside wherever its faces land; knuckle lines at the ends."""
    def f(x, y):
        lvl = 1 if y % 2 == 0 else 3
        if x in (2, 13):
            lvl += 1
        if hval(x, y, 281) < 0.07:
            lvl += 1
        return T(BONE, lvl)
    return tile(f)


def bone_pile_skull():
    """The skull's face. The model's skull box shows columns 5-9, rows 7-11 on its front."""
    def f(x, y):
        return T(BONE, 1 if (x + y) < 16 else 2)
    s = tile(f)
    for (x, y) in [(6, 8), (6, 9), (8, 8), (8, 9)]:
        s.put(x, y, C("14110e"))
    s.put(7, 10, BONE[5])
    for x in range(5, 10):
        s.put(x, 11, BONE[0] if x % 2 else BONE[5])
        s.put(x, 7, BONE[0])
    return s


# ============================================================================ Human World
def asphalt():
    return speckle(ASPH, 301, base=3, lo=0.14, hi=0.86, lo2=0.04)


def lined_asphalt():
    """A painted road line, worn through in places."""
    s = asphalt()
    for y in range(N):
        for x in (7, 8):
            if hval(x, y, 311) > 0.12:
                s.put(x, y, C("eceae0") if x == 7 else C("cfccc0"))
    return s


def dagashi_shelf_front():
    """A sweet shop's shelves: candy jars with red lids, bright boxes, wrapped sweets."""
    g = [
        "ffffffffffffffff",
        "fddddddddddddddf",
        "fdrrrdrrrdrrrddf",
        "fdgpgdgygdgcgddf",
        "fdpgpdygydcgcddf",
        "fhhhhhhhhhhhhhhf",
        "fddddddddddddddf",
        "fdPPPPdYYYdGGGdf",
        "fdPwwPdYkkdGwGdf",
        "fdPPPPdYYYdGGGdf",
        "fhhhhhhhhhhhhhhf",
        "fddddddddddddddf",
        "fdRdCdOdRdCdOddf",
        "fdwdwdwdwdwdwddf",
        "fdwdwdwdwdwdwddf",
        "fsssssssssssssss",
    ]
    pal = {"f": PLANK[2], "h": PLANK[0], "s": PLANK[4], "d": C("2a1c12"), "r": C("d83a2e"), "g": C("d8f0f4"),
           "p": C("f078a8"), "y": C("f8d848"), "c": C("58c8e8"), "P": C("ee6c9c"), "w": C("fdfaf0"), "Y": C("f6cc3a"),
           "k": C("c8381e"), "G": C("5cb85c"), "R": C("e0483a"), "C": C("48b0e0"), "O": C("f49a36")}
    s = rows(g, pal)
    s.vline(0, 0, 15, PLANK[1])
    s.vline(15, 0, 15, PLANK[4])
    return s


def dagashi_shelf_side():
    """Board side: three upright boards in a frame."""
    def f(x, y):
        if x in (0, 15) or y in (0, 15):
            return PLANK[4] if (x == 15 or y == 15) else PLANK[1]
        if x in (5, 10):
            return PLANK[5]
        lvl = 2 + (1 if hval(x, y // 5, 321) > 0.7 else 0)
        if x in (1, 6, 11):
            lvl -= 1
        return T(PLANK, lvl)
    return tile(f)


def shop_signboard():
    """A weathered board with three brushed characters. The model shows rows 4-11; the rest is transparent."""
    g = [
        "................",
        "................",
        "................",
        "................",
        "hhhhhhhhhhhhhhhh",
        "hbbbbbbbbbbbbbbs",
        "hbwwwbbwbwbwwwbs",
        "hbbwbbbwwwbwbwbs",
        "hbwwwbbbwbbwwwbs",
        "hbwbwbbwbwbbwbbs",
        "hbbbbbbbbbbbbbbs",
        "ssssssssssssssss",
        "................",
        "................",
        "................",
        "................",
    ]
    s = rows(g, {"h": BEAM[0], "s": BEAM[4], "b": BEAM[2], "w": PAPER[0]})
    for (x, y) in [(5, 5), (9, 10), (13, 7), (2, 10)]:
        s.put(x, y, BEAM[3])
    return s


def noren():
    """A split door curtain: indigo cloth, a white crest on the middle panel. The model shows rows 0-9."""
    def f(x, y):
        if y > 9:
            return None
        if x in (5, 10) and y >= 3:
            return None                                       # the slits
        if y == 0:
            return INDIGO[0]
        if y == 9:
            return INDIGO[1]
        lvl = 2
        if x in (0, 6, 11) and y >= 3:
            lvl = 1
        if x in (4, 9, 15) and y >= 3:
            lvl = 3
        if y == 1:
            lvl = 3
        return T(INDIGO, lvl)
    s = tile(f)
    for (x, y) in [(7, 3), (8, 3), (6, 4), (9, 4), (6, 5), (9, 5), (7, 6), (8, 6)]:
        s.put(x, y, PAPER[0])
    for x in (1, 2, 3, 12, 13, 14):
        s.put(x, 7, PAPER[1])
    return s


# ============================================================================ Quincy
def quincy_stone():
    return bricks(QUI, QUI[5], 8, 16, 401, stagger=8, pit=0.0, base=2)


def quincy_bricks():
    s = bricks(QUI, QUI[5], 4, 8, 411, pit=0.03, base=2)
    return s


def quincy_pillar():
    return fluted(QUI, 4, joint=False, band=[QBL[3], QBL[1], QBL[4]])


def quincy_pillar_top():
    return pillar_top(QUI, trim=QBL[2])


def quincy_cross_tile():
    """The five-pointed Quincy cross inlaid in blue: lit upper-left facets, deep lower-right ones."""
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
    s = speckle(QUI, 421, base=1, lo=0.05, hi=1.1, lo2=0.0)
    frame(s, 0, 0, 15, 15, QUI[0], QUI[5])
    frame(s, 1, 1, 14, 14, QBL[2], QBL[3])
    s.stamp(g, {"h": QBL[1], "b": QBL[2], "d": QBL[4], "w": QBL[0]})
    return s


# ============================================================================ Seireitei furnishings
def pine_lattice():
    """Koshi lattice: thin bars on a 5px grid, open between them."""
    def f(x, y):
        v, h = x % 5 == 0, y % 5 == 0
        if not (v or h):
            return None
        if v and h:
            return PLANK[3]
        return PLANK[1] if v else PLANK[2]
    s = tile(f)
    for i in range(N):
        s.put(15, i, PLANK[4])
        s.put(i, 15, PLANK[4])
    return s


def pine_lattice_edge():
    return tile(lambda x, y: PLANK[2] if x in (7, 8) else PLANK[3])


def bamboo_blind():
    """Sudare: split-bamboo slats tied by three cords."""
    def f(x, y):
        if x in (3, 8, 12):
            return BAMB[5] if y % 2 else BAMB[4]
        if y % 2 == 0:
            return BAMB[1] if hval(x // 4, y, 501) > 0.3 else BAMB[0]
        return BAMB[3]
    s = tile(f)
    s.hline(0, 15, 0, BAMB[4])
    s.hline(0, 15, 15, BAMB[5])
    return s


def bamboo_blind_edge():
    return tile(lambda x, y: BAMB[2] if x in (7, 8) else BAMB[4])


def hanging_scroll():
    """A kakejiku: brocade mount, cream paper, one bold brushed character and a red seal. The model shows columns
    3-12 for the scroll and columns 2-13 of rows 0 and 15 for the rods; the rest is transparent."""
    g = [
        "..rrrrrrrrrrrr..",
        "...bbbbbbbbbb...",
        "...bgbbgbbgbb...",
        "...bppppppppb...",
        "...bpppkppppb...",
        "...bpkkkkkkpb...",
        "...bpppkppppb...",
        "...bppkkkkppb...",
        "...bpkpkppkpb...",
        "...bpppkppkpb...",
        "...bppkkpkkpb...",
        "...bpsppppppb...",
        "...bppppppppb...",
        "...bgbbgbbgbb...",
        "...bbbbbbbbbb...",
        "..rrrrrrrrrrrr..",
    ]
    s = rows(g, {"r": BEAM[2], "b": INDIGO[2], "g": C("e4c472"), "p": PAPER[0], "k": INK, "s": SEAL})
    s.put(2, 0, BEAM[0])
    s.put(2, 15, BEAM[0])
    s.put(13, 0, BEAM[4])
    s.put(13, 15, BEAM[4])
    for y in range(3, 13):
        s.put(11, y, PAPER[2])                                # the paper's shaded edge
    return s


def andon_paper():
    """Paper box of the floor lamp, lit from inside. The model shows columns 3-12, rows 2-11."""
    def f(x, y):
        if x in (3, 12) or y in (2, 11):
            return BEAM[2]
        if x in (6, 9) or y == 6:
            return BEAM[1]
        if 3 < x < 12 and 2 < y < 11:
            d = abs(x - 7.5) + abs(y - 6.5)
            return GLOW[0] if d < 3 else (GLOW[1] if d < 5.5 else GLOW[2])
        return BEAM[2]
    return tile(f)


def andon_wood():
    def f(x, y):
        lvl = 2 + (1 if hval(x, y // 4, 511) > 0.6 else 0)
        if x % 4 == 0:
            lvl -= 1
        return T(BEAM, lvl)
    return tile(f)


def tansu_front():
    """Three drawers with black iron bail handles, corner plates and a lock plate."""
    g = [
        "DDDDDDDDDDDDDDDD",
        "DihhhhhhhhhhhhiD",
        "DhmmmmmiimmmmmlD",
        "DhmmmmiooimmmmlD",
        "DilllllllllllliD",
        "DDDDDDDDDDDDDDDD",
        "DihhhhhhhhhhhhiD",
        "DhmmmmmmmmmmmmlD",
        "DhmmmmiooimmmmlD",
        "DilllllllllllliD",
        "DDDDDDDDDDDDDDDD",
        "DihhhhhhhhhhhhiD",
        "DhmmmmiooimmmmlD",
        "DhmmmmmmmmmmmmlD",
        "DilllllllllllliD",
        "DDDDDDDDDDDDDDDD",
    ]
    pal = {"D": LAQ[5], "h": LAQ[0], "m": LAQ[2], "l": LAQ[4], "i": IRON[2], "o": IRON[0]}
    s = rows(g, pal)
    for (x, y) in [(3, 3), (11, 7), (4, 13), (12, 2), (9, 12)]:
        s.put(x, y, LAQ[3])                                   # grain flecks
    return s


def tansu_side():
    def f(x, y):
        if x in (0, 15) or y in (0, 15):
            return LAQ[5]
        if x == 1 or y == 1:
            return LAQ[0]
        if x == 14 or y == 14:
            return LAQ[4]
        lvl = 2 + (1 if hval(x, y // 6, 521) > 0.65 else 0)
        if x % 5 == 2:
            lvl += 1
        return T(LAQ, lvl)
    s = tile(f)
    for (x, y) in [(6, 6), (9, 6), (6, 7), (9, 7), (6, 8), (7, 8), (8, 8), (9, 8)]:
        s.put(x, y, IRON[2])                                  # carrying handle
    s.put(6, 5, IRON[0])
    s.put(9, 5, IRON[0])
    return s


def tansu_top():
    def f(x, y):
        if x in (0, 15) or y in (0, 15):
            return LAQ[5]
        lvl = 2 + (1 if hval(x // 6, y, 531) > 0.6 else 0)
        if y % 5 == 0:
            return LAQ[4]
        if y % 5 == 1:
            lvl -= 1
        return T(LAQ, lvl)
    s = tile(f)
    for (x, y) in [(1, 1), (14, 1), (1, 14), (14, 14), (2, 1), (1, 2), (13, 1), (14, 2), (1, 13), (2, 14), (14, 13), (13, 14)]:
        s.put(x, y, IRON[2])
    return s


def scroll_shelf():
    """Pigeonholes, three rolled scrolls stacked in each: cream ends, a coloured tie on the top one."""
    ties = [C("c8281e"), C("3a6ed0"), C("3c9c4c"), C("e0a020")]

    def f(x, y):
        cx, cy = x % 5, y % 5
        if x == 15 or y == 15:
            return PLANK[5]
        if cx == 0 or cy == 0:
            return PLANK[1] if cy == 0 else PLANK[3]
        ix, iy = cx - 1, cy - 1                               # 0..3 inside the hole
        if iy >= 2:                                           # two scrolls on the bottom
            return PAPER[0] if (ix % 2 == 0 and iy == 2) else (PAPER[3] if (ix % 2 == 1 and iy == 3) else PAPER[1])
        if ix in (1, 2):                                      # one on top
            if iy == 0:
                return ties[(x // 5 + 2 * (y // 5)) % 4] if ix == 1 else PAPER[0]
            return PAPER[1] if ix == 1 else PAPER[3]
        return C("20140c")
    return tile(f)


def sake_barrel_side():
    """A komodaru: a cask wrapped in straw matting and rope, a white label with a red sun and brushed strokes."""
    def f(x, y):
        if y in (0, 15):
            return STRAW[5]
        if y in (2, 12):
            return STRAW[0] if x % 2 == 0 else STRAW[2]
        if y in (3, 13):
            return STRAW[5] if x % 2 == 0 else STRAW[4]
        lvl = 1 + (1 if x % 2 else 0)
        if x in (1, 2):
            lvl -= 1
        if x in (13, 14):
            lvl += 2
        return T(STRAW, lvl)
    s = tile(f)
    for y in range(5, 11):
        for x in range(4, 12):
            s.put(x, y, PAPER[0] if x < 11 and y < 10 else PAPER[2])
    for (x, y) in [(7, 5), (8, 5), (6, 6), (7, 6), (8, 6), (9, 6), (6, 7), (7, 7), (8, 7), (9, 7), (7, 8), (8, 8)]:
        s.put(x, y, SEAL)
    for (x, y) in [(5, 9), (6, 9), (8, 9), (9, 9), (10, 9), (5, 6), (10, 7)]:
        s.put(x, y, INK)
    return s


def sake_barrel_top():
    """The lid: pale boards inside the straw rim, the rope's knot in the middle."""
    def f(x, y):
        sq = max(abs(x - 7.5), abs(y - 7.5))
        if sq > 7:
            return STRAW[5]
        if sq > 6:
            return STRAW[1] if (x + y) % 2 == 0 else STRAW[3]
        if sq > 5:
            return STRAW[5]
        if y in (5, 10):
            return PLANK[3]
        return PLANK[0] if hval(x // 3, y, 541) > 0.3 else PLANK[1]
    s = tile(f)
    for (x, y) in [(7, 7), (8, 7), (7, 8), (8, 8)]:
        s.put(x, y, STRAW[0] if (x + y) % 2 == 0 else STRAW[3])
    return s


def clay_jar_side():
    """Storage jar elevation: knob row 0, lid row 1, neck rows 2-3, shoulder rows 4-5, belly rows 6-14, foot row 15.
    Dark brown glaze, pale ash glaze run down from the shoulder."""
    def f(x, y):
        if y <= 1:
            return GLAZE[1] if x < 9 else GLAZE[3]
        if y <= 3:
            return GLAZE[4] if y == 3 else (GLAZE[2] if x < 9 else GLAZE[4])
        lvl = 3
        if x <= 5:
            lvl = 2
        if x == 4 and 6 <= y <= 11:
            lvl = 0                                           # the highlight down the lit side
        if x >= 11:
            lvl = 4
        if y == 14:
            lvl += 1
        if y == 15:
            return GLAZE[5]
        return T(GLAZE, lvl)
    s = tile(f)
    drips = {3: 6, 4: 8, 5: 5, 6: 9, 7: 7, 8: 10, 9: 6, 10: 8, 11: 5, 12: 7}
    for x, end in drips.items():
        for y in range(4, end + 1):
            s.put(x, y, ASH[0] if x < 7 else (ASH[1] if y < end else ASH[2]))
        s.put(x, end, ASH[2])
    return s


def clay_jar_top():
    def f(x, y):
        sq = int(max(abs(x - 7.5), abs(y - 7.5)))
        if sq <= 1:
            return GLAZE[1]
        return T(GLAZE, 2 + sq % 2 + (1 if (x + y) > 15 else 0))
    return tile(f)


STONES = [(1, 2, 7, 7), (10, 1, 14, 5), (7, 10, 13, 14), (1, 10, 4, 13)]   # x0, z0, x1, z1 inclusive (decor_data.py)


def stepping_stones():
    """Four flat garden stones seen from above (the model's boxes are STONES); row 15 is their side."""
    s = Sprite(N)
    for i, (x0, y0, x1, y1) in enumerate(STONES):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                lvl = 2
                if x == x0 or y == y0:
                    lvl = 0
                elif x == x1 or y == y1:
                    lvl = 4
                elif hval(x, y, 551 + i) < 0.18:
                    lvl = 3
                elif hval(x, y, 561 + i) > 0.88:
                    lvl = 1
                s.put(x, y, T(GRAN, lvl))
        for (x, y) in [(x0, y0), (x1, y0), (x0, y1), (x1, y1)]:
            s.put(x, y, GRAN[3])                              # knocked-off corners
    s.hline(0, 15, 15, GRAN[4])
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
