"""Check the mod's loot tables and recipes for ids that would break the data load in 26.3.

Walks every JSON under data/bleachmod/loot_table and data/bleachmod/recipe and reports:
  1. references to loot tables (minecraft:loot_table entries, or any "bleachmod:<path>" value naming a table
     folder such as chests/ or books/) that have no file;
  2. bleachmod: item ids with no assets/bleachmod/items/<id>.json that are not inside a pool guarded by
     "neoforge:conditions": [{"type": "neoforge:registered", "value": "bleachmod:<id>"}].

Loot is kept per mod and per theme (owner rule 2026-12-04: Bleach structures hold only Bleach items plus vanilla,
and Bleach items are found in Bleach structures only). It also fails on:
  3. FOREIGN IN BLEACH CHEST: a table under data/bleachmod/loot_table/chests (or a table it pulls in) naming any id
     outside bleachmod:, minecraft: and neoforge:, an item tag that is not bleachmod's own (vanilla tags are
     extended by other mods), or a loot table outside bleachmod:;
  4. BLEACH OUTSIDE BLEACH: a loot modifier (data/*/loot_modifiers in either mod) aimed at a chest table that is not
     bleachmod's, or aimed at no table at all, that can add a bleachmod: item; any loot table outside
     data/bleachmod/loot_table (Upgrade Arsenal's, or anything under data/minecraft) naming bleachmod:; Bleach Java
     that hooks LootTableLoadEvent; Upgrade Arsenal Java that adds to loot (LootTableLoadEvent, addPool,
     setLootTable) and names bleachmod:;
  5. MISSING CHEST TABLE: a chest(..., "<table>") call in Bleach's structure/ code with no chests/<table>.json;
  6. THEME LEAK (Upgrade Arsenal, when ../UpgradeArsenal exists): a themed chest table (titan_* = Attack on Titan,
     hxh_* = Hunter x Hunter, dungeon_* / lair_* / malevolent_shrine = Jujutsu Kaisen) naming another theme's
     item (lists THEMED below). Generic tables (common, rare, sunken, boss_room, cave_*) are not checked. Items in
     UNCLEAR are printed as THEME? warnings without failing, until the owner rules on them.
Upgrade Arsenal pools added from Java (TitanLoot, SixEyes, CursedToolsLoot, CaveLoot, Fingers, ...) cannot be seen
from here; Upgrade Arsenal's in-game self-tests are where those belong.

Usage: python ModSource/tools/check_loot_ids.py   (exit code 1 when anything is found)
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = os.path.join(HERE, "..", "src", "main", "resources")
JAVA = os.path.join(HERE, "..", "src", "main", "java", "com", "bleachmod")
UA = os.path.normpath(os.path.join(HERE, "..", "..", "UpgradeArsenal", "src", "main"))
DATA = os.path.join(MAIN, "data", "bleachmod")
LOOT = os.path.join(DATA, "loot_table")
RECIPE = os.path.join(DATA, "recipe")
ITEMS = os.path.join(MAIN, "assets", "bleachmod", "items")

# keys whose string value names an item or block (as opposed to a tag, a table, an entity or a type)
ITEM_KEYS = {"name", "item", "id", "result", "base", "addition", "template"}


def guarded_ids(node):
    """Ids named by neoforge:registered conditions on this node."""
    out = set()
    for c in node.get("neoforge:conditions", []) if isinstance(node, dict) else []:
        if isinstance(c, dict) and c.get("type") == "neoforge:registered":
            out.add(c.get("value"))
    return out


def walk(node, guards, found_items, found_tables, path, recipe):
    """Collects item ids (with whether a guard covers them) and loot-table references under {@code node}.

    In a recipe every "bleachmod:" string is an item (ingredients are bare strings or lists of them, results are
    {"id": ...}); only "type" values are skipped. In a loot table only values of ITEM_KEYS are items."""
    if isinstance(node, dict):
        guards = guards | guarded_ids(node)
        is_table_entry = node.get("type") in ("minecraft:loot_table", "loot_table")
        for k, v in node.items():
            if k in ("neoforge:conditions", "type"):
                continue
            if isinstance(v, str):
                if not v.startswith("bleachmod:"):
                    continue
                if is_table_entry and k in ("value", "name"):
                    found_tables.append((v, path))
                elif recipe or k in ITEM_KEYS:
                    found_items.append((v, v in guards, path))
            else:
                walk(v, guards, found_items, found_tables, path, recipe)
    elif isinstance(node, list):
        for v in node:
            if isinstance(v, str):
                if recipe and v.startswith("bleachmod:"):
                    found_items.append((v, v in guards, path))
            else:
                walk(v, guards, found_items, found_tables, path, recipe)


# ------------------------------------------------------------------ per-mod / per-theme rules

ID = re.compile(r"^#?([a-z0-9_.-]+):[a-z0-9_./-]+$")
CHEST_NAMESPACES = {"bleachmod", "minecraft", "neoforge"}

# Upgrade Arsenal items that clearly belong to one theme (exact ids or prefixes ending in "_").
THEMED = {
    "aot": ["odm_", "broken_odm_gear", "gas_canister", "gas_supply_tank", "ultrahard_blade", "thunder_spear",
            "scout_", "signal_flare_gun", "shifter_", "grenade_bundle", "blade_grip", "garrison_"],
    "jjk": ["jujutsu_", "cursed_naginata", "cursed_katana_hilt", "cursed_revolver_action", "cursed_round",
            "cursed_corpse", "curse_glasses", "sealing_talisman", "sukuna_finger", "offering_", "slaughter_demon",
            "split_soul_replica", "blindfold", "void_shard", "clouded_iris", "cursed_kunai", "vow_charm_",
            "executioner_sword", "yaga_sewing_kit", "death_painting_womb"],
    "hxh": ["greed_island_"],
}
# Materials whose theme is not settled (owner to rule): warned about in another theme's table, never failed.
UNCLEAR = {"iron_bamboo": "aot", "ultrahard_steel_ingot": "aot", "ultrahard_blend": "aot",
           "cursed_crystal": "jjk", "cursed_steel_ingot": "jjk"}


def table_theme(path):
    """Theme of an Upgrade Arsenal chest table path such as chests/titan_vault, or None for a generic one."""
    name = path.split("/", 1)[1] if path.startswith("chests/") else None
    if name is None:
        return None
    if name.startswith("titan_"):
        return "aot"
    if name.startswith("hxh_"):
        return "hxh"
    if name.startswith(("dungeon_", "lair_")) or name == "malevolent_shrine":
        return "jjk"
    return None


def item_theme(item_path):
    for theme, keys in THEMED.items():
        for k in keys:
            if (k.endswith("_") and item_path.startswith(k)) or item_path == k:
                return theme
    return None


def strings(node, key=None):
    """Every (key, string) pair under node, list members carrying their list's key."""
    if isinstance(node, dict):
        for k, v in node.items():
            yield from strings(v, k)
    elif isinstance(node, list):
        for v in node:
            yield from strings(v, key)
    elif isinstance(node, str):
        yield key, node


def load(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return None


def json_files(top):
    out = []
    for dirpath, _, names in os.walk(top):
        out += [os.path.join(dirpath, n) for n in names if n.endswith(".json")]
    return sorted(out)


def table_entries(node, out):
    """Collects the loot_table entries and tag entries under node."""
    if isinstance(node, dict):
        t = node.get("type")
        if t in ("minecraft:loot_table", "loot_table") and isinstance(node.get("value", node.get("name")), str):
            out.append(("table", node.get("value", node.get("name"))))
        if t in ("minecraft:tag", "tag") and isinstance(node.get("name"), str):
            out.append(("tag", node["name"]))
        for v in node.values():
            table_entries(v, out)
    elif isinstance(node, list):
        for v in node:
            table_entries(v, out)


def check_bleach_chests():
    """Rule 3: Bleach chest tables (and what they pull in) yield only Bleach and vanilla items."""
    problems = 0
    todo = [("bleachmod:chests/" + os.path.relpath(f, os.path.join(LOOT, "chests"))[:-5].replace(os.sep, "/"), None)
            for f in json_files(os.path.join(LOOT, "chests"))]
    seen = set()
    while todo:
        table, via = todo.pop()
        if table in seen:
            continue
        seen.add(table)
        where = table + (f" (pulled in by {via})" if via else "")
        data = load(os.path.join(LOOT, table.split(":", 1)[1] + ".json"))
        if data is None:
            continue  # missing or bad files are reported by the id check
        for k, s in strings(data):
            m = ID.match(s)
            if m and m.group(1) not in CHEST_NAMESPACES:
                print(f"FOREIGN IN BLEACH CHEST {where}: {s}")
                problems += 1
        refs = []
        table_entries(data, refs)
        for kind, ref in refs:
            ns = ref.lstrip("#").split(":", 1)[0]
            if kind == "tag" and ns != "bleachmod":
                print(f"FOREIGN IN BLEACH CHEST {where}: item tag {ref} (other mods add to it; list the items)")
                problems += 1
            elif kind == "table":
                if ns != "bleachmod":
                    print(f"FOREIGN IN BLEACH CHEST {where}: pulls in table {ref}")
                    problems += 1
                else:
                    todo.append((ref, table))
    return problems


def modifier_targets(node, out):
    if isinstance(node, dict):
        if node.get("type") == "neoforge:loot_table_id" and isinstance(node.get("loot_table_id"), str):
            out.append(node["loot_table_id"])
        for v in node.values():
            modifier_targets(v, out)
    elif isinstance(node, list):
        for v in node:
            modifier_targets(v, out)


def can_add_bleach(data):
    """Does this modifier (or the bleachmod table it adds) name a bleachmod: item? Custom types count as yes."""
    if any(s.startswith("bleachmod:") and k != "type" for k, s in strings(data)):
        return True
    return str(data.get("type", "")).startswith("bleachmod:")


def check_bleach_outside():
    """Rule 4: no bleachmod: item reaches a chest outside Bleach's own structures."""
    problems = 0
    resource_roots = [("bleachmod", MAIN)]
    if os.path.isdir(UA):
        resource_roots.append(("upgradearsenal", os.path.join(UA, "resources")))
    for mod, res in resource_roots:
        data_dir = os.path.join(res, "data")
        if not os.path.isdir(data_dir):
            continue
        for ns in sorted(os.listdir(data_dir)):
            for f in json_files(os.path.join(data_dir, ns, "loot_modifiers")):
                rel = f"{mod}: data/{ns}/" + os.path.relpath(f, os.path.join(data_dir, ns)).replace(os.sep, "/")
                data = load(f)
                if not isinstance(data, dict):
                    continue
                added = data
                if isinstance(data.get("table"), str) and data["table"].startswith("bleachmod:"):
                    added = load(os.path.join(LOOT, data["table"].split(":", 1)[1] + ".json")) or {}
                    added = {"type": "", "pools": added.get("pools", []), "_name": data["table"]}
                if not (can_add_bleach(data) or can_add_bleach(added)):
                    continue
                targets = []
                modifier_targets(data, targets)
                if not targets:
                    print(f"BLEACH OUTSIDE BLEACH {rel}: modifier aimed at every table can add bleachmod: items")
                    problems += 1
                for t in targets:
                    if t.split(":", 1)[-1].startswith("chests/") and not t.startswith("bleachmod:"):
                        print(f"BLEACH OUTSIDE BLEACH {rel}: adds bleachmod: items to {t}")
                        problems += 1
            for sub in ("loot_table", "loot_tables"):
                top = os.path.join(data_dir, ns, sub)
                if mod == "bleachmod" and ns == "bleachmod":
                    continue
                for f in json_files(top):
                    data = load(f)
                    hits = sorted({s for _, s in strings(data) if s.lstrip("#").startswith("bleachmod:")}) if data else []
                    if hits:
                        rel = f"{mod}: data/{ns}/{sub}/" + os.path.relpath(f, top).replace(os.sep, "/")
                        print(f"BLEACH OUTSIDE BLEACH {rel}: {', '.join(hits)}")
                        problems += 1
    for dirpath, _, names in os.walk(JAVA):
        for n in names:
            if n.endswith(".java"):
                with open(os.path.join(dirpath, n), encoding="utf-8", errors="replace") as fh:
                    if "LootTableLoadEvent" in fh.read():
                        print(f"BLEACH OUTSIDE BLEACH bleachmod: {n} hooks LootTableLoadEvent (use chest tables in Bleach structures)")
                        problems += 1
    ua_java = os.path.join(UA, "java")
    for dirpath, _, names in os.walk(ua_java):
        for n in names:
            if n.endswith(".java") and not n.endswith("Test.java"):
                with open(os.path.join(dirpath, n), encoding="utf-8", errors="replace") as fh:
                    src = fh.read()
                if "\"bleachmod:" in src and any(w in src for w in ("LootTableLoadEvent", "addPool(", "setLootTable(")):
                    print(f"BLEACH OUTSIDE BLEACH upgradearsenal: {n} adds to loot and names bleachmod:")
                    problems += 1
    return problems


def check_structure_chests():
    """Rule 5: every chest(...) table named in structure/ code exists."""
    problems = 0
    top = os.path.join(JAVA, "structure")
    for dirpath, _, names in os.walk(top):
        for n in sorted(names):
            if not n.endswith(".java"):
                continue
            with open(os.path.join(dirpath, n), encoding="utf-8", errors="replace") as fh:
                src = fh.read()
            for t in sorted(set(re.findall(r"\bchest\([^;]*?\"([a-z0-9_/]+)\"\s*\)", src))):
                if not os.path.exists(os.path.join(LOOT, "chests", t + ".json")):
                    print(f"MISSING CHEST TABLE structure/{n}: chests/{t}")
                    problems += 1
    return problems


def check_ua_themes():
    """Rule 6: Upgrade Arsenal's themed chest tables hold their own theme's items (plus neutral and vanilla)."""
    problems = 0
    top = os.path.join(UA, "resources", "data", "upgradearsenal", "loot_table")
    for f in json_files(os.path.join(top, "chests")):
        path = os.path.relpath(f, top)[:-5].replace(os.sep, "/")
        theme = table_theme(path)
        data = load(f)
        if theme is None or data is None:
            continue
        ids = sorted({s for _, s in strings(data) if s.startswith("upgradearsenal:")})
        for i in ids:
            p = i.split(":", 1)[1]
            other = item_theme(p)
            if other and other != theme:
                print(f"THEME LEAK  upgradearsenal:{path} ({theme}): {i} is {other}")
                problems += 1
            elif UNCLEAR.get(p) and UNCLEAR[p] != theme:
                print(f"THEME?      upgradearsenal:{path} ({theme}): {i} may be {UNCLEAR[p]} (owner to rule; not failed)")
    return problems


def main():
    files = []
    for top in (LOOT, RECIPE):
        for dirpath, _, names in os.walk(top):
            files += [os.path.join(dirpath, n) for n in names if n.endswith(".json")]
    tables = set()
    for f in files:
        if f.startswith(LOOT):
            tables.add("bleachmod:" + os.path.relpath(f, LOOT)[:-5].replace(os.sep, "/"))

    problems = 0
    for f in sorted(files):
        rel = os.path.relpath(f, DATA).replace(os.sep, "/")
        try:
            with open(f, encoding="utf-8") as fh:
                data = json.load(fh)
        except ValueError as e:
            print(f"BAD JSON      {rel}: {e}")
            problems += 1
            continue
        items, refs = [], []
        walk(data, set(), items, refs, rel, f.startswith(RECIPE))
        for t, _ in refs:
            if t not in tables:
                print(f"MISSING TABLE {rel}: {t}")
                problems += 1
        for i, guarded, _ in items:
            if guarded:
                continue
            if not os.path.exists(os.path.join(ITEMS, i.split(":", 1)[1] + ".json")):
                print(f"UNKNOWN ITEM  {rel}: {i} (no item model and no neoforge:registered guard)")
                problems += 1
    problems += check_bleach_chests()
    problems += check_bleach_outside()
    problems += check_structure_chests()
    if os.path.isdir(UA):
        problems += check_ua_themes()
    else:
        print("Upgrade Arsenal source not found next to ModSource: theme and cross-mod table checks on its side skipped")
    print(f"{len(files)} files checked, {problems} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
