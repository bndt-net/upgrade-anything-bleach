"""Offline mock-up of the skill tree screen, for looking at the layout without starting the game.

    python ModSource/tools/textures/skill_tree_mock.py [out.png]

Reproduces SkillTreeScreen's layout (virtual canvas 427 x 240 drawn at 3x = 1280 x 720), its lattice bend of the
grid (outer arts one row lower, odd rows leaning outward), node kinds and states, using the real textures from
textures/gui/skill/ and gui/skill/ui/. The player is the one SkillShots sets up: a level 12 Shikai-stage Soul Reaper in
survival with a few ranks bought. Text is PIL's font, not Minecraft's, so sizes are only close. Default output:
tools/preview/skill_tree_mock.png.
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pixlib import TEX, PREVIEW_DIR  # noqa: E402
from skill_icons import parse  # noqa: E402

K = 3
VW, VH = 427, 240
GX, GY = 56, 54
SIZE = [30, 36, 44, 50]
FRAMES = ["node_small", "node_tech", "node_key", "node_core"]
UI = os.path.join(TEX, "gui", "skill", "ui")
SK = os.path.join(TEX, "gui", "skill")
GOLD, TEXT, DIM, FAINT, BAD, WARN, VIOLET, ACCENT = (0xFFD75E, 0xE8ECFF, 0x9AA2C4, 0x626A8C, 0xFF6A6A, 0xE0A040, 0xC77DFF, 0x5FB8E8)

RANKS = {"hh_swift": 3, "hh_cost": 2, "zj_basics": 1, "hk_conditioning": 4, "kd_pool": 1, "kd_hado": 1, "hl_instinct": 1}
LEVEL, EARNED = 12, 1 + 12 + 2

_cache = {}


def tex(path):
    if path not in _cache:
        _cache[path] = Image.open(path).convert("RGBA")
    return _cache[path]


def rgb(c):
    return ((c >> 16) & 255, (c >> 8) & 255, c & 255)


def tinted(im, color, alpha=1.0):
    r, g, b = rgb(color)
    px = im.copy()
    data = [(p[0] * r // 255, p[1] * g // 255, p[2] * b // 255, int(p[3] * alpha)) for p in px.getdata()]
    px.putdata(data)
    return px


class Canvas:
    def __init__(self):
        # a stand-in for the world behind the screen: sky over grass
        self.im = Image.new("RGBA", (VW * K, VH * K), (120, 160, 210, 255))
        d = ImageDraw.Draw(self.im)
        d.rectangle((0, VH * K * 0.62, VW * K, VH * K), fill=(70, 110, 50, 255))
        self.font = {s: ImageFont.load_default(size=s) for s in (10, 12, 16, 18, 24)}

    def put(self, img, x, y, w, h, color=0xFFFFFF, alpha=1.0, add=False):
        w, h = max(1, int(round(w * K))), max(1, int(round(h * K)))
        src = tinted(img.resize((w, h), Image.NEAREST), color, alpha)
        x, y = int(round(x * K)), int(round(y * K))
        if add:
            base = self.im.crop((x, y, x + w, y + h)).convert("RGBA")
            sp, bp = src.load(), base.load()
            for j in range(h):
                for i in range(w):
                    s = sp[i, j]
                    if s[3]:
                        b = bp[i, j]
                        a = s[3] / 255
                        bp[i, j] = tuple(min(255, int(b[c] + s[c] * a)) for c in range(3)) + (255,)
            self.im.paste(base, (x, y))
        else:
            layer = Image.new("RGBA", self.im.size, (0, 0, 0, 0))
            layer.paste(src, (x, y))
            self.im.alpha_composite(layer)

    def putc(self, img, cx, cy, w, h, **kw):
        self.put(img, cx - w / 2, cy - h / 2, w, h, **kw)

    def rect(self, x, y, w, h, color, alpha=1.0):
        ov = Image.new("RGBA", (max(1, int(w * K)), max(1, int(h * K))), rgb(color) + (int(255 * alpha),))
        self.im.alpha_composite(ov, (int(x * K), int(y * K)))

    def nine(self, name, x, y, w, h, border=8, alpha=1.0):
        src = tex(os.path.join(UI, name + ".png"))
        n = src.size[0]
        t = n // 3
        xs, ys = [x, x + border, x + w - border, x + w], [y, y + border, y + h - border, y + h]
        us = [0, t, n - t, n]
        for j in range(3):
            for i in range(3):
                piece = src.crop((us[i], us[j], us[i + 1], us[j + 1]))
                if xs[i + 1] - xs[i] > 0 and ys[j + 1] - ys[j] > 0:
                    self.put(piece, xs[i], ys[j], xs[i + 1] - xs[i], ys[j + 1] - ys[j], alpha=alpha)

    def text(self, s, x, y, color, size=12, anchor="la"):
        d = ImageDraw.Draw(self.im)
        f = self.font[size]
        d.text((x * K + 1, y * K + 1), s, font=f, fill=(0, 0, 0, 160), anchor=anchor)
        d.text((x * K, y * K), s, font=f, fill=rgb(color) + (255,), anchor=anchor)

    def line(self, x0, y0, x1, y1, width, color, alpha=1.0):
        ov = Image.new("RGBA", self.im.size, (0, 0, 0, 0))
        ImageDraw.Draw(ov).line((x0 * K, y0 * K, x1 * K, y1 * K), fill=rgb(color) + (int(255 * alpha),), width=max(1, int(width * K)))
        self.im.alpha_composite(ov)


def main(out):
    branches, nodes = parse()
    byid = {n["id"]: n for n in nodes}
    c = Canvas()
    c.rect(0, 0, VW, VH, 0x04040C, 0.55)

    def rank(i):
        return min(RANKS.get(i, 0), byid[i]["ranks"])

    spent = sum(rank(i) * byid[i]["cost"] for i in RANKS)
    free = EARNED - spent

    def state(n):
        r = rank(n["id"])
        if r >= n["ranks"]:
            return "MAXED"
        if n["tab"] not in (0, 1):
            return "WRONG"
        if r > 0:
            return "OWNED"
        if n["group"] and any(o["group"] == n["group"] and o["id"] != n["id"] and rank(o["id"]) for o in nodes):
            return "RIVAL"
        if any(rank(q) <= 0 for q in n["requires"]):
            return "REQUIRES"
        if LEVEL < n["level"]:
            return "LEVEL"
        if free < n["cost"]:
            return "POOR"
        return "OPEN"

    def can(n):
        s = state(n)
        return s == "OPEN" or (s == "OWNED" and free >= n["cost"] and LEVEL >= n["level"])

    # header
    c.nine("panel", 8, 6, VW - 16, 25)
    emb = tex(os.path.join(TEX, "gui", "awaken", "reiatsu.png")).crop((0, 0, 48, 48))
    c.putc(emb, 23, 18.5, 20, 20)
    c.text("SKILL TREE", 36, 9.5, TEXT, 24)
    c.text("Reiatsu  ·  Soul Reaper", 36, 20.5, 0x8FCDEF, 12)
    bx, bw = 182, 128
    c.text("SHIKAI", bx, 9.5, GOLD, 24)
    c.text("140 / 600 spirit xp", bx + bw, 12.5, DIM, 12, "ra")
    c.rect(bx - 1, 21, bw + 2, 5, 0x060610, 0.88)
    c.rect(bx, 22, bw, 3, 0x20243A)
    c.rect(bx, 22, bw * 0.23, 3, 0xB07A20)
    c.rect(bx, 22, bw * 0.23, 1, GOLD)
    c.text("LV 12/50", bx + bw + 6, 21, GOLD, 12)
    px = VW - 30
    c.putc(tex(os.path.join(UI, "glow.png")), px, 18.5, 34, 34, color=GOLD, alpha=0.4, add=True)
    c.putc(tex(os.path.join(UI, "node_key.png")), px, 18.5, 23, 23)
    c.putc(tex(os.path.join(UI, "node_key_ring.png")), px, 18.5, 30.6, 30.6, color=GOLD, alpha=0.6, add=True)
    c.text(str(free), px + 0.5, 14, 0xFFF2B0, 18, "ma")
    c.text("SKILL", px - 15, 11.5, GOLD, 12, "ra")
    c.text("POINTS", px - 15, 18.5, GOLD, 12, "ra")

    # canvas
    side = 124
    cl, ct, cw, ch = 8, 34, VW - 16 - side - 6, VH - 34 - 8
    c.nine("panel", cl, ct, cw, ch)
    bg = tex(os.path.join(UI, "bg.png"))
    ix, iy, iw, ih = cl + 4, ct + 4, cw - 8, ch - 8
    bgw = max(iw + 24, (ih + 24) * 1.6)
    c.put(bg.crop((int((bgw - iw) / 2 / bgw * 320), int((bgw / 1.6 - ih) / 2 / (bgw / 1.6) * 200),
                   int((bgw + iw) / 2 / bgw * 320), int((bgw / 1.6 + ih) / 2 / (bgw / 1.6) * 200))), ix, iy, iw, ih, alpha=0.94)

    # graph of tab 0
    arc = {"HOHO": 1, "KIDO": 1, "CROSS": 1}

    centre = {"HOHO": -4.5, "ZANJUTSU": -1.6, "HAKUDA": 1.6, "KIDO": 4.5}

    def column(n):
        x = (3.2 if n["x"] > 0 else -3.2) if n["branch"] == "CROSS" else centre[n["branch"]] + n["x"] - branches[n["branch"]]["sealX"]
        return x + lean(n["x"], n["y"])

    def lean(x, y):
        return 0 if y % 2 == 0 or x == 0 else (-0.5 if x < 0 else 0.5)

    items = []   # (id, x, y, kind, color, node)
    root = ("root", 0, -2.8 * GY, 3, ACCENT, None)
    items.append(root)
    seals = {}
    for key, b in branches.items():
        if b["tab"] == 0 and key != "CROSS":
            s = ("seal_" + b["id"], centre[key] * GX, (-1 + arc.get(key, 0)) * GY, 2, (b["color"][0] << 16) | (b["color"][1] << 8) | b["color"][2], None)
            seals[key] = s
            items.append(s)
    for n in nodes:
        if n["tab"] != 0:
            continue
        kind = 2 if n["group"] or n["branch"] == "CROSS" else 1 if n["keystone"] else 0
        col = (n["color"][0] << 16) | (n["color"][1] << 8) | n["color"][2]
        items.append((n["id"], column(n) * GX, (n["y"] + arc.get(n["branch"], 0)) * GY, kind, col, n))
    pos = {it[0]: it for it in items}
    links = [(root, s) for s in seals.values()]
    for it in items:
        n = it[5]
        if n is None:
            continue
        if not n["requires"]:
            links.append((seals[n["branch"]], it))
        for q in n["requires"]:
            links.append((pos[q], it))

    z = 0.5
    minx = min(i[1] for i in items)
    maxx = max(i[1] for i in items)
    miny = min(i[2] for i in items)
    ox = cl + cw / 2 - (minx + maxx) / 2 * z
    oy = ct + 4 + 16 + SIZE[3] * 0.5 * z + 4 - miny * z

    def P(x, y):
        return ox + x * z, oy + y * z

    before = c.im.copy()
    rx, ry = P(root[1], root[2])
    c.putc(tex(os.path.join(UI, "glow.png")), rx, ry, 240 * z, 240 * z, color=ACCENT, alpha=0.18, add=True)
    c.putc(tex(os.path.join(UI, "runes.png")), rx, ry, 250 * z, 250 * z, color=ACCENT, alpha=0.22, add=True)
    for a, b in links:
        x0, y0 = P(a[1], a[2])
        x1, y1 = P(b[1], b[2])
        d = math.hypot(x1 - x0, y1 - y0)
        ra, rb = SIZE[a[3]] * 0.4 * z, SIZE[b[3]] * 0.4 * z
        ux, uy = (x1 - x0) / d, (y1 - y0) / d
        x0, y0, x1, y1 = x0 + ux * ra, y0 + uy * ra, x1 - ux * rb, y1 - uy * rb
        nb = b[5]
        owned = nb is None or rank(nb["id"]) > 0
        src_owned = a[5] is None or rank(a[5]["id"]) > 0
        st = state(nb) if nb else "MAXED"
        if owned:
            c.line(x0, y0, x1, y1, 6 * z, b[4], 0.3)
            c.line(x0, y0, x1, y1, 2 * z, b[4], 0.95)
        elif src_owned and st in ("OPEN", "POOR", "LEVEL"):
            c.line(x0, y0, x1, y1, 2.6 * z, b[4], 0.55 if st == "OPEN" else 0.3)
        else:
            c.line(x0, y0, x1, y1, 2.2 * z, 0x2A2E44, 0.75)
    for it in items:
        iid, gx, gy, kind, col, n = it
        x, y = P(gx, gy)
        sz = SIZE[kind] * z * (0.9 if n is None and kind == 2 else 1)
        st = state(n) if n else "MAXED"
        owned = st in ("MAXED", "OWNED")
        cn = n is not None and can(n)
        if owned:
            c.putc(tex(os.path.join(UI, "glow.png")), x, y, sz * 1.9, sz * 1.9, color=col, alpha=0.35, add=True)
        if cn:
            c.putc(tex(os.path.join(UI, "glow.png")), x, y, sz * 1.7, sz * 1.7, color=col, alpha=0.3, add=True)
        tint = 0xFFFFFF if owned or cn else 0xB8BCD0 if st == "POOR" else 0x6A6E80 if st in ("RIVAL", "WRONG") else 0x8088A0
        c.putc(tex(os.path.join(UI, FRAMES[kind] + ".png")), x, y, sz, sz, color=tint)
        if kind == 3:
            c.putc(emb, x, y, 30 * z, 30 * z)
        elif n is None:
            c.putc(tex(os.path.join(SK, iid + ".png")), x, y, 16 * z, 16 * z)
        else:
            it_t = 0xFFFFFF if owned else 0xDDE2F4 if cn else 0x7A8098 if st == "POOR" else 0x464A5E
            c.putc(tex(os.path.join(SK, iid + ".png")), x, y, 16 * z, 16 * z, color=it_t)
        rim = tex(os.path.join(UI, FRAMES[kind] + "_ring.png"))
        if owned:
            c.putc(rim, x, y, sz * 4 / 3, sz * 4 / 3, color=col, alpha=0.85 if st == "MAXED" else 0.5, add=True)
        if cn:
            c.putc(rim, x, y, sz * 4 / 3, sz * 4 / 3, color=col, alpha=0.6, add=True)
        if n is None:
            if kind == 2:
                c.text(iid[5:].upper(), x, y - SIZE[2] * 0.45 * z - 7 * z, col, 12, "ma")
            continue
        if n["group"]:
            c.putc(tex(os.path.join(UI, "pip.png")), x + sz * 0.34, y - sz * 0.34, 7 * z, 7 * z, color=VIOLET)
        if st == "REQUIRES":
            c.putc(tex(os.path.join(UI, "lock.png")), x + sz * 0.3, y + sz * 0.3, 10 * z, 10 * z)
        if st in ("RIVAL", "WRONG"):
            q = sz * 0.3
            c.line(x - q, y - q, x + q, y + q, 2.2 * z, BAD, 0.85)
            c.line(x + q, y - q, x - q, y + q, 2.2 * z, BAD, 0.85)
        r = rank(iid)
        if st == "LEVEL":
            c.nine("panel_tip", x - 9 * z, y + sz * 0.4, 18 * z, 8.5 * z, 3 * z)
            c.text(f"Lv {n['level']}", x, y + sz * 0.4 + 1 * z, WARN, 12, "ma")
        elif not (st == "MAXED" and n["ranks"] == 1) and st not in ("RIVAL", "WRONG"):
            pw = n["ranks"] * 6 * z
            for i in range(n["ranks"]):
                bought = i < r
                pc = GOLD if bought else 0xFFE59A if cn else 0x8A7A4A if st == "POOR" else 0x4A4A5A
                c.putc(tex(os.path.join(UI, "pip.png" if bought else "pip_empty.png")), x - pw / 2 + 3 * z + i * 6 * z, y + sz * 0.48, 7 * z, 7 * z, color=pc)
        lc = 0xF0F4FF if owned else 0xD4DAF0 if st == "OPEN" else 0xB4BAD4 if st == "POOR" else 0x5A5068 if st in ("RIVAL", "WRONG") else 0x6A7090
        name = iid.split("_", 1)[1].replace("_", " ").title()
        c.text(name, x, y + SIZE[kind] * 0.5 * z + 5 * z, lc, 12, "ma")

    # clip the graph to the canvas's inner rectangle, as the screen's scissor does
    box = (int(ix * K), int(iy * K), int((ix + iw) * K), int((iy + ih) * K))
    strip = iy + ih - 13
    c.rect(ix, strip - 3, iw, 3, 0x05060E, 0.45)
    c.rect(ix, strip, iw, ih - (strip - iy), 0x05060E, 0.88)
    before.paste(c.im.crop(box), box[:2])
    c.im = before

    # tabs and hints
    tx = ix + 2
    tabs = (("ZANKENSOKI 13/66", True, True), ("HOLLOWFICATION 1/17", False, True),
            ("QUINCY 0/14", False, False), ("FULLBRING 0/14", False, False))
    # as the screen: text * s + padding (12, +6 for a padlock) must fit up to the canvas's inner edge
    avail = (cl + cw - 4) - tx - 2
    pad = 3 * (len(tabs) - 1) + sum(12 + (0 if t[2] else 6) for t in tabs)
    text_w = sum(c.font[12].getlength(t[0]) / K for t in tabs)
    s = min(1.0, (avail - pad) / text_w)
    fsize = 12 if s > 0.92 else 10
    for label, on, open_ in tabs:
        w = c.font[fsize].getlength(label) / K + 12 + (0 if open_ else 6)
        c.nine("panel_tip", tx, iy + 2, w, 12, 4, alpha=1.0 if on else 0.7)
        if on:
            c.rect(tx + 3, iy + 2 + 9.5, w - 6, 1, ACCENT, 0.9)
        c.text(label, tx + 6, iy + 4.8, 0xAFDBF3 if on else DIM if open_ else FAINT, fsize)
        if not open_:
            c.putc(tex(os.path.join(UI, "lock.png")), tx + w - 7, iy + 8, 6, 6)
        tx += w + 3
    c.text("Drag to pan · Scroll to zoom · Click a glowing node to learn it", cl + 9, ct + ch - 10, FAINT, 12)
    c.text("K or Esc to close", cl + cw - 9, ct + ch - 10, FAINT, 12, "ra")

    # side panel
    sx, sy, sw, sh = VW - 8 - side, ct, side, ch
    c.nine("panel", sx, sy, sw, sh)
    mx = sx + sw / 2
    c.putc(tex(os.path.join(UI, "glow.png")), mx, sy + 29, 68, 68, color=ACCENT, alpha=0.35, add=True)
    c.putc(tex(os.path.join(UI, "rays.png")), mx, sy + 29, 76, 76, color=ACCENT, alpha=0.3, add=True)
    c.putc(tex(os.path.join(UI, "roundel.png")), mx, sy + 29, 46, 46)
    c.putc(tex(os.path.join(UI, "roundel_ring.png")), mx, sy + 29, 61.3, 61.3, color=ACCENT, alpha=0.5, add=True)
    c.putc(emb, mx, sy + 29, 32, 32)
    ty = sy + 55
    c.text("Soul Reaper", mx, ty, 0x8FCDEF, 18, "ma")
    ty += 11
    c.rect(mx - 20, ty, 40, 10.5, 0x55C8FF)
    c.text("SHIKAI", mx, ty + 2, 0x14141E, 12, "ma")
    ty += 14
    c.text("Reserve  120  Reiatsu", mx, ty, 0x9CC8FF, 12, "ma")
    ty += 7
    c.text(f"{spent} of {EARNED} skill points spent", mx, ty, DIM, 12, "ma")
    ty += 8
    c.put(tex(os.path.join(UI, "divider.png")), sx + 8, ty, sw - 16, 3, color=ACCENT, alpha=0.6)
    ty += 6
    c.text("DISCIPLINES", sx + 8, ty, FAINT, 12)
    ty += 8
    rbh = 13
    rby = sy + sh - 6 - 7 - rbh
    rows = [("hoho", "Hoho", 5, 14, True), ("zanjutsu", "Zanjutsu", 1, 18, True), ("hakuda", "Hakuda", 4, 16, True),
            ("kido", "Kido", 2, 16, True), ("cross", "Cross-Art", 0, 2, True), ("hollow", "Hollowfication", 1, 17, True)]
    rowh = min(17, max(8.5, (rby - 4 - ty) / len(rows)))
    for i, (bid, nm, have, allr, op) in enumerate(rows):
        y = ty + i * rowh
        c.nine("panel_inset", sx + 6, y, sw - 12, rowh - 1.5, 4)
        seal = os.path.join(SK, "seal_" + bid + ".png")
        if os.path.exists(seal):
            c.putc(tex(seal), sx + 6 + 3 + 6, y + (rowh - 1.5) / 2, 12, 12)
        c.text(nm, sx + 6 + 19, y + 1.5, TEXT, 12)
        c.rect(sx + 25, y + rowh / 2 + 2, 60, 1.5, 0x20243A)
        c.rect(sx + 25, y + rowh / 2 + 2, 60 * have / allr, 1.5, (branches[bid.upper()]["color"][0] << 16) | (branches[bid.upper()]["color"][1] << 8) | branches[bid.upper()]["color"][2] if bid.upper() in branches else GOLD)
        c.nine("panel_tip", sx + sw - 6 - 22, y + (rowh - 1.5) / 2 - 4, 20, 8, 3)
        c.text(f"{have}/{allr}", sx + sw - 6 - 12, y + (rowh - 1.5) / 2 - 3.5, 0xF0F4FF, 12, "ma")
    c.nine("panel_tip", sx + 6, rby, sw - 12, rbh, 5)
    c.text("Reset Tree", mx, rby + 2.5, 0xE5C4FF, 16, "ma")
    c.text("Costs 5 experience levels", mx, rby + rbh + 1.5, FAINT, 12, "ma")

    c.im.convert("RGB").save(out)
    print("wrote", out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(PREVIEW_DIR, "skill_tree_mock.png"))
