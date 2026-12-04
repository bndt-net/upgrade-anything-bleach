"""Build, validate and preview the 3D armour part models.

Usage:  python ModSource/tools/models/armor/generate_armor.py [set ...]      (default: every set)
        python ModSource/tools/models/armor/generate_armor.py --preview-only [set ...]
Writes, per part model:
  src/main/resources/assets/bleachmod/models/item/armor/<model>.json
  src/main/resources/assets/bleachmod/textures/item/armor/<model>.png
and the preview  tools/preview/armor_3d.png  (every set worn on a player figure over its painted shell:
front, three-quarter, back, mid-stride side view, sneaking side view).

Placement and sway follow client/armor/ArmorGeometryLayer.java exactly; anchors and sway values are read from
client/armor/ArmorParts.java (the single table), and every design is checked against its row.
Deterministic: no randomness, same input -> same files.
"""
import json
import math
import os
import re
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import armorkit as ak  # noqa: E402
import armor_sets as ad  # noqa: E402
import heldkit as hk  # noqa: E402
import heldrender as hr  # noqa: E402

PARTS_JAVA = os.path.join(hk.MODSRC, "src", "main", "java", "com", "bleachmod", "client", "armor", "ArmorParts.java")
EQUIP = os.path.join(hk.ASSETS, "textures", "entity", "equipment")
PREVIEW = os.path.join(hk.TOOLS, "preview", "armor_3d.png")

# set -> (equipment asset, [(item, slot)])
SETS = {
    "shihakusho": ("shihakusho", [("shihakusho_kosode", "chest"), ("shihakusho_hakama", "legs"),
                                  ("shihakusho_waraji", "feet")]),
    "captains_haori": ("captains_haori", [("captains_haori", "chest"), ("shihakusho_hakama", "legs"),
                                          ("shihakusho_waraji", "feet")]),
    "academy_uniform": ("academy_uniform", [("academy_kosode", "chest"), ("academy_hakama", "legs")]),
    "kido_corps": ("kido_corps", [("kido_hood", "head"), ("kido_robe", "chest"), ("kido_sash", "legs")]),
    "arrancar_uniform": ("arrancar_uniform", [("arrancar_jacket", "chest"), ("arrancar_hakama", "legs")]),
    "royal_guard_robes": ("royal_guard_robes", [("royal_guard_robe", "chest"), ("royal_guard_hakama", "legs"),
                                                ("royal_guard_zori", "feet")]),
    "quincy_uniform": ("quincy_uniform", [("quincy_mantle", "head"), ("quincy_tunic", "chest"),
                                          ("quincy_trousers", "legs")]),
    "hollow_bone": ("hollow_bone", [("bone_helm", "head"), ("bone_cuirass", "chest"), ("bone_greaves", "legs"),
                                    ("bone_sabatons", "feet")]),
    "onmitsukido": ("onmitsukido", [("onmitsu_hood", "head"), ("onmitsu_garb", "chest"), ("onmitsu_leggings", "legs"),
                                    ("onmitsu_tabi", "feet")]),
    "adjuchas_hide": ("adjuchas_hide", [("adjuchas_mask", "head"), ("adjuchas_mantle", "chest"),
                                        ("adjuchas_leggings", "legs"), ("adjuchas_claws", "feet")]),
    "menos_cloak": ("menos_cloak", [("menos_cloak", "chest")]),
    "tentoken": ("tentoken", [("tentoken", "chest")]),
    "crown_of_hueco_mundo": ("crown_of_hueco_mundo", [("crown_of_hueco_mundo", "head")]),
    "hierro": ("hierro", [("hierro_helm", "head"), ("hierro_cuirass", "chest"), ("hierro_greaves", "legs"),
                          ("hierro_sabatons", "feet")]),
}

# ----------------------------------------------------------------------------- the Java table
ROW = re.compile(r'row\("(\w+)",\s*"(\w+)",\s*Bone\.(\w+),\s*([-\d.]+)f,\s*([-\d.]+)f,\s*([-\d.]+)f,\s*'
                 r'Sway\.(\w+),\s*([-\d.]+)f,\s*([-\d.]+)f,\s*([-\d.]+)f\);')
CONST = re.compile(r'static final float (\w+) = ([-\d.]+)f;')


def read_table():
    rows, consts = [], {}
    with open(PARTS_JAVA, encoding="utf-8") as f:
        for line in f:
            m = ROW.search(line)
            if m:
                g = m.groups()
                rows.append(dict(item=g[0], model=g[1], bone=g[2], anchor=np.array([float(g[3]), float(g[4]), float(g[5])]),
                                 sway=g[6], gain=float(g[7]), cape=float(g[8]), slim=float(g[9])))
            c = CONST.search(line)
            if c:
                consts[c.group(1)] = float(c.group(2))
    return rows, consts


# ----------------------------------------------------------------------------- building
def build_one(args):
    set_name, idx = args
    m = ad.BUILDERS[set_name]()[idx]
    n, T = m.write()
    errs = validate(m.id)
    return m.id, m.bone, tuple(np.round(m.anchor, 4)), n, T, errs, m.item, m.sway, m.gain, m.cape


def validate(name):
    errs = []
    with open(os.path.join(ak.MODEL_DIR, name + ".json")) as f:
        js = json.load(f)
    tex = np.asarray(Image.open(os.path.join(ak.TEX_DIR, name + ".png")).convert("RGBA"))
    S = tex.shape[0] / 16.0
    for i, e in enumerate(js["elements"]):
        for key in ("from", "to"):
            if any(v < hk.MIN_EXTENT or v > hk.MAX_EXTENT for v in e[key]):
                errs.append("element %d %s out of range %s" % (i, key, e[key]))
        for d, fc in e["faces"].items():
            u0, v0, u1, v1 = fc["uv"]
            a = tex[int(round(v0 * S)):int(round(v1 * S)), int(round(u0 * S)):int(round(u1 * S)), 3]
            if a.size == 0 or a.min() < 255:
                errs.append("face %s of element %d samples transparent texels" % (d, i))
    return errs


# ----------------------------------------------------------------------------- the player figure
BOXES = {   # part: (lo, hi) around its pivot, texture origin, mirrored
    "head": ((-4, -8, -4), (4, 0, 4), (0, 0), False),
    "body": ((-4, 0, -2), (4, 12, 2), (16, 16), False),
    "right_arm": ((-3, -2, -2), (1, 10, 2), (40, 16), False),
    "left_arm": ((-1, -2, -2), (3, 10, 2), (40, 16), True),
    "right_leg": ((-2, 0, -2), (2, 12, 2), (0, 16), False),
    "left_leg": ((-2, 0, -2), (2, 12, 2), (0, 16), True),
}
BONE = {"HEAD": "head", "BODY": "body", "RIGHT_ARM": "right_arm", "LEFT_ARM": "left_arm",
        "RIGHT_LEG": "right_leg", "LEFT_LEG": "left_leg"}
SKIN = {"head": (206, 164, 128), "body": (96, 112, 136), "right_arm": (206, 164, 128), "left_arm": (206, 164, 128),
        "right_leg": (64, 72, 110), "left_leg": (64, 72, 110)}


def pose(kind):
    p = {"head": [(0, 0, 0), (0, 0, 0)], "body": [(0, 0, 0), (0, 0, 0)],
         "right_arm": [(-5, 2, 0), (0, 0, 0.05)], "left_arm": [(5, 2, 0), (0, 0, -0.05)],
         "right_leg": [(-1.9, 12, 0), (0, 0, 0)], "left_leg": [(1.9, 12, 0), (0, 0, 0)]}
    st = dict(crouch=False, capeFlap=0.0, capeLean=0.0, capeLean2=0.0)
    if kind == "stride":
        p["right_leg"][1] = (-0.8, 0, 0)
        p["left_leg"][1] = (0.8, 0, 0)
        p["right_arm"][1] = (0.7, 0, 0.05)
        p["left_arm"][1] = (-1.35, 0, -0.05)      # one arm raised high: sleeves must keep hanging
        st.update(capeFlap=14.0, capeLean=50.0)
    if kind == "crouch":
        p["body"] = [(0, 3.2, 0), (0.5, 0, 0)]
        p["head"] = [(0, 4.2, 0), (0, 0, 0)]
        p["right_arm"] = [(-5, 5.2, 0), (0.4, 0, 0.05)]
        p["left_arm"] = [(5, 5.2, 0), (0.4, 0, -0.05)]
        p["right_leg"] = [(-1.9, 12, 4), (0, 0, 0)]
        p["left_leg"] = [(1.9, 12, 4), (0, 0, 0)]
        st.update(crouch=True, capeFlap=4.0)
    return p, st


def part_matrix(pv, rot):
    x, y, z = rot
    R = hk.Rz(math.degrees(z)) @ hk.Ry(math.degrees(y)) @ hk.Rx(math.degrees(x))
    return hr.M_T(*(np.asarray(pv, float) / 16)) @ hr.M_R(R)


def box_faces(lo, hi, tex_size, uvo, mirror):
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    u, v = uvo
    w, h, d = tex_size
    rects = {
        "front": (u + d, v + d, u + d + w, v + d + h),
        "back": (u + 2 * d + w, v + d, u + 2 * d + 2 * w, v + d + h),
        "right": (u, v + d, u + d, v + d + h),
        "left": (u + d + w, v + d, u + 2 * d + w, v + d + h),
        "top": (u + d, v, u + d + w, v + d),
        "bottom": (u + d + w, v, u + d + 2 * w, v + d),
    }
    if mirror:
        rects["right"], rects["left"] = rects["left"], rects["right"]
    corners = {
        "front": ([x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0], (0, 0, -1)),
        "back": ([x1, y0, z1], [x0, y0, z1], [x0, y1, z1], [x1, y1, z1], (0, 0, 1)),
        "right": ([x0, y0, z1], [x0, y0, z0], [x0, y1, z0], [x0, y1, z1], (-1, 0, 0)),
        "left": ([x1, y0, z0], [x1, y0, z1], [x1, y1, z1], [x1, y1, z0], (1, 0, 0)),
        "top": ([x0, y0, z1], [x1, y0, z1], [x1, y0, z0], [x0, y0, z0], (0, -1, 0)),
        "bottom": ([x0, y1, z0], [x1, y1, z0], [x1, y1, z1], [x0, y1, z1], (0, 1, 0)),
    }
    out = []
    for f, (a, b, c, e, n) in corners.items():
        r = rects[f]
        ru0, rv0, ru1, rv1 = r
        if mirror:
            uv = np.array([[ru1, rv0], [ru0, rv0], [ru0, rv1], [ru1, rv1]], float)
        else:
            uv = np.array([[ru0, rv0], [ru1, rv0], [ru1, rv1], [ru0, rv1]], float)
        out.append((np.array([a, b, c, e], float), uv, (int(ru0), int(rv0), int(ru1), int(rv1)), np.array(n, float)))
    return out


def xf(quads, M):
    out = []
    Ml = M[:3, :3]
    Nm = np.linalg.inv(Ml).T
    for q in quads:
        q2 = dict(q)
        q2["P"] = q["P"] @ Ml.T + M[:3, 3]
        q2["n"] = hk.vnorm(Nm @ q["n"])
        out.append(q2)
    return out


def figure(p, slots, asset):
    """(flat quads, [(texture, quads)]) for the posed player and its painted armour shell."""
    E = hr.entity_matrix(0)
    flat = []
    for name, (lo, hi, uvo, mir) in BOXES.items():
        M = E @ part_matrix(*p[name]) @ hr.M_S(1 / 16)
        for P, uv, rect, n in box_faces(np.array(lo, float), np.array(hi, float), (1, 1, 1), (0, 0), False):
            flat.append({"P": P, "n": n, "col": SKIN[name]})
        if name == "head":   # hair and eyes, so the facing reads
            for P, uv, rect, n in box_faces(np.array((-4.05, -8.05, -4.05)), np.array((4.05, -6.0, 4.05)), (1, 1, 1),
                                            (0, 0), False):
                flat.append({"P": P, "n": n, "col": (70, 50, 36), "_M": M})
            for ex in (-3, 1):
                flat.append({"P": np.array([[ex, -4, -4.02], [ex + 2, -4, -4.02], [ex + 2, -3, -4.02],
                                            [ex, -3, -4.02]], float), "n": np.array([0, 0, -1.0]),
                             "col": (40, 40, 60), "_M": M})
    flat_out = []
    k = 0
    for name, (lo, hi, uvo, mir) in BOXES.items():
        M = E @ part_matrix(*p[name]) @ hr.M_S(1 / 16)
        n_faces = 6 + (8 if name == "head" else 0)
        for q in flat[k:k + n_faces]:
            flat_out.extend(xf([q], q.get("_M", M)))
        k += n_faces
    layers = []
    shells = []   # (texture file, part, inflate)
    main = os.path.join(EQUIP, "humanoid", asset + ".png")
    leg_t = os.path.join(EQUIP, "humanoid_leggings", asset + ".png")
    for slot in slots:
        if slot == "head":
            shells += [(main, "head", 1.0, None), (main, "head", 1.5, (32, 0))]
        elif slot == "chest":
            shells += [(main, "body", 1.0, None), (main, "right_arm", 1.0, None), (main, "left_arm", 1.0, None)]
        elif slot == "legs":
            shells += [(leg_t, "body", 0.5, None), (leg_t, "right_leg", 0.4, None), (leg_t, "left_leg", 0.4, None)]
        elif slot == "feet":
            shells += [(main, "right_leg", 0.9, None), (main, "left_leg", 0.9, None)]
    cache = {}
    for path, name, g, uvo2 in shells:
        if not os.path.exists(path):
            continue
        if path not in cache:
            cache[path] = np.asarray(Image.open(path).convert("RGBA"))
        tex = cache[path]
        lo, hi, uvo, mir = BOXES[name]
        lo = np.array(lo, float) - g
        hi = np.array(hi, float) + g
        size = tuple(int(b - a) for a, b in zip(BOXES[name][0], BOXES[name][1]))
        M = E @ part_matrix(*p[name]) @ hr.M_S(1 / 16)
        qs = [{"P": P, "uv": uv, "rect": rect, "n": n}
              for P, uv, rect, n in box_faces(lo, hi, size, uvo2 or uvo, mir)]
        layers.append((tex, xf(qs, M)))
    return flat_out, layers


# ----------------------------------------------------------------------------- part models
def model_quads(name):
    with open(os.path.join(ak.MODEL_DIR, name + ".json")) as f:
        js = json.load(f)
    tex = np.asarray(Image.open(os.path.join(ak.TEX_DIR, name + ".png")).convert("RGBA"))
    T = tex.shape[0]
    S = T / 16.0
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
            uv = np.array([[u0, v0], [u1, v0], [u1, v1], [u0, v1]]) * S
            rect = (int(round(min(u0, u1) * S)), int(round(min(v0, v1) * S)),
                    int(round(max(u0, u1) * S)), int(round(max(v0, v1) * S)))
            quads.append({"P": ((P - o) @ R.T + o) / 16.0, "uv": uv, "rect": rect, "n": R @ n})
    return tex, quads


def sway(row, p, st, consts):
    """Same as ArmorGeometryLayer.sway (radians)."""
    r = p["right_leg"][1][0]
    l = p["left_leg"][1][0]
    cf = consts["CROUCH_FRONT_PITCH"] if st["crouch"] else 0.0
    cb = consts["CROUCH_BACK_PITCH"] if st["crouch"] else 0.0
    g = row["gain"]
    k = row["sway"]
    if k == "NONE":
        a = 0.0
    elif k == "FRONT":
        a = g * min(0.0, r, l) - cf
    elif k == "FRONT_LEFT":
        a = g * min(0.0, l) - cf
    elif k == "FRONT_RIGHT":
        a = g * min(0.0, r) - cf
    elif k == "BACK":
        a = g * max(0.0, r, l) + cb
    elif k == "SIDE_LEFT":
        a = g * l - cf * 0.5
    elif k == "SIDE_RIGHT":
        a = g * r - cf * 0.5
    elif k == "CAPE":
        cape = row["cape"] * math.radians(st["capeLean"] * 0.5 + st["capeFlap"])
        a = max(cape, g * max(0.0, r, l), 0.0) + (consts["CROUCH_CAPE_PITCH"] if st["crouch"] else 0.0)
    elif k == "SLEEVE":
        a = -g * p[BONE[row["bone"]]][1][0]
    else:
        raise ValueError(k)
    m = consts["MAX_SWAY"]
    return max(-m, min(m, a))


def part_chain(row, p, st, consts):
    E = hr.entity_matrix(0)
    a = sway(row, p, st, consts)
    M = E @ part_matrix(*p[BONE[row["bone"]]]) @ hr.M_T(*(row["anchor"] / 16)) @ hr.M_R(hk.Rx(math.degrees(a)))
    if row["sway"] == "CAPE" and row["cape"]:
        M = M @ hr.M_R(hk.Rz(-row["cape"] * st["capeLean2"] * 0.5))
    return M @ hr.M_R(hk.Ry(180)) @ hr.M_S(1, -1, -1) @ hr.M_T(-0.5, -0.5, -0.5)


def panel(set_name, rows, consts, yaw, kind, title, W=250, H=380, pp=150.0, pitch=10, cache=None, with_parts=True):
    asset, items = SETS[set_name]
    slots = [s for _, s in items]
    p, st = pose(kind)
    cv = hr.Canvas(W, H, (150, 158, 172))
    R = hk.Rx(pitch) @ hk.Ry(yaw)
    cam = hr.Camera(W, H, R, scale=pp)
    cam.t = -(R @ np.array([0, 1.08, 0]))
    flat, layers = figure(p, slots, asset)
    cv.draw(flat, np.eye(4), cam, None, is_item=False)
    for tex, qs in layers:
        cv.draw(qs, np.eye(4), cam, tex, is_item=False)
    if with_parts:
        worn = [i for i, _ in items]
        for row in rows:
            if row["item"] not in worn:
                continue
            if not os.path.exists(os.path.join(ak.MODEL_DIR, row["model"] + ".json")):
                continue
            if row["model"] not in cache:
                cache[row["model"]] = model_quads(row["model"])
            tex, qs = cache[row["model"]]
            cv.draw(qs, part_chain(row, p, st, consts), cam, tex)
    img = cv.image()
    hr.label(img, title, 12)
    return img


VIEWS = [(0, "stand", "front"), (35, "stand", "3/4"), (180, "stand", "back"), (-62, "stand", "left side"),
         (40, "stride", "stride (front 3/4)"),
         (90, "stride", "stride (right side)"), (-90, "crouch", "sneak (left side)")]


def preview(sets, out=PREVIEW):
    rows, consts = read_table()
    cache = {}
    strips = []
    for s in sets:
        tiles = [panel(s, rows, consts, 0, "stand", s + "  (shell only)", with_parts=False, cache=cache)]
        for yaw, kind, t in VIEWS:
            tiles.append(panel(s, rows, consts, yaw, kind, t, cache=cache))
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


def java_rows(sets):
    """The ArmorParts.java rows the designs expect (paste into the table, then tune there)."""
    lines = []
    for s in sets:
        lines.append("        // ---- " + s)
        for m in ad.BUILDERS[s]():
            a = ["%gf" % (0.0 if abs(v) < 1e-9 else round(float(v), 4)) for v in m.anchor]
            lines.append('        row(%-22s %-32s Bone.%-10s %-7s %-7s %-7s Sway.%-12s %-6s %-6s %s);' % (
                '"%s",' % m.item, '"%s",' % m.id, m.bone + ",", a[0] + ",", a[1] + ",", a[2] + ",", m.sway + ",",
                "%gf," % m.gain, "%gf," % m.cape, "%gf" % m.slim))
    return "\n".join(lines)


def main(argv):
    if "--rows" in argv:
        print(java_rows([a for a in argv if not a.startswith("--")] or list(ad.BUILDERS)))
        return True
    preview_only = "--preview-only" in argv
    sets = [a for a in argv if not a.startswith("--")] or list(ad.BUILDERS)
    rows, _ = read_table()
    by_model = {r["model"]: r for r in rows}
    ok = True
    if not preview_only:
        jobs = []
        for s in sets:
            n = len(ad.BUILDERS[s]())
            jobs += [(s, i) for i in range(n)]
        with ProcessPoolExecutor() as ex:
            for mid, bone, anchor, n, T, errs, item, sway, gain, cape in ex.map(build_one, jobs):
                r = by_model.get(mid)
                if r is None:
                    errs = errs + ["no row in ArmorParts.java"]
                elif r["bone"] != bone or np.abs(r["anchor"] - np.asarray(anchor)).max() > 1e-3:
                    errs = errs + ["row says %s %s, design built for %s %s" % (r["bone"], r["anchor"], bone, anchor)]
                elif (r["item"], r["sway"]) != (item, sway) or abs(r["gain"] - gain) > 1e-3 or abs(r["cape"] - cape) > 1e-3:
                    print("     note: row tuned away from the design default (%s %s %g %g)" % (item, sway, gain, cape))
                print("%-34s %4d elements  %3dpx  %s" % (mid, n, T, "OK" if not errs else "ERRORS"))
                for e in errs[:6]:
                    print("    ", e)
                ok &= not errs
    print("preview:", preview([s for s in SETS if s in sets or preview_only and s in sets]))
    return ok


if __name__ == "__main__":
    sys.exit(0 if main(sys.argv[1:]) else 1)
