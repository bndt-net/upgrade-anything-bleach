# Shonen Awakening 2.5.0: Owner Notes

Pack by **Bands**. Formerly Upgrade Anything. Short notes for running the pack and its server; the Player Guide (`Player-Guide.md`, next to this file) explains the gameplay.

## Versions

| Thing | Version |
|---|---|
| Minecraft / NeoForge | 26.3 / 26.3.0.118 |
| Upgrade Arsenal | 1.5.0 with the Bleach add-ons patch (bundled in `mods/`) |
| Bleach: Soul Reaper | 0.1.0 (bundled in `mods/`) |
| GeckoLib | 5.5.7 |
| Upgrader items | 1.3.1, All Rights Reserved: **referenced from CurseForge/Modrinth, never bundled** |

Client-only additions are downloaded by the launcher and marked client-only in the Modrinth pack, so the server never loads them:
- Mods: Sodium, Subtle Effects, Particular, Visuality, Inventory Interactions, Spatial GUI, EMF/ETF, Punchy! and Default Options, with their libraries.
- Resource packs: Fresh Animations and Hyper Punchy.

## The rename (Upgrade Anything to Shonen Awakening)

- **Launchers treat a pack with a new name as a different pack.** An existing "Upgrade Anything" instance will not update itself into Shonen Awakening.
  - To carry a world across, install Shonen Awakening as a new instance and copy the old instance's `saves` folder into it.
  - Copy `options.txt` too if you want your key binds and settings.
  - Or keep the old instance and import the new pack file over it under the old instance name.
- The mods inside keep their names. Upgrade Arsenal and Upgrader are still called that, and their config file names do not change.
- **The Modrinth-hosted server needs the same mod set and versions as the clients:** Upgrade Arsenal 1.5.0 (the same patched jar), Bleach: Soul Reaper, Upgrader and the other server mods. The client-only mods listed above stay off the server. After any update, update the server too, or players cannot join.

## Config files (in the instance's `config/` folder; the server has its own copy)

| File | What it is for |
|---|---|
| `upgrader-common.toml` | Upgrader wheel. `blacklist` holds the pack's Upgrade Arsenal items (now including `kamutoke`, `okkotsu_katana` and `executioner_sword`) and every earned Bleach item. A new earned item must be added here by id; Upgrader has no per-mod blacklist. |
| `bleachmod-balance.toml` | Bleach multipliers: Hollow/NPC health and damage, Zanpakuto/technique/PvP damage, spirit XP, Kan, Cero craters, Hollow spawn rate. |
| `bleachmod-vfx-client.toml` | Per player: `reducedMotion`, `fancyGlow`, `bigMoments`. If Sodium or a GPU draws Bleach effects wrong, try `fancyGlow=false` and `bigMoments=false`. |
| `upgradearsenal-guard-synced.toml` | PvP: `pvpDamageMultiplier` 0.35 and `pvpHitCap` 0.40 of max health. Reinforcement drain: `reinforceDrainPercent` 1.5 and `reinforceRampPercent` 0.1. |
| Upgrade Arsenal main synced config | `blockDamage`, `eliteSpawnRate`, `horrorEvents`, `horrorRate`, `veilEnabled`, `mahoragaLeash` (250, range 200-300), `mahoragaAdaptSlowdown` (2.0) |
| `upgradearsenal-kin.toml` | `maxSpouses` 1, `maxFollowers` 3, `wandererChance` 8 |
| `upgradearsenal-aot2.properties` | `rumbling=auto` means on in single player and on a LAN host, **off on dedicated servers**. Set `on` to allow it on the server. Also `rumblingGrief`, `rumblingTitans`, `rumblingMinutes`. |
| `upgradearsenal-titans.properties` | `odmHookRange` 36 (the old `odmRange` is ignored), `shiftCooldownSeconds`, `allowSerumReplace`, Titan spawn rate |
| `upgradearsenal-loot.properties` | `personalChests=true` (one roll per player), `refreshDays=0` (searched chests never refill) |
| `BBEConfig.json` | Per player (Better Block Entities, client only). The pack ships `optimize.chest` **false**: with it on, that mod draws chests itself and the gold (not searched) and grey (searched) look of personal loot chests is lost, so every chest looks ordinary. The loot stays per player either way. Also in Video Settings under Better Block Entities. |
| `upgradearsenal-dungeons.properties`, `-lairs`, `-hunter` | Dungeon difficulty, lair altars, Greed Island card drop rates, Chimera Ant spread (`antsEnabled`, `antMaxNests`), Heavens Arena match length |

The per-player chest blacklist is not a config file. It is the item tag `upgradearsenal:personal_loot_blacklist`, filled by the Bleach mod. Items in it are removed when a personal chest of another mod rolls them. Today that means the Asauchi, Zanpakuto, Hollow Masks, Hell Butterfly, Garganta Shard and relics.

**Structure rates are baked into the jars, with no config:**
- Upgrade Arsenal's structures, plus Ecologics, Terralith and Friends & Foes, appear at 92% of their old density and with more spacing.
- Bleach structures appear at about 60% of theirs, with exclusion zones around villages.
- **Places keep apart (new).** Upgrade Arsenal's and Bleach's Overworld sets use their own placement types (`upgradearsenal:apart`, `bleachmod:apart`): a ranked table decides which of two places that are too close is built (common places at least 128 blocks apart, rare and quest places at least 80; at most four of the pack's places within 256 blocks before a common ruin is left out). Sets of other mods and vanilla's surface structures (villages, mansions, outposts, pyramids, temples, huts, igloos) count and never give way, for Bleach's sites as well as Upgrade Arsenal's. Underground places take no part; the hut or gate over a cavern's shaft is only built clear of other places. Structures of two other mods can still stand close together: making them give way would need a change inside those mods. `config/cristellib/auto_config_settings.json5` lists `bleachmod` and `upgradearsenal` under `blacklistedMods`: Cristel Lib (needed by Towns and Towers) otherwise freezes each mod's structure grid in `config/cristellib/<mod>/structure_placement_config.json5` on first launch and ignores later changes in the jars. Keep that line. It applies to newly generated chunks only, and `/locate` for a rare place can take a few seconds longer than before.
- **Techniques change terrain (new).** Game rule `bleachmod:zanpakuto_terrain` (default on) switches every Bleach terrain mark off. Chests, bedrock, obsidian, protected blocks and generated structures are never touched.

## Keys that changed in 2.5.0

- Cast selected technique: **R → M**. The key id was renamed, so an old R binding does not double-fire.
- Cursed Energy Punch: **R**.
- Reinforcement: **[**.
- Every Bleach key ships **unbound**, and players do not need them: with Spiritual Pressure the pack's power keys (Z V B N, M and K) drive the Bleach abilities and skill tree.
- If a player reports a dead key, check Options > Controls for red (conflicting) entries.

## Key clashes removed (pack key defaults)

**Rule: Upgrade Arsenal's keys always win.** Its 20 keys keep their defaults: M, Z V B N, H Y, Left Alt, K, J, U, I, O, R, `[`, and the squad keys `,` `.` `` ` `` `;` `'`. Any other mod's action that fired in the world on one of those keys was moved to a free key or left unbound. In 26.3 every action bound to a key fires together, so each clash below was a real double action, not only a red entry.

**Moved to a free key**

| Action | Mod | Was | Now |
|---|---|---|---|
| Open the full map | JourneyMap | J (Cursed Sight) | **0** |
| Minimap on or off | JourneyMap | Ctrl+J | **Ctrl+0** |
| Create a waypoint | JourneyMap | B (technique 3) | **F7** |
| Open the backpack | Traveler's Backpack | B (technique 3) | **]** |
| Voice chat menu | Simple Voice Chat | V (technique 2) | **F9** |

**Left unbound** (a player who wants one binds it in Options > Controls > Key Binds)

| Action | Mod | Was | Still reachable by |
|---|---|---|---|
| Waypoint list | JourneyMap | N (technique 4) | the Waypoints button in the full map |
| Minimap type | JourneyMap | `[` (Reinforcement) | binding a key |
| Entity names on the map | JourneyMap | G (also vanilla Quick Actions) | binding a key |
| Cycle tool | Traveler's Backpack | Z (technique 1) | binding a key |
| Mute microphone, disable voice chat, hide icons | Simple Voice Chat | M, N, H | buttons in the voice chat menu (F9) |
| Open Jacaranda (item glow editor) | Jacaranda | J | binding a key |
| Inspect item, and the two sword inspect animations | Punchy! | I (Quests), J, G | binding a key |
| Free mouse, profile picker | Spatial GUI | Left Alt (technique wheel), `` ` `` (ping) | binding a key; the pack ships Spatial GUI switched off |
| Friends list | Minecraft | O (Artifacts) | the Friends button in the pause menu |
| First-person body on or off | First-person Model | a key code that no keyboard sends (it never worked) | binding a key |

- **O was a dead key before this.** Minecraft handles its Friends key before any mod sees the press, so O opened the friends prompt and never reached Artifacts.
- **The narrator.** Ctrl+B is Minecraft's narrator shortcut, so sprinting (Left Ctrl) and pressing B for technique 3 cycled the narrator. New installs get Narrator Hotkey off. It is under Options > Accessibility Settings.
- **Left alone on purpose:**
  - JourneyMap's keys that only work inside its full map (B, C, F, O, the arrow keys). Nothing of Upgrade Arsenal fires while a screen is open.
  - Tab (JourneyMap shows entity names while the player list is held) and Left Shift (Jade shows details while sneaking): both are meant to share.
  - C: Zoomify's zoom, and Minecraft's creative-mode "save hotbar" key, which needs a number key as well.

**How the pack ships this**

| File in `config/` | What it does |
|---|---|
| `defaultoptions/keybindings.txt` | The key defaults above. Read by the mod **Default Options** (client only, added to the mod set for this). It changes a key only when that key has no line in the player's `options.txt` yet, and it makes Reset in the Controls screen go to the pack's key. |
| `defaultoptions/options.txt` | Two lines (`version`, `narratorHotkey:false`). Copied only when the instance has no `options.txt` at all, so on a first launch only. |
| `punchy/triggerable-keybindings.json` | Punchy!'s two sword inspect keys. Punchy! keeps these in its own file, not in `options.txt`. A launcher may put the pack's copy back on update, so a player's own choice for these two can be lost then. |

- The pack still ships **no** `options.txt` of its own. The Modrinth App writes a pack's `options.txt` over the player's on every update (it keeps the player's settings only where its settings sync is on), which would reset their settings.
- To change a default: edit `keybindings.txt`. One line per key, `key_<id>:<key name>`, plus `:CONTROL`, `:SHIFT` or `:ALT` for a modifier. Ids and key names are the ones `options.txt` uses. `key.keyboard.unknown` means unbound. Punchy!'s `key.punchy.*` keys must stay unbound there: any other default is changed back by that mod.

**An existing instance does not change by itself.** Every key already has a line in its `options.txt`, so the new defaults are not applied to it. After updating, a player does step 1 or step 2, then step 3:
1. In Options > Controls > Key Binds, press **Reset** on each entry in the two tables above. With Default Options installed, Reset gives the pack's key.
2. Or, with the game closed, delete those `key_...` lines from `options.txt`. On the next start they come back with the pack's keys.
3. Turn off Options > Accessibility Settings > Narrator Hotkey, and check that Punchy!'s two sword inspect keys show no key (the pack's file unbinds them when the launcher copies it in; unbind them by hand if it did not).

**Not verified in game.** The clashes and each mod's defaults were read from the jars and the 26.3 sources. Default Options has not been run in this pack yet.

## Commands (operator level 2 unless marked)

- **Everyone:**
  - `/pvp [on|off]`, `/squad ...`, `/titanmastery`, `/titan shift|exit`, `/hunterarena top|status`, `/fingers`, `/jjkarc choose <n>`
  - `/bleachvfx stats` (client side)
- **Upgrade Arsenal:**
  - `/arsenal reset|art|pact|renown <player> ...`
  - `/arsenal ng get|set <player> [0-10]`: New Game Plus tier. Players ascend with the Seal of Ascension; this command is only for fixing a tier.
  - `/arsenal loot reset <radius|pos>`: refill personal chests.
  - `/arsenal quests show|reset|advance`, `/arsenal summon <id>`
- **Events and mobs:** `/rumbling start|stop|status`, `/mahoraga ...`, `/artifact give ...`
- **Bleach:**
  - `/bleach info|level|stage|rank|path|pressure|refill|reset|charms clear|skills reset`
  - `/test` (alias `/bleachtest`): the showcase gallery. **Do not run `/test here confirm` on the dedicated server:** it can stall the server until the watchdog stops it.

## After every update, check

1. The server and every client run the **same pack version**. On Modrinth, the server must have the same Upgrade Arsenal and Bleach jars.
2. The server log has no `ERROR` lines at startup. Read the `.bak` warning for `bleachmod-balance.toml` below.
3. Your own config edits survived: launchers may replace files in `config/` with the pack's copies.
4. Join, press K and see the four awakening cards (Cursed Energy, Heaven's Pact, Nen, and Spiritual Pressure under "Also in this pack").
5. Open the Grand Compendium and check that the Bleach chapter is there.
6. Notes:
   - The pack ships no `options.txt` (see "Key clashes removed"), so players turn on Fresh Animations and Hyper Punchy themselves (Options > Resource Packs).
   - `bleachmod-balance.toml` may be rewritten on first load ("Correcting", leaves a `.bak`). The values are kept; only the comments change.

## Known gaps and decisions

- **2.5.0 was never play-tested** before this release round. Load tests and a dedicated-server run passed; the Grand Compendium pages, HUD placement and effects have not been checked by eye.
- **CurseForge:** Hyper Punchy is not on CurseForge. The CurseForge version of the pack may ship without it, and players then add it by hand. It is All Rights Reserved, so it cannot be bundled.

## A friend's game crashes

When someone's 2.4.1 (or any) instance "crashes before loading", ask for two things:
- **The newest file in `crash-reports/`** (a `.txt`), or if there is none, **`logs/latest.log`** from the instance folder.
- Ask them to give Minecraft **8 GB of RAM** in the launcher settings and try again. In the CurseForge app this is Settings > Minecraft > Java Settings > Allocated Memory.
