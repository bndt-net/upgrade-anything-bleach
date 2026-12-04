"""Orientation sheet for the 3D held items, BOTH hands (reads only the written model JSON and texture).

Writes tools/preview/orientation/held_3d.png (and held_3d_2.png ... , ROWS items per page). One row per item:
  front    third person seen from in front of the player, item in the right AND the left hand
  R side   third person from the player's right (front of the player to the right of the panel)
  L side   third person from the player's left  (front of the player to the left of the panel)
  1st      first person, both hands
A red cube marks the model's +X side near the tip (heldkit: the cutting edge side), a blue cube the -X side (spine).
The left hand must show the same edge direction as the right hand (red toward the front / outward in both).
The faded player on the left of each side view holds a vanilla diamond sword with vanilla handheld.json, both hands,
for reference.

Left-hand chain (26.3): ItemInHandLayer translates (-1/16, 2/16, -10/16) instead of (+1/16, ...), the left arm pivot
is (+5, 2, 0); ItemTransform.apply(leftHand = true) negates translation x and rotation y, z.
First person: FirstPersonHandsAndItemsRenderer.applyItemArmTransform translates (-0.56, -0.52, -0.72) for the left.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import heldkit as hk  # noqa: E402
import heldrender as hr  # noqa: E402
from generate_held import ITEMS, available  # noqa: E402

OUT = os.path.join(hk.TOOLS, "preview", "orientation")
ROWS = 8
VANILLA = dict(hr.VANILLA_HANDHELD_DISPLAY)
VANILLA["thirdperson_lefthand"] = {"rotation": [0, 90, -55], "translation": [0, 4.0, 0.5], "scale": [0.85] * 3}
VANILLA["firstperson_lefthand"] = {"rotation": [0, 90, -25], "translation": [1.13, 3.2, 1.13], "scale": [0.68] * 3}


def item_transform(d, left):
    if d is None:
        return hr.M_T(-0.5, -0.5, -0.5)
    t = np.asarray(d.get("translation", [0, 0, 0]), float) / 16.0
    r = list(d.get("rotation", [0, 0, 0]))
    if left:
        t = t.copy()
        t[0] = -t[0]
        r = [r[0], -r[1], -r[2]]
    s = d.get("scale", [1, 1, 1])
    m = hr.M_T(*t) @ hr.M_R(hk.transform_matrix(*r)) @ hr.M_S(*s)
    rr = d.get("right_rotation")
    if rr:
        rr = [rr[0], -rr[1], -rr[2]] if left else rr
        m = m @ hr.M_R(hk.transform_matrix(*rr))
    return m @ hr.M_T(-0.5, -0.5, -0.5)


def tp_matrix(display, left, base=None):
    base = hr.entity_matrix(0) if base is None else base
    sx = 1 if left else -1
    key = "thirdperson_lefthand" if left else "thirdperson_righthand"
    d = display.get(key) or display.get("thirdperson_righthand")
    return (base @ hr.M_T(sx * 5 / 16, 2 / 16, 0) @ hr.M_R(hk.Rx(hr.ARM_X))
            @ hr.M_R(hk.Rx(-90)) @ hr.M_R(hk.Ry(180)) @ hr.M_T((-1 if left else 1) / 16, 2 / 16, -10 / 16)
            @ item_transform(d, left))


def fp_matrix(display, left):
    key = "firstperson_lefthand" if left else "firstperson_righthand"
    d = display.get(key) or display.get("firstperson_righthand")
    return hr.M_T(-0.56 if left else 0.56, -0.52, -0.72) @ item_transform(d, left)


def player(left_item_arm=True):
    out = []
    for name, (pv, lo, hi, xr) in hr.PLAYER.items():
        if name == "left_arm":
            xr = hr.ARM_X
        m = hr.M_T(*(np.asarray(pv, float) / 16)) @ hr.M_R(hk.Rx(xr)) @ hr.M_S(1 / 16)
        for d, P, n in hr.box_quads(lo, hi):
            Pm = P @ m[:3, :3].T + m[:3, 3]
            out.append({"P": Pm, "n": hk.vnorm(m[:3, :3] @ n), "col": hr.PLAYER_COL[name]})
    return out


def markers(quads):
    P = np.concatenate([q["P"] for q in quads]) * 16
    lo, hi = P.min(0), P.max(0)
    y = lo[1] + 0.85 * (hi[1] - lo[1])
    cz = (lo[2] + hi[2]) / 2
    out = []
    for x, col in ((hi[0] + 0.3, (230, 30, 30)), (lo[0] - 1.8, (40, 90, 255))):
        for d, Pq, n in hr.box_quads((x, y - 0.75, cz - 0.75), (x + 1.5, y + 0.75, cz + 0.75)):
            out.append({"P": Pq / 16.0, "n": np.asarray(n, float), "col": col})
    return out


def panel(m, tex, quads, mk, view, W=330, H=330):
    cv = hr.Canvas(W, H, (196, 204, 214))
    vt, vq = hr.vanilla_sword()
    if view == "fp":
        W = int(H * 16 / 9)
        cam = hr.Camera(W, H, persp=True)
        cv = hr.Canvas(W, H, hr.sky)
        for left in (False, True):
            M = fp_matrix(m["display"], left)
            cv.draw(quads, M, cam, tex)
            cv.draw(mk, M, cam, None, is_item=False)
        return cv.image()
    if view == "rclose":
        R = np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]], float)
        M = tp_matrix(m["display"], False)
        P = np.concatenate([q["P"] for q in quads])
        c = (P @ M[:3, :3].T + M[:3, 3]).mean(0)
        span = np.ptp(P @ M[:3, :3].T, axis=0).max()
        cam = hr.Camera(W, H, R, t=-(R @ c), scale=W * 0.8 / max(span, 0.2), center=(W / 2, H / 2))
        cv.draw(player(), hr.entity_matrix(0), cam, None, is_item=False)
        cv.draw(quads, M, cam, tex)
        cv.draw(mk, M, cam, None, is_item=False)
        return cv.image()
    if view == "front":
        R = np.eye(3)
        cam = hr.Camera(W, H, R, t=(0, -1.0, 0), scale=150, center=(W / 2, H / 2))
        ents = [(hr.entity_matrix(0), m, tex, quads, mk)]
    else:
        if view == "right":
            R = np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]], float)
            off = hr.M_T(0.8, 0, -1.4)
        else:
            R = np.array([[0, 0, -1], [0, 1, 0], [1, 0, 0]], float)
            off = hr.M_T(-0.8, 0, -1.4)
        cam = hr.Camera(W, H, R, t=(0, -1.0, 0), scale=120, center=(W * 0.5, H * 0.5))
        ents = [(hr.entity_matrix(0), m, tex, quads, mk), (off @ hr.entity_matrix(0), {"display": VANILLA}, vt, vq, None)]
    for base, mm, tx, qq, mkq in ents:
        cv.draw(player(), base, cam, None, is_item=False)
        for left in (False, True):
            M = tp_matrix(mm["display"], left, base)
            cv.draw(qq, M, cam, tx, is_item=mkq is not None)
            if mkq:
                cv.draw(mkq, M, cam, None, is_item=False)
    return cv.image()


def page(ids, path):
    views = [("front", "3rd person, front (both hands)"), ("right", "3rd, from player's right"),
             ("left", "3rd, from player's left"), ("rclose", "right hand close, from the right"),
             ("fp", "1st person, both hands")]
    W = 330
    sheet = Image.new("RGB", (W * (len(views) - 1) + int(W * 16 / 9), len(ids) * (W + 18)), (24, 24, 28))
    d = ImageDraw.Draw(sheet)
    for r, item in enumerate(ids):
        m, tex, quads = hr.load_model(item)
        mk = markers(quads)
        for c, (v, lab) in enumerate(views):
            im = panel(m, tex, quads, mk, v)
            sheet.paste(im, (c * W, r * (W + 18) + 18))
            d.text((c * W + 4, r * (W + 18) + 3), "%s - %s" % (item, lab), fill=(255, 255, 255))
    sheet.save(path)
    print("wrote", path)


def main(ids):
    ids = ids or available(ITEMS)
    os.makedirs(OUT, exist_ok=True)
    pages = [ids[k:k + ROWS] for k in range(0, len(ids), ROWS)]
    for n, chunk in enumerate(pages):
        page(chunk, os.path.join(OUT, "held_3d.png" if n == 0 else "held_3d_%d.png" % (n + 1)))
    k = len(pages) + 1
    while os.path.exists(os.path.join(OUT, "held_3d_%d.png" % k)):
        os.remove(os.path.join(OUT, "held_3d_%d.png" % k))
        k += 1


if __name__ == "__main__":
    main(sys.argv[1:])
