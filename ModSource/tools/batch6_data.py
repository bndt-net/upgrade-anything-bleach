"""Writes the JSON files of batch 6 (Design/Expansion.md section 23) for the Goods and Combat lanes: the tea set
(iron kettle, teapot, cups, leaves, cups of tea), the Hollow bait variants, the soul silver Sewing Kit, the Caja
Negacion, and the soul silver uses in Combat recipes: blockstates, block and item models, item definitions, block
loot tables, recipes, tags and lang entries (merged into tools/lang/goods.json and tools/lang/combat.json).

    python ModSource/tools/batch6_data.py

The ores, their blocks and their worldgen are the World lane's: tools/world_data.py (ores()). Textures:
tools/textures/batch6.py. Re-runnable: files are rewritten, shared tags and lang fragments are merged.
Block models are drawn for a block facing north; the blockstates turn them.
"""
import json
import os

from goods_data import (ASSETS, DATA, NS, FACINGS, write, blockstate, block_model, item_def, plain, sprite_item, box,
                        drops_self, recipe, shapeless, shaped, registered, add_to_tag)

TOOLS = os.path.dirname(os.path.abspath(__file__))
LANG_DIR = os.path.join(TOOLS, "lang")

BLENDS = ["green", "hojicha", "kakinoha", "lunar", "medicinal"]
CUPS = {"green": "cup_of_green_tea", "hojicha": "cup_of_hojicha", "kakinoha": "cup_of_kakinoha_tea",
        "lunar": "cup_of_lunar_tea", "medicinal": "cup_of_medicinal_tea"}
# Keyed bait: kind -> scent (vanilla item) that keys it besides the kind's mask trophy.
KEYS = {"fishbone_d": "minecraft:cod", "hexapodus": "minecraft:spider_eye", "acidwire": "minecraft:fermented_spider_eye",
        "shrieker": "minecraft:phantom_membrane", "grand_fisher": "minecraft:fishing_rod"}


def variants(props, model_for):
    """Blockstate variants over every combination of the named properties (dict name -> values)."""
    keys = list(props)
    out = {}

    def rec(i, chosen):
        if i == len(keys):
            v = model_for(chosen)
            out[",".join(f"{k}={chosen[k]}" for k in keys)] = v
            return
        for val in props[keys[i]]:
            rec(i + 1, {**chosen, keys[i]: val})
    rec(0, {})
    return out


def turned(model, facing):
    v = {"model": model}
    if FACINGS[facing]:
        v["y"] = FACINGS[facing]
    return v


# ------------------------------------------------------------------ tea set

def kettle_model(boiling):
    b, i = "#body", "#iron"
    lift = 0.5 if boiling else 0.0
    return {
        "parent": "minecraft:block/block", "ambientocclusion": False,
        "textures": {"particle": f"{NS}:block/iron_kettle_body", "body": f"{NS}:block/iron_kettle_body",
                     "iron": f"{NS}:block/iron_kettle_iron"},
        "elements": [
            box((5, 0, 5), (11, 1, 11), i, cull=["down"]),                      # foot ring
            box((4, 1, 4), (12, 6, 12), b),                                       # round body (hail pattern)
            box((5, 6, 5), (11, 7, 11), i),                                       # shoulder
            box((6, 7 + lift, 6), (10, 8 + lift, 10), i),                         # lid
            box((7.5, 8 + lift, 7.5), (8.5, 9 + lift, 8.5), b),                   # knob
            box((7, 2.5, 2), (9, 4.5, 4), i),                                     # spout root
            box((7.25, 4, 1), (8.75, 6, 2.5), i),                                 # spout tip, up-turned
            box((4.5, 6, 7.5), (5.5, 11, 8.5), i),                                # bail handle posts
            box((10.5, 6, 7.5), (11.5, 11, 8.5), i),
            box((5.5, 10, 7.5), (10.5, 11, 8.5), i),                              # bail handle grip
        ]}


def teapot_model(brewing):
    c, l = "#clay", "#leaf"
    lift = 0.5 if brewing else 0.0
    elements = [
        box((4.5, 0, 4.5), (11.5, 5, 11.5), c, cull=["down"]),                    # body
        box((5, 5, 5), (11, 6, 11), c),                                           # shoulder
        box((5.5, 6 + lift, 5.5), (10.5, 6.5 + lift, 10.5), c),                   # lid
        box((7.5, 6.5 + lift, 7.5), (8.5, 7.5 + lift, 8.5), c),                   # knob
        box((7, 1.5, 2.5), (9, 3.5, 4.5), c),                                     # spout
        box((7.25, 2.5, 1.5), (8.75, 4.5, 2.5), c),
        box((11.5, 2.5, 7), (14.5, 4, 9), c),                                     # side handle (kyusu)
    ]
    if brewing:
        elements.append(box((6, 6, 6), (10, 6.5, 10), l, faces="nsewu"))          # leaves showing under the lifted lid
    return {"parent": "minecraft:block/block", "ambientocclusion": False,
            "textures": {"particle": f"{NS}:block/teapot_clay", "clay": f"{NS}:block/teapot_clay",
                         "leaf": f"{NS}:block/teapot_leaf"},
            "elements": elements}


def cup_model():
    g, n = "#glaze", "#inside"
    return {"parent": "minecraft:block/block", "ambientocclusion": False,
            "textures": {"particle": f"{NS}:block/tea_cup", "glaze": f"{NS}:block/tea_cup", "inside": f"{NS}:block/tea_cup_inside"},
            "elements": [
                box((6.5, 0, 6.5), (9.5, 0.5, 9.5), g, cull=["down"]),           # foot
                box((6, 0.5, 6), (10, 1, 10), g),                                  # bottom
                box((6, 1, 6), (10, 4, 6.5), {"north": g, "south": n, "east": g, "west": g, "up": g, "down": g}),
                box((6, 1, 9.5), (10, 4, 10), {"north": n, "south": g, "east": g, "west": g, "up": g, "down": g}),
                box((6, 1, 6.5), (6.5, 4, 9.5), {"north": g, "south": g, "east": n, "west": g, "up": g, "down": g}),
                box((9.5, 1, 6.5), (10, 4, 9.5), {"north": g, "south": g, "east": g, "west": n, "up": g, "down": g}),
                box((6.5, 0.9, 6.5), (9.5, 1, 9.5), n, faces="u"),                # inner floor
            ]}


def tea_set():
    block_model("iron_kettle", kettle_model(False))
    block_model("iron_kettle_boiling", kettle_model(True))
    blockstate("iron_kettle", {"variants": variants(
        {"boiling": ["false", "true"], "facing": list(FACINGS), "water": [str(w) for w in range(5)]},
        lambda c: turned(f"{NS}:block/iron_kettle" + ("_boiling" if c["boiling"] == "true" else ""), c["facing"]))})
    block_model("teapot", teapot_model(False))
    block_model("teapot_brewing", teapot_model(True))
    blockstate("teapot", {"variants": variants(
        {"brew": ["empty", "water", "steeping", "ready", "stewed"], "facing": list(FACINGS), "servings": [str(s) for s in range(5)]},
        lambda c: turned(f"{NS}:block/teapot" + ("_brewing" if c["brew"] in ("steeping", "ready", "stewed") else ""), c["facing"]))})
    block_model("tea_cup", cup_model())
    blockstate("tea_cup", {"variants": {"": {"model": f"{NS}:block/tea_cup"}}})
    for name in ["iron_kettle", "teapot", "tea_cup", "unfired_teapot", "unfired_tea_cup", "roasted_tea", "dried_persimmon_leaves",
                 "lunar_tea_leaves", "dried_healing_herb", "cup_of_bitter_tea"] + list(CUPS.values()):
        sprite_item(name)

    # loot: the kettle keeps its water; teapot and cup drop themselves
    write(os.path.join(DATA, "loot_table", "blocks", "iron_kettle.json"), {
        "type": "minecraft:block",
        "pools": [{"condition": {"type": "minecraft:survives_explosion"}, "rolls": 1, "entries": [{
            "type": "minecraft:item", "name": f"{NS}:iron_kettle",
            "modifier": [{"type": "minecraft:copy_state", "block": f"{NS}:iron_kettle", "properties": ["water"]}]}]}],
        "random_sequence": f"{NS}:blocks/iron_kettle"})
    drops_self("teapot")
    drops_self("tea_cup")

    # recipes
    shaped("iron_kettle", [" N ", "I I", "III"], {"N": "minecraft:iron_nugget", "I": "minecraft:iron_ingot"})
    shaped("unfired_teapot", [" C ", "CCC"], {"C": "minecraft:clay_ball"})
    shaped("unfired_tea_cup", ["C C", " C "], {"C": "minecraft:clay_ball"}, count=2)
    for raw, fired in (("unfired_teapot", "teapot"), ("unfired_tea_cup", "tea_cup")):
        recipe(fired, {"type": "minecraft:smelting", "category": "misc", "cookingtime": 200, "experience": 0.1,
                       "ingredient": f"{NS}:{raw}", "result": {"id": f"{NS}:{fired}"}})
    for kind, time, suffix in (("smoking", 100, "_from_smoking"), ("campfire_cooking", 600, "_from_campfire_cooking")):
        recipe("roasted_tea" + suffix, {"type": f"minecraft:{kind}", "category": "food", "cookingtime": time, "experience": 0.2,
                                        "ingredient": f"{NS}:dried_tea", "result": {"id": f"{NS}:roasted_tea"}})
    lily = f"{NS}:moon_lily"
    recipe("lunar_tea_leaves", {"type": "minecraft:crafting_shapeless", "category": "misc",
                                "ingredients": [lily, f"{NS}:dried_tea"], "result": {"id": f"{NS}:lunar_tea_leaves"},
                                "neoforge:conditions": registered(lily)})

    # tags
    add_to_tag(("minecraft", "tags", "block", "mineable", "pickaxe.json"), [f"{NS}:iron_kettle"])
    add_to_tag(("bleachmod", "tags", "block", "heats_kettle.json"), [
        "minecraft:campfire", "minecraft:soul_campfire", "minecraft:furnace", "minecraft:smoker", "minecraft:blast_furnace",
        "minecraft:fire", "minecraft:soul_fire", "minecraft:lava", "minecraft:magma_block",
        {"id": f"{NS}:soul_forge", "required": False}, {"id": f"{NS}:summoning_brazier", "required": False}])


# ------------------------------------------------------------------ bait variants

def bait_model(name, a, b, kind):
    tex = {"particle": f"{NS}:block/{b}", "a": f"{NS}:block/{a}", "b": f"{NS}:block/{b}"}
    if kind == "gillian":
        # A black hide bundle with a spiked white mask plate on top.
        els = [box((3, 0, 3), (13, 3, 13), "#a", cull=["down"]), box((4, 3, 4), (12, 5, 12), "#a"),
               box((5, 5, 5), (11, 6, 10), "#b"), box((6, 6, 4.5), (7, 8, 5.5), "#b"), box((9, 6, 4.5), (10, 8, 5.5), "#b"),
               box((7.5, 6, 4), (8.5, 9, 5), "#b")]
    elif kind == "adjuchas":
        # Raw red flesh pinned by three curved fangs.
        els = [box((3.5, 0, 3.5), (12.5, 3, 12.5), "#b", cull=["down"]), box((5, 3, 5), (11, 4.5, 11), "#b"),
               box((4, 1, 4), (5.5, 6, 5.5), "#a"), box((10.5, 1, 4.5), (12, 7, 6), "#a"), box((7, 1, 10.5), (8.5, 5.5, 12), "#a")]
    else:
        # Plain bait with a blue reishi paper tag tied on.
        tex["tag"] = f"{NS}:block/keyed_bait_tag"
        els = [box((4, 0, 4), (12, 2, 12), "#a", cull=["down"]), box((5, 2, 5), (11, 4, 11), "#b"), box((6, 4, 6), (10, 5, 9), "#b"),
               box((9, 2, 4), (11, 6, 6), "#a"), box((11, 1, 7), (13.5, 4.5, 7.5), "#tag", faces="nsewud")]
    block_model(name, {"parent": "minecraft:block/block", "ambientocclusion": False, "textures": tex, "elements": els})


def baits():
    bait_model("gillian_bait", "gillian_bait_hide", "gillian_bait_mask", "gillian")
    bait_model("adjuchas_bait", "adjuchas_bait_fang", "adjuchas_bait_flesh", "adjuchas")
    bait_model("keyed_hollow_bait", "hollow_bait_bone", "hollow_bait_flesh", "keyed")
    for name in ("gillian_bait", "adjuchas_bait"):
        blockstate(name, {"variants": {"": {"model": f"{NS}:block/{name}"}}})
        sprite_item(name)
        drops_self(name)
    blockstate("keyed_hollow_bait", {"variants": {f"kind={k}": {"model": f"{NS}:block/keyed_hollow_bait"}
                                                  for k in ["any"] + list(KEYS)}})
    sprite_item("keyed_hollow_bait")
    write(os.path.join(DATA, "loot_table", "blocks", "keyed_hollow_bait.json"), {
        "type": "minecraft:block",
        "pools": [{"condition": {"type": "minecraft:survives_explosion"}, "rolls": 1, "entries": [{
            "type": "minecraft:item", "name": f"{NS}:keyed_hollow_bait",
            "modifier": [{"type": "minecraft:copy_state", "block": f"{NS}:keyed_hollow_bait", "properties": ["kind"]}]}]}],
        "random_sequence": f"{NS}:blocks/keyed_hollow_bait"})

    frag, crystal, dust = f"{NS}:hollow_fragment", f"{NS}:reishi_crystal", f"{NS}:reishi_dust"
    shapeless("gillian_bait", [f"{NS}:hollow_bait", f"{NS}:hollow_bait", frag, frag, frag, frag, crystal])
    shapeless("adjuchas_bait", [f"{NS}:gillian_bait"] + [f"{NS}:menos_shard"] * 4 + [crystal, crystal])
    for kind, scent in KEYS.items():
        result = {"id": f"{NS}:keyed_hollow_bait", "components": {"minecraft:block_state": {"kind": kind}}}
        recipe(f"keyed_hollow_bait_{kind}", {"type": "minecraft:crafting_shapeless", "category": "misc", "group": "keyed_hollow_bait",
                                             "ingredients": [f"{NS}:hollow_bait", dust, scent], "result": result})
        mask = f"{NS}:{kind}_mask"
        recipe(f"keyed_hollow_bait_{kind}_from_mask", {"type": "minecraft:crafting_shapeless", "category": "misc",
                                                       "group": "keyed_hollow_bait", "ingredients": [f"{NS}:hollow_bait", dust, mask],
                                                       "result": result, "neoforge:conditions": registered(mask)})


# ------------------------------------------------------------------ soul silver and Negacion uses (Combat, Goods)

SEWABLE = ["shihakusho_kosode", "shihakusho_hakama", "shihakusho_waraji", "quincy_mantle", "quincy_tunic", "quincy_trousers",
           "captains_haori", "royal_guard_robe", "royal_guard_hakama", "royal_guard_zori", "arrancar_jacket", "arrancar_hakama",
           "tentoken", "academy_kosode", "academy_hakama", "onmitsu_hood", "onmitsu_garb", "onmitsu_leggings", "onmitsu_tabi",
           "kido_hood", "kido_robe", "kido_sash", "menos_cloak"]


def material_uses():
    silver = f"{NS}:soul_silver_ingot"
    sprite_item("sewing_kit")
    shapeless("sewing_kit", [silver, "minecraft:string", "minecraft:string", "minecraft:leather"], category="equipment")
    add_to_tag(("bleachmod", "tags", "item", "sewable.json"), [f"{NS}:{n}" for n in SEWABLE] + [
        "minecraft:leather_helmet", "minecraft:leather_chestplate", "minecraft:leather_leggings", "minecraft:leather_boots"])
    add_to_tag(("bleachmod", "tags", "item", "repairs_quincy_uniform.json"), ["#minecraft:wool", silver])
    # Ginto: the silver tube is soul silver by name; a richer alternative to the iron-nugget recipe.
    shapeless("ginto_from_soul_silver", [silver, "minecraft:glass_bottle", "minecraft:glass_bottle", f"{NS}:reishi_dust"],
              count=4, category="misc")
    fix_result("ginto_from_soul_silver", "ginto")
    shaped("spirit_arrow_quiver_from_soul_silver", ["LRL", "LSL", "R  "],
           {"L": "minecraft:leather", "R": f"{NS}:reishi_crystal", "S": silver}, category="equipment")
    fix_result("spirit_arrow_quiver_from_soul_silver", "spirit_arrow_quiver")
    # Caja Negacion
    sprite_item("caja_negacion")
    shaped("caja_negacion", [" N ", "NMN", " N "], {"N": f"{NS}:negacion_crystal", "M": f"{NS}:menos_shard"}, category="equipment")


def fix_result(name, result):
    """goods_data's shaped/shapeless name the result after the recipe; point it at another item."""
    path = os.path.join(DATA, "recipe", name + ".json")
    with open(path, encoding="utf-8") as f:
        obj = json.load(f)
    obj["result"]["id"] = f"{NS}:{result}"
    write(path, obj)


# ------------------------------------------------------------------ lang

GOODS_LANG = {
    "block.bleachmod.iron_kettle": "Iron Kettle",
    "block.bleachmod.teapot": "Teapot",
    "block.bleachmod.tea_cup": "Tea Cup",
    "item.bleachmod.unfired_teapot": "Unfired Teapot",
    "item.bleachmod.unfired_tea_cup": "Unfired Tea Cup",
    "item.bleachmod.roasted_tea": "Roasted Tea Leaves",
    "item.bleachmod.dried_persimmon_leaves": "Dried Persimmon Leaves",
    "item.bleachmod.lunar_tea_leaves": "Moon Lily Tea Leaves",
    "item.bleachmod.dried_healing_herb": "Dried Healing Herb",
    "item.bleachmod.cup_of_green_tea": "Cup of Sencha",
    "item.bleachmod.cup_of_hojicha": "Cup of Hojicha",
    "item.bleachmod.cup_of_kakinoha_tea": "Cup of Persimmon Leaf Tea",
    "item.bleachmod.cup_of_lunar_tea": "Cup of Moon Lily Tea",
    "item.bleachmod.cup_of_medicinal_tea": "Cup of Medicinal Tea",
    "item.bleachmod.cup_of_bitter_tea": "Cup of Bitter Tea",
    "tea_blend.bleachmod.green": "Sencha",
    "tea_blend.bleachmod.hojicha": "Hojicha",
    "tea_blend.bleachmod.kakinoha": "Persimmon Leaf",
    "tea_blend.bleachmod.lunar": "Moon Lily",
    "tea_blend.bleachmod.medicinal": "Medicinal",
    "tooltip.bleachmod.tea.green": "Reiatsu +5; Reiatsu regeneration +20% for 5 min",
    "tooltip.bleachmod.tea.hojicha": "Warm: no freezing for 8 min",
    "tooltip.bleachmod.tea.kakinoha": "Clears one harmful effect; Health Boost for 3 min",
    "tooltip.bleachmod.tea.lunar": "Reiatsu +20; regeneration +40% for 3 min; Night Vision",
    "tooltip.bleachmod.tea.medicinal": "Regeneration for 12 s; clears Poison",
    "tooltip.bleachmod.tea.green.bitter": "Reiatsu regeneration +10% for 2.5 min",
    "tooltip.bleachmod.tea.hojicha.bitter": "Warm: no freezing for 4 min",
    "tooltip.bleachmod.tea.kakinoha.bitter": "Clears one harmful effect",
    "tooltip.bleachmod.tea.lunar.bitter": "Reiatsu +10; regeneration +20% for 90 s",
    "tooltip.bleachmod.tea.medicinal.bitter": "Regeneration for 6 s",
    "tooltip.bleachmod.tea.stewed": "Stewed %s: left too long in the pot",
    "tooltip.bleachmod.kettle.water": "Water: %s / %s",
    "tooltip.bleachmod.kettle.hot": "Hot: pour it into a teapot",
    "message.bleachmod.kettle.empty": "The kettle is empty. Fill it with a water bucket or bottle.",
    "message.bleachmod.kettle.cold": "Cold water (%s). Set the kettle over a fire.",
    "message.bleachmod.kettle.heating": "The water is warming (%s)...",
    "message.bleachmod.kettle.boiling": "The kettle is boiling (%s). Sneak-use with an empty hand to lift it.",
    "message.bleachmod.teapot.empty": "An empty teapot. Pour in water from a boiling kettle.",
    "message.bleachmod.teapot.water": "Hot water%s (%s). Add tea leaves before it cools.",
    "message.bleachmod.teapot.steeping": "%s tea is steeping (%s cups).",
    "message.bleachmod.teapot.ready": "%s tea is ready (%s cups). Fill a cup.",
    "message.bleachmod.teapot.stewed": "The %s tea has stewed bitter (%s cups).",
    "message.bleachmod.teapot.needs_water": "The teapot needs hot water first.",
    "message.bleachmod.teapot.kettle_empty": "The kettle is empty.",
    "message.bleachmod.teapot.kettle_cold": "The water must be boiling.",
    "block.bleachmod.gillian_bait": "Gillian Bait",
    "block.bleachmod.adjuchas_bait": "Adjuchas Bait",
    "block.bleachmod.keyed_hollow_bait": "Keyed Hollow Bait",
    "tooltip.bleachmod.bait.keyed": "Keyed to: %s",
    "tooltip.bleachmod.bait.any": "any ordinary Hollow",
    "tooltip.bleachmod.bait.gillian": "Draws a Gillian. Hueco Mundo only.",
    "tooltip.bleachmod.bait.adjuchas": "Draws an Adjuchas. Hueco Mundo only.",
    "message.bleachmod.bait.peaceful": "Nothing hungers in a peaceful world.",
    "message.bleachmod.bait.hueco_only": "Only Hueco Mundo holds Hollows of that class.",
    "message.bleachmod.bait.wrong_world_keyed": "No Hollow would answer here.",
    "message.bleachmod.bait.cooldown": "The scent of your last bait still hangs in the air.",
    "item.bleachmod.sewing_kit": "Soul Silver Sewing Kit",
    "message.bleachmod.sewing_kit.nothing": "Hold a torn cloth garment in your other hand.",
}
COMBAT_LANG = {
    "item.bleachmod.caja_negacion": "Caja Negacion",
    "item.bleachmod.caja_negacion.tooltip": "Use on a mob: boxed for 30 s. Not players or bosses.",
    "effect.bleachmod.negacion": "Negacion",
    "message.bleachmod.negacion.trapped": "%s is sealed in the Caja Negacion.",
    "message.bleachmod.negacion.player": "The Caja will not hold a person.",
    "message.bleachmod.negacion.boss": "That one is too strong for the box.",
}


def merge_lang(lane, entries):
    path = os.path.join(LANG_DIR, lane + ".json")
    with open(path, encoding="utf-8") as f:
        obj = json.load(f)
    obj.update(entries)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
        f.write("\n")


def main():
    tea_set()
    baits()
    material_uses()
    merge_lang("goods", GOODS_LANG)
    merge_lang("combat", COMBAT_LANG)
    print("batch6 data written")


if __name__ == "__main__":
    main()
