"""Generates the mod's standard item and block tags, and the grouping tags the creative tabs read.

Run from anywhere:  python ModSource/tools/gen_tags.py        (exit code 1 when a check fails)

What it does
  * Merges entries into data/<ns>/tags/{item,block}/<path>.json. Existing entries (written by other lanes or by hand)
    are never dropped or reordered; new ones are appended. Running it twice changes nothing.
  * Checks, before writing anything:
      - every bleachmod id it writes is registered: items from assets/bleachmod/items/*.json, blocks from
        assets/bleachmod/blockstates/*.json (cross-checked against en_us.json), so a typo cannot become a load error;
      - every minecraft: tag it writes or references exists in vanilla 26.3
        (References/ModdingDocs/minecraft-sources-26.3/data/minecraft/tags), and every c: tag exists in NeoForge 26.3
        (References/ModdingDocs/neoforge-sources-26.3/data/c/tags) or is a material sub-tag of a convention parent
        (c:ores/<x>, c:ingots/<x>, ...);
      - the creative grouping tags (GROUPS) are disjoint, so an item lands in exactly one creative tab;
      - every item the creative tabs show is in some group (a warning: the game still files it in a "misc" bucket).
  * Reports solid blocks missing from minecraft:blocks_motion_no_leaves (directly or through a vanilla parent tag such
    as #minecraft:planks) and blocks with no mineable tag.

The grouping tags (bleachmod:armor_sets, bleachmod:hollow_drops, ...) are listed in the order the creative tab shows
them; com.bleachmod.core.CreativeShelves maps each group to its tab. Keep the two in step.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.normpath(os.path.join(HERE, "..", "src", "main", "resources"))
DATA = os.path.join(RES, "data")
ASSETS = os.path.join(RES, "assets", "bleachmod")
DOCS = os.path.normpath(os.path.join(HERE, "..", "..", "References", "ModdingDocs"))
VANILLA_TAGS = os.path.join(DOCS, "minecraft-sources-26.3", "data")
NEOFORGE_TAGS = os.path.join(DOCS, "neoforge-sources-26.3", "data")

# Files other agents own: never written here.
FORBIDDEN = {
    os.path.join(DATA, "bleachmod", "tags", "block", "cero_proof.json"),
}
FORBIDDEN_DIRS = [os.path.join(DATA, "c", "tags", "entity_type")]

# c: sub-tags a mod may add per material (c:ores/reishi ...), by the NeoForge naming convention.
C_MATERIAL_PARENTS = {"ores", "ingots", "gems", "raw_materials", "storage_blocks", "dusts", "nuggets", "crops", "seeds"}

# Items registered but deliberately not in any creative tab (projectile display items, bows given by the Quincy Cross).
NOT_IN_TABS = {
    "getsuga_tensho", "getsuga_tensho_black", "cero", "cero_green", "cero_black", "acid_spit", "leech_bomb", "ice_dragon",
    "ryusenka", "flame_wave", "nake", "hikotsu_taiho", "raikoben_missile", "heilig_pfeil", "bringer_blast",
    "bringer_blade", "bala", "luz_de_la_luna", "kojaku", "ginrei_kojaku", "shakkaho",
}


def ids(text):
    return text.split()


# ====================================================================================================== creative groups
# Order inside each list = order in the creative tab. Sets are listed head to feet; a material next to its raw and
# refined forms; a sword's forms in release order (that one is the Combat lane's #bleachmod:zanpakuto).
GROUPS = {
    # -- tab "zanpakuto": #bleachmod:zanpakuto (Combat), then these
    "weapons": ids("bokken training_dummy bone_knife bone_spear sekkiseki_dagger shunko_wraps sekkiseki_buckler"),
    "mining_tools": ids("spirit_steel_pickaxe spirit_steel_axe spirit_steel_shovel spirit_steel_hoe "
                        "bone_pickaxe bone_axe bone_shovel"),
    # -- tab "armour"
    "armor_sets": ids(
        "shihakusho_kosode shihakusho_hakama shihakusho_waraji "
        "academy_kosode academy_hakama "
        "captains_haori "
        "onmitsu_hood onmitsu_garb onmitsu_leggings onmitsu_tabi "
        "kido_hood kido_robe kido_sash "
        "royal_guard_robe royal_guard_hakama royal_guard_zori "
        "tentoken "
        "bone_helm bone_cuirass bone_greaves bone_sabatons "
        "adjuchas_mask adjuchas_mantle adjuchas_leggings adjuchas_claws "
        "hierro_helm hierro_cuirass hierro_greaves hierro_sabatons "
        "arrancar_jacket arrancar_hakama "
        "menos_cloak hollow_mask crown_of_hueco_mundo"),
    "trinkets": ids(
        "substitute_badge lieutenants_badge kenpachi_eyepatch kenpachi_bells hogyoku "
        "bone_charm reishi_ward soul_chain_link gigai_charm sekkiseki_pendant limiter_seal fang_necklace "
        "chappy_keychain mask_fragment_charm omamori reiatsu_weights "
        "espada_sigil_6 espada_sigil_5 espada_sigil_4 espada_sigil_1"),
    # -- tab "paths"
    "quincy_gear": ids(
        "quincy_cross kojaku ginrei_kojaku seele_schneider spirit_arrow_quiver "
        "ginto ginto_filled ginto_heizen ginto_gritz ginto_wolke ginto_sprenger "
        "quincy_mantle quincy_tunic quincy_trousers"),
    "fullbring_gear": ids("memento fullbring_focus"),
    # -- tab "forging"
    "forging_materials": ids(
        "reishi_ore deepslate_reishi_ore reishi_dust reishi_crystal reishi_crystal_block condensed_reishi "
        "pure_reishi_core reishi_geode reishi_geode_shell "
        "sekkiseki_ore raw_sekkiseki sekkiseki_shard "
        "soul_silver_ore deepslate_soul_silver_ore raw_soul_silver raw_soul_silver_block soul_silver_ingot soul_silver_block "
        "negacion_ore negacion_crystal negacion_crystal_block "
        "hierro_ore raw_hierro hierro_plate "
        "raw_spirit_steel spirit_steel_ingot spirit_steel_block "
        "menos_ember quartz_sap spirit_thread tempering_stone"),
    "forge_equipment": ids("soul_forge forge_anvil forge_heart forge_brick bellows quench_trough forge_tongs "
                           "soul_forge_hammer fang_whetstone sewing_kit"),
    "forge_workpieces": ids(
        "temper_billet_1 temper_billet_2 temper_billet_3 temper_billet_4 temper_billet_5 asauchi_billet "
        "temper_plate_1 temper_plate_2 temper_plate_3 temper_plate_4 temper_plate_5 "
        "tsuba_blank tsuba hilt_wrap_blank hilt_wrap menuki_blank menuki "
        "spirit_steel_pickaxe_blank spirit_steel_axe_blank spirit_steel_shovel_blank spirit_steel_hoe_blank"),
    "hollow_drops": ids("hollow_fragment hollow_mask_shard menos_shard adjuchas_fang vasto_core gillian_mask_plate "
                        "adjuchas_horn adjuchas_pelt menos_hide_bundle shrieker_leech acidwire_gland"),
    # -- tab "kitchen"
    "farming": ids("rice daikon azuki_beans soybeans tea_leaves healing_herb persimmon_sapling persimmon_leaves moon_lily"),
    "foods": ids("cooked_rice onigiri bento_box bento miso_soup tofu takuan dried_daikon persimmon dried_persimmon "
                 "anko mochi daifuku ohagi dango taiyaki amanatto royal_feast water_jug sake_gourd candy_jar "
                 "spirit_koi grilled_spirit_koi rukon_ayu salted_ayu"),
    "teas": ids("dried_tea roasted_tea dried_persimmon_leaves lunar_tea_leaves green_tea lunar_tea "
                "cup_of_green_tea cup_of_hojicha cup_of_kakinoha_tea cup_of_lunar_tea cup_of_medicinal_tea cup_of_bitter_tea"),
    "kitchenware": ids("drying_rack iron_kettle unfired_teapot teapot unfired_tea_cup tea_cup"),
    "medicine": ids("dried_healing_herb bandage healing_salve antidote kaido_field_kit moon_salve squad_four_satchel"),
    # -- tab "building"
    "building_blocks": ids(
        "pine_log pine_wood stripped_pine_log stripped_pine_wood pine_planks pine_stairs pine_slab pine_fence "
        "pine_fence_gate pine_door pine_trapdoor pine_leaves pine_sapling "
        "persimmon_log stripped_persimmon_log persimmon_planks "
        "rukon_planks engawa_planks "
        "blue_kawara_tiles blue_kawara_tile_stairs blue_kawara_tile_slab "
        "orange_kawara_tiles orange_kawara_tile_stairs orange_kawara_tile_slab "
        "seireitei_wall seireitei_floor seireitei_roof sekkiseki sekkiseki_bricks sekkiseki_bars "
        "soul_grass soul_dirt hueco_sand hueco_sandstone hueco_rock las_noches_stone quartz_tree_log quartz_tree_branch "
        # the decoration and building-material set (world/DecorationBlocks.java, tools/decor_data.py)
        "seireitei_wall_stairs seireitei_wall_slab seireitei_low_wall seireitei_bricks seireitei_brick_stairs "
        "seireitei_brick_slab seireitei_brick_wall seireitei_pillar chiseled_seireitei_wall seireitei_floor_stairs "
        "seireitei_floor_slab seireitei_roof_stairs seireitei_roof_slab sekkiseki_brick_stairs sekkiseki_brick_slab "
        "sekkiseki_brick_wall timbered_plaster namako_wall "
        "rukon_stairs rukon_slab rukon_fence thatch thatch_stairs thatch_slab earthen_plaster earthen_plaster_stairs "
        "earthen_plaster_slab earthen_plaster_wall "
        "hueco_sandstone_stairs hueco_sandstone_slab hueco_sandstone_wall smooth_hueco_sandstone "
        "smooth_hueco_sandstone_stairs smooth_hueco_sandstone_slab cut_hueco_sandstone cut_hueco_sandstone_slab "
        "chiseled_hueco_sandstone "
        "hueco_rock_stairs hueco_rock_slab hueco_rock_wall polished_hueco_rock polished_hueco_rock_stairs "
        "polished_hueco_rock_slab hueco_rock_bricks hueco_rock_brick_stairs hueco_rock_brick_slab hueco_rock_brick_wall "
        "las_noches_stone_stairs las_noches_stone_slab las_noches_stone_wall las_noches_bricks las_noches_brick_stairs "
        "las_noches_brick_slab las_noches_brick_wall las_noches_pillar chiseled_las_noches_stone las_noches_tiles "
        "bone_bricks bone_brick_stairs bone_brick_slab bone_brick_wall "
        "quincy_stone quincy_stone_stairs quincy_stone_slab quincy_stone_wall quincy_bricks quincy_brick_stairs "
        "quincy_brick_slab quincy_brick_wall quincy_pillar quincy_cross_tile "
        "asphalt asphalt_slab lined_asphalt"),
    "furnishings": ids(
        "shoji_door shoji_screen fusuma_door tatami zabuton tea_table meditation_mat bonsai koi_pond_basin "
        "stone_lantern paper_lantern spirit_lantern reishi_lamp negacion_lamp division_banner zanpakuto_stand "
        "kon_plush hide_bedroll hooleer_watcher "
        "pine_lattice bamboo_blind hanging_scroll andon tansu scroll_shelf sake_barrel stepping_stones rice_bale "
        "straw_mat clay_jar bone_pile dagashi_shelf shop_signboard noren "
        "gotei_banner quincy_banner las_noches_banner urahara_shop_banner shiba_banner substitute_banner "
        "hell_butterfly_banner"),
    # -- tab "artifacts"
    "travel": ids("hell_butterfly garganta_shard senkaimon_frame senkaimon_lintel senkaimon_threshold reishukaku "
                  "spirit_paper converter_core reishi_converter kakaku_cannon recall_talisman reiraku_compass denreishinki"),
    "soul_reaper_tools": ids("soul_handbook name_slip soul_candy kikanshinki reiatsu_goggles tenshintai mod_soul_pill caja_negacion "
                             "sekkiseki_cuffs soul_glove summoning_brazier healing_spring reforging_pool "
                             "spirit_koi_bucket rukon_ayu_bucket"),
    "currency": ids("kan_coin kan_string kan_ingot"),
    "baits": ids("hollow_bait gillian_bait adjuchas_bait keyed_hollow_bait"),
    "relics": ids("grand_fisher_lure hooleer_eye runuganga_heart vasto_crown_shard vasto_shark_tooth vasto_wing_bone "
                  "vasto_horn vasto_pale_mask exile_key privaron_number_103 privaron_number_105 privaron_number_107"),
    "trophies": ["#bleachmod:hollow_masks"],
    "dungeon_blocks": ids("pit_gong vault_seal vault_stone"),
}
# The tags CreativeShelves reads, in addition to GROUPS (owned by other lanes; read only).
READ_ONLY_GROUPS = {"zanpakuto"}

# ====================================================================================================== standard tags
ITEM_TAGS = {
    # vanilla: weapons and tools
    "minecraft:swords": ["bokken"],
    # Armour slot tags are deliberately NOT written: in 26.3 #minecraft:trimmable_armor = the four slot tags, and trims
    # are untested under the 3D armour layer. The enchantable tags below give the same enchantments without trims.
    "minecraft:enchantable/head_armor": ids("onmitsu_hood kido_hood bone_helm adjuchas_mask hierro_helm "
                                            "quincy_mantle crown_of_hueco_mundo"),
    "minecraft:enchantable/chest_armor": ids("shihakusho_kosode academy_kosode captains_haori onmitsu_garb kido_robe "
                                             "royal_guard_robe tentoken bone_cuirass adjuchas_mantle hierro_cuirass "
                                             "arrancar_jacket menos_cloak quincy_tunic"),
    "minecraft:enchantable/leg_armor": ids("shihakusho_hakama academy_hakama onmitsu_leggings kido_sash royal_guard_hakama "
                                           "bone_greaves adjuchas_leggings hierro_greaves arrancar_hakama quincy_trousers"),
    "minecraft:enchantable/foot_armor": ids("shihakusho_waraji onmitsu_tabi royal_guard_zori bone_sabatons "
                                            "adjuchas_claws hierro_sabatons"),
    # bone knife and spear set an enchantability (CombatItems) but sit in no weapon tag, so books never applied
    "minecraft:enchantable/melee_weapon": ids("bone_knife bone_spear"),
    "minecraft:enchantable/durability": ids("bone_knife bone_spear") + ["#bleachmod:armor_sets_enchantable"],
    "minecraft:enchantable/equippable": ["#bleachmod:armor_sets_enchantable"],
    "minecraft:beacon_payment_items": ids("soul_silver_ingot spirit_steel_ingot"),
    "minecraft:ores": ids("reishi_ore deepslate_reishi_ore sekkiseki_ore soul_silver_ore deepslate_soul_silver_ore "
                          "negacion_ore hierro_ore"),
    # common tags
    "c:tools/melee_weapon": ["#bleachmod:zanpakuto"] + ids("bokken bone_knife bone_spear sekkiseki_dagger shunko_wraps"),
    "c:tools/mining_tool": ids("spirit_steel_pickaxe spirit_steel_axe spirit_steel_shovel spirit_steel_hoe "
                               "bone_pickaxe bone_axe bone_shovel"),
    "c:tools/shield": ["sekkiseki_buckler"],
    "c:armors/humanoid": ["#bleachmod:armor_sets_enchantable"],
    "c:ores": ["hierro_ore"],
    "c:ores/hierro": ["hierro_ore"],
    "c:raw_materials": ["raw_hierro"],
    "c:raw_materials/hierro": ["raw_hierro"],
    "c:ingots": ["spirit_steel_ingot"],
    "c:ingots/spirit_steel": ["spirit_steel_ingot"],
    "c:storage_blocks": ["spirit_steel_block"],
    "c:storage_blocks/spirit_steel": ["spirit_steel_block"],
    "c:dusts": ["reishi_dust"],
    "c:dusts/reishi": ["reishi_dust"],
    "c:crops": ids("rice daikon azuki_beans soybeans tea_leaves healing_herb"),
    "c:crops/rice": ["rice"],
    "c:crops/daikon": ["daikon"],
    "c:crops/azuki_bean": ["azuki_beans"],
    "c:crops/soybean": ["soybeans"],
    "c:crops/tea_leaf": ["tea_leaves"],
    "c:crops/healing_herb": ["healing_herb"],
    "c:seeds": ids("rice azuki_beans soybeans"),
    "c:foods": ids("cooked_rice onigiri bento tofu takuan mochi anko royal_feast soul_candy"),
    "c:foods/fruit": ids("persimmon dried_persimmon"),
    "c:foods/vegetable": ids("daikon dried_daikon"),
    "c:foods/soup": ["miso_soup"],
    "c:foods/candy": ids("amanatto dango ohagi daifuku taiyaki"),
    "c:drinks/watery": ids("green_tea lunar_tea cup_of_green_tea cup_of_hojicha cup_of_kakinoha_tea cup_of_lunar_tea "
                           "cup_of_medicinal_tea cup_of_bitter_tea"),
    "c:drink_containing/bottle": ids("green_tea lunar_tea"),
    "c:stripped_logs": ["stripped_pine_log"],
    "c:stripped_woods": ["stripped_pine_wood"],
    "c:natural_logs": ["pine_log"],
    "c:natural_woods": ["pine_wood"],
    "c:fences/wooden": ["pine_fence"],
    "c:fence_gates/wooden": ["pine_fence_gate"],
    "c:sandstone/blocks": ["hueco_sandstone"],
    "c:sands": ["hueco_sand"],
    # the mod's own semantic groups that are not creative groups
    "bleachmod:armor_sets_enchantable": [],  # filled below from the four enchantable armour lists
}
for slot in ("head", "chest", "leg", "foot"):
    ITEM_TAGS["bleachmod:armor_sets_enchantable"] += ITEM_TAGS[f"minecraft:enchantable/{slot}_armor"]

PICKAXE_EXTRA = ["#bleachmod:mask_trophies"]
BLOCK_TAGS = {
    # mineable: every block that had none, by material (bone, ceramic and stone -> pickaxe; wood and paper -> axe)
    "bleachmod:mask_trophies": ids(
        "fishbone_d_mask hexapodus_mask acidwire_mask shrieker_mask grand_fisher_mask gillian_mask forest_gillian_mask "
        "evolving_gillian_mask hooleer_mask runuganga_mask adjuchas_grimmjow_mask adjuchas_shawlong_mask "
        "adjuchas_yylfordt_mask adjuchas_apacci_mask adjuchas_sung_sun_mask vasto_harribel_mask vasto_baraggan_mask "
        "vasto_ulquiorra_mask vasto_white_mask vasto_horned_mask"),
    "minecraft:mineable/pickaxe": PICKAXE_EXTRA + ids("hollow_bait gillian_bait adjuchas_bait keyed_hollow_bait "
                                                      "hooleer_watcher reishi_lamp bonsai teapot tea_cup"),
    "minecraft:mineable/axe": ids("paper_lantern division_banner zanpakuto_stand"),
    "minecraft:needs_stone_tool": ["spirit_steel_block"],
    # solid blocks with collision that no vanilla parent tag covers (lanterns and cauldron-likes, as vanilla does)
    "minecraft:blocks_motion_no_leaves": ids("iron_kettle healing_spring paper_lantern reishi_lamp spirit_lantern "
                                             "zanpakuto_stand"),
    "minecraft:beacon_base_blocks": ids("soul_silver_block spirit_steel_block reishi_crystal_block negacion_crystal_block"),
    "minecraft:ores": ids("reishi_ore deepslate_reishi_ore sekkiseki_ore soul_silver_ore deepslate_soul_silver_ore "
                          "negacion_ore hierro_ore"),
    "c:ores": ["hierro_ore"],
    "c:ores/hierro": ["hierro_ore"],
    "c:storage_blocks": ["spirit_steel_block"],
    "c:storage_blocks/spirit_steel": ["spirit_steel_block"],
    "c:stripped_logs": ["stripped_pine_log"],
    "c:stripped_woods": ["stripped_pine_wood"],
    "c:natural_logs": ["pine_log"],
    "c:natural_woods": ["pine_wood"],
    "c:fences/wooden": ["pine_fence"],
    "c:fence_gates/wooden": ["pine_fence_gate"],
    "c:sandstone/blocks": ["hueco_sandstone"],
    "c:sands": ["hueco_sand"],
}

# Blocks with no collision, or small props, that rightly stay out of blocks_motion (vanilla keeps flowers, crops,
# carpets, skulls, candles and portals out too). Everything else must resolve into the tag.
NOT_SOLID = set(ids(
    "azuki_crop daikon_crop rice_crop soybean_crop healing_herb_crop tea_bush moon_lily persimmon_sapling pine_sapling "
    "senkaimon_portal garganta_portal dangai_exit quartz_tree_branch division_banner "
    "hollow_bait gillian_bait adjuchas_bait keyed_hollow_bait "
    "tatami meditation_mat zabuton kon_plush tea_cup teapot "
    "straw_mat stepping_stones hanging_scroll shop_signboard noren gotei_banner quincy_banner las_noches_banner "
    "urahara_shop_banner shiba_banner substitute_banner hell_butterfly_banner") + BLOCK_TAGS["bleachmod:mask_trophies"])
# Blocks that rightly need no mineable tag: instant or near-instant to break by hand, cloth, or unbreakable.
NO_TOOL = set(ids(
    "azuki_crop daikon_crop rice_crop soybean_crop healing_herb_crop tea_bush moon_lily persimmon_sapling pine_sapling "
    "senkaimon_portal garganta_portal dangai_exit koryu pit_gong vault_seal vault_stone "
    "tatami meditation_mat zabuton kon_plush hide_bedroll negacion_lamp "
    "hanging_scroll noren gotei_banner quincy_banner las_noches_banner urahara_shop_banner shiba_banner "
    "substitute_banner hell_butterfly_banner"))


# ====================================================================================================== helpers
def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def entry_id(v):
    return v["id"] if isinstance(v, dict) else v


def full(v):
    """'pine_log' -> 'bleachmod:pine_log'; '#x:y' and 'x:y' unchanged."""
    if v.startswith("#") or ":" in v:
        return v
    return "bleachmod:" + v


def tag_file(root, tag, kind):
    ns, path = tag.split(":", 1)
    return os.path.join(root, ns, "tags", kind, *path.split("/")) + ".json"


def registered():
    items = {f[:-5] for f in os.listdir(os.path.join(ASSETS, "items")) if f.endswith(".json")}
    blocks = {f[:-5] for f in os.listdir(os.path.join(ASSETS, "blockstates")) if f.endswith(".json")}
    lang = load(os.path.join(ASSETS, "lang", "en_us.json"))
    named = {k.split(".", 2)[2] for k in lang if k.startswith(("item.bleachmod.", "block.bleachmod."))}
    return items, blocks, named


def tag_exists(tag, kind, ours):
    """True if a tag of this kind is defined by vanilla 26.3, NeoForge 26.3 (c:, neoforge:) or this mod."""
    ns, path = tag.split(":", 1)
    if ns == "minecraft":
        return os.path.isfile(tag_file(VANILLA_TAGS, tag, kind))
    if ns in ("c", "neoforge"):
        if os.path.isfile(tag_file(NEOFORGE_TAGS, tag, kind)):
            return True
        parent = path.split("/")[0]
        return ns == "c" and "/" in path and parent in C_MATERIAL_PARENTS
    if ns == "bleachmod":
        return (kind, tag) in ours or os.path.isfile(tag_file(DATA, tag, kind))
    return False


def resolve(tag, kind, seen=None):
    """Every plain id in a tag, through vanilla, NeoForge and this mod's files (all loaded packs merged)."""
    seen = seen if seen is not None else set()
    if tag in seen:
        return set()
    seen.add(tag)
    out = set()
    for root in (VANILLA_TAGS, NEOFORGE_TAGS, DATA):
        f = tag_file(root, tag, kind)
        if os.path.isfile(f):
            for v in load(f).get("values", []):
                v = entry_id(v)
                out |= resolve(v[1:], kind, seen) if v.startswith("#") else {v}
    return out


def merge(tag, kind, values):
    """Appends values to the tag file; returns the number of entries added."""
    path = tag_file(DATA, tag, kind)
    if path in FORBIDDEN or any(path.startswith(d) for d in FORBIDDEN_DIRS):
        raise SystemExit(f"refusing to write {path}: owned by another agent")
    data = load(path) if os.path.isfile(path) else {"values": []}
    have = {entry_id(v) for v in data.get("values", [])}
    added = 0
    for v in values:
        if v not in have:
            data.setdefault("values", []).append(v)
            have.add(v)
            added += 1
    if added or not os.path.isfile(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(data, fh, indent=2)
            fh.write("\n")
    return added


# ====================================================================================================== main
def main():
    items, blocks, named = registered()
    errors, warnings = [], []

    plan = [("item", "bleachmod:" + g, [full(v) for v in vals]) for g, vals in GROUPS.items()]
    plan += [("item", t, [full(v) for v in vals]) for t, vals in ITEM_TAGS.items()]
    plan += [("block", t, [full(v) for v in vals]) for t, vals in BLOCK_TAGS.items()]
    ours = {(kind, tag) for kind, tag, _ in plan}

    # 1. every id and every tag name must exist
    for kind, tag, vals in plan:
        if not tag_exists(tag, kind, ours):
            errors.append(f"{kind} tag {tag} does not exist in 26.3 (vanilla / NeoForge data) and is not ours")
        for v in vals:
            if v.startswith("#"):
                if not tag_exists(v[1:], kind, ours):
                    errors.append(f"{kind} tag {tag}: referenced tag {v} does not exist")
                continue
            ns, path = v.split(":", 1)
            if ns != "bleachmod":
                continue
            pool = items if kind == "item" else blocks
            if path not in pool:
                errors.append(f"{kind} tag {tag}: bleachmod:{path} is not a registered {kind}")
            elif path not in named:
                warnings.append(f"bleachmod:{path} has no lang entry")

    # 2. creative groups are disjoint, and cover every item the tabs show
    owner = {}
    for g in list(GROUPS) + sorted(READ_ONLY_GROUPS):
        if g in GROUPS:
            members = set()
            for v in GROUPS[g]:
                members |= resolve(v[1:], "item") if v.startswith("#") else {full(v)}
        else:
            members = resolve("bleachmod:" + g, "item")
        for m in members:
            if m in owner:
                errors.append(f"{m} is in two creative groups: {owner[m]} and {g}")
            owner[m] = g
    tabbed = {i for i in items if i not in NOT_IN_TABS and not i.endswith("_spawn_egg")}
    for i in sorted(tabbed):
        if "bleachmod:" + i not in owner:
            warnings.append(f"bleachmod:{i} is in no creative group (the game files it under misc)")

    if errors:
        print("gen_tags: FAILED\n  " + "\n  ".join(errors))
        return 1

    # 3. write
    total = 0
    for kind, tag, vals in plan:
        n = merge(tag, kind, vals)
        total += n
        if n:
            print(f"  + {n:3d}  {kind:5s} {tag}")

    # 4. block checks after writing (they read the merged files)
    motion = resolve("minecraft:blocks_motion_no_leaves", "block") | resolve("minecraft:leaves", "block")
    for b in sorted(blocks):
        if "bleachmod:" + b not in motion and b not in NOT_SOLID:
            warnings.append(f"block bleachmod:{b} is not in #minecraft:blocks_motion (add it or list it in NOT_SOLID)")
    tooled = set()
    for t in ("pickaxe", "axe", "shovel", "hoe"):
        tooled |= resolve("minecraft:mineable/" + t, "block")
    for b in sorted(blocks):
        if "bleachmod:" + b not in tooled and b not in NO_TOOL:
            warnings.append(f"block bleachmod:{b} has no mineable tag (add one or list it in NO_TOOL)")

    for w in warnings:
        print("  warning: " + w)
    counts = {g: len(v) for g, v in GROUPS.items()}
    print(f"gen_tags: {total} entries added; {len(GROUPS)} creative groups ({sum(counts.values())} entries); "
          f"{len(warnings)} warnings")
    return 0


if __name__ == "__main__":
    sys.exit(main())
