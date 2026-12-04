"""Creature-lane textures of batch 3: the 20 Hollow mask trophies (16x16 block textures that are
also the flat item icons), the trophy plaque, the Hooleer watcher block, the hide bedroll
(64x64, vanilla straw_bed UV layout), the boss relic icons (32x32) and the worn
Crown of Hueco Mundo (64x32 humanoid layer).

    python ModSource/tools/textures/boss_drops.py

Each mask follows the mob's own head (tools/models/mob_<kind>.py, read only) so trophy and
mob agree. The trophy models render solid, so every mask texture is fully opaque: the mask
is mounted on the dark wooden plaque of mask_trophy_back.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from art3 import *  # noqa: E402,F401,F403
from art3 import T, lit, hval, shade_set, save_module, N  # noqa: E402
import garments as G  # noqa: E402  (read only: box helpers)

# ============================================================================ palettes (0 light .. deep)
BONE = ramp("ffffff", "f1ede4", "dcd6c8", "bdb5a4", "958c7c", "6c6458")
WEATH = ramp("e6e4d6", "cfcdbd", "b4b2a0", "959582", "74766a", "55584e")
SAND = ramp("fcf3dc", "efdfb8", "d9c596", "b9a274", "927b52", "6a5638")
WOOD = ramp("6e4c34", "5a3e2a", "4a3222", "3a261a", "2c1c12", "1e130c")
GOLD = ramp("fff4b0", "f4cc48", "c8961c", "86600e", "4a3406")
FUR = ramp("7a8294", "5e6578", "474d60", "353a4c", "262a38", "181b26")
BLK = ramp("6a6470", "4a4450", "332e3a", "231f2a", "16131c", "0c0a10")       # black bone / horn
FLESH_G = ramp("e8ffb0", "b8f04a", "7cc828", "4a8c1c", "2a5414", "14300c")   # acid gland
LEECH = ramp("6e8a5a", "4a6640", "32482e", "22321f", "141f14", "0a110a")
ORANGE = ramp("fff0a0", "ffc040", "ff8c1a", "d45a0a", "8a3006", "4a1804")
REDV = C("c8283a")
OUT = C("120c0a")
VOID = C("0c0a0e")


def compose(*sprites, w=32):
    s = Sprite(w)
    for sp in sprites:
        s.px.update(sp.px)
    return s


# ============================================================================ plaque
def plaque():
    """Dark wooden plaque: horizontal boards with wavy grain, seamless."""
    s = Sprite(N)
    for y in range(N):
        board = y // 4
        ry = y % 4
        for x in range(N):
            g = math.sin((x + board * 7) * 0.7 + ry * 1.3 + math.sin(x * 0.39 + board) * 1.6)
            g += (hval(x, y, 77) - 0.5) * 0.9
            lvl = 2.2 - (0.9 if g > 0.8 else 0) + (0.8 if g < -0.7 else 0)
            if ry == 0:
                lvl -= 0.8
            if ry == 3:
                lvl = 4.4
            s.put(x, y, T(WOOD, lvl))
    for (x, y) in ((3, 1), (11, 5), (6, 9), (14, 13)):     # knots
        s.put(x, y, WOOD[4])
        s.put((x + 1) % N, y, WOOD[3])
    return s


def mask_trophy_back():
    return plaque()


def plaque_face():
    """The plaque behind a mask: the wood with a bevelled frame (lit top-left)."""
    s = plaque()
    for i in range(N):
        s.put(i, 0, mix(s.get(i, 0), C("8a6448"), 0.55))
        s.put(0, i, mix(s.get(0, i), C("8a6448"), 0.45))
        s.put(i, N - 1, WOOD[5])
        s.put(N - 1, i, WOOD[5])
    return s


# ============================================================================ masks
FEAT = {
    "k": VOID, "W": BONE[0],
    "Y": C("f6d23a"), "y": C("fff4a8"), "R": C("e42a2a"), "G": C("b8f040"), "E": C("3ce07a"),
    "B": C("8ad8ff"), "P": C("ff7ab8"), "V": C("b060f0"),
    "r": C("c01c1c"), "A": GOLD[0], "a": GOLD[1], "u": GOLD[3],
    "h": C("f08a28"), "H": C("b05414"), "n": BLK[2], "N": BLK[1],
    "c": C("1c1a24"), "C": C("2e2c38"),
    "T": C("16141c"), "t": C("2c2834"), "O": ORANGE[2], "o": ORANGE[3], "e": C("efe6cc"),
    "l": C("6a4428"), "Q": C("fff2a0"),
    "f": C("b07850"), "F": C("8a5a3a"), "b": C("f0c858"), "d": C("b88a2a"),
    "m": C("8e9474"), "v": C("6e7a5c"), "p": C("ff96c0"), "g": C("2ab060"),
}
BONECH = "wxXW"      # auto-shaded bone; x/X force shadow tones, W forces highlight
SOLID = set("wxXW")   # chars that count as mask surface for rim lighting


def mask_tex(rows, bone=BONE, extra=None, base=1.3, outline=True, fill=None):
    """fill: optional ramp; every '.' cell then becomes that shaggy fur instead of the plaque."""
    assert len(rows) == 16, len(rows)
    for r in rows:
        assert len(r) == 16, (r, len(r))
    pal = dict(FEAT)
    if extra:
        pal.update(extra)
    m = Sprite(N)
    grid = {(x, y): ch for y, r in enumerate(rows) for x, ch in enumerate(r) if ch != "."}
    surf = {p for p, ch in grid.items() if ch in SOLID or ch in "kYRGEBPVrpg"}
    cx, cy, rad = 7.5, 7.0, 7.0
    for (x, y), ch in grid.items():
        if ch in BONECH:
            lvl = base - lit(x, y, cx, cy, rad) * 0.9
            if ch == "x":
                lvl = max(lvl, 3.0)
            elif ch == "X":
                lvl = max(lvl, 4.0)
            elif ch == "W":
                lvl = 0
            else:
                tl = ((x - 1, y) not in grid) or ((x, y - 1) not in grid)
                br = ((x + 1, y) not in grid) or ((x, y + 1) not in grid)
                if br:
                    lvl += 1.3
                elif tl:
                    lvl -= 1.0
                # sockets: the lower-right rim catches light, the upper-left rim is shaded
                if grid.get((x, y - 1)) == "k" or grid.get((x - 1, y)) == "k":
                    lvl -= 0.7
                if grid.get((x, y + 1)) == "k" or grid.get((x + 1, y)) == "k":
                    lvl += 0.9
            m.put(x, y, T(bone, lvl))
        else:
            m.put(x, y, pal[ch])
    if outline:
        m.outline(OUT)
    s = plaque_face()
    if fill is not None:
        for y in range(N):
            for x in range(N):
                if (x, y) not in m.px:
                    strand = math.sin((x * 1.3 + y * 0.6) + hval(x // 2, y, 5) * 3.0)
                    s.put(x, y, T(fill, 2.2 - 0.9 * strand + (y / 15.0) * 1.2 - (1 if hval(x, y, 9) > 0.86 else 0)))
    s.px.update(m.px)
    # a soft cast shadow on the plaque to the lower right of the outline
    for (x, y) in list(m.px):
        p = (x + 1, y + 1)
        if p not in m.px and 0 <= p[0] < N and 0 <= p[1] < N:
            s.put(*p, darken(s.get(*p), 0.6))
    return s


MASKS = {
    "fishbone_d": (dict(), [
        "................",
        "...x............",
        "...wx...........",
        "..wwwx..........",
        ".wwwwwwwx.......",
        ".wwkkwwwwwwx....",
        ".wkYkkxwwwwwwx..",
        ".wwkkwxwwwwwwwx.",
        ".wwwwwxWkWkWkWw.",
        ".wwwwxkkkkkkkkk.",
        ".wwwwxwkWkWkWkw.",
        ".wwwwxwwwwwwwx..",
        "..wwwwwwwwwx....",
        "...xwwwwwx......",
        ".....xxx........",
        "................"]),
    "hexapodus": (dict(), [
        "................",
        ".....wwwwww.....",
        "...wwwwwwwwww...",
        "..wwwwwwwwwwww..",
        ".wwwwwwwwwwwwww.",
        ".wwkkkkwwkkkkww.",
        ".wwkRRkwwkRRkww.",
        ".wwkRRkwwkRRkww.",
        ".wwkkkkwwkkkkww.",
        ".wwwwwwxxwwwwww.",
        ".wkwwwwwwwwwwkw.",
        ".wkkWkWkWkWkkkw.",
        "..wkkkkkkkkkkw..",
        "..wwkWkWkWkWww..",
        "....wwwwwwww....",
        "................"]),
    "acidwire": (dict(), [
        ".x............x.",
        ".wx..........xw.",
        "..wx........xw..",
        "...wwwwwwwwww...",
        "..wwwwwwwwwwww..",
        "..xxkkwwwwkkxx..",
        "..wkGGkwwkGGkw..",
        "..wwkkwwwwkkww..",
        "...wwwwwwwwww...",
        "....wwxwwxww....",
        "....wkkkkkkw....",
        "....kWkWWkWk....",
        "....wkkkkkkw....",
        ".....wWwwWw.....",
        "......xxxx......",
        "................"]),
    "shrieker": (dict(), [
        "...c..cccc..c...",
        "....cccccccc....",
        "...wwwwwwwwww...",
        "..wwwwwwwwwwww..",
        "..XwwwwwwwwwwX..",
        "..wXXwwwwwwXXw..",
        "..wwkYkwwkYkww..",
        "..wwwwwwwwwwww..",
        "..kwwwwxxwwwwk..",
        "..kWkWkWkWkWkk..",
        "..kkkkkkkkkkkk..",
        "..kkWkWkWkWkWk..",
        "..wkkkkkkkkkkw..",
        "...wwwwwwwwww...",
        ".....wwwwww.....",
        "................"]),
    "grand_fisher": (dict(l=C("1e140c")), [
        "........lQQ.....",
        ".......l.QQ.....",
        ".....wwlwww.....",
        "...wwwwwwwwww...",
        "..wwwwwwwwwwww..",
        ".wwwwwwwwwwwwww.",
        ".wxkkYkwwkYkkxw.",
        ".wwwwwwwwwwwwww.",
        ".wwwwwxwwxwwwww.",
        ".wkkkkkkkkkkkkw.",
        ".wkWxWxWxWxWxkw.",
        ".wkWxWxWxWxWxkw.",
        ".wkkkkkkkkkkkkw.",
        "..wwwwwwwwwwww..",
        "....wwwwwwww....",
        "................"]),
    "gillian": (dict(), [
        "....cccccccc....",
        "..ccCwwwwwwCcc..",
        ".cCwwwwwwwwwwCc.",
        ".cwwwwwwwwwwwwc.",
        ".cwkkkwwwkkkwwc.",
        ".cwkkkkwkkkkwwc.",
        ".cwkkkkwkkkkwwc.",
        ".cwwkkwwWwkkwwc.",
        ".cwwwwwwWWWWWWWw",
        ".cwwwwwwwxxxxxx.",
        ".cwkWkWkWkWkwwc.",
        ".cwkkkkkkkkkwwc.",
        ".ccwwwwwwwwwwcc.",
        "..ccwwwwwwwwcc..",
        "...cccccccccc...",
        "................"]),
    "forest_gillian": (dict(c=C("2e2e34"), C=C("44444a")), [
        "....cccccccc....",
        "..ccCwwmwwwCcc..",
        ".cCwwwvmwwwwwCc.",
        ".cwwwwwwwwwmwwc.",
        ".cwkkkwwwkkkwwc.",
        ".cwkkkkwkkkkmwc.",
        ".cwkkkkwkkkkwwc.",
        ".cwwkkmwWwkkwwc.",
        ".cwwwwwwWWWWxwc.",
        ".cwwwwwwwxxxwwc.",
        ".cwwkkkkkkkkwwc.",
        ".cwkwwwwwwwwkwc.",
        ".ckwwwmwwwwwwkc.",
        "..cwwwwwwvwwwc..",
        "...ccwwwwwwcc...",
        "....cccccccc...."]),
    "evolving_gillian": (dict(), [
        ".rr..........rr.",
        "..rW........Wr..",
        "..cWcccccccWcc..",
        ".cCwwwwwwwwwwCc.",
        ".cwwwXwwwwwwwwc.",
        ".cwkkkwwXkkkwwc.",
        ".cwkRkwwwkRkwwc.",
        ".cwkkkwXwkkkwwc.",
        ".cwrwwwWWWwrwwc.",
        ".cwrwwwwWWxrwwc.",
        ".cwkWkkkkkkWkwc.",
        ".cwkkWkWkWkkkwc.",
        ".ccwkkkkkkkkwcc.",
        "..ccwwwXwwwwcc..",
        "...cccccccccc...",
        "................"]),
    "hooleer": (dict(), [
        "..ww........ww..",
        "..wwx......xww..",
        "...wwwwwwwwww...",
        "..wwwwwwwwwwww..",
        "..wwkkkwwkkkww..",
        "..wkkkkwwkkkkw..",
        "..wwkkwwwwkkww..",
        "..wwwwwkkwwwww..",
        "..wkWkWkWkWkWw..",
        "...wwwwwwwwww...",
        "TTTTTTTTTTTTTTTT",
        "TttTeeeeeeeeTtTT",
        "TTeeooOOOOooeeTT",
        "TTeeoOOkkOOoeeTT",
        "TTTeeooOkOoeeTTT",
        "TTTTTTTTTTTTTTTT"]),
    "runuganga": (dict(), [
        "................",
        ".wwwwwwwwwwwwww.",
        ".wwwwwwwwwwwwww.",
        ".wwwwwwwwwwwwww.",
        ".wxxxxxwwxxxxxw.",
        ".wkkYYkwwkYYkkw.",
        ".wwwwwwwwwwwwww.",
        ".wwwwwwwwwwwwww.",
        ".wwwwwwxxwwwwww.",
        ".wwwwwwwwwwwwww.",
        ".wkkkkkkkkkkkkw.",
        ".wkWkWkWkWkWkkw.",
        ".wkkkkkkkkkkkkw.",
        ".wwwwwwwwwwwwww.",
        ".xxxxxxxxxxxxxx.",
        "................"]),
    "adjuchas_grimmjow": (dict(), [
        "..x..........x..",
        "..wx........xw..",
        "..wwwwwwwwwwww..",
        ".wwwwwwwwwwwwww.",
        ".wwxwwwwwwwwxww.",
        ".wkkBkwwwwkBkkw.",
        ".wwkkkwwwwkkkww.",
        ".wwwwwwwwwwwwww.",
        "..wwwwwwwwwwww..",
        "...wwwwkkwwww...",
        "...wwwwkkwwww...",
        "...wxwwwwwwxw...",
        "....wkkkkkkw....",
        "....kWkkkkWk....",
        ".....wwwwww.....",
        "................"]),
    "adjuchas_shawlong": (dict(), [
        ".......xx.......",
        "x......ww......x",
        ".xw...wwww...wx.",
        "..ww.wwwwww.ww..",
        "...wwwwwwwwww...",
        "...wxwwwwwwxw...",
        "..wkkYYwwYYkkw..",
        "...wwwwwwwwww...",
        "....wwwwwwww....",
        "....wwwwwwww....",
        ".....wwwwww.....",
        ".....wkkkkw.....",
        "......wWWw......",
        "......wwww......",
        ".......ww.......",
        ".......x........"]),
    "adjuchas_yylfordt": (dict(), [
        "n..............n",
        "Nn............nN",
        "wN............Nw",
        "wwwwwwwwwwwwwwww",
        ".xwwwwwwwwwwwwx.",
        "...wwwwwwwwww...",
        "...wkRkwwkRkw...",
        "...wwkwwwwkww...",
        "...wwwwwwwwww...",
        "..wwwwwwwwwwww..",
        "..wwwwwwwwwwww..",
        "..wwkkwwwwkkww..",
        "..wwkkwwwwkkww..",
        "..wwwwwwwwwwww..",
        "...xwwwwwwwwx...",
        "................"]),
    "adjuchas_apacci": (dict(), [
        "w.w..........w.w",
        "w.w..w....w..w.w",
        ".ww.w......w.ww.",
        "..www......www..",
        "....ww....ww....",
        ".....wwwwww.....",
        "....wwwwwwww....",
        "....wPkwwkPw....",
        "....wwwwwwww....",
        ".....wwwwww.....",
        ".....wwwwww.....",
        ".....wwwwww.....",
        ".....wwwwww.....",
        "......wkkw......",
        "......wwww......",
        "................"]),
    "adjuchas_sung_sun": (dict(), [
        "................",
        "....xwwwwwwx....",
        "..wwwwpwwpwwww..",
        ".wwwwwpwwpwwwww.",
        "wxxwwwpwwpwwwxxw",
        "wPkwwwpwwpwwwkPw",
        "wPPwwwwwwwwwwPPw",
        ".wwwwwwwwwwwwww.",
        "..wwwwwwwwwwww..",
        "...wwxwwwwxww...",
        "....wwwwwwww....",
        ".....wwwwww.....",
        ".....kkkkkk.....",
        ".....WkkkkW.....",
        ".....W....W.....",
        "................"]),
    "vasto_harribel": (dict(), [
        "....bbbbbbbb....",
        "...bbdbbbbdbb...",
        "..bbfffffffbbb..",
        "..bffFffffFffb..",
        "..bfkEffffEkfb..",
        "..bfffffffffbb..",
        "..wwwwwwwwwwww..",
        ".wwwwwwwwwwwwww.",
        ".wkWkWkWkWkWkkw.",
        ".wkkkkkkkkkkkkw.",
        ".wkkWkWkWkWkWkw.",
        ".wwkkkkkkkkkkww.",
        "..wwwwwwwwwwww..",
        "...wwwwwwwwww...",
        ".....wwwwww.....",
        "................"]),
    "vasto_baraggan": (dict(), [
        "...A..A..A..A...",
        "...aA.aAAa.Aa...",
        "..aaaRaaaaRaaa..",
        "..uuuuuuuuuuuu..",
        "..wwwwwwwwwwww..",
        ".wwwwwwwwwwwwww.",
        ".wkkkkwwwwkkkkw.",
        ".wkkVkwwwwkVkkw.",
        ".wwkkkwwwwkkkww.",
        ".wwwwwwkkwwwwww.",
        "..wwwwwkkwwwww..",
        "..wWkWkWkWkWkw..",
        "..wkWkWkWkWkWw..",
        "...wwwwwwwwww...",
        "....xwwwwwwx....",
        "................"]),
    "vasto_ulquiorra": (dict(), [
        ".x............x.",
        ".wx..........xw.",
        "..w..........w..",
        "..ww.wwwwww.ww..",
        "...wwwwwwwwww...",
        "..cwwwwwwwwwwc..",
        "..cxxxxxxxxxxc..",
        "..cwwwwwwwwwwc..",
        "..ckEkwwwwkEkc..",
        "..cwgwwwwwwgwc..",
        "..cwgwwwwwwgwc..",
        "..cwwgwwwwgwwc..",
        "..cwwgwwwwgwwc..",
        "...cwwwwwwwwc...",
        "....cwwwwwwc....",
        "................"]),
    "vasto_white": (dict(), [
        "x..............x",
        "wx............xw",
        ".wx..........xw.",
        "..wwwwwxxwwwww..",
        "..wwwwwxxwwwww..",
        "..wwwwwxxwwwww..",
        "..wkkkwwwwkkkw..",
        "..wkYYkwwkYYkw..",
        "..wwkkwwwwkkww..",
        "...wwwwwwwwww...",
        "...wwwwkkwwww...",
        "..wkkkkkkkkkkw..",
        "..wkWkWkWkWkWw..",
        "..wkkkkkkkkkkw..",
        "...wwwwwwwwww...",
        "................"]),
    "vasto_horned": (dict(), [
        "w..............w",
        "wx............xw",
        "ww..h.hhhh.h..ww",
        "wwwhhhhhhhhhhwww",
        "xwwwwwwwwwwwwwwx",
        ".xxwwwwwwwwwwxx.",
        "..wkkkwwwwkkkw..",
        "..wkYkwwwwkYkw..",
        "..wwkcwwwwckww..",
        "..wwwcwwwwcwww..",
        "..wwwcwkkwcwww..",
        "..wkkkkkkkkkkw..",
        "..wkWkWkWkWkWw..",
        "...wwwwwwwwww...",
        "....wwwwwwww....",
        "................"]),
}
MASK_BONE = {"runuganga": SAND, "forest_gillian": WEATH}
MASK_ORDER = ["fishbone_d", "hexapodus", "acidwire", "shrieker", "grand_fisher",
              "gillian", "forest_gillian", "evolving_gillian", "hooleer", "runuganga",
              "adjuchas_grimmjow", "adjuchas_shawlong", "adjuchas_yylfordt", "adjuchas_apacci",
              "adjuchas_sung_sun", "vasto_harribel", "vasto_baraggan", "vasto_ulquiorra",
              "vasto_white", "vasto_horned"]


FURRY = {"grand_fisher": ramp("b07a48", "8a5a34", "6e4426", "52301a", "3a2010", "24140a"),
         "shrieker": ramp("a8ac60", "868a44", "666c32", "4a5024", "323818", "1e220e")}


def mask(kind):
    extra, rows = MASKS[kind]
    return mask_tex(rows, MASK_BONE.get(kind, BONE), extra, fill=FURRY.get(kind))


# ============================================================================ hooleer watcher
def bone_block():
    """Bone-block style face: vertical bone ridges with knuckle bands top and bottom."""
    s = Sprite(N)
    for y in range(N):
        for x in range(N):
            ph = x % 4
            lvl = [1.0, 1.6, 2.2, 3.0][ph]
            lvl += (hval(x, y, 5) - 0.5) * 0.7
            if y in (0, 15):
                lvl = 3.4 if y == 15 else 0.6
            elif y in (1, 14):
                lvl = 1.2 if y == 1 else 2.8
            s.put(x, y, T(BONE, lvl))
    return s


def watcher(open_eye):
    s = bone_block()
    cx, cy = 7.5, 7.5
    LID = ramp("8a7a86", "6a5a68", "4e404e", "382c38", "241a24")      # Hooleer's tar-dark lid flesh
    lids = ellipse_set(cx, cy, 5.6, 3.8)
    for (x, y) in lids:
        edge = any((x + dx, y + dy) not in lids for dx, dy in N4)
        s.put(x, y, BLK[4] if edge else T(LID, 1.6 + (y - cy) * 0.45 - lit(x, y, cx, cy, 5) * 0.6))
    if open_eye:
        white = ellipse_set(cx, cy, 4.5, 2.7)
        for (x, y) in white:
            s.put(x, y, C("f8f0d8") if y <= 7 else C("dccfb0"))
        for (x, y) in ellipse_set(cx, cy, 2.9, 2.9):
            if (x, y) in white or abs(y - cy) < 2.5:
                d = math.hypot(x - cx, y - cy)
                if (x, y) in lids:
                    s.put(x, y, ORANGE[0] if d < 1.0 else ORANGE[1] if d < 1.9 else ORANGE[2] if d < 2.6 else ORANGE[3])
        for y in range(5, 11):
            s.put(7, y, VOID)
            s.put(8, y, VOID)
        s.put(6, 6, C("ffffff"))
        for (x, y) in ((3, 7), (12, 8), (4, 9), (11, 6)):          # bloodshot veins
            s.put(x, y, REDV)
    else:
        for x in range(2, 14):                                       # closed seam with lashes
            y = 8 if 5 <= x <= 10 else 7
            s.put(x, y, VOID)
            if x % 2 == 0 and 3 <= x <= 12:
                s.put(x, y + 1, BLK[3])
        for x in range(5, 11):
            s.put(x, 5, LID[0])                                      # lit crease of the upper lid
    return s


# ============================================================================ hide bedroll (64x64)
# Face rectangles in pixels (x0, y0, x1, y1), exclusive ends, from the UVs of the vanilla
# models minecraft:block/straw_bed_head and straw_bed_foot (UV units x4 on a 64x64 sheet).
# kind: "top" = cushion top, "side" = cushion side, "bot" = underside, "fringe" = thin fur planes.
BED_RECTS = [
    # head: mattress part [0,0,0]-[16,4,8]
    (8, 21, 24, 25, "side"), (0, 21, 8, 25, "side"), (32, 21, 48, 25, "side"), (24, 21, 32, 25, "side"),
    (8, 13, 24, 21, "top"), (24, 13, 40, 21, "bot"),
    # head: pillow roll [0,0,8]-[16,5,16]
    (8, 8, 24, 13, "pside"), (0, 8, 8, 13, "pside"), (32, 8, 48, 13, "pside"), (24, 8, 32, 13, "pside"),
    (8, 0, 24, 8, "pillow"), (24, 0, 40, 8, "bot"),
    # head: overhang planes beside the pillow
    (4, 25, 6, 33, "fringe"), (6, 25, 8, 33, "fringe"), (40, 0, 42, 8, "fringe"), (42, 0, 44, 8, "fringe"),
    (4, 33, 6, 38, "fringe"), (6, 33, 8, 38, "fringe"), (40, 13, 42, 18, "fringe"), (42, 13, 44, 18, "fringe"),
    (0, 25, 2, 33, "fringe"), (2, 25, 4, 33, "fringe"), (0, 0, 2, 8, "fringe"), (2, 0, 4, 8, "fringe"),
    (0, 33, 2, 38, "fringe"), (2, 33, 4, 38, "fringe"), (0, 13, 2, 18, "fringe"), (2, 13, 4, 18, "fringe"),
    # head: ground fringe planes
    (48, 17, 51, 25, "fringe"), (51, 17, 54, 25, "fringe"), (54, 17, 57, 25, "fringe"), (57, 17, 60, 25, "fringe"),
    # foot: [0,0,0]-[16,4,16]
    (16, 41, 32, 45, "side"), (0, 41, 16, 45, "side"), (32, 41, 48, 45, "side"),
    (16, 25, 32, 41, "top"), (32, 25, 48, 41, "bot"),
    # foot: ground fringe planes
    (0, 45, 16, 48, "fringe"), (0, 48, 16, 51, "fringe"),
    (48, 25, 51, 41, "fringe"), (51, 25, 54, 41, "fringe"), (54, 25, 57, 41, "fringe"), (57, 25, 60, 41, "fringe"),
]


def fur_lvl(x, y, seed=0):
    """Dark Adjuchas fur: diagonal strands with clumps."""
    strand = math.sin((x * 0.9 + y * 0.45) * 1.7 + smooth(x, y, seed) * 4.0)
    return 2.4 - 0.7 * strand + (hval(x, y, seed) - 0.5) * 0.9


def smooth(x, y, seed):
    return G.smooth_noise(x, y, 3.0, seed)


def hide_bedroll():
    s = Sprite(64)
    for (x0, y0, x1, y1, kind) in BED_RECTS:
        w, h = x1 - x0, y1 - y0
        for y in range(y0, y1):
            for x in range(x0, x1):
                lx, ly = x - x0, y - y0
                lvl = fur_lvl(x, y, 3)
                a = 255
                if kind == "top":
                    if lx == 0 or ly == 0:
                        lvl -= 0.6
                    if lx == w - 1 or ly == h - 1:
                        lvl += 0.6
                    if (lx * 3 + ly * 5) % 23 == 0:
                        lvl = 0.4                       # pale guard hairs
                elif kind == "pillow":
                    band = ly % 4                       # rolled hide: wraps across the roll
                    lvl += [-0.6, 0.0, 0.4, 1.3][band]
                    if lx in (3, 12) and band in (1, 2):
                        lvl = 4.2                       # binding cords
                        s.put(x, y, C("6a5038"))
                        continue
                elif kind in ("side", "pside"):
                    lvl += 0.6 + ly * 0.25
                    if ly == 0:
                        lvl -= 1.0
                elif kind == "bot":
                    lvl = 3.6 + (hval(x, y, 9) - 0.5)
                    s.put(x, y, T(ramp("5a4232", "4a3426", "3a281c", "2c1e14", "201610"), lvl - 1.5))
                    continue                            # underside: the raw leather back
                else:                                   # fringe: ragged strands
                    r = hval(x, y, 21)
                    if r < 0.28:
                        continue
                    a = 255 if r > 0.45 else 170
                    lvl += 0.4
                c = T(FUR, lvl)
                s.put(x, y, (c[0], c[1], c[2], a))
    return s


# ============================================================================ relic icons (32x32)
def grand_fisher_lure():
    """A brown hair tendril curling up from the lower left to a glowing decoy bulb."""
    s = Sprite(32)
    curve = bezier((5, 30), (4, 10), (19, 12), 200)
    tend = set()
    for i, (x, y) in enumerate(curve):
        w = 1.6 - 0.8 * (i / 200)
        for (px, py) in ellipse_set(x, y, w, w):
            tend.add((px, py))
    TEN = ramp("b08050", "8a5a34", "6a4024", "4a2a16", "2c180c")
    shade_set(s, tend, TEN, base=2.0)
    for i in range(0, 200, 14):                        # segment rings
        x, y = curve[i]
        s.put(int(x + 0.5), int(y + 0.5), TEN[4])
    # the decoy: a pale glowing bulb with a little figure inside
    GL = ramp("ffffff", "fff8c8", "ffe680", "f0b840", "b87818")
    cx, cy = 22.0, 17.5
    sphere(s, cx, cy, 6.0, list(reversed(GL)))
    fig = ["..k..", ".kkk.", "k.k.k", "..k..", ".k.k."]
    for j, row in enumerate(fig):
        for i, ch in enumerate(row):
            if ch == "k":
                s.put(int(cx) - 2 + i, int(cy) - 2 + j, C("c88a30"))
    s.put(19, 14, C("ffffff"))
    s.put(20, 14, C("ffffff"))
    s.put(19, 15, C("ffffff"))
    s.outline(C("2a1a0c"))
    s.outline(C("fff0a0", 90), only={p for p in s.px if math.hypot(p[0] - cx, p[1] - cy) < 8.5})
    for (x, y) in ((28, 10), (29, 22), (15, 24), (27, 27)):
        s.put(x, y, C("fff2a0", 200))
    return s


def shrieker_leech():
    """A fat black-green leech curled into a C, glossy, sucker mouth with teeth."""
    s = Sprite(32)
    body = set()
    curve = bezier((24, 8), (2, 10), (14, 26), 160)
    for i, (x, y) in enumerate(curve):
        t = i / 160
        r = 2.2 + 3.0 * math.sin(math.pi * min(1, t * 1.1))
        body |= ellipse_set(x, y, r, r)
    shade_set(s, body, LEECH, base=2.6, spread=1.8)
    for i in range(10, 160, 16):                        # segment creases
        x, y = curve[i]
        tx, ty = curve[min(159, i + 2)][0] - x, curve[min(159, i + 2)][1] - y
        ln = math.hypot(tx, ty) or 1
        nx, ny = -ty / ln, tx / ln
        for k in range(-5, 6):
            p = (int(round(x + nx * k * 0.8)), int(round(y + ny * k * 0.8)))
            if p in body and s.get(*p) not in (LEECH[0],):
                s.put(*p, LEECH[4])
    for (x, y) in ((11, 11), (8, 15), (9, 19), (14, 22)):   # glossy highlights
        s.put(x, y, C("b8d8a0"))
    for (x, y) in ((13, 10), (7, 17), (16, 20)):            # sickly green spots
        s.put(x, y, C("8af040"))
    # sucker mouth at the head end (upper right)
    for (x, y) in ellipse_set(24.5, 8.5, 2.6, 2.6):
        s.put(x, y, C("3a1418"))
    for (x, y) in ((23, 7), (25, 7), (26, 9), (23, 10), (25, 10)):
        s.put(x, y, C("efe6cc"))
    s.put(24, 8, C("120608"))
    s.outline(C("060a06"))
    return s


def acidwire_gland():
    """A swollen green sac with dark veins, a torn duct on top and acid dripping below."""
    s = Sprite(32)
    sac = ellipse_set(15.5, 16.5, 9.0, 8.5)
    sphere(s, 15.5, 16.5, 9.0, list(reversed(FLESH_G))[1:])
    for (x, y) in sac:                                   # translucent inner glow, darker rim
        if math.hypot((x - 15.5) / 9.0, (y - 16.5) / 8.5) > 0.86:
            s.put(x, y, FLESH_G[4])
    vein = C("2a4a14")
    for pts in ([(9, 12), (12, 15), (11, 19), (13, 22)], [(19, 10), (18, 14), (21, 17)],
                [(15, 20), (18, 22), (20, 21)]):
        for i in range(len(pts) - 1):
            s.line(*pts[i], *pts[i + 1], vein)
    for (x, y) in ellipse_set(12.0, 12.5, 2.0, 1.6):
        s.put(x, y, C("f4ffd0"))
    duct = {(x, y) for x in range(14, 18) for y in range(4, 9)}
    shade_set(s, duct, ramp("d89a9a", "b46a70", "8a4450", "5a2834", "381420"), base=2.0)
    s.hline(14, 17, 4, C("2a0c14"))
    drips = [(12, 25, 27), (18, 25, 29), (22, 23, 25)]
    for (x, y0, y1) in drips:
        s.vline(x, y0, y1 - 1, FLESH_G[2])
        s.put(x, y1, FLESH_G[1])
        s.put(x, y1 + 1, FLESH_G[3])
    s.outline(C("0e1a06"))
    for (x, y) in ((8, 29), (24, 30)):
        s.put(x, y, C("b8f04a", 220))
    return s


def hooleer_eye():
    """A huge bloodshot eyeball: pale sclera, burning orange iris, black slit pupil."""
    s = Sprite(32)
    cx, cy, r = 15.5, 15.5, 12.0
    SC = ramp("fffaf0", "f2e8d4", "dccdb0", "b8a688", "8a7a60")
    sphere(s, cx, cy, r, list(reversed(SC)))
    veins = [[(4, 12), (7, 13), (9, 12)], [(5, 20), (8, 19), (10, 20)], [(26, 9), (23, 11), (21, 11)],
             [(27, 20), (24, 19), (22, 21)], [(14, 26), (15, 23)], [(12, 5), (13, 8)], [(7, 13), (8, 15)]]
    for v in veins:
        for i in range(len(v) - 1):
            s.line(*v[i], *v[i + 1], REDV)
    for (x, y) in ellipse_set(cx + 0.5, cy + 0.5, 6.6, 6.6):
        d = math.hypot(x - cx - 0.5, y - cy - 0.5)
        ang = math.atan2(y - cy, x - cx)
        streak = 0.5 * math.sin(ang * 9)
        lvl = 1.0 + d / 6.6 * 3.0 + streak
        s.put(x, y, T(ORANGE, lvl))
    for y in range(int(cy) - 5, int(cy) + 7):            # slit pupil, wider in the middle
        hw = 1 if abs(y - cy - 0.5) < 3 else 0
        for x in range(16 - hw, 17 + hw - (1 if hw else 0)):
            s.put(x, y, VOID)
    s.put(16, int(cy) - 6, ORANGE[4])
    for (x, y) in ((11, 10), (12, 10), (11, 11)):        # wet highlight
        s.put(x, y, C("ffffff"))
    s.put(20, 20, C("ffe0a0"))
    s.outline(C("1a0a08"))
    return s


def runuganga_heart():
    """A heart of packed white sand, a glowing core in its cracks, sand trickling from it."""
    s = Sprite(32)
    shape = set()
    shape |= ellipse_set(11.0, 12.0, 6.5, 6.5)
    shape |= ellipse_set(20.0, 12.5, 6.5, 6.5)
    shape |= poly_set([(5, 14), (26, 14), (17, 28), (15, 28)])
    shape |= {(x, y) for x in range(13, 18) for y in range(3, 8)}       # aorta stub
    shape |= {(x, y) for x in range(19, 22) for y in range(4, 8)}
    shade_set(s, shape, SAND, base=2.0, spread=1.8)
    for (x, y) in shape:                                 # grainy sand texture
        if hval(x, y, 41) > 0.82:
            c = s.get(x, y)
            s.put(x, y, darken(c, 0.88))
    glow = ramp("fff8d8", "ffd870", "f0a030")
    for pts in ([(10, 12), (13, 16), (12, 20)], [(19, 11), (17, 16), (19, 21)], [(13, 16), (17, 16)]):
        for i in range(len(pts) - 1):
            for (x, y) in line_pts(*pts[i], *pts[i + 1]):
                s.put(x, y, glow[1])
    for (x, y) in ((13, 16), (17, 16)):
        s.put(x, y, glow[0])
    s.hline(13, 17, 3, SAND[4])
    s.outline(C("3a2c18"))
    for (x, y) in ((16, 29), (15, 30), (17, 31), (16, 31), (12, 30), (20, 29)):
        s.put(x, y, SAND[2])
    return s


def gillian_mask_plate():
    """A curved slab of white Menos bone: a broken mask plate with part of an eye socket."""
    s = Sprite(32)
    shape = poly_set([(4, 9), (12, 4), (24, 5), (29, 12), (27, 24), (18, 28), (8, 26), (3, 18)])
    # jagged broken edge along the lower right
    for (x, y) in list(shape):
        if x + y > 44 and hval(x, y, 3) > 0.5:
            shape.discard((x, y))
    sock = ellipse_set(12.0, 13.5, 4.0, 3.5)
    shade_set(s, shape, BONE, base=1.6, spread=2.0)
    for (x, y) in sock:
        if (x, y) in shape:
            s.put(x, y, VOID)
    for (x, y) in sock:                                  # socket rim
        for dx, dy in N4:
            p = (x + dx, y + dy)
            if p in shape and p not in sock:
                s.put(*p, BONE[0] if (dx > 0 or dy > 0) else BONE[4])
    for pts in ([(19, 8), (21, 13), (20, 17), (23, 21)], [(21, 13), (25, 13)]):   # cracks
        for i in range(len(pts) - 1):
            s.line(*pts[i], *pts[i + 1], BONE[5])
    for x in range(6, 26, 3):                            # the teeth ridge along the bottom
        if (x, 25 - (x // 12)) in shape:
            s.put(x, 24 - (x // 12), BONE[4])
    s.outline(C("2a241e"))
    return s


def curved_horn(s, p0, p1, p2, w0, w1, m, n=200, tip_dark=None):
    curve = bezier(p0, p1, p2, n)
    shape = {}
    for i, (x, y) in enumerate(curve):
        t = i / n
        w = w0 + (w1 - w0) * t
        for (px, py) in ellipse_set(x, y, max(0.5, w), max(0.5, w)):
            if (px, py) not in shape:
                shape[(px, py)] = t
    shade_set(s, shape.keys(), m, base=1.8, spread=1.6)
    if tip_dark:
        for p, t in shape.items():
            if t > 0.72:
                c = s.get(*p)
                s.put(*p, mix(c, tip_dark, min(1, (t - 0.72) * 3)))
    # growth ridges across the horn
    for i in range(12, int(n * 0.85), 18):
        x, y = curve[i]
        tx, ty = curve[i + 2][0] - x, curve[i + 2][1] - y
        ln = math.hypot(tx, ty) or 1
        nx, ny = -ty / ln, tx / ln
        w = w0 + (w1 - w0) * i / n
        for k in range(-int(w), int(w) + 1):
            p = (int(round(x + nx * k)), int(round(y + ny * k)))
            if p in shape:
                s.put(*p, darken(s.get(*p), 0.82))
    return set(shape)


def adjuchas_horn():
    s = Sprite(32)
    curved_horn(s, (6, 27), (4, 8), (26, 4), 3.6, 0.4, BONE, tip_dark=C("4a4034"))
    # broken root with marrow
    for (x, y) in ellipse_set(6.0, 27.0, 3.0, 1.6):
        s.put(x, y, C("c8a890"))
    s.put(6, 27, C("8a5a4a"))
    s.outline(C("2a221a"))
    return s


def adjuchas_pelt():
    """A stretched dark hide with four leg flaps, fur strands and a pale bone plate at the neck."""
    s = Sprite(32)
    shape = set()
    shape |= ellipse_set(15.5, 16.5, 9.5, 10.5)
    for (x0, y0, x1, y1) in ((7, 9, 2, 4), (24, 9, 29, 4), (7, 24, 2, 29), (24, 24, 29, 29)):
        for (x, y) in line_pts(x0, y0, x1, y1):
            shape |= ellipse_set(x, y, 1.8, 1.8)
    shape |= ellipse_set(15.5, 4.5, 3.0, 2.5)
    for (x, y) in shape:
        lvl = fur_lvl(x, y, 7) - lit(x, y, 15.5, 16.5, 10) * 0.9
        s.put(x, y, T(FUR, lvl))
    for (x, y) in shape:                                  # ragged fur edge
        if any((x + dx, y + dy) not in shape for dx, dy in N4):
            s.put(x, y, FUR[4] if hval(x, y, 2) > 0.4 else FUR[3])
    s.hline(13, 18, 16, FUR[5])                           # spine line down the back
    s.vline(15, 8, 25, FUR[4])
    s.vline(16, 8, 25, FUR[2])
    plate = {(x, y) for (x, y) in ellipse_set(15.5, 6.0, 3.6, 1.8)}
    shade_set(s, plate, BONE, base=1.4)
    s.outline(C("0c0e14"))
    return s


def vasto_crown_shard():
    """A broken piece of Baraggan's gold crown: band, one tall point, a red gem."""
    s = Sprite(32)
    band = poly_set([(4, 19), (25, 15), (27, 24), (6, 28)])
    point = poly_set([(11, 18), (16, 4), (20, 16)])
    small = poly_set([(21, 16), (25, 9), (26, 15)])
    shape = band | point | small
    # broken right edge
    for (x, y) in list(shape):
        if x >= 25 and hval(x, y, 8) > 0.45:
            shape.discard((x, y))
    shade_set(s, shape, GOLD, base=1.6, spread=1.8)
    for (x, y) in line_pts(5, 22, 26, 18):                # engraved band line
        if (x, y) in shape:
            s.put(x, y, GOLD[3])
    for (x, y) in line_pts(6, 26, 26, 22):
        if (x, y) in shape:
            s.put(x, y, GOLD[3])
    gem = ellipse_set(15.5, 15.0, 2.2, 2.2)
    for (x, y) in gem:
        s.put(x, y, C("e42a3a") if x + y < 31 else C("8a1020"))
    s.put(15, 14, C("ffb0b8"))
    s.put(16, 5, GOLD[0])
    s.outline(C("2a1a04"))
    return s


def vasto_shark_tooth():
    """A big white serrated tooth with a darker root."""
    s = Sprite(32)
    shape = poly_set([(6, 26), (26, 26), (17, 3), (15, 3)])
    shape |= ellipse_set(16.0, 26.0, 10.0, 3.0)
    shade_set(s, shape, BONE, base=1.3, spread=2.2)
    for y in range(4, 25, 2):                             # serrations on both edges
        row = sorted(x for (x, yy) in shape if yy == y)
        if row:
            s.put(row[0] - 1, y, BONE[2])
            s.put(row[-1] + 1, y, BONE[4])
    root = {(x, y) for (x, y) in shape if y >= 25}
    for (x, y) in root:
        s.put(x, y, mix(s.get(x, y), C("a08a6a"), 0.55))
    s.vline(14, 8, 22, BONE[0])
    s.outline(C("2a241c"))
    return s


def vasto_wing_bone():
    """A long black wing bone with knuckled joints, two thin finger bones and torn membrane."""
    s = Sprite(32)
    mem = poly_set([(9, 21), (24, 5), (27, 16)])
    for (x, y) in mem:
        if hval(x, y, 13) > 0.18:
            s.put(x, y, C("4e4060") if (x - y) % 6 else C("665478"))
    bone = set()
    for (x, y) in line_pts(4, 28, 16, 16):
        bone |= ellipse_set(x, y, 1.6, 1.6)
    for (x, y) in line_pts(16, 16, 25, 4):
        bone |= ellipse_set(x, y, 1.1, 1.1)
    for (x, y) in line_pts(16, 16, 28, 16):
        bone |= ellipse_set(x, y, 1.1, 1.1)
    for (x, y) in line_pts(16, 16, 23, 9):
        bone |= ellipse_set(x, y, 0.7, 0.7)
    bone |= ellipse_set(16.0, 16.0, 2.4, 2.4)
    bone |= ellipse_set(4.0, 28.0, 2.6, 2.4)
    shade_set(s, bone, BLK, base=2.2, spread=1.8)
    for (x, y) in ((15, 15), (3, 27), (9, 22)):
        s.put(x, y, BLK[0])
    s.put(25, 4, C("d8d0dc"))                             # pale claw tips
    s.put(28, 16, C("d8d0dc"))
    s.outline(C("050408"))
    return s


def vasto_horn():
    s = Sprite(32)
    curved_horn(s, (5, 27), (24, 27), (26, 3), 4.2, 0.4, BLK, tip_dark=None)
    for (x, y) in ellipse_set(5.0, 28.0, 2.8, 1.6):
        s.put(x, y, C("b8b0bc"))
    s.outline(C("030205"))
    for (x, y) in ((24, 14), (25, 10)):
        s.put(x, y, C("8a8494"))
    return s


def vasto_pale_mask():
    """A shard of a white mask: half a face with an eye slit and a red stripe down it."""
    s = Sprite(32)
    shape = poly_set([(6, 6), (18, 3), (26, 7), (27, 19), (22, 27), (12, 29), (8, 22), (5, 14)])
    for (x, y) in list(shape):                           # broken left edge
        if x < 12 and y > 12 and hval(x, y, 4) > 0.55:
            shape.discard((x, y))
    shade_set(s, shape, BONE, base=1.2, spread=2.0)
    eye = poly_set([(12, 13), (22, 11), (20, 15), (13, 15)])
    for p in eye:
        if p in shape:
            s.put(*p, VOID)
    s.put(18, 13, C("f6d23a"))
    for y in range(4, 27):                               # the red stripe through the eye
        for x in (17, 18):
            if (x, y) in shape and (x, y) not in eye:
                s.put(x, y, C("d42020") if x == 17 else C("9a1414"))
    for x in range(12, 22, 2):                            # tooth line
        s.put(x, 23, BONE[4])
        s.put(x, 24, BONE[3])
    s.outline(C("201a16"))
    return s


def crown_of_hueco_mundo():
    """A bone crown band seen from the front, five relic points: crown gold, shark tooth,
    black wing bone, black horn, pale red-striped shard."""
    s = Sprite(32)
    band = set()
    for x in range(3, 29):
        dy = int(round(((x - 15.5) / 13.0) ** 2 * 3))
        for y in range(20 - dy, 27 - dy):
            band.add((x, y))
    shade_set(s, band, BONE, base=1.6, spread=1.6)
    for x in range(3, 29):                               # rim lines
        dy = int(round(((x - 15.5) / 13.0) ** 2 * 3))
        s.put(x, 20 - dy, BONE[1])
        s.put(x, 26 - dy, BONE[4])
        if x % 4 == 1:
            s.put(x, 23 - dy, BONE[3])
    pts = []
    # 1 gold crown point (left)
    p = poly_set([(4, 19), (6, 9), (9, 18)])
    shade_set(s, p, GOLD, base=1.4)
    s.put(6, 13, C("e42a3a"))
    pts += list(p)
    # 2 shark tooth
    p = poly_set([(9, 19), (12, 6), (15, 19)])
    shade_set(s, p, BONE, base=1.0)
    for y in range(8, 19, 2):
        s.put(min(x for (x, yy) in p if yy == y) - 1, y, BONE[3])
    pts += list(p)
    # 3 black horn (tallest, centre)
    p = set()
    for (x, y) in line_pts(16, 19, 17, 2):
        p |= ellipse_set(x - (19 - y) * 0.05, y, max(0.5, 1.8 - (19 - y) * 0.09), 0.6)
    shade_set(s, p, BLK, base=2.0)
    pts += list(p)
    # 4 black wing bone with a pale claw
    p = set()
    for (x, y) in line_pts(21, 19, 24, 7):
        p |= ellipse_set(x, y, 0.9, 0.9)
    p |= ellipse_set(22.5, 13.0, 1.6, 1.6)
    shade_set(s, p, BLK, base=1.8)
    s.put(24, 6, C("e0d8e4"))
    pts += list(p)
    # 5 pale shard with a red stripe (right)
    p = poly_set([(25, 19), (27, 9), (29, 18)])
    shade_set(s, p, BONE, base=0.8)
    for (x, y) in p:
        if x == 27:
            s.put(x, y, C("d42020"))
    pts += list(p)
    # dark gem sockets in the band below each point
    for x in (6, 12, 16, 22, 27):
        dy = int(round(((x - 15.5) / 13.0) ** 2 * 3))
        s.put(x, 23 - dy, C("2a1418"))
        s.put(x, 22 - dy, C("6a2a3a"))
    s.outline(C("1a140e"))
    return s


# ============================================================================ worn crown (64x32)
def crown_layer():
    """The crown on the HAT layer: a bone band round the top of the head with five points on
    the front and sides, sitting above the eyes. HEAD box and hat top stay empty."""
    s = Sprite(64, 32)
    # face-local point profiles (row 0 = top). Points (rows 0-1) stand on the band (rows 2-3).
    prof = {
        "front": ["g..B..g.", "gg.BB.gg", "gg.BB.gg"],   # g gold point, B black horn (centre)
        "right": ["..T.....", ".TT..w..", ".TT.ww.."],   # T shark tooth, w wing bone
        "left": ["..r.....", ".rr..H..", ".rr.HH.."],    # r red-striped shard, H horn
        "back": ["........", "...TT...", "..TTTT.."],
    }
    gold = GOLD
    cols = {"g": lambda y: T(gold, 1 + y), "B": lambda y: T(BLK, 1 + y), "T": lambda y: T(BONE, y),
            "w": lambda y: T(BLK, 2 + y * 0.5), "H": lambda y: T(BLK, 1.5 + y * 0.5),
            "r": lambda y: C("d42020") if y == 1 else T(BONE, y)}

    def hat(f, x, y, fw, fh):
        # band on rows 2-3 (forehead, above the eyes), points on rows 0-1 (tip row, base row)
        if f in ("bottom", "top"):
            return None
        if y in (2, 3):
            lvl = 1.2 + G.FACE_LVL[f] + (1.0 if y == 3 else 0)
            if y == 2 and x % 3 == 1:
                return C("6a2a3a")                     # gem sockets
            return T(BONE, lvl)
        if y < 2:
            ch = prof[f][0 if y == 0 else 2][x]
            if ch == ".":
                return None
            return cols[ch](y * 2 + G.FACE_LVL[f])
        return None
    G.paint(s, G.HAT, hat)
    return s


# ============================================================================ registry
ITEMS = {
    "grand_fisher_lure": grand_fisher_lure, "shrieker_leech": shrieker_leech,
    "acidwire_gland": acidwire_gland, "hooleer_eye": hooleer_eye, "runuganga_heart": runuganga_heart,
    "gillian_mask_plate": gillian_mask_plate, "adjuchas_horn": adjuchas_horn,
    "adjuchas_pelt": adjuchas_pelt, "vasto_crown_shard": vasto_crown_shard,
    "vasto_shark_tooth": vasto_shark_tooth, "vasto_wing_bone": vasto_wing_bone,
    "vasto_horn": vasto_horn, "vasto_pale_mask": vasto_pale_mask,
    "crown_of_hueco_mundo": crown_of_hueco_mundo,
}
BLOCKS = {k + "_mask": (lambda k=k: mask(k)) for k in MASK_ORDER}
BLOCKS.update({
    "mask_trophy_back": mask_trophy_back,
    "hooleer_watcher": lambda: watcher(False),
    "hooleer_watcher_on": lambda: watcher(True),
})
TILING = {"mask_trophy_back", "hooleer_watcher", "hooleer_watcher_on"}
EXTRA = {
    "block/hide_bedroll.png": hide_bedroll,
    "entity/equipment/humanoid/crown_of_hueco_mundo.png": crown_layer,
}


def main():
    save_module(sys.modules[__name__])


if __name__ == "__main__":
    main()
