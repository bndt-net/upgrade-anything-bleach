"""Add a held weapon to a hand-made Hollow model, touching nothing else.

    python ModSource/tools/models/geo_patch.py [id ...]       # default: every mob in WEAPONS

The models of vasto_baraggan and vasto_horned are hand-made (tools/handmade.txt) and are never regenerated. For each
one this script:
  * adds ONE bone (its weapon) under the right forearm to the existing .geo.json; if the bone is already there it is
    replaced, so the script can be run again. Every other bone, cube and UV stays exactly as it was, and the file
    keeps Blockbench's layout;
  * gives the weapon's faces UV rectangles in texture space no other cube uses (below everything else);
  * paints those rectangles, and only those, in the existing texture (crisp pixel art at the texture's own
    resolution, which may be finer than the UV space; see hd_paint.py). Pixels outside them are not changed.
hd_paint.py calls paint() again after it repaints one of these textures, so the weapon survives a repaint.

The weapons (Design/MobAttacks.md, Vasto Lorde table):
  vasto_baraggan  `axe`    Gran Caida: a long dark haft, one big crescent blade, gold fittings. Always carried.
  vasto_horned    `sword`  a plain long black blade with a short guard. Shown only in its attack clips (anim_patch.py
                           gives the bone scale 0 in every other clip).
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from geo import MODEL_DIR, TEX_DIR  # noqa: E402

# ----------------------------------------------------------------------------- colours: (edge, dark, base, light)
PAL = {
    "haft": ((20, 14, 16), (38, 28, 30), (56, 42, 44), (78, 60, 60)),
    "gold": ((74, 48, 10), (150, 104, 24), (206, 158, 46), (246, 214, 112)),
    "axe_blade": ((26, 24, 34), (58, 56, 70), (92, 90, 106), (150, 148, 164)),
    "axe_edge": ((70, 70, 84), (150, 150, 166), (196, 196, 210), (236, 236, 244)),
    "blade": ((6, 6, 8), (16, 16, 20), (26, 26, 32), (52, 52, 62)),
    "blade_edge": ((20, 20, 26), (60, 60, 72), (92, 92, 106), (132, 132, 148)),
    "guard": ((10, 10, 12), (34, 34, 38), (52, 52, 58), (84, 84, 92)),
    "grip": ((24, 6, 8), (64, 14, 18), (96, 22, 26), (128, 40, 40)),
}


def _axe():
    """Gran Caida, built upright (haft along +y from the grip, blade toward -z) in grip-relative pixels."""
    c = []
    c.append(((-0.6, -13.0, -0.6), (1.2, 36.0, 1.2), "haft", {}))                  # haft, butt below the fist
    c.append(((-0.8, -14.2, -0.8), (1.6, 1.2, 1.6), "gold", {}))                   # butt cap
    for y in (8.6, 15.0, 22.6):                                                     # gold collars
        c.append(((-0.9, y, -0.9), (1.8, 1.0, 1.8), "gold", {}))
    c.append(((-0.4, 23.6, -0.4), (0.8, 2.2, 0.8), "gold", {}))                    # top spike
    # the crescent: rows stepping out from the haft, deepest in the middle, horns curling up and down
    y0, y1 = 9.6, 22.6
    n = 13
    for i in range(n):
        ya = y0 + (y1 - y0) * i / n
        f = (i + 0.5) / n
        depth = 2.0 + 7.0 * math.sin(math.pi * f) ** 0.8
        c.append(((-0.35, ya, -0.6 - depth), (0.7, (y1 - y0) / n + 0.02, depth), "axe_blade", {"north": "axe_edge"}))
    c.append(((-0.3, 8.2, -7.4), (0.6, 1.4, 3.0), "axe_edge", {}))                 # the horns of the crescent
    c.append(((-0.3, 22.6, -7.4), (0.6, 1.6, 3.0), "axe_edge", {}))
    c.append(((-0.35, 14.0, 0.6), (0.7, 2.0, 2.2), "axe_blade", {}))                # back spike
    return c


def _sword():
    """A plain long black blade, built pointing down along the forearm (-y from the grip), edge toward -z."""
    c = []
    c.append(((-0.45, -0.6, -0.45), (0.9, 4.4, 0.9), "grip", {}))                  # grip through the fist
    c.append(((-0.6, 3.8, -0.6), (1.2, 0.9, 1.2), "guard", {}))                    # pommel
    c.append(((-0.7, -1.3, -1.7), (1.4, 0.7, 3.4), "guard", {}))                   # short guard
    c.append(((-0.25, -17.3, -0.8), (0.5, 16.0, 1.6), "blade", {"north": "blade_edge"}))
    c.append(((-0.25, -18.5, -0.6), (0.5, 1.2, 1.1), "blade", {"north": "blade_edge"}))   # tapering tip
    c.append(((-0.2, -19.4, -0.4), (0.4, 0.9, 0.6), "blade_edge", {}))
    return c


WEAPONS = {
    # grip: the point in the fist the weapon turns about (file space); rotation: its rest rotation as a bone
    "vasto_baraggan": dict(bone="axe", parent="arm_right_lower", grip=(-6.8, 14.4, -0.6), rotation=[12, 0, -8],
                           cubes=_axe),
    "vasto_horned": dict(bone="sword", parent="arm_right_lower", grip=(-6.9, 13.4, -0.6), rotation=[0, 0, 0],
                         cubes=_sword),
}


# ----------------------------------------------------------------------------- Blockbench layout
def bb_json(o, ind=0):
    """Blockbench's .geo.json layout: tab indents, plain arrays on one line, UV face objects on one line."""
    t = "\t"

    def prim(x):
        return not isinstance(x, (dict, list)) or (isinstance(x, list) and all(not isinstance(y, (dict, list)) for y in x))
    if isinstance(o, dict):
        if not o:
            return "{}"
        if ind >= 6 and all(prim(v) for v in o.values()):
            return "{" + ", ".join(json.dumps(k) + ": " + bb_json(v, ind + 1) for k, v in o.items()) + "}"
        return "{\n" + ",\n".join(t * (ind + 1) + json.dumps(k) + ": " + bb_json(v, ind + 1) for k, v in o.items()) \
            + "\n" + t * ind + "}"
    if isinstance(o, list):
        if all(not isinstance(x, (dict, list)) for x in o):
            return "[" + ", ".join(json.dumps(x) for x in o) + "]"
        return "[\n" + ",\n".join(t * (ind + 1) + bb_json(v, ind + 1) for v in o) + "\n" + t * ind + "]"
    return json.dumps(o)


# ----------------------------------------------------------------------------- UV packing
FACE_DIMS = {"north": (0, 1), "south": (0, 1), "east": (2, 1), "west": (2, 1), "up": (0, 2), "down": (0, 2)}


def face_sizes(size):
    return {f: (max(1, int(math.ceil(size[a] - 1e-6))), max(1, int(math.ceil(size[b] - 1e-6))))
            for f, (a, b) in FACE_DIMS.items()}


def occupancy(bones, tw, th, skip):
    occ = np.zeros((th, tw), bool)
    for b in bones:
        if b["name"] == skip:
            continue
        for c in b.get("cubes", []):
            for f in c["uv"].values():
                u, v = f["uv"]
                w, h = f["uv_size"]
                occ[int(math.floor(min(v, v + h))):int(math.ceil(max(v, v + h))),
                    int(math.floor(min(u, u + w))):int(math.ceil(max(u, u + w)))] = True
    return occ


def pack(occ, rects):
    """Shelf-pack rects [(w, h)] into the free texels below the lowest used row (1 texel apart). Returns [(u, v)]."""
    th, tw = occ.shape
    used_rows = np.nonzero(occ.any(axis=1))[0]
    top = int(used_rows.max()) + 2 if len(used_rows) else 0
    out = [None] * len(rects)
    order = sorted(range(len(rects)), key=lambda i: -rects[i][1])
    u, v, shelf = 1, top, 0
    for i in order:
        w, h = rects[i]
        if u + w + 1 > tw:
            u, v, shelf = 1, v + shelf + 1, 0
        if v + h > th:
            raise RuntimeError("no free texture space for the weapon")
        assert not occ[v:v + h, u:u + w].any()
        out[i] = (u, v)
        u += w + 1
        shelf = max(shelf, h)
    return out


# ----------------------------------------------------------------------------- painting
def paint_face(img, K, u, v, w, h, ramp, face, mat):
    """Crisp pixel art in the face's K-times-finer rectangle: base fill, a lit top row and left column, a dark
    lower row and right column, an outline; blades get a bright line along the edge; gold gets a glint."""
    edge, dark, base, light = ramp
    x0, y0, W, H = u * K, v * K, w * K, h * K
    a = np.zeros((H, W, 3), np.uint8)
    a[:] = base
    if H > 2 and W > 2:
        a[1, 1:-1] = light
        a[1:-1, 1] = light
        a[-2, 1:-1] = dark
        a[1:-1, -2] = dark
    if mat in ("haft", "grip") and face not in ("up", "down"):
        for yy in range(2, H - 2, 4):                       # wrap / grain bands
            a[yy, 1:-1] = dark
    if mat == "gold" and W > 3 and H > 3:
        a[2, 2] = (255, 244, 196)
    if mat in ("axe_blade", "blade") and face in ("east", "west") and W > 4:
        a[:, 2] = light                                     # a hard bright line just behind the cutting edge
    joined = mat == "axe_blade" and face in ("east", "west")      # the crescent's rows read as one plate
    if joined:
        a[1, 1:-1] = base
        a[-2, 1:-1] = base
    else:
        a[0, :] = edge
        a[-1, :] = edge
    a[:, 0] = edge
    a[:, -1] = edge
    img[y0:y0 + H, x0:x0 + W, :3] = a
    img[y0:y0 + H, x0:x0 + W, 3] = 255


def paint(mid, geo=None):
    """Paint the weapon's UV rectangles into the texture on disk. Returns the number of texels written."""
    w = WEAPONS[mid]
    if geo is None:
        geo = json.load(open(os.path.join(MODEL_DIR, mid + ".geo.json"), encoding="utf-8"))
    g = geo["minecraft:geometry"][0]
    bone = next((b for b in g["bones"] if b["name"] == w["bone"]), None)
    if bone is None:
        return 0
    tp = os.path.join(TEX_DIR, mid + ".png")
    im = Image.open(tp).convert("RGBA")
    K = im.width // g["description"]["texture_width"]
    img = np.array(im)
    mats = [m for _, _, m, _ in w["cubes"]()]
    faces = [o for _, _, _, o in w["cubes"]()]
    n, was = 0, 0
    for c, mat, over in zip(bone["cubes"], mats, faces):
        for f, uv in c["uv"].items():
            m = over.get(f, mat)
            u, v = uv["uv"]
            fw, fh = uv["uv_size"]
            was += int((img[v * K:(v + fh) * K, u * K:(u + fw) * K, 3] > 0).sum())
            paint_face(img, K, uv["uv"][0], uv["uv"][1], uv["uv_size"][0], uv["uv_size"][1], PAL[m], f, m)
            n += uv["uv_size"][0] * uv["uv_size"][1]
    Image.fromarray(img, "RGBA").save(tp, optimize=False)
    if was:
        print("  note: %d pixels under the weapon's rectangles were not transparent before" % was)
    return n


# ----------------------------------------------------------------------------- the patch
def r4(x):
    return round(float(x), 4)


def patch(mid):
    w = WEAPONS[mid]
    gp = os.path.join(MODEL_DIR, mid + ".geo.json")
    raw = open(gp, "rb").read()
    text = raw.decode("utf-8")
    assert bb_json(json.loads(text)) == text.rstrip("\n") or bb_json(json.loads(text)) == text, \
        "%s: the .geo.json is not in the layout this script writes" % mid
    geo = json.loads(text)
    g = geo["minecraft:geometry"][0]
    tw, th = g["description"]["texture_width"], g["description"]["texture_height"]
    before = [b for b in g["bones"] if b["name"] != w["bone"]]
    occ = occupancy(g["bones"], tw, th, skip=w["bone"])
    gx, gy, gz = w["grip"]
    spec = w["cubes"]()
    rects, owners = [], []
    for ci, (o, s, _, _) in enumerate(spec):
        for f, wh in face_sizes(s).items():
            rects.append(wh)
            owners.append((ci, f))
    places = pack(occ, rects)
    cubes = [{"origin": [r4(gx + o[0]), r4(gy + o[1]), r4(gz + o[2])], "size": [r4(x) for x in s], "uv": {}}
             for o, s, _, _ in spec]
    for (ci, f), (u, v), (fw, fh) in zip(owners, places, rects):
        cubes[ci]["uv"][f] = {"uv": [u, v], "uv_size": [fw, fh]}
    for c in cubes:                                  # Blockbench's face order
        c["uv"] = {f: c["uv"][f] for f in ("north", "east", "south", "west", "up", "down")}
    bone = {"name": w["bone"], "parent": w["parent"], "pivot": [r4(x) for x in w["grip"]]}
    if any(w["rotation"]):
        bone["rotation"] = list(w["rotation"])
    bone["cubes"] = cubes
    # insert right after its parent's last descendant so the hierarchy reads naturally; keep every other bone
    bones = before
    idx = max(i for i, b in enumerate(bones) if b["name"] == w["parent"])
    bones.insert(idx + 1, bone)
    g["bones"] = bones
    out = bb_json(geo) + ("\n" if text.endswith("\n") else "")
    if b"\r\n" in raw:
        out = out.replace("\n", "\r\n")
    # nothing else changed
    old = {b["name"]: b for b in json.loads(text)["minecraft:geometry"][0]["bones"] if b["name"] != w["bone"]}
    new = {b["name"]: b for b in json.loads(out)["minecraft:geometry"][0]["bones"] if b["name"] != w["bone"]}
    assert old == new
    if out.encode("utf-8") != raw:
        open(gp, "wb").write(out.encode("utf-8"))
    n = paint(mid, geo)
    print("%-16s bone %-6s cubes %2d  uv rows %d-%d  texels painted %d" % (
        mid, w["bone"], len(cubes), min(p[1] for p in places), max(p[1] + r[1] for p, r in zip(places, rects)), n))


def main(ids):
    for mid in ids or list(WEAPONS):
        patch(mid)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
