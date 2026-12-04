"""Writes every JSON file of the World lane's decoration and building-material set (world/DecorationBlocks.java):
blockstates, block and item models, item definitions, block loot tables, crafting / stonecutting / smelting recipes,
block and item tags, the flammable data map and the lang fragment tools/lang/decor.json.

    python ModSource/tools/decor_data.py            write everything, then check it
    python ModSource/tools/decor_data.py check      only the check (exit code 1 when something is missing)

Re-runnable: every file of this set is rewritten; shared files (vanilla tags, the data map) are merged, never replaced.
Stairs, slabs, walls, fences, pillars and panes copy the blockstate of a vanilla 26.3 block (bricks, cobblestone wall,
oak fence, hay block, glass pane) from References/ModdingDocs/minecraft-sources-26.3 and rename its ids, so the formats
always match the game. Textures: tools/textures/decor.py and tools/textures/decor_banners.py (run those first).

The check: every block registered in DecorationBlocks.java has a blockstate, an item definition, a loot table that
drops it, a lang name and at least one recipe that makes it, and every texture its models name exists.
"""
import json
import os
import re
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)
import world_data as W  # noqa: E402  (helpers only; nothing of its own set is rewritten)

NS = W.NS
LANG_FILE = os.path.join(TOOLS, "lang", "decor.json")
JAVA = os.path.join(W.MODSRC, "src", "main", "java", "com", "bleachmod", "world", "DecorationBlocks.java")
LANG = {}
BLOCKS = []          # every block id this script writes, in creative order
TAGS = {}            # (kind, tag) -> [ids]


def t(name):
    return f"{NS}:block/{name}"


def b(name):
    return f"{NS}:{name}"


def add(name, label):
    BLOCKS.append(name)
    LANG[f"block.{NS}.{name}"] = label


def tag(kind, name, *ids):
    TAGS.setdefault((kind, name), []).extend(b(i) for i in ids)


def both(name, *ids):
    tag("block", name, *ids)
    tag("item", name, *ids)


def title(name):
    return " ".join(w.capitalize() for w in name.split("_"))


# ------------------------------------------------------------------ shapes copied from vanilla

def faces_of(base):
    """(bottom, side, top) textures of a full-cube block model."""
    m = W.read(os.path.join(W.ASSETS, "models", "block", base + ".json"))
    tx, parent = m["textures"], m["parent"].split("/")[-1]
    if parent == "cube_all":
        return tx["all"], tx["all"], tx["all"]
    if parent == "cube_column":
        return tx["end"], tx["side"], tx["end"]
    if parent == "cube_bottom_top":
        return tx["bottom"], tx["side"], tx["top"]
    sys.exit(f"{base}: cannot cut stairs from a {parent} model")


def stairs(name, base):
    bottom, side, top = faces_of(base)
    tx = {"bottom": bottom, "side": side, "top": top}
    for suffix, parent in (("", "stairs"), ("_inner", "inner_stairs"), ("_outer", "outer_stairs")):
        W.block_model(name + suffix, {"parent": f"minecraft:block/{parent}", "textures": tx})
    fn = W.renamer([("minecraft:block/brick_stairs", t(name))])
    W.blockstate(name, W.rename(W.vanilla("assets", "minecraft", "blockstates", "brick_stairs.json"), fn))
    W.item_def(name, t(name))
    W.drops_self(name)


def slab(name, base):
    bottom, side, top = faces_of(base)
    tx = {"bottom": bottom, "side": side, "top": top}
    W.block_model(name, {"parent": "minecraft:block/slab", "textures": tx})
    W.block_model(name + "_top", {"parent": "minecraft:block/slab_top", "textures": tx})
    fn = W.renamer([("minecraft:block/brick_slab", t(name)), ("minecraft:block/bricks", t(base))])
    W.blockstate(name, W.rename(W.vanilla("assets", "minecraft", "blockstates", "brick_slab.json"), fn))
    W.item_def(name, t(name))
    loot = W.rename(W.vanilla("data", "minecraft", "loot_table", "blocks", "brick_slab.json"),
                    W.renamer([("minecraft:brick_slab", b(name))]))
    W.loot(name, {k: v for k, v in loot.items() if k != "random_sequence"})


def wall(name, base):
    side = faces_of(base)[1]
    for suffix, parent in (("_post", "template_wall_post"), ("_side", "template_wall_side"),
                           ("_side_tall", "template_wall_side_tall"), ("_inventory", "wall_inventory")):
        W.block_model(name + suffix, {"parent": f"minecraft:block/{parent}", "textures": {"wall": side}})
    fn = W.renamer([("minecraft:block/cobblestone_wall", t(name))])
    W.blockstate(name, W.rename(W.vanilla("assets", "minecraft", "blockstates", "cobblestone_wall.json"), fn))
    W.item_def(name, t(name + "_inventory"))
    W.drops_self(name)


def fence(name, base):
    side = faces_of(base)[1]
    for suffix, parent in (("_post", "fence_post"), ("_side", "fence_side"), ("_inventory", "fence_inventory")):
        W.block_model(name + suffix, {"parent": f"minecraft:block/{parent}", "textures": {"texture": side}})
    fn = W.renamer([("minecraft:block/oak_fence", t(name))])
    W.blockstate(name, W.rename(W.vanilla("assets", "minecraft", "blockstates", "oak_fence.json"), fn))
    W.item_def(name, t(name + "_inventory"))
    W.drops_self(name)


def pillar(name, side=None, end=None):
    tx = {"end": end or t(name + "_top"), "side": side or t(name)}
    W.block_model(name, {"parent": "minecraft:block/cube_column", "textures": tx})
    W.block_model(name + "_horizontal", {"parent": "minecraft:block/cube_column_horizontal", "textures": tx})
    fn = W.renamer([("minecraft:block/hay_block", t(name))])
    W.blockstate(name, W.rename(W.vanilla("assets", "minecraft", "blockstates", "hay_block.json"), fn))
    W.item_def(name, t(name))
    W.drops_self(name)


def pane(name):
    state = W.rename(W.vanilla("assets", "minecraft", "blockstates", "glass_pane.json"),
                     lambda s: s.replace("minecraft:block/glass_pane_", t(name) + "_"))
    W.blockstate(name, state)
    for part in ("post", "side", "side_alt", "noside", "noside_alt"):
        W.block_model(f"{name}_{part}", {"parent": f"minecraft:block/template_glass_pane_{part}",
                                         "textures": {"edge": t(name + "_edge"), "pane": t(name)}})
    W.sprite_item(name, t(name))
    W.drops_self(name)


def cube(name, model=None):
    if model is None:
        W.cube_all(name)
    else:
        W.single_model_block(name, model)
    W.drops_self(name)


def column(name, side, end):
    cube(name, {"parent": "minecraft:block/cube_column", "textures": {"end": end, "side": side}})


FACINGS = (("north", 0), ("east", 90), ("south", 180), ("west", 270))


def facing_variant(model, rot):
    v = {"model": model}
    if rot:
        v["y"] = rot
    return v


def facing(name, model, flat_icon=None):
    """A block with a horizontal facing and one model drawn facing north."""
    W.block_model(name, model)
    W.blockstate(name, {"variants": {f"facing={d}": facing_variant(t(name), rot) for d, rot in FACINGS}})
    if flat_icon:
        W.sprite_item(name, flat_icon)
    else:
        W.item_def(name, t(name))
    W.drops_self(name)


def decor(textures, elements, particle=None, ao=False):
    m = {"parent": "minecraft:block/block", "textures": dict(textures, particle=particle or next(iter(textures.values()))),
         "elements": elements}
    if not ao:
        m["ambientocclusion"] = False
    return m


def sides(side, top, north=None):
    d = {"north": north or side, "south": side, "east": side, "west": side, "up": top, "down": top}
    return d


# ------------------------------------------------------------------ recipes

RECIPES = {}         # result id -> number of recipes


def _count(result):
    RECIPES[result] = RECIPES.get(result, 0) + 1


def shaped(name, pattern, key, count=1, result=None, category="building"):
    W.shaped(name, pattern, key, count=count, category=category, result=result)
    _count(result or name)


def shapeless(name, ingredients, count=1, result=None, category="building"):
    W.shapeless(name, ingredients, count=count, category=category, result=result)
    _count(result or name)


def cut(result, source, count=1):
    """Stonecutter: one source block -> count results."""
    W.stonecutting(f"{result}_from_{source.split(':')[-1]}_stonecutting", source if ":" in source else b(source), result, count)
    _count(result)


def smelt(result, source, xp=0.1):
    W.recipe(f"{result}_from_smelting_{source}", {"type": "minecraft:smelting", "category": "blocks", "cookingtime": 200,
                                                   "experience": xp, "ingredient": b(source), "result": {"id": b(result)}})
    _count(result)


# ------------------------------------------------------------------ material families

# base block, stem of the cut shapes, wall id (or None), tool, other blocks a stonecutter also cuts these shapes from
FAMILIES = [
    ("seireitei_wall", "seireitei_wall", "seireitei_low_wall", "pickaxe", []),
    ("seireitei_bricks", "seireitei_brick", "seireitei_brick_wall", "pickaxe", ["seireitei_wall"]),
    ("seireitei_floor", "seireitei_floor", None, "pickaxe", []),
    ("seireitei_roof", "seireitei_roof", None, "pickaxe", []),
    ("sekkiseki_bricks", "sekkiseki_brick", "sekkiseki_brick_wall", "pickaxe", []),
    ("thatch", "thatch", None, "hoe", []),
    ("earthen_plaster", "earthen_plaster", "earthen_plaster_wall", "pickaxe", []),
    ("las_noches_stone", "las_noches_stone", "las_noches_stone_wall", "pickaxe", []),
    ("las_noches_bricks", "las_noches_brick", "las_noches_brick_wall", "pickaxe", ["las_noches_stone"]),
    ("hueco_sandstone", "hueco_sandstone", "hueco_sandstone_wall", "pickaxe", []),
    ("smooth_hueco_sandstone", "smooth_hueco_sandstone", None, "pickaxe", []),
    ("hueco_rock", "hueco_rock", "hueco_rock_wall", "pickaxe", []),
    ("polished_hueco_rock", "polished_hueco_rock", None, "pickaxe", ["hueco_rock"]),
    ("hueco_rock_bricks", "hueco_rock_brick", "hueco_rock_brick_wall", "pickaxe", ["hueco_rock", "polished_hueco_rock"]),
    ("bone_bricks", "bone_brick", "bone_brick_wall", "pickaxe", []),
    ("quincy_stone", "quincy_stone", "quincy_stone_wall", "pickaxe", []),
    ("quincy_bricks", "quincy_brick", "quincy_brick_wall", "pickaxe", ["quincy_stone"]),
]
LABELS = {"seireitei_low_wall": "Seireitei Low Wall", "sekkiseki_brick": "Sekkiseki Brick", "hueco_sandstone": "Hueco Sandstone"}


def family(base, stem, wall_name, tool, also):
    label = LABELS.get(stem, title(stem))
    st, sl = stem + "_stairs", stem + "_slab"
    add(st, f"{label} Stairs")
    stairs(st, base)
    add(sl, f"{label} Slab")
    slab(sl, base)
    shaped(st, ["#  ", "## ", "###"], {"#": b(base)}, count=4)
    shaped(sl, ["###"], {"#": b(base)}, count=6)
    made = [st, sl]
    if wall_name:
        add(wall_name, LABELS.get(wall_name, f"{label} Wall"))
        wall(wall_name, base)
        shaped(wall_name, ["###", "###"], {"#": b(base)}, count=6)
        both("walls", wall_name)
        made.append(wall_name)
    both("stairs", st)
    both("slabs", sl)
    tag("block", f"mineable/{tool}", *made)
    if tool != "hoe":                                         # thatch is not stonecutter work
        for src in [base] + also:
            cut(st, src)
            cut(sl, src, 2)
            if wall_name:
                cut(wall_name, src)


# ------------------------------------------------------------------ the set, theme by theme

def seireitei():
    for name, label in (("seireitei_bricks", "Seireitei Bricks"), ("chiseled_seireitei_wall", "Chiseled Seireitei Wall"),
                        ("timbered_plaster", "Timbered Plaster"), ("namako_wall", "Namako Wall")):
        add(name, label)
        cube(name)
    add("seireitei_pillar", "Seireitei Pillar")
    pillar("seireitei_pillar")
    shaped("seireitei_bricks", ["##", "##"], {"#": b("seireitei_wall")}, count=4)
    cut("seireitei_bricks", "seireitei_wall")
    shaped("seireitei_pillar", ["#", "#"], {"#": b("seireitei_wall")}, count=2)
    cut("seireitei_pillar", "seireitei_wall")
    shaped("chiseled_seireitei_wall", ["#", "#"], {"#": b("seireitei_wall_slab")})
    cut("chiseled_seireitei_wall", "seireitei_wall")
    shaped("timbered_plaster", ["WSW", "SSS", "WSW"], {"W": b("seireitei_wall"), "S": "minecraft:stick"}, count=4)
    shaped("namako_wall", ["KW", "WK"], {"K": b("blue_kawara_tiles"), "W": b("seireitei_wall")}, count=4)
    tag("block", "mineable/pickaxe", "seireitei_bricks", "seireitei_pillar", "chiseled_seireitei_wall", "timbered_plaster", "namako_wall")
    tag("block", "blocks_motion_no_leaves", "seireitei_bricks", "seireitei_pillar", "chiseled_seireitei_wall", "timbered_plaster",
        "namako_wall")


def seireitei_furnishings():
    wood = t("andon_wood")
    for name, label in (("pine_lattice", "Pine Lattice"), ("bamboo_blind", "Bamboo Blind")):
        add(name, label)
        pane(name)
    shaped("pine_lattice", ["SLS", "SLS"], {"S": "minecraft:stick", "L": b("pine_slab")}, count=8, category="misc")
    shaped("bamboo_blind", ["BBB", "TTT", "BBB"], {"B": "minecraft:bamboo", "T": "minecraft:string"}, count=8, category="misc")

    add("hanging_scroll", "Hanging Scroll")
    face = sides(wood, wood, north=t("hanging_scroll"))
    facing("hanging_scroll", decor({"scroll": t("hanging_scroll"), "wood": wood}, [
        W.box((3, 1, 15.5), (13, 15, 16), {k: ("#scroll" if k == "north" else "#wood") for k in face}, faces="newud"),
        W.box((2, 15, 15), (14, 16, 16), {k: ("#scroll" if k == "north" else "#wood") for k in face}, faces="newud"),
        W.box((2, 0, 15), (14, 1, 16), {k: ("#scroll" if k == "north" else "#wood") for k in face}, faces="newud"),
    ], particle=t("hanging_scroll")), flat_icon=t("hanging_scroll"))
    shapeless("hanging_scroll", ["minecraft:stick", "minecraft:paper", "minecraft:paper", "minecraft:black_dye"], category="misc")

    add("andon", "Andon Lamp")
    legs = [W.box((x, 0, z), (x + 2, 3, z + 2), "#wood", faces="nsewd") for x, z in ((3, 3), (11, 3), (3, 11), (11, 11))]
    cube("andon", decor({"paper": t("andon_paper"), "wood": wood}, legs + [
        W.box((3, 3, 3), (13, 4, 13), "#wood"),
        W.box((3, 4, 3), (13, 14, 13), "#paper", faces="nsew"),
        W.box((2, 14, 2), (14, 15, 14), "#wood"),
    ], particle=t("andon_paper")))
    shaped("andon", ["SPS", "PTP", "SSS"], {"S": "minecraft:stick", "P": "minecraft:paper", "T": "minecraft:torch"}, category="misc")

    add("tansu", "Tansu Chest")
    facing("tansu", {"parent": "minecraft:block/orientable",
                     "textures": {"top": t("tansu_top"), "front": t("tansu_front"), "side": t("tansu_side")}})
    shaped("tansu", ["PPP", "PIP", "PPP"], {"P": "#minecraft:planks", "I": "minecraft:iron_ingot"}, category="misc")

    add("scroll_shelf", "Scroll Shelf")
    column("scroll_shelf", t("scroll_shelf"), t("pine_planks"))
    shaped("scroll_shelf", ["PPP", "RRR", "PPP"], {"P": "#minecraft:planks", "R": "minecraft:paper"})

    add("sake_barrel", "Sake Barrel")
    cube("sake_barrel", decor({"side": t("sake_barrel_side"), "top": t("sake_barrel_top")}, [
        W.box((1, 0, 1), (15, 16, 15), sides("#side", "#top"), cull=["down", "up"])], ao=True))
    shapeless("sake_barrel", ["minecraft:barrel", "minecraft:wheat", "minecraft:wheat", "minecraft:string"], category="misc")

    add("stepping_stones", "Stepping Stones")
    stones = [(1, 2, 7, 7), (10, 1, 14, 5), (7, 10, 13, 14), (1, 10, 4, 13)]          # as STONES in textures/decor.py
    cube("stepping_stones", decor({"stone": t("stepping_stones")}, [
        W.box((x0, 0, z0), (x1 + 1, 1, z1 + 1), "#stone", faces="nsewu") for x0, z0, x1, z1 in stones]))
    shaped("stepping_stones", ["CC"], {"C": "minecraft:cobblestone"}, count=4, category="misc")
    cut("stepping_stones", "minecraft:cobblestone", 2)

    tag("block", "mineable/axe", "pine_lattice", "bamboo_blind", "andon", "tansu", "scroll_shelf", "sake_barrel")
    tag("block", "mineable/pickaxe", "stepping_stones")
    tag("block", "blocks_motion_no_leaves", "pine_lattice", "bamboo_blind", "andon", "tansu", "scroll_shelf", "sake_barrel")


def rukongai():
    add("rukon_stairs", "Rukon Stairs")
    stairs("rukon_stairs", "rukon_planks")
    add("rukon_slab", "Rukon Slab")
    slab("rukon_slab", "rukon_planks")
    add("rukon_fence", "Rukon Fence")
    fence("rukon_fence", "rukon_planks")
    shaped("rukon_stairs", ["#  ", "## ", "###"], {"#": b("rukon_planks")}, count=4)
    shaped("rukon_slab", ["###"], {"#": b("rukon_planks")}, count=6)
    shaped("rukon_fence", ["W#W", "W#W"], {"W": b("rukon_planks"), "#": "minecraft:stick"}, count=3, category="misc")
    # Rukon Planks were only made from quartz tree logs; weathering ordinary planks is the everyday way.
    shaped("rukon_planks_from_planks", ["PPP", "PDP", "PPP"], {"P": "#minecraft:planks", "D": "minecraft:brown_dye"}, count=8,
           result="rukon_planks")
    both("wooden_stairs", "rukon_stairs")
    both("wooden_slabs", "rukon_slab")
    both("wooden_fences", "rukon_fence")
    tag("block", "mineable/axe", "rukon_stairs", "rukon_slab", "rukon_fence")

    for name, label in (("thatch", "Thatch"), ("earthen_plaster", "Earthen Plaster")):
        add(name, label)
        cube(name)
    shaped("thatch", ["WW", "WW"], {"W": "minecraft:wheat"}, count=2)
    shapeless("earthen_plaster", ["minecraft:dirt", "minecraft:dirt", "minecraft:clay_ball", "minecraft:wheat"], count=4)
    tag("block", "mineable/hoe", "thatch")
    tag("block", "mineable/pickaxe", "earthen_plaster")
    tag("block", "blocks_motion_no_leaves", "thatch", "earthen_plaster")

    add("rice_bale", "Rice Bale")
    pillar("rice_bale", side=t("rice_bale_side"), end=t("rice_bale_end"))
    shaped("rice_bale", ["RRR", "RRR", "RRR"], {"R": b("rice")})
    W.shapeless("rice_from_rice_bale", [b("rice_bale")], count=9, category="misc", result="rice")

    add("straw_mat", "Straw Mat")
    cube("straw_mat", {"parent": "minecraft:block/carpet", "textures": {"wool": t("straw_mat")}})
    shaped("straw_mat", ["WW"], {"W": "minecraft:wheat"}, count=3, category="misc")

    add("clay_jar", "Clay Jar")
    jar = sides("#side", "#top")
    cube("clay_jar", decor({"side": t("clay_jar_side"), "top": t("clay_jar_top")}, [
        W.box((5, 0, 5), (11, 1, 11), jar, faces="nsewd"),
        W.box((3, 1, 3), (13, 10, 13), jar),
        W.box((4, 10, 4), (12, 12, 12), jar, faces="nsewu"),
        W.box((5, 12, 5), (11, 14, 11), jar, faces="nsew"),
        W.box((4, 14, 4), (12, 15, 12), jar),
        W.box((7, 15, 7), (9, 16, 9), jar, faces="nsewu"),
    ]))
    shaped("clay_jar", ["C C", "C C", "CCC"], {"C": "minecraft:clay_ball"}, category="misc")
    tag("block", "mineable/hoe", "rice_bale", "straw_mat")
    tag("block", "mineable/pickaxe", "clay_jar")
    tag("block", "blocks_motion_no_leaves", "rice_bale", "clay_jar")


def hueco_mundo():
    for name, label in (("las_noches_bricks", "Las Noches Bricks"), ("chiseled_las_noches_stone", "Chiseled Las Noches Stone"),
                        ("las_noches_tiles", "Las Noches Tiles"), ("smooth_hueco_sandstone", "Smooth Hueco Sandstone"),
                        ("polished_hueco_rock", "Polished Hueco Rock"), ("hueco_rock_bricks", "Hueco Rock Bricks"),
                        ("bone_bricks", "Bone Bricks")):
        add(name, label)
        cube(name)
    add("las_noches_pillar", "Las Noches Pillar")
    pillar("las_noches_pillar")
    for name, label in (("cut_hueco_sandstone", "Cut Hueco Sandstone"), ("chiseled_hueco_sandstone", "Chiseled Hueco Sandstone")):
        add(name, label)
        column(name, t(name), t("smooth_hueco_sandstone"))
    add("cut_hueco_sandstone_slab", "Cut Hueco Sandstone Slab")
    slab("cut_hueco_sandstone_slab", "cut_hueco_sandstone")
    both("slabs", "cut_hueco_sandstone_slab")

    lns = b("las_noches_stone")
    shaped("las_noches_bricks", ["##", "##"], {"#": lns}, count=4)
    cut("las_noches_bricks", "las_noches_stone")
    shaped("las_noches_pillar", ["#", "#"], {"#": lns}, count=2)
    cut("las_noches_pillar", "las_noches_stone")
    shaped("chiseled_las_noches_stone", ["#", "#"], {"#": b("las_noches_stone_slab")})
    cut("chiseled_las_noches_stone", "las_noches_stone")
    shaped("las_noches_tiles", ["##", "##"], {"#": b("las_noches_bricks")}, count=4)
    cut("las_noches_tiles", "las_noches_stone")
    cut("las_noches_tiles", "las_noches_bricks")

    smelt("smooth_hueco_sandstone", "hueco_sandstone")
    # 2x2 Hueco Sandstone already makes Las Noches Stone, so Cut Sandstone is made from the smooth kind.
    shaped("cut_hueco_sandstone", ["##", "##"], {"#": b("smooth_hueco_sandstone")}, count=4)
    cut("cut_hueco_sandstone", "hueco_sandstone")
    cut("cut_hueco_sandstone", "smooth_hueco_sandstone")
    shaped("cut_hueco_sandstone_slab", ["###"], {"#": b("cut_hueco_sandstone")}, count=6)
    for src in ("cut_hueco_sandstone", "hueco_sandstone", "smooth_hueco_sandstone"):
        cut("cut_hueco_sandstone_slab", src, 2)
    shaped("chiseled_hueco_sandstone", ["#", "#"], {"#": b("hueco_sandstone_slab")})
    cut("chiseled_hueco_sandstone", "hueco_sandstone")

    shaped("polished_hueco_rock", ["##", "##"], {"#": b("hueco_rock")}, count=4)
    cut("polished_hueco_rock", "hueco_rock")
    shaped("hueco_rock_bricks", ["##", "##"], {"#": b("polished_hueco_rock")}, count=4)
    cut("hueco_rock_bricks", "hueco_rock")
    cut("hueco_rock_bricks", "polished_hueco_rock")

    shaped("bone_bricks", ["##", "##"], {"#": "minecraft:bone_block"}, count=4)
    cut("bone_bricks", "minecraft:bone_block")

    add("bone_pile", "Bone Pile")
    bone = {k: "#bone" for k in ("north", "south", "east", "west", "up", "down")}
    skull = dict(bone, north="#skull")
    facing("bone_pile", decor({"bone": t("bone_pile"), "skull": t("bone_pile_skull")}, [
        W.box((2, 0, 3), (14, 2, 5), bone), W.box((1, 0, 7), (13, 2, 9), bone), W.box((3, 0, 11), (15, 2, 13), bone),
        W.box((4, 2, 2), (6, 4, 14), bone), W.box((10, 2, 3), (12, 4, 13), bone),
        W.box((6, 4, 5), (11, 9, 10), skull),
    ]))
    shaped("bone_pile", ["BB", "BB"], {"B": "minecraft:bone"}, category="misc")

    solid = ["las_noches_bricks", "chiseled_las_noches_stone", "las_noches_tiles", "smooth_hueco_sandstone", "polished_hueco_rock",
             "hueco_rock_bricks", "bone_bricks", "las_noches_pillar", "cut_hueco_sandstone", "chiseled_hueco_sandstone", "bone_pile"]
    tag("block", "mineable/pickaxe", *solid, "cut_hueco_sandstone_slab")
    tag("block", "blocks_motion_no_leaves", *solid)


def human_world():
    wood = t("andon_wood")
    add("asphalt", "Asphalt")
    cube("asphalt")
    add("asphalt_slab", "Asphalt Slab")
    slab("asphalt_slab", "asphalt")
    both("slabs", "asphalt_slab")
    shapeless("asphalt", ["minecraft:gravel", "minecraft:gravel", "minecraft:gravel", "#minecraft:coals"], count=4)
    shaped("asphalt_slab", ["###"], {"#": b("asphalt")}, count=6)
    cut("asphalt_slab", "asphalt", 2)

    add("lined_asphalt", "Lined Asphalt")
    facing("lined_asphalt", {"parent": "minecraft:block/cube_bottom_top",
                             "textures": {"top": t("lined_asphalt"), "bottom": t("asphalt"), "side": t("asphalt")}})
    shapeless("lined_asphalt", [b("asphalt")] * 4 + ["minecraft:white_dye"], count=4)

    add("dagashi_shelf", "Sweet Shop Shelf")
    facing("dagashi_shelf", {"parent": "minecraft:block/orientable",
                             "textures": {"top": t("pine_planks"), "front": t("dagashi_shelf_front"), "side": t("dagashi_shelf_side")}})
    shaped("dagashi_shelf", ["PPP", "SSS", "PPP"], {"P": "#minecraft:planks", "S": "minecraft:sugar"}, category="misc")

    add("shop_signboard", "Shop Signboard")
    board = {k: ("#board" if k == "north" else "#wood") for k in ("north", "south", "east", "west", "up", "down")}
    facing("shop_signboard", decor({"board": t("shop_signboard"), "wood": wood}, [
        W.box((0, 4, 15), (16, 12, 16), board, faces="newud")], particle=wood), flat_icon=t("shop_signboard"))
    shapeless("shop_signboard", ["#minecraft:signs", "minecraft:black_dye"], category="misc")

    add("noren", "Noren Curtain")
    facing("noren", decor({"cloth": t("noren"), "wood": wood}, [
        W.box((0, 6, 7.75), (16, 16, 8.25), "#cloth", faces="ns"),
        W.box((0, 15, 7), (16, 16, 9), "#wood"),
    ], particle=t("noren")), flat_icon=t("noren"))
    shaped("noren", ["SSS", "WWW"], {"S": "minecraft:stick", "W": "minecraft:blue_wool"}, count=2, category="misc")

    tag("block", "mineable/pickaxe", "asphalt", "asphalt_slab", "lined_asphalt")
    tag("block", "mineable/axe", "dagashi_shelf", "shop_signboard")
    tag("block", "blocks_motion_no_leaves", "asphalt", "lined_asphalt", "dagashi_shelf")


def quincy():
    for name, label in (("quincy_stone", "Quincy Stone"), ("quincy_bricks", "Quincy Bricks"), ("quincy_cross_tile", "Quincy Cross Tile")):
        add(name, label)
        cube(name)
    add("quincy_pillar", "Quincy Pillar")
    pillar("quincy_pillar")
    shaped("quincy_stone", ["###", "#L#", "###"], {"#": "minecraft:diorite", "L": "minecraft:lapis_lazuli"}, count=8)
    shaped("quincy_bricks", ["##", "##"], {"#": b("quincy_stone")}, count=4)
    cut("quincy_bricks", "quincy_stone")
    shaped("quincy_pillar", ["#", "#"], {"#": b("quincy_stone")}, count=2)
    cut("quincy_pillar", "quincy_stone")
    shaped("quincy_cross_tile", ["#", "#"], {"#": b("quincy_stone_slab")})
    cut("quincy_cross_tile", "quincy_stone")
    tag("block", "mineable/pickaxe", "quincy_stone", "quincy_bricks", "quincy_cross_tile", "quincy_pillar")
    tag("block", "blocks_motion_no_leaves", "quincy_stone", "quincy_bricks", "quincy_cross_tile", "quincy_pillar")


# ------------------------------------------------------------------ banners (Upgrade Arsenal's flag shape)

def part(frm, to, tex, faces="nsewud"):
    """A fitting: every face shows the top-left of its texture at the face's own size."""
    x0, y0, z0 = frm
    x1, y1, z1 = to
    size = {"n": (x1 - x0, y1 - y0), "s": (x1 - x0, y1 - y0), "e": (z1 - z0, y1 - y0), "w": (z1 - z0, y1 - y0),
            "u": (x1 - x0, z1 - z0), "d": (x1 - x0, z1 - z0)}
    names = {"n": "north", "s": "south", "e": "east", "w": "west", "u": "up", "d": "down"}
    return {"from": list(frm), "to": list(to), "faces": {
        names[f]: {"uv": [0, 0, round(min(16, size[f][0]), 2), round(min(16, size[f][1]), 2)], "texture": tex} for f in faces}}


def cloth(frm, to):
    """The 14 x 28 cloth: the 28 x 56 pixel picture in the top-left of its 64 x 64 texture, mirrored on the back."""
    return {"from": list(frm), "to": list(to), "faces": {
        "north": {"uv": [0, 0, 7, 14], "texture": "#cloth"}, "south": {"uv": [7, 0, 0, 14], "texture": "#cloth"},
        "west": {"uv": [0, 0, 0.25, 14], "texture": "#cloth"}, "east": {"uv": [6.75, 0, 7, 14], "texture": "#cloth"}}}


def banner_models(model, cloth_tex):
    tx = {"cloth": cloth_tex, "wood": t("andon_wood"), "brass": t("banner_brass"), "stone": t("banner_stone"),
          "particle": t("andon_wood")}
    # On a wall: a rail with brass ends on two hooks, the cloth hanging two blocks down from it.
    W.block_model(model, {"parent": "minecraft:block/block", "ambientocclusion": False, "textures": tx, "elements": [
        part((0.2, 14.6, 14.2), (15.8, 15.8, 15.4), "#wood"),
        part((-0.6, 14.4, 14), (0.2, 16, 15.6), "#brass"), part((15.8, 14.4, 14), (16.6, 16, 15.6), "#brass"),
        cloth((1, -13, 14.6), (15, 15, 15)),
        part((3, 15, 15.2), (4, 15.8, 16), "#brass"), part((12, 15, 15.2), (13, 15.8, 16), "#brass"),
    ]})
    # On the ground: a staff on a stone foot, a crossbar under a brass finial, the cloth hanging in front of the staff.
    W.block_model(model + "_pole", {"parent": "minecraft:block/block", "ambientocclusion": False, "textures": tx, "elements": [
        part((7.2, 0, 7.2), (8.8, 30.8, 8.8), "#wood"),
        part((7, 30.8, 7), (9, 32, 9), "#brass"),
        part((0.4, 29.2, 5.8), (15.6, 30.2, 6.8), "#wood"),
        part((7.4, 29, 6.6), (8.6, 30.4, 7.4), "#brass"),
        cloth((1, 1.4, 6.1), (15, 29.4, 6.5)),
        part((5, 0, 5), (11, 1.2, 11), "#stone"),
    ]})


BANNERS = [  # id, label, wool, crest ingredient
    ("quincy_banner", "Quincy Banner", "minecraft:white_wool", "minecraft:lapis_lazuli"),
    ("las_noches_banner", "Las Noches Banner", "minecraft:white_wool", "minecraft:bone"),
    ("urahara_shop_banner", "Urahara Shop Banner", "minecraft:green_wool", "minecraft:paper"),
    ("shiba_banner", "Shiba Clan Banner", "minecraft:blue_wool", "minecraft:gunpowder"),
    ("substitute_banner", "Substitute Shinigami Banner", "minecraft:black_wool", "minecraft:bone"),
    ("hell_butterfly_banner", "Hell Butterfly Banner", "minecraft:red_wool", "minecraft:ink_sac")  # black dye is UA's Marley flag,
]


def banner_recipe(name, wool, crest):
    shaped(name, ["SSS", "WMW", " W "], {"S": "minecraft:stick", "W": wool, "M": crest}, count=2, category="misc")


def banners():
    add("gotei_banner", "Gotei 13 Banner")
    variants = {}
    for n in range(1, 14):
        banner_models(f"gotei_banner_{n}", t(f"gotei_banner_{n}"))
        for d, rot in FACINGS:
            variants[f"division={n},facing={d},pole=false"] = facing_variant(t(f"gotei_banner_{n}"), rot)
            variants[f"division={n},facing={d},pole=true"] = facing_variant(t(f"gotei_banner_{n}_pole"), rot)
    W.blockstate("gotei_banner", {"variants": variants})
    W.sprite_item("gotei_banner")
    W.loot("gotei_banner", {"type": "minecraft:block", "pools": [{"condition": {"type": "minecraft:survives_explosion"}, "entries": [
        {"type": "minecraft:item", "name": b("gotei_banner"), "modifier": [
            {"type": "minecraft:copy_state", "block": b("gotei_banner"), "properties": ["division"]}]}], "rolls": 1}]})
    banner_recipe("gotei_banner", "minecraft:white_wool", "minecraft:black_dye")
    LANG[f"message.{NS}.gotei_banner"] = "Division %s"
    for name, label, wool, crest in BANNERS:
        add(name, label)
        banner_models(name, t(name))
        W.blockstate(name, {"variants": {f"facing={d},pole={'true' if pole else 'false'}":
                                         facing_variant(t(name + ("_pole" if pole else "")), rot)
                                         for d, rot in FACINGS for pole in (False, True)}})
        W.sprite_item(name)
        W.drops_self(name)
        banner_recipe(name, wool, crest)


# ------------------------------------------------------------------ shared files

FLAMMABLE = {
    (5, 20): ["rukon_stairs", "rukon_slab", "rukon_fence", "tansu", "scroll_shelf", "dagashi_shelf", "sake_barrel", "pine_lattice",
              "shop_signboard"],
    (30, 60): ["thatch", "thatch_stairs", "thatch_slab", "rice_bale", "straw_mat", "bamboo_blind", "hanging_scroll", "noren", "andon",
               "gotei_banner"] + [n for n, *_ in BANNERS],
}


def shared():
    for (kind, name), ids in TAGS.items():
        W.tag(kind, name, ids)
    flame = {}
    for (ignite, burn), names in FLAMMABLE.items():
        for n in names:
            flame[b(n)] = {"burn_odds": burn, "ignite_odds": ignite}
    W.merge_data_map("block", "flammable", flame)
    with open(LANG_FILE, "w", encoding="utf-8") as f:
        json.dump(LANG, f, indent=2, ensure_ascii=False)
        f.write("\n")


def build():
    seireitei()
    rukongai()
    hueco_mundo()
    human_world()
    quincy()
    for fam in FAMILIES:
        family(*fam)
    seireitei_furnishings()
    banners()
    shared()
    print(f"decor_data: {len(BLOCKS)} blocks, {sum(RECIPES.values())} recipes, {len(LANG)} lang entries")


# ------------------------------------------------------------------ the check

def java_blocks():
    """Every block id DecorationBlocks.java registers: block("id", ...), flag("id", ...) and what cuts(...) builds."""
    src = open(JAVA, encoding="utf-8").read()
    out = set(re.findall(r'\b(?:block|flag)\(\s*"([a-z0-9_]+)"', src))
    for stem, wall_name in re.findall(r'\bcuts\(\s*"([a-z0-9_]+)"[^;]*?(?:"([a-z0-9_]+)"|null)\s*\)\s*;', src, re.S):
        out |= {stem + "_stairs", stem + "_slab"}
        if wall_name:
            out.add(wall_name)
    return out


def model_textures(node, seen):
    """Every texture named by the models a blockstate or item definition reaches."""
    out = set()
    for model in W.referenced_models(node):
        if not model.startswith(NS + ":") or model in seen:
            continue
        seen.add(model)
        path = os.path.join(W.ASSETS, "models", *model.split(":")[1].split("/")) + ".json"
        if not os.path.exists(path):
            out.add("MISSING MODEL " + model)
            continue
        m = W.read(path)
        out |= {v for v in m.get("textures", {}).values() if not v.startswith("#")}
        if m.get("parent", "").startswith(NS + ":"):
            out |= model_textures({"model": m["parent"]}, seen)
    return out


def check():
    registered = java_blocks()
    lang = W.read(os.path.join(W.ASSETS, "lang", "en_us.json"))
    results = {}
    recipe_dir = os.path.join(W.DATA, "recipe")
    for f in os.listdir(recipe_dir):
        r = W.read(os.path.join(recipe_dir, f)).get("result")
        rid = r.get("id") if isinstance(r, dict) else r
        if rid:
            results[rid] = results.get(rid, 0) + 1
    problems = []
    for name in sorted(registered):
        state = os.path.join(W.ASSETS, "blockstates", name + ".json")
        idef = os.path.join(W.ASSETS, "items", name + ".json")
        loot = os.path.join(W.DATA, "loot_table", "blocks", name + ".json")
        for what, path in (("blockstate", state), ("item definition", idef), ("loot table", loot)):
            if not os.path.exists(path):
                problems.append(f"{name}: no {what}")
        if os.path.exists(loot) and b(name) not in json.dumps(W.read(loot)):
            problems.append(f"{name}: its loot table does not drop it")
        if f"block.{NS}.{name}" not in lang:
            problems.append(f"{name}: no lang name in en_us.json")
        if not results.get(b(name)):
            problems.append(f"{name}: no recipe makes it")
        textures = set()
        for path in (state, idef):
            if os.path.exists(path):
                textures |= model_textures(W.read(path), set())
        if not textures:
            problems.append(f"{name}: its models name no texture")
        for tex in sorted(textures):
            if tex.startswith("MISSING"):
                problems.append(f"{name}: {tex}")
            elif tex.startswith(NS + ":") and not os.path.exists(os.path.join(W.ASSETS, "textures", *tex.split(":")[1].split("/")) + ".png"):
                problems.append(f"{name}: texture {tex} is missing")
    written = set(BLOCKS) | ({"gotei_banner"} if BLOCKS else set())
    if BLOCKS:
        for name in sorted(written - registered):
            problems.append(f"{name}: has data files but is not registered in DecorationBlocks.java")
        for name in sorted(registered - written):
            problems.append(f"{name}: registered in DecorationBlocks.java but this script writes nothing for it")
    print(f"decor check: {len(registered)} registered blocks, {len(problems)} problems")
    for p in problems:
        print("  " + p)
    return 1 if problems else 0


if __name__ == "__main__":
    if sys.argv[1:] != ["check"]:
        build()
    sys.exit(check())
