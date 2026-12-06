"""Writes every JSON file of the second Soul Society set (world/SoulSocietyBlocks.java, added 2026-12-05): blockstates,
block and item models, item definitions, block loot tables, recipes, tags, the flammable data map, the cedar, maple
and ginkgo tree features with their placements and biome entries, and the lang entries (merged into tools/lang/world.json).

    python ModSource/tools/world_set2_data.py           write everything, then check it
    python ModSource/tools/world_set2_data.py check     only the check (exit code 1 when something is missing)

Re-runnable: every file of this set is rewritten; shared files (vanilla tags, the data map, the biomes, lang) are merged,
never replaced. The logs, planks, leaves and saplings copy vanilla 26.3 spruce files from
References/ModdingDocs/minecraft-sources-26.3 (like the black pine in world_data.py); slabs, stairs, the wall and the
pillar use decor_data.py's vanilla-copying helpers. Textures are drawn by the Artist lane; the crystal's GeckoLib model by
the Modeler lane.

The furnishing models read the sheet layouts the Artist documents in tools/textures/expansion_blocks.py:
  sword_rack_blade        row 7 is the whole sword (pommel x0, hilt x1-4, tsuba x5, habaki x6, blade x7-15); the
                          tsuba element shows x5 rows 4-11. The hilt is at the swords' east end (front view: left).
  byobu_screen_front/back one framed panel per tile: every panel shows the whole tile
  taiko_drum_head         the whole tile on the drum head; taiko_drum_body rows 0-15 span the drum's full height
  incense_burner          rows 0-1 gold rim (rim top, knob, handles), 2-6 pierced lid, 7 rim band, 8-15 bronze bowl
  shishi_odoshi_bamboo    columns 0-11 the culm side, x12-15 y0-3 the cut end, x12-15 y4-15 the thin culm
"""
import json
import math
import os
import re
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)
import world_data as W  # noqa: E402  (helpers only)
import decor_data as D  # noqa: E402  (vanilla-copying shape helpers only; nothing of its own set is rewritten)

NS = W.NS
JAVA = os.path.join(W.MODSRC, "src", "main", "java", "com", "bleachmod", "world", "SoulSocietyBlocks.java")
WRITTEN = []          # every block id this script writes data for
RECIPE_COUNT = 0


def t(name):
    return f"{NS}:block/{name}"


def b(name):
    return f"{NS}:{name}"


def name_block(block_id, label):
    WRITTEN.append(block_id)
    W.lang(f"block.{NS}.{block_id}", label)


def both(tag_name, ids, namespace="minecraft"):
    for kind in ("block", "item"):
        W.tag(kind, tag_name, [b(i) for i in ids], namespace=namespace)


def shaped(name, pattern, key, count=1, category="building", result=None):
    global RECIPE_COUNT
    W.shaped(name, pattern, key, count=count, category=category, result=result)
    RECIPE_COUNT += 1


def shapeless(name, ingredients, count=1, category="building", result=None, group=None):
    global RECIPE_COUNT
    W.shapeless(name, ingredients, count=count, category=category, result=result)
    if group:
        path = os.path.join(W.DATA, "recipe", name + ".json")
        obj = W.read(path)
        obj = {"type": obj["type"], "category": obj["category"], "group": group, "ingredients": obj["ingredients"],
               "result": obj["result"]}
        W.recipe(name, obj)
    RECIPE_COUNT += 1


def cut(result, source, count=1):
    global RECIPE_COUNT
    W.stonecutting(f"{result}_from_{source.split(':')[-1]}_stonecutting", source if ":" in source else b(source), result, count)
    RECIPE_COUNT += 1


# ------------------------------------------------------------------ tunable numbers (worldgen)

# Tree shapes (blocks). Total height = trunk + crown above it.
CEDAR_TRUNK = (11, 4, 4)            # straight trunk: base, rand_a, rand_b -> 11..19 logs, crown tip one above: 12..20 tall
CEDAR_RADIUS = (2, 3)               # spruce-style tiers widen to this radius (narrow cone)
CEDAR_BARE_TRUNK = (4, 6)           # logs below the lowest tier
MAPLE_TRUNK = (5, 1, 0)             # cherry-style trunk with 2-3 branches -> 6..8 tall with the crown
MAPLE_RADIUS = 4                    # crowns 7 wide on each branch: a wide umbrella
MAPLE_CROWN = 4                     # four flat layers
GINKGO_TRUNK = (7, 2, 2)            # straight trunk 7..11 logs -> 9..13 tall with the crown
GINKGO_RADIUS = 2                   # round layers 3 wide at the ends, 5 wide in the middle
GINKGO_CROWN = 6                    # seven layers tall: an upright oval

# Placement (Design: cedar groves where the black pine groves are, a little rarer; maple sparse; ginkgo rare and alone).
CEDAR_GROVE_RARITY = 3              # hills: one chunk in this many gets a grove...
CEDAR_GROVE_COUNT = (1, 3)          # ...of this many cedars (about 0.67 a chunk; black pine groves average 1)
MAPLE_RARITY_PLAINS = 8             # one try per this many chunks
MAPLE_RARITY_HILLS = 6
GINKGO_RARITY_PLAINS = 28
VEGETAL_STEP = 9                    # GenerationStep.Decoration.VEGETAL_DECORATION


# ------------------------------------------------------------------ building blocks

# Weathered plaster: cracked faces (weathered_plaster) and now and then a fallen patch showing the lath
# (weathered_plaster_patched), each turned at random so the cracks never line up. The item shows the plain face.
PLASTER_PLAIN_WEIGHT = 3
PLASTER_PATCHED_WEIGHT = 1


def weathered_plaster_variants():
    W.block_model("weathered_plaster_patched", {"parent": "minecraft:block/cube_all",
                                                "textures": {"all": t("weathered_plaster_patched")}})
    variants = []
    for model, weight in (("weathered_plaster", PLASTER_PLAIN_WEIGHT), ("weathered_plaster_patched", PLASTER_PATCHED_WEIGHT)):
        for rot in (0, 90, 180, 270):
            v = {"model": t(model)}
            if rot:
                v["y"] = rot
            if weight != 1:
                v["weight"] = weight
            variants.append(v)
    W.blockstate("weathered_plaster", {"variants": {"": variants}})


def building_blocks():
    for name, label in (("ishidatami", "Ishidatami Paving"), ("river_stone", "River Stone"),
                        ("weathered_plaster", "Weathered Plaster"), ("vermilion_planks", "Vermilion Planks"),
                        ("black_lacquer_planks", "Black Lacquer Planks"), ("soul_king_marble", "Soul King Marble"),
                        ("gold_leaf_trim", "Gold Leaf Trim")):
        name_block(name, label)
        D.cube(name)
    name_block("ishidatami_slab", "Ishidatami Slab")
    D.slab("ishidatami_slab", "ishidatami")
    name_block("ishidatami_stairs", "Ishidatami Stairs")
    D.stairs("ishidatami_stairs", "ishidatami")
    name_block("river_stone_wall", "River Stone Wall")
    D.wall("river_stone_wall", "river_stone")
    name_block("vermilion_pillar", "Vermilion Pillar")
    D.pillar("vermilion_pillar")          # side vermilion_pillar, ends vermilion_pillar_top
    weathered_plaster_variants()

    # recipes
    shaped("ishidatami", ["CA", "AC"], {"C": "minecraft:cobblestone", "A": "minecraft:andesite"}, count=4)
    for src in ("minecraft:stone", "minecraft:andesite", "minecraft:cobblestone"):
        cut("ishidatami", src)
    shaped("ishidatami_slab", ["###"], {"#": b("ishidatami")}, count=6)
    shaped("ishidatami_stairs", ["#  ", "## ", "###"], {"#": b("ishidatami")}, count=4)
    cut("ishidatami_slab", "ishidatami", 2)
    cut("ishidatami_stairs", "ishidatami")
    shaped("river_stone", ["CG", "GC"], {"C": "minecraft:cobblestone", "G": "minecraft:gravel"}, count=4)
    shaped("river_stone_from_clay", ["CCC", "CLC", "CCC"], {"C": "minecraft:cobblestone", "L": "minecraft:clay_ball"}, count=8,
           result="river_stone")
    shaped("river_stone_wall", ["###", "###"], {"#": b("river_stone")}, count=6)
    cut("river_stone_wall", "river_stone")
    shaped("weathered_plaster", ["PC", "CP"], {"P": "minecraft:white_concrete_powder", "C": "minecraft:clay_ball"}, count=4)
    shapeless("weathered_plaster_from_seireitei_wall", [b("seireitei_wall"), "minecraft:clay_ball"], result="weathered_plaster")
    shaped("vermilion_planks", ["PPP", "PDP", "PPP"], {"P": "#minecraft:planks", "D": "minecraft:red_dye"}, count=8)
    shaped("vermilion_pillar", ["#", "#"], {"#": b("vermilion_planks")}, count=2)
    shaped("black_lacquer_planks", ["PPP", "DHD", "PPP"], {"P": "#minecraft:planks", "D": "minecraft:black_dye",
                                                           "H": "minecraft:honeycomb"}, count=6)
    shaped("soul_king_marble", ["CCC", "CNC", "CCC"], {"C": ["minecraft:calcite", "minecraft:quartz_block"],
                                                       "N": "minecraft:gold_nugget"}, count=8)
    cut("soul_king_marble", "minecraft:calcite")
    shaped("gold_leaf_trim", ["NNN", "PPP", "NNN"], {"N": "minecraft:gold_nugget", "P": "#minecraft:planks"}, count=3)

    # tags
    stone = ["ishidatami", "ishidatami_slab", "ishidatami_stairs", "river_stone", "river_stone_wall", "weathered_plaster",
             "soul_king_marble", "gold_leaf_trim"]
    W.tag("block", "mineable/pickaxe", [b(n) for n in stone])
    W.tag("block", "mineable/axe", [b(n) for n in ("vermilion_planks", "vermilion_pillar", "black_lacquer_planks")])
    both("slabs", ["ishidatami_slab"])
    both("stairs", ["ishidatami_stairs"])
    both("walls", ["river_stone_wall"])
    both("planks", ["vermilion_planks", "black_lacquer_planks"])
    W.tag("block", "blocks_motion_no_leaves", [b(n) for n in ("ishidatami", "river_stone", "weathered_plaster", "soul_king_marble",
                                                              "gold_leaf_trim", "vermilion_pillar")])


# ------------------------------------------------------------------ trees (copied from vanilla spruce, like the black pine)

def wood_set(prefix, parts):
    """Copies the vanilla spruce blockstate, models, item definition and loot of each part (log, planks, leaves, sapling)."""
    fn = W.renamer([
        ("minecraft:block/spruce", f"{NS}:block/{prefix}"),
        ("minecraft:item/spruce", f"{NS}:item/{prefix}"),
        ("minecraft:spruce", f"{NS}:{prefix}"),
        ("minecraft:blocks/spruce", f"{NS}:blocks/{prefix}"),
    ])
    seen = set()
    for part in parts:
        vname, name = f"spruce_{part}", f"{prefix}_{part}"
        W.copy_vanilla_block(vname, fn, seen)
        idef = W.rename(W.vanilla("assets", "minecraft", "items", vname + ".json"), fn)
        idef["model"].pop("tints", None)          # leaves are drawn already coloured: no tint
        W.write(os.path.join(W.ASSETS, "items", name + ".json"), idef)
        model = idef["model"]["model"]
        if model.startswith(f"{NS}:item/"):
            W.write(os.path.join(W.ASSETS, "models", "item", model.split("/", 1)[1] + ".json"),
                    W.rename(W.vanilla("assets", "minecraft", "models", "item", vname + ".json"), fn))
        else:
            W.copy_models_of(idef, fn, seen)
        W.loot(name, {k: v for k, v in W.rename(W.vanilla("data", "minecraft", "loot_table", "blocks", vname + ".json"), fn).items()
                      if k != "random_sequence"})
        if part == "leaves":
            W.block_model(name, {"parent": "minecraft:block/cube_all", "textures": {"all": t(name)}})


def trees():
    wood_set("cedar", ["log", "planks", "leaves", "sapling"])
    wood_set("maple", ["log", "leaves", "sapling"])
    wood_set("ginkgo", ["leaves", "sapling"])
    for n, label in (("cedar_log", "Cedar Log"), ("cedar_planks", "Cedar Planks"), ("cedar_leaves", "Cedar Leaves"),
                     ("cedar_sapling", "Cedar Sapling"), ("maple_log", "Maple Log"), ("maple_leaves", "Maple Leaves"),
                     ("maple_sapling", "Maple Sapling"), ("ginkgo_leaves", "Ginkgo Leaves"), ("ginkgo_sapling", "Ginkgo Sapling")):
        name_block(n, label)

    shapeless("cedar_planks", ["#bleachmod:cedar_logs"], count=4, result="cedar_planks", group="planks")
    # Maple and ginkgo have no planks of their own: the maple's wood is the Rukongai's everyday Rukon Planks.
    shapeless("rukon_planks_from_maple_log", ["#bleachmod:maple_logs"], count=4, result="rukon_planks", group="planks")

    for kind in ("block", "item"):
        W.tag(kind, "cedar_logs", [b("cedar_log")], namespace=NS)
        W.tag(kind, "maple_logs", [b("maple_log")], namespace=NS)
        W.tag(kind, "logs_that_burn", [f"#{NS}:cedar_logs", f"#{NS}:maple_logs"])
        W.tag(kind, "planks", [b("cedar_planks")])
        W.tag(kind, "leaves", [b(n) for n in ("cedar_leaves", "maple_leaves", "ginkgo_leaves")])
        W.tag(kind, "saplings", [b(n) for n in ("cedar_sapling", "maple_sapling", "ginkgo_sapling")])
    W.tag("block", "mineable/axe", [b(n) for n in ("cedar_log", "cedar_planks", "maple_log")])
    W.tag("block", "mineable/hoe", [b(n) for n in ("cedar_leaves", "maple_leaves", "ginkgo_leaves")])


def leaf_state(name):
    return {"id": b(name), "properties": {"distance": "7", "persistent": "false", "waterlogged": "false"}}


def uniform(lo, hi):
    return {"type": "minecraft:uniform", "min_inclusive": lo, "max_inclusive": hi}


def tree_worldgen():
    common = {"type": "minecraft:tree", "below_trunk_provider": "minecraft:soil_beneath_tree", "decorators": [], "ignore_vines": True}
    W.feature("cedar", dict(common,
        foliage_placer={"type": "minecraft:spruce_foliage_placer", "offset": 0, "radius": uniform(*CEDAR_RADIUS),
                        "trunk_height": uniform(*CEDAR_BARE_TRUNK)},
        foliage_provider=leaf_state("cedar_leaves"),
        minimum_size={"type": "minecraft:two_layers_feature_size", "limit": 2, "upper_size": 2},
        trunk_placer={"type": "minecraft:straight_trunk_placer", "base_height": CEDAR_TRUNK[0], "height_rand_a": CEDAR_TRUNK[1],
                      "height_rand_b": CEDAR_TRUNK[2]},
        trunk_provider={"id": b("cedar_log"), "properties": {"axis": "y"}}))
    W.feature("maple", dict(common,
        foliage_placer={"type": "minecraft:cherry_foliage_placer", "corner_hole_chance": 0.25, "hanging_leaves_chance": 0.1,
                        "hanging_leaves_extension_chance": 0.2, "height": MAPLE_CROWN, "offset": 0, "radius": MAPLE_RADIUS,
                        "wide_bottom_layer_hole_chance": 0.3},
        foliage_provider=leaf_state("maple_leaves"),
        minimum_size={"type": "minecraft:two_layers_feature_size", "upper_size": 2},
        trunk_placer={"type": "minecraft:cherry_trunk_placer", "base_height": MAPLE_TRUNK[0], "height_rand_a": MAPLE_TRUNK[1],
                      "height_rand_b": MAPLE_TRUNK[2],
                      "branch_count": {"type": "minecraft:weighted_list", "distribution": [{"data": 2, "weight": 1},
                                                                                         {"data": 3, "weight": 1}]},
                      "branch_horizontal_length": uniform(2, 3),
                      "branch_start_offset_from_top": {"min_inclusive": -2, "max_inclusive": -1},
                      "branch_end_offset_from_top": uniform(-1, 0)},
        trunk_provider={"id": b("maple_log"), "properties": {"axis": "y"}}))
    W.feature("ginkgo", dict(common,
        foliage_placer={"type": "minecraft:fancy_foliage_placer", "height": GINKGO_CROWN, "offset": 1, "radius": GINKGO_RADIUS},
        foliage_provider=leaf_state("ginkgo_leaves"),
        minimum_size={"type": "minecraft:two_layers_feature_size", "limit": 1, "lower_size": 0, "upper_size": 2},
        trunk_placer={"type": "minecraft:straight_trunk_placer", "base_height": GINKGO_TRUNK[0], "height_rand_a": GINKGO_TRUNK[1],
                      "height_rand_b": GINKGO_TRUNK[2]},
        trunk_provider={"id": b("maple_log"), "properties": {"axis": "y"}}))

    def placement(first, sapling):
        return first + [{"type": "minecraft:in_square"},
                        {"type": "minecraft:surface_water_depth_filter", "max_water_depth": 0},
                        {"type": "minecraft:heightmap", "heightmap": "OCEAN_FLOOR"},
                        {"type": "minecraft:biome"},
                        {"type": "minecraft:block_predicate_filter", "predicate": {"type": "minecraft:would_survive", "state": b(sapling)}}]

    def rarity(n):
        return [{"type": "minecraft:rarity_filter", "chance": n}]

    W.placed("cedar_grove", b("cedar"), placement(rarity(CEDAR_GROVE_RARITY) + [
        {"type": "minecraft:count", "count": uniform(*CEDAR_GROVE_COUNT)}], "cedar_sapling"))
    W.placed("maple_sparse", b("maple"), placement(rarity(MAPLE_RARITY_PLAINS), "maple_sapling"))
    W.placed("maple_sparse_hills", b("maple"), placement(rarity(MAPLE_RARITY_HILLS), "maple_sapling"))
    W.placed("ginkgo_rare", b("ginkgo"), placement(rarity(GINKGO_RARITY_PLAINS), "ginkgo_sapling"))
    W.add_biome_feature("rukongai_hills", VEGETAL_STEP, b("cedar_grove"))
    W.add_biome_feature("rukongai_hills", VEGETAL_STEP, b("maple_sparse_hills"))
    W.add_biome_feature("rukongai_plains", VEGETAL_STEP, b("maple_sparse"))
    W.add_biome_feature("rukongai_plains", VEGETAL_STEP, b("ginkgo_rare"))


# ------------------------------------------------------------------ furnishings

def box(frm, to, tex, faces="nsewud", cull=None, uv=None, rotation=None, face_rotation=None):
    """W.box with per-face uv overrides ({face: [u0, v0, u1, v1]}, or "all": one uv for every face), per-face texture
    rotations ({face: degrees}) and an element rotation."""
    e = W.box(frm, to, tex, faces=faces, cull=cull)
    uv = dict(uv or {})
    every = uv.pop("all", None)
    for face in e["faces"]:
        if every is not None:
            e["faces"][face]["uv"] = list(every)
        if face in uv:
            e["faces"][face]["uv"] = list(uv[face])
        if face_rotation and face in face_rotation:
            e["faces"][face]["rotation"] = face_rotation[face]
    if rotation:
        e["rotation"] = rotation
    return e


def taiko_drum():
    name_block("taiko_drum", "Taiko Drum")
    body = {"north": "#body", "south": "#body", "east": "#body", "west": "#body", "up": "#body", "down": "#body"}
    full = [0, 0, 16, 16]

    def sides(y0, y1):
        """The body tile spans the drum's full height, y 3 (row 16) to y 15 (row 0)."""
        v0, v1 = round((15 - y1) * 16 / 12, 4), round((15 - y0) * 16 / 12, 4)
        return {f: [0, v0, 16, v1] for f in ("north", "south", "east", "west")}

    els = [box((x, 0, z), (x + 2, 2, z + 2), "#stand", faces="nsewd", cull=["down"]) for x, z in ((1, 1), (13, 1), (1, 13), (13, 13))]
    els += [
        box((1, 2, 1), (15, 3, 15), "#stand"),                                                             # stand frame
        box((2, 3, 2), (14, 5, 14), dict(body, down="#head"), faces="nsewd", uv=dict(sides(3, 5), down=full)),   # lower hoop
        box((1, 5, 1), (15, 13, 15), body, uv=sides(5, 13)),                                               # barrel belly
        box((2, 13, 2), (14, 15, 14), dict(body, up="#head"), faces="nsewu", uv=dict(sides(13, 15), up=full)),   # upper hoop, head
    ]
    D.cube("taiko_drum", D.decor({"head": t("taiko_drum_head"), "body": t("taiko_drum_body"), "stand": t("pine_planks")}, els,
                                 particle=t("taiko_drum_body")))
    shaped("taiko_drum", ["L", "B", "S"], {"L": "minecraft:leather", "B": "minecraft:barrel", "S": b("pine_slab")}, category="misc")


def incense_burner():
    name_block("incense_burner", "Incense Burner")
    gold, lid, band, bowl = [0, 0, 16, 2], [0, 2, 16, 7], [0, 7, 16, 8], [0, 8, 16, 16]
    els = [box((x, 0, z), (x + 1, 1, z + 1), "#bronze", faces="nsewd", uv={"all": [0, 14, 1, 15]})
           for x, z in ((5, 5), (10, 5), (5, 10), (10, 10))]                                                # feet
    els += [
        box((4, 1, 4), (12, 5, 12), "#bronze", uv={"all": [4, 8, 12, 16]}),                               # bowl
        box((3, 3, 7), (4, 5, 9), "#bronze", uv={"all": [0, 0, 2, 2]}),                                    # handles
        box((12, 3, 7), (13, 5, 9), "#bronze", uv={"all": [0, 0, 2, 2]}),
        box((3.5, 5, 3.5), (12.5, 6, 12.5), "#bronze", uv={"all": band, "up": gold, "down": gold}),        # rim
        box((5, 6, 5), (11, 8, 11), "#bronze", uv={"all": lid}),                                           # pierced lid
        box((7, 8, 7), (9, 9, 9), "#bronze", uv={"all": [7, 0, 9, 2]}),                                    # knob
    ]
    D.cube("incense_burner", D.decor({"bronze": t("incense_burner")}, els))
    shaped("incense_burner", [" N ", "CTC", " C "], {"N": "minecraft:iron_nugget", "C": "minecraft:copper_ingot",
                                                    "T": "minecraft:charcoal"}, category="misc")


def sword_rack():
    name_block("sword_rack", "Sword Rack")
    els = [
        box((1, 0, 5), (15, 2, 11), "#wood", cull=["down"]),       # foot
        box((2, 2, 7), (4, 13, 9), "#wood", faces="nsew"), box((12, 2, 7), (14, 13, 9), "#wood", faces="nsew"),   # uprights
        box((1, 13, 6.5), (15, 14, 9.5), "#wood"),                 # top bar
    ]
    x0, x1 = 0.5, 15.5
    # Row 7 of the sheet is the whole sword. u runs 16 - x on every long face, so the hilt (u 1-4) sits at the east end
    # whichever side it is seen from.
    row = [16 - x1, 7, 16 - x0, 8]
    flipped = [16 - x0, 7, 16 - x1, 8]
    sword_uv = {"north": row, "south": flipped, "up": flipped, "down": flipped, "east": [0, 7, 1, 8], "west": [15, 7, 16, 8]}
    tsuba_x0, tsuba_x1 = 16 - 6, 16 - 5                             # sheet column 5
    for h in (4, 7.5, 11):
        els += [box((2, h, 4), (4, h + 1, 7), "#wood"), box((12, h, 4), (14, h + 1, 7), "#wood")]          # arms
        els.append(box((x0, h + 1, 5), (x1, h + 2, 6), "#blade", uv=sword_uv))                            # the sword
        els.append(box((tsuba_x0 + 0.25, h + 0.5, 4.5), (tsuba_x1 - 0.25, h + 2.5, 6.5), "#blade",
                       uv={"all": [5, 4, 6, 12], "up": [5, 4, 6, 5], "down": [5, 11, 6, 12]}))              # its tsuba
    D.facing("sword_rack", D.decor({"wood": t("sword_rack_wood"), "blade": t("sword_rack_blade")}, els, particle=t("sword_rack_wood")))
    shaped("sword_rack", ["SIS", "PPP"], {"S": "minecraft:stick", "I": "minecraft:iron_ingot", "P": "#minecraft:planks"}, category="misc")


def shishi_odoshi():
    name_block("shishi_odoshi", "Shishi-odoshi")
    culm, cut_end, thin = [4, 1, 8, 15], [12, 0, 16, 4], [12, 4, 16, 16]
    culm_long = [2, 2, 10, 14]                         # a horizontal culm: rows run along it after a 90 degree turn
    turn = {"north": 90, "south": 90, "up": 90, "down": 90}
    els = [
        box((1, 0, 3), (8, 1, 11), "#stone", cull=["down"]),                                     # basin floor
        box((1, 1, 3), (8, 3, 4), "#stone"), box((1, 1, 10), (8, 3, 11), "#stone"),             # basin walls
        box((1, 1, 4), (2, 3, 10), "#stone"), box((7, 1, 4), (8, 3, 10), "#stone"),
        box((12, 0, 6), (15, 2, 10), "#stone", cull=["down"]),                                   # strike stone
        box((2, 0, 12), (4, 14, 14), "#bamboo", uv={"all": culm, "up": cut_end, "down": cut_end}),   # feed-pipe post
        box((2.5, 12, 7), (3.5, 13, 12), "#bamboo", uv={"all": thin, "north": cut_end, "south": cut_end},
            face_rotation={"east": 90, "west": 90}),                                             # spout over the basin
        box((9, 0, 5), (10, 7, 6), "#bamboo", uv={"all": thin}),                                 # pivot posts
        box((9, 0, 10), (10, 7, 11), "#bamboo", uv={"all": thin}),
        box((9.25, 6, 6), (9.75, 6.5, 10), "#bamboo", faces="nsud", uv={"all": thin}),           # axle
        # the rocker tube, open end tipped up under the spout, closed end over the strike stone
        box((3, 5.5, 7), (15, 7.5, 9), "#bamboo", uv={"all": culm_long, "east": cut_end, "west": cut_end}, face_rotation=turn,
            rotation={"origin": [9.5, 6.5, 8], "axis": "z", "angle": -22.5}),
    ]
    D.facing("shishi_odoshi", D.decor({"bamboo": t("shishi_odoshi_bamboo"), "stone": t("river_stone")}, els,
                                      particle=t("shishi_odoshi_bamboo")))
    shaped("shishi_odoshi", ["B B", "BBB", "SSS"], {"B": "minecraft:bamboo", "S": "minecraft:cobblestone"}, category="misc")


def byobu_screen():
    name_block("byobu_screen", "Byobu Screen")
    angle = 22.5
    length = 4 / math.cos(math.radians(angle))      # each panel spans 4 px of the block's width when turned
    els = []
    for i in range(4):
        cx = 2 + 4 * i
        frm = (round(cx - length / 2, 4), 0, 7.75)
        to = (round(cx + length / 2, 4), 16, 8.25)
        # One framed panel per tile: each panel shows the whole picture; its edges show the frame.
        uv = {"north": [0, 0, 16, 16], "south": [0, 0, 16, 16], "east": [0, 0, 1, 16], "west": [0, 0, 1, 16],
              "up": [0, 0, 16, 1], "down": [0, 15, 16, 16]}
        tex = {"north": "#front", "south": "#back", "east": "#front", "west": "#front", "up": "#front", "down": "#front"}
        els.append(box(frm, to, tex, uv=uv, rotation={"origin": [cx, 8, 8], "axis": "y", "angle": angle if i % 2 == 0 else -angle}))
    D.facing("byobu_screen", D.decor({"front": t("byobu_screen_front"), "back": t("byobu_screen_back")}, els,
                                     particle=t("byobu_screen_front")))
    shaped("byobu_screen", ["PNP", "PNP", "S S"], {"P": "minecraft:paper", "N": "minecraft:gold_nugget", "S": "minecraft:stick"},
           count=2, category="misc")


def furnishings():
    taiko_drum()
    incense_burner()
    sword_rack()
    shishi_odoshi()
    byobu_screen()
    W.tag("block", "mineable/axe", [b(n) for n in ("taiko_drum", "sword_rack", "shishi_odoshi", "byobu_screen")])
    W.tag("block", "mineable/pickaxe", [b("incense_burner")])
    W.tag("block", "blocks_motion_no_leaves", [b(n) for n in ("taiko_drum", "incense_burner", "sword_rack", "shishi_odoshi",
                                                              "byobu_screen")])


# ------------------------------------------------------------------ the Soul King's Crystal

def soul_king_crystal():
    """Drawn by its block entity's GeckoLib model: the block model only names a particle texture. Never crafted, no loot."""
    WRITTEN.append("soul_king_crystal")
    W.lang(f"block.{NS}.soul_king_crystal", "Soul King's Crystal")
    W.block_model("soul_king_crystal", {"textures": {"particle": t("soul_king_crystal")}})
    W.blockstate("soul_king_crystal", {"variants": {f"facing={d}": {"model": t("soul_king_crystal")}
                                                    for d in ("north", "east", "south", "west")}})
    W.sprite_item("soul_king_crystal")    # icon texture: textures/item/soul_king_crystal.png
    W.tag("block", "blocks_motion_no_leaves", [b("soul_king_crystal")])
    W.tag("block", "wither_immune", [b("soul_king_crystal")])
    W.tag("block", "dragon_immune", [b("soul_king_crystal")])


# ------------------------------------------------------------------ shared files

FLAMMABLE = {  # (ignite_odds, burn_odds): blocks
    (5, 5): ["cedar_log", "maple_log"],
    (5, 20): ["cedar_planks", "vermilion_planks", "vermilion_pillar", "black_lacquer_planks", "taiko_drum", "sword_rack"],
    (30, 60): ["cedar_leaves", "maple_leaves", "ginkgo_leaves", "byobu_screen", "shishi_odoshi"],
}


def shared():
    flame = {}
    for (ignite, burn), names in FLAMMABLE.items():
        for n in names:
            flame[b(n)] = {"burn_odds": burn, "ignite_odds": ignite}
    W.merge_data_map("block", "flammable", flame)
    W.write_lang()


def build():
    building_blocks()
    trees()
    tree_worldgen()
    furnishings()
    soul_king_crystal()
    shared()
    print(f"world_set2_data: {len(WRITTEN)} blocks, {RECIPE_COUNT} recipes, {len(W.LANG_ENTRIES)} lang entries")


# ------------------------------------------------------------------ the check

NATURAL = {"cedar_log", "cedar_leaves", "cedar_sapling", "maple_log", "maple_leaves", "maple_sapling", "ginkgo_leaves",
           "ginkgo_sapling", "soul_king_crystal"}    # found, grown or placed, never crafted


def check():
    src = open(JAVA, encoding="utf-8").read()
    registered = set(re.findall(r'\b(?:block|log|leaves|sapling)\(\s*"([a-z0-9_]+)"', src))
    lang = W.read(W.LANG)
    results = {}
    recipe_dir = os.path.join(W.DATA, "recipe")
    for f in os.listdir(recipe_dir):
        r = W.read(os.path.join(recipe_dir, f)).get("result")
        rid = r.get("id") if isinstance(r, dict) else r
        if rid:
            results[rid] = results.get(rid, 0) + 1
    problems, missing_textures = [], set()
    for name in sorted(registered):
        state = os.path.join(W.ASSETS, "blockstates", name + ".json")
        idef = os.path.join(W.ASSETS, "items", name + ".json")
        loot = os.path.join(W.DATA, "loot_table", "blocks", name + ".json")
        for what, path in (("blockstate", state), ("item definition", idef)):
            if not os.path.exists(path):
                problems.append(f"{name}: no {what}")
        if name != "soul_king_crystal":
            if not os.path.exists(loot):
                problems.append(f"{name}: no loot table")
            elif b(name) not in json.dumps(W.read(loot)):
                problems.append(f"{name}: its loot table does not drop it")
        if f"block.{NS}.{name}" not in lang:
            problems.append(f"{name}: no lang name in tools/lang/world.json")
        if name not in NATURAL and not results.get(b(name)):
            problems.append(f"{name}: no recipe makes it")
        textures = set()
        for path in (state, idef):
            if os.path.exists(path):
                textures |= D.model_textures(W.read(path), set())
        for tex in sorted(textures):
            if tex.startswith("MISSING"):
                problems.append(f"{name}: {tex}")
            elif tex.startswith(NS + ":") and not os.path.exists(
                    os.path.join(W.ASSETS, "textures", *tex.split(":")[1].split("/")) + ".png"):
                missing_textures.add(tex)
    if WRITTEN:
        for name in sorted(set(WRITTEN) - registered):
            problems.append(f"{name}: has data files but is not registered in SoulSocietyBlocks.java")
        for name in sorted(registered - set(WRITTEN)):
            problems.append(f"{name}: registered in SoulSocietyBlocks.java but this script writes nothing for it")
    print(f"world_set2 check: {len(registered)} registered blocks, {len(problems)} problems, "
          f"{len(missing_textures)} textures not drawn yet")
    for p in problems:
        print("  " + p)
    for tex in sorted(missing_textures):
        print("  (texture not drawn yet) " + tex)
    return 1 if problems else 0


if __name__ == "__main__":
    if sys.argv[1:] != ["check"]:
        build()
    sys.exit(check())
