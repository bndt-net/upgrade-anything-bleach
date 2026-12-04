#!/usr/bin/env python3
"""Writes assets/bleachmod/guide/{sources,topics}.json: bleachmod's chapters in Upgrade Arsenal's Grand Compendium.

Run from anywhere:  python ModSource/tools/compat/build_compendium.py
Re-run after adding items, mobs, structures, recipes or loot (and after tools/handbook/build_handbook_index.py).
The files use the schema of Upgrade Arsenal's own guide/sources.json and topics.json; CompendiumBridge hands them to
com.upgradearsenal.GuideAddons (Upgrade Arsenal with the bleach-addons patch). Item ids and links carry the
"bleachmod:" namespace; keys of "mobs" are entity paths.

Everything is read from data that already exists, nothing is typed twice:
  - assets/bleachmod/items/*.json               the registered items (one client item file each)
  - assets/bleachmod/lang/en_us.json            names, structure and being pages, multiblock texts, tooltips
  - assets/bleachmod/handbook/index.json        how each item is obtained, and each entity's drops
  - data/bleachmod/loot_table/{chests,blocks}   which structure chest holds an item, which block yields it
  - quest/QuestBook.java, quest/StructureGuide.java, entity/HollowKind.java, the trader classes, and the number
    tables CombatStats.java, WorldRules.java, Summoning.java (constants quoted in the text)
The only text written here is the framing of the pages; facts come from Design/*.md as built.
"""
import json
import re
import sys
from pathlib import Path

MOD = Path(__file__).resolve().parents[2]
RES = MOD / "src/main/resources"
JAVA = MOD / "src/main/java/com/bleachmod"
DATA = RES / "data/bleachmod"
OUT = RES / "assets/bleachmod/guide"
NS = "bleachmod"

LANG = json.loads((RES / "assets/bleachmod/lang/en_us.json").read_text(encoding="utf-8"))
INDEX = json.loads((RES / "assets/bleachmod/handbook/index.json").read_text(encoding="utf-8"))
ITEMS = sorted(p.stem for p in (RES / "assets/bleachmod/items").glob("*.json"))
ITEM_SET = set(ITEMS)

# Chapters, in the order they follow Upgrade Arsenal's own.
START, PATHS, HOLLOWS, WORLDS, GOODS = "bleach_start", "bleach_paths", "bleach_hollows", "bleach_worlds", "bleach_items"
CHAPTERS = [
    (START, "Bleach: Soul Reaper", "bleachmod:soul_handbook", 0x5FB8E8, "Start here: awakening, the three paths and your keys."),
    (PATHS, "Zanpakuto and paths", "bleachmod:zangetsu", 0x7FA8FF, "The nine swords, the Quincy, the Fullbringer and the mask."),
    (HOLLOWS, "Hollows and souls", "bleachmod:hollow_mask", 0xE8E8E0, "Every Hollow, the Plus souls and who else walks there."),
    (WORLDS, "Worlds and places", "bleachmod:senkaimon_lintel", 0x9FD07A, "Soul Society, Hueco Mundo, the Dangai, gates and structures."),
    (GOODS, "Soul Reaper goods", "bleachmod:asauchi_billet", 0xD9A35F, "Every other bleachmod item, and how to get it."),
]
GROUPS = {
    START: ["Start here", "Keys", "The Handbook"],
    PATHS: ["Soul Reaper", "The nine swords", "Zanpakuto", "Quincy", "Fullbringer"],
    HOLLOWS: ["About Hollows", "Hollows", "Gillian class", "Adjuchas class", "Vasto Lorde class", "Souls",
              "Soul Society", "Arrancar and Espada", "Traders and others", "Trophies and relics", "Baits"],
    WORLDS: ["Worlds", "Gates and travel", "Built by hand", "The living world", "Soul Society", "Hueco Mundo"],
    GOODS: ["Forging", "Tools and weapons", "Armour", "Charms", "Tea and food", "Medicine and gear", "Ores and materials",
            "Kan", "Special blocks", "Building blocks"],
}


def die(msg):
    print("build_compendium: " + msg)
    sys.exit(1)


def lang(key, fallback=None):
    v = LANG.get(key)
    if v is None:
        if fallback is None:
            die("missing lang key " + key)
        return fallback
    return v


def name(item):
    return LANG.get(f"item.{NS}.{item}") or LANG.get(f"block.{NS}.{item}") or item


def ent(e):
    return lang(f"entity.{NS}.{e}")


def const(path, field):
    """An int or float constant from a Java number table."""
    m = re.search(r"\b%s\s*=\s*(-?[0-9.]+)\s*(?:\*\s*([0-9.]+))?\s*(?:\*\s*([0-9.]+))?f?;" % field, (JAVA / path).read_text(encoding="utf-8"))
    if not m:
        die(f"constant {field} not found in {path}")
    v = 1.0
    for g in m.groups():
        if g:
            v *= float(g.rstrip("f"))
    return int(v) if v == int(v) else v


def java(path):
    return (JAVA / path).read_text(encoding="utf-8")


def ns(i):
    return i if ":" in i else f"{NS}:{i}"


def bare(i):
    return i.split(":", 1)[1] if i.startswith(NS + ":") else None


# ------------------------------------------------------------------ facts from the code

SITES = re.findall(r'new Site\("(\w+)",\s*"([\w:]+)",\s*Dimension\.(\w+)\)', java("quest/StructureGuide.java"))
if len(SITES) < 20:
    die("StructureGuide.SITES not parsed")
SITE_IDS = [s[0] for s in SITES]

KINDS = {}
for m in re.finditer(r'\w+\s*\("(\w+)",\s*(\d),([^)]*)\)', java("entity/HollowKind.java")):
    cols = [c.strip() for c in m.group(3).split(",")]
    KINDS[m.group(1)] = {"tier": int(m.group(2)), "ow": int(cols[13]), "hm": int(cols[14])}
if "vasto_horned" not in KINDS or "plus" not in KINDS:
    die("HollowKind not parsed")

QUEST_REWARDS = {}
for m in re.finditer(r'q\("(\w+)",\s*\d+,.*?\.add\(\);', java("quest/QuestBook.java"), re.S):
    for item in re.findall(r'\.give\("([\w:]+)"', m.group(0)):
        QUEST_REWARDS.setdefault(ns(item), []).append(m.group(1))

TRADERS = {"entity/UraharaEntity.java": "urahara", "entity/MerchantEntity.java": "rukongai_merchant",
           "entity/SurvivorEntity.java": "expedition_survivor", "entity/ExileEntity.java": "exile_caparazon"}
SOLD = {}
for path, who in TRADERS.items():
    for call in re.findall(r"Trade\.(?:of|kan)\(([^;]*?)\)", java(path)):
        lits = re.findall(r'"([\w:]+)"', call)
        if lits:
            SOLD.setdefault(ns(lits[-1]), []).append(who)


def items_in(node, out):
    if isinstance(node, dict):
        if node.get("type") == "minecraft:item" and isinstance(node.get("name"), str):
            out.append(node["name"])
        for v in node.values():
            items_in(v, out)
    elif isinstance(node, list):
        for v in node:
            items_in(v, out)
    return out


def chest_sites(stem):
    """The structures whose chests use a table: tables are named after the structure, or a part of it."""
    found = [s for s in SITE_IDS if stem == s or stem.startswith(s + "_") or s.startswith(stem + "_")]
    exact = [s for s in found if stem == s or stem.startswith(s + "_")]
    return exact[:1] if exact else found


IN_CHEST = {}
SITE_LOOT = {}
for f in sorted((DATA / "loot_table/chests").glob("*.json")):
    sites = chest_sites(f.stem)
    if not sites:
        die("chest table without a structure: " + f.name)
    for i in items_in(json.loads(f.read_text(encoding="utf-8")), []):
        if bare(i) not in ITEM_SET:
            continue
        for site in sites:
            IN_CHEST.setdefault(i, [])
            if site not in IN_CHEST[i]:
                IN_CHEST[i].append(site)
            SITE_LOOT.setdefault(site, [])
            if i not in SITE_LOOT[site]:
                SITE_LOOT[site].append(i)

HARVEST = {}
for f in sorted((DATA / "loot_table/blocks").glob("*.json")):
    for i in items_in(json.loads(f.read_text(encoding="utf-8")), []):
        if i != f"{NS}:{f.stem}" and bare(i) in ITEM_SET:
            HARVEST.setdefault(i, [])
            if f.stem not in HARVEST[i]:
                HARVEST[i].append(f.stem)

DROPS = {k.split(":", 1)[1]: [i for i in v if bare(i) in ITEM_SET and not i.endswith("_spawn_egg")]
         for k, v in INDEX["drops"].items()}
DROPPED_BY = {}
for e, lst in DROPS.items():
    for i in lst:
        DROPPED_BY.setdefault(i, []).append(e)
OBTAIN = INDEX["obtain"]

# Blocks the world generates (features, terrain, biome modifiers), and blocks the structure code builds with.
NATURAL = set()
for folder in ("worldgen", "dimension", "neoforge"):
    for f in (DATA / folder).rglob("*.json"):
        if "structure" in f.parts:
            continue
        NATURAL.update(re.findall(r'"%s:(\w+)"' % NS, f.read_text(encoding="utf-8")))
BUILT = set()
for f in (JAVA / "structure").rglob("*.java"):
    t = f.read_text(encoding="utf-8")
    BUILT.update(i for i in ITEMS if re.search(r"\b%s\b" % i.upper(), t) or f'"{i}"' in t)

# Captain duels (first win, and the ranks they earn) and Espada kills.
DUEL = {}
for case, body in re.findall(r"case (CAPTAIN_\w+) -> List\.of\(([^;]*)\);", java("entity/NpcKind.java")):
    for item in re.findall(r'Reward\.of\("([\w:]+)"\)', body):
        DUEL.setdefault(ns(item), []).append(case.lower())
    if "Reward.slip(" in body:
        DUEL.setdefault(f"{NS}:name_slip", []).append(case.lower())
RANKED = [ns(i) for i in re.findall(r'give\(player, NpcKind\.Reward\.of\("([\w:]+)"\)\)', java("entity/Duels.java"))]
SIGIL = {}
for m in re.finditer(r'^\s*[A-Z_]+\s*\("(\w+)"\s*,(.*)\)\s*[,;]', java("entity/NpcKind.java"), re.M):
    number = int(m.group(2).split(",")[-2].strip())
    if number > 0:
        SIGIL[f"{NS}:privaron_number_{number}" if number > 100 else f"{NS}:espada_sigil_{number}"] = m.group(1)

# Projectile and display items registered for rendering only (CombatItems, outside the creative tab).
DISPLAY_ONLY = re.findall(r'registerSimpleItem\("(\w+)"\);', java("combat/CombatItems.java"))

# ------------------------------------------------------------------ where each item goes

SWORDS = [  # spirit, sealed, shikai, bankai, shikai techniques, bankai techniques (lang ids)
    ("zangetsu", "zanpakuto_sealed", "zangetsu", "tensa_zangetsu", ["getsuga"], ["getsuga_black"]),
    ("hyorinmaru", "hyorinmaru_sealed", "hyorinmaru", "daiguren_hyorinmaru", ["ice_dragon"], ["ryusenka"]),
    ("sode_no_shirayuki", "sode_no_shirayuki_sealed", "sode_no_shirayuki", "hakka_no_togame", ["tsukishiro", "hakuren"], ["hakka_no_togame"]),
    ("senbonzakura", "senbonzakura_sealed", "senbonzakura", "senbonzakura_kageyoshi", ["scatter"], ["kageyoshi", "senkei"]),
    ("zabimaru", "zabimaru_sealed", "zabimaru", "hihio_zabimaru", ["howl"], ["hikotsu_taiho"]),
    ("ryujin_jakka", "ryujin_jakka_sealed", "ryujin_jakka", "zanka_no_tachi", ["flame_wave"], ["kyokujitsujin"]),
    ("shinso", "shinso_sealed", "shinso", "kamishini_no_yari", ["shoot_to_kill"], ["kamishini_no_yari", "buto"]),
    ("benihime", "benihime_sealed", "benihime", "benihime_aratame", ["nake", "chikasumi_no_tate"], ["restructure"]),
    ("suzumebachi", "suzumebachi_sealed", "suzumebachi", "jakuho_raikoben", ["flash_sting"], ["jakuho_raikoben"]),
]
# (pattern, chapter, group), first match wins. A pattern is a regex on the item path.
PLACES = [
    (r"soul_handbook", START, "The Handbook"),
    (r"asauchi|name_slip|hollow_mask|tenshintai|tempering_stone|spirit_thread|meditation_mat|soul_forge_hammer|training_dummy|substitute_badge", PATHS, "Zanpakuto"),
    (r"quincy_.*|kojaku|ginrei_kojaku|seele_schneider|ginto.*|spirit_arrow_quiver", PATHS, "Quincy"),
    (r"memento|fullbring_focus", PATHS, "Fullbringer"),
    (r".*_bait", HOLLOWS, "Baits"),
    (r"(?!adjuchas_mask$).*_mask|hollow_mask_shard|espada_sigil_\d|privaron_number_\d+|exile_key|crown_of_hueco_mundo|hooleer_watcher|vasto_(?!core$).*|"
     r"acidwire_gland|adjuchas_horn|adjuchas_pelt|gillian_mask_plate|grand_fisher_lure|hooleer_eye|runuganga_heart|shrieker_leech", HOLLOWS, "Trophies and relics"),
    (r"hell_butterfly|garganta_shard|senkaimon_.*|shoji_door|spirit_lantern|reishi_converter|converter_core|reishukaku|kakaku_cannon|"
     r"recall_talisman|reiraku_compass|spirit_paper", WORLDS, "Gates and travel"),
    (r"asauchi_billet|temper_.*|tsuba.*|menuki.*|hilt_wrap.*|forge_.*|soul_forge|bellows|quench_trough|condensed_reishi|.*_blank|fang_whetstone", GOODS, "Forging"),
    (r"kan_.*", GOODS, "Kan"),
    (r"bone_(knife|spear|pickaxe|axe|shovel)|bokken|spirit_steel_(pickaxe|axe|shovel|hoe)|sekkiseki_(dagger|buckler|cuffs)|kikanshinki|caja_negacion|tentoken|shunko_wraps", GOODS, "Tools and weapons"),
    (r"shihakusho_.*|academy_.*|bone_(helm|cuirass|greaves|sabatons)|onmitsu_.*|kido_(hood|robe|sash)|adjuchas_(mask|mantle|leggings|claws)|"
     r"hierro_(helm|cuirass|greaves|sabatons)|royal_guard_.*|arrancar_.*|captains_haori|menos_cloak", GOODS, "Armour"),
    (r"soul_chain_link|gigai_charm|bone_charm|reishi_ward|.*_charm|lieutenants_badge|kenpachi_.*|limiter_seal|fang_necklace|chappy_keychain|omamori|"
     r"reiatsu_weights|sekkiseki_pendant|hogyoku", GOODS, "Charms"),
    (r"antidote|bandage|healing_salve|moon_salve|kaido_field_kit|squad_four_satchel|sewing_kit|denreishinki|soul_glove|water_jug|sake_gourd|"
     r"mod_soul_pill|reishi_dust|hide_bedroll|healing_herb|dried_healing_herb", GOODS, "Medicine and gear"),
    (r"cup_of_.*|(?!tea_table$).*tea.*|teapot|tea_cup|unfired_.*|iron_kettle|drying_rack|rice|cooked_rice|soybeans|azuki_beans|daikon|dried_.*|persimmon|"
     r"amanatto|anko|bento.*|daifuku|dango|miso_soup|mochi|ohagi|onigiri|taiyaki|takuan|tofu|royal_feast|candy_jar|soul_candy", GOODS, "Tea and food"),
    (r".*_ore|raw_.*|.*_ingot|soul_silver_block|reishi_crystal(_block)?|negacion_crystal(_block)?|hollow_fragment|menos_shard|adjuchas_fang|"
     r"vasto_core|menos_hide_bundle|sekkiseki_shard|hierro_plate|pure_reishi_core|quartz_sap|moon_lily|menos_ember|reishi_geode.*|spirit_steel_block", GOODS, "Ores and materials"),
    (r"summoning_brazier|reforging_pool|healing_spring|pit_gong|vault_.*|sekkiseki(_bars|_bricks)?|zanpakuto_stand|division_banner|"
     r"negacion_lamp|reishi_lamp|kon_plush", GOODS, "Special blocks"),
    (r".*", GOODS, "Building blocks"),
]
for s in SWORDS:
    PLACES.insert(0, ("|".join(s[1:4]), PATHS, "The nine swords"))

SITE_NAME = {s: lang(f"structure.{NS}.{s}") for s in SITE_IDS}
SITE_ICON = {s[0]: s[1] for s in SITES}


def place(item):
    for pattern, chapter, group in PLACES:
        if re.fullmatch(pattern, item):
            return chapter, group
    return GOODS, "Building blocks"


def note(item):
    for k in (f"item.{NS}.{item}.charm", f"item.{NS}.{item}.tooltip", f"block.{NS}.{item}.tooltip", f"tooltip.{NS}.{item}"):
        v = LANG.get(k)
        if v and "%" not in v:
            return v
    return ""


# Parts of a structure that only stand there (not in any chest).
PART_OF = {"reforging_pool": "royal_palace", "healing_spring": "royal_palace", "kakaku_cannon": "shiba_house",
           "pit_gong": "proving_pit", "vault_seal": "las_noches", "vault_stone": "las_noches"}


def listing(names):
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def sources_for(item):
    iid = f"{NS}:{item}"
    how = set(OBTAIN.get(iid, []))
    out = []
    special = SPECIAL_FROM.get(item)
    if special:
        out.extend(special)
    for q in QUEST_REWARDS.get(iid, []):
        out.append(f"Reward of the Handbook quest \"{lang(f'quest.{NS}.{q}.title')}\".|{NS}:soul_handbook|topic:bleach_handbook")
    for who in DUEL.get(iid, []):
        slip = ", a slip with the name of their sword" if item == "name_slip" else ""
        out.append(f"First duel win against {ent(who)}{slip}.|{NS}:captains_haori|mob:{NS}:{who}")
    if iid in RANKED:
        out.append(f"Given when the captain duels of the Seireitei raise your rank.|{NS}:captains_haori|topic:bleach_site_seireitei")
    if iid in SIGIL:
        out.append(f"Won by dealing a large share of the damage that defeats {ent(SIGIL[iid])}.|{NS}:exile_key|mob:{NS}:{SIGIL[iid]}")
    for who in SOLD.get(iid, []):
        out.append(f"Sold by {ent(who)}.|{NS}:kan_coin|mob:{NS}:{who}")
    sites = IN_CHEST.get(iid, [])
    if 0 < len(sites) <= 3:
        for s in sites:
            out.append(f"Found in chests: {SITE_NAME[s]}.|{SITE_ICON[s]}|topic:bleach_site_{s}")
    elif sites:
        out.append(f"Found in chests: {listing([SITE_NAME[s] for s in sites])}.|minecraft:chest|chapter:{WORLDS}")
    if item in PART_OF:
        s = PART_OF[item]
        out.append(f"Part of {SITE_NAME[s]}; nothing crafts it.|{SITE_ICON[s]}|topic:bleach_site_{s}")
    by = [e for e in DROPPED_BY.get(iid, []) if f"entity.{NS}.{e}" in LANG]
    if 0 < len(by) <= 3:
        for e in by:
            out.append(f"Dropped by {ent(e)}.|{NS}:hollow_fragment|mob:{NS}:{e}")
    elif by:
        out.append(f"Dropped by: {listing([ent(e) for e in by])}.|{NS}:hollow_fragment|chapter:{HOLLOWS}")
    for b in HARVEST.get(iid, []):
        if f"{NS}:{b}" in ITEM_SET or b in ITEM_SET:
            out.append(f"Harvested from {name(b)}.|{NS}:{b}|item:{NS}:{b}")
        else:
            out.append(f"Harvested from {lang(f'block.{NS}.{b}', b.replace('_', ' '))}.|minecraft:wheat_seeds")
    made = how & {"craft", "smelt", "cut"}
    if item in NATURAL:
        out.append(f"Generates in the world: mine or gather it.|{iid}")
    elif item in BUILT and not made and not out:
        out.append(f"Built into the mod's structures: break it there.|minecraft:chest|chapter:{WORLDS}")
    if not out and not made:
        out.append(lang(f"guide.{NS}.ui.obtain.other") + "|minecraft:barrier")
    return out


def sword_line(text, topic):
    return f"{text}|{NS}:asauchi|topic:{topic}"


SPECIAL_FROM = {
    "asauchi": [
        f"An ordinary sword that wears out after long use may come back as an Asauchi.|minecraft:iron_sword|topic:bleach_asauchi",
        f"Struck from an Asauchi Billet at a kindled Great Forge, once you have reached Bankai.|{NS}:asauchi_billet|topic:bleach_build_great_forge",
        f"The Ritual of Surrender trades your sword for a blank one.|{NS}:spirit_lantern|topic:bleach_build_surrender_ring",
    ],
    "kojaku": [f"Drawn from the Quincy Cross with the release key. It vanishes when you put it away.|{NS}:quincy_cross|topic:bleach_quincy"],
    "ginrei_kojaku": [f"Your bow becomes it at the second Quincy stage.|{NS}:quincy_cross|topic:bleach_quincy"],
    "fullbring_focus": [f"Your Memento turns into it when you become a Fullbringer.|{NS}:memento|topic:bleach_fullbringer"],
    "ginto_filled": [f"Use empty Ginto on a water source while you hold 10 or more Reiatsu.|minecraft:water_bucket|topic:bleach_quincy"],
    "hollow_mask": [f"The Horned Hollow always drops it. It is the only source.|{NS}:vasto_horned_mask|mob:{NS}:vasto_horned"],
    "kan_coin": [f"Hollows drop Kan; stronger classes drop more. The Proving Pit pays Kan by tier.|{NS}:hollow_fragment|topic:bleach_site_proving_pit"],
    "soul_handbook": [f"Given to every player on first join.|{NS}:soul_handbook|topic:bleach_handbook"],
}
for s in SWORDS:
    SPECIAL_FROM[s[1]] = [sword_line("Your Asauchi becomes your sealed Zanpakuto when its Imprint is full; the spirit that grew in it picks the sword.", "bleach_affinity")]
    SPECIAL_FROM[s[2]] = [sword_line("Release your sealed Zanpakuto once you have reached Shikai.", "bleach_release")]
    SPECIAL_FROM[s[3]] = [sword_line("Release your Zanpakuto again once you have reached Bankai.", "bleach_release")]
for t in range(1, 6):
    SPECIAL_FROM[f"temper_plate_{t}"] = [f"Forged from a Temper Billet at a kindled Great Forge.|{NS}:forge_heart|topic:bleach_build_great_forge"]
for f in ("tsuba", "menuki"):
    SPECIAL_FROM[f] = [f"Forged from its blank at a kindled Great Forge: heat, strike with the Soul Forge Hammer, quench.|{NS}:forge_heart|topic:bleach_build_great_forge"]
SPECIAL_FROM["hilt_wrap"] = [f"Use a Hilt Wrap Blank on quench water with a dye in the other hand.|{NS}:hilt_wrap_blank|item:{NS}:hilt_wrap_blank"]
for t in ("pickaxe", "axe", "shovel", "hoe"):
    SPECIAL_FROM[f"spirit_steel_{t}"] = [f"Forge its blank: heat it in a Soul Forge, strike it on a Forge Anvil with the Soul Forge Hammer, then quench it.|{NS}:spirit_steel_{t}_blank|item:{NS}:spirit_steel_{t}_blank"]
for stripped in [i for i in ITEMS if i.startswith("stripped_") and i[9:] in ITEM_SET]:
    SPECIAL_FROM[stripped] = [f"Use an axe on {name(stripped[9:])}.|minecraft:iron_axe|item:{NS}:{stripped[9:]}"]
for cup in [i for i in ITEMS if i.startswith("cup_of_")]:
    SPECIAL_FROM[cup] = [f"Boil a full Iron Kettle over heat, pour it into a Teapot, add tea leaves, then fill an empty Tea Cup from the pot. Left too long, the tea turns bitter.|{NS}:teapot|item:{NS}:teapot"]
for d in re.findall(r"return GoodsItems\.(\w+)\.get\(\);", java("goods/DryingRackBlockEntity.java")):
    SPECIAL_FROM.setdefault(d.lower(), []).append(f"Dry it on a Drying Rack.|{NS}:drying_rack|item:{NS}:drying_rack")

# ------------------------------------------------------------------ pages

topics = []


def topic(tid, chapter, group, title, icon, text):
    for line in text:
        if "—" in line or "–" in line:
            die(f"dash in topic {tid}: {line}")
    topics.append({"id": tid, "chapter": chapter, "group": group, "icon": ns(icon), "title": title, "text": text})


def items_line(ids):
    ids = [ns(i) for i in ids if bare(ns(i)) in ITEM_SET or not ns(i).startswith(NS + ":")]
    return ["@items " + " ".join(ids)] if ids else []


keys_cat = lang(f"key.category.{NS}.soul_reaper")
IMP = "combat/CombatStats.java"
hollow_kill = re.search(r"IMPRINT_HOLLOW_KILL\s*=\s*\{([^}]*)\}", java(IMP)).group(1).split(",")
level = re.search(r"LEVEL_REQUIRED\s*=\s*\{([^}]*)\}", java("progression/Stage.java")).group(1).split(",")
level = [x.strip() for x in level]

# --- 1. Start here
topic("bleach_welcome", START, "Start here", "What this mod is", "soul_handbook", [
    "Bleach: Soul Reaper is an unofficial fan mod. You start as a human who can see the restless dead, and grow into a Soul Reaper, a Quincy or a Fullbringer.",
    "Hollows hunt the living world at night. Soul Society and Hueco Mundo wait beyond the gates.",
    "- These chapters are the short version. The Soul Reaper's Handbook is the full reference: quests, lore, every structure and multiblock, and an index of every item.",
    "- Every key of this mod starts unbound. Set them before anything else (see Keys).",
    "@link topic:bleach_awakening|Awakening",
    "@link topic:bleach_keys|Keys",
    "@items bleachmod:soul_handbook",
])
topic("bleach_awakening", START, "Start here", "Awakening", "reishi_crystal", [
    "Everyone carries a little latent Reiatsu, spiritual power. It grows as you live near the spirit world:",
    f"- One point for each minute spent within {const('core/SpiritPressure.java', 'SENSE_PLUS_RANGE')} blocks of a Plus soul or inside a bleachmod structure.",
    f"- One point for every {const('core/SpiritPressure.java', 'LATENT_KILLS')} hostile mobs you kill.",
    f"- {const('core/SpiritPressure.java', 'LATENT_HANDBOOK')} points the first time you open the Soul Reaper's Handbook.",
    "- Carrying an Asauchi, a Quincy Cross, a Memento or a Substitute Badge fills it at once.",
    f"At {const('core/SpiritPressure.java', 'NOTICEABLE_RATING')} you see spirit beings clearly, and Hollows can see you. From then on, choose a path.",
    "@link topic:bleach_paths|The three paths",
])
topic("bleach_paths", START, "Start here", "The three paths", "zanpakuto_sealed", [
    "A player walks one path. The first item you bind decides it, and another path's item will not answer you after that.",
    "- Soul Reaper: bind an Asauchi. Grow it into your own Zanpakuto, then Shikai, Bankai and the Hollow mask. Fights best up close.",
    "- Quincy: bind a Quincy Cross (Quincy Ruins). A bow of Reishi that needs no arrows. Fights best at range.",
    "- Fullbringer: use a Memento (XCUTION Hideout, Abandoned Clinic) with 8 Hollow Fragments in your inventory. Speed and tricks.",
    f"Every path has four stages. The second needs spirit level {level[2]}, the third level {level[3]}, the fourth level {level[4]}, and each also asks a deed.",
    "@link topic:bleach_soul_reaper|Soul Reaper",
    "@link topic:bleach_quincy|Quincy",
    "@link topic:bleach_fullbringer|Fullbringer",
    "@items bleachmod:asauchi bleachmod:quincy_cross bleachmod:memento",
])
topic("bleach_asauchi", START, "Start here", "Getting an Asauchi", "asauchi", [
    "The Asauchi is the nameless sword every Soul Reaper starts with. It is never crafted. There are three ways to get one:",
    "- Loot and quests: shrines, the Academy Dojo, the Urahara Shop training room, the Royal Palace, and the first Handbook quest, \"Something in the Dark\".",
    f"- A worn-out sword: an ordinary sword keeps count of its kills. When it breaks in the hands of an awakened player with no sword of their own, it may return as an Asauchi (up to a {const(IMP, 'BOND_CHANCE_MAX_PERCENT')}% chance for a well-used blade).",
    "- The Great Forge: once you have reached Bankai, strike an Asauchi Billet at a kindled Great Forge.",
    "You hold one sword at a time. To change it, perform the Ritual of Surrender.",
    "@link topic:bleach_build_great_forge|The Great Forge",
    "@link topic:bleach_build_surrender_ring|Ritual of Surrender",
    "@items bleachmod:asauchi bleachmod:asauchi_billet",
])
topic("bleach_reiatsu", START, "Start here", "Reiatsu and spiritual pressure", "condensed_reishi", [
    "Reiatsu is the blue bar: releases, techniques, Shunpo and the mask spend it, and it refills over time. Spirit levels raise it; spirit XP comes from Hollows, quests and Jinzen.",
    "Every spirit being has a pressure rating. When something is far stronger than you, its pressure slows and weakens you, and much weaker mobs will not start a fight with you or even flee.",
    "- Sneak to rein your own pressure in, so you can walk through a village without everything running.",
    "- Bosses are never pressed; they only press.",
    f"- Sekkiseki seals spirit power within {const('core/SpiritPressure.java', 'SEKKISEKI_RANGE')} blocks: no release, techniques or Shunpo there.",
])
topic("bleach_keys", START, "Keys", "Keys", "zangetsu", [
    f"Every key of this mod starts unbound, so it never clashes with another mod. Set them in Options > Controls > Key Binds > \"{keys_cat}\".",
    f"- {lang(f'key.{NS}.release')}: sealed, Shikai, Bankai. A Quincy draws the bow; a Fullbringer takes form.",
    f"- {lang(f'key.{NS}.special')}.",
    f"- {lang(f'key.{NS}.shunpo')}: the flash step of your path.",
    f"- {lang(f'key.{NS}.hollow_mask')}.",
    f"- {lang(f'key.{NS}.charms')}: the mod's own charm slots.",
])
topic("bleach_handbook", START, "The Handbook", "The Soul Reaper's Handbook", "soul_handbook", [
    "Every player gets the Soul Reaper's Handbook on first join; craft another from a book and a bone.",
    "- Quests: the path from your first Hollow to the mask, with rewards.",
    "- Lore: the history books you find in chests.",
    "- Index: every item, block and being, with how to get it. A being's page fills in once you have met it.",
    "- Structures: where each one stands, and every multiblock layer by layer.",
    "The Handbook's quests also show in the quest path of this pack, as the Soul Reaper tab.",
    "@items bleachmod:soul_handbook",
])

# --- 2. Paths
topic("bleach_soul_reaper", PATHS, "Soul Reaper", "The Soul Reaper path", "zanpakuto_sealed", [
    "- Soul Reaper: use an Asauchi for the first time. It binds to you.",
    f"- Your own Zanpakuto: grow the Asauchi's Imprint to {const(IMP, 'IMPRINT_MAX')}.",
    f"- Shikai: spirit level {level[2]} and {const(IMP, 'JINZEN_SECONDS_FOR_FLAG')} seconds of Jinzen with the sealed Zanpakuto.",
    f"- Bankai: spirit level {level[3]} and the kill of a Vasto Lorde, or a Tenshintai used at level {const(IMP, 'TENSHINTAI_LEVEL')}.",
    f"- Visored: spirit level {level[4]} and the kill of the Horned Hollow. Its Hollow Mask lets you wear the mask and fire Cero.",
    "@link topic:bleach_imprint|Imprint",
    "@link topic:bleach_affinity|Which sword you get",
    "@link topic:bleach_release|Release",
    "@link topic:bleach_mask|The Hollow Mask",
])
topic("bleach_imprint", PATHS, "Soul Reaper", "Imprint", "asauchi", [
    f"An Asauchi grows toward your soul. At {const(IMP, 'IMPRINT_MAX')} Imprint it becomes your sealed Zanpakuto. Only the owner's deeds count.",
    f"- Hit a hostile mob: +{const(IMP, 'IMPRINT_HIT')} (at most {const(IMP, 'IMPRINT_HITS_PER_TARGET')} hits per target). Kill one: +{const(IMP, 'IMPRINT_KILL')}.",
    f"- Kill a Hollow, Gillian, Adjuchas or Vasto Lorde: +{hollow_kill[1].strip()}, +{hollow_kill[2].strip()}, +{hollow_kill[3].strip()} or +{hollow_kill[4].strip()}.",
    f"- Carry it on your hotbar: +{const(IMP, 'IMPRINT_CARRY')} a minute.",
    f"- Jinzen: sneak and hold use, standing still. +{const(IMP, 'JINZEN_IMPRINT_PER_SECOND')} a second for {const(IMP, 'JINZEN_REIATSU_PER_SECOND')} Reiatsu a second. It counts three times in the Dangai.",
    "- Konso: use the hilt on a Plus soul to send it on.",
    f"- A Reishi Crystal used with the Asauchi in the other hand: +{const(IMP, 'IMPRINT_REISHI_CRYSTAL')}. A Tempering Stone: +{const(IMP, 'IMPRINT_TEMPERING_STONE')}.",
    "- Spirit Thread: Resonance for 5 minutes, which doubles every gain.",
    "@items bleachmod:asauchi bleachmod:reishi_crystal bleachmod:tempering_stone bleachmod:spirit_thread bleachmod:meditation_mat",
])
affinity = [
    ("zangetsu", "hits and kills at night under open sky, and Jinzen"),
    ("hyorinmaru", "hits and kills in the cold, in rain or snow"),
    ("sode_no_shirayuki", "Konso, sending souls on"),
    ("senbonzakura", "hits landed at full health"),
    ("zabimaru", "hits landed below half health"),
    ("ryujin_jakka", "hits on burning targets, or while you burn or stand in a hot biome"),
    ("shinso", "hits on a target that is not after you"),
    ("benihime", "Imprint from items"),
    ("suzumebachi", "hits right after a Shunpo"),
]
topic("bleach_affinity", PATHS, "Soul Reaper", "Which sword you get", "name_slip", [
    "While the Imprint grows, the Asauchi keeps a tally for each of nine spirits. The one with the highest tally becomes your sword.",
] + [f"- {lang(f'spirit.{NS}.{s}')}: {what}." for s, what in affinity] + [
    "From half way, the tooltip hints at the leading spirit, never its name.",
    "A Name Slip used with your Asauchi in the other hand fixes the outcome to the name on the slip.",
    "@items bleachmod:name_slip",
])
topic("bleach_release", PATHS, "Soul Reaper", "Release: Shikai and Bankai", "zangetsu", [
    "The release key turns the sword in your hand from sealed to Shikai to Bankai and back. Each form drains Reiatsu while it lasts; Bankai stops your Reiatsu from refilling.",
    "The special key fires your sword's technique; sneak and press it for a second technique where the sword has one.",
    "When your Reiatsu runs out, every form drops.",
    "@link topic:bleach_keys|Keys",
])
topic("bleach_mask", PATHS, "Soul Reaper", "The Hollow Mask", "hollow_mask", [
    "Defeat the Horned Hollow at spirit level " + level[4] + " to become Visored. It drops the Hollow Mask, its only source.",
    "With the mask in your inventory, the mask key puts it on: stronger blows, and the special key fires Cero. It drains Reiatsu and breaks away when you run dry.",
    f"Mask mastery: every {const(IMP, 'MASK_MASTERY_KILLS_PER_SECOND')} Hollows you kill wearing the mask in Hueco Mundo, and only there, the mask holds one second longer (up to {const(IMP, 'MASK_MASTERY_MAX_SECONDS')} seconds).",
    "@link mob:bleachmod:vasto_horned|The Horned Hollow",
    "@items bleachmod:hollow_mask bleachmod:mask_fragment_charm",
])
topic("bleach_surrender", PATHS, "Soul Reaper", "Ritual of Surrender", "spirit_lantern", [
    lang(f"guide.{NS}.build.surrender_ring.what").split("\n")[0],
    "@link topic:bleach_build_surrender_ring|The ring, layer by layer",
])
for spirit, sealed, shikai, bankai, tech1, tech2 in SWORDS:
    t1 = ", ".join(lang(f"technique.{NS}.{t}") for t in tech1)
    t2 = ", ".join(lang(f"technique.{NS}.{t}") for t in tech2)
    topic(f"bleach_sword_{spirit}", PATHS, "The nine swords", lang(f"spirit.{NS}.{spirit}"), shikai, [
        f"\"{lang(f'message.{NS}.release_call.{spirit}.shikai')}\"",
        f"- Shikai: {name(shikai)}. Techniques: {t1}.",
        f"- Bankai: {name(bankai)}. Techniques: {t2}.",
        f"- {lang(f'tooltip.{NS}.spirit_hint.{spirit}')}",
        f"@items bleachmod:{sealed} bleachmod:{shikai} bleachmod:{bankai}",
    ])
topic("bleach_quincy", PATHS, "Quincy", "The Quincy path", "quincy_cross", [
    "Use a Quincy Cross to become a Quincy. Press the release key to draw Kojaku, a bow of Reishi: each shot costs Reiatsu instead of arrows.",
    f"- {lang(f'stage.{NS}.quincy.2')} (level {level[2]}): the wide bow and Licht Regen, a volley of arrows.",
    f"- {lang(f'stage.{NS}.quincy.3')} (level {level[3]}): wings of light, piercing arrows.",
    f"- {lang(f'stage.{NS}.quincy.4')} (level {level[4]}): Sklaverei draws Reishi from the world for a while.",
    "- Hirenkyaku is the Quincy flash step; Blut Vene (mask key) halves damage taken but stops your shots.",
    "- Ginto: fill empty tubes at a water source, then craft them into spells. Anyone can throw them; a Quincy gets the full effect.",
    "A Quincy destroys Hollows instead of purifying them: more spirit XP, but no Konso, and killing too many tips the balance of souls.",
    "@items bleachmod:quincy_cross bleachmod:seele_schneider bleachmod:ginto bleachmod:ginto_heizen bleachmod:ginto_gritz bleachmod:ginto_wolke bleachmod:ginto_sprenger",
])
topic("bleach_fullbringer", PATHS, "Fullbringer", "The Fullbringer path", "memento", [
    "Use a Memento with 8 Hollow Fragments in your inventory. It becomes your Fullbring Focus, kept on death.",
    "- From the start: Bringer Light (flash step, chains in the air) and Bringer Blast (special key). Short falls do not hurt and you mine faster.",
    f"- {lang(f'stage.{NS}.fullbringer.2')} (level {level[2]}): absorb 50 Hollow Fragments into the Focus. The release key puts on a clad form.",
    f"- {lang(f'stage.{NS}.fullbringer.3')} (level {level[3]}): absorb a Vasto Core. The full bone suit.",
    "- Soul Pull (sneak + special): pull the block you look at and throw it.",
    "@items bleachmod:memento bleachmod:fullbring_focus",
])

# --- 3. Hollows
topic("bleach_hollow_classes", HOLLOWS, "About Hollows", "Hollows and their classes", "hollow_fragment", [
    "A Hollow is a lost soul with a white mask and a hole where its heart was. Five kinds in each of four classes:",
    f"- {lang(f'guide.{NS}.ui.class.1')}: the living world at night and the dunes of Hueco Mundo. They drop Hollow Fragments.",
    f"- {lang(f'guide.{NS}.ui.class.2')}: towering Menos of Hueco Mundo; they fire Cero. Menos Shards, often a Garganta Shard.",
    f"- {lang(f'guide.{NS}.ui.class.3')}: smaller, smarter Menos. Adjuchas Fangs.",
    f"- {lang(f'guide.{NS}.ui.class.4')}: rare bosses of Hueco Mundo. A Vasto Core and a Garganta Shard, always.",
    "Hollows drop Kan too. Every kind has a mask trophy; some have a relic.",
    "@items bleachmod:hollow_fragment bleachmod:menos_shard bleachmod:adjuchas_fang bleachmod:vasto_core bleachmod:garganta_shard",
])
topic("bleach_first_encounters", HOLLOWS, "About Hollows", "First encounters", "fishbone_d_mask", [
    "The first time a kind of Hollow you have never killed comes for you, it is an Encounter: a name card, a roar and a boss bar.",
    "How hard it fights depends on the pressure gap between you at the start:",
    f"- Beneath you (you are {abs(const('entity/EncounterStats.java', 'GAP_BENEATH_MAX'))} or more above it): only the name card.",
    "- Worthy: a boss bar and more health.",
    "- Dangerous: much more health and damage, and it enrages when hurt.",
    "- Overwhelming: twice the health and enraged. Run.",
    f"The first kill of a kind pays {const('entity/EncounterStats.java', 'FIRST_KILL_XP_MULTIPLIER')} times the spirit XP and Kan, its mask trophy for sure, and its relic if it has one.",
])
topic("bleach_konso", HOLLOWS, "About Hollows", "Plus souls and Konso", "soul_candy", [
    lang(f"guide.{NS}.being.plus"),
    "Use your sword's hilt on a Plus to send it on. It grows your Asauchi and gives spirit XP, but nothing in Soul Society: the soul has already crossed over.",
    "@link mob:bleachmod:plus|The Plus",
])

mobs = {}
for e in sorted(k[len(f"entity.{NS}."):] for k in LANG if k.startswith(f"entity.{NS}.") and k.count(".") == 2):
    if e in ITEM_SET or "projectile" in e:
        continue  # projectiles and placeables (spirit projectile, leech, training dummy) are not creatures to read about
    text = LANG.get(f"guide.{NS}.being.{e}", "")
    m = {"chapter": HOLLOWS, "text": text}
    k = KINDS.get(e)
    if k and k["tier"] > 0:
        m["group"] = ["Hollows", "Gillian class", "Adjuchas class", "Vasto Lorde class"][k["tier"] - 1]
        m["sub"] = lang(f"guide.{NS}.ui.class.{k['tier']}")
        where = []
        if k["ow"]:
            where.append("The living world at night" + (", rarely" if k["ow"] <= 2 else ""))
        if k["hm"]:
            where.append("Hueco Mundo" + (", rarely" if k["hm"] <= 2 else ""))
        if e == "hooleer":
            where.append("called at night by a Summoning Circle")
        m["where"] = ". ".join(where) + "."
    elif e == "plus":
        m.update(group="Souls", sub=lang(f"guide.{NS}.ui.class.plus"), where="The living world, near shrines and graveyards.")
    else:
        sites = {"soul_reaper": "seireitei", "jidanbo": "seireitei", "arrancar": "las_noches", "urahara": "urahara_shop",
                 "rukongai_merchant": "rukongai_village", "expedition_survivor": "lost_expedition_camp"}
        if e.startswith("captain_"):
            sites[e] = "seireitei"
        if e.startswith("espada_"):
            sites[e] = "las_noches"
        if e.startswith("privaron_"):
            sites[e] = "privaron_tower_" + e.split("_", 1)[1]
        group = ("Soul Society" if e.startswith("captain_") or e in ("soul_reaper", "jidanbo")
                 else "Arrancar and Espada" if e.startswith(("espada_", "privaron_", "arrancar")) else "Traders and others")
        m["group"] = group
        if e in sites:
            m["where"] = f"{SITE_NAME[sites[e]]}."
        elif e.startswith("exile_") or e == "bawabawa":
            m["where"] = "The dunes of Hueco Mundo."
        elif e == "kototsu":
            m["where"] = "The Dangai."
    drops = DROPS.get(e, [])
    if drops:
        m["items"] = drops
    mobs[e] = m

# --- 4. Worlds
for d, icon in (("soul_society", "rukon_planks"), ("hueco_mundo", "hueco_sand"), ("dangai", "hell_butterfly"), ("royal_palace", "reishukaku")):
    topic(f"bleach_world_{d}", WORLDS, "Worlds", lang(f"guide.{NS}.dim_page.{d}.name"), icon, [
        lang(f"guide.{NS}.dim_page.{d}.about"),
        "# " + lang(f"guide.{NS}.ui.travel"),
        lang(f"guide.{NS}.dim_page.{d}.travel"),
    ])

W = "world/WorldRules.java"
sw, sh = const(W, "SENKAIMON_MIN_WIDTH"), const(W, "SENKAIMON_MIN_HEIGHT")
circle = re.search(r"CIRCLE\s*=\s*\{([^}]*)\}", java("combat/Summoning.java")).group(1)
circle = re.findall(r'"([^"]*)"', circle)
bones, lanterns = sum(r.count("B") for r in circle), sum(r.count("L") for r in circle)
builds = {
    "senkaimon": ("senkaimon_lintel", [
        f"# Layer by layer: the smallest gate, {sw + 2} wide and {sh + 2} tall, facing south",
        f"- Bottom layer: a Senkaimon Pillar at each end with {sw} Senkaimon Thresholds between them. One block in front of each pillar, a Spirit Lantern.",
        f"- Layers 2 to {sh + 1}: a Pillar at each end with {sw} Shoji Doors between them.",
        f"- Top layer: a Pillar at each end with {sw} Senkaimon Lintels between them.",
        f"The inside may be {sw} to {const(W, 'SENKAIMON_MAX_WIDTH')} wide and {sh} to {const(W, 'SENKAIMON_MAX_HEIGHT')} tall; fill all of it with Shoji Doors.",
        f"@items bleachmod:senkaimon_frame bleachmod:senkaimon_threshold bleachmod:shoji_door bleachmod:senkaimon_lintel bleachmod:spirit_lantern bleachmod:hell_butterfly bleachmod:reishi_converter",
    ]),
    "summoning_circle": ("summoning_brazier", [
        f"# One layer, {len(circle)} by {len(circle[0])}",
        f"- The Summoning Brazier in the middle.",
        f"- Bone blocks on the {bones} blocks around it.",
        f"- A Spirit Lantern on each of the {lanterns} corners.",
        "- The blocks between may be anything.",
        "@items bleachmod:summoning_brazier minecraft:bone_block bleachmod:spirit_lantern",
    ]),
    "surrender_ring": ("spirit_lantern", [
        "# One layer",
        f"- You kneel in the middle.",
        f"- {const(IMP, 'SURRENDER_LANTERNS')} Spirit Lanterns, one in each quarter around you, each no more than {const(IMP, 'SURRENDER_LANTERN_RADIUS')} blocks away. The ring in the Handbook puts them {const(IMP, 'SURRENDER_GUIDE_SPREAD')} blocks out on each diagonal.",
        "- Or kneel on a Reforging Pool instead.",
        "@items bleachmod:spirit_lantern bleachmod:reforging_pool",
    ]),
    "great_forge": ("forge_heart", [
        "# Layer by layer, hearth to the north",
        "- Layer 1: a 7 by 7 floor of Forge Brick with the Forge Heart in the centre.",
        "- Layer 2: the Forge Anvil on the Heart. The Soul Forge two blocks north of the anvil, the Bellows just west of the Soul Forge. The Quench Trough two blocks south of the anvil. A Forge Brick on each corner.",
        "- Layer 3: a Forge Brick on each corner. The block above the Soul Forge stays empty for the fire.",
        "- Layer 4: a Forge Brick on each corner, and one above the empty block: the chimney starts.",
        "- Layer 5: a Spirit Lantern on each corner pillar, and the chimney.",
        "- Layer 6: the top of the chimney.",
        "Use the Heart empty-handed to see what is missing.",
        "@items bleachmod:forge_heart bleachmod:forge_brick bleachmod:soul_forge bleachmod:bellows bleachmod:forge_anvil bleachmod:quench_trough bleachmod:spirit_lantern",
    ]),
}
for b, (icon, layers) in builds.items():
    what = lang(f"guide.{NS}.build.{b}.what").split("\n")[0]
    topic(f"bleach_build_{b}", WORLDS, "Built by hand", lang(f"guide.{NS}.build.{b}.name"), icon, [what] + layers)

DIM_GROUP = {"OVERWORLD": "The living world", "SOUL_SOCIETY": "Soul Society", "HUECO_MUNDO": "Hueco Mundo"}
for sid, icon, dim in SITES:
    k = f"guide.{NS}.found.{sid}."
    loot = [i for i in SITE_LOOT.get(sid, [])][:18]
    topic(f"bleach_site_{sid}", WORLDS, DIM_GROUP[dim], SITE_NAME[sid], icon, [
        lang(k + "about"),
        "# " + lang(f"guide.{NS}.ui.rarity"), lang(k + "rarity"),
        "# " + lang(f"guide.{NS}.ui.guards"), lang(k + "guards"),
        "# " + lang(f"guide.{NS}.ui.loot"), lang(k + "loot"),
    ] + items_line(loot))

# ------------------------------------------------------------------ items

items = {}
hidden = {}
for i in ITEMS:
    if i in DISPLAY_ONLY:
        hidden[i] = "A technique's projectile, drawn in flight; never an item."
        continue
    if i.endswith("_spawn_egg"):
        hidden[i] = "Spawn egg: the creature has its own page."
        continue
    chapter, group = place(i)
    entry = {"chapter": chapter, "group": group, "from": sources_for(i)}
    n = note(i)
    if n:
        entry["note"] = n
    items[i] = entry

sources = {
    "comment": "Generated by ModSource/tools/compat/build_compendium.py; do not edit. Upgrade Arsenal guide schema, bleachmod namespace.",
    "name": lang(f"itemGroup.{NS}"),
    "items": items,
    "fallback": {"chapter": GOODS, "group": "Building blocks"},
    "groups": GROUPS,
    "hidden": hidden,
    "mobs": mobs,
}
topics_json = {
    "chapters": [{"id": c, "title": t, "icon": icon, "color": col, "text": txt} for c, t, icon, col, txt in CHAPTERS],
    "topics": topics,
}

# ------------------------------------------------------------------ checks and output

problems = []
links, refs = [], []
for t in topics:
    for line in t["text"]:
        if line.startswith("@link "):
            links.append(line[6:].split("|")[0])
        if line.startswith("@items "):
            refs += line[7:].split()
    refs.append(t["icon"])
for i, e in items.items():
    for f in e["from"]:
        p = f.split("|")
        if len(p) > 1:
            refs.append(p[1])
        if len(p) > 2:
            links.append(p[2])
for e, m in mobs.items():
    refs += m.get("items", [])
known = {f"topic:{t['id']}" for t in topics} | {f"chapter:{c[0]}" for c in CHAPTERS} | {f"mob:{NS}:{e}" for e in mobs}
for l in links:
    if l.startswith("item:"):
        refs.append(l[5:])
    elif l not in known:
        problems.append("link to nothing: " + l)
for r in refs:
    if r.startswith(NS + ":") and bare(r) not in ITEM_SET:
        problems.append("unknown item: " + r)
text = json.dumps(topics_json) + json.dumps(sources)
if "�" in text:
    problems.append("a broken character slipped into the text")
if "—" in text:
    problems.append("an em dash slipped into the text")
if problems:
    die("\n  ".join(["problems:"] + sorted(set(problems))))

OUT.mkdir(parents=True, exist_ok=True)
(OUT / "sources.json").write_text(json.dumps(sources, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
(OUT / "topics.json").write_text(json.dumps(topics_json, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(f"wrote {len(CHAPTERS)} chapters, {len(topics)} topics, {len(items)} items ({len(hidden)} hidden) and {len(mobs)} creatures to {OUT}")
