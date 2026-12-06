# Progression, Zanpakuto and items

The spec for the Combat lane. Numbers here are the starting values; keep them as named constants.

## The ladder

| Stage | How you get there | What you gain |
| --- | --- | --- |
| Human | start | Cannot see, hear or touch Hollows (or Plus souls) until latent Reiatsu reaches 5 (spirit sense); from then on can see and fight them with ordinary weapons. See `Expansion.md` section 2 |
| Soul Reaper | use an **Asauchi** for the first time (it binds to you) | Reiatsu bar, spirit levels, Shunpo |
| (own Zanpakuto) | the Asauchi's **Imprint** reaches 25 (server option `asauchiImprintToAwaken`) | The Asauchi becomes your sealed Zanpakuto |
| Shikai | spirit level 10 + 60 seconds of **Jinzen** with the sealed Zanpakuto | Your sword's Shikai form and its special (see `Zanpakuto.md`) |
| Bankai | spirit level 30 + kill a Vasto Lorde (or use a **Tenshintai**, level 33) | Your sword's Bankai form and its stronger special |
| Visored | spirit level 40 + kill the Horned Hollow | Hollow Mask mode, Cero |

Stage rules and levels exist in `progression/Progression.java` and `Stage.java` (levels 10 / 30 / 40 for stages 2 / 3 / 4; the maximum spirit level is 50). A player keeps one sword at a time (see "One sword" below).

### Spirit XP and levels

Numbers live in `Progression.java` (and `HollowKind.xpScale`); `Balance.md` section 10 explains them.

| Thing | Value |
| --- | --- |
| XP to go from level L to L+1 | `20 + 10 L + 4 L²` (level 10 at 1,790 total, 20 at 12,180, 30 at 39,170, 40 at 90,760, 50 at 174,950) |
| XP for a Hollow kill by class (Hollow / Gillian / Adjuchas / Vasto Lorde) | 25 / 100 / 250 / 1500, times a per-kind scale: Grand Fisher, Hooleer and Runuganga 3, Evolving Gillian 1.5, Horned Hollow 2 |
| Any other hostile mob, of any mod or vanilla (`PackKillXp`, by base max health) | under 40: 10; 40+: 25; 120+: 100; 300+: 250; 800+: 750. Bleach's own enemies pay their own reward; passive animals pay nothing. A Hollow-path player eats the soul for 0.75 x this (`HollowSoul`, `Paths.md` Souls) |
| First kill of a kind | a further 3 times the normal XP (see `HollowRoster.md`, first encounters) |
| Multipliers | Hueco Mundo kills 1.25 (hunting ground); Quincy and Soul Reaper kills of Hollows +25% (`PathStats.QUINCY_HOLLOW_XP_BONUS`, `SOUL_REAPER_HOLLOW_XP_BONUS`); Hell Butterfly in a charm slot 1.1. The Dangai gives no XP multiplier (its reward is Jinzen) |
| Reiatsu pool | 100 + 10 per level, +100 at Bankai, +100 at Visored, plus rank bonus (+10 at rank 2, +20 at rank 3, +40 at rank 4 and above, `Factions.md`) |
| Reiatsu regeneration | 1.5 per second + 0.15 per level, times rank (x1.15 at Captain, x1.25 at Captain-Commander) and gear; none while in Bankai or masked |
| Level bonuses | +0.1 attack damage and +0.2 health per level |
| Bonus skill points | `SoulData.bonusSkillPoints` (saved, synced, 0 for old saves): +1 per Upgrade Arsenal Awakening Insight (Domains, its bosses) used on the Bleach path, through `AwakenPaths.skillPoints` and `Progression.addBonusSkillPoints`. Added on top of the level formula in `SkillTree.md` "Points"; kept through death, a change of path and a skill-tree reset; only `/bleach reset` clears it (`/bleach skills bonus <n>` sets it) |

## What can and cannot be crafted

Discipline 10: **no crafting for earned things.** Asauchi, Zanpakuto, Hollow Mask, Hell Butterfly, Garganta Shard and boss drops are never craftable. (Boss drops are never the *result* of a recipe; they may be an ingredient.)

| Never craftable (earned) | Where it comes from |
| --- | --- |
| Asauchi | Three sources: **loot** (quest reward "Something in the Dark", shrines, Academy Dojo, Hooden), a **worn-out sword awakening** (an ordinary sword that breaks may return as an Asauchi, see below), and the **Great Forge** (a Bankai-stage player strikes an Asauchi billet, `Expansion.md` 12.2). Never a plain crafting recipe |
| Zanpakuto (all nine spirits, all forms) | Only by growing an Asauchi and releasing it |
| Name Slip, Converter Core, Substitute Badge | Structure loot; quest reward |
| Hollow Mask | Dropped by the Horned Hollow |
| Hell Butterfly | Quest reward ("A Blade of Your Own") |
| Garganta Shard | Dropped by Gillian class and above; rare drop from ordinary Hollows; quest reward |
| Tempering Stone, Tenshintai | Soul Society loot; quest rewards |
| Hollow Fragment, Menos Shard, Adjuchas Fang, Vasto Core, Reishi Crystal | Hollow drops |
| Mask trophies and relics | First kill of each Hollow kind and small drop chances; see `HollowRoster.md` |

| Craftable | Recipe idea |
| --- | --- |
| Shihakusho (kosode, hakama, waraji) | black wool + white wool / string + wheat |
| Spirit Thread | 4 Reishi Crystal + string |
| Senkaimon gate parts, Spirit Lantern, Shoji Door, Spirit Paper | see `Dimensions.md` |
| Reishi Dust, Soul Candy, Kikanshinki | see `Zanpakuto.md` |
| Soul Reaper's Handbook (quest book) | book + bone (also given on first join) |

## One sword and the Ritual of Surrender

A player has **one Zanpakuto at a time**: the inventory (hotbar, main, off hand, charm slots, cursor) never holds more than one Asauchi-or-Zanpakuto. A second one stays where it is with "Your soul already answers to a blade." (`combat/OneSword.java`). The only way to change swords is the **Ritual of Surrender**, at the **Shrine of Surrender**: lay the sealed sword on the Altar of Surrender and kneel (sneak) on the mat in front of it for 10 seconds (or kneel on a Reforging Pool holding the sword and hold use for 10 seconds). The sword dissolves, its Imprint, Soul Affinity and Shikai and Bankai flags are lost, spirit level and stage are kept, and the player receives a blank Asauchi; a new Zanpakuto is rolled for it, never the spirit given up (`Zanpakuto.md`, "Which sword"). It costs all current Reiatsu and gives Weakness for 5 minutes (`combat/Surrender.java`, `combat/SurrenderShrine.java`, `CombatStats.SURRENDER_*` and `SHRINE_*`).

### The three sources of an Asauchi

1. **Loot and quests**: shrines, the Academy Dojo, the Hooden disc, the quest reward. Chest loot comes from Bleach structures only, never from vanilla or Upgrade Arsenal chests (`Structures.md`, Rules).
2. **A worn-out sword awakening** (`combat/Bond.java`): any ordinary sword keeps a Bond count (+1 per kill, +3 per Hollow kill, +1 per 20 hits). When it breaks in the hands of someone with awakened spirit sense and no Asauchi or Zanpakuto, there is a Bond / 4 percent chance (at most 90%) that it returns as an Asauchi starting at Imprint min(300, Bond / 2). Tooltip hint at Bond 150.
3. **The Great Forge**: a player who has reached Bankai strikes a billet (`Expansion.md` 12.2). As built, the billet is `spirit_steel_block` + 2 `condensed_reishi` (8 Reishi Crystal each) + Tempering Stone + Vasto Core; nine strikes, white heat, quench in the Reforging Pool. Result: Masterwork Asauchi at Imprint 250, sound at 100, otherwise 4 ingots back.

## Asauchi → Zanpakuto (Imprint)

The Asauchi is a blank sword. It stores an **Imprint** value (0 to 25 by default; the server option `asauchiImprintToAwaken` in `bleachmod-balance.toml` sets the total, 10 to 100000) and its owner. Only the owner's actions grow it. A bar on the item tooltip shows progress.

| Source | Imprint |
| --- | --- |
| Hit a hostile mob with it | +1 (at most 6 hits count per target) |
| Kill a hostile mob with it | +3 |
| Kill a Hollow with it (Hollow / Gillian / Adjuchas / Vasto Lorde) | +15 / +60 / +150 / +400 |
| Carry it on your hotbar | +1 per minute |

Ways to speed it up:

| Accelerator | Kind | Effect |
| --- | --- | --- |
| **Jinzen** | ritual | Sneak and hold use with the sword while standing still. +1 Imprint per second, costs 5 Reiatsu per second. In the Dangai: Jinzen counts 3 times, and each second also gives 5 + level / 2 spirit XP. |
| **Konso** | ritual | Use the sword's hilt on a Plus (a wandering soul). Sends it on: +25 Imprint, +10 spirit XP (nothing in Soul Society: the soul has already crossed over). |
| **Reishi Crystal** | item | Use while holding the Asauchi in the other hand: +50 Imprint. Consumed. |
| **Spirit Thread** | item | Use: 5 minutes of Resonance, which doubles all Imprint gains. Consumed. |
| **Tempering Stone** | item | Use while holding the Asauchi: +400 Imprint. Consumed. On a grown Zanpakuto: +300 spirit XP instead. |

At 1000 the Asauchi turns into the owner's sealed Zanpakuto, keeping its enchantments. Which of the nine swords it becomes was rolled when the player became a Soul Reaper (the Zanpakuto roll, by rarity weight, shown as a short spin): see "Which sword" in `Zanpakuto.md`. The Soul Affinity tallies no longer decide it. Jinzen keeps working on the sealed sword: 60 seconds in total sets the Jinzen flag needed for Shikai.

## Forms and abilities

Keys are rebindable (category "Bleach: Soul Reaper", `client/hud/AbilityKeys.java`); all work only for an awakened player of any path.

| Key (default) | Ability | Needs | Cost |
| --- | --- | --- | --- |
| Z | Release: sealed → Shikai → Bankai → sealed. Swaps the held sword between its three forms. | stage reached | 10 to release Shikai, 40 for Bankai |
| X | Special: the sword's own technique (Zangetsu: Getsuga Tensho). Cero while masked. | Shikai or mask | per sword, see `Zanpakuto.md`; Cero 30 |
| X on set II | Second technique on swords that have one. Only a Soul Reaper has a second set; a tap of Sneak switches it (`Paths.md`, "Keys by role") | Shikai | per sword |
| C | Hollow Mask on/off (Blut Vene for a Quincy) | Visored + mask in inventory | mask drains 6 per second |
| V | Shunpo: flash step about 8 blocks the way you look (12 in Bankai). Hirenkyaku for a Quincy, Bringer Light for a Fullbringer | Soul Reaper | 10, doubled when not on the ground; cooldown 1 s |
| Sneak + C | Charm screen (`client/charm/CharmClient.java`) | any | none |

| Form | Attack damage | Attack speed | Notes |
| --- | --- | --- | --- |
| Asauchi | 5 | 1.6 | |
| Sealed Zanpakuto | 7 | 1.6 | |
| Zangetsu (Shikai) | 10 | 1.2 | drains 0.5 Reiatsu per second |
| Tensa Zangetsu (Bankai) | 13 | 2.0 | +30% move speed, drains 4 per second |
| Hollow Mask | +50% damage dealt | | mask breaks when Reiatsu runs out |

Regeneration stops while in Bankai or masked (the drain is the net rate). Running out of Reiatsu drops every form (already handled in `Progression.onPlayerTick`); the held sword must follow the `release` value.

**Tenshintai**: use at spirit level 33 or higher to earn the Bankai flag without a Vasto Lorde kill. Costs all Reiatsu and applies Weakness and Slowness for 5 minutes.

### Creative mode

Owner request (2026-12-03): in Creative any of the nine Zanpakuto, in any form, from the creative tab or anywhere else, answers to anyone. Release cycles all three forms whatever the owner, stage, level, flags or path; special and Sneak + special fire that sword's techniques; Shunpo works; the held form's passives apply; abilities cost Reiatsu as always if the player has a Reiatsu bar (see the next paragraph); the mask key ignores the Visored stage. A player who is not a Soul Reaper (Human, Quincy, Fullbringer) gets the Soul Reaper keys while holding a Zanpakuto; a Quincy or Fullbringer keeps their own keys otherwise. The rule lives in one place, `combat/Unbound.java`. It never writes stage, level, flags, Imprint, ownership or XP, and quest triggers fire only for what the player has also earned. A non-Soul Reaper's release is kept in memory, not in `SoulData`. Out of Creative, an unearned release or mask drops to sealed on the next tick. A sword nobody owns says so in its tooltip when seen in Creative.

The same rule for every path: in Creative the held item picks the key set, whatever the player's path: a Zanpakuto gives the Soul Reaper's keys; a Quincy Cross, Reishi bow or Seele Schneider gives the Quincy's; the Fullbring Focus gives the Fullbringer's; the Bound Mask or the Sealed Blade (`bound_mask`, `arrancar_zanpakuto`) gives the Hollow's, once that path is built (`Paths.md`, "Hollow (Arrancar)"). Every stage, level and awakening gate is open; cooldowns and holding the right item stay. **Reiatsu in Creative** (owner report 2026-12-05, "when the bar runs out I'm still able to use my abilities and my Resurrección stays released"): a Creative player whose soul is awakened has a Reiatsu bar and pays from it like anyone: an ability they cannot pay for does not happen, forms drain it, and an empty bar ends every form (Shikai, Bankai, mask, Vollständig, Fullbring, Resurrección, Hierro, Blut Vene, borrowed ones included). Only a Creative player with no awakened soul, who has no bar, pays nothing (`Unbound.free`). A player borrowing another path's forms keeps them only in memory: they end when the item leaves the hand or Creative ends. Leaving Creative also drops any form of the player's own path that their stage has not earned. Creative use never awards XP, Imprint, flags, stage or quest progress unless the player could have done it outside Creative. Skill-tree nodes can be bought on every tab for free in Creative.

## Items the Combat lane registers

`asauchi`, `zanpakuto_sealed`, `zangetsu`, `tensa_zangetsu`, `hollow_mask`, `shihakusho_kosode`, `shihakusho_hakama`, `shihakusho_waraji`, `reishi_crystal`, `spirit_thread`, `tempering_stone`, `tenshintai`, `hollow_fragment`, `menos_shard`, `adjuchas_fang`, `vasto_core`, and projectile display items `getsuga_tensho`, `getsuga_tensho_black`, `cero`, `cero_green`, `cero_black`, `acid_spit`, `leech_bomb` (not in the creative tab).

The other eight swords, their items and the small items `name_slip`, `soul_candy`, `substitute_badge`, `kikanshinki` and `reishi_dust` are listed in `Zanpakuto.md`.

## Spiritual pressure

Every spirit being has a **pressure rating**. A big gap between two beings is felt by the weaker one. Hook: `SpiritPressure.rating(entity)`, `SpiritPressure.suppressed(player)`.

| Being | Rating |
| --- | --- |
| Player | spirit level + 5 per stage reached + form in use (Shikai +10, Bankai +25, Hollow Mask +15); 0 while not awakened |
| Vanilla hostile mob | 3 (bosses: 30) |
| Hollow / Gillian / Adjuchas / Vasto Lorde | 8 / 22 / 36 / 52 (Horned Hollow 60) |
| Other mobs | the number in `Factions.md` |

Effects, checked once a second within 8 blocks (12 for a being in a released form):

| Gap (stronger minus weaker) | Effect on the weaker one |
| --- | --- |
| 15 to 29 (band 1) | Slowness I |
| 30 to 49 (band 2) | Slowness I and Weakness I |
| 50 or more (band 3) | Slowness II, Weakness II; a weaker **mob** that is not a boss will not start a fight (it loses its target unless hit first); a weaker **player** also hears a heartbeat and sees "The air is too heavy to breathe" |
| 70 or more | as band 3, and a weaker non-boss mob also flees (`FLEE_GAP`) |

Bands {15, 30, 50} and `FLEE_GAP` 70 are `Balance.md` section 10 (finding 9), as `core/SpiritPressure.java` has them. Hollows and Arrancar take the slowness and weakness but never lose their target and never flee.

Rules:

- Players only press on other players when the server has PvP on, never on players in the same team, never on a player who has not awakened, and at band 1 (Slowness I) at most (`Balance.md` decision 2).
- Sneaking reins your pressure in: your rating counts as 0 for pressing on others (you still feel theirs). This is how you walk through a village without everything fleeing.
- Bosses (boss bar mobs, captains, Espada) are never slowed or weakened by pressure; they only press.
- The Reiatsu HUD shows a small pressure icon when you are being pressed, with one to three bars.

### Sekkiseki

Within 4 blocks of a `sekkiseki` block a player is **suppressed**: no release (forms drop), no specials, no Shunpo or its path equivalents, no Reiatsu regeneration, and their pressure rating is 0. Mobs' ranged spirit attacks (Cero and the like) cannot be fired from inside the range. Used for the walls of Seireitei and for prison cells.

## Paths and ranks

`SoulData.path` says what kind of spirit user a player is: Soul Reaper (bind an Asauchi), Quincy or Fullbringer (see `Paths.md`). A player has one path; `/bleach reset` clears it. Every path change, in play or by command (`/bleach path`, `reset`, `stage 0`), goes through `Progression.changePath`: the old path's items (`PathKit`: bound Asauchi and Zanpakuto, Quincy Cross and Reishi bow, Fullbring Focus, Bound Mask and Sealed Blade) are taken from the inventory and charm slots, release and mask end, the skill tree is wiped and refunded, and the new path starts at stage 1 with a full pool and its starter item (owner report 2026-12-05). Every form (release, mask, Vollständig, Fullbring) ends on death. `SoulData.rank` is the Gotei 13 rank (see `Factions.md`). Stages 1 to 4 mean the same step of power on every path; only their names and gear differ. A fourth path, the Hollow (`SoulData.PATH_HOLLOW = 4`: Hollow, Adjuchas, Arrancar, Resurrección), is designed in `Paths.md` and not built yet.

## One ability path in the pack

The pack's main mod, Upgrade Arsenal, gives each player one awakened power: Cursed Energy, Heaven's Pact or Nen. Spiritual pressure (Soul Reaper, Quincy and Fullbringer together) is a fourth power of the same kind, and a player holds only one of the four.

- **With the patched Upgrade Arsenal** (`Pack/upgradearsenal/`, `AwakenPaths`): its Awaken screen (the path key, K) offers a "Reiatsu" card next to its three. Choosing it wakes the player's Reiatsu at once (`Progression.awaken`, owner request 2026-12-04): a full pool, the Reiatsu bar, spirit XP and levels, and a chat line, a sound and an aura burst mark the moment. The card does not change spirit sense (owner rule 2026-12-04): Hollows notice this player, and the player sees them, no sooner than a Human, that is at latent Reiatsu 5, which carrying an Asauchi, a Quincy Cross or a Memento fills at once; a Soul Reaper, Quincy or Fullbringer is always noticed (`SpiritPressure.senseRating`). From then on Upgrade Arsenal refuses its own paths with a message naming Reiatsu. A player who picked the card before it did this is awakened at their next login.
- **The role is rolled** (owner's ruling of 2026-12-04; `compat/arsenal/RoleRoll.java`, one table of roles, odds and starters). Picking the Reiatsu card also rolls the player's role by weight, the way Upgrade Arsenal rolls a technique, and plays its reveal (the names flicker and land on the role).

  | Role | Weight in use now (three roles) | Proposed weight with the Hollow (four roles) | Starter, given at once |
  | --- | --- | --- | --- |
  | Soul Reaper | 45 | 35 | an Asauchi bound to the player, Imprint 0 |
  | Fullbringer | 30 | 25 | a Fullbring Focus (the 8 Hollow Fragments are not asked for) |
  | Quincy | 25 | 20 | a Quincy Cross |
  | Hollow | not rollable until the path is built | 20 | nothing: a Hollow is born with its mask (owner ruling 2026-12-05; the Encroachment is skipped) |

  - A role's share is its weight over the sum of the weights. The three weights in use stay as they are until the Hollow path exists; the four-role weights are a proposal that keeps the first three close to their present proportion.
  - With the first roll the player also gets one Upgrade Arsenal Fate Die, when the patched jar has the reroll hook.
  - **The Fate Die rerolls the role.** Never the same role again; the others keep their weights among themselves. The old role's items are taken (bound swords; the Focus; the Cross; for a Hollow a drawn Sealed Blade, any retired Bound Mask and the Devoured points), and `Progression.forsake` clears stage, release, mask, rank and the skill tree (points refunded). Spirit level and XP are kept. The new role starts at stage 1 with a full pool and its starter.
  - A player who picked the card before the roll existed (not awakened, or awake with no discipline) is rolled at their next login. An older patched jar still rolls, shows the result in chat only, and its Fate Die does not reroll.
  - **A Soul Reaper's sword is rolled next** (owner's ruling of 2026-12-05; `combat/SpiritRoll.java`): once the role's reel has landed, a second, smaller spin on the same reel names the Zanpakuto the Asauchi will become, by rarity weight. Weights, rules and the migration of existing players: `Zanpakuto.md`, "Which sword". A Fate Die that takes the player off the Soul Reaper path forgets the sword; landing on Soul Reaper later rolls it again.
  - **This is pack-only, and there it departs from discipline 10** ("no crafting for earned things", which also means an Asauchi, a Cross and a Focus are earned): by the owner's ruling of 2026-12-04 the pack hands the role and its first item out by chance. The standalone mod is unchanged: with no Upgrade Arsenal there is no card and no roll, and a role is still earned by an Asauchi, a Quincy Cross, a Memento or the Broken Chain.
- **Awakened, no discipline yet** (`SoulData.isUndecided()`: stage 1, no path, `FLAG_UNDECIDED`): since the role roll above, the card no longer leaves anyone in this state; it remains for `/bleach path undecided` and as the rule for what such a player can do. Before the roll: the card hands out nothing (rule 10). An Asauchi, a Quincy Cross or a Memento is still earned, and binding one decides Soul Reaper, Quincy or Fullbringer, with no refusal and no second awakening; Reiatsu, level and XP carry over. Until then the player has no path's abilities (the ability keys only say so; no Shunpo, release, mask, bow or Fullbring), no rank (a rank earned as a Human waits for a Soul Reaper), no stage above 1 and no "become a Soul Reaper" quest step. Items that only need Reiatsu work as for any awakened player. A save from before paths existed (stage 1 or more, no path, no flag) is still a Soul Reaper.
- **Skill tree**: only an awakened player has one. Before that the tree's key and Upgrade Arsenal's K say "Awaken your Reiatsu first", the inventory button is not there, and the server refuses every purchase and reset (Creative included). Once awakened, K opens the Bleach skill tree (`AwakenPaths.opener`, looked up by name; an Upgrade Arsenal without it keeps showing its card), as it opens Upgrade Arsenal's tree for its own powers. With no discipline yet the Common Tree (Hoho, Zanjutsu, Hakuda, Kido) can be learned; the Soul Reaper, Quincy, Fullbringer and Hollow tabs open with their path, and the Soul Reaper tab's Visored section only at the Visored stage (`Design/SkillTree.md`).
- **Spirit XP from the pack's enemies** (`compat/arsenal/PackKillXp.java`, pack audit 2026-12-04): Upgrade Arsenal pays its players renown for every monster (max(2, unscaled health / 3), bosses x3), so a Reiatsu player is paid spirit XP for any hostile mob of any mod or vanilla (not only `upgradearsenal`), by its base max health: under 40 pays 10, from 40 a common Hollow's 25, from 120 a Gillian's 100, from 300 an Adjuchas's 250, from 800 half a Vasto Lorde's (750). Standalone, vanilla and other mods' mobs are paid the same way.
- **Earning it first**: a player with no power who binds an Asauchi, a Quincy Cross or a Memento awakens on that discipline as always, and the Reiatsu path is recorded in Upgrade Arsenal (`AwakenPaths.claim`).
- **Switching in**: a player holding Cursed Energy, a pact or Nen who binds an Asauchi, a Quincy Cross or a Memento is refused with a warning. Using the item again within 10 seconds wipes the Upgrade Arsenal path (skill points refunded, the same wipe as its switch items) and the awakening goes on. (A refused Asauchi is already bound to the player; using it again inside the window is the confirm.)
- **Switching out**: Upgrade Arsenal's switch items (Cursed Womb, Hunter's Awakening, Wing at Heavens Arena), used twice, call `Progression.forsake`: path none (and no longer undecided), stage Human, release 0, mask off, rank 0, Reiatsu 0, skill tree wiped. Spirit level and XP are kept (as `/bleach path none` does) and give nothing while Human. Every sword bound to the player in their inventory becomes what the Ritual of Surrender leaves: a blank Asauchi bound to them, Imprint 0, Shikai and Bankai flags cleared. A bound blade never awakens its owner or gives a discipline, so coming back takes a new unbound Asauchi or the Quincy or Fullbring route.
- **With a stock Upgrade Arsenal** (1.4.1 or 1.5.0 without the patch): one direction only. A player with an Upgrade Arsenal path cannot awaken here; there is no switching and no card.
- **Creative mode** is never asked. **Players who already hold both** (worlds from before this rule) keep both: nothing is wiped on login. **Without Upgrade Arsenal** there is no gate and no card: awakening is by Asauchi, Quincy Cross or Memento, and nobody is ever undecided (outside `/bleach path undecided`, a test command).
