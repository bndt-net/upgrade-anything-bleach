"""Orientation audit of every GeckoLib mob model (reads the real output files, changes nothing).

Convention (established from GeckoLib 5.5.7 and checked against the vanilla renderer):
  * GeometryCube.bake / GeometryBone.bake negate file X (origin.x, pivot.x, rotation x and y), so file +X is drawn at
    baked -X.
  * GeoEntityRenderer.applyRotations rotates the baked model by (180 - bodyYaw) about +Y.
  * With bodyYaw = 0 the entity looks along +Z (south). The 180 degree turn sends file -Z to +Z and file +X to
    world +X (east), which is on the left of an entity looking south.
  => a model's FRONT is file -Z (north) and file +X is the mob's LEFT. Feet belong at file y = 0.
  * Head look: DefaultAnimations.hardcodedHeadRotation sets bone rotX = -pitch, rotY = -netHeadYaw in baked space,
    which is file rotation (+pitch, +yaw): file X positive = look down, Y positive = turn to the mob's right (-X).

For each model this prints: feet (lowest y after bind rotations), top, width / depth vs the hitbox, horizontal
centre offset, where the head sits (Z < 0 = in front of the body centre), which side the *_left / *_right bones sit
on, where tails / wings / jaws / cero locators point, and whether the head bone pivots near the neck.

Usage: python orient_audit.py [--json out.json] [id ...]
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from geo import MODEL_DIR  # noqa: E402
from preview import rot_file, tr  # noqa: E402
from registry import HITBOX  # noqa: E402


def bone_mats(g):
    bones = {b["name"]: b for b in g["bones"]}
    mats = {}

    def m(name):
        if name in mats:
            return mats[name]
        b = bones[name]
        parent = m(b["parent"]) if b.get("parent") else np.eye(4)
        piv = np.array(b.get("pivot", [0, 0, 0]), dtype=float)
        rot = np.array(b.get("rotation", [0, 0, 0]), dtype=float)
        mats[name] = parent @ tr(piv) @ rot_file(rot) @ tr(-piv)
        return mats[name]
    for n in bones:
        m(n)
    return bones, mats


def cube_points(c, M):
    o = np.array(c["origin"], dtype=float)
    s = np.array(c["size"], dtype=float)
    inf = c.get("inflate", 0)
    lo, hi = o - inf, o + s + inf
    CM = M
    if "rotation" in c:
        piv = np.array(c.get("pivot", o + s / 2), dtype=float)
        CM = M @ tr(piv) @ rot_file(c["rotation"]) @ tr(-piv)
    pts = []
    for x in (lo[0], hi[0]):
        for y in (lo[1], hi[1]):
            for z in (lo[2], hi[2]):
                pts.append((CM @ np.array([x, y, z, 1.0]))[:3])
    vol = max(1e-3, float(np.prod(np.maximum(s, 0.05))))
    return np.array(pts), vol


def descendants(bones, root):
    out = {root}
    changed = True
    while changed:
        changed = False
        for n, b in bones.items():
            if b.get("parent") in out and n not in out:
                out.add(n)
                changed = True
    return out


def audit(mid):
    g = json.load(open(os.path.join(MODEL_DIR, mid + ".geo.json")))["minecraft:geometry"][0]
    bones, mats = bone_mats(g)
    pts_by_bone, vol_by_bone = {}, {}
    allpts = []
    for n, b in bones.items():
        P, V = [], 0.0
        for c in b.get("cubes", []):
            p, v = cube_points(c, mats[n])
            P.append(p)
            V += v
        if P:
            pts_by_bone[n] = np.vstack(P)
            vol_by_bone[n] = V
            allpts.append(pts_by_bone[n])
    A = np.vstack(allpts)
    lo, hi = A.min(0), A.max(0)

    def centroid(names):
        ps = [pts_by_bone[n].mean(0) * vol_by_bone[n] for n in names if n in pts_by_bone]
        ws = [vol_by_bone[n] for n in names if n in pts_by_bone]
        return (np.sum(ps, 0) / sum(ws)) if ws else None

    r = {"id": mid, "feet_y": round(float(lo[1]), 2), "top_y": round(float(hi[1]), 2),
         "x": [round(float(lo[0]), 1), round(float(hi[0]), 1)], "z": [round(float(lo[2]), 1), round(float(hi[2]), 1)]}
    hb = HITBOX.get(mid)
    if hb:
        r["hitbox"] = hb
        r["height_ratio"] = round(float(hi[1]) / 16 / hb[1], 2)
    # body reference: the "body" bone (own cubes only) or everything
    body_c = centroid(["body"]) if "body" in pts_by_bone else A.mean(0)
    r["body_c"] = [round(float(v), 1) for v in body_c]
    # head: the head bone and everything under it
    issues = []
    if "head" in bones:
        hset = descendants(bones, "head")
        hc = centroid(hset)
        if hc is not None:
            r["head_dz"] = round(float(hc[2] - body_c[2]), 1)
            r["head_dx"] = round(float(hc[0] - body_c[0]), 1)
            # front-most point of the head group vs the back-most
            hp = np.vstack([pts_by_bone[n] for n in hset if n in pts_by_bone])
            r["head_front_z"] = round(float(hp[:, 2].min()), 1)
            r["head_back_z"] = round(float(hp[:, 2].max()), 1)
            piv = np.array(bones["head"]["pivot"], dtype=float)
            # neck pivot: should sit at or below the head's lowest cube, not far above or in front
            r["head_pivot"] = [round(float(v), 1) for v in piv]
            r["head_bottom_y"] = round(float(hp[:, 1].min()), 1)
            if piv[1] > hp[:, 1].max():
                issues.append("head pivot above the head")
        if r.get("head_dz", 0) > 1.0:
            issues.append("head BEHIND body centre (dz=%+.1f)" % r["head_dz"])
    # jaw in front of / below head?
    if "jaw" in pts_by_bone and "head" in pts_by_bone:
        jc = pts_by_bone["jaw"].mean(0)
        hc0 = pts_by_bone["head"].mean(0)
        r["jaw_dz"] = round(float(jc[2] - hc0[2]), 1)
        r["jaw_dy"] = round(float(jc[1] - hc0[1]), 1)
        if r["jaw_dz"] > 1.5:
            issues.append("jaw behind head")
    # locator cero
    for n, b in bones.items():
        locs = b.get("locators") or {}
        for ln, lp in locs.items():
            if isinstance(lp, dict):
                lp = lp.get("offset", [0, 0, 0])
            p = (mats[n] @ np.array([*lp, 1.0]))[:3]
            r.setdefault("locators", {})[ln] = [round(float(v), 1) for v in p]
    if "cero" in bones:
        cb = bones["cero"]
        p = np.array(cb["pivot"], dtype=float)
        r["cero_pivot_z_vs_head"] = round(float(p[2] - (pts_by_bone["head"].mean(0)[2] if "head" in pts_by_bone else body_c[2])), 1)
        if r["cero_pivot_z_vs_head"] > 1:
            issues.append("cero pivot behind head")
    # sides
    side_bad = []
    for n in pts_by_bone:
        toks = n.split("_")
        c = centroid(descendants(bones, n)) if n in bones else None
        if c is None:
            continue
        dx = c[0] - body_c[0]
        if "left" in toks and dx < -0.5:
            side_bad.append("%s at x%+.1f" % (n, dx))
        if "right" in toks and dx > 0.5:
            side_bad.append("%s at x%+.1f" % (n, dx))
    if side_bad:
        issues.append("left/right: " + ", ".join(side_bad))
    # tails behind, wings behind or beside
    for key in ("tail", "wing", "haori_back", "jacket_back", "cloak_back", "hair_back", "skirt_back", "robe_back",
                "blazer_back", "tasset_back"):
        names = [n for n in pts_by_bone if n.startswith(key)]
        if names:
            c = centroid(names)
            dz = c[2] - body_c[2]
            r[key + "_dz"] = round(float(dz), 1)
            if dz < -0.5 and key != "tail" or (key == "tail" and dz < -2):
                issues.append("%s in FRONT (dz=%+.1f)" % (key, dz))
    if abs(lo[1]) > 0.6:
        issues.append("feet at y=%.2f" % lo[1])
    cx = (lo[0] + hi[0]) / 2
    if hb and abs(body_c[0]) > 1.0:
        issues.append("body off-centre x=%+.1f" % body_c[0])
    if hb and abs(body_c[2]) > max(2.0, hb[0] * 16 * 0.35):
        issues.append("body off-centre z=%+.1f" % body_c[2])
    if hb and not (0.75 <= r["height_ratio"] <= 1.3):
        issues.append("height %.2f x hitbox" % r["height_ratio"])
    r["issues"] = issues
    return r


def main(argv):
    out = None
    if argv and argv[0] == "--json":
        out, argv = argv[1], argv[2:]
    ids = argv or sorted(f[:-9] for f in os.listdir(MODEL_DIR) if f.endswith(".geo.json"))
    rows = [audit(i) for i in ids]
    print("%-32s %6s %6s %6s %7s %7s  %s" % ("model", "feet", "top", "h/hb", "head_dz", "head_dx", "issues"))
    for r in rows:
        print("%-32s %6.2f %6.1f %6s %7s %7s  %s" % (r["id"], r["feet_y"], r["top_y"], r.get("height_ratio", "-"),
                                                   r.get("head_dz", "-"), r.get("head_dx", "-"), "; ".join(r["issues"]) or "ok"))
    if out:
        with open(out, "w") as f:
            json.dump(rows, f, indent=1)
    return rows


if __name__ == "__main__":
    main(sys.argv[1:])
