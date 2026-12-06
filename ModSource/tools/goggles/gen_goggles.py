"""Reiatsu Goggles (bleachmod:reiatsu_goggles, Design/MobAttacks.md section 6): worn model, textures, icon, preview.

Usage:  python ModSource/tools/goggles/gen_goggles.py

Writes (deterministic: same input, same files):
  src/main/resources/assets/bleachmod/geckolib/models/armor/reiatsu_goggles.geo.json   worn model (GeckoLib armour)
  src/main/resources/assets/bleachmod/textures/armor/reiatsu_goggles.png              its texture (64 x 64 declared,
                                                                                       drawn 4x: 8 pixels a block unit)
  src/main/resources/assets/bleachmod/textures/item/reiatsu_goggles.png               the 32 x 32 icon
  src/main/resources/assets/bleachmod/textures/entity/equipment/humanoid/reiatsu_goggles.png
                                    vanilla layer of the equipment asset; never drawn while GeckoLib draws the model,
                                    kept so the asset is valid on its own
  src/main/resources/assets/bleachmod/equipment/reiatsu_goggles.json
  src/main/resources/assets/bleachmod/items/reiatsu_goggles.json, models/item/reiatsu_goggles.json
  Design/sheets/reiatsu_goggles.png    the icon enlarged, the model worn (front, side, three-quarter), the HUD mock

Look: round twin lenses in a brass frame on a dark leather strap, teal glass; an original design in the style of
Urahara's shop gadgets. Hard-edged pixel art: flat tones with dark seams, no soft gradients.

Spaces. The file is GeckoLib / Bedrock space: y up, the head's pivot at (0, 24, 0), the head box x -4..4, y 24..32,
z -4..4; +x = the wearer's left, front = -z. Face textures, seen from outside: north (front) runs -x -> +x, south
+x -> -x, west (+x side) front -> back, east back -> front (same conventions as tools/models/armor/geo_armor.py).
The up and down faces are painted symmetric, so their orientation does not matter.
"""
import json
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
MODSRC = os.path.normpath(os.path.join(HERE, "..", ".."))
PROJECT = os.path.normpath(os.path.join(MODSRC, ".."))
ASSETS = os.path.join(MODSRC, "src", "main", "resources", "assets", "bleachmod")
ITEM = "reiatsu_goggles"

GEO_OUT = os.path.join(ASSETS, "geckolib", "models", "armor", ITEM + ".geo.json")
TEX_OUT = os.path.join(ASSETS, "textures", "armor", ITEM + ".png")
ICON_OUT = os.path.join(ASSETS, "textures", "item", ITEM + ".png")
LAYER_OUT = os.path.join(ASSETS, "textures", "entity", "equipment", "humanoid", ITEM + ".png")
EQUIP_OUT = os.path.join(ASSETS, "equipment", ITEM + ".json")
ITEMDEF_OUT = os.path.join(ASSETS, "items", ITEM + ".json")
MODEL_OUT = os.path.join(ASSETS, "models", "item", ITEM + ".json")
SHEET_OUT = os.path.join(PROJECT, "Design", "sheets", ITEM + ".png")

TEX_W = 64           # declared texture size (texels)
DENSITY = 2          # declared texels per block unit
SCALE = 4            # pixels drawn per declared texel
PXU = DENSITY * SCALE  # pixels per block unit (8)


def rgb(h):
    return ((h >> 16) & 255, (h >> 8) & 255, h & 255, 255)


CLEAR = (0, 0, 0, 0)
# brass frame
BR_HI, BR_MID, BR_DARK, BR_LINE = rgb(0xF4D47C), rgb(0xC99E3C), rgb(0x8A6320), rgb(0x3E2A0C)
RIVET_HI, RIVET_LO = rgb(0xFFF4C4), rgb(0x5A3E12)
# bronze cup behind the lens
CUP_A, CUP_B, CUP_LINE = rgb(0x6E4C22), rgb(0x4C3316), rgb(0x24180A)
# leather strap
LE_A, LE_B, LE_C, LE_LINE, STITCH = rgb(0x3C2B22), rgb(0x2F2119), rgb(0x47342A), rgb(0x150D09), rgb(0x9A8660)
# teal glass
GL_DEEP, GL_EDGE, GL_MID, GL_LIGHT, GL_GLINT = rgb(0x0A4446), rgb(0x0F6866), rgb(0x1FA8A0), rgb(0x55E6D4), rgb(0xE2FFF8)


# ============================================================================================ the model (block units)
class Cube:
    def __init__(self, name, lo, hi, paint):
        self.name = name
        self.lo = tuple(float(v) for v in lo)
        self.hi = tuple(float(v) for v in hi)
        self.paint = paint      # paint(face, w_px, h_px) -> RGBA array (h, w, 4)
        self.uv = {}

    @property
    def size(self):
        return tuple(h - l for l, h in zip(self.lo, self.hi))


def face_dims(cube, face):
    """(width, height) of a face in block units, as seen on the texture."""
    sx, sy, sz = cube.size
    return {"north": (sx, sy), "south": (sx, sy), "east": (sz, sy), "west": (sz, sy),
            "up": (sx, sz), "down": (sx, sz)}[face]


FACES = ("north", "south", "east", "west", "up", "down")

# ---- painters ------------------------------------------------------------------------------------------------


def blank(w, h, color=CLEAR):
    a = np.zeros((h, w, 4), np.uint8)
    a[:, :] = color
    return a


def disc_mask(w, h, inset=0.0):
    """Which pixels of a w x h face fall inside the inscribed circle (corner pixels cut)."""
    cx, cy = w / 2.0, h / 2.0
    r = min(w, h) / 2.0 - inset
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.hypot(xx + 0.5 - cx, yy + 0.5 - cy)
    return d <= r, d


def lens_front(w, h):
    """The lens seen head on: dark rim line, banded brass ring with four rivets, inner seam, teal glass with a
    reticle ring and a hard glint at the upper left (light from the upper left)."""
    a = blank(w, h)
    inside, d = disc_mask(w, h)
    r = min(w, h) / 2.0
    yy, xx = np.mgrid[0:h, 0:w]
    dx = xx + 0.5 - w / 2.0
    dy = yy + 0.5 - h / 2.0
    lit = (-dx - dy) / np.maximum(d, 1e-6) / math.sqrt(2)     # +1 facing the upper-left light
    ring_in = r - 4.0
    glass_r = ring_in - 1.0
    for y in range(h):
        for x in range(w):
            if not inside[y, x]:
                continue
            dd = d[y, x]
            if dd > r - 1.0:
                a[y, x] = BR_LINE
            elif dd > ring_in:
                L = lit[y, x]
                a[y, x] = BR_HI if L > 0.45 else BR_DARK if L < -0.45 else BR_MID
                if r - 2.0 < dd <= r - 1.0 and L > 0.45:
                    a[y, x] = BR_HI
            elif dd > glass_r:
                a[y, x] = BR_LINE
            else:
                L = lit[y, x]
                if dd > glass_r - 1.5:
                    a[y, x] = GL_DEEP if L < 0 else GL_EDGE
                elif L < -0.35 and dd > glass_r * 0.45:
                    a[y, x] = GL_EDGE
                else:
                    a[y, x] = GL_MID
                if abs(dd - glass_r * 0.45) < 0.5:              # the reticle ring etched in the glass
                    a[y, x] = GL_LIGHT
    # glint: a hard two-step crescent at the upper left, and a dot
    for y in range(h):
        for x in range(w):
            ddx, ddy = dx[y, x], dy[y, x]
            dd = d[y, x]
            if dd < glass_r - 1.5 and ddx < 0 and ddy < 0 and abs(dd - glass_r * 0.72) < 0.9 and abs(ddx - ddy) < glass_r * 0.55:
                a[y, x] = GL_GLINT
    gx, gy = int(w / 2 + glass_r * 0.25), int(h / 2 + glass_r * 0.35)
    a[gy:gy + 2, gx:gx + 2] = GL_LIGHT
    # rivets on the ring, at the four diagonals
    rr = (r - 1.0 + ring_in) / 2.0
    for ang in (45, 135, 225, 315):
        px = w / 2.0 + rr * math.cos(math.radians(ang))
        py = h / 2.0 + rr * math.sin(math.radians(ang))
        x0, y0 = int(px - 1), int(py - 1)
        a[y0:y0 + 2, x0:x0 + 2] = RIVET_HI
        a[y0 + 2:y0 + 3, x0:x0 + 2] = RIVET_LO
        a[y0:y0 + 3, x0 + 2:x0 + 3] = RIVET_LO
    return a


def lens_back(w, h):
    a = blank(w, h)
    inside, d = disc_mask(w, h)
    a[inside] = BR_DARK
    a[inside & (d > min(w, h) / 2.0 - 1.0)] = BR_LINE
    return a


def rim_side(w, h, depth_axis):
    """A side of the thin lens plate: brass only along the middle of the side (the circle's flank), clear at the
    ends, so the plate reads round from the side and from above. depth_axis: 'u' or 'v' runs across the thickness."""
    a = blank(w, h)
    length = h if depth_axis == "u" else w
    keep0, keep1 = int(length * 0.34), length - int(length * 0.34)
    for i in range(keep0, keep1):
        if depth_axis == "u":
            a[i, :] = BR_MID
            a[i, 0] = BR_HI
            a[i, -1] = BR_LINE
        else:
            a[:, i] = BR_MID
            a[0, i] = BR_HI
            a[-1, i] = BR_LINE
    if depth_axis == "u":
        a[keep0, :] = BR_LINE
        a[keep1 - 1, :] = BR_LINE
    else:
        a[:, keep0] = BR_LINE
        a[:, keep1 - 1] = BR_LINE
    return a


def paint_lens(face, w, h):
    if face == "north":
        return lens_front(w, h)
    if face == "south":
        return lens_back(w, h)
    return rim_side(w, h, "v" if face in ("east", "west") else "u")


def paint_cup(face, w, h):
    """The bronze cup behind the lens: ridged bands running round it, clear at the corners of the square."""
    if face in ("north", "south"):
        a = blank(w, h)
        inside, d = disc_mask(w, h)
        a[inside] = CUP_B
        a[inside & (d > min(w, h) / 2.0 - 1.0)] = CUP_LINE
        return a
    a = blank(w, h)
    across = "v" if face in ("east", "west") else "u"     # the axis that runs across the depth
    length = h if across == "u" else w
    span = w if across == "u" else h
    keep0, keep1 = int(length * 0.28), length - int(length * 0.28)
    for i in range(keep0, keep1):
        for j in range(span):
            c = CUP_A if (j // 2) % 2 == 0 else CUP_B
            if j == 0 or j == span - 1:
                c = CUP_LINE
            if across == "u":
                a[i, j] = c
            else:
                a[j, i] = c
    if across == "u":
        a[keep0, :] = CUP_LINE
        a[keep1 - 1, :] = CUP_LINE
    else:
        a[:, keep0] = CUP_LINE
        a[:, keep1 - 1] = CUP_LINE
    return a


def paint_strap(face, w, h, seed=7):
    """Leather: two hard tones in short grain dashes, dark edges, a stitch line along each edge."""
    rnd = random.Random(seed * 1000 + w * 31 + h)
    a = blank(w, h, LE_A)
    long_axis_u = w >= h
    for y in range(h):
        for x in range(w):
            if rnd.random() < 0.18:
                a[y, x] = LE_B
            elif rnd.random() < 0.06:
                a[y, x] = LE_C
    if face in ("north", "south", "east", "west") and h >= 8 and long_axis_u:
        a[0, :] = LE_LINE
        a[h - 1, :] = LE_LINE
        for x in range(1, w - 1):
            if x % 4 in (1, 2):
                a[2, x] = STITCH
                a[h - 3, x] = STITCH
    elif face in ("up", "down"):
        a[:, :] = LE_B
        a[:, 0] = LE_LINE
        a[:, -1] = LE_LINE
    else:
        a[0, :] = LE_LINE
        a[-1, :] = LE_LINE
    return a


def paint_brass_block(face, w, h):
    """Small brass fittings (hinges, bridge): flat brass, dark outline, lit top-left edge."""
    a = blank(w, h, BR_MID)
    a[0, :] = BR_HI
    a[:, 0] = BR_HI
    a[-1, :] = BR_LINE
    a[:, -1] = BR_LINE
    if w >= 6 and h >= 6:
        cx, cy = w // 2 - 1, h // 2 - 1
        a[cy:cy + 2, cx:cx + 2] = RIVET_HI
        a[cy + 2, cx:cx + 2] = RIVET_LO
    return a


def paint_buckle(face, w, h):
    """The back buckle: a brass frame with the strap showing through the middle."""
    if face != "south":
        return paint_brass_block(face, w, h)
    a = blank(w, h, BR_MID)
    a[0, :] = BR_HI
    a[:, 0] = BR_HI
    a[-1, :] = BR_LINE
    a[:, -1] = BR_LINE
    a[3:h - 3, 3:w - 3] = LE_B
    a[3, 3:w - 3] = BR_LINE
    a[3:h - 3, w // 2 - 1:w // 2 + 1] = BR_DARK     # the prong
    return a


def paint_knob(face, w, h):
    """The tuning dial on the strap (Urahara's gadget touch): brass with a teal pip."""
    a = paint_brass_block(face, w, h)
    if face == "west":
        cx, cy = w // 2 - 1, h // 2 - 1
        a[cy:cy + 2, cx:cx + 2] = GL_LIGHT
        a[cy + 2, cx:cx + 2] = GL_EDGE
    return a


def build_cubes():
    cubes = []
    cy = 27.5                      # the eyes' height on the default skin
    for side, cx in (("right", -2.0), ("left", 2.0)):      # +x is the wearer's left
        cubes.append(Cube(f"lens_{side}", (cx - 1.75, cy - 1.75, -5.5), (cx + 1.75, cy + 1.75, -5.0), paint_lens))
        cubes.append(Cube(f"cup_{side}", (cx - 1.5, cy - 1.5, -5.0), (cx + 1.5, cy + 1.5, -4.0), paint_cup))
        hx0, hx1 = (3.5, 4.5) if cx > 0 else (-4.5, -3.5)
        cubes.append(Cube(f"hinge_{side}", (hx0, cy - 0.5, -5.0), (hx1, cy + 0.5, -4.5), paint_brass_block))
        sx0, sx1 = (4.0, 4.5) if cx > 0 else (-4.5, -4.0)
        cubes.append(Cube(f"strap_{side}", (sx0, cy - 0.75, -4.5), (sx1, cy + 0.75, 4.5), paint_strap))
    cubes.append(Cube("strap_back", (-4.0, cy - 0.75, 4.0), (4.0, cy + 0.75, 4.5), paint_strap))
    cubes.append(Cube("bridge", (-0.5, cy, -5.25), (0.5, cy + 1.0, -4.75), paint_brass_block))
    cubes.append(Cube("buckle", (-1.0, cy - 1.0, 4.5), (1.0, cy + 1.0, 5.0), paint_buckle))
    cubes.append(Cube("dial", (4.5, cy - 0.5, -3.5), (5.0, cy + 0.5, -2.5), paint_knob))
    return cubes


# ============================================================================================ texture packing
def pack(cubes):
    """Shelf-packs every face onto the declared 64 x 64 grid (integer texels) and paints it. Returns the RGBA image."""
    img = np.zeros((TEX_W * SCALE, TEX_W * SCALE, 4), np.uint8)
    rects = []
    for c in cubes:
        for f in FACES:
            fw, fh = face_dims(c, f)
            tw, th = fw * DENSITY, fh * DENSITY
            assert abs(tw - round(tw)) < 1e-6 and abs(th - round(th)) < 1e-6, (c.name, f, tw, th)
            rects.append((int(round(th)), int(round(tw)), c, f))
    rects.sort(key=lambda r: (-r[0], -r[1], r[2].name, r[3]))
    x = y = shelf_h = 0
    for th, tw, c, f in rects:
        if x + tw > TEX_W:
            x, y = 0, y + shelf_h
            shelf_h = 0
        assert y + th <= TEX_W, "texture full"
        c.uv[f] = (x, y, tw, th)
        px = c.paint(f, tw * SCALE, th * SCALE)
        img[y * SCALE:(y + th) * SCALE, x * SCALE:(x + tw) * SCALE] = px
        x += tw
        shelf_h = max(shelf_h, th)
    return img


def r(v):
    v = round(v, 4)
    return int(v) if v == int(v) else v


def write_geo(cubes):
    out = []
    for c in cubes:
        uv = {f: {"uv": [c.uv[f][0], c.uv[f][1]], "uv_size": [c.uv[f][2], c.uv[f][3]]} for f in FACES}
        out.append({"origin": [r(v) for v in c.lo], "size": [r(v) for v in c.size], "uv": uv})
    geo = {
        "format_version": "1.12.0",
        "minecraft:geometry": [{
            "description": {"identifier": "geometry." + ITEM, "texture_width": TEX_W, "texture_height": TEX_W,
                            "visible_bounds_width": 2, "visible_bounds_height": 3.5, "visible_bounds_offset": [0, 1.25, 0]},
            "bones": [
                {"name": "bipedHead", "pivot": [0, 24, 0]},
                {"name": "armorHead", "parent": "bipedHead", "pivot": [0, 24, 0]},
                {"name": ITEM, "parent": "armorHead", "pivot": [0, 24, 0], "cubes": out},
            ]}]}
    write_text(GEO_OUT, json.dumps(geo, indent=2) + "\n")


def write_text(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


# ============================================================================================ icon (32 x 32)
def icon():
    """The 32 x 32 inventory icon, in the texture refresh style (tools/textures/STYLE.md): every part on its own
    soft ramp (tools/textures/refresh.py), light from the top-left, crisp parts, a one-pixel outline in each part's
    own darkest ink. Two brass-rimmed lenses (a raised outer rim, a sunk inner bevel, four rivets each), teal glass
    in a dark seat, dark under the rim and lit toward its lower right with a glint streak, a brass bridge, a range
    dial on top of the right rim, and the stitched leather strap out to the sides and looping down behind."""
    import sys
    tools = os.path.normpath(os.path.join(HERE, ".."))
    for d in (tools, os.path.join(tools, "textures")):
        if d not in sys.path:
            sys.path.insert(0, d)
    import refresh as R
    from pixlib import Sprite

    W = 32
    brass = R.soft_ramp("c99e3c", 6, spread=0.45)
    glass = R.soft_ramp("14807c", 6, spread=0.5)
    leather = R.soft_ramp("3e2c22", 5, spread=0.3)
    stitch = R.soft_ramp("9a8660", 3, spread=0.2)
    s = Sprite(W)
    CY = 13.0
    LENSES = (8.5, 23.5)
    RO, RB, RG = 6.8, 5.0, 3.7          # outer rim, inner bevel, glass radii

    # the strap: the band out to both edges, and the loop hanging behind the lenses
    for x in range(W):
        for y, k in ((11, 3), (12, 2), (13, 2), (14, 1)):
            s.put(x, y, leather[k])
        if x % 3 == 1:
            s.put(x, 12, stitch[1])
    cx, rx, ry = 15.5, 14.2, 15.0
    for y in range(14, W):
        for x in range(W):
            dx, dy = (x + 0.5 - cx) / rx, (y + 0.5 - CY) / ry
            r = math.hypot(dx, dy)
            if 0.84 < r <= 1.0:
                band = 0 if r > 0.95 else 1 if r > 0.895 else 2
                k = (3, 2, 1)[band]
                c = leather[k]
                if band == 1 and int(math.degrees(math.atan2(dy, dx)) // 9) % 2 == 0:
                    c = stitch[0]
                s.put(x, y, c)

    rim_px, glass_px = set(), set()
    for lcx in LENSES:
        for y in range(W):
            for x in range(W):
                dx, dy = x + 0.5 - lcx, y + 0.5 - CY
                d = math.hypot(dx, dy)
                if d > RO:
                    continue
                lit = (-dx - dy) / max(d, 1e-6) / math.sqrt(2)          # +1 toward the top-left
                if d > RB:          # raised outer rim: lit top-left, shaded bottom-right, in soft steps
                    k = 5 if lit > 0.75 else 4 if lit > 0.25 else 3 if lit > -0.3 else 2 if lit > -0.75 else 1
                    s.put(x, y, brass[k])
                    rim_px.add((x, y))
                elif d > RG + 0.75:  # sunk inner bevel: the light falls on its lower right
                    k = 4 if lit < -0.5 else 3 if lit < 0.2 else 1
                    s.put(x, y, brass[k])
                    rim_px.add((x, y))
                elif d > RG:        # the dark seat the glass sits in
                    k = 0
                    s.put(x, y, brass[k])
                    rim_px.add((x, y))
                else:               # glass: dark under the rim at the top-left, lit toward the lower right
                    f = (dx + dy) / (2 * RG) + 0.5 + 0.12 * d / RG
                    k = 0 if f < 0.22 else 1 if f < 0.5 else 2 if f < 0.76 else 3
                    s.put(x, y, glass[k])
                    glass_px.add((x, y))
        # four rivets on the outer rim
        for a in (45, 135, 225, 315):
            rx_, ry_ = lcx - 0.5 + 5.95 * math.cos(math.radians(a)), CY - 0.5 + 5.95 * math.sin(math.radians(a))
            px_, py_ = int(round(rx_)), int(round(ry_))
            s.put(px_, py_, brass[5] if a in (225, 315) else brass[4])
        # glint: a short diagonal streak at the top-left of the glass, one lit pixel at the lower right
        gx, gy = int(lcx) - 2, int(CY) - 1
        s.put(gx, gy, glass[5])
        s.put(gx + 1, gy - 1, glass[5])
        s.put(gx + 1, gy, glass[4])
        s.put(int(lcx) + 1, int(CY) + 1, glass[4])
    # the bridge between the lenses
    for x in (15, 16):
        s.put(x, 11, brass[5])
        s.put(x, 12, brass[3])
        s.put(x, 13, brass[2])
    # the range dial on top of the right rim: a knurled knob
    for x, k in ((26, 4), (27, 5), (28, 3)):
        s.put(x, 5, brass[k])
        s.put(x, 6, brass[k - 1])
    s.put(27, 4, brass[5])
    R.finish_item(s, brass, glass, leather, stitch)
    a = np.zeros((W, W, 4), np.uint8)
    for (x, y), c in s.px.items():
        a[y, x] = c[:3] + (255,)
    return a


# ============================================================================================ vanilla fallback layer
def humanoid_layer():
    a = np.zeros((32, 64, 4), np.uint8)
    for x in range(0, 32):
        a[11, x] = LE_LINE
        a[12, x] = LE_A
    for x0 in (9, 13):                     # two teal lenses on the head's front (u 8..16, v 8..16)
        a[11:13, x0:x0 + 2] = GL_MID
        a[10, x0:x0 + 2] = BR_MID
        a[13, x0:x0 + 2] = BR_DARK
    return a


# ============================================================================================ preview renderer
SKIN, SKIN_D, HAIR, HAIR_D = rgb(0xC9966C), rgb(0xA97A55), rgb(0x3B2A1E), rgb(0x2A1D14)
EYE_W, EYE_B, MOUTH = rgb(0xF0F0F0), rgb(0x3A5FA8), rgb(0x7A4A36)


def head_cube():
    def paint(face, w, h):
        # 1 texel per unit painted at 8 px a unit: the default skin's look, kept plain
        u = PXU
        a = blank(w, h, SKIN)
        if face == "up":
            a[:, :] = HAIR
            return a
        if face == "down":
            a[:, :] = SKIN_D
            return a
        a[0:2 * u, :] = HAIR
        a[2 * u:3 * u, :] = HAIR_D if face != "north" else SKIN
        if face == "north":
            a[2 * u:3 * u, 0:u] = HAIR
            a[2 * u:3 * u, 7 * u:8 * u] = HAIR
            for ex in (1, 5):
                a[4 * u:5 * u, ex * u:(ex + 1) * u] = EYE_W
                a[4 * u:5 * u, (ex + 1) * u:(ex + 2) * u] = EYE_B
            a[6 * u:7 * u, 3 * u:5 * u] = MOUTH
        if face == "south":
            a[0:6 * u, :] = HAIR
        return a
    return Cube("head", (-4, 24, -4), (4, 32, 4), paint)


NORMALS = {"north": (0, 0, -1), "south": (0, 0, 1), "west": (1, 0, 0), "east": (-1, 0, 0), "up": (0, 1, 0),
           "down": (0, -1, 0)}
LIGHT = {"north": 1.0, "south": 0.72, "west": 0.86, "east": 0.86, "up": 1.0, "down": 0.6}


def face_frame(c, f):
    """Origin (texture top-left corner in 3D), u direction (per unit), v direction (per unit) of a face."""
    (x0, y0, z0), (x1, y1, z1) = c.lo, c.hi
    if f == "north":
        return (x0, y1, z0), (1, 0, 0), (0, -1, 0)
    if f == "south":
        return (x1, y1, z1), (-1, 0, 0), (0, -1, 0)
    if f == "west":
        return (x1, y1, z0), (0, 0, 1), (0, -1, 0)
    if f == "east":
        return (x0, y1, z1), (0, 0, -1), (0, -1, 0)
    if f == "up":
        return (x0, y1, z1), (1, 0, 0), (0, 0, -1)
    return (x0, y0, z0), (1, 0, 0), (0, 0, 1)


def render(cubes, textures, yaw, pitch, ppu, size):
    """Orthographic painter's render of textured boxes. yaw > 0 turns the wearer's left (+x) side toward the
    viewer. Returns an RGBA image of size x size."""
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))

    def view(p):
        x, y, z = p
        y -= 28.0
        sx = x * ca + z * sa
        dz = z * ca - x * sa
        sy = y * cp + dz * sp
        depth = dz * cp - y * sp
        return sx, sy, depth

    quads = []
    for c in cubes:
        tex = textures[c.name]
        for f in FACES:
            nx, ny, nz = NORMALS[f]          # a direction: turned like view() but without its offset
            ndepth = (nz * ca - nx * sa) * cp - ny * sp
            if ndepth >= -1e-6:
                continue
            o, du, dv = face_frame(c, f)
            px = tex[f]
            h, w = px.shape[:2]
            step = 1.0 / PXU
            for j in range(h):
                for i in range(w):
                    col = px[j, i]
                    if col[3] < 128:
                        continue
                    pts = []
                    for (a, b) in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                        p = (o[0] + (du[0] * a + dv[0] * b) * step, o[1] + (du[1] * a + dv[1] * b) * step,
                             o[2] + (du[2] * a + dv[2] * b) * step)
                        pts.append(view(p))
                    d = sum(p[2] for p in pts) / 4.0
                    k = LIGHT[f]
                    quads.append((d, [(size / 2 + p[0] * ppu, size / 2 - p[1] * ppu) for p in pts],
                                  (int(col[0] * k), int(col[1] * k), int(col[2] * k), 255)))
    quads.sort(key=lambda q: -q[0])
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    for _, poly, col in quads:
        dr.polygon(poly, fill=col)
    return img


def face_textures(c):
    return {f: c.paint(f, int(round(face_dims(c, f)[0] * PXU)), int(round(face_dims(c, f)[1] * PXU))) for f in FACES}


# ============================================================================================ HUD mock
WORDS = ["Faint", "Present", "Heavy", "Crushing", "Overwhelming"]
WORD_COLOR = [0xA8C8D0, 0x5FE0D0, 0xE8C860, 0xE07A3A, 0xE0303A]


def font(px):
    for name in ("consola.ttf", "cour.ttf", "DejaVuSansMono.ttf"):
        try:
            return ImageFont.truetype(name, px)
        except OSError:
            continue
    return ImageFont.load_default()


def hud_mock(name, rating, word, hidden, gui=3):
    """The readout as GogglesHud draws it (same layout numbers), at GUI scale `gui`, on a dark scene with the
    crosshair and the lens tint."""
    W, H = 190 * gui, 80 * gui
    img = Image.new("RGBA", (W, H), (58, 74, 66, 255))
    dr = ImageDraw.Draw(img)
    for y in range(H):                     # a plain sky-to-ground backdrop
        t = y / H
        c = (int(70 + 40 * (1 - t)), int(96 + 30 * (1 - t)), int(110 - 30 * t), 255) if t < 0.55 else (54, 70, 44, 255)
        dr.line([(0, y), (W, y)], fill=c)
    # lens tint (8 steps, quadratic falloff) as GogglesHud.renderLens
    depth = max(8, round(min(W, H) / gui * 0.07)) * gui
    stp = max(1, depth // 8)
    over = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(over)
    for i in range(8):
        k = 1 - i / 8
        al = int(255 * 0.16 * k * k)
        o = i * stp
        col = (0x2F, 0xC8, 0xB8, al)
        od.rectangle([o, o, W - o - 1, o + stp - 1], fill=col)
        od.rectangle([o, H - o - stp, W - o - 1, H - o - 1], fill=col)
        od.rectangle([o, o + stp, o + stp - 1, H - o - stp - 1], fill=col)
        od.rectangle([W - o - stp, o + stp, W - o - 1, H - o - stp - 1], fill=col)
    img = Image.alpha_composite(img, over)
    dr = ImageDraw.Draw(img)
    cx, cy = W // 2, H // 2
    dr.rectangle([cx - 4 * gui, cy, cx + 4 * gui, cy + gui - 1], fill=(240, 240, 240, 255))
    dr.rectangle([cx, cy - 4 * gui, cx + gui - 1, cy + 4 * gui], fill=(240, 240, 240, 255))
    # panel: OFFSET_X 12, PAD 3, LINE 7, text 0.75 (about 6 GUI px tall), bar 56 x 2
    f = font(6 * gui)
    pad, line = 3 * gui, 7 * gui
    wtext = WORDS[word] if word >= 0 else "No pressure"
    num = str(rating)
    tw = max(dr.textlength(name, font=f), dr.textlength(num, font=f) + 4 * gui + dr.textlength(wtext, font=f))
    if hidden:
        tw = max(tw, dr.textlength("Hidden", font=f))
    inner_w = max(56 * gui, int(tw))
    lines = 3 if hidden else 2
    inner_h = lines * line + 2 * gui + 2 * gui
    w, h = inner_w + 2 * pad + gui, inner_h + 2 * pad
    x0, y0 = cx + 12 * gui, cy - h // 2
    panel = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(panel).rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(0x05, 0x14, 0x1A, int(255 * 0.62)))
    img = Image.alpha_composite(img, panel)
    dr = ImageDraw.Draw(img)
    dr.rectangle([x0, y0, x0 + gui - 1, y0 + h - 1], fill=(0x3F, 0xE0, 0xCF, 230))
    tx, ty = x0 + gui + pad, y0 + pad
    wc = WORD_COLOR[word] if word >= 0 else 0x8A9AA4

    def txt(x, y, s, c):
        dr.text((x + gui // 2 + 1, y + gui // 2 + 1), s, font=f, fill=(20, 20, 20, 255))
        dr.text((x, y), s, font=f, fill=((c >> 16) & 255, (c >> 8) & 255, c & 255, 255))

    txt(tx, ty, name, 0xE8F4F4)
    ty += line
    txt(tx, ty, num, 0x3FE0CF)
    txt(tx + dr.textlength(num, font=f) + 4 * gui, ty, wtext, wc)
    ty += line + gui
    fill = int(56 * gui * min(1.0, rating / 80))
    dr.rectangle([tx, ty, tx + 56 * gui - 1, ty + 2 * gui - 1], fill=(0x1E, 0x3A, 0x40, 255))
    bc = 0xD8E4E8 if hidden else wc
    if fill > 0:
        dr.rectangle([tx, ty, tx + fill - 1, ty + 2 * gui - 1], fill=((bc >> 16) & 255, (bc >> 8) & 255, bc & 255, 255))
    if hidden:
        txt(tx, ty + 4 * gui, "Hidden", 0xD8E4E8)
    return img


# ============================================================================================ sheet
def sheet(cubes, icon_px):
    textures = {c.name: face_textures(c) for c in cubes}
    head = head_cube()
    textures["head"] = face_textures(head)
    allc = [head] + cubes
    views = [("front", 0, 8), ("side (wearer's left)", 90, 8), ("three-quarter", 35, 14), ("back three-quarter", 145, 14)]
    cell = 340
    pics = [(t, render(allc, textures, yaw, pitch, 26, cell)) for t, yaw, pitch in views]
    # close-up of one lens, head on, to check the pixel work
    lens = [c for c in cubes if c.name == "lens_left"][0]
    close = Image.fromarray(textures["lens_left"]["north"]).resize((28 * 9, 28 * 9), Image.NEAREST)
    icon_big = Image.fromarray(icon_px).resize((32 * 8, 32 * 8), Image.NEAREST)
    mock1 = hud_mock("Grimmjow Jaegerjaquez", 55, 4, False)
    mock2 = hud_mock("Steve", 38, 2, True)

    W = max(40 + 4 * (cell + 20), 600 + 2 * (mock1.width + 20))
    H = 60 + cell + 60 + max(256, mock1.height) + 70
    out = Image.new("RGBA", (W, H), (24, 26, 30, 255))
    dr = ImageDraw.Draw(out)
    title = font(22)
    small = font(16)
    dr.text((20, 16), "Reiatsu Goggles  (bleachmod:reiatsu_goggles)  worn model, icon and readout", font=title, fill=(230, 236, 236))
    x = 20
    for t, pic in pics:
        dr.rectangle([x, 60, x + cell - 1, 60 + cell - 1], fill=(44, 48, 54, 255))
        out.alpha_composite(pic, (x, 60))
        dr.text((x + 8, 60 + cell - 24), t, font=small, fill=(200, 210, 210))
        x += cell + 20
    y = 60 + cell + 40
    out.alpha_composite(icon_big, (20, y))
    dr.text((20, y + 262), "icon 32 x 32, x8", font=small, fill=(200, 210, 210))
    out.alpha_composite(close.convert("RGBA"), (300, y))
    dr.text((300, y + 262), "lens face, x9", font=small, fill=(200, 210, 210))
    out.alpha_composite(mock1, (580, y))
    out.alpha_composite(mock2, (580 + mock1.width + 20, y))
    dr.text((580, y + mock1.height + 6), "readout at GUI scale 3: an Espada, and a sneaking player (hidden)",
            font=small, fill=(200, 210, 210))
    os.makedirs(os.path.dirname(SHEET_OUT), exist_ok=True)
    out.convert("RGB").save(SHEET_OUT)


# ============================================================================================ main
def main():
    cubes = build_cubes()
    tex = pack(cubes)
    write_geo(cubes)
    os.makedirs(os.path.dirname(TEX_OUT), exist_ok=True)
    Image.fromarray(tex).save(TEX_OUT)
    ic = icon()
    os.makedirs(os.path.dirname(ICON_OUT), exist_ok=True)
    Image.fromarray(ic).save(ICON_OUT)
    os.makedirs(os.path.dirname(LAYER_OUT), exist_ok=True)
    Image.fromarray(humanoid_layer()).save(LAYER_OUT)
    write_text(EQUIP_OUT, json.dumps({"layers": {"humanoid": [{"texture": "bleachmod:" + ITEM}]}}, indent=2) + "\n")
    write_text(ITEMDEF_OUT, json.dumps({"model": {"type": "minecraft:model", "model": "bleachmod:item/" + ITEM}}, indent=2) + "\n")
    write_text(MODEL_OUT, json.dumps({"parent": "minecraft:item/generated", "textures": {"layer0": "bleachmod:item/" + ITEM}},
                                     indent=2) + "\n")
    sheet(cubes, ic)
    for p in (GEO_OUT, TEX_OUT, ICON_OUT, LAYER_OUT, EQUIP_OUT, ITEMDEF_OUT, MODEL_OUT, SHEET_OUT):
        print("wrote", os.path.relpath(p, PROJECT))


if __name__ == "__main__":
    main()
