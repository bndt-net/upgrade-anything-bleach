"""List every texture that an item model or equipment asset names but that has no PNG.

    python ModSource/tools/textures/check_missing.py [--all]

Scans assets/bleachmod/models/item/*.json and models/block/*.json (every
"bleachmod:..." texture ref), the models every blockstate and items/*.json definition names
(reported if the model JSON itself is missing), assets/bleachmod/equipment/*.json (each layer
texture lives at textures/entity/equipment/<layer>/<name>.png) and every mob effect that has
an "effect.bleachmod.<id>" lang key (textures/mob_effect/<id>.png). By default ids owned by the goods lane
(Design/Expansion.md section 8) are listed separately; --all lists them with the rest.
Exit code 1 when anything outside the goods ids is missing.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))           # ModSource
ASSETS = os.path.join(ROOT, "src", "main", "resources", "assets", "bleachmod")
TEX = os.path.join(ASSETS, "textures")

# Items drawn by the goods lane (Design/Expansion.md, section 8 tables).
GOODS = {
    "rice_crop", "rice", "cooked_rice", "onigiri", "taiyaki", "dango", "ohagi", "amanatto",
    "water_jug", "sake_gourd", "candy_jar",
    "hollow_bait", "fang_whetstone", "reishi_lamp", "denreishinki", "gigai_charm", "soul_glove", "menos_cloak",
    "tatami", "paper_lantern", "division_banner", "zanpakuto_stand", "kon_plush",
}


def is_goods(path):
    name = os.path.splitext(os.path.basename(path))[0]
    for g in GOODS:
        if name == g or name.startswith(g + "_"):
            return True
    return False


def refs_in(obj):
    if isinstance(obj, dict):
        for v in obj.values():
            yield from refs_in(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from refs_in(v)
    elif isinstance(obj, str) and obj.startswith("bleachmod:"):
        yield obj


def model_refs(obj):
    """Every "model" value (a model id) in a blockstate or items definition."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "model" and isinstance(v, str):
                yield v
            else:
                yield from model_refs(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from model_refs(v)


def missing():
    out = []   # (source json, texture path relative to textures/)
    for kind in ("item", "block"):
        mdir = os.path.join(ASSETS, "models", kind)
        if not os.path.isdir(mdir):
            continue
        for f in sorted(os.listdir(mdir)):
            if not f.endswith(".json"):
                continue
            with open(os.path.join(mdir, f), encoding="utf-8") as fh:
                data = json.load(fh)
            for ref in refs_in(data.get("textures", {})):
                rel = ref.split(":", 1)[1] + ".png"
                if not os.path.isfile(os.path.join(TEX, rel)):
                    out.append(("models/%s/%s" % (kind, f), rel))
    for sub in ("blockstates", "items"):
        sdir = os.path.join(ASSETS, sub)
        if not os.path.isdir(sdir):
            continue
        for f in sorted(os.listdir(sdir)):
            if not f.endswith(".json"):
                continue
            with open(os.path.join(sdir, f), encoding="utf-8") as fh:
                data = json.load(fh)
            for m in set(model_refs(data)):
                if not m.startswith("bleachmod:"):
                    continue
                rel = m.split(":", 1)[1] + ".json"
                if not os.path.isfile(os.path.join(ASSETS, "models", rel)):
                    out.append(("%s/%s" % (sub, f), "(model) models/" + rel))
    lang = os.path.join(ASSETS, "lang", "en_us.json")
    if os.path.isfile(lang):
        with open(lang, encoding="utf-8") as fh:
            keys = json.load(fh)
        for k in sorted(keys):
            parts = k.split(".")
            if len(parts) == 3 and parts[0] == "effect" and parts[1] == "bleachmod":
                rel = "mob_effect/%s.png" % parts[2]
                if not os.path.isfile(os.path.join(TEX, rel)):
                    out.append(("lang " + k, rel))
    edir = os.path.join(ASSETS, "equipment")
    for f in sorted(os.listdir(edir)):
        if not f.endswith(".json"):
            continue
        with open(os.path.join(edir, f), encoding="utf-8") as fh:
            data = json.load(fh)
        for layer, entries in data.get("layers", {}).items():
            for e in entries:
                ns, name = e["texture"].split(":", 1)
                if ns != "bleachmod":
                    continue
                rel = "entity/equipment/%s/%s.png" % (layer, name)
                if not os.path.isfile(os.path.join(TEX, rel)):
                    out.append(("equipment/" + f, rel))
    return out


def main():
    show_all = "--all" in sys.argv
    miss = missing()
    mine = [m for m in miss if show_all or not is_goods(m[1])]
    goods = [m for m in miss if not show_all and is_goods(m[1])]
    seen = {}
    for src, rel in mine:
        seen.setdefault(rel, []).append(src)
    for rel, srcs in seen.items():
        more = " +%d more" % (len(srcs) - 1) if len(srcs) > 1 else ""
        print("MISSING %s  (from %s%s)" % (rel if rel.startswith("(model)") else "textures/" + rel, srcs[0], more))
    if goods:
        print("goods lane (not counted): " + ", ".join(sorted(os.path.splitext(os.path.basename(r))[0] for _, r in goods)))
    print("%d missing%s" % (len(seen), "" if show_all else " outside the goods ids"))
    sys.exit(1 if mine else 0)


if __name__ == "__main__":
    main()
