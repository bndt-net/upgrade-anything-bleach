# Quests and the quest book

The spec for the Quest lane. The quest system in Upgrade Arsenal (`References/UpgradeAnything/ua-50-source`, files `Quests.java`, `QuestData.java`, `QuestNet.java`, `ClientQuestsScreen.java`, `ClientQuestsHud.java`, `ClientQuestsToast.java`) is the model for how it should feel. Rebuild it under `com.bleachmod.quest`; do not depend on that mod.

## The book

- Item: **Soul Reaper's Handbook** (`soul_handbook`). Given once on first join; craftable (book + bone) if lost.
- Using it opens the quest screen: chapters down the left, the selected chapter's quests in the middle, and the selected quest's story text, objectives with progress, and rewards on the right. A **Claim** button appears when a quest is complete.
- A small toast shows when a quest completes. An optional tracker on the HUD shows the pinned quest's objective.

## How it works

- Quest definitions live in one table in code: id, chapter, prerequisites, objectives, rewards.
- Progress is saved per player, kept through death, and synced only to that player.
- Other lanes report events with `Quests.trigger(player, type, target, amount)`. The quest system never reaches into other lanes.
- Rewards are given on the server when the player presses Claim. If the inventory is full the items drop at their feet.

| Trigger type | `target` | Fired by |
| --- | --- | --- |
| `KILL_HOLLOW` | the Hollow's id, e.g. `gillian` | Entity lane, on a Hollow's death by a player |
| `KILL_TIER` | `1` to `4` | Entity lane, same moment |
| `STAGE` | stage number | Quest lane itself, by watching `SoulData` |
| `LEVEL` | (none; amount = level) | Quest lane itself |
| `ENTER_DIMENSION` | `soul_society` or `hueco_mundo` | Quest lane itself, on dimension change |
| `IMPRINT_COMPLETE` | (none) | Combat lane, when an Asauchi becomes a Zanpakuto |
| `KONSO` | (none) | Combat lane, per Plus sent on |
| `JINZEN_SECOND` | (none) | Combat lane, per second of Jinzen |
| `ABILITY` | `shunpo`, `cero`, `mask`, `shikai_special`, `bankai_special`, or a technique id from `Zanpakuto.md` | Combat lane, per successful use |
| `OPEN_GATE` | `senkaimon` or `garganta` | World lane, when a portal is opened |
| `LATENT` | (none; amount = latent Reiatsu, 10 once awakened) | Quest lane itself |
| `PATH` | path number (`SoulData.PATH_*`) | Quest lane itself |
| `HAVE_ITEM` | item spec (below) | Quest lane itself: inventory, armour, off hand, cursor and charm slots |
| `CHARM` | item spec | Quest lane itself: charm slots only |
| `RIDE` | entity id path, e.g. `bawabawa` | Quest lane itself |
| `TRADE` | merchant entity id path, e.g. `urahara`, `exile_*` | Creature (`TraderEntity.notifyTrade`), once per completed trade |
| `VISIT` | structure id path, e.g. `proving_pit` | Quest lane itself, while standing in one of its pieces |

Other targets that fire today: `KILL_HOLLOW` `first_<kind>` (Creature, first kill of a kind), `proving_pit_<1-5>` (Creature, tier cleared), `privaron_*`, `espada_*` and captain ids; `ABILITY` `summon`, `summon_<offering item path>`, `forge`, `forge_kindled` (Great Forge heart used on a whole forge), `forge_asauchi` (smith finishes an Asauchi billet), `kon` (mod soul pill used as Kon), `mask_mastery` (each extra mask second earned), `sword_awakened`, `survived_tide`, `shunko`, `ginto_<heizen|gritz|wolke|sprenger>` and every technique id; `ENTER_DIMENSION` `dangai` (World); `OPEN_GATE` `las_noches_vault` (Structure, vault seal opened).

A target ending in `*` matches by prefix. The quest lane's own checks run once a second, only for open objectives, and progress never falls (an objective keeps the most it ever measured, so a set of items need not be held at once).

**Item specs:** `path` (an item; count = how many), `#tag` (a `bleachmod` item tag; count = how many different items), `*` (any item), each optionally with `@component>=n` or `@component.field>=n` (an integer data component, or an integer field of one, read through its codec). Examples: `#hollow_masks`, `#zanpakuto@forged.temper>=3`, `*@forge_quality>=2`, `asauchi@forge_imprint_bonus>=1`. Every id is checked at server start and missing ones are logged.

Each quest has an icon item. A quest may grant a **title** (lang `quest.bleachmod.<id>.honour`), shown beside the book's header once complete; Proving Pit tier V is the only one.

## Rewards (raised 2026-12-04)

Every quest is worth claiming, and the last quest of a chapter is an event. All numbers live in `QuestBook`: the `Tier` table for Kan and spirit XP, the quest table for items.

- **Every quest has a tier** and pays that tier's Kan (`Kan.give`) and spirit XP. No quest pays nothing.

| Tier | Trivial | Easy | Modest | Fair | Hard | Severe | Legend |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Kan | 10 | 25 | 50 | 100 | 200 | 400 | 800 |
| Spirit XP | 20 | 50 | 100 | 200 | 400 | 800 | 1600 |

- A quest may name **more XP than its tier** (the milestones of chapters 1 to 5, the first-kill hunts, the Privaron, the Pit), never less.
- **One quest ends each chapter** (`finale()`): it pays its tier's Kan and XP twice (`FINALE_BONUS`) and carries the chapter's best items. The table refuses to load without exactly one per chapter.
- **Items are things to use**: food, Soul Candy, Bandages, salves, Reishi Crystal, Spirit Thread, Spirit Steel, Tempering Stones (27 in the whole book since the boss quests, 2026-12-05), and for the hardest quests golden apples, diamonds, one Netherite Ingot and two Enchanted Golden Apples. At most 6 kinds per quest (`MAX_REWARD_ITEMS`; the pack's quest screen shows them in one row).
- **Discipline 10 holds.** What is earned is handed out only where this document already named it, in the same numbers: 1 Asauchi, 1 Hell Butterfly, 5 Garganta Shard (2 + 3), 5 Vasto Core, 4 Menos Shard, 12 Hollow Fragment, 6 Hollow Mask Shard. No Zanpakuto, no Hollow Mask, no boss drop was added. The game test `book_rules` holds these totals.
- The whole book pays about 25,700 Kan and 60,100 spirit XP (before: 12,455 and 34,400).

## The quest line

**Main** marks the main line: 8 quests in one chain, each needing the one before it, from the first Hollow to the third stage (Ban-kai). In the pack's quest screen they are the chain it draws and its tracker follows; every other quest is a side quest. The main line is every path's (rebuilt 2026-12-04, see "Four roles" below); the Soul Reaper's sword and mask quests are side quests of that path.

| Chapter | Quest | Needs | Objective | Tier | Reward besides the tier |
| --- | --- | --- | --- | --- | --- |
| 1 Awakening | Something in the Dark (**main**) | — | Kill 1 Hollow (any) | Trivial | **Asauchi**, 4 Onigiri |
| 1 | The Soul Answers (**main**, chapter end) | previous | Reach stage 1 (any path) | Easy ×2 | Shihakusho set, **Substitute Badge**, 3 Soul Candy |
| 1 | Konso | Substitute | Send on 3 Plus souls | Easy | 6 Reishi Crystal, 2 Soul Candy |
| 1 | Hollow Hunter | Substitute | Kill 10 Hollows (tier 1) | Modest, 150 XP | 2 Spirit Thread, 3 Bandage |
| 2 A Second Shape | Sleep With Your Sword (Soul Reaper) | Substitute | 60 seconds of Jinzen | Easy | 4 Reishi Crystal, 2 Green Tea |
| 2 | A Blade of Your Own (Soul Reaper) | previous | Complete the Imprint | Modest, 200 XP | **Hell Butterfly**, 4 Reishi Crystal |
| 2 | A Second Shape (**main**, chapter end) | The Soul Answers | Reach stage 2 | Fair ×2, 300 XP ×2 | Tempering Stone, 2 Spirit Thread, 4 Soul Candy |
| 2 | First Technique | Ask Its Name | Use your Shikai's special 10 times (`ABILITY` target `shikai_special`) | Modest | Tempering Stone, 4 Reishi Crystal |
| 2 | Flash Step | Substitute | Use Shunpo 25 times | Easy | 3 Soul Candy |
| 3 Soul Society | The Gate Between Worlds | A Second Shape | Open a Senkaimon | Modest, 150 XP | 4 Spirit Lantern, 4 Onigiri |
| 3 | Rukongai (chapter end) | previous | Enter Soul Society | Fair ×2, 300 XP ×2 | 6 Dango, Bento |
| 4 Hueco Mundo | Garganta (**main**) | Ask Its Name | Enter Hueco Mundo | Fair | 2 **Garganta Shard**, 2 Healing Salve |
| 4 | Menos Grande (**main**) | previous | Kill a Gillian-class Hollow | Fair, 400 XP | 4 Bandage, 4 Soul Candy |
| 4 | The Forest of Menos | Menos Grande | Kill 5 Gillian-class Hollows | Hard | 4 Menos Shard, 3 Healing Salve (Tenshintai removed, Expansion.md section 5) |
| 4 | Adjuchas (**main**) | Menos Grande | Kill 3 Adjuchas | Hard, 800 XP | Tempering Stone |
| 4 | Vasto Lorde (**main**) | Adjuchas | Kill a Vasto Lorde | Severe, 1200 XP | 4 Healing Salve, 2 Golden Apple |
| 4 | The Final Release (**main**, chapter end, end of the line) | Vasto Lorde | Reach stage 3 | Severe ×2 | 3 Garganta Shard, 2 Tempering Stone, 4 Golden Apple, 6 Diamond |
| 5 Hollowfication | The Other Me | Ban-kai | Kill the Horned Hollow | Legend, 2000 XP | 4 Healing Salve, 2 Golden Apple |
| 5 | Visored (Soul Reaper) | previous | Reach Visored | Severe | 5 Vasto Core, 2 Golden Apple |
| 5 | Cero | Visored | Fire 10 Cero | Hard, 2000 XP | 8 Soul Candy |
| 5 | The Mask Holds (Soul Reaper) | Visored, The Garganta | Earn 1 s of mask mastery | Fair, 500 XP | 2 Moon Salve |
| 5 | Mastery of the Mask (Soul Reaper, chapter end) | previous | Earn 60 s of mask mastery | Legend ×2 | Hollow Mask Shard, 2 Tempering Stone, Netherite Ingot, Enchanted Golden Apple |

"Something in the Dark" is how a new player gets their first Asauchi, so an ordinary Hollow must be killable with iron gear.

Chapter ends of the later chapters: Handmade Charms (6), The Crown of Hueco Mundo (7), What the Vault Keeps (8), Proving Pit tier V (9), A Smith of Souls (10), Every Offering (11), The Big Meal (12), A Lion in the Body (13), A Room for Tea (14).

## Four roles (2026-12-04)

The pack rolls every player into Soul Reaper, Quincy, Fullbringer or Hollow, so the book is no longer the Soul Reaper's alone.

- **Role of a quest** (`QuestBook.Quest.role`, set with `.role(SoulData.PATH_*)`; default every path). A quest of one path makes progress only for a player on that path (`QuestBook.counts`, checked on the server in `Quests.update`) and the handbook shows it only to them (`QuestBook.shows`; a player with no path yet sees everything). Chapters with nothing to show are left out of the handbook. The table refuses a shared quest that needs a one-path quest, and a one-path quest on the main line.
- **The shared gate is `STAGE`**, which ignores the path: stage 1 (any power), stage 2 (Shikai / Ginrei Kojaku / Clad Fullbring / Adjuchas), stage 3 (Bankai / Vollständig / Completed Fullbring / Arrancar). Main line: Something in the Dark, The Soul Answers (was "Substitute", `STAGE 1`), A Second Shape (was "Ask Its Name", `STAGE 2`, now needs The Soul Answers), Garganta, Menos Grande, Adjuchas, Vasto Lorde, The Final Release (was "Ban-kai", `STAGE 3`; the end of the line). The Gate Between Worlds needs A Second Shape (any path may open a Senkaimon; Hell Butterflies are also loot). First Technique stays shared: every path's stage-2 technique fires `shikai_special`.
- **Soul Reaper only:** Sleep With Your Sword, A Blade of Your Own, Flash Step, Visored, Cero, The Mask Holds, Mastery of the Mask. **Quincy only:** Silver Tubes and chapter 16. **Hollow only:** chapter 15. **Fullbringer only:** chapter 17. The Other Me (the Horned Hollow) is everyone's but no longer on the main line.
- In the pack's quest screen one-path quests are optional steps: they never block another role, though the other roles still see them there (sealed behind each chapter's first `PATH` quest, or open and never finishable for the Soul Reaper's chapter 2 and 5 quests). The tab is named "Reiatsu".
- Crossover steps (`ArsenalBridge`): "A Blade against a Giant" counts any released form (`release > 0`), "The Pressure of a King" any final release (`release == 2`), "A Mask against the King" the Visored mask or, for the other paths, their final form (`release == 2`).

| Chapter | Quest | Needs | Objective | Tier | Reward besides the tier |
| --- | --- | --- | --- | --- | --- |
| 16 The Last Quincy | The Cross Answers | — | `PATH 2` | Easy | 4 Onigiri, 2 Bandage |
| 16 | Holy Arrows | previous | 50 `ABILITY heilig_pfeil` (shots; arrows landed fire nothing) | Easy | 3 Soul Candy |
| 16 | Ginrei Kojaku | previous | `STAGE 2` | Fair, 300 XP | 4 Soul Candy, 2 Healing Salve |
| 16 | Rain and Vein | Ginrei Kojaku | 10 `licht_regen`, 3 `blut_vene` | Modest | 4 Filled Ginto, 4 Soul Candy |
| 16 | Vollständig | Ginrei Kojaku | `STAGE 3` | Severe | 4 Healing Salve, 2 Golden Apple |
| 16 | Sklaverei (chapter end) | Vollständig | 1 `sklaverei` | Legend ×2 | 4 Golden Apple, 6 Diamond, 8 Filled Ginto, 2 Moon Salve |
| 17 The Soul of Things | The Memento Wakes | — | `PATH 3` | Easy | 4 Onigiri, 2 Bandage |
| 17 | Kick and Step | previous | 10 `dirty_boots`, 25 `bringer_light` | Easy | 3 Soul Candy |
| 17 | Clad in Bone | previous | `STAGE 2` (fragments absorbed fire nothing) | Fair, 300 XP | 4 Soul Candy, 2 Healing Salve |
| 17 | Soul Pull | Clad in Bone | 10 `soul_pull` | Modest | 4 Soul Candy |
| 17 | Completed Fullbring | Clad in Bone | `STAGE 3` | Severe | 4 Healing Salve, 2 Golden Apple |
| 17 | La Muerte (chapter end) | Completed Fullbring | 3 `la_muerte` | Legend ×2 | 4 Golden Apple, 6 Diamond, 2 Moon Salve |

Nothing earned is handed out (the `book_rules` totals are unchanged). Wanted triggers: Quincy arrows landed, Fullbring fragments absorbed, the Hollow drawing its Sealed Blade.

## In the Upgrade Anything pack (one quest screen)

Two quest trackers overlapped in the pack. With Upgrade Arsenal installed (a build that has `QuestPath.Step.extra` and `Quests.settle`), its quest screen is the only quest GUI:

- **Not shown:** the handbook's tracker and its "quest complete" toast. The handbook still opens (Lore and Index); its **Quests** tab opens Upgrade Arsenal's quest screen on the Soul Reaper path, on top of the book. The handbook has no key of its own, so Upgrade Arsenal's quest key is the only one.
- **One list.** The path is built from `QuestBook` at start-up (`compat/arsenal/QuestBridge`): one chapter per handbook chapter, one step per quest, with the handbook's texts, objectives and rewards. Chapters with main-line quests are main chapters; the others are side chapters.
- **Progress** stays in the handbook's data, fed by `Quests.trigger`; Upgrade Arsenal's goals read it live. Nothing is counted twice.
- **Claims** are made in Upgrade Arsenal's screen, once. It gives the path-neutral items (its icon row); the handbook's side pays everything that depends on the player's path (the items of their path, spirit XP or renown, Kan) through the step's "extra" reward lines and records the claim in its own data too, so removing Upgrade Arsenal later does not offer the reward again. The handbook's own Claim is refused meanwhile. See "Rewards by path" below.
- **Old saves.** At login and once a second: a quest claimed in the handbook before is closed in Upgrade Arsenal without paying; a quest finished but never claimed that Upgrade Arsenal already counts as closed (the earlier bridge closed finished quests by itself) has its whole reward handed over at once, with a chat line.
- Upgrade Arsenal's tracker follows a path only once the player ticks "Track this path" on its tab (its default for every path but the first).
- Without Upgrade Arsenal, or with a stock build that lacks the two hooks, nothing changes: the handbook shows, tracks and pays as described above.

Game tests (`bleachmod:quest`): `standalone_claim_pays_once`, `progress_reaches_pack`, `pack_claim_pays_once`, `old_claims_carried_over`, `book_rules`, `path_rewards`, `pack_path_rewards`, `boss_table`, `pack_line` (the last one only checks something when Upgrade Arsenal is in `run/mods`: the real line, real claims in its screen, both orders).

## Rewards by path (2026-12-05)

The reward table is written for a Soul Reaper. `quest/QuestRewards` swaps what only a Soul Reaper can use for the same worth on the player's own path; it is the only place these swaps live. Items without a swap are path-neutral (food, salves, Bandages, Reishi Crystal, Spirit Thread, apples, diamonds, charms' materials, Garganta Shards, Hell Butterfly) and everyone gets them as written. Kan is the same on every path.

| Written (Soul Reaper, and no path yet) | Quincy | Fullbringer | Hollow | Another Upgrade Arsenal path (Cursed Energy, Nen, Titan...) |
| --- | --- | --- | --- | --- |
| Asauchi (Something in the Dark) | Spirit Arrow Quiver | Shunko Wraps | 2 Healing Salve | Iron Sword |
| Shihakusho Kosode / Hakama / Waraji (The Soul Answers) | Quincy Tunic / Trousers / Mantle | Chainmail chestplate / leggings / boots | Arrancar Jacket / Arrancar Hakama / 1 Healing Salve | Chainmail chestplate / leggings / boots |
| Tempering Stone (feeds a bound Zanpakuto: 300 spirit XP) | 300 spirit XP | 300 spirit XP | 300 spirit XP | 100 renown |
| Soul Candy (refills Reiatsu) | Soul Candy | Soul Candy | Soul Candy | Golden Carrot |
| The quest's spirit XP | spirit XP | spirit XP | spirit XP | renown, a third of it (`PackHooks.RENOWN_TO_XP` = 3, the rate Upgrade Arsenal's renown is turned into spirit XP the other way) |

- **Which path.** The Bleach path first (`Progression.path`); a player with none who holds another Upgrade Arsenal path (`AwakenPaths.current`, not `reiatsu`) gets the last column; anyone else the table as written. Renown goes through `Progress.addRenown`, so it lands on that player's own path. A Bleach player is never paid renown by a quest: they get spirit XP straight away (Upgrade Arsenal's renown hook would only turn it back into XP).
- **Discipline 10.** No swap hands out an earned thing (a Zanpakuto, Hollow Mask, Hell Butterfly, Garganta Shard, boss drop), and the totals of earned things can only go down on another path (game test `path_rewards`). The Arrancar's clothes are structure loot elsewhere (Las Noches); a Hollow player gets one set from The Soul Answers as a Soul Reaper gets the shihakusho.
- **Both screens show the player's own column.** The handbook's quest page draws `QuestRewards.items` for the reader's path. Upgrade Arsenal's screen shows the same rewards to everyone (a step has one reward list), so its icon row holds only the neutral items, and three "extra" lines name the rest: "+N items fitted to your path", "+N spirit XP (renown on another path)", "+N Kan". After a claim there a chat line names the path's items.
- **One payer per part.** Neutral items: Upgrade Arsenal's Claim (or the handbook's Claim without it). Everything else: `PackQuests.paid`, guarded by the handbook's own claim record, so a claim in either screen pays once.

## Bosses (2026-12-05)

`quest/BossLine` names the boss fights of the line. Each is a handbook quest (the handbook counts it like any quest) and, in Upgrade Arsenal's screen, a **boss step**: drawn with the boss's model and name, registered with `Quests.boss` under `bleachmod_<id>`. The handbook's goals stay on the step, so both screens agree and the boss counts once per player.

| Boss | Quest (chapter) | Counts | In the pack's screen | Reward besides the tier (first version; raised by the audit below) |
| --- | --- | --- | --- | --- |
| Grand Fisher | The Grand Fisher (7, new) | `KILL_HOLLOW grand_fisher` | Trial Seal | Modest, 300 XP; 2 Healing Salve, 2 Bandage |
| Menos Grande (Gillian, Forest, Evolving) | Menos Grande (4, main) | `KILL_TIER 2` | Trial Seal | as before |
| Hooleer | The Caller of Menos (7, new) | `KILL_HOLLOW hooleer` | Trial Seal | Hard, 600 XP; 3 Healing Salve, Golden Apple |
| Runuganga | The Sand Giant (7, new) | `KILL_HOLLOW runuganga` | Trial Seal | Hard, 600 XP; 3 Healing Salve, Golden Apple |
| An Adjuchas (the five) | Adjuchas (4, main) | `KILL_TIER 3` ×3 | Trial Seal | as before |
| A Vasto Lorde (White, Harribel, Baraggan, Ulquiorra) | Vasto Lorde (4, main) | `KILL_TIER 4` | Trial Seal | as before |
| The Horned Hollow | The Other Me (5) | `KILL_HOLLOW vasto_horned` | Trial Seal | as before |
| The Privaron (Dordoni, Cirucci, Gantenbainne) | The Privaron (8) | the three kills | fought at Las Noches | as before |
| Grimmjow / Nnoitra / Ulquiorra / Starrk | The Sexta / Quinta / Cuarta / Primera Espada (8, new; each needs only Garganta) | `KILL_HOLLOW espada_*` | fought in their halls | Severe; Tempering Stone, 2 Golden Apple / Severe; the same / Legend; Tempering Stone, 3 Golden Apple / Legend; 2 Tempering Stone, Enchanted Golden Apple, 4 Diamond |
| Soi Fon / Byakuya / Hitsugaya / Kenpachi / Yamamoto | The Stinging Bee / A Thousand Cherry Blossoms / Frost on the Tenth / The Eleventh Kenpachi / The Flame of the First (3, new, Soul Reaper only, each needs only Rukongai) | `KILL_HOLLOW captain_*` (a won duel) | a duel in the Seireitei | Fair; 4 Soul Candy, 2 Healing Salve / Hard; Tempering Stone, 3 Healing Salve (both) / Severe; Tempering Stone, 2 Golden Apple / Legend; 2 Tempering Stone, 4 Golden Apple, 4 Diamond |

- **Trials.** A Hollow simply dies, so Upgrade Arsenal's Trial Seal may call one anywhere (a random kind of the group). An Espada is never called: a slain Espada returns to the spot it fell (`EspadaReturns`), which would put one at the trial site for good. A captain yields instead of dying, so a trial could never end. Their steps keep the Trial Seal shut with the reason shown (a gate that never opens).
- **Not bosses here:** Jidanbo (a gatekeeper who never fights to the end), the Royal Guard (never fight) and the Kototsu (the Dangai's cleaner).
- The quest pays its tier on top of what the boss itself gives (an Espada's Sigil and XP, a captain's first-win rewards). The quests never hand out a Sigil.
- The whole book (146 quests) now pays 37,255 Kan and 84,110 spirit XP.

## Rewards against Upgrade Arsenal's lines (audit 2026-12-05)

Compared with Upgrade Arsenal's own lines (`QuestJujutsu`, `QuestTitans`, `HxhQuest`, `QuestMinecraft` in its source). Spirit XP is counted as renown at 3 XP per renown (`PackHooks.RENOWN_TO_XP`). Upgrade Arsenal pays steps 50 to 100 renown early and 200 to 500 renown for bosses (1,000 to 1,500 for the last boss of a line). Its boss steps add 4 to 8 diamonds or rare ingots, a Fate Die or a relic, and on the Hunter line a Hunter's Insight (+1 skill point). No Upgrade Arsenal quest gives a Domain Pouch, so the Bleach line does not either.

| Bleach chapter or boss | Reward before the audit (tier XP as renown) | Comparable Upgrade Arsenal step | Its reward | Verdict, and what changed |
| --- | --- | --- | --- | --- |
| Chapter 1, Something in the Dark / The Soul Answers | Asauchi (path gear), 4 Onigiri; armour set, badge, 3 Soul Candy (7 / 33 renown) | Jujutsu "awaken", "technique" | 4 Cursed Crystal, 12 beef, 16 torches; 12 golden carrots, 100 renown | Fair: gear outweighs the lower renown. Unchanged. |
| Chapter 4 main line (Garganta to The Final Release) | 133 to 533 renown per step, Tempering Stones, 6 Diamond at the end | Jujutsu grade 2 and grade 1 chapters | 50 to 200 renown, jacket or trousers, 2 to 4 Diamond | Fair to generous. Unchanged, apart from the boss steps below. |
| Chapter ends 6 to 14 | Legend or Hard ×2 (267 to 1,067 renown), diamonds, Tempering Stones | Minecraft line chapter ends | about 150 to 300 renown, a relic or tool, 4 Diamond | Fair. Unchanged. |
| Grand Fisher | Modest, 300 XP (100), 2 Healing Salve, 2 Bandage | Jujutsu trial "kuchisake" | Fate Die, 8 Curse Jade, 3 Golden Apple | Stingy. **+2 Golden Apple.** |
| Menos Grande | Fair, 400 XP (133), 4 Bandage, 4 Soul Candy | Jujutsu "finger_bearer" | 200 renown, a Sukuna finger, a choice weapon | Stingy. **+2 Golden Apple, +2 Diamond.** |
| Hooleer, Runuganga | Hard, 600 XP (200), 3 Healing Salve, Golden Apple | Titans "cart", "jaw" | 6 Diamond and canisters; a Sharpness IV book, 20 emeralds, 3 Golden Apple | Stingy. **+3 Diamond each.** |
| Adjuchas | Hard, 800 XP (267), Tempering Stone | Jujutsu "smallpox", "kurourushi" | 200 renown, 8 Diamond or 12 Mythril | Stingy. **+2 Golden Apple, +3 Diamond, +1 skill point.** |
| Vasto Lorde | Severe, 1,200 XP (400), 4 Healing Salve, 2 Golden Apple | Jujutsu "mahito" | 250 renown, a blade, Fate Die, 4 Golden Apple | Close. **+4 Diamond, +1 skill point.** |
| The Horned Hollow | Legend, 2,000 XP (667), 4 Healing Salve, 2 Golden Apple | Jujutsu "jogo" | 300 renown, a blade, Netherite Scrap, 16 XP bottles | Renown fine, items light. **+6 Diamond, +1 skill point.** |
| The Privaron (three fights) | Severe, 1,500 XP (500), 2 Golden Apple | Hunter "hisoka" | 400 renown, 6 Diamond, a choice weapon, Hunter's Insight | Stingy for three bosses. **+6 Diamond, +2 Netherite Scrap, +1 skill point.** |
| Sexta and Quinta Espada | Severe (267), Tempering Stone, 2 Golden Apple | Hunter "uvogin", Titans "female" | 300 to 400 renown, 4 to 6 Diamond, Insight or a relic | Stingy. **+6 Diamond, +1 skill point each.** |
| Cuarta Espada | Legend (533), Tempering Stone, 3 Golden Apple | Jujutsu "toji" | 400 renown, 8 Diamond, Sharpness V book, 2 Fate Die | Items light. **+8 Diamond, +1 skill point.** |
| Primera Espada | Legend (533), 2 Tempering Stone, Enchanted Golden Apple, 4 Diamond | Jujutsu "sukuna_fifteen" | 500 renown, 5 Voidite Ingot, 2 fingers | Items light. **8 Diamond (was 4), +Netherite Ingot, +2 skill points.** |
| Soi Fon | Fair (67), 4 Soul Candy, 2 Healing Salve (the duel itself pays 1,000 XP and items) | Hunter spar "netero" | Hunter's Insight, renown | Stingy as a quest. **+2 Golden Apple, +2 Diamond, +1 skill point.** |
| Byakuya, Hitsugaya | Hard (133), Tempering Stone, 3 Healing Salve (the duel: 1,500 XP) | Titans "armored" | 4 to 6 Diamond, Mythril, a relic | Stingy. **+4 Diamond, +1 skill point each.** |
| Kenpachi | Severe (267), Tempering Stone, 2 Golden Apple (the duel: 2,500 XP) | Jujutsu "toji" | as above | Stingy. **+6 Diamond, +1 skill point.** |
| Yamamoto | Legend (533), 2 Tempering Stone, 4 Golden Apple, 4 Diamond (the duel: 4,000 XP) | Jujutsu "sukuna_heian" | 1,000 renown, a Voidite armour piece, 3 Fate Die, 2 Netherite Ingot | Light. **8 Diamond (was 4), +Netherite Ingot, +2 skill points.** |

- **Skill points** (`BossLine.Boss.insight`; 15 in all, against about 13 Hunter's Insights on the Hunter line). In the pack's screen the boss step gives Upgrade Arsenal's Awakening Insight (`upgradearsenal:awakening_insight`) through its own Claim. The Insight works on every path, and a Reiatsu player's point goes to the Bleach skill tree. In the handbook's own Claim the same item is given when that mod is installed; without it, the points go straight into the Bleach skill tree (`QuestRewards.payInsight`). The handbook's quest page shows "+N skill points (boss)".
- Nothing earned was added: diamonds, netherite and apples only. The Espada's Sigils and the captains' duel items stay the bosses' own drops.

## Chapters 6 to 14 (expansion, 2026-12-03)

Full table in `QuestBook.java`; text in `ModSource/tools/lang/quest.json`.

| Chapter | Quests |
| --- | --- |
| 6 Spirit Sense | Something Watching (latent 5), A Charm Against the Dark, The Badge Rattles, Three Knots, The Shopkeeper's Trinkets, Handmade Charms |
| 7 The Hunt | Know Your Enemy / Giants of the Sand / Packs and Pride / Kings of Hueco Mundo (first kill of each kind, by class; no prerequisites so no first kill is missed), The Complete Bestiary (20 first kills), A Mask for the Wall, A Gallery of Masks (10 different), Relics of the Lesser, Relics of the Great, The Five Relics, The Crown of Hueco Mundo |
| 8 The Endless Night | Embers in the Quartz (ember, sap), Steel Skin, Hierro (armour set), Heart of the Geode, Flowers Under the Moon, The Red Moon (survive a tide), Riding the Sand Eel, The Wandering Exiles, The Lost Expedition, The Privaron (all three), The Exile Key, What the Vault Keeps (Hogyoku, open the vault; needs only The Garganta) |
| 9 The Proving Pit | The Sunken Arena, tiers I to V; tier V grants the title "Champion of the Pit" |
| 10 The Forge | Spirit Steel, The Smithy, First Strike, Sound Steel, Fine Work, Masterwork, The Great Forge (heart, bellows, tongs, kindle it), Temper I to V, The Dressed Blade (tsuba, wrap, menuki), Steel for a Soul (Asauchi billet, needs Ban-kai), A Gift from the Forge (carry a forged Asauchi), The Blade Refuses to Die, A Smith of Souls (forge an Asauchi) |
| 11 Circle and Stone | Bones and Lanterns, Calling the Hungry, Every Offering (one summon with each of the seven offerings), Killing-Stone, Bind Them, Stone Against Light, Dull the Pressure |
| 12 Craft and Kitchen | The Rice Paddy, Fields and Gardens, Hung to Dry, Rukongai Kitchen, The Big Meal, Fourth Division, Field Medic, The Training Yard, Bone Craft, Hollow Bone Armour, Silver Tubes (Quincy path only) |
| 13 Kan and Trade | Coin of the Realm, A String of Kan, Open for Business (Urahara), The Rukongai Merchant, Artificial Soul, Plush Lion, A Lion in the Body (Kon) |
| 14 A House in the Rukongai | Black Pine, Paper Walls, A Room for Tea |

The formerly wanted triggers (Great Forge kindled, Asauchi forged, offering kind, mask mastery, vault opened, Kon, completed trade) all fire as of 2026-12-03 and have quests. Chapter 5 gained The Mask Holds (+1 s) and Mastery of the Mask (+60 s), both needing Visored and The Garganta.

## Additions for Expansion.md section 23 (tea set, ores, baits)

| Chapter | Quest | Needs | Objectives |
| --- | --- | --- | --- |
| 12 | The First Pot | Fields and Gardens | Iron Kettle, Teapot, Tea Cup; `ABILITY tea_brewed` |
| 12 | Every Blend | The First Pot | `ABILITY tea_blend_<green|hojicha|kakinoha|lunar|medicinal>` |
| 12 | Veins of Reishi | — | Reishi Ore (Silk Touch) |
| 12 | Soul Silver | Veins of Reishi | Soul Silver Ingot, Sewing Kit (Quincy flavour only, not path-gated) |
| 11 | The Stone That Seals | — | Raw Sekkiseki |
| 8 | Negación | Garganta | Negación Crystal, Negación Lamp |
| 8 | Caja Negación | Negación | Caja Negación |
| 7 | Baits for Giants | A Mask for the Wall | Gillian Bait, Adjuchas Bait |
| 7 | Keyed Bait | — | Keyed Hollow Bait |

Wanted trigger: a mined-ore event, so Reishi Ore need not be picked with Silk Touch.

## Build pages (2026-12-04)

A multiblock's page in the Handbook Index shows the build as a small 3D scene that places its blocks step by step
(`client/quest/BuildScene`, drawn by `BuildSceneRenderer`), in place of the earlier flat layer grid. "Full view" opens
`BuildScreen`: the same scene across the screen, each step's text on a pointer, a progress bar, and arrows to the other
builds (Space pauses, Left and Right step, R restarts, drag turns, the wheel zooms). The steps and block lists come from
`quest/MultiblockGuide`, which reads the shapes from the lanes that own them (Senkaimon, Summoning circle, Surrender
altar, Great Forge), so a page cannot drift from the real build.

## Chapter 15, The Hollow Road (built 2026-12-04)

The Hollow path's own chapter (`Paths.md`, "Hollow (Arrancar)"). A side chapter with role Hollow, also gated the way Silver Tubes is for the Quincy. `STAGE` does not look at the path, so every quest here needs The Chain Breaks, whose objective is `PATH` 4. No new trigger type: the new targets are `ABILITY` `devour`, `rend`, `sonido`, `hierro_block` (one per blow taken on Hierro), `descorrer`, `resurreccion` and `gran_rey_cero`, all fired by the Combat lane; `cero` exists.

| Chapter | Quest | Needs | Objective | Tier | Reward besides the tier |
| --- | --- | --- | --- | --- | --- |
| 15 The Hollow Road | The Chain Breaks | — | Be a Hollow (`PATH` 4) | Easy | 4 Onigiri, 2 Bandage |
| 15 | First Meal | The Chain Breaks | Devour 5 times | Easy | 3 Soul Candy |
| 15 | Tooth and Claw | The Chain Breaks | Use Rend 20 times | Easy | 3 Bandage |
| 15 | What Menos Become | First Meal | Reach stage 2 (Adjuchas) | Fair, 300 XP | 4 Soul Candy, 2 Healing Salve |
| 15 | Hollow Flash | What Menos Become | Fire 10 Cero | Modest | 4 Soul Candy |
| 15 | The Mask Breaks | What Menos Become | Reach stage 3 (Arrancar) | Severe | 4 Healing Salve, 2 Golden Apple |
| 15 | Sound, Not Flash | The Mask Breaks | Use Sonído 25 times | Easy | 3 Soul Candy |
| 15 | Skin of Iron | The Mask Breaks | Take 30 blows on Hierro | Modest | 2 Moon Salve |
| 15 | A Road of One's Own | The Mask Breaks | Open a Garganta with Descorrer | Fair | 2 Healing Salve, 4 Onigiri |
| 15 | Return of the Blade (chapter end) | The Mask Breaks | Release your Resurrección once | Legend ×2 | 4 Golden Apple, 6 Diamond, 2 Moon Salve |
| 15 | Gran Rey Cero | Return of the Blade | Fire 3 Gran Rey Cero | Hard | 8 Soul Candy |

- The chapter pays about 2,600 Kan and 5,300 spirit XP. It hands out nothing that is earned (no Garganta Shard, Vasto Core, Mask Shard or Hollow Fragment), so the `book_rules` totals do not change.
- The main line is shared (see "Four roles"); a Hollow walks it with its own stages.
