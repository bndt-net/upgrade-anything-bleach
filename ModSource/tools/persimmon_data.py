"""The persimmon tree's blocks and the bamboo drying rack: models, blockstates, loot, recipes, tags, data maps, the
tree's shape and the new blocks' lang entries (merged into tools/lang/world.json).

    python tools/persimmon_data.py

tools/goods_data.py calls `persimmon_tree()` and `drying_rack()` from here, so running either script gives the same
files. Textures come from tools/textures/persimmon_rack_bars.py.

The tree
  persimmon_log, stripped_persimmon_log, persimmon_planks   registered in world/BuildingBlocks.java
  persimmon_leaves   a leaf cube in greys that takes the biome's foliage colour, plus by `fruit`: 1 blossom (flowers standing just proud of the leaves), 2 green fruit
                     and 3 ripe fruit as real little bodies that hang under the block and push out of its sides. Two
                     arrangements of fruit, each turned four ways, so a crown is not one block stamped over and over.
  persimmon_sapling  a cross of persimmon_sprout
  shape              a short trunk that forks into two or three spreading limbs, a round head of leaves on each: low and
                     wide, the way a kaki grows (cherry trunk placer for the limbs, blob foliage for the heads)

The rack
  two X-frames of bamboo lashed where the legs cross, a pole cradled in the two forks, a low rail on either side, and
  four cords tied round the pole. The cords hang where goods/client/DryingRackRenderer draws the drying food
  (x 3.5, 6.5, 9.5, 12.5 with the rack facing north).
"""
import math
import os

import world_data as wd

NS = wd.NS


def tex(name):
    return f"{NS}:block/{name}"


def r3(v):
    return round(v, 3)


# ------------------------------------------------------------------ wood

def persimmon_wood():
    for name, side, end in (("persimmon_log", "persimmon_log", "persimmon_log_top"),
                            ("stripped_persimmon_log", "stripped_persimmon_log", "stripped_persimmon_log_top")):
        wd.block_model(name, {"parent": "minecraft:block/cube_column", "textures": {"end": tex(end), "side": tex(side)}})
        wd.block_model(name + "_horizontal", {"parent": "minecraft:block/cube_column_horizontal",
                                              "textures": {"end": tex(end), "side": tex(side)}})
        # the same three variants as vanilla's spruce_log blockstate
        wd.blockstate(name, {"variants": {
            "axis=x": {"model": tex(name + "_horizontal"), "x": 90, "y": 90},
            "axis=y": {"model": tex(name)},
            "axis=z": {"model": tex(name + "_horizontal"), "x": 90}}})
        wd.item_def(name, tex(name))
        wd.drops_self(name)
    wd.cube_all("persimmon_planks")
    wd.drops_self("persimmon_planks")

    wd.recipe("persimmon_planks", {"type": "minecraft:crafting_shapeless", "category": "building", "group": "planks",
                                   "ingredients": [f"#{NS}:persimmon_logs"],
                                   "result": {"count": 4, "id": f"{NS}:persimmon_planks"}})
    logs = [f"{NS}:persimmon_log", f"{NS}:stripped_persimmon_log"]
    for kind in ("block", "item"):
        wd.tag(kind, "persimmon_logs", logs, namespace=NS)
        wd.tag(kind, "logs_that_burn", [f"#{NS}:persimmon_logs"])
        wd.tag(kind, "planks", [f"{NS}:persimmon_planks"])
    wd.tag("block", "mineable/axe", logs + [f"{NS}:persimmon_planks"])
    wd.merge_data_map("block", "transformables", {f"{NS}:persimmon_log": {"transformer": "minecraft:axe", "transform_data": {
        "block_state_provider": {"type": "minecraft:rule_based", "rules": [{
            "if_true": {"type": "minecraft:matching_blocks", "blocks": f"{NS}:persimmon_log"},
            "then": {"type": "minecraft:copy_properties",
                     "source": {"id": f"{NS}:stripped_persimmon_log", "properties": {"axis": "y"}}}}]},
        "item_damage_per_use": 1, "sound": "minecraft:item.axe.strip"}}})
    wd.merge_data_map("block", "flammable", {f"{NS}:persimmon_log": {"burn_odds": 5, "ignite_odds": 5},
                                             f"{NS}:stripped_persimmon_log": {"burn_odds": 5, "ignite_odds": 5},
                                             f"{NS}:persimmon_planks": {"burn_odds": 20, "ignite_odds": 5}})
    wd.lang(f"block.{NS}.persimmon_log", "Persimmon Log")
    wd.lang(f"block.{NS}.stripped_persimmon_log", "Stripped Persimmon Log")
    wd.lang(f"block.{NS}.persimmon_planks", "Persimmon Planks")


# ------------------------------------------------------------------ leaves

FACES = ("north", "south", "east", "west", "up", "down")

# Where fruit sits, per arrangement: ("under", x, z) hangs from the underside; (face, along, height) pushes out of a side,
# `along` measured the way the face's own left-to-right runs for someone looking at it from the north or the west.
ARRANGEMENTS = {
    "": [("under", 3, 4), ("under", 10, 9), ("north", 11, 3), ("east", 5, 6), ("south", 4, 2), ("west", 10, 8)],
    "_b": [("under", 8, 3), ("under", 4, 11), ("north", 3, 7), ("east", 11, 2), ("south", 10, 9)],
}


FOLIAGE_DEFAULT = -12012264    # vanilla's foliage colour in the hand (BlockTintSources.foliage, items/oak_leaves.json)


def leaf_cube():
    """Grey leaves coloured by the biome: tintindex 0, as in vanilla's block/leaves. Fruit and blossom carry no tint."""
    return {"from": [0, 0, 0], "to": [16, 16, 16],
            "faces": {f: {"uv": [0, 0, 16, 16], "texture": "#leaves", "tintindex": 0, "cullface": f} for f in FACES}}


def blossom_shell():
    """The flowers: the same cube a quarter pixel larger, so they stand off the leaves instead of being printed on them."""
    return {"from": [-0.25, -0.25, -0.25], "to": [16.25, 16.25, 16.25],
            "faces": {f: {"uv": [0, 0, 16, 16], "texture": "#blossom"} for f in FACES}}


def fruit_box(where, a, b, size):
    """One fruit, `size` pixels across, sunk one pixel into the leaves so it is held by them."""
    s = size
    if where == "under":
        frm, to = [a, 1 - s, b], [a + s, 1, b + s]
    elif where == "north":
        frm, to = [a, b, 1 - s], [a + s, b + s, 1]
    elif where == "south":
        frm, to = [a, b, 15], [a + s, b + s, 15 + s]
    elif where == "west":
        frm, to = [1 - s, b, a], [1, b + s, a + s]
    else:
        frm, to = [15, b, a], [15 + s, b + s, a + s]
    side = {"uv": [0, 0, s, s], "texture": "#fruit"}
    return {"from": frm, "to": to, "faces": {
        "north": side, "south": side, "east": side, "west": side,
        "up": {"uv": [4, 0, 4 + s, s], "texture": "#fruit"}, "down": {"uv": [8, 0, 8 + s, s], "texture": "#fruit"}}}


def persimmon_leaves():
    base = {"particle": tex("persimmon_foliage"), "leaves": tex("persimmon_foliage")}
    wd.block_model("persimmon_leaves_stage0", {"parent": "minecraft:block/block", "textures": base, "elements": [leaf_cube()]})
    wd.block_model("persimmon_leaves_stage1", {"parent": "minecraft:block/block",
                                               "textures": dict(base, blossom=tex("persimmon_blossom")),
                                               "elements": [leaf_cube(), blossom_shell()]})
    for stage, fruit, size in ((2, "persimmon_fruit_green", 3), (3, "persimmon_fruit_ripe", 4)):
        for suffix, spots in ARRANGEMENTS.items():
            wd.block_model(f"persimmon_leaves_stage{stage}{suffix}", {
                "parent": "minecraft:block/block", "textures": dict(base, fruit=tex(fruit)),
                "elements": [leaf_cube()] + [fruit_box(where, a, b, size) for where, a, b in spots]})

    def turned(stage):
        out = []
        for suffix in ARRANGEMENTS:
            for y in (0, 90, 180, 270):
                v = {"model": tex(f"persimmon_leaves_stage{stage}{suffix}")}
                if y:
                    v["y"] = y
                out.append(v)
        return out

    wd.blockstate("persimmon_leaves", {"variants": {
        "fruit=0": {"model": tex("persimmon_leaves_stage0")},
        "fruit=1": {"model": tex("persimmon_leaves_stage1")},
        "fruit=2": turned(2),
        "fruit=3": turned(3)}})
    wd.write(os.path.join(wd.ASSETS, "items", "persimmon_leaves.json"), {"model": {
        "type": "minecraft:model", "model": tex("persimmon_leaves_stage3"),
        "tints": [{"type": "minecraft:constant", "value": FOLIAGE_DEFAULT}]}})


def persimmon_sapling():
    wd.block_model("persimmon_sapling", {"parent": "minecraft:block/cross", "textures": {"cross": tex("persimmon_sprout")}})
    wd.blockstate("persimmon_sapling", {"variants": {f"stage={s}": {"model": tex("persimmon_sapling")} for s in (0, 1)}})
    wd.item_model("persimmon_sapling", {"parent": "minecraft:item/generated", "textures": {"layer0": tex("persimmon_sprout")}})
    wd.item_def("persimmon_sapling", f"{NS}:item/persimmon_sapling")


def persimmon_shape():
    """26.3 keeps configured features under worldgen/feature (Registries.FEATURE); grown by goods/PersimmonTree.GROWER."""
    def uniform(lo, hi):
        return {"type": "minecraft:uniform", "min_inclusive": lo, "max_inclusive": hi}

    wd.write(os.path.join(wd.DATA, "worldgen", "feature", "persimmon_tree.json"), {
        "type": "minecraft:tree",
        "below_trunk_provider": "minecraft:soil_beneath_tree",
        "decorators": [],
        "foliage_placer": {"type": "minecraft:blob_foliage_placer", "height": 3, "offset": 0, "radius": 2},
        "foliage_provider": {"id": f"{NS}:persimmon_leaves",
                             "properties": {"distance": "7", "fruit": "0", "persistent": "false", "waterlogged": "false"}},
        "ignore_vines": True,
        "minimum_size": {"type": "minecraft:two_layers_feature_size", "upper_size": 2},
        "trunk_placer": {
            "type": "minecraft:cherry_trunk_placer", "base_height": 5, "height_rand_a": 1, "height_rand_b": 0,
            "branch_count": {"type": "minecraft:weighted_list", "distribution": [{"data": 2, "weight": 2}, {"data": 3, "weight": 1}]},
            "branch_horizontal_length": uniform(2, 3),
            # a plain min/max pair (UniformInt), at least one apart, as in vanilla's cherry.json
            "branch_start_offset_from_top": {"min_inclusive": -3, "max_inclusive": -2},
            "branch_end_offset_from_top": uniform(-1, 0)},
        "trunk_provider": {"id": f"{NS}:persimmon_log", "properties": {"axis": "y"}}})


def persimmon_tree():
    persimmon_wood()
    persimmon_leaves()
    persimmon_sapling()
    persimmon_shape()
    wd.write_lang()


# ------------------------------------------------------------------ drying rack

BAMBOO, BAMBOO_END, LASHING, CORD = "#bamboo", "#end", "#lashing", "#cord"
HOOKS = (3.5, 6.5, 9.5, 12.5)          # goods/client/DryingRackRenderer.HOOK_X
CROSS_Y = 10.5                         # where the two legs of a frame cross
LEAN = 22.5                            # degrees each leg leans from upright
POLE = (13.55, 15.05)                  # the pole's underside and top, cradled in the forks


def culm(frm, to, along, rotation=None):
    """A length of bamboo running along `along`; the culms on the sheet run up it, so faces across them are turned."""
    (x0, y0, z0), (x1, y1, z1) = frm, to
    dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
    faces = {}
    if along == "y":
        for f, w in (("north", dx), ("south", dx), ("east", dz), ("west", dz)):
            faces[f] = {"uv": [0, 0, r3(w), r3(min(dy, 16))], "texture": BAMBOO}
        for f in ("up", "down"):
            faces[f] = {"uv": [0, 0, r3(dx), r3(dz)], "texture": BAMBOO_END}
    elif along == "x":
        for f, w in (("north", dy), ("south", dy), ("up", dz), ("down", dz)):
            faces[f] = {"uv": [0, 0, r3(w), r3(min(dx, 16))], "texture": BAMBOO, "rotation": 90}
        for f in ("east", "west"):
            faces[f] = {"uv": [0, 0, r3(dz), r3(dy)], "texture": BAMBOO_END}
    else:
        for f, w in (("east", dy), ("west", dy)):
            faces[f] = {"uv": [0, 0, r3(w), r3(min(dz, 16))], "texture": BAMBOO, "rotation": 90}
        for f in ("up", "down"):
            faces[f] = {"uv": [0, 0, r3(dx), r3(min(dz, 16))], "texture": BAMBOO}
        for f in ("north", "south"):
            faces[f] = {"uv": [0, 0, r3(dx), r3(dy)], "texture": BAMBOO_END}
    el = {"from": [r3(v) for v in frm], "to": [r3(v) for v in to], "faces": faces}
    if rotation:
        el["rotation"] = rotation
    return el


def wrap(frm, to, texture):
    (x0, y0, z0), (x1, y1, z1) = frm, to
    faces = {}
    for f, (w, h) in (("north", (x1 - x0, y1 - y0)), ("south", (x1 - x0, y1 - y0)), ("east", (z1 - z0, y1 - y0)),
                      ("west", (z1 - z0, y1 - y0)), ("up", (x1 - x0, z1 - z0)), ("down", (x1 - x0, z1 - z0))):
        faces[f] = {"uv": [0, 0, r3(w), r3(h)], "texture": texture}
    return {"from": [r3(v) for v in frm], "to": [r3(v) for v in to], "faces": faces}


def rack_elements():
    cos = math.cos(math.radians(LEAN))
    tan = math.tan(math.radians(LEAN))
    below = CROSS_Y / cos                  # leg length from the crossing down to the ground
    above = (15.9 - CROSS_Y) / cos         # and on up past the pole
    out = []
    for x_out, x_mid, x_in in ((0.25, 1.5, 2.75), (15.75, 14.5, 13.25)):
        lo, hi = sorted((x_out, x_mid))
        lo2, hi2 = sorted((x_mid, x_in))
        left, right = min(lo, lo2), max(hi, hi2)
        centre = (left + right) / 2.0
        # the two legs stand side by side and lean opposite ways, crossing at CROSS_Y
        for (a, b), angle in (((lo, hi), LEAN), ((lo2, hi2), -LEAN)):
            out.append(culm((a, CROSS_Y - below, 7.25), (b, CROSS_Y + above, 8.75), "y",
                            {"origin": [r3((a + b) / 2.0), CROSS_Y, 8], "axis": "x", "angle": angle}))
        out.append(wrap((left - 0.15, CROSS_Y - 0.8, 7.0), (right + 0.15, CROSS_Y + 0.8, 9.0), LASHING))
        # a short tie between the legs low down
        reach = (CROSS_Y - 3.5) * tan
        out.append(culm((centre - 0.5, 3.0, 8 - reach), (centre + 0.5, 4.0, 8 + reach), "z"))
    out.append(culm((0, POLE[0], 7.25), (16, POLE[1], 8.75), "x"))
    # a low rail on either side, tied to the legs
    rail_y = 2.2
    rail_z = (CROSS_Y - (rail_y + 0.5)) * tan
    for side in (-1, 1):
        z = 8 + side * rail_z
        out.append(culm((1.5, rail_y, z - 0.5), (14.5, rail_y + 1.0, z + 0.5), "x"))
    for hx in HOOKS:
        out.append(wrap((hx - 0.5, POLE[0] - 0.2, 7.05), (hx + 0.5, POLE[1] + 0.2, 8.95), CORD))
        out.append(wrap((hx - 0.25, 11.6, 7.75), (hx + 0.25, POLE[0] - 0.2, 8.25), CORD))
    return out



def handmade(rel):
    """True when tools/handmade.txt lists this file (relative to ModSource/): a Blockbench build owns it then."""
    listed = os.path.join(os.path.dirname(os.path.abspath(__file__)), "handmade.txt")
    with open(listed, encoding="utf-8") as f:
        return rel in {line.strip() for line in f if line.strip() and not line.startswith("#")}


def drying_rack():
    # the model is built in Blockbench now (tools/models/blocks/blockbench/drying_rack.js); only the blockstate is written here
    if not handmade("src/main/resources/assets/bleachmod/models/block/drying_rack.json"):
        drying_rack_model()
    variants = {}
    for facing, y in (("north", 0), ("east", 90), ("south", 180), ("west", 270)):
        v = {"model": tex("drying_rack")}
        if y:
            v["y"] = y
        variants[f"facing={facing}"] = v
    wd.blockstate("drying_rack", {"variants": variants})


def drying_rack_model():
    wd.block_model("drying_rack", {
        "parent": "minecraft:block/block", "ambientocclusion": False,
        "textures": {"particle": tex("drying_rack_bamboo"), "bamboo": tex("drying_rack_bamboo"),
                     "end": tex("drying_rack_bamboo_end"), "lashing": tex("drying_rack_lashing"), "cord": tex("drying_rack_rope")},
        "elements": rack_elements()})


def main():
    persimmon_tree()
    drying_rack()
    print("persimmon_data: wrote the persimmon tree's blocks and the drying rack")


if __name__ == "__main__":
    main()
