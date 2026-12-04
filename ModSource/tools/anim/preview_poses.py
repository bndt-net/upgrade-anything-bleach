"""Offline pictures of the player pose animations: a plain grey mannequin in every pose of PoseTable.java at its three
key frames (wind-up, peak, follow-through), posed with the same maths as PoseApply.java (arms set, head and legs added,
the upper body turned about the hips). The angles are read from the Java table, so they live in one place.

Usage:  python ModSource/tools/anim/preview_poses.py
Writes  tools/preview/anim/poses.png  (two poses per row, three frames each, front three-quarter view)
Prints  any frame whose arm runs through the torso or the head (centre line of the arm inside the other box).
"""
import math
import os
import re
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ITEMS = os.path.join(os.path.dirname(HERE), "models", "items")
sys.path.insert(0, ITEMS)

import heldkit as hk  # noqa: E402
import heldrender as hr  # noqa: E402

TABLE_JAVA = os.path.join(hk.MODSRC, "src", "main", "java", "com", "bleachmod", "client", "anim", "PoseTable.java")
OUT_DIR = os.path.join(hk.TOOLS, "preview", "anim")

# vector layout of PoseTable.java
RAX, RAY, RAZ, LAX, LAY, LAZ, PITCH, TWIST, ROLL, HEAD, RL, LL, AIM = range(13)
SIZE = 17

# ModelPart pivots of the player model (pixels, y down) and the mannequin boxes (wide arms)
PIVOT = {"HEAD": (0, 0, 0), "BODY": (0, 0, 0), "RIGHT_ARM": (-5, 2, 0), "LEFT_ARM": (5, 2, 0),
         "RIGHT_LEG": (-1.9, 12, 0), "LEFT_LEG": (1.9, 12, 0)}
BOXES = {"HEAD": ((-4, -8, -4), (4, 0, 4)), "BODY": ((-4, 0, -2), (4, 12, 2)),
         "RIGHT_ARM": ((-3, -2, -2), (1, 10, 2)), "LEFT_ARM": ((-1, -2, -2), (3, 10, 2)),
         "RIGHT_LEG": ((-2, 0, -2), (2, 12, 2)), "LEFT_LEG": ((-2, 0, -2), (2, 12, 2))}
GREY = {"HEAD": (150, 150, 154), "BODY": (118, 120, 126), "RIGHT_ARM": (150, 132, 128), "LEFT_ARM": (128, 136, 150),
        "RIGHT_LEG": (100, 102, 108), "LEFT_LEG": (100, 102, 108)}
BLADE = (214, 218, 226)
# rows drawn with a sword in the right hand
BLADED = ("charge_blade", "cut_", "thrust", "counter", "release", "swing_")

TITLES = {
    "charge_palm": "Charge: palm (Cero, blasts, Gran Rey)",
    "charge_blade_high": "Charge: blade overhead (Getsuga black)",
    "charge_blade_low": "Charge: blade at the hip (Ryusenka)",
    "cut_down": "Cut down (Getsuga, Zanjutsu Cut)",
    "cut_sweep": "Sweep (Hakuren, Howl, Seele slash)",
    "thrust": "Thrust (Shoot to Kill, Flash Sting)",
    "hado": "Hado: two fingers (Byakurai, Shakkaho)",
    "bakudo": "Bakudo: palms together, apart (Sai)",
    "punch": "Heavy punch (El Directo, La Muerte)",
    "stomp": "Stomp (Dirty Boots)",
    "roar": "Hollow Roar",
    "rend": "Rend: two-handed claws",
    "pounce": "Pounce / Lunge",
    "cero_mouth": "From the mouth (Cero Doble, Acid Spit)",
    "counter": "Counter stance",
    "flash": "Flash step lean (Shunpo, Sonido)",
    "release": "Release stance (Shikai, Bankai, forms)",
    "swing_down": "Melee cut 1: diagonal down",
    "swing_flat": "Melee cut 2: flat backhand",
    "swing_rise": "Melee cut 3: rising",
}
FRAMES = ("wind-up", "peak", "follow-through")


def read_table():
    text = open(TABLE_JAVA, encoding="utf-8").read()
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    text = re.sub(r"//[^\n]*", "", text)
    rows = []
    for m in re.finditer(r'row\(\s*"(\w+)"\s*,(.*?)\);', text, flags=re.S):
        body = m.group(2)
        head, _, _ = body.partition("key(")
        timing = [float(x.strip().rstrip("f")) for x in head.split(",") if x.strip()]
        keys = []
        for k in re.findall(r"key\(([^)]*)\)", body):
            vals = [float(x.strip().rstrip("f")) for x in k.split(",") if x.strip()]
            assert len(vals) == SIZE, (m.group(1), len(vals))
            keys.append(vals)
        assert len(keys) == 3, m.group(1)
        rows.append(dict(name=m.group(1), timing=timing, keys=keys))
    return rows


def rzyx(x, y, z):
    """ModelPart rotation (degrees): rotationZYX(z, y, x) = Rz Ry Rx."""
    return hk.Rz(z) @ hk.Ry(y) @ hk.Rx(x)


def posed(v):
    """The parts after PoseApply.apply at weight 1 on a standing, still model looking straight ahead."""
    parts = {p: dict(pos=np.asarray(PIVOT[p], float), rot=np.zeros(3)) for p in PIVOT}
    parts["RIGHT_ARM"]["rot"] = np.array([v[RAX], v[RAY], v[RAZ]], float)
    parts["LEFT_ARM"]["rot"] = np.array([v[LAX], v[LAY], v[LAZ]], float)
    parts["HEAD"]["rot"][0] += v[HEAD]
    parts["RIGHT_LEG"]["rot"][0] += v[RL]
    parts["LEFT_LEG"]["rot"][0] += v[LL]
    if abs(v[PITCH]) + abs(v[TWIST]) + abs(v[ROLL]) > 1e-4:
        R = rzyx(v[PITCH], v[TWIST], v[ROLL])
        b = parts["BODY"]
        hip = rzyx(*b["rot"]) @ np.array([0, 12.0, 0]) + b["pos"]
        for name in ("BODY", "HEAD", "RIGHT_ARM", "LEFT_ARM"):
            p = parts[name]
            p["pos"] = R @ (p["pos"] - hip) + hip
            p["rot"] = np.array(hk.euler_zyx(R @ rzyx(*p["rot"])), float)
    return parts


def part_matrix(p, yaw):
    return hr.entity_matrix(0) @ hr.M_T(*(p["pos"] / 16)) @ hr.M_R(rzyx(*p["rot"]))


def box_quads(lo, hi, col):
    return [{"P": P / 16.0, "n": hk.vnorm(n), "col": col} for d, P, n in hr.box_quads(lo, hi)]


def draw_figure(v, bladed, yaw=50, W=300, H=320, pp=150.0, pitch=12, focus=0.95):
    cv = hr.Canvas(W, H, (176, 186, 198))
    R = hk.Rx(pitch) @ hk.Ry(yaw)
    cam = hr.Camera(W, H, R, t=(0, 0, 0), scale=pp)
    cam.t = -(R @ np.array([0, focus, 0]))
    parts = posed(v)
    # ground shadow line under the feet
    ground = [{"P": np.array([[-0.6, 0, -0.6], [0.6, 0, -0.6], [0.6, 0, 0.6], [-0.6, 0, 0.6]]),
               "n": np.array([0, 1.0, 0]), "col": (150, 160, 170)}]
    cv.draw(ground, np.eye(4), cam, None, is_item=False)
    for name, (lo, hi) in BOXES.items():
        cv.draw(box_quads(lo, hi, GREY[name]), part_matrix(parts[name], yaw), cam, None, is_item=False)
    eyes = []
    for x0 in (-3, 1):
        P = np.array([[x0 + 2, -4, -4.01], [x0, -4, -4.01], [x0, -3, -4.01], [x0 + 2, -3, -4.01]]) / 16
        eyes.append({"P": P, "n": np.array([0, 0, -1.0]), "col": (52, 52, 60)})
    cv.draw(eyes, part_matrix(parts["HEAD"], yaw), cam, None, is_item=False)
    if bladed:
        # a plain sword in the right fist, along the arm's forward (-z) like vanilla's held-item pose
        M = part_matrix(parts["RIGHT_ARM"], yaw)
        cv.draw(box_quads((-1.6, 8.6, -2.5), (-0.4, 10.4, 1.5), (60, 50, 46)), M, cam, None, is_item=False)
        cv.draw(box_quads((-1.4, 9.0, -17), (-0.6, 10.0, -2.5), BLADE), M, cam, None, is_item=False)
    return cv.image(), parts


def clip_report(name, frame, parts):
    """Arm centre lines that pass through the torso or head box (in that part's own frame)."""
    bad = []
    for arm, cx in (("RIGHT_ARM", -1.0), ("LEFT_ARM", 1.0)):
        a = parts[arm]
        Ra = rzyx(*a["rot"])
        for target, (lo, hi), margin in (("BODY", BOXES["BODY"], 0.6), ("HEAD", BOXES["HEAD"], 0.3)):
            t = parts[target]
            Rt = rzyx(*t["rot"])
            inside = 0
            for s in np.linspace(1.5, 10.0, 18):  # from below the shoulder to the hand
                w = Ra @ np.array([cx, s, 0.0]) + a["pos"]
                local = Rt.T @ (w - t["pos"])
                if all(lo[i] + margin < local[i] < hi[i] - margin for i in range(3)):
                    inside += 1
            if inside >= 3:
                bad.append(f"{name} {frame}: {arm.lower()} through the {target.lower()} ({inside} of 18 samples)")
    return bad


def label(img, text, h=26):
    out = Image.new("RGB", (img.width, img.height + h), (24, 24, 30))
    out.paste(img, (0, h))
    ImageDraw.Draw(out).text((8, 4), text, fill=(220, 220, 220), font=hr.font(15))
    return out


def main():
    rows = read_table()
    blocks, report = [], []
    for row in rows:
        bladed = row["name"].startswith(BLADED)
        cells = []
        for frame, key in zip(FRAMES, row["keys"]):
            img, parts = draw_figure(key, bladed)
            report += clip_report(row["name"], frame, parts)
            cells.append(label(img, frame))
        block = Image.new("RGB", (sum(c.width for c in cells) + 4 * 2, cells[0].height + 40), (24, 24, 30))
        d = ImageDraw.Draw(block)
        d.text((10, 8), TITLES.get(row["name"], row["name"]), fill=(244, 240, 232), font=hr.font(20))
        x = 0
        for c in cells:
            block.paste(c, (x, 40))
            x += c.width + 4
        blocks.append(block)
    per_row = 2
    bw, bh = blocks[0].width, blocks[0].height
    nrows = (len(blocks) + per_row - 1) // per_row
    sheet = Image.new("RGB", (per_row * bw + (per_row - 1) * 12, nrows * bh + (nrows - 1) * 8), (0, 0, 0))
    for i, b in enumerate(blocks):
        sheet.paste(b, ((i % per_row) * (bw + 12), (i // per_row) * (bh + 8)))
    os.makedirs(OUT_DIR, exist_ok=True)
    out = os.path.join(OUT_DIR, "poses.png")
    sheet.save(out)
    for line in report:
        print("CLIP", line)
    return out


if __name__ == "__main__":
    print(main())
