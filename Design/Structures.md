# Structures

The spec for the Structure lane. Structures are where the items that cannot be crafted are found. Every structure generates naturally and has at least one loot chest.

How to build them: in code (a structure piece that places blocks), the way Upgrade Arsenal does it (`References/UpgradeAnything/ua-50-source`, e.g. `LairStructure.java`, `LairPiece.java`, `DungeonStructure.java`, `KinStructure.java`). No hand-saved structure files, so everything stays regenerable.

| Id | Dimension | Rarity | What it looks like | Guards | Guaranteed loot | Chance loot |
| --- | --- | --- | --- | --- | --- | --- |
| `urahara_shop` | Overworld (plains, forest, village-type biomes) | uncommon | Small old-fashioned Japanese shop: wooden walls, tiled roof, sliding-door front, a counter. A trapdoor leads to a large bare underground training room. | none | Soul Reaper's Handbook; 1 **Asauchi** in the training room chest | Reishi Crystal 2-5, Spirit Thread, Shihakusho pieces, **Converter Core** (35%), **Name Slip** (20%, random spirit), Soul Candy 2-4, Tenshintai (2%), **Hell Butterfly** (15%) |
| `hollow_den` | Overworld (any, underground or hillside) | common | Rough cave hollow with bone blocks, cobwebs and soul sand; a cracked rift scar on the back wall | 2-3 ordinary Hollows | Hollow Fragment 3-6 | **Garganta Shard** (40%), Reishi Crystal 1-3, **Broken Chain** (10%) |
| `academy_dojo` | Soul Society | uncommon | Shin'o Academy training hall: white `seireitei_wall`, orange `seireitei_roof`, `rukon_planks` floor, weapon racks, practice dummies (armour stands) | 2 Soul Reapers (instructor and student, since 2026-12-05) | 1 **Asauchi**, Shihakusho set | **Tempering Stone** (50%), **Hell Butterfly** (25%), **Name Slip** (50%, random spirit), Reishi Crystal 3-8 |
| `senkaimon_shrine` | Soul Society | rare | Stone platform of `seireitei_floor` with a complete Senkaimon (threshold, pillars, lintel, closed Shoji Doors) and two Spirit Lanterns; it only needs a Hell Butterfly | 2 Soul Reaper gate guards (since 2026-12-05) | **Hell Butterfly** | **Name Slip** (30%, random spirit), Tempering Stone (30%), Spirit Thread 1-2 |
| `las_noches_outpost` | Hueco Mundo | uncommon | Broken white `las_noches_stone` pillars and a half-buried domed chamber in the sand | 2 Adjuchas (random kinds); 1 Arrancar in the chamber (since 2026-12-05) | Menos Shard 2-5, **Garganta Shard** 1-3 | **Tenshintai** (8%), Adjuchas Fang 1-2, Vasto Core (10%) |
| `menos_pit` | Hueco Mundo (caverns) | uncommon | Ring of dead quartz trees around a pit; chest on a ledge | 2 Gillians | Menos Shard 3-6 | Garganta Shard 1-2, Tempering Stone (15%), **Broken Chain** (25%) |

## More Overworld structures

| Id | Where | Rarity | What it looks like | Guards | Guaranteed loot | Chance loot |
| --- | --- | --- | --- | --- | --- | --- |
| `roadside_shrine` | any land biome, on the surface | common | A small stone hokora: a one-block wooden shrine box on a stone base under a tiny roof, a stone lantern, an offering box (the chest) | none; often a Plus soul lingering | Reishi Crystal 1-2 (60%) | **Asauchi** (5%), Spirit Paper 1-3, Soul Candy 1-2, **Name Slip** (5%), a history book (30%) |
| `torii_shrine` | hills, mountains, cherry groves, forests | uncommon | A stair path under three red torii gates up to a wooden main hall with a bell rope, two fox or lion-dog statues, a sacred tree with a rope around it | 1-2 Plus souls by day; at night one ordinary Hollow stalks them | Spirit Lantern 2, a history book | **Asauchi** (35%), **Hell Butterfly** (10%), **Name Slip** (15%), Tempering Stone (10%), Reishi Crystal 2-6 |
| `soul_burial_ground` | plains, taiga, swamp | uncommon | An old graveyard: rows of stone markers and wooden sotoba boards, a dead tree, a caretaker's hut | 3-5 Plus souls; 1 Hollow underground in a small den | Reishi Crystal 2-4, **Broken Chain** 1 | Spirit Thread, Soul Candy 2-4, a history book (50%) |
| `abandoned_clinic` | plains and village biomes | uncommon | A two-storey town house with a clinic front (the Kurosaki Clinic in spirit): waiting room, beds, a family kitchen upstairs | a Plus soul in the waiting room (50%, since 2026-12-05) | Soul Candy 2-4, healing potions | **Substitute Badge** (10%), **Memento** (25%), Kikanshinki (30%), a history book (40%) |
| `visored_warehouse` | plains, savanna, badlands | rare | A big rusted warehouse; inside, a staircase down to a vast bare training cavern with rock spires and a painted sky | none (a barrier: mobs do not spawn inside) | Tempering Stone | **Tenshintai** (15%), a cracked Hollow Mask shard (crafting material for nothing: trophy), **Name Slip** (25%), 2 history books |
| `quincy_ruins` | snowy and mountain biomes, old growth forests | rare | Broken white stone walls and a pentagon courtyard with a five-pointed cross inlaid in blue; a half-buried archive room | none | **Quincy Cross**, Ginto 2-4 | Seele Schneider (30%), silver-looking loot (iron), 2 history books (Quincy titles) |
| `xcution_hideout` | any land biome, underground beneath a small plain building | rare | A stylish bar-lounge hidden under a dull concrete block: sofa pit, counter, a training fish-tank room | none | **Memento**, Hollow Fragment 4-8 | Soul Candy, a history book |

## Soul Society and Hueco Mundo landmarks

| Id | Dimension | Rarity | Summary (full spec in `Factions.md` and `Dimensions.md`) |
| --- | --- | --- | --- |
| `seireitei` | Soul Society | one per world, at the origin (chunk 0, 0) | The walled court (249 x 249, see "Soul Society site sizes" below): white outer wall with four gates (Jidanbo at the west gate), all 13 division barracks with numbered courtyards (the five captains in theirs), the 1st Division hall at the centre, Sokyoku Hill with its execution stand, the Senzaikyu tower and bridge, Central 46, the Academy annex with its archive, the Kuchiki manor, the 4th Division relief station, the 12th Division institute, shop streets with canals, gardens |
| `rukongai_village` | Soul Society | common | A cluster of 4-8 poor wooden houses on dirt paths with a well; Plus-like residents; a chest per two houses: food, Spirit Paper, sometimes a history book |
| `shiba_house` | Soul Society | rare, repeats across Soul Society | Kukaku Shiba's house: two giant stone arms holding a banner, the cannon barrel, a cellar firing chamber with the Kakaku Cannon; chest with 1 Reishukaku and fireworks; two Plus souls (her servants) at the front walk since 2026-12-05 |
| `royal_palace` | Soul Society (sky, Y 260+) | one per world, landing at (512, 261, 512) | Seven floating islands (247 x 192 since 2026-12-05): the landing, the Soul King's three-tier palace on a great pillar with the Mimihagi shrine and the Soul King's Crystal on the top tier, and the five Squad Zero stations (Kirinden spring, Gatonden feast hall, Hooden forge, Senjuden weaving hall, Ichibe's temple), each with its Royal Guard NPC, joined by ten bridges |
| `las_noches` | Hueco Mundo | one per world, at the origin (chunk 0, 0) | The domed fortress of the Espada |

## Hueco Mundo expansion (`Expansion.md` 21.2)

| Id | Dimension | Rarity | What it looks like | Guards | Guaranteed loot | Chance loot |
| --- | --- | --- | --- | --- | --- | --- |
| `proving_pit` | Hueco Mundo | uncommon (spacing 36 chunks) | A sunken bone-white bowl: a flat arena floor (radius 8) 8 blocks down, four spectator tiers up to the sand, the **Pit Gong** on a dais. Ring it with a Kan offering to start a tier (I to V) of five waves; the fifth wave is a named champion. A barrier holds you in until the run ends | the waves (`entity/PitStats.java`) | no chest: Kan (35 / 80 / 170 / 360 / 800 by tier), tier V always a `pure_reishi_core` | a relic roll (10 / 15 / 20 / 30 / 40%; the first clear of a tier each real day pays double Kan and always rolls one) |
| `privaron_tower_dordoni` | Hueco Mundo | rare (spacing 57 chunks, the three share one set) | A broken white tower outside Las Noches with a boss room; Dordoni (number 103) lives in it | Dordoni (900 health) | Kan 12-28, Menos Shard 2-5, a history book | Adjuchas Fang (60%), Adjuchas Horn (30%), Garganta Shard (40%), Vasto Core (10%), forge materials (35%); drops `privaron_number_103` |
| `privaron_tower_cirucci` | Hueco Mundo | rare | As above; Cirucci (number 105) flies and uses winged blades | Cirucci (800 health) | as `chests/privaron_tower` | drops `privaron_number_105` |
| `privaron_tower_gantenbainne` | Hueco Mundo | rare | As above; Gantenbainne (number 107) fights with fast fists | Gantenbainne (1000 health) | as `chests/privaron_tower` | drops `privaron_number_107` |
| `lost_expedition_camp` | Hueco Mundo | uncommon (spacing 39 chunks) | 3 to 5 torn white tents half-buried round a dead campfire, supply crates, a planted banner, a lectern and the expedition chest | a surviving Soul Reaper (50% of camps) who trades | food, Squad 4 medicine, bandages, Spirit Paper, Kan 3-10 | Water Jug, Hell Butterfly (5%), a field kit (8%); journals once the Structure lane adds the pool (`ModSource/tools/books/expedition_journal_*.md`) |

The three Privaron numbers craft the `exile_key`, which opens the Las Noches vault (`Factions.md`).

## Menos Rift (2026-12-04, for the version after `v0.1.0-preview4`)

The one new Bleach site of this round (owner ruling 2026-12-04: one new structure per anime this round). Code: `structure/MenosRiftLayout.java`.

| Id | Dimension | Rarity | What it looks like | Guards | Guaranteed loot | Chance loot |
| --- | --- | --- | --- | --- | --- | --- |
| `menos_rift` | Overworld (any land) | uncommon to rare (spacing 58 / 23) | Where a Menos Grande tore through and fired a Cero: a scorched, glassy crater about 22 across with a thrown-up rim, burnt stumps, and a black tear hanging in the sky over it; at the bottom a fallen Soul Reaper's last stand | 1 Gillian in the crater, 1-2 ordinary Hollows on the rim | Menos Shard 2-4, Hollow Fragment 3-6, Kan 6-14 | **Garganta Shard** (50%), a Shihakusho piece (40%), **Asauchi** (30%), Tempering Stone (20%), Gillian Mask Plate (5%, as a Gillian drops it), **Hell Butterfly** (10%), `the_menos_classes` (50%) |

- Placement `bleachmod:apart`, in `SiteApart.TABLE` after `xcution_hideout` (rank 5, half 16), so it never pushes out Urahara's Shop or the rarer hideouts; it keeps 4 chunks off vanilla villages.
- Asauchi 30% (the fallen Soul Reaper's blade): add to the Asauchi rates below when the owner confirms it.

## Planned, not built (owner liked these 2026-12-04; a later round)

Specs only: nothing below is registered or generated. When one is built it needs an enum row in `Site.java`, a layout class, structure and structure-set files, a biome tag, a name and handbook text (the Menos Rift shows every place).

| Id | Dimension | Rarity | What it looks like | Guards | Guaranteed loot | Chance loot |
| --- | --- | --- | --- | --- | --- | --- |
| `karakura_high` | Overworld (plains, meadow, village-type biomes) | rare (spacing 70 / 28) | Karakura High School after hours: a three-storey flat-roofed concrete block with a band of windows on every floor and a clock over the entrance, classrooms, a stairwell up to the fenced rooftop with its water tank, a walled front yard with a gate, flagpole and cherry trees | 1-2 Plus souls by day; at night one ordinary Hollow in the yard | `karakura_high` (staff room): school food, Soul Candy 1-3, Kan 4-10. `karakura_high_roof`: Soul Candy 2-4, Kan 6-12 | staff room: Chappy Keychain (40%), Kon Plush (25%), Kikanshinki (15%), Spirit Paper, a history book (40%). Roof: **Substitute Badge** (20%), Denreishinki (25%), Mod Soul Pill (20%), Gigai Charm (10%), a history book (30%) |
| `maggots_nest` | Soul Society | rare (spacing 68 / 27; 12 chunks off the origin Seireitei) | The Onmitsukido's Detention Unit (Ujimushi no Su): a moat with one narrow bridge, a high dark wall with one roofed gate, a guardhouse where visitors leave their swords, and a barred cave mouth down to the cell block: a common hall, cells behind Sekkiseki bars, the warden's office | 2 wardens at the gate | `maggots_nest` (warden's office): one piece of the **Onmitsukido Garb**, Sekkiseki Shard 1-3, Kan 10-20. `maggots_nest_cells` (a stash in one cell): prison food, Kan 2-6 | office: a second Onmitsukido piece (35%), Sekkiseki Cuffs (30%), Tempering Stone (25%), Name Slip (20%), Limiter Seal (15%), Shunko Wraps (10%), a history book (50%). Stash: Sake Gourd (30%), Bone Knife (25%), Sekkiseki Dagger (10%) |
| `colossus_boneyard` | Hueco Mundo | uncommon (spacing 48 / 19; 10 chunks off the origin Las Noches) | The skeleton of a colossal Hollow half-buried in the dunes: a 40-block spine, six or seven pairs of ribs arching 15 blocks over a nave, the great mask-skull staring out of the sand with a nest inside it, the tail sinking away | 2 Adjuchas (random kinds) in the rib nave | Hollow Fragment 4-8, Menos Shard 2-4, Kan 8-16, bones | a piece of the **Hollow Bone** armour (35%), Raw Hierro 1-3 (40%), Adjuchas Pelt 1-2 (40%), Adjuchas Fang 1-2 (40%), Bone Charm (20%), Fang Necklace (15%), Mask Fragment Charm (10%), Vasto Crown Shard (8%), a history book (40%) |

- Suggested boxes (reach / below / above / steep): `karakura_high` 22 / 6 / 20 / 5, `maggots_nest` 19 / 16 / 12 / 6, `colossus_boneyard` 24 / 8 / 22 / 9.
- `karakura_high` would use `bleachmod:apart` (after `xcution_hideout` in the table, half 22) and keep 4 chunks off vanilla villages.
- The Maggot's Nest is canonically inside the 2nd Division's grounds; here it would stand on its own out in Rukongai so it can be found without the Seireitei. It is meant as the home of the Onmitsukido Garb, the Colossus Boneyard as a home of the Hollow Bone armour.
- The Colossus Boneyard is our own invention in the spirit of Hueco Mundo (a desert of bone-white sand and dead things); it is not a place from the anime.
- No Zanpakuto in any of them, and no Asauchi in the prison (weapons are left at the gate).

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
| `royal_palace` (2026-12-05) | 199 x 150 | 247 x 192, y -60..57 (x -123..123, z -12..179) | Owner: the whole palace about 25 blocks bigger each way. Plan x1.25 across, x1.3 deep; landing r 11, central island r 30 (floor +4), stations r 22, castle tiers 16 / 11 / 6, pillar to -56. The start chunk sits 64 blocks behind the landing (`Site.PALACE_START_DZ`) so every island is within reach of it; structure set spacing 4 / separation 3. `/locate` points 64 blocks south of the landing. Standing spots for the five Royal Guard and the crystal: `PalaceLayouts.SPOTS` |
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
| Shrine of Surrender | Altar of Surrender facing the mat; 5x5 Ishidatami floor under it; Incense Burner and Meditation Mat in front of the altar; 4 corner Vermilion Pillars (2 high) topped with Spirit Lanterns (`SurrenderShrine.PARTS`, checked in the rotation the altar faces). A Reforging Pool still works alone | Lay the sword on the altar, kneel on the mat 10 s: sword back to a blank Asauchi, left on the altar. Consecrated: animated overlay (torii beam and sigil, shimenawa, circling talismans, light circle; the chain of the bond during the ritual) | Empty-hand use on a bare altar, or laying a sword on an unconsecrated one, outlines the missing blocks for 10 s (cyan missing, red wrong) and names the count; sneak-use with a sword near an altar says how the ritual goes (chat, at most every 30 s) | `combat/SurrenderShrine.java`, `SurrenderAltarBlock(Entity).java`, `combat/client/SurrenderAltarRenderer.java`, `combat/Surrender.java` |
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

**Changed 2026-12-04, Soul Society (owner: "they're too common"):** the four Soul Society sets are spread out again, spacing times about 1.41, so about half as many per area as the table's "After" column: `rukongai_village` 32 / 13, `academy_dojo` 58 / 23, `senkaimon_shrine` 88 / 35, `shiba_house` 117 / 47. Their exclusion zones are unchanged; `seireitei`, the origins and `royal_palace` are left alone.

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

Left alone, because the story needs them exactly where they are: `seireitei_origin` and `las_noches_origin` (spacing 4096, separation 4095: always in chunk 0,0 of their region), `seireitei` (80 / 30) and `las_noches` (96 / 40), each keeping 16 chunks off its origin, and `royal_palace` (one per 1024-block grid cell, on the World lane's grid). **Changed 2026-12-05** (see "One per world" below): the repeating `seireitei` and `las_noches` sets are gone and the palace stands in one grid cell only.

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

**Rule.** Each set has a rank (its line in the table, highest first) and a half size in blocks. A site builds only if no site of a higher-ranked set that actually builds (passes its own placement, this rule included, and finds a valid spot: biome, dry and level ground) has its middle within `max(LEAST, halfA + halfB + GAP)` blocks (`RARE_LEAST` and `RARE_GAP` when the site that would give way is a rare one). Questions only go up the table, so there are no loops; answers depend only on seed and terrain noise (not on generation order) and are remembered per world. `/locate` asks the rule too, so it does not name a site that gave way. Only chunks generated after the change follow it.

**Constants (raised 2026-12-04, second pass, see "Further apart" below).** Common sites: `LEAST` = 128 blocks, `GAP` = 64 blocks (were 96 and 48). Rare sites: `RARE_LEAST` = 80, `RARE_GAP` = 32.

| Rank | Set | Half (blocks) | `Site.reach` | Kind |
|---|---|---|---|---|
| 1 | `visored_warehouse` | 24 | 23 | rare |
| 2 | `quincy_ruins` | 20 | 19 | rare |
| 3 | `urahara_shop` | 16 | 16 | rare |
| 4 | `xcution_hideout` | 14 | 13 | rare |
| 5 | `menos_rift` (added 2026-12-04, see "Menos Rift") | 16 | 16 | rare |
| 6 | `soul_burial_ground` | 14 | 13 | rare |
| 7 | `abandoned_clinic` | 12 | 10 | rare |
| 8 | `torii_shrine` | 18 | 17 | common |
| 9 | `hollow_den` | 26 | 26 | common |
| 10 | `roadside_shrine` | 8 | 6 | common |

Ranked by rarity and importance, rarest first: rare and progression sites never give way to common filler, so only the dense `hollow_den` and `roadside_shrine` yield much. (A first order that put `hollow_den` third cost Urahara's Shop half its sites in the tests: 8 -> 4 over three seeds.)

The pack's own mod (Upgrade Arsenal) uses the same rule for its sets and ranks these nine above its own. It only asks each Bleach placement whether it builds, so it does not depend on the order among them. Bleach does not depend on it, and never asks about its sets (`SiteApart.NEVER_ASKED`): the two rules would ask each other without end.

### Further apart, and clear of other mods (2026-12-04, owner: "increase the distance that structures are able to spawn from each other")

Measured in the owner's worlds first: the Bleach sites kept apart from each other but not from anything else (a Hollow den overlapping a taiga village, a roadside shrine 22 blocks from a jungle temple, a burial ground 30 blocks from another mod's ruin). So:

- **Other mods and vanilla stand in the way.** Every plain `minecraft:random_spread` set of another mod, and vanilla's surface places (`SiteApart.VANILLA`: villages, woodland mansions, pillager outposts, desert pyramids, jungle temples, swamp huts, igloos), rank above all Bleach sets. They cannot give way, so the Bleach site does. Half width 24 for an unknown mod's set, its own for a vanilla one. The rest of vanilla (mineshafts, wrecks, ruined portals, everything below ground) takes no part.
- **Underground places take no part.** A place of another mod whose start is 24 blocks or more below the ground (sea bed included, `DEEP`) is ignored, as are Terralith's two dense underground sets.
- **Larger distances**, in two classes so the story sites stay findable: a common site (torii shrine, Hollow den, roadside shrine) gives way within 128 blocks, a rare one (the lines above them in the table) within 80.
- **Tighter grid for six rare sets** (spacing and separation in chunks), to make up for the sites that now give way: `visored_warehouse` 72/29 to 58/23, `quincy_ruins` 77/31 to 62/25, `urahara_shop` 52/21 to 42/17, `xcution_hideout` 67/27 to 54/22, `soul_burial_ground` 39/16 to 31/12, `abandoned_clinic` 44/18 to 35/14. The three common sets keep their grid and simply become rarer. (The spacing table further up shows the values before this.)
- **Cristel Lib.** Towns and Towers brings Cristel Lib, which writes every mod's structure grid to `config/cristellib/<mod>/structure_placement_config.json5` on first launch and from then on uses that file instead of the data files. A changed grid in the jar is ignored on any install that has the file. The pack therefore ships `config/cristellib/auto_config_settings.json5` with `bleachmod` and `upgradearsenal` in `blacklistedMods`: the jars decide.

Measured by `ApartTest` over three seeds of 4096 x 4096 blocks (about 50 km2), before `menos_rift` was added; sites without the rule to sites with it:

| Set | Dev run (Terralith, Friends and Foes, Ecologics) | With the pack's structure mods as well (Dungeons and Taverns, Towns and Towers) |
|---|---|---|
| `visored_warehouse` | 2 to 2 | 2 to 1 |
| `quincy_ruins` | 1 to 1 | 1 to 0 |
| `urahara_shop` | 7 to 6 | 7 to 5 |
| `xcution_hideout` | 8 to 7 | 8 to 5 |
| `soul_burial_ground` | 13 to 13 | 13 to 8 |
| `abandoned_clinic` | 7 to 5 | 2 to 1 |
| `torii_shrine` | 14 to 10 | 14 to 4 |
| `hollow_den` | 66 to 44 | 66 to 22 |
| `roadside_shrine` | 110 to 61 | 110 to 38 |

In the full pack the other mods stand at about 12 surface places per square kilometre, so the common Bleach sites keep about a third of their places. At 160 blocks they kept under a quarter and the rare sites lost more than half, which is why the distances stop at 128 and 80. Places of other mods still stand close to each other: nothing in this mod can move them.

**Exclusion zones removed** (each points from a higher-ranked set at a lower one in the table above too, so the rule would ask itself; the rule now covers them): `quincy_ruins` -> `torii_shrine` 5, `visored_warehouse` -> `urahara_shop` 6, `torii_shrine` -> `roadside_shrine` 2, `soul_burial_ground` -> `roadside_shrine` 2. The zones against `minecraft:villages` stay. Soul Society and Hueco Mundo sets are unchanged.

**Tests** (`structure/ApartTest.java`, `data/bleachmod/test_instance/apart/`): `registered`, `table` (covers every Overworld Bleach set, no loops, halves >= reach; the sets of vanilla and other mods rank above the table, villages among them, nothing of Upgrade Arsenal is asked about), `spacing` (seed 20261204, 4096 x 4096 blocks, no Bleach site closer to anything than the table allows, no set of another mod further from its chunk than its shift), `every_set_places` (three seeds: a set with four or more sites keeps some, all sets together keep a fifth).

## About 10% more structures (2026-12-05, owner: "increase overall structure spawns by 10 percent, keeping the more important structures at the same generation rate")
Rule: density goes as frequency / spacing squared. Twelve non-essential sets got about +10% (spacing times about 0.95, separation scaled and kept below spacing, and `frequency` below 1 where whole-chunk rounding overshot). Salts, exclusion zones and the `SiteApart` ranks are unchanged. Kept exactly as they were, because they hold a unique item, a story step or travel: `seireitei_origin`, `las_noches_origin`, `seireitei`, `las_noches`, `royal_palace` (one-offs and the hubs), `senkaimon_shrine` (Hell Butterfly, Soul Society travel), `shiba_house` (Kakaku Cannon travel), `urahara_shop` (Handbook, Converter Core), `privaron_tower` (the three numbers for the exile key), `quincy_ruins` (Quincy Cross), `visored_warehouse` (Tenshintai) and `xcution_hideout` (Memento): the path and progression sites. Only chunks generated after the change follow it.
| Set | Before (spacing / separation / frequency) | After | Density change |
| --- | --- | --- | --- |
| `roadside_shrine` | 18 / 7 / 1 | 17 / 7 / 0.98 | +9.9% |
| `torii_shrine` | 41 / 16 / 1 | 39 / 15 / 1 | +10.5% |
| `hollow_den` | 31 / 12 / 1 | 29 / 11 / 0.96 | +9.7% |
| `soul_burial_ground` | 31 / 12 / 1 | 29 / 11 / 0.96 | +9.7% |
| `abandoned_clinic` | 35 / 14 / 1 | 33 / 13 / 0.98 | +10.2% |
| `menos_rift` | 58 / 23 / 1 | 55 / 22 / 0.99 | +10.1% |
| `academy_dojo` | 58 / 23 / 1 | 55 / 22 / 0.99 | +10.1% |
| `rukongai_village` | 32 / 13 / 1 | 30 / 12 / 0.97 | +10.4% |
| `lost_expedition_camp` | 39 / 16 / 1 | 37 / 15 / 0.99 | +10.0% |
| `menos_pit` | 41 / 16 / 1 | 39 / 15 / 1 | +10.5% |
| `las_noches_outpost` | 41 / 16 / 1 | 39 / 15 / 1 | +10.5% |
| `proving_pit` | 46 / 18 / 1 | 44 / 17 / 1 | +9.3% |
(The numbers are before the exclusion zones and the `SiteApart` rule, which still remove a few candidates.) `soul_burial_ground` was written without its `frequency` 0.96 (+14.3% instead of +9.7%); fixed 2026-12-05.

**Second step (2026-12-05, owner: "the only things that should be one per world are Seireitei, the Royal Palace and Las Noches").** The seven repeating sets kept back above get the same +10%, by the same method; every one of them is a plain repeating set (checked: no code limit beyond the shared `SiteApart` rule for the four Overworld ones and the 20-chunk gap of the Privaron towers round the origin Las Noches):

| Set | Dimension | Before (spacing / separation / frequency) | After | Density change |
| --- | --- | --- | --- | --- |
| `senkaimon_shrine` | Soul Society | 88 / 35 / 1 | 84 / 33 / 1 | +9.8% |
| `shiba_house` | Soul Society | 117 / 47 / 1 | 111 / 45 / 0.99 | +10.0% |
| `urahara_shop` | Overworld | 42 / 17 / 1 | 40 / 16 / 1 | +10.3% |
| `privaron_tower` (all three) | Hueco Mundo | 57 / 23 / 1 | 54 / 22 / 0.99 | +10.3% |
| `quincy_ruins` | Overworld | 62 / 25 / 1 | 59 / 24 / 1 | +10.4% |
| `visored_warehouse` | Overworld | 58 / 23 / 1 | 55 / 22 / 0.99 | +10.1% |
| `xcution_hideout` | Overworld | 54 / 22 / 1 | 51 / 21 / 0.98 | +9.9% |

## One per world (2026-12-05)

Owner: "The only things that should be one per world are Seireitei, the Royal Palace and Las Noches." Found before the change: Seireitei and Las Noches each had two sets, the origin set (`*_origin`, spacing 4096 / separation 4095: chunk 0, 0 of every 65536-block region) and a repeating one (`seireitei` 80 / 30, `las_noches` 96 / 40: a copy every 1280 / 1536 blocks, 16 chunks off the origin). The Royal Palace had one set (4 / 3) and the code built one over the centre of every 1024-block region, so one per 1024 x 1024 blocks of Soul Society.

Now (code: `structure/UniqueSites.java`, checked in `SiteStructure`):

- The repeating `seireitei` and `las_noches` sets are deleted. The origin sets stay (Rukongai villages and the expedition camps keep their zones round them), and `SiteStructure` refuses every region but the one at the origin, so Seireitei stands only in chunk (0, 0) of Soul Society, Las Noches only in chunk (0, 0) of Hueco Mundo (middle 8, 8; Senkaimon and Garganta arrive at the same X/Z, so walking from Overworld 0, 0 leads straight there).
- The Royal Palace starts only in chunk (32, 36): landing floor at (512, 261, 512), the centre of the 1024-block region at the origin. Its set is unchanged (`/locate` reaches it from up to about 6400 blocks).
- Only chunks generated after the change follow it; copies already generated in old worlds stay.
- **World lane, still to do:** `KakakuCannon.landingPoint` flies a rider to the centre of the cannon's own 1024-block region. With one palace that is right only for cannons inside that region; elsewhere the rider lands on the 9 x 9 stand-in platform. It should return `UniqueSites.PALACE_LANDING` (512, 262, 512) for every cannon, and `nearPalace` should measure from it.
- Tests: `structure/UniqueTest.java`, `test_instance/unique/` (`sets`, `start_rule`, `talisman_dimension`).

### Locator talismans

One per unique site, like an explorer's compass. Use: in the site's own dimension the action bar names the way ("Seireitei: 812 blocks to the north-west"; the palace adds "N blocks up"), a ten-block trail of dust in the site's colour runs toward it (seen by the holder only), 2 s cooldown; within the site the talisman says you are there. Anywhere else: "This talisman stirs only in Soul Society / Hueco Mundo." and nothing else (no cooldown). Not used up, no durability. The server works it out from the fixed positions in `UniqueSites` (no structure search). No fitting `Vfx` kind exists for a pointing trail, so it uses plain dust particles.

| Item | Works in | Points to | Recipe (shapeless, from the dimension's own materials) |
| --- | --- | --- | --- |
| `seireitei_talisman` | Soul Society | Seireitei's middle | 2 Spirit Paper, Reishi Crystal, Black Pine Log, Soul Dirt |
| `royal_palace_talisman` | Soul Society | the palace landing (512, 262, 512) | 2 Spirit Paper, Spirit Thread, gold ingot, Black Pine Log |
| `las_noches_talisman` | Hueco Mundo | Las Noches' middle | 2 Hollow Fragment, Menos Shard, Quartz Tree Log, Hueco Sand |

Crafted rather than looted: they are tools for finding a place, not earned things (`Progression.md` discipline 10), and needing the dimension's own logs, soil and sand means a player has been there first. Code: `structure/SiteTalismanItem.java`, `structure/Talismans.java`; textures `tools/textures/site_talismans.py`.

### People in the sites (2026-12-05)

Owner: NPCs in structures that had none, only from kinds that already exist. Spawned once by the chunk they stand in (`Builder.guardHome`), persistent, kept near their spot, drawn after everything else in the layout so the rest of the site is unchanged.

| Site | Before | Added |
| --- | --- | --- |
| `academy_dojo` | none (armour-stand dummies) | 2 Soul Reapers: an instructor before the dummies, a student at the makiwara |
| `senkaimon_shrine` | none | 2 Soul Reaper gate guards |
| `las_noches_outpost` | 2 Adjuchas | 1 Arrancar in the domed chamber |
| `shiba_house` | none | 2 Plus souls at the front walk (Kukaku's servants, as Rukongai folk); **Kukaku Shiba** (`kukaku_shiba`) on the floor before the cannon, always |
| `abandoned_clinic` | none | a Plus soul in the waiting room, 50%; **the town doctor** (`clinic_doctor`) in the waiting room, always |
| `visored_warehouse` | none | **Shinji Hirako** (`visored_shinji`) on the training cavern floor, always |
| `xcution_hideout` | none | **Kugo Ginjo** (`xcution_ginjo`) in the lounge, always |
| `quincy_ruins` | none | **a Quincy wanderer** (`quincy_wanderer`) in the pentagon courtyard, always |
| `proving_pit` | Hollows of the runs | **the pit master** (`pit_master`) at the gong side of the pit, always |

The six new people (2026-12-05, Creature Engineer; code `entity/FolkEntity.java`, numbers in `NpcKind`, spots in `Site.java` `*_SPOT` / `*_RADIUS`):

| Kind | Stance | Why | Health / attack / armour | Moves |
| --- | --- | --- | --- | --- |
| `visored_shinji` | Sparring partner: never starts a fight; strike him and he spars. Neither side dies: at 0 health he yields and rests; a player he would kill is left at low health with Weakness. Mask on at half health (`visored_shinji_released`, +25% attack and speed) | The Visored trained Ichigo in their warehouse | 600 / 16 / 12 | Shakkaho sealed, red masked Cero |
| `xcution_ginjo` | Neutral; fights back to the death | Xcution's leader, friendly face and betrayer | 480 / 16 / 10 | Fullbring blade wave |
| `quincy_wanderer` | Neutral to the living; fights back; hunts Hollows and Hollow-path players near his ruins | Quincy destroy Hollows | 160 / 10 / 6 | Heilig Pfeil volley (3 arrows) |
| `pit_master` | Neutral Arrancar host (a tier-3 Hollow); talks about the next pit tier and its cost; fights back to the death | Runs the pit for Hueco Mundo's crowd | 400 / 18 / 14 | Gold Cero, Bala volley |
| `kukaku_shiba` | Friendly; cannot be hurt; a blow earns a left-handed punch back; explains the cannon | Kukaku's temper; she fires the cannon | 100 / 4 / 0 | none (the punch) |
| `clinic_doctor` | Friendly; a mortal who flees when hurt; heals a hurt player (Regeneration, once per 5 minutes each) | The clinic is a working clinic; the ghost waits with him | 20 / 1 / 0 | none |

Unchanged, they already have people: `urahara_shop` (Urahara), `roadside_shrine`, `torii_shrine`, `soul_burial_ground`, `rukongai_village` (Plus souls; the village also its merchant), `seireitei` (Jidanbo, Soul Reapers, captains), `royal_palace` (the five Royal Guard), `las_noches` (Arrancar, Espada), the Privaron towers (their Privaron), `lost_expedition_camp` (a survivor, 50%). Hollows only, no fitting person: `hollow_den`, `menos_pit`, `menos_rift`. The sites that waited for a new NPC kind have theirs since 2026-12-05 (table above); Arrancar spectators at the Proving Pit would still be an addition.
