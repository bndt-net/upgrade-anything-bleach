"""Creature-lane textures of batch 3: the trophy plaque (the 20 Hollow mask trophies are now 3D
models with their own sheets, written by tools/models/mask_blocks.py), the Hooleer watcher block, the hide bedroll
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
import refresh as R  # noqa: E402  (texture refresh helpers, see STYLE.md; refresh ramps are dark-first)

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
# refresh (soft style) ramp for the watcher block, dark-first; the ramps above stay as the masks use them
BONE_S = R.soft_ramp("ddd6c6", 6, spread=0.32, hue=0.02, sat=0.04, at=3)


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
    """Refresh (soft style): bone-block face. Vertical bone ridges 4 px wide, each lit on its left column and
    turning away to the right in close shades, a soft blotch field across them; a knuckle band at the top
    (lit) and the bottom (shaded) so stacked blocks read as segments. Seamless left to right."""
    t = R.Tile(16)
    f = R.field(31, 16, ((1.0, 8), (0.5, 4)))
    for y in range(16):
        for x in range(16):
            k = (4, 3, 3, 2)[x % 4] + (1 if f[(x, y)] > 0.72 else -1 if f[(x, y)] < 0.22 else 0)
            if y == 0:
                k = 5 if x % 4 != 3 else 4
            elif y == 1:
                k = 4 if x % 4 != 3 else 3
            elif y == 14:
                k = 2
            elif y == 15:
                k = 1
            t.put(x, y, BONE_S[max(0, min(5, k))])
    return t


def watcher(open_eye):
    """Refresh (soft style): the Hooleer watcher. A tar-dark lidded eye set in the bone block: lids shaded
    softly from the top-left with a dark rim; closed, a crisp seam with lashes and a lit crease above; open,
    a cream white, a burning iris in soft bands round a black slit, a white glint and bloodshot veins."""
    s = bone_block()
    cx, cy = 7.5, 7.5
    lid = R.soft_ramp("5e4c5e", 5, spread=0.45, at=2)
    iris = R.soft_ramp("f07a1a", 5, spread=0.5, hue=0.02, at=2)
    white = R.soft_ramp("eee2c4", 3, spread=0.2)
    lids = ellipse_set(cx, cy, 5.6, 3.8)
    R.soft_shade(s, lids, lid, 1, 4)
    for (x, y) in lids:
        if any((x + dx, y + dy) not in lids for dx, dy in N4):
            s.put(x, y, lid[0])
    if open_eye:
        wh = ellipse_set(cx, cy, 4.5, 2.7)
        for (x, y) in wh:
            s.put(x, y, white[2] if y <= 6 else white[1] if y <= 8 else white[0])
        for (x, y) in ellipse_set(cx, cy, 2.9, 2.9):
            if (x, y) in lids and ((x, y) in wh or abs(y - cy) < 2.5):
                d = math.hypot(x - cx, y - cy)
                s.put(x, y, iris[4] if d < 1.0 else iris[3] if d < 1.9 else iris[2] if d < 2.6 else iris[1])
        for y in range(5, 11):
            s.put(7, y, VOID)
            s.put(8, y, VOID)
        s.put(6, 6, C("ffffff"))
        for (x, y) in ((3, 7), (12, 8), (4, 8), (11, 6)):
            s.put(x, y, REDV)
    else:
        for x in range(2, 14):
            y = 8 if 5 <= x <= 10 else 7
            s.put(x, y, VOID)
            if x % 2 == 0 and 3 <= x <= 12:
                s.put(x, y + 1, lid[0])
        for x in range(5, 11):
            s.put(x, 5, lid[4])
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
    """Refresh (soft style): the hide bedroll sheet (vanilla straw_bed UV layout). Dark slate Adjuchas fur in
    soft diagonal strands quantised onto close shades; the cushion top framed by a lit and a shaded edge
    with pale guard-hair tufts; the pillow roll banded as it wraps, two leather binding cords; the sides
    darkening toward the floor; the underside raw leather; the fringe planes cut into ragged locks."""
    s = Sprite(64)
    fur = R.soft_ramp("4c5266", 6, spread=0.45, hue=0.02, at=2)
    leather = R.soft_ramp("4a3426", 4, spread=0.35, at=2)
    cord = R.soft_ramp("7a5a3c", 3, spread=0.3)
    f = R.field(3, 64, ((1.0, 16), (0.6, 8), (0.3, 4)))
    for (x0, y0, x1, y1, kind) in BED_RECTS:
        w, h = x1 - x0, y1 - y0
        for y in range(y0, y1):
            for x in range(x0, x1):
                lx, ly = x - x0, y - y0
                v = 0.55 * f[(x, y)] + 0.45 * (0.5 + 0.5 * math.sin((x * 0.8 + y * 0.45) * 1.1 + f[(x, y)] * 5.0))
                k = 1 + int(v * 3.99)                       # 1..4
                if kind == "top":
                    if lx == 0 or ly == 0:
                        k = min(5, k + 1)
                    if lx == w - 1 or ly == h - 1:
                        k = max(0, k - 1)
                    if (lx * 3 + ly * 5) % 23 == 0:
                        k = 5                               # pale guard hairs
                elif kind == "pillow":
                    band = ly % 4
                    k = max(0, min(5, k + (1, 0, 0, -1)[band]))
                    if lx in (3, 12) and band in (1, 2):
                        s.put(x, y, cord[2 - band])
                        continue
                elif kind in ("side", "pside"):
                    k = max(0, k - (1 if ly >= h // 2 else 0) - (1 if ly == h - 1 else 0))
                    if ly == 0:
                        k = min(5, k + 1)
                elif kind == "bot":
                    s.put(x, y, leather[1 + (1 if f[(x, y)] > 0.55 else 0)])
                    continue
                else:                                       # fringe: ragged locks with gaps between
                    lock = (lx * 5 + ly * 2 + (x0 * 3)) % 7
                    if lock in (0, 3) and ly > 1:
                        continue
                    k = max(0, k - (1 if lock == 6 else 0))
                s.put(x, y, fur[k])
    return s


# ============================================================================ relic icons (32x32)
# refresh (soft style) helpers: one part shaded softly from the top-left with one lit and one shaded edge,
# round parts lit as spheres in even bands, tapering tubes shaded across their width
def _ramp_part(s, pts, ramp_, lo, hi, light=(1.0, 1.0), curve=0.3):
    pts = set(pts)
    R.soft_shade(s, pts, ramp_, lo, hi, light=light, curve=curve)
    R.rim_light(s, pts, ramp_)
    R.shade_edge(s, pts, ramp_)
    return pts


def _ball(s, pts, ramp_, cx, cy, r, lo, hi, lx=-0.55, ly=-0.6):
    n = hi - lo + 1
    lz = (1 - lx * lx - ly * ly) ** 0.5
    for (x, y) in pts:
        dx, dy = (x + 0.5 - cx) / r, (y + 0.5 - cy) / r
        dz = max(0.0, 1 - dx * dx - dy * dy) ** 0.5
        d = dx * lx + dy * ly + dz * lz
        f = max(0.0, min(0.999, (d + 0.25) / 1.25))
        s.put(x, y, ramp_[lo + int(f * n)])
    return set(pts)


def _tube(curve, w0, w1, n=None):
    """Pixels of a tapering tube along a bezier: {(x, y): (t, rel)} with rel -1 on the left (lit) flank."""
    shape = {}
    for y in range(32):
        for x in range(32):
            t, dist, along = nearest_on_curve(curve, x + 0.5, y + 0.5)
            r = w0 + (w1 - w0) * t
            if abs(dist) <= r and not (t == 0 and along < -0.6) and not (t >= 1 and along > 0.4):
                shape[(x, y)] = (t, dist / max(0.5, r))
    return shape


def _bands(rel, ks=(5, 4, 3, 2, 1)):
    """Shade index across a tube: lit flank .. shaded flank in close steps."""
    edges = (-0.55, -0.1, 0.35, 0.75)
    i = sum(rel > e for e in edges)
    return ks[i]


def _sparkle(s, x, y, c, arm=None):
    s.put(x, y, c)
    for dx, dy in N4:
        s.put(x + dx, y + dy, arm or c)


def _horn(s, curve, w0, w1, ramp_, tip=None, ridges=(0.18, 0.32, 0.46, 0.6)):
    tube = _tube(curve, w0, w1)
    for p, (t, rel) in tube.items():
        k = _bands(rel)
        if tip is not None and t > 0.7:
            k = max(0, k - (1 if t < 0.85 else 2))
        s.put(*p, ramp_[k])
    for p, (t, rel) in tube.items():
        for r0 in ridges:
            if r0 <= t < r0 + 0.02:
                s.put(*p, R.step(ramp_, s.get(*p), -2))
            elif r0 + 0.02 <= t < r0 + 0.04:
                s.put(*p, R.step(ramp_, s.get(*p), 1))
    return set(tube)


def grand_fisher_lure():
    """Refresh (soft style): Grand Fisher's lure. A brown hair tendril curling up from the lower left, shaded
    across its width (lit flank, shaded flank) with crisp segment rings, holding the decoy: a pale glowing
    bulb lit as a sphere in warm close shades, the little girl-shaped silhouette of the bait inside. Opaque
    sparkles round the bulb."""
    s = Sprite(32)
    ten = R.soft_ramp("7a5030", 6, spread=0.45, hue=0.02, at=2)
    glow = R.soft_ramp("f4cc60", 6, spread=0.5, hue=0.02, at=2)
    curve = bezier((5, 30), (4, 10), (18, 13), 200)
    tube = _tube(curve, 2.2, 1.0)
    for p, (t, rel) in tube.items():
        s.put(*p, ten[_bands(rel)])
    for i in range(14, 190, 22):
        x, y = curve[i]
        tx, ty = curve[i + 3][0] - x, curve[i + 3][1] - y
        ln = math.hypot(tx, ty) or 1
        for k in (-2, -1, 0, 1, 2):
            p = (int(round(x - ty / ln * k * 0.7)), int(round(y + tx / ln * k * 0.7)))
            if p in tube:
                s.put(*p, ten[0])
    cx, cy = 22.0, 17.5
    bulb = ellipse_set(cx, cy, 6.0, 6.0)
    _ball(s, bulb, glow, cx, cy, 6.0, 1, 5)
    fig = ["..h..", ".hhh.", "h.k.h", "..k..", ".k.k."]
    for j, row in enumerate(fig):
        for i, ch in enumerate(row):
            if ch != ".":
                s.put(int(cx) - 2 + i, int(cy) - 2 + j, glow[1] if ch == "k" else glow[2])
    R.rim_light(s, bulb, glow)
    R.finish_item(s, ten, glow)
    _sparkle(s, 28, 9, glow[5], glow[3])
    s.put(29, 24, glow[4])
    s.put(14, 22, glow[4])
    return s


def shrieker_leech():
    """Refresh (soft style): a Shrieker leech curled into a C. The fat body is shaded across its width in close
    green-black shades (a wet lit flank, a shaded underside) with crisp segment creases; a glossy streak
    runs along the lit side, sickly spots; the sucker mouth at the head end is a dark ring of little teeth."""
    s = Sprite(32)
    lee = R.soft_ramp("3a5a34", 6, spread=0.55, hue=0.02, at=2)
    spot = R.soft_ramp("8ad640", 3, spread=0.35)
    mouth = R.soft_ramp("5a1e24", 3, spread=0.45)
    curve = bezier((24, 8), (2, 10), (14, 26), 160)
    body = {}
    for y in range(32):
        for x in range(32):
            t, dist, along = nearest_on_curve(curve, x + 0.5, y + 0.5)
            r = 2.4 + 3.0 * math.sin(math.pi * min(1.0, t * 1.08 + 0.04))
            if abs(dist) <= r and not (t >= 1 and along > 1.5) and not (t == 0 and along < -1.5):
                body[(x, y)] = (t, dist / r)
    for p, (t, rel) in body.items():
        s.put(*p, lee[_bands(-rel)])
    for i in range(18, 150, 15):
        x, y = curve[i]
        tx, ty = curve[i + 2][0] - x, curve[i + 2][1] - y
        ln = math.hypot(tx, ty) or 1
        for k in range(-6, 7):
            p = (int(round(x - ty / ln * k * 0.8)), int(round(y + tx / ln * k * 0.8)))
            if p in body:
                s.put(*p, R.step(lee, s.get(*p), -2))
    for (x, y) in ((12, 11), (9, 14), (9, 17), (11, 20), (14, 22)):
        if (x, y) in body:
            s.put(x, y, lee[5])
    for (x, y) in ((15, 10), (8, 19), (17, 21)):
        s.put(x, y, spot[2])
        s.put(x + 1, y, spot[1])
    for (x, y) in ellipse_set(24.5, 8.5, 2.6, 2.6):
        s.put(x, y, mouth[1] if x + y < 33 else mouth[0])
    for (x, y) in ((23, 7), (25, 7), (26, 9), (23, 10), (25, 10), (22, 8)):
        s.put(x, y, C("e8dcc0"))
    s.put(24, 8, VOID)
    s.put(25, 9, VOID)
    R.finish_item(s, lee, mouth)
    return s


def acidwire_gland():
    """Refresh (soft style): an Acidwire acid gland. A swollen sac lit as a sphere in close acid greens, a
    bright wet highlight, crisp dark veins; a torn pink duct on top with a dark opening; three opaque drips
    of acid hanging below, each a thin run ending in a round drop, and a small puddle."""
    s = Sprite(32)
    acid = R.soft_ramp("72c42a", 6, spread=0.5, hue=0.02, at=2)
    duct = R.soft_ramp("b46a70", 4, spread=0.4, at=1)
    cx, cy = 15.5, 16.0
    sac = ellipse_set(cx, cy, 9.0, 8.5)
    _ball(s, sac, acid, cx, cy, 9.0, 0, 4)
    vein = acid[0]
    for pts in ([(9, 12), (12, 15), (11, 19), (13, 22)], [(19, 9), (18, 13), (21, 17)], [(15, 20), (18, 22), (21, 20)]):
        for i in range(len(pts) - 1):
            for (x, y) in line_pts(*pts[i], *pts[i + 1]):
                if (x, y) in sac:
                    s.put(x, y, vein)
    for (x, y) in ((11, 11), (12, 11), (11, 12), (10, 12), (13, 10)):
        s.put(x, y, acid[5])
    tube = {(x, y) for x in range(14, 18) for y in range(4, 9)}
    _ramp_part(s, tube, duct, 0, 3)
    s.hline(14, 17, 4, R.ink(duct[0], keep=0.6))
    for (x, y0, run, drop) in ((17, 24, 3, 29), (11, 23, 1, 26)):
        for y in range(y0, y0 + run):                   # a run off the sac ...
            s.put(x, y, acid[2])
        s.put(x, drop, acid[5])                         # ... and a falling drop below it
        s.put(x, drop + 1, acid[3])
    R.finish_item(s, acid, duct)
    return s


def hooleer_eye():
    """Refresh (soft style): Hooleer's eye. A big eyeball lit as a sphere in close cream shades, a burning iris
    in soft radial bands round a black slit pupil, crisp bloodshot veins, a wet glint; the torn stump of the
    optic nerve trails off the lower right, so the eye never reads as a plain ball."""
    s = Sprite(32)
    scl = R.soft_ramp("e8dcc2", 6, spread=0.36, hue=0.02, sat=0.04, at=3)
    iris = R.soft_ramp("e8741a", 6, spread=0.55, hue=0.02, at=2)
    nerve = R.soft_ramp("b45a5a", 4, spread=0.4, at=1)
    stump = ellipse_set(24.0, 24.5, 3.6, 3.2) | ellipse_set(26.5, 26.5, 2.6, 2.4)
    _ramp_part(s, stump, nerve, 0, 3, curve=0.1)
    for (x, y) in ((27, 27), (28, 26), (26, 28)):
        s.put(x, y, nerve[0])                              # the torn end of the stalk
    for (x, y) in ((25, 25), (26, 25)):
        s.put(x, y, REDV)
    cx, cy, r = 14.5, 14.5, 11.5
    eye = ellipse_set(cx, cy, r, r)
    _ball(s, eye, scl, cx, cy, r, 1, 5)
    for v in ([(4, 11), (7, 12), (9, 11)], [(4, 19), (7, 18), (9, 19)], [(25, 8), (22, 10), (20, 10)],
              [(25, 19), (23, 18), (21, 20)], [(13, 25), (14, 22)], [(11, 4), (12, 7)]):
        for i in range(len(v) - 1):
            for (x, y) in line_pts(*v[i], *v[i + 1]):
                if (x, y) in eye and math.hypot(x + 0.5 - cx, y + 0.5 - cy) < r - 1:
                    s.put(x, y, REDV)
    for (x, y) in ellipse_set(cx + 0.5, cy + 0.5, 6.4, 6.4):
        d = math.hypot(x - cx - 0.5, y - cy - 0.5) / 6.4
        a = math.atan2(y - cy, x - cx)
        k = 5 if d < 0.35 else 4 if d < 0.6 else 3 if d < 0.8 else 2
        if math.sin(a * 9) > 0.6 and 0.35 < d < 0.85:
            k -= 1
        if d > 0.88:
            k = 0
        s.put(x, y, iris[k])
    for y in range(int(cy) - 5, int(cy) + 7):
        hw = 1 if abs(y - cy - 0.5) < 3 else 0
        for x in range(15 - hw, 16 + hw - (1 if hw else 0)):
            s.put(x, y, VOID)
    for (x, y) in ((10, 9), (11, 9), (10, 10)):
        s.put(x, y, C("ffffff"))
    R.rim_light(s, eye, scl)
    R.finish_item(s, scl, iris, nerve)
    return s


def runuganga_heart():
    """Refresh (soft style): Runuganga's heart of packed white sand. Two rounded lobes and a point, a short
    aorta stub, lit from the top-left in close sand shades with soft blotches; cracks in it glow gold from
    a hot core (bright line, amber edges); sand trickles from the point in a few loose grains."""
    s = Sprite(32)
    sand = R.soft_ramp("d8c494", 6, spread=0.32, hue=0.02, at=3)
    gold = R.soft_ramp("f0b838", 4, spread=0.45, at=2)
    shape = ellipse_set(11.0, 12.0, 6.5, 6.5) | ellipse_set(20.0, 12.5, 6.5, 6.5)
    shape |= poly_set([(5, 14), (26, 14), (17, 27), (15, 27)])
    shape |= {(x, y) for x in range(13, 18) for y in range(3, 8)} | {(x, y) for x in range(19, 22) for y in range(4, 8)}
    R.soft_shade(s, shape, sand, 1, 5, curve=0.25, field_=R.field(41, 16), amount=0.35)
    R.rim_light(s, shape, sand)
    R.shade_edge(s, shape, sand)
    for x in range(13, 18):
        s.put(x, 3, sand[1])
    for x in range(19, 22):
        s.put(x, 4, sand[1])
    for x in range(14, 18):
        s.put(x, 8, sand[2])
    for pts in ([(10, 12), (13, 16), (12, 20)], [(19, 11), (17, 16), (19, 21)], [(13, 16), (17, 16)]):
        for i in range(len(pts) - 1):
            for (x, y) in line_pts(*pts[i], *pts[i + 1]):
                s.put(x, y, gold[2])
                if (x + 1, y) in shape and s.get(x + 1, y) not in gold:
                    s.put(x + 1, y, gold[0])
    for (x, y) in ((13, 16), (14, 16), (15, 16), (16, 16), (17, 16)):
        s.put(x, y, gold[3])
    R.finish_item(s, sand, gold)
    for (x, y, k) in ((16, 29, 3), (15, 30, 2), (17, 31, 2), (13, 31, 3), (19, 30, 1)):
        s.put(x, y, sand[k])
    return s


def gillian_mask_plate():
    """Refresh (soft style): a plate of Gillian mask bone. A curved white slab lit as a shallow dome in close
    bone shades, its thickness showing as a shaded edge band along the bottom and right; one round eye
    socket (void) with a lit lower rim; a jagged broken edge at the lower right; a crack with a lit lip;
    two drilled holes where it was bound."""
    s = Sprite(32)
    bone = R.soft_ramp("e4dfd2", 6, spread=0.32, hue=0.02, sat=0.04, at=3)
    face = poly_set([(4, 9), (12, 4), (24, 5), (28, 11), (26, 20), (21, 22), (23, 25), (17, 24), (14, 27), (11, 23), (5, 22), (3, 16)])
    thick = {(x + 1, y + 2) for (x, y) in face} | {(x + 1, y + 1) for (x, y) in face}
    thick -= face
    for p in thick:
        s.put(*p, bone[1] if p[1] % 2 else bone[0])
    lv = {}
    for (x, y) in face:
        dx, dy = (x - 14.0) / 12.0, (y - 13.0) / 11.0
        lv[(x, y)] = -0.5 * dx - 0.6 * dy + 0.4 * max(0.0, 1 - dx * dx - dy * dy) ** 0.5
    vals = sorted(lv.values())
    for p, v in lv.items():
        s.put(*p, bone[2 + sum(v > vals[int(len(vals) * f)] for f in (0.25, 0.6, 0.88))])
    R.rim_light(s, face, bone)
    sock = ellipse_set(11.5, 12.5, 3.6, 3.2)
    for p in sock:
        s.put(*p, VOID)
    for (x, y) in sock:
        for dx, dy in ((1, 0), (0, 1)):
            q = (x + dx, y + dy)
            if q in face and q not in sock:
                s.put(*q, bone[5])
        for dx, dy in ((-1, 0), (0, -1)):
            q = (x + dx, y + dy)
            if q in face and q not in sock:
                s.put(*q, bone[1])
    for (x, y) in line_pts(19, 7, 21, 12) + line_pts(21, 12, 19, 16) + line_pts(21, 12, 25, 13):
        s.put(x, y, bone[0])
        if (x, y + 1) in face:
            s.put(x, y + 1, bone[5])
    for (x, y) in ((7, 18), (17, 19)):
        s.put(x, y, VOID)
        s.put(x + 1, y + 1, bone[5])
    R.finish_item(s, bone)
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
    """Refresh (soft style): a broken Adjuchas horn. A bone horn curving up to the right, shaded across its
    width in close bone shades, crisp growth ridges (a groove and a lit lip), the tip darkening; the broken
    root shows a ring of bone round pink-brown marrow."""
    s = Sprite(32)
    bone = R.soft_ramp("dad3c2", 6, spread=0.36, hue=0.02, sat=0.04, at=3)
    marrow = R.soft_ramp("b07a68", 3, spread=0.4)
    _horn(s, bezier((6, 27), (4, 8), (26, 4), 200), 3.8, 0.4, bone, tip=True)
    for (x, y) in ellipse_set(6.0, 27.0, 3.0, 1.6):
        s.put(x, y, bone[4] if y < 27 else bone[2])
    for (x, y) in ellipse_set(6.0, 27.0, 1.6, 0.9):
        s.put(x, y, marrow[1] if x < 6 else marrow[0])
    R.finish_item(s, bone, marrow)
    return s


def adjuchas_pelt():
    """Refresh (soft style): a stretched Adjuchas pelt. A dark slate hide with four leg flaps and a neck flap,
    soft diagonal fur strands in close shades (lit toward the top-left), ragged locks along every edge, a
    darker spine line and a pale bone plate at the neck."""
    s = Sprite(32)
    fur = R.soft_ramp("4c5266", 6, spread=0.45, hue=0.02, at=2)
    bone = R.soft_ramp("dcd6c8", 4, spread=0.3, at=2)
    shape = set(ellipse_set(15.5, 16.5, 9.5, 10.5))
    for (x0, y0, x1, y1) in ((7, 9, 2, 4), (24, 9, 29, 4), (7, 24, 2, 29), (24, 24, 29, 29)):
        for (x, y) in line_pts(x0, y0, x1, y1):
            shape |= ellipse_set(x, y, 1.8, 1.8)
    shape |= ellipse_set(15.5, 4.5, 3.0, 2.5)
    f = R.field(7, 32, ((1.0, 16), (0.6, 8), (0.3, 4)))
    for (x, y) in shape:
        v = 0.55 * f[(x, y)] + 0.45 * (0.5 + 0.5 * math.sin((x * 0.8 + y * 0.45) * 1.1 + f[(x, y)] * 5.0))
        light = (-(x - 15.5) - (y - 16.5)) / 28.0
        s.put(x, y, fur[max(0, min(5, 1 + int((v + light) * 3.6)))])
    for (x, y) in list(shape):
        if any((x + dx, y + dy) not in shape for dx, dy in N4):
            if (x * 3 + y * 5) % 4 == 0:
                s.put(x, y, None)
            else:
                s.put(x, y, fur[1] if (x + y) % 3 else fur[2])
    for y in range(9, 26):
        s.put(15, y, fur[0])
        s.put(16, y, fur[3] if y % 3 else fur[2])
    plate = ellipse_set(15.5, 6.0, 3.6, 1.8)
    _ramp_part(s, plate, bone, 0, 3)
    R.finish_item(s, fur, bone)
    return s


def vasto_crown_shard():
    """Refresh (soft style): a broken piece of Baraggan's crown. Gold lit from the top-left in close warm
    shades with a bright glint: a band with two engraved lines (a dark groove, a lit lip), one tall point and
    a short one; the right end snapped off in a clean jagged break; a faceted red gem at the foot of the
    point."""
    s = Sprite(32)
    gold = R.soft_ramp("d8a428", 6, spread=0.5, hue=0.02, at=2)
    gem = R.soft_ramp("c8203a", 4, spread=0.45, at=1)
    band = poly_set([(4, 19), (24, 15), (26, 24), (6, 28)])
    point = poly_set([(10, 18), (16, 3), (20, 16)])
    small = poly_set([(20, 16), (24, 9), (25, 15)])
    shape = band | point | small
    for (x, y) in list(shape):                               # clean jagged break on the right
        if x >= 22 + (3 if y % 4 < 2 else 1) and y > 15:
            shape.discard((x, y))
    _ramp_part(s, point, gold, 2, 5)
    _ramp_part(s, small, gold, 1, 4)
    _ramp_part(s, band & shape, gold, 1, 4)
    for (x0, y0, x1, y1) in ((5, 22, 25, 18), (6, 26, 25, 22)):
        for (x, y) in line_pts(x0, y0, x1, y1):
            if (x, y) in shape:
                s.put(x, y, gold[0])
                if (x, y + 1) in shape:
                    s.put(x, y + 1, gold[5])
    for x in range(22, 27):
        for y in range(15, 28):
            if (x, y) in shape and (x + 1, y) not in shape:
                s.put(x, y, gold[1])
    g = ellipse_set(15.5, 15.0, 2.3, 2.3)
    for (x, y) in g:
        s.put(x, y, gem[3] if x + y < 30 else gem[2] if x + y < 32 else gem[0])
    s.put(15, 14, C("ffd0d4"))
    s.put(16, 4, gold[5])
    R.finish_item(s, gold, gem)
    return s


def vasto_shark_tooth():
    """Refresh (soft style): a Vasto shark tooth. A broad triangular tooth in close bone shades, lit on its
    left face and turning on the right, crisp serrations stepping down both edges, a lit enamel ridge down
    its middle; a darker, warmer root with two short prongs."""
    s = Sprite(32)
    bone = R.soft_ramp("e6e2d6", 6, spread=0.34, hue=0.02, sat=0.04, at=3)
    root = R.soft_ramp("a08a6a", 4, spread=0.36, at=2)
    crown = poly_set([(6, 23), (26, 23), (17, 2), (15, 2)])
    for y in range(5, 23, 3):                              # serrations: a notch cut into each edge every 3 rows
        row = sorted(x for (x, yy) in crown if yy == y)
        crown.discard((row[0], y))
        crown.discard((row[-1], y))
    for (x, y) in crown:
        mid = 16
        k = 4 if x < mid - 4 else 3 if x < mid else 2 if x < mid + 4 else 1
        s.put(x, y, bone[k])
    for (x, y) in crown:
        if (x, y - 1) not in crown and y > 3:
            s.put(x, y, bone[5] if x < 16 else bone[3])     # each tooth of the serration lit on top
    for y in range(3, 23):
        s.put(15, y, bone[5])
    rootp = poly_set([(7, 24), (25, 24), (24, 26), (20, 26), (19, 30), (17, 30), (16, 27), (15, 30), (13, 30), (12, 26), (8, 26)])
    _ramp_part(s, rootp, root, 0, 3)
    for x in range(7, 26):
        if (x, 24) in rootp:
            s.put(x, 24, root[3] if x < 16 else root[2])
    R.finish_item(s, bone, root)
    return s


def vasto_wing_bone():
    """Refresh (soft style): a black Vasto wing bone. A long arm bone with a knuckled joint, two thin finger
    bones fanning from it with pale claw tips, all in close blue-black shades with a cool lit edge; torn
    violet membrane stretched between the fingers, shaded in soft steps, its loose edge cut in clean notches."""
    s = Sprite(32)
    blk = R.soft_ramp("3a3446", 6, spread=0.6, hue=0.03, at=2)
    mem = R.soft_ramp("5a4874", 4, spread=0.38, at=2)
    claw = R.soft_ramp("d8d0dc", 3, spread=0.25)
    web = poly_set([(15, 16), (25, 4), (26, 10), (24, 11), (27, 13), (28, 16)])
    R.soft_shade(s, web, mem, 0, 3)
    for (x, y) in web:
        if (x - y) % 5 == 0:
            s.put(x, y, R.step(mem, s.get(x, y), -1))
    bones = set()
    for (a, b, w) in (((4, 28), (16, 16), 1.6), ((16, 16), (25, 4), 1.1), ((16, 16), (28, 16), 1.1), ((16, 16), (22, 9), 0.7)):
        for (x, y) in line_pts(*a, *b):
            bones |= ellipse_set(x, y, w, w)
    bones |= ellipse_set(16.0, 16.0, 2.4, 2.4) | ellipse_set(4.0, 28.0, 2.6, 2.4)
    _ramp_part(s, bones, blk, 1, 4, curve=0.1)
    for (x, y) in ((15, 15), (3, 27), (9, 22)):
        s.put(x, y, blk[5])
    for (x, y, k) in ((25, 4, 2), (26, 3, 1), (28, 16, 2), (29, 16, 1)):
        s.put(x, y, claw[k])
    R.finish_item(s, blk, mem, claw)
    return s


def vasto_horn():
    """Refresh (soft style): a black Vasto Lorde horn, a thick J that sweeps right along the bottom and rises
    to a point, shaded across in close blue-black shades with a cool sheen on the lit flank and crisp
    ridges; a pale bone collar ring at the base."""
    s = Sprite(32)
    blk = R.soft_ramp("3a3446", 6, spread=0.6, hue=0.03, at=2)
    collar = R.soft_ramp("c8c0cc", 4, spread=0.3, at=2)
    _horn(s, bezier((5, 27), (24, 27), (26, 3), 200), 4.2, 0.4, blk, ridges=(0.2, 0.36, 0.52, 0.68))
    for (x, y) in ellipse_set(5.0, 27.5, 2.0, 3.6):
        s.put(x, y, collar[3] if x < 5 or y < 25 else collar[1])
    R.finish_item(s, blk, collar)
    return s


def vasto_pale_mask():
    """Refresh (soft style): a shard of a pale Vasto mask, the right half of a skull face. A broad cranium lit
    as a dome in close bone shades, the cheekbone jutting out at eye level with a notch and a hollow under
    it, a narrower jaw; a slanted eye socket (void) under a brow ridge with a yellow iris; the grin: lip
    lines, upper and lower teeth and the black bite between them. One red stripe runs down through the eye
    (the teeth stay bone). The left side is a jagged break with a shaded fracture face."""
    s = Sprite(32)
    bone = R.soft_ramp("e8e4da", 6, spread=0.3, hue=0.02, sat=0.04, at=3)
    red = R.soft_ramp("c42222", 4, spread=0.38, at=1)
    right = {3: 20, 4: 23, 5: 24, 6: 25, 7: 26, 8: 26, 9: 26, 10: 26, 11: 26, 12: 27, 13: 27, 14: 27, 15: 26,
             16: 25, 17: 24, 18: 24, 19: 24, 20: 24, 21: 24, 22: 24, 23: 24, 24: 23, 25: 23, 26: 22, 27: 20, 28: 18}
    zig = (0, 2, 1, 3, 1, 2, 0, 1)
    shape = set()
    for y, xr in right.items():
        xl = 9 + zig[y % 8] - (2 if 10 <= y <= 15 else 0) + (2 if y >= 26 else 0)
        if y <= 4:
            xl = max(xl, 14 - (4 - y) * 2)
        shape |= {(x, y) for x in range(xl, xr + 1)}
    lv = {}
    for (x, y) in shape:
        dx, dy = (x - 17.0) / 11.0, (y - 14.0) / 14.0
        lv[(x, y)] = -0.5 * dx - 0.6 * dy + 0.4 * max(0.0, 1 - dx * dx - dy * dy) ** 0.5
    vals = sorted(lv.values())
    K = {}
    for p, v in lv.items():
        k = 1 + sum(v > vals[int(len(vals) * f)] for f in (0.15, 0.4, 0.7, 0.9))
        x, y = p
        if 16 <= y <= 20 and x >= 21:
            k = max(0, k - 1 - (1 if x >= 23 else 0))      # cheek hollow under the cheekbone
        if y in (12, 13, 14) and x >= 25:
            k = min(5, k + 1)                               # the cheekbone catches the light
        K[p] = k
        s.put(*p, bone[k])
    R.rim_light(s, shape, bone)
    for (x, y) in shape:                                     # fracture face on the broken left edge
        if (x - 1, y) not in shape:
            s.put(x, y, bone[2])
    for y in range(3, 30):                                   # red stripe, lit on its left edge
        for (x, k) in ((17, 3), (18, 1)):
            if (x, y) in shape:
                s.put(x, y, red[k])
    for x in range(12, 23):                                  # brow ridge
        s.put(x, 10 + (1 if x >= 19 else 0), bone[1])
    eye = {(x, 11) for x in range(13, 18)} | {(x, 12) for x in range(12, 21)} | {(x, 13) for x in range(14, 22)} | {(20, 14), (21, 14)}
    for p in eye:
        s.put(*p, VOID)
    for (x, y) in eye:
        if (x, y + 1) not in eye and s.get(x, y + 1) in bone:
            s.put(x, y + 1, bone[5])
    s.put(16, 12, C("f6d23a"))
    s.put(17, 12, C("f6d23a"))
    s.put(17, 13, C("c08e12"))
    gap = R.ink(bone[0], keep=0.55)
    for x in range(10, 24):                                  # the grin
        for y in (20, 26):
            if (x, y) in shape:
                s.put(x, y, gap)
        if (x, 23) in shape:
            s.put(x, 23, gap)
        tooth = (x - 10) % 3 != 2
        for (y, k) in ((21, 5), (22, 4), (24, 4), (25, 3)):
            if (x, y) in shape:
                s.put(x, y, bone[k] if tooth else gap)
    s.put(24, 19, gap)
    s.put(23, 19, gap)
    horn = set()
    for i, (x, y) in enumerate(line_pts(21, 6, 28, 0)):
        horn |= ellipse_set(x, y, max(0.5, 2.0 - i * 0.25), max(0.5, 2.0 - i * 0.25))
    horn = {p for p in horn if p not in shape and p[1] >= 0}
    R.soft_shade(s, horn, bone, 2, 5)
    R.shade_edge(s, horn, bone)
    R.finish_item(s, bone, red)
    return s


def crown_of_hueco_mundo():
    """Refresh (soft style): the Crown of Hueco Mundo, a curved bone band seen from the front with five relic
    points: a gold crown point with a red gem, a serrated shark tooth, the tall black horn in the centre, a
    black wing bone with a pale claw, a pale red-striped shard. The band is lit along its top rim and shaded
    under, with dark gem sockets below each point."""
    s = Sprite(32)
    bone = R.soft_ramp("ddd6c6", 6, spread=0.34, hue=0.02, sat=0.04, at=3)
    gold = R.soft_ramp("d8a428", 5, spread=0.5, at=2)
    blk = R.soft_ramp("3a3446", 5, spread=0.6, hue=0.03, at=2)
    redc = C("c42222")
    p1 = poly_set([(4, 19), (6, 9), (9, 18)])
    _ramp_part(s, p1, gold, 1, 4)
    s.put(6, 14, redc)
    p2 = poly_set([(9, 19), (12, 6), (15, 19)])
    _ramp_part(s, p2, bone, 2, 5)
    for y in range(8, 19, 2):
        s.put(min(x for (x, yy) in p2 if yy == y) - 1, y, bone[3])
    p3 = set()
    for (x, y) in line_pts(16, 19, 17, 2):
        p3 |= ellipse_set(x - (19 - y) * 0.05, y, max(0.5, 1.8 - (19 - y) * 0.09), 0.6)
    _ramp_part(s, p3, blk, 1, 4, curve=0.1)
    p4 = set()
    for (x, y) in line_pts(21, 19, 24, 7):
        p4 |= ellipse_set(x, y, 0.9, 0.9)
    p4 |= ellipse_set(22.5, 13.0, 1.6, 1.6)
    _ramp_part(s, p4, blk, 0, 3, curve=0.1)
    s.put(24, 6, C("e0d8e4"))
    p5 = poly_set([(25, 19), (27, 9), (29, 18)])
    _ramp_part(s, p5, bone, 2, 5)
    for (x, y) in p5:
        if x == 27 and y > 10:
            s.put(x, y, redc)
    band = set()
    for x in range(3, 29):
        dy = int(round(((x - 15.5) / 13.0) ** 2 * 3))
        for y in range(20 - dy, 27 - dy):
            band.add((x, y))
    R.soft_shade(s, band, bone, 1, 4, light=(1.0, 0.4))
    for x in range(3, 29):
        dy = int(round(((x - 15.5) / 13.0) ** 2 * 3))
        s.put(x, 20 - dy, bone[5])
        s.put(x, 21 - dy, bone[4])
        s.put(x, 26 - dy, bone[1])
    for x in (6, 12, 16, 22, 27):
        dy = int(round(((x - 15.5) / 13.0) ** 2 * 3))
        s.put(x, 23 - dy, C("2a1418"))
        s.put(x, 24 - dy, bone[5])
    R.finish_item(s, bone, gold, blk)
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
# The 20 <kind>_mask textures are no longer drawn here: since 2026-12-05 the trophies are 3D models and
# tools/models/mask_blocks.py writes their texture sheets from the mobs' own paint. mask() and MASKS stay as the
# flat face designs (not saved).
BLOCKS = {}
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
