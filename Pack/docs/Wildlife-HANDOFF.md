# Handoff: passive wildlife for all four series

Written 2026-12-04, 03:30, by the "passive mobs" session. Eleven passive mobs were built: three for Bleach in
`ModSource`, eight for Jujutsu Kaisen, Hunter x Hunter and Attack on Titan in the `UpgradeArsenal` working copy.
**Nothing has been played in game.** One self-test fix is unverified (see "Left to do").

**Update, 4 December, later:** another session has since committed all of it. Upgrade Arsenal: commit `cf1dfcd` on
`bleach-addons`, exported as `Pack/upgradearsenal/0015-Wildlife-*.patch`. Bleach: in the repo and in the
`UsableMod` jar of release v0.1.0-preview3. The "Git" row below and "nothing is committed" lines describe 03:30.
What to try in game: `ToTest/parts/passive-mobs.md`.

Specs: `Design/HollowRoster.md` section "Passive creatures" (Bleach) and `Pack/docs/Wildlife.md` (Upgrade Arsenal,
including "What the build settled" for every place the build differs from the first spec).

## State at a glance

| Part | State |
|---|---|
| Bleach: Hell Butterfly, Spirit Koi, Rukongai Sweetfish | Built. `compileJava` clean, 112 GeckoLib files load with 0 errors, 35 game tests pass. The jar in `UsableMod/` is older than this work. |
| Upgrade Arsenal: eight mobs, code and resources | Built. `compileJava` clean at 03:22. All three modules load in the self-test. |
| Upgrade Arsenal: nine models | Built. `geckobench check` on `assets/upgradearsenal/geckolib`: 297 files, 0 errors, 0 warnings. |
| Upgrade Arsenal: self-test | Last full run (run 5): 56 of 57 wildlife checks pass. The one failure is a test fault, fixed since but not re-run. |
| Guide | 16 items and 8 mobs entered. `guide no item placed by the fallback` and `guide every item has an entry` pass. |
| Lang | 35 keys merged into `en_us.json`. |
| Git | Uncommitted in both repos. `UpgradeArsenal` is on `bleach-addons` with about 130 wildlife paths changed or new. |

## Upgrade Arsenal: what was added

All under `UpgradeArsenal/`.

| Mob id | Series | Code |
|---|---|---|
| `training_doll`, `shrine_goldfish` | Jujutsu Kaisen | `Wild6Jjk.java`, `Wild6JjkDoll.java`, `Wild6JjkGoldfish.java`, `Wild6JjkData.java`, `Wild6JjkTest.java`, `ClientWild6Jjk.java` |
| `great_stamp`, `foxbear` (adult and cub), `king_white_stag_beetle`, `swamp_master` | Hunter x Hunter | `Wild6Hxh.java`, `Wild6HxhStamp.java`, `Wild6HxhFoxbear.java`, `Wild6HxhBeetle.java`, `Wild6HxhSwampMaster.java`, `Wild6HxhData.java`, `Wild6HxhTest.java`, `ClientWild6Hxh.java` |
| `supply_ox`, `paradis_lobster` | Attack on Titan | `Wild6Aot.java`, `Wild6AotOx.java`, `Wild6AotLobster.java`, `Wild6AotTest.java`, `ClientWild6Aot.java` |

Items: a spawn egg per mob, `shrine_goldfish_bucket`, `paradis_lobster_bucket`, `raw_lobster`, `boiled_lobster`,
`great_stamp_pork`, `roast_great_stamp`, `swamp_master`, `grilled_swamp_master`. Each has item JSON, a model and a
16x16 texture. Each mob has a loot table. Recipes: 3 for the lobster, 6 for the Hunter foods. Biome modifiers:
`wild6_paradis_lobster`, `wild6_hxh_great_stamp`, `wild6_hxh_foxbear`.

### Shared files this work edited

Other sessions use these, so check them when merging:

- `src/main/java/com/upgradearsenal/UpgradeArsenal.java`: `Wild6Jjk`, `Wild6Hxh`, `Wild6Aot` added to `MODULES`.
- `src/main/java/com/upgradearsenal/ClientMain.java`: `ClientWild6Jjk`, `ClientWild6Hxh`, `ClientWild6Aot` added to `MODULES`.
- `assets/upgradearsenal/lang/en_us.json`: 35 keys appended at the end (sources: `tools/wild6/lang_*.json`).
- `assets/upgradearsenal/guide/sources.json` and `topics.json`: 16 item entries, 8 mob entries, 3 food groups, topics `wild_wild6` to `wild_wild9`. `raw_lobster` got its own entry because the `raw_*` pattern filed it under "Raw ores".
- `data/minecraft/tags/entity_type/can_breathe_under_water.json` and `aquatic.json` (new): goldfish, lobster, swamp master.
- `data/minecraft/tags/item/meat.json`, `fishes.json`, `data/c/tags/item/foods/raw_meat.json`, `cooked_meat.json`: additions only.

### Generators

| What | Command, from `UpgradeArsenal/` |
|---|---|
| Great Stamp, Foxbear, cub, Supply Ox | `python tools/wild6_beasts/build.py` (add keys to build only some) |
| Training Corpse, goldfish, beetle, swamp master, lobster | `python tools/wild6_small/gen.py` |
| Item textures | `python tools/wild6_items/draw.py` |
| Hunter resource JSON (items, loot, recipes, biome modifiers, tags) | `tools/wild6/gen_hxh.py`. Copied from a scratch folder and not re-run from here: read its paths before using it. |
| Lang merge | `python tools/wild6/merge_lang.py <path to UpgradeArsenal>`. Appends missing keys only and keeps the file's formatting. |

Status notes left by the agents: `tools/wild6/STATUS_*.md`, `tools/wild6_beasts/STATUS.md`,
`tools/wild6_small/STATUS.md`. Preview renders: `Pack/docs/wildlife_previews/`.

## Left to do

1. **Re-run the self-test and confirm `wild6jjk one punch` passes.** Cause found: a NeoForge `FakePlayer` can never
   be hurt (`ServerPlayer.isInvulnerableTo` stays true until the client has loaded, which never happens for one).
   `Wild6JjkTest.java` was changed at 03:10 to punch its own throwaway fake player marked as loaded. Runs 6 and 7
   after that change did not finish (another session recompiled mid-run, then this session was stopped), so the
   fix is unproven. From `UpgradeArsenal/`: `.\gradlew.bat runSelfTest --console=plain`, then read the lines matching
   `SELFTEST (PASS|FAIL) wild6`. About 90 failures in other modules are older and unrelated. A run that dies with
   `NoClassDefFoundError` means another session recompiled into the same `build/classes`: run it again.
2. **Play test.** Nothing has been seen in game. Most at risk:
   - whether a cast bobber can hit the Master of the Swamp (it shows about 0.1 block above the water), and the reel fight;
   - the Great Stamp's charge and the critical-hit weak spot;
   - the pond position at `hxh_whale_island` (taken from `HxhDesigns.whale` and rotated with the structure);
   - goldfish finding water inside the `sunken_shrine` box;
   - the Supply Ox cargo menu and the calf's death pose, which floats about 1.5 pixels with the cargo hidden;
   - every model at game scale. Several are larger than their hitboxes: Foxbear 1.55 high against 1.4, the doll's gloves 0.79 wide against 0.6, the ox 1.6 wide against 1.4.
3. **Decisions for the owner.**
   - Branch: `bleach-addons` holds the patches Bleach needs. Wildlife probably wants its own branch off `main`.
   - The beetle gives card No.018 "Iron Shell Coat". A card of its own needs the binder to go past 36 cards.
   - Shrine Goldfish live only at the Sunken Shrine, because `jujutsu_high` and `kyoto_gate` hold no water.
   - `Wild6Jjk.TRAINING_RENOWN = 15` is a placeholder. The fish has no quest step.
   - The `swamp_master` trophy probably belongs on the Upgrader blacklist.
4. **Cosmetic, optional.** The adult Foxbear was rebuilt after the owner said the first one looked weird, and the
   owner has not yet commented on the rebuild. From dead ahead its black nose over the cream chin can read as an
   open mouth, and the white tail tip shows ridges up close. The Great Stamp's mane is busy from above. The swamp
   master's tail is a plain paddle.
5. **Bleach side.** Rebuild the jar when wanted (from `ModSource`: `.\gradlew.bat build --console=plain`), then play test
   the butterfly escort at a lit Senkaimon and the two fish in the new Soul Society ponds.

## Why the first attempt lost time

An app restart killed five agents mid-work. Three of them had also been compiling the same Gradle project at once
and tripping over each other's half-written files. The second attempt told each agent to finish a file before
compiling, to retry when the only errors were in someone else's files, and to keep a status note.
