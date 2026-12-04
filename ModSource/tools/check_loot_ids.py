"""Check the mod's loot tables and recipes for ids that would break the data load in 26.3.

Walks every JSON under data/bleachmod/loot_table and data/bleachmod/recipe and reports:
  1. references to loot tables (minecraft:loot_table entries, or any "bleachmod:<path>" value naming a table
     folder such as chests/ or books/) that have no file;
  2. bleachmod: item ids with no assets/bleachmod/items/<id>.json that are not inside a pool guarded by
     "neoforge:conditions": [{"type": "neoforge:registered", "value": "bleachmod:<id>"}].

Usage: python ModSource/tools/check_loot_ids.py   (exit code 1 when anything is found)
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = os.path.join(HERE, "..", "src", "main", "resources")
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
    print(f"{len(files)} files checked, {problems} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
