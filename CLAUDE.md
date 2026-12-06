# Bleach: Soul Reaper (mod id `bleachmod`)

Standalone, unofficial Bleach fan mod for the **Upgrade Anything** pack. Made for fun, not for profit.

## Project facts

| Thing | Value |
|---|---|
| Minecraft | 26.3 |
| Loader | NeoForge 26.3.0.118 (ModDevGradle) |
| Java | 25, at `%USERPROFILE%\.jdks\jdk-25.0.5.1+2` (not on PATH; set `JAVA_HOME` per command) |
| Mod id / package | `bleachmod` / `com.bleachmod` |
| Build | from `ModSource`: `.\gradlew.bat build --console=plain`. The jar is copied to `UsableMod\`. |
| Quick compile check | from `ModSource`: `.\gradlew.bat compileJava --console=plain -q` |
| Test instance | `%USERPROFILE%\curseforge\minecraft\Instances\Upgrade Anything (PvP)` |
| Hard dependencies | NeoForge and GeckoLib 5.5.7 (both already in the pack). No Upgrade Arsenal. |

## Folder layout

| Folder | Purpose |
|---|---|
| `UsableMod/` | The finished jar. Written by the build only. |
| `UsableModpack/` | The finished pack files (CurseForge zip and `.mrpack`). Written by `Pack/tools/build_packs.py` only; git-ignored except its README. |
| `ToTest/` | What the owner should try in game. Each session keeps its own `ToTest/parts/<name>.md` up to date when it finishes a feature nobody has played; `README.md` is the list the owner reads and `Results.md` records what they reported. |
| `ModSource/` | Gradle project: `src/` (code + assets), `tools/` (Python generators). |
| `Design/` | What the mod should do: `Progression.md`, `Zanpakuto.md`, `Paths.md`, `Factions.md`, `Balance.md`, `HollowRoster.md`, `Dimensions.md`, `Structures.md`, `Quests.md`, `VFX.md`, `Expansion.md`. Read the relevant file before building a feature. |
| `Research/` | `ResearchLibrary.md`: findings with source and a V / S / M mark. |
| `References/` | Read-only: modpacks, modding docs and sources, Upgrade Anything source. See `References/README.md`. |

## Lanes and ownership

Paths are under `ModSource/src/main/` unless they start with another folder. Each path has one owning role. Two agents never edit the same file.

| Path | Owner role |
|---|---|
| `java/com/bleachmod/BleachMod*.java`, `core/`, `progression/`, `net/`, `charm/`, `client/charm/` | Systems Engineer |
| `java/.../combat/`, `client/CombatClient.java` | Combat Designer |
| `java/.../entity/`, `client/EntityClient.java` | Creature Engineer |
| `java/.../world/`, `client/WorldClient.java`, `resources/data/bleachmod/{dimension,dimension_type}`, `worldgen/` except structures | World Builder |
| `java/.../structure/`, `resources/data/bleachmod/worldgen/{structure,structure_set}`, `loot_table/chests/` | Structure Builder |
| `java/.../quest/`, `client/QuestClient.java`, `client/quest/` | Quest Engineer |
| `java/.../vfx/`, `client/VfxClient.java`, `client/vfx/`, `resources/assets/bleachmod/{particles,textures/particle}` | VFX Artist |
| `java/.../client/ClientInit.java`, `client/HudClient.java`, `client/hud/` | Client Engineer |
| `ModSource/tools/` texture scripts, `resources/assets/bleachmod/textures/` | Artist |
| `ModSource/tools/` model scripts, `resources/assets/bleachmod/geckolib/` | Modeler |
| `java/.../devtest/`, `client/devtest/` | Test Engineer |
| `ModSource/tools/books/`, `resources/data/bleachmod/loot_table/books/` | Lore Keeper |
| `Design/`, `Research/` | Lore Keeper (anyone may append research findings) |
| `ModSource/build.gradle`, `gradle.properties`, `META-INF` | Build Engineer |

Shared files that several lanes need:

- **Language file.** Never edit `assets/bleachmod/lang/en_us.json` directly. Put your entries in `ModSource/tools/lang/<lane>.json` (flat JSON object); `python ModSource/tools/build_lang.py` merges them.
- **Item and block model JSON** (`assets/bleachmod/items/`, `models/`, `blockstates/`): one file per item or block, written by the lane that registers it.
- **Registration.** Each lane keeps its own `DeferredRegister`s in its own package and hooks them up in its `<Lane>Init.init(modBus)`. Add items to the creative tab with `ModTab.add(...)`.
- **Recipes, loot tables, tags** (`resources/data/bleachmod/`): written by the lane that owns the item or mob.

## Roles

Give every dispatched agent exactly one role, its owned paths, and what "done" looks like.

- **Lore Keeper** — Names, ranks, Hollow classes and how things look in the anime. Keeps `Design/` accurate. Reference: https://bleach.fandom.com/wiki/Bleach_Wiki (open in a browser; automated fetches are blocked).
- **Systems Engineer** — Player data (Reiatsu, spirit level, stage, flags), saving and syncing, packets, commands, shared hooks.
- **Combat Designer** — Asauchi growth, Zanpakuto forms, abilities, rituals, armour, consumables. Owns damage numbers and costs.
- **Creature Engineer** — The 20 Hollows and the Plus soul: stats, AI, attacks, Cero, drops, spawn rules.
- **World Builder** — Hueco Mundo and Soul Society, their blocks and terrain, Senkaimon and Garganta travel.
- **Structure Builder** — Generated buildings and ruins (Urahara Shop, Academy dojo, Las Noches outpost and the rest) and their loot chests, where the uncraftable items are found. Spec: `Design/Structures.md`.
- **Quest Engineer** — Quest definitions, progress tracking, rewards, the quest book and its screen.
- **Modeler** — Each mob as a GeckoLib model (`.geo.json` + `.animation.json` + texture), generated by scripts. A hand-made Blockbench export with the same file name replaces a generated one; list it in `ModSource/tools/handmade.txt` and never overwrite it.
- **VFX Artist** — Particles, auras, trails, release bursts and camera effects. Spec: `Design/VFX.md`.
- **Client Engineer** — Reiatsu HUD, key bindings, shared client wiring.
- **Artist** — Item, block and projectile textures, drawn by Python scripts to match the anime as closely as pixel art allows.
- **Build Engineer** — Gradle, versions, packaging, `UsableMod`.
- **Test Engineer** — The `/test` showcase gallery: every structure, mob, item, block and effect laid out for inspection, discovered from the registries. Registers itself; edits no other lane.
- **Reviewer** — Read-only. Checks finished work against the disciplines and reports defects; never edits.

## Choosing the model for a subagent

Pick the model that is best at the task, not the model the chat happens to be running on. Set it explicitly on every dispatch. Never dispatch a subagent on `fable`, and do not use a forked subagent while the chat itself runs on Fable (a fork inherits the chat's model).

| Kind of task | Model |
|---|---|
| Architecture, cross-lane design, hard debugging, anything where a wrong call is expensive | `opus` |
| Substantial code against an unfamiliar API (systems, combat, entity AI, worldgen, quest logic, screens) | `opus` |
| Visual work drawn by code where the look matters (textures, GeckoLib models and animations) | `opus` |
| Well-specified production work: JSON data files, recipes, loot tables, lang entries, docs | `sonnet` |
| Lookups, file moves, listing, simple search-and-report | `haiku` |
| Review | a different model from the one that wrote the work: `opus`, or `sonnet` when `opus` wrote it |

If a task turns out harder than its model can handle (two failed attempts at the same problem), re-dispatch it one step up rather than retrying. `opus` is the top step: if it fails twice, report the problem to the main chat instead of re-dispatching.

## Disciplines (every role)

1. **Check the real API.** Minecraft 26.3 is newer than most examples online. Before using a Minecraft, NeoForge or GeckoLib class, confirm the class and method exist in `References/ModdingDocs` (`minecraft-sources-26.3`, `neoforge-sources-26.3`, `geckolib-source-26.3`). Never guess a signature.
2. **Compile before reporting.** A task is done only when `gradlew compileJava` passes for your files. If the only errors are in another lane's files, wait a minute and retry (others may be mid-edit); after three tries, report it instead of fixing their code.
3. **Stay in your lane.** Edit only your owned paths. Need a change elsewhere? Say so in the report.
4. **Server decides.** Damage, Reiatsu costs, XP, quest progress and unlocks are computed on the server. The client only sends key presses and draws what it is told.
5. **Art is hand-made.** Draw to match the anime; never download or embed official artwork, screenshots, sprites, music or sound clips.
6. **Generate, don't hand-place.** Textures and models come from scripts in `ModSource/tools/` so they can be regenerated.
7. **Numbers live in one place.** Each lane keeps its tunable numbers as named constants in one class or table that matches `Design/`.
8. **One namespace.** Everything registers under `bleachmod:`; lowercase snake_case ids; every item, entity and message gets a lang entry.
9. **Record research.** A finding that shaped a decision goes in `Research/ResearchLibrary.md` with its source and a V / S / M mark.
10. **No crafting for earned things.** Zanpakuto, Hollow Mask, Hell Butterfly, Garganta Shard and boss drops are never craftable, and an Asauchi is never made in a crafting table. An Asauchi comes only from loot, from a worn-out sword that awakens, or from the endgame Great Forge (`Design/Expansion.md` section 12). See `Design/Progression.md`.
11. **Short reports.** End with: what changed (files), compile result, anything left undone or unverified.

## Shared hooks (call these, don't reimplement)

| Hook | Use |
|---|---|
| `Progression.get/set(player)` | Read or change a player's `SoulData` |
| `Progression.spend(player, cost)` | Pay Reiatsu for an ability |
| `Progression.awardXp(player, amount)`, `xpForTier(tier)` | Spirit XP |
| `Progression.grantFlag(player, flag)`, `becomeSoulReaper(player)` | Stage unlocks |
| `Net.abilityHandler` | Set by Combat: what an ability key does |
| `Quests.trigger(player, type, target, amount)` | Tell the quest system something happened |
| `Imprint.add(player, amount)` | Add Asauchi growth from outside the combat lane |
| `Vfx.play(level, pos, kind, direction, scale, color)` | Show a named effect to nearby players |
| `SpiritPressure.rating(entity)`, `suppressed(player)`, `setRating(type, n)` | Spiritual pressure and Sekkiseki suppression |
| `Charms.has(player, item)`, `Charms.equipped(player)` | Charm slots (the mod's own; the pack has no Curios) |
| `SpiritPressure.noticeable(player)` | Whether Hollows can see this player at all |
| `ModKeys` | Shared tags (`HOLLOWS`, `hollowTier(n)`, `PLUS_SOULS`, `ZANPAKUTO`) and dimension keys, so lanes never import each other's classes |
