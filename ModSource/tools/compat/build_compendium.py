#!/usr/bin/env python3
"""Writes assets/bleachmod/guide/{sources,topics}.json: bleachmod's pages in Upgrade Arsenal's Grand Compendium.

One chapter of its own ("bleach"), built to the same template as the pack's other series chapters (Jujutsu Kaisen, Hunter
x Hunter, Attack on Titan): Overview, The power, the paths and the sword (its techniques and forms), Charms, Gear, Travel.
Everything else follows the book's one rule and goes to the arsenal's reference chapters by id, in groups named
"Bleach: ...": creatures to bestiary, bosses to bosses, places and worlds to structures, ores and the forge to metals,
tools and weapons to tools, food and medicine to food, blocks to building, keys and the handbook to start. Two chapters
follow the arsenal's own naming there instead: armour goes to armor in one group per set named after the set ("Hierro
armor", as "Bronze armor"), and souls and people go to people in one group named after the series ("Bleach", as
"Jujutsu Kaisen"). Where each page goes is data below: PLACES (items; an item no pattern names fails the run unless it
is a block), TOPIC_HOMES (written pages), HOLLOW_HOMES and MOB_HOMES (creatures, every one named), GROUPS (group order
per chapter). Checked against the arsenal's guide data when its working copy is here.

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
# lore_book_*.json are cover models for written books (set with the minecraft:item_model component), not registered items.
ITEMS = sorted(p.stem for p in (RES / "assets/bleachmod/items").glob("*.json") if not p.stem.startswith("lore_book_"))
ITEM_SET = set(ITEMS)

# Homes. Bleach has ONE chapter of its own, built like the pack's other series chapters: Overview, The power, then its
# paths and sword, charms, gear and travel. Everything else lives in Upgrade Arsenal's reference chapters, in groups of its
# own that come after the arsenal's there (GuideAddons). Those group names start with the series ("Bleach: Hollows"), as
# the arsenal's do ("Jujutsu: cursed spirits"); armour groups are named after the set, and the people group after the
# series alone ("Bleach"), as the arsenal's are in those two chapters.
SERIES = "bleach"
CHAPTERS = [
    (SERIES, "Bleach", "bleachmod:zangetsu|bleachmod:asauchi", 0x5FB8E8,
     "Spiritual pressure, the Zanpakuto, the four roles and the worlds beyond."),
]
# Upgrade Arsenal's chapters that hold Bleach pages (ids of its guide/topics.json).
START, METALS, TOOLS, ARMOR, BESTIARY, BOSSES, PEOPLE, PLACES_CH, FOOD, BUILDING = (
    "start", "metals", "tools", "armor", "bestiary", "bosses", "people", "structures", "food", "building")
ARSENAL_HOMES = [START, METALS, TOOLS, ARMOR, BESTIARY, BOSSES, PEOPLE, PLACES_CH, FOOD, BUILDING]
# Groups shared with the arsenal on purpose: Bleach pages go after the arsenal's in them.
SHARED = {(START, "First steps"), (START, "Keys"), (START, "This book")}
GROUPS = {
    SERIES: ["Overview", "The power", "Soul Reaper", "Zanpakuto", "Quincy", "Fullbringer", "Hollow", "Charms", "Gear", "Travel"],
    METALS: ["Bleach: reishi ores and materials", "Bleach: the Great Forge"],
    TOOLS: ["Bleach: tools", "Bleach: weapons"],
    FOOD: ["Bleach: Rukongai supplies", "Bleach: tea and food", "Bleach: fish"],
    ARMOR: ["Shihakusho and haori", "Academy uniform", "Onmitsukido garb", "Kido robes", "Royal Guard robes",
            "Quincy robes", "Hollow bone armor", "Adjuchas hide", "Hierro armor", "Arrancar uniform", "Urahara's outfit"],
    BESTIARY: ["Bleach: Hollows", "Bleach: Gillian", "Bleach: Adjuchas", "Bleach: other spirits",
               "Bleach: Hollow masks", "Bleach: Hollow remains"],
    BOSSES: ["Bleach: Vasto Lorde", "Bleach: Espada", "Bleach: Gotei 13", "Bleach: Hollow summoning", "Bleach: trophies"],
    PEOPLE: ["Bleach"],
    PLACES_CH: ["Bleach: worlds", "Bleach: the living world", "Bleach: Soul Society", "Bleach: Hueco Mundo"],
    BUILDING: ["Bleach: Soul Society blocks and furniture", "Bleach: Hueco Mundo blocks"],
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
# The technique lists above are only the fallback: each form's two techniques (technique key, and the same key with
# Sneak) are read from the code, combat/ZanpakutoSpirit.java "Form.of(damage, speed, reach, first, second, traits...)",
# and their lang ids from combat/Technique.java. A spirit the code does not list fails the run.
_TECH_ID = dict(re.findall(r'^\s+(\w+)\("(\w+)",', java("combat/Technique.java"), re.M))
_SPIRITS = java("combat/ZanpakutoSpirit.java")
for _i, _s in enumerate(SWORDS):
    _m = re.search(r'\("%s",.*?Form\.of\([^,]+,[^,]+,[^,]+,\s*Technique\.(\w+),\s*Technique\.(\w+).*?Form\.of\([^,]+,[^,]+,[^,]+,\s*Technique\.(\w+),\s*Technique\.(\w+)' % _s[0], _SPIRITS, re.S)
    if not _m or any(t not in _TECH_ID for t in _m.groups()):
        die(f"cannot read the techniques of {_s[0]} from ZanpakutoSpirit.java")
    _t = [_TECH_ID[t] for t in _m.groups()]
    SWORDS[_i] = _s[:4] + (_t[0:2], _t[2:4])
# (pattern, chapter, group), first match wins. A pattern is a regex on the item path.
PLACES = [
    (r"soul_handbook", START, "This book"),
    # The series chapter: what is Bleach's own.
    (r"asauchi|name_slip|tenshintai|tempering_stone|spirit_thread|meditation_mat", SERIES, "Zanpakuto"),
    (r"hollow_mask|substitute_badge|training_dummy", SERIES, "Soul Reaper"),
    (r"quincy_(mantle|trousers|tunic)", ARMOR, "Quincy robes"),
    (r"quincy_.*|kojaku|ginrei_kojaku|seele_schneider|ginto.*|spirit_arrow_quiver", SERIES, "Quincy"),
    (r"memento|fullbring_focus", SERIES, "Fullbringer"),
    (r"broken_chain|bound_mask|arrancar_zanpakuto", SERIES, "Hollow"),
    (r"hell_butterfly|garganta_shard|senkaimon_.*|shoji_door|spirit_lantern|reishi_converter|converter_core|reishukaku|kakaku_cannon|"
     r"recall_talisman|reiraku_compass|spirit_paper", SERIES, "Travel"),
    (r"soul_chain_link|gigai_charm|bone_charm|reishi_ward|.*_charm|lieutenants_badge|kenpachi_.*|limiter_seal|fang_necklace|chappy_keychain|omamori|"
     r"reiatsu_weights|sekkiseki_pendant|hogyoku", SERIES, "Charms"),
    (r"kikanshinki|caja_negacion|tentoken|sekkiseki_cuffs|shunko_wraps|kaido_field_kit|squad_four_satchel|denreishinki|soul_glove|"
     r"mod_soul_pill|reishi_dust|kan_.*|urahara_fan", SERIES, "Gear"),
    # Armor, with the armor: one group per set, as the arsenal lists its own. The Captain's Haori is worn over the
    # shihakusho and is no set of its own.
    (r"shihakusho_.*|captains_haori", ARMOR, "Shihakusho and haori"),
    (r"academy_.*", ARMOR, "Academy uniform"),
    (r"onmitsu_.*", ARMOR, "Onmitsukido garb"),
    (r"kido_(hood|robe|sash)", ARMOR, "Kido robes"),
    (r"royal_guard_.*", ARMOR, "Royal Guard robes"),
    (r"bone_(helm|cuirass|greaves|sabatons)", ARMOR, "Hollow bone armor"),
    (r"adjuchas_(mask|mantle|leggings|claws)|menos_cloak", ARMOR, "Adjuchas hide"),
    (r"hierro_(helm|cuirass|greaves|sabatons)", ARMOR, "Hierro armor"),
    (r"arrancar_.*", ARMOR, "Arrancar uniform"),
    (r"urahara_(hat|haori|samue|geta)", ARMOR, "Urahara's outfit"),
    # Bosses: what calls them and what they leave.
    (r".*_bait|summoning_brazier", BOSSES, "Bleach: Hollow summoning"),
    (r"espada_sigil_\d|privaron_number_\d+|crown_of_hueco_mundo|exile_key|vasto_(?!core$).*", BOSSES, "Bleach: trophies"),
    # The bestiary: Hollow mask trophies, then what Hollows leave (remains and relics), next to the curses' remains.
    (r".*_mask|hollow_mask_shard|gillian_mask_plate", BESTIARY, "Bleach: Hollow masks"),
    (r"hollow_fragment|menos_shard|adjuchas_fang|vasto_core|menos_hide_bundle|menos_ember|pure_reishi_core|hooleer_watcher|"
     r"acidwire_gland|adjuchas_horn|adjuchas_pelt|grand_fisher_lure|hooleer_eye|runuganga_heart|shrieker_leech", BESTIARY, "Bleach: Hollow remains"),
    # Metals: ores, metals and the forge, next to the arsenal's machines.
    (r"asauchi_billet|temper_.*|tsuba.*|menuki.*|hilt_wrap.*|forge_.*|soul_forge|soul_forge_hammer|bellows|quench_trough|condensed_reishi|"
     r".*_blank|fang_whetstone", METALS, "Bleach: the Great Forge"),
    (r".*_ore|raw_.*|.*_ingot|soul_silver_block|reishi_crystal(_block)?|negacion_crystal(_block)?|sekkiseki_shard|hierro_plate|quartz_sap|"
     r"moon_lily|reishi_geode.*|spirit_steel_block", METALS, "Bleach: reishi ores and materials"),
    # Tools and weapons; supplies and food in the food chapter.
    (r"bone_(pickaxe|axe|shovel)|spirit_steel_(pickaxe|axe|shovel|hoe)|sewing_kit|hide_bedroll", TOOLS, "Bleach: tools"),
    (r"bone_(knife|spear)|bokken|sekkiseki_(dagger|buckler)", TOOLS, "Bleach: weapons"),
    (r"antidote|bandage|healing_salve|moon_salve|water_jug|sake_gourd|healing_herb|dried_healing_herb", FOOD, "Bleach: Rukongai supplies"),
    (r"cup_of_.*|(?!tea_table$).*tea.*|teapot|tea_cup|unfired_.*|iron_kettle|drying_rack|rice|cooked_rice|soybeans|azuki_beans|daikon|dried_.*|persimmon|"
     r"amanatto|anko|bento.*|daifuku|dango|miso_soup|mochi|ohagi|onigiri|taiyaki|takuan|tofu|royal_feast|candy_jar|soul_candy", FOOD, "Bleach: tea and food"),
    (r"(grilled_)?spirit_koi|spirit_koi_bucket|rukon_ayu(_bucket)?|salted_ayu", FOOD, "Bleach: fish"),
    # The parts that stand in a structure go with the place; building blocks and furniture to building.
    (r"reforging_pool|healing_spring", PLACES_CH, "Bleach: Soul Society"),
    (r"pit_gong|vault_.*", PLACES_CH, "Bleach: Hueco Mundo"),
    (r"hueco_.*|las_noches_stone|quartz_tree_.*", BUILDING, "Bleach: Hueco Mundo blocks"),
    # No catch-all: the rest of the blocks go to building (place), and any other item fails the run.
]
for s in SWORDS:
    PLACES.insert(0, ("|".join(s[1:4]), SERIES, "Zanpakuto"))
BLOCKSTATES = RES / "assets/bleachmod/blockstates"
UNPLACED = []

SITE_NAME = {s: lang(f"structure.{NS}.{s}") for s in SITE_IDS}
SITE_ICON = {s[0]: s[1] for s in SITES}
# A structure whose page is its world's page (the Royal Palace is both): one page, one name.
SITE_TOPIC = {"royal_palace": "bleach_world_royal_palace"}
SITE_NAME["royal_palace"] = lang(f"guide.{NS}.dim_page.royal_palace.name")


def site_topic(s):
    return SITE_TOPIC.get(s, f"bleach_site_{s}")


def place(item):
    for pattern, chapter, group in PLACES:
        if re.fullmatch(pattern, item):
            return chapter, group
    if (BLOCKSTATES / f"{item}.json").is_file():
        return BUILDING, "Bleach: Soul Society blocks and furniture"
    UNPLACED.append(item)
    return None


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
            out.append(f"Found in chests: {SITE_NAME[s]}.|{SITE_ICON[s]}|topic:{site_topic(s)}")
    elif sites:
        out.append(f"Found in chests: {listing([SITE_NAME[s] for s in sites])}.|minecraft:chest|chapter:{PLACES_CH}")
    if item in PART_OF:
        s = PART_OF[item]
        out.append(f"Part of {SITE_NAME[s]}; nothing crafts it.|{SITE_ICON[s]}|topic:{site_topic(s)}")
    by = [e for e in DROPPED_BY.get(iid, []) if f"entity.{NS}.{e}" in LANG]
    if 0 < len(by) <= 3:
        for e in by:
            if e in ITEM_SET:
                # Wildlife named after its own item (the fish): it has no creature page, the item's page is its page.
                out.append(f"Dropped by {ent(e)}: catch it in a bucket or kill it.|{NS}:{e}")
            else:
                out.append(f"Dropped by {ent(e)}.|{NS}:hollow_fragment|mob:{NS}:{e}")
    elif by:
        out.append(f"Dropped by: {listing([ent(e) for e in by])}.|{NS}:hollow_fragment|group:{BESTIARY}/Bleach: Hollows")
    for b in HARVEST.get(iid, []):
        if f"{NS}:{b}" in ITEM_SET or b in ITEM_SET:
            out.append(f"Harvested from {name(b)}.|{NS}:{b}|item:{NS}:{b}")
        else:
            out.append(f"Harvested from {lang(f'block.{NS}.{b}', b.replace('_', ' '))}.|minecraft:wheat_seeds")
    made = how & {"craft", "smelt", "cut"}
    if item in NATURAL:
        out.append(f"Generates in the world: mine or gather it.|{iid}")
    elif item in BUILT and not made and not out:
        out.append(f"Built into the mod's structures: break it there.|minecraft:chest|chapter:{PLACES_CH}")
    if not out and not made:
        out.append(lang(f"guide.{NS}.ui.obtain.other") + "|minecraft:barrier")
    return out


def sword_line(text, topic):
    return f"{text}|{NS}:asauchi|topic:{topic}"


SPECIAL_FROM = {
    "asauchi": [
        f"An ordinary sword that wears out after long use may come back as an Asauchi.|minecraft:iron_sword|topic:bleach_asauchi",
        f"Struck from an Asauchi Billet at a kindled Great Forge, once you have reached Bankai.|{NS}:asauchi_billet|topic:bleach_build_great_forge",
        f"The Ritual of Surrender trades your sword for a blank one.|{NS}:surrender_altar|topic:bleach_build_surrender_shrine",
    ],
    "kojaku": [f"Drawn from the Quincy Cross with the release key. It vanishes when you put it away.|{NS}:quincy_cross|topic:bleach_quincy"],
    "ginrei_kojaku": [f"Your bow becomes it at the second Quincy stage.|{NS}:quincy_cross|topic:bleach_quincy"],
    "fullbring_focus": [f"Your Memento turns into it when you become a Fullbringer.|{NS}:memento|topic:bleach_fullbringer"],
    "ginto_filled": [f"Use empty Ginto on a water source while you hold 10 or more Reiatsu.|minecraft:water_bucket|topic:bleach_quincy"],
    "hollow_mask": [f"The Horned Hollow always drops it. It is the only source.|{NS}:vasto_horned_mask|mob:{NS}:vasto_horned"],
    "kan_coin": [f"Hollows drop Kan; stronger classes drop more. The Proving Pit pays Kan by tier.|{NS}:hollow_fragment|topic:bleach_site_proving_pit"],
    "soul_handbook": [f"Given to every player on first join.|{NS}:soul_handbook|topic:bleach_handbook"],
    "bound_mask": [f"Yours from the moment the Reiatsu roll lands on Hollow. It cannot be dropped or lost.|{NS}:bound_mask|topic:bleach_paths"],
    "arrancar_zanpakuto": [f"A Hollow who has torn the mask off draws it with the release key. It vanishes when put away.|{NS}:bound_mask|topic:bleach_paths"],
    "rukon_ayu_bucket": [f"Use a Water Bucket on a Rukongai Sweetfish.|minecraft:water_bucket|item:{NS}:rukon_ayu"],
    "spirit_koi_bucket": [f"Use a Water Bucket on a Spirit Koi.|minecraft:water_bucket|item:{NS}:spirit_koi"],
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


# Where each written page lives: (topic id pattern, chapter, group), first match wins. Every topic must match one.
TOPIC_HOMES = [
    (r"bleach_(welcome|foes)", SERIES, "Overview"),
    (r"bleach_(awakening|reiatsu|paths|one_path|asauchi|skill_tree)", SERIES, "The power"),
    (r"bleach_(soul_reaper|release|mask|surrender|build_surrender_shrine|konso)", SERIES, "Soul Reaper"),
    (r"bleach_(imprint|affinity|sword_.*)", SERIES, "Zanpakuto"),
    (r"bleach_quincy", SERIES, "Quincy"),
    (r"bleach_fullbringer", SERIES, "Fullbringer"),
    (r"bleach_hollow", SERIES, "Hollow"),
    (r"bleach_build_senkaimon", SERIES, "Travel"),
    (r"bleach_world_.*", PLACES_CH, "Bleach: worlds"),
    (r"bleach_keys", START, "Keys"),
    (r"bleach_handbook", START, "First steps"),
    (r"bleach_(hollow_classes|first_encounters)", BESTIARY, "Bleach: Hollows"),
    (r"bleach_build_summoning_circle", BOSSES, "Bleach: Hollow summoning"),
    (r"bleach_build_great_forge", METALS, "Bleach: the Great Forge"),
    # bleach_site_<id>: the structures chapter, by the dimension it stands in (DIM_GROUP).
]


def topic(tid, title, icon, text, group=None):
    for line in text:
        if "—" in line or "–" in line:
            die(f"dash in topic {tid}: {line}")
    home = (PLACES_CH, group) if group else next(((c, g) for p, c, g in TOPIC_HOMES if re.fullmatch(p, tid)), None)
    if home is None:
        die(f"topic {tid} has no home in TOPIC_HOMES")
    topics.append({"id": tid, "chapter": home[0], "group": home[1], "icon": ns(icon), "title": title, "text": text})


def items_line(ids):
    ids = [ns(i) for i in ids if bare(ns(i)) in ITEM_SET or not ns(i).startswith(NS + ":")]
    return ["@items " + " ".join(ids)] if ids else []


keys_cat = lang(f"key.category.{NS}.soul_reaper")
IMP = "combat/CombatStats.java"
hollow_kill = re.search(r"IMPRINT_HOLLOW_KILL\s*=\s*\{([^}]*)\}", java(IMP)).group(1).split(",")
level = re.search(r"LEVEL_REQUIRED\s*=\s*\{([^}]*)\}", java("progression/Stage.java")).group(1).split(",")
level = [x.strip() for x in level]

# --- 1. Start here
topic("bleach_welcome", "Bleach in this pack", "soul_handbook", [
    "Shonen Awakening: Bleach is an unofficial fan mod. You start as a human who can see the restless dead, and become a Soul Reaper, a Quincy, a Fullbringer or a Hollow.",
    "Hollows hunt the living world at night. Soul Society and Hueco Mundo wait beyond the gates.",
    "- This chapter holds what is Bleach's own: spiritual pressure, the paths, the Zanpakuto, its charms, gear and gates.",
    "- Like every series, the rest is in the book's reference chapters under groups named \"Bleach: ...\": Hollows in the Bestiary, Espada and captains in Bosses, the worlds and places in World and places, and its tools, food, ores and blocks in theirs. Souls are in People and allies under \"Bleach\", and each armor set has a group of its own in Armor.",
    "- The Soul Reaper's Handbook is the full reference: quests, lore, every structure and multiblock, and an index of every item.",
    "- It is played with the pack's power keys, the same keys as every other power (see Bleach keys).",
    "@link topic:bleach_awakening|Awakening",
    "@link topic:bleach_keys|Bleach keys",
    "@link group:bestiary/Bleach: Hollows|Hollows",
    "@link group:bosses/Bleach: Espada|The Espada",
    "@link group:bosses/Bleach: Gotei 13|The Gotei 13 captains",
    "@link group:people/Bleach|Souls and people",
    "@link group:structures/Bleach: worlds|The worlds beyond",
    "@items bleachmod:soul_handbook",
])
topic("bleach_awakening", "Awakening", "reishi_crystal", [
    "Everyone carries a little latent Reiatsu, spiritual power. It grows as you live near the spirit world:",
    f"- One point for each minute spent within {const('core/SpiritPressure.java', 'SENSE_PLUS_RANGE')} blocks of a Plus soul or inside a bleachmod structure.",
    f"- One point for every {const('core/SpiritPressure.java', 'LATENT_KILLS')} hostile mobs you kill.",
    f"- {const('core/SpiritPressure.java', 'LATENT_HANDBOOK')} points the first time you open the Soul Reaper's Handbook.",
    "- Carrying an Asauchi, a Quincy Cross, a Memento or a Substitute Badge fills it at once.",
    f"At {const('core/SpiritPressure.java', 'NOTICEABLE_RATING')} you see spirit beings clearly, and Hollows can see you.",
    "Your Reiatsu itself wakes on the Awaken screen: pick the Reiatsu card there and your role is rolled.",
    "@key skill_tree|The Awaken screen",
    "@link topic:bleach_paths|The four roles",
])
topic("bleach_paths", "The four roles", "zanpakuto_sealed", [
    "A player has one role. Picking the Reiatsu card on the Awaken screen rolls it: the reel lands on one of four roles and you are handed its first item.",
    "- Soul Reaper: an Asauchi, bound to you. Grow it into your own Zanpakuto, then Shikai, Bankai and the Hollow mask. Fights best up close.",
    "- Quincy: a Quincy Cross. A bow of Reishi that needs no arrows. Fights best at range.",
    "- Fullbringer: a Fullbring Focus. Speed and tricks.",
    "- Hollow: a Bound Mask. Claws and Cero, and it grows by eating the souls of what it kills.",
    "A Fate Die rolls again, never the same role twice in a row. The old role's items, stage and skills go (skill points are refunded); your spirit level stays.",
    "A player with no power who finds and uses an Asauchi, a Quincy Cross or a Memento takes that role without a roll.",
    f"Every role has four stages, the Fullbringer three. The second needs spirit level {level[2]}, the third level {level[3]}, the fourth level {level[4]}, and each also asks a deed.",
    "@link topic:bleach_soul_reaper|Soul Reaper",
    "@link topic:bleach_quincy|Quincy",
    "@link topic:bleach_fullbringer|Fullbringer",
    "@link topic:bleach_hollow|Hollow",
    "@items bleachmod:asauchi bleachmod:quincy_cross bleachmod:fullbring_focus bleachmod:bound_mask",
    "@link topic:bleach_one_path|One role per player",
])
topic("bleach_one_path", "One role per player", "asauchi", [
    "In this pack a player holds one kind of power: Cursed Energy, Heaven's Pact, Nen or Spiritual Pressure. All four Bleach roles are Spiritual Pressure.",
    "- The Awaken screen (the skill tree key) shows the Reiatsu card next to the other three. Choosing it commits you and rolls your role.",
    "- Holding Cursed Energy, a pact or Nen, you cannot bind a path here. Use the item a second time within 10 seconds to give that power up for good (its skill points are refunded).",
    "- A Cursed Womb or a Hunter's Awakening, used twice, takes Spiritual Pressure away: you become a Human again and your role's items are taken (a bound sword, the Cross, the Focus, the Bound Mask). Your spirit level waits for your return, but a bound blade never awakens you again.",
    "- Creative mode ignores the rule, and players who already held two powers keep both.",
    "@link topic:bleach_asauchi|Getting an Asauchi",
])
topic("bleach_asauchi", "Getting an Asauchi", "asauchi", [
    "The Asauchi is the nameless sword every Soul Reaper starts with. It is never crafted. There are three ways to get one:",
    "- Loot and quests: shrines, the Academy Dojo, the Urahara Shop training room, the Royal Palace, and the first Handbook quest, \"Something in the Dark\".",
    f"- A worn-out sword: an ordinary sword keeps count of its kills. When it breaks in the hands of an awakened player with no sword of their own, it may return as an Asauchi (up to a {const(IMP, 'BOND_CHANCE_MAX_PERCENT')}% chance for a well-used blade).",
    "- The Great Forge: once you have reached Bankai, strike an Asauchi Billet at a kindled Great Forge.",
    "You hold one sword at a time. To change it, perform the Ritual of Surrender.",
    "@link topic:bleach_build_great_forge|The Great Forge",
    "@link topic:bleach_build_surrender_shrine|Ritual of Surrender",
    "@items bleachmod:asauchi bleachmod:asauchi_billet",
])
topic("bleach_reiatsu", "Reiatsu and spiritual pressure", "condensed_reishi", [
    "Reiatsu is the blue bar: releases, techniques, Shunpo and the mask spend it, and it refills over time. Spirit levels raise it; spirit XP comes from killing any hostile mob (a Hollow, a zombie, a monster from another mod), from quests and from Jinzen. A mob under 40 health pays 10, one of 40 or more pays 25, from 120 pays 100, from 300 pays 250 and from 800 pays 750; Hollows, captains and Espada pay their own, usually better, reward. Peaceful animals pay nothing. A Soul Reaper gets 25% more from Hollows, like a Quincy.",
    "Every spirit being has a pressure rating. When something is far stronger than you, its pressure slows and weakens you, and much weaker mobs will not start a fight with you or even flee.",
    "- Sneak to rein your own pressure in, so you can walk through a village without everything running.",
    "- Bosses are never pressed; they only press.",
    f"- Sekkiseki seals spirit power within {const('core/SpiritPressure.java', 'SEKKISEKI_RANGE')} blocks: no release, techniques or Shunpo there.",
])
# Every key the client code makes (AbilityKeys.key("name") / key("name")), in the order of KEY_TEXT; a key in the code
# without a line here fails the run. Rows use the book's "@key bleachmod.<name>" so they show the key actually bound.
KEY_NAMES = set()
for f in (JAVA / "client").rglob("*.java"):
    t = f.read_text(encoding="utf-8")
    KEY_NAMES.update(re.findall(r'KeyMapping\s+\w+\s*=\s*(?:AbilityKeys\.)?key\("(\w+)"\)', t))
    if "new KeyMapping(" in t and f.name != "AbilityKeys.java":
        die(f"{f.name} makes a KeyMapping of its own; read its name here so the Bleach keys page lists it")
def tech(t):
    return lang(f"technique.{NS}.{t}")


# The book is only ever read in the pack, and there this mod registers no key of its own (client/hud/AbilityKeys:
# the pack's power keys drive it). So each of our keys is shown as the pack key that carries it: our key name ->
# (Upgrade Arsenal's key name for "@key", the line). None = no pack key; the line is a plain bullet.
KEY_TEXT = {
    "release": ("move_1", "Release: the sword's forms, the Quincy bow, the Fullbring form, the Arrancar's Sealed Blade; before that the Counter Stance, Dirty Boots or the Roar. "
                          f"With Sneak: the Hollow Mask, {tech('vollstandig')}, {tech('resurreccion')}."),
    "special": ("move_2", "Your technique. With Sneak: the second technique."),
    "shunpo": ("move_3", f"The flash step of your role: Shunpo, Hirenkyaku, Bringer Light, Lunge or {tech('sonido')}. With Sneak a Quincy and an Arrancar have a second art here."),
    "hollow_mask": ("move_4", "The fourth move: Kido, Blut Vene, El Directo, Acid Spit or Hierro. With Sneak: Bakudo, Gritz, Pounce or Cero Doble."),
    "strike": ("ce_punch", "Empowered Hits on or off: every melee hit spends Reiatsu and hits harder."),
    "guard": ("reinforce", "Guard on or off: less damage taken while it is on; it drains Reiatsu. A Quincy's guard is Blut Vene."),
    "sense": ("sight", "Reikaku, spirit sense, on or off: shows the spiritual pressure around you."),
    "charms": (None, "Charm slots: in your inventory screen. They are the mod's own, not another mod's."),
    "skill_tree": ("skill_tree", "The Bleach skill tree, once you have a role."),
}
if KEY_NAMES - set(KEY_TEXT):
    die(f"key bindings with no line on the Bleach keys page: {sorted(KEY_NAMES - set(KEY_TEXT))}")
if not KEY_NAMES:
    die("no key bindings found in client/")
topic("bleach_keys", "Bleach keys", "zangetsu", [
    "Bleach is played with the pack's power keys, the same ones as every other power. This mod adds no key of its own: change them in Options > Controls > Key Binds > \"Shonen Awakening\".",
] + [(f"@key {pk}|{t}" if pk else f"- {t}") for k, (pk, t) in KEY_TEXT.items() if k in KEY_NAMES] + [
    "@key cast|Use the selected move. The next, previous and wheel keys pick it; it starts on your technique.",
    "What each key does changes with your role and stage: see your role's page.",
    "@link topic:bleach_paths|The four roles",
    "@link topic:bleach_skill_tree|The Bleach skill tree",
])
ST = "skill/SkillTree.java"
topic("bleach_skill_tree", "The Bleach skill tree", "spirit_thread", [
    "Bleach has a skill tree of its own: spend the points your spirit level earns on lasting bonuses. The skill tree key opens it once you have a role.",
    f"- Points: {const(ST, 'AWAKEN_POINTS')} when you awaken, one for each spirit level, and {const(ST, 'STAGE_POINTS')} for each stage of your path above the first.",
    f"- A Fullbringer's path has no fourth stage: at the third stage and spirit level {const(ST, 'FULLBRING_LAST_POINTS_LEVEL')}, those points come anyway.",
    f"- {lang(f'skill.{NS}.tab.arts')}: the arts {lang(f'skill.{NS}.branch.hoho')}, {lang(f'skill.{NS}.branch.zanjutsu')}, {lang(f'skill.{NS}.branch.hakuda')} and {lang(f'skill.{NS}.branch.kido')}, and the {lang(f'skill.{NS}.branch.cross')} nodes. Open to every path.",
    f"- {lang(f'skill.{NS}.branch.hollow')} (Soul Reapers), {lang(f'skill.{NS}.branch.quincy')}, {lang(f'skill.{NS}.branch.fullbring')} and {lang(f'skill.{NS}.branch.arrancar')}: one tab for your own role's branch.",
    "- A node may have several ranks, and may need another node or a spirit level first.",
    f"- Reset Tree gives every point back for {const(ST, 'RESPEC_LEVELS')} experience levels (free in Creative).",
    "@key skill_tree|Open the skill tree",
    "@link topic:bleach_keys|Bleach keys",
])
topic("bleach_handbook", "The Soul Reaper's Handbook", "soul_handbook", [
    "Every player gets the Soul Reaper's Handbook on first join; craft another from a book and a bone.",
    "- Quests: the path from your first Hollow to the mask, with rewards.",
    "- Lore: the history books you find in chests.",
    "- Index: every item, block and being, with how to get it. A being's page fills in once you have met it.",
    "- Structures: where each one stands, and every multiblock layer by layer.",
    f"The Handbook's quests also show in the quest path of this pack, as the {lang(f'quest.{NS}.arsenal.path')} tab.",
    "@items bleachmod:soul_handbook",
])

# --- 2. Paths
topic("bleach_soul_reaper", "The Soul Reaper path", "zanpakuto_sealed", [
    "- Soul Reaper: use an Asauchi for the first time. It binds to you.",
    f"- Your own Zanpakuto: grow the Asauchi's Imprint to {const(IMP, 'IMPRINT_MAX')}.",
    f"- Shikai: spirit level {level[2]} and {const(IMP, 'JINZEN_SECONDS_FOR_FLAG')} seconds of Jinzen with the sealed Zanpakuto.",
    f"- Bankai: spirit level {level[3]} and the kill of a Vasto Lorde, or a Tenshintai used at level {const(IMP, 'TENSHINTAI_LEVEL')}.",
    f"- Visored: spirit level {level[4]} and the kill of the Horned Hollow. Its Hollow Mask lets you wear the mask and fire Cero.",
    "# Keys",
    f"- Release key: the {tech('counter_stance')} until your sword can be released (be hit within a second and the blow is turned back), then sealed, Shikai, Bankai. With Sneak at the fourth stage: the Hollow Mask.",
    f"- Technique key: the {tech('zanjutsu_cut')}; with Sneak {tech('senka')}, a step behind your foe. With a released sword: its technique, and its second technique with Sneak.",
    "- Step key: Shunpo.",
    f"- Fourth key, Hado: {tech('byakurai')}, then {tech('shakkaho')} at Shikai and {tech('sokatsui')} at Bankai.",
    f"- Fourth key with Sneak, Bakudo: {tech('sai')}, then {tech('hainawa')} and {tech('rikujokoro')}.",
    "@link topic:bleach_imprint|Imprint",
    "@link topic:bleach_affinity|Which sword you get",
    "@link topic:bleach_release|Release",
    "@link topic:bleach_mask|The Hollow Mask",
])
topic("bleach_imprint", "Imprint", "asauchi", [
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
topic("bleach_affinity", "Which sword you get", "name_slip", [
    "While the Imprint grows, the Asauchi keeps a tally for each of nine spirits. The one with the highest tally becomes your sword.",
] + [f"- {lang(f'spirit.{NS}.{s}')}: {what}." for s, what in affinity] + [
    "From half way, the tooltip hints at the leading spirit, never its name.",
    "A Name Slip used with your Asauchi in the other hand fixes the outcome to the name on the slip.",
    "@items bleachmod:name_slip",
])
topic("bleach_release", "Release: Shikai and Bankai", "zangetsu", [
    "The release key turns the sword in your hand from sealed to Shikai to Bankai and back. Each form drains Reiatsu while it lasts; Bankai stops your Reiatsu from refilling.",
    "The technique key fires your sword's technique; with Sneak it fires the form's second technique. Every sword has both, in Shikai and in Bankai.",
    "When your Reiatsu runs out, every form drops.",
    "@link topic:bleach_keys|Keys",
])
topic("bleach_mask", "The Hollow Mask", "hollow_mask", [
    "Defeat the Horned Hollow at spirit level " + level[4] + " to become Visored. It drops the Hollow Mask, its only source.",
    "With the mask in your inventory, Sneak and the release key put it on: stronger blows, and the special key fires Cero. It drains Reiatsu and breaks away when you run dry.",
    f"Mask mastery: every {const(IMP, 'MASK_MASTERY_KILLS_PER_SECOND')} Hollows you kill wearing the mask in Hueco Mundo, and only there, the mask holds one second longer (up to {const(IMP, 'MASK_MASTERY_MAX_SECONDS')} seconds).",
    "@link mob:bleachmod:vasto_horned|The Horned Hollow",
    "@items bleachmod:hollow_mask bleachmod:mask_fragment_charm",
])
topic("bleach_surrender", "Ritual of Surrender", "surrender_altar", [
    lang(f"guide.{NS}.build.surrender_shrine.what").split("\n")[0],
    "@link topic:bleach_build_surrender_shrine|The shrine, layer by layer",
])
for spirit, sealed, shikai, bankai, tech1, tech2 in SWORDS:
    t1 = ", ".join(lang(f"technique.{NS}.{t}") for t in tech1)
    t2 = ", ".join(lang(f"technique.{NS}.{t}") for t in tech2)
    topic(f"bleach_sword_{spirit}", lang(f"spirit.{NS}.{spirit}"), shikai, [
        f"\"{lang(f'message.{NS}.release_call.{spirit}.shikai')}\"",
        f"- Shikai: {name(shikai)}. Techniques: {t1} (the second with Sneak).",
        f"- Bankai: {name(bankai)}. Techniques: {t2} (the second with Sneak).",
        f"- {lang(f'tooltip.{NS}.spirit_hint.{spirit}')}",
        f"@items bleachmod:{sealed} bleachmod:{shikai} bleachmod:{bankai}",
    ])
topic("bleach_quincy", "The Quincy path", "quincy_cross", [
    "The Quincy Cross makes you a Quincy. Carry it and press the release key to draw Kojaku, a bow of Reishi: each shot costs Reiatsu instead of arrows. Hold use to draw it; a full draw lights the ground around you.",
    f"- From the start: {tech('pfeil_burst')} on the technique key (three arrows, no bow needed), the {tech('seele_slash')} with Sneak, {tech('hirenkyaku')} on the step key, {tech('heizen')} on the fourth key and {tech('gritz')} with Sneak (a cage on the foe you look at).",
    f"- Spirit level 20: the fourth key becomes {tech('blut_vene')}, which halves damage taken but stops your shots.",
    f"- {lang(f'stage.{NS}.quincy.2')} (level {level[2]}): the wide bow. The technique key is {tech('licht_regen')}, a volley of arrows; {tech('heizen')} moves to Sneak and the step key.",
    f"- {lang(f'stage.{NS}.quincy.3')} (level {level[3]}): Sneak and the release key. Wings of light, piercing arrows. Sneak and the step key is {tech('sankt_zwinger')}, a prison of light.",
    f"- {lang(f'stage.{NS}.quincy.4')} (level {level[4]}): in {lang(f'stage.{NS}.quincy.3')}, Sneak and the fourth key is {tech('sklaverei')}, which draws Reishi from the world for a while.",
    "- Ginto: fill empty tubes at a water source, then craft them into spells. Anyone can throw them; a Quincy gets the full effect.",
    "A Quincy destroys Hollows instead of purifying them: 25% more spirit XP (the same bonus a Soul Reaper gets), but no Konso, and killing too many tips the balance of souls.",
    "@items bleachmod:quincy_cross bleachmod:seele_schneider bleachmod:ginto bleachmod:ginto_heizen bleachmod:ginto_gritz bleachmod:ginto_wolke bleachmod:ginto_sprenger",
])
topic("bleach_fullbringer", "The Fullbringer path", "memento", [
    "Your Fullbring Focus makes you a Fullbringer. It is kept on death; carry it, or your keys do nothing. (Found outside the roll, a Memento used with 8 Hollow Fragments in your inventory becomes one.)",
    f"- From the start: {tech('dirty_boots')} on the release key (a stomp that throws foes up), {tech('bringer_blast')} on the technique key, {tech('bringer_light')} on the step key (chains in the air) and {tech('el_directo')} on the fourth key (a charged punch down a line). Short falls do not hurt and you mine faster.",
    f"- {lang(f'stage.{NS}.fullbringer.2')} (level {level[2]}): absorb 50 Hollow Fragments into the Focus. The release key puts on the clad form and {tech('dirty_boots')} moves to Sneak; the technique key becomes a blade wave.",
    f"- {tech('soul_pull')} (Sneak and the technique key, from the second stage): pull the block you look at and throw it.",
    f"- {lang(f'stage.{NS}.fullbringer.3')} (level {level[3]}): absorb a Vasto Core. The full bone suit, a piercing wave, and {tech('la_muerte')} on the fourth key (a charged blow into the ground).",
    "@items bleachmod:memento bleachmod:fullbring_focus",
])
PS = "combat/PathStats.java"
topic("bleach_hollow", "The Hollow role", "bound_mask", [
    "The Bound Mask makes you a Hollow. It is your own mask: it cannot be dropped or lost, and without it your keys do nothing. With an empty hand you strike with claws.",
    "A Hollow grows by eating. Everything you kill leaves a soul for 45 seconds; only you can eat it for the first 5, then any Hollow. Walk into it: it gives Reiatsu, health, hunger and spirit XP back, and a creature of 40 health or more counts toward your next stage. A small creature is only a snack.",
    f"- {lang(f'stage.{NS}.hollow.1')}: {tech('hollow_roar')} on the release key (slows and weakens what is in front of you), {tech('rend')} on the technique key, {tech('hollow_lunge')} on the step key, {tech('acid_spit')} on the fourth key and {tech('pounce')} with Sneak.",
    f"- {lang(f'stage.{NS}.hollow.2')} (level {level[2]} and {const(PS, 'HOLLOW_STAGE2_DEVOURED')} Devoured points): the technique key fires {tech('cero')}; {tech('rend')} moves to Sneak. Lesser Hollows leave you alone.",
    f"- {lang(f'stage.{NS}.hollow.3')} (level {level[3]} and a Vasto Lorde or an Espada devoured): the mask breaks to a remnant. The release key draws the Sealed Blade. {tech('bala')} with Sneak and the technique key, {tech('sonido')} on the step key and {tech('descorrer')} with Sneak, {tech('hierro')} on the fourth key and {tech('cero_doble')} with Sneak (it swallows a shot and sends a Cero back).",
    f"- {lang(f'stage.{NS}.hollow.4')} (level {level[4]} and the Horned Hollow): Sneak and the release key. The technique key becomes {tech('gran_rey_cero')} and the {tech('hollow_roar')} grows.",
    f"The {tech('cero')} gathers before it fires, and it is wider and stronger at every stage.",
    "Soul Society hunts Hollows. Your stage shows on your body: the mask, the horns and tail, the remnant and the sheathed blade.",
    "@items bleachmod:bound_mask bleachmod:arrancar_zanpakuto",
    "@link topic:bleach_hollow_classes|Hollows and their classes",
])

# --- 3. Hollows
topic("bleach_hollow_classes", "Hollows and their classes", "hollow_fragment", [
    "A Hollow is a lost soul with a white mask and a hole where its heart was. Five kinds in each of four classes:",
    f"- {lang(f'guide.{NS}.ui.class.1')}: the living world at night and the dunes of Hueco Mundo. They drop Hollow Fragments.",
    f"- {lang(f'guide.{NS}.ui.class.2')}: towering Menos of Hueco Mundo; they fire Cero. Menos Shards, often a Garganta Shard.",
    f"- {lang(f'guide.{NS}.ui.class.3')}: smaller, smarter Menos. Adjuchas Fangs.",
    f"- {lang(f'guide.{NS}.ui.class.4')}: rare bosses of Hueco Mundo. A Vasto Core and a Garganta Shard, always.",
    "Hollows drop Kan too. Every kind has a mask trophy; some have a relic.",
    "@items bleachmod:hollow_fragment bleachmod:menos_shard bleachmod:adjuchas_fang bleachmod:vasto_core bleachmod:garganta_shard",
])
topic("bleach_first_encounters", "First encounters", "fishbone_d_mask", [
    "The first time a kind of Hollow you have never killed comes for you, it is an Encounter: a name card, a roar and a boss bar.",
    "How hard it fights depends on the pressure gap between you at the start:",
    f"- Beneath you (you are {abs(const('entity/EncounterStats.java', 'GAP_BENEATH_MAX'))} or more above it): only the name card.",
    "- Worthy: a boss bar and more health.",
    "- Dangerous: much more health and damage, and it enrages when hurt.",
    "- Overwhelming: twice the health and enraged. Run.",
    f"The first kill of a kind pays {const('entity/EncounterStats.java', 'FIRST_KILL_XP_MULTIPLIER')} times the spirit XP and Kan, its mask trophy for sure, and its relic if it has one.",
])
topic("bleach_konso", "Plus souls and Konso", "soul_candy", [
    lang(f"guide.{NS}.being.plus"),
    "Use your sword's hilt on a Plus to send it on. It grows your Asauchi and gives spirit XP, but nothing in Soul Society: the soul has already crossed over.",
    "@link mob:bleachmod:plus|The Plus",
])
topic("bleach_foes", "Bosses and the story", "vasto_horned_mask", [
    "The strongest of the spirit world are in the Bosses chapter, under \"Bleach\":",
    "- Vasto Lorde: rare bosses of Hueco Mundo. A Vasto Core and a Garganta Shard, always. The Horned Hollow alone drops the Hollow Mask.",
    "- Gotei 13 captains: duel them in the Seireitei. A first win pays, and the duels raise your rank.",
    "- Espada: in Las Noches, and the Privaron Espada in their towers. Deal a large share of the damage that defeats one to win its sigil.",
    f"The story is the Handbook's quest path, from your first Hollow onward. It shows in this pack's quest path as the {lang(f'quest.{NS}.arsenal.path')} tab.",
    "@link chapter:bosses|Bosses",
    "@link mob:bleachmod:vasto_horned|The Horned Hollow",
    "@link topic:bleach_handbook|The Soul Reaper's Handbook",
])

# Where each creature lives: Hollows in the Bestiary, bosses with the bosses, the souls and people of the spirit world
# with the pack's other characters in People and allies.
HOLLOW_HOMES = {1: (BESTIARY, "Bleach: Hollows"), 2: (BESTIARY, "Bleach: Gillian"), 3: (BESTIARY, "Bleach: Adjuchas"),
                4: (BOSSES, "Bleach: Vasto Lorde")}
# Creatures outside the Hollow classes, every one named: a new creature with no home fails the run.
MOB_HOMES = [
    # Jidanbo, the West Gate's giant gatekeeper, has a boss bar and fights all but Soul Reapers: a boss of the Seireitei.
    (r"captain_.*|jidanbo", BOSSES, "Bleach: Gotei 13"),
    (r"espada_.*|privaron_.*", BOSSES, "Bleach: Espada"),
    # Hostile spirits of no Hollow class: the Arrancar guards of Las Noches, and Kototsu, the Dangai's unkillable Cleaner.
    (r"arrancar|kototsu", BESTIARY, "Bleach: other spirits"),
    # Souls, traders and allies. The unseated Soul Reapers guard the Seireitei on your side: people, not bosses.
    (r"plus|mod_soul|soul_reaper|urahara|rukongai_merchant|expedition_survivor|exile_.*|bawabawa", PEOPLE, "Bleach"),
]
NOT_CREATURES = {"seat"}  # an invisible entity you sit on, with no page of its own

# The arsenal's creature page fits the title (drawn at 4/3) to about 113 font pixels and draws the "sub" line under it
# in gold at 2/3 scale, uncut (ClientGuideScreen.mobPage). A long name is cut there with "...", so each creature gets a
# short "name" and its rank goes in "sub": a trailing "(rank)" in the lang name moves to the sub line, a captain's title
# moves there with the division, and a name still too long gets a short form below. Widths use the default font's
# advances (glyph width + 1 pixel); a name or sub line wider than its limit fails the run.
TITLE_MAX_PX = 113
SUB_MAX_PX = 113 * (4 / 3) / (2 / 3)
FONT_ADVANCE = {" ": 4, "!": 2, '"': 4, "'": 2, "(": 4, ")": 4, "*": 4, ",": 2, ".": 2, ":": 2, ";": 2, "<": 5, ">": 5,
                "@": 7, "I": 4, "[": 4, "]": 4, "`": 3, "f": 5, "i": 2, "k": 5, "l": 3, "t": 4, "{": 4, "|": 2, "}": 4,
                "~": 7}
CAPTAIN_DIVISION = {"captain_yamamoto": 1, "captain_soi_fon": 2, "captain_byakuya": 6, "captain_hitsugaya": 10,
                    "captain_kenpachi": 11}
SHORT_NAME = {"espada_grimmjow": "Grimmjow"}  # "Grimmjow Jaegerjaquez" is 120 pixels


def font_px(s):
    return sum(FONT_ADVANCE.get(c, 6) for c in s)


def ordinal(n):
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def short_title(e, m):
    """Splits the rank out of a creature's lang name into m["sub"]; returns the name to show as the page title."""
    full = ent(e)
    title, rank = full, ""
    paren = re.fullmatch(r"(.+?)\s*\(([^()]+)\)", full)
    if paren:
        title, rank = paren.group(1), paren.group(2)
    cap = re.match(r"(Captain-Commander|Captain)\s+(.+)", title)
    if cap:
        title = cap.group(2)
        div = CAPTAIN_DIVISION.get(e)
        rank = f"{cap.group(1)}, {ordinal(div)} Division" if div else f"{cap.group(1)}, Gotei 13"
    title = SHORT_NAME.get(e, title)
    if rank and rank.lower() not in m.get("sub", "").lower():
        m["sub"] = rank + (", " + m["sub"] if m.get("sub") else "")
    return title

mobs = {}
for e in sorted(k[len(f"entity.{NS}."):] for k in LANG if k.startswith(f"entity.{NS}.") and k.count(".") == 2):
    if e in ITEM_SET or "projectile" in e or e in NOT_CREATURES:
        continue  # projectiles and placeables (spirit projectile, leech, training dummy) are not creatures to read about
    text = LANG.get(f"guide.{NS}.being.{e}", "")
    k = KINDS.get(e)
    home = HOLLOW_HOMES[k["tier"]] if k and k["tier"] > 0 else next(((c, g) for p, c, g in MOB_HOMES if re.fullmatch(p, e)), None)
    if home is None:
        die(f"creature {e} has no home in MOB_HOMES")
    m = {"chapter": home[0], "group": home[1], "text": text}
    if k and k["tier"] > 0:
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
        m.update(sub=lang(f"guide.{NS}.ui.class.plus"), where="The living world, near shrines and graveyards.")
    else:
        sites = {"soul_reaper": "seireitei", "jidanbo": "seireitei", "arrancar": "las_noches", "urahara": "urahara_shop",
                 "rukongai_merchant": "rukongai_village", "expedition_survivor": "lost_expedition_camp"}
        if e.startswith("captain_"):
            sites[e] = "seireitei"
        if e.startswith("espada_"):
            sites[e] = "las_noches"
        if e.startswith("privaron_"):
            sites[e] = "privaron_tower_" + e.split("_", 1)[1]
        if e in sites:
            m["where"] = f"{SITE_NAME[sites[e]]}."
        elif e.startswith("exile_") or e == "bawabawa":
            m["where"] = "The dunes of Hueco Mundo."
        elif e == "kototsu":
            m["where"] = "The Dangai."
    title = short_title(e, m)
    if title != ent(e):
        m["name"] = title
    drops = DROPS.get(e, [])
    if drops:
        m["items"] = drops
    mobs[e] = m

too_wide = [f"{e}: title \"{m.get('name', ent(e))}\" is {font_px(m.get('name', ent(e)))} px (max {TITLE_MAX_PX})"
            for e, m in mobs.items() if font_px(m.get("name", ent(e))) > TITLE_MAX_PX]
too_wide += [f"{e}: sub \"{m['sub']}\" is {font_px(m['sub'])} px (max {SUB_MAX_PX:.0f})"
             for e, m in mobs.items() if font_px(m.get("sub", "")) > SUB_MAX_PX]
if too_wide:
    die("creature names too wide for the compendium page (add a SHORT_NAME):\n  " + "\n  ".join(too_wide))

# --- 4. Worlds
for d, icon in (("soul_society", "rukon_planks"), ("hueco_mundo", "hueco_sand"), ("dangai", "hell_butterfly"), ("royal_palace", "reishukaku")):
    topic(f"bleach_world_{d}", lang(f"guide.{NS}.dim_page.{d}.name"), icon, [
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
    "surrender_shrine": ("surrender_altar", [
        "# Layer by layer, the altar's front to the south",
        "- Layer 1: a 5 by 5 floor of Ishidatami.",
        "- Layer 2: the Altar of Surrender one block in from the north edge, facing south. An Incense Burner just south of it, a Meditation Mat south of that. A Vermilion Pillar on each corner.",
        "- Layer 3: a Vermilion Pillar on each corner.",
        "- Layer 4: a Spirit Lantern on each corner pillar.",
        "The altar is placed facing you; the mat goes in front of it. Use the altar empty-handed to see what is missing.",
        "Lay your sealed sword on the altar, then kneel (sneak) on the mat for 10 seconds. Kneeling on a Reforging Pool with the sword in hand works too.",
        "@items bleachmod:surrender_altar bleachmod:ishidatami bleachmod:incense_burner bleachmod:meditation_mat bleachmod:vermilion_pillar bleachmod:spirit_lantern bleachmod:reforging_pool",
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
    topic(f"bleach_build_{b}", lang(f"guide.{NS}.build.{b}.name"), icon, [what] + layers)

DIM_GROUP = {"OVERWORLD": "Bleach: the living world", "SOUL_SOCIETY": "Bleach: Soul Society", "HUECO_MUNDO": "Bleach: Hueco Mundo"}
for sid, icon, dim in SITES:
    k = f"guide.{NS}.found.{sid}."
    loot = [i for i in SITE_LOOT.get(sid, [])][:18]
    found = [
        "# " + lang(f"guide.{NS}.ui.rarity"), lang(k + "rarity"),
        "# " + lang(f"guide.{NS}.ui.guards"), lang(k + "guards"),
        "# " + lang(f"guide.{NS}.ui.loot"), lang(k + "loot"),
    ] + items_line(loot)
    if sid in SITE_TOPIC:
        # The structure is the whole of its world: its finding, guards and loot go on the world's page.
        page = next((t for t in topics if t["id"] == SITE_TOPIC[sid]), None)
        if page is None:
            die(f"structure {sid} is folded into {SITE_TOPIC[sid]}, which is not written")
        page["text"] += found
        continue
    topic(f"bleach_site_{sid}", SITE_NAME[sid], icon, [lang(k + "about")] + found, group=DIM_GROUP[dim])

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
    home = place(i)
    if home is None:
        continue
    entry = {"chapter": home[0], "group": home[1], "from": sources_for(i)}
    n = note(i)
    if n:
        entry["note"] = n
    items[i] = entry
if UNPLACED:
    die(f"items that are no block and match no row of PLACES (add a row, by what each is): {', '.join(UNPLACED)}")

sources = {
    "comment": "Generated by ModSource/tools/compat/build_compendium.py; do not edit. Upgrade Arsenal guide schema, bleachmod namespace.",
    "name": lang(f"itemGroup.{NS}"),
    "items": items,
    "fallback": {"chapter": SERIES, "group": "Gear"},
    "groups": GROUPS,
    "hidden": hidden,
    "mobs": mobs,
}
topics_json = {
    "chapters": [{"id": c, "title": t, "icon": icon, "color": col, "text": txt} for c, t, icon, col, txt in CHAPTERS],
    "topics": topics,
    # Other names a search word may stand for (GuideBook.synonyms reads an addon's next to the arsenal's).
    "synonyms": {"shinigami": ["soul reaper"], "reiatsu": ["spiritual pressure"], "kisuke": ["urahara"]},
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
known = ({f"topic:{t['id']}" for t in topics} | {f"chapter:{c[0]}" for c in CHAPTERS} | {f"chapter:{c}" for c in ARSENAL_HOMES}
         | {f"mob:{NS}:{e}" for e in mobs})

# Every page has a home: the series chapter or an arsenal chapter, and a group listed for it (or shared on purpose).
pages = ([(f"topic {t['id']}", t["chapter"], t["group"]) for t in topics] + [(f"item {i}", e["chapter"], e["group"]) for i, e in items.items()]
         + [(f"mob {e}", m["chapter"], m["group"]) for e, m in mobs.items()])
used = set()
for what, chapter, group in pages:
    if chapter != SERIES and chapter not in ARSENAL_HOMES:
        problems.append(f"{what}: chapter {chapter} is neither Bleach's nor a listed arsenal home")
    elif group not in GROUPS.get(chapter, []) and (chapter, group) not in SHARED:
        problems.append(f"{what}: group '{group}' is not listed for chapter {chapter}")
    used.add((chapter, group))
for chapter, groups in GROUPS.items():
    for g in groups:
        if (chapter, g) not in used:
            problems.append(f"group '{g}' of chapter {chapter} holds no page")
if set(GROUPS) - {SERIES} - set(ARSENAL_HOMES):
    problems.append(f"groups for unknown chapters: {sorted(set(GROUPS) - {SERIES} - set(ARSENAL_HOMES))}")

# The arsenal's own guide data, from the working copy next to this project when it is there: every home chapter must
# exist in it, our chapter id must not be one of its, and a group of ours in its chapter must not take one of its names.
ARSENAL_GUIDE = MOD.parent / "UpgradeArsenal/src/main/resources/assets/upgradearsenal/guide"
arsenal_note = ""
if (ARSENAL_GUIDE / "topics.json").is_file() and (ARSENAL_GUIDE / "sources.json").is_file():
    a_topics = json.loads((ARSENAL_GUIDE / "topics.json").read_text(encoding="utf-8"))
    a_sources = json.loads((ARSENAL_GUIDE / "sources.json").read_text(encoding="utf-8"))
    a_chapters = [c["id"] for c in a_topics.get("chapters", [])]
    for c in ARSENAL_HOMES:
        if c not in a_chapters:
            problems.append(f"home chapter '{c}' is not a chapter of Upgrade Arsenal's guide ({', '.join(a_chapters)})")
    for c, *_ in CHAPTERS:
        if c in a_chapters:
            problems.append(f"chapter id '{c}' is already one of Upgrade Arsenal's")
    a_groups = {c: set(g) for c, g in a_sources.get("groups", {}).items()}
    for t in a_topics.get("topics", []):
        a_groups.setdefault(t.get("chapter", "start"), set()).add(t.get("group", "Guide"))
    for it in list(a_sources.get("items", {}).values()) + list(a_sources.get("patterns", [])) + list(a_sources.get("mobs", {}).values()):
        if it.get("chapter") and it.get("group"):
            a_groups.setdefault(it["chapter"], set()).add(it["group"])
    for chapter, groups in GROUPS.items():
        for g in groups:
            if g in a_groups.get(chapter, set()):
                problems.append(f"group '{g}' of chapter {chapter} is already one of Upgrade Arsenal's (put it in SHARED if meant)")
    for chapter, g in SHARED:
        if g not in a_groups.get(chapter, set()):
            problems.append(f"shared group '{g}' is not a group of Upgrade Arsenal's chapter {chapter}")
    arsenal_note = f"; homes checked against {ARSENAL_GUIDE}"
else:
    arsenal_note = f"; NOTE: no Upgrade Arsenal working copy at {ARSENAL_GUIDE}, home chapter ids not checked"

for l in links:
    if l.startswith("item:"):
        refs.append(l[5:])
    elif l.startswith("group:"):
        c, _, g = l[6:].partition("/")
        if (c, g) not in used:
            problems.append("link to a group that holds no Bleach page: " + l)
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
homes = sorted({c for _, c, _ in pages} - {SERIES})
print(f"wrote {len(CHAPTERS)} chapter of its own, pages in {len(homes)} arsenal chapters ({', '.join(homes)}), {len(topics)} topics, "
      f"{len(items)} items ({len(hidden)} hidden) and {len(mobs)} creatures to {OUT}{arsenal_note}")
