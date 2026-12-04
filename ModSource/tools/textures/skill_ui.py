"""Skill tree screen chrome: panels, node frames, rims, glows and the sigil backdrop.

    python ModSource/tools/textures/skill_ui.py

The skill tree screen (client/skill/SkillTreeScreen.java) is drawn in the same family as the pack's other
"awaken" trees (nine-slice navy panels with a steel bevel, round / hexagonal / star / spiked node frames, rims
that light up in the branch colour, a starry sigil behind the graph). None of those files is copied: everything
here is drawn pixel by pixel, hard-edged, at about one texel per screen unit, and the screen samples it with
nearest filtering so it stays crisp. White parts are tinted in code.

Writes textures/gui/skill/ui/*.png and tools/preview/skill_ui.png (contact sheet).
"""
import math
import os
import random
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pixlib import TEX, PREVIEW_DIR  # noqa: E402

OUT = os.path.join(TEX, "gui", "skill", "ui")

# steel-and-navy palette (shared with the pack's trees in spirit, not in files)
SHADOW = (0, 0, 0)
EDGE = (8, 9, 16, 255)
FILL = (16, 18, 34, 250)
FILL_D = (13, 15, 28, 250)


def img(w, h=None):
    return Image.new("RGBA", (w, h or w), (0, 0, 0, 0))


def save(im, name):
    os.makedirs(OUT, exist_ok=True)
    im.save(os.path.join(OUT, name + ".png"))
    return os.path.join(OUT, name + ".png")


# ---------------------------------------------------------------- nine-slice panels

def panel(name, bevel_hi, bevel_lo, inner, fill, line):
    """24 x 24, 8-texel corners: shadow, dark edge, lit bevel, inner hairline, chamfered corners with studs."""
    n = 24
    im = img(n)
    p = im.load()
    cut = 3  # chamfer

    def inside(x, y, inset):
        lo, hi = inset, n - 1 - inset
        if x < lo or y < lo or x > hi or y > hi:
            return False
        # chamfer: a 45 degree cut, moved inwards with the inset so the bands stay parallel
        c = cut + int(round(inset * 1.414))
        for cx, cy in ((0, 0), (n - 1, 0), (0, n - 1), (n - 1, n - 1)):
            if abs(x - cx) + abs(y - cy) < c:
                return False
        return True

    for y in range(n):
        for x in range(n):
            if not inside(x, y, 0):
                continue
            if not inside(x, y, 1):
                p[x, y] = (0, 0, 0, 90)          # drop shadow ring
            elif not inside(x, y, 2):
                p[x, y] = EDGE
            elif not inside(x, y, 3):
                lit = x + y < n - 1 or (y < n // 2 and x < n - 4) or (x < n // 2 and y < n - 4)
                p[x, y] = bevel_hi if lit else bevel_lo
            elif not inside(x, y, 4):
                p[x, y] = inner
            elif not inside(x, y, 6):
                p[x, y] = fill
            elif not inside(x, y, 7):
                p[x, y] = line
            else:
                p[x, y] = fill
    # corner brackets: a small bright L just inside each chamfer
    hi = tuple(min(255, v + 40) for v in bevel_hi[:3]) + (255,)
    for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        ox = 5 if sx > 0 else n - 6
        oy = 5 if sy > 0 else n - 6
        for k in range(3):
            p[ox + sx * k, oy] = hi
            p[ox, oy + sy * k] = hi
    return save(im, name)


# ---------------------------------------------------------------- node frames

def star_poly(points, r_out, r_in, rot=0.0):
    out = []
    for i in range(points * 2):
        a = rot + i * math.pi / points
        r = r_out if i % 2 == 0 else r_in
        out.append((math.cos(a) * r, math.sin(a) * r))
    return out


def in_poly(px, py, poly):
    inside = False
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > py) != (yj > py) and px < (xj - xi) * (py - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


def shape_fn(kind, r):
    """A point test in units centred on 0, for a frame of outer radius r."""
    if kind == "small":
        return lambda x, y: x * x + y * y <= r * r
    if kind == "tech":
        hexp = [(math.cos(math.pi / 2 + i * math.pi / 3) * r, math.sin(math.pi / 2 + i * math.pi / 3) * r) for i in range(6)]
        return lambda x, y: in_poly(x, y, hexp)
    if kind == "key":
        sq = star_poly(8, r, r * 0.765, -math.pi / 2)   # two squares laid over each other
        return lambda x, y: in_poly(x, y, sq)
    if kind == "core":
        spikes = star_poly(8, r, r * 0.62, -math.pi / 2)
        disc = r * 0.74
        return lambda x, y: x * x + y * y <= disc * disc or in_poly(x, y, spikes)
    raise ValueError(kind)


def mask(size, test):
    c = (size - 1) / 2.0
    return {(x, y) for y in range(size) for x in range(size) if test(x - c, y - c)}


def erode(m, steps=1):
    for _ in range(steps):
        m = {(x, y) for (x, y) in m if all((x + dx, y + dy) in m for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
    return m


def frame(name, kind, size, r):
    """Dark glass in a steel rim: outline, three-tone bevel lit from the top-left, inner hairline, two-band fill."""
    # each band is the same shape one texel smaller, so the bands stay even all the way round
    body = "small" if kind == "core" else kind
    rb = r * 0.74 if kind == "core" else r
    m0, m1, m2, m3, m4, m5, m6 = (mask(size, shape_fn(body, rb - k * 1.05)) for k in range(7))
    if kind == "core":
        # eight solid steel spikes round the disc: outlined, lit from the top-left
        spikes = mask(size, shape_fn("core", r)) - m0
        c0 = (size - 1) / 2.0
        im0 = img(size)
        pp = im0.load()
        allm = spikes | m0
        for (x, y) in spikes:
            edge = any((x + dx, y + dy) not in allm for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            light = (-(x - c0) - (y - c0)) / max(1.0, math.hypot(x - c0, y - c0))
            pp[x, y] = EDGE if edge else ((104, 112, 142, 255) if light > 0.3 else (70, 77, 104, 255) if light > -0.3 else (48, 53, 74, 255))
    else:
        im0 = None
    im = im0 if im0 is not None else img(size)
    p = im.load()
    c = (size - 1) / 2.0
    for (x, y) in m0:
        dx, dy = x - c, y - c
        light = (-dx - dy) / max(1.0, math.hypot(dx, dy))   # +1 top-left, -1 bottom-right
        if (x, y) not in m1:
            col = EDGE
        elif (x, y) not in m4:
            depth = 0 if (x, y) not in m2 else 1 if (x, y) not in m3 else 2
            if light > 0.35:
                tone = [(112, 120, 150), (84, 92, 124), (62, 68, 95)][depth]
            elif light > -0.35:
                tone = [(80, 88, 118), (62, 68, 95), (48, 53, 74)][depth]
            else:
                tone = [(56, 62, 86), (44, 49, 67), (36, 40, 56)][depth]
            col = tone + (255,)
        elif (x, y) not in m5:
            col = (17, 18, 28, 255)
        elif (x, y) not in m6:
            col = (88, 94, 120, 252) if light > -0.2 else (52, 56, 74, 252)
        else:
            col = FILL if dy < size * 0.12 else FILL_D
        p[x, y] = col
    return save(im, name), m0


def ring(name, kind, size, r):
    """The rim that lights up: white bands just outside the frame's outline, on a canvas 4/3 the frame's size."""
    rs = int(round(size * 4 / 3))
    test = shape_fn(kind, r)
    off = (rs - size) / 2.0
    m = mask(rs, lambda x, y: test(x, y))   # same scale, centred on the bigger canvas
    inner = erode(m, 2)
    grow = [m]
    cur = m
    for _ in range(4):
        cur = {(x + dx, y + dy) for (x, y) in cur for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))}
        grow.append(cur)
    im = img(rs)
    p = im.load()
    for y in range(rs):
        for x in range(rs):
            q = (x, y)
            if q in m and q not in inner:
                a = 255
            elif q in grow[1] and q not in m:
                a = 200
            elif q in grow[2] and q not in grow[1]:
                a = 110
            elif q in grow[4] and q not in grow[2]:
                a = 45
            else:
                continue
            p[x, y] = (255, 255, 255, a)
    del off
    return save(im, name)


# ---------------------------------------------------------------- small white pieces (tinted in code)

def white():
    im = img(4)
    im.paste((255, 255, 255, 255), (0, 0, 4, 4))
    return save(im, "white")


def glow():
    """Stepped round glow: hard bands, no blur."""
    n = 32
    im = img(n)
    p = im.load()
    c = (n - 1) / 2.0
    for y in range(n):
        for x in range(n):
            d = math.hypot(x - c, y - c) / (n / 2.0)
            a = 190 if d < 0.22 else 120 if d < 0.42 else 64 if d < 0.62 else 26 if d < 0.84 else 0
            if a:
                p[x, y] = (255, 255, 255, a)
    return save(im, "glow")


def spark():
    im = img(7)
    p = im.load()
    for i in range(7):
        a = 255 if i == 3 else 200 if i in (2, 4) else 90
        p[3, i] = (255, 255, 255, a)
        p[i, 3] = (255, 255, 255, a)
    return save(im, "spark")


def rays():
    n = 64
    im = img(n)
    p = im.load()
    c = (n - 1) / 2.0
    for y in range(n):
        for x in range(n):
            dx, dy = x - c, y - c
            d = math.hypot(dx, dy) / (n / 2.0)
            if d >= 1 or d < 0.12:
                continue
            a = math.atan2(dy, dx)
            k = (a / (2 * math.pi) * 12) % 1.0
            if abs(k - 0.5) > 0.16 + 0.10 * (1 - d):
                continue
            al = 200 if d < 0.4 else 120 if d < 0.7 else 50
            p[x, y] = (255, 255, 255, al)
    return save(im, "rays")


def burst_ring():
    n = 64
    im = img(n)
    p = im.load()
    c = (n - 1) / 2.0
    for y in range(n):
        for x in range(n):
            d = math.hypot(x - c, y - c)
            if 29 <= d < 31.5:
                p[x, y] = (255, 255, 255, 255)
            elif 27.5 <= d < 29:
                p[x, y] = (255, 255, 255, 110)
    return save(im, "ring")


def pip(name, filled):
    """Rank pip: a 7 x 7 diamond, filled (bought) or hollow (still to buy)."""
    im = img(7)
    p = im.load()
    for y in range(7):
        for x in range(7):
            d = abs(x - 3) + abs(y - 3)
            if d > 3:
                continue
            if filled:
                p[x, y] = (255, 255, 255, 255) if d <= 1 else (220, 220, 220, 255) if d == 2 else (140, 140, 140, 255)
            elif d >= 2:
                p[x, y] = (200, 200, 200, 255) if d == 3 else (60, 60, 60, 200)
            else:
                p[x, y] = (20, 20, 30, 220)
    return save(im, name)


def lock():
    im = img(10)
    p = im.load()
    shackle = (190, 196, 214, 255)
    for x in range(3, 7):
        p[x, 0] = shackle
    for y in range(1, 4):
        p[2, y] = shackle
        p[7, y] = shackle
    for y in range(4, 10):
        for x in range(1, 9):
            edge = y in (4, 9) or x in (1, 8)
            p[x, y] = (70, 74, 92, 255) if edge else (200, 170, 90, 255) if y < 6 else (160, 128, 60, 255)
    p[4, 6] = (20, 16, 10, 255)
    p[5, 6] = (20, 16, 10, 255)
    p[4, 7] = (20, 16, 10, 255)
    return save(im, "lock")


def divider():
    w, h = 64, 3
    im = img(w, h)
    p = im.load()
    for x in range(w):
        e = min(x, w - 1 - x)
        a = 0 if e < 2 else 60 if e < 8 else 130 if e < 18 else 200
        p[x, 1] = (255, 255, 255, a)
    for dx, dy in ((0, 0), (-1, 1), (0, 1), (1, 1), (0, 2)):
        p[w // 2 + dx, dy] = (255, 255, 255, 255)
    return save(im, "divider")


# ---------------------------------------------------------------- backdrop and rotating marks

def backdrop():
    """320 x 200 starry sigil in deep Reiatsu blue: stepped haze, concentric rings with ticks, spokes, gate studs."""
    w, h = 320, 200
    rnd = random.Random(7)
    im = Image.new("RGBA", (w, h), (6, 9, 22, 255))
    p = im.load()
    cx, cy = w / 2 - 0.5, h / 2 - 0.5
    # haze: a few soft-edged blobs, quantised into three hard bands
    blobs = [(rnd.uniform(0, w), rnd.uniform(0, h), rnd.uniform(40, 90)) for _ in range(7)]
    for y in range(h):
        for x in range(w):
            v = 0.0
            for bx, by, br in blobs:
                d = math.hypot(x - bx, y - by) / br
                if d < 1:
                    v += (1 - d) ** 2
            v += max(0.0, 1 - math.hypot(x - cx, y - cy) / 120) * 0.8
            band = 0 if v < 0.35 else 1 if v < 0.8 else 2
            col = [(6, 9, 22), (10, 16, 38), (14, 24, 54)][band]
            # ordered dither between bands for a hand-drawn edge
            if band < 2 and v > [0.28, 0.7][band] and (x + y) % 2 == 0:
                col = [(10, 16, 38), (14, 24, 54)][band]
            p[x, y] = col + (255,)
    line = (34, 52, 98, 255)
    line_hi = (52, 80, 140, 255)
    # spokes
    for i in range(12):
        a = i * math.pi / 6
        for t in range(30, 200):
            x, y = int(round(cx + math.cos(a) * t)), int(round(cy + math.sin(a) * t))
            if 0 <= x < w and 0 <= y < h and t % 3 != 0:
                p[x, y] = (22, 34, 70, 255)
    # rings
    for r, colr in ((28, line_hi), (54, line), (86, line_hi), (128, line), (168, (24, 36, 74, 255))):
        steps = int(2 * math.pi * r * 2)
        for s in range(steps):
            a = s / steps * 2 * math.pi
            x, y = int(round(cx + math.cos(a) * r)), int(round(cy + math.sin(a) * r))
            if 0 <= x < w and 0 <= y < h:
                p[x, y] = colr
    # ticks on the third ring, longer every fourth
    for i in range(48):
        a = i * 2 * math.pi / 48
        ln = 6 if i % 4 == 0 else 3
        for t in range(ln):
            r = 87 + t
            x, y = int(round(cx + math.cos(a) * r)), int(round(cy + math.sin(a) * r))
            if 0 <= x < w and 0 <= y < h:
                p[x, y] = line_hi
    # four gate studs (small diamonds) on the middle ring
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        sx, sy = int(round(cx + math.cos(a) * 54)), int(round(cy + math.sin(a) * 54))
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if abs(dx) + abs(dy) <= 2:
                    p[sx + dx, sy + dy] = (90, 140, 210, 255) if abs(dx) + abs(dy) <= 1 else line_hi
    # stars
    for _ in range(170):
        x, y = rnd.randrange(w), rnd.randrange(h)
        k = rnd.random()
        col = (230, 240, 255, 255) if k < 0.25 else (140, 170, 230, 255) if k < 0.6 else (80, 100, 160, 255)
        p[x, y] = col
        if k < 0.05:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if 0 <= x + dx < w and 0 <= y + dy < h:
                    p[x + dx, y + dy] = (120, 150, 220, 255)
    return save(im, "bg")


def runes():
    """96 x 96 ring of dashes and small stroke marks that turns slowly behind each seal."""
    n = 96
    rnd = random.Random(11)
    im = img(n)
    p = im.load()
    c = (n - 1) / 2.0
    for s in range(720):
        a = s / 720 * 2 * math.pi
        for r in (44, 46):
            if (s // 6) % 3 != 2 or r == 46:
                x, y = int(round(c + math.cos(a) * r)), int(round(c + math.sin(a) * r))
                p[x, y] = (255, 255, 255, 200 if r == 46 else 120)
    # glyphs between the rings: random 3 x 4 stroke marks, rotated to face outwards (approximately)
    for i in range(24):
        a = i * 2 * math.pi / 24
        gx, gy = c + math.cos(a) * 38, c + math.sin(a) * 38
        for _ in range(5):
            dx, dy = rnd.randint(-2, 2), rnd.randint(-2, 2)
            for k in range(rnd.randint(1, 3)):
                x, y = int(round(gx + dx + (k if rnd.random() < 0.5 else 0))), int(round(gy + dy + (k if rnd.random() >= 0.5 else 0)))
                if 0 <= x < n and 0 <= y < n:
                    p[x, y] = (255, 255, 255, 170)
    return save(im, "runes")


def main():
    random.seed(1)
    files = []
    files.append(panel("panel", (77, 85, 116, 255), (52, 58, 82, 255), (34, 38, 53, 255), (14, 16, 32, 222), (60, 66, 92, 230)))
    files.append(panel("panel_tip", (127, 137, 198, 255), (86, 94, 140, 255), (56, 61, 88, 255), (21, 21, 40, 238), (64, 70, 104, 245)))
    files.append(panel("panel_inset", (40, 45, 69, 255), (30, 34, 52, 255), (21, 24, 37, 255), (10, 10, 21, 215), (34, 38, 56, 225)))
    for name, kind, size, r in (("node_small", "small", 32, 15.4), ("node_tech", "tech", 36, 17.6),
                                ("node_key", "key", 44, 21.6), ("node_core", "core", 50, 24.6)):
        f, _ = frame(name, kind, size, r)
        files.append(f)
        files.append(ring(name + "_ring", kind, size, r))
    files.append(frame("roundel", "small", 46, 22.4)[0])
    files.append(ring("roundel_ring", "small", 46, 22.4))
    files += [white(), glow(), spark(), rays(), burst_ring(), pip("pip", True), pip("pip_empty", False), lock(), divider(),
              backdrop(), runes()]

    # contact sheet on a mid grey, 4x
    ims = [Image.open(f) for f in files]
    scale = 4
    cols = 6
    cell = max(max(i.size) for i in ims if i.size[0] < 200) * scale + 8
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * cell, rows * cell), (60, 60, 66, 255))
    for idx, i in enumerate(ims):
        if i.size[0] >= 200:
            i = i.resize((cell - 8, int((cell - 8) * i.size[1] / i.size[0])), Image.NEAREST)
        else:
            i = i.resize((i.size[0] * scale, i.size[1] * scale), Image.NEAREST)
        x, y = (idx % cols) * cell + 4, (idx // cols) * cell + 4
        sheet.alpha_composite(i, (x, y))
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    sheet.save(os.path.join(PREVIEW_DIR, "skill_ui.png"))
    print("wrote", len(files), "textures to", OUT)


if __name__ == "__main__":
    main()
