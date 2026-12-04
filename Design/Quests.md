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

**Rewards** are items, spirit XP and Kan (paid with `Kan.give`; amounts from the `QuestBook.Pay` table: 5 / 15 / 30 / 60 / 120 / 250 / 500). Each quest has an icon item. A quest may grant a **title** (lang `quest.bleachmod.<id>.honour`), shown beside the book's header once complete; Proving Pit tier V is the only one.

## The quest line

| Chapter | Quest | Needs | Objective | Reward |
| --- | --- | --- | --- | --- |
| 1 Awakening | Something in the Dark | — | Kill 1 Hollow (any) | **Asauchi** |
| 1 | Substitute | previous | Become a Soul Reaper | Shihakusho set, **Substitute Badge** |
| 1 | Konso | previous | Send on 3 Plus souls | 4 Reishi Crystal |
| 1 | Hollow Hunter | Substitute | Kill 10 Hollows (tier 1) | Spirit Thread, 100 spirit XP |
| 2 Zanpakuto | Sleep With Your Sword | Substitute | 60 seconds of Jinzen | 2 Reishi Crystal |
| 2 | A Blade of Your Own | previous | Complete the Imprint | **Hell Butterfly** |
| 2 | Ask Its Name | previous | Reach Shikai | 150 spirit XP |
| 2 | First Technique | previous | Use your Shikai's special 10 times (`ABILITY` target `shikai_special`) | Tempering Stone |
| 2 | Flash Step | Substitute | Use Shunpo 25 times | 50 spirit XP |
| 3 Soul Society | The Gate Between Worlds | A Blade of Your Own | Open a Senkaimon | 2 Spirit Lantern, 100 spirit XP |
| 3 | Rukongai | previous | Enter Soul Society | 200 spirit XP |
| 4 Hueco Mundo | Garganta | Ask Its Name | Enter Hueco Mundo | 2 **Garganta Shard** |
| 4 | Menos Grande | previous | Kill a Gillian-class Hollow | 300 spirit XP |
| 4 | The Forest of Menos | previous | Kill 5 Gillian-class Hollows | 4 Menos Shard (Tenshintai removed, Expansion.md section 5) |
| 4 | Adjuchas | Menos Grande | Kill 3 Adjuchas | 600 spirit XP |
| 4 | Vasto Lorde | Adjuchas | Kill a Vasto Lorde | 1000 spirit XP |
| 4 | Ban-kai | Vasto Lorde | Reach Bankai | 3 Garganta Shard |
| 5 Hollowfication | The Other Me | Ban-kai | Kill the Horned Hollow | 1500 spirit XP |
| 5 | Visored | previous | Reach Visored | 5 Vasto Core |
| 5 | Cero | previous | Fire 10 Cero | 2000 spirit XP |
| 5 | The Mask Holds | Visored, The Garganta | Earn 1 s of mask mastery | 500 spirit XP, 60 Kan |
| 5 | Mastery of the Mask | previous | Earn 60 s of mask mastery | Hollow Mask Shard, 3000 spirit XP, 500 Kan |

"Something in the Dark" is how a new player gets their first Asauchi, so an ordinary Hollow must be killable with iron gear.

Every quest above also pays Kan now (5 to 500).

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
