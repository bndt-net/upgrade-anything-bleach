# Balance

The whole progression curve checked end to end, and the one table of numbers every lane follows. Where this file and another design file disagree on a number, this file wins (`Paths.md` and `Factions.md` already say so).

Checked against the code as it stood on 2026-12-03 (`Progression.java`, `CombatStats.java`, `ZanpakutoSpirit.java`, `Technique.java`, `PathStats.java`, `HollowKind.java`, `NpcKind.java`, `HollowSpawns.java`, `SpiritPressure.java`, `WorldRules.java`, `QuestBook.java`, the loot tables). Nothing in this file has been play-tested: every time and hit count is arithmetic from those numbers.

## 1. Summary: what is wrong, worst first

| # | Severity | Finding | Fix (details in section 10) |
| --- | --- | --- | --- |
| 1 | Critical | **The early game has no working XP source.** Level 10 costs 2,440 XP and an ordinary Hollow gives 10. Hollows are about 6% of Overworld night spawns, so Shikai by fighting takes roughly 20 hours. | Hollow XP 10 → 25, flatter early curve, more quest XP in chapters 1 and 2, double the Overworld spawn weights. Shikai lands at about 3 hours. |
| 2 | Critical | **Konso is the best XP and Imprint source in the mod, and it is free.** A Plus gives 15 XP and 40 Imprint for one click; a Hollow that fights back gives 10 XP. Plus souls fill the whole ambient mob cap (15) every night and all day in Soul Society. Shikai in about 2 hours of clicking ghosts; the Asauchi done in 25 clicks. | Plus souls become rare, Konso 10 XP and 25 Imprint, no Konso reward in Soul Society. |
| 3 | Critical | **Jinzen finishes an Asauchi in 10 minutes with no input.** 2 Imprint for 2 Reiatsu a second; regeneration passes 2 a second at level 4, so it is free from then on. | 1 Imprint for 5 Reiatsu a second: about 20 Imprint a minute, the same pace as playing. |
| 4 | Critical | **Freeze techniques lock any boss in place for ever.** Ice Dragon freezes 3 s on a 1 s cooldown; Ryusenka and Hakka no Togame freeze 5 s on 1 s. Bosses have no resistance. In PvP it is a 5 second stun in a 7 block radius. | Cooldowns longer than the freeze; bosses are slowed, not frozen; freezes on players are cut to 40%. |
| 5 | High | **Adjuchas and Vasto Lordes kill faster than they can be fought.** Adjuchas Grimmjow hits for 20 twice a second (more than a Warden) and outruns a sprinting player: a level 20 player in Protection III diamond lasts 3 s and needs 30 s to kill it. Vasto Lordes are fought in Shikai (Bankai needs the kill): 72 to 102 s to kill, 6 s to die. | Lower attack and slower swings for classes 3 and 4, 2 less armour on Vasto Lordes. |
| 6 | High | **The last bosses are the easiest.** A level 50 player in Bankai with the mask deals about 45 damage a second. Espada (1,000 to 1,500 health) and Yamamoto (1,400) die in 22 to 36 s, faster than a Vasto Lorde did twenty levels earlier. | Espada 2,000 to 3,000 health, Kenpachi 1,800, Yamamoto 2,800, with lower attack. |
| 7 | High | **The nine swords are 2.4 times apart.** Suzumebachi does 166% of the average damage in Shikai and 158% in Bankai; Zabimaru 80% and 69%. Senkei can be kept up for ever. | Per-sword numbers in section 10; all nine land between 88% and 115%. |
| 8 | High | **Upgrade Arsenal rescales our mobs.** Its `Scaling` module buffs every hostile mob near a strong pack player: up to +123% health, +90% attack, +4 armour. That covers every Hollow, Vasto Lorde, Arrancar and Espada (not captains). A Horned Hollow becomes 3,000 health and 61 attack. | Owner decision 1. |
| 9 | High | **Pressure switches off ordinary monsters at Shikai, and scares away our own mobs.** From level 13 with Shikai held (which is free) no vanilla or pack monster starts a fight, and ordinary Hollows stop attacking too. In Bankai, Arrancar and four of the five Vasto Lordes run away from the player. | Wider gap bands; Hollows and Arrancar never refuse a fight; all Vasto Lordes count as bosses. |
| 10 | High | **Pressure in PvP is an automatic win.** This pack is a PvP pack. A level 15 Shikai player gives Slowness II and Weakness II to any player who has not started the Bleach line, at no cost, in a 12 block radius. | Owner decision 2. |
| 11 | Medium | **Tenshintai is guaranteed** by the quest for 5 Gillians, so the Vasto Lorde requirement for Bankai is optional for everyone. | Move it to the Adjuchas quest, rarer in loot, usable from level 33. |
| 12 | Medium | **Stage 3 of the other two paths is drained twice.** Completed Fullbring and Vollständig set `release` to 2, so `Progression` takes the Bankai upkeep (4 a second, no regeneration) and the path code takes its own drain on top: 7 and 8 a second, about 60 s of form against Bankai's 112 s. | One owner for the drain (section 10, Combat). |
| 13 | Medium | **Fullbring armour makes a netherite wearer nearly immune.** +14 armour on top of 20 keeps the vanilla formula at its 80% cap, and Protection IV multiplies on top: 93% less damage. | +4 and +6 armour plus a flat share of damage taken off. |
| 14 | Medium | **Shunpo is free flight.** It follows the look direction, resets fall distance, costs 8 and has a 0.75 s cooldown. | Cost 10, cooldown 1 s, double cost in the air. |
| 15 | Medium | **Chikasumi no Tate and Restructure have a 1 s cooldown.** The shield is permanent projectile immunity and 8 absorption every second; Restructure is 10 health a second. | Cooldowns 8 s and 12 s. |
| 16 | Medium | **Soul Candy keeps Bankai up indefinitely.** 30 Reiatsu every 10 s is 3 a second against a drain of 4, for one Reishi Crystal per 80 s. | Cooldown 20 s. |
| 17 | Medium | **A player can own all nine swords** and swap between released forms on the hotbar with no cost or cooldown, skipping every technique cooldown. | Owner decision 3. |
| 18 | Medium | **The mask's +50% applies to every damage source**, including Upgrade Arsenal weapons and techniques. | Only to Zanpakuto hits, our techniques and Cero. |
| 19 | Low | **Dead rewards.** Tempering Stones arrive after the Imprint is finished (quest "First Technique", Kenpachi, Menos Pit). Hollow Fragments, Menos Shards, Adjuchas Fangs and Vasto Cores have no use for a Soul Reaper. | A use for the stone on a grown sword; Vasto Core as the reforging cost. Owner decision 4 for the rest. |
| 20 | Low | **A player can be stranded in Hueco Mundo.** A 5% death rift takes them in with no shard, and the quest that gives the return shards needs Shikai first. | Quest "Garganta" needs only "Substitute"; "Ask Its Name" gives 2 shards. |
| 21 | Low | **The Dangai's rewards do nothing in normal play.** There is nothing to kill there for double XP, and the quest only hands over a Hell Butterfly after the Imprint is finished. The one thing it does double is a saved-up quest claim. Neither bonus is hooked up in code yet. | Jinzen in the Dangai gives spirit XP; no XP doubling. |

Things that are fine and stay as they are: the level bonuses (+0.1 damage and +0.2 health per level), the Reiatsu pool and regeneration, Bankai and mask upkeep, all five ordinary Hollows, the Gillian class, Cero damage, the Garganta rift chance, the Dangai chase timing, the cannon, the Royal Palace stations.

## 2. Assumptions

Marked **V** verified in the reference sources, **A** assumed.

| | Assumption |
| --- | --- |
| V | Armour: `damage × (1 − clamp(armour − damage ÷ (2 + toughness ÷ 4), armour × 0.2, 20) ÷ 25)` (`CombatRules.getDamageAfterAbsorb`, 26.3). Protection: 4% per level, summed over the four pieces. |
| V | A living thing takes a full hit at most every 10 ticks (`damageCooldownTime > 10`). **Attack speed above 2.0 is wasted in melee.** Techniques reset the cooldown before they hit, so they are not limited. |
| V | An effect's `onEffectStarted` runs on every re-application, so Absorption refills each time Chikasumi no Tate is cast. |
| V | Weakness is −4 attack damage per level. On a Hollow with 6 attack that is most of its damage. |
| V | Upgrade Arsenal `Scaling`: strength S = pack level (0 to 30) + gear (0 to 10) + 5 per NG+ tier; hostile mobs get +4.1% health and +3% attack per S (caps +123% and +90%; +5% and +150% before 2026-12-05), armour +S ÷ 10 (cap 4). A mob carrying the tag `upgradearsenal.scaled` is skipped. Its bosses have 350 to 500 health and 6 to 14 attack; its best armour (voidite) is 23 armour, 14 toughness; its best sword material adds 4.5 damage (netherite adds 4). |
| A | Normal difficulty. On Hard every mob hit and Cero is 1.5 times larger. |
| A | Overworld night spawn weights add up to 515 without us (vanilla 1.21 values: spider, skeleton, creeper, slime 100 each, zombie 95, enderman 10, witch 5, zombie villager 5). Ours add 35, so Hollows are 6.4% of night spawns. Other mods in the pack make that share smaller. |
| A | Kill rates: a player hunting at night meets a Hollow every 4 to 5 minutes today (about 9 an hour with Hollow Dens); in Hueco Mundo about 2.5 ordinary Hollows, 1 Gillian or 0.6 Adjuchas a minute. Real play takes 1.5 to 1.8 times the pure hunting time (travel, deaths, gearing, exploring). |
| A | Gear when each thing is first met: iron (first Hollow); diamond (level 10); diamond with Protection III (level 20); netherite with Protection IV (level 30 and up). No Sharpness counted: Sharpness V adds 3 per hit, 15 to 25%, slightly more on fast swords. |
| A | Time to kill counts sword hits only, at the sword's full swing rate. Time to die counts every melee swing landing. A real fight is about 1.5 times longer on both sides. |

## 3. Time to each stage

Minutes and hours of play after the first Hollow kill.

| Step | Target | As coded | As coded, with every shortcut | Proposed | Proposed, with every shortcut |
| --- | --- | --- | --- | --- | --- |
| Soul Reaper | first night | 2 min | 2 min | 2 min | 2 min |
| Own Zanpakuto (Imprint 1000 when this was worked out; now 25 by default, option `asauchiImprintToAwaken`) | 45 to 60 min | 55 min | 5 to 10 min (Jinzen, Resonance) | 50 min | 30 min |
| Shikai (level 10) | 2.5 to 3 h, the first evening | about 20 h | about 2 h (Konso) | 2.5 to 3 h | 1.5 h |
| Bankai (level 30) | 10 to 14 h, four or five sessions | about 34 h | about 8 h (Konso in Soul Society, quest Tenshintai) | 11.5 h | 6.5 h |
| Stage 4 (level 40) | 16 to 20 h | about 44 h | about 16 h | 18 h | 10.5 h |
| Level 50 | 25 to 30 h | about 55 h | about 28 h | 26 h | 15.5 h |

A shortcut should save about 40%, not 90%.

**The XP curve.** Per level: `40 + 20L + 4L²` today, `20 + 10L + 4L²` proposed.

| Level reached | 5 | 10 | 20 | 30 | 40 | 50 |
| --- | --- | --- | --- | --- | --- | --- |
| Total XP, today | 520 | 2,440 | 14,480 | 44,120 | 99,360 | 188,200 |
| Total XP, proposed | 320 | 1,790 | 12,180 | 39,170 | 90,760 | 174,950 |

**Level 10 today.** 2,440 − 150 (quests "Hollow Hunter", "Flash Step") − 150 (ten Konso) = 2,140 XP = 214 ordinary Hollows. At 9 an hour: 24 hours. By Konso alone: 143 souls at 3 to 4 a minute of night: 40 to 50 minutes of darkness, about 2 hours of play.

**Level 10 proposed.** 1,790 − 950 (quests, section 10) − 80 (eight Konso at 10) = 760 XP = 30 Hollows at 25. With doubled spawn weights and Hollow Dens that is about 12 an hour: 2.5 hours.

**Level 10 to 30 proposed.** 37,380 XP. Quests give 2,100 and the first three captain duels 4,000. The remaining 31,280 at about 110 XP a minute in Hueco Mundo (2.5 Hollows × 25, or 1 Gillian × 100, or 0.6 Adjuchas × 250) is 4.7 hours of hunting, 8.5 hours of play.

**Level 30 to 40 proposed.** 51,590 XP. Quests and Kenpachi 5,000, five Vasto Lordes on the way to the Horned Hollow 7,500, the remaining 39,000 at 190 a minute: 3.4 hours of hunting, 6.5 hours of play.

**Level 40 to 50 proposed.** 84,190 XP. Quests, Yamamoto and four Espada 12,000, the remaining 72,000 at 230 a minute: 5.2 hours of hunting, 8 hours of play.

**The Imprint today.** Jinzen at level 0: the 100 Reiatsu pool lasts 200 s at a net cost of 0.5 a second (400 Imprint), then regeneration pays for 75% of each second (1.5 Imprint a second): 1000 Imprint in 600 s. With a Spirit Thread, 300 s.

**Since 2026-12-05** (owner request) the Imprint an Asauchi needs is the server option `asauchiImprintToAwaken` in `bleachmod-balance.toml`: default 200, range 10 to 100000 (`CombatStats.IMPRINT_MAX` is the default, `CombatStats.imprintMax()` the value in use). The gains are unchanged, so at 200 every time in this section and in the table of section 2 is about a fifth of what is written: Jinzen alone takes about 100 s, and one Tempering Stone (+400) or one Vasto Lorde kill (+400) is enough by itself.

**The Imprint proposed**, first 50 minutes: eight Hollows × (15 + 6 for hits + 12 from crystal drops) = 265; 35 vanilla mobs × 7 = 245; six Konso × 25 = 150; six quest crystals × 50 = 300; carrying 50. Jinzen adds about 20 a minute during daylight, when there is nothing to hunt.

## 4. Time to kill and to be killed

Player by row: gear and sword as in section 2. "Hits" and seconds to kill the mob; hits and seconds the player survives its melee.

### As coded

| Mob | Player | To kill | Player survives | Verdict |
| --- | --- | --- | --- | --- |
| Fishbone D, Hexapodus, Acidwire, Shrieker | human, iron armour, iron sword | 5 to 8 hits, 3 to 5 s | 7 to 8 hits, 7 to 8 s | Fine. **"Beatable with iron gear" holds.** |
| The same | new Soul Reaper, Asauchi, Shihakusho | 6 to 9 hits, 4 to 6 s | 5 to 6 hits, 5 to 6 s | Fine, tight |
| Grand Fisher | human, iron | 16 hits, 10 s | 4 hits, 5 s | Fine for a rare one |
| Gillian, Forest Gillian | level 10 Shikai, diamond | 19 to 21 hits, 16 to 18 s | 5 to 6 hits, 8 to 9 s; 4 Cero | Fine: they walk at 1.4 blocks a second. In iron armour 2 Cero kill. |
| Evolving Gillian | same | 29 hits, 24 s | 4 hits, 5 s; 3 Cero | Fine as the dangerous one |
| Hooleer, Runuganga | same | 56 hits, 47 s | 3 to 4 hits, 6 to 8 s | Fine, but 47 s for one Gillian's XP: see XP scale |
| Adjuchas Grimmjow | level 20 Shikai, diamond Protection III | 36 hits, 30 s | 6 hits, **3.0 s** | **Too deadly** |
| Adjuchas Apacci | same | 26 hits, 22 s | 8 hits, **4.8 s** | **Too deadly** |
| Adjuchas Shawlong, Yylfordt, Sung-Sun | same | 28 to 42 hits, 23 to 35 s | 5 to 9 hits, 6 to 9 s | Harsh |
| Any Adjuchas | level 10 on arrival, plain diamond | 29 to 47 hits | 3 to 4 hits, **1.5 to 4 s** | **Impossible**, and they are 11% of surface spawns |
| Vasto Lordes (four) | level 30 Shikai, netherite Protection IV | 87 to 122 hits, **72 to 102 s** | 7 to 8 hits, **5.6 to 8 s** | **Too deadly**, longest fight in the mod |
| Horned Hollow | level 40 Bankai | 131 hits, 66 s | 6 hits, **4.2 s** | **Too deadly** |
| Soi Fon | level 20 Shikai | 50 hits, 42 s | 10 hits, 5 s | Harsh for the first duel |
| Byakuya, Hitsugaya | level 30 Shikai | 66 to 72 hits, 55 to 60 s | 11 hits, 11 s | Fine |
| Kenpachi | level 40 Bankai | 85 hits, 42 s | 6 hits, 5.4 s (4 hits after the eyepatch) | Too short, too deadly |
| Yamamoto | level 50 Bankai and mask | 71 hits, **36 s** | 6 hits, 6.6 s | **Trivial** for the final captain |
| Arrancar | level 40 Bankai | 17 hits, 8 s | 15 hits, 15 s | Fine as a grunt |
| Espada (four) | level 50 Bankai and mask | 43 to 68 hits, **22 to 34 s** | 6 to 8 hits, 5 to 10 s | **Trivial** |
| Any class 2 to 4 Hollow with pack scaling at its cap | as above | 2.5 to 3.4 times longer | 2 to 4 hits | **Impossible** on Bleach powers alone |

### Proposed

| Mob | Player | To kill | Player survives |
| --- | --- | --- | --- |
| Classes 1 and 2 | | unchanged | unchanged |
| Adjuchas (five) | level 20 Shikai | 26 to 42 hits, 22 to 35 s | 7 to 11 hits, 8 to 10.5 s |
| Adjuchas (five) | level 10 on arrival | 29 to 47 hits | 4 to 6 hits, 4 to 6 s: run, as intended |
| Vasto Lordes (four) | level 30 Shikai | 77 to 106 hits, 64 to 88 s (about 50 to 65 s with techniques) | 9 to 11 hits, 9 to 13 s |
| Horned Hollow | level 40 Bankai | 114 hits, 57 s | 9 hits, 8 s |
| Soi Fon | level 20 Shikai | 39 hits, 32 s | 16 hits, 11 s |
| Byakuya, Hitsugaya | level 30 Shikai | 66 to 72 hits, 55 to 60 s | 12 hits, 13 s |
| Kenpachi | level 40 Bankai | 124 hits, 62 s | 9 hits, 9 s (5 hits after the eyepatch) |
| Yamamoto | level 45 Bankai / with mask | 127 s / 64 s | 8 hits, 9 s |
| Espada Grimmjow | level 45 Bankai / with mask | 80 s / 42 s | 9 hits, 7 s |
| Espada Nnoitra | same | 114 s / 56 s | 8 hits, 10 s |
| Espada Ulquiorra | same | 118 s / 59 s | 8 hits, 8 s |
| Espada Starrk | same | 136 s / 68 s | 8 hits, 12 s |

At level 45 Bankai lasts 175 s and Bankai with the mask 70 s, so Starrk and Yamamoto take most of one Reiatsu bar either way.

## 5. The nine swords

Model: one target, melee at the full swing rate plus the sword's best technique as often as cooldown and Reiatsu allow. Shikai at level 20 against 10 armour with 6.5 Reiatsu a second to spend; Bankai at level 40 against 18 armour with 5.2 a second (3.2 for Zanka no Tachi). Damage a second after armour.

| Sword | Shikai today | Bankai today | Shikai proposed | Bankai proposed | Identity kept |
| --- | --- | --- | --- | --- | --- |
| Zangetsu | 17.4 (96%) | 24.9 (110%) | 17.4 (98%) | 24.9 (107%) | all-round, speed, piercing shot |
| Hyorinmaru | 14.8 (82%) | 16.7 (74%) | 15.7 (88%) | 22.2 (96%) | control: freeze one target, wings |
| Sode no Shirayuki | 17.3 (95%) | 18.0 (79%) | 16.4 (92%) | 21.2 (91%) | control: area freeze |
| Senbonzakura | 17.6 (97%) | 29.4 (130%) | 18.6 (104%) | 22.2 (96%) | area damage, armour piercing |
| Zabimaru | 14.5 (80%) | 15.5 (69%) | 19.2 (108%) | 25.8 (111%) | reach, heavy single hits |
| Ryujin Jakka | 16.7 (92%) | 22.2 (98%) | 16.7 (94%) | 24.9 (107%) | raw damage, fire, costly Bankai |
| Shinso | 17.4 (96%) | 21.5 (95%) | 17.9 (101%) | 23.2 (100%) | range (24 and 48 blocks) |
| Benihime | 17.5 (96%) | 20.0 (88%) | 17.9 (101%) | 22.3 (96%) | sustain: shield and heal |
| Suzumebachi | **30.0 (166%)** | **35.7 (158%)** | 20.4 (115%) | 22.2 (96%) | burst: two-step strike, missile |
| Lowest to highest | 80% to 166% | 69% to 158% | 88% to 115% | 91% to 111% | |

Why the spread exists today:

- **Homonka multiplies the level bonus.** +0.1 damage a level is added before the 2.5 times strike, and Suzumebachi swings twice as often as Zabimaru. At level 40 its Bankai averages 34.8 a second in melee against Zabimaru's 13.8.
- **Flash Sting** is a full Homonka hit for 10 Reiatsu on a 1 s cooldown: 1.2 damage per Reiatsu, the best rate of any technique, and it ignores the hit cooldown.
- **Senkei** (+6 damage, +0.6 speed for 10 s, 40 Reiatsu) has a 1 s cooldown, so it never ends: 3.4 damage per Reiatsu.
- **Zabimaru** has the slowest swing and its Bankai shot (18 for 35 Reiatsu, 1 s charge) is the worst damage technique.
- **Kageyoshi's** 3-damage petals do not ignore armour (only Scatter's do): 12 damage for 32 Reiatsu against 18 armour.
- Suzumebachi's 2.4 and Kamishini no Yari's 2.2 attack speed are above the 2.0 limit.

Area and control, which the single-target figure does not show: Scatter, Kageyoshi, Hakuren, Tsukishiro, Hakka no Togame, Kyokujitsujin, Hikotsu Taiho and Jakuho Raikoben hit groups; the two ice swords sit 8 to 12% under the average on purpose, paid back in freeze time (after the fix: up to 60% of the time on ordinary mobs, never on bosses).

## 6. Reiatsu economy

| Level, stage | Pool | Regeneration a second | Shikai, net | Bankai lasts | Zanka no Tachi lasts | Refill from empty | Mask lasts | Bankai and mask |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0, Soul Reaper | 100 | 1.5 | | | | 67 s | | |
| 10, Shikai | 200 | 3.0 | +2.5 | | | 67 s | | |
| 20, Shikai | 300 | 4.5 | +4.0 | | | 67 s | | |
| 30, Bankai | 500 | 6.0 | +5.5 | 112 s | 75 s | 83 s | | |
| 40, stage 4 | 700 | 7.5 | +7.0 | 162 s | 108 s | 93 s | 117 s | 65 s |
| 50, stage 4 | 800 | 9.0 | +8.5 | 188 s | 125 s | 89 s | 133 s | 75 s |

Bankai times are after the 50 Reiatsu it costs to release (10 for Shikai on the way, 40 for Bankai) and with no techniques used. A technique in Bankai costs 6 to 12 s of form.

- **Shikai is free at every level** (0.5 upkeep against 3.0 or more regeneration). Kept on purpose: Shikai is the normal fighting stance. The cost is the technique budget.
- **Techniques a minute in Shikai** from regeneration alone: level 10, 150 Reiatsu a minute (10 Getsuga Tensho); level 20, 240 a minute (16 Getsuga, 13 Ice Dragon, 20 Howl). One technique every 3 to 6 s after the opening burst: a good pace.
- **Bankai is on about 57% of the time** at level 30 (112 s on, 83 s to refill), 64% at level 50. Fine.
- **No form is unusable.** Zanka no Tachi at level 30 (75 s, one Kyokujitsujin costs 7.5 s) is the tightest, as intended.
- **Free or broken:** Jinzen (finding 3), Shunpo (14), Soul Candy in Bankai (16), Senkei, Chikasumi no Tate, Restructure (7, 15), Clad Fullbring (free; fine, it matches Shikai), Heilig Pfeil (2 a shot against 3 or more regeneration; fine, the bow is the Quincy's basic attack), Completed Fullbring and Vollständig (drained twice, finding 12).
- Rank bonuses (+10 to +40 pool, +15 and +25% regeneration), the Royal Feast (+50 for 30 minutes) and the Hogyoku (pool × 1.5) are small next to the pool and are fine.

## 7. The three paths

Damage a second on one target, same model as section 5.

| Stage | Soul Reaper (average sword, proposed) | Quincy today | Quincy proposed | Fullbringer |
| --- | --- | --- | --- | --- |
| 1 | Asauchi or sealed sword: 8 to 11 | bow 6, at 40 blocks | bow 7 | own weapon (iron sword 9.6) + Bringer Blast |
| 2 (level 20, 10 armour) | 17.8 | 7.0 bow + 7.3 Licht Regen = 14.3 (80%) | 8.6 + 7.3 = 15.9 (89%) | netherite sword 15 + blade wave 3 = 18 (100%), +8 armour |
| 3 (level 40, 18 armour) | 23.2 | 8.1 + 5.5 = 13.6 (59%) | 12.2 + 5.5 = 17.7 (76%) | netherite sword with +4: 20 + wave 5 = 25 (108%), +14 armour |
| 4 (level 40+) | × 1.5 with the mask | Sklaverei: × 1.5 for 10 s a minute | same | True Fullbring (2026-12-05): the Completed form's moves about × 1.25, melee +6.42 (Cross of Scaffold; half for the others), 8 armour, 25% less damage taken |

- **Quincy** falls behind at stage 3: many small arrows lose most to armour. 76% of melee damage from 40 blocks away while flying is a fair trade; 59% is not. Its real advantages are elsewhere: no Asauchi hour, +25% XP from Hollows, and distance from mobs that kill in melee. Stage 2 also needs 500 arrow hits, which takes no longer than level 10 does.
- **Sklaverei's price is not a price.** Weakness lowers melee attack damage; the bow does not use it. [A: arrow damage does not read the attack attribute.]
- **Fullbringer** is called "weak at raw damage" in `Paths.md` but matches a Bankai, because it adds to whatever weapon the pack provides, and has the best defence in the mod (finding 13). It has no stage 4.
- **Soul Reaper** has the highest ceiling at stage 4 (mask), the longest road (Imprint hour, Jinzen), and the only content the others lack (ranks, duels, nine swords).
- All three use the same level bonuses, pool and XP (already so in `Progression.java`).

## 8. Spiritual pressure

Player rating = level + 5 per stage + form (Shikai 10, Bankai 25, mask 15).

| Player | Rating | Today | Proposed bands (15 / 30 / 50, flee at 70) |
| --- | --- | --- | --- |
| Level 5, stage 1 | 10 | Adjuchas (36) slow and weaken them; a Vasto Lorde (52) crushes them | Adjuchas slow them; Vasto Lordes slow and weaken; the Horned Hollow (60) crushes |
| Level 10, Shikai held | 30 | **No vanilla or pack monster (3) starts a fight.** Adjuchas have no effect. Vasto Lordes slow them. | Monsters are slowed only. Same for Hollows. |
| Level 13, Shikai held | 33 | **Ordinary Hollows (8) stop attacking** | Hollows always attack |
| Level 23, Shikai held | 43 | **Every vanilla monster flees** | Slowed and weakened |
| Level 30, Bankai | 70 | Gillians flee; Adjuchas lose 4 attack; **Arrancar (38) will not fight** | Monsters will not start a fight (gap 67); Hollows only slowed and weakened |
| Level 40, Bankai | 85 | **Arrancar and four Vasto Lordes flee**; Adjuchas lose 8 attack | Monsters flee (gap 82); Adjuchas lose 8 attack; Arrancar (44) lose 4; Vasto Lordes are bosses |
| Level 50, Bankai and mask | 110 | the same, wider | the same |

- **Vanilla mobs stop being a threat** at about 3 hours today, at about 11 hours (Bankai) proposed. That is the right moment: it is the reward for Bankai, and the rest of the pack's monsters stay relevant until then.
- **Entering Hueco Mundo:** fine today and after. A level 10 player holding Shikai is not pressed by anything short of a Vasto Lorde. Below level 10 Adjuchas slow them, which is the warning it should be.
- **Captains and Espada are ordered sensibly:** Yamamoto 65, Starrk 62, Ulquiorra and the Horned Hollow 60, Kenpachi 58, Nnoitra 56, Grimmjow 55, Vasto Lordes 52, Byakuya and Hitsugaya 50, Soi Fon 45. A player meets each within 15 points of their own rating, so no boss fight starts with the player crushed. Soi Fon gives Slowness I to a player who challenges her at level 10 to 14; fine.
- **Hollows should never refuse a fight.** In the anime strong pressure draws Hollows in. It also keeps them worth hunting.
- **Four Vasto Lordes are not bosses in code.** `SpiritPressure.BOSS_IDS` lists only the Horned Hollow, and no `c:bosses` tag file exists in the mod. `Progression.md` says every boss-bar mob is a boss. The design wins.

## 9. Loot, gating and exploits

**Can a player get stuck?**

| Item | Sources | Stuck? |
| --- | --- | --- |
| Asauchi | quest (one Hollow kill); Urahara Shop 100%; Academy Dojo 100%; Torii Shrine 35%; Roadside Shrine 12% | No. Too common if anything: a Roadside Shrine every 224 blocks. |
| Hell Butterfly | quest "A Blade of Your Own"; Senkaimon Shrine 100% and Dojo 25% (both in Soul Society); Torii Shrine 10% | Only if it is lost before the first gate is opened. It is never used up and an opened gate stays open (then the crossing is through the Dangai). Add 15% in the Urahara Shop. |
| Garganta Shard | ordinary Hollow 3%; Hollow Den chest 40%; 5% death rift; Gillian 30%; outpost 1 to 3 | By Shikai about 6% of players have none, and a rift can strand a player (finding 20). Adjuchas and Vasto Lordes drop none although `Progression.md` says "Gillian class and above": the design wins. |
| Name Slip | Dojo 50%, Senkaimon Shrine 30%, warehouse 25%, shop 20%, Torii 15%, Roadside 5%, captains | A slip names one of nine at random: about 9 slips for a chosen sword. Fine, because Soul Affinity is the main way to steer; slips are the lucky find. |
| Tenshintai | quest "The Forest of Menos" (guaranteed); outpost 20%; warehouse 15%; shop 5% | Too easy (finding 11) |
| Tempering Stone | Dojo 50%, warehouse 100%, Senkaimon Shrine 30%, Menos Pit 15%, Torii 10%, quest, Kenpachi | Nearly all sources come after the Imprint is finished (finding 19) |
| Reishi Crystal | 25% from ordinary Hollows; Roadside Shrine 1 to 3 at 100%; six from quests | Ten Roadside Shrines finish an Asauchi (20 crystals). Lower the shrine. |
| Hollow Mask, Quincy Cross, Memento, Converter Core | Horned Hollow 100%; Quincy Ruins 100%; Xcution Hideout 100% and clinic 25%; shop 35% | Fine |

**Exploits**

| Exploit | Size | Fix |
| --- | --- | --- |
| Konso farm, Overworld night and Soul Society all day | 45 to 120 XP and 120 to 320 Imprint a minute, no risk | Finding 2 |
| Jinzen while away | 120 Imprint a minute, free from level 4 | Finding 3 |
| Spam-clicking a mob with the Asauchi | every weak tap is +1 Imprint and +1 affinity: 25 from one zombie instead of 7 | At most 6 hit-Imprint per target |
| Dangai Jinzen at 10 times | about 440 Imprint a crossing; matters only for a second Asauchi | 3 times |
| Dangai double XP | only a saved-up quest claim is doubled (6,000 quest XP in the book) | Remove the doubling |
| Dangai timing | the Kototsu always arrives 15 s in, so the safe meditation time is a fixed 20 s | Random 10 to 20 s |
| Duel retries | none: a loss costs nothing but a win gives no XP, rewards come once | Give first-win XP so duels count toward levels |
| Espada | 1,500 XP, a Sigil and Vasto Cores to every player with 20% of the damage; respawn is not specified | One kill reward per player per real day; repeats give a quarter of the XP |
| Name Slip reforging | costs 10 levels: about 10,000 XP at level 20, 84,000 at level 50. Cheapest on first arrival, ruinous later, and pointless while a second Asauchi can simply be grown | 3 levels and 1 Vasto Core |
| Sword swapping | finding 17 | Owner decision 3 |
| Freeze, shield, heal and Senkei chains | findings 4, 7, 15 | Cooldowns |
| Shinso's knockback, Tsukishiro's launch, Howl's pull | `Techniques.launch` sets velocity directly and ignores knockback resistance, so bosses and Gillians are juggled | Scale by (1 − knockback resistance) |
| Hooleer's summoned Gillians | none: they give no XP or drops | |
| Quest XP | once per player | |

## 10. The numbers table

One group per lane. "Current" is the code unless marked (design). Apply the "Recommended" column as written. Rows that add a rule say so.

### Systems Engineer

| File / constant | Current | Recommended | Why |
| --- | --- | --- | --- |
| `Progression.xpToNext` | `40 + 20L + 4L²` | `20 + 10L + 4L²` | Level 10 at 1,790 instead of 2,440; late levels within 7% |
| `Progression.XP_BY_TIER` | `{10, 60, 200, 1500}` | `{25, 100, 250, 1500}` | Finding 1; keeps XP per health rising with class |
| `Progression.awardXp` | no multiplier | keep: never multiply (no Dangai doubling) | Finding 21 |
| `SpiritPressure.BAND_GAP` | `{15, 25, 40}` | `{15, 30, 50}` | Finding 9 |
| `SpiritPressure`: band at which a weaker mob will not start a fight | band 2 (gap 25) | band 3 (gap 50) | Finding 9 |
| `SpiritPressure`: gap at which a weaker mob flees | 40 (band 3) | new constant `FLEE_GAP = 70` | Finding 9 |
| `SpiritPressure`: mobs in `ModKeys.HOLLOWS` and `arrancar` | lose target and flee like any mob | take Slowness and Weakness only; never lose target, never flee | Finding 9 |
| `SpiritPressure.BOSS_IDS` | Horned Hollow, Jidanbo, captains, Espada | add `vasto_harribel`, `vasto_baraggan`, `vasto_ulquiorra`, `vasto_white` | Design wins (boss-bar mobs are bosses) |
| `SpiritPressure`: player pressing on player | all three bands | owner decision 2; recommended: band 1 only (Slowness I), and none on a player who is not awakened | Finding 10 |
| `Progression.reiatsuPerSecond` | upkeep by `release` for every path | keep, and make it the only stage-form drain (Combat removes its own, below) | Finding 12 |
| `Progression` level bonuses, pool, regeneration, `SHIKAI_UPKEEP`, `BANKAI_UPKEEP`, `MASK_UPKEEP`, rank bonuses | | keep | Checked in section 6 |
| New shared rule | a player may release any Zanpakuto they own | owner decision 3; recommended: `SoulData` remembers one spirit, only that sword releases, reforging changes it | Finding 17 |

### Player attack damage +7% (owner request 2026-12-05)

Every damage value of a player's own attacks was raised by 7% (x 1.07, rounded to 0.01; the owner first asked for 15%, then settled on 7%): the four sword forms, every
sword technique, Kido and Bankai move, the Quincy, Fullbring and Hollow-path attacks, the dagger, the Shunko Wraps and
the bone weapons. Not changed: multipliers (mask, Sklaverei, Limiter), damage-taken factors, thresholds (Espada Sigil
5, Bound break), flat bonuses (Fang Necklace, Adjuchas Hide, forge, whetstone, level), the Bokken, self-damage
(Encroachment) and every mob's and NPC's damage. Where a row further down quotes one of these constants, this table has
the current one.

| Constant | Before | Now |
| --- | --- | --- |
| `CombatStats.ASAUCHI_DAMAGE` | 5 | 5.35 |
| `CombatStats.SEALED_DAMAGE` | 7 | 7.49 |
| `CombatStats.SHIKAI_DAMAGE` | 10 | 10.7 |
| `CombatStats.BANKAI_DAMAGE` | 13 | 13.91 |
| `CombatStats.GETSUGA_DAMAGE` | 14 | 14.98 |
| `CombatStats.GETSUGA_BLACK_DAMAGE` | 24 | 25.68 |
| `CombatStats.PLAYER_CERO_DAMAGE` | 20 | 21.4 |
| `CombatStats.COUNTER_DAMAGE` | 12 | 12.84 |
| `CombatStats.ZANJUTSU_CUT_DAMAGE` | 10 | 10.7 |
| `CombatStats.SENKA_DAMAGE` | 10 | 10.7 |
| `CombatStats.BYAKURAI_DAMAGE` | 9 | 9.63 |
| `CombatStats.SHAKKAHO_DAMAGE` | 14 | 14.98 |
| `CombatStats.SOKATSUI_DAMAGE` | 18 | 19.26 |
| `CombatStats.HAINAWA_DAMAGE` | 4 | 4.28 |
| `CombatStats.RIKUJOKORO_DAMAGE` | 6 | 6.42 |
| `CombatStats.RUSHING_CUT_DAMAGE` | 12 | 12.84 |
| `CombatStats.JUJISHO_DAMAGE` | 14 | 14.98 |
| `CombatStats.TSURARA_DAMAGE` | 5 | 5.35 |
| `CombatStats.SENNEN_HYORO_DAMAGE` | 20 | 21.4 |
| `CombatStats.SHIRAFUNE_DAMAGE` | 16 | 17.12 |
| `CombatStats.GOKEI_DAMAGE` | 6 | 6.42 |
| `CombatStats.WHIP_SWEEP_DAMAGE` | 10 | 10.7 |
| `CombatStats.HIGA_ZEKKO_DAMAGE` | 9 | 9.63 |
| `CombatStats.JOKAKU_ENJO_DAMAGE` | 3 | 3.21 |
| `CombatStats.TENCHI_KAIJIN_DAMAGE` | 34 | 36.38 |
| `CombatStats.EXTENDING_SWEEP_DAMAGE` | 9 | 9.63 |
| `CombatStats.NIGEKI_FIRST_DAMAGE` | 6 | 6.42 |
| `CombatStats.NIGEKI_SECOND_DAMAGE` | 15 | 16.05 |
| `CombatStats.SHUNKO_STRIKE_DAMAGE` | 14 | 14.98 |
| `CombatStats.ICE_DRAGON_DAMAGE` | 10 | 10.7 |
| `CombatStats.RYUSENKA_DAMAGE` | 18 | 19.26 |
| `CombatStats.TSUKISHIRO_DAMAGE` | 10 | 10.7 |
| `CombatStats.HAKUREN_DAMAGE` | 6 | 6.42 |
| `CombatStats.HAKKA_DAMAGE` | 16 | 17.12 |
| `CombatStats.SCATTER_DAMAGE` | 3.0 | 3.21 |
| `CombatStats.KAGEYOSHI_DAMAGE` | 3 | 3.21 |
| `CombatStats.SENKEI_DAMAGE` | 4 | 4.28 |
| `CombatStats.HOWL_DAMAGE` | 10 | 10.7 |
| `CombatStats.HIKOTSU_DAMAGE` | 26 | 27.82 |
| `CombatStats.FLAME_WAVE_DAMAGE` | 9 | 9.63 |
| `CombatStats.KYOKUJITSUJIN_DAMAGE` | 24 | 25.68 |
| `CombatStats.SHOOT_TO_KILL_DAMAGE` | 9 | 9.63 |
| `CombatStats.KAMISHINI_DAMAGE` | 14 | 14.98 |
| `CombatStats.BUTO_DAMAGE` | 12 | 12.84 |
| `CombatStats.NAKE_DAMAGE` | 10 | 10.7 |
| `CombatStats.NAKE_BANKAI_DAMAGE` | 16 | 17.12 |
| `CombatStats.RAIKOBEN_DAMAGE` | 30 | 32.1 |
| `CombatStats.DAGGER_DAMAGE` | 4 | 4.28 |
| `CombatStats.SHUNKO_DAMAGE` | 8 | 8.56 |
| `CombatStats.SHUNKO_BURST_DAMAGE` | 6 | 6.42 |
| `CombatStats.BONE_KNIFE_DAMAGE` | 4 | 4.28 |
| `CombatStats.BONE_SPEAR_MELEE_DAMAGE` | 5 | 5.35 |
| `CombatStats.BONE_SPEAR_THROWN_DAMAGE` | 7 | 7.49 |
| `PathStats.HEILIG_DAMAGE` | {0, 7, 11, 16, 16} | {0, 7.49, 11.77, 17.12, 17.12} |
| `PathStats.LICHT_REGEN_DAMAGE` | 4 | 4.28 |
| `PathStats.SEELE_SLASH_DAMAGE` | 11 | 11.77 |
| `PathStats.GRITZ_ART_DAMAGE` | 4 | 4.28 |
| `PathStats.SANKT_ZWINGER_DAMAGE` | 5 | 5.35 |
| `PathStats.SEELE_SCHNEIDER_DAMAGE` | 7 | 7.49 |
| `PathStats.SEELE_SCHNEIDER_ARROW_DAMAGE` | 16 | 17.12 |
| `PathStats.HEIZEN_DAMAGE` | 10 | 10.7 |
| `PathStats.SPRENGER_DAMAGE` | 24 | 25.68 |
| `PathStats.BRINGER_BLAST_DAMAGE` | 8 | 8.56 |
| `PathStats.BRINGER_BLADE_DAMAGE` | 12 | 12.84 |
| `PathStats.BRINGER_COMPLETED_DAMAGE` | 18 | 19.26 |
| `PathStats.COMPLETED_DAMAGE` | 4 | 4.28 |
| `PathStats.DIRTY_BOOTS_DAMAGE` | 8 | 8.56 |
| `PathStats.EL_DIRECTO_DAMAGE` | 16 | 17.12 |
| `PathStats.LA_MUERTE_DAMAGE` | 26 | 27.82 |
| `PathStats.SOUL_PULL_DAMAGE` | 10 | 10.7 |
| `PathStats.CLAW_DAMAGE` | {0, 6, 8, 8, 8} | {0, 6.42, 8.56, 8.56, 8.56} |
| `PathStats.SEALED_BLADE_DAMAGE` | 11 | 11.77 |
| `PathStats.RESURRECCION_CLAW_DAMAGE` | 15 | 16.05 |
| `PathStats.REND_DAMAGE` | 6 | 6.42 |
| `PathStats.REND_DAMAGE_ADJUCHAS` | 8 | 8.56 |
| `PathStats.HOLLOW_CERO_DAMAGE` | {0, 0, Cero, 26, 30} | {0, 0, Cero, 27.82, 32.1} |
| `PathStats.HOLLOW_ROAR_DAMAGE` | 4 | 4.28 |
| `PathStats.ACID_SPIT_DAMAGE` | 6 | 6.42 |
| `PathStats.POUNCE_DAMAGE` | 9 | 9.63 |
| `PathStats.CERO_DOBLE_MIN_DAMAGE` | 16 | 17.12 |
| `PathStats.CERO_DOBLE_MAX_DAMAGE` | 40 | 42.8 |
| `PathStats.BALA_DAMAGE` | 8 | 8.56 |
| `PathStats.GRAN_REY_CERO_DAMAGE` | 36 | 38.52 |

### Combat Designer

Imprint, rituals, shared rules:

| File / constant | Current | Recommended | Why |
| --- | --- | --- | --- |
| `CombatStats.JINZEN_IMPRINT_PER_SECOND` | 2 | 1 | Finding 3 |
| `CombatStats.JINZEN_REIATSU_PER_SECOND` | 2 | 5 | Finding 3. At level 0 to 5 regeneration pays for 30 to 45% of the time: about 20 Imprint a minute. The 60 s for the Shikai flag costs 120 net at level 10. |
| Jinzen in the Dangai (`Dimensions.md`; not hooked up yet) | Imprint and flag × 10 | × 3, and each second also gives `5 + level ÷ 2` spirit XP | Finding 21. 200 XP a crossing at level 10, 400 at level 30: about the hunting rate, with the chase as the price. |
| New: `IMPRINT_HITS_PER_TARGET` | no limit | 6 | Spam-click exploit |
| `CombatStats.COST_SHUNPO` | 8 | 10; doubled when the player is not on the ground | Finding 14 |
| `CombatStats.COOLDOWN_SHUNPO` | 15 ticks | 20 ticks | Finding 14 |
| `CombatStats.SOUL_CANDY_COOLDOWN_SECONDS` | 10 | 20 | Finding 16 |
| `CombatStats.TENSHINTAI_LEVEL` | 30 | 33 | Finding 11: the shortcut is the slower road |
| `CombatStats.MASK_DAMAGE_MULTIPLIER` scope | every damage source of a masked player | only when the weapon is in `bleachmod:zanpakuto`, or the damage is one of our techniques or a Cero | Finding 18 |
| `Techniques.launch` on a target | full velocity | × (1 − target's knockback resistance) | Juggling bosses |
| Freeze on a boss (`SpiritPressure.isBoss`) | Frozen and Slowness IV | no Frozen; Slowness II for the same time | Finding 4 |
| Freeze on a player | full time | 40% of the time | Finding 4, PvP |
| Tempering Stone used with a grown Zanpakuto in the other hand | nothing | +300 spirit XP, consumed | Finding 19 |
| `PathStats.REFORGE_LEVEL_COST` | 10 levels | 3 levels and 1 Vasto Core | Section 9 |
| `CombatStats` Imprint values, Resonance, Asauchi 5 / 1.6, sealed 7 / 1.6, release costs, Cero, Shihakusho | | keep | |

Sword forms (`ZanpakutoSpirit`, damage / attack speed):

| Sword | Shikai now | Shikai | Bankai now | Bankai |
| --- | --- | --- | --- | --- |
| Zangetsu | 10 / 1.2 | keep | 13 / 2.0 | keep |
| Hyorinmaru | 9 / 1.4 | 10 / 1.4 | 12 / 1.6 | 14 / 1.8 |
| Sode no Shirayuki | 9 / 1.6 | keep | 12 / 1.8 | 14 / 1.8 |
| Senbonzakura | 8 / 1.6 | keep | 11 / 1.8 | 12 / 1.8 |
| Zabimaru | 11 / 1.0 | 13 / 1.1 | 14 / 1.2 | 18 / 1.4 |
| Ryujin Jakka | 11 / 1.2 | keep | 15 / 1.6 | 15 / 1.8 |
| Shinso | 8 / 1.8 | keep | 11 / 2.2 | 12 / 2.0 |
| Benihime | 9 / 1.6 | keep | 12 / 1.8 | 13 / 1.8 |
| Suzumebachi | 6 / 2.4 | 5 / 2.0 | 9 / 2.0 | 7 / 2.0 |

Techniques (`CombatStats` for damage and cost; the cooldown is the argument in `Technique.java`, today `COOLDOWN_TECHNIQUE` = 20 ticks unless noted; add a named constant per technique):

| Technique | Constant | Current | Recommended | Why |
| --- | --- | --- | --- | --- |
| Homonka | `HOMONKA_MULTIPLIER` | 2.5 | 2.0 | Finding 7 |
| Flash Sting | `COST_FLASH_STING`; cooldown | 10; 1 s | 12; 3 s | Finding 7 |
| Ice Dragon | `ICE_DRAGON_DAMAGE`; cooldown | 8; 1 s | 10; 5 s | Freeze 3 s of every 5 |
| Ryusenka | `RYUSENKA_DAMAGE`; cooldown | 14; 1 s | 18; 8 s | Freeze 5 s of every 8 |
| Tsukishiro | `TSUKISHIRO_DAMAGE`; cooldown | 9; 1 s | 10; 4 s | Freeze 2 s of every 4 |
| Hakuren | cooldown | 1 s | 6 s | Slow 4 s of every 6 |
| Hakka no Togame | `HAKKA_DAMAGE`; cooldown | 12; 1 s | 16; 20 s | Area freeze is the strongest control in the mod |
| Scatter | `SCATTER_DAMAGE`; cooldown | 2.5; 1 s | 3.0; 1.5 s | The cast itself lasts 1 s |
| Kageyoshi | armour ignored; cooldown | none; 1 s | half (`PETAL_ARMOR_IGNORED`, as Scatter); 4 s | 12 → 24 damage against 18 armour |
| Senkei | `SENKEI_DAMAGE`; `SENKEI_SPEED`; cooldown | +6; +0.6; 1 s | +4; +0.2; 20 s | Up half the time; speed stops at 2.0 |
| Howl | `HOWL_DAMAGE`; cooldown | 8; 1 s | 10; 1.5 s | Zabimaru |
| Hikotsu Taiho | `HIKOTSU_DAMAGE`; `COST_HIKOTSU`; cooldown | 18; 35; 1 s | 26; 30; 2 s | Was the worst damage technique |
| Flame Wave | cooldown | 1 s | 1.5 s | Same as Getsuga |
| Kyokujitsujin | `KYOKUJITSUJIN_DAMAGE`; cooldown | 22; 1 s | 24; 6 s | One enormous slash, not a stream |
| Shoot to Kill | `SHOOT_TO_KILL_DAMAGE` | 8 | 9 | |
| Kamishini no Yari | `KAMISHINI_DAMAGE` (single shot only); cooldown | 12; 1 s | 14; 2 s | Buto keeps 12 a shot |
| Buto | cooldown | 1 s | 6 s | Burst |
| Nake | `NAKE_DAMAGE`; cooldown | 9; 1 s | 10; 1.5 s | |
| Nake (Bankai) | `NAKE_BANKAI_DAMAGE`; cooldown | 14; 1 s | 16; 1.5 s | |
| Chikasumi no Tate | cooldown | 1 s | 8 s | Finding 15 |
| Restructure | cooldown | 1 s | 12 s | Finding 15: 50 health a minute |
| Getsuga Tensho, Black Getsuga, Jakuho Raikoben | | | keep | The reference points. `GETSUGA_DAMAGE` 14 and `GETSUGA_BLACK_DAMAGE` 24 are not in `Zanpakuto.md`: the code wins, write them into the design. |

Other paths (`PathStats`):

| Constant | Current | Recommended | Why |
| --- | --- | --- | --- |
| `HEILIG_DAMAGE` | `{0, 6, 9, 13, 13}` | `{0, 7, 11, 16, 16}` | Section 7 |
| `SKLAVEREI_WEAKNESS_*` | Weakness II for 30 s | no Reiatsu regeneration for 30 s instead | Weakness does not touch the bow |
| `VOLLSTANDIG_DRAIN` | 4, on top of `Progression`'s 4 | 0 | Finding 12: `Progression` already takes 4 a second and stops regeneration |
| `COMPLETED_DRAIN` | 3, on top of `Progression`'s 4 | 0 | Finding 12. `Paths.md` says 3; 4 with no regeneration (the same as Bankai) is recommended so the three stage-3 forms last equally long |
| `CLAD_DRAIN` | 1.5, on top of `Progression`'s 0.5 | 1.0 | Total 1.5 as `Paths.md` says |
| `CLAD_ARMOR` | 8 | 4, and 10% less damage taken | Finding 13 |
| `COMPLETED_ARMOR` | 14 | 6, and 20% less damage taken | Finding 13 |
| `COMPLETED_DAMAGE` | 4 | superseded 2026-12-05: `FORM_DAMAGE` 2.14 / 4.28 / 6.42 by form, halved for the two Fullbrings that are not a blade; stage 4 is True Fullbring | Fullbringer rework, `Paths.md` |
| Licht Regen | 12 or 24 arrows at one target; only the first counted | every arrow lands ("Multi-hit rule" below, applied 2026-12-05), at 2.14 an arrow ("Balance pass" below) | The reset used the wrong timer |
| Blut Vene, Hirenkyaku, Bringer Light, Soul Pull, Ginto, Seele Schneider, uniform, haori, Royal Guard robes (20 armour, 10.5 toughness) | | keep | Robes sit level with netherite, under the pack's voidite |

#### Key powers (applied 2026-12-04)

**Changed 2026-12-05:** the stage-1 rows (Counter Stance, Zanjutsu Cut, Senka, Byakurai, Pfeil Burst, Seele Schneider Slash, Dirty Boots, Bringer Blast, Soul Pull, Roar, Rend, Acid Spit, Pounce) were raised and some made cheaper, and every technique now grows with the spirit level: section 16.2 has the current numbers, which win over this table.

Every role has at least two attacks at stage 1 and four by stage 2 on the four move keys (`Paths.md`, "Keys by role"). Costs sit between Shunpo (10) and Getsuga (20) for the basic moves and between Getsuga and a Bankai technique (30 to 50) for stage-3 moves; damage follows the sword techniques of the same stage (10 to 14 at stage 1 and 2, 16 to 26 at stage 3, 34 for the one Bankai finisher). Gathered moves wait through `Delayed.charge`. Every number is a named constant: Soul Reaper and sword moves in `CombatStats`, the other paths in `PathStats`.

| Move | Role, key | Cost | Cooldown | Damage and effect |
| --- | --- | --- | --- | --- |
| Counter Stance | Soul Reaper, Z off the sword | 8 | 3 s | 1 s window: the next melee blow is cancelled, the attacker takes 12 and is thrown back |
| Zanjutsu Cut | Soul Reaper, V sealed | 8 | 2 s | 10 in a 4.5-block, 80° cone |
| Senka | Soul Reaper, Sneak + V sealed | 10 | 4 s | step behind a foe within 10, 10 damage, Slowness II 2 s |
| Byakurai (Hado 4) | Soul Reaper, N stage 1 | 10 | 1.5 s | 9 to everything on a 24-block line |
| Shakkaho (Hado 31) | Soul Reaper, N stage 2 | 15 | 2 s | ball, 14, burst 2.5 |
| Sokatsui (Hado 33) | Soul Reaper, N stage 3+ | 22 | 3 s | 8-tick charge, 18 in a 10-block, 70° cone, knockback, 2 s fire |
| Sai (Bakudo 1) | Soul Reaper, Sneak + N stage 1 | 8 | 4 s | hold 1.5 s (the freeze rule: bosses only slowed, players 40%) |
| Hainawa (Bakudo 4) | Soul Reaper, Sneak + N stage 2 | 12 | 5 s | range 16, 4, pull, hold 2.5 s |
| Rikujokoro (Bakudo 61) | Soul Reaper, Sneak + N stage 3+ | 20 | 8 s | range 20, 6, hold 4 s |
| Rushing Cut | Zangetsu Shikai, Sneak + V | 15 | 3 s | dash 8, 12 on the path |
| Getsuga Jujisho | Tensa Zangetsu, Sneak + V | 30 | 4 s | two cuts 5 ticks apart, 14 each, 6-block 60° cone |
| Guncho Tsurara | Hyorinmaru, Sneak + V | 20 | 4 s | 3 volleys of 5, Slowness 2 s |
| Sennen Hyoro | Daiguren, Sneak + V | 35 | 10 s | 12-tick charge, radius 3.5 at range 16, 20, freeze 3 s |
| Shirafune | Hakka no Togame, Sneak + V | 25 | 5 s | 16 on a 14-block line, Slowness III |
| Gokei | Senbonzakura, Sneak + V | 25 | 6 s | 3 × 6 in radius 3 at range 16, half armour |
| Whip Sweep | Zabimaru, Sneak + V | 18 | 3 s | 10 in a 7-block, 160° arc, knockback |
| Higa Zekko | Hihio Zabimaru, Sneak + V | 35 | 8 s | 3 × 9 in radius 4 at range 18 |
| Jokaku Enjo | Ryujin Jakka, Sneak + V | 30 | 10 s | ring radius 6, 6 pulses of 3, fire 3 s |
| Tenchi Kaijin | Zanka no Tachi, Sneak + V | 50 | 20 s | 12-tick charge, 34 on a 16-block line |
| Extending Sweep | Shinso, Sneak + V | 16 | 3 s | 9 in a 10-block, 70° cone |
| Nigeki Kessatsu | Suzumebachi, Sneak + V | 14 | 4 s | 6, then 15 six ticks later if the first landed |
| Shunko | Jakuho Raikoben, Sneak + V | 30 | 8 s | 20 in radius 4, knockback |
| Pfeil Burst | Quincy, V stage 1 | 8 | 1.5 s | 3 arrows at 50% of `HEILIG_DAMAGE` |
| Seele Schneider Slash | Quincy, V with a Seele Schneider in the main hand | 10 | 2.5 s | 11 in a 4-block, 90° cone, 3 Reiatsu back on a hit |
| Heizen | Quincy, N below level 20 (then Blut Vene) | 14 | 3 s | Ginto Heizen from the hand (`HEIZEN_DAMAGE` 10, 10 long) |
| Gritz | Quincy: off the keys since 2026-12-05, the Ginto tube only (`PathTechnique.GRITZ` is kept) | 15 | 8 s | range 16, 4, hold 3 s |
| Sankt Zwinger | Quincy, N in Vollständig (stage 3+) | 30 | 15 s | 10-tick charge, radius 4.5 at range 16, 10 pulses of 5, Slowness III |
| Dirty Boots | Fullbringer, Z at stage 1 (basic); N in a form for the Dirty Boots Fullbring | 10; 12 / 20 / 20 by form | 3 s | 10 in radius 4, thrown up; by form 14 / 20 / 26 in radius 4 / 5 / 5; x 1.25 on dirt, mud, sand or gravel |
| El Directo | Fullbringer (Brazo Derecha de Gigante), V in a form | 14 / 20 / 20 | 3 s | 10-tick charge, 16 / 22 / 28 on a 12-block line, knockback 1.6 |
| La Muerte | Fullbringer (Brazo Derecha de Gigante), N in a form | 25 / 35 / 35 | 12 s | 14-tick charge, 20 / 30 / 36 in radius 3.5 at range 6, crater 1.5 / 2.5 / 2.5 |
| Bringer Blast | Fullbringer, V out of a form | 12 | 1.5 s | wave, 12, first foe, knockback |
| Soul Pull | Fullbringer, N out of a form (from stage 1) | 10 | 1.5 s | the block looked at (10 blocks) thrown, 10 |
| Blade wave | Fullbringer (Cross of Scaffold), V in a form | 15 / 25 / 25 | 1.5 s | crescent 15 / 24 / 30; gathered 8 ticks and piercing from Completed |
| Scaffold Rush | Fullbringer (Cross of Scaffold), N in a form | 15 / 22 / 22 | 3 s | step 8 blocks, 14 / 20 / 26 to everything on the path |
| Dirty Kick | Fullbringer (Dirty Boots), V in a form | 14 / 20 / 20 | 2.5 s | leap to the foe in sight within 10, 15 / 22 / 28, knockback 1.2 |
| Roar | Hollow, Z stages 1-2 | 8 | 5 s | 4 in an 8-block, 80° cone, Slowness II and Weakness 3 s |
| Acid Spit | Hollow, N stage 1 | 6 | 1.5 s | 6 and poison (the Hollow mobs' shot) |
| Pounce | Hollow, N stage 2 | 8 | 3 s | leap to a foe within 10, 9 |
| Cero Doble | Hollow, use (right click) the Sealed Blade, stage 3+ | 20 | 10 s | 1.5 s window: the next shot is swallowed and fired back as a Cero (1.2 × its damage, 16 to 40) |

#### Multi-hit rule (applied 2026-12-05)

**The rule.** Every hit of a player's technique or shot lands in full and leaves the target's hurt cooldown as it found it. One helper does it, `Techniques.hurtFull`: it is behind `Techniques.hurt` (every cone, line, area and pulse) and behind every `BleachProjectile` a player owns (other lanes: `CombatHooks.hurtIgnoringCooldown`). A multi-hit technique's damage on one target is therefore hits x damage a hit, as its row says. Sword blows, mobs' attacks and mobs' shots keep the vanilla cooldown, and a technique no longer eats the sword blow that follows it. One shot hurts one target once: what it strikes takes the direct hit and is left out of that shot's burst.

**Why it was needed.** Vanilla ignores a hit that arrives within 10 ticks of the last one unless it is larger, and then deals only the difference. In 26.3 that timer is `LivingEntity.damageCooldownTime`. The code reset `Entity.setInvulnerableTime(0)`, which is a different timer (spawn protection), so nothing was reset: hits closer than 10 ticks were dropped, and any technique used within half a second of a sword blow lost that blow's damage. The Training Dummy has no cooldown of its own, so it always showed the full figures. "Landed before" below is one fresh target with no sword blows; "Now" is the design total.

**On a crowd.** Cones, lines and areas hit every foe in the shape on every pulse, with no cap and no falloff. A piercing shot hits each foe on its path once. Any other shot stops at the first foe; a burst gives the others in its radius 60% (Cero, Gran Rey Cero) or the full damage (Shakkaho, Nake, Hikotsu Taiho, Jakuho Raikoben). The arrows of Licht Regen and Pfeil Burst are separate shots, so a crowd shares them and one large or close target can take all of them.

**Also made the same for all:** a player's shots now take the forged sword's technique bonus (Temper +4% a level, Cross tsuba) when fired, as the other techniques already did. The mask (x 1.5), the Limiter Seal (x 0.8), the skill tree's technique damage and the pack factors were already applied to every technique hit and every shot in one place (`CombatEvents.onIncomingDamage`, `CharmEffects.onIncomingDamage`).

Damage before armour and bonuses, after the +7%. "A Reiatsu" and "a second" divide the total by the cost and by the cooldown.

| Attack | Role, stage | Cost | Cooldown | Hits x damage | Landed before | Now (design total) | A Reiatsu | A second of cooldown | Reaches |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Counter Stance | Soul Reaper 1 | 8 | 3 s | 1 x 12.84 | same | 12.84 | 1.6 | 4.28 | the attacker whose blow it turns |
| Zanjutsu Cut | Soul Reaper 1, sealed | 8 | 2 s | 1 x 10.7 | same | 10.7 | 1.34 | 5.35 | cone 4.5, all in it |
| Senka | Soul Reaper 1, sealed | 10 | 4 s | 1 x 10.7 | same | 10.7 | 1.07 | 2.67 | one foe, step behind |
| Byakurai | Soul Reaper 1 | 10 | 1.5 s | 1 x 9.63 | same | 9.63 | 0.96 | 6.42 | line 24, all on it |
| Shakkaho | Soul Reaper 2 | 15 | 2 s | 1 x 14.98 | same | 14.98 | 1 | 7.49 | ball; burst 2.5 at full damage to the rest |
| Hainawa | Soul Reaper 2 | 12 | 5 s | 1 x 4.28 | same | 4.28 | 0.36 | 0.86 | one foe; control |
| Sokatsui | Soul Reaper 3 | 22 | 3 s | 1 x 19.26 | same | 19.26 | 0.88 | 6.42 | cone 10, all in it |
| Rikujokoro | Soul Reaper 3 | 20 | 8 s | 1 x 6.42 | same | 6.42 | 0.32 | 0.8 | one foe; control |
| Getsuga Tensho | Zangetsu Shikai | 15 | 1.5 s | 1 x 14.98 | same | 14.98 | 1 | 9.99 | piercing crescent |
| Rushing Cut | Zangetsu Shikai | 15 | 3 s | 1 x 12.84 | same | 12.84 | 0.86 | 4.28 | dash line 8 |
| Ice Dragon | Hyorinmaru Shikai | 18 | 5 s | 1 x 10.7 | same | 10.7 | 0.59 | 2.14 | first foe; freeze 3 s |
| Guncho Tsurara | Hyorinmaru Shikai | 20 | 4 s | 3 x 5.35 | **5.35** | 16.05 | 0.8 | 4.01 | cone 10, all in it each volley |
| Tsukishiro | Sode no Shirayuki Shikai | 16 | 4 s | 1 x 10.7 | same | 10.7 | 0.67 | 2.67 | radius 2.5; freeze 2 s |
| Hakuren | Sode no Shirayuki Shikai | 20 | 6 s | 1 x 6.42 | same | 6.42 | 0.32 | 1.07 | cone 10, one wave; control |
| Scatter | Senbonzakura Shikai | 14 | 1.5 s | 5 x 3.21 | **6.42** | 16.05 | 1.15 | 10.7 | cone 9, all in it each hit; half armour |
| Gokei | Senbonzakura Shikai | 25 | 6 s | 3 x 6.42 | **12.84** | 19.26 | 0.77 | 3.21 | radius 3 at range 16; half armour |
| Howl | Zabimaru Shikai | 12 | 1.5 s | 1 x 10.7 | same | 10.7 | 0.89 | 7.13 | line 8, all on it |
| Whip Sweep | Zabimaru Shikai | 18 | 3 s | 1 x 10.7 | same | 10.7 | 0.59 | 3.57 | arc 7, all in it |
| Flame Wave | Ryujin Jakka Shikai | 20 | 1.5 s | 1 x 12.84 | same | 12.84 | 0.64 | 8.56 | piercing crescent; burns 5 s |
| Jokaku Enjo | Ryujin Jakka Shikai | 30 | 10 s | 6 x 3.21 | same | 19.26 | 0.64 | 1.93 | radius 6 round the caster, 3 s |
| Shoot to Kill | Shinso Shikai | 12 | 2 s | 1 x 9.63 | same | 9.63 | 0.8 | 4.82 | line 24, all on it |
| Extending Sweep | Shinso Shikai | 16 | 3 s | 1 x 9.63 | same | 9.63 | 0.6 | 3.21 | cone 10, all in it |
| Nake | Benihime Shikai | 15 | 1.5 s | 1 x 10.7 | same | 10.7 | 0.71 | 7.13 | shot; burst 2 at full damage to the rest |
| Nigeki Kessatsu | Suzumebachi Shikai | 14 | 4 s | 6.42 + 16.05 | **16.05** | 22.47 | 1.6 | 5.62 | one foe: 6.42, then 16.05 |
| Black Getsuga | Tensa Zangetsu | 25 | 1.5 s | 1 x 25.68 | same | 25.68 | 1.03 | 17.12 | piercing crescent |
| Getsuga Jujisho | Tensa Zangetsu | 30 | 4 s | 2 x 14.98 | **14.98** | 29.96 | 1 | 7.49 | cone 6, all in it each cut |
| Ryusenka | Daiguren Hyorinmaru | 30 | 8 s | 1 x 19.26 | same | 19.26 | 0.64 | 2.41 | piercing dragon; freeze 5 s |
| Sennen Hyoro | Daiguren Hyorinmaru | 35 | 10 s | 1 x 21.4 | same | 21.4 | 0.61 | 2.14 | radius 3.5 at range 16; freeze 3 s |
| Hakka no Togame | Hakka no Togame | 45 | 20 s | 1 x 17.12 | same | 17.12 | 0.38 | 0.86 | radius 7; freeze 5 s |
| Shirafune | Hakka no Togame | 25 | 5 s | 1 x 17.12 | same | 17.12 | 0.68 | 3.42 | line 14, all on it |
| Kageyoshi | Senbonzakura Kageyoshi | 32 | 4 s | 12 x 3.21 | **19.26** | 38.52 | 1.2 | 9.63 | radius 5 at range 20, 3 s; half armour |
| Hikotsu Taiho | Hihio Zabimaru | 30 | 2 s | 1 x 27.82 | same | 27.82 | 0.93 | 13.91 | beam; burst 4 at full damage to the rest |
| Higa Zekko | Hihio Zabimaru | 35 | 8 s | 3 x 9.63 | **19.26** | 28.89 | 0.83 | 3.61 | radius 4 at range 18 |
| Kyokujitsujin | Zanka no Tachi | 45 | 6 s | 1 x 25.68 | same | 25.68 | 0.57 | 4.28 | cone 6, all in it; burns |
| Tenchi Kaijin | Zanka no Tachi | 50 | 20 s | 1 x 36.38 | same | 36.38 | 0.73 | 1.82 | line 16, all on it |
| Kamishini no Yari | Kamishini no Yari | 22 | 2 s | 1 x 14.98 | same | 14.98 | 0.68 | 7.49 | line 48, all on it; Wither II 5 s |
| Buto | Kamishini no Yari | 30 | 6 s | 3 x 12.84 | **25.68** | 38.52 | 1.28 | 6.42 | line 48, all on it each thrust |
| Nake (Bankai) | Benihime Aratame | 15 | 1.5 s | 1 x 17.12 | same | 17.12 | 1.14 | 11.41 | shot; burst 3 at full damage to the rest |
| Jakuho Raikoben | Jakuho Raikoben | 50 | 30 s | 1 x 32.1 | same | 32.1 | 0.64 | 1.07 | missile; burst 6 at full damage to the rest |
| Shunko | Jakuho Raikoben | 30 | 8 s | 1 x 21.4 | same | 21.4 | 0.71 | 2.68 | radius 4 round the caster |
| Shunko Wraps burst | artifact | 12 | 3 s | 1 x 6.42 | same | 6.42 | 0.54 | 2.14 | cone 4, all in it |
| Heilig Pfeil | Quincy 1 / 2 / 3+ | 2 | 1 s | 1 x 7.49 / 11.77 / 17.12 | same | 7.49 / 11.77 / 17.12 | 3.75 / 5.89 / 8.56 | 7.49 / 11.77 / 17.12 | one arrow a full draw (1 s): 7.49 / 11.77 / 17.12 |
| Pfeil Burst | Quincy 1 | 8 | 1.5 s | 3 x 3.75 | **3.75** | 11.24 | 1.4 | 7.49 | 3 arrows down the look, each stops at the first foe |
| Seele Schneider Slash | Quincy 1+, blade in hand | 10 | 2.5 s | 1 x 11.77 | same | 11.77 | 1.18 | 4.71 | cone 4, all in it |
| Heizen | Quincy 1, below level 20 | 14 | 3 s | 1 x 10.7 | same | 10.7 | 0.76 | 3.57 | line 10, all on it |
| Gritz | Quincy (the Ginto tube; off the keys) | 15 | 8 s | 1 x 4.28 | same | 4.28 | 0.29 | 0.54 | one foe; control |
| Licht Regen | Quincy 2 | 20 | 2 s | 12 x 2.14 | **2.14** | 25.68 | 1.28 | 12.84 | 12 arrows in a 14 degree cone, each stops at the first foe |
| Licht Regen (Vollstandig) | Quincy 3+ | 20 | 2 s | 24 x 2.14 | **2.14** | 51.36 | 2.57 | 25.68 | 24 piercing arrows in the same cone |
| Sankt Zwinger | Quincy 3+, in Vollstandig | 30 | 15 s | 10 x 5.35 | same | 53.5 | 1.78 | 3.57 | radius 4.5 at range 16, 5 s |
| Bringer Blast | Fullbringer, out of a form | 12 | 1.5 s | 1 x 12.84 | same | 12.84 | 1.07 | 8.56 | wave, first foe; knockback |
| Dirty Boots (basic) | Fullbringer 1 | 10 | 3 s | 1 x 10.7 | same | 10.7 (13.38 on dirt) | 1.07 | 3.57 | radius 4 round the caster |
| Soul Pull | Fullbringer, out of a form | 10 | 1.5 s | 1 x 10.7 | same | 10.7 | 1.07 | 7.13 | thrown block, first foe |
| Blade wave | Cross of Scaffold: Clad / Completed / True | 15 / 25 / 25 | 1.5 s | 1 x 16.05 / 25.68 / 32.1 | same | 16.05 / 25.68 / 32.1 | 1.07 / 1.03 / 1.28 | 10.7 / 17.12 / 21.4 | wave, first foe; piercing from Completed |
| Scaffold Rush | Cross of Scaffold: Clad / Completed / True | 15 / 22 / 22 | 3 s | 1 x 14.98 / 21.4 / 27.82 | new | 14.98 / 21.4 / 27.82 | 1 / 0.97 / 1.26 | 4.99 / 7.13 / 9.27 | step 8, all on the path |
| El Directo | Brazo Derecha de Gigante: Clad / Completed / True | 14 / 20 / 20 | 3 s | 1 x 17.12 / 23.54 / 29.96 | same | 17.12 / 23.54 / 29.96 | 1.22 / 1.18 / 1.5 | 5.71 / 7.85 / 9.99 | line 12, all on it |
| La Muerte | Brazo Derecha de Gigante: Clad / Completed / True | 25 / 35 / 35 | 12 s | 1 x 21.4 / 32.1 / 38.52 | same | 21.4 / 32.1 / 38.52 | 0.86 / 0.92 / 1.1 | 1.78 / 2.68 / 3.21 | radius 3.5 at range 6 |
| Dirty Kick | Dirty Boots: Clad / Completed / True | 14 / 20 / 20 | 2.5 s | 1 x 16.05 / 23.54 / 29.96 | new | 16.05 / 23.54 / 29.96 | 1.15 / 1.18 / 1.5 | 6.42 / 9.42 / 11.98 | one foe in sight within 10, leap |
| Stomp (Dirty Boots) | Dirty Boots: Clad / Completed / True | 12 / 20 / 20 | 3 s | 1 x 14.98 / 21.4 / 27.82 | new | 14.98 / 21.4 / 27.82 (x 1.25 on dirt) | 1.25 / 1.07 / 1.39 | 4.99 / 7.13 / 9.27 | radius 4 / 5 / 5 round the caster |
| Rend | Hollow 1 | 8 | 3 s | 1 x 6.42 | same | 6.42 | 0.8 | 2.14 | cone 3.5, all in it |
| Roar | Hollow 1-2 | 8 | 5 s | 1 x 4.28 | same | 4.28 | 0.54 | 0.86 | cone 8; control |
| Acid Spit | Hollow 1 | 6 | 1.5 s | 1 x 6.42 | same | 6.42 | 1.07 | 4.28 | lobbed, first foe; poison 4 s |
| Pounce | Hollow 2 | 8 | 3 s | 1 x 9.63 | same | 9.63 | 1.2 | 3.21 | one foe, leap |
| Bala | Hollow 3+ (bare fist; N in Resurrección) | 6 | 0.5 s | 1 x 8.56 | same | 8.56 | 1.43 | 17.12 | bolt, first foe |
| Cero (masked) | Soul Reaper 4 | 30 | 2.5 s | 1 x 21.4 x hold | same | 8.56 to 32.1 (x 1.5 mask: 12.84 to 48.15) | 0.29 to 1.07 | 3.42 to 12.84 | first foe; burst 2.5 x hold at 60% |
| Cero | Hollow 2 / 3 / 4 | 30 | 2.5 s | 1 x 21.4 / 27.82 / 32.1 x hold | same | full hold 32.1 / 41.73 / 48.15 | 1.07 / 1.39 / 1.61 | 12.84 / 16.69 / 19.26 | first foe; burst 2.5 x size x hold at 60% |
| Cero Doble | Hollow 3+ | 20 | 10 s | 1 x (1.2 x the shot swallowed) | same | 17.12 to 42.8 | 0.86 to 2.14 | 1.71 to 4.28 | first foe; burst 2.5 at 60% |
| Gran Rey Cero | Hollow 4, released | 60 + 4 health | 20 s | 1 x 38.52 x hold | same | 15.41 to 57.78 | 0.26 to 0.96 | 0.77 to 2.89 | first foe; burst 5 x hold at 60% |

Not in the table: Flash Sting (a sword blow's damage, doubled on a marked target), Sai, Senkei, Chikasumi no Tate and Restructure (no damage), the thrown Seele Schneider (17.12, piercing) and Ginto Sprenger (25.68), which are items.

**Changed by the rule** (one target): Guncho Tsurara 5.35 to 16.05, Scatter 6.42 to 16.05, Gokei 12.84 to 19.26, Nigeki Kessatsu 16.05 to 22.47, Getsuga Jujisho 14.98 to 29.96, Kageyoshi 19.26 to 38.52, Higa Zekko 19.26 to 28.89, Buto 25.68 to 38.52, Pfeil Burst 5.24 to 15.73, Licht Regen 4.28 to as much as 51.36 (102.72 in Vollstandig). Jokaku Enjo and Sankt Zwinger pulse every 10 ticks and always landed in full. No damage constant was changed: each total is what its row in "Key powers", `Zanpakuto.md` or `Paths.md` already described.

**Balance pass (applied 2026-12-05, owner: "apply the best balances").** The outliers the rule showed up, and what was done. The tables above already carry the new numbers. Rule of thumb used: on one target, moves of the same stage and cost within about 25% of each other in damage a Reiatsu. Nothing here is play-tested.

| Attack | What stood out | Before | After | Constant |
| --- | --- | --- | --- | --- |
| Licht Regen | 2.57 damage a Reiatsu at stage 2 when every arrow found one target, against about 1 for its peers | 12 x 4.28 = 51.36 (24 x = 102.72) for 20 | 12 x 2.14 = 25.68 (24 x = 51.36) for 20; cooldown stays 2 s | `PathStats.LICHT_REGEN_DAMAGE` 4.28 to 2.14 |
| Pfeil Burst | 2.62 a Reiatsu at stage 1, more than a stage-2 special | 3 x 5.24 = 15.73 for 6 | 3 x 3.75 = 11.24 for 8 (1.4 a Reiatsu) | `PFEIL_BURST_SHARE` 0.7 to 0.5, `COST_PFEIL_BURST` 6 to 8 |
| El Directo | 17.12 at stage 1, where the other paths had 9 to 13 | N at stage 1 | a move of the Clad form (stage 2) of one Fullbring; stage 1 has Bringer Blast 12.84 and Soul Pull 10.7 | the Fullbringer rework, `Paths.md` |
| Fang Necklace | +2 on every hit: +24 to Kageyoshi and Licht Regen | every hit | every sword blow; a technique or shot on one target at most once in 1.5 s (Licht Regen +2, Kageyoshi +4, Sankt Zwinger +8, Getsuga +2 each cast) | `CombatStats.FANG_TECHNIQUE_INTERVAL` 30 ticks, `CharmEffects.fangApplies` |
| Shunko (Jakuho Raikoben) | half of the other Bankai second techniques | 14.98 | 21.4 | `SHUNKO_STRIKE_DAMAGE` |
| Flame Wave | the weakest Shikai special for its cost (0.48 a Reiatsu) | 9.63 for 20 | 12.84 for 20 (0.64, about 0.9 with the burn) | `FLAME_WAVE_DAMAGE` |
| Zanjutsu Cut | 1.78 a Reiatsu, the cheapest damage a Soul Reaper had | cost 6 | cost 8 (1.34) | `COST_ZANJUTSU_CUT` |
| Bala | 2.14 a Reiatsu twice a second, and it now always lands between sword blows | cost 4 | cost 6 (1.43); also off the Sealed Blade's kit: V is Bala from the bare fist and Cero with the blade drawn | `COST_BALA` |
| Fullbringer | lowest of the paths at every stage and nothing at stage 4 | Blast 8.56, blade wave 12.84 / 19.26 for 12, La Muerte 27.82 | three Fullbrings with their own moves, a stage 4; see the rows above | `PathStats`, Fullbringer block |

Left as they are, on purpose: Black Getsuga (the reference point by ruling), Jakuho Raikoben and Tenchi Kaijin (finishers with large areas), the held Cero (owner ruling 2026-12-04), Sklaverei giving +50% to arrows only (matches "free arrows"; `Paths.md` now says so).

| Best single cast on one target | Soul Reaper | Quincy | Fullbringer | Hollow |
| --- | --- | --- | --- | --- |
| Stage 1 | 10.7 to 12.84 | 11.24 | 12.84 (13.38 stomp on dirt) | 6.42 |
| Stage 2 | 16 to 22 | up to 25.68 | 16.05 to 17.12 (21.4 La Muerte on 12 s) | up to 32.1 (held Cero) |
| Stage 3 | 26 to 39 | 53.5 over 5 s (Sankt Zwinger), up to 51.36 a volley | 23.54 to 32.1 | up to 41.73 |
| Stage 4 | x 1.5 with the mask | arrows x 1.5 for 10 s on entering Vollständig | 29.96 to 38.52 | 57.78 |

The Fullbringer sits a little under the Soul Reaper on a single cast at stages 3 and 4 because its form also gives armour, damage reduction, speed and melee damage with whatever weapon the pack provides (section 7), and Bringer Light is the cheapest step in the mod (4 Reiatsu, 0.4 s).

Not verified in game: every figure above is arithmetic from the constants and the 26.3 source. Each hit now also gives its own knockback and hurt flash, which may push a target out of a pulsing area sooner than before.

#### Cero craters

Every Cero carves a crater where it bursts (`combat/WorldDamage.java`, constants in `CombatStats`, "World damage"). The radius is smaller than the damage blast, so a crater never reaches past the splash.

| Constant | Value | Notes |
| --- | --- | --- |
| `CERO_CRATER_RED` | 2 | the player's masked Cero; red Hollows and Espada. A Hollow player's Cero takes it times its stage size (`PathStats.HOLLOW_CERO_SIZE`: 2, 2.7, 3.4 at stages 2, 3, 4), before `craterSize` and the caps |
| `CERO_CRATER_GREEN` | 3 | Ulquiorra |
| `CERO_CRATER_BLACK` | 4 | Cero Oscuras, the Horned Hollow; the size for a Gran Rey Cero |
| `CERO_CRATER_METRALLETA` | 1 | each of Starrk's ten shots |
| `CERO_CRATER_PER_BODY_BLOCK`, `_BODY_FROM`, `_GIANT_MAX` | +0.4 a block of height above 2, up to 5 | a Gillian's Cero is 5 |
| `CRATER_FLATTEN`, `CRATER_RAGGED` | 0.75, 0.2 | a slightly flat bowl with a ragged rim |
| `CRATER_MAX_HARDNESS` | 20 | ancient debris (30), obsidian (50) and tougher survive |
| `CRATER_DROP_MAX_RADIUS` | 2 | bigger craters drop no items |
| `CRATER_MAX_BLOCKS`, `CRATER_BLOCKS_PER_TICK` | 1,500, 200 | centre first, rim last, spread over ticks |
| `CRATER_MIN_RADIUS`, `CRATER_MAX_RADIUS` | 0.75, 12 | after the config factor |

Never broken: block entities, unbreakable blocks, the `bleachmod:cero_proof` tag (Sekkiseki, gates and portals, forge and altar parts, structure keys, mask trophies), pieces of this mod's generated structures. A player's Cero breaks only where that player could (no Adventure or Spectator, spawn protection); a mob's only under mob griefing. None in Upgrade Arsenal's arcs; with Upgrade Arsenal 1.5.0 its `blockDamage` switch and protected regions apply too. Config: `ceroCraters` (on) and `craterSize` (1.0), section 13.4.

#### Held Cero charge (added 2026-12-04)

The owner's ruling: a Cero takes at most 3 seconds to charge, can be let go early, and its power and explosiveness follow how long it was held. Three Ceros work this way: the masked Soul Reaper's Cero (`Abilities`), the Hollow player's Cero and Gran Rey Cero (`Hollow`). Holding the key gathers the charge at the hand; letting go fires it along the look the player has then; at the cap it fires by itself. The cost is paid at the press; the key's cooldown starts at the press as before. Mob and boss Ceros are unchanged (fixed wind-ups). Code: `combat/Delayed.hold`; the client sends `net.ChargeReleasePayload` when the key that started it is up. Constants in `CombatStats`, "Held Cero charge".

Multiplier on damage, damage blast and crater: `CERO_HOLD_BASE + CERO_HOLD_GAIN × f`, where f = ticks held / `CERO_HOLD_MAX_TICKS` (0 to 1).

| Held | f | Multiplier |
|---|---|---|
| 5 ticks (shortest shot) | 0.08 | 0.40 |
| 1 s | 0.33 | 0.70 |
| 1.5 s | 0.5 | 0.90 |
| 2 s | 0.67 | 1.10 |
| 3 s (cap, fires by itself) | 1 | 1.50 |

| Constant | Value | Meaning |
|---|---|---|
| `CERO_HOLD_MAX_TICKS` | 60 | the cap; the shot goes by itself here (also if no release ever arrives) |
| `CERO_HOLD_MIN_TICKS` | 5 | let go sooner and it fizzles: no shot |
| `CERO_HOLD_BASE`, `CERO_HOLD_GAIN` | 0.3, 1.2 | the curve above |
| `CERO_FIZZLE_REFUND` | 0.5 | share of the paid Reiatsu given back on a fizzle; the cooldown stays. Gran Rey's blood price is never given back |
| `GRAN_REY_HOLD_SLOW_AMPLIFIER` | 3 | Gran Rey Cero: Slowness IV while it gathers (it used to root the player for its whole fixed wind-up) |

Dropped with no shot and no refund: death, leaving the level, Bound or Sekkiseki-suppressed, switching the held item or hotbar slot, the mask coming off (masked Cero). A full charge (1.5 ×) is stronger than the old fixed Cero (1 ×); a Cero tapped out at once is much weaker. The crater keeps the limits of "Cero craters" (minimum radius 0.75, maximum 12).

#### Technique marks

Techniques change the world where the anime does (`combat/TerrainMarks.java` for the shapes, `combat/WorldDamage.java` for the rules, constants in `CombatStats`, "Technique marks"). Shikai marks are small; Bankai marks are the ones a player remembers. Switch: game rule `bleachmod:zanpakuto_terrain` (on); Ceros keep `ceroCraters`. The protected list, permission checks and Upgrade Arsenal rules above apply to every mark; a mob's or NPC boss's mark also needs mob griefing. Technique marks drop nothing. Raised ice is spirit ice (no drops, no item) that shatters by itself through a saved scheduled tick; ground conversion lasts.

| Attack | Mark | Constants | Value |
| --- | --- | --- | --- |
| all | per-mark plan cap; queue limit; changes per tick (shared with Ceros) | `MARK_MAX_BLOCKS`, `MARK_QUEUE_MAX`, `CRATER_BLOCKS_PER_TICK` | 1,200; 6,000; 200 |
| all | never removed: hardness above / blast resistance at or above | `CRATER_MAX_HARDNESS`, `MARK_MAX_BLAST_RESISTANCE` | 20; 600 (obsidian 1,200 survives, Bankai included) |
| flying techniques | no trail in the first blocks of flight | `TRAIL_START` | 2.5 |
| Getsuga Tensho | gouge 1 wide x 1 deep along the ground, 24 long, at most 80 blocks; wall slot 2 deep x 3 tall | `GETSUGA_GOUGE_*`, `GETSUGA_IMPACT_*` | half width 0.5, below 2.2, above 0.8 |
| Black Getsuga (Tensa) | gouge 3 wide x 2 deep, 40 long, at most 400; wall slot 4 deep x 5 tall | `GETSUGA_BLACK_GOUGE_*`, `GETSUGA_BLACK_IMPACT_*` | half width 1.3, below 3.2, above 1.2 |
| Hikotsu Taiho | crater (Cero bowl, no drops) | `HIKOTSU_CRATER` | 4 |
| Jakuho Raikoben | crater, the largest in the mod | `RAIKOBEN_CRATER` | 7 |
| Ryujin Jakka flame wave | scorch band under its path (3 wide, 20 long, max 160), scorch ball where it lands; grass to dirt (coarse in the core), leaves and plants burn away, snow and ice melt, sand to glass in the core, fire on 15% of open core spots | `FLAME_TRAIL_*`, `FLAME_IMPACT_RADIUS`, `SCORCH_CORE`, `SCORCH_FIRE_CHANCE` | 1.5 / 3 / 20 / 160; 3.5; 0.5; 0.15 |
| Kyokujitsujin | slit 1 wide, 3 deep, 2 up, 8 long from 1.5 ahead; walls and floor scorched, 40% of their stone to magma, no fire | `KYOKUJITSUJIN_CUT_*`, `KYOKUJITSUJIN_MAGMA_CHANCE` | 0.5 / 3 / 2 / 8 / 1.5; 0.4 |
| Ice dragon (Hyorinmaru) | frozen band under its path (2 wide, 20 long, max 120); where it lands: ground frozen over (radius 4: water to ice, soil and sand to snow blocks, stone to packed ice, snow layers, fire out) and 5 leaning spikes, the middle one 5 tall; spikes last 30 s | `ICE_DRAGON_TRAIL_*`, `ICE_DRAGON_FREEZE_RADIUS`, `ICE_DRAGON_SPIKE*`, `ICE_DRAGON_ICE_TICKS` | 4; 5 spikes, 5 tall, spread 2.5, base 1; 600 ticks |
| Hyorinmaru released (walking) | every 4 ticks: water under and round the feet to frosted ice (melts as frost walker's), 35% of open ground to a frost film that melts in 8 s; radius 2 (Shikai), 3.5 (Bankai) | `FROST_STEP_*`, `FROST_FILM_*` | 4; 2 / 3.5; 0.35; 160 ticks |
| Ryusenka (Daiguren) | frozen band (4 wide, 36 long, max 400); a field of ice radius 8; a pillar radius 1.6, 7 tall round the struck spot (around, never inside, the target) that shatters after 6 s; 9 spikes, the middle one 10 tall, base 1.6, spread 5.5, last 60 s | `RYUSENKA_*` | as listed |
| Tsukishiro | circle frozen over (radius 3); a round column radius 2.5, 9 tall rises from it and shatters after 3 s | `TSUKISHIRO_FREEZE_RADIUS`, `TSUKISHIRO_PILLAR_*` | 3; 9; 60 ticks |
| Hakuren | cone frozen over; ridges of ice every 2 blocks along the wave, up to 3 tall, leaning with it, 25 s | `HAKUREN_RIDGE_*`, `HAKUREN_ICE_TICKS`, `HAKUREN_CRYSTAL_CHANCE` | 2; 3; 500 ticks; 0.03 |
| Hakka no Togame | everything within 10 (4 down, 4 up) frosts white: snow on all open ground, water iced, fire out, 10% spirit-ice crystals | `HAKKA_FREEZE_*`, `HAKKA_SNOW_CHANCE`, `HAKKA_CRYSTAL_CHANCE` | 10 / 4 / 4; 1.0; 0.1 |
| Senbonzakura | shreds `#bleachmod:petal_shreddable` only (leaves, plants, flowers, wool, carpets, glass): Scatter in its 9-block cone, Kageyoshi radius 7, Senkei radius 8; then pink petals on 12% of open ground | `*_SHRED_*`, `PETAL_CHANCE` | 9; 7; 8; 0.12 |
| Zabimaru whip (Howl) | chips a line of 3 blocks across the face it strikes | `HOWL_CHIP_LENGTH` | 3 |
| Shinso | a clean 1-block bore through the first wall, only if it is at most 2 (Shikai) / 5 (Kamishini no Yari, Buto) thick | `*_BORE_THICKNESS` | 2; 5 |
| Raised ice, all | rises one layer a tick; each block shatters after its lifetime plus up to 30 ticks; fallback shatter on 1 random tick in 4 | `SPIKE_RISE_TICKS`, `SPIRIT_ICE_JITTER_TICKS`, `SPIRIT_ICE_RANDOM_SHATTER`, `SPIKE_LEAN` | 1; 30; 4; 0.35 |
| No mark | Chikasumi no Tate, Restructure, Flash Sting, Nigeki Kessatsu, Heilig Pfeil, Licht Regen, Pfeil Burst, Seele Schneider, thrown Ginto, Heizen, Gritz, Sankt Zwinger, the first Bringer Blast, Bala, Acid Spit, binding Kido (Sai, Hainawa, Rikujokoro), every dash, quick swing and sweep (Zanjutsu Cut, Rushing Cut, Whip Sweep, Extending Sweep, Seele Slash, Rend, Pounce), Guncho Tsurara, Shirafune, the Roar, empowered strikes | | |

#### Marks of the other attacks (added 2026-12-04)

The owner asked for world damage on every attack that strikes hard enough to show on the ground. Same rules as above (`WorldDamage`: game rule, protected blocks and structures, player permission, Upgrade Arsenal); a Hollow's or boss's mark also needs mob griefing. Craters are the Cero bowl through `WorldDamage.blast`. A "ground cut" is a trench under the feet (nothing at or above the feet goes); a "ring" is a trench round a centre. Sized to the tier: basic Kido and Shikai arts small, Bankai and boss signatures larger, Raikoben's 7 stays the largest.

| Attack | Mark | Constants | Value |
| --- | --- | --- | --- |
| Hado 31 Shakkaho (player, unseated Soul Reaper) | crater where the ball bursts | `SHAKKAHO_CRATER` | 1.5 |
| Hado 33 Sokatsui | scorch in its cone, no flames | `SOKATSUI_SCORCH_RANGE` (half angle `SOKATSUI_HALF_ANGLE`) | 8 (35 deg) |
| Hado 4 Byakurai (player, Byakuya) | scorch ball where the bolt meets a block, no flames | `BYAKURAI_SCORCH_RADIUS` | 1.5 |
| Nake (Benihime) | crater where it bursts; the Bankai blast's is larger | `NAKE_CRATER`, `NAKE_BANKAI_CRATER` | 1.5; 2.5 |
| Getsuga Jujisho | an X cut into the ground ahead, one arm per cut | `JUJISHO_CUT_*` | centre 3.5 ahead, 7 long, half width 0.6, 2 deep |
| Sennen Hyoro (player, Hitsugaya) | 6 pillars of spirit ice in a ring at the move's radius, leaning in to close, tapering, 6 tall; ground inside frozen over; 8 s | `SENNEN_HYORO_PILLAR*`, `SENNEN_HYORO_LEAN`, `SENNEN_HYORO_ICE_TICKS` | 6; 6 tall, base 1.0; 0.35; 160 ticks |
| Higa Zekko | a pit per strike (3), up to 2.5 from the spot | `HIGA_ZEKKO_PIT`, `HIGA_ZEKKO_PIT_SPREAD` | 1.5; 2.5 |
| Jokaku Enjo | scorched ring at its radius (6), 2 wide, fire on 15% of open spots on the ring line | `JOKAKU_ENJO_RING_HALF_WIDTH` | 1.0 |
| Tenchi Kaijin | slit along the whole 16-block line from 1.5 out, 1 wide x 3 tall; walls scorched, 40% of their stone to magma | `TENCHI_KAIJIN_CUT_*` | start 1.5, half width 0.6, half height 1.5 |
| Shunko Strike | scorch round the wielder, no flames | `SHUNKO_SCORCH_RADIUS` | 3.5 |
| Gokei | shreds soft blocks like Kageyoshi, then petals | `GOKEI_SHRED_RADIUS` | 3 |
| Bringer Blade (Fullbring stages 2, 3) | slot where the wave strikes | `BRINGER_BLADE_IMPACT_*` | 1.5 deep, half width 0.5, half height 1 |
| El Directo | crater where the punch meets a block | `EL_DIRECTO_CRATER` | 1.5 |
| Dirty Boots | ring of cracks round the feet | `DIRTY_BOOTS_RING_*` | radius 3, 1 wide, 1 deep |
| Ginto Sprenger | crater in the pentagon's middle (none if the Quincy logged off before it went off) | `SPRENGER_CRATER` | 3 |
| Luz de la Luna (Ulquiorra) | 1 x 1 hole into what the javelin strikes | `LUZ_IMPACT_*` | 2.5 deep, half width 0.5 |
| Skull Cleaver (Fishbone D) | crack along its lane (4 long) | `CLEAVER_CRACK_*` | half width 0.5, 1 deep |
| Quake Stomp (Gillian) | ring of cracks at the edge of its reach | `QUAKE_CRACK_*` | half width 0.7, 1 deep |
| Ola Azul (Harribel) | gouge along the crescent's run (18) | `OLA_GOUGE_*` | half width 0.8, 1 deep |
| Cascada (Harribel) | crater where the torrent falls | `CASCADA_CRATER` | 2.5 |
| Black Wing Dive (Ulquiorra) | crater where the dive meets the ground | `WING_DIVE_CRATER` | 2 |
| Kenpachi's two-handed strike | the ground splits along the line (10) | `KENDO_SPLIT_*` | half width 0.6, 2 deep |
| Ennetsu Jigoku (Yamamoto) | each of the 5 pillars scorches its circle, with fire | `ENNETSU_SCORCH_RADIUS` | 2 |
| Lanza del Relampago (Ulquiorra) | crater where it lands | `LANZA_CRATER` | 5 |
| Los Lobos (Starrk) | pit where each wolf bursts | `WOLF_CRATER` | 1.5 |
| Desgarron (Grimmjow released) | 5 claw marks in the ground, fanned along the aim (16) | `DESGARRON_GOUGE_*` | half width 0.4, 1 deep |
| Rugir del Dragon (Gantenbainne) | hole where the beam meets a block; half size while sealed | `DRAGON_FIST_*` | 3 deep, half width 1.0; x 0.5 |
| Banzai Jidanda Matsuri (Jidanbo) | crater in front of him | `JIDANBO_SLAM_CRATER` | 2 |
| No mark (mobs) | leaps, bites, rakes, kicks, charges, coils, blade and axe blows, sweeps, rushes, thrown blade and chain axe, breath, Respira, Senescencia, hair and tongue, sand hand, petal cone and storm, Reiatsu flare, cyclones, discs, feathers, flurries, Bala, the flame ring and Zanka's aura | | |

### Creature Engineer

Hollows (`HollowKind`; health unchanged everywhere):

| Mob | Attack | Melee cooldown (ticks) | Armour | Why |
| --- | --- | --- | --- | --- |
| `adjuchas_grimmjow` | 20 → 14 | 10 → 16 | keep 12 | Finding 5 |
| `adjuchas_shawlong` | 18 → 15 | keep 20 | keep 12 | |
| `adjuchas_yylfordt` | 22 → 18 | 25 → 30 | keep 14 | Charge stays 1.3 times |
| `adjuchas_apacci` | 17 → 13 | 12 → 16 | keep 10 | |
| `adjuchas_sung_sun` | 16 → 14 | keep 20 | keep 10 | |
| `vasto_harribel` | 26 → 20 | 18 → 20 | 16 → 14 | |
| `vasto_baraggan` | 24 → 20 | 20 → 24 | 18 → 16 | |
| `vasto_ulquiorra` | 28 → 22 | 16 → 20 | 16 → 14 | |
| `vasto_white` | 27 → 22 | 16 → 20 | 18 → 16 | |
| `vasto_horned` | 32 → 24 | 14 → 18 | 20 → 18 | |
| Classes 1 and 2, all shot damage | keep | keep | keep | Section 4 |

Other Hollow numbers:

| File / constant | Current | Recommended | Why |
| --- | --- | --- | --- |
| `HollowKind` Overworld weights: Fishbone D, Hexapodus, Acidwire, Shrieker, Grand Fisher | 10, 10, 8, 6, 1 | 20, 20, 16, 12, 2 | Finding 1: about 12% of night spawns |
| `HollowSpawns.canHollowSpawn`, class 3 in Hueco Mundo | anywhere, weight 3 each | full weight in `hueco_rocklands`; elsewhere 1 try in 6 | A level 10 arrival on the dunes should meet ordinary Hollows |
| `HollowKind.PLUS` spawning (`canPlusSpawn`) | weight 6, fills the ambient cap of 15 | add: 1 try in 8, and no other Plus within 48 blocks | Finding 2 |
| `HollowKind.KONSO_XP` | 15 | 10 | Finding 2 |
| `HollowKind.KONSO_IMPRINT` | 40 | 25 | Finding 2 |
| Konso in Soul Society (`PlusSoul.mobInteract`) | full reward | the soul bows; no XP, no Imprint, no quest count | A soul there has already crossed over |
| New column `xpScale` in `HollowKind`, used in `HollowEntity.reward` | 1 for all | Grand Fisher 3, Evolving Gillian 1.5, Hooleer 3, Runuganga 3, Horned Hollow 2 | 47 s fights should not pay like 17 s fights |
| `loot_table/entities/adjuchas_*` | no Garganta Shard | 40%, killed by a player | Design wins |
| `loot_table/entities/vasto_*` | no Garganta Shard | 2, always | Design wins |
| Every mob of ours, on spawn | Upgrade Arsenal scales the hostile ones | owner decision 1; recommended: `addTag("upgradearsenal.scaled")` on all of them | Finding 8. A plain string, no dependency. |

Seireitei and Las Noches (`NpcKind`; also the Stats table in `Factions.md`):

| Mob | Health | Attack | Armour | Melee cooldown | Pressure |
| --- | --- | --- | --- | --- | --- |
| `captain_soi_fon` | 500 → 420 | 14 → 10 | 10 → 8 | 10 → 14 | keep 45 |
| `captain_byakuya` | keep 650 | 20 → 18 | keep 14 | 20 → 22 | keep 50 |
| `captain_hitsugaya` | keep 600 | 20 → 18 | keep 14 | 20 → 22 | keep 50 |
| `captain_kenpachi` | 1000 → 1800 | 30 → 24 | 16 → 12 | 18 → 20 | keep 58 |
| `captain_yamamoto` | 1400 → 2800 | 34 → 26 | 20 → 18 | keep 22 | keep 65 |
| `arrancar` | keep 240 | keep 16 | keep 12 | keep 20 | 38 → 44 |
| `espada_grimmjow` | 1000 → 2000 | 28 → 24 | keep 16 | 14 → 16 | keep 55 |
| `espada_nnoitra` | 1100 → 2200 | 30 → 26 | 22 → 20 | keep 24 | keep 56 |
| `espada_ulquiorra` | 1300 → 2600 | 32 → 26 | keep 18 | 16 → 20 | keep 60 |
| `espada_starrk` | 1500 → 3000 | 30 → 26 | keep 18 | keep 30 | keep 62 |
| `soul_reaper`, `jidanbo`, `kototsu` | keep | keep | keep | keep | keep |

| File / constant | Current | Recommended | Why |
| --- | --- | --- | --- |
| `Duels.playerWon`, first win | items only | also spirit XP: Soi Fon 1,000, Byakuya 1,500, Hitsugaya 1,500, Kenpachi 2,500, Yamamoto 4,000. Later wins: none. | Duels count toward levels; nothing to farm |
| `EspadaEntity.die` | 1,500 XP and a Sigil on every kill; respawn not specified | full reward once per player per real day; a repeat inside the day gives 375 XP and no Sigil. An Espada returns 20 minutes after its hall is empty. | Section 9 |
| `HostileNpc` (Arrancar) kill XP | `xpForTier(3)` | keep (250 with the new table) | |
| `NpcKind.HIERRO_MIN` | 9, every hit | 9, melee hits only; techniques and arrows always count | Otherwise Senbonzakura and a Quincy cannot hurt Nnoitra at all |
| Ability damage in `NpcKind` (Cero 26, Cero Oscuras 40, Ryusenka 22, Flame Wave 24 and the rest) | | keep | 3 to 8 direct hits to kill at the expected armour |

### World Builder

| File / constant | Current | Recommended | Why |
| --- | --- | --- | --- |
| `WorldRules.DANGAI_KOTOTSU_DELAY_TICKS` | 15 s, fixed | random 10 to 20 s per crossing (two constants) | A fixed delay makes the gamble a timer |
| `Dimensions.md`, the Dangai, "all spirit XP gains are doubled" (design) | × 2 | remove the sentence | Finding 21 |
| `Dimensions.md`, the Dangai, "Jinzen gives 10 times" (design) | × 10 | × 3, plus spirit XP (Combat row above) | |
| `Dimensions.md`, Hooden, reforging cost (design) | 10 levels | 3 levels and 1 Vasto Core | |
| `WorldRules.HOLLOW_RIFT_CHANCE`, rift times, Dangai length and Slowness, cannon level 20 and cost 50, spring heal 2 | | keep | A sprinting player gains 0.6 blocks a second on the Kototsu; after meditating, Slowness IV costs 8 blocks of lead, so about 20 s of Jinzen is the safe limit |

### Structure Builder

| File / pool | Current | Recommended | Why |
| --- | --- | --- | --- |
| `chests/roadside_shrine`, Reishi Crystal | 1 to 3, always | 1 to 2, 60% | 100 Imprint per shrine every 224 blocks is too much |
| `chests/roadside_shrine`, Asauchi | 12% | 5% | The quest should be the normal source |
| `chests/urahara_shop`, Tenshintai | 5% | 2% | Finding 11 |
| `chests/urahara_shop`, Hell Butterfly | none | 15% | The only Overworld source besides the Torii Shrine |
| `chests/las_noches_outpost`, Tenshintai | 20% | 8% | Finding 11 |
| All other pools | | keep | Now match `Structures.md` |

Applied to `loot_table/chests/` on 2026-12-03 (all five rows).

### Quest Engineer

| Quest (`QuestBook`) | Current | Recommended | Why |
| --- | --- | --- | --- |
| `substitute` | items | + 100 XP | Finding 1 |
| `konso` | 4 Reishi Crystal | + 100 XP | |
| `hollow_hunter` | Spirit Thread, 100 XP | Spirit Thread, 250 XP | |
| `sleep_with_your_sword` | 2 Reishi Crystal | + 100 XP | |
| `a_blade_of_your_own` | Hell Butterfly | + 300 XP | |
| `flash_step` | 50 XP | 100 XP | |
| `ask_its_name` | 150 XP | 150 XP + 2 Garganta Shard | Finding 20: one in, one out |
| `garganta`, requires | `ask_its_name` | `substitute` | Finding 20 |
| `forest_of_menos` | Tenshintai | 400 XP + 2 Garganta Shard | Finding 11 |
| `adjuchas` | 600 XP | 600 XP + Tenshintai | Finding 11 |
| `first_technique` | Tempering Stone | keep (worth 300 XP with the new use) | |
| All others | | keep | Quest XP totals 7,200 after the change, 4% of the road to level 50 |

## 11. Where code and design disagree

| Topic | Code | Design | Wins |
| --- | --- | --- | --- |
| Garganta Shard from Adjuchas and Vasto Lordes | none | "Gillian class and above" | Design |
| Vasto Lordes as bosses for pressure | only the Horned Hollow | every boss-bar mob | Design |
| Getsuga Tensho damage | 14 and 24 | not written | Code; add to `Zanpakuto.md` |
| Regeneration during Bankai and the mask | stopped | "drains 4 per second" | Code; say so in `Progression.md` |
| Completed Fullbring and Vollständig drain | 7 and 8 a second, no regeneration | 3 and 4 | Neither: 4 with no regeneration, as Bankai |
| Soi Fon's second sting | × 3 (`STING_MULTIPLIER`) | "triple" for her, 2.5 for the player's Homonka | Code for her; the player's becomes 2.0 |
| Dangai Jinzen × 10 and XP × 2 | not hooked up | written | This file: × 3, XP from Jinzen, no doubling |
| Kageyoshi and armour | petals do not ignore armour | only Scatter says it does | This file: both ignore half |
| Everything in section 10 | | | This file; the Lore Keeper copies the new numbers into `Progression.md`, `Zanpakuto.md`, `Paths.md`, `Factions.md`, `HollowRoster.md`, `Dimensions.md`, `Structures.md` and `Quests.md` |

## 12. Decisions for the owner

1. **Upgrade Arsenal scaling.** Recommended: tag every mob of ours so the pack never rescales it, because no table here holds if another mod multiplies health by 2.5. The other choice: let it scale classes 1 to 3 and Arrancar so pack veterans still find Hollows dangerous, and exempt only Vasto Lordes and Espada.
2. **Pressure between players.** Recommended: Slowness I at most, and nothing on players who have not awakened. The other choice is the anime's rule (the weak are crushed), which decides PvP by Bleach level alone.
3. **One sword or many.** Recommended: one spirit per player, changed only at the Reforging Pool. The other choice keeps collecting all nine, and then each technique needs a shared cooldown across swords.
4. **A use for Hollow drops.** Hollow Fragments, Menos Shards and Adjuchas Fangs do nothing for a Soul Reaper or Quincy. No recommendation: it needs a design (a trade at the Urahara Shop is the obvious one).
5. **Fullbringer after level 40.** `Paths.md` ends Fullbring at stage 3 while the other paths gain +50% damage. Suggested if a step is wanted: at level 40 the Completed bonus goes from +4 to +7 melee damage. Not in the table.
6. **Hollows at night for everyone.** Doubling the Overworld weights makes Hollows about one night monster in eight for every player in the pack, including those who never touch this mod. The alternative that keeps the first evening on target is to leave the weights and raise ordinary Hollow XP to 40.

## 13. Against the Upgrade Anything pack

Balanced against **Upgrade Anything 2.5.0 = Upgrade Arsenal 1.5.0** (owner ruling), read from `References/UpgradeAnything/ua-50-source`, and Upgrader 1.3.1 (jar). The stat tables of mobs, bosses, weapons, armour and pacts are the same files in 1.4.1 and 1.5.0 (no changed lines in `DisasterKinds`, `CreatureKinds`, `ShifterKinds`, `Curses`, `Elites`, `ModItems`, `Metals`, `Gear`, `Armory`, `LairGear`, `Fingers`); what 1.5.0 changes is marked **[1.5]**. Nothing here was play-tested. Other pack mods (Naturalist, Friends and Foes, Additional Additions, Terralith) were not inspected and are assumed not to move the curve.

### 13.1 The pack's power curve

Stages are Upgrade Arsenal levels **[1.5]**: 30 levels, level n costs 30 × n² renown (27,000 for level 30); its own mobs pay max health ÷ 3 (bosses × 3), every other mod's mobs pay 1 or 2.

Vanilla armour: `taken = hit × (1 − clamp(armour − hit ÷ (2 + toughness ÷ 4), armour × 0.2, 20) ÷ 25)`, then Protection IV on four pieces × 0.36.

| Stage | Melee, damage per hit @ swings per second | Technique power **[1.5]** | Armour / toughness, health |
| --- | --- | --- | --- |
| Early, level 0 to 5 | bronze or iron sword 6.5 to 7 @ 1.6 = 10 to 11 a second | 1.0 to 1.1; Dismantle 9 a second | bronze 16 / 2, 20 health |
| Mid, level 10 to 15 | mythril or netherite with Sharpness III to V 9.5 to 11 @ 1.6 to 1.9 = 15 to 18; Mjolnir 14 + 6 lightning @ 1.0 | (1 + 0.025 × level) × 1.25 Potency = 1.6 to 1.7 | mythril 20 / 10, Protection III, 20 to 40 |
| Late, level 16 to 24 | voidite 11.5 @ 1.6 = 18; Awakened Scythe with the Cannon pact (15 + 10 + 3) × 1.25 = 35 @ 1.2 = 42 | (1.4 to 1.6) × 1.25 = 1.75 to 2.0; with artifacts +30 to 60% = 2.3 to 3.2 | voidite 23 / 14 or King 26 / 18, Protection IV, 30 to 50 |
| Endgame, level 30, five-star artifacts and relics | (15 + 4 beads + 3 relic + 10 + 3) × (1 + 0.25 + 0.70 from two Attack % artifacts) = 68 @ 1.2 = **82**; 97 with three | 1.75 × 1.25 × (1 + 0.10 + 0.30 + 0.35 + 0.35 to 0.70) = **4.6 to 5.4**; × 1.63 with 20 fingers; crits on top | armour to the cap of 30, 40 to 70 health |

Techniques are magic and ignore armour. Sustained technique damage at endgame is limited by energy: roughly 55 a second, 90 in a burst (estimate; more with fingers). Hollow Purple is (70 to 91) × power + **30% of the target's max health**; a Shrine world slash 14 × power + 15% (4% on the pack's own bosses).

What the pack throws at that player **[1.5]**: every hostile mob is buffed once from the nearest player's strength S = level + gear (0 to 10): health +4.1% × S (cap +123%), attack +3% × S (cap +90%), armour + S ÷ 10 (cap 4). Its bosses instead scale per player by g (0.6 at level 0, 1.0 at S 15, 1.83 at level 30 in netherite; up to 3.0 in New Game Plus): they hit g times as hard and take 1 ÷ h of that player's damage, h = g up to 1 and 1 + 0.82 (g − 1) above (2026-12-05: health scaling 18% lower).

| Stage (S, g) | Ordinary pack mobs as met | Pack bosses as met (effective health, attack) |
| --- | --- | --- |
| Early (6, 0.76) | Grade 4 and 3 curses 16 to 42 health, 2 to 5 attack; 4 m Titans 39 | none |
| Mid (18, 1.1) | Grade 2 curses 115 to 170 / 9; Grade 1 285 to 315 / 8 to 14; elites 85 to 340 | lair bosses 385 to 550 / 11 to 15 |
| Late (31, 1.53) | Grade 1 375 to 410 / 10 to 17; Special Grade 750 to 800 / 21 to 23 | Disasters 640 to 1,070 / 15 to 23 |
| Endgame (40, 1.83) | the same (caps reached) | Sukuna (Heian) 1,830 / 33, moves up to × 2.8; Colossal Titan 1,610 / 40 |

### 13.2 Where this mod sits

**Superseded on 2026-12-04 by section 15** (owner: enemies scale with the player as the pack's do). The rest of 13.2 and findings P4 to P8 describe the state before that.

Neither rule touches our mobs: every bleachmod mob carries the tag `upgradearsenal.scaled` from its constructor (`HollowEntity`, `NpcEntity`), which skips the generic buff, and none carries `upgradearsenal.boss`, so the per-player boss factor never applies. Finding 8 is closed that way. So our mobs are the same for everyone, while the pack's own mobs grow up to 2.5 times with the player.

| Bleach stage | Player (this file, section 4) | Our enemies | Against the pack |
| --- | --- | --- | --- |
| Asauchi, sealed | 5 and 7 @ 1.6 = 8 and 11 a second | ordinary Hollows 30 to 80 health, 5 to 9 attack | in line with early pack weapons and Grade 3 curses |
| Shikai, level 20 | about 18 a second | Gillians 180 to 500 / 13 to 20 | in line with the pack's mid stage (15 to 18 a second; Grade 1 curses, lair bosses) |
| Bankai, level 40 | 34 raw, about 23 after armour | Adjuchas 260 to 340 / 13 to 18, Vasto Lordes 700 to 1,200 / 20 to 24 | in line with the late stage (18 to 42); Vasto Lordes equal Special Grade curses as a level 24 player meets them |
| Bankai and mask, level 50 | 36 raw, 54 masked (23 and 44 on 18 armour) | Espada 2,000 to 3,000 / 24 to 26, Yamamoto 2,800 / 26 | below the pack's endgame damage (82 melee, 55 to 90 magic); bosses above its top boss in health, below in attack |

Time to kill an Espada (3,000 health, 18 armour), seconds:

| Who | × 1.0 | × 1.25 (pack value) |
| --- | --- | --- |
| Bleach only, level 50 Bankai, no mask (23 a second) | 130 | 163 (Bankai lasts 175 to 188 s) |
| Pack sorcerer, level 30 (55 to 90 a second) | 33 to 55 | 42 to 68 |
| Pack melee stack (68 per hit @ 1.2) | 43 | 54 |
| The same player against Sukuna (Heian), 1,830 effective | 20 to 33 | |

Damage taken from one Espada blow (26, or 32.5 at × 1.25), Protection IV:

| Armour | 26 | 32.5 | Hits to kill 30 health at 32.5 |
| --- | --- | --- | --- |
| Netherite 20 / 12 (what section 4 was tuned on) | 3.8 | 5.4 | 5.6 |
| Voidite 23 / 14 | 2.5 | 3.7 | 8.1 |
| King 26 / 18, or any armour 30 | 1.9 | 2.3 | 13 |

Sukuna (Heian) at level 30: 18 × 1.83 = 33, so 3.8 through voidite. With × 1.25 our Espada hit like the pack's last boss does.

**PvP [1.5].** Players hurt each other only when both ran `/pvp on`; Upgrade Arsenal then multiplies every player-on-player hit by 0.35 (ours included: it reads the attacker, not the weapon) and caps one hit at 40% of the victim's max health. On a 20 health target in voidite with Protection IV: Bankai and mask 18 × 0.35 × 1.5 = 9.45 → 0.68 a hit, 1.4 a second; unmasked 0.9 a second; pack techniques hit the cap (8) and ignore armour: 2.9 a second; pack melee at the cap 0.7 a second. Bleach swords are not the dominant PvP weapon. Level 50 adds 10 health, which raises the cap on hits against a Bleach player from 8 to 12.

**Titans.** The nape rule treats a Zanpakuto like any other blade (× 0.5 to 0.6 off the nape, × 5 on it). No one-shot beyond what pack weapons do.

### 13.3 Findings, worst first

| # | Severity | Finding | What was done or who decides |
| --- | --- | --- | --- |
| P1 | High | **The Upgrader still sells progression.** `Pack/overrides/config/upgrader-common.toml` blacklists 115 ids, but these have no recipe, so the wheel prices them by rarity (common 3, uncommon 150, rare 600, epic 2,500; a diamond is 400): Tenshintai 2,500 (6 diamonds for the Bankai shortcut), Tempering Stone 600 (1.5 diamonds for 400 Imprint or 300 spirit XP; level 50 is 583 stones), and also unpriced or cheap: Name Slip, Converter Core, Pure Reishi Core, Kenpachi's eyepatch and bells, Captain's Haori, Lieutenant's Badge, the Royal Guard items, Royal Feast, Reforging Pool, Healing Spring, Kakaku Cannon, Temper Plates 1 to 5, Mod Soul Pill, Gigai Charm. Hollow Fragment 3, Menos Shard 150 and Adjuchas Fang 600 are far above pack mob drops (cursed residue 8) and can be fed to the wheel. | Pack-fit lane: blacklist the earned items; `valueOverrides` for the drops (suggested 4, 16, 50). Not this lane's file. |
| P2 | High | **Bankai multiplies the pack's attack bonuses.** Pacts, relics and artifacts add flat and percent attack to the player, and Bankai swings 2.0 times a second: (18 + 4 + 3 + 10 + 3) × 1.95 = 74 a hit, **148 a second, 222 masked**, against 82 for the same bonuses on the pack's best weapon. No multiplier fixes this without halving the Bleach-only player. | Owner: accept it (Bankai is timed and takes about 11 hours to earn), or have Combat count only the sword's own damage at Bankai speed. |
| P3 | High | **Pack armour halves our bosses.** Voidite takes 2.5 from an Espada blow where netherite took 3.8; at the armour cap 1.9. | `npcDamage` 1.25: 3.7 through voidite, the 8 hits the fight was designed for. |
| P4 | High | **Pack damage skips our boss fights, and its own bosses resist it where ours do not.** A level 30 pack player kills an Espada in 33 to 55 s (a Bleach player 130 s), and Hollow Purple takes 30% of an Espada's health per cast. The pack answers its own damage with the per-player factor g; our bosses have no such factor. | `npcHealth` 1.25, the most a Bleach-only player can absorb inside one Bankai. The full fix is owner decision 7 below. |
| P5 | Medium | **Hollows do not grow, pack mobs do.** For a level 30 pack player a Special Grade curse is 750 to 800 health and 21 to 23 attack: a Vasto Lorde. Our Adjuchas and Gillians are a class softer than the pack mobs that player meets. For a Bleach-only player the tables of section 4 hold. | Left at 1.0: Hollows are the Bleach ladder's XP source and a flat multiplier would slow it for everyone. Owner decision 1 is the other choice. |
| P6 | Medium | **Bleach power is invisible to pack bosses.** g reads the Upgrade Arsenal level and gear only. A level 50 Bankai player who never took an Upgrade Arsenal path meets Sukuna (Heian) at g 0.87: 870 effective health, dead in 38 s unmasked, 20 s masked. A level 30 pack player needs 20 to 33 s for the same boss, so it is not out of line, but it costs no pack progress. | Reported to the compat lane; no change here. |
| P7 | Low | **First-encounter scaling meets pack veterans at full strength.** A pack player with no Bleach level has pressure rating 0, so the first Adjuchas or Vasto Lorde is "Overwhelming" (+100% health, +40% damage). With pack armour and damage that is the right direction; noted, not changed. | None. |
| P8 | Low | **Bleach levels raise the pack's mob buff a little.** +10 max health at level 50 is +2.5 strength: pack mobs +12.5% health, +7.5% attack near that player. | None. |

In line and unchanged: classes 1 to 3 against the pack's curses and elites at the same stage; Zanpakuto damage without pack bonuses; PvP; the length of the ladder (level 50 is about 250,000 health of Hollow kills; Upgrade Arsenal level 30 is 81,000 health of its own mobs **[1.5]**, so ours is about 3 times longer, not 17 as against 1.4.1); renown (our mobs pay 1 or 2 a kill **[1.5]**, where 1.4.1 paid 500 to 750 for an Espada); Kan (closed off from the Upgrader by the blacklist).

### 13.4 The config and the pack values

One mechanism: `core/Balance.java`, a synced server config in `config/bleachmod-balance.toml` (a world may override it from `serverconfig/`). Every value multiplies the lanes' own tables, defaults to 1.0 (standalone balance, section 10) and ranges 0.1 to 10. Mob health and mob damage are applied in `Balance`; the other lanes call `Balance.playerDamage`, `spiritXp` and `kan`. The pack's file is `Pack/overrides/config/bleachmod-balance.toml`.

| Option | Scales | Pack | Why |
| --- | --- | --- | --- |
| `hollowHealth` | max health of every Hollow, classes 1 to 4 | 1.0 | P5 |
| `hollowDamage` | all damage Hollows deal | 1.0 | Cero 34 already takes 4.0 through voidite; classes 1 to 3 are in line |
| `npcHealth` | captains, Jidanbo, Arrancar, Espada, Privaron | 1.0 (was 1.25 until section 15) | Was: P4. Starrk 3,750: 163 s for level 50, 170 s at level 45 against 175 s of Bankai. 1.5 does not fit |
| `npcDamage` | all damage those deal | 1.0 (was 1.25 until section 15) | Was: P3. 32.5 a blow, equal to Sukuna (Heian) at level 30 (33) |
| `zanpakutoDamage` | sword blows with an Asauchi or Zanpakuto | 1.0 | 36 to 54 a second sits between the pack's late (42) and endgame (82) melee |
| `techniqueDamage` | sword techniques, Cero, arrows, Ginto, Fullbring blasts | 1.0 | through armour, below pack techniques at every stage |
| `pvpDamage` | a further factor on the two above against players | 1.0 | Upgrade Arsenal 1.5.0 already applies × 0.35 and the cap. Without it (pack 2.4.1) use 0.35 |
| `spiritXp` | all spirit XP | 1.0 | ladder length is in line with 1.5.0 |
| `kan` | Kan from Hollows and the Proving Pit | 1.0 | Kan cannot leave through the Upgrader |
| `ceroCraters` | switch (true / false): Ceros carve craters | true | Upgrade Arsenal techniques carve terrain too; its own `blockDamage` switch also turns ours off |
| `craterSize` | radius of Cero craters (section 10, "Cero craters") | 1.0 | |
| `scaling` | switch: enemies grow with the players near them (section 15) | true | owner request |
| `scalingStrengthPerLevel` | strength one spirit level is worth (section 15.2) | 0.4 | level 50 at stage 4 = Upgrade Arsenal level 28 |
| `scalingHealthCap` | highest health bonus without Upgrade Arsenal | 1.5 | the pack uses Upgrade Arsenal's caps |

No stats constant was changed: nothing was found wrong for a vanilla world.

Not covered by the options: Fullbringer blows with an ordinary weapon, the Soul Reaper guard, quest Kan and trade change.

### 13.5 Decision for the owner

7. (Done in section 15.) **Our bosses as pack bosses.** Tagging captains, Espada, Privaron and Vasto Lordes `upgradearsenal.boss` (compat lane) would give them the pack's per-player factor: a level 30 pack player meets them at × 1.83 health and damage, a Bleach-only player in netherite at × 0.87, and the techniques that spare bosses (the Shrine slash share, the Cleave cap) spare them too. It closes P4 and P6 properly. If it is done, set `npcHealth` and `npcDamage` back toward 1.15 (1.15 × 0.87 = 1.0 for the Bleach-only player). Not done here: it is another lane's file and changes every boss fight.

### 13.6 Not determined

- (Settled in 13.7.) Whether a Zanpakuto can be swung in an Upgrade Arsenal Titan form: Bleach powers are sealed there now.
- Technique damage per second at endgame is an estimate from costs and regeneration; only Shrine and Limitless were read in detail, Nen not at all.
- How long Upgrade Arsenal level 30 takes in hours, so the two ladders are compared by health killed, not time.
- Whether the pack's shifter bosses all carry the boss tag (assumed).
- New Game Plus (g up to 3.0, mob caps +50% per tier) is beyond the table; our mobs do not follow it.

### 13.7 Where the two mods meet (audit of 2026-12-04)

Rules added after a read-only audit of play across both mods. All of them are pack-only: without Upgrade Arsenal nothing here runs. The numbers live in `compat/PackCompat.java`, `compat/arsenal/PackHooks.java` and `compat/arsenal/PackKillXp.java`. Nothing in this section has been played.

| Seam | Rule | Numbers |
| --- | --- | --- |
| Pack level gates | A Reiatsu player's level for arcs, Domain trials, level quests, the arena, veils, habitats, relic gates and Dabura is `Scaling.level` (section 15.2), read through Upgrade Arsenal's `Progress.level(ServerPlayer)` | level 50 at stage 4 = pack level 28 |
| Pack rewards | Renown from pack quests, arcs, veils, towns and training becomes spirit XP (`AwakenPaths.renown`). Kill renown does not: kills are paid by `PackKillXp` | 3.0 XP per renown. The two ladders match at about spirit level 25; it overpays early (ratio 0.8 at level 5) and underpays late (4.6 at level 40) |
| Pack kills | Unchanged (`Design/Progression.md`), and Titans now pay too: their death event is cancelled by Upgrade Arsenal, so they are paid from a listener that runs first, once per Titan | by base health: under 40 pays 10; 40, 120, 300 pay tiers 1 to 3; 800 pays half of tier 4 |
| Pressure on pack mobs | Every Upgrade Arsenal monster with no hand-set rating is rated from its base health; hand-set ratings win. Anything carrying the pack's runtime boss mark is a boss: pressed, never slowed, scared or frozen | health 0 / 20 / 40 / 80 / 130 / 200 / 350 / 600 / 1000 rates 6 / 12 / 18 / 24 / 30 / 40 / 48 / 56 / 64 |
| Pressure of pack players | A player with no Bleach role is rated from their pack level instead of latent Reiatsu only | pack level 1 / 5 / 10 / 15 / 20 / 25 / 28 rates 8 / 20 / 23 / 35 / 48 / 63 / 70 |
| Cursed Sight | A Reiatsu player shows on the pack's sight scale; nothing while they hide their pressure or it is sealed | 120 × (0.55 + 0.45 × Reiatsu fill) × (1 + 0.06 × path worth): 120 / 228 / 322 at worth 0 / 15 / 28 |
| Titan form | Bleach powers are sealed while the player is a Titan, as the pack's own are; pressure reads 0 and Reiatsu does not regenerate | |
| Friends | Area techniques and player shots pass anyone's pets and summons and the pack's allies, recruits and residents, unless they carry the pack's hostile mark | |
| Death | The bound Zanpakuto, the Quincy Cross and the charm slots are kept on death, as the pack's powers and artifact loadout are. Standalone they still drop | |
| Recall Talisman | Refuses to bind or recall in a sealed world (arcs) and near any boss | 16 blocks (`CombatStats.RECALL_FIGHT_RANGE`) |
| Structures | Pack techniques, craters and explosions spare the blocks Bleach protects from its own attacks (`Protect.guard`) | |

A fix found on the way that also changes standalone play: unrated monsters were rated 0 instead of the designed 3, because `EntityType.getBaseClass()` is always `Entity` in 26.3. They rate 3 now (by spawn category).

Left open: New Game Plus for a Reiatsu player (refused with a message; what it would reset is the owner's call); Soul Reaper guards attack only Hollows; Mahoraga adapts to every sword technique as "Swords".

## 14. Chest loot pacing

Owner request (2026-12-03): "make sure to try and balance op item spawns in chests." Measured with `ModSource/tools/loot_audit.py` over every chest table of both mods, the Java pools Upgrade Arsenal appends at load (`CursedToolsLoot`, `CaveLoot`, `TitanLoot`, `SixEyes`) and our `neoforge:add_table` modifiers. Before and after: `Design/sheets/loot_audit_before.md`, `loot_audit_after.md`. Every chance is per chest **and per player**: Upgrade Arsenal's `PersonalLoot` gives each player their own roll of every loot container (ours included), Upgrade Arsenal dungeons and Titan towns refill after 5 days, and our chests never refill. The structure-rate cuts made at the same time (our sets to 60%, other mods' sets to 92% of the old frequency) make every site rarer on top of these numbers.

### 14.1 Tiers

| Tier | What | Items |
| --- | --- | --- |
| T1 never random loot | Discipline 10: earned things | every Zanpakuto form, Hollow Mask, Hell Butterfly, Garganta Shard, Hogyoku, Espada Sigils, Privaron numbers, boss trophies. Allowed only where the design names the chest (below) |
| T2 top | endgame power on its own | Tenshintai (Bankai without a Vasto Lorde), Vasto Core, Vasto Crown Shard, Pure Reishi Core, Royal Guard robes, Royal Feast; Sukuna's Finger, Upgrade Arsenal EPIC gear (Mjolnir, Thor set, Orbital Beacon, Meteor Staff, Singularity Orb, Titan Hammer, Dragon Cannon, Chrono Watch, Phoenix Charm, the three sigils), Special Grade cursed tools (Kamutoke, Okkotsu's katana, Executioner's Sword), Titan serums, awakening items; enchanted golden apple, totem, netherite gear and ingots, elytra |
| T3 key | progression keys and strong mid tier | Asauchi, Quincy Cross, Memento, Substitute Badge, Converter Core, Tempering Stone, Name Slip, Kenpachi's Bells, Reishukaku; Fate Die, RARE arsenal gear (Inferno Blade, Warp Blade, Vampire Scythe...), Grade 1 cursed tools, lair offerings, voidite ingot, Six Eyes ingredients (useless alone), diamond block |
| T4 mid | useful, not decisive | Adjuchas Fang and Horn, spirit steel, Seele Schneider, Gigai Charm, Mod Soul Pill; mythril gear, Grade 2 tools, netherite scrap, golden apple, diamond gear, 30-level books, Thunder Spear and ODM gear (both craftable) |

### 14.2 Targets

| Tier | Ordinary chest (unguarded, common site) | Chest in a hard, guarded site | Chest behind a boss or a clear |
| --- | --- | --- | --- |
| T1 | never | never, unless the design names it | only where the design names it |
| T2 | at most 1 to 2% | 5 to 10% | may be guaranteed; one treasure roll |
| T3 | 5 to 15% (the Asauchi keeps the owner's rates, `Structures.md`) | 10 to 30% | may be guaranteed |
| T4 | 5 to 15% | 15 to 40% | free |
| Materials, consumables | free, stacks no larger than a few kills' worth | | |

The Asauchi stays as ruled (2026-12-03): one sword per player is enforced (`combat/OneSword.java`), the Upgrader blacklists it and a Ritual of Surrender returns a blank one anyway, so a spare copy buys nothing but a gift for a friend.

### 14.3 Applied (2026-12-03)

| Table | Item | Before (chest / site) | After | Why |
| --- | --- | --- | --- | --- |
| `bleachmod:chests/seireitei_archive` (5 chests) | nested Academy Dojo roll | 50%: Asauchi 2.5 a site, Tempering Stone and Name Slip 1.25, Hell Butterfly 12.5% a chest | 15%: Asauchi 0.75, Tempering Stone and Name Slip 0.4, Hell Butterfly 3.75% | five copies of a guaranteed-Asauchi table in one site |
| `bleachmod:chests/visored_warehouse` | Tenshintai | 15%, unguarded Overworld | 5% | T2 in an unguarded chest; finding 11 |
| `bleachmod:chests/royal_palace_gatonden` | Royal Feast | 2-4 | 1-2 | strong consumable, daily per player by design |
| `upgradearsenal:chests/cave_chapel` (3 chests, unguarded cave) | enchanted golden apple | 11.6% / 30.8% | 1.5% / 4.6% | T2 in an ordinary chest |
| `upgradearsenal:chests/dungeon_clear_special`, `dungeon_clear_detention` | enchanted golden apple, voidite ingot | 16.6% each | 6.1% | hard site, 5 to 10% |
| same | Sukuna's Finger | 12.5% (site 23.4%) | 6.25% (12.1%) | hard site, refills every 5 days |
| same | Fate Die | 1-2 guaranteed | 1 guaranteed | a free reroll every clear |
| `upgradearsenal:chests/boss_room` | enchanted golden apple, totem | 8.4% each | 4.4% each | one T2 roll behind the boss, not three |
| same | EPIC arsenal gear (15 items) | 11.8% in all | 6.3% | |
| `upgradearsenal:chests/rare` (ruins: homestead, watchtower, keep, vault) | EPIC arsenal gear | 2.5% a chest | 1.1% | ordinary chest |
| `upgradearsenal:chests/cave_tomb` (4 chests, unguarded cave) | Sukuna's Finger | 2.5% / 9.6% | 1% / 3.9% | T2 in an ordinary chest |
| `upgradearsenal:chests/dungeon_special` | diamond, bulk pool | 1-3 | 1-2 | 8.6 diamonds a site every 5 days |
| `upgradearsenal:chests/hxh_gorteau_palace` | diamond | 2-4 | 1-3 | 7.6 a site |

Kept on purpose: the Las Noches vault (Hogyoku, Pure Reishi Core, Vasto Cores, 50% Tenshintai) behind the exile key and three Privaron bosses; the Royal Guard robes in the Senjuden (`Dimensions.md`); Las Noches throne (Vasto Core 35%, Tenshintai 15%) and outpost (10% / 8%), guarded; every Hell Butterfly and Garganta Shard chest listed in `Structures.md`, `Balance.md` section 9 and the Seireitei; Special Grade cursed tools at 5 to 6% in the Special Grade clear and the Malevolent Shrine; the Six Eyes ingredients (Upgrade Arsenal's own design: useless without the rest of the recipe).

Removed (2026-12-04, owner's loot rule: Bleach items only in Bleach structures): the loot modifiers `compat/arsenal_common` and `arsenal_rare`, which put an Asauchi in every Upgrade Arsenal chest (8% and 20%). No Bleach item is added to another theme's chest any more; `tools/check_loot_ids.py` enforces it. Upgrade Arsenal Java pools were left as they are: none puts a T2 item into an ordinary chest above 2%.

## 15. Scaling with the player

Owner request (2026-12-04): "scale enemies hp with how strong you get just like how the other mods do. it should feel like a cohesive modpack not seperate mods being played at the same time in one instance." Coordinator's ruling the same day: follow the pack's model in full for our mobs, damage included. Code: `core/Balance.java` (everything here), `compat/arsenal/ScalingBridge.java`, Upgrade Arsenal `Scaling.java`. Nothing here was play-tested: every number is arithmetic.

### 15.1 The pack's model (Upgrade Arsenal 1.5.0, `Scaling.java`)

| Part | Rule |
| --- | --- |
| Strength | S = level (0 to 30) + gear (0 to 10: +1 per 4 max health above 20, +1 per 5 armour, +1 per 4 toughness) + 5 per New Game Plus tier (0 to 10). Skills, techniques, artifacts and the chosen path are not read. A level 30 player in voidite is 40. |
| Who counts | The nearest player within 128 blocks of the mob, spectators and fake players excluded. No average, no party size. |
| Ordinary mobs | Every hostile mob (`Mob` and `Enemy`) of any mod that is not a boss, ally, pet, prop or minion: max health +4.1% per S (cap +123%, +41% per tier), attack attribute +3% per S (cap +90%, +30% per tier), armour + S / 10 (cap 4 + tier), knockback resistance + S / 100 (cap 0.3). Permanent modifiers, health stays full. |
| When | Once, one tick after the mob appears; never for a mob loaded from disk; never again. The tag `upgradearsenal.scaled` marks a judged mob and makes the module skip a mob that carries it from the start. |
| Bosses | Tag `upgradearsenal.boss`, its Disasters, the Ender Dragon, the Wither: never buffed. Per person: the boss hits a player g times as hard and takes 1 / g of that player's damage. g = 0.6 at S 0, 1.0 at S 15, 1.5 at S 30, 1.83 at S 40 (S without the tier part), x (1 + 0.12 per tier), kept within 0.6 to 3.0. Its Jujutsu, Hunter x Hunter, Titan, shifter and lair bosses all go this way; none scales by party size or has a rule of its own. |
| Spawns | Weighted picks of cursed spirits and Titan kinds lean toward the player's grade (from the level). Weak kinds keep their weight. |
| Rewards | None follow: renown is paid from the unbuffed health. New Game Plus has its own loot bonus. |
| Config | None. One switch in code for its self-test. |

### 15.2 A Bleach player's strength

Before: Upgrade Arsenal saw a Soul Reaper as level 0, so only gear counted (finding P6: a level 50 Bankai player met Sukuna (Heian) at g 0.87). Now Upgrade Arsenal has an addon hook, `Scaling.addStrength(id, levels)`: another mod says which Upgrade Arsenal level its own progress equals for a player, and the module takes the higher of that and its own level (never the sum: one path per player) for the mob buff, the boss factor and the grade-weighted spawns. Gear is read by Upgrade Arsenal from the player as before, whatever the path.

**Path strength** (`Balance.pathStrength`) = `scalingStrengthPerLevel` (0.4) x spirit level + stage bonus (`STAGE_STRENGTH`: awakened 0, Shikai 5, Bankai 7, mask 8), at most 30; 0 for a player who has not awakened. The stage is the highest one reached, not the form held: a mob is judged once, when it appears, and sealing the sword must not make it weaker. Quincy and Fullbringer use the same stages.

Fitted so that equally advanced players of either path deal about the same damage to the mob that is then scaled for them (damage a second: section 4, 7 and 13.1; effective health against a 20 damage blow, armour and Protection counted):

| Stage of play | Upgrade Arsenal player | S | Damage a second | Effective health | Bleach player | Path | S | Damage a second | Effective health |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Early | level 0 to 5, bronze | 4 to 9 | 10 to 11 | 29 | level 0 to 5, Asauchi, iron | 0 to 2 | 3 to 5 | 8 to 11 | 25 |
| Mid | level 10 to 15, mythril, Protection III | 17 to 24 | 15 to 18 | about 150 | level 20, Shikai, diamond, Protection III | 13 | 20 | 18 | 115 |
| Late | level 16 to 24, voidite, Protection IV | 26 to 34 | 18 to 42 | about 490 | level 40, Bankai, netherite, Protection IV | 23 | 32 | 34 | 216 |
| Endgame | level 30, five-star artifacts, armour 30 | 40 | 82 melee, 55 to 90 techniques | about 760 | level 50, Bankai and mask, full skill tree (+25% damage, +30% health) | 28 | 38 | 45, 67 masked | 300 |

Other points on the line: level 10 with Shikai is 9 (S 15.5 in diamond), level 30 with Shikai 17 (25.5 in netherite), level 30 with Bankai 19, level 40 with the mask 24. In Upgrade Arsenal's grades: Grade 3 from level 10 with Shikai, Grade 2 from level 13, Grade 1 from level 28 with Shikai or with Bankai (level 30: 19), Special Grade from level 40 with the mask or level 43 with Bankai.

Time to kill the same scaled pack mob, seconds:

| Mob (base health) | Upgrade Arsenal player | Bleach player |
| --- | --- | --- |
| Grade 3 curse (30), early | 39 health, 3.7 s | 38 health, 4.0 s |
| Grade 2 curse (75), mid | 150 health, 9 s | 150 health, 8 s |
| Special Grade curse (310), late | 775 health, 26 s | 775 health, 28 s |
| the same, endgame | 775 health, 11 s | 775 health, 12 to 14 s masked, 17 to 22 s unmasked |
| Sukuna (Heian) (1,000), endgame | g 1.83: 1,830, 20 to 33 s | g 1.75: 1,750, 26 to 39 s (before: g 0.87, 870, 16 to 20 s) |

The Bleach player is placed a little under the Upgrade Arsenal player of the same stage (20 against 17 to 24, 32 against 26 to 34, 38 against 40) because their damage and above all their effective health are lower at the top.

### 15.3 Our enemies

One switch, `scaling` (default on), for all of this.

**Ordinary enemies** (Hollows of classes 1 to 3, Arrancar; `Balance.judge`): the pack's buff exactly, once, a tick after the mob appears, from the nearest player, never for a mob loaded from disk, never again. So there is nothing to heal in mid-fight when a stronger player walks up. Health keeps its share. Health, armour and knockback resistance are permanent attribute modifiers (`bleachmod:scale_health` and so on); the damage bonus is stored on the mob (`bleachmod_scaling` in its persistent data) and multiplies every blow it deals in `Balance.onIncomingDamage`, because Cero, shots and several moves (`HollowMoves`, `NpcMoves`) never read the attack attribute. Frozen exhibits of the /test gallery are left alone.

In the pack the numbers are Upgrade Arsenal's own (`Scaling.buffAt`: its nearest-player rule, its curve, its caps, New Game Plus included). Our mobs keep the tag `upgradearsenal.scaled` from their constructors so that Upgrade Arsenal does not also buff them itself: its buff raises the attack attribute, which would leave a Cero at base damage and, with ours on top, count the claws twice.

**Bosses** (every Vasto Lorde, the captains, Jidanbo, the Espada, the Privaron Espada; `Balance.isBoss`): per person, never a change of health, so bars and boss bars stay right and a party of unequal players each gets their own fight. In the pack they carry `upgradearsenal.boss` (set by the bridge when they join a level) and Upgrade Arsenal applies g; they are then bosses for everything else it does too (techniques that spare bosses, no gore effect, renown x 3, the Seal of Ascension roll for its level 30 players). Without the pack `Balance` applies the same g from our own strength.

**Not twice.** The tables (`HollowKind`, `NpcKind`) are tuned for the player expected to fight each mob, where Upgrade Arsenal's are what a player of no strength meets. So while scaling is on our enemies start from a share of their tables (`SCALED_HOLLOW_BASE` 0.8, `SCALED_NPC_BASE` 0.7, health and damage): an iron-geared new player (S 5: health x 1.25) meets an ordinary Hollow at 0.8 x 1.25 = 1.0, and the captains and Espada come out between 0.82 and 1.22 of their tables for the players they were made for. With that the flat pack multipliers `npcHealth` and `npcDamage` went from 1.25 back to 1.0: the 1.25 was the answer to pack players being stronger (P3, P4), which the per-person factor now gives (a level 30 pack player meets an Espada at 0.7 x 1.83 = 1.28, a level 50 Bleach player at 1.22).

Health / attack as met (pack values, `hollowHealth` and the rest at 1.0). "New": level 0 to 5 in iron, S 3 to 5. "Mid": level 20, Shikai, diamond, S 20. "Endgame": level 50 at stage 4 (S 37.5) or an Upgrade Arsenal level 30 player (S 40).

| Enemy (table) | New | Mid | Endgame | Rule |
| --- | --- | --- | --- | --- |
| Fishbone D (40 / 6) | 37 to 40 / 5.2 to 5.5 | 64 / 7.7 | 80 / 9.1 | buff |
| Grand Fisher (80 / 9) | 74 to 80 / 7.8 to 8.3 | 128 / 11.5 | 160 / 13.7 | buff |
| Gillian (200 / 14, Cero 18) | 184 to 200 / 12.2 to 12.9 | 320 / 17.9, Cero 23 | 400 / 21.3, Cero 27 | buff |
| Hooleer (500 / 18) | 460 to 500 / 15.7 to 16.6 | 800 / 23 | 1,000 / 27.4 | buff |
| Adjuchas Grimmjow (320 / 14) | 294 to 320 / 12.2 to 12.9 | 512 / 17.9, +2 armour | 640 / 21.3, +4 armour | buff |
| Arrancar (240 / 16) | 193 to 210 / 12.2 to 12.9 | 336 / 17.9 | 420 / 21.3 | buff |
| Vasto Harribel (700 / 20) | g 0.71: 400 / 11 | g 1.17: 650 / 19 | g 1.75 to 1.83: 980 to 1,030 / 28 to 29 | boss; health is effective health |
| Horned Hollow (1,200 / 24) | 685 / 14 | 1,120 / 22 | 1,680 to 1,760 / 34 to 35 | boss |
| Jidanbo (400 / 18) | 200 / 9 | 330 / 15 | 490 to 510 / 22 to 23 | boss |
| Soi Fon (420 / 10) | 210 / 5 | 340 / 8.2 | 510 to 540 / 12 to 13 | boss |
| Byakuya (650 / 18) | 325 / 9 | 530 / 15 | 800 to 830 / 22 to 23 | boss |
| Kenpachi (1,800 / 24) | 900 / 12 | 1,470 / 20 | 2,200 to 2,310 / 29 to 31 | boss |
| Privaron Dordoni (900 / 16) | 450 / 8 | 735 / 13 | 1,100 to 1,155 / 20 to 21 | boss |
| Espada Grimmjow (2,000 / 24) | 1,000 / 12 | 1,630 / 20 | 2,450 to 2,570 / 29 to 31 | boss |
| Yamamoto (2,800 / 26) | 1,400 / 13 | 2,290 / 21 | 3,430 to 3,590 / 32 to 33 | boss |
| Starrk (3,000 / 26) | 1,500 / 13 | 2,450 / 21 | 3,675 to 3,850 / 32 to 33 | boss |

For the player each boss was made for: Soi Fon at level 20 x 0.82, Byakuya and the Privaron at level 30 x 0.94, a Vasto Lorde at level 30 x 1.08, Kenpachi at level 40 x 1.10, the Horned Hollow at level 40 x 1.25, Yamamoto and the Espada at level 45 x 1.17 (Starrk 3,520: 153 s of the 175 s of Bankai) and at level 50 x 1.22 (3,675: 160 s of 188 s).

**What moved for the player a mob was made for.** Class 1 is as section 4 says. A Gillian for a level 10 Shikai player (S 15.5) has 284 health and 16.4 attack (x 1.42 and x 1.17, +1.5 armour); an Adjuchas for a level 20 Shikai player 512 and 17.9 (x 1.6 and x 1.28, +2 armour). Those fights are that much longer than sections 3 and 4 say, and spirit XP is unchanged (below), so the hunting hours between level 10 and 30 grow by up to about half. This is the pack's own rule (its ladder absorbs the same); `hollowHealth` and `spiritXp` are the knobs if it proves too slow.

**A party.** Ordinary enemy: whoever is nearest when it appears decides, for everyone who then fights it (a new player next to an endgame friend meets the friend's Hollows). Boss: each player has their own g, both ways, at the same moment. Espada Sigil shares count damage after the division, so a weaker player's blows count for more.

**First encounters** (`entity/Encounters`: +25 / 60 / 100% health and +0 / 25 / 40% attack by pressure gap). The two run against each other: the encounter bonus grows as the player is weaker than the Hollow, the buff as the player is stronger. Both health bonuses are shares of base, so today they add: an Adjuchas first met by a level 20 Shikai player has 320 x 0.8 x (1 + 1.0 + 0.25) = 576 instead of 512; by a brand-new player 320 x 0.8 x (1 + 0.15 + 1.0) = 550. The only large sum needs a strong player with no pressure rating at all (a pack veteran who can notice Hollows): +150% and +100%, 896. `Balance.encounterBonus(mob, health, bonus)` returns what is left of an encounter bonus over the buff (the larger of the two counts, never the sum); `Encounters.scale` should pass its two bonuses through it (Creature lane). On a Vasto Lorde the encounter bonus (max health) and g (per person) multiply; for the level 30 player it was made for that is the encounter's own +25%.

**Proving Pit.** Pit Hollows are scaled like any other of their kind (classes 1 to 3 buffed, Vasto Lordes per person). The champion's own health and attack factors (x 1.5 to 2.5, x 1.25) are a fixed ladder, not player scaling, and stay on top.

**Rewards.** Unchanged, as in the pack, where the buff pays nothing extra: spirit XP is per class and kind, Kan per kind, drops per loot table; none reads health. `Balance.spiritXp()` and `kan()` are untouched.

**Pressure.** `SpiritPressure` ratings are not touched: they say who notices and outranks whom.

### 15.4 Without Upgrade Arsenal

The same model from our own numbers (`Balance`), so a world plays the same with and without the pack:

| Part | Rule |
| --- | --- |
| Strength | S = path strength (15.2) + gear (0 to 10, Upgrade Arsenal's formula). 0 to 40. |
| Ordinary enemies | health +4.1% per S up to `scalingHealthCap` (+123%), all damage +3% per S up to 0.73 of the cap (+90%), armour + S / 10 (cap 4), knockback resistance + S / 100 (cap 0.3); nearest player within 128 blocks; once, a tick after the mob appears. |
| Bosses | per person, g = 0.6 at S 0, 1.0 at 15, +1 per 30 above, within 0.6 to 3.0. |
| Base | 0.8 (Hollows) and 0.7 (the others) of the tables while scaling is on. |

| Option (`bleachmod-balance.toml`) | Default | Range | Meaning |
| --- | --- | --- | --- |
| `scaling` | true | | Off: every enemy has its table values for everyone, the base shares are not applied, and in the pack spiritual pressure counts for nothing in Upgrade Arsenal and our bosses lose its boss tag. |
| `scalingStrengthPerLevel` | 0.4 | 0 to 2 | Strength a spirit level is worth; also what the pack is told. |
| `scalingHealthCap` | 1.5 | 0 to 10 | Highest health bonus; damage stops at 0.6 of it. Not used in the pack. |
| `asauchiImprintToAwaken` | 25 | 10 to 100000 | Imprint an Asauchi needs to awaken (not a scaling option; listed here with the rest of the file). |

When the bridge is running (`Balance.scaledBy`), our own buff and boss factor are off and Upgrade Arsenal's are used: one system at a time. A stock Upgrade Arsenal without `Scaling.addStrength` leaves ours running for our mobs (they carry `upgradearsenal.scaled`, so nothing is buffed twice) and sees a Soul Reaper through gear only, as before.

### 15.5 Not determined

- Nothing was run in the game. The self-test additions in `ScalingTest` have not been run either.
- Sections 3 and 4 are not recomputed with scaling on; 15.3 gives the factors.
- Mobs already in a world keep their state: they were never judged and are not judged when loaded, so they only drop to the 0.8 or 0.7 base. Bosses get the tag when they next join a level.
- The damage bonus multiplies every blow of a buffed mob, where Upgrade Arsenal's own mobs get it on the attack attribute only. For our mobs this is on purpose.
- Whether a pack player who has not awakened can come to fight Hollows often enough for the first-encounter sum to matter.

## 16. Early game against Upgrade Arsenal (2026-12-05)

Owner request (2026-12-05): "The other awakenings (Upgrade Arsenal's Cursed Energy, Heaven's Pact, Nen...) get more powerful quicker, and even in their base form they're a bit more powerful." Coordinator ruling the same day: balance against the **median** Upgrade Arsenal awakening, with the strongest one a bit above where Bleach sits; inside Bleach the four paths keep a clear order with none far ahead or behind. Read from `UpgradeArsenal/src/main/java/com/upgradearsenal/` as it stood on 2026-12-05 (another agent is narrowing UA's own spread at the same time, so its strongest numbers may come down). Nothing here was play-tested: every number is arithmetic.

### 16.1 What Upgrade Arsenal gives

| Thing | Number | Source |
| --- | --- | --- |
| Level cap, cost | 30 levels, level n = 30 × n² renown (level 1 = 30, 10 = 3,000, 30 = 27,000); renown only from kills (own mobs max health ÷ 3) | `Progress.java:17`, `:19`, `:72-115` |
| Skill points | level + 1 (2 at level 1) | `Progress.java:65` |
| Technique power | (1 + 0.025 × level) × 1.25 with the Potency node (2 points, no level gate): × 1.28 at level 1, × 1.53 at 9, × 1.72 at 19, × 2.19 at 30 | `Arts.java:185`, `SkillTree.java:135` |
| Moves | move 1 at once; move 2 at level 3 (1 point), move 3 at level 8 (2), ultimate at 15 (4); costs and cooldowns do not scale with level | `SkillTree.java:129-131`, `Arts.java:168` |
| Energy / aura pool | 60 + 2 × (0 to 60), mean 120 (4%: 320 to 400); does not grow with level | `Arts.java:161-164`, `Nen.java:454` |
| Regeneration | 1.5% of the pool a second (1.8/s at 120); × 1.6 with the Flow node | `Arts.java:621`, `NenTree.java:286` |
| Empowered hits | +30% melee at level 0 to +120% at level 30, max(3, 2% of the pool) a swing | `Punch.java:43-46` |
| Low first move (Shrine) | Dismantle: 9 a hit, 22 blocks, cost 12, cooldown 20 | `TechAShrine.java:137`, `:166` |
| **Median first move (Nen, Gon)** | Rock: 16 + 4% of max health, reach 4.5, after a charge; cost 14, cooldown 50 | `NenGon.java:48`, `:146` |
| Strong first move (Limitless) | Blue: 2 every 5 ticks for 3 s within 3.5 blocks plus 6 at the end (about 30 in all), pulls in 9 blocks; cost 18, cooldown 70 | `Arts.java:101`, `:373-380` |
| Second moves (level 3) | Red 11 + 3% max health, radius 6, cost 24, cooldown 90; Paper 12 on an 18-block line, cost 16, cooldown 70 | `Arts.java:102`, `:409-417`; `NenGon.java:49` |
| Late (node at level 18) | Hollow Purple 70 + 30% of max health, 56 blocks | `Arts.java:392`, `:464` |
| Heaven's Pact | no moves and no pool; a rolled attribute bundle from the start: Glass Cannon +10 attack and −10 health, Titan +16 health and +4 attack, Apex (3% of rolls) +20 health, +6 attack, +30% speed | `Pacts.java:55-76`, `:107-117` |

So the median Upgrade Arsenal player (a move-using awakening, not the pact) has one move at the start worth about 20 damage a press for 14 energy at level 1 (Potency bought with the first points), 1.46 damage per energy; the strongest (Blue) about 38 in an area for 18, 2.1 per energy.

### 16.2 What changed here

| What | Before | After | Why |
| --- | --- | --- | --- |
| Technique power by level (`CombatStats.techniquePower`): every technique, Kido, Cero, Fullbring blast, Licht Regen and Pfeil Burst of every path; not the Quincy's drawn arrows (its basic attack, like a sword blow) | none: technique damage never grew with level | × (1 + 0.025 × level) up to level 10 (× 1.25), flat after | the pack's own rate (`Arts.java:185`), stopped at Shikai so the late game stays as tuned |
| Empowered strike and guard reach their top values (`CombatStats.STANCE_FULL_LEVEL`) | at level 50 | at level 30 | the same curve by level as `Punch.java:43` (+30% to +120% over 30 levels) |
| Asauchi | 5.35 | 6.42 | was under a vanilla iron sword (6) |
| Byakurai (Soul Reaper, stage 1) | 9.63 for 10 | 12.84 for 8 | |
| Zanjutsu Cut | 10.7 for 8 | 12.84 for 8 | |
| Senka | 10.7 for 10 | 12.84 for 8 | |
| Counter Stance | 12.84 | 14.98 | |
| Heilig Pfeil, full draw (Quincy) | 7.49 / 11.77 / 17.12 / 17.12 by stage | 8.56 / 11.77 / 19.26 / 19.26 | stage 1 under every other basic attack; stage 3 at 76% of the Soul Reaper (section 7) |
| Pfeil Burst (3 arrows at half a full draw) | 3 × 3.75 | 3 × 4.28 = 12.84 | follows Heilig Pfeil |
| Licht Regen, each of 12 arrows | 2.14 | 2.68 | lost most of its damage to armour at stage 3 |
| Seele Slash | 11.77 for 10 | 12.84 for 8 | |
| Bringer Blast (Fullbringer) | 12.84 for 12 | 12.84 for 10 | |
| Dirty Boots stomp (radius 4) | 10.7 | 12.84 (16.05 on dirt) | |
| Soul Pull | 10.7 for 10 | 11.77 for 8 | |
| Rend (Hollow) | 6.42 for 8; 8.56 at Adjuchas | 10.7 for 6; 12.84 at Adjuchas | the Hollow's stage 1 was the weakest kit of the four by about a quarter |
| Acid Spit | 6.42 | 8.56 (and the poison) | |
| Hollow's Roar | 4.28 | 5.35 | |
| Pounce (stage 2) | 9.63 | 12.84 | |
| Sealed Blade (Hollow, stages 3 and 4) | 11.77 | 12.84 | stage 3 has no form; it sat at about 68% of a Bankai |
| Bringer Light cooldown | 8 ticks | 10 | the 0.5 s floor below |

Unchanged on purpose: Shikai, Bankai, Vollständig, Completed and True Fullbring, Resurrección and every stage 3 and 4 technique's table number; the Reiatsu pool and regeneration (Systems lane; 100 and 1.5 a second against the pack's mean 120 and 1.8 is close enough once the early costs came down); the stage gates (level 10, 30, 40).

### 16.3 Side by side

Damage per press and per point of the resource, against a target with no armour; Upgrade Arsenal at the level a player reaches in the same time, with Potency. Bleach level ↔ pack level as in section 15.2 (level 10 Shikai ≈ pack level 9, level 30 Bankai ≈ 19, level 50 at stage 4 ≈ 28).

| Stage | Upgrade Arsenal, strongest (Limitless) | Upgrade Arsenal, **median** (Nen, Gon) | Bleach before | Bleach after |
| --- | --- | --- | --- | --- |
| Start (pack level 1; Bleach level 0 to 5, stage 1) | Blue about 38 in an area for 18 (2.1 a point), 1 move; pool 120 | Rock 20.5 + 5% health for 14 (1.46 a point), 1 move; pool 120 | best move 9.6 to 12.8 for 8 to 12 (0.8 to 1.3 a point); 4 to 6 moves; pool 100 | 12.8 to 15 for 6 to 10 (1.3 to 1.8 a point), × 1.125 at level 5; 4 to 6 moves; pool 100. A full bar: about 160 damage against the median's 176 |
| Mid (pack level 9; Bleach level 10, stage 2) | Red (11 + 3%) × 1.53 = 17 + 4.6% in radius 6 for 24; three moves | Paper 12 × 1.53 = 18 on a line for 16; Rock 24.5 + 6%; three moves | Getsuga 15 for 15 (1.0), Shakkaho 15 in an area | Getsuga 18.7 for 15 (1.25), Shakkaho 18.7, Licht Regen 12 × 3.35, Bringer Blade 20 |
| Late (pack level 19 to 28; Bleach level 30 to 50, Bankai and stage 4) | Hollow Purple (70 + 30%) × 1.72 to 1.95 = 120 to 137 + 30 to 34% of health on a long cooldown; Domain | Gon's ultimate (cost 70, cooldown 3 minutes) and the third move × 1.72 to 1.95 | Black Getsuga 25.7 for 25, Gran Rey Cero 38.5 | the same × 1.25: Black Getsuga 32, Gran Rey Cero 48. Below the pack's ultimates, as before: Bankai is a sustained form, not one blow |

The four Bleach paths at stage 1, level 0, sustained damage a second on one target (melee at the full swing rate plus the best move as 1.5 Reiatsu a second allows):

| Path | Before | After | Note |
| --- | --- | --- | --- |
| Soul Reaper (sealed sword 7.49 @ 1.6, Byakurai or Zanjutsu Cut) | 12.0 + 1.9 = 13.9 | 12.0 + 2.4 = 14.4 | first; four moves, Shunpo |
| Hollow (claws 6.42 @ 1.6, Rend) | 10.3 + 1.2 = 11.5 | 10.3 + 2.7 = 13.0 | second; heals by devouring |
| Fullbringer (iron sword 6 @ 1.6, Bringer Blast) | 9.6 + 1.6 = 11.2 | 9.6 + 1.9 = 11.5 | grows with whatever weapon the pack gives |
| Quincy (bow 7.49 / 8.56 a second at 40 blocks, Pfeil Burst) | 7.5 + 1.7 = 9.2 | 8.6 + 2.4 = 11.0 | last, but from 40 blocks away |

Spread: 66% to 100% before, 76% to 100% after. At stage 3 (section 7's model) the Quincy moves from 76% to about 88% of the Soul Reaper and the Hollow's stage 3 from about 68% to 74%; the Fullbringer's 108% was left alone (it depends on the pack's weapon).

### 16.4 The 0.5 s floor

Owner request (2026-12-05): no keyed ability fires again in under 0.5 s. `CombatStats.MIN_ABILITY_COOLDOWN` = 10 ticks, applied after every cooldown multiplier (skill nodes, the forged sword's menuki, the Unbound relic) to Shunpo (20 ticks before multipliers), every sword technique (`Techniques.use`) and every path technique (`PathTechniques.use`). Raised outright: Bringer Light 8 → 10. Already at 10 or above and so untouched: Bala (10), the stance keys (10), every toggle (20). Left alone as held or drawn moves: the Quincy bow's Heilig Pfeil and Seele Schneider shots (the draw is the wait), held Ceros. The HUD's move slots show whatever the server sends, so they show the new cooldowns as they are.

### 16.5 Flash steps

Every step (Shunpo, Hirenkyaku, Bringer Light, Lunge, Sonido) and the dashes and leaps built on them (Senka, Rushing Cut, Flash Sting, Scaffold Rush, Pounce, Dirty Kick) land through one rule, `combat/FlashStep`: spots along the look line from the full range back toward the player, each one's column searched 6 blocks down and 4 up for a standing height (nearest the line first), counted only if the body fits, nothing harmful is there (lava, fire, magma, campfire, cactus, berry bush, powder snow, wither rose) and the body can get there through open space (straight, or over what is between, at most 2 blocks above the higher end). So a step climbs a ledge, drops off one, stops in front of a wall and never passes through one, never ends in lava or over the void. A step taken in the air may still end in the air over ground, as before. It is refused ("Nowhere to stand within reach of a step") only when no spot within the range counts; costs, ranges and cooldowns are unchanged. Numbers: `CombatStats.FLASH_*`. Game tests: `bleachmod:terrain` checks `flash_step_up`, `_down`, `_wall`, `_lava`, `_nowhere`, `_air`.

### 16.6 Not determined

- Nothing was played. The comparison is per press and per point of resource; the pack's percent-of-health damage, Black Flash crits and artifacts are left out.
- The pack's median is taken from the moves read in full (Limitless, Gon, Dismantle); the other Hatsu and techniques were read for cost and cooldown only.
- Sections 4, 5 and 7 are not recomputed with technique power; at level 10 and up every technique there is × 1.25.

## 17. +5 base damage, +3 weapons (2026-12-05)

Owner request: "just increase all base damage values by 5, for Bleach", then "and by 3 for the weapons". Every Bleach player power got +5 to its table number; every Bleach weapon's base attack got +3. Mob, NPC and Hollow-enemy damage, PvP multipliers and config options are unchanged. Moves that hit many times got +5 on the move's total, spread over the hits (marked M). Senkei, Benihime Restructure and Chikasumi no Tate stay at 0. The tables in the sections above show the numbers as they were before this change; the constants carry a `// +5 base damage 2026-12-05` or `// +3 weapon damage 2026-12-05` note with the old value.

**Weapons (+3)**

| Constant | Old | New |
| --- | --- | --- |
| `CombatStats.ASAUCHI_DAMAGE` | 6.42 | 9.42 |
| `CombatStats.SEALED_DAMAGE` (every sealed Zanpakuto) | 7.49 | 10.49 |
| `CombatStats.SHIKAI_DAMAGE` / `BANKAI_DAMAGE` (Zangetsu) | 10.7 / 13.91 | 13.7 / 16.91 |
| `ZanpakutoSpirit` Shikai / Bankai: Hyorinmaru | 10 / 14 | 13 / 17 |
| Sode no Shirayuki | 9 / 14 | 12 / 17 |
| Senbonzakura | 8 / 12 | 11 / 15 |
| Zabimaru | 13 / 18 | 16 / 21 |
| Ryujin Jakka | 11 / 15 | 14 / 18 |
| Shinso | 8 / 12 | 11 / 15 |
| Benihime | 9 / 13 | 12 / 16 |
| Suzumebachi | 5 / 7 | 8 / 10 |
| Zangetsu (form record; the items use `SHIKAI_DAMAGE` / `BANKAI_DAMAGE`) | 10 / 13 | 13 / 16 |
| `PathStats.SEELE_SCHNEIDER_DAMAGE` (Quincy blade, melee) | 7.49 | 10.49 |
| `PathStats.SEALED_BLADE_DAMAGE` (Hollow) | 12.84 | 15.84 |
| `PathStats.FORM_DAMAGE` (Fullbring melee by form; x 0.5 for Brazo Derecha and Dirty Boots) | 2.14 / 4.28 / 6.42 | 5.14 / 7.28 / 9.42 |
| `CombatStats.DAGGER_DAMAGE` (Sekkiseki dagger) | 4.28 | 7.28 |
| `CombatStats.SHUNKO_DAMAGE` (Shunko Wraps held) | 8.56 | 11.56 |
| `CombatStats.BOKKEN_DAMAGE_BASELINE` (shown 3 -> 6) | 2 | 5 |
| `CombatStats.BONE_KNIFE_DAMAGE` | 4.28 | 7.28 |
| `CombatStats.BONE_SPEAR_MELEE_DAMAGE` / `BONE_SPEAR_THROWN_DAMAGE` | 5.35 / 7.49 | 8.35 / 10.49 |

**Powers (+5)**

| Constant | Old | New |
| --- | --- | --- |
| `GETSUGA_DAMAGE` / `GETSUGA_BLACK_DAMAGE` | 14.98 / 25.68 | 19.98 / 30.68 |
| `PLAYER_CERO_DAMAGE` (Visored Cero, Hollow Cero stage 2) | 21.4 | 26.4 |
| `COUNTER_DAMAGE` | 14.98 | 19.98 |
| `ZANJUTSU_CUT_DAMAGE`, `SENKA_DAMAGE`, `BYAKURAI_DAMAGE`, `RUSHING_CUT_DAMAGE`, `FLAME_WAVE_DAMAGE` | 12.84 | 17.84 |
| `SHAKKAHO_DAMAGE`, `KAMISHINI_DAMAGE` | 14.98 | 19.98 |
| `SOKATSUI_DAMAGE`, `RYUSENKA_DAMAGE` | 19.26 | 24.26 |
| `HAINAWA_DAMAGE` | 4.28 | 9.28 |
| `RIKUJOKORO_DAMAGE`, `HAKUREN_DAMAGE`, `SHUNKO_BURST_DAMAGE` | 6.42 | 11.42 |
| `JUJISHO_DAMAGE` (M, 2 cuts) | 14.98 | 17.48 |
| `TSURARA_DAMAGE` (M, 3 volleys) | 5.35 | 7.02 |
| `SENNEN_HYORO_DAMAGE`, `SHUNKO_STRIKE_DAMAGE` | 21.4 | 26.4 |
| `SHIRAFUNE_DAMAGE`, `HAKKA_DAMAGE`, `NAKE_BANKAI_DAMAGE` | 17.12 | 22.12 |
| `GOKEI_DAMAGE` (M, 3 hits) | 6.42 | 8.09 |
| `WHIP_SWEEP_DAMAGE`, `ICE_DRAGON_DAMAGE`, `TSUKISHIRO_DAMAGE`, `HOWL_DAMAGE`, `NAKE_DAMAGE` | 10.7 | 15.7 |
| `HIGA_ZEKKO_DAMAGE` (M, 3 hits) | 9.63 | 11.3 |
| `JOKAKU_ENJO_DAMAGE` (M, 6 pulses) | 3.21 | 4.04 |
| `TENCHI_KAIJIN_DAMAGE` | 36.38 | 41.38 |
| `EXTENDING_SWEEP_DAMAGE`, `SHOOT_TO_KILL_DAMAGE` | 9.63 | 14.63 |
| `NIGEKI_FIRST_DAMAGE` / `NIGEKI_SECOND_DAMAGE` (M, 2 stings) | 6.42 / 16.05 | 8.92 / 18.55 |
| `SCATTER_DAMAGE` (M, 5 hits) | 3.21 | 4.21 |
| `KAGEYOSHI_DAMAGE` (M, 12 hits) | 3.21 | 3.63 |
| `HIKOTSU_DAMAGE` | 27.82 | 32.82 |
| `KYOKUJITSUJIN_DAMAGE` | 25.68 | 30.68 |
| `BUTO_DAMAGE` (M, 3 shots) | 12.84 | 14.51 |
| `RAIKOBEN_DAMAGE` | 32.1 | 37.1 |
| `PathStats.HEILIG_DAMAGE` by stage | 8.56 / 14.98 / 25.68 / 25.68 | 13.56 / 19.98 / 30.68 / 30.68 |
| `LICHT_REGEN_DAMAGE` (M, 12 arrows; Vollständig's 24 arrows get +10) | 3.21 | 3.63 |
| `SEELE_SLASH_DAMAGE`, `BRINGER_BLAST_DAMAGE`, `DIRTY_BOOTS_DAMAGE`, `REND_DAMAGE_ADJUCHAS`, `POUNCE_DAMAGE`, `CERO_DOBLE_EMPTY_DAMAGE` | 12.84 | 17.84 |
| `GRITZ_ART_DAMAGE` | 4.28 | 9.28 |
| `SANKT_ZWINGER_DAMAGE` (M, 10 pulses) | 5.35 | 5.85 |
| `SEELE_SCHNEIDER_ARROW_DAMAGE`, `CERO_DOBLE_MIN_DAMAGE` | 17.12 | 22.12 |
| `HEIZEN_DAMAGE`, `REND_DAMAGE` | 10.7 | 15.7 |
| `SPRENGER_DAMAGE` | 25.68 | 30.68 |
| `SOUL_PULL_DAMAGE` | 11.77 | 16.77 |
| `BRINGER_BLADE_DAMAGE` by form | 16.05 / 25.68 / 32.1 | 21.05 / 30.68 / 37.1 |
| `SCAFFOLD_RUSH_DAMAGE`, `STOMP_DAMAGE` by form | 14.98 / 21.4 / 27.82 | 19.98 / 26.4 / 32.82 |
| `EL_DIRECTO_DAMAGE`, `DIRTY_KICK_DAMAGE` by form | 17.12 or 16.05 / 23.54 / 29.96 | 22.12 or 21.05 / 28.54 / 34.96 |
| `LA_MUERTE_DAMAGE` by form | 21.4 / 32.1 / 38.52 | 26.4 / 37.1 / 43.52 |
| `CLAW_DAMAGE` by stage (claws count as a power) | 6.42 / 8.56 | 11.42 / 13.56 |
| `RESURRECCION_CLAW_DAMAGE` | 16.05 | 21.05 |
| `HOLLOW_CERO_DAMAGE` stage 3 / 4 | 27.82 / 32.1 | 32.82 / 37.1 |
| `HOLLOW_ROAR_DAMAGE` | 5.35 | 10.35 |
| `ACID_SPIT_DAMAGE`, `BALA_DAMAGE` | 8.56 | 13.56 |
| `CERO_DOBLE_MAX_DAMAGE` (cap) | 42.8 | 47.8 |
| `GRAN_REY_CERO_DAMAGE` | 38.52 | 43.52 |
| `SkillTree.BANKAI_BURST_DAMAGE` / `SKLAVEREI_DAMAGE` / `ROAR_DAMAGE` (keystones) | 8 / 4 / 6 | 13 / 9 / 11 |

Derived, not edited: Pfeil Burst is 3 arrows at 0.5 x Heilig Pfeil, so it gained +7.5 in total; Flash Sting and Homonka use the sword's attack, so they gained the +3 (x 2 under Homonka).

### 17.1 Second pass: powers +3, weapons +2, Ceros and Bankai techniques x 1.3 (2026-12-05)

Owner request, after preview9: every Bleach power +3 more (multi-hit moves share the +3, marked M; keystones count), weapons +2 more, then every Cero and every Bankai technique x 1.3 (marked x). Totals over the numbers before section 17: powers +8, weapons +5, then x 1.3 where marked. Kido that needs the Bankai stage (Sokatsui 27.26 -> 35.44, Rikujokoro 14.42 -> 18.75) also got x 1.3 (owner, 2026-12-05). The Fullbring, Quincy and Hollow per-stage tables got +3 only (their last index is not Bankai); Hollow Ceros are Ceros and got x 1.3. Constants carry `// +3 2026-12-05`, `// +3 / x1.3 2026-12-05` or `// +2 weapon damage 2026-12-05` with the old value.

**Weapons (+2)**

| Constant | Old | New |
| --- | --- | --- |
| `ASAUCHI_DAMAGE` | 9.42 | 11.42 |
| `SEALED_DAMAGE` | 10.49 | 12.49 |
| `SHIKAI_DAMAGE` / `BANKAI_DAMAGE` (Zangetsu) | 13.7 / 16.91 | 15.7 / 18.91 |
| `ZanpakutoSpirit` Shikai / Bankai: Zangetsu record, Hyorinmaru, Sode no Shirayuki, Senbonzakura, Zabimaru, Ryujin Jakka, Shinso, Benihime, Suzumebachi | 13/16, 13/17, 12/17, 11/15, 16/21, 14/18, 11/15, 12/16, 8/10 | 15/18, 15/19, 14/19, 13/17, 18/23, 16/20, 13/17, 14/18, 10/12 |
| `SEELE_SCHNEIDER_DAMAGE` | 10.49 | 12.49 |
| `SEALED_BLADE_DAMAGE` | 15.84 | 17.84 |
| `FORM_DAMAGE` | 5.14 / 7.28 / 9.42 | 7.14 / 9.28 / 11.42 |
| `DAGGER_DAMAGE`, `BONE_KNIFE_DAMAGE` | 7.28 | 9.28 |
| `SHUNKO_DAMAGE` | 11.56 | 13.56 |
| `BOKKEN_DAMAGE_BASELINE` (shown 6 -> 8) | 5 | 7 |
| `BONE_SPEAR_MELEE_DAMAGE` / `BONE_SPEAR_THROWN_DAMAGE` | 8.35 / 10.49 | 10.35 / 12.49 |

**Powers (+3; x = then x 1.3)**

| Constant | Old | New |
| --- | --- | --- |
| `GETSUGA_DAMAGE`, `COUNTER_DAMAGE`, `SHAKKAHO_DAMAGE` | 19.98 | 22.98 |
| `GETSUGA_BLACK_DAMAGE` (x), `KYOKUJITSUJIN_DAMAGE` (x) | 30.68 | 43.78 |
| `PLAYER_CERO_DAMAGE` (x; Visored Cero, Hollow Cero stage 2) | 26.4 | 38.22 |
| `ZANJUTSU_CUT`, `SENKA`, `BYAKURAI`, `RUSHING_CUT`, `FLAME_WAVE` | 17.84 | 20.84 |
| `SOKATSUI_DAMAGE` | 24.26 | 27.26 |
| `HAINAWA_DAMAGE` | 9.28 | 12.28 |
| `RIKUJOKORO_DAMAGE`, `HAKUREN_DAMAGE`, `SHUNKO_BURST_DAMAGE` | 11.42 | 14.42 |
| `JUJISHO_DAMAGE` (M 2, x) | 17.48 | 24.67 |
| `TSURARA_DAMAGE` (M 3) | 7.02 | 8.02 |
| `SENNEN_HYORO_DAMAGE` (x), `SHUNKO_STRIKE_DAMAGE` (x) | 26.4 | 38.22 |
| `SHIRAFUNE_DAMAGE` (x), `HAKKA_DAMAGE` (x), `NAKE_BANKAI_DAMAGE` (x) | 22.12 | 32.66 |
| `GOKEI_DAMAGE` (M 3) | 8.09 | 9.09 |
| `WHIP_SWEEP`, `ICE_DRAGON`, `TSUKISHIRO`, `HOWL`, `NAKE` | 15.7 | 18.7 |
| `HIGA_ZEKKO_DAMAGE` (M 3, x) | 11.3 | 15.99 |
| `JOKAKU_ENJO_DAMAGE` (M 6) | 4.04 | 4.54 |
| `TENCHI_KAIJIN_DAMAGE` (x) | 41.38 | 57.69 |
| `EXTENDING_SWEEP`, `SHOOT_TO_KILL` | 14.63 | 17.63 |
| `NIGEKI_FIRST` / `NIGEKI_SECOND` (M 2) | 8.92 / 18.55 | 10.42 / 20.05 |
| `RYUSENKA_DAMAGE` (x) | 24.26 | 35.44 |
| `SCATTER_DAMAGE` (M 5) | 4.21 | 4.81 |
| `KAGEYOSHI_DAMAGE` (M 12, x) | 3.63 | 5.04 |
| `HIKOTSU_DAMAGE` (x) | 32.82 | 46.57 |
| `KAMISHINI_DAMAGE` (x) | 19.98 | 29.87 |
| `BUTO_DAMAGE` (M 3, x) | 14.51 | 20.16 |
| `RAIKOBEN_DAMAGE` (x) | 37.1 | 52.13 |
| `HEILIG_DAMAGE` by stage | 13.56 / 19.98 / 30.68 / 30.68 | 16.56 / 22.98 / 33.68 / 33.68 |
| `LICHT_REGEN_DAMAGE` (M 12) | 3.63 | 3.88 |
| `SEELE_SLASH`, `BRINGER_BLAST`, `DIRTY_BOOTS`, `REND_DAMAGE_ADJUCHAS`, `POUNCE` | 17.84 | 20.84 |
| `GRITZ_ART_DAMAGE` | 9.28 | 12.28 |
| `SANKT_ZWINGER_DAMAGE` (M 10) | 5.85 | 6.15 |
| `SEELE_SCHNEIDER_ARROW_DAMAGE` | 22.12 | 25.12 |
| `HEIZEN_DAMAGE`, `REND_DAMAGE` | 15.7 | 18.7 |
| `SPRENGER_DAMAGE` | 30.68 | 33.68 |
| `SOUL_PULL_DAMAGE` | 16.77 | 19.77 |
| `BRINGER_BLADE_DAMAGE` | 21.05 / 30.68 / 37.1 | 24.05 / 33.68 / 40.1 |
| `SCAFFOLD_RUSH_DAMAGE`, `STOMP_DAMAGE` | 19.98 / 26.4 / 32.82 | 22.98 / 29.4 / 35.82 |
| `EL_DIRECTO_DAMAGE` | 22.12 / 28.54 / 34.96 | 25.12 / 31.54 / 37.96 |
| `DIRTY_KICK_DAMAGE` | 21.05 / 28.54 / 34.96 | 24.05 / 31.54 / 37.96 |
| `LA_MUERTE_DAMAGE` | 26.4 / 37.1 / 43.52 | 29.4 / 40.1 / 46.52 |
| `CLAW_DAMAGE` | 11.42 / 13.56 | 14.42 / 16.56 |
| `RESURRECCION_CLAW_DAMAGE` | 21.05 | 24.05 |
| `HOLLOW_CERO_DAMAGE` stage 3 / 4 (x) | 32.82 / 37.1 | 46.57 / 52.13 |
| `HOLLOW_ROAR_DAMAGE` | 10.35 | 13.35 |
| `ACID_SPIT_DAMAGE`, `BALA_DAMAGE` | 13.56 | 16.56 |
| `CERO_DOBLE_MIN_DAMAGE` (x) / `CERO_DOBLE_MAX_DAMAGE` (x, cap) / `CERO_DOBLE_EMPTY_DAMAGE` (x) | 22.12 / 47.8 / 17.84 | 32.66 / 66.04 / 27.09 |
| `GRAN_REY_CERO_DAMAGE` (x) | 43.52 | 60.48 |
| `SkillTree.BANKAI_BURST_DAMAGE` (x) / `SKLAVEREI_DAMAGE` / `ROAR_DAMAGE` | 13 / 9 / 11 | 20.8 / 12 / 14 |
