"""Boss bar atlases for the Bleach boss bars, plus preview sheets.

    python ModSource/tools/textures/bossbars.py
    python ModSource/tools/textures/bossbars.py --focus out.png art [art ...]   (only these atlases, enlarged sheet)

Writes (all drawn by code, deterministic, nothing downloaded or traced):
  assets/bleachmod/textures/gui/bossbar/<art>.png      one atlas per boss look (see BossBarRenderer for the rows):
                                                       back, front, glow, the same released, fill pattern (closed
                                                       and released), damage stages (closed and released), animation
                                                       frames (closed and released)
  assets/bleachmod/textures/gui/bossbar/badge_<c>.png  small context badges (Proving Pit gong, Hollow tide moon)
  tools/preview/bossbars.png                           every bar composed exactly as the game draws it (same layers,
                                                       a mid-animation frame), stacked at the in-game increment, on a
                                                       sky strip and a cave strip
  tools/preview/bossbars_silhouette.png                every frame filled black, closed beside released

The look: a long, plain, heavy bar in the manner of a Souls boss bar, drawn the way vanilla draws its own GUI. A wide
track in a thin frame; the frame is one material in three flat tones (light top and left edges, dark bottom and right
edges), an ink outline, nothing smooth. Nothing is stuck on the ends: no heads, masks, weapons or creatures. A boss is
told from another by its frame's material and colour, the few pixels of its end pieces (part of the frame itself), its
inlay, the small crest centred on the top rail (division number, Espada number, Hollow hole), its fill colour and fill
texture, and by what its second phase does to the same frame (cracks, embers, frost, lit inlay, a lower rail).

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
TX1, TY1 = TX + TW - 1, TY + TH - 1
COL0, COL1 = TX, TX1                         # the text column (name and title are centred over the track, 2 short of it each side)
CX2 = 2 * TX + TW - 1                        # twice the track's centre column: x and CX2 - x mirror each other
CXL = CX2 // 2                               # the left one of the two centre columns
# The frame box: an ink outline, a rail RAIL pixels thick, the track's one-pixel ink rim, the track.
RAIL = 4
BX0, BX1 = TX - RAIL - 2, TX1 + RAIL + 2     # outline columns
BY0, BY1 = TY - RAIL - 2, TY1 + RAIL + 2     # outline rows
PL, PR = BX0 + 1, BX1 - 1                    # first and last column of the box body
PE = PL + RAIL - 1                           # last column of the box's left end
R0, R2 = BY0 + 1, BY0 + RAIL                 # top rail: first (light) and last (dark) row
B0, B2 = BY1 - RAIL, BY1 - 1                 # bottom rail: first and last row
R1, B1 = R0 + 1, B2 - 1                      # the rows an inlay runs in (second from the outside)
CREST_Y = NAME_ROW + 10                      # top row of the centre crest: the first row under the name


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
YY, XX = np.mgrid[0:FH, 0:FW]


def hx(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def mixc(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3)) + (255,)


def M():
    return np.zeros((FH, FW), bool)


def rect(x0, y0, x1, y1):
    """Inclusive on all four sides."""
    m = M()
    m[max(0, int(y0)):max(0, int(y1) + 1), max(0, int(x0)):max(0, int(x1) + 1)] = True
    return m


def dots(pts):
    m = M()
    for x, y in pts:
        if 0 <= x < FW and 0 <= y < FH:
            m[int(y), int(x)] = True
    return m


def art(rows, x0, y0):
    """Masks of a small picture written as text, one per character used ('.' and ' ' are empty)."""
    out = {}
    for j, row in enumerate(rows):
        for k, ch in enumerate(row):
            if ch in ". ":
                continue
            x, y = x0 + k, y0 + j
            if 0 <= x < FW and 0 <= y < FH:
                out.setdefault(ch, M())[y, x] = True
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


def ring(m, diag=False):
    return dil(m, diag) & ~m


def mirror(m):
    """The mask mirrored left to right around the track's centre."""
    return m[:, ::-1] if CX2 == FW - 1 else np.roll(m[:, ::-1], CX2 - (FW - 1), axis=1)


def both(m):
    return m | mirror(m)


def from_centre():
    """How far a column is from the track's centre: 0 for the two centre columns, 1 for the next pair, and so on."""
    return (np.abs(2 * XX - CX2) - 1) // 2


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

    def opaque(self):
        return self.a[..., 3] > 8

    def image(self):
        return Image.fromarray(np.clip(np.round(self.a), 0, 255).astype(np.uint8), "RGBA")


# ============================================================================= materials (light, middle, dark)
def mat(light, mid, dark):
    return (hx(light), hx(mid), hx(dark))


INK = hx("08070a")
WHITE = hx("f6f6f2")
STEEL = mat("5e6070", "363842", "1a1b22")       # black steel: the Gotei 13
LACQUER = mat("4c475a", "27242f", "121117")     # black lacquer
IRON = mat("90949e", "5c606a", "34373f")        # bare rough iron
SILVER = mat("f4f6fa", "bec6d2", "7a8290")
GOLD = mat("ffe890", "dcae3c", "8a5e14")
BONE = mat("f8f2e0", "d6cbb0", "968b71")        # Arrancar white
OLDBONE = mat("dccfae", "ad9c78", "6c5e42")     # Hollow mask bone
CHARWOOD = mat("644c3a", "3a2b21", "1c120e")
ASH = mat("3e3836", "211c1b", "0e0b0a")         # burned black
ICE = mat("dcf6ff", "88c2e2", "3e78a8")
STONE = mat("e8e6dc", "b6b4a8", "76746c")
SANDSTONE = mat("f2dca6", "cfae74", "8e6e40")
HIDE = mat("7c5c3e", "4e3824", "2a1c10")
VOID = mat("4e485a", "25212d", "0e0c12")        # black fur, black cloak
CHITIN = mat("5e4874", "32263f", "17111f")
BRONZE = mat("e8b070", "a8702c", "5e3a10")

PETAL = [hx("fff4f8"), hx("ffc8dc"), hx("f492b6"), hx("c85888")]
FIRE = [hx("fff6c0"), hx("ffd04a"), hx("ff8a20"), hx("d83a0a"), hx("7a1404")]
EMBER = hx("ff7a1a")
BLOOD = hx("c01020")
RED = hx("ff3040")


# ============================================================================= the frame
RECESS = rect(TX - 1, TY - 1, TX1 + 1, TY1 + 1)          # the track and its ink rim


def track_mask():
    return rect(TX, TY, TX1, TY1)


def crack(x, under, s=1):
    """A break in a rail at column x: (the chip out of its outer edge, the stepped crack running inward)."""
    if under:
        chip = rect(x - 1, B2, x + 1, B2)
        line = dots([(x, B2 - 1), (x, B2 - 2), (x + s, B2 - 2), (x + s, B2 - 3)][:RAIL])
    else:
        chip = rect(x - 1, R0, x + 1, R0)
        line = dots([(x, R0 + 1), (x, R0 + 2), (x + s, R0 + 2), (x + s, R0 + 3)][:RAIL])
    return chip, line


def tones(m):
    """Vanilla GUI shading of a flat shape: 0 where its top or left side is open, 2 where its bottom or right is, else 1."""
    up, lf = m & ~shift(m, 0, 1), m & ~shift(m, 1, 0)
    dn, rt = m & ~shift(m, 0, -1), m & ~shift(m, -1, 0)
    t = np.ones((FH, FW), int)
    t[(dn | rt) & ~(up | lf)] = 2
    t[(up | lf) & ~(dn | rt)] = 0
    return t


class Frame:
    """A bar's frame: the box around the track plus whatever small pieces a boss adds, shaded as one object."""

    def __init__(self, base):
        self.base = base
        self.pals = []
        self.mat = np.zeros((FH, FW), int)      # 1 + index into pals; 0 = nothing
        self.grp = np.zeros((FH, FW), int)      # pieces of one group are shaded as one shape
        self.groups = 1
        self.flat = []                          # (mask, colour, alpha): flat pixels over the shading
        self.lights = []                        # (mask, colour): the glow layer
        self.add(rect(PL, R0, PR, B2))

    def _pal(self, m):
        for i, p in enumerate(self.pals):
            if p is m:
                return i + 1
        self.pals.append(m)
        return len(self.pals)

    def add(self, m, material=None, raised=False):
        """More of the frame. A raised piece is shaded as its own shape (a plate set on the frame)."""
        self.mat[m] = self._pal(material or self.base)
        if raised:
            self.groups += 1
            self.grp[m] = self.groups
        else:
            self.grp[m] = 1

    def recolour(self, m, material):
        """Another material for a part of the frame, shaded with it (a fitting, a band)."""
        self.mat[m & (self.mat > 0)] = self._pal(material)

    def cut(self, m):
        self.mat[m] = 0
        self.grp[m] = 0

    def dot(self, m, c, a=1.0, base=False):
        """Flat pixels over the shading. base: only on the frame itself, never on a raised piece (the crest)."""
        self.flat.append((m, c, a, base))

    def lit(self, m, c, base=False):
        self.lights.append((m, c, base))

    def sil(self):
        return self.mat > 0

    # ---- pieces
    def piece(self, rows, x, y, key=None, anchor="r", sym=True, raised=False):
        """A small picture: x is its right column (anchor "r"), left column ("l") or it is centred ("c"). key maps a
        character to a material, or to a flat colour laid over the base material. sym mirrors it to the other end."""
        w = max(len(r) for r in rows)
        x0 = x - w + 1 if anchor == "r" else x if anchor == "l" else CXL + 1 - w // 2
        key = key or {}
        for ch, m in art(rows, x0, y).items():
            if sym:
                m = both(m)
            v = key.get(ch, self.base)
            if isinstance(v[0], tuple):
                self.add(m, v, raised)
            else:
                self.add(m, self.base, raised)
                self.dot(m, v)

    def posts(self, w=3, up=2, down=2, material=None):
        """Heavier ends: the end of the box widened by w columns and raised by up / down rows."""
        m = both(rect(PL - w, R0 - up, PE, B2 + down))
        self.add(m, material)
        return m

    def inlay(self, c, on=0, off=0, rows=None, inset=4, lit=None):
        """A line let into the middle row of each rail; on / off makes it a dashed line, mirrored about the centre."""
        m = M()
        for r in (rows or (R1, B1)):
            m |= rect(TX + inset, r, TX1 - inset, r)
        if on:
            m &= (from_centre() % (on + off)) < on
        m &= self.sil()
        self.dot(m, c, base=True)
        if lit is not None:
            self.lit(m, lit, base=True)
        return m

    def studs(self, ks, c, rows=None, w=2):
        """Rivets on the rails, at the given distances from the centre, both sides."""
        m = M()
        k = from_centre()
        for r in (rows or (R1, B1)):
            for d in ks:
                m |= (YY == r) & (k >= d) & (k < d + w)
        self.dot(m & self.sil(), c, base=True)

    def cracks(self, ks, lit=None, dark=INK):
        """Breaks in the rails at the given distances from the centre (negative: left of it), alternately in the top
        and the bottom rail: a chip out of the outer edge and a stepped crack running in from it. A lit crack shows
        its colour (and on the glow layer)."""
        for i, d in enumerate(ks):
            x = CXL + 1 + d if d >= 0 else CXL + d
            chip, line = crack(x, i % 2 == 1, 1 if d >= 0 else -1)
            self.dot(chip | line, dark, base=True)
            if lit is not None:
                self.dot(line, lit, base=True)
                self.lit(line, lit, base=True)

    def render(self, front, glow):
        self.cut(RECESS)
        sil = self.sil()
        for gid in np.unique(self.grp[sil]):
            gm = sil & (self.grp == gid)
            t = tones(gm)
            for i, pal in enumerate(self.pals):
                pm = gm & (self.mat == i + 1)
                for k in range(3):
                    front.paint(pm & (t == k), pal[k])
        front.paint(ring(sil) & ~RECESS, INK)
        plain = self.grp == 1
        for m, c, a, base in self.flat:
            front.blend(m & ~RECESS & (plain if base else True), c, a)
        for m, c, base in self.lights:
            glow.paint(m & ~RECESS & (plain if base else True), c)
        return sil


# ---- crests: a small plate centred on the top rail
# Division numbers as the captains wear them (kanji, black on the white of the haori), six rows tall, heavy strokes.
KANJI = {
    1: ["........", "........", "########", "########", "........", "........"],
    2: ["........", ".######.", "........", "........", "########", "........"],
    6: ["...##...", "########", "........", "..#..#..", ".##..##.", "##....##"],
    10: ["...##...", "...##...", "########", "########", "...##...", "...##..."],
    11: ["..##..........", "..##..........", "######..######", "######..######", "..##..........", "..##.........."],
}
# Espada numbers: heavy numerals. Privaron numbers: the same in a lighter hand (three to a plaque).
DIGIT = {
    "1": ["..##..", ".###..", "..##..", "..##..", "..##..", ".####."],
    "4": ["##..##", "##..##", "##..##", "######", "....##", "....##"],
    "5": ["######", "##....", "#####.", "....##", "....##", "#####."],
    "6": [".#####", "##....", "#####.", "##..##", "##..##", ".####."],
}
SMALL = {
    "0": [".##.", "#..#", "#..#", "#..#", "#..#", ".##."],
    "1": [".##.", "..#.", "..#.", "..#.", "..#.", ".###"],
    "3": ["###.", "...#", ".##.", "...#", "...#", "###."],
    "5": ["####", "#...", "###.", "...#", "...#", "###."],
    "7": ["####", "...#", "..#.", "..#.", ".#..", ".#.."],
}


def digits(s):
    rows = [""] * 6
    for i, ch in enumerate(s):
        for j in range(6):
            rows[j] += ("." if i else "") + SMALL[ch][j]
    return rows


PAPER = mat("ffffff", "ecece4", "b2b2ac")       # the white of a captain's haori


def crest_plate(F, glyph, plate, ink=INK, lit=None):
    """A plaque with a glyph in ink: it stands a few rows above the frame and reaches down to the track's rim,
    breaking the top rail."""
    w = len(glyph[0]) + 4
    x0 = CXL + 1 - w // 2
    m = rect(x0, CREST_Y, x0 + w - 1, R2)
    F.add(m, plate, raised=True)
    gm = art(glyph, x0 + 2, CREST_Y + 1).get("#", M())
    F.dot(gm, ink)
    if lit is not None:
        F.lit(gm, lit)
    return m


def crest_hole(F, ring_mat, lit=None, hole=INK):
    """The Hollow hole: a ring of bone around nothing."""
    rows = [".######.",
            "##oooo##",
            "#oooooo#",
            "#oooooo#",
            "#oooooo#",
            "#oooooo#",
            "##oooo##",
            "########"]
    x0 = CXL + 1 - 4
    ms = art(rows, x0, CREST_Y)
    F.add(ms["#"] | ms["o"], ring_mat, raised=True)
    F.dot(ms["o"], hole)
    if lit is not None:
        core = art(["....", ".##.", ".##.", "...."], x0 + 2, CREST_Y + 2)["#"]
        F.dot(core, lit)
        F.lit(ms["o"], lit)
    return ms["#"] | ms["o"]


def crest_gem(F, setting, gem, lit=None):
    """A cut stone in a setting."""
    rows = ["..####..",
            ".##oo##.",
            "##oooo##",
            "#oooooo#",
            "#oooooo#",
            "##oooo##",
            ".##oo##.",
            "..####.."]
    x0 = CXL + 1 - 4
    ms = art(rows, x0, CREST_Y)
    F.add(ms["#"] | ms["o"], setting, raised=True)
    F.add(ms["o"], gem, raised=True)
    if lit is not None:
        F.lit(ms["o"], lit)


# ============================================================================= fill patterns (periodic every PERIOD)
def tr():
    return rect(0, TY, FW - 1, TY1)


def p_plain(L):
    pass


def p_stripes(col, a=0.25, w=3, step=16, lean=1):
    def f(L):
        L.blend(tr() & (((XX + lean * (YY - TY)) % step) < w), col, a)
    return f


def p_petals(dense):
    def f(L):
        rng = random.Random(6 + dense)
        for _ in range(3 if not dense else 7):
            x, y = rng.randrange(PERIOD), TY + 1 + rng.randrange(TH - 2)
            for k in range(0, FW, PERIOD):
                L.px(x + k, y, PETAL[0], 0.8)
                L.px(x + k + 1, y, PETAL[0], 0.8)
                L.px(x + k + 1, y + 1, PETAL[3], 0.5)
    return f


def p_frost(heavy):
    def f(L):
        fac = tr() & (((XX - 2 * (YY - TY)) % 16) < 2)
        L.blend(fac, WHITE, 0.5 if heavy else 0.28)
        if heavy:
            L.blend(tr() & (YY <= TY + 1), WHITE, 0.4)
            L.blend(tr() & (((XX * 5 + YY * 3) % 11) == 0), hx("e8fbff"), 0.75)
    return f


FLAME_H = [1, 1, 2, 2, 3, 3, 4, 4, 3, 3, 2, 2, 1, 1, 2, 2, 3, 3, 5, 5, 4, 4, 3, 3, 2, 2, 1, 1, 1, 1, 2, 2]


def p_fire(L):
    h = np.array(FLAME_H)[XX % PERIOD]
    L.blend(tr() & (YY > TY1 - h), FIRE[1], 0.5)
    L.blend(tr() & (YY == TY1 - h), FIRE[0], 0.45)


def p_char(L):
    """Burned out: charcoal over the fill, ember cracks in it."""
    L.blend(tr(), hx("140c08"), 0.62)
    h = np.array(FLAME_H)[XX % PERIOD]
    L.blend(tr() & (YY == TY + 1 + h), EMBER, 0.95)
    L.blend(tr() & ((XX % 16) == 9) & (YY >= TY + 3), hx("ffb060"), 0.85)


def p_reiatsu(L):
    z = TY + 3 + np.where((XX // 4) % 2 == 0, -1, 2)
    L.blend(tr() & ((YY == z) | (YY == z + 1)), hx("fffbd0"), 0.6)


def p_speck(col, n, seed, a=0.5, w=2):
    def f(L):
        rng = random.Random(seed)
        for _ in range(n):
            x, y = rng.randrange(PERIOD), TY + rng.randrange(TH)
            for k in range(0, FW, PERIOD):
                for i in range(w):
                    L.px(x + k + i, y, col, a)
    return f


def p_water(L):
    for o in (2, 5):
        line = TY + o + np.where(((XX + o * 3) // 4) % 2 == 0, 0, 1)
        L.blend(tr() & (YY == line), WHITE, 0.32)


def p_veins(strong):
    def f(L):
        z = TY + 3 + np.array([0, 0, 0, 1, 1, 1, 2, 2, 2, 2, 1, 1, 1, 0, 0, 0, -1, -1, -1, -2, -2, -2, -2, -1, -1, -1, 0, 0, 0, 0, 0, 0])[XX % PERIOD]
        L.blend(tr() & (YY == z), hx("3a0008"), 0.5 if strong else 0.26)
        if strong:
            L.blend(tr() & (YY == z + 1), hx("3a0008"), 0.3)
            L.blend(tr() & (YY == z) & ((XX % 16) < 2), hx("ffd0c0"), 0.75)
    return f


def p_wind(L):
    L.blend(tr() & (((XX - (YY - TY) * 3) % 16) < 2), WHITE, 0.4)


def p_claws(acc):
    def f(L):
        for o in (0, 4, 8):
            L.blend(tr() & (((XX - (YY - TY) - o) % PERIOD) == 0), mixc(acc, WHITE, 0.6), 0.65)
    return f


# ============================================================================= damage (low health), drawn over the frame
def damage_rows(sil, kind, seed):
    """Three cumulative stages of wear: a few breaks in the rails (a chip and a stepped crack each), more each stage."""
    rng = random.Random(seed)
    L = Layer()
    out = []
    xs = []
    for s in range(NDMG):
        guard = 0
        while len(xs) < (2, 4, 7)[s] and guard < 400:
            guard += 1
            x = rng.randrange(TX + 8, TX1 - 8)
            if abs(x - CXL) < 22 or any(abs(x - o) < 12 for o in xs):
                continue
            under = len(xs) % 2 == 1
            chip, line = crack(x, under, rng.choice((-1, 1)))
            if kind == "ice":
                L.paint((chip | line) & sil, hx("f0fcff"))
            else:
                L.paint((chip | line) & sil, INK)
                if kind == "char":
                    L.paint(line & sil, EMBER)
                elif kind == "bleed" and under:
                    L.paint(rect(x, BY1, x, BY1 + 1 + (s > 1)), BLOOD)
                elif kind == "decay":
                    L.paint(line & sil, hx("5a3a7a"))
            xs.append(x)
        out.append(L.copy())
    return out


# ============================================================================= animation frames (sparse particles)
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
    def draw(L, p, age, life):
        r = p["r"]
        x = x0 + r[0] * (x1 - x0) + age * (0.8 + r[2])
        y = y0 + r[1] * (y1 - y0) + age * 0.25 + math.sin(age * 0.5 + r[3] * 6)
        a = life_alpha(life)
        L.px(x, y, PETAL[1], a)
        L.px(x + 1, y, PETAL[0], a)
        if r[4] < 0.5:
            L.px(x, y + 1, PETAL[2], a)
    return lambda fr: particles(fr, n, seed, draw)


def a_sparkle(x0, x1, y0, y1, n, col, seed=10):
    def draw(L, p, age, life):
        r = p["r"]
        L.px(x0 + r[0] * (x1 - x0), y0 + r[1] * (y1 - y0), col, math.sin(math.pi * life) ** 2)
    return lambda fr: particles(fr, n, seed, draw)


def a_embers(x0, x1, y0, rise, n, seed=2, pal=None):
    pal = pal or [FIRE[1], FIRE[2], FIRE[3]]

    def draw(L, p, age, life):
        r = p["r"]
        x = x0 + r[0] * (x1 - x0) + math.sin(age * 0.6 + r[1] * 6) * 1.2
        L.px(x, y0 - life * rise, pal[min(len(pal) - 1, int(life * len(pal)))], life_alpha(life))
    return lambda fr: particles(fr, n, seed, draw)


def a_flames(x0, x1, yb, hmax, n, seed=1):
    def draw(L, p, age, life):
        r = p["r"]
        x = int(x0 + r[0] * (x1 - x0))
        h = 1 + int(r[1] * hmax * math.sin(math.pi * life))
        for k in range(h + 1):
            c = FIRE[min(4, 1 + int(k / max(1, h) * 3.2))]
            L.px(x, yb - k, c, 1.0)
            if k < h // 2 + 1:
                L.px(x + 1, yb - k, c, 1.0)
    return lambda fr: particles(fr, n, seed, draw)


def a_motes(x0, x1, y0, rise, n, col, seed=21):
    def draw(L, p, age, life):
        r = p["r"]
        x = x0 + r[0] * (x1 - x0) + math.sin(age * 0.4 + r[1] * 6)
        L.px(x, y0 - life * rise, col, life_alpha(life) * (0.6 + 0.4 * r[2]))
    return lambda fr: particles(fr, n, seed, draw)


def a_fall(x0, x1, y0, drop, n, col, seed=51):
    def draw(L, p, age, life):
        L.px(x0 + p["r"][0] * (x1 - x0), y0 + life * drop, col, life_alpha(life))
    return lambda fr: particles(fr, n, seed, draw)


def a_wind(x0, x1, y0, y1, n, col, seed=41):
    def draw(L, p, age, life):
        r = p["r"]
        x = x0 + r[0] * (x1 - x0) + life * 16
        y = y0 + r[1] * (y1 - y0)
        for k in range(3):
            L.px(x - k, y, col, life_alpha(life) * (0.8 - k * 0.2))
    return lambda fr: particles(fr, n, seed, draw)


def a_pulse(m, col, amp=0.6):
    """A few pixels that brighten and fade once per cycle (a lit stone, a lure)."""
    def run(frames):
        for f in range(NANIM):
            frames[f].blend(m, col, amp * (0.5 + 0.5 * math.sin(f / NANIM * math.tau)))
    return run


# ============================================================================= the frames, boss by boss
def rails():
    return rect(0, R0, FW - 1, R2) | rect(0, B0, FW - 1, B2)


def seams(F, ks, c):
    """Joints across both rails at the given distances from the centre."""
    k = from_centre()
    m = M()
    for d in ks:
        m |= k == d
    F.dot(m & rails() & F.sil(), c, base=True)


def lower_rail(F, inset, material=None, lit=None):
    """A second, thin rail under the frame (a released form's second bar)."""
    m = rect(TX + inset, BY1, TX1 - inset, BY1 + 1)
    F.add(m, material)
    if lit is not None:
        line = rect(TX + inset + 3, BY1, TX1 - inset - 3, BY1)
        F.dot(line, lit)
        F.lit(line, lit)
    return m


def wedge(widths):
    """An end piece as rows of the given widths, flush on the side that meets the box."""
    w = max(widths)
    return ["." * (w - k) + "#" * k for k in widths]


def mirrored(half):
    return half + half[::-1]


BOXH = B2 - R0 + 1                              # rows of the box body (rail, rim, track, rim, rail)
MIDH = BOXH // 2
LEFT = PL - 1                                   # the column an end piece's flush side sits in
CRACKS = (-92, -58, 30, 66, 98)                 # where a released frame breaks (distances from the centre)
CRACKS_MANY = (-98, -74, -46, -28, 30, 52, 80, 100)

# A blade's point, stepped, the full height of the box.
POINT = wedge(mirrored([2, 2, 4, 4, 6, 6] + [8] * (MIDH - 6)))
# A stinger: the same, drawn out long and hollow-ground.
NEEDLE = wedge(mirrored([1, 1, 2, 2, 3, 4, 6, 9] + [12] * (MIDH - 8)))
# A round staff end.
KNOB = wedge(mirrored([2, 4, 5] + [6] * (MIDH - 3)))
# A broken end.
RAGGED = wedge([4, 4, 6, 6, 3, 3, 5, 5, 2, 2, 6, 6, 4, 4, 3, 3, 5, 5][:BOXH])
# Two fangs (the corners drawn out to points) / three long claws.
FANGS = wedge(mirrored([8, 7, 5, 4, 3, 2] + [1] * (MIDH - 6)))
CLAWS = wedge(mirrored([12, 10, 7, 5, 3, 2] + [1] * (MIDH - 8) + [6, 11]))
# Knuckles, and the heavier plates of the released form.
KNUCKLES = wedge(([4] + [5, 5, 5, 4] * 5)[:BOXH])
PLATES = wedge(([5] + [7, 7, 7, 5] * 5)[:BOXH])
# Stepped stone.
STEPS = wedge(mirrored([2, 2, 2, 4, 4, 4] + [6] * (MIDH - 6)))
# A torn edge.
TORN = wedge([3, 5, 5, 2, 4, 6, 6, 3, 3, 5, 2, 2, 6, 4, 4, 5, 3, 3][:BOXH])
# Wind-swept: the end leans (the other end leans the same way).
LEAN = wedge([1 + i // 3 for i in range(BOXH)])
LEAN_HARD = wedge([2 + i * 2 // 3 for i in range(BOXH)])

# Pieces taller than the box: (rows, rows above the box's first row).
STAR = (["........##...", "........##...", "........##...", ".......####..", ".......####..", "......######.",
         "......######.", ".....########", "....#########", "...##########", "..###########", ".############",
         "#############", "#############", ".############", "..###########", "...##########", "....#########",
         ".....########", "......######.", "......######.", ".......####..", ".......####..", "........##...",
         "........##...", "........##..."], 4)
CRESCENT = (["###.....", "####....", ".####...", "..####..", "...####.", "....####", "....####"]
            + [".....###"] * (BOXH - 6) +
            ["....####", "....####", "...####.", "..####..", ".####...", "####....", "###....."], 4)
HORN_UP = ["##.....", "##.....", "###....", ".##....", ".###...", "..###..", "..####.", "...####"]
HORN_HALF = ["#.....", "##....", "##....", ".##...", ".###..", "..###.", "..####"]
FIN = ["#.......", "##......", "###.....", "####....", "#####...", "######..", "#######.", "########"]
HOOK = ["###.....", "####....", ".####...", "..####..", "...####.", "....####"]
PINCER = (["...######", ".########", "####.....", "###......", "##......."]
          + ["........."] * (BOXH - 10) +
          ["##.......", "###......", "####.....", ".########", "...######"])
DISC = ["..####....", ".######...", "########..", "###oo#####", "###oo#####", "########..", ".######...", "..####...."]
RING = [".####...", "##..##..", "#....###", "#....###", "##..##..", ".####..."]
TEETH = ["###.###.###", ".#...#...#."]
TEAR = mat("9affb4", "2ed464", "0c6e30")
TEAR_SHORT = ["##", "##", "##", "##", "##", ".#", ".#"]
TEAR_LONG = ["##", "##", "##", "##", "##", "##", "##", "##", ".#", ".#", ".#"]
FROSTSTEEL = mat("86a2c0", "3e5878", "1c2c44")
VIOLET = mat("5a4672", "2e2242", "150d21")
AMETHYST = mat("e2b4ff", "9a52d8", "4a1a80")
AMBER = mat("ffe0a0", "f08a2a", "8a3408")
RUBY = mat("ffc0b8", "f03040", "7a0a14")
LURE = mat("fff6b0", "f0d040", "a07c10")


def end(F, rows, material=None, sym=True, key=None):
    """An end piece the height of the box, flush against it."""
    F.piece(rows, LEFT, R0, key or {"#": material or F.base}, sym=sym)


def end_pair(F, left, right, material=None):
    """Different pieces at the two ends (each given as drawn for the left end)."""
    F.piece(left, LEFT, R0, {"#": material or F.base}, sym=False)
    F.add(mirror(art(right, LEFT - max(len(r) for r in right) + 1, R0)["#"]), material)


def tall_end(F, piece, material=None, dx=0):
    """An end piece taller than the box."""
    rows, above = piece
    F.piece(rows, LEFT - dx, R0 - above, {"#": material or F.base})


def on_posts(F, rows, material=None, under=False, sym=True):
    """A piece standing on the top of an end (or hanging under it, drawn upside down), flush with its inner side."""
    if under:
        F.piece(rows[::-1], PE, B2 + 2, {"#": material or F.base}, sym=sym)
    else:
        F.piece(rows, PE, R0 - 1 - len(rows), {"#": material or F.base}, sym=sym)


def bands(F, ks, material, w=2):
    """Bands of another material across both rails, at the given distances from the centre, both sides."""
    k = from_centre()
    m = M()
    for d in ks:
        m |= (k >= d) & (k < d + w)
    F.recolour(m & rails(), material)


# ---------------------------------------------------------------- Soul Society: black steel, white and gold
def d_soul(rel):
    """Generic Soul Reaper: plain black steel, heavy square ends, silver rivets."""
    F = Frame(STEEL)
    F.posts(3, 2, 2)
    F.studs((26, 54, 82), SILVER[1])
    return F


def d_soi_fon(rel):
    """Soi Fon: black steel banded in gold like a hornet, a gold stinger at each end, the 2nd Division's number."""
    F = Frame(STEEL)
    end(F, NEEDLE, GOLD)
    bands(F, (88, 94, 100), GOLD, 3)
    F.inlay(GOLD[1], inset=2)
    crest_plate(F, KANJI[2], PAPER)
    return F


def d_byakuya(rel):
    """Byakuya: black lacquer, silver blade points, a blossom-pink inlay, the 6th Division's number.
    Bankai: the inlay lights and rows of blades stand out of both rails toward the ends."""
    F = Frame(LACQUER)
    end(F, POINT, SILVER)
    if rel:
        for i, h in enumerate((4, 4, 3, 3, 2)):
            x = PE + 3 + i * 5
            tip = M()
            for j in range(h):
                tip |= rect(x, R0 - 1 - j, x + min(4, h) - 1 - j, R0 - 1 - j)
            F.add(both(tip), SILVER)
            F.add(both(rect(x, B2 + 1, x + 3, B2 + 1) | rect(x, B2 + 2, x + 1, B2 + 2)), SILVER)
    F.inlay(PETAL[2], on=22, off=3, lit=PETAL[1] if rel else None)
    crest_plate(F, KANJI[6], PAPER)
    return F


def d_hitsugaya(rel):
    """Hitsugaya: frost-blue steel, Hyorinmaru's four-pointed guard in ice at each end, the 10th Division's number.
    Bankai: the whole frame freezes over, snow lies on it and icicles hang under it."""
    F = Frame(ICE if rel else FROSTSTEEL)
    tall_end(F, STAR, ICE)
    if rel:
        k = from_centre()
        snow = (YY == R0 - 1) & ((k % 23) < 9) & (k > 12) & (XX >= PL) & (XX <= PR)
        F.add(snow, PAPER)
        F.dot(rect(PL, R0, PR, R0), WHITE)
        for d, h in ((20, 2), (44, 1), (63, 2), (90, 2), (104, 1)):
            x = CXL + 1 + d
            F.add(both(rect(x, BY1, x + 1, BY1) | (rect(x, BY1 + 1, x, BY1 + 1) if h > 1 else M())), ICE)
    else:
        F.inlay(ICE[1])
    crest_plate(F, KANJI[10], PAPER)
    return F


def d_kenpachi(rel):
    """Kenpachi: bare, pitted iron with broken ends, nothing let into it, the 11th Division's number.
    Eyepatch removed: the frame splits and his yellow pressure shows through every crack."""
    F = Frame(IRON)
    end(F, RAGGED)
    F.cracks((-70, 44), None)
    if rel:
        F.cracks(CRACKS_MANY, hx("fff060"))
    crest_plate(F, KANJI[11], PAPER)
    return F


def d_yamamoto(rel):
    """Yamamoto: charred wood, round staff ends, one ember line let into it, small flames along the top, the 1st
    Division's number. Bankai (Zanka no Tachi): burned black, no flame left, embers in the cracks."""
    F = Frame(ASH if rel else CHARWOOD)
    end(F, KNOB)
    if rel:
        F.cracks(CRACKS_MANY, EMBER)
    else:
        F.inlay(hx("d8560e"), lit=FIRE[1])
    crest_plate(F, KANJI[1], PAPER)
    return F


def d_jidanbo(rel):
    """Jidanbo: the white stone of the West Gate, laid in blocks, a gate pillar at each end, iron studs."""
    F = Frame(STONE)
    F.posts(3, 4, 2)
    F.add(both(rect(PL - 4, R0 - 4, PE + 1, R0 - 3)))
    seams(F, (22, 44, 66, 88), STONE[2])
    F.studs((10, 32, 54, 76, 98), IRON[2])
    plate = rect(CXL - 4, CREST_Y, CXL + 5, R2)
    F.add(plate, STONE, raised=True)
    F.dot(rect(CXL, CREST_Y + 1, CXL + 1, R2), STONE[2])
    return F


# ---------------------------------------------------------------- Arrancar: white bone, one colour let into it
def espada_frame(rel, colour, lit, number):
    F = Frame(BONE)
    F.inlay(colour, lit=lit if rel else None)
    crest_plate(F, DIGIT[number] if number in DIGIT else digits(number), BONE)
    return F


def d_arrancar(rel):
    """Generic Arrancar: white bone, a black line, stub ends, one corner broken away (what is left of a mask)."""
    F = Frame(BONE)
    F.posts(2, 1, 1)
    F.cut(mirror(rect(PL - 2, R0 - 1, PL - 1, R0 + 1) | rect(PL - 2, R0 + 2, PL - 2, R0 + 3)))
    F.inlay(hx("16141c"))
    crest_hole(F, BONE)
    return F


def d_grimmjow(rel):
    """Grimmjow: bone with a blue line, two fangs at each end (his jaw fragment), the number 6.
    Pantera: the fangs grow into claws and claw marks cross the rails."""
    blue = hx("2a8ad0")
    F = espada_frame(rel, blue, hx("7ad8ff"), "6")
    end(F, CLAWS if rel else FANGS)
    if rel:
        k = from_centre()
        for d in (40, 46, 52):
            m = M()
            for i in range(RAIL):
                m |= (YY == R0 + i) & (k == d + i)
                m |= (YY == B0 + i) & (k == d + i)
            F.dot(m, hx("7ad8ff"))
            F.lit(m, hx("c8f4ff"))
    return F


def d_nnoitra(rel):
    """Nnoitra: bone with a yellow line, a crescent blade at each end, the number 5.
    Santa Teresa: a second crescent outside the first."""
    F = espada_frame(rel, hx("c8a420"), hx("fff0a0"), "5")
    tall_end(F, CRESCENT)
    if rel:
        tall_end(F, CRESCENT, dx=5)
    return F


def d_ulquiorra(rel):
    """Ulquiorra: bone with a black line, one horn (the half helmet), a green tear under each end, the number 4.
    Segunda Etapa: the frame goes black, both horns stand, the tears run long, a second rail hangs under it."""
    F = Frame(VOID if rel else BONE)
    F.posts(2, 1, 1, BONE)
    if rel:
        on_posts(F, HORN_UP, BONE)
        F.piece(TEAR_LONG, PL, BY1 + 1, {"#": TEAR})
        lower_rail(F, 30, VOID, lit=TEAR[1])
        F.inlay(TEAR[1], lit=TEAR[0])
    else:
        on_posts(F, HORN_HALF, BONE, sym=False)
        F.piece(TEAR_SHORT, PL, BY1 + 1, {"#": TEAR})
        F.inlay(hx("16141c"))
    crest_plate(F, DIGIT["4"], BONE)
    return F


def d_starrk(rel):
    """Starrk: bone with a grey-blue line, each end split in two (he is two), the number 1.
    Los Lobos: the split ends draw out into twin barrels, a second rail under the first, studs along it."""
    grey = hx("5a7aa8")
    F = espada_frame(rel, grey, hx("b8d8ff"), "1")
    w = 7 if rel else 3
    F.posts(w, 1, 1)
    mid = (R0 + B2) // 2
    F.cut(both(rect(PL - w, mid, PL - 1, mid + 1)))
    if rel:
        F.dot(both(rect(PL - w, R0 + 4, PL - w, mid - 3) | rect(PL - w, mid + 4, PL - w, B2 - 4)), INK)
        m = lower_rail(F, 24)
        st = m & (YY == BY1) & ((from_centre() % 8) < 2)
        F.dot(st, hx("b8d8ff"))
        F.lit(st, hx("b8d8ff"))
    return F


def d_dordoni(rel):
    """Dordoni (103): bone with a green line, both ends leaning as if blown, a plaque with his number.
    Giralda: the lean sharpens."""
    F = espada_frame(rel, hx("3e9a4a"), hx("b0ffb0"), "103")
    rows = LEAN_HARD if rel else LEAN
    end_pair(F, rows, rows[::-1])
    return F


def d_cirucci(rel):
    """Cirucci (105): bone with a violet line, her disc at each end, a plaque with her number.
    Golondrina: the discs open into three feather blades."""
    F = espada_frame(rel, hx("7a3cc0"), hx("e0b8ff"), "105")
    if rel:
        F.posts(2, 1, 1)
        on_posts(F, HOOK)
        on_posts(F, HOOK, under=True)
        mid = (R0 + B2) // 2
        F.add(both(rect(PL - 9, mid, PL - 1, mid + 1) | rect(PL - 5, mid - 1, PL - 1, mid + 2)))
    else:
        F.piece(DISC, LEFT, (R0 + B2) // 2 - 3, {"o": hx("7a3cc0")})
    return F


def d_gantenbainne(rel):
    """Gantenbainne (107): bone with an orange line, knuckled ends, a plaque with his number.
    Dragra: the knuckles swell into plates and the rails are jointed like armour."""
    F = espada_frame(rel, hx("d0601a"), hx("ffc890"), "107")
    end(F, PLATES if rel else KNUCKLES)
    if rel:
        seams(F, (20, 34, 48, 62, 76, 90, 104), BONE[2])
    return F


# ---------------------------------------------------------------- Hollows: old mask bone, hide and black
def d_hollow_small(rel):
    """Generic Hollow: plain mask bone, stub ends, the Hollow hole. Enraged: red in the cracks and in the hole."""
    F = Frame(OLDBONE)
    F.posts(2, 1, 1)
    seams(F, (40, 84), OLDBONE[2])
    crest_hole(F, OLDBONE, lit=RED if rel else None)
    if rel:
        F.cracks(CRACKS, RED)
    return F


def d_menos(rel):
    """Menos Grande: a black cloak of a frame with a ragged hem, bone ends, the hole. Enraged: red cracks."""
    F = Frame(VOID)
    F.posts(2, 1, 1, OLDBONE)
    k = from_centre()
    hem = ((YY == BY1) & ((k % 6) < 4)) | ((YY == BY1 + 1) & ((k % 6) > 0) & ((k % 6) < 3))
    F.add(hem & (XX > PE + 3) & (XX < PR - RAIL - 2), VOID)
    crest_hole(F, OLDBONE, lit=RED if rel else None)
    if rel:
        F.cracks(CRACKS, RED)
    return F


def d_adjuchas(rel):
    """Adjuchas: mask bone, a pair of claws closing at each end, the hole. Enraged: red cracks."""
    F = Frame(OLDBONE)
    end(F, PINCER)
    crest_hole(F, OLDBONE, lit=RED if rel else None)
    if rel:
        F.cracks(CRACKS, RED)
    return F


def d_hollow_horned(rel):
    """The Horned Hollow: mask bone striped in red, a horn standing on each end, the hole lit red."""
    F = Frame(OLDBONE)
    F.posts(2, 1, 1)
    on_posts(F, HORN_UP)
    bands(F, (70, 78), RUBY, 3)
    crest_hole(F, OLDBONE, lit=RED)
    if rel:
        F.cracks(CRACKS, RED)
    return F


def d_harribel(rel):
    """Harribel: clean bone with a gold line, a fin on each end, shark teeth under them, the hole."""
    F = Frame(BONE)
    F.posts(2, 1, 1)
    on_posts(F, FIN)
    F.piece(TEETH, PE + 3, BY1, anchor="l")
    F.inlay(GOLD[1])
    crest_hole(F, BONE)
    return F


def d_baraggan(rel):
    """Baraggan: black violet, crowned gold ends, an amethyst; one end already rotting away."""
    F = Frame(VIOLET)
    F.posts(2, 1, 1, GOLD)
    on_posts(F, ["#.##.#", "#.##.#"], GOLD)
    F.inlay(GOLD[1], on=4, off=4)
    crest_gem(F, GOLD, AMETHYST, lit=AMETHYST[0])
    F.cut(mirror(rect(PL - 2, B2 - 1, PL - 1, B2 + 1) | rect(PL - 2, B2 - 4, PL - 2, B2 - 2) | rect(PL, B2 + 1, PL + 1, B2 + 1)))
    return F


def d_vasto_ulquiorra(rel):
    """Ulquiorra as a Vasto Lorde: bone with a green line, wing claws spreading from each end, green tears, the hole."""
    F = Frame(BONE)
    F.posts(2, 1, 1)
    on_posts(F, HOOK)
    F.piece(TEAR_SHORT, PL, BY1 + 1, {"#": TEAR})
    F.inlay(TEAR[2])
    crest_hole(F, BONE, lit=TEAR[1])
    return F


def d_vasto_white(rel):
    """White: a black frame between two tall white mask plates, each striped in red; a red line; the hole lit red."""
    F = Frame(VOID)
    plates = F.posts(3, 3, 2, PAPER)
    F.recolour(plates & ((YY == R0 + 2) | (YY == R0 + 3) | (YY == B2 - 3) | (YY == B2 - 2)), RUBY)
    F.inlay(RUBY[1], inset=2)
    crest_hole(F, PAPER, lit=RED)
    return F


def lure_piece(rel):
    """The thread and the bead of Grand Fisher's lure, hanging under the left end (the phase pips are at the right)."""
    x0 = PL - 1
    thread = rect(x0, B2 + 2, x0 + 1, B2 + 4)
    bead = rect(x0 - 1, B2 + 5, x0 + 2, B2 + 8)
    return thread, bead


def d_grand_fisher(rel):
    """Grand Fisher: brown hide, bone ends, and his lure hanging under one end only.
    Enraged: the lure burns red and the hide splits."""
    F = Frame(HIDE)
    F.posts(2, 1, 1, OLDBONE)
    thread, bead = lure_piece(rel)
    F.add(thread, HIDE)
    F.add(bead, RUBY if rel else LURE, raised=True)
    crest_hole(F, OLDBONE, lit=RED if rel else None)
    if rel:
        F.lit(bead, RED)
        F.cracks(CRACKS, RED)
    return F


def d_hooleer(rel):
    """Hooleer: dark violet chitin, torn ends, one slit eye of amber set in the middle. Enraged: the eye goes red."""
    F = Frame(CHITIN)
    end_pair(F, TORN, TORN[::-1])
    crest_gem(F, CHITIN, RUBY if rel else AMBER, lit=RED if rel else AMBER[1])
    F.dot(rect(CXL, CREST_Y + 2, CXL + 1, CREST_Y + 5), INK)
    if rel:
        F.cracks(CRACKS, RED)
    return F


def d_runuganga(rel):
    """Runuganga: sandstone blocks, stepped ends. Enraged: the stone cracks and sheds sand."""
    F = Frame(SANDSTONE)
    end(F, STEPS)
    seams(F, (16, 48, 80), SANDSTONE[2])
    k = from_centre()
    F.dot((k == 32) & rect(0, R0, FW - 1, R0 + 1) & F.sil(), SANDSTONE[2], base=True)
    F.dot((k == 64) & rect(0, B2 - 1, FW - 1, B2) & F.sil(), SANDSTONE[2], base=True)
    if rel:
        F.cracks(CRACKS_MANY, None)
    return F


def d_pit_champion(rel):
    """A Proving Pit champion: arena iron, bronze ends and rivets, a shackle ring at each end."""
    F = Frame(IRON)
    F.posts(2, 1, 1, BRONZE)
    F.piece(RING, PL - 3, (R0 + B2) // 2 - 2, {"#": IRON})
    F.studs((14, 36, 58, 80, 102), BRONZE[0])
    return F


# ============================================================================= the boss table of designs
# draw: the frame; bed: the empty track's colour; dmg: damage kind; pat / pat_rel: fill patterns; anim / anim_rel
def design_table():
    bead = lure_piece(False)[1]

    def rising(col, n=6):
        return [a_motes(TX, TX1, R0 - 1, 3, n, col)]

    return {
        # Soul Society
        "soul": dict(draw=d_soul, bed="0e0e12"),
        "captain_soi_fon": dict(draw=d_soi_fon, bed="161004", pat=p_stripes(INK, 0.3, 3)),
        "captain_byakuya": dict(draw=d_byakuya, bed="1a0810", pat=p_petals(False), pat_rel=p_petals(True),
                                anim_rel=[a_petals(20, 200, R0 - 4, R0 - 2, 5)]),
        "captain_hitsugaya": dict(draw=d_hitsugaya, bed="06101c", dmg="ice", pat=p_frost(False), pat_rel=p_frost(True),
                                  anim_rel=[a_sparkle(PL, PR, R0, R0 + 1, 6, WHITE), a_sparkle(0, 12, 12, 34, 3, WHITE, seed=11),
                                            a_sparkle(243, 255, 12, 34, 3, WHITE, seed=12)]),
        "captain_kenpachi": dict(draw=d_kenpachi, bed="141204", pat=p_plain, pat_rel=p_reiatsu),
        "captain_yamamoto": dict(draw=d_yamamoto, bed="180804", dmg="char", pat=p_fire, pat_rel=p_char,
                                 anim=[a_flames(PL + 4, PR - 4, R0 - 1, 3, 9)],
                                 anim_rel=[a_embers(PL, PR, R0 - 1, 3, 8, pal=[hx("ffd060"), EMBER, hx("8a2a08")])]),
        "jidanbo": dict(draw=d_jidanbo, bed="140e08"),
        # Arrancar
        "arrancar": dict(draw=d_arrancar, bed="0e0a16"),
        "espada_grimmjow": dict(draw=d_grimmjow, bed="040e1a", pat=p_plain, pat_rel=p_claws(hx("4ad8ff")),
                                anim_rel=rising(hx("7ad8ff"))),
        "espada_nnoitra": dict(draw=d_nnoitra, bed="141004", pat=p_plain, pat_rel=p_stripes(WHITE, 0.3, 2),
                               anim_rel=rising(hx("fff0a0"))),
        "espada_ulquiorra": dict(draw=d_ulquiorra, bed="04120a", pat=p_plain, pat_rel=p_stripes(hx("d0ffe0"), 0.3, 2),
                                 anim_rel=rising(TEAR[1])),
        "espada_starrk": dict(draw=d_starrk, bed="0a0e16", pat=p_plain, pat_rel=p_stripes(WHITE, 0.35, 2, 8, 0),
                              anim_rel=rising(hx("b8d8ff"))),
        "privaron_103": dict(draw=d_dordoni, bed="08140a", pat=p_plain, pat_rel=p_wind,
                             anim_rel=[a_wind(TX, TX1 - 20, R0 - 3, R0 - 1, 5, hx("e8ffe4"))]),
        "privaron_105": dict(draw=d_cirucci, bed="100618", pat=p_plain, pat_rel=p_stripes(hx("f0d8ff"), 0.3, 2, 16, -1),
                             anim_rel=rising(hx("e0b8ff"))),
        "privaron_107": dict(draw=d_gantenbainne, bed="180a04", pat=p_plain, pat_rel=p_speck(hx("ffe0b0"), 6, 3),
                             anim_rel=rising(hx("ffc890"))),
        # Hollows
        "vasto_harribel": dict(draw=d_harribel, bed="041214", pat=p_water),
        "vasto_baraggan": dict(draw=d_baraggan, bed="0e0616", dmg="decay", pat=p_speck(hx("1a0e26"), 6, 9, 0.6),
                               anim=[a_fall(240, 252, B2 + 2, 9, 5, hx("8a7a9a"))]),
        "vasto_ulquiorra": dict(draw=d_vasto_ulquiorra, bed="04120a"),
        "vasto_white": dict(draw=d_vasto_white, bed="1a0408", dmg="bleed", pat=p_veins(False)),
        "hollow_horned": dict(draw=d_hollow_horned, bed="160406", dmg="bleed", pat=p_veins(False), pat_rel=p_veins(True)),
        "grand_fisher": dict(draw=d_grand_fisher, bed="12100a", dmg="bleed", pat=p_plain, pat_rel=p_veins(True),
                             anim=[a_pulse(bead, WHITE, 0.45)], anim_rel=[a_pulse(bead, WHITE, 0.7)]),
        "hooleer": dict(draw=d_hooleer, bed="160806", dmg="bleed", pat=p_speck(hx("2a0e0a"), 5, 4), pat_rel=p_veins(True)),
        "runuganga": dict(draw=d_runuganga, bed="141008", pat=p_speck(hx("fff0c8"), 6, 4, 0.45), pat_rel=p_wind,
                          anim=[a_fall(2, 12, B2 + 2, 9, 3, SANDSTONE[1]), a_fall(243, 253, B2 + 2, 9, 3, SANDSTONE[1], seed=52)],
                          anim_rel=[a_fall(0, 14, B2 + 2, 10, 7, SANDSTONE[1]), a_fall(241, 255, B2 + 2, 10, 7, SANDSTONE[1], seed=52)]),
        "hollow_menos": dict(draw=d_menos, bed="160608", dmg="bleed", pat=p_plain, pat_rel=p_veins(True)),
        "hollow_adjuchas": dict(draw=d_adjuchas, bed="160608", dmg="bleed", pat=p_plain, pat_rel=p_veins(True)),
        "hollow_small": dict(draw=d_hollow_small, bed="160608", dmg="bleed", pat=p_plain, pat_rel=p_veins(True)),
        "pit_champion": dict(draw=d_pit_champion, bed="140808"),
    }


DESIGNS = design_table()


# ============================================================================= atlases
def clear_text_rows(L):
    """Keep the name (frame rows 0 to NAME_ROW+8) and title (TITLE_ROW on) readable over the text column: nothing in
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


def build(name):
    d = DESIGNS[name]
    rows = {}
    seed = sum(ord(c) for c in name)
    tm = track_mask()
    bed = hx(d.get("bed", "0c0b10"))
    for rel in (False, True):
        back, front, glow = Layer(), Layer(), Layer()
        sil = d["draw"](rel).render(front, glow)
        front.paint(ring(tm, True), INK)
        front.erase(tm)
        glow.erase(tm)
        whole = front.opaque() | tm
        back.blend(shift(whole, 1, 1) & ~whole, (0, 0, 0, 255), 0.5)
        back.paint(tm, bed)
        back.paint(tm & (YY == TY), mixc(bed, INK, 0.6))
        o = G["ROW_RELEASED"] if rel else 0
        rows[G["ROW_BACK"] + o], rows[G["ROW_FRONT"] + o], rows[G["ROW_GLOW"] + o] = back, front, glow
        for s, L in enumerate(damage_rows(sil, d.get("dmg", "crack"), seed + (7 if rel else 0))):
            L.erase(tm)
            rows[G["ROW_DAMAGE"] + (NDMG if rel else 0) + s] = L
    for key, row in (("pat", G["ROW_PATTERN"]), ("pat_rel", G["ROW_PATTERN_RELEASED"])):
        L = Layer()
        (d.get(key) or d.get("pat") or p_plain)(L)
        rows[row] = L
    for key, row in (("anim", G["ROW_ANIM"]), ("anim_rel", G["ROW_ANIM_RELEASED"])):
        frames = [Layer() for _ in range(NANIM)]
        for fn in d.get(key) or []:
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


# ============================================================================= badges (BADGE x BADGE)
def badge(rows, key):
    n = G["BADGE"]
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    for j, row in enumerate(rows[:n]):
        for k, ch in enumerate(row[:n]):
            if ch in key:
                im.putpixel((k, j), key[ch])
    return im


def badge_pit():
    """The Proving Pit's gong."""
    rows = ["..kkkkkk..",
            ".klllmmmk.",
            "klmmmmmmdk",
            "klmmllmmdk",
            "klmlwwdmdk",
            "kmmlwwdmdk",
            "kmmmddmmdk",
            "kmmmmmmddk",
            ".kmddddddk",
            "..kkkkkk.."]
    return badge(rows, {"k": INK, "l": BRONZE[0], "m": BRONZE[1], "d": BRONZE[2], "w": hx("fff0c0")})


def badge_tide():
    """A Hollow tide's red moon."""
    rows = ["..kkkkkk..",
            ".kllmmmmk.",
            "kllmmmmmdk",
            "klmmmdmmdk",
            "kmmmmmmmdk",
            "kmmdmmmmdk",
            "kmmmmmmddk",
            "kmmmmmdddk",
            ".kmmddddk.",
            "..kkkkkk.."]
    return badge(rows, {"k": INK, "l": hx("ff8a70"), "m": hx("e03038"), "d": hx("7a0a14")})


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


def text_outlined(d, cx, top_, s, fill, outline, f, maxw, sc):
    w = d.textlength(s, font=f)
    if w > maxw:
        f = font(max(6, int(f.size * maxw / w)))
        w = d.textlength(s, font=f)
    x = cx - w / 2
    for dx in (-sc, 0, sc):
        for dy in (-sc, 0, sc):
            if dx or dy:
                d.text((x + dx, top_ + dy), s, font=f, fill=outline)
    d.text((x, top_), s, font=f, fill=fill)


ATLAS_CACHE = {}


def load_atlas(name):
    if name not in ATLAS_CACHE:
        ATLAS_CACHE[name] = Image.open(os.path.join(OUT, name + ".png")).convert("RGBA")
    return ATLAS_CACHE[name]


def band_rgb(style, r):
    """BossBarRenderer.bandRgb."""
    top_, bottom = rgb(style["top"]), rgb(style["bottom"])
    if r == 0:
        return lerp(top_, (255, 255, 255), G["SHEEN"])
    if r * 8 < TH * 3:
        return top_
    if r * 8 < TH * 6:
        return lerp(top_, bottom, G["FILL_MID"])
    return bottom


def compose(skin, style, progress, ghost, phase, phases, marks, flash=0.0, t=1.37, badge_name=None):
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
        blend_rect(im, tx + fill_w, ty + TH - TH // 4, tx + ghost_w, ty + TH, (0, 0, 0, int(round(G["GHOST_SHADE"] * 255))))
    if fill_w > 0:
        for r in range(TH):
            blend_rect(im, tx, ty + r, tx + fill_w, ty + r + 1, band_rgb(style, r))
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
    for i in range(1, G["TICKS"]):
        x = tx + i * TW // G["TICKS"]
        blend_rect(im, x, ty, x + 1, ty + TH, argb(skin["tick"]))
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
    if badge_name:
        badge_w = G["BADGE"]
        im.alpha_composite(Image.open(os.path.join(OUT, "badge_" + badge_name + ".png")).convert("RGBA"),
                           (fx + G["BADGE_X"], fy + G["BADGE_Y"]))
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


def draw_bar(sheet, x, y, it, t, sc):
    skin, style = it["skin"], it["style"]
    im, oy, tcx, room = compose(skin, style, it["prog"], it["ghost"], it["phase"], it["phases"], it["marks"], it.get("flash", 0.0), t,
                                it.get("badge"))
    big = im.resize((im.width * sc, im.height * sc), Image.NEAREST)
    d = ImageDraw.Draw(big)
    f = font(8 * sc)
    text_outlined(d, tcx * sc, (oy + G["NAME_DY"]) * sc - sc, it["name"], rgb(skin["name"]), rgb(skin["outline"]), f, (TW - 4) * sc, sc)
    trgb = lerp(rgb(style["top"]), (255, 255, 255), 0.25) if it["isp"] else rgb(skin["title"])
    text_outlined(d, tcx * sc, (oy + G["TITLE_DY"]) * sc - sc, it["title"], trgb, rgb(skin["outline"]), f, room * sc, sc)
    sheet.alpha_composite(big, (x, y))


def preview_items():
    sk = skins()
    tab = table()
    lg = lang()
    ph = npc_phases()

    def tr_(key, *args):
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
        title = lg.get("bossbar.bleachmod.title." + e["id"]) or tr_("encounter.bleachmod.class." + hollow_cls.get(e["id"], "4"))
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
    red = dict(id="x", family="HOLLOW", art="hollow_adjuchas", top=0xE0303A, bottom=0x6A0A14, ghost=0)
    yellow = dict(id="x", family="HOLLOW", art="hollow_menos", top=0xF0D050, bottom=0x8A6A0C, ghost=0)
    small = dict(id="x", family="HOLLOW", art="hollow_small", top=0xE0303A, bottom=0x6A0A14, ghost=0)
    pit = dict(id="x", family="HOLLOW", art="pit_champion", top=0xE0303A, bottom=0x6A0A14, ghost=0)
    H = sk["HOLLOW"]
    items.append(dict(skin=H, style=pit, name="Gorrak the Unbowed", badge="pit",
                      title=tr_("bossbar.bleachmod.title.pit", lg["encounter.bleachmod.class.3"]), isp=False, prog=0.6, ghost=0.72,
                      phase=1, phases=1, marks=[]))
    items.append(dict(skin=H, style=red, name=lg.get("entity.bleachmod.adjuchas_grimmjow", "Adjuchas"), badge="tide",
                      title=tr_("bossbar.bleachmod.title.tide", lg["encounter.bleachmod.class.3"]), isp=False, prog=0.6, ghost=0.72,
                      phase=1, phases=1, marks=[]))
    items.append(dict(skin=H, style=red, name="Adjuchas", title=lg["bossbar.bleachmod.phase.enraged"], isp=True, prog=0.18, ghost=0.3,
                      phase=2, phases=2, marks=[0.3]))
    items.append(dict(skin=H, style=yellow, name=lg.get("entity.bleachmod.gillian", "Gillian"),
                      title=tr_("bossbar.bleachmod.title.encounter", lg["encounter.bleachmod.class.2"], lg["encounter.bleachmod.gap.dangerous"]),
                      isp=False, prog=0.6, ghost=0.72, phase=1, phases=2, marks=[0.3]))
    items.append(dict(skin=H, style=yellow, name=lg.get("entity.bleachmod.gillian", "Gillian"), title=lg["bossbar.bleachmod.phase.enraged"],
                      isp=True, prog=0.22, ghost=0.34, phase=2, phases=2, marks=[0.3]))
    items.append(dict(skin=H, style=small, name="Hollow", title=lg["encounter.bleachmod.class.1"], isp=False, prog=0.45,
                      ghost=0.5, phase=1, phases=2, marks=[0.3]))
    items.append(dict(skin=H, style=small, name="Hollow", title=lg["bossbar.bleachmod.phase.enraged"], isp=True, prog=0.12,
                      ghost=0.2, phase=2, phases=2, marks=[0.3]))
    items.append(dict(skin=sk["SOUL"], style=dict(id="soul_reaper", family="SOUL", art="soul", top=0xE8E8EE, bottom=0x7C7C88, ghost=0),
                      name="Soul Reaper", title=lg["bossbar.bleachmod.title.family.soul"], isp=False, prog=0.6, ghost=0.72, phase=1,
                      phases=1, marks=[]))
    items.append(dict(skin=sk["ARRANCAR"], style=dict(id="arrancar", family="ARRANCAR", art="arrancar", top=0xB07CF0, bottom=0x4A1E8A, ghost=0),
                      name="Arrancar", title=lg["bossbar.bleachmod.title.family.arrancar"], isp=False, prog=0.6, ghost=0.72, phase=1,
                      phases=1, marks=[]))
    return items


def backdrop(w, h, cave, sc):
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    for yy in range(h):
        c = lerp((34, 30, 36), (14, 12, 16), yy / h) if cave else lerp((132, 176, 230), (170, 206, 240), (yy % 400) / 400)
        d.line([(0, yy), (w, yy)], fill=c + (255,))
    if cave:
        rng = random.Random(2)
        for _ in range(w * h // 900):
            x, y = rng.randrange(w), rng.randrange(h)
            d.rectangle([x, y, x + sc * 3, y + sc * 2], fill=(46, 42, 48, 255))
    return im


def preview(out_path, sc=2, only=None):
    """Bars stacked exactly one INCREMENT apart, as the game stacks them: overlap between neighbours shows here."""
    items = [it for it in preview_items() if only is None or it["style"]["art"] in only]
    pad = 6
    cell_w, cell_h = (FW + 2 * pad) * sc, G["INCREMENT"] * sc
    top_pad = 12 * sc
    sheet = Image.new("RGBA", (cell_w * 2, top_pad + cell_h * len(items) + 8), (0, 0, 0, 255))
    sheet.alpha_composite(backdrop(cell_w, sheet.height, False, sc), (0, 0))
    sheet.alpha_composite(backdrop(cell_w, sheet.height, True, sc), (cell_w, 0))
    for i, it in enumerate(items):
        for col in (0, 1):
            draw_bar(sheet, col * cell_w + pad * sc, top_pad + i * cell_h, it, 1.37 + col * 0.53, sc)
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    sheet.convert("RGB").save(out_path)
    return len(items)


def silhouette(out_path, arts):
    """Back and front rows filled black on white, closed beside released, every art."""
    gap = 6
    sheet = Image.new("RGB", ((FW + gap) * 2 + 4, (FH + gap) * len(arts)), (255, 255, 255))
    for i, name in enumerate(arts):
        atlas = load_atlas(name)
        for j, off in enumerate((0, G["ROW_RELEASED"])):
            a = np.array(atlas_row(atlas, G["ROW_BACK"] + off))[..., 3] > 140
            a |= np.array(atlas_row(atlas, G["ROW_FRONT"] + off))[..., 3] > 140
            im = Image.fromarray(np.where(a, 0, 255).astype(np.uint8), "L").convert("RGB")
            sheet.paste(im, (j * (FW + gap) + 2, i * (FH + gap) + gap // 2))
    sheet.save(out_path)


def main():
    os.makedirs(OUT, exist_ok=True)
    args = sys.argv[1:]
    badge_pit().save(os.path.join(OUT, "badge_pit.png"))
    badge_tide().save(os.path.join(OUT, "badge_tide.png"))
    if args and args[0] == "--focus":
        for name in args[2:]:
            atlas_image(build(name)).save(os.path.join(OUT, name + ".png"))
        n = preview(args[1], sc=4, only=set(args[2:]))
        print(f"Focus sheet of {n} bars: {args[1]}")
        return 0
    arts = sorted(set([e["art"] for e in table()] + fallback_arts()))
    missing = [a for a in arts if a not in DESIGNS]
    if missing:
        print("Atlases named in BossBarStyles but not drawn:", missing)
        return 1
    for name in arts:
        atlas_image(build(name)).save(os.path.join(OUT, name + ".png"))
    stale = [f for f in os.listdir(OUT) if f.endswith(".png") and not f.startswith("badge_") and f[:-4] not in arts]
    for f in stale:
        os.remove(os.path.join(OUT, f))
    n = preview(os.path.join(PREVIEW_DIR, "bossbars.png"))
    silhouette(os.path.join(PREVIEW_DIR, "bossbars_silhouette.png"), arts)
    os.makedirs(os.path.dirname(SHEET_COPY), exist_ok=True)
    Image.open(os.path.join(PREVIEW_DIR, "bossbars.png")).save(SHEET_COPY)
    print(f"Wrote {len(arts)} atlases and 2 badges to {OUT}; preview of {n} bars in {PREVIEW_DIR}; removed {stale}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
