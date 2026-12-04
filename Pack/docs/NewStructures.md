# New structures, round of 2026-12-04 (for the version after `v0.1.0-preview4`)

Owner ruling 2026-12-04: one new structure per anime this round. The Bleach one (the Menos Rift) is in
`Design/Structures.md`; the three below are built in Upgrade Arsenal (`UpgradeArsenal/`, branch `bleach-addons`).
None of them existed before, as a world structure or as a story arc.

## Jujutsu Kaisen: Yasohachi Bridge (`yasohachi_bridge`)

- **What it is in the story.** The bridge people dare each other to visit at night; those who do are marked by the
  curse that lives under it. The curse is already in the pack (`curse_yasohachi`, the Yasohachi Bridge Curse) but had
  no place of its own.
- **Kind.** A cursed site (`upgradearsenal:cursed_site`, a new `DungeonKind`), **Grade 2**: between the Grade 3
  hospital, station and shrine and the Grade 1 school. It runs like the other cursed sites: curses inside, floor
  chests, a sealed chest when it is cleared. Boss: the Yasohachi Bridge Curse.
- **Look.** A grey road bridge about 45 blocks long and 7 wide, on two concrete piers, its deck about 9 blocks over
  a dry gorge the site digs for itself, with a thin stream in the bed. Rusted guard rails, two dead lamp posts and
  one that still works, a warning sign, flowers and offerings at the rail, an abandoned car at one end. On the bank
  under the bridge a culvert mouth leads into the curse's hollow: a low dark cave of river stones with the marked
  victims' belongings, and the boss room at the back.
- **Where.** Overworld land, the same biomes as the other cursed sites; in the `cursed_sites` structure set.
- **Loot.** The cursed-site tables, scaled for Grade 2, as the other kinds do it.

## Hunter x Hunter: Kite's Survey Camp (`hxh_kite_camp`)

- **What it is in the story.** The field camp of Kite's wildlife survey team, the calm before the Chimera Ants.
- **Kind.** A Hunter x Hunter place (`upgradearsenal:hxh_site`), small and peaceful: no fight.
- **Look.** A clearing with three canvas tents round a campfire with log seats: a sleeping tent, a lab tent
  (specimen jars, a map table, a lectern with field notes) and a supply tent. A lookout platform on stilts with a
  ladder, two fenced specimen pens, crates and barrels, a drying line, a parked hand cart, lanterns on poles.
- **Where.** Forest, jungle, savanna and plains, rare like Whale Island.
- **Who.** Nobody new this round (Kite is not an NPC in the pack yet; adding him needs a skin and lines).
- **Loot.** One chest in the supply tent, in the manner of Whale Island's: food, maps and paper, emeralds, a few
  Hunter items; a written book of field notes on the lectern.

## Attack on Titan: Cadet Corps Training Ground (`cadet_training_ground`)

- **What it is in the story.** The camp where the 104th trained for three years.
- **Kind.** A Titan site of the surface kind (as the Scout Regiment HQ and the supply outpost are): safe, no Titans.
- **Look.** A fenced parade yard with a flagpole and the instructor's platform; two long timber barracks with bunks;
  a mess hall with a chimney; an armoury shed. The aptitude rigs: tall timber A-frames with a harness hanging on
  chains. Behind the yard a training wood: four to six wooden Titan dummies, 7 to 12 blocks tall on timber frames,
  each with a padded nape to cut, plus straw targets and a cannon practice position.
- **Where.** Plains, forest and taiga, about as rare as the Scout Regiment HQ.
- **Who.** Nobody new this round.
- **Loot.** Chests in the armoury and the barracks, in the manner of the supply outpost: rations, gas, blades, a
  chance of cadet gear.

## As built (2026-12-04)

All three are in the `UpgradeArsenal/` working tree, uncommitted; the mod compiles. Previews:
`UpgradeArsenal/tools/preview/<id>.png`. None has been generated in a running game.

- **Yasohachi Bridge.** `DungeonKind.YASOHACHI_BRIDGE`, plan in `DungeonBuildBridge.java`, plot 48 x 56, y -12..10.
  Grade 2: level 5, cap 15, clear bonus 60; 40 curses plus the boss. In the `cursed_sites` set at weight 3 (the
  others 4). Floor chests `dungeon_grade_3`, sealed chest `dungeon_clear_grade_3` (the builder first gave it the
  Grade 1 clear table; lowered so a Grade 2 site never pays more than a Grade 1 school).
- **Kite's Survey Camp.** `HxhSite.KITE_CAMP`, look in `HxhDesigns4.java`, half width 16. Its own set with Whale
  Island's numbers. The field notes are a written book in the chest's loot table (`chests/hxh_kite_camp`): the
  Hunter site code cannot put a book on a lectern.
- **Cadet Corps Training Ground.** A jigsaw structure with one 47 x 17 x 47 template written by
  `tools/cadet_ground.py` (the older Titan templates were saved by hand). Its own set with the Scout Regiment HQ's
  numbers. Loot `chests/titan_cadet_barracks` and `chests/titan_cadet_armory`; scout gear stands in for cadet gear.
- Shared files: names in `lang/en_us.json`; rows in `StructureApart.TABLE` for `hxh_kite_camp` (22, 8),
  `cadet_training_ground` (25, 50, an estimate until the self-test measures it) and Bleach's `menos_rift` (16, 8);
  squad-map groups in `SquadPlaces.java`; the `titans` structure tag; `LootVarietyTest` expects 41 chest tables;
  originals of the new sets in `tools/structure_rates_baseline.json` (`kite_camp` keeps its separation).

## Still to do

- Run Upgrade Arsenal's self-test (`gradlew runSelfTest`); nobody has run it with these three sites.
- Commit on `bleach-addons`, build the jar, refresh the patch files (`Pack/upgradearsenal/README.md`), rebuild the pack.
- On the Bleach side the Menos Rift is switched on by four uncommitted pieces: `structure_set/menos_rift.json`,
  its row in `SiteApart.TABLE`, its line in `quest/StructureGuide.java` and in the `sites` structure tag.
- Compendium pages for the new places (Bleach: `tools/compat/build_compendium.py`; Upgrade Arsenal: a topic each).
- Planned for a later round, Bleach: Karakura High School, the Maggot's Nest, the Colossus Boneyard
  (`Design/Structures.md`, "Planned, not built").
