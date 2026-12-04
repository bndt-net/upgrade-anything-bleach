# Pack side: Shonen Awakening 2.5.0 (formerly Upgrade Anything), by Bands

The pack is now **Shonen Awakening**, version **2.5.0**, by **Bands**. It was renamed from Upgrade Anything (owner
ruling 2026-12-04): it is about awakening one anime power (Cursed Energy, Heaven's Pact, Nen or Spiritual Pressure) and
playing through its worlds and arcs.
- The name, author and version are three constants at the top of `Pack/tools/build_packs.py` (`PACK_NAME`,
  `PACK_AUTHOR`, `PACK_VERSION`).
- The output files are named from them: `Shonen-Awakening-2.5.0-CurseForge.zip` and `Shonen-Awakening-2.5.0.mrpack`.
- The mods Upgrade Arsenal and Upgrader keep their names, and so do mod ids, config files, the folders here and the
  input zips.
- The Bleach mod keeps its own version (0.1.0).

Base pack: Upgrade Arsenal 1.5.0, base file `References/ModPacks/Upgrade-Anything-2.5.0-preview-CurseForge.zip`.
The mod still loads on 2.4.1 (Upgrade Arsenal 1.4.1): the quest bridge only uses API that both versions have, and the
1.5.0-only content (ratings, crossover steps, loot targets) is skipped when its ids are missing.

## Test status

**The previous developer's handoff says the 2.5.0 preview was never launched or play-tested.** Do not put it on the
server until someone has played it.

What has been verified since (from this project's `HANDOFF.md`):
- **Load-tested** with the patched Upgrade Arsenal 1.5.0 plus the 12 other pack jars:
  - `gradlew runGameTestServer` passed: 35 tests, 124 pressure ratings, 111 quests mirrored.
  - `runClient` reached the title screen.
- **Release `v0.1.0-preview2`** (2.5.0-preview, patched Upgrade Arsenal and the 22:40 bleachmod jar) was run on a
  dedicated server with a real client:
  - all 23 Bleach structures locate and generate;
  - every entity summons and dies cleanly;
  - 216 loot tables roll;
  - travel works.
- **Not yet seen:**
  - the Grand Compendium pages;
  - the HUD and effects by eye;
  - the Gigai Charm across a server restart;
  - the 2.4.1 set with this jar;
  - the client mods and resource packs below (added after that run);
  - Upgrade Arsenal's own 1.5.0 self-test, which has about 90 failing checks, mostly stale expectations (see the
    handoff).

## What a 2.5.0 pack needs from this project

The owner's other session ships the official pack files. It has to add exactly these to the 2.5.0 pack (both formats):

| File | Goes to | Notes |
|---|---|---|
| `UsableMod/bleachmod-<version>.jar` | `overrides/mods/` | Built by `gradlew build`. GeckoLib is already in the pack. |
| `Pack/overrides/config/upgrader-common.toml` | `overrides/config/` (replaces the pack's) | The 2.5.0 file with every line kept, plus the pack's three new cursed tools, the bleachmod blacklist and three value overrides (below). |
| `Pack/overrides/config/bleachmod-balance.toml` | `overrides/config/` | The balance lane's pack values (`npcHealth` and `npcDamage` 1.25, the rest 1.0). |
| `Pack/overrides/Player-Guide.md`, `Pack/overrides/Owner-Notes.md` | `overrides/` (instance root) | The pack's guide for players and notes for the owner. The preview zips had none, so these are new. |
| `Pack/upgradearsenal/` (optional, when it exists) | replaces `overrides/mods/upgradearsenal-1.5.0-preview.jar` | The patched Upgrade Arsenal build (`ModSource/libs/upgradearsenal-1.5.0-bleach.jar`). Without it the preview jar stays. |
| `Pack/tools/extra_mods.json` | manifest / index entries (downloaded, not bundled) | The client-tested extra set. Tested and waiting as `extra_mods.pending.json`; renaming it puts it in the build: see "Extra mod set" below. |

The 13 CurseForge mods of the base pack are the same files in 2.4.1 and 2.5.0.

## Client mods and resource packs from the 2.5.0 handoff (`Pack/tools/extra_mods.handoff.json`, not yet in the build)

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
- **Hyper Punchy is not on CurseForge.** Its CurseForge ids are null, so `build_packs.py --check` lists it as
  "CurseForge: missing" and exits 1.
  - A real build refuses until run with `--allow-missing-curseforge`. That flag leaves Hyper Punchy out of the
    CurseForge zip only; the `.mrpack` keeps it.
  - It is All Rights Reserved, so it cannot be bundled in `overrides/` either.
- A larger, separate candidate set from another session sits in `Pack/tools/extra_mods.pending.json` (100 files,
  client-tested 2026-12-04: Sodium 0.9.3, Distant Horizons 3.4.0, no Iris and no shader pack). The script does not
  read it until it is renamed to `extra_mods.json`.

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
- 14 entries carry the handoff's `curseforge` block (same file, matched by sha1). The other 86 have no CurseForge
  ids yet, so `--check` lists them as "CurseForge: missing" and the CurseForge zip leaves them out.

**To put the set in the build, rename the file to `extra_mods.json`.** Nothing else reads the pending file.

| Checked | Result |
|---|---|
| Loader metadata of every jar, against the pack's own jars | No duplicate mod ids, no missing or out-of-range dependencies, no declared incompatibility. |
| Game-test server: the 15 jars of the 2.5.0-preview-bleach profile plus the server-side mods (67 jars, Distant Horizons left out) | Loads, registries and tags clean, all 35 game tests pass, same as the pack alone. |
| Client: the profile jars plus all 96 mods (111 jars), the 4 resource packs enabled | Joins a world and runs 75 s. No crash, no errors beyond the two harmless ones below. |
| Client with the patched Chunks Fade In jar added (112 jars) | Joins a world and runs 90 s, same log. Its Distant Horizons hooks are applied (checked with `mixin.debug.export`). |

The client runs were unattended, in a flat test world: nobody has looked at the picture. Harmless log lines: ModernFix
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
- **Chunks Fade In is not in the list.** The Modrinth file (3.0.29) crashes on world join with Distant Horizons
  3.4.0. A patched build that fixes it is in `Pack/patched-mods/chunksfadein/` (jar, patch, source, licence, and a
  README with what changed and what was tested). It is GPL-3.0 and not a Modrinth download: to ship it, bundle the
  jar under `overrides/mods` on the client side and ship the patch or source with it. The pending file names it
  under `bundled_builds`; `build_packs.py` does not read that key.
- **Sounds is client-only.** Modrinth lists it for servers, but it crashes a dedicated server on the first tag load
  (`TagPairHelper.buildCache`, null sound definitions).
- **Distant Horizons** casts the server to `DedicatedServer`, so it cannot run under the game-test server; its server
  half is untested here.
- **First-launch screens players will see:** NeoForge's "mods loaded with warnings" screen and MossyLib's one-time
  announcement. Both are click-through. `showLoadWarnings = false` in `config/neoforge-client.toml` hides the first;
  the pack does not ship that setting.
- **Resource packs are not switched on by the pack** (it ships no `options.txt`): Fresh Animations, its two
  extensions and Hyper Punchy are enabled by the player in Options > Resource Packs.
- **Two effects ship switched off (owner request 2026-12-04).** Both files are the mods' own generated defaults with
  only the named keys changed, and the client was run with them (loads, values kept):
  - `overrides/config/spatial-gui.json5`: `enabled: false`. Spatial GUI is the mod that turns the inventory into a
    floating 3D panel and swings the camera to third person when it opens.
  - `overrides/config/punchy/punchy_config.json`: `enableModelPartsGlow` and `enableBlurGlowAtDark` set to `false`.
    That is Punchy!'s emissive glow on the items held in first person.
  - Players can turn either back on in the mods' config screens. Like every file in `overrides/config`, they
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

## Overrides

| File | Change | Why |
|---|---|---|
| `overrides/config/upgrader-common.toml` | Rebased on the 2.5.0 file (every line kept). `blacklist`: the pack's 11 entries, the handoff's three new Special Grade cursed tools (`upgradearsenal:kamutoke`, `okkotsu_katana`, `executioner_sword`), then 139 bleachmod ids: every `#bleachmod:zanpakuto` item (Asauchi and all forms), the 20 Hollow masks, Hollow Mask and shard, Hell Butterfly, Garganta Shard, Asauchi Billet, Vasto core and the relics, quest and story keys (exile key, Hogyoku, Espada sigils, Privaron numbers, vault pieces, Pit gong, the Handbook), path items (Quincy Cross, Kojaku, Ginrei Kojaku, Memento, Fullbring Focus, Substitute Badge), Kan (coin, string, ingot), internal items, and since 2.5.0: Tenshintai, Tempering Stone, Name Slip, Converter Core, Pure Reishi Core, Captain's Haori, Lieutenant's Badge, Kenpachi's eyepatch and bells, the Royal Guard robes and Royal Feast, Arrancar uniform, Reforging Pool, Healing Spring, Kakaku Cannon, Temper Plates 1 to 5, hilt wrap, menuki, tsuba, Mod Soul Pill, Gigai Charm, keyed Hollow bait. `valueOverrides`: the pack's entries plus `bleachmod:hollow_fragment=4`, `menos_shard=16`, `adjuchas_fang=50` (plain mob drops, priced near the pack's mob drops). | Discipline 10, one sword per player, path unlocks, the Kan economy, Balance.md finding P1. |
| `overrides/config/bleachmod-balance.toml` | Balance lane's file (not edited here). | Balance.md section 13.4. |

**Upgrader blacklist.**
- The 2.5.0 handoff asks for `kamutoke`, `okkotsu_katana` and `executioner_sword`. They are now added (2026-12-04),
  right after the pack's 11 entries, in the same `"namespace:id"` form, giving 153 entries.
- The 2.5.0-preview blacklist is still only the first 11 of 2.4.1's 106 Upgrade Arsenal entries. Boss cores, boss
  armour, serums, offerings, lures and the rest are no longer listed. Whether to restore them is the pack owner's call.

## Bleachmod loot in Upgrade Arsenal's chests (mod side, for reference)

Two global loot modifiers (`data/bleachmod/loot_modifiers/arsenal_common.json` and `arsenal_rare.json`, type
`neoforge:add_table`, loaded only when `upgradearsenal` is loaded) roll an extra bleachmod table into Upgrade Arsenal's
chests. All targeted tables exist in 1.5.0. Ids that a pack lacks (the HxH chests on 2.4.1) simply never match.

| Table | Upgrade Arsenal chests | Rolls (each independent) |
|---|---|---|
| `bleachmod:compat/arsenal_common` | caves (`cave_*`), `common`, cursed sites and schools, `sunken`, Titan towns, and since 1.5.0 the Hunter x Hunter sites `hxh_chimera_nest`, `hxh_exam_site`, `hxh_greed_island`, `hxh_heavens_arena`, `hxh_hunter_hq`, `hxh_meteor_city`, `hxh_whale_island` | Reishi Crystal 35% (1-2), Spirit Thread 15%, Soul Candy 20% (1-2), a history book 6%, Name Slip 3%, Asauchi 8% |
| `bleachmod:compat/arsenal_rare` | cleared-site rewards, the five lairs, `malevolent_shrine`, `rare`, `titan_vault`, and since 1.5.0 the boss sites `hxh_gorteau_palace`, `hxh_troupe_hideout`, `hxh_yorknew_auction`, `hxh_zoldyck_estate` | Reishi Crystal 60% (2-4), Spirit Thread 35% (1-2), Tempering Stone 15%, a history book 15%, Name Slip 8%, Asauchi 20% |

Jujutsu High, the Gojo rooftop, Tokyo street, Kyoto gate, the Scout HQ, Kin settlements, Domain dungeons and the arc
instances have no loot tables (arc and Domain rewards are given in code), so nothing is added there and no arc-exclusive
reward is touched.

## Other configs

`upgradearsenal-loot.properties`, `-dungeons`, `-lairs`, `-titans`, `upgradearsenal-guard-synced.toml`: numbers only, no
item ids; nothing to change. `terralith.json`, `tectonic.json`, `lithostitched.json`: bleachmod's biome tags already cover
Terralith. All bleachmod key bindings are unbound by default, so there is no key conflict with the pack.
