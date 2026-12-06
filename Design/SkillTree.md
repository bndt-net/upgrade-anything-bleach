# Skill tree

The spec for the Systems lane's skill tree (`java/com/bleachmod/skill/`, `java/com/bleachmod/client/skill/`). Every number below lives in one class, `skill/SkillTree.java`; this file explains them. The tree deepens what a player has earned. It never hands out a stage, a form, a mask, a path, a technique or an item: Shikai, Bankai, the Hollow Mask, Vollständig, Clad and Completed Fullbring stay earned the way `Progression.md`, `Paths.md` and `Zanpakuto.md` say.

## How it mirrors Upgrade Arsenal

The pack's other power systems (Upgrade Arsenal: cursed energy, Heavenly pact, Nen, Titan mastery) all use one kind of tree. Ours copies its rules and its look so a player who knows those trees reads ours at once:

| Upgrade Arsenal | Ours |
| --- | --- |
| Points from levels: `level + 1` (+ bonus), Titan: `level + level / 5` | `1 + spirit level + 2 per stage above the first` (section "Points") |
| Common tree of the path + one branch of the art, shown as two tabs | **Common Tree** tab (the four arts, every path) + one tab per power path (Soul Reaper, Quincy, Fullbring, Hollow); the player's own path tab is open, the others show as "wrong path" |
| A node: cost in points, one prerequisite, a minimum level ("Lv N" badge), grid x / y | The same, plus **ranks** (1 to 5) at a cost per rank, and on the Soul Reaper tab a **minimum stage** ("Bankai" badge) |
| Alteration groups (violet, dotted link): learning one locks the others until a reset | The same: the Kido doctrine (Hadō or Incantation) |
| Node states: learned, learnable, too few points, level, requirement, alteration taken | The same six (a stage gate shows as the level state, with the stage's name), plus **part-learned** (has ranks, can take more) and **wrong path** |
| Pannable, zoomable canvas, header with level bar and SKILL POINTS, side panel, tooltip with cost and state | The same layout and wording ("Click a glowing node to learn it", "Not enough skill points", "Reach level N") |
| Reset: Reversal Talisman (crafted with diamonds and a Sukuna finger) or, for Titan mastery, **5 experience levels**, free in Creative | **5 experience levels**, free in Creative, with a confirm click (Titan mastery's price; the talisman needs an Upgrade Arsenal item, and bleachmod must work without it) |

Where it differs: ranks (most nodes are small ranked passives), stage gates on the Soul Reaper tab, a tab per path rather than per art, a confirm step on the reset button inside the screen (Upgrade Arsenal's talisman confirms with a second click too), and Creative can open every path's tab.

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

Bonus points come on top of the cap: `pointsEarned` adds `SoulData.bonusSkillPoints`, +1 for each Upgrade Arsenal Awakening Insight (dropped in Domains and by its bosses) a Bleach player uses (`Progression.md`, "Spirit XP and levels").

`pointsSpent` = sum of rank x cost per rank over the table. Free = earned - spent. A save holding an id the table no longer has ignores it.

What a full tree costs (every rank, one Kido doctrine): Common Tree 73 + own path (Soul Reaper 56: Asauchi 12, Shikai 14, Bankai 13, Visored 17; Quincy 38: Heilig Bogen 12, Blut 14, Vollständig 12; Fullbringer 37: Soul of Matter 12, Clad 13, Completed 12; Hollow 36: Hollow 9, Adjuchas 10, Arrancar 8, Resurrección 9). At the cap a Soul Reaper affords 57 of 129 (44%), a Quincy 57 of 111 (51%), a Fullbringer 57 of 110 (52%), a Hollow 57 of 109 (52%). No one maxes everything; builds differ. Every path tab has 16 nodes (the Soul Reaper's without Visored), as many as the median Upgrade Arsenal tree, and most of the late sections count only in one release, so the bigger tabs are wider choice rather than more power (2026-12-05: the points rule was kept).

## Rules

- **Buying** (server-checked on every click): awakened; the node's path matches (`Progression.effectivePath`); stage at least the node's stage (`Lock.STAGE`, "Needs the Bankai stage"); spirit level at least the node's level; every prerequisite has at least one rank; no alteration rival learned; rank below the maximum; free points at least the cost per rank. One click = one rank.
- **Creative**: any path's tab, every section (the Visored one included) and no level or stage gate, but prerequisites, the alteration lock and points still apply (owner report 2026-12-05: Creative let nodes be bought out of order and drove the points negative). A Creative player who has not awakened gets the points an awakened soul of their level would have. Only the ranks are written; nothing else in survival progression changes. A counter left negative by the old rule stops buying until a reset (free in Creative).
- **Effects** apply while the node has ranks and the player is awakened on the node's path (Common Tree: any path), or is in Creative.
- **Reset (respec)**: wipes every rank and refunds every point. Costs 5 experience levels (free in Creative); refused with "A reset costs 5 experience levels" otherwise. Two clicks: the button turns red ("Click again to confirm") for 3 seconds. `Skills.reset(player)` is the free version for other systems (giving up Bleach powers).
- **Saving**: a data attachment (`bleachmod:skills`, a map of node id to rank), saved, copied on death, synced to its owner only.
- **Old saves** (`Skills.repair`, on every login): ranks are kept unless they could not be bought today. A node is refunded (its ranks wiped, the points free again) if a prerequisite has no rank, or, outside Creative, if its branch is not open to the player's path, the player is not awakened, or the player is below its stage. The player is told "N points returned". Repeats until nothing changes, so a chain falls together. A node id the table no longer has (Devour `hl_devour`) is ignored, which refunds it too, since points spent are counted from the table.

  What the 2026-12-05 redesign refunds: Devour (removed); Visored nodes below stage 4 (the old Hollow Instinct was buyable at level 20); Danku without Reiraku and Kaido without Danku (new prerequisites); Jinzen (`zj_bond`) on any path but Soul Reaper. Kept: everything else, including Senka and Shunko (same ids, their new single prerequisite was one of their two old ones), Steady Release, and Jinzen for a Soul Reaper.

## The Common Tree tab (every awakened path)

The four arts of the Soul Reaper's combat training (Zankensoki). A Quincy, Fullbringer or Hollow trains the same body, step and spirit: "flash step" means Shunpo, Hirenkyaku, Bringer Light or Sonido; "technique" means any path's special. Four columns, left to right Hoho, Zanjutsu, Hakuda, Kido, each read top to bottom from basic to master; every node has one prerequisite in its own column. Hoho and Kido sit one row lower than the two middle arts so the four seals form an arc under the root.

Columns: **N**ode (id), **R**anks, **C**ost per rank, **Lv** minimum spirit level.

### Hoho (movement), cyan

| Node | R | C | Lv | Effect | Needs |
| --- | --- | --- | --- | --- | --- |
| Swift Feet `hh_swift` | 3 | 1 | 0 | +3% movement speed per rank | |
| Soft Landing `hh_landing` | 2 | 1 | 0 | +3 blocks of safe fall per rank | Swift Feet |
| Light Step `hh_cost` | 3 | 1 | 5 | Flash steps cost 8% less Reiatsu per rank | Swift Feet |
| Sure Footing `hh_footing` | 1 | 1 | 5 | Step up full blocks (+0.5 step height) | Soft Landing |
| Quick Recovery `hh_quick` | 2 | 1 | 10 | Flash steps recharge 10% faster per rank | Light Step |
| Long Stride `hh_range` | 2 | 1 | 15 | Flash steps reach 1 block farther per rank | Light Step |
| **Senka** `x_senka` (keystone) | 1 | 2 | 20 | For 1 s after a flash step, your next melee blow strikes the foe's back: +20% | Long Stride |
| **Utsusemi** `hh_utsusemi` (keystone) | 1 | 3 | 30 | For 1 s after a flash step, the first blow on you strikes your afterimage and does nothing (8 s cooldown) | Quick Recovery |

### Zanjutsu (swordsmanship), crimson

| Node | R | C | Lv | Effect | Needs |
| --- | --- | --- | --- | --- | --- |
| Sword Basics `zj_basics` | 3 | 1 | 0 | Sword blows +2% damage per rank | |
| Wide Cut `zj_sweep` | 2 | 1 | 5 | Sweep attacks carry +15% of the blow per rank | Sword Basics |
| Battle Rhythm `zj_rhythm` | 3 | 1 | 10 | Technique cooldowns (Zanpakuto, Kido and every path's specials) -4% per rank | Sword Basics |
| Iaido `zj_iaido` | 2 | 1 | 10 | The first sword blow on a foe you have not struck for 5 s deals +8% per rank | Sword Basics |
| Long Reach `zj_reach` | 2 | 1 | 15 | +0.25 blocks of melee reach per rank | Wide Cut |
| Steady Release `zj_release` | 3 | 1 | 20 | Released form upkeep (Shikai, Bankai, Vollstandig, Fullbring forms, Resurreccion) -4% per rank | Battle Rhythm |
| **Ryote** `zj_ryote` (keystone) | 1 | 3 | 25 | With the off hand empty, every 3rd sword blow in a row on the same foe deals +25% and throws it back. Kenpachi's two-handed kendo | Iaido |

### Hakuda (unarmed and body), amber

| Node | R | C | Lv | Effect | Needs |
| --- | --- | --- | --- | --- | --- |
| Conditioning `hk_conditioning` | 4 | 1 | 0 | +1 maximum health per rank | |
| Iron Body `hk_iron` | 3 | 1 | 5 | +1 armour toughness per rank | Conditioning |
| Hard Fists `hk_fist` | 3 | 1 | 0 | Bare-handed blows +1 damage per rank | Conditioning |
| Rooted Stance `hk_stance` | 2 | 1 | 10 | +10% knockback resistance per rank | Iron Body |
| Throw `hk_throw` | 2 | 1 | 10 | Melee blows knock back +0.3 per rank | Hard Fists |
| Second Wind `hk_secondwind` | 1 | 2 | 15 | Dropping under 30% health gives Regeneration II for 4 s (once a minute) | Rooted Stance |
| **Sokotsu** `hk_sokotsu` (keystone) | 1 | 3 | 25 | A fully charged bare-handed blow echoes for 40% of its damage on the target and foes within 2 blocks. Yoruichi's "double bone" | Throw |
| **Shunko** `x_shunko` (keystone) | 1 | 3 | 30 | +1 bare-handed damage; Shunko Wraps' wind burst +30% damage and -30% cost. Hakuda wrapped in Kido | Throw |

Shunko strengthens the existing Shunko Wraps (`combat/Artifacts.java`) and never gates them: the wraps keep working for anyone, as `Expansion.md` 9.3 says.

### Kido (spirit), violet

| Node | R | C | Lv | Effect | Needs |
| --- | --- | --- | --- | --- | --- |
| Deep Reserves `kd_pool` | 3 | 1 | 0 | +4% maximum Reiatsu per rank | |
| Spirit Flow `kd_regen` | 3 | 1 | 5 | +4% Reiatsu regeneration per rank | Deep Reserves |
| Reiraku `kd_sense` | 1 | 1 | 5 | Every 5 s, Hollows within 24 blocks glow for 3 s (the spirit ribbons) | Deep Reserves |
| Kansho `kd_hado` (doctrine) | 3 | 1 | 10 | Full incantation: techniques, Cero and arrows +4% damage per rank | Deep Reserves; alteration with Eishohaki |
| Eishohaki `kd_incant` (doctrine) | 3 | 1 | 10 | Incantation abandonment: techniques cost 4% less Reiatsu per rank | Deep Reserves; alteration with Kansho |
| Danku `kd_danku` | 2 | 1 | 20 | Bakudo #81: projectiles and Cero hurt you 6% less per rank | Reiraku |
| **Kaido** `kd_kaido` (keystone) | 1 | 3 | 25 | Sneak and stand still: turn 6 Reiatsu a second into 1 health a second. The Fourth Division's healing Kido | Danku |

The doctrine names follow the anime: speaking the full incantation (kansho) makes a spell stronger, skipping it (eishohaki) makes it quicker and cheaper.

## Path tabs (only the player's own path)

### Soul Reaper branch

The sword's road, in three sections that follow the Soul Reaper's progression, each under its own seal and each from a basic node down to a keystone: **Asauchi** (stage 1), **Shikai** (Shikai stage), **Bankai** (Bankai stage). From the Visored stage on a fourth section, **Visored**, appears beside them. A section waiting for its stage shows its nodes with a stage badge ("Shikai") and "Needs the Shikai stage" until the player gets there. 16 nodes and 39 points without Visored (owner request 2026-12-05: "the same amount of nodes as the other UA and Bleach skill trees"; Upgrade Arsenal's 42 technique and Nen trees have 9 to 28 nodes, median 16; the largest other Bleach path tab, Hollow, has 9).

**More choice, not more power.** Most Shikai and Bankai nodes count only in their own release (`Node.inRelease`, checked in `Skills.bonus`), and the Asauchi blade nodes only while sealed, so a player never has more than one section's sword numbers at once.

Columns: **R**anks, **C**ost per rank, **Gate** (stage and minimum spirit level).

#### Asauchi (stage 1), steel grey

The nameless sword: meditation, the bond that grows it, and the sealed blade (an Asauchi or a sealed Zanpakuto, anything in `bleachmod:zanpakuto` while not released).

| Node | R | C | Gate | Effect | Needs |
| --- | --- | --- | --- | --- | --- |
| Jinzen `zj_bond` | 2 | 1 | | Sneak and stand still with your sword in hand, sealed: draw 0.5 Reiatsu a second per rank from it | |
| Asauchi Bond `as_bond` | 3 | 1 | | The Asauchi's Imprint grows 10% faster per rank (`IMPRINT_GAIN`, read by `Imprint`) | Jinzen |
| Sealed Edge `as_edge` | 2 | 1 | | Blows with the sealed sword +3% per rank (sealed only) | Jinzen |
| Light Blade `as_swift` | 2 | 1 | Lv 5 | +4% attack speed per rank with the sealed sword in hand (sealed only) | Sealed Edge |
| **Inner World** `as_spirit` (keystone) | 1 | 3 | Lv 8 | Dropping under 25% health with your sword in hand, its spirit holds you up: Resistance I for 5 s, once every 90 s | Light Blade |

Jinzen keeps the old id `zj_bond` so ranks bought as "Zanpakuto Bond" stay; its Imprint share moved to Asauchi Bond. It stops while masked, in Bankai, or while suppressed by Sekkiseki. The combat lane's Jinzen ritual (hold use) is separate and unchanged.

#### Shikai (Shikai stage), sky blue

| Node | R | C | Gate | Effect | Needs |
| --- | --- | --- | --- | --- | --- |
| Shikai Mastery `zp_shikai` | 3 | 1 | Shikai | While released (Shikai or Bankai), melee blows +2% per rank | |
| Shikai Control `sk_upkeep` | 2 | 1 | Shikai | Shikai drains 4% less Reiatsu per rank (`RELEASE_UPKEEP`, in Shikai only) | Shikai Mastery |
| Shikai Technique `sk_tech` | 2 | 1 | Shikai | Techniques used in Shikai +3% damage per rank (`TECHNIQUE_DAMAGE`, in Shikai only) | Shikai Mastery |
| Released Shunpo `sk_shunpo` | 2 | 1 | Shikai, Lv 15 | In Shikai, flash steps cost 10% less per rank (`FLASH_COST`, in Shikai only) | Shikai Control |
| Shikai Economy `sk_cost` | 2 | 1 | Shikai, Lv 15 | Techniques used in Shikai cost 4% less per rank (`TECHNIQUE_COST`, in Shikai only) | Shikai Technique |
| **Call the Name** `sk_name` (keystone) | 1 | 3 | Shikai, Lv 20 | For 6 s after you release your sword (to Shikai or Bankai), melee blows +15% | Shikai Economy |

#### Bankai (Bankai stage), pale gold

| Node | R | C | Gate | Effect | Needs |
| --- | --- | --- | --- | --- | --- |
| Bankai Mastery `zp_bankai` | 3 | 1 | Bankai | While in Bankai, you take 4% less damage per rank | |
| Bankai Endurance `bk_upkeep` | 3 | 1 | Bankai | Bankai drains 4% less Reiatsu per rank (`RELEASE_UPKEEP`, in Bankai only) | Bankai Mastery |
| Bankai Technique `bk_tech` | 2 | 1 | Bankai | Techniques used in Bankai +3% damage per rank (`TECHNIQUE_DAMAGE`, in Bankai only) | Bankai Mastery |
| Bankai Speed `bk_speed` | 2 | 1 | Bankai, Lv 35 | +5% movement speed per rank while in Bankai | Bankai Endurance |
| **Bankai Burst** `zp_burst` (keystone) | 1 | 3 | Bankai, Lv 35 | Releasing Bankai bursts with spiritual pressure: foes within 5 blocks take 8 damage and are thrown back, once every 30 s | Bankai Technique |

Every number above is in `SkillTree` (`JINZEN_STILL`, `SPIRIT_*`, `NAME_*`, `BANKAI_BURST_*` and the node table). Every hook named above is one the combat lane already reads (`Imprint.java`, `CombatEvents.java`, `Techniques.java`, `Abilities.java`, `Progression.java`); the rest run in `SkillEffects`. Not built for want of a hook: release cost and release speed, and a Shikai technique's charge time (combat reads no skill stat there).

#### Visored (hidden until the Visored stage), bone white

The inner Hollow. A plain Soul Reaper never sees this section: it appears beside the three sword sections once the player reaches stage 4 (the Horned Hollow's mask), under its own "Visored" seal, and the side panel lists it as a separate discipline. The mask itself stays the stage 4 reward; these nodes only deepen it.

| Node | R | C | Gate | Effect | Needs |
| --- | --- | --- | --- | --- | --- |
| Mask Endurance `hl_endure` | 3 | 1 | Visored | The mask drains 4% less Reiatsu per rank | |
| High-Speed Regeneration `hl_regen` | 2 | 1 | Visored | While masked, heal 0.4 health a second per rank | Mask Endurance |
| Cero Focus `hl_cero` | 3 | 1 | Visored | Cero +4% damage per rank | Mask Endurance |
| Hollow Speed `hl_speed` | 2 | 1 | Visored | While masked, +5% movement speed per rank | High-Speed Regeneration |
| Hollow Instinct `hl_instinct` | 2 | 1 | Visored | Below half health, melee blows +4% per rank | Mask Endurance |
| Quick Cero `hl_cero_cost` | 2 | 1 | Visored | Cero costs 5% less Reiatsu per rank | Cero Focus |
| **Boso** `hl_boso` (keystone) | 1 | 3 | Visored | While masked, a killing blow leaves you at 4 health with Strength and Regeneration II for 6 s instead (once every 5 minutes): the inner Hollow takes over | Hollow Instinct |

Why a hidden section and not the Hollow path: the Visored is a Soul Reaper who took in a Hollow (Shinji, Ichigo), so its powers belong on the Soul Reaper's tab, but only after the event that gives them. The Hollow path (Arrancar tab) is a Hollow becoming Soul-Reaper-like, the opposite direction, and has its own Cero nodes. Devour was dropped from the Visored: eating Hollows is the Hollow path's (`ar_devour`).

### The other path tabs: same shape as the Soul Reaper's

Owner request 2026-12-05: "make the other awakenings in Reiatsu have a similar amount of nodes in the skill tree". Each path tab now has 16 nodes in sections that follow the path's own road (`Paths.md`), each under its own seal (`SkillBranch`), each from a basic node down to a keystone, each waiting for its stage. A section waiting for its stage badges its nodes with the path's own stage name ("Ginrei Kojaku", "Clad Fullbring", "Adjuchas"; `Skills.stageKey`). As on the Soul Reaper's tab, the late sections are mostly tied to the path's second release (`.in(2)`: Vollständig, Completed or True Fullbring, Resurrección) or to Clad (`.in(1)`), so the bigger tab is choice, not power. Old ids keep their names and ranks; a rank whose node moved under a new prerequisite or a later stage is refunded on login (`Skills.repair`).

Keystones that fire on entering the second release (Sklaverei, True Fullbring, Release Roar) share one 60 s cooldown and are run by `SkillEffects.releaseWatch`, the same watcher as Bankai Burst.

### Quincy (12 + 14 + 12 = 38 points)

#### Heilig Bogen (stage 1), pale blue

| Node | R | C | Gate | Effect | Needs |
| --- | --- | --- | --- | --- | --- |
| Light Arrows `qc_pfeil` | 3 | 1 | | Arrow techniques cost 10% less per rank (`ARROW_COST`) | |
| Reishi Gathering `qc_gather` | 2 | 1 | Lv 10 | In Hueco Mundo and Soul Society, +5% Reiatsu regeneration per rank | Light Arrows |
| Licht Regen `qc_licht` | 1 | 2 | Ginrei Kojaku, Lv 10 | Licht Regen looses 1 more arrow | Light Arrows |
| Hirenkyaku `qb_hiren` | 2 | 1 | Lv 10 | Hirenkyaku costs 8% less per rank (`FLASH_COST`) | Reishi Gathering |
| **Ginrei Kojaku** `qb_kojaku` (keystone) | 1 | 3 | Ginrei Kojaku, Lv 15 | Every 5th Heilig Pfeil in a row on the same foe deals +10% (Uryū's bow: a stream of arrows on one target) | Licht Regen |

#### Blut (Ginrei Kojaku stage), blood red

| Node | R | C | Gate | Effect | Needs |
| --- | --- | --- | --- | --- | --- |
| Blut Vene `qc_vene` | 3 | 1 | Ginrei Kojaku, Lv 20 | Blut Vene drains 10% less per rank | |
| Blut Veins `bl_veins` | 2 | 1 | Ginrei Kojaku, Lv 20 | +1 maximum health per rank | Blut Vene |
| Blut Arterie `qc_arterie` | 2 | 1 | Ginrei Kojaku, Lv 20 | Arrows +4% damage per rank | Blut Vene |
| Rooted Blood `bl_anchor` | 2 | 1 | Ginrei Kojaku, Lv 25 | +10% knockback resistance per rank | Blut Veins |
| Seele Schneider Edge `qc_seele` | 2 | 1 | Ginrei Kojaku, Lv 20 | Seele Schneider blows +6% damage per rank | Blut Arterie |
| **Ransōtengai** `qc_ransotengai` (keystone) | 1 | 3 | Ginrei Kojaku, Lv 30 | Reishi threads move your body: you shrug off Slowness, and below 25% health you take no knockback | Blut Vene |

#### Vollständig (Vollständig stage), halo white

| Node | R | C | Gate | Effect | Needs |
| --- | --- | --- | --- | --- | --- |
| Halo `vs_halo` | 3 | 1 | Vollständig, Lv 30 | In Vollständig, the form drains 4% less per rank (`RELEASE_UPKEEP`) | |
| Reishi Absorption `vs_absorb` | 2 | 1 | Vollständig, Lv 30 | In Vollständig, techniques cost 4% less per rank | Halo |
| Wings of Light `vs_wings` | 2 | 1 | Vollständig, Lv 30 | In Vollständig, +5% movement speed per rank | Halo |
| Mantle of Light `vs_mantle` | 2 | 1 | Vollständig, Lv 35 | In Vollständig, take 4% less damage per rank | Reishi Absorption |
| **Sklaverei** `vs_sklaverei` (keystone) | 1 | 3 | Letzt Stil, Lv 40 | Entering Vollständig tears the Reishi from foes within 6 blocks: 4 damage each and 5 Reiatsu back for each (at most 30), once every 60 s | Mantle of Light |

### Fullbringer (12 + 13 + 12 = 37 points)

#### Soul of Matter (stage 1), green

| Node | R | C | Gate | Effect | Needs |
| --- | --- | --- | --- | --- | --- |
| Soul of Matter `fb_matter` | 2 | 1 | | +10% block breaking speed per rank | |
| Bringer Light `fb_bringer` | 2 | 1 | Lv 5 | +1 Bringer Light in the air per rank | Soul of Matter |
| Fullbring Force `fb_blast` | 3 | 1 | Lv 5 | Fullbring attacks +4% damage per rank | Soul of Matter |
| Long Pull `fb_reach` | 2 | 1 | Lv 15 | Soul Pull reaches 2 blocks farther per rank | Fullbring Force |
| **Fragment Hunter** `fs_hunt` (keystone) | 1 | 3 | Lv 8 | Killing a Hollow gives back 8 Reiatsu (Fullbringers draw on the Hollow power in their own souls) | Bringer Light |

#### Clad Fullbring (Clad stage), lime

| Node | R | C | Gate | Effect | Needs |
| --- | --- | --- | --- | --- | --- |
| Clad Form `fb_clad` | 2 | 1 | Clad, Lv 10 | While released, +1 armour per rank | |
| Steady Clad `fc_upkeep` | 2 | 1 | Clad, Lv 10 | In Clad, the form drains 5% less per rank | Clad Form |
| Focused Form `fb_focus` | 2 | 1 | Clad, Lv 15 | While released, melee blows +2% per rank | Clad Form |
| Fighting Rhythm `fc_rhythm` | 2 | 1 | Clad, Lv 15 | In Clad, techniques recover 5% faster per rank | Steady Clad |
| Own Fullbring `fk_own` | 2 | 1 | Clad, Lv 20 | While released, each rank adds what your own Fullbring is about: Scaffold +0.25 reach, Giant +1 armour toughness, Boots +4% speed (`FullbringKind`) | Focused Form |
| **Grit** `fb_boots` (keystone) | 1 | 3 | Clad, Lv 30 | Melee blows +2% for each health point lost in the last 10 s (at most +16%). Jackie Tristan's Dirty Boots: the more beaten, the harder she kicks | Clad Form |

#### Completed Fullbring (Completed stage), teal

| Node | R | C | Gate | Effect | Needs |
| --- | --- | --- | --- | --- | --- |
| Completed Will `fp_upkeep` | 3 | 1 | Completed, Lv 30 | In the Completed form, the form drains 4% less per rank | |
| Bound Reishi `fp_cost` | 2 | 1 | Completed, Lv 30 | In the Completed form, techniques cost 4% less per rank | Completed Will |
| Light Step `fp_speed` | 2 | 1 | Completed, Lv 30 | In the Completed form, +5% movement speed per rank | Completed Will |
| Hardened Form `fp_guard` | 2 | 1 | Completed, Lv 35 | In the Completed form, take 4% less damage per rank | Bound Reishi |
| **True Fullbring** `fp_true` (keystone) | 1 | 3 | True Fullbring, Lv 40 | Entering the Completed form heals 4 health and gives Absorption for 10 s, once every 60 s | Hardened Form |

### Hollow (9 + 10 + 8 + 9 = 36 points)

Built as `SkillBranch.BEAST`, `ADJUCHAS`, `ARRANCAR`, `RESURRECCION` (ids `ar_*` kept), the fifth tab, for `SoulData.PATH_HOLLOW`. `SkillBranch.HOLLOW` is the Visored section, not this. No node hands out a technique. The sword nodes of the Common Tree count claw and Sealed Blade blows as sword blows (`Hollow.meleeIsSword`).

#### Hollow (stage 1), Cero red

| Node | R | C | Gate | Effect | Needs |
| --- | --- | --- | --- | --- | --- |
| Devourer `ar_devour` | 2 | 1 | | Devouring gives back 25% more Reiatsu and health per rank | |
| High-Speed Regeneration `ar_regen` | 2 | 1 | Lv 5 | After 5 s without taking damage, heal 0.3 health a second per rank | Devourer |
| Beast Lunge `hb_lunge` | 2 | 1 | Lv 5 | Sonído costs 10% less per rank (`FLASH_COST`) | Devourer |
| **Gonzui** `ar_gonzui` (keystone) | 1 | 3 | Lv 25 | For 8 s after devouring, claw, Sealed Blade and Rend blows +10% and Cero and Bala cost 20% less | Devourer |

#### Adjuchas (Adjuchas stage), bone brown

| Node | R | C | Gate | Effect | Needs |
| --- | --- | --- | --- | --- | --- |
| Cero Control `ar_cero` | 3 | 1 | Adjuchas, Lv 10 | Cero and Gran Rey Cero +4% damage per rank | |
| Cero Efficiency `ar_cero_cost` | 2 | 1 | Adjuchas, Lv 10 | Cero and Gran Rey Cero cost 5% less per rank | Cero Control |
| Thick Hide `ha_hide` | 2 | 1 | Adjuchas, Lv 15 | +1 maximum health per rank | Cero Control |
| **Ravenous** `ha_ravenous` (keystone) | 1 | 3 | Adjuchas, Lv 20 | Killing a Hollow while under half health heals 4 health (an Adjuchas must keep eating Hollows) | Cero Control |

#### Arrancar (Arrancar stage), white

| Node | R | C | Gate | Effect | Needs |
| --- | --- | --- | --- | --- | --- |
| Hierro `ar_hierro` | 2 | 1 | Arrancar, Lv 30 | Hierro drains 10% less per rank | |
| Bala `ar_bala` | 2 | 1 | Arrancar, Lv 30 | Bala costs 5% less per rank | Hierro |
| Descorrer `ar_descorrer` | 1 | 1 | Arrancar, Lv 30 | Descorrer's cooldown is halved (90 s) | Hierro |
| **Pesquisa** `ar_pesquisa` (keystone) | 1 | 3 | Arrancar, Lv 35 | Every 5 s, foes within 32 blocks glow for 3 s (the Arrancar's sensing of spiritual pressure) | Hierro |

#### Resurrección (Resurrección stage), violet

| Node | R | C | Gate | Effect | Needs |
| --- | --- | --- | --- | --- | --- |
| Gran Rey Cero `ar_granrey` | 1 | 1 | Resurrección, Lv 40 | Gran Rey Cero's blood price is 2 health less (2 instead of 4) | |
| Unchained Form `hr_upkeep` | 3 | 1 | Resurrección, Lv 40 | In Resurrección, the form drains 4% less per rank | Gran Rey Cero |
| Released Speed `hr_speed` | 2 | 1 | Resurrección, Lv 40 | In Resurrección, +5% movement speed per rank | Gran Rey Cero |
| **Release Roar** `hr_roar` (keystone) | 1 | 3 | Resurrección, Lv 40 | Releasing Resurrección roars: foes within 6 blocks take 6 damage and are slowed (Slowness II) for 3 s, once every 60 s | Gran Rey Cero |

Moved on 2026-12-05, refunded on login if they no longer fit: Licht Regen and the Blut section now wait for Ginrei Kojaku; Clad Form and Focused Form for Clad; Bala now needs Hierro, Hierro and Descorrer wait for the Arrancar stage, Gran Rey Cero for Resurrección; Cero Control for Adjuchas.

Not built for want of a hook (combat would have to add it): a Blut Vene, Hierro or Sklaverei "active" check readable from outside `combat/` (they are package-private), a cost hook on entering a release (Vollständig, Completed, Resurrección), and a damage hook for non-projectile Fullbring and Hollow moves other than `FULLBRING_DAMAGE` and `CERO_DAMAGE`.

## Balance (Balance.md envelope: about +25% sustained damage, +30% effective health, +30% Reiatsu economy from the tree alone)

Worked for a player who puts everything into one axis; PvP is scaled and capped separately by `core/Balance` and the pack.

- **Sword damage**: Sword Basics 1.06 x Ryote 1.083 (every 3rd blow +25%) x Iaido ~1.015 (openers) x Senka ~1.03 (one blow in five after a step) = **1.20** for every path. A Soul Reaper adds either Sealed Edge x1.06 (sealed only) or Shikai Mastery x1.06 (released only), never both, and Call the Name (+15% for 6 s after a release, about x1.02 over a fight): **1.29** released. A Visored can add Hollow Instinct ~1.03 (a third of the time under half health), about 1.33 at stage 4; flag for the Combat Designer's balance pass if that proves too much. The mask's +50% is the stage 4 reward, not the tree's.
- **Techniques** (Reiatsu-limited, `Balance.md` section 6): Hadō doctrine 1.12 damage x 1.12 regeneration = **1.25**; Incantation doctrine 1.12 / 0.88 = **1.27**. When cooldown-bound rather than Reiatsu-bound: Rhythm 1 / 0.88 x Hadō 1.12 = 1.27. Cero: 1.12 x 1.12 = 1.25. Arrows: Hadō 1.12 x Arterie 1.08 x Licht Regen ~1.04 = 1.26. Fullbring waves 1.12 x 1.12 = 1.25. The two doctrines are exclusive so damage and economy never stack fully. The Soul Reaper's Shikai Technique and Bankai Technique (+6% each) count only in their own release, so with Kansho a released technique is 1.12 x 1.06 = **1.19**; Shikai Economy (-8%) only in Shikai.
- **Bare hands**: +4 (Strikes and Shunkō) and Sōkotsu x1.4 make a fist about as strong as a sealed sword, still below Shikai and Bankai.
- **Effective health**: +4 health (13% of 30 at level 50), +3 toughness (~3%), Danku (-12% from ranged, ~5% overall), Second Wind and High-Speed Regeneration (~5%), Boso, Utsusemi and Inner World (situational) = about **+28%**. In Bankai only, Bankai Mastery takes 12% off every hit (+14% effective health for the length of a Bankai).
- **Reiatsu economy**: pool 1.12 x regeneration 1.12 = 1.25 at rest; release and mask time: Steady Release 0.88 x Shikai Control 0.92 = 0.81 in Shikai (**+23%**), x Bankai Endurance 0.88 = 0.77 in Bankai (**+29%**); Reishi Gathering adds 10% regeneration in two dimensions only. Jinzen adds 1 Reiatsu a second only while sneaking still and sealed, so it refills between fights and never in one.
- **Movement**: +9% speed, flash steps up to 2 blocks farther, 24% cheaper and 20% faster; no flight, no new movement mode. Bankai Speed adds +10% in Bankai only.
- **Hollow path**: claws and Sealed Blade take the sword line, with Gonzui in Hollow Instinct's place (+10% for 8 s after a meal, about a third of the time: ~1.03) = 1.24. Cero: Cero Control 1.12 x Hadō 1.12 = 1.25. Bala and Cero economy: 1 / (0.90 x 0.88) = 1.26 with Incantation. Health: High-Speed Regeneration only works out of a fight and Devourer only after a kill, so both sit in the "situational" share. Hierro's drain -20% is the same size as Blut Vene's node gives per two ranks.
- **Path tabs, 2026-12-05 expansion**: the one new always-on damage node is Ginrei Kojaku. Quincy arrows: Ginrei Kojaku (+10% on every 5th Heilig Pfeil on one foe, Licht Regen's arrows included) adds about x1.02 to the old line, Hadō 1.12 x Arterie 1.08 x Licht Regen ~1.04 x Kojaku ~1.02 = **1.28**, level with the released Soul Reaper's 1.29 (it was +20% in the first draft, 1.31, cut to stay inside the envelope). Fullbring waves stay **1.25**; Own Fullbring is a utility per form (reach, toughness or speed). Hollow claws stay **1.24**. Reiatsu: each path's second release gets the Soul Reaper's Bankai numbers, upkeep 0.88 (x Steady Release 0.88 = 0.77, **+29%**), techniques -8% in that form only; Clad gets Shikai's (-10% upkeep, -10% cooldown in Clad only). Effective health: +2 health (Blut Veins, Thick Hide; Fullbringer none, Clad armour instead) and -8% damage taken in the second release only (Mantle of Light, Hardened Form), the same size as Bankai Mastery's two ranks; with the Common Tree's +28% that is about **+30%** in the form, inside the envelope. Speed +10% in the second release only, as Bankai Speed. The release keystones (Sklaverei, True Fullbring, Release Roar) fire once a minute at most.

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
