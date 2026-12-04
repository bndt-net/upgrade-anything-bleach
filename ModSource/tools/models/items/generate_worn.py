"""Build, validate and preview the WORN charm models (charms drawn on the player's body).

Usage (from anywhere):  python ModSource/tools/models/items/generate_worn.py [charm_id ...]
Writes, per charm:
  src/main/resources/assets/bleachmod/models/item/<id>_worn.json
  src/main/resources/assets/bleachmod/textures/item/worn/<id>.png
and the previews
  tools/preview/worn/_worn_closeups.png   every charm alone, two angles
  tools/preview/worn/_worn_sheet.png      player figures wearing realistic three-charm loadouts

The designs live in worn_designs.py (sculpting helpers in wornkit.py); this file writes, checks and
renders them. Uses the Modeler's heldkit / heldrender read-only.

Conventions (must match client/charm/CharmLayer.java and CharmAnchors.java):
  * one model unit = one player pixel; the model's centre (8, 8, 8) lands on the anchor point
  * the charm's face looks north (-Z); +Y is up; model +X ends up on the PLAYER'S RIGHT
    (layer transform: rotY 180, scale(s, -s, -s), translate(-0.5), same as CustomHeadLayer)
  * the models carry no display transforms; the layer places them directly
Anchors are read from CharmAnchors.java for the preview, so the table stays in one place.
"""
import json
import os
import re
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import heldkit as hk  # noqa: E402
import heldrender as hr  # noqa: E402
import worn_designs as wd  # noqa: E402

WORN_TEX_DIR = wd.WORN_TEX_DIR
PREVIEW_DIR = os.path.join(hk.TOOLS, "preview", "worn")
ANCHORS_JAVA = os.path.join(hk.MODSRC, "src", "main", "java", "com", "bleachmod", "client", "charm",
                            "CharmAnchors.java")
BUILDERS = wd.BUILDERS


# ----------------------------------------------------------------------------- validation
def validate(item_id):
    errs = []
    with open(os.path.join(hk.MODEL_DIR, item_id + "_worn.json")) as f:
        m = json.load(f)
    for k, ref in m["textures"].items():
        ns, path = ref.split(":")
        if not os.path.exists(os.path.join(hk.ASSETS, "textures", path + ".png")):
            errs.append("missing texture %s=%s" % (k, ref))
    tex = np.asarray(Image.open(os.path.join(WORN_TEX_DIR, item_id + ".png")).convert("RGBA"))
    S = tex.shape[0] / 16.0
    for i, e in enumerate(m["elements"]):
        for key in ("from", "to"):
            if any(v < hk.MIN_EXTENT or v > hk.MAX_EXTENT for v in e[key]):
                errs.append("element %d %s out of range %s" % (i, key, e[key]))
        if any(a > b for a, b in zip(e["from"], e["to"])):
            errs.append("element %d from > to" % i)
        if not e["faces"]:
            errs.append("element %d has no faces" % i)
        for d, fc in e["faces"].items():
            u0, v0, u1, v1 = fc["uv"]
            if not all(0 <= x <= 16 for x in (u0, v0, u1, v1)):
                errs.append("uv out of range in element %d" % i)
            a = tex[int(round(v0 * S)):int(round(v1 * S)), int(round(u0 * S)):int(round(u1 * S)), 3]
            if a.size == 0 or a.min() < 255:
                errs.append("face %s of element %d samples transparent texels" % (d, i))
    return errs, len(m["elements"])


# ----------------------------------------------------------------------------- anchors
ROW = re.compile(r'row\("(\w+)",\s*Part\.(\w+),\s*(.*)\);')


def read_anchors():
    out = {}
    with open(ANCHORS_JAVA, encoding="utf-8") as f:
        for line in f:
            mm = ROW.search(line)
            if not mm:
                continue
            args = [a.strip() for a in mm.group(3).split(",")]
            nums = [float(a.rstrip("f")) if not a.startswith('"') else a.strip('"') for a in args]
            x, y, z, yaw, pitch, roll, scale, group, sx, sy, sz, sdx, ssx = nums
            out[mm.group(1)] = dict(part=mm.group(2), pos=(x, y, z), rot=(yaw, pitch, roll), scale=scale,
                                    group=group, step=(sx, sy, sz))
    return out


# ----------------------------------------------------------------------------- rendering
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
            S = T / 16.0
            uv = np.array([[u0, v0], [u1, v0], [u1, v1], [u0, v1]]) * S
            rect = (int(round(min(u0, u1) * S)), int(round(min(v0, v1) * S)),
                    int(round(max(u0, u1) * S)), int(round(max(v0, v1) * S)))
            quads.append({"P": ((P - o) @ R.T + o) / 16.0, "uv": uv, "rect": rect, "n": R @ n})
    return quads


def worn_quads(item_id):
    with open(os.path.join(hk.MODEL_DIR, item_id + "_worn.json")) as f:
        js = json.load(f)
    tex = np.asarray(Image.open(os.path.join(WORN_TEX_DIR, item_id + ".png")).convert("RGBA"))
    return tex, quads_from(js, tex)


PART_PIVOT = {"HEAD": (0, 0, 0), "BODY": (0, 0, 0), "RIGHT_ARM": (-5, 2, 0), "LEFT_ARM": (5, 2, 0)}
POSE_PLAYER = {
    "head": ((0, 0, 0), (-4, -8, -4), (4, 0, 4)),
    "body": ((0, 0, 0), (-4, 0, -2), (4, 12, 2)),
    "right_arm": ((-5, 2, 0), (-3, -2, -2), (1, 10, 2)),
    "left_arm": ((5, 2, 0), (-1, -2, -2), (3, 10, 2)),
    "right_leg": ((-1.9, 12, 0), (-2, 0, -2), (2, 12, 2)),
    "left_leg": ((1.9, 12, 0), (-2, 0, -2), (2, 12, 2)),
}
# a plain shinigami: skin head, black shihakusho, white sash band drawn as a separate box
SKIN = {"head": (200, 164, 132), "body": (38, 38, 46), "right_arm": (70, 70, 84), "left_arm": (70, 70, 84),
        "right_leg": (30, 30, 36), "left_leg": (30, 30, 36)}


def charm_matrix(a, index=0):
    """Same chain as CharmLayer.submit (wide model, standing pose)."""
    pos = np.asarray(a["pos"], float) + index * np.asarray(a["step"], float)
    yaw, pitch, roll = a["rot"]
    s = a["scale"]
    return (hr.entity_matrix(0) @ hr.M_T(*(np.asarray(PART_PIVOT[a["part"]], float) / 16))
            @ hr.M_T(*(pos / 16)) @ hr.M_R(hk.Ry(yaw)) @ hr.M_R(hk.Rx(pitch)) @ hr.M_R(hk.Rz(roll))
            @ hr.M_R(hk.Ry(180)) @ hr.M_S(s, -s, -s) @ hr.M_T(-0.5, -0.5, -0.5))


def player_quads():
    out = []
    boxes = dict(POSE_PLAYER)
    for name, (pv, lo, hi) in boxes.items():
        mtx = hr.M_T(*(np.asarray(pv, float) / 16)) @ hr.M_S(1 / 16)
        for d, P, n in hr.box_quads(lo, hi):
            col = SKIN[name]
            out.append({"P": P @ mtx[:3, :3].T + mtx[:3, 3], "n": hk.vnorm(n), "col": col})
    # face: two eyes so the eyepatch side can be judged; sash (obi) line at y 8.0 .. 9.4
    for x0 in (-3, 1):
        P = np.array([[x0 + 2, -4, -4.01], [x0, -4, -4.01], [x0, -3, -4.01], [x0 + 2, -3, -4.01]]) / 16
        out.append({"P": P, "n": np.array([0, 0, -1.0]), "col": (40, 30, 30)})
    for d, P, n in hr.box_quads((-4.02, 8.0, -2.02), (4.02, 9.4, 2.02)):
        if d in ("up", "down"):
            continue
        out.append({"P": P / 16, "n": hk.vnorm(n), "col": (210, 206, 196)})
    return out


def panel(ids, anchors, yaw, title, W=420, H=560, pp=470.0, pitch=8, focus=1.15):
    cv = hr.Canvas(W, H, (176, 186, 198))
    R = hk.Rx(pitch) @ hk.Ry(yaw)
    cam = hr.Camera(W, H, R, t=(0, 0, 0), scale=pp)
    cam.t = -(R @ np.array([0, focus, 0]))
    cv.draw(player_quads(), hr.entity_matrix(0), cam, None, is_item=False)
    used = {}
    for i in ids:
        a = anchors.get(i)
        if a is None or not os.path.exists(os.path.join(hk.MODEL_DIR, i + "_worn.json")):
            continue
        k = used.get(a["group"], 0)
        used[a["group"]] = k + 1
        tex, quads = worn_quads(i)
        cv.draw(quads, charm_matrix(a, k), cam, tex)
    img = cv.image()
    hr.label(img, title, 15)
    return img


LOADOUTS = [
    ("Substitute", ["substitute_badge", "chappy_keychain", "bone_charm"]),
    ("Captain", ["lieutenants_badge", "limiter_seal", "omamori"]),
    ("Kenpachi", ["kenpachi_eyepatch", "kenpachi_bells", "fang_necklace"]),
    ("Quincy / Fullbring", ["quincy_cross", "fullbring_focus", "sekkiseki_pendant"]),
    ("Aizen", ["hogyoku", "soul_chain_link", "hell_butterfly"]),
    ("Kido", ["reishi_ward", "gigai_charm", "mask_fragment_charm"]),
    ("Espada", ["espada_sigil_6", "espada_sigil_4", "espada_sigil_1"]),
    ("Espada mix", ["espada_sigil_5", "kenpachi_eyepatch", "mask_fragment_charm"]),
]


def preview(ids):
    anchors = read_anchors()
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    # sheet: each loadout front three-quarter and back three-quarter
    tiles = []
    for name, lo in LOADOUTS:
        back = any(i.startswith("espada") or i == "gigai_charm" for i in lo)
        a = panel(lo, anchors, 28, name + " (front)")
        b = panel(lo, anchors, 152 if back else -62, name + (" (back)" if back else " (left side)"))
        t = Image.new("RGB", (a.width + b.width, a.height))
        t.paste(a, (0, 0))
        t.paste(b, (a.width, 0))
        tiles.append(t)
    cols = 2
    tw, th = tiles[0].size
    sheet = Image.new("RGB", (tw * cols, th * ((len(tiles) + cols - 1) // cols)), (0, 0, 0))
    for k, t in enumerate(tiles):
        sheet.paste(t, ((k % cols) * tw, (k // cols) * th))
    path = os.path.join(PREVIEW_DIR, "_worn_sheet.png")
    sheet.save(path)
    # close-ups: two angles per charm
    close = [closeup_pair(i) for i in ids]
    cw, ch = close[0].size
    cols = 4
    cs = Image.new("RGB", (cols * cw, ((len(close) + cols - 1) // cols) * ch), (0, 0, 0))
    for k, im in enumerate(close):
        cs.paste(im, ((k % cols) * cw, (k // cols) * ch))
    cs.save(os.path.join(PREVIEW_DIR, "_worn_closeups.png"))
    return path


def render_view(tex, quads, yaw, pitch, W, H, bg=(46, 50, 58), fill=0.84, lights=None):
    """The model alone as a viewer facing the wearer sees it, turned by yaw / pitch."""
    R = hk.Rx(pitch) @ hk.Ry(180 + yaw)
    pts = np.concatenate([q["P"] for q in quads]) @ R.T
    lo, hi = pts.min(0), pts.max(0)
    sc = fill / max((hi[0] - lo[0]) / W, (hi[1] - lo[1]) / H)
    ctr = (lo + hi) / 2
    cam = hr.Camera(W, H, R, t=(-ctr[0], -ctr[1], 0), scale=sc)
    cv = hr.Canvas(W, H, bg)
    if lights is None:
        lights = (hk.vnorm(R.T @ hk.vnorm((-0.35, 0.6, 0.75))), hk.vnorm(R.T @ hk.vnorm((0.4, 0.2, 0.6))))
    cv.draw(quads, np.eye(4), cam, tex, lights=lights)
    return cv


def closeup_pair(item_id, S=300):
    tex, quads = worn_quads(item_id)
    a = render_view(tex, quads, 22, 12, S, S).image()
    b = render_view(tex, quads, -58, 28, S, S).image()
    im = Image.new("RGB", (2 * S, S))
    im.paste(a, (0, 0))
    im.paste(b, (S, 0))
    hr.label(im, item_id, 15)
    return im


def main(ids):
    ok = True
    for item in ids:
        m = BUILDERS[item]()
        D = m.write()
        errs, n = validate(item)
        print("%-20s %3d elements  %.2f texels/unit  %s" % (item, n, D, "OK" if not errs else "ERRORS"))
        for e in errs:
            print("   ", e)
            ok = False
    print("preview:", preview(list(BUILDERS)))
    return ok


if __name__ == "__main__":
    sys.exit(0 if main(sys.argv[1:] or list(BUILDERS)) else 1)
