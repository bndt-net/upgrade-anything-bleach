#!/usr/bin/env python3
"""Writes assets/bleachmod/handbook/index.json for the Soul Reaper's Handbook (Index section).

Run from anywhere:  python ModSource/tools/handbook/build_handbook_index.py
Re-run after adding recipes or loot tables. Reads only the mod's own data files:
  - data/bleachmod/recipe/*.json        -> how an item is made ("craft", "smelt", "cut")
  - data/bleachmod/loot_table/chests     -> "chest"
  - data/bleachmod/loot_table/entities   -> "drop", and each entity's drop list
  - data/bleachmod/loot_table/blocks     -> "harvest" (a block that drops something other than itself)
Quest rewards are added in game from the quest book itself.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "src/main/resources"
DATA = ROOT / "data/bleachmod"
OUT = ROOT / "assets/bleachmod/handbook/index.json"
NS = "bleachmod:"

RECIPE_KIND = {
    "minecraft:crafting_shaped": "craft", "minecraft:crafting_shapeless": "craft", "minecraft:crafting_transmute": "craft",
    "minecraft:smelting": "smelt", "minecraft:blasting": "smelt", "minecraft:smoking": "smelt",
    "minecraft:campfire_cooking": "smelt", "minecraft:stonecutting": "cut",
}


def items_in(node, out):
    """Every item named by a loot entry, anywhere in the table."""
    if isinstance(node, dict):
        if node.get("type") == "minecraft:item" and isinstance(node.get("name"), str):
            out.append(node["name"])
        for v in node.values():
            items_in(v, out)
    elif isinstance(node, list):
        for v in node:
            items_in(v, out)
    return out


def main():
    obtain: dict[str, set] = {}

    def add(item, kind):
        if item.startswith(NS):
            obtain.setdefault(item, set()).add(kind)

    for f in sorted((DATA / "recipe").glob("*.json")):
        r = json.loads(f.read_text(encoding="utf-8"))
        kind = RECIPE_KIND.get(r.get("type"))
        res = r.get("result")
        rid = res.get("id") if isinstance(res, dict) else res if isinstance(res, str) else None
        if kind and rid:
            add(rid, kind)
    for f in sorted((DATA / "loot_table/chests").rglob("*.json")):
        for i in items_in(json.loads(f.read_text(encoding="utf-8")), []):
            add(i, "chest")
    drops = {}
    for f in sorted((DATA / "loot_table/entities").glob("*.json")):
        found = items_in(json.loads(f.read_text(encoding="utf-8")), [])
        for i in found:
            add(i, "drop")
        drops[NS + f.stem] = sorted(set(found), key=found.index)
    for f in sorted((DATA / "loot_table/blocks").glob("*.json")):
        for i in items_in(json.loads(f.read_text(encoding="utf-8")), []):
            if i != NS + f.stem:
                add(i, "harvest")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"obtain": {k: sorted(v) for k, v in sorted(obtain.items())}, "drops": drops},
                              indent=1) + "\n", encoding="utf-8")
    print(f"wrote {len(obtain)} item sources and {len(drops)} drop lists to {OUT}")


if __name__ == "__main__":
    main()
