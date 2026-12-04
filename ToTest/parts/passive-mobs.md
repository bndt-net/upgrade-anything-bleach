# To test: passive wildlife (4 December 2026)

Eleven passive creatures, none of them played yet. Eight are in Upgrade Arsenal, three in the Bleach mod. Every one has a spawn egg in creative, and `/summon upgradearsenal:<id>` or `/summon bleachmod:<id>` works too. `/time add 24000` skips one Minecraft day where a test needs days to pass.

Riskiest first.

## 1. Master of the Swamp (`swamp_master`)

- Get there: `/locate structure upgradearsenal:hxh_whale_island`, then find the pond on the island.
- Expect: exactly one huge dark green fish in the pond, long and low, fully under water.
- Cast a fishing rod at it and right-click to reel. Each reel drags it toward the bank and it pulls back between reels. The rod loses durability with each pull.
- Once it has been out of the water for 2 seconds it becomes the item "Master of the Swamp". Cook it: Grilled Master of the Swamp.
- A water bucket on it does nothing.
- Failure: no fish or no pond, the pond in the wrong place or cut into the island's buildings, the bobber passing through the fish, reeling that never moves it, the fish flopping on land without turning into the item, or the fish stuck half out of the water.

## 2. Great Stamp (`great_stamp`)

- Get there: taiga or swamp biomes (herds of 2 to 4), or beside `upgradearsenal:hxh_exam_site`, or the spawn egg.
- Expect: a boar about twice the size of a Paradis Boar with a huge flat snout. It grazes and ignores you while you walk.
- Sprint within 5 blocks, or hit it: it lowers its snout and charges in a straight line, hits hard and knocks you back. It calms down about 10 seconds after you stop bothering it.
- Hit it normally with a sword: about half damage. Jump and hit it while falling (a critical hit): about three times damage.
- Feed two of them carrots: a piglet. It drops Great Stamp Pork; cook it to Roast Great Stamp.
- Failure: it attacks unprovoked, never charges, the charge passes through you or never ends, critical hits do no more than normal hits, or the model looks far bigger than the space it blocks.

## 3. Foxbear and cub (`foxbear`)

- Get there: within about 48 blocks of `upgradearsenal:hxh_whale_island` (one mother and one cub), rarely in forests (always a mother with a cub), or the spawn egg for an adult. The egg cannot make a cub; for one away from the island use `/summon upgradearsenal:foxbear ~ ~ ~ {Age:-24000}`.
- Look first: the adult was rebuilt after the first one "looked weird" and the rebuild has not been judged in game. It should read as a bear with a fox's muzzle, tall ears, russet fur, a cream chest and a bushy tail. From dead ahead, check the black nose over the cream chin does not look like an open mouth.
- Hit the cub: the mother attacks you. Hit the mother: she attacks you. Leave them alone: neither attacks.
- Feed the cub a fish (cod, salmon), once a day on 3 different days. On the third it bonds (hearts). Feeding twice in one day should not count twice.
- A bonded cub grows up after 2 more days. The grown one follows you, sits on right-click, and fights mobs that attack you. It never attacks a player.
- Try to tame an adult with fish: nothing happens.
- Failure: the mother ignores an attack on her cub, a cub that bonds in one day or never bonds, a bonded Foxbear that attacks players, or an adult whose head pokes through a 2-block ceiling it can walk under.

## 4. Supply Ox (`supply_ox`)

- Get there: `/locate structure upgradearsenal:scout_supply_outpost` or `upgradearsenal:scout_regiment_hq` (1 or 2 tethered there), or the spawn egg.
- Expect: a broad brown ox with a yoke, two crates and a green blanket.
- Sneak and right-click: a 27-slot cargo screen. An ox found at a structure is empty. Put items in, close, reopen: they are still there. Kill it: the cargo drops.
- Feed it wheat 3 times in a row: it follows you with no lead. A lead works too. You cannot ride it.
- Bring a Titan within 24 blocks: the ox bellows and will not walk toward the Titan on its own.
- Breed two with wheat: the calf has no crates and no cargo screen until grown.
- Failure: cargo lost on reopening or on relog, the screen opening on a calf, the ox walking at a Titan, no bellow, or a dying calf that floats above the ground.

## 5. Training Corpse (`training_doll`)

- Get there: `/locate structure upgradearsenal:jujutsu_high`; 2 or 3 dolls stand in the school yard. The spawn egg works for the look and the punch.
- Expect: a squat stitched plush with boxing gloves, asleep, with a snore bubble.
- Sprint, jump or swing a weapon within 4 blocks: it wakes, punches you once (light damage, knockback), then sits down and sleeps again after about 5 seconds. It never chases.
- Right-click a sleeping doll to sit beside it. Stay still for 60 seconds, holding the same item: you get a small renown reward. A second try the same day gives nothing.
- Move, change item or take damage during the 60 seconds: it punches you and the session ends.
- Failure: the punch does no damage, the doll chases you, the reward comes twice in a day or not at all, or you cannot get up after sitting.

## 6. King White Stag Beetle (`king_white_stag_beetle`)

- Get there: `/locate structure upgradearsenal:hxh_greed_island`. Punch logs inside the site; about 1 punch in 25 shakes a beetle loose, at most once every 30 seconds. The spawn egg is quicker.
- Expect: a pearl-white stag beetle. Shaken loose, it lies on its back for 3 seconds, rights itself, flies up, and is gone after about 20 seconds.
- Right-click it with an empty hand: it becomes Greed Island card No.018 "Iron Shell Coat" in your binder. (A card of its own is not built; that is a known choice, not a failure.)
- Failure: beetles dropping from logs outside the site, no card, a card given when the binder should refuse it, or a beetle that stays forever.

## 7. Shrine Goldfish (`shrine_goldfish`)

- Get there: `/locate structure upgradearsenal:sunken_shrine`. They live only there (the other Jujutsu sites have no water).
- Expect: a school of 3 to 5 tiny fantail goldfish near the surface, in three colours: orange, white-and-red, black.
- Bring a cursed spirit within 16 blocks: the school dives to the bottom and stays still.
- Bucket one, release it elsewhere: same colour.
- Failure: fish spawned in the walls or outside the water, all one colour, no dive, or a bucketed fish that changes colour.

## 8. Paradis Lobster (`paradis_lobster`)

- Get there: shallow ocean and beaches (water up to 12 deep), in groups of 1 to 3 on the sea floor.
- Expect: a dark blue-green lobster with red-tipped claws that walks on the bottom and scuttles backward away from you.
- Pick it up with a water bucket: Bucket of Paradis Lobster. Right-click one out of water with a bare hand: it pinches (half a heart).
- It drops Raw Lobster; a furnace, smoker or campfire makes Boiled Lobster.
- Failure: lobsters swimming at the surface, drowning, crowding a beach (more than about 6 close together), or dying on land within seconds.

## 9. Hell Butterfly (`bleachmod:hell_butterfly`)

- Get there: Soul Society by day, under open sky (`/execute in bleachmod:soul_society run tp @s ~ 120 ~` if you have no gate).
- Expect: black swallowtail butterflies with a thin crimson-purple wing edge, 1 or 2 at a time, fluttering low and perching on lanterns, flowers and fence tops. They leave at night.
- Hold the Hell Butterfly item: a butterfly within 8 blocks follows and circles you.
- Open a Senkaimon, in any dimension: 3 butterflies circle above the top of the gate while you are within 32 blocks. Close the gate or walk away: they leave within about 5 seconds.
- Kill one: it drops nothing. A bottle, bucket or net does nothing.
- Failure: swarms (more than about 6 in view), butterflies inside the gate opening, escorts left behind after the gate closes or after a relog, or any way to get the Hell Butterfly item from one.

## 10. Spirit Koi and Rukongai Sweetfish (`bleachmod:spirit_koi`, `bleachmod:rukon_ayu`)

- Get there: ponds in Soul Society, both biomes.
- Expect: the ponds exist and hold water at least 2 deep. Koi are fat and slow, alone or in pairs, in red-and-white, gold, and rarely all white. Sweetfish are slim, silver-olive, in schools of 3 to 6, and scatter when you sprint past.
- Stand still on the bank: koi come to the surface.
- Bucket each kind and release it: a koi keeps its pattern.
- Fish with a rod in Soul Society: Sweetfish often, Spirit Koi sometimes.
- Cook them: Grilled Spirit Koi (furnace, smoker or campfire), Salted Sweetfish (campfire or smoker only).
- Failure: no ponds, fish on dry land or in the open sea of the dimension only, ponds packed with fish, or a furnace recipe for Salted Sweetfish.

## 11. All eleven at game size

- Use the spawn eggs side by side on flat ground and walk around each one.
- Expect: each stands on the ground, faces the way it walks, and its walk, idle and death animations play.
- Known and small: the Foxbear is a little taller than the space it blocks, the Training Corpse's gloves stick out a little wider, the Supply Ox is a little wider.
- Failure: a creature sunk into or floating above the ground, walking backward or sideways (the lobster's backward scuttle is meant), a black-and-purple texture, or a frozen pose.

## 12. Compendium and names

- Open the Grand Compendium, Bestiary, Wildlife: the eight Upgrade Arsenal creatures and their items have entries with a place listed, not "found everywhere".
- Hover each new item and look at each creature's name: real names, no `item.upgradearsenal...` text.
