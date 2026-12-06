"""Inventory icons (32x32) for the 22 charms, drawn from the SAME sculpted geometry as the worn
models (tools/models/items/worn_designs.py, icon=True variant), so icon and worn model always agree.

    python ModSource/tools/textures/charms.py

Run after faction_items.py / items.py / goods.py: it overwrites the charm icons they draw.
Since the texture refresh (STYLE.md) the 21 charms in HANDMADE are drawn pixel by pixel at the bottom of
this file, in the worn model's colours and idea, each with its own silhouette. Any other charm is the model
rendered in a slight three-quarter view, lit from the top left like every other sprite, at 4x and reduced to
32x32 by picking the most covered texel colour per pixel (no blur), then quantised a little, given a dark
1-px outline and a rim highlight. Also writes the 8x labelled contact sheet tools/preview/charm_icons.png.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, TOOLS)
sys.path.insert(0, os.path.join(TOOLS, "models", "items"))

from pixlib import ITEM_DIR, PREVIEW_DIR  # noqa: E402
import heldkit as hk  # noqa: E402
import heldrender as hr  # noqa: E402
import worn_designs as wd  # noqa: E402

# per charm: (yaw, pitch) of the icon view, fill of the 32 px box
VIEW = {
    "hell_butterfly": (0, 62, 0.94),
    "kenpachi_bells": (12, 8, 0.94),
    "fang_necklace": (8, 10, 0.94),
    "soul_chain_link": (-30, 8, 0.94, 32),
    "hogyoku": (16, 10, 0.86),
    "limiter_seal": (14, 10, 0.86),
    "lieutenants_badge": (16, 10, 0.88),
    "mask_fragment_charm": (14, 6, 0.9),
}
DEFAULT_VIEW = (16, 10, 0.9)
SS = 4          # supersampling


def quads_of(model):
    js, img, _ = model.build()
    tex = np.asarray(Image.fromarray(img, "RGBA"))
    import generate_worn as gw
    return tex, gw.quads_from(js, tex)


def render(item_id):
    v = VIEW.get(item_id, DEFAULT_VIEW)
    yaw, pitch, fill = v[:3]
    model = wd.BUILDERS[item_id](icon=True)
    tex, quads = quads_of(model)
    if len(v) > 3:      # roll in the picture plane (about the model's depth axis, through its centre)
        Rz = hk.Rz(v[3])
        for q in quads:
            q["P"] = (q["P"] - 0.5) @ Rz.T + 0.5
            q["n"] = Rz @ q["n"]
    import generate_worn as gw
    N = 32 * SS
    R = hk.Rx(pitch) @ hk.Ry(180 + yaw)
    lights = (hk.vnorm(R.T @ hk.vnorm((-0.55, 0.65, 0.6))), hk.vnorm(R.T @ hk.vnorm((0.3, 0.1, 0.6))))
    cv = gw.render_view(tex, quads, yaw, pitch, N - 6 * SS, N - 6 * SS, bg=(0, 0, 0), fill=fill, lights=lights)
    col = np.zeros((N, N, 3))
    mask = np.zeros((N, N), bool)
    o = 3 * SS
    col[o:o + cv.H, o:o + cv.W] = cv.col
    mask[o:o + cv.H, o:o + cv.W] = cv.item_mask
    return downsample(col, mask)


def downsample(col, mask):
    """SSxSS block -> one pixel: covered when at least 6/16 of the block is covered; the colour is the
    covered texel nearest the block's covered mean (keeps real palette colours, no blending)."""
    n = 32
    out = np.zeros((n, n, 4), np.uint8)
    for y in range(n):
        for x in range(n):
            m = mask[y * SS:(y + 1) * SS, x * SS:(x + 1) * SS]
            if m.sum() < 6:
                continue
            c = col[y * SS:(y + 1) * SS, x * SS:(x + 1) * SS][m]
            mean = c.mean(0)
            pick = c[np.argmin(((c - mean) ** 2).sum(1))]
            out[y, x, :3] = np.clip(pick, 0, 255).astype(np.uint8)
            out[y, x, 3] = 255
    return out


def finish(px):
    """Dark outline (darkened neighbour colour) and a one-pixel light rim on the top-left edges."""
    a = px[..., 3] > 0
    out = px.copy()
    H, W = a.shape
    # top-left rim highlight
    for y in range(H):
        for x in range(W):
            if not a[y, x]:
                continue
            up = y == 0 or not a[y - 1, x]
            left = x == 0 or not a[y, x - 1]
            if up or left:
                c = px[y, x, :3].astype(float)
                out[y, x, :3] = np.clip(c + (255 - c) * 0.28, 0, 255).astype(np.uint8)
    # outline
    for y in range(H):
        for x in range(W):
            if a[y, x]:
                continue
            nb = [(y + dy, x + dx) for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1))
                  if 0 <= y + dy < H and 0 <= x + dx < W and a[y + dy, x + dx]]
            if nb:
                cs = np.array([px[p][:3] for p in nb], float)
                d = cs[np.argmin(cs.sum(1))] * 0.3
                out[y, x, :3] = d.astype(np.uint8)
                out[y, x, 3] = 255
    return out


def contact(ids, path, scale=8, cols=6):
    pad, lab = 6, 18
    tw, th = 32 * scale + 2 * pad, 32 * scale + 2 * pad + lab
    rows = (len(ids) + cols - 1) // cols
    sheet = Image.new("RGBA", (tw * cols, th * rows), (139, 139, 139, 255))
    d = ImageDraw.Draw(sheet)
    try:
        f = ImageFont.truetype("arial.ttf", 13)
    except OSError:
        f = ImageFont.load_default()
    for k, i in enumerate(ids):
        im = Image.open(os.path.join(ITEM_DIR, i + ".png")).convert("RGBA").resize((32 * scale, 32 * scale), Image.NEAREST)
        x, y = (k % cols) * tw, (k // cols) * th
        d.text((x + pad, y + 2), i, fill=(20, 20, 20), font=f)
        sheet.alpha_composite(im, (x + pad, y + lab + pad))
    sheet.save(path)


# ============================================================================ refreshed icons (soft style)
# Since the texture refresh (STYLE.md, 2026-12) every charm icon is drawn here pixel by pixel, in the same
# colours and idea as its worn model, so each reads at hotbar size with its own silhouette. The renderer above
# (render/finish) stays for charms that have no hand-drawn icon.
import math  # noqa: E402

import refresh as R  # noqa: E402
from pixlib import Sprite, C, ellipse_set, poly_set, line_pts, N4  # noqa: E402

BONE = R.soft_ramp("e6e0d2", 6, spread=0.3, hue=0.02, sat=0.04, at=3)
GOLDR = R.soft_ramp("d8a42c", 6, spread=0.5, hue=0.02, at=2)
STEEL = R.soft_ramp("9aa6b4", 6, spread=0.5, at=2)
LEATHER = R.soft_ramp("6a4428", 4, spread=0.4, at=2)
BLACK = R.soft_ramp("2e2c38", 5, spread=0.55, at=2)
REDR = R.soft_ramp("c42a2a", 5, spread=0.45, at=2)
VOIDC = C("0c0a0e")
DIGITS = {
    "1": ["..##.", ".###.", "#.##.", "..##.", "..##.", "..##.", ".####"],
    "4": ["...##", "..###", ".#.##", "#..##", "#####", "...##", "...##"],
    "5": ["#####", "##...", "####.", "...##", "...##", "#..##", "####."],
    "6": [".###.", "##...", "####.", "##.##", "##.##", "##.##", ".###."],
}


def _part(s, pts, rp, lo, hi, curve=0.3, light=(1.0, 1.0)):
    pts = set(pts)
    R.soft_shade(s, pts, rp, lo, hi, light=light, curve=curve)
    R.rim_light(s, pts, rp)
    R.shade_edge(s, pts, rp)
    return pts


def _ball(s, pts, rp, cx, cy, r, lo, hi, lx=-0.55, ly=-0.6):
    n = hi - lo + 1
    lz = (1 - lx * lx - ly * ly) ** 0.5
    for (x, y) in pts:
        dx, dy = (x + 0.5 - cx) / r, (y + 0.5 - cy) / r
        dz = max(0.0, 1 - dx * dx - dy * dy) ** 0.5
        d = dx * lx + dy * ly + dz * lz
        f = max(0.0, min(0.999, (d + 0.25) / 1.25))
        s.put(x, y, rp[lo + int(f * n)])
    return set(pts)


def _ring(s, cx, cy, rx, ry, rp, w=1.2, keep=None):
    """An elliptical ring (wire, chain loop, rim): lit on its top-left arc, shaded bottom-right."""
    pts = set()
    for y in range(int(cy - ry - 2), int(cy + ry + 3)):
        for x in range(int(cx - rx - 2), int(cx + rx + 3)):
            d = math.hypot((x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry)
            if abs(d - 1.0) * min(rx, ry) <= w / 2 + 0.25 and (keep is None or keep(x, y)):
                pts.add((x, y))
    top = len(rp) - 1
    for (x, y) in pts:
        l = (-(x + 0.5 - cx) / rx - (y + 0.5 - cy) / ry)
        s.put(x, y, rp[top - 1] if l > 0.6 else rp[top - 2] if l > -0.2 else rp[1] if l > -0.9 else rp[0])
    return pts


def _cord(s, pts, rp, twist=True):
    """A cord along a polyline, alternating two shades so it reads twisted."""
    out = []
    for i in range(len(pts) - 1):
        for p in line_pts(*pts[i], *pts[i + 1]):
            if p not in out:
                out.append(p)
    for k, p in enumerate(out):
        s.put(*p, rp[2] if (k % 2 or not twist) else rp[1])
    return out


def _digit(s, d, ox, oy, c, lip=None):
    rows = DIGITS[d]
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch == "#":
                s.put(ox + i, oy + j, c)
    if lip is not None:
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch == "#" and (j + 1 >= len(rows) or rows[j + 1][i] != "#") and s.get(ox + i, oy + j + 1) not in (c, None):
                    s.put(ox + i, oy + j + 1, lip)


def _done(s, *ramps):
    R.finish_item(s, *ramps)
    return np.array(s.image())


def bone_charm():
    """A small bone skull hanging from a leather thong between two red beads."""
    s = Sprite(32)
    _ring(s, 15.5, 7.0, 5.5, 5.5, LEATHER, w=1.3, keep=lambda x, y: y <= 9)
    for cx in (10.0, 21.0):
        _ball(s, ellipse_set(cx, 10.5, 1.7, 1.7), REDR, cx, 10.5, 1.7, 1, 4)
    cran = ellipse_set(15.5, 17.0, 6.2, 5.6)
    jaw = {(x, y) for x in range(12, 20) for y in range(20, 26)} - {(12, 25), (19, 25)}
    _part(s, jaw, BONE, 1, 3)
    _ball(s, cran, BONE, 15.5, 17.0, 6.2, 1, 5)
    for (ex, ey) in ((12, 16), (17, 16)):
        for (dx, dy) in ((0, 0), (1, 0), (0, 1), (1, 1), (2, 1)):
            s.put(ex + dx, ey + dy, VOIDC)
        s.put(ex, ey + 2, BONE[5])
    s.put(15, 19, BONE[0])
    s.put(16, 19, BONE[0])
    for x in range(12, 20):
        s.put(x, 22, BONE[0])
        if x % 2:
            s.put(x, 23, BONE[0])
            s.put(x, 24, BONE[0])
    return _done(s, BONE, LEATHER, REDR)


def chappy_keychain():
    """Chappy the rabbit keychain: a round white head with two long splayed ears (a pink line inside each),
    dot eyes with a glint, a blush and a small mouth, hanging from a steel key ring."""
    s = Sprite(32)
    wht = R.soft_ramp("eeeae6", 6, spread=0.28, at=3)
    pink = R.soft_ramp("f0a0b4", 4, spread=0.35, at=2)
    _ring(s, 6.5, 5.5, 4.2, 4.2, STEEL, w=1.3)
    for (x, y) in line_pts(10, 8, 12, 11):
        s.put(x, y, STEEL[3])
    for (bx, lean) in ((13.5, 0.4), (20.5, -0.4)):
        ear = set()
        inner = set()
        for y in range(2, 15):
            xc = bx + (y - 14) * lean
            hw = 2.2 if 4 <= y <= 12 else 1.4
            ear |= {(x, y) for x in range(int(round(xc - hw)), int(round(xc + hw)) + 1)}
            if 5 <= y <= 11:
                inner.add((int(round(xc)), y))
        _part(s, ear, wht, 2, 5)
        for p in inner:
            s.put(*p, pink[2] if p[1] < 9 else pink[1])
    head = ellipse_set(17.0, 21.0, 8.0, 7.0)
    _ball(s, head, wht, 17.0, 21.0, 8.0, 1, 5)
    eye = R.ink(wht[0], keep=0.25)
    for (x, y) in ((13, 19), (13, 20), (20, 19), (20, 20)):
        s.put(x, y, eye)
    s.put(13, 19, C("ffffff"))
    s.put(20, 19, C("ffffff"))
    for (x, y) in ((11, 22), (12, 22), (22, 22), (23, 22)):
        s.put(x, y, pink[2])
    for (x, y) in ((16, 22), (17, 22), (15, 23), (18, 23)):
        s.put(x, y, pink[1] if y == 22 else eye)
    return _done(s, wht, pink, STEEL)


def _sigil_plate(s, shape, accent):
    _part(s, shape, BONE, 1, 5, curve=0.25)
    for (x, y) in shape:                                     # a coloured inlay just inside the rim
        inside = all((x + dx, y + dy) in shape for dx, dy in N4)
        ring = any((x + dx * 2, y + dy * 2) not in shape for dx, dy in N4)
        if inside and ring:
            s.put(x, y, accent[2])


def espada_sigil_1():
    """Espada 1 (Stark): a round bone medallion crowned by a broken row of teeth, a pale blue inlay ring and
    a big blue 1."""
    s = Sprite(32)
    acc = R.soft_ramp("7c9ccc", 5, spread=0.45, at=2)
    disc = ellipse_set(15.5, 18.0, 9.5, 9.5)
    crown = set()
    for i, x0 in enumerate(range(7, 24, 4)):
        h = 6 if i % 2 == 0 else 4
        crown |= poly_set([(x0, 12), (x0 + 1.5, 12 - h), (x0 + 3, 12)])
    _part(s, crown, BONE, 2, 5)
    _sigil_plate(s, disc, acc)
    _digit(s, "1", 13, 15, acc[0], acc[4])
    return _done(s, BONE, acc)


def espada_sigil_4():
    """Espada 4 (Ulquiorra): a small oval bone plate between two spread black bat wings with scalloped
    trailing edges, green inlay, a green 4 and a green tear line under it."""
    s = Sprite(32)
    acc = R.soft_ramp("3cae64", 5, spread=0.45, at=2)
    wing = R.soft_ramp("2a2834", 5, spread=0.6, at=2)
    for side in (-1, 1):
        pts = [(15.5 + side * 4, 9), (15.5 + side * 14, 5), (15.5 + side * 13.5, 13), (15.5 + side * 11.5, 15),
               (15.5 + side * 10, 18), (15.5 + side * 7, 17), (15.5 + side * 4, 21)]
        w = poly_set(pts)
        _part(s, w, wing, 0, 3 if side < 0 else 2)
        for k in range(3):                                   # wing ribs
            for (x, y) in line_pts(int(15.5 + side * 5), 11, int(15.5 + side * (13 - k * 2)), 6 + k * 4):
                if (x, y) in w:
                    s.put(x, y, wing[4] if side < 0 else wing[3])
    plate = ellipse_set(15.5, 15.0, 5.6, 8.0)
    _sigil_plate(s, plate, acc)
    _digit(s, "4", 13, 11, acc[0], acc[4])
    for y in range(19, 23):
        s.put(14, y, acc[3])
    return _done(s, BONE, acc, wing)


def espada_sigil_5():
    """Espada 5 (Nnoitra): a bone crescent like the blades of Santa Teresa, purple inlay along its inner
    curve, a purple 5 sitting in the crescent's hollow, a hanging loop on top."""
    s = Sprite(32)
    acc = R.soft_ramp("8a54c8", 5, spread=0.45, at=2)
    outer = ellipse_set(14.5, 16.5, 11.0, 12.0)
    inner = ellipse_set(19.5, 15.5, 9.0, 10.5)
    cres = outer - inner
    _part(s, cres, BONE, 1, 5, curve=0.2)
    for (x, y) in cres:
        if any((x + dx, y + dy) in inner for dx, dy in N4):
            s.put(x, y, acc[2])
    _ring(s, 11.0, 4.0, 2.2, 2.2, STEEL, w=1.2)
    _digit(s, "5", 17, 12, acc[1], None)
    for (x, y) in list(s.px):
        if s.get(x, y) == acc[1]:
            if (x + 1, y + 1) not in s.px:
                s.put(x + 1, y + 1, acc[0])
    return _done(s, BONE, acc, STEEL)


def espada_sigil_6():
    """Espada 6 (Grimmjow): the jawbone fragment of his mask, a curved bone jaw with a row of upward teeth,
    and under it a small bone tag on two rings with a blue inlay and a blue 6."""
    s = Sprite(32)
    acc = R.soft_ramp("3a8ee0", 5, spread=0.45, at=2)
    jaw = set()
    for x in range(3, 29):
        yc = 10 + int(round(((x - 15.5) / 12.5) ** 2 * -4)) + 4
        jaw |= {(x, y) for y in range(yc - 2, yc + 2)}
    _part(s, jaw, BONE, 1, 5, light=(1.0, 0.5))
    for x in range(5, 27, 3):
        yc = 10 + int(round(((x - 15.5) / 12.5) ** 2 * -4)) + 4
        for (dx, dy, k) in ((0, -3, 5), (1, -3, 4), (0, -4, 5), (1, -4, 3), (0, -5, 4)):
            if dy == -5 and x % 2:
                continue
            s.put(x + dx, yc + dy, BONE[k])
    tag = {(x, y) for x in range(11, 21) for y in range(19, 30)} - {(11, 19), (20, 19), (11, 29), (20, 29)}
    _sigil_plate(s, tag, acc)
    for x in (13, 18):
        s.put(x, 16, STEEL[4])
        s.put(x, 17, STEEL[2])
        s.put(x, 18, STEEL[1])
    _digit(s, "6", 14, 21, acc[0], acc[4])
    return _done(s, BONE, acc, STEEL)


def fang_necklace():
    """A deep loop of leather cord with five ivory fangs hanging point-down, red beads between them."""
    s = Sprite(32)
    ivory = R.soft_ramp("e2dac8", 5, spread=0.32, at=3)
    pts = [(1, 3), (5, 10), (10, 15), (15, 17), (16, 17), (21, 15), (26, 10), (30, 3)]
    _cord(s, pts, LEATHER)
    for (x, y, ln) in ((7, 12, 7), (11, 15, 8), (15, 17, 10), (20, 15, 8), (24, 12, 7)):
        for j in range(ln):
            w = 1 if j < ln - 3 else 0
            for i in range(-w, w + 1):
                s.put(x + i, y + 1 + j, ivory[4 if i < 0 else 3 if i == 0 else 1] if j < ln - 1 else ivory[2])
        s.put(x, y, ivory[4])
    for (x, y) in ((9, 14), (13, 17), (18, 17), (22, 14)):
        s.put(x, y, REDR[3])
        s.put(x, y + 1, REDR[1])
    return _done(s, ivory, LEATHER, REDR)


def fullbring_focus():
    """A four-pointed silver star on a gold chain, a green gem set in its centre."""
    s = Sprite(32)
    gem = R.soft_ramp("38b850", 5, spread=0.5, at=2)
    for (a, b) in (((6, 0), (15, 9)), ((25, 0), (16, 9))):
        for k, (x, y) in enumerate(line_pts(*a, *b)):
            s.put(x, y, GOLDR[4] if k % 2 else GOLDR[2])
    star = poly_set([(15.5, 9), (18, 16), (27, 18.5), (18, 21), (15.5, 30), (13, 21), (4, 18.5), (13, 16)])
    _part(s, star, STEEL, 1, 5, curve=0.2)
    for (x, y) in line_pts(15, 10, 15, 29) + line_pts(5, 18, 26, 18):
        if s.get(x, y) in STEEL:
            s.put(x, y, R.step(STEEL, s.get(x, y), 1))     # the lit ridge of each point
    g = ellipse_set(15.5, 18.5, 2.6, 2.6)
    _ball(s, g, gem, 15.5, 18.5, 2.6, 0, 4)
    for (x, y) in g:
        if any((x + dx, y + dy) not in g for dx, dy in N4):
            s.put(x, y, GOLDR[3] if x + y < 34 else GOLDR[1])
    return _done(s, STEEL, GOLDR, gem)


def hell_butterfly():
    """Jigokucho, the Hell Butterfly: black wings spread flat, a magenta-violet band along the forewing tips
    and spots on the hind wings (opaque soft steps), a slim body and two antennae with violet tips."""
    s = Sprite(32)
    wing = R.soft_ramp("2a2434", 5, spread=0.55, at=2)
    mag = R.soft_ramp("b040c0", 4, spread=0.45, at=1)
    fore = poly_set([(15, 11), (9, 5), (3, 3), (1, 6), (3, 11), (7, 15), (14, 16)])
    hind = poly_set([(15, 16), (8, 16), (4, 19), (4, 23), (7, 25), (6, 30), (9, 27), (12, 24), (15, 20)])
    left = {p for p in fore | hind if p[0] <= 14}
    R.soft_shade(s, left, wing, 0, 3)
    R.rim_light(s, left, wing)
    for (x, y) in left:
        s.put(31 - x, y, R.step(wing, s.get(x, y), -1) if s.get(x, y) != wing[0] else wing[0])
    for (x, y) in line_pts(14, 11, 4, 5) + line_pts(14, 17, 6, 22):
        if (x, y) in left:
            s.put(x, y, wing[0])
            s.put(31 - x, y, wing[0])
    for (x, y, k) in ((3, 5, 3), (4, 5, 2), (2, 6, 2), (2, 7, 1), (3, 8, 2), (5, 4, 3), (6, 5, 2), (3, 9, 1),
                      (6, 19, 3), (5, 20, 2), (6, 21, 1), (6, 24, 2), (7, 25, 1), (7, 27, 2)):
        s.put(x, y, mag[k])
        s.put(31 - x, y, mag[max(0, k - 1)])
    for y in range(9, 25):
        s.put(15, y, wing[3])
        s.put(16, y, wing[1])
    s.line(15, 8, 12, 3, wing[2])
    s.line(16, 8, 19, 3, wing[2])
    s.put(12, 2, mag[3])
    s.put(19, 2, mag[2])
    return _done(s, wing, mag)


def hogyoku():
    """The Hogyoku: a small glowing violet orb held in a dark iron setting, four claws reaching down over it
    from a capped top and two gripping it from below, a loop on the cap."""
    s = Sprite(32)
    orb = R.soft_ramp("7a48d0", 6, spread=0.55, hue=0.02, at=2)
    iron = R.soft_ramp("3e3a4a", 5, spread=0.5, at=2)
    _ring(s, 15.5, 3.0, 2.4, 2.2, iron, w=1.2)
    o = ellipse_set(15.5, 17.0, 9.0, 9.0)
    _ball(s, o, orb, 15.5, 17.0, 9.0, 0, 4)
    for (x, y) in ellipse_set(13.0, 14.0, 2.4, 2.4):
        s.put(x, y, orb[5])
    s.put(12, 13, C("ffffff"))
    cap = {(x, y) for x in range(12, 20) for y in range(6, 9)}
    _part(s, cap, iron, 1, 4)
    prongs = ([(12, 8), (9, 11), (8, 15)], [(14, 8), (13, 11), (12, 13)], [(17, 8), (18, 11), (19, 13)],
              [(19, 8), (22, 11), (23, 15)], [(9, 22), (11, 25), (13, 26)], [(22, 22), (20, 25), (18, 26)])
    for pr in prongs:
        for i in range(len(pr) - 1):
            for (x, y) in line_pts(*pr[i], *pr[i + 1]):
                l = (-(x - 15.5) - (y - 17.0)) / 9.0
                s.put(x, y, iron[4] if l > 0.4 else iron[3] if l > -0.2 else iron[2])
                if (x + 1, y) in o and s.get(x + 1, y) in orb:
                    s.put(x + 1, y, iron[0])                  # the prong's shadow on the orb
    return _done(s, orb, iron)


def kenpachi_bells():
    """Kenpachi's hair bells: three little gold bells hanging on a black cord, each a lit dome with a flared
    lip, a dark slit and the clapper ball under it."""
    s = Sprite(32)
    _cord(s, [(1, 8), (8, 11), (16, 12), (24, 11), (30, 8)], BLACK)
    for (cx, top) in ((7.5, 12), (15.5, 13), (23.5, 12)):
        dome = {(x, y) for (x, y) in ellipse_set(cx, top + 4.0, 3.6, 4.0) if y <= top + 5}
        lip = {(x, y) for x in range(int(cx - 4), int(cx + 5)) for y in (top + 6, top + 7)}
        bell = dome | lip
        _ball(s, bell, GOLDR, cx, top + 3.5, 4.4, 1, 5)
        for x in range(int(cx - 4), int(cx + 5)):
            s.put(x, top + 7, GOLDR[1])
        s.put(int(cx), top + 5, GOLDR[0])
        s.put(int(cx), top + 8, GOLDR[2])
        s.put(int(cx), top - 0, GOLDR[4])
        s.put(int(cx), top - 1, BLACK[2])
    return _done(s, GOLDR, BLACK)


def kenpachi_eyepatch():
    """Kenpachi's eyepatch: a rounded black leather patch on a thin strap, a gold rim round it and a small
    gold stud, a soft sheen on the leather."""
    s = Sprite(32)
    lea = R.soft_ramp("34303e", 5, spread=0.55, at=2)
    _cord(s, [(0, 9), (8, 12), (24, 12), (31, 9)], BLACK, twist=False)
    patch = poly_set([(8, 13), (23, 13), (25, 16), (22, 23), (16, 26), (10, 23), (7, 17)])
    _part(s, patch, lea, 0, 3, curve=0.2)
    for (x, y) in patch:
        if any((x + dx, y + dy) not in patch for dx, dy in N4):
            s.put(x, y, GOLDR[4] if (x + y) < 30 else GOLDR[2])
    for (x, y) in ((11, 16), (12, 15), (13, 15)):
        s.put(x, y, lea[4])
    s.put(16, 19, GOLDR[5])
    s.put(17, 20, GOLDR[1])
    return _done(s, lea, GOLDR, BLACK)


def lieutenants_badge():
    """The Fukutaicho armband: a white cloth band round the arm (folds at the ends) with the wooden badge
    tied on it, a black division stroke and a pink flower painted on the wood."""
    s = Sprite(32)
    wht = R.soft_ramp("e8e6e2", 5, spread=0.25, at=2)
    wood = R.soft_ramp("c8a070", 5, spread=0.35, at=2)
    pink = R.soft_ramp("e87898", 3, spread=0.35)
    band = {(x, y) for x in range(1, 31) for y in range(12, 20)}
    R.soft_shade(s, band, wht, 1, 3, light=(0.3, 1.0))
    for x in range(1, 31):
        s.put(x, 12, wht[4])
        s.put(x, 19, wht[0])
    for x in (4, 27):
        for y in range(13, 19):
            s.put(x, y, wht[0])
            s.put(x + 1, y, wht[4])
    plate = {(x, y) for x in range(10, 22) for y in range(6, 27)} - {(10, 6), (21, 6), (10, 26), (21, 26)}
    _part(s, plate, wood, 1, 4, curve=0.2)
    ink_ = R.ink(wood[0], keep=0.3)
    for (x, y) in ((15, 9), (16, 9), (15, 10), (14, 11), (17, 11), (15, 12), (16, 12), (16, 13)):
        s.put(x, y, ink_)
    for (x, y, k) in ((15, 17), (16, 17), (14, 18), (15, 18), (16, 18), (17, 18), (15, 19), (16, 19)) and \
            ((15, 17, 2), (16, 17, 1), (14, 18, 2), (15, 18, 1), (16, 18, 0), (17, 18, 1), (15, 19, 1), (16, 19, 0)):
        s.put(x, y, pink[k])
    s.put(15, 18, GOLDR[5])
    for y in range(21, 25):
        s.put(15, y, wood[0])
    return _done(s, wood, wht, pink)


def limiter_seal():
    """Gentei Reiin, the spirit limiter: a stamped seal with an eight-petal red rim round a gold centre,
    a dark limiter mark across it, lit from the top-left."""
    s = Sprite(32)
    cx, cy = 15.5, 15.5
    pet = set()
    for k in range(8):
        a = math.radians(k * 45 + 22.5)
        pet |= ellipse_set(cx + 9.0 * math.cos(a), cy + 9.0 * math.sin(a), 4.2, 4.2)
    pet |= ellipse_set(cx, cy, 10.0, 10.0)
    _ball(s, pet, REDR, cx, cy, 13.0, 0, 4)
    for k in range(8):                                       # creases between the petals
        a = math.radians(k * 45)
        for t in range(9, 13):
            s.put(int(cx + t * math.cos(a)), int(cy + t * math.sin(a)), REDR[0])
    core = ellipse_set(cx, cy, 6.0, 6.0)
    _ball(s, core, GOLDR, cx, cy, 6.0, 1, 5)
    for (x, y) in core:
        if any((x + dx, y + dy) not in core for dx, dy in N4):
            s.put(x, y, GOLDR[1] if x + y > 31 else GOLDR[5])
    mk = R.ink(GOLDR[0], keep=0.4)
    for (x, y) in line_pts(12, 15, 19, 15) + line_pts(15, 12, 15, 19) + line_pts(13, 18, 18, 13):
        s.put(x, y, mk)
    return _done(s, REDR, GOLDR)


def mask_fragment_charm():
    """A broken piece of Ichigo's Hollow mask worn as a charm: the right half of the skull (the red stripes,
    the socket with its yellow iris, the grin), jagged on the broken side, hung from a black cord threaded
    through a drilled hole."""
    import items  # noqa: E402  (the pilot mask, so the fragment matches it exactly)
    m = items.hollow_mask()
    bone = R.soft_ramp("e8e4da", 6, spread=0.30, hue=0.02, sat=0.04, at=3)
    zig = (0, 2, 1, 3, 1, 2, 0, 1)
    ink_bone = R.ink(bone[0])
    s = Sprite(32)
    for (x, y), c in m.px.items():
        if x >= 14 - zig[y % 8] and c[:3] != ink_bone[:3] and y + 3 < 32:
            s.put(x - 6, y + 3, c)
    for (x, y) in list(s.px):
        if (x - 1, y) not in s.px and s.get(x, y) in bone:
            s.put(x, y, bone[2])
    for (x, y) in ((14, 6), (15, 6)):
        s.put(x, y, None)
    _cord(s, [(14, 6), (12, 3), (13, 0)], BLACK)
    _cord(s, [(15, 6), (18, 3), (19, 0)], BLACK)
    return _done(s, bone, R.soft_ramp("c42222", 5, spread=0.36, hue=0.02, sat=0.05, at=2), BLACK)


def omamori():
    """An omamori charm: a red brocade pouch with a rounded top, a gold woven pattern border, a pale panel
    with dark brush strokes, and the gold cord tied in a knot and loop above it."""
    s = Sprite(32)
    red = R.soft_ramp("b82424", 6, spread=0.45, at=2)
    pan = R.soft_ramp("efe2c0", 3, spread=0.25)
    body = {(x, y) for x in range(9, 23) for y in range(9, 29)}
    body -= {(9, 9), (10, 9), (21, 9), (22, 9), (9, 10), (22, 10)}
    _part(s, body, red, 1, 4, curve=0.2)
    for (x, y) in body:
        if (x + y) % 4 == 0 and (x in (10, 21) or y in (10, 27)):
            s.put(x, y, GOLDR[4])
    panel = {(x, y) for x in range(13, 19) for y in range(13, 26)}
    for (x, y) in panel:
        s.put(x, y, pan[2] if x < 18 and y < 25 else pan[0])
    ink_ = R.ink(red[0], keep=0.35)
    for (x, y) in ((15, 15), (16, 15), (15, 16), (14, 17), (16, 17), (15, 19), (16, 19), (15, 20), (15, 22), (16, 22), (14, 23), (16, 23)):
        s.put(x, y, ink_)
    _ring(s, 15.5, 4.0, 3.2, 3.2, GOLDR, w=1.2)
    for (x, y, k) in ((14, 8, 4), (15, 8, 3), (16, 8, 3), (17, 8, 2), (15, 7, 4), (16, 7, 3)):
        s.put(x, y, GOLDR[k])
    return _done(s, red, GOLDR, pan)


def quincy_cross():
    """The Quincy cross (pentacle): a silver-blue ring with a five-pointed star drawn inside it in crisp lit
    lines, hung from a small ring and two chain links."""
    s = Sprite(32)
    qb = R.soft_ramp("8ab4e0", 6, spread=0.5, hue=0.02, at=2)
    cx, cy, r = 15.5, 18.0, 9.5
    _ring(s, cx, cy, r, r, qb, w=2.0)
    pts = [(cx + (r - 1.0) * math.cos(math.radians(-90 + 144 * k)), cy + (r - 1.0) * math.sin(math.radians(-90 + 144 * k))) for k in range(6)]
    for i in range(5):
        for (x, y) in line_pts(int(round(pts[i][0])), int(round(pts[i][1])), int(round(pts[i + 1][0])), int(round(pts[i + 1][1]))):
            s.put(x, y, qb[5] if (x + y) < cx + cy else qb[3])
    _ring(s, 15.5, 6.0, 1.8, 1.8, STEEL, w=1.2)
    _ring(s, 15.5, 2.5, 1.2, 1.8, STEEL, w=1.0)
    return _done(s, qb, STEEL)


def reishi_ward():
    """A shide ward: a folded white paper streamer stepping down in a zig-zag, hung from a blue Reishi bead
    on a short cord, a blue seal mark on its first fold."""
    s = Sprite(32)
    pap = R.soft_ramp("ece8dc", 5, spread=0.25, at=2)
    blue = R.soft_ramp("4aa0e0", 4, spread=0.45, at=1)
    _cord(s, [(15, 0), (15, 3)], LEATHER)
    _ball(s, ellipse_set(15.5, 5.5, 2.4, 2.4), blue, 15.5, 5.5, 2.4, 0, 3)
    steps = [(11, 8, 20, 12), (14, 13, 23, 17), (9, 18, 18, 22), (13, 23, 22, 27)]
    for i, (x0, y0, x1, y1) in enumerate(steps):
        seg = {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}
        _part(s, seg, pap, 1 if i % 2 else 2, 3 if i % 2 else 4)
        for x in range(x0, x1 + 1):
            s.put(x, y0, pap[0] if i else pap[4])           # the fold above each step in shadow
    for (x, y) in ((14, 10), (15, 10), (16, 10), (15, 9), (15, 11)):
        s.put(x, y, blue[2])
    s.put(16, 28, pap[1])
    s.put(17, 29, pap[2])
    return _done(s, pap, blue, LEATHER)


def sekkiseki_pendant():
    """A Sekkiseki pendant: a white six-sided stone pointing down, its facets lit from the top-left, bound
    in two turns of copper wire, hung from a cord loop."""
    s = Sprite(32)
    stone = R.soft_ramp("e2e0dc", 6, spread=0.3, at=3)
    cop = R.soft_ramp("c47a3c", 4, spread=0.45, at=1)
    _ring(s, 15.5, 4.5, 3.0, 3.6, LEATHER, w=1.2)
    gem = poly_set([(12, 8), (19, 8), (22, 13), (20, 24), (15.5, 30), (11, 24), (9, 13)])
    for (x, y) in gem:
        k = 5 if x < 13 else 4 if x < 16 else 3 if x < 19 else 2
        if y > 24:
            k -= 1
        s.put(x, y, stone[max(0, k)])
    R.rim_light(s, gem, stone)
    R.shade_edge(s, gem, stone)
    for (a, b) in (((9, 14), (22, 18)), ((10, 21), (21, 17))):
        for (x, y) in line_pts(*a, *b):
            if (x, y) in gem:
                s.put(x, y, cop[3] if x < 16 else cop[1])
    return _done(s, stone, cop, LEATHER)


def soul_chain_link():
    """The Chain of Fate: a riveted hex plate at the top left, links alternating flat ring and edge-on bar
    down the diagonal, the last ring snapped open; steel in close soft shades, a few rust specks."""
    s = Sprite(32)
    st, ru = STEEL, R.soft_ramp("9a5c40", 3, spread=0.35)
    cx, cy, Rr = 6.0, 6.0, 4.6
    hexa = {(x, y) for y in range(12) for x in range(12)
            if max(abs(x - cx) * 0.866 + abs(y - cy) * 0.5, abs(y - cy)) <= Rr * 0.9}
    _part(s, hexa, st, 1, 4)
    for a in range(6):
        rx, ry = cx + 2.9 * math.cos(math.radians(30 + 60 * a)), cy + 2.9 * math.sin(math.radians(30 + 60 * a))
        s.put(round(rx), round(ry), st[5] if a in (3, 4) else st[0])
    for (x, y) in ellipse_set(cx, cy, 1.6, 1.6):
        s.put(x, y, st[5] if x + y < cx + cy else st[1])
    d = (1 / math.sqrt(2), 1 / math.sqrt(2))
    for k, (lx, ly) in enumerate([(9.8 + 4.4 * k, 9.8 + 4.4 * k) for k in range(5)]):
        if k % 2 == 1:
            for t in range(-2, 3):
                for w in (-0.5, 0.5):
                    s.put(round(lx + d[0] * t - d[1] * w), round(ly + d[1] * t + d[0] * w), st[4] if w < 0 else st[1])
            continue
        for y in range(int(ly) - 6, int(ly) + 7):
            for x in range(int(lx) - 6, int(lx) + 7):
                u = (x - lx) * d[0] + (y - ly) * d[1]
                v = -(x - lx) * d[1] + (y - ly) * d[0]
                e = math.hypot(u / 4.0, v / 3.0)
                if 0.5 <= e <= 1.0:
                    if k == 4 and u > 1.2 and v > -0.5:
                        continue
                    l = (-(x - lx) - (y - ly)) / 5.6
                    c = st[5] if l > 0.45 else st[4] if l > 0.0 else st[2] if l > -0.45 else st[1]
                    if (x * 7 + y * 3) % 13 == 0:
                        c = ru[1]
                    s.put(x, y, c)
    return _done(s, st, ru)


def substitute_badge():
    """The Substitute Shinigami badge: a wooden plaque with a pointed foot, wood grain in long soft streaks,
    a lit bevel; the burned emblem of a skull with flames behind it and a crossed X; a red cord loop on top."""
    s = Sprite(32)
    wood = R.soft_ramp("c08850", 6, spread=0.4, hue=0.02, at=3)
    burn = R.soft_ramp("4a2a14", 3, spread=0.45)
    shape = poly_set([(5, 8), (26, 8), (26, 20), (15.5, 29.5), (5, 20)])
    for (x, y) in shape:
        g = math.sin(y * 1.1 + math.sin(x * 0.35) * 1.4)
        s.put(x, y, wood[3] if g > 0.35 else wood[2] if g > -0.6 else wood[1])
    R.rim_light(s, shape, wood, k=2)
    R.shade_edge(s, shape, wood)
    for (x, y) in line_pts(8, 11, 23, 26) + line_pts(23, 11, 8, 26):
        if (x, y) in shape:
            s.put(x, y, burn[2])
    flame = ["....f.....", "..f.ff..f.", "..ff.ff.f.", ".fff.fffff", ".ffffffff."]
    skull = ["..kkkkk..", ".kkkkkkk.", "kkkkkkkkk", "kkwwkwwkk", "kkwwkwwkk", "kkkkwkkkk", ".kkkkkkk.", "..kwkwk..", "..kkkkk.."]
    s.stamp(flame, {"f": burn[2]}, 11, 9)
    s.stamp(skull, {"k": burn[0], "w": wood[2]}, 11, 13)
    _ring(s, 15.5, 5.0, 3.0, 3.6, REDR, w=1.3, keep=lambda x, y: y <= 7)
    return _done(s, wood, burn, REDR)


HANDMADE = {
    "bone_charm": bone_charm, "chappy_keychain": chappy_keychain,
    "espada_sigil_1": espada_sigil_1, "espada_sigil_4": espada_sigil_4,
    "espada_sigil_5": espada_sigil_5, "espada_sigil_6": espada_sigil_6,
    "fang_necklace": fang_necklace, "fullbring_focus": fullbring_focus, "hell_butterfly": hell_butterfly,
    "hogyoku": hogyoku, "kenpachi_bells": kenpachi_bells, "kenpachi_eyepatch": kenpachi_eyepatch,
    "lieutenants_badge": lieutenants_badge, "limiter_seal": limiter_seal,
    "mask_fragment_charm": mask_fragment_charm, "omamori": omamori, "quincy_cross": quincy_cross,
    "reishi_ward": reishi_ward, "sekkiseki_pendant": sekkiseki_pendant, "soul_chain_link": soul_chain_link,
    "substitute_badge": substitute_badge,
}




def main(ids=None):
    ids = ids or list(wd.BUILDERS)
    for i in ids:
        if i in HANDMADE:
            Image.fromarray(HANDMADE[i](), "RGBA").save(os.path.join(ITEM_DIR, i + ".png"))
            continue
        Image.fromarray(finish(render(i)), "RGBA").save(os.path.join(ITEM_DIR, i + ".png"))
    contact(list(wd.BUILDERS), os.path.join(PREVIEW_DIR, "charm_icons.png"))
    print("charm icons", len(ids))


if __name__ == "__main__":
    main(sys.argv[1:] or None)
