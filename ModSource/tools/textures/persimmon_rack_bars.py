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
    sekkiseki_seal.png                the cuff round each bar: dark slate inlaid with lilac (3x2 at 0,0; top 3x3 at 0,4)
    ../item/sekkiseki_bars.png        the lattice seen from the front, for the inventory

The stone and its lilac veins use the palette of sekkiseki.png and sekkiseki_bricks.png (tools/textures/combat_new.py).
The older persimmon_leaves_stage0..3, persimmon_sapling, drying_rack_wood and block/sekkiseki_bars images are no longer
used by any model. Drawn pixel by pixel, no official artwork.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PIL import Image  # noqa: E402
from pixlib import BLOCK_DIR, ITEM_DIR, C  # noqa: E402

N = 16
CLEAR = (0, 0, 0, 0)


def new(fill=CLEAR):
    return Image.new("RGBA", (N, N), fill if isinstance(fill, tuple) else C(fill))


def save(im, name, folder=BLOCK_DIR):
    im.save(os.path.join(folder, name + ".png"))


def put(im, x, y, colour):
    im.putpixel((x % N, y % N), colour if isinstance(colour, tuple) else C(colour))


# ------------------------------------------------------------------ persimmon wood

def persimmon_log():
    """Plates of bark between dark cracks: strips of different widths running up the trunk, the plates in each strip a
    different set of lengths (drawn as rows, then turned upright)."""
    rng = random.Random(41)
    im = new("1f1611")
    heights = (4, 3, 5, 4)
    widths = ((4, 3, 5, 4), (5, 4, 3, 4), (3, 5, 4, 4), (4, 4, 5, 3))
    y = 0
    for r, h in enumerate(heights):
        x = (r * 3 + 1) % N
        for w in widths[r]:
            base = rng.choice(("42342a", "544434", "544434", "4b3c2f"))
            for yy in range(y, y + h - 1):
                for xx in range(x, x + w - 1):
                    c = base
                    if yy == y and xx < x + w - 2:
                        c = "6a5642"                       # the lit top edge of a plate
                    elif yy == y + h - 2 and h > 3:
                        c = "382c23"                       # its shaded foot
                    elif rng.random() < 0.12:
                        c = "7a654c"
                    put(im, xx, yy, c)
            x += w
        y += h
    return im.transpose(Image.Transpose.TRANSPOSE)


def end_grain(bark):
    """Pale rings round a black heart that sends a few streaks outward."""
    im = new("e2cfa4")
    for y in range(N):
        for x in range(N):
            dx, dy = x - 7.5, y - 7.5
            r = math.hypot(dx, dy)
            a = math.atan2(dy, dx)
            edge = max(abs(dx), abs(dy))
            heart = 2.3 + 0.9 * math.sin(3 * a + 1.0)
            if bark and edge > 7:
                c = "2a1f18" if (x + y) % 3 else "544434"
            elif r < heart - 0.8:
                c = "241d1a"
            elif r < heart:
                c = "4a3a30"
            elif r < 6.2 and abs(math.sin(2.5 * a + 0.4)) > 0.985:
                c = "5c4a3c"                               # a black streak running out from the heart
            elif int(r + 0.35 * math.sin(4 * a)) % 2 == 0:
                c = "d6bf90"
            else:
                c = "e2cfa4"
            if not bark and edge > 7:
                c = "c9ae82"
            put(im, x, y, c)
    return im


def stripped_persimmon_log():
    rng = random.Random(77)
    im = new("e0cda2")
    for x in range(N):
        tone = ("e0cda2", "d6c092", "e8d8b0", "d6c092", "e0cda2", "c9b282")[x % 6]
        for y in range(N):
            put(im, x, y, tone if rng.random() > 0.08 else "c9b282")
    # two black streaks that wander down the wood and meet themselves at the tile's edge
    for x0, amp, phase in ((4, 1.2, 0.0), (11, 0.8, 2.0)):
        for y in range(N):
            x = int(round(x0 + amp * math.sin(2 * math.pi * y / N + phase)))
            put(im, x, y, "3a2e28")
            if y % 3 == 0:
                put(im, x + 1, y, "6b5848")
    return im


def persimmon_planks():
    """Four boards. Pale wood, with the black figure running along two of them."""
    im = new("d9c294")
    joints = (5, 12, 2, 9)
    for b in range(4):
        top = b * 4
        for x in range(N):
            put(im, x, top, "e8d6aa")
            put(im, x, top + 1, "d9c294" if (x + b) % 5 else "d2b988")
            put(im, x, top + 2, "d2b988" if (x * 3 + b) % 7 else "c8ae7c")
            put(im, x, top + 3, "8f7850")
        for yy in (top, top + 1, top + 2):
            put(im, joints[b], yy, "8f7850")
    for b, phase, length in ((0, 0.5, 11), (2, 3.0, 13)):
        start = joints[b] + 1
        for i in range(length):
            x = start + i
            y = b * 4 + 1 + int(round(0.5 + 0.5 * math.sin(2 * math.pi * i / 8.0 + phase)))
            put(im, x, y, "3a2e28" if i % 4 else "5c4a3c")
    return im


# ------------------------------------------------------------------ persimmon leaves, fruit, sapling

# The crown is drawn in greys and coloured by the game with the biome's foliage colour, exactly as vanilla oak leaves
# are (goods/client/GoodsClient registers the tint; the leaf cube's faces carry tintindex 0). The greys are vanilla
# oak's four (185, 152, 119, 104); only the midrib is a touch lighter than anything vanilla has.
FOLIAGE = {"rim": "777777", "body": "989898", "lit": "b9b9b9", "rib": "d0d0d0"}
FOLIAGE_DEEP = "686868"
# The sapling is not tinted (no vanilla sapling is): its leaves are those greys under a mid foliage green.
LEAF = {"rim": "315318", "body": "3e6a24", "lit": "4b812c", "rib": "5c9a36"}
TURNING = {"rim": "8a3a10", "body": "d8702a", "lit": "eea040", "rib": "f8d070"}


def leaf(im, cx, cy, angle, a=3.3, b=1.8, colours=LEAF, wrap=True):
    """One broad oval leaf with a pale midrib, lit along one side."""
    ca, sa = math.cos(math.radians(angle)), math.sin(math.radians(angle))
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
            if d > 0.62:
                c = colours["rim"]
            elif abs(v) < 0.28 and abs(u) < 0.8:
                c = colours["rib"]
            elif v < 0:
                c = colours["lit"]
            else:
                c = colours["body"]
            put(im, x, y, c)


def persimmon_foliage():
    """Leaves with open air between them, about as much as vanilla oak leaves show, so a crown lets light and sight through.
    A few pixels of the crown's dark hang behind the leaves' lower edges to give them depth; the rest is clear."""
    rng = random.Random(1203)
    im = new()
    spots = [(2, 2, 35), (9, 1, -30), (14, 4, 60), (5, 6, -55), (11, 7, 25), (1, 10, -20), (7, 11, 70), (13, 12, -40),
             (4, 14, 20), (10, 15, -65)]
    for cx, cy, angle in spots:
        leaf(im, cx + rng.random() * 0.6, cy + rng.random() * 0.6, angle, a=3.3, b=1.7, colours=FOLIAGE)
    shaded = []
    for y in range(N):
        for x in range(N):
            if im.getpixel((x, y))[3] == 0 and im.getpixel((x, (y - 1) % N))[3] and (x * 5 + y * 3) % 3 == 0:
                shaded.append((x, y))
    for x, y in shaded:
        put(im, x, y, FOLIAGE_DEEP)
    return im


def persimmon_blossom():
    im = new()
    for cx, cy in ((3, 3), (11, 2), (7, 8), (13, 11), (2, 13)):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            put(im, cx + dx, cy + dy, "f8f0d0")
        put(im, cx, cy, "e8c860")
    return im


def fruit(size, lit, body, shade, deep, calyx, calyx_dark):
    """Three faces of one fruit side by side: side at x 0, top (with its calyx) at x 4, underside at x 8."""
    im = new()
    last = size - 1
    for y in range(size):
        for x in range(size):
            side = body
            if y == last or x == last:
                side = shade
            if x == last and y == last:
                side = deep
            if (x, y) == (1, 0) or (x, y) == (0, 1):
                side = lit
            put(im, x, y, side)
            corner = x in (0, last) and y in (0, last)
            inner = 0 < x < last and 0 < y < last
            put(im, 4 + x, y, body if corner else calyx_dark if inner else calyx)
            under = shade if x in (0, last) or y in (0, last) else body
            if size == 4 and inner and (x + y) % 2 == 0:
                under = deep
            put(im, 8 + x, y, under)
    return im


def persimmon_sprout():
    im = new()
    for y in range(6, 16):
        put(im, 8 if y > 9 else 7, y, "6b4a2a")
    put(im, 8, 15, "4a321a")
    leaf(im, 4.6, 11.4, 20, a=2.9, b=1.6, wrap=False)
    leaf(im, 11.6, 9.2, -25, a=3.0, b=1.7, colours=TURNING, wrap=False)
    leaf(im, 4.2, 6.6, -15, a=2.8, b=1.6, wrap=False)
    leaf(im, 8.4, 3.4, 80, a=3.0, b=1.7, wrap=False)
    return im


# ------------------------------------------------------------------ drying rack

def drying_rack_bamboo():
    """Culms two pixels wide: a lit side and a shaded side, a dark node with a pale lip every eight pixels."""
    im = new()
    for x in range(N):
        culm = x // 2
        node = (3 + culm * 3) % 8
        for y in range(N):
            c = "e6d08a" if x % 2 == 0 else "b89a52"
            k = (y - node) % 8
            if k == 0:
                c = "7a6428"
            elif k == 7:
                c = "f2e2a6" if x % 2 == 0 else "cdb268"
            elif (x * 5 + y * 3) % 11 == 0:
                c = "d6bc74" if x % 2 == 0 else "a88a44"
            put(im, x, y, c)
    return im


def drying_rack_bamboo_end():
    im = new("8a7436")
    for y in range(N):
        for x in range(N):
            if (x + y) % 2 == 0:
                put(im, x, y, "5e4c20")
    return im


def drying_rack_lashing():
    im = new()
    for y in range(N):
        for x in range(N):
            put(im, x, y, ("7a6244", "5a4630", "3a2c1c")[(x + y) % 3])
    return im


# ------------------------------------------------------------------ sekkiseki lattice

STONE = {"lit": "e8e9ec", "face": "dcdce4", "worn": "c4c3d0", "shade": "a29fb4", "deep": "7a7690", "vein": "b6a6d2"}


def sekkiseki_bar():
    """Strips three pixels wide: lit edge, face, shaded edge; chisel nicks and the odd lilac vein."""
    rng = random.Random(909)
    im = new()
    for x in range(N):
        col = (STONE["lit"], STONE["face"], STONE["shade"])[x % 3]
        for y in range(N):
            c = col
            roll = rng.random()
            if x % 3 == 1 and roll < 0.10:
                c = STONE["worn"]
            elif x % 3 == 1 and roll < 0.14:
                c = STONE["vein"]
            elif x % 3 == 0 and roll < 0.08:
                c = STONE["face"]
            put(im, x, y, c)
    return im


def sekkiseki_rail():
    return sekkiseki_bar().transpose(Image.Transpose.TRANSPOSE)


def sekkiseki_joint():
    """A dressed block: a 4x3 face with a lilac stud at (0,0), its 4x4 top at (8,0)."""
    im = new(STONE["face"])
    for x in range(4):
        for y in range(3):
            c = STONE["face"]
            if y == 0 or x == 0:
                c = STONE["lit"]
            if y == 2 or x == 3:
                c = STONE["shade"]
            put(im, x, y, c)
    put(im, 1, 1, "9a7ad0")
    for x in range(4):
        for y in range(4):
            put(im, 8 + x, y, STONE["worn"] if x in (0, 3) or y in (0, 3) else STONE["face"])
    return im


def sekkiseki_seal():
    """The cuff: slate with a lilac inlay. Face 3x2 at (0,0), top 3x3 at (0,4)."""
    im = new("5c5874")
    for x, c in enumerate(("7a7690", "c9a8ff", "5c5874")):
        put(im, x, 0, c)
    for x, c in enumerate(("7a7690", "9a7ad0", "4a4660")):
        put(im, x, 1, c)
    for x in range(3):
        for y in range(3):
            put(im, x, 4 + y, "5c5874" if (x, y) == (1, 1) else "7a7690")
    return im


def sekkiseki_bars_icon():
    """Front view: three bars through a head and a foot rail, a cuff on each bar."""
    im = new()
    bars = (2, 7, 12)
    for top in (1, 12):
        for x in range(N):
            put(im, x, top, STONE["lit"])
            put(im, x, top + 1, STONE["face"])
            put(im, x, top + 2, STONE["shade"])
    for bx in bars:
        for y in range(N):
            put(im, bx, y, STONE["lit"])
            put(im, bx + 1, y, STONE["shade"] if top_or_foot(y) else STONE["face"])
        put(im, bx - 1, 7, "7a7690")
        put(im, bx, 7, "c9a8ff")
        put(im, bx + 1, 7, "5c5874")
        put(im, bx - 1, 8, "7a7690")
        put(im, bx, 8, "9a7ad0")
        put(im, bx + 1, 8, "4a4660")
        for top in (1, 12):                        # the joint blocks stand a pixel wider than the bar
            put(im, bx - 1, top, STONE["lit"])
            put(im, bx - 1, top + 1, STONE["lit"])
            put(im, bx, top + 1, "9a7ad0")
            put(im, bx + 2, top + 1, STONE["shade"])
            put(im, bx + 2, top + 2, STONE["deep"])
    return im


def top_or_foot(y):
    return y in (3, 14)


def main():
    save(persimmon_log(), "persimmon_log")
    save(end_grain(True), "persimmon_log_top")
    save(stripped_persimmon_log(), "stripped_persimmon_log")
    save(end_grain(False), "stripped_persimmon_log_top")
    save(persimmon_planks(), "persimmon_planks")
    save(persimmon_foliage(), "persimmon_foliage")
    save(persimmon_blossom(), "persimmon_blossom")
    save(fruit(3, "d8ec88", "8cb040", "5e8a2a", "426a1c", "4e8a2a", "2f5a16"), "persimmon_fruit_green")
    save(fruit(4, "ffc878", "f48a24", "c85a10", "883408", "6f9a34", "4a5e1e"), "persimmon_fruit_ripe")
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
