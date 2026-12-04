# Changelog

Newest first. One section per release on GitHub. Each section says what changed in the Bleach mod, in the patched
Upgrade Arsenal, and in the pack files, and ends with the list of modpack files that changed since the release before.

The pack files themselves (`.mrpack`, CurseForge zip, the mod jar) are attached to the GitHub release of the same
name: they are over GitHub's 100 MB per-file limit, so they are not in the repository. Everything they are built from
is: `ModSource/` (the mod), `Pack/` (pack overrides, mod list, builder) and `Pack/upgradearsenal/` (the Upgrade Arsenal
changes as patches).

| Release | Date | Pack | Bleach mod | Upgrade Arsenal | Minecraft / NeoForge |
|---|---|---|---|---|---|
| `v0.1.0-preview4` | 2026-12-04 | Shonen Awakening 2.5.0 | 0.1.0 | 1.5.0 + `bleach-addons` (22 patches) | 26.3 / 26.3.0.118 |
| `v0.1.0-preview3` | 2026-12-04 | Shonen Awakening 2.5.0 | 0.1.0 | 1.5.0 + `bleach-addons` | 26.3 / 26.3.0.118 |
| `v0.1.0-preview2` | 2026-12-03 | Upgrade Anything 2.5.0-preview | 0.1.0 | 1.5.0 + Compendium patch | 26.3 / 26.3.0.118 |
| `v0.1.0-preview1` | 2026-12-03 | Upgrade Anything 2.4.1 (PvP) | 0.1.0 | 1.4.1 (stock) | 26.3 / 26.3.0.118 |

The Bleach mod's version number stays 0.1.0 through the previews; the release name tells builds apart.

---

## v0.1.0-preview4 (2026-12-04)

A Bleach player now gets a role by roll, the Hollow is a fourth role, and every power in the pack shares one set of
keys. The Bleach mod's display name is now **Shonen Awakening: Bleach** (mod id `bleachmod` and version 0.1.0 are
unchanged). What to try in the game is in `ToTest/README.md`; the finished pack files are also in `UsableModpack/`.

### Shonen Awakening: Bleach

**Roles**
- Picking the Reiatsu card on the pack's Awaken screen rolls a role: Soul Reaper, Fullbringer, Quincy or Hollow. The
  names spin and land on one, and the player gets that role's item (bound Asauchi, Fullbring Focus, Quincy Cross or
  Bound Mask) and one Fate Die. A Fate Die rerolls to a different role and keeps spirit level and XP.
- `/arsenal reset` clears a Bleach role and its items; `/bleach reset`, `/bleach path` and `/bleach stage` keep the
  pack's card and HUD in step.
- **Hollow role (new).** Three stages (Hollow, Adjuchas, Arrancar) and Resurreccion: claws, Rend, Lunge, Cero, Bala,
  Sonido, Descorrer, Hierro, Gran Rey Cero. Killing Hollows and eating Plus souls feeds the next stage. Items: Bound
  Mask, Sealed Blade, Broken Chain (the way in for a Survival Human, found in Bleach chests). Its own skill branch
  (nine nodes), 14 effect kinds, HUD names and a side chapter of 11 quests, "The Hollow Road". Lesser Hollows ignore
  a grown Hollow, Plus souls flee, Soul Reaper NPCs attack on sight, and a Senkaimon always drops a Hollow into the
  Dangai.

**Keys and combat**
- In the pack, Bleach uses the pack's keys and lists none of its own: Z release, V technique, B step, N mask, M cast
  the marked move, H and Y pick the move, Left Alt the move wheel, K skill tree. Bleach no longer changes any key
  binding by itself. Without the pack it has nine unbound keys of its own.
- Three toggles for Reiatsu users: Empowered Hits (R), guard (`[`; Blut Vene for a Quincy) and Reikaku, the spirit
  sense (J). Each shows a tag under the crosshair and spends Reiatsu.
- Empowered hits have a small effect of their own per power (Soul Reaper, masked, Quincy, Fullbringer, Hollow).
- Big moments: Bankai, Hollowfication, Vollstandig and a boss-tier Cero get a build-up, a hit and an aftermath.
- In Creative every attack of every role is usable for free, picked by the held item; nothing from it counts for
  quests.
- The Hollow Mask is a fitted model on the face, in the head slot and while Hollowfication is on.
- Spiritual pressure no longer presses the pack's friendly NPCs, the player's own summons or pets.

**Skill tree**
- The Bleach skill tree looks like the pack's: a common tree and one branch for the player's role.

**Blocks**
- Decoration set: 96 blocks with 181 recipes (crafting, stonecutter, smelting). Seven banners (the Gotei 13 banner
  steps through the division numerals), hanging scroll, shop signboard, noren curtain, andon lamp, tansu, shelves,
  barrels and jars, lattice and bamboo blind, and stairs, slabs, walls, fences, pillars and tiles for the Seireitei,
  Las Noches, Hueco rock, bone, Quincy, thatch, plaster and Rukon families.

**Structures**
- Bleach's Overworld sites keep further apart and now give way to villages, other vanilla surface structures and
  other mods' structures, not only to each other: a common site keeps about 128 blocks clear and a rare one about
  80. Six rare sets have a tighter grid so they stay findable. Only newly generated chunks follow it.
- `/test structures` builds every site through a Test Instance Block.
- The Menos Rift, a new Overworld site, is in the source but does not generate in this version: it ships with the
  three other planned sites.

**Tooltips and tabs**
- Bleach items read "Shonen Awakening: Bleach" on their last tooltip line.

### Upgrade Arsenal 1.5.0, branch `bleach-addons` (patches `0016` to `0022`, tip `38e28f9`)

- **NPC skins:** every player-shaped NPC (Scouts, Kin residents, the arc characters, the Jujutsu NPCs) wears its own
  skin on one shared model. Compendium previews stand upright and centred.
- **Hooks for other mods' paths:** reset, release, reroll and reveal, so `/arsenal reset` and the Fate Die reach a
  Bleach role.
- **Power keys for every power:** the key group is "Shonen Awakening" with keys named "Power: Move 1" and so on.
  Empowered Hits work for Nen (a flare in the Nen type's colour and a ring) and Heaven's Pact (a dust burst and a
  short shake on a charged swing only); another mod's path gets the move wheel and the marked move.
- **Creative tabs and tooltip label by series:** "Shonen Awakening: JJK", "HxH", "AOT" and "Arsenal" replace the
  single tab.
- **Boss drops:** another mod's bosses scale and give renown but no guaranteed Greed Island card or Void Shards.
- **Giant groves:** small groves of 10 to 20 giant trees, none taller than 40 blocks, in Overworld forests and
  taigas. The Forest of Giant Trees is unchanged.
- **Structures further apart:** 128 and 80 blocks instead of 96 and 64; vanilla surface structures count; deep
  underground places of other mods do not; cavern surface buildings keep clear of other places.

### Pack

- **Key defaults.** A new client mod, Default Options 26.3.0.1, ships key defaults so that no other mod's action sits
  on a power key: JourneyMap's full map on 0, minimap on Ctrl+0, new waypoint on F7; Traveler's Backpack on `]`;
  voice chat on F9; Minecraft's Friends key, Jacaranda, Punchy!'s inspect keys and Spatial GUI's keys unbound. They
  apply on a fresh install; an existing profile keeps its keys.
- **Cristel Lib** is told not to manage the structure grids of `bleachmod` and `upgradearsenal`
  (`config/cristellib/auto_config_settings.json5`); otherwise it freezes the old grids on first launch.
- The extra mod set is 101 files (Default Options added).
- `Pack/tools/build_packs.py` also copies the two pack files to `UsableModpack/`.

### Modpack files changed since preview 3

| File (under `Pack/` unless noted) | Change |
|---|---|
| `tools/build_packs.py` | Copies the finished pack files to `UsableModpack/` and removes older ones there |
| `tools/extra_mods.json` | New entry `default-options` 26.3.0.1 (client only): 101 files |
| `overrides/config/defaultoptions/keybindings.txt`, `options.txt` | New: the pack's key defaults |
| `overrides/config/punchy/triggerable-keybindings.json` | New: Punchy!'s inspect keys unbound |
| `overrides/config/cristellib/auto_config_settings.json5` | New: Cristel Lib leaves the two mods' structure grids alone |
| `overrides/Player-Guide.md`, `overrides/Owner-Notes.md` | Key table, key clashes removed, places keeping apart |
| `upgradearsenal/0016` to `0022-*.patch`, `bleach-addons.bundle`, `README.md` | Seven new patches, tip `38e28f9`; `0001` to `0015` changed only in their "n/22" count line |
| `README.md` | Cristel Lib note |
| `UsableMod/bleachmod-0.1.0.jar` (repo root) | Rebuilt from this release's sources (26.2 MB, sha1 `5903bbf5…`) |
| `UsableModpack/README.md` (repo root) | New: where the finished pack files are |
| `ToTest/` (repo root) | New: what to try in game, one part per session, and a results log |
| Inside the pack file: `overrides/mods/upgradearsenal-1.5.0-bleach.jar` | Rebuilt from `bleach-addons` at `38e28f9` |
| Release files | `Shonen-Awakening-2.5.0-CurseForge.zip`, `Shonen-Awakening-2.5.0.mrpack`, `bleachmod-0.1.0.jar` |

### Tested

All of this is automated; see "Known issues" for what nobody has looked at.

- **Built from the commit, not from the working folder.** Both jars were built in clean checkouts of the committed
  code (Bleach at `9cf3202`, Upgrade Arsenal at `38e28f9`), so other sessions' unfinished work is not in them.
- **Bleach game tests** (`gradlew runGameTestServer`, beside the new Upgrade Arsenal jar and the 12 other pack jars):
  all 60 pass. All four optional hooks into the pack are linked (look, reveal and spinning, reroll, release), none
  missing. 124 pressure ratings, 122 quests mirrored. Site spacing on seed 20261204: 98 Bleach sites without the rule
  (37 pairs too close to something), 69 with it, 0 pairs too close; 45 places of 17 sets of vanilla and other mods
  were in the way. Every Bleach set still places on each of three seeds.
- **Errors in that log:** 21 lines "could not record (or release) the Reiatsu path", each from "Payload
  upgradearsenal:sync may not be sent to the client". The tests' stand-in players have no connection that knows the
  pack's channel; a real client has one. The tests pass because Bleach catches it. Step 4 of "Start here" in
  `ToTest/README.md` shows whether it happens to a real player.
- **Upgrade Arsenal self-test** (`gradlew runSelfTest`): in a clean checkout of the tip `38e28f9`, 3,348 checks pass and
  92 fail (preview 3: 3,343 and 87). Every `apart` check passes: 0 pairs of places too near on three seeds, 520
  without the rules; the mod's own places are 10.4 per square kilometre with the rules and 16.9 without (a world
  with no other structure mods). All 89 `caves` checks pass. Largest failing groups, as before: titans 15, loot 13,
  quests 6, scout_npc 5.
- **Five checks fail that passed at preview 3.** Three failed in both runs made on this tip:
  `wildspawn natural spawn paradis_boar` (no boar spawned by any of five ways), `horror burrowers can be killed` and
  `ice_icefall` (nothing frozen). Two failed in one run and passed in the other: `shifter trials` (known to vary)
  and `ice_frost_calm`. None is in code the spacing patch touches; nobody has looked into the three steady ones.
- **Data checks:** `check_loot_ids.py` 742 files, 0 problems; `check_missing.py --all` 0 missing textures;
  `build_lang.py` 2,901 keys, the committed language file is up to date; `build_packs.py --check` resolves 101 extra
  files, all with CurseForge ids.
- **Pack files:** both archives open cleanly and hold the tested jars (bleachmod 26,201,651 bytes, sha1
  `5903bbf589bfd0d0e27b46fa0edbd05671bc224c`; Upgrade Arsenal 111,319,051 bytes, sha1
  `601d35ccd9ac4f916ccf83da42b075ef5ebbb95b`), 114 files by reference, 3 bundled jars and 15 other override files,
  138 MB each.
- **Not repeated for this build:** the client run through every effect (preview 3). No game client was started on
  these jars.

### Known issues

- **Nobody has played this build**, or any build before it. `ToTest/README.md` lists what to try, starting with
  whether the pack starts at all.
- **Default Options has never been loaded in this pack.** If the pack fails to start because of it, delete its entry
  in `Pack/tools/extra_mods.json` and rebuild.
- **The pack files were not installed through a launcher.**
- **Hollow role:** Hierro has no HUD mark; the Sealed Blade has no 3D held model; a Bound Mask kept in a charm slot
  keeps its whole-mask look at stage 3 until it is moved once; technique cooldowns do not show on the move slots.
- **A place of another mod deep underground** (24 blocks or more below ground) blocks nothing; caverns and a
  flooded cavern's daylight holes still take no part in spacing.
- **Any role** can still finish the Soul Reaper quest "Substitute". `Design/Paths.md` and `Design/Dimensions.md`
  disagree on who passes a Senkaimon.
- **Spacing applies to new chunks only**, and common Bleach sites are about a third as frequent as before in the
  full pack. Structures of two other mods can still stand close together.
- **Upgrade Arsenal: three self-test checks went from pass to fail** since preview 3 and are not explained: no
  Paradis boar spawns naturally, burrowing horrors are left alive, and Icefall freezes nothing. In play: look for
  boars on Paradis, and use the ice technique Icefall on a mob.
- **Giant groves** were not tried in a Terralith world or in the game client.
- **Notes that are out of date:** `Pack/README.md` and a printed note in `build_packs.py` say a pack's `options.txt`
  is ignored on update; the Modrinth App overwrites the player's file.
- **Audit findings not fixed** (owner: not now) are listed in `ToTest/parts/audit.md` as things to confirm in play.
- Everything under "Known issues" of preview 3 still stands unless named above.

---

## v0.1.0-preview3 (2026-12-04)

The pack is renamed **Shonen Awakening** (formerly Upgrade Anything), by Bands. Spiritual Pressure (Reiatsu) is now a
fourth power on the pack's Awaken screen, and the Bleach mod plugs into the pack's keys, quest screen, energy bar,
Compendium and boss bars instead of running beside them.

### Bleach: Soul Reaper

**Awakening and paths**
- Reiatsu is chosen on the pack's Awaken screen like the other powers. The card wakes spirit power only: the
  discipline (Soul Reaper, Quincy, Fullbringer) is still earned in the world. A card-only player does not draw Hollows.
- In the pack, the pack's ability keys (Z V B N, M) drive release, special, flash step and mask; K opens the Bleach
  skill tree. Bleach's own keys still exist and still ship unbound.
- Quincy Cross and Memento no longer consume anything when the path switch is refused.

**Combat and the world**
- Techniques mark the world. Hyorinmaru freezes ground and raises ice spikes that shatter by themselves; Daiguren
  Hyorinmaru raises a field of ice and a pillar; Sode no Shirayuki raises columns and ridges; Getsuga Tensho gouges
  ground and walls; Ryujin Jakka scorches, melts and glasses; Senbonzakura shreds soft blocks and leaves petals;
  Jakuho Raikoben, Hikotsu Taiho, Shinso and Zabimaru leave craters, bores and chips.
- Game rule `bleachmod:zanpakuto_terrain` (default on) switches all of it off. Chests, bedrock, obsidian, protected
  blocks and the mod's generated structures are never touched; marks drop nothing.
- Two new blocks without items: `spirit_ice` (self-shattering) and `spirit_frost` (melting film).

**Quests**
- In the pack, the Handbook's 111 quests appear as a path in the pack's quest screen and Bleach's own tracker and
  toasts stand down, so there is one tracker. Claims pay once; claims made before the change carry over unpaid.
- Quest rewards raised to tiers (10 Kan / 20 XP up to 800 / 1,600), about 25,700 Kan and 60,100 XP over the book.
- The Handbook's build pages show each multiblock as a 3D scene that plays step by step, with a full view.

**Charms**
- The three charm slots are in the inventory: a toggle by the player preview swaps the armour column for the charm
  slots, with ghost hints showing where each charm goes.

**Structures**
- The nine Overworld Bleach sites keep apart from each other (placement type `bleachmod:apart`): rare and progression
  sites are ranked first, and only Hollow Dens and Roadside Shrines give way. Only newly generated chunks follow it.
- Loot rule: Bleach items are found only in Bleach structures, and Bleach chests hold only Bleach and vanilla items.
  The modifiers that put an Asauchi into Upgrade Arsenal's chests are removed. `tools/check_loot_ids.py` enforces it.
- Seireitei and the Royal Palace are much larger; Overworld, Hueco Mundo and Soul Society sites are rebuilt from the
  mod's own blocks. Every site is a `/test` instance.

**Models, textures and effects**
- Every held weapon is a 3D model at real length, rebuilt to one standard: 33 models, several with animated parts
  (Senbonzakura petals, Hakka no Togame mist, Ryujin Jakka flames). Inventory icons redrawn to match.
- Glowing animated parts are drawn at full brightness from every side (item model type `bleachmod:glowing_model`).
- All 40 worn armour pieces are GeckoLib models rebuilt by hand in Blockbench, with detailed textures.
- NPC, captain, Hollow and Vasto Lorde textures repainted in high detail; five Vasto Lorde and Adjuchas models reshaped.
- A boss bar per boss; rebuilt Hollow mask; lore books with their own font and covers.
- Three passive creatures: Hell Butterfly, Spirit Koi, Rukongai Sweetfish (with food and buckets).

**Sound**
- The mod has its own sounds: 110 synthesized files. Hollows, Menos, Adjuchas and Vasto Lorde no longer use ghast
  sounds. 23 technique sounds (`technique.*`) for releases, slashes, ice, fire, petals, Cero and flash step.

**HUD**
- In the pack, Reiatsu, the form and level, and the four technique slots are drawn in the pack's energy cluster and
  Bleach's own bar hides. Quincy and Fullbringer players get a bar too.

### Upgrade Arsenal 1.5.0, branch `bleach-addons` (ships as `Pack/upgradearsenal/` patches)

- **Hooks for other mods' paths:** `AwakenPaths.register / look / opener / keys / hud`, quest steps with extras and
  `Quests.settle`, Compendium pages of other mods, Squads map groups for other mods' places.
- **Awaken screen:** original framed cards with animated emblems. **Boss bars:** one long plain bar per boss.
- **Quest rewards** raised across Jujutsu, Titans, Minecraft, Hunter and boss paths (about 1.5 to 2 times, with gear
  or a relic at chapter ends).
- **Structures keep apart** (placement type `upgradearsenal:apart`): a ranked table, a least distance between any two
  sites, an area cap for common sites, and other mods' sets counted. Wayside ruins, caves and walled homesteads are
  spaced wider. Underground caverns take no part in the rule (they keep plain placement).
- **Loot by theme:** Titan gear and Greed Island cards no longer land in other themes' chests.
- **Wildlife:** eight passive creatures across Jujutsu, Hunter x Hunter and Attack on Titan, with food and buckets.
- **Hunter x Hunter:** the 20 mobs are GeckoLib models with detailed textures.
- **ODM gear:** auto refuel, steadier winch, look steering, a 3D held model.
- **Fix:** shrinking the game window could crash the client through the squad minimap.

### Pack

- Renamed to Shonen Awakening 2.5.0 by Bands; output files are `Shonen-Awakening-2.5.0-CurseForge.zip` and
  `Shonen-Awakening-2.5.0.mrpack`.
- **Extra mod set added:** 100 files (96 mods and 4 resource packs), all pinned on Modrinth and all with CurseForge
  ids. Launchers download them; they are not inside the pack file. No shader pack (see `Pack/README.md`).
- **Patched Chunks Fade In** (fixes a crash with Distant Horizons 3.4.0) is bundled in `overrides/mods`, with its
  patch, source and GPL licence in `overrides/licenses/chunksfadein/`. Client only.
- **Three effects ship switched off:** Spatial GUI's floating inventory, Punchy!'s glow on held items, Jacaranda's
  glow on held items.
- **Personal loot chests look gold and grey again** (added to the release files on 2026-12-04, after first
  publication): Better Block Entities, one of the extra mods, drew chests itself, so Upgrade Arsenal's own look
  (gold = not searched, grey = searched) was lost and every chest looked ordinary. The pack now ships that mod with
  `optimize.chest` off. The loot was per player all along.
- Upgrader blacklist: 153 entries (the pack's 11, three new cursed tools, 139 Bleach ids).

### Modpack files changed since preview 2

| File (under `Pack/` unless noted) | Change |
|---|---|
| `tools/build_packs.py` | Pack name, author and version constants; extra mod set in both formats; refuses a stale mod jar |
| `tools/extra_mods.json` | New: the 100-file extra set (a copy of `extra_mods.pending.json`, sha1 `0400228121…`) |
| `tools/extra_mods.pending.json`, `tools/extra_mods.handoff.json` | The tested list it was made from, and the 2.5.0 handoff's 17 files |
| `overrides/config/upgrader-common.toml` | Rebased on 2.5.0; 153 blacklist entries; three value overrides |
| `overrides/config/bleachmod-balance.toml` | Pack values for the balance multipliers |
| `overrides/config/spatial-gui.json5` | New: Spatial GUI off by default |
| `overrides/config/punchy/punchy_config.json` | New: held-item glow off by default |
| `overrides/config/jacaranda/jacaranda.json` | New: held-item glow off by default |
| `overrides/config/BBEConfig.json` | New: Better Block Entities with `optimize.chest` off, so personal loot chests keep their gold and grey look |
| `overrides/mods/chunksfadein-neoforge-3.0.29-26.3-dh340fix.jar` | New: patched build, client only |
| `overrides/licenses/chunksfadein/` | New: patch, source zip, GPL-3.0 licence |
| `overrides/Player-Guide.md`, `overrides/Owner-Notes.md` | Player guide and owner notes: the shared power keys, quests in one screen, charms, terrain marks, loot by theme, places keeping apart, ODM controls |
| `patched-mods/chunksfadein/` | The patched mod's working files and README |
| `upgradearsenal/0001` to `0015-*.patch`, `bleach-addons.bundle`, `README.md` | Upgrade Arsenal changes on top of 1.5.0: fifteen patches (five in preview 2's tree), tip `cf1dfcd`; that README lists them |
| `docs/Wildlife.md`, `docs/Wildlife-HANDOFF.md`, `docs/wildlife_previews/` | Wildlife spec, handoff and previews |
| `README.md` | Rename, test status, extra mod set, overrides |
| `UsableMod/bleachmod-0.1.0.jar` (repo root) | Rebuilt from this release's sources (25.6 MB, was 7.1 MB: armour textures and sounds) |
| Inside the pack file: `overrides/mods/upgradearsenal-1.5.0-bleach.jar` | Rebuilt from `bleach-addons` (111 MB) |
| Release files | `Shonen-Awakening-2.5.0-CurseForge.zip`, `Shonen-Awakening-2.5.0.mrpack` (138 MB each), `bleachmod-0.1.0.jar` |

### Tested

All of this is automated; see "Known issues" for what nobody has looked at.

- **Bleach game tests** (`gradlew runGameTestServer`, beside the patched Upgrade Arsenal and the 12 other pack jars):
  all 60 pass (charms, awakening, quests, terrain marks, site spacing, every structure). 124 pressure ratings, 111
  quests mirrored. Site spacing on seed 20261204: 100 sites without the rule (11 pairs too close), 90 with it, 0 pairs
  too close; every one of the nine sets still places.
- **Upgrade Arsenal self-test** (`gradlew runSelfTest`, on the committed tip `cf1dfcd`): 3,343 checks pass and 87 fail.
  Every new check passes (spacing on three seeds with 0 pairs too near, quest hooks, ODM, Hunter models, wildlife).
  All 87 failures were failing before this release's work as well (3,250 pass and 90 fail then); none is in a new
  check. `shifter trials` failed in one of the two last runs on a stray item count and passed in the other.
- **Effects in a real client:** the dev client was run through all 111 effect kinds by day, by night and in first
  person, plus 15 screen treatments: 533 screenshots, no errors, no missing sounds, worst frame 22 ms. The run also
  loaded the new item model type, the pack HUD and the sounds without error.
- **Data checks:** `check_loot_ids.py` 463 files, 0 problems; `check_missing.py --all` 0 missing textures;
  `build_lang.py` 2,611 keys; `build_packs.py --check` resolves 100 extra files, all with CurseForge ids.
- **Pack files:** both archives open cleanly and hold the tested jars (bleachmod sha1 `77d5f51b…`, Upgrade Arsenal
  sha1 `943a9039…`), 113 manifest entries each. Rebuilt once after publication for `BBEConfig.json`; same jars.

### Known issues

- **Nobody has played this build.** Everything above was checked by automated tests and unattended client runs. The
  3D held models, the glow on Ryujin Jakka and Senbonzakura, the pack HUD and the new sounds have been loaded in a
  real client without error but not looked at or listened to in play.
- **The pack files were not installed through a launcher.** They are built and their contents checked; the 100 extra
  mods were client-tested by another session before this release's mod jars existed.
- **Spacing applies to new chunks only.** Chunks generated before this release keep their clusters.
- **Rare places can be far.** With the spacing rules a few Upgrade Arsenal places are more than 3,000 blocks from
  spawn on some seeds (detention center, one school, one domain, the giant tree camp). `/locate` for them takes
  longer than before.
- **Effects:** a few first-person release frames are a plain white flash (Quincy, Benihime); the pressure and iris
  screen treatments are barely visible; these kinds were not rebuilt and still use the older look: Restructure,
  Raikoben trail, Zanka heat, ice wings, the Quincy and Fullbringer attacks, the mask and the gates.
- **Sound:** the release sound `technique.shikai` blooms late (about 1.5 s in); a combat sound and an effect cue can
  play together at a few moments. The enchant glint on glowing sword parts is still shaded.
- **Terrain marks:** frosted ice melts only in light; spirit ice that misses its timer falls back to a random tick.
- **Chest look:** the Better Block Entities setting was read from that mod's config and code; nobody has yet seen
  the gold and grey chests come back in play.
- **Loot:** two Seireitei chests name `bleachmod:shihakusho`, which is not an item; the pool never rolls.
- **Audit findings not fixed (owner: not now):** Mastery of the Mask can reach 59 of 60 seconds; Quincy and
  Fullbringer players are locked out of 42 of the 111 quests; the Las Noches vault and the summoning circle can be
  farmed; some recipe ids collide with other mods'.
- **Open decisions:** the Fullbringer's fourth stage; whether the Bleach skill tree moves into the pack's tree screen.
- `gen_tags.py` prints 30 warnings (blocks without a mining tool tag, among them the two new ice blocks).

---

## v0.1.0-preview2 (2026-12-03)

Built from commit `77b969b`. Pack target moved to Upgrade Anything 2.5.0-preview (Upgrade Arsenal 1.5.0).

- **Pack fit:** pressure ratings for 124 pack mobs, handbook quests mirrored into Upgrade Arsenal's quest book with
  crossover steps, Grand Compendium chapters through the first Upgrade Arsenal patch, PvP opt-in respected, nine
  synced balance multipliers with pack values.
- **Mod:** every key ships unbound with a login hint; Handbook with Quests, Lore and Index tabs; spiritual pressure
  icon and cooldown pips; Hierro 3D armour; worn models for all 34 charms; more effects.
- **Tested:** dedicated server with a real client: clean start, four dimensions, all 23 structures generate, every
  entity spawns and dies cleanly, 216 loot tables roll.
- **Known:** `/test here confirm` can trip the watchdog on a dedicated server.

**Modpack files changed since preview 1**

| File | Change |
|---|---|
| `Pack/tools/build_packs.py` | Re-pointed at the 2.5.0-preview base pack; `--check` dry run |
| `Pack/overrides/config/upgrader-common.toml` | Rebased on 2.5.0; 139 Bleach ids blacklisted; value overrides |
| `Pack/overrides/config/bleachmod-balance.toml` | New |
| `Pack/upgradearsenal/` | New: the Grand Compendium addon patch |
| Release files | `Upgrade-Anything-2.5.0-preview-bleach-0.1.0-CurseForge.zip`, `.mrpack`, `bleachmod-0.1.0.jar` |

---

## v0.1.0-preview1 (2026-12-03)

Built from commit `75f3365`. First build: Bleach: Soul Reaper 0.1.0 added to Upgrade Anything 2.4.1 (PvP).

- The mod: Reiatsu and spirit levels, Asauchi growth into a Zanpakuto, Shikai and Bankai, Quincy and Fullbringer
  paths, 20 Hollows, Hueco Mundo and Soul Society, Senkaimon and Garganta travel, 23 structures, the quest book.
- **Tested:** load only (test server start and client title screen beside every pack mod). Nobody had entered a world.

**Modpack files**

| File | Change |
|---|---|
| `Pack/tools/build_packs.py`, `Pack/tools/modrinth_lookup.json` | New: builds both pack formats from the 2.4.1 CurseForge zip |
| Release files | `Upgrade-Anything-2.4.1-pvp-bleach-0.1.0-CurseForge.zip`, `.mrpack`, `bleachmod-0.1.0.jar` |
