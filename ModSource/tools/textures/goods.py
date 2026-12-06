"""Goods textures (Design/Expansion.md sections 8, 11 and 15): 32x32 item sprites, 16x16 block textures (every crop
growth stage drawn on its own) and the Menos Cloak's worn layer. Hand-drawn in code in the house style (top-left light, 1px dark outline, no anti-aliasing).

    python ModSource/tools/textures/goods.py        # writes the textures, tools/preview/goods.png and crops.png
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pixlib import *  # noqa: E402,F401,F403

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import garments  # noqa: E402  (the worn Menos cloak layer)
import refresh as R  # noqa: E402  (texture refresh helpers, see STYLE.md)
from PIL import Image, ImageDraw  # noqa: E402


# ---------------------------------------------------------------------------- refresh helpers (STYLE.md)
def sr(base, n=6, spread=0.32, at=None, hue=0.03, sat=0.08):
    """A soft ramp (STYLE.md section 3), dark-first: index 0 is the darkest shade."""
    return R.soft_ramp(base, n, spread=spread, hue=hue, sat=sat, at=at)


def soft_dome(s, shape, rp, cx, cy, rx, ry, lo=0, hi=None, edge=True):
    """A rounded part lit from the top-left in soft steps: a smooth light value quantised onto rp[lo..hi]
    (dark-first), so neighbouring pixels differ by one shade (no pillow shading: the light sits top-left,
    the far side turns dark). edge=True darkens the bottom-right rim one more step. Returns the shape."""
    shape = set(shape)
    hi = len(rp) - 1 if hi is None else hi
    n = hi - lo + 1
    for (x, y) in shape:
        dx, dy = (x - cx) / rx, (y - cy) / ry
        d = -0.58 * dx - 0.52 * dy + 0.42 * max(0.0, 1 - dx * dx - dy * dy) ** 0.5
        f = max(0.0, min(0.999, (d + 0.7) / 1.5))
        s.put(x, y, rp[lo + int(f * n)])
    if edge:
        for (x, y) in shape:
            if ((x + 1, y) not in shape or (x, y + 1) not in shape) and (x - 1, y) in shape and (x, y - 1) in shape:
                s.put(x, y, R.step(rp, s.get(x, y), -1))
    return shape


def vessel(s, rows, rp, base=3, light=0.28, low=2):
    """A turned vessel from rows {y: (x0, x1)}: hard cylinder bands across each row (lit band left of
    centre, darker steps to the right), the lowest `low` rows one step darker. Returns the pixels."""
    pts = set()
    ys = sorted(rows)
    for y in ys:
        x0, x1 = rows[y]
        offs = R.cylinder_bands(x1 - x0 + 1, light=light)
        for i, x in enumerate(range(x0, x1 + 1)):
            o = offs[i] - (1 if y > ys[-1] - low else 0)
            s.put(x, y, rp[max(0, min(len(rp) - 1, base + o))])
            pts.add((x, y))
    return pts


def rows_hw(y0, y1, hw, cx=15.5):
    """{y: (x0, x1)} centred on cx with half-width hw(y)."""
    return {y: (int(round(cx - hw(y))), int(round(cx + hw(y)))) for y in range(y0, y1 + 1)}


STEAM = (C("c4ccd8"), C("eef2f6"))


def steam(s, x, y, n=2, h=6, curl=1.2, gap=5, cols=STEAM):
    """n opaque steam wisps rising from (x, y): a lit strand with a shaded strand beside it, curling as
    they rise. Call after finish_item so the wisps carry no outline (no translucency)."""
    for k in range(n):
        ox = x + k * gap
        for i in range(h):
            px = ox + int(round(math.sin(i * 1.0 + k * 2) * curl))
            if s.get(px, y - i) is None:
                s.put(px, y - i, cols[1])
            if i % 2 and s.get(px + 1, y - i) is None:
                s.put(px + 1, y - i, cols[0])


def sparkle(s, x, y, core=C("ffffff"), arm=C("cfe0ff"), big=False):
    """A small opaque four-point sparkle (call after finish_item)."""
    s.put(x, y, core)
    for (dx, dy) in N4:
        s.put(x + dx, y + dy, arm)
        if big:
            s.put(x + 2 * dx, y + 2 * dy, arm)


def leaf32(s, bx, by, ang, ln, w, rp, rib=True, power=0.8):
    """A pointed leaf (item scale) on a dark-first soft ramp (5+ shades): the half facing the top-left
    rp[3], the far half rp[2], a lit rim on the lit side, the shadow edge rp[1], a pale midrib."""
    pts = leaf_set(bx, by, ang, ln, w, power)
    a = math.radians(ang)
    lit_sign = -1 if (-math.sin(a) + math.cos(a)) > 0 else 1
    shape = set(pts)
    for (x, y), (t, sv) in pts.items():
        k = 3 if sv * lit_sign >= 0 else 2
        if rib and abs(sv) < 0.5 and 0.08 < t < 0.85:
            k = 4 if k == 2 else 2
        s.put(x, y, rp[k])
    for (x, y) in shape:
        if (x + 1, y) not in shape and (x, y + 1) not in shape:
            s.put(x, y, rp[1])
        elif ((x - 1, y) not in shape or (x, y - 1) not in shape) and s.get(x, y) == rp[3]:
            s.put(x, y, rp[4])
    return shape


def stem2(s, pts, rp, lit=3, dark=1, off=(1, 1)):
    """A 2 px stem along pts: the shaded pixel at pts + off, the lit pixel on the line (lit wins). Use
    off=(1, 0) for a 45 degree diagonal so the stem stays solid."""
    pts = [(int(round(x)), int(round(y))) for (x, y) in pts]
    for (x, y) in pts:
        s.put(x + off[0], y + off[1], rp[dark])
    for (x, y) in pts:
        s.put(x, y, rp[lit])
    return set(pts) | {(x + off[0], y + off[1]) for (x, y) in pts}


CLAY_R = sr("a46a40", 6, spread=0.40)          # earthenware


ROPE_R = sr("c8a868", 4, spread=0.36)


WATER_R = sr("3a78b0", 4, spread=0.40)


def rope_path(s, pts, rp):
    """A 2 px twisted rope along pts: the twist shows as alternating lit and shaded pairs."""
    pts = [(int(round(x)), int(round(y))) for (x, y) in pts]
    seen = []
    for p in pts:
        if p not in seen:
            seen.append(p)
    for i, (x, y) in enumerate(seen):
        k = 3 if (i // 2) % 2 == 0 else 1
        s.put(x + 1, y + 1, rp[0] if k == 1 else rp[1])
        s.put(x, y, rp[k])
    return seen


GOURD_R = sr("d8963e", 6, spread=0.40)


CORK_R = sr("7a5430", 4, spread=0.36)


CORD_R = sr("c8302a", 4, spread=0.40)


GLASS_R = sr("b8dcec", 5, spread=0.28, at=3)


SWEET_RS = [sr("e84a5a", 4, spread=0.40), sr("f2c632", 4, spread=0.40), sr("4cc04a", 4, spread=0.40),
            sr("6a84f0", 4, spread=0.40), sr("f48a30", 4, spread=0.40)]


HAT_G = sr("3a8a46", 4, spread=0.36)


HAT_W = sr("eceee6", 4, spread=0.22, at=2)


KNOB_R = sr("3a3a42", 4, spread=0.45)


ROT_R = sr("707a42", 6, spread=0.40)            # rotten flesh


SORE_R = sr("8a3030", 4, spread=0.40)


BONE_R = sr("e2dccc", 6, spread=0.30, at=3)


MASKRED_R = sr("c02a24", 4, spread=0.35)


WHET_R = sr("8a9294", 6, spread=0.36)


FANG_R = sr("e6dcc0", 6, spread=0.30, at=3)


CORDB_R = sr("7a2e20", 4, spread=0.40)


LSTONE_R = sr("b0b4ba", 6, spread=0.34)


PANE_R = sr("a8d8ec", 5, spread=0.30, at=3)


REI_R = sr("3aa0e8", 6, spread=0.50)           # reishi crystal blue, 0 deep .. 5 white


PHONE_R = sr("34343e", 6, spread=0.55, at=2)


SCREEN_R = sr("2e7262", 4, spread=0.40)


BROC_R = sr("6a4ca8", 6, spread=0.38)          # purple brocade


GOLDK_R = sr("dcb040", 5, spread=0.40)


GLOVE_R = sr("d23a30", 6, spread=0.42)


CLOAK_R = sr("2c2c38", 6, spread=0.55, at=2)


CHOCHIN_R = sr("d84230", 6, spread=0.40)


CAPL_R = sr("2a2a30", 4, spread=0.55)


KON_R = sr("e0a256", 6, spread=0.34)            # orange-tan plush, as mod_soul_kon


MANE_R = sr("6c4220", 5, spread=0.42)


TEA_R = sr("5c9a34", 6, spread=0.40)            # fresh tea leaf


BUD_R = sr("c2dc96", 4, spread=0.28)            # silvery bud


SENCHA_R = sr("3c5a24", 5, spread=0.45)         # rolled sencha needles


RAKU_R = sr("8a7a68", 6, spread=0.40)            # buff clay


SLATE_R = sr("4c5a68", 5, spread=0.45)          # slate glaze


MATCHA_R = sr("8cc050", 5, spread=0.36)


CHASEN_R = sr("d8c290", 4, spread=0.34)


INDIGO_R = sr("3c4a8e", 6, spread=0.45)


MOON_R = sr("c4daf4", 5, spread=0.30, at=3)    # pale silver moon tea


PETAL_R = sr("eef2f8", 4, spread=0.18, at=2)


RADISH_R = sr("e8ece2", 6, spread=0.22, at=3)


RLEAF_R = sr("5a9a32", 5, spread=0.40)


SHOULDER_R = sr("c4dc96", 4, spread=0.24)


DRYD_R = sr("cdb07a", 6, spread=0.36)


AZUKI_R = sr("8a2a34", 5, spread=0.42)


MASU_R = sr("d0aa70", 6, spread=0.34)


SOY_R = sr("e2c682", 5, spread=0.36)


POD_R = sr("a8844c", 5, spread=0.40)


BAMBOO_R = sr("d6bc7c", 5, spread=0.34)


HERB_R = sr("7aa862", 5, spread=0.36)


HBLUE_R = sr("8aa4e4", 4, spread=0.40)


CLOTH_R = sr("ece8dc", 6, spread=0.22, at=3)


SALVEPOT_R = sr("d8dee8", 6, spread=0.30, at=3)


SALVE_R = sr("6ab45c", 5, spread=0.40)


FLASK_R = sr("c4d0e8", 5, spread=0.30, at=3)


VIOLET_R = sr("9a6cd4", 5, spread=0.40)


CORKL_R = sr("b48a50", 4, spread=0.36)


KIT_R = sr("eeebe2", 6, spread=0.22, at=3)


KGREEN_R = sr("2e6a3e", 4, spread=0.40)


BRASS_R = sr("d0a440", 4, spread=0.40)


FLOWER_R = sr("6a8ae0", 4, spread=0.40)


CANVAS_R = sr("e6dcc0", 6, spread=0.26, at=3)


LEATHER_R = sr("8a5a30", 5, spread=0.42)


MOONPOT_R = sr("3e4c8e", 6, spread=0.45)


MOONSALVE_R = sr("c2d8f2", 5, spread=0.30, at=3)


JUGGLAZE_R = sr("3e6e7a", 6, spread=0.45)      # one teal glaze over the clay


MENOS_MASK = sr("e8e4d8", 5, spread=0.26, at=3)


TRAY_R = sr("c8a86a", 6, spread=0.36)


# --------------------------------------------------------------------------- 16x16 plants (refreshed)
# Cutout crop textures: no outline (vanilla crops have none); every part shaded from a dark-first soft ramp,
# lit from the top left, hard pixel edges.
CROP_G = sr("5e9a34", 5, spread=0.40)           # a fresh crop green, 0 deep .. 4 lit


def leaf16(s, bx, by, ang, ln, w, rp=CROP_G, power=0.7):
    """A small crop leaf: the half facing the top left rp[3], the far half rp[2], the shadow rim rp[1],
    a lit fleck a third of the way out."""
    pts = leaf_set(bx, by, ang, ln, w, power=power)
    a = math.radians(ang)
    lit_sign = -1 if (-math.sin(a) + math.cos(a)) > 0 else 1
    shape = set(pts)
    for (x, y), (t, sv) in pts.items():
        s.put(x, y, rp[3] if sv * lit_sign >= 0 else rp[2])
    for (x, y) in shape:
        if (x + 1, y) not in shape and (x, y + 1) not in shape:
            s.put(x, y, rp[1])
    s.put(round(bx + math.cos(a) * ln * 0.4), round(by + math.sin(a) * ln * 0.4), rp[4])
    return shape


def stalk16(s, x, y0, y1, rp=CROP_G, lean=0):
    """A 1 px stalk from y0 (bottom) up to y1: rp[2] with lit runs of two pixels."""
    for y in range(y1, y0 + 1):
        k = y0 - y
        xx = x + (int(round(lean * k / max(1, y0 - y1))) if lean else 0)
        s.put(xx, y, rp[3] if k % 4 in (1, 2) else rp[2])


def blade16(s, x, h, lean, rp, tip=None):
    """A grass blade from (x, 15) up h px, bending by `lean` px at the top; darker at the foot."""
    pts = []
    for k in range(h):
        f = k / max(1, h - 1)
        pts.append((x + int(round(lean * f * f)), 15 - k))
    for i, (px, py) in enumerate(pts):
        s.put(px, py, rp[2] if i < h // 3 else rp[3])
    if tip is not None:
        s.put(*pts[-1], tip)
    return pts


def clump16(s, cx, cy, r, rp, lo, hi):
    """One round leaf clump for a bush: soft-domed, with a shaded under edge."""
    shape = ellipse_set(cx, cy, r, r * 0.9)
    soft_dome(s, shape, rp, cx, cy, r, r * 0.9, lo=lo, hi=hi)
    return shape


RICE_G = sr("6aa63a", 5, spread=0.40)


RICE_Y = sr("b8b048", 5, spread=0.36)           # ripening stalks


TEAB_R = sr("4e8a30", 6, spread=0.42)


FLUSH_R = sr("b8e070", 4, spread=0.26)


TRUNK_R = sr("6a5034", 4, spread=0.36)


PLEAF_R = sr("3e7a22", 6, spread=0.42)


BLOSSOM_R = sr("f2e8c0", 4, spread=0.24, at=2)


UNRIPE_R = sr("98b840", 4, spread=0.38)


DLEAF_R = sr("4e9030", 5, spread=0.40)


AZUKI_POD = sr("3a2420", 4, spread=0.40)


AZUKI_GPOD = sr("c8e07c", 4, spread=0.36)


SOY_GPOD = sr("d4e8a0", 4, spread=0.30)


SOY_RPOD = sr("9a7444", 4, spread=0.38)


AZUKI_FL = sr("f0d838", 3, spread=0.30)


SOY_FL = sr("b07ad8", 3, spread=0.30)


RIPE_LEAF = sr("b0a040", 5, spread=0.38)


HHERB_R = sr("7aa864", 5, spread=0.36)


SAP_R = sr("4e8a2a", 6, spread=0.42)


def trifoliate(s, x, y, sc, g, three=True):
    """A bean leaf group at (x, y): a broad centre leaflet pointing up and two side leaflets."""
    leaf16(s, x, y, -90, 3.6 * sc, 1.9 * sc, g, power=0.6)
    if three:
        leaf16(s, x, y, -160, 3.2 * sc, 1.6 * sc, g, power=0.6)
        leaf16(s, x, y, -20, 3.2 * sc, 1.6 * sc, g, power=0.6)


IGUSA_R = sr("b4bc7a", 5, spread=0.30)


HERI_R = sr("2c3e2e", 4, spread=0.50)


POLE_R = sr("4a3020", 5, spread=0.42)


BANNER_R = sr("eceae4", 5, spread=0.16, at=3)


BANNER_INK = (C("18171e"), C("2e2c36"))


HEM_R = sr("26262e", 3, spread=0.45)


POTCLAY_R = sr("b8794a", 6, spread=0.40)       # warm unglazed clay


LIDGLAZE_R = sr("e2dccc", 5, spread=0.26, at=3)  # cream glazed lid


LILY_R = sr("f4f0e4", 4, spread=0.20, at=2)


LILYG_R = sr("2e6a3e", 4, spread=0.40)


def lily_mark(s, cx, cy):
    """Squad Four's lily mark: a white lily (three petals over two leaves) on a green roundel."""
    disc = ellipse_set(cx, cy, 4.6, 4.6)
    R.soft_shade(s, disc, LILYG_R, 1, 3)
    for (dx, dy) in ((0, -3), (0, -2), (0, -1), (-1, -1), (1, -1), (-2, -2), (2, -2), (-2, -1), (2, -1), (0, 0),
                     (-1, 0), (1, 0)):
        s.put(cx + dx, cy + dy, LILY_R[3] if dx <= 0 else LILY_R[1])
    for (dx, dy) in ((0, 1), (0, 2), (-1, 2), (-2, 1), (1, 2), (2, 1)):
        s.put(cx + dx, cy + dy, LILY_R[2] if dy == 1 and dx == 0 else LILYG_R[3])
    s.put(cx, cy - 1, C("e8c040"))


# =========================================================================== food (refreshed)
GOLD_R = sr("d8ae50", 6, spread=0.42)          # ripe rice grain


STRAW_R = sr("a4a84a", 5, spread=0.36)         # green-gold rice stem


BLADE_R = sr("6e9a3a", 5, spread=0.38)         # rice leaf


RICE_R = sr("e6e2d6", 5, spread=0.26, at=3)    # cooked rice, 0 deep .. 4 white


PORC_R = sr("dde3ec", 6, spread=0.30, at=3)    # porcelain


COBALT_R = sr("3a62b0", 5, spread=0.40)        # blue brushwork


TAI_R = sr("cc8a3c", 6, spread=0.40)            # baked batter


SKEWER_R = sr("c8a064", 5, spread=0.36)


DANGO_PINK = sr("f0a8bc", 5, spread=0.30)


DANGO_WHITE = sr("ece8de", 5, spread=0.22, at=3)


DANGO_GREEN = sr("98c46a", 5, spread=0.32)


ANKO_R = sr("6a2a34", 6, spread=0.42)          # red-bean paste


BAMBOO_LEAF = sr("5a9a3a", 5, spread=0.38)


PAPER_R = sr("eee6d2", 5, spread=0.22, at=3)


AMA_R = [sr("a85a30", 5, spread=0.38), sr("7a2c2a", 5, spread=0.40), sr("c48a48", 5, spread=0.36)]


MOCHI_R = sr("ece8de", 6, spread=0.22, at=3)


TOAST_R = sr("c49a62", 5, spread=0.40)


DAIFUKU_R = sr("f0d6dc", 6, spread=0.24, at=3)


DISH_R = sr("e4e8ee", 6, spread=0.26, at=3)


SPOON_R = sr("c89a5e", 5, spread=0.38)


TOFU_R = sr("eeeae0", 6, spread=0.22, at=3)


PLATE_R = sr("3c4a64", 5, spread=0.40)


LACQ_R = sr("2e2020", 6, spread=0.55, at=2)    # black lacquer, 0 deep .. 5 sheen


VERM_R = sr("b02a22", 5, spread=0.40)          # vermilion lacquer


MISO_R = sr("c89452", 5, spread=0.30)


TAKUAN_R = sr("eec62a", 6, spread=0.36)


PERSIMMON_R = sr("ec8226", 6, spread=0.40)


CALYX_R = sr("5e8a2c", 5, spread=0.40)


TWIG_R = sr("6a4a2a", 4, spread=0.40)


HOSHI_R = sr("b0642a", 6, spread=0.42)          # dried persimmon flesh


BLOOM = (C("e6d8c4"), C("f8f2e8"))


TWINE_R = sr("d8c89a", 4, spread=0.30)


GOLD_LINE = sr("c8a040", 4, spread=0.40)


def iso_faces(x0, y0, w, d, h):
    """Three pixel sets of a small isometric box: (top, left, right). (x0, y0) = top corner of the top
    diamond, w half width (2 px across per 1 px down), d diamond depth, h side height."""
    top, left, right = set(), set(), set()
    for y in range(y0, y0 + d + h + 1):
        for x in range(x0 - w, x0 + w + 1):
            ty = abs(x - x0) / 2
            if y0 + ty <= y <= y0 + d - ty:
                top.add((x, y))
            elif y0 + d - ty < y <= y0 + d - ty + h:
                (left if x < x0 else right).add((x, y))
    return top, left, right


UME_R = sr("b8202e", 4, spread=0.40)


NORI_R = sr("22342a", 4, spread=0.45)


# =========================================================================== food

def rice():
    """Refresh: a ripe rice stalk. A 2 px stem rises from the bottom left and arches over; the heavy ear
    hangs down the right side as plump golden grains staggered in two rows along it, each lit at the top
    left. A long leaf blade leans out to the left."""
    s = Sprite(32)
    leaf32(s, 9, 26, -122, 14, 2.0, BLADE_R, rib=False, power=0.6)
    stem2(s, bezier((8, 30), (9, 8), (18, 5), 70), STRAW_R)
    rach = bezier((18, 5), (27, 7), (24, 28), 90)
    stem2(s, rach[:84], STRAW_R, 2, 0)
    for i in range(11):
        t = 0.05 + i * 0.088
        gx, gy = rach[min(90, int(t * 90))]
        side = -2.0 if i % 2 else 2.0
        cx, cy = gx + side, gy + 0.5
        soft_dome(s, ellipse_set(cx, cy, 2.0, 2.6), GOLD_R, cx, cy, 2.0, 2.6, lo=1)
    R.finish_item(s, GOLD_R, STRAW_R, BLADE_R)
    return s


def cooked_rice():
    """Refresh: a porcelain chawan with a cobalt wave band, heaped with a white dome of rice (grains as
    lit-over-shaded dashes), two opaque wisps of steam."""
    s = Sprite(32)
    rows = rows_hw(18, 27, lambda y: 12.5 * max(0.0, 1 - ((y - 17.0) / 11.2) ** 2) ** 0.5)
    rows.update(rows_hw(28, 29, lambda y: 4.5))
    vessel(s, rows, PORC_R, base=3)
    for x in range(4, 28):                                   # cobalt band: a wave line between two rules
        for y in (20, 24):
            if s.has(x, y):
                s.put(x, y, COBALT_R[2] if x < 20 else COBALT_R[1])
        wy = 22 + (1 if x % 4 in (1, 2) else 0) - (1 if x % 4 == 3 else 0)
        if s.has(x, wy) and rows[wy][0] < x < rows[wy][1]:
            s.put(x, wy, COBALT_R[3] if x < 14 else COBALT_R[2])
    mound = {(x, y) for (x, y) in ellipse_set(15.5, 18, 11.5, 7.2) if y <= 18}
    soft_dome(s, mound, RICE_R, 13, 15, 11, 7, lo=1)
    for gy in range(12, 18, 2):                              # grains, staggered
        for gx in range(5 + (gy // 2 % 2) * 2, 27, 4):
            if (gx, gy) in mound and (gx + 1, gy) in mound and (gx, gy - 1) in mound:
                b = s.get(gx, gy)
                s.put(gx, gy, R.step(RICE_R, b, 1))
                s.put(gx + 1, gy, R.step(RICE_R, b, -1))
    R.finish_item(s, PORC_R, COBALT_R, RICE_R)
    steam(s, 12, 9, 2, h=6, gap=7)
    return s


def onigiri():
    """Refresh (soft style): a rounded rice triangle with soft base corners, grains drawn as small
    lit-over-shaded dashes in a staggered rhythm (not dither), and a nori band that wraps the base
    with a torn top edge, sheet fibres and one sheen line. Flat tones: rice face, lit top-left edge,
    a shade zone on the lower right split by a crisp diagonal. One outline colour per part."""
    s = Sprite(32)
    rice_c = R.soft_ramp("e4e0d4", 5, spread=0.3, at=2)                     # 0 deep .. 4 white
    nori = R.dark_first(ramp("5a7a58", "34503a", "22342a", "14201a"))        # 0 deep .. 3 sheen
    tri = set()
    for y in range(4, 28):
        t = (y - 4) / 23.0
        hw = min(2.0 + t * 11.5, {24: 12.6, 25: 12.0, 26: 11.0, 27: 9.6}.get(y, 99))   # rounded base corners
        for x in range(int(round(15.5 - hw)), int(round(15.5 + hw)) + 1):
            tri.add((x, y))
    R.soft_shade(s, tri, rice_c, 1, 4, curve=0.6)                         # a soft dome of rice
    for (x, y) in tri:
        if (x + 1, y) not in tri or (x, y + 1) not in tri:
            s.put(x, y, R.step(rice_c, s.get(x, y), -1))
    for gy in range(7, 22, 3):                                              # grains, staggered rows
        for gx in range(6 + (gy // 3 % 2) * 2, 27, 4):
            if (gx, gy) in tri and (gx + 1, gy + 1) in tri and (gx - 1, gy) in tri and (gx, gy - 1) in tri:
                base = s.get(gx, gy)
                s.put(gx, gy, R.step(rice_c, base, 1))
                s.put(gx + 1, gy, R.step(rice_c, base, -1))
    for (x, y) in list(tri):                                                # nori wrapped round the base
        top = 19 if x % 4 in (0, 1) else 18                                 # torn top edge
        if 10 <= x <= 21 and y >= top:
            k = 1
            if x == 10:
                k = 2                                                       # lit left edge
            elif x >= 19:
                k = 0                                                       # turning away
            elif x % 3 == 0:
                k = 0 if x > 14 else 1                                      # sheet fibres
            if y == top:
                k = min(3, k + 1)                                           # top edge catches the light
            if x - 10 == y - 20:
                k = 3                                                       # sheen
            s.put(x, y, nori[k])
    R.finish_item(s, rice_c, nori)
    return s


def taiyaki():
    """Refresh: the fish cake. A plump soft-domed body with a toasted mould rim, rows of raised scale
    crescents, a dorsal fin ridge, a gill arc, a big round eye with a glint, and a fanned tail with ribs."""
    s = Sprite(32)
    body = ellipse_set(13.5, 16, 11, 8)
    tail = poly_set([(21, 16), (30, 7), (28, 16), (30, 25)])
    shape = body | tail
    soft_dome(s, shape, TAI_R, 12, 14, 12, 9, lo=1)
    for (x, y) in shape:                                     # toasted mould edge
        if not all((x + dx, y + dy) in shape for dx, dy in N4):
            s.put(x, y, R.step(TAI_R, s.get(x, y), -1))
    for j, cy in enumerate((11, 15, 19)):                    # raised scales: dark crescent, lit crown
        for cx in range(12 + (j % 2) * 2, 22, 4):
            if (cx, cy + 2) not in body or (cx + 2, cy) not in body:
                continue
            for (dx, dy) in ((-1, 1), (0, 2), (1, 1)):
                s.put(cx + dx, cy + dy, TAI_R[1])
            s.put(cx, cy + 1, R.step(TAI_R, s.get(cx, cy + 1), 1))
    for (x, y) in ((9, 11), (9, 12), (9, 13), (9, 14), (9, 15), (10, 16), (10, 17), (10, 18)):   # gill arc
        s.put(x, y, TAI_R[1])
    for (x, y) in line_pts(23, 15, 29, 9) + line_pts(23, 17, 29, 23) + line_pts(24, 16, 28, 16):
        if (x, y) in tail:
            s.put(x, y, TAI_R[1])                            # tail ribs
    for (x, y) in ((4, 12), (5, 12), (4, 13), (5, 13), (6, 13), (5, 14)):
        s.put(x, y, C("2a1606"))                             # the eye
    s.put(4, 12, C("fff4dc"))
    for (x, y) in ((3, 17), (4, 17), (5, 18)):
        s.put(x, y, TAI_R[0])                                # mouth
    R.finish_item(s, TAI_R)
    return s


def dango():
    """Refresh: hanami dango. A bamboo skewer runs bottom-left to top-right, its tip poking out past the
    top ball; pink, white and green balls, each a soft dome with a glossy lit cap."""
    s = Sprite(32)
    stem2(s, line_pts(4, 29, 28, 5), SKEWER_R, 3, 1, off=(1, 0))
    for (cx, cy), rp in (((21.0, 11.0), DANGO_PINK), ((15.5, 16.5), DANGO_WHITE), ((10.0, 22.0), DANGO_GREEN)):
        soft_dome(s, ellipse_set(cx, cy, 4.8, 4.8), rp, cx, cy, 4.8, 4.8)
        s.put(int(cx - 2), int(cy - 2), rp[-1])
    R.finish_item(s, SKEWER_R, DANGO_PINK, DANGO_WHITE, DANGO_GREEN)
    return s


def ohagi():
    """Refresh: two ohagi on a bamboo leaf. Each ball is soft-domed bean paste with whole-bean skins as
    small lit-over-shaded dashes in a staggered rhythm; the leaf lies under them with a pale midrib."""
    s = Sprite(32)
    leaf32(s, 3, 27, -12, 27, 4.0, BAMBOO_LEAF)
    for (cx, cy, r) in ((20.5, 15.5, 6.6), (11.0, 19.0, 6.8)):
        ball = ellipse_set(cx, cy, r, r * 0.86)
        soft_dome(s, ball, ANKO_R, cx, cy, r, r * 0.86, lo=0)
        for j, y in enumerate(range(int(cy - 4), int(cy + 5), 3)):
            for x in range(int(cx - 5) + (j % 2) * 2, int(cx + 5), 4):
                if (x, y) in ball and (x + 1, y) in ball and (x, y + 1) in ball:
                    b = s.get(x, y)
                    s.put(x, y, R.step(ANKO_R, b, 1))
                    s.put(x + 1, y, R.step(ANKO_R, b, -1))
    R.finish_item(s, ANKO_R, BAMBOO_LEAF)
    return s


def amanatto():
    """Refresh: amanatto in a paper cornet. A cone of paper, lit on the left with a spiral fold and a
    rolled lip, holds a heap of sugared beans in three tones, each with a white sugar glint; two loose
    beans have rolled out beside it."""
    s = Sprite(32)
    cone = poly_set([(8, 13), (24, 13), (16, 30)])
    R.soft_shade(s, cone, PAPER_R, 1, 4, light=(1.0, 0.15))
    for (x, y) in line_pts(10, 16, 21, 22) + line_pts(13, 23, 19, 26):   # spiral folds
        if (x, y) in cone:
            s.put(x, y, PAPER_R[1])
            if (x, y - 1) in cone:
                s.put(x, y - 1, PAPER_R[4])
    beans = [(10, 11), (14, 11), (18, 11), (22, 11), (12, 8), (16, 8), (20, 8), (14, 5), (18, 5), (16, 2)]
    for i, (cx, cy) in enumerate(beans):
        rp = AMA_R[i % 3]
        ov = ellipse_set(cx, cy, 2.4, 2.0)
        soft_dome(s, ov, rp, cx, cy, 2.4, 2.0)
        s.put(cx - 1, cy - 1, C("fbf6ea"))
    lip = {(x, 13) for x in range(8, 25)} | {(x, 14) for x in range(9, 24)}
    for (x, y) in lip:
        s.put(x, y, PAPER_R[4] if y == 13 else PAPER_R[2])
    for i, (cx, cy) in enumerate(((26, 26), (5, 27))):
        rp = AMA_R[(i + 1) % 3]
        soft_dome(s, ellipse_set(cx, cy, 2.4, 2.0), rp, cx, cy, 2.4, 2.0)
        s.put(cx - 1, cy - 1, C("fbf6ea"))
    R.finish_item(s, PAPER_R, *AMA_R)
    return s


# =========================================================================== containers

def water_jug():
    """Refresh: an earthenware water jug. A round belly with a clean teal glaze over its upper two thirds
    (a crisp, level glaze line with the bare clay below), a narrow neck, a thick lit rim round the mouth
    with water inside, and a clay strap handle looping from the neck to the shoulder."""
    s = Sprite(32)
    handle = set()
    for (x, y) in bezier((19, 9), (29, 10), (23, 20), 40):
        handle |= {(int(round(x)), int(round(y))), (int(round(x)) + 1, int(round(y)))}
    R.soft_shade(s, handle, JUGGLAZE_R, 1, 3, light=(1.0, 0.6))
    body = ellipse_set(15, 21, 10.5, 8.8)
    soft_dome(s, body, CLAY_R, 15, 21, 10.5, 8.8)
    neck = vessel(s, rows_hw(9, 13, lambda y: 3.6 + max(0, y - 11) * 1.2, cx=15), CLAY_R, base=3)
    vessel(s, rows_hw(6, 8, lambda y: 5.0, cx=15), CLAY_R, base=3, low=1)
    for (x, y) in body | neck:                               # the glaze, a level crisp line at y 24
        if y <= 23 and y >= 9:
            c = s.get(x, y)
            if c in CLAY_R:
                s.put(x, y, JUGGLAZE_R[CLAY_R.index(c)])
    for x in range(5, 26):
        if (x, 24) in body:
            s.put(x, 24, CLAY_R[1])
    for (x, y) in ellipse_set(15, 6.5, 5.2, 1.7):
        s.put(x, y, JUGGLAZE_R[5] if y <= 6 else JUGGLAZE_R[4])
    for (x, y) in ellipse_set(15, 6.8, 3.4, 0.9):
        s.put(x, y, WATER_R[1] if x > 15 else WATER_R[3])
    for (x, y) in ((10, 15), (9, 16), (9, 17), (10, 14)):
        s.put(x, y, JUGGLAZE_R[5])
    R.finish_item(s, CLAY_R, JUGGLAZE_R, WATER_R)
    return s


def sake_gourd():
    """Refresh: a hyotan sake gourd. Two soft-domed bulbs (small over large) with a glossy streak, a cork
    stopper, a red cord tied round the waist with a knot and a tasselled end hanging down."""
    s = Sprite(32)
    bot = ellipse_set(16, 22, 8.6, 7.6)
    top = ellipse_set(16, 11, 5.4, 5.2)
    waist = {(x, y) for x in range(13, 20) for y in range(14, 17)}
    soft_dome(s, bot | waist, GOURD_R, 15, 20, 9, 8.5)
    soft_dome(s, top, GOURD_R, 15.5, 10.5, 5.6, 5.6)
    for (x, y) in ((11, 17), (10, 18), (10, 19), (10, 20), (13, 8), (12, 9)):
        s.put(x, y, GOURD_R[5])
    stop = {(x, y) for x in range(14, 19) for y in range(3, 7)}
    R.soft_shade(s, stop, CORK_R, 0, 3)
    for x in range(12, 21):
        s.put(x, 15, CORD_R[2] if x < 17 else CORD_R[1])
    s.put(12, 15, CORD_R[3])
    for (x, y) in ((20, 14), (21, 15), (20, 16)):
        s.put(x, y, CORD_R[2])
    for (x, y) in ((21, 17), (22, 18), (22, 19), (23, 20)):
        s.put(x, y, CORD_R[2])
    for (x, y) in ((22, 21), (23, 21), (24, 21), (22, 22), (23, 22), (24, 22), (23, 23)):
        s.put(x, y, CORD_R[3] if y == 21 else CORD_R[1])
    R.finish_item(s, GOURD_R, CORK_R, CORD_R)
    return s


def candy_jar():
    """Refresh: Urahara's candy jar. A squat glass jar with lit and shaded glass walls, round sweets
    stacked inside with glass showing between them, each a soft little sphere with a glint; a lid striped
    green and white like his hat, lit from the left, with a dark knob."""
    s = Sprite(32)
    jar = {(x, y) for x in range(6, 26) for y in range(11, 29)} - {(6, 11), (25, 11), (6, 28), (25, 28)}
    R.soft_shade(s, jar, GLASS_R, 2, 3)
    order = [0, 1, 2, 3, 4, 2, 0, 3, 1, 4, 2, 0, 3, 1]
    k = 0
    for row, cy in enumerate((24, 19, 14)):
        for cx in range(10 + (row % 2) * 3, 24, 6):
            rp = SWEET_RS[order[k % len(order)]]
            k += 1
            ball = ellipse_set(cx, cy, 2.4, 2.4)
            soft_dome(s, ball, rp, cx, cy, 2.4, 2.4)
            s.put(cx - 1, cy - 1, C("ffffff"))
    for y in range(12, 28):
        s.put(6, y, GLASS_R[3])
        s.put(7, y, GLASS_R[4])
        s.put(25, y, GLASS_R[1])
        s.put(24, y, GLASS_R[2])
    for x in range(7, 25):
        s.put(x, 28, GLASS_R[1])
    lid = {(x, y) for x in range(5, 27) for y in range(6, 11)}
    for (x, y) in lid:
        rp = HAT_G if (x // 3) % 2 == 0 else HAT_W
        kk = 3 if y == 6 else 2 if y < 9 else 1 if y == 9 else 0
        if x >= 22:
            kk = max(0, kk - 1)
        s.put(x, y, rp[kk])
    knob = {(x, y) for x in range(13, 19) for y in range(3, 6)}
    R.soft_shade(s, knob, KNOB_R, 0, 3)
    R.finish_item(s, GLASS_R, HAT_G, HAT_W, KNOB_R, *SWEET_RS)
    return s


# =========================================================================== utility

def hollow_bait():
    """Refresh: Hollow bait. A lump of rotting flesh in soft olive steps, pitted with crisp dark-red sores
    (each lit on its lower lip); a shard of white Hollow bone with a red stripe driven in diagonally,
    lashed with a twisted cord; two flies."""
    s = Sprite(32)
    lump = ellipse_set(15, 21, 11.5, 7.6)
    soft_dome(s, lump, ROT_R, 13, 19, 11.5, 7.6)
    for (x, y) in ((8, 19), (13, 23), (19, 24), (22, 19), (10, 25), (17, 20)):
        s.put(x, y, SORE_R[0])
        s.put(x + 1, y, SORE_R[1])
        s.put(x, y + 1, SORE_R[2])
        s.put(x + 1, y + 1, ROT_R[4])
    shard = poly_set([(16, 4), (21, 2), (25, 5), (19, 22), (14, 20)])
    R.soft_shade(s, shard, BONE_R, 1, 5, light=(1.0, 0.5))
    for (x, y) in shard:
        if (x + 1, y) not in shard:
            s.put(x, y, BONE_R[1])
    for (x, y) in line_pts(21, 4, 17, 18):
        s.put(x, y, MASKRED_R[2])
        if (x + 1, y) in shard:
            s.put(x + 1, y, MASKRED_R[1])
    rope_path(s, line_pts(4, 17, 27, 21), ROPE_R)
    R.finish_item(s, ROT_R, BONE_R, MASKRED_R, ROPE_R, SORE_R)
    for (x, y) in ((5, 8), (27, 11)):                        # flies
        s.put(x, y, C("24242a"))
        s.put(x - 1, y - 1, C("d8e0ea"))
        s.put(x + 1, y - 1, C("d8e0ea"))
    return s


def fang_whetstone():
    """Refresh: a fang whetstone. A grey whetstone bar seen at an angle (lit top face, two shaded sides,
    a worn hollow along the top), and a curved ivory Adjuchas fang bound to its end with dark cord."""
    s = Sprite(32)
    top = poly_set([(3, 20), (21, 12), (29, 16), (11, 24)])
    side = poly_set([(3, 20), (11, 24), (11, 28), (3, 24)])
    front = poly_set([(11, 24), (29, 16), (29, 20), (11, 28)])
    R.soft_shade(s, side, WHET_R, 1, 2, light=(0, 1))
    R.soft_shade(s, front, WHET_R, 0, 1, light=(1, 0))
    R.soft_shade(s, top, WHET_R, 3, 5)
    for (x, y) in line_pts(8, 20, 22, 14):                   # worn hollow
        if (x, y) in top:
            s.put(x, y, WHET_R[2])
            if (x, y + 1) in top:
                s.put(x, y + 1, WHET_R[5])
    fang = set()
    curve = bezier((6, 18), (11, 3), (26, 3), 80)
    for i, (x, y) in enumerate(curve):
        w = 2.6 * (1 - i / len(curve)) + 0.5
        fang |= ellipse_set(x, y, w, w)
    R.soft_shade(s, fang, FANG_R, 1, 5, light=(0.6, 1.0))
    for (x, y) in fang:
        if (x, y + 1) not in fang and (x + 1, y) not in fang:
            s.put(x, y, FANG_R[1])
    for (x, y) in ((5, 15), (6, 15), (7, 15), (8, 16), (5, 17), (6, 17), (7, 17), (8, 18)):
        s.put(x, y, CORDB_R[2] if y in (15, 16) else CORDB_R[1])
    R.finish_item(s, WHET_R, FANG_R, CORDB_R)
    return s


def reishi_lamp_item():
    """Refresh: the Reishi lamp. A stone foot and cap with lit tops and shaded fronts, a ring handle on
    top, a glass cage of pale panes between two stone posts, and the blue Reishi crystal standing inside
    with facet lines and a white glint."""
    s = Sprite(32)
    for (x0, x1, y0, y1) in ((7, 24, 25, 29), (6, 25, 6, 9)):
        blk = {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}
        R.soft_shade(s, blk, LSTONE_R, 1, 4, light=(0.6, 1.0))
        for x in range(x0, x1 + 1):
            s.put(x, y0, LSTONE_R[5])
    for (x, y) in ((13, 5), (13, 4), (14, 3), (15, 2), (16, 2), (17, 3), (18, 4), (18, 5)):
        s.put(x, y, LSTONE_R[2] if x > 15 else LSTONE_R[4])
    cage = {(x, y) for x in range(9, 23) for y in range(10, 25)}
    R.soft_shade(s, cage, PANE_R, 2, 4, light=(1.0, 0.3))
    for (x, y) in line_pts(10, 13, 13, 10) + line_pts(10, 16, 16, 10):
        s.put(x, y, PANE_R[4])
    for y in range(10, 25):
        for x in (8, 9):
            s.put(x, y, LSTONE_R[4] if x == 8 else LSTONE_R[3])
        for x in (22, 23):
            s.put(x, y, LSTONE_R[2] if x == 22 else LSTONE_R[1])
    crystal = poly_set([(15.5, 11), (19, 15), (18, 23), (13, 23), (12, 15)])
    for (x, y) in crystal:
        k = 4 if x < 15 else 3 if x < 17 else 2
        if y > 20:
            k -= 1
        s.put(x, y, REI_R[k])
    for (x, y) in line_pts(15, 12, 15, 22):
        s.put(x, y, REI_R[5])
    for (x, y) in line_pts(17, 14, 17, 22):
        s.put(x, y, REI_R[1])
    s.put(14, 14, C("ffffff"))
    R.finish_item(s, LSTONE_R, PANE_R, REI_R)
    return s


def denreishinki():
    """Refresh: the denreishinki, a Soul Reaper's flip phone standing open and upright: a black upper half
    with a stub antenna and a big teal screen showing a radar grid with a red Hollow blip, a silver hinge,
    and a lower half with a 3 x 4 keypad of lit buttons and a round centre key; a red strap with a gold
    bell hangs from the corner."""
    s = Sprite(32)
    upper = {(x, y) for x in range(9, 22) for y in range(3, 15)} - {(9, 3), (21, 3)}
    lower = {(x, y) for x in range(8, 23) for y in range(17, 30)} - {(8, 29), (22, 29)}
    for part in (upper, lower):
        R.soft_shade(s, part, PHONE_R, 1, 3)
        R.rim_light(s, part, PHONE_R)
        R.shade_edge(s, part, PHONE_R)
    for (x, y) in ((19, 0), (19, 1), (19, 2), (20, 1), (20, 2)):
        s.put(x, y, PHONE_R[3] if x == 19 else PHONE_R[1])
    scr = {(x, y) for x in range(11, 20) for y in range(5, 13)}
    R.soft_shade(s, scr, SCREEN_R, 1, 3)
    for x in range(11, 20):
        s.put(x, 9, SCREEN_R[0])
    for y in range(5, 13):
        s.put(15, y, SCREEN_R[0])
    for (x, y) in ((12, 7), (17, 11), (13, 11)):
        s.put(x, y, SCREEN_R[3])
    for (x, y) in ((17, 6), (18, 6), (17, 7), (18, 7)):
        s.put(x, y, C("ff3a2a"))
    s.put(17, 6, C("ffb8a8"))
    hinge = {(x, y) for x in range(10, 21) for y in (15, 16)}
    for (x, y) in hinge:
        s.put(x, y, C("c8ccd4") if y == 15 else C("8a8e98"))
    for (x, y) in ellipse_set(15, 19.5, 2.2, 1.4):
        s.put(x, y, PHONE_R[5] if y < 20 else PHONE_R[4])
    for row in range(4):
        for col in range(3):
            x, y = 11 + col * 3, 22 + row * 2
            s.put(x, y, PHONE_R[5])
            s.put(x + 1, y, PHONE_R[4])
    R.finish_item(s, PHONE_R, SCREEN_R)
    for (x, y) in ((23, 28), (24, 29), (25, 29), (26, 28), (26, 27)):
        s.put(x, y, CORD_R[2])
    for (x, y) in ((26, 25), (27, 25), (26, 26), (27, 26)):
        s.put(x, y, GOLDK_R[3] if (x, y) == (26, 25) else GOLDK_R[1])
    return s


def gigai_charm():
    """Refresh: the gigai charm, an omamori. A tall brocade pouch with the classic cut shoulders, purple in
    soft steps with a woven lattice, a lighter woven panel down the middle carrying a white human figure
    (the gigai), a gold drawstring band, and a looped gold cord knot standing above it."""
    s = Sprite(32)
    pouch = set()
    for y in range(9, 30):
        inset = max(0, 12 - y) * 2 if y < 12 else 0
        pouch |= {(x, y) for x in range(9 + inset, 23 - inset)}
    pouch -= {(9, 29), (22, 29)}
    R.soft_shade(s, pouch, BROC_R, 1, 4)
    for (x, y) in pouch:                                     # woven lattice
        if (x + y) % 4 == 0 and y > 13:
            s.put(x, y, R.step(BROC_R, s.get(x, y), -1))
    R.shade_edge(s, pouch, BROC_R)
    panel = {(x, y) for x in range(12, 20) for y in range(15, 28)}
    R.soft_shade(s, panel, BROC_R, 4, 5)
    for x in range(9, 23):
        s.put(x, 13, GOLDK_R[3] if x < 18 else GOLDK_R[2])
        s.put(x, 14, GOLDK_R[1])
    knot = [(15, 2), (16, 2), (13, 3), (14, 3), (17, 3), (18, 3), (12, 4), (19, 4), (12, 5), (19, 5), (13, 6), (14, 6),
            (17, 6), (18, 6), (15, 6), (16, 6), (15, 7), (16, 7), (15, 8), (16, 8), (14, 9), (17, 9), (13, 10), (18, 10)]
    for (x, y) in knot:
        s.put(x, y, GOLDK_R[4] if x < 16 else GOLDK_R[2])
    fig = ellipse_set(15.5, 17.5, 1.6, 1.6) | {(x, y) for x in range(14, 18) for y in range(20, 25)}
    fig |= {(13, 21), (12, 22), (18, 21), (19, 22), (14, 25), (14, 26), (17, 25), (17, 26)}
    for (x, y) in fig:
        s.put(x, y, C("ffffff") if x < 16 else C("dcd8e8"))
    R.finish_item(s, BROC_R, GOLDK_R)
    return s


def soul_glove():
    """Refresh: Rukia's soul glove seen from the back: four fingers fanned apart with gaps between them,
    each a rounded capsule lit on its left with knuckle creases, the thumb out to the side, a broad back of
    the hand carrying a big white skull with flames, and a flared cuff with a white trim."""
    s = Sprite(32)
    back = poly_set([(8, 13), (23, 13), (24, 23), (21, 26), (10, 26), (7, 22)])
    R.soft_shade(s, back, GLOVE_R, 1, 3)
    for (bx, by, ang, ln) in ((10, 14, -116, 9), (14, 13, -97, 10), (18, 13, -82, 10), (22, 14, -64, 8)):
        a = math.radians(ang)
        f = set()
        for i in range(int(ln * 2) + 1):
            t = i / 2.0
            f |= ellipse_set(bx + math.cos(a) * t, by + math.sin(a) * t, 1.6, 1.6)
        R.soft_shade(s, f, GLOVE_R, 2, 4, light=(1.0, 0.3))
        R.shade_edge(s, f, GLOVE_R)
        for t in (ln * 0.45,):
            x, y = int(round(bx + math.cos(a) * t)), int(round(by + math.sin(a) * t))
            s.put(x, y, GLOVE_R[1])
            s.put(x + 1, y, GLOVE_R[1])
    thumb = set()
    for i in range(16):
        t = i / 2.0
        thumb |= ellipse_set(8 - t * 0.7, 20 - t * 0.9, 1.9, 1.9)
    R.soft_shade(s, thumb, GLOVE_R, 2, 4)
    R.shade_edge(s, thumb, GLOVE_R)
    cuff = poly_set([(8, 26), (23, 26), (25, 30), (6, 30)])
    R.soft_shade(s, cuff, GLOVE_R, 0, 2, light=(1.0, 0.2))
    for x in range(7, 25):
        if (x, 27) in cuff:
            s.put(x, 27, C("f4efe8") if x < 20 else C("cfc8c0"))
    flame = ["f..f..f..f", "ff.ff.ff.ff", ".ffffffffff", "..ffffffff."]
    fl = {(10 + i, 12 + j) for j, row in enumerate(flame) for i, ch in enumerate(row) if ch == "f"}
    skull = ellipse_set(15.5, 18.5, 4.4, 3.6) | {(x, y) for x in range(13, 19) for y in (22, 23)}
    for (x, y) in fl | skull:
        for dx, dy in N4:
            q = (x + dx, y + dy)
            if q not in fl and q not in skull and s.has(*q):
                s.put(*q, GLOVE_R[0])
    for (x, y) in fl:
        s.put(x, y, C("ffffff") if y < 14 else C("ffe2a0"))
    for (x, y) in skull:
        s.put(x, y, C("ffffff") if x + y < 34 else C("d8d4dc"))
    for p in ((13, 18), (14, 18), (17, 18), (18, 18), (13, 19), (14, 19), (17, 19), (18, 19), (15, 21), (16, 21),
              (14, 23), (16, 23), (18, 23)):
        s.put(*p, C("1a1418"))
    R.finish_item(s, GLOVE_R)
    return s


def menos_cloak():
    """Refresh: the Menos cloak. A tall pointed hood framing a white Menos mask with a long beak nose and
    two black eye holes, a ring of white bone spikes round the neck, and a wide black cloak flaring to a
    jagged hem, shaded in soft steps with deep folds (lit ridge, dark trough) and wide sleeves."""
    s = Sprite(32)
    body = poly_set([(16, 9), (24, 12), (29, 28), (3, 28), (8, 12)])
    hem = set()
    for x in range(3, 30):
        d = 1 + (3 if x % 5 < 2 else 1 if x % 5 == 2 else 0)
        hem |= {(x, y) for y in range(28, 28 + d)}
    hood = poly_set([(16, 0), (22, 8), (21, 13), (11, 13), (10, 8)])
    full = body | hem | hood
    R.soft_shade(s, full, CLOAK_R, 1, 3)
    for (x, y) in full:
        if y > 15 and x in (9, 15, 21) and (x + 1, y) in full:
            s.put(x, y, CLOAK_R[4])
            s.put(x + 1, y, CLOAK_R[0])
    R.shade_edge(s, full, CLOAK_R)
    face = ellipse_set(16, 8.5, 3.6, 3.8)
    for (x, y) in face:
        s.put(x, y, C("18161e"))                             # the shadow inside the hood
    mask = ellipse_set(16, 8, 2.8, 3.0) | {(16, 11), (16, 12), (15, 11)}
    R.soft_shade(s, mask, MENOS_MASK, 1, 4)
    s.put(15, 7, C("0c0c10"))
    s.put(17, 7, C("0c0c10"))
    for i, x in enumerate(range(9, 24)):
        y = 14
        s.put(x, y, MENOS_MASK[3] if x < 18 else MENOS_MASK[2])
        if x % 2 == 1:
            s.put(x, 15, MENOS_MASK[2])
            s.put(x, 16, MENOS_MASK[1])
    R.finish_item(s, CLOAK_R, MENOS_MASK)
    return s


def paper_lantern_item():
    """Refresh: a red chochin. A soft-domed paper body with crisp horizontal ribs (each a shaded line under
    a lit one), a white band with a black ink mark, black lacquer caps, a hanging cord and a gold tassel."""
    s = Sprite(32)
    body = {(x, y) for (x, y) in ellipse_set(16, 17, 9.8, 10) if 9 <= y <= 25}
    soft_dome(s, body, CHOCHIN_R, 13.5, 14, 10, 10)
    for y in range(10, 26, 3):
        for x in range(4, 29):
            if (x, y) in body:
                s.put(x, y, R.step(CHOCHIN_R, s.get(x, y), -1))
                if (x, y - 1) in body:
                    s.put(x, y - 1, R.step(CHOCHIN_R, s.get(x, y - 1), 1))
    for (x, y) in body:
        if 16 <= y <= 18:
            s.put(x, y, C("fbf2e6") if x < 21 else C("dcd0c0"))
    for (x, y) in ((15, 16), (16, 16), (17, 16), (16, 17), (15, 18), (17, 18)):
        s.put(x, y, C("1c1c22"))
    for (y, k) in ((7, 3), (8, 2), (26, 2), (27, 1)):
        for x in range(11, 22):
            s.put(x, y, CAPL_R[k if x < 18 else max(0, k - 1)])
    R.finish_item(s, CHOCHIN_R, CAPL_R)
    for y in range(2, 6):
        s.put(16, y, ROPE_R[2])
    s.put(15, 2, ROPE_R[2])
    s.put(17, 2, ROPE_R[2])
    for y in range(29, 32):
        s.put(16, y, GOLDK_R[3])
        if y > 29:
            s.put(15, y, GOLDK_R[1])
    return s


def kon_plush_item():
    """Refresh: Kon, the stuffed lion, cheering: a big round head with a dark mane ring cut into crisp
    scalloped tufts, round ears, big black eyes with glints under cross brows, a cream muzzle with a wide
    open grin, and a small sitting body with both arms thrown up and a stitched belly seam."""
    s = Sprite(32)
    ring = set()
    for (x, y) in ellipse_set(16, 12, 11.4, 10.4):
        ang = math.atan2(y - 12, x - 16)
        r = math.hypot((x - 16) / 11.4, (y - 12) / 10.4)
        if r <= 0.86 + 0.14 * abs(math.cos(ang * 6)):
            ring.add((x, y))
    soft_dome(s, ring, MANE_R, 14, 10, 11, 10)
    for (cx, cy) in ((8, 4), (24, 4)):
        ear = ellipse_set(cx, cy, 2.4, 2.2)
        soft_dome(s, ear, KON_R, cx, cy, 2.4, 2.2, lo=1)
        s.put(cx, cy, MANE_R[1])
    for (pts, k) in ((line_pts(11, 22, 5, 17), 0), (line_pts(21, 22, 27, 17), 0)):   # arms up
        arm = set()
        for (x, y) in pts:
            arm |= ellipse_set(x, y, 1.6, 1.6)
        R.soft_shade(s, arm, KON_R, 2, 4)
        R.shade_edge(s, arm, KON_R)
    for (cx, cy) in ((5, 16), (27, 16)):
        soft_dome(s, ellipse_set(cx, cy, 2.0, 2.0), KON_R, cx, cy, 2, 2)
    body = {(x, y) for (x, y) in ellipse_set(16, 25, 6.6, 5.4) if y >= 20}
    soft_dome(s, body, KON_R, 14.5, 23, 6.6, 5.4)
    for (x, y) in ellipse_set(16, 26, 3.4, 2.8):
        s.put(x, y, C("fff6d6") if x + y < 42 else C("ead8b0"))
    for y in (23, 25, 27):
        s.put(16, y, KON_R[1])
    for (cx, cy) in ((11, 30), (21, 30)):
        soft_dome(s, ellipse_set(cx, cy, 2.6, 1.6), KON_R, cx, cy, 2.6, 1.6)
    head = ellipse_set(16, 13, 8.0, 7.2)
    soft_dome(s, head, KON_R, 14, 11, 8.0, 7.2)
    for (x, y) in ellipse_set(16, 16.5, 4.4, 2.8):
        s.put(x, y, C("fff6d6") if y < 17 else C("ead8b0"))
    for (ex, ey) in ((12, 11), (19, 11)):
        for (x, y) in ((ex, ey), (ex + 1, ey), (ex, ey + 1), (ex + 1, ey + 1)):
            s.put(x, y, C("1c1418"))
        s.put(ex, ey, C("ffffff"))
    for (x, y) in ((11, 9), (12, 9), (13, 10), (20, 9), (19, 9), (18, 10)):
        s.put(x, y, MANE_R[0])
    for (x, y) in ((15, 14), (16, 14), (17, 14), (16, 15)):
        s.put(x, y, MANE_R[1])
    for x in range(13, 20):
        s.put(x, 17, C("5a1418"))
    for x in range(14, 19):
        s.put(x, 18, C("c03a3a"))
    s.put(15, 19, C("5a1418"))
    s.put(16, 19, C("5a1418"))
    s.put(17, 19, C("5a1418"))
    R.finish_item(s, KON_R, MANE_R)
    return s


ITEMS = {
    "rice": rice,
    "cooked_rice": cooked_rice,
    "onigiri": onigiri,
    "taiyaki": taiyaki,
    "dango": dango,
    "ohagi": ohagi,
    "amanatto": amanatto,
    "water_jug": water_jug,
    "sake_gourd": sake_gourd,
    "candy_jar": candy_jar,
    "hollow_bait": hollow_bait,
    "fang_whetstone": fang_whetstone,
    "reishi_lamp": reishi_lamp_item,
    "denreishinki": denreishinki,
    "gigai_charm": gigai_charm,
    "soul_glove": soul_glove,
    "menos_cloak": menos_cloak,
    "paper_lantern": paper_lantern_item,
    "kon_plush": kon_plush_item,
}


# =========================================================================== blocks (16x16)

def rice_stage(n):
    """Refresh: 0 three short tufts of shoots; 1 bushy tillers knee high; 2 tall green plants with pale
    green heads just out; 3 straw-gold plants bowed over by heavy golden heads of plump grains."""
    s = Sprite(16)
    if n == 0:
        for (x, lean) in ((4, -1), (5, 1), (8, 0), (9, 2), (12, -1), (13, 1)):
            blade16(s, x, 5 - (x % 2), lean, RICE_G, RICE_G[4])
        return s
    g = RICE_Y if n == 3 else RICE_G
    h = [0, 10, 13, 13][n]
    blades = ((2, -2), (3, 0), (5, -1), (6, 1), (8, 0), (9, 2), (11, -1), (12, 1), (14, 2))
    for i, (x, lean) in enumerate(blades):
        hh = h - (i % 3) * 2
        if n == 1:
            blade16(s, x, hh, lean * 1.5, g, g[4])
            continue
        if n == 3 and i % 2 == 0:
            hh -= 2
        pts = blade16(s, x, hh, lean, g)
        if i % 2 == 0:
            tx, ty = pts[-1]
            if n == 2:
                for j in range(4):
                    s.put(tx, ty - j, BUD_R[3] if j == 3 else CROP_G[4] if j % 2 else CROP_G[3])
            else:
                d = 1 if lean >= 0 else -1
                for j in range(5):                             # the ear bows over and hangs
                    gx, gy = tx + d * min(2, 1 + j // 2), ty - 1 + j
                    s.put(gx, gy, GOLD_R[5] if j == 0 else GOLD_R[4] if j % 2 else GOLD_R[3])
                    s.put(gx + d, gy, GOLD_R[2] if j % 2 else GOLD_R[1])
    return s


# --------------------------------------------------------------------------- 16x16 block tiles (refreshed)
def reishi_lamp_stone():
    """Refresh: polished pale stone for the lamp's foot and cap: a soft gradient from the top left inside
    a crisp frame (lit top and left edge, shaded bottom and right), and a few single-pixel steps."""
    t = R.Tile(16)
    inner = {(x, y) for x in range(16) for y in range(16)}
    R.soft_shade(t, inner, LSTONE_R, 1, 4, field_=R.field(7), amount=0.35)
    for i in range(16):
        t.put(i, 0, LSTONE_R[5])
        t.put(0, i, LSTONE_R[5])
        t.put(i, 15, LSTONE_R[0])
        t.put(15, i, LSTONE_R[0])
    t.put(15, 0, LSTONE_R[3])
    t.put(0, 15, LSTONE_R[2])
    R.dots(t, LSTONE_R, 11, 4, where=lambda x, y: 1 < x < 14 and 1 < y < 13)
    return t


def reishi_lamp_glass():
    """Refresh: the lamp's glass cage (UV 4..12 x 4..14 is used): two stone posts and two rails framing a
    clear pale pane, lit on the left post and top rail, shaded on the right and bottom, with a crisp
    diagonal glint across the pane."""
    s = Sprite(16)
    pane = (PANE_R[4][0], PANE_R[4][1], PANE_R[4][2], 80)
    glint = (255, 255, 255, 150)
    for y in range(16):
        for x in range(16):
            s.put(x, y, pane)
    for (x, y) in line_pts(5, 9, 9, 5) + line_pts(5, 11, 10, 6):
        s.put(x, y, glint)
    for y in range(16):
        s.put(4, y, LSTONE_R[4])
        s.put(11, y, LSTONE_R[2])
    for x in range(4, 12):
        s.put(x, 4, LSTONE_R[5])
        s.put(x, 13, LSTONE_R[1])
    s.put(11, 4, LSTONE_R[3])
    s.put(4, 13, LSTONE_R[3])
    return s


def reishi_lamp_crystal():
    """Refresh: the Reishi crystal's faces: vertical facets in hard bands of the blue soft ramp (a white
    edge line, a lit face, two shaded faces), lighter toward the top, with one glint."""
    t = R.Tile(16)
    band = (4, 5, 3, 2, 1)
    for y in range(16):
        for x in range(16):
            k = band[(x - 1) % 5]
            if y < 5 and k < 5:
                k += 1
            elif y > 12 and k > 1:
                k -= 1
            t.put(x, y, REI_R[k])
    for (x, y) in ((2, 3), (7, 9), (12, 5)):
        t.put(x, y, C("ffffff"))
    return t


def hollow_bait_bone():
    """Refresh: Hollow bone: soft white blotches, two crisp cracks with a lit lower lip, and the red
    mask stripe running across on the diagonal."""
    t = R.soft_tile(BONE_R, 41, shades=(2, 3, 4, 5), weights=(2, 4, 5, 2))
    for (a, b) in (((1, 11), (6, 13)), ((10, 1), (13, 5))):
        for (x, y) in line_pts(*a, *b):
            t.put(x, y, BONE_R[0])
            t.put(x, y + 1, BONE_R[5])
    for (x, y) in line_pts(0, 2, 15, 13):
        t.put(x, y, MASKRED_R[2])
        t.put(x + 1, y, MASKRED_R[1])
    R.dots(t, BONE_R, 42, 3)
    return t


def hollow_bait_flesh():
    """Refresh: rotting flesh: soft olive blotches with a dark vein wandering through and crisp dark-red
    sores, each lit on its lower lip."""
    t = R.soft_tile(ROT_R, 43, shades=(1, 2, 3, 4), weights=(2, 4, 5, 2))
    R.wrap_line(t, [(0, 6), (5, 8), (9, 5), (16, 6)], ROT_R[0])
    for (x, y) in ((3, 2), (11, 9), (6, 12), (13, 14)):
        t.put(x, y, SORE_R[0])
        t.put(x + 1, y, SORE_R[1])
        t.put(x, y + 1, SORE_R[2])
        t.put(x + 1, y + 1, ROT_R[5])
    return t


def tatami():
    """Refresh: a tatami mat: woven igusa straw in close rows (each row lit along its top, a stitch line
    every four pixels, staggered) between two dark green heri borders with a lit edge and a small
    woven pattern."""
    t = R.Tile(16)
    f = R.field(51, 16, ((1.0, 8), (0.5, 4)))
    for y in range(2, 14):
        for x in range(16):
            k = 3 if y % 2 == 0 else 2
            if f[(x, y)] > 0.7:
                k += 1
            elif f[(x, y)] < 0.25:
                k -= 1
            if (x + (y // 2 % 2) * 2) % 4 == 0 and y % 2 == 1:
                k = 1
            t.put(x, y, IGUSA_R[max(0, min(4, k))])
    for x in range(16):
        t.put(x, 0, HERI_R[2])
        t.put(x, 1, HERI_R[1])
        t.put(x, 14, HERI_R[3])
        t.put(x, 15, HERI_R[1])
        if x % 4 == 1:
            t.put(x, 1, HERI_R[3])
            t.put(x, 15, HERI_R[2])
    return t


def paper_lantern_paper():
    """Refresh: the lantern's red paper (UV 4..12 x 2..13 is used). Each band of paper between two bamboo
    ribs swells: lit along its upper row, shaded on its lower row, with the rib a crisp dark line; the
    face is lit on the left and turns away on the right, and a white paper band carries a black ink crest
    ring in the middle."""
    t = R.Tile(16)
    col = {x: (4 if x <= 5 else 3 if x <= 8 else 2 if x <= 10 else 1) for x in range(16)}
    for y in range(16):
        for x in range(16):
            ph = y % 4
            k = col[x] + (1 if ph == 1 else -1 if ph == 3 else 0)
            if ph == 0:
                k = 0
            t.put(x, y, CHOCHIN_R[max(0, min(5, k))])
    for y in range(5, 11):
        for x in range(16):
            t.put(x, y, C("fbf2e6") if x < 8 else C("e8dccc") if x < 11 else C("d2c6b4"))
    for x in range(16):
        t.put(x, 4, CHOCHIN_R[0])
        t.put(x, 11, CHOCHIN_R[0])
    for (x, y) in ((7, 6), (8, 6), (9, 6), (6, 7), (10, 7), (6, 8), (10, 8), (7, 9), (8, 9), (9, 9), (8, 8)):
        t.put(x, y, C("1c1c22"))
    return t


def paper_lantern_cap():
    """Refresh: black lacquer for the lantern's caps: soft dark blotches with a few lit sheen pixels."""
    t = R.soft_tile(CAPL_R, 61, shades=(0, 1, 2), weights=(2, 5, 2))
    R.dots(t, CAPL_R, 62, 4, k=(1,))
    return t


def division_banner_wood():
    """Refresh: the dark wooden banner pole and cross bar: long vertical grain streaks in soft steps, a lit
    left edge, and a couple of knots."""
    t = R.Tile(16)
    for x in range(16):
        base = (1, 2, 2, 3, 2, 1, 2, 3, 3, 2, 1, 2, 2, 3, 2, 1)[x]
        for y in range(16):
            k = base + (1 if (y + x * 5) % 11 == 0 else 0) - (1 if (y * 3 + x) % 13 == 0 else 0)
            t.put(x, y, POLE_R[max(0, min(4, k))])
    for y in range(16):
        t.put(0, y, POLE_R[4])
        t.put(15, y, POLE_R[0])
    for (x, y) in ((7, 4), (11, 12)):
        t.put(x, y, POLE_R[0])
        t.put(x, y + 1, POLE_R[4])
    return t


# Numeral glyphs on a 10x9 grid ('#' = ink), bold brush strokes drawn for this mod. 11-13 stack a small ten
# over a small unit.
GLYPHS = {
    1: ["          ", "          ", "          ", "          ", " ######## ", "##########", "          ", "          ", "          "],
    2: ["          ", "  ######  ", "  ######  ", "          ", "          ", "          ", "##########", " ######## ", "          "],
    3: [" ######## ", "          ", "          ", "  ######  ", "          ", "          ", "          ", "##########", " ######## "],
    4: ["##########", "#  #  #  #", "#  #  #  #", "#  #  #  #", "# ##  ## #", "##      ##", "#        #", "##########", "#        #"],
    5: [" ######## ", "    #     ", "    #     ", " #######  ", "   #   #  ", "   #   #  ", "  ##   #  ", "##########", "          "],
    6: ["    ##    ", "     ##   ", "##########", "          ", "   #  #   ", "  ##   #  ", " ##     # ", "##      ##", "          "],
    7: ["   ##     ", "   ##   ##", "   ###### ", "#####     ", "   ##     ", "   ##     ", "   ##     ", "   ##    #", "    ######"],
    8: ["   ## #   ", "   ## #   ", "   ## #   ", "   #   #  ", "  ##   #  ", "  #     # ", " ##     ##", "##       #", "          "],
    9: ["   ##     ", "   ##     ", "#######   ", "   ## #   ", "   ## #   ", "  ##  #   ", "  #   #   ", " ##   #  #", "##     ## "],
    10: ["    ##    ", "    ##    ", "    ##    ", "##########", "##########", "    ##    ", "    ##    ", "    ##    ", "    ##    "],
}
SMALL_TEN = ["   ##   ", "########", "   ##   ", "   ##   "]
SMALL_UNITS = {
    1: ["        ", "        ", "########", "        ", "        "],
    2: [" ###### ", "        ", "        ", "        ", "########"],
    3: [" ###### ", "        ", "  ####  ", "        ", "########"],
}


def division_banner(n):
    """Refresh: a Gotei division banner (UV 1..15 x 2..15 is used): white cloth hanging in soft vertical
    folds (lit ridges, shaded troughs, the whole cloth a step darker toward the right), a black hem band
    across the top and bottom with a lit edge, and the division numeral in bold brush strokes."""
    t = R.Tile(16)
    for x in range(16):
        k = (3, 4, 4, 3, 2, 3, 4, 3, 3, 2, 3, 3, 2, 2, 1, 1)[x]
        for y in range(16):
            t.put(x, y, BANNER_R[k])
    for x in range(16):
        t.put(x, 2, HEM_R[1])
        t.put(x, 3, HEM_R[0])
        t.put(x, 14, HEM_R[1])
        t.put(x, 15, HEM_R[0])
        t.put(x, 13, BANNER_R[1])
    for x in (0, 1):
        t.put(x, 2, HEM_R[2])

    def ink(rows, ox, oy):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch == "#":
                    lead = i == 0 or row[i - 1] != "#"
                    t.put(ox + i, oy + j, BANNER_INK[1] if lead and j % 2 == 0 else BANNER_INK[0])
    if n <= 10:
        ink(GLYPHS[n], 3, 4)
    else:
        ink(SMALL_TEN, 4, 4)
        ink(SMALL_UNITS[n - 10], 4, 9)
    return t


def zanpakuto_stand():
    """Refresh: black lacquered wood for the sword stand: soft dark blotches, a faint long sheen streak lit
    from the top left, and the gold edge line along the top."""
    t = R.soft_tile(LACQ_R, 71, shades=(0, 1, 2), weights=(2, 5, 2), octaves=((1.0, 16), (0.5, 8)))
    for (x, y) in line_pts(1, 12, 12, 1):
        t.put(x, y, LACQ_R[3])
    for (x, y) in line_pts(2, 12, 13, 1):
        t.put(x, y, LACQ_R[2])
    for x in range(16):
        t.put(x, 0, GOLD_LINE[3] if x % 5 else GOLD_LINE[2])
    return t


def kon_plush_block():
    """Refresh: atlas for the Kon plush model: face (0..8 x 0..7), fur (8..16 x 0..8), belly (0..6 x 8..14),
    paws (6..8 x 8..13), mane / ear insides / tail tuft (8..16 x 8..16). Orange-tan fur in soft steps and a
    dark brown mane cut into tufts, the same palette as the plush item icon and the mod_soul_kon model."""
    t = R.Tile(16)
    for y in range(16):
        for x in range(16):
            t.put(x, y, KON_R[3])
    fur = R.field(81, 16, ((1.0, 8), (0.5, 4)))
    for y in range(8):
        for x in range(8, 16):
            t.put(x, y, KON_R[2] if fur[(x, y)] < 0.3 else KON_R[4] if fur[(x, y)] > 0.75 else KON_R[3])
    for y in range(8, 16):
        for x in range(8, 16):
            k = 2 if (x + y) % 4 else 1
            if (x - y) % 4 == 0:
                k = 3
            t.put(x, y, MANE_R[k])
    for y in range(8, 14):
        for x in range(0, 6):
            t.put(x, y, C("fff6d6") if 1 <= x <= 4 and y >= 9 else KON_R[3])
    t.put(2, 12, KON_R[1])
    t.put(3, 12, KON_R[1])
    for y in range(8, 13):
        for x in range(6, 8):
            t.put(x, y, KON_R[2] if y < 11 else C("e8a8a0"))
    face = [
        "ybbyybby",
        "yKwyyKwy",
        "yKKyyKKy",
        "yymnnmyy",
        "ymddddmy",
        "yymrrmyy",
        "zzzzzzzz",
    ]
    pal = {"y": KON_R[3], "z": KON_R[2], "b": MANE_R[0], "K": C("1c1418"), "w": C("ffffff"), "m": C("fff6d6"),
           "n": MANE_R[1], "d": C("5a1418"), "r": C("c03a3a")}
    t.stamp(face, pal, 0, 0)
    return t


BLOCKS = {
    "rice_stage0": lambda: rice_stage(0),
    "rice_stage1": lambda: rice_stage(1),
    "rice_stage2": lambda: rice_stage(2),
    "rice_stage3": lambda: rice_stage(3),
    "reishi_lamp_stone": reishi_lamp_stone,
    "reishi_lamp_glass": reishi_lamp_glass,
    "reishi_lamp_crystal": reishi_lamp_crystal,
    "hollow_bait_bone": hollow_bait_bone,
    "hollow_bait_flesh": hollow_bait_flesh,
    "tatami": tatami,
    "paper_lantern_paper": paper_lantern_paper,
    "paper_lantern_cap": paper_lantern_cap,
    "division_banner_wood": division_banner_wood,
    "zanpakuto_stand": zanpakuto_stand,
    "kon_plush": kon_plush_block,
}
for _n in range(1, 14):
    BLOCKS[f"division_banner_{_n}"] = (lambda k: (lambda: division_banner(k)))(_n)


# =========================================================================== more crops and kitchen (section 11),
# Squad 4 medicine (section 15)

def leaf_set(bx, by, ang, length, width, power=0.8):
    """Pixels of a pointed leaf from base (bx, by) along angle ang (degrees, 0 = right, -90 = up).
    -> {(x, y): (t along 0..1, s across: negative = left of the tip direction)}."""
    a = math.radians(ang)
    dx, dy = math.cos(a), math.sin(a)
    out = {}
    r = int(length + width + 2)
    for y in range(int(by) - r, int(by) + r + 1):
        for x in range(int(bx) - r, int(bx) + r + 1):
            px, py = x - bx, y - by
            t = (px * dx + py * dy) / length
            s = px * -dy + py * dx
            if 0 <= t <= 1:
                w = width * math.sin(math.pi * min(1.0, t * 1.15)) ** power if t < 0.87 else width * (1 - t) * 3.2
                if abs(s) <= w:
                    out[(x, y)] = (t, s)
    return out


def persimmon():
    """Refresh: a squat kaki. A wide soft-domed orange body with two faint lobe lines, a four-lobed calyx
    on top, a woody stem stub, and one glossy leaf still on the stem."""
    s = Sprite(32)
    body = ellipse_set(15.5, 19, 12, 9.6)
    soft_dome(s, body, PERSIMMON_R, 15.5, 19, 12, 9.6)
    for y in range(13, 27):
        for x in (10, 21):
            xx = x + (1 if y > 20 and x == 21 else 0) - (1 if y > 20 and x == 10 else 0)
            if (xx, y) in body and (xx, y + 1) in body:
                s.put(xx, y, R.step(PERSIMMON_R, s.get(xx, y), -1))
    s.put(9, 14, PERSIMMON_R[5])
    s.put(10, 13, PERSIMMON_R[5])
    calyx = set()
    for (ex, ey, rx, ry) in ((11.5, 11, 3.8, 1.6), (19.5, 11, 3.8, 1.6), (15.5, 9.5, 1.8, 2.0), (15.5, 12.5, 2.2, 1.4)):
        calyx |= ellipse_set(ex, ey, rx, ry)
    R.soft_shade(s, calyx, CALYX_R, 1, 4, light=(1.0, 1.2))
    for (x, y) in ((15, 5), (15, 6), (16, 6), (15, 7), (16, 7), (16, 8)):
        s.put(x, y, TWIG_R[2] if x == 15 else TWIG_R[1])
    leaf32(s, 17, 6, -25, 11, 3.0, CALYX_R)
    R.finish_item(s, PERSIMMON_R, CALYX_R, TWIG_R)
    return s


def dried_persimmon():
    """Refresh: hoshigaki on a straw string. Two flattened, shrunken fruits hang one above the other from
    the string, amber-brown with curved wrinkle lines and a white sugar bloom in short crisp streaks;
    each keeps its dark calyx and the T of stem the string is tied to."""
    s = Sprite(32)
    for (x, y) in line_pts(16, 0, 16, 31):
        s.put(x, y, TWINE_R[2])
    for (cx, cy, rx, ry) in ((15.5, 9.5, 7.6, 5.6), (16.5, 23.0, 8.6, 6.4)):
        body = ellipse_set(cx, cy, rx, ry)
        for (x, y) in list(body):                            # shrunken, ragged rim
            if (x * 3 + y * 5) % 7 == 0 and not all((x + dx, y + dy) in body for dx, dy in N4):
                body.discard((x, y))
        soft_dome(s, body, HOSHI_R, cx, cy, rx, ry)
        for k in range(-2, 3):                               # wrinkles curving round the fruit
            for y in range(int(cy - ry) + 2, int(cy + ry) - 1):
                x = int(round(cx + k * rx * 0.38 + 0.9 * math.sin((y - cy) * 0.55 + k)))
                if (x, y) in body and (x, y - 1) in body and (y + k) % 3:
                    s.put(x, y, R.step(HOSHI_R, s.get(x, y), -1))
        for (dx, dy) in ((-4, -2), (-2, -3), (1, -2), (-5, 1), (3, 0), (-1, 2), (2, 3)):   # sugar bloom
            x, y = int(cx + dx), int(cy + dy)
            if (x, y) in body and (x + 1, y) in body:
                s.put(x, y, BLOOM[1] if dy < 1 else BLOOM[0])
                s.put(x + 1, y, BLOOM[0])
        top = int(cy - ry)
        for (x, y) in ((int(cx) - 1, top), (int(cx), top), (int(cx) + 1, top), (int(cx), top - 1)):
            s.put(x, y, CALYX_R[0])
    R.finish_item(s, HOSHI_R, CALYX_R, TWINE_R)
    for y in range(0, 2):
        s.put(16, y, TWINE_R[3])
    return s


def tea_leaves():
    """Refresh: a tip of the tea bush, the picker's 'two leaves and a bud': an upright stalk, a silvery
    downy bud at the top and two glossy leaves with serrated edges and pale midribs, one each side."""
    s = Sprite(32)
    stem2(s, bezier((15, 31), (16, 20), (15, 9), 40), STRAW_R, 3, 1)
    l1 = leaf32(s, 15, 19, -150, 14, 4.4, TEA_R)
    l2 = leaf32(s, 16, 14, -28, 13, 4.0, TEA_R)
    leaf32(s, 15, 26, -10, 8, 2.6, TEA_R)
    for (x, y) in sorted(l1 | l2):                            # serrations: small notches on the outer edge
        if (x * 3 + y * 5) % 6 == 0 and not all(s.has(x + dx, y + dy) for dx, dy in N4):
            s.put(x, y, None)
    bud = leaf_set(15.5, 13, -92, 10, 1.9)
    for (x, y), (t, sv) in bud.items():
        s.put(x, y, BUD_R[3] if sv < 0 else BUD_R[2] if t < 0.8 else BUD_R[1])
    R.finish_item(s, TEA_R, BUD_R, STRAW_R)
    return s


def dried_tea():
    """Refresh: dried sencha spread to cool on a round woven bamboo tray (seen at an angle): a lit rim of
    bamboo strips with crisp weave marks, and inside a bed of dark needle-rolled leaves in short strokes,
    lit at the back left."""
    s = Sprite(32)
    rim = ellipse_set(15.5, 18, 14.5, 8.5)
    R.soft_shade(s, rim, TRAY_R, 1, 4, light=(0.4, -1.0))
    for (x, y) in rim:
        if (x + y) % 3 == 0:
            s.put(x, y, R.step(TRAY_R, s.get(x, y), -1))
    for (x, y) in rim:
        if (x, y - 1) not in rim:
            s.put(x, y, TRAY_R[5])
    bed = ellipse_set(15.5, 17.6, 12.0, 6.4)
    R.soft_shade(s, bed, SENCHA_R, 0, 2, light=(1.0, 1.0))
    for j, y in enumerate(range(12, 24, 2)):
        for x in range(4 + (j * 3) % 5, 28, 5):
            for i in range(3):
                p = (x + i, y + (1 if (i == 2 and j % 2) else 0))
                if p in bed:
                    c = s.get(*p)
                    b = SENCHA_R.index(c) if c in SENCHA_R else 1
                    s.put(*p, SENCHA_R[min(4, b + 2)] if i == 0 else SENCHA_R[min(4, b + 1)])
    for (x, y) in ((8, 19), (14, 21), (21, 15), (19, 21)):
        s.put(x, y, SENCHA_R[0])
    R.finish_item(s, TRAY_R, SENCHA_R)
    return s


def green_tea():
    """Refresh: a bowl of whisked green tea. A wide chawan, buff clay with a slate glaze over its upper half
    running down in drips, bright frothy jade tea in the mouth, and a bamboo whisk standing in it: a slim
    handle out to the top right and a flared bundle of tines where it meets the froth; a wisp of steam."""
    s = Sprite(32)
    rows = rows_hw(15, 27, lambda y: 12.0 - max(0, y - 22) * 0.9)
    rows.update(rows_hw(28, 28, lambda y: 5.0))
    vessel(s, rows, RAKU_R, base=3)
    for y in range(15, 28):
        for x in range(rows[y][0], rows[y][1] + 1):
            drip = {6: 22, 9: 20, 13: 23, 17: 21, 21: 24, 24: 20}.get(x, 19)
            if y <= drip:
                c = s.get(x, y)
                s.put(x, y, SLATE_R[max(0, min(4, RAKU_R.index(c) - 1))] if c in RAKU_R else c)
    for (x, y) in ellipse_set(15.5, 15, 12.0, 3.4):
        s.put(x, y, SLATE_R[4] if y <= 14 else SLATE_R[3])
    froth = ellipse_set(15.5, 15.3, 10.2, 2.4)
    R.soft_shade(s, froth, MATCHA_R, 1, 4, light=(1.0, 0.5))
    for (x, y) in ((9, 15), (12, 14), (16, 15), (19, 14), (13, 16)):
        s.put(x, y, MATCHA_R[4])
    for i, (x, y) in enumerate(line_pts(22, 9, 27, 2)):     # handle
        s.put(x, y, CHASEN_R[3])
        s.put(x + 1, y, CHASEN_R[1])
    for (x, y) in ((18, 14), (19, 13), (20, 12), (21, 11), (19, 14), (20, 13), (21, 12), (22, 11), (21, 14), (22, 13),
                   (22, 12), (23, 11), (23, 12), (23, 13), (24, 12), (22, 10), (23, 10)):
        s.put(x, y, CHASEN_R[2] if (x + y) % 2 else CHASEN_R[3])
    R.finish_item(s, RAKU_R, SLATE_R, MATCHA_R, CHASEN_R)
    steam(s, 9, 11, 1, h=6)
    return s


def daikon():
    """Refresh: a daikon. A long white root lying from the top left (leaf end) to a thin tip at the bottom
    right, shaded across its width in soft steps, faint root rings, a pale green shoulder, and a tuft of
    leaves with pale midribs fanning out of the top."""
    s = Sprite(32)
    curve = bezier((9, 10), (18, 16), (28, 28), 80)
    body = set()
    for i, (cx, cy) in enumerate(curve):
        t = i / 80.0
        r = 4.8 * (1 - t) ** 0.6 + 0.5
        body |= ellipse_set(cx, cy, max(0.7, r), max(0.7, r))
    R.soft_shade(s, body, RADISH_R, 1, 5, light=(1.0, -0.6))
    R.shade_edge(s, body, RADISH_R)
    for t in (0.3, 0.45, 0.6, 0.75):
        cx, cy = curve[int(t * 80)]
        for d in (-1, 0, 1):
            p = (int(round(cx)) + d, int(round(cy)) - d)
            if p in body:
                s.put(*p, RADISH_R[2])
    for (x, y) in body:
        if x + y < 20:
            s.put(x, y, SHOULDER_R[3] if x + y < 17 else SHOULDER_R[2])
    for (bx, by, ang, ln, w) in ((8, 9, -100, 8, 2.6), (8, 9, -140, 9, 2.8), (8, 9, -178, 7, 2.4), (9, 8, -68, 7, 2.2)):
        leaf32(s, bx, by, ang, ln, w, RLEAF_R)
    R.finish_item(s, RADISH_R, RLEAF_R, SHOULDER_R)
    return s


def dried_daikon():
    """Refresh: daikon hung to dry. Two shrunken roots hang from a straw cord stretched across the top,
    bent and wavy, gone a warm straw colour, ringed with crisp wrinkles, each tied on by its leaf stub."""
    s = Sprite(32)
    for (x, y) in line_pts(1, 4, 30, 6):
        s.put(x, y, TWINE_R[2])
    for (x0, sway, ln) in ((10, 1.6, 23), (20, 1.2, 20)):
        body = set()
        for i in range(ln):
            y = 7 + i
            cx = x0 + sway * math.sin(i * 0.32)
            r = 2.6 * (1 - i / ln) ** 0.7 + 0.5
            for x in range(int(cx - r - 1), int(cx + r + 2)):
                if abs(x - cx) <= r:
                    body.add((x, y))
        R.soft_shade(s, body, DRYD_R, 1, 4, light=(1.0, 0.25))
        R.shade_edge(s, body, DRYD_R)
        for y in range(9, 7 + ln, 3):                        # wrinkle rings
            for x in range(x0 - 4, x0 + 5):
                if (x, y) in body and (x - 1, y) in body:
                    s.put(x, y, R.step(DRYD_R, s.get(x, y), -1))
        for (x, y) in ((x0, 5), (x0 + 1, 5), (x0, 6), (x0 - 1, 4), (x0 + 1, 3)):
            s.put(x, y, RLEAF_R[1] if y > 4 else RLEAF_R[2])
    R.finish_item(s, DRYD_R, TWINE_R, RLEAF_R)
    return s


def takuan():
    """Refresh: takuan. A short log of pickled daikon lies on its side: a bright yellow rind wrinkled with
    crisp rings, its cut end facing the viewer with a pale core and a crisp inner ring; two thick slices
    lean in front of it, their cut faces lit and their edges showing the rind."""
    s = Sprite(32)
    log = {(x, y) for x in range(12, 28) for y in range(5, 16)}
    log -= {(27, 5), (27, 15), (26, 5), (27, 6)}
    R.soft_shade(s, log, TAKUAN_R, 1, 4, light=(0.15, 1.0))
    for x in range(14, 28, 3):
        for y in range(6, 15):
            if (x, y) in log:
                s.put(x, y, R.step(TAKUAN_R, s.get(x, y), -1))
    end = ellipse_set(12, 10, 3.2, 5.4)
    R.soft_shade(s, end, TAKUAN_R, 3, 5)
    for (x, y) in end:
        d = math.hypot((x - 12) / 3.2, (y - 10) / 5.4)
        if 0.5 <= d <= 0.66:
            s.put(x, y, TAKUAN_R[2])
        elif d < 0.25:
            s.put(x, y, TAKUAN_R[5])
    for (cx, cy) in ((19.5, 21.5), (10.5, 23.5)):
        face = ellipse_set(cx, cy, 5.4, 5.0)
        for (x, y) in face:
            s.put(x + 1, y + 1, TAKUAN_R[1])
        R.soft_shade(s, face, TAKUAN_R, 3, 5)
        for (x, y) in face:
            d = math.hypot((x - cx) / 5.4, (y - cy) / 5.0)
            if 0.5 <= d <= 0.68:
                s.put(x, y, TAKUAN_R[2])
            elif d < 0.22:
                s.put(x, y, TAKUAN_R[5])
            elif d > 0.86 and (x - cx) + (y - cy) > 1:
                s.put(x, y, TAKUAN_R[2])
    R.finish_item(s, TAKUAN_R)
    return s


def azuki_beans():
    """Refresh: azuki beans heaped in a wooden masu (a square measuring box seen from a corner): pale hinoki
    sides lit on the left and shaded on the right, and a mound of small glossy dark-red beans, each with
    its white keel line."""
    s = Sprite(32)
    top, left, right = iso_faces(16, 11, 13, 13, 7)
    R.soft_shade(s, left, MASU_R, 3, 4, light=(0.0, 1.0))
    R.soft_shade(s, right, MASU_R, 1, 2, light=(1.0, 0.0))
    for (x, y) in top:
        s.put(x, y, MASU_R[0])
    for x in range(3, 30):                                   # the box's lit rim
        y = int(11 + abs(x - 16) / 2)
        s.put(x, y, MASU_R[5])
        y2 = int(11 + 13 - abs(x - 16) / 2)
        if (x, y2 + 1) in left or (x, y2 + 1) in right:
            s.put(x, y2 + 1, MASU_R[5] if x < 16 else MASU_R[3])
    spots = [(9, 17), (13, 18), (17, 18), (21, 17), (11, 14), (15, 15), (19, 14), (23, 15), (13, 11), (17, 11),
             (21, 12), (15, 8), (19, 9), (25, 18), (7, 19)]
    for (cx, cy) in spots:
        ov = ellipse_set(cx, cy, 2.3, 1.8)
        soft_dome(s, ov, AZUKI_R, cx, cy, 2.3, 1.8)
        s.put(cx, cy + 1, C("efe4dc"))
    R.finish_item(s, MASU_R, AZUKI_R)
    return s


def soybeans():
    """Refresh: soybeans in a split pod. A dry tan pod lies open on the diagonal, fuzzy-edged (a crisp
    sawtooth of light pixels), three round pale-gold beans nested in it, each with its brown hilum, and two
    loose beans beside it."""
    s = Sprite(32)
    pod = set()
    curve = bezier((3, 25), (12, 9), (29, 7), 60)
    for i, (x, y) in enumerate(curve):
        w = 4.4 * math.sin(math.pi * min(1.0, i / 60.0 * 1.02)) ** 0.6 + 0.4
        pod |= ellipse_set(x, y, w, w)
    R.soft_shade(s, pod, POD_R, 1, 3)
    for (x, y) in sorted(pod):
        if (x, y - 1) not in pod and (x + y) % 2 == 0:
            s.put(x, y - 1, POD_R[4])
    inner = set()
    for (x, y) in curve[6:54]:
        inner |= ellipse_set(x + 0.6, y + 0.6, 2.4, 2.4)
    for (x, y) in inner:
        s.put(x, y, POD_R[0])
    for (cx, cy) in ((11, 17), (16, 12), (22, 9), (22, 24), (28, 21)):
        b = ellipse_set(cx, cy, 2.8, 2.6)
        soft_dome(s, b, SOY_R, cx, cy, 2.8, 2.6)
        s.put(cx + 1, cy + 1, POD_R[1])
        s.put(cx - 1, cy - 1, SOY_R[4])
    R.finish_item(s, POD_R, SOY_R)
    return s


def tofu():
    """Refresh: a block of silken tofu on a dark glazed plate. Three faces in soft steps (lit top, mid
    left, shaded right), a lit front edge, a sprig of green onion on top."""
    s = Sprite(32)
    plate = ellipse_set(15.5, 25, 14, 4.8)
    R.soft_shade(s, plate, PLATE_R, 0, 3, light=(0.4, -1.0))
    for (x, y) in plate:
        if (x, y - 1) not in plate:
            s.put(x, y, PLATE_R[4])
    top = {(x, y) for x in range(4, 28) for y in range(7, 20) if abs(x - 15.5) / 2 + 7 <= y <= 18 - abs(x - 15.5) / 2}
    left = {(x, y) for x in range(4, 16) for y in range(10, 28) if 18 - abs(x - 15.5) / 2 < y <= 27 - abs(x - 15.5) / 2}
    right = {(x, y) for x in range(16, 28) for y in range(10, 28) if 18 - abs(x - 15.5) / 2 < y <= 27 - abs(x - 15.5) / 2}
    R.soft_shade(s, top, TOFU_R, 4, 5, light=(1.0, 1.0))
    R.soft_shade(s, left, TOFU_R, 2, 3, light=(0.0, 1.0))
    R.soft_shade(s, right, TOFU_R, 0, 1, light=(1.0, 0.0))
    for x in range(4, 28):                                   # lit front edges
        y = int(18 - abs(x - 15.5) / 2) + 1
        if (x, y) in left or (x, y) in right:
            s.put(x, y, TOFU_R[4] if x < 16 else TOFU_R[2])
    for (x, y) in ((13, 11), (14, 11), (16, 12), (17, 12), (15, 13), (15, 12)):   # green onion rings
        s.put(x, y, C("6aa83c") if (x + y) % 2 else C("9ed060"))
    R.finish_item(s, TOFU_R, PLATE_R)
    return s


def miso_soup():
    """Refresh: a black lacquer owan with a vermilion lip, cloudy miso in it with white tofu cubes,
    dark wakame and bright green onion, a gold line round the bowl and a wisp of steam."""
    s = Sprite(32)
    rows = rows_hw(14, 27, lambda y: 13.2 * max(0.0, 1 - ((y - 13.0) / 15.0) ** 2) ** 0.5)
    rows.update(rows_hw(28, 29, lambda y: 5.0))
    vessel(s, rows, LACQ_R, base=2, light=0.24)
    for x in range(3, 29):
        if s.has(x, 18):
            s.put(x, 18, C("c8a046") if x < 18 else C("98782e"))
    for (x, y) in ellipse_set(15.5, 13.5, 13.2, 4.0):
        s.put(x, y, VERM_R[3] if y <= 13 else VERM_R[2])
    soup = ellipse_set(15.5, 13.8, 11.2, 2.9)
    R.soft_shade(s, soup, MISO_R, 1, 4, light=(1.0, 0.6))
    for (x, y) in ((9, 13), (10, 13), (9, 14), (10, 14), (18, 14), (19, 14), (18, 15), (19, 15), (14, 12), (15, 12)):
        s.put(x, y, TOFU_R[5] if y in (12, 13) else TOFU_R[3])
    for (x, y) in ((12, 15), (13, 15), (13, 14), (21, 12), (22, 12), (6, 14), (7, 14)):
        s.put(x, y, C("2e4a22"))
    for (x, y) in ((16, 15), (22, 14), (11, 12), (24, 13)):
        s.put(x, y, C("8ed050"))
    R.finish_item(s, LACQ_R, VERM_R, MISO_R)
    steam(s, 13, 8, 2, h=5, gap=6)
    return s


def anko():
    """Refresh: tsubu-an in a small white dish: a glossy soft mound with whole-bean dashes and a lit
    gloss streak, and the short handle of a wooden spatula standing in it."""
    s = Sprite(32)
    dish = ellipse_set(15.5, 23, 13, 5.2)
    R.soft_shade(s, dish, DISH_R, 1, 4, light=(0.3, -1.0))
    for (x, y) in ellipse_set(15.5, 22, 10.5, 3.4):
        s.put(x, y, DISH_R[5] if y <= 21 else DISH_R[4])
    mound = {(x, y) for (x, y) in ellipse_set(15.5, 21, 9.8, 8.6) if y <= 22}
    soft_dome(s, mound, ANKO_R, 13, 16, 9.8, 7.5, lo=0)
    for j, y in enumerate(range(15, 22, 3)):
        for x in range(8 + (j % 2) * 2, 24, 4):
            if (x, y) in mound and (x + 1, y) in mound:
                b = s.get(x, y)
                s.put(x, y, R.step(ANKO_R, b, 1))
                s.put(x + 1, y, R.step(ANKO_R, b, -1))
    for (x, y) in ((11, 14), (12, 13), (13, 13)):
        s.put(x, y, ANKO_R[5])
    stem2(s, line_pts(18, 14, 23, 9), SPOON_R, 3, 1, off=(1, 0))
    for (x, y) in poly_set([(22, 6), (25, 6), (25, 9), (22, 9)]):
        s.put(x, y, SPOON_R[3] if x + y < 30 else SPOON_R[1])
    R.finish_item(s, DISH_R, ANKO_R, SPOON_R)
    return s


def mochi():
    """Refresh: two kirimochi. A plain one in front, soft white with a dusting of starch; behind it a
    toasted one with a browned rim, three crisp grill bars and a puffed bubble swelling out of it."""
    s = Sprite(32)
    back = ellipse_set(20, 14, 8.5, 6.2)
    soft_dome(s, back, MOCHI_R, 20, 14, 8.5, 6.2)
    for (x, y) in back:
        if not all((x + dx, y + dy) in back for dx, dy in N4):
            s.put(x, y, TOAST_R[2] if x + y < 34 else TOAST_R[1])
    for gx in (16, 20, 24):                                  # grill bars, slanted
        for y in range(10, 19):
            x = gx - (y - 10) // 3
            if (x, y) in back and (x, y - 1) in back and (x, y + 1) in back and (x + 1, y) in back:
                s.put(x, y, TOAST_R[1])
                s.put(x + 1, y, TOAST_R[3])
    bub = ellipse_set(22.5, 6.5, 3.2, 2.6)                    # puffed bubble
    soft_dome(s, bub, MOCHI_R, 22.5, 6.5, 3.2, 2.6, lo=2)
    for (x, y) in ((21, 9), (22, 9), (23, 9), (24, 9)):
        s.put(x, y, TOAST_R[3])
    front = ellipse_set(11, 21, 8.8, 6.6)
    soft_dome(s, front, MOCHI_R, 11, 21, 8.8, 6.6)
    for (x, y) in ((7, 18), (11, 17), (14, 20), (8, 22), (5, 20)):   # starch dust
        s.put(x, y, MOCHI_R[5])
    R.finish_item(s, MOCHI_R, TOAST_R)
    return s


def daifuku():
    """Refresh: a whole daifuku, plump and faintly pink, and behind it a cut half standing on its edge
    showing the cross-section: a thin ring of white mochi round a dark grainy anko core."""
    s = Sprite(32)
    cx, cy = 21.0, 12.5
    disc = ellipse_set(cx, cy, 7.0, 6.6)
    R.soft_shade(s, disc, DAIFUKU_R, 3, 5)
    core = ellipse_set(cx + 0.3, cy + 0.3, 5.0, 4.6)
    R.soft_shade(s, core, ANKO_R, 1, 3)
    for j, y in enumerate(range(int(cy - 3), int(cy + 4), 2)):     # bean grains in the paste
        for x in range(int(cx - 4) + (j % 2) * 2, int(cx + 5), 3):
            if (x, y) in core and (x + 1, y) in core:
                b = s.get(x, y)
                s.put(x, y, R.step(ANKO_R, b, 1))
                s.put(x + 1, y, R.step(ANKO_R, b, -1))
    whole = ellipse_set(11, 20, 8.5, 7.4)
    soft_dome(s, whole, DAIFUKU_R, 11, 20, 8.5, 7.4)
    for (x, y) in ((7, 17), (10, 15), (13, 18), (6, 21)):
        s.put(x, y, DAIFUKU_R[5])
    R.finish_item(s, DAIFUKU_R, ANKO_R)
    return s


def bento_box():
    """Refresh: a closed black-lacquer jubako: a softly lit black lid, vermilion sides lit on the left and
    shaded on the right, a gold line round the lid's edge, and a red cord tied across the lid in a bow."""
    s = Sprite(32)
    top, left, right = iso_faces(16, 5, 13, 13, 8)
    R.soft_shade(s, top, LACQ_R, 2, 4)
    R.soft_shade(s, left, VERM_R, 2, 3, light=(0.0, 1.0))
    R.soft_shade(s, right, VERM_R, 0, 1, light=(1.0, 0.0))
    for x in range(3, 30):                                   # the lid's lower edge, gold
        y = int(5 + 13 - abs(x - 16) / 2) + 2
        if (x, y) in left or (x, y) in right:
            s.put(x, y, GOLD_LINE[3] if x < 16 else GOLD_LINE[1])
    for (x, y) in line_pts(6, 13, 21, 6) + line_pts(10, 8, 25, 15):
        if (x, y) in top:
            s.put(x, y, VERM_R[4])
    for (x, y) in line_pts(16, 18, 16, 26):
        s.put(x, y, VERM_R[4])
    for (x, y) in ((14, 10), (15, 9), (17, 9), (18, 10), (16, 10), (15, 11), (17, 11)):   # the bow
        s.put(x, y, VERM_R[4] if y < 10 else VERM_R[3])
    s.put(16, 10, VERM_R[2])
    R.finish_item(s, LACQ_R, VERM_R, GOLD_LINE)
    return s


def bento():
    """Refresh: an open bento from above: a vermilion box rim lit on the top and left, dark lacquer
    dividers, a bed of rice with a red umeboshi, a small onigiri with nori, takuan, a tofu cube and a
    slice of dried persimmon."""
    s = Sprite(32)
    box = {(x, y) for x in range(2, 30) for y in range(7, 28)}
    for (x, y) in box:
        k = 2
        if x == 2 or y == 7:
            k = 4
        elif x == 29 or y == 27:
            k = 0
        elif x == 3 or y == 8:
            k = 3
        elif x == 28 or y == 26:
            k = 1
        s.put(x, y, VERM_R[k])
    for (x, y) in {(x, y) for x in range(4, 28) for y in range(9, 26)}:
        s.put(x, y, LACQ_R[1])
    rice_bed = {(x, y) for x in range(5, 15) for y in range(10, 25)}
    R.soft_shade(s, rice_bed, RICE_R, 2, 4)
    for j, y in enumerate(range(11, 25, 2)):
        for x in range(6 + (j % 2) * 2, 14, 4):
            b = s.get(x, y)
            s.put(x, y, R.step(RICE_R, b, 1))
            s.put(x + 1, y, R.step(RICE_R, b, -1))
    ume = ellipse_set(9.5, 17, 2.2, 2.2)
    soft_dome(s, ume, UME_R, 9.5, 17, 2.2, 2.2)
    oni = poly_set([(21.5, 10), (17, 16), (26, 16)])
    R.soft_shade(s, oni, RICE_R, 2, 4)
    for (x, y) in oni:
        if y >= 14 and 19 <= x <= 24:
            s.put(x, y, NORI_R[1] if x < 23 else NORI_R[0])
    for x in range(16, 28):
        s.put(x, 17, LACQ_R[0])
    for y in range(18, 26):
        s.put(22, y, LACQ_R[0])
    tk = ellipse_set(19.0, 21.5, 2.4, 2.4)
    R.soft_shade(s, tk, TAKUAN_R, 3, 5)
    s.put(19, 21, TAKUAN_R[2])
    cube = {(x, y) for x in range(24, 28) for y in range(19, 23)}
    R.soft_shade(s, cube, TOFU_R, 2, 5)
    hs = ellipse_set(25.5, 24.5, 2.4, 1.3)
    R.soft_shade(s, hs, HOSHI_R, 1, 4)
    R.finish_item(s, VERM_R, LACQ_R)
    return s


def healing_herb():
    """Refresh: a fresh cutting of the healing herb: three silvery-green stems fanning wide from a cord
    tie, paired soft leaves along each, and a pale blue flower head (a lit cluster with a dark centre) at
    each tip."""
    s = Sprite(32)
    tips = ((6, 7), (16, 4), (26, 8))
    for (tx, ty) in tips:
        stem2(s, line_pts(16, 27, tx, ty), STRAW_R, 3, 1, off=(1, 0))
    for (bx, by, ang) in ((12, 18, -165), (11, 14, -120), (20, 18, -15), (21, 14, -60), (16, 15, -150), (16, 11, -30),
                          (14, 22, -170), (18, 22, -10)):
        leaf32(s, bx, by, ang, 6, 2.1, HERB_R)
    for (cx, cy) in tips:
        head = ellipse_set(cx, cy, 2.6, 2.2)
        soft_dome(s, head, HBLUE_R, cx, cy, 2.6, 2.2)
        s.put(cx, cy, HBLUE_R[0])
        s.put(cx - 1, cy - 1, C("eef2ff"))
    for (x, y) in ((14, 25), (15, 25), (16, 25), (17, 25), (18, 25), (14, 26), (18, 26)):
        s.put(x, y, ROPE_R[3] if y == 25 else ROPE_R[1])
    R.finish_item(s, STRAW_R, HERB_R, HBLUE_R, ROPE_R)
    return s


def bandage():
    """Refresh: a rolled cotton bandage lying on its side: the round end faces the viewer with the wound
    layers as a crisp dark spiral round a hollow core, the roll's side runs back to the right in soft
    cylinder bands, and the loose end trails off the bottom of the roll in a wavy ribbon with a frayed tip."""
    s = Sprite(32)
    side = {(x, y) for x in range(12, 23) for y in range(6, 21)}
    for (x, y) in side:
        k = 4 if y < 8 else 3 if y < 14 else 2 if y < 18 else 1
        s.put(x, y, CLOTH_R[k])
    for (x, y) in ellipse_set(22, 13, 3, 7.5):
        if x >= 22:
            s.put(x, y, CLOTH_R[1] if y > 13 else CLOTH_R[2])
    for x in (15, 18):
        for y in range(7, 20):
            if (x, y) in side:
                s.put(x, y, R.step(CLOTH_R, s.get(x, y), -1))
    tail = set()
    for i, (cx, cy) in enumerate(bezier((14, 20), (22, 31), (30, 24), 70)):
        wob = int(round(math.sin(i * 0.25)))
        tail |= {(round(cx), round(cy) + dy + wob) for dy in range(-1, 2)}
    R.soft_shade(s, tail, CLOTH_R, 2, 4, light=(0.4, 1.0))
    for (x, y) in tail:
        if (x, y - 1) not in tail:
            s.put(x, y, CLOTH_R[5])
    for (x, y) in ((30, 22), (31, 24), (30, 26)):
        s.put(x, y, CLOTH_R[3])
    face = ellipse_set(11, 13, 7.2, 7.6)
    R.soft_shade(s, face, CLOTH_R, 3, 5)
    for i in range(240):                                      # the spiral of wound layers
        a = i * 0.11
        r = 1.6 + a * 0.47
        if r > 6.8:
            break
        x, y = int(round(11 + r * math.cos(a))), int(round(13 + r * math.sin(a) * 1.05))
        if (x, y) in face:
            s.put(x, y, CLOTH_R[1])
    for (x, y) in ellipse_set(11, 13, 1.3, 1.4):
        s.put(x, y, CLOTH_R[0])
    R.finish_item(s, CLOTH_R)
    return s


def healing_salve():
    """Refresh: healing salve in a shallow lidded clay pot. A squat, wide pot of warm clay with a lit lip
    and a pale band, its cream glazed lid with a knob sitting pushed back and to the right, so a dab of
    green salve shows under the front edge of the lid."""
    s = Sprite(32)
    rows = rows_hw(18, 27, lambda y: 12.0 - max(0, y - 23) * 1.3)
    vessel(s, rows, POTCLAY_R, base=3)
    for x in range(3, 29):
        if s.has(x, 22) and rows[22][0] < x < rows[22][1]:
            s.put(x, 22, LIDGLAZE_R[3] if x < 20 else LIDGLAZE_R[1])
    for (x, y) in ellipse_set(15.5, 18, 12.0, 3.2):
        s.put(x, y, POTCLAY_R[5] if y <= 17 else POTCLAY_R[4])
    dab = ellipse_set(15.5, 18.3, 10.0, 2.2)
    R.soft_shade(s, dab, SALVE_R, 1, 4, light=(1.0, 0.6))
    lid = {(x, y) for (x, y) in ellipse_set(21.0, 14.0, 8.0, 3.0)}
    rim = {(x, y) for (x, y) in ellipse_set(21.0, 15.0, 8.0, 2.8)} - lid
    for (x, y) in rim | {(x, y + 1) for (x, y) in lid if (x, y + 1) not in lid}:
        s.put(x, y, LIDGLAZE_R[1])
    R.soft_shade(s, lid, LIDGLAZE_R, 2, 4, light=(1.0, 1.2))
    for (x, y) in lid:
        if (x, y - 1) not in lid:
            s.put(x, y, LIDGLAZE_R[4])
    knob = ellipse_set(21.0, 11.5, 2.0, 1.5)
    soft_dome(s, knob, LIDGLAZE_R, 21.0, 11.5, 2.0, 1.5)
    for (x, y) in ((7, 17), (8, 17), (9, 18), (8, 16), (9, 16), (10, 17)):
        s.put(x, y, SALVE_R[4] if y < 17 else SALVE_R[3])
    R.finish_item(s, POTCLAY_R, LIDGLAZE_R, SALVE_R)
    return s


def antidote():
    """Refresh: antidote in a slim stoppered vial standing upright: a tall glass tube with a lit left wall
    and a glint, pale-violet liquid up to a bright surface line, a white paper label band wrapped round its
    middle with a violet stripe, and a cork stopper tied down with red string."""
    s = Sprite(32)
    tube = vessel(s, rows_hw(8, 28, lambda y: 4.5 if y < 27 else 3.5), FLASK_R, base=2, light=0.25)
    liq = {(x, y) for (x, y) in tube if y >= 13 and 12 <= x <= 19}
    for (x, y) in liq:
        c = s.get(x, y)
        s.put(x, y, VIOLET_R[max(0, min(4, FLASK_R.index(c) if c in FLASK_R else 2))])
    for x in range(12, 20):
        s.put(x, 13, VIOLET_R[4])
    for y in range(9, 27):
        s.put(12, y, FLASK_R[4] if y < 13 else VIOLET_R[4])
    for y in (10, 11, 15, 16):
        s.put(13, y, C("ffffff"))
    for (x, y) in ((11, 7), (20, 7)):
        s.put(x, y, FLASK_R[4])
    for x in range(11, 21):
        s.put(x, 7, FLASK_R[4] if x < 17 else FLASK_R[2])
    label = {(x, y) for x in range(11, 21) for y in range(17, 23)}
    R.soft_shade(s, label, PAPER_R, 2, 4, light=(1.0, 0.0))
    for x in range(11, 21):
        s.put(x, 19, VIOLET_R[1] if x < 18 else VIOLET_R[0])
    cork = {(x, y) for x in range(12, 20) for y in range(2, 7)}
    R.soft_shade(s, cork, CORKL_R, 0, 3)
    for x in range(12, 20):
        s.put(x, 5, CORD_R[2] if x < 17 else CORD_R[1])
    for (x, y) in ((20, 5), (21, 6), (21, 7)):
        s.put(x, y, CORD_R[2])
    R.finish_item(s, FLASK_R, VIOLET_R, CORKL_R, PAPER_R, CORD_R)
    return s


def flower_mark(s, cx, cy):
    """A tiny five-petalled blue flower (a plain flower drawn for the mod)."""
    for (dx, dy) in ((0, -2), (2, -1), (1, 1), (-1, 1), (-2, -1)):
        s.put(cx + dx, cy + dy, FLOWER_R[2])
    s.put(cx, cy, C("f0f4ff"))
    s.put(cx + 1, cy - 1, FLOWER_R[0])
    s.put(cx - 2, cy - 1, FLOWER_R[3])


def kaido_field_kit():
    """Refresh: the Kaido field kit, seen from the front: a white lacquered medicine box with a separate lid
    (lit top edge, a shadow line under its overhang), a dark green band round the body, brass corner
    fittings, Squad Four's lily mark on a green roundel in the middle, and a leather carrying strap arching
    over the top."""
    s = Sprite(32)
    rope_path(s, bezier((6, 12), (16, -6), (26, 12), 70), LEATHER_R)
    body = {(x, y) for x in range(4, 28) for y in range(13, 29)}
    R.soft_shade(s, body, KIT_R, 2, 4)
    R.shade_edge(s, body, KIT_R)
    for x in range(4, 28):
        for y in (24, 25):
            s.put(x, y, KGREEN_R[2] if x < 22 else KGREEN_R[1])
    lid = {(x, y) for x in range(3, 29) for y in range(9, 14)}
    R.soft_shade(s, lid, KIT_R, 3, 5, light=(0.3, 1.0))
    for x in range(3, 29):
        s.put(x, 9, KIT_R[5])
        s.put(x, 13, KIT_R[1])
    for (x, y) in ((4, 14), (5, 14), (4, 15), (26, 14), (27, 14), (27, 15), (4, 27), (4, 28), (5, 28), (27, 27), (26, 28),
                   (27, 28)):
        s.put(x, y, BRASS_R[3] if x < 16 else BRASS_R[1])
    for (x, y) in ((6, 12), (6, 11), (26, 12), (26, 11)):
        s.put(x, y, BRASS_R[2])
    lily_mark(s, 16, 19)
    R.finish_item(s, KIT_R, KGREEN_R, BRASS_R, LEATHER_R, LILYG_R)
    return s


def squad_four_satchel():
    """Refresh: the Squad Four satchel, a soft flap bag: a rounded cream canvas bag hanging from a strap that
    runs up and off to the left, a big round-bottomed brown leather flap with a stitched edge and a brass
    stud, and a white squad patch sewn on the flap with the numeral four in black."""
    s = Sprite(32)
    for (x, y) in line_pts(8, 11, 2, 1):
        s.put(x, y, LEATHER_R[3])
        s.put(x + 1, y, LEATHER_R[1])
    for (x, y) in ((25, 10), (26, 10), (26, 11), (27, 11), (27, 12)):
        s.put(x, y, BRASS_R[2])
    bag = set()
    for y in range(11, 30):
        hw = 12.5 - max(0, y - 23) ** 1.5 * 0.9
        bag |= {(x, y) for x in range(int(round(15.5 - hw)), int(round(15.5 + hw)) + 1)}
    R.soft_shade(s, bag, CANVAS_R, 1, 4)
    R.shade_edge(s, bag, CANVAS_R)
    flap = set()
    for y in range(10, 24):
        hw = 12.0 if y < 18 else 12.0 * max(0.0, 1 - ((y - 17) / 6.5) ** 2) ** 0.5
        flap |= {(x, y) for x in range(int(round(15.5 - hw)), int(round(15.5 + hw)) + 1)}
    R.soft_shade(s, flap, LEATHER_R, 1, 3)
    for (x, y) in flap:
        if (x, y - 1) not in flap:
            s.put(x, y, LEATHER_R[4])
        elif not all((x + dx, y + dy) in flap for dx, dy in N4):
            s.put(x, y, LEATHER_R[0])
    for (x, y) in flap:                                       # stitching one pixel inside the edge
        inner_edge = all((x + dx, y + dy) in flap for dx, dy in N4) and not all(
            (x + dx, y + dy) in flap for dx, dy in ((2, 0), (-2, 0), (0, 2)))
        if inner_edge and (x + y) % 2 == 0 and y > 11:
            s.put(x, y, CANVAS_R[3])
    patch = {(x, y) for x in range(11, 21) for y in range(12, 20)}
    R.soft_shade(s, patch, PAPER_R, 3, 4)
    for (x, y) in patch:
        if (x + 1, y) not in patch or (x, y + 1) not in patch:
            s.put(x, y, PAPER_R[1])
    four = ["########", "#..#.#.#", "#..#.#.#", "#.#...##", "##.....#", "########"]
    for j, row in enumerate(four):
        for i, ch in enumerate(row):
            if ch == "#":
                s.put(12 + i, 13 + j, C("1c1a22"))
    for (x, y) in ((15, 22), (16, 22), (15, 23), (16, 23)):
        s.put(x, y, BRASS_R[3] if (x, y) == (15, 22) else BRASS_R[1])
    R.finish_item(s, CANVAS_R, LEATHER_R, PAPER_R, BRASS_R)
    return s


def drying_rack_item():
    """Refresh: the drying rack. Two bamboo posts with node rings and a cross bar lashed on top, a low
    rail, and hanging from cords a dried persimmon, a daikon and another persimmon."""
    s = Sprite(32)
    for x0 in (3, 27):
        post = {(x, y) for x in (x0, x0 + 1) for y in range(3, 31)}
        for (x, y) in post:
            s.put(x, y, BAMBOO_R[3] if x == x0 else BAMBOO_R[1])
        for y in (11, 20):
            s.put(x0, y, BAMBOO_R[0])
            s.put(x0 + 1, y, BAMBOO_R[0])
            s.put(x0, y + 1, BAMBOO_R[4])
    for x in range(2, 30):
        s.put(x, 5, BAMBOO_R[4])
        s.put(x, 6, BAMBOO_R[2])
        s.put(x, 27, BAMBOO_R[3])
        s.put(x, 28, BAMBOO_R[1])
    for x0 in (3, 27):
        for (x, y) in ((x0 - 1, 4), (x0 + 2, 4), (x0 - 1, 7), (x0 + 2, 7)):
            s.put(x, y, ROPE_R[1])
    for cx in (9, 16, 23):
        for y in range(7, 11):
            s.put(cx, y, TWINE_R[2])
    for cx in (9, 23):
        b = ellipse_set(cx, 15, 3.6, 4.2)
        soft_dome(s, b, HOSHI_R, cx, 15, 3.6, 4.2)
        s.put(cx, 11, CALYX_R[0])
        s.put(cx - 1, 13, BLOOM[1])
    rad = set()
    for y in range(11, 25):
        w = 2 if y < 18 else 1 if y < 22 else 0
        rad |= {(x, y) for x in range(16 - w, 16 + w + 1)}
    R.soft_shade(s, rad, DRYD_R, 1, 4, light=(1.0, 0.2))
    R.finish_item(s, BAMBOO_R, HOSHI_R, DRYD_R, TWINE_R, ROPE_R)
    return s


# --------------------------------------------------------------------------- Moon Lily goods (section 21.1)


def crescent(s, cx, cy, r, c):
    """A small crescent moon: a disc with an offset disc cut out (opening to the upper right)."""
    for (x, y) in ellipse_set(cx, cy, r, r):
        if ((x - cx - r * 0.55) ** 2 + (y - cy + r * 0.35) ** 2) > (r * 0.85) ** 2:
            s.put(x, y, c)


def moon_salve():
    """Refresh: moon salve. A squat round indigo pot (no lid) brimming with pale moonlit salve heaped in a
    soft dome above the rim, a white moon lily petal laid on top, a silver crescent on the pot's side and
    two sparkles."""
    s = Sprite(32)
    pot = ellipse_set(16, 22, 11, 6.5)
    soft_dome(s, pot, MOONPOT_R, 14, 20, 11, 6.5)
    for (x, y) in ellipse_set(16, 17, 11, 3.2):
        s.put(x, y, MOONPOT_R[5] if y <= 16 else MOONPOT_R[4])
    heap = {(x, y) for (x, y) in ellipse_set(16, 17, 9.2, 5.4) if y <= 17}
    soft_dome(s, heap, MOONSALVE_R, 14, 15, 9.2, 5.4)
    for (x, y) in ((18, 13), (19, 13), (20, 13), (19, 14), (20, 14), (21, 14), (22, 15)):
        s.put(x, y, PETAL_R[3] if y == 13 else PETAL_R[2])
    crescent(s, 15, 23, 2.6, C("dce2ee"))
    R.finish_item(s, MOONPOT_R, MOONSALVE_R, PETAL_R)
    sparkle(s, 6, 9)
    sparkle(s, 26, 7)
    return s


def lunar_tea():
    """Refresh: lunar tea in a moon-viewing cup: a wide, shallow indigo dish on a tall stem foot (unlike
    every other cup), brimming with pale silver tea, a white moon lily petal floating on it, a silver
    crescent on the bowl, and three sparkles."""
    s = Sprite(32)
    bowl = rows_hw(13, 18, lambda y: 13.0 - (y - 13) ** 1.6 * 0.7)
    vessel(s, bowl, INDIGO_R, base=3)
    stem = rows_hw(19, 24, lambda y: 1.6)
    vessel(s, stem, INDIGO_R, base=2, low=0)
    foot = rows_hw(25, 27, lambda y: 3.0 + (y - 25) * 1.6)
    vessel(s, foot, INDIGO_R, base=3)
    for (x, y) in ellipse_set(15.5, 13, 13.0, 3.0):
        s.put(x, y, INDIGO_R[5] if y <= 12 else INDIGO_R[4])
    tea = ellipse_set(15.5, 13.2, 11.0, 2.0)
    R.soft_shade(s, tea, MOON_R, 1, 4, light=(1.0, 0.5))
    for (x, y) in ((18, 12), (19, 12), (20, 13), (19, 13), (21, 13)):
        s.put(x, y, PETAL_R[3] if y == 12 else PETAL_R[2])
    for (x, y) in ((12, 15), (11, 16), (11, 17), (12, 18), (13, 16)):
        s.put(x, y, C("dce4f2") if x < 13 else INDIGO_R[1])
    R.finish_item(s, INDIGO_R, MOON_R, PETAL_R)
    sparkle(s, 6, 7)
    sparkle(s, 25, 5)
    s.put(16, 4, C("ffffff"))
    return s


NEW_ITEMS = {
    "persimmon": persimmon,
    "dried_persimmon": dried_persimmon,
    "tea_leaves": tea_leaves,
    "dried_tea": dried_tea,
    "green_tea": green_tea,
    "daikon": daikon,
    "dried_daikon": dried_daikon,
    "takuan": takuan,
    "azuki_beans": azuki_beans,
    "soybeans": soybeans,
    "tofu": tofu,
    "miso_soup": miso_soup,
    "anko": anko,
    "mochi": mochi,
    "daifuku": daifuku,
    "bento_box": bento_box,
    "bento": bento,
    "drying_rack": drying_rack_item,
    "healing_herb": healing_herb,
    "bandage": bandage,
    "healing_salve": healing_salve,
    "antidote": antidote,
    "kaido_field_kit": kaido_field_kit,
    "squad_four_satchel": squad_four_satchel,
    "moon_salve": moon_salve,
    "lunar_tea": lunar_tea,
}


# --------------------------------------------------------------------------- 16x16 crop stages and blocks


def daikon_stage(n):
    """Refresh: 0 two round seed leaves on a short stalk; 1 a small rosette of four leaves; 2 big rough
    leaves (notched edges) with the white shoulder of the root just showing; 3 a full head of leaves over a
    thick white root standing out of the soil, its green shoulder lit."""
    s = Sprite(16)
    if n == 0:
        stalk16(s, 8, 15, 12, DLEAF_R)
        for (cx, cy) in ((6, 11), (10, 11)):
            soft_dome(s, ellipse_set(cx, cy, 1.8, 1.3), DLEAF_R, cx, cy, 1.8, 1.3, lo=2, edge=False)
        return s
    base = 15
    if n >= 2:
        root_h = 2 if n == 2 else 5
        root = {(x, y) for x in range(6, 11) for y in range(16 - root_h, 16)}
        R.soft_shade(s, root, RADISH_R, 2, 5, light=(1.0, 0.1))
        for x in range(6, 11):
            s.put(x, 16 - root_h, SHOULDER_R[3] if x < 9 else SHOULDER_R[2])
        base = 16 - root_h
    size = [0, 5.0, 7.5, 9.0][n]
    angs = [-160, -120, -60, -20] if n == 1 else [-170, -140, -110, -70, -40, -10]
    for ang in angs:
        shape = leaf16(s, 8, base, ang, size * (0.85 if abs(ang + 90) < 25 else 1.0), 1.7 if n == 1 else 2.3, DLEAF_R)
        if n >= 2:
            for (x, y) in sorted(shape):
                if (x * 2 + y * 3) % 5 == 0 and not all((x + dx, y + dy) in shape for dx, dy in N4):
                    s.put(x, y, None)
    return s


def bean_plant(n, kind):
    """Six-stage legume (refresh). 0 a seedling with two round seed leaves; 1 its first true leaves on a
    taller stalk (azuki a three-leaf, soybean a pair of simple leaves); 2 a branching bush, a Y of stems
    each ending in a leaf group; 3 in flower at the leaf joints (azuki yellow, soybean small purple);
    4 green pods hanging under the leaves (azuki long, thin and curved, soybean short, fat and fuzzy);
    5 ripe pods on a yellowing plant that has dropped its lower leaves (azuki near-black, soybean tan)."""
    s = Sprite(16)
    azuki = kind == "azuki"
    g = RIPE_LEAF if n == 5 else CROP_G
    if n == 0:
        stalk16(s, 8, 15, 11, g)
        for (cx, cy) in ((6, 10), (10, 10)):
            soft_dome(s, ellipse_set(cx, cy, 1.7, 1.2), sr("b8c060", 4, spread=0.3), cx, cy, 1.7, 1.2, lo=1, edge=False)
        return s
    if n == 1:
        stalk16(s, 8, 15, 8, g)
        if azuki:
            trifoliate(s, 8, 8, 1.0, g)
        else:
            leaf16(s, 8, 8, -150, 4.4, 2.0, g, power=0.6)
            leaf16(s, 8, 8, -30, 4.4, 2.0, g, power=0.6)
        return s
    stalk16(s, 8, 15, 4, g)
    for (pts) in (line_pts(8, 11, 3, 6), line_pts(8, 11, 13, 6), line_pts(8, 13, 4, 11), line_pts(8, 13, 12, 11)):
        for (x, y) in pts:
            s.put(x, y, g[2])
    tips = [(3, 6, 0.95), (13, 6, 0.95), (8, 4, 1.05)]
    low = [(4, 11, 0.8), (12, 11, 0.8)]
    groups = tips + (low if n < 5 else [])
    for (x, y, sc) in groups:
        trifoliate(s, x, y, sc, g)
    if n == 3:
        fl = AZUKI_FL if azuki else SOY_FL
        for (x, y) in ((5, 8), (11, 8), (8, 9), (6, 12), (10, 12)):
            s.put(x, y, fl[2])
            s.put(x + 1, y, fl[1])
            s.put(x, y + 1, fl[0])
    if n >= 4:
        if azuki:
            pc = AZUKI_GPOD if n == 4 else AZUKI_POD
            for (x, y) in ((4, 8), (6, 9), (10, 9), (12, 8), (7, 12), (10, 12)):
                for k in range(5):
                    px = x + (1 if k >= 3 else 0)
                    s.put(px, y + k, pc[3] if k == 0 else pc[2] if k < 4 else pc[1])
                    if k in (1, 2):
                        s.put(px + 1, y + k, pc[0])
        else:
            pc = SOY_GPOD if n == 4 else SOY_RPOD
            for (x, y) in ((3, 8), (6, 9), (10, 9), (12, 8), (6, 12), (10, 12)):
                for k in range(3):
                    s.put(x, y + k, pc[3] if k == 0 else pc[2])
                    s.put(x + 1, y + k, pc[1])
                s.put(x - 1, y + 1, pc[3])
                s.put(x + 2, y + 1, pc[0])
    return s


def azuki_stage(n):
    """Azuki: yellow flowers; long thin pods, green then near-black when ripe."""
    return bean_plant(n, "azuki")


def soybean_stage(n):
    """Soybean: small purple flowers; short fat fuzzy pods, green then tan on a yellowing plant."""
    return bean_plant(n, "soy")


def healing_herb_stage(n):
    """Refresh: 0 a seedling with two leaves; 1 a low silvery rosette; 2 three tall stems with paired
    leaves and pale green buds; 3 in flower, each stem crowned with a pale blue flower head."""
    s = Sprite(16)
    g = HHERB_R
    if n == 0:
        stalk16(s, 8, 15, 12, g)
        leaf16(s, 8, 13, -140, 3, 1.3, g)
        leaf16(s, 8, 12, -40, 3, 1.3, g)
        return s
    for ang in (-170, -130, -50, -10):
        leaf16(s, 8, 15, ang, 4.5 if n == 1 else 5.5, 1.8, g)
    if n >= 2:
        for x, h in ((4, 10), (8, 13), (12, 11)):
            stalk16(s, x, 14, 16 - h, g)
            top = 16 - h
            leaf16(s, x, top + 5, -150, 2.6, 1.1, g)
            leaf16(s, x, top + 4, -30, 2.6, 1.1, g)
            if n == 2:
                s.put(x, top - 1, BUD_R[3])
                s.put(x, top, BUD_R[2])
                s.put(x + 1, top, BUD_R[1])
            else:
                for (dx, dy) in ((0, -2), (-1, -1), (0, -1), (1, -1), (-1, 0), (0, 0), (1, 0)):
                    k = 3 if dx + dy <= -2 else 2 if dx + dy <= -1 else 1
                    s.put(x + dx, top + dy, HBLUE_R[k])
                s.put(x, top - 1, C("f4f0c0"))
    return s


def tea_bush_stage(n):
    """Refresh: 0 a rooted cutting, three leaves on a twig; 1 a small round young bush; 2 a full bush
    clipped flat on top, built of soft leaf clumps (dark behind, lit in front) with gaps; 3 the same bush
    in flush, bright new shoots standing up all over its top."""
    s = Sprite(16)
    if n == 0:
        stalk16(s, 8, 15, 8, TRUNK_R)
        leaf16(s, 8, 10, -145, 4, 1.6, TEAB_R)
        leaf16(s, 8, 9, -35, 4, 1.6, TEAB_R)
        leaf16(s, 8, 12, -175, 3.5, 1.3, TEAB_R)
        return s
    for x in (7, 9):
        stalk16(s, x, 15, 11, TRUNK_R)
    if n == 1:
        cl = [((5, 10), 2.4, 1, 3), ((10, 10), 2.4, 1, 3), ((7.5, 7.5), 2.6, 2, 4), ((7.5, 11), 2.2, 2, 4)]
    else:
        cl = [((3, 9), 2.6, 0, 2), ((12.5, 9), 2.6, 0, 2), ((7.5, 8), 3.0, 0, 2),
              ((4.5, 6), 2.6, 2, 4), ((10.5, 6), 2.6, 2, 4), ((7.5, 5), 2.4, 3, 5),
              ((2, 11), 2.0, 1, 3), ((13.5, 11), 2.0, 1, 3), ((7.5, 11), 2.6, 1, 3)]
    for ((cx, cy), r, lo, hi) in cl:
        clump16(s, cx, cy, r, TEAB_R, lo, hi)
    if n >= 2:
        for x in range(0, 16):                                # clipped flat top
            for y in range(0, 4):
                s.put(x, y, None)
        for (x, y) in ((5, 9), (10, 7), (3, 12), (12, 12)):
            s.put(x, y, None)                                 # gaps between the leaves
    if n == 3:
        for (x, y) in ((2, 4), (5, 3), (8, 3), (11, 3), (14, 5), (7, 6), (12, 7)):
            s.put(x, y, FLUSH_R[3])
            s.put(x, y + 1, FLUSH_R[2])
            s.put(x + 1, y, FLUSH_R[1])
            s.put(x, y - 1, FLUSH_R[3])
    return s


def persimmon_sapling():
    """Refresh: a slender sapling: a brown stem lit on its left with two side twigs, and three broad glossy
    persimmon leaves with pale midribs."""
    s = Sprite(16)
    for y in range(5, 16):
        s.put(8, y, TWIG_R[2] if y % 3 else TWIG_R[1])
    s.put(7, 11, TWIG_R[2])
    s.put(9, 8, TWIG_R[1])
    for (bx, by, ang, ln, w) in ((7, 11, -160, 5.8, 2.3), (9, 8, -20, 5.8, 2.3), (8, 5, -95, 5.2, 2.1)):
        shape = leaf16(s, bx, by, ang, ln, w, SAP_R)
        a = math.radians(ang)
        for i in range(1, int(ln)):
            p = (round(bx + math.cos(a) * i), round(by + math.sin(a) * i))
            if p in shape:
                s.put(*p, SAP_R[4])
    return s


def persimmon_leaves_stage(n):
    """Refresh: persimmon leaves (a cutout leaf block that tiles): broad glossy leaf clumps with depth,
    dark clumps behind and lit ones in front, with see-through gaps. 0 leaves only; 1 creamy four-petal
    blossoms with a yellow heart; 2 small hard green fruit; 3 ripe orange kaki with dark calyces."""
    t = R.leaf_clumps(PLEAF_R, 31, [
        ([(2, 3), (10, 2), (6, 10), (14, 10), (1, 14)], 2.5, (0, 2)),
        ([(6, 5), (13, 6), (2, 9), (10, 14)], 2.1, (2, 4)),
        ([(4, 7), (12, 10), (8, 1)], 1.3, (3, 5)),
    ], points=4)
    spots = ((3, 2), (11, 4), (6, 8), (13, 11), (2, 12), (9, 14))
    for (x, y) in spots:
        if n == 1:
            for (dx, dy) in N4:
                t.put(x + dx, y + dy, BLOSSOM_R[3] if dx + dy < 0 else BLOSSOM_R[2])
            t.put(x, y, C("e2b840"))
        elif n == 2:
            for (dx, dy) in ((-1, 0), (-1, 1), (2, 0), (2, 1), (0, 2), (1, 2), (0, -1), (1, -1)):
                t.put(x + dx, y + dy, PLEAF_R[0])
            for (dx, dy) in ((0, 0), (1, 0), (0, 1), (1, 1)):
                t.put(x + dx, y + dy, UNRIPE_R[3] if (dx, dy) == (0, 0) else UNRIPE_R[1] if (dx, dy) == (1, 1) else UNRIPE_R[2])
        elif n == 3:
            fruit = {(x + dx, y + dy) for dy in range(-1, 3) for dx in range(-1, 3)
                     if (dx, dy) not in ((-1, -1), (2, -1), (-1, 2), (2, 2))}
            for (px, py) in fruit:
                dx, dy = px - x, py - y
                k = 5 if (dx, dy) in ((0, -1), (-1, 0), (0, 0)) else 1 if (dx, dy) in ((2, 1), (1, 2), (1, 1)) else 3
                t.put(px, py, PERSIMMON_R[k])
            t.put(x, y - 2, CALYX_R[1])
            t.put(x + 1, y - 2, CALYX_R[0])
    return t


def drying_rack_wood():
    """Refresh: pale weathered bamboo: four culms side by side, each lit on its left and shaded on its
    right, with node rings (a dark line over a lit lip) at staggered heights."""
    t = R.Tile(16)
    for x in range(16):
        k = (3, 4, 2, 1)[x % 4]
        for y in range(16):
            t.put(x, y, BAMBOO_R[k])
    for c in range(4):
        ny = (4, 11, 7, 14)[c]
        for x in range(c * 4, c * 4 + 4):
            t.put(x, ny, BAMBOO_R[0])
            t.put(x, ny + 1, BAMBOO_R[4])
    return t


def drying_rack_rope():
    """Refresh: twisted straw cord: crisp diagonal twist bands two pixels wide (lit, face, shade, a dark
    seam) repeating every eight pixels."""
    t = R.Tile(16)
    for y in range(16):
        for x in range(16):
            t.put(x, y, ROPE_R[(3, 2, 1, 0)[((x + y) // 2) % 4]])
    return t


NEW_BLOCKS = {"persimmon_sapling": persimmon_sapling, "drying_rack_wood": drying_rack_wood, "drying_rack_rope": drying_rack_rope}
CROP_STAGES = [
    ("persimmon_leaves", 4, persimmon_leaves_stage),
    ("tea_bush", 4, tea_bush_stage),
    ("daikon", 4, daikon_stage),
    ("azuki", 6, azuki_stage),
    ("soybean", 6, soybean_stage),
    ("healing_herb", 4, healing_herb_stage),
]
for _name, _count, _fn in CROP_STAGES:
    for _n in range(_count):
        NEW_BLOCKS[f"{_name}_stage{_n}"] = (lambda f, k: (lambda: f(k)))(_fn, _n)


def crops_sheet(out, scale=10):
    """One labelled row per crop: every growth stage left to right on inventory grey, a soil strip under plants."""
    cell = 16 * scale + 12
    label_w = 150
    cols = max(c for _, c, _ in CROP_STAGES)
    row_h = cell + 22
    sheet = Image.new("RGBA", (label_w + cell * cols, row_h * len(CROP_STAGES)), (139, 139, 139, 255))
    draw = ImageDraw.Draw(sheet)
    for r, (name, count, fn) in enumerate(CROP_STAGES):
        oy = r * row_h
        draw.text((8, oy + cell // 2), name, fill=(0, 0, 0, 255))
        for n in range(count):
            im = fn(n).image().resize((16 * scale, 16 * scale), Image.NEAREST)
            ox = label_w + n * cell + 6
            if name != "persimmon_leaves":
                draw.rectangle([ox, oy + 6 + 16 * scale - 4, ox + 16 * scale - 1, oy + 6 + 16 * scale + 4], fill=(96, 64, 40, 255))
            sheet.alpha_composite(im, (ox, oy + 6))
            draw.text((ox, oy + 16 * scale + 10), f"stage {n}", fill=(0, 0, 0, 255))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sheet.save(out)


ITEMS.update(NEW_ITEMS)
BLOCKS.update(NEW_BLOCKS)


# =========================================================================== worn layer (64x32)


# =========================================================================== output

def labelled_sheet(entries, out, scale=8, cols=6):
    """entries: (label, image). Nearest-neighbour upscale on inventory grey, label under each."""
    cell_w = 32 * scale + 16
    cell_h = 32 * scale + 34
    rows = (len(entries) + cols - 1) // cols
    sheet = Image.new("RGBA", (cell_w * cols, cell_h * rows), (139, 139, 139, 255))
    draw = ImageDraw.Draw(sheet)
    for k, (label, im) in enumerate(entries):
        sc = (32 * scale) // im.width if im.width <= 32 else scale // 2
        big = im.resize((im.width * sc, im.height * sc), Image.NEAREST)
        ox = (k % cols) * cell_w + 8 + (32 * scale - big.width) // 2
        oy = (k // cols) * cell_h + 6 + (32 * scale - big.height) // 2
        sheet.alpha_composite(big, (ox, oy))
        draw.text(((k % cols) * cell_w + 10, (k // cols) * cell_h + 32 * scale + 12), label, fill=(0, 0, 0, 255))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sheet.save(out)


def main():
    entries = []
    for name, fn in ITEMS.items():
        spr = fn()
        spr.save(os.path.join(ITEM_DIR, name + ".png"))
        entries.append((name, spr.image()))
    for name, fn in BLOCKS.items():
        spr = fn()
        spr.save(os.path.join(BLOCK_DIR, name + ".png"))
        entries.append(("block/" + name, spr.image()))
    layer, _ = garments.save_set("menos_cloak")
    entries.append(("worn/menos_cloak", layer.image()))
    labelled_sheet(entries, os.path.join(PREVIEW_DIR, "goods.png"))
    crops_sheet(os.path.join(PREVIEW_DIR, "crops.png"))
    print("goods textures:", len(entries))


if __name__ == "__main__":
    main()
