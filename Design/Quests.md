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
- **Items are things to use**: food, Soul Candy, Bandages, salves, Reishi Crystal, Spirit Thread, Spirit Steel, Tempering Stones (17 in the whole book), and for the hardest quests golden apples, diamonds, one Netherite Ingot and two Enchanted Golden Apples. At most 6 kinds per quest (`MAX_REWARD_ITEMS`; the pack's quest screen shows them in one row).
- **Discipline 10 holds.** What is earned is handed out only where this document already named it, in the same numbers: 1 Asauchi, 1 Hell Butterfly, 5 Garganta Shard (2 + 3), 5 Vasto Core, 4 Menos Shard, 12 Hollow Fragment, 6 Hollow Mask Shard. No Zanpakuto, no Hollow Mask, no boss drop was added. The game test `book_rules` holds these totals.
- The whole book pays about 25,700 Kan and 60,100 spirit XP (before: 12,455 and 34,400).

## The quest line

**Main** marks the main line: 14 quests in one chain, each needing the one before it. In the pack's quest screen they are the chain it draws and its tracker follows; every other quest is a side quest.

| Chapter | Quest | Needs | Objective | Tier | Reward besides the tier |
| --- | --- | --- | --- | --- | --- |
| 1 Awakening | Something in the Dark (**main**) | — | Kill 1 Hollow (any) | Trivial | **Asauchi**, 4 Onigiri |
| 1 | Substitute (**main**, chapter end) | previous | Become a Soul Reaper | Easy ×2 | Shihakusho set, **Substitute Badge**, 3 Soul Candy |
| 1 | Konso | Substitute | Send on 3 Plus souls | Easy | 6 Reishi Crystal, 2 Soul Candy |
| 1 | Hollow Hunter | Substitute | Kill 10 Hollows (tier 1) | Modest, 150 XP | 2 Spirit Thread, 3 Bandage |
| 2 Zanpakuto | Sleep With Your Sword (**main**) | Substitute | 60 seconds of Jinzen | Easy | 4 Reishi Crystal, 2 Green Tea |
| 2 | A Blade of Your Own (**main**) | previous | Complete the Imprint | Modest, 200 XP | **Hell Butterfly**, 4 Reishi Crystal |
| 2 | Ask Its Name (**main**, chapter end) | previous | Reach Shikai | Fair ×2, 300 XP ×2 | Tempering Stone, 2 Spirit Thread, 4 Soul Candy |
| 2 | First Technique | Ask Its Name | Use your Shikai's special 10 times (`ABILITY` target `shikai_special`) | Modest | Tempering Stone, 4 Reishi Crystal |
| 2 | Flash Step | Substitute | Use Shunpo 25 times | Easy | 3 Soul Candy |
| 3 Soul Society | The Gate Between Worlds | A Blade of Your Own | Open a Senkaimon | Modest, 150 XP | 4 Spirit Lantern, 4 Onigiri |
| 3 | Rukongai (chapter end) | previous | Enter Soul Society | Fair ×2, 300 XP ×2 | 6 Dango, Bento |
| 4 Hueco Mundo | Garganta (**main**) | Ask Its Name | Enter Hueco Mundo | Fair | 2 **Garganta Shard**, 2 Healing Salve |
| 4 | Menos Grande (**main**) | previous | Kill a Gillian-class Hollow | Fair, 400 XP | 4 Bandage, 4 Soul Candy |
| 4 | The Forest of Menos | Menos Grande | Kill 5 Gillian-class Hollows | Hard | 4 Menos Shard, 3 Healing Salve (Tenshintai removed, Expansion.md section 5) |
| 4 | Adjuchas (**main**) | Menos Grande | Kill 3 Adjuchas | Hard, 800 XP | Tempering Stone |
| 4 | Vasto Lorde (**main**) | Adjuchas | Kill a Vasto Lorde | Severe, 1200 XP | 4 Healing Salve, 2 Golden Apple |
| 4 | Ban-kai (**main**, chapter end) | Vasto Lorde | Reach Bankai | Severe ×2 | 3 Garganta Shard, 2 Tempering Stone, 4 Golden Apple, 6 Diamond |
| 5 Hollowfication | The Other Me (**main**) | Ban-kai | Kill the Horned Hollow | Legend, 2000 XP | 4 Healing Salve, 2 Golden Apple |
| 5 | Visored (**main**) | previous | Reach Visored | Severe | 5 Vasto Core, 2 Golden Apple |
| 5 | Cero | Visored | Fire 10 Cero | Hard, 2000 XP | 8 Soul Candy |
| 5 | The Mask Holds (**main**) | Visored, The Garganta | Earn 1 s of mask mastery | Fair, 500 XP | 2 Moon Salve |
| 5 | Mastery of the Mask (**main**, chapter end) | previous | Earn 60 s of mask mastery | Legend ×2 | Hollow Mask Shard, 2 Tempering Stone, Netherite Ingot, Enchanted Golden Apple |

"Something in the Dark" is how a new player gets their first Asauchi, so an ordinary Hollow must be killable with iron gear.

Chapter ends of the later chapters: Handmade Charms (6), The Crown of Hueco Mundo (7), What the Vault Keeps (8), Proving Pit tier V (9), A Smith of Souls (10), Every Offering (11), The Big Meal (12), A Lion in the Body (13), A Room for Tea (14).

## In the Upgrade Anything pack (one quest screen)

Two quest trackers overlapped in the pack. With Upgrade Arsenal installed (a build that has `QuestPath.Step.extra` and `Quests.settle`), its quest screen is the only quest GUI:

- **Not shown:** the handbook's tracker and its "quest complete" toast. The handbook still opens (Lore and Index); its **Quests** tab opens Upgrade Arsenal's quest screen on the Soul Reaper path, on top of the book. The handbook has no key of its own, so Upgrade Arsenal's quest key is the only one.
- **One list.** The path is built from `QuestBook` at start-up (`compat/arsenal/QuestBridge`): one chapter per handbook chapter, one step per quest, with the handbook's texts, objectives and rewards. Chapters with main-line quests are main chapters; the others are side chapters.
- **Progress** stays in the handbook's data, fed by `Quests.trigger`; Upgrade Arsenal's goals read it live. Nothing is counted twice.
- **Claims** are made in Upgrade Arsenal's screen, once. It gives the items; the handbook's side pays the spirit XP and Kan through the step's "extra" reward and records the claim in its own data too, so removing Upgrade Arsenal later does not offer the reward again. The handbook's own Claim is refused meanwhile.
- **Old saves.** At login and once a second: a quest claimed in the handbook before is closed in Upgrade Arsenal without paying; a quest finished but never claimed that Upgrade Arsenal already counts as closed (the earlier bridge closed finished quests by itself) has its whole reward handed over at once, with a chat line.
- Upgrade Arsenal's tracker follows a path only once the player ticks "Track this path" on its tab (its default for every path but the first).
- Without Upgrade Arsenal, or with a stock build that lacks the two hooks, nothing changes: the handbook shows, tracks and pays as described above.

Game tests (`bleachmod:quest`): `standalone_claim_pays_once`, `progress_reaches_pack`, `pack_claim_pays_once`, `old_claims_carried_over`, `book_rules`.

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

## Chapter 15, The Hollow Road (designed 2026-12-04, not built)

The Hollow path's own chapter (`Paths.md`, "Hollow (Arrancar)"). A side chapter, for that path only, gated the way Silver Tubes is for the Quincy. `STAGE` does not look at the path, so every quest here needs The Chain Breaks, whose objective is `PATH` 4. No new trigger type: the new targets are `ABILITY` `devour`, `rend`, `sonido`, `hierro_block` (one per blow taken on Hierro), `descorrer`, `resurreccion` and `gran_rey_cero`, all fired by the Combat lane; `cero` exists.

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
- The main line stays the Soul Reaper's. A Hollow cannot finish "Substitute", as a Quincy or Fullbringer cannot today.
