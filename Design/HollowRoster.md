# Hollow roster (20)

Five per class. Stats here are the single source of truth; the code table in `ModSource/src/main/java/com/bleachmod/entity/HollowKind.java` must match.

All Hollows: white skull-like mask, a Hollow hole in the body, hostile to players and villagers. Menos classes fire Cero.

## Tier 1 — Hollow (Overworld at night, Hueco Mundo dunes)

| Id | Name | Body plan | Look | Signature |
|---|---|---|---|---|
| `fishbone_d` | Fishbone D | Hunched biped, long arms | Dull green body, fish-skeleton mask with jagged teeth | Heavy claw swipe |
| `hexapodus` | Hexapodus | Six-legged crawler | Dark purple-brown body, round mask, spindly legs | Fast, leaps at target |
| `acidwire` | Acidwire | Serpent tail, humanoid torso | Brown-green scales, horned skull mask, clawed arms | Spits acid (poison) |
| `shrieker` | Shrieker | Winged flier, squat | Olive body, bat wings, wide-grin mask with tuft | Lobs exploding leeches |
| `grand_fisher` | Grand Fisher | Huge shaggy biped | Brown fur all over, round grinning mask, lure on head | Hair tendrils pull target in |

## Tier 2 — Gillian class (Hueco Mundo, Menos Forest)

Canon Gillians nearly all look alike, so this tier is the standard Gillian, two mask variants, and two giant-class Hollows.

| Id | Name | Body plan | Look | Signature |
|---|---|---|---|---|
| `gillian` | Gillian | Towering biped (about 12 blocks) | Black cloak body, white mask with long pointed nose, white spike collar, white hands and feet | Red Cero |
| `forest_gillian` | Menos Forest Gillian | Towering biped | As Gillian, mask with downturned jaw; grey-black cloak | Cero, stomps |
| `evolving_gillian` | Evolving Gillian | Towering biped | As Gillian, unique horned mask with red markings | Faster Cero, eats other Hollows to heal |
| `hooleer` | Hooleer | Colossal blob | Black mass, one huge eye, small mask above | Breath attack, spawns Gillians |
| `runuganga` | Runuganga | Colossal torso rising from sand | White sand body, flat mask | Sand grab; takes extra damage in water/rain |

## Tier 3 — Adjuchas class (Hueco Mundo)

| Id | Name | Body plan | Look | Signature |
|---|---|---|---|---|
| `adjuchas_grimmjow` | Grimmjow (Adjuchas) | Panther quadruped | White armoured panther, pale blue eyes | Pounce, rapid bites |
| `adjuchas_shawlong` | Shawlong (Adjuchas) | Tall thin biped | White bone armour, long tapering mask | Long-reach claws |
| `adjuchas_yylfordt` | Yylfordt (Adjuchas) | Bull quadruped | White armoured bull, long horns | Charge that knocks back |
| `adjuchas_apacci` | Apacci (Adjuchas) | Deer quadruped | White deer, antlers | Fast kicks, Cero from antlers |
| `adjuchas_sung_sun` | Sung-Sun (Adjuchas) | Serpent | Long white snake, pink markings | Constrict (slowness), venom |

## Tier 4 — Vasto Lorde class (rare bosses, Hueco Mundo)

| Id | Name | Body plan | Look | Signature |
|---|---|---|---|---|
| `vasto_harribel` | Harribel (Vasto Lorde) | Humanoid | White bone armour, shark-fin shoulder, broad blade arm, blonde hair | Water slashes |
| `vasto_baraggan` | Baraggan (Vasto Lorde) | Humanoid | Crowned skeleton, dark fur-trimmed cloak, gold chains | Respira: aging aura (wither) |
| `vasto_ulquiorra` | Ulquiorra (Vasto Lorde) | Winged humanoid | All-white body, black bat wings, mouthless mask | Green Cero, flight |
| `vasto_white` | White | Humanoid | Black armoured body, white horned mask, blade arm, hole in chest | Red Cero, blade rush |
| `vasto_horned` | Horned Hollow | Humanoid | White body, red fur at neck/wrists/ankles, long orange hair, horned mask with black stripes | Cero between horns, teleport dash |

## Progression

See [Progression.md](Progression.md). Spirit XP per kill: Hollow 25, Gillian 100, Adjuchas 250, Vasto Lorde 1500, times a per-kind scale for long fights (Grand Fisher, Hooleer and Runuganga 3, Evolving Gillian 1.5, Horned Hollow 2; `HollowKind.xpScale`).

Roars and spawning (`HollowKind`): a Gillian-class or stronger Hollow's roar slows players within 10 blocks (Slowness I for 2 s; Takuan halves it). Overworld night weights: Fishbone D 20, Hexapodus 20, Acidwire 16, Shrieker 12, Grand Fisher 2. A Vasto Lorde never spawns naturally within 96 blocks of another and only one try in eight passes.

## Size and strength

Hitbox is width x height in blocks; models are built to this size (16 pixels = 1 block). Horns, wings, hair, cloaks and tails may reach outside the hitbox. Health is in half-hearts. An ordinary Hollow must be beatable with iron gear.

| Id | Hitbox | Health | Attack | Armour | Speed | Notes |
|---|---|---|---|---|---|---|
| `fishbone_d` | 2.0 x 2.6 | 40 | 6 | 2 | 0.26 | |
| `hexapodus` | 1.8 x 1.4 | 30 | 5 | 2 | 0.34 | leaps |
| `acidwire` | 1.2 x 2.6 | 45 | 6 | 4 | 0.25 | ranged acid |
| `shrieker` | 1.4 x 1.6 | 30 | 5 | 0 | 0.30 | flies, ranged leech bombs |
| `grand_fisher` | 2.8 x 2.8 | 80 | 9 | 6 | 0.24 | rare |
| `gillian` | 4.0 x 10.0 | 200 | 14 | 8 | 0.18 | Cero |
| `forest_gillian` | 4.0 x 9.0 | 180 | 13 | 8 | 0.20 | Cero, caverns |
| `evolving_gillian` | 4.0 x 10.5 | 260 | 16 | 10 | 0.22 | faster Cero |
| `hooleer` | 8.0 x 9.0 | 500 | 18 | 10 | 0.10 | rare, spawns Gillians |
| `runuganga` | 6.0 x 8.0 | 450 | 20 | 12 | 0.12 | rare, weak to water |
| `adjuchas_grimmjow` | 1.4 x 1.4 | 320 | 14 | 12 | 0.38 | pounce |
| `adjuchas_shawlong` | 0.9 x 2.7 | 300 | 15 | 12 | 0.30 | long reach |
| `adjuchas_yylfordt` | 1.8 x 2.0 | 340 | 18 | 14 | 0.32 | charge |
| `adjuchas_apacci` | 1.2 x 2.2 | 260 | 13 | 10 | 0.36 | Cero |
| `adjuchas_sung_sun` | 1.2 x 1.6 | 280 | 14 | 10 | 0.30 | slows, poisons |
| `vasto_harribel` | 0.8 x 2.0 | 700 | 20 | 14 | 0.34 | boss bar |
| `vasto_baraggan` | 1.3 x 2.3 | 800 | 20 | 16 | 0.26 | boss bar, wither aura |
| `vasto_ulquiorra` | 0.8 x 2.0 | 900 | 22 | 14 | 0.36 | boss bar, flies, green Cero |
| `vasto_white` | 0.9 x 2.1 | 850 | 22 | 16 | 0.36 | boss bar |
| `vasto_horned` | 0.9 x 2.1 | 1200 | 24 | 18 | 0.38 | boss bar, final boss, drops Hollow Mask |
| `plus` | 0.6 x 1.8 | 20 | 0 | 0 | 0.20 | passive wandering soul: pale, translucent-looking human with a broken chain on the chest |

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
| `attack.strike` | all Hollows | the basic melee: claw, bite, kick, horn, blade arm |
| `attack.cast` | every mob with a ranged shot | charging and firing: Cero gathers at the mouth, horns or finger; acid spit; leech lob |
| `attack.special` | every mob with a signature move | the signature from the tables above: Grand Fisher's hair lash, Hexapodus leap, Yylfordt's charge, Sung-Sun's coil, Hooleer's summon, Runuganga's sand grab, Baraggan's Respira, the Horned Hollow's dash, and so on |
| `misc.hurt` | all | short flinch |
| `misc.roar` | Gillian class and above | head back, mask open; played when it first sees a target and (bosses) at half health |
| `misc.die` | all | collapse, then the body breaks up (the purify effect plays over it) |

The Plus needs `misc.idle`, `move.walk` and `misc.konso` (rises, arms loose, fading).

## Files per mob

```
ModSource/src/main/resources/assets/bleachmod/
  geckolib/models/entity/<id>.geo.json
  geckolib/animations/entity/<id>.animation.json
  textures/entity/<id>.png
  textures/entity/<id>_glowmask.png   (optional: eyes, Cero glow, markings)
```
