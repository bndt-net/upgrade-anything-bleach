"""Skill tree icons (16x16) and the offline layout preview.

    python ModSource/tools/textures/skill_icons.py

Reads the node table straight from java/com/bleachmod/skill/SkillTree.java (ids, branch, grid
position, ranks, cost, requirements, keystones, alteration groups) and the branch colours from
SkillBranch.java, so the icons and the preview always match the code.

Writes
  textures/gui/skill/<node id>.png      one icon per node, drawn here pixel by pixel
  textures/gui/skill/seal_<branch>.png  the branch seals at the top of each column
  textures/gui/skill/button.png         the inventory "Skills" button icon
  tools/preview/skill_tree.png          every tab laid out as the screen does (GX 56, GY 54)
  tools/preview/skill_icons.png         contact sheet of all icons

The preview script also checks the layout: nodes too close together and requirement lines that
pass through a node they do not belong to are printed as problems (exit code 1).
"""
import math
import os
import re
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pixlib import C, Sprite, mix, darken, ellipse_set, poly_set, line_pts, sphere, contact_sheet, TEX, PREVIEW_DIR, ROOT  # noqa: E402

JAVA = os.path.join(ROOT, "src", "main", "java", "com", "bleachmod", "skill")
OUT = os.path.join(TEX, "gui", "skill")
GX, GY = 56, 54
HALF, KEY_HALF, SEAL_HALF = 11, 14, 10

WHITE = C("ffffff")
INK = C("16121a")
STEEL = C("c9d2de")
STEEL_D = C("7d8898")
GOLD = C("e4b64c")
GOLD_D = C("9a6f1e")
RED = C("d8323a")
RED_D = C("7a1418")
BONE = C("ece4d0")
BONE_D = C("a89c84")
SKIN = C("e8b890")
SKIN_D = C("b07850")
GREEN = C("6cdb7a")
GREEN_D = C("2f7a3a")
BLUE = C("8ec4ff")
BLUE_D = C("3a6aa8")
VIOLET = C("9a7cff")
VIOLET_D = C("4e3a96")
CYAN = C("5ad0e6")
CYAN_D = C("247080")
BROWN = C("8a5a32")
BROWN_D = C("4e3018")


# ---------------------------------------------------------------- table parsing
def parse():
    with open(os.path.join(JAVA, "SkillBranch.java"), encoding="utf-8") as f:
        src = f.read()
    branches = {}
    for m in re.finditer(r'(\w+)\("(\w+)", (\d+), SoulData\.\w+, 0x([0-9A-Fa-f]{6}), (-?\d+)\)', src):
        branches[m.group(1)] = {"id": m.group(2), "tab": int(m.group(3)), "color": C(m.group(4)), "sealX": int(m.group(5))}
    with open(os.path.join(JAVA, "SkillTree.java"), encoding="utf-8") as f:
        src = f.read()
    nodes = []
    for line in src.splitlines():
        m = re.search(r'add\(n\("(\w+)", (\w+), (-?\d+), (-?\d+), (\d+), (\d+), (\d+), (\w+), (-?[\d.]+)\)(.*)\);', line)
        if not m:
            continue
        rest = m.group(10)
        req = re.search(r'\.req\(([^)]*)\)', rest)
        grp = re.search(r'\.group\("(\w+)"\)', rest)
        b = branches[m.group(2)]
        nodes.append({
            "id": m.group(1), "branch": m.group(2), "tab": b["tab"], "color": b["color"],
            "x": int(m.group(3)), "y": int(m.group(4)), "ranks": int(m.group(5)), "cost": int(m.group(6)),
            "level": int(m.group(7)),
            "requires": re.findall(r'"(\w+)"', req.group(1)) if req else [],
            "group": grp.group(1) if grp else "",
            "keystone": ".key(" in rest,
        })
    return branches, nodes


# ---------------------------------------------------------------- drawing helpers
def light(c, t=0.45):
    return mix(c, WHITE, t)


def sword(s, x0, y0, x1, y1, blade=STEEL, edge=WHITE, guard=GOLD, hilt=INK, guard_at=0.72):
    """A katana from tip (x0, y0) to pommel (x1, y1)."""
    pts = line_pts(x0, y0, x1, y1)
    n = len(pts)
    g = int(n * guard_at)
    for i, (x, y) in enumerate(pts):
        if i < g:
            s.put(x, y, blade)
            s.put(x + 1, y, edge if i % 2 == 0 else blade)
        elif i > g:
            s.put(x, y, hilt)
            s.put(x + 1, y, hilt if i % 2 else BROWN)
    gx, gy = pts[g]
    for d in (-1, 0, 1, 2):
        s.put(gx + d, gy - d + 1, guard)


def fist(s, ox, oy, col=SKIN, dark=SKIN_D):
    rows = ["..1111..",
            ".122221.",
            "12222221",
            "12121221",
            "12222221",
            ".122221.",
            "..1221..",
            "..1221.."]
    s.stamp(rows, {"1": dark, "2": col}, ox, oy)
    s.hline(ox + 2, ox + 5, oy + 1, light(col))


def heart(s, ox, oy, col=RED, dark=RED_D):
    rows = [".11.11.",
            "1221221",
            "1222221",
            ".12221.",
            "..121..",
            "...1..."]
    s.stamp(rows, {"1": dark, "2": col}, ox, oy)
    s.put(ox + 1, oy + 1, light(col, 0.6))


def orb(s, cx, cy, r, col):
    sphere(s, cx, cy, r, [darken(col, 0.45), darken(col, 0.7), col, light(col, 0.35), light(col, 0.7)])


def arrow(s, x0, y0, x1, y1, col, head=None):
    s.line(x0, y0, x1, y1, col)
    head = head or light(col)
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy) or 1
    ux, uy = dx / ln, dy / ln
    for a in (2.5, -2.5):
        ca, sa = math.cos(a), math.sin(a)
        hx, hy = ux * ca - uy * sa, ux * sa + uy * ca
        s.line(x1, y1, round(x1 + hx * 3), round(y1 + hy * 3), head)


def speed_lines(s, x, y, col, n=3, length=4, gap=2):
    for i in range(n):
        s.hline(x - (i % 2), x + length - 1 - (i % 2), y + i * gap, col)


def mask(s, ox, oy, col=BONE, dark=BONE_D, stripe=RED, horns=False):
    rows = [".22222.",
            "2222222",
            "2112112",
            "2222222",
            "2122212",
            ".23232.",
            "..222.."]
    s.stamp(rows, {"1": INK, "2": col, "3": dark}, ox, oy)
    s.vline(ox + 1, oy + 1, oy + 4, stripe)
    if horns:
        s.line(ox, oy, ox - 2, oy - 3, dark)
        s.line(ox + 6, oy, ox + 8, oy - 3, dark)


def minus(s, x, y, col=WHITE):
    s.hline(x, x + 2, y, col)


def plus(s, x, y, col=GREEN):
    s.hline(x - 1, x + 1, y, col)
    s.vline(x, y - 1, y + 1, col)


def ring(s, cx, cy, r, col):
    for a in range(0, 360, 6):
        s.put(round(cx + r * math.cos(math.radians(a))), round(cy + r * math.sin(math.radians(a))), col)


def burst(s, cx, cy, r, col, core=WHITE, spikes=8):
    for i in range(spikes):
        a = i * 2 * math.pi / spikes
        rr = r if i % 2 == 0 else r - 2
        s.line(cx, cy, round(cx + rr * math.cos(a)), round(cy + rr * math.sin(a)), col)
    s.fill(ellipse_set(cx, cy, 1.6, 1.6), core)


def finish(s):
    s.outline(None, keep=0.3)
    return s


# ---------------------------------------------------------------- the icons
def icons():
    d = {}

    def icon(fn):
        d[fn.__name__] = fn
        return fn

    # Hoho
    @icon
    def hh_swift(s):
        s.stamp(["..11....", ".1221...", ".12221..", ".122221.", "..12221.", "...1111."], {"1": CYAN_D, "2": CYAN}, 6, 7)
        speed_lines(s, 1, 6, light(CYAN), 3, 4, 2)

    @icon
    def hh_landing(s):
        arrow(s, 8, 2, 8, 10, CYAN)
        s.hline(2, 13, 13, STEEL_D)
        s.hline(4, 11, 12, CYAN_D)

    @icon
    def hh_cost(s):
        for i, a in enumerate((0.35, 0.6, 1.0)):
            c = mix(darken(CYAN, 0.4), CYAN, a)
            s.rect(2 + i * 4, 4, 3 + i * 4, 11, c)
            s.put(2 + i * 4, 3, c)
        minus(s, 12, 13, GOLD)
        minus(s, 12, 12, GOLD_D)

    @icon
    def hh_footing(s):
        for i in range(4):
            s.rect(2 + i * 3, 12 - i * 3, 13, 13 - i * 3, mix(STEEL_D, CYAN, i / 3))
        s.put(13, 2, WHITE)

    @icon
    def hh_quick(s):
        s.hline(4, 11, 2, GOLD)
        s.hline(4, 11, 13, GOLD)
        s.fill(poly_set([(5, 3), (10, 3), (8, 8), (7, 8)]), light(CYAN, 0.2))
        s.fill(poly_set([(7, 8), (8, 8), (10, 12), (5, 12)]), CYAN)
        s.vline(7, 8, 11, light(CYAN))

    @icon
    def hh_range(s):
        s.hline(2, 13, 8, CYAN)
        arrow(s, 3, 8, 13, 8, CYAN, WHITE)
        s.vline(2, 5, 11, STEEL_D)
        s.put(6, 5, CYAN_D)
        s.put(9, 11, CYAN_D)

    @icon
    def hh_utsusemi(s):
        # the shed shell: a pale robe left behind, the real body already gone
        shell = poly_set([(6, 3), (9, 3), (12, 13), (3, 13)])
        s.fill(shell, mix(WHITE, CYAN, 0.25))
        s.fill(ellipse_set(7.5, 2.5, 1.6, 1.6), mix(WHITE, CYAN, 0.25))
        s.fill(poly_set([(7, 6), (8, 6), (9, 12), (6, 12)]), INK)
        speed_lines(s, 12, 3, CYAN, 3, 3, 2)

    # Zanjutsu
    @icon
    def zj_basics(s):
        sword(s, 13, 2, 3, 12)

    @icon
    def zj_bond(s):
        sword(s, 11, 2, 3, 10)
        heart(s, 8, 9, RED, RED_D)

    @icon
    def zj_sweep(s):
        for a in range(200, 341, 7):
            r = math.radians(a)
            s.put(round(8 + 6 * math.cos(r)), round(11 + 6 * math.sin(r)), light(RED, 0.5) if a > 280 else RED)
            s.put(round(8 + 5 * math.cos(r)), round(11 + 5 * math.sin(r)), RED_D)
        sword(s, 14, 4, 9, 13)

    @icon
    def zj_rhythm(s):
        ring(s, 7, 8, 5, STEEL_D)
        s.vline(7, 4, 8, WHITE)
        s.hline(7, 10, 8, RED)
        for a in (0, 90, 180, 270):
            r = math.radians(a)
            s.put(round(7 + 5 * math.cos(r)), round(8 + 5 * math.sin(r)), GOLD)
        minus(s, 12, 13, GOLD)

    @icon
    def zj_iaido(s):
        s.line(3, 13, 10, 6, INK)
        s.line(4, 13, 11, 6, C("3a2a3e"))
        s.line(10, 6, 13, 3, STEEL)
        s.line(11, 6, 14, 3, WHITE)
        s.put(9, 7, GOLD)
        s.put(10, 8, GOLD)
        speed_lines(s, 1, 2, light(RED), 2, 4, 2)

    @icon
    def zj_reach(s):
        sword(s, 10, 5, 2, 13)
        arrow(s, 10, 5, 14, 1, RED, WHITE)

    @icon
    def zj_release(s):
        s.fill(poly_set([(8, 1), (12, 7), (11, 13), (5, 13), (4, 7)]), RED_D)
        s.fill(poly_set([(8, 4), (10, 8), (10, 12), (6, 12), (6, 8)]), RED)
        sword(s, 8, 2, 8, 14, guard_at=0.7)
        minus(s, 12, 14, GOLD)

    @icon
    def zj_ryote(s):
        sword(s, 14, 1, 4, 11)
        sword(s, 1, 1, 11, 11, guard_at=0.72)
        fist(s, 4, 8)

    # Hakuda
    @icon
    def hk_conditioning(s):
        heart(s, 1, 4)
        s.rect(10, 6, 14, 7, STEEL_D)
        s.rect(9, 4, 9, 9, STEEL)
        s.rect(15, 4, 15, 9, STEEL)
        plus(s, 12, 12, GREEN)

    @icon
    def hk_iron(s):
        s.fill(poly_set([(3, 2), (12, 2), (12, 8), (7.5, 13), (3, 8)]), STEEL_D)
        s.fill(poly_set([(4, 3), (11, 3), (11, 8), (7.5, 12), (4, 8)]), STEEL)
        s.vline(7, 3, 11, WHITE)
        s.hline(4, 11, 6, C("e8a23c"))

    @icon
    def hk_fist(s):
        fist(s, 4, 4)
        speed_lines(s, 0, 5, C("e8a23c"), 3, 3, 2)

    @icon
    def hk_stance(s):
        s.hline(1, 14, 13, BROWN)
        s.rect(3, 9, 5, 12, C("e8a23c"))
        s.rect(10, 9, 12, 12, C("e8a23c"))
        s.line(4, 9, 7, 4, C("b07020"))
        s.line(11, 9, 8, 4, C("b07020"))
        s.fill(ellipse_set(7.5, 2.5, 1.5, 1.5), SKIN)

    @icon
    def hk_throw(s):
        for a in range(180, 360, 8):
            r = math.radians(a)
            s.put(round(8 + 5 * math.cos(r)), round(9 + 5 * math.sin(r)), C("e8a23c"))
        arrow(s, 12, 8, 13, 12, C("e8a23c"), WHITE)
        fist(s, 0, 8)

    @icon
    def hk_secondwind(s):
        heart(s, 4, 6)
        for i, y in enumerate((2, 4, 13)):
            s.hline(1 + i, 5 + i, y, light(C("e8a23c")))
        s.line(11, 2, 14, 5, WHITE)
        plus(s, 13, 11, GREEN)

    @icon
    def hk_sokotsu(s):
        ring(s, 9, 8, 6, C("e8a23c"))
        ring(s, 9, 8, 4, light(C("e8a23c")))
        fist(s, 1, 4)

    # Kido
    @icon
    def kd_pool(s):
        s.fill(poly_set([(7.5, 1), (12, 8), (11, 12), (8, 14), (4, 12), (3, 8)]), VIOLET_D)
        s.fill(poly_set([(7.5, 3), (11, 8), (10, 11), (8, 13), (5, 11), (4, 8)]), VIOLET)
        s.put(6, 8, WHITE)
        s.put(6, 9, light(VIOLET))

    @icon
    def kd_regen(s):
        orb(s, 7, 8, 3.5, VIOLET)
        for a in range(-60, 230, 8):
            r = math.radians(a)
            s.put(round(7.5 + 6 * math.cos(r)), round(8 + 6 * math.sin(r)), light(VIOLET))
        arrow(s, 13, 9, 13, 11, light(VIOLET), WHITE)

    @icon
    def kd_sense(s):
        # Reiraku: spirit ribbons
        for x in range(1, 15):
            s.put(x, round(5 + 2 * math.sin(x / 2.0)), RED)
            s.put(x, round(10 + 2 * math.sin(x / 2.0 + 2)), WHITE)
        s.fill(ellipse_set(13, 5, 1.2, 1.2), RED_D)

    @icon
    def kd_hado(s):
        burst(s, 8, 8, 7, VIOLET, WHITE, 10)
        s.fill(ellipse_set(8, 8, 2.5, 2.5), light(VIOLET, 0.6))
        s.put(8, 8, WHITE)

    @icon
    def kd_incant(s):
        s.rect(3, 3, 12, 12, C("eae1ca"))
        s.rect(2, 2, 13, 3, BROWN)
        s.rect(2, 12, 13, 13, BROWN)
        for y in (5, 7, 9):
            s.hline(5, 10, y, VIOLET_D)
        s.put(10, 11, RED)
        minus(s, 12, 14, GOLD)

    @icon
    def kd_danku(s):
        s.fill(poly_set([(7.5, 1), (13, 4), (13, 11), (7.5, 14), (2, 11), (2, 4)]), mix(VIOLET, WHITE, 0.55))
        s.fill(poly_set([(7.5, 3), (11, 5), (11, 10), (7.5, 12), (4, 10), (4, 5)]), mix(VIOLET, WHITE, 0.3))
        s.line(7, 3, 7, 12, WHITE)
        arrow(s, 15, 7, 13, 7, RED, RED)

    @icon
    def kd_kaido(s):
        s.fill(ellipse_set(7.5, 8, 6, 6), C("2f7a3a", 160))
        s.fill(ellipse_set(7.5, 8, 4, 4), C("6cdb7a", 200))
        s.rect(6, 4, 9, 12, WHITE)
        s.rect(4, 6, 11, 9, WHITE)

    # Cross-art
    @icon
    def x_senka(s):
        pink, pink_d = C("f4b8d0"), C("c0607e")
        for i in range(5):
            a = -math.pi / 2 + i * 2 * math.pi / 5
            cx, cy = 7.5 + 3.6 * math.cos(a), 7.5 + 3.6 * math.sin(a)
            s.fill(ellipse_set(cx, cy, 2.4, 2.4), pink)
            s.put(round(7.5 + 5.4 * math.cos(a)), round(7.5 + 5.4 * math.sin(a)), pink_d)
        s.fill(ellipse_set(7.5, 7.5, 1.3, 1.3), GOLD)
        s.line(1, 14, 14, 1, WHITE)

    @icon
    def x_shunko(s):
        bolt = poly_set([(9, 0), (3, 8), (7, 8), (5, 15), (12, 6), (8, 6), (11, 0)])
        s.fill(bolt, C("f2cc5a"))
        s.line(9, 1, 5, 7, WHITE)
        s.put(1, 3, light(VIOLET))
        s.put(14, 10, light(VIOLET))
        s.put(2, 12, light(C("e8a23c")))

    # Hollowfication
    @icon
    def hl_instinct(s):
        s.fill(ellipse_set(7.5, 8, 6.5, 3.6), C("f2e06a"))
        s.fill(ellipse_set(7.5, 8, 1.2, 3.2), INK)
        s.hline(1, 14, 4, INK)
        s.put(7, 7, RED)

    @icon
    def hl_endure(s):
        mask(s, 4, 3)
        s.fill(set((x, y) for x in range(8, 12) for y in range(3, 10) if (x + y) % 2 == 0), BONE_D)
        minus(s, 12, 14, GOLD)

    @icon
    def hl_cero(s):
        orb(s, 5, 8, 3.6, RED)
        s.rect(8, 7, 15, 9, RED)
        s.hline(8, 15, 8, C("ff9a9a"))
        s.put(5, 7, WHITE)

    @icon
    def hl_regen(s):
        mask(s, 2, 3)
        plus(s, 12, 11, GREEN)
        plus(s, 12, 4, GREEN_D)

    @icon
    def hl_cero_cost(s):
        orb(s, 7, 7, 4.5, RED)
        s.put(6, 5, WHITE)
        minus(s, 11, 13, GOLD)
        minus(s, 11, 14, GOLD_D)

    @icon
    def hl_speed(s):
        mask(s, 7, 4)
        speed_lines(s, 1, 5, BONE, 3, 5, 2)

    @icon
    def hl_devour(s):
        rows = ["2222222222",
                "2.2.2.2.2.",
                "..........",
                "..........",
                ".1.1.1.1.1",
                "1111111111"]
        s.stamp(rows, {"1": BONE_D, "2": BONE}, 3, 4)
        s.fill(ellipse_set(8, 7, 2, 1), RED_D)

    @icon
    def hl_boso(s):
        mask(s, 4, 5, horns=True)
        s.vline(1, 9, 14, RED)
        s.vline(14, 9, 14, RED)
        s.put(2, 12, RED_D)
        s.put(13, 12, RED_D)

    # Quincy
    @icon
    def qc_pfeil(s):
        arrow(s, 2, 13, 13, 2, BLUE, WHITE)
        s.line(3, 13, 14, 2, light(BLUE))
        s.put(2, 11, BLUE_D)
        s.put(4, 13, BLUE_D)
        minus(s, 11, 13, GOLD)

    @icon
    def qc_gather(s):
        for (x, y) in ((2, 2), (13, 3), (2, 13), (13, 12), (7, 1), (1, 8), (14, 7), (8, 14)):
            s.put(x, y, light(BLUE))
            tx, ty = 7.5 + (x - 7.5) * 0.45, 7.5 + (y - 7.5) * 0.45
            s.put(round(tx), round(ty), BLUE)
        s.fill(ellipse_set(7.5, 7.5, 1.5, 1.5), WHITE)

    @icon
    def qc_licht(s):
        for x, y in ((3, 1), (7, 3), (11, 0), (5, 7), (12, 6), (9, 9)):
            s.line(x, y, x, y + 4, light(BLUE))
            s.put(x, y + 5, WHITE)
        s.hline(1, 14, 14, BLUE_D)

    @icon
    def qc_vene(s):
        s.fill(poly_set([(7.5, 1), (13, 3), (12, 10), (7.5, 14), (3, 10), (2, 3)]), BLUE_D)
        s.fill(poly_set([(7.5, 3), (11, 4), (10, 9), (7.5, 12), (5, 9), (4, 4)]), BLUE)
        s.line(5, 4, 7, 8, RED)
        s.line(10, 4, 8, 8, RED)
        s.line(7, 8, 7, 11, RED)
        minus(s, 12, 14, GOLD)

    @icon
    def qc_arterie(s):
        arrow(s, 2, 13, 13, 2, BLUE, WHITE)
        for x in range(1, 15):
            y = 12 if x < 5 else 12 - (3 if x == 6 else -2 if x == 8 else 0)
            s.put(x, y, RED)

    @icon
    def qc_seele(s):
        s.line(3, 12, 13, 2, light(BLUE, 0.7))
        s.line(4, 12, 14, 2, BLUE)
        s.line(2, 11, 12, 1, BLUE_D)
        s.rect(1, 12, 4, 14, STEEL_D)
        s.put(2, 13, WHITE)

    @icon
    def qc_ransotengai(s):
        s.hline(2, 13, 2, BROWN)
        s.vline(7, 1, 3, BROWN)
        for x0, x1, y1 in ((3, 4, 9), (7, 7, 6), (12, 11, 9)):
            s.line(x0, 3, x1, y1, light(BLUE, 0.6))
        s.fill(ellipse_set(7, 7, 1.4, 1.4), SKIN)
        s.vline(7, 8, 11, BLUE)
        s.line(7, 11, 5, 14, BLUE)
        s.line(7, 11, 9, 14, BLUE)
        s.line(7, 9, 4, 9, BLUE)
        s.line(7, 9, 11, 9, BLUE)

    # Fullbring
    @icon
    def fb_matter(s):
        s.fill(poly_set([(7.5, 2), (13, 5), (13, 11), (7.5, 14), (2, 11), (2, 5)]), BROWN)
        s.fill(poly_set([(7.5, 2), (13, 5), (7.5, 8), (2, 5)]), C("b07a48"))
        s.fill(ellipse_set(7.5, 10, 2, 1.3), GREEN)
        s.put(7, 10, INK)
        s.put(8, 10, INK)

    @icon
    def fb_bringer(s):
        for i, (x, y) in enumerate(((1, 12), (6, 8), (11, 4))):
            s.hline(x, x + 3, y, mix(GREEN_D, GREEN, i / 2))
            s.hline(x, x + 3, y + 1, GREEN_D)
        speed_lines(s, 8, 11, light(GREEN), 2, 5, 2)

    @icon
    def fb_blast(s):
        burst(s, 8, 8, 7, GREEN, WHITE, 8)

    @icon
    def fb_clad(s):
        s.fill(poly_set([(3, 2), (12, 2), (13, 7), (11, 13), (4, 13), (2, 7)]), INK)
        s.fill(poly_set([(4, 3), (11, 3), (12, 7), (10, 12), (5, 12), (3, 7)]), C("3a3a46"))
        s.line(5, 4, 5, 11, GREEN)
        s.line(10, 4, 10, 11, GREEN)
        s.hline(5, 10, 7, light(GREEN))

    @icon
    def fb_focus(s):
        ring(s, 7.5, 7.5, 6, GREEN)
        ring(s, 7.5, 7.5, 3.5, light(GREEN))
        s.fill(ellipse_set(7.5, 7.5, 1.2, 1.2), WHITE)
        s.vline(7, 0, 2, GREEN_D)
        s.vline(7, 13, 15, GREEN_D)

    @icon
    def fb_reach(s):
        s.fill(ellipse_set(12, 8, 2, 2), RED)
        arrow(s, 10, 8, 3, 8, GREEN, WHITE)
        s.line(10, 6, 7, 4, light(GREEN))
        s.line(10, 10, 7, 12, light(GREEN))

    @icon
    def fb_boots(s):
        rows = ["..1111....",
                "..1221....",
                "..1221....",
                "..1221....",
                "..122211..",
                ".12222221.",
                "1222222221",
                "1111111111"]
        s.stamp(rows, {"1": BROWN_D, "2": BROWN}, 3, 4)
        s.hline(3, 5, 4, GREEN)
        s.put(4, 12, darken(BROWN, 0.6))
        s.put(8, 11, darken(BROWN, 0.6))

    # Hollow (Arrancar): drawn in hollow_skill_icons.py
    from hollow_skill_icons import ICONS as ARRANCAR_ICONS
    d.update(ARRANCAR_ICONS)
    return d


def seals():
    d = {}

    def seal(fn):
        d["seal_" + fn.__name__] = fn
        return fn

    @seal
    def hoho(s):
        s.fill(poly_set([(2, 10), (8, 3), (13, 3), (8, 7), (12, 7), (6, 12)]), CYAN)
        s.line(3, 10, 9, 4, WHITE)

    @seal
    def zanjutsu(s):
        sword(s, 13, 2, 3, 12)

    @seal
    def hakuda(s):
        fist(s, 4, 4)

    @seal
    def kido(s):
        ring(s, 7.5, 7.5, 6, VIOLET)
        tri1 = [(7.5, 2), (12.5, 10.5), (2.5, 10.5)]
        tri2 = [(7.5, 13), (12.5, 4.5), (2.5, 4.5)]
        for t in (tri1, tri2):
            for i in range(3):
                s.line(round(t[i][0]), round(t[i][1]), round(t[(i + 1) % 3][0]), round(t[(i + 1) % 3][1]), light(VIOLET))

    @seal
    def hollow(s):
        mask(s, 4, 4, horns=True)

    @seal
    def quincy(s):
        ring(s, 7.5, 7.5, 6.5, BLUE)
        pts = [(7.5 + 6 * math.cos(-math.pi / 2 + i * 4 * math.pi / 5), 7.5 + 6 * math.sin(-math.pi / 2 + i * 4 * math.pi / 5)) for i in range(5)]
        for i in range(5):
            s.line(round(pts[i][0]), round(pts[i][1]), round(pts[(i + 1) % 5][0]), round(pts[(i + 1) % 5][1]), light(BLUE))

    @seal
    def cross(s):
        """Cross-Art: a Quincy cross, silver-blue, arms flaring outward (pattee) to a point, blue stone at the
        centre. Lit from the top left in three flat steps; the outline comes from finish()."""
        hi, mid, lo = C("eef4fc"), C("b8cce6"), C("6f8cb4")

        def half_width(d):
            return 0 if d == 6 else 2 if d >= 4 else 1

        for y in range(1, 14):
            for x in range(1, 14):
                dx, dy = x - 7, y - 7
                vert = abs(dy) <= 6 and abs(dx) <= half_width(abs(dy))
                horiz = abs(dx) <= 6 and abs(dy) <= half_width(abs(dx))
                if not (vert or horiz):
                    continue
                side = dx if vert and not horiz else dy if horiz and not vert else dx + dy
                s.put(x, y, hi if side < 0 else mid if side == 0 else lo)
        # the stone at the centre and a glint
        for x, y in ((7, 6), (6, 7), (8, 7), (7, 8)):
            s.put(x, y, BLUE_D)
        s.put(7, 7, BLUE)
        s.put(6, 6, WHITE)
        # bright tips
        for x, y in ((7, 1), (1, 7), (13, 7), (7, 13)):
            s.put(x, y, hi)

    @seal
    def fullbring(s):
        s.line(7, 1, 7, 4, GOLD)
        s.fill(poly_set([(7.5, 4), (12, 8), (7.5, 14), (3, 8)]), GREEN_D)
        s.fill(poly_set([(7.5, 6), (10, 8), (7.5, 12), (5, 8)]), GREEN)
        s.put(7, 7, WHITE)

    from hollow_skill_icons import SEALS as ARRANCAR_SEALS
    d.update(ARRANCAR_SEALS)
    return d


def button(s):
    """A little tree of nodes."""
    for a, b in (((7, 3), (3, 9)), ((8, 3), (12, 9)), ((3, 9), (3, 13)), ((12, 9), (12, 13))):
        s.line(*a, *b, GOLD_D)
    for x, y, c in ((7, 2, GOLD), (3, 9, CYAN), (12, 9, RED), (3, 13, VIOLET), (12, 13, C("e8a23c"))):
        s.rect(x - 1, y - 1, x + 1, y + 1, c)
        s.put(x - 1, y - 1, light(c, 0.6))


# ---------------------------------------------------------------- preview and layout checks
def seg_hits_box(x0, y0, x1, y1, cx, cy, h):
    """True if the segment passes through the square of half-size h at (cx, cy)."""
    steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for i in range(steps + 1):
        t = i / steps
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        if abs(x - cx) < h and abs(y - cy) < h:
            return True
    return False


def check(branches, nodes):
    problems = []
    by = {n["id"]: n for n in nodes}
    for tab in sorted({n["tab"] for n in nodes}):
        on = [n for n in nodes if n["tab"] == tab]
        for i, a in enumerate(on):
            for b in on[i + 1:]:
                if a["x"] == b["x"] and a["y"] == b["y"]:
                    problems.append("same cell: %s %s" % (a["id"], b["id"]))
        segs = []
        for n in on:
            for r in n["requires"]:
                f = by.get(r)
                if f is None:
                    problems.append("%s requires unknown %s" % (n["id"], r))
                    continue
                segs.append((f, n))
        for f, n in segs:
            for o in on:
                if o is f or o is n:
                    continue
                h = (KEY_HALF if o["keystone"] else HALF) + 4
                if seg_hits_box(f["x"] * GX, f["y"] * GY, n["x"] * GX, n["y"] * GY, o["x"] * GX, o["y"] * GY, h):
                    problems.append("line %s -> %s crosses %s" % (f["id"], n["id"], o["id"]))
        # crossing lines
        for i in range(len(segs)):
            for j in range(i + 1, len(segs)):
                a, b = segs[i], segs[j]
                if len({a[0]["id"], a[1]["id"], b[0]["id"], b[1]["id"]}) < 4:
                    continue
                if intersect((a[0]["x"], a[0]["y"]), (a[1]["x"], a[1]["y"]), (b[0]["x"], b[0]["y"]), (b[1]["x"], b[1]["y"])):
                    problems.append("lines cross: %s->%s and %s->%s" % (a[0]["id"], a[1]["id"], b[0]["id"], b[1]["id"]))
    return problems


def intersect(p1, p2, p3, p4):
    def ccw(a, b, c):
        return (c[1] - a[1]) * (b[0] - a[0]) - (b[1] - a[1]) * (c[0] - a[0])
    d1, d2, d3, d4 = ccw(p3, p4, p1), ccw(p3, p4, p2), ccw(p1, p2, p3), ccw(p1, p2, p4)
    return d1 * d2 < 0 and d3 * d4 < 0


def preview(branches, nodes, path):
    S = 2  # preview scale
    tabs = sorted({n["tab"] for n in nodes})
    names = {0: "ZANKENSOKI ARTS", 1: "HOLLOWFICATION", 2: "QUINCY", 3: "FULLBRING", 4: "HOLLOW (ARRANCAR)"}
    panels = []
    for tab in tabs:
        on = [n for n in nodes if n["tab"] == tab]
        xs = [n["x"] for n in on] + [b["sealX"] for b in branches.values() if b["tab"] == tab]
        minx, maxx = min(xs), max(xs)
        maxy = max(n["y"] for n in on)
        w = ((maxx - minx) * GX + 90) * S
        h = ((maxy + 1) * GY + 110) * S
        im = Image.new("RGBA", (w, h), (12, 13, 20, 255))
        dr = ImageDraw.Draw(im)
        dr.text((8, 6), names.get(tab, str(tab)), fill=(228, 182, 76, 255))
        ox, oy = (-minx * GX + 45) * S, (GY + 40) * S

        def P(x, y):
            return ox + x * GX * S, oy + y * GY * S
        by = {n["id"]: n for n in nodes}
        for bk, b in branches.items():
            if b["tab"] != tab or bk == "CROSS":
                continue
            sx, sy = P(b["sealX"], -1)
            for n in on:
                if n["branch"] == bk and not n["requires"]:
                    dr.line([(sx, sy), P(n["x"], n["y"])], fill=darken(b["color"], 0.45), width=2 * S)
        for n in on:
            for r in n["requires"]:
                f = by[r]
                dr.line([P(f["x"], f["y"]), P(n["x"], n["y"])], fill=n["color"], width=2 * S)
        for n in on:
            for o in on:
                if n["group"] and o is not n and o["group"] == n["group"] and n["id"] < o["id"]:
                    (x0, y0), (x1, y1) = P(n["x"], n["y"]), P(o["x"], o["y"])
                    for k in range(0, 21, 2):
                        t = k / 20
                        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
                        dr.rectangle([x - 2, y - 2, x + 2, y + 2], fill=(176, 107, 255, 255))
        for bk, b in branches.items():
            if b["tab"] != tab or bk == "CROSS":
                continue
            sx, sy = P(b["sealX"], -1)
            hs = SEAL_HALF * S
            dr.rectangle([sx - hs, sy - hs, sx + hs, sy + hs], fill=(16, 18, 28, 255), outline=b["color"], width=S)
            ic = Image.open(os.path.join(OUT, "seal_%s.png" % b["id"])).resize((16 * S, 16 * S), Image.NEAREST)
            im.alpha_composite(ic, (int(sx - 8 * S), int(sy - 8 * S)))
            dr.text((sx - 3 * len(b["id"]), sy - hs - 14), b["id"].upper(), fill=b["color"])
        for n in on:
            cx, cy = P(n["x"], n["y"])
            hh = (KEY_HALF if n["keystone"] else HALF) * S
            dr.rectangle([cx - hh, cy - hh, cx + hh, cy + hh], fill=darken(n["color"], 0.3), outline=n["color"], width=S)
            if n["keystone"]:
                dr.rectangle([cx - hh + 2 * S, cy - hh + 2 * S, cx + hh - 2 * S, cy + hh - 2 * S], outline=GOLD, width=1)
            size = (20 if n["keystone"] else 16) * S
            ic = Image.open(os.path.join(OUT, n["id"] + ".png")).resize((size, size), Image.NEAREST)
            im.alpha_composite(ic, (int(cx - size / 2), int(cy - size / 2)))
            if n["group"]:
                dr.polygon([(cx + hh, cy - hh - 6), (cx + hh + 6, cy - hh), (cx + hh, cy - hh + 6), (cx + hh - 6, cy - hh)], fill=(176, 107, 255, 255))
            dr.text((cx - hh, cy + hh + 3), "%s %d/%d" % (n["id"], n["ranks"], n["ranks"]), fill=(200, 200, 210, 255))
            label = "%dpt" % n["cost"] + (" Lv%d" % n["level"] if n["level"] else "")
            dr.text((cx - hh, cy + hh + 14), label, fill=(228, 182, 76, 255))
        panels.append(im)
    W = max(p.width for p in panels)
    H = sum(p.height for p in panels) + 8 * (len(panels) - 1)
    sheet = Image.new("RGBA", (W, H), (40, 40, 48, 255))
    y = 0
    for p in panels:
        sheet.alpha_composite(p, (0, y))
        y += p.height + 8
    os.makedirs(os.path.dirname(path), exist_ok=True)
    sheet.save(path)


def main():
    branches, nodes = parse()
    if len(nodes) < 40:
        sys.exit("parsed only %d nodes from SkillTree.java" % len(nodes))
    os.makedirs(OUT, exist_ok=True)
    draw = icons()
    written = []
    missing = []
    for n in nodes:
        fn = draw.get(n["id"])
        if fn is None:
            missing.append(n["id"])
            continue
        s = Sprite(16)
        fn(s)
        finish(s).save(os.path.join(OUT, n["id"] + ".png"))
        written.append(os.path.join(OUT, n["id"] + ".png"))
    for name, fn in seals().items():
        s = Sprite(16)
        fn(s)
        finish(s).save(os.path.join(OUT, name + ".png"))
        written.append(os.path.join(OUT, name + ".png"))
    s = Sprite(16)
    button(s)
    finish(s).save(os.path.join(OUT, "button.png"))
    written.append(os.path.join(OUT, "button.png"))
    if missing:
        sys.exit("no icon drawn for: " + ", ".join(missing))
    contact_sheet(written, os.path.join(PREVIEW_DIR, "skill_icons.png"), scale=6, cols=10, bg=(22, 24, 37, 255))
    preview(branches, nodes, os.path.join(PREVIEW_DIR, "skill_tree.png"))
    problems = check(branches, nodes)
    print("skill icons: %d nodes, %d files written to %s" % (len(nodes), len(written), OUT))
    for p in problems:
        print("LAYOUT PROBLEM:", p)
    if problems:
        sys.exit(1)


if __name__ == "__main__":
    main()
