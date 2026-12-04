"""Boss bar atlases for the Bleach boss bars, plus preview sheets.

    python ModSource/tools/textures/bossbars.py

Writes (all drawn by code from primitives, deterministic, nothing downloaded or traced):
  assets/bleachmod/textures/gui/bossbar/<art>.png      one atlas per boss look (see BossBarRenderer for the rows):
                                                       back, front, glow, the same released, fill pattern (closed
                                                       and released), damage stages (closed and released), motif
                                                       animation frames (closed and released)
  assets/bleachmod/textures/gui/bossbar/badge_<c>.png  16 x 16 context badges (Proving Pit gong, Hollow tide moon)
  tools/preview/bossbars.png                           every bar composed exactly as the game draws it (same layers,
                                                       a mid-animation frame), stacked at the in-game increment, on a
                                                       sky strip and a cave strip
  tools/preview/bossbars_silhouette.png                every frame filled black, closed beside released: each boss must
                                                       read apart from every other in pure silhouette

Every boss is its own illustration around the health track, from its own motifs (see DESIGNS): Soi Fon's homonka
butterfly and stinger, Byakuya's blossom and scarf (Bankai: two rows of standing blades), Hitsugaya's ice dragon
(Bankai: ice wings and the three flowers), Kenpachi's chipped blade and belled hair (released: a torn yellow skull of
pressure), Yamamoto's burning staff (Bankai: a charred black blade, no flame at all), Jidanbo's crossed axes and gate,
the Espada and Privaron by their weapons and releases, the Hollows by their own creature. Family material stays
(lacquer and gold, bone and void, mask bone and red); outline, end caps and ornament are per boss. Ornament breaks out
above and below the track at the ends; over the track's width the name and title rows are kept clear.

Geometry and atlas rows come from client/bossbar/BossBarRenderer.java; skins and the boss table from
client/bossbar/BossBarStyles.java; texts from tools/lang/*.json; phases from entity/NpcKind.java.
"""
import json
import math
import os
import random
import re
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pixlib import TEX, PREVIEW_DIR, ROOT  # noqa: E402

OUT = os.path.join(TEX, "gui", "bossbar")
JAVA = os.path.join(ROOT, "src", "main", "java", "com", "bleachmod")
RENDERER = os.path.join(JAVA, "client", "bossbar", "BossBarRenderer.java")
STYLES = os.path.join(JAVA, "client", "bossbar", "BossBarStyles.java")
NPC_KIND = os.path.join(JAVA, "entity", "NpcKind.java")
LANG_DIR = os.path.join(ROOT, "tools", "lang")
SHEET_COPY = os.path.join(os.path.dirname(ROOT), "Design", "sheets", "bossbars_bleach.png")


# ============================================================================= read the Java side
def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def geometry():
    src = read(RENDERER)
    g = {name: int(val) for name, val in re.findall(r"public static final int (\w+) = (-?\d+);", src)}
    for name, val in re.findall(r"public static final float (\w+) = ([\d.]+)f;", src):
        g[name] = float(val)
    m = re.search(r"DAMAGE_AT = \{([^}]*)\}", src)
    g["DAMAGE_AT"] = [float(v.strip().rstrip("f")) for v in m.group(1).split(",")]
    return g


G = geometry()
FW, FH = G["FRAME_W"], G["FRAME_H"]
TX, TY, TW, TH = G["TRACK_X"], G["TRACK_Y"], G["TRACK_W"], G["TRACK_H"]
NANIM, PERIOD, NDMG = G["ANIM_FRAMES"], G["PATTERN_PERIOD"], G["DAMAGE_STAGES"]
ROWS = G["ATLAS_ROWS"]
NAME_ROW = G["NAME_DY"] - G["FRAME_DY"]      # frame row of the name's top (text 8 rows, outline 1 around)
TITLE_ROW = G["TITLE_DY"] - G["FRAME_DY"]    # frame row of the title's top
COL0, COL1 = TX - 2, TX + TW + 1             # the text column (name and title are centred over the track)
TX1, TY1 = TX + TW - 1, TY + TH - 1
MY = TY + TH // 2                            # the track's middle row
BAND_TOP = NAME_ROW + 10                     # first free row above the track inside the text column
BAND_BOT = TITLE_ROW - 2                     # last free row below the track inside the text column
LX1 = COL0 - 1                               # left end-cap region: x 0..LX1, all rows
RX0 = COL1 + 1                               # right end-cap region: x RX0..FW-1, all rows


def skins():
    out = {}
    for m in re.finditer(r"static final BarSkin (\w+)\s*=\s*skin\(([^)]*)\);", read(STYLES)):
        vals = []
        for a in (s.strip() for s in m.group(2).split(",")):
            if a.startswith("0x"):
                vals.append(int(a, 16))
            elif a in ("true", "false"):
                vals.append(a == "true")
            else:
                vals.append(float(a.rstrip("f")))
        keys = ["name", "outline", "title", "ghost", "tick", "notch", "pipoff", "fps", "fps_rel", "glow_period", "glow_min",
                "glow_max", "scroll", "scroll_rel", "sheen_period", "sheen_alpha", "damage"]
        out[m.group(1)] = dict(zip(keys, vals))
    return out


def table():
    rows = []
    pat = re.compile(r"add\(\"(\w+)\",\s*Family\.(\w+),\s*\"(\w+)\",\s*0x([0-9A-Fa-f]{6}),\s*0x([0-9A-Fa-f]{6})(?:,\s*0x([0-9A-Fa-f]{8}))?\);")
    for m in pat.finditer(read(STYLES)):
        rows.append(dict(id=m.group(1), family=m.group(2), art=m.group(3), top=int(m.group(4), 16),
                         bottom=int(m.group(5), 16), ghost=int(m.group(6), 16) if m.group(6) else 0))
    return rows


def fallback_arts():
    """Atlas names the Java fallback can ask for (string literals in fallbackArt and PIT_ART)."""
    src = read(STYLES)
    body = src[src.index("static String fallbackArt"):]
    body = body[:body.index("\n    }\n")]
    names = set(re.findall(r"\"(\w+)\"", body))
    names |= set(re.findall(r"PIT_ART = \"(\w+)\"", src))
    return sorted(names)


def npc_phases():
    """id -> list of phase thresholds (phase2At, phase3At) from the NpcKind table."""
    out = {}
    for m in re.finditer(r"^\s+[A-Z_]+\s*\(\"(\w+)\",\s*Role\.\w+,(.*)\),?\s*$", read(NPC_KIND), re.M):
        cols = [c.strip() for c in m.group(2).split(",")]
        try:
            ph2, ph3 = float(cols[10].rstrip("f")), float(cols[11].rstrip("f"))
        except (IndexError, ValueError):
            continue
        out[m.group(1)] = [p for p in (ph2, ph3) if p > 0]
    return out


def lang():
    merged = {}
    for name in sorted(os.listdir(LANG_DIR)):
        if name.endswith(".json"):
            with open(os.path.join(LANG_DIR, name), encoding="utf-8") as f:
                merged.update(json.load(f))
    return merged


# ============================================================================= drawing kit (masks and layers)
YY, XX = np.mgrid[0:FH, 0:FW].astype(np.float32)
_BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) + 0.5) / 16
BAY = _BAYER[YY.astype(int) % 4, XX.astype(int) % 4]


def hx(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def mixc(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3)) + (a[3] if len(a) > 3 else 255,)


def M():
    return np.zeros((FH, FW), bool)


def _box(cx, cy, rx, ry=None):
    ry = rx if ry is None else ry
    x0 = max(0, int(math.floor(cx - rx)) - 1)
    x1 = min(FW, int(math.ceil(cx + rx)) + 2)
    y0 = max(0, int(math.floor(cy - ry)) - 1)
    y1 = min(FH, int(math.ceil(cy + ry)) + 2)
    return x0, x1, y0, y1


def rect(x0, y0, x1, y1):
    m = M()
    m[max(0, int(y0)):max(0, int(y1) + 1), max(0, int(x0)):max(0, int(x1) + 1)] = True
    return m


def ell(cx, cy, rx, ry):
    m = M()
    x0, x1, y0, y1 = _box(cx, cy, rx, ry)
    if x0 < x1 and y0 < y1:
        m[y0:y1, x0:x1] = ((XX[y0:y1, x0:x1] - cx) / rx) ** 2 + ((YY[y0:y1, x0:x1] - cy) / ry) ** 2 <= 1.0
    return m


def circ(cx, cy, r):
    return ell(cx, cy, r, r)


def rell(cx, cy, ra, rb, ang):
    """Ellipse with its ra axis at angle ang (radians)."""
    m = M()
    r = max(ra, rb)
    x0, x1, y0, y1 = _box(cx, cy, r)
    if x0 < x1 and y0 < y1:
        dx, dy = XX[y0:y1, x0:x1] - cx, YY[y0:y1, x0:x1] - cy
        c, s = math.cos(ang), math.sin(ang)
        u, v = dx * c + dy * s, -dx * s + dy * c
        m[y0:y1, x0:x1] = (u / ra) ** 2 + (v / rb) ** 2 <= 1.0
    return m


def poly(pts):
    im = Image.new("L", (FW, FH), 0)
    ImageDraw.Draw(im).polygon([(float(x), float(y)) for x, y in pts], fill=1, outline=1)
    return np.array(im) > 0


def path(pts, w=1):
    im = Image.new("L", (FW, FH), 0)
    d = ImageDraw.Draw(im)
    d.line([(float(x), float(y)) for x, y in pts], fill=1, width=w)
    if w == 1:
        for x, y in pts:
            d.point((float(x), float(y)), fill=1)
    return np.array(im) > 0


def bez(*P, n=24):
    """Points along a Bezier curve of any degree."""
    out = []
    for i in range(n + 1):
        t = i / n
        q = [tuple(map(float, p)) for p in P]
        while len(q) > 1:
            q = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(q, q[1:])]
        out.append(q[0])
    return out


def stroke(pts, w0, w1=None):
    """A round-capped line along pts whose width runs from w0 to w1."""
    w1 = w0 if w1 is None else w1
    pts = [(float(x), float(y)) for x, y in pts]
    segs = list(zip(pts, pts[1:])) or [(pts[0], pts[0])]
    lens = [math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in segs]
    total = sum(lens) or 1.0
    m = M()
    acc = 0.0
    for (p, q), ln in zip(segs, lens):
        n = max(1, int(ln / 0.5))
        for i in range(n + 1):
            t = i / n
            x, y = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
            f = (acc + t * ln) / total
            r = max(0.45, (w0 + (w1 - w0) * f) / 2)
            x0, x1, y0, y1 = _box(x, y, r)
            if x0 < x1 and y0 < y1:
                m[y0:y1, x0:x1] |= (XX[y0:y1, x0:x1] - x) ** 2 + (YY[y0:y1, x0:x1] - y) ** 2 <= r * r + 0.25
        acc += ln
    return m


def mirror_x(m, cx2):
    """Mirror a mask around x = cx2 / 2 (cx2 is twice the axis)."""
    out = M()
    xs = np.arange(FW)
    src = cx2 - xs
    ok = (src >= 0) & (src < FW)
    out[:, xs[ok]] = m[:, src[ok]]
    return out


def mirror_y(m, cy2):
    out = M()
    ys = np.arange(FH)
    src = cy2 - ys
    ok = (src >= 0) & (src < FH)
    out[ys[ok], :] = m[src[ok], :]
    return out


def shift(m, dx, dy):
    out = np.zeros_like(m)
    h, w = m.shape
    out[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] = m[max(0, -dy):h - max(0, dy), max(0, -dx):w - max(0, dx)]
    return out


def dil(m, diag=False):
    r = m | shift(m, 1, 0) | shift(m, -1, 0) | shift(m, 0, 1) | shift(m, 0, -1)
    if diag:
        r |= shift(m, 1, 1) | shift(m, -1, 1) | shift(m, 1, -1) | shift(m, -1, -1)
    return r


def ero(m):
    return m & shift(m, 1, 0) & shift(m, -1, 0) & shift(m, 0, 1) & shift(m, 0, -1)


def ring(m, diag=False):
    return dil(m, diag) & ~m


def top(m):
    return m & ~shift(m, 0, 1)


def bot(m):
    return m & ~shift(m, 0, -1)


def lef(m):
    return m & ~shift(m, 1, 0)


def vt(m, y0=None, y1=None):
    ys = np.where(m.any(1))[0]
    if len(ys) == 0:
        return np.zeros((FH, FW), np.float32)
    a = ys.min() if y0 is None else y0
    b = ys.max() if y1 is None else y1
    return (YY - a) / max(1.0, b - a)


def ht(m):
    xs = np.where(m.any(0))[0]
    if len(xs) == 0:
        return np.zeros((FH, FW), np.float32)
    return (XX - xs.min()) / max(1.0, xs.max() - xs.min())


def shade(m, a=0.5, b=0.9, k=0.95):
    """0 (lit, top left) .. 1 (dark, bottom right) across a shape's bounding box."""
    ys, xs = np.where(m)
    if len(xs) == 0:
        return np.zeros((FH, FW), np.float32)
    u = (XX - xs.min()) / max(1.0, xs.max() - xs.min()) - 0.5
    v = (YY - ys.min()) / max(1.0, ys.max() - ys.min()) - 0.5
    return np.clip(0.5 + k * (u * a + v * b), 0, 1)


def lit(cx, cy, r):
    """Round-form shading around a centre: light from the top left."""
    dx, dy = (XX - cx) / r, (YY - cy) / r
    return np.clip(0.5 + 0.55 * (dx * 0.55 + dy * 0.75) + 0.2 * (dx * dx + dy * dy), 0, 1)


class Layer:
    def __init__(self):
        self.a = np.zeros((FH, FW, 4), np.float32)

    def copy(self):
        o = Layer()
        o.a = self.a.copy()
        return o

    def paint(self, m, c):
        self.a[m] = c if len(c) == 4 else tuple(c) + (255,)

    def erase(self, m):
        self.a[m] = 0

    def blend(self, m, c, a=1.0):
        if not m.any():
            return
        sa = (c[3] if len(c) > 3 else 255) / 255.0 * a
        d = self.a[m]
        da = d[:, 3] / 255.0
        oa = sa + da * (1 - sa)
        safe = np.where(oa > 0, oa, 1)
        d[:, :3] = (np.array(c[:3], np.float32) * sa + d[:, :3] * (da * (1 - sa))[:, None]) / safe[:, None]
        d[:, 3] = oa * 255
        self.a[m] = d

    def px(self, x, y, c, a=1.0):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < FW and 0 <= y < FH:
            m = M()
            m[y, x] = True
            self.blend(m, c, a)

    def ramp(self, m, cols, t, dither=True):
        n = len(cols)
        v = np.clip(t, 0, 1) * (n - 1)
        base = np.floor(v)
        idx = base + ((v - base) > (BAY if dither else 0.5))
        idx = np.clip(idx, 0, n - 1).astype(int)
        pal = np.array([c if len(c) == 4 else tuple(c) + (255,) for c in cols], np.float32)
        self.a[m] = pal[idx[m]]

    def over(self, other):
        s = other.a[..., 3:4] / 255.0
        d = self.a[..., 3:4] / 255.0
        oa = s + d * (1 - s)
        safe = np.where(oa > 0, oa, 1)
        self.a[..., :3] = (other.a[..., :3] * s + self.a[..., :3] * d * (1 - s)) / safe
        self.a[..., 3:4] = oa * 255
        return self

    def opaque(self):
        return self.a[..., 3] > 8

    def image(self):
        return Image.fromarray(np.clip(np.round(self.a), 0, 255).astype(np.uint8), "RGBA")


def fillp(L, m, pal, t=None, hi=True, lo=True, ink=None, inkc=None):
    """A graphic piece: a dithered 3-5 tone ramp, a lit top edge, a dark bottom edge and a one-pixel ink outline."""
    if not m.any():
        return
    L.ramp(m, pal, shade(m) if t is None else t)
    if hi:
        L.paint(top(m) & m, pal[0])
    if lo:
        L.paint(bot(m) & m & ~top(m), pal[-1])
    if ink is not False:
        L.paint(ring(m) & ~m, inkc or INK)


def halo(L, m, c, a1, a2=0):
    r1 = ring(m, True)
    L.blend(r1 & ~L.opaque(), c, a1 / 255.0)
    if a2:
        r2 = ring(m | r1, False)
        L.blend(r2 & ~L.opaque(), c, a2 / 255.0)


def tone(acc):
    """Five shades of one colour, light to dark."""
    return [mixc(acc, WHITE, 0.65), mixc(acc, WHITE, 0.3), acc, mixc(acc, INK, 0.35), mixc(acc, INK, 0.65)]


# ============================================================================= palettes and glyphs
INK = hx("08070a")
WHITE = hx("f6f6f2")
GOLD = [hx("fff4b0"), hx("f4d27a"), hx("d8a840"), hx("a87420"), hx("6a4410")]
STEEL = [hx("ffffff"), hx("e2e8f0"), hx("b8c2d0"), hx("8490a2"), hx("566072")]
BONE = [hx("fffcf2"), hx("f0e9d6"), hx("dcd2b8"), hx("bfb398"), hx("9a8e74")]
LACQ = [hx("3c3c4c"), hx("282832"), hx("1a1a22"), hx("0e0e14")]
WOOD = [hx("d89a5c"), hx("a86c38"), hx("7a4a22"), hx("4e2c12")]
FIRE = [hx("fff6c0"), hx("ffd04a"), hx("ff8a20"), hx("d83a0a"), hx("7a1404")]
ICE = [hx("ffffff"), hx("d8f6ff"), hx("9cdcf4"), hx("5aa8d0"), hx("2a6a9a")]
SAKURA = [hx("fff4f8"), hx("ffc8dc"), hx("f492b6"), hx("c85888"), hx("7a2448")]
CHAR = [hx("5a4a44"), hx("342a26"), hx("1e1816"), hx("0e0a08")]
VOID = [hx("1e1a26"), hx("141118"), hx("0c0a10"), hx("060509")]
BLACKFUR = [hx("4a4a58"), hx("2e2e38"), hx("1c1c24"), hx("101016")]
IRON = [hx("9aa0aa"), hx("6a707c"), hx("464a54"), hx("2a2c34")]
BRONZE = [hx("ffd8a0"), hx("e0a060"), hx("b07030"), hx("7a4418"), hx("4a2408")]
SAND = [hx("fff4d8"), hx("f0dca8"), hx("d8bc80"), hx("b09058"), hx("7a6038")]
FUR = [hx("c8945c"), hx("9a6a3c"), hx("6e4824"), hx("442a12")]
BLOOD = [hx("ff4050"), hx("c01020"), hx("6a0610")]
TEAL = hx("2ab8d8")
EMBER = hx("ff7a1a")

GOTHIC = {
    "5": ["..#########", "..##.......", "..##.......", "..##.......", ".###.####..", ".#########.", ".##....####",
          ".......####", "........###", "........###", "##......###", "###.....###", "####...###.", ".########..",
          "..######..."],
}


def glyph_mask(rows, x0, y0, sx=1, sy=1):
    m = M()
    for j, row in enumerate(rows):
        for k, ch in enumerate(row):
            if ch == "#":
                m[y0 + j * sy:y0 + (j + 1) * sy, x0 + k * sx:x0 + (k + 1) * sx] = True
    return m


# ============================================================================= shared frame pieces
def track_mask():
    return rect(TX, TY, TX1, TY1)


def track_rim():
    return ring(track_mask(), True)


def track_bed(L, cols):
    tm = track_mask()
    L.ramp(tm, cols, vt(tm))
    L.paint(tm & (YY == TY), cols[0])


BED_SOUL = [hx("060608"), hx("14141c"), hx("1c1e28"), hx("12131a")]
BED_ARR = [hx("050407"), hx("0e0c12"), hx("16131c"), hx("100e14")]
BED_HOL = [hx("080104"), hx("140306"), hx("1c050a"), hx("120306")]


def casing(L, x0, x1, y0, y1, pal, hi=None, lo=None):
    """A plain body around the track."""
    m = rect(x0, y0, x1, y1)
    L.ramp(m, pal, vt(m))
    L.paint(top(m) & m, hi or pal[0])
    L.paint(bot(m) & m, lo or pal[-1])
    L.paint(ring(m) & ~m, INK)
    return m


def gold_lines(L, x0, x1, col=None):
    gl = rect(x0, TY - 2, x1, TY - 2) | rect(x0, TY1 + 2, x1, TY1 + 2)
    L.paint(gl, col or GOLD[2])
    L.paint(gl & ((XX.astype(int) % 8) < 2), GOLD[0] if col is None else mixc(col, WHITE, 0.5))


def flame(x, yb, h, w, lean=0.0, down=False):
    """A flame tongue: round at its base (yb), pointed at its tip h pixels up (or down)."""
    s = 1 if down else -1
    r = w / 2.0
    pts = []
    for i in range(13):
        a = math.pi + math.pi * i / 12
        pts.append((x + math.cos(a) * r, yb + s * (-math.sin(a) * r * 0.9) - s * r * 0.4))
    tip = (x + lean, yb + s * h)
    body = poly([(x - r, yb - s * r * 0.4), (x - r * 0.55 + lean * 0.4, yb + s * h * 0.55), tip,
                 (x + r * 0.35 + lean * 0.5, yb + s * h * 0.45), (x + r, yb - s * r * 0.4)])
    return body | poly(pts)


def fire_fill(L, m, yb, h, down=False):
    """Fire colours by height over the flame: white-yellow core at the base, red at the tips."""
    t = (yb - YY) / max(1.0, h) if not down else (YY - yb) / max(1.0, h)
    L.ramp(m, FIRE, np.clip(t * 1.1, 0, 1))
    L.paint(ring(m) & ~m & ~L.opaque(), hx("5a0a04"))


def chain(L, pts, col=IRON, step=4):
    """Chain links along a path, alternating face-on rings and edge-on bars."""
    dense = []
    for p, q in zip(pts, pts[1:]):
        ln = math.hypot(q[0] - p[0], q[1] - p[1])
        n = max(1, int(ln))
        for i in range(n):
            dense.append((p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n))
    dense.append(pts[-1])
    allm = M()
    for k in range(0, len(dense), step):
        x, y = dense[k]
        nx_, ny_ = dense[min(len(dense) - 1, k + 1)]
        ang = math.atan2(ny_ - y, nx_ - x)
        if (k // step) % 2 == 0:
            o = rell(x, y, 2.6, 1.8, ang) & ~rell(x, y, 1.3, 0.6, ang)
        else:
            o = rell(x, y, 2.4, 0.9, ang)
        L.ramp(o, col, vt(o))
        L.paint(ring(o) & ~o & ~L.opaque(), INK)
        allm |= o
    return allm


DARKWING = [hx("34343e"), hx("22222a"), hx("14141a"), hx("08080c")]


def bat_wing(L, root, tips, pal=DARKWING, bone=hx("4a5a50")):
    """A spread bat wing: membrane from the root to each finger tip, scalloped between the tips, finger bones over it."""
    m = poly([root] + list(tips))
    for a, b in zip(tips, tips[1:]):
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        m &= ~circ(mx + (root[0] - mx) * 0.12, my + (root[1] - my) * 0.12, d * 0.34)
    for t in tips:
        m |= stroke([root, t], 2.2, 1)
    L.ramp(m, pal, shade(m))
    for t in tips:
        L.paint(stroke([root, t], 1.2, 1) & m, bone)
    L.paint(ring(m) & ~m, INK)
    return m


def tsuba(L, glow, cx, cy, r, field=LACQ, rim=GOLD, crest=None, rough=False, acc=None):
    shape = circ(cx, cy, r)
    if rough:
        rng = random.Random(int(cx * 7 + r))
        for _ in range(8):
            a = rng.uniform(0, math.tau)
            shape &= ~circ(cx + math.cos(a) * r, cy + math.sin(a) * r, rng.uniform(1.0, 2.0))
    inner = shape & circ(cx, cy, r - 2.2)
    L.ramp(shape & ~inner, rim, lit(cx, cy, r))
    L.ramp(inner, field, lit(cx, cy, r))
    L.paint(ring(inner) & shape & ~inner, rim[-1])
    L.paint(ring(shape) & ~shape, INK)
    if crest == "diamond":
        d = (np.abs(XX - cx) + np.abs(YY - cy)) <= r * 0.5
        L.ramp(d, [hx("ffffff"), hx("eeeef2"), hx("d0d0da")], lit(cx, cy, r * 0.5))
        L.paint(ring(d) & ~d & inner, rim[2])
        L.paint(rect(cx - 0.5, cy - 0.5, cx + 0.5, cy + 0.5), INK)
    if acc is not None:
        halo(glow, shape, acc, 70)
    return shape


def tsuka(L, x0, x1, cy, h=5, wrap=None, kashira=True):
    """A wrapped hilt with white diamond openings, a gold collar and pommel."""
    hilt = rect(x0, cy - h, x1, cy + h)
    wrap = wrap or [hx("2a2a34"), hx("1a1a22"), hx("101016")]
    L.ramp(hilt, wrap, vt(hilt))
    step = 5
    for cxd in np.arange(x0 + 2.5, x1 - 1, step):
        d = ((np.abs(XX - cxd) * 1.5 + np.abs(YY - cy)) <= h - 0.6) & hilt
        L.ramp(d, [hx("fbf8ee"), hx("e8e2d2"), hx("c4bca8")], vt(d))
        L.paint(ring(d) & hilt & ~d, hx("060608"))
    L.paint(ring(hilt) & ~hilt, INK)
    col = rect(x1 + 1, cy - h - 1, x1 + 2, cy + h + 1)
    L.ramp(col, GOLD, vt(col))
    L.paint(ring(col) & ~col & ~L.opaque(), INK)
    if kashira:
        k = ell(x0 - 1, cy, 2.6, h + 0.8)
        L.ramp(k, GOLD[1:], vt(k))
        L.paint(ring(k) & ~k & ~hilt, INK)
    return hilt


def blade_tip(L, x0, y0, y1, length, pal=STEEL, chipped=False):
    pts = [(x0, y0), (x0 + length * 0.55, y0), (x0 + length, y0 + (y1 - y0) * 0.35)]
    for i in range(10):
        t = i / 9
        pts.append((x0 + length - length * 0.55 * t, y0 + (y1 - y0) * (0.35 + 0.65 * t ** 0.7)))
    pts.append((x0, y1))
    m = poly(pts)
    if chipped:
        m &= ~poly([(x0 + length - 6, y1), (x0 + length - 3, y0 + 5), (x0 + length, y1)])
        m &= ~poly([(x0 + 4, y1 + 1), (x0 + 7, y1 - 2), (x0 + 9, y1 + 1)])
    L.ramp(m, pal[1:], np.clip(vt(m) * 0.9, 0, 1))
    L.paint(top(m) & m, pal[0])
    L.blend(m & ~shift(m, 0, -2), WHITE, 0.6)
    L.paint(ring(m) & ~m, INK)
    return m


def hollow_hole(L, cx, cy, r, hole=4.5):
    plate = circ(cx, cy, r)
    h = circ(cx, cy, hole)
    m = plate & ~h
    L.ramp(m, BONE, lit(cx, cy, r))
    L.paint(ring(h) & m, BONE[4])
    L.paint(ring(plate) & ~plate, INK)
    L.paint(ring(m) & h, INK)
    return m, h


def bone_casing(L, x0, x1, y0, y1, seed=9, pal=BONE, seams=True):
    m = rect(x0, y0, x1, y1)
    L.ramp(m, pal[1:], vt(m))
    L.paint(top(m) & m, pal[0])
    L.paint(bot(m) & m, pal[4])
    if seams:
        rng = random.Random(seed)
        x = x0
        while x < x1 - 10:
            x += rng.randrange(14, 28)
            if x < x1 - 4:
                L.paint(path([(x, y0), (x + rng.choice((-1, 1)), y0 + 1), (x, TY - 2)], 1), INK)
                x2 = x + rng.randrange(-6, 6)
                L.paint(path([(x2, TY1 + 2), (x2 + rng.choice((-1, 1)), y1 - 1), (x2, y1)], 1), INK)
    L.paint(ring(m) & ~m, INK)
    return m


def gothic_numeral(L, ch, x0, y0, base):
    g = GOTHIC[ch]
    gm = glyph_mask(g, x0, y0)
    L.paint(shift(gm, 1, 1) & ~gm & L.opaque(), base)
    L.paint(gm, INK)


def eye_glow(glow, holes, core=hx("ff2a3a")):
    glow.paint(holes, core)
    glow.paint(holes & ero(holes) if ero(holes).any() else holes & bot(holes), hx("ffd0b8"))
    halo(glow, holes, core, 160, 70)


# ============================================================================= Soul Society
def d_soul(back, front, glow, rel):
    """Generic Soul Reaper: a plain sheathed katana."""
    casing(back, 44, 222, 16, 30, LACQ, hi=hx("a0a0b8"), lo=hx("50505e"))
    gold_lines(back, 50, 218)
    blade_tip(front, 223, 16, 30, 22)
    tsuka(front, 8, 26, MY, h=5)
    tsuba(front, glow, 36, MY, 10, crest="diamond", acc=hx("c8d0e0"))
    for (x0, x1) in ((44, 47), (219, 222)):
        b = rect(x0, 15, x1, 31)
        front.ramp(b, GOLD, vt(b))
        front.paint(ring(b) & ~b, INK)
    # tassel
    cord = stroke(bez((6, MY + 5), (2, 34), (6, 38)), 2)
    front.ramp(cord, [hx("ffffff"), hx("c8d0e0"), hx("7a8498")], vt(cord))
    t = poly([(2, 38), (9, 38), (11, 45), (0, 45)])
    front.ramp(t, [hx("ffffff"), hx("c8d0e0"), hx("7a8498"), hx("3a4254")], vt(t))
    front.paint(ring(cord | t) & ~front.opaque(), INK)


def d_soi_fon(back, front, glow, rel):
    """Homonka butterfly crest at the left, banded hornet body, Suzumebachi's stinger gauntlet at the right.
    Released (unused while she has one phase): Jakuho Raikoben's missile."""
    body = casing(back, 40, 212, 15, 31, LACQ, hi=hx("6a6a80"), lo=hx("2a2a36"))
    # hornet bands, slanted, on the rims above and below the track
    bands = M()
    for x0 in range(50, 206, 13):
        bands |= poly([(x0, 15), (x0 + 6, 15), (x0 + 4, 18), (x0 - 2, 18)])
        bands |= poly([(x0 - 2, 28), (x0 + 4, 28), (x0 + 6, 31), (x0, 31)])
    bands &= body
    back.ramp(bands, GOLD[:4], vt(bands))
    # the homonka: black wings edged in gold, gold body
    up = poly([(21, 21), (16, 12), (9, 4), (3, 1), (0, 5), (1, 13), (5, 19), (12, 22), (20, 23)])
    lo = poly([(20, 24), (12, 26), (5, 31), (3, 37), (8, 43), (14, 42), (19, 35), (21, 27)])
    wings = up | lo | mirror_x(up | lo, 44)
    front.ramp(wings, LACQ, shade(wings))
    edge = wings & ~ero(ero(wings))
    front.ramp(edge, GOLD[:4], shade(wings))
    for (x, y, r) in ((9, 10, 2.2), (35, 10, 2.2), (10, 35, 1.6), (34, 35, 1.6)):
        sp = circ(x, y, r)
        front.ramp(sp, GOLD[:3], vt(sp))
    front.paint(ring(wings) & ~wings, INK)
    for w in (up, lo):
        front.paint(ring(w) & mirror_x(w, 44), INK)
    bodym = ell(22, 23, 2.4, 10)
    front.ramp(bodym, [GOLD[1], INK, GOLD[2], INK, GOLD[3]], vt(bodym), dither=False)
    head = circ(22, 12, 2.6)
    front.ramp(head, LACQ, vt(head))
    front.paint(ring(bodym | head) & ~(bodym | head), INK)
    ant = path([(21, 10), (17, 4), (14, 2)]) | path([(23, 10), (27, 4), (30, 2)])
    front.paint(ant, INK)
    front.paint(rect(14, 2, 14, 2) | rect(30, 2, 30, 2), GOLD[1])
    glow.blend(edge, GOLD[0], 0.6)
    # the gauntlet ring and the stinger
    ringm = rect(210, 12, 216, 34)
    front.ramp(ringm, GOLD, ht(ringm))
    front.paint(rect(213, 12, 213, 34), GOLD[0])
    front.paint(ring(ringm) & ~ringm, INK)
    if not rel:
        nd = poly([(217, 15), (229, 17), (241, 20), (255, 23), (241, 26), (229, 29), (217, 31)])
        front.ramp(nd, GOLD, vt(nd))
        for x in (221, 229, 237):
            front.paint(nd & (XX >= x) & (XX <= x + 2), mixc(INK, GOLD[4], 0.3))
        front.paint(top(nd) & nd, GOLD[0])
        front.paint(ring(nd) & ~nd, INK)
        glow.blend(rect(246, 22, 255, 24) & nd, WHITE, 1.0)
    else:
        ms = rect(217, 9, 243, 37)
        front.ramp(ms, GOLD, vt(ms))
        for x in (222, 232):
            front.paint(ms & (XX >= x) & (XX <= x + 3), LACQ[2])
        nose = poly([(244, 9), (250, 13), (255, 23), (250, 33), (244, 37)])
        front.ramp(nose, GOLD, vt(nose))
        fins = poly([(217, 9), (224, 9), (219, 2)]) | poly([(217, 37), (224, 37), (219, 44)])
        front.ramp(fins, LACQ, vt(fins))
        allm = ms | nose | fins
        front.paint(ring(allm) & ~allm, INK)
        front.paint(ring(nose) & ms, INK)
        halo(glow, allm, GOLD[1], 140, 60)
    # the chain from the ring to the finger
    chain(front, bez((214, 35), (218, 42), (230, 44)), col=GOLD[1:])


def d_byakuya(back, front, glow, rel):
    """A sakura blossom at the left, white kenseikan casing, the silver scarf streaming off the right.
    Bankai: two rows of standing blades above and below, a fan of great swords behind the blossom."""
    pal = [hx("ffffff"), hx("eef0f6"), hx("ccd2de"), hx("9aa2b4")]
    body = casing(back, 42, 212, 16, 30, pal, hi=hx("ffffff"), lo=hx("707888"))
    back.paint(rect(48, TY - 2, 208, TY - 2) | rect(48, TY1 + 2, 208, TY1 + 2), SAKURA[2])
    if rel:
        blades = M()
        for x in range(50, 208, 7):
            blades |= poly([(x - 1, 15), (x + 1, 15), (x + 1, 13), (x, 11)])
            blades |= poly([(x + 2, 31), (x + 4, 31), (x + 4, 33), (x + 3, BAND_BOT)])
        front.ramp(blades, STEEL[:4], vt(blades))
        front.paint(ring(blades) & ~blades & ~body, INK)
        glow.blend(blades, SAKURA[1], 0.6)
        swords = M()
        for i, x in enumerate((5, 14, 23, 32, 41)):
            yt = 1 + (i % 2) * 2
            b = poly([(x - 1.5, 40), (x + 1.5, 40), (x + 1.5, yt + 3), (x, yt)])
            swords |= b
            g = rect(x - 3, 40, x + 3, 41)
            h = rect(x - 1, 42, x + 1, 45)
            front.ramp(b, STEEL, ht(b))
            front.paint(g, GOLD[2])
            front.paint(h, LACQ[1])
            swords |= g | h
        front.paint(ring(swords) & ~swords & ~front.opaque(), INK)
    # the blossom: five notched petals, gold stamens
    R = 13.5 if rel else 18.5
    cx, cy = 22, MY
    petals = M()
    for k in range(5):
        a = math.radians(-90 + 72 * k)
        p = rell(cx + math.cos(a) * R * 0.5, cy + math.sin(a) * R * 0.5, R * 0.5, R * 0.36, a)
        tip = (cx + math.cos(a) * R, cy + math.sin(a) * R)
        p &= ~poly([(tip[0] + math.cos(a) * 2, tip[1] + math.sin(a) * 2),
                    (tip[0] + math.cos(a + 1.6) * 2.2 - math.cos(a) * 2.6, tip[1] + math.sin(a + 1.6) * 2.2 - math.sin(a) * 2.6),
                    (tip[0] + math.cos(a - 1.6) * 2.2 - math.cos(a) * 2.6, tip[1] + math.sin(a - 1.6) * 2.2 - math.sin(a) * 2.6)])
        petals |= p
    d = np.sqrt((XX - cx) ** 2 + (YY - cy) ** 2) / R
    front.ramp(petals, SAKURA[:4], np.clip(1.0 - d * 0.9 + (YY - cy) / R * 0.3, 0, 1))
    front.paint(ring(petals) & ~petals, INK)
    for k in range(5):
        a = math.radians(-90 + 72 * k)
        front.paint(path([(cx + math.cos(a) * 3, cy + math.sin(a) * 3), (cx + math.cos(a) * R * 0.55, cy + math.sin(a) * R * 0.55)]) & petals,
                    SAKURA[3])
    c = circ(cx, cy, R * 0.2)
    front.ramp(c, GOLD, vt(c))
    for k in range(5):
        a = math.radians(-54 + 72 * k)
        front.px(cx + math.cos(a) * R * 0.32, cy + math.sin(a) * R * 0.32, GOLD[1])
    halo(glow, petals, SAKURA[1], 60)
    # the scarf: two silver ribbons waving off the right end
    for (amp, ph, w0, yo) in ((5.5, 0.0, 7, 0), (4.0, 1.8, 4, 6)):
        pts = [(x, MY + yo + amp * math.sin((x - 210) / 7.5 + ph) * (0.3 + (x - 210) / 60)) for x in range(208, 254, 2)]
        rib = stroke(pts, w0, 1.5)
        front.ramp(rib, [hx("ffffff"), hx("e4ecf0"), hx("b8c8d0"), hx("7a8c98")], vt(rib))
        front.paint(ring(rib) & ~rib & ~front.opaque(), INK)
    clasp = rect(208, 15, 213, 31)
    front.ramp(clasp, GOLD, vt(clasp))
    front.paint(ring(clasp) & ~clasp, INK)


def d_hitsugaya(back, front, glow, rel):
    """Hyorinmaru: an ice dragon coiled along the bar, its head the right end, the crescent on its chain at the left.
    Bankai: crystal ice wings at the left, the three ice flowers over the head, a spiked ice crust on the bar."""
    # the dragon's body weaves behind the bar
    pts = []
    for x in range(10, 216):
        f = (x - 10) / 205.0
        amp = 9.0 * min(1.0, f * 4) * min(1.0, (1 - f) * 6 + 0.2)
        pts.append((x, MY + amp * math.sin(f * math.tau * 2.25)))
    bodym = stroke(pts, 2.0, 7.0)
    back.ramp(bodym, ICE[1:], vt(bodym))
    sc = bodym & (((XX.astype(int) + (YY.astype(int) * 2)) % 6) == 0)
    back.paint(sc, ICE[0])
    back.paint(ring(bodym) & ~bodym, hx("10304a"))
    # fins on the upper crests
    fins = M()
    for i, (x, y) in enumerate(pts):
        if i % 9 == 0 and 30 < x < 205 and y < MY - 4:
            fins |= poly([(x - 2, y - 2.5), (x + 2, y - 2.5), (x - 3, y - 7)])
    fins &= ~bodym
    back.ramp(fins, ICE[:4], vt(fins))
    back.paint(ring(fins) & ~fins & ~bodym, hx("10304a"))
    # crystal rim around the track
    rim = rect(40, 17, 212, 29)
    front.ramp(rim, [hx("e8fbff"), hx("a8e4ff"), hx("5aa8d0"), hx("2a6a9a")], vt(rim))
    front.paint(top(rim) & rim, WHITE)
    for x in range(44, 210, 9):
        front.paint(path([(x, 17), (x + 3, 18)]) & rim, ICE[0])
        front.paint(path([(x + 4, 28), (x + 7, 29)]) & rim, ICE[3])
    front.paint(ring(rim) & ~rim, hx("10304a"))
    if rel:
        crust = M()
        rng = random.Random(4)
        for x in range(44, 210, 6):
            h = rng.choice((3, 4, 5))
            crust |= poly([(x, 17), (x + 3, 17), (x + 1, 17 - h)])
            crust |= poly([(x + 2, 29), (x + 5, 29), (x + 4, min(BAND_BOT, 29 + h))])
        crust &= ~rim
        front.ramp(crust, ICE[:4], vt(crust))
        front.paint(ring(crust) & ~crust & ~front.opaque(), hx("10304a"))
        glow.blend(crust, ICE[1], 0.7)
    # the head, facing right, jaw open
    up = poly([(212, 16), (222, 12), (234, 13), (246, 17), (255, 20), (246, 22), (232, 22), (220, 24)])
    lo = poly([(218, 25), (232, 25), (246, 28), (250, 31), (238, 32), (224, 31), (214, 29)])
    neck = ell(214, MY, 6, 8)
    horns = stroke(bez((226, 13), (219, 6), (211, 1)), 3.5, 1) | stroke(bez((234, 13), (232, 6), (225, 1)), 3, 1)
    mane = M()
    for (x, y) in ((214, 16), (210, 20), (210, 27), (214, 31)):
        mane |= poly([(x, y), (x + 4, y + 1), (x - 6, y + (2 if y > MY else -2))])
    head = up | lo | neck
    fillp(front, mane, ICE[1:], inkc=hx("10304a"))
    fillp(front, horns, ICE, inkc=hx("10304a"))
    fillp(front, head, ICE, inkc=hx("10304a"))
    front.paint(ring(up) & lo, hx("10304a"))
    teeth = M()
    for x in range(224, 248, 4):
        teeth |= poly([(x, 22), (x + 2, 22), (x + 1, 24)]) | poly([(x + 2, 25), (x + 4, 25), (x + 3, 23)])
    front.paint(teeth & ~(up & lo), WHITE)
    front.paint(poly([(222, 23), (248, 23), (236, 24)]) & ~teeth, hx("0a2238"))
    eye = poly([(232, 16), (237, 17), (232, 18)])
    front.paint(eye, hx("0a2238"))
    glow.paint(eye, hx("aef4ff"))
    halo(glow, eye, hx("6ad8ff"), 150, 60)
    # the tail tip and Hyorinmaru's crescent on its chain
    ch = chain(front, bez((12, MY + 1), (4, 31), (9, 37)), col=STEEL[1:])
    cres = circ(11, 40, 5.5) & ~circ(14, 38, 4.6)
    fillp(front, cres, STEEL, inkc=INK)
    if rel:
        wing = M()
        for (tx, ty, w) in ((1, 0, 6), (11, 0, 5), (0, 11, 5), (20, 2, 4)):
            wing |= stroke([(30, 17), ((30 + tx) / 2 - 2, (17 + ty) / 2), (tx, ty)], w, 1)
        for (tx, ty, w) in ((0, 44, 5), (12, 45, 4), (0, 33, 4)):
            wing |= stroke([(30, 29), ((30 + tx) / 2, (29 + ty) / 2), (tx, ty)], w, 1)
        wing &= ~rect(LX1 + 1, 0, FW, FH)
        fillp(front, wing, ICE, inkc=hx("10304a"))
        front.paint(path([(30, 17), (6, 3)]) & wing, WHITE)
        halo(glow, wing, hx("bff0ff"), 130, 60)
        flowers = M()
        for (x, y) in ((220, 4), (233, 3), (246, 5)):
            for k in range(4):
                a = math.radians(45 + 90 * k)
                flowers |= rell(x + math.cos(a) * 2.2, y + math.sin(a) * 2.2, 2.6, 1.4, a)
        fillp(front, flowers, ICE, inkc=hx("10304a"))
        glow.blend(flowers, WHITE, 0.8)
        halo(glow, flowers, hx("9ce4ff"), 140, 60)


def d_kenpachi(back, front, glow, rel):
    """A chipped, notched, unsheathed blade; the hilt; belled hair spikes; the eyepatch on the guard.
    Released: torn yellow pressure in the shape of a skull, ragged aura along the blade."""
    rng = random.Random(11)
    blade = rect(40, 15, 228, 31)
    for x in range(44, 228):
        if rng.random() < 0.18:
            d = rng.choice((1, 2, 2, 3))
            blade &= ~poly([(x - 1, 14), (x + rng.choice((1, 2, 3)), 14), (x + 1, 14 + d)])
        if rng.random() < 0.12:
            d = rng.choice((1, 2))
            blade &= ~poly([(x - 1, 32), (x + 2, 32), (x, 32 - d)])
    tip = poly([(228, 15), (240, 16), (250, 20), (252, 24), (244, 28), (236, 31), (228, 31)])
    tip &= ~poly([(244, 15), (248, 19), (252, 15)]) & ~poly([(238, 32), (241, 28), (244, 32)])
    steel = [hx("dfe6ee"), hx("aab4c2"), hx("7e8898"), hx("5a6272"), hx("3c4250")]
    m = blade | tip
    back.ramp(m, steel, vt(m))
    back.paint(top(m) & m, hx("f4f8ff"))
    ham = m & (YY >= TY1 + 2) & (np.abs(YY - (TY1 + 3 + np.round(np.sin(XX / 4.0)))) < 0.6)
    back.paint(ham, hx("ffffff"))
    for _ in range(40):
        x, y = rng.randrange(44, 236), rng.choice((16, 17, 29, 30))
        back.paint(path([(x, y), (x + rng.choice((2, 3)), y + rng.choice((0, 1)))]) & m, steel[3])
    back.paint(ring(m) & ~m, INK)
    if rel:
        back.blend(m & (YY >= 28) & ((XX.astype(int) * 7 % 11) < 3), BLOOD[1], 0.8)
    # hilt and rough guard
    tsuka(front, 16, 30, MY, h=4, wrap=[hx("3a3a40"), hx("26262c"), hx("16161a")], kashira=False)
    gd = tsuba(front, glow, 37, MY, 9, field=IRON[1:], rim=IRON, rough=True)
    if not rel:
        # the hair: spikes fanned behind the hilt, each with a bell
        hair = M()
        bells = []
        for k, deg in enumerate((100, 128, 152, 176, 200, 224, 250, 75, 285)):
            a = math.radians(deg)
            ln = 15 + (k % 3) * 3
            bx, by = 13 + math.cos(a) * ln, MY + math.sin(a) * ln * 1.05
            pa, pb = a + math.pi / 2, a - math.pi / 2
            hair |= poly([(13 + math.cos(pa) * 3, MY + math.sin(pa) * 3), (bx, by), (13 + math.cos(pb) * 3, MY + math.sin(pb) * 3)])
            bells.append((bx, by))
        hair &= ~front.opaque() | ~rect(14, 0, FW, FH)
        fillp(front, hair, BLACKFUR, ink=False)
        front.paint(ring(hair) & ~hair & ~front.opaque(), INK)
        bm = M()
        for (bx, by) in bells:
            bx, by = min(max(bx, 2.5), 41), min(max(by, 2.5), 43)
            b = circ(bx, by, 2.3)
            front.ramp(b, GOLD, lit(bx, by, 2.3))
            front.px(bx, by + 1, INK)
            bm |= b
        front.paint(ring(bm) & ~bm, INK)
        glow.blend(bm, GOLD[0], 0.5)
        # eyepatch on the guard
        p = ell(37, MY, 4.5, 3.6)
        front.ramp(p, [hx("3a3a3a"), hx("1a1a1a"), hx("0a0a0a")], vt(p))
        for k in range(8):
            a = k * math.pi / 4
            front.px(37 + math.cos(a) * 5.5, MY + math.sin(a) * 4.5, hx("d8d8d8"))
        front.paint(ring(p) & ~p & gd, INK)
    else:
        yel = [hx("fffbd0"), hx("fff060"), hx("e8c818"), hx("a88a08"), hx("5a4804")]
        sk = circ(21, 18, 17) & (YY >= 0)
        jaw = poly([(9, 28), (34, 28), (31, 41), (12, 41)])
        skull = sk | jaw
        # torn edges: flame tongues licking outward all round
        for k in range(16):
            a = math.tau * k / 16
            x, y = 21 + math.cos(a) * 15, 21 + math.sin(a) * 17
            skull |= stroke([(x, y), (21 + math.cos(a + 0.25) * 22, 21 + math.sin(a + 0.25) * 23)], 4, 1)
        skull &= rect(0, 0, LX1, FH - 1)
        front.ramp(skull, yel, lit(18, 12, 26))
        front.paint(ring(skull) & ~skull, hx("3a2c02"))
        sockets = ell(14, 18, 4.5, 5) | ell(28, 18, 4.5, 5)
        nose = poly([(20, 24), (23, 24), (21.5, 28)])
        mouth = rect(12, 31, 31, 33)
        front.paint(sockets | nose | mouth, hx("2a1e00"))
        for x in range(13, 31, 3):
            front.paint(rect(x, 31, x + 1, 33), yel[1])
        glow.blend(skull, yel[0], 0.7)
        halo(glow, skull, yel[1], 160, 80)
        aura = M()
        for x in range(44, 226, 5):
            h = 3 + (x * 7 % 4)
            aura |= flame(x, 15, h, 4, lean=-2) & ~blade
            aura |= flame(x + 2, 31, min(h, 3), 4, lean=-2, down=True) & ~blade
        aura &= ~m
        front.ramp(aura, yel[:4], vt(aura))
        glow.blend(aura, yel[1], 0.8)


def d_yamamoto(back, front, glow, rel):
    """Closed: Ryujin Jakka sealed as a burning wooden staff, flame trailing off the end.
    Bankai Zanka no Tachi: a slim charred black blade, embers in its cracks and no flame at all."""
    if not rel:
        staff = rect(30, 17, 222, 29)
        back.ramp(staff, WOOD, vt(staff))
        back.paint(top(staff) & staff, hx("f0bc80"))
        rng = random.Random(3)
        for _ in range(28):
            x, y = rng.randrange(32, 220), rng.choice((17, 18, 28, 29))
            back.paint(path([(x, y), (x + rng.randrange(3, 8), y)]) & staff, WOOD[3])
        for x in (80, 150):
            k = ell(x, 17.5, 3, 1.4) | ell(x + 30, 28.5, 3, 1.4)
            back.paint(k & staff, WOOD[3])
        back.paint(ring(staff) & ~staff, INK)
        ferrule = rect(218, 16, 223, 30)
        front.ramp(ferrule, GOLD, vt(ferrule))
        front.paint(ring(ferrule) & ~ferrule, INK)
        knob = ell(18, MY, 13, 10)
        front.ramp(knob, WOOD, lit(14, 18, 14))
        front.paint(ring(knob) & ~knob, INK)
        # flames: a blaze round the knob, tongues all along the top, a trail flaring off the right
        f = M()
        for (x, h, w, lean) in ((6, 20, 8, -3), (14, 23, 9, 1), (24, 22, 9, 4), (33, 16, 7, 6), (2, 12, 6, -4)):
            f |= flame(x, 16, h, w, lean)
        fire_fill(front, f & ~knob, 16, 22)
        tongues = M()
        for x in range(36, 216, 6):
            h = 3 + ((x * 13) % 4)
            tongues |= flame(x, 17, h, 4.5, lean=-1.5)
        under = mirror_y(tongues, 2 * MY) & rect(0, MY, FW - 1, BAND_BOT) & ~staff
        tongues &= ~staff
        fire_fill(front, tongues, 17, 6)
        fire_fill(front, under, 29, 6, down=True)
        tongues |= under
        # the trail: one great flame lying on its side, licking up and back, its tip off the right edge
        trail = ell(229, MY, 8, 8) | poly([(229, MY - 8), (246, MY - 4), (255, MY - 1), (255, MY + 2), (246, MY + 5), (229, MY + 8)])
        for (bx, by, tx_, ty_, w) in ((226, MY - 6, 238, 2, 6), (232, MY - 6, 252, 6, 6), (238, MY - 3, 255, MY - 9, 5),
                                      (228, MY + 6, 242, 42, 5), (236, MY + 5, 255, 36, 5)):
            trail |= stroke(bez((bx, by), ((bx + tx_) / 2 + 4, (by + ty_) / 2), (tx_, ty_)), w, 1)
        trail &= rect(223, 0, FW - 1, FH - 1)
        front.ramp(trail, FIRE, np.clip(np.sqrt(((XX - 228) / 26) ** 2 + ((YY - MY) / 18) ** 2) * 1.3, 0, 1))
        front.paint(ring(trail) & ~trail & ~front.opaque(), hx("5a0a04"))
        allf = f | tongues | trail
        halo(glow, allf, FIRE[2], 110, 50)
        glow.blend(allf & (YY > 8), FIRE[1], 0.35)
    else:
        bl = rect(44, 18, 232, 28)
        tip = poly([(232, 18), (244, 19), (255, 23), (246, 26), (232, 28)])
        m = bl | tip
        back.ramp(m, CHAR, vt(m))
        back.paint(top(m) & m, hx("7a6a62"))
        back.paint(bot(m) & m, hx("2a1a10"))
        rng = random.Random(5)
        cr = M()
        for _ in range(26):
            x, y = rng.randrange(46, 240), rng.choice((18, 19, 27, 28))
            cr |= path([(x, y), (x + 2, y + (1 if y < MY else -1)), (x + 4, y)])
        cr &= m & ~track_mask()
        back.paint(cr, EMBER)
        glow.blend(cr, hx("ffb060"), 1.0)
        back.paint(ring(m) & ~m, INK)
        tsuka(front, 10, 30, MY, h=4, wrap=[hx("2a2220"), hx("1a1412"), hx("0e0a08")], kashira=False)
        g = rect(32, 14, 39, 32)
        front.ramp(g, CHAR, vt(g))
        front.paint(ring(g) & ~g, INK)
        front.paint(rect(35, 16, 36, 30) & g, hx("3a1a0a"))
        glow.blend(path([(35, 16), (36, 30)]), EMBER, 0.8)
        k = ell(8, MY, 2.6, 5)
        front.ramp(k, CHAR, vt(k))
        front.paint(ring(k) & ~k & ~front.opaque(), INK)
        halo(glow, m, EMBER, 60)


def d_jidanbo(back, front, glow, rel):
    """Two giant axes crossed at the left, an iron-banded haft, the West Gate at the right."""
    haft = rect(40, 15, 214, 31)
    back.ramp(haft, WOOD, vt(haft))
    back.paint(top(haft) & haft, hx("f0bc80"))
    for x in range(52, 212, 26):
        b = rect(x, 14, x + 4, 32)
        back.ramp(b, IRON, vt(b))
        back.paint(rect(x + 1, 15, x + 1, 15) | rect(x + 3, 31, x + 3, 31), IRON[0])
        back.paint(ring(b) & ~b, INK)
    back.paint(ring(haft) & ~haft & ~back.opaque(), INK)
    hafts = stroke([(41, 44), (7, 3)], 4) | stroke([(3, 44), (37, 3)], 4)
    fillp(front, hafts, WOOD)
    head1 = poly([(11, 0), (2, 0), (0, 9), (3, 17), (12, 13), (14, 5)])
    head2 = mirror_x(head1, 44)
    for hm in (head1, head2):
        fillp(front, hm, STEEL)
        front.paint(lef(hm) & hm if hm is head1 else (hm & ~shift(hm, -1, 0)), WHITE)
    w = rect(18, 20, 26, 26)
    front.ramp(w, IRON, vt(w))
    front.paint(ring(w) & ~w, INK)
    # the West Gate: roof with upturned eaves, two pillars, the crossbeam
    pil = rect(219, 13, 223, 44) | rect(243, 13, 247, 44)
    fillp(front, pil, [hx("f4eee4"), hx("dcd4c4"), hx("b4aa96"), hx("847a68")])
    beam = rect(215, 17, 251, 19)
    fillp(front, beam, LACQ)
    roof = poly([(210, 7), (216, 10), (250, 10), (255, 7), (253, 12), (213, 12)]) | rect(222, 4, 244, 9)
    fillp(front, roof, [hx("6a6a78"), hx("4a4a58"), hx("2e2e3a"), hx("1a1a22")])
    for x in range(224, 244, 3):
        front.paint(rect(x, 5, x, 9), hx("22222c"))
    front.paint(rect(231, 12, 235, 16), GOLD[2])
    front.paint(ring(rect(231, 12, 235, 16)) & ~front.opaque(), INK)


# ============================================================================= Arrancar
def d_arrancar(back, front, glow, rel):
    """Generic Arrancar: a torn bone plaque with a Hollow hole, bone casing, a mask-shard point."""
    bone_casing(back, 42, 214, 16, 30)
    plq = rect(4, 9, 42, 37)
    rng = random.Random(3)
    for x in range(4, 43):
        if rng.random() < 0.45:
            plq[9:9 + rng.choice((1, 2)), x] = False
        if rng.random() < 0.45:
            plq[37 - rng.choice((0, 1)):38, x] = False
    fillp(front, plq, BONE)
    _, h = hollow_hole(front, 23, MY, 9, 4.5)
    front.erase(h & ~ring(plq))
    tipm = poly([(214, 17), (232, 18), (252, MY), (232, 28), (214, 29)])
    fillp(front, tipm, BONE)


def d_grimmjow(back, front, glow, rel):
    """Closed: his jawbone fragment, claw rakes torn through the frame, a panther paw with hooked talons.
    Pantera: a panther head with ears and mane, swept forearm blades off the right."""
    body = bone_casing(back, 42, 212, 15, 31, seed=6)
    acc = hx("4ad8ff")
    # three claw rakes through the frame
    rakes = M()
    for x in (118, 127, 136):
        rakes |= stroke([(x + 6, 11), (x - 6, BAND_BOT)], 2.2)
    cut = rakes & body & ~dil(track_mask())
    back.erase(cut)
    back.paint(ring(cut) & body & ~cut, hx("1a5a78"))
    glow.blend(ring(cut) & body, acc, 0.9)
    if not rel:
        jaw = poly([(46, 12), (34, 8), (18, 9), (8, 14), (4, 22), (7, 31), (16, 38), (30, 40), (44, 36), (40, 30), (26, 32),
                    (16, 27), (15, 19), (24, 15), (40, 17)])
        fillp(front, jaw, BONE)
        teeth = M()
        for i, x in enumerate(range(20, 42, 4)):
            teeth |= poly([(x, 16), (x + 3, 16.5), (x + 1.5, 21 + (i % 2))])
            teeth |= poly([(x - 1, 31), (x + 2, 30.5), (x + 0.5, 26 - (i % 2))])
        teeth &= ~jaw
        fillp(front, teeth, [WHITE, BONE[1], BONE[3]])
        for x in (10, 13):
            front.paint(rect(x, 16, x, 24) & jaw, mixc(acc, INK, 0.2))
        glow.blend(rect(10, 16, 10, 24) | rect(13, 16, 13, 24), acc, 0.8)
        palm = ell(220, MY, 8, 9)
        fillp(front, palm, [hx("3a5a7a"), hx("26405c"), hx("182c42"), hx("0e1a2a")])
        talons = M()
        for p in ((bez((222, 16), (238, 6), (250, 14))), bez((226, MY), (244, 19), (255, 27)), bez((222, 30), (238, 40), (248, 42))):
            talons |= stroke(p, 4, 1)
        talons &= ~palm
        fillp(front, talons, [WHITE, BONE[1], BONE[3], BONE[4]])
    else:
        head = ell(24, 22, 13, 11)
        snout = poly([(16, 17), (2, 22), (4, 28), (16, 30)])
        ears = poly([(18, 13), (24, 0), (30, 12)]) | poly([(28, 13), (38, 2), (40, 15)])
        hd = head | snout | ears
        fillp(front, hd, [hx("e8f8ff"), hx("b8e0f0"), hx("7ab4cc"), hx("3a6a84"), hx("1a3a4e")])
        front.paint(poly([(22, 3), (24, 10), (27, 10)]) & ears, hx("1a3a4e"))
        fangs = poly([(6, 27), (8, 27), (7, 33)]) | poly([(12, 28), (14, 28), (13, 34)])
        fillp(front, fangs, [WHITE, BONE[2]])
        eye = poly([(14, 20), (20, 19), (18, 22)])
        front.paint(eye, INK)
        glow.paint(eye, acc)
        halo(glow, eye, acc, 160, 60)
        jawf = poly([(26, 24), (38, 22), (36, 30), (26, 30)])
        fillp(front, jawf, BONE)
        mane = M()
        for k, y in enumerate((11, 13, 15)):
            mane |= stroke(bez((34, y + 2), (60, y - 2 + k), (90 - k * 10, y + 1)), 4 - k, 1)
        mane &= ~body
        fillp(front, mane, [hx("bff0ff"), hx("6ad0f0"), hx("2a90c0"), hx("145a80")])
        blades = M()
        for (a, b, c) in (((212, 16), (232, 8), (254, 2)), ((214, MY), (236, 21), (255, 21)), ((212, 30), (232, 38), (254, 44))):
            blades |= stroke(bez(a, b, c), 6, 1)
        fillp(front, blades, STEEL)
        front.paint(top(blades) & blades, WHITE)
        glow.blend(ring(blades) & ~front.opaque(), acc, 0.6)


def d_nnoitra(back, front, glow, rel):
    """Closed: Santa Teresa's crescent head on its chain, the tall crescent helmet and eyepatch, the numeral 5.
    Santa Teresa: six arms fanning six sickles, the horn grown."""
    bone_casing(back, 42, 212, 17, 29, seed=5)
    chain(front, [(44, 31)] + [(x, 31 + 2.5 * math.sin(math.pi * (x - 44) / 168)) for x in range(50, 212, 6)] + [(212, 31)])
    plq = rect(26, 15, 44, 31)
    fillp(front, plq, BONE)
    gothic_numeral(front, "5", 29, 16, BONE[4])
    hornw = 7 if rel else 5
    horn = stroke(bez((32, 14), (10, 16), (6, 4), (24, 0)), hornw, 1)
    horn &= rect(0, 0, LX1, FH - 1)
    fillp(front, horn, BONE)
    patch = ell(14, 25, 5, 4.2)
    fillp(front, patch, [hx("3a3a40"), hx("1a1a1e"), hx("0a0a0c")])
    front.paint(path([(9, 22), (2, 18)]) | path([(19, 23), (26, 20)]), hx("16161a"))
    yel = [hx("fffbe0"), hx("f4e08a"), hx("d0b040"), hx("9a7a1c"), hx("54400c")]
    shaft = rect(212, MY - 1, 220, MY + 1)
    fillp(front, shaft, IRON)
    if not rel:
        moon = circ(232, MY, 22) & ~circ(243, MY, 19.5) & rect(214, 0, FW - 1, FH - 1)
        fillp(front, moon, yel, t=lit(222, 10, 22))
        front.paint(ring(circ(243, MY, 19.5)) & moon, hx("fffff4"))
        m2 = circ(244, MY, 9) & ~circ(250, MY, 8)
        fillp(front, m2, yel, t=lit(240, 16, 9))
        glow.blend(ring(circ(243, MY, 19.5)) & moon, WHITE, 0.6)
    else:
        sick = M()
        for (ex, ey, sx) in ((216, 6, -1), (232, 3, 1), (250, 8, 1), (216, 40, -1), (232, 43, 1), (250, 38, 1)):
            arm = stroke(bez((216, MY + (-3 if ey < MY else 3)), (ex - 6, (MY + ey) / 2), (ex, ey)), 2.4, 1.6)
            fillp(front, arm, [hx("4a4a58"), hx("2e2e38"), hx("1c1c24")])
            up = ey < MY
            c = (circ(ex + 3, ey + (2 if up else -2), 5.5) & ~circ(ex + 5, ey + (4 if up else -4), 5))
            sick |= c
        sick &= rect(212, 0, FW - 1, FH - 1)
        fillp(front, sick, yel)
        glow.blend(top(sick) & sick, WHITE, 0.8)
        halo(glow, sick, yel[1], 110)


def d_ulquiorra(back, front, glow, rel):
    """Closed: the horned half-helmet, green tear lines running down past the frame, a slim lance point.
    Murcielago / Segunda Etapa: great black bat wings at both ends, long horns, the tail."""
    green = hx("2fa050")
    top_b = rect(42, 16, 212, 19)
    back.ramp(top_b, BONE[1:], vt(top_b))
    low_b = rect(42, 27, 212, 30)
    back.ramp(low_b, VOID, vt(low_b))
    mid = rect(42, 20, 212, 26)
    back.paint(mid, VOID[2])
    allb = top_b | low_b | mid
    back.paint(rect(42, 19, 212, 19), green)
    back.paint(ring(allb) & ~allb, INK)
    if rel:
        wl = bat_wing(front, (30, MY), [(26, 0), (12, 0), (0, 4), (0, 22), (2, 40), (14, 45)])
        wr = bat_wing(front, (212, MY), [(224, 0), (240, 0), (255, 6), (255, 24), (252, 40)])
        wing = wl | wr
        tail = stroke(bez((214, 30), (226, 44), (240, 36), (255, 44)), 3, 1)
        fillp(front, tail & ~wing, [hx("2a2a34"), hx("1a1a22"), hx("08080c")])
        glow.blend(ring(wing) & ~front.opaque(), green, 0.7)
    s = 0.72 if rel else 1.0
    cx = 23
    helm = ell(cx, MY - 8 * s, 18 * s, 10 * s) & (YY <= MY - 4 * s) & (XX >= cx - 19 * s)
    hornw = 6 if rel else 4
    horn = stroke(bez((cx - 9 * s, MY - 14 * s), (cx - 17 * s, MY - 19 * s), (cx - 20 * s, MY - 23)), hornw, 1)
    if rel:
        horn |= stroke(bez((cx + 7, MY - 11), (cx + 13, MY - 18), (cx + 17, 0)), hornw, 1)
    h = helm | horn
    fillp(front, h, BONE)
    face = ell(cx, MY + 3 * s, 12 * s, 9 * s) & (YY >= MY - 3 * s)
    fillp(front, face, [hx("f8f8f2"), hx("e8e6dc"), hx("ccc8bc"), hx("a8a498")])
    front.paint(bot(helm) & helm, BONE[4])
    ex = 7 * s
    eyes = poly([(cx - ex - 3, MY - 1), (cx - ex + 3, MY), (cx - ex + 2, MY + 2)]) | poly([(cx + ex + 3, MY - 1), (cx + ex - 3, MY), (cx + ex - 2, MY + 2)])
    front.paint(eyes, INK)
    glow.paint(eyes, hx("60ff90"))
    tx0, tx1 = int(round(cx - ex)), int(round(cx + ex))
    tears = rect(tx0, MY + 2, tx0, 44) | rect(tx1, MY + 2, tx1, 44)
    front.paint(tears, green)
    front.paint(rect(tx0 - 1, 42, tx0 + 1, 44) | rect(tx1 - 1, 42, tx1 + 1, 44), green)
    front.paint(ring(tears & ~face) & ~front.opaque(), INK)
    glow.blend(tears, hx("60ff90"), 0.7)
    drips = M()
    for x in (70, 104, 150, 186):
        drips |= rect(x, 31, x, BAND_BOT - 1) | rect(x - 1, BAND_BOT - 1, x + 1, BAND_BOT)
    front.paint(drips, green)
    glow.blend(drips, hx("60ff90"), 0.5)
    if not rel:
        lance = poly([(212, 18), (230, 20), (255, MY), (230, 26), (212, 28)])
        fillp(front, lance, [hx("e8ffe8"), hx("9ae8a8"), hx("3aa058"), hx("1a5a2c")])
        glow.blend(lance & (XX > 236), hx("a0ffb0"), 0.6)


def d_starrk(back, front, glow, rel):
    """Closed: Lilynette's horned half-mask, a fur-fringed casing, a wolf asleep at the right end.
    Los Lobos: twin pistols at both ends, spirit wolves leaping round the bar."""
    grey = [hx("eef2f8"), hx("c8d0dc"), hx("98a4b8"), hx("6a7690"), hx("3e4860")]
    body = bone_casing(back, 42, 212, 18 if rel else 16, 28 if rel else 30, seed=1, pal=grey)
    tufts = M()
    for x in range(44, 210, 5):
        if not rel:
            tufts |= poly([(x, 30), (x + 5, 30), (x + 1, 33 + (x // 5) % 2)])
    tufts &= ~body
    fillp(back, tufts, grey[1:])
    if not rel:
        mask = ell(22, 25, 15, 15) & (XX <= 24 + (YY.astype(int) % 3))
        horn = stroke(bez((14, 13), (8, 5), (4, 0)), 5, 1)
        mk = mask | horn
        fillp(front, mk, BONE)
        sock = ell(14, 24, 4, 3.5)
        front.paint(sock, INK)
        glow.paint(sock & ero(sock), hx("a8c8f0"))
        jaw = rect(8, 33, 24, 35)
        for x in range(9, 24, 3):
            front.paint(rect(x, 33, x + 1, 35) & mask, INK)
        wolf = ell(234, 28, 18, 9) | circ(220, 22, 7)
        ears = poly([(214, 18), (216, 10), (220, 16)]) | poly([(220, 16), (224, 9), (226, 17)])
        tail = stroke(bez((252, 28), (252, 38), (232, 38), (218, 33)), 5, 2)
        w = wolf | ears | tail
        fillp(front, w, grey)
        front.paint(ring(tail) & wolf, INK)
        front.paint(path([(216, 22), (219, 23)]), INK)
        front.paint(rect(212, 25, 213, 26), INK)
    else:
        guns = M()
        for side in (0, 1):
            def X(x):
                return x if side == 1 else FW - 1 - x
            barrel = poly([(X(222), 16), (X(255), 16), (X(255), 22), (X(222), 22)])
            frame = poly([(X(211), 14), (X(230), 14), (X(230), 27), (X(211), 27)])
            grip = poly([(X(215), 27), (X(226), 27), (X(230), 41), (X(219), 43)])
            g = barrel | frame | grip
            fillp(front, g, STEEL)
            front.paint(rect(min(X(224), X(253)), 19, max(X(224), X(253)), 19), STEEL[4])
            cuff = M()
            for k in range(5):
                cuff |= circ(X(222 + (k % 2)), 28 + k * 3, 3.2)
            fillp(front, cuff & ~barrel, grey)
            mz = circ(X(255), 19, 3)
            glow.paint(mz & ~g, hx("bfe0ff"))
            halo(glow, mz, hx("8ab8ff"), 150, 70)
            guns |= g | cuff
        wolves = M()
        for (x, y, flip) in ((64, 14.5, 1), (106, 14.5, 1), (150, 14.5, 1), (192, 14.5, 1), (84, 31.5, 1), (128, 31.5, 1), (172, 31.5, 1)):
            hd = ell(x, y, 5.5, 3.4) | poly([(x + 3 * flip, y - 2.5), (x + 13 * flip, y), (x + 12 * flip, y + 1.5), (x + 3 * flip, y + 3)])
            hd |= poly([(x - 4 * flip, y - 2), (x - 3 * flip, y - 4.5), (x + 0 * flip, y - 2.5)])
            hd |= poly([(x - 5 * flip, y - 2), (x - 14 * flip, y - 1), (x - 5 * flip, y + 2.5)])
            wolves |= hd
        wolves &= ~body
        spirit = [hx("e8f2ff"), hx("8ab0e8"), hx("4a70b8"), hx("24407a"), hx("142450")]
        fillp(front, wolves, spirit, inkc=hx("0a1430"))
        for (x, y) in ((64, 14), (106, 14), (150, 14), (192, 14), (84, 31), (128, 31), (172, 31)):
            front.px(x + 3, y - 1, WHITE)
            front.px(x + 3, y, hx("ff4a4a"))
        glow.blend(wolves, hx("d8e8ff"), 0.6)
        halo(glow, wolves, hx("8ab8ff"), 100)


def d_dordoni(back, front, glow, rel):
    """Closed: a whirlwind spiral at the left, wind streaks streaming off the right.
    Giralda: bird legs gripping the bar from above, twin tornadoes spinning under both ends."""
    pb = [mixc(c, hx("8a8478"), 0.3) for c in BONE]
    body = bone_casing(back, 42, 212, 16, 30, seed=3, pal=pb)
    for pts in ([(60, 16), (64, 18)], [(140, 30), (144, 28)], [(180, 16), (178, 18)]):
        back.paint(path(pts), INK)
    wind = [hx("f4fff2"), hx("c8f4c0"), hx("7ee088"), hx("3a9a4a"), hx("1a5a24")]
    if not rel:
        sp = M()
        for ph in (0, math.pi):
            pts = []
            for i in range(80):
                th = i / 79 * 3.2 * math.pi
                r = 2 + th * 1.75
                pts.append((22 + r * math.cos(th + ph), MY + r * math.sin(th + ph) * 1.05))
            sp |= stroke(pts, 2, 4)
        sp &= rect(0, 0, LX1, FH - 1)
        fillp(front, sp, wind)
        glow.blend(sp, wind[1], 0.4)
        streaks = M()
        for (a, b, c, w) in (((212, 16), (232, 10), (255, 12), 4), ((213, MY), (234, 21), (255, 25), 5), ((212, 30), (230, 36), (250, 34), 4)):
            streaks |= stroke(bez(a, b, c), w, 1)
        fillp(front, streaks, wind)
    else:
        torn = M()
        for cx in (22, 232):
            for k in range(7):
                y = 27 + k * 2.6
                w = 17 - k * 2.2
                torn |= ell(cx + math.sin(k * 1.3) * 2, y, max(2, w), 1.6)
        fillp(front, torn, wind)
        for cx in (22, 232):
            for k in range(7):
                y = 27 + k * 2.6
                front.paint(path([(cx - 14 + k * 2, y), (cx + 4 - k, y + 1)]) & torn, wind[3])
        glow.blend(torn, wind[1], 0.45)
        legs = M()
        for lx in (24, 230):
            legs |= stroke([(lx + 3, 0), (lx, 11)], 6, 4)
            legs |= ell(lx, 11, 3.5, 3)
            for (tx, ty, cx_) in ((lx - 12, 19, lx - 10), (lx - 3, 21, lx - 2), (lx + 8, 20, lx + 8), (lx + 4, 4, lx + 8)):
                legs |= stroke(bez((lx, 11), (cx_, 12 if ty > 11 else 6), (tx, ty)), 3.2, 1)
        fillp(front, legs, [hx("f8e090"), hx("e0b040"), hx("a87820"), hx("5a3a0a")])
        front.paint(path([(24 + 3, 1), (24, 9)]) | path([(233, 1), (230, 9)]), hx("a87820"))


def d_cirucci(back, front, glow, rel):
    """Closed: a bladed chakram at the left on its whip, a lace frill at the right.
    Golondrina: great wings of blade feathers at both ends, the swallow's forked tail."""
    pb = [mixc(c, hx("8a8478"), 0.3) for c in BONE]
    bone_casing(back, 42, 212, 16, 30, seed=2, pal=pb)
    vio = [hx("f6ecff"), hx("dcb8fa"), hx("b07ae8"), hx("7434b4"), hx("3a1260")]
    if not rel:
        ringm = circ(22, MY, 13) & ~circ(22, MY, 7)
        teeth = M()
        for k in range(8):
            a = k * math.tau / 8
            teeth |= poly([(22 + math.cos(a) * 11, MY + math.sin(a) * 11), (22 + math.cos(a + 0.5) * 11, MY + math.sin(a + 0.5) * 11),
                           (22 + math.cos(a - 0.15) * 21, MY + math.sin(a - 0.15) * 21)])
        teeth &= rect(0, 0, LX1, FH - 1)
        fillp(front, teeth | ringm, STEEL)
        front.paint(ring(ringm) & ~ringm & ~(teeth | ringm), INK)
        inner = circ(22, MY, 6.5)
        front.paint(ring(inner) & ~inner & ringm, vio[3])
        whip = stroke([(34, 13)] + [(x, 13 + math.sin(x / 6.0)) for x in range(40, 208, 4)], 1.6)
        front.paint(whip & ~back.opaque(), vio[3])
        front.paint(ring(whip) & ~whip & ~front.opaque() & ~back.opaque(), INK)
        # a lace fan: a half disc of pleats, scalloped at the rim
        frill = ell(213, MY, 30, 22) & (XX >= 213)
        for k in range(9):
            a = math.radians(-80 + 20 * k)
            frill &= ~circ(213 + math.cos(a) * 32, MY + math.sin(a) * 24, 3.6)
        frill &= rect(212, 0, FW - 1, FH - 1)
        pleat = ((np.degrees(np.arctan2(YY - MY, XX - 213)) + 90) // 20).astype(int) % 2
        front.ramp(frill, vio[:4], np.clip(0.15 + pleat * 0.5 + np.sqrt((XX - 213) ** 2 + (YY - MY) ** 2) / 60, 0, 1))
        front.paint(ring(frill) & ~frill, INK)
        for k in range(9):
            a = math.radians(-80 + 20 * k)
            front.paint(path([(214, MY), (213 + math.cos(a) * 26, MY + math.sin(a) * 19)]) & frill, vio[4])
        lace = frill & ~ero(frill) & ((XX.astype(int) + YY.astype(int)) % 2 == 0)
        front.paint(lace, vio[0])
        bow = rect(210, 19, 216, 27)
        fillp(front, bow, vio)
    else:
        feathers = M()
        for side in (0, 1):
            rx, ry = (34, MY) if side == 0 else (222, MY)
            for deg, ln in ((200, 32), (215, 34), (230, 32), (245, 28), (260, 22), (150, 26), (135, 22), (120, 18)):
                a = math.radians(deg if side == 0 else 180 - deg)
                f = stroke([(rx, ry), (rx + math.cos(a) * ln, ry + math.sin(a) * ln * 0.9)], 4.5, 1)
                feathers |= f
        feathers &= ~rect(COL0, 0, COL1, FH - 1) | rect(COL0, 11, COL1, BAND_BOT)
        fillp(front, feathers, [hx("ffffff"), vio[0], vio[1], vio[2], vio[3]])
        for side in (0, 1):
            rx = 34 if side == 0 else 222
            for deg in (200, 215, 230, 245, 260, 150, 135, 120):
                a = math.radians(deg if side == 0 else 180 - deg)
                front.paint(path([(rx, MY), (rx + math.cos(a) * 18, MY + math.sin(a) * 16)]) & feathers, vio[3])
        glow.blend(ring(feathers) & ~front.opaque(), vio[1], 0.7)


def d_gantenbainne(back, front, glow, rel):
    """Closed: armadillo bands humped along the bar, a plated fist at the left, a tapering banded tail.
    Dragra: a horned dragon head, a spike on every band, the tail ends in a spiked club."""
    arm = [hx("ffe0c0"), hx("f0a868"), hx("c86a2a"), hx("8a3a10"), hx("4a1a06")]
    pb = [mixc(c, hx("c86a2a"), 0.25) for c in BONE]
    bone_casing(back, 42, 212, 16, 30, seed=7, pal=pb, seams=False)
    humps = M()
    for x in range(42, 212, 12):
        h = ell(x + 6, 17, 7, 5) & (YY <= 17)
        h |= ell(x + 6, 29, 7, 4.5) & (YY >= 29)
        fillp(front, h, arm, t=vt(h))
        humps |= h
    if rel:
        sp = M()
        for x in range(42, 212, 12):
            sp |= poly([(x + 4, 13), (x + 8, 13), (x + 6, 11)])
            sp |= poly([(x + 4, 33), (x + 8, 33), (x + 6, BAND_BOT)])
        fillp(front, sp & ~humps, BONE)
    if not rel:
        fist = ell(22, MY, 16, 13)
        fillp(front, fist, arm, t=lit(16, 14, 18))
        for y in (14, 20, 26, 32):
            k = ell(8, y, 3.5, 2.6)
            fillp(front, k, BONE)
        for y in (17, 23, 29):
            front.paint(path([(12, y), (30, y)]) & fist, arm[4])
        tailx = list(range(212, 254, 6))
        for i, x in enumerate(tailx):
            r = 9 - i * 1.1
            seg = ell(x + 3, MY, 4, max(2, r)) & (XX >= x)
            fillp(front, seg, arm, t=vt(seg))
    else:
        head = poly([(44, 14), (30, 12), (14, 15), (2, 21), (0, 26), (10, 30), (26, 33), (44, 32)])
        crest = poly([(26, 13), (34, 0), (44, 2), (40, 14)]) | poly([(14, 15), (16, 4), (26, 13)])
        hd = head | crest
        fillp(front, hd, arm, t=lit(16, 10, 26))
        front.paint(path([(2, 26), (24, 26)]) & head, INK)
        teeth = M()
        for x in range(4, 24, 4):
            teeth |= poly([(x, 26), (x + 2, 26), (x + 1, 28)])
        front.paint(teeth & head, WHITE)
        eye = poly([(14, 19), (20, 19), (18, 21)])
        front.paint(eye, INK)
        glow.paint(eye, hx("ffb060"))
        halo(glow, eye, hx("ff8a3a"), 150)
        tail = stroke([(212, MY), (230, MY + 2), (244, MY)], 7, 4)
        club = circ(247, MY, 6)
        spk = M()
        for k in range(6):
            a = k * math.tau / 6
            spk |= poly([(247 + math.cos(a - 0.4) * 5, MY + math.sin(a - 0.4) * 5), (247 + math.cos(a) * 9.5, MY + math.sin(a) * 9.5),
                         (247 + math.cos(a + 0.4) * 5, MY + math.sin(a + 0.4) * 5)])
        fillp(front, tail | club | spk, arm)


# ============================================================================= Hollows
def jaw_teeth(back, front, glow, x0, x1, bands=True):
    """The family's toothed jaw clamped on the track (generic Hollows keep it)."""
    mouth = rect(x0, 14, x1, 32)
    back.ramp(mouth, [hx("3a0c12"), hx("24070b"), hx("140306"), hx("0c0204")], np.abs(vt(mouth) - 0.5) * -2 + 1)
    up, lo = M(), M()
    for x in range(x0, x1 + 1):
        bump = int(round(1.6 * max(0.0, math.cos(math.tau * ((x - x0) % 11) / 11.0)) ** 0.6))
        up[13 - bump:17, x] = True
        lo[29:33 + bump, x] = True
    lo &= rect(0, 0, FW - 1, BAND_BOT)
    tu, tl = M(), M()
    for i, x in enumerate(range(x0 + 6, x1 - 5, 6)):
        tip = 19 + (i % 2)
        tu |= poly([(x, 17), (x + 4, 17), (x + 2, tip)])
        tl |= poly([(x + 3, 28), (x + 7, 28), (x + 5, 27 - (i % 2) - 1)])
    fillp(front, tu | tl, [hx("fffef6"), hx("f0e8d2"), hx("d0c4a4")])
    fillp(front, up, BONE, t=vt(up))
    fillp(front, lo, BONE[1:], t=vt(lo))
    glow.blend(rect(x0 + 4, 17, x1, TY - 1) | rect(x0 + 4, TY1 + 1, x1, 28), hx("ff2030"), 0.35)
    return up | lo


def d_hollow_small(back, front, glow, rel):
    """Generic Hollow: the toothed jaw, a small mask, a Hollow hole at the right."""
    jaw_teeth(back, front, glow, 34, 214)
    face = ell(20, MY, 13, 15)
    fillp(front, face, BONE, t=lit(14, 14, 18))
    for x in (14, 26):
        front.paint(rect(x, 9, x + 1, 15) & face, BLOOD[1])
    eyes = poly([(10, 18), (17, 19), (16, 22), (11, 21)]) | poly([(30, 18), (23, 19), (24, 22), (29, 21)])
    front.paint(eyes, INK)
    mouth = rect(12, 28, 28, 31) & face
    front.paint(mouth, INK)
    for x in range(13, 28, 2):
        front.paint(rect(x, 28, x, 29) & face, BONE[1])
    eye_glow(glow, eyes)
    hollow_hole(front, 228, MY, 12, 5)


def d_pit_champion(back, front, glow, rel):
    """The Proving Pit's champion: a bronze gong at the left, chains crossed over the bar, a spiked iron shackle."""
    jaw_teeth(back, front, glow, 40, 210)
    gong = circ(22, MY, 19)
    front.ramp(gong, BRONZE, lit(18, 18, 20))
    for r in (14, 9):
        front.paint(ring(circ(22, MY, r)) & gong & ~circ(22, MY, r), BRONZE[3])
    boss = circ(22, MY, 4)
    front.ramp(boss, BRONZE[:3], lit(21, 22, 4))
    front.paint(ring(gong) & ~gong, INK)
    glow.blend(rect(14, 12, 18, 13) & gong, hx("fff0c0"), 0.9)
    for (a, b) in (((60, 12), (84, 34)), ((84, 12), (60, 34)), ((172, 12), (196, 34)), ((196, 12), (172, 34))):
        chain(front, [a, b], col=IRON)
    sh = circ(232, MY, 14) & ~circ(232, MY, 8)
    spk = M()
    for k in range(10):
        a = k * math.tau / 10
        spk |= poly([(232 + math.cos(a - 0.22) * 13, MY + math.sin(a - 0.22) * 13), (232 + math.cos(a) * 20, MY + math.sin(a) * 20),
                     (232 + math.cos(a + 0.22) * 13, MY + math.sin(a + 0.22) * 13)])
    spk &= rect(RX0, 0, FW - 1, FH - 1)
    fillp(front, spk, IRON)
    fillp(front, sh, IRON, t=lit(226, 16, 14))
    chain(front, [(246, 30), (252, 40), (250, 45)], col=IRON)


def d_harribel(back, front, glow, rel):
    """A shark: the jawed head mask at the left, a dorsal fin cutting above the bar, a pectoral fin below,
    the crescent tail fin at the right."""
    sk = [hx("bff4f0"), hx("6ad0c8"), hx("23a39c"), hx("126a66"), hx("083a38")]
    belly = [hx("ffffff"), hx("f0ece0"), hx("d4ccb8"), hx("a89e88")]
    up = poly([(40, 13), (214, 17), (214, MY), (40, MY)])
    lo = poly([(40, MY), (214, MY), (214, 29), (40, 33)])
    back.ramp(up, sk, vt(up))
    back.ramp(lo, belly, vt(lo))
    back.paint(top(up) & up, sk[0])
    back.paint(ring(up | lo) & ~(up | lo), INK)
    fin = poly([(102, 15), (128, 16), (110, 11)]) & ~up
    fillp(front, fin, sk)
    pec = poly([(70, 31), (88, 30), (64, BAND_BOT)]) & ~lo
    fillp(front, pec, sk)
    for x in (60, 68, 76):
        back.paint(path([(x, 16), (x - 2, 20)]) & up, sk[4])
    tail = stroke(bez((212, MY), (230, 16), (248, 2)), 10, 1) | stroke(bez((212, MY), (228, 30), (242, 43)), 8, 1)
    tail |= ell(214, MY, 5, 6)
    fillp(front, tail, sk)
    head = poly([(46, 13), (32, 10), (16, 12), (5, 17), (0, 22), (3, 27), (12, 33), (28, 36), (46, 33)])
    fillp(front, head, sk, t=vt(head))
    mask = poly([(44, 12), (30, 9), (14, 11), (4, 16), (0, 22), (22, 22), (44, 20)])
    fillp(front, mask, BONE)
    mouth = poly([(0, 22), (28, 21), (30, 25), (4, 28)])
    front.paint(mouth, hx("2a0a0c"))
    teeth = M()
    for x in range(3, 28, 3):
        teeth |= poly([(x, 22), (x + 2, 22), (x + 1, 25)]) | poly([(x + 1, 27), (x + 3, 26.5), (x + 2, 24)])
    front.paint(teeth & mouth, WHITE)
    for x in (34, 37, 40):
        front.paint(rect(x, 24, x, 30) & head, sk[3])
    eye = circ(24, 16, 1.6)
    front.paint(eye, INK)
    eye_glow(glow, eye, core=hx("3ce0d0"))


def d_baraggan(back, front, glow, rel):
    """The skeleton king: a crowned skull at the left, ribs gripping the bar, Respira's miasma billowing off the right."""
    pur = [hx("7a5a9a"), hx("4a3062"), hx("2e1a40"), hx("1a0e26")]
    core = casing(back, 42, 212, 18, 28, pur, hi=hx("a080c0"), lo=hx("120818"))
    ribs = M()
    for x in range(52, 210, 9):
        ribs |= stroke(bez((x, 18), (x - 2, 13), (x - 6, 11.5)), 2.6, 1.2)
        ribs |= stroke(bez((x, 28), (x - 2, 32), (x - 6, BAND_BOT)), 2.6, 1.2)
    ribs &= ~core
    fillp(front, ribs, BONE[:4], t=vt(ribs))
    sp = rect(42, 17, 212, 17)
    skull = ell(22, 27, 14, 13)
    fillp(front, skull, BONE, t=lit(16, 20, 16))
    sockets = circ(16, 25, 3.6) | circ(28, 25, 3.6)
    front.paint(sockets, INK)
    front.paint(poly([(21, 29), (23, 29), (22, 32)]), INK)
    front.paint(rect(13, 35, 31, 35), INK)
    for x in range(14, 31, 2):
        front.paint(rect(x, 34, x, 37) & skull, INK)
    crown = rect(8, 10, 36, 14)
    for x in (9, 16, 22, 28, 35):
        crown |= poly([(x - 3, 10), (x + 3, 10), (x, 1 if x == 22 else 3)])
    fillp(front, crown, GOLD, t=vt(crown))
    for x in (15, 22, 29):
        front.paint(rect(x, 11, x + 1, 12), hx("8a3ac8"))
        front.px(x, 11, hx("e0b0ff"))
    eye_glow(glow, circ(16, 25.5, 1.4) | circ(28, 25.5, 1.4), core=hx("c890ff"))
    cloud = M()
    for (x, y, r) in ((220, MY, 9), (233, 15, 8.5), (236, 31, 9), (248, 22, 7.5), (226, 6, 5.5), (244, 6, 5), (226, 40, 5.5),
                      (250, 38, 5)):
        cloud |= circ(x, y, r)
    fillp(front, cloud, [hx("b090d0"), hx("6a4a8a"), hx("3a2456"), hx("1e1030")], t=lit(228, 10, 20))
    halo(glow, cloud, hx("9a60d0"), 90)


def d_vasto_ulquiorra(back, front, glow, rel):
    """Ulquiorra's Hollow: a horned mask with tear lines, folded bat wings hanging in scallops under the bar,
    the wing's thumb-claw hooked up at the right."""
    green = hx("2fa050")
    core = casing(back, 42, 212, 16, 29, VOID, hi=BONE[1], lo=hx("060509"))
    back.paint(rect(42, 17, 212, 17), BONE[2])
    wings = M()
    for (x0, x1) in ((44, 124), (132, 212)):
        wm = rect(x0, 29, x1, BAND_BOT)
        for x in range(x0 + 6, x1, 12):
            wm &= ~circ(x, BAND_BOT + 2.5, 4.2)
        wings |= wm
    front.ramp(wings, [hx("2a2a34"), hx("1a1a22"), hx("101016"), hx("08080c")], vt(wings))
    for x in range(44, 212, 12):
        front.paint(path([(x, 29), (x, BAND_BOT)]) & wings, hx("3e4a42"))
    front.paint(ring(wings) & ~wings & ~core, INK)
    rw = poly([(212, 16), (232, 8), (246, 4), (252, 12), (254, 28), (246, 44), (236, 38), (226, 44), (218, 34)])
    for (x, y) in ((250, 36), (232, 41)):
        rw &= ~circ(x, y, 4)
    fillp(front, rw, [hx("2a2a34"), hx("1a1a22"), hx("101016"), hx("08080c")])
    claw = stroke(bez((246, 6), (244, 0), (238, 1)), 2.5, 1)
    fillp(front, claw, BONE[:3])
    for t in ((252, 14), (254, 28), (246, 42)):
        front.paint(path([(220, 22), t]) & rw, hx("3e4a42"))
    horns = stroke(bez((14, 12), (6, 6), (2, 0)), 5, 1) | stroke(bez((32, 12), (40, 6), (43, 0)), 5, 1)
    face = ell(23, 24, 13, 15)
    fillp(front, horns, BONE)
    fillp(front, face, [hx("ffffff"), hx("f2f2ec"), hx("dcdcd2"), hx("b8b8ac"), hx("8a8a80")], t=lit(18, 18, 16))
    eyes = poly([(12, 20), (19, 21), (18, 23)]) | poly([(34, 20), (27, 21), (28, 23)])
    front.paint(eyes, INK)
    tears = (rect(15, 23, 15, 37) | rect(31, 23, 31, 37)) & face
    front.paint(tears, green)
    front.paint(path([(17, 33), (23, 34), (29, 33)]) & face, BONE[4])
    eye_glow(glow, eyes, core=hx("60ff90"))
    glow.blend(tears, hx("60ff90"), 0.6)


def d_vasto_white(back, front, glow, rel):
    """White: a striped white mask, a long white mane streaming to the left, two horns sweeping forward along the bar,
    a Hollow hole at the right end."""
    casing(back, 42, 212, 18, 28, [hx("2a0a0e"), hx("1a0508"), hx("0e0204"), hx("060102")], hi=hx("b01020"), lo=hx("060102"))
    mane = M()
    for k, y in enumerate(range(8, 44, 4)):
        mane |= stroke(bez((22, y), (10, y + 3 * math.sin(k)), (0, y + 2 + 2 * math.cos(k))), 4, 1)
    fillp(front, mane, [hx("ffffff"), hx("e8e8ee"), hx("c4c4cc"), hx("8a8a94")])
    horns = M()
    for (y0, ya, yb, ye) in ((15, 13, 13.5, 16), (31, 33, 32.5, 30)):
        horns |= stroke(bez((34, y0), (80, ya), (130, yb), (184, ye)), 8, 1.5)
    horns &= ~track_mask()
    fillp(front, horns, [hx("ffffff"), hx("f0f0f0"), hx("d0d0d8"), hx("6a2a30"), hx("1a0a0e")], t=np.clip(ht(horns) * 1.15, 0, 1))
    face = ell(28, MY, 12, 14)
    fillp(front, face, [hx("ffffff"), hx("f6f6f6"), hx("e2e2e6"), hx("c6c6ce"), hx("a0a0aa")], t=lit(24, 16, 16))
    for x in (22, 25, 31, 34):
        st = rect(x, 10, x, 35) & face
        front.paint(st, hx("1a0408"))
        front.paint(st & (YY.astype(int) % 6 < 3), BLOOD[1])
    eyes = poly([(19, 20), (26, 21), (25, 23)]) | poly([(37, 20), (30, 21), (31, 23)])
    front.paint(eyes, INK)
    mouth = rect(21, 29, 35, 31) & face
    front.paint(mouth, INK)
    for x in range(22, 35, 2):
        front.paint(rect(x, 29, x, 31) & face, hx("f0f0f0"))
    eye_glow(glow, eyes)
    m, h = hollow_hole(front, 230, MY, 13, 5.5)
    front.erase(h & ~ring(m))
    glow.blend(ring(h) & h, hx("ff3040"), 0.9)


def d_hollow_horned(back, front, glow, rel):
    """A great horned Hollow: an ox skull whose ram horns curl above and below the left end, the jaw on the bar,
    a spiked tail club at the right."""
    jaw_teeth(back, front, glow, 38, 214)
    horns = stroke(bez((18, 14), (6, 4), (2, 18), (12, 20)), 6, 2) | stroke(bez((30, 14), (42, 2), (38, -2)), 5, 1)
    horns |= stroke(bez((18, 33), (6, 43), (2, 30), (10, 28)), 5, 2)
    fillp(front, horns, [hx("f8f0e0"), hx("d8c8a8"), hx("a89068"), hx("6a5638"), hx("3a2e1a")])
    face = ell(24, 24, 11, 13)
    fillp(front, face, BONE, t=lit(20, 16, 14))
    eyes = poly([(15, 20), (22, 21), (21, 23)]) | poly([(33, 20), (26, 21), (27, 23)])
    front.paint(eyes, INK)
    st = rect(23, 25, 25, 36) & face
    front.paint(st, BLOOD[1])
    front.paint(st & (YY.astype(int) % 3 == 0), BLOOD[2])
    eye_glow(glow, eyes)
    tail = stroke(bez((214, MY), (228, 18), (242, 26)), 6, 4)
    club = circ(245, 26, 6)
    spk = M()
    for k in range(5):
        a = -math.pi / 2 + (k - 2) * 0.75
        spk |= poly([(245 + math.cos(a - 0.4) * 5, 26 + math.sin(a - 0.4) * 5), (245 + math.cos(a) * 11, 26 + math.sin(a) * 11),
                     (245 + math.cos(a + 0.4) * 5, 26 + math.sin(a + 0.4) * 5)])
    spk &= rect(RX0, 0, FW - 1, FH - 1)
    fillp(front, spk, BONE[:4])
    fillp(front, tail | club, [hx("6a3a3a"), hx("4a2228"), hx("2e1218"), hx("1a080c")])


def d_grand_fisher(back, front, glow, rel):
    """The angler: a round grinning mask in shaggy fur at the left, a lure on a stalk arched over the bar,
    the lure dangling at the right end. Enraged: the grin splits wide, the fur bristles, the lure blazes."""
    body = casing(back, 40, 214, 16, 30, FUR, hi=hx("e0b080"), lo=FUR[3])
    tufts = M()
    for x in range(42, 212, 5):
        h = 3 + (x * 7 % 3)
        tufts |= poly([(x, 30), (x + 5, 30), (x + 2, min(BAND_BOT, 30 + h))])
        tufts |= poly([(x + 1, 16), (x + 5, 16), (x + 2, 16 - (2 if not rel else 4))])
    tufts &= ~body
    fillp(back, tufts, FUR)
    fur = M()
    for k in range(18):
        a = math.radians(90 + 180 * k / 17)
        ln = 21 + (k % 3) * 2 + (4 if rel else 0)
        fur |= poly([(26 + math.cos(a + 1.2) * 6, MY + math.sin(a + 1.2) * 6), (26 + math.cos(a) * ln, MY + math.sin(a) * ln),
                     (26 + math.cos(a - 1.2) * 6, MY + math.sin(a - 1.2) * 6)])
    fur &= rect(0, 0, LX1, FH - 1)
    fillp(front, fur, FUR)
    face = circ(26, MY, 13)
    fillp(front, face, BONE, t=lit(22, 16, 15))
    eyes = circ(21, 19, 1.8) | circ(31, 19, 1.8)
    front.paint(eyes, INK)
    eye_glow(glow, eyes)
    if rel:
        mouth = ell(26, 28, 11, 6) & (YY >= 25)
    else:
        mouth = (ell(26, 25, 11, 7) & ~ell(26, 22, 11, 6)) & (YY >= 25)
    front.paint(mouth, INK)
    for x in range(16, 37, 3):
        front.paint(poly([(x, 25), (x + 2, 25), (x + 1, 28)]) & mouth, WHITE)
    stalk = stroke([(30, 11), (60, 12), (120, 12.5), (180, 12), (222, 11), (234, 4), (240, 5)], 1.6)
    stalk &= ~body
    front.paint(stalk, FUR[2])
    front.paint(ring(stalk) & ~stalk & ~front.opaque() & ~body, INK)
    line = rect(240, 5, 240, 13)
    front.paint(line, FUR[2])
    lure = circ(240, 16, 2.6) | poly([(237, 19), (243, 19), (245, 30), (235, 30)]) | path([(236, 21), (232, 26)]) | path([(244, 21), (248, 26)])
    pal = [hx("ffffff"), hx("fffbd0"), hx("f2d040"), hx("b08a18")] if rel else [hx("ffffff"), hx("f4f0e8"), hx("d4ccbc"), hx("9a907c")]
    fillp(front, lure, pal)
    glow.blend(lure, hx("fff4a0"), 1.0 if rel else 0.6)
    halo(glow, lure, hx("ffe060"), 170 if rel else 110, 80 if rel else 40)


def d_menos(back, front, glow, rel):
    """Gillian: the long-nosed white mask at the left, a black cloak with a white spike collar along the bar,
    tattered hem, a white hand at the right. Enraged: a Cero gathers at the nose, the spikes grow."""
    body = casing(back, 40, 214, 16, 30, BLACKFUR, hi=hx("5a5a6a"), lo=hx("08080c"))
    spikes = M()
    for i, x in enumerate(range(44, 212, 6)):
        h = (6 if i % 2 else 4) + (2 if rel else 0)
        spikes |= poly([(x, 16), (x + 5, 16), (x + 2.5, max(11, 16 - h))])
    spikes &= ~body
    fillp(front, spikes, BONE[:4], t=vt(spikes))
    rng = random.Random(4)
    hem = M()
    for x in range(42, 212, 4):
        hem |= poly([(x, 30), (x + 4, 30), (x + rng.choice((1, 2, 3)), 30 + rng.choice((2, 3, 4)))])
    hem &= ~body
    fillp(back, hem, BLACKFUR)
    cloak = ell(226, MY, 14, 17)
    fillp(front, cloak, BLACKFUR)
    hand = stroke([(222, 28), (234, 42)], 2.4, 1.6) | stroke([(226, 27), (241, 39)], 2.4, 1.6) | stroke([(229, 25), (246, 33)], 2.4, 1.6)
    hand |= ell(224, 26, 4, 3.5)
    fillp(front, hand, BONE[:4])
    face = ell(32, 22, 11, 15)
    nose = poly([(24, 18), (0, 22), (24, 26)])
    m = face | nose
    fillp(front, m, BONE, t=lit(26, 14, 16))
    front.paint(path([(24, 22), (2, 22)]) & nose, BONE[3])
    eyes = circ(28, 17, 2.2) | circ(37, 17, 2.2)
    front.paint(eyes, INK)
    eye_glow(glow, eyes)
    if rel:
        cero = circ(5, 22, 6.5)
        glow.paint(cero, hx("ff3040"))
        glow.paint(circ(5, 22, 3.5), hx("ffd0c0"))
        halo(glow, cero, hx("ff2030"), 200, 110)


def d_hooleer(back, front, glow, rel):
    """Hooleer: a black mass swallowing the bar in glossy lumps and drips, one huge eye at the left with a small mask
    above it, small Gillian masks budding at the right. Enraged: the eye bloodshot, its pupil a slit."""
    blob = M()
    rng = random.Random(7)
    for x in range(42, 214, 8):
        blob |= circ(x, 17 + rng.uniform(-1, 1), rng.uniform(4.5, 6))
        blob |= circ(x + 4, 29 + rng.uniform(-1, 1), rng.uniform(4.0, 5.2))
    blob |= rect(40, 16, 214, 30)
    blob &= rect(0, 11, FW - 1, BAND_BOT)
    ooze = [hx("5a4a6a"), hx("2e2438"), hx("1a1420"), hx("0c0910")]
    back.ramp(blob, ooze, vt(blob))
    back.paint(top(blob) & blob, hx("7a6a8a"))
    back.paint(ring(blob) & ~blob, INK)
    drips = M()
    for x in (58, 92, 131, 170, 199):
        drips |= stroke([(x, 31), (x, BAND_BOT - 1)], 2, 2.6)
    fillp(back, drips & ~blob, ooze[1:])
    mass = ell(24, 25, 22, 20) & rect(0, 6, LX1, FH - 1)
    fillp(front, mass, ooze, t=lit(18, 16, 22))
    sclera = ell(24, 26, 14, 11)
    front.ramp(sclera, [hx("fff8e0"), hx("f0e0b0"), hx("c8a870")], lit(20, 20, 14))
    front.paint(ring(sclera) & ~sclera, INK)
    iris = circ(26, 26, 7.5)
    front.ramp(iris, [hx("ffd050"), hx("ff8a20"), hx("c83a0a")] if not rel else [hx("ff8080"), hx("e02030"), hx("8a0610")],
               lit(24, 22, 8))
    pupil = ell(26, 26, 1.6 if rel else 3.2, 6 if rel else 3.6)
    front.paint(pupil, INK)
    front.px(23, 23, WHITE)
    if rel:
        for pts in ([(12, 22), (16, 24)], [(13, 30), (17, 28)], [(36, 21), (33, 23)], [(37, 31), (34, 29)]):
            front.paint(path(pts) & sclera, BLOOD[1])
    glow.blend(iris & ~pupil, hx("ffb040") if not rel else hx("ff3040"), 0.6)
    halo(glow, sclera, hx("ff6020") if not rel else hx("ff2030"), 60)
    mk = ell(24, 5, 8, 4.5)
    fillp(front, mk, BONE)
    front.paint(circ(21, 5, 1.2) | circ(27, 5, 1.2), INK)
    bud = ell(232, MY, 16, 15)
    fillp(front, bud, ooze, t=lit(226, 16, 16))
    for (x, y) in ((236, 15), (244, 30)):
        f = ell(x, y, 4, 4.5) | poly([(x + 2, y - 1.5), (x + 11, y), (x + 2, y + 1.5)])
        fillp(front, f, BONE)
        front.paint(circ(x - 1, y - 1, 0.8), INK)


def d_runuganga(back, front, glow, rel):
    """Runuganga: a sand body rising at the left under a flat mask, dunes heaped along the bar with sand pouring off,
    a giant sand hand reaching up at the right. Enraged: the hand closes into a grabbing claw, the eyes burn."""
    dune = M()
    for x in range(40, 216):
        t0 = int(round(15 + 1.8 * math.sin(x / 8.0) + 0.8 * math.sin(x / 3.1)))
        dune[max(11, t0):32, x] = True
    back.ramp(dune, SAND, vt(dune))
    back.paint(top(dune) & dune, SAND[0])
    back.paint(ring(dune) & ~dune, hx("3a2a10"))
    pours = M()
    for x in range(48, 212, 9):
        pours |= rect(x, 32, x + 1, BAND_BOT - (x % 3))
    back.ramp(pours, SAND[1:], vt(pours))
    torso = poly([(2, 45), (6, 26), (14, 14), (36, 14), (44, 26), (46, 45)])
    fillp(front, torso, SAND, t=lit(18, 16, 24))
    for y in range(20, 45, 4):
        front.paint(path([(8, y), (40, y + 1)]) & torso, SAND[3])
    mask = rect(11, 6, 37, 16) & ~rect(11, 6, 11, 6) & ~rect(37, 6, 37, 6) & ~rect(11, 16, 11, 16) & ~rect(37, 16, 37, 16)
    fillp(front, mask, BONE)
    eyes = rect(15, 10, 21, 11) | rect(27, 10, 33, 11)
    front.paint(eyes, INK)
    front.paint(rect(19, 14, 29, 14), BONE[4])
    eye_glow(glow, eyes, core=hx("ff3040") if rel else hx("ffb040"))
    palm = ell(232, 30, 12, 9)
    fingers = M()
    if not rel:
        for (a, b) in (((222, 24), (218, 4)), ((228, 22), (228, 1)), ((235, 22), (238, 2)), ((242, 25), (250, 8))):
            fingers |= stroke([a, b], 5, 3.5)
        fingers |= stroke([(222, 32), (212, 24)], 5, 3.5)
    else:
        for (a, b, c) in (((222, 24), (218, 10), (228, 8)), ((228, 22), (230, 6), (238, 10)), ((236, 22), (242, 8), (248, 14)),
                          ((242, 26), (252, 16), (254, 24))):
            fingers |= stroke(bez(a, b, c), 5, 2.5)
    hand = palm | fingers
    hand &= rect(RX0 - 2, 0, FW - 1, FH - 1)
    fillp(front, hand, SAND, t=lit(226, 12, 22), inkc=hx("3a2a10"))
    for x in (222, 228, 235, 242):
        front.paint(path([(x, 26), (x + 1, 30)]) & palm, SAND[3])


def d_adjuchas(back, front, glow, rel):
    """Adjuchas: a long lizard skull at the left, a crest of spikes down the bar's back, a whip tail at the right.
    Enraged: the crest grows and its tips run red."""
    scal = [hx("6a6a5a"), hx("4a4a3e"), hx("30302a"), hx("1a1a16")]
    body = casing(back, 40, 214, 16, 30, scal, hi=hx("9a9a84"), lo=hx("0e0e0a"))
    for x in range(44, 212, 6):
        back.paint(path([(x, 29), (x + 3, 30)]) & body, BONE[3])
    crest = M()
    for i, x in enumerate(range(46, 210, 8)):
        h = (8 if i % 2 else 5) + (2 if rel else 0)
        crest |= poly([(x, 16), (x + 6, 16), (x + 1, max(11, 16 - h))])
    crest &= ~body
    fillp(front, crest, BONE[:4], t=vt(crest))
    if rel:
        front.paint(crest & (YY <= 12), BLOOD[0])
        glow.blend(crest & (YY <= 12), BLOOD[0], 0.8)
    tail = stroke([(212, MY)] + [(214 + i * 4, MY - 3 * math.sin(i * 0.7)) for i in range(1, 10)], 9, 2)
    tip = poly([(248, MY - 4), (255, MY - 7), (252, MY + 1)])
    fillp(front, tail | tip, scal)
    skull = poly([(44, 13), (30, 12), (14, 15), (3, 20), (0, 24), (5, 28), (18, 30), (32, 32), (44, 33)])
    fillp(front, skull, BONE, t=vt(skull))
    hornb = stroke(bez((30, 14), (36, 6), (42, 2)), 4, 1) | stroke(bez((24, 14), (26, 6), (32, 0)), 3, 1)
    fillp(front, hornb, BONE)
    front.paint(path([(3, 25), (28, 26)]) & skull, INK)
    teeth = M()
    for x in range(4, 28, 3):
        teeth |= poly([(x, 25), (x + 2, 25), (x + 1, 27)])
    front.paint(teeth & skull, WHITE)
    eye = poly([(22, 18), (29, 18), (27, 21)])
    front.paint(eye, INK)
    eye_glow(glow, eye)


# ============================================================================= fill patterns (periodic every PERIOD)
def track_rows():
    return rect(0, TY, FW - 1, TY1)


def p_hamon(L):
    line = TY + 4.3 + 0.9 * np.sin(XX * math.tau / PERIOD) + 0.4 * np.sin(XX * math.tau * 2 / PERIOD + 1.3)
    tm = track_rows()
    L.blend(tm & (np.abs(YY - line) < 0.55), WHITE, 0.42)
    L.blend(tm & (YY > line + 0.55), WHITE, 0.16)


def p_hornet(L):
    tm = track_rows()
    L.blend(tm & ((((XX + YY).astype(int)) % 16) < 3), INK, 0.22)
    L.blend(tm & ((((XX + YY).astype(int)) % 16) == 3), WHITE, 0.25)


def p_petals(dense):
    def f(L):
        rng = random.Random(6 + dense)
        for _ in range((3 if not dense else 6)):
            x, y = rng.randrange(PERIOD), TY + rng.randrange(TH)
            for k in range(0, FW, PERIOD):
                L.px(x + k, y, SAKURA[0], 0.75)
                L.px(x + k + 1, y, SAKURA[1], 0.6)
                if dense:
                    L.px(x + k, y + 1, SAKURA[2], 0.5)
        if dense:
            tm = track_rows()
            L.blend(tm & ((XX.astype(int) % 16) == 7) & (YY == TY + 1), WHITE, 0.6)
    return f


def p_frost(heavy):
    def f(L):
        tm = track_rows()
        fac = tm & ((np.abs(((XX.astype(int) % 16) - 8) - (YY - TY) * 1.2) < 0.6))
        L.blend(fac, WHITE, 0.5 if heavy else 0.3)
        if heavy:
            L.blend(tm & (YY <= TY + 1), WHITE, 0.45)
            L.blend(tm & (((XX.astype(int) * 5 + YY.astype(int) * 3) % 11) == 0), hx("e8fbff"), 0.7)
    return f


def p_fire(L):
    tm = track_rows()
    tongue = TY + 3 + 2 * np.sin(XX * math.tau / PERIOD * 2) + np.sin(XX * math.tau / PERIOD * 3 + 1)
    L.blend(tm & (YY > tongue), FIRE[1], 0.35)
    L.blend(tm & (np.abs(YY - tongue) < 0.6), FIRE[0], 0.4)


def p_char(L):
    """Burned out: charcoal over the fill, ember cracks and ash."""
    tm = track_rows()
    L.blend(tm, hx("140c08"), 0.6)
    crack = tm & (np.abs(YY - (TY + 3 + 2.2 * np.sin(XX * math.tau / PERIOD * 2 + 0.5))) < 0.55)
    L.blend(crack, EMBER, 0.95)
    L.blend(tm & ((XX.astype(int) % 16) == 9) & (YY >= TY + 2), hx("ffb060"), 0.8)
    rng = random.Random(2)
    for _ in range(4):
        x, y = rng.randrange(PERIOD), TY + rng.randrange(TH)
        for k in range(0, FW, PERIOD):
            L.px(x + k, y, hx("8a8480"), 0.7)


def p_reiatsu(L):
    tm = track_rows()
    z = TY + 3 + np.where((XX.astype(int) // 4) % 2 == 0, -1.5, 1.5)
    L.blend(tm & (np.abs(YY - z) < 0.7), hx("fffbd0"), 0.7)
    L.blend(tm & (YY <= TY + 1), hx("fff060"), 0.3)


def p_hierro(L):
    rng = random.Random(8)
    tm = track_rows()
    base = [[rng.random() for _ in range(PERIOD)] for _ in range(TH)]
    for y in range(TH):
        for x in range(FW):
            v = base[y][x % PERIOD]
            if v > 0.95:
                L.px(x, TY + y, INK, 0.22)
            elif v < 0.04 and y < 3:
                L.px(x, TY + y, WHITE, 0.35)
    L.blend(tm & (((XX + YY).astype(int) % 16) == 0) & (YY > TY), INK, 0.14)


def p_claws(acc):
    def f(L):
        p_hierro(L)
        tm = track_rows()
        for o in (0, 4, 8):
            L.blend(tm & ((((XX - (YY - TY) * 0.8).astype(int) - o) % PERIOD) == 0), mixc(acc, WHITE, 0.5), 0.6)
    return f


def p_streak(acc, a=0.35):
    def f(L):
        tm = track_rows()
        L.blend(tm & ((((XX * 1 + YY * 2).astype(int)) % 16) < 2), acc, a)
    return f


def p_water(L):
    tm = track_rows()
    for o in (2, 5):
        line = TY + o + 0.8 * np.sin(XX * math.tau / PERIOD * 2 + o)
        L.blend(tm & (np.abs(YY - line) < 0.5), WHITE, 0.35)


def p_sand(L):
    rng = random.Random(4)
    for _ in range(12):
        x, y = rng.randrange(PERIOD), TY + rng.randrange(TH)
        c = SAND[0] if rng.random() < 0.5 else SAND[4]
        for k in range(0, FW, PERIOD):
            L.px(x + k, y, c, 0.55)


def p_decay(L):
    rng = random.Random(9)
    for _ in range(7):
        x, y = rng.randrange(PERIOD), TY + rng.randrange(TH)
        for k in range(0, FW, PERIOD):
            L.px(x + k, y, hx("1a0e26"), 0.6)
            L.px(x + k + 1, y, hx("1a0e26"), 0.35)


def p_veins(strong):
    def f(L):
        tm = track_rows()
        v1 = tm & (np.abs(YY - (TY + 3 + 1.6 * np.sin(XX * math.tau / PERIOD))) < (0.9 if strong else 0.6))
        v2 = tm & (np.abs(YY - (TY + 5 + 1.0 * np.sin(XX * math.tau * 2 / PERIOD + 2.0))) < 0.5) & ((XX.astype(int) % PERIOD) < 20)
        L.blend(v1, hx("3a0008"), 0.45 if strong else 0.24)
        L.blend(v2, hx("3a0008"), 0.3 if strong else 0.16)
        beads = tm & ((XX.astype(int) % 16) == 5) & (np.abs(YY - (TY + 3 + 1.6 * np.sin(XX * math.tau / PERIOD))) < 0.6)
        L.blend(beads, hx("ffd0c0"), 0.7 if strong else 0.45)
    return f


def p_ooze(L):
    tm = track_rows()
    L.blend(tm & ((((XX.astype(int) * 3 + YY.astype(int) * 5) % 13) == 0)), INK, 0.35)
    L.blend(tm & (YY == TY) & ((XX.astype(int) % 8) < 3), WHITE, 0.3)


def p_fur(L):
    tm = track_rows()
    L.blend(tm & ((((XX * 2 - YY).astype(int)) % 6) == 0), INK, 0.18)


def p_wind(L):
    tm = track_rows()
    L.blend(tm & ((((XX - YY * 3).astype(int)) % 16) < 2), WHITE, 0.4)


# ============================================================================= damage (low health), drawn over the frame
def damage_rows(sil, kind, seed, acc=None):
    """Three cumulative stages of wear inside the frame's own silhouette (never over the track)."""
    rng = random.Random(seed)
    keep = sil & ~dil(dil(track_mask(), True), True)
    cand = np.argwhere(keep)
    if len(cand) == 0:
        return [Layer() for _ in range(NDMG)]
    L = Layer()
    out = []
    counts = [4, 10, 18]
    done = 0
    for s in range(NDMG):
        while done < counts[s]:
            y, x = cand[rng.randrange(len(cand))]
            pts = [(x, y)]
            ang = rng.uniform(0, math.tau)
            for _ in range(rng.randrange(2, 5)):
                ang += rng.uniform(-0.9, 0.9)
                ln = rng.uniform(1.5, 3.2)
                pts.append((pts[-1][0] + math.cos(ang) * ln, pts[-1][1] + math.sin(ang) * ln))
            c = path(pts) & keep
            if kind in ("crack", "bleed", "chip"):
                L.paint(c, hx("1a0e0a"))
                L.blend(shift(c, 1, 0) & keep & ~c, WHITE, 0.3)
                if acc is not None:
                    L.blend(c, acc, 0.5)
            elif kind == "char":
                L.blend(circ(x, y, rng.uniform(1.5, 3.2)) & keep, hx("140c08"), 0.6)
                L.paint(c, EMBER)
                L.px(x, y, hx("ffd060"))
            elif kind == "ice":
                L.paint(c, hx("f0fcff"))
                L.blend(shift(c, 1, 1) & keep & ~c, hx("2a6a9a"), 0.7)
            elif kind == "decay":
                L.blend(circ(x, y, rng.uniform(1.2, 2.6)) & keep, hx("1a0e26"), 0.65)
                L.paint(c, hx("0a0610"))
            if kind == "bleed" and done % 2 == 0:
                col = np.where(sil[:, x])[0]
                if len(col):
                    yb = col.max()
                    ln = 2 + s * 2 + rng.randrange(2)
                    L.paint(rect(x, yb - 1, x, min(FH - 1, yb + ln)), BLOOD[1])
                    L.paint(rect(x, min(FH - 1, yb + ln), x + 1, min(FH - 1, yb + ln)), BLOOD[0])
            if kind == "chip" and done % 2 == 0:
                col = np.where(sil[:, x])[0]
                if len(col):
                    for yy in (col.min(), col.max()):
                        L.paint(poly([(x - 1, yy), (x + 2, yy), (x + 0.5, yy + (2 if yy == col.min() else -2))]) & sil, INK)
            done += 1
        if s == NDMG - 1 and kind == "decay":
            for _ in range(14):
                x = rng.randrange(0, FW)
                col = np.where(sil[:, x])[0]
                if len(col):
                    L.px(x, col.max() + rng.randrange(2, 6), hx("6a5a7a"), 0.8)
        out.append(L.copy())
    return out


# ============================================================================= animation frames (particles)
def particles(frames, n, seed, draw):
    rng = random.Random(seed)
    for i in range(n):
        p = dict(i=i, ph=rng.randrange(NANIM))
        sub = random.Random(rng.random())
        p["r"] = [sub.random() for _ in range(8)]
        for f in range(NANIM):
            age = (f + p["ph"]) % NANIM
            draw(frames[f], p, age, age / NANIM)


def life_alpha(life):
    return math.sin(math.pi * life) ** 0.7


def a_petals(x0, x1, y0, y1, n, seed=6):
    pal = [SAKURA[0], SAKURA[1], SAKURA[2], SAKURA[3]]
    shapes = [[((0, 0), 1), ((1, 0), 0), ((0, 1), 2), ((1, 1), 1)], [((1, 0), 0), ((0, 1), 1), ((1, 1), 2)], [((0, 0), 1), ((1, 0), 2)]]

    def draw(L, p, age, life):
        r = p["r"]
        x = x0 + r[0] * (x1 - x0) + age * (1.2 + r[2])
        y = y0 + r[1] * (y1 - y0) + math.sin(age * 0.5 + r[3] * 6) * 1.5
        a = life_alpha(life)
        for (dx, dy), k in shapes[int(age / 3 + r[4] * 3) % 3]:
            L.px(x + dx, y + dy, pal[k], a)
    return lambda fr: particles(fr, n, seed, draw)


def a_sparkle(x0, x1, y0, y1, n, col, col2, seed=10):
    def draw(L, p, age, life):
        r = p["r"]
        x, y = x0 + r[0] * (x1 - x0), y0 + r[1] * (y1 - y0)
        a = math.sin(math.pi * life) ** 2
        L.px(x, y, col, a)
        if a > 0.55:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                L.px(x + dx, y + dy, col2, a * 0.6)
    return lambda fr: particles(fr, n, seed, draw)


def a_flames(x0, x1, yb, hmax, n, seed=1, down=False):
    def draw(L, p, age, life):
        r = p["r"]
        x = x0 + r[0] * (x1 - x0)
        h = 2 + r[1] * hmax * math.sin(math.pi * life)
        sway = math.sin(age * 0.9 + r[2] * 6)
        for k in range(int(h) + 1):
            f = k / max(1.0, h)
            y = yb - k if not down else yb + k
            c = FIRE[min(4, int(f * 3.2 + life))]
            L.px(x + sway * f, y, c, min(1.0, 0.4 + life_alpha(life)) * (1 - f * 0.3))
            if f < 0.5:
                L.px(x + 1 + sway * f, y, c, 0.7)
    return lambda fr: particles(fr, n, seed, draw)


def a_embers(x0, x1, y0, rise, n, seed=2, pal=None):
    pal = pal or [FIRE[1], FIRE[2], FIRE[3]]

    def draw(L, p, age, life):
        r = p["r"]
        x = x0 + r[0] * (x1 - x0) + math.sin(age * 0.6 + r[1] * 6) * 1.2
        y = y0 + r[2] * 3 - life * rise
        L.px(x, y, pal[min(len(pal) - 1, int(life * len(pal)))], life_alpha(life))
    return lambda fr: particles(fr, n, seed, draw)


def a_smoke(x0, x1, y0, rise, n, col, seed=31):
    def draw(L, p, age, life):
        r = p["r"]
        x = x0 + r[0] * (x1 - x0) + life * 4 + math.sin(age * 0.5 + r[1] * 6)
        y = y0 - life * rise
        a = life_alpha(life) * 0.7
        L.px(x, y, col, a)
        L.px(x + 1, y, col, a * 0.6)
        L.px(x, y - 1, col, a * 0.4)
    return lambda fr: particles(fr, n, seed, draw)


def a_drips(points, col, ln=6):
    def run(frames):
        for f in range(NANIM):
            for i, (x, y) in enumerate(points):
                t = ((f + i * 5) % NANIM) / NANIM
                yy = y + t * ln
                frames[f].px(x, yy, col, 1 - t * 0.5)
                frames[f].px(x, yy - 1, col, (1 - t) * 0.5)
    return run


def a_glint(pts):
    def run(frames):
        for f in range(NANIM):
            i = int(f / NANIM * len(pts))
            x, y = pts[i]
            frames[f].px(x, y, WHITE, 1.0)
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                frames[f].px(x + dx, y + dy, hx("fff4c0"), 0.5)
    return run


def a_motes(x0, x1, y0, rise, n, col, seed=21):
    hi = mixc(col, WHITE, 0.5)

    def draw(L, p, age, life):
        r = p["r"]
        x = x0 + r[0] * (x1 - x0) + math.sin(age * 0.4 + r[1] * 6)
        y = y0 - life * rise
        L.px(x, y, hi if r[3] < 0.3 else col, life_alpha(life) * (0.6 + 0.4 * r[2]))
    return lambda fr: particles(fr, n, seed, draw)


def a_wind(x0, x1, y0, y1, n, col, seed=41):
    def draw(L, p, age, life):
        r = p["r"]
        x = x0 + r[0] * (x1 - x0) + life * 20
        y = y0 + r[1] * (y1 - y0)
        a = life_alpha(life) * 0.8
        for k in range(4):
            L.px(x - k, y, col, a * (1 - k * 0.22))
    return lambda fr: particles(fr, n, seed, draw)


def a_fall(x0, x1, y0, drop, n, col, seed=51):
    def draw(L, p, age, life):
        r = p["r"]
        x = x0 + r[0] * (x1 - x0)
        L.px(x, y0 + life * drop, col, life_alpha(life))
    return lambda fr: particles(fr, n, seed, draw)


def a_aura(m, col, per=0.12, seed=61):
    """Ragged flicker: random pixels of the shape's outer ring light up, different every frame."""
    def run(frames):
        rng = random.Random(seed)
        rm = ring(m, True)
        pts = np.argwhere(rm)
        if len(pts) == 0:
            return
        for f in range(NANIM):
            for _ in range(int(len(pts) * per)):
                y, x = pts[rng.randrange(len(pts))]
                frames[f].px(x, y, col, rng.uniform(0.5, 1.0))
                if rng.random() < 0.4:
                    frames[f].px(x, y - 1, col, 0.5)
    return run


def a_pulse(m, col, amp=0.6):
    """A shape that brightens and fades once per cycle (eyes, lures, Cero)."""
    def run(frames):
        for f in range(NANIM):
            frames[f].blend(m, col, amp * (0.5 + 0.5 * math.sin(f / NANIM * math.tau)))
    return run


# ============================================================================= the boss table of designs
# draw: the frame; dmg: damage kind; pat / pat_rel: fill patterns; anim / anim_rel: animation; acc: release halo colour
def design_table():
    lure = circ(240, 16, 2.6) | rect(237, 19, 243, 30)
    return {
        "soul": dict(draw=d_soul, dmg="chip", pat=p_hamon, acc=hx("c8d0e0"),
                     anim=[a_glint([(36 + math.cos(a) * 9.6, MY + math.sin(a) * 9.6) for a in np.linspace(-2.4, 3.8, 24)])]),
        "captain_soi_fon": dict(draw=d_soi_fon, dmg="chip", pat=p_hornet, acc=GOLD[1],
                                anim=[a_glint([(x, 23 + (x - 216) * 0.0) for x in range(217, 255, 2)]),
                                      a_sparkle(0, 44, 2, 44, 6, GOLD[0], GOLD[1])],
                                anim_rel=[a_flames(214, 216, 23, 6, 6), a_sparkle(0, 44, 2, 44, 8, GOLD[0], GOLD[1])]),
        "captain_byakuya": dict(draw=d_byakuya, dmg="crack", pat=p_petals(False), pat_rel=p_petals(True), acc=SAKURA[1],
                                anim=[a_petals(30, 200, 11, 15, 10), a_petals(210, 250, 4, 40, 6, seed=7)],
                                anim_rel=[a_petals(0, 230, 11, 15, 22), a_petals(0, 240, 28, 33, 16, seed=8),
                                          a_petals(0, 60, 0, 44, 14, seed=9)]),
        "captain_hitsugaya": dict(draw=d_hitsugaya, dmg="ice", pat=p_frost(False), pat_rel=p_frost(True), acc=hx("9ce4ff"),
                                  anim=[a_sparkle(40, 255, 11, 34, 14, WHITE, hx("bff0ff"))],
                                  anim_rel=[a_sparkle(0, 255, 0, 45, 26, WHITE, hx("bff0ff")),
                                            a_fall(0, 255, 0, 40, 18, hx("e8fbff"), seed=12)]),
        "captain_kenpachi": dict(draw=d_kenpachi, dmg="bleed", pat=p_hamon, pat_rel=p_reiatsu, acc=hx("fff060"),
                                 anim=[a_sparkle(0, 42, 0, 45, 6, WHITE, GOLD[0])],
                                 anim_rel=[a_aura(rect(40, 15, 228, 31), hx("fff060"), 0.10),
                                           a_embers(0, 44, 40, 30, 14, pal=[hx("fffbd0"), hx("fff060"), hx("e8c818")])]),
        "captain_yamamoto": dict(draw=d_yamamoto, dmg="char", pat=p_fire, pat_rel=p_char, acc=EMBER,
                                 anim=[a_flames(34, 216, 16, 6, 40), a_flames(0, 40, 12, 9, 12, seed=3),
                                       a_embers(30, 255, 12, 10, 16)],
                                 anim_rel=[a_embers(44, 250, 18, 16, 18, pal=[hx("ffd060"), EMBER, hx("8a2a08")]),
                                           a_smoke(44, 240, 17, 12, 14, hx("3a3430"))]),
        "jidanbo": dict(draw=d_jidanbo, dmg="chip", pat=p_hamon, acc=hx("e0b47a"),
                        anim=[a_glint([(1, 9 + i) for i in range(8)] + [(43, 9 + i) for i in range(8)])]),
        "arrancar": dict(draw=d_arrancar, dmg="crack", pat=p_hierro, acc=hx("d8d0c0"),
                         anim=[a_motes(44, 210, 33, 6, 14, hx("b8a8e8"))]),
        "espada_grimmjow": dict(draw=d_grimmjow, dmg="crack", pat=p_hierro, pat_rel=p_claws(hx("4ad8ff")), acc=hx("4ad8ff"),
                                anim=[a_motes(44, 210, 33, 6, 12, hx("4ad8ff"))],
                                anim_rel=[a_motes(0, 255, 40, 14, 22, hx("4ad8ff")), a_wind(60, 240, 12, 34, 10, hx("bff0ff"))]),
        "espada_nnoitra": dict(draw=d_nnoitra, dmg="crack", pat=p_hierro, pat_rel=p_streak(hx("f6e27a")), acc=hx("f6d84a"),
                               anim=[a_glint([(213 + math.cos(a) * 21 + 19, MY + math.sin(a) * 21) for a in np.linspace(1.9, 4.4, 20)])],
                               anim_rel=[a_sparkle(212, 255, 0, 45, 10, WHITE, hx("f6e27a"))]),
        "espada_ulquiorra": dict(draw=d_ulquiorra, dmg="crack", pat=p_hierro, pat_rel=p_streak(hx("3cf070"), 0.3), acc=hx("3cf070"),
                                 anim=[a_drips([(16, 30), (30, 30)], hx("d0ffe0"), ln=13), a_drips([(70, 31), (150, 31)], hx("80ffa0"), 3)],
                                 anim_rel=[a_motes(0, 255, 44, 30, 22, hx("3cf070")), a_drips([(16, 30), (30, 30)], hx("d0ffe0"), 13)]),
        "espada_starrk": dict(draw=d_starrk, dmg="crack", pat=p_hierro, pat_rel=p_streak(hx("bfe0ff"), 0.4), acc=hx("a8c8f0"),
                              anim=[a_smoke(236, 252, 16, 10, 3, hx("d8e0ec"))],
                              anim_rel=[a_motes(40, 216, 34, 24, 20, hx("a8c8f0")), a_sparkle(0, 255, 14, 24, 8, WHITE, hx("8ab8ff"))]),
        "privaron_103": dict(draw=d_dordoni, dmg="crack", pat=p_hierro, pat_rel=p_wind, acc=hx("7ee088"),
                             anim=[a_wind(200, 255, 10, 36, 10, hx("e8ffe4"))],
                             anim_rel=[a_wind(0, 255, 26, 45, 18, hx("e8ffe4")), a_wind(40, 240, 11, 34, 10, hx("c8f4c0"), seed=42)]),
        "privaron_105": dict(draw=d_cirucci, dmg="crack", pat=p_hierro, pat_rel=p_streak(hx("dcb8fa")), acc=hx("c07cf4"),
                             anim=[a_glint([(22 + math.cos(a) * 17, MY + math.sin(a) * 17) for a in np.linspace(0, math.tau, 28)])],
                             anim_rel=[a_sparkle(0, 255, 0, 45, 16, WHITE, hx("dcb8fa"))]),
        "privaron_107": dict(draw=d_gantenbainne, dmg="crack", pat=p_hierro, pat_rel=p_streak(hx("ffaa6a")), acc=hx("ff8a3a"),
                             anim=[a_glint([(x, 12) for x in range(48, 210, 6)])],
                             anim_rel=[a_embers(0, 255, 34, 20, 18, pal=[hx("ffe0c0"), hx("ff8a3a"), hx("8a3a10")])]),
        "vasto_harribel": dict(draw=d_harribel, dmg="crack", pat=p_water, acc=hx("3ce0d0"),
                               anim=[a_motes(40, 250, 34, 22, 14, hx("bff4f0")), a_sparkle(100, 130, 11, 16, 3, WHITE, hx("bff4f0"))]),
        "vasto_baraggan": dict(draw=d_baraggan, dmg="decay", pat=p_decay, acc=hx("c890ff"),
                               anim=[a_smoke(214, 250, 40, 34, 16, hx("6a4a8a")), a_fall(44, 210, 33, 8, 10, hx("8a7a9a"))]),
        "vasto_ulquiorra": dict(draw=d_vasto_ulquiorra, dmg="crack", pat=p_veins(False), acc=hx("60ff90"),
                                anim=[a_drips([(15, 36), (31, 36)], hx("80ffa0"), 7), a_motes(44, 210, 36, 4, 8, hx("3cf070"))]),
        "vasto_white": dict(draw=d_vasto_white, dmg="bleed", pat=p_veins(False), acc=hx("ff4050"),
                            anim=[a_smoke(222, 238, 18, 16, 10, hx("1a0306")), a_wind(0, 30, 8, 40, 8, WHITE)]),
        "hollow_horned": dict(draw=d_hollow_horned, dmg="bleed", pat=p_veins(False), pat_rel=p_veins(True), acc=hx("ff3048"),
                              anim=[a_embers(40, 212, 13, 3, 10, pal=[hx("ff6070"), hx("ff3040"), hx("8a0610")])]),
        "grand_fisher": dict(draw=d_grand_fisher, dmg="bleed", pat=p_fur, pat_rel=p_veins(True), acc=hx("ffe060"),
                             anim=[a_pulse(lure, hx("fff4a0"), 0.5)],
                             anim_rel=[a_pulse(lure, WHITE, 0.8), a_aura(circ(26, MY, 13), hx("ff4050"), 0.15)]),
        "hollow_menos": dict(draw=d_menos, dmg="crack", pat=p_veins(False), pat_rel=p_veins(True), acc=hx("ff4050"),
                             anim=[a_smoke(40, 214, 33, 4, 10, hx("2e2e38"))],
                             anim_rel=[a_pulse(circ(5, 22, 6.5), hx("ffd0c0"), 0.7), a_sparkle(0, 14, 14, 30, 8, WHITE, hx("ff4050"))]),
        "hooleer": dict(draw=d_hooleer, dmg="bleed", pat=p_ooze, pat_rel=p_veins(True), acc=hx("ff6020"),
                        anim=[a_drips([(58, 33), (131, 33), (199, 33)], hx("2e2438"), 2), a_pulse(circ(26, 26, 7.5), hx("ffd050"), 0.35)],
                        anim_rel=[a_pulse(circ(26, 26, 7.5), hx("ff3040"), 0.6), a_aura(ell(24, 26, 14, 11), hx("ff3040"), 0.2)]),
        "runuganga": dict(draw=d_runuganga, dmg="crack", pat=p_sand, pat_rel=p_wind, acc=hx("eed096"),
                          anim=[a_fall(48, 212, 32, 3, 18, SAND[1]), a_fall(212, 255, 30, 15, 10, SAND[2], seed=52)],
                          anim_rel=[a_wind(0, 255, 0, 45, 30, SAND[1]), a_fall(48, 212, 32, 3, 18, SAND[1])]),
        "hollow_adjuchas": dict(draw=d_adjuchas, dmg="crack", pat=p_veins(False), pat_rel=p_veins(True), acc=hx("ff4050"),
                                anim=[a_motes(40, 212, 33, 4, 8, hx("ff4050"))],
                                anim_rel=[a_aura(rect(46, 11, 210, 15), hx("ff4050"), 0.15)]),
        "hollow_small": dict(draw=d_hollow_small, dmg="bleed", pat=p_veins(False), pat_rel=p_veins(True), acc=hx("ff4050"),
                             anim=[a_smoke(222, 234, 18, 16, 8, hx("1a0306"))],
                             anim_rel=[a_smoke(222, 234, 18, 16, 12, hx("1a0306")), a_aura(circ(20, MY, 13), hx("ff4050"), 0.12)]),
        "pit_champion": dict(draw=d_pit_champion, dmg="bleed", pat=p_veins(False), acc=hx("e0a060"),
                             anim=[a_glint([(22 + math.cos(a) * 16, MY + math.sin(a) * 16) for a in np.linspace(-2.6, 0.6, 20)])]),
    }


DESIGNS = design_table()


# ============================================================================= atlases
def clear_text_rows(L):
    """Keep the name (frame rows 0 to NAME_ROW+9) and title (TITLE_ROW on) readable over the text column: nothing in
    those rows, and only dark pixels in the row just inside each (where a descender's outline can fall)."""
    band = M()
    band[0:NAME_ROW + 9, COL0:COL1 + 1] = True
    band[TITLE_ROW:, COL0:COL1 + 1] = True
    L.erase(band)
    edge = M()
    edge[NAME_ROW + 9, COL0:COL1 + 1] = True
    edge[TITLE_ROW - 1, COL0:COL1 + 1] = True
    luma = L.a[..., 0] * 0.3 + L.a[..., 1] * 0.59 + L.a[..., 2] * 0.11
    L.erase(edge & (luma > 70))


def drop_shadow(back, front):
    sil = back.opaque() | front.opaque()
    s1 = shift(sil, 1, 1) & ~sil
    s2 = shift(sil, 2, 2) & ~sil & ~s1
    back.blend(s1, (0, 0, 0, 255), 0.55)
    back.blend(s2, (0, 0, 0, 255), 0.22)


def bed_of(art):
    if art in ("soul", "captain_soi_fon", "captain_byakuya", "captain_hitsugaya", "captain_kenpachi", "captain_yamamoto", "jidanbo"):
        return BED_SOUL
    if art.startswith(("espada", "privaron", "arrancar")):
        return BED_ARR
    return BED_HOL


def build(art):
    d = DESIGNS[art]
    rows = {}
    seed = sum(ord(c) for c in art)
    tm = track_mask()
    for rel in (False, True):
        back, front, glow = Layer(), Layer(), Layer()
        d["draw"](back, front, glow, rel)
        front.erase(tm)
        sil = (back.opaque() | front.opaque()) & ~tm
        if rel:
            halo(glow, sil, d["acc"], 120, 50)
            glow.blend(track_rim(), d["acc"], 0.5)
        track_bed(back, bed_of(art))
        front.paint(track_rim(), INK)
        glow.erase(tm)
        drop_shadow(back, front)
        o = G["ROW_RELEASED"] if rel else 0
        rows[G["ROW_BACK"] + o], rows[G["ROW_FRONT"] + o], rows[G["ROW_GLOW"] + o] = back, front, glow
        for s, L in enumerate(damage_rows(sil, d["dmg"], seed + (7 if rel else 0))):
            L.erase(tm)
            rows[G["ROW_DAMAGE"] + (NDMG if rel else 0) + s] = L
    for key, row in (("pat", G["ROW_PATTERN"]), ("pat_rel", G["ROW_PATTERN_RELEASED"])):
        L = Layer()
        (d.get(key) or d["pat"])(L)
        rows[row] = L
    for key, row in (("anim", G["ROW_ANIM"]), ("anim_rel", G["ROW_ANIM_RELEASED"])):
        frames = [Layer() for _ in range(NANIM)]
        for fn in d.get(key) or d.get("anim") or []:
            fn(frames)
        for f in range(NANIM):
            frames[f].erase(tm)
            rows[row + f] = frames[f]
    return rows


def atlas_image(rows):
    im = Image.new("RGBA", (FW, FH * ROWS), (0, 0, 0, 0))
    pats = (G["ROW_PATTERN"], G["ROW_PATTERN_RELEASED"])
    for r, L in rows.items():
        if r not in pats:
            clear_text_rows(L)
        im.alpha_composite(L.image(), (0, r * FH))
    return im


# ============================================================================= badges (16 x 16)
def badge_pit():
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    p = im.load()
    for y in range(16):
        for x in range(16):
            d = (x - 7.5) ** 2 + (y - 8.5) ** 2
            if d <= 42:
                c = mixc(hx("f6c870"), hx("7a4a10"), (x + y) / 30)
                if 12 <= d <= 18:
                    c = hx("5a3408")
                if d <= 3:
                    c = hx("ffe8a0")
                p[x, y] = tuple(int(v) for v in c[:3]) + (255,)
    for i in range(5):
        p[11 + i // 2, 5 - i] = (200, 184, 154, 255)
    p[14, 1] = (240, 232, 214, 255)
    return outline16(im)


def badge_tide():
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    p = im.load()
    for y in range(16):
        for x in range(16):
            if (x - 7.5) ** 2 + (y - 6.5) ** 2 <= 36:
                c = mixc(hx("ff6a4a"), hx("8a0a14"), (x + y) / 26)
                p[x, y] = tuple(int(v) for v in c[:3]) + (255,)
    for (x, y) in ((5, 5), (9, 7), (6, 9), (10, 4)):
        p[x, y] = (122, 8, 16, 255)
    for x in range(1, 15):
        h = 12 + int(round(math.sin(x * 0.7) * 1.5))
        for y in range(h, 15):
            p[x, y] = (216, 208, 184, 255) if y == h else (168, 158, 134, 255)
    return outline16(im)


def outline16(im):
    p = im.load()
    w, h = im.size
    edge = []
    for y in range(h):
        for x in range(w):
            if p[x, y][3] == 0 and any(0 <= x + dx < w and 0 <= y + dy < h and p[x + dx, y + dy][3] > 0
                                       for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                edge.append((x, y))
    for (x, y) in edge:
        p[x, y] = (8, 7, 10, 255)
    return im


# ============================================================================= preview (mirrors BossBarRenderer.draw)
def rgb(v):
    return ((v >> 16) & 255, (v >> 8) & 255, v & 255)


def argb(v):
    return ((v >> 16) & 255, (v >> 8) & 255, v & 255, (v >> 24) & 255)


def lerp(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def blend_rect(im, x0, y0, x1, y1, col):
    if x1 <= x0 or y1 <= y0:
        return
    im.alpha_composite(Image.new("RGBA", (x1 - x0, y1 - y0), col if len(col) == 4 else col + (255,)), (x0, y0))


def atlas_row(atlas, row, u=0, w=FW, v0=0, h=FH, a=1.0):
    im = atlas.crop((u, row * FH + v0, u + w, row * FH + v0 + h))
    if a < 1.0:
        im.putalpha(im.getchannel("A").point(lambda q: int(round(q * a))))
    return im


def font(px):
    for name in ("arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, px)
        except OSError:
            pass
    try:
        return ImageFont.load_default(size=px)
    except TypeError:
        return ImageFont.load_default()


S = 2  # preview scale


def text_outlined(d, cx, top_, s, fill, outline, f, maxw):
    w = d.textlength(s, font=f)
    if w > maxw:
        f = font(max(6, int(f.size * maxw / w)))
        w = d.textlength(s, font=f)
    x = cx - w / 2
    for dx in (-S, 0, S):
        for dy in (-S, 0, S):
            if dx or dy:
                d.text((x + dx, top_ + dy), s, font=f, fill=outline)
    d.text((x, top_), s, font=f, fill=fill)


ATLAS_CACHE = {}


def load_atlas(art):
    if art not in ATLAS_CACHE:
        ATLAS_CACHE[art] = Image.open(os.path.join(OUT, art + ".png")).convert("RGBA")
    return ATLAS_CACHE[art]


def compose(skin, style, progress, ghost, phase, phases, marks, flash=0.0, t=1.37, badge=None):
    """One bar at 1x in a cell exactly INCREMENT tall, the renderer's layer order. Returns (image, slot y, track centre x, room)."""
    atlas = load_atlas(style["art"])
    im = Image.new("RGBA", (FW, G["INCREMENT"]), (0, 0, 0, 0))
    oy = -G["FRAME_DY"]
    fx, fy = 0, oy + G["FRAME_DY"]
    tx, ty = fx + TX, fy + TY
    rel = phase > 1
    off = G["ROW_RELEASED"] if rel else 0
    im.alpha_composite(atlas_row(atlas, G["ROW_BACK"] + off), (fx, fy))
    fill_w = int(round(progress * TW))
    ghost_w = int(round(max(ghost, progress) * TW))
    if ghost_w > fill_w:
        blend_rect(im, tx + fill_w, ty, tx + ghost_w, ty + TH, argb(style["ghost"] or skin["ghost"]))
    if fill_w > 0:
        for r in range(TH):
            c = lerp(rgb(style["top"]), rgb(style["bottom"]), r / (TH - 1))
            if r == 0:
                c = lerp(c, (255, 255, 255), G["SHEEN"])
            blend_rect(im, tx, ty + r, tx + fill_w, ty + r + 1, c)
        speed = skin["scroll_rel"] if rel else skin["scroll"]
        u = int(math.floor(t * speed)) % PERIOD
        prow = G["ROW_PATTERN_RELEASED"] if rel else G["ROW_PATTERN"]
        im.alpha_composite(atlas_row(atlas, prow, u, fill_w, TY, TH), (tx, ty))
        if skin["sheen_period"] > 0 and fill_w >= 3:
            p = (t % skin["sheen_period"]) / skin["sheen_period"] / G["SHEEN_SWEEP"]
            if p < 1:
                SW = G["SHEEN_W"]
                bx = tx - SW - 2 + int(round(p * (TW + TH + SW + 4)))
                core = (255, 255, 255, int(round(skin["sheen_alpha"] * 255)))
                soft = (255, 255, 255, int(round(skin["sheen_alpha"] * 0.4 * 255)))
                for r in range(TH):
                    x0 = bx + (TH - 1 - r)
                    for (a0, a1, c) in ((x0 - 2, x0, soft), (x0, x0 + SW, core), (x0 + SW, x0 + SW + 1, soft)):
                        blend_rect(im, max(a0, tx), ty + r, min(a1, tx + fill_w), ty + r + 1, c)
        if fill_w < TW:
            blend_rect(im, tx + fill_w - 1, ty, tx + fill_w, ty + TH, lerp(rgb(style["top"]), (255, 255, 255), 0.7))
            if fill_w > 1:
                blend_rect(im, tx + fill_w - 2, ty, tx + fill_w - 1, ty + TH, lerp(rgb(style["top"]), (255, 255, 255), 0.4) + (115,))
    for i in range(1, 10):
        x = tx + i * TW // 10
        blend_rect(im, x, ty + 1, x + 1, ty + TH - 1, argb(skin["tick"]))
    if flash > 0:
        blend_rect(im, tx, ty, tx + TW, ty + TH, (255, 255, 255, int(flash * 0.85 * 255)))
    im.alpha_composite(atlas_row(atlas, G["ROW_FRONT"] + off), (fx, fy))
    if skin["damage"]:
        stage = -1
        for i, at in enumerate(G["DAMAGE_AT"]):
            if progress <= at:
                stage = i
        if stage >= 0:
            im.alpha_composite(atlas_row(atlas, G["ROW_DAMAGE"] + (NDMG if rel else 0) + stage), (fx, fy))
    fps = skin["fps_rel"] if rel else skin["fps"]
    arow = G["ROW_ANIM_RELEASED"] if rel else G["ROW_ANIM"]
    im.alpha_composite(atlas_row(atlas, arow + int(math.floor(t * fps)) % NANIM), (fx, fy))
    period = skin["glow_period"] * (G["RELEASED_PULSE"] if rel else 1)
    breath = 0.5 + 0.5 * math.sin(t * math.pi * 2 / max(0.1, period))
    lo = (skin["glow_min"] + skin["glow_max"]) / 2 if rel else skin["glow_min"]
    im.alpha_composite(atlas_row(atlas, G["ROW_GLOW"] + off, a=lo + (skin["glow_max"] - lo) * breath), (fx, fy))
    for m in marks:
        if 0 < m < 1:
            x = tx + int(round(m * TW))
            blend_rect(im, x, ty - 1, x + 1, ty + TH + 1, argb(skin["notch"]))
    badge_w = 0
    if badge:
        badge_w = G["BADGE"]
        im.alpha_composite(Image.open(os.path.join(OUT, "badge_" + badge + ".png")).convert("RGBA"), (fx + G["BADGE_X"], fy + G["BADGE_Y"]))
    pips_w = 0
    if phases > 1:
        P, gap = G["PIP"], G["PIP_GAP"]
        pips_w = phases * (P + gap) - gap
        px, py = tx + TW - pips_w, oy + G["TITLE_DY"] + 1
        rows_ = ["..O..", ".OFO.", "OFFFO", ".OFO.", "..O.."]
        for i in range(phases):
            fill = rgb(style["top"]) + (255,) if i < phase else argb(skin["pipoff"])
            for j, row in enumerate(rows_):
                for k, ch in enumerate(row):
                    if ch == "O":
                        im.putpixel((px + i * (P + gap) + k, py + j), rgb(skin["outline"]) + (255,))
                    elif ch == "F":
                        im.putpixel((px + i * (P + gap) + k, py + j), fill)
    room = TW - 2 * (max(pips_w, badge_w) + 4)
    return im, oy, tx + TW // 2, room


def draw_bar(sheet, x, y, it, t):
    skin, style = it["skin"], it["style"]
    im, oy, tcx, room = compose(skin, style, it["prog"], it["ghost"], it["phase"], it["phases"], it["marks"], it.get("flash", 0.0), t,
                                it.get("badge"))
    big = im.resize((im.width * S, im.height * S), Image.NEAREST)
    d = ImageDraw.Draw(big)
    f = font(8 * S)
    text_outlined(d, tcx * S, (oy + G["NAME_DY"]) * S - S, it["name"], rgb(skin["name"]), rgb(skin["outline"]), f, (TW - 4) * S)
    trgb = lerp(rgb(style["top"]), (255, 255, 255), 0.25) if it["isp"] else rgb(skin["title"])
    text_outlined(d, tcx * S, (oy + G["TITLE_DY"]) * S - S, it["title"], trgb, rgb(skin["outline"]), f, room * S)
    sheet.alpha_composite(big, (x, y))


def preview_items():
    sk = skins()
    tab = table()
    lg = lang()
    ph = npc_phases()

    def tr(key, *args):
        s = lg.get(key, key)
        for a in args:
            s = s.replace("%s", a, 1)
        return s

    def name_of(i):
        return lg.get("bossbar.bleachmod.name." + i) or lg.get("entity.bleachmod." + i, i)

    items = []
    hollow_cls = {"grand_fisher": "1", "hooleer": "2", "runuganga": "2"}
    for e in tab:
        marks = ph.get(e["id"], [])
        enr = e["id"] in hollow_cls
        title = lg.get("bossbar.bleachmod.title." + e["id"]) or tr("encounter.bleachmod.class." + hollow_cls.get(e["id"], "4"))
        base = dict(skin=sk[e["family"]], style=e, name=name_of(e["id"]))
        if enr:
            marks = [0.3]
        items.append(dict(base, title=title, isp=False, prog=0.62, ghost=0.74, phase=1, phases=len(marks) + 1, marks=marks))
        if marks:
            n = len(marks) + 1
            label = lg.get("bossbar.bleachmod.phase.%s.%d" % (e["id"], n)) or lg.get("bossbar.bleachmod.phase.%s.2" % e["id"])
            if enr:
                label = lg["bossbar.bleachmod.phase.enraged"]
            items.append(dict(base, title=label or "Released", isp=True, prog=0.2, ghost=0.28, phase=n, phases=n, marks=marks))
    red = dict(id="x", family="HOLLOW", art="hollow_adjuchas", top=0xFF6A6A, bottom=0x8A0E18, ghost=0)
    yellow = dict(id="x", family="HOLLOW", art="hollow_menos", top=0xFFE680, bottom=0xB08A10, ghost=0)
    small = dict(id="x", family="HOLLOW", art="hollow_small", top=0xFF6A6A, bottom=0x8A0E18, ghost=0)
    pit = dict(id="x", family="HOLLOW", art="pit_champion", top=0xFF6A6A, bottom=0x8A0E18, ghost=0)
    H = sk["HOLLOW"]
    items.append(dict(skin=H, style=pit, name="Gorrak the Unbowed", badge="pit",
                      title=tr("bossbar.bleachmod.title.pit", lg["encounter.bleachmod.class.3"]), isp=False, prog=0.6, ghost=0.72,
                      phase=1, phases=1, marks=[]))
    items.append(dict(skin=H, style=red, name=lg.get("entity.bleachmod.adjuchas_grimmjow", "Adjuchas"), badge="tide",
                      title=tr("bossbar.bleachmod.title.tide", lg["encounter.bleachmod.class.3"]), isp=False, prog=0.6, ghost=0.72,
                      phase=1, phases=1, marks=[]))
    items.append(dict(skin=H, style=red, name="Adjuchas", title=lg["bossbar.bleachmod.phase.enraged"], isp=True, prog=0.18, ghost=0.3,
                      phase=2, phases=2, marks=[0.3]))
    items.append(dict(skin=H, style=yellow, name=lg.get("entity.bleachmod.gillian", "Gillian"),
                      title=tr("bossbar.bleachmod.title.encounter", lg["encounter.bleachmod.class.2"], lg["encounter.bleachmod.gap.dangerous"]),
                      isp=False, prog=0.6, ghost=0.72, phase=1, phases=2, marks=[0.3]))
    items.append(dict(skin=H, style=yellow, name=lg.get("entity.bleachmod.gillian", "Gillian"), title=lg["bossbar.bleachmod.phase.enraged"],
                      isp=True, prog=0.22, ghost=0.34, phase=2, phases=2, marks=[0.3]))
    items.append(dict(skin=H, style=small, name="Hollow", title=lg["encounter.bleachmod.class.1"], isp=False, prog=0.45,
                      ghost=0.5, phase=1, phases=2, marks=[0.3]))
    items.append(dict(skin=H, style=small, name="Hollow", title=lg["bossbar.bleachmod.phase.enraged"], isp=True, prog=0.12,
                      ghost=0.2, phase=2, phases=2, marks=[0.3]))
    items.append(dict(skin=sk["SOUL"], style=dict(id="soul_reaper", family="SOUL", art="soul", top=0xFFFFFF, bottom=0x9A9AA4, ghost=0),
                      name="Soul Reaper", title=lg["bossbar.bleachmod.title.family.soul"], isp=False, prog=0.6, ghost=0.72, phase=1,
                      phases=1, marks=[]))
    items.append(dict(skin=sk["ARRANCAR"], style=dict(id="arrancar", family="ARRANCAR", art="arrancar", top=0xD0A0FF, bottom=0x5A2A9A, ghost=0),
                      name="Arrancar", title=lg["bossbar.bleachmod.title.family.arrancar"], isp=False, prog=0.6, ghost=0.72, phase=1,
                      phases=1, marks=[]))
    return items


def backdrop(w, h, cave):
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    for yy in range(h):
        c = lerp((34, 30, 36), (14, 12, 16), yy / h) if cave else lerp((132, 176, 230), (170, 206, 240), (yy % 400) / 400)
        d.line([(0, yy), (w, yy)], fill=c + (255,))
    if cave:
        rng = random.Random(2)
        for _ in range(w * h // 900):
            x, y = rng.randrange(w), rng.randrange(h)
            d.rectangle([x, y, x + S * 3, y + S * 2], fill=(46, 42, 48, 255))
    return im


def preview(out_path):
    """Bars stacked exactly one INCREMENT apart, as the game stacks them: overlap between neighbours shows here."""
    items = preview_items()
    pad = 6
    cell_w, cell_h = (FW + 2 * pad) * S, G["INCREMENT"] * S
    top_pad = 12 * S
    sheet = Image.new("RGBA", (cell_w * 2, top_pad + cell_h * len(items) + 8), (0, 0, 0, 255))
    sheet.alpha_composite(backdrop(cell_w, sheet.height, False), (0, 0))
    sheet.alpha_composite(backdrop(cell_w, sheet.height, True), (cell_w, 0))
    for i, it in enumerate(items):
        for col in (0, 1):
            draw_bar(sheet, col * cell_w + pad * S, top_pad + i * cell_h, it, 1.37 + col * 0.53)
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    sheet.convert("RGB").save(out_path)
    return len(items)


def silhouette(out_path, arts):
    """Back and front rows filled black on white, closed beside released, every art."""
    sc = 1
    gap = 6
    sheet = Image.new("RGB", ((FW + gap) * 2 * sc + 4, (FH + gap) * len(arts) * sc), (255, 255, 255))
    for i, art in enumerate(arts):
        atlas = load_atlas(art)
        for j, off in enumerate((0, G["ROW_RELEASED"])):
            a = np.array(atlas_row(atlas, G["ROW_BACK"] + off))[..., 3] > 140
            a |= np.array(atlas_row(atlas, G["ROW_FRONT"] + off))[..., 3] > 140
            im = Image.fromarray(np.where(a, 0, 255).astype(np.uint8), "L").convert("RGB")
            sheet.paste(im.resize((FW * sc, FH * sc), Image.NEAREST), (j * (FW + gap) * sc + 2, i * (FH + gap) * sc + gap // 2))
    sheet.save(out_path)


def main():
    os.makedirs(OUT, exist_ok=True)
    arts = sorted(set([e["art"] for e in table()] + fallback_arts()))
    missing = [a for a in arts if a not in DESIGNS]
    if missing:
        print("Atlases named in BossBarStyles but not drawn:", missing)
        return 1
    only = sys.argv[1:]
    for art in arts:
        if only and art not in only and os.path.exists(os.path.join(OUT, art + ".png")):
            continue
        atlas_image(build(art)).save(os.path.join(OUT, art + ".png"))
    stale = [f for f in os.listdir(OUT) if f.endswith(".png") and not f.startswith("badge_") and f[:-4] not in arts]
    for f in stale:
        os.remove(os.path.join(OUT, f))
    badge_pit().save(os.path.join(OUT, "badge_pit.png"))
    badge_tide().save(os.path.join(OUT, "badge_tide.png"))
    n = preview(os.path.join(PREVIEW_DIR, "bossbars.png"))
    silhouette(os.path.join(PREVIEW_DIR, "bossbars_silhouette.png"), arts)
    os.makedirs(os.path.dirname(SHEET_COPY), exist_ok=True)
    Image.open(os.path.join(PREVIEW_DIR, "bossbars.png")).save(SHEET_COPY)
    print(f"Wrote {len(arts)} atlases and 2 badges to {OUT}; preview of {n} bars in {PREVIEW_DIR}; removed {stale}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
