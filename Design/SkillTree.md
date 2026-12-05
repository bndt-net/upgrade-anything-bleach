# Skill tree

The spec for the Systems lane's skill tree (`java/com/bleachmod/skill/`, `java/com/bleachmod/client/skill/`). Every number below lives in one class, `skill/SkillTree.java`; this file explains them. The tree deepens what a player has earned. It never hands out a stage, a form, a mask, a path, a technique or an item: Shikai, Bankai, the Hollow Mask, Vollständig, Clad and Completed Fullbring stay earned the way `Progression.md`, `Paths.md` and `Zanpakuto.md` say.

## How it mirrors Upgrade Arsenal

The pack's other power systems (Upgrade Arsenal: cursed energy, Heavenly pact, Nen, Titan mastery) all use one kind of tree. Ours copies its rules and its look so a player who knows those trees reads ours at once:

| Upgrade Arsenal | Ours |
| --- | --- |
| Points from levels: `level + 1` (+ bonus), Titan: `level + level / 5` | `1 + spirit level + 2 per stage above the first` (section "Points") |
| Common tree of the path + one branch of the art, shown as two tabs | **Zankensoki** tab (the four arts, every path) + one tab per power path (Hollowfication, Quincy, Fullbring); the player's own path tab is open, the others show as "wrong path" |
| A node: cost in points, one prerequisite, a minimum level ("Lv N" badge), grid x / y | The same, plus **ranks** (1 to 5) at a cost per rank, and up to two prerequisites for cross-art nodes |
| Alteration groups (violet, dotted link): learning one locks the others until a reset | The same: the Kido doctrine (Hadō or Incantation) |
| Node states: learned, learnable, too few points, level, requirement, alteration taken | The same six, plus **part-learned** (has ranks, can take more) and **wrong path** |
| Pannable, zoomable canvas, header with level bar and SKILL POINTS, side panel, tooltip with cost and state | The same layout and wording ("Click a glowing node to learn it", "Not enough skill points", "Reach level N") |
| Reset: Reversal Talisman (crafted with diamonds and a Sukuna finger) or, for Titan mastery, **5 experience levels**, free in Creative | **5 experience levels**, free in Creative, with a confirm click (Titan mastery's price; the talisman needs an Upgrade Arsenal item, and bleachmod must work without it) |

Where it differs: ranks (most nodes are small ranked passives), two prerequisites for cross-art nodes, a tab per path rather than per art, a confirm step on the reset button inside the screen (Upgrade Arsenal's talisman confirms with a second click too), and Creative can open every path's tab.

## Points

`pointsEarned = 1 (on awakening) + spirit level + 2 x (stage - 1)`; a Fullbringer (no stage 4) gets the last 2 at level 40 with Completed Fullbring. 0 for a Human. A pure function of the saved `SoulData` (level, stage, path), so old saves have their points at once and nothing needs migrating.

| Spirit level, stage | Points |
| --- | --- |
| 0, stage 1 | 1 |
| 10, stage 2 | 13 |
| 20, stage 2 | 23 |
| 30, stage 3 | 35 |
| 40, stage 4 | 47 |
| 50, stage 4 (cap) | **57** |

`pointsSpent` = sum of rank x cost per rank over the table. Free = earned - spent. A save holding an id the table no longer has ignores it.

What a full tree costs (every rank, one Kido doctrine): Zankensoki 75 + own path (Hollowfication 19, Quincy 17, Fullbring 16). At the cap a Soul Reaper affords 57 of 94 (61%), a Quincy 57 of 92 (62%), a Fullbringer 57 of 91 (63%). No one maxes everything; builds differ. The Hollow path's tab (designed, not built; "Hollow (Hollow path)" below) costs 18: a Hollow would afford 57 of 93 (61%).

## Rules

- **Buying** (server-checked on every click): awakened; the node's path matches (`Progression.effectivePath`); spirit level at least the node's level; every prerequisite has at least one rank; no alteration rival learned; rank below the maximum; free points at least the cost per rank. One click = one rank.
- **Creative**: any path's tab and no level gate, but prerequisites, the alteration lock and points still apply (owner report 2026-12-05: Creative let nodes be bought out of order and drove the points negative). A Creative player who has not awakened gets the points an awakened soul of their level would have. Only the ranks are written; nothing else in survival progression changes. A counter left negative by the old rule stops buying until a reset (free in Creative).
- **Effects** apply while the node has ranks and the player is awakened on the node's path (Zankensoki: any path), or is in Creative.
- **Reset (respec)**: wipes every rank and refunds every point. Costs 5 experience levels (free in Creative); refused with "A reset costs 5 experience levels" otherwise. Two clicks: the button turns red ("Click again to confirm") for 3 seconds. `Skills.reset(player)` is the free version for other systems (giving up Bleach powers).
- **Saving**: a data attachment (`bleachmod:skills`, a map of node id to rank), saved, copied on death, synced to its owner only.

## The Zankensoki tab (every awakened path)

The four arts of the Soul Reaper's combat training. A Quincy or Fullbringer trains the same body, step and spirit: "flash step" means Shunpo, Hirenkyaku or Bringer Light; "technique" means any path's special. Columns, left to right: Hoho, Zanjutsu, Hakuda, Kido; the two cross-art nodes sit between their arts.

Columns: **N**ode (id), **R**anks, **C**ost per rank, **Lv** minimum spirit level.

### Hoho (movement), cyan

| Node | R | C | Lv | Effect | Needs |
| --- | --- | --- | --- | --- | --- |
| Light Feet `hh_swift` | 3 | 1 | 0 | +3% movement speed per rank | |
| Soft Landing `hh_landing` | 2 | 1 | 0 | +3 blocks of safe fall per rank | Light Feet |
| Efficient Step `hh_cost` | 3 | 1 | 5 | Flash steps cost 8% less per rank | Light Feet |
| Sure Footing `hh_footing` | 1 | 1 | 5 | Step up full blocks (+0.5 step height) | Soft Landing |
| Quick Step `hh_quick` | 2 | 1 | 10 | Flash-step cooldown -10% per rank | Efficient Step |
| Long Step `hh_range` | 2 | 1 | 15 | Flash steps reach 1 block farther per rank | Efficient Step |
| **Utsusemi** `hh_utsusemi` (keystone) | 1 | 3 | 30 | For 1 s after a flash step, the first attack on you strikes your afterimage and does nothing (8 s cooldown). Yoruichi's and Byakuya's cicada shell: dodge by stepping | Quick Step |

### Zanjutsu (swordsmanship), crimson

| Node | R | C | Lv | Effect | Needs |
| --- | --- | --- | --- | --- | --- |
| Kenjutsu `zj_basics` | 3 | 1 | 0 | Sword and Zanpakuto blows +2% damage per rank | |
| Zanpakuto Bond `zj_bond` | 2 | 1 | 0 | Asauchi Imprint gains +10% per rank | |
| Sweeping Arc `zj_sweep` | 2 | 1 | 5 | Sweep attacks +15% of the blow per rank | Kenjutsu |
| Technique Rhythm `zj_rhythm` | 3 | 1 | 10 | Technique cooldowns -4% per rank | Kenjutsu |
| Iaidō `zj_iaido` | 2 | 1 | 10 | Your first sword blow on a foe you have not struck for 5 s deals +8% per rank | Kenjutsu |
| Long Guard `zj_reach` | 2 | 1 | 15 | +0.25 blocks of melee reach per rank | Sweeping Arc |
| Release Control `zj_release` | 3 | 1 | 20 | Released form upkeep (Shikai, Bankai, Vollständig, Clad and Completed Fullbring) -4% per rank | Technique Rhythm |
| **Ryōte** `zj_ryote` (keystone) | 1 | 3 | 25 | With the off hand empty, every 3rd sword blow in a row on the same foe deals +25% and throws it back. Kenpachi's two-handed kendo: drop the shield | Iaidō |

### Hakuda (unarmed and body), amber

| Node | R | C | Lv | Effect | Needs |
| --- | --- | --- | --- | --- | --- |
| Body Conditioning `hk_conditioning` | 4 | 1 | 0 | +1 maximum health per rank | |
| Hardened Body `hk_iron` | 3 | 1 | 5 | +1 armour toughness per rank | Body Conditioning |
| Hakuda Strikes `hk_fist` | 3 | 1 | 0 | Bare-handed blows +1 damage per rank | Body Conditioning |
| Rooted Stance `hk_stance` | 2 | 1 | 10 | +10% knockback resistance per rank | Hardened Body |
| Hakuda Throw `hk_throw` | 2 | 1 | 10 | Melee blows knock back +0.3 per rank | Hakuda Strikes |
| Second Wind `hk_secondwind` | 1 | 2 | 15 | Falling under 30% health gives Regeneration II for 4 s (once a minute) | Rooted Stance |
| **Sōkotsu** `hk_sokotsu` (keystone) | 1 | 3 | 25 | A fully charged bare-handed blow strikes twice: a shockwave deals 40% of it again to the target and to foes within 2 blocks of it. Yoruichi's "double bone" | Hakuda Throw |

### Kido (spirit), violet

| Node | R | C | Lv | Effect | Needs |
| --- | --- | --- | --- | --- | --- |
| Spiritual Reserves `kd_pool` | 3 | 1 | 0 | +4% maximum Reiatsu per rank | |
| Reishi Breathing `kd_regen` | 3 | 1 | 5 | +4% Reiatsu regeneration per rank | Spiritual Reserves |
| Reiraku `kd_sense` | 1 | 1 | 5 | Every 5 s, Hollows within 24 blocks glow for 3 s (the spirit ribbons) | Spiritual Reserves |
| Hadō `kd_hado` (doctrine) | 3 | 1 | 10 | Techniques, Cero and arrows +4% damage per rank | Spiritual Reserves; alteration with Incantation |
| Incantation `kd_incant` (doctrine) | 3 | 1 | 10 | Techniques cost 4% less Reiatsu per rank | Reiraku; alteration with Hadō |
| Dankū `kd_danku` | 2 | 1 | 20 | Projectiles and Cero hurt you 6% less per rank (Bakudō 81) | Reishi Breathing |
| **Kaidō** `kd_kaido` (keystone) | 1 | 3 | 25 | Sneak and stand still: spend 6 Reiatsu a second to heal 1 health a second. The Fourth Division's healing Kido: trade spirit for life between fights | Reishi Breathing |

### Cross-art nodes, gold

| Node | R | C | Lv | Effect | Needs |
| --- | --- | --- | --- | --- | --- |
| **Senka** `x_senka` | 1 | 2 | 20 | A melee blow within 1 s after a flash step strikes the foe's back: +20% damage | Long Step and Long Guard |
| **Shunkō** `x_shunko` | 1 | 3 | 30 | Shunko Wraps' wind burst +30% damage and -30% cost; bare-handed blows +1 damage | Hakuda Throw and Dankū |

Shunkō strengthens the existing Shunko Wraps (`combat/Artifacts.java`) and never gates them: the wraps keep working for anyone, as `Expansion.md` 9.3 says.

## Path tabs (only the player's own path)

### Hollowfication (Soul Reaper), bone white

The Visored's inner Hollow. The mask itself stays the Horned Hollow's drop and the stage 4 unlock; these nodes only work while it is on, so most wait for level 40.

| Node | R | C | Lv | Effect | Needs |
| --- | --- | --- | --- | --- | --- |
| Hollow Instinct `hl_instinct` | 2 | 1 | 20 | Below half health, melee blows +4% damage per rank | |
| Mask Endurance `hl_endure` | 3 | 1 | 40 | Mask upkeep -4% per rank | Hollow Instinct |
| Cero Charge `hl_cero` | 3 | 1 | 40 | Cero +4% damage per rank | Hollow Instinct |
| Chōsokusaisei `hl_regen` | 2 | 1 | 40 | While masked, heal 0.4 health a second per rank (high-speed regeneration) | Mask Endurance |
| Cero Efficiency `hl_cero_cost` | 2 | 1 | 40 | Cero costs 5% less per rank | Cero Charge |
| Hollow Speed `hl_speed` | 2 | 1 | 40 | While masked, +5% movement speed per rank | Chōsokusaisei |
| Devour `hl_devour` | 2 | 1 | 40 | Killing a Hollow while masked heals 2 health per rank | Cero Efficiency |
| **Bōsō** `hl_boso` (keystone) | 1 | 3 | 40 | While masked, a killing blow leaves you at 4 health with Strength I and Regeneration II for 6 s instead (once every 5 minutes): the inner Hollow takes over | Chōsokusaisei |

### Quincy, pale blue

| Node | R | C | Lv | Effect | Needs |
| --- | --- | --- | --- | --- | --- |
| Heilig Pfeil `qc_pfeil` | 3 | 1 | 0 | Heilig Pfeil costs 10% less per rank | |
| Reishi Gathering `qc_gather` | 2 | 1 | 10 | In Hueco Mundo and Soul Society (Reishi-dense air), +5% Reiatsu regeneration per rank | Heilig Pfeil |
| Licht Regen `qc_licht` | 1 | 2 | 10 | Licht Regen looses 1 more arrow | Heilig Pfeil |
| Blut Vene `qc_vene` | 3 | 1 | 20 | Blut Vene drains 10% less per rank | Reishi Gathering |
| Blut Arterie `qc_arterie` | 2 | 1 | 20 | Arrows +4% damage per rank | Licht Regen |
| Seele Schneider `qc_seele` | 2 | 1 | 20 | Seele Schneider blows +6% damage per rank | Blut Arterie |
| **Ransōtengai** `qc_ransotengai` (keystone) | 1 | 3 | 30 | Reishi threads move your body: you shrug off Slowness (spiritual pressure included), and below 25% health you take no knockback | Blut Vene |

### Fullbring, green

| Node | R | C | Lv | Effect | Needs |
| --- | --- | --- | --- | --- | --- |
| Soul of Matter `fb_matter` | 2 | 1 | 0 | +10% block breaking speed per rank | |
| Bringer Light `fb_bringer` | 2 | 1 | 5 | +1 Bringer Light in the air per rank | Soul of Matter |
| Bringer Blast `fb_blast` | 3 | 1 | 5 | Fullbring waves and Soul Pull +4% damage per rank | Soul of Matter |
| Clad Armour `fb_clad` | 2 | 1 | 10 | While in Clad or Completed Fullbring, +1 armour per rank | Bringer Light |
| Fullbring Focus `fb_focus` | 2 | 1 | 15 | While in a Fullbring form, melee blows +2% damage per rank | Bringer Blast |
| Soul Pull Reach `fb_reach` | 2 | 1 | 15 | Soul Pull reaches 2 blocks farther per rank | Fullbring Focus |
| **Dirty Boots** `fb_boots` (keystone) | 1 | 3 | 30 | Melee blows +2% damage for each health point you lost in the last 10 s (at most +16%). Jackie Tristan's Fullbring: the more beaten, the harder she kicks | Clad Armour |

### Hollow (Hollow path), Cero red

Designed 2026-12-04 with the path (`Paths.md`, "Hollow (Arrancar)"); not built. A fifth tab for `SoulData.PATH_HOLLOW`. The branch needs its own enum name, since `SkillBranch.HOLLOW` is the Hollowfication tab above: `ARRANCAR` is proposed, with ids `ar_*`. Like every tab it only deepens what the stages gave: no node hands out a technique.

| Node | R | C | Lv | Effect | Needs |
| --- | --- | --- | --- | --- | --- |
| Devourer `ar_devour` | 2 | 1 | 0 | Devouring gives back 25% more Reiatsu and health per rank | |
| High-Speed Regeneration `ar_regen` | 2 | 1 | 5 | After 5 s without taking damage, heal 0.3 health a second per rank | Devourer |
| Cero Control `ar_cero` | 3 | 1 | 10 | Cero and Gran Rey Cero +4% damage per rank | Devourer |
| Cero Efficiency `ar_cero_cost` | 2 | 1 | 10 | Cero and Gran Rey Cero cost 5% less Reiatsu per rank | Cero Control |
| **Gonzui** `ar_gonzui` (keystone) | 1 | 3 | 25 | For 8 s after devouring, claw, Sealed Blade and Rend blows deal +10% and Cero and Bala cost 20% less. The Hollow's soul suction: a fresh meal makes the next one easier | Cero Control |
| Bala `ar_bala` | 2 | 1 | 30 | Bala costs 5% less per rank | Cero Efficiency |
| Hierro `ar_hierro` | 2 | 1 | 30 | Hierro drains 10% less per rank | High-Speed Regeneration |
| Descorrer `ar_descorrer` | 1 | 1 | 30 | Descorrer's cooldown is halved (90 s) | High-Speed Regeneration |
| Gran Rey Cero `ar_granrey` | 1 | 1 | 40 | Gran Rey Cero's blood price is 2 health less (2 instead of 4) | Cero Efficiency |

18 points for every rank. `SkillStat.CERO_DAMAGE` and `CERO_COST` already exist and serve the two Cero nodes. New stats needed: devour gain, Bala cost, Hierro drain, Descorrer cooldown, blood price. Two shared nodes must learn about the path: Release Control (`zj_release`) also cuts Resurrección's upkeep, and the sword nodes (Kenjutsu, Sweeping Arc, Iaidō, Long Guard, Ryōte) count claw and Sealed Blade blows as sword blows, so an empty main hand is not "bare-handed" for a Hollow (Hakuda Strikes, Sōkotsu and Shunkō's fist bonus do not apply).

## Balance (Balance.md envelope: about +25% sustained damage, +30% effective health, +30% Reiatsu economy from the tree alone)

Worked for a player who puts everything into one axis; PvP is scaled and capped separately by `core/Balance` and the pack.

- **Sword damage**: Kenjutsu 1.06 x Ryōte 1.083 (every 3rd blow +25%) x Iaidō ~1.015 (openers) x Senka ~1.03 (one blow in five after a step) x Hollow Instinct ~1.03 (a third of the time under half health) = **1.24**. The mask's +50% is the stage 4 reward, not the tree's.
- **Techniques** (Reiatsu-limited, `Balance.md` section 6): Hadō doctrine 1.12 damage x 1.12 regeneration = **1.25**; Incantation doctrine 1.12 / 0.88 = **1.27**. When cooldown-bound rather than Reiatsu-bound: Rhythm 1 / 0.88 x Hadō 1.12 = 1.27. Cero: 1.12 x 1.12 = 1.25. Arrows: Hadō 1.12 x Arterie 1.08 x Licht Regen ~1.04 = 1.26. Fullbring waves 1.12 x 1.12 = 1.25. The two doctrines are exclusive so damage and economy never stack fully.
- **Bare hands**: +4 (Strikes and Shunkō) and Sōkotsu x1.4 make a fist about as strong as a sealed sword, still below Shikai and Bankai.
- **Effective health**: +4 health (13% of 30 at level 50), +3 toughness (~3%), Dankū (-12% from ranged, ~5% overall), Second Wind and Chōsokusaisei (~5%), Bōsō and Utsusemi (situational) = about **+28%**.
- **Reiatsu economy**: pool 1.12 x regeneration 1.12 = 1.25 at rest; Bankai and mask time 1.12 / 0.88 = **+27%**; Reishi Gathering adds 10% regeneration in two dimensions only.
- **Movement**: +9% speed, flash steps up to 2 blocks farther, 24% cheaper and 20% faster; no flight, no new movement mode.
- **Hollow path (designed, not built)**: claws and Sealed Blade take the sword line, with Gonzui in Hollow Instinct's place (+10% for 8 s after a meal, about a third of the time: ~1.03) = 1.24. Cero: Cero Control 1.12 x Hadō 1.12 = 1.25. Bala and Cero economy: 1 / (0.90 x 0.88) = 1.26 with Incantation. Health: High-Speed Regeneration only works out of a fight and Devourer only after a kill, so both sit in the "situational" share. Hierro's drain -20% is the same size as Blut Vene's node gives per two ranks.

## Where things live

| What | Where |
| --- | --- |
| Node table, numbers, points curve, reset price | `skill/SkillTree.java` |
| Player ranks (attachment), payloads, server validation, `Skills.bonus` / `reset` / `pointsEarned` / `pointsSpent` / `onFlashStep` | `skill/` |
| Attribute nodes and the effects the tree itself runs (melee, keystones, ticks) | `skill/SkillEffects.java` |
| Numbers that belong to other lanes (Reiatsu, costs, cooldowns, technique damage, flash-step range, mask, Cero, Imprint, Quincy and Fullbring) | read through `Skills.bonus(player, SkillStat)` at the call sites listed in the lane's report; until those lines are wired, those nodes save their ranks but change nothing |
| Screen, key, inventory button | `client/skill/` |
| Icons | `ModSource/tools/textures/skill_icons.py` -> `textures/gui/skill/`; layout preview `ModSource/tools/preview/skill_tree.png` |
| Text | `ModSource/tools/lang/skilltree.json` |

Opening: the "Skill Tree" key (unbound by default, category "Bleach: Soul Reaper"), or the **Skills** button at the left edge of the survival and Creative inventories (under Upgrade Arsenal's Guide and Quests buttons when that mod is present). `SkillScreens.open()` is the public entry point for other screens.
