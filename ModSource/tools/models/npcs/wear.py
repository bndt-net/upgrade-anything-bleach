"""Dress an NPC model in armour that the mod already has as GeckoLib armour models.

    wear.dress("urahara", ["urahara_hat", "urahara_haori", "urahara_geta"], scale=0.975,
               onto={"urahara_hat": "hat", "urahara_haori_back": "haori_back"})

Run after the NPC's own files are written (npcs/generate_npcs.py does it for an NPC whose script sets
m.params["wear"]). The armour's cubes are copied into the NPC's model, each on the bone of the body part it is
worn on, with the bones of its hanging cloth below them, and the armour's textures are added under the NPC's
own. So the NPC shows exactly what a player wearing the items shows, and a change to the armour reaches the
NPC the next time its model is generated.

onto: armour bone -> NPC bone to hang it from instead of the body part, so the NPC's own animations move it
(the hat on the bone he tips, the skirts on the bones that sway).
scale: the NPC's size against a player (NpcModel(scale=...)).
"""
import json
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import geo  # noqa: E402

ARMOR_MODELS = os.path.join(geo.MODEL_DIR, "..", "armor")
ARMOR_TEXTURES = os.path.join(geo.TEX_DIR, "..", "armor")
BODY_PART = {"armorHead": "head", "armorBody": "body", "armorRightArm": "right_arm", "armorLeftArm": "left_arm",
             "armorRightLeg": "right_leg", "armorLeftLeg": "left_leg", "armorRightBoot": "right_leg",
             "armorLeftBoot": "left_leg"}


def r4(v):
    return round(float(v), 4)


def dress(mid, items, scale=1.0, onto=None):
    onto = onto or {}
    model_path = os.path.join(geo.MODEL_DIR, mid + ".geo.json")
    tex_path = os.path.join(geo.TEX_DIR, mid + ".png")
    with open(model_path, encoding="utf-8") as f:
        js = json.load(f)
    G = js["minecraft:geometry"][0]
    d = G["description"]
    W, H = d["texture_width"], d["texture_height"]
    tex = Image.open(tex_path).convert("RGBA")
    K = tex.width // W                               # the NPC is painted K times finer than its layout
    bones = {b["name"]: b for b in G["bones"]}
    x, y, row = 0, H, 0
    sheets = []
    for item in items:
        with open(os.path.join(ARMOR_MODELS, item + ".geo.json"), encoding="utf-8") as f:
            A = json.load(f)["minecraft:geometry"][0]
        at = Image.open(os.path.join(ARMOR_TEXTURES, item + ".png")).convert("RGBA")
        aw, ah = A["description"]["texture_width"], A["description"]["texture_height"]
        ka = at.width // aw                          # armour/hd_armor.py paints the armour ka times finer
        if ka < 1 or at.size != (aw * ka, ah * ka):
            raise SystemExit("%s: texture is %s, the model says %s x %s" % (item, at.size, aw, ah))
        used = min(-(-at.getbbox()[3] // ka) + 1, ah)        # the rows of the layout that hold something
        at = at.crop((0, 0, aw * ka, used * ka))
        if aw > W:
            raise SystemExit("%s: its texture is wider than the NPC's" % item)
        if x + aw > W:
            x, y, row = 0, y + row, 0
        sheets.append((at, x, y, ka))
        dx, dy = x, y
        x, row = x + aw, max(row, used)

        def cube(c):
            out = {"origin": [r4(v * scale) for v in c["origin"]], "size": [r4(v * scale) for v in c["size"]]}
            if c.get("inflate"):
                out["inflate"] = r4(c["inflate"] * scale)
            if "rotation" in c:
                out["rotation"] = c["rotation"]
                out["pivot"] = [r4(v * scale) for v in c["pivot"]]
            out["uv"] = {f: {"uv": [v["uv"][0] + dx, v["uv"][1] + dy], "uv_size": v["uv_size"]}
                         for f, v in c["uv"].items()}
            return out

        for b in A["bones"]:
            name = b["name"]
            if name.startswith("biped"):
                continue
            if name in BODY_PART:                    # the painted layer of a body part, if the armour has one
                bones[BODY_PART[name]].setdefault("cubes", []).extend(cube(c) for c in b.get("cubes", []))
                continue
            parent = onto.get(name) or BODY_PART.get(b["parent"], b["parent"])
            if parent not in bones:
                raise SystemExit("%s: %s hangs from %s, which %s does not have" % (item, name, parent, mid))
            if name in bones:
                raise SystemExit("%s: %s already has a bone called %s" % (item, mid, name))
            nb = {"name": name, "parent": parent, "pivot": [r4(v * scale) for v in b["pivot"]],
                  "cubes": [cube(c) for c in b.get("cubes", [])]}
            G["bones"].append(nb)
            bones[name] = nb
    newH = y + row
    out = Image.new("RGBA", (W * K, newH * K), (0, 0, 0, 0))
    out.paste(tex, (0, 0))
    for at, ax, ay, ka in sheets:
        if ka != K:
            at = at.resize((at.width * K // ka, at.height * K // ka), Image.NEAREST)
        out.paste(at, (ax * K, ay * K))
    d["texture_height"] = newH
    with open(model_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(geo.dump_json(js))
    out.save(tex_path, optimize=False)
    return newH
