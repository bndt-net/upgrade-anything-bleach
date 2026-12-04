"""The Reiatsu card's emblem for Upgrade Arsenal's Awaken screen.

Writes into assets/bleachmod/textures/gui/awaken/:
  reiatsu.png        the emblem's resting loop: 16 frames of 48x48 stacked top to bottom (Upgrade Arsenal plays a
                     texture taller than wide as a loop, 8 frames a second). A blade standing point down in a tall
                     flame of spiritual pressure, blue-white at its rim and dark within, a ring of pressure pushed out
                     round its foot
  reiatsu_awake.png  the stronger loop the card cross-fades to while it is hovered or chosen: the flame reaches
                     higher, ring after ring is thrown outward, reishi streams up beside it
Upgrade Arsenal finds the emblem through AwakenPaths.look (compat/arsenal/PathBridge.EMBLEM) or by convention
("<icon's namespace>:textures/gui/awaken/<path id>.png") and the awake loop next to it ("<emblem>_awake.png",
optional). The card itself is Upgrade Arsenal's: its original card frame, given this path's colour. Same drawing
rules as Upgrade Arsenal's own emblems (UpgradeArsenal/tools/gen_awaken_emblems.py): the shared block below is kept
identical in both scripts, so this mod's files and Upgrade Arsenal's stand-ins (tools/out/reiatsu*.png) stay
byte-identical.

Every pixel comes from the code below: no file or network input. Run: python tools/textures/awaken_emblem.py
"""
import math
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "src", "main", "resources", "assets", "bleachmod", "textures", "gui", "awaken")

# ==== SHARED BEGIN: kept identical in UpgradeArsenal/tools/gen_awaken_emblems.py and
# ==== ModSource/tools/textures/awaken_emblem.py, so both write byte-identical reiatsu files.

N = 48        # one emblem frame: N x N texels
FRAMES = 16   # frames in a loop (2 seconds at 8 frames a second)
CLEAR = (0, 0, 0, 0)
INK = 0x010204
META = '{"texture": {"blur": false, "clamp": true}}'


def hx(h, a=255):
    return ((h >> 16) & 255, (h >> 8) & 255, h & 255, a)


def gauss(v, s):
    return math.exp(-(v / s) ** 2)


def wave(ph, n=1, off=0.0):
    """A sine that closes over the loop: n whole turns for ph 0..1."""
    return math.sin(math.tau * (ph * n + off))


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


def rim_fill(g, m, cx, cy, rim, inner, deep, core, speck, hi_at=5.0, lo_at=-4.0):
    """The family look: a bright rim one texel wide (three tones by the light from the upper left), two darker
    texels inside it, a near-black core."""
    for (x, y) in m:
        d = edge_dist(m, x, y)
        lit = (x - cx) * -0.55 + (y - cy) * -0.45
        if d == 1:
            c = rim[0] if lit > hi_at else rim[1] if lit > lo_at else rim[2]
        elif d == 2:
            c = inner[0] if lit > -2 else inner[1]
        elif d == 3:
            c = deep
        else:
            c = core if (x * 3 + y) % 9 else speck
        g.set(x, y, hx(c))


def glyph(g, rows, ox, oy, shadow, stroke, top):
    """A pixel glyph as the glowing mark: a shadow under each stroke, the stroke, its upper edge lit."""
    def on(i, j):
        return 0 <= j < len(rows) and 0 <= i < len(rows[j]) and rows[j][i] == "#"
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch == "#" and not on(i, j + 1):
                g.set(ox + i, oy + j + 1, hx(shadow))
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch == "#":
                g.set(ox + i, oy + j, hx(top if not on(i, j - 1) else stroke))


# ---------------------------------------------------------------- Reiatsu (the Bleach mod's path)

REI_RIM = (0xFFFFFF, 0xBFE8FF, 0x5FB8E8)
REI_IN = (0x2A6A9A, 0x1A4468)
# the flame's tongues: (direction in degrees, -90 = straight up; reach; spread)
REI_TONGUES = ((-90, 17.0, 24), (-132, 7.0, 15), (-48, 8.0, 15), (-106, 10.5, 9), (-72, 9.0, 9))


def reiatsu_flame(ph, awake):
    """The silhouette: a tall flame of spiritual pressure, its tongues swaying and reaching as they rise."""
    cx, cy = 24.0, 31.0
    reach = 1.08 if awake else 1.0
    sway_by, flick_by = (9.0, 0.20) if awake else (6.0, 0.13)

    def body(x, y):
        dx, dy = (x - cx) / 0.86, y - cy
        r = math.hypot(dx, dy)
        if r < 1:
            return True
        a = math.degrees(math.atan2(dy, dx))
        up, down = max(0.0, -dy / r), max(0.0, dy / r)
        ext = 0.0
        for i, (ang, ln, wd) in enumerate(REI_TONGUES):
            sway = sway_by * wave(ph, 1, i * 0.33) * min(1.0, r / 24)
            ln_ = ln * reach * (1 - flick_by + flick_by * wave(ph, 2, i * 0.38))
            ext = max(ext, ln_ * gauss(a - ang - sway, wd) ** (1.0 + r / 26))
        return r <= 10.8 + ext + 1.2 * up + 1.6 * down ** 2
    return mask(body)


def reiatsu_ring(g, cx, cy, rx, flame, tones):
    """A ring of pressure pushed out round the flame's foot: the near half in front, the far half hidden by it."""
    ry = rx * 0.25
    cells = mask(lambda x, y: ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1
                 and ((x - cx) / (rx - 1.7)) ** 2 + ((y - cy) / max(0.5, ry - 1.5)) ** 2 > 1)
    front = {(x, y) for (x, y) in cells if y + 0.5 >= cy or (x, y) not in flame}
    g.outline(hx(INK), front)
    for (x, y) in front:
        near = y + 0.5 >= cy
        g.set(x, y, hx(tones[0] if near and abs(x + 0.5 - cx) < rx * 0.55 else tones[1] if near else tones[2]))


def reiatsu_blade(g, cx, top, length, grip, ph, awake):
    """A katana, point down, as the glowing mark: a wrapped grip, the guard, the blade with a glint running down it."""
    sh, st, hi = 0x1E5C8C, (0xFFFFFF if awake else 0xDDF2FF), 0xFFFFFF
    g.set(cx, top - 1, hx(st))
    g.set(cx + 1, top - 1, hx(sh))
    for y in range(top, top + grip):
        g.set(cx, y, hx(hi if (y - top) % 2 == 0 else 0x5FB8E8))
        g.set(cx + 1, y, hx(0x5FB8E8 if (y - top) % 2 == 0 else sh))
    gy = top + grip
    for x in range(cx - 3, cx + 5):
        g.set(x, gy, hx(hi))
        g.set(x, gy + 1, hx(st if cx - 2 <= x <= cx + 3 else sh))
    for x in range(cx - 2, cx + 4):
        g.set(x, gy + 2, hx(sh))
    end = top + length
    glint = gy + 3 + int(((ph * (2 if awake else 1)) % 1.0) * (end - gy + 4))
    for y in range(gy + 2, end):
        g.set(cx, y, hx(hi))
        g.set(cx + 1, y, hx(st))
        if gy + 2 < y < end - 3:
            g.set(cx + 2, y, hx(0xBFE8FF if awake else sh))
        if glint - 2 <= y <= glint:
            g.set(cx + 1, y, hx(0xFFFFFF))
            g.set(cx + 2, y, hx(0xFFFFFF if y == glint - 1 else 0xBFE8FF))
    g.set(cx, end, hx(hi))
    g.set(cx + 1, end, hx(sh))
    g.set(cx, end + 1, hx(st))


def reiatsu_frame(f, awake=0):
    """Spiritual pressure standing up off a blade: a tall flame, blue-white at its rim and dark within, a katana point
    down in its core, a ring of pressure round its foot. Awake, the flame reaches higher, ring after ring is thrown
    outward and reishi streams up beside it."""
    g = Grid()
    ph = f / FRAMES
    cx, cy = 24.0, 31.0
    m = reiatsu_flame(ph, awake)
    rim_fill(g, m, cx, 28, REI_RIM, REI_IN, 0x0E2A40, 0x03060C, 0x081220, hi_at=5.0 - (3.0 if awake else 0.0) + 1.5 * wave(ph, 2))
    seam = (0x2A6A9A if wave(ph, 2) > 0 else 0x1A4A72) if awake else 0x123A5C
    for (x, y) in m:  # the well: a tall pit ringed by a thin seam, where the blade stands
        e = ((x + 0.5 - cx) / 7.2) ** 2 + ((y + 0.5 - cy + 1.0) / 11.2) ** 2
        if e < 1 and edge_dist(m, x, y) > 2:
            g.set(x, y, hx(0x020408 if e < 0.8 else seam))
    g.outline(hx(INK))
    reiatsu_blade(g, 23, 16, 25, 5, ph, awake)
    if awake:
        for j in range(2):  # rings thrown outward, one after the other, fading as they widen
            q = (ph * 2 + j * 0.5) % 1.0
            if q < 0.9:
                tones = (0xFFFFFF, 0xBFE8FF, 0x5FB8E8) if q < 0.4 else (0xBFE8FF, 0x5FB8E8, 0x2A6A9A) if q < 0.7 else (0x5FB8E8, 0x2A6A9A, 0x1A4468)
                reiatsu_ring(g, cx, 40.0, 11.0 + 12.5 * q, m, tones)
    else:
        reiatsu_ring(g, cx, 40.0, 19.6 + 0.9 * wave(ph), m, (0xFFFFFF, 0xBFE8FF, 0x5FB8E8) if wave(ph) > -0.3 else (0xBFE8FF, 0xBFE8FF, 0x5FB8E8))
    count = 9 if awake else 5
    for i in range(count):  # reishi streaming up beside the flame
        t = (ph + i / count) % 1.0
        side = -1 if i % 2 else 1
        sx = int(cx + side * (10.5 + (i * 5) % 7) + 1.2 * wave(t, 1, i * 0.21))
        sy = int(38 - t * 34)
        for dy in range(2 if awake and i % 3 == 0 else 1):
            if 0 <= sy + dy < 36 and not g.filled(sx, sy + dy):
                g.set(sx, sy + dy, hx(0xFFFFFF if t < 0.25 else 0xBFE8FF if t < 0.6 else 0x5FB8E8))
    return g


def reiatsu_frames(awake=0):
    return [reiatsu_frame(f, awake) for f in range(FRAMES)]

# ==== SHARED END


def save(img, name):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name + ".png")
    img.save(path)
    with open(path + ".mcmeta", "w", encoding="utf-8") as f:
        f.write(META)
    print("wrote", os.path.normpath(path))


if __name__ == "__main__":
    save(strip(reiatsu_frames(0)), "reiatsu")
    save(strip(reiatsu_frames(1)), "reiatsu_awake")
