"""The Royal Palace sheet: the five Royal Guard NPCs and the Soul King's crystal at true scale beside a player
outline (GeckoBench lineup, front), the NPCs' three-quarter views and faces (_npc_royal_contact_sheet.png from
generate_npcs.py royal), and the crystal from the front and three-quarter view (GeckoBench render, glow mask on).

    python ModSource/tools/models/npcs/generate_npcs.py royal
    D:\\ResourceLibraries\\geckobench.cmd run ModSource\\tools\\models\\blocks\\blockbench\\soul_king_crystal.js
    python ModSource/tools/models/npcs/squad_zero_sheet.py

Writes tools/preview/models/_squad_zero_sheet.png. Run from the project folder (GeckoBench is called by its full path).
"""
import os
import shutil
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(os.path.dirname(HERE))
ASSETS = os.path.join(TOOLS, "..", "src", "main", "resources", "assets", "bleachmod")
OUT = os.path.join(TOOLS, "preview", "models")
GECKOBENCH = r"D:\ResourceLibraries\geckobench.cmd"
NPCS = ["ichibe_hyosube", "tenjiro_kirinji", "kirio_hikifune", "oetsu_nimaiya", "senjumaru_shutara"]
BG = (29, 34, 48)


def bench(*args):
    subprocess.run([GECKOBENCH, *args], check=True, stdout=subprocess.DEVNULL)


def main():
    tmp = tempfile.mkdtemp(prefix="squad_zero_")
    try:
        stage = os.path.join(tmp, "models")
        os.makedirs(stage)
        for n in NPCS:
            for src in (os.path.join(ASSETS, "geckolib", "models", "entity", n + ".geo.json"),
                        os.path.join(ASSETS, "textures", "entity", n + ".png"),
                        os.path.join(ASSETS, "textures", "entity", n + "_glowmask.png")):
                if os.path.exists(src):
                    shutil.copy(src, stage)
        crystal = os.path.join(ASSETS, "geckolib", "models", "block", "soul_king_crystal.geo.json")
        for src in (crystal, os.path.join(ASSETS, "textures", "block", "soul_king_crystal.png"),
                    os.path.join(ASSETS, "textures", "block", "soul_king_crystal_glowmask.png")):
            shutil.copy(src, stage)
        lineup = os.path.join(tmp, "lineup.png")
        bench("lineup", stage, "-o", lineup, "--views", "front", "--scale", "64", "--background", "#1d2230")
        views = []
        for angle, label in (("north", "crystal, front"), ("isometric_right", "crystal, three-quarter")):
            p = os.path.join(tmp, angle + ".png")
            bench("render", crystal, "-o", p, "--angle", angle, "--width", "520", "--height", "640",
                  "--background", "#1d2230")
            views.append((Image.open(p).convert("RGB"), label))
        top = Image.open(lineup).convert("RGB")
        faces = Image.open(os.path.join(OUT, "_npc_royal_contact_sheet.png")).convert("RGB")
        W = max(top.width, faces.width + sum(v.width for v, _ in views))
        H = top.height + max(faces.height, max(v.height for v, _ in views)) + 30
        sheet = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(sheet)
        sheet.paste(top, (0, 0))
        y = top.height + 30
        d.text((8, top.height + 8), "Royal Guard (Squad Zero): three-quarter views and faces;  the Soul King's crystal",
               fill=(230, 230, 235))
        sheet.paste(faces, (0, y))
        x = faces.width
        for im, label in views:
            sheet.paste(im, (x, y))
            d.text((x + 8, y + 4), label, fill=(230, 230, 235))
            x += im.width
        os.makedirs(OUT, exist_ok=True)
        out = os.path.join(OUT, "_squad_zero_sheet.png")
        sheet.save(out)
        print("wrote", out)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
