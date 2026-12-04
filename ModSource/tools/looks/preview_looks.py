"""Offline pictures of the stage looks: a plain grey mannequin wearing every look of a path, drawn from the very
model JSON and textures the game loads, placed by the anchor table in LookPieces.java (read from the Java source,
so the table lives in one place).

Usage:  python ModSource/tools/looks/preview_looks.py
Writes  tools/preview/looks/hollow_stage_looks.png
        rows: front three-quarter, back three-quarter, and in stride (arms and legs swung, sneak-free) to check
        that every piece follows its body part; one column per look, captioned underneath.

The placement chain is LookLayer.submit's: part pivot and rotation, the anchor, rotY 180, scale(1, -1, -1),
translate(-0.5) (wide arms, no transition scale).
"""
import json
import os
import re
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ITEMS = os.path.join(os.path.dirname(HERE), "models", "items")
sys.path.insert(0, ITEMS)
sys.path.insert(0, HERE)

import heldkit as hk  # noqa: E402
import heldrender as hr  # noqa: E402

LOOKS_JAVA = os.path.join(hk.MODSRC, "src", "main", "java", "com", "bleachmod", "client", "look", "LookPieces.java")
MODEL_DIR = os.path.join(hk.ASSETS, "models", "item", "look")
TEX_DIR = os.path.join(hk.ASSETS, "textures", "item", "look")
OUT_DIR = os.path.join(hk.TOOLS, "preview", "looks")

# ModelPart pivots of the player model (pixels, y down) and the mannequin boxes (wide arms)
PIVOT = {"HEAD": (0, 0, 0), "BODY": (0, 0, 0), "RIGHT_ARM": (-5, 2, 0), "LEFT_ARM": (5, 2, 0),
         "RIGHT_LEG": (-1.9, 12, 0), "LEFT_LEG": (1.9, 12, 0)}
BOXES = {"HEAD": ((-4, -8, -4), (4, 0, 4)), "BODY": ((-4, 0, -2), (4, 12, 2)),
         "RIGHT_ARM": ((-3, -2, -2), (1, 10, 2)), "LEFT_ARM": ((-1, -2, -2), (3, 10, 2)),
         "RIGHT_LEG": ((-2, 0, -2), (2, 12, 2)), "LEFT_LEG": ((-2, 0, -2), (2, 12, 2))}
GREY = {"HEAD": (150, 150, 154), "BODY": (118, 120, 126), "RIGHT_ARM": (136, 138, 144), "LEFT_ARM": (136, 138, 144),
        "RIGHT_LEG": (100, 102, 108), "LEFT_LEG": (100, 102, 108)}
STRIDE = {"RIGHT_ARM": -32.0, "LEFT_ARM": 32.0, "RIGHT_LEG": 30.0, "LEFT_LEG": -30.0}

PIECE_ROW = re.compile(r'piece\("(\w+)",\s*Part\.(\w+),\s*(.*)\);')
LOOK_ROW = re.compile(r'look\("([^"]+)",\s*SoulData\.(\w+),\s*(\w+|-?\d+),\s*(\w+|-?\d+),\s*(.*)\);')


def read_tables():
    pieces, looks = {}, []
    with open(LOOKS_JAVA, encoding="utf-8") as f:
        for line in f:
            mm = PIECE_ROW.search(line)
            if mm:
                args = [a.strip() for a in mm.group(3).split(",")]
                x, y, z, px, py, pz, sdx, ssx = (float(a.rstrip("f")) for a in args[:8])
                pieces[mm.group(1)] = dict(part=mm.group(2), pos=(x, y, z), pivot=(px, py, pz), flags=args[8])
                continue
            mm = LOOK_ROW.search(line)
            if mm:
                ids = re.findall(r'"(\w+)"', mm.group(5))
                looks.append(dict(name=mm.group(1), path=mm.group(2), stage=mm.group(3), release=mm.group(4), ids=ids))
    return pieces, looks


def quads_from(js, tex):
    T = tex.shape[0]
    quads = []
    for e in js["elements"]:
        lo, hi = np.asarray(e["from"], float), np.asarray(e["to"], float)
        R, o = np.eye(3), np.zeros(3)
        if "rotation" in e:
            r = e["rotation"]
            o = np.asarray(r["origin"], float)
            R = hk.element_matrix(r.get("x", 0), r.get("y", 0), r.get("z", 0))
        for d, P, n in hr.box_quads(lo, hi):
            if d not in e["faces"]:
                continue
            u0, v0, u1, v1 = e["faces"][d]["uv"]
            Sx = T / 16.0
            uv = np.array([[u0, v0], [u1, v0], [u1, v1], [u0, v1]]) * Sx
            rect = (int(round(min(u0, u1) * Sx)), int(round(min(v0, v1) * Sx)),
                    int(round(max(u0, u1) * Sx)), int(round(max(v0, v1) * Sx)))
            quads.append({"P": ((P - o) @ R.T + o) / 16.0, "uv": uv, "rect": rect, "n": R @ n})
    return quads


_CACHE = {}


def piece_quads(pid):
    if pid not in _CACHE:
        with open(os.path.join(MODEL_DIR, pid + ".json")) as f:
            js = json.load(f)
        tex = np.asarray(Image.open(os.path.join(TEX_DIR, pid + ".png")).convert("RGBA"))
        _CACHE[pid] = (tex, quads_from(js, tex))
    return _CACHE[pid]


def part_matrix(part, pose):
    return (hr.entity_matrix(0) @ hr.M_T(*(np.asarray(PIVOT[part], float) / 16))
            @ hr.M_R(hk.Rx(pose.get(part, 0.0))))


def piece_matrix(a, pose):
    return (part_matrix(a["part"], pose) @ hr.M_T(*(np.asarray(a["pos"], float) / 16))
            @ hr.M_R(hk.Ry(180)) @ hr.M_S(1, -1, -1) @ hr.M_T(-0.5, -0.5, -0.5))


def mannequin(cv, cam, pose):
    for part, (lo, hi) in BOXES.items():
        quads = [{"P": P / 16.0, "n": hk.vnorm(n), "col": GREY[part]} for d, P, n in hr.box_quads(lo, hi)]
        cv.draw(quads, part_matrix(part, pose), cam, None, is_item=False)
    # two dark eye marks so the face side can be told (no skin is copied)
    eyes = []
    for x0 in (-3, 1):
        P = np.array([[x0 + 2, -4, -4.01], [x0, -4, -4.01], [x0, -3, -4.01], [x0 + 2, -3, -4.01]]) / 16
        eyes.append({"P": P, "n": np.array([0, 0, -1.0]), "col": (52, 52, 60)})
    cv.draw(eyes, part_matrix("HEAD", pose), cam, None, is_item=False)


def panel(ids, pieces, yaw, pose=None, W=380, H=600, pp=205.0, pitch=10, focus=1.05):
    pose = pose or {}
    cv = hr.Canvas(W, H, (176, 186, 198))
    R = hk.Rx(pitch) @ hk.Ry(yaw)
    cam = hr.Camera(W, H, R, t=(0, 0, 0), scale=pp)
    cam.t = -(R @ np.array([0, focus, 0]))
    mannequin(cv, cam, pose)
    for pid in ids:
        a = pieces[pid]
        if not os.path.exists(os.path.join(MODEL_DIR, pid + ".json")):
            continue
        tex, quads = piece_quads(pid)
        cv.draw(quads, piece_matrix(a, pose), cam, tex)
    return cv.image()


def caption(img, title, sub, h=64):
    out = Image.new("RGB", (img.width, img.height + h), (24, 24, 30))
    out.paste(img, (0, 0))
    d = ImageDraw.Draw(out)
    d.text((10, img.height + 6), title, fill=(244, 240, 232), font=hr.font(24))
    d.text((10, img.height + 36), sub, fill=(190, 186, 180), font=hr.font(16))
    return out


def tag(img, text):
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, img.width, 22], fill=(20, 20, 24))
    d.text((6, 3), text, fill=(220, 220, 220), font=hr.font(14))


SUBTITLES = {"Hollow": "stage 1", "Adjuchas": "stage 2", "Arrancar": "stage 3 (blade sheathed)",
             "Arrancar IV": "stage 4, not released", "Resurreccion": "release 2"}
ORDER = ["Hollow", "Adjuchas", "Arrancar", "Arrancar IV", "Resurreccion"]


def main(path_name="PATH_HOLLOW", out_name="hollow_stage_looks.png"):
    pieces, looks = read_tables()
    looks = {lk["name"]: lk for lk in looks if lk["path"] == path_name}
    cols = []
    for name in [n for n in ORDER if n in looks] + [n for n in looks if n not in ORDER]:
        ids = looks[name]["ids"]
        a = panel(ids, pieces, 30)
        tag(a, "front three-quarter")
        b = panel(ids, pieces, 150)
        tag(b, "back three-quarter")
        c = panel(ids, pieces, 62, pose=STRIDE)
        tag(c, "in stride (pieces follow the limbs)")
        col = Image.new("RGB", (a.width, a.height * 3))
        col.paste(a, (0, 0))
        col.paste(b, (0, a.height))
        col.paste(c, (0, 2 * a.height))
        cols.append(caption(col, name, SUBTITLES.get(name, "")))
    sheet = Image.new("RGB", (sum(c.width for c in cols) + 4 * (len(cols) - 1), cols[0].height), (0, 0, 0))
    x = 0
    for c in cols:
        sheet.paste(c, (x, 0))
        x += c.width + 4
    os.makedirs(OUT_DIR, exist_ok=True)
    out = os.path.join(OUT_DIR, out_name)
    sheet.save(out)
    return out


if __name__ == "__main__":
    print(main())
