"""worn_hollow_mask: Ichigo's Hollow mask as WORN in the head slot (display context `head`).

Usage:  python ModSource/tools/models/items/worn_hollow_mask.py [--preview OUT_DIR]
Writes
  src/main/resources/assets/bleachmod/models/item/hollow_mask_worn.json
  src/main/resources/assets/bleachmod/textures/item/worn/hollow_mask.png
  tools/preview/worn/hollow_mask_worn.png        (front / three-quarter / side / below on a player head)

How it is placed (26.3 sources, see heldrender.head_matrix):
  CustomHeadLayer.translateToHead: T(0, -0.25, 0) * rotY(180) * scale(0.625, -0.625, -0.625) from the head
  pivot, then ItemTransform.apply = T(t) * R(r) * S(s) * T(-0.5).  With display.head scale 1.6 and no
  translation the chain is exactly "one model unit = one player pixel, model centre (8, 8, 8) = head centre".
  So in model coordinates the head cube is 4..12 on every axis, the face is the plane z = 4 looking toward
  -Z, the hat layer (CubeDeformation 0.5) is 3.5..12.5, and model +X is the WEARER'S RIGHT.

The design is drawn as a front map of half-pixel cells (one texel each, 20 x 20 cells covering the face
plus half a pixel of hat layer and half a pixel of rim). Each cell letter is a colour AND a depth, so the
mask is stepped: brow ridges and the nose ridge stand forward, the eye sockets, nostrils and the mouth are
recessed, the teeth sit between. The outer ring of cells runs back over the top of the head, round both
cheeks and under the chin, so the mask wraps the head instead of floating in front of it. Side faces
sample the texel row / column at their edge, so the red stripes continue over the brow wrap.
"""
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import heldkit as hk  # noqa: E402
import heldrender as hr  # noqa: E402

ID = "hollow_mask"
MODEL_OUT = os.path.join(hk.MODEL_DIR, ID + "_worn.json")
TEX_OUT = os.path.join(hk.ASSETS, "textures", "item", "worn", ID + ".png")
TEX_REF = "bleachmod:item/worn/" + ID
PREVIEW = os.path.join(hk.TOOLS, "preview", "worn", ID + "_worn.png")
TEX_SIZE = 32                   # 32 texels over UV 0..16: one cell (half a pixel) = one texel = 0.5 UV

# ---------------------------------------------------------------------------------------------- the design
# Viewed from the front (as someone facing the wearer sees it). Column j covers u = -5 + j/2 .. +1/2
# (u > 0 = viewer's right = the WEARER'S LEFT, where the red stripes are). Row i covers v = 5 - i/2 .. -1/2.
# The face skin is u, v in -4..4 (columns 2..17, rows 2..17); a default skin's eyes are on v -1..0 at
# u = +-1..3 and its mouth on v -3..-2.
FACE = [
    "..wWWWWWWWWWRRWRRw..",   # 0  brow wrap: runs back over the top of the head
    ".wWWWWWWWWWWRRWRRWw.",   # 1
    "wWWWWWWWWWWWRRWRRWWw",   # 2
    "wWWWWWWWWWWWRRWRRWWw",   # 3  forehead (column 0 / 19: cheek wraps)
    "wWWWWWWWWWWWRRWRRWWw",   # 4
    "wWWWsWWWWWWWRRWRRWWw",   # 5
    "wBBWWWWWWWWWRRWRRBBw",   # 6  brow ridges begin at the temples ...
    "wBBBBBWWWWWWRRBQQBBw",   # 7
    "wWBBBBBBBWWBQQBQQBWw",   # 8  ... and slant down toward the nose (the angry Hollow brow)
    "wWWEEEEBBCCBQEEEEWWw",   # 9  eye sockets (dark, recessed), nose ridge between them
    "wWWEEEYYECCEYYEEEWWw",   # 10 yellow irises in black sclera
    "wCCWEEEEECCEEEEERCCw",   # 11 cheekbones
    "wCCsWWWWNCCNWRRWRRCw",   # 12 nostril slits; the stripes bend out round the mouth
    "wWWWMMMMMMMMMMMMRRWw",   # 13 mouth: dark gum line
    "wWWWTMTTMTTMTTMTRRWw",   # 14 upper teeth
    "wWWWUUMUUMMUUMUURRWw",   # 15 lower teeth
    "wsWWMMMMMMMMMMMMRRsw",   # 16
    ".wsWWWWWWWWWWWRRWsw.",   # 17 jaw
    "..wsWWWWWWWWWWRRsw..",   # 18
    "....wWWWWWWWWRRw....",   # 19 chin wrap: runs back under the chin
]

# letter: (colour, front z). Model z: face skin 4.0, hat layer 3.5. The mask's back is 3.45 (in front
# of the hat layer, so nothing fights it); its main surface is 3.0, half a pixel proud of the hat layer.
BACK = 3.45
WRAP_BACK = 5.5                  # cheek and brow wraps reach 1.5 px round the head
CHIN_BACK = 5.0
CELL = {
    "W": ("ebe7de", 3.0),    # bone
    "s": ("d6d1c6", 3.0),    # bone, shaded
    "w": ("c9c3b6", 3.0),    # bone, rim
    "R": ("cc2222", 3.0),    # red stripe
    "B": ("fbfaf6", 2.6),    # brow ridge (stands forward, catches the light)
    "Q": ("e2382e", 2.6),    # red stripe on the brow ridge
    "C": ("f6f3ec", 2.75),   # cheekbone / nose ridge
    "E": ("0e0a0a", 3.35),   # eye socket
    "Y": ("f4cc40", 3.35),   # iris
    "N": ("2a2020", 3.35),   # nostril
    "M": ("1a1213", 3.35),   # mouth
    "T": ("fbfaf6", 3.12),   # upper tooth
    "U": ("ddd8cc", 3.12),   # lower tooth
}
ROWS, COLS = len(FACE), len(FACE[0])


def back_of(i, j):
    if i == 0 or j in (0, COLS - 1):
        return WRAP_BACK
    if i == ROWS - 1:
        return CHIN_BACK
    return BACK


def key(i, j):
    if not (0 <= i < ROWS and 0 <= j < COLS) or FACE[i][j] == ".":
        return None
    return (CELL[FACE[i][j]][1], back_of(i, j))


def check_design():
    for i, row in enumerate(FACE):
        assert len(row) == COLS, "row %d has %d cells" % (i, len(row))
        solid = [c != "." for c in row]
        assert solid == solid[::-1], "outline of row %d is not symmetric" % i
        for c in row:
            assert c == "." or c in CELL, "unknown letter %r" % c


# ---------------------------------------------------------------------------------------------- texture
def hexrgb(h):
    return tuple(int(h[k:k + 2], 16) for k in (0, 2, 4))


# The texture refresh (tools/textures/STYLE.md): close soft ramps, light from the top-left, crisp cells. The bone
# eases from a lit forehead to a shaded jaw; ridges (brow, cheekbones, nose) are lit along their top and shaded
# along their bottom; the bone under a ridge takes its shadow and the lower lip of each eye socket catches the
# light; the red stripes darken down the face with their left column lit; each iris has a lit and a shaded half.
# Only colours change: every cell keeps its letter, so the stepped geometry and the UVs are untouched.
BONE_R = ["c9c3b6", "d6d1c6", "e1ddd2", "ebe7de", "f3f0e8", "fbfaf6"]      # dark -> light
RED_R = ["8e161c", "a81c22", "c02226", "d42e2c", "e2463a", "ec6048"]
RIDGES = "BCQ"


def _cell(i, j):
    return FACE[i][j] if 0 <= i < ROWS and 0 <= j < COLS else "."


def cell_colour(i, j):
    c = FACE[i][j]
    up, down, left = _cell(i - 1, j), _cell(i + 1, j), _cell(i, j - 1)
    f = (i + 0.8 * j) / (ROWS - 1 + 0.8 * (COLS - 1))      # 0 at the top-left, 1 at the bottom-right
    lean = 4 if f < 0.3 else 3 if f < 0.68 else 2
    if c == "W":
        k = lean
        if up in "BC":
            k -= 1                       # shadow under a ridge
        elif up in "ENM":
            k += 1                       # the lit lower lip of a socket, nostril or the mouth
        return BONE_R[max(0, min(5, k))]
    if c == "s":
        return BONE_R[max(0, lean - 1)]
    if c == "w":
        return BONE_R[1 if i <= 1 else 0]
    if c in "BC":
        k = 5 if up not in RIDGES else 3 if down not in RIDGES else 4
        return BONE_R[k]
    if c in "RQ":
        k = (4 if i < 5 else 3 if i < 10 else 2 if i < 15 else 1) + (1 if c == "Q" else 0)
        if left not in "RQ":
            k += 1                       # the lit left column of each stripe
        return RED_R[max(0, min(5, k))]
    if c == "Y":
        return "ffdc58" if left != "Y" else "dca42c"
    if c == "T":
        return BONE_R[5] if left != "T" else BONE_R[4]      # each upper tooth lit on its left
    if c == "U":
        return BONE_R[3] if left != "U" else BONE_R[2]
    return CELL[c][0]


def texture():
    img = np.zeros((TEX_SIZE, TEX_SIZE, 4), np.uint8)
    for i, row in enumerate(FACE):
        for j, c in enumerate(row):
            if c != ".":
                img[i, j] = hexrgb(cell_colour(i, j)) + (255,)
    return img


# ---------------------------------------------------------------------------------------------- geometry
def greedy():
    """Rectangles (r0, c0, r1, c1), exclusive, of cells sharing one (front, back) key."""
    done = np.zeros((ROWS, COLS), bool)
    out = []
    for r in range(ROWS):
        c = 0
        while c < COLS:
            k = key(r, c)
            if k is None or done[r, c]:
                c += 1
                continue
            c1 = c
            while c1 < COLS and key(r, c1) == k and not done[r, c1]:
                c1 += 1
            r1 = r + 1
            while r1 < ROWS and all(key(r1, x) == k and not done[r1, x] for x in range(c, c1)):
                r1 += 1
            done[r:r1, c:c1] = True
            out.append((r, c, r1, c1, k))
            c = c1
    return out


def exposed(cells, front):
    """A side is drawn when any neighbouring cell along it is empty or sits further back."""
    for i, j in cells:
        k = key(i, j)
        if k is None or k[0] > front + 1e-6:
            return True
    return False


def T(x):
    return round(x * 16.0 / TEX_SIZE, 4)   # texel index -> UV (TEX_SIZE 32: one texel = 0.5 UV)


def elements():
    els = []
    for r0, c0, r1, c1, (front, back) in greedy():
        lo = [13.0 - 0.5 * c1, 13.0 - 0.5 * r1, front]
        hi = [13.0 - 0.5 * c0, 13.0 - 0.5 * r0, back]
        faces = {"north": [T(c0), T(r0), T(c1), T(r1)]}
        if exposed([(r0 - 1, j) for j in range(c0, c1)], front):
            faces["up"] = [T(c1), T(r0), T(c0), T(r0 + 1)]
        if exposed([(r1, j) for j in range(c0, c1)], front):
            faces["down"] = [T(c1), T(r1 - 1), T(c0), T(r1)]
        if exposed([(i, c0 - 1) for i in range(r0, r1)], front):       # model +X: the viewer's left
            faces["east"] = [T(c0), T(r0), T(c0 + 1), T(r1)]
        if exposed([(i, c1) for i in range(r0, r1)], front):
            faces["west"] = [T(c1 - 1), T(r0), T(c1), T(r1)]
        els.append({"from": [round(v, 4) for v in lo], "to": [round(v, 4) for v in hi],
                    "faces": {d: {"uv": uv, "texture": "#tex"} for d, uv in faces.items()}})
    return els


def model():
    return {
        "textures": {"tex": TEX_REF, "particle": TEX_REF},
        "elements": elements(),
        "display": {"head": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [1.6, 1.6, 1.6]}},
    }


def write():
    check_design()
    os.makedirs(os.path.dirname(TEX_OUT), exist_ok=True)
    Image.fromarray(texture(), "RGBA").save(TEX_OUT)
    m = model()
    with open(MODEL_OUT, "w", newline="\n") as f:
        f.write('{\n  "textures": %s,\n  "elements": [\n' % json.dumps(m["textures"]))
        f.write(",\n".join("    " + json.dumps(e) for e in m["elements"]))
        f.write('\n  ],\n  "display": %s\n}\n' % json.dumps(m["display"]))
    return m


# ---------------------------------------------------------------------------------------------- checks
HEAD_LO, HEAD_HI = 4.0, 12.0
HAT_LO, HAT_HI = 3.5, 12.5


def validate(m):
    errs = []
    tex = texture()
    S = TEX_SIZE / 16.0
    for n, e in enumerate(m["elements"]):
        lo, hi = np.array(e["from"]), np.array(e["to"])
        if (lo < hk.MIN_EXTENT).any() or (hi > hk.MAX_EXTENT).any():
            errs.append("element %d out of range" % n)
        # nothing may enter the hat layer volume (3.5 .. 12.5 on every axis)
        if (lo < HAT_HI - 1e-6).all() and (hi > HAT_LO + 1e-6).all():
            errs.append("element %d enters the hat layer: %s %s" % (n, lo, hi))
        if hi[2] > 6.0:
            errs.append("element %d reaches too far back (z %.2f)" % (n, hi[2]))
        for d, fc in e["faces"].items():
            u0, v0, u1, v1 = fc["uv"]
            a = tex[int(round(min(v0, v1) * S)):int(round(max(v0, v1) * S)),
                    int(round(min(u0, u1) * S)):int(round(max(u0, u1) * S)), 3]
            if a.size == 0 or a.min() < 255:
                errs.append("face %s of element %d samples transparent texels" % (d, n))
    # every face pixel of the head (u, v in -4..4) must be covered from the front
    cover = np.zeros((16, 16), bool)
    for e in m["elements"]:
        lo, hi = e["from"], e["to"]
        for a in range(16):
            for b in range(16):
                x, y = 12.0 - 0.5 * a - 0.25, 12.0 - 0.5 * b - 0.25
                if lo[0] < x < hi[0] and lo[1] < y < hi[1]:
                    cover[b, a] = True
    if not cover.all():
        errs.append("face not fully covered: %d half-pixel cells bare" % (~cover).sum())
    return errs


# ---------------------------------------------------------------------------------------------- preview
SKIN = (196, 150, 118)
HAIR = (70, 46, 30)


def head_quads():
    """A wide-model player (head with a hair hat layer on top and sides, face with eyes and mouth)."""
    out = []
    for name, (pv, lo, hi, xr) in hr.PLAYER.items():
        if name != "head":
            pass
        mtx = hr.M_T(*(np.asarray(pv, float) / 16)) @ hr.M_R(hk.Rx(xr if name != "right_arm" else 0)) @ hr.M_S(1 / 16)
        col = SKIN if name == "head" else hr.PLAYER_COL[name]
        for d, P, n in hr.box_quads(lo, hi):
            out.append({"P": P @ mtx[:3, :3].T + mtx[:3, 3], "n": hk.vnorm(mtx[:3, :3] @ n), "col": col})
    # hat layer (inflated 0.5): hair on top, the back and both sides, nothing on the face
    for d, P, n in hr.box_quads((-4.5, -8.5, -4.5), (4.5, 0.5, 4.5)):
        if d in ("north", "up"):        # model space is y-down: "up" here is the world bottom
            continue
        out.append({"P": P / 16, "n": hk.vnorm(n), "col": HAIR})
    # hair fringe on the hat layer's front, rows 0..1 (it should vanish behind the mask)
    out.append({"P": np.array([[4.5, -8.5, -4.5], [-4.5, -8.5, -4.5], [-4.5, -6.5, -4.5], [4.5, -6.5, -4.5]]) / 16,
                "n": np.array([0, 0, -1.0]), "col": HAIR})
    # eyes (row 4, columns 1-2 and 5-6) and mouth (row 6) drawn just off the skin
    for x0, x1, y0, y1, col in ((-3, -1, -4, -3, (250, 250, 250)), (1, 3, -4, -3, (250, 250, 250)),
                                (-2, -1, -4, -3, (60, 80, 200)), (1, 2, -4, -3, (60, 80, 200)),
                                (-2, 2, -2, -1, (120, 70, 60))):
        P = np.array([[x1, y0, -4.01], [x0, y0, -4.01], [x0, y1, -4.01], [x1, y1, -4.01]]) / 16
        out.append({"P": P, "n": np.array([0, 0, -1.0]), "col": col})
    return out


def mask_quads(m, tex):
    S = TEX_SIZE / 16.0
    quads = []
    for e in m["elements"]:
        lo, hi = np.asarray(e["from"], float), np.asarray(e["to"], float)
        for d, P, n in hr.box_quads(lo, hi):
            if d not in e["faces"]:
                continue
            u0, v0, u1, v1 = e["faces"][d]["uv"]
            uv = np.array([[u0, v0], [u1, v0], [u1, v1], [u0, v1]]) * S
            rect = (int(round(min(u0, u1) * S)), int(round(min(v0, v1) * S)),
                    int(round(max(u0, u1) * S)), int(round(max(v0, v1) * S)))
            quads.append({"P": P / 16.0, "uv": uv, "rect": rect, "n": n})
    return quads


def view(quads, display, tex, yaw, pitch, title, W=420, H=420, scale=560.0, with_mask=True):
    from PIL import Image as _I  # noqa: F401
    cv = hr.Canvas(W, H, (150, 170, 196))
    R = hk.Rx(pitch) @ hk.Ry(yaw)
    cam = hr.Camera(W, H, R, t=(0, 0, 0), scale=scale)
    cam.t = -(R @ np.array([0, 1.64, 0]))
    cv.draw(head_quads(), hr.entity_matrix(0), cam, None, is_item=False)
    if with_mask:
        cv.draw(quads, hr.head_matrix({"head": display}), cam, tex)
    img = cv.image()
    hr.label(img, title, 16)
    return img


VIEWS = [(0, 0, "front"), (-35, 8, "three-quarter (wearer's left)"), (35, 8, "three-quarter (wearer's right)"),
         (-90, 0, "side (wearer's left)"), (0, -40, "from below"), (0, 50, "from above")]


def preview(m, out=PREVIEW):
    tex = texture()
    q = mask_quads(m, tex)
    tiles = [view(q, m["display"]["head"], tex, y, p, t) for y, p, t in VIEWS]
    W, H = tiles[0].size
    sheet = Image.new("RGB", (3 * W, 2 * H))
    for k, t in enumerate(tiles):
        sheet.paste(t, ((k % 3) * W, (k // 3) * H))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sheet.save(out)
    return out


def preview_before(out):
    """The model the head slot used before this fix: hollow_mask_held with its own (identity) head display."""
    mm, tex, quads = hr.load_model(ID)
    tiles = []
    for y, p, t in VIEWS[:4]:
        cv = hr.Canvas(420, 420, (150, 170, 196))
        R = hk.Rx(p) @ hk.Ry(y)
        cam = hr.Camera(420, 420, R, t=(0, 0, 0), scale=560.0)
        cam.t = -(R @ np.array([0, 1.64, 0]))
        cv.draw(head_quads(), hr.entity_matrix(0), cam, None, is_item=False)
        cv.draw(quads, hr.head_matrix(mm.get("display", {})), cam, tex)
        img = cv.image()
        hr.label(img, "BEFORE: " + t, 16)
        tiles.append(img)
    sheet = Image.new("RGB", (4 * 420, 420))
    for k, t in enumerate(tiles):
        sheet.paste(t, (k * 420, 0))
    sheet.save(out)
    return out


def main(argv):
    m = write()
    errs = validate(m)
    print("%s_worn: %d elements, %s" % (ID, len(m["elements"]), "OK" if not errs else "ERRORS"))
    for e in errs:
        print("   ", e)
    print("preview:", preview(m))
    if "--preview" in argv:
        d = argv[argv.index("--preview") + 1]
        os.makedirs(d, exist_ok=True)
        preview(m, os.path.join(d, "after_worn_mask.png"))
        print("before:", preview_before(os.path.join(d, "before_held_model_on_head.png")))
    return not errs


if __name__ == "__main__":
    sys.exit(0 if main(sys.argv[1:]) else 1)
