"""Goods textures (Design/Expansion.md sections 8, 11 and 15): 32x32 item sprites, 16x16 block textures (every crop
growth stage drawn on its own) and the Menos Cloak's worn layer. Hand-drawn in code in the house style (top-left light, 1px dark outline, no anti-aliasing).

    python ModSource/tools/textures/goods.py        # writes the textures, tools/preview/goods.png and crops.png
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pixlib import *  # noqa: E402,F401,F403

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import garments  # noqa: E402  (the worn Menos cloak layer)
from PIL import Image, ImageDraw  # noqa: E402

EQUIP = os.path.join(TEX, "entity", "equipment")

INK = C("16161c")


def dome(x, y, cx, cy, rx, ry):
    """0 = highlight .. 3 = deep shadow for a rounded body lit from the top-left."""
    dx, dy = (x - cx) / rx, (y - cy) / ry
    d = -0.62 * dx - 0.55 * dy + 0.35 * max(0.0, 1 - dx * dx - dy * dy) ** 0.5
    if d > 0.45:
        return 0
    if d > -0.1:
        return 1
    if d > -0.5:
        return 2
    return 3


def fill_dome(s, shape, pal, cx, cy, rx, ry, edge=True):
    shape = set(shape)
    for (x, y) in shape:
        k = dome(x, y, cx, cy, rx, ry)
        if edge and ((x + 1, y) not in shape or (x, y + 1) not in shape):
            k = max(k, 2)
        s.put(x, y, pal[k])


# =========================================================================== food

def rice():
    """A drooping rice ear: green stem, golden grains hanging in a curve."""
    s = Sprite(32)
    stem = ramp("b8d870", "7fae3c", "557a26", "38561a")
    grain = ramp("fff6c8", "f2d77a", "d0a84a", "9a7430")
    # stem from bottom-left rising, arching over to the right
    pts = bezier((7, 30), (8, 8), (24, 7), 60)
    for (x, y) in pts:
        s.put(round(x), round(y), stem[1])
        s.put(round(x) + 1, round(y), stem[2])
    # leaf
    for (x, y) in line_pts(8, 26, 3, 15):
        s.put(x, y, stem[0])
        s.put(x + 1, y, stem[1])
    # grains hanging off the arch and down the right side
    seeds = []
    for i, t in enumerate([0.45, 0.52, 0.58, 0.64, 0.70, 0.76, 0.82, 0.88, 0.94, 1.0]):
        x = (1 - t) ** 2 * 7 + 2 * t * (1 - t) * 8 + t * t * 24
        y = (1 - t) ** 2 * 30 + 2 * t * (1 - t) * 8 + t * t * 7
        seeds.append((x, y))
    hang = [(24 + (i % 2), 9 + i * 2) for i in range(7)]
    for k, (gx, gy) in enumerate(seeds + hang):
        gx, gy = round(gx), round(gy)
        off = 2 if k % 2 == 0 else -2
        if k >= len(seeds):
            off = 2 if k % 2 else -1
        cx, cy = gx + (0 if k >= len(seeds) else 0), gy + (off if k < len(seeds) else 0)
        oval = ellipse_set(cx + (off if k >= len(seeds) else 0), cy, 1.6, 2.2)
        fill_dome(s, oval, grain, cx, cy, 1.6, 2.2)
    s.outline(C("4a3a14"))
    return s


def cooked_rice():
    """A white rice mound in a blue-patterned chawan, steam rising."""
    s = Sprite(32)
    bowl = ramp("f4f6fa", "d6dde8", "a8b4c8", "6c7a94")
    blue = ramp("6a9ae0", "3a68c0", "244a90", "163066")
    rice_c = ramp("ffffff", "f2f0e8", "d8d4c6", "b0aa98")
    shape = set()
    for y in range(17, 28):
        w = 12 - max(0, y - 21) * 1.15
        for x in range(int(16 - w), int(16 + w) + 1):
            shape.add((x, y))
    for x in range(12, 21):
        shape.add((x, 28))
        shape.add((x, 29))
    for (x, y) in shape:
        k = 1
        if x < 9 or y == 17:
            k = 0
        if x > 22 or y >= 27:
            k = 2
        if y >= 28:
            k = 3 if x > 17 else 2
        s.put(x, y, bowl[k])
    # blue band with a wave pattern
    for x in range(5, 28):
        for y in (20, 21):
            if (x, y) in shape:
                s.put(x, y, blue[1] if (x + y) % 4 else blue[2])
        if (x, 22) in shape and x % 4 == 1:
            s.put(x, 22, blue[2])
    for x in range(13, 20):
        s.put(x, 28, blue[2])
    # rice mound
    mound = {(x, y) for (x, y) in ellipse_set(16, 17, 11.5, 6.5) if y <= 17}
    for (x, y) in mound:
        k = dome(x, y, 14, 13, 11, 6)
        if (x * 3 + y * 5) % 7 == 0:
            k = min(3, k + 1)        # individual grains
        s.put(x, y, rice_c[k])
    s.outline(C("26304a"))
    # steam
    for (x, y) in [(12, 6), (12, 5), (13, 4), (13, 3), (12, 2), (19, 7), (20, 6), (20, 5), (19, 4), (19, 3), (20, 2)]:
        s.put(x, y, C("e8eef4", 170))
    return s


def onigiri():
    """Triangular rice ball with a nori wrap across the bottom."""
    s = Sprite(32)
    rice_c = ramp("ffffff", "f3f1ea", "d9d5c8", "b4ae9e")
    nori = ramp("4a6a4a", "2a3e2c", "1a281c", "101810")
    tri = poly_set([(16, 4), (4, 25), (28, 25)])
    # round the corners
    for (x, y) in list(tri):
        if (y > 22 and (x < 7 or x > 25)) or (y < 7 and abs(x - 16) > 1):
            tri.discard((x, y))
    for y in (26, 27):
        for x in range(6, 27):
            tri.add((x, y))
    for (x, y) in tri:
        k = dome(x, y, 14, 14, 12, 12)
        if (x * 7 + y * 3) % 9 == 0 and k < 3:
            k += 1
        s.put(x, y, rice_c[k])
    for (x, y) in tri:
        if y >= 18 and 11 <= x <= 21:
            k = 1
            if x == 11:
                k = 0
            if x >= 20:
                k = 2
            if (x + y) % 5 == 0:
                k = 3
            s.put(x, y, nori[k])
    # sesame
    for p in [(13, 11), (18, 13), (9, 19), (24, 20)]:
        s.put(*p, C("2a2420"))
    s.outline(C("3a3a30"))
    return s


def taiyaki():
    """Fish-shaped cake, golden brown, scales and an eye, tail to the right."""
    s = Sprite(32)
    gold = ramp("f8d48a", "e0a050", "b4742c", "7a4a18")
    body = ellipse_set(13, 16, 10, 7.5)
    tail = poly_set([(21, 16), (29, 9), (27, 16), (29, 23)])
    shape = body | tail
    fill_dome(s, shape, gold, 12, 14, 12, 8)
    # scales: little arcs
    for cx in (10, 14, 18):
        for cy in (14, 19):
            for dx in (-1, 0, 1):
                s.put(cx + dx, cy + (1 if abs(dx) == 1 else 0), gold[2])
    # fins
    for p in [(12, 8), (13, 8), (14, 8), (11, 24), (12, 24)]:
        s.put(*p, gold[2])
    # tail ribs
    for y in (11, 14, 18, 21):
        for x in range(24, 28):
            if (x, y) in shape:
                s.put(x, y, gold[2])
    # eye and mouth
    s.put(6, 13, INK)
    s.put(7, 13, INK)
    s.put(6, 12, C("ffffff"))
    s.put(4, 17, gold[3])
    s.put(5, 17, gold[3])
    # crisp edge seam
    for (x, y) in shape:
        if (x, y - 1) not in shape and x < 20:
            s.put(x, y, gold[0])
    s.outline(C("4a2a0c"))
    return s


def dango():
    """Hanami dango: pink, white and green balls on a stick."""
    s = Sprite(32)
    wood = ramp("e8c890", "c49a5c", "8a6634")
    for i, (x, y) in enumerate(line_pts(5, 28, 27, 6)):
        s.put(x, y, wood[1])
        s.put(x + 1, y, wood[2])
        s.put(x, y - 1, wood[0])
    pink = ramp("ffe0ea", "f8a8c0", "d87898", "a84c70")
    white = ramp("ffffff", "f2efe6", "d4cfc0", "aaa490")
    green = ramp("d8f0b0", "98c868", "689a40", "44702a")
    for (cx, cy), pal in [((21.5, 11.5), pink), ((16, 17), white), ((10.5, 22.5), green)]:
        sphere(s, cx, cy, 4.6, [pal[3], pal[2], pal[1], pal[0]])
    s.outline(C("3a2c20"))
    return s


def ohagi():
    """Two rice balls coated in sweet red-bean paste, on a green leaf."""
    s = Sprite(32)
    leaf = ramp("a4d878", "6aa83e", "467a28", "2c5018")
    leaf_shape = poly_set([(3, 26), (10, 19), (28, 21), (22, 28), (8, 29)])
    for (x, y) in leaf_shape:
        k = 1 if x + y < 40 else 2
        if abs((x - 3) * 0.12 - (y - 26) * -0.15) < 0.1 or y == 25 and x > 8:
            k = 0
        s.put(x, y, leaf[k])
    bean = ramp("8a4a52", "6a2c36", "4c1a24", "2e0c14")
    for (cx, cy) in [(11, 17), (20, 15)]:
        ov = ellipse_set(cx, cy, 6.5, 5.6)
        fill_dome(s, ov, bean, cx - 1, cy - 1, 6.5, 5.6)
        rng = random.Random(cx)
        for (x, y) in ov:
            if rng.random() < 0.14:
                s.put(x, y, C("9a5a60") if dome(x, y, cx, cy, 6, 5) < 2 else C("38101a"))
        s.put(cx - 3, cy - 3, C("c49098"))
        s.put(cx - 2, cy - 3, C("b07880"))
    s.outline(C("1c0a0e"))
    return s


def amanatto():
    """A small heap of sugar-crusted sweet beans in a twist of paper."""
    s = Sprite(32)
    paper = ramp("fffaf0", "efe6d2", "cfc2a4", "a8987a")
    wrap = poly_set([(3, 22), (29, 22), (24, 29), (8, 29)])
    for (x, y) in wrap:
        s.put(x, y, paper[1] if y < 26 else paper[2])
        if y == 22:
            s.put(x, y, paper[0])
    beans = [ramp("c87850", "a05030", "783418", "4a1e0c"), ramp("d89a5a", "b87438", "8a5222", "5a3410"),
             ramp("9a4a4a", "7a2e30", "561a1e", "34100e")]
    spots = [(8, 19), (13, 19), (18, 19), (23, 19), (10, 15), (15, 15), (20, 15), (13, 11), (18, 11), (16, 7)]
    for i, (cx, cy) in enumerate(spots):
        pal = beans[i % 3]
        ov = ellipse_set(cx, cy, 3.0, 2.4)
        fill_dome(s, ov, pal, cx - 0.5, cy - 0.5, 3.0, 2.4)
        s.put(cx - 1, cy - 1, C("fff8f0"))
        s.put(cx + 1, cy, C("f4ece0"))
    s.outline(C("2c180c"))
    for p in [(5, 13), (26, 12), (27, 16), (6, 9)]:
        s.put(*p, C("ffffff", 200))
    return s


# =========================================================================== containers

def water_jug():
    """Earthenware water jug with a rope handle; a glint of water at the mouth."""
    s = Sprite(32)
    clay = ramp("d8a070", "b0784a", "865430", "5a361c")
    body = ellipse_set(15, 20, 10, 9)
    neck = {(x, y) for x in range(11, 20) for y in range(6, 13)}
    lip = {(x, y) for x in range(10, 21) for y in range(4, 6)}
    shape = body | neck | lip
    fill_dome(s, shape, clay, 12, 15, 11, 13)
    for x in range(10, 21):
        s.put(x, 4, clay[0])
    for x in range(12, 19):
        s.put(x, 5, C("2a5a8a"))
        s.put(x, 4, C("5a9ad0") if x < 16 else C("3a72aa"))
    # glaze band
    for x in range(5, 26):
        if (x, 15) in shape:
            s.put(x, 15, clay[3])
        if (x, 16) in shape and x % 3 == 0:
            s.put(x, 16, clay[3])
    s.outline(C("2c1a0c"))
    # rope handle on the right
    rope, rope_d = C("dcc08a"), C("9a7a44")
    for (x, y) in [(20, 7), (22, 7), (24, 8), (25, 10), (26, 12), (26, 14), (25, 16), (24, 17)]:
        s.put(x, y, rope)
        s.put(x + 1, y + 1, rope_d)
    for x in range(10, 21, 2):
        s.put(x, 12, rope)
    return s


def sake_gourd():
    """Hyotan gourd: two bulbs, a red cord tied round the waist, a stopper."""
    s = Sprite(32)
    gourd = ramp("f4c878", "d89a44", "aa6e24", "70440e")
    top = ellipse_set(16, 11, 5.2, 5.2)
    bot = ellipse_set(16, 22, 8.4, 7.6)
    waist = {(x, y) for x in range(13, 20) for y in range(14, 17)}
    shape = top | bot | waist
    for (x, y) in shape:
        if y < 16:
            k = dome(x, y, 15, 9, 6, 6)
        else:
            k = dome(x, y, 14, 19, 9, 8)
        if (x + 1, y) not in shape or (x, y + 1) not in shape:
            k = max(k, 2)
        s.put(x, y, gourd[k])
    # stopper
    for y in range(3, 7):
        for x in range(14, 19):
            s.put(x, y, C("6a4422") if x < 17 else C("4a2c14"))
    # red cord and tassel
    red = ramp("ff7060", "d8382c", "9a1c18")
    for x in range(12, 21):
        s.put(x, 15, red[1] if x < 17 else red[2])
    for (x, y) in [(20, 16), (21, 17), (21, 18), (22, 19), (21, 20), (23, 20)]:
        s.put(x, y, red[1])
    s.put(13, 15, red[0])
    # sheen
    for p in [(13, 8), (14, 7), (10, 18), (10, 19), (11, 17)]:
        s.put(*p, C("fff0c0"))
    s.outline(C("3a2008"))
    return s


def candy_jar():
    """Urahara's candy jar: glass jar full of round sweets, a green-and-white striped lid like his hat."""
    s = Sprite(32)
    glass = ramp("e8f6ff", "b8dcef", "88b8d4", "5a8aa8")
    jar = {(x, y) for x in range(6, 26) for y in range(10, 29)}
    jar -= {(6, 10), (25, 10), (6, 28), (25, 28)}
    for (x, y) in jar:
        k = 1
        if x <= 7:
            k = 0
        if x >= 24 or y >= 27:
            k = 2
        c = glass[k]
        s.put(x, y, (c[0], c[1], c[2], 200))
    cols = [ramp("ff9aa0", "e84a5a", "a82434"), ramp("fff09a", "f4c830", "b88a10"), ramp("a8f0a0", "4cc84a", "2a8a2c"),
            ramp("b8c8ff", "6a84f0", "3a4cb0"), ramp("ffc890", "f48a30", "b0561a")]
    rng = random.Random(5)
    for row, cy in enumerate(range(25, 12, -5)):
        for cx in range(10 + (row % 2) * 2, 24, 5):
            pal = cols[rng.randrange(len(cols))]
            ball = ellipse_set(cx, cy, 2.3, 2.3)
            for (x, y) in ball:
                if (x, y) in jar and 7 <= x <= 24:
                    k = 0 if (x - cx) + (y - cy) < -1.5 else 1 if (x - cx) + (y - cy) < 1.5 else 2
                    s.put(x, y, pal[k])
            s.put(cx - 1, cy - 1, C("ffffff"))
    # glass highlight streak
    for y in range(12, 25):
        s.put(8, y, C("ffffff", 230))
    # lid: green and white stripes (Urahara's hat)
    lid = {(x, y) for x in range(5, 27) for y in range(5, 10)}
    for (x, y) in lid:
        green = (x // 3) % 2 == 0
        c = C("3a8a46") if green else C("eef2ea")
        if y == 5:
            c = C("5aae62") if green else C("ffffff")
        if y == 9:
            c = C("246a2e") if green else C("c4cac0")
        s.put(x, y, c)
    for x in range(13, 19):
        s.put(x, 4, C("2a2a30"))
        s.put(x, 3, C("4a4a52"))
    s.outline(C("1e2c38"))
    return s


# =========================================================================== utility

def hollow_bait():
    """A shard of white Hollow bone lashed to a lump of rotten flesh."""
    s = Sprite(32)
    flesh = ramp("a8b070", "7a8048", "56582e", "36381a")
    lump = ellipse_set(15, 20, 11, 8)
    fill_dome(s, lump, flesh, 12, 17, 12, 8)
    rng = random.Random(9)
    for (x, y) in lump:
        r = rng.random()
        if r < 0.08:
            s.put(x, y, C("8a3a30"))
        elif r < 0.14:
            s.put(x, y, C("c4c890"))
    # bone shard driven in diagonally, with a red stripe (mask fragment)
    bone = ramp("ffffff", "ece8dc", "cec7b6", "9e9684")
    shard = poly_set([(17, 4), (22, 3), (25, 6), (19, 22), (14, 20)])
    fill_dome(s, shard, bone, 18, 8, 5, 10)
    for (x, y) in line_pts(21, 5, 17, 18):
        s.put(x, y, C("c22a22"))
    # rope lashing
    for (x, y) in line_pts(5, 17, 26, 21):
        if (x + y) % 2 == 0:
            s.put(x, y, C("c8a870"))
    s.outline(C("1e1c10"))
    # flies of stink
    for p in [(5, 7), (8, 5), (27, 13)]:
        s.put(*p, C("2a2a2a"))
    return s


def fang_whetstone():
    """A grey whetstone bar with an Adjuchas fang bound to it."""
    s = Sprite(32)
    stone = ramp("c8cccc", "9aa0a2", "707678", "4a4e50")
    bar = poly_set([(3, 20), (22, 12), (29, 17), (10, 27)])
    for (x, y) in bar:
        k = 1
        top = (x, y - 1) not in bar
        if top:
            k = 0
        elif y > 22 or x > 25:
            k = 2
        if (x * 5 + y * 3) % 11 == 0:
            k = min(3, k + 1)
        s.put(x, y, stone[k])
    for (x, y) in bar:
        if (x, y + 1) not in bar or (x + 1, y) not in bar:
            s.put(x, y, stone[3])
    # fang: curved, ivory, tip up-right
    fang = ramp("fffef4", "eee6cc", "cbbf9a", "958866")
    curve = bezier((6, 17), (12, 2), (26, 3), 80)
    for i, (x, y) in enumerate(curve):
        w = 2.6 * (1 - i / len(curve)) + 0.4
        for (px, py) in ellipse_set(x, y, w, w):
            k = 1 if py > y - 0.5 else 0
            if px > x + w * 0.4:
                k = 2
            s.put(px, py, fang[k])
    # binding cord
    for (x, y) in [(7, 17), (8, 16), (9, 16), (8, 18), (9, 17), (10, 15)]:
        s.put(x, y, C("6a2a1c"))
    s.outline(C("1e2022"))
    return s


def reishi_lamp_item():
    """Stone foot and cap, glass cage, a glowing blue Reishi Crystal inside."""
    s = Sprite(32)
    stone = ramp("d8dade", "b0b4ba", "84888e", "585c62")
    for (x0, x1, y0, y1) in [(8, 23, 26, 29), (7, 24, 5, 8), (14, 17, 2, 4)]:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                k = 1 if y > y0 else 0
                if x == x1 or y == y1:
                    k = 2
                s.put(x, y, stone[k])
    # glass cage
    for y in range(9, 26):
        for x in range(9, 23):
            s.put(x, y, C("bfe6f4", 110))
    for x in (9, 22):
        for y in range(9, 26):
            s.put(x, y, stone[2])
    for x in (15, 16):
        pass
    # crystal with glow
    glow = ramp("1a6ab0", "3aa8e8", "8ae0ff", "e8fcff")
    crystal = poly_set([(16, 10), (19, 15), (17, 24), (15, 24), (13, 15)])
    for (x, y) in crystal:
        k = 2
        if x < 15:
            k = 3
        elif x > 17:
            k = 1
        s.put(x, y, glow[k])
    for (x, y) in ellipse_set(16, 17, 6, 7):
        if (x, y) not in crystal and 10 <= x <= 21 and 9 <= y <= 25:
            s.put(x, y, C("7ad4f4", 150))
    s.outline(C("22262c"))
    return s


def denreishinki():
    """The Soul Reaper's phone: an open black flip phone, the screen showing a red Hollow marker."""
    s = Sprite(32)
    body = ramp("5a5a66", "34343e", "22222a", "141418")
    lower = poly_set([(9, 17), (19, 15), (23, 28), (13, 30)])
    upper = poly_set([(7, 3), (17, 1), (20, 14), (10, 16)])
    for shape in (upper, lower):
        for (x, y) in shape:
            k = 1
            if (x - 1, y) not in shape or (x, y - 1) not in shape:
                k = 0
            if (x + 1, y) not in shape or (x, y + 1) not in shape:
                k = 2
            s.put(x, y, body[k])
    # screen
    scr = poly_set([(9, 5), (16, 4), (18, 12), (11, 13)])
    for (x, y) in scr:
        s.put(x, y, C("2a6a5a") if (x + y) % 5 else C("1e5a4a"))
    for (x, y) in [(13, 8), (14, 8), (13, 9), (14, 9)]:
        s.put(x, y, C("ff3a2a"))
    s.put(13, 8, C("ffb0a0"))
    for (x, y) in line_pts(10, 11, 16, 10):
        s.put(x, y, C("6ad0b0"))
    # keypad
    for row in range(3):
        for col in range(3):
            x, y = 13 + col * 2 + row // 2, 19 + row * 3
            s.put(x, y, C("a8a8b4"))
    # hinge
    for x in range(10, 20):
        s.put(x, 16, body[3])
    # strap
    for (x, y) in [(22, 27), (24, 28), (25, 26), (26, 24), (27, 22)]:
        s.put(x, y, C("c03030"))
    s.put(27, 21, C("f0d040"))
    s.outline(C("08080c"))
    return s


def gigai_charm():
    """An omamori pouch: purple brocade, gold knot, a small white human figure stitched on it."""
    s = Sprite(32)
    cloth = ramp("a88ad8", "7a5ab4", "54388a", "362060")
    pouch = {(x, y) for x in range(8, 24) for y in range(9, 29)}
    pouch -= {(8, 9), (23, 9), (8, 28), (23, 28), (9, 9), (22, 9)}
    for (x, y) in pouch:
        k = 1
        if x <= 9 or y <= 10:
            k = 0
        if x >= 22 or y >= 27:
            k = 2
        if (x + y) % 6 == 0 and 1 <= k <= 1:
            k = 2
        s.put(x, y, cloth[k])
    # gold border and knot
    gold = ramp("fff0a0", "e8c040", "b08a20")
    for x in range(9, 23):
        s.put(x, 12, gold[1])
    for (x, y) in [(15, 4), (16, 4), (14, 5), (17, 5), (14, 6), (17, 6), (15, 7), (16, 7), (15, 8), (16, 8), (13, 9), (18, 9),
                   (12, 10), (19, 10)]:
        s.put(x, y, gold[1] if x < 16 else gold[2])
    s.put(15, 5, gold[0])
    # stitched figure (the gigai)
    white, wd = C("ffffff"), C("d8d4e4")
    for (x, y) in ellipse_set(15.5, 16, 1.6, 1.6):
        s.put(x, y, white)
    for y in range(18, 24):
        for x in range(14, 18):
            s.put(x, y, white if x < 16 else wd)
    for (x, y) in [(13, 19), (12, 20), (18, 19), (19, 20), (14, 24), (14, 25), (17, 24), (17, 25)]:
        s.put(x, y, white)
    s.outline(C("1c1030"))
    return s


def soul_glove():
    """Rukia's soul glove: a red glove seen from the back of the hand, fingers up and the thumb out to the
    side, a turned-down cuff, and on the back of the hand the white skull with flames rising round it."""
    s = Sprite(32)
    red = ramp("ff8a76", "e8483a", "c42a26", "8e1a1c", "5a0e12")
    # fingers: four rounded columns with a dark crease between each
    fingers = set()
    for i, (fx, top) in enumerate(((8, 7), (12, 4), (16, 3), (20, 6))):
        col = {(x, y) for x in range(fx, fx + 4) for y in range(top, 15)}
        col -= {(fx, top), (fx + 3, top)}                     # rounded tips
        fingers |= col
    back = poly_set([(8, 13), (23, 13), (23, 22), (21, 25), (10, 25), (8, 22)])
    thumb = poly_set([(8, 15), (3, 11), (2, 13), (5, 18), (8, 22)])
    hand = fingers | back | thumb
    for (x, y) in hand:
        k = max(1, min(2, dome(x, y, 15, 16, 11, 13)))
        if (x + 1, y) not in hand or (x, y + 1) not in hand:
            k = max(k, 3)
        elif (x - 1, y) not in hand or (x, y - 1) not in hand:
            k = max(0, k - 1)
        s.put(x, y, red[k + (1 if k == 3 else 0)])
    for fx, top in ((11, 8), (15, 5), (19, 7)):
        for y in range(top, 14):
            s.put(fx, y, red[4])                             # creases between the fingers
    for (x, y) in ((4, 13), (5, 14), (6, 15), (7, 16)):
        s.put(x, y, red[3])                                  # thumb crease
    for fx in (9, 13, 17, 21):
        s.put(fx, 13, red[3])                                # knuckle line
    # turned-down cuff, a darker red band with a white trim
    cuff = {(x, y) for x in range(7, 25) for y in range(25, 30)}
    for (x, y) in cuff:
        k = 2 if x < 16 else 3
        if y == 25:
            k = 1
        if x == 24 or y == 29:
            k = 4
        s.put(x, y, red[k])
    for x in range(7, 25):
        s.put(x, 26, C("f4efe8") if x < 20 else C("cfc8c0"))
    # emblem: a white skull, black eyes and teeth, white flames licking up round its crown
    w, ws = C("ffffff"), C("d4d0d8")
    flame = [".f.....f.f.", ".ff..f.ff..", "fff.ff.fff.", "ffffffffff.", ".ffffffff..", ]
    fl = {(10 + i, 9 + j) for j, row in enumerate(flame) for i, ch in enumerate(row) if ch == "f"}
    for (x, y) in fl:                                         # dark edge so the flames stand off the red
        for dx, dy in N4:
            q = (x + dx, y + dy)
            if q not in fl and s.has(*q):
                s.put(*q, red[4])
    for (x, y) in fl:
        s.put(x, y, C("ffffff") if y < 12 else C("ffe9a8"))
    skull = ellipse_set(15.0, 16.0, 4.0, 3.4) | {(x, y) for x in range(13, 18) for y in (19, 20)}
    for (x, y) in skull:
        for dx, dy in N4:
            q = (x + dx, y + dy)
            if q not in skull and q not in fl and s.has(*q):
                s.put(*q, red[4])
    for (x, y) in skull:
        s.put(x, y, w if x + y < 32 else ws)
    for p in ((12, 16), (13, 16), (16, 16), (17, 16), (13, 17), (16, 17)):
        s.put(*p, INK)                                       # eye sockets
    s.put(15, 18, INK)                                       # nose
    s.put(14, 20, INK)
    s.put(16, 20, INK)                                       # teeth
    s.outline(C("2a0608"))
    return s


def menos_cloak():
    """A black hooded cloak with a jagged hem and a white bone collar, like a Menos."""
    s = Sprite(32)
    blk = ramp("4a4a58", "2c2c36", "1c1c24", "101016")
    shape = poly_set([(16, 2), (22, 5), (26, 26), (6, 26), (10, 5)])
    hem = set()
    for x in range(6, 27):
        d = 2 + (3 if x % 4 < 2 else 0)
        for y in range(26, 26 + d):
            hem.add((x, y))
    sleeves = poly_set([(10, 8), (3, 22), (7, 23), (11, 14)]) | poly_set([(22, 8), (29, 22), (25, 23), (21, 14)])
    full = shape | hem | sleeves
    for (x, y) in full:
        k = 1
        if (x - 1, y) not in full or (x, y - 1) not in full:
            k = 0
        if (x + 1, y) not in full or (x, y + 1) not in full:
            k = 2
        if x in (13, 19) and y > 10:
            k = 2
        if x in (12, 18) and y > 10:
            k = 0 if k == 1 else k
        s.put(x, y, blk[k])
    # hood opening: dark void with a white mask glimpse
    for (x, y) in ellipse_set(16, 7, 3.4, 3.2):
        s.put(x, y, blk[3])
    for (x, y) in [(15, 7), (17, 7), (16, 9)]:
        s.put(x, y, C("e8e4d8"))
    # spiky bone collar
    bone = C("f0ece0")
    for i, x in enumerate(range(10, 23)):
        s.put(x, 11, bone if x % 2 else C("c8c2b2"))
        if x % 3 == 1:
            s.put(x, 12, bone)
            s.put(x, 13, C("c8c2b2"))
    s.outline(C("060608"))
    return s


def paper_lantern_item():
    """A red chochin paper lantern with black lacquer caps and a hanging cord."""
    s = Sprite(32)
    red = ramp("ff8a6a", "e04a32", "b02a1e", "761612")
    body = ellipse_set(16, 17, 9.5, 10)
    body = {(x, y) for (x, y) in body if 9 <= y <= 25}
    fill_dome(s, body, red, 13, 13, 10, 10)
    for y in range(10, 26, 3):
        for x in range(4, 29):
            if (x, y) in body:
                s.put(x, y, red[3] if x > 16 else red[2])
    # white band with an ink mark
    for y in (16, 17, 18):
        for x in range(4, 29):
            if (x, y) in body:
                s.put(x, y, C("fff4e8") if x < 21 else C("e0d4c4"))
    for (x, y) in [(15, 16), (16, 16), (17, 16), (16, 17), (15, 18), (17, 18)]:
        s.put(x, y, INK)
    cap = ramp("4a4a52", "26262c", "141418")
    for y in (7, 8):
        for x in range(11, 22):
            s.put(x, y, cap[0] if y == 7 else cap[1])
    for y in (26, 27):
        for x in range(11, 22):
            s.put(x, y, cap[1] if y == 26 else cap[2])
    s.outline(C("2a0806"))
    for y in range(2, 7):
        s.put(16, y, C("c8a870"))
    s.put(15, 2, C("c8a870"))
    s.put(17, 2, C("c8a870"))
    # tassel
    for y in range(28, 31):
        s.put(16, y, C("f0c040"))
    return s


KON_TAN = ramp("f4c27e", "e0a256", "bc7e38", "8a5622")     # the plush item icon: orange-tan, as mod_soul_kon


def kon_plush_item():
    """Kon: the stuffed lion, sitting, big head with a mane fringe, open grin."""
    s = Sprite(32)
    body = KON_TAN
    mane = ramp("9c6638", "7c4a24", "5c3416", "3a200a")     # dark brown mane ring (matches the mod_soul_kon model)
    # mane ring behind the head
    ring = ellipse_set(16, 12, 11, 10)
    fill_dome(s, ring, mane, 13, 9, 11, 10)
    for (x, y) in ring:
        ang = math.atan2(y - 12, x - 16)
        if int((ang + math.pi) * 3) % 2 == 0 and math.hypot(x - 16, (y - 12) * 1.1) > 8.5:
            s.put(x, y, mane[2])
    head = ellipse_set(16, 13, 8.2, 7.4)
    fill_dome(s, head, body, 14, 11, 8, 7)
    # body and limbs
    bodyset = ellipse_set(16, 25, 6.5, 5)
    for (x, y) in bodyset:
        if y >= 21:
            s.put(x, y, body[dome(x, y, 14, 23, 6.5, 5)])
    for (x, y) in ellipse_set(16, 26, 3.2, 2.6):
        s.put(x, y, C("fff8d8"))
    for (cx, cy) in [(8, 23), (24, 23), (11, 29), (21, 29)]:
        for (x, y) in ellipse_set(cx, cy, 2.4, 2):
            s.put(x, y, body[1] if x < cx else body[2])
    # ears
    for (cx, cy) in [(9, 5), (23, 5)]:
        for (x, y) in ellipse_set(cx, cy, 2.2, 2.2):
            s.put(x, y, mane[1])
        s.put(cx, cy, mane[3])
    # face: big black eyes, light muzzle, open grin
    for (ex, ey) in [(12, 11), (19, 11)]:
        for (x, y) in [(ex, ey), (ex + 1, ey), (ex, ey + 1), (ex + 1, ey + 1)]:
            s.put(x, y, INK)
        s.put(ex, ey, C("ffffff"))
    for (x, y) in ellipse_set(16, 16, 4, 2.6):
        s.put(x, y, C("fff6d0"))
    for (x, y) in [(15, 14), (16, 14), (17, 14)]:
        s.put(x, y, C("8a4a2a"))
    for x in range(13, 20):
        s.put(x, 17, C("6a1a1a"))
    for x in range(14, 19):
        s.put(x, 18, C("c03a3a"))
    s.put(13, 16, C("6a1a1a"))
    s.put(19, 16, C("6a1a1a"))
    # stitched seam on the belly (he is a stuffed toy)
    for y in (22, 24):
        s.put(16, y, C("8a5a26"))
    s.outline(C("3a2406"))
    return s


ITEMS = {
    "rice": rice,
    "cooked_rice": cooked_rice,
    "onigiri": onigiri,
    "taiyaki": taiyaki,
    "dango": dango,
    "ohagi": ohagi,
    "amanatto": amanatto,
    "water_jug": water_jug,
    "sake_gourd": sake_gourd,
    "candy_jar": candy_jar,
    "hollow_bait": hollow_bait,
    "fang_whetstone": fang_whetstone,
    "reishi_lamp": reishi_lamp_item,
    "denreishinki": denreishinki,
    "gigai_charm": gigai_charm,
    "soul_glove": soul_glove,
    "menos_cloak": menos_cloak,
    "paper_lantern": paper_lantern_item,
    "kon_plush": kon_plush_item,
}


# =========================================================================== blocks (16x16)

def rice_stage(n):
    """Crop cross texture: 0 shoots, 1 tillers, 2 green heads, 3 golden heads drooping."""
    s = Sprite(16)
    g = ramp("9ad060", "6aa838", "467c22", "2e5416")
    gold = ramp("fff0a0", "e8c450", "b8902c", "7a5a14")
    heights = [6, 10, 13, 14][n]
    xs = [2, 5, 7, 10, 13] if n else [3, 7, 11]
    for i, x in enumerate(xs):
        h = heights - (i % 2) * 2
        lean = (1 if i % 2 else -1) if n >= 2 else 0
        for k in range(h):
            y = 15 - k
            xx = x + (lean if k > h * 0.6 else 0)
            s.put(xx, y, g[1] if k % 3 else g[2])
            if k == h - 1:
                s.put(xx, y, g[0])
        if n >= 2:
            pal = gold if n == 3 else g
            hx = x + lean
            top = 15 - h
            for j in range(4 if n == 3 else 3):
                gx = hx + (lean if n == 3 else 0) * (j // 2 + 1)
                gy = top + 1 + j + (1 if n == 3 else 0)
                s.put(gx, gy, pal[0] if j == 0 else pal[1])
                s.put(gx + (1 if lean >= 0 else -1), gy, pal[2])
    # a blade or two of leaf
    for (x, y) in line_pts(4, 15, 1, 15 - heights // 2):
        s.put(x, y, g[2])
    for (x, y) in line_pts(11, 15, 14, 15 - heights // 2):
        s.put(x, y, g[2])
    return s


def reishi_lamp_stone():
    s = Sprite(16)
    rng = random.Random(3)
    pal = ramp("dadde2", "c0c4ca", "a4a8b0", "868a92")
    g = rank_quantize(tile_noise(rng, 16, 1), [2, 5, 5, 2])
    for y in range(16):
        for x in range(16):
            s.put(x, y, pal[3 - g[y][x]] if g[y][x] < 3 else pal[0])
    for x in range(16):
        s.put(x, 0, pal[0])
        s.put(x, 15, pal[3])
    return s


def reishi_lamp_glass():
    """Glass cage: stone frame at the edges (UV 4..12, 4..14 is used), clear panes, a faint glow."""
    s = Sprite(16)
    frame = C("8a8e96")
    for y in range(16):
        for x in range(16):
            s.put(x, y, C("bfe8f8", 70))
    for y in range(16):
        for x in (4, 11):
            s.put(x, y, frame)
    for x in range(4, 12):
        s.put(x, 4, frame)
        s.put(x, 13, C("6a6e76"))
    for y in range(5, 13):
        s.put(5, y, C("e8faff", 120))
    return s


def reishi_lamp_crystal():
    s = Sprite(16)
    glow = ramp("1a6ab0", "3aa8e8", "8ae0ff", "e8fcff")
    for y in range(16):
        for x in range(16):
            k = 2 if (x + y) % 5 else 3
            if x % 4 == 3:
                k = 1
            s.put(x, y, glow[k])
    return s


def hollow_bait_bone():
    s = Sprite(16)
    bone = ramp("ffffff", "ece8dc", "d2ccbc", "aaa290")
    rng = random.Random(4)
    for y in range(16):
        for x in range(16):
            k = 1 + (1 if rng.random() < 0.25 else 0)
            if y in (0, 1):
                k = 0
            s.put(x, y, bone[k])
    for (x, y) in line_pts(2, 3, 13, 12):
        s.put(x, y, C("c22a22"))
    return s


def hollow_bait_flesh():
    s = Sprite(16)
    flesh = ramp("a8b070", "7a8048", "56582e", "36381a")
    rng = random.Random(8)
    g = rank_quantize(tile_noise(rng, 16, 1), [2, 5, 5, 3])
    for y in range(16):
        for x in range(16):
            s.put(x, y, flesh[g[y][x]])
            if rng.random() < 0.07:
                s.put(x, y, C("8a3a30"))
    return s


def tatami():
    """Woven igusa straw with dark cloth borders (heri) along two edges."""
    s = Sprite(16)
    straw = ramp("cfd49a", "b6be7c", "9ca464", "828a4e")
    for y in range(16):
        for x in range(16):
            k = 1 if x % 2 == 0 else 2
            if y % 4 == 0:
                k = 0 if x % 2 else 1
            if (x * 7 + y * 3) % 13 == 0:
                k = 3
            s.put(x, y, straw[k])
    heri, heri_d = C("2a3a2c"), C("1a261c")
    for x in range(16):
        s.put(x, 0, heri)
        s.put(x, 1, heri_d)
        s.put(x, 14, heri)
        s.put(x, 15, heri_d)
        if x % 3 == 0:
            s.put(x, 0, C("4a5a4a"))
            s.put(x, 14, C("4a5a4a"))
    return s


def paper_lantern_paper():
    """Red paper with ribs (UV 4..12 x 2..13 is used), a white band with an ink mark."""
    s = Sprite(16)
    red = ramp("ff8a6a", "e04a32", "b02a1e", "761612")
    for y in range(16):
        for x in range(16):
            k = 1
            if x <= 5:
                k = 0
            if x >= 10:
                k = 2
            if y % 3 == 2:
                k = 3 if x >= 8 else 2
            s.put(x, y, red[k])
    for y in (7, 8):
        for x in range(16):
            s.put(x, y, C("fff4e8") if x < 10 else C("e0d4c4"))
    for (x, y) in [(7, 7), (8, 7), (7, 8), (9, 8)]:
        s.put(x, y, INK)
    return s


def paper_lantern_cap():
    s = Sprite(16)
    cap = ramp("4a4a52", "26262c", "141418")
    for y in range(16):
        for x in range(16):
            s.put(x, y, cap[1] if (x + y) % 5 else cap[0])
    return s


def division_banner_wood():
    s = Sprite(16)
    wood = ramp("5a3a24", "442a1a", "301c10", "22140a")
    for y in range(16):
        for x in range(16):
            k = 1 + ((x + (y // 5)) % 3 == 0)
            s.put(x, y, wood[k])
    for y in range(16):
        s.put(0, y, wood[0])
    return s


# Numeral glyphs on a 9x9 grid ('#' = ink), drawn for this mod. 11-13 stack a small ten over a small unit.
GLYPHS = {
    1: ["         ", "         ", "         ", "         ", "########.", "        #", "         ", "         ", "         "],
    2: ["         ", "  #####  ", "         ", "         ", "         ", "         ", "#########", "         ", "         "],
    3: [" ####### ", "         ", "         ", "  #####  ", "         ", "         ", "         ", "#########", "         "],
    4: ["#########", "#  # #  #", "#  # #  #", "#  # #  #", "# #  ## #", "##     ##", "#       #", "#########", "#       #"],
    5: [" ####### ", "   #     ", "   #     ", " ###### ", "  #   #  ", "  #   #  ", "  #   #  ", "#########", "         "],
    6: ["    #    ", "     #   ", "#########", "         ", "   #  #  ", "  #    # ", " #      #", "#        ", "         "],
    7: ["   #     ", "   #   ##", "   ####  ", "####     ", "   #     ", "   #     ", "   #     ", "   #    #", "    #### "],
    8: ["   #  #  ", "   #  #  ", "   #  #  ", "   #   # ", "  #    # ", "  #     #", " #      #", "#        ", "         "],
    9: ["   #     ", "   #     ", "######   ", "   #  #  ", "   #  #  ", "  #   #  ", "  #   #  ", " #    # #", "#      ##"],
    10: ["    #    ", "    #    ", "    #    ", "#########", "    #    ", "    #    ", "    #    ", "    #    ", "    #    "],
}
SMALL_TEN = ["   #   ", "#######", "   #   ", "   #   "]
SMALL_UNITS = {
    1: ["       ", "       ", "#######", "       ", "       "],
    2: ["       ", " ##### ", "       ", "       ", "#######"],
    3: [" ##### ", "       ", "  ###  ", "       ", "#######"],
}


def division_banner(n):
    """White cloth (UV 1..15 x 2..15 is used) with a black border band and the division numeral in ink."""
    s = Sprite(16)
    cloth = ramp("ffffff", "f2f2f0", "dcdcd8", "c4c4be")
    for y in range(16):
        for x in range(16):
            k = 1
            if x <= 2:
                k = 0
            if x >= 13:
                k = 2
            if x in (5, 10) and y > 3:
                k = 2                 # soft vertical folds
            s.put(x, y, cloth[k])
    for x in range(16):
        s.put(x, 2, C("1e1e26"))      # top hem band
        s.put(x, 15, C("2c2c34"))
    ink = INK
    if n <= 10:
        g = GLYPHS[n]
        for j, row in enumerate(g):
            for i, ch in enumerate(row):
                if ch == "#":
                    s.put(4 + i, 4 + j, ink)
    else:
        for j, row in enumerate(SMALL_TEN):
            for i, ch in enumerate(row):
                if ch == "#":
                    s.put(5 + i, 4 + j, ink)
        for j, row in enumerate(SMALL_UNITS[n - 10]):
            for i, ch in enumerate(row):
                if ch == "#":
                    s.put(5 + i, 9 + j, ink)
    return s


def zanpakuto_stand():
    """Black lacquered wood with a faint red-brown grain and a gold edge line."""
    s = Sprite(16)
    lac = ramp("3a2a26", "241816", "180e0e", "100808")
    for y in range(16):
        for x in range(16):
            k = 1
            if (y + x // 6) % 5 == 0:
                k = 0
            if (y * 3 + x) % 11 == 0:
                k = 2
            s.put(x, y, lac[k])
    for x in range(16):
        s.put(x, 0, C("6a5020"))
    return s


def kon_plush_block():
    """Atlas for the Kon plush model: face (0..8 x 0..7), fur (8..16 x 0..8), belly (0..6 x 8..14),
    paws (6..8 x 8..13), mane / ear insides / tail tuft (8..16 x 8..16). Orange-tan fur and a dark brown
    mane, the same palette as the plush item icon and the mod_soul_kon model."""
    s = Sprite(16)
    fur = KON_TAN
    mane = ramp("9c6638", "7c4a24", "5c3416", "3a200a")
    cream = C("fff6d0")
    for y in range(16):
        for x in range(16):
            s.put(x, y, fur[1])                              # the unused corner too, so the tile is opaque
    for y in range(8):
        for x in range(8, 16):
            k = 1 if (x + y * 3) % 5 else 2                  # short plush fur: a soft two-tone nap
            if (x * 7 + y * 3) % 11 == 0:
                k = 0
            s.put(x, y, fur[k])
    for y in range(8, 16):
        for x in range(8, 16):
            s.put(x, y, mane[1] if (x * 2 + y) % 3 else mane[2])
            if (x + y * 2) % 7 == 0:
                s.put(x, y, mane[0])
    for y in range(8, 14):
        for x in range(0, 6):
            s.put(x, y, cream if 1 <= x <= 4 and y >= 9 else fur[1])
    s.put(2, 12, fur[3])                                     # belly-button stitch
    s.put(3, 12, fur[3])
    for y in range(8, 13):
        for x in range(6, 8):
            s.put(x, y, fur[2] if y < 11 else C("e8a8a0"))   # paw, pink pad
    # face (8 wide x 7 tall)
    face = [
        "yyyyyyyy",
        "yKwyyKwy",
        "yKKyyKKy",
        "yymnnmyy",
        "ymddddmy",
        "yymrrmyy",
        "zzzzzzzz",
    ]
    pal = {"y": fur[1], "z": fur[2], "K": INK, "w": C("ffffff"), "m": cream, "n": C("8a4a2a"), "d": C("6a1a1a"),
           "r": C("c03a3a")}
    s.stamp(face, pal, 0, 0)
    return s


BLOCKS = {
    "rice_stage0": lambda: rice_stage(0),
    "rice_stage1": lambda: rice_stage(1),
    "rice_stage2": lambda: rice_stage(2),
    "rice_stage3": lambda: rice_stage(3),
    "reishi_lamp_stone": reishi_lamp_stone,
    "reishi_lamp_glass": reishi_lamp_glass,
    "reishi_lamp_crystal": reishi_lamp_crystal,
    "hollow_bait_bone": hollow_bait_bone,
    "hollow_bait_flesh": hollow_bait_flesh,
    "tatami": tatami,
    "paper_lantern_paper": paper_lantern_paper,
    "paper_lantern_cap": paper_lantern_cap,
    "division_banner_wood": division_banner_wood,
    "zanpakuto_stand": zanpakuto_stand,
    "kon_plush": kon_plush_block,
}
for _n in range(1, 14):
    BLOCKS[f"division_banner_{_n}"] = (lambda k: (lambda: division_banner(k)))(_n)


# =========================================================================== more crops and kitchen (section 11),
# Squad 4 medicine (section 15)

def leaf_set(bx, by, ang, length, width, power=0.8):
    """Pixels of a pointed leaf from base (bx, by) along angle ang (degrees, 0 = right, -90 = up).
    -> {(x, y): (t along 0..1, s across: negative = left of the tip direction)}."""
    a = math.radians(ang)
    dx, dy = math.cos(a), math.sin(a)
    out = {}
    r = int(length + width + 2)
    for y in range(int(by) - r, int(by) + r + 1):
        for x in range(int(bx) - r, int(bx) + r + 1):
            px, py = x - bx, y - by
            t = (px * dx + py * dy) / length
            s = px * -dy + py * dx
            if 0 <= t <= 1:
                w = width * math.sin(math.pi * min(1.0, t * 1.15)) ** power if t < 0.87 else width * (1 - t) * 3.2
                if abs(s) <= w:
                    out[(x, y)] = (t, s)
    return out


def draw_leaf(s, bx, by, ang, length, width, pal, rib=True):
    """pal: light, mid, dark, deep. The half facing up-left is lit, a light midrib, dark edge on the shadow side."""
    pts = leaf_set(bx, by, ang, length, width)
    a = math.radians(ang)
    # the across-axis points (-sin, cos); its side facing up-left (negative x+y) is lit
    lit_sign = -1 if (-math.sin(a) + math.cos(a)) > 0 else 1
    for (x, y), (t, sv) in pts.items():
        k = 1 if sv * lit_sign >= 0 else 2
        if rib and abs(sv) < 0.5 and t < 0.9:
            k = 0
        if (x + 1, y) not in pts and (x, y + 1) not in pts:
            k = 3
        s.put(x, y, pal[k])
    return set(pts)


PERSIMMON = ramp("ffc878", "f48a24", "c85a10", "883408")
CALYX = ramp("9cc060", "5e8a2c", "3c601a", "243c0e")


def persimmon():
    """A squat orange kaki with its four-lobed green calyx and a stub of stem."""
    s = Sprite(32)
    body = ellipse_set(16, 18.5, 11.5, 9.5)
    fill_dome(s, body, PERSIMMON, 13, 15, 12, 10)
    for y in range(13, 27):               # faint vertical lobing
        for x in (11, 21):
            if (x, y) in body and s.get(x, y) != PERSIMMON[0]:
                s.put(x, y, PERSIMMON[2])
    s.put(10, 14, C("fff0c0"))
    s.put(11, 13, C("fff0c0"))
    s.put(10, 15, PERSIMMON[0])
    for (ex, ey, rx, ry) in [(11.5, 10, 4, 1.8), (20.5, 10, 4, 1.8), (16, 8, 2, 2.2), (16, 11.5, 2.4, 1.6)]:
        for (x, y) in ellipse_set(ex, ey, rx, ry):
            s.put(x, y, CALYX[1] if y < ey else CALYX[2])
    for (x, y) in [(15, 4), (16, 4), (15, 5), (16, 5), (15, 6), (16, 6), (15, 7)]:
        s.put(x, y, C("6a4a22") if x == 15 else C("4a3014"))
    s.put(12, 9, CALYX[0])
    s.put(19, 9, CALYX[0])
    s.outline(C("3a1804"))
    return s


def dried_persimmon():
    """Hoshigaki: a flattened, wrinkled amber-brown persimmon dusted with white sugar bloom, hung by a string."""
    s = Sprite(32)
    br = ramp("e0a060", "b86a2c", "8a4618", "5a2a0c")
    body = ellipse_set(16, 19, 10.5, 9)
    for (x, y) in list(body):
        if (x + y * 3) % 11 == 0 and ((x + 1, y) not in body or (x - 1, y) not in body):
            body.discard((x, y))          # a ragged, shrunken rim
    fill_dome(s, body, br, 13, 16, 11, 9)
    rng = random.Random(7)
    for k in range(6):                    # wrinkles curving round the fruit
        x0 = 9 + k * 3
        for y in range(12, 27):
            x = x0 + round(math.sin((y + k) * 0.6))
            if (x, y) in body and rng.random() < 0.75:
                s.put(x, y, br[3] if (y + k) % 3 else br[2])
    for _ in range(26):                   # white sugar bloom
        x, y = rng.randint(7, 25), rng.randint(11, 27)
        if (x, y) in body:
            s.put(x, y, C("f6efe4") if rng.random() < 0.6 else C("e2d2bc"))
    for (x, y) in [(15, 9), (16, 9), (15, 10), (16, 10)]:
        s.put(x, y, CALYX[3])
    s.outline(C("2e1406"))
    for (x, y) in line_pts(16, 8, 13, 2) + line_pts(13, 2, 19, 1):
        s.put(x, y, C("e8dcb8"))
    return s


TEA = ramp("b4e070", "6cae38", "3e7a22", "234a12")


def tea_leaves():
    """A tip of the tea bush: a silvery bud and three glossy serrated leaves."""
    s = Sprite(32)
    for (bx, by, ang, ln, w) in [(14, 25, -125, 15, 4.2), (14, 25, -55, 16, 4.6), (14, 25, -5, 13, 4.0)]:
        draw_leaf(s, bx, by, ang, ln, w, TEA)
    for (x, y) in list(s.px):             # serrated edges
        if (x * 5 + y * 3) % 7 == 0 and not all(s.has(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            s.put(x, y, None)
    for (x, y) in leaf_set(14, 24, -88, 9, 1.8):
        s.put(x, y, C("d6f0b0") if x <= 14 else C("a8d07a"))
    for (x, y) in line_pts(14, 25, 11, 30):
        s.put(x, y, C("7a8a3a"))
    s.outline(C("142a08"))
    return s


def dried_tea():
    """A small heap of dark, needle-rolled sencha on a square of paper."""
    s = Sprite(32)
    paper = ramp("fbf6ea", "ece2cc", "cfc2a4")
    for (x, y) in poly_set([(3, 22), (15, 17), (29, 22), (16, 29)]):
        s.put(x, y, paper[0] if x + y < 32 else paper[1] if y < 26 else paper[2])
    tea = [C("5a7a32"), C("3e5a22"), C("2a4016"), C("6e8c3c"), C("1c2c0e")]
    rng = random.Random(11)
    heap = {(x, y) for (x, y) in ellipse_set(16, 20, 10, 6.5) if y <= 23}
    for (x, y) in heap:
        s.put(x, y, tea[2])
    for _ in range(60):                   # needles
        x, y = rng.randint(7, 25), rng.randint(14, 24)
        if (x, y) not in heap:
            continue
        ln = rng.randint(2, 4)
        d = rng.choice([(1, 0), (1, 1), (1, -1)])
        lit = y < 18 or x < 13
        for i in range(ln):
            p = (x + d[0] * i, y + d[1] * i)
            if p in heap:
                s.put(*p, tea[3] if lit and i == 0 else tea[0] if lit else tea[1])
    for (x, y) in heap:
        if (x, y + 1) not in heap:
            s.put(x, y, tea[4])
    s.outline(C("1c160c"))
    return s


def green_tea():
    """A yunomi of green tea: tall handleless cup, dark glazed top, pale jade tea, a curl of steam."""
    s = Sprite(32)
    cup = ramp("e8dcc8", "c8b49a", "9a8268", "6a5440")
    glaze = ramp("6a7c8a", "48586a", "34404e", "222a34")
    body = set()
    for y in range(12, 29):
        w = 8 - max(0, y - 25) * 0.8
        for x in range(int(16 - w), int(16 + w) + 1):
            body.add((x, y))
    for (x, y) in body:
        k = 1
        if x <= 10:
            k = 0
        if x >= 21:
            k = 2
        if y >= 27:
            k = 3 if x > 16 else 2
        s.put(x, y, cup[k] if y >= 17 else glaze[min(3, k)])
    for x, ln in [(9, 2), (12, 3), (15, 1), (18, 2), (21, 3)]:   # glaze drips over the clay
        for y in range(17, 17 + ln):
            if (x, y) in body:
                s.put(x, y, glaze[1])
    for (x, y) in ellipse_set(16, 12, 7, 2):
        s.put(x, y, C("c8e090") if x < 15 else C("98c060"))
    s.outline(C("201810"))
    for (x, y) in [(13, 9), (12, 8), (12, 7), (13, 6), (13, 5), (12, 4), (19, 8), (20, 7), (20, 6), (19, 5), (19, 4)]:
        s.put(x, y, C("eef4f0", 170))
    return s


DAIKON = ramp("ffffff", "eef0ea", "c8ccc0", "9aa092")
DAIKON_LEAF = ramp("a8d878", "5e9e34", "3a6e1e", "22440e")


def daikon_shape(s, wilt=0.0, pal=DAIKON, leaves=True):
    """A long white radish lying from top-left (leaf end) to bottom-right (thin tip)."""
    curve = bezier((9, 10), (18, 16 + wilt * 3), (27, 28), 80)
    body = set()
    for i, (cx, cy) in enumerate(curve):
        t = i / (len(curve) - 1)
        r = 4.6 * (1 - t) ** 0.6 + 0.6 - wilt * 1.2 * (1 - t)
        for (x, y) in ellipse_set(cx, cy, max(0.7, r), max(0.7, r)):
            body.add((x, y))
    for (x, y) in body:
        _, d, _ = nearest_on_curve(curve, x, y)
        k = 1
        if d < -1.5:
            k = 0
        elif d > 1.5:
            k = 2
        if (x + 1, y + 1) not in body:
            k = 3
        s.put(x, y, pal[k])
    for t in (0.3, 0.45, 0.6, 0.75):      # faint root rings
        cx, cy = curve[int(t * 80)]
        s.put(round(cx) + 1, round(cy) - 1, pal[2])
        s.put(round(cx), round(cy), pal[2])
    if leaves:
        for (x, y) in body:               # pale green shoulder
            if x + y < 21:
                s.put(x, y, C("d8ecb0") if x + y < 19 else C("bcd892"))
        for (bx, by, ang, ln, w) in [(8, 9, -100, 8, 2.6), (8, 9, -140, 9, 2.8), (8, 9, -175, 7, 2.4), (9, 8, -70, 7, 2.2)]:
            draw_leaf(s, bx, by, ang, ln, w, DAIKON_LEAF)
    return body


def daikon():
    """A daikon: long white root, pale green shoulder, a tuft of leaves."""
    s = Sprite(32)
    daikon_shape(s)
    s.outline(C("3a4030"))
    return s


def dried_daikon():
    """Daikon hung to dry: shrunken, bent, wrinkled, gone a warm straw colour."""
    s = Sprite(32)
    pal = ramp("f4e6c0", "dcc490", "b49a62", "7e6a3a")
    body = daikon_shape(s, wilt=1.0, pal=pal, leaves=False)
    rng = random.Random(3)
    for (x, y) in body:
        if rng.random() < 0.16:
            s.put(x, y, pal[2])
    for (x, y) in [(7, 8), (6, 7), (5, 6), (6, 5), (8, 7)]:
        s.put(x, y, C("7a6a2a"))
    s.outline(C("3a2e14"))
    for (x, y) in line_pts(7, 7, 4, 2):
        s.put(x, y, C("d8c890"))
    return s


def takuan():
    """Takuan: three bright yellow pickled daikon rounds fanned out, the cut rings showing."""
    s = Sprite(32)
    yel = ramp("fff4a0", "f8d838", "d8a818", "a07a0c")
    for (cx, cy) in [(10, 19), (16, 16), (22, 13)]:
        rim = ellipse_set(cx, cy, 6.5, 6.5)
        for (x, y) in rim:
            if (x + 1, y + 1) not in rim:
                s.put(x + 1, y + 1, yel[3])   # thickness of the slice
        for (x, y) in rim:
            d = math.hypot(x - cx, y - cy)
            k = 1
            if d > 5.2:
                k = 2
            elif x + y < cx + cy - 4:
                k = 0
            if abs(d - 3.3) < 0.5:
                k = 2
            s.put(x, y, yel[k])
    s.outline(C("4a3404"))
    return s


def bean_heap(beans, hilum, edge):
    s = Sprite(32)
    spots = [(8, 22), (13, 23), (18, 23), (23, 22), (10, 18), (15, 19), (20, 18), (25, 18), (12, 14), (17, 14),
             (22, 14), (15, 10), (19, 10)]
    for (cx, cy) in spots:
        rx, ry = 3.0, 2.3
        ov = ellipse_set(cx, cy, rx, ry)
        fill_dome(s, ov, beans, cx - 0.6, cy - 0.6, rx, ry)
        s.put(cx - 1, cy - 1, beans[0])
        if hilum:
            s.put(cx, cy + 1, hilum)
            s.put(cx + 1, cy + 1, hilum)
    s.outline(edge)
    return s


def azuki_beans():
    """A small heap of glossy dark-red azuki beans, each with its white keel line."""
    return bean_heap(ramp("c0505a", "8a2030", "601420", "3a0a12"), C("f0e8e0"), C("1e0a08"))


def soybeans():
    """A small heap of round pale-gold soybeans with brown hila."""
    return bean_heap(ramp("fff0c0", "e8cc84", "c0a058", "8a7034"), C("7a5428"), C("3a2a10"))


TOFU = ramp("ffffff", "f6f3ea", "dedad0", "b8b2a2")


def iso_block(s, x0, y0, w, h, d, top, left, right):
    """A small isometric block. (x0, y0) = top corner; w half width, d top-diamond depth, h side height."""
    for y in range(y0, y0 + d + h + 1):
        for x in range(x0 - w, x0 + w + 1):
            ty = abs(x - x0) / 2
            if y0 + ty <= y <= y0 + d - ty:
                s.put(x, y, top)
            elif y0 + d - ty < y <= y0 + d - ty + h:
                s.put(x, y, left if x < x0 else right)


def tofu():
    """A block of silken tofu on a dark little plate."""
    s = Sprite(32)
    plate = ramp("5a6a80", "3a4860", "28324a", "1a2032")
    for (x, y) in ellipse_set(16, 24, 14, 5):
        s.put(x, y, plate[1] if y < 24 else plate[2])
    for (x, y) in ellipse_set(16, 23.5, 11, 3.2):
        s.put(x, y, plate[0])
    iso_block(s, 16, 6, 11, 8, 11, TOFU[1], TOFU[2], TOFU[3])
    for x in range(5, 28):
        s.put(x, 6 + abs(x - 16) // 2, TOFU[0])
    for y in range(17, 26):
        s.put(16, y, C("ccc8bc"))
    s.outline(C("222838"))
    return s


def miso_soup():
    """Black lacquer owan, red inside, cloudy miso with tofu cubes, wakame and green onion."""
    s = Sprite(32)
    lac = ramp("4a3a3a", "2a1c1c", "1a1010", "100808")
    body = set()
    for y in range(13, 28):
        w = 13 - max(0, y - 19) * 1.05
        for x in range(int(16 - w), int(16 + w) + 1):
            body.add((x, y))
    for (x, y) in body:
        k = 1 if x > 9 else 0
        if x > 23 or y > 24:
            k = 2
        s.put(x, y, lac[k])
    for x in range(10, 23):
        s.put(x, 28, lac[2])
    for x in range(4, 29):                # gold rim line
        if (x, 16) in body:
            s.put(x, 16, C("b08a3a") if x % 3 else C("806020"))
    rim = ellipse_set(16, 13, 13, 4.2)
    soup = ellipse_set(16, 13, 11.5, 3.4)
    for (x, y) in rim:
        s.put(x, y, C("b02a24") if y <= 13 else lac[1])
    for (x, y) in soup:
        s.put(x, y, C("d8a860") if (x * 3 + y) % 5 else C("c08c48"))
    for (x, y) in [(11, 12), (12, 12), (11, 13), (12, 13), (19, 13), (20, 13), (19, 14), (20, 14), (15, 11), (16, 11)]:
        s.put(x, y, TOFU[1])
    for (x, y) in [(14, 14), (15, 14), (22, 12), (23, 12), (8, 13), (17, 12)]:
        s.put(x, y, C("2e4a1e"))
    for (x, y) in [(13, 11), (21, 11), (18, 15), (9, 12)]:
        s.put(x, y, C("8ed050"))
    s.outline(C("080404"))
    return s


ANKO = ramp("8a4048", "5e2028", "421620", "260a10")


def anko():
    """Tsubu-an: a glossy mound of red-bean paste with whole beans in it, in a small white dish."""
    s = Sprite(32)
    dish = ramp("ffffff", "e6e8ec", "c0c4cc", "8a90a0")
    for (x, y) in ellipse_set(16, 22, 13, 5.5):
        s.put(x, y, dish[1] if y < 22 else dish[2])
    for (x, y) in ellipse_set(16, 21, 10.5, 3.6):
        s.put(x, y, dish[0])
    mound = {(x, y) for (x, y) in ellipse_set(16, 19, 9.5, 8) if y <= 22}
    fill_dome(s, mound, ANKO, 13, 14, 9, 7)
    rng = random.Random(4)
    for _ in range(14):
        x, y = rng.randint(8, 24), rng.randint(12, 21)
        if (x, y) in mound and (x + 1, y) in mound:
            s.put(x, y, C("6e2a34"))
            s.put(x + 1, y, C("9a5060"))
    s.put(12, 13, C("c49aa0"))
    s.put(13, 13, C("b07c86"))
    s.outline(C("2a1018"))
    return s


MOCHI = ramp("ffffff", "f6f4ee", "dcd8cc", "b6b0a0")


def mochi():
    """Two soft round rice cakes, plump and dusted with starch."""
    s = Sprite(32)
    for (cx, cy, rx, ry) in [(21, 17, 8, 6.5), (11, 21, 8, 6.5)]:
        ov = ellipse_set(cx, cy, rx, ry)
        fill_dome(s, ov, MOCHI, cx - 2, cy - 2, rx, ry)
        rng = random.Random(cx)
        for (x, y) in ov:
            if rng.random() < 0.06:
                s.put(x, y, C("fffef8"))
    s.outline(C("6a6458"))
    return s


def daifuku():
    """A whole daifuku, faintly pink, and a cut half showing the dark anko inside."""
    s = Sprite(32)
    pink = ramp("ffffff", "fbeef0", "e8ccd2", "c09aa4")
    half = {(x, y) for (x, y) in ellipse_set(21, 16, 7.5, 7) if x >= 18}
    for (x, y) in half:
        s.put(x, y, pink[1] if y < 16 else pink[2])
    for (x, y) in ellipse_set(22, 16, 4.6, 4.8):
        if (x, y) in half and x >= 19:
            s.put(x, y, ANKO[1] if (x + y) % 4 else ANKO[2])
    for y in range(9, 24):
        if (18, y) in half:
            s.put(18, y, pink[0])
    whole = ellipse_set(11, 20, 8, 7)
    fill_dome(s, whole, pink, 9, 17, 8, 7)
    s.outline(C("4a2a30"))
    return s


LAC = ramp("4a3434", "2a1a1a", "1a0e0e", "0e0606")
LAC_RED = ramp("e05040", "b02a22", "841a16", "5a0e0c")


def bento_box():
    """A closed black-lacquer bento box with red sides, a thin gold line and a red cord."""
    s = Sprite(32)
    iso_block(s, 16, 6, 13, 8, 13, LAC[1], LAC_RED[2], LAC_RED[3])
    for x in range(3, 30):
        s.put(x, 6 + abs(x - 16) // 2, LAC[0])
    for x in range(3, 30):                # gold line round the lid
        s.put(x, 6 + 13 - abs(x - 16) // 2 + 2, C("c8a040"))
    for (x, y) in line_pts(6, 14, 23, 7) + line_pts(9, 9, 26, 15):
        s.put(x, y, C("e04838"))
    for (x, y) in [(15, 11), (16, 11), (16, 10), (17, 11)]:
        s.put(x, y, C("ff7060"))
    s.outline(C("080404"))
    return s


def bento():
    """An open bento from above: rice with an umeboshi, an onigiri, takuan, tofu and dried persimmon."""
    s = Sprite(32)
    for (x, y) in poly_set([(2, 8), (29, 8), (29, 27), (2, 27)]):
        s.put(x, y, LAC_RED[1])
    for (x, y) in poly_set([(3, 9), (28, 9), (28, 26), (3, 26)]):
        s.put(x, y, LAC[2])
    for x in range(2, 30):
        s.put(x, 8, LAC_RED[0])
    for (x0, y0, x1, y1) in [(4, 10, 15, 25), (17, 10, 27, 16), (17, 18, 27, 25)]:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                s.put(x, y, C("2a1414"))
    rng = random.Random(2)
    for y in range(10, 26):
        for x in range(4, 16):
            s.put(x, y, MOCHI[1] if rng.random() > 0.15 else MOCHI[2])
    for (x, y) in ellipse_set(9.5, 17.5, 2.2, 2.2):
        s.put(x, y, C("c82838"))
    s.put(9, 17, C("f06070"))
    for (x, y) in poly_set([(22, 10), (18, 16), (26, 16)]):
        s.put(x, y, MOCHI[1] if y < 14 else C("1e2a1c"))
    for (x, y) in ellipse_set(19.5, 21, 2.3, 2.3):
        s.put(x, y, C("f8d838") if (x + y) % 3 else C("d8a818"))
    for y in range(19, 23):
        for x in range(23, 27):
            s.put(x, y, TOFU[1] if x < 26 and y < 22 else TOFU[3])
    for (x, y) in ellipse_set(22.5, 24, 2.4, 1.4):
        s.put(x, y, C("b86a2c") if x < 23 else C("8a4618"))
    s.outline(C("0e0606"))
    return s


HERB = ramp("cfe8b8", "8ab870", "5a8a48", "36582a")
HERB_BLUE = [C("e8f0ff"), C("a8c0f0"), C("7894d8")]


def healing_herb():
    """A bundle of the healing herb: silvery-green sprigs with pale blue flower heads, tied with a cord."""
    s = Sprite(32)
    for (a, b) in [((15, 29), (9, 8)), ((16, 29), (16, 5)), ((17, 29), (23, 9))]:
        for (x, y) in line_pts(*a, *b):
            s.put(x, y, C("6a8a40"))
    for (bx, by, ang, ln, w) in [(13, 20, -150, 7, 2.2), (12, 15, -160, 6, 2.0), (18, 20, -30, 7, 2.2), (19, 15, -20, 6, 2.0),
                                 (16, 16, -120, 6, 1.8), (16, 13, -60, 6, 1.8), (14, 24, -170, 6, 2), (18, 24, -10, 6, 2)]:
        draw_leaf(s, bx, by, ang, ln, w, HERB)
    for (cx, cy) in [(9, 7), (16, 4), (23, 8)]:
        for (x, y) in ellipse_set(cx, cy, 2.4, 2.0):
            s.put(x, y, HERB_BLUE[1] if (x + y) % 2 else HERB_BLUE[2])
        s.put(cx - 1, cy - 1, HERB_BLUE[0])
    for x in range(13, 20):
        s.put(x, 25, C("e8dcb8"))
        s.put(x, 26, C("b8a878"))
    s.outline(C("1e2c14"))
    return s


def bandage():
    """A roll of white cotton bandage, its loose end trailing off in a curl."""
    s = Sprite(32)
    cloth = ramp("ffffff", "f2f0e8", "d8d4c8", "aca696")
    tail = set()
    for (cx, cy) in bezier((17, 21), (27, 28), (28, 15), 60):
        for dy in range(-2, 2):
            tail.add((round(cx), round(cy) + dy))
    for (x, y) in tail:
        s.put(x, y, cloth[1] if (x, y - 1) not in tail else cloth[2] if (x + y) % 6 else cloth[3])
    side = poly_set([(12, 7), (19, 7), (19, 25), (12, 25)])
    for (x, y) in side:
        s.put(x, y, cloth[1] if x < 17 else cloth[2])
    for x in (14, 17):                  # the edges of the wraps
        for y in range(8, 25):
            s.put(x, y, cloth[2] if x < 17 else cloth[3])
    for (x, y) in ellipse_set(12, 16, 5, 9):
        d = math.hypot((x - 12) / 5, (y - 16) / 9)
        ring = int(d * 6) % 2
        s.put(x, y, cloth[0] if ring else cloth[1])
    for (x, y) in ellipse_set(12, 16, 1.4, 2.6):
        s.put(x, y, C("8a8678"))
    s.outline(C("4a4840"))
    return s


def healing_salve():
    """A shallow round ceramic pot of green salve with a blue band, its lid leaning beside it."""
    s = Sprite(32)
    pot = ramp("f4f6f8", "d4dce6", "a6b2c2", "6e7a8e")
    for (x, y) in ellipse_set(25, 13, 4, 8):
        s.put(x, y, pot[1] if x < 25 else pot[2])
    for (x, y) in ellipse_set(25, 13, 2, 5):
        s.put(x, y, pot[0])
    for (x, y) in ellipse_set(14, 22, 10, 6):
        s.put(x, y, pot[1] if y < 22 else pot[2] if x < 20 else pot[3])
    for (x, y) in ellipse_set(14, 18, 10, 4):
        s.put(x, y, pot[0])
    salve = ramp("b8e8a8", "78c068", "4e9444", "2e6028")
    for (x, y) in ellipse_set(14, 18, 8, 3):
        s.put(x, y, salve[1] if x + y < 32 else salve[2])
    for (x, y) in [(10, 17), (11, 17), (12, 16)]:
        s.put(x, y, salve[0])
    for x in range(5, 24):
        y = 22 + int(round(math.sqrt(max(0, 1 - ((x - 14) / 10) ** 2)) * 3))
        s.put(x, y, C("3a64b0"))
    s.outline(C("2a3040"))
    return s


def antidote():
    """A small round flask of clear pale-violet antidote with a cork and a paper label."""
    s = Sprite(32)
    glass = ramp("f0f4ff", "c8d4ec", "98a8c8", "6a789a")
    liquid = ramp("e0c8f8", "b890e8", "8a60c8", "5e3a96")
    bulb = ellipse_set(16, 20, 9, 8.5)
    neck = {(x, y) for y in range(6, 13) for x in range(13, 19)}
    for (x, y) in bulb | neck:
        s.put(x, y, glass[1] if x < 17 else glass[2])
    for (x, y) in bulb:
        if y >= 17:
            k = 1 if x < 15 else 2
            if (x + 1, y + 1) not in bulb:
                k = 3
            s.put(x, y, liquid[k])
    for x in range(8, 25):
        if (x, 17) in bulb:
            s.put(x, 17, liquid[0])
    for (x, y) in [(11, 15), (11, 16), (12, 14), (10, 18), (10, 19)]:
        s.put(x, y, C("ffffff"))
    for y in range(3, 7):
        for x in range(13, 19):
            s.put(x, y, C("c49a5a") if x < 17 else C("94703a"))
    for y in range(20, 25):
        for x in range(13, 20):
            s.put(x, y, C("fbf4e4") if y > 20 else C("ece0c4"))
    for x in range(14, 19):
        s.put(x, 22, C("5a4a8a"))
    s.outline(C("262a3e"))
    return s


FLOWER_MARK = [C("c8d8ff"), C("6a8ae0"), C("3a54a8")]


def flower_mark(s, cx, cy):
    """A tiny five-petalled blue flower (a plain flower drawn for the mod)."""
    for (dx, dy) in [(0, -2), (2, -1), (1, 1), (-1, 1), (-2, -1)]:
        s.put(cx + dx, cy + dy, FLOWER_MARK[1])
    s.put(cx, cy, FLOWER_MARK[0])
    s.put(cx + 1, cy - 1, FLOWER_MARK[2])


def kaido_field_kit():
    """A white lacquered medicine case with a dark green band, a brass clasp and a blue flower mark."""
    s = Sprite(32)
    iso_block(s, 16, 7, 12, 10, 12, C("f4f2ec"), C("d6d2c6"), C("aaa496"))
    for x in range(4, 29):
        s.put(x, 7 + abs(x - 16) // 2, C("ffffff"))
    for x in range(4, 29):                # green band round the sides
        top = 7 + 12 - abs(x - 16) // 2
        for y in (top + 4, top + 5):
            s.put(x, y, C("2e6a3e") if x < 16 else C("1e4a2a"))
    for (x, y) in line_pts(10, 10, 21, 16) + line_pts(11, 10, 22, 16):
        s.put(x, y, C("2e6a3e"))
    for y in range(21, 25):
        s.put(16, y, C("d8b048"))
        s.put(17, y, C("a8862c"))
    flower_mark(s, 15, 12)
    s.outline(C("2a2820"))
    return s


def squad_four_satchel():
    """A cream canvas shoulder satchel with a brown leather flap and strap and a small blue flower mark."""
    s = Sprite(32)
    canvas = ramp("fbf6e8", "ece2c8", "cfc2a0", "a49674")
    leather = ramp("b07a48", "8a5a30", "643e1e", "40260e")
    for (x, y) in bezier((6, 14), (16, -4), (26, 14), 80):
        s.put(round(x), round(y), leather[1])
        s.put(round(x), round(y) + 1, leather[2])
    bag = poly_set([(4, 13), (28, 13), (27, 28), (5, 28)])
    for (x, y) in bag:
        k = 1
        if x < 8:
            k = 0
        if x > 24 or y > 26:
            k = 2
        s.put(x, y, canvas[k])
    flap = poly_set([(4, 13), (28, 13), (27, 21), (16, 23), (5, 21)])
    for (x, y) in flap:
        k = 1 if x < 22 else 2
        if y == 13:
            k = 0
        if (x, y + 1) not in flap:
            k = 3
        s.put(x, y, leather[k])
    for x in range(5, 28, 2):             # stitching
        if (x, 15) in flap:
            s.put(x, 15, leather[0])
    for (x, y) in [(15, 23), (16, 23), (15, 24), (16, 24), (16, 25)]:
        s.put(x, y, C("d8b048"))
    flower_mark(s, 16, 18)
    s.outline(C("2a1a0c"))
    return s


def drying_rack_item():
    """The rack: two posts and a bar with a persimmon, a daikon and another persimmon hanging."""
    s = Sprite(32)
    wood = ramp("e8cc90", "c8a060", "98743a", "6a4e22")
    for x0 in (3, 27):
        for y in range(4, 31):
            s.put(x0, y, wood[1])
            s.put(x0 + 1, y, wood[2])
    for x in range(3, 29):
        s.put(x, 5, wood[0])
        s.put(x, 6, wood[2])
        s.put(x, 27, wood[1])
    for cx in (9, 16, 23):
        for y in range(7, 11):
            s.put(cx, y, C("e8dcb8"))
    for cx in (9, 23):
        fill_dome(s, ellipse_set(cx, 15, 3.6, 4), PERSIMMON, cx - 1, 14, 3.6, 4)
        s.put(cx, 11, CALYX[2])
    for y in range(11, 24):
        w = 2 if y < 18 else 1 if y < 22 else 0
        for x in range(16 - w, 16 + w + 1):
            s.put(x, y, DAIKON[1] if x <= 16 else DAIKON[2])
    s.outline(C("2e2010"))
    return s


# --------------------------------------------------------------------------- Moon Lily goods (section 21.1)

MOON_GLOW = ramp("f4fbff", "cfe6ff", "9cc4f0", "6a94cc")


def crescent(s, cx, cy, r, c):
    """A small crescent moon: a disc with an offset disc cut out (opening to the upper right)."""
    for (x, y) in ellipse_set(cx, cy, r, r):
        if ((x - cx - r * 0.55) ** 2 + (y - cy + r * 0.35) ** 2) > (r * 0.85) ** 2:
            s.put(x, y, c)


def moon_salve():
    """A squat indigo-glazed pot brimming with pale, moonlit salve, a white lily petal on top, a silver crescent on its side."""
    s = Sprite(32)
    glaze = ramp("5a6ab0", "3e4c8e", "2c3670", "1c2250")
    for (x, y) in ellipse_set(16, 22, 11, 6):
        k = 1 if x < 12 else 2 if x < 22 else 3
        if y >= 26:
            k = 3
        s.put(x, y, glaze[k])
    for (x, y) in ellipse_set(16, 17, 11, 4):
        s.put(x, y, glaze[0] if x < 14 else glaze[1])
    for (x, y) in ellipse_set(16, 17, 9, 3):
        s.put(x, y, MOON_GLOW[1] if x + y < 32 else MOON_GLOW[2])
    for (x, y) in [(11, 16), (12, 16), (13, 15), (12, 17)]:
        s.put(x, y, MOON_GLOW[0])
    petal = ramp("ffffff", "eef2f8", "c8d0e0")
    for (x, y) in ellipse_set(19, 15, 3, 1.5):
        s.put(x, y, petal[0] if x < 19 else petal[1])
    for (x, y) in ellipse_set(21, 16, 2, 1.2):
        s.put(x, y, petal[1] if y < 16 else petal[2])
    crescent(s, 15, 23, 2.6, C("d8dce8"))
    s.outline(C("12142a"))
    for (x, y) in [(8, 12), (24, 11), (16, 10)]:          # motes of moonlight rising
        s.put(x, y, C("e8f4ff", 190))
    return s


def lunar_tea():
    """A tall dark-blue yunomi of pale silver tea, a moon lily petal floating on it, a crescent on the cup, faint glowing steam."""
    s = Sprite(32)
    cup = ramp("6a7ac0", "46549a", "323e7a", "20284e")
    body = set()
    for y in range(12, 29):
        w = 8 - max(0, y - 25) * 0.8
        for x in range(int(16 - w), int(16 + w) + 1):
            body.add((x, y))
    for (x, y) in body:
        k = 1
        if x <= 10:
            k = 0
        if x >= 21:
            k = 2
        if y >= 27:
            k = 3 if x > 16 else 2
        s.put(x, y, cup[k])
    for x in range(9, 24):                                  # pale rim band
        if (x, 13) in body:
            s.put(x, 13, C("b8c4e4") if x < 17 else C("8e9cc4"))
    for (x, y) in ellipse_set(16, 12, 7, 2):
        s.put(x, y, MOON_GLOW[1] if x < 15 else MOON_GLOW[2])
    for (x, y) in [(17, 12), (18, 12), (19, 11)]:
        s.put(x, y, C("ffffff"))
    crescent(s, 15, 20, 3, C("e0e4f0"))
    s.outline(C("12142a"))
    for (x, y) in [(13, 9), (12, 8), (12, 7), (13, 6), (13, 5), (12, 4), (19, 8), (20, 7), (20, 6), (19, 5), (19, 4)]:
        s.put(x, y, C("dcecff", 170))
    return s


NEW_ITEMS = {
    "persimmon": persimmon,
    "dried_persimmon": dried_persimmon,
    "tea_leaves": tea_leaves,
    "dried_tea": dried_tea,
    "green_tea": green_tea,
    "daikon": daikon,
    "dried_daikon": dried_daikon,
    "takuan": takuan,
    "azuki_beans": azuki_beans,
    "soybeans": soybeans,
    "tofu": tofu,
    "miso_soup": miso_soup,
    "anko": anko,
    "mochi": mochi,
    "daifuku": daifuku,
    "bento_box": bento_box,
    "bento": bento,
    "drying_rack": drying_rack_item,
    "healing_herb": healing_herb,
    "bandage": bandage,
    "healing_salve": healing_salve,
    "antidote": antidote,
    "kaido_field_kit": kaido_field_kit,
    "squad_four_satchel": squad_four_satchel,
    "moon_salve": moon_salve,
    "lunar_tea": lunar_tea,
}


# --------------------------------------------------------------------------- 16x16 crop stages and blocks

STEM = ramp("a8d070", "6aa038", "467424", "2c4c14")


def plant_leaf16(s, bx, by, ang, ln, w, pal=STEM):
    """A small leaf for 16x16 plant textures: lit half, shaded half, one highlight."""
    for (x, y), (t, sv) in leaf_set(bx, by, ang, ln, w, power=0.7).items():
        s.put(x, y, pal[1] if sv < 0 else pal[2])
    a = math.radians(ang)
    s.put(round(bx + math.cos(a) * ln * 0.35), round(by + math.sin(a) * ln * 0.35), pal[0])


def stalk(s, x, y0, y1, pal=STEM, lean=0):
    for y in range(y1, y0 + 1):
        k = y0 - y
        xx = x + (round(lean * k / max(1, y0 - y1)) if lean else 0)
        s.put(xx, y, pal[2] if k % 3 == 2 else pal[1])


def daikon_stage(n):
    """0 two seed leaves; 1 a small rosette; 2 big rough leaves, the white shoulder just showing;
    3 a full head of leaves over a thick white root standing out of the soil."""
    s = Sprite(16)
    g = DAIKON_LEAF
    if n == 0:
        stalk(s, 8, 15, 12, g)
        plant_leaf16(s, 8, 12, -150, 3.5, 1.4, g)
        plant_leaf16(s, 8, 12, -30, 3.5, 1.4, g)
        return s
    size = [0, 5.5, 8, 10][n]
    base = 15
    if n >= 2:
        root_h = 2 if n == 2 else 5
        x1 = 10 if n == 2 else 11
        for y in range(16 - root_h, 16):
            for x in range(6, x1):
                s.put(x, y, DAIKON[1] if x < 8 else DAIKON[2])
        for x in range(6, x1):
            s.put(x, 16 - root_h, C("c8e09a"))
        base = 16 - root_h
    for ang in ([-160, -120, -60, -20] if n == 1 else [-165, -135, -105, -75, -45, -15]):
        plant_leaf16(s, 8, base, ang, size * (0.85 if abs(ang + 90) < 20 else 1.0), 1.8 if n == 1 else 2.4, g)
    return s


def bean_plant(n, pal, flower, pod, pod_ripe, leaf_ripe, seed, cotyledon, unifoliate=False):
    """Six-stage legume: 0 seedling with two round seed leaves, 1 first true leaves, 2 bushy, 3 flowering,
    4 green pods, 5 ripe pods on yellowing leaves."""
    s = Sprite(16)
    lp = leaf_ripe if n == 5 else pal
    if n == 0:
        stalk(s, 8, 15, 11, pal)
        for (x, y) in ellipse_set(6, 10, 1.6, 1.2) | ellipse_set(10, 10, 1.6, 1.2):
            s.put(x, y, cotyledon[0] if x < 8 else cotyledon[1])
        return s
    height = [0, 6, 10, 12, 13, 13][n]
    stems = [8] if n == 1 else [5, 8, 11]
    for x in stems:
        h = height - (0 if x == 8 else 2)
        lean = 0 if x == 8 else (-1 if x < 8 else 1)
        stalk(s, x, 15, 16 - h, lp, lean)
        top = 16 - h
        tx = x + lean
        for (yy, sc) in ([(top, 1.0), (top + h // 2, 0.8)] if n >= 2 else [(top, 1.0)]):
            # stage 1: azuki opens a trifoliate leaf, soybean its pair of simple first leaves
            angles = (-150, -30) if (n == 1 and unifoliate) else (-150, -90, -30)
            for ang in angles:
                plant_leaf16(s, tx, yy, ang, (4.2 if n == 1 and unifoliate else 3.2) * sc, (1.8 if n == 1 and unifoliate else 1.4) * sc, lp)
    rng = random.Random(seed + n)
    if n == 3:
        for _ in range(6):
            x, y = rng.randint(3, 12), rng.randint(5, 12)
            s.put(x, y, flower[0])
            s.put(x + 1, y, flower[1])
    if n >= 4:
        # pods hang in clusters: a lit left column, a shaded right column, a dark tip
        pc = pod if n == 4 else pod_ripe
        for (x, y) in [(3, 8), (6, 6), (10, 8), (12, 11), (5, 11), (9, 12)]:
            for k in range(4):
                s.put(x, y + k, pc[0] if k < 3 else pc[2])
                s.put(x + 1, y + k, pc[1] if k < 3 else pc[2])
            s.put(x + 1, y + 4, pc[2])
    return s


def azuki_stage(n):
    """Azuki: yellow flowers; long thin pods, green then near-black when ripe."""
    return bean_plant(n, STEM, [C("fff060"), C("e8c828")], [C("e0f4a8"), C("b0d468"), C("3e5a1c")],
                      [C("5a3a2c"), C("3a2018"), C("140806")], ramp("d8d070", "b0a848", "8a7c30", "5a4e1a"), 40,
                      [C("b8e080"), C("88b850")])


def soybean_stage(n):
    """Soybean: small purple flowers; fuzzy pods, green then tan on a yellowing plant."""
    return bean_plant(n, ramp("98c860", "5e9638", "3e6c24", "264612"), [C("d8a8f0"), C("a070d0")],
                      [C("eef8c8"), C("c4e098"), C("4e6a2a")], [C("a87c48"), C("7a5430"), C("3a2410")],
                      ramp("f0d878", "d0b048", "a88a30", "705a18"), 70, [C("e8e090"), C("c8c060")], True)


def healing_herb_stage(n):
    """0 seedling, 1 a silvery rosette, 2 tall stems in bud, 3 in flower: pale blue heads."""
    s = Sprite(16)
    g = ramp("d0e8c0", "8ab870", "5a8a48", "36582a")
    if n == 0:
        stalk(s, 8, 15, 12, g)
        plant_leaf16(s, 8, 13, -140, 3, 1.3, g)
        plant_leaf16(s, 8, 12, -40, 3, 1.3, g)
        return s
    for ang in (-170, -130, -50, -10):
        plant_leaf16(s, 8, 15, ang, 4.5 if n == 1 else 5.5, 1.8, g)
    if n >= 2:
        for x, h in [(5, 10), (8, 13), (11, 11)]:
            stalk(s, x, 14, 16 - h, g)
            top = 16 - h
            plant_leaf16(s, x, top + 4, -150, 2.6, 1.1, g)
            plant_leaf16(s, x, top + 3, -30, 2.6, 1.1, g)
            if n == 2:
                s.put(x, top - 1, C("c8d8a8"))
                s.put(x, top, C("98b080"))
            else:
                for (dx, dy) in [(0, -1), (-1, 0), (1, 0), (0, 0), (-1, -2), (1, -2), (0, -2)]:
                    s.put(x + dx, top + dy, HERB_BLUE[0] if dy == -2 else HERB_BLUE[1] if dx else HERB_BLUE[2])
    return s


def tea_bush_stage(n):
    """0 a rooted cutting, 1 a young bush, 2 a full clipped bush, 3 in flush: pale new shoots at the tips."""
    s = Sprite(16)
    trunk = C("6a5034")
    if n == 0:
        stalk(s, 8, 15, 9, [C("8a7048"), trunk, trunk, trunk])
        plant_leaf16(s, 8, 10, -140, 3.5, 1.4, TEA)
        plant_leaf16(s, 8, 9, -40, 3.5, 1.4, TEA)
        plant_leaf16(s, 8, 12, -170, 3, 1.2, TEA)
        return s
    r = [0, 4.5, 6.8, 7.2][n]
    cy = 16 - r - (1 if n == 1 else 0.5)
    for y in range(int(cy), 16):
        s.put(7, y, trunk)
        s.put(9, y, trunk)
    bush = {(x, y) for (x, y) in ellipse_set(7.5, cy, r + 0.3, r * 0.85) if y < 15}
    rng = random.Random(n * 13)
    for (x, y) in bush:
        if rng.random() < 0.12 and (x, y + 1) in bush:
            continue                      # gaps between the leaves (cutout)
        dx, dy = (x - 7.5) / r, (y - cy) / r
        lit = -0.6 * dx - 0.6 * dy
        k = 0 if lit > 0.45 else 1 if lit > -0.15 else 2 if lit > -0.55 else 3
        if (x * 3 + y * 5) % 7 == 0:
            k = min(3, k + 1)
        s.put(x, y, TEA[k])
    if n == 3:
        for (x, y) in [(3, 4), (6, 2), (9, 2), (12, 4), (14, 7), (1, 7), (5, 7), (11, 7), (8, 5)]:
            s.put(x, y - 1, C("f4ffc8"))
            s.put(x, y, C("e0f8a0"))
            s.put(x, y + 1, C("bce878"))
    return s


def persimmon_sapling():
    """A slender brown stem with three broad, glossy persimmon leaves."""
    s = Sprite(16)
    bark = C("6a4a2c")
    for (x, y) in line_pts(8, 15, 8, 5):
        s.put(x, y, bark)
    s.put(7, 11, bark)
    s.put(9, 8, bark)
    g = ramp("9ccc6a", "4e8a2a", "336a1a", "1e420c")
    plant_leaf16(s, 7, 11, -160, 5.5, 2.2, g)
    plant_leaf16(s, 9, 8, -20, 5.5, 2.2, g)
    plant_leaf16(s, 8, 5, -95, 5, 2.0, g)
    return s


def persimmon_leaves_stage(n):
    """Leaf block: glossy dark persimmon leaves with gaps (cutout), tiling. 0 bare (leaves only), 1 creamy four-petal
    blossoms, 2 small hard green fruit, 3 ripe orange kaki."""
    s = Sprite(16)
    g = ramp("8cc060", "4e8a2a", "336a1a", "1e420c")
    grid = tile_noise(random.Random(21), 16, 1)
    q = rank_quantize(grid, [2, 4, 5, 3, 2])
    for y in range(16):
        for x in range(16):
            k = q[y][x]
            if k:
                s.put(x, y, [None, g[3], g[2], g[1], g[0]][k])
    for (x, y) in [(2, 3), (3, 4), (10, 2), (11, 3), (6, 9), (7, 10), (13, 11), (14, 12), (3, 13), (4, 14)]:
        if s.has(x, y):
            s.put(x, y, g[0])
    for (x, y) in [(3, 2), (11, 4), (6, 8), (13, 10), (2, 12), (9, 13)]:
        if n == 1:
            for (dx, dy) in [(0, -1), (-1, 0), (1, 0), (0, 1)]:
                s.put(x + dx, y + dy, C("f8f0d0"))
            s.put(x, y, C("e8c860"))
        elif n == 2:
            for (dx, dy) in [(0, -1), (1, -1), (-1, 0), (2, 0), (-1, 1), (2, 1), (0, 2), (1, 2)]:
                s.put((x + dx) % 16, (y + dy) % 16, C("2c4a12"))
            for (dx, dy) in [(0, 0), (1, 0), (0, 1), (1, 1)]:
                s.put(x + dx, y + dy, C("e0f080") if (dx, dy) == (0, 0) else C("b8d050") if dx + dy == 1 else C("88a830"))
        elif n == 3:
            for (dx, dy) in [(-1, 0), (0, -1), (1, -1), (2, 0), (-1, 1), (0, 0), (1, 0), (2, 1), (0, 1), (1, 1), (0, 2), (1, 2)]:
                k = 0 if dx + dy <= -1 else 1 if dx + dy <= 1 else 2
                s.put((x + dx) % 16, (y + dy) % 16, PERSIMMON[k])
            s.put(x, (y - 2) % 16, C("3c601a"))
            s.put(x + 1, (y - 2) % 16, C("3c601a"))
    return s


def drying_rack_wood():
    """Pale weathered bamboo-like wood with node rings."""
    s = Sprite(16)
    wood = ramp("eed6a0", "d6b678", "b08e50", "806432")
    for y in range(16):
        for x in range(16):
            k = 1
            if x % 4 == 0:
                k = 0
            if x % 4 == 3:
                k = 2
            if y in (4, 11):
                k = 3 if x % 4 else 2
            s.put(x, y, wood[k])
    return s


def drying_rack_rope():
    """Twisted straw cord."""
    s = Sprite(16)
    for y in range(16):
        for x in range(16):
            s.put(x, y, C("e8dcb0") if (x + y) % 3 else C("b8a870"))
    return s


NEW_BLOCKS = {"persimmon_sapling": persimmon_sapling, "drying_rack_wood": drying_rack_wood, "drying_rack_rope": drying_rack_rope}
CROP_STAGES = [
    ("persimmon_leaves", 4, persimmon_leaves_stage),
    ("tea_bush", 4, tea_bush_stage),
    ("daikon", 4, daikon_stage),
    ("azuki", 6, azuki_stage),
    ("soybean", 6, soybean_stage),
    ("healing_herb", 4, healing_herb_stage),
]
for _name, _count, _fn in CROP_STAGES:
    for _n in range(_count):
        NEW_BLOCKS[f"{_name}_stage{_n}"] = (lambda f, k: (lambda: f(k)))(_fn, _n)


def crops_sheet(out, scale=10):
    """One labelled row per crop: every growth stage left to right on inventory grey, a soil strip under plants."""
    cell = 16 * scale + 12
    label_w = 150
    cols = max(c for _, c, _ in CROP_STAGES)
    row_h = cell + 22
    sheet = Image.new("RGBA", (label_w + cell * cols, row_h * len(CROP_STAGES)), (139, 139, 139, 255))
    draw = ImageDraw.Draw(sheet)
    for r, (name, count, fn) in enumerate(CROP_STAGES):
        oy = r * row_h
        draw.text((8, oy + cell // 2), name, fill=(0, 0, 0, 255))
        for n in range(count):
            im = fn(n).image().resize((16 * scale, 16 * scale), Image.NEAREST)
            ox = label_w + n * cell + 6
            if name != "persimmon_leaves":
                draw.rectangle([ox, oy + 6 + 16 * scale - 4, ox + 16 * scale - 1, oy + 6 + 16 * scale + 4], fill=(96, 64, 40, 255))
            sheet.alpha_composite(im, (ox, oy + 6))
            draw.text((ox, oy + 16 * scale + 10), f"stage {n}", fill=(0, 0, 0, 255))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sheet.save(out)


ITEMS.update(NEW_ITEMS)
BLOCKS.update(NEW_BLOCKS)


# =========================================================================== worn layer (64x32)


# =========================================================================== output

def labelled_sheet(entries, out, scale=8, cols=6):
    """entries: (label, image). Nearest-neighbour upscale on inventory grey, label under each."""
    cell_w = 32 * scale + 16
    cell_h = 32 * scale + 34
    rows = (len(entries) + cols - 1) // cols
    sheet = Image.new("RGBA", (cell_w * cols, cell_h * rows), (139, 139, 139, 255))
    draw = ImageDraw.Draw(sheet)
    for k, (label, im) in enumerate(entries):
        sc = (32 * scale) // im.width if im.width <= 32 else scale // 2
        big = im.resize((im.width * sc, im.height * sc), Image.NEAREST)
        ox = (k % cols) * cell_w + 8 + (32 * scale - big.width) // 2
        oy = (k // cols) * cell_h + 6 + (32 * scale - big.height) // 2
        sheet.alpha_composite(big, (ox, oy))
        draw.text(((k % cols) * cell_w + 10, (k // cols) * cell_h + 32 * scale + 12), label, fill=(0, 0, 0, 255))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sheet.save(out)


def main():
    entries = []
    for name, fn in ITEMS.items():
        spr = fn()
        spr.save(os.path.join(ITEM_DIR, name + ".png"))
        entries.append((name, spr.image()))
    for name, fn in BLOCKS.items():
        spr = fn()
        spr.save(os.path.join(BLOCK_DIR, name + ".png"))
        entries.append(("block/" + name, spr.image()))
    layer, _ = garments.save_set("menos_cloak")
    entries.append(("worn/menos_cloak", layer.image()))
    labelled_sheet(entries, os.path.join(PREVIEW_DIR, "goods.png"))
    crops_sheet(os.path.join(PREVIEW_DIR, "crops.png"))
    print("goods textures:", len(entries))


if __name__ == "__main__":
    main()
