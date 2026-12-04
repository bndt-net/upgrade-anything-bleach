#!/usr/bin/env python3
"""Generate history-book loot tables from the Markdown files beside this script.

Verified against References/ModdingDocs/minecraft-sources-26.3:
  net/minecraft/world/item/component/WrittenBookContent.java
      CODEC: title (Filterable<string, max 32 chars>), author (string),
      generation (0..3, optional), pages (list of Filterable<Component>, each a
      plain string/text component or {"raw": ..., "filtered": ...}), resolved.
  net/minecraft/server/network/Filterable.java (page/title wrapper codec)
  net/minecraft/network/chat/ComponentSerialization.java (flatRestrictedCodec 32767)
  net/minecraft/world/level/storage/loot/functions/SetComponentsFunction.java
      (function "minecraft:set_components", field "components")
  net/minecraft/world/level/storage/loot/LootPool.java (rolls, entries, "modifier")
  net/minecraft/world/level/storage/loot/entries/NestedLootTable.java
      (entry "minecraft:loot_table", field "value")
  data/minecraft/loot_table/equipment/trial_chamber.json (set_components example;
      entries use "modifier", not "functions", in 26.x)

Also writes the same texts for the Soul Reaper's Handbook (Lore section): lang keys
lore.bleachmod.<id>.title / .author / .page<n> into tools/lang/books.json (merge with
build_lang.py) and assets/bleachmod/handbook/lore.json (book ids, group, page count).

Fails loudly when a title is over 32 chars, a page over PAGE_LIMIT chars, or a
book has fewer than 6 or more than 12 pages.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent.parent / "src/main/resources/data/bleachmod/loot_table/books"
NS = "bleachmod"
TITLE_MAX = 32      # WrittenBookContent.CODEC: Codec.string(0, 32)
PAGE_LIMIT = 240    # our own limit: ~14 lines x ~19 chars in the book screen
MIN_PAGES, MAX_PAGES = 6, 12

QUINCY_FULLBRING = {"the_quincy_and_the_great_purge", "fullbring_the_soul_of_things"}
# Handbook Lore section: the same texts, as lang keys (tools/lang/books.json, merged by build_lang.py) and an index
# asset the handbook reads (assets/bleachmod/handbook/lore.json). Group of each book; unlisted books go to "other".
LANG_OUT = HERE.parent / "lang" / "books.json"
LORE_INDEX = HERE.parent.parent / "src/main/resources/assets/bleachmod/handbook/lore.json"
GROUP_ORDER = ["souls", "soul_society", "hueco_mundo", "quincy", "other", "expedition"]
GROUPS = {
    "on_souls_and_hollows": "souls", "the_balance_of_souls": "souls", "the_menos_classes": "souls",
    "asauchi_and_the_naming_of_swords": "souls", "shikai_and_bankai": "souls",
    "founding_of_the_gotei_13": "soul_society", "the_thirteen_divisions": "soul_society",
    "kido_the_demon_arts": "soul_society", "the_royal_guard": "soul_society", "the_soul_king": "soul_society",
    "the_shiba_clan_and_the_cannon": "soul_society", "the_dangai": "soul_society",
    "hueco_mundo_and_las_noches": "hueco_mundo", "the_arrancar_and_the_espada": "hueco_mundo",
    "the_quincy_and_the_great_purge": "quincy",
    "the_visored": "other", "fullbring_the_soul_of_things": "other", "urahara_field_notes": "other",
    "expedition_journal_1": "expedition", "expedition_journal_2": "expedition", "expedition_journal_3": "expedition",
}

QUINCY_POOL = ["the_quincy_and_the_great_purge", "the_balance_of_souls", "on_souls_and_hollows"]


def fail(msg):
    sys.exit("build_books: ERROR: " + msg)


def parse(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    if len(lines) < 3 or not lines[0].startswith("# "):
        fail(f"{path.name}: first line must be '# Title'")
    title = lines[0][2:].strip()
    if not lines[1].startswith("author:"):
        fail(f"{path.name}: second line must be 'author: ...'")
    author = lines[1][len("author:"):].strip()
    pages, cur = [], []
    for ln in lines[2:]:
        if ln.strip() == "---":
            pages.append(cur)
            cur = []
        else:
            cur.append(ln.rstrip())
    pages.append(cur)
    pages = ["\n".join(p).strip() for p in pages if "".join(p).strip()]
    if len(title) > TITLE_MAX:
        fail(f"{path.name}: title '{title}' is {len(title)} chars (max {TITLE_MAX})")
    if not MIN_PAGES <= len(pages) <= MAX_PAGES:
        fail(f"{path.name}: {len(pages)} pages (need {MIN_PAGES}-{MAX_PAGES})")
    for i, p in enumerate(pages, 1):
        if len(p) > PAGE_LIMIT:
            fail(f"{path.name}: page {i} is {len(p)} chars (max {PAGE_LIMIT})")
    return title, author, pages


def item_table(title, author, pages):
    return {
        "type": "minecraft:chest",
        "pools": [{
            "rolls": 1,
            "entries": [{
                "type": "minecraft:item",
                "name": "minecraft:written_book",
                "modifier": {
                    "type": "minecraft:set_components",
                    "components": {
                        "minecraft:written_book_content": {
                            "title": title,
                            "author": author,
                            "pages": pages,
                        }
                    },
                },
            }],
        }],
    }


def pick_table(entries):
    return {
        "type": "minecraft:chest",
        "pools": [{
            "rolls": 1,
            "entries": [
                {"type": "minecraft:loot_table", "value": f"{NS}:books/{i}", "weight": w}
                for i, w in entries
            ],
        }],
    }


def write(name, obj):
    (OUT / f"{name}.json").write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    ids = []
    lang = {}
    index = []
    for md in sorted(HERE.glob("*.md")):
        title, author, pages = parse(md)
        write(md.stem, item_table(title, author, pages))
        ids.append(md.stem)
        key = f"lore.{NS}.{md.stem}"
        lang[key + ".title"] = title
        lang[key + ".author"] = author
        for n, page in enumerate(pages):
            lang[f"{key}.page{n}"] = page
        index.append({"id": md.stem, "group": GROUPS.get(md.stem, "other"), "pages": len(pages)})
        print(f"{md.stem}: '{title}' by {author}, {len(pages)} pages")
    index.sort(key=lambda e: (GROUP_ORDER.index(e["group"]), e["id"]))
    LANG_OUT.write_text(json.dumps(lang, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    LORE_INDEX.parent.mkdir(parents=True, exist_ok=True)
    LORE_INDEX.write_text(json.dumps({"groups": GROUP_ORDER, "books": index}, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {len(lang)} handbook lang keys to {LANG_OUT.name} and {LORE_INDEX.name}")
    write("random", pick_table([(i, 1 if i in QUINCY_FULLBRING else 4) for i in ids if not i.startswith("expedition_journal_")]))  # journals are found only at the Lost Expedition camp
    for i in QUINCY_POOL:
        if i not in ids:
            fail(f"random_quincy refers to missing book {i}")
    write("random_quincy", pick_table([(i, 1) for i in QUINCY_POOL]))
    print(f"wrote {len(ids)} books + random + random_quincy to {OUT}")


if __name__ == "__main__":
    main()
