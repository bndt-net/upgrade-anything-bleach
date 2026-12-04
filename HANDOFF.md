# Handoff: Bleach: Soul Reaper (`bleachmod`)

Updated 2026-12-03, 21:50. Read `CLAUDE.md` first: it has the project facts, lanes, roles, model-per-task table, disciplines and shared hooks. This file only says where the work stands.

## State in one paragraph

`gradlew build` succeeded on 2026-12-03 at 21:44; `UsableMod/bleachmod-0.1.0.jar` (5.1 MB) is from that build. **Load-tested, not play-tested**: on 2026-12-03 the mod was run on a headless game-test server (`gradlew runGameTestServer`) and in the dev client up to the title screen, alone and next to all 13 other Upgrade Anything mods (jars copied into `ModSource/run/mods`), with no errors. The first run caught 23 crafting recipes with invalid `category` values, now fixed in the data and the generators. Nobody has entered a world yet: structures, dimensions, screens, models and effects are unseen in game.

Pack files: `python Pack/tools/build_packs.py` writes a CurseForge zip and a `.mrpack` to `Pack/out/` (13 mods by reference, Upgrade Arsenal and this mod bundled). They are published as GitHub release assets, not committed.

Unfinished (two agents were interrupted before they changed anything): (1) audit of every player-built multiblock plus a Structures section in the handbook; (2) fitting the mod to the pack: crossover quests, Upgrade Arsenal loot and Upgrader config under `Pack/overrides/`, pressure ratings for pack bosses, key-conflict report.

## How to build and check

From `ModSource`, with `JAVA_HOME` set to `%USERPROFILE%\.jdks\jdk-25.0.5.1+2`:

- Compile check: `.\gradlew.bat compileJava --console=plain -q`
- Full build (copies the jar to `UsableMod\`): `.\gradlew.bat build --console=plain`
- After any lang fragment change: `python ModSource/tools/build_lang.py` (1678 keys at last run)
- Loot and recipe ids: `python ModSource/tools/check_loot_ids.py` (0 problems in 451 files)
- Missing textures: `python ModSource/tools/textures/check_missing.py --all` (0 missing)

## What exists

The first table is the base mod; the second is everything added on 2026-12-03 from `Design/Expansion.md` sections 9 to 23. Section 22 of that file lists where the build differs from the spec.

| Area | Where |
|---|---|
| Progression, Reiatsu, stages, paths, ranks, spiritual pressure (bands 15 / 30 / 50), Sekkiseki | `progression/`, `core/` |
| Charm slots (3), charm screen, worn charms drawn in 3D on the player | `charm/`, `client/charm/`, `tools/models/items/worn*.py` |
| Nine Zanpakuto, Soul Affinity, techniques, one sword per player, Ritual of Surrender | `combat/` |
| Quincy and Fullbringer paths, faction items, armour sets | `combat/` |
| 20 Hollows, Plus soul, grudge Hollows, NPCs (captains, Espada, Urahara and the rest) | `entity/`, `tools/models/` |
| Dimensions and travel (Soul Society, Hueco Mundo, Dangai; Senkaimon, Garganta) | `world/` |
| Structures, incl. Las Noches with its vault | `structure/` |
| Quest book: 111 quests in 14 chapters, Kan payouts, title "Champion of the Pit" | `quest/`, `client/quest/`, `Design/Quests.md` |
| History books (18) and three expedition journals (camp chests only) | `tools/books/` |
| VFX: 64 kinds plus the big-moment screen pass | `vfx/`, `client/vfx/` |
| `/test` gallery (also `/bleachtest`) | `devtest/` |

| Added 2026-12-03 | Where |
|---|---|
| Sekkiseki gear, summoning brazier circle with seven offerings, craftable artifacts, more charms | `combat/` (`Summoning`, `Binding`, `Artifacts`, `CombatHooks`) |
| Forging loop: soul forge, anvil, quench trough, bellows, tongs, temper I to V, fittings, quality | `forge/`, `forge/client/` |
| Great Forge multiblock (`forge_heart`), forging an Asauchi; a much-used sword can awaken into an Asauchi before it breaks (`combat/Bond`) | `forge/GreatForge`, `combat/Bond` |
| Crops with growth stages (rice, tea, persimmon tree and more), drying rack, kitchen foods, medicine | `goods/` |
| First encounter with each Hollow kind is a boss fight scaled by pressure gap; 20 mask trophies, relics, bestiary | `entity/` (`Encounters`, `EncounterStats`, `BossDrops`, `RelicEffects`) |
| Kan currency, traders, Rukongai merchant, mod soul pill and Kon | `entity/` (`Kan`, `TraderEntity`, `ModSouls`) |
| Hueco Mundo: Reishi-dense air, Menos Forest, resources, Hollow tide, Proving Pit (5 tiers), three Privaron towers, lost expedition camps, exile trio, Bawabawa mount, Hierro armour, mask mastery (+1 s per 10 masked kills, cap 60 s) | `world/`, `structure/`, `entity/`, `combat/MaskMastery` |
| Ginto rework (empty tube, filled tube, four spells), training gear, bone craft | `combat/` |
| Soul Society building set (black pine, furnishings) | `world/BuildingBlocks` |
| Full 3D armour: 104 parts across 13 sets, drawn over the painted layers, with sway | `client/armor/`, `tools/models/armor/` |
| Tea set (kettle, teapot, cups, five blends), four ores (Reishi, Sekkiseki, Soul Silver, Negacion) with Caja Negacion and Sewing Kit, Gillian / Adjuchas / keyed Hollow baits (`Design/Expansion.md` section 23) | `goods/` (tea, baits), `world/Ores`, `combat/Negacion` |
| Hair toolkit and per-character hair, three distinct Gillians, Pantera rework (sheet `models/_hair_and_gillians.png`) | `tools/models/npcs/humanoid.py`, `tools/models/mob_gillian*.py` |
| NPC rework (raised clothing, distinct faces), 14 new models (Privaron sealed and released, exiles, survivor, merchant, mod soul, Kon, Bawabawa) | `tools/models/npcs/`, `tools/models/mob_bawabawa.py` |

Cross-lane wiring lives in `BleachMod.java` (hook assignments) and in the static hook classes (`CombatHooks`, `ForgeHooks`, `GoodsHooks`, `WorldHooks`, `EntityHooks`, `RelicEffects`, `StructureHooks`).

Preview sheets, all under `ModSource/tools/preview/`: `armor_3d.png`, `armor_new.png`, `items_new.png`, `items_batch3.png`, `items_batch5.png`, `blocks_batch3.png`, `masks_batch3.png`, `world_batch4.png`, `crops.png`, `charm_icons.png`, `worn/_worn_closeups.png`, `models/_npc_contact_sheet.png`, `models/_npc_batch2_contact_sheet.png`, `models/bawabawa.png`, `models/_hollow_contact_sheet.png`.

## Owner decisions (keep honouring these)

- Art must look like the anime; hand-drawn only, never ripped official art.
- Hollow pilot style approved; every form must read well as a Minecraft mob.
- NPCs are the player shape with skins and raised 3D clothing; they drop nothing.
- Armour is full 3D geometry (chosen over painted layers alone).
- An Asauchi comes only from loot, a worn-out sword that awakens, or the Great Forge (discipline 10).
- The forge is an endgame multiblock; the first encounter with each Hollow kind is a boss fight.
- One sword per player; Ritual of Surrender returns a blank Asauchi.
- Keys Z, X, C, V with modifier combinations.
- Downloads were approved only for JDK 25, the NeoForge template, Gradle libraries and documentation. Accepting a EULA or starting a real server needs asking.
- The owner stops and redirects often; keep the number of agents modest (the Opus 5-hour limit was hit with five running).

## Open questions for the owner

1. First launch in a dev client: asked, not yet answered.
2. Ability keys: Upgrade Arsenal already binds Z and V (also R and H).
3. Keep the paid Name Slip rename at the Reforging Pool alongside the Ritual of Surrender?
4. Is the 3D held-item style approved for the other 21 sword forms and the bows?
5. Which redesigned charms still don't land.
6. Exile trio under their own names (Chispa, Caparazon, Pinto) or as Nel's group.
7. Numbers and recipes in `Design/Expansion.md` sections 9 to 21 are the assistant's choices, not the owner's.
8. Fullbringer fourth stage (do not add until decided).
9. `recipe/exile_key.json` and `recipe/seele_schneider.json` make those items craftable: does that fit discipline 10?
10. Inner world and sword-spirit duel for Shikai and Bankai: proposed, not approved.

## Next steps, in order

1. Enter a world in the dev client (`gradlew runClient`); run `/test` and walk the gallery. Likely faults: the 3D armour and worn-charm layers (anchors, lighting, atlas stitching), the big-moment pass, structure heights, NPC model scale, the charm and quest screens, the Bawabawa rider seat.
2. Generate Las Noches, a Privaron tower, the Proving Pit and a lost expedition camp with `/locate structure bleachmod:<id>` and check them.
3. (done) Reviewer pass by a different model; all its confirmed findings were fixed (see `Research/ResearchLibrary.md`, "Review fixes"). It did not read every class; batch 6 (tea, ores, baits) is unreviewed.
4. Hierro armour 3D parts (`client/armor/ArmorParts.java` has no `hierro_*` rows; the set has painted layers only).
5. Worn 3D models for later charms (`squad_four_satchel`, relic charms, Privaron numbers, `reiatsu_weights`): they use the default hip position.
6. Held models for the remaining sword forms once the style is approved.
7. VFX kinds wanted by other lanes: `SUMMON_COLUMN`, `SHUNKO_BURST`, `SEKKISEKI_FIZZLE`, a bone spear trail.

## Known loose ends

- A first-encounter fight in progress is lost on restart (boss bar and helper list); afterwards only the killer gets the first-kill reward.
- First kills and trades made before the quest update do not count toward the new quests.
- Bestiary has no screen (not synced to the client).
- HUD: pressure icon and technique cooldown display.
- The original `hollow_bait` has no Peaceful check or cooldown (the new baits do). Bait quests check crafting only.
- The Kon plush block is still yellow; its item icon and the Kon model are orange-tan.
- Long hair, Soi Fon's braids and Nnoitra's hood may clip during animations (unseen in game).
- Mod soul has no owner skin; the zabuton cannot be sat on; the pine door and shoji are opaque.
- Sprenger consumes the whole Seele Schneider.
- Lure crafting trick is bypassed by the Crafter block.
- A Privaron tower may overlap a far-out part of Las Noches; the vault chest has no weekly refill.
- Painted armour layers are unchanged under the 3D parts, so the two may overlap in places.
- Bawabawa is 4.4 blocks long with a 1.8 block hitbox.
- Hitsugaya's ice wings need their own model or a VFX.
- Gigai Charm: kept items are lost if the server stops between death and respawn.
- A Garganta opened near Overworld X/Z 0,0 arrives inside or beside Las Noches.
- Technique damage numbers in `Design/Zanpakuto.md` are the original design values; `combat/CombatStats.java` wins.
- Hollow looks drawn from memory, unverified against the anime: Hooleer, Runuganga, Acidwire, Shrieker, the four Vasto Lorde.
- `goods.py` is not in the Artist's `build_all.py`.
- Weak sprites: `kan_string`, `exile_key`, `hierro_greaves`, `ginrei_kojaku`, the boot icons, `soul_glove`, the `exile_chispa`, `soul_reaper` and `kototsu` eggs.
