"""Writes the JSON files of the World lane's Hueco Mundo resources, the Hollow tide's worldgen companions and the Soul
Society building set (Design/Expansion.md 19, 21.1 and 21.2): blockstates, block and item models, item model
definitions, block loot tables, recipes, worldgen features, biome additions, tags, NeoForge data maps (stripping,
flammability) and the lane's lang entries (merged into tools/lang/world.json).

    python ModSource/tools/world_data.py

Re-runnable: every file is rewritten, shared files (vanilla tags, data maps, biomes, lang) are merged, never replaced.

The black pine wood set, the fusuma door, the shoji screen and the kawara slabs/stairs copy the shapes of vanilla 26.3
files (spruce, glass pane, bricks) from References/ModdingDocs/minecraft-sources-26.3 and rename their ids, so the
blockstate and model formats always match the game. Textures are not drawn here (Artist lane, tools/textures/).
"""
import json
import os
import re
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
MODSRC = os.path.dirname(TOOLS)
RES = os.path.join(MODSRC, "src", "main", "resources")
ASSETS = os.path.join(RES, "assets", "bleachmod")
DATA_ROOT = os.path.join(RES, "data")
DATA = os.path.join(DATA_ROOT, "bleachmod")
VANILLA = os.path.join(os.path.dirname(MODSRC), "References", "ModdingDocs", "minecraft-sources-26.3")
LANG = os.path.join(TOOLS, "lang", "world.json")
NS = "bleachmod"


# ------------------------------------------------------------------ io

def newline_of(path):
    """The line ending a file already uses (so a rewrite never turns the whole file over); LF for a new file."""
    if os.path.exists(path):
        with open(path, "rb") as f:
            if b"\r\n" in f.read():
                return "\r\n"
    return "\n"


def write(path, obj, ensure_ascii=True):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    nl = newline_of(path)
    with open(path, "w", encoding="utf-8", newline=nl) as f:
        json.dump(obj, f, indent=2, ensure_ascii=ensure_ascii)
        f.write("\n")


def read(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def vanilla(*parts):
    path = os.path.join(VANILLA, *parts)
    if not os.path.exists(path):
        sys.exit(f"missing vanilla reference file: {path}")
    return read(path)


def rename(node, fn):
    """Applies fn to every string in a JSON tree (keys of 'variants' stay as they are)."""
    if isinstance(node, dict):
        return {k: rename(v, fn) for k, v in node.items()}
    if isinstance(node, list):
        return [rename(v, fn) for v in node]
    if isinstance(node, str):
        return fn(node)
    return node


def blockstate(name, obj):
    write(os.path.join(ASSETS, "blockstates", name + ".json"), obj)


def block_model(name, obj):
    write(os.path.join(ASSETS, "models", "block", name + ".json"), obj)


def item_model(name, obj):
    write(os.path.join(ASSETS, "models", "item", name + ".json"), obj)


def item_def(name, model):
    write(os.path.join(ASSETS, "items", name + ".json"), {"model": {"type": "minecraft:model", "model": model}})


def sprite_item(name, texture=None):
    item_model(name, {"parent": "minecraft:item/generated", "textures": {"layer0": texture or f"{NS}:item/{name}"}})
    item_def(name, f"{NS}:item/{name}")


def cube_all(name, texture=None):
    block_model(name, {"parent": "minecraft:block/cube_all", "textures": {"all": texture or f"{NS}:block/{name}"}})
    blockstate(name, {"variants": {"": {"model": f"{NS}:block/{name}"}}})
    item_def(name, f"{NS}:block/{name}")


def single_model_block(name, model):
    """A block with one hand-written model: blockstate, model and item definition."""
    block_model(name, model)
    blockstate(name, {"variants": {"": {"model": f"{NS}:block/{name}"}}})
    item_def(name, f"{NS}:block/{name}")


def box(frm, to, tex, faces="nsewud", cull=None):
    """A cuboid with auto UVs projected from the block coordinates (like Blockbench)."""
    x0, y0, z0 = frm
    x1, y1, z1 = to
    auto = {
        "north": [16 - x1, 16 - y1, 16 - x0, 16 - y0], "south": [x0, 16 - y1, x1, 16 - y0],
        "east": [16 - z1, 16 - y1, 16 - z0, 16 - y0], "west": [z0, 16 - y1, z1, 16 - y0],
        "up": [x0, z0, x1, z1], "down": [x0, 16 - z1, x1, 16 - z0],
    }
    names = {"n": "north", "s": "south", "e": "east", "w": "west", "u": "up", "d": "down"}
    out = {}
    for ch in faces:
        f = names[ch]
        face = {"uv": auto[f], "texture": tex[f] if isinstance(tex, dict) else tex}
        if cull and f in cull:
            face["cullface"] = f
        out[f] = face
    return {"from": list(frm), "to": list(to), "faces": out}


# ------------------------------------------------------------------ shared files (merged)

def add_to_tag(path_parts, values):
    """Adds values to a tag file (kept in order, no duplicates); creates it if missing."""
    path = os.path.join(DATA_ROOT, *path_parts)
    obj = read(path) if os.path.exists(path) else {"values": []}
    for v in values:
        if v not in obj["values"]:
            obj["values"].append(v)
    write(path, obj)


def tag(kind, name, values, namespace="minecraft"):
    add_to_tag((namespace, "tags", kind, *name.split("/")[:-1], name.split("/")[-1] + ".json"), values)


def merge_data_map(registry, name, values):
    """Merges entries into data/neoforge/data_maps/<registry>/<name>.json (other lanes may own entries too)."""
    path = os.path.join(DATA_ROOT, "neoforge", "data_maps", registry, name + ".json")
    obj = read(path) if os.path.exists(path) else {"values": {}}
    obj.setdefault("values", {}).update(values)
    write(path, obj)


LANG_ENTRIES = {}


def lang(key, text):
    LANG_ENTRIES[key] = text


def write_lang():
    existing = read(LANG) if os.path.exists(LANG) else {}
    existing.update(LANG_ENTRIES)
    write(LANG, existing, ensure_ascii=False)


# ------------------------------------------------------------------ loot and recipes

def loot(name, obj):
    obj["random_sequence"] = f"{NS}:blocks/{name}"
    write(os.path.join(DATA, "loot_table", "blocks", name + ".json"), obj)


def drops_self(name):
    loot(name, {"type": "minecraft:block", "pools": [{"condition": {"type": "minecraft:survives_explosion"},
                                                      "entries": [{"type": "minecraft:item", "name": f"{NS}:{name}"}], "rolls": 1}]})


def silk_or(name, entry):
    """Silk touch: the block itself; otherwise {@code entry}."""
    loot(name, {"type": "minecraft:block", "pools": [{"entries": [{"type": "minecraft:alternatives", "children": [
        {"type": "minecraft:item", "condition": "minecraft:tool/can_silk_touch", "name": f"{NS}:{name}"}, entry]}], "rolls": 1}]})


def recipe(name, obj):
    write(os.path.join(DATA, "recipe", name + ".json"), obj)


def shaped(name, pattern, key, count=1, category="building", result=None):
    res = {"id": f"{NS}:{result or name}"}
    if count > 1:
        res["count"] = count
    recipe(name, {"type": "minecraft:crafting_shaped", "category": category, "key": key, "pattern": pattern, "result": res})


def shapeless(name, ingredients, count=1, category="building", result=None):
    res = {"id": f"{NS}:{result or name}"}
    if count > 1:
        res["count"] = count
    recipe(name, {"type": "minecraft:crafting_shapeless", "category": category, "ingredients": ingredients, "result": res})


def stonecutting(name, ingredient, result, count=1):
    res = {"id": f"{NS}:{result}"}
    if count > 1:
        res["count"] = count
    recipe(name, {"type": "minecraft:stonecutting", "ingredient": ingredient, "result": res})


# ------------------------------------------------------------------ vanilla copies

def copy_vanilla_block(vname, fn, models_seen):
    """Copies the blockstate of vanilla block vname, every model it uses (renamed by fn) and returns the new name."""
    state = rename(vanilla("assets", "minecraft", "blockstates", vname + ".json"), fn)
    new = fn("minecraft:" + vname).split(":")[1]
    blockstate(new, state)
    copy_models_of(state, fn, models_seen)
    return new


def copy_models_of(node, fn, models_seen):
    """Copies every bleachmod:block/... model referenced under node, from its vanilla original."""
    for model in referenced_models(node):
        if not model.startswith(f"{NS}:") or model in models_seen:
            continue
        models_seen.add(model)
        folder, mname = model.split(":")[1].split("/", 1)
        original = REVERSE.get(model)
        if original is None:
            sys.exit(f"no vanilla original known for {model}")
        obj = rename(vanilla("assets", "minecraft", "models", folder, original.split("/", 1)[1] + ".json"), fn)
        write(os.path.join(ASSETS, "models", folder, mname + ".json"), obj)


def referenced_models(node):
    if isinstance(node, dict):
        for k, v in node.items():
            if k == "model" and isinstance(v, str):
                yield v
            else:
                yield from referenced_models(v)
    elif isinstance(node, list):
        for v in node:
            yield from referenced_models(v)


REVERSE = {}


def renamer(pairs):
    """fn(s) for exact-prefix renames: pairs of (vanilla id prefix, new id prefix), longest first. Records originals."""
    pairs = sorted(pairs, key=lambda p: -len(p[0]))

    def fn(s):
        prefix = "#" if s.startswith("#") else ""
        body = s[1:] if prefix else s
        for old, new in pairs:
            if body.startswith(old):
                out = new + body[len(old):]
                REVERSE[out] = "minecraft:" + body.split(":", 1)[1]
                return prefix + out
        return s

    return fn


# ------------------------------------------------------------------ black pine (copied from spruce)

PINE_BLOCKS = ["pine_log", "stripped_pine_log", "pine_wood", "stripped_pine_wood", "pine_planks", "pine_stairs", "pine_slab",
               "pine_fence", "pine_fence_gate", "pine_door", "pine_trapdoor", "pine_sapling", "pine_leaves"]
PINE_FN = renamer([
    ("minecraft:block/stripped_spruce", f"{NS}:block/stripped_pine"),
    ("minecraft:block/spruce", f"{NS}:block/pine"),
    ("minecraft:item/spruce", f"{NS}:item/pine"),
    ("minecraft:stripped_spruce", f"{NS}:stripped_pine"),
    ("minecraft:spruce_logs", f"{NS}:pine_logs"),
    ("minecraft:spruce", f"{NS}:pine"),
    ("minecraft:blocks/stripped_spruce", f"{NS}:blocks/stripped_pine"),
    ("minecraft:blocks/spruce", f"{NS}:blocks/pine"),
])


def black_pine():
    seen = set()
    for name in PINE_BLOCKS:
        vname = name.replace("pine", "spruce")
        copy_vanilla_block(vname, PINE_FN, seen)
        idef = rename(vanilla("assets", "minecraft", "items", vname + ".json"), PINE_FN)
        idef["model"].pop("tints", None)  # our leaves texture is drawn already green; no colour handler
        write(os.path.join(ASSETS, "items", name + ".json"), idef)
        model = idef["model"]["model"]
        if model.startswith(f"{NS}:item/"):
            iname = model.split("/", 1)[1]
            write(os.path.join(ASSETS, "models", "item", iname + ".json"),
                  rename(vanilla("assets", "minecraft", "models", "item", vname + ".json"), PINE_FN))
        else:
            copy_models_of(idef, PINE_FN, seen)
        loot(name, {k: v for k, v in rename(vanilla("data", "minecraft", "loot_table", "blocks", vname + ".json"), PINE_FN).items()
                    if k != "random_sequence"})
    # Leaves without the biome tint: the plain cube_all of an already-coloured texture.
    block_model("pine_leaves", {"parent": "minecraft:block/cube_all", "textures": {"all": f"{NS}:block/pine_leaves"}})
    for vname in ("spruce_planks", "spruce_wood", "stripped_spruce_wood", "spruce_stairs", "spruce_slab", "spruce_fence",
                  "spruce_fence_gate", "spruce_door", "spruce_trapdoor"):
        recipe(vname.replace("spruce", "pine"), rename(vanilla("data", "minecraft", "recipe", vname + ".json"), PINE_FN))

    logs = [f"{NS}:{n}" for n in ("pine_log", "stripped_pine_log", "pine_wood", "stripped_pine_wood")]
    for kind in ("block", "item"):
        tag(kind, "pine_logs", logs, namespace=NS)
        tag(kind, "logs_that_burn", [f"#{NS}:pine_logs"])
        tag(kind, "planks", [f"{NS}:pine_planks"])
        tag(kind, "wooden_stairs", [f"{NS}:pine_stairs"])
        tag(kind, "wooden_slabs", [f"{NS}:pine_slab"])
        tag(kind, "wooden_fences", [f"{NS}:pine_fence"])
        tag(kind, "fence_gates", [f"{NS}:pine_fence_gate"])
        tag(kind, "wooden_doors", [f"{NS}:pine_door", f"{NS}:fusuma_door"])
        tag(kind, "wooden_trapdoors", [f"{NS}:pine_trapdoor"])
        tag(kind, "saplings", [f"{NS}:pine_sapling"])
        tag(kind, "leaves", [f"{NS}:pine_leaves"])
    tag("block", "mineable/axe", [f"{NS}:{n}" for n in PINE_BLOCKS if n not in ("pine_sapling", "pine_leaves")])
    tag("block", "mineable/hoe", [f"{NS}:pine_leaves"])

    # Stripping (axe) and flammability: NeoForge data maps.
    def strip(src, dst):
        return {"transformer": "minecraft:axe", "transform_data": {
            "block_state_provider": {"type": "minecraft:rule_based", "rules": [{
                "if_true": {"type": "minecraft:matching_blocks", "blocks": f"{NS}:{src}"},
                "then": {"type": "minecraft:copy_properties", "source": {"id": f"{NS}:{dst}", "properties": {"axis": "y"}}}}]},
            "item_damage_per_use": 1, "sound": "minecraft:item.axe.strip"}}
    merge_data_map("block", "transformables", {f"{NS}:pine_log": strip("pine_log", "stripped_pine_log"),
                                               f"{NS}:pine_wood": strip("pine_wood", "stripped_pine_wood")})
    flame = {}
    for n in ("pine_log", "stripped_pine_log", "pine_wood", "stripped_pine_wood"):
        flame[f"{NS}:{n}"] = {"burn_odds": 5, "ignite_odds": 5}
    for n in ("pine_planks", "pine_stairs", "pine_slab", "pine_fence", "pine_fence_gate", "engawa_planks", "tea_table"):
        flame[f"{NS}:{n}"] = {"burn_odds": 20, "ignite_odds": 5}
    for n in ("pine_leaves", "shoji_screen", "zabuton"):
        flame[f"{NS}:{n}"] = {"burn_odds": 60, "ignite_odds": 30}
    merge_data_map("block", "flammable", flame)

    names = {"pine_log": "Black Pine Log", "stripped_pine_log": "Stripped Black Pine Log", "pine_wood": "Black Pine Wood",
             "stripped_pine_wood": "Stripped Black Pine Wood", "pine_planks": "Black Pine Planks", "pine_stairs": "Black Pine Stairs",
             "pine_slab": "Black Pine Slab", "pine_fence": "Black Pine Fence", "pine_fence_gate": "Black Pine Fence Gate",
             "pine_door": "Black Pine Door", "pine_trapdoor": "Black Pine Trapdoor", "pine_sapling": "Black Pine Sapling",
             "pine_leaves": "Black Pine Leaves"}
    for k, v in names.items():
        lang(f"block.{NS}.{k}", v)


# ------------------------------------------------------------------ the rest of the Soul Society set

FUSUMA_FN = renamer([("minecraft:block/spruce_door", f"{NS}:block/fusuma_door"), ("minecraft:item/spruce_door", f"{NS}:item/fusuma_door"),
                     ("minecraft:spruce_door", f"{NS}:fusuma_door"), ("minecraft:blocks/spruce_door", f"{NS}:blocks/fusuma_door")])


def fusuma_door():
    copy_vanilla_block("spruce_door", FUSUMA_FN, set())
    sprite_item("fusuma_door")
    loot("fusuma_door", {k: v for k, v in rename(vanilla("data", "minecraft", "loot_table", "blocks", "spruce_door.json"), FUSUMA_FN).items()
                         if k != "random_sequence"})


def shoji_screen():
    state = vanilla("assets", "minecraft", "blockstates", "glass_pane.json")
    state = rename(state, lambda s: s.replace("minecraft:block/glass_pane_", f"{NS}:block/shoji_screen_"))
    blockstate("shoji_screen", state)
    for part in ("post", "side", "side_alt", "noside", "noside_alt"):
        block_model(f"shoji_screen_{part}", {"parent": f"minecraft:block/template_glass_pane_{part}",
                                             "textures": {"edge": f"{NS}:block/shoji_screen_top", "pane": f"{NS}:block/shoji_screen"}})
    sprite_item("shoji_screen", f"{NS}:block/shoji_screen")
    drops_self("shoji_screen")


def tile_set(color):
    full, stairs, slab = f"{color}_kawara_tiles", f"{color}_kawara_tile_stairs", f"{color}_kawara_tile_slab"
    tex = f"{NS}:block/{full}"
    cube_all(full)
    sides = {"bottom": tex, "side": tex, "top": tex}
    for suffix, parent in (("", "stairs"), ("_inner", "inner_stairs"), ("_outer", "outer_stairs")):
        block_model(stairs + suffix, {"parent": f"minecraft:block/{parent}", "textures": sides})
    block_model(slab, {"parent": "minecraft:block/slab", "textures": sides})
    block_model(slab + "_top", {"parent": "minecraft:block/slab_top", "textures": sides})
    fn = renamer([("minecraft:block/brick_stairs", f"{NS}:block/{stairs}"), ("minecraft:block/brick_slab", f"{NS}:block/{slab}"),
                  ("minecraft:block/bricks", f"{NS}:block/{full}")])
    blockstate(stairs, rename(vanilla("assets", "minecraft", "blockstates", "brick_stairs.json"), fn))
    blockstate(slab, rename(vanilla("assets", "minecraft", "blockstates", "brick_slab.json"), fn))
    item_def(stairs, f"{NS}:block/{stairs}")
    item_def(slab, f"{NS}:block/{slab}")
    drops_self(full)
    drops_self(stairs)
    loot(slab, {k: v for k, v in rename(vanilla("data", "minecraft", "loot_table", "blocks", "brick_slab.json"),
                                        renamer([("minecraft:brick_slab", f"{NS}:{slab}")])).items() if k != "random_sequence"})
    dye = "minecraft:blue_dye" if color == "blue" else "minecraft:orange_dye"
    shaped(full, ["BBB", "BDB", "BBB"], {"B": "minecraft:brick", "D": dye}, count=8)
    shaped(stairs, ["#  ", "## ", "###"], {"#": f"{NS}:{full}"}, count=4)
    shaped(slab, ["###"], {"#": f"{NS}:{full}"}, count=6)
    stonecutting(f"{stairs}_from_{full}_stonecutting", f"{NS}:{full}", stairs)
    stonecutting(f"{slab}_from_{full}_stonecutting", f"{NS}:{full}", slab, 2)
    for kind in ("block", "item"):
        tag(kind, "stairs", [f"{NS}:{stairs}"])
        tag(kind, "slabs", [f"{NS}:{slab}"])
    tag("block", "mineable/pickaxe", [f"{NS}:{full}", f"{NS}:{stairs}", f"{NS}:{slab}"])
    label = "Blue-Grey" if color == "blue" else "Seireitei Orange"
    lang(f"block.{NS}.{full}", f"{label} Kawara Tiles")
    lang(f"block.{NS}.{stairs}", f"{label} Kawara Tile Stairs")
    lang(f"block.{NS}.{slab}", f"{label} Kawara Tile Slab")


def stone_lantern():
    t = f"{NS}:block/stone_lantern"
    light = f"{NS}:block/stone_lantern_light"
    single_model_block("stone_lantern", {
        "parent": "minecraft:block/block", "ambientocclusion": False,
        "textures": {"particle": t, "stone": t, "light": light},
        "elements": [
            box((2, 0, 2), (14, 2, 14), "#stone", cull=["down"]),           # base
            box((6, 2, 6), (10, 7, 10), "#stone", faces="nsew"),             # post
            box((3, 7, 3), (13, 8, 13), "#stone"),                           # fire-box floor
            box((4, 8, 4), (12, 12, 12), "#light", faces="nsew"),            # fire box (lit window)
            box((1, 12, 1), (15, 14, 15), "#stone"),                         # roof
            box((5, 14, 5), (11, 15, 11), "#stone"),                         # roof cap
            box((7, 15, 7), (9, 16, 9), "#stone"),                           # finial
        ]})
    drops_self("stone_lantern")
    shaped("stone_lantern", [" S ", "STS", "SSS"], {"S": "minecraft:stone_bricks", "T": "minecraft:torch"}, category="misc")
    tag("block", "mineable/pickaxe", [f"{NS}:stone_lantern"])
    lang(f"block.{NS}.stone_lantern", "Stone Lantern")


BONSAI_SHAPES = [
    # (trunk boxes, foliage boxes): four trimmed shapes of a black pine in a shallow pot
    ([((7, 3, 7), (9, 9, 9))], [((4, 9, 4), (12, 11, 12)), ((6, 11, 6), (10, 13, 10))]),                        # 0: round cloud
    ([((7, 3, 7), (9, 7, 9)), ((5, 7, 7), (9, 8, 9))], [((2, 8, 5), (8, 10, 11)), ((8, 10, 5), (13, 12, 10))]),   # 1: windswept
    ([((7, 3, 7), (9, 12, 9))], [((3, 6, 6), (7, 8, 10)), ((9, 9, 6), (13, 11, 10)), ((5, 12, 5), (11, 14, 11))]),  # 2: tiered
    ([((7, 3, 7), (9, 6, 9)), ((9, 5, 7), (12, 6, 9))], [((10, 3, 5), (15, 5, 11)), ((5, 6, 5), (10, 8, 10))]),     # 3: cascade
]


def bonsai():
    pot, trunk, leaf = f"{NS}:block/bonsai_pot", f"{NS}:block/bonsai_trunk", f"{NS}:block/bonsai_foliage"
    for i, (trunks, leaves) in enumerate(BONSAI_SHAPES):
        elements = [box((2, 0, 2), (14, 3, 14), "#pot", cull=["down"])]
        elements += [box(a, b, "#trunk") for a, b in trunks]
        elements += [box(a, b, "#leaf") for a, b in leaves]
        block_model(f"bonsai_{i}", {"parent": "minecraft:block/block", "ambientocclusion": False,
                                    "textures": {"particle": leaf, "pot": pot, "trunk": trunk, "leaf": leaf}, "elements": elements})
    blockstate("bonsai", {"variants": {f"shape={i}": {"model": f"{NS}:block/bonsai_{i}"} for i in range(len(BONSAI_SHAPES))}})
    item_def("bonsai", f"{NS}:block/bonsai_0")
    drops_self("bonsai")
    shapeless("bonsai", [f"{NS}:pine_sapling", "minecraft:flower_pot"], category="misc")
    lang(f"block.{NS}.bonsai", "Bonsai")


def koi_pond_basin():
    stone, water = f"{NS}:block/koi_pond_basin", f"{NS}:block/koi_pond_water"
    single_model_block("koi_pond_basin", {
        "parent": "minecraft:block/block",
        "textures": {"particle": stone, "stone": stone, "water": water},
        "elements": [
            box((0, 0, 0), (16, 2, 16), "#stone", cull=["down"]),
            box((0, 2, 0), (16, 8, 2), "#stone"), box((0, 2, 14), (16, 8, 16), "#stone"),
            box((0, 2, 2), (2, 8, 14), "#stone"), box((14, 2, 2), (16, 8, 14), "#stone"),
            box((2, 6, 2), (14, 6.5, 14), "#water", faces="u"),             # the still water surface with the koi drawn in
        ]})
    drops_self("koi_pond_basin")
    shaped("koi_pond_basin", ["SFS", "SWS", "SSS"], {"S": "minecraft:smooth_stone_slab", "F": "minecraft:cod", "W": "minecraft:water_bucket"},
           category="misc")
    tag("block", "mineable/pickaxe", [f"{NS}:koi_pond_basin"])
    lang(f"block.{NS}.koi_pond_basin", "Koi Pond Basin")


def tea_table():
    top, leg = f"{NS}:block/tea_table_top", f"{NS}:block/tea_table_leg"
    elements = [box((1, 6, 1), (15, 8, 15), "#top")]
    for x, z in ((2, 2), (12, 2), (2, 12), (12, 12)):
        elements.append(box((x, 0, z), (x + 2, 6, z + 2), "#leg", faces="nsew"))
    single_model_block("tea_table", {"parent": "minecraft:block/block", "textures": {"particle": top, "top": top, "leg": leg},
                                     "elements": elements})
    drops_self("tea_table")
    shaped("tea_table", ["SSS", "T T"], {"S": f"{NS}:pine_slab", "T": "minecraft:stick"}, category="misc")
    tag("block", "mineable/axe", [f"{NS}:tea_table"])
    lang(f"block.{NS}.tea_table", "Tea Table")


def zabuton():
    top, side = f"{NS}:block/zabuton_top", f"{NS}:block/zabuton_side"
    single_model_block("zabuton", {"parent": "minecraft:block/block", "textures": {"particle": top, "top": top, "side": side},
                                   "elements": [box((1, 0, 1), (15, 3, 15), {"north": "#side", "south": "#side", "east": "#side",
                                                                             "west": "#side", "up": "#top", "down": "#side"},
                                                    cull=["down"])]})
    drops_self("zabuton")
    shaped("zabuton", ["WFW"], {"W": "#minecraft:wool", "F": "minecraft:feather"}, count=2, category="misc")
    lang(f"block.{NS}.zabuton", "Zabuton")


def soul_society_set():
    fusuma_door()
    shaped("fusuma_door", ["PP", "WW", "PP"], {"P": "minecraft:paper", "W": f"{NS}:pine_planks"}, count=3, category="redstone")
    lang(f"block.{NS}.fusuma_door", "Fusuma Door")
    shoji_screen()
    shaped("shoji_screen", ["SPS", "SPS"], {"S": "minecraft:stick", "P": "minecraft:paper"}, count=6, category="misc")
    lang(f"block.{NS}.shoji_screen", "Shoji Screen")
    tag("block", "mineable/axe", [f"{NS}:shoji_screen", f"{NS}:fusuma_door"])
    tile_set("blue")
    tile_set("orange")
    cube_all("engawa_planks")
    drops_self("engawa_planks")
    shaped("engawa_planks", ["SS", "SS"], {"S": f"{NS}:pine_slab"}, count=4)
    tag("block", "mineable/axe", [f"{NS}:engawa_planks"])
    lang(f"block.{NS}.engawa_planks", "Engawa Planks")
    stone_lantern()
    bonsai()
    koi_pond_basin()
    tea_table()
    zabuton()


# ------------------------------------------------------------------ Hueco Mundo resources (21.1)

# Reishi geode loot: a crystal node drops 1-2 Reishi Crystals (fortune adds), and with this chance a Pure Reishi Core.
# A geode holds about 4-6 nodes (GEODE_NODE_CHANCE of its lining), so 4-8 crystals and ~10% a core per geode.
GEODE_CORE_CHANCE = 0.02
GEODE_NODE_CHANCE = 0.035


def hueco_resources():
    for name in ("menos_ember", "hierro_ore", "reishi_geode_shell", "reishi_geode"):
        cube_all(name)
    drops_self("menos_ember")
    drops_self("reishi_geode_shell")
    silk_or("hierro_ore", {"type": "minecraft:item", "name": f"{NS}:raw_hierro", "modifier": [
        {"type": "minecraft:apply_bonus", "enchantment": "minecraft:fortune", "formula": "minecraft:ore_drops"},
        {"type": "minecraft:explosion_decay"}]})
    loot("reishi_geode", {"type": "minecraft:block", "pools": [
        {"entries": [{"type": "minecraft:alternatives", "children": [
            {"type": "minecraft:item", "condition": "minecraft:tool/can_silk_touch", "name": f"{NS}:reishi_geode"},
            {"type": "minecraft:item", "name": f"{NS}:reishi_crystal", "modifier": [
                {"type": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": 1, "max": 2}},
                {"type": "minecraft:apply_bonus", "enchantment": "minecraft:fortune", "formula": "minecraft:uniform_bonus_count",
                 "parameters": {"bonusMultiplier": 1}},
                {"type": "minecraft:explosion_decay"}]}]}], "rolls": 1},
        {"condition": {"type": "minecraft:all_of", "terms": [
            {"type": "minecraft:inverted", "term": "minecraft:tool/can_silk_touch"},
            {"type": "minecraft:random_chance", "chance": GEODE_CORE_CHANCE}]},
         "entries": [{"type": "minecraft:item", "name": f"{NS}:pure_reishi_core"}], "rolls": 1}]})
    for name in ("raw_hierro", "hierro_plate", "pure_reishi_core", "quartz_sap"):
        sprite_item(name)
    for src in ("raw_hierro", "hierro_ore"):
        recipe(f"hierro_plate_from_blasting_{src}", {"type": "minecraft:blasting", "category": "misc", "cookingtime": 200,
                                                      "experience": 1.0, "group": "hierro_plate", "ingredient": f"{NS}:{src}",
                                                      "result": {"id": f"{NS}:hierro_plate"}})
    tag("block", "mineable/pickaxe", [f"{NS}:{n}" for n in ("menos_ember", "hierro_ore", "reishi_geode_shell", "reishi_geode")])
    tag("block", "needs_iron_tool", [f"{NS}:hierro_ore"])
    tag("block", "needs_stone_tool", [f"{NS}:menos_ember", f"{NS}:reishi_geode"])

    # Moon lily: three cross-model stages; the item is the bulb.
    for age in range(3):
        block_model(f"moon_lily_stage{age}", {"parent": "minecraft:block/cross", "textures": {"cross": f"{NS}:block/moon_lily_stage{age}"}})
    blockstate("moon_lily", {"variants": {f"age={a}": {"model": f"{NS}:block/moon_lily_stage{a}"} for a in range(3)}})
    sprite_item("moon_lily")
    ripe = {"type": "minecraft:match_block", "blocks": f"{NS}:moon_lily", "state": {"age": "2"}}
    loot("moon_lily", {"type": "minecraft:block", "modifier": {"type": "minecraft:explosion_decay"}, "pools": [
        {"entries": [{"type": "minecraft:alternatives", "children": [
            {"type": "minecraft:item", "name": f"{NS}:moon_lily", "condition": ripe,
             "modifier": {"type": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": 1, "max": 3}}},
            {"type": "minecraft:item", "name": f"{NS}:moon_lily"}]}], "rolls": 1}]})

    for k, v in {"block.bleachmod.menos_ember": "Menos Ember", "block.bleachmod.hierro_ore": "Hierro Ore",
                 "item.bleachmod.raw_hierro": "Raw Hierro", "item.bleachmod.hierro_plate": "Hierro Plate",
                 "block.bleachmod.reishi_geode_shell": "Reishi Geode Shell", "block.bleachmod.reishi_geode": "Reishi Geode",
                 "item.bleachmod.pure_reishi_core": "Pure Reishi Core", "block.bleachmod.moon_lily": "Moon Lily",
                 "item.bleachmod.quartz_sap": "Quartz Sap",
                 "title.bleachmod.tide": "The Hollow Tide",
                 "title.bleachmod.tide.subtitle": "The moon turns red. They are coming.",
                 "message.bleachmod.tide_survived": "You stood your ground through the whole Hollow tide.",
                 "message.bleachmod.tide_end": "The Hollow tide recedes.",
                 }.items():
        lang(k, v)


# ------------------------------------------------------------------ ores (Design/Expansion.md 23.2)

# name: (drop, (min, max) count or None, stone/deepslate variant names, needs tool, c:ores sub-tag)
ORES = {
    "reishi_ore": ("reishi_crystal", (1, 2), "stone", "stone", "reishi"),
    "deepslate_reishi_ore": ("reishi_crystal", (1, 2), "deepslate", "stone", "reishi"),
    "sekkiseki_ore": ("raw_sekkiseki", None, "stone", "iron", "sekkiseki"),
    "soul_silver_ore": ("raw_soul_silver", None, "stone", "iron", "soul_silver"),
    "deepslate_soul_silver_ore": ("raw_soul_silver", None, "deepslate", "iron", "soul_silver"),
    "negacion_ore": ("negacion_crystal", None, None, "iron", "negacion"),
}
# Veins: placed feature -> (ore feature targets, vein size, veins per chunk, height provider, air exposure discard)
STONE_RULE = {"predicate_type": "minecraft:tag_match", "tag": "minecraft:stone_ore_replaceables"}
DEEP_RULE = {"predicate_type": "minecraft:tag_match", "tag": "minecraft:deepslate_ore_replaceables"}
STORAGE = {"reishi_crystal_block": ("reishi_crystal", "reishi"), "soul_silver_block": ("soul_silver_ingot", "soul_silver"),
           "raw_soul_silver_block": ("raw_soul_silver", "raw_soul_silver"), "negacion_crystal_block": ("negacion_crystal", "negacion")}


def ore_loot(name, drop, count):
    mods = []
    if count:
        mods.append({"type": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": count[0], "max": count[1]}})
    mods += [{"type": "minecraft:apply_bonus", "enchantment": "minecraft:fortune", "formula": "minecraft:ore_drops"},
             {"type": "minecraft:explosion_decay"}]
    silk_or(name, {"type": "minecraft:item", "name": f"{NS}:{drop}", "modifier": mods})


def cooked(result, ingredient, xp, group):
    """Smelting (200 ticks) and blasting (100 ticks) of one ingredient, vanilla ore style."""
    src = ingredient.split(":")[1]
    for kind, time in (("smelting", 200), ("blasting", 100)):
        recipe(f"{result}_from_{kind}_{src}", {"type": f"minecraft:{kind}", "category": "misc", "cookingtime": time, "experience": xp,
                                               "group": group, "ingredient": ingredient,
                                               "result": {"id": f"{NS}:{result}"}})


def ores():
    for name, (drop, count, _variant, _tool, _sub) in ORES.items():
        cube_all(name)
        ore_loot(name, drop, count)
    for name in STORAGE:
        cube_all(name)
        drops_self(name)
    cube_all("negacion_lamp")
    drops_self("negacion_lamp")
    for name in ("raw_sekkiseki", "raw_soul_silver", "soul_silver_ingot", "negacion_crystal"):
        sprite_item(name)

    # smelting and blasting
    for ore in ("reishi_ore", "deepslate_reishi_ore"):
        recipe(f"reishi_crystal_from_smelting_{ore}", {"type": "minecraft:smelting", "category": "misc", "cookingtime": 200,
                                                        "experience": 1.0, "group": "reishi_crystal", "ingredient": f"{NS}:{ore}",
                                                        "result": {"id": f"{NS}:reishi_crystal"}})
        recipe(f"reishi_crystal_from_blasting_{ore}", {"type": "minecraft:blasting", "category": "misc", "cookingtime": 100,
                                                        "experience": 1.0, "group": "reishi_crystal", "ingredient": f"{NS}:{ore}",
                                                        "result": {"id": f"{NS}:reishi_crystal"}})
    for src in ("raw_sekkiseki", "sekkiseki_ore"):
        cooked("sekkiseki_shard", f"{NS}:{src}", 0.7, "sekkiseki_shard")
    for src in ("raw_soul_silver", "soul_silver_ore", "deepslate_soul_silver_ore"):
        cooked("soul_silver_ingot", f"{NS}:{src}", 0.8, "soul_silver_ingot")
    cooked("negacion_crystal", f"{NS}:negacion_ore", 1.0, "negacion_crystal")

    # storage blocks: 9 <-> 1
    for block, (item, _sub) in STORAGE.items():
        shaped(block, ["###", "###", "###"], {"#": f"{NS}:{item}"})
        shapeless(f"{item}_from_{block}", [f"{NS}:{block}"], count=9, category="misc", result=item)
    shaped("negacion_lamp", ["GNG", "N N", "GNG"], {"G": "minecraft:glass", "N": f"{NS}:negacion_crystal"})

    # tags
    blocks = list(ORES) + list(STORAGE) + ["negacion_lamp"]
    tag("block", "mineable/pickaxe", [f"{NS}:{n}" for n in blocks if n != "negacion_lamp"])
    tag("block", "needs_stone_tool", [f"{NS}:{n}" for n in ("reishi_ore", "deepslate_reishi_ore", "reishi_crystal_block",
                                                            "soul_silver_block", "raw_soul_silver_block", "negacion_crystal_block")])
    tag("block", "needs_iron_tool", [f"{NS}:{n}" for n, v in ORES.items() if v[3] == "iron"])
    # Sekkiseki ore seals spirit power like the stone (core/SpiritPressure reads #bleachmod:sekkiseki).
    tag("block", "sekkiseki", [f"{NS}:sekkiseki_ore"], namespace=NS)
    for kind in ("block", "item"):
        tag(kind, "ores", [f"{NS}:{n}" for n in ORES], namespace="c")
        for sub in sorted({v[4] for v in ORES.values()}):
            tag(kind, f"ores/{sub}", [f"{NS}:{n}" for n, v in ORES.items() if v[4] == sub], namespace="c")
        tag(kind, "ores_in_ground/stone", [f"{NS}:{n}" for n, v in ORES.items() if v[2] == "stone"], namespace="c")
        tag(kind, "ores_in_ground/deepslate", [f"{NS}:{n}" for n, v in ORES.items() if v[2] == "deepslate"], namespace="c")
        tag(kind, "storage_blocks", [f"{NS}:{n}" for n in STORAGE], namespace="c")
        for block, (_item, sub) in STORAGE.items():
            tag(kind, f"storage_blocks/{sub}", [f"{NS}:{block}"], namespace="c")
    tag("item", "raw_materials", [f"{NS}:raw_soul_silver", f"{NS}:raw_sekkiseki"], namespace="c")
    tag("item", "raw_materials/soul_silver", [f"{NS}:raw_soul_silver"], namespace="c")
    tag("item", "raw_materials/sekkiseki", [f"{NS}:raw_sekkiseki"], namespace="c")
    tag("item", "ingots", [f"{NS}:soul_silver_ingot"], namespace="c")
    tag("item", "ingots/soul_silver", [f"{NS}:soul_silver_ingot"], namespace="c")
    tag("item", "gems", [f"{NS}:negacion_crystal", f"{NS}:reishi_crystal"], namespace="c")
    tag("item", "gems/negacion", [f"{NS}:negacion_crystal"], namespace="c")
    tag("item", "gems/reishi", [f"{NS}:reishi_crystal"], namespace="c")

    # worldgen
    def ore_feature(name, targets, size, discard=0.0):
        feature(name, {"type": "minecraft:ore", "discard_chance_on_air_exposure": discard, "size": size, "targets": targets})

    def ore_placed(name, count, height):
        placed(name, f"{NS}:{name}", [{"type": "minecraft:count", "count": count}, {"type": "minecraft:in_square"},
                                     {"type": "minecraft:height_range", "height": height}, {"type": "minecraft:biome"}])

    def tri(kind, lo, hi):
        return {"type": f"minecraft:{kind}", "min_inclusive": {"absolute": lo}, "max_inclusive": {"absolute": hi}}

    ore_feature("reishi_ore", [{"state": f"{NS}:reishi_ore", "target": STONE_RULE},
                               {"state": f"{NS}:deepslate_reishi_ore", "target": DEEP_RULE}], 4)
    ore_placed("reishi_ore", 3, tri("trapezoid", -56, 40))
    ore_feature("sekkiseki_ore", [{"state": f"{NS}:sekkiseki_ore", "target": STONE_RULE},
                                  {"state": f"{NS}:sekkiseki_ore", "target": DEEP_RULE}], 6)
    ore_placed("sekkiseki_ore", 5, tri("uniform", -60, 30))
    ore_feature("soul_silver_ore", [{"state": f"{NS}:soul_silver_ore", "target": STONE_RULE},
                                    {"state": f"{NS}:deepslate_soul_silver_ore", "target": DEEP_RULE}], 5)
    ore_placed("soul_silver_ore", 2, tri("trapezoid", -32, 192))
    ore_feature("negacion_ore", [{"state": f"{NS}:negacion_ore",
                                  "target": {"predicate_type": "minecraft:block_match", "block": f"{NS}:hueco_rock"}}], 3, 0.2)
    ore_placed("negacion_ore", 2, tri("uniform", -64, -16))
    # Overworld: NeoForge biome modifiers (data/<modid>/neoforge/biome_modifier/), one per ore.
    tag("worldgen/biome", "has_soul_silver_ore", ["#c:is_snowy", "#minecraft:is_mountain"], namespace=NS)
    for name, biomes in (("reishi_ore", "#minecraft:is_overworld"), ("soul_silver_ore", f"#{NS}:has_soul_silver_ore")):
        write(os.path.join(DATA, "neoforge", "biome_modifier", f"add_{name}.json"),
              {"type": "neoforge:add_features", "biomes": biomes, "features": f"{NS}:{name}", "step": "underground_ores"})
    # Soul Society and Hueco Mundo are our own biomes: the feature goes straight into their files.
    for biome in ("rukongai_plains", "rukongai_hills"):
        add_biome_feature(biome, 6, f"{NS}:sekkiseki_ore")
    for biome in ("hueco_dunes", "hueco_rocklands", "menos_forest"):
        add_biome_feature(biome, 6, f"{NS}:negacion_ore")

    for k, v in {
        "block.bleachmod.reishi_ore": "Reishi Ore", "block.bleachmod.deepslate_reishi_ore": "Deepslate Reishi Ore",
        "block.bleachmod.reishi_crystal_block": "Block of Reishi Crystal",
        "block.bleachmod.sekkiseki_ore": "Sekkiseki Ore", "item.bleachmod.raw_sekkiseki": "Raw Sekkiseki",
        "block.bleachmod.soul_silver_ore": "Soul Silver Ore", "block.bleachmod.deepslate_soul_silver_ore": "Deepslate Soul Silver Ore",
        "item.bleachmod.raw_soul_silver": "Raw Soul Silver", "item.bleachmod.soul_silver_ingot": "Soul Silver Ingot",
        "block.bleachmod.soul_silver_block": "Block of Soul Silver", "block.bleachmod.raw_soul_silver_block": "Block of Raw Soul Silver",
        "block.bleachmod.negacion_ore": "Negacion Ore", "item.bleachmod.negacion_crystal": "Negacion Crystal",
        "block.bleachmod.negacion_crystal_block": "Block of Negacion Crystal", "block.bleachmod.negacion_lamp": "Negacion Lamp",
    }.items():
        lang(k, v)


# ------------------------------------------------------------------ worldgen

def feature(name, obj):
    write(os.path.join(DATA, "worldgen", "feature", name + ".json"), obj)


def placed(name, feature_id, placement):
    write(os.path.join(DATA, "worldgen", "placed_feature", name + ".json"), {"feature": feature_id, "placement": placement})


def uniform(lo, hi):
    return {"type": "minecraft:uniform", "min_inclusive": lo, "max_inclusive": hi}


def scatter(xz, y):
    t = lambda r: {"type": "minecraft:trapezoid", "max": r, "min": -r, "plateau": 0}
    return {"type": "minecraft:offset", "x": t(xz), "y": t(y), "z": t(xz)}


def worldgen():
    # Menos Forest: giant quartz trunks from the cavern floor up through the sand ceiling, with Menos Ember knots.
    feature("menos_trunk", {"type": f"{NS}:menos_trunk",
                            "trunk": {"id": f"{NS}:quartz_tree_log", "properties": {"axis": "y"}},
                            "knot": f"{NS}:menos_ember", "branch": f"{NS}:quartz_tree_branch",
                            "radius": uniform(1, 2), "crown_height": uniform(2, 6), "knot_chance": 0.05})
    placed("menos_trunks", f"{NS}:menos_trunk", [
        {"type": "minecraft:rarity_filter", "chance": 3},
        {"type": "minecraft:in_square"},
        {"type": "minecraft:height_range", "height": {"type": "minecraft:uniform", "min_inclusive": {"absolute": -40},
                                                      "max_inclusive": {"absolute": 8}}},
        {"type": "minecraft:environment_scan", "direction_of_search": "down", "max_steps": 24,
         "target_condition": {"type": "minecraft:solid"},
         "allowed_search_condition": {"type": "minecraft:matching_block_tag", "tag": "minecraft:air"}},
        {"type": "minecraft:offset", "x": 0, "y": 1, "z": 0},
        {"type": "minecraft:block_predicate_filter", "predicate": {"type": "minecraft:matching_block_tag", "tag": f"{NS}:hueco_ground",
                                                                   "offset": [0, -1, 0]}},
        {"type": "minecraft:biome"}])
    # Hierro: rare veins in the Menos Forest's rock.
    feature("hierro_ore", {"type": "minecraft:ore", "discard_chance_on_air_exposure": 0.3, "size": 5, "targets": [
        {"state": f"{NS}:hierro_ore", "target": {"predicate_type": "minecraft:block_match", "block": f"{NS}:hueco_rock"}}]})
    placed("hierro_ore", f"{NS}:hierro_ore", [
        {"type": "minecraft:count", "count": 3},
        {"type": "minecraft:in_square"},
        {"type": "minecraft:height_range", "height": {"type": "minecraft:trapezoid", "min_inclusive": {"absolute": -56},
                                                      "max_inclusive": {"absolute": 16}}},
        {"type": "minecraft:biome"}])
    # Reishi geodes buried under the dunes, above the cavern layer. Uncracked, hollow, crystal nodes in the lining.
    feature("reishi_geode", {
        "type": "minecraft:geode",
        "blocks": {"filling_provider": {"id": "minecraft:air"},
                   "inner_layer_provider": {"id": f"{NS}:reishi_geode_shell"},
                   "alternate_inner_layer_provider": {"id": f"{NS}:reishi_geode"},
                   "middle_layer_provider": {"id": f"{NS}:reishi_geode_shell"},
                   "outer_layer_provider": {"id": f"{NS}:hueco_sandstone"},
                   "inner_placements": ["minecraft:air"],
                   "cannot_replace": "#minecraft:features_cannot_replace",
                   "invalid_blocks": "#minecraft:geode_invalid_blocks"},
        "crack": {"generate_crack_chance": 0.0},
        "layers": {},
        "use_potential_placements_chance": 0.0,
        "use_alternate_layer0_chance": GEODE_NODE_CHANCE,
        "outer_wall_distance": uniform(4, 5),
        "invalid_blocks_threshold": 1})
    placed("reishi_geode", f"{NS}:reishi_geode", [
        {"type": "minecraft:rarity_filter", "chance": 18},
        {"type": "minecraft:in_square"},
        {"type": "minecraft:height_range", "height": {"type": "minecraft:uniform", "min_inclusive": {"absolute": 36},
                                                      "max_inclusive": {"absolute": 54}}},
        {"type": "minecraft:biome"}])
    # Moon lilies: sparse patches of blooms on open dunes.
    feature("moon_lily", {"type": "minecraft:simple_block", "to_place": {"id": f"{NS}:moon_lily", "properties": {"age": "2"}}})
    placed("moon_lily_patch", f"{NS}:moon_lily", [
        {"type": "minecraft:rarity_filter", "chance": 12},
        {"type": "minecraft:in_square"},
        {"type": "minecraft:heightmap", "heightmap": "MOTION_BLOCKING"},
        {"type": "minecraft:biome"},
        {"type": "minecraft:count", "count": 6},
        scatter(5, 1),
        {"type": "minecraft:block_predicate_filter", "predicate": {"type": "minecraft:all_of", "predicates": [
            {"type": "minecraft:matching_block_tag", "tag": "minecraft:air"},
            {"type": "minecraft:would_survive", "state": f"{NS}:moon_lily"}]}}])
    # Black pine: a forking trunk with flat layered foliage pads (acacia placers), on Soul Society grass.
    feature("black_pine", {
        "type": "minecraft:tree",
        "below_trunk_provider": "minecraft:soil_beneath_tree",
        "decorators": [],
        "foliage_placer": {"type": "minecraft:acacia_foliage_placer", "offset": 0, "radius": 2},
        "foliage_provider": {"id": f"{NS}:pine_leaves", "properties": {"distance": "7", "persistent": "false", "waterlogged": "false"}},
        "ignore_vines": True,
        "minimum_size": {"type": "minecraft:two_layers_feature_size", "upper_size": 2},
        "trunk_placer": {"type": "minecraft:forking_trunk_placer", "base_height": 5, "height_rand_a": 2, "height_rand_b": 2},
        "trunk_provider": {"id": f"{NS}:pine_log", "properties": {"axis": "y"}}})

    def pine_placement(first):
        return [first, {"type": "minecraft:in_square"},
                {"type": "minecraft:surface_water_depth_filter", "max_water_depth": 0},
                {"type": "minecraft:heightmap", "heightmap": "OCEAN_FLOOR"},
                {"type": "minecraft:biome"},
                {"type": "minecraft:block_predicate_filter", "predicate": {"type": "minecraft:would_survive", "state": f"{NS}:pine_sapling"}}]
    placed("black_pine_sparse", f"{NS}:black_pine", pine_placement({"type": "minecraft:rarity_filter", "chance": 4}))
    placed("black_pine_grove", f"{NS}:black_pine", pine_placement({"type": "minecraft:count", "count": uniform(0, 2)}))

    # Biome additions (step index = GenerationStep.Decoration ordinal).
    add_biome_feature("menos_forest", 6, f"{NS}:hierro_ore")
    add_biome_feature("menos_forest", 9, f"{NS}:menos_trunks")
    add_biome_feature("hueco_dunes", 2, f"{NS}:reishi_geode")
    add_biome_feature("hueco_dunes", 9, f"{NS}:moon_lily_patch")
    add_biome_feature("rukongai_plains", 9, f"{NS}:black_pine_sparse")
    add_biome_feature("rukongai_hills", 9, f"{NS}:black_pine_grove")
    # Gillian herds: extra weight for the three Gillian kinds in the Menos Forest. The Entity lane's placement rule
    # (mostly underground for Gillians) still decides each spawn; it adds every Hollow on top of this list.
    menos_spawns([("gillian", 40), ("forest_gillian", 30), ("evolving_gillian", 10)])
    # Bawabawa dozing on the dunes. The Entity lane also offers it to tick spawning (HollowSpawns.onPotentialSpawns), but
    # chunk-generation spawning reads only the biome list, so it must be here too. Weight = CompanionStats.BAWABAWA_WEIGHT;
    # its placement rule (1 in BAWABAWA_RARITY, sand, open sky, none within 64 blocks) keeps it rare.
    biome_spawns("hueco_dunes", "creature", [("bawabawa", 2)])
    soul_ponds()


# Soul Society ponds. The terrain (surface y = 72 + 32 * amplitude * hills noise, sea level 62) almost never dips below
# sea level, so the Rukongai has no natural water without these. A vanilla "minecraft:lake" of water: 2 to 3 blocks deep,
# flush with the ground, soul_dirt walls under the waterline (the grass rim is kept), placed in the "lakes" step so
# structures (later steps, and the beardifier's raised ground) overwrite it exactly as they do vanilla lakes.
# A lake gives up on uneven ground, so the hills try more often. Aim: about one pond per 6-10 chunks.
POND_RARITY_PLAINS = 7   # one try per this many chunks
POND_RARITY_HILLS = 4
LAKES_STEP = 1           # GenerationStep.Decoration.LAKES


def soul_ponds():
    feature("soul_pond", {
        "type": "minecraft:lake",
        "barrier": {"id": f"{NS}:soul_dirt"},
        "can_place_feature": {"type": "minecraft:true"},
        "can_replace_with_air_or_fluid": {"type": "minecraft:not", "predicate": {
            "type": "minecraft:matching_block_tag", "tag": "minecraft:features_cannot_replace"}},
        "can_replace_with_barrier": {"type": "minecraft:all_of", "predicates": [
            {"type": "minecraft:not", "predicate": {"type": "minecraft:matching_block_tag", "tag": "minecraft:lava_pool_stone_cannot_replace"}},
            {"type": "minecraft:not", "predicate": {"type": "minecraft:matching_blocks", "blocks": f"{NS}:soul_grass"}}]},
        "fluid": {"id": "minecraft:water", "properties": {"level": "0"}}})

    def pond_placement(rarity):
        return [{"type": "minecraft:rarity_filter", "chance": rarity}, {"type": "minecraft:in_square"},
                {"type": "minecraft:heightmap", "heightmap": "WORLD_SURFACE_WG"}, {"type": "minecraft:biome"}]
    placed("soul_pond", f"{NS}:soul_pond", pond_placement(POND_RARITY_PLAINS))
    placed("soul_pond_hills", f"{NS}:soul_pond", pond_placement(POND_RARITY_HILLS))
    add_biome_feature("rukongai_plains", LAKES_STEP, f"{NS}:soul_pond")
    add_biome_feature("rukongai_hills", LAKES_STEP, f"{NS}:soul_pond_hills")


def biome_path(name):
    return os.path.join(DATA, "worldgen", "biome", name + ".json")


def add_biome_feature(biome, step, placed_id):
    path = biome_path(biome)
    obj = read(path)
    steps = obj["features"]
    while len(steps) <= step:
        steps.append([])
    if placed_id not in steps[step]:
        steps[step].append(placed_id)
    write(path, obj)


def biome_spawns(biome, category, entries):
    """Adds (entity, weight) spawner entries, group size 1, to one category of a biome's natural_mob_spawns."""
    path = biome_path(biome)
    obj = read(path)
    mobs = obj["attributes"]["minecraft:gameplay/natural_mob_spawns"]["argument"]["spawns_by_category"][category]
    have = {m["type"] for m in mobs}
    for entity, weight in entries:
        if f"{NS}:{entity}" not in have:
            mobs.append({"type": f"{NS}:{entity}", "count": {"type": "minecraft:uniform", "min_inclusive": 1, "max_inclusive": 1},
                         "weight": weight})
    write(path, obj)


def menos_spawns(entries):
    biome_spawns("menos_forest", "monster", entries)


def main():
    black_pine()
    soul_society_set()
    hueco_resources()
    worldgen()
    ores()
    write_lang()
    print("world_data: wrote building set, Hueco resources, worldgen and", len(LANG_ENTRIES), "lang entries")


if __name__ == "__main__":
    # "python world_data.py soul_ponds" regenerates only that part.
    if len(sys.argv) > 1:
        for part in sys.argv[1:]:
            globals()[part]()
    else:
        main()
