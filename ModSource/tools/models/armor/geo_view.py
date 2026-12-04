"""Reads the GeckoLib armour models back from the mod's resources, poses them as the game does and draws them.

Used by geo_armor.py (the preview sheet) and armor_check.py (overlap and z-fighting check). Nothing here knows
the designs: it works from the written .geo.json / .png files and client/armor/ArmorParts.java only, so what it
shows and checks is what ships.

Posing follows client/armor/SoulArmorRenderer.java: `cloth()` below is the same arithmetic as its `cloth` method,
line for line. Keep the two in step.
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import geo_armor as gx  # noqa: E402
import heldkit as hk  # noqa: E402
import heldrender as hr  # noqa: E402

ROOTS = {"armorHead": "HEAD", "armorBody": "BODY", "armorRightArm": "RIGHT_ARM", "armorLeftArm": "LEFT_ARM",
         "armorRightLeg": "RIGHT_LEG", "armorLeftLeg": "LEFT_LEG", "armorRightBoot": "RIGHT_LEG",
         "armorLeftBoot": "LEFT_LEG"}
PART = {"HEAD": "head", "BODY": "body", "RIGHT_ARM": "right_arm", "LEFT_ARM": "left_arm", "RIGHT_LEG": "right_leg",
        "LEFT_LEG": "left_leg"}
# the wearer's own boxes (bone space): what armour must not sink into
BODY_BOXES = {"HEAD": ((-4, -8, -4), (4, 0, 4)), "BODY": ((-4, 0, -2), (4, 12, 2)),
              "RIGHT_ARM": ((-3, -2, -2), (1, 10, 2)), "LEFT_ARM": ((-1, -2, -2), (3, 10, 2)),
              "RIGHT_LEG": ((-2, 0, -2), (2, 12, 2)), "LEFT_LEG": ((-2, 0, -2), (2, 12, 2))}


# ----------------------------------------------------------------------------- reading
class Item:
    """boxes: [gx.Box] in the bone space of their body part, each with .chain = [bone names below the armour
    bone]; pivots: bone name -> pivot (bone space)."""

    def __init__(self, item):
        self.id = item
        with open(os.path.join(gx.GEO_DIR, item + ".geo.json")) as f:
            geo = json.load(f)["minecraft:geometry"][0]
        self.tex = np.asarray(Image.open(os.path.join(gx.TEX_DIR, item + ".png")).convert("RGBA"))
        d = geo["description"]
        self.tex_w, self.tex_h = d["texture_width"], d["texture_height"]
        self.K = self.tex.shape[1] // self.tex_w          # hd_armor.py paints the picture K times finer
        if (self.tex_w * self.K, self.tex_h * self.K) != (self.tex.shape[1], self.tex.shape[0]):
            raise ValueError(item + ": texture size in the model does not match the picture")
        bones = {b["name"]: b for b in geo["bones"]}
        self.boxes, self.pivots = [], {}
        for b in geo["bones"]:
            chain = []
            n = b
            while n["name"] not in ROOTS:
                chain.append(n["name"])
                if "parent" not in n:
                    break
                n = bones[n["parent"]]
            if n["name"] not in ROOTS:
                continue
            chain.reverse()
            bone = ROOTS[n["name"]]
            P = np.asarray(gx.PIVOT[bone], float)
            self.pivots[b["name"]] = gx.G @ (np.asarray(b["pivot"], float) - P)
            for ci, c in enumerate(b.get("cubes", [])):
                o, s = np.asarray(c["origin"], float), np.asarray(c["size"], float)
                if c.get("inflate"):          # Blockbench: the box grown on every side, its picture unchanged
                    o, s = o - c["inflate"], s + 2 * c["inflate"]
                R = piv = None
                if "rotation" in c:
                    rx, ry, rz = c["rotation"]
                    R = gx.G @ (hk.Rz(-rz) @ hk.Ry(ry) @ hk.Rx(-rx)) @ gx.G
                    piv = gx.G @ (np.asarray(c["pivot"], float) - P)
                box = gx.Box(bone, chain[0] if chain else "shell", len(chain) - 1 if chain else 0,
                             gx.G @ (o - P), gx.G @ (o + s - P), R, piv, "part" if chain else "shell")
                box.chain = chain
                box.item = item
                box.src = (b["name"], ci)        # bone and cube number in the file
                box.uv = {f: (v["uv"][0], v["uv"][1], v["uv_size"][0], v["uv_size"][1]) for f, v in c["uv"].items()}
                self.boxes.append(box)


_items = {}


def item(name):
    if name not in _items:
        _items[name] = Item(name)
    return _items[name]


# ----------------------------------------------------------------------------- the wearer's pose
def pose(kind="stand", walk_pos=0.0, speed=0.0, age=0.0, cape_lean=0.0, cape_flap=0.0, cape_lean2=0.0, arms=None):
    """Body part -> [pivot, (xRot, yRot, zRot)] as HumanoidModel.setupAnim leaves them, and the render state."""
    sw = math.cos(walk_pos * 0.6662)
    leg = 1.4 * speed
    arm = 2.0 * speed * 0.5
    p = {"head": [(0, 0, 0), (0, 0, 0)], "body": [(0, 0, 0), (0, 0, 0)],
         "right_arm": [(-5, 2, 0), (-sw * arm, 0, 0.05)], "left_arm": [(5, 2, 0), (sw * arm, 0, -0.05)],
         "right_leg": [(-1.9, 12, 0), (sw * leg, 0, 0)], "left_leg": [(1.9, 12, 0), (-sw * leg, 0, 0)]}
    st = dict(crouch=False, player=True, walkPos=walk_pos, speed=speed, age=age, capeLean=cape_lean,
              capeFlap=cape_flap, capeLean2=cape_lean2)
    if kind == "crouch":
        p["body"] = [(0, 3.2, 0), (0.5, 0, 0)]
        p["head"] = [(0, 4.2, 0), (0, 0, 0)]
        p["right_arm"] = [(-5, 5.2, 0), (0.4 - sw * arm, 0, 0.05)]
        p["left_arm"] = [(5, 5.2, 0), (0.4 + sw * arm, 0, -0.05)]
        p["right_leg"] = [(-1.9, 12.2, 4), (sw * leg, 0, 0)]
        p["left_leg"] = [(1.9, 12.2, 4), (-sw * leg, 0, 0)]
        st["crouch"] = True
    if arms is not None:
        p["right_arm"][1] = (arms[0], 0, 0.05)
        p["left_arm"][1] = (arms[1], 0, -0.05)
    return p, st


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def cloth(row, n, p, st, K):
    """[(pitch, roll)] per segment, radians, in the wearer's model space (pitch > 0: the lower end swings back).
    Same arithmetic as SoulArmorRenderer.cloth."""
    r = p["right_leg"][1][0]
    l = p["left_leg"][1][0]
    g = row["gain"]
    kind = row["sway"]
    crouch = st["crouch"]
    cape_a = 0.0
    if st["player"]:
        cape_a = math.radians(st["capeLean"] * 0.5 + st["capeFlap"])
    else:
        cape_a = st["speed"] * K["MOB_CAPE_LEAN"]
    a = 0.0
    lean = 0.0
    spread = 0.0          # how much of the angle is cloth streaming (shared down the segments), not a leg pushing
    if kind == "FRONT":
        a = g * min(0.0, r, l) - (K["CROUCH_FRONT_PITCH"] if crouch else 0.0)
    elif kind == "FRONT_LEFT":
        a = g * min(0.0, l) - (K["CROUCH_FRONT_PITCH"] if crouch else 0.0)
    elif kind == "FRONT_RIGHT":
        a = g * min(0.0, r) - (K["CROUCH_FRONT_PITCH"] if crouch else 0.0)
    elif kind == "BACK":
        spread = K["TAIL_LEAN"] * max(0.0, cape_a)
        a = g * max(0.0, r, l) + (K["CROUCH_BACK_PITCH"] if crouch else 0.0)
    elif kind == "SIDE_LEFT":
        a = g * l - (K["CROUCH_FRONT_PITCH"] * 0.5 if crouch else 0.0)
    elif kind == "SIDE_RIGHT":
        a = g * r - (K["CROUCH_FRONT_PITCH"] * 0.5 if crouch else 0.0)
    elif kind == "CAPE":
        spread = row["cape"] * max(0.0, cape_a)
        a = g * max(0.0, r, l) + (K["CROUCH_CAPE_PITCH"] if crouch else 0.0)
        if st["player"]:
            lean = -row["cape"] * math.radians(st["capeLean2"] * 0.5)
    elif kind == "SLEEVE":
        a = -g * p[gx_part(row["bone"])][1][0]
    top = 1.0 if n == 1 else (K["SPREAD_TOP_2"] if n == 2 else K["SPREAD_TOP_3"])
    rest = 0.0 if n == 1 else (K["SPREAD_REST_2"] if n == 2 else K["SPREAD_REST_3"])
    moving = kind not in ("NONE", "SIDE_LEFT", "SIDE_RIGHT")
    out = []
    for k in range(n):
        pitch = max(a, spread * top) if k == 0 else a * K["SEGMENT_CURL"] + spread * rest
        if kind in ("FRONT", "FRONT_LEFT", "FRONT_RIGHT") and k == 0:
            pitch = a
        if moving and n > 1:
            pitch += K["WALK_WAVE"] * st["speed"] * (k + 1) * math.sin(st["walkPos"] * 1.3324 - k * 1.1)
            pitch += K["IDLE_WAVE"] * (k + 1) * math.sin(st["age"] * 0.09 + k * 0.8)
        limit = K["MAX_SWAY"] if k == 0 else K["MAX_BEND"]
        out.append((clamp(pitch, -limit, limit), lean / n))
    return out


def gx_part(bone):
    return PART[bone]


# ----------------------------------------------------------------------------- transforms (4x4, model pixels)
def T(v):
    M = np.eye(4)
    M[:3, 3] = v
    return M


def Rm(R):
    M = np.eye(4)
    M[:3, :3] = R
    return M


def part_matrix(pv, rot):
    """Body part: pivot, then Rz Ry Rx (ModelPart.translateAndRotate)."""
    x, y, z = rot
    R = hk.Rz(math.degrees(z)) @ hk.Ry(math.degrees(y)) @ hk.Rx(math.degrees(x))
    return T(pv) @ Rm(R)


def chain_matrix(it, box, rows, p, st, K, slim=False):
    """Bone space of the box's body part -> the wearer's model space, cloth segments turned."""
    M = part_matrix(*p[PART[box.bone]])
    if not box.chain:
        return M
    row = rows.get(box.chain[0])
    if row is None:
        return M
    n = row["segments"] or 1
    angles = cloth(row, n, p, st, K)
    if slim and row["slim"]:
        M = M @ T((row["slim"], 0, 0))
    for k, name in enumerate(box.chain):
        pv = it.pivots[name]
        pitch, roll = angles[min(k, len(angles) - 1)] if k < n else (0.0, 0.0)
        M = M @ T(pv) @ Rm(hk.Rz(math.degrees(roll)) @ hk.Rx(math.degrees(pitch))) @ T(-pv)
    return M


def table():
    rows, K = gx.read_table()
    return {r["model"]: r for r in rows}, K


# ----------------------------------------------------------------------------- drawing
def quads(it, box, M):
    out = []
    for f, (x, y, w, h) in box.uv.items():
        P = box.face_quad(f)
        P = P @ M[:3, :3].T + M[:3, 3]
        n = M[:3, :3] @ box.normal(f)
        uv = np.array([[x, y], [x + w, y], [x + w, y + h], [x, y + h]], float) * it.K
        rect = tuple(it.K * v for v in (int(min(x, x + w)), int(min(y, y + h)), int(max(x, x + w)), int(max(y, y + h))))   # Blockbench
        # writes the top and bottom faces with a negative size (the picture turned half round)
        for s in (1.0, -1.0):          # the game draws armour without culling: both sides show
            out.append({"P": P / 16.0, "uv": uv, "rect": rect, "n": s * n})
    return out


def figure(p):
    """Flat-coloured wearer (ga.figure without any painted layer)."""
    import generate_armor as ga
    return ga.figure(p, [], "")[0]


def panel(outfit, yaw, p, st, title, W=250, H=380, pp=150.0, pitch=10, bare=False, look=1.08):
    rows, K = table()
    cv = hr.Canvas(W, H, (150, 158, 172))
    R = hk.Rx(pitch) @ hk.Ry(yaw)
    cam = hr.Camera(W, H, R, scale=pp)
    cam.t = -(R @ np.array([0, look, 0]))
    E = hr.entity_matrix(0)
    cv.draw(figure(p), np.eye(4), cam, None, is_item=False)
    if not bare:
        for name in outfit:
            if not os.path.exists(os.path.join(gx.GEO_DIR, name + ".geo.json")):
                continue
            it = item(name)
            for box in it.boxes:
                cv.draw(quads(it, box, chain_matrix(it, box, rows, p, st, K)), E, cam, it.tex, is_item=False)
    img = cv.image()
    hr.label(img, title, 12)
    return img


VIEWS = [(0, ("stand",), {}, "front"), (35, ("stand",), {}, "3/4"), (180, ("stand",), {}, "back"),
         (-62, ("stand",), {}, "left side"),
         (40, ("stand",), dict(walk_pos=0.0, speed=0.75, cape_lean=50.0, cape_flap=10.0), "stride (front 3/4)"),
         (90, ("stand",), dict(walk_pos=0.0, speed=0.75, cape_lean=50.0, cape_flap=10.0), "stride (right side)"),
         (150, ("stand",), dict(walk_pos=4.7, speed=0.9, cape_lean=85.0, cape_flap=14.0, arms=(0.7, -1.35)),
          "run, arm raised (back 3/4)"),
         (-90, ("crouch",), {}, "sneak (left side)")]


def preview(outfits, out):
    strips = []
    for o in outfits:
        worn = gx.OUTFITS[o]
        tiles = []
        for yaw, a, kw, t in VIEWS:
            p, st = pose(*a, **kw)
            tiles.append(panel(worn, yaw, p, st, (o + "  " if not tiles else "") + t))
        w, h = tiles[0].size
        strip = Image.new("RGB", (w * len(tiles), h))
        for k, t in enumerate(tiles):
            strip.paste(t, (k * w, 0))
        strips.append(strip)
    sheet = Image.new("RGB", (strips[0].width, sum(s.height for s in strips)))
    y = 0
    for s in strips:
        sheet.paste(s, (0, y))
        y += s.height
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sheet.save(out)
    return out
