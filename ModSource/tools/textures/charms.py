"""Inventory icons (32x32) for the 22 charms, drawn from the SAME sculpted geometry as the worn
models (tools/models/items/worn_designs.py, icon=True variant), so icon and worn model always agree.

    python ModSource/tools/textures/charms.py

Run after faction_items.py / items.py / goods.py: it overwrites the charm icons they draw.
Each icon: the model rendered in a slight three-quarter view, lit from the top left like every other
sprite, at 4x and reduced to 32x32 by picking the most covered texel colour per pixel (no blur), then
quantised a little, given a dark 1-px outline and a rim highlight. Also writes the 8x labelled
contact sheet tools/preview/charm_icons.png.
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


def chain_icon():
    """Chain of Fate drawn pixel by pixel (thin links do not survive the 4x reduction): riveted hex plate
    top left, links alternating flat ring / edge-on bar down the diagonal, the last ring snapped open."""
    import math
    from pixlib import Sprite, C as col, ellipse_set
    ST = [col(h) for h in ("f4f8fa", "d2dce4", "aab6c2", "8692a0", "64707e", "46505c")]
    RU = [col(h) for h in ("c88a64", "9a5c40", "6c3c26")]
    s = Sprite(32)

    def shade(x, y, cx, cy, r):
        l = (-(x - cx) - (y - cy)) / (r * 1.414)
        return ST[1] if l > 0.45 else ST[2] if l > 0.0 else ST[3] if l > -0.45 else ST[4]
    # plate
    cx, cy, R = 6.0, 6.0, 4.6
    hexa = set()
    for y in range(32):
        for x in range(32):
            dx, dy = x - cx, y - cy
            if max(abs(dx) * 0.866 + abs(dy) * 0.5, abs(dy)) <= R * 0.9:
                hexa.add((x, y))
    for (x, y) in hexa:
        s.put(x, y, shade(x, y, cx, cy, R))
    for a in range(6):
        rx, ry = cx + 2.9 * math.cos(math.radians(30 + 60 * a)), cy + 2.9 * math.sin(math.radians(30 + 60 * a))
        s.put(round(rx), round(ry), ST[0] if a in (3, 4) else ST[5])
    for (x, y) in ellipse_set(cx, cy, 1.6, 1.6):
        s.put(x, y, ST[0] if x + y < cx + cy else ST[3])
    d = (1 / math.sqrt(2), 1 / math.sqrt(2))
    centres = [(9.8 + 4.4 * k, 9.8 + 4.4 * k) for k in range(5)]
    for k, (lx, ly) in enumerate(centres):
        if k % 2 == 1:          # edge-on: a bar along the diagonal
            for t in range(-2, 3):
                for w in (-0.5, 0.5):
                    x, y = lx + d[0] * t - d[1] * w, ly + d[1] * t + d[0] * w
                    s.put(round(x), round(y), ST[1] if w < 0 else ST[3])
            continue
        for y in range(int(ly) - 6, int(ly) + 7):
            for x in range(int(lx) - 6, int(lx) + 7):
                u = (x - lx) * d[0] + (y - ly) * d[1]
                v = -(x - lx) * d[1] + (y - ly) * d[0]
                e = math.hypot(u / 4.0, v / 3.0)
                if 0.5 <= e <= 1.0:
                    if k == 4 and u > 1.2 and v > -0.5:
                        continue        # snapped open
                    c = shade(x, y, lx, ly, 4)
                    if (x * 7 + y * 3) % 11 == 0:
                        c = RU[1]
                    s.put(x, y, c)
    s.outline(None, keep=0.3)
    return np.array(s.image())


HANDMADE = {"soul_chain_link": chain_icon}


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
