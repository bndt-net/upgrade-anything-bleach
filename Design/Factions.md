# Factions: the Gotei 13 and the Espada

The spec for Seireitei, the captains, Las Noches, the Espada, and the Dangai's Kototsu. Mobs here are not Hollows of the 20-Hollow roster (`HollowRoster.md`); they follow the same file layout and the same GeckoLib rules. Starting numbers; `Balance.md` has the last word on numbers.

## Seireitei (Soul Society)

A rare, large walled district in Soul Society (structure id `seireitei`, spacing about 80 chunks, one guaranteed within 2000 blocks of the dimension's origin).

- White outer wall (`seireitei_wall`, 12 high) of **Sekkiseki** core (abilities are suppressed while climbing or tunnelling it, see Spiritual Pressure in `Progression.md`), one gate (the White Road Gate) on the west side, guarded by **Jidanbo**.
- Inside: paved `seireitei_floor` streets, five division barracks (each a walled yard with a hall, the division number on a banner above the door), a small **Shin'o Academy** annex, and **Sokyoku Hill** in the middle (a tall stepped mound; the First Division hall stands at its foot).
- Each barracks holds its captain, 2 to 4 unseated Soul Reapers, a loot chest, and a duel ring in the yard.

| Division | Captain | Zanpakuto | Fighting style in the duel |
| --- | --- | --- | --- |
| 2nd | Soi Fon | Suzumebachi | Very fast; Nigeki Kessatsu: a lunging sting marks, a second sting on the mark hits for triple; above half health she also Shunpos behind the player to sting; below half health, rarely, Jakuho Raikoben |
| 6th | Byakuya Kuchiki | Senbonzakura | Keeps distance; petal cone and Hado 4 Byakurai, then at half health Bankai: Kageyoshi petal storms that follow the player |
| 10th | Toshiro Hitsugaya | Hyorinmaru | Ice dragon and Sennen Hyoro (ice pillars close on where you stood); at half health grows ice wings, flies, and fires Ryusenka |
| 11th | Kenpachi Zaraki | (nameless) | Melee, huge damage: a two-handed strike that splits the ground and a Reiatsu flare that throws everyone back; at half health removes his eyepatch (+50% damage and speed) and flares at once |
| 1st | Genryusai Yamamoto | Ryujin Jakka | Final captain. Taimatsu fire waves, Ennetsu Jigoku pillars, ring of flame around the ring; at 40% Zanka no Tachi: touching him burns |

Other Seireitei mobs: `soul_reaper` (unseated: neutral humanoid in Shihakusho, fights Hollows, defends captains), `jidanbo` (giant gatekeeper, 5 blocks tall, two axes; lets Soul Reapers of rank Unseated or higher pass, fights anyone else who walks through the gate).

### Duels

Captains are neutral. Use your Zanpakuto on a captain to challenge them. Requirements: your rank must be the one that captain tests (table below). A duel:

- happens in the yard's ring; leaving the ring by more than 16 blocks forfeits;
- is not to the death: the captain yields at 0 health (kneels, heals fully after 60 s), and a player who would die is left at 1 heart, teleported outside the ring and given Weakness for 60 s;
- can be retried after 5 minutes;
- other captains, Soul Reapers and other players cannot interfere (damage from outside the duel is ignored).

### Ranks

Rank is stored on the player (`SoulData.rank`) and shown in the handbook and above the Reiatsu bar. Only Soul Reaper-path players have ranks.

| Rank | How you earn it | What it gives |
| --- | --- | --- |
| 0 None | start | |
| 1 Academy Student | enter an Academy Dojo or the Academy annex | Jidanbo lets you pass |
| 2 Unseated Officer | reach Shikai | +10 max Reiatsu; Soul Reapers greet instead of ignoring you |
| 3 Seated Officer | win the duel with **Soi Fon** | +10 max Reiatsu, Shunpo cost -25% |
| 4 Lieutenant | win the duels with **Byakuya** and **Hitsugaya**, and reach Bankai | **Lieutenant's Badge** (armband: +2 armour, off-hand or chest slot trinket), +20 max Reiatsu |
| 5 Captain | win the duel with **Kenpachi** | **Captain's Haori** (chest armour, worn over nothing else: armour 8, toughness 2, +15% Reiatsu regeneration) |
| 6 Captain-Commander | win the duel with **Yamamoto** (needs rank 5 and level 45) | Haori gains the First Division mark; +25% Reiatsu regeneration; title in chat |

Each captain also drops (once per player, on their first win) a **Name Slip** of that captain's Zanpakuto (Kenpachi: a Tempering Stone and an eyepatch trophy instead).

## Las Noches (Hueco Mundo)

A rare, huge fortress in the Hueco Mundo desert (structure id `las_noches`, spacing about 96 chunks, one guaranteed within 2500 blocks of the origin). It replaces nothing: the small `las_noches_outpost` stays as the common ruin.

- A wide white dome (`las_noches_stone`, radius about 40, 28 high) with five towers around it and a broken wall section as the way in. Under the dome the ceiling is painted sky-blue and lit: it is day inside (canon).
- Inside: sand floor, pillared corridors, four Espada halls (one tower each), the fifth tower holds the throne room and the reward vault. Arrancar grunts patrol the corridors.
- The vault door (`vault_seal`) opens with the four **Espada Sigils** or with the **Exile Key** (see "The Privaron" below).

| Number | Espada | Hall | Sealed phase | Resurrección (at 50% health) |
| --- | --- | --- | --- | --- |
| 6 | Grimmjow Jaegerjaquez | arena of broken pillars | Punches and kicks, blue Gran Rey Cero from the cut palm, flash-step rush combo | **Pantera**: armoured cat form, claws, Gran Rey Cero, Desgarrón (five long claw blades) |
| 5 | Nnoitra Gilga | sand pit | Huge crescent axe (also thrown on its chain and wrenched back), gold Cero from the tongue, long reach, very high armour (Hierro: blades below 9 damage do nothing) | **Santa Teresa**: six arms with scythes, hits six times per swing |
| 4 | Ulquiorra Cifer | top of the tall tower, open roof | Green Cero from the fingertip, a green javelin | **Murciélago**: bat wings, flies, Cero, three Luz de la Luna javelins. At 20% health **Segunda Etapa**: black Cero Oscuras, Lanza del Relámpago (a long tell, then a huge explosion where you stood, no block damage) |
| 1 | Coyote Starrk | cushioned hall | Barely fights: dodges, a Cero without a stance, a counter step (sidesteps a blow, answers with a point-blank Cero) | **Los Lobos**: twin pistols, Cero Metralleta (stream of ten small Cero), wolves of blue fire that chase and burst |

Other mobs: `arrancar` (humanoid Hollow with a broken mask fragment and a sword; tier between Adjuchas and Vasto Lorde; fires Bala, a fast weak shot). Vasto Lordes from the roster may wander outside the dome.

Rules:

- Espada count as tier 4 for `ModKeys` (Imprint, XP, quest triggers), have boss bars, never leave their hall, and reset (full heal, back to sealed phase) when no player is within 48 blocks for 30 s.
- Each drops one **Espada Sigil** (its number) per player who dealt 20% or more of the damage, plus Vasto Cores.
- The vault holds the **Hogyoku** (one per vault; the vault refills once per real-time week per player who has not taken one yet) and Arrancar equipment.
- Killing all four fires the quest trigger `KILL_HOLLOW` with the Espada's id as usual.

## The Privaron (Hueco Mundo)

The fallen Espada: **Dordoni** (number 103, kick combos, Remolino cyclones and the Unico Tiro spinning kick; a pale green Cero once released), **Cirucci** (105, flies; disc whip, Golondrina disc on its cord, a disc guard while sealed and the Ala Cortadora feather fan once released) and **Gantenbainne** (107, punch flurries, the Uno Dos Cientos dash and Rugir del Dragon, half size until he releases) each live as a mini-boss in a broken tower outside Las Noches (`privaron_tower_dordoni`, `_cirucci`, `_gantenbainne`; `Structures.md`). They are player-shaped NPCs of the Espada role with a boss bar, one release at half health, and (like the Espada) return after being left alone, after 30 minutes (`NpcKind.PRIVARON_RETURN_TICKS`). Each drops its own number: `privaron_number_103`, `_105`, `_107`. Alone, a number is a charm (103: +10% move speed and a kicking sprint hit; 105: slow falling while sneaking in the air; 107: +8% attack speed). All three crafted together (shapeless) make the **`exile_key`**.

### The Exile Key and the vault

The vault under the Las Noches throne has two ways in: the four Espada Sigils (6, 5, 4 and 1, carried in the inventory or a charm slot) used on the seal, or the Exile Key used on the seal. Either way the whole connected door disappears. The key is the route for players who would rather beat three tower bosses than four Espada. Inside: the Hogyoku, `pure_reishi_core` and more (`Structures.md`).

## Hierro armour (Hueco Mundo)

The best armour a player can make without a faction (below the Royal Guard Robes). Material: `hierro_plate`, from `hierro_ore` veins in the Menos Forest (`Dimensions.md`): blast the ore (or raw Hierro) into a plate, then craft in the vanilla patterns: `hierro_helm`, `hierro_cuirass`, `hierro_greaves`, `hierro_sabatons`. Armour 3 / 9 / 6 / 3, toughness 2 per piece, durability factor 35 (a little above diamond). **Set bonus** (all four worn): 15% of melee damage taken is ignored (`CombatStats.HIERRO_*`). Not to be confused with Nnoitra's own Hierro, which ignores melee blows below 9 damage.

## The Kototsu (Dangai)

`kototsu`: the Cleaner. A massive rounded mass that fills the Dangai tunnel, one glowing headlight eye. It cannot be hurt, pushes through anything, and deals 40 damage per second to anything it touches. It only exists in the Dangai and only moves forward along the tunnel. See `Dimensions.md`, "The Dangai".

## Attacks

Every boss has a regular attack and two signatures; the regular fighters have one unique attack each. The contract (timing classes, animation names, effects, Cero colours) is `MobAttacks.md`; the numbers are in `NpcKind`. Every signature starts with its animation and tell and lands at its hit tick (Quick 0.4 s, Heavy 0.8 s, Channel 1.2 s; Motion moves while the body moves), aimed where the boss aimed when it started: step out in time and it misses. Signature damage is the boss's attack times 1.0 to 1.6 unless noted.

| Boss | Phase | Regular | Signature 1 (`attack.special`) | Signature 2 (`attack.special2`) |
| --- | --- | --- | --- | --- |
| Soi Fon | all | palm strike | Nigeki Kessatsu (Quick): lunge sting up to 10 blocks; the first marks (Homonka), a second on the mark hits for triple | above half health: Shunpo behind and sting (Quick, same mark rule, uses the sting pose); below half: Jakuho Raikoben (Channel, rare: 20 s cooldown, 3x attack, recoil throws her back) |
| Byakuya | sealed | sword cut | petal cone (Heavy, 12 blocks) | Hado 4 Byakurai (Quick, lance 20 blocks) |
| Byakuya | Bankai | sword cut | Kageyoshi storm (Channel): a petal storm forms where you stood and follows you | Byakurai |
| Hitsugaya | sealed | sword cut, chills | ice dragon (Heavy) | Sennen Hyoro (Channel): a ring of radius 4 round where you stood, closes at the hit tick |
| Hitsugaya | Bankai (flies) | sword cut, chills | Ryusenka (Heavy) | Sennen Hyoro |
| Kenpachi | both | one-handed cut | two-handed strike (Heavy): a split 10 blocks long | Reiatsu flare (Channel): everyone within 7 blocks thrown back and slowed; always right after the eyepatch comes off |
| Yamamoto | both | burning cut | Taimatsu (Heavy): three fire waves in a fan | Ennetsu Jigoku (Channel): five circles round you, a pillar of fire from each |
| Grimmjow | sealed | punch / kick | Gran Rey Cero (Channel, blue, from the palm) | rush combo (Motion): flash step in, four blows |
| Grimmjow | Pantera | claws | Gran Rey Cero | Desgarrón (Heavy): five claw blades, 16 blocks |
| Nnoitra | both | crescent axe sweep (Heavy; six hits released) | chain axe (Heavy): thrown 10 blocks and wrenched back, drags in what it cuts | tongue Cero (Channel, gold) |
| Ulquiorra | sealed | hand thrust | Cero (Channel, green, fingertip) | Luz de la Luna (Heavy): one javelin |
| Ulquiorra | Murciélago | hand thrust | Cero | Luz de la Luna: three javelins |
| Ulquiorra | Segunda Etapa | hand thrust | Cero Oscuras (Channel, black, larger) | Lanza del Relámpago (Channel): a glow marks where you stood; the lance blows up there (gated, no block damage) |
| Starrk | sealed | lazy backhand | Cero without a stance (Quick) | counter step: when struck, sidesteps and fires a point-blank Cero (Quick) |
| Starrk | Los Lobos | lazy backhand | Cero Metralleta (Channel): ten small Ceros | wolves (Channel): three wolves of blue fire chase and burst |
| Dordoni | both | kick combo | Remolino (Heavy): a cyclone (two released) drifts at you, lifts and throws | Unico Tiro (Motion): spinning flying kick straight through where you stood. Released he also fires a pale green Cero (`attack.cast`) |
| Cirucci | sealed | disc whip | Golondrina (Heavy): the disc out on its cord and back | disc guard (Channel): the disc circles her for 3 s |
| Cirucci | released | disc whip | Golondrina | Ala Cortadora (Heavy): a fan of nine feather blades |
| Gantenbainne | both | punch flurry | Uno Dos Cientos (Motion): dash in and a flurry of punches | Rugir del Dragon (Channel): a dragon-headed beam, half size while sealed |

Regular fighters: `arrancar` Bala Volley (three Bala, Quick), `jidanbo` Banzai Jidanda Matsuri (both axes, 4.5-block burst, Heavy, `attack.slam`), `soul_reaper` Hado 31 Shakkaho at range (Heavy).

## Stats

| Id | Hitbox | Health | Attack | Armour | Speed | Pressure rating | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `soul_reaper` | 0.6 x 1.9 | 60 | 8 | 6 | 0.30 | 15 | neutral |
| `jidanbo` | 1.6 x 3.2 | 400 | 18 | 12 | 0.22 | 30 | neutral gatekeeper |
| `captain_soi_fon` | 0.6 x 1.7 | 420 | 10 | 8 | 0.42 | 45 | duel |
| `captain_byakuya` | 0.6 x 1.9 | 650 | 18 | 14 | 0.34 | 50 | duel, Bankai phase |
| `captain_hitsugaya` | 0.5 x 1.4 | 600 | 18 | 14 | 0.34 | 50 | duel, flies in phase 2 |
| `captain_kenpachi` | 0.7 x 2.1 | 1800 | 24 | 12 | 0.34 | 58 | duel |
| `captain_yamamoto` | 0.6 x 1.9 | 2800 | 26 | 18 | 0.30 | 65 | duel, final |
| `arrancar` | 0.6 x 1.9 | 240 | 16 | 12 | 0.32 | 44 | Las Noches |
| `espada_grimmjow` | 0.6 x 1.9 | 2000 | 24 | 16 | 0.40 | 55 | two phases |
| `espada_nnoitra` | 0.7 x 2.35 | 2200 | 26 | 20 | 0.32 | 56 | two phases, Hierro |
| `espada_ulquiorra` | 0.6 x 1.8 | 2600 | 26 | 18 | 0.38 | 60 | three phases, flies |
| `espada_starrk` | 0.6 x 1.9 | 3000 | 26 | 18 | 0.36 | 62 | two phases |
| `privaron_dordoni` | 0.6 x 1.9 | 900 | 16 | 12 | 0.38 | 46 | tower mini-boss, 103 |
| `privaron_cirucci` | 0.6 x 1.8 | 800 | 15 | 10 | 0.36 | 46 | tower mini-boss, flies, 105 |
| `privaron_gantenbainne` | 0.7 x 2.0 | 1000 | 18 | 14 | 0.44 | 48 | tower mini-boss, 107 |
| `kototsu` | 6.0 x 6.0 | (cannot be hurt) | 40 per second | | 0.25 blocks per tick | | Dangai only |

## Models and animations

Each mob is a GeckoLib model with the standard set (`misc.idle`, `move.walk`, `attack.strike`, `attack.cast`, `attack.special`, `misc.hurt`, `misc.die`). In addition:

- Bosses (captains, Espada, Privaron): `attack.special2`, the second signature (falls back to `attack.special`).

- Captains: `misc.challenge` (draws sword and bows), `misc.yield` (kneels), `misc.release` (Bankai or phase change).
- Espada: `misc.release` (Resurrección: the model swaps to `<id>_released`, a second model with its own animations), `misc.roar`.
- Fliers (`captain_hitsugaya` phase 2, `espada_ulquiorra` released): `move.fly`.
- Jidanbo: `attack.slam` (both axes down). Kototsu: `move.walk` only (rolling surge, eye sweeping).
