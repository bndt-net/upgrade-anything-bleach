"""The Reiatsu card art for Upgrade Arsenal's Awaken screen: the emblem and the card's painted backdrop.

Writes into assets/bleachmod/textures/gui/awaken/:
  reiatsu.png           the emblem, 8 frames of 48x48 stacked top to bottom (Upgrade Arsenal plays a texture taller
                        than wide as a loop): a Zanpakuto driven point-down into split ground, its spiritual pressure
                        erupting from it as a blue-white flare, tongues tearing upward and fragments lifting
  reiatsu_card.png      the backdrop's far layer, 256x216: Karakura-style rooftops and a power line under the moon
  reiatsu_card_mid.png  its mid layer (transparent): a far-off pillar of spiritual pressure and drifting reishi
Upgrade Arsenal finds the emblem through AwakenPaths.look (compat/arsenal/PathBridge.EMBLEM) or by convention
("<icon's namespace>:textures/gui/awaken/<path id>.png") and the two layers next to it ("<emblem>_card.png",
"<emblem>_card_mid.png"); both layers are optional. Same drawing rules as Upgrade Arsenal's own emblems
(UpgradeArsenal/tools/gen_awaken_emblems.py): the shared block below is kept identical in both scripts, so this mod's
files and Upgrade Arsenal's stand-ins (tools/out/reiatsu*.png) stay byte-identical.

Every pixel comes from the code below: no file or network input. Run: python tools/textures/awaken_emblem.py
"""
import math
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "src", "main", "resources", "assets", "bleachmod", "textures", "gui", "awaken")

# ==== SHARED BEGIN: kept identical in UpgradeArsenal/tools/gen_awaken_emblems.py and
# ==== ModSource/tools/textures/awaken_emblem.py, so both write byte-identical reiatsu files.

N = 48            # one emblem frame: N x N texels, drawn at one texel per GUI unit
BW, BH = 256, 216  # a backdrop layer: one texel per GUI unit, wider and taller than the largest card plus its bleed
CLEAR = (0, 0, 0, 0)
META = '{"texture": {"blur": false, "clamp": true}}'
BAYER = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))


def hx(h, a=255):
    return ((h >> 16) & 255, (h >> 8) & 255, h & 255, a)


def dither(x, y):
    return (BAYER[y & 3][x & 3] + 0.5) / 16


def ramp(cols, t, x, y):
    """A tone of a short palette for t in 0..1, ordered-dithered between neighbours (painted pixel gradients)."""
    t = max(0.0, min(1.0, t))
    v = t * (len(cols) - 1)
    i = int(v)
    if v - i > dither(x, y):
        i += 1
    return cols[min(i, len(cols) - 1)]


def gauss(v, s):
    return math.exp(-(v / s) ** 2)


def hash01(x, y, seed=0):
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def vnoise(x, y, s, seed=0):
    """Smooth value noise 0..1 at feature size s."""
    fx, fy = x / s, y / s
    ix, iy = math.floor(fx), math.floor(fy)
    tx, ty = fx - ix, fy - iy
    tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
    a, b = hash01(ix, iy, seed), hash01(ix + 1, iy, seed)
    c, d = hash01(ix, iy + 1, seed), hash01(ix + 1, iy + 1, seed)
    return (a + (b - a) * tx) * (1 - ty) + (c + (d - c) * tx) * ty


class Grid:
    def __init__(self, w=N, h=N):
        self.w, self.h = w, h
        self.px = [[CLEAR] * w for _ in range(h)]

    def get(self, x, y):
        return self.px[y][x] if 0 <= x < self.w and 0 <= y < self.h else CLEAR

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c if len(c) == 4 else c + (255,)

    def filled(self, x, y):
        return self.get(x, y)[3] > 0

    def outline(self, col, cells=None):
        """A one-texel dark line around every filled shape (or around the given cells only)."""
        src = cells if cells is not None else {(x, y) for y in range(self.h) for x in range(self.w) if self.filled(x, y)}
        add = {(x + dx, y + dy) for x, y in src for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))} - src
        for x, y in add:
            if cells is not None or not self.filled(x, y):
                self.set(x, y, col)

    def image(self):
        img = Image.new("RGBA", (self.w, self.h))
        img.putdata([c for row in self.px for c in row])
        return img


def mask(fn, w=N, h=N):
    return {(x, y) for y in range(h) for x in range(w) if fn(x + 0.5, y + 0.5)}


def edge_dist(m, x, y, limit=4):
    """Texels to the nearest texel outside the mask (square rings), capped."""
    for r in range(1, limit + 1):
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                if max(abs(dx), abs(dy)) == r and (x + dx, y + dy) not in m:
                    return r
    return limit + 1


def strip(frames):
    """Animation frames stacked top to bottom: the screen plays a texture taller than wide as square frames."""
    img = Image.new("RGBA", (N, N * len(frames)))
    for i, g in enumerate(frames):
        img.paste(g.image(), (0, i * N))
    return img


def vignette(g, strength=0.55):
    """Darkens a backdrop toward its top corners and its bottom, where the card's text sits."""
    for y in range(g.h):
        for x in range(g.w):
            r, gg, b, a = g.px[y][x]
            if a == 0:
                continue
            ex = abs(x - g.w / 2) / (g.w / 2)
            f = 1 - strength * (0.55 * ex ** 3 * (1 - y / g.h) + 0.6 * max(0.0, (y - g.h * 0.55) / (g.h * 0.45)) ** 1.5)
            g.px[y][x] = (int(r * f), int(gg * f), int(b * f), a)


# ---------------------------------------------------------------- Reiatsu (the Bleach mod's path)

REI_FRAMES = 8
REI_DARK, REI_DEEP, REI_MID, REI_PALE, REI_WHITE = 0x0E2A40, 0x2A6A9A, 0x5FB8E8, 0xBFE8FF, 0xFFFFFF


def reiatsu_frame(f):
    """A Zanpakuto driven point-down into cracked ground, its spiritual pressure erupting from it: a blue-white flare
    with tongues tearing upward, bright bands rushing up it and fragments of the ground lifting."""
    g = Grid()
    ph = f / REI_FRAMES
    cx = 24.0
    col = set()
    for y in range(N):  # the flare: widest at its foot, its edges torn into upward tongues that travel up
        for x in range(N):
            px, py = x + 0.5, y + 0.5
            if py > 43:
                continue
            right = px >= cx
            tooth = ((py / 7.0 + ph + (0.5 if right else 0.0)) % 1.0)
            w = 5.5 + 8.5 * gauss(py - 43, 8.0) + 2.6 * tooth
            tip = 3.0 + abs(px - cx) * 0.35 + 4.0 * (0.5 + 0.5 * math.sin((px - cx) * 0.75 + ph * math.tau))
            if py < tip:
                continue
            d = abs(px - cx) / w
            if d > 1:
                continue
            band = 0.5 + 0.5 * math.sin(math.tau * (py / 11 + ph))
            d -= 0.14 * band * (1 - d)
            col.add((x, y))
            g.set(x, y, hx(REI_WHITE if d < 0.13 else REI_PALE if d < 0.42 else REI_MID if d < 0.76 else REI_DEEP))
    g.outline(hx(REI_DARK), col)
    for i in range(7):  # spirit particles streaming up beside the flare
        t = (ph + i / 7) % 1.0
        sx = int(cx + (-1 if i % 2 else 1) * (14 + (i * 5) % 6) + math.sin(t * math.tau + i) * 1.2)
        sy = int(42 - t * 40)
        if 0 < sy < 44 and not g.filled(sx, sy):
            g.set(sx, sy, hx(REI_PALE if t < 0.6 else REI_MID))

    # the sword, leaning a little: a dark line all round so it reads in front of the light
    def at(y):  # blade centre at row y (one texel of lean every seven rows)
        return 24 + (y - 41) // -7
    sword = {}
    for y in range(17, 42):
        c = at(y)
        sword[(c - 1, y)] = 0xF4F8FF
        sword[(c, y)] = 0xB8C2D2
        sword[(c + 1, y)] = 0x6A7486
    c = at(16)
    for x in range(c - 4, c + 5):  # tsuba: a dark iron guard, its rim catching the light
        for y in (14, 15, 16):
            if y != 15 and x in (c - 4, c + 4):
                continue
            sword[(x, y)] = 0xD8B060 if y == 14 else 0x3A3426 if y == 16 else 0x6A5A38
    for y in range(3, 14):  # grip: dark wrap with pale diamonds
        c = at(y)
        for dx in (-1, 0, 1):
            diamond = (y - 3) % 3 == 1 and dx == 0
            sword[(c + dx, y)] = 0xE8ECF4 if diamond else 0x2A3460 if dx < 0 else 0x141A34
    c = at(2)
    for dx in (-1, 0, 1):  # pommel
        sword[(c + dx, 2)] = 0xD8B060 if dx < 1 else 0x8A6428
    g.outline(hx(0x060A14), set(sword))
    for (x, y), cc in sword.items():
        g.set(x, y, hx(cc))

    # the ground: split open round the blade, the two halves heaved up at the break, the cracks lit from below
    def ground_fn(x, y):
        if abs(x - 24) < 1.2 and y < 43:
            return False
        top = 41 - 2.5 * gauss(x - 24, 5) + 0.8 * math.sin(x * 1.3)
        return top <= y <= 46 and abs(x - 24) <= 22 - (y - 41) * 1.6
    ground = mask(ground_fn)
    for (x, y) in ground:
        lift = not g.filled(x, y - 1) or (x, y - 1) not in ground
        g.set(x, y, hx(0x4A5670 if lift and x < 24 else 0x3A4458 if lift else 0x262E40 if y < 44 else 0x161C2A))
    glow = REI_PALE if f % 4 in (1, 2) else REI_MID
    for ang, ln in ((-2.75, 10), (-0.35, 11), (3.0, 7), (0.2, 7)):  # cracks, from the blade outward
        for s_ in range(2, ln):
            x = int(24 + math.cos(ang) * s_ * 1.6)
            y = int(43 + abs(math.sin(ang)) * s_ * 0.4 + (s_ % 3 == 0))
            if (x, y) in ground:
                g.set(x, y, hx(glow if s_ < ln - 3 else REI_MID))
    g.outline(hx(0x060A14), ground)
    for x in range(22, 27):  # where the blade went in
        if not g.filled(x, 42) or (x, 42) in ground:
            g.set(x, 42, hx(REI_WHITE if x in (23, 24, 25) else REI_PALE))
    for i, (ox, size) in enumerate(((-16, 2), (14, 2), (-10, 1), (18, 1), (8, 1))):  # chunks torn up and lifting
        t = (ph + i * 0.37) % 1.0
        fx = int(24 + ox + (1 if ox > 0 else -1) * t * 3)
        fy = int(40 - t * 24)
        sz = size if t < 0.75 else 1
        cells = {(fx + dx, fy + dy) for dx in range(sz + 1) for dy in range(sz)}
        g.outline(hx(0x060A14), cells)
        for (x, y) in cells:
            g.set(x, y, hx(0x5A6680 if y == fy else 0x2E3648))
    return g


def reiatsu_frames():
    return [reiatsu_frame(f) for f in range(REI_FRAMES)]


def reiatsu_backdrop():
    """Far layer: Karakura-style rooftops and a power line under a moon, at night."""
    g = Grid(BW, BH)
    for y in range(BH):
        for x in range(BW):
            g.set(x, y, hx(ramp((0x05070F, 0x080C1A, 0x0C1426, 0x121D34), y / 125, x, y)))
    for i in range(70):  # stars
        sx, sy = int(hash01(i, 1, 7) * BW), int(hash01(i, 2, 7) * 110)
        g.set(sx, sy, hx(0x3A4A6A if hash01(i, 3, 7) < 0.7 else 0x8A9ABA))
    mx, my = 196, 38  # the moon, off to one side
    for y in range(my - 16, my + 17):
        for x in range(mx - 16, mx + 17):
            d = math.hypot(x + 0.5 - mx, y + 0.5 - my)
            if d < 11.5:
                spot = vnoise(x, y, 4, 11) > 0.62
                g.set(x, y, hx(0x9AA8C0 if spot else 0xC8D2E2 if d < 10.5 else 0x8090A8))
            elif d < 16:
                g.set(x, y, hx(ramp((0x0E1830, 0x16223E), (16 - d) / 4.5, x, y)))
    roofs = []  # houses: (left, right, eave y, ridge rise)
    x = -6
    i = 0
    while x < BW + 6:
        wdt = 22 + int(hash01(i, 5, 3) * 24)
        eave = 104 + int(hash01(i, 6, 3) * 20) - (10 if i % 4 == 1 else 0)
        roofs.append((x, x + wdt, eave, 6 + int(hash01(i, 7, 3) * 8)))
        x += wdt - 3
        i += 1
    for (l, r, eave, rise) in roofs:
        midx = (l + r) / 2
        for xx in range(l, r):
            top = eave - rise * (1 - abs(xx + 0.5 - midx) / ((r - l) / 2))
            for yy in range(int(top), BH):
                edge = yy <= top + 1
                g.set(xx, yy, hx(0x1A2438 if edge and xx < midx else 0x141C2E if edge else 0x0A0F1C))
        for k in range(int(hash01(l, 8, 3) * 3)):  # a lit window or two
            wx = int(l + 5 + hash01(l, 9 + k, 3) * (r - l - 12))
            wy = eave + 7 + k * 6
            for dx in range(3):
                for dy in range(3):
                    g.set(wx + dx, wy + dy, hx(0x4A4428 if dy else 0x6A5E34))
    for px_ in (40, 214):  # power poles and the sagging wire between them
        for yy in range(58, 130):
            g.set(px_, yy, hx(0x0A0F1C))
            g.set(px_ + 1, yy, hx(0x101828))
        for dx in range(-6, 8):
            g.set(px_ + dx, 62, hx(0x0E1524))
    for xx in range(41, 214):
        t = (xx - 41) / 173
        g.set(xx, int(64 + 22 * 4 * t * (1 - t)), hx(0x182238))
    vignette(g)
    return g


def reiatsu_backdrop_mid():
    """Mid layer: a far-off pillar of spiritual pressure in the sky and drifting reishi motes (transparent)."""
    g = Grid(BW, BH)
    bx = 92
    for y in range(0, 116):
        for x in range(bx - 14, bx + 15):
            w = 4.5 + 6 * gauss(y - 114, 22)
            d = abs(x + 0.5 - bx) / w
            if d <= 1:
                a = 150 if d < 0.3 else 95 if d < 0.65 else 50
                if a < 100 and dither(x, y) > 0.75:
                    continue
                g.set(x, y, hx(0xDDF2FF if d < 0.3 else REI_PALE if d < 0.65 else REI_MID, a))
    for y in range(102, 122):  # the burst where it meets the roofs
        for x in range(bx - 30, bx + 31):
            e = ((x + 0.5 - bx) / 30) ** 2 + ((y + 0.5 - 114) / 7) ** 2
            if 0.55 < e <= 1 and dither(x, y) < 0.6:
                g.set(x, y, hx(REI_MID, 110))
    for i in range(46):  # reishi motes
        sx, sy = int(hash01(i, 1, 21) * BW), int(hash01(i, 2, 21) * 200)
        big = hash01(i, 3, 21) > 0.8
        c = hx(REI_PALE, 170 if big else 120)
        g.set(sx, sy, c)
        if big:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                g.set(sx + dx, sy + dy, hx(REI_MID, 90))
    return g

# ==== SHARED END


def save(img, name):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name + ".png")
    img.save(path)
    with open(path + ".mcmeta", "w", encoding="utf-8") as f:
        f.write(META)
    print("wrote", os.path.normpath(path))


if __name__ == "__main__":
    save(strip(reiatsu_frames()), "reiatsu")
    save(reiatsu_backdrop().image(), "reiatsu_card")
    save(reiatsu_backdrop_mid().image(), "reiatsu_card_mid")
