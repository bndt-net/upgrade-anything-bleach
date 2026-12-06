"""Textures for the persimmon tree, the bamboo drying rack and the Sekkiseki cell lattice (user request, 2026-12-04).

    python tools/textures/persimmon_rack_bars.py

Writes into assets/bleachmod/textures/block/ (16x16 each) unless noted:

  Persimmon tree (kaki)
    persimmon_log.png                 dark bark cracked into small square plates, the way an old kaki's bark breaks up
    persimmon_log_top.png             pale sapwood around a black heart (the "kurogaki" figure the wood is prized for)
    stripped_persimmon_log.png        pale wood with black streaks
    stripped_persimmon_log_top.png    the same end grain without the bark ring
    persimmon_planks.png              pale boards with ink-black figure
    persimmon_foliage.png             broad oval leaves in greys (tinted by the biome like vanilla leaves), cutout
    persimmon_blossom.png             small cream bell flowers, an overlay drawn just proud of the leaves, cutout
    persimmon_fruit_green.png         unripe fruit: side, top with calyx, underside (3x3 cells at x 0, 4, 8)
    persimmon_fruit_ripe.png          ripe fruit: the same three faces (4x4 cells at x 0, 4, 8)
    persimmon_sprout.png              the sapling: a thin stem, four broad leaves, one already turning orange

  Drying rack
    drying_rack_bamboo.png            dried bamboo, culms two pixels wide running up the sheet, a node every eight
    drying_rack_bamboo_end.png        a cut end
    drying_rack_lashing.png           dark hemp rope wound round a joint
    (the hanging cords keep the older drying_rack_rope.png)

  Sekkiseki lattice
    sekkiseki_bar.png                 an upright stone bar, three pixels wide, lit from the left
    sekkiseki_rail.png                the same stone lying down, three pixels high
    sekkiseki_joint.png               the block where bar and rail meet: face (4x3 at 0,0) and top (4x4 at 8,0)
    sekkiseki_seal.png                the carved band round each bar: darker grey stone, a sunk line (3x2 at 0,0; top 3x3 at 0,4)
    ../item/sekkiseki_bars.png        the lattice seen from the front, for the inventory

The stone uses the pale grey-white palette of sekkiseki.png (tools/textures/blocks.py, redrawn 2026-12-05).
The older persimmon_leaves_stage0..3, persimmon_sapling, drying_rack_wood and block/sekkiseki_bars images are no longer
used by any model. Drawn pixel by pixel, no official artwork.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PIL import Image  # noqa: E402
from pixlib import BLOCK_DIR, ITEM_DIR, C, Sprite  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import refresh as R  # noqa: E402

N = 16
CLEAR = (0, 0, 0, 0)


def new(fill=CLEAR):
    return Image.new("RGBA", (N, N), fill if isinstance(fill, tuple) else C(fill))


def save(im, name, folder=BLOCK_DIR):
    im.save(os.path.join(folder, name + ".png"))


def put(im, x, y, colour):
    im.putpixel((x % N, y % N), colour if isinstance(colour, tuple) else C(colour))


# ------------------------------------------------------------------ persimmon wood

BARK = R.soft_ramp(C("4b3c2f"), 6, 0.38)                  # dark..light
SAP = R.soft_ramp(C("dcc69a"), 6, 0.22)                  # the pale sapwood
HEART = R.soft_ramp(C("3a2e28"), 5, 0.40)                # the black kurogaki figure


def persimmon_log():
    """Old kaki bark breaks into small square plates: deep fissures run up the trunk (R.bark_plates) and every
    plate is broken again across, so the bark reads as a grid of blocky plates, each lit along its top and left."""
    t = R.bark_plates(BARK, 43, fissures=(0, 4, 8, 12), wave=0.7)
    for y in range(N):
        segs, cur = [], []
        for x in range(N):
            if t.get(x, y) == BARK[0]:
                if cur:
                    segs.append(cur)
                cur = []
            else:
                cur.append(x)
        if cur:
            segs.append(cur)
        for i, seg in enumerate(segs):
            if (y + 3 * i + (i // 2)) % 5 == 0:                # a crack across this plate
                for x in seg:
                    t.put(x, y, BARK[0])
                    t.put(x, y + 1, BARK[min(5, 4 if x == seg[0] else 3)])
                    t.put(x, y - 1, BARK[1])
    return t.image()


def end_grain(bark):
    """Clean rings (R.rings) of pale sapwood round the black kurogaki heart, which sends a few dark streaks out
    toward the bark; a drying check splits the heart."""
    rim = BARK if bark else R.soft_ramp(C("b89a6a"), 6, 0.30)
    t = R.rings(SAP, rim, center=(7.5, 7.5), late=(3, 5, 7), heart=3, check=None)
    for y in range(1, N - 1):
        for x in range(1, N - 1):
            dx, dy = x - 7.5, y - 7.5
            r = math.hypot(dx, dy)
            a = math.atan2(dy, dx)
            heart = 2.2 + 0.9 * math.sin(3 * a + 1.0)
            if r < heart - 0.9:
                t.put(x, y, HEART[1])
            elif r < heart:
                t.put(x, y, HEART[2])
            elif r < 6.0 and abs(math.sin(2.5 * a + 0.4)) > 0.985:
                t.put(x, y, HEART[3])                       # a black streak running out from the heart
    for (x, y) in R.line_pts(8, 8, 11, 11):                 # a drying check
        t.put(x, y, HEART[0])
    return t.image()


def stripped_persimmon_log():
    """Pale wood in lengthwise streaks (runs of three close shades, a lit left edge to each streak band), two
    black figure lines wandering down it, each with a lit edge beside it."""
    rng = random.Random(77)
    t = R.Tile(N)
    for x in range(N):
        bias = (1, 0, 0, -1)[x % 4]
        y = rng.randrange(N)
        done = 0
        while done < N:
            ln = rng.randint(3, 7)
            k = max(1, min(5, 3 + bias + rng.choice((0, 0, -1, 1))))
            for i in range(min(ln, N - done)):
                t.put(x, y + done + i, SAP[k])
            done += ln
    for x0, amp, phase in ((4, 1.2, 0.0), (11, 0.8, 2.0)):
        for y in range(N):
            x = int(round(x0 + amp * math.sin(2 * math.pi * y / N + phase)))
            t.put(x, y, HEART[1])
            t.put(x + 1, y, HEART[3] if y % 4 else SAP[1])
            t.put(x - 1, y, SAP[5])
    return t.image()


def persimmon_planks():
    """Pale boards in the modern plank style, with the black figure running along two of them."""
    t = R.planks(R.soft_ramp(C("d0b684"), 6, 0.48, sat=0.0), 31, (5, 12, 2, 9), face=3)
    for b, phase, length in ((0, 0.5, 11), (2, 3.0, 13)):
        start = (5, 12, 2, 9)[b] + 2
        for i in range(length):
            x = start + i
            y = b * 4 + int(round(0.5 + 0.5 * math.sin(2 * math.pi * i / 8.0 + phase)))
            t.put(x, y, HEART[1] if i % 4 else HEART[3])
            if y + 1 < b * 4 + 3:
                t.put(x, y + 1, SAP[2])
    return t.image()


# ------------------------------------------------------------------ persimmon leaves, fruit, sapling

# The crown is drawn in greys and coloured by the game with the biome's foliage colour, exactly as vanilla oak leaves
# are (goods/client/GoodsClient registers the tint; the leaf cube's faces carry tintindex 0). The greys are vanilla
# oak's four (185, 152, 119, 104); only the midrib is a touch lighter than anything vanilla has.
# The sapling is not tinted (no vanilla sapling is): its leaves are those greys under a mid foliage green.


GREY = [C(h) for h in ("4e4e4e", "5e5e5e", "6c6c6c", "7c7c7c", "8c8c8c", "9c9c9c", "adadad", "bdbdbd", "cccccc")]
LEAF_R = R.soft_ramp(C("3e6a24"), 6, 0.35)
TURN_R = R.soft_ramp(C("d8702a"), 6, 0.38)


def leaf(im, cx, cy, angle, a=3.3, b=1.8, ramp_=None, lo=1, hi=4, wrap=True):
    """One broad oval leaf, shaded softly from the top-left on its ramp, a pale midrib, a shaded lower rim.
    im is a Sprite (or Tile). Returns its pixels."""
    ramp_ = ramp_ or LEAF_R
    ca, sa = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    pts, rib, rim = set(), set(), set()
    for py in range(-5, 6):
        for px in range(-5, 6):
            x, y = int(math.floor(cx)) + px, int(math.floor(cy)) + py
            if not wrap and not (0 <= x < N and 0 <= y < N):
                continue
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            u = (dx * ca + dy * sa) / a
            v = (-dx * sa + dy * ca) / b
            d = u * u + v * v
            if d > 1.0:
                continue
            pts.add((x % N, y % N) if wrap else (x, y))
            if abs(v) < 0.26 and abs(u) < 0.8:
                rib.add((x % N, y % N) if wrap else (x, y))
            elif d > 0.6 and dx + dy > 0:
                rim.add((x % N, y % N) if wrap else (x, y))
    R.soft_shade(im, pts, ramp_, lo, hi)
    for p in rim:
        im.put(*p, ramp_[max(0, lo - 1)])
    for p in rib:
        im.put(*p, ramp_[min(len(ramp_) - 1, hi + 1)])
    return pts


def _oval(cx, cy, angle, a, b):
    ca, sa = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    out, rib = set(), set()
    for py in range(-6, 7):
        for px in range(-6, 7):
            x, y = int(math.floor(cx)) + px, int(math.floor(cy)) + py
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            u = (dx * ca + dy * sa) / a
            v = (-dx * sa + dy * ca) / b
            if u * u + v * v <= 1.0:
                out.add((x % N, y % N))
                if abs(v) < 0.3 and -0.6 < u < 0.7:
                    rib.add((x % N, y % N))
    return out, rib


def persimmon_foliage():
    """Clumps of broad oval leaves with depth: each clump is three or four leaves fanned out from a centre. Big dark
    clumps sit behind, lit clumps in front; each clump is shaded softly from its top-left, has a shaded under edge
    and, in front, pale midribs. See-through gaps between. Greys only: the biome tints them in game."""
    rng = random.Random(1203)
    t = R.Tile(N)
    layers = [([(3, 3), (12, 2), (8, 11), (0, 11)], 2.8, 1.4, (1, 3), False),
              ([(8, 5), (14, 9), (3, 8), (12, 15)], 2.9, 1.5, (3, 5), False),
              ([(5, 14), (11, 9), (15, 3), (5, 1)], 2.6, 1.4, (5, 7), True)]
    for centres, la, lb, (lo, hi), ribs in layers:
        for (cx, cy) in centres:
            base = rng.uniform(0, 360)
            pts, rib = set(), set()
            for k in range(3):
                ang = base + k * 120 + rng.uniform(-15, 15)
                ox = cx + 0.5 + math.cos(math.radians(ang)) * la * 0.8
                oy = cy + 0.5 + math.sin(math.radians(ang)) * la * 0.8
                o, r_ = _oval(ox, oy, ang, la, lb)
                pts |= o
                rib |= r_
            R.soft_shade(t, pts, GREY, lo, hi)
            for (x, y) in pts:
                if ((x, (y + 1) % N) not in pts) or (((x + 1) % N, y) not in pts and ((x + 1) % N, (y + 1) % N) not in pts):
                    t.put(x, y, GREY[max(0, lo - 1)])
            if ribs:
                for p_ in rib:
                    t.put(*p_, GREY[hi + 1])
    return t.image()


def persimmon_blossom():
    """Small cream bell flowers seen from below: four petals (the lit one lighter), a gold eye, one bud."""
    cream = R.soft_ramp(C("f0e4b8"), 5, 0.25)
    t = R.Tile(N)
    for cx, cy in ((3, 3), (11, 2), (7, 8), (13, 11)):
        t.put(cx - 1, cy, cream[4])
        t.put(cx, cy - 1, cream[4])
        t.put(cx + 1, cy, cream[2])
        t.put(cx, cy + 1, cream[1])
        t.put(cx, cy, C("d8b048"))
    t.put(2, 13, cream[3])                             # a bud and its calyx
    t.put(2, 14, cream[1])
    t.put(1, 14, C("4b812c"))
    t.put(3, 14, C("3e6a24"))
    return t.image()


def fruit(size, base, calyx):
    """Three faces of one fruit side by side: side at x 0, top (with its calyx) at x 4, underside at x 8.
    base and calyx are hex colours; each face is shaded softly from the top-left."""
    rp = R.soft_ramp(C(base), 6, 0.42)
    cx_ = R.soft_ramp(C(calyx), 4, 0.35)
    t = Sprite(N)
    last = size - 1
    for y in range(size):
        for x in range(size):
            f = (x + y) / (2.0 * last)
            t.put(x, y, rp[5] if (x, y) == (0, 0) else rp[4 - int(round(f * 3))])
            corner = x in (0, last) and y in (0, last)
            inner = 0 < x < last and 0 < y < last
            t.put(4 + x, y, rp[3] if corner else cx_[1] if inner else cx_[3 if x + y < last else 2])
            t.put(8 + x, y, rp[1] if x in (0, last) or y in (0, last) else rp[2])
    if size == 4:
        t.put(9, 1, rp[3])
    return t.image()


def persimmon_sprout():
    t = Sprite(N)
    stem = R.soft_ramp(C("6b4a2a"), 4, 0.35)
    for y in range(6, 16):
        t.put(8 if y > 9 else 7, y, stem[2] if y % 4 else stem[1])
    t.put(8, 15, stem[0])
    leaf(t, 4.6, 11.4, 20, 2.9, 1.6, LEAF_R, 1, 4, wrap=False)
    leaf(t, 11.6, 9.2, -25, 3.0, 1.7, TURN_R, 1, 4, wrap=False)
    leaf(t, 4.2, 6.6, -15, 2.8, 1.6, LEAF_R, 2, 4, wrap=False)
    leaf(t, 8.4, 3.4, 80, 3.0, 1.7, LEAF_R, 2, 5, wrap=False)
    return t.image()


# ------------------------------------------------------------------ drying rack
BAMBOO = R.soft_ramp(C("d2b86e"), 6, 0.35)
HEMP = R.soft_ramp(C("6a5238"), 5, 0.38)


def drying_rack_bamboo():
    """Culms two pixels wide: a lit side and a shaded side that drift softly along their length, a dark node with a
    pale swollen lip every eight pixels."""
    t = R.Tile(N)
    f = R.field(88, N, ((1.0, 8), (0.5, 4)))
    for x in range(N):
        culm = x // 2
        node = (3 + culm * 3) % 8
        for y in range(N):
            k = (y - node) % 8
            lvl = (4 if x % 2 == 0 else 2) - (1 if culm in (2, 5) else 0) + (1 if culm == 6 and x % 2 else 0)
            if k == 0:
                lvl = 0 if x % 2 else 1
            elif k == 7:
                lvl = 5 if x % 2 == 0 else 3
            t.put(x, y, BAMBOO[max(0, min(5, lvl))])
    return t.image()


def drying_rack_bamboo_end():
    """A cut bamboo end: the green-gold skin, a pale wall ring lit from the top-left, and the dark hollow centre
    whose far (lower right) inner wall catches the light."""
    skin = R.soft_ramp(C("a08a3a"), 5, 0.35)
    t = R.Tile(N)
    for y in range(N):
        for x in range(N):
            dx, dy = x - 7.5, y - 7.5
            r = math.hypot(dx, dy)
            lit = (dx + dy) < 0
            if r > 7.6:
                c = skin[1]
            elif r > 6.6:
                c = skin[3] if lit else skin[1]
            elif r > 4.4:
                c = BAMBOO[5 if (lit and r > 5.6) else 4 if lit else 3 if r > 5.6 else 2]
            elif r > 3.5:
                c = BAMBOO[0] if lit else BAMBOO[2]
            else:
                c = R.soft_ramp(C("3a2c14"), 4, 0.3)[1 if lit or r < 2.2 else 2]
            t.put(x, y, c)
    return t.image()


def drying_rack_lashing():
    """Hemp rope wound round the joint: diagonal strands, each lit along its upper edge and shaded below,
    with a dark groove between strands."""
    t = R.Tile(N)
    for y in range(N):
        for x in range(N):
            ph = (x + y) % 4
            t.put(x, y, HEMP[(0, 4, 3, 2)[ph]])
    for (x, y) in ((3, 0), (9, 6), (13, 2), (6, 11)):          # a few frayed fibres
        t.put(x, y, HEMP[4])
    return t.image()


# ------------------------------------------------------------------ sekkiseki lattice

# pale grey-white Sekkiseki with faint grey veins (the same stone as block/sekkiseki.png, tools/textures/blocks.py)
STONE = {"lit": "f2f3f5", "face": "e2e3e7", "worn": "d3d5da", "shade": "b4b7bf", "deep": "8e929c", "vein": "bcbfc6"}
# the carved band round each bar: a darker grey course of the same stone, cut with one sunk line
BAND = {"lit": "c9ccd2", "face": "a9adb6", "groove": "7c808b", "shade": "8f939d"}


STONE_R = R.soft_ramp(C("dfe0e5"), 6, 0.26, at=3)      # dark..light, the same grey-white stone
BAND_R = R.soft_ramp(C("a9adb6"), 5, 0.30)


def sekkiseki_bar():
    """Strips three pixels wide: lit edge, face, shaded edge. The face drifts softly between two shades along the
    bar; a few chisel nicks and one faint grey vein."""
    t = R.Tile(N)
    f = R.field(909, N, ((1.0, 8), (0.5, 4)))
    for x in range(N):
        for y in range(N):
            k = x % 3
            v = f[(x - k, y)]
            lvl = (5, 3, 1)[k]
            if k == 1 and v > 0.62:
                lvl = 4
            elif k == 1 and v < 0.28:
                lvl = 2
            t.put(x, y, STONE_R[lvl])
    for (x, y) in ((1, 5), (4, 12), (10, 3), (13, 9), (7, 14)):
        t.put(x, y, STONE_R[1])                               # chisel nicks
    for (x, y) in ((7, 4), (7, 5), (8, 6)):
        t.put(x, y, STONE_R[2])                               # a faint vein
    return t.image()


def sekkiseki_rail():
    return sekkiseki_bar().transpose(Image.Transpose.TRANSPOSE)


def sekkiseki_joint():
    """A dressed block: a 4x3 face at (0,0) with a sunk dot in the middle, its 4x4 top at (8,0); the rest of the
    sheet is plain dressed stone, softly varied."""
    t = R.soft_tile(STONE_R, 911, shades=(3, 4), weights=(3, 2))
    for x in range(4):
        for y in range(3):
            c = STONE_R[3]
            if y == 0 or x == 0:
                c = STONE_R[5]
            if y == 2 or x == 3:
                c = STONE_R[1]
            t.put(x, y, c)
    t.put(1, 1, STONE_R[0])
    t.put(2, 1, STONE_R[2])
    for x in range(4):
        for y in range(4):
            c = STONE_R[4] if x == 0 or y == 0 else STONE_R[2] if x == 3 or y == 3 else STONE_R[3]
            t.put(8 + x, y, c)
    return t.image()


def sekkiseki_seal():
    """The carved band round each bar: darker grey stone with a sunk line. Face 3x2 at (0,0); top 3x3 at (0,4)."""
    t = R.soft_tile(BAND_R, 913, shades=(2, 3), weights=(3, 2))
    for x, k in enumerate((4, 2, 1)):
        t.put(x, 0, BAND_R[k])
    for x in range(3):
        t.put(x, 1, BAND_R[0])
    for x in range(3):
        for y in range(3):
            t.put(x, 4 + y, BAND_R[0] if (x, y) == (1, 1) else BAND_R[4] if x == 0 or y == 0 else BAND_R[2])
    return t.image()


def sekkiseki_bars_icon():
    """Front view: three bars through a head and a foot rail, a carved band on each bar; shaded softly and
    outlined in the stone's own dark."""
    t = Sprite(N)
    bars = (2, 7, 12)
    rails = set()
    for top in (1, 12):
        for x in range(1, N - 1):
            t.put(x, top, STONE_R[5])
            t.put(x, top + 1, STONE_R[3])
            t.put(x, top + 2, STONE_R[1])
            rails |= {(x, top), (x, top + 1), (x, top + 2)}
    for bx in bars:
        for y in range(0, N):
            if (bx, y) in rails:
                continue
            t.put(bx, y, STONE_R[5] if y < 8 else STONE_R[4])
            t.put(bx + 1, y, STONE_R[2])
        t.put(bx - 1, 7, BAND_R[4])
        t.put(bx, 7, BAND_R[3])
        t.put(bx + 1, 7, BAND_R[1])
        t.put(bx + 2, 7, BAND_R[1])
        for x in range(bx - 1, bx + 3):
            t.put(x, 8, BAND_R[0])
        for top in (1, 12):                        # the joint blocks stand a pixel wider than the bar
            t.put(bx, top + 1, STONE_R[4])
            t.put(bx + 1, top + 1, STONE_R[0])
    for y in range(N):
        for x in (0, N - 1):
            t.put(x, y, None)
    R.finish_item(t, STONE_R, BAND_R)
    return t.image()


def main():
    save(persimmon_log(), "persimmon_log")
    save(end_grain(True), "persimmon_log_top")
    save(stripped_persimmon_log(), "stripped_persimmon_log")
    save(end_grain(False), "stripped_persimmon_log_top")
    save(persimmon_planks(), "persimmon_planks")
    save(persimmon_foliage(), "persimmon_foliage")
    save(persimmon_blossom(), "persimmon_blossom")
    save(fruit(3, "8cb040", "3e7a22"), "persimmon_fruit_green")
    save(fruit(4, "f08424", "6f9a34"), "persimmon_fruit_ripe")
    save(persimmon_sprout(), "persimmon_sprout")
    save(drying_rack_bamboo(), "drying_rack_bamboo")
    save(drying_rack_bamboo_end(), "drying_rack_bamboo_end")
    save(drying_rack_lashing(), "drying_rack_lashing")
    save(sekkiseki_bar(), "sekkiseki_bar")
    save(sekkiseki_rail(), "sekkiseki_rail")
    save(sekkiseki_joint(), "sekkiseki_joint")
    save(sekkiseki_seal(), "sekkiseki_seal")
    save(sekkiseki_bars_icon(), "sekkiseki_bars", ITEM_DIR)


if __name__ == "__main__":
    main()
