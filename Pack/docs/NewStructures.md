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

## Still to do when they are built

- Names, squad-map groups and a row each in `StructureApart.TABLE` (also the Bleach `menos_rift`, half 16).
- A new Upgrade Arsenal jar and patch files for the pack (`Pack/upgradearsenal/README.md`).
- Planned for a later round, Bleach: Karakura High School, the Maggot's Nest, the Colossus Boneyard
  (`Design/Structures.md`, "Planned, not built").
