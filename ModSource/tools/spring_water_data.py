"""Writes the Combat lane's brewing recipes for the Spring Water potions (combat/CombatPotions.java).

    python ModSource/tools/spring_water_data.py

Brewing is data-driven in Minecraft 26.3: every mix and every container change is a `minecraft:brewing` recipe, in
the same shape as data/minecraft/recipe/brewing/*.json in References/ModdingDocs/minecraft-sources-26.3. Vanilla does
not add the gunpowder (splash) and dragon's breath (lingering) steps for other mods' potions, so this script writes
them for each potion. Tipped arrows need nothing: vanilla's tipped_arrow recipe takes any lingering potion.

bleachmod:spring_water itself is never brewed: it only comes from a glass bottle used on the White Bone Hell spring.
Re-runnable: every file under data/bleachmod/recipe/brewing/ that this script owns is rewritten.
"""
import json
import os

TOOLS = os.path.dirname(os.path.abspath(__file__))
MODSRC = os.path.dirname(TOOLS)
OUT = os.path.join(MODSRC, "src", "main", "resources", "data", "bleachmod", "recipe", "brewing")
NS = "bleachmod"

CONTAINERS = ["potion", "splash_potion", "lingering_potion"]

# (input potion, reagent item, output potion), brewed in every container.
MIXES = [
    ("spring_water", "minecraft:redstone", "long_spring_water"),
    ("spring_water", "minecraft:glowstone_dust", "strong_spring_water"),
    ("spring_water", "bleachmod:reishi_dust", "reishi_infusion"),
    ("reishi_infusion", "minecraft:glowstone_dust", "strong_reishi_infusion"),
    ("spring_water", "bleachmod:hollow_fragment", "hollow_ward"),
    ("hollow_ward", "minecraft:redstone", "long_hollow_ward"),
]

POTIONS = [
    "spring_water", "long_spring_water", "strong_spring_water",
    "reishi_infusion", "strong_reishi_infusion",
    "hollow_ward", "long_hollow_ward",
]

# (input container, reagent, output container), for every potion.
TRANSFORMS = [
    ("potion", "minecraft:gunpowder", "splash_potion"),
    ("splash_potion", "minecraft:dragon_breath", "lingering_potion"),
]


def recipe(container_in, potion_in, reagent, container_out, potion_out):
    return {
        "type": "minecraft:brewing",
        "input": {
            "item": "minecraft:" + container_in,
            "potion_contents": {"potions": NS + ":" + potion_in},
        },
        "output": {
            "components": {"minecraft:potion_contents": {"potion": NS + ":" + potion_out}},
            "id": "minecraft:" + container_out,
        },
        "reagent": {"item": reagent},
    }


def write(name, data):
    path = os.path.join(OUT, name + ".json")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(data, indent=2) + "\n")


def main():
    os.makedirs(OUT, exist_ok=True)
    count = 0
    for container in CONTAINERS:
        for potion_in, reagent, potion_out in MIXES:
            write(f"{container}_{potion_in}_{reagent.split(':')[1]}", recipe(container, potion_in, reagent, container, potion_out))
            count += 1
    for potion in POTIONS:
        for c_in, reagent, c_out in TRANSFORMS:
            write(f"{c_in}_{potion}_{reagent.split(':')[1]}", recipe(c_in, potion, reagent, c_out, potion))
            count += 1
    print(f"wrote {count} brewing recipes to {OUT}")


if __name__ == "__main__":
    main()
