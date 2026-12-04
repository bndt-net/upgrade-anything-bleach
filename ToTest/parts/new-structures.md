# Four new structures, one per anime (for the version after `v0.1.0-preview4`)

Nothing here has been walked through in the game. Both mods compile, the Bleach loot table passes the id check,
and each site was only looked at in offline preview pictures: `ModSource/tools/preview/structures/menos_rift.png`
(with `slope/` and `seed2/` variants) and `UpgradeArsenal/tools/preview/<id>.png` for the other three. The three
Upgrade Arsenal sites also need a new Upgrade Arsenal jar in the pack before they exist in the game.

Only chunks generated after this version can hold them: use a new world, or fly to land nobody has visited.

Fastest way to see one: `/locate structure <id>` and teleport. For the Menos Rift you can also place a Test
Instance Block, pick `bleachmod:site/menos_rift` and run it, which builds the site on the spot; `/test` lays it
out in its gallery too.

## Menos Rift (`menos_rift`, Overworld)

- Get there: `/locate structure bleachmod:menos_rift`, any land biome. Go in Creative first: a Gillian lives here.
- Should happen: a round scorched crater about 22 blocks across with a rubble rim and burnt stumps, and over it
  a thin black tear hanging in the sky that you can see from far off. A Gillian stands in the crater and one or two
  ordinary Hollows wait on the rim. At the bottom: a sword stand, a torn banner, a lit spirit lantern and the chest.
- Chest: Menos Shards, Hollow Fragments, Kan; often a Garganta Shard, sometimes a Shihakusho piece or an Asauchi.
- Failure: fire or lava spreading from the crater, the Gillian stuck inside blocks or missing, the rift reading as
  a floating lump of blocks instead of a tear, the crater edge standing as a wall on sloping ground, water pouring in.
- Say also: whether a Gillian this early (Overworld) is too much, and whether the rift should do anything when used.

## Yasohachi Bridge (`upgradearsenal:yasohachi_bridge`, Jujutsu Kaisen, Overworld)

- Get there: `/locate structure upgradearsenal:yasohachi_bridge`. It is a cursed site (Grade 2); go in Creative first.
- Should happen: a grey road with a bridge about 46 blocks long over a gorge the site dug itself, a thin stream in
  the bed, two concrete piers, rusted rails with a torn gap, two dead lamp posts and one that flickers, a warning
  sign, flowers and candles at the rail, a white car left at one end. Under the bridge a culvert with a torn grate
  leads into a low cave: a mouth chamber, a west and an east gallery full of the victims' things, and the boss room.
- Stepping onto the deck over the gorge, or going below ground, wakes the site. Curses spawn; the boss is the
  Yasohachi Bridge Curse. Three floor chests (behind the car, one in each gallery) and the sealed chest in the boss
  room, which opens when the site is cleared.
- Failure: the stream spilling down the gorge or flooding the cave, the gorge ending in a sheer wall at the plot
  edge, the bridge or road hanging over a slope, curses too big for the low tunnels and stuck, no way from the
  bank into the culvert, the sealed chest opening before the boss is dead.
- Say also: whether it is too easy or too hard for a Grade 2 (level 5, about 40 curses), and whether the sealed
  chest's loot (same table as the Grade 3 school's) feels right.

## Kite's Survey Camp (`upgradearsenal:hxh_kite_camp`, Hunter x Hunter, Overworld)

- Get there: `/locate structure upgradearsenal:hxh_kite_camp` in forest, jungle, savanna or plains.
- Should happen: a clearing with a campfire and log seats, a large white lab tent (map table, specimen bench,
  lectern, a porch), a sleeping tent (orange or light blue), a grey supply tent, a lookout on stilts with a ladder
  and an orange flag, two fenced pens, a drying line, a hand cart, lanterns on poles. Nothing attacks you here.
- Chest: in the supply tent. Food, maps, a compass or spyglass, emeralds, Hunter coins, and always the written
  book "Survey Field Notes" by Kite. Read it: five pages, nothing cut off at the page edge.
- Failure: a tent that is a solid wool box or has no way in, the guy ropes (tripwire) tripping something, the
  ladder not reaching the lookout deck, the camp sitting on a square slab of dirt or half in the air on a slope,
  trees growing through tents, the book missing or blank.

## Cadet Corps Training Ground (`upgradearsenal:cadet_training_ground`, Attack on Titan, Overworld)

- Get there: `/locate structure upgradearsenal:cadet_training_ground` in plains, meadow, forest or taiga.
- Should happen: a fenced camp 47 blocks square: a parade yard with the instructor's platform and a flagpole, two
  aptitude rigs (tall A-frames with a harness on chains), two barracks with bunks, a mess hall with a kitchen and a
  smoking brick chimney, an armoury shed, a hay shed, a main gate with flags. Behind it a wood with five wooden
  Titan dummies 7 to 12 blocks tall, each with a hay-and-wool pad on the back of the neck; three have a deck and
  ladder at nape height. Straw targets and a practice cannon. No Titans, nobody living here.
- Chests: two in the barracks (rations, gas or a blade, by chance scout clothing) and two in the armoury (blades,
  gas, broken ODM gear, by chance a cloak or ODM gear).
- Failure: the whole camp floating on a pad or sunk in a hillside, flags or lamps showing as missing-texture
  blocks, a dummy missing its head or nape pad, doors that open into a wall, the campfire on the chimney setting
  the roof alight, an empty chest.
- Say also: whether the dummies should react when the nape is cut (they are plain blocks now).

## Also (Menos Rift)

- The handbook's Structures tab lists the Menos Rift with a picture item, rarity, guards and loot.
- The Reiraku compass can be set to it.
- With the squad map open it shows with the den icon.

## Skill tree changes made in this session (2026-12-04, after `v0.1.0-preview4`)

Compiled only; not seen in the game.

- Inventory (E), Survival and Creative: there is no "Skills" icon at the left edge any more. The tree opens with K.
  Failure: the icon is still there, or a gap or stray glow where it was.
- Skill tree (K) with a role, in Creative: two tabs only, "COMMON TREE" and your own role's branch (as a Hollow:
  "HOLLOW BRANCH"). The Disciplines list on the right shows the four arts, Cross-Art and your own branch, nothing of
  the other roles. This replaces "In Creative: five tabs" in `create-style-multiblock.md` (Hollow role, skill tree).
  Failure: another role's tab or row shows, your own branch's row is missing, or keys 1 and 2 do not switch tabs.
- Creative with no role at all (`/bleach reset`, or awakened and undecided): all five tabs still show.
