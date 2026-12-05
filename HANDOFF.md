# Handoff: Bleach: Soul Reaper (`bleachmod`)

Updated 2026-12-05, 08:40. Read `CLAUDE.md` first: it has the project facts, lanes, roles, model-per-task table, disciplines and shared hooks. This file only says where the work stands.

## Checkpoint 2026-12-05, 08:40: release `v0.1.0-preview8`, pack Shonen Awakening 2.5.3 (read this first)

`CHANGELOG.md` has the details. **Nobody has played any build yet.**

**State.** This is a fixes-and-balance release. Its commit on `main` was built from a private git index
(HEAD plus only these changes), so the other sessions' uncommitted new content stays in the working tree, not in
`main`: the Blockbench block models, the Sekkiseki texture, the Great Forge machine, the Soul Society blocks, Squad
Zero, the Soul King's crystal, the Royal Palace resize and the Spring Water potions. Jars:
- `UsableMod/bleachmod-0.1.0.jar`: built from an export of the commit, sha1 `ad31d599…`.
- `ModSource/libs/upgradearsenal-1.5.0-bleach.jar`: from `bleach-addons` at `3574477` (32 patches), sha1 `a5ae1107…`.

The working-tree jar in `UsableMod/` may differ from the committed one: it is built with the new content.

**New:**
- Damage +7%. The Imprint to awaken is configurable (default 200).
- Every hit of a multi-shot lands.
- Fixes:
  - an empty Reiatsu bar blocks abilities;
  - holding a key no longer re-presses it;
  - `/bleach path` swaps the items (`PathKit`);
  - the Creative skill tree follows prerequisites and points.
- Ability set II is for Soul Reapers only. The Fullbringer is reworked (three Fullbrings, `FullbringKind`). The
  Hollow has no mask item.
- The Cero Doble fallback.
- Pressure:
  - an awakened-only server gate;
  - six flame icons and the HUD config (`HudConfig`, Mods > Config);
  - the shell aura (`VfxPressure`).
- The first-person view of your own effects (`VfxOwnView`), Acid Spit.
- Upgrade Arsenal `0031` (spawn weights) and `0032` (the altar at worldgen).
- Chunks Fade In removed, the Friends & Foes config.

**Known:**
- Hollow and NPC multi-hits are still eaten by the hurt cooldown.
- Ecologics and Naturalist weights are unchanged.
- No poses for Scaffold Rush and Dirty Kick.
- The goggles' aura shell keeps the being's reiatsu colour.

## Checkpoint 2026-12-05, 05:00: release `v0.1.0-preview7` (older)

`CHANGELOG.md` has the details. **Nobody has played any build yet.**

**State.** Release commit on `main`, pushed, tagged `v0.1.0-preview7`. `UsableMod/bleachmod-0.1.0.jar` sha1
`464d5377…`; `ModSource/libs/upgradearsenal-1.5.0-bleach.jar` from `bleach-addons` at `ed8e1ef` (30 patches, sha1
`1d335fa6…`). Release files: the CurseForge zip, the `.mrpack`, the new server zip and the jar.

**New:** Shikai looks (`big_moment.fsh` 17 to 32, `vfx_pass10.py`), 3D ice for Hyorinmaru (`VfxIce`), Bankai weather
that changes sky, fog and snow (`VfxWeather`), the server guard (`Pack/serverguard/`) and server zip
(`build_server_pack.py`), Zoomify out, no Empowered Hits tag. `Design/VFX.md` passes 10, 11 and 7b. Screenshot
script line `weather NAME [KIND]` (`VfxShots`).

**Known:** Hyoten Hyakkaso's hole in the clouds and Zanka's heat shimmer are not built. Weather untested in
multiplayer and with Iris. Rebuild the server guard (`build_server_guard.py`) whenever a client-only mod is added.
**Never `git worktree remove` a worktree with junctions in it before `rmdir`-ing them:** on 2026-12-04 that deleted
`References/` (restored from git where possible; `UI/bossbar_refs` is lost).

## Checkpoint 2026-12-04, 23:15: release `v0.1.0-preview6`, pack Shonen Awakening 2.5.2 (older)

`CHANGELOG.md` has the details. **Nobody has played any build yet.**

**State.** Sources commit `f1149d3`, release commit on `main`, pushed, tagged `v0.1.0-preview6`. Jars from clean worktrees:
`UsableMod/bleachmod-0.1.0.jar` (sha1 `64c48ebd…`) and `ModSource/libs/upgradearsenal-1.5.0-bleach.jar` from
`bleach-addons` at `cf0ea4b` (29 patches, sha1 `d46b3f0c…`). Pack version is now 2.5.2 (`Pack/tools/build_packs.py`).

**New:** each Bankai's own big-moment shape, the Cero as a comet beam with a spiral charge and a held charge
(`Vfx.chargeHold` / `chargeEnd`, `ChargeReleasePayload`, net protocol 3), ground marks on about 30 more attacks, half as
many Soul Society structures, Upgrade Arsenal `0028` (eight passive creatures) and `0029` (Nen hits every creature and
leaves craters).

**Known:** a server installed from the CurseForge zip gets Zoomify and Punchy and fails to start (client-only mods;
the `.mrpack` keeps them off). A server pack without client mods would fix that. The Cero cooldown starts at the
press. `Design/VFX.md` still lists the Bankai bursts as pillars.

## Checkpoint 2026-12-04, 20:35: release `v0.1.0-preview5` (older)

`CHANGELOG.md` says what changed, what was tested and what is known to be wrong. `ToTest/README.md` is what the owner
should try; **nobody has played any build yet**.

**State.** Sources commit `20305b1`, release commit on `main`, pushed, tagged `v0.1.0-preview5`. Jars built from clean
clones of the committed tips: `UsableMod/bleachmod-0.1.0.jar` (sha1 `79bf73e4…`) and
`ModSource/libs/upgradearsenal-1.5.0-bleach.jar` from `bleach-addons` at `bf35c6f` (27 patches, sha1 `b25f0071…`).
Pack files in `UsableModpack/` and on the GitHub release.

**New:** mob attacks for every Hollow and two signatures for each of the 17 bosses (`Design/MobAttacks.md`), the
Reiatsu Goggles, effect passes 7 to 9 (Bankai weather, mob attack effects, attack lights and big moments in shaders),
the live-check tools (`devtest/CommandCheck`, `client/devtest/ShotKeys`, run targets `packClient` / `packServer` with
git-ignored copies of the pack in `ModSource/run-pack*`; how to run them is in `ToTest/parts/live-check.md`).

**Left out on purpose, uncommitted:** another session's wildlife work (Upgrade Arsenal `Wild7*` / `Wild8*` files and
their assets, `Pack/docs/Wildlife.md`, `Research/ResearchLibrary.md`, `ToTest/parts/hxh-more-passive-mobs.md`,
`aot-jjk-passive-mobs.md`). It is not in either jar.

**Open with the owner:** New Game Plus for a Reiatsu player, skill-tree depth, pack death drops.

**Next:** the owner plays `ToTest/README.md`; the power wheel, pause menu and the look of the attacks need a person.

## Checkpoint 2026-12-04, 11:25: release `v0.1.0-preview4` (older)

`CHANGELOG.md` says what changed, what was tested and what is known to be wrong. `ToTest/README.md` is what the owner
should try in the game; **nobody has played any build yet**, so that list is the next step, not more features.

**State.** Release commit on `main`, pushed, tagged `v0.1.0-preview4`. The display name of the mod is now "Shonen
Awakening: Bleach" (id `bleachmod`, version 0.1.0 unchanged). Built at 11:14 from a clean checkout of the sources commit
`9cf3202`: `UsableMod/bleachmod-0.1.0.jar` (26.2 MB, sha1 `5903bbf5…`). Upgrade Arsenal jar
`ModSource/libs/upgradearsenal-1.5.0-bleach.jar` (11:13, sha1 `601d35cc…`), built from a clean checkout of
`bleach-addons` at `38e28f9` (22 commits on `a3592df`; `Pack/upgradearsenal/` has them as patches and a bundle). Pack
files: `UsableModpack/` (new; written by `Pack/tools/build_packs.py`, git-ignored) and `Pack/out/`, attached to the
GitHub release with the mod jar.

**Tested (automated only):** all 60 game tests beside the pack jars, the data checks, and both pack files opened and
checked for the tested jars. The game test log has 21 caught errors from stand-in players that have no pack channel
(changelog, "Tested"). Upgrade Arsenal's `runSelfTest` on the clean tip: 3,348 pass, 92 fail; three checks that passed
at preview 3 fail steadily and are not looked into (`wildspawn natural spawn paradis_boar`, `horror burrowers can be
killed`, `ice_icefall`; `Pack/upgradearsenal/README.md`). No game client was started on these jars.

**New since preview 3** (details in the changelog):
- **Roles by roll:** the Reiatsu card rolls Soul Reaper, Fullbringer, Quincy or Hollow; Fate Die rerolls
  (`compat/arsenal/PathBridge`, Upgrade Arsenal `AwakenPaths` hooks: look, reveal, reroll, release).
- **Hollow role:** three stages and Resurreccion, its skill branch, effects, HUD names and 11 quests.
- **One set of keys:** in the pack Bleach lists no keys of its own; Empowered Hits, guard and spirit sense are
  toggles. The pack ships key defaults through the mod Default Options (`Pack/overrides/config/defaultoptions/`).
- **Decoration set:** 96 blocks, 181 recipes, seven banners. Giant groves in Upgrade Arsenal.
- **Structure spacing:** 128 / 80 blocks, giving way to vanilla and other mods' structures (`structure/SiteApart`,
  Upgrade Arsenal `StructureApart`); Cristel Lib is told to leave both mods' grids alone.
- **`ToTest/`:** each session keeps `ToTest/parts/<name>.md`; `README.md` is the owner's list, `Results.md` the log of
  what the owner reported.

**Left out on purpose, still in the working folder uncommitted.** The Menos Rift does not generate in preview 4 (owner:
it ships with the three other planned sites). Its generating lines belong to the structures session and were not
committed: the `menos_rift` row in `structure/SiteApart.java`, `worldgen/structure_set/menos_rift.json`, its line in
`tags/worldgen/structure/sites.json`, its line in `quest/StructureGuide.java`, and its row in `Design/Structures.md`.
The table row and the set file go in together or not at all (the `table` game test fails with only one). The Upgrade
Arsenal clone's working tree likewise holds that session's unfinished sites; they are not in `38e28f9`.

**How this release was built, so it can be repeated.** Other sessions edit the working folders all the time, so the
jars came from two throwaway git worktrees of the committed tips (`git worktree add --detach`), with `ModSource/libs`
and `References` linked in and `ModSource/run/mods` holding the new Upgrade Arsenal jar. `build_lang.py` rewrites the
language file even when nothing changed, which makes `build_packs.py` call the jar stale: run it before the build.
Stage release commits by explicit path; never `git add -A` here.

**Open with the owner:** another session was told to fold `UpgradeArsenal/` into this repository with its history and
is asking whether that replaces the older rule that the clone is never pushed. Applying the new key defaults to the
owner's existing Modrinth profile waits for a yes in the key-conflicts session.

**Next:** the owner plays `ToTest/README.md` from the top; results go into `ToTest/Results.md` and failures to the
session that owns the feature.

## Checkpoint 2026-12-04, 04:40: release `v0.1.0-preview3` (older)

`CHANGELOG.md` at the repo root says what changed in this release, what was tested and what is known to be wrong. Keep it
up to date: one section per GitHub release, ending with the modpack files that changed.

**State.** Everything from every session is committed and pushed to `main`. Built at 04:30: `UsableMod/bleachmod-0.1.0.jar`
(25.6 MB, sha1 `77d5f51b…`). The patched Upgrade Arsenal jar is `ModSource/libs/upgradearsenal-1.5.0-bleach.jar` (04:28,
sha1 `943a9039…`), built from the clone's branch `bleach-addons` at `cf1dfcd` (15 commits on `a3592df`; they travel as
`Pack/upgradearsenal/00*.patch` and the bundle). Pack files: `Pack/out/Shonen-Awakening-2.5.0-CurseForge.zip` and `.mrpack`,
attached to the GitHub release with the mod jar.

**Tested (automated only):** `gradlew runGameTestServer` passes all 60 tests beside the pack jars; Upgrade Arsenal's
`runSelfTest` passes every new check (its README has the numbers); `runClient` with `ModSource/run/vfxshots/script.txt`
played all 111 effects without an error. **Nobody has played this build**, and the pack files were not installed through a
launcher.

**New since the 01:35 checkpoint:**
- **Pack integration.** The pack's keys (Z V B N, M, K) drive the Bleach abilities (`client/hud/AbilityKeys.linkPackHud`);
  Reiatsu, form, level and the four technique slots are drawn in the pack's HUD cluster (`client/hud/PackHud`, through
  `AwakenPaths.hud`); the Handbook's 111 quests are a path in the pack's quest screen (`compat/arsenal/QuestBridge`,
  `quest/PackQuests`) and Bleach's own tracker and toasts stand down there; quest rewards are tiered.
- **Charms** in the inventory with a toggle (`client/charm/CharmInventory`, `net/CharmClickPayload`).
- **Terrain marks** (`combat/TerrainMarks`, `WorldDamage`, blocks `spirit_ice` and `spirit_frost`, game rule
  `bleachmod:zanpakuto_terrain`); flash step costs Reiatsu.
- **Site spacing:** placement `bleachmod:apart` (`structure/ApartPlacement`, `SiteApart`); Upgrade Arsenal has the same
  rule for its own sets and counts Bleach's (`StructureApart` in its source). Its caverns are left out on purpose.
- **Loot rule:** Bleach items only in Bleach structures; `tools/check_loot_ids.py` enforces it.
- **Sounds:** 110 synthesized files (`tools/sounds/`), `technique.*` events in `entity/TechniqueSoundEvents`.
- **Held weapons:** all 33 to one standard; glowing parts through the item model type `bleachmod:glowing_model`
  (`client/held/`); `heldkit.GLOW_MODELS` names the four swords that use it.
- **VFX:** 111 kinds; `VfxKind.forRelease(spiritId, bankai)` picks a sword's own release; client commands `/bleachvfx
  play|screen|stats`; the screenshot harness is `client/vfx/VfxShots` (it runs when `run/vfxshots/script.txt` exists:
  delete that file after a run or the next `runClient` is taken over).
- **From other sessions:** all 40 worn armour pieces rebuilt in Blockbench with 4x textures (do not run
  `tools/models/armor/geo_armor.py` to regenerate them; they are listed in `tools/handmade.txt`); NPC and Hollow
  textures repainted (do not regenerate the Hollow textures: `grand_fisher.png` would change); multiblock build pages as
  3D scenes (`client/quest/Build*`); Upgrade Arsenal wildlife, Hunter x Hunter models and ODM gear (in its patches);
  the 100-file extra mod set and the patched Chunks Fade In (`Pack/README.md`).
- `BlockbenchRemake/` holds another session's comparison set. Only its notes and scripts are tracked; `projects/`,
  `resources/` and `pictures/` (130 MB) are git-ignored.

**Next:** play it. Enter a world with the pack files, awaken Reiatsu, and look at the HUD cluster, a release, a terrain
mark and the held swords. Then the audit findings the owner postponed (listed under "Known issues" in the changelog).

## Checkpoint 2026-12-04, 01:35 (older)

Built and load-tested at 01:35: `gradlew runGameTestServer` passed all 35 required tests with the patched Upgrade Arsenal and the pack jars, and `gradlew build` wrote `UsableMod/bleachmod-0.1.0.jar` (7.1 MB). Nothing in this batch has been seen in a played world; the Awaken screen has been seen through Upgrade Arsenal's screenshot harness only (`Design/sheets/awaken/`).

New since the 2026-12-03 batch:
- **Pack bridges**: `compat/arsenal/PathBridge` (the Awaken card is named "Reiatsu", no subtitle), `PlacesBridge` (ten place groups and map icons on the Squads map), Compendium rebuilt (17 chapters, 1586 pages; `tools/compat/build_compendium.py` now fails on any item or creature it cannot file).
- **Boss bars**: a bar per boss in both mods (`client/bossbar/`, `tools/textures/bossbars.py`; Upgrade Arsenal `tools/gen_bossbars.py`).
- **3D held models** for every sword (`tools/models/items/`, lengths in metres in `heldkit.LENGTHS`; Zangetsu is 1.78 m), a rebuilt Hollow mask.
- **Lore books**: own markup, font (`assets/bleachmod/font/lore.json`) and a cover model per book (`tools/books/`).
- **Structures**: Hueco Mundo and Soul Society sites rebuilt (`structure/*Layouts.java`), every site is a `/test` instance (`structure/SiteTest`, `tools/structures/gen_site_tests.py`).
- From other sessions, included here: Urahara's outfit, the passive fish and Hell Butterfly wildlife, the GeckoLib armour rebuild (in progress), new Senkaimon and persimmon textures (in progress), the pack's pending extra mod list and config overrides.
- Fixes: creative tab order (`ModTab` uses `withTabsBefore`; the old call crashed when Bleach's tab was the first modded one), no post-processing warnings when a site is built on loaded chunks (`structure/Builder`).

In progress when this was written (owner feedback of 2026-12-04): both boss bar sets are being redrawn as plain Souls-style bars with nothing on the ends; the Awaken screen goes back to the pack's original cards with animated emblems (Cursed Energy's emblem is approved, the other three are being redrawn); the Seireitei and the Royal Palace are being enlarged; every site is getting more of the mod's own blocks.

Open then (both settled since: the extra mod set is in the build, the patched Chunks Fade In ships): the Vasto Lordes and Soi Fon have one phase, so their released bar art never shows.

## State in one paragraph

**Target pack (owner ruling 2026-12-03): Upgrade Anything 2.5.0 = Upgrade Arsenal 1.5.0.** The build compiles against `ModSource/libs/upgradearsenal-1.5.0-preview.jar` (git-ignored; taken from `overrides/mods` of the 2.5.0-preview CurseForge zip). The mod also runs on 2.4.1 (Upgrade Arsenal 1.4.1: same quest API) and with no Upgrade Arsenal at all. **Load-tested, not play-tested**: the release state of 22:25 passed `gradlew runGameTestServer` alone and with Upgrade Arsenal 1.5.0-preview plus the 12 other pack jars (35 tests, 124 pressure ratings, 111 quests mirrored), and `runClient` reached the title screen with that set. Another session of the owner's entered a world on a dedicated server with the 2.4.1 set (4 dimensions, 17 structures, no errors) and at first could not `/locate` the Hueco Mundo sets with an exclusion zone; on the final pack set all 23 structures locate and generate.

**Two folders.** `C:\Users\angel\Documents\ModPacks\BleachModProject-release` is a git worktree (local branch `release-base`) holding the frozen, tested release state and its jar (`UsableMod/bleachmod-0.1.0.jar`, 22:25); pack files are built from there. Its `References` is a directory junction to this project's `References` (remove with `rmdir`, never recursively). The main folder carries on with polish work; when that is tested it becomes the next release.

Pack files: `python Pack/tools/build_packs.py` (`--check` for a dry run) writes a CurseForge zip and a `.mrpack` to `Pack/out/` from the 2.5.0-preview zip, the Upgrade Arsenal jar in `ModSource/libs`, the bleachmod jar and `Pack/overrides/` (`upgrader-common.toml` rebased on 2.5.0 with 139 bleachmod blacklist ids and value overrides; `bleachmod-balance.toml`). `Pack/README.md` says what a 2.5.0 pack needs. The owner's other session builds and ships the pack files.

**Upgrade Arsenal edits (owner allowed them 2026-12-03).** `UpgradeArsenal/` (git-ignored) is a working clone of the 1.5.0 source on branch `bleach-addons` (one commit, `595b3ca`, on top of `a3592df`). An additive `GuideAddons` API lets the Grand Compendium show Bleach pages: one "Bleach" chapter after Attack on Titan, the rest in groups inside ten of the book's own chapters (60 written pages, 372 item pages, 45 creature pages, generated by `ModSource/tools/compat/build_compendium.py`; outline in `UpgradeArsenal/tools/guide_outline.md`). It travels as `Pack/upgradearsenal/*.patch` plus a bundle; the built jar is `ModSource/libs/upgradearsenal-1.5.0-bleach.jar`. bleachmod feeds it from `compat/arsenal/CompendiumBridge` only when the API exists; `compat/arsenal/PvpBridge` likewise only loads on 1.5.0. Nobody has opened the book in a world.

**Main folder, 22:40 build** (`UsableMod/bleachmod-0.1.0.jar`, 5.35 MB): everything in the release state plus the polish batch below. Load-tested the same way (game-test server alone and with the patched Upgrade Arsenal 1.5.0 plus the 12 pack jars; client to the title screen). Not play-tested.

Polish batch of 2026-12-03 (all compiled, none seen in game):
- Hierro 3D armour (12 parts; 116 parts across 14 sets).
- Worn 3D models for the 12 later charms (all 34 charms covered; weights draw on both shins).
- VFX: `SUMMON_COLUMN`, `SHUNKO_BURST`, `SEKKISEKI_FIZZLE`, `BONE_SPEAR_TRAIL`, rebuilt `ICE_WINGS` (also on Hitsugaya from phase 2), wing mirror fix for `VOLLSTANDIG_WINGS`; callers wired in `combat/Summoning`, `Artifacts`, `PathTechniques`, `entity/NpcMoves`.
- HUD: spiritual pressure icon and technique cooldown pips (`client/hud/SideHud`, `net/CooldownSyncPayload`, hook `CombatHooks.techniqueReadyTimes`). Position against Upgrade Arsenal's bars unchecked; move with the offsets in `HudStyle`.
- Sprites redrawn (sheet `ModSource/tools/preview/audit_redraw.png`): `kan_string`, `exile_key`, `hierro_greaves`, `ginrei_kojaku`, `soul_glove`, six boot icons, three eggs, Kon plush block; pine door cutout and shoji paper translucent by texture alpha; `goods.py` now in `build_all.py`.
- Fixes: original Hollow bait (Peaceful, cooldown); Seele Schneider has 100 durability and wears 20 per Sprenger batch; zabuton sitting (`world/SeatEntity`, renderer in `client/WorldClient`); Garganta arrival outside Las Noches; first-encounter fights persist across a restart; technique side effects only when the hit lands; thrower-less Ginto skips players; `SpiritPressure.pvpAllowed` hook; no rifts, Garganta or Senkaimon inside `upgradearsenal:arcs`.

## How to build and check

From `ModSource`, with `JAVA_HOME` set to `%USERPROFILE%\.jdks\jdk-25.0.5.1+2`:

- Compile check: `.\gradlew.bat compileJava --console=plain -q`
- Full build (copies the jar to `UsableMod\`): `.\gradlew.bat build --console=plain`
- After any lang fragment change: `python ModSource/tools/build_lang.py` (2611 keys at last run)
- Loot and recipe ids: `python ModSource/tools/check_loot_ids.py` (0 problems in 463 files)
- Game tests beside the pack jars: `.\gradlew.bat runGameTestServer --console=plain` (60 tests)
- Pack files: `python Pack/tools/build_packs.py` (`--check` first), then attach `Pack/out/Shonen-Awakening-*` to the release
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
| Full 3D armour: 116 parts across 14 sets (Hierro added in the main folder after the 22:25 release), drawn over the painted layers, with sway | `client/armor/`, `tools/models/armor/` |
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
- Every key ships unbound (ruling 2026-12-03); a chat line on login says where to set them. Sneak + special is the second technique.
- Editing Upgrade Arsenal is allowed; changes travel as a patch (`Pack/upgradearsenal/`).
- Asauchi rates were raised twice (`Design/Structures.md`). Upgrade Arsenal's chests no longer give one (ruling 2026-12-04: Bleach items only in Bleach structures).
- The pack is **Shonen Awakening** by Bands (renamed from Upgrade Anything, 2026-12-04). Releases are named `v0.1.0-previewN`; the mod stays 0.1.0.
- Structures must not stand in clusters, across mods as well (2026-12-04).
- Downloads were approved only for JDK 25, the NeoForge template, Gradle libraries and documentation. Accepting a EULA or starting a real server needs asking.
- The owner stops and redirects often; keep the number of agents modest (the Opus 5-hour limit was hit with five running).

## Open questions for the owner

1. First launch in a dev client: asked, not yet answered.
2. Bankai multiplies the pack's attack bonuses (148 damage a second, 222 masked, against 82 for the pack's best weapon): cap outside bonuses on Zanpakuto forms? (`Design/Balance.md` 13.3)
11. Tag captains, Espada, Privaron and Vasto Lordes `upgradearsenal.boss` for the pack's per-player boss scaling? If yes, lower `npcHealth` / `npcDamage` in `bleachmod-balance.toml` to about 1.15.
12. Should Ceros and other big techniques leave craters (config switch)? Today nothing breaks blocks except Fullbring Soul Pull.
13. Bleach armour and Bankai keep working in the pack's Titan form, and Bleach powers combine freely with cursed energy or Nen: allowed?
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
6. Held models for the remaining sword forms once the style is approved.

## Known loose ends

- **`/test here confirm` on a dedicated server ends in a ServerWatchdog shutdown** ("single server tick took 60.01 seconds"; `GalleryPlan$PlaceStructure.run` calling `level.getChunk` from `GalleryJobs.onTick`): synchronous chunk generation every tick lets the server fall behind. Op-only; singleplayer has no watchdog. Suggested fix: in `GalleryJobs.onTick` skip gallery work while the server is more than about 1 s behind `getNextTickTime()`.
- The pack's `bleachmod-balance.toml` is rewritten on first load ("not correct. Correcting", leaves a `.bak`): values are kept, only the comments differ from the spec. Regenerate the pack copy from a config the game wrote.
- Pack release `v0.1.0-preview2` (2.5.0-preview + patched Upgrade Arsenal + the 22:40 jar) was run on a dedicated server with a real client by the owner's other session: all 23 structures locate and generate, every entity summons and dies cleanly, 216 loot tables roll, travel works. Unseen: the Grand Compendium pages, the HUD and effects by eye, Gigai Charm across a server restart, the 2.4.1 set with this jar.

- First kills and trades made before the quest update do not count toward the new quests.
- The handbook's "how to get" lines omit traders, boss drops and forging.
- In Upgrade Arsenal's quest screen the Bleach path reads 100% (all its steps are optional); completion popups may show twice.
- Bait quests check crafting only.
- Long hair, Soi Fon's braids and Nnoitra's hood may clip during animations (unseen in game).
- Mod soul has no owner skin; the separate `shoji_door` block is still opaque (the screen and pine door are done).
- `combat/RecallTalismanItem` can still teleport out of a pack arc instance; Sekkiseki cuffs bind players regardless of the PvP opt-in.
- Quincy and Fullbringer path-technique cooldowns are not on the HUD; a cooldown cleared by the server without a key press stays on the HUD until it runs out.
- `charms.py` would redraw 12 charm inventory icons from the worn models; the current order in `build_all.py` keeps the hand-drawn ones.
- Lure crafting trick is bypassed by the Crafter block.
- A Privaron tower may overlap a far-out part of Las Noches; the vault chest has no weekly refill.
- Painted armour layers are unchanged under the 3D parts, so the two may overlap in places.
- Bawabawa is 4.4 blocks long with a 1.8 block hitbox.
- Gigai Charm: kept items are lost if the server stops between death and respawn.
- Technique damage numbers in `Design/Zanpakuto.md` are the original design values; `combat/CombatStats.java` wins.
- Hollow looks drawn from memory, unverified against the anime: Hooleer, Runuganga, Acidwire, Shrieker, the four Vasto Lorde.
- Hierro helm and cuirass icons were not redone with the rest of the set.
