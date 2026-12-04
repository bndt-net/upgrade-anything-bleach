"""Regenerate every Artist texture and the 8x preview contact sheets.

    python ModSource/tools/textures/build_all.py [module ...]
"""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from pixlib import ITEM_DIR, BLOCK_DIR, PREVIEW_DIR, contact_sheet  # noqa: E402

# Order matters where two scripts draw the same id: the later one wins. charms.py renders every charm in
# tools/models/items/worn_designs.py; combat_new, boss_drops, batch5 and goods run after it, so their own
# sprites stay the committed icons for the charms they also draw (reiatsu_weights, the boss drops, the
# Privaron numbers, gigai_charm, squad_four_satchel).
MODULES = ["weapons", "items", "projectiles", "eggs", "blocks", "armor",
           "faction_items", "faction_eggs", "armor_sets", "preview_new", "charms",
           "forge_items", "combat_new", "boss_drops", "preview_batch3", "world_new", "batch5", "batch6", "goods", "wildlife", "decor", "decor_banners", "hollow_path",
           "hollow_skill_icons"]


def main(mods):
    for m in mods:
        importlib.import_module(m).main()
    items = sorted(os.path.join(ITEM_DIR, f) for f in os.listdir(ITEM_DIR)
                   if f.endswith(".png") and not f.endswith("_spawn_egg.png"))
    eggs = sorted(os.path.join(ITEM_DIR, f) for f in os.listdir(ITEM_DIR) if f.endswith("_spawn_egg.png"))
    if items:
        contact_sheet(items, os.path.join(PREVIEW_DIR, "items.png"), scale=8, cols=6)
    if eggs:
        contact_sheet(eggs, os.path.join(PREVIEW_DIR, "eggs.png"), scale=8, cols=7)
    if os.path.isdir(BLOCK_DIR):
        blocks = sorted(os.path.join(BLOCK_DIR, f) for f in os.listdir(BLOCK_DIR) if f.endswith(".png"))
        if blocks:
            contact_sheet(blocks, os.path.join(PREVIEW_DIR, "blocks.png"), scale=8, cols=6, tile=2)
    print("items", len(items), "eggs", len(eggs))


if __name__ == "__main__":
    main(sys.argv[1:] or MODULES)
