"""Software preview of the generated GeckoLib models (reads the real output files).

For each mob writes tools/preview/models/<id>.png:
  top row   : front, three-quarter (front-left), three-quarter from behind (rest pose)
  bottom row: poses sampled from the animation file (idle, walk, strike, cast, die / fly)
plus tools/preview/models/_contact_sheet.png.

Transform maths follows GeckoLib 5.5.7 (GeometryBone/GeometryCube bake, RenderUtil.prepMatrixForBone):
bone = T(anim pos) T(pivot) R S T(-pivot); R in file space = Rz(-rz) Ry(ry) Rx(-rx).
Animation interpolation here is linear (easing ignored) - good enough to check poses.

Usage: python preview.py [id ...]
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from geo import MODEL_DIR, ANIM_DIR, TEX_DIR, TOOLS  # noqa: E402

OUT = os.path.join(TOOLS, "preview", "models")


def rx(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1]])


def ry(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s, 0], [0, 1, 0, 0], [-s, 0, c, 0], [0, 0, 0, 1]])


def rz(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])


def tr(v):
    m = np.eye(4)
    m[:3, 3] = v
    return m


def sc(v):
    return np.diag([v[0], v[1], v[2], 1.0])


def rot_file(r):
    d = math.pi / 180
    return rz(-r[2] * d) @ ry(r[1] * d) @ rx(-r[0] * d)


# ----------------------------------------------------------------------------- animation sampling
def sample_channel(keys, t):
    times = sorted((float(k), k) for k in keys)
    def val(k):
        v = keys[k]
        return v["vector"] if isinstance(v, dict) else v
    if t <= times[0][0]:
        return val(times[0][1])
    for i in range(len(times) - 1):
        t0, k0 = times[i]
        t1, k1 = times[i + 1]
        if t0 <= t <= t1:
            f = 0 if t1 == t0 else (t - t0) / (t1 - t0)
            a, b = val(k0), val(k1)
            return [a[j] + (b[j] - a[j]) * f for j in range(3)]
    return val(times[-1][1])


def pose_at(anim, t):
    out = {}
    if anim is None:
        return out
    for b, chs in anim.get("bones", {}).items():
        out[b] = {ch: sample_channel(k, t) for ch, k in chs.items()}
    return out


# ----------------------------------------------------------------------------- geometry
def build_faces(geo, pose):
    g = geo["minecraft:geometry"][0]
    bones = {b["name"]: b for b in g["bones"]}
    mats = {}

    def mat_of(name):
        if name in mats:
            return mats[name]
        b = bones[name]
        parent = mat_of(b["parent"]) if b.get("parent") else np.eye(4)
        piv = np.array(b.get("pivot", [0, 0, 0]), dtype=float)
        rot = np.array(b.get("rotation", [0, 0, 0]), dtype=float)
        p = pose.get(name, {})
        rot = rot + np.array(p.get("rotation", [0, 0, 0]))
        pos = np.array(p.get("position", [0, 0, 0]), dtype=float)
        scl = p.get("scale", [1, 1, 1])
        m = parent @ tr(pos) @ tr(piv) @ rot_file(rot) @ sc(scl) @ tr(-piv)
        mats[name] = m
        return m

    faces = []
    for b in g["bones"]:
        M = mat_of(b["name"])
        for c in b.get("cubes", []):
            o = np.array(c["origin"], dtype=float)
            s = np.array(c["size"], dtype=float)
            inf = c.get("inflate", 0)
            lo, hi = o - inf, o + s + inf
            CM = M
            if "rotation" in c:
                piv = np.array(c.get("pivot", o + s / 2), dtype=float)
                CM = M @ tr(piv) @ rot_file(c["rotation"]) @ tr(-piv)
            x0, y0, z0 = lo
            x1, y1, z1 = hi
            corners = {
                "north": ((x0, y1, z0), (x1, y1, z0), (x0, y0, z0)),
                "south": ((x1, y1, z1), (x0, y1, z1), (x1, y0, z1)),
                "east": ((x0, y1, z1), (x0, y1, z0), (x0, y0, z1)),
                "west": ((x1, y1, z0), (x1, y1, z1), (x1, y0, z0)),
                "up": ((x0, y1, z1), (x1, y1, z1), (x0, y1, z0)),
                "down": ((x0, y0, z0), (x1, y0, z0), (x0, y0, z1)),
            }
            normals = {"north": (0, 0, -1), "south": (0, 0, 1), "east": (-1, 0, 0), "west": (1, 0, 0),
                       "up": (0, 1, 0), "down": (0, -1, 0)}
            for f, uvd in c.get("uv", {}).items():
                tl, trr, bl = [CM @ np.array([*p, 1.0]) for p in corners[f]]
                n = CM[:3, :3] @ np.array(normals[f], dtype=float)
                faces.append((tl[:3], trr[:3], bl[:3], n, uvd["uv"], uvd["uv_size"]))
    return faces


def render(geo, tex, pose, yaw=0.0, pitch=0.0, size=(256, 256), scale=None, center=None, bg=None):
    W, H = size
    tex_a = np.asarray(tex.convert("RGBA")).astype(np.float64)
    th, tw = tex_a.shape[:2]
    desc = geo["minecraft:geometry"][0]["description"]      # a texture may be finer than the UV space says
    su, sv = tw / desc["texture_width"], th / desc["texture_height"]
    faces = build_faces(geo, pose)
    V = rx(math.radians(pitch))[:3, :3] @ ry(math.radians(yaw))[:3, :3]
    img = np.zeros((H, W, 3))
    if bg is None:
        gy = np.linspace(0, 1, H)[:, None]
        grad = np.array([46, 44, 58]) * (1 - gy) + np.array([22, 20, 28]) * gy
        img[:] = grad[:, None, :]
    zbuf = np.full((H, W), np.inf)
    cx, cy, s = center[0], center[1], scale
    light = np.array([-0.35, 0.75, -0.55])
    light /= np.linalg.norm(light)
    for tl, trr, bl, n, uv, uvs in faces:
        P = [V @ p for p in (tl, trr, bl)]
        nv = V @ n
        if nv[2] > 1e-6:
            continue
        def scr(p):
            return np.array([W / 2 + (p[0] - cx) * s, H * 0.92 - (p[1] - cy) * s, p[2]])
        A, B, C = scr(P[0]), scr(P[1]), scr(P[2])
        e1, e2 = B - A, C - A
        det = e1[0] * e2[1] - e1[1] * e2[0]
        if abs(det) < 1e-9:
            continue
        D = A + e1 + e2
        xs = [A[0], B[0], C[0], D[0]]
        ys = [A[1], B[1], C[1], D[1]]
        xa, xb = max(0, int(math.floor(min(xs)))), min(W - 1, int(math.ceil(max(xs))))
        ya, yb = max(0, int(math.floor(min(ys)))), min(H - 1, int(math.ceil(max(ys))))
        if xa > xb or ya > yb:
            continue
        gy, gx = np.mgrid[ya:yb + 1, xa:xb + 1]
        px = gx + 0.5 - A[0]
        py = gy + 0.5 - A[1]
        a = (px * e2[1] - py * e2[0]) / det
        b = (e1[0] * py - e1[1] * px) / det
        m = (a >= -1e-6) & (a <= 1 + 1e-6) & (b >= -1e-6) & (b <= 1 + 1e-6)
        if not m.any():
            continue
        z = A[2] + a * e1[2] + b * e2[2]
        u = np.clip(np.floor((uv[0] + np.clip(a, 0, 0.9999) * uvs[0]) * su), 0, tw - 1).astype(int)
        v = np.clip(np.floor((uv[1] + np.clip(b, 0, 0.9999) * uvs[1]) * sv), 0, th - 1).astype(int)
        texel = tex_a[v, u]
        m &= texel[:, :, 3] > 25
        m &= z < zbuf[ya:yb + 1, xa:xb + 1]
        if not m.any():
            continue
        nn = n / (np.linalg.norm(n) + 1e-9)
        lit = 0.72 + 0.28 * max(0.0, float(nn @ light))
        reg = img[ya:yb + 1, xa:xb + 1]
        reg[m] = texel[m][:, :3] * lit
        zbuf[ya:yb + 1, xa:xb + 1][m] = z[m]
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB")


def model_extent(geo):
    lo = np.array([1e9] * 3)
    hi = -lo
    for b in geo["minecraft:geometry"][0]["bones"]:
        for c in b.get("cubes", []):
            o = np.array(c["origin"])
            lo = np.minimum(lo, o)
            hi = np.maximum(hi, o + np.array(c["size"]))
    return lo, hi


def preview(mid):
    geo = json.load(open(os.path.join(MODEL_DIR, mid + ".geo.json")))
    anims = json.load(open(os.path.join(ANIM_DIR, mid + ".animation.json")))["animations"]
    tex = Image.open(os.path.join(TEX_DIR, mid + ".png"))
    lo, hi = model_extent(geo)
    span = max(hi[1] - min(0, lo[1]), hi[0] - lo[0], hi[2] - lo[2]) * 1.12
    cy = min(0, lo[1])
    big = 300
    scale = big * 0.86 / span
    views = [(0, 0, "front"), (-38, 14, "3/4"), (-90, 0, "side"), (150, 14, "back 3/4")]
    panels = []
    for yaw, pitch, label in views:
        im = render(geo, tex, {}, yaw, pitch, (big, big), scale, (0, cy))
        ImageDraw.Draw(im).text((4, 2), label, fill=(200, 200, 210))
        panels.append(im)
    # close-up of the head / mask
    bones = {b["name"]: b for b in geo["minecraft:geometry"][0]["bones"]}
    hb = bones.get("head") or bones.get("mask")
    if hb is not None:
        hy = hb["pivot"][1]
        hz = hb["pivot"][2]
        reg = max(hi[1] - hy, 6) * 2.2
        reg = max(reg, (hi[0] - lo[0]) * 0.35)
        hs = big * 0.9 / reg
        V = rx(math.radians(10))[:3, :3] @ ry(math.radians(-30))[:3, :3]
        pv = V @ np.array(hb["pivot"], dtype=float)
        im = render(geo, tex, {}, -30, 10, (big, big), hs, (pv[0], pv[1] - reg * 0.25))
        ImageDraw.Draw(im).text((4, 2), "head", fill=(200, 200, 210))
        panels.append(im)
    small = 200
    s2 = small * 0.80 / span
    poses = []
    want = [("misc.idle", 0.5), ("move.walk", 0.25), ("move.fly", 0.2), ("attack.strike", 0.45),
            ("attack.cast", 0.8), ("attack.special", 0.5), ("misc.hurt", 0.25), ("misc.roar", 0.5),
            ("misc.konso", 0.6), ("misc.die", None)]
    for name, frac in want:
        if name not in anims:
            continue
        a = anims[name]
        L = a.get("animation_length", 1)
        t = L if frac is None else (frac if name == "attack.cast" else frac * L)
        if name == "attack.strike":
            # find the strongest frame: sample and pick time with largest total rotation of arms/head
            best, bt = -1, t
            for i in range(1, 20):
                tt = L * i / 20
                pz = pose_at(a, tt)
                mag = sum(sum(abs(x) for x in ch.get("rotation", [0, 0, 0])) for ch in pz.values())
                if mag > best:
                    best, bt = mag, tt
            t = bt
        im = render(geo, tex, pose_at(a, t), 50 if name.startswith('attack') else -55, 12, (small, small), s2, (0, cy))
        ImageDraw.Draw(im).text((4, 2), "%s %.2fs" % (name, t), fill=(200, 200, 210))
        poses.append(im)
    W = max(big * len(panels), small * len(poses))
    sheet = Image.new("RGB", (W, big + small + 18), (16, 14, 20))
    for i, p in enumerate(panels):
        sheet.paste(p, (i * big, 18))
    for i, p in enumerate(poses):
        sheet.paste(p, (i * small, big + 18))
    g = geo["minecraft:geometry"][0]
    nc = sum(len(b.get("cubes", [])) for b in g["bones"])
    ImageDraw.Draw(sheet).text((4, 3), "%s  bones %d  cubes %d  tex %dx%d  height %.1f blocks" % (
        mid, len(g["bones"]), nc, g["description"]["texture_width"], g["description"]["texture_height"], hi[1] / 16),
        fill=(235, 235, 240))
    os.makedirs(OUT, exist_ok=True)
    sheet.save(os.path.join(OUT, mid + ".png"))
    return panels[1]


def main(ids):
    if not ids:
        ids = sorted(f[:-9] for f in os.listdir(MODEL_DIR) if f.endswith(".geo.json"))
    thumbs = []
    for mid in ids:
        print("preview", mid)
        thumbs.append((mid, preview(mid)))
    if len(thumbs) > 1:
        cols = 7
        tw = 180
        rows = (len(thumbs) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * tw, rows * (tw + 14)), (16, 14, 20))
        for i, (mid, im) in enumerate(thumbs):
            t = im.resize((tw, tw), Image.NEAREST)
            x, y = (i % cols) * tw, (i // cols) * (tw + 14)
            sheet.paste(t, (x, y + 14))
            ImageDraw.Draw(sheet).text((x + 3, y + 1), mid, fill=(230, 230, 235))
        sheet.save(os.path.join(OUT, "_contact_sheet.png"))


if __name__ == "__main__":
    main(sys.argv[1:])
