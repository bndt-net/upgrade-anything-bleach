# Upgrade Arsenal: bleach-addons

Thirty-two patches on top of Upgrade Arsenal 1.5.0 (`main` at `a3592df`), branch `bleach-addons` (tip `3574477`,
2026-12-05). Some are additive hooks that Bleach: Soul Reaper uses (with nothing registered, Upgrade Arsenal behaves as
before); the rest change the pack's own look, quests, structures and creatures. The patches carry their textures and
models, so they are large (about 23 MB together; `bleach-addons.bundle` is 13 MB).

The jar is `ModSource/libs/upgradearsenal-1.5.0-bleach.jar` (git-ignored, 112 MB, built 2026-12-05 07:41 with a clean build of the working tree whose source is the tip `3574477` (patches 0031 and 0032 are in it; a second build of the committed tip gave the same sha1), sha1 `a5ae11079c3d9a4179356f0be3e8822c2dcef716`). `Pack/tools/build_packs.py` puts it in both pack files.

| Patch | What it does |
|---|---|
| `0001` | **GuideAddons**: pages of other mods in the Grand Compendium (below) |
| `0002` | **AwakenPaths**: paths of other mods in the awakening (below) |
| `0003` | Boss bars: a designed bar per boss, drawn by `tools/gen_bossbars.py` (redrawn by `0006`) |
| `0004` | Awaken screen: animated emblems, painted card backdrops, no subtitles (cards restored by `0007`) |
| `0005` | Pack integration: Compendium chapter and synonyms for addon pages, Squads places and map icons for other mods' structures, structure rates from one table, the Scaling hooks (below), names for sixteen structures |
| `0006` | Boss bars redrawn: one long plain Souls-style bar per boss, nothing on the ends |
| `0007` | Awaken screen: back to the original framed cards, keeping the animated emblems |
| `0008` | Outside paths: K opens the path's own skill screen (`AwakenPaths.opener`), the ability keys reach its mod (`AwakenPaths.keys`) |
| `0009` | Quests: richer rewards on the Jujutsu, Titans, Minecraft, Hunter and boss paths; steps of other mods' paths can carry an extra reward; `Quests.settle` marks a step as paid without paying |
| `0010` | Loot by theme: Titan gear and Greed Island cards no longer land in other themes' chests |
| `0011` | **Structures keep apart**: placement type `upgradearsenal:apart` (below) |
| `0012` | `AwakenPaths.hud`: another mod's energy bar, label and four slots in the pack's HUD cluster. Fix: the squad minimap no longer crashes the client when the window is made very small |
| `0013` | ODM gear: auto refuel from a canister in the inventory, steadier winch, look steering, 3D held model |
| `0014` | Hunter x Hunter: the 20 mobs as GeckoLib models with detailed textures (`tools/hxh_models/`) |
| `0015` | Wildlife: eight passive creatures (Jujutsu, Hunter x Hunter, Attack on Titan) with food and buckets (`Pack/docs/Wildlife.md`) |
| `0016` | Player-shaped NPCs wear their own skins on one shared player model (`ClientNpcModel`); Compendium previews stand upright and centred |
| `0017` | Outside paths: reset, release, reroll and reveal hooks on `AwakenPaths`; `/arsenal reset` and the Fate Die reach another mod's role |
| `0018` | Power keys for every power: Empowered Hits for Nen and Heaven's Pact, the move wheel and selected move for outside paths (`ClientOutside`), key names by power |
| `0019` | Creative tabs and the tooltip label by series (JJK, HxH, AOT, Arsenal), from `series.json` (`Series`, `ClientSeriesLabel`, `tools/series_report.py`) |
| `0020` | Boss drops: another mod's bosses scale and give renown but no guaranteed Greed Island card or Void Shards |
| `0021` | Giant groves: small groves of giant trees (40 blocks at most) in Overworld forest biomes (`GiantGroveFeature`, biome modifier `giant_groves`); the Forest of Giant Trees is unchanged |
| `0022` | Structures further apart: 128 / 80 blocks instead of 96 / 64; vanilla surface structures count; deep places of other mods do not; cavern surface buildings keep clear of other places (`StructureApart`, `StructureApartTest`, `CavernStructure`) |
| `0023` | Three new structures: Yasohachi Bridge (Jujutsu Kaisen, a Grade 2 cursed site: `DungeonBuildBridge`, a row in `DungeonKind`), Kite's Survey Camp (Hunter x Hunter, peaceful: `HxhDesigns4`, a row in `HxhSite`) and the Cadet Corps Training Ground (Attack on Titan, a template built by `tools/cadet_ground.py`); all three in the keep-apart list, on the squad map and in the rate check |
| `0024` | **AwakenPaths.reveal** with names and icons: an outside path's roll plays the pack's card reel (`Net.Reveal`, `ClientUiRevealScreen`); the six-argument `reveal` delegates to it. Test screen `ui screen reveal_outside [0-3] [plain]` |
| `0025` | Inventory: the Guide and Quests buttons hide while the recipe book's tabs would cover them (GUI widths 379 to 464) |
| `0026` | **Outside paths count**: `Progress.level(ServerPlayer)` is `Scaling.level` for a holder of an outside path and is what arcs, Domains, level quests, the arena, veils, habitats, relic gates and Dabura read; `AwakenPaths.renown` hands reward renown (not kill renown) to the path; `AwakenPaths.sightOutput` gives Cursed Sight their number; `Protect.guard` keeps techniques, craters and explosions off another mod's blocks. New Game Plus still refuses an outside path |
| `0027` | Live-check fixes: `/titan spawn` works again (`TitanMobs` no longer adds a Titan twice), and a button label wider than its button is drawn smaller (`ClientUiScreen.button`; the Artifacts screen's Enhance buttons) |
| `0028` | Wildlife: eight more passive creatures. Hunter x Hunter: Bubble Horse, Hemotropic Butterfly, Small-billed Swan and Fisher Bird. Attack on Titan: Okapi and Paradis Gull. Jujutsu Kaisen: Kogane and Takeru. Each has a GeckoLib model, a spawn egg, drops and natural spawns (`Wild7Hxh`, `Wild8Aot`, `Wild8Jjk`, `tools/wild7_hxh`, `tools/wild8`; `Pack/docs/Wildlife.md`) |
| `0029` | **Nen hits every creature**: damaging Nen moves hit neutral and passive mobs, villagers and animals as well as hostiles (`Nen.targets`, `Nen.aim`; the caster, pets, allies, armour stands and players outside PvP are spared), and moves that strike or blast into the world leave a crater sized to their power (`Nen.impact`, within `blockDamage` and `Protect`). Puppets, smoke soldiers, healing and sensing keep their old picks. `NenTest` check `passives_hit` |
| `0030` | **No Empowered Hits tag**: the HUD no longer shows the fists tag (energy, Nen or pact) for an empowered strike, at the owner's request; `ClientPunch.render` draws only the REINFORCED and PVP tags, and Bleach's `PackHud` reads only those two |
| `0031` | **Wildlife at vanilla spawn rates** (owner report: the modded animals rarely spawn, and come in clusters). Weights and groups like vanilla farm animals: Paradis Boar 10, Wall Stag 8, Great Stamp 8 (2 to 3), Mountain Ram 6, Crane 6, Okapi 6, Bubble Horse 5, Foxbear 2; crows land 2 to 4 at a time. `WildHerd`: the caps that count animals saw nothing at chunk generation (a `WorldGenRegion` has no entities), so they now also count the spawns remembered from this session; boar, ram, stag and crane get a cap for the first time (4 within 32 blocks), Great Stamp and Small-billed Swan go from 6 to 4 within 48. `WildSpawnTest` covers all 21 wild animals; `-Pselftest.only=spawns` runs the spawn checks alone. Numbers below |
| `0032` | **Districts generate with their shifter altar**: the altar of a Fallen District was put on its square by a server tick when a player came near (the one block of a structure that was placed into an already loaded chunk); `TownPiece.altar` now places it with the chunk. `ShifterDistricts.furnish` stays for districts of older worlds. Every other structure of the mod was already real world generation (see `ToTest/parts/worldgen-structures.md`) |

Patches 0016 to 0022 were committed on 2026-12-04 between 10:40 and 11:10 from the working tree of several sessions.
Patches 0023 to 0029 were committed later that day and are after `v0.1.0-preview4`; the self-test below has not been
run on them. Patches 0028 and 0029 have not been run in the game either. Patch 0030 (2026-12-05) was built into the jar but not run in the game. Patch 0031 (2026-12-05) passed the self-test below and is in the jar; nobody has
looked at it in the game.

## Self-test (2026-12-05, tip `ffcded1`, working tree; the source edits of patch 0032 may already have been in it)

`gradlew runSelfTest`: **3,373 pass, 91 fail** (`SELFTEST DONE pass=3373 fail=91`). No `wildspawn`, `wild*` or
`spawnfix` check fails. The 91 are the older groups (titans 15, loot 14, quests 6, scout_npc 5 and smaller ones).
Run again at the committed tip `3574477` (patch 0032): the same 3,373 pass and 91 fail; `towns district for Scouts`
(altar generated with the district) and all 20 `apart` checks pass.

`gradlew runSelfTest -Pselftest.only=spawns` runs only the spawn checks (34 checks, under two minutes).
The self-test sometimes does not start at all: the game-test server stops as soon as its one game test has passed,
and now and then that is before the self-test's 40-tick delay is over. The log then has no `SELFTEST` line; run it again.

Natural spawning, before and after patch 0031 (`WildSpawnTest`: 11 biome sites of 25 chunks, each generated 200
times with the animals cleared in between, so 55,000 chunk generations; animals placed):

| Animal | Weight (group) before | after | Placed before | after | Biggest herd within 32 blocks before | after |
|---|---|---|---|---|---|---|
| Paradis Boar | 4 (2 to 4) | 10 (2 to 4) | 156 | 415 | 4 | 4 |
| Wall Stag | 4 (2 to 4) | 8 (2 to 4) | 293 | 422 | 6 | 4 |
| Mountain Ram | 4 (1 to 3) | 6 (2 to 3) | 258 | 440 | 5 | 5 (4 within 16) |
| Great Stamp | 5 (2 to 4) | 8 (2 to 3) | 30 | 37 | 3 | 3 |
| Crane | 3 (1 to 3) | 6 (1 to 3) | 194 | 243 | 4 | 4 |
| Bubble Horse | 3 (1) | 5 (1 to 2) | 20 | 39 | 1 | 2 |
| Okapi | 4 (1 to 2) | 6 (1 to 2) | 0 | 1 | - | 1 |
| Foxbear | 1 (2) | 2 (2) | 16 | 19 | 2 | 2 |
| Small-billed Swan | 6 (2 to 4) | same, cap 6 to 4 | 87 | 71 | 6 | 4 |
| Takeru | 2 (2 to 3) | same | 36 | 20 | 3 | 2 |
| for comparison: pig | 10 (4) | | 1,031 | 822 | 10 | 8 |
| sheep | 12 (4) | | 1,283 | 1,025 | 9 | 11 |
| cow | 8 (4) | | 685 | 515 | 8 | 6 |
| chicken | 10 (4) | | 1,016 | 901 | 12 | 11 |

- All creatures placed: vanilla 5,114 and wild 1,090 before; vanilla 4,108 and wild 1,714 after. The vanilla animals
  give up about a fifth, because the biome lists are shared.
- The Great Stamp and the Okapi stay low in this sample for reasons the patch does not touch: only two sites list
  the Stamp (taiga, where half of all columns are refused for every animal, and swamp), and in the jungle only one
  column in ten has room for any ground animal (pig 10%, okapi 7%).
- The "fit" lines of the log show that each wild animal finds a place about as often as the vanilla animals of the
  same biome (plains: pig 65%, boar 65%, stag 64%; taiga: pig 32%, Great Stamp 29%; swamp: pig 41%, Great Stamp 35%).
- Birds and insects come from the per-tick spawner and did not change (crow 197 and 187 by day in one minute per
  site, firefly 1,014 and 946 by night).
- `wildspawn natural spawn paradis_boar`, failing in the 2026-12-04 run below, was not a broken spawn: that run made
  each chunk four times, a boar group was 7% of the picks in two biomes, and none happened to be drawn. It passes
  now (415 placed; before the patch, with the larger sample, 156).

## Self-test (2026-12-04, tip `38e28f9`, clean checkout)

`gradlew runSelfTest`: **3,348 pass, 92 fail** (`SELFTEST DONE pass=3348 fail=92`).

- Every `apart` check passes (20 checks; 0 pairs too near on three seeds, 520 without the rules) and all 89 `caves`
  checks.
- Failing now and passing at `cf1dfcd`, in both runs made on this tip: `wildspawn natural spawn paradis_boar`
  (worldgen 0, chunkgen 0, tick day 0, tick night 0, creature cycle 0), `horror burrowers can be killed` (2 or 3
  left) and `ice_icefall` (spikes hit, frozen 0). Not looked into. In one run of the two: `shifter trials` (the
  Colossal trial not won) and `ice_frost_calm`.
- The other failures are the ones listed below for `cf1dfcd`.

## Self-test before patches 0016 to 0022 (2026-12-04, tip `cf1dfcd`)

`gradlew runSelfTest`: **3,343 pass, 87 fail** (`SELFTEST DONE pass=3343 fail=87`). Before patches 0009 to 0015 the
same run gave 3,250 pass and 90 fail.

- Passing and new: every `apart` check (0 pairs too near on three seeds), `quest hooks`, `quest rewards`, `titans odm auto refuel` and `control`, `hxh models`, `wild6jjk one punch`.
- All 87 failures were failing before these patches as well (stale expectations in the 1.5.0 source: titans 15,
  loot 13, quests 6, scout_npc 5 and smaller groups). `nen cursed_womb` fails with a different gift name each run.
- `shifter trials` is not steady: it failed in the run before this one on its item count only (the Colossal trial was
  won, paid and marked, but one more dropped item lay near it than the check expects) and passed in this one. Not
  looked into further.

## What 0011 does (structures keep apart)

- All structure sets of the mod except the caverns use `upgradearsenal:apart`: the same fields and grid as
  `minecraft:random_spread`, plus two rules worked out from the seed and the terrain alone (`StructureApart`).
- **Distance:** every set has a rank (a line in `StructureApart.TABLE`) and a half width. A place is built only if no
  place of a higher-ranked set that is really built stands within `max(96, half + half + 48)` blocks (rare places give
  way at `max(64, half + half + 24)`).
- **Area:** a common place (from `jjk_places` down) is also not built where 4 places of the pack already stand within
  256 blocks.
- **Other mods:** every random-spread set of another mod's namespace counts and never gives way. Bleach's ten
  Overworld sets are in the table with their own widths; an unknown mod's set counts with a half width of 24.
  Terralith's two deep underground sets are ignored. Vanilla sets take no part.
- **Caverns** (`upgradearsenal:caves`) keep plain `random_spread`: they are underground, and as the lowest line of the
  table nearly all of them gave way, which made `/locate` for a cavern run for minutes.
- Wayside ruins, caverns and walled homesteads are spaced wider (22/9, 24/12, 24/10 chunks).
- Measured by the self-test over 50 km2 on three seeds: 16.9 places per square kilometre before, 11.8 after; 321
  pairs nearer than the table allows before, 0 after; every set still places.
- Only chunks generated from now on follow the rules. The first time an area is asked about, the rules work out every
  candidate in reach (about 2 s of worldgen-thread time per square kilometre); answers are remembered.

## The three hooks Bleach uses

1. `0001` **GuideAddons**: another mod adds its pages to the Grand Compendium, inside Upgrade Arsenal's own chapters
   where one fits and in chapters of its own otherwise. Bleach adds one chapter, "Bleach", next to Jujutsu and Attack on
   Titan; its armor, tools, food, ores and forge, Hollows, bosses and places sit in the book's existing chapters, after
   Upgrade Arsenal's pages, under groups that name the series.
2. `0002` **AwakenPaths**: another mod adds its ability path to the awakening, and a player holds one path in the pack.
   Bleach adds "Reiatsu" (Soul Reaper, Quincy, Fullbringer or Hollow, rolled) next to Cursed Energy, Heaven's Pact and Nen.
3. **Scaling** (in `0005`): another mod's path counts as strength, so the mobs of the whole pack grow for its players as they do
   for Upgrade Arsenal's own, and the other mod can give its own mobs the same buff. Bleach reports a Soul Reaper's
   spirit level and stage as Upgrade Arsenal levels, buffs its Hollows from Upgrade Arsenal's numbers and marks its
   bosses as Upgrade Arsenal bosses.

## What 0001 changes

- New class `com.upgradearsenal.GuideAddons`.
- `GuideData` and `GuideBook` look up an item's own namespace instead of assuming `upgradearsenal`.
- An addon's topic, item (in `items` or `patterns`) or creature may name one of Upgrade Arsenal's chapters by id
  (`start`, `metals`, `tools`, `armor`, `arsenal`, `jujutsu`, `curses`, `bosses`, `titans`, `structures`, `commands`)
  as its home. There the addon's groups come after Upgrade Arsenal's (in the order of the addon's own `groups` list for
  that chapter id), and in a group both use the addon's pages come after Upgrade Arsenal's. Creatures join the
  bestiary chapters (`curses`, `bosses`) the same way.
- An addon's own chapters are placed after Upgrade Arsenal's last series chapter (`"series": true` in its
  `guide/topics.json`, now set on Jujutsu and Attack on Titan), not after everything.
- Safe by construction: an unknown chapter id sends the page to the addon's fallback chapter and logs a warning once
  (`GuideTest` reports it); an addon cannot replace or remove a page of ours (chapter ids, topic ids and keys we use
  stay ours; it lists only items and creatures of its own namespace). Search, the index, back-links, the previous and
  next links, "uses" pages and the home counters (items, creatures, pages per chapter) count what is in the book, so
  without the addon its pages and their share of every count are simply gone. The book keeps no read or completion
  progress.
- The item page names the addon's mod next to its group, as `ClientGuideUses` already did. `GuideTest` also checks the
  addon's links and creatures.
- About 310 changed lines in 6 Java files (`GuideAddons`, `GuideData`, `GuideBook`, `GuideTest`, `ClientGuideUses`,
  `ClientGuideScreen`) and `guide/topics.json` (two `"series": true`). No new dependencies.
- If no addon registers, the book is exactly as before: same chapters, same order, same page keys, so saved pages and
  links still work.
- An addon whose data names Upgrade Arsenal chapters, run against an older `GuideAddons` (before chapter homes), still
  works: those pages fall back to the addon's own chapter.
- The Upgrader's "win it" line still comes from the live catalog for every item. The written Upgrader line in "How to
  get it" only shows for an addon item if the addon's own `sources.json` has a `default` list. Bleach has none.
  Recipe pages work for every namespace.

## What 0002 changes

- New class `com.upgradearsenal.AwakenPaths`. New saved field `PlayerData.outside` (`outside_path`, copied on death).
  The client learns it from an `Ext.extra` line (`outside_path=<id>`): no new payload, protocol unchanged.
- While an outside path is a player's only path, Upgrade Arsenal's own paths are refused (Awaken screen, the retired
  scrolls, `Nen.awaken` without wipe) with a message naming it. The confirm-then-wipe switch items (Cursed Womb,
  Hunter's Awakening, Wing at Heavens Arena and in the Hunter quest) now also warn about and end the outside path.
  Commands stay unrestricted. `/arsenal reset <player>` clears our path and also ends an outside path: it runs that
  path's own wipe (as the switch items do), then clears the stored outside id, so a mod that still counts the player as
  awakened does not hand the path straight back.
- Awaken screen: each outside path is a button in a row under the three cards ("Also in this pack:"). Choosing it opens
  a plain card drawn with the screen's own helpers (panel frame, colour tint, the icon item, text; no painted art) and
  the usual confirm panel. A player whose path is an outside one sees that card when they press the path key.
- "Press K to awaken" refusals (`Arts`, `SkillTree`, `Ascension`, `TreeCommon`, `Domains`, `Reinforce`, `Sight`,
  `Punch`, the Fate Die) tell an outside-path player their path instead; the login reminder skips them.
- A player who holds one of ours and an outside path (worlds from before) keeps both; the switch items then only wipe ours.
- About 310 changed lines in 17 files. No new dependencies.

## What the Scaling change does

- `Scaling` only (and its self-test `ScalingTest`). About 100 added lines. No new dependencies, nothing saved, protocol
  unchanged.
- The model itself is unchanged. Strength S = level + gear (0 to 10: +1 per 4 extra max health, per 5 armour, per 4
  toughness) + 5 per New Game Plus tier. Every hostile mob (`Mob` and `Enemy`, not a boss, not an ally, pet, prop or
  minion) is buffed once, a tick after it appears and never when loaded from disk, from the nearest player within 128
  blocks: max health +4.1% per S (cap +123%, +41% per tier), attack +3% per S (cap +90%, +30% per tier), armour + S / 10
  (cap 4 + tier), knockback resistance + S / 100 (cap 0.3). A mob carrying the tag `upgradearsenal.scaled` is skipped
  (the module adds the tag itself when it judges a mob). Bosses (tag `upgradearsenal.boss`, Disasters, the dragon, the
  Wither) are never buffed: per person, a boss hits a player g times as hard and takes 1 / g of that player's damage,
  g = 0.6 at S 0, 1.0 at S 15, 1.83 at S 40, x (1 + 0.12 per tier), always within 0.6 to 3.0. Grade-weighted spawns
  lean toward the player's grade. Kills pay renown from the unbuffed health.
- New: `Scaling.addStrength(id, levels)`. The module's level for a player is now `Scaling.level(p)`: the player's own
  level or the highest answer of a registered mod, whichever is higher (never the sum: a player holds one path), at
  most 30. It feeds all three rules: the mob buff (`strength`), the boss factor (`bossFactor`) and the grade-weighted
  picks (`power`, whole levels). An addon that throws is logged and skipped; NaN and negative answers count as 0.
- New: `Scaling.buffAt(level, pos)` returns the buff a hostile mob appearing there would get right now
  (`Scaling.Buff`: strength, health, damage, armor, knockback), or null (nobody near, no strength, module off). For a
  mod whose mobs deal damage that does not come from the attack attribute: it keeps `upgradearsenal.scaled` on its
  mobs from the start, asks once, a tick after the mob joins, and applies the numbers itself. `apply` uses the same
  record, so the two can never differ.
- `ScalingTest` checks: no addon changes nothing; own level wins when higher; an outside path raises strength, boss
  factor and grade; part levels; the cap at 30; nonsense ignored; a failing addon skipped; a path worth 20 equals a
  level 20 player of ours; `buffAt` equals what a zombie gets; a mob tagged from the start is left alone; the off
  switch.

## Apply it on the other machine

Either of these:

```
git checkout -b bleach-addons main
git am 00*.patch
```

```
git pull bleach-addons.bundle bleach-addons      # needs a3592df in the repository
```

## The APIs

```java
// COMMON, during mod construction or common setup, on both sides:
GuideAddons.register("mymod", sourcesJson, topicsJson);   // the same schema as guide/sources.json and topics.json
// Item ids, icons and links in the data carry their namespace ("mymod:thing", "item:mymod:thing").
// "mobs" keys are entity paths of "mymod"; their pages are "mob:mymod:<path>".
// A page's "chapter" is one of the addon's own chapter ids or one of Upgrade Arsenal's ("armor", "curses", ...):
//   topics.json  {"id": "mymod_masks", "chapter": "curses", "group": "My spirits", ...}
//   sources.json "items": {"bone_helm": {"chapter": "armor", "group": "Bone armor"}},
//                "mobs":  {"ghoul": {"chapter": "curses", "group": "My spirits"}},
//                "groups": {"armor": ["Bone armor"], "curses": ["My spirits"], "mymod": ["Guide", ...]}
// Its groups follow Upgrade Arsenal's in that chapter; its own chapters sit after the last series chapter.
// An unknown chapter id falls back to the addon's "fallback" chapter, with a warning.

AwakenPaths.register("reiatsu", "Reiatsu", List.of("line one", "line two"), 0x5FB8E8, "mymod:icon_item",
        p -> mineSaysAwakened(p),   // has: the other mod already counts this player as awakened
        p -> tellHowToBegin(p),     // chosen: the player picked the card (server)
        p -> takeMyPowerAway(p));   // wipe: the player is switching to one of Upgrade Arsenal's paths (server)
AwakenPaths.current(p);   // "energy", "pact", "nen", an outside id, or ""
AwakenPaths.outside(p);   // the outside id the player holds (stored, or by has), or ""
AwakenPaths.claim(p, id); // store an outside id after the other mod's own awakening (no-op if one is stored)
AwakenPaths.wipeOwn(p);   // clear Upgrade Arsenal's path like its switch items do, so the other mod can switch a player in
AwakenPaths.release(p, id); // the other mod ended its path itself (its own reset): clears the stored id if it is id,
                            // WITHOUT running the path's wipe, and syncs the client

// Client only, for an outside path (0004, 0008, 0012):
AwakenPaths.look("reiatsu", emblemTexture, soundId, pitch);      // the card's animated emblem and its sound
AwakenPaths.opener("reiatsu", () -> openMySkillScreen());        // what K opens once the player holds the path
AwakenPaths.keys("reiatsu", key -> myAbility(key));              // -1 = cast selected (M), 0..3 = moves 1..4 (Z V B N)
AwakenPaths.hud("reiatsu", bar, color, label, slot, slotState);  // energy bar, label and four slots in the HUD cluster
// Server (0017, 0024): show a roll. The client plays the pack's card reel and lands on result; icons are texture ids,
// one per name (a missing one shows the name on a plate; the six-argument form without icons shows plates only). The
// names also flicker in the title, as before. after runs when it has landed. Save the result before calling.
AwakenPaths.reveal(player, names, icons, result, subtitle, rgb, after);
// Server (0026), for a holder of an outside path, who has no renown of ours to fill:
AwakenPaths.renown("reiatsu", (player, amount) -> myXp(player, amount)); // reward renown (quests, arcs, veils, towns,
                                                 // training), before any New Game Plus bonus; kills are NOT handed over
AwakenPaths.sightOutput("reiatsu", player -> n); // what Cursed Sight shows: a level-N sorcerer at full energy reads
                                                 // about 120 * (1 + 0.06 * N); monsters 12..90, bosses 420; under 1 nothing
Progress.level(player);                          // the level content gates read: Scaling.level for an outside path
Protect.guard((level, pos) -> mine(level, pos)); // true where techniques, craters and explosions must leave a block
// Server (0009): mark steps of a registered quest path as done and already paid, paying nothing
Quests.settle(player, stepIds);

// Scaling. COMMON, during mod construction or common setup:
Scaling.addStrength("mymod", p -> myLevelsFor(p));   // which Upgrade Arsenal level (0..30) this player's progress in
                                                     // "mymod" equals; 0 = nothing. Gear is read by Upgrade Arsenal.
Scaling.level(p);       // the level the module counts: own level or the highest registered answer
Scaling.strength(p);    // S = level + gear + 5 per New Game Plus tier
Scaling.bossFactor(p);  // g of this player, 0.6 .. 3.0
// A hostile mob of "mymod" is buffed like any other. To have a boss scaled per person, give it the entity tag
// "upgradearsenal.boss" (Mobs.BOSS_TAG) before it has been in the world for a tick. It then gets the boss rules
// (per-person factor, techniques that spare bosses, no gore, triple renown) but not the boss drops: the guaranteed
// Greed Island card and the Void Shard go only to bosses whose type is Upgrade Arsenal's or vanilla (Mobs.ownBoss).
// A mob that deals damage outside the attack attribute: addTag("upgradearsenal.scaled") in its constructor, then once,
// a tick after it joins a level (not when loaded from disk):
Scaling.Buff b = Scaling.buffAt(serverLevel, mob.position());   // null: leave the mob as it is
// b.health() and b.damage() are shares of base (0.5 = +50%), b.armor() and b.knockback() are added.
```

## Without the patches

Bleach: Soul Reaper works with a stock Upgrade Arsenal (1.5.0-preview, 1.4.1). It checks for each class before using it.

- No `GuideAddons`: its Compendium pages are simply missing. Its quest path in the Upgrade Arsenal quest screen does
  not need either patch.
- No `AwakenPaths`: one direction only. A player with an Upgrade Arsenal path cannot awaken spiritual pressure (read from
  the public `PlayerData.path`); there is no card and no switching.
- No Upgrade Arsenal at all: no rule.
- No `Scaling.addStrength` (a stock 1.5.0 has `Scaling` without it; 1.4.1 has no `Scaling`): Bleach scales its own
  mobs by its own copy of the curve from spirit level, stage and gear (`core/Balance`), its mobs still carry
  `upgradearsenal.scaled` so Upgrade Arsenal leaves them alone, its bosses are scaled per person by Bleach, and a Soul
  Reaper counts in Upgrade Arsenal only through gear, as before.
