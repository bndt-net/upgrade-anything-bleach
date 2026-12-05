# Hollow roster (20)

Five per class. Stats here are the single source of truth; the code table in `ModSource/src/main/java/com/bleachmod/entity/HollowKind.java` must match.

All Hollows: white skull-like mask, a Hollow hole in the body, hostile to players and villagers. Menos classes fire Cero.

Every Cero (the Hollows', the Espada's and a masked player's) carves a crater where it lands (a mob's only under mob griefing): radius 2 red, 3 green, 4 black, up to 5 from a Gillian (Balance.md section 10, "Cero craters").

## Tier 1 — Hollow (Overworld at night, Hueco Mundo dunes)

| Id | Name | Body plan | Look | Signature |
|---|---|---|---|---|
| `fishbone_d` | Fishbone D | Hunched biped, long arms | Dull green body, fish-skeleton mask with jagged teeth | Skull Cleaver: overhead slam, a shock 4 blocks ahead throws up whoever stands on it |
| `hexapodus` | Hexapodus | Six-legged crawler | Dark purple-brown body, round mask, spindly legs | Skitter Leap: coils, arcs at the target, six legs stab around the landing |
| `acidwire` | Acidwire | Serpent tail, humanoid torso | Brown-green scales, horned skull mask, clawed arms | Acid Spray: an arcing glob; a poison pool where it lands (4 s) |
| `shrieker` | Shrieker | Winged flier, squat | Olive body, bat wings, wide-grin mask with tuft | Detonating Screech: lobs three leeches, then a screech bursts them all at once |
| `grand_fisher` | Grand Fisher | Huge shaggy biped | Brown fur all over, round grinning mask, lure on head | Hair Lash: hair shoots out 12 blocks, wraps the first thing it meets and drags it in (a wall stops it) |

## Tier 2 — Gillian class (Hueco Mundo, Menos Forest)

Canon Gillians nearly all look alike, so this tier is the standard Gillian, two mask variants, and two giant-class Hollows.

| Id | Name | Body plan | Look | Signature |
|---|---|---|---|---|
| `gillian` | Gillian | Towering biped (about 12 blocks) | Black cloak body, white mask with long pointed nose, white spike collar, white hands and feet | Red Cero from the mouth (its only move besides the stomp of its walk) |
| `forest_gillian` | Menos Forest Gillian | Towering biped | As Gillian, mask with downturned jaw; grey-black cloak | Quake Stomp: a ring of cracks 6 blocks out from the body, knock-up; also a red Cero |
| `evolving_gillian` | Evolving Gillian | Towering biped | As Gillian, unique horned mask with red markings | Tongue Spear: the tongue stabs up to 10 blocks out and heals it; red Cero more often; eats other Hollows to heal |
| `hooleer` | Hooleer | Colossal blob | Black mass, one huge eye, small mask above | Abyssal Breath: a cone of black fog 14 blocks long that withers; spawns Gillians |
| `runuganga` | Runuganga | Colossal torso rising from sand | White sand body, flat mask | Sand Grab: a hand of sand rises under the target, holds and drags it in; takes extra damage in water/rain |

## Tier 3 — Adjuchas class (Hueco Mundo)

| Id | Name | Body plan | Look | Signature |
|---|---|---|---|---|
| `adjuchas_grimmjow` | Grimmjow (Adjuchas) | Panther quadruped | White armoured panther, pale blue eyes | Panther Pounce: a flat spring that knocks the target down, then three rapid bites |
| `adjuchas_shawlong` | Shawlong (Adjuchas) | Tall thin biped | White bone armour, long tapering mask | Reaching Rake: one claw arm swept through 120 degrees, 5 blocks out; cuts bleed |
| `adjuchas_yylfordt` | Yylfordt (Adjuchas) | Bull quadruped | White armoured bull, long horns | Bull Charge: paws the ground, then runs straight through everything in the way |
| `adjuchas_apacci` | Apacci (Adjuchas) | Deer quadruped | White deer, antlers | Buck Kick: spins and kicks with both hind legs, big knockback and a stagger; red Cero from between the antlers |
| `adjuchas_sung_sun` | Sung-Sun (Adjuchas) | Serpent | Long white snake, pink markings | Constrict: coils round the target, holds it 2 s, crushes every half second, poisons; lets go if she is hit hard |

## Tier 4 — Vasto Lorde class (rare bosses, Hueco Mundo)

Each boss has a regular attack and two signatures (`Design/MobAttacks.md` section 4), each with its own cooldown; it never uses the same signature twice in a row while the other is ready.

| Id | Name | Body plan | Look | Regular attack | Signature (`attack.special`) | Signature 2 (`attack.special2`) | Cero |
|---|---|---|---|---|---|---|---|
| `vasto_harribel` | Harribel (Vasto Lorde) | Humanoid | White bone armour, shark-fin shoulder, broad blade arm, blonde hair | Blade-arm cut | Ola Azul: a crescent of water runs 18 blocks along the ground | Cascada: a torrent drops where the target stood (ring first) | none |
| `vasto_baraggan` | Baraggan (Vasto Lorde) | Humanoid | Crowned skeleton, dark fur-trimmed cloak, gold chains | Axe swing | Respira: a cone of miasma, Wither II, wears armour | Senescencia: Slowness III and Mining Fatigue II for 5 s within 8 blocks | none (and a faint aging aura) |
| `vasto_ulquiorra` | Ulquiorra (Vasto Lorde) | Winged humanoid | All-white body, black bat wings, mouthless mask | Hand thrust | Black Wing Dive: rises, dives through the target | Luz de la Luna: a green javelin | green, from the fingertip; flies |
| `vasto_white` | White | Humanoid | Black armoured body, white horned mask, blade arm, hole in chest | Blade-arm cut | Blade Rush: 12 blocks blade first | Kill Sweep: a full spin, 4 blocks | crimson, from between the horns |
| `vasto_horned` | Horned Hollow | Humanoid | White body, red fur at neck/wrists/ankles, long orange hair, horned mask with black stripes | Sword cut | Sonido Strike: reappears behind the target and cuts | Thrown Blade: 7 blocks out on its chain and back, hits both ways | black-red, from between the horns |

## Passive creatures (Soul Society wildlife)

**Status: built 2026-12-04 (owner's picks); compiled and load-checked, not yet played in game.** Code: `entity/Wildlife.java`, `HellButterflyEntity`, `SpiritKoiEntity`, `RukonAyuEntity`; every number in `entity/WildlifeStats.java`. Looks were drawn from memory and have not been checked against the wiki.

These are not Hollows: no mask, no Hollow hole, no `HOLLOWS` tag, no spirit XP, no Kan, no mask trophy, no encounter. Hollows ignore them. Killing a Hell Butterfly counts toward the grudge counter like any passive animal (`Expansion.md`, grudge rule); the fish, like vanilla fish, do not.

| Id | Name | Body plan | Look | What it is for |
|---|---|---|---|---|
| `hell_butterfly` | Hell Butterfly | Small flier | Black swallowtail, thin crimson-purple edge on each wing | Ambient life in Soul Society; an escort that circles a lit Senkaimon; a signpost toward a Senkaimon Shrine |
| `spirit_koi` | Spirit Koi | Fish | Fat pond koi with a faint pale sheen; three patterns: red-and-white, gold, and a rare all-white "Kuchiki" (1 in 20) | Pond fish: food, bucketable, decoration |
| `rukon_ayu` | Rukongai Sweetfish | Small schooling fish | Slim silver-olive fish with a yellow spot behind the gill | The common food fish of Rukongai: schools of 3 to 6 |

### Hell Butterfly

The entity shares its name with the item `bleachmod:hell_butterfly` and is separate from it.

- **Never a source of the item.** It cannot be caught, bottled, netted or bucketed, and it drops nothing. The Hell Butterfly item stays earned (discipline 10; sources in `Progression.md` and `Structures.md`).
- **Natural spawn**: Soul Society only, both biomes, by day, under open sky, 1 or 2 at a time, spawn weight 10. Caps: no spawn while 6 are within 48 blocks, or 12 within 128. Butterflies take no slot in the vanilla ambient mob cap, so they can never crowd out Plus souls. (Plus souls once filled the whole ambient cap; `Balance.md` finding 2.)
- **Gate escort**: a lit Senkaimon, in any dimension, keeps 3 butterflies circling above its lintel (3.25 blocks over the top of the opening, clear of a Reishi Converter) while a player is within 32 blocks. They leave when the gate closes, or 5 seconds after the last player moves away. They do not count toward the caps, and one that is saved with its chunk removes itself when it loads. When a player stands near two lit gates, only the nearer one is escorted.
- **Signpost**: a wild butterfly within 96 blocks of a `senkaimon_shrine` drifts toward it. The shrine is looked up once, when the butterfly spawns.
- **Behaviour**: flutters 1 to 3 blocks above the ground, perches on Spirit Lanterns, flowers and fence tops with wings slowly folding. Follows and circles a player within 8 blocks who holds the Hell Butterfly item. Never flees and never attacks.
- **Despawn**: like a vanilla ambient mob; wild ones leave at night.

### Fish

- **Water**: both fish spawn in water at least 2 deep in `rukongai_plains` and `rukongai_hills`, never below Y 50. Soul Society has sea level 62 with water as its fluid; **the World lane must confirm the terrain actually dips below it**, and add a pond feature if it does not.
- **Caps**: no spawn while 8 Spirit Koi are within 32 blocks, or 12 Sweetfish within 32 blocks. Spawn weights: koi 10, Sweetfish 15.
- **Strong players**: a player whose spiritual pressure is far above a fish's makes it flee like any weak mob (`SpiritPressure`), so koi do not surface for them unless they sneak.
- **Spirit Koi** swim slowly alone or in pairs and come to the surface near a player who stands still on the bank. **Sweetfish** school and scatter from a sprinting player.
- **Buckets**: `spirit_koi_bucket` (keeps the pattern) and `rukon_ayu_bucket`. Bucketed fish never despawn.
- **Fishing**: both raw fish join the fishing loot in Soul Society (fish pool: Sweetfish weight 60, Spirit Koi 15, beside the vanilla fish).
- **Food** (hunger / saturation modifier; plain food, no Reiatsu, so it cannot stand in for Soul Candy):

| Item | From | Hunger | Saturation |
|---|---|---|---|
| `spirit_koi` | Spirit Koi drop (1) | 2 | 0.1 |
| `grilled_spirit_koi` | smelt, smoke or campfire | 6 | 0.8 |
| `rukon_ayu` | Sweetfish drop (1) | 1 | 0.1 |
| `salted_ayu` | campfire or smoker | 5 | 0.6 |

All four are ordinary crafted food: craftable, and left in the Upgrader catalogue (`Pack/README.md`).

### Who builds what

| Lane | Work |
|---|---|
| Creature Engineer | The three entities, their spawn rules and caps, the gate escort, buckets, food items, recipes, loot tables, lang entries in `tools/lang/entity.json` |
| Modeler | `hell_butterfly`, `spirit_koi`, `rukon_ayu` models, animations and textures (the koi patterns are three textures on one model) |
| World Builder | Confirm or add water in Soul Society; tell the Creature lane when a Senkaimon lights and closes |
| Test Engineer | Nothing to do: the gallery finds new entities from the registries |

The other three series' wildlife (Jujutsu Kaisen, Hunter x Hunter, Attack on Titan) lives in Upgrade Arsenal, not in this mod: `Pack/docs/Wildlife.md`.

## Progression

See [Progression.md](Progression.md). Spirit XP per kill: Hollow 25, Gillian 100, Adjuchas 250, Vasto Lorde 1500, times a per-kind scale for long fights (Grand Fisher, Hooleer and Runuganga 3, Evolving Gillian 1.5, Horned Hollow 2; `HollowKind.xpScale`).

Roars (`HollowKind`): a Gillian-class or stronger Hollow's roar slows players within 10 blocks (Slowness I for 2 s; Takuan halves it).

## Spawning

**Overworld**: vanilla night spawning, tier 1 only, open sky, not in mushroom fields or the deep dark. Weights beside the vanilla monsters: Fishbone D 20, Hexapodus 20, Acidwire 16, Shrieker 12, Grand Fisher 2. Soul Society and the Dangai: no Hollows.

**Spawning in Hueco Mundo** (`entity/HollowSpawns.java`, every number in `entity/SpawnStats.java`). The vanilla spawner places no Hollows here; a director sends groups to each player instead.

- **Cadence**: each player is looked at once a second. After a group arrives the next one waits a random time: dunes 45 to 75 s, rocklands 30 to 55 s, Menos Forest 60 to 100 s (calmed 2026-12-03: "the hollows are spawning too frequently"). The first group comes no sooner than 20 s after arriving. The wait is divided by the master rate (`hollowSpawnRate`, default 1.0) and by the Quincy balance multiplier.
- **Groups**: dunes 2 to 3 ordinary (tier 1) Hollows; rocklands 2 to 4; Menos Forest one Gillian-class Hollow alone (2 ordinary Hollows inside the calm radius). An Adjuchas comes with 1 or 2 ordinary followers. A colossus (Hooleer, Runuganga) comes alone. Ordinary picks use the weights Fishbone D 20, Hexapodus 20, Acidwire 16, Shrieker 12, Grand Fisher 2; Gillian-class picks Gillian 40, Menos Forest Gillian 30, Evolving Gillian 10.
- **Caps** (every Hollow counts, whoever spawned it, so players standing together share one budget): no group while the near count (48 blocks around, 32 up and down) is at the zone cap (dunes 8, rocklands 10, Menos Forest 5), while 12 Hollows are within 80 blocks (hard cap), or while 4 Hollows are already fighting the player. Dimension ceiling: 12 loaded Hollows per player in Hueco Mundo, never more than 40.
- **Danger bands**, by horizontal distance from where the player arrived in Hueco Mundo (reset each time they come back): calm 0 to 128 blocks (only Fishbone D, Hexapodus, Acidwire and Shrieker), band 1 to 400, band 2 to 900, band 3 beyond. The Menos Forest below Y -24 counts one band deeper. Chance a group is something bigger, per band 0 / 1 / 2 / 3:

| Zone | Adjuchas leader | Colossus | Gillian-class |
|---|---|---|---|
| Dunes | 0 / 0 / 5% / 10% | 0 / 0 / 3% / 6% | never |
| Rocklands | 0 / 15% / 25% / 35% | never | never |
| Menos Forest | 0 / 15% / 25% / 35% | never | 0 / 60% / 55% / 50% |

- **Vasto Lordes** never spawn as ambient Hollows. In band 3 each group roll has a 1% chance to be a lone Vasto Lorde encounter instead, at most once per player per 20 minutes and never within 256 blocks of another Vasto Lorde. Named Arrancar are never spawned by the director.
- **Placement**: 24 to 44 blocks away, within 110 degrees of straight behind the player; on the surface only under open sky (never inside a roofed building) and within 20 blocks of the player's height; underground on a cavern floor out of the sky. Group members stand within 4 blocks of the leader. Never within 16 blocks of a Reishi Lamp. A Gillian-class or bigger Hollow never spawns within 40 blocks of another.
- **Despawn**: an ambient Hollow with no target, older than 30 s and more than 64 blocks from every player leaves with 1 chance in 10 per second (vanilla also removes it past 128 blocks, and at random past 32 blocks after 30 s idle). Vasto Lordes and persistent (quest, structure, lured) Hollows never despawn.
- **Players Hollows cannot notice** (pressure rating below 5, not Creative) get no spawns: the director and the tide skip them, and an Overworld Hollow spawns only where the nearest player within 128 blocks is one Hollows hunt. Hollows that are there anyway (another player's, structures) ignore them, cannot touch them and are not shown to them at all (`Expansion.md` section 2).
- **Hollow tide**: ambient groups pause and tide packs replace them (`Dimensions.md`, "The Hollow tide").

## Size and strength

Hitbox is width x height in blocks; models are built to this size (16 pixels = 1 block). Horns, wings, hair, cloaks and tails may reach outside the hitbox. Health is in half-hearts. An ordinary Hollow must be beatable with iron gear.

| Id | Hitbox | Health | Attack | Armour | Speed | Notes |
|---|---|---|---|---|---|---|
| `fishbone_d` | 2.0 x 2.6 | 40 | 6 | 2 | 0.26 | |
| `hexapodus` | 1.8 x 1.4 | 30 | 5 | 2 | 0.34 | leaps |
| `acidwire` | 1.2 x 2.6 | 45 | 6 | 4 | 0.25 | acid spray |
| `shrieker` | 1.4 x 1.6 | 30 | 5 | 0 | 0.30 | flies, leech screech |
| `grand_fisher` | 2.8 x 2.8 | 80 | 9 | 6 | 0.24 | rare |
| `gillian` | 4.0 x 10.0 | 200 | 14 | 8 | 0.18 | Cero |
| `forest_gillian` | 4.0 x 9.0 | 180 | 13 | 8 | 0.20 | Cero, stomp, caverns |
| `evolving_gillian` | 4.0 x 10.5 | 260 | 16 | 10 | 0.22 | faster Cero, tongue |
| `hooleer` | 8.0 x 9.0 | 500 | 18 | 10 | 0.10 | rare, spawns Gillians |
| `runuganga` | 6.0 x 8.0 | 450 | 20 | 12 | 0.12 | rare, weak to water |
| `adjuchas_grimmjow` | 1.4 x 1.4 | 320 | 14 | 12 | 0.38 | pounce, bites |
| `adjuchas_shawlong` | 0.9 x 2.7 | 300 | 15 | 12 | 0.30 | long reach, bleed |
| `adjuchas_yylfordt` | 1.8 x 2.0 | 340 | 18 | 14 | 0.32 | charge |
| `adjuchas_apacci` | 1.2 x 2.2 | 260 | 13 | 10 | 0.36 | kick, Cero |
| `adjuchas_sung_sun` | 1.2 x 1.6 | 280 | 14 | 10 | 0.30 | constricts, poisons |
| `vasto_harribel` | 0.8 x 2.0 | 700 | 20 | 14 | 0.34 | boss bar, water |
| `vasto_baraggan` | 1.3 x 2.3 | 800 | 20 | 16 | 0.26 | boss bar, wither aura |
| `vasto_ulquiorra` | 0.8 x 2.0 | 900 | 22 | 14 | 0.36 | boss bar, flies, green Cero |
| `vasto_white` | 0.9 x 2.1 | 850 | 22 | 16 | 0.36 | boss bar, crimson Cero |
| `vasto_horned` | 0.9 x 2.1 | 1200 | 24 | 18 | 0.38 | boss bar, final boss, drops Hollow Mask |
| `plus` | 0.6 x 1.8 | 20 | 0 | 0 | 0.20 | passive wandering soul: pale, translucent-looking human with a broken chain on the chest |
| `hell_butterfly` | 0.3 x 0.3 | 2 | 0 | 0 | 0.25 (flying) | passive, ambient |
| `spirit_koi` | 0.7 x 0.4 | 6 | 0 | 0 | 0.7 (swimming, vanilla fish scale) | passive, bucketable |
| `rukon_ayu` | 0.4 x 0.25 | 3 | 0 | 0 | 0.9 (swimming, vanilla fish scale) | passive, schools, bucketable |

## First encounters

The first time a Hollow of a kind a player has never killed targets them (or is hit by them), an **Encounter** begins (`Expansion.md` 13, `entity/Encounters.java`, numbers in `entity/EncounterStats.java`): a name card, a roar, a pressure burst and a boss bar for that player. The fight scales by the pressure gap between the Hollow and the player at the start:

| Gap (Hollow minus player) | Name | Changes for this one Hollow |
| --- | --- | --- |
| -15 or less | Beneath you | Name card only; no boss bar |
| -14 to +9 | Worthy | Boss bar; health +25% |
| +10 to +29 | Dangerous | Health +60%, damage +25%; enrages at 30% health (speed +20%) |
| +30 or more | Overwhelming | Health +100%, damage +40%, enrage; the card adds "Run." |

The **first kill** of a kind gives 3 times the normal spirit XP and 3 times the normal Kan, the kind's **mask trophy** for sure, and the kind's relic if it has one. Later kills use the ordinary drop chances below. An encounter ends if nobody is near for 15 seconds (leash 96 blocks).

## Drops

| Class | Material (always) | Garganta Shard | Mask trophy (kills by a player) | Relic |
| --- | --- | --- | --- | --- |
| Hollow (1) | Hollow Fragment 1-2 (+looting); Reishi Crystal 25% | 3% | 3% | 5%, where the kind has one |
| Gillian (2) | Menos Shard 1-2 (+looting) | 30% | 3% | 5% |
| Adjuchas (3) | Adjuchas Fang | 40% | 3% | 5% |
| Vasto Lorde (4) | Vasto Core | always (2 from the Horned Hollow) | 3% | 5% |

- **Kan** drops by class: Hollow 1-3, Gillian 6-10, Adjuchas 15-25, Vasto Lorde 60-100 (`KanStats`); x2 during a Hollow tide.
- The Horned Hollow always drops the **Hollow Mask** itself (the only source).

### Mask trophies

Every Hollow kind (20, not the Plus) has a wall- or floor-mounted mask trophy block `<id>_mask` (for example `grand_fisher_mask`, `vasto_horned_mask`), a decoration; four different masks craft a `hollow_mask_shard`. Class 3 and 4 trophies are Rare, the rest Uncommon.

### Relics (first kill, 5% afterwards)

| Relic | From | Use |
| --- | --- | --- |
| `grand_fisher_lure` | Grand Fisher | Charm: drawn toward you within 12 blocks Plus souls and passive mobs; Hollows notice you 25% farther |
| `shrieker_leech` | Shrieker (4 on the first kill) | Throwable, stacks to 16: sticks, bursts 2 s later for 6 damage |
| `acidwire_gland` | Acidwire | Coats a weapon: 20 hits add Poison II |
| `hooleer_eye` | Hooleer | Reiraku Compass upgrade (range x2); the `hooleer_watcher` block |
| `runuganga_heart` | Runuganga | Charm: no sand slowdown, fall damage halved |
| `gillian_mask_plate` | Gillian, Menos Forest Gillian, Evolving Gillian | Forge material for the tier II Temper plate |
| `adjuchas_horn`, `adjuchas_pelt` | The five Adjuchas (both on a first kill) | Horn: Shunko Wraps and Fang Necklace; pelt: Adjuchas Hide, `hide_bedroll` |
| `vasto_crown_shard` | Baraggan | Charm: decay aura, 1 damage a second within 3 blocks |
| `vasto_shark_tooth` | Harribel | Charm: water breathing and swim speed |
| `vasto_wing_bone` | Ulquiorra | Charm: slow falling, and the first air Shunpo per jump costs the ground price instead of double |
| `vasto_horn` | Horned Hollow | Charm: +10% damage while masked |
| `vasto_pale_mask` | White | Charm: +15% max Reiatsu |
| `crown_of_hueco_mundo` | All five Vasto relics crafted together | Trophy helmet, 3 armour: Hollows below Adjuchas never attack the wearer |

Fishbone D and Hexapodus have a mask trophy but no relic.

## Shape rules for every model

The owner rejected the first set of bipeds as too tall, too blocky and not true to the characters. Every model follows these rules:

- **Silhouette first.** Build the character's real outline from the anime: hunched and wide (Fishbone D), round and shaggy (Grand Fisher), a cloak that widens to the ground with no visible legs (Gillians), lean and human-proportioned (Vasto Lordes). Never a stretched player model.
- **Not boxy.** Bodies are built from many small cubes: tapered limbs (two or three cubes that shrink toward the wrist or ankle), chamfered and stepped edges on heads, chests and shoulders, rotated cubes for slopes, and chains of short segments for anything curved (horns, spines, tails, hair, fur fringes). A typical biped has 120 to 300 cubes; nothing important is a single plain box.
- **Masks are the face of the character.** Each mask is sculpted (brow ridge, cheek planes, separate jaw, teeth as geometry where they are large) and matches the named Hollow's mask.
- **Texture does the rest.** Shading, ambient shadow under overhangs, and painted detail make edges read as rounded.

## Animation names every model provides

Every model has animations that fit what the mob actually does, not one generic set of motions.

| Name | Who | What it shows |
| --- | --- | --- |
| `misc.idle` | all | breathing, small head and tail motion, in character (a Gillian sways slowly; Hexapodus twitches) |
| `move.walk` | all | the right gait for the body (biped, six legs, slither, panther run, bull trot) |
| `move.fly` | `shrieker`, `vasto_ulquiorra` | wing beats |
| `attack.strike` | all Hollows | the regular attack: claw, bite, kick, horn, blade arm; a Vasto Lorde's has a short wind-up (Quick, Baraggan's axe Heavy) |
| `attack.cast` | every mob with a Cero | the charge pose, held until the shot leaves at 1.2 s (every Hollow Cero charges 24 ticks; Apacci 25): Cero gathers at the mouth, antlers, fingertip or between the horns |
| `attack.special` | every Hollow but the Gillian and the Plus | its unique attack (a boss's first signature) from the tables above, timed to its class in `MobAttacks.md` section 1 (hit at tick 8 Quick, 16 Heavy, 24 Channel; Motion holds while the body moves). Every pose is its own: Fishbone D's cleaver, the Hexapodus leap, Acidwire's spray, the Shrieker's lob and screech, Grand Fisher's hair lash, the Forest Gillian's stomp, the Evolving Gillian's tongue, Hooleer's breath, Runuganga's sand grab, Grimmjow's pounce, Shawlong's rake, Yylfordt's charge, Apacci's buck kick, Sung-Sun's coil, Ola Azul, Respira, the wing dive, the blade rush, Sonido Strike |
| `attack.special2` | the five Vasto Lordes | the second signature: Cascada, Senescencia, Luz de la Luna, Kill Sweep, Thrown Blade (a model without it plays `attack.special`) |
| `misc.hurt` | all | short flinch |
| `misc.roar` | Gillian class and above | head back, mask open; played when it first sees a target, (bosses) at half health, and when Hooleer calls a Gillian |
| `misc.die` | all | collapse, then the body breaks up (the purify effect plays over it) |

The Plus needs `misc.idle`, `move.walk` and `misc.konso` (rises, arms loose, fading).

The passive creatures need: Hell Butterfly `misc.idle` (perched, wings folding slowly) and `move.fly` (uneven flutter, not a steady beat); both fish `move.swim` (tail and body sway) and `misc.flop` (on land).

## Files per mob

```
ModSource/src/main/resources/assets/bleachmod/
  geckolib/models/entity/<id>.geo.json
  geckolib/animations/entity/<id>.animation.json
  textures/entity/<id>.png
  textures/entity/<id>_glowmask.png   (optional: eyes, Cero glow, markings)
```
