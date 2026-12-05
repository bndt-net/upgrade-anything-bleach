"""Draws every VFX particle sprite of the Bleach mod and writes the particle JSON files.

Run from anywhere:  python ModSource/tools/vfx/draw_particles.py

Output
  src/main/resources/assets/bleachmod/textures/particle/<name>_<frame>.png
  src/main/resources/assets/bleachmod/particles/<name>.json
  tools/preview/vfx/<name>.png   (8x upscale, frames side by side on dark and light backgrounds)
  tools/preview/vfx/all.png      (every sheet stacked)

Conventions
  * Tintable sprites (wisp, mote, crescent, ring, ember, spark, dust, streak, glow, shoji, sword, silhouette) are
    drawn white/grey: the particle colour multiplies them, so one sprite serves every palette entry.
  * Sprites with their own colours (shard, butterfly, rift) are drawn in colour and spawned with a white tint.
  * Crisp pixel art: every pixel is placed on the grid; soft falloff is done with alpha steps, never blur.
  * Deterministic: a fixed seed per sprite, so regenerating gives identical files.
  * The particle type list here must match com.bleachmod.vfx.VfxParticles.
"""
import json
import math
import os
import random

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ASSETS = os.path.join(ROOT, "src", "main", "resources", "assets", "bleachmod")
TEX_DIR = os.path.join(ASSETS, "textures", "particle")
JSON_DIR = os.path.join(ASSETS, "particles")
PREVIEW_DIR = os.path.join(ROOT, "tools", "preview", "vfx", "sprites")
MESH_DIR = os.path.join(TEX_DIR, "mesh")

WHITE = (255, 255, 255)


def clamp(v, lo=0.0, hi=1.0):
    return lo if v < lo else hi if v > hi else v


def smooth(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def quant(a, steps=6):
    """Alpha quantised to a few steps so the falloff stays pixel-crisp rather than mushy."""
    a = clamp(a)
    if a <= 0.02:
        return 0
    return int(round(round(a * steps) / steps * 255))


def grey(v):
    v = int(round(clamp(v) * 255))
    return (v, v, v)


def new(size):
    return Image.new("RGBA", (size, size), (0, 0, 0, 0))


def put(img, x, y, rgb, a):
    if 0 <= x < img.width and 0 <= y < img.height and a > 0:
        img.putpixel((x, y), (rgb[0], rgb[1], rgb[2], a))


def hexc(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def lerpc(c1, c2, t):
    t = clamp(t)
    return tuple(int(round(c1[i] + (c2[i] - c1[i]) * t)) for i in range(3))


# ------------------------------------------------------------------------------------------------ sprites

def wisp(frame, frames=4):
    """Reiatsu flame tongue licking upward. Frames run from a full tongue to a thin broken tail."""
    s = 16
    img = new(s)
    life = frame / (frames - 1)
    height = 15 - 4 * life                       # tongue shrinks with age
    base_w = 5.2 - 2.0 * life
    phase = 0.8 + frame * 1.3
    for y in range(s):
        t = (s - 1 - y) / height                 # 0 at the bottom, 1 at the tip
        if t < 0 or t > 1:
            continue
        # bulb near the bottom, tapering to a point; sway grows toward the tip
        w = base_w * (math.sin(math.pi * min(1.0, 0.25 + t * 0.9)) ** 0.7) * (1 - t) ** 0.55
        cx = 7.5 + math.sin(t * math.pi * 1.6 + phase) * (0.4 + 2.3 * t)
        if w < 0.35:
            continue
        for x in range(s):
            d = abs(x - cx) / w
            if d > 1.15:
                continue
            core = 1 - d
            a = smooth(1.15 - d) * (1 - 0.55 * t)
            # broken tail in late frames: knock holes into the upper half
            if life > 0.5 and t > 0.55 and ((x * 7 + y * 3 + frame) % 5 == 0):
                a *= 0.3
            v = 0.72 + 0.28 * smooth(core * 1.6) * (1 - 0.4 * t)
            put(img, x, y, grey(v), quant(a))
    return img


def mote(frame):
    """Soft Reishi mote: big glow, medium dot, tiny twinkle cross."""
    s = 16
    img = new(s)
    c = 7.5
    if frame == 2:
        for (dx, dy, a) in ((0, 0, 1.0), (1, 0, 1.0), (0, 1, 1.0), (1, 1, 1.0),
                            (-1, 0, 0.5), (2, 0, 0.5), (0, -1, 0.5), (1, -1, 0.5),
                            (-1, 1, 0.5), (2, 1, 0.5), (0, 2, 0.5), (1, 2, 0.5),
                            (-2, 0, 0.2), (3, 1, 0.2), (1, -2, 0.2), (0, 3, 0.2)):
            put(img, 7 + dx, 7 + dy, WHITE, quant(a))
        return img
    r = 6.5 if frame == 0 else 4.0
    for y in range(s):
        for x in range(s):
            d = math.hypot(x - c, y - c) / r
            if d > 1:
                continue
            a = (1 - d) ** 1.6
            v = 0.8 + 0.2 * (1 - d)
            put(img, x, y, grey(v), quant(a))
    for (x, y) in ((7, 7), (8, 7), (7, 8), (8, 8)):
        put(img, x, y, WHITE, 255)
    return img


def crescent(frame, frames=3):
    """Getsuga / slash crescent: bulge points up (+V up), tips curl down to the sides. Thins out with age."""
    s = 32
    img = new(s)
    life = frame / (frames - 1)
    # outer disc minus a lower-offset inner disc; a smaller offset gives a thinner blade
    cx, cy, r_out = 15.5, 23.0, 15.0
    off = 6.0 - 2.6 * life
    r_in = r_out - 0.4
    rnd = random.Random(19 + frame)
    for y in range(s):
        for x in range(s):
            do = math.hypot(x - cx, y - cy)
            di = math.hypot(x - cx, y - (cy + off))
            edge_out = r_out + 0.6 - do
            edge_in = di - (r_in - 0.6)
            depth = min(edge_out, edge_in)
            if depth <= 0:
                continue
            ang = abs(math.atan2(x - cx, cy - y))   # 0 at the top, grows toward the tips
            taper = clamp(1.3 - ang / 1.75)
            if taper <= 0:
                continue
            a = smooth(depth / 1.8) * taper ** 0.8 * (1 - 0.35 * life)
            if life > 0.6 and rnd.random() < 0.35 * ang:
                a *= 0.35
            # hot white leading edge (outer), cooler grey trailing side
            lead = clamp(1 - edge_out / 2.2)
            v = 0.72 + 0.28 * lead
            put(img, x, y, grey(v), quant(min(1.0, a * 1.25), 8))
    return img


def ring(frame):
    """Flat shockwave ring for ground decals: thick bright band (0) or thin fading band (1)."""
    s = 32
    img = new(s)
    c = 15.5
    radius = 13.0
    width = 3.2 if frame == 0 else 1.6
    for y in range(s):
        for x in range(s):
            d = math.hypot(x - c, y - c)
            band = abs(d - radius) / width
            inner_glow = 0.18 * smooth((d - 4) / (radius - 4)) if d < radius else 0
            a = max(smooth(1 - band) * (1.0 if frame == 0 else 0.8), inner_glow)
            if a <= 0:
                continue
            v = 0.75 + 0.25 * smooth(1 - band)
            put(img, x, y, grey(v), quant(a, 8))
    return img


BONE = hexc("EDE6D6")
BONE_SHADE = hexc("B9AF9F")
BONE_LINE = hexc("6E665C")
MASK_RED = hexc("B0181E")


def shard(frame):
    """Hollow-mask fragment: bone white plate, dark outline, some with a red stripe."""
    s = 16
    img = new(s)
    shapes = [
        [(3, 2), (12, 4), (9, 13)],
        [(2, 6), (8, 2), (13, 7), (7, 13)],
        [(4, 3), (13, 2), (11, 9), (3, 12)],
        [(6, 2), (12, 12), (2, 10)],
    ]
    pts = shapes[frame]

    def inside(px, py):
        n = len(pts)
        sign = 0
        for i in range(n):
            ax, ay = pts[i]
            bx, by = pts[(i + 1) % n]
            cr = (bx - ax) * (py - ay) - (by - ay) * (px - ax)
            if cr != 0:
                if sign == 0:
                    sign = 1 if cr > 0 else -1
                elif (cr > 0) != (sign > 0):
                    return False
        return True

    fill = [[inside(x + 0.5, y + 0.5) for x in range(s)] for y in range(s)]
    for y in range(s):
        for x in range(s):
            if not fill[y][x]:
                continue
            edge = any(not (0 <= x + dx < s and 0 <= y + dy < s and fill[y + dy][x + dx])
                       for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if edge:
                col = BONE_LINE
            else:
                # light from top-left
                col = BONE if (x + y) < 14 else BONE_SHADE
                if frame in (1, 2) and abs((x - y) - (1 if frame == 1 else 2)) <= 0:
                    col = MASK_RED
                if frame in (1, 2) and abs((x - y) - (2 if frame == 1 else 3)) <= 0:
                    col = MASK_RED
            put(img, x, y, col, 255)
    return img


def ember(frame):
    """Glowing ember: 2x2 hot core with a one-pixel halo, dimmer each frame."""
    s = 16
    img = new(s)
    k = [1.0, 0.75, 0.5][frame]
    halo = [0.55, 0.35, 0.2][frame]
    for (x, y) in ((7, 7), (8, 7), (7, 8), (8, 8)):
        put(img, x, y, grey(k), 255)
    for (x, y) in ((6, 7), (6, 8), (9, 7), (9, 8), (7, 6), (8, 6), (7, 9), (8, 9)):
        put(img, x, y, grey(0.85 * k + 0.15), quant(halo + 0.2))
    for (x, y) in ((6, 6), (9, 6), (6, 9), (9, 9)):
        put(img, x, y, grey(0.8), quant(halo * 0.6))
    return img


def spark(frame):
    """Spark streak pointing up: hot head, fading tail."""
    s = 16
    img = new(s)
    length = 11 if frame == 0 else 7
    top = 2
    for i in range(length):
        y = top + i
        t = i / (length - 1)
        a = 1 - t * 0.85
        put(img, 7, y, grey(1 - 0.25 * t), quant(a, 8))
        if i < 3:
            put(img, 8, y, grey(0.9), quant(a * 0.7, 8))
            put(img, 6, y, grey(0.85), quant(a * 0.35, 8))
    return img


def dust(frame, frames=4):
    """Soft dust puff that grows and breaks up with age."""
    s = 16
    img = new(s)
    rnd = random.Random(41)
    blobs = [(rnd.uniform(-2.5, 2.5), rnd.uniform(-2.5, 2.5), rnd.uniform(2.2, 3.6)) for _ in range(6)]
    life = frame / (frames - 1)
    grow = 1.0 + 0.55 * life
    for y in range(s):
        for x in range(s):
            a = 0.0
            for (bx, by, br) in blobs:
                d = math.hypot(x - 7.5 - bx * grow, y - 7.5 - by * grow) / (br * grow)
                a = max(a, 1 - d)
            if a <= 0:
                continue
            a = smooth(a * 1.4) * (0.8 - 0.5 * life)
            if life > 0.4 and (x * 5 + y * 3 + frame) % 7 == 0:
                a *= 0.4
            v = 0.82 + 0.18 * clamp(1 - (x + y) / 30)   # lighter toward top-left
            put(img, x, y, grey(v), quant(a))
    return img


def streak(frame):
    """Vertical light streak. 0 tiles vertically (stack for pillars), 1 has tapered ends (single lines, ribbons)."""
    s = 16
    img = new(s)
    for y in range(s):
        if frame == 0:
            along = 1.0
        else:
            t = abs(y - 7.5) / 7.5
            along = smooth(1 - t) ** 0.6
        for x in range(s):
            d = abs(x - 7.5)
            if frame == 0:
                a = smooth(1 - d / 5.5) ** 1.3
                v = 0.7 + 0.3 * smooth(1 - d / 2.0)
            else:
                a = smooth(1 - d / 2.6)
                v = 0.8 + 0.2 * smooth(1 - d / 1.2)
            a *= along
            put(img, x, y, grey(v), quant(a, 7))
    return img


BF_WING = hexc("141118")
BF_VEIN = hexc("3B3047")
BF_EDGE = hexc("5A4A6E")
BF_BODY = hexc("050407")


def butterfly(frame):
    """Hell Butterfly (Jigokucho): black swallowtail, faint violet veins. Frame 0 open, frame 1 wings raised."""
    s = 16
    img = new(s)
    span = 1.0 if frame == 0 else 0.5

    def ell(px, py, cx, cy, rx, ry, rot):
        c, sn = math.cos(rot), math.sin(rot)
        lx = (px - cx) * c + (py - cy) * sn
        ly = -(px - cx) * sn + (py - cy) * c
        return (lx / rx) ** 2 + (ly / ry) ** 2

    for y in range(s):
        for x in range(s):
            ax = abs(x - 7.5) / span
            if ax < 0.9:
                continue
            fore = ell(ax, y, 3.6, 5.0, 3.6, 2.4, -0.55)        # forewing swept up and out
            hind = ell(ax, y, 2.6, 9.6, 2.2, 2.0, 0.4)          # rounder hindwing
            tail = 2.4 <= ax <= 3.6 and 11 <= y <= 13 and frame == 0 or (frame == 1 and 1.5 <= ax <= 2.5 and 11 <= y <= 13)
            if fore <= 1:
                col = BF_EDGE if fore > 0.62 else (BF_VEIN if (int(ax * 2) + y) % 5 == 0 else BF_WING)
            elif hind <= 1:
                col = BF_EDGE if hind > 0.7 else BF_WING
            elif tail:
                col = BF_WING
            else:
                continue
            put(img, x, y, col, 255)
    for y in range(4, 12):
        put(img, 7, y, BF_BODY, 255)
        put(img, 8, y, BF_BODY, 255)
    put(img, 6, 3, BF_BODY, 255)   # antennae
    put(img, 9, 3, BF_BODY, 255)
    put(img, 5, 2, BF_EDGE, 255)
    put(img, 10, 2, BF_EDGE, 255)
    return img


RIFT_CORE = hexc("050308")
RIFT_TEAL = hexc("2FD6C8")
RIFT_PURPLE = hexc("7A3BD1")


def rift(frame, frames=3):
    """Garganta tear: black jagged slit with tooth-like edges glowing teal into purple. Wider each frame."""
    s = 32
    img = new(s)
    rnd = random.Random(7)
    jag = [rnd.uniform(-1.0, 1.0) for _ in range(s)]
    open_ = (frame + 1) / frames
    for y in range(s):
        t = abs(y - 15.5) / 15.5
        half = (1.2 + 6.5 * open_) * (1 - t ** 1.7)
        if half <= 0.3:
            continue
        cx = 15.5 + jag[y] * 1.2 + math.sin(y * 0.45) * 1.5
        # teeth: zig-zag modulation of the edge
        tooth = 1.3 * open_ * (1 if (y // 2) % 2 == 0 else -0.6)
        left = half + tooth
        right = half - tooth * 0.8
        for x in range(s):
            dx = x - cx
            edge = left if dx < 0 else right
            d = abs(dx) / max(edge, 0.3)
            if d <= 0.72:
                put(img, x, y, RIFT_CORE, 255)
            elif d <= 1.0:
                put(img, x, y, lerpc(RIFT_TEAL, RIFT_PURPLE, (d - 0.72) / 0.28 * 0.5 + 0.5 * t), 255)
            elif d <= 1.45:
                a = smooth(1 - (d - 1.0) / 0.45) * 0.7
                put(img, x, y, lerpc(RIFT_PURPLE, RIFT_TEAL, t), quant(a))
    return img


def glow():
    """Soft round glow for orbs and flashes."""
    s = 32
    img = new(s)
    c = 15.5
    for y in range(s):
        for x in range(s):
            d = math.hypot(x - c, y - c) / 15.5
            if d > 1:
                continue
            a = (1 - d) ** 2.0
            v = 0.85 + 0.15 * (1 - d)
            put(img, x, y, grey(v), quant(a, 10))
    return img


def shoji():
    """Senkaimon light panel: glowing paper with a darker lattice (kumiko)."""
    s = 32
    img = new(s)
    for y in range(s):
        for x in range(s):
            edge = min(x, y, s - 1 - x, s - 1 - y)
            if edge < 1:
                continue
            frame_line = edge <= 2
            lattice = (x - 3) % 7 == 0 or (y - 3) % 7 == 0
            if frame_line:
                put(img, x, y, grey(0.55), 230)
            elif lattice:
                put(img, x, y, grey(0.6), 200)
            else:
                # paper: brighter in the middle
                d = math.hypot(x - 15.5, y - 15.5) / 22
                put(img, x, y, grey(0.92 + 0.08 * (1 - d)), quant(0.75 + 0.2 * (1 - d), 8))
    return img


def sword():
    """Zanpakuto flare: a katana silhouette, blade up, with a one-pixel glow outline."""
    s = 32
    img = new(s)
    solid = set()
    # blade with a slight curve, tip at the top
    for y in range(3, 22):
        t = (y - 3) / 19
        cx = 16 + (1 - t) * 1.5 * (1 - t)
        w = 1 if y < 6 else 2
        for x in range(int(cx) - w + 1, int(cx) + 1):
            solid.add((x, y))
        solid.add((int(cx), y))
    for x in range(12, 21):            # guard (tsuba)
        solid.add((x, 22))
        solid.add((x, 23))
    for y in range(24, 30):            # hilt
        solid.add((15, y))
        solid.add((16, y))
    for (x, y) in solid:
        put(img, x, y, WHITE, 255)
    for (x, y) in list(solid):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            p = (x + dx, y + dy)
            if p not in solid and img.getpixel(p)[3] == 0:
                put(img, p[0], p[1], grey(0.8), 110)
    return img


def silhouette():
    """Shunpo afterimage: soft standing figure (head, shoulders, robe flaring to the feet)."""
    s = 32
    img = new(s)
    for y in range(s):
        for x in range(s):
            dx = x - 15.5
            a = 0.0
            # head
            dh = math.hypot(dx, y - 5.5) / 2.8
            if dh < 1:
                a = max(a, 1 - dh * 0.6)
            # neck + torso + robe (hakama flares)
            if 8 <= y <= 30:
                t = (y - 8) / 22
                half = 4.6 + 1.6 * math.sin(min(1.0, t * 1.4) * math.pi / 2) + (1.8 * t if t > 0.55 else 0)
                if y < 10:
                    half = 2.0 + (y - 8) * 1.4
                d = abs(dx) / half
                if d < 1:
                    a = max(a, 1 - d * 0.7)
            # arms hanging at the sides
            if 10 <= y <= 20 and 4.8 <= abs(dx) <= 6.6:
                a = max(a, 0.7)
            if a <= 0:
                continue
            fade = 1 - clamp((y - 22) / 10) * 0.5       # feet fade out
            put(img, x, y, grey(0.85 + 0.15 * a), quant(a * 0.85 * fade, 6))
    return img


# ------------------------------------------------------------------------------------------------ pass 2 helpers

def vnoise(w, h, cell, seed):
    """Tileable value noise (period w x h), smooth-interpolated on a grid of `cell` pixels. Values 0..1."""
    rnd = random.Random(seed)
    gw, gh = max(1, w // cell), max(1, h // cell)
    g = [[rnd.random() for _ in range(gw)] for _ in range(gh)]
    out = [[0.0] * w for _ in range(h)]
    for y in range(h):
        fy = y / cell
        y0 = int(fy)
        ty = smooth(fy - y0)
        for x in range(w):
            fx = x / cell
            x0 = int(fx)
            tx = smooth(fx - x0)
            a = g[y0 % gh][x0 % gw]
            b = g[y0 % gh][(x0 + 1) % gw]
            c = g[(y0 + 1) % gh][x0 % gw]
            d = g[(y0 + 1) % gh][(x0 + 1) % gw]
            top = a + (b - a) * tx
            bot = c + (d - c) * tx
            out[y][x] = top + (bot - top) * ty
    return out


def fbm(w, h, seed, cells=(8, 4, 2), weights=(0.55, 0.3, 0.15)):
    layers = [vnoise(w, h, c, seed + i * 101) for i, c in enumerate(cells)]
    return [[sum(weights[i] * layers[i][y][x] for i in range(len(cells))) for x in range(w)] for y in range(h)]


def erode(img, amount, seed, bias=None, rim=0.12):
    """Noise-threshold dissolve: pixels whose noise (plus bias) falls under `amount` vanish; the pixels right at the
    dissolving front turn white-hot (the classic erosion rim). amount 0 leaves the image untouched."""
    if amount <= 0:
        return img
    n = fbm(img.width, img.height, seed, cells=(4, 2, 1), weights=(0.6, 0.3, 0.1))
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            v = n[y][x] + (bias(x, y) if bias else 0.0)
            if v < amount:
                px[x, y] = (0, 0, 0, 0)
            elif v < amount + rim:
                px[x, y] = (255, 255, 255, max(a, 200))
    return img


def noisy_alpha(img, seed, depth=0.45, cell=(4, 2, 1)):
    """Breaks alpha up with noise so that fading the particle erodes it: the vanilla particle shader discards
    alpha < 0.1, so as the particle's alpha drops, the low-noise pixels drop out first."""
    n = fbm(img.width, img.height, seed, cells=cell, weights=(0.6, 0.3, 0.1)[:len(cell)])
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a:
                px[x, y] = (r, g, b, int(a * (1 - depth + depth * n[y][x])))
    return img


def rot(x, y, a):
    c, s_ = math.cos(a), math.sin(a)
    return x * c - y * s_, x * s_ + y * c


# ------------------------------------------------------------------------------------------------ pass 2 sprites

def crescent2(frame):
    """Six frames: 0 the one-tick smear (wider, doubled, white), 1-2 the full crescent, 3-5 dissolving from the tips."""
    s = 32
    img = new(s)
    smear = frame == 0
    life = 0.0 if smear else (frame - 1) / 4
    cx, cy, r_out = 15.5, 23.0, 15.0
    off = (3.2 if smear else 6.0 - 2.6 * life)
    r_in = r_out - 0.4
    for y in range(s):
        for x in range(s):
            a = 0.0
            lead = 0.0
            for ghost, (gx, gy, ga) in enumerate(((0, 0, 1.0), (0, 2.6, 0.45)) if smear else ((0, 0, 1.0),)):
                do = math.hypot(x - cx - gx, y - cy - gy)
                di = math.hypot(x - cx - gx, y - (cy + gy + off))
                edge_out = r_out + 0.6 - do
                edge_in = di - (r_in - 0.6)
                depth = min(edge_out, edge_in)
                if depth <= 0:
                    continue
                ang = abs(math.atan2(x - cx, cy - y))
                taper = clamp(1.3 - ang / (2.4 if smear else 1.75))
                if taper <= 0:
                    continue
                aa = smooth(depth / 1.8) * taper ** 0.8 * ga
                if aa > a:
                    a = aa
                    lead = clamp(1 - edge_out / 2.2)
            if a <= 0:
                continue
            v = 1.0 if smear else 0.72 + 0.28 * lead
            put(img, x, y, grey(v), quant(min(1.0, a * 1.25), 8))
    amount = (0, 0, 0, 0.22, 0.42, 0.6)[frame]
    return erode(img, amount, 77 + frame, bias=lambda x, y: 0.4 * clamp(1 - abs(math.atan2(x - 15.5, 23 - y)) / 1.4) - 0.2)


def ring2(frame):
    """0 thick, 1 thin (as before), 2-3 the same eroding (late frames of flipbook rings)."""
    img = ring(frame % 2)
    if frame >= 2:
        erode(img, 0.35 if frame == 2 else 0.5, 300 + frame)
    return img


def glow_core():
    """Tight hot core with a short halo: the white-hot centre of the hot-core colour ramp."""
    s = 32
    img = new(s)
    c = 15.5
    for y in range(s):
        for x in range(s):
            d = math.hypot(x - c, y - c) / 15.5
            if d > 1:
                continue
            a = clamp(1.5 * (1 - d) ** 2.6 + (0.6 if d < 0.18 else 0))
            put(img, x, y, WHITE, quant(a, 10))
    return img


def dust2(frame):
    return noisy_alpha(dust(frame), 500 + frame, depth=0.55)


def petal(frame):
    """Sakura petal: rounded with the notch at the tip; four tumbling poses (rotation and foreshortening)."""
    s = 16
    img = new(s)
    angle = (0.3, 1.2, 2.3, 3.6)[frame]
    fore = (1.0, 0.62, 0.35, 0.82)[frame]
    for y in range(s):
        for x in range(s):
            u, v = rot(x - 7.5, y - 7.5, -angle)
            u /= 6.0
            v /= 3.6 * fore
            if abs(u) > 1:
                continue
            w = 0.95 * math.sin(math.pi * (u + 1) / 2) ** 0.7
            if u > 0.55:
                w *= 1 - (u - 0.55) * 0.9
            d = abs(v) / max(w, 0.01)
            if d > 1:
                continue
            if u > 0.72 and abs(v) < 0.22:          # the notch
                continue
            a = smooth((1 - d) * 3)
            base = clamp((-u + 0.2) / 1.2)          # deeper colour at the base: darker grey (tint shows richer)
            put(img, x, y, grey(1.0 - 0.28 * base), quant(a, 6))
    return img


def flake(frame):
    """Ice: 0 six-arm snowflake, 1 hexagonal plate, 2 long splinter, 3 small diamond glint."""
    s = 16
    img = new(s)
    c = 7.5
    for y in range(s):
        for x in range(s):
            dx, dy = x - c, y - c
            r = math.hypot(dx, dy)
            a = 0.0
            if frame == 0:
                ang = math.atan2(dy, dx)
                k = abs(math.sin(3 * ang))
                arm = r < 7 and (r * k < 0.75)
                twig = 2.5 < r < 5.5 and (abs(math.sin(3 * ang + 0.9)) * r < 0.6 or abs(math.sin(3 * ang - 0.9)) * r < 0.6)
                a = 1.0 if arm else 0.7 if twig else 0
                if r < 1.5:
                    a = 1
            elif frame == 1:
                hexd = max(abs(dx) * 0.866 + abs(dy) * 0.5, abs(dy))
                a = 1.0 if hexd < 4.6 else 0
                if 3.2 < hexd < 4.6:
                    a = 1.0
                elif hexd < 3.2:
                    a = 0.55 + 0.3 * clamp(1 - r / 3)
            elif frame == 2:
                u, v = rot(dx, dy, 0.6)
                if abs(u) < 7 and abs(v) < 1.6 * (1 - abs(u) / 7.5):
                    a = 0.95 - 0.3 * (abs(u) / 7)
            else:
                if abs(dx) + abs(dy) * 0.6 < 3.4:
                    a = 1 - (abs(dx) + abs(dy) * 0.6) / 4
                if (abs(dx) < 0.6 and abs(dy) < 6.5) or (abs(dy) < 0.6 and abs(dx) < 4):
                    a = max(a, 0.6)
            if a > 0:
                put(img, x, y, grey(0.82 + 0.18 * a), quant(a, 6))
    return img


def flame(frame, frames=6):
    """Fire tongue flipbook: forked tips that lick upward; white-hot core, ember-grey edge; the last frames dissolve."""
    s = 16
    img = new(s)
    life = frame / (frames - 1)
    height = 15 - 5 * life
    base_w = 5.6 - 2.2 * life
    rnd = random.Random(900 + frame)
    phase = frame * 1.1
    for y in range(s):
        t = (s - 1 - y) / height
        if t < 0 or t > 1:
            continue
        w = base_w * (math.sin(math.pi * min(1.0, 0.2 + t * 0.95)) ** 0.6) * (1 - t) ** 0.45
        cx = 7.5 + math.sin(t * math.pi * 2.1 + phase) * (0.3 + 1.9 * t)
        for x in range(s):
            d = abs(x - cx) / max(w, 0.3)
            fork = 0.0
            if t > 0.55:   # split the tip into two licks
                fork = 0.55 * clamp((t - 0.55) / 0.3) * (1 - abs(abs(x - cx) - w * 0.45) / max(w * 0.45, 0.4))
            if d > 1.1:
                continue
            a = smooth(1.1 - d) * (1 - 0.5 * t)
            if t > 0.6 and abs(x - cx) < w * 0.2:
                a *= 1 - clamp(fork)
            core = clamp(1 - d * 1.6) * (1 - t)
            put(img, x, y, grey(0.7 + 0.3 * clamp(core * 1.8)), quant(a))
    noisy_alpha(img, 950 + frame, depth=0.5)
    return erode(img, (0, 0, 0, 0.18, 0.36, 0.55)[frame], 980 + frame, bias=lambda x, y: -0.25 * (1 - y / 15))


def bolt(frame):
    """Lightning: a jagged bright line top to bottom with a side branch, 1 px hot core and a soft halo."""
    s = 16
    img = new(s)
    rnd = random.Random(1200 + frame)
    pts = [(7.5 + rnd.uniform(-1, 1), 0)]
    for i in range(1, 6):
        pts.append((7.5 + rnd.uniform(-4.5, 4.5), i * 3))
    branch_at = rnd.randint(1, 3)
    bx, by = pts[branch_at]
    branch = [(bx, by), (bx + rnd.choice((-1, 1)) * 4.5, by + 4.5)]

    def seg_dist(px_, py_, a, b):
        ax, ay = a
        bx_, by_ = b
        vx, vy = bx_ - ax, by_ - ay
        t = clamp(((px_ - ax) * vx + (py_ - ay) * vy) / (vx * vx + vy * vy + 1e-6))
        return math.hypot(px_ - ax - vx * t, py_ - ay - vy * t)

    for y in range(s):
        for x in range(s):
            d = min(seg_dist(x, y, pts[i], pts[i + 1]) for i in range(len(pts) - 1))
            d = min(d, seg_dist(x, y, branch[0], branch[1]) + 0.3)
            if d < 0.6:
                put(img, x, y, WHITE, 255)
            elif d < 2.2:
                put(img, x, y, grey(0.8), quant(0.55 * (1 - (d - 0.6) / 1.6)))
    return img


def burst(frame, frames=5):
    """Impact star: 0 a hot round core with short spikes, then long thin spikes, then dissolving fragments."""
    s = 32
    img = new(s)
    c = 15.5
    life = frame / (frames - 1)
    rnd = random.Random(1300)
    spikes = [(i * math.tau / 10 + rnd.uniform(-0.15, 0.15), rnd.uniform(0.7, 1.0)) for i in range(10)]
    core_r = 6.0 * (1 - life) ** 1.5
    for y in range(s):
        for x in range(s):
            dx, dy = x - c, y - c
            r = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            a = 0.0
            if r < core_r:
                a = 1.0
            elif r < core_r + 2.5:
                a = 0.6 * (1 - (r - core_r) / 2.5)
            for (sa, sl) in spikes:
                da = abs((ang - sa + math.pi) % math.tau - math.pi)
                length = (6 + 9 * min(1.0, life * 1.8 + 0.2)) * sl
                width = 0.11 * (1 - life * 0.5) * (1 - r / (length + 0.01))
                if r < length and da < width:
                    a = max(a, 0.9 * (1 - r / length) ** 0.4)
            if a > 0:
                put(img, x, y, grey(0.75 + 0.25 * clamp(1 - r / 10)), quant(a, 8))
    return erode(img, (0, 0, 0.12, 0.35, 0.58)[frame], 1350 + frame)


def wing(frame):
    """A right wing, root at the left edge middle. 0: Quincy Vollständig, fanned blades of light.
    1: Daiguren Hyorinmaru, a crystalline ice wing with spines and a jagged trailing edge (pass 2; the ice wings now use
    the icewing family). 2: Daiguren's ice tail, root at the top centre. 3: one of Daiguren's ice flowers (16 px)."""
    if frame == 2:
        return ice_tail()
    if frame == 3:
        return ice_flower()
    s = 32
    img = new(s)
    if frame == 0:
        for i in range(7):
            ang = math.radians(-50 + i * 17)
            length = 26 - abs(i - 2) * 2.2
            for k in range(int(length * 3)):
                t = k / (length * 3)
                x = 1 + math.cos(ang) * t * length
                y = 17 - math.sin(ang) * t * length
                w = 2.4 * (1 - t) ** 0.7 + 0.3
                for oy in range(-3, 4):
                    for ox in range(-3, 4):
                        d = math.hypot(ox, oy) / w
                        if d < 1:
                            px, py = int(round(x + ox)), int(round(y + oy))
                            if 0 <= px < s and 0 <= py < s:
                                old = img.getpixel((px, py))[3] / 255
                                a = max(old, (1 - d) * (0.55 + 0.45 * (1 - t)))
                                put(img, px, py, grey(0.8 + 0.2 * (1 - d)), quant(a, 6))
        return img
    for y in range(s):
        for x in range(s):
            u = x / 31.0
            v = (16 - y) / 16.0                       # up positive
            top = 0.35 + 0.65 * math.sin(min(1.0, u * 1.2) * math.pi / 2) - 0.25 * u * u
            bottom = -0.25 - 0.25 * u + 0.18 * abs(math.sin(u * 14))   # jagged lower edge
            if bottom < v < top:
                dn = min(v - bottom, top - v)
                a = 0.45 + 0.35 * clamp(1 - dn * 6)
                spine = any(abs(v - (top - (top - bottom) * f) * 1.0) < 0.035 + 0.02 * (1 - u) for f in (0.0,))
                for k in range(4):                     # spines fanning from the root
                    ang = 0.75 - k * 0.42
                    if abs(v - math.tan(ang) * u * 0.9 + 0.05) < 0.03 + 0.03 * (1 - u):
                        a = 0.95
                put(img, x, y, grey(0.82 + 0.18 * a), quant(a, 6))
    return img


def _blade(img, root, ang, length, width, edge_v=1.0, body_a=0.5, facet=True):
    """One ice blade (a long pointed leaf) from `root` at `ang` (radians, 0 = right, + = up), drawn over `img` keeping
    the brighter of old and new: bright 1 px rim, a faceted translucent body and a bright central spine."""
    s = img.width
    rx, ry = root
    dx, dy = math.cos(ang), -math.sin(ang)
    px = img.load()
    for y in range(s):
        for x in range(s):
            ox, oy = x + 0.5 - rx, y + 0.5 - ry
            u = ox * dx + oy * dy                     # along the blade
            v = -ox * dy + oy * dx                    # across it
            if u < -0.5 or u > length:
                continue
            t = clamp(u / length)
            w = width * math.sin(math.pi * min(1.0, 0.12 + t * 1.05)) ** 0.55 * (1 - t) ** 0.35 + 0.35
            d = abs(v)
            if d > w:
                continue
            if w - d < 1.0:
                a, g = 1.0, edge_v
            elif d < 0.55:
                a, g = 0.9, 0.97
            else:
                # crystal facets: the two halves of the blade catch the light differently, banded along its length
                band = int(u / 3.5) % 2
                a = body_a + (0.12 if (v > 0) != bool(band) else 0.0) if facet else body_a
                g = 0.8 + (0.1 if v > 0 else 0.0)
            old = px[x, y]
            na = quant(a, 6)
            if na > old[3] or (na == old[3] and grey(g)[0] > old[0]):
                px[x, y] = (*grey(g), na)


def icewing(frame, frames=4):
    """Daiguren Hyorinmaru's right ice wing unfolding (0 folded up behind the back .. 3 fully spread). Root at the left
    edge middle like `wing`. A thick leading spar with long ice feathers hanging from it, fanning open frame by frame."""
    s = 32
    img = new(s)
    f = (0.22, 0.5, 0.78, 1.0)[frame]
    root = (1.5, 16.5)
    spar_full, spar_folded = math.radians(30), math.radians(78)
    spar = spar_folded + (spar_full - spar_folded) * f
    spar_len = 29 * (0.62 + 0.38 * f)
    # feathers: (distance along the spar, full-spread angle, length, width)
    feathers = [(2.0, -62, 13, 2.2), (5.5, -42, 16, 2.4), (9.5, -24, 18, 2.4), (14.0, -9, 17, 2.2), (18.5, 4, 13, 2.0)]
    for dist, a_full, length, width in reversed(feathers):
        d = dist * (0.55 + 0.45 * f)
        fr = (root[0] + math.cos(spar) * d, root[1] - math.sin(spar) * d)
        ang = spar + (math.radians(a_full) - spar) * f   # folded: lying along the spar
        _blade(img, fr, ang, length * (0.6 + 0.4 * f), width, edge_v=0.95, body_a=0.42)
    _blade(img, root, spar, spar_len, 2.8, edge_v=1.0, body_a=0.62)
    if frame == 0:
        # a frost glint at the root as the ice forms
        for (x, y, a) in ((2, 16, 1.0), (3, 16, 0.8), (2, 15, 0.8), (2, 17, 0.8), (1, 16, 0.6), (4, 16, 0.5)):
            put(img, x, y, WHITE, quant(a))
    return img


def ice_tail():
    """Daiguren's ice tail, hanging from the top centre: tapering segments with a bright rim, a spine down the middle
    and small spikes jutting out and down at every joint; a sharp tip."""
    s = 32
    img = new(s)
    seg = 4.2
    for y in range(s):
        t = y / 30.0
        if t > 1:
            continue
        w = 5.2 * (1 - t) ** 0.85 + 0.45
        cx = 15.5 + math.sin(t * 2.4) * 1.2 * t          # a slight sway toward the tip
        k = (y % seg) / seg
        for x in range(s):
            d = abs(x + 0.5 - cx)
            a = 0.0
            g = 0.82
            # the joint pinches in a little at the top of each segment
            ww = w * (0.82 + 0.18 * smooth(k * 2.5))
            if d < ww:
                if ww - d < 1.0 or k < 0.18:
                    a, g = 1.0, 1.0 if ww - d < 1.0 else 0.92
                elif d < 0.6:
                    a, g = 0.9, 0.97
                else:
                    a, g = 0.48 + (0.1 if x + 0.5 > cx else 0.0), 0.82 + (0.08 if x + 0.5 > cx else 0.0)
            # joint spikes: a short triangle on each side, pointing out and down
            if a == 0 and t < 0.85:
                j = y % int(seg)
                spike_len = 3.2 * (1 - t) + 0.8
                if j <= 2 and ww <= d < ww + spike_len * (1 - j / 3.0):
                    a, g = 0.85, 0.95
            if a > 0:
                put(img, x, y, grey(g), quant(a, 6))
    return img


def ice_flower():
    """One of Daiguren's three ice flowers: four diamond petals around a small centre (drawn grey; tinted violet)."""
    s = 16
    img = new(s)
    c = 7.5
    for y in range(s):
        for x in range(s):
            dx, dy = x - c, y - c
            a, g = 0.0, 0.85
            for k in range(4):
                u, v = rot(dx, dy, -k * math.pi / 2)
                # diamond centred 3.6 px out along u: |u - 3.6| / 3.4 + |v| / 2.2 <= 1
                m = abs(u - 3.7) / 3.5 + abs(v) / 2.3
                if m <= 1:
                    rim = m > 0.72
                    a = max(a, 1.0 if rim else 0.62)
                    g = 1.0 if rim else 0.82 + (0.1 if v > 0 else 0.0)
            if math.hypot(dx, dy) < 1.6:
                a, g = 1.0, 1.0
            if a:
                put(img, x, y, grey(g), quant(a, 6))
    return img


def crest():
    """Homonka: the hornet's crest, four pointed petals on the diagonals around a hollow ring, outlined."""
    s = 32
    img = new(s)
    c = 15.5
    for y in range(s):
        for x in range(s):
            dx, dy = x - c, y - c
            r = math.hypot(dx, dy)
            a = 0.0
            for k in range(4):
                u, v = rot(dx, dy, -(math.pi / 4 + k * math.pi / 2))
                if u < 3:
                    continue
                t = (u - 3) / 11.5
                if t > 1:
                    continue
                w = 4.6 * math.sin(math.pi * min(1.0, t * 1.15)) ** 0.8 * (1 - t) ** 0.35
                d = abs(v) / max(w, 0.01)
                if d < 1:
                    a = max(a, 1.0 if d > 0.72 or t > 0.9 else 0.62)
            if 2.6 < r < 4.4:
                a = 1.0
            if a:
                put(img, x, y, grey(0.8 + 0.2 * a), quant(a, 6))
    return img


PAPER = hexc("EFE6CF")
INK = hexc("1C1712")
BURN = hexc("FF9A2E")
CHAR = hexc("3A2412")


def paper(frame, frames=5):
    """Name Slip: a paper strip with ink strokes burning away from the bottom up; a glowing burnt front."""
    s = 16
    img = new(s)
    life = frame / (frames - 1)
    burn_y = 15.5 - life * 17                     # everything below this is gone
    rnd = random.Random(1500)
    jag = [rnd.uniform(-1.2, 1.2) for _ in range(s)]
    for y in range(1, 15):
        for x in range(5, 11):
            front = burn_y + jag[x]
            if y > front + 0.5:
                continue
            col = PAPER
            if x in (7, 8) and y % 3 != 0 and 3 <= y <= 12:
                col = INK
            if front - y < 1.2:
                col = BURN
            elif front - y < 2.2:
                col = CHAR
            put(img, x, y, col, 255)
    return img


def vein(frame):
    """Blut Vene: branching veins spreading from the centre (2 seeds)."""
    s = 32
    img = new(s)
    rnd = random.Random(1600 + frame)

    def grow(x, y, ang, length, width, depth):
        for k in range(int(length)):
            x += math.cos(ang)
            y += math.sin(ang)
            ang += rnd.uniform(-0.35, 0.35)
            for oy in (-1, 0, 1):
                for ox in (-1, 0, 1):
                    d = math.hypot(ox, oy)
                    if d <= width:
                        put(img, int(x) + ox, int(y) + oy, WHITE if d < 0.5 else grey(0.8), 255 if d < 0.5 else 140)
            if depth < 3 and rnd.random() < 0.18:
                grow(x, y, ang + rnd.choice((-0.9, 0.9)), length * 0.5, max(0.4, width - 0.4), depth + 1)

    for i in range(6):
        grow(15.5, 15.5, i * math.tau / 6 + rnd.uniform(-0.3, 0.3), 14, 1.0, 0)
    return img


def stitch(frame):
    """0: an X cross stitch; 1: a straight running stitch with ticks (thread lines closing a wound)."""
    s = 16
    img = new(s)
    for y in range(s):
        for x in range(s):
            dx, dy = x - 7.5, y - 7.5
            a = 0
            if frame == 0:
                if (abs(dx - dy) < 1.0 or abs(dx + dy) < 1.0) and abs(dx) < 6:
                    a = 1.0
            else:
                if abs(dy) < 0.7 and abs(dx) < 7:
                    a = 0.8
                if abs(dx) % 4 < 1 and abs(dy) < 3.5 and abs(dx) < 7:
                    a = 1.0
            if a:
                put(img, x, y, WHITE, quant(a))
    return img


# ------------------------------------------------------------------------------------------------ pass 4 sprites

# Cherry-blossom petal (Senbonzakura). The owner's note: "more flower petals shaped rather than just confetti shaped".
# A real sakura petal: a narrow stem end widening to round shoulders, with the small V notch in the tip. Drawn in its own
# colours (spawn it with a white tint): deep pink at the stem and the shaded rim, the body pink, a paler heart, and a
# white glint along one edge, because every petal is a tiny blade. Eight poses tumble it: face-on, turning, edge-on
# (a white sliver), its paler back, and round again. Each pose is also turned in the plane.
PETAL_DEEP = hexc("C93A6E")
PETAL_RIM = hexc("EE74A4")
PETAL_PINK = hexc("FFA6C9")
PETAL_PALE = hexc("FFE3EE")
PETAL_POSES = ((20, 1.0, False), (62, 0.78, False), (108, 0.44, False), (150, 0.15, False), (198, 0.48, True),
               (244, 0.8, True), (292, 1.0, False), (336, 0.6, False))


def _petal_width(u):
    """Half width of the petal outline at u (0 stem .. 1 tip), 0..1."""
    if u < 0.0 or u > 1.0:
        return 0.0
    if u < 0.6:
        return (u / 0.6) ** 0.62
    return max(0.0, 1 - ((u - 0.6) / 0.4) ** 2.4) ** 0.5


def petal4(frame, slender):
    s = 16
    img = new(s)
    ang, squash, back = PETAL_POSES[frame]
    length = 13.6 if slender else 13.0
    half = (3.3 if slender else 4.7) * squash
    a = math.radians(ang + (28 if slender else 0))
    side = -1.0 if slender else 1.0                    # which edge carries the glint
    sliver = squash < 0.2
    for y in range(s):
        for x in range(s):
            cover, su, sc = 0, 0.0, 0.0
            for sy in range(3):
                for sx in range(3):
                    px, py = x + (sx + 0.5) / 3 - 8, y + (sy + 0.5) / 3 - 8
                    rx, ry = rot(px, py, -a)
                    u = 0.5 - ry / length
                    if sliver:
                        inside = 0.0 <= u <= 1.0 and abs(rx) <= 0.6 * _petal_width(u) + 0.25
                        c = 0.0
                    else:
                        c = rx / half
                        w = _petal_width(u)
                        inside = w > 0 and abs(c) <= w and not (u > 0.8 and abs(c) < (u - 0.8) * 1.5)
                    if inside:
                        cover += 1
                        su += u
                        sc += c
            if cover < 3:
                continue
            u, c = su / cover, sc / cover
            if sliver:
                col = WHITE if 0.18 < u < 0.86 else PETAL_PINK
            else:
                cn = c / max(_petal_width(u), 0.08) * side
                if cn > 0.45 and 0.2 < u < 0.93:
                    col = WHITE
                elif u < 0.2:
                    col = PETAL_DEEP
                elif cn < -0.62:
                    col = PETAL_RIM
                elif abs(cn) < 0.4 and u > 0.34:
                    col = PETAL_PALE
                else:
                    col = PETAL_PINK
                if slender and col == PETAL_PINK:
                    col = lerpc(PETAL_PINK, PETAL_RIM, 0.45)
                if back:
                    col = lerpc(col, PETAL_PALE, 0.5)
            put(img, x, y, col, 255 if cover >= 5 else 150)
    return img


def _rows(img, rows):
    """rows: (y, x0, shades): one grey per pixel from x0 rightward. Crisp pixel placement for the standing blades."""
    for y, x0, shades in rows:
        for i, v in enumerate(shades):
            if v is not None:
                put(img, x0 + i, y, grey(v), 255)


def blade(frame):
    """Standing blades on 32 x 32, tip up, tintable greys: 0 giant katana blade (Senbonzakura Kageyoshi's rows),
    1 ice spire, 2 hornet stinger (Suzumebachi), 3 missile (Jakuho Raikoben), 4 Zangetsu's cleaver, 5 a needle of light."""
    s = 32
    img = new(s)
    if frame == 0:
        rows = []
        for y in range(1, 32):
            t = (31 - y) / 30.0                              # 0 at the ground .. 1 at the tip
            lean = int(round(2.4 * t * t))                   # the curve of a katana, toward its back
            w = 6 if t < 0.78 else max(1, int(round(6 * (1 - ((t - 0.78) / 0.22) ** 1.25))))
            shades = [0.42, 0.6, 0.74, 0.74, 0.9, 1.0][:w] if w >= 6 else ([0.42, 0.6, 0.74, 0.9, 1.0][-w:] if w > 1 else [1.0])
            if w >= 6 and (y // 3) % 2 == 0:
                shades = [0.42, 0.6, 0.74, 0.9, 0.9, 1.0]    # the wave of the temper line
            rows.append((y, 12 - lean + (6 - w if w < 6 else 0) * 0, shades))
        _rows(img, rows)
    elif frame == 1:
        from PIL import ImageDraw
        d = ImageDraw.Draw(img)

        def spire(tipx, tipy, left, right, base, light, dark):
            d.polygon([(tipx, tipy), (left, base), (tipx, base)], fill=grey(dark) + (255,))
            d.polygon([(tipx, tipy), (tipx, base), (right, base)], fill=grey(light) + (255,))
            d.line([(tipx, tipy), (tipx, base)], fill=(255, 255, 255, 255))

        spire(8, 14, 5, 12, 31, 0.86, 0.6)
        spire(24, 10, 20, 28, 31, 0.8, 0.55)
        spire(16, 1, 10, 22, 31, 0.95, 0.68)
        d.line([(11, 26), (14, 20)], fill=grey(0.5) + (255,))
        d.line([(20, 24), (18, 17)], fill=(255, 255, 255, 255))
    elif frame == 2:
        rows = []
        for y in range(1, 24):
            hw = 0.4 + 2.3 * (y - 1) / 22.0
            x0, x1 = int(round(15.5 - hw)), int(round(15.5 + hw))
            n = x1 - x0 + 1
            rows.append((y, x0, [0.5 if i == 0 and n > 2 else 0.78 if i == n - 1 and n > 2 else 1.0 for i in range(n)]))
        for y in range(24, 31):                              # the banded base of the stinger
            v = 0.3 if (y - 24) % 3 == 1 else 0.95
            w = 8 if y < 29 else 6
            rows.append((y, 16 - w // 2, [v * (0.75 if i in (0, w - 1) else 1.0) for i in range(w)]))
        _rows(img, rows)
    elif frame == 3:
        rows = []
        for y in range(1, 31):
            if y < 10:
                hw = 0.5 + 4.5 * (y - 1) / 9.0
            elif y < 26:
                hw = 5.0
            else:
                hw = 3.0
            x0, x1 = int(round(15.5 - hw)), int(round(15.5 + hw))
            n = x1 - x0 + 1
            band = y in (11, 12, 22, 23) or y >= 26
            row = []
            for i in range(n):
                f = i / max(1, n - 1)
                v = 0.55 + 0.45 * math.sin(math.pi * (0.15 + 0.7 * f)) ** 2 + (0.12 if 0.25 < f < 0.45 else 0)
                row.append(0.34 if band else min(1.0, v))
            rows.append((y, x0, row))
        for y in range(20, 30):                              # fins
            reach = int(round((y - 20) * 0.55))
            rows.append((y, 10 - reach, [0.7] * (reach + 1)))
            rows.append((y, 21, [0.7] * (reach + 1)))
        _rows(img, rows)
    elif frame == 4:
        rows = []
        for y in range(2, 27):
            if y < 11:
                w = 1 + int(round(8 * ((y - 2) / 9.0) ** 0.75))
            elif y < 24:
                w = 9
            else:
                w = 9 - (y - 23) * 2
            w = max(2, w)
            row = [0.22, 0.3] + [0.44] * max(0, w - 4) + [0.86, 1.0]
            rows.append((y, 11, row[:2] + row[2:][-(w - 2):] if w >= 4 else [0.3, 1.0][:w]))
        for y in range(27, 32):                              # the tang, wrapped in cloth
            rows.append((y, 11, [0.92, 0.7, 0.92] if y % 2 else [0.62, 0.92, 0.62]))
        _rows(img, rows)
    else:
        for y in range(32):
            taper = y < 5
            if not taper:
                put(img, 14, y, grey(0.8), 120)
                put(img, 17, y, grey(0.8), 120)
            put(img, 15, y, WHITE, 255)
            if y >= 2:
                put(img, 16, y, WHITE, 255)
    return img


def segment(frame):
    """Solid pieces on 32 x 32, tintable greys: 0 a Zabimaru blade segment with its fang, 1 a bone vertebra,
    2 the serpent skull of Hihio Zabimaru (facing right), 3 Hyorinmaru's dragon head (facing right), 4 the Quincy cross,
    5 an armour plate (Fullbring)."""
    from PIL import ImageDraw
    s = 32
    img = new(s)
    d = ImageDraw.Draw(img)

    def g(v):
        return grey(v) + (255,)

    if frame == 0:
        d.polygon([(9, 5), (21, 5), (21, 27), (9, 27)], fill=g(0.7))
        d.rectangle([9, 5, 11, 27], fill=g(0.4))             # the back
        d.rectangle([19, 5, 21, 27], fill=g(1.0))            # the edge
        d.polygon([(21, 5), (29, 2), (21, 14)], fill=g(0.95))    # the fang
        d.line([(21, 5), (29, 2)], fill=g(1.0))
        d.rectangle([9, 25, 21, 27], fill=g(0.32))           # the joint
        d.rectangle([13, 9, 15, 11], fill=g(0.45))
        d.line([(12, 16), (18, 16)], fill=g(0.55))
    elif frame == 1:
        d.polygon([(2, 16), (10, 11), (10, 21)], fill=g(0.8))
        d.polygon([(29, 16), (21, 11), (21, 21)], fill=g(0.8))
        d.polygon([(14, 2), (17, 2), (18, 11), (13, 11)], fill=g(0.86))
        d.ellipse([9, 9, 22, 23], fill=g(0.92))
        d.arc([9, 9, 22, 23], 20, 160, fill=g(0.6))
        d.rectangle([14, 14, 17, 17], fill=g(0.25))
        d.line([(11, 13), (13, 11)], fill=g(1.0))
        d.line([(3, 16), (9, 16)], fill=g(0.62))
        d.line([(22, 16), (28, 16)], fill=g(0.62))
    elif frame == 2:
        d.ellipse([4, 5, 20, 19], fill=g(0.9))               # the cranium
        d.polygon([(14, 9), (29, 12), (29, 17), (14, 18)], fill=g(0.9))     # the muzzle
        d.polygon([(8, 20), (26, 21), (27, 24), (10, 25)], fill=g(0.78))    # the jaw, open
        d.polygon([(4, 9), (1, 3), (8, 6)], fill=g(0.7))     # a horn of bone at the back
        d.rectangle([12, 10, 15, 13], fill=g(0.12))          # the eye socket
        d.point([(13, 11)], fill=g(1.0))
        d.rectangle([26, 13, 27, 14], fill=g(0.3))           # the nostril
        for x in (18, 22, 26):
            d.polygon([(x, 17), (x + 2, 17), (x + 1, 21)], fill=g(1.0))     # upper fangs
        for x in (16, 20, 24):
            d.polygon([(x, 21), (x + 2, 21), (x + 1, 18)], fill=g(1.0))     # lower fangs
        d.line([(6, 8), (10, 6), (16, 6)], fill=g(1.0))
        d.line([(8, 16), (12, 18)], fill=g(0.55))
        d.line([(17, 8), (19, 11)], fill=g(0.5))             # a crack
    elif frame == 3:
        d.polygon([(5, 14), (11, 8), (21, 9), (29, 13), (30, 16), (23, 18), (13, 19), (6, 18)], fill=g(0.88))
        d.polygon([(12, 20), (24, 19), (28, 21), (15, 24)], fill=g(0.72))   # the lower jaw
        d.polygon([(11, 9), (2, 1), (8, 11)], fill=g(1.0))   # horns swept back
        d.polygon([(15, 8), (8, 0), (12, 9)], fill=g(0.82))
        d.polygon([(5, 14), (0, 12), (4, 17)], fill=g(0.7))  # the mane, two spikes
        d.polygon([(6, 18), (1, 20), (7, 21)], fill=g(0.7))
        d.rectangle([18, 11, 20, 12], fill=g(0.1))           # the eye
        d.point([(19, 11)], fill=g(1.0))
        d.line([(11, 9), (21, 10), (29, 13)], fill=g(1.0))   # the brow ridge
        d.line([(29, 15), (31, 19), (29, 23)], fill=g(0.95))     # the whisker
        for x in (22, 25):
            d.polygon([(x, 18), (x + 1, 18), (x, 20)], fill=g(1.0))
        d.point([(28, 14)], fill=g(0.3))
    elif frame == 4:
        d.rectangle([14, 3, 17, 28], fill=g(0.95))
        d.rectangle([6, 11, 25, 14], fill=g(0.95))
        d.rectangle([12, 2, 19, 4], fill=g(1.0))             # flared ends
        d.rectangle([12, 27, 19, 29], fill=g(1.0))
        d.rectangle([5, 9, 7, 16], fill=g(1.0))
        d.rectangle([24, 9, 26, 16], fill=g(1.0))
        d.rectangle([15, 12, 16, 13], fill=g(0.5))
        d.line([(14, 5), (14, 26)], fill=g(0.7))
        d.line([(8, 14), (23, 14)], fill=g(0.7))
    else:
        d.polygon([(8, 4), (24, 4), (29, 16), (24, 28), (8, 28), (3, 16)], fill=g(0.62))
        d.polygon([(10, 7), (22, 7), (26, 16), (22, 25), (10, 25), (6, 16)], fill=g(0.86))
        d.polygon([(10, 7), (22, 7), (20, 10), (11, 10)], fill=g(1.0))
        d.line([(6, 16), (26, 16)], fill=g(0.4))
        d.line([(16, 7), (16, 25)], fill=g(0.55))
        d.rectangle([12, 12, 13, 13], fill=g(1.0))
    return img


def hitmark(frame):
    """Empowered-hit marks on 32 x 32, tintable greys, every edge hard (no falloff at all: these flash for a few
    ticks and must read as cut shapes): 0 the Soul Reaper's nick, a thin crescent like a blade's edge, bright on its
    outer rim; 1 the Quincy's five-point cross, thin hard points round a white heart; 2 the Fullbringer's hexagonal
    ring with lit corners; 3 a hard Reishi shard, a tall faceted diamond, point up (for velocity-facing spawns).
    Pass 5 (charges and Kido), same rules: 4 the Kido sigil, two rings and a six-point star of lines, no writing;
    5 a reticle, a ring broken in four with ticks pointing in and a small inner ring; 6 a rod of light, a tall bar with
    a lit edge and a hard point (Bakudo rods, velocity-facing); 7 a five-point star drawn in one line inside a ring
    (the Quincy seal)."""
    s = 32
    img = new(s)
    c = 15.5
    if frame == 0:
        # a crescent between two circles: thickest in the middle, both ends tapering to a point
        cx, cy, r_out = 15.5, 23.5, 14.0
        for y in range(s):
            for x in range(s):
                do = math.hypot(x - cx, y - cy)
                ang = abs(math.atan2(x - cx, cy - y))
                if ang > 1.2 or do > r_out:
                    continue
                thick = 4.2 * (1 - (ang / 1.2) ** 1.6)
                depth = r_out - do
                if depth > thick:
                    continue
                v = 1.0 if depth < 1.2 else 0.7           # the edge, then the body a hard step darker
                put(img, x, y, grey(v), 255)
    elif frame == 1:
        from PIL import ImageDraw
        d = ImageDraw.Draw(img)
        pts, spines = [], []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5
            r = 14.6 if i % 2 == 0 else 3.9
            pts.append((c + r * math.cos(a), c + r * math.sin(a)))
            if i % 2 == 0:
                spines.append((c + 12.6 * math.cos(a), c + 12.6 * math.sin(a)))
        d.polygon(pts, fill=grey(0.72) + (255,))
        for sx_, sy_ in spines:
            d.line([(c, c), (sx_, sy_)], fill=WHITE + (255,))       # a white spine down each point
        d.ellipse([c - 2.6, c - 2.6, c + 2.6, c + 2.6], fill=WHITE + (255,))      # the white heart
    elif frame == 2:
        from PIL import ImageDraw
        d = ImageDraw.Draw(img)

        def hexagon(r):
            return [(c + r * math.cos(i * math.pi / 3), c + r * math.sin(i * math.pi / 3)) for i in range(6)]

        d.polygon(hexagon(15.0), fill=WHITE + (255,))                 # the lit outer rim
        d.polygon(hexagon(13.8), fill=grey(0.7) + (255,))             # the band
        d.polygon(hexagon(12.2), fill=(0, 0, 0, 0))
        d.polygon(hexagon(9.6), outline=grey(0.7) + (110,))           # a faint inner hexagon: one hard step
        for (vx, vy) in hexagon(14.0):
            d.rectangle([round(vx) - 1, round(vy) - 1, round(vx), round(vy)], fill=WHITE + (255,))   # lit corners
    elif frame == 4:
        from PIL import ImageDraw
        d = ImageDraw.Draw(img)
        d.ellipse([c - 15, c - 15, c + 15, c + 15], outline=WHITE + (255,), width=2)          # the outer ring, lit
        d.ellipse([c - 11.5, c - 11.5, c + 11.5, c + 11.5], outline=grey(0.7) + (255,), width=1)
        star = [(c + 11.5 * math.cos(-math.pi / 2 + i * math.pi / 3), c + 11.5 * math.sin(-math.pi / 2 + i * math.pi / 3))
                for i in range(6)]
        for tri in (star[0::2], star[1::2]):                                                 # the six-point star
            d.polygon(tri, outline=grey(0.85) + (255,))
        for i in range(12):                                                                  # ticks between the rings
            a = i * math.pi / 6 + math.pi / 12
            d.line([(c + 12.6 * math.cos(a), c + 12.6 * math.sin(a)), (c + 14.0 * math.cos(a), c + 14.0 * math.sin(a))],
                   fill=grey(0.7) + (255,))
        d.ellipse([c - 2, c - 2, c + 2, c + 2], fill=WHITE + (255,))
    elif frame == 5:
        from PIL import ImageDraw
        d = ImageDraw.Draw(img)
        for i in range(4):                                                                   # the ring, broken in four
            a0 = i * 90 + 14
            d.arc([c - 14.5, c - 14.5, c + 14.5, c + 14.5], a0, a0 + 62, fill=WHITE + (255,), width=2)
        for i in range(4):                                                                   # ticks pointing in
            a = i * math.pi / 2
            d.line([(c + 15 * math.cos(a), c + 15 * math.sin(a)), (c + 9 * math.cos(a), c + 9 * math.sin(a))],
                   fill=WHITE + (255,), width=2)
        d.ellipse([c - 4.5, c - 4.5, c + 4.5, c + 4.5], outline=grey(0.75) + (255,), width=1)
        d.rectangle([c - 0.5, c - 0.5, c + 0.5, c + 0.5], fill=WHITE + (255,))
    elif frame == 6:
        for y in range(s):
            for x in range(s):
                dx, dy = x - c, y - c
                tip = 15.5 - abs(dx) * 3.0               # a hard point at the top
                if abs(dx) > 2.6 or dy < -tip or dy > 14.5:
                    continue
                v = 1.0 if dx >= 0.8 or abs(dx) < 0.6 else 0.62      # lit edge and core, shaded side
                put(img, x, y, grey(v), 255)
    elif frame == 7:
        from PIL import ImageDraw
        d = ImageDraw.Draw(img)
        d.ellipse([c - 15, c - 15, c + 15, c + 15], outline=WHITE + (255,), width=2)
        pts = [(c + 13 * math.cos(-math.pi / 2 + i * 4 * math.pi / 5), c + 13 * math.sin(-math.pi / 2 + i * 4 * math.pi / 5))
               for i in range(6)]
        d.line(pts, fill=grey(0.88) + (255,), width=1)                                       # the star in one line
        d.ellipse([c - 1.8, c - 1.8, c + 1.8, c + 1.8], fill=WHITE + (255,))
    else:
        for y in range(s):
            for x in range(s):
                dx, dy = x - c, y - c
                half = 4.2 * (1 - abs(dy) / 14.5)
                if abs(dy) > 14.5 or abs(dx) > half:
                    continue
                v = 1.0 if dx >= 0 else 0.66            # two facets: lit right, shaded left
                if abs(dx) < 0.6:
                    v = 1.0                              # the ridge
                put(img, x, y, grey(v), 255)
    return img


def _poly_mask(pts, s=32):
    """Pixel centres inside a polygon (even-odd), as a set of (x, y): hard-edged fills for the bone shapes."""
    inside = set()
    n = len(pts)
    for y in range(s):
        py = y + 0.5
        for x in range(s):
            px = x + 0.5
            hit = False
            for i in range(n):
                ax, ay = pts[i]
                bx, by = pts[(i + 1) % n]
                if (ay > py) != (by > py) and px < ax + (py - ay) * (bx - ax) / (by - ay):
                    hit = not hit
            if hit:
                inside.add((x, y))
    return inside


def _shade_fill(img, cells, light=1.0, body=0.8, dark=0.45, rim=None):
    """Fills a cell set: a one-pixel dark outline, the body, and a lit rim on the top-left edges (hard steps only)."""
    for (x, y) in cells:
        out = [(x + dx, y + dy) not in cells for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        if any(out):
            v = light if (out[1] or out[3]) and not (out[0] or out[2]) else dark
        else:
            v = body
        if rim is not None and rim(x, y):
            v = light
        put(img, x, y, grey(v), 255)


def _figure_cells():
    """A hard-edged standing figure on 32 x 32 (head, shoulders, arms at the sides, legs apart): Sonido's slices."""
    cells = set()
    for y in range(32):
        for x in range(32):
            dx = x - 15.5
            if math.hypot(dx, y - 4.5) < 3.4:                     # head
                cells.add((x, y))
            if 8 <= y <= 9 and abs(dx) < 2.0:                     # neck
                cells.add((x, y))
            if 9 <= y <= 19:                                      # chest, narrowing to the waist
                half = 6.2 - max(0, y - 11) * 0.22
                if abs(dx) < half:
                    cells.add((x, y))
            if 10 <= y <= 21 and 6.2 <= abs(dx) <= 8.2:           # arms
                cells.add((x, y))
            if 20 <= y <= 31:                                     # legs, apart
                if 1.0 <= abs(dx) <= 4.4 + (y - 20) * 0.04:
                    cells.add((x, y))
                if y <= 22 and abs(dx) < 4.6:
                    cells.add((x, y))
    return cells


FIGURE_BANDS = ((0, 7), (8, 14), (15, 22), (23, 31))


def hollowmark(frame):
    """The Hollow path on 32 x 32, tintable greys, hard edges only (no falloff): 0 a claw rake (three parallel
    scores), 1 Bala's four-point star, 2 a shoulder plate of bone, 3 a forearm blade (point up), 4 a half-helm with
    one horn, 5 a rusted chain link, 6 a spine ridge (four spikes, points up), 7-10 the four horizontal slices of a
    standing figure (Sonido: drawn on the full frame, so the four line up into one body at the same size)."""
    s = 32
    img = new(s)
    if frame == 0:
        # three claw scores, top-left to bottom-right, each a thin crescent sliver tapering at both ends
        for k, off in enumerate((-7.0, 0.0, 7.0)):
            reach = 13.0 - abs(off) * 0.75          # the outer scores are shorter, so none is cut by the frame
            for y in range(s):
                for x in range(s):
                    # along = position on the stroke (-1..1), across = distance from its curved centre line
                    u, v = (x - 15.5 + y - 15.5) / 2.0, (x - 15.5 - (y - 15.5)) / 2.0 - off * 0.72
                    along = u / reach
                    if abs(along) > 1:
                        continue
                    centre = 1.6 * (1 - along * along)                # the score bows outward a little
                    half = 1.9 * (1 - along * along) ** 0.7
                    d = v - centre
                    if abs(d) <= half:
                        put(img, x, y, grey(1.0 if d < 0 else 0.7), 255)
    elif frame == 1:
        from PIL import ImageDraw
        d = ImageDraw.Draw(img)
        c = 15.5
        pts = []
        for i in range(8):
            a = -math.pi / 2 + i * math.pi / 4
            r = (15.0 if i % 4 == 0 else 11.0) if i % 2 == 0 else 2.6     # long up/down points, shorter sideways
            pts.append((c + r * math.cos(a), c + r * math.sin(a)))
        d.polygon(pts, fill=grey(0.72) + (255,))
        d.line([(c, c - 14), (c, c + 14)], fill=WHITE + (255,))
        d.line([(c - 10, c), (c + 10, c)], fill=WHITE + (255,))
        d.rectangle([c - 1.5, c - 1.5, c + 1.5, c + 1.5], fill=WHITE + (255,))
    elif frame == 2:
        # a pauldron: three stacked bone lames, the top one a rounded dome with a ridge
        lames = [[(4, 14), (8, 7), (16, 4), (24, 7), (28, 14), (24, 13), (16, 11), (8, 13)],
                 [(4, 17), (8, 13), (16, 11), (24, 13), (28, 17), (24, 19), (16, 17), (8, 19)],
                 [(6, 22), (9, 18), (16, 17), (23, 18), (26, 22), (22, 25), (16, 23), (10, 25)]]
        for i, pts in enumerate(lames):
            cells = _poly_mask(pts)
            _shade_fill(img, cells, light=1.0, body=0.86 - 0.08 * i, dark=0.42)
        for y in range(5, 12):
            put(img, 16, y, grey(1.0), 255)                       # the ridge
    elif frame == 3:
        # a forearm blade: a long fin of bone curving back to a point, on a cuff
        cells = _poly_mask([(12, 31), (12, 22), (13, 14), (15, 7), (19, 1), (18, 9), (18, 18), (20, 24), (20, 31)])
        _shade_fill(img, cells, light=1.0, body=0.82, dark=0.42, rim=lambda x, y: x <= 13 and 8 < y < 24)
        for y in range(25, 31):
            put(img, 13, y, grey(0.5), 255)
            put(img, 19, y, grey(0.5), 255)
        for x in range(12, 21):
            put(img, x, 25, grey(0.42), 255)                     # the cuff's top edge
    elif frame == 4:
        # the half-helm: one side of a skull cap down to the cheek, an eye slit, one horn sweeping up and out
        helm = _poly_mask([(16, 9), (22, 9), (27, 13), (28, 20), (26, 27), (21, 30), (16, 30)])
        horn = _poly_mask([(22, 10), (25, 6), (27, 2), (30, 0), (29, 4), (28, 9), (26, 12)])
        _shade_fill(img, helm | horn, light=1.0, body=0.86, dark=0.42)
        for x in range(18, 25):
            put(img, x, 17, grey(0.12), 255)                      # the eye slit
            put(img, x, 18, grey(0.12), 255)
        for x in range(17, 25, 2):
            put(img, x, 26, grey(0.42), 255)                      # teeth along the jaw edge
            put(img, x, 27, grey(0.42), 255)
    elif frame == 5:
        # a rusted chain link: a thick upright oval, notched with rust (a few dark pixels on the band)
        rnd = random.Random(5105)
        for y in range(s):
            for x in range(s):
                e = ((x - 15.5) / 8.5) ** 2 + ((y - 15.5) / 13.5) ** 2
                i = ((x - 15.5) / 4.5) ** 2 + ((y - 15.5) / 9.5) ** 2
                if e <= 1 and i > 1:
                    v = 0.85 if x < 15 and y < 16 else 0.6
                    if rnd.random() < 0.14:
                        v = 0.32
                    put(img, x, y, grey(v), 255)
    elif frame == 6:
        # the spine ridge: four spikes up a short column, each sloping upward
        cells = set()
        for k in range(4):
            y0 = 29 - k * 7
            cells |= _poly_mask([(13, y0), (24, y0 - 9), (19, y0)])     # a fin raked back, not a tree
        for y in range(4, 31):
            cells.add((15, y))
            cells.add((16, y))
        _shade_fill(img, cells, light=1.0, body=0.84, dark=0.42)
    else:
        lo, hi = FIGURE_BANDS[frame - 7]
        cells = {(x, y) for (x, y) in _figure_cells() if lo <= y <= hi}
        _shade_fill(img, cells, light=1.0, body=0.86, dark=0.5)
        for (x, y) in cells:
            if y in (lo, hi) and (x, y) in cells:
                put(img, x, y, grey(1.0), 255)                   # the cut faces catch the light
    return img


def _line_cells(x0, y0, x1, y1):
    """Pixel cells along a straight line (one per step of the longer axis): hard one-pixel strokes."""
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    return {(int(round(x0 + (x1 - x0) * i / max(1, n - 1))), int(round(y0 + (y1 - y0) * i / max(1, n - 1))))
            for i in range(n)}


def mobmark(frame):
    """Pass 8, the mob and boss attacks, on 32 x 32, tintable greys, hard edges only (no falloff): 0 a wolf head facing
    right with its jaws open (Starrk's wolves), 1 a clawed hand, fingers up and curled to grab (Runuganga's sand hand),
    2 a clenched fist seen from the side, knuckles right (Gantenbainne), 3 a ring blade with six hooked teeth
    (Cirucci's Golondrina), 4 a feather blade, point up, notched barbs (Ala Cortadora), 5 a double crescent axe head,
    back to back, with its chain ring (Nnoitra's Santa Teresa), 6 a barbed spear tip, point up (tongue, lance), 7 a bat
    wing, root at the left middle, three finger bones and a scalloped edge (Ulquiorra)."""
    s = 32
    img = new(s)
    if frame == 0:
        head = _poly_mask([(3, 22), (4, 14), (7, 2), (10, 8), (13, 3), (15, 9), (21, 10), (29, 11), (31, 13), (24, 15),
                           (15, 18), (27, 22), (26, 25), (19, 25), (10, 27), (4, 30)])
        _shade_fill(img, head, light=1.0, body=0.82, dark=0.4)
        for x, y in ((17, 12), (18, 12), (18, 13)):
            put(img, x, y, grey(0.08), 255)                       # the eye
        for x in (21, 24, 27):
            put(img, x, 15 + (27 - x) // 8, grey(1.0), 255)       # fangs along the upper jaw
            put(img, x - 1, 20 + (x - 21) // 4, grey(1.0), 255)   # and the lower
        for x, y in ((6, 6), (7, 7), (11, 6)):
            put(img, x, y, grey(0.4), 255)                        # inside the ears
    elif frame == 1:
        cells = _poly_mask([(8, 31), (7, 19), (27, 19), (26, 31)])
        fingers = ((9.5, 7, 3), (14.5, 3, 1), (19.5, 3, -1), (24.5, 7, -3))
        for cx, top, lean in fingers:
            cells |= _poly_mask([(cx - 1.6, 21), (cx - 1.6, top + 6), (cx + lean, top), (cx + 1.6, top + 6), (cx + 1.6, 21)])
        cells |= _poly_mask([(8, 27), (3, 21), (1, 13), (3, 12), (6, 18), (10, 23)])        # the thumb
        _shade_fill(img, cells, light=1.0, body=0.8, dark=0.4)
        for cx, top, lean in fingers:
            put(img, int(cx + lean), top, grey(1.0), 255)         # claw tips
            put(img, int(cx), top + 1, grey(1.0), 255)
            for x in range(int(cx - 1), int(cx + 2)):
                put(img, x, 14, grey(0.4), 255)                   # knuckle creases
    elif frame == 2:
        cells = _poly_mask([(6, 9), (24, 7), (29, 11), (29, 24), (25, 28), (8, 28), (5, 23), (5, 12)])
        cells |= _poly_mask([(0, 13), (7, 13), (7, 25), (0, 25)])
        _shade_fill(img, cells, light=1.0, body=0.8, dark=0.4)
        for y in (13, 17, 21):
            for x in range(13, 28):
                put(img, x, y, grey(0.4), 255)                    # the curled fingers
        for i in range(8):
            put(img, 8 + i, 26 - i, grey(0.4), 255)               # the thumb laid across
        for y in range(10, 26):
            put(img, 28, y, grey(1.0), 255)                       # the knuckles catch the light
    elif frame == 3:
        cells = set()
        for y in range(s):
            for x in range(s):
                if 7.5 <= math.hypot(x - 15.5, y - 15.5) <= 11.5:
                    cells.add((x, y))
        for k in range(6):
            a = k * math.pi / 3
            p0 = (15.5 + 11 * math.cos(a), 15.5 + 11 * math.sin(a))
            p1 = (15.5 + 15.5 * math.cos(a + 0.45), 15.5 + 15.5 * math.sin(a + 0.45))
            p2 = (15.5 + 11 * math.cos(a + 0.75), 15.5 + 11 * math.sin(a + 0.75))
            cells |= _poly_mask([p0, p1, p2])
        _shade_fill(img, cells, light=1.0, body=0.84, dark=0.4)
        for y in range(s):
            for x in range(s):
                if abs(math.hypot(x - 15.5, y - 15.5) - 9.5) < 0.5:
                    put(img, x, y, grey(1.0), 255)                # the honed edge round the ring
    elif frame == 4:
        cells = _poly_mask([(16, 0), (20, 7), (21, 17), (19, 25), (16, 31), (13, 25), (11, 17), (12, 7)])
        _shade_fill(img, cells, light=1.0, body=0.82, dark=0.4)
        for y in range(3, 31):
            put(img, 16, y, grey(1.0), 255)                       # the shaft
        for y in range(7, 27, 3):
            for i in range(1, 5):
                if (16 - i, y + i // 2) in cells:
                    put(img, 16 - i, y + i // 2, grey(0.45), 255)  # barbs swept back from the shaft
                if (16 + i, y + i // 2) in cells:
                    put(img, 16 + i, y + i // 2, grey(0.45), 255)
    elif frame == 5:
        cells = set()
        for y in range(2, 30):
            for x in range(s):
                left = math.hypot(x - 3, y - 16) <= 12.5 and math.hypot(x + 3, y - 16) > 12.5
                right = math.hypot(x - 28, y - 16) <= 12.5 and math.hypot(x - 34, y - 16) > 12.5
                if left or right:
                    cells.add((x, y))
        for y in range(14, 19):
            for x in range(12, 20):
                cells.add((x, y))                                 # the grip joining the blades
        _shade_fill(img, cells, light=1.0, body=0.82, dark=0.4)
        for y in range(s):
            for x in range(s):
                if (x, y) in cells and ((x - 1, y) not in cells and x < 16 or (x + 1, y) not in cells and x > 15):
                    put(img, x, y, grey(1.0), 255)                # the outer cutting edges lit
        for y in range(s):
            for x in range(s):
                if abs(math.hypot(x - 15.5, y - 24.5) - 2.6) < 0.6 and y > 19:
                    put(img, x, y, grey(0.7), 255)                # the chain ring under the grip
    elif frame == 6:
        cells = _poly_mask([(16, 0), (20, 8), (18, 9), (22, 16), (18, 14), (18, 32), (14, 32), (14, 14), (10, 16),
                            (14, 9), (12, 8)])
        _shade_fill(img, cells, light=1.0, body=0.82, dark=0.4)
        for y in range(2, 13):
            put(img, 16, y, grey(1.0), 255)                       # the ridge of the point
    elif frame == 7:
        cells = _poly_mask([(1, 13), (10, 8), (20, 4), (31, 2), (26, 10), (30, 14), (24, 17), (26, 25), (18, 22),
                            (12, 27), (9, 20), (1, 19)])
        _shade_fill(img, cells, light=0.75, body=0.5, dark=0.25)
        for x1, y1 in ((30, 3), (29, 14), (25, 24), (12, 26)):
            for (x, y) in _line_cells(2, 16, x1, y1):
                if (x, y) in cells:
                    put(img, x, y, grey(1.0), 255)                # the finger bones
    return img


def _disc_cells(cx, cy, r, s=32, sx=1.0, sy=1.0):
    """Pixel centres within an ellipse (radius r, stretched by sx, sy) round (cx, cy)."""
    out = set()
    for y in range(s):
        for x in range(s):
            if ((x + 0.5 - cx) / sx) ** 2 + ((y + 0.5 - cy) / sy) ** 2 <= r * r:
                out.add((x, y))
    return out


def _gloss(img, cells, hi=(10, 9), body=0.72, dark=0.38):
    """A wet blob: a dark outline with a thin reflected rim on the side away from the light, a lighter crown toward the
    highlight. Hard steps only."""
    xs = [c[0] for c in cells]
    ys = [c[1] for c in cells]
    cx, cy = (min(xs) + max(xs) + 1) / 2, (min(ys) + max(ys) + 1) / 2
    for (x, y) in cells:
        edge = any((x + dx, y + dy) not in cells for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        d = math.hypot(x + 0.5 - hi[0], y + 0.5 - hi[1])
        if edge:
            v = 0.62 if (x + 0.5 - cx) + (y + 0.5 - cy) > 2.0 else dark
        else:
            v = body + (0.14 if d < 4.5 else 0.0)
        put(img, x, y, grey(v), 255)


def acid(frame):
    """Acid Spit (2026-12-05), on 32 x 32, tintable greys, hard edges only: 0 the gob, a glossy round blob with a pinched
    tail trailing down and a hard white glint (head up: drawn facing its flight); 1 a falling drip, a teardrop point up;
    2 a cluster of three small droplets; 3 the splash, a flat star of thick thrown arms ending in beads; 4 the corrosive
    stain, a ragged flat puddle with a darker eaten rim and pits; 5 a hissing bubble, a hollow ring with a glint; 6 the
    spray off the mouth, a fan of drops flung upward (along its direction)."""
    s = 32
    img = new(s)
    if frame == 0:
        cells = _disc_cells(17.5, 16, 9.5) | _poly_mask([(1, 15), (9, 10), (10, 22), (3, 18)])
        cells |= _disc_cells(4.5, 16.5, 2.2)
        _gloss(img, cells, hi=(20, 12))
        for x, y in ((20, 10), (21, 10), (20, 11), (22, 11)):
            put(img, x, y, grey(1.0), 255)          # the glint
        for x, y in ((14, 21), (17, 22), (24, 18)):
            put(img, x, y, grey(0.5), 255)          # bubbles caught in the gob
        put(img, 25, 13, grey(1.0), 255)
    elif frame == 1:
        cells = _disc_cells(16, 21, 6.5) | _poly_mask([(16, 2), (21, 17), (11, 17)])
        _gloss(img, cells, hi=(18, 18))
        for x, y in ((18, 17), (19, 18), (18, 18)):
            put(img, x, y, grey(1.0), 255)
    elif frame == 2:
        for cx, cy, r in ((11, 12, 5.2), (22, 19, 4.2), (13, 25, 2.8)):
            cells = _disc_cells(cx, cy, r)
            _gloss(img, cells, hi=(cx + 1.5, cy - 1.5))
            put(img, int(cx + 1), int(cy - 2), grey(1.0), 255)
    elif frame == 3:
        cells = _disc_cells(16, 16, 5.5)
        rnd = random.Random(1203)
        tips = []
        for k in range(7):
            a = k * math.tau / 7 + rnd.uniform(-0.25, 0.25)
            ln = rnd.uniform(10.5, 14.5)
            w = rnd.uniform(2.0, 3.0)
            ex, ey = 16 + ln * math.cos(a), 16 + ln * math.sin(a)
            nx, ny = -math.sin(a) * w, math.cos(a) * w
            cells |= _poly_mask([(16 + nx, 16 + ny), (ex + nx * 0.5, ey + ny * 0.5), (ex - nx * 0.5, ey - ny * 0.5),
                                 (16 - nx, 16 - ny)])
            tips.append((16 + (ln + 0.3) * math.cos(a), 16 + (ln + 0.3) * math.sin(a)))
        for tx, ty in tips:
            cells |= _disc_cells(tx, ty, 1.8)
        _gloss(img, cells, hi=(14, 13))
        for x, y in ((14, 13), (15, 13), (14, 14)):
            put(img, x, y, grey(1.0), 255)
    elif frame == 4:
        rnd = random.Random(4242)
        cells = set()
        for cx, cy, r in ((16, 17, 9.5), (9, 13, 5.5), (23, 12, 5.0), (22, 23, 5.5), (8, 22, 4.0)):
            cells |= _disc_cells(cx, cy, r, sy=0.8)
        for (x, y) in list(cells):
            edge = any((x + dx, y + dy) not in cells for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if edge and rnd.random() < 0.3:
                cells.discard((x, y))               # the rim is eaten ragged
        for (x, y) in cells:
            edge = any((x + dx, y + dy) not in cells for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            near = sum((x + dx, y + dy) not in cells for dx in (-2, 0, 2) for dy in (-2, 0, 2))
            v = 0.3 if edge else 0.5 if near else 0.68
            put(img, x, y, grey(v), 255)
        for _ in range(9):
            x, y = rnd.randint(6, 25), rnd.randint(8, 24)
            if (x, y) in cells:
                put(img, x, y, grey(0.28), 255)     # pits eaten into it
                if (x + 1, y) in cells:
                    put(img, x + 1, y, grey(0.9), 255)
    elif frame == 5:
        for y in range(s):
            for x in range(s):
                d = math.hypot(x + 0.5 - 16, y + 0.5 - 16)
                if 8.5 <= d <= 11:
                    put(img, x, y, grey(0.85 if d < 9.6 else 0.55), 255)
        for x, y in ((11, 9), (12, 8), (10, 10), (13, 8)):
            put(img, x, y, grey(1.0), 255)
    else:
        rnd = random.Random(77)
        for k in range(11):
            a = rnd.uniform(-0.55, 0.55)
            ln = rnd.uniform(5, 27)
            cx, cy = 3 + ln * math.cos(a), 16 + ln * math.sin(a)
            r = 2.8 - ln * 0.07 + rnd.uniform(-0.3, 0.3)
            cells = _disc_cells(cx, cy, max(0.9, r), sx=1.5)
            _gloss(img, cells, hi=(cx + 0.5, cy - 1))
            if r > 1.6:
                put(img, int(cx), int(cy - r * 0.5), grey(1.0), 255)
    if frame in (0, 6):
        img = img.transpose(Image.ROTATE_90)        # drawn pointing right; the sprite's up is its flight
    return img


# ------------------------------------------------------------------------------------------------ output

# name -> list of frames. The order of this dict is the order of VfxParticles.
PARTICLES = {
    "wisp": [noisy_alpha(wisp(i), 400 + i, depth=0.35) for i in range(4)],
    "mote": [mote(i) for i in range(3)],
    "crescent": [crescent2(i) for i in range(6)],
    "ring": [ring2(i) for i in range(4)],
    "shard": [shard(i) for i in range(4)],
    "ember": [ember(i) for i in range(3)],
    "spark": [spark(i) for i in range(2)],
    "dust": [dust2(i) for i in range(4)],
    "streak": [streak(i) for i in range(2)],
    "butterfly": [butterfly(i) for i in range(2)],
    "rift": [rift(i) for i in range(3)],
    "glow": [glow(), glow_core()],
    "shoji": [shoji()],
    "sword": [sword()],
    "silhouette": [silhouette()],
    "petal": [petal4(i, False) for i in range(8)],
    "flake": [flake(i) for i in range(4)],
    "flame": [flame(i) for i in range(6)],
    "bolt": [bolt(i) for i in range(3)],
    "burst": [burst(i) for i in range(5)],
    "wing": [wing(i) for i in range(4)],
    "crest": [crest()],
    "paper": [paper(i) for i in range(5)],
    "vein": [vein(i) for i in range(2)],
    "stitch": [stitch(i) for i in range(2)],
    "icewing": [icewing(i) for i in range(4)],
    "petal2": [petal4(i, True) for i in range(8)],
    "blade": [blade(i) for i in range(6)],
    "segment": [segment(i) for i in range(6)],
    "hitmark": [hitmark(i) for i in range(8)],
    "hollowmark": [hollowmark(i) for i in range(11)],
    "mobmark": [mobmark(i) for i in range(8)],
    "acid": [acid(i) for i in range(7)],
}


# ------------------------------------------------------------------------------------------------ mesh sheet

# Rows of the 256 x 256 mesh sheet (textures/particle/mesh/vfx_sheet.png). Each band is 32 px tall and tiles along U;
# rows 2..29 of a band are used (the 2 px margins stop linear filtering bleeding between bands).
# Must match VfxMesh.BAND_*.
MESH_BANDS = ("soft", "noise", "edge", "flame", "electric", "decals", "decals", "arc")
DECALS = ("scorch", "frost", "crack", "sigil")   # 64 x 64 each, y 160..223


def write_mesh_sheet():
    W = 256
    img = Image.new("RGBA", (W, 256), (0, 0, 0, 0))
    px = img.load()

    def cross(v):          # v in -1..1 across the band
        return clamp(1 - abs(v)) ** 1.4

    n1 = fbm(W, 32, 2001, cells=(32, 16, 8), weights=(0.5, 0.3, 0.2))
    n3 = fbm(W, 32, 2003, cells=(16, 8, 4), weights=(0.5, 0.3, 0.2))
    n7 = fbm(W, 32, 2007, cells=(64, 32, 16), weights=(0.5, 0.3, 0.2))
    rnd = random.Random(2004)
    zig = [rnd.uniform(-0.6, 0.6) for _ in range(17)]
    zig[16] = zig[0]
    for band in (0, 1, 2, 3, 4, 7):
        for row in range(2, 30):
            y = band * 32 + row
            v = (row - 15.5) / 13.5                      # -1 (top) .. 1 (bottom)
            vt = (row - 2) / 27.0                        # 0 (top) .. 1 (bottom)
            for x in range(W):
                if band == 0:
                    a = cross(v)
                    c = 0.85 + 0.15 * a
                elif band == 1:
                    n = n1[row][x]
                    a = cross(v) * clamp(0.15 + 1.2 * n)
                    c = 0.8 + 0.2 * clamp(n * 1.4)
                elif band == 2:                           # ring cross-section: hot leading edge at the top
                    edge = clamp(1 - vt / 0.12)
                    tail = clamp(1 - vt) ** 1.8 * (0.35 + 0.65 * n1[row][x])
                    a = max(edge, tail * 0.8)
                    c = 0.7 + 0.3 * edge
                elif band == 3:                           # flame tongues rising from the bottom of the band
                    h = 0.35 + 0.65 * n3[0][x] * (0.7 + 0.3 * n3[row][x])
                    hgt = 1 - vt
                    a = smooth((h - hgt) * 4) * (0.6 + 0.4 * n3[row][(x * 3) % W])
                    c = 0.7 + 0.3 * clamp((h - hgt) * 2)
                elif band == 4:                           # a zigzag bolt along U
                    seg = x / 16.0
                    i0 = int(seg)
                    f = seg - i0
                    cy = zig[i0] + (zig[i0 + 1] - zig[i0]) * f
                    d = abs(v - cy)
                    a = 1.0 if d < 0.09 else 0.5 * clamp(1 - (d - 0.09) / 0.35)
                    c = 1.0 if d < 0.09 else 0.8
                else:                                     # band 7: slash arc, hot outer edge, smeared trailing streaks
                    edge = clamp(1 - vt / 0.14)
                    streaks = clamp(n7[row][x] * 1.5 - 0.15) * clamp(1 - vt) ** 0.8
                    a = max(edge, streaks)
                    c = 0.72 + 0.28 * edge
                if a > 0.003:
                    g = int(255 * clamp(c))
                    px[x, y] = (g, g, g, int(255 * clamp(a)))
    # decals, 64 x 64 each at y 160
    nd = fbm(64, 64, 2100, cells=(16, 8, 4), weights=(0.5, 0.3, 0.2))
    for k, name in enumerate(DECALS):
        rnd = random.Random(2200 + k)
        cracks = [(rnd.uniform(0, math.tau), rnd.uniform(0.6, 1.0)) for _ in range(9)]
        for y in range(2, 62):
            for x in range(2, 62):
                dx, dy = (x - 31.5) / 29.5, (y - 31.5) / 29.5
                r = math.hypot(dx, dy)
                ang = math.atan2(dy, dx)
                n = nd[y][x]
                a, c = 0.0, 0.5
                if name == "scorch":
                    edge = 0.7 + 0.35 * (n - 0.5)
                    a = clamp((edge - r) / 0.25) * (0.55 + 0.45 * n)
                    c = 0.25 + 0.35 * clamp(r / edge)
                elif name == "frost":
                    spikes = max(0.0, math.cos(ang * 6 + n * 2)) ** 8
                    reach = 0.45 + 0.5 * spikes + 0.15 * n
                    a = clamp((reach - r) / 0.18) * (0.5 + 0.5 * n)
                    c = 0.85 + 0.15 * spikes
                elif name == "crack":
                    for (ca, cl) in cracks:
                        da = abs((ang - ca + math.pi) % math.tau - math.pi)
                        wob = 0.05 * math.sin(r * 23 + ca * 5)
                        if r < cl and abs(da - wob) * r < 0.025 + 0.02 * (1 - r):
                            a = 1.0
                    if r < 0.18:
                        a = max(a, 0.8 * (1 - r / 0.18))
                    c = 0.3
                else:   # sigil: outer ring, inner ring, a six-point star of lines
                    if abs(r - 0.92) < 0.035 or abs(r - 0.78) < 0.02:
                        a = 1.0
                    for i in range(6):
                        p1 = (math.cos(i * math.tau / 6) * 0.78, math.sin(i * math.tau / 6) * 0.78)
                        p2 = (math.cos((i + 2) * math.tau / 6) * 0.78, math.sin((i + 2) * math.tau / 6) * 0.78)
                        vx, vy = p2[0] - p1[0], p2[1] - p1[1]
                        t = clamp(((dx - p1[0]) * vx + (dy - p1[1]) * vy) / (vx * vx + vy * vy))
                        if math.hypot(dx - p1[0] - vx * t, dy - p1[1] - vy * t) < 0.018:
                            a = 0.9
                    if r < 0.78 and a == 0:
                        a = 0.18 * (1 - r)
                    c = 1.0
                if a > 0.003:
                    g = int(255 * clamp(c))
                    px[k * 64 + x, 160 + y] = (g, g, g, int(255 * clamp(a)))
    os.makedirs(MESH_DIR, exist_ok=True)
    img.save(os.path.join(MESH_DIR, "vfx_sheet.png"))
    big = Image.new("RGBA", (512, 512), (22, 24, 32, 255))
    big.alpha_composite(img.resize((512, 512), Image.NEAREST))
    big.save(os.path.join(PREVIEW_DIR, "mesh_sheet.png"))

# ------------------------------------------------------------------------------------------------ pressure aura shell

# The spiritual-pressure aura (client/vfx/VfxPressure): one enveloping shell round a being, drawn as camera-facing quads
# with this flipbook. textures/particle/mesh/aura_shell.png, 256 x 192: three rows of 8 frames, 32 x 64 each, feet at
# the bottom edge. Row 0 a thin outline closing just over the head (Faint, Present); row 1 the full shell, a teardrop
# hugging the body with three flame tongues licking up off it (Heavy and up); row 2 that shell's one-pixel edge alone
# (drawn again near-white, the hot rim). Grey tintable, hard alpha steps only; every bump travels up one cycle per loop,
# so frame 7 runs back into frame 0. Must match VfxPressure.SHEET_*.
AURA_FW, AURA_FH, AURA_FR = 32, 64, 8


def halfwidth(s, x, t, thin):
    """Half-width (half-frame units) of the aura at height s (0 bottom .. 1 top) on the side of x, frame time t."""
    tau = 2 * math.pi
    side = 1 if x >= 0 else -1
    body_top = 0.78 if thin else 0.62      # where the teardrop closes; tongues rise above it
    W = 0.84 if thin else 0.80
    u = s / body_top
    w = 0.0
    if u < 1.0:
        w = W * math.sin(math.pi * max(0.0, u) ** 0.62) ** 0.75
        if u > 0.6:   # the closing top gets the same pointed taper as a flame
            w *= 1 - 0.35 * (u - 0.6) / 0.4
    bump = 0.07 * math.sin(tau * (2.5 * s - t) + (0.0 if side > 0 else 2.1)) \
         + 0.04 * math.sin(tau * (5.0 * s - 2 * t) + (1.3 if side > 0 else 0.4))
    w *= 1 + bump * (0.5 + s)
    return w


def tongues(s, x, t, thin):
    """Depth (half-frame units, >0 inside) of the flame tongues rising off the top, or a negative number."""
    tau = 2 * math.pi
    base = 0.40 if not thin else 0.62
    best = -1.0
    specs = ((-0.36, 0.80, 0.0), (0.0, 0.99, 0.37), (0.38, 0.86, 0.71)) if not thin else \
            ((-0.24, 0.90, 0.0), (0.0, 0.98, 0.5), (0.26, 0.88, 0.25))
    for cx, top, ph in specs:
        h = top - 0.07 * (0.5 + 0.5 * math.sin(tau * (t + ph)))        # each tongue flickers on its own beat
        if s < base or s > h:
            continue
        v = (s - base) / (h - base)
        sway = 0.07 * math.sin(tau * (t + ph) + v * 3.0) * v
        tw = (0.30 if not thin else 0.20) * (1 - v) ** 0.8
        best = max(best, tw - abs(x - cx - sway))
    return best


def shell_frame(f, kind):
    """kind: 'thin' outline, 'shell' body, 'core' bright rim only."""
    img = Image.new("RGBA", (AURA_FW, AURA_FH), (0, 0, 0, 0))
    t = f / AURA_FR
    tau = 2 * math.pi
    thin = kind == "thin"
    for py in range(AURA_FH):
        s = (AURA_FH - 1 - py + 0.5) / AURA_FH
        for px in range(AURA_FW):
            x = (px + 0.5 - AURA_FW / 2) / (AURA_FW / 2)
            d = max(halfwidth(s, x, t, thin) - abs(x), tongues(s, x, t, thin))
            px_d = d * AURA_FW / 2
            if kind == "core":
                if 0 <= px_d < 1.0 and s > 0.02:
                    put(img, px, py, (255, 255, 255), 255)
                continue
            a = v = 0
            if px_d >= 0:
                if px_d < 1.0:
                    a, v = (255, 1.0) if not thin else (235, 1.0)
                elif px_d < 2.0:
                    a, v = (170, 0.9) if not thin else (110, 0.85)
                elif px_d < 4.0:
                    a, v = (95, 0.8) if not thin else (35, 0.8)
                elif not thin:
                    a, v = 45, 0.75
                    st = math.sin(tau * (3 * s - t) + px * 1.7) * math.sin(px * 2.3 + 1.0)
                    if st > 0.6:
                        a, v = 115, 0.9
            elif px_d > -1.0 and not thin:
                a, v = 50, 0.7
            if a:
                put(img, px, py, grey(v), a)
    return img


def write_aura_sheet():
    img = Image.new("RGBA", (AURA_FW * AURA_FR, AURA_FH * 3), (0, 0, 0, 0))
    for r, kind in enumerate(("thin", "shell", "core")):
        for f in range(AURA_FR):
            img.paste(shell_frame(f, kind), (f * AURA_FW, r * AURA_FH))
    os.makedirs(MESH_DIR, exist_ok=True)
    img.save(os.path.join(MESH_DIR, "aura_shell.png"))
    big = Image.new("RGBA", (img.width * 4, img.height * 4), (22, 24, 32, 255))
    big.alpha_composite(img.resize((img.width * 4, img.height * 4), Image.NEAREST))
    big.save(os.path.join(PREVIEW_DIR, "aura_shell.png"))


def preview(name, frames):
    scale = 8
    cell = max(f.width for f in frames) * scale
    pad = 4
    sheet = Image.new("RGBA", ((cell + pad) * len(frames) + pad, (cell + pad) * 2 + pad), (60, 60, 60, 255))
    for row, bg in enumerate(((22, 24, 32, 255), (170, 178, 186, 255))):
        for i, f in enumerate(frames):
            up = f.resize((f.width * scale, f.height * scale), Image.NEAREST)
            back = Image.new("RGBA", up.size, bg)
            back.alpha_composite(up)
            sheet.paste(back, (pad + i * (cell + pad), pad + row * (cell + pad)))
    return sheet


def main():
    os.makedirs(TEX_DIR, exist_ok=True)
    os.makedirs(JSON_DIR, exist_ok=True)
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    sheets = []
    for name, frames in PARTICLES.items():
        textures = []
        for i, img in enumerate(frames):
            fname = f"{name}_{i}"
            img.save(os.path.join(TEX_DIR, fname + ".png"))
            textures.append(f"bleachmod:{fname}")
        with open(os.path.join(JSON_DIR, name + ".json"), "w", encoding="utf-8") as fh:
            json.dump({"textures": textures}, fh, indent=2)
            fh.write("\n")
        sheet = preview(name, frames)
        sheet.save(os.path.join(PREVIEW_DIR, name + ".png"))
        sheets.append(sheet)
    width = max(s.width for s in sheets)
    height = sum(s.height for s in sheets)
    all_img = Image.new("RGBA", (width, height), (40, 40, 40, 255))
    y = 0
    for s in sheets:
        all_img.paste(s, (0, y))
        y += s.height
    all_img.save(os.path.join(PREVIEW_DIR, "all.png"))
    write_mesh_sheet()
    write_aura_sheet()
    print(f"{len(PARTICLES)} particle types, {sum(len(f) for f in PARTICLES.values())} sprites")


if __name__ == "__main__":
    main()
