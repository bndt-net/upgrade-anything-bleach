# Dimensions and travel

The spec for the World lane.

## Soul Society (`bleachmod:soul_society`)

- Bright, peaceful afterlife. Normal day and night, clear blue sky, no hostile vanilla mobs.
- Terrain: gentle green hills and plains (Rukongai), built from `soul_grass`, `soul_dirt` and vanilla stone below.
- Seireitei, Rukongai and the other Soul Society buildings are generated structures (`Structures.md`). Blocks for building more exist: `seireitei_wall`, `seireitei_roof`, `seireitei_floor`, `sekkiseki`, `rukon_planks`, and the building set below.
- Biomes: `rukongai_plains` (sparse black pines) and `rukongai_hills` (black pine groves), both with vanilla plains trees, grass and ores.
- Water: the terrain almost never dips below sea level 62 (a lake 2 deep about once per 19,000 to 33,000 chunks, from an offline model of the noise, 2 seeds), so standing water comes from ponds: `bleachmod:soul_pond`, a vanilla lake feature with `soul_dirt` banks, 2 to 3 deep, flush with the ground, in the "lakes" step of both biomes. Rarity 1 in 7 chunks in the plains and 1 in 4 in the hills (`POND_RARITY_*` in `ModSource/tools/world_data.py`), aiming at one pond per 6 to 10 chunks; the real rate has not been measured in game.
- Wildlife: Hell Butterflies, Spirit Koi and Rukongai Sweetfish (`HollowRoster.md`, "Passive creatures"). The fish live in the ponds.
- A lit Senkaimon is indexed as a point of interest (`bleachmod:open_senkaimon`, `world/WorldPoi.java`); other lanes find one with `WorldHooks.openSenkaimonNear(level, pos, radius)`. A gate lit before this was added, in a chunk section that already held another point of interest, is not found until it is closed and lit again.

### Soul Society building set and black pine

The World lane's building blocks (`world/BuildingBlocks.java`, `Expansion.md` 19):

- **Black pine**: `pine_log`, `stripped_pine_log`, `pine_wood`, `stripped_pine_wood`, `pine_planks`, stairs, slab, fence, fence gate, door, trapdoor, `pine_sapling`, `pine_leaves`. Black pines generate in Soul Society as forking-trunk trees 5 to 9 blocks tall with flat acacia-style crowns: groves of 0 to 2 per chunk in the hills, about one chunk in four on the plains.
- **Rooms and roofs**: `shoji_screen` (pane-like paper wall), `fusuma_door` (sliding door), `blue_kawara_tiles` and `orange_kawara_tiles` (each full, stairs and slab: blue-grey for the common houses, Seireitei orange for the Gotei), `engawa_planks` (veranda boards).
- **Garden and furniture**: `stone_lantern`, `bonsai`, `koi_pond_basin`, `tea_table`, `zabuton` (use it with an empty hand to sit; sneak to stand).
- Sakura is the vanilla cherry; the set adds only what is missing.
- Hollows do not spawn here. Plus souls do.

## Hueco Mundo (`bleachmod:hueco_mundo`)

- Endless white desert under a permanent night sky with a fixed crescent moon. No weather, no day cycle.
- Terrain: rolling dunes of `hueco_sand` over `hueco_sandstone`, outcrops of `hueco_rock`, scattered dead quartz trees (`quartz_tree_log`, `quartz_tree_branch`).
- Biomes: `hueco_dunes` (open sand: geodes, moon lilies, rare rock outcrops), `hueco_rocklands` (rock outcrops; the Adjuchas' hunting ground) and `menos_forest` (the caverns below, home of the Gillians).
- Hollows of tiers 1 to 3 spawn here from the spawn director, not from the biome lists; Vasto Lordes come only as rare far-out encounters. Rates, caps and tier bands: `HollowRoster.md`, "Spawning in Hueco Mundo".

### Reishi-dense air

In Hueco Mundo Reiatsu regenerates 50% faster (x1.5), Quincy techniques cost 20% less (x0.8) and spirit XP from Hollow kills is x1.25 (`WorldRules.HUECO_*`, read through `WorldHooks`). Nowhere else.

### The Menos Forest

A cavern layer under the desert. Features (`worldgen/placed_feature/`):

- **Giant quartz trunks** (`menos_trunk`, custom feature `MenosTrunkFeature`): radius 1 to 2 columns of `quartz_tree_log` rising from the cavern floor to the sand ceiling (never more than 160 blocks), with a crown of `quartz_tree_branch` 2 to 6 blocks high. About one trunk try in three per chunk between Y -40 and 8. Each trunk block has a 5% chance of being a glowing **`menos_ember`** knot (light 12, mined with a pickaxe).
- **Quartz trees** (`menos_forest_trees`): 24 tries per chunk between Y -52 and 24, standing on the cavern ground.
- **Hierro ore** (`hierro_ore`, in `hueco_rock`): veins of up to 5 blocks, 3 tries per chunk, Y -56 to 16, only in the forest. Drops `raw_hierro` (fortune applies); blasting gives `hierro_plate`.
- **Spawns**: the only place Gillians spawn: Gillian (weight 40), Menos Forest Gillian (30), Evolving Gillian (10, from danger band 2), one at a time and never within 40 blocks of another big Hollow. Plus Adjuchas. See `HollowRoster.md`, "Spawning in Hueco Mundo".

### Hueco Mundo resources

| Id | Where | What it is |
| --- | --- | --- |
| `menos_ember` | Knots on Menos Forest trunks | Light block; fuel for the Soul Forge (8 heats, white heat for 30 s at once); needed for Asauchi billets |
| `raw_hierro` → `hierro_plate` | Hierro ore veins, Menos Forest | Hierro armour (`Factions.md`), alternative tier III Temper plate material |
| `reishi_geode` | Geodes in the dunes (rarity 1 in 18 per chunk, Y 36 to 54: under the sand), a shell of `reishi_geode_shell` inside an outer wall of `hueco_sandstone`; found with the Reiraku Compass | Light 7. Drops 1 to 2 Reishi Crystals per block (fortune applies; silk touch keeps the block) and 2% of the time a `pure_reishi_core` |
| `moon_lily` | Patches on `hueco_dunes` sand under open sky | Three stages (bulb, bud, bloom); the bloom drops 1 to 3. Plantable only on Hueco Mundo sand. Medicine ingredient (`Expansion.md` 21.1) |
| `quartz_sap` | Tapped from quartz trees with a glass bottle | Glue for trophies and the hide bedroll; drink: Night Vision 3 minutes. A tapped block refills slowly |

### The Hollow tide

Hueco Mundo's time is fixed, so a tide runs on game time (`world/HollowTide.java`): **every 72000 ticks** (three day-lengths), the last **5 minutes** (6000 ticks) are a tide. The moon's colour and the fog go red (a fade of 5 s), and a horn sounds.

- Ambient groups pause during a tide; the tide's packs take their place (they never stack). Every 10 seconds each player in Hueco Mundo has a 50% chance of a pack appearing 24 to 44 blocks away, behind them: one **Adjuchas leader** with 2 to 3 followers, each follower a Gillian with 15% chance, otherwise an ordinary Hollow. Inside the calm radius around the arrival point the leader is an ordinary Hollow and there are no Gillians. No new pack while 16 Hollows are within 64 blocks (numbers in `entity/SpawnStats.java`).
- Kills during a tide drop double Kan.
- A player who is in Hueco Mundo within 2 seconds of the tide starting and stays above ground (feet at most 3 blocks below the surface) for the whole tide gets the quest tick `survived_tide`.

## Getting there

### Senkaimon (to Soul Society)

The gate is built from parts, lit with a Hell Butterfly, and opens like sliding paper doors.

**Parts**

| Id | What it is | Where it goes | Recipe |
| --- | --- | --- | --- |
| `reishi_dust` (item, Combat lane) | Ground Reishi Crystal | crafting only | 1 Reishi Crystal → 4 |
| `spirit_paper` (item) | Shoji paper that holds Reishi | crafting only | 3 paper + 1 Reishi Dust → 3 |
| `senkaimon_frame` (block, shown as "Senkaimon Pillar") | Red-lacquered spirit-wood post | the two sides of the gate | 2 dark oak logs + red dye + Reishi Dust → 4 |
| `senkaimon_lintel` (block) | Top beam with a tiled cap; faces the way it is placed | the whole top row | 3 Senkaimon Pillars + 3 bricks → 3 |
| `senkaimon_threshold` (block) | Stone sill | the whole bottom row | 3 smooth stone + Reishi Dust → 3 |
| `shoji_door` (block) | Closed paper door panel, thin like a glass pane | fills the whole inside before lighting | 4 sticks + 2 Spirit Paper → 4 |
| `spirit_lantern` (block) | Standing paper lantern, gives light | two of them, within 3 blocks of the gate | 4 iron nuggets + Spirit Paper + torch + Reishi Dust → 1 |
| `reishi_converter` (block) | Urahara's Spirit Particle Converter | optional: anywhere on top of the lintel row (the code accepts any spot on it) | Converter Core (found, not craftable) + 4 iron ingots + 2 redstone + 2 Reishi Crystal |
| `converter_core` (item) | The part of the converter nobody else can make | crafting only | never craftable: Urahara Shop loot |

**Building and opening**

1. Build an upright rectangle: Threshold along the bottom, a Pillar column on each side, Lintel across the top. Inside 2 to 5 wide and 3 to 5 tall.
2. Fill the inside with Shoji Doors and stand two Spirit Lanterns within 3 blocks of the gate.
3. Use a **Hell Butterfly** on a door. It is not used up. The doors slide open (the inside becomes `senkaimon_portal`) and `OPEN_GATE` fires. If something is missing, the message says exactly what (for example "The gate needs a second Spirit Lantern").
4. Walk in. You arrive in Soul Society at the same X/Z on the surface, and a complete return gate (with lanterns) is built there if none is nearby.
5. The same gate takes you back. Breaking any part closes the gate, and the inside turns back into Shoji Doors.

**Who can pass**

- Soul Reapers (stage 1 or higher) pass any open gate.
- Living humans are pushed back, unless the gate carries a **Reishi Converter**: then anyone can pass. This is how a player can visit Soul Society before owning an Asauchi, and how friends are brought along.

The gate found in a Senkaimon Shrine is complete except for the Hell Butterfly.

### Garganta (to Hueco Mundo)

1. Use a **Garganta Shard**. It is used up and tears a rift (`garganta_portal`, 1 wide, 3 tall) two blocks in front of you for 20 seconds.
2. Walk in. You arrive in Hueco Mundo at the same X/Z on the surface.
3. Use another shard there to tear a rift back to the Overworld.
4. An ordinary Hollow killed in the Overworld has a 5% chance to leave an open rift for 30 seconds.

Anyone can enter a Garganta, including humans.

### The Dangai (crossing without a Hell Butterfly)

A Hell Butterfly lights a gate and guides whoever carries it. Anyone who walks through a Senkaimon **without a Hell Butterfly in their inventory** is not guided: they fall into the Dangai (`bleachmod:dangai`), the Precipice World, and must run.

- The Dangai is one endless straight tunnel, 9 wide and 8 high, running east. Walls, floor and ceiling are `koryu` (the Restrictive Current): dark purple flowing matter. Touching a wall or standing still on the floor for more than 2 seconds applies Slowness IV for 3 seconds. No blocks can be placed or broken. No Shunpo-type movement works there (the current drags it out of you); sprinting does.
- You arrive at the tunnel's start for your crossing. The exit, a bright doorway (`dangai_exit`), is 220 blocks ahead. Walking into it puts you where the gate was taking you.
- 15 seconds after you arrive the **Kototsu** appears 40 blocks behind the start and comes down the tunnel at 0.25 blocks per tick (a sprinting player is faster; a walking one is not). It ignores all damage. Being touched deals 40 damage per second. Death in the Dangai is a normal death.
- Each player's crossing is separate: crossings are spaced far apart along the tunnel so players do not meet each other's Kototsu, except players who entered the same gate within 10 seconds, who share one crossing.
- Why risk it: time runs differently in the Dangai. While there, Jinzen gives 3 times its Imprint and counts 3 times toward the Jinzen flag, and each second of it also gives 5 + level / 2 spirit XP (`Balance.md` finding 21; ordinary XP gains are not doubled). Sitting down to meditate with the Cleaner coming is the gamble.
- Lore touch: on leaving, the player is told how long they were gone "outside" (their time in the Dangai times 2000, shown in days). It changes nothing in the world.
- Dimension look: no sky, dark purple fog, faint light from the walls.

### The Royal Palace and the Kakaku Cannon (Squad Zero)

The Soul King Palace floats far above Soul Society. No gate leads there. The only way up is to be fired from **Kukaku Shiba's Kakaku Cannon**.

- **Shiba House** (structure, Soul Society, see `Structures.md`): a low house flanked by two giant stone arms holding a banner, with the cannon's chimney-like barrel behind it. In its cellar is the firing chamber with the **Kakaku Cannon** block (`kakaku_cannon`).
- **Reishukaku** (`reishukaku`, craftable: 4 glass + 4 Reishi Crystal + Spirit Thread): the spirit core orb. Holding it and standing on the Kakaku Cannon, use the orb: it drains 50 Reiatsu to form the cannonball barrier around you and everyone within 3 blocks who is also holding one. After a 3 second charge (rumble, glow, the incantation line on screen) you are fired.
- Needs spirit level 20. Below that the barrier collapses ("Your Reiatsu cannot hold the sphere").
- Flight: 4 seconds straight up inside the sphere (camera shake, trail), then you arrive on the landing disc of the Royal Palace.
- **The Royal Palace** is a set of floating discs high in Soul Society's sky above the Shiba House's region (structure `royal_palace`, built at Y 260 and up; unreachable by building because the 30 blocks below it are a Sekkiseki-like no-build field that also disables flight items and Shunpo-type movement).
- The five outer discs belong to the Royal Guard, Squad Zero. Each is a station:

| Disc | Royal Guard | Station | What it does |
| --- | --- | --- | --- |
| Kirinden | Tenjiro Kirinji | the **White Bone Hell** hot spring (`healing_spring`) | Standing in it heals 2 per second, clears harmful effects and refills Reiatsu at triple speed |
| Gatonden | Kirio Hikifune | the feast table (chest that refills daily per player) | **Royal Feast** food: +50 max Reiatsu for 30 minutes |
| Hooden | Oetsu Nimaiya | the **Reforging Pool** (`reforging_pool`) and a rack of Asauchi | Soul Reapers: use a Name Slip on the pool while holding your Zanpakuto to reforge it into that spirit (costs 3 spirit levels and 1 Vasto Core, `Balance.md` section 9). One free Asauchi per player |
| Senjuden | Senjumaru Shutara | the loom chest | **Royal Guard Robes**: best armour of the mod (uncraftable) |
| Central disc | Ichibe Hyosube | the Mimihagi shrine and the palace door | **Name trial**: a boss duel with Ichibe (later version); for now the door is sealed and a history book explains why |

- Leaving: step off any disc. You fall with Slow Falling and no fall damage and land near the Shiba House.

### Rules for both

- Portals never go to the Nether or End. From any other dimension they lead to the Overworld.
- Arrival always finds safe ground (solid block, two air blocks above), searching upward and outward. A Garganta arrival within 24 blocks of a Las Noches footprint is moved straight out past that margin first. No gate leads out of Upgrade Arsenal's instanced arcs (`upgradearsenal:arcs`), and no Garganta Shard opens there. Return gates and fallback platforms skip building where block protection refuses the traveller.
- 4 seconds of portal cooldown after arriving so you don't bounce straight back.

## Blocks the World lane registers

`hueco_sand`, `hueco_sandstone`, `hueco_rock`, `quartz_tree_log`, `quartz_tree_branch`, `las_noches_stone`, `seireitei_wall`, `seireitei_roof`, `seireitei_floor`, `sekkiseki`, `rukon_planks`, `soul_grass`, `soul_dirt`, `senkaimon_frame`, `senkaimon_lintel`, `senkaimon_threshold`, `shoji_door`, `spirit_lantern`, `reishi_converter`, `senkaimon_portal`, `garganta_portal`, plus the items `hell_butterfly`, `garganta_shard`, `spirit_paper` and `converter_core`.

Added for Hueco Mundo's resources and the building set: `menos_ember`, `hierro_ore`, `reishi_geode_shell`, `reishi_geode`, `moon_lily`, and the black pine and Soul Society building blocks listed above; items `raw_hierro`, `hierro_plate`, `pure_reishi_core`, `quartz_sap`.

Added for the Dangai and the Royal Palace: `koryu`, `dangai_exit`, `kakaku_cannon`, `healing_spring`, `reforging_pool` (its reforging logic calls the Combat lane's `setSpirit`), and the item `reishukaku`.

## Decoration and building-material set (2026-12-04)

Owner request: decoration pieces and craftable building materials, so players can build in the mod's styles. Code `world/DecorationBlocks.java`; data `ModSource/tools/decor_data.py` (which also checks that every block has a model, textures, a drop, a name and a recipe); textures `tools/textures/decor.py` and `decor_banners.py`. 96 blocks, all craftable; nothing earned gained a recipe.

- **Cut shapes** of the plain blocks that had none: stairs and slab (and a wall for stone) of `seireitei_wall` (its wall is `seireitei_low_wall`), `seireitei_floor`, `seireitei_roof`, `sekkiseki_bricks`, `las_noches_stone`, `hueco_sandstone`, `hueco_rock`; `rukon_stairs`, `rukon_slab`, `rukon_fence`. Only the full `sekkiseki` block suppresses spirit pressure; the brick shapes are plain stone.
- **Seireitei**: `seireitei_bricks` (stairs, slab, wall), `seireitei_pillar`, `chiseled_seireitei_wall` (the Gotei rhombus), `timbered_plaster` (white plaster in a dark pine frame), `namako_wall` (storehouse tile grid).
- **Rukongai**: `thatch` (stairs, slab), `earthen_plaster` (stairs, slab, wall), `rice_bale` (9 rice, and back), `straw_mat` (carpet), `clay_jar`. Rukon Planks can now also be made from 8 ordinary planks round a brown dye.
- **Hueco Mundo and Las Noches**: `las_noches_bricks` (stairs, slab, wall), `las_noches_pillar`, `chiseled_las_noches_stone` (the Hollow hole), `las_noches_tiles`; `smooth_hueco_sandstone` (smelted; stairs, slab), `cut_hueco_sandstone` (slab), `chiseled_hueco_sandstone` (the crescent moon); `polished_hueco_rock` (stairs, slab), `hueco_rock_bricks` (stairs, slab, wall); `bone_bricks` from bone blocks (stairs, slab, wall); `bone_pile`.
- **Human World**: `asphalt` (slab), `lined_asphalt` (the line runs the way the player faces), `dagashi_shelf` (the sweet shop's stock), `shop_signboard` (wall board), `noren` (door curtain; walk through).
- **Quincy**: `quincy_stone` and `quincy_bricks` (each stairs, slab, wall), `quincy_pillar`, `quincy_cross_tile`.
- **Furnishings**: `pine_lattice` and `bamboo_blind` (join like panes), `hanging_scroll`, `andon` (floor lamp, light 14), `tansu` (decorative chest, stores nothing), `scroll_shelf`, `sake_barrel`, `stepping_stones`.
- **Banners** in the shape of Upgrade Arsenal's flags (`world/FlagBlock.java`): a 14 x 28 cloth with a swallow tail, hung from a rail when placed on a wall, on a pole when placed on the ground; no collision; a wall banner breaks when the block behind it goes. `gotei_banner` carries the division numeral 1 to 13 (use with an empty hand to step it, sneak to step back; it keeps its number when broken), and `quincy_banner`, `las_noches_banner`, `urahara_shop_banner`, `shiba_banner`, `substitute_banner`, `hell_butterfly_banner`. Recipe shape as UA: three sticks, wool either side of a crest ingredient, wool below; makes 2. The small `division_banner` (Goods lane) is unchanged.
- Stone shapes also come from the stonecutter (1 block to 1 stair or wall, 2 slabs), down the chain as vanilla does (Las Noches Stone cuts straight to brick shapes).
