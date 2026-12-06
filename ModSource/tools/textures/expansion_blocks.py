"""Expansion blocks (owner request 2026-12: twenty new building blocks, new trees, five decorations).

    python ModSource/tools/textures/expansion_blocks.py     textures + tools/preview/expansion_blocks.png

All tiles are 16x16, drawn pixel by pixel with hard edges: 3-6 tone ramps per material, light from the top-left.
Full blocks are opaque and tile both ways. Leaves and saplings use alpha 0 gaps (cutout). Leaves are painted in
their real colours (not biome tinted).

weathered_plaster and weathered_plaster_patched are random variants of one block (mostly the plain one); the
patch sits wholly inside its tile. Item: soul_king_crystal (16x16 icon, dark outline).

Decoration sheets (sampled by element models; any sub-rectangle reads as the material, except where noted):
    taiko_drum_head       the whole tile is the drumhead disc (corners are the dark body rim)
    taiko_drum_body       rows 0-2 hide wrap + brass tacks, 3-5 staves, 6-9 red lacquer band, 10-12 staves,
                          13-15 hide wrap + tacks (stack-free: one tile is the drum's full height)
    incense_burner        rows 0-1 gold rim, 2-6 pierced lid, 7 gold rim, 8-15 bronze body
    sword_rack_wood       black lacquer, gold lines on rows 2 and 13 (rows 4-11 are plain lacquer)
    sword_rack_blade      a sword along rows 4-11 (blade rows 6-9), transparent elsewhere: pommel x0, hilt
                          x1-4, tsuba x5, habaki x6, blade x7-15
    shishi_odoshi_bamboo  columns 0-11 the culm side (nodes on rows 4 and 12); x12-15 y0-3 the pale cut end;
                          x12-15 y4-15 a thin culm for spouts and pins
    byobu_screen_front    one painted gold panel with a 1px black lacquer frame
    byobu_screen_back     dark blue-grey paper over a lattice, same frame
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from art3 import *  # noqa: E402,F401,F403
from art3 import T, hval, N, BLOCK_DIR, ITEM_DIR  # noqa: E402
from pixlib import PREVIEW_DIR  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402
import refresh as R  # noqa: E402  (texture refresh helpers, see STYLE.md)

# ============================================================================ palettes (0 light .. n deep)
GRAN = ramp("dcdad2", "c2c0b8", "a8a69e", "8e8c85", "75736d", "5c5a55", "43423e")      # grey granite
GRANW = ramp("e2dace", "c8bfb1", "aea495", "938a7b", "797064", "5f574d", "45403a")     # warm granite
GRANC = ramp("d6dade", "babfc6", "a0a6ae", "878d95", "6f747c", "575c63", "41454b")     # cool granite
JOINT = ramp("4c4b46", "363531", "262522")
MOSS = ramp("93ad5a", "6a8a3e", "4a6a2c", "33501f")
RGREY = ramp("d2d2ce", "b2b2ae", "92928e", "747470", "585856", "3e3e3c")
RBLUE = ramp("c2ccd6", "9eaaba", "7e8c9e", "627082", "4a5666", "343e4c")
RBRWN = ramp("d6bc9c", "b49a7a", "94795c", "765e46", "584534", "3c2f24")
MORT = ramp("ece6d6", "dcd4c0", "c8bea8", "aaa08a")
PLAS = ramp("fdfbf6", "f2eee4", "e3ddd0", "cdc5b4", "a39a88", "7a7262")
STAIN = ramp("e0d6bc", "cbbf9f")
MUD = ramp("9a7650", "7e5e3e", "62462c", "48321e", "30200f")
LATH = ramp("dcc088", "c0a066", "9a7c48", "765c32")
VER = ramp("ffc09a", "f77650", "de4a2c", "bc341f", "8e2416", "5c160e")                 # shu vermilion
BLK = ramp("6c6672", "4a4650", "302d36", "201e24", "141317", "0a090c")                 # black lacquer
WARM = ramp("6a4a3e", "4a342c")                                                         # warm lacquer sheen
GLD = ramp("fff6c0", "fadc66", "e8b83c", "c8962a", "9a6e1c", "62420e")
PALE = ramp("f6e2be", "e8cc9e", "d2b27e", "b69462", "927248")                          # pale hinoki end grain
MRB = ramp("ffffff", "f6f4ef", "e9e6df", "d6d2c9", "bdb8ae")
CEDB = ramp("c88e6a", "a86e4e", "8a543c", "6c3e2c", "4e2c20", "331b13")                # sugi bark
CEDH = ramp("eaa888", "d48c6e", "b87052", "985840", "74402e")                          # sugi heartwood
CEDS = ramp("f6e0c4", "e8caa8", "d2b08c")                                               # sugi sapwood
CEDP = ramp("f4d2b6", "e4b89a", "d09e80", "b48266", "92644c", "6a4434")                # cedar planks
CEDL = ramp("8cbca2", "66a288", "4a8470", "356a5a", "254e44", "17342e")                # sugi needles
MGRY = ramp("bcbeb6", "a2a49c", "8a8c84", "72746c", "5a5c56", "42443f")                # maple bark
MAPW = ramp("f2e0c2", "e2caa6", "cdb08a", "b0926c", "8c7050")                          # maple wood
RED = ramp("ff8a64", "ec4a2e", "c82622", "9a1826", "68101c")
CRIM = ramp("f0587a", "c8264a", "9a1636", "6a0c24", "460818")
ORNG = ramp("ffcc6a", "fa9a34", "e0701e", "b04e16", "7a3410")
GINK = ramp("fff6a6", "fade52", "eabe2a", "c8981a", "906812")
LIME = ramp("eef49a", "cce060", "a6c43c", "7c9a2c", "56701e")
TWIG = ramp("8a6a50", "6a4e3a", "4c3628", "30221a")
HIDE = ramp("fdf6e2", "f2e5c6", "e0cca6", "c4ae84", "9a8360")
KEYA = ramp("c88e5a", "a87040", "88562e", "684020", "4a2c14")                          # keyaki staves
IRON = ramp("9a9ca6", "6a6c76", "3e4048", "222328")
BRZ = ramp("b49462", "92724a", "725534", "553e26", "3a2a1a", "241a10")                 # dark bronze
VERD = ramp("9ad6b4", "6cb494", "4a9078", "33705c")                                    # verdigris
BAMB = ramp("dcee98", "b2d464", "88b444", "629232", "446c24", "2a4818")
CUT = ramp("faf0cc", "eadca8", "ccb882", "a08c5c")
PAPB = ramp("74808e", "626d7a", "525c68", "444c57", "353c45")
INKP = ramp("3e5a40", "2a4230", "1a2a20", "14181a")                                     # painted pine ink


# ============================================================================ helpers
def vnoise(x, y, seed, cx=4, cy=4, period=16):
    """Tileable value noise 0..1 on a lattice of cx by cy pixel cells."""
    nx, ny = period // cx, period // cy
    gx, gy = x / cx, y / cy
    i0, j0 = int(math.floor(gx)), int(math.floor(gy))
    fx, fy = gx - i0, gy - j0
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)

    def h(i, j):
        return hval(i % nx, j % ny, seed)
    a = h(i0, j0) + (h(i0 + 1, j0) - h(i0, j0)) * fx
    b = h(i0, j0 + 1) + (h(i0 + 1, j0 + 1) - h(i0, j0 + 1)) * fx
    return a + (b - a) * fy


def tile(fn):
    s = Sprite(N)
    for y in range(N):
        for x in range(N):
            c = fn(x, y)
            if c is not None:
                s.put(x, y, c)
    return s


def wd(a, b, n=N):
    """Signed wrapped difference a-b in -n/2..n/2."""
    return ((a - b + n / 2) % n) - n / 2


def wrap_line(s, pts, c):
    out = []
    for i in range(len(pts) - 1):
        for (x, y) in line_pts(*pts[i], *pts[i + 1]):
            p = (x % N, y % N)
            s.put(p[0], p[1], c)
            out.append(p)
    return out


def squircle(x, y):
    dx, dy = x - 7.5, y - 7.5
    return 0.5 * max(abs(dx), abs(dy)) + 0.5 * math.hypot(dx, dy)


# ============================================================================ building blocks
STONES = [  # (cx, cy, weight, ramp, base tone)
    (3.5, 3.5, 1.4, GRAN, 2.0),
    (11.0, 2.0, 0.5, GRANW, 2.5),
    (8.5, 9.0, 1.7, GRANC, 2.1),
    (15.0, 11.0, 0.3, GRAN, 2.9),
    (2.5, 12.0, 0.8, GRANW, 1.8),
    (9.5, 15.0, -0.6, GRAN, 2.6),
]


def ishidatami():
    """Refresh (soft style): irregular granite flagstones (power-diagram cells, so the stones differ in size and
    tint: grey, warm and cool granite) with dark 1px joints. Each stone is a soft blotchy face over close
    shades of its own ramp, lit along its top-left edge and shaded along its bottom-right; moss in two joints."""
    owner = {}
    for y in range(N):
        for x in range(N):
            best, bi = 1e9, 0
            for i, (cx, cy, w, _, _) in enumerate(STONES):
                d = math.hypot(wd(x + 0.5, cx), wd(y + 0.5, cy)) - w
                if d < best:
                    best, bi = d, i
            owner[(x, y)] = bi
    joint = {(x, y) for y in range(N) for x in range(N)
             if owner[((x + 1) % N, y)] != owner[(x, y)] or owner[(x, (y + 1) % N)] != owner[(x, y)]}
    ramps = {id(GRAN): GRAN_S, id(GRANW): GRANW_S, id(GRANC): GRANC_S}
    fld = R.field(17, N)
    s = R.Tile(N)
    for y in range(N):
        for x in range(N):
            if (x, y) in joint:
                s.put(x, y, JOINT_S[0] if ((x, (y - 1) % N) not in joint) else JOINT_S[1])
                continue
            _, _, _, m, base = STONES[owner[(x, y)]]
            r = ramps[id(m)]
            k = (3 if base < 2.2 else 2) + (1 if fld[(x, y)] > 0.62 else -1 if fld[(x, y)] < 0.3 else 0)
            if ((x - 1) % N, y) in joint or (x, (y - 1) % N) in joint:
                k = 5
            elif ((x + 1) % N, y) in joint or (x, (y + 1) % N) in joint:
                k = 1
            s.put(x, y, r[max(0, min(5, k))])
    for (mx, my) in [(6.0, 6.5), (13.0, 13.5)]:
        for (x, y) in joint:
            d = math.hypot(wd(x, mx), wd(y, my))
            if d < 2.3:
                s.put(x, y, MOSS_S[2] if (x + y) % 2 else MOSS_S[3])
            elif d < 3.2 and (x * 3 + y) % 4 == 0:
                s.put(x, y, MOSS_S[1])
    return s


COBBLES = [  # (cx, cy, rx, ry, ramp)
    (3.5, 3.0, 3.3, 2.6, RGREY),
    (11.0, 2.5, 3.6, 2.5, RBLUE),
    (7.0, 8.5, 3.0, 2.6, RBRWN),
    (14.5, 8.5, 2.6, 3.0, RGREY),
    (1.5, 9.0, 1.6, 2.2, RBLUE),
    (3.0, 13.5, 2.8, 2.3, RBLUE),
    (10.5, 13.5, 3.4, 2.5, RGREY),
    (15.0, 14.5, 1.3, 1.6, RBRWN),
]


GRAN_S = R.soft_ramp("a8a69e", 6, spread=0.30, hue=0.02, sat=0.03, at=3)
GRANW_S = R.soft_ramp("aea495", 6, spread=0.30, hue=0.03, sat=0.04, at=3)
GRANC_S = R.soft_ramp("a0a6ae", 6, spread=0.30, hue=0.02, sat=0.03, at=3)
JOINT_S = (C("2c2b27"), C("3a3935"))
MOSS_S = R.soft_ramp("6a8a3e", 4, spread=0.4, at=2)
COBBLE_S = {}
MORT_S = R.soft_ramp("d8d0bc", 4, spread=0.14, hue=0.02, sat=0.03, at=2)


def river_stone():
    """Refresh (soft style): rounded river cobbles (grey, blue-grey, one or two brown) set in pale lime mortar;
    each a dome lit from the top-left in soft quantised steps with a darker rim and one glint, casting a crisp
    shadow into the mortar below-right."""
    if not COBBLE_S:
        for m in (RGREY, RBLUE, RBRWN):
            COBBLE_S[id(m)] = R.soft_ramp(m[2], 6, spread=0.42, hue=0.02, sat=0.04, at=3)
    owner = {}
    for k, (cx, cy, rx, ry, _) in enumerate(COBBLES):
        for y in range(N):
            for x in range(N):
                if (x, y) in owner:
                    continue
                u, v = wd(x + 0.5, cx) / rx, wd(y + 0.5, cy) / ry
                if u * u + v * v <= 1.0:
                    owner[(x, y)] = k
    for (x, y), k in list(owner.items()):
        for dx, dy in N4:
            o = owner.get(((x + dx) % N, (y + dy) % N))
            if o is not None and o != k and o < k:
                owner.pop((x, y), None)
                break
    lx, ly, lz = -0.52, -0.6, 0.6
    s = R.Tile(N)
    for y in range(N):
        for x in range(N):
            k = owner.get((x, y))
            if k is None:
                shadow = owner.get(((x - 1) % N, y)) is not None or owner.get((x, (y - 1) % N)) is not None
                s.put(x, y, MORT_S[0] if shadow else MORT_S[2] if (x * 5 + y * 3) % 11 else MORT_S[3])
                continue
            cx, cy, rx, ry, m = COBBLES[k]
            r = COBBLE_S[id(m)]
            u, v = wd(x + 0.5, cx) / rx, wd(y + 0.5, cy) / ry
            z = math.sqrt(max(0.0, 1 - u * u - v * v))
            d = (u * lx + v * ly + z * lz) / math.sqrt(lx * lx + ly * ly + lz * lz)
            kk = 2 + int(round(d * 2.4))
            if owner.get(((x + 1) % N, y)) != k or owner.get((x, (y + 1) % N)) != k:
                kk = min(kk, 1)
            s.put(x, y, r[max(0, min(4, kk))])
    for (cx, cy, rx, ry, m) in COBBLES:
        s.put(int(cx - rx * 0.4) % N, int(cy - ry * 0.45) % N, COBBLE_S[id(m)][5])
    return s


PLAS_S = R.soft_ramp("ece7dc", 6, spread=0.13, hue=0.02, sat=0.03, at=3)
STAIN_S = (C("d8ceb4"), C("cbbf9f"))
MUD_S = R.soft_ramp("62462c", 5, spread=0.45, at=2)
LATH_S = R.soft_ramp("c0a066", 4, spread=0.35, at=2)


def _plaster():
    """White plaster, weathered: soft grey-cream blotches over four close shades, two rain stains running down
    over the tile edge (a crisp stain line with a paler tail) and two fine hairline cracks, low in contrast so
    a wall of it shows no obvious repeat."""
    s = R.soft_tile(PLAS_S, 51, shades=(2, 3, 4, 5), weights=(1, 4, 4, 1))
    for (sx, y0, ln) in [(4, 12, 9), (5, 14, 4), (13, 2, 6)]:
        for i in range(ln):
            y = (y0 + i) % N
            s.put(sx, y, STAIN_S[1] if i < ln - 3 else STAIN_S[0])
    for pts in ([(14, 12), (15, 14), (17, 15), (18, 18)], [(8, 3), (9, 5), (8, 7), (9, 8)], [(9, 5), (11, 6)]):
        cr = wrap_line(Sprite(N), pts, PLAS_S[0])
        for i, (x, y) in enumerate(cr):
            s.put(x, y, PLAS_S[1] if i in (0, len(cr) - 1) else PLAS_S[0])
    return s


def weathered_plaster():
    return _plaster()


def weathered_plaster_patched():
    """Refresh (soft style): the same plaster with a patch fallen away inside the tile (it never crosses an edge)
    showing brown clay and bamboo lath: the lath lit on top, the clay in shadow under the broken lip, the lip
    lit where it faces the light; cracks spreading from the break. A random variant of weathered_plaster."""
    s = _plaster()
    raw = poly_set([(4, 7), (6, 6), (10, 6), (12, 8), (11, 11), (8, 12), (5, 12), (3, 10)], N, N)
    hole = {(x % N, y % N) for (x, y) in raw}

    def inh(x, y):
        return (x % N, y % N) in hole
    for (x, y) in hole:
        c = MUD_S[2] if (x + y) % 5 else MUD_S[1]
        if y in (8, 11):
            c = LATH_S[3]
        elif y in (9, 12):
            c = LATH_S[1]
        if x == 7 and y not in (8, 11):
            c = LATH_S[2]
        elif x == 8 and y not in (8, 11):
            c = LATH_S[0]
        if not inh(x - 1, y) or not inh(x, y - 1):
            c = MUD_S[0]
        s.put(x, y, c)
    for (x, y) in hole:
        for dx, dy in ((1, 0), (0, 1)):
            if not inh(x + dx, y + dy):
                s.put((x + dx) % N, (y + dy) % N, PLAS_S[5])
        for dx, dy in ((-1, 0), (0, -1)):
            if not inh(x + dx, y + dy):
                s.put((x + dx) % N, (y + dy) % N, PLAS_S[1])
    for (x, y) in [(2, 11), (1, 12), (13, 7), (14, 6), (11, 13), (12, 14)]:
        if not inh(x, y):
            s.put(x, y, PLAS_S[0])
    return s


VER_S = R.soft_ramp("de4a2c", 6, spread=0.40, hue=0.02, sat=0.05, at=3)
BLK_S = R.soft_ramp("2a2830", 6, spread=0.55, hue=0.02, sat=0.04, at=3)
GLD_S = R.soft_ramp("e0b03a", 6, spread=0.45, hue=0.03, sat=0.06, at=3)
WARM_S = (C("6a4a3e"), C("4e382e"))


def _long_boards(s, joints):
    """Close the butt joints of some boards ((board, joint x) pairs from R.planks) so the boards run the whole
    tile: long planking, not a masonry bond."""
    for (b, j) in joints:
        for y in range(b * 4, b * 4 + 3):
            for x in (j, j + 1):
                s.put(x, y, s.get(x + 3, y))


def vermilion_planks():
    """Refresh (soft style): shu-lacquered boards (R.planks on a vermilion ramp, no nails). Only two of the four
    boards have a butt joint, so the long boards read as planking and not as masonry; a crisp two-step gloss
    streak catches the light on alternate boards."""
    s = R.planks(VER_S, 300, [5, 13, 9, 2], nails=False)
    _long_boards(s, ((1, 13), (3, 2)))
    for (b, x0, x1) in ((0, 7, 13), (2, 11, 15)):
        for x in range(x0, x1 + 1):
            s.put(x, b * 4 + 1, VER_S[5] if x0 < x < x1 else VER_S[4])
    return s


PILLAR = [4.6, 3.5, 2.6, 1.6, 0.6, 0.0, 1.0, 1.7, 2.0, 2.1, 2.3, 2.6, 3.0, 3.4, 4.0, 4.8]


PILLAR_S = [1, 4, 5, 5, 4, 4, 3, 3, 3, 3, 3, 2, 2, 2, 1, 0]


def vermilion_pillar():
    """Refresh (soft style): round lacquered red post: rounded across its width (a bright gloss band left of
    centre, darker flanks) with a faint lacquer grain (crisp lines of 3-6 px one shade down along the post); a
    black lacquer foot band (bottom 3 rows) with a thin gold line along its top."""
    s = R.Tile(N)
    for y in range(N):
        for x in range(N):
            k = PILLAR_S[x]
            if y == 13:
                s.put(x, y, GLD_S[max(1, k)])
            elif y >= 14:
                s.put(x, y, BLK_S[max(0, k - (2 if y == 15 else 1))])
            else:
                s.put(x, y, VER_S[max(0, k - (1 if y == 12 else 0))])
    for (x, y0, ln) in [(5, 1, 5), (8, 6, 4), (11, 0, 3), (6, 8, 3), (12, 7, 4), (9, 1, 3)]:
        for y in range(y0, y0 + ln):
            if y < 12:
                s.put(x, y, R.step(VER_S, s.get(x, y), -1))
    return s


PALE_S = R.soft_ramp("d2b27e", 6, spread=0.30, hue=0.03, sat=0.04, at=3)


def vermilion_pillar_top():
    """Refresh (soft style): end grain of the red post: pale hinoki rings round an off-centre pith inside a two
    pixel vermilion lacquer ring lit top-left."""
    s = R.rings(PALE_S, VER_S, center=(7.0, 8.0))
    for (x, y) in [(x, y) for y in range(N) for x in range(N)]:
        m = squircle(x, y)
        if m >= 6.0:
            lt = x + y < 15
            s.put(x, y, VER_S[(4 if lt else 2) - (1 if m >= 7.6 else 0)])
        elif m >= 5.4:
            s.put(x, y, PALE_S[0])
    return s


def black_lacquer_planks():
    """Refresh (soft style): deep black lacquer boards (R.planks on a near-black ramp, no nails, two boards unjointed) with warm brown
    reflections lying along a board each, and a faint gold line in place of the middle seam."""
    s = R.planks(BLK_S, 362, [11, 3, 14, 7], nails=False)
    _long_boards(s, ((0, 11), (2, 14)))
    for (b, a, e) in [(0, 2, 6), (1, 9, 12), (2, 4, 9), (3, 12, 15)]:
        for x in range(a, e + 1):
            s.put(x, b * 4 + 1, WARM_S[0] if a < x < e else WARM_S[1])
    for x in range(N):
        s.put(x, 7, GLD_S[2] if x % 3 else GLD_S[1])
    return s


MRB_S = R.soft_ramp("eceae4", 6, spread=0.12, hue=0.02, sat=0.03, at=3)


def soul_king_marble():
    """Refresh (soft style): white Royal Palace marble: soft grey clouding over four close shades and thin gold
    veins that wrap (a gold line, lit at intervals, with a hair of shadow under it), a faint grey vein."""
    s = R.soft_tile(MRB_S, 91, shades=(2, 3, 4, 5), weights=(1, 3, 5, 3))
    wrap_line(s, [(1, 0), (2, 3), (1, 6), (3, 9)], MRB_S[1])
    main = wrap_line(s, [(0, 13), (2, 13), (5, 11), (7, 8), (9, 7), (11, 4), (14, 3), (16, -3)], GLD_S[3])
    wrap_line(s, [(4, 1), (6, 2), (7, 4)], GLD_S[2])
    branch = wrap_line(s, [(8, 8), (9, 10), (11, 11)], GLD_S[3])
    for i, (x, y) in enumerate(main + branch):
        if i % 4 == 1:
            s.put(x, y, GLD_S[5])
        q = ((x + 1) % N, (y + 1) % N)
        if s.get(*q) not in (GLD_S[3], GLD_S[5]):
            s.put(q[0], q[1], MRB_S[1])
    return s


def gold_leaf_trim():
    """Refresh (soft style): gold-leafed beam face: two rows of overlapping leaf squares (each its own tone, lit
    along the top, a darker overlap line on the right; the row boundary jogs by a pixel), darker gold border
    bands top and bottom and a few bright crinkles."""
    rows = [(2, [0, 5, 11], [7, 8, 7]), (None, [3, 8, 14], [13, 13, 13])]
    tones = [[3, 4, 3], [4, 3, 3]]

    def which(starts, x):
        for k in range(len(starts) - 1, -1, -1):
            if (x - starts[0]) % N >= (starts[k] - starts[0]) % N:
                return k
        return 0
    s = R.Tile(N)
    for y in range(N):
        for x in range(N):
            if y in (0, 15):
                s.put(x, y, GLD_S[1] if y == 0 else GLD_S[0])
                continue
            if y == 1:
                s.put(x, y, GLD_S[4] if x % 4 == 0 else GLD_S[3])
                continue
            if y == 14:
                s.put(x, y, GLD_S[1])
                continue
            ka = which(rows[0][1], x)
            bottom_a = rows[0][2][ka]
            if y <= bottom_a:
                ri, k, y0, y1 = 0, ka, 2, bottom_a
            else:
                ri, k, y1 = 1, which(rows[1][1], x), 13
                y0 = bottom_a + 1
            starts = rows[ri][1]
            lvl = tones[ri][k]
            if y == y0:
                lvl += 1
            if (x + 1) % N == starts[(k + 1) % 3] % N:
                lvl -= 1
            if y == y1:
                lvl -= 1
            s.put(x, y, GLD_S[max(0, min(5, lvl))])
    for (x, y) in [(2, 4), (3, 5), (9, 10), (10, 11), (13, 4)]:
        s.put(x, y, GLD_S[5])
    return s


# ============================================================================ trees
CEDAR_EDGES = [0.0, 3.0, 5.5, 8.0, 11.0, 13.5]
CEDAR_TONE = [1.7, 2.3, 1.9, 2.6, 1.6, 2.1]


CEDB_S = R.soft_ramp("8a543c", 6, spread=0.45, hue=0.03, sat=0.05, at=3)
CEDH_S = R.soft_ramp("b87052", 6, spread=0.32, hue=0.03, sat=0.05, at=3)
CEDP_S = R.soft_ramp("d09e80", 6, spread=0.30, hue=0.03, sat=0.05, at=3)
CEDL_S = R.soft_ramp("4a8470", 6, spread=0.55, hue=0.02, sat=0.05, at=2)


def cedar_log():
    """Refresh (soft style): sugi bark: long narrow reddish-brown fibrous strips (R.bark_plates with five
    fissures, so the strips are thinner and redder than the black pine's plates), a few grey weathered
    flakes."""
    s = R.bark_plates(CEDB_S, 101, fissures=(0, 3, 6, 10, 13), wave=0.9)
    for (x, y) in [(2, 4), (8, 11), (14, 6)]:
        while s.get(x, y) == CEDB_S[0]:
            x += 1
        s.put(x, y, C("a49284"))
        s.put(x, y + 1, C("8a7a6c"))
    return s


def cedar_log_top():
    """Refresh (soft style): sugi end grain: red-brown heartwood rings, a pale sapwood band and the bark rim."""
    s = R.rings(CEDH_S, CEDB_S, center=(8.0, 7.5), late=(2, 4), heart=4)
    for y in range(1, 15):
        for x in range(1, 15):
            if 5.6 <= squircle(x, y) < 6.6:
                s.put(x, y, CEDP_S[5] if x + y < 15 else CEDP_S[4])
    return s


def cedar_planks():
    """Refresh (soft style): warm pinkish-tan sugi boards (R.planks, no nails: distinct from the orange pine and
    grey-brown rukon planks), two of the four boards running the full tile, with a darker heart streak along two
    boards."""
    s = R.planks(CEDP_S, 504, [6, 13, 2, 9], nails=False)
    _long_boards(s, ((0, 6), (2, 2)))
    for b in (1, 3):
        for i in range(4, 10):
            x = (i + b * 7) % N
            if s.get(x, b * 4 + 2) != CEDP_S[0]:
                s.put(x, b * 4 + 2, CEDP_S[1])
    return s


CEDAR_CLUMPS = [(3, 3, 0.3), (11, 2, 1.2), (7, 8, 2.1), (15, 8, 0.8), (2, 11, 1.7), (11, 13, 2.6),
                (6, 15, 0.5), (14, 13, 1.0)]


def cedar_leaves():
    """Refresh (soft style), cutout: dense sugi foliage: rounded blue-green needle clumps with many short spikes
    (R.leaf_clumps, eight points) drawn back to front, transparent gaps between them. Its own colours, not
    tinted."""
    return R.leaf_clumps(CEDL_S, 534, [
        ([(3, 3), (11, 2), (15, 9), (6, 11), (12, 14)], 3.0, (0, 2)),
        ([(7, 7), (1, 9), (13, 6), (4, 15), (9, 13)], 2.5, (2, 4)),
    ], points=8)


def cedar_sapling():
    """Refresh (soft style), cutout: a small conical sugi: a red-brown stem and five stacked needle tiers,
    each lit on its left and shaded on its right with a dark under edge."""
    s = Sprite(N)
    for y in range(9, 16):
        s.put(7, y, CEDB_S[3])
        s.put(8, y, CEDB_S[1])
    for (ty, w) in [(13, 4), (10, 3), (7, 3), (4, 2), (2, 1)]:
        for i in range(w + 1):
            for dy in (0, -1):
                y = ty + dy - (i // 2)
                s.put(7 - i, y, CEDL_S[4 if dy == -1 else 2])
                s.put(8 + i, y, CEDL_S[3 if dy == -1 else 1])
    s.put(7, 0, CEDL_S[5])
    s.put(7, 1, CEDL_S[4])
    s.put(8, 1, CEDL_S[2])
    return s


LENTICELS = [(1, 2, 3), (9, 1, 2), (5, 5, 2), (12, 6, 3), (2, 9, 2), (8, 10, 3), (13, 12, 2), (4, 14, 3),
             (11, 15, 2)]


MGRY_S = R.soft_ramp("8a8c84", 6, spread=0.32, hue=0.02, sat=0.03, at=3)
MAPW_S = R.soft_ramp("cdb08a", 6, spread=0.30, hue=0.03, sat=0.04, at=3)


def maple_log():
    """Refresh (soft style): smooth grey maple bark: soft lengthwise stripes, short horizontal lenticels (a dark
    dash with a lit pixel row above), a couple of grey-green lichen specks."""
    f1 = R.field(111, N, ((1.0, 4), (0.5, 2)))
    f2 = R.field(112, N)
    vals = {(x, y): f1[(x, 0)] + 0.3 * f2[(x, y)] for y in range(N) for x in range(N)}
    s = R.quantise(R.Tile(N), vals, MGRY_S, (2, 3, 4), (2, 5, 3))
    for (x, y, ln) in LENTICELS:
        for i in range(ln):
            s.put((x + i) % N, y, MGRY_S[0])
            s.put((x + i) % N, (y - 1) % N, MGRY_S[5])
    for (x, y) in [(7, 7), (8, 7), (14, 3), (3, 12)]:
        s.put(x, y, C("9aa88a"))
    return s


def maple_log_top():
    """Refresh (soft style): pale maple end grain: clean rings, a darker pith, the grey bark rim."""
    return R.rings(MAPW_S, MGRY_S, center=(7.5, 8.0), late=(3, 6))


def leaf(s, mask, pal, ox, oy, rot=0, flip=False, wrap=True, stem=None, base=None):
    """Paint one leaf from a mask ('#' blade, 'v' vein, 's' stem) after turning it, shading it afterwards so the
    light stays top-left whatever the turn: pal is a dark-first soft ramp; the blade is shaded softly from its
    top-left (R.soft_shade), lit along its top-left edge, one shade dark on its bottom-right edge; the vein a
    shade darker."""
    g = [list(r) for r in mask]
    if flip:
        g = [r[::-1] for r in g]
    for _ in range(rot % 4):
        g = [list(r) for r in zip(*g[::-1])]
    cells = {(i, j): ch for j, row in enumerate(g) for i, ch in enumerate(row) if ch not in ". "}
    blade = {p for p, ch in cells.items() if ch in "#v"}
    tmp = Sprite(32)
    n = len(pal)
    R.soft_shade(tmp, blade, pal, 1, n - 2)
    R.rim_light(tmp, blade, pal)
    R.shade_edge(tmp, blade, pal)
    for (i, j), ch in cells.items():
        x, y = ox + i, oy + j
        if wrap:
            x, y = x % N, y % N
        if ch == "s":
            s.put(x, y, stem)
            continue
        c = tmp.get(i, j)
        if ch == "v":
            c = R.step(pal, c, -1)
        s.put(x, y, c)


MOMIJI = [            # five-lobed Japanese maple leaf, solid so the silhouette reads; stem at the bottom
    "....#....",
    "#..###..#",
    "##.###.##",
    ".#######.",
    "#########",
    ".###v###.",
    "..##v##..",
    ".#..s..#.",
    "....s....",
]
MOMIJI_S = [
    "...#...",
    "#.###.#",
    "#######",
    ".#####.",
    "#######",
    "..#s#..",
    "...s...",
]


RED_S = R.soft_ramp("c82622", 6, spread=0.45, hue=0.03, sat=0.05, at=3)
CRIM_S = R.soft_ramp("9a1636", 6, spread=0.45, hue=0.03, sat=0.05, at=3)
ORNG_S = R.soft_ramp("e0701e", 6, spread=0.40, hue=0.03, sat=0.05, at=3)
GINK_S = R.soft_ramp("eabe2a", 6, spread=0.38, hue=0.03, sat=0.05, at=3)
LIME_S = R.soft_ramp("a6c43c", 6, spread=0.40, hue=0.03, sat=0.05, at=3)
TWIG_S = R.soft_ramp("6a4e3a", 4, spread=0.4, at=2)


def maple_leaves():
    """Refresh (soft style), cutout: momiji: five-lobed red, crimson and orange leaves lying every way, each
    softly lit from the top-left with a darker vein, gaps showing through."""
    s = Sprite(N)
    st = TWIG_S[1]
    for (m, pal, ox, oy, rot, fl) in [(MOMIJI, RED_S, 0, 0, 0, False), (MOMIJI_S, ORNG_S, 9, 0, 1, False),
                                      (MOMIJI, CRIM_S, 8, 7, 2, False), (MOMIJI_S, ORNG_S, 1, 9, 0, True),
                                      (MOMIJI_S, RED_S, 14, 4, 3, False)]:
        leaf(s, m, pal, ox, oy, rot, fl, stem=st)
    return s


def maple_sapling():
    """Refresh (soft style), cutout: a forked twig with two momiji leaves."""
    s = Sprite(N)
    for (x, y) in [(7, 15), (7, 14), (7, 13), (8, 12), (8, 11), (8, 10), (7, 9), (9, 9), (10, 8), (6, 8)]:
        s.put(x, y, TWIG_S[2])
    s.put(8, 13, TWIG_S[0])
    s.put(8, 14, TWIG_S[0])
    leaf(s, MOMIJI_S, RED_S, 3, 1, 0, False, wrap=False, stem=TWIG_S[2])
    leaf(s, MOMIJI_S, ORNG_S, 9, 2, 0, True, wrap=False, stem=TWIG_S[2])
    return s


FAN = [               # ginkgo fan with its notch and long petiole
    ".###.##.",
    "########",
    "########",
    ".######.",
    "..####..",
    "...##...",
    "...s....",
    "...s....",
]
FAN_S = [
    "##.###",
    "######",
    ".####.",
    "..##..",
    "..s...",
]


def ginkgo_leaves():
    """Refresh (soft style), cutout: fan-shaped golden ginkgo leaves at every angle, a couple still lime-green,
    each softly lit from the top-left, gaps between them."""
    s = Sprite(N)
    st = C("8a7a3a")
    for (m, pal, ox, oy, rot, fl) in [(FAN, GINK_S, 0, 0, 0, False), (FAN_S, GINK_S, 9, 0, 1, False),
                                      (FAN_S, GINK_S, 0, 13, 2, True),
                                      (FAN, GINK_S, 8, 7, 3, False), (FAN_S, LIME_S, 2, 9, 0, True),
                                      (FAN_S, GINK_S, 13, 12, 2, False), (FAN_S, GINK_S, 4, 6, 1, True),
                                      (FAN_S, LIME_S, 11, 4, 0, False)]:
        leaf(s, m, pal, ox, oy, rot, fl, stem=st)
    return s


def ginkgo_sapling():
    """Refresh (soft style), cutout: a twig with three ginkgo fans, one still lime-green."""
    s = Sprite(N)
    for y in range(8, 16):
        s.put(7, y, TWIG_S[2] if y % 4 else TWIG_S[3])
    s.put(8, 15, TWIG_S[0])
    s.put(8, 11, TWIG_S[1])
    s.put(9, 10, TWIG_S[1])
    leaf(s, FAN, GINK_S, 4, 1, 0, False, wrap=False, stem=TWIG_S[2])
    leaf(s, FAN_S, LIME_S, 10, 6, 1, False, wrap=False, stem=TWIG_S[2])
    leaf(s, FAN_S, GINK_S, 0, 6, 3, False, wrap=False, stem=TWIG_S[2])
    return s


# ============================================================================ decorations
TOMOE = [             # mitsudomoe (rows 3-12): three round heads, tails sweeping round the rim, turned so that
    "......####......",  # no head sits on top (a head-on-top layout reads as a face)
    ".....#...##.....",
    ".......#.###....",
    "....###..###....",
    "...####..###....",
    "...##.....#.....",
    "...#..###...#...",
    "....#.####.#....",
    "....#.######....",
    "........#.......",
]


HIDE_S = R.soft_ramp("e8d6b2", 6, spread=0.28, hue=0.03, sat=0.04, at=3)
KEYA_S = R.soft_ramp("88562e", 6, spread=0.40, hue=0.03, sat=0.05, at=3)
IRON_S = R.soft_ramp("4e5058", 4, spread=0.5, at=2)
BRZ_S = R.soft_ramp("725534", 6, spread=0.50, hue=0.03, sat=0.05, at=3)
VERD_S = R.soft_ramp("4a9078", 4, spread=0.4, at=2)


def taiko_drum_head():
    """Refresh (soft style): cowhide drumhead: pale cream lit softly from the top-left in quantised steps, a
    darker stretched rim ring set with iron tacks, a black mitsudomoe in the centre; corners are the dark
    lacquered body rim."""
    s = Sprite(N)
    for y in range(N):
        for x in range(N):
            d = math.hypot(x - 7.5, y - 7.5)
            lt = (x + y) < 15
            if d >= 7.7:
                s.put(x, y, BLK_S[2] if lt else BLK_S[1])
            elif d >= 6.0:
                s.put(x, y, HIDE_S[2] if d < 6.9 else HIDE_S[1])
            else:
                k = 4 - (1 if x + y > 17 else 0) + (1 if x + y < 10 else 0)
                s.put(x, y, HIDE_S[k])
    for k in range(12):
        a = math.radians(15 + 30 * k)
        s.put(int(round(7.5 + 6.6 * math.cos(a))), int(round(7.5 + 6.6 * math.sin(a))), IRON_S[1])
    s.stamp(TOMOE, {"#": C("231b1d")}, 0, 3)
    return s


def taiko_drum_body():
    """Refresh (soft style): barrel side: hide wrapped over top and bottom held by brass tacks, keyaki staves
    (each lit on its left, a dark joint on its right, shading toward the bands), a red lacquer band with a gloss
    streak (rows 0-2 hide, 3-5 staves, 6-9 band, 10-12 staves, 13-15 hide)."""
    def f(x, y):
        if y in (0, 15):
            return HIDE_S[4] if y == 0 else HIDE_S[1]
        if y in (1, 14):
            return GLD_S[4] if x % 2 == 0 else HIDE_S[3]
        if y in (2, 13):
            return GLD_S[1] if x % 2 == 0 and y == 2 else HIDE_S[1] if y == 2 else HIDE_S[3]
        if 6 <= y <= 9:
            k = {6: 4, 7: 3, 8: 3, 9: 1}[y]
            if y == 7 and 3 <= (x % 8) <= 5:
                k = 5
            return VER_S[k]
        k = x % 4
        if k == 3:
            return KEYA_S[0]
        lvl = {0: 4, 1: 3, 2: 2}[k]
        if y in (3, 10):
            lvl -= 1
        if y in (5, 12):
            lvl -= 1
        return KEYA_S[max(1, lvl)]
    return tile(f)


def incense_burner():
    """Refresh (soft style): dark bronze koro (rows 0-1 gold rim, 2-6 pierced lid, 7 gold rim, 8-15 bronze body):
    the domed lid lit at its top and darkening downward, cross-shaped holes with a lit lip, a gold band, the body
    with a raised stud band, verdigris settled in its hollows and round the foot."""
    holes = set()
    for c in range(2, 16, 4):
        cy = 4 if (c // 4) % 2 == 0 else 3
        holes.update({(c, cy - 1), (c - 1, cy), (c, cy), (c + 1, cy), (c, cy + 1)})

    def f(x, y):
        if y == 0:
            return GLD_S[5] if x % 5 == 1 else GLD_S[4]
        if y == 1:
            return GLD_S[2]
        if y == 7:
            return GLD_S[4] if x % 4 == 0 else GLD_S[3]
        if y == 8:
            return BRZ_S[0]
        if 2 <= y <= 6:
            if (x, y) in holes:
                return C("140e0a")
            if (x - 1, y) in holes or (x, y - 1) in holes:
                return BRZ_S[5]
            if y == 6 and x % 8 == 4:
                return VERD_S[1]
            return BRZ_S[{2: 4, 3: 3, 4: 3, 5: 2, 6: 2}[y]]
        if y == 9:
            return BRZ_S[4]
        if y in (11, 13):
            return BRZ_S[4] if y == 11 else BRZ_S[2]
        if y == 12:
            k = x % 4
            return BRZ_S[5] if k == 1 else BRZ_S[2] if k == 2 else VERD_S[2] if k == 3 else BRZ_S[1]
        if y == 14:
            return VERD_S[1] if x % 5 == 2 else VERD_S[0] if x % 5 == 3 else BRZ_S[2]
        if y == 15:
            return BRZ_S[1]
        return BRZ_S[3]
    return tile(f)


def sword_rack_wood():
    """Refresh (soft style): black lacquer with a thin gold line on rows 2 and 13 (each with a dark line beside
    it); rows 4-11 plain lacquer, lit at the top, with a warm sheen on row 5."""
    def f(x, y):
        if y in (2, 13):
            return GLD_S[3] if (x + y) % 5 else GLD_S[5]
        if y in (1, 14):
            return BLK_S[0]
        k = 3 if y in (0, 4) else 1 if y in (12, 15) else 2
        if y == 5 and 3 <= (x + 4) % 16 <= 9:
            return WARM_S[1] if (x + 4) % 16 in (3, 9) else WARM_S[0]
        return BLK_S[k]
    return tile(f)


STEEL_S = R.soft_ramp("a6b0c0", 6, spread=0.45, hue=0.02, sat=0.04, at=3)


def sword_rack_blade():
    """Refresh (soft style), cutout: a katana along rows 4-11: gold kashira, ito-wrapped hilt (black wrap over
    white same diamonds), gold tsuba and habaki shaded top-lit, the steel blade in soft bands (dark mune, the
    shinogi-ji, a pale hamon, a bright edge), the kissaki at x15."""
    s = Sprite(N)
    ITO, ITO_HI, SAME = C("1a1824"), C("3c3a56"), C("ece6d6")
    for y in range(6, 10):
        s.put(0, y, GLD_S[4] if y == 6 else GLD_S[1] if y == 9 else GLD_S[3])
        for x in range(1, 5):
            c = (ITO_HI if (x + y) % 2 == 0 else ITO) if y in (6, 9) else (SAME if x % 2 == 0 else ITO)
            s.put(x, y, c)
        s.put(6, y, GLD_S[5] if y == 6 else GLD_S[3] if y < 9 else GLD_S[1])
    for y in range(4, 12):
        s.put(5, y, GLD_S[5] if y == 4 else GLD_S[0] if y == 11 else GLD_S[4] if y in (5, 6) else GLD_S[2] if y in (9, 10) else GLD_S[3])
    for x in range(7, 16):
        top = 6 if x <= 13 else (7 if x == 14 else 8)
        bot = 9 if x <= 14 else 8
        for y in range(top, bot + 1):
            if y == top and x <= 13:
                c = STEEL_S[1]
            elif y == 7:
                c = STEEL_S[3]
            elif y == 9:
                c = C("ffffff") if x % 3 else STEEL_S[5]
            else:
                c = STEEL_S[5] if x % 4 in (1, 2) else STEEL_S[4]
            s.put(x, y, c)
    s.put(14, 7, STEEL_S[2])
    s.put(15, 8, STEEL_S[4])
    return s


BAMB_S = R.soft_ramp("88b444", 6, spread=0.45, hue=0.03, sat=0.05, at=3)
CUT_S = R.soft_ramp("eadca8", 4, spread=0.25, at=2)


def shishi_odoshi_bamboo():
    """Refresh (soft style): columns 0-11: green bamboo culm rounded across its width (a bright stripe left of
    centre, darker flanks), nodes on rows 4 and 12 (a lit ridge over a crisp shadow). x12-15 y0-3: the pale cut
    end round its dark hollow. x12-15 y4-15: a thin culm for spouts and pins."""
    WIDE = [1, 3, 4, 5, 5, 4, 4, 3, 3, 2, 2, 1]
    THIN = [2, 4, 3, 1]

    def f(x, y):
        if x >= 12 and y <= 3:
            dx, dy = x - 13.5, y - 1.5
            if max(abs(dx), abs(dy)) < 1:
                return BAMB_S[0]
            return CUT_S[3] if dx + dy < 0 else CUT_S[1]
        k = WIDE[x] if x < 12 else THIN[x - 12]
        if y in (4, 12):
            return BAMB_S[min(5, k + 1)]
        if y in (5, 13):
            return BAMB_S[max(0, k - 2)]
        return BAMB_S[k]
    return tile(f)


def byobu_screen_front():
    """Refresh (soft style): one gold-leaf panel: a faint leaf-square grid, a brighter cloud band lit along its top
    and shaded along its base, a painted black pine branch with needle fans (dark half-discs with lit tips);
    1px black lacquer frame."""
    s = Sprite(N)
    for y in range(N):
        for x in range(N):
            k = 3 - (1 if (x % 5 == 4 or y % 5 == 4) else 0) + (0 if (x // 5 + y // 5) % 2 else 1) * (x + y < 14)
            s.put(x, y, GLD_S[k])
    cloud = set()
    for y in range(2, 6):
        for x in range(1, 15):
            if y == 2 and (x < 3 or 8 < x < 11):
                continue
            if y == 5 and (x > 11 or x < 2):
                continue
            cloud.add((x, y))
    for (x, y) in cloud:
        c = GLD_S[5] if (x, y - 1) not in cloud else GLD_S[4]
        if (x, y + 1) not in cloud:
            c = GLD_S[2]
        s.put(x, y, c)
    branch = [(1, 13), (3, 12), (5, 12), (7, 10), (9, 9), (11, 9), (13, 8)]
    for i in range(len(branch) - 1):
        for (x, y) in line_pts(*branch[i], *branch[i + 1]):
            s.put(x, y, INKP[3])
            if y + 1 < 15:
                s.put(x, y + 1, INKP[2] if (x % 3) else INKP[3])
    s.put(8, 11, INKP[3])
    s.put(8, 12, INKP[3])
    for (cx, cy) in [(4, 10), (10, 7), (13, 6), (8, 13)]:
        for dx in range(-2, 3):
            for dy in range(-1, 1):
                if abs(dx) == 2 and dy == -1:
                    continue
                s.put(cx + dx, cy + dy, INKP[1] if dy == -1 else INKP[2])
        s.put(cx - 1, cy - 1, INKP[0])
        s.put(cx + 1, cy - 1, INKP[0])
    for i in range(N):
        for (x, y) in [(i, 0), (i, 15), (0, i), (15, i)]:
            s.put(x, y, BLK_S[3] if (x == 0 or y == 0) else BLK_S[0])
    return s


PAPB_S = R.soft_ramp("525c68", 5, spread=0.30, hue=0.02, sat=0.04, at=2)


def byobu_screen_back():
    """Refresh (soft style): plain dark blue-grey paper lit softly from the top-left of each pane, the lattice
    behind showing as darker lines with a lit pixel beside them; 1px black lacquer frame."""
    def f(x, y):
        if x in (0, 15) or y in (0, 15):
            return BLK_S[3] if (x == 0 or y == 0) else BLK_S[0]
        if x in (5, 10) or y in (5, 10):
            return PAPB_S[0]
        cx, cy = (x - 1) % 5, (y - 1) % 5
        if x in (1, 6, 11) or y in (1, 6, 11):
            return PAPB_S[4]
        return PAPB_S[3] if cx + cy < 4 else PAPB_S[2]
    return tile(f)


# ============================================================================ items
CRYS = ramp("ffffff", "e6f6ff", "c8e8fc", "a6d2f4", "82b4e4", "6290cc", "46689e")    # pale blue-white crystal
OUTL = C("0e1220")


SKC_R = R.soft_ramp("c8203c", 7, spread=0.50, hue=0.02, sat=0.05, at=3)      # Soul King crystal red
WIRE = (C("9aa0aa"), C("767c86"))


def soul_king_crystal():
    """Refresh (soft style), 16x16 icon: the new Soul King crystal: a tall red hexagonal crystal (a long
    bipyramid) hanging on two dark wires. Three faces show: lit left face, mid centre face, shaded right face,
    each pyramid end split into a lit and a shaded facet, pale pink edge highlights on the face boundaries, a
    dark figure held in the centre face, outlined in the crystal's own darkest red."""
    s = Sprite(16)
    body = {}
    rows = {2: (7, 8), 3: (6, 9), 4: (5, 10), 5: (4, 11)}
    for y in range(2, 16):
        if y in rows:
            x0, x1 = rows[y]
        elif y <= 11:
            x0, x1 = 4, 11
        else:
            x0, x1 = {12: (5, 10), 13: (6, 9), 14: (7, 8)}.get(y, (8, 7))
        for x in range(x0, x1 + 1):
            body[(x, y)] = True
    for (x, y) in body:
        if y <= 5 or y >= 12:
            k = 5 if x <= 7 else 2
            if y >= 12:
                k = 3 if x <= 7 else 1
        else:
            k = 4 if x <= 5 else 3 if x <= 9 else 1
        s.put(x, y, SKC_R[k])
    for y in range(6, 12):
        s.put(6, y, SKC_R[6])
        s.put(10, y, SKC_R[2])
    for y in range(2, 6):
        s.put(7, y, SKC_R[6])
    fig = {(7, 6): SKC_R[0], (8, 6): SKC_R[0], (7, 7): SKC_R[1], (8, 7): SKC_R[0], (7, 8): SKC_R[1],
           (8, 8): SKC_R[0], (7, 9): SKC_R[1], (8, 9): SKC_R[0], (7, 10): SKC_R[0], (8, 10): SKC_R[0]}
    for p, c in fig.items():
        s.put(*p, c)
    s.put(5, 7, C("ffffff"))
    R.finish_item(s, SKC_R)
    for pts in (((4, 0), (5, 0), (6, 1)), ((11, 0), (10, 0), (9, 1))):    # the two hanging wires
        for (x, y) in pts:
            s.put(x, y, WIRE[0] if x < 8 else WIRE[1])
    return s


# ============================================================================ registry
BLOCKS = {
    "ishidatami": ishidatami, "river_stone": river_stone, "weathered_plaster": weathered_plaster,
    "vermilion_planks": vermilion_planks, "vermilion_pillar": vermilion_pillar,
    "vermilion_pillar_top": vermilion_pillar_top, "black_lacquer_planks": black_lacquer_planks,
    "soul_king_marble": soul_king_marble, "gold_leaf_trim": gold_leaf_trim,
    "cedar_log": cedar_log, "cedar_log_top": cedar_log_top, "cedar_planks": cedar_planks,
    "cedar_leaves": cedar_leaves, "cedar_sapling": cedar_sapling,
    "maple_log": maple_log, "maple_log_top": maple_log_top, "maple_leaves": maple_leaves,
    "maple_sapling": maple_sapling, "ginkgo_leaves": ginkgo_leaves, "ginkgo_sapling": ginkgo_sapling,
    "taiko_drum_head": taiko_drum_head, "taiko_drum_body": taiko_drum_body, "incense_burner": incense_burner,
    "sword_rack_wood": sword_rack_wood, "sword_rack_blade": sword_rack_blade,
    "shishi_odoshi_bamboo": shishi_odoshi_bamboo, "byobu_screen_front": byobu_screen_front,
    "byobu_screen_back": byobu_screen_back, "weathered_plaster_patched": weathered_plaster_patched,
}
ITEMS = {"soul_king_crystal": soul_king_crystal}
TILING = {"ishidatami", "river_stone", "weathered_plaster", "weathered_plaster_patched", "vermilion_planks", "vermilion_pillar",
          "vermilion_pillar_top", "black_lacquer_planks", "soul_king_marble", "gold_leaf_trim", "cedar_log",
          "cedar_log_top", "cedar_planks", "cedar_leaves", "maple_log", "maple_log_top", "maple_leaves",
          "ginkgo_leaves"}
CUTOUT = {"cedar_leaves", "cedar_sapling", "maple_leaves", "maple_sapling", "ginkgo_leaves", "ginkgo_sapling",
          "sword_rack_blade", "soul_king_crystal"}


def check(name, spr):
    problems = []
    if name not in CUTOUT:
        miss = [(x, y) for y in range(N) for x in range(N) if spr.get(x, y) is None or spr.get(x, y)[3] < 255]
        if miss:
            problems.append("%d non-opaque pixels" % len(miss))
    elif name in TILING:
        gaps = sum(1 for y in range(N) for x in range(N) if spr.get(x, y) is None)
        problems.append("gaps %d%%" % round(gaps * 100 / 256))
    return problems


# ============================================================================ preview
REFS = ["forge_brick", "seireitei_bricks", "sekkiseki_bricks", "las_noches_bricks", "seireitei_wall",
        "pine_planks", "rukon_planks", "pine_leaves"]


def preview(out=None):
    out = out or os.path.join(PREVIEW_DIR, "expansion_blocks.png")
    S = 6
    big = 48 * S
    cw, chh = 16 * S + 12 + big + 20, big + 30
    names = list(BLOCKS) + ["item:" + i for i in ITEMS] + ["mix:weathered_plaster"] + ["ref:" + r for r in REFS]
    cols = 4
    rows = (len(names) + cols - 1) // cols
    sheet = Image.new("RGBA", (cw * cols, chh * rows), (139, 139, 139, 255))
    d = ImageDraw.Draw(sheet)
    for k, n in enumerate(names):
        ref = n.startswith("ref:")
        name = n.split(":", 1)[-1]
        ox, oy = (k % cols) * cw + 6, (k // cols) * chh + 22
        if n.startswith("mix:"):                         # a wall of the plain block with a patched one in five
            plain = Image.open(os.path.join(BLOCK_DIR, "weathered_plaster.png")).convert("RGBA")
            patch = Image.open(os.path.join(BLOCK_DIR, "weathered_plaster_patched.png")).convert("RGBA")
            t = Image.new("RGBA", (64, 48))
            for a in range(4):
                for b in range(3):
                    t.paste(patch if hval(a, b, 5) > 0.8 else plain, (a * 16, b * 16))
            d.text((ox, oy - 16), "weathered_plaster wall (random variants)", fill=(0, 0, 0, 255))
            sheet.alpha_composite(t.resize((64 * 5, 48 * 5), Image.NEAREST), (ox, oy))
            continue
        folder = ITEM_DIR if n.startswith("item:") else BLOCK_DIR
        im = Image.open(os.path.join(folder, name + ".png")).convert("RGBA")
        d.text((ox, oy - 16), ("reference: " if ref else "") + name, fill=(0, 0, 0, 255) if not ref else (90, 0, 0, 255))
        sheet.alpha_composite(im.resize((16 * S, 16 * S), Image.NEAREST), (ox, oy))
        if ref or name in TILING:
            t = Image.new("RGBA", (48, 48))
            for a in range(3):
                for b in range(3):
                    t.paste(im, (a * 16, b * 16))
            sheet.alpha_composite(t.resize((big, big), Image.NEAREST), (ox + 16 * S + 12, oy))
        else:
            sheet.alpha_composite(im.resize((32 * S, 32 * S), Image.NEAREST), (ox + 16 * S + 12, oy))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sheet.save(out)
    return out


def main():
    for name, fn in BLOCKS.items():
        spr = fn()
        p = check(name, spr)
        if p:
            print(name + ": " + ", ".join(p))
        spr.save(os.path.join(BLOCK_DIR, name + ".png"))
    for name, fn in ITEMS.items():
        fn().save(os.path.join(ITEM_DIR, name + ".png"))
    print("sheet:", preview())


if __name__ == "__main__":
    main()
