"""Emblems of the four Reiatsu roles on Upgrade Arsenal's reveal reel.

Writes into assets/bleachmod/textures/gui/roles/ (one 48x48 still each, with a .mcmeta that keeps them unblurred):
  soul_reaper.png  an Asauchi drawn diagonally, black hilt with a white wrap, in a ring of blue spiritual pressure
  fullbringer.png  the memento a Fullbringer draws power from: a cut green stone on a short chain
  quincy.png       a five-pointed star in a ring, pale blue-white like Reishi
  hollow.png       a bone-white Hollow mask with horn stubs, empty eyes, bared teeth and red markings

The reel draws them 48 GUI units tall and the landed roundel about 77 (compat/arsenal/RoleRoll.icon names the files).
Hard-edged pixel art: flat colour bands, a dark one-texel outline, and two solid rings of the role's colour around it
standing in for the glow of Upgrade Arsenal's own gift icons. Every pixel comes from the code below: no file or network
input, no official artwork. Run: python tools/roles/role_emblems.py
"""
import math
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "src", "main", "resources", "assets", "bleachmod", "textures", "gui", "roles")
N = 48
META = '{"texture": {"blur": false, "clamp": true}}\n'


def hx(h, a=255):
    return ((h >> 16) & 255, (h >> 8) & 255, h & 255, a)


class Grid:
    def __init__(self):
        self.px = [[(0, 0, 0, 0)] * N for _ in range(N)]

    def set(self, x, y, c):
        if 0 <= x < N and 0 <= y < N:
            self.px[y][x] = c

    def get(self, x, y):
        return self.px[y][x] if 0 <= x < N and 0 <= y < N else (0, 0, 0, 0)

    def paint(self, cells, colour):
        """colour: an RGBA tuple, or a function (x, y) -> RGBA."""
        for x, y in cells:
            self.set(x, y, colour(x, y) if callable(colour) else colour)

    def solid(self):
        return {(x, y) for y in range(N) for x in range(N) if self.px[y][x][3] == 255}

    def ring_around(self, cells):
        return {(x + dx, y + dy) for x, y in cells for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))} - cells

    def finish(self, ink, glow):
        """Dark outline round everything solid, then two hard rings of the role's colour (the glow)."""
        body = self.solid()
        line = self.ring_around(body)
        self.paint(line, hx(ink))
        inner = self.ring_around(body | line)
        outer = self.ring_around(body | line | inner)
        for x, y in inner:
            if self.get(x, y)[3] == 0:
                self.set(x, y, hx(glow, 150))
        for x, y in outer:
            if self.get(x, y)[3] == 0:
                self.set(x, y, hx(glow, 60))

    def save(self, name):
        img = Image.new("RGBA", (N, N))
        img.putdata([c for row in self.px for c in row])
        os.makedirs(OUT, exist_ok=True)
        path = os.path.join(OUT, name + ".png")
        img.save(path)
        with open(path + ".mcmeta", "w", newline="\n") as f:
            f.write(META)
        return path


def cells(fn):
    return {(x, y) for y in range(N) for x in range(N) if fn(x + 0.5, y + 0.5)}


def polygon(pts):
    def inside(x, y):
        hit = False
        j = len(pts) - 1
        for i in range(len(pts)):
            xi, yi = pts[i]
            xj, yj = pts[j]
            if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                hit = not hit
            j = i
        return hit
    return cells(inside)


# ------------------------------------------------------------------ Soul Reaper: the Asauchi

def soul_reaper():
    g = Grid()
    blue = 0x4FA8FF
    # a crescent of spiritual pressure cut by the swing, behind the blade on its upper-left side
    def crescent(x, y):
        return math.hypot(x - 24, y - 24) < 20 and math.hypot(x - 29.5, y - 29.5) >= 18.5
    def crescent_col(x, y):
        d = math.hypot(x - 29.5, y - 29.5)
        return hx(0xE4F2FF) if d >= 22.5 else hx(0x8CC8FF) if d >= 20.5 else hx(0x3C8CEC)
    g.paint(cells(crescent), crescent_col)

    # sword axes: t along the blade (tip up-right), s across it (positive = the back of the blade)
    dx, dy = 1 / math.sqrt(2), -1 / math.sqrt(2)
    nx, ny = 1 / math.sqrt(2), 1 / math.sqrt(2)
    ox, oy = 24 - 8 * dx, 24 - 8 * dy

    def ts(x, y):
        rx, ry = x - ox, y - oy
        return rx * dx + ry * dy, rx * nx + ry * ny

    def blade(x, y):
        t, s = ts(x, y)
        if not 0 <= t <= 31:
            return False
        half = 2.2 if t < 26 else 2.2 * (31 - t) / 5
        return -half <= s <= half * 0.75 + (0.4 if t < 26 else 0)

    def blade_col(x, y):
        t, s = ts(x, y)
        if s < -1.0:
            return hx(0xFFFFFF)           # the cutting edge catches the light
        if s < 0.2:
            return hx(0xC9E4FF)           # the hamon band
        return hx(0x7FA6CC)               # the back of the blade
    g.paint(cells(blade), blade_col)

    g.paint(cells(lambda x, y: -2.6 <= ts(x, y)[0] < 0 and abs(ts(x, y)[1]) <= 4.6), hx(0x3A3A48))   # tsuba
    g.paint(cells(lambda x, y: -2.0 <= ts(x, y)[0] < -0.6 and abs(ts(x, y)[1]) <= 3.8), hx(0xC9A24A))
    hilt = cells(lambda x, y: -13.5 <= ts(x, y)[0] < -2.6 and abs(ts(x, y)[1]) <= 1.9)
    g.paint(hilt, lambda x, y: hx(0xEDEDF4) if (int(ts(x, y)[0] * 0.7) + (ts(x, y)[1] > 0)) % 2 == 0 else hx(0x14141C))
    g.paint(cells(lambda x, y: -15 <= ts(x, y)[0] < -13.5 and abs(ts(x, y)[1]) <= 2.3), hx(0xC9A24A))  # pommel cap
    g.finish(0x050A18, blue)
    return g.save("soul_reaper")


# ------------------------------------------------------------------ Fullbringer: the memento stone

def fullbringer():
    g = Grid()
    green = 0x6BE36B
    cx, cy = 24, 28
    top, bot, hw = 13, 17, 11.5

    def gem(x, y):
        u, v = (x - cx) / hw, (y - cy) / (top if y < cy else bot)
        return abs(u) + abs(v) <= 1

    def gem_col(x, y):
        u, v = (x - cx) / hw, (y - cy) / (top if y < cy else bot)
        if abs(u) + abs(v) <= 0.42:
            return hx(0xB8FFB0)                       # the table
        if v < 0:
            return hx(0x8CF07E) if u < 0 else hx(0x4FCB4A)
        return hx(0x3AA83C) if u < 0 else hx(0x1F7A2C)
    g.paint(cells(gem), gem_col)
    # facet lines
    g.paint(cells(lambda x, y: gem(x, y) and abs(abs((x - cx) / hw) + abs((y - cy) / (top if y < cy else bot)) - 0.42) < 0.07),
            hx(0xE6FFE0))
    g.paint(cells(lambda x, y: gem(x, y) and abs(x - cx) < 0.6 and y > cy + 3), hx(0x175E22))
    # glint
    for x, y in ((19, 22), (20, 21), (19, 21), (18, 23)):
        g.set(x, y, hx(0xFFFFFF))
    # bail and chain
    g.paint(cells(lambda x, y: abs(x - 24) <= 2.5 and 12 <= y < 15.5), hx(0xC9A24A))
    for i, y0 in enumerate((3, 7, 10)):
        if i % 2 == 0:
            link = cells(lambda x, y, y0=y0: 1.3 <= math.hypot((x - 24) / 1.0, (y - y0 - 1.5) / 1.6) < 2.6)
        else:
            link = cells(lambda x, y, y0=y0: abs(x - 24) < 1 and y0 <= y < y0 + 3)
        g.paint(link, hx(0xD8D8E4))
    g.finish(0x04140A, green)
    # sparkles of the soul in things
    for sx, sy in ((8, 16), (39, 34), (37, 12)):
        for ddx, ddy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            if g.get(sx + ddx, sy + ddy)[3] == 0:
                g.set(sx + ddx, sy + ddy, hx(0xD8FFD0 if (ddx, ddy) == (0, 0) else green))
    return g.save("fullbringer")


# ------------------------------------------------------------------ Quincy: the star in a ring

def quincy():
    g = Grid()
    pale = 0xCFE8FF
    cx, cy = 24, 24.5
    ring = cells(lambda x, y: 18 <= math.hypot(x - cx, y - cy) < 21)
    g.paint(ring, lambda x, y: hx(0xF4FAFF if y < cy - 4 else 0x9CC4EC if y < cy + 6 else 0x6E9AD0))
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        r = 16 if i % 2 == 0 else 6.4
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    star = polygon(pts)

    def star_col(x, y):
        # each arm lit on its left half, shaded on its right half
        a = math.atan2(y + 0.5 - cy, x + 0.5 - cx) + math.pi / 2
        k = (a / (2 * math.pi / 5)) % 1
        return hx(0xFFFFFF) if k > 0.5 else hx(0xA8CDF2)
    g.paint(star, star_col)
    # the pentagon at the heart, darker
    core = polygon([(cx + 4.2 * math.cos(-math.pi / 2 + math.pi / 5 + i * 2 * math.pi / 5),
                     cy + 4.2 * math.sin(-math.pi / 2 + math.pi / 5 + i * 2 * math.pi / 5)) for i in range(5)])
    g.paint(core, hx(0x5F8ED0))
    g.finish(0x050C1E, pale)
    return g.save("quincy")


# ------------------------------------------------------------------ Hollow: the mask

def hollow():
    g = Grid()
    red = 0xFF2A2A
    cx = 24

    def skull(x, y):
        if y < 26:
            return ((x - cx) / 13.5) ** 2 + ((y - 24) / 17) ** 2 <= 1
        w = 13.5 - (y - 26) * 0.55     # the jaw narrows
        return y < 42 and abs(x - cx) <= w
    mask = cells(skull)

    def bone(x, y):
        if x < cx - 6 and y < 22:
            return hx(0xFFFFFF)
        if x > cx + 6 or y > 34:
            return hx(0xB9AE98)
        return hx(0xEDE5D2)
    g.paint(mask, bone)
    # horn stubs
    for sgn in (-1, 1):
        horn = polygon([(cx + sgn * 8, 11), (cx + sgn * 13, 9), (cx + sgn * 17, 2), (cx + sgn * 14, 11.5), (cx + sgn * 10, 14)])
        g.paint(horn, hx(0xD9D0BA if sgn < 0 else 0xB9AE98))
    # red markings: three streaks up from the left eye, one across the right cheek
    for i, x0 in enumerate((15, 18, 21)):
        g.paint(cells(lambda x, y, x0=x0, i=i: abs(x - (x0 + (20 - y) * 0.18)) < 0.9 and 9 + i <= y < 18), hx(0xD81E28))
    g.paint(cells(lambda x, y: 28 <= x < 37 and abs(y - (31 - (x - 28) * 0.35)) < 0.9), hx(0xD81E28))
    # eyes: slanted, empty, with a red ember in each
    for sgn in (-1, 1):
        ex = cx + sgn * 6

        def eye(x, y, ex=ex, sgn=sgn):
            u, v = x - ex, y - 22 - sgn * 0 + (x - ex) * sgn * 0.35
            return (u / 3.6) ** 2 + (v / 2.4) ** 2 <= 1
        g.paint(cells(eye), hx(0x0A0306))
        g.set(int(ex), 22, hx(red))
    # nose slits
    g.set(cx - 1, 28, hx(0x2A1A14))
    g.set(cx + 1, 28, hx(0x2A1A14))
    # mouth: a dark band crossed by teeth
    mouth = cells(lambda x, y: 33 <= y < 38 and abs(x - cx) <= 8.5 - (y - 33) * 0.3)
    g.paint(mouth, lambda x, y: hx(0x0A0306) if y in (35, 36) or x % 3 == 0 else hx(0xFFF8EA))
    g.finish(0x140306, red)
    return g.save("hollow")


if __name__ == "__main__":
    for make in (soul_reaper, fullbringer, quincy, hollow):
        print(make())
