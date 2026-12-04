"""Offline preview of the mod's generated structures: records each layout without the game and draws it.

  python tools/preview/structures/render_structures.py [ids ...] [--seed N] [--terrain flat|slope] [--out DIR]
                                                        [--no-record] [--refresh-classpath]

Step 1 (record): runs PreviewLauncher.java (a headless FML loader, vanilla registries only, no world or server) which
calls com.bleachmod.structure.StructurePreview: every layout is written into a modelled world (flat or the steepest
accepted slope) and dumped to .cache/data/<seed>_<terrain>/<id>.json. Needs compiled classes (gradlew compileJava).
Step 2 (render): for each structure one PNG <out>/<id>.png (or <id>_slope.png): two isometric views from opposite
corners (front-right and back-left; -z is a structure's front), a top-down plan and floor plans cut at each chest's
room. Plans mark chests (gold squares), mobs (red), light sources (yellow) and covered floor with block light 0
(blue hatch: mobs can spawn there). Colours: mod blocks from the average of their own textures, vanilla blocks from a
small built-in palette (unknown ids are printed and drawn magenta).
"""
import argparse
import json
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
MODSRC = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
RES = os.path.join(MODSRC, "src", "main", "resources")
ASSETS = os.path.join(RES, "assets", "bleachmod")
CACHE = os.path.join(HERE, ".cache")
DEFAULT_JDK = os.path.join(os.path.expanduser("~"), ".jdks", "jdk-25.0.5.1+2")

SITES = ["urahara_shop", "hollow_den", "academy_dojo", "senkaimon_shrine", "las_noches_outpost", "menos_pit",
         "roadside_shrine", "torii_shrine", "soul_burial_ground", "abandoned_clinic", "visored_warehouse", "quincy_ruins",
         "xcution_hideout", "rukongai_village", "seireitei", "shiba_house", "royal_palace", "las_noches", "proving_pit",
         "privaron_tower_dordoni", "privaron_tower_cirucci", "privaron_tower_gantenbainne", "lost_expedition_camp",
         "menos_rift"]
OVERWORLD = ["urahara_shop", "hollow_den", "roadside_shrine", "torii_shrine", "soul_burial_ground", "abandoned_clinic",
             "visored_warehouse", "quincy_ruins", "xcution_hideout", "menos_rift"]


# ---------------------------------------------------------------------------------------------------------- record

def java_home():
    return os.environ.get("JAVA_HOME") or DEFAULT_JDK


def classpath(refresh):
    path = os.path.join(CACHE, "classpath.txt")
    if refresh or not os.path.exists(path):
        os.makedirs(CACHE, exist_ok=True)
        gradlew = os.path.join(MODSRC, "gradlew.bat" if os.name == "nt" else "gradlew")
        env = dict(os.environ, JAVA_HOME=java_home())
        subprocess.run([gradlew, "--init-script", os.path.join(HERE, "classpath.gradle"), "bleachPrintCp",
                        "-DcpOut=" + path, "--console=plain", "-q"], cwd=MODSRC, env=env, check=True)
    return open(path, encoding="utf-8").read().strip()


def record(ids, seed, terrain, refresh):
    cp = classpath(refresh)
    out = os.path.join(CACHE, "data", f"{seed}_{terrain}")
    os.makedirs(out, exist_ok=True)
    build = os.path.join(MODSRC, "build")
    java = os.path.join(java_home(), "bin", "java.exe" if os.name == "nt" else "java")
    cmd = [java, "--add-opens", "java.base/java.lang.invoke=ALL-UNNAMED", "--sun-misc-unsafe-memory-access=allow",
           "--enable-native-access=ALL-UNNAMED",
           "-Dfml.modFolders=bleachmod%%" + os.path.join(build, "classes", "java", "main") + os.pathsep
           + "bleachmod%%" + os.path.join(build, "resources", "main"),
           "-cp", cp, os.path.join(HERE, "PreviewLauncher.java"), os.path.join(CACHE, "game"), RES, out, str(seed), terrain] + ids
    p = subprocess.run(cmd, capture_output=True, text=True)
    for line in (p.stdout + p.stderr).splitlines():
        if line.startswith("preview ") or "Exception" in line or line.startswith("\tat com.bleachmod"):
            print(line)
    if p.returncode != 0:
        print(p.stderr[-3000:])
        sys.exit("recording failed")
    return out


# ---------------------------------------------------------------------------------------------------------- colours

DYES = {"white": (233, 236, 236), "orange": (240, 118, 19), "magenta": (189, 68, 179), "light_blue": (58, 175, 217),
        "yellow": (248, 197, 39), "lime": (112, 185, 25), "pink": (237, 141, 172), "gray": (62, 68, 71),
        "light_gray": (142, 142, 134), "cyan": (21, 137, 145), "purple": (121, 42, 172), "blue": (53, 57, 157),
        "brown": (114, 71, 40), "green": (84, 109, 27), "red": (160, 39, 34), "black": (20, 21, 25)}
TERRACOTTA = {"white": (209, 178, 161), "orange": (161, 83, 37), "light_blue": (113, 108, 137), "yellow": (186, 133, 35),
              "gray": (57, 42, 35), "light_gray": (135, 106, 97), "red": (143, 61, 46), "black": (37, 22, 16),
              "brown": (77, 51, 35), "green": (76, 83, 42), "cyan": (86, 91, 91), "blue": (74, 59, 91)}
CONCRETE = {"white": (207, 213, 214), "light_gray": (125, 125, 115), "gray": (54, 57, 61), "black": (8, 10, 15),
            "red": (142, 32, 32), "light_blue": (35, 137, 198), "orange": (224, 97, 0), "blue": (44, 46, 143),
            "yellow": (240, 175, 21), "green": (73, 91, 36), "brown": (96, 59, 31), "cyan": (21, 119, 136)}
WOODS = {"oak": ((162, 130, 78), (109, 85, 50)), "spruce": ((114, 84, 48), (58, 37, 16)),
         "dark_oak": ((66, 43, 20), (60, 46, 26)), "birch": ((192, 175, 121), (216, 215, 210)),
         "jungle": ((160, 115, 80), (85, 67, 25)), "acacia": ((168, 90, 50), (103, 96, 86)),
         "cherry": ((226, 178, 172), (54, 33, 44)), "mangrove": ((117, 54, 48), (84, 66, 41)),
         "bamboo": ((193, 173, 80), (193, 173, 80)), "crimson": ((101, 48, 70), (92, 25, 29)),
         "warped": ((43, 104, 99), (58, 58, 77)), "pale_oak": ((227, 217, 216), (87, 80, 78))}
# single colours, or (top, side)
VANILLA = {
    "grass_block": ((124, 168, 72), (134, 96, 67)), "dirt": (134, 96, 67), "coarse_dirt": (119, 85, 59),
    "podzol": ((91, 63, 24), (134, 96, 67)), "rooted_dirt": (144, 103, 76), "mud": (60, 57, 60), "gravel": (131, 127, 126),
    "sand": (219, 207, 163), "red_sand": (190, 102, 33), "stone": (125, 125, 125), "cobblestone": (127, 127, 127),
    "mossy_cobblestone": (110, 118, 94), "stone_bricks": (122, 121, 122), "mossy_stone_bricks": (115, 121, 105),
    "cracked_stone_bricks": (118, 117, 118), "chiseled_stone_bricks": (119, 118, 119), "smooth_stone": (158, 158, 158),
    "andesite": (136, 136, 136), "polished_andesite": (132, 134, 133), "diorite": (188, 188, 188),
    "polished_diorite": (192, 193, 194), "granite": (149, 103, 85), "polished_granite": (154, 106, 89), "tuff": (108, 109, 102),
    "polished_tuff": (98, 104, 99), "tuff_bricks": (98, 102, 95), "calcite": (223, 224, 220), "deepslate": (80, 80, 82),
    "cobbled_deepslate": (77, 77, 80), "polished_deepslate": (72, 72, 73), "deepslate_bricks": (70, 70, 71),
    "deepslate_tiles": (54, 54, 55), "blackstone": (42, 36, 41), "polished_blackstone": (53, 48, 56),
    "polished_blackstone_bricks": (48, 42, 49), "obsidian": (15, 10, 24), "crying_obsidian": (32, 10, 60),
    "bedrock": (85, 85, 85), "sandstone": ((216, 203, 155), (216, 203, 155)), "smooth_sandstone": (223, 214, 170),
    "cut_sandstone": (217, 206, 159), "quartz_block": (236, 230, 223), "smooth_quartz": (236, 230, 223),
    "quartz_bricks": (234, 229, 221), "quartz_pillar": (235, 230, 224), "chiseled_quartz_block": (231, 226, 218),
    "bricks": (150, 97, 83), "mud_bricks": (137, 103, 79), "packed_mud": (142, 106, 79), "prismarine": (99, 156, 151),
    "glass": (200, 220, 225), "glass_pane": (200, 220, 225), "tinted_glass": (44, 38, 46), "ice": (145, 183, 253),
    "snow_block": (249, 254, 254), "snow": (249, 254, 254), "clay": (160, 166, 179), "terracotta": (152, 94, 67),
    "glowstone": (171, 131, 84), "sea_lantern": (172, 199, 190), "shroomlight": (240, 146, 70),
    "lantern": (106, 91, 83), "soul_lantern": (73, 99, 107), "torch": (255, 200, 80), "wall_torch": (255, 200, 80),
    "soul_torch": (110, 230, 230), "campfire": (110, 80, 50), "soul_campfire": (80, 110, 120), "candle": (230, 220, 190),
    "iron_block": (220, 220, 220), "iron_bars": (110, 112, 110), "iron_chain": (60, 65, 75), "chain": (60, 65, 75),
    "iron_door": (195, 195, 195), "gold_block": (246, 208, 61), "lapis_block": (30, 67, 140), "copper_block": (192, 107, 79),
    "bone_block": ((210, 206, 179), (229, 225, 207)), "soul_sand": (81, 62, 50), "soul_soil": (75, 57, 46),
    "cobweb": (228, 233, 234), "hay_block": ((166, 139, 12), (165, 129, 30)), "moss_block": (89, 109, 45),
    "moss_carpet": (89, 109, 45), "barrel": ((134, 100, 58), (108, 81, 50)), "chest": (162, 120, 50),
    "bookshelf": ((162, 130, 78), (117, 94, 59)), "chiseled_bookshelf": ((162, 130, 78), (110, 88, 55)),
    "crafting_table": ((119, 73, 42), (129, 106, 70)), "lectern": (173, 137, 83), "jukebox": (94, 64, 47),
    "smoker": (85, 83, 81), "furnace": (110, 109, 109), "brewing_stand": (122, 100, 80), "cauldron": (73, 72, 74),
    "water_cauldron": (73, 72, 74), "anvil": (68, 68, 68), "bell": (250, 210, 80), "scaffolding": (170, 132, 73),
    "decorated_pot": (140, 80, 60), "flower_pot": (124, 68, 53), "ladder": (125, 97, 56), "skeleton_skull": (200, 200, 200),
    "water": (63, 118, 228), "lava": (207, 92, 20), "seagrass": (40, 120, 40), "tall_seagrass": (40, 120, 40),
    "brain_coral_block": (207, 91, 159), "tube_coral_block": (49, 87, 207), "fern": (90, 140, 60), "short_grass": (100, 150, 60),
    "tall_grass": (100, 150, 60), "vine": (70, 110, 40), "flowering_azalea": (110, 125, 60), "azalea": (100, 125, 45),
    "white_tulip": (220, 230, 210), "poppy": (190, 30, 30), "dandelion": (240, 210, 40), "oxeye_daisy": (220, 220, 200),
    "lily_of_the_valley": (220, 230, 220), "cornflower": (70, 100, 200), "allium": (160, 100, 200), "azure_bluet": (200, 210, 220),
    "sweet_berry_bush": (60, 90, 40), "dead_bush": (107, 79, 40), "bamboo": (90, 140, 40), "sugar_cane": (140, 180, 90),
    "pumpkin": (198, 118, 24), "melon": (114, 146, 30), "cactus": (85, 127, 43), "armor_stand": (160, 130, 90),
    "stone_button": (125, 125, 125), "lever": (110, 100, 90), "tripwire_hook": (130, 120, 110), "end_rod": (230, 225, 215),
    "oak_leaves": (75, 110, 40), "spruce_leaves": (60, 90, 60), "birch_leaves": (100, 130, 60), "dark_oak_leaves": (60, 95, 30),
    "cherry_leaves": (229, 172, 194), "azalea_leaves": (90, 115, 45), "flowering_azalea_leaves": (110, 120, 70),
    "jungle_leaves": (60, 120, 30), "acacia_leaves": (95, 120, 40), "mangrove_leaves": (80, 110, 40),
    "pale_oak_leaves": (140, 150, 135), "mushroom_stem": (203, 196, 185), "red_mushroom_block": (200, 47, 45),
    "brown_mushroom_block": (149, 111, 81), "sculk": (13, 30, 36), "amethyst_block": (133, 97, 191),
    "dripstone_block": (134, 107, 92), "pointed_dripstone": (130, 105, 90), "magma_block": (142, 63, 31),
    "netherrack": (97, 38, 38), "nether_bricks": (44, 21, 26), "red_nether_bricks": (69, 7, 9), "basalt": (80, 80, 85),
    "polished_basalt": (90, 90, 95), "smooth_basalt": (72, 72, 78), "purpur_block": (169, 125, 169), "end_stone": (219, 222, 158),
    "prismarine_bricks": (99, 171, 158), "dark_prismarine": (51, 91, 75), "redstone_lamp": (120, 70, 40),
    "lodestone": (147, 149, 152), "target": (229, 176, 168), "cartography_table": (100, 80, 60), "loom": (140, 120, 90),
    "composter": (110, 75, 40), "grindstone": (140, 140, 140), "stonecutter": (120, 120, 120), "smithing_table": (60, 40, 40),
    "fletching_table": (190, 170, 120), "blast_furnace": (90, 90, 90), "beehive": (180, 150, 90), "honeycomb_block": (229, 148, 29),
    "dried_kelp_block": (50, 60, 40), "farmland": (100, 70, 45), "dirt_path": (148, 122, 65), "mycelium": (113, 87, 107),
    "packed_ice": (141, 180, 250), "blue_ice": (116, 167, 253), "powder_snow": (248, 253, 253), "suspicious_sand": (217, 204, 160),
    "suspicious_gravel": (128, 124, 123), "air": (255, 255, 255), "light": (255, 255, 200), "light_weighted_pressure_plate": (246, 208, 61), "heavy_weighted_pressure_plate": (220, 220, 220), "cake": (230, 220, 210),
    "lava_cauldron": (207, 92, 20), "light_gray_concrete_slab": (125, 125, 115), "gray_concrete_slab": (54, 57, 61),
    "white_concrete_slab": (207, 213, 214), "lightning_rod": (192, 107, 79), "lily_pad": (32, 128, 48),
    "pearlescent_froglight": (245, 230, 230), "verdant_froglight": (220, 240, 200), "ochre_froglight": (250, 240, 190),
    "pink_petals": (240, 170, 200), "potatoes": (90, 140, 50), "beetroots": (90, 140, 50), "carrots": (90, 140, 50), "wheat": (170, 160, 70),
    "player_head": (90, 60, 40), "wither_skeleton_skull": (40, 40, 40),
}
UNKNOWN = (255, 0, 255)
_unknown_seen = set()


def avg_texture(path):
    try:
        im = Image.open(path).convert("RGBA")
    except OSError:
        return None
    w, h = im.size
    im = im.crop((0, 0, w, min(h, w)))  # first frame of an animation strip
    a = np.asarray(im).reshape(-1, 4).astype(float)
    m = a[:, 3] > 32
    if not m.any():
        return None
    c = a[m, :3].mean(axis=0)
    return tuple(int(v) for v in c)


def vanilla_colour(name):
    if name in VANILLA:
        return VANILLA[name]
    for base in ("waxed_", "stripped_", "potted_", "infested_"):
        if name.startswith(base):
            n = name[len(base):]
            if base == "potted_":
                return VANILLA.get(n, (90, 130, 60))
            if base == "stripped_":
                for w, (top, side) in WOODS.items():
                    if n.startswith(w + "_"):
                        return top
            return vanilla_colour(n)
    for suf in ("_stairs", "_slab", "_wall", "_fence_gate", "_fence", "_pressure_plate", "_button", "_door", "_trapdoor",
                "_pane", "_carpet", "_wool", "_bed", "_candle", "_banner", "_sign", "_hanging_sign", "_wall_sign"):
        if name.endswith(suf):
            stem = name[: -len(suf)]
            for colours, kind in ((DYES, ("_carpet", "_wool", "_bed", "_candle", "_banner")),):
                if suf in kind and stem in colours:
                    return colours[stem]
            if suf == "_pane" and stem.endswith("_stained_glass"):
                return DYES.get(stem[: -len("_stained_glass")], (200, 220, 225))
            if stem in WOODS:
                return WOODS[stem][0]
            for cand in (stem, stem + "s", stem.replace("brick", "bricks"), stem.replace("tile", "tiles"),
                         stem + "_planks", stem + "_block"):
                if cand in VANILLA:
                    return VANILLA[cand]
            if stem.endswith("_wool") and stem[:-5] in DYES:
                return DYES[stem[:-5]]
    for w, (top, side) in WOODS.items():
        if name == w + "_planks":
            return top
        if name in (w + "_log", w + "_wood", w + "_stem", w + "_hyphae"):
            return (top, side) if name.endswith(("_log", "_stem")) else side
    for c in sorted(DYES, key=len, reverse=True):
        if name.startswith(c + "_"):
            rest = name[len(c) + 1:]
            if rest in ("concrete", "concrete_powder"):
                return CONCRETE.get(c, DYES[c])
            if rest in ("terracotta", "glazed_terracotta"):
                return TERRACOTTA.get(c, DYES[c])
            if rest in ("wool", "carpet", "bed", "candle", "banner", "shulker_box"):
                return DYES[c]
            if rest in ("stained_glass", "stained_glass_pane"):
                return DYES[c]
    if "copper" in name:
        if "oxidized" in name:
            return (82, 162, 132)
        if "weathered" in name:
            return (108, 153, 110)
        if "exposed" in name:
            return (161, 125, 103)
        return (192, 107, 79)
    if name.endswith("_ore"):
        return (125, 125, 125)
    return None


_mod_cache = {}


def mod_colour(name):
    if name in _mod_cache:
        return _mod_cache[name]
    top = side = None
    model = None
    bs = os.path.join(ASSETS, "blockstates", name + ".json")
    try:
        j = json.load(open(bs, encoding="utf-8"))
        if "variants" in j:
            v = next(iter(j["variants"].values()))
            v = v[0] if isinstance(v, list) else v
            model = v.get("model")
        elif "multipart" in j:
            a = j["multipart"][0]["apply"]
            model = (a[0] if isinstance(a, list) else a).get("model")
    except (OSError, ValueError, StopIteration, KeyError):
        pass
    textures = {}
    seen = 0
    while model and seen < 6:
        seen += 1
        ns, _, path = model.partition(":") if ":" in model else ("minecraft", "", model)
        if ns != "bleachmod":
            break
        mp = os.path.join(ASSETS, "models", path + ".json")
        try:
            mj = json.load(open(mp, encoding="utf-8"))
        except (OSError, ValueError):
            break
        for k, v in mj.get("textures", {}).items():
            textures.setdefault(k, v)
        model = mj.get("parent")

    def resolve(ref, depth=0):
        while isinstance(ref, str) and ref.startswith("#") and depth < 8:
            ref = textures.get(ref[1:])
            depth += 1
        return ref

    def colour_of(keys):
        for k in keys:
            ref = resolve(textures.get(k))
            if not ref:
                continue
            ns, _, path = ref.partition(":") if ":" in ref else ("minecraft", "", ref)
            if ns == "bleachmod":
                c = avg_texture(os.path.join(ASSETS, "textures", path + ".png"))
                if c:
                    return c
            else:
                c = vanilla_colour(path.split("/")[-1])
                if c:
                    return c[0] if isinstance(c[0], tuple) else c
        return None

    top = colour_of(["top", "end", "up", "all", "texture", "side", "particle"]) or colour_of(list(textures))
    side = colour_of(["side", "all", "texture", "front", "north", "particle", "top"]) or top
    if top is None:
        for cand in (name, name.replace("_stairs", "s").replace("_slab", "s"), name.replace("_stairs", "").replace("_slab", "")):
            c = avg_texture(os.path.join(ASSETS, "textures", "block", cand + ".png"))
            if c:
                top = side = c
                break
    res = (top, side) if top else None
    _mod_cache[name] = res
    return res


def colours(block_id):
    """(top, side) colours of a block id."""
    ns, _, name = block_id.partition(":")
    c = mod_colour(name) if ns == "bleachmod" else vanilla_colour(name)
    if c is None:
        if block_id not in _unknown_seen:
            _unknown_seen.add(block_id)
        return UNKNOWN, UNKNOWN
    if isinstance(c[0], tuple):
        return c
    return c, c


# ---------------------------------------------------------------------------------------------------------- shapes

LIGHTS = {"lantern": 15, "soul_lantern": 10, "torch": 14, "wall_torch": 14, "soul_torch": 10, "glowstone": 15,
          "sea_lantern": 15, "campfire": 15, "soul_campfire": 10, "shroomlight": 15, "jack_o_lantern": 15, "end_rod": 14,
          "lava": 15, "candle": 3, "redstone_lamp": 0, "ochre_froglight": 15, "verdant_froglight": 15,
          "pearlescent_froglight": 15, "crying_obsidian": 10, "magma_block": 3, "bleachmod:stone_lantern": 15,
          "bleachmod:spirit_lantern": 14, "bleachmod:paper_lantern": 14, "bleachmod:reishi_lamp": 15,
          "bleachmod:negacion_lamp": 15, "bleachmod:vault_seal": 7, "bleachmod:menos_ember": 10,
          "bleachmod:summoning_brazier": 0, "bleachmod:healing_spring": 7}

THIN_PLANTS = ("fern", "short_grass", "tall_grass", "seagrass", "tall_seagrass", "poppy", "dandelion", "tulip", "daisy",
               "lily_of_the_valley", "cornflower", "allium", "bluet", "sapling", "dead_bush", "sweet_berry_bush",
               "flowering_azalea", "azalea", "sugar_cane", "bamboo", "cobweb", "_crop")


def parse_state(s):
    if "[" in s:
        bid, props = s[:-1].split("[", 1)
        p = dict(kv.split("=", 1) for kv in props.split(",") if "=" in kv)
    else:
        bid, p = s, {}
    return bid, p


DIRS = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}


def shape(bid, p):
    """Kind and sub-boxes (x0,y0,z0,x1,y1,z1 in 0..1) of a block. Kind: full (opaque cube), part, connect, flat."""
    name = bid.split(":")[1]
    if name in ("light", "structure_void", "barrier"):
        return "part", []  # invisible: lights the scene, draws nothing
    if name.endswith("_slab"):
        t = p.get("type", "bottom")
        return ("full", [(0, 0, 0, 1, 1, 1)]) if t == "double" else ("part", [(0, 0.5 if t == "top" else 0, 0, 1, 1 if t == "top" else 0.5, 1)])
    if name.endswith("_stairs"):
        top = p.get("half") == "top"
        base = (0, 0.5, 0, 1, 1, 1) if top else (0, 0, 0, 1, 0.5, 1)
        dx, dz = DIRS.get(p.get("facing", "north"), (0, -1))
        y0, y1 = (0, 0.5) if top else (0.5, 1)
        x0, x1 = (0.5, 1) if dx > 0 else (0, 0.5) if dx < 0 else (0, 1)
        z0, z1 = (0.5, 1) if dz > 0 else (0, 0.5) if dz < 0 else (0, 1)
        return "part", [base, (x0, y0, z0, x1, y1, z1)]
    if name.endswith(("_fence", "_wall", "_pane")) or name in ("iron_bars", "shoji_screen", "sekkiseki_bars", "glass_pane"):
        w = 0.25 if name.endswith("_wall") else 0.125 if name.endswith("_fence") else 0.0625
        h = 0.8125 if name.endswith("_wall") else 1.0
        return "connect", (w, h)
    if name.endswith(("_carpet",)) or name in ("moss_carpet", "zabuton", "meditation_mat") or name.endswith("_pressure_plate"):
        return "flat", [(0, 0, 0, 1, 0.0625, 1)]
    if name in ("lantern", "soul_lantern", "spirit_lantern", "paper_lantern"):
        if p.get("hanging") == "true":
            return "part", [(0.3, 0.3, 0.3, 0.7, 0.85, 0.7), (0.45, 0.85, 0.45, 0.55, 1, 0.55)]
        return "part", [(0.3, 0, 0.3, 0.7, 0.6, 0.7)]
    if name == "stone_lantern":
        return "part", [(0.2, 0, 0.2, 0.8, 0.15, 0.8), (0.4, 0.15, 0.4, 0.6, 0.45, 0.6), (0.25, 0.45, 0.25, 0.75, 0.75, 0.75),
                        (0.1, 0.75, 0.1, 0.9, 0.9, 0.9)]
    if name in ("chest", "trapped_chest", "ender_chest"):
        return "part", [(0.06, 0, 0.06, 0.94, 0.88, 0.94)]
    if name.endswith("_bed") or name == "hide_bedroll":
        return "part", [(0, 0, 0, 1, 0.56, 1)]
    if name in ("ladder", "vine") or name.endswith("_door") or name == "fusuma_door":
        f = p.get("facing", "north")
        if name == "vine":
            for d in ("north", "south", "east", "west"):
                if p.get(d) == "true":
                    f = {"north": "south", "south": "north", "east": "west", "west": "east"}[d]
        dx, dz = DIRS.get(f, (0, -1))
        t = 0.1875 if name.endswith("_door") else 0.08
        # the plate lies against the side opposite its facing
        if dz != 0:
            z0, z1 = (1 - t, 1) if dz < 0 else (0, t)
            return "part", [(0, 0, z0, 1, 1, z1)]
        x0, x1 = (1 - t, 1) if dx < 0 else (0, t)
        return "part", [(x0, 0, 0, x1, 1, 1)]
    if name.endswith("_trapdoor"):
        if p.get("open") == "true":
            dx, dz = DIRS.get(p.get("facing", "north"), (0, -1))
            if dz != 0:
                z0, z1 = (1 - 0.1875, 1) if dz < 0 else (0, 0.1875)
                return "part", [(0, 0, z0, 1, 1, z1)]
            x0, x1 = (1 - 0.1875, 1) if dx < 0 else (0, 0.1875)
            return "part", [(x0, 0, 0, x1, 1, 1)]
        return "part", [(0, 0.8125, 0, 1, 1, 1)] if p.get("half") == "top" else [(0, 0, 0, 1, 0.1875, 1)]
    if name == "shoji_door":
        return "part", [(0, 0, 0.42, 1, 1, 0.58)] if p.get("axis", "x") == "x" else [(0.42, 0, 0, 0.58, 1, 1)]
    if name in ("candle", "flower_pot", "skeleton_skull", "stone_button", "lever", "torch", "soul_torch", "tea_cup", "teapot",
                "kon_plush", "end_rod", "iron_chain", "chain") or name.endswith(("_candle", "_button", "_skull", "_head")) \
            or name.startswith("potted_"):
        hgt = 1 if name in ("end_rod", "iron_chain", "chain") else 0.45
        return "part", [(0.35, 0, 0.35, 0.65, hgt, 0.65)]
    if any(t in name for t in THIN_PLANTS) and not name.endswith(("_leaves", "_block", "_log", "_planks")):
        return "part", [(0.2, 0, 0.2, 0.8, 0.8, 0.8)]
    if name in ("tea_table",):
        return "part", [(0.05, 0.35, 0.05, 0.95, 0.5, 0.95), (0.1, 0, 0.1, 0.25, 0.35, 0.25), (0.75, 0, 0.75, 0.9, 0.35, 0.9)]
    if name in ("bell", "brewing_stand", "lectern", "campfire", "soul_campfire", "decorated_pot", "armor_stand", "anvil",
                "bonsai", "iron_kettle", "drying_rack", "zanpakuto_stand", "koi_pond_basin", "cauldron", "water_cauldron"):
        return "part", [(0.1, 0, 0.1, 0.9, 0.8, 0.9)]
    if name in ("glass", "water", "ice") or name.endswith(("_leaves", "stained_glass", "scaffolding")):
        return "part", [(0, 0, 0, 1, 1, 1)]
    return "full", [(0, 0, 0, 1, 1, 1)]


# ---------------------------------------------------------------------------------------------------------- the scene

class Scene:
    def __init__(self, data):
        self.data = data
        self.site = data["site"]
        self.box = data["box"]
        pal = [parse_state(s) for s in data["palette"]]
        self.pal = pal
        self.pal_shape = [shape(b, p) for b, p in pal]
        self.pal_col = [colours(b) for b, p in pal]
        self.blocks = {}
        self.carved = set()
        self.flags = {}
        for x, y, z, i, f in data["blocks"]:
            if f == 2:
                self.carved.add((x, y, z))
                continue
            self.blocks[(x, y, z)] = i
            self.flags[(x, y, z)] = f
        x1, y1, z1, x2, y2, z2 = self.box
        self.ground = np.array(data["ground"], dtype=int)  # [x - x1][z - z1]
        self.marks = data["marks"]
        # crop the view to what the layout touched, plus a margin of ground
        own = [k for k, f in self.flags.items() if f == 0] + list(self.carved)
        if own:
            m = 4
            cx1 = max(x1, min(k[0] for k in own) - m); cx2 = min(x2, max(k[0] for k in own) + m)
            cz1 = max(z1, min(k[2] for k in own) - m); cz2 = min(z2, max(k[2] for k in own) + m)
            cy1 = max(y1, min(k[1] for k in own) - 2); cy2 = min(y2, max(k[1] for k in own) + 2)
            self.ground = self.ground[cx1 - x1:cx2 - x1 + 1, cz1 - z1:cz2 - z1 + 1]
            self.box = [cx1, cy1, cz1, cx2, cy2, cz2]
            inside = lambda k: cx1 <= k[0] <= cx2 and cz1 <= k[2] <= cz2 and cy1 <= k[1] <= cy2
            self.blocks = {k: v for k, v in self.blocks.items() if inside(k)}
            self.carved = {k for k in self.carved if inside(k)}

    def ground_at(self, x, z):
        x1, _, z1, x2, _, z2 = self.box
        if x1 <= x <= x2 and z1 <= z <= z2:
            return self.ground[x - x1][z - z1]
        return -9999

    def solid(self, x, y, z):
        """Is this cell an opaque full block (listed, or buried ground that was not dug)?"""
        i = self.blocks.get((x, y, z))
        if i is not None:
            return self.pal_shape[i][0] == "full"
        if (x, y, z) in self.carved:
            return False
        return y <= self.ground_at(x, z)

    def occupied(self, x, y, z):
        return (x, y, z) in self.blocks or ((x, y, z) not in self.carved and y <= self.ground_at(x, z))

    # ---- light: block light by flood fill through non-opaque cells (numpy relaxation)
    def light(self):
        x1, y1, z1, x2, y2, z2 = self.box
        X, Y, Z = x2 - x1 + 3, y2 - y1 + 3, z2 - z1 + 3
        if X * Y * Z > 6_000_000:
            return None
        opaque = np.zeros((X, Y, Z), dtype=bool)
        ys = np.arange(y1 - 1, y2 + 2)
        for xi in range(X):
            for zi in range(Z):
                g = self.ground_at(x1 - 1 + xi, z1 - 1 + zi)
                opaque[xi, :, zi] = ys <= g
        src = np.zeros((X, Y, Z), dtype=np.int8)
        for (x, y, z), i in self.blocks.items():
            xi, yi, zi = x - x1 + 1, y - y1 + 1, z - z1 + 1
            opaque[xi, yi, zi] = self.pal_shape[i][0] == "full"
            bid = self.pal[i][0]
            lv = LIGHTS.get(bid.split(":")[1] if bid.startswith("minecraft:") else bid, 0)
            if bid == "minecraft:light":
                lv = int(self.pal[i][1].get("level", 15))
            if lv:
                src[xi, yi, zi] = lv
        for (x, y, z) in self.carved:
            opaque[x - x1 + 1, y - y1 + 1, z - z1 + 1] = False
        L = src.copy()
        clear = ~opaque
        for _ in range(15):
            n = L.copy()
            for ax in range(3):
                for sh in (1, -1):
                    n = np.maximum(n, np.roll(L, sh, axis=ax) - 1)
            L = np.where(clear, np.maximum(n, 0), src).astype(np.int8)
        # covered: something opaque above in the column
        cover = np.flip(np.logical_or.accumulate(np.flip(opaque, axis=1), axis=1), axis=1)
        covered = np.zeros_like(cover)
        covered[:, :-1, :] = cover[:, 1:, :]
        return L, covered, (x1 - 1, y1 - 1, z1 - 1)


# ---------------------------------------------------------------------------------------------------------- drawing

def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c)


def iso(scene, view, scale, underground=False):
    """Painter's isometric view. view 0: camera at the front-right (-z, +x); view 1: the back-left. With
    {@code underground}, only what the layout placed below the ground line, the ground itself left out: a dollhouse
    view into dug rooms (faces against buried ground are not drawn, so near walls drop away)."""
    if view == 0:
        tr = lambda x, z: (-z, x)          # x' = -z, z' = x
        back = lambda dx, dz: (dz, -dx)    # screen-space neighbour (+x' or +z') to local offset
    else:
        tr = lambda x, z: (z, -x)
        back = lambda dx, dz: (-dz, dx)
    s = scale
    polys = []
    blocks = scene.blocks
    nb_px = back(1, 0)  # local offset of the +x' neighbour
    nb_pz = back(0, 1)
    pal_shape, pal_col, pal = scene.pal_shape, scene.pal_col, scene.pal
    for (x, y, z), i in blocks.items():
        if underground and (scene.flags.get((x, y, z)) == 1 or y >= scene.ground_at(x, z)):
            continue
        kind, boxes = pal_shape[i]
        top_c, side_c = pal_col[i]
        if kind == "connect":
            w, h = boxes
            lo, hi = 0.5 - w / 2, 0.5 + w / 2
            bx = [(lo, 0, lo, hi, h, hi)]
            for dname, (dx, dz) in DIRS.items():
                j = blocks.get((x + dx, y, z + dz))
                if j is not None and (pal_shape[j][0] in ("full", "connect")):
                    ax0 = 0 if dx < 0 else lo if dx == 0 else hi
                    ax1 = lo if dx < 0 else hi if dx == 0 else 1
                    az0 = 0 if dz < 0 else lo if dz == 0 else hi
                    az1 = lo if dz < 0 else hi if dz == 0 else 1
                    bx.append((ax0, 0, az0, ax1, h * 0.85, az1))
            boxes = bx
        full = kind == "full"
        if full:
            hide_top = scene.solid(x, y + 1, z)
            hide_x = scene.solid(x + nb_px[0], y, z + nb_px[1])
            hide_z = scene.solid(x + nb_pz[0], y, z + nb_pz[1])
            if hide_top and hide_x and hide_z:
                continue
        else:
            hide_top = hide_x = hide_z = False
        terrain = scene.flags.get((x, y, z)) == 1
        for b in boxes:
            # local sub-box -> view frame
            corners = [(b[0], b[2]), (b[3], b[5])]
            vx = [tr(x + cx, z + cz) for cx, cz in ((b[0], b[2]), (b[3], b[2]), (b[0], b[5]), (b[3], b[5]))]
            X0 = min(v[0] for v in vx); X1 = max(v[0] for v in vx)
            Z0 = min(v[1] for v in vx); Z1 = max(v[1] for v in vx)
            Y0 = y + b[1]; Y1 = y + b[4]
            depth = (X0 + X1) / 2 + (Z0 + Z1) / 2 + (Y0 + Y1) / 2
            polys.append((depth, X0, X1, Y0, Y1, Z0, Z1, top_c, side_c, hide_top and full, hide_x and full, hide_z and full, terrain))
    polys.sort(key=lambda p: p[0])

    def P(X, Y, Z):
        return ((X - Z) * s, (X + Z) * s / 2 - Y * s * 1.15)

    pts = []
    for p in polys:
        _, X0, X1, Y0, Y1, Z0, Z1 = p[:7]
        for X in (X0, X1):
            for Z in (Z0, Z1):
                for Y in (Y0, Y1):
                    pts.append(P(X, Y, Z))
    if not pts:
        return Image.new("RGB", (10, 10), (240, 240, 240))
    minx = min(q[0] for q in pts); maxx = max(q[0] for q in pts)
    miny = min(q[1] for q in pts); maxy = max(q[1] for q in pts)
    W, H = int(maxx - minx) + 8, int(maxy - miny) + 8
    img = Image.new("RGB", (W, H), (236, 240, 244))
    d = ImageDraw.Draw(img)
    ox, oy = -minx + 4, -miny + 4

    def Q(X, Y, Z):
        a, b = P(X, Y, Z)
        return (a + ox, b + oy)

    outline = s >= 5
    for (_, X0, X1, Y0, Y1, Z0, Z1, top_c, side_c, ht, hx, hz, terrain) in polys:
        tf = 0.92 if terrain else 1.0
        if not hx:  # +X' face
            poly = [Q(X1, Y0, Z0), Q(X1, Y1, Z0), Q(X1, Y1, Z1), Q(X1, Y0, Z1)]
            d.polygon(poly, fill=shade(side_c, 0.80 * tf), outline=shade(side_c, 0.6) if outline else None)
        if not hz:  # +Z' face
            poly = [Q(X0, Y0, Z1), Q(X1, Y0, Z1), Q(X1, Y1, Z1), Q(X0, Y1, Z1)]
            d.polygon(poly, fill=shade(side_c, 0.62 * tf), outline=shade(side_c, 0.45) if outline else None)
        if not ht:
            poly = [Q(X0, Y1, Z0), Q(X1, Y1, Z0), Q(X1, Y1, Z1), Q(X0, Y1, Z1)]
            d.polygon(poly, fill=shade(top_c, 1.0 * tf), outline=shade(top_c, 0.78) if outline else None)
    return img


def plan(scene, cut=None, cell=6, light=None):
    """Top-down: the first block at or below {@code cut} (or the top) in each column. North (-z, the front) at the bottom."""
    x1, y1, z1, x2, y2, z2 = scene.box
    W, H = (x2 - x1 + 1) * cell, (z2 - z1 + 1) * cell
    img = Image.new("RGB", (W, H), (236, 240, 244))
    d = ImageDraw.Draw(img)
    top = y2 if cut is None else cut
    cols = {}
    for (x, y, z), i in scene.blocks.items():
        if y > top:
            continue
        k = (x, z)
        if k not in cols or y > cols[k][0]:
            cols[k] = (y, i)
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            px, pz = (x - x1) * cell, (z2 - z) * cell
            c = cols.get((x, z))
            g = scene.ground_at(x, z)
            if cut is not None and (c is None or c[0] < cut - 5) and scene.occupied(x, cut, z):
                d.rectangle([px, pz, px + cell - 1, pz + cell - 1], fill=(70, 62, 58))  # buried solid
                continue
            if c is None:
                continue
            y, i = c
            top_c, side_c = scene.pal_col[i]
            if cut is not None:
                depth = cut - y
                f = 1.0 if depth <= 0 else max(0.45, 0.9 - depth * 0.1)
                col = shade(side_c if depth <= 0 else top_c, f)
            else:
                f = max(0.5, min(1.15, 0.85 + (y - (g if g > -9000 else 0)) * 0.025))
                col = shade(top_c, f)
            d.rectangle([px, pz, px + cell - 1, pz + cell - 1], fill=col)
    # walls at the cut: outline
    if cut is not None:
        for (x, y, z), i in scene.blocks.items():
            if y == cut and scene.pal_shape[i][0] in ("full", "connect"):
                px, pz = (x - x1) * cell, (z2 - z) * cell
                d.rectangle([px, pz, px + cell - 1, pz + cell - 1], outline=(25, 25, 25))
    # darkness: covered standing spots (air at cut, floor below) with block light 0
    if cut is not None and light is not None and cell >= 3:
        L, covered, (ox, oy, oz) = light
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                for y in (cut - 1, cut):
                    if scene.occupied(x, y, z) or not scene.solid(x, y - 1, z):
                        continue
                    xi, yi, zi = x - ox, y - oy, z - oz
                    if 0 <= xi < L.shape[0] and 0 <= yi < L.shape[1] and 0 <= zi < L.shape[2]:
                        if L[xi, yi, zi] == 0 and covered[xi, yi, zi]:
                            px, pz = (x - x1) * cell, (z2 - z) * cell
                            d.line([px, pz + cell - 1, px + cell - 1, pz], fill=(40, 70, 220), width=1)
                            d.line([px, pz + cell // 2, px + cell // 2, pz], fill=(40, 70, 220), width=1)
                        break
    # light sources and marks
    for (x, y, z), i in scene.blocks.items():
        bid = scene.pal[i][0]
        key = bid.split(":")[1] if bid.startswith("minecraft:") else bid
        if LIGHTS.get(key, 0) >= 7 and (cut - 4 <= y <= cut + 2 if cut is not None else y >= scene.ground_at(x, z) - 1):
            px, pz = (x - x1) * cell + cell // 2, (z2 - z) * cell + cell // 2
            r = max(1, cell // 3)
            d.ellipse([px - r, pz - r, px + r, pz + r], fill=(255, 225, 60), outline=(120, 90, 0))
    for kind, what, x, y, z in scene.marks:
        if cut is not None and not (cut - 4 <= y <= cut + 1):
            continue
        px, pz = (x - x1) * cell, (z2 - z) * cell
        if kind == "chest":
            d.rectangle([px - 1, pz - 1, px + cell, pz + cell], fill=(240, 180, 20), outline=(0, 0, 0))
        else:
            r = max(2, cell // 2)
            c = (60, 160, 60) if "plus" in what or "urahara" in what or "merchant" in what else (90, 90, 90) if "armor" in what else (220, 30, 30)
            d.ellipse([px + cell / 2 - r, pz + cell / 2 - r, px + cell / 2 + r, pz + cell / 2 + r], fill=c, outline=(0, 0, 0))
    return img


def label(img, text):
    font = ImageFont.load_default()
    out = Image.new("RGB", (max(img.width, 8 * len(text)), img.height + 16), (255, 255, 255))
    out.paste(img, (0, 16))
    ImageDraw.Draw(out).text((3, 2), text, fill=(0, 0, 0), font=font)
    return out


def compose(rows, title):
    rows = [r for r in rows if r]
    W = max(sum(i.width for i in r) + 10 * (len(r) - 1) for r in rows)
    H = sum(max(i.height for i in r) for r in rows) + 10 * (len(rows) - 1) + 22
    out = Image.new("RGB", (W, H), (255, 255, 255))
    ImageDraw.Draw(out).text((4, 4), title, fill=(0, 0, 0), font=ImageFont.load_default())
    y = 22
    for r in rows:
        x = 0
        for i in r:
            out.paste(i, (x, y))
            x += i.width + 10
        y += max(i.height for i in r) + 10
    return out


def render(path, out_png, max_iso=760):
    data = json.load(open(path, encoding="utf-8"))
    sc = Scene(data)
    x1, y1, z1, x2, y2, z2 = sc.box
    span = (x2 - x1 + 1) + (z2 - z1 + 1)
    scale = max(1.5, min(10.0, max_iso / span))
    a = label(iso(sc, 0, scale), "iso: front-right (camera at -z, +x)")
    b = label(iso(sc, 1, scale), "iso: back-left (camera at +z, -x)")
    deep = sum(1 for (x, y, z), f in sc.flags.items() if f == 0 and y < sc.ground_at(x, z) - 1)
    under = [label(iso(sc, 0, scale, underground=True), "underground only (cutaway), front-right")] if deep > 60 else []
    cell = int(max(2, min(10, 380 / max(x2 - x1 + 1, z2 - z1 + 1))))
    light = sc.light()
    p = label(plan(sc, None, cell), "plan from above (front -z at the bottom)")
    cuts = []
    for kind, what, x, y, z in sc.marks:
        if kind == "chest" and y + 1 not in cuts:
            cuts.append(y + 1)
    if not cuts:
        cuts.append(1)
    if 1 not in cuts and len(cuts) < 4:
        cuts.insert(0, 1)
    cuts = sorted(set(cuts))[:4]
    slices = [label(plan(sc, c, cell, light), f"floor plan cut at y {c}") for c in cuts]
    chests = ", ".join(f"{w}@({x},{y},{z})" for k, w, x, y, z in sc.marks if k == "chest")
    mobs = len([m for m in sc.marks if m[0] == "mob"])
    title = (f"{sc.site}  [{data['dimension']}, {data['placement']}, seed {data['seed']}, terrain {data['terrain']}]"
             f"  box {sc.box}  chests: {chests or 'none'}  mobs: {mobs}   (blue hatch: covered floor at block light 0)")
    img = compose([[a, b] + under, [p] + slices], title)
    img.save(out_png)
    return out_png


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ids", nargs="*", help="site ids, 'all' or 'overworld' (default all)")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--terrain", choices=["flat", "slope"], default="flat")
    ap.add_argument("--out", default=HERE)
    ap.add_argument("--no-record", action="store_true", help="render the last recorded data only")
    ap.add_argument("--refresh-classpath", action="store_true")
    a = ap.parse_args()
    ids = a.ids or ["all"]
    if ids == ["overworld"]:
        ids = OVERWORLD
    elif "all" in ids:
        ids = SITES
    data_dir = os.path.join(CACHE, "data", f"{a.seed}_{a.terrain}")
    if not a.no_record:
        data_dir = record(ids, a.seed, a.terrain, a.refresh_classpath)
    os.makedirs(a.out, exist_ok=True)
    suffix = "" if a.terrain == "flat" else "_" + a.terrain
    if a.seed != 1:
        suffix += f"_s{a.seed}"
    for i in ids:
        src = os.path.join(data_dir, i + ".json")
        if not os.path.exists(src):
            print("no data for", i)
            continue
        print("wrote", render(src, os.path.join(a.out, i + suffix + ".png")))
    if _unknown_seen:
        print("no colour for (drawn magenta):", ", ".join(sorted(_unknown_seen)))


if __name__ == "__main__":
    main()
