# Research library: mod-making methods (started 2026-12-03)

> **What this is:** the analysed references behind this mod's technical and design choices, by discipline.
> Each row says how it was checked. **V** = opened or confirmed this session; **S** = secondary coverage only;
> **M** = from memory, not checked (don't base a decision on an M row without checking it first).
> Offline copies of the V sources live in [`References/ModdingDocs`](../References/README.md).
> Add to the section that fits; don't start a new file per finding.

## 1. Getting custom mob models into the game

**Headline finding (V):** GeckoLib 5 is the method to use. The pack already ships `geckolib-neoforge-26.3-5.5.7`,
Upgrade Arsenal already depends on it, and its model and animation files are plain JSON that can be made two ways:
drawn by hand in Blockbench, or written by our generator scripts. Either way the file drops into the same folder
and the game picks it up with no code change.

| Method | How a model gets in | Animation | Cost / limit | Fit for this mod | Conf. |
| --- | --- | --- | --- | --- | --- |
| **GeckoLib 5** ([wiki](https://wiki.geckolib.com/docs/geckolib5/), offline: `geckolib-wiki/docs`) | `.geo.json` model in `assets/bleachmod/geckolib/models/`, `.animation.json` in `assets/bleachmod/geckolib/animations/`, PNG in `assets/bleachmod/textures/`. Entity implements `GeoEntity`; renderer is `new GeoEntityRenderer<>(context, type)` | Keyframes with easing, several animations at once, sound/particle/event keyframes, glow masks | One library dependency (already in the pack) | **Chosen.** Bosses like Ulquiorra need wings, attack wind-ups and glow; all supported | V |
| Blockbench + GeckoLib plugin (offline: `geckolib-wiki/docs/making-models`) | Free editor. Build the model, then `File → Export → Export GeckoLib Model` and `Export GeckoLib Animations`; texture via right-click `Save As` | Timeline editor with preview | Manual work per model | **The route for your own hand-made models.** Replace any generated file with your export, same file name | V |
| Vanilla Java models ([NeoForge docs](https://docs.neoforged.net/docs/entities/renderer), offline: `neoforge-docs/docs/entities/renderer.md`) | Model is Java code (`LayerDefinition`, `ModelPart`); Blockbench can export it | Hand-coded maths, or vanilla keyframe definitions | No dependency, but every model change is a recompile and animation is laborious | Not chosen; fine for simple projectiles | S |
| NeoForge OBJ model loader (offline: `neoforge-docs/docs/resources/client/models/modelloaders.md`) | `.obj` mesh via a model JSON | None (static) | Blocks and items only, not entities | Possible later for decorative blocks (Las Noches pieces) | S |
| AzureLib | Same idea as GeckoLib (it began as a fork) | Similar | A second animation library the pack doesn't have | Not chosen | M |
| Resource-pack entity models (OptiFine CEM / Entity Model Features) | Re-shapes existing vanilla mobs from a resource pack | Limited | Cannot add new mobs; needs a client mod | Not applicable | M |
| Display-entity rigs (Animated Java) | Data pack of item-display entities | Keyframed | No mod needed, but heavy on servers and awkward for AI/hitboxes | Not applicable | M |

### What a boss-grade model needs (Ulquiorra, Horned Hollow)

| Need | GeckoLib feature | Where documented (offline) | Conf. |
| --- | --- | --- | --- |
| Wings, tail, hair that move on their own | Separate bones + looping animation on its own controller | `concepts/animation/controller/overview.mdx` | V (page exists; details to read when building) |
| Attack wind-up that the server can start | Triggerable animations | `miscellaneous/triggerable-animations.mdx` | V (page exists) |
| Cero charging at a bone (hand, horns) | Bone position listeners | `concepts/geobones/bone-position-listeners.mdx` | V (page exists) |
| Glowing eyes, Cero glow, mask markings | Glow masks (`_glowmask` texture) | `miscellaneous/glowmasks.mdx` | V (page exists) |
| Sound or particles on an exact frame | Keyframe markers | `miscellaneous/keyframe-markers.mdx` | V (page exists) |

### File layout we will use

```
src/main/resources/assets/bleachmod/
  geckolib/models/entity/<hollow_id>.geo.json
  geckolib/animations/entity/<hollow_id>.animation.json
  textures/entity/<hollow_id>.png
  textures/entity/<hollow_id>_glowmask.png   (optional)
```

Generated files come from `ModSource/tools/`. A hand-made Blockbench export with the same name replaces the generated one;
list it in `ModSource/tools/handmade.txt` so the generator never overwrites it.

### Working on models from the command line: GeckoBench (2026-12-03)

| Finding | Source | Conf. |
| --- | --- | --- |
| Blockbench is open source (GPL-3.0) and has no official headless or command-line mode; there is only an open feature request and a third-party MCP project. | https://github.com/JannisX11/blockbench, web search 2026-12-03 | V |
| Blockbench 5.2.4 is an Electron app whose page runs with Node access, so the real app can be started with a hidden window and driven by a script. Starts in about 1.5 s. Built as **GeckoBench**: `D:\ResourceLibraries\geckobench.cmd` (see `References/README.md`). | built and run this session | V |
| For Blockbench 5 the GeckoLib plugin is `plugins/geckolib/geckolib.js` (4.2.5), format id `geckolib_model`. The older `animation_utils` plugin is for Blockbench 4 and earlier. | `blockbench-plugins` clone at `c9bb966` | V |
| A `.geo.json` and `.animation.json` opened in Blockbench and exported again come out byte for byte the same, so a generated model can go into Blockbench for hand work and back without loss. | round trip run this session on a GeckoBench-built model | V |
| GeckoLib's loader runs without the game: `Geometry.GSON.fromJson(..).bake(id)` and `ActorAnimations.GSON.fromJson(..).bake(id, MathParser.createWithDeduplication())`, the calls `GeckoLibGsonLoader` makes, need only the GeckoLib jar and Minecraft's classes on the class path (no bootstrap). About 1 s for all our models. | `geckolib-source-26.3`, run this session | V |
| In game, an animation that fails to bake (bad Molang, bad keyframe) only prints a stack trace and is then missing; nothing else reports it. `geckobench check` reports it as an error. | `ActorAnimations.bake`, tested with deliberately broken files | V |
| Our generated models pass: 21 models and 21 animation files, 0 errors, 0 warnings with GeckoLib 5.5.7 / NeoForge 26.3.0.118 / Minecraft 26.3 (checked 2026-12-03; re-run after regenerating). | `geckobench check` on `assets/bleachmod/geckolib` | V |
| A window that is never shown gets about one animation frame a second, so a script inside it must not wait on `requestAnimationFrame` (a 14-model sheet took 44 s with it, 3.4 s without). | measured this session | V |
| GeckoLib 5.5.7 has **no bezier** keyframes: `"lerp_mode": "bezier"` (and the handle fields) fall back to linear without a message. Use an easing or `catmullrom`. `geckobench check` now warns. | `EasingType.java` (no bezier registered; `fromString` defaults to LINEAR), tested with a broken file 2026-12-03 | V |
| An easing name or loop type GeckoLib does not know is accepted silently and plays as linear / play once. Easing names are matched without regard to capitals; loop strings are exact (`loop`, `play_once`, `hold_on_last_frame`, or `true` / `false`). | `EasingType.fromString`, `LoopType.fromString`; `geckobench selftest` group `broken` | V |
| GeckoLib reads **one** sound and one particle per moment (`sound_effects` / `particle_effects`: timestamp to one object with `effect`, `locator`); an array there makes the whole animation file fail to load. `timeline` entries are text. | `ActorAnimation.java`, tested 2026-12-03 ("Not a JSON Object") | V |
| The glow mask is `<texture>_glowmask.png` beside the texture, drawn over the model with the model's own mapping at full brightness and with its alpha, and only if the renderer adds `AutoGlowingGeoLayer`. Its size is not checked by the game, so a mask with other proportions glows in the wrong places; `geckobench check` reports that. Our 20 glow masks match their textures. | `RenderUtil.getEmissiveResource`, `AutoGlowingGeoLayer`; `geckobench check` on our models 2026-12-03 | V |
| An unknown `format_version` in a `.geo.json` is only a warning in GeckoLib and the model still loads; a bone with a missing parent, or JSON that does not parse, stops it. Bone names are matched exactly (capitals matter). | `GeckoLibGsonLoader`, `Geometry.java`, `BakedGeoModel`; `geckobench selftest` | V |
| A `.geo.json` opened in Blockbench is a Bedrock entity project, which drops GeckoLib easings from its animations; it has to be converted to the GeckoLib format before the animation file is loaded. GeckoBench does this by itself (`bb.open`, and File > Open in its application). | GeckoLib plugin source (`keyframe.ts`: easing is kept only when `Format.id` is `geckolib_model`), run 2026-12-03 | V |
| Our Python-generated files are not byte-identical after going through Blockbench (it re-formats JSON and the plugin writes a keyframe as `{"vector": [...]}`), but GeckoLib loads the same thing before and after: same bones, cubes, locators, texture sizes, animation names and lengths for all 21 models. Files written by Blockbench round-trip byte for byte. | `geckobench selftest`, group `bleach`, 2026-12-03 | V |
| Sizes of our 21 mob models in blocks (rest pose; a player is 1.8 x 0.6): the two-legged Vasto Lorde are 2.36 to 2.84 tall and only 0.76 to 1.08 wide, about 3 times as tall as wide; `plus` is 1.86 x 0.74; the Gillians are 11 to 13.4 tall. Full table: `geckobench measure`; picture: `geckobench lineup`. Measured only, nothing changed. | `geckobench measure` on `assets/bleachmod/geckolib/models/entity`, 2026-12-03 | V |
| GeckoBench also runs as a windowed application (`geckobench app`): the real Blockbench interface with the GeckoLib plugin and a GeckoBench menu, own settings in `%APPDATA%\GeckoBench`, offline. Its self-test (`geckobench selftest`) covers every command, every script helper, 19 kinds of broken file, the application and our 21 models (181 checks, all passing on 2026-12-03). | built and run 2026-12-03 | V |

## 2. Build and platform

| Source | Finding | Application | Conf. |
| --- | --- | --- | --- |
| [NeoForgeMDKs/MDK-26.3-ModDevGradle](https://github.com/NeoForgeMDKs/MDK-26.3-ModDevGradle) | Official starter for 26.3; Java 25; ModDevGradle 2.0.149; Gradle 9.2.1 | Project scaffold; first build passed 2026-12-03 | V |
| Pack manifest + instance `mods` folder | Minecraft 26.3, NeoForge 26.3.0.118, GeckoLib 5.5.7 | Pinned in `gradle.properties` | V |
| GeckoLib wiki, NeoForge quick reference (offline: `geckolib-wiki/docs/setup/neoforge`) | Maven repo `dl.cloudsmith.io/public/geckolib3/geckolib/maven/`, artifact `com.geckolib:geckolib-neoforge-<mc>:<version>` | In `build.gradle` | V |
| [bernie-g/geckolib](https://github.com/bernie-g/geckolib) branch `26.3` (offline: `geckolib-source-26.3`) | Real source for the exact API, including example entities | Check signatures here, never guess | V (cloned; not yet read in depth) |

## 3. Lore and look

| Source | Finding | Application | Conf. |
| --- | --- | --- | --- |
| [Bleach Wiki: Hollow](https://bleach.fandom.com/wiki/Hollow) | Masks are always white and skull-like; hole where the Chain of Fate was; Menos classes are Gillian, Adjuchas, Vasto Lorde | Every Hollow texture has a white mask and a hole | V |
| Bleach Wiki, other pages | Site blocks automated reading; open single pages in the browser when a detail matters | Per-Hollow looks in [Hollow roster](../Design/HollowRoster.md) are from memory until checked | M |

## 5. Game feel and VFX

Carried over from the Cleaners project's research library (`Documents\RobloxProjects\Cleaners\topics\design\Identity\ResearchLibrary.md`, section 2) and its playbook (`M_Playbook.md` §18). Confidence marks are that library's own; none were re-opened here.

| Source | Technique | Transferable principle | Application in this mod | Conf. |
| --- | --- | --- | --- | --- |
| [Riot VFX style guide](https://nexus.leagueoflegends.com/en-us/2017/10/dev-leagues-vfx-style-guide/) | Primary vs secondary elements by value, silhouette, opacity; avoid pure 0/100% values | One primary read per effect | The Getsuga crescent, the release pillar and the Cero orb are primary; sparks and wisps stay dimmer and smaller | S (V there) |
| Nijman, ["Art of Screenshake"](https://www.youtube.com/watch?v=AJdEqssNZ-U) | About 30 stacked small feedback layers | Many cheap layers a few ticks apart beat one big burst; permanence and micro-pauses matter | Releases are built from 4 to 6 timed layers; scorch marks and lingering embers give permanence | S |
| [Game Developer: anticipation](https://gamedeveloper.com/design/anticipation-in-games) | Cut anticipation on player actions; weight in follow-through | Input instant, result animated | Abilities fire the tick the server confirms; the lingering part comes after | S (V there) |
| Cleaners `M_Playbook.md` §18.5 | Juice in proportion; pleasant the 200th time; check with 8 players at once; camera shake only for big moments; reduced-motion setting | Budget and restraint are part of the design | Budget table and reduced-motion switch in `Design/VFX.md` | S |
| [80.lv, Hi-Fi Rush](https://80.lv/articles/the-making-of-hi-fi-rush-s-3d-toon-rendering-style) | One clock drives world, VFX and animation | One shared timing and easing table | A single VFX constants class holds every duration and easing | S |

Not researched yet: how 26.3 registers and renders custom particles; post-effect shaders; tutorials on Minecraft VFX. Queued for after the first integration.
## 4. Not researched yet

Custom dimensions and terrain in 26.3; data attachments for player progression; networking; boss AI patterns;
spawn rules. Offline NeoForge docs cover the first four (`neoforge-docs/docs/worldgen`, `datastorage`, `networking`).
Note the NeoForge docs' newest numbered version is 1.21.11; the `docs/` folder is the current one.

## Structures (Structure Builder)

| Source | Finding | Application | Conf. |
| --- | --- | --- | --- |
| `minecraft-sources-26.3/data/minecraft/loot_table/chests/*.json` | 26.3 loot tables use singular `"modifier"` (object or list) and `"condition"` instead of `functions` / `conditions` | `loot_table/chests/*.json` written in that form | V |
| `minecraft-sources-26.3/.../core/DefaultedRegistry.java` | `BLOCK`, `ITEM`, `ENTITY_TYPE` are defaulted registries: `getValue` of a missing id returns air / the pig, not null | Lookups by id call `containsKey` first (`SiteBlocks`, `Builder.spawn`) | V |
| `minecraft-sources-26.3/.../structures/SwampHutPiece.java` | Mobs placed by a structure: `create(level.getLevel(), EntitySpawnReason.STRUCTURE)`, `setPersistenceRequired`, `finalizeSpawn`, `addFreshEntityWithPassengers`, only in the chunk that holds the spot | Guards spawn once, in the chunk they stand in | V |
| `UpgradeAnything/ua-50-source` (`LairPiece`, `DungeonPiece`) | One square piece per site; `postProcess` writes only its chunk's slice, reading the ground only inside that chunk | `SitePiece` + `Builder` clip every write to the chunk and the piece box | V |
| `minecraft-sources-26.3/.../resources/RegistryLoadTask.java`, `RegistryDataLoader.java`, `core/MappedRegistry.freeze` | Loot tables are a reloadable registry in 26.3. A table that fails to parse (e.g. an unregistered item id) is a loading error, and a `minecraft:loot_table` reference to a table that does not exist leaves an unbound holder that makes `freeze` throw: either way the whole data load fails, not just that table | Never name an unregistered item in any loot file, and only reference tables that exist; "parts" sub-tables do not isolate a missing id | V |
| `neoforge-sources-26.3/.../CommonHooks.lootPoolsCodec`, `conditions/ConditionalOps`, `RegisteredCondition` | Each loot pool may carry `"neoforge:conditions": [{"type": "neoforge:registered", "value": "<item id>"}]`; a pool whose condition fails is dropped before its entries are decoded | Items another lane has not registered yet go in their own pool guarded by `neoforge:registered` | V |
| `minecraft-sources-26.3/.../levelgen/structure/StructureSpawnOverride.java` | `spawn_overrides: {"monster": {"bounding_box": "piece", "spawns": []}}` stops monsters spawning inside a structure's piece box | Visored warehouse: no mobs spawn inside | V |
| `minecraft-sources-26.3/.../placement/RandomSpreadStructurePlacement.java`, `ChunkGenerator.findNearestMapStructure` | Random spread picks chunk `floorDiv(c, spacing)*spacing + nextInt(spacing - separation)` (spacing up to 4096); `/locate` only searches random_spread and concentric_rings, not `dimension_origin` | Seireitei guaranteed at the Soul Society origin by a second set `seireitei_origin` (4096/4095, always chunk 0,0) plus an `exclusion_zone` on the main set; Royal Palace uses 32/31 so every 512-block cell origin is a candidate and the code keeps only the 1024-grid centre. All stay locatable | V |
| `minecraft-sources-26.3/.../levelgen/structure/Structure.java`, `StructureStart` | Pieces of one start are only placed in chunks within the start's reference radius (8 chunks) | Large sites (Seireitei 163 wide, Royal Palace) are built as several pieces, one per district, each kept within 8 chunks of the start | V |
| `minecraft-sources-26.3/.../chunk/ChunkGenerator.createReferences` (range 8, square), `LightBlock` (default `level` 15), `Entity.setPermanentlyInvulnerable` | The 8-chunk reach is a square: a start in a chunk's middle block can build from -136 to +135 blocks on each axis. `minecraft:light` is an invisible light source a structure may place. `setPermanentlyInvulnerable(true)` is the saved `Invulnerable` flag | Las Noches is 261 blocks square (+-130) in 8 pieces; its painted dome sky is lit by hidden light blocks; Urahara is spawned invulnerable | V |

## Dimensions and travel (World Builder)

| Source | Finding | Application | Conf. |
| --- | --- | --- | --- |
| `minecraft-sources-26.3/.../dimension/DimensionType.java`, `data/minecraft/dimension_type/*.json`, `world/attribute/EnvironmentAttributes.java` | Sky, fog, clouds, sun/moon/star angles, `moon_phase`, sky light level, beds and music are **environment attributes** (`attributes` map) in the dimension type and biome; the day cycle is a `timelines` tag. `has_fixed_time` + no timelines = frozen sky | Hueco Mundo: fixed `sun_angle` 180, `moon_angle` 340, `moon_phase` `waning_crescent`, black sky, pale fog, transparent clouds; all data, no client code | V |
| `.../client/renderer/SkyRenderer.java` | The sky renderer reads those attributes directly for `skybox: overworld` | Fixed crescent moon needs no `DimensionSpecialEffects` (that class no longer drives it) | V |
| `data/minecraft/worldgen/biome/*.json` | Biome mob spawns are the `minecraft:gameplay/natural_mob_spawns` attribute (`overlay` modifier); `effects.water_color` is required | Our biomes: empty (Hueco) or passive-only (Soul Society) spawn lists | V |
| `levelgen/NoiseRouter.java`, `densityfunction/*`, `data/minecraft/worldgen/noise*/` | 26.3 router has only 8 fields (`temperature, vegetation, continents, erosion, depth, ridges, chunk_surface_level, final_density`); `y_clamped_gradient` became `gradient` (`axis`, `from_coordinate`...), `shifted_noise` folded into `noise` (`shift_x/z`), `flat_cache`/`cache_2d` became `cache`; surface rules moved to the `material_rule` / `material_condition` registries; noise files use `base_octave`/`base_amplitude` | Our noise settings, density functions and material rules use those forms | V |
| `world/level/Level.java` `canHaveWeather`, `ServerLevel.advanceWeatherCycle` | Weather data is server-wide; any sky-lit, ceiling-less dimension rains with the Overworld. `has_ceiling: true` would stop it but breaks natural spawning heights (`NaturalSpawner.getTopNonCollidingPos`) | Rain and thunder are zeroed every tick in our two dimensions (`WorldInit`) | V |
| `neoforge-docs/docs/resources/client/models/index.md`, vanilla stained-glass models | Block render layer is chosen from the texture's alpha (cutout vs translucent); `{"sprite": ..., "force_translucent": true}` forces translucent. No `ItemBlockRenderTypes` / `render_type` call needed | Portal models force translucent; branch is cutout by alpha | V |
| `world/level/block/Portal.java`, `portal/TeleportTransition.java`, `NetherPortalBlock.java` | Portals implement `Portal` (`getPortalDestination` returns a `TeleportTransition`); `entity.setAsInsidePortal(this, pos)` from `entityInside`; `PostTeleportTransition.then(...)` runs on the arrived entity | Senkaimon/Garganta set a 4 s `setPortalCooldown(80)` in the post-transition | V |
| `levelgen/NoiseBasedChunkGenerator.doFill`, `Aquifer.createDisabled`, `densityfunction/generator/GradientFunction.java`, `op/RangeChoiceFunction.java` | 26.3 samples `final_density` once per block over a `DensityVolume` (no cell interpolation unless a function asks for it); density > 0 = `default_block`, else the fluid picker (air above `sea_level` when `default_fluid` is air). `gradient` takes any `axis` (x/y/z) with clamp tiling; `range_choice` picks per block | Dangai tunnel is pure data: nested `range_choice` on a Z gradient and a Y gradient gives a block-exact 9 x 8 tunnel in solid `koryu`; no Java chunk generator needed | V |
| `levelgen/NoiseGeneratorSettings.java`, `material/rule/SequenceRule.java`, `biome/FixedBiomeSource.java` | Noise settings fields are `noise, default_block, default_fluid, noise_router, material_rule, spawn_target, sea_level, disable_mob_generation, aquifers (optional), legacy_random_source`; an empty `sequence` material rule is valid; `minecraft:fixed` biome source takes `biome` | Dangai: `noise_settings/dangai.json`, empty material rule, fixed `bleachmod:dangai` biome with empty spawn lists | V |
| `dimension/DimensionType.java`, `data/minecraft/dimension_type/the_nether.json`, `world/attribute/BedRule.java` | `skybox: none`, `has_ceiling`, `has_fixed_time`, `cardinal_light` are dimension-type fields; fog colour and `fog_start/end_distance` are attributes; bed rule fields are `can_sleep, can_set_spawn, destroy_on_use, destroy_on_leave, error_message` | Dangai: no skybox, ceiling, fixed time, purple fog 4 to 56 blocks, ambient light 0.1, beds destroyed on use | V |
| `core/DefaultedMappedRegistry.java` | `BuiltInRegistries.ENTITY_TYPE` is defaulted: `getOptional(unknown id)` returns the default (pig), not empty | Kototsu spawn checks `getKey(type)` equals the asked id before spawning, so a missing Kototsu is skipped | V |
| `neoforge/event/level/block/BreakBlockEvent.java`, `event/level/BlockEvent.EntityPlaceEvent`, `event/entity/EntityJoinLevelEvent.loadedFromDisk()` | 26.3 block breaking is `BreakBlockEvent` (new package), cancellable on both sides; joining entities can be cancelled and tell whether they came from disk | No building in the Dangai; a stale Kototsu reloaded from disk is dropped | V |
| `neoforge/attachment/AttachmentType.Builder.serialize(MapCodec, Predicate)` | Attachments serialize with a MapCodec and an optional "only save when" predicate; not copied on death unless `copyOnDeath()` | Dangai trip (lost on death = death ends the crossing) and palace trip (kept) are player attachments | V |

## Zanpakuto roster and Senkaimon (Bleach Wiki, read 2026-12-03)

> Source: bleach.fandom.com, read page by page in a browser. Each Zanpakuto has no page of its own: its name redirects to the wielder's article, section "Zanpakuto". Every fact line is **V** (read on the page today). Notes are paraphrased. Data-book citations: the Zanpakuto sections themselves cite mostly manga chapters and anime episodes; the only data-book cites seen were on the Senkaimon, Dangai and Asauchi/Zanpakuto pages (named per page below). "Not read" means the page did not say or it was not opened.

### Zangetsu (Ichigo Kurosaki) - page: Ichigo Kurosaki, Zanpakuto section plus collapsed "Former Powers: Zanpakuto" panel
- Wielder Ichigo; melee type (slashing plus Getsuga Tensho energy waves). The wiki lists an ORIGINAL form (the big cleaver, used until Ichigo learns the truth about his powers) and a CURRENT form (two blades). V
- Original sealed form: not sealed at all, it was oversized Shikai from the start (wiki: "uniquely in a perpetual state of Shikai"). Before the name was learned it looked like Rukia's sealed sword scaled up: bronze rectangular tsuba, curved-in long sides with a flame pattern, red-wrapped hilt with two light-blue tassels, flame motif on the short sides, huge brown sheath on a back strap. V
- Original Shikai (named at Urahara's training): no tsuba, no real hilt; the tang is wrapped in cloth; blade about as tall as Ichigo, black with a silver edge, like an oversized khyber knife. The cloth moves by his will (swing like a flail, make a sheath, bandage). He wields it permanently released. V
- Original Shikai after Fullbring influence ("Version 2"): silver hilt with grey wrapping, a short chain at the base, blade reshaped and curving inward near the tip like a trench knife; the cloth still becomes a makeshift sheath on his back. V
- Current Shikai (after his Zanpakuto is reforged by Oetsu Nimaiya from an Asauchi): two plain-black blades. Big one is the old khyber shape with a hollowed strip along the spine; small one is arm-length, trench-knife-like, with an enclosed handle and a hand guard. Big blade = Hollow side, small blade = Quincy side ("the old man"). Hilts are cloth wrapped; big blade worn on back, small on right hip. V
- Shikai command: none needed to release; calling the name "Zangetsu" (Slaying Moon) released the original; first release came when Ichigo called the name at Urahara's shop. V
- Getsuga Tensho (Moon Fang Heaven-Piercer): concentrates Reiatsu at the blade and fires it as a crescent or wave; bigger when the user knows the name; can be fired by pointing the small blade. V
- Getsuga Jujisho (Moon Fang Cross-Shaped Piercer): fires a Getsuga from both blades so the two fuse into a cross-shaped blast. V
- Chain: calls either blade to his hand from a distance with a gesture. V
- Bankai: Tensa Zangetsu (Heaven Chain Slaying Moon). Original Bankai: a black daito-length katana, no cloak of energy; guard shaped like a four-pronged manji; a short chain with a broken link hangs from the hilt; Ichigo's robe becomes a long black red-lined coat with ragged ends; his Reiatsu shoots up as a white pillar (black with crimson edge after he becomes a Visored). Later versions: manji prongs get long and slender after Dangai training, right hand in black glove with chain spiralling up the sleeveless arm; then a white undershirt, black gloves with white x marks, longer blade with three bumps near the tip, jagged curved guard, long coat tails. V
- True Bankai (Tensa Zangetsu with both blades): small black blade is the inner part with a katana-style black-wrapped hilt; the big outer shell forms a slanted base with a guard jutting underneath and a chain looping over the top; the white shell can break off to show the original blade. Still a melee Bankai; Ichigo's look does not change. V
- Bankai abilities: Black Getsuga Tensho (darker, controllable, much faster); huge compressed speed and strength rather than a big summon; Bankai lasts far longer than others because the power is compressed. V
- Saigo no Getsuga Tensho (Final Getsuga Tensho): Ichigo becomes Getsuga itself, hair grows long and black, grey bandages wrap torso, right arm and face, black flame-like markings, tattered black cloak; costs all his Shinigami powers; allows Mugetsu (Moonless Sky), a black blade of energy that blankets the sky. V
- Half-Hollowfication form: white blade of the big sword, Gran Rey Cero, Cero Creciente (Cero plus Getsuga). V
- Spirit: Ichigo's Plot text shows a man standing on a building in his inner world who gives his name as Zangetsu; his look was not described on the page. Hat and coat are from memory. M
- Data-book cite: none seen in this section (manga chapters only). Not read: the dedicated spirit page "Zangetsu (Zanpakuto spirit)".

### Hyorinmaru (Toshiro Hitsugaya) - page: Toshiro Hitsugaya, Zanpakuto section
- Wielder Hitsugaya; ice type, called the strongest ice-type Zanpakuto in Soul Society; Soul Society's weather bends to it. V
- Sealed form: normal katana except the guard, a four-pointed bronze star; light-blue hilt, dark-blue sheath; about 1.4 m long (nodachi-long), so Hitsugaya wears it on his back with a green sash over the right shoulder; the sheath dissolves when drawn. V
- Shikai command: "Sit Upon the Frozen Heavens" (Soten ni Zase, Viz "Reign over the Frosted Heavens"). V
- Shikai look: blade lengthens a little and gains a crescent-shaped blade on the hilt joined to a long metal chain that can extend by will, used for attack or to bind. V
- Shikai power: an ice dragon of Chinese style rises from the blade tip and freezes what it hits; waves of ice from slashes; ice also coats the chain; mere release stirs storms and blizzards. V
- Tenso Juirin (Weather Subjugation): controls the weather and water in the nearby area; works in both forms. V
- Shinku Taso Hyoheki (Multilayer Vacuum Ice Wall): ice wall built with Haineko's ashes inside the layers, so the layers hold air gaps and the wall survives fire. V
- Ryojin Hyoheki (Woven-Ice Wall): defensive wall from fine woven ice threads. V
- Rokuu Hyoketsujin (Six-Clothed Ice Binding-Array): five snowflake-shaped crystals on the ground form a pentagon; stepping in it freezes a pillar of ice around the target. V
- Bankai (incomplete): Daiguren Hyorinmaru (Grand Crimson Lotus Ice Ring). Ice forms on the right arm as a dragon head around the sword hand, the guard turns from a four-pointed to an eight-pointed star; ice grows over the shoulders with two big wings and a long tail, a clawed ice left hand and clawed feet. Three "flowers of ice" with four purple diamond petals each float behind him; petals melt as the fight goes on, and the wiki says the Bankai ends when all twelve are gone. V
- Bankai abilities: Zanyo Ningyo (Lingering Ice Puppet) makes an ice copy of himself, usable once per target; wings wrap round him as a shield; Ryusenka (Dragon Hall Cross) a lotus-bud burst that freezes then shatters; Sennen Hyoro (Thousand Years' Ice Prison) pillars that close in on the enemy; Hyoten Hyakkaso (Frozen Heaven Hundred Flower Funeral) an ice flower for each fallen petal, freezing the target when the last (100th) petal falls; Guncho Tsurara (Icicle Flock) icicle volley from a sword arc; Hyoryu Senbi (Ice Dragon Swirling Tail) ice crescent from a sword swing; Zekku (Void Sever) controls that ice. V
- Complete Bankai (after the final battle with Aizen, 18 months of training): aged adult form, tall and lanky, ice covering shoulders, forearms and knees; freezes or suspends the function of whatever it touches; flash-freeze by hand gesture; Shikai Hyoketsu (Four World Freeze) freezes everything between four landing points. V
- Weakness noted: extreme heat such as Yamamoto's Bankai melts Hyorinmaru in Shikai or Bankai. V
- Data-book cite: none seen on this section. Not read: the spirit page (the Shikai text shows an ice dragon).

### Senbonzakura (Byakuya Kuchiki) - page: Byakuya Kuchiki, Zanpakuto section
- Wielder Byakuya; melee type that controls a swarm; mass of tiny blades that reflect light like petals. V
- Sealed form: ordinary katana; bronze guard with an open frame like a four-pane window; bronze hilt wrapped in lavender cord; white sheath. V
- Shikai command: "Scatter" (Chire). The blade splits into a thousand fine blades that leave the hilt in his hand; they look like cherry blossom petals and are too small and fast to see for what they are. V
- Shikai power: he steers the blades by swinging the hilt; they shred and break through guards; they can be made a wall; "Hurtless Area" (Mushoken) keeps blades out of an 85 cm radius around him unless he allows them. V
- Bankai: Senbonzakura Kageyoshi (Vibrant Display of a Thousand Cherry Blossoms). He drops the sealed sword point-down, it sinks into the ground like water; a landscape darkens and two rows of a thousand giant blades rise either side, then scatter into countless tiny blades. Before the Royal Guard training: about a hundred million blades. V
- Bankai Special: Goukei (Mawscape), a giant sphere of blades closing from every side; Senkei (Slaughterscape), the blades join into a thousand glowing swords in four (later six plus extra) rotating rows, then are drawn into his hand as sealed-form swords for melee, which needs his blood to activate; Ikka Senjinka (Flower of a Thousand Blades in a Single Bite) launches the swords in unison as pink barrage; Shukei: Hakuteiken (Endscape: White Imperial Sword) condenses all swords into one white blade, with white wings and a halo of spiritual energy behind him. V
- Weakness noted: release can be stopped by wrapping the sealed blade in cloth before the command. V
- Data-book cite: none seen on this section.

### Zabimaru (Renji Abarai) - page: Renji Abarai, Zanpakuto section
- Wielder Renji; melee type (whip-sword, later snake and baboon fused). V
- Sealed form: typical katana; rectangular bronze tsuba with a jagged design; red handle and sheath. V
- Shikai command: "Howl" (Hoero, "Roar" in the English dub). The blade becomes a six-segment sword; each segment is wider than the one before it from the hilt, with two pike-like spikes front and back, joined by a stretchable thread so it works as a whip; segments can grow in number; guard and handle stay unchanged. V
- Shikai techniques: Higa Zekko (Bite of a Broken Baboon's Fang) lifts the loose segments into the air for one omnidirectional strike, leaving Renji defenceless; Zaga Shakuho (Snake Fang Red Cannon) wraps both fighters with the blade chain and fires a Hado #31 point-blank. V
- Weakness: can only be fully extended and used three times in a row before he must recover the segments. V
- Bankai: Soo Zabimaru (Twin Kings Snake Tail). Right arm gets a gauntlet like the top half of a snake skull with a red fur cowl; a long bony vertebrae tail trails behind and hangs as a sash; a blade can extend from the snake's mouth; a green fur cowl with a small bone protrusion on his left shoulder, pauldrons forming an armoured collar; bone cords hang from the waist; his Reiatsu turns golden. V
- Bankai abilities: Hihio (Baboon King): the cowl becomes a giant skeletal arm with green fur that crushes bone; flames from the cowl's circular protrusion boost punches; Hikotsu Hagan (Baboon Bone Blasting Rock) defends then bashes; Orochio (Great Snake King): vertebrae unfurl into a tail that wraps the forearm so the Bankai can work as a blunt weapon or whip; Soo Zabimaru Zaga Teppo (Snake Fang Cannon): twists the blade like a key to form spirit jaws and fire a blast; Zazekka (Snake Tongue's Echo) segmented-whip form; Hihi Tensho (Baboon Pelt Reincarnation) sheds the fur to leave skeletal hands that grab; Zagai Zekko (Snake Bone's Absolute Roar) throws a spun Orochio disc; Hikotsu Taiho (Baboon Bone Cannon) orange blast from the arm. V
- Spirit: not read here (page only points to a separate spirit article); the Bankai text shows baboon (green fur cowl) and snake (skull gauntlet) parts. Data-book cite: none seen.

### Sode no Shirayuki (Rukia Kuchiki) - page: Rukia Kuchiki, Zanpakuto section
- Wielder Rukia; ice type. V
- Sealed form: ordinary katana; rectangular tsuba with a flame-like pattern on long sides, curved line on the short sides, inward-curved corners with curved slits above and below the blade, curved lines on both sides of the blade; reddish-brown hilt. V
- Shikai command: "Dance" (Mae); she holds it out and turns it counter-clockwise; blade, hilt and tsuba turn pure white, the tsuba becomes a hollow snowflake-like circle, and a white ribbon grows from the pommel; a rush of cold air follows. The wiki says it is regarded as the most beautiful Zanpakuto in Soul Society. V
- Shikai power: real ability is lowering the wielder's body temperature below freezing, not spreading cold from the blade; allows her to enter cryostasis; can chill the ground, cause ice quakes, nearly absolute zero. V
- Some no Mai, Tsukishiro (First Dance, Moon White): a freezing circle drawn on the ground freezes everything inside it, plus a pillar of light. V
- Tsugi no Mai, Hakuren (Next Dance, White Ripple): stabs the ground four times in a semicircle then releases a large avalanche of cold air. V
- San no Mai, Shirafune (Third Dance, White Sword): gathers moisture into a blade of ice along the sword that keeps freezing what it pierces. V
- Ice-Rope Connection: an ice extension that links her hand to the sword hilt so she can use abilities from a distance. V
- Bankai: Hakka no Togame (Censure of the White Haze). Rukia wears a white ankle-length kimono with lined patterns; clear-ice collar, edges, and wide sleeves; long ribbons tied behind her form many large loops; a small ice flower at the centre of her chest and a half crown of ice round the back of her head; hair and irises turn white; the blade stays Shikai-shaped but is clear ice. V
- Bankai power: reaches absolute zero; pillar of cold mist at release; freezes anything in its path; touching her freezes you; severely limits her mobility and has a time limit and a risk of killing herself. V
- Data-book cite: none seen in this section.

### Ryujin Jakka (Genryusai Shigekuni Yamamoto) - page: Genryusai Shigekuni Yamamoto, Zanpakuto section
- Wielder Yamamoto; fire type, billed as the strongest and oldest fire-type Zanpakuto in Soul Society. V
- Sealed form: usually a wooden cane that can be used as a spear; the cane's wood can be disintegrated to show a standard katana with a dark-purple handle, circular bronze handguard and brown sheath. V
- Shikai command: "Reduce All Creation to Ash" (Banshō Issai Kaijin to Nase). Blade engulfed in flame, the surrounding area bursts into firestorm; felt for miles; flames fire out across Seireitei. V
- Shikai abilities: Jokaku Enjo (Fortress Blaze): walls of flame that form a sphere around the target (held Aizen, Gin and Tosen); Taimatsu (Torch): a controllable wave of flame; Ennetsu Jigoku (Hell of Scorching Flames): seven or more huge pillars of flame around an area, can destroy the user too. V
- Bankai: Zanka no Tachi (Longsword of the Remnant Flame / "Blade of Ember"). The blade becomes an ancient, worn katana, scorched. All flames made by Ryujin Jakka are absorbed into the blade; the heat dries the air and water over a Seireitei-sized area and the sword burns what it cuts out of existence. He says both blade and body are clad in the flames of the Sun. V
- The four Bankai abilities are named for the cardinal directions: East (Higashi) Kyokujitsujin: Rising Sun Edge, automatic, burns out whatever it touches, beyond Blut Vene; West (Nishi) Zanjitsu Gokui: Sunset Hell Robe, invisible, body heat around 15,000,000 C, cannot be touched; South (Minami) Kaka Jumanokusi Daisoji: Great Burial Ranks of the Ten Trillion Fire Dead, raises corpses of those he killed from the ground; North (Kita) Tenchi Kaijin: Heaven and Earth in Ashes, concentrated fire on the blade. V
- Weakness: Zanka no Tachi can only be used a short time because of the heat. V
- Data-book cite: none seen. Note: after Yamamoto's death the blade, scorched and shattered, was returned to the 1st Division barracks.

### Shinso (Gin Ichimaru) - page: Gin Ichimaru, Zanpakuto section
- Wielder Gin; melee type (extending blade). V
- Sealed form: a plain wakizashi (short sword) with a light-blue hilt; the tsuba is made of two slim swirls of metal looping round the blade into an open oval like an "S". V
- Shikai command: "Shoot to kill" (Ikorose). The blade glows white and extends at high speed to impale; can bend when retracting; can swing in wide arcs; max length about a hundred times the original (nickname Hyapponzashi, Hundred-span). V
- Bankai: Kamishini no Yari (God-Killing Spear). It does NOT change shape: it stays a short wakizashi with the same look, so the enemy thinks he never released. V
- Bankai ability: same extension as Shikai, vastly faster and stronger; he once claimed it reaches 13 km at 500 times the speed of sound but later told Aizen he lied about both. Buto (No Step) is a stance with both hands on the hilt at his chest that extends and retracts the blade invisibly; Buto Renjin (Serial Blade) repeats it; Korose, Kamishini no Yari (Kill, God-Killing Spear): the blade turns to dust for an instant when expanding or contracting and leaves a fragment inside the target; a shout of the move name dissolves the target at cell level. V
- Data-book cite: none seen in this section. Of this roster, only Shinso's Bankai keeps its Shikai look.

### Benihime (Kisuke Urahara) - page: Kisuke Urahara, Zanpakuto section
- Wielder Urahara; kido-style, with unusual "red energy" techniques (a female spirit in a male wielder is called rare). V
- Sealed form (current): a sword-cane (shikomizue) with a curved handle and silver base; the Gokon Tekko emblem at the bottom of the shaft can separate a soul from its body. Original sealed form back in the Gotei 13: an average katana with a black sheath worn under his sash, an oval tsuba with a snowflake pattern and a black hilt wrap. V
- Shikai command: "Awaken" (Okiro). Becomes a sleek medium sword; hilt grip has black decorative wrap, bends forward at the end, a pommel shaped like a triple overlap, a crimson tassel at the base; instead of a tsuba, a U-shaped guard with a flower petal design about three inches over the blade; red cord wrapped three times round the hilt with a three-loop bow on the back and folded paper decoration on the front; straight-edged black blade with a silver edge, slanted razor-like tip. V
- Techniques: Nake, Benihime (Scream, Red Princess): crimson energy blasts from sword arcs; can cancel a Cero at point blank; Chikasumi no Tate (Shield of Blood-Mist): hexagonal crimson barrier; Kamisori Benihime (Razor): crimson arc that cuts anything and changes direction; Tsuppane, Benihime (Spurning): draws a circle with the edge to nullify an incoming attack; Shibari, Benihime (Binding): throws a blood-red net; Hiasobi, Benihime, Juzutsunagi (Fire-Playing Beaded Mesh): then stabs the net so orbs of fire go off in a domino chain to a big explosion. V
- Bankai: Kannonbiraki Benihime Aratame (Modification of the Crimson Princess' Dissection at the Doors of Avalokitesvara). Urahara holds the hilt, a large black curtain appears behind him and the spirit comes out: a giant mannequin-like woman with dark braided hair in loops, wearing a revealing red robe. He keeps his sealed sword in combat. V
- Bankai ability: "restructure anything it touches" (fureta mono o tsukuri kaeru): rebuilds targets, including people, objects and special domains; he used it to stitch his own wounds, restore his eyes and make a stitched path through the Gift Bereich; has a limited range, beyond which changes revert. He learned it in three days using the Tenshintai he built. V
- Data-book cite: none seen. Not read: spirit article.

### Suzumebachi (Sui-Feng) - page: Sui-Feng, Zanpakuto section
- Wielder Sui-Feng; poison/assassin melee type. V
- Sealed form: resembles a wakizashi with a yellow hilt reminiscent of a Chinese dao, kept sheathed horizontally across her lower back with a rope. V
- Shikai command: "Sting all Enemies to Death" (Jinteki Shakusetsu). Grasping it in her right hand, the whole sword glows white and shrinks; when the glow fades, it is a black-and-gold vambrace on her right forearm with a small chain linking a stinger blade over her middle finger, about twice a finger long; colours and pattern like a hornet. V
- Nigeki Kessatsu (Death in Two Steps): first stab leaves a butterfly-shaped mark (Hornet's Crest, Homonka, Bee Crest Flower); a second stab on the same mark kills instantly; a larger crest spreads and destroys the body; she can undo the mark at will (Yoruichi once kept it for half an hour). V
- Bankai: Jakuho Raikoben (Viz "Hornet Thunder Duke Whip"). A pillar of Reiatsu goes into the sky before fading; it is a gold armour missile launcher base on her right arm, rising above her shoulder into a face shield (slits to aim), with a large pointed gold cylinder with black markings, twice her own size, the missile. She wraps a heavy metal sash round the building before firing for recoil; she uses it rarely because she thinks it is too large and flashy for a covert agent. V
- Bankai ability: fins pop out of the missile and it tracks its target; the blast cracked the Shiju Salmon and heavily injured Baraggan Louisenbairn and BG9; limit of about one missile every three days by her claim. V
- Data-book cite: none seen in this section.

### Senkaimon (World Penetration Gate) - page: Senkaimon
- Purpose: gateway between Soul Society and the Human World; Shinigami are the users. V
- Soul Society has one permanent Senkaimon: a giant gate in a large courtyard atop a tall tower; only the Kido Corps can officially open it; when the doors open, white light streams up into the sky. High-ranking noble families may have private ones. V
- Passing needs a Jigokucho (Hell Butterfly), which only Shinigami may carry. V
- Captains and lieutenants get an automatic seal (limit to 20% of their power) on the way into the Human World, which can be waived. V
- In the Human World the gate can appear almost anywhere as a traditional Japanese waiting room with shoji doors. A Shinigami opens it by placing a Zanpakuto in front of them in the air and turning it like a key while saying "Unlocking" (Kaijo; Viz "Release"); the doors open and a Jigokucho flies out. V
- Intruders can use the same gate but with no butterfly they are thrown into the Dangai instead; if the Soul Society end closes, the soul is trapped there. V
- Reishi Henkan-Ki (Spirit Exchanger): a device that converts physical material or beings (kishi) into reishi; this is the page's entry for turning physical beings into souls/spirit particles. The page does NOT say it sits at Urahara's or that Humans use it at the Senkaimon; that link is not confirmed on this page. V
- Other variants: Tenkai Ketchu (four pillars with a one Reiri radius swap whole areas, used for Fake Karakura Town; invented by Urahara) and Chokaimon (Royal Guard gate from the Soul King Palace). V
- Data-book cite: Official Character Book 2 MASKED, page 69 (Jigokucho needed to pass) and page 252 (Tenkai Ketchu); Official Character Book SOULs page 259 (Reishi Henkan-Ki). Klub Outside Q&A 758: travel time through a Senkaimon is the same wherever it connects. V

### Jigokucho (Hell Butterfly) - page: Jigokucho
- Look: black body, purple wings with a black outline. V
- Use: guide Shinigami through the Senkaimon so they avoid the Dangai; also messengers carrying orders between Shinigami; tended in Seireitei, usually by new and inexperienced members of the Gotei 13; visible only to spiritually aware beings. V
- Szayelaporro's remark leaves the "Hell" in the name linked to Hell as an open question on the page. Cites: manga chapters (no data book). V

### Dangai (Parsing World / Precipice World) - page: Dangai
- Corridor-like dimension linking Soul Society and the Human World, separate from time and space, floating inside the void called Garganta. Once both a penal colony and a passage. V
- Time runs about 2,000 times faster inside than outside, so one outside hour is about 2,000 hours inside; hence the Kotsu keeps people from lingering. V
- Koryu (Wresting Flow): a current constantly flowing to stop Hollows; it grabs anyone touching the walls or anything spiritual; one foot caught makes escape near impossible; a Zanpakuto drawn in there is trapped. Can be held back with Kaikyo Kotei (Realm Boundary Fixation) using four small forked blades and lots of Reiatsu. V
- Kotsu (Wresting-Surge): a "being of reason" that sweeps the Dangai about once every seven days and kills or traps anything it touches; looks like the same material as the walls, moulded into a bullet-train shape with a golden eye at the upper centre; those it catches are thrown into a different time, normally in hundred-year steps. V
- Souls without a Jigokucho who pass the Senkaimon end up in the Dangai. V
- Data-book cite: Official Character Book 3 UNMASKED, page 51 (Kotsu is a being of reason); other facts cite manga chapters. V

### Asauchi - page: Zanpakuto, section "Asauchi" (the name redirects here)
- An Asauchi (Shallow Hit) is a nameless Zanpakuto; all are forged by Oetsu Nimaiya of the Royal Guard (who invented the Zanpakuto by melding many Shinigami souls). V
- More than 6,000 Gotei 13 members are lent one at the Academy and given it on joining a division; they must spend every waking moment with it and slowly imprint their soul on it, shaping their own Zanpakuto. Asauchi is called the "ultimate Zanpakuto" because it can become anything. V
- If the wielder already has a self-aware spirit, the Asauchi acts as a catalyst, draws the spirit out and is absorbed. V
- When manifested, an Asauchi spirit is a blank humanoid with no features except two small mouths where the eyes would be; it gains traits as the wielder imprints. V
- Kenpachi took an Asauchi from a dead Shinigami; Tosen took his late friend's; Ise-clan members can't make their own because the clan blade (Shinken Hakkyoken) is passed down. V
- The Ichigo page says Zangetsu was reforged by Nimaiya "using an actual Asauchi". V
- Data-book cite: none on the Asauchi paragraph (cited manga/anime only). Reading note: the Zanpakuto page shows the three forms sealed / Shikai / Bankai and says captains must be able to use both released forms. V

### Decisions taken from this section

- The mod's Reishi Converter sits on a Senkaimon and lets living humans pass. That Urahara's own gate has the converter built in for Ichigo's human friends is from memory of the manga (Soul Society arc); the Senkaimon page read today names the device (citing SOULs p.259) but does not say where it is used. M
- Zangetsu has no sealed form in canon; the mod keeps a generic sealed katana (`zanpakuto_sealed`) so every sword has three forms. Game decision, not canon.
- Zabimaru's Bankai in the mod is Hihio Zabimaru (the bone snake with Hikotsu Taiho), the form shown for most of the series; the wiki lists Soo Zabimaru as the true Bankai. Game decision.
- Suzumebachi's "kill in two steps" is a 2.5x second hit in the mod, not an instant kill. Game decision.

## VFX techniques and tutorials (web research, 2026-12-03)

> Read in Chrome page by page. **V** = read on the page today; **S** = reported by a page about another source. Summaries are paraphrased. The browser connection dropped before the last planned pages (a pixel-art effects tutorial, a performance guide, Veil's Quasar/Flare pages), so topics 3 and 4 are thin; see the end. No videos were watched. Version claims are what each page says; nothing here was tested on 26.3.

### Libraries and engines

**Photon (Photon Editor, by KilaBash)** - https://modrinth.com/mod/photon-editor and docs https://low-drag-mc.github.io/LowDragMC-Doc/en/photon2/ - V
In-game Unity-style VFX editor: particle, trail, beam and ribbon emitters, curves and gradients over lifetime, a timeline with loopable "sections" (charge, hold, release) suited to Cero or Bankai charges, shader-graph materials, dynamic lights, fullscreen post-process graphs, particle collision. A "Kila Material" bundles flipbook, dissolve, distortion, colour ramp and soft-edge switches. Licence: "Custom License"; using is free, redistributing or building on the mod has enforced conditions. Modrinth lists NeoForge for 26.3 (also 26.2, 26.1, 1.21.1), but the docs requirements still say Minecraft 1.21.1 / NeoForge 21.1+ and a second library (LDLib2) is needed; the two pages disagree, so check the file page before trusting 26.3. Players would need Photon and LDLib2 installed: a new hard dependency for the pack.

**Veil (FoundryMC)** - https://github.com/FoundryMC/Veil and https://modrinth.com/mod/veil - V
Rendering library: JSON framebuffers, a post-processing pipeline, full shader support, shader injection into vanilla shaders, easings, skeletal "Necromancer" models. LGPL (3.0 on Modrinth). Modrinth lists only 1.21.1 (Fabric, NeoForge), updated about 7 weeks ago; nothing for 26.x on that page.

**Veil internals (DeepWiki, generated from the repo)** - https://deepwiki.com/FoundryMC/Veil/5.3-post-processing-pipelines - S
Describes pipelines as stages reading and writing framebuffers with priorities, defined in JSON. The sidebar lists a bloom renderer, a "Quasar" particle system and a "Flare" effects system (not opened). Generated text, treat as a pointer to the repo, not as a spec.

**Lodestone (Lodestar team, used by Malum)** - https://github.com/LodestarMC/Lodestone and https://www.curseforge.com/minecraft/mc-mods/lodestone - V
Rendering backend: many shaders, a particle system with large per-particle configuration (colour/scale/spin over time, glow), screen shake, custom entity fire effects, world events. LGPL-3. CurseForge lists 1.21.1 (NeoForge/Forge/Fabric), 1.20.1, 1.19.2, 1.18.2; newest file Nov 2025. Not listed for 26.x. (A different Fabric-only mod also named "Lodestone" on Modrinth is unrelated.)

**AAA Particles (Effekseer loader)** - https://www.curseforge.com/minecraft/mc-mods/aaa-particles - V
Loads Effekseer `.efkefc` effects (authored in the free Effekseer editor, which has ribbon, ring, model and distortion nodes) from resource packs. MIT licence. Lists NeoForge/Fabric for 26.1 and 26.1.2 (files Oct 2026), also 1.21.1 and 1.20.1; no 26.3 on the page. Authoring is done in an external tool, so effects could be built outside the mod and shipped as data; adds a dependency.

### Minecraft rendering on current versions

**Fabric docs, Rendering in the World (tagged 26.3)** - https://docs.fabricmc.net/develop/rendering/world - V
Shows the modern two-phase render: extract data into immutable render states, then draw. A custom `RenderPipeline` is built from a snippet (`RenderPipeline.builder(...).withLocation(...).withDepthStencilState(...)`, e.g. no depth test), geometry goes into a `StagedVertexBuffer`, and drawing sets pipeline, uniforms and buffers on a `RenderPass`. On 26.3 the page uses a mixin to reach the render pass because Fabric API does not expose it. Takeaway: the old `RenderType` / `RenderSystem.enableBlend` approach is gone; additive glow or ribbon meshes mean defining a pipeline with a blend function. Fabric page, so NeoForge hooks differ; must be checked against `neoforge-sources-26.3`.

**Fabric docs, Creating Custom Particles (26.3)** - https://docs.fabricmc.net/develop/rendering/particles/creating-particles - V
Particle JSON can list several textures, which the particle cycles through: the cheapest flipbook. Matches how the mod's particles are registered.

**Iris mod compatibility (DeepWiki)** - https://deepwiki.com/IrisShaders/Iris/6.1-mod-compatibility - S
Iris replaces the level renderer; custom render types and pipelines must be mapped to Iris programs, and mods using vanilla core shaders break under it. Takeaway: any custom shader or pipeline is a risk for players with shader packs; plain translucent quads stay safe. Page is from the 1.21-era codebase.

### VFX fundamentals

**RealtimeVFX wiki: Erosion** - https://realtimevfx.fandom.com/wiki/Erosion - V
Dissolve fades a particle by thresholding a greyscale mask against a rising value, so it breaks up with detail instead of fading evenly. Short page. Without shaders, approximated by a flipbook whose frames eat away.

**RealtimeVFX wiki: Flipbook** - https://realtimevfx.fandom.com/wiki/Flipbook - V
Frames laid out in a grid, played by stepping UVs. Short page; confirms the term and approach only. (The UV Distortion page on the same wiki is empty.)

**Animationclub School, The Art of Smears** - https://animationclub.school/blog/the-art-of-smears-in-2d-animation - V
Smears are deliberately stretched or doubled frames on very fast actions; keep them for one frame ("on ones"), because held longer they read as a static shape. Use only on sharp, fast moves, not slow ones. Applies to the first frame of a slash: a stretched, bright arc for one or two ticks, then the settled trail.

**Unity Discussions, Smooth Sword Trails with VFX Graph** - https://discussions.unity.com/t/smooth-sword-trails-with-vfx-graph/1642415 - V
A fast sword gives one sample per frame, so a trail strip looks angular. The accepted fix is to interpolate with Bezier curves between recent positions (spawn extra points per frame along the curve) and feed tangents to the strip. Directly applicable to a swing ribbon sampled per tick: keep the last 3 to 4 tip positions and subdivide with a spline.

**Animation smears, impact frames, anticipation (Cleaners library, carried over)** - see section 5 above - S
Primary vs secondary reads, layered feedback, anticipation timing: already recorded there; not re-read.

### Pixel art and performance (thin)

Searches for pixel-art effect tutorials returned a Claude-skill page for a procedural effects tool (not opened, not relevant) and Slynyrd's blog index (read; only the landscape article was shown, nothing on effects). Searches for Minecraft particle performance returned a player-side mod guide (not opened). No source was read for dithered glow or particle budgets. Engine facts known without a page: translucent quads cost fill rate (overdraw) more than count, so large soft quads and many layered discs are the expensive case; keep large screen-covering sprites short-lived.

### Recommendations for this mod

Current state (read in `BleachParticle.java`): one `SingleQuadParticle` class on the vanilla `TRANSLUCENT` layer, so no additive blending and no custom geometry.

| # | Upgrade | Source | Effort | Risk |
|---|---|---|---|---|
| 1 | One-tick smear frame at the start of each slash (stretched bright arc, then trail), anticipation before it | Animationclub smears; Cleaners notes | small | none |
| 2 | Hot-core colour ramp: white-yellow core sprite on top of a saturated mid layer and a dark outline layer, drawn from the same palette | Riot style guide (section 5); Photon colour ramp idea | small | none |
| 3 | Multi-texture flipbooks for slash arcs and burst rings using the particle JSON texture list (6 to 8 frames, last frames eroded) | Fabric particles docs; RealtimeVFX Flipbook and Erosion | small | art time only |
| 4 | Spline-smoothed sword swing ribbon trail (sample tip each tick, Bezier-subdivide, render as a quad strip) | Unity smooth-trail thread | medium | needs a custom quad-strip draw on the new pipeline API |
| 5 | Additive-blended glow pipeline for cores, auras and Cero (custom `RenderPipeline` with additive blend, no depth write) | Fabric Rendering in the World | medium | API differs on NeoForge, must verify; shader packs may ignore or break it |
| 6 | Real beam mesh for Cero: camera-facing quad strip along the ray with scrolling noise UV and a pulsing width, plus a hot core strip | Fabric pipeline docs; Photon beam emitters (concept) | medium | same custom-geometry risk as 5 |
| 7 | Impact flash: 2 to 3 tick full-screen or large-sprite white flash on big hits, with a micro hit-pause and small FOV kick (reduced-motion off switch) | Cleaners/Nijman notes (section 5); Lodestone screen shake as precedent | small | motion comfort; keep behind the existing reduced-motion switch |
| 8 | Ground-aligned decals (scorch ring, ice crust) as flat oriented quads that fade by erosion frames | RealtimeVFX Erosion | small | overdraw if many; cap count |
| 9 | Shockwave ring with a distortion look faked by an expanding thin bright ring plus a faint darker inner ring (no screen shader) | Cleaners layering notes; Veil/Photon distortion exist but are not needed | small | none; true screen distortion would need post-effects (large, shader-pack risk) |
| 10 | Evaluate Photon as an optional authoring tool or dependency only after reading its 26.3 file page and licence; do not depend on Veil or Lodestone (no 26.x on their pages) | Photon, Veil, Lodestone pages | large | extra dependency in the pack, licence terms, version mismatch between pages |
| 11 | Particle budget: cap long-lived large translucent quads, merge layers that overlap fully, shorten lifetimes of screen-size sprites | general engine knowledge, M | small | none |

## GeckoLib 5.5.7: missing models and animations (Creature Engineer, 2026-12-03)

- A missing model id is not fatal: `BakedModelCache.getModel` logs an error and returns a "missingno" cube. Source: `References/ModdingDocs/geckolib-source-26.3/common/.../cache/BakedModelCache.java`. **V**
- A missing animation name is not fatal but is costly: `BakedAnimationCache.getAnimation` logs an error and returns null, `AnimationController.initializeNewAnimation` then gets no timeline and retries on every render frame (log spam each frame). Source: `cache/BakedAnimationCache.java`, `animation/AnimationController.java`. **V**
- Decision: the entity lane checks `GeckoLibResources.getBakedAnimations().cache()` itself and falls back to the nearest existing animation name (`entity/Anim.java`), stopping the controller if none exist; whole-model stand-ins come from a fallback map in `client/EntityClient.java`.
- `GeoEntityRenderer.getDeathMaxRotation(GeoRenderState)` (default 90) is the 5.5.7 name for the death tip-over; `AutoGlowingGeoLayer` derives `<texture>_glowmask.png` from the renderer's current texture. **V**

## Orbital Railgun: how its visuals are made (source read 2026-12-03)

Sources: `github.com/Mishkis/orbital-railgun` (Fabric, MIT licence, by Mishkis), files `shaders/program/strike.fsh`, `chromatic_abjuration.fsh`, `gui.fsh`, `shaders/post/orbital_railgun.json`, `client/rendering/AbstractOrbitalRailgunShader.java`, `util/OrbitalRailgunStrikeManager.java`. 26.3 facts from `References/ModdingDocs`. We take the technique only and write our own shaders.

### What the mod does

- **No particles, no textures, no models for the strike.** The whole effect is one full-screen fragment shader run after the world is drawn, followed by a chromatic aberration pass, then a blit back to the screen. **V**
- **It is anchored in the world, not on the screen.** The shader reads the depth buffer, and with the inverse projection matrix, the model-view matrix and the camera position it rebuilds the world position of every pixel. Everything is then computed relative to the strike's block position, so the effect stays put while the camera moves. **V**
- **Solid shapes are ray-marched signed distance fields.** For each pixel it marches a ray from the camera through a distance function (a growing sphere, six orbiting spheres made by repeating one sphere around a circle, vertical beams, a final cylinder), blended with a smooth minimum so they melt into each other. A hit is shown only if it is nearer than the world depth at that pixel, so blocks hide the shapes correctly. **V**
- **Glow comes from distance, not blur.** Brightness is `k / distance²` to the shape, added to the scene colour. Rings are `1 / abs(fract(distance - time) - 0.5)`: thin bright lines that travel outward over the terrain because the distance is measured from each pixel's world position. **V**
- **The scene itself is re-lit.** The final colour is `scene colour x shockwave(world position)`, so the ground darkens and flashes as rings cross it; near the end the whole view fades to white. **V**
- **One clock drives everything.** A single time uniform (client ticks + partial tick, in seconds) is cut into phases: 4 s targeting rune on the ground, 32 s build-up, then the explosion. Every motion is a formula of that time (eased with powers), so nothing is keyframed. **V**
- **Aftershock:** the chromatic aberration pass shifts red, green and blue by a rotating offset whose size peaks just after impact and falls off with the camera's distance to the strike; it is weighted toward the screen edges. **V**
- **Targeting view:** a second shader draws a wireframe box on the aimed block (SDF again), a rotating ground reticle of the blast radius, scan lines and per-pixel hash noise. **V**
- **Server side is tiny:** a timer, a pull toward the centre for the last 15 s, then one frame that deletes a 24-block-radius column and kills entities. The drama is all in the shader. **V**
- **Costs and limits:** up to 800 ray-march steps per pixel; breaks under Iris/Oculus shader packs (the forks say so and one addon exists only to fix that); photosensitivity warning on the mod page. **V** (read), performance not measured **M**
- It uses the Satin API (Fabric) for the managed post shader and depth access; later ports replaced Satin with the vanilla post chain. **S** (port pages, not read in source)

### What 26.3 gives us for the same technique

- Post effects are data: `assets/<ns>/post_effect/<id>.json`, passes with `vertex_shader`, `fragment_shader`, `inputs`, `output`, `uniforms`. An input may be `{"sampler_name": "Depth", "target": "minecraft:main", "use_depth_buffer": true}`, so depth is readable without any library. Source: `PostChainConfig.java`, `PostPass.java`. **V**
- Full-screen triangle vertex shader already exists: `minecraft:core/screenquad`. **V**
- Every post pass gets the default uniform blocks (`RenderSystem.bindDefaultUniforms`): `Globals` holds `CameraBlockPos`, `CameraOffset`, `GameTime`, `ScreenSize`. So camera position and a clock are free. **V**
- `LocalPlayer.setActivePostEffects(List<Identifier>)` turns post effects on for the local player; `GameRenderer` applies every requested one each frame. There is even a vanilla `ClientboundPostEffectsPacket`. **V**
- **Gap:** uniforms declared in the JSON are baked into a fixed buffer when the chain loads (`PostPass` constructor). There is no public way to change them per frame, and no inverse view-projection matrix is supplied. A world-anchored effect needs both (strike position, effect age, matrix). **V**
- **Way round the gap:** NeoForge `FrameGraphSetupEvent` (game bus, client) hands us the frame graph, the level targets, the camera state and the model-view matrix each frame. We add our own pass there with our own `RenderPipeline` (registered in `RegisterRenderPipelinesEvent`) and our own uniform buffer written each frame. **V** that the event and its getters exist; the pass itself is not written or tested **M**

### Proposed (not yet approved by the owner)

- Add one world-anchored screen pass to the VFX lane ("big moment" pass) and use it only for rare, large effects: Bankai release, Cero Oscuras, Hakka no Togame, Kyokujitsujin, Jakuho Raikoben impact, Kakaku Cannon launch, Espada Resurrección, Senkaimon and Garganta opening. Ordinary slashes and small hits stay particles and ribbons.
- Keep ray-march steps low (64 or fewer) and shapes simple (sphere, pillar, ring, crescent); the railgun's 800 steps is not a budget we copy.
- Up to 4 effects active at once in the pass (array of position, age, kind, colour); extra ones fall back to the particle version.
- Chromatic aberration, white-out and scene darkening obey the existing reduced-motion switch; with a shader pack active the pass is skipped and the particle version plays instead.

## 26.3 rendering API as used by the VFX lane (verified 2026-12-03, VFX pass 2)

Paths are under `References/ModdingDocs/`. **V** = read in source; behaviour in the running game is not yet seen.

- **Particle layers are records.** `SingleQuadParticle.Layer(boolean translucent, Identifier atlas, RenderPipeline, @Nullable OitPipelineSet)`; a particle picks one by overriding `getLayer()`. `QuadParticleFeatureRenderer` draws any layer and throws if OIT is on and the set is null. Source: `minecraft-sources-26.3/net/minecraft/client/particle/SingleQuadParticle.java`, `.../renderer/feature/QuadParticleFeatureRenderer.java`. **V**
- **Additive blend without new GLSL.** `RenderPipelines.PARTICLE_SNIPPET` + `ColorTargetState(BlendFunction.LIGHTNING)` (SRC_ALPHA, ONE) + `DepthStencilState(CompareOp.GREATER_THAN_OR_EQUAL, false)`; the OIT variant is `OIT_PARTICLE_SNIPPET` with define `OIT_ADDITIVE`, as vanilla's energy swirl. Source: `.../client/renderer/RenderPipelines.java`, `assets/minecraft/shaders/include/oit.glsl`. **V**
- **Registering pipelines:** NeoForge `RegisterRenderPipelinesEvent` (mod bus): `registerPipeline`, `registerOitPipelineSet`. Source: `neoforge-sources-26.3/.../client/event/RegisterRenderPipelinesEvent.java`. **V**
- **Free erosion.** `core/particle.fsh` discards alpha below 0.1, so noise in a sprite's alpha makes an alpha fade dissolve it. **V**
- **Custom meshes:** NeoForge `SubmitCustomGeometryEvent` (game bus) gives `getSubmitNodeCollector()` and a fresh `PoseStack` (camera-relative coordinates); `submitCustomGeometry(pose, RenderType, (pose, VertexConsumer) -> ...)`; a `RenderType` with blending goes to the translucent bucket. `RenderType.create(name, RenderSetup.builder(pipeline).withTexture("Sampler0", id, () -> RenderSystem.getSamplerCache().getRepeat(FilterMode.LINEAR)).useLightmap().setOitPipelines(set).createRenderSetup())`. Source: `.../client/event/SubmitCustomGeometryEvent.java`, `.../renderer/rendertype/RenderSetup.java`. **V**
- **Frame state for meshes:** `ExtractLevelRenderStateEvent` (game bus): `getCamera().position()`, `getDeltaTracker().getGameTimeDeltaPartialTick(false)`. **V**
- **`VertexConsumer.addVertex(Matrix4f/Pose, ...)` allocates** a `Vector3f`; the float overload `addVertex(x, y, z)` does not. **V**
- **Swing progress:** `LivingEntity.getSwingAnimation(partial)` (0..1), `isSwinging()`, `getCurrentSwing()`. The hand position itself is not exposed to client logic, so the swing ribbon models the blade tip. **V**
- **Reading another lane's component without importing it:** `BuiltInRegistries.DATA_COMPONENT_TYPE.getValue(Identifier)` then `stack.get(type)`. **V**
- **Client commands and HUD layers:** `RegisterClientCommandsEvent.getDispatcher()`; `RegisterGuiLayersEvent.registerAbove(VanillaGuiLayers.CAMERA_OVERLAYS, id, (GuiGraphicsExtractor, DeltaTracker) -> ...)`. **V**
- **`FrameGraphSetupEvent` cannot draw over the finished level.** It fires in `LevelRenderer.render` before vanilla adds its passes; `FrameGraphBuilder.resolvePassOrder` runs every reader of a handle version before that handle's next writer, so a pass added there that reads or writes `targets.main` runs before vanilla's `clear` pass. Source: `.../client/renderer/LevelRenderer.java` (line ~249), `com/mojang/blaze3d/framegraph/FrameGraphBuilder.java`. **V**
- **Full-screen pass after the level instead:** `RenderLevelStageEvent.AfterLevel` fires in `GameRenderer.renderLevel` after `LevelRenderer.render` and before the hand, with no open render pass. There: `RenderTarget.copyColorFrom(main)` into an own `TextureTarget` (main colour is `RGBA8_UNORM`, `MainTarget`), then `createCommandEncoder().createRenderPass(label, main.getColorTextureView(), Optional.empty(), null, OptionalDouble.empty())`, `setPipeline(RenderSystem.getCompiledPipelineNullable(p))` (null when the shader fails), `bindDefaultUniforms`, `setUniform(name, buffer)` / `setUniform(samplerName, view, sampler)`, `draw(3, 1, 0, 0)` with `core/screenquad`; a per-frame uniform buffer is a `MappableRingBuffer(label, USAGE_UNIFORM | USAGE_MAP_WRITE, size)` filled with `Std140Builder.intoBuffer(buffer.map(false, true).data())`, then `rotate()` — the same steps as vanilla `PostPass`. Depth is reversed (cleared to 0, near and far swapped in `Projection.getMatrix`) and 0..1 or -1..1 by `getDeviceInfo().isZZeroToOne()`. Source: `.../client/renderer/GameRenderer.java` (renderLevel), `.../client/renderer/PostPass.java`, `.../client/renderer/Projection.java`. **V** (source); not seen running **M**
- **Shader-pack check:** no API; the lane checks `ModList.get().isLoaded("iris") || isLoaded("oculus")` and skips the pass. **S**

## Charm slots and keys (Systems, 2026-12-03)

- **Modifier bindings win.** `KeyMappingLookup.getAll` adds bindings with the held modifier and only falls back to `KeyModifier.NONE` bindings when none matched, so Shift + C (charm screen) does not also fire plain C (mask). `KeyModifier.NONE.isActive` is true for IN_GAME keys whatever is held. Source: `neoforge-sources-26.3/net/neoforged/neoforge/client/settings/KeyMappingLookup.java`, `KeyModifier.java`. **V**
- **Vanilla 26.3 defaults on Z X C V** (SDL codes 29, 27, 6, 25): X = Load Hotbar Activator, C = Save Hotbar Activator (Creative, used with a number key); C, V, X also appear as F3 debug combos (crash, copy location, dump version, improved transparency), which need F3 held. Z is free. Source: `minecraft-sources-26.3/net/minecraft/client/Options.java`. **V**
- **Pack bindings** (`Upgrade Anything (PvP)/options.txt`): Upgrade Arsenal binds Z (`move_1`), V (`move_2`), R (`cast`), H (`next`); JourneyMap binds C (`fullscreen_chat_position`, full-screen map only) and G. **V**
- **Container screen in 26.3:** `AbstractContainerScreen(menu, inventory, title, w, h)`, background in `extractBackground(GuiGraphicsExtractor, mouseX, mouseY, partial)` with `graphics.blit(RenderPipelines.GUI_TEXTURED, id, x, y, u, v, w, h, texW, texH)` and `graphics.fill(x0, y0, x1, y1, argb)`; screens registered with `RegisterMenuScreensEvent.register(menuType, Screen::new)`. Source: `minecraft-sources-26.3/.../client/gui/screens/inventory/HopperScreen.java`, `neoforge-sources-26.3/.../client/event/RegisterMenuScreensEvent.java`. **V**
- **Attachments on death:** `copyOnDeath()` copies on respawn whatever the gamerule; to drop with the inventory, empty the attachment in `LivingDropsEvent` (adding `player.createItemStackToDrop(stack, true, false)` to `getDrops()`) when `GameRules.KEEP_INVENTORY` is off. Source: `neoforge-sources-26.3/.../attachment/AttachmentInternals.java`, `minecraft-sources-26.3/.../world/entity/player/Player.java` (`dropEquipment`). **V**

## Creature lane: scaling, merchants, faint rendering, loot format (Creature, 2026-12-03)

- **Upgrade Arsenal scaling** (`References/UpgradeAnything/ua-50-source/.../upgradearsenal/Scaling.java`): `onJoin` (EntityJoinLevelEvent, not when loaded from disk) only looks at `Mob` instances that also implement `Enemy`, and skips any whose scoreboard tags (`entityTags()`) contain `upgradearsenal.scaled`; it judges one tick later and adds that tag itself. Bosses are those tagged `upgradearsenal.boss` (plus Ender Dragon, Wither, its own bosses) and get per-player damage scaling instead; our mobs never carry that tag. So `addTag("upgradearsenal.scaled")` in the constructor exempts a mob for good (the tag is saved). Non-`Enemy` mobs (captains, Soul Reapers, Jidanbo, Plus, Urahara) were never scaled anyway. **V**
- **Vanilla merchant screen from any entity:** implement `Merchant` (`getOffers`, `notifyTrade` must call `offer.increaseUses()`, `stillValid`, `setTradingPlayer`) and call the default `openTradingScreen(player, title, level)`; `MerchantMenu.removed` clears the trading player. `MerchantOffer(ItemCost, Optional<ItemCost>, ItemStack, uses, maxUses, xp, priceMultiplier)`, `resetUses()` restocks. Source: `minecraft-sources-26.3/.../world/item/trading/Merchant.java`, `MerchantOffer.java`, `entity/npc/wanderingtrader/WanderingTrader.java`. **V**
- **GeckoLib 5.5.7 per-frame alpha:** `GeoEntityRenderer.getRenderColor(animatable, null, partialTick)` returns the ARGB tint used for every vertex (vanilla invisibility uses alpha 38); pair it with `getRenderType` returning `RenderTypes.entityTranslucent(texture)`. Source: `geckolib-source-26.3/.../renderer/GeoEntityRenderer.java`, `renderer/base/GeoRendererInternals.java`. **V**
- **26.3 loot table format:** a pool takes a single `"condition"` object with `"type"` (use `minecraft:all_of` with `"terms"` for several), and entries take `"modifier"` (not `"functions"`); the old `"conditions"` array is an unknown field and is silently ignored, so the pool always drops. Source: `minecraft-sources-26.3/.../storage/loot/LootPool.java`, `data/minecraft/loot_table/entities/wither_skeleton.json`. **V**

## Held item models (26.3) (Modeler, 2026-12-03)

How an item keeps its drawn sprite in the inventory but becomes a 3D cuboid model in the hands. Tools: `ModSource/tools/models/items/` (`generate_held.py`). All lines read in `References/ModdingDocs/minecraft-sources-26.3`.

- **Item definition switch.** `assets/<ns>/items/<id>.json` may use `"type": "minecraft:select", "property": "minecraft:display_context"` with `cases[].when` a list of context names and a `fallback`. Vanilla `assets/minecraft/items/trident.json` does exactly this: sprite for `gui`, `ground`, `fixed`, `on_shelf`, another model for the rest. We use the same four for the sprite and `bleachmod:item/<id>_held` as the fallback. **V**
- **Context names** (`world/item/ItemDisplayContext.java`): `none`, `thirdperson_lefthand`, `thirdperson_righthand`, `firstperson_lefthand`, `firstperson_righthand`, `head`, `gui`, `ground`, `fixed`, `on_shelf`. **V**
- **Element limits** (`client/resources/model/cuboid/CuboidModelElement.java`, `getPosition`): `from` and `to` must each lie in [-16, 32] on every axis, else the model fails to load ("specifier exceeds the allowed boundaries"). Only the unrotated `from`/`to` are checked; rotated corners may poke past. **V**
- **Element rotation is free.** `rotation` takes either `axis` + `angle` (any float, `SingleAxisRotation`) or `x`, `y`, `z` (any floats, `EulerXYZRotation`, matrix `rotationZYX(z, y, x)` = Rz·Ry·Rx about `origin`), plus optional `rescale`. No 22.5-degree steps and no ±45 limit in 26.3 (`CuboidRotation.java`). **V**
- **Display transforms** (`cuboid/ItemTransform.java`, `ItemTransforms.java`): keys `rotation`, `translation`, `scale`, and NeoForge's `right_rotation` (rotation after scaling). Rotation is applied as `Quaternionf.rotationXYZ` (Rx·Ry·Rz), translation is in 1/16 block and clamped to ±5 blocks (±80), scale clamped to ±4. Order: T · R · S · R_right · T(-0.5). **V**
- **Left hand.** If `thirdperson_lefthand` / `firstperson_lefthand` is missing, the right-hand transform is copied; and whenever a left-hand context renders, `apply(leftHand=true)` negates translation x, rotation y and z (`ItemStackRenderState` line 243). So the left-hand entry should hold the SAME numbers as the right-hand one; the game mirrors it. **V**
- **Textures.** The items atlas (`assets/minecraft/atlases/items.json`) is a `directory` source on `item/`, which lists sub-folders too, so `bleachmod:item/held/<id>` is stitched. Vanilla's spyglass in-hand cuboid model uses an `item/` texture the same way. **V** (sub-folder listing is from `DirectoryLister` calling `listMatchingResources`; not seen running in game: **S**)
- **First-person pose** (`client/renderer/FirstPersonHandsAndItemsRenderer.java`): arm transform translate (±0.56, -0.52, -0.72) before the item transform; the software preview (`heldrender.py`) follows this, the third-person chain in `LivingEntityRenderer` / `ItemInHandLayer`, and the head chain in `CustomHeadLayer`. Preview only; not checked in game. **S**

## Worn charm rendering (26.3) (Systems Engineer, 2026-12-03)

How equipped charms are drawn on the player body. Code: `client/charm/CharmLayer.java`, `CharmAnchors.java`; models by `ModSource/tools/models/items/generate_worn.py`. All lines read in `References/ModdingDocs/{minecraft,neoforge}-sources-26.3`.

- **Attachment sync to watchers.** `AttachmentType.Builder.sync(StreamCodec)` is `sync((holder, to) -> true, codec)`; the handler is asked per player "that can see the holder" and NeoForge sends initial data when a client starts seeing it (`AttachmentSyncHandler` javadoc). So dropping the owner-only predicate is all it takes for other players to know someone's charms. **V** (code read; not seen in a two-client test: **S**)
- **Extra data into the render state.** `RegisterRenderStateModifiersEvent.registerAvatarEntityModifier(AvatarRenderStateModifier)` runs after vanilla extraction for every `AvatarRenderer` (players and mannequins); data goes in with `setRenderData(ContextKey, value)` (`BaseRenderState`, a map; `null` removes). `EntityRenderer.createRenderState(entity, partialTicks)` makes a fresh state each time, so nothing stale carries over. **V**
- **Adding the layer.** `EntityRenderersEvent.AddLayers.getSkins()` / `getPlayerRenderer(PlayerModelType)` give the wide and slim `AvatarRenderer`s; `LivingEntityRenderer.addLayer` is public. Layers get `submit(PoseStack, SubmitNodeCollector, light, state, yRot, xRot)` after the body model is posed, so `PlayerModel.head/body/rightArm/leftArm.translateAndRotate` follow walking, crouching and arm swings (pattern from `CustomHeadLayer`). **V**
- **Rendering an arbitrary model.** `ModelEvent.RegisterStandalone.register(StandaloneModelKey, SimpleUnbakedStandaloneModel)` loads any model JSON by id; the baker lambda can return `ItemQuads.split(model.bakeTopGeometry(model.getTopTextureSlots(), baker, BlockModelRotation.IDENTITY).getAll())`, the same steps `CuboidItemModelWrapper.Unbaked.bake` uses. Fetch with `Minecraft.getModelManager().getStandaloneModel(key)` and draw with `SubmitNodeCollector.submitItem(pose, ItemDisplayContext, light, overlay, outline, tints, ItemQuads, FoilType)` (`displayContext` only matters for the special foil). No item definition is needed, so the charm's own item model is untouched. **V**
- **Placement chain** (also used by the preview): part transform, anchor translate (pixels/16), yaw/pitch/roll, then `rotY 180, scale(s, -s, -s), translate(-0.5)` like `CustomHeadLayer.translateToHead`, so a model's north face is the front and model +X is the wearer's right. **V** (anchors themselves not seen in game: **S**)
- **Coplanar faces z-fight.** Two overlapping element faces on the same plane facing the same way flicker; the worn generator offsets such faces by 0.01 to 0.03 units (stepped discs stand forward band by band). **M** (general rendering knowledge)

## Worn armour layers (26.3) (Artist, 2026-12-03)

What the equipment-layer textures can and cannot do. Drawn by `ModSource/tools/textures/garments.py`; source read in `References/ModdingDocs/minecraft-sources-26.3/net/minecraft/client/model/HumanoidModel.java`.

- **Which boxes each slot draws.** `ADULT_ARMOR_PARTS_PER_SLOT`: head -> `head` (kept with its children, so the `hat` box at UV (32,0) renders too, `HAT_OVERLAY_SCALE` 0.5 further out); chest -> body + both arms; legs -> body + both legs; feet -> both legs. The helmet can use the hat region as an outer shell (hood rim, crest) over an inner face layer. **V**
- **Draw order by size.** Head/chest/feet use the outer deformation, legs the inner one; legs and boots boxes get a further -0.1 (`createBaseArmorMesh`). So the chest layer sits outside the leggings waist: a kosode must end (transparent rows) where the hakama himo should show, and boots always cover the hakama hem rows they paint. **V**
- **Mirroring.** `left_arm` / `left_leg` use the right limb's UV with `.mirror()`, so every limb texture serves both sides: front x0 = outer edge, the u=0 face = outer side. **V**
- **Silhouette.** Boxes are only inflated copies of the body, so a flaring hakama or a knee-length haori cannot be shown by texture; it would need a custom armour model (GeckoLib armour or a `HumanoidModel` subclass via `IClientItemExtensions`). **V** (box geometry) / **M** (the model-extension route, not checked)

## Sleeping without setting spawn (hide bedroll, Expansion 13.1)

Source read in `References/ModdingDocs/minecraft-sources-26.3/net/minecraft/world/level/block/StrawBedBlock.java`, `AbstractBedBlock.java`, `world/attribute/BedRule.java` and `server/level/ServerPlayer.startSleepInBed`.

- **26.3 has a vanilla straw bed.** `StrawBedBlock extends AbstractBedBlock`; whether a bed lets you sleep, sets spawn, or breaks is a `BedRule(canSleep, canSetSpawn, destroyOnUse, destroyOnLeave, errorMessage)` read through the public, overridable `AbstractBedBlock.getBedRule(level, pos)`. `ServerPlayer.startSleepInBed` only calls `setRespawnPosition` when `rule.canSetSpawn(level)`. The straw bed's default rule is `DESTROY_ON_LEAVE` (sleep when dark, never set spawn, break on waking). **V**
- **Decision.** `HideBedrollBlock` subclasses `StrawBedBlock` and returns its own rule (sleep when dark, never set spawn, not destroyed, in every dimension), reusing the straw bed's models as parents. No sleeping events needed. **V** (source) / not seen in game.

## Worldgen and wood sets in 26.3 (World Builder, 2026-12-03)

Source read in `References/ModdingDocs/minecraft-sources-26.3` (`core/registries/Registries.java`, `world/level/levelgen/feature/`, `world/item/Item.java`, `world/item/Items.java`, `data/minecraft/block_transformer/axe.json`) and `neoforge-sources-26.3` (`registries/datamaps/builtin/NeoForgeDataMaps.java`, `Transformable.java`, `data/neoforge/data_maps/block/flammable.json`, `client/event/ViewportEvent.java`).

- **Feature registries were renamed.** `Registries.FEATURE` (`worldgen/feature`) now holds the configured features (`Feature` is an interface whose records carry their config); feature types are codecs in `Registries.FEATURE_TYPE` (`worldgen/feature_type`). A custom feature is a record implementing `Feature` plus a `MapCodec` registered there (`world/WorldFeatures.java`, `MenosTrunkFeature`). Block state fields in feature JSON accept `"id"` or `{"id", "properties"}`. **V**
- **Fuel and compost are item properties.** `Item.Properties.cookingFuel(ContextIntProviders.COOKING_TIME_*)` and `.compostable(ContextIntProviders.COMPOSTABLE_*)`; no fuel data map. **V**
- **Axe stripping is data.** Vanilla keeps it in `data/minecraft/block_transformer/axe.json`; a mod appends with the NeoForge data map `data/neoforge/data_maps/block/transformables.json` (`{"transformer": "minecraft:axe", "transform_data": {...}}`). Flammability is the `neoforge:flammable` block data map (`burn_odds`, `ignite_odds`). **V**
- **Doors, trapdoors, gates.** `DoorBlock`/`TrapDoorBlock` take a `BlockSetType` (sounds); `new BlockSetType(name)` gives wooden defaults. `FenceGateBlock` has a constructor taking the open/close sounds directly, so no `WoodType` (which only feeds signs and boats) is needed. Door items must be `DoubleHighBlockItem`. **V**
- **Fog colour.** `ViewportEvent.ComputeFogColor` (NeoForge bus, client) still exists; the Hollow tide's red fog uses it. The client knows the game time (`ClientboundSetTimePacket`), so a game-time-based event needs no sync. **V** / not seen in game.

## 3D armour parts (26.3) (Armour Modeler, 2026-12-03)

How the armour sets get real geometry on the player. Code: `client/armor/ArmorGeometryLayer.java`, `ArmorParts.java` (the table), `ArmorClient.java`; models by `ModSource/tools/models/armor/generate_armor.py`. Lines read in `References/ModdingDocs/{minecraft,neoforge}-sources-26.3`.

- **Worn armour is already in the render state.** `HumanoidRenderState` has public `headEquipment`, `chestEquipment`, `legsEquipment`, `feetEquipment` (`ItemStack`), filled by vanilla extraction for every humanoid, so a layer can read them with no render-state modifier and no sync. **V**
- **Approach: a render layer, not GeckoLib armour.** The charm route (standalone models baked to `ItemQuads`, drawn with `SubmitNodeCollector.submitItem` after `model.root()` + part `translateAndRotate`) does everything needed and leaves the item classes in `combat/` untouched; GeckoLib armour would need the items changed. **V** (API) / not seen in game.
- **Following the pose.** The layer runs after `setupAnim`, so `PlayerModel.rightLeg/leftLeg/rightArm/leftArm/body` hold the current `xRot`, `x/y/z` and `visible` (sneaking: `body.xRot = 0.5`, legs `z += 4`, arms `xRot += 0.4`, `HumanoidModel.setupAnim`). Hanging panels pitch about their top edge by the leg angle (negative `xRot` = forward), sleeves counter their arm's `xRot`, capes use `AvatarRenderState.capeFlap/capeLean/capeLean2` as `PlayerCapeModel` does. Leg swing reaches about 1.4 x walk speed rad, so panels are clamped at 1.25 rad. **V** (source) / sway gains are guesses (**S**).
- **`ModelPart.translateAndRotate`** = translate(x/16, y/16, z/16) then `rotationZYX(zRot, yRot, xRot)`; `PoseStack.rotate(Axis, radians)` and `rotateDegrees` exist. **V**
- **Shell sizes to stay outside** (`HumanoidModel.createArmorMeshSet`, inner 0.5 / outer 1.0, legs -0.1): chest body +-5 x, +-3 z; leggings body +-4.5, legs +-2.4; boots legs +-2.9; helmet +-5 and hat +-5.5. **V**
- **Free element rotation** (`CuboidRotation`, any angle, Rz*Ry*Rx) lets pleated panels be lofted from tilted strips; extents still must stay in [-16, 32], i.e. within 24 px of the anchor. **V**
- **Item atlas.** Part textures sit in `textures/item/armor/`, stitched by the `item/` directory source the same way `item/worn/` is. **S** (same as the charm finding; not seen in game)

## Review fixes (Integration Engineer, 2026-12-03)

Lines read in `References/ModdingDocs/{minecraft,neoforge}-sources-26.3`.

- **Optional render pipelines.** `RegisterRenderPipelinesEvent` has `registerPipeline` (required: a compile failure stops loading) and `registerOptionalPipeline`; `RenderSystem.getCompiledPipelineNullable` returns null for one that failed. The big-moment pass is now optional and already turns itself off on null. **V** (source) / not seen in game.
- **Chunk-generation spawns ignore `LevelEvent.PotentialSpawns`.** `NaturalSpawner.mobsAt` (tick spawning) passes the list through `EventHooks.getPotentialSpawns`, but `spawnMobsForChunkGeneration` reads only the biome's `natural_mob_spawns` CREATURE list (probability `gameplay/creature_world_gen_spawn_probability`, default 0.1). Tick spawning of CREATURE only runs every 400 game ticks. So a rare creature added only by the event almost never appears; Bawabawa is now also in `hueco_dunes` (written by `tools/world_data.py`). **V**
- **Armour stand UV layout** (`ArmorStandModel.createBodyLayer`, 64x64): head 0,0 (2x7x2); right leg 8,0 (2x11x2); right body stick 16,0 (2x7x2); right arm 24,0 (2x12x2); left arm 32,16; left leg 40,16; left body stick 48,16; body 0,26 (12x3x3); base plate 0,32 (12x1x12); shoulder stick 0,48 (8x2x2). The Training Dummy skin (`tools/textures/combat_new.py`, `training_dummy_skin`) is drawn into these boxes. **V**
- **Synced owner.** `EntityDataSerializers.OPTIONAL_LIVING_ENTITY_REFERENCE` (`Optional<EntityReference<LivingEntity>>`, `EntityReference.of(UUID)`, `getUUID()`) lets the client know a pet's owner, so `mobInteract` answers the same on both sides. **V**
- **Merchant results are one stack.** A `MerchantOffer` result is a single `ItemStack`, so a Kan payout above 64 coins cannot be exact in the slot; `TraderEntity.notifyTrade` (called once per completed trade) hands over the remainder. **V** (source) / not seen in game.

## Tea set, ores, bait variants (Integration Engineer, 2026-12-03)

Design: `Design/Expansion.md` section 23. Lines read in `References/ModdingDocs/{minecraft,neoforge}-sources-26.3`.

- **Biome modifiers.** NeoForge reads `data/<modid>/neoforge/biome_modifier/*.json`; `{"type": "neoforge:add_features", "biomes": <holder set or #tag>, "features": <id or list>, "step": "underground_ores"}`. Used for Reishi and Soul Silver ore in vanilla biomes; the mod's own biome files get the features directly (step index 6). **V** / not seen in game.
- **Ore config in 26.3.** Configured features live in `worldgen/feature` (not `configured_feature`); an ore target's `state` is a plain block-state string (as vanilla 26.3 writes it), and `tag_match` takes `minecraft:stone_ore_replaceables` / `deepslate_ore_replaceables`. **V**
- **Block state on items.** `DataComponents.BLOCK_STATE` (`BlockItemStateProperties.with/get`) carries block properties on an item and is applied on placement; loot keeps them with the `minecraft:copy_state` function; a recipe result can set it with `"components": {"minecraft:block_state": {"kind": "..."}}`. The kettle's water and the keyed bait's Hollow kind use this, so neither needs a block entity. **V** / recipe component not seen in game.
- **Small 26.3 signature changes met.** `PushReaction.DESTROY` is gone (use `POPPED`); `Player.drop` takes three arguments (used `spawnAtLocation(ServerLevel, stack)`); `MobEffect.applyEffectTick(ServerLevel, LivingEntity, int)` returns boolean; `ItemCooldowns.addCooldown(ItemStack, int)`. **V**
- **Freezing a mob without a new damage path.** `LivingIncomingDamageEvent` (cancel unless `DamageTypeTags.BYPASSES_INVULNERABILITY`) plus `LivingChangeTargetEvent.setNewAboutToBeSetTarget(null)` holds a boxed mob safe and harmless; movement is a -100% attribute modifier. **V** / not seen in game.
- **Existing data checked.** `recipe/seele_schneider.json` is a craftable recipe although `Design/` calls the Seele Schneider loot (left untouched, flagged). No Reishi Crystal ore existed before this batch. **V**

## Fitting the Upgrade Anything pack (Integration Engineer, 2026-12-03)

Read in the shipped jars of the instance `Upgrade Anything (PvP)` with Python zipfile and `javap -p -c` (the 1.4.1 jar wins over the 1.5.0 source in `References/UpgradeAnything/ua-50-source`), plus `References/ModdingDocs`.

- **Upgrade Arsenal 1.4.1 keys** (SDL scancodes in `ClientUiKeys`, `ClientSquads`, `ClientQuests`, `ClientGuide` static inits, no modifiers): R cast selected, **Z technique 1, V technique 2**, B technique 3, N technique 4 (Domain), H next, Y previous, Left Alt wheel (hold), K skill tree, J cursed sight, I quests, U show uses (UNIVERSAL context), comma map, period team, grave ping, semicolon markers, apostrophe minimap. X and C are free. JourneyMap: B create waypoint, J map, G/Tab entity names, C only inside its fullscreen map. **V**
- **Same-key bindings all fire.** NeoForge `KeyMappingLookup.getAll` returns every active mapping on the key; a binding with a modifier only shadows the plain ones while the modifier is held, and with Shift held and no Shift+key binding it falls back to the plain ones. So Z fires bleachmod release and Upgrade Arsenal technique 1 together, V fires Shunpo and technique 2; Shift+Z / Shift+V also fire Upgrade Arsenal's. **V**
- **Commands.** Upgrade Arsenal roots: `arsenal`, `creature`, `disaster`, `fingers`, `horror`, `mahoraga`, `quests`, `shifter`, `shiki`, `squad`, `titan`, `titantown`. No clash with `/bleach`, `/bleachvfx`, `/bleachtest`. `/test` is also vanilla's GameTest command (`Commands` always calls `TestCommand.register`); Brigadier merges ours into it: our children (`mobs`, `items`, `blocks`, `vfx`, `structures`, `clear`, `confirm`, `here`, `tp`, `anim`, `kit`, `player`) do not collide with vanilla's (`run*`, `create`, `locate`, `reset*`, `clear*`, `export*`, `pos`, `stop`, `verify`), and bare `/test` runs our gallery. **V** (source) / not seen in game.
- **First join gives three items.** Upgrade Arsenal `Starter` gives an Upgrader (`upgrader:upgrader`), `Guide.give` gives The Grand Compendium (`upgradearsenal:grand_codex`, at LOW priority), bleachmod gives the Soul Reaper's Handbook. Upgrade Arsenal's quests open with key I, not a book. Two books, no conflict. **V**
- **Upgrader is a gamble, not an upgrade.** `ItemValues.catalog` = every registered item not blacklisted (built-in: air, `SpawnEggItem`, `upgrader:*`, plus `BaseValues`); prices from recipes, loot sampling and a rarity fallback; `UpgraderMenu.applyResult` replaces the input with `new ItemStack(target, count)` (no components). So every bleachmod item is input and target unless blacklisted; config `blacklist` takes item ids only. **V**
- **Form swaps keep components.** Release, Bankai, Soul Affinity, Reforge and the Asauchi naming use `ItemStack.transmuteCopy` (`combat/CombatEvents`, `SoulAffinity`, `Reforge`, `Imprint`), so enchantments and forging survive. **V**
- **Upgrade Arsenal quests are Java, not data.** Paths are `QuestPath` objects registered with the public `Quests.register(QuestPath)` (both sides, before first use; `live` is rebuilt lazily). No JSON, no datapack route. A step is done when all its goals latch while it is open; a step with no rewards is claimed at once. Optional steps open on their `opens` goals; required steps open in order and chapters open when the previous chapter is claimed. Goals: `own`, `ownTag`, `kill`, `killTag`, `mine`, `cleared`, `dimension`, `advancement`, `visited` (any namespace), `count` (fed by public `Quests.count`), `value`/`check` (any server-side number), `step`, `boss`, `any`. Texts are translation keys. Goals are re-read only on its own updates (`Quests.count`/`cleared`, dimension change, login, kills...). **V**
- **Grand Compendium takes no outside content.** `GuideBook.items` lists only items whose namespace is `upgradearsenal` (`GuideData.ours`); topics and mobs come from `/assets/upgradearsenal/guide/{topics,sources}.json` read with `Class.getResourceAsStream` (its own jar, not resource packs) and its own `CreatureDef` families. No registration method. Its "Show uses" (U) index is built from every synced recipe of the types crafting, smelting, blasting, smoking, campfire, stonecutting (`Guide.onSync` sends them), so bleachmod's recipes of those types already show there. In 1.4.1 `Bestiary` is only five sigil items and there is no `PortalAtlas` class (1.5.0 only). **V**
- **Loot modifiers in 26.3** load from `data/<ns>/loot_modifiers/*.json` with no `global_loot_modifiers.json` list (`LootModifierManager`, folder `loot_modifiers`); `neoforge:add_table` has `condition` (single, optional) and `table`; `neoforge:loot_table_id` takes `loot_table_id`; top-level `neoforge:conditions` with `neoforge:mod_loaded` (`modid`) works because NeoForge's `SimpleJsonResourceReloadListener` reads with conditional ops. **V** / not seen in game.
- **Optional dependency.** `[[dependencies.<id>]]` with `type="optional"` loads without the mod but validates its version if present; `ordering="AFTER"`. **V** (neoforge-docs `modfiles.md`)
- **Terralith coverage.** Resolving all biome tags (vanilla, NeoForge `c:`, Tectonic, Upgrade Arsenal, Terralith, bleachmod; no tag uses `replace: true`): Terralith has 95 biomes, 90 in `#minecraft:is_overworld`. Every one of the 90 is in at least one of our overworld structure tags; coverage per tag: roadside shrine and Xcution 45, abandoned clinic 31, Urahara Shop 31, torii shrine 30, Soul Silver ore 25, Quincy ruins 14, soul burial ground 10, Visored warehouse 10, Hollow den and Reishi ore 90. Hollow and Plus spawns are keyed on the dimension (only mushroom fields and deep dark excluded), so they cover Terralith too. **V**
- **Pack animals.** Grudge Hollows count any kill of a `CREATURE`, `WATER_CREATURE` or `AMBIENT` mob (`entity/Grudges`), so Naturalist, Ecologics, Friends and Foes, duck mod and Upgrade Arsenal animals count with no list; latent Reiatsu counts `Enemy` kills. Naturalist's predators (bear, lion, alligator...) count as grudge kills if their category is CREATURE (not checked per mob). **S**
- **Swords.** Upgrade Arsenal puts its 17 swords (bronze to voidite, the katanas, Dragon Bone...) in `#minecraft:swords`, so `combat/Bond` counts them with no change. **V**
- **Stacking bonuses.** bleachmod level gives +0.1 damage and +0.2 max health per level (+5 / +10 at 50, own modifier ids); Upgrade Arsenal pacts add up to +20 health / +10 damage and its skill trees more; they stack. **V** (source) / balance not tested.
- **Upgrade Arsenal bosses and pressure.** None of its mobs is in `c:bosses` and all monsters would rate 3, so a released Soul Reaper would slow and scare its Titans and named bosses. Fixed with ratings (`compat/PackCompat`) and optional `c:bosses` entries. Boss list from the 1.5.0 source (`CreatureKinds`, `DisasterKinds`, `ShifterKinds`, `MenagerieFoes.BOSSES`, `AwakenedReaper`); ids checked against the 1.4.1 jar's lang. **S** (ids V, boss status from source)

## Balance against the pack (Balance Designer, 2026-12-03)

Sources: Upgrade Arsenal 1.5.0 source (`References/UpgradeAnything/ua-50-source`, the pack version the owner balances against), the 1.4.1 jar of the instance (javap) for comparison, Upgrader 1.3.1 jar (javap), FML loader 12.0.17 and NeoForge 26.3 sources. Arithmetic in `Design/Balance.md` section 13.

- **Config types in FML 12 (26.3).** `ModConfig.Type` is `LOCAL / CLIENT / SYNCED / STARTUP`; the docs' `COMMON` and `SERVER` are gone. `SYNCED` is the old server type: loaded at `ServerAboutToStart` from `config/` (per-world override in `<world>/serverconfig/`), sent to clients, default file `<modid>-synced.toml`; `ModContainer.registerConfig(Type, IConfigSpec, String fileName)` names the file. `ModConfigSpec.isLoaded()` guards early reads. **V**
- **One health multiplier on a mob.** A permanent `AttributeModifier` (`ADD_MULTIPLIED_TOTAL`) set in `EntityJoinLevelEvent`, with `loadedFromDisk()` deciding between full health and keeping the share; `AttributeInstance.getModifier(Identifier)` makes it idempotent. Damage dealt: `LivingIncomingDamageEvent.setAmount` keyed on `getSource().getEntity()`. **V** / not seen in game.
- **Upgrade Arsenal stat tables did not change between 1.4.1 and 1.5.0.** `DisasterKinds`, `CreatureKinds`, `ShifterKinds`, `Curses`, `Elites`, `ModItems`, `Metals`, `Gear`, `Armory`, `ArmoryGear`, `LairGear`, `LairKind`, `Fingers`, `Bosses`, `Mobs` diff to zero lines. Top values: Sukuna (Heian) 1,000 health / 18 attack / 18 armour, Colossal 880 / 22, Founding 960 / 18, Special Grade curses 300 to 320 / 11 to 12; Awakened Scythe 15 @ 1.2, Mjolnir 14 @ 1.0, voidite sword 8.5 @ 1.6; voidite armour 23 / 14, King 26 / 18; pacts up to +10 attack or +20 health, `apexpredator` +25% attack (`ADD_MULTIPLIED_BASE`). **V**
- **1.5.0 progression.** `Progress.MAX_LEVEL = 30`, level n at 30 × n² renown; a kill pays max health ÷ 3 only for `upgradearsenal:` mobs (× 3 with tag `upgradearsenal.boss`), every other mob 1 or 2 (and from level 10 only one kill in three). In 1.4.1: 12 levels, 25 × n², max health ÷ 4 for any `Enemy`. **V**
- **1.5.0 Scaling and bleachmod.** Generic buff (health +5% × S cap +150%, attack +3% × S cap +90%, armour + S ÷ 10 cap 4; S = level + gear 0..10 + 5 per New Game Plus tier) skips any mob that already has the tag `upgradearsenal.scaled`; ours add it in their constructors, so none is buffed. Per-player boss factor g (0.6 .. 3.0; 1.83 at level 30 in netherite) applies only to mobs with tag `upgradearsenal.boss`, `DisasterBoss`, the dragon and the Wither: never ours. `Scaling.gear` reads the player's max health, so bleachmod's level health counts (+2.5 at level 50). The 1.4.1 jar has no `Scaling` class at all. **V**
- **1.5.0 PvP.** `Pvp.onIncoming` (HIGHEST) cancels any player-on-player hit unless both ran `/pvp on`, else multiplies it by `pvpDamageMultiplier` (0.35); `onIncomingCap` (LOWEST) caps one hit at 40% of the victim's max health (`upgradearsenal-guard-synced.toml`). It keys on the attacking player, so bleachmod swords and techniques are scaled too. 1.4.1 has only an opt-out tag and no scaling. **V**
- **1.5.0 player damage.** `Arts.power = (1 + 0.025 × level) × 1.25 (potency) × Fingers.power × Stats.power`; `Stats.power` adds artifact Technique DMG (main up to 30%), Attack % (35% per main, three slots can roll it), affinity 35%, tree nodes (+10%, +25% in a zone), Six Eyes +25%. Artifact Attack (+4 main) and Attack % are also attribute modifiers on `ATTACK_DAMAGE` (`ADD_VALUE`, `ADD_MULTIPLIED_BASE`), relics add up to +3 attack and +4 armour, Six Eyes +4 attack: all of it applies to a held Zanpakuto. Technique damage is `indirectMagic` (ignores armour); `Arts.strike` adds a share of the target's max health (Hollow Purple 30%, Shrine slash 15% or 4% on tagged bosses). **V** (formulas) / **S** (damage per second derived from them)
- **Upgrader prices what has no recipe by rarity.** `houseEdge × inputValue ÷ targetValue`; fallback values common 3, uncommon 150, rare 600, epic 2,500 (diamond 400). Any uncraftable item left off the blacklist is buyable at that price: Tenshintai 2,500, Tempering Stone 600. **V** (jar) / pack config values read from `Pack/overrides/config/upgrader-common.toml`.
- **Not determined.** Whether a Zanpakuto can be swung in an Upgrade Arsenal Titan form; real endgame technique damage per second; hours to Upgrade Arsenal level 30. **M**

## Pack fit against Upgrade Anything 2.5.0 / Upgrade Arsenal 1.5.0 (pack-fit lane, 2026-12-03)

Sources: `References/UpgradeAnything/ua-50-source` (1.5.0 source), the 1.4.1 and 1.5.0-preview jars in `ModSource/libs` (lang and data listings), both pack zips in `References/ModPacks`.

- **Every Upgrade Arsenal id the mod names still exists in 1.5.0**: 69 rated entity ids, 28 boss-tag entries, 37 chest tables, `silver_ingot`, `wayside_ruin`, the five `lair_*` structures. 1.5.0 adds 48 entity types (HxH, Chimera Ants, JJK and Scout NPCs, arc bodies, Kin, Rika) and 11 chest tables (`hxh_*`); nothing was removed. **V**
- **Dabura is not an entity type**: the Dabura boss is a tagged vanilla Vindicator (`TechDDaburaBoss`), so it cannot get a pressure rating by type. **V**
- **Only HxH sites have new chest loot tables** (`HxhPiece.table`). Jujutsu High / Tokyo / Kyoto / Scout HQ / Kin / Domains / arcs place no loot tables. **V**
- **Same 13 CurseForge files in 2.4.1 and 2.5.0-preview**, so `Pack/tools/modrinth_lookup.json` still applies. **V**
- **2.5.0-preview Upgrader blacklist is 11 entries** (2.4.1 had 106) and does not yet hold `kamutoke`, `okkotsu_katana`, `executioner_sword`. **V**
- **Scaling** buffs only `Mob & Enemy` without `upgradearsenal.scaled`, without `upgradearsenal.boss`/Disaster boss, and not allied (`upgradearsenal.ally`, `upgradearsenal.owner.*`, tame). Every bleachmod mob adds `upgradearsenal.scaled` in its constructor (HollowEntity, NpcEntity, TraderEntity, ModSoul, Bawabawa, PlusSoul) and none adds the boss tag, so no double scaling with `Encounters`. Without the tag the stack would have been additive on base: +150% (UA cap at S 30) + 100% (Overwhelming) = 3.5x health, +90% + 40% = 2.3x attack. **V**
- **PvP opt-in reads the attacker** (`Pvp.attacker`: entity, projectile owner, owner of an OwnableEntity). Our techniques use `playerAttack(player)` and projectiles `mobProjectile(this, owner)`, so x0.35 and the 40% cap apply. Side effects applied after a cancelled hit (Hakuren slow/freeze, launches) still land on players who are not opted in; Ginto with no thrower uses `magic()` and bypasses the opt-in. **V**
- **Arc dimension**: `Travel.destination` sends any non-Overworld dimension, including `upgradearsenal:arcs`, to the Overworld at the same X/Z, and the Garganta Shard works anywhere. A player can leave an arc instance (1024-block cells) through a Garganta or Senkaimon and land far from home. **V** (code read; not seen in game)
- **Titan form** only adds attributes and blocks UA's own casting (`Forms.blocked`); it does not stop bleachmod abilities or remove armour. **V**

## Grand Compendium addon API (pack-compat lane, 2026-12-03)

Sources: Upgrade Arsenal 1.5.0 source (`UpgradeArsenal/` working copy, `GuideData`, `GuideBook`, `GuideIndex`, `ClientGuideScreen`, `ClientGuideUses`, `ClientGuide`, `GuideTest`), its `guide/sources.json` and `topics.json`.

- **Only GuideData and GuideBook were namespace-bound.** `ours()` compared the namespace, `place/note/never/hidden/written/sourcesOf` read UA's one sources object, `type()` prefixed `upgradearsenal:`, chapters and topics came from one file. Page keys of items are already `item:<full id>`, so links and the item screen work for any namespace; `GuideIndex` (recipe pages) is namespace-free. Patch `Pack/upgradearsenal/` adds `GuideAddons` and routes those calls through the item's own namespace. **V** (compiled; not seen in game)
- **Upgrader lines are live, not namespace-bound.** `ClientGuide.upgraderValue` asks the Upgrader's `ClientCatalog` for any item; only the written "default" line came from UA's file. For an addon it now comes from the addon's own `default` list (bleachmod has none). **V**
- **UA's schema needs namespaced ids inside addon data.** `GuideData.item`, `GuideBook.key("item:x")` and `@items` fill in `upgradearsenal:` when the namespace is missing, so `build_compendium.py` writes every item id and link with `bleachmod:`. **V**
- **Lock order.** `GuideBook.chapters()` holds the GuideBook lock while it reads `GuideAddons`; `GuideAddons.register` therefore calls `GuideBook.forget()` outside its own lock (parallel mod construction could otherwise deadlock). **V** (by reading)
- **Bleachmod structures are built in code, not from templates** (no `.nbt` under `data/bleachmod`), so "where a block stands" comes from the structure classes, and natural blocks from `worldgen`, `dimension` and `neoforge` JSON. **V**

## Solid blocks and the `blocks_motion` tag (2026-12-03)

| Finding | Source | Mark |
|---|---|---|
| In 26.3 heightmaps, suffocation and fluid blocking follow the block tag `minecraft:blocks_motion` (`blocks_motion_no_leaves` plus leaves). Every new solid block must be added to `data/minecraft/tags/block/blocks_motion_no_leaves.json`, or structures stop generating on it and arrivals sink through it. | Owner's crash-audit session, dedicated-server test of the 2.5.0 pack set | S (reported by another session after a live test; not re-derived here from the 26.3 sources) |

## Grand Compendium mob previews drew Hollows as ghosts (2026-12-03)

| Finding | Source | Mark |
|---|---|---|
| Upgrade Arsenal's creature preview (`ClientGuidePreview.mob`) makes the entity with `EntityType.create(mc.level, MOB_SUMMONED)`, never adds it to the level and never ticks it; each frame it snaps it to the player, copies `player.tickCount` into `tickCount`, builds a render state and draws it with `GuiGraphicsExtractor.entity(...)`. One cached instance per type, each with its own negative id. | `UpgradeArsenal/.../ClientGuidePreview.java` lines 131-171 | V |
| Bleachmod's spirit-sense shimmer (`EntityClient.faint`) applied to any entity in `#bleachmod:hollows` / `#bleachmod:plus_souls` whenever the local player is not noticeable, so the book previews of all 28 tagged Hollows/Arrancar/Espada and the Plus were drawn with `entityTranslucent` at alpha 38 and no glow layer (faded, see-through, inner faces showing). Captains and other NPCs are not in those tags, so they looked right. Fixed by requiring `Entity.isAddedToLevel()` (NeoForge; set by `ClientLevel.addEntity` via `onAddedToLevel`). | `client/EntityClient.java` `faint`; `minecraft-sources-26.3/.../Entity.java` 4349, `ClientLevel.java` 555 | V (by reading; not seen in game) |
| None of the 99 PNGs under `textures/entity/` has a pixel with alpha strictly between 0 and 255, so no texture selects translucency by accident; the Plus is translucent only through its render type. | Python alpha audit, 2026-12-03 | V |

## Cero craters: protection and config format (2026-12-03)

| Finding | Source | Mark |
|---|---|---|
| NeoForge 26.3 `ModConfigSpec` writes each value's comment lines as `#line`, then ` Default: x` and ` Range: min ~ max` (as `# Default: 1.0`, `# Range: 0.1 ~ 10.0`) for ranged values only; booleans get no default line. A comment that differs from the spec is rewritten on load, so the pack copy of `bleachmod-balance.toml` carries exactly the spec's comments and no header. | `neoforge-sources-26.3/.../ModConfigSpec.java` 372-377, 742-758, 264-272; generated `upgrader-common.toml` in the test instance | V |
| 26.3 mob griefing: `GameRules.MOB_GRIEFING` in `net.minecraft.world.level.gamerules`; NeoForge `EventHooks.canEntityGrief(ServerLevel, Entity)` reads it and fires `EntityMobGriefingEvent` (Upgrade Arsenal's `Protect.onGrief` listens). | `EventHooks.java` 768; `WeavingMobEffect.java` 27 | V |
| Upgrade Arsenal 1.5.0 exposes `public static Protect.canChange(Level, BlockPos)`, `Config.blockDamage()` and `Terrain.enabled()` (= blockDamage and not paused by its self-test; `Terrain.suspended` itself is package-private). 1.4.1 has `Config.blockDamage()` and `Terrain.enabled()` but no `Protect` and no `Destruction`. | `javap` on `ModSource/libs/upgradearsenal-1.4.1.jar` and `-1.5.0-bleach.jar`; `UpgradeArsenal/.../Terrain.java` 57-65 | V |

## One ability path: Upgrade Arsenal awakening and spiritual pressure (2026-12-03)

| Finding | Source | Mark |
|---|---|---|
| Upgrade Arsenal stores its path in `PlayerData.path` (`""`, `energy`, `pact`, `nen`; attachment with `copyOnDeath`, codec at 14 of 16 fields). Every write outside tests and `/arsenal` goes through `Sorcery.awakenEnergy/awakenPact` (Awaken screen CHOOSE, retired scrolls, Cursed Womb) or `Nen.awaken(p, wipe)` (CHOOSE, Hunter's Awakening, Wing in `HxhQuest` and `HxhArcArena`). The switch flows confirm with a second use within 200 ticks. | `UpgradeArsenal/.../Net.java` CHOOSE, `Sorcery.java`, `Nen.java` 340-460, `HxhArcArena.java` 240, `HxhQuest.java` 220 | V |
| `Net.Sync` is at the 14-field `StreamCodec.composite` limit and frozen; `Net.Ext.extra` carries free `key=value` lines the client reads with `ClientUiState.extValue`, so the outside path travels there (`outside_path=reiatsu`) with no wire change. | `Net.java` 56-95, `ClientUiState.java` 27-35 | V |
| `PlayerData.path` and `PlayerData.get(Player)` are public in both stock jars (1.4.1, 1.5.0-preview), so a one-way gate works without the patch. | `javap` on `ModSource/libs/upgradearsenal-1.4.1.jar` and `-1.5.0-preview.jar` | V |
| `AsauchiItem.use` binds the sword before it calls `becomeSoulReaper`, so a refused first awakening leaves a bound Asauchi whose next use never reaches `choosePath`. The confirm therefore also listens to `RightClickItem` on an Asauchi bound to an un-awakened player within the confirm window. | `combat/AsauchiItem.java` 38-53 | V (by reading; not seen in game) |

## Creative tabs and standard tags (Systems Engineer, 2026-12-03)

Read in `References/ModdingDocs/minecraft-sources-26.3` (`world/item/CreativeModeTab.java`, `CreativeModeTabs.java`, `tags/TagLoader.java`, `data/tags/VanillaItemTagsProvider.java`, `data/minecraft/tags/`) and `neoforge-sources-26.3` (`event/BuildCreativeModeTabContentsEvent.java`, `common/Tags.java`, `data/c/tags/`). Code: `core/ModTab.java`, `core/CreativeShelves.java`, `tools/gen_tags.py`.

- **Tab ordering** is `CreativeModeTab.Builder.withTabsAfter(Identifier...)` (also a `ResourceKey` overload); `ResourceKey.identifier()` replaces `location()`. **V**
- **Adding to a tab twice throws.** Vanilla `ItemDisplayBuilder.accept` and NeoForge `BuildCreativeModeTabContentsEvent.accept` both reject a stack already in the tab, so the item list is de-duplicated first. **V**
- **Tag order survives loading.** `TagLoader.tryBuildTag` collects into a `LinkedHashSet` in file order (nested tags expanded in place), so a grouping tag can carry the in-tab order. **V** / not seen in game.
- **Slot tags imply trims.** In 26.3 `#minecraft:trimmable_armor` = `#head_armor`, `#chest_armor`, `#leg_armor`, `#foot_armor`, and `#enchantable/*_armor` include the slot tags. The mod's armour goes straight into `enchantable/{head,chest,leg,foot}_armor`, `enchantable/durability` and `enchantable/equippable` instead, so it takes Protection, Unbreaking and the rest without becoming trimmable under the 3D armour layer. **V**
- **`blocks_motion_no_leaves` is mostly parent tags** (`#planks`, `#logs`, `#slabs`, `#stairs`, `#doors`, `#trapdoors`, `#fences`, `#fence_gates`, `#ores`, `#dirt`, `#sand`, `#lanterns`, `#beds`, `#wool`, `#banners`...). A block in one of those is covered; flowers, crops, carpets, skulls, candles and portals are not in it. **V**
- **Common tag names** were checked against the files NeoForge ships in `data/c/tags`; mod material sub-tags (`c:ores/<x>`, `c:ingots/<x>`, `c:crops/<x>`) follow the parents' convention. **V**

## Natural spawning in a fixed-night dimension (26.3) (Creature Engineer, spawning)

- `NaturalSpawner` runs the MONSTER category every tick for every spawnable chunk within 128 blocks of a player; local cap 70 MONSTER per player (`MobCategory.MONSTER`), global cap 70 x chunks / 289; each try picks a random Y from the bottom of the world to the surface and spawns up to 3 groups of 1..4. Source: `minecraft-sources-26.3/net/minecraft/world/level/NaturalSpawner.java`, `LocalMobCapCalculator.java`, `MobCategory.java`. **V**
- Hueco Mundo has `sky_light_level` 4, so `skyDarken` = 11 and open-sky raw brightness is 4: `Monster.checkSpawnRules` (walk target from `getLightLevelDependentMagicValue` <= 0.5, i.e. brightness <= 12) always passes, and our Hueco placement rule skipped the light check anyway. Result: Hollows filled the full 70-per-player MONSTER cap around every player at all times. Source: `Level.java` line 728, `LevelReader.java` 114-123, `PathfinderMob.checkSpawnRules`. **V**
- Mobs with `removeWhenFarAway` false but not persistence-required still count toward the cap (`NaturalSpawner.createState` skips only `isPersistenceRequired()` / `requiresCustomPersistence()`), so never-despawning bosses eat cap and pile up. Vanilla despawn: instant past 128 blocks, 1 in 800 per tick past 32 blocks once `noActionTime` > 600. Source: `Mob.checkDespawn`. **V**
- Decision: Hueco Mundo Hollows come from our own per-player director (`entity/HollowSpawns`, `SpawnStats`), not the vanilla spawner. **M**

## Skill tree conventions from Upgrade Arsenal (26.3) (Systems Engineer, skill tree)

Read in `UpgradeArsenal/src/main/java/com/upgradearsenal/` (`SkillTree.java`, `TreeCommon.java`, `TitanMasteryTree.java`, `ClientUiTreeScreen.java`, `ClientQuestsButton.java`, `ClientGuideButton.java`) and `neoforge-sources-26.3` (`event/entity/living/LivingDamageEvent.java`, `attachment/AttachmentType.java`). Code: `skill/`, `client/skill/`, spec `Design/SkillTree.md`.

- **UA points are a pure function of progress** (points = level + 1 + bonus - spent; nothing stored but the ranks), so a tree can be added to old saves with no migration. We copy that: points come from spirit level, stage and path in `SoulData`. **V**
- **UA respec prices:** a crafted Reversal Talisman (double-click confirm) or, in the Titan tree, 5 experience levels, free in Creative. We use the 5-level price (no UA item needed) with a two-click confirm. **V**
- **UA screen look:** grid 56 x 54 per cell, zoom 0.45-1.6, drag to pan past 3 px, wheel zooms about the cursor, lines stop at node rims (owned bright, open pulsing, locked 0x2A2E44), cost pips, level badge, padlock for a missing prerequisite, red cross for a rival alteration, violet diamond on alteration nodes, left-edge inventory buttons 38 x 44 at x 5 (Guide at h/2-22, Quests at h/2+26). Our Skills button sits under them at h/2+74. **V**
- **`LivingDamageEvent.Post` has no `getNewDamage()` in 26.3**; the dealt amount is `getInflictedDamage()` (also `getHealthDamage()`, `getBlockedDamage()`). `getNewDamage()` is only on `LivingDamageEvent.Pre`. **V**

## Pressure indicator hooks in 26.3 (Systems Engineer, spiritual pressure, 2026-12-03)

| Finding | Source | Mark |
|---|---|---|
| `RenderLevelStageEvent.AfterLevel` gives `getModelViewMatrix()` and `getLevelRenderState().cameraRenderState` (public `projectionMatrix`, `pos`); `projection * modelView` applied to a camera-relative position gives clip space, so a GUI layer can place a marker over a mob with no renderer change (same matrices as `client/vfx/VfxBigMoment`). | `neoforge-sources-26.3/.../RenderLevelStageEvent.java`, `minecraft-sources-26.3/.../state/level/CameraRenderState.java` | V (by reading; not seen in game) |
| `RenderLivingEvent` fires only from `LivingEntityRenderer`; GeckoLib entity renderers are not `LivingEntityRenderer`s, so it would miss our Hollows. `RenderNameTagEvent` only fires when a name tag is drawn. Neither suits an always-on over-head marker. | `RenderLivingEvent.java`, `RenderNameTagEvent.java` | S |
| `Minecraft.crosshairPickEntity` is a public field set every tick from the hit result. | `minecraft-sources-26.3/.../client/Minecraft.java` 355, 3087 | V |
| `@EventBusSubscriber(modid)` classes get mod-bus events such as `RegisterPayloadHandlersEvent` with a static `@SubscribeEvent` method, so a lane can register its own payload without editing `BleachMod.java` (as `compat/PackCompat` does for `FMLCommonSetupEvent`). | `compat/PackCompat.java`; `core/pressure/PressureIndicator.java` | V (compiles) |
| Before this change the pressure scan only skipped Creative / Spectator for mob pressure, so any un-awakened player (including Cursed Energy, Pact and Nen players, rating 0 to 10) took Slowness II and Weakness II next to a captain (45 to 65). | `core/SpiritPressure.onPlayerTick` before 2026-12-03 night | V |

## Spirit sense: hiding Hollows from unaware players in 26.3 (Creature Engineer, spirit sense, 2026-12-03)

| Finding | Source | Mark |
|---|---|---|
| `Entity.broadcastToPlayer(ServerPlayer)` is asked by `ChunkMap.TrackedEntity.updatePlayer` before an entity is sent to a player; returning false means that client never has the entity (no render, shadow, name, hitbox, pick, health HUD of any mod). It is re-asked only when the entity or player changes chunk section, so a change in sight needs `ServerChunkCache.move(player)` (public; calls `ChunkMap.move`, which re-runs `updatePlayer` for every tracked entity). | `minecraft-sources-26.3/.../server/level/ChunkMap.java` 1070, 1191-1220, 1403-1426; `ServerChunkCache.java` 525 | V (by reading; not seen in game) |
| `Mob.setTarget` fires `LivingChangeTargetEvent` (cancel keeps the old target), so one listener covers every targeting path: goals, retaliation, pack calls, tides, encounters, summons. | `Mob.java` 259 | V |
| `ServerExplosion.hurtEntities` applies explosion knockback (`pushFromExplosion`) whether or not the damage went through; only removing the entity in `ExplosionEvent.Detonate` stops the push. | `world/level/ServerExplosion.java` ~189-213 | V |
| `ThrowableProjectile.tick` still calls `hitTargetOrDeflectSelf` after a cancelled `ProjectileImpactEvent` (only the position changes), so cancelling does not stop a throwable (our `BleachProjectile`) from hitting; arrows stop at the hitbox surface when cancelled. Only `AbstractHurtingProjectile` passes through cleanly. Throwables must filter in `canHitEntity`. | `projectile/ThrowableProjectile.java` 44-62, `arrow/AbstractArrow.java` 270-300, `hurtingprojectile/AbstractHurtingProjectile.java` 66-95 | V |
| `Monster.isPreventingPlayerRest` returns true for every monster near a bed, so an invisible Hollow would keep an unaware player awake. | `monster/Monster.java` 132, `ServerPlayer.java` 1331 | V |
| `ServerLevel.sendParticles(ServerPlayer, ...)` sends to one player; sounds can be sent per player with `ClientboundSoundPacket`, range `SoundEvent.getRange(volume)` as `playSeededSound` does. | `ServerLevel.java` 1083-1105, 1509 | V |
| A fresh survival player has rating 0 (latent Reiatsu 0). Creative players were not exempt from `SpiritPressure.noticeable`, so before this change a Creative owner saw every live Hollow and Plus at 15% alpha and could not hit them. | `core/SpiritPressure.java` 270-272; old `client/EntityClient.faint`, old `SpiritSense.onAttack` | V |

## Chest loot pacing (Combat Designer, loot balance, 2026-12-03)

| Finding | Source | Mark |
|---|---|---|
| In 26.3 a loot pool and a loot entry take one `condition` and one `modifier` (a list is accepted for the modifier through `SequenceFunction`'s inline codec); a nested table entry's `value` is a holder set. An entry's weight counts only if its own condition holds (`expand`), so weights of zero-weight or failed entries do not dilute the pool. | `minecraft-sources-26.3/.../storage/loot/LootPool.java` 30-115, `entries/LootPoolEntryContainer.java` 34-35, `functions/LootItemFunctions.java` 15-23, `entries/NestedLootTable.java` 19 | V |
| NeoForge 26.3 loads every JSON under `data/<ns>/loot_modifiers/` (`SimpleJsonResourceReloadListener` over the folder); there is no `global_loot_modifiers.json` list any more. | `neoforge-sources-26.3/.../common/loot/LootModifierManager.java` 24-46 | V |
| Upgrade Arsenal's `PersonalLoot` claims every container with a loot table (ours too) and gives each player their own roll; the pack sets no `upgradearsenal-loot.properties`, so `refreshDays` 0 (never). Its dungeons and Titan towns refill after 5 days. So every chest chance is per player and the dungeon ones repeat. | `UpgradeArsenal/.../PersonalLoot.java` 96-109, `DungeonLoot.java` 40, `DungeonConfig.java` 29, `TownRun.java` 68, 582 | V (by reading) |
| `seireitei_archive` (4-6 chests a Seireitei) rolled the whole `academy_dojo` table, guaranteed Asauchi included, in 50% of chests: 2.5 Asauchi and 1.25 Tempering Stones a site. | `loot_table/chests/seireitei_archive.json`, `structure/SoulSocietyLayouts.java` 597, 658 | V |

## Model orientation (Modeler, orientation audit 2026-12-04)

| Finding | Source | Mark |
|---|---|---|
| GeckoLib bakes geometry with X mirrored (cube origin and bone pivot x negated, rotation x and y negated, keyframe rotations too) and the entity renderer turns the model by `180 - yaw`. So a mob model's front is file -Z (north), file +X is the mob's LEFT, and feet sit at y = 0. | `geckolib-source-26.3/.../cache/model/GeometryCube.java` 52-54, `GeometryBone.java` 69-70, `ActorBoneAnimationKeyframe.java` 114-117, `renderer/GeoEntityRenderer.java` 352 | V |
| A GeckoLib mob's head only follows the look direction if the renderer or an animation applies it (`DefaultAnimations.hardcodedHeadRotation`: rotX = -pitch, rotY = -netHeadYaw, from `ENTITY_PITCH` / `ENTITY_YAW`, which for living mobs are `LivingEntityRenderState.xRot` / `yRot`). Our `MobRenderer` does neither, so heads never turn. | `geckolib-source-26.3/.../constant/DefaultAnimations.java` 216-223, `DataTickets.java` 65-66, `GeoRenderer.java` 165 | V |
| Vanilla item display: `ItemTransform.apply` negates translation x and rotation y, z for left-hand contexts; a missing left entry copies the right. Vanilla `handheld.json` and `bow.json` therefore write left entries pre-mirrored. Our 3D swords write left = (x, y - 180, -z) plus a grip-thickness translation fix, so the left hand shows the true mirror image. | `minecraft-sources-26.3/.../client/renderer/block/model/ItemTransform.java` apply, `ItemTransforms.java` 83-91, `assets/minecraft/models/item/handheld.json`, `bow.json` | V |
| Katanas are held edge down when carried at the side and the edge leads in a cut; our 3D swords now hold the edge down in third person and away from the camera in first person, and pommel chains and the Zangetsu wrap hang from the edge side. | General katana handling (not checked against a source this session); `tools/preview/orientation/held_3d.png` | M |
| Blockstate `"y": 90` turns a north-drawn model to face east. Our facing blocks take `getHorizontalDirection().getOpposite()` (front toward the placer); the Teapot uses `getClockWise()` so its side handle faces the placer. The bellows nozzle was drawn on the front, so it pointed at the player; the blockstate now adds 180 so the nozzle points away, toward the forge. | `minecraft-sources-26.3/assets/minecraft/blockstates/furnace.json`, `forge/BellowsBlock.java` 34, `goods/TeapotBlock.java` 79 | V |

## Creature sounds (Creature Engineer, sound audit 2026-12-04)

| Finding | Source | Mark |
|---|---|---|
| In 26.3 `SoundEvents` mixes plain `SoundEvent` fields (most mob sounds, e.g. `WARDEN_ROAR`, `GHAST_HURT`) and `Holder<SoundEvent>` / `Holder.Reference` fields (`GENERIC_EXPLODE`, `GENERIC_EAT`, `SOUL_ESCAPE`, `TRIDENT_THUNDER`, `TRIDENT_THROW`, `BREEZE_WIND_CHARGE_BURST`, `ARMOR_EQUIP_*`). `Entity.playSound` and `SpiritSense.sound` take a plain `SoundEvent`, so holders need `.value()`. | `minecraft-sources-26.3/net/minecraft/sounds/SoundEvents.java`, `world/entity/Entity.java` 1542 | V |
| Sound range: a variable-range event reaches `16 x volume` blocks when volume > 1 (`SoundEvent.getRange`); audible loudness is capped at 1. So "heard from far away" = volume above 1, not a louder sound. | `sounds/SoundEvent.java` getRange | V |
| The client clamps the final pitch (play pitch x sounds.json pitch) to 0.5..2.0. Nothing can be pitched below 0.5; deep voices need naturally deep source files. | `client/sounds/SoundEngine.java` 493-494, `client/resources/sounds/AbstractSoundInstance.java` 93-94 | V |
| Mob ambient: each tick `random.nextInt(1000) < ambientSoundTime++`, reset to `-getAmbientSoundInterval()` (default 80) after a sound or a hurt. Mean gap is roughly interval + 40 ticks; the default makes a mob speak every 5-6 s. | `world/entity/Mob.java` 286-314 | V |
| Footsteps go `Entity.playStepSound` -> NeoForge `IBlockExtension.playStepSound` -> `entity.playSound(...)`, so an entity's `playSound` override (the spirit-sense gate) also catches its steps. | `neoforge-sources-26.3/.../extensions/IBlockExtension.java` playStepSound, `Entity.java` 1513 | V |
| A mod `sounds.json` entry may name vanilla files (`"minecraft:mob/ghast/moan1"`) with its own pitch, volume, weight and subtitle: new sound events without shipping any audio. All 44 creature events are built that way; the paths were checked against the 26.3 asset index (`~/.gradle/caches/neoformruntime/assets/indexes/34.json`, the one carrying `entity.parched.*`). | `tools/sounds/build_sounds.py` | V |
| `ServerLevel.explode` sends one `ClientboundExplodePacket` (sound, particle, block particles) to every player within 64 blocks; the full overload accepts the particle, block-particle list and sound, so passing `SoundEvents.EMPTY`, an empty `WeightedList` and a near-invisible dust keeps the damage and knockback but silences the broadcast. | `server/level/ServerLevel.java` 1264-1305, `world/level/Level.java` 574-680 | V |

## Scaling with the player (Combat Designer, pack scaling, 2026-12-04)

| Finding | Source | Mark |
|---|---|---|
| Upgrade Arsenal 1.5.0 `Scaling` has no config keys (one static `enabled` for its self-test). Strength reads only `Progress.level`, gear (max health, armour, toughness) and `ngTier`; no skill, technique, artifact or path. The nearest counted player within 128 blocks decides; nothing uses an average or a party size. | `UpgradeArsenal/src/main/java/com/upgradearsenal/Scaling.java` | V |
| None of its bosses has a scaling rule of its own: `HxhBoss`, `DisasterBoss`, `CreatureBoss`, `Bosses`, `TechDDaburaBoss` and the shifters only carry `Mobs.BOSS_TAG` (or are a `DisasterBoss`), which `Scaling.isBoss` reads for the per-person factor in `LivingIncomingDamageEvent` at priority LOW. | grep for party / player count in those files; `Scaling.adjust` | V |
| A player without an Upgrade Arsenal path earns no renown (`Progress.addRenown` returns when `path` is empty), so a Soul Reaper was level 0 there and counted through gear only. | `Progress.java` | V |
| `upgradearsenal.boss` on a mob of another mod is safe: `Bosses.tick` needs one of its own boss definitions, `Protect.fighting` only locks Upgrade Arsenal structures and altars, `Gore` skips the bisect effect, `Relics` / `TechB` / `TechD` / `TechEMahito` / `TechAShrine` spare or cap, `Progress.killRenown` pays x 3 (of 1 or 2 for a mob of another mod), `Ascension` rolls a Seal for its own level 30 players, `Sight` reports 420 energy. | the files named | V |
| Our mobs deal much of their damage outside the attack attribute: `HollowMoves` uses `kind().attack` and `kind().shotDamage`, `NpcMoves` fixed constants (Cero, flame ring, discs), all with the `mobAttack` source, next to moves that do read the attribute. So a blow cannot be told apart by its source, and an attribute buff reaches only part of them. `Balance` therefore keeps the damage bonus off the attribute and multiplies every blow of the mob. | `entity/HollowMoves.java` 145, 235, 261, 270, 294; `entity/NpcMoves.java` 120 to 583 | V |
| `EntityJoinLevelEvent.loadedFromDisk()` tells a fresh mob from a loaded one; NeoForge `Entity.getPersistentData()` is saved with the entity; `CompoundTag.getDoubleOr`, `getCompoundOrEmpty`, `putDouble` exist in 26.3. A mob changing dimension joins again as not loaded from disk, with its persistent data. | `neoforge-sources-26.3/.../IEntityExtension.java`, `minecraft-sources-26.3/net/minecraft/nbt/CompoundTag.java` 267, 347 | V |
| Encounter bonuses (`ADD_MULTIPLIED_BASE`, transient) and a permanent `ADD_MULTIPLIED_BASE` buff on max health add on base; the flat config modifier is `ADD_MULTIPLIED_TOTAL` and multiplies the sum. | `entity/Encounters.java` 201 to 206, `core/Balance.java` | V |
| The strength line (0.4 a level, +5 / +7 / +8 by stage) is fitted to damage a second and effective health of both mods' players from Design/Balance.md sections 4, 7 and 13.1; those are arithmetic, not play-tested. | Design/Balance.md section 15.2 | M |

### Structure placement: exclusion zones and a headless preview (Structure lane, 2026-12-04)
- **V** A structure set's placement has at most one `exclusion_zone` (`other_set`, `chunk_count` 1-16). `StructurePlacement.isStructureChunk` rejects a candidate when `hasStructureChunkInRange` finds a *potential* start of the other set within the range: it runs only the other set's placement maths, with no biome check, so a zone also removes candidates where the other structure would never actually generate. Source: `References/ModdingDocs/minecraft-sources-26.3` `net/minecraft/world/level/levelgen/structure/placement/StructurePlacement.java`, `RandomSpreadStructurePlacement.java`.
- **V** `RandomSpreadStructurePlacement` validates `separation < spacing`; one candidate per spacing x spacing region, offset in [0, spacing - separation). A set with spacing 4096 and separation 4095 always starts in chunk (0, 0) of its region. Same source.
- **V** Layouts can be run offline without a game: `FMLLoader.create(new StartupArgs(gameDir, true, Dist.DEDICATED_SERVER, true, ...))`, then `SharedConstants.tryDetectVersion()` and `Bootstrap.bootStrap()` through the loader's class loader (JVM flag `--add-opens java.base/java.lang.invoke=ALL-UNNAMED`, and `-Dfml.modFolders=bleachmod%%<classes>;bleachmod%%<resources>`). Block tags are not bound there, so layout helpers check blocks, not tags. Source: `References/ModdingDocs/neoforge-sources-26.3` `net/neoforged/fml/loading/FMLLoader.java`, `fml/startup/StartupArgs.java`; tried in `ModSource/tools/preview/structures/PreviewLauncher.java`.

### Passive mobs for the pack's four series (Lore Keeper, 2026-12-04)

Behind `Design/HollowRoster.md` "Passive creatures" and `Pack/docs/Wildlife.md`.

| Finding | Source | Conf. |
| --- | --- | --- |
| Upgrade Arsenal's wildlife so far: fireflies, night moths, sky drake, cloud manta, Paradis boar, mountain ram, wall stag, crane, crow, river koi, scout horse. It has no Hunter x Hunter animals. | `UpgradeArsenal/src/main/java/com/upgradearsenal/Wild1.java` to `Wild4.java`, `WildCrowKoi.java`, lang file | V |
| A wildlife module there is one COMMON class (entities, items, attributes, spawn placement), a GeckoLib entity, a `neoforge:add_spawns` biome modifier and a cap counted inside the spawn rule (crows 12 within 48 blocks, koi 8 within 32). Fish extend `AbstractFish` and use `MobBucketItem`. | `WildCrowKoi.java`, `WildKoi.java`, `data/upgradearsenal/neoforge/biome_modifier/` | V |
| The entity id `cursed_corpse` is taken by a relic ally (`Relics.CORPSE`), so a passive Yaga-style doll needs another id. | `Relics.java` 120, `ClientRelics.java` 45 | V |
| The Paradis boar spawns in `#minecraft:is_forest` and `#c:is_plains`, herds of 2 to 4, weight 4. | `wild3_paradis_boar.json` | V |
| The Whale Island site has a pond with a jetty, 8 x 5 blocks and 3 deep. | `HxhDesigns.java` 495 to 496 | V |
| Greed Island has numbered Specified Slot cards kept in a binder, dropped by monsters and found in chests. | `GreedIsland.java` 34, 128, 246 | V |
| Soul Society's noise settings use water with sea level 62; its two biomes spawn only vanilla sheep, chickens and rabbits. Whether the terrain dips below 62 is not checked. | `data/bleachmod/worldgen/noise_settings/soul_society.json`, `biome/rukongai_*.json` | V |
| Bleach: Hell Butterflies are black swallowtails with a coloured wing edge; Byakuya keeps prized koi. | memory of the series | M |
| Jujutsu Kaisen: Yaga's cursed-corpse dolls punch a trainee whose cursed energy wavers. | memory of the series | M |
| Hunter x Hunter: the Great Stamp's weak point is its forehead; Gon raises a foxbear cub (Kon) and lands the Master of the Swamp on Whale Island; the King White Stag Beetle is Greed Island card 53. | memory of the series | M |
| Attack on Titan: Nicolo's seafood (the lobster scene). The Supply Ox is original. | memory of the series | M |

## Test Instance Blocks for structures (26.3) (structure and devtest lanes, 2026-12-04)

| Finding | Source | Mark |
|---|---|---|
| A Test Instance Block names a `test_instance` registry entry; that entry names a structure template, and the block's box is the template's size. Running it clears the box to air, places the template, walls it in barriers (removed on a pass), then calls the test's `run`. | `TestInstanceBlockEntity.placeStructure`, `GameTestInfo.placeStructure`, `GameTestRunner` | V |
| `test_instance` and `test_environment` are data pack registries that are always loaded and synced to clients, so JSON tests work in a normal game. `RegisterGameTestsEvent` only fires when game tests are enabled (dev runs), so it cannot be used for this. | `RegistryDataLoader` 140, 189; `RegisterGameTestsEvent` javadoc | V |
| Test types are a normal registry (`Registries.TEST_INSTANCE_TYPE`, a `MapCodec` per type). A mod type can build anything in `run`; ours builds a Site with `SitePiece.postProcess`, so the template only needs a size and can be empty. | `GameTestInstance.bootstrap`, `SiteTest.java` | V |
| `manual_only` tests are skipped by the game test server but still run from `/test run <id>` and from the block. | `GameTestServer` 197, 216; `TestCommand.toGameTestInfo` | V |
| A passing test discards every non-player entity in its box, so residents must be added after `succeed()`. Cancelling `EntityJoinLevelEvent` leaves the entity object usable for a later `addFreshEntity`. | `GameTestInfo.succeed`, `PersistentEntitySectionManager.addEntity` | V |
| A loaded chunk does not keep `WORLD_SURFACE_WG` up to date (only the four final heightmaps are updated on `setBlockState`); code that reads it outside world generation must call `Heightmap.primeHeightmaps` first. | `LevelChunk` 289 to 292, `ChunkAccess.getHeight` | V |
| The block sits one below and one north of the box's low corner; with `/test runthat` and `/test resetthat` a test is picked by looking at its box, so the block need not be reachable. When a batch ends the runner un-forces every forced chunk of the level. | `TestInstanceBlockEntity.getStructurePos`, `StructureUtils.lookedAtTestPos`, `GameTestRunner` 120 | V |
| No vanilla `test_environment` file ships in the 26.3 server jar; a test must name one of its own (`bleachmod:sites`, an empty `all_of`). | listing of `minecraft_26.3_server.jar` | V |
| NeoForge adds the edge `spawn_eggs -> first modded tab`; `withTabsAfter(x)` adds `this -> x`. A first modded tab that says `withTabsAfter(spawn_eggs)` is a cycle and mod loading fails. | `CreativeModeTabRegistry.sortTabs`, `addTabOrder` | V |

## Styled written books and the lore font (26.3) (lore books, 2026-12-04)

| Finding | Source | Mark |
|---|---|---|
| The book screen splits each page component at 114 px (`font.split(page, 114)`) and shows `min(128 / 9, lines)` = 14 lines, 9 px apart, black text without shadow unless a component sets a colour. A line wraps only when its width is greater than 114. | `BookViewScreen.visitText`, `StringSplitter.LineBreakFinder` | V |
| A bitmap glyph's advance is `(int)(0.5 + rightmost used column * height / cellHeight) + 1`; bold adds 1 to every advance, spaces included; the default font's space is 4 px. Glyph widths can be derived from the reference `ascii.png`, `accented.png`, `nonlatin_european.png` without copying them. | `BitmapProvider.Definition.load`, `GlyphInfo.getAdvance(bold)`, `font/include/space.json` | V |
| A glyph's top sits at `7 - ascent`, so ascent 7 on a 16 px glyph covers its own line and the next one: two-line drop capitals and title emblems are possible inside a written book. | `GlyphBitmap.getTop`, `BitmapProvider` (`getBearingTop` = ascent) | V |
| Text colour multiplies the glyph texture (`texColor * vertexColor`): a white glyph takes its component's colour, a painted glyph keeps its own colours when the component colour is white. | `shaders/core/text.fsh` | V |
| A `space` font provider accepts any float advance per codepoint (negative too), which gives pixel-exact centring and indents in a book. | `SpaceProvider.Definition.CODEC` | V |
| `Style.font` is just a font id (`bleachmod:lore` -> `assets/bleachmod/font/lore.json`); the `minecraft:item_model` component names an `assets/<ns>/items/<path>.json` definition, so a vanilla written book can carry its own icon without a registered item. | `FontDescription.CODEC`, `ItemModelResolver`, `ClientItemInfoLoader` | V |
| A `custom_name` is drawn italic by default (the stack wraps it in ITALIC); `"italic": false` on the name component overrides it. A custom name also wins over the written book's title. | `ItemStack.getStyledHoverName`, `ItemStack.getCustomName` | V |
| With "Force Unicode Font" on, the default font skips `include/default` (filter `uniform: false`), so ASCII is drawn by unifont with other widths; page layouts made for the bitmap font may wrap differently. | `font/default.json` | V |

## High-detail mob textures on unchanged models (Modeler, 2026-12-04)

| Finding | Source | Mark |
|---|---|---|
| GeckoLib divides every UV by the `texture_width` / `texture_height` written in the `.geo.json`, not by the size of the PNG. A texture 2 or 3 times larger with the same layout fits the model file unchanged. | `GeometryCube.bakeQuads` (geckolib-source-26.3) | V |
| A glow mask is a second texture found by name (`<name>_glowmask.png`) and drawn by `AutoGlowingGeoLayer`; nothing reads its pixels at load. It only has to match its texture's layout, so it grows with it. | `RenderUtil.getEmissiveResource`, `AutoGlowingGeoLayer` (GeckoLib 5.5.7) | V |
| The pack's detailed "cursed" mobs (Upgrade Arsenal `curse_*`) have about the same cube count as our Hollows (median 165 against 169) but about 18 texture pixels per model pixel of surface against our 1.1, and thousands of colours against 43. The difference the user saw was texture, not geometry. | measured from `References/UpgradeAnything/ua-50-source` | M |
| What reads as detail at that size is hard-edged: plates with dark seams, cracks with a lit lip, tones snapped to a few steps and dithered. Smooth gradients and soft noise read as blur (the user's verdict on the first attempt: "they somehow lost detail"). | `tools/models/hd_paint.py`, user review 2026-12-04 | M |
| Patterns sized in model pixels turn to speckle on a colossus, where one model pixel has under two texels. They have to be enlarged until a plate is about four texels across (`PATTERN_TEXELS`). | Runuganga and the Gillians, `hd_paint.py` | M |
| The Hollow recipe does not carry over to the player-shaped NPCs. Its mottling (soft blotches, 2x2 chunks, Bayer dither) on a large white coat reads as stained marble. What reads as cloth at the same texel size is flat tone, a dither laid in the diagonal of a twill weave, and folds drawn as one dark crease with a lit lip. Hair is long thin cells along each lock; skin gets no dither and no grain, only hard shadow bands, so a face stays clean. | pilot on `captain_byakuya` and `espada_ulquiorra`, `tools/models/hd_npc.py`, 2026-12-04 | M |
| A dark line hardly shows on black cloth or black hair, and a light one hardly on white. The pattern's weight has to go to the lit side on dark materials and to the dark side on light ones (taken from the base colour's brightness). | same pilot | M |
| An NPC texture is a 64x64 player skin painted region by region, not cube by cube, so the "with and without decals" comparison used for the Hollows has nothing to compare. The skin has to record, while it is painted, which material lies under each texel and what the shading alone put there; everything that differs is the script's own drawing and is carried over. | `npcs/humanoid.py` (`Skin.lab`, `Skin.sh`), `hd_npc.py` | V |
| GeckoBench `render` cuts off the top of the model when asked for 2200 x 2200; 1600 x 2000 frames the whole figure. | measured 2026-12-04 | M |

## Awakening without a discipline, and game tests of player rules (Systems Engineer, 2026-12-04)

| Finding | Source | Mark |
|---|---|---|
| A game test that needs a player does not need a real login. A `ServerPlayer` built by hand with a `Connection(PacketFlow.SERVERBOUND)` on an `EmbeddedChannel` and a `ServerGamePacketListenerImpl` (which sets `player.connection`) is enough for every rule that takes a `ServerPlayer`; the connection is needed because NeoForge's attachment sync (`AttachmentSync.syncEntityUpdate`) sends to it on every `setData`. Never added to the level or the player list, so no login handler of any mod sees it. Overriding `gameMode()` gives a Survival or Creative player. | `minecraft-sources-26.3` (`GameTestHelper.makeMockServerPlayerInLevel`), `neoforge-sources-26.3`; `progression/AwakenTest.java` (compiled, not yet run) | S |
| The "35 required tests" a `runGameTestServer` of the pack reports belong to other mods of the pack. This mod had no required game test before `bleachmod:progression`; the site tests are `required: false, manual_only: true`. A test type is a `GameTestInstance` subclass whose codec is registered in `Registries.TEST_INSTANCE_TYPE` through `RegisterEvent`; `minecraft:default` (environment) and `minecraft:empty` (structure) exist for tests that need no build. | `logs/`, `structure/SiteTest.java`, `minecraft-sources-26.3` | V |
| Upgrade Arsenal's K key runs `AwakenPaths.openerOf(id)` for a player on an outside path, so an addon registers its own skill screen with `AwakenPaths.opener(String, Runnable)`. Its own tree screen (`ClientUiTreeScreen`) cannot host an addon's tree: it reads Upgrade Arsenal's `SkillTree` registry and `Net.Sync` (one requirement per node, bought once, two panels), while this mod's nodes have ranks, several requirements and four tabs. | `UpgradeArsenal/src/main/java/com/upgradearsenal/{AwakenPaths,ClientUiKeys,ClientUiTreeScreen,SkillTree}.java` | V |
| Latent Reiatsu, not the awakened rating, has to decide spirit sense for a player the Awaken card woke: the Human route to a first Asauchi (the worn-out sword that awakens, `combat/Bond`) and to Hollow Fragments both need a player Hollows can notice, and carrying an Asauchi, a Quincy Cross or a memento already fills latent Reiatsu. So "Hollows do not notice the player until a discipline or an Asauchi" is the Human rule applied unchanged (`SpiritPressure.senseRating`). | `core/SpiritPressure.java` (`LATENT_ITEMS`), `combat/Bond.java`, owner rule 2026-12-04 | V |

## One quest screen in the pack: Upgrade Arsenal's quest rules (Quest Engineer, 2026-12-04)

| Finding | Source | Mark |
|---|---|---|
| Upgrade Arsenal claims a finished step by itself when the step has no rewards. The first handbook mirror registered every quest without rewards, so in saves made with it every finished handbook quest is already "claimed" there, whether its reward was taken in the handbook or not. Carrying claims over therefore needs both directions: close in Upgrade Arsenal what the handbook paid, and hand over what was finished, never claimed, and is already closed there. | `UpgradeArsenal/.../Quests.java` (`refresh`), `compat/arsenal/ArsenalBridge.java` | V |
| Upgrade Arsenal's rewards are items, renown, a choice and a title; it could not show or pay another mod's own reward (spirit XP, Kan as a value) nor mark a step as already paid. Two general hooks were added for that: `QuestPath.Step.extra(text, n, pay)` and `Quests.settle(player, stepIds)`. A step with only extras is not claimed by itself. | `UpgradeArsenal/.../QuestPath.java`, `Quests.java` | V |
| Required steps open in order: inside a chapter when the required step before is **done**, across chapters when every required step of the earlier main chapters is **claimed**; side chapters are skipped. Optional steps open on their own `opens` goals only. A required step may not depend on an optional one. So only a chain the handbook already orders the same way may be required steps; `QuestBook` checks the main line for that. | `Quests.java` (`chapterOpen`, `stepOpen`, `build`) | V |
| The tracker follows only the path with the lowest `order` until the player ticks "Track this path" on another tab; the handbook's path has order 900 on purpose. The quest screen shows a step's item rewards in one row without wrapping, so a quest gives at most 6 kinds of item. | `Quests.java` (`tracked`), `ClientQuestsScreen.java` (`rewards`), `ArsenalBridge.ORDER` | V |
| Upgrade Arsenal is `compileOnly` and absent from this mod's game-test run, so a test may only touch classes that import nothing of it. The hand-over is split for that: `quest/PackQuests` (no Upgrade Arsenal type, tested) and `compat/arsenal/QuestBridge` (the adapter). | `ModSource/build.gradle`, `quest/QuestTest.java` | V |

## Why Upgrade Arsenal's Jujutsu effects land (VFX Artist, pass 4, 2026-12-04)

Read as a technique reference only. Nothing of it is copied into this mod as code or textures. Sources are under `References/UpgradeAnything/ua-50-source/src/main/java/com/upgradearsenal/`.

| Finding | Source | Mark |
|---|---|---|
| Every technique has its own routine with named beats and explicit tick timing; no move is another move's effect with a different colour. This mod's releases were one pillar in nine colours, which is why they read as the same. Decision: one effect graph per release and per attack (`REL_*`, `tools/vfx/vfx_releases.py`, `vfx_attacks.py`). | `ClientFxKinds.java`, `ClientFxLimitless.java` | V |
| The routines are composed from a small set of shared world-space building blocks (arcs, shells, rings, beams) with a bright rim; the mesh carries the silhouette and particles only dress it. Decision: new `blade`, `helix` and `dome` mesh layers. | `ClientFxRender.java`, `ClientDisastersFxDomains.java` | V |
| Sounds are layered per beat (two or three vanilla events at different pitch on the same tick), not one sound per move. Decision: `sound` layers in the effect graph, played by `VfxSound`. | `ClientFxSound.java` | V |
| Screen punctuation is used only at the peak beat and is short: a sharp attack and a curved fall for hits, soft in and out for sustained states. Decision: screen treatments are layers on the release tick, each with its own length; nothing persists. | `ClientFxScreen.java` | V |
| The surroundings of a technique are darkened locally, in the world, instead of dimming the player's whole view, and hits leave something behind on the world. Decision: dark shells and blades; scorch, frost and crack decals; the big-moment pass dims only the border. | `ClientFxLimitless.java`, `ClientDisastersFxDomains.java` | V |
| Own measure, offline previewer: a release built this way peaks at 15 to 189 particles and 108 to 710 mesh quads for one instance at close range; beyond 24 blocks the secondary layers are not played. Not measured in game. | `ModSource/tools/vfx/preview_vfx.py --sheets` | V (previewer only) |
| A run with nobody at the keyboard is slowed by the game itself: with `inactivityFpsLimit` at its default (AFK) the frame limit drops to 30 after 60 s without input and to 10 after 10 minutes, and to 10 whenever the window is minimised. Decision: the screenshot run sets the option to MINIMIZED, measures frame work (client ticks plus the draw call) instead of frame-to-frame time, and its window must not be minimised. | `minecraft-sources-26.3/com/mojang/blaze3d/platform/FramerateLimitTracker.java` | V |
| `ParticleEngine.clearParticles()` empties the engine's lists without calling `Particle.remove()`, so a counter kept in `remove()` (this lane's `BleachParticle.live`) stays too high after it. Decision: the screenshot run sets the counter to 0 itself when it clears the engine between jobs. | `minecraft-sources-26.3/net/minecraft/client/particle/ParticleEngine.java` | V |
| `Screenshot.takeScreenshot(mainRenderTarget, callback)` hands back the last finished frame, so a picture taken in tick N shows the scene as of tick N-1. Decision: the run photographs an effect of age A in tick A+1. Not checked in a running client. | `minecraft-sources-26.3/net/minecraft/client/Screenshot.java`; the pack mod's `ClientShots.java` (technique only) | S |

## Blocks drawn in 3D inside a screen (26.3) (Quest Engineer, multiblock build preview, 2026-12-04)

| Finding | Source | Mark |
|---|---|---|
| A 3D scene inside a 26.3 GUI is a picture-in-picture: a `PictureInPictureRenderState` record submitted with `GuiGraphicsExtractor.submitPictureInPictureRenderState`, drawn by a `PictureInPictureRenderer<T>` registered through `RegisterPictureInPictureRenderersEvent` (mod bus). The renderer gets a `PoseStack` already moved to (width/2, `getTranslateY`) and scaled by GUI scale with z flipped, and an orthographic projection 1000 real pixels deep either way, so a large scene has to be kept inside that depth. The state's x0..y1 are absolute GUI pixels: a scene drawn inside a scaled pose has to convert its own rectangle through `g.pose()` first. | `minecraft-sources-26.3/.../gui/render/pip/PictureInPictureRenderer.java`, `client/quest/BuildScene.java`; seen working in the dev client (title screen and handbook page) | V |
| Block models draw there with `BlockStateModelSet.get(state).collectParts(...)`, each part's `getQuads(direction)` put through `SubmitNodeCollector.submitCustomGeometry` with `RenderTypes.solidMovingBlock / cutoutMovingBlock / translucentMovingBlock` (the falling-block types). Their shading is all vertex colour, so face shade (top 1.0, bottom 0.5, north-south 0.8, east-west 0.6) and a fade-in alpha go in `QuadInstance.setColor`; a fading block is sent to the translucent type whatever its own layer. With the view built from rotations only (`rotateX(pi + pitch).rotateY(yaw)`) face culling stays right. | `client/quest/BuildSceneRenderer.java`; pictures in the session notes folder `multiblock-preview/` | V |
| An `ItemStack` cannot be made before a world is joined: item components are bound when the registries load, and `new ItemStack(item)` throws "Components not bound yet" on the title screen. `item.builtInRegistryHolder().areComponentsBound()` tells. | crash of the first picture run; `minecraft-sources-26.3/.../core/Holder.java` | V |
| The dev client stops at NeoForge's `LoadingErrorScreen` ("Warnings while loading mods"), not the title screen, when any mod of the pack has a load warning, and it can stay under the `LoadingOverlay` for a while after the screen is set. Anything automated that waits for the title screen never starts. | `neoforge-sources-26.3/.../client/loading/ClientModLoader.java`, the picture hook's log | V |
| A lane's structure check can be run on a guide's own layout if it takes a `BlockGetter` instead of a `Level`: `MultiblockGuide.Grid` is a small `BlockGetter` filled from the guide's cells, and `Builder.check` runs the real check on it when the guide is built. All four builds pass their server check this way at start-up. | `quest/MultiblockGuide.java`, dev client log ("4 builds") | V |
| Create's Ponder (studied for behaviour only, nothing copied, no dependency): scene on a floor plate seen at an angle, sections arriving step by step, text on a pointer, outlined highlights, a progress bar with a notch per step that can be paused and scrubbed, hover to identify a block, hold a key over an item to open. | memory of the mod in play; not checked against its source (none in `References/`) | M |
