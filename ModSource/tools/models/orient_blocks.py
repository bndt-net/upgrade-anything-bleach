"""Orientation sheet for every bleachmod block with a direction property (reads only the written JSON and textures).

Writes tools/preview/orientation/blocks_<n>.png. For each block, one panel per state of its direction property
(facing / axis / hanging / part, other properties at their first value), the block drawn with the blockstate's
x / y rotation, seen from above the south-east corner. On the ground: compass letters, a RED arrow toward the
state's FACING (for a block placed with getHorizontalDirection().getOpposite() this is toward the player who placed
it, so the front of a furnace-like block must face the red arrow), and the axis for axis states.

Model maths follow 26.3: default face UVs from BlockElement (north u = 16 - x ...), element rotation either
{origin, axis, angle} or the 26.3 free {x, y, z} (Rz Ry Rx), blockstate "y": a turns the model clockwise seen from
above (north -> east for 90), "x": a turns it about +X (applied before y).
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "items"))
import heldkit as hk  # noqa: E402
import heldrender as hr  # noqa: E402

ASSETS = hk.ASSETS
VANILLA = os.path.join(hk.MODSRC, "..", "References", "ModdingDocs", "minecraft-sources-26.3", "assets", "minecraft")
OUT = os.path.join(hk.TOOLS, "preview", "orientation")
DIRS = ("facing", "axis", "hanging", "part", "hinge", "half", "open", "wall")


def res_path(ref, kind, ext):
    ns, path = ref.split(":") if ":" in ref else ("minecraft", ref)
    base = ASSETS if ns == "bleachmod" else VANILLA
    return os.path.join(base, kind, path + ext)


def load_block_model(ref):
    """-> (elements, textures) with the parent chain resolved."""
    els, tex = None, {}
    chain = []
    while ref:
        p = res_path(ref, "models", ".json")
        if not os.path.exists(p):
            break
        j = json.load(open(p))
        chain.append(j)
        ref = j.get("parent")
        if ref and ref.startswith("builtin"):
            break
    for j in reversed(chain):
        tex.update(j.get("textures", {}))
    for j in chain:
        if "elements" in j:
            els = j["elements"]
            break
    def resolve(t, depth=0):
        if isinstance(t, dict):
            t = t.get("sprite")
        while t and t.startswith("#") and depth < 10:
            t = tex.get(t[1:])
            if isinstance(t, dict):
                t = t.get("sprite")
            depth += 1
        return t
    return els or [], {k: resolve(v) for k, v in tex.items()}


TEX_CACHE = {}


def texture(ref):
    if ref not in TEX_CACHE:
        p = res_path(ref, "textures", ".png")
        TEX_CACHE[ref] = np.asarray(Image.open(p).convert("RGBA")) if os.path.exists(p) else None
    return TEX_CACHE[ref]


def default_uv(f, t, d):
    return {"down": [f[0], 16 - t[2], t[0], 16 - f[2]], "up": [f[0], f[2], t[0], t[2]],
            "north": [16 - t[0], 16 - t[1], 16 - f[0], 16 - f[1]], "south": [f[0], 16 - t[1], t[0], 16 - f[1]],
            "west": [f[2], 16 - t[1], t[2], 16 - f[1]], "east": [16 - t[2], 16 - t[1], 16 - f[2], 16 - f[1]]}[d]


def face_corners(f, t, d):
    """TL, TR, BR, BL as seen from outside the face; outward normal."""
    x0, y0, z0 = f
    x1, y1, z1 = t
    return {
        "north": ([(x1, y1, z0), (x0, y1, z0), (x0, y0, z0), (x1, y0, z0)], (0, 0, -1)),
        "south": ([(x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1)], (0, 0, 1)),
        "west": ([(x0, y1, z0), (x0, y1, z1), (x0, y0, z1), (x0, y0, z0)], (-1, 0, 0)),
        "east": ([(x1, y1, z1), (x1, y1, z0), (x1, y0, z0), (x1, y0, z1)], (1, 0, 0)),
        "up": ([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], (0, 1, 0)),
        "down": ([(x0, y0, z1), (x1, y0, z1), (x1, y0, z0), (x0, y0, z0)], (0, -1, 0)),
    }[d]


def quads_for(ref):
    els, tex = load_block_model(ref)
    groups = {}
    for e in els:
        f, t = np.asarray(e["from"], float), np.asarray(e["to"], float)
        R, o = np.eye(3), np.zeros(3)
        r = e.get("rotation")
        if r:
            o = np.asarray(r.get("origin", [8, 8, 8]), float)
            if "axis" in r:
                R = {"x": hk.Rx, "y": hk.Ry, "z": hk.Rz}[r["axis"]](r.get("angle", 0))
            else:
                R = hk.element_matrix(r.get("x", 0), r.get("y", 0), r.get("z", 0))
        for d, fc in e.get("faces", {}).items():
            tref = fc.get("texture", "")
            tref = tex.get(tref[1:]) if tref.startswith("#") else tref
            img = texture(tref) if tref else None
            if img is None:
                continue
            uv = fc.get("uv") or default_uv(f, t, d)
            P, n = face_corners(f, t, d)
            P = (np.asarray(P, float) - o) @ R.T + o
            H, W = img.shape[:2]
            S = W / 16.0
            u0, v0, u1, v1 = uv
            rot = fc.get("rotation", 0)
            corners = [[u0, v0], [u1, v0], [u1, v1], [u0, v1]]
            k = (rot // 90) % 4
            corners = corners[k:] + corners[:k]
            uvp = np.array(corners) * S
            rect = (0, 0, W, min(H, W) if H > W else H)        # animated strips: first frame
            groups.setdefault(id(img), (img, []))[1].append(
                {"P": P / 16.0, "uv": uvp, "rect": rect, "n": R @ np.asarray(n, float)})
    return list(groups.values())


def state_matrix(x, y):
    # rotate about the block centre: first x, then y (clockwise from above for positive y)
    M = hr.M_T(0.5, 0.5, 0.5) @ hr.M_R(hk.Ry(-y)) @ hr.M_R(hk.Rx(-x)) @ hr.M_T(-0.5, -0.5, -0.5)
    return M


def look_camera(W, H, eye, scale):
    eye = np.asarray(eye, float)
    back = eye / np.linalg.norm(eye)
    right = np.cross((0, 1, 0), back)
    right /= np.linalg.norm(right)
    up = np.cross(back, right)
    R = np.stack([right, up, back])
    return hr.Camera(W, H, R, t=-(R @ np.array([0.5, 0.6, 0.5])), scale=scale, center=(W / 2, H / 2))


def ground_quads(col, pts):
    P = np.asarray(pts, float)
    return {"P": P, "n": np.array([0, 1.0, 0]), "col": col}


DIR_VEC = {"north": (0, 0, -1), "south": (0, 0, 1), "east": (1, 0, 0), "west": (-1, 0, 0)}


def arrow(direction, col=(220, 30, 30)):
    v = np.array(DIR_VEC[direction], float)
    side = np.array([-v[2], 0, v[0]])
    c = np.array([0.5, -0.01, 0.5])
    tail, head = c + v * 0.6, c + v * 1.25
    w = 0.07
    out = [ground_quads(col, [tail - side * w, head - side * w, head + side * w, tail + side * w])]
    tip = c + v * 1.5
    out.append(ground_quads(col, [head - side * 0.2, tip, tip, head + side * 0.2]))
    return out


def panel(ref, x, y, label, facing=None, axis=None, W=260, H=260):
    cv = hr.Canvas(W, H, (70, 76, 88))
    cam = look_camera(W, H, (1.6, 1.4, 2.2), 95)
    floor = [ground_quads((110, 116, 104), [(-1, -0.02, -1), (2, -0.02, -1), (2, -0.02, 2), (-1, -0.02, 2)])]
    cv.draw(floor, np.eye(4), cam, None, is_item=False)
    if facing in DIR_VEC:
        cv.draw(arrow(facing), np.eye(4), cam, None, is_item=False)
    if axis in ("x", "z"):
        cv.draw(arrow("east" if axis == "x" else "south", (40, 90, 230)), np.eye(4), cam, None, is_item=False)
        cv.draw(arrow("west" if axis == "x" else "north", (40, 90, 230)), np.eye(4), cam, None, is_item=False)
    M = state_matrix(x, y)
    for img, qs in quads_for(ref):
        cv.draw(qs, M, cam, img)
    im = cv.image()
    d = ImageDraw.Draw(im)
    for name, p in (("N", (0.5, 0, -0.9)), ("S", (0.5, 0, 1.9)), ("E", (1.9, 0, 0.5)), ("W", (-0.9, 0, 0.5))):
        q = cam.project((np.asarray(p, float) @ cam.R.T + cam.t)[None, :])[0]
        d.text((q[0] - 3, q[1] - 6), name, fill=(255, 255, 160))
    d.text((3, 2), label, fill=(255, 255, 255))
    return im


def directional_blocks():
    out = []
    for f in sorted(os.listdir(os.path.join(ASSETS, "blockstates"))):
        j = json.load(open(os.path.join(ASSETS, "blockstates", f)))
        if "variants" not in j:
            continue
        states = []
        for k, v in j["variants"].items():
            d = dict(kv.split("=") for kv in k.split(",") if "=" in kv)
            if not any(p in d for p in ("facing", "axis", "hanging", "part")):
                continue
            states.append((d, v[0] if isinstance(v, list) else v))
        if not states:
            continue
        others = sorted(set(states[0][0]) - {"facing", "axis", "hanging", "part", "wall"})
        first = {p: states[0][0][p] for p in others}
        # keep one state per (facing/axis/hanging/part/wall) with the other properties at their first value
        keep, seen = [], set()
        for d, v in states:
            if any(d.get(p) != first[p] for p in others):
                continue
            key = tuple((p, d.get(p)) for p in ("wall", "part", "hanging", "axis", "facing"))
            if key in seen:
                continue
            seen.add(key)
            keep.append((d, v))
        out.append((f[:-5], keep))
    return out


def main(argv):
    blocks = directional_blocks()
    if argv:
        blocks = [b for b in blocks if b[0] in argv]
    W = 260
    rows = []
    for name, states in blocks:
        ims = []
        for d, v in states:
            lab = "%s %s" % (name, ",".join("%s=%s" % kv for kv in d.items() if kv[0] in ("facing", "axis", "hanging", "part", "wall")))
            ims.append(panel(v["model"], v.get("x", 0), v.get("y", 0), lab[:44], d.get("facing"), d.get("axis")))
        rows.append(ims)
    per_sheet = 9
    os.makedirs(OUT, exist_ok=True)
    for s in range(0, len(rows), per_sheet):
        chunk = rows[s:s + per_sheet]
        cols = max(len(r) for r in chunk)
        sheet = Image.new("RGB", (cols * W, len(chunk) * W), (20, 20, 24))
        for i, r in enumerate(chunk):
            for k, im in enumerate(r):
                sheet.paste(im, (k * W, i * W))
        p = os.path.join(OUT, "blocks_%d.png" % (s // per_sheet + 1))
        sheet.save(p)
        print("wrote", p, [b[0] for b in blocks[s:s + per_sheet]])


if __name__ == "__main__":
    main(sys.argv[1:])
