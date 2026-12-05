# Upgrade Arsenal wildlife: passive mobs for Jujutsu Kaisen, Hunter x Hunter and Attack on Titan

Written 2026-12-04 from the owner's picks. **Built 2026-12-04** in the `UpgradeArsenal` working copy (modules
`Wild6Jjk`, `Wild6Hxh`, `Wild6Aot`): compiled, loaded by the self-test, not yet played, not committed. State and
what is left: `Pack/docs/Wildlife-HANDOFF.md`. The Bleach mobs of the same request
(Hell Butterfly, Spirit Koi, Rukongai Sweetfish) are in `Design/HollowRoster.md`, "Passive creatures".

These mobs belong in **Upgrade Arsenal** (`upgradearsenal:` ids), not in Bleach: Soul Reaper. They follow that mod's
own wildlife modules (`Wild1` to `Wild4`, `WildCrowKoi`): one COMMON class that registers the entities and items, a
GeckoLib entity class, biome-modifier JSON for natural spawns, a per-area cap checked in the spawn rule, and a
self-test. Suggested module name: `Wild6`.

Canon details (looks, names, the card number) are from memory. Check each against its wiki before modelling.

## The eight mobs

Health is in health points (20 = a player). Speed is the movement-speed attribute.

| Id | Name | Series | Source | Hitbox | Health | Attack | Speed | Category |
|---|---|---|---|---|---|---|---|---|
| `training_doll` | Training Corpse | Jujutsu Kaisen | Canon (Yaga's cursed-corpse dolls) | 0.6 x 1.0 | 20 | 3 | 0.20 | creature |
| `shrine_goldfish` | Shrine Goldfish | Jujutsu Kaisen | Original | 0.3 x 0.2 | 3 | 0 | fish | water ambient |
| `great_stamp` | Great Stamp | Hunter x Hunter | Canon (Hunter Exam, second phase) | 1.8 x 1.7 | 40 | 7 | 0.22 | creature |
| `foxbear` | Foxbear | Hunter x Hunter | Canon (Kon, Whale Island) | 1.3 x 1.4 (cub 0.7 x 0.8) | 40 | 7 | 0.28 | creature |
| `king_white_stag_beetle` | King White Stag Beetle | Hunter x Hunter | Canon (Greed Island card) | 0.4 x 0.3 | 6 | 0 | 0.20, flies | ambient |
| `swamp_master` | Master of the Swamp | Hunter x Hunter | Canon (the fish Gon lands on Whale Island) | 1.6 x 0.7 | 30 | 0 | fish | water creature |
| `supply_ox` | Supply Ox | Attack on Titan | Original | 1.4 x 1.6 | 40 | 0 | 0.17 | creature |
| `paradis_lobster` | Paradis Lobster | Attack on Titan | Canon-inspired (Nicolo's seafood) | 0.5 x 0.3 | 6 | 1 | 0.15 | water ambient |

## Jujutsu Kaisen

### Training Corpse (`training_doll`)

The id `cursed_corpse` is already taken by the relic ally (`Relics.CORPSE`), so this mob has its own id.

- **Look**: a squat stitched plush about a block tall, boxing gloves, a sewn mouth and button eyes. Sleeps with a snore bubble.
- **Where**: 2 or 3 placed at `jujutsu_high` when it generates. No natural spawn. A missing doll is replaced after 3 Minecraft days.
- **Behaviour**: asleep by default. It wakes when a player within 4 blocks sprints, jumps or attacks: one punch (3 damage, knockback), then it sits back down and sleeps after 5 seconds. It never chases.
- **Training**: right-click a sleeping doll to sit beside it. Stay 60 seconds without moving, taking damage or switching item and the doll stays asleep: a small renown reward, once per Minecraft day per player. Break the stillness and it punches you; the session ends. The reward size is the quest owner's number.
- **Drops**: 0 to 2 string and 0 to 1 white wool. No renown for killing it.

### Shrine Goldfish (`shrine_goldfish`)

- **Look**: a tiny fantail goldfish; three colours (orange, white-and-red, black).
- **Where**: ponds at `jujutsu_high`, `kyoto_gate` and `sunken_shrine`, placed with the structure in schools of 3 to 5. **Check first that those structures have water**; if one has none, skip it there. Cap: 8 within 24 blocks.
- **Behaviour**: schools near the surface. When a cursed spirit is within 16 blocks the school dives to the bottom and stays still: an early warning.
- **Bucket**: `shrine_goldfish_bucket`, keeps the colour. No food item; it drops nothing.

## Hunter x Hunter

### Great Stamp (`great_stamp`)

- **Look**: a boar twice the size of a Paradis Boar with a huge flat snout that covers most of its face, small eyes high on the head.
- **Where**: herds of 2 to 3 in taiga and swamp biomes (biome modifier, weight 8). The Paradis Boar already holds the forests and plains (`#minecraft:is_forest`, `#c:is_plains`), so the two do not share ground. One sure herd beside `hxh_exam_site`. Cap: 4 within 48 blocks (also at chunk generation, `WildHerd`).
- **Behaviour**: neutral. It grazes until hurt, or until a player sprints within 5 blocks; then it lowers its snout and charges in a straight line (1.8 times speed, 7 damage, knockback 3). It calms down after 10 seconds with no target.
- **Weak spot**: the snout is armour, the forehead is not. A critical hit (a falling strike) deals 3 times damage; every other hit deals half.
- **Drops**: 2 to 4 `great_stamp_pork` (3 hunger, 0.3), cooked to `roast_great_stamp` (10 hunger, 0.8). Breeds with carrots.

### Foxbear (`foxbear`)

- **Look**: a bear with a fox's muzzle, tall ears and a bushy tail; russet fur, cream chest. Cubs are round and big-eared.
- **Where**: one mother with one cub within 48 blocks of `hxh_whale_island`, placed with the structure. Rare natural spawn in forest biomes (pairs, low weight). Cap: 3 adults within 64 blocks.
- **Adults**: neutral. They attack whoever hurts them or hurts a cub within 16 blocks. Adults can never be tamed.
- **Cubs**: passive. Feed a cub a fish (any item in `#minecraft:fishes`) on 3 different Minecraft days, at most once a day, and it bonds to that player.
- **Bonded cub**: grows up after 2 more Minecraft days into a companion with 60 health. It follows, sits on right-click, and fights mobs that attack its owner. It never attacks players, in PvP or otherwise.
- **Drops**: 1 to 2 leather. A bonded Foxbear drops nothing.

### King White Stag Beetle (`king_white_stag_beetle`)

- **Look**: a palm-sized pearl-white stag beetle with long branching jaws.
- **Where**: only inside the `hxh_greed_island` site. It is not seen walking about.
- **Shaking it loose**: punching a log there has a 1 in 25 chance to drop one from the tree, at most once every 30 seconds per player. It lies on its back for 3 seconds, rights itself, then flies up and is gone after 20 seconds.
- **Catching it**: right-click it with an empty hand. It becomes its Greed Island Specified Slot card, given through `GreedIsland`'s own card code so the binder limit applies. The canon slot is number 53; **check that number, and whether the card table already has it**, before adding one.
- **Drops**: nothing when killed. The card is the reward, and it is an earned item: treat it like the other Greed Island cards in the Upgrader blacklist.

### Master of the Swamp (`swamp_master`)

- **Look**: a huge dark green fish with a wide whiskered mouth and a pale belly, far too big for its pond.
- **Where**: exactly one, in the pond at `hxh_whale_island` (the pond is 8 x 5 blocks and 3 deep, so the fish is long and low). It returns 3 Minecraft days after it is caught or killed.
- **Catching it**: it cannot be bucketed. Hook it with a fishing rod and reel in; each reel drags it toward the bank, and it pulls back between reels. Out of water for 2 seconds, it turns into the item `swamp_master`.
- **Item**: `swamp_master`, stacks to 1, a trophy fish. Cooked to `grilled_swamp_master` (12 hunger, 0.8). Killed in the water it drops only 1 to 2 raw cod.
- **Quest hook**: if the Hunter quest line has a Whale Island step, landing the fish can complete it. That is the quest owner's call.

## Attack on Titan

### Supply Ox (`supply_ox`)

- **Look**: a broad brown draught ox with a wooden yoke and two strapped crates, a Scout-green blanket under them.
- **Where**: 1 or 2 tethered at `scout_supply_outpost` and `scout_regiment_hq`, placed with the structure. No natural spawn.
- **Cargo**: 27 slots. Sneak and right-click to open. An ox found at a structure starts empty, so it is never a loot source.
- **Handling**: led with a lead; not rideable. Feed it wheat 3 times and it follows its feeder without a lead and never despawns. Slow, with knockback resistance 0.6.
- **Titans**: when a Titan is within 24 blocks it bellows (a warning you can hear) and refuses to walk toward it.
- **Breeding**: wheat. A calf carries no cargo until grown.
- **Drops**: its cargo, 1 to 2 leather, 1 to 3 raw beef.

### Paradis Lobster (`paradis_lobster`)

The seafood of this mod's Paradis. A lobster is not a fish, but it is the catch the series is remembered for.

- **Look**: a dark blue-green lobster with red-tipped claws.
- **Where**: walks the sea floor in ocean and beach biomes where the water is at most 12 deep, in groups of 1 to 3. Cap: 6 within 32 blocks.
- **Behaviour**: scuttles backward away from players. Picked up bare-handed out of water it pinches (1 damage); a bucket is safe.
- **Bucket**: `paradis_lobster_bucket`.
- **Drops**: 1 `raw_lobster` (2 hunger, 0.2), cooked to `boiled_lobster` (7 hunger, 0.8).

## Rules for all eight

- **Caps are part of the spawn rule**, as in `WildCrowKoi.crowSpawnOk`: count the same kind nearby and refuse above the cap.
- **Vanilla rates (patch 0031)**: land animals carry vanilla-like weights (Paradis Boar 10, Wall Stag 8, Great Stamp 8, Mountain Ram 6, Crane 6, Okapi 6, Bubble Horse 5, Foxbear 2) and groups of at most 4. A cap that counts animals sees nothing at chunk generation (a `WorldGenRegion` has no entities), so every land animal's rule ends with `WildHerd.room` or `WildHerd.gen`, which remembers the spawns of the session and holds a kind to its cap there too (4 within 32 blocks for boar, ram, stag and crane).
- **Server decides** bonding, training rewards, card gifts and the fishing fight. The client only animates.
- **Scaling**: none of these is a hostile mob (`Enemy`), so `Scaling` leaves them alone. Keep it that way for the Great Stamp and the adult Foxbear.
- **Art is hand-made**: GeckoLib models and textures drawn for this pack; nothing copied from official artwork.
- **Lang and guide**: an `entity.upgradearsenal.<id>` name for each, a spawn egg each, and a Grand Compendium entry. The Compendium has no Hunter x Hunter chapter yet (`compendium_topics_todo.md`).

## What the build settled

| Question | Answer |
|---|---|
| Do `jujutsu_high`, `kyoto_gate` and `sunken_shrine` contain water? | Only `sunken_shrine` does. The other two are dry (`JjkStructure.level` refuses wet ground), so Shrine Goldfish live only at the Sunken Shrine. A shrine with fewer than 3 gets a new school, at most every 3 days. |
| Is card 53 the King White Stag Beetle? | The `GreedIsland` table has 36 cards and the binder screen assumes numbers 1 to 36. The beetle gives card **No.018 "Iron Shell Coat"** instead; a card of its own needs a binder rework. |
| Critical-hit hook and fishing pull in 26.3? | `CriticalHitEvent` sets the Great Stamp's x3. The fish fight cancels the rod's right-click while the fish is hooked and has the server drag the fish (one pull per 8 ticks, 1 rod durability each). |
| Reward sizes | The doll's renown is `Wild6Jjk.TRAINING_RENOWN = 15`, a placeholder for the quest owner. No quest step for the fish yet. |

Other choices made while building:

- **Great Stamp** calms 10 s after the last provocation. The herd beside the Exam site is placed at most once every 3 days, and only when no Great Stamp is within 48 blocks.
- **Foxbear** cubs in the wild never grow up; only a bonded cub does. A different player feeding a cub restarts the day count. Forest pairs spawn as a mother and her cub.
- **Master of the Swamp** drops cod however it dies. The trophy is not in `#minecraft:fishes`; the grilled fish is.
- **Supply Ox**: the 3 wheat must come in a row from one player. A lead can still drag it toward a Titan; it only refuses to walk there itself. Oxen are placed once per structure and not replaced.
- **Training Corpse**: dolls stand only on the school's yard ground. The 3-day replacement clock starts when a doll dies.

## Still open

| Question | Why it matters |
|---|---|
| Which branch does this go on? `bleach-addons` holds only the patches Bleach needs. | Wildlife is unrelated to Bleach and probably wants its own branch off `main`. Owner's call. |
| Grand Compendium entries | None written. The Compendium has no Hunter x Hunter chapter yet. |
| Upgrader blacklist | The `swamp_master` trophy probably belongs on it. |
| Play test | Nothing has been seen in game: the bobber hitting the fish, the charge, the reel pull and the pond position are untested. |

## Four more Hunter x Hunter creatures (module `Wild7Hxh`, built 2026-12-04)

Added after the eight above, at the owner's request ("a few more passive mobs from hxh, use real references"). Each is
an animal that appears in the series under this name; the looks and habits were read off its Hunterpedia page
(sources: `Research/ResearchLibrary.md`, "Hunter x Hunter wildlife references"). Compiled, not played, not committed.
What to try: `ToTest/parts/hxh-more-passive-mobs.md`.

| Id | Name | Canon source | Hitbox | Health | Speed | Category |
|---|---|---|---|---|---|---|
| `bubble_horse` | Bubble Horse | Greed Island monster, card No. 585 (rank C) | 1.1 x 1.8 | 20 | 0.24, bolts at 2.1 times | creature |
| `hemotropic_butterfly` | Hemotropic Butterfly | Zevil Island, Hunter Exam fourth phase | 0.3 x 0.25 | 2 | flies | ambient |
| `small_billed_swan` | Small-billed Swan | Spinner Clow's "treasure" (Zodiac election arc) | 0.8 x 1.2 | 10 | 0.20, swims, flies at dawn | creature |
| `fisher_bird` | Fisher Bird | Zevil Island (the bird Gon learns from) | 0.4 x 0.45 | 4 | 0.25, flies | ambient |

### Bubble Horse (`bubble_horse`)

- **Look**: a slight horse in pale mint with a red zigzag blaze, a tube muzzle that flares like a blowpipe, bulging side eyes and a pale yellow-green cloud of a tail.
- **Where**: alone in `#minecraft:is_badlands`, `#minecraft:is_savanna` and `#minecraft:is_hill` (weight 5, 1 to 2). Cap: 2 within 64 blocks. One is kept beside the `GREED_ISLAND` site (8 blocks outside it), replaced 2 days after the last was placed if none is about.
- **Behaviour**: it notices a walking player at 9 blocks, a sneaking one at 6 blocks in front and 1.5 behind. It blows for 0.8 s, leaving a bubble cloud (radius 3, 6 s) between itself and the player, then bolts for 6 s. A player who enters the cloud without sneaking bursts it: a bang and Slowness IV for 2.5 s (canon: the pops are a diversion to cover its escape). It can blow again after 5 s.
- **Use**: right-clicked with an empty hand it turns into a Greed Island card of rank C or lower, like the stag beetle (the card table has no No. 585). Drops 0 to 1 leather. No food, no breeding.

### Hemotropic Butterfly (`hemotropic_butterfly`)

- **Look**: bright red-pink wings with dark red margins and tips, a red body, a dark head. Drawn at 0.6 of its model size.
- **Where**: `#minecraft:is_forest` and `#minecraft:is_jungle`, by day under open sky (weight 8, 1 to 2). Cap: 4 within 32 blocks. It fades at night unless named.
- **Behaviour**: any living, non-undead creature within 20 blocks below 80% health draws it; it flies there and sits on it, one butterfly plus one per 20% of health lost (canon: the worse the wound, the more gather; Gon follows one to the wounded Hisoka). It leaves above 90% health and scatters for 5 s when struck. Creative and spectator players do not count. While it sits it cannot be targeted, so blows reach its host.
- **Drops**: nothing.

### Small-billed Swan (`small_billed_swan`)

- **Look**: a white swan with a long, thin, pale tan bill and no black on the face.
- **Where**: `#minecraft:is_river`, `#minecraft:is_badlands`, `#c:is_swamp` (weight 6, 2 to 4), on water or on a bank within 4 blocks of it, and only where an ore block (`#c:ores`) lies within 12 blocks below, checked in a 3 x 3 grid of columns 3 blocks apart (canon: it lives only around certain mining areas). Cap: 4 within 48 blocks.
- **Behaviour**: swims, preens, walks the bank. Once a day at first light (day clock 23200 to 500, so sleeping does not skip it) each grown swan under open sky flies a circle of radius 10, 10 blocks up, out to the east and lands where it took off (canon: the flock flies into the sunrise every morning).
- **Drops**: 1 to 2 feathers. Breeds with wheat seeds or seagrass. No fall damage.

### Fisher Bird (`fisher_bird`)

- **Look**: a small round blue bird with a crest, a short dark beak, a pale face and belly. Drawn at 0.75 of its model size.
- **Where**: `#minecraft:is_river`, `#minecraft:is_forest`, `#minecraft:is_jungle`, `#c:is_swamp` (weight 8), on solid ground under open sky within 4 blocks of water. Cap: 3 within 32 blocks.
- **Behaviour**: perches, and every 15 to 35 s flies out over open water within 8 blocks, dives, and returns with a fish it holds for 8 s. A player who is not sneaking scares it off from 5 blocks; it lands 10 to 14 blocks away.
- **Use**: right-click it bare-handed (or strike it) while it holds the fish and the fish is yours: raw cod 7 times in 10, else raw salmon (canon: Gon learns to catch the bird at the moment it catches its prey).
- **Drops**: 0 to 1 feather.

Numbers are the constants at the top of `Wild7Hxh.java`. Models, textures and animations come from `UpgradeArsenal/tools/wild7_hxh/build.py`; eggs, loot tables, spawn tables, lang and guide entries from `gen_data.py` in the same folder.

## Two each for Attack on Titan and Jujutsu Kaisen (modules `Wild8Aot`, `Wild8Jjk`, built 2026-12-04)

Added at the owner's request ("Passive mobs for aot and jujutsu kaisen?"), two per series. Looks and habits were read
off the wikis (sources: `Research/ResearchLibrary.md`, "Attack on Titan and Jujutsu Kaisen wildlife references").
Compiled, not played, not committed. What to try: `ToTest/parts/aot-jjk-passive-mobs.md`.

| Id | Name | Series | Source | Hitbox | Health | Speed | Category |
|---|---|---|---|---|---|---|---|
| `okapi` | Okapi | Attack on Titan | Canon-inspired (the okapi-shaped Beast Titan) | 1.2 x 1.9 | 24 | 0.22, runs at 1.9 times | creature |
| `paradis_gull` | Paradis Gull | Attack on Titan | Canon scene (the bird that tightens Mikasa's scarf); species and name are ours | 0.5 x 0.5 | 5 | 0.22, flies | ambient |
| `kogane` | Kogane | Jujutsu Kaisen | Canon (the Culling Game shikigami) | 0.45 x 0.7 | 6 | flies | ambient |
| `takeru` | Takeru | Jujutsu Kaisen | Canon (Yaga's forest cursed corpse) | 0.6 x 1.05 | 12 | 0.22 | creature |

### Okapi (`okapi`)

- **Look**: horse-sized, long thick neck, big leaf-shaped ears, two short horns, large dark eyes, chocolate coat, pale grey cheeks, white stripes across the haunches and the tops of the legs, white lower legs with a dark band over each hoof.
- **Where**: 1 to 2 in `#minecraft:is_jungle` and `minecraft:dark_forest` (weight 6), on grass in daylight. Cap: 3 within 64 blocks.
- **Behaviour**: moves off from a walking player within 10 blocks (1.3 times its speed, 1.9 times when close) and panics at 2.0 times when hurt. A sneaking player, or one holding leaves, does not frighten it. Browses with its head down now and then.
- **Use**: follows and breeds with any leaves (`#minecraft:leaves`). Drops 1 to 2 leather.

### Paradis Gull (`paradis_gull`)

- **Look**: white, grey back and wings with black tips and a white trailing edge, a stout yellow bill with a red spot, a yellow ring round each dark eye, pink webbed feet. Drawn at 0.85 of its model size.
- **Where**: 1 to 3 in `#minecraft:is_beach`, `#minecraft:is_ocean` and `#c:is_stony_shores` (weight 10), on solid ground under the sky with water within 6 blocks. Cap: 4 within 48 blocks.
- **Behaviour**: rests and walks for 20 to 50 s, then climbs and soars in a circle (radius 7, 8 blocks up) over the nearest open water within 12 blocks for 15 to 30 s, and lands on dry ground with nobody near. A player who is not sneaking scares it up from 4 blocks.
- **Use**: a player with Mikasa's Scarf in the inventory does not scare it; a gull within 16 blocks flies over, lands a block in front of them and tugs the scarf (a message and hearts, at most once per 2 minutes per gull). Drops 0 to 2 feathers.

### Kogane (`kogane`)

- **Look**: a white skull with deep black sockets (a pale yellow spark in each) and a grin of square teeth, upright feathered wings swept out to a point at the sides of the head, a short ringed body with two stub arms, a thin black tail with one loop and a spade tip. Drawn at 0.8 of its model size.
- **Where**: 1 in `#minecraft:is_overworld` (weight 1), in open air under the sky within 5 blocks of the ground. Cap: 1 within 96 blocks.
- **Behaviour**: a wild one hovers about its spot. Right-clicked, it binds to that player (one each, checked within 48 blocks), becomes persistent, and follows at the shoulder; beyond 24 blocks it jumps to them. It does not change dimension.
- **Use**: it scores its player's kills within 48 blocks: 5 for a player, 1 for anything that is an `Enemy`; it announces each and says so when the total passes a multiple of 100. Right-click: the total. Sneak and right-click: withdraw, points forfeit. Its own player cannot hurt it. Drops 0 to 1 bone.

### Takeru (`takeru`)

- **Look**: a small pale yellow plush dog on two legs, big round head, pointed triangular ears, pink cheeks, a red tie with pale polka dots, black briefs.
- **Where**: 2 to 3 in `#minecraft:is_forest` (weight 2), on grass in daylight. Cap: 3 within 64 blocks. It does not despawn.
- **Behaviour**: toddles about, sits down for 10 to 25 s about once every 45 s, panics when hurt.
- **Use**: patted with an empty hand it cheers for 2.4 s; if that doll has not healed anyone for 2 minutes the player gets Regeneration I for 10 s. Drops 0 to 1 yellow wool.

Numbers are the constants at the top of `Wild8Aot.java` and `Wild8Jjk.java`. Models, textures and animations come from `UpgradeArsenal/tools/wild8/build.py`; eggs, loot tables, spawn tables, lang and guide entries from `gen_data.py` in the same folder.
