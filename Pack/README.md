# Pack side: Shonen Awakening 2.5.7 (formerly Upgrade Anything), by Bands

The pack is now **Shonen Awakening**, version **2.5.7**, by **Bands**. It was renamed from Upgrade Anything (owner
ruling 2026-12-04): it is about awakening one anime power (Cursed Energy, Heaven's Pact, Nen or Spiritual Pressure) and
playing through its worlds and arcs.
- The name, author and version are three constants at the top of `Pack/tools/build_packs.py` (`PACK_NAME`,
  `PACK_AUTHOR`, `PACK_VERSION`).
- The output files are named from them: `Shonen-Awakening-2.5.7-CurseForge.zip` and `Shonen-Awakening-2.5.7.mrpack`.
- The mods Upgrade Arsenal and Upgrader keep their names, and so do mod ids, config files, the folders here and the
  input zips.
- The Bleach mod keeps its own version (0.1.0).

Base pack: Upgrade Arsenal 1.5.0, base file `References/ModPacks/Upgrade-Anything-2.5.0-preview-CurseForge.zip`.
The mod still loads on 2.4.1 (Upgrade Arsenal 1.4.1): the quest bridge only uses API that both versions have, and the
1.5.0-only content (ratings, crossover steps, loot targets) is skipped when its ids are missing.

## Test status

**Nobody has played this pack.** The previous developer's handoff says the 2.5.0 preview was never launched or
play-tested, and what has been checked since is automated. Do not put it on the server until someone has played it.

Release `v0.1.0-preview3` (2026-12-04; bleachmod jar of 04:30, Upgrade Arsenal `bleach-addons` jar of 04:28):
- **Bleach game tests** (`gradlew runGameTestServer`, with the patched Upgrade Arsenal and the 12 other pack jars):
  all 60 pass. 124 pressure ratings, 111 quests mirrored.
- **Upgrade Arsenal self-test** (`gradlew runSelfTest` in its clone): see `Pack/upgradearsenal/README.md`. About 90
  checks fail as they did before any patch; the new ones pass.
- **Real client, unattended** (`gradlew runClient` with a screenshot script): the dev client with the patched Upgrade
  Arsenal loads, joins a world and plays all 111 Bleach effects three ways (533 screenshots, no errors, no missing
  sounds, worst frame 22 ms). This is also the only time this release's HUD, sounds and held models were loaded in a
  client; nobody looked at them in play.
- **The pack files** are built by `build_packs.py` and their contents listed; they were not installed through a
  launcher. The 100 extra mods were client-tested by another session (see "Extra mod set") with earlier mod jars.

Earlier releases:
- `v0.1.0-preview2` (2.5.0-preview, patched Upgrade Arsenal and the 22:40 bleachmod jar) was run on a dedicated
  server with a real client: all 23 Bleach structures locate and generate, every entity summons and dies cleanly, 216
  loot tables roll, travel works.

**Not yet seen by anyone:** the Grand Compendium pages, the HUD and effects in play, the Gigai Charm across a server
restart, the 2.4.1 set with this jar, a dedicated server with this release.

## What a 2.5.0 pack needs from this project

The owner's other session ships the official pack files. It has to add exactly these to the 2.5.0 pack (both formats):

| File | Goes to | Notes |
|---|---|---|
| `UsableMod/bleachmod-<version>.jar` | `overrides/mods/` | Built by `gradlew build`. GeckoLib is already in the pack. |
| `Pack/overrides/config/upgrader-common.toml` | `overrides/config/` (replaces the pack's) | The 2.5.0 file with every line kept, plus the pack's three new cursed tools, the bleachmod blacklist and three value overrides (below). |
| `Pack/overrides/config/bleachmod-balance.toml` | `overrides/config/` | The balance lane's pack values (`npcHealth` and `npcDamage` 1.25, the rest 1.0). |
| `Pack/overrides/Player-Guide.md`, `Pack/overrides/Owner-Notes.md` | `overrides/` (instance root) | The pack's guide for players and notes for the owner. The preview zips had none, so these are new. |
| `Pack/upgradearsenal/` (optional, when it exists) | replaces `overrides/mods/upgradearsenal-1.5.0-preview.jar` | The patched Upgrade Arsenal build (`ModSource/libs/upgradearsenal-1.5.0-bleach.jar`). Without it the preview jar stays. |
| `Pack/tools/extra_mods.json` | manifest / index entries (downloaded, not bundled) | The client-tested extra set: 100 files, in the build since 2026-12-04. A copy of `extra_mods.pending.json`: see "Extra mod set" below. |

The 13 CurseForge mods of the base pack are the same files in 2.4.1 and 2.5.0.

## Client mods and resource packs from the 2.5.0 handoff (`Pack/tools/extra_mods.handoff.json`, kept for reference)

The build reads `extra_mods.json` (the 100-file set below), which holds every project of this file. This file is no
longer read by anything.

The file has one entry per file:
- the pinned Modrinth version (version id, file name, size, sha1, sha512, `cdn.modrinth.com` URL, loaders, game
  versions);
- Modrinth's side flags, licence and whether it may be redistributed;
- which entry requires it;
- the CurseForge `projectID` and `fileID` of the same file, matched by version and size. CurseForge renames `+` to `-`
  in file names.

All 17 entries are client-only (`env: client required, server unsupported`), so the Modrinth-hosted server never
downloads them.

Contents:
- **Mods from the 2.5.0 handoff:** Sodium, Subtle Effects (needs Fzzy Config), Particular Reforged (needs BaguetteLib),
  Visuality: Reforged, Inventory Interactions (needs Inventory Particles and MossyLib), Spatial GUI (needs YACL), Entity
  Model Features (needs Entity Texture Features), Punchy!.
- **Dependency added beyond the handoff:** KotlinLangForge, which Fzzy Config requires.
- **Resource packs:** Fresh Animations 1.11.2 and Hyper Punchy 2.8.
  - They go to `resourcepacks/<file>` in the `.mrpack`.
  - In the CurseForge manifest they are ordinary project/file entries: the launcher puts a texture-pack project (class
    12) in `resourcepacks/`. Prism's CurseForge importer checks exactly that.
  - Nothing switches them on. The pack ships no `options.txt`: one in `overrides/` would replace every player's
    settings on a fresh install and is ignored on update. Players enable both in Options > Resource Packs, and the
    Player Guide says so.
- Hyper Punchy has CurseForge ids in the 100-file set, so the CurseForge zip lists it like the rest and
  `--allow-missing-curseforge` is not needed. It is All Rights Reserved, so it is never bundled in `overrides/`.

## Fallback builder

`python Pack/tools/build_packs.py` (or `--check` to only resolve the inputs). It:
- starts from the 2.5.0 CurseForge zip;
- sets the manifest's `name`, `version` and `author` and the `.mrpack` `name` and `summary` from the constants;
- bundles the Upgrade Arsenal jar from `ModSource/libs` (the `-bleach` build if present, else the preview);
- refuses a bleachmod jar older than the sources;
- adds `extra_mods.json` to both formats and appends those entries to `modlist.html`;
- writes the `.mrpack` only while the base manifest lists the same 13 files that `Pack/tools/modrinth_lookup.json` was
  made from. Otherwise it names the changed mod and skips the `.mrpack`.

## Extra mod set (owner request 2026-12-03, client-tested 2026-12-04)

The owner asked for a 142-entry list (a Fabric pack's list) to be added. The pack is NeoForge 26.3, so only entries
with a NeoForge 26.3 file can go in. `Pack/tools/extra_mods.pending.json` holds the resolved and tested set:

- **100 files, 269 MB:** 96 mods (6 of them libraries the others require) and 4 resource packs. No shader pack.
- Each is a pinned Modrinth file with size, sha1, sha512 and sides. 53 mods also load on a server; 43 mods and the 4
  resource packs are client-only.
- The 2.5.0 handoff's client set (`extra_mods.handoff.json`) is folded in: all of its projects are in the pending
  file, including Visuality: Reforged, Spatial GUI and Hyper Punchy. Where the versions differ the pending file has
  the newer one (Spatial GUI 1.13.2, Particular Reforged 1.6.2, KotlinLangForge for Kotlin 2.5.0).
- **All 100 entries carry a `curseforge` block** (projectID, fileID, file page), so the CurseForge zip lists the
  whole set and `--allow-missing-curseforge` is not needed for it. Looked up 2026-12-04 through `api.cfwidget.com`
  (by slug, or by project id where the slug lookup fails) and CurseForge's own file pages. No project repeats one of
  the base manifest's 13.
  - 98 are the same bytes on both sites (same file name and size; CurseForge renames `+` and `[ ]` to `-`).
  - **Macaw's Paths and Pavings 1.1.1:** CurseForge's file (9068783) is a rebuild, 80 bytes larger. Compared entry
    by entry, only two description strings differ.
  - **Jacaranda:** CurseForge has 1.0.7 (file 9781346), not yet 1.0.8, which reached Modrinth on 2026-12-03. The
    CurseForge zip gets 1.0.7 and the `.mrpack` 1.0.8. It is a client-only mod. Move the `fileID` when 1.0.8 is on
    CurseForge.
  - Both entries say so in `differs_from_modrinth`.

**The set is in the build:** `Pack/tools/extra_mods.json` is a copy of the pending file (sha1 `0400228121…`), and
`build_packs.py --check` resolves 100 files, all with CurseForge ids. To change the set, edit the pending file, test
it, and copy it over `extra_mods.json` again.

| Checked | Result |
|---|---|
| Loader metadata of every jar, against the pack's own jars | No duplicate mod ids, no missing or out-of-range dependencies, no declared incompatibility. |
| Game-test server: the 15 jars of the 2.5.0-preview-bleach profile plus the server-side mods (67 jars, Distant Horizons left out) | Loads, registries and tags clean, all 35 game tests pass, same as the pack alone. |
| Client: the profile jars plus all 96 mods (111 jars), the 4 resource packs enabled | Joins a world and runs 75 s. No crash, no errors beyond the two harmless ones below. |
| Client with the patched Chunks Fade In jar added (112 jars) | Joins a world and runs 90 s, same log. Its Distant Horizons hooks are applied (checked with `mixin.debug.export`). |
| Same client at render distance 6, three in-game screenshots (6 s, 25 s, 80 s after joining) | Terrain runs to the horizon with no gap, hole or flicker where the distant terrain takes over. The fade itself is not visible in stills. |
| Same client with CurseForge's copies of Macaw's Paths and Pavings and Jacaranda (1.0.7) swapped in | Joins a world and runs 60 s. The set of log errors is identical to the run with the Modrinth copies. |

The client runs were unattended, in a flat test world; the picture was checked only in those three screenshots.
Harmless log lines: ModernFix
"No rules matched mixin 'perf.dynamic_resources'" and Inventory Interactions "No physics model for vanilla item" (one
per modded item).

Rules the set follows:

- **No shaders.** Iris 1.11.7 is the only Iris for 26.3. Sodium 0.9.3 and later declare it incompatible, Sodium
  0.9.2 crashes on NeoForge 26.3.0.118, and Distant Horizons 3.4.0 crashes against it
  (`IrisApi.supportsMultiBackend()` is missing). So Iris, Complementary Reimagined and Euphoria Patches are left out
  until a newer Iris exists. A shader set without Distant Horizons (Iris 1.11.7 with Sodium 0.9.3-beta.3) resolves
  on paper but has not been run.
- **Sodium family, current releases:** Sodium 0.9.3, Sodium Extra 0.9.6, Reese's Sodium Options 2.2.6, More Culling
  1.9.2, Better Block Entities 1.4.1. Update them together.
- **Chunks Fade In is not in the pack (owner's decision 2026-12-05: Distant Horizons only).** The Modrinth file
  (3.0.29) crashes on world join with Distant Horizons 3.4.0. A patched build that fixes it is kept in
  `Pack/patched-mods/chunksfadein/` (jar, patch, source, licence, README), but it no longer ships: it was bundled in
  `overrides/mods/` from 2026-12-04 to 2026-12-05 and was taken out with its `overrides/licenses/chunksfadein/`.
  `extra_mods.json` `bundled_builds` is empty.
- **Cristel Lib does not manage our two mods.** It comes with Towns and Towers and writes the structure grid of
  every mod to `config/cristellib/<mod>/structure_placement_config.json5` on first launch; from then on that file wins
  over the data files in the jar, so a changed spacing in a new jar would be ignored on every existing install.
  `overrides/config/cristellib/auto_config_settings.json5` puts `bleachmod` and `upgradearsenal` in `blacklistedMods`
  (the other values are Cristel Lib 3.1.13's defaults). Checked in the game-test run: with the file the new grids of
  the rare Bleach sets take effect, without it the old ones stay.
- **Sounds is client-only.** Modrinth lists it for servers, but it crashes a dedicated server on the first tag load
  (`TagPairHelper.buildCache`, null sound definitions).
- **Distant Horizons** casts the server to `DedicatedServer`, so it cannot run under the game-test server; its server
  half is untested here.
- **First-launch screens players will see:** NeoForge's "mods loaded with warnings" screen and MossyLib's one-time
  announcement. Both are click-through. `showLoadWarnings = false` in `config/neoforge-client.toml` hides the first;
  the pack does not ship that setting.
- **Resource packs are not switched on by the pack** (it ships no `options.txt`): Fresh Animations, its two
  extensions and Hyper Punchy are enabled by the player in Options > Resource Packs.
- **Three effects ship switched off (owner request 2026-12-04).** The files are the mods' own generated defaults with
  only the named keys changed, and the client was run with them (loads, values kept):
  - `overrides/config/spatial-gui.json5`: `enabled: false`. Spatial GUI is the mod that turns the inventory into a
    floating 3D panel and swings the camera to third person when it opens.
  - `overrides/config/punchy/punchy_config.json`: `enableModelPartsGlow` and `enableBlurGlowAtDark` set to `false`.
    That is Punchy!'s emissive glow on the items held in first person.
  - `overrides/config/jacaranda/jacaranda.json`: in `contexts`, `firstPerson`, `particlesFirstPerson` and
    `thirdPerson` set to `false`. Jacaranda draws an outline, glow and halo on enchanted and rare items; this turns
    that off for items in the hand and leaves it on in the inventory, on armour, on dropped items and in item frames.
  - `overrides/config/BBEConfig.json` (another session, owner report 2026-12-04): Better Block Entities' default
    config with `optimize.chest` set to `false`. With it on, that mod draws chests itself and Upgrade Arsenal's
    personal loot chests lose their gold (not searched) and grey (searched) look. Read from the mod's config and
    mixin list; not yet seen in play.
  - Players can turn any of them back on in the mods' config screens. Like every file in `overrides/config`, they
    replace a player's own copy when the pack is installed or updated.
- **Already in the pack, pack version kept:** Terralith, Tectonic (3.0.31, not the 3.1.0 beta), AppleSkin, GeckoLib,
  Resourceful Lib, Friends & Foes, Lithostitched.
- **Held back:** Xaero's Minimap and World Map. The pack ships JourneyMap and Upgrade Arsenal draws its squad markers
  on it; two minimaps would overlap. Owner's choice.
- **No NeoForge 26.3 file (Fabric only on 26.3):** Do a Barrel Roll, InteractiveStuff, Explosive Enhancement, Accurate
  Block Placement Reborn, Fancy World Animations, Held Item Info, Status Effect Bars, Dynamic Crosshair, Wakes,
  Visuality (replaced by Visuality: Reforged), Presence Footsteps, Flashback, Continuity, BetterGrassify, Farmer's
  Delight Refabricated (the original Farmer's Delight has no 26.3 build either), Concurrent Chunk Management Engine,
  FastQuit, Debugify, Better Mount HUD, Mod Menu, EMF Compat: Core, EMF Compat: Not Enough Animations, Fabric API,
  Fabric Language Kotlin.
- **No 26.3 file on any loader:** Better Third Person, Scroll Walk, Tiny Pickup Animation, Obscure Tooltips,
  Highlighter, More Sounds, Seamless Sleep, owo-lib, Villager News.
- **Not on Modrinth under that name:** Afterswing, Snappy Blocks, FluxFrame, PFG, Parvool!, Fasground.

Upgrader prices every registered item, so the new content mods (Macaw's, Waystones, Traveler's Backpack) join its
catalogue at recipe value; nothing of theirs is blacklisted.

## Verdict: can Upgrader upgrade bleachmod items?

Upgrader 1.3.1 is not an in-place upgrade: it is a gamble wheel. The player puts in any item and picks any target item;
the odds are the value ratio; a win **consumes the input and hands out a brand-new default stack of the target**
(`UpgraderMenu.applyResult`: `new ItemStack(target, count)`, no components). Its catalogue is **every registered item** that
is not blacklisted (built-in exclusions are only air, spawn eggs and `upgrader:*`). Items without a recipe are priced by
rarity (common 3, uncommon 150, rare 600, epic 2,500; a diamond is 400). So with no config change every bleachmod item
is both an input and a target, and an uncraftable progression item is buyable for a few diamonds.

Zanpakuto form swapping itself is safe: release, Bankai and Soul Affinity swaps use `ItemStack.transmuteCopy`, which keeps
every component. The danger is only Upgrader making or eating the items.

**Rule:** every earned or uncraftable progression item is blacklisted (input and target both): anything discipline 10
names, anything that grants Imprint, spirit XP, a stage, a form or a path, boss drops, relics, mask trophies, keys, rank
items, endgame-only loot, and items whose meaning lives in components (a blank stack would be broken). Crafted items
(food, tea set, building blocks, ores, Reishi Crystals, bone and spirit-steel tools, ordinary armour, crafted charms, the
baits, Caja Negacion, the sewing kit) stay in the catalogue at the price Upgrader computes. Upgrader has no per-mod or
per-tag blacklist, so the list is by item id; **a new earned item must be added here.**

## Dedicated server (2026-12-05)

A server installed from the CurseForge zip used to stop at start-up: the CurseForge format cannot mark a mod
client-only, so the server got every client mod, and several of them (Zoomify, Punchy, Polytone, Smooth Swapping,
Sounds) touch client classes while loading (`NoClassDefFoundError: net/minecraft/client/KeyMapping$Category` for
Zoomify). Two fixes, both in the release:

- **Server zip.** `python Pack/tools/build_server_pack.py` builds `UsableModpack/<stem>-Server.zip` from the `.mrpack`:
  the mods the index marks for a server (`env.server` not `unsupported`, 66 files plus the 4 bundled jars), each taken
  from a local copy with the index's sha1 or downloaded from its pinned URL and checked against its sha512, plus the
  overrides, `SERVER-README.txt` and `client-only-mods.txt`. `--check` only lists what would go in. It leaves out any
  bundled jar marked `server: unsupported` in `extra_mods.json` (none since Chunks Fade In left the pack).
- **Server .mrpack.** The same script writes `UsableModpack/<stem>-Server.mrpack` for a host that installs from a
  Modrinth pack (Modrinth's server hosting): the index with only the files a server loads (66) and the overrides
  without the client-only bundled jars (Bleach, Upgrade Arsenal and the guard stay). Tested 2026-12-05: installed
  from it as a host would (index files by hash, then overrides), a dedicated server starts.
- **Server guard.** `Pack/overrides/mods/shonen-server-guard-1.0.0.jar` (source `Pack/serverguard/`, built by
  `python Pack/tools/build_server_guard.py`) is an early FML mod-file reader with a higher priority than NeoForge's
  own. On a dedicated server it hands back a jar whose `[[mods]]` id is in its `client-only-mods.txt` (the 43
  client-only mods of `extra_mods.json`) as an empty library, so the mod never loads; on a client it does nothing.
  Rebuild it whenever a client-only mod is added. Tested 2026-12-05: a dedicated server with all 111 mods of the
  CurseForge zip starts, and a client with the full pack joins it (`ToTest/server_guard_join.png`).

Zoomify itself is also out of the pack now (`left_out_after_testing`).

## Overrides

| File | Change | Why |
|---|---|---|
| `overrides/config/upgrader-common.toml` | Rebased on the 2.5.0 file (every line kept). `blacklist`: the pack's 11 entries, the handoff's three new Special Grade cursed tools (`upgradearsenal:kamutoke`, `okkotsu_katana`, `executioner_sword`), then 139 bleachmod ids: every `#bleachmod:zanpakuto` item (Asauchi and all forms), the 20 Hollow masks, Hollow Mask and shard, Hell Butterfly, Garganta Shard, Asauchi Billet, Vasto core and the relics, quest and story keys (exile key, Hogyoku, Espada sigils, Privaron numbers, vault pieces, Pit gong, the Handbook), path items (Quincy Cross, Kojaku, Ginrei Kojaku, Memento, Fullbring Focus, Substitute Badge), Kan (coin, string, ingot), internal items, and since 2.5.0: Tenshintai, Tempering Stone, Name Slip, Converter Core, Pure Reishi Core, Captain's Haori, Lieutenant's Badge, Kenpachi's eyepatch and bells, the Royal Guard robes and Royal Feast, Arrancar uniform, Reforging Pool, Healing Spring, Kakaku Cannon, Temper Plates 1 to 5, hilt wrap, menuki, tsuba, Mod Soul Pill, Gigai Charm, keyed Hollow bait. `valueOverrides`: the pack's entries plus `bleachmod:hollow_fragment=4`, `menos_shard=16`, `adjuchas_fang=50` (plain mob drops, priced near the pack's mob drops). | Discipline 10, one sword per player, path unlocks, the Kan economy, Balance.md finding P1. |
| `overrides/config/bleachmod-balance.toml` | Balance lane's file (not edited here). | Balance.md section 13.4. |
| `overrides/config/friendsandfoes.json` | The owner's file (Friends & Foes 5.0.6 defaults) with four spawn numbers changed: `penguinSpawnMinGroupSize` 4 to 2, `penguinSpawnMaxGroupSize` 8 to 4, `maulerSavannaSpawnWeight` 32 to 10, `maulerBadlandsSpawnWeight` 16 to 10. | Owner request 2026-12-05: passive animals at vanilla rates and in vanilla groups (vanilla farm animals are weight 8 to 12 in groups of 4). Penguins came 4 to 8 at a time; the Mauler outweighed every animal of the savanna (armadillo 10). |

**Animal spawn rates (2026-12-05).** Upgrade Arsenal's own wildlife is fixed in its patch `0031`
(`Pack/upgradearsenal/README.md`). The other animal mods:
- Friends & Foes: config above. Left as they were: crab 14 (2 to 4), moobloom 4 (2 to 4), glare, rascal and barnacle
  (weight 4, alone).
- Untitled Duck Mod: `untitledduckmod-common.toml` has the numbers and they are already vanilla-like (duck weight 6,
  goose 4, both 2 to 4), so no file is shipped.
- Naturalist 2.0.7: no spawn numbers in its config (`naturalist-server.toml` only switches animals off). They are
  fixed in its code (`NaturalistSpawns`): most land animals weight 10, several kinds per biome. That is vanilla-like for
  each animal, and it is the main reason an Upgrade Arsenal animal at weight 1 to 5 was rarely picked.
- Ecologics 2.7.3: no spawn config. Its numbers are data in the jar: squirrel weight 10 (2 to 3) in plains, penguin
  weight 2 (4 to 5) in frozen ocean, frozen river and snowy plains. Changing them needs a data pack; not done.

**Upgrader blacklist.**
- The 2.5.0 handoff asks for `kamutoke`, `okkotsu_katana` and `executioner_sword`. They are now added (2026-12-04),
  right after the pack's 11 entries, in the same `"namespace:id"` form, giving 153 entries.
- The 2.5.0-preview blacklist is still only the first 11 of 2.4.1's 106 Upgrade Arsenal entries. Boss cores, boss
  armour, serums, offerings, lures and the rest are no longer listed. Whether to restore them is the pack owner's call.

## Loot stays with its own theme (mod side, for reference)

Owner ruling 2026-12-04: Bleach items are found only in Bleach structures, and Bleach chests hold only Bleach and
vanilla items.
- The two global loot modifiers that rolled a bleachmod table into Upgrade Arsenal's chests
  (`loot_modifiers/arsenal_common.json`, `arsenal_rare.json`) and their `compat/` tables are removed.
- `python ModSource/tools/check_loot_ids.py` checks every bleachmod loot table for a foreign item id and fails the
  check on one.
- Upgrade Arsenal does the same per theme on its side: Titan gear and Greed Island cards no longer land in other
  themes' chests (see `Pack/upgradearsenal/README.md`).

## Other configs

`upgradearsenal-loot.properties`, `-dungeons`, `-lairs`, `-titans`, `upgradearsenal-guard-synced.toml`: numbers only, no
item ids; nothing to change. `terralith.json`, `tectonic.json`, `lithostitched.json`: bleachmod's biome tags already cover
Terralith. All bleachmod key bindings are unbound by default, so there is no key conflict with the pack.
