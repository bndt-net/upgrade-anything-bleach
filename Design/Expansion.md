# Expansion: charms, spirit sense, grudge Hollows, Urahara's counter, more armour

Owner's requests of 2026-12-03. Numbers here are starting values; each lane keeps them as named constants. Where this file and an older Design file disagree, this file wins.

## 1. Charm slots (Systems lane, package `charm/`, client `client/charm/`)

The pack has no Curios or Accessories mod, so the mod has its own.

- Every player has **3 charm slots**, stored in a player attachment (`bleachmod:charms`), saved, copied on respawn only when keepInventory is on (otherwise the charms drop with the rest), synced to the owner.
- A key (default: a key not bound by vanilla or JourneyMap) opens the Charm screen: a small container menu with the 3 slots above the player inventory. Shift-click works both ways.
- Only items in the item tag `#bleachmod:charms` fit. One of each item at most.
- Hook for other lanes: `Charms.has(Player, Item)`, `Charms.has(Player, TagKey<Item>)`, `Charms.equipped(Player)` (list of stacks). Lanes that own a charm item check this hook **in addition to** the inventory, so a charm works in a slot or (where it already did) in the inventory.
- `/bleach charms clear` for game masters.

Charm items (tagged by the lane that registers them):

| Item | Effect while in a charm slot |
| --- | --- |
| Substitute Badge | Hollow sense, see section 3 |
| Lieutenant's Badge | +2 armour, +20 max Reiatsu (was "off-hand or chest slot") |
| Kenpachi's Eyepatch | −25% max Reiatsu, +25% melee damage (the eyepatch eats spirit power) |
| Quincy Cross, Fullbring Focus | Count as carried, so they need no inventory slot |
| Espada Sigil 6 / 5 / 4 / 1 | +10% move speed / hits under 3 damage do nothing / slow falling / +1 Reiatsu regen per second |
| Hogyoku | Its max Reiatsu bonus (was: inventory) |
| **Bone Charm** (new) | Hollows notice you from half the distance |
| **Reishi Ward** (new) | No Hollow rises from your kills (section 4) |
| **Soul Chain Link** (new) | Keeps one random charm on death, then breaks |
| **Hell Butterfly** | Spirit XP +10% |

## 2. Spirit sense: who Hollows can see (Systems + Creature)

Hollows hunt spirit power. A player with too little of it is not prey.

- New value **latent Reiatsu** (0 to 10) for players who have not awakened, kept in the pressure attachment. It rises +1 for each minute spent within 8 blocks of a Plus soul or inside a `bleachmod` structure, +1 per 10 hostile mobs killed, +3 the first time the Soul Reaper's Handbook is opened, and is set to 10 by carrying an Asauchi, Quincy Cross, Memento or Substitute Badge. It never falls.
- `SpiritPressure.noticeable(Player)`: true when the player's pressure rating is **5 or more**. A Soul Reaper, Quincy or Fullbringer always qualifies (level + 5 per stage). Everyone else is judged on latent Reiatsu and qualifies at 5, with the one-time line "You feel something watching you.": a player who has not awakened, and also a player whose Reiatsu the pack's Awaken card woke but who has taken no discipline yet (owner rule 2026-12-04: the card alone never draws Hollows). The one place this rule is written is `SpiritPressure.senseRating`.
- **Cannot affect.** A Hollow (anything in `#bleachmod:hollows`) never targets a player who is not noticeable and nothing it does reaches them: no melee, Cero or other shot, blast, aura, status effect, grab, pull, knockback or pressure, and they walk through each other. Such a player's blows, shots, techniques (Upgrade Arsenal's included), explosions and pets pass through it too: no damage, knockback, hit sound, wear, XP or drops. The same holds between such a player and a Plus soul. An invisible Hollow does not stop them sleeping.
- **Cannot see.** A player whose own spirit awareness is below 5 (latent Reiatsu under 5 and not awakened) is never shown Hollows or Plus souls at all: no model, shadow, name, boss bar, health display, particles or sounds, and the crosshair cannot find them. There is no shimmer. In the story ordinary people cannot see souls either, so the Plus follows the Hollow rule. Sight switches live: the moment latent Reiatsu reaches 5 ("You feel something watching you"), the Hollows around them appear.
- **Sealed is not blind.** Sekkiseki or cuffs set the rating to 0, so Hollows cannot notice or touch the player and the player cannot touch them, but an awakened (or latent 5) player still sees them.
- **Exceptions.** A grudge Hollow and its maker always see and touch each other (section 4). Creative and Spectator players always see every Hollow and Plus, fully solid, and can hit them; Hollows still ignore them as vanilla mobs do. `/test` gallery exhibits are shown to everyone.
- **Spawning.** Hollows spawn only for players they hunt (noticeable or Creative): the Overworld night spawn needs such a player to be the nearest one, and the Hueco Mundo director and the Hollow tide skip everyone else. Latent Reiatsu does not need Hollows: it grows near Plus souls (which still spawn for everyone, unseen), in `bleachmod` structures, from hostile kills and the Handbook.
- Sneaking no longer hides an awakened player from Hollows; it only reins pressure in as before.

## 3. Substitute Badge: Hollow sense (Combat owns the item; Client HUD draws)

Replaces the old rattle-only behaviour. Works from a charm slot or the inventory.

- The server finds the nearest Hollow within 64 blocks once a second and sends its direction, distance band (near < 16, mid < 40, far) and class tier to that player only.
- HUD: a small skull marker on the edge of the screen pointing at it, sized by band and coloured by tier (white, yellow, orange, red). The badge rattles (sound) when a new Hollow first enters range, at most once every 20 s.
- Use (right click, 30 s cooldown): every Hollow within 48 blocks glows for 10 s.

## 4. Grudge Hollows (Creature)

Needless killing leaves souls with a grudge.

- Each player has a **grudge** counter: +1 per passive animal they kill (`MobCategory.CREATURE`, `WATER_CREATURE`, `AMBIENT`; babies count double), −1 every 2 minutes.
- When a kill is made at grudge 8 or more, chance `min(40%, (grudge − 7) × 4%)` that a Hollow rises from the body 2 seconds later, with `GARGANTA_OPEN`-style VFX and the message "A grudge takes shape." Grudge then drops by 6.
- The Hollow is an ordinary-class kind (random) below spirit level 20, and may be a Gillian at 20 or above (20% chance). It always notices its maker, whatever their spirit sense, and its maker can hurt it.
- Not in Soul Society, Hueco Mundo or the Dangai. Not while the maker has a Reishi Ward charm. Farm-proof: kills made by anything other than a direct player hit do not count.

## 5. Kisuke Urahara's counter (Creature owns the NPC; Structure places him)

A use for Hollow drops. An NPC `urahara` (hat and clogs; never hostile, cannot be hurt) stands behind the counter of every Urahara Shop and trades through the vanilla merchant screen. No emeralds: Hollow drops are the currency. Stock refills each Minecraft day.

| He takes | He gives | Per day |
| --- | --- | --- |
| 6 Hollow Fragment | 2 Reishi Crystal | 8 |
| 4 Hollow Fragment | 3 Soul Candy | 8 |
| 10 Hollow Fragment | 1 Kikanshinki | 2 |
| 12 Hollow Fragment + 1 Reishi Crystal | 1 Bone Charm | 1 |
| 3 Menos Shard | 1 Garganta Shard | 3 |
| 5 Menos Shard | 1 Spirit Thread ×2 | 4 |
| 8 Menos Shard | 1 Converter Core | 1 |
| 6 Menos Shard + 4 Reishi Crystal | 1 Reishi Ward | 1 |
| 2 Adjuchas Fang | 1 Tempering Stone | 2 |
| 4 Adjuchas Fang | 1 Name Slip (blank) | 1 |
| 6 Adjuchas Fang | 1 Hell Butterfly | 1 |
| 1 Vasto Core | 1 Soul Chain Link | 1 |
| 2 Vasto Core | 1 Tenshintai | 1 |

The Tenshintai is no longer a quest reward (see `Balance.md`): Urahara and loot are its sources.

## 6. More armour (Combat)

| Set (ids) | How you get it | Protection (head/chest/legs/feet) | Set bonus (all pieces worn) |
| --- | --- | --- | --- |
| Academy Uniform (`academy_kosode`, `academy_hakama`) | craft: red or blue wool + white wool | – / 3 / 2 / – | Spirit XP +10% below level 10 |
| Hollow Bone (`bone_helm`, `bone_cuirass`, `bone_greaves`, `bone_sabatons`) | craft: Hollow Fragments in the vanilla armour shapes, with 1 Menos Shard in the chest piece | 3 / 7 / 5 / 2, toughness 1 | Hollows deal 15% less damage to you; repaired with Hollow Fragments |
| Onmitsukido Garb (`onmitsu_hood`, `onmitsu_garb`, `onmitsu_leggings`, `onmitsu_tabi`) | loot: Seireitei 2nd Division barracks; Urahara Shop (10%) | 2 / 5 / 4 / 2 | Shunpo cost −25%, no footstep sounds, fall damage halved |
| Kido Corps Robes (`kido_hood`, `kido_robe`, `kido_sash`) | loot: Seireitei archive, Academy Dojo | 2 / 5 / 3 / – | Reiatsu regeneration +20% |
| Adjuchas Hide (`adjuchas_mask`, `adjuchas_mantle`, `adjuchas_leggings`, `adjuchas_claws`) | craft: Adjuchas Fangs + Menos Shards + leather | 3 / 8 / 6 / 3, toughness 2 | +1 attack damage, immune to pressure Slowness |

Existing sets stay as they are. All new pieces can be repaired at an anvil with their main material.

## 7. Loot pool additions (Structure lane, later task)

- New items above enter chests: Onmitsukido and Kido Corps pieces, Bone Charm (Hollow Den 15%), Reishi Ward (Quincy Ruins 25%), Soul Chain Link (Visored Warehouse 20%), Academy Uniform (Academy Dojo).
- Urahara is added to the Urahara Shop layout.

## 8. Owner decisions of 2026-12-03 (afternoon)

### One sword per player

- A player has **one Zanpakuto at a time**. Their inventory (hotbar, main, off hand, charm slots, cursor) may never hold more than one item from `#bleachmod:zanpakuto` or more than one Asauchi-or-Zanpakuto in total. A second one cannot be picked up, taken from a container or crafted into the inventory: it stays where it is with the message "Your soul already answers to a blade." An Asauchi bound to another player is the same.
- **Shrine of Surrender** (multiblock, `combat/SurrenderShrine.java`): a 5 x 5 Ishidatami floor; the **Altar of Surrender** (craftable: gold, white wool, a Reishi Crystal, black lacquer planks) one block in from the back edge, facing the player who placed it; an Incense Burner and a Meditation Mat in front of it; a Vermilion Pillar two high at each corner topped with a Spirit Lantern. Checked once a second in the rotation the altar faces; complete, it is **consecrated** (the altar glows) and an animated overlay grows out of the floor: a torii tie beam with a black plaque and a glowing sigil behind the altar, shimenawa ropes with shide along the sides and the front, eight talismans circling over the sword, a circle of light round the mat and a path of light to the altar. Empty hand on a bare altar (or laying a sword on an unconsecrated one) outlines the missing blocks for 10 s.
- **Ritual of Surrender**: the only way to change swords. Use a sealed sword (or an Asauchi) bound to you on the altar to lay it on the rest (a released one is refused: "Seal your blade first"); an empty hand takes it back. Kneel (sneak) on the mat: the chain of the bond appears between the sword and your chest and breaks link by link while the talismans speed up; after 10 seconds the talismans burst, the sword dissolves (VFX `REFORGE`) and a blank Asauchi bound to you lies on the altar. Standing up, stepping off the mat or breaking the shrine ends it. Kneeling on a Reforging Pool holding the sword and holding use for 10 seconds still works (the blank is left in hand). Either way: Imprint and Soul Affinity are lost, Shikai and Bankai flags for that sword are cleared, spirit level and stage reached are kept, and the player receives a blank Asauchi. Costs all current Reiatsu and applies Weakness for 5 minutes. A Name Slip can then steer the new sword as usual.
- Techniques therefore need no shared cooldown across swords.

### Hollow models

- The four-mob pilot style is approved. Rework the remaining Hollows in it.
- The owner liked the first-pass **Adjuchas designs** (the snake, the dog and the others): keep those designs and silhouettes; give them the pilot's finish (more, smaller parts, tapered limbs, sculpted masks) without changing what they are.
- Every form must make sense for the medium: readable as a Minecraft mob at a distance, proportions that fit its hitbox, nothing that depends on detail finer than a pixel.

### New items to build: utility, decoration, food and crops (Kido scrolls are not chosen)

Food restores a little Reiatsu as well as hunger. Rice is the base crop.

| Item (id) | How you get it | Effect |
| --- | --- | --- |
| Rice plant (`rice_crop`), Rice (`rice`), Cooked Rice (`cooked_rice`) | crop planted on farmland next to water; seeds from Rukongai chests and grass in Soul Society; smelt rice | cooked rice: plain food |
| Onigiri (`onigiri`) | 2 cooked rice + dried kelp | food |
| Taiyaki (`taiyaki`) | wheat + sugar + cod | food, +10 Reiatsu |
| Dango (`dango`) | 3 cooked rice + sugar + stick | food, Speed I 20 s; returns the stick |
| Ohagi (`ohagi`) | cooked rice + sweet berries | food, +15 Reiatsu |
| Amanatto (`amanatto`) | sugar + cocoa beans; Rukongai chests | Reiatsu regeneration +1 per second for 30 s |
| Rukongai Water Jug (`water_jug`) | Rukongai wells and chests; refilled at any water | drink, 4 uses, clears Hunger |
| Sake Gourd (`sake_gourd`) | Seireitei barracks chests | Strength I 20 s, then Nausea 8 s; 6 uses |
| Urahara's Candy Jar (`candy_jar`) | Urahara Shop chest; Urahara trade (8 Hollow Fragment) | 8 uses, one random small buff for 30 s |

| Utility item (id) | How you get it | Effect |
| --- | --- | --- |
| Hollow Bait (`hollow_bait`) | Hollow Fragment + rotten flesh | placed; draws one Hollow within a minute, then is used up |
| Fang Whetstone (`fang_whetstone`) | Adjuchas Fang + stone | use on a Zanpakuto: +2 damage for 5 minutes |
| Reishi Lamp (`reishi_lamp`) | Reishi Crystal + 4 glass | light block; no Hollow spawns within 16 blocks |
| Denreishinki (`denreishinki`) | 2 iron ingots + redstone + Reishi Crystal | use: names the nearest Hollow within 96 blocks, its class and distance |
| Gigai Charm (`gigai_charm`) | Urahara Shop chest; Urahara trade (1 Vasto Core) | charm: on death keeps your items once, then breaks |
| Soul Glove (`soul_glove`) | leather + Reishi Dust | hit a Plus soul to send it on without a sword, at half the XP and no Imprint |
| Menos Cloak (`menos_cloak`) | 5 Menos Shards + black wool, chest slot | your pressure counts as 0 for pressing on others |

| Decoration (id) | Recipe |
| --- | --- |
| Tatami Mat (`tatami`) | 3 wheat + green dye → 3; carpet-height block |
| Paper Lantern (`paper_lantern`) | Spirit Paper + torch |
| Division Banner (`division_banner`, 13 variants by a component) | banner + Spirit Paper; number chosen by placing 1 to 13 Reishi Dust is too fiddly: use a stonecutter-style cycle on right click before placing |
| Zanpakuto Stand (`zanpakuto_stand`) | 3 sticks + 2 planks; wall or floor block that displays one sword (does not count as holding it) |
| Kon Plush (`kon_plush`) | Abandoned Clinic chest; squeaks when used; placeable |

### Keys

Ability keys move to **Z, X, C, V**, with modifier combinations for the rest, replacing R, G, V, H:

| Action | Default |
| --- | --- |
| Release (cycle form) | Z |
| Special technique | X |
| Second technique (Soul Reaper only) | X on ability set II. Only a Soul Reaper has two sets (the sword's second technique, Bakudo, the Visored's mask): tap Sneak (or the "Switch ability set" key) to switch between set I and set II; it stays until switched back. The Quincy, the Fullbringer and the Hollow have one set since 2026-12-05: stage, form and the held item pick what a key does (`Paths.md`, "Keys by role") |
| Fourth move: Kido / Blut Vene (Sankt Zwinger in Vollständig) / the Fullbringer's Soul Pull or its form's heavy blow / Acid Spit, Pounce, Hierro | C |
| Shunpo / Hirenkyaku / Bringer Light / Lunge, Sonído | V |
| Vollständig (Quincy, stage 3) | Z with the bow in hand |
| Resurrección (Hollow, stage 4) | Z with the Sealed Blade in hand |
| Cero Doble, Descorrer (Arrancar) | use the Sealed Blade; sneak and use it |
| Change the Fullbring | sneak and use the Fullbring Focus, out of a form |
| Charm screen | Sneak + C |

All are rebindable in Controls. Check for clashes with vanilla and JourneyMap defaults and report any.

## 9. Owner request of 2026-12-03 (evening): Sekkiseki gear, summoning circle, artifacts, more charms

Built by the Combat lane (package `combat/`). Numbers live in `CombatStats`. All ids under `bleachmod:`.

### 9.1 Sekkiseki gear

The `sekkiseki` block already exists (World lane; suppresses pressure nearby). New:

| Id | What | Recipe | Effect |
|---|---|---|---|
| `sekkiseki_shard` | Chip of the stone | 1 `sekkiseki` block → 4 (shapeless); 4 shards → 1 block | Material |
| `sekkiseki_bricks` | Building block, pale grey | 4 `sekkiseki` 2x2 → 4 | Blast resistance 1200; ability projectiles (Getsuga, Cero, arrows of Reishi) stop on it without effect; counts as Sekkiseki for suppression |
| `sekkiseki_bars` | Cell bars | 6 shards 2 rows of 3 → 16 | Bars; same projectile rule |
| `sekkiseki_cuffs` | Binding cuffs | 4 shards + 2 chain + 1 iron ingot | Use on a player or mob within 3 blocks (1.5 s wind-up, cancelled if the target moves out of reach): target is Bound for 20 s: cannot release, use techniques, Cero or Shunpo; pressure counts as 0. Ends early if the target takes 20 damage. 8 uses. 45 s cooldown. Bosses (Espada, captains, Vasto Lorde): 6 s only |
| `sekkiseki_dagger` | Short blade | 2 shards + 1 stick | 4 damage / 2.4 speed; each hit burns 8 Reiatsu from a player target, or adds 3 s of "Sealed" (no Cero) to a Hollow. 250 durability. Not a Zanpakuto, so the one-sword rule ignores it |
| `sekkiseki_buckler` | Small round shield | 5 shards + 1 iron ingot | Off-hand shield; while raised, ability projectiles and Cero deal no damage to the holder (melee still 50% through). 336 durability |
| `sekkiseki_pendant` | Charm | 3 shards + 1 Spirit Thread | In a charm slot: others' spiritual pressure affects you one band less; your own max Reiatsu −10% |

### 9.2 Summoning circle

A block structure the player builds; it calls things to fight (or souls to send on).

- Centre: `summoning_brazier` (new block; recipe: 3 bone blocks, 1 soul sand, 1 Reishi Crystal, 4 iron ingots around). Burns with a pale flame when the circle is complete.
- Shape (flat, 5x5): the brazier in the middle; four `spirit_lantern` blocks at the corners of the 5x5; the eight blocks touching the brazier are bone blocks. The brazier checks the shape when used and says what is missing.
- Use an offering on the lit brazier. It is consumed; after a 3 s rising column effect (`Vfx.play`), the summon appears 4 blocks away on safe ground:

| Offering | Summons |
|---|---|
| 4 Hollow Fragment | 3 ordinary Hollows (random kinds) |
| 4 Menos Shard | 1 Gillian (20%: Forest Gillian) |
| 2 Adjuchas Fang | 1 random Adjuchas |
| 1 Vasto Core | 1 random Vasto Lorde |
| 8 Reishi Crystal, at night | Hooleer (the pack's field boss) |
| 1 Soul Candy | 3 Plus souls (for Konso) |
| 1 Hollow Bait | A wave: 5 ordinary Hollows over 10 s |

- Rules: server side. 60 s cooldown per brazier. Does not work in Soul Society ("The Seireitei barrier holds") or the Dangai. Summoned mobs are persistent, target the summoner and drop normally. Fires `Quests.trigger(player, ABILITY, "summon", 1)`. Mob ids are looked up by id or tag (`ModKeys.hollowTier(n)`), never by entity class.

### 9.3 Craftable artifacts

Strong tools made from boss drops, so the crafting is the reward for the hunt. None of them is an "earned thing" under discipline 10.

| Id | What | Recipe | Effect |
|---|---|---|---|
| `tentoken` | The Heavenly Cloak | 4 Spirit Thread, 2 phantom membrane, 1 Vasto Core, 2 Menos Shard | Chest slot. Hold jump in the air to hover and glide (no fall damage) for 3 Reiatsu per second. 3 armour |
| `shunko_wraps` | Wind-wrapped hand guards | 2 Spirit Thread, 2 Adjuchas Fang, 1 Tempering Stone, 2 leather | Held: 8 damage / 2.6 speed, counts as unarmed. Special key: wind burst, 6 damage and knockback in a 4-block cone, 12 Reiatsu, 3 s cooldown. Not a Zanpakuto |
| `reiraku_compass` | Spirit-ribbon compass | 1 compass, 2 Reishi Crystal, 1 Spirit Thread | Sneak-use cycles the target structure (those of the current dimension); use points a ribbon of particles toward the nearest one and names the distance. 30 s cooldown |
| `recall_talisman` | Paper talisman of return | 3 Spirit Paper, 1 Reishi Crystal, 1 ender pearl | Sneak-use binds it to where you stand (any dimension). Use: after 4 s standing still, returns you there. Consumed. Not usable in the Dangai or within 16 blocks of an Espada or captain in a fight |
| `soul_forge_hammer` | Hammer of the swordsmith | 2 iron blocks, 1 Tempering Stone, 1 stick | Use on your Asauchi or Zanpakuto at the Reforging Pool block: +60 Imprint, once per real hour per player. 16 uses |
| `spirit_arrow_quiver` | Reishi quiver | 4 leather, 2 Reishi Crystal, 1 Quincy silver (iron ingot) | In the inventory: Reishi bows cost 25% less Reiatsu |

### 9.4 More charms

All are in `#bleachmod:charms`. Three slots still cap what a player can stack.

| Id | Source | Effect |
|---|---|---|
| `sekkiseki_pendant` | Craft (9.1) | Pressure felt one band less; max Reiatsu −10% |
| `limiter_seal` | Craft: 1 Spirit Paper, 1 Reishi Crystal, 1 black dye | Gentei Reiin: damage dealt −20%, spirit XP +40% |
| `fang_necklace` | Craft: 3 Adjuchas Fang, 1 Spirit Thread | +2 damage against Hollows |
| `chappy_keychain` | Craft: 1 white wool, 1 pink dye, 1 Spirit Thread | Reiatsu regeneration +20% when not hit for 8 s |
| `mask_fragment_charm` | Craft: 1 Hollow Mask Shard, 1 Spirit Thread, 1 Menos Shard | Hollow Mask lasts 25% longer |
| `omamori` | Loot only: Roadside Shrine 15%, Torii Shrine 30% | 10% chance a Hollow drops its loot twice |
| `kenpachi_bells` | Loot only: Seireitei barracks 8% | Hollows always notice you and from 50% farther; spirit XP from kills +15% |

## 10. Forging loop (owner request, 2026-12-03 evening)

New package `forge/` (own lane, like `goods/`): registers its own blocks and items, hooks in with one line in `BleachMod`. It never makes an Asauchi or a Zanpakuto (discipline 10); it makes spirit steel, tempers the sword a player already owns, and makes fittings for it. All state on a sword is a data component on the stack; damage bonuses come from an attribute-modifier event in `forge/`, so `combat/` is not edited.

### 10.1 Materials and stations

| Id | What | How |
|---|---|---|
| `spirit_steel_ingot` | Pale blue steel | Blast furnace: `raw_spirit_steel` → ingot. `raw_spirit_steel` = craft 1 iron ingot + 2 Reishi Dust + 1 Hollow Fragment (shapeless) |
| `soul_forge` | Hearth block with soul fire | Craft: 5 deepslate bricks in a U, 1 soul campfire, 2 `spirit_steel_ingot`. Fuel: Hollow Fragments (1 = 4 heats), shown as flame height |
| `forge_anvil` | Low swordsmith's anvil | Craft: 3 iron blocks over 1 `spirit_steel_ingot` over 3 `spirit_steel_ingot` |
| `quench_trough` | Water trough | Craft: 5 planks in a U + 1 water bucket (bucket returned). A water cauldron or the Reforging Pool also counts; the Pool gives +1 quality step |
| `soul_forge_hammer` | (section 9.3) | The hammer for every strike here; its Imprint use stays |

### 10.2 The loop (no GUI: everything is done in the world)

1. **Heat.** Use a workpiece on a fuelled Soul Forge. It sits in the fire and glows over 8 s (visible on the block). Take it out with an empty hand: a "glowing" workpiece that cools in 20 s (then must be reheated).
2. **Hammer.** Place the glowing piece on the Forge Anvil. A ring of sparks pulses about once a second; strike with the hammer when the ring is tight. Five strikes; each is Perfect, Good or Miss (server-judged by tick window: perfect ±2 ticks, good ±5). A miss costs hammer durability twice.
3. **Quench.** Carry the struck piece to water within 20 s and use it there: steam burst, finished item.
4. **Quality** from the five strikes: 0–1 good = Crude, 2–3 = Sound, 4 = Fine, 5 with at least 3 perfect = Masterwork. Quality scales the result (below). Each finished forging gives spirit XP (10 / 20 / 35 / 60) and `Quests.trigger(player, ABILITY, "forge", 1)`.

### 10.3 What you forge

| Workpiece | Made from | Result |
|---|---|---|
| **Temper billet** (tier 1–5) | 2 `spirit_steel_ingot` + the tier material: I Hollow Fragment ×4, II Menos Shard ×2, III Adjuchas Fang ×2, IV Tempering Stone, V Vasto Core | Forged, it becomes a Temper Plate. Use the plate on your sword at the Forge Anvil to raise its Temper from tier−1 to tier (must go in order). Each Temper level: +0.5 melee damage, +4% technique damage. Crude plates fail 50% (plate lost), Sound 15%, Fine 0%, Masterwork 0% and +0.25 extra damage for that level. Max +5 |
| **Tsuba blank** | 1 `spirit_steel_ingot` + 1 gold nugget | A tsuba (guard) fitting in one of four shapes chosen by sneaking-use before heating: Round (+1 armour), Cross (+5% technique damage), Flame (+4 max Reiatsu), Petal (+3% attack speed). Fine ×1.5, Masterwork ×2, Crude ×0.5 |
| **Hilt wrap** | 2 Spirit Thread + any dye (no heating: hammer step skipped, quench in the dye) | Cosmetic colour line in the tooltip + Reiatsu regeneration +3% |
| **Menuki** (hilt ornament) | 1 `spirit_steel_ingot` + 1 Reishi Crystal | Shunpo cooldown −5% (Fine −8%, Masterwork −10%) |
| **Spirit steel tools** | Blanks: pick, axe, shovel, hoe head from ingots like iron | Diamond-level tools with iron enchantability; Masterwork +15% durability and speed. Ordinary gear for the workshop |
| **Sekkiseki pieces** | Optional route for 9.1 cuffs, dagger, buckler: forged versions get +25% durability (Fine) or +50% (Masterwork) | |

A sword holds one tsuba, one wrap and one menuki. Fitting a new one replaces the old (old one is lost). Fittings and Temper survive release and Bankai (same stack data is carried between forms: `forge/` exposes `ForgeHooks.copy(from, to)` for the combat lane) and are **lost in the Ritual of Surrender**.

## 11. More crops and kitchen (owner request, 2026-12-03 evening)

Goods lane (`goods/`). Same rules as rice: crop stages are real block states with their own textures.

| Crop | Form | Stages | Where the seed comes from | Harvest |
|---|---|---|---|---|
| Persimmon | Tree: `persimmon_sapling`, `persimmon_log`/planks optional (use oak logs if not), `persimmon_leaves` that fruit | Leaves: bare → blossom → green fruit → ripe orange (4) | Rukongai chests; Soul Society forest foliage 1 in 20 | Right-click ripe leaves: 1–2 `persimmon`, leaves go back to bare |
| Tea | Bush (like sweet berries, no thorns) | 4 | Soul Society grass 1 in 12; Urahara trade | Right-click: 2–3 `tea_leaves`, bush stays |
| Daikon | Root crop on farmland | 4 | Village-type chests, Rukongai chests | Break: 1 `daikon` + 0–2 seeds (the daikon itself plants) |
| Azuki bean | Low crop on farmland | 6 | Rukongai chests, Academy chest | 2–4 `azuki_beans` (plantable) |
| Soybean | Crop on farmland | 6 | Rukongai chests | 2–4 `soybeans` (plantable) |

New foods and how they tie in:

| Id | Recipe | Effect when eaten |
|---|---|---|
| `persimmon` | harvest | Small food |
| `dried_persimmon` | Hang 1 persimmon on a `drying_rack` (new block: 3 sticks + 2 string; holds 4; dries in 1 Minecraft day under sky or near a campfire) | Good food; Speed I 30 s (Ichimaru's favourite) |
| `green_tea` | `tea_leaves` smelted → `dried_tea`; dried_tea + water jug charge or water bottle | Restores 15 Reiatsu, clears Nausea; 5 s drink |
| `takuan` | daikon on the drying rack, then craft with salt-stand-in (1 sugar) | Food; Hollows' Roar slows you 50% less for 60 s |
| `tofu` | 3 soybeans + water bucket (returned) | Plain food |
| `miso_soup` | tofu + soybeans + kelp + bowl | Regeneration I 8 s, Reiatsu regeneration +25% for 60 s |
| `anko` | 2 azuki beans + sugar | Ingredient: taiyaki, ohagi and amanatto recipes gain an anko variant that yields +1 |
| `mochi` | cooked rice ×2 (crafting) | Food; with anko → `daifuku` (Absorption I 60 s) |
| `bento` | onigiri + takuan + tofu + dried persimmon in a `bento_box` (3 planks + 1 paper) | The big meal: full hunger, +25 Reiatsu, Strength I 90 s; box returned |

## 12. Owner decisions of 2026-12-03 (night)

The owner approved the new charms, asked for "all the stuff you suggested", and changed the forging loop. Sections 12–20 are that work. Where this section disagrees with section 10, this section wins.

### 12.1 The Great Forge (multiblock, endgame)

- **Controller:** `forge_heart` (the "structure block"). Recipe: 1 Vasto Core in the middle, 4 Tempering Stone at the edges, 4 `spirit_steel_block` at the corners (`spirit_steel_block` = 9 ingots).
- **Structure** (7 wide, 7 deep, 5 high; the Heart checks it, any of the four rotations):
  - Floor 7x7 of `forge_brick` (4 deepslate bricks + 1 `spirit_steel_ingot` → 8), with the `forge_heart` sunk in the centre of the floor.
  - On the floor, relative to the Heart: `soul_forge` hearth at (0,1,-2), `forge_anvil` at (0,1,0) directly above the Heart, `quench_trough` at (0,1,2), `bellows` at (-1,1,-2).
  - Four corner pillars of `forge_brick`, 3 high, each topped with a `spirit_lantern`.
  - A chimney: 3 `forge_brick` above the hearth with a 1-block gap for the fire.
- **Building help:** using the Heart with an empty hand shows a ghost outline of every missing or wrong block for 10 s (client render driven by a server list) and names the first missing block in chat. When the last block is placed the Heart lights, plays a release burst, and the structure is "kindled". Breaking any part unkindles it.
- **The built forge is one machine (owner request, 2026-12-05: "make the assembled multiblock structure cooler", in the spirit of Create's multiblocks).** While kindled, the Heart draws one animated GeckoLib model over the blocks, turned to the rotation the forge was built in: a drop hammer on a timber gantry over the anvil, a cog winch with a chain drum on the east side, a soul core (a crystal in three gold and steel gimbal rings) on four rafters from the pillars, a seal of soul light in the floor with veins to the pillars and sparks running along them, tie beams with the shimenawa, an iron flue and a banded chimney with glowing vents, and a rack of hammers and tongs. It grows out of the floor when the forge is completed ("assemble"), turns and glows all the time ("idle"), and the hammer falls on the anvil with every judged strike ("strike"). The chimney smokes soul fire and the core sheds motes. Nothing about the recipe or the check changed. Model and animations: `ModSource/tools/models/blocks/blockbench/great_forge.js`; renderer: `forge/client/ForgeHeartRenderer`.
- **Forge brick look (owner, 2026-12-05: "the bricks throw everything off ... if need be change the bricks").** `forge_brick` is redrawn calmer, without the bright blue mortar on every row, so the floor stays calm and the soul light reads. Same block, same recipe. The `forge_heart` (owner, 2026-12-05: "yes, redesign it") is now an iron-framed seat with four rivets, small grates on each side, four veins of soul light to the corners and a diamond core in an iron setting; dim when cold, the core white-hot when kindled. Under a finished forge the anvil covers most of it; it shows in the inventory and while the forge is being built.
- **What needs what:** spirit steel smelting and spirit steel tools need only a loose hearth, anvil and trough. **Temper plates, fittings and Asauchi need a kindled Great Forge.**
- **Tools of the loop:** `soul_forge_hammer` (every strike), `forge_tongs` (2 iron ingots + 1 stick: take the glowing piece out of the hearth and carry it; a bare hand takes 2 fire damage and drops it), `bellows` block (use it to raise the hearth to white heat for 15 s; Asauchi and tier IV–V plates need white heat).

### 12.2 Forging an Asauchi (replaces "never makes an Asauchi" in section 10)

- **Who:** only a player who has reached Bankai (the stage flag) can strike an Asauchi billet; others get "The steel does not answer you."
- **Billet:** 8 `spirit_steel_ingot`, 16 Reishi Crystal, 1 Tempering Stone, 1 Vasto Core.
- **Process:** white heat, **nine** strikes instead of five, quench in the Reforging Pool only (carry it there within 30 s with the tongs).
- **Result:** 7+ good strikes with 4+ perfect → Masterwork Asauchi (starts at Imprint 250); 6+ good → a sound Asauchi (Imprint 100); otherwise the billet shatters and returns 4 ingots.
- The smith usually already owns a sword, and the one-sword rule stands: the finished Asauchi lies on the pool's edge as a dropped item that only a swordless player can pick up. This is how a veteran arms a newcomer.
- Loot Asauchi stay where they are; this is a second, endgame source.

### 12.3 A sword that refuses to die

- Any ordinary sword (`#minecraft:swords`, not a Zanpakuto) keeps a **Bond** count on the stack: +1 per kill, +3 per Hollow kill, +1 per 20 hits landed.
- At Bond 150 the tooltip gains "It feels heavier than steel."
- When the sword **breaks**, if its wielder has awakened spirit sense (noticeable) and owns no Asauchi or Zanpakuto: chance = Bond / 4 percent, capped at 90%. On success the broken sword is replaced in hand by an Asauchi with Imprint = min(300, Bond / 2), with a burst effect and "The blade refuses to die."
- Repairing or enchanting the sword keeps the Bond. Combat lane.

## 13. First encounters are boss fights (Creature lane; HUD by the Client lane)

- Each player has a **bestiary**: the Hollow kinds they have met and killed (attachment in the entity lane).
- The **first time** a Hollow of a kind the player has never killed targets them (or is hit by them), an Encounter starts: name card ("GRAND FISHER — Hollow"), a roar, a pressure burst (`Vfx.play`), and a boss bar for that Hollow visible to that player.
- The fight is scaled by the pressure gap `gap = SpiritPressure.rating(hollow) − SpiritPressure.rating(player)` at the start:

| Gap | Name | Changes for this one Hollow |
|---|---|---|
| ≤ −15 | Beneath you | Name card only; no boss bar |
| −14 to +9 | Worthy | Boss bar; health +25% |
| +10 to +29 | Dangerous | Health +60%, damage +25%; at 30% health it enrages (speed +20%, a second roar) |
| ≥ +30 | Overwhelming | Health +100%, damage +40%, enrage; the card adds "Run." |

- **First-kill reward:** spirit XP ×3 for that kill, the kind's **mask trophy** guaranteed, the kind's relic if it has one (13.1), and `Quests.trigger(player, KILL, "first_<kind>", 1)`. Later kills are normal (mask trophy 3%, relic 5%).
- A Hollow can be only one player's Encounter at a time; in a group the highest-gap player sets the scaling and every first-timer who dealt damage gets the first-kill reward.

### 13.1 Boss drops

| Drop | From | Use |
|---|---|---|
| `<kind>_mask` (21 trophies) | Each Hollow kind | Wall- or floor-mounted trophy block showing that Hollow's mask. Decoration; four different masks craft 1 `hollow_mask_shard` |
| `grand_fisher_lure` | Grand Fisher | Charm: Plus souls and passive mobs within 12 blocks are drawn toward you; Hollows notice you 25% sooner. Ingredient of Hollow Bait ×4 |
| `shrieker_leech` | Shrieker | Throwable (stack 16): sticks to a target, 2 s later bursts for 6 damage. Renewable from the relic: relic + slime ball → 4 |
| `acidwire_gland` | Acidwire | Coat a blade (use on a weapon): next 20 hits add Poison II 3 s |
| `hooleer_eye` | Hooleer | Artifact ingredient (Reiraku Compass upgrade: range ×2) and a block that watches: emits redstone when a Hollow is within 16 blocks |
| `runuganga_heart` | Runuganga | Charm: no slowdown on sand and soul sand; fall damage −50% |
| `gillian_mask_plate` | The three Gillians | Forge material: the tier II temper plate may use it instead of Menos Shards with no failure chance |
| `adjuchas_horn` / `adjuchas_pelt` | The five Adjuchas | Horn: Shunko Wraps and Fang Necklace recipes accept it; pelt: Adjuchas Hide repair and a `hide_bedroll` (sleep anywhere, does not set spawn) |
| `upgradearsenal:awakening_insight` (only with Upgrade Arsenal; 2026-12-05) | Every boss, 10% a kill by a player, as from Upgrade Arsenal's own bosses: Menos class and up (3 Gillians, Hooleer, Runuganga, 5 Adjuchas, 5 Vasto Lorde), the 4 Espada and 3 Privaron, and the 5 captains when a duel is won. Never from Domain mobs, Proving Pit fighters, Hooleer summons or /test exhibits | One skill point (Upgrade Arsenal's item). Rolled by `entity/BossInsight.java` from `loot_table/entities/boss_insight.json`, whose pool is skipped (`neoforge:mod_loaded`) without Upgrade Arsenal |
| `vasto_crown_shard` (Baraggan), `vasto_shark_tooth` (Harribel), `vasto_wing_bone` (Ulquiorra), `vasto_horn` (Horned), `vasto_pale_mask` (White) | The five Vasto Lorde | Each is a charm with one strong, themed effect (decay aura 1 damage/s within 3 blocks; water breathing + swim speed; slow falling + first air Shunpo per jump at ground cost instead of double; +10% damage while masked; +15% max Reiatsu) and all five together craft the `crown_of_hueco_mundo` (trophy helmet, 3 armour, Hollows below Adjuchas never attack you) |

## 14. Ginto variants (Combat)

Silver tubes of stored Reishi; the existing `ginto` becomes the empty base. Fill at any water source while holding 10+ Reiatsu.

| Id | Recipe (per 2) | Use |
|---|---|---|
| `ginto_heizen` | 2 ginto + 1 Reishi Crystal + 1 quartz | A flat blade of light 10 blocks long: 10 damage, piercing |
| `ginto_gritz` | 2 ginto + 1 Reishi Crystal + 1 iron bars | Thrown: a five-point cage holds the first target 4 s (bosses 1.5 s) |
| `ginto_wolke` | 2 ginto + 1 Reishi Crystal + 1 white wool | Thrown down: a cushion; no fall damage in a 4-block radius for 5 s, and breaks one incoming Cero |
| `ginto_sprenger` | 5 ginto_heizen-tier tubes: 4 ginto + 1 Seele Schneider (comes back worn by 20 of its 100 durability) + 1 gunpowder | Place five (use five times on the ground within 8 blocks); the fifth closes the pentagon: 3 s later 24 damage inside it, no block damage |

Quincy path only (others can throw them for half effect).

## 15. Squad 4 medicine (Goods)

| Id | Recipe | Effect |
|---|---|---|
| `healing_herb` (crop, 4 stages, Soul Society grass 1 in 16) | — | Ingredient |
| `bandage` | 2 Spirit Thread or 3 wool + 1 paper → 3 | Use (1.5 s): heals 4, stops Wither and bleeding effects; on another player with right-click |
| `healing_salve` | 2 healing herb + 1 honey bottle (bottle returned) | Use: Regeneration II 8 s; 3 uses |
| `antidote` | 1 healing herb + 1 milk bucket (returned) + glass bottle → 3 | Clears Poison, Wither, Slowness, Nausea and Acidwire/Baraggan decay |
| `kaido_field_kit` | 2 bandage, 1 salve, 1 antidote, 1 leather | 8 uses; use on yourself or sneak-use for everyone within 5 blocks: heals 8 and 10 Reiatsu; 20 s cooldown |
| `squad_four_satchel` | 4 leather, 1 Spirit Thread, 1 healing herb | Charm: medicine you use is 30% stronger and works 30% faster |

## 16. Training gear (Combat)

| Id | Recipe | Effect |
|---|---|---|
| `bokken` | 2 planks + 1 stick | Wooden sword, 3 damage, never kills (leaves 1 health); hits with it give Imprint and Bond at double rate against the dummy and players |
| `training_dummy` | 3 hay bales, 1 armour stand, 1 Spirit Thread | Placeable target: shows each hit's damage and a 5 s DPS readout above it; techniques may be used on it; gives 1 Imprint per 5 hits (cap 50 per day per player) |
| `reiatsu_weights` | 4 iron blocks, 2 Spirit Thread | Leg slot or charm: damage −15%, speed −10%, spirit XP +30%, Imprint +30% |
| `meditation_mat` | 3 wool, 2 tatami | Jinzen on the mat is 25% faster; sitting restores Reiatsu ×2 |

(The `limiter_seal` charm from 9.4 belongs to this set.)

## 17. Bone craft (Combat)

From Hollow Fragments and bone: `bone_knife` (fast, 4 damage, +20% Hollow Fragment drops), `bone_spear` (thrown, returns nothing, 7 damage), `bone_pickaxe`/`bone_axe`/`bone_shovel` (iron-level, fast, low durability 180, mining in Hueco Mundo 25% faster), `menos_hide_bundle` (storage: holds 8 stacks of Hollow materials only, like a bundle). Recipes: bone + Hollow Fragment patterns of the vanilla tools.

## 18. Mod-soul companion (Creature)

- `mod_soul_pill` (uncraftable: Urahara trade for 3 Vasto-tier or 12 Adjuchas-tier drops; Urahara Shop chest 5%). One per player, kept on use.
- Use: your body splits. A **mod soul** NPC (player-shaped, wearing your skin if feasible, else the Kon-plush colours) stands where you were; you gain 60 s of "Unbound": Reiatsu regeneration ×2, Shunpo cooldown −30%. Hollows prefer the mod soul as a target (it has your max health, dodges, does not fight back hard: 3 damage kicks).
- It follows you loosely, can be told to stay with sneak-use on it, and returns to the pill when the time ends, it dies (10 min cooldown instead of 3), or you use the pill again.
- Holding the `kon_plush` in the off hand when using the pill makes it Kon: +50% health and it taunts (chat lines of our own writing).

## 19. Soul Society building set (World)

- **Sakura** (if vanilla cherry is enough, reuse it and add only what is missing) and **black pine**: `pine_log`, stripped, `pine_planks`, stairs, slab, fence, gate, door, trapdoor, sapling, leaves; pine trees generate in Soul Society.
- `shoji_screen` (pane-like paper wall, lets light through), `fusuma_door` (sliding door; the existing Shoji Door stays), `kawara_tiles` roof in blue-grey and Seireitei orange as full, slab and stairs, `engawa_planks` (polished veranda boards), `stone_lantern`, `bonsai` (decor, four shapes cycled by shears), `koi_pond_basin` (a water-holding basin with two koi drifting, purely visual), `tea_table` and `zabuton` cushion (sit).
- Recipes follow vanilla patterns; paper + sticks for the screens.

## 20. Kan, the currency (Systems for the wallet; Creature for Urahara and merchants)

- `kan_coin` (item, stacks to 64) and `kan_string` (9 coins ↔ 1 string, 9 strings ↔ 1 `kan_ingot`).
- Sources: Hollows drop Kan by tier (ordinary 1–3, Gillian 6–10, Adjuchas 15–25, Vasto 60–100; first-kill ×3); quests pay Kan; Urahara buys Hollow materials for Kan.
- Sinks: every Urahara trade gains a Kan price as an alternative to its item cost; a **Rukongai merchant** NPC (one per village, player-shaped) sells seeds, food, Spirit Paper, bandages, building blocks and one rotating rare (a charm or Name Slip) per real day.
- No wallet GUI: coins are items. Lost on death like any item.

## 21. Reasons to go to Hueco Mundo (owner request, 2026-12-03 night; World, Creature and Structure lanes)

Hueco Mundo should be the place the mid and late game happens: the only source of the forge's best materials, the best hunting ground, and the home of repeatable challenges.

### 21.1 The land itself

- **Reishi-dense air:** in Hueco Mundo, Reiatsu regenerates 50% faster and Quincy techniques cost 20% less. Spirit XP from Hollow kills is ×1.25 ("the hunting ground").
- **The Menos Forest:** a cavern layer under the desert (Y −40 to 20): giant quartz trunks rising through the sand ceiling, Gillian herds, Adjuchas packs. Only place where Gillians spawn in number.
- **Only-here resources:**

| Id | Where | Use |
|---|---|---|
| `menos_ember` | Glowing knots on Menos Forest quartz trunks (pickaxe) | The only fuel that gives **white heat** without a bellows wait, and required fuel for Asauchi billets; also a light block |
| `hierro_ore` → `hierro_plate` | Rare veins in Menos Forest stone | Forge material for an **Hierro** armour set (bone-white, the best non-faction armour; set bonus: 15% of melee damage ignored) and for tier III plates as an alternative |
| `reishi_geode` | Blue geodes under dunes, found by the Reiraku Compass | 4–8 Reishi Crystals and, 10%, a `pure_reishi_core` (crafts the Great Forge's Heart at half the Tempering Stone cost; recharges Gintō stacks) |
| `moon_lily` | Grows only on Hueco Mundo sand under open sky; plantable there only | Best medicine ingredient: `moon_salve` (Regeneration III 6 s, clears mask instability), and `lunar_tea` (Reiatsu +40) |
| `quartz_sap` | Tapped from quartz trees with a glass bottle | Glue for trophies and the `hide_bedroll`; drink: Night Vision 3 min |

### 21.2 Things to do there

- **The Proving Pit** (structure, uncommon): a sunken bone-white arena. Ring the gong block with an offering of Kan to start a tier (I–V) of five waves; the fifth wave is a named champion Hollow. No leaving once started (barrier; dying or the last kill ends it). Rewards per tier: Kan, a relic roll, tier V a guaranteed `pure_reishi_core` and a unique title in the quest book. Tiers unlock in order per player. Repeatable; the reward chest is fullest once per real day per tier.
- **Privaron towers** (structure, rare, three kinds): the fallen Espada live as mini-bosses in broken towers outside Las Noches: **Dordoni** (kick combos, Remolino cyclones, the Unico Tiro spinning kick), **Cirucci** (flies; Golondrina disc on its cord, disc guard, Ala Cortadora feather fan once released), **Gantenbainne** (punch flurries, the Uno Dos Cientos dash, Rugir del Dragon). Moves: `Factions.md` "Attacks". Player-shaped NPC models. Each drops a `privaron_number` (103, 105, 107). The three together craft the `exile_key`, which opens the **Las Noches vault** (Hogyoku room) as an alternative to the four Espada sigils, and each alone is a charm.
- **Lost expedition camps** (structure, uncommon): torn Gotei tents half-buried in sand, a dead campfire, a journal (history books: 3 new titles written for it), supply chests with Soul Society goods, sometimes a surviving Soul Reaper NPC who trades for water and food and marks Las Noches on your compass.
- **The Hollow tide** (event): every third Hueco Mundo night, for five minutes, spawn rates triple near players and one Adjuchas leads each pack; a red moon and a horn sound announce it. Kills during a tide drop double Kan; surviving a whole tide above ground gives a quest tick.
- **Mask mastery:** kills made while wearing the Hollow Mask **in Hueco Mundo** permanently extend that player's mask duration (+1 s per 10 kills, cap +60 s). Nowhere else. Built (`combat/MaskMastery`, numbers in `CombatStats.MASK_MASTERY_*`): Hollow kills count; the kill count is saved on the player; each wearing, the first earned seconds cost no mask upkeep (given back each second), and spent seconds return one per second with the mask off, so toggling gains nothing.
- **Bawabawa** (mount): a giant sand-eel Hollow, found dozing in the dunes. Feed it 3 Hollow Bait to tame; ride it across sand at horse speed, it swims through dunes (ignores 1-block steps and sand slowdown). Will not leave Hueco Mundo.
- **The wandering exiles** (NPC traders): a small Arrancar trio (a masked child, a bug-masked knight, a spotted giant: our own designs in that spirit) roaming the desert with Bawabawa. They buy Hollow materials for Kan at the best rate in the game and sell `moon_lily` bulbs, `quartz_sap`, a map to the nearest Proving Pit, and one relic per real day.

### 21.3 Why come back

Forge fuel and Hierro (materials), the Pit and the tide (repeatable fights with daily rewards), mask mastery (permanent growth only here), the best Kan rates, and the Privaron route into the vault.

## 22. Built differently from the spec

Differences found between sections 9 to 21 and the code (Lore Keeper pass; the code is what players see). "Unverified" means no code for it was found.

- 13.1: 20 mask trophies, not 21 (one per Hollow kind, none for the Plus): `entity/BossDrops.java`.
- 12.2: the Asauchi billet is `spirit_steel_block` + 2 `condensed_reishi` (8 Reishi Crystal each) + Tempering Stone + Vasto Core, not 8 ingots + 16 Crystals: `recipe/asauchi_billet.json`, `recipe/condensed_reishi.json`.
- 12.1: the Great Forge's ghost outline is drawn with server-sent particles, not a client render: `forge/ForgeHeartBlockEntity.java`.
- 19: the `zabuton` can be sat on through an invisible seat entity (`world/ZabutonBlock.java`, `world/SeatEntity.java`).
- 18: the mod soul does not wear its owner's skin; it is a Kon-flagged player-shaped mob that takes the owner's name and max health: `entity/ModSoulEntity.java`.
- 21.2: the Hollow tide period is 72000 ticks (three day-lengths of game time) and the tide is the last 6000 ticks: `world/WorldRules.java`.
- 21.2: a tide also fades the fog toward red and pays double Kan (as specified), through `EntityHooks.kanMultiplier`: `BleachMod.java`, `world/HollowTide.java`.
- 21.1: `reishi_geode` blocks drop 1 to 2 Reishi Crystals each (not 4 to 8) and 2% (not 10%) of the time a `pure_reishi_core`; a geode has many blocks: `loot_table/blocks/reishi_geode.json`.
- 21.1: Hierro ore generates only in the Menos Forest biome in veins of 5, Y -56 to 16: `worldgen/placed_feature/hierro_ore.json`.
- 13 / Hollows: a roar from a Gillian-class or stronger Hollow slows players within 10 blocks (Slowness I, 2 s; Takuan halves it). Not in the spec: `entity/HollowKind.java`, `entity/HollowEntity.java`.
- 8 / Balance: Shunpo has no limit on air use; it costs double when not on the ground: `combat/Abilities.java`. Resolved 2026-12-03: the Ulquiorra wing bone (`RelicEffects.extraAirShunpo`, 1) now makes the first air Shunpo per airtime cost the ground price; later ones still cost double (`Abilities.shunpo`).
- 14: Ginto needs a middle step: the empty `ginto` is filled at water into `ginto_filled`, and the spell tubes are crafted from filled tubes; Sprenger is 4 filled tubes + Seele Schneider + gunpowder for 5 tubes: `recipe/ginto_*.json`, `combat/GintoItem.java`.
- 21.2: the Proving Pit has no reward chest: Kan and the tier V Pure Reishi Core are handed out directly, and the day's first clear of a tier pays double Kan with a guaranteed relic roll: `entity/PitStats.java`. The "unique title in the quest book" is unverified.
- 21.2: mask mastery (+1 s of mask per 10 kills in Hueco Mundo) has no code that was found: unverified.
- 21.2: the survivor at a lost expedition camp appears in 50% of camps; that it marks Las Noches on the compass is unverified: `structure/HuecoLayouts.java`. The expedition chest has no journal pool yet (to be added by the Structure lane).
- 21.2: the Privaron towers are three separate structures (`privaron_tower_dordoni`, `_cirucci`, `_gantenbainne`) in one structure set: `worldgen/structure_set/privaron_tower.json`.
- 9.4: the Mask Fragment charm gives its 25% longer mask by refunding 1.2 Reiatsu a second against the 6 a second drain (4.8 net): `combat/CombatStats.java`.
- Chest loot that `Balance.md` section 10 (roadside shrine Asauchi 5%, outpost Tenshintai 8%) is not applied in the loot tables yet: `loot_table/chests/`.

## 23. Tea set, new ores, Hollow bait variants (owner request, 2026-12-03 night)

Three approved additions. Numbers live in `GoodsStats` (tea, baits, sewing kit), `WorldRules` (ores) and `CombatStats` (Caja Negacion). All ids under `bleachmod:`.

### 23.1 Tea set (Goods lane)

A real brewing loop in the world, no GUI. Server decides every step; the kettle's state is its block state, the teapot keeps its blend and timer in a block entity (saved, synced).

| Id | What | Recipe | Rules |
|---|---|---|---|
| `iron_kettle` | Tetsubin, placeable (small 3D model) | 5 iron ingots + 1 iron nugget: ` N `/`I I`/`III` | Holds 4 servings. Water bucket fills it (4), water bottle adds 1. With water and a heat source directly below it boils after 10 s (steam, bubbling). Off the heat a boiling kettle cools in 30 s. Sneak-use with an empty hand picks it up with its water; a kettle taken off the boil stays hot in the hand for 60 s. States: `water` 0–4, `boiling`. |
| Heat sources | block tag `#bleachmod:heats_kettle` | — | Campfire, soul campfire, furnace, smoker, blast furnace (lit), fire, soul fire, lava, magma block, Soul Forge (lit), Summoning Brazier (lit). A block with a `lit` property must be lit. |
| `teapot` | Kyusu, placeable | `unfired_teapot` (4 clay balls ` C `/`CCC`) smelted | Use a hot kettle on it: hot water, servings = kettle water (max 4). Add one portion of leaves within 2 min or the water goes cold and is poured away. Steeps 30 s (steam), then **ready**; stays good 3 min, then **stewed** (bitter tea). Empty cup on it: one serving. Comparator: hot water or steeping 1–4 (servings), ready or stewed 3 × servings + 3. |
| `tea_cup` | Yunomi, empty; placeable decoration | `unfired_tea_cup` ×2 (3 clay balls `C C`/` C `) smelted | Use on a ready or stewed teapot to fill. Every filled cup gives the empty cup back when drunk. |

Leaves (one portion steeps a whole pot):

| Blend | Leaves (id) | Where the leaves come from | Cup (id) | Effect | Stewed (`cup_of_bitter_tea`) |
|---|---|---|---|---|---|
| Sencha | `dried_tea` (existing) | tea leaves smelted | `cup_of_green_tea` | +5 Reiatsu; Reiatsu regeneration at rest +20% for 5 min | +10% for 2.5 min |
| Hojicha | `roasted_tea` | `dried_tea` in a smoker or on a campfire | `cup_of_hojicha` | 3 hunger, 0.5 saturation; Warmth: no freezing for 8 min | Warmth 4 min |
| Kakinoha | `dried_persimmon_leaves` | persimmon leaves on the drying rack | `cup_of_kakinoha_tea` | Clears the harmful effect with most time left; Health Boost I for 3 min | Clears one harmful effect |
| Moon lily | `lunar_tea_leaves` | 1 `moon_lily` + 1 `dried_tea` | `cup_of_lunar_tea` | +20 Reiatsu; regeneration at rest +40% for 3 min; Night Vision 3 min | +10 Reiatsu; +20% for 90 s |
| Medicinal | `dried_healing_herb` | healing herb on the drying rack | `cup_of_medicinal_tea` | Regeneration I 12 s; clears Poison | Regeneration I 6 s |

- Every cup: 2.4 s sip, 1 hunger (hojicha 3), drinkable when full, stacks to 16. The bitter cup remembers its blend (component `bleachmod:tea_blend`).
- The bottled `green_tea` and `lunar_tea` and their recipes stay as they are (quick cold brews; quests read them).
- Reiatsu goes through the goods' existing food hooks (`GoodsEvents.addReiatsu`, the miso-soup rest-regeneration rule).
- Quest triggers: `Quests.trigger(player, ABILITY, "tea_brewed", 1)` on pouring a cup; `ABILITY "tea_blend_<blend>"` the first time a player drinks each blend (`green`, `hojicha`, `kakinoha`, `lunar`, `medicinal`; remembered on the player through death).

### 23.2 Ores (World lane; uses in Combat and Goods)

Checked first: Reishi Crystal had no ore (loot, geodes, Hollows, Urahara only); Sekkiseki had only the structure block; spirit steel is crafted; Hierro and geodes are Hueco Mundo only. New, without duplicating those:

| Ore (ids) | Where | Vein size, veins per chunk, height | Tool | Drops (Fortune works; Silk Touch gives the ore) | XP | Light |
|---|---|---|---|---|---|---|
| `reishi_ore`, `deepslate_reishi_ore` | Every Overworld biome (biome modifier `add_features`) | 4, 3, Y −56 to 40 (triangle) | stone | 1–2 Reishi Crystal | 2–5 | 3 |
| `sekkiseki_ore` | Soul Society underground (Rukongai biomes) | 6, 5, Y −60 to 30 | iron | 1 `raw_sekkiseki` | 1–3 | 0 |
| `soul_silver_ore`, `deepslate_soul_silver_ore` | Snowy or mountain Overworld biomes (`#bleachmod:has_soul_silver_ore` = `#c:is_snowy` + `#minecraft:is_mountain`) | 5, 2, Y −32 to 192 (trapezoid) | iron | 1 `raw_soul_silver` | 0 | 0 |
| `negacion_ore` | Hueco Mundo deep stone, all three biomes | 3, 2, Y −64 to −16 | iron | 1 `negacion_crystal` | 3–7 | 5 |

- **Sekkiseki ore** is in `#bleachmod:sekkiseki`, so standing within 4 blocks of it seals spirit power exactly like placed Sekkiseki (no core change). `raw_sekkiseki` smelts or blasts into `sekkiseki_shard`, the material all Sekkiseki gear uses; the old shard and block recipes stay.
- **Soul silver:** `raw_soul_silver` → `soul_silver_ingot` (smelt or blast) ↔ `soul_silver_block` (9); `raw_soul_silver_block` (9 raw). Uses: Ginto (1 ingot + 2 glass bottles + 1 Reishi Dust → 4 tubes, alternative recipe), Spirit Arrow Quiver (soul silver in place of the iron ingot, alternative), Quincy Uniform repair material (tag `#bleachmod:repairs_quincy_uniform`: wool or soul silver), and the new **Sewing Kit** (`sewing_kit`; 1 ingot + 2 string + 1 leather; 32 uses): hold a damaged cloth armour piece in the other hand and use for 2 s: repairs 20% of its durability. Cloth pieces are in `#bleachmod:sewable`. The Seele Schneider stays as it is.
- **Negacion crystal:** `negacion_crystal_block` (9 crystals, light 8), `negacion_lamp` (4 crystals + 4 glass, light 15), and the **Caja Negacion** (`caja_negacion`; 4 crystals + 1 Menos Shard; one use, 10 s cooldown): use on a mob within 4 blocks: for 30 s it is held in a yellow box: frozen in place, takes no damage, cannot target or be targeted, and is Bound (no Cero or techniques). Mobs only, never players, never bosses (Espada, captains, Vasto Lorde, anything in `#c:bosses`).
- Every ore and block: `minecraft:mineable/pickaxe`, the right `needs_*_tool` tag, `c:ores`, `c:ores/<name>`, `c:ores_in_ground/stone|deepslate`, `c:raw_materials/…`, `c:ingots/soul_silver`, `c:storage_blocks/…`, `c:gems/negacion`; all in the creative tab. No Hogyoku fragment.

### 23.3 Hollow bait variants (Goods lane, which owns `hollow_bait`)

The plain `hollow_bait` (one random ordinary Hollow, 20–60 s, not in Soul Society; like the keyed bait it cannot be placed on Peaceful and starts the keyed bait's 2-minute cooldown), its lure recipe and the summoning-circle offering are unchanged. New placeable baits:

| Bait (id) | Recipe | Draws | Where it works | Delay | Distance | Cooldown (per player, per bait type) |
|---|---|---|---|---|---|---|
| `gillian_bait` | 2 Hollow Bait + 4 Hollow Fragment + 1 Reishi Crystal | One Gillian, Forest Gillian or Evolving Gillian | Hueco Mundo only | 15–30 s | 16–24 blocks | 5 min |
| `adjuchas_bait` | 1 Gillian Bait + 4 Menos Shard + 2 Reishi Crystal | One of the five Adjuchas | Hueco Mundo only | 15–30 s | 14–20 blocks | 10 min |
| `keyed_hollow_bait` | Hollow Bait + Reishi Dust + the kind's key: its mask trophy, or a scent (Fishbone D: cod, Hexapodus: spider eye, Acidwire: fermented spider eye, Shrieker: phantom membrane, Grand Fisher: fishing rod) | That ordinary kind (block state `kind`) | Overworld and Hueco Mundo | 10–20 s | 10–16 blocks | 2 min |

- Vasto Lorde are never baitable. Not in Soul Society or the Dangai; nothing comes on Peaceful (the bait is refused when placed and, if the world turned Peaceful meanwhile, drops back as an item).
- Server side: the Hollow opens out of a Garganta (`Vfx.play(..., GARGANTA_OPEN)`), on solid ground with room for its size, goes for the nearest player within 48 blocks (normally whoever set the bait), and does not despawn. Baited Hollows are ordinary spawns: they start First Encounters and drop normally.

## 24. Pressure weighs only on its own path; the outrank indicator (owner request, 2026-12-03 night; Systems lane)

### 24.1 Who feels spiritual pressure

- Spiritual pressure (the aura, not attacks) weighs **only on a player on the Spiritual Pressure path**: awakened in this mod (Soul Reaper, Visored, Quincy or Fullbringer), not in Creative or Spectator. The one test is `SpiritPressure.feelsPressure(Player)`; every pressure effect asks it.
- A player on Cursed Energy, Heaven's Pact or Nen, or with no power yet, gets no pressure Slowness or Weakness, no heartbeat, no "air is too heavy" message and no pressure screen effect, from players, mobs or releases, in PvE and PvP. Swords, Ceros, techniques and other direct attacks still hit them as designed.
- On top of that, unchanged: player-on-player pressure needs the pvp rule, the pack's opt-in (`pvpAllowed`) and band 1 at most; the Sekkiseki Pendant takes one band off; Sekkiseki suppression and cuffs make a rating 0; sneaking and the Menos Cloak make your pressing rating 0.
- Mobs keep feeling pressure as in `Progression.md` (Slowness and Weakness from a Spiritual Pressure player in reach, no fight from band 3, flee from gap 70; Hollows and Arrancar never refuse a fight; bosses only press). A player off the path never presses anything: their rating is latent Reiatsu, 10 at most, below every band.

### 24.2 The outrank indicator: how a being's pressure stands against yours

Redesigned 2026-12-05 (owner: the old red triangle over a dot row was cryptic and said nothing about the player; then "it should be evident with the colors the strength", no arrows, "=" or other symbols; then "lets just do the flame but make the flame also size differently per level, also add like small distinctions for each level"). Everything says one thing, **how this being compares to you**, with one icon, the **relation icon**: a reiatsu flame. Its **colour** carries the strength; it also **grows taller** with the gap (all flames stand on the same base) and each level has **its own small mark**.

Gap tiers (`SpiritPressure.STRONGER_GAP`, `MAX_GAP_TIER`, bands from `BAND_GAP`), from the being's rating minus yours, and the two relations below them:

| Relation | Gap (theirs minus yours) | Words | Colour | Flame |
| --- | --- | --- | --- | --- |
| Weaker | yours is 15 or more above theirs (you press on it) | Weaker than you | calm blue-grey | a single still ember, 5 pixels tall |
| Even | anything between | Even with you | white | a steady teardrop, 8 tall |
| Tier 1 | 1 to 14 | Stronger than you | yellow | a flame with one lick (tip curling right), 10 tall |
| Tier 2 | 15 to 29 | Far stronger than you | orange | two tongues, 12 tall |
| Tier 3 | 30 to 49 | Crushing pressure | red-orange | three tongues and rising sparks, 12 tall and wider |
| Tier 4 | 50 or more | Overwhelming pressure | deep red, pulsing | wide, white-hot core, sparks, 14 tall |

Tiers 2 to 4 start exactly at the pressure bands, so from "Far stronger" on the being also weighs on a Spiritual Pressure player within 8 blocks. Weaker and Even are only ever shown in the goggles' panel (they carry no mark).

- **Marked beings:** anything in `#bleachmod:hollows`, every other mob of this mod with a rating (Arrancar, Espada, captains, Soul Reapers, Urahara, exiles), and other mods' mobs given a rating with `setRating` (the pack's mobs, `compat/PackCompat`). Never players, never invisible mobs, never a being weaker than or equal to you.
- **Who sees marks:** a player who is not a spectator, has the Reiatsu awakening, and is Creative or `noticeable`; nobody else, Creative included (owner rule 2026-12-05). One indicator per being: the goggles' look-at panel replaces the crosshair marker and that being's above-head icon; without the panel, the being under the crosshair shows only the crosshair marker; every other marked being shows one above-head icon. The goggles' panel itself works with or without the awakening. A player on another path who can see may read the marks as information; they are never debuffed.
- **Server decides:** once a second the server works out the tier of each marked being within `INDICATOR_RANGE` (24 blocks) and sends the list (entity id, tier, "targets you"), with the player's own rating, to that player only, and only when it changed (`core/pressure/PressureGapPayload`). The client never computes a rating; the player's own rating is used only to name the relation in the goggles' panel and is never shown.
- **Under the crosshair:** when the crosshair is on a marked being (else on the strongest marked being targeting you), its flame and the words ("Far stronger than you"), both in the relation colour.
- **Over the head:** the flame alone, small (three quarters of full size up close), shrinking with distance to about two fifths at 24 blocks and fading from 16 blocks; drawn on whole screen pixels so it stays crisp at any GUI scale (from the HUD, by projecting with the last frame's camera; no renderer changes).
- **Goggles panel** (beside the crosshair; owner 2026-12-05: "make sure the goggles also use the new aura"): the being's aura flame on the left, its base level with the bar; beside it the name, one line with the rating and the relation, both in the relation colour ("80 · Overwhelming pressure"), and one thin bar in that colour (full at 80); under it all the "hidden" line. No comparison numbers. With no pressure at all the line says "No pressure" and there is no flame. Until the server has sent your own rating it shows the class word (Faint ... Overwhelming) instead of the relation, without a flame.
- **Overwhelming nearby:** a thin pulsing red screen edge while a tier-4 being is within 16 blocks (not while you are already being pressed).
- **Being pressed:** a Spiritual Pressure player under pressure sees "Spiritual pressure weighs on you" under the crosshair marker (with the source's flame when no marker is drawn; no repeated tier word), the dark pressure vignette at the felt band (VFX lane's `VfxClient.pressure`) and, as before, the felt icon beside the Reiatsu bar.
- **Settings** (client, `config/bleachmod-hud-client.toml`, also on the mod's config screen, Mods > Shonen Awakening: Bleach > Config): over-head icons on/off, their size (25 to 100 percent up close, default 75) and distance (4 to 24 blocks), the crosshair marker on/off, its words on/off, the "weighs on you" line on/off, and the red Overwhelming edge on/off. Display only: the server marks and pressure effects are unchanged.
- Icons: `textures/gui/pressure/flame_0..5.png`, drawn by `tools/textures/pressure_glyphs.py` (the three weakest typed in pixel by pixel; Far stronger to Overwhelming built from curling tongues, each widest low and pointed at the tip, after the owner found the first try of those three crown-like), which also keeps the rejected `burst`, `ring` and `seal` shapes; `PressureHud.ICON_STYLE` picks one. Mocks: `ToTest/shots/pressure_hud/v4_*.png` (`tools/textures/pressure_hud_mock.py`; `v3_*` are the rejected shapes). Numbers: `SpiritPressure` (server), `client/hud/PressureHud` (drawing), `client/hud/HudConfig` (settings).
