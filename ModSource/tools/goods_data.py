"""Writes every JSON file of the goods (Design/Expansion.md sections 8, 11 and 15): blockstates, block and item models,
item model definitions, block loot tables, recipes, the menos_cloak equipment asset, the persimmon tree feature and the
goods' tag entries.

    python ModSource/tools/goods_data.py

Block models are drawn for a block facing north; the blockstates turn them. Textures: tools/textures/goods.py.
"""
import json
import os

TOOLS = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(os.path.dirname(TOOLS), "src", "main", "resources")
ASSETS = os.path.join(RES, "assets", "bleachmod")
DATA = os.path.join(RES, "data", "bleachmod")
NS = "bleachmod"
FACINGS = {"north": 0, "east": 90, "south": 180, "west": 270}


def write(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2)
        f.write("\n")


def blockstate(name, obj):
    write(os.path.join(ASSETS, "blockstates", name + ".json"), obj)


def block_model(name, obj):
    write(os.path.join(ASSETS, "models", "block", name + ".json"), obj)


def item_model(name, obj):
    write(os.path.join(ASSETS, "models", "item", name + ".json"), obj)


def item_def(name, model):
    write(os.path.join(ASSETS, "items", name + ".json"), {"model": model})


def plain(model):
    return {"type": "minecraft:model", "model": model}


def sprite_item(name, texture=None):
    item_model(name, {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/{texture or name}"}})
    item_def(name, plain(f"{NS}:item/{name}"))


# ------------------------------------------------------------------ element helper

def box(frm, to, tex, uvs=None, faces="nsewud", cull=None):
    """A cuboid. uvs: per-face uv (default: projected from the block coordinates, like Blockbench auto-UV)."""
    x0, y0, z0 = frm
    x1, y1, z1 = to
    auto = {
        "north": [16 - x1, 16 - y1, 16 - x0, 16 - y0],
        "south": [x0, 16 - y1, x1, 16 - y0],
        "east": [16 - z1, 16 - y1, 16 - z0, 16 - y0],
        "west": [z0, 16 - y1, z1, 16 - y0],
        "up": [x0, z0, x1, z1],
        "down": [x0, 16 - z1, x1, 16 - z0],
    }
    names = {"n": "north", "s": "south", "e": "east", "w": "west", "u": "up", "d": "down"}
    out = {}
    for ch in faces:
        f = names[ch]
        t = tex[f] if isinstance(tex, dict) else tex
        uv = (uvs or {}).get(f, auto[f])
        face = {"uv": uv, "texture": t}
        if cull and f in cull:
            face["cullface"] = f
        out[f] = face
    return {"from": list(frm), "to": list(to), "faces": out}


def facing_variants(model_for):
    """model_for(facing) -> model id; one variant per horizontal facing."""
    out = {}
    for f, y in FACINGS.items():
        v = {"model": model_for(f)}
        if y:
            v["y"] = y
        out[f"facing={f}"] = v
    return out


# ------------------------------------------------------------------ blocks

def rice():
    stage = {0: 0, 1: 0, 2: 1, 3: 1, 4: 2, 5: 2, 6: 2, 7: 3}
    for s in range(4):
        block_model(f"rice_crop_stage{s}", {"parent": "minecraft:block/crop", "textures": {"crop": f"{NS}:block/rice_stage{s}"}})
    blockstate("rice_crop", {"variants": {f"age={a}": {"model": f"{NS}:block/rice_crop_stage{s}"} for a, s in stage.items()}})
    sprite_item("rice")
    for name in ("cooked_rice", "onigiri", "taiyaki", "dango", "ohagi", "amanatto", "water_jug", "sake_gourd", "candy_jar",
                 "fang_whetstone", "denreishinki", "gigai_charm", "soul_glove", "menos_cloak"):
        sprite_item(name)


def reishi_lamp():
    st, gl, cr = "#stone", "#glass", "#crystal"
    block_model("reishi_lamp", {
        "parent": "minecraft:block/block", "ambientocclusion": False,
        "textures": {"particle": f"{NS}:block/reishi_lamp_glass", "stone": f"{NS}:block/reishi_lamp_stone",
                     "glass": f"{NS}:block/reishi_lamp_glass", "crystal": f"{NS}:block/reishi_lamp_crystal"},
        "elements": [
            box((3, 0, 3), (13, 2, 13), st, cull=["down"]),
            box((6, 2, 6), (10, 11, 10), cr, faces="nsew"),
            box((4, 2, 4), (12, 12, 12), gl, uvs={"north": [4, 4, 12, 14], "south": [4, 4, 12, 14], "east": [4, 4, 12, 14],
                                                   "west": [4, 4, 12, 14]}, faces="nsew"),
            box((3, 12, 3), (13, 14, 13), st),
            box((7, 14, 7), (9, 15, 9), cr),
        ]})
    blockstate("reishi_lamp", {"variants": {"": {"model": f"{NS}:block/reishi_lamp"}}})
    sprite_item("reishi_lamp")


def hollow_bait():
    block_model("hollow_bait", {
        "parent": "minecraft:block/block", "ambientocclusion": False,
        "textures": {"particle": f"{NS}:block/hollow_bait_flesh", "bone": f"{NS}:block/hollow_bait_bone",
                     "flesh": f"{NS}:block/hollow_bait_flesh"},
        "elements": [
            box((4, 0, 4), (12, 2, 12), "#bone", cull=["down"]),
            box((5, 2, 5), (11, 4, 11), "#flesh"),
            box((6, 4, 6), (10, 5, 9), "#flesh"),
            box((9, 2, 4), (11, 6, 6), "#bone"),
        ]})
    blockstate("hollow_bait", {"variants": {"": {"model": f"{NS}:block/hollow_bait"}}})
    sprite_item("hollow_bait")


def tatami():
    block_model("tatami", {"parent": "minecraft:block/carpet", "textures": {"wool": f"{NS}:block/tatami"}})
    blockstate("tatami", {"variants": {"": {"model": f"{NS}:block/tatami"}}})
    item_def("tatami", plain(f"{NS}:block/tatami"))


def paper_lantern():
    tex = {"particle": f"{NS}:block/paper_lantern_paper", "paper": f"{NS}:block/paper_lantern_paper",
           "cap": f"{NS}:block/paper_lantern_cap"}
    paper_uv = {f: [4, 2, 12, 13] for f in ("north", "south", "east", "west")}
    block_model("paper_lantern", {
        "parent": "minecraft:block/block", "ambientocclusion": False, "textures": tex,
        "elements": [
            box((5, 0, 5), (11, 1, 11), "#cap", cull=["down"]),
            box((4, 1, 4), (12, 12, 12), {"north": "#paper", "south": "#paper", "east": "#paper", "west": "#paper",
                                          "up": "#cap", "down": "#cap"}, uvs=paper_uv),
            box((5, 12, 5), (11, 13, 11), "#cap"),
            box((7, 13, 7), (9, 14, 9), "#cap"),
        ]})
    paper_uv_h = {f: [4, 2, 12, 12] for f in ("north", "south", "east", "west")}
    block_model("paper_lantern_hanging", {
        "parent": "minecraft:block/block", "ambientocclusion": False, "textures": tex,
        "elements": [
            box((5, 3, 5), (11, 4, 11), "#cap"),
            box((4, 4, 4), (12, 14, 12), {"north": "#paper", "south": "#paper", "east": "#paper", "west": "#paper",
                                          "up": "#cap", "down": "#cap"}, uvs=paper_uv_h),
            box((5, 14, 5), (11, 15, 11), "#cap"),
            box((7, 15, 7), (9, 16, 9), "#cap", cull=["up"]),
        ]})
    blockstate("paper_lantern", {"variants": {"hanging=false": {"model": f"{NS}:block/paper_lantern"},
                                              "hanging=true": {"model": f"{NS}:block/paper_lantern_hanging"}}})
    sprite_item("paper_lantern")


def division_banner():
    wood = "#wood"
    cloth_front = [1, 2, 15, 15]
    cloth_back = [15, 2, 1, 15]
    block_model("division_banner_template", {
        "parent": "minecraft:block/block", "ambientocclusion": False,
        "textures": {"particle": "#cloth", "wood": f"{NS}:block/division_banner_wood"},
        "elements": [
            box((0, 0, 7), (1, 16, 9), wood, cull=["down"]),
            box((15, 0, 7), (16, 16, 9), wood, cull=["down"]),
            box((1, 14, 7.5), (15, 16, 8.5), wood),
            box((1, 1, 7.75), (15, 14, 8.25), "#cloth", uvs={"north": cloth_front, "south": cloth_back,
                                                             "east": [1, 2, 1.5, 15], "west": [1, 2, 1.5, 15],
                                                             "down": [1, 14, 15, 14.5]}, faces="nsewd"),
        ]})
    variants = {}
    cases = []
    for n in range(1, 14):
        block_model(f"division_banner_{n}", {"parent": f"{NS}:block/division_banner_template",
                                             "textures": {"cloth": f"{NS}:block/division_banner_{n}"}})
        for f, y in FACINGS.items():
            v = {"model": f"{NS}:block/division_banner_{n}"}
            if y:
                v["y"] = y
            variants[f"division={n},facing={f}"] = v
        cases.append({"when": str(n), "model": plain(f"{NS}:block/division_banner_{n}")})
    blockstate("division_banner", {"variants": variants})
    item_def("division_banner", {"type": "minecraft:select", "property": "minecraft:block_state", "block_state_property": "division",
                                 "cases": cases, "fallback": plain(f"{NS}:block/division_banner_1")})


def zanpakuto_stand():
    w = "#wood"
    block_model("zanpakuto_stand", {
        "parent": "minecraft:block/block",
        "textures": {"particle": f"{NS}:block/zanpakuto_stand", "wood": f"{NS}:block/zanpakuto_stand"},
        "elements": [
            box((1, 0, 5), (15, 1, 11), w, cull=["down"]),
            box((2, 1, 6), (4, 10, 10), w), box((12, 1, 6), (14, 10, 10), w),
            box((2, 10, 6), (4, 11, 7), w), box((2, 10, 9), (4, 11, 10), w),
            box((12, 10, 6), (14, 11, 7), w), box((12, 10, 9), (14, 11, 10), w),
        ]})
    block_model("zanpakuto_stand_wall", {
        "parent": "minecraft:block/block",
        "textures": {"particle": f"{NS}:block/zanpakuto_stand", "wood": f"{NS}:block/zanpakuto_stand"},
        "elements": [
            box((1, 4, 15), (15, 10, 16), w, cull=["south"]),
            box((2, 5, 12), (4, 7, 15), w), box((12, 5, 12), (14, 7, 15), w),
            box((2, 5, 11), (4, 8, 12), w), box((12, 5, 11), (14, 8, 12), w),
        ]})
    variants = {}
    for f, y in FACINGS.items():
        for wall in (False, True):
            v = {"model": f"{NS}:block/zanpakuto_stand" + ("_wall" if wall else "")}
            if y:
                v["y"] = y
            variants[f"facing={f},wall={'true' if wall else 'false'}"] = v
    blockstate("zanpakuto_stand", {"variants": variants})
    item_def("zanpakuto_stand", plain(f"{NS}:block/zanpakuto_stand"))


def kon_plush():
    t = "#plush"
    face = {"north": [0, 0, 8, 7]}
    fur = [8, 0, 14, 6]
    block_model("kon_plush", {
        "parent": "minecraft:block/block", "ambientocclusion": False,
        "textures": {"particle": f"{NS}:block/kon_plush", "plush": f"{NS}:block/kon_plush"},
        "elements": [
            # body: belly patch in front
            box((5, 0, 6), (11, 6, 10), t, uvs={"north": [0, 8, 6, 14], "south": fur, "east": [8, 0, 12, 6],
                                                "west": [8, 0, 12, 6], "up": [8, 0, 14, 4], "down": [8, 0, 14, 4]}),
            # head: the face in front, fur round the back
            box((4, 6, 5), (12, 13, 10), t, uvs={"north": face["north"], "south": [8, 0, 16, 7], "east": [8, 0, 13, 7],
                                                 "west": [8, 0, 13, 7], "up": [8, 8, 16, 13], "down": [8, 0, 16, 5]}),
            # ears (darker inner)
            box((4, 13, 7), (6, 15, 9), t, uvs={f: [8, 8, 10, 10] for f in ("north", "south", "east", "west", "up", "down")}),
            box((10, 13, 7), (12, 15, 9), t, uvs={f: [8, 8, 10, 10] for f in ("north", "south", "east", "west", "up", "down")}),
            # arms
            box((3, 2, 7), (5, 5, 9), t, uvs={f: [6, 8, 8, 11] for f in ("north", "south", "east", "west", "up", "down")}),
            box((11, 2, 7), (13, 5, 9), t, uvs={f: [6, 8, 8, 11] for f in ("north", "south", "east", "west", "up", "down")}),
            # feet poking forward, paw pads underneath/front
            box((5, 0, 4), (7, 2, 6), t, uvs={"north": [6, 11, 8, 13], "south": [6, 8, 8, 10], "east": [6, 8, 8, 10],
                                              "west": [6, 8, 8, 10], "up": [6, 8, 8, 10], "down": [6, 11, 8, 13]}),
            box((9, 0, 4), (11, 2, 6), t, uvs={"north": [6, 11, 8, 13], "south": [6, 8, 8, 10], "east": [6, 8, 8, 10],
                                               "west": [6, 8, 8, 10], "up": [6, 8, 8, 10], "down": [6, 11, 8, 13]}),
            # tail with a dark tuft
            box((7.5, 1, 10), (8.5, 2, 13), t, uvs={f: [8, 0, 9, 3] for f in ("north", "south", "east", "west", "up", "down")}),
            box((7, 1, 13), (9, 3, 14), t, uvs={f: [10, 8, 12, 10] for f in ("north", "south", "east", "west", "up", "down")}),
        ]})
    blockstate("kon_plush", {"variants": facing_variants(lambda f: f"{NS}:block/kon_plush")})
    sprite_item("kon_plush")


# ------------------------------------------------------------------ more crops and kitchen (sections 11 and 15)

# crop block id -> (texture prefix, stage count, item that plants it)
CROPS = {
    "daikon_crop": ("daikon", 4, "daikon"),
    "azuki_crop": ("azuki", 6, "azuki_beans"),
    "soybean_crop": ("soybean", 6, "soybeans"),
    "healing_herb_crop": ("healing_herb", 4, "healing_herb"),
}
NEW_FOOD_ITEMS = ("persimmon", "dried_persimmon", "tea_leaves", "dried_tea", "green_tea", "daikon", "dried_daikon", "takuan",
                  "azuki_beans", "soybeans", "tofu", "miso_soup", "anko", "mochi", "daifuku", "bento_box", "bento",
                  "healing_herb", "bandage", "healing_salve", "antidote", "kaido_field_kit", "squad_four_satchel", "drying_rack",
                  "moon_salve", "lunar_tea")


def crops():
    """Every stage is its own block state with its own texture (no reuse)."""
    for block, (tex, stages, _seed) in CROPS.items():
        for n in range(stages):
            block_model(f"{block}_stage{n}", {"parent": "minecraft:block/crop", "textures": {"crop": f"{NS}:block/{tex}_stage{n}"}})
        blockstate(block, {"variants": {f"age={n}": {"model": f"{NS}:block/{block}_stage{n}"} for n in range(stages)}})
    for n in range(4):
        block_model(f"tea_bush_stage{n}", {"parent": "minecraft:block/cross", "textures": {"cross": f"{NS}:block/tea_bush_stage{n}"}})
    blockstate("tea_bush", {"variants": {f"age={n}": {"model": f"{NS}:block/tea_bush_stage{n}"} for n in range(4)}})
    for name in NEW_FOOD_ITEMS:
        sprite_item(name)


def persimmon_tree():
    block_model("persimmon_sapling", {"parent": "minecraft:block/cross", "textures": {"cross": f"{NS}:block/persimmon_sapling"}})
    blockstate("persimmon_sapling", {"variants": {f"stage={s}": {"model": f"{NS}:block/persimmon_sapling"} for s in (0, 1)}})
    item_model("persimmon_sapling", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:block/persimmon_sapling"}})
    item_def("persimmon_sapling", plain(f"{NS}:item/persimmon_sapling"))
    for n in range(4):
        block_model(f"persimmon_leaves_stage{n}", {"parent": "minecraft:block/cube_all",
                                                   "textures": {"all": f"{NS}:block/persimmon_leaves_stage{n}"}})
    blockstate("persimmon_leaves", {"variants": {f"fruit={n}": {"model": f"{NS}:block/persimmon_leaves_stage{n}"} for n in range(4)}})
    item_def("persimmon_leaves", plain(f"{NS}:block/persimmon_leaves_stage3"))
    # 26.3 keeps configured features under worldgen/feature (Registries.FEATURE); grown by PersimmonTree.GROWER.
    write(os.path.join(DATA, "worldgen", "feature", "persimmon_tree.json"), {
        "type": "minecraft:tree",
        "below_trunk_provider": "minecraft:soil_beneath_tree",
        "decorators": [],
        "foliage_placer": {"type": "minecraft:blob_foliage_placer", "height": 3, "offset": 0, "radius": 2},
        "foliage_provider": {"id": f"{NS}:persimmon_leaves",
                             "properties": {"distance": "7", "fruit": "0", "persistent": "false", "waterlogged": "false"}},
        "ignore_vines": True,
        "minimum_size": {"type": "minecraft:two_layers_feature_size"},
        "trunk_placer": {"type": "minecraft:straight_trunk_placer", "base_height": 4, "height_rand_a": 1, "height_rand_b": 0},
        "trunk_provider": {"id": "minecraft:oak_log", "properties": {"axis": "y"}},
    })


def drying_rack():
    w, r = "#wood", "#rope"
    block_model("drying_rack", {
        "parent": "minecraft:block/block", "ambientocclusion": False,
        "textures": {"particle": f"{NS}:block/drying_rack_wood", "wood": f"{NS}:block/drying_rack_wood",
                     "rope": f"{NS}:block/drying_rack_rope"},
        "elements": [
            # feet
            box((0, 0, 4), (2, 1, 12), w, cull=["down"]),
            box((14, 0, 4), (16, 1, 12), w, cull=["down"]),
            # posts
            box((0, 1, 7), (2, 16, 9), w),
            box((14, 1, 7), (16, 16, 9), w),
            # cross bars
            box((2, 13, 7), (14, 15, 9), w),
            box((2, 4, 7.5), (14, 5, 8.5), w),
            # four hanging cords
            box((3, 10, 7.75), (4, 13, 8.25), r, faces="nsew"),
            box((6, 10, 7.75), (7, 13, 8.25), r, faces="nsew"),
            box((9, 10, 7.75), (10, 13, 8.25), r, faces="nsew"),
            box((12, 10, 7.75), (13, 13, 8.25), r, faces="nsew"),
        ]})
    blockstate("drying_rack", {"variants": facing_variants(lambda f: f"{NS}:block/drying_rack")})


# ------------------------------------------------------------------ loot tables

def drops_self(name, extra_modifier=None):
    entry = {"type": "minecraft:item", "name": f"{NS}:{name}"}
    if extra_modifier:
        entry["modifier"] = extra_modifier
    write(os.path.join(DATA, "loot_table", "blocks", name + ".json"), {
        "type": "minecraft:block",
        "pools": [{"condition": {"type": "minecraft:survives_explosion"}, "entries": [entry], "rolls": 1}],
        "random_sequence": f"{NS}:blocks/{name}"})


def loot():
    for name in ("reishi_lamp", "hollow_bait", "tatami", "paper_lantern", "zanpakuto_stand", "kon_plush"):
        drops_self(name)
    drops_self("division_banner", [{"type": "minecraft:copy_state", "block": f"{NS}:division_banner", "properties": ["division"]}])
    ripe = {"type": "minecraft:match_block", "blocks": f"{NS}:rice_crop", "state": {"age": "7"}}
    write(os.path.join(DATA, "loot_table", "blocks", "rice_crop.json"), {
        "type": "minecraft:block",
        "modifier": {"type": "minecraft:explosion_decay"},
        "pools": [
            {"entries": [{"type": "minecraft:item", "name": f"{NS}:rice"}], "rolls": 1},
            {"condition": ripe, "entries": [{
                "type": "minecraft:item", "name": f"{NS}:rice",
                "modifier": {"type": "minecraft:apply_bonus", "enchantment": "minecraft:fortune",
                             "formula": "minecraft:binomial_with_bonus_count", "parameters": {"extra": 3, "probability": 0.5714286}}}],
             "rolls": 1},
        ],
        "random_sequence": f"{NS}:blocks/rice_crop"})


def count(lo, hi):
    return {"type": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": lo, "max": hi}}


def crop_loot(block, seed, max_age, ripe_min, ripe_max):
    """Unripe: the seed back. Ripe: ripe_min..ripe_max of the crop item (which is also its seed)."""
    ripe = {"type": "minecraft:match_block", "blocks": f"{NS}:{block}", "state": {"age": str(max_age)}}
    write(os.path.join(DATA, "loot_table", "blocks", block + ".json"), {
        "type": "minecraft:block",
        "modifier": {"type": "minecraft:explosion_decay"},
        "pools": [{"entries": [{"type": "minecraft:alternatives", "children": [
            {"type": "minecraft:item", "name": f"{NS}:{seed}", "condition": ripe, "modifier": count(ripe_min, ripe_max)},
            {"type": "minecraft:item", "name": f"{NS}:{seed}"},
        ]}], "rolls": 1}],
        "random_sequence": f"{NS}:blocks/{block}"})


def crop_loots():
    # Daikon: 1 + 0..2 (the daikon itself plants). Beans: 2..4. Herb: 2..3.
    crop_loot("daikon_crop", "daikon", 3, 1, 3)
    crop_loot("azuki_crop", "azuki_beans", 5, 2, 4)
    crop_loot("soybean_crop", "soybeans", 5, 2, 4)
    crop_loot("healing_herb_crop", "healing_herb", 3, 2, 3)
    write(os.path.join(DATA, "loot_table", "blocks", "tea_bush.json"), {
        "type": "minecraft:block",
        "modifier": {"type": "minecraft:explosion_decay"},
        "pools": [{"entries": [{"type": "minecraft:item", "name": f"{NS}:tea_leaves"}], "rolls": 1}],
        "random_sequence": f"{NS}:blocks/tea_bush"})
    drops_self("persimmon_sapling")
    drops_self("drying_rack")
    shear_or_silk = {"type": "minecraft:any_of", "terms": ["minecraft:tool/can_shear", "minecraft:tool/can_silk_touch"]}
    write(os.path.join(DATA, "loot_table", "blocks", "persimmon_leaves.json"), {
        "type": "minecraft:block",
        "pools": [
            {"entries": [{"type": "minecraft:alternatives", "children": [
                {"type": "minecraft:item", "condition": shear_or_silk, "name": f"{NS}:persimmon_leaves"},
                {"type": "minecraft:item", "name": f"{NS}:persimmon_sapling", "condition": {"type": "minecraft:all_of", "terms": [
                    {"type": "minecraft:survives_explosion"},
                    {"type": "minecraft:table_bonus", "enchantment": "minecraft:fortune",
                     "chances": [0.05, 0.0625, 0.083333336, 0.1]}]}},
            ]}], "rolls": 1},
            {"condition": {"type": "minecraft:inverted", "term": shear_or_silk},
             "entries": [{"type": "minecraft:item", "name": "minecraft:stick",
                          "condition": {"type": "minecraft:table_bonus", "enchantment": "minecraft:fortune",
                                        "chances": [0.02, 0.022222223, 0.025, 0.033333335, 0.1]},
                          "modifier": [count(1, 2), {"type": "minecraft:explosion_decay"}]}],
             "rolls": 1},
            # ripe leaves broken: the fruit falls too
            {"condition": {"type": "minecraft:match_block", "blocks": f"{NS}:persimmon_leaves", "state": {"fruit": "3"}},
             "entries": [{"type": "minecraft:item", "name": f"{NS}:persimmon",
                          "modifier": [count(1, 2), {"type": "minecraft:explosion_decay"}]}],
             "rolls": 1},
        ],
        "random_sequence": f"{NS}:blocks/persimmon_leaves"})


# ------------------------------------------------------------------ recipes

def recipe(name, obj):
    write(os.path.join(DATA, "recipe", name + ".json"), obj)


def shapeless(name, ingredients, count=1, category="misc"):
    result = {"id": f"{NS}:{name}"}
    if count > 1:
        result["count"] = count
    recipe(name, {"type": "minecraft:crafting_shapeless", "category": category, "ingredients": ingredients, "result": result})


def shaped(name, pattern, key, count=1, category="misc"):
    result = {"id": f"{NS}:{name}"}
    if count > 1:
        result["count"] = count
    recipe(name, {"type": "minecraft:crafting_shaped", "category": category, "key": key, "pattern": pattern, "result": result})


def recipes():
    for kind, time, suffix in (("smelting", 200, ""), ("smoking", 100, "_from_smoking"), ("campfire_cooking", 600, "_from_campfire_cooking")):
        recipe("cooked_rice" + suffix, {"type": f"minecraft:{kind}", "category": "food", "cookingtime": time, "experience": 0.35,
                                        "ingredient": f"{NS}:rice", "result": {"id": f"{NS}:cooked_rice"}})
    shapeless("onigiri", [f"{NS}:cooked_rice", f"{NS}:cooked_rice", "minecraft:dried_kelp"])
    shapeless("taiyaki", ["minecraft:wheat", "minecraft:sugar", "minecraft:cod"])
    shapeless("dango", [f"{NS}:cooked_rice", f"{NS}:cooked_rice", f"{NS}:cooked_rice", "minecraft:sugar", "minecraft:stick"])
    shapeless("ohagi", [f"{NS}:cooked_rice", "minecraft:sweet_berries"])
    shapeless("amanatto", ["minecraft:sugar", "minecraft:cocoa_beans"], count=2)
    shapeless("hollow_bait", [f"{NS}:hollow_fragment", "minecraft:rotten_flesh"], category="misc")
    shapeless("fang_whetstone", [f"{NS}:adjuchas_fang", "minecraft:stone"], category="equipment")
    shaped("reishi_lamp", [" G ", "GRG", " G "], {"G": "minecraft:glass", "R": f"{NS}:reishi_crystal"})
    shapeless("denreishinki", ["minecraft:iron_ingot", "minecraft:iron_ingot", "minecraft:redstone", f"{NS}:reishi_crystal"],
              category="equipment")
    shapeless("soul_glove", ["minecraft:leather", f"{NS}:reishi_dust"], category="equipment")
    shaped("menos_cloak", ["MWM", "MMM"], {"M": f"{NS}:menos_shard", "W": "minecraft:black_wool"}, category="equipment")
    shapeless("tatami", ["minecraft:wheat", "minecraft:wheat", "minecraft:wheat", "minecraft:green_dye"], count=3, category="building")
    shapeless("paper_lantern", [f"{NS}:spirit_paper", "minecraft:torch"], category="building")
    shapeless("division_banner", ["#minecraft:banners", f"{NS}:spirit_paper"], category="building")
    shaped("zanpakuto_stand", ["S S", "PSP"], {"S": "minecraft:stick", "P": "#minecraft:planks"}, category="building")


def kitchen_recipes():
    """Section 11 kitchen and section 15 medicine. Buckets and the honey bottle come back by their own crafting
    remainder (vanilla); the Water Jug comes back one charge emptier (FlaskItem.getCraftingRemainder)."""
    for kind, time, suffix in (("smelting", 200, ""), ("smoking", 100, "_from_smoking"), ("campfire_cooking", 600, "_from_campfire_cooking")):
        recipe("dried_tea" + suffix, {"type": f"minecraft:{kind}", "category": "food", "cookingtime": time, "experience": 0.2,
                                      "ingredient": f"{NS}:tea_leaves", "result": {"id": f"{NS}:dried_tea"}})
    water_bottle = {"neoforge:ingredient_type": "neoforge:components", "items": "minecraft:potion",
                    "components": {"minecraft:potion_contents": {"potion": "minecraft:water"}}}
    shapeless("green_tea", [f"{NS}:dried_tea", water_bottle], category="misc")
    recipe("green_tea_from_water_jug", {"type": "minecraft:crafting_shapeless", "category": "misc",
                                        "ingredients": [f"{NS}:dried_tea", f"{NS}:water_jug"], "result": {"id": f"{NS}:green_tea"}})
    shapeless("tofu", [f"{NS}:soybeans", f"{NS}:soybeans", f"{NS}:soybeans", "minecraft:water_bucket"], category="misc")
    shapeless("miso_soup", [f"{NS}:tofu", f"{NS}:soybeans", "minecraft:kelp", "minecraft:bowl"], category="misc")
    shapeless("anko", [f"{NS}:azuki_beans", f"{NS}:azuki_beans", "minecraft:sugar"], category="misc")
    shapeless("mochi", [f"{NS}:cooked_rice", f"{NS}:cooked_rice"], category="misc")
    shapeless("daifuku", [f"{NS}:mochi", f"{NS}:anko"], category="misc")
    shapeless("takuan", [f"{NS}:dried_daikon", "minecraft:sugar"], category="misc")
    shaped("bento_box", [" P ", "WWW"], {"P": "minecraft:paper", "W": "#minecraft:planks"})
    shapeless("bento", [f"{NS}:onigiri", f"{NS}:takuan", f"{NS}:tofu", f"{NS}:dried_persimmon", f"{NS}:bento_box"], category="misc")
    shaped("drying_rack", ["SSS", "T T"], {"S": "minecraft:stick", "T": "minecraft:string"}, category="building")
    # anko variants: one more than the plain recipe
    recipe("taiyaki_from_anko", {"type": "minecraft:crafting_shapeless", "category": "misc",
                                 "ingredients": ["minecraft:wheat", f"{NS}:anko", "minecraft:cod"],
                                 "result": {"id": f"{NS}:taiyaki", "count": 2}})
    recipe("ohagi_from_anko", {"type": "minecraft:crafting_shapeless", "category": "misc",
                               "ingredients": [f"{NS}:cooked_rice", f"{NS}:anko"], "result": {"id": f"{NS}:ohagi", "count": 2}})
    recipe("amanatto_from_anko", {"type": "minecraft:crafting_shapeless", "category": "misc",
                                  "ingredients": [f"{NS}:anko", "minecraft:cocoa_beans"], "result": {"id": f"{NS}:amanatto", "count": 3}})
    # medicine
    shapeless("bandage", [f"{NS}:spirit_thread", f"{NS}:spirit_thread"], count=3, category="equipment")
    recipe("bandage_from_wool", {"type": "minecraft:crafting_shapeless", "category": "equipment",
                                 "ingredients": ["#minecraft:wool", "#minecraft:wool", "#minecraft:wool", "minecraft:paper"],
                                 "result": {"id": f"{NS}:bandage", "count": 3}})
    shapeless("healing_salve", [f"{NS}:healing_herb", f"{NS}:healing_herb", "minecraft:honey_bottle"], category="equipment")
    shapeless("antidote", [f"{NS}:healing_herb", "minecraft:milk_bucket", "minecraft:glass_bottle"], count=3, category="equipment")
    shapeless("kaido_field_kit", [f"{NS}:bandage", f"{NS}:bandage", f"{NS}:healing_salve", f"{NS}:antidote", "minecraft:leather"],
              category="equipment")
    shaped("squad_four_satchel", ["LTL", "LHL"], {"L": "minecraft:leather", "T": f"{NS}:spirit_thread", "H": f"{NS}:healing_herb"},
           category="equipment")


def registered(*ids):
    """neoforge:registered conditions for recipes that use another lane's items."""
    return [{"type": "neoforge:registered", "value": i} for i in ids]


def moon_lily_recipes():
    """Section 21.1: Moon Lily medicine and tea (moon_lily is a World lane item), and Hollow Bait from Grand Fisher's lure
    (Entity lane relic). The lure is not used up: GoodsEvents.onItemCrafted puts it back."""
    lily = f"{NS}:moon_lily"
    water_bottle = {"neoforge:ingredient_type": "neoforge:components", "items": "minecraft:potion",
                    "components": {"minecraft:potion_contents": {"potion": "minecraft:water"}}}
    recipe("moon_salve", {"type": "minecraft:crafting_shapeless", "category": "equipment",
                          "ingredients": [lily, lily, f"{NS}:healing_salve"], "result": {"id": f"{NS}:moon_salve"},
                          "neoforge:conditions": registered(lily)})
    recipe("lunar_tea", {"type": "minecraft:crafting_shapeless", "category": "misc",
                         "ingredients": [lily, f"{NS}:dried_tea", water_bottle], "result": {"id": f"{NS}:lunar_tea"},
                         "neoforge:conditions": registered(lily)})
    recipe("lunar_tea_from_water_jug", {"type": "minecraft:crafting_shapeless", "category": "misc",
                                        "ingredients": [lily, f"{NS}:dried_tea", f"{NS}:water_jug"], "result": {"id": f"{NS}:lunar_tea"},
                                        "neoforge:conditions": registered(lily)})
    recipe("hollow_bait_from_lure", {"type": "minecraft:crafting_shapeless", "category": "misc",
                                     "ingredients": [f"{NS}:grand_fisher_lure", f"{NS}:hollow_fragment", "minecraft:rotten_flesh"],
                                     "result": {"id": f"{NS}:hollow_bait", "count": 4},
                                     "neoforge:conditions": registered(f"{NS}:grand_fisher_lure")})


# ------------------------------------------------------------------ equipment and tags

def equipment():
    write(os.path.join(ASSETS, "equipment", "menos_cloak.json"), {"layers": {"humanoid": [{"texture": f"{NS}:menos_cloak"}]}})


def add_to_tag(path, values):
    """Adds values to a tag file (kept in order, no duplicates); creates it if missing."""
    full = os.path.join(RES, "data", *path)
    data = {"values": []}
    if os.path.exists(full):
        with open(full, encoding="utf-8") as f:
            data = json.load(f)
    changed = not os.path.exists(full)
    for v in values:
        if v not in data["values"]:
            data["values"].append(v)
            changed = True
    if changed:
        write(full, data)


def tags():
    add_to_tag(("bleachmod", "tags", "item", "charms.json"), [f"{NS}:gigai_charm"])
    farm = [f"{NS}:rice_crop"] + [f"{NS}:{c}" for c in CROPS]
    add_to_tag(("minecraft", "tags", "block", "crops.json"), farm)
    add_to_tag(("minecraft", "tags", "block", "maintains_farmland.json"), farm)
    add_to_tag(("minecraft", "tags", "block", "leaves.json"), [f"{NS}:persimmon_leaves"])
    add_to_tag(("minecraft", "tags", "item", "leaves.json"), [f"{NS}:persimmon_leaves"])
    add_to_tag(("minecraft", "tags", "block", "saplings.json"), [f"{NS}:persimmon_sapling"])
    add_to_tag(("minecraft", "tags", "item", "saplings.json"), [f"{NS}:persimmon_sapling"])
    add_to_tag(("minecraft", "tags", "block", "mineable", "hoe.json"), [f"{NS}:persimmon_leaves"])
    add_to_tag(("minecraft", "tags", "block", "mineable", "axe.json"), [f"{NS}:drying_rack"])
    # Mob effects the medicine clears (MedicineItem). Other lanes add bleeding / Acidwire / decay effects here.
    add_to_tag(("bleachmod", "tags", "mob_effect", "cured_by_bandage.json"), ["minecraft:wither"])
    add_to_tag(("bleachmod", "tags", "mob_effect", "cured_by_antidote.json"),
               ["minecraft:poison", "minecraft:wither", "minecraft:slowness", "minecraft:nausea"])


def main():
    rice()
    reishi_lamp()
    hollow_bait()
    tatami()
    paper_lantern()
    division_banner()
    zanpakuto_stand()
    kon_plush()
    crops()
    persimmon_tree()
    drying_rack()
    loot()
    crop_loots()
    recipes()
    kitchen_recipes()
    moon_lily_recipes()
    equipment()
    tags()
    print("goods data written")


if __name__ == "__main__":
    main()
