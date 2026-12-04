"""Tiny pixel-art toolkit shared by the Bleach mod texture generators.

Everything is drawn pixel by pixel (no anti-aliasing, no blur). Light source is
top-left for every sprite. All generators are deterministic.
"""
import math
import os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEX = os.path.join(ROOT, "src", "main", "resources", "assets", "bleachmod", "textures")
ITEM_DIR = os.path.join(TEX, "item")
BLOCK_DIR = os.path.join(TEX, "block")
PREVIEW_DIR = os.path.join(ROOT, "tools", "preview")


def C(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def mix(c1, c2, t):
    return tuple(int(round(c1[i] + (c2[i] - c1[i]) * t)) for i in range(3)) + (c1[3],)


def darken(c, f):
    """f = fraction of brightness kept."""
    return (int(c[0] * f), int(c[1] * f), int(c[2] * f), c[3])


N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
N8 = N4 + ((1, 1), (-1, -1), (1, -1), (-1, 1))


class Sprite:
    def __init__(self, w=32, h=None):
        self.w = w
        self.h = h or w
        self.px = {}

    # --- basic pixel access -------------------------------------------------
    def inb(self, x, y):
        return 0 <= x < self.w and 0 <= y < self.h

    def put(self, x, y, c):
        x, y = int(x), int(y)
        if not self.inb(x, y):
            return
        if c is None:
            self.px.pop((x, y), None)
        else:
            self.px[(x, y)] = c

    def get(self, x, y):
        return self.px.get((x, y))

    def has(self, x, y):
        return (x, y) in self.px

    def pts(self, pts, c):
        for x, y in pts:
            self.put(x, y, c)

    def fill(self, shape, c):
        for x, y in shape:
            self.put(x, y, c)

    def hline(self, x0, x1, y, c):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.put(x, y, c)

    def vline(self, x, y0, y1, c):
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.put(x, y, c)

    def rect(self, x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, c)

    def line(self, x0, y0, x1, y1, c):
        for x, y in line_pts(x0, y0, x1, y1):
            self.put(x, y, c)

    def stamp(self, rows, pal, ox=0, oy=0, flip=False):
        """Paint a string grid. '.' / ' ' are skipped; other chars index pal."""
        for j, row in enumerate(rows):
            if flip:
                row = row[::-1]
            for i, ch in enumerate(row):
                if ch in ". ":
                    continue
                self.put(ox + i, oy + j, pal[ch])

    # --- shading ------------------------------------------------------------
    def bevel(self, shape, hi, mid, sh, sh2=None, hi2=None):
        """Top-left lit bevel over a pixel set."""
        shape = set(shape)
        for (x, y) in shape:
            tl = ((x - 1, y) not in shape) or ((x, y - 1) not in shape)
            br = ((x + 1, y) not in shape) or ((x, y + 1) not in shape)
            c = mid
            if br:
                c = sh
            elif tl:
                c = hi
            else:
                if sh2 is not None and (((x + 2, y) not in shape) or ((x, y + 2) not in shape)
                                        or ((x + 1, y + 1) not in shape)):
                    c = sh2
                elif hi2 is not None and (((x - 2, y) not in shape) or ((x, y - 2) not in shape)
                                          or ((x - 1, y - 1) not in shape)):
                    c = hi2
            self.put(x, y, c)

    def outline(self, c=None, keep=0.35, diag=False, only=None):
        """1px outline in empty neighbours. c=None -> darkened neighbour colour."""
        new = {}
        nb = N8 if diag else N4
        src = self.px if only is None else {p: self.px[p] for p in only if p in self.px}
        for (x, y), col in src.items():
            for dx, dy in nb:
                p = (x + dx, y + dy)
                if p in self.px or not self.inb(*p):
                    continue
                oc = c if c is not None else darken(col, keep)
                if p in new and c is None:
                    # keep the darkest candidate
                    if sum(new[p][:3]) <= sum(oc[:3]):
                        continue
                new[p] = oc
        self.px.update(new)
        return set(new)

    # --- output -------------------------------------------------------------
    def image(self):
        im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        for (x, y), c in self.px.items():
            im.putpixel((x, y), c)
        return im

    def save(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.image().save(path)


# --- geometry helpers (all return pixel sets / lists) ------------------------
def line_pts(x0, y0, x1, y1):
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
    pts = []
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        pts.append((x0, y0))
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy
    return pts


def poly_set(pts, w=64, h=64):
    """Even-odd polygon fill; a pixel is in if its integer coordinate is inside
    (edges inclusive-ish: vertices are given in pixel coordinates)."""
    out = set()
    n = len(pts)
    ys = [p[1] for p in pts]
    for y in range(int(math.floor(min(ys))), int(math.ceil(max(ys))) + 1):
        xs = []
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if y0 == y1:
                continue
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for x in range(int(math.ceil(xs[i] - 0.001)), int(math.floor(xs[i + 1] + 0.001)) + 1):
                out.add((x, y))
    # make sure outline edges are included (keeps thin tips intact)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        out.update(line_pts(round(x0), round(y0), round(x1), round(y1)))
    return out


def ellipse_set(cx, cy, rx, ry):
    out = set()
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                out.add((x, y))
    return out


def bezier(p0, p1, p2, n=240):
    out = []
    for i in range(n + 1):
        t = i / n
        a, b, c = (1 - t) ** 2, 2 * t * (1 - t), t * t
        out.append((a * p0[0] + b * p1[0] + c * p2[0], a * p0[1] + b * p1[1] + c * p2[1]))
    return out


def nearest_on_curve(curve, x, y):
    """-> (t in 0..1, signed distance; negative = left of travel direction)."""
    best, bi = 1e9, 0
    for i, (cx, cy) in enumerate(curve):
        d = (x - cx) ** 2 + (y - cy) ** 2
        if d < best:
            best, bi = d, i
    n = len(curve) - 1
    i0, i1 = max(0, bi - 1), min(n, bi + 1)
    tx, ty = curve[i1][0] - curve[i0][0], curve[i1][1] - curve[i0][1]
    cx, cy = curve[bi]
    cross = tx * (y - cy) - ty * (x - cx)
    # for travel "up" (ty<0) points on the left (x<cx) must come out negative
    sign = -1 if cross > 0 else 1
    ln = math.hypot(tx, ty) or 1.0
    along = ((x - cx) * tx + (y - cy) * ty) / ln
    return bi / n, sign * math.sqrt(best), along


def uv(x, y, size=32):
    """Diagonal coordinates for held weapons: u runs hilt(bottom-left) -> tip
    (top-right); v runs across (negative = top-left = lit side)."""
    return x + (size - 1) - y, x + y - (size - 1)


def xy(u, v, size=32):
    return (u + v) // 2, (size - 1) - (u - v) // 2


# --- tileable noise for blocks ----------------------------------------------
def tile_noise(rng, n=16, blur=1):
    g = [[rng.random() for _ in range(n)] for _ in range(n)]
    for _ in range(blur):
        g = [[(g[y][x] * 4 + g[(y - 1) % n][x] + g[(y + 1) % n][x]
               + g[y][(x - 1) % n] + g[y][(x + 1) % n]) / 8.0
              for x in range(n)] for y in range(n)]
    return g


def rank_quantize(g, weights):
    """Map a float grid to shade indices so that index i covers weights[i] of
    the pixels (ordered from lowest to highest value)."""
    n = len(g)
    flat = sorted((g[y][x], y, x) for y in range(n) for x in range(len(g[0])))
    total = float(sum(weights))
    out = [[0] * len(g[0]) for _ in range(n)]
    acc, idx, bound = 0.0, 0, weights[0] / total * len(flat)
    for i, (_, y, x) in enumerate(flat):
        while i >= bound and idx < len(weights) - 1:
            idx += 1
            bound += weights[idx] / total * len(flat)
        out[y][x] = idx
    return out


# --- additions: uv painting, ramps, spheres, previews ------------------------
def paint_uv(spr, fn, size=32):
    """Call fn(u, v) for every pixel of a held-weapon canvas; a returned colour
    is painted (None = leave as is)."""
    for y in range(spr.h):
        for x in range(spr.w):
            u, v = uv(x, y, size)
            c = fn(u, v)
            if c is not None:
                spr.put(x, y, c)


def ramp(*hexes):
    return [C(h) for h in hexes]


def sphere(spr, cx, cy, r, shades, lx=-0.55, ly=-0.6, rings=None):
    """Quantised sphere lit from the top-left. shades = dark..bright."""
    n = len(shades)
    for (x, y) in ellipse_set(cx, cy, r, r):
        dx, dy = (x - cx) / r, (y - cy) / r
        dz = max(0.0, 1 - dx * dx - dy * dy) ** 0.5
        lz = (1 - lx * lx - ly * ly) ** 0.5
        d = dx * lx + dy * ly + dz * lz
        d = max(0.0, min(0.999, (d + 0.15) / 1.15))
        spr.put(x, y, shades[int(d * n)])


def thick_path(points, w=2):
    out = []
    for i in range(len(points) - 1):
        for p in line_pts(*points[i], *points[i + 1]):
            if p not in out:
                out.append(p)
    return out


def contact_sheet(paths, out, scale=8, cols=8, bg=(139, 139, 139, 255), tile=1, pad=4):
    """Upscale sprites nearest-neighbour onto a grey (inventory-like) sheet.
    tile=2 repeats every sprite 2x2 to check seamless tiling."""
    ims = [Image.open(p).convert("RGBA") for p in paths]
    cw = max(i.width for i in ims) * tile * scale + pad * 2
    ch = max(i.height for i in ims) * tile * scale + pad * 2
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGBA", (cw * cols, ch * rows), bg)
    for k, im in enumerate(ims):
        t = Image.new("RGBA", (im.width * tile, im.height * tile))
        for ty in range(tile):
            for tx in range(tile):
                t.paste(im, (tx * im.width, ty * im.height))
        t = t.resize((t.width * scale, t.height * scale), Image.NEAREST)
        ox, oy = (k % cols) * cw + pad, (k // cols) * ch + pad
        sheet.alpha_composite(t, (ox, oy))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sheet.save(out)
