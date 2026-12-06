# Power parity: Bleach paths against Upgrade Arsenal awakenings

Owner request (2026-12-05): "make the Bleach stuff a little bit stronger until it's on par with the strongest UA mod awakenings." This file measures both mods the same way and proposes the fewest constant edits that close the gap. Combat lane, measuring only: **nothing here has been applied**, nothing was run in the game, and every number is arithmetic from the code as it stood on 2026-12-05 (UA: `UpgradeArsenal`, branch bleach-addons, plus the Nen expansion in `UpgradeArsenal-nen`; Bleach: `ModSource` working tree). The model script is kept with the coordinator's scratch files (`parity.py`); every input is listed below so it can be redone by hand.

## 1. Method

**Two points of play**, matched by Upgrade Arsenal strength (`Balance.pathStrength` = 0.4 × spirit level + stage bonus, `Balance.md` 15.2):

| Point | Upgrade Arsenal | Bleach |
| --- | --- | --- |
| Mid | level 15: moves 1 to 3 and the ultimate; 16 skill points | spirit level 25, stage 2 (Shikai, Ginrei Kojaku, Clad, Adjuchas); 27 points |
| Endgame | level 30: 31 skill points | spirit level 50, stage 4 (Bankai and mask, Vollständig and Sklaverei, True Fullbring, Resurrección); 57 points |

**Gear is the same on both sides and left out**: armour (both wear pack armour to the cap), no artifacts, no fingers, no New Game Plus. Weapon where a path uses a pack weapon: mid 11 damage at 1.6 a second (netherite with Sharpness V), endgame the Executioner fragment (12 at 1.4). The Zanpakuto, claws and bow use their own numbers. Artifacts are discussed in section 4 because they do not reach both mods equally.

**Skill trees**: the damage build a player would own at that point. UA level 30 energy: Potency ×1.25, Reserves ×1.4, Flow ×1.6, Efficiency, Mastery +0.10 power, Black Flash focus and zone, Reinforce (+3 attack). Bleach: Sword Basics and the stage's melee node (+12% blows), Kansho (+12% techniques, Cero and arrows), the stage's technique node (+6%), Deep Reserves and Spirit Flow (+12% pool and regeneration), the path's own damage nodes (Fullbring Force +12%, Cero Control +12%, Blut Arterie +8% with the uniform's +10%), the upkeep nodes (-12%).

**Measures**, one target unless said:

- **20 s**: damage a second over 20 s from a full resource bar, every cooldown and cost paid, plain melee between casts (the brief's "sustained").
- **60 s**: the same over 60 s. A 20 s window flatters anything with a long cooldown (Dabura's domain waits 150 s) or a large bar (Bleach's 900), so this is the steadier number.
- **Burst**: best 5 s from full.
- **Composite**: the mean of four cells, 20 s and 60 s, each against a 2,000-health boss and a 600-health mob. UA's ultimates add a share of the target's **maximum health**, so UA does more against big targets; Bleach is flat damage and reads the same in both cells. Boss damage division (`h`) is the same for both sides at the same strength and is left out.
- **Effective health**: max health ÷ damage-taken multiplier, armour left out (the same on both sides); toggled guards listed apart.

**Resource rules used.** UA: pool 120 (the mean roll) × 1.4, regeneration 1.5% of the pool a second × 1.6 (`Arts.java:621`, `:660`), Empowered Hits ×(1.3 + 0.9 × level / 30) for max(3, 2% of the pool) a swing, Black Flash 18 to 23% ×2.2 refunding 15 energy. Bleach: pool 100 + 10 × level (+ stage bonuses, 800 at level 50) × 1.12, regeneration (1.5 + 0.15 × level) × 1.12, none in Bankai, Vollständig, Completed / True Fullbring, Resurrección or under the mask (`Progression.reiatsuPerSecond`); Empowered strike `Stances` ×(1.3 + 0.9 × level / 30) for max(3, 2% of the pool) a swing; technique power ×(1 + 0.025 × level) up to level 10. A greedy fill spends the bar on whatever deals most per point of Reiatsu (techniques within their cooldowns, then strikes); plain swings are free.

**The UA balance probe** (`BalanceProbe.java`, last run logged in `UpgradeArsenal/run/logs/2026-12-05-49.log.gz`) was read but not used as is: it adds the regeneration of one 5-tick step **every tick** (`fight()`, `d.energy + maxUnits × 0.00375` per tick), so it runs at 9 energy a second against the real 1.8. Its late numbers are about 1.9 times too generous on energy (300 against 156 in 20 s) and it leaves out Potency, melee and the trees. Its per-move damage was used to rank the arts; the totals below are recomputed. Reported to the UA lane, not fixed here.

## 2. Upgrade Arsenal

### 2.1 Which awakenings are strongest

Read from `AwakenPaths`, `Arts`, the `TechA` to `TechG` arts, `Nen*` (with the expansion), `Pacts`, `Titan*`, `Ascension`, `Fingers`, `ArtifactStats`, `ArtifactRelics`. Level 30, Potency (power 2.19), 156 energy in 20 s; technique part only, then melee added in the table below.

| Art | 20 s, 2,000 boss | 20 s, 600 | Why it is strong |
| --- | --- | --- | --- |
| Cursed Energy: **Dabura** | ~2,970 | ~1,920 | Domain: 72 lances of 10p + 0.8% max health in 12 s, heals, one death saved; cooldown 150 s (`TechDDabura.java:236-267`). About twice the next art. |
| Cursed Energy: Kenjaku | ~1,370 | ~780 | Womb Profusion 132p + 42% max health over 12 s; Vex summons |
| Cursed Energy: Disaster Tides | 1,301 | 797 | Skandha 135p + 36% max health to everything in r16 |
| Cursed Energy: Limitless (ranked Red) | 1,335 | 670 | Red 11 to 16p + 3 to 5% max health, Unlimited Void stun; Hollow Purple 70p + 30% |
| Nen: Chrollo (expansion) | ~930 | ~410 | stolen pages skip their art's balance tune; best Hatsu on bosses |
| Nen: Shalnark (new) | no limit on non-bosses | | Overload deals 4 × the puppet's max health (`NenShalnark.java:257`): an instant kill, very likely a bug. Left out of the comparison. |

Heaven's Pact has no moves: its best roll, **Apex** (3% of rolls), with the pact tree is +20 health, +6 attack, ×1.25 attack, heavenly empowered hits ×2.0 at level 30: about **93 a second** with the Executioner fragment, 75 at level 15. Titans (a serum, any path, separate 300 to 600-health body, 300 s cooldown after each shift) reach 70 to 180 a second at mastery 0 to 20; they are an item power open to everyone, not an awakening, and Bleach powers are sealed in Titan form, so they are listed but not used as the reference. Ascension gives only skill points.

Melee of a cursed-energy user, added to every art: Executioner fragment 12 + 3 tree attack, ×2.2 Empowered, Black Flash 23% ×2.2, 1.4 swings: **59 a second** at level 30, nearly self-paying (Black Flash refunds). Level 15: 11 at 1.6, ×1.75, Black Flash 12%: **35**.

### 2.2 UA numbers used (damage a second, no artifacts)

| Point | Awakening | 20 s boss | 20 s 600 | 60 s boss | 60 s 600 | Composite | Effective health | Mobility |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Endgame | **Dabura** | 204 | 152 | 116 | 101 | **143** | 20 (50 with Reinforcement 60%) | none of its own |
| Endgame | Kenjaku | 127 | 98 | 100 | 90 | 104 | 20 (50) | |
| Endgame | Disaster Tides | 124 | 99 | 100 | 91 | 103 | 20 (50); Water Shield ×0.5 for 6 s | |
| Endgame | Limitless | 126 | 93 | 95 | 85 | 100 | 20 (50); Infinity blocks hits for energy | Spatial Leap 32 to 56 blocks / 12 s, flight |
| Endgame | Heaven's Pact, Apex | 93 | 93 | 93 | 93 | 93 | **74** (50 health, ×0.68 taken) | +30% speed |
| Endgame | Nen, Chrollo | 96 | 70 | 85 | 70 | 80 | 44 (Ten, Ken 49%) | Killua dash 12 blocks / 2 s |
| Mid | **Dabura** | 155 | 114 | 83 | 69 | **105** | 20 (38) | |
| Mid | Heaven's Pact, Apex | 75 | 75 | 75 | 75 | 75 | 62 | |
| Mid | Kenjaku | 98 | 69 | 68 | 58 | 73 | 20 (38) | |
| Mid | Disaster Tides | 94 | 69 | 67 | 58 | 72 | 20 (38) | |

UA's own spread at the endgame: Dabura 143, then 104 / 103 / 100 / 93 / 80, then most arts far lower (the probe has a dozen arts under 40 a second at level 30). **Burst** (5 s from full): Dabura ~800 (600 mob) to ~1,220 (boss); Tides 370 / 540; Limitless 210 / 400, Hollow Purple 370 / 790.

## 3. Bleach, before the change

Mid = spirit level 25, stage 2. Endgame = level 50, stage 4. Ratio = composite ÷ the best UA composite at that point (Dabura 105 / 143); "2nd" = ÷ the second-best UA (75 / 104).

| Point | Path, form | 20 s | 60 s | 5 s burst | Composite | ÷ best UA | ÷ 2nd UA | Effective health (guard 57 to 60%) | Mobility |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Mid | Soul Reaper, Shikai (Zangetsu) | 57 | 39 | 315 | 48 | 0.45 | 0.63 | 29 (68) | Shunpo 8 blocks / 1 s |
| Mid | Fullbringer, Clad (pack sword) | 75 | 53 | 428 | 64 | 0.61 | 0.85 | 32 (76) | Bringer Light 9, 4 in the air, 0.5 s |
| Mid | Hollow, Adjuchas | 55 | 39 | 328 | 47 | 0.45 | 0.62 | 29 (68) | Lunge 6 / 1 s |
| Mid | Quincy, Ginrei Kojaku | 26 | 26 | 135 | 26 | 0.25 | 0.34 | 29; Blut Vene 50% (no shooting) | Hirenkyaku 10 |
| End | **Soul Reaper, Bankai and mask** | 140 | 76 | 1,124 | **108** | **0.75** | 1.04 | 39 (96) | Shunpo 12 / 1 s |
| End | Soul Reaper, Bankai only | 101 | 59 | 649 | 80 | 0.56 | 0.77 | 39 (96) | |
| End | Fullbringer, True (Cross of Scaffold) | 128 | 71 | 682 | 99 | 0.69 | 0.96 | 49 to 52 (+8 armour) | Bringer Light 12, 5 in the air |
| End | Hollow, Resurrección | 106 | 62 | 633 | 84 | 0.59 | 0.81 | 36 (+4 armour); Hierro 40% out of the form | Sonído 9 / 0.75 s |
| End | Quincy, Vollständig and Sklaverei | 68 | 52 | 577 | 60 | 0.42 | 0.58 | 39; Blut Vene 50% | flight hops, Hirenkyaku |

Bleach effective health: 20 + 0.2 × level + 4 (Conditioning) health; Bankai Mastery ×0.88, True Fullbring ×0.75 × 0.92 (× 0.95 Giant), Mantle of Light ×0.92. It is already above every UA move path (20, 44) and below only the Apex pact (74, a 3% roll); the shared guard (60%, the same rule as UA's Reinforcement) lifts every Bleach path above it. Mobility is on par or ahead (more, shorter, cheaper steps against UA's long-cooldown leaps and flight). **Neither needs a change**; the gap is damage.

**Why Bleach falls behind**, from the numbers:

1. **No maximum-health share.** Every strong UA art carries one (30 to 42% of the target's health per ultimate), so against bosses and against mobs scaled up by `Scaling` UA's damage grows and Bleach's does not (the damage audit's note). That is most of the boss-cell gap; it is a design difference and is not copied here.
2. **Technique power stops at level 10** (`TECHNIQUE_POWER_FULL_LEVEL`): Bleach techniques stay ×1.25 while UA's reach ×1.75 at level 30 (×2.41 with its nodes).
3. **Empowered strike costs twice as much in practice.** Both take 2% of the pool a swing, but a Bleach pool is 3 to 4 times larger (350 to 900 against 120 to 200) and the stage forms stop regeneration, while UA's Black Flash refunds energy. A Bleach player in Bankai cannot keep strikes on past about 20 s; a UA player keeps them on all fight.
4. **The Quincy's drawn arrow gets neither**: arrows are not swings (no strike) and not techniques (no technique power).

## 4. Proposal

Goal: the best Bleach path at the endgame within about ±10% of the best UA awakening on the composite, never above it; the other paths close behind, spread as UA's own are (best, then about 0.7). Four constants, all in the Combat lane:

- [ ] `combat/CombatStats.java` **`TECHNIQUE_POWER_FULL_LEVEL`**: `10` → **`30`**. Techniques keep growing +2.5% a level to ×1.75 at level 30, exactly UA's `Arts.power` curve (`Arts.java:185`). Every path's techniques, Kido, Cero, Licht Regen, Fullbring moves; not drawn arrows or sword blows. Levels 0 to 10 unchanged, so the early-game pass of `Balance.md` 16 stands; it reverses that section's "stopped at Shikai" choice on purpose.
- [ ] `combat/CombatStats.java` **`STRIKE_COST_SHARE`**: `0.02f` → **`0.01f`**. Empowered strike costs 1% of the pool a swing (min 3 unchanged): 3.9 at level 25, 9 at level 50, close to what UA pays against its own regeneration and refunds. Below level 15 the minimum of 3 already decides, so early play does not move. Mostly a sustain fix for the three melee paths.
- [ ] `combat/PathStats.java` **`HEILIG_DAMAGE`**: `{0f, 8.56f, 11.77f, 19.26f, 19.26f}` → **`{0f, 8.56f, 14.98f, 25.68f, 25.68f}`**. The Quincy's arrow from stage 2 (×1.27, ×1.33); stage 1 keeps the early-game value. The arrow gets no strike and no technique power, so it needs its own raise.
- [ ] `combat/PathStats.java` **`LICHT_REGEN_DAMAGE`**: `2.68f` → **`3.21f`** (×1.2). With technique power it is ×1.68 at level 30; the rest of the Quincy's lift.

Not changed, on purpose: `MASK_DAMAGE_MULTIPLIER` (1.5; at 1.75 the masked Soul Reaper overshoots Dabura, composite 1.13), the per-sword forms in `ZanpakutoSpirit` (another agent's sub-roll is editing it), `BANKAI_DAMAGE` / `SHIKAI_DAMAGE` (they only set the generic Shikai and Bankai items in `CombatItems`, not the nine swords), `Progression` pool, regeneration and upkeep (Systems lane), every `core/Balance` option, `pvpDamage` and every PvP rule.

### 4.1 Expected ratios after the change

| Point | Path, form | 20 s | 60 s | 5 s burst | Composite | ÷ best UA | ÷ 2nd UA | Before |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Mid | Soul Reaper, Shikai | 67 | 49 | 357 | 58 | 0.55 | 0.77 | 0.45 |
| Mid | Fullbringer, Clad | 90 | 67 | 472 | 78 | 0.74 | 1.04 | 0.61 |
| Mid | Hollow, Adjuchas | 66 | 50 | 368 | 58 | 0.55 | 0.78 | 0.45 |
| Mid | Quincy, Ginrei Kojaku | 38 | 36 | 195 | 37 | 0.35 | 0.49 | 0.25 |
| End | **Soul Reaper, Bankai and mask** | 192 | 85 | 1,308 | **139** | **0.97** | 1.34 | 0.75 |
| End | Soul Reaper, Bankai only | 137 | 71 | 731 | 104 | 0.73 | 1.00 | 0.56 |
| End | Fullbringer, True | 149 | 85 | 796 | 117 | 0.82 | 1.13 | 0.69 |
| End | Hollow, Resurrección | 131 | 70 | 710 | 101 | 0.70 | 0.97 | 0.59 |
| End | Quincy, Vollständig | 104 | 80 | 886 | 92 | 0.64 | 0.88 | 0.42 |

Endgame order after: Soul Reaper 0.97 (masked, 80 s of mask and Bankai from a full bar) / 0.73 unmasked, Fullbringer 0.82, Hollow 0.70, Quincy 0.64 (from 40 blocks, flying). UA's own: 1.0, 0.73, 0.72, 0.70, 0.65, 0.56. The best Bleach path sits 3% under Dabura and above every other UA awakening; the weakest sits where UA's Pact sits.

Cells that pass the best UA path, accepted and flagged for the owner:
- **Against a 600-health mob in a 20 s window** the masked Soul Reaper (192) and True Fullbringer (149) beat Dabura (152): Bleach is flat damage and UA's lead there comes from health shares that a small mob does not have. Over 60 s both stay under it (85 against 101).
- **5 s burst** of the masked Soul Reaper (1,308) is above Dabura's (800 to 1,220): a full 900 bar of strikes and Black Getsuga. Before the change it was already 1,124.

**Mid game** stays behind Dabura (0.35 to 0.74) and, except the Fullbringer, behind the second UA path too (0.49 to 0.78). The owner asked for parity with the strongest at the top; if mid game should follow, the next lever is the Shikai forms in `ZanpakutoSpirit` (after the sub-roll lands) and `CLAW_DAMAGE[2]`, not more of the four above.

### 4.2 Where a Bleach number meets a UA number at runtime

No Bleach damage, cost or health value reads a UA damage number. Checked: `compat/arsenal/ArsenalBridge`, `PackHooks`, `ScalingBridge`, `PvpBridge`, `QuestLine`.

| Seam | What crosses | Double count? |
| --- | --- | --- |
| `Scaling.addStrength` ← `Balance.pathStrength` | Bleach level and stage → UA mob buff and boss factor `g` | No damage; unchanged by the proposal |
| UA artifacts (`Stats.attributes` via `Pacts.apply`, every path) | ATK, ATK%, HP, HP%, DEF, speed; artifact melee crit; the Black Flash set quirk | Multiplies Bleach **melee** (attack attribute), as it does UA melee. Raising melee would compound with it (finding P2: Bankai's 2.0 swings). The proposal raises no melee base value; the cheaper strike is used more often, which artifacts then multiply, as for UA's Empowered Hits |
| UA `Stats.power` (TECH, Affinity, Potency, vows, fingers) | technique power | Never reaches Bleach. With five-star artifacts a UA technique user gains about ×2.2 on the base part of every technique; Bleach techniques gain nothing. That gap is **not** closed here (see 5) |
| UA Empowered Hits (`Punch.java`) | energy / Nen / pact only | Does not run for a Bleach path, so Bleach's `Stances` strike is not doubled |
| `Stances` strike, `techniquePower` | copy UA's curves **by value** (`STRIKE_BONUS_MIN/MAX`, `STANCE_FULL_LEVEL`, `TECHNIQUE_POWER_PER_LEVEL` = `Punch.java:43`, `Arts.java:185`) | No runtime read; if UA changes its curves, ours do not follow |
| UA `Pvp` | ×0.35 and a 40% cap on every player-on-player hit, ours included | The proposal raises PvP technique and arrow damage by up to ×1.4 before that; `pvpDamage` left at 1.0. The damage audit just made keystones hit opted-in PvP players |
| Shared charm and relic slots (4) | Bleach charms and UA relics | UA relics give energy, regeneration, cost and armour, no power; Bleach charms give small flat bonuses. The model wears none; a Bleach player loses nothing by taking UA relics or vice versa |

## 5. Not measured, and why

- **Nothing was played.** The coordinator ruled no game tests and no gradle task in `ModSource` this round; the UA folders were not built either.
- **Five-star artifacts** were left out of the main tables. They reach the two mods unequally (section 4.2): with them a UA technique user's base damage roughly doubles and a Bleach path gains only melee ATK%. At full artifacts UA moves ahead again by roughly 30 to 60%; closing that would need Bleach techniques to read artifact power, a cross-mod change for the owner to decide.
- **Health shares against our own bosses.** Espada and captains are 2,450 to 3,850 effective health at the endgame, more than the 2,000 boss used here, so UA's lead there is larger than the boss cells show.
- **Estimates** marked so in the UA fact sheet: Kenjaku's and Ten Shadows' summons, Chrollo's page lottery, Franklin's hit rate, Titan swing rate. Ten Shadows was not used (pathing). The Licht Regen hit share on one target is assumed at 60%.
- **One sword stands for nine**: Zangetsu (section 5 of `Balance.md` puts the others within ±12% of it). Fullbringer with Cross of Scaffold; Giant and Boots differ by a few percent.
- **No zero-damage Bleach powers were found** in this pass (the damage audit has finished and found none in Kido). On the UA side the probe shows several arts dealing nothing at some stages (Boogie Woogie, Ranta, Morel, mid Black Bird) and Shalnark's Overload one-shots any non-boss; those are UA's to look at.
- **The UA probe's regeneration** (section 1) and **Shalnark** are reported, not fixed.
