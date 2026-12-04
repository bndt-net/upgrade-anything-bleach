"""Validate the generated (or hand-made) GeckoLib files on disk.

Checks per mob: geo/animation JSON parse; geometry has texture size matching the PNG; every cube UV rect
lies inside the texture; bone parents exist; animation file has every required animation; animations
only reference bones that exist; keyframe times are within animation_length; model height vs hitbox.

    python ModSource/tools/models/validate.py [id ...]
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from PIL import Image  # noqa: E402

from geo import MODEL_DIR, ANIM_DIR, TEX_DIR  # noqa: E402
from registry import ROSTER, HITBOX, required_anims  # noqa: E402


def check(mid):
    errs, notes = [], []
    gp = os.path.join(MODEL_DIR, mid + ".geo.json")
    ap = os.path.join(ANIM_DIR, mid + ".animation.json")
    tp = os.path.join(TEX_DIR, mid + ".png")
    for p in (gp, ap, tp):
        if not os.path.exists(p):
            errs.append("missing " + os.path.basename(p))
    if errs:
        return errs, notes
    try:
        geo = json.load(open(gp, encoding="utf-8"))
        anim = json.load(open(ap, encoding="utf-8"))
    except ValueError as e:
        return ["JSON parse error: %s" % e], notes
    g = geo["minecraft:geometry"][0]
    d = g["description"]
    tw, th = d["texture_width"], d["texture_height"]
    im = Image.open(tp)
    # a texture may be a whole number of times finer than the UV space (hd_paint.py); GeckoLib scales UVs by
    # the size written in the model
    if im.size[0] % tw or im.size[1] % th or im.size[0] // tw != im.size[1] // th:
        errs.append("texture %s is not a whole multiple of geo %dx%d" % (im.size, tw, th))
    gl = os.path.join(TEX_DIR, mid + "_glowmask.png")
    if os.path.exists(gl) and Image.open(gl).size != im.size:
        errs.append("glowmask size differs from texture")
    names = set()
    top = 0
    for b in g["bones"]:
        if b["name"] in names:
            errs.append("duplicate bone " + b["name"])
        names.add(b["name"])
    for b in g["bones"]:
        if b.get("parent") and b["parent"] not in names:
            errs.append("bone %s has unknown parent %s" % (b["name"], b["parent"]))
        for c in b.get("cubes", []):
            top = max(top, c["origin"][1] + c["size"][1])
            for f, uv in c["uv"].items():
                u, v = uv["uv"]
                w, h = uv["uv_size"]
                if u < 0 or v < 0 or u + w > tw or v + h > th:
                    errs.append("uv out of texture on %s/%s" % (b["name"], f))
    anims = anim.get("animations", {})
    for req in required_anims(mid):
        if req not in anims:
            errs.append("missing animation " + req)
    for an, a in anims.items():
        L = a.get("animation_length", 0)
        for bn, chs in a.get("bones", {}).items():
            if bn not in names:
                errs.append("%s references unknown bone %s" % (an, bn))
            for ch, keys in chs.items():
                for t in keys:
                    if float(t) > L + 1e-6:
                        errs.append("%s/%s/%s key %s beyond length %s" % (an, bn, ch, t, L))
    try:
        import preview as _pv
        ys = [p[1] for f in _pv.build_faces(geo, {}) for p in f[:3]]
        top = max(ys)
    except Exception as e:  # preview needs numpy; fall back to the raw cube top
        notes.append("height check used raw cubes (%s)" % e)
    hb = HITBOX.get(mid)
    if hb:
        want = hb[1] * 16
        if not (0.8 * want <= top <= 1.25 * want):
            notes.append("model top %.1f px vs hitbox height %.1f px" % (top, want))
    return errs, notes


def main(ids=None):
    ids = ids or ROSTER
    ok = True
    for mid in ids:
        errs, notes = check(mid)
        status = "OK " if not errs else "ERR"
        print("validate %-20s %s %s" % (mid, status, "; ".join(errs + notes)))
        ok &= not errs
    return ok


if __name__ == "__main__":
    sys.exit(0 if main(sys.argv[1:]) else 1)
