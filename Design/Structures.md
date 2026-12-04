# Structures

The spec for the Structure lane. Structures are where the items that cannot be crafted are found. Every structure generates naturally and has at least one loot chest.

How to build them: in code (a structure piece that places blocks), the way Upgrade Arsenal does it (`References/UpgradeAnything/ua-50-source`, e.g. `LairStructure.java`, `LairPiece.java`, `DungeonStructure.java`, `KinStructure.java`). No hand-saved structure files, so everything stays regenerable.

| Id | Dimension | Rarity | What it looks like | Guards | Guaranteed loot | Chance loot |
| --- | --- | --- | --- | --- | --- | --- |
| `urahara_shop` | Overworld (plains, forest, village-type biomes) | uncommon | Small old-fashioned Japanese shop: wooden walls, tiled roof, sliding-door front, a counter. A trapdoor leads to a large bare underground training room. | none | Soul Reaper's Handbook; 1 **Asauchi** in the training room chest | Reishi Crystal 2-5, Spirit Thread, Shihakusho pieces, **Converter Core** (35%), **Name Slip** (20%, random spirit), Soul Candy 2-4, Tenshintai (2%), **Hell Butterfly** (15%) |
| `hollow_den` | Overworld (any, underground or hillside) | common | Rough cave hollow with bone blocks, cobwebs and soul sand; a cracked rift scar on the back wall | 2-3 ordinary Hollows | Hollow Fragment 3-6 | **Garganta Shard** (40%), Reishi Crystal 1-3 |
| `academy_dojo` | Soul Society | uncommon | Shin'o Academy training hall: white `seireitei_wall`, orange `seireitei_roof`, `rukon_planks` floor, weapon racks, practice dummies (armour stands) | none | 1 **Asauchi**, Shihakusho set | **Tempering Stone** (50%), **Hell Butterfly** (25%), **Name Slip** (50%, random spirit), Reishi Crystal 3-8 |
| `senkaimon_shrine` | Soul Society | rare | Stone platform of `seireitei_floor` with a complete Senkaimon (threshold, pillars, lintel, closed Shoji Doors) and two Spirit Lanterns; it only needs a Hell Butterfly | none | **Hell Butterfly** | **Name Slip** (30%, random spirit), Tempering Stone (30%), Spirit Thread 1-2 |
| `las_noches_outpost` | Hueco Mundo | uncommon | Broken white `las_noches_stone` pillars and a half-buried domed chamber in the sand | 2 Adjuchas (random kinds) | Menos Shard 2-5, **Garganta Shard** 1-3 | **Tenshintai** (8%), Adjuchas Fang 1-2, Vasto Core (10%) |
| `menos_pit` | Hueco Mundo (caverns) | uncommon | Ring of dead quartz trees around a pit; chest on a ledge | 2 Gillians | Menos Shard 3-6 | Garganta Shard 1-2, Tempering Stone (15%) |

## More Overworld structures

| Id | Where | Rarity | What it looks like | Guards | Guaranteed loot | Chance loot |
| --- | --- | --- | --- | --- | --- | --- |
| `roadside_shrine` | any land biome, on the surface | common | A small stone hokora: a one-block wooden shrine box on a stone base under a tiny roof, a stone lantern, an offering box (the chest) | none; often a Plus soul lingering | Reishi Crystal 1-2 (60%) | **Asauchi** (5%), Spirit Paper 1-3, Soul Candy 1-2, **Name Slip** (5%), a history book (30%) |
| `torii_shrine` | hills, mountains, cherry groves, forests | uncommon | A stair path under three red torii gates up to a wooden main hall with a bell rope, two fox or lion-dog statues, a sacred tree with a rope around it | 1-2 Plus souls by day; at night one ordinary Hollow stalks them | Spirit Lantern 2, a history book | **Asauchi** (35%), **Hell Butterfly** (10%), **Name Slip** (15%), Tempering Stone (10%), Reishi Crystal 2-6 |
| `soul_burial_ground` | plains, taiga, swamp | uncommon | An old graveyard: rows of stone markers and wooden sotoba boards, a dead tree, a caretaker's hut | 3-5 Plus souls; 1 Hollow underground in a small den | Reishi Crystal 2-4 | Spirit Thread, Soul Candy 2-4, a history book (50%) |
| `abandoned_clinic` | plains and village biomes | uncommon | A two-storey town house with a clinic front (the Kurosaki Clinic in spirit): waiting room, beds, a family kitchen upstairs | none | Soul Candy 2-4, healing potions | **Substitute Badge** (10%), **Memento** (25%), Kikanshinki (30%), a history book (40%) |
| `visored_warehouse` | plains, savanna, badlands | rare | A big rusted warehouse; inside, a staircase down to a vast bare training cavern with rock spires and a painted sky | none (a barrier: mobs do not spawn inside) | Tempering Stone | **Tenshintai** (15%), a cracked Hollow Mask shard (crafting material for nothing: trophy), **Name Slip** (25%), 2 history books |
| `quincy_ruins` | snowy and mountain biomes, old growth forests | rare | Broken white stone walls and a pentagon courtyard with a five-pointed cross inlaid in blue; a half-buried archive room | none | **Quincy Cross**, Ginto 2-4 | Seele Schneider (30%), silver-looking loot (iron), 2 history books (Quincy titles) |
| `xcution_hideout` | any land biome, underground beneath a small plain building | rare | A stylish bar-lounge hidden under a dull concrete block: sofa pit, counter, a training fish-tank room | none | **Memento**, Hollow Fragment 4-8 | Soul Candy, a history book |

## Soul Society and Hueco Mundo landmarks

| Id | Dimension | Rarity | Summary (full spec in `Factions.md` and `Dimensions.md`) |
| --- | --- | --- | --- |
| `seireitei` | Soul Society | very rare, one near the origin | The walled court (249 x 249, see "Soul Society site sizes" below): white outer wall with four gates (Jidanbo at the west gate), all 13 division barracks with numbered courtyards (the five captains in theirs), the 1st Division hall at the centre, Sokyoku Hill with its execution stand, the Senzaikyu tower and bridge, Central 46, the Academy annex with its archive, the Kuchiki manor, the 4th Division relief station, the 12th Division institute, shop streets with canals, gardens |
| `rukongai_village` | Soul Society | common | A cluster of 4-8 poor wooden houses on dirt paths with a well; Plus-like residents; a chest per two houses: food, Spirit Paper, sometimes a history book |
| `shiba_house` | Soul Society | rare, one within 600 blocks of Seireitei | Kukaku Shiba's house: two giant stone arms holding a banner, the cannon barrel, a cellar firing chamber with the Kakaku Cannon; chest with 1 Reishukaku and fireworks |
| `royal_palace` | Soul Society (sky, Y 260+) | one, above the Shiba House region | Seven floating islands (199 x 150): the landing, the Soul King's three-tier palace on a great pillar with the Mimihagi shrine, and the five Squad Zero stations (Kirinden spring, Gatonden feast hall, Hooden forge, Senjuden weaving hall, Ichibe's temple) joined by ten bridges |
| `las_noches` | Hueco Mundo | very rare, one near the origin | The domed fortress of the Espada |

## Hueco Mundo expansion (`Expansion.md` 21.2)

| Id | Dimension | Rarity | What it looks like | Guards | Guaranteed loot | Chance loot |
| --- | --- | --- | --- | --- | --- | --- |
| `proving_pit` | Hueco Mundo | uncommon (spacing 36 chunks) | A sunken bone-white bowl: a flat arena floor (radius 8) 8 blocks down, four spectator tiers up to the sand, the **Pit Gong** on a dais. Ring it with a Kan offering to start a tier (I to V) of five waves; the fifth wave is a named champion. A barrier holds you in until the run ends | the waves (`entity/PitStats.java`) | no chest: Kan (35 / 80 / 170 / 360 / 800 by tier), tier V always a `pure_reishi_core` | a relic roll (10 / 15 / 20 / 30 / 40%; the first clear of a tier each real day pays double Kan and always rolls one) |
| `privaron_tower_dordoni` | Hueco Mundo | rare (spacing 57 chunks, the three share one set) | A broken white tower outside Las Noches with a boss room; Dordoni (number 103) lives in it | Dordoni (900 health) | Kan 12-28, Menos Shard 2-5, a history book | Adjuchas Fang (60%), Adjuchas Horn (30%), Garganta Shard (40%), Vasto Core (10%), forge materials (35%); drops `privaron_number_103` |
| `privaron_tower_cirucci` | Hueco Mundo | rare | As above; Cirucci (number 105) flies and uses winged blades | Cirucci (800 health) | as `chests/privaron_tower` | drops `privaron_number_105` |
| `privaron_tower_gantenbainne` | Hueco Mundo | rare | As above; Gantenbainne (number 107) fights with fast fists | Gantenbainne (1000 health) | as `chests/privaron_tower` | drops `privaron_number_107` |
| `lost_expedition_camp` | Hueco Mundo | uncommon (spacing 39 chunks) | 3 to 5 torn white tents half-buried round a dead campfire, supply crates, a planted banner, a lectern and the expedition chest | a surviving Soul Reaper (50% of camps) who trades | food, Squad 4 medicine, bandages, Spirit Paper, Kan 3-10 | Water Jug, Hell Butterfly (5%), a field kit (8%); journals once the Structure lane adds the pool (`ModSource/tools/books/expedition_journal_*.md`) |

The three Privaron numbers craft the `exile_key`, which opens the Las Noches vault (`Factions.md`).

## Las Noches details

`las_noches` now has several chests: `las_noches_hall` (each Espada hall), `las_noches_throne` and `las_noches_vault`.

- **Vault**: under the throne dais. An antechamber with five pedestals, a door of `vault_seal` (opened by the `exile_key`, or by using it while carrying all four Espada Sigils, in the inventory or a charm slot), and the Hogyoku room, lined with unbreakable `vault_stone`. `chests/las_noches_vault`: **Hogyoku**, `pure_reishi_core`, Vasto Core 1-2, Garganta Shard 2-4, spirit steel ingots 2-4, Kan String 2-4, an Arrancar jacket and hakama, Tenshintai (50%), Vasto Crown Shard (30%), a history book.
- **Throne room** (`las_noches_throne`): Kan 24-48, Menos Shard 3-7, quartz and gold, Arrancar jacket and hakama, two history books, Vasto Core (35%), Tenshintai (15%).
- **Espada halls** (`las_noches_hall`): Menos Shard, Adjuchas Fang, Hollow Fragment, Kan 16-32, Garganta Shard (60%), Tempering Stone (30%), spirit steel (40%), Adjuchas Hide set pieces (25%).

## Other additions

- **Rukongai merchant stall**: in every `rukongai_village`, by the main path: a plank floor, a counter of barrels and slabs, four posts under a cloth awning, a hanging lantern. The `rukongai_merchant` NPC stands behind it (seeds, food, Spirit Paper, bandages, building blocks, one rotating rare a real day, `KanStats`).
- **Kan in chests**: nearly every chest now holds Kan coins, from 1-4 (hollow den, roadside shrine) up to 24-48 (Las Noches throne).
- **Loot added to the older chests** (`loot_table/chests/`): `urahara_shop` gained Candy Jar (60%), Gigai Charm (15%), Onmitsukido set pieces (10%), Mod Soul Pill (5%), Kan 5-12; `seireitei_barracks` Sake Gourd (30%), Onmitsukido (35%), Kenpachi's Bells (8%); `roadside_shrine` and `torii_shrine` Omamori (15% and 30%); `hollow_den` Bone Charm (15%); `abandoned_clinic` Kon Plush (50%), daikon (30%); `rukongai_village` rice, Amanatto, Water Jug, persimmon sapling, daikon, azuki and soybeans; `quincy_ruins` the spell tubes Ginto Heizen, Gritz and Wolke 2-4 each, Reishi Ward (25%) and the `random_quincy` books; `royal_palace_hooden` an Asauchi, Tempering Stone, Kan 16-32; `menos_pit`, `las_noches_outpost` Kan 6-14.
- Chest loot from `Balance.md` section 10 applied 2026-12-03: roadside shrine Asauchi 12% to 5% and Reishi Crystal 1-3 always to 1-2 at 60%; Urahara Shop Tenshintai 5% to 2% and a new Hell Butterfly 15%; Las Noches outpost Tenshintai 20% to 8%.

## Soul Society site sizes (2026-12-04)

Footprints from the preview builder (seed 1, flat), local blocks. Code: `structure/SeireiteiLayouts.java`, `PalaceLayouts.java`, `SoulSocietyLayouts.java`.

| Site | Before | Now | Notes |
| --- | --- | --- | --- |
| `seireitei` | 163 x 163, y -26..60 | 249 x 249, y -26..64 | 5 x 5 grid of 41-block wards, 6-wide streets, wall at +-120 (241 across), apron to +-124. 23 pieces. Wards: 1st Division at the centre, 12 barracks (2nd-13th, each with its plaque number and courtyard character), Sokyoku Hill (north middle), Senzaikyu and its bridge, Central 46, Academy annex, Kuchiki manor, garden, three shop streets with canals and machiya. Barracks chests 4 to 12, plus 2 archive chests in Central 46 |
| `royal_palace` | 107 x 96, y -14..34 | 199 x 150, y -48..56 | Landing (r 9), palace island (r 24, floor +8) on a pillar down to -47, five stations (r 18) on an ellipse, ten bridges. 17 pieces |
| `rukongai_village` | 55 x 55 | unchanged | materials only |
| `shiba_house` | 43 x 43 | unchanged | materials only |
| `academy_dojo` | 33 x 33 | unchanged | materials only |
| `senkaimon_shrine` | 27 x 27 | unchanged | materials only; the gate is block for block as before |

Limits these sizes respect: a structure start is looked up at most 8 chunks from the chunk being filled (`ChunkGenerator.createReferences`, `range = 8`), so a centred site reaches -136..+135 from its centre and the palace (started at a chunk corner) -128..+143. Soul Society's build height ends at Y 319 and `SiteStructure` refuses a site whose top would reach it, so the palace (floor Y 261) has 58 blocks of headroom. A piece only builds where its box meets the chunk, so large sites are split into ward- and island-sized pieces.

Sekkiseki seals spirit power within 4 blocks, so it is used only where sealing belongs (the outer wall's core, the Senzaikyu, the Central 46 chamber); footings and kerbs are Seireitei floor and polished andesite.

## Player-built structures

Multiblocks the player builds. Each lane checks its own pattern and also hands the same pattern data to the handbook (Index tab, "Structures: build it yourself") through `quest/MultiblockGuide.register` in its init, so the diagram cannot drift from the check. Every part is craftable (recipes in `data/bleachmod/recipe`) and drops itself when mined.

| Name | Parts | What it does | Feedback when wrong | Code |
| --- | --- | --- | --- | --- |
| Senkaimon | Threshold row, Pillar column each side, Lintel row (inside 2-5 wide, 3-5 tall), Shoji Doors filling the inside, 2 Spirit Lanterns within 3 blocks; optional Reishi Converter on the lintel | Lit with a Hell Butterfly: gate to Soul Society (Dangai without a butterfly) | Names the first missing part (threshold, pillar, lintel, size, doors, lanterns, second lantern) | `world/SenkaimonShape.java`, `world/HellButterflyItem.java` |
| Summoning circle | Summoning Brazier, 8 bone blocks round it, 4 Spirit Lanterns on the corners of the 5x5 (pattern `Summoning.CIRCLE`) | Offerings call Hollows, Plus souls or Hooleer | Empty-hand use: how many bone blocks and lanterns are missing | `combat/Summoning.java`, `combat/SummoningBrazierBlock.java` |
| Ring of Surrender | 4 Spirit Lanterns, one in each quarter round the player, within 4 blocks (or a Reforging Pool) | Ritual of Surrender: sword back to a blank Asauchi | New: sneak-use near lanterns that do not make a ring says how many quarters are lit (chat, at most every 30 s), then meditates as before | `combat/Surrender.java`, `combat/BladeItem.java` |
| Great Forge | Forge Heart, 48 Forge Brick floor, Soul Forge, Bellows, Forge Anvil, Quench Trough, 4 brick pillars (3 high) with Spirit Lanterns, 3-brick chimney with an empty fire gap | Kindled forge: temper plates, fittings, Asauchi billets | Empty-hand use on the Heart: count of faults, first fault named with coordinates, particle outline for 10 s | `forge/GreatForge.java`, `forge/ForgeHeartBlock*.java` |

Not multiblocks (single blocks or items): Kakaku Cannon (found in the Shiba House), Reforging Pool (Royal Palace), Garganta (a shard tears a rift), Ginto Sprenger (five placed tubes, item logic).

## History books

Readable books of in-world history, found in the structures above (and in the Academy Dojo and Urahara Shop). They are ordinary written books made by loot tables under `data/bleachmod/loot_table/books/<id>.json`, generated from text files in `ModSource/tools/books/`; chest loot tables pull them in by reference. The texts are our own writing about the world's history. Titles:

`on_souls_and_hollows`, `the_balance_of_souls`, `founding_of_the_gotei_13`, `the_thirteen_divisions`, `asauchi_and_the_naming_of_swords`, `shikai_and_bankai`, `kido_the_demon_arts`, `the_menos_classes`, `hueco_mundo_and_las_noches`, `the_arrancar_and_the_espada`, `the_quincy_and_the_great_purge`, `the_dangai`, `the_royal_guard`, `the_soul_king`, `the_visored`, `fullbring_the_soul_of_things`, `the_shiba_clan_and_the_cannon`, `urahara_field_notes`.

Three more, not in the random pool, belong to the Lost Expedition camp: `expedition_journal_1`, `expedition_journal_2`, `expedition_journal_3` (the diary of a lost Gotei 13 scouting party).

Rules:

- Chests use loot tables under `data/bleachmod/loot_table/chests/<structure id>.json`, so pack makers can retune them.
- Loot stays per mod (owner rule 2026-12-04): a Bleach chest holds only `bleachmod:` and `minecraft:` items (no item tags, no tables from another namespace), and `bleachmod:` items are found only in Bleach structures, never added to vanilla or Upgrade Arsenal chests. The two loot modifiers that put Reishi Crystal, Spirit Thread, Soul Candy, Tempering Stone, Name Slip, books and the Asauchi into Upgrade Arsenal chests (`loot_modifiers/arsenal_common`, `arsenal_rare`, tables `compat/arsenal_*`) were removed; every one of those items already comes from Bleach chests listed above. `python ModSource/tools/check_loot_ids.py` fails on any break of this rule.
- Guards are spawned once when the structure generates and do not respawn.
- Structures never overwrite player builds: they only generate in new chunks.
- Give each structure a `/locate structure bleachmod:<id>` entry (free if registered properly) so they can be found for testing.
- Items referenced here belong to other lanes; refer to them by id in the loot tables (`bleachmod:asauchi`), never by Java class.

## Asauchi rates (owner rulings 2026-12-03: boosted twice)

This replaces the Asauchi numbers in the tables above and in `Balance.md` section 10.

| Chest | Asauchi chance |
| --- | --- |
| `academy_dojo`, `urahara_shop_training`, `royal_palace_hooden` | guaranteed |
| `torii_shrine` | 80% (first 35%) |
| `visored_warehouse` | 50% |
| `seireitei_barracks` | 40% |
| `roadside_shrine` | 35% (first 5%) |
| `soul_burial_ground` | 35% |
| `abandoned_clinic` | 30% |
| `hollow_den` | 25% |
| `rukongai_village` | 20% |

A worn-out sword awakens at Bond / 4 percent, at most 90% (first Bond / 10, at most 60%; `CombatStats.BOND_CHANCE_*`).

## Spacing (owner ruling 2026-12-03: about 40% fewer structures, more spread out)

**Changed 2026-12-04 (see "Keeping sites apart" below):** the nine Overworld sets now use the placement `bleachmod:apart` with the spacing and separation in this table, and four of the zones in the last column are gone: `soul_burial_ground`, `torii_shrine`, `visored_warehouse` and `quincy_ruins` no longer have one. The rest of the table still holds.

Spacing went up by about 1.29 (1/1.29 squared is about 0.6 of the structures per area). Separation is now at least 40% of the new spacing, always below it. Salts are unchanged. Each set may have one `exclusion_zone`; the rarer of two sets that could land side by side excludes the commoner, and overworld sets keep off vanilla villages. A zone rejects a candidate chunk near any *potential* start of the other set (placement only, no biome check), so each zone removes a few more candidates: about 7% for the village zones, about 8% for the 2-chunk shrine zones, about 5% for outpost against camp.

| Set | Before (spacing / separation) | After | Exclusion zone (chunks) |
| --- | --- | --- | --- |
| `roadside_shrine` | 14 / 5 | 18 / 7 | `minecraft:villages` 3 |
| `rukongai_village` | 18 / 6 | 23 / 9 | `bleachmod:seireitei_origin` 10 (kept) |
| `hollow_den` | 24 / 8 | 31 / 12 | `minecraft:villages` 3 |
| `lost_expedition_camp` | 30 / 9 | 39 / 16 | `bleachmod:las_noches_origin` 9 (kept) |
| `soul_burial_ground` | 30 / 9 | 39 / 16 | `bleachmod:roadside_shrine` 2 |
| `abandoned_clinic` | 34 / 11 | 44 / 18 | `minecraft:villages` 4 |
| `academy_dojo` | 32 / 10 | 41 / 16 | `bleachmod:rukongai_village` 3 |
| `torii_shrine` | 32 / 10 | 41 / 16 | `bleachmod:roadside_shrine` 2 |
| `las_noches_outpost` | 32 / 10 | 41 / 16 | `bleachmod:lost_expedition_camp` 4 |
| `menos_pit` | 32 / 10 | 41 / 16 | none (underground) |
| `proving_pit` | 36 / 12 | 46 / 18 | `bleachmod:las_noches_outpost` 4 |
| `urahara_shop` | 40 / 14 | 52 / 21 | `minecraft:villages` 4 |
| `privaron_tower` | 44 / 16 | 57 / 23 | `bleachmod:proving_pit` 5 |
| `senkaimon_shrine` | 48 / 16 | 62 / 25 | `bleachmod:rukongai_village` 3 |
| `xcution_hideout` | 52 / 16 | 67 / 27 | `minecraft:villages` 4 |
| `visored_warehouse` | 56 / 18 | 72 / 29 | `bleachmod:urahara_shop` 6 |
| `quincy_ruins` | 60 / 20 | 77 / 31 | `bleachmod:torii_shrine` 5 |
| `shiba_house` | 64 / 12 | 83 / 33 | none |

Left alone, because the story needs them exactly where they are: `seireitei_origin` and `las_noches_origin` (spacing 4096, separation 4095: always in chunk 0,0 of their region), `seireitei` (80 / 30) and `las_noches` (96 / 40), each keeping 16 chunks off its origin, and `royal_palace` (one per 1024-block grid cell, on the World lane's grid).

The Las Noches outpost and the Proving Pit used their one zone to keep 9 chunks off the origin fortress; that rule now lives in code (`Site.originGap()`, checked in `SiteStructure`, 9 chunks; the Privaron towers keep 20), so their zones can keep them apart from each other. `shiba_house` "within 600 blocks of Seireitei" is not enforced by its set.

## How a structure should look (2026-12 rebuild)

- Recognisable silhouette first: a Japanese building is its roof. Use `Detail.hipRoof` (tiled hip roof, wide eaves on rafter ends, kicked corners, raised ridge ends) or `OverworldLayouts.gableMini` for small roofs.
- Depth: posts stand one block proud of the infill (`Detail.frameWalls`), beams show their ends, eaves overhang 1-2, plinths and sills. At least three materials, the mod's own building set first (pine, kawara, shoji, engawa, stone and paper lanterns, tatami).
- Grounded: `Detail.terrace` levels the plot, fills under it in stone (a terrace wall on slopes) and faces higher ground with a retaining wall. Never leave a bare dirt cliff.
- Lit and furnished: every covered floor has light (lanterns, or invisible light blocks for painted skies); shelves, tables, cushions, stock.
- Weathered where the story wants ruin (`Detail.weather`, `Detail.vines`), planted (`Detail.garden`, `Detail.blackPine`, `Detail.roundTree`).
- Frequent sites vary by seed (`b.random` at the top of the layout): the roadside shrine has three kinds, the torii shrine two or three gates and a copper or kawara roof, the burial ground two gates.
- Check every change in the offline preview: `python tools/preview/structures/render_structures.py <id>` (see its README), on flat and `--terrain slope`, and with two or three seeds.

## Keeping sites apart (2026-12-04)

The nine Overworld sets each roll their own `random_spread` grid, so sites of different sets could stand within a few chunks of each other. They now use the placement `bleachmod:apart` (`structure/ApartPlacement.java`, rule and table in `structure/SiteApart.java`): the same fields, grid, salts, spacing, separation and frequency as `random_spread`, plus one rule.

**Rule.** Each set has a rank (its line in the table, highest first) and a half size in blocks. A site builds only if no site of a higher-ranked set that actually builds (passes its own placement, this rule included, and finds a valid spot: biome, dry and level ground) has its middle within `max(LEAST, halfA + halfB + GAP)` blocks. Questions only go up the table, so there are no loops; answers depend only on seed and terrain noise (not on generation order) and are remembered per world. `/locate` asks the rule too, so it does not name a site that gave way. Only chunks generated after the change follow it.

**Constants.** `LEAST` = 96 blocks, `GAP` = 48 blocks.

| Rank | Set | Half (blocks) | `Site.reach` |
|---|---|---|---|
| 1 | `visored_warehouse` | 24 | 23 |
| 2 | `quincy_ruins` | 20 | 19 |
| 3 | `urahara_shop` | 16 | 16 |
| 4 | `xcution_hideout` | 14 | 13 |
| 5 | `soul_burial_ground` | 14 | 13 |
| 6 | `abandoned_clinic` | 12 | 10 |
| 7 | `torii_shrine` | 18 | 17 |
| 8 | `hollow_den` | 26 | 26 |
| 9 | `roadside_shrine` | 8 | 6 |

Ranked by rarity and importance, rarest first: rare and progression sites never give way to common filler, so only the dense `hollow_den` and `roadside_shrine` yield much. (A first order that put `hollow_den` third cost Urahara's Shop half its sites in the tests: 8 -> 4 over three seeds.)

The pack's own mod (Upgrade Arsenal) uses the same rule for its sets and ranks these nine above its own. It only asks each Bleach placement whether it builds, so it does not depend on the order among them. Bleach does not depend on it.

**Exclusion zones removed** (each points from a higher-ranked set at a lower one in the table above too, so the rule would ask itself; the rule now covers them): `quincy_ruins` -> `torii_shrine` 5, `visored_warehouse` -> `urahara_shop` 6, `torii_shrine` -> `roadside_shrine` 2, `soul_burial_ground` -> `roadside_shrine` 2. The zones against `minecraft:villages` stay. Soul Society and Hueco Mundo sets are unchanged.

**Tests** (`structure/ApartTest.java`, `data/bleachmod/test_instance/apart/`): `registered`, `table` (covers every Overworld Bleach set, no loops, halves >= reach), `spacing` (seed 20261204, 4096 x 4096 blocks, no pair closer than the table allows), `every_set_places` (three seeds).
