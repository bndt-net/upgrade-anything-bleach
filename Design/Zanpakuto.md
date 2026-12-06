# Zanpakuto roster

The spec for the nine Zanpakuto a player's Asauchi can become. It extends `Progression.md` (stages, Imprint, keys and costs stay as written there). Appearance notes for the artist are in `Research/ResearchLibrary.md`, section "Zanpakuto roster and Senkaimon".

## Which sword (the Zanpakuto roll)

Owner's ruling of 2026-12-05: "Add a sub-roll for the Soul Reaper that decides the sword that you get." An Asauchi takes the shape of its wielder's soul, and that shape is rolled once, when the player becomes a Soul Reaper (`combat/SpiritRoll.java`).

- **When.** By any route: the pack's role roll landing on Soul Reaper, binding an Asauchi, `/bleach path soul_reaper`, or a Soul Reaper from before the roll at their next login. The server picks one spirit from every spirit the mod has, by the weights below, and stores it in the player's data (`SoulData.zanpakuto`: saved, synced, kept through death).
- **What is shown.** In the pack, right after the role's reel has landed (and a short pause to read it), a second, smaller spin on the same Upgrade Arsenal reel lands on the sword, with the nine Shikai icons and the odds as its subtitle. Without Upgrade Arsenal, Bleach's own reveal: the names flicker as a title, slowing down with clicks, then land on the sword in its colour with a chime. Either way a chat line follows: "Your Zanpakuto: Hyorinmaru [13% of Soul Reapers]." A reveal cut short by a logout plays again at the next login.
- **Awakening.** When the Imprint is full (25 by default, server option `asauchiImprintToAwaken`), the Asauchi becomes the rolled spirit. An Asauchi from loot, a worn-out sword or the Great Forge follows its owner's roll once it is bound. If somehow nothing was rolled yet, it is rolled at that moment.
- **Changing it.** Only an operator (`/bleach spirit <name>`), a Name Slip, the Reforging Pool, or the Ritual of Surrender (below). Leaving the Soul Reaper path clears it (the Fate Die, `/bleach path`, Upgrade Arsenal's reset); coming back rolls again.
- **Players from before the roll.** A Soul Reaper who carries a grown sword of their own (inventory, charm slots, cursor or ender chest) keeps it: its spirit is stored with no spin. One past Shikai with neither their sword nor an Asauchi on them waits until the sword turns up. A Soul Reaper whose Asauchi has not awakened is rolled at the next login, with the spin. An Asauchi a Name Slip already named keeps that name.

Weights (`CombatStats.SPIRIT_ROLL_WEIGHTS`; they sum to 100, so each is the percentage). `Balance.md` section 5 puts all nine within 88 to 115% of the average damage, so rarity follows what a Bankai brings beyond damage and how heavy the sword is in the story:

| Spirit | Weight | Why |
| --- | --- | --- |
| Ryujin Jakka | 6 | Rarest: raw damage, fire, Zanjitsu Gokui; the Captain-Commander's sword |
| Zangetsu | 8 | The only Bankai with two passives (speed, long Shunpo) |
| Senbonzakura | 8 | Two area Bankai techniques that pierce armour |
| Suzumebachi | 11 | The top Shikai figure (115%) |
| Zabimaru | 12 | The top Bankai figure (111%) |
| Hyorinmaru | 13 | Control (freeze, wings) |
| Shinso | 13 | Range |
| Benihime | 14 | Sustain (shield, heal) |
| Sode no Shirayuki | 15 | Control (area freeze), the lowest Bankai figure (91%) |

### Soul Affinity tallies (no longer decide)

Before the roll, the spirit with the highest tally became the sword. The Asauchi still keeps a tally per spirit while the Imprint grows, but it decides nothing; it is kept for later use.

| Spirit | What feeds its tally (+1 each unless noted) |
| --- | --- |
| Zangetsu | Hits and kills at night under open sky; +1 per 5 seconds of Jinzen |
| Hyorinmaru | Hits and kills in a cold biome, in rain or snow, or while standing in snow |
| Sode no Shirayuki | Konso (+25 per soul sent on) |
| Senbonzakura | Hits landed while at full health |
| Zabimaru | Hits landed while below half health |
| Ryujin Jakka | Hits on a burning target, or while the wielder is on fire or in a hot biome |
| Shinso | Hits on a target that is not targeting the wielder (ambush) |
| Benihime | Imprint gained from items (+10 per Reishi Crystal, +40 per Tempering Stone) |
| Suzumebachi | Hits landed within 3 seconds after a Shunpo |

Rules:

- The tooltip of the owner's Asauchi with Imprint at half the total or more whispers the rolled spirit ("It whispers of Hyorinmaru...", the name in its colour), then that spirit's hint line ("It hums like cold wind...").
- **Name Slip** (`name_slip`, uncraftable loot): a paper talisman bearing one spirit's name (stored on the stack). Use it while holding your Asauchi in the other hand to fix the outcome to that spirit; it also becomes the player's rolled spirit. Consumed. This is how a player gets the sword they want instead of the one they rolled.
- **Ritual of Surrender** (`Progression.md`): giving the sword up rolls a new spirit for the blank Asauchi, never the one given up (as the Fate Die never rolls the same role), with the reveal.
- **Reforging Pool**: reforging a grown sword with a Name Slip also makes the slip's spirit the player's rolled one.
- The spirit is stored on the sword stack and never changes afterwards, except by the Reforging Pool.
- `/bleach spirit <name>` (game masters) sets the player's rolled spirit, and the held sword's spirit if they hold one.

## Items

One item per form, so every form has its own sprite: `<spirit>_sealed`, the Shikai item and the Bankai item. The existing `zanpakuto_sealed`, `zangetsu` and `tensa_zangetsu` stay as Zangetsu's three items.

| Spirit | Sealed id | Shikai id | Bankai id |
| --- | --- | --- | --- |
| Zangetsu | `zanpakuto_sealed` | `zangetsu` | `tensa_zangetsu` |
| Hyorinmaru | `hyorinmaru_sealed` | `hyorinmaru` | `daiguren_hyorinmaru` |
| Sode no Shirayuki | `sode_no_shirayuki_sealed` | `sode_no_shirayuki` | `hakka_no_togame` |
| Senbonzakura | `senbonzakura_sealed` | `senbonzakura` | `senbonzakura_kageyoshi` |
| Zabimaru | `zabimaru_sealed` | `zabimaru` | `hihio_zabimaru` |
| Ryujin Jakka | `ryujin_jakka_sealed` | `ryujin_jakka` | `zanka_no_tachi` |
| Shinso | `shinso_sealed` | `shinso` | `kamishini_no_yari` |
| Benihime | `benihime_sealed` | `benihime` | `benihime_aratame` |
| Suzumebachi | `suzumebachi_sealed` | `suzumebachi` | `jakuho_raikoben` |

All of them are in the `bleachmod:zanpakuto` item tag, are never craftable, and never break.

## Release

Releasing shows the sword's release call above the hotbar (for example "Sit upon the frozen heavens, Hyorinmaru!") and plays the form change. Stage rules, level requirements and the Bankai flag are the same for every spirit.

## Stats and abilities

Base numbers come from `Progression.md` (sealed 7 / 1.6, Shikai 10 / 1.2, Bankai 13 / 2.0, drains 0.5 and 4 Reiatsu per second). Each spirit shifts them a little. "Special" is the X key; "Sneak + Special" (Shift + X) is a second technique where listed. Release is Z. Costs are Reiatsu. The tables give the first design values: the final tuned numbers are the constants in `combat/CombatStats.java` (damage, costs, cooldowns) with the rulings in `Balance.md` section 10, and they win where they differ (for example Getsuga Tensho 14 and 24, Ice Dragon 10, Hikotsu Taiho 26, Kyokujitsujin 24, Hakka no Togame 16, every freeze with a cooldown longer than itself).

| Spirit | Shikai (damage / speed) | Shikai special | Bankai (damage / speed) | Bankai special and passive |
| --- | --- | --- | --- | --- |
| Zangetsu | 10 / 1.2 | **Getsuga Tensho** (15): piercing blue-white crescent | 13 / 2.0 | Black Getsuga (25). Passive: +30% move speed, Shunpo 12 blocks |
| Hyorinmaru | 9 / 1.4 | **Ice Dragon** (18): a dragon of ice flies where you look, 8 damage, freezes what it hits for 3 s (cannot move, Slowness IV) | 12 / 1.6 | **Ryusenka** (30): larger piercing dragon, 14 damage, freezes 5 s. Passive: ice wings, slow falling and no fall damage; melee hits add 2 s of Slowness II |
| Sode no Shirayuki | 9 / 1.6 | **Tsukishiro** (16): a circle of ice (radius 2.5) at the spot you look at, up to 12 blocks away; after half a second a pillar of ice erupts: 9 damage, launches and freezes 2 s. **Sneak: Hakuren** (20): a wave of ice in a 10-block cone, 6 damage, Slowness III 4 s | 12 / 1.8 | **Hakka no Togame** (45): everything within 7 blocks takes 12 damage and is frozen 5 s; the wielder gets Slowness II for 4 s afterwards (the price of absolute zero) |
| Senbonzakura | 8 / 1.6 | **Scatter** (14): the blade becomes petals; a 9-block cone hits 5 times over 1 second, 2.5 damage each, ignoring half of armour | 11 / 1.8 | **Kageyoshi** (32): a petal storm (radius 5) at the spot you look at, up to 20 blocks away, 3 damage every 5 ticks for 3 s. **Sneak: Senkei** (40): for 10 s melee damage +6 and attack speed +0.6 |
| Zabimaru | 11 / 1.0 | **Howl** (12): the segmented blade lashes out 8 blocks in a line; 8 damage to everything on the line and pulls the first target 3 blocks toward you. Passive: +1 block melee reach | 14 / 1.2 | **Hikotsu Taiho** (35): after a 1 s charge, a red beam: 18 damage, blast radius 4. Passive: +2 block melee reach |
| Ryujin Jakka | 11 / 1.2 | **Flame Wave** (20): piercing crescent of fire, 9 damage, sets targets alight 5 s. Passive: melee hits set targets alight 3 s. Never lights blocks | 15 / 1.6 | **Kyokujitsujin** (45): one enormous slash, 22 damage in a 6-block arc, burns 8 s. Passive: **Zanjitsu Gokui**, attackers who hit you in melee burn 4 s; drain is 6 per second instead of 4 |
| Shinso | 8 / 1.8 | **Shoot to Kill** (12): the blade extends instantly up to 24 blocks, piercing, 8 damage, strong knockback. 2 s cooldown | 11 / 2.2 | **Kamishini no Yari** (22): reach 48 blocks, 12 damage, and leaves poison in the wound (Wither II 5 s). **Sneak: Buto** (30): three shots in quick succession |
| Benihime | 9 / 1.6 | **Nake** (15): crimson blast, 9 damage, small burst (radius 2). **Sneak: Chikasumi no Tate** (18): blood-mist shield, 8 absorption points (4 hearts) for 6 s and immunity to projectiles for 2 s | 12 / 1.8 | **Restructure** (40): heals the wielder and players within 6 blocks by 10 and clears harmful effects; Nake becomes 14 damage, radius 3 |
| Suzumebachi | 6 / 2.4 | Passive **Homonka**: a hit marks the target for 10 s; the next hit on a marked target deals 2.5 times damage and clears the mark (Death in Two Steps, tuned for a game). **Special: Flash Sting** (10): dash 6 blocks through the target you look at and strike it once | 9 / 2.0 | **Jakuho Raikoben** (50): a missile, 30 damage, blast radius 6, no block damage; the recoil throws the wielder 4 blocks back; 30 s cooldown. Homonka still applies in melee |

**Second techniques (Sneak + Special), built 2026-12-04.** Every form now has two techniques. Damage, cost and cooldown are in `Balance.md`, "Key powers"; the code is `combat/Arts.java`, wired in `ZanpakutoSpirit`. Each fires `ABILITY <id>` and the Shikai or Bankai tier id like the first technique.

| Spirit | Shikai Sneak + Special | Bankai Sneak + Special |
| --- | --- | --- |
| Zangetsu | **Rushing Cut** (`rushing_cut`): a flash step along the look, cutting all on the path | **Getsuga Jujisho** (`getsuga_jujisho`): two point-blank Getsuga crossing |
| Hyorinmaru | **Guncho Tsurara** (`guncho_tsurara`): three volleys of icicles, each slows | **Sennen Hyoro** (`sennen_hyoro`): pillars of ice close on a spot, then freeze |
| Sode no Shirayuki | Hakuren (unchanged) | **San no Mai: Shirafune** (`shirafune`): the blade re-grown in ice, thrust along a line |
| Senbonzakura | **Gokei** (`gokei`): the petals close on a spot three times, half armour | Senkei (unchanged) |
| Zabimaru | **Whip Sweep** (`whip_sweep`): a wide arc that throws foes aside | **Higa Zekko** (`higa_zekko`): the segments strike a spot from all sides, three times |
| Ryujin Jakka | **Jokaku Enjo** (`jokaku_enjo`): a ring of fire round the wielder for 3 s | **Zanka no Tachi, North: Tenchi Kaijin** (`tenchi_kaijin`): a gathered cut along a 16-block line |
| Shinso | **Extending Sweep** (`extending_sweep`): the blade shot out and swung sideways | Buto (unchanged) |
| Benihime | Chikasumi no Tate (unchanged) | Restructure (unchanged) |
| Suzumebachi | **Nigeki Kessatsu** (`nigeki_kessatsu`): a sting, then a heavy second on the same spot | **Shunko** (`shunko_strike`): Kido bursts from the back and throws everything near away |

**Off the sword.** A Soul Reaper whose sword is sealed (or with no sword) keeps a Special: **Zanjutsu Cut** (`zanjutsu_cut`), and Sneak + Special **Senka** (`senka`). Z off the sword is the **Counter Stance** (`counter_stance`). Kido is on the fourth key (`Paths.md`, "Keys by role").

Rules for all specials:

- Computed on the server; the client only sends the key press.
- Cooldown 1 s unless a longer one is listed; the cooldown shows on the HUD the way it does today.
- Nothing breaks or lights blocks. Player-fired effects never hurt the wielder or tamed animals.
- Every successful special fires `Quests.trigger(player, ABILITY, <id>, 1)` with an id per technique (`getsuga`, `ice_dragon`, `tsukishiro`, `hakuren`, `scatter`, `howl`, `flame_wave`, `shoot_to_kill`, `nake`, `flash_sting`, and the Bankai ones). Any Shikai special also fires `ABILITY` with target `shikai_special`, so the quest "Getsuga Tensho" (renamed "First Technique") counts whatever sword the player has.
- Effects are drawn through `Vfx.play` where a kind exists, otherwise with vanilla particles until the VFX lane adds one; list the wanted kinds in the report.

## New small items (Combat lane)

| Id | What it is | Craftable? | Effect |
| --- | --- | --- | --- |
| `name_slip` | Paper talisman with a spirit's name | No. Loot in the Academy Dojo, Urahara Shop training room, Senkaimon Shrine | Fixes the Asauchi's spirit (see above) |
| `soul_candy` | Gikongan pill in a duck-head dispenser | Yes: sugar + Reishi Dust → 2 | Eat: restores 30 Reiatsu, 10 s cooldown |
| `substitute_badge` | The wooden pentagon badge with the flaming skull | No. Reward of the quest "Substitute" | Passive in the inventory: when a Hollow comes within 32 blocks the badge rattles (sound + overlay message, at most once every 20 s). Use: every Hollow within 32 blocks glows for 10 s; 30 s cooldown |
| `kikanshinki` | Memory replacer (the little flip-top gadget) | Yes: iron ingot + redstone + Reishi Dust | Use: with a puff of smoke, every non-Hollow mob within 8 blocks forgets its target for 10 s. 20 uses |
| `reishi_dust` | Ground Reishi Crystal | Yes: 1 Reishi Crystal → 4 | Crafting material (gate parts, Soul Candy, Kikanshinki) |

## Temper and fittings (Forge lane)

A sword the player already owns can be improved at the forge. This does not make a sword (discipline 10); it adds to the one the player has. Full rules are in `Expansion.md` section 10 (the loop, quality and Temper) and section 12 (the Great Forge); the numbers are in `forge/ForgeStats.java`.

- **Temper** (0 to 5): each level adds +0.5 melee damage and +4% technique damage. Levels go in order, using Temper plates forged from billets (tier I to V). Crude plates can break; Masterwork plates add a little extra.
- **Fittings**, one of each kind per sword: a **tsuba** (Round +1 armour, Cross +5% technique damage, Flame +4 max Reiatsu, Petal +3% attack speed, scaled by quality), a **hilt wrap** (Reiatsu regeneration +3%) and a **menuki** (Shunpo cooldown -5% to -10%).
- Temper and fittings follow the sword through its forms (sealed, Shikai, Bankai) and are lost in the Ritual of Surrender (`Progression.md`).
- Temper plates and fittings need a kindled Great Forge (`Expansion.md` 12.1).
