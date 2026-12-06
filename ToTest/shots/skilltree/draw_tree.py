"""Diagram of the skill tree's tabs (common, Soul Reaper, Quincy, Fullbringer, Hollow), laid out the way the in-game screen lays them out.

    python ToTest/shots/skilltree/draw_tree.py            the tree in the working copy -> after_diagram.png
    python ToTest/shots/skilltree/draw_tree.py --before   the tree at git HEAD          -> before_diagram.png

Reads SkillTree.java, SkillBranch.java and the skilltree lang fragment (the working copy, or `git show HEAD:` for
--before), places every node as SkillTreeScreen.column() does (tab 0: the arts pulled to centres -4.5/-1.6/1.6/4.5,
Hoho and Kido one row lower, odd rows leaning outward), writes the name, ranks x cost, gate and a short effect under each
node, and prints layout problems (a link passing through a node it does not belong to, two links crossing).
"""
import json
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[3]
SRC = "ModSource/src/main/java/com/bleachmod/skill/"
LANG = "ModSource/tools/lang/skilltree.json"
BEFORE = "--before" in sys.argv
OUT = Path(__file__).resolve().parent / ("before_diagram.png" if BEFORE else "after_diagram.png")
# stage names per tab, as Skills.stageKey gives them (the path's own words)
STAGES = {
    1: {"Stage.SHIKAI": "Shikai", "Stage.BANKAI": "Bankai", "Stage.VISORED": "Visored"},
    2: {"Stage.SHIKAI": "Ginrei Kojaku", "Stage.BANKAI": "Vollständig", "Stage.VISORED": "Letzt Stil"},
    3: {"Stage.SHIKAI": "Clad", "Stage.BANKAI": "Completed", "Stage.VISORED": "True Fullbring"},
    4: {"Stage.SHIKAI": "Adjuchas", "Stage.BANKAI": "Arrancar", "Stage.VISORED": "Resurrección"},
}


def read(path):
    if BEFORE:
        return subprocess.run(["git", "show", "HEAD:" + path], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True).stdout
    return (ROOT / path).read_text(encoding="utf-8")


def parse():
    branches = {}
    for m in re.finditer(r'(\w+)\("(\w+)", (\d+), SoulData\.\w+, 0x([0-9A-Fa-f]{6}), (-?\d+)\)', read(SRC + "SkillBranch.java")):
        branches[m.group(1)] = {"id": m.group(2), "tab": int(m.group(3)), "color": "#" + m.group(4), "sealX": int(m.group(5))}
    nodes = []
    source = re.sub(r'\n\s+\.', '.', read(SRC + "SkillTree.java"))  # join .key(...) continuation lines
    for line in source.splitlines():
        m = re.search(r'add\(n\("(\w+)", (\w+), (-?\d+), (-?\d+), (\d+), (\d+), (\d+), (\w+), (-?[\d.]+)\)(.*)\);', line)
        if not m:
            continue
        rest = m.group(10)
        req = re.search(r'\.req\(([^)]*)\)', rest)
        st = re.search(r'\.stage\((Stage\.\w+)\)', rest)
        nodes.append({"id": m.group(1), "branch": m.group(2), "x": int(m.group(3)), "y": int(m.group(4)),
                      "ranks": int(m.group(5)), "cost": int(m.group(6)), "level": int(m.group(7)),
                      "stage": st.group(1) if st else "",
                      "requires": re.findall(r'"(\w+)"', req.group(1)) if req else [],
                      "group": bool(re.search(r'\.group\(', rest)), "keystone": ".key(" in rest})
    return branches, nodes, json.loads(read(LANG))


ART_CENTRE = {"HOHO": -4.5, "ZANJUTSU": -1.6, "HAKUDA": 1.6, "KIDO": 4.5}


def lean(x, y):
    return 0 if (y & 1) == 0 or x == 0 else (-0.5 if x < 0 else 0.5)


def place(n, branches):
    b = branches[n["branch"]]
    if b["tab"] == 0:
        if n["branch"] == "CROSS":
            x = (1 if n["x"] > 0 else -1) * 3.2 + lean(n["x"], n["y"])
        else:
            x = ART_CENTRE[n["branch"]] + n["x"] - b["sealX"] + lean(n["x"], n["y"])
        y = n["y"] + (1 if n["branch"] in ("HOHO", "KIDO", "CROSS") else 0)
        return x, y
    if sum(1 for o in branches.values() if o["tab"] == b["tab"]) > 1:
        return n["x"], n["y"]  # the Soul Reaper's sections side by side, no lean (SkillTreeScreen.column)
    return n["x"] + lean(n["x"], n["y"]), n["y"]


def seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return ((ax + t * dx - px) ** 2 + (ay + t * dy - py) ** 2) ** 0.5


def crosses(p1, p2, p3, p4):
    def ccw(a, b, c):
        return (c[1] - a[1]) * (b[0] - a[0]) - (b[1] - a[1]) * (c[0] - a[0])
    return ccw(p3, p4, p1) * ccw(p3, p4, p2) < 0 and ccw(p1, p2, p3) * ccw(p1, p2, p4) < 0


def check(tab_nodes, pos, by):
    problems = []
    segs = [(by[r], n) for n in tab_nodes for r in n["requires"] if r in by]
    for f, n in segs:
        for o in tab_nodes:
            if o is f or o is n:
                continue
            d = seg_dist(*pos[o["id"]], *pos[f["id"]], *pos[n["id"]])
            if d < 0.36:  # node radius plus a little, in cells
                problems.append("link %s -> %s passes %s (%.2f cells)" % (f["id"], n["id"], o["id"], d))
    for i in range(len(segs)):
        for j in range(i + 1, len(segs)):
            a, b = segs[i], segs[j]
            if len({a[0]["id"], a[1]["id"], b[0]["id"], b[1]["id"]}) == 4 and crosses(
                    pos[a[0]["id"]], pos[a[1]["id"]], pos[b[0]["id"]], pos[b[1]["id"]]):
                problems.append("links cross: %s->%s and %s->%s" % (a[0]["id"], a[1]["id"], b[0]["id"], b[1]["id"]))
    return problems


def label(d, xy, text, fill, font):
    """Text centred on xy over a dark backing, so links do not run through it."""
    box = d.textbbox(xy, text, font=font, anchor="mm")
    d.rectangle([box[0] - 2, box[1] - 1, box[2] + 2, box[3] + 1], fill=(14, 16, 28))
    d.text(xy, text, fill=fill, font=font, anchor="mm")


def short_effect(lang, n):
    desc = lang.get("skill.bleachmod.%s.desc" % n["id"], "")
    desc = re.sub(r"%\d\$s", "#", desc)
    return desc if len(desc) <= 46 else desc[:44] + ".."


def main():
    branches, nodes, lang = parse()
    by = {n["id"]: n for n in nodes}
    try:
        font = ImageFont.truetype("arial.ttf", 13)
        small = ImageFont.truetype("arial.ttf", 11)
        big = ImageFont.truetype("arialbd.ttf", 18)
    except OSError:
        font = small = big = ImageFont.load_default()
    CW, CH = 150, 118
    panels, all_problems = [], []
    tabs = [(0, "COMMON TREE (every path): the four arts"), (1, "SOUL REAPER BRANCH (the Visored section shows from stage 4)"),
            (2, "QUINCY: Heilig Bogen, Blut, Vollständig"), (3, "FULLBRINGER: Soul of Matter, Clad, Completed"),
            (4, "HOLLOW: Hollow, Adjuchas, Arrancar, Resurrección")]
    for tab, title in tabs:
        on = [n for n in nodes if branches[n["branch"]]["tab"] == tab]
        pos = {n["id"]: place(n, branches) for n in on}
        all_problems += ["tab %d: %s" % (tab, p) for p in check(on, pos, by)]
        seals = [(k, b) for k, b in branches.items() if b["tab"] == tab and k != "CROSS"]
        sealpos = {}
        for k, b in seals:
            sx = ART_CENTRE[k] if tab == 0 else (b["sealX"] if len(seals) > 1 else 0)
            sealpos[k] = (sx, -1 + (1 if k in ("HOHO", "KIDO") else 0) if tab == 0 else -1)
        xs = [p[0] for p in pos.values()] + [p[0] for p in sealpos.values()]
        ys = [p[1] for p in pos.values()]
        minx, maxx, maxy = min(xs) - 0.8, max(xs) + 0.8, max(ys) + 1.2
        W, H = int((maxx - minx) * CW) + 40, int((maxy + 3) * CH) + 50
        im = Image.new("RGB", (W, H), (14, 16, 28))
        d = ImageDraw.Draw(im)
        d.text((16, 12), title, fill=(228, 182, 76), font=big)

        def P(x, y):
            return 20 + (x - minx) * CW, 60 + (y + 2.2) * CH

        rootx = 0 if tab == 0 or len(seals) < 2 else sum(sx for sx, _ in sealpos.values()) / len(sealpos)
        root = P(rootx, -2.2 if tab == 0 or len(seals) > 1 else -1)
        for k, (sx, sy) in sealpos.items():
            c = branches[k]["color"]
            if tab == 0 or len(seals) > 1:
                d.line([root, P(sx, sy)], fill=c, width=3)
            for n in on:
                if n["branch"] == k and not n["requires"]:
                    d.line([P(sx, sy), P(*pos[n["id"]])], fill=c, width=3)
        for n in on:
            for r in n["requires"]:
                d.line([P(*pos[r]), P(*pos[n["id"]])], fill=branches[n["branch"]]["color"], width=3)
            if n["group"]:
                for o in on:
                    if o["group"] and o["id"] > n["id"]:
                        d.line([P(*pos[n["id"]]), P(*pos[o["id"]])], fill="#b06bff", width=1)
        d.ellipse([root[0] - 18, root[1] - 18, root[0] + 18, root[1] + 18], fill=(40, 60, 110), outline=(150, 200, 255), width=3)
        for k, (sx, sy) in sealpos.items():
            x, y = P(sx, sy)
            c = branches[k]["color"]
            d.regular_polygon((x, y, 17), 8, fill=(20, 22, 36), outline=c)
            name = lang.get("skill.bleachmod.branch." + branches[k]["id"], k).upper()
            d.text((x, y - 30), name, fill=c, font=font, anchor="mm")
        for n in on:
            x, y = P(*pos[n["id"]])
            c = branches[n["branch"]]["color"]
            r = 17 if n["keystone"] else 13
            if n["keystone"]:
                d.regular_polygon((x, y, r + 2), 4, rotation=45, fill=(32, 28, 20), outline="#e4b64c")
            d.ellipse([x - r, y - r, x + r, y + r], fill=(26, 28, 44), outline=c, width=3)
            name = lang.get("skill.bleachmod." + n["id"], n["id"])
            label(d, (x, y + r + 9), name, (240, 244, 255), font)
            gate = STAGES.get(tab, {}).get(n["stage"], "") or ("Lv %d" % n["level"] if n["level"] else "")
            meta = "%d x %dpt%s" % (n["ranks"], n["cost"], ("  " + gate) if gate else "")
            label(d, (x, y + r + 23), meta, (228, 182, 76), small)
            eff = short_effect(lang, n)
            words, lines, cur = eff.split(), [], ""
            for w in words:
                if len(cur) + len(w) + 1 > 24:
                    lines.append(cur)
                    cur = w
                else:
                    cur = (cur + " " + w).strip()
            lines.append(cur)
            for i, ln in enumerate(lines[:2]):
                label(d, (x, y + r + 36 + i * 12), ln, (150, 156, 180), small)
        total = sum(n["ranks"] * n["cost"] for n in on)
        d.text((16, H - 24), "%d nodes, %d points for every rank" % (len(on), total), fill=(150, 156, 180), font=font)
        panels.append(im)
    W = max(p.width for p in panels)
    H = sum(p.height for p in panels) + 10
    sheet = Image.new("RGB", (W, H), (40, 42, 52))
    y = 0
    for p in panels:
        sheet.paste(p, (0, y))
        y += p.height + 10
    sheet.save(OUT)
    print("wrote", OUT)
    for p in all_problems:
        print("LAYOUT:", p)


if __name__ == "__main__":
    main()
