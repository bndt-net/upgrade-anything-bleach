"""Chest loot audit for the Upgrade Anything pack (Bleach mod + Upgrade Arsenal).

Reads every chest loot table of both projects, adds the pools that Java code appends at load time
(Upgrade Arsenal's LootTableLoadEvent handlers, transcribed below in CODE_POOLS) and the Bleach global loot
modifiers (neoforge:add_table), and computes exactly, per chest:

  * P(at least one) of each item, and of each power tier;
  * the expected count of each item;
  * per site (chests per site x chance), and "sites to visit" for a 50% and a 90% chance of at least one.

Model: a pool's rolls are independent; an entry's weight takes part only when its own random_chance holds
(as LootPoolEntryContainer.expand does in 26.3); a nested table entry gives its own P(at least one) and
expected count per roll; uniform counts are inclusive integers. neoforge:conditions (registered) are assumed
true. Luck is 0. Within one roll an item can come from only one entry, so per-roll probabilities add.

Deterministic, no randomness. Usage:
  python ModSource/tools/loot_audit.py              print the report (markdown)
  python ModSource/tools/loot_audit.py --out FILE   also write it to FILE
  python ModSource/tools/loot_audit.py --items      list every item with its best chest chance (for tiering)
"""
import json
import math
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.normpath(os.path.join(HERE, "..", ".."))
ROOTS = {
    "bleachmod": os.path.join(PROJECT, "ModSource", "src", "main", "resources", "data", "bleachmod"),
    "upgradearsenal": os.path.join(PROJECT, "UpgradeArsenal", "src", "main", "resources", "data", "upgradearsenal"),
}

# ----------------------------------------------------------------------------------------------- tiers
# T1 never random loot (discipline 10 and design), T2 top tier (endgame power on its own),
# T3 progression keys and strong mid tier, T4 mid tier, T5 materials and consumables (not tracked per item).
NEVER = "T1 never-loot"
TOP = "T2 top"
KEY = "T3 key"
MID = "T4 mid"
TIER_ORDER = [NEVER, TOP, KEY, MID]

TIERS = {}


def tier(t, *ids):
    for i in ids:
        TIERS[i] = t


# Bleach: earned things (discipline 10). A chest that the design names as the source is listed in ALLOWED.
tier(NEVER, "bleachmod:zanpakuto_sealed", "bleachmod:zangetsu", "bleachmod:tensa_zangetsu", "bleachmod:hollow_mask",
     "bleachmod:hell_butterfly", "bleachmod:garganta_shard", "bleachmod:hogyoku")
# Bleach top tier: boss trophies and endgame cores.
tier(TOP, "bleachmod:vasto_core", "bleachmod:vasto_crown_shard", "bleachmod:pure_reishi_core", "bleachmod:tenshintai",
     "bleachmod:espada_sigil", "bleachmod:reishukaku", "bleachmod:royal_feast", "bleachmod:reforging_pool")
# Bleach keys: path starters and growth.
tier(KEY, "bleachmod:asauchi", "bleachmod:quincy_cross", "bleachmod:memento", "bleachmod:substitute_badge",
     "bleachmod:converter_core", "bleachmod:tempering_stone", "bleachmod:name_slip", "bleachmod:kenpachi_bells",
     "bleachmod:kenpachi_eyepatch", "bleachmod:captains_haori", "bleachmod:lieutenant_badge")
tier(MID, "bleachmod:adjuchas_fang", "bleachmod:adjuchas_horn", "bleachmod:seele_schneider", "bleachmod:spirit_steel_ingot",
     "bleachmod:gigai_charm", "bleachmod:mod_soul_pill", "bleachmod:reishi_ward")

# Upgrade Arsenal.
tier(TOP, "upgradearsenal:sukuna_finger", "upgradearsenal:gojo_blindfold", "upgradearsenal:infinite_void_shard",
     "upgradearsenal:thunder_spear", "upgradearsenal:fate_die", "upgradearsenal:omen_die",
     "minecraft:enchanted_golden_apple", "minecraft:netherite_ingot", "minecraft:elytra", "minecraft:totem_of_undying",
     "minecraft:netherite_upgrade_smithing_template", "minecraft:nether_star", "minecraft:netherite_block",
     "minecraft:netherite_sword", "minecraft:netherite_chestplate", "minecraft:netherite_helmet",
     "minecraft:netherite_leggings", "minecraft:netherite_boots", "minecraft:netherite_pickaxe", "minecraft:netherite_axe")
tier(KEY, "upgradearsenal:clouded_iris", "minecraft:diamond_block", "minecraft:golden_apple")
tier(MID, "minecraft:diamond", "upgradearsenal:broken_odm_gear", "upgradearsenal:ultrahard_blade")

# Upgrade Arsenal by item rarity in its Java (ModItems, Sorcery, Titans, CursedTools, Artifacts...): EPIC is top tier
# unless listed above, RARE arsenal gear is a key-tier find, UNCOMMON gear is mid tier.
tier(TOP, "upgradearsenal:mjolnir", "upgradearsenal:thor_helmet", "upgradearsenal:thor_chestplate",
     "upgradearsenal:thor_leggings", "upgradearsenal:thor_boots", "upgradearsenal:orbital_beacon",
     "upgradearsenal:meteor_staff", "upgradearsenal:titan_hammer", "upgradearsenal:singularity_orb",
     "upgradearsenal:dragon_cannon", "upgradearsenal:chrono_watch", "upgradearsenal:phoenix_charm",
     "upgradearsenal:colossus_sigil", "upgradearsenal:reaper_sigil", "upgradearsenal:titan_sigil",
     "upgradearsenal:cursed_womb", "upgradearsenal:hunters_awakening", "upgradearsenal:inverted_spear_of_heaven",
     "upgradearsenal:playful_cloud", "upgradearsenal:split_soul_katana", "upgradearsenal:six_eyes",
     "upgradearsenal:sukuna_last_finger", "upgradearsenal:prison_realm", "upgradearsenal:kamutoke",
     "upgradearsenal:okkotsu_katana", "upgradearsenal:executioner_sword", "upgradearsenal:toji_chain",
     "upgradearsenal:titan_serum_base", "upgradearsenal:female_titan_crystal", "upgradearsenal:founding_bone_fragment",
     "upgradearsenal:ascension_seal", "upgradearsenal:king_of_curses_mark", "upgradearsenal:voidite_helmet",
     "upgradearsenal:voidite_chestplate", "upgradearsenal:voidite_leggings", "upgradearsenal:voidite_boots",
     "upgradearsenal:voidite_sword", "upgradearsenal:voidite_block")
tier(KEY, "upgradearsenal:fate_die", "upgradearsenal:inferno_blade", "upgradearsenal:warp_blade",
     "upgradearsenal:vampire_scythe", "upgradearsenal:shadow_dagger", "upgradearsenal:midas_blade",
     "upgradearsenal:gravity_gauntlet", "upgradearsenal:wither_wand", "upgradearsenal:boom_stick",
     "upgradearsenal:arrowstorm_staff", "upgradearsenal:chain_rod", "upgradearsenal:frost_scepter",
     "upgradearsenal:renewal_staff", "upgradearsenal:pack_horn", "upgradearsenal:skyrunner_boots",
     "upgradearsenal:demolition_pickaxe", "upgradearsenal:prospector_pickaxe", "upgradearsenal:smelters_pickaxe",
     "upgradearsenal:timber_axe", "upgradearsenal:necro_staff", "upgradearsenal:golem_core",
     "upgradearsenal:chain_of_a_thousand_miles", "upgradearsenal:garuda", "upgradearsenal:gakuganji_guitar",
     "upgradearsenal:mei_mei_axe", "upgradearsenal:vow_charm_life", "upgradearsenal:voidite_ingot",
     "upgradearsenal:raw_voidite", "upgradearsenal:odm_gear", "upgradearsenal:curse_glasses",
     "upgradearsenal:cursed_corpse", "upgradearsenal:offering_dagon", "upgradearsenal:offering_hanami",
     "upgradearsenal:offering_jogo", "upgradearsenal:offering_mahito", "upgradearsenal:offering_toji")
tier(MID, "upgradearsenal:wall_staff", "upgradearsenal:grappling_hook", "upgradearsenal:pocket_ender_chest",
     "upgradearsenal:magnet", "upgradearsenal:excavator", "upgradearsenal:death_painting_womb",
     "upgradearsenal:mechamaru_cannon", "upgradearsenal:vow_charm_revealed", "upgradearsenal:split_soul_replica",
     "upgradearsenal:mythril_helmet", "upgradearsenal:mythril_chestplate", "upgradearsenal:mythril_leggings",
     "upgradearsenal:mythril_boots", "upgradearsenal:mythril_sword", "upgradearsenal:mythril_pickaxe",
     "upgradearsenal:mythril_axe", "upgradearsenal:mythril_hammer", "upgradearsenal:thunder_spear",
     "upgradearsenal:clouded_iris", "upgradearsenal:shifter_spinal_fluid", "upgradearsenal:greed_island_card",
     "minecraft:netherite_scrap", "minecraft:golden_apple", "minecraft:trident", "minecraft:heart_of_the_sea",
     "minecraft:diamond_chestplate", "minecraft:diamond_helmet", "minecraft:diamond_sword",
     "minecraft:diamond_leggings", "minecraft:diamond_boots", "minecraft:diamond_pickaxe", "minecraft:diamond_axe")
TIERS["minecraft:golden_apple"] = MID
TIERS["minecraft:diamond_block"] = KEY
TIERS["upgradearsenal:clouded_iris"] = MID
# Six Eyes ingredients: useless alone (Limitless users only, plus a nether star, netherite and two more rare parts).
TIERS["upgradearsenal:gojo_blindfold"] = KEY
TIERS["upgradearsenal:infinite_void_shard"] = KEY
# Reishukaku: the Kakaku Cannon's charge, one per Shiba House by design.
TIERS["bleachmod:reishukaku"] = KEY

# Prefix and suffix rules for families of ids, checked when an id is not in TIERS.
PATTERNS = [
    (NEVER, lambda i: i.startswith("bleachmod:") and (i.endswith("_sealed") or i.endswith("_shikai")
                                                       or i.endswith("_bankai") or "zangetsu" in i)),
    (NEVER, lambda i: i.startswith("bleachmod:privaron_number") or i.startswith("bleachmod:espada_")),
    (TOP, lambda i: i.startswith("upgradearsenal:titan_serum_")),
    (TOP, lambda i: i.startswith("bleachmod:royal_guard_")),
    (TOP, lambda i: i.startswith("minecraft:netherite_") and i != "minecraft:netherite_scrap"),
]


def classify(item):
    if item in TIERS:
        return TIERS[item]
    for t, test in PATTERNS:
        if test(item):
            return t
    return None


# Chests the design names as the earned source of a T1 item: (table, item). Structures.md, Dimensions.md,
# Balance.md section 9: Hell Butterfly (Senkaimon Shrine, Dojo, Torii, Urahara Shop, Lost Expedition, Seireitei);
# Garganta Shard (Hollow Den, outpost, Menos Pit, Las Noches halls and vault, Privaron towers); Hogyoku (vault).
ALLOWED = {
    ("bleachmod:chests/senkaimon_shrine", "bleachmod:hell_butterfly"),
    ("bleachmod:chests/academy_dojo", "bleachmod:hell_butterfly"),
    ("bleachmod:chests/seireitei_archive", "bleachmod:hell_butterfly"),  # through its nested academy_dojo roll
    ("bleachmod:chests/torii_shrine", "bleachmod:hell_butterfly"),
    ("bleachmod:chests/urahara_shop", "bleachmod:hell_butterfly"),
    ("bleachmod:chests/lost_expedition", "bleachmod:hell_butterfly"),
    ("bleachmod:chests/seireitei_first_division", "bleachmod:hell_butterfly"),
    ("bleachmod:chests/hollow_den", "bleachmod:garganta_shard"),
    ("bleachmod:chests/las_noches_outpost", "bleachmod:garganta_shard"),
    ("bleachmod:chests/menos_pit", "bleachmod:garganta_shard"),
    ("bleachmod:chests/menos_rift", "bleachmod:garganta_shard"),
    ("bleachmod:chests/menos_rift", "bleachmod:hell_butterfly"),
    ("bleachmod:chests/las_noches_hall", "bleachmod:garganta_shard"),
    ("bleachmod:chests/las_noches_vault", "bleachmod:garganta_shard"),
    ("bleachmod:chests/privaron_tower", "bleachmod:garganta_shard"),
    ("bleachmod:chests/las_noches_vault", "bleachmod:hogyoku"),
}

# ----------------------------------------------------------------------------------------------- sites
# table -> (chests per site, site). From the structure code (Builder.chest, LasNochesLayouts, SoulSocietyLayouts,
# DungeonBuild*, LairDesigns, HxhDesigns*, cave and ruin NBT templates, TownPlan). "~" = inferred.
SITES = {
    "bleachmod:chests/abandoned_clinic": (1, "abandoned clinic"),
    "bleachmod:chests/academy_dojo": (1, "academy dojo"),
    "bleachmod:chests/hollow_den": (1, "hollow den (2-3 Hollows)"),
    "bleachmod:chests/las_noches_hall": (4, "Las Noches, one per Espada hall (boss each)"),
    "bleachmod:chests/las_noches_throne": (1, "Las Noches throne (Arrancar patrol)"),
    "bleachmod:chests/las_noches_vault": (1, "Las Noches vault (exile key)"),
    "bleachmod:chests/las_noches_outpost": (1, "outpost (2 Adjuchas)"),
    "bleachmod:chests/lost_expedition": (1, "lost expedition camp"),
    "bleachmod:chests/menos_pit": (1, "Menos pit (2 Gillians)"),
    "bleachmod:chests/menos_rift": (1, "Menos rift (1 Gillian, 1-2 Hollows)"),
    "bleachmod:chests/privaron_tower": (1, "Privaron tower (named boss)"),
    "bleachmod:chests/quincy_ruins": (1, "Quincy ruins"),
    "bleachmod:chests/roadside_shrine": (1, "roadside shrine (unguarded, every ~18 chunks)"),
    "bleachmod:chests/royal_palace_shrine": (1, "Royal Palace"),
    "bleachmod:chests/royal_palace_gatonden": (1, "Royal Palace"),
    "bleachmod:chests/royal_palace_hooden": (1, "Royal Palace"),
    "bleachmod:chests/royal_palace_senjuden": (1, "Royal Palace"),
    "bleachmod:chests/rukongai_village": (3, "Rukongai village (2-4)"),
    "bleachmod:chests/seireitei_first_division": (1, "Seireitei (Yamamoto)"),
    "bleachmod:chests/seireitei_barracks": (4, "Seireitei, four captains"),
    "bleachmod:chests/seireitei_archive": (5, "Seireitei academy annex (4-6)"),
    "bleachmod:chests/senkaimon_shrine": (1, "Senkaimon shrine"),
    "bleachmod:chests/shiba_house": (1, "Shiba house"),
    "bleachmod:chests/soul_burial_ground": (1, "soul burial ground"),
    "bleachmod:chests/torii_shrine": (1, "torii shrine"),
    "bleachmod:chests/urahara_shop": (1, "Urahara shop"),
    "bleachmod:chests/urahara_shop_training": (1, "Urahara shop"),
    "bleachmod:chests/visored_warehouse": (1, "Visored warehouse"),
    "bleachmod:chests/xcution_hideout": (1, "Xcution hideout"),
    "upgradearsenal:chests/common": (1, "wayside ruin (1); homestead 2, keep 2, vault 3"),
    "upgradearsenal:chests/rare": (2, "ruined keep (2); homestead 1, watchtower 1, vault 3"),
    "upgradearsenal:chests/boss_room": (1, "keep / buried vault / sky sanctum boss room"),
    "upgradearsenal:chests/sunken": (1, "sunken shrine"),
    "upgradearsenal:chests/dungeon_site": (3, "cursed site floor chests (~2-4)"),
    "upgradearsenal:chests/dungeon_clear_site": (1, "cursed site, sealed clear chest"),
    "upgradearsenal:chests/dungeon_grade_3": (5, "Grade 3 school floor (~3-8)"),
    "upgradearsenal:chests/dungeon_clear_grade_3": (2, "Grade 3 school clear (~1-2)"),
    "upgradearsenal:chests/dungeon_grade_1": (6, "Grade 1 school floor (~4-10)"),
    "upgradearsenal:chests/dungeon_clear_grade_1": (2, "Grade 1 school clear (~1-2)"),
    "upgradearsenal:chests/dungeon_special": (8, "Special Grade school / detention floor (~2-12)"),
    "upgradearsenal:chests/dungeon_clear_special": (2, "Special Grade school clear (~1-2)"),
    "upgradearsenal:chests/dungeon_clear_detention": (1, "detention centre clear"),
    "upgradearsenal:chests/lair_jogo": (2, "lair (boss at altar)"),
    "upgradearsenal:chests/lair_hanami": (2, "lair (boss at altar)"),
    "upgradearsenal:chests/lair_dagon": (2, "lair (boss at altar)"),
    "upgradearsenal:chests/lair_mahito": (2, "lair (boss at altar)"),
    "upgradearsenal:chests/lair_toji": (2, "lair (boss at altar)"),
    "upgradearsenal:chests/malevolent_shrine": (2, "Malevolent Shrine (Sukuna)"),
    "upgradearsenal:chests/hxh_exam_site": (4, "HxH exam site"),
    "upgradearsenal:chests/hxh_heavens_arena": (2, "Heavens Arena"),
    "upgradearsenal:chests/hxh_zoldyck_estate": (2, "Zoldyck estate"),
    "upgradearsenal:chests/hxh_whale_island": (1, "Whale Island"),
    "upgradearsenal:chests/hxh_yorknew_auction": (3, "Yorknew auction"),
    "upgradearsenal:chests/hxh_troupe_hideout": (3, "Troupe hideout"),
    "upgradearsenal:chests/hxh_meteor_city": (1, "Meteor City"),
    "upgradearsenal:chests/hxh_greed_island": (2, "Greed Island ruins"),
    "upgradearsenal:chests/hxh_chimera_nest": (1, "Chimera nest"),
    "upgradearsenal:chests/hxh_gorteau_palace": (3, "Gorteau palace"),
    "upgradearsenal:chests/hxh_hunter_hq": (3, "Hunter HQ"),
    "upgradearsenal:chests/cave_cache": (2, "scout cache"),
    "upgradearsenal:chests/cave_parts": (4, "ODM workshop (4) / scout cache (1)"),
    "upgradearsenal:chests/cave_workshop": (1, "ODM workshop"),
    "upgradearsenal:chests/cave_chapel": (3, "Reiss chapel"),
    "upgradearsenal:chests/cave_city": (16, "underground city"),
    "upgradearsenal:chests/cave_city_hall": (2, "underground city"),
    "upgradearsenal:chests/cave_tomb": (4, "cursed tomb"),
    "upgradearsenal:chests/cave_forge": (4, "abandoned forge"),
    "upgradearsenal:chests/cave_mine": (7, "collapsed mine"),
    "upgradearsenal:chests/titan_supply": (2, "scout outpost / Utgard tower"),
    "upgradearsenal:chests/titan_armory": (1, "scout outpost / Utgard tower"),
    "upgradearsenal:chests/titan_vault": (1, "Utgard tower"),
    "upgradearsenal:chests/titan_town_camp": (6, "giant tree camp (6-10 Titans)"),
    "upgradearsenal:chests/titan_town_clear_camp": (1, "giant tree camp, cleared"),
    "upgradearsenal:chests/titan_town_clear_hamlet": (1, "Titan hamlet, cleared (2-4 Titans)"),
    "upgradearsenal:chests/titan_town_clear_village": (1, "Titan village, cleared (6-9 Titans)"),
    "upgradearsenal:chests/titan_town_clear_district": (1, "Titan district, cleared (14-20 Titans)"),
    "upgradearsenal:chests/titan_town_house": (3, "Titan hamlet (3) / village 6 / district 12"),
    "upgradearsenal:chests/titan_town_tower": (1, "Titan town watchtower (1-2)"),
}

# ----------------------------------------------------------------------------------------------- code pools
# Pools that Upgrade Arsenal's Java appends when a table loads (LootTableLoadEvent). Transcribed from the source;
# keep in step with: CursedToolsLoot.TABLES, CaveLoot.EXTRA, TitanLoot.onLoad, SixEyes.CHESTS.
# Vanilla chests (Fingers.CHEST_CHANCE, ArtifactRelics.CHANCE, LootVariety, TitanLoot PARTS) are listed in VANILLA_NOTES.
UA = "upgradearsenal:"


def _item(name, weight=1, lo=1, hi=1):
    e = {"type": "minecraft:item", "name": name if ":" in name else UA + name, "weight": weight}
    if hi > 1:
        e["modifier"] = {"type": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": lo, "max": hi}}
    return e


def _empty(weight):
    return {"type": "minecraft:empty", "weight": weight}


def _chance_pool(name, p):
    return {"rolls": 1, "entries": [_item(name)], "condition": {"type": "minecraft:random_chance", "chance": p}}


# CursedTools.ALL: (id, grade); CursedToolsLoot.weight / most
CURSED_TOOLS = [("cursed_kunai", 4, 3, 6), ("ward_knuckles", 4, 2, 1), ("nishimiya_broom", 3, 2, 1),
                ("yaga_sewing_kit", 3, 2, 2), ("vow_charm_bound", 3, 1, 1), ("death_painting_womb", 2, 2, 2),
                ("mechamaru_cannon", 2, 2, 1), ("vow_charm_revealed", 2, 1, 1), ("chain_of_a_thousand_miles", 1, 2, 1),
                ("garuda", 1, 2, 1), ("gakuganji_guitar", 1, 2, 1), ("mei_mei_axe", 1, 2, 1), ("vow_charm_life", 1, 1, 1),
                ("kamutoke", 0, 2, 1), ("okkotsu_katana", 0, 2, 1), ("executioner_sword", 0, 1, 1)]
CURSED_TOOLS_TABLES = {  # CursedToolsLoot static block: (grade, percent)
    "dungeon_site": [(4, 18), (3, 5)], "dungeon_grade_3": [(4, 20), (3, 12)], "dungeon_clear_site": [(3, 25), (2, 6)],
    "dungeon_clear_detention": [(3, 25), (2, 8)], "dungeon_clear_grade_3": [(3, 30), (2, 10)],
    "dungeon_grade_1": [(3, 15), (2, 12)], "dungeon_clear_grade_1": [(2, 30), (1, 10)],
    "dungeon_special": [(2, 20), (1, 12)], "dungeon_clear_special": [(1, 35), (0, 5)], "cave_tomb": [(4, 20), (3, 10)],
    "lair_jogo": [(1, 12)], "lair_hanami": [(1, 12)], "lair_dagon": [(1, 12)], "lair_mahito": [(1, 12)],
    "lair_toji": [(1, 12)], "malevolent_shrine": [(1, 20), (0, 6)],
}


def _cursed_pool(grade, percent):
    tools = [t for t in CURSED_TOOLS if t[1] == grade]
    s = sum(t[2] for t in tools)
    entries = [_item(t[0], t[2] * percent * 100, max(1, t[3] // 3), t[3]) for t in tools]
    return {"rolls": 1, "entries": entries + [_empty(s * (100 - percent) * 100)]}


def _cave(lo, hi, nothing, *entries):
    es = [_item(*e) for e in entries]
    if nothing:
        es.append(_empty(nothing))
    return {"rolls": {"type": "minecraft:uniform", "min": lo, "max": hi}, "entries": es}


def _armor(m, w):
    return [(m + s, w) for s in ("_helmet", "_chestplate", "_leggings", "_boots")]


def _tools(m, w):
    return [(m + s, w) for s in ("_pickaxe", "_axe", "_shovel", "_sword")]


CAVE = {  # CaveLoot.EXTRA
    "cave_cache": [_cave(1, 2, 0, ("odm_winch", 4), ("odm_hook", 5, 1, 2), ("blade_grip", 5, 1, 2)),
                   _cave(1, 2, 2, ("iceburst_stone", 6, 2, 5), ("ultrahard_steel_ingot", 4, 1, 3), ("silver_ingot", 3, 1, 4)),
                   _cave(1, 1, 5, ("scout_cloak", 2), ("scout_jacket", 2), ("scout_trousers", 2), ("scout_boots", 2)),
                   _cave(1, 1, 8, ("miners_lantern", 1))],
    "cave_workshop": [_cave(2, 3, 0, ("odm_winch", 4), ("odm_hook", 5, 1, 2), ("blade_grip", 4, 1, 2)),
                      _cave(1, 2, 0, ("ultrahard_steel_ingot", 5, 1, 4), ("iceburst_stone", 6, 2, 6), ("silver_ingot", 4, 2, 5),
                            ("bronze_ingot", 4, 2, 6)),
                      _cave(1, 1, 3, ("scout_cloak", 1), ("scout_jacket", 1), ("scout_boots", 1))],
    "cave_parts": [_cave(1, 2, 1, ("odm_hook", 4), ("blade_grip", 4), ("iceburst_stone", 6, 1, 3), ("tin_ingot", 5, 2, 5),
                         ("bronze_ingot", 4, 1, 4))],
    "cave_chapel": [_cave(1, 2, 1, ("silver_ingot", 5, 2, 6), ("mythril_ingot", 2, 1, 2), ("ultrahard_steel_ingot", 4, 1, 4)),
                    _cave(1, 1, 8, *(_armor("silver", 2) + _armor("mythril", 1)))],
    "cave_city": [_cave(1, 1, 2, ("tin_ingot", 5, 2, 6), ("bronze_ingot", 4, 1, 4), ("silver_ingot", 2, 1, 2),
                        ("iceburst_stone", 2, 1, 2)),
                  _cave(1, 1, 22, *(_armor("bronze", 1) + _tools("bronze", 1)
                                    + [("scout_cloak", 2), ("blade_grip", 2), ("odm_hook", 2)]))],
    "cave_city_hall": [_cave(1, 2, 0, ("silver_ingot", 4, 2, 6), ("odm_winch", 3), ("odm_hook", 3),
                             ("ultrahard_steel_ingot", 3, 1, 3)),
                       _cave(1, 1, 8, *(_armor("silver", 1) + [("scout_cloak", 2), ("scout_jacket", 2), ("scout_boots", 2)]))],
    "cave_tomb": [_cave(1, 3, 0, ("cursed_crystal", 5, 1, 4)),
                  _cave(1, 1, 5, ("slaughter_demon", 3), ("cursed_naginata", 2), ("split_soul_replica", 1)),
                  _cave(1, 1, 5, ("jujutsu_collar", 2), ("jujutsu_jacket", 2), ("jujutsu_trousers", 2), ("jujutsu_boots", 2))],
    "cave_forge": [_cave(2, 3, 0, ("bronze_ingot", 6, 2, 6), ("silver_ingot", 4, 1, 5), ("tin_ingot", 5, 3, 8),
                         ("mythril_ingot", 1, 1, 2)),
                   _cave(1, 2, 4, *(_tools("bronze", 4) + _tools("silver", 3) + _tools("mythril", 1)
                                    + [("bronze_hammer", 3), ("mythril_hammer", 1)])),
                   _cave(1, 2, 6, *(_armor("bronze", 4) + _armor("silver", 3) + _armor("mythril", 1)))],
    "cave_mine": [_cave(1, 3, 0, ("raw_tin", 6, 2, 6), ("raw_silver", 3, 1, 4), ("iceburst_stone", 3, 1, 3)),
                  _cave(1, 1, 4, ("miners_lantern", 2), ("bronze_pickaxe", 2), ("bronze_shovel", 1), ("bronze_hammer", 1))],
}


def _titan(broken, gas, blade, spear, each_serum):
    used = broken + gas + blade + spear + each_serum * 9
    return {"rolls": 1, "entries": [_empty(10000 - used), _item("broken_odm_gear", broken), _item("gas_canister", gas),
                                    _item("ultrahard_blade", blade), _item("thunder_spear", spear),
                                    _item("shifter_spinal_fluid", each_serum * 9)]}


SIX_EYES = {  # SixEyes.CHESTS: blindfold, void shard, iris
    "dungeon_clear_special": (0.25, 0.10, 0.08), "dungeon_special": (0.05, 0, 0.03),
    "dungeon_clear_grade_1": (0.08, 0, 0.05), "malevolent_shrine": (0.10, 0.05, 0), "boss_room": (0.08, 0.04, 0),
}

CODE_POOLS = []
for _t, _rolls in CURSED_TOOLS_TABLES.items():
    for _g, _pc in _rolls:
        CODE_POOLS.append((UA + "chests/" + _t, _cursed_pool(_g, _pc)))
for _t, _pools in CAVE.items():
    for _p in _pools:
        CODE_POOLS.append((UA + "chests/" + _t, _p))
for _t, _c in SIX_EYES.items():
    for _id, _p in zip(("gojo_blindfold", "infinite_void_shard", "clouded_iris"), _c):
        if _p > 0:
            CODE_POOLS.append((UA + "chests/" + _t, _chance_pool(_id, _p)))
# TitanLoot: every upgradearsenal chest table except titan_*; small for common and sunken.
_UA_CHESTS = ["common", "rare", "boss_room", "sunken", "dungeon_site", "dungeon_clear_site", "dungeon_grade_3",
              "dungeon_clear_grade_3", "dungeon_grade_1", "dungeon_clear_grade_1", "dungeon_special",
              "dungeon_clear_special", "dungeon_clear_detention", "lair_jogo", "lair_hanami", "lair_dagon", "lair_mahito",
              "lair_toji", "malevolent_shrine", "cave_cache", "cave_chapel", "cave_city", "cave_city_hall", "cave_forge",
              "cave_mine", "cave_parts", "cave_tomb", "cave_workshop", "hxh_chimera_nest", "hxh_exam_site",
              "hxh_gorteau_palace", "hxh_greed_island", "hxh_heavens_arena", "hxh_hunter_hq", "hxh_meteor_city",
              "hxh_troupe_hideout", "hxh_whale_island", "hxh_yorknew_auction", "hxh_zoldyck_estate"]
for _t in _UA_CHESTS:
    CODE_POOLS.append((UA + "chests/" + _t, _titan(40, 20, 20, 2, 2) if _t in ("common", "sunken")
                       else _titan(70, 40, 40, 14, 4)))

WATCH = ["minecraft:diamond", "minecraft:diamond_block", "minecraft:netherite_scrap", "minecraft:ancient_debris",
         "minecraft:emerald", "upgradearsenal:mythril_ingot", "upgradearsenal:voidite_ingot", "upgradearsenal:fate_die",
         "bleachmod:reishi_crystal", "bleachmod:tempering_stone", "bleachmod:kan_coin", "bleachmod:kan_string",
         "bleachmod:menos_shard", "bleachmod:adjuchas_fang", "bleachmod:vasto_core", "bleachmod:royal_feast"]

VANILLA_NOTES = [
    "Fingers.CHEST_CHANCE: Sukuna's Finger 6% ancient city, 6% bastion treasure, 5% end city, 5% woodland mansion, "
    "4% stronghold library.",
    "ArtifactRelics.CHANCE: a carried relic in 12.5% of 16 vanilla chests (simple dungeon, mineshaft, stronghold, "
    "temples, ancient city, bastions, end city, buried treasure, shipwreck, mansion, outpost, ruined portal, trial "
    "reward); grade I-II, grade II-III in the four rich ones.",
    "SixEyes: Gojo Blindfold 2% end city treasure, 2% ancient city; Clouded Iris 4% ancient city.",
    "CursedToolsLoot: simple dungeon Grade 4 tool 8%; ancient city Grade 3 6%, Grade 2 3%.",
    "TitanLoot: ordinary vanilla chests 5.65% Titan pool (Thunder Spear 0.1%); Fate Die 4% in those and in Nether and "
    "End chests.",
    "LootVariety: 25% early metals in ordinary vanilla chests.",
]
# Bleach global loot modifiers are read from the JSON files; nothing to transcribe.


def load_tables():
    tables = {}
    for ns, root in ROOTS.items():
        lt = os.path.join(root, "loot_table")
        for d, _, names in os.walk(lt):
            for n in names:
                if not n.endswith(".json"):
                    continue
                rel = os.path.relpath(os.path.join(d, n), lt)[:-5].replace(os.sep, "/")
                with open(os.path.join(d, n), encoding="utf-8") as fh:
                    tables[ns + ":" + rel] = json.load(fh)
    return tables


def load_modifiers():
    out = []
    for ns, root in ROOTS.items():
        md = os.path.join(root, "loot_modifiers")
        if not os.path.isdir(md):
            continue
        for n in sorted(os.listdir(md)):
            if not n.endswith(".json"):
                continue
            with open(os.path.join(md, n), encoding="utf-8") as fh:
                m = json.load(fh)
            if m.get("type") != "neoforge:add_table":
                continue
            targets = []
            c = m.get("condition") or {}
            terms = c.get("terms", [c]) if c.get("type") == "minecraft:any_of" else [c]
            for t in terms:
                if t.get("type") == "neoforge:loot_table_id":
                    targets.append(t["loot_table_id"])
            out.append((ns + ":" + n[:-5], targets, m["table"]))
    return out


# ----------------------------------------------------------------------------------------------- maths

def int_dist(p):
    """Number provider -> list of (value, probability)."""
    if isinstance(p, (int, float)):
        return [(int(p), 1.0)]
    t = p.get("type", "minecraft:uniform" if "min" in p else "minecraft:constant")
    if t == "minecraft:constant":
        return [(int(p["value"]), 1.0)]
    if t == "minecraft:uniform":
        lo, hi = int(p["min"]), int(p["max"])
        n = hi - lo + 1
        return [(v, 1.0 / n) for v in range(lo, hi + 1)]
    if t == "minecraft:binomial":
        n, q = int(p["n"]), float(p["p"])
        return [(k, math.comb(n, k) * q ** k * (1 - q) ** (n - k)) for k in range(n + 1)]
    raise ValueError("number provider " + str(p))


def mean(dist):
    return sum(v * w for v, w in dist)


def chance(cond):
    """Probability a condition (or list) holds; only random_chance and its friends are modelled."""
    if cond is None:
        return 1.0
    if isinstance(cond, list):
        r = 1.0
        for c in cond:
            r *= chance(c)
        return r
    t = cond.get("type") or cond.get("condition")
    if t == "minecraft:random_chance":
        c = cond["chance"]
        return float(c if isinstance(c, (int, float)) else mean(int_dist(c)))
    if t == "minecraft:all_of":
        return chance(cond.get("terms", []))
    if t == "minecraft:any_of":
        r = 1.0
        for c in cond.get("terms", []):
            r *= 1 - chance(c)
        return 1 - r
    return 1.0


def functions(node):
    f = node.get("modifier", node.get("functions"))
    if f is None:
        return []
    return f if isinstance(f, list) else [f]


def count_mean(node, base=1.0):
    m = base
    for f in functions(node):
        t = f.get("type") or f.get("function")
        if t == "minecraft:set_count":
            c = mean(int_dist(f["count"])) * chance(f.get("condition") or f.get("conditions"))
            m = m + c if f.get("add") else c + (1 - chance(f.get("condition") or f.get("conditions"))) * m
    return m


def label(node):
    """Item id, with a mark for strong enchanting so enchanted gear and books can be tiered."""
    name = node["name"]
    for f in functions(node):
        t = f.get("type") or f.get("function")
        if t == "minecraft:enchant_with_levels":
            lv = int_dist(f["levels"])
            if max(v for v, _ in lv) >= 30:
                return name + " [ench 30+]"
    return name


class Dist:
    """Per item: P(at least one) and expected count."""

    def __init__(self):
        self.p = {}
        self.e = defaultdict(float)


def table_dist(tables, tid, extra=(), stack=()):
    t = tables.get(tid)
    if t is None or tid in stack:
        return {}, {}
    pools = list(t.get("pools", [])) + [p for target, p in extra if target == tid]
    none = defaultdict(lambda: 1.0)
    exp = defaultdict(float)
    for pool in pools:
        pp = chance(pool.get("condition") or pool.get("conditions"))
        entries = []
        total = 0.0
        for e in pool.get("entries", []):
            w = float(e.get("weight", 1)) * chance(e.get("condition") or e.get("conditions"))
            if w <= 0:
                continue
            entries.append((e, w))
            total += w
        if total == 0:
            continue
        roll_p = defaultdict(float)  # per roll: P(item)
        roll_e = defaultdict(float)
        pool_mult = count_mean(pool)
        for e, w in entries:
            q = w / total
            et = e.get("type")
            if et in ("minecraft:item", "item"):
                lab = label(e)
                roll_p[lab] += q
                roll_e[lab] += q * count_mean(e) * pool_mult
            elif et in ("minecraft:loot_table", "loot_table"):
                ref = e.get("value", e.get("name"))
                if isinstance(ref, dict):
                    continue
                sp, se = table_dist(tables, ref, extra, stack + (tid,))
                for k, v in sp.items():
                    roll_p[k] += q * v
                for k, v in se.items():
                    roll_e[k] += q * v
            elif et in ("minecraft:tag", "tag"):
                roll_p["#" + e["name"]] += q
                roll_e["#" + e["name"]] += q * count_mean(e)
        rolls = int_dist(pool["rolls"])
        for k, v in roll_p.items():
            v = min(1.0, v)
            p_none_pool = sum(w * (1 - v) ** n for n, w in rolls)
            none[k] *= 1 - pp * (1 - p_none_pool)
        for k, v in roll_e.items():
            exp[k] += pp * mean(rolls) * v
    return {k: 1 - v for k, v in none.items()}, dict(exp)


def combine(a, b):
    """Two independent sources of the same chest."""
    p = dict(a[0])
    for k, v in b[0].items():
        p[k] = 1 - (1 - p.get(k, 0.0)) * (1 - v)
    e = dict(a[1])
    for k, v in b[1].items():
        e[k] = e.get(k, 0.0) + v
    return p, e


def base_item(lab):
    return lab.split(" [")[0]


def tier_of(lab):
    t = classify(lab)
    if t is None:
        t = classify(base_item(lab))
        if t is None and lab.endswith("[ench 30+]") and ("book" in lab or "netherite" in lab or "diamond" in lab):
            t = MID
    return t


def tier_chance(p):
    out = {}
    for t in TIER_ORDER:
        none = 1.0
        for k, v in p.items():
            if tier_of(k) == t:
                none *= 1 - v  # treated as independent across items: exact across pools, slight overestimate within one
        out[t] = 1 - none
    return out


def sites_for(p, target):
    """Whole sites to visit for the given chance of at least one."""
    if p <= 0:
        return math.inf
    if p >= 1:
        return 1
    return max(1, math.ceil(math.log(1 - target) / math.log(1 - p) - 1e-9))


def fmt_sites(n):
    return "never" if n == math.inf else "%d" % n


def chests():
    return sorted(k for k in load_tables() if k.split(":", 1)[1].startswith("chests/"))


def analyse():
    tables = load_tables()
    mods = load_modifiers()
    res = {}
    for tid in sorted(tables):
        if not tid.split(":", 1)[1].startswith("chests/"):
            continue
        base = table_dist(tables, tid, CODE_POOLS)
        glm = None
        for mid, targets, add in mods:
            if tid in targets:
                g = table_dist(tables, add, CODE_POOLS)
                base = combine(base, g)
                glm = (glm + ", " if glm else "") + mid
        res[tid] = (base, glm)
    return res


def report():
    res = analyse()
    L = []
    L.append("# Chest loot audit\n")
    L.append("Generated by `ModSource/tools/loot_audit.py` (exact maths, no sampling). Chances are per chest and per "
             "player (Upgrade Arsenal's personal loot rolls every chest once per player). Code pools from Upgrade "
             "Arsenal Java and the Bleach `neoforge:add_table` modifiers are included. Sites = chests per site from the "
             "structure code; \"sites for 50% / 90%\" counts whole sites. Structure spacing is not in these numbers "
             "(the rate cuts now in progress, Bleach sets to 60% and other sets to 92%, make every site rarer on top).\n")
    L.append("Tiers: **T1** never random loot (discipline 10), **T2** top tier (endgame power on its own), "
             "**T3** progression keys and strong mid tier, **T4** mid tier. Materials and consumables are not tiered.\n")
    # tier summary
    L.append("## Per table: chance of each tier per chest and per site\n")
    L.append("| Table | Chests/site | T1 chest | T2 chest | T2 site | T2 sites 50% / 90% | T3 chest | T3 site | T4 chest | Modifier |")
    L.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for tid, ((p, e), glm) in res.items():
        tc = tier_chance(p)
        n = SITES.get(tid, (1, "?", ""))[0]
        site2 = 1 - (1 - tc[TOP]) ** n
        site3 = 1 - (1 - tc[KEY]) ** n
        L.append("| `%s` | %s | %.1f%% | %.1f%% | %.1f%% | %s / %s | %.1f%% | %.1f%% | %.1f%% | %s |" % (
            tid, n, 100 * tc[NEVER], 100 * tc[TOP], 100 * site2, fmt_sites(sites_for(site2, .5)),
            fmt_sites(sites_for(site2, .9)), 100 * tc[KEY], 100 * site3, 100 * tc[MID], glm or ""))
    # per item
    L.append("\n## Per item (tiers T1 to T4)\n")
    L.append("| Tier | Item | Table | Chest P(>=1) | Expected per chest | Per site P(>=1) | Expected per site | Sites for 50% / 90% |")
    L.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
    rows = []
    for tid, ((p, e), glm) in res.items():
        n = SITES.get(tid, (1, "?", ""))[0]
        for k, v in p.items():
            t = tier_of(k)
            if t is None or v <= 0:
                continue
            ps = 1 - (1 - v) ** n
            flag = ""
            if t == NEVER and (tid, base_item(k)) not in ALLOWED:
                flag = " **(not allowed)**"
            rows.append((TIER_ORDER.index(t), -ps, k, tid, v, e.get(k, 0), ps, e.get(k, 0) * n, flag))
    for ti, _, k, tid, v, ev, ps, es, flag in sorted(rows):
        L.append("| %s | `%s`%s | `%s` | %.2f%% | %.3f | %.2f%% | %.3f | %s / %s |" % (
            TIER_ORDER[ti].split()[0], k, flag, tid, 100 * v, ev, 100 * ps, es, fmt_sites(sites_for(ps, .5)),
            fmt_sites(sites_for(ps, .9))))
    # materials and currency
    L.append("\n## Materials and currency: expected count per site (top 6 tables each)\n")
    L.append("| Item | Table: per chest / per site |")
    L.append("| --- | --- |")
    for item in WATCH:
        rows = []
        for tid, ((p, e), glm) in res.items():
            n = SITES.get(tid, (1, "?"))[0]
            ev = sum(v for k, v in e.items() if base_item(k) == item)
            if ev > 0:
                rows.append((ev * n, ev, tid))
        rows.sort(reverse=True)
        L.append("| `%s` | %s |" % (item, "; ".join("`%s` %.2f / %.2f" % (t.split("chests/")[1], ev, es)
                                                 for es, ev, t in rows[:6])))
    L.append("\n## Code pools on vanilla chests (not in these tables; Upgrade Arsenal Java)\n")
    for n in VANILLA_NOTES:
        L.append("- " + n)
    return "\n".join(L) + "\n"


def items_listing():
    res = analyse()
    best = {}
    for tid, ((p, e), glm) in res.items():
        for k, v in p.items():
            if k not in best or v > best[k][0]:
                best[k] = (v, tid, e.get(k, 0))
    for k, (v, tid, ev) in sorted(best.items(), key=lambda x: -x[1][0]):
        print("%-55s %-6s %6.2f%%  %-45s exp %.2f" % (k, (tier_of(k) or "-").split()[0], 100 * v, tid, ev))


def main():
    args = sys.argv[1:]
    if "--items" in args:
        items_listing()
        return
    text = report()
    if "--out" in args:
        out = args[args.index("--out") + 1]
        with open(out, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
    sys.stdout.reconfigure(encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
