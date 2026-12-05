# Visual effects

The spec for the VFX lane. The goal: every signature moment from the anime reads instantly and feels powerful, without burying the fight in particles.

## Principles (from the research library, section 5)

1. **One primary read per effect.** Each effect has one shape that carries it (the crescent, the pillar, the orb). Everything else is secondary: dimmer, smaller, more transparent.
2. **Input instant, result animated.** The effect starts the same tick the server confirms the action. Weight goes into the follow-through (lingering wisps, settling dust), not into a delay before it.
3. **Juice in proportion.** A sword hit gets a spark; a Bankai release gets the whole screen's attention. Every repeated effect must still be pleasant the 200th time.
4. **Layer small things.** A big moment is 4 to 6 cheap layers timed a few ticks apart (flash, ring, pillar, debris, wisps, sound), not one huge burst.
5. **One timing table.** Every effect is data in `ModSource/tools/vfx/vfx_defs.py` (generated into `VfxGraphData.java` by `gen_vfx.py`, previewed offline by `preview_vfx.py`); palette, budgets and easings live in `VfxTune.java` and the generator reads them from there.
6. **Colour means something.** See the palette below; never use a colour outside its meaning.
7. **Budget.** Check every effect as if 8 players did it at once. Caps below are hard limits.
8. **Reduced motion.** A client config switch turns off camera shake, FOV kicks, full-screen flashes, scene dimming, white-out and colour split.
9. **Hot core.** Every energy shape is three layers: a dark rim (alpha-blended), the saturated colour (additive) and a white core. Black energy (Bankai Getsuga, Cero Oscuras) swaps that for a black body with a crimson glowing edge.

## Palette

| Meaning | Colours |
| --- | --- |
| Soul Reaper Reiatsu, Shikai | pale blue to white (`#BFE9FF`, `#6FC8FF`, white core) |
| Bankai | black with crimson edge (`#0A0A0E`, `#C8102E`) |
| Hollow power, mask | bone white with red and a sickly yellow eye-glow |
| Cero | crimson (default), green (Ulquiorra), black with red rim (Horned Hollow, masked player) |
| Purification, Konso, Soul Society | warm white-gold |
| Garganta, Hueco Mundo | black with teal-purple |
| Zanpakuto spirits | the sword's own colour, read from its `bleachmod:spirit` (ice cyan, sakura pink, fire orange, Zabimaru red, Shinso white, Benihime crimson, Suzumebachi gold) |
| Quincy / Fullbring | blue-white Reishi / green flash with bone-white clad |
| Dangai | deep purple current, white Kototsu light |

## Effects

| Id | When | Primary read | Secondary layers | Camera |
| --- | --- | --- | --- | --- |
| `release_shikai` | a player's form changes to Shikai | Blue-white Reiatsu pillar rising around the player (about 1 s) | Ground shockwave ring, upward wisps for 2 s, cloth-like ribbon streaks | small FOV kick for the player |
| `release_bankai` | a player's form changes to Bankai | Black pillar with crimson edge, wider and taller, then collapsing inward | Dust ring, floating debris motes, black-red embers for 3 s, brief darkening around the player | shake for players within 16 blocks |
| `release_seal` | form drops to sealed | Aura snuffs out downward | a few fading motes | none |
| `aura` | continuous while a player is in Shikai, Bankai or masked | Flame-like Reiatsu licking upward from the body in the form's colour | none; density scales down with distance | none |
| pressure aura (`AURA` from the server, no direction) | Reikaku and the Reiatsu Goggles see a being, a raised guard, an awakening | One glowing shell enveloping the body in its Reiatsu colour: a teardrop hugging the figure, closing over the head into flame tongues that lick upward; thin and faint for a weak presence, tall, thick and flickering for a crushing one | Crushing and up: a ground ripple once a second; Overwhelming: dust pushed out along the ground; Heavy and up: rising sparks | none |
| `mask_on` | Hollowfication starts | White shards converging on the face | red-black pulse ring, eye glow | small shake for the player |
| `mask_break` | mask ends or shatters | Shards bursting outward from the face | fading white dust | none |
| `getsuga_trail` | while a Getsuga Tensho flies | Trail of crescent afterimages behind the projectile | sparks shed sideways, ground scuff if low | FOV kick on firing |
| `getsuga_impact` | Getsuga hits | Crescent-shaped burst along the travel direction | sparks, short scorch decal particles on the block face | small shake within 8 blocks |
| `cero_charge` | a Cero is charging (about 1 s) | Motes streaming inward to a growing orb | orb pulse, faint ring | none |
| `cero_trail` / `cero_impact` | Cero flies / hits | Dense beam-like trail / expanding ring explosion in the Cero's colour | embers, smoke | shake within 12 blocks on impact |
| `shunpo` | flash step | Afterimage silhouette left at the start, streak lines to the end | soft pop of dust on arrival | none |
| `slash` | a Zanpakuto hits something | A short crescent slash arc at the hit point, angled by swing | 3 to 5 sparks | none |
| `hollow_purify` | a Hollow dies to a Zanpakuto | The body breaking into motes of light that rise | mask fragment flecks falling | none |
| `konso` | a Plus is sent on | Column of warm light, soul rising | a black Hell Butterfly particle fluttering up | none |
| `imprint_complete` | an Asauchi becomes a Zanpakuto | Sword-shaped flare in the player's hand, ribbon burst | ring of Reishi motes | none |
| `level_up` | spirit level gained | Small Reishi swirl up the body | none | none |
| `garganta_open` | a rift opens | Black jagged tear splitting open with tooth-like edges | teal-purple streaks pulled inward, continuous slow drift while open | none |
| `senkaimon_open` | a gate lights | Sliding paper-door light opening outward | Hell Butterflies circling, gold motes | none |
| `boss_roar` | a Vasto Lorde enters combat or hits half health | Expanding shock ring in the boss's colour | dust kicked outward | shake within 24 blocks |

## Techniques (pass 2)

| Technique | How | Where |
| --- | --- | --- |
| Additive glow | own particle layer and mesh render types (vanilla particle shader, blend SRC_ALPHA/ONE, OIT variant); config `fancyGlow` falls back to translucent | `VfxRender` |
| Anticipation, smear, follow-through, impact flash | timed layers in each effect (gather 1 to 6 ticks before the release, a one-tick smear crescent, collapse after); flashes are `reduced` layers | `vfx_defs.py` |
| Eroded flipbooks | sprites drawn with noise alpha and a hot dissolve edge; the vanilla shader's alpha discard makes a fade erode | `draw_particles.py` |
| Ribbons | Catmull-Rom strips with tapering width and alpha: projectile trails, the swing ribbon (Shikai/Bankai, spirit colour), whips | `VfxMesh`, `VfxTrails`, `VfxSwing` |
| Beams | camera-facing strips with scrolling noise, halo, body, core and rim; grow with overshoot, shrink at the end | `VfxMesh` |
| Shock rings, arcs, decals | ground or oriented annuli (bright lead, dark trail), swept arcs, scorch / frost / crack / sigil decals that fade | `VfxMesh` |
| Big moment pass | one full-screen pass after the level: world position from depth, ray-marched pillar / sphere / crescent / portal with a bright rim, terrain shock rings, scene dimming, white-out, edge colour split; 4 at once | `VfxBigMoment`, `shaders/post/big_moment.fsh` |
| Debug | `/bleachvfx stats` (live particles, effects, meshes per pool, glow and big-moment state), `/bleachvfx play <kind>` | `VfxCommands` |

## New kinds (pass 2): what `Vfx.play(level, pos, kind, direction, scale, color)` means

`color` -1 uses the effect's own colour. Unless noted, `direction` is the facing (length ignored) and `scale` multiplies size.

| Kind | pos | direction | scale / color | Notes |
| --- | --- | --- | --- | --- |
| `ICE_DRAGON_TRAIL`, `FLAME_WAVE_TRAIL`, `RAIKOBEN_TRAIL`, `QUINCY_ARROW_TRAIL` | segment start | travel per tick (length = speed) | size | client attaches these to projectiles itself; a server call plays a 12-tick moving segment |
| `ICE_IMPACT`, `NAKE_IMPACT`, `HOMONKA_TRIGGER` | hit point | travel | size | |
| `TSUKISHIRO` | ground centre | - | radius ~2.5 x scale | circle, pillar at 0.5 s |
| `HAKUREN` | caster's feet | cone axis | reach ~10 x scale | |
| `HAKKA_NO_TOGAME` | caster | - | radius ~7 x scale | big moment: white sphere, white-out |
| `PETAL_CONE` | blade / hand | cone axis | size | |
| `PETAL_STORM` | centre | - | scale = radius in blocks | sizes not scaled |
| `SENKEI_AURA` | wielder's feet | - | - | loops 2 s per call; call every 40 ticks while active |
| `ZABIMARU_LASH`, `SHINSO_EXTEND`, `HIKOTSU_TAIHO_BEAM` | hand / muzzle | **length = reach in blocks** | width | |
| `HIKOTSU_TAIHO_CHARGE`, `CERO_CHARGE` | muzzle | aim | size | 1 s |
| `KYOKUJITSUJIN` | caster's feet | slash direction | size | big moment: fire crescent |
| `ZANKA_HEAT` | - | - | - | client-driven for a Ryujin Jakka wielder in Bankai |
| `BLOOD_MIST_SHIELD`, `RESTRUCTURE`, `BLUT_VENE`, `PRESSURE_CRUSH` | target's feet | - | size / colour | `PRESSURE_CRUSH` also pulses the vignette for a nearby local player |
| `HOMONKA_MARK` | mark point | - | size | |
| `RAIKOBEN_EXPLOSION` | centre | - | size | big moment: gold sphere, white-out |
| `ICE_WINGS` | wearer's feet | - | size / colour | client-driven while `bleachmod:daiguren_hyorinmaru` is held; a server call attaches to the nearest living entity within 2 blocks (see pass 3) |
| `NAME_SLIP` | hand | - | colour = the spirit's | |
| `DANGAI_KORYU` | - | flow axis | - | client-driven in `bleachmod:dangai` |
| `KOTOTSU_APPROACH` | front of the Cleaner | its travel | size | call every 40 ticks |
| `CANNON_CHARGE` / `CANNON_FIRE` | launch pad | - | size | fire: big moment pillar |
| `HEALING_SPRING` | spring centre | - | radius ~2 x scale | loops; call every 40 ticks |
| `REFORGE` | anvil | - | colour = the new spirit's | |
| `LICHT_REGEN` | bow | volley axis | size | |
| `VOLLSTANDIG_WINGS`, `FULLBRING_CLAD` | - | - | - | client-driven (Quincy release 2, Fullbringer release 1+) |
| `HIRENKYAKU`, `BRINGER_LIGHT` | start | **to the end point** | - | |
| `BRINGER_BLAST` | caster's feet | wave direction | size | |
| `RESURRECCION` | boss's feet | - | size / boss colour | big moment pillar |
| `DUEL_START`, `DUEL_END` | arena centre | - | size / colour | |

## New kinds (pass 3): requests from other lanes

| Kind | When | pos | direction | scale / color | Primary read and layers |
| --- | --- | --- | --- | --- | --- |
| `SUMMON_COLUMN` | a summoning brazier accepts an offering (3 s before the summons arrive) | top of the brazier | - | size / Reishi colour (default `SHIKAI_BLUE`) | Slow-rising Reishi column over a glowing sigil; motes spiral in from the 5 x 5 circle, streaks climb it, the base glow swells; at 2.85 s a flash, the column flares and a ring rolls out as the summons appear |
| `SHUNKO_BURST` | Shunko Wraps' wind burst | caster's feet | look (the cone) | size | White lightning crawling over the shoulders and back (primary), wind streaks whipping round the body, two gust arcs and streaks ahead to about 4 blocks, dust kicked along the ground |
| `SEKKISEKI_FIZZLE` | a technique refused by Sekkiseki (suppressed or cuffed) | the player's feet | - | size | Dull grey-violet sparks thrown out then pulled inward and dead within 0.5 s, a weak flare, a grey wisp; alpha-blended, never white-hot |
| `BONE_SPEAR_TRAIL` | while a thrown Bone Spear flies | segment start | travel per tick | size | Faint pale whoosh ribbon and bone grit shed behind; client attaches it to `ProjectileKind.BONE_SPEAR` itself |
| `ICE_WINGS` (reworked) | Daiguren Hyorinmaru (player holding it; Captain Hitsugaya in phase 2 by server call) | wearer's feet | - | size / colour | Two crystalline ice wings unfold from the back over 0.4 s (`icewing` flipbook), then hold; an ice tail from the small of the back to the ground (crossed planes), three purple ice flowers over the shoulders, frost drifting off; a server call every 20 to 40 ticks extends it without re-opening |

Looping effects may mark particle layers `once` (first cycle only: an opening) or `later` (every cycle after it). Body-attached planes (`body=`): the quad's local +X is the body's left and the wing sprites are right wings with the root at the texture's left, so the right wing is `flip=True` with a positive yaw and the left one plain with a negative yaw.

Big moments also play for `RELEASE_BANKAI`, `CERO_IMPACT` when the colour is black (Cero Oscuras), `SENKAIMON_OPEN` and `GARGANTA_OPEN`. `VfxClient.pressure(int level)` (0 to 3) sets the persistent pressure vignette on the local player's screen.

## Pass 4: a release of its own for every sword, attacks with weight, screen effects that never blind

The owner's verdict on pass 3: the releases were one effect in different colours, the attacks were lacklustre, and the full-screen effects got in the way of seeing. Pass 4 rebuilds all three. Sheets: `Design/sheets/vfx_releases_shikai.png`, `vfx_releases_bankai.png`, `vfx_attacks.png`, `vfx_screen.png`.

### What was learned from Upgrade Arsenal's Jujutsu effects (technique only; no code or texture is copied)

1. **One routine per move, with named beats.** Each technique has its own sequence with explicit timing, not a shared burst with a colour argument. Here: one effect graph per release and per attack, written as wind-up, stillness, release, afterglow.
2. **Shared building blocks, composed differently.** A small set of world-space meshes (blade arcs, shells, helices, rings, beams) is reused, and the choice and timing of them makes the move. Here: the new `blade`, `helix` and `dome` mesh layers next to `ring`, `beam`, `arc`, `decal`.
3. **Silhouette in the world, not on the screen.** The move is read from a mesh with a bright rim standing in the world; particles only dress it.
4. **Sound per beat.** Two or three layered sounds on each beat, pitched apart. Here: `sound` layers played by `VfxSound`: the mod's own `bleachmod:technique.*` one-shots first, a vanilla sound event under them only where none fits (see "Sound" below).
5. **Screen punctuation only at the peak, and short.** A sharp attack and a curved fall for hits, soft in and out for sustained ones.
6. **The world keeps a mark.** Scorch, frost, cracks and dust stay for a few seconds after the hit.
7. **Darken near the technique, not the whole screen.** Local shells and dark blades instead of scene dimming.

### The four beats

| Beat | What happens | Tools |
| --- | --- | --- |
| Wind-up | things are drawn in, the sword does its own thing (cloth unwinds, blade sinks, water coils) | `gather`, helix reveal, inward rings, FOV punch-in for the wielder |
| Stillness | 2 to 6 ticks where almost nothing moves; one glint | `glint`; no new particles |
| Release | the shape that carries the release appears in one or two ticks; sounds, camera shake, the screen treatment | `blade`, `dome`, `beam`, `big`, `shake`, `fov`, `screen` |
| Afterglow | what is left: drifting petals, rime, heat, a decal | slow particles, `decal` |

### Releases (played by the client from the held sword's spirit; `VfxKind.forRelease(spirit, bankai)` for server calls)

| Kind | Ticks | Release at | What it is, without its colour | Screen treatment | Peak particles / mesh quads |
| --- | --- | --- | --- | --- | --- |
| `REL_ZANGETSU` | 54 | 12 | hilt cloth unwinds in a helix; a pillar and one 300 degree sweep of the cleaver | speed lines, pulse | 96 / 429 |
| `REL_TENSA_ZANGETSU` | 74 | 20 | a dark shell shrinks onto the wielder, five still ticks, one flat shockwave | ink, pulse | 70 / 710 |
| `REL_SENBONZAKURA` | 52 | 13 | the upright blade comes apart from the tip in three bands into three orbiting petal streams | petals | 111 / 156 |
| `REL_KAGEYOSHI` | 84 | 38 (rows rise at 12 and 15) | the sword sinks into the ground; two rows of seven giant blades rise and stand; all scatter into a four-armed storm | petals, iris, pulse | 131 / 264 |
| `REL_HYORINMARU` | 56 | 13 | a helix of water coils up, freezes white, and a dragon rears from it | frost | 79 / 373 |
| `REL_DAIGUREN` | 80 | 18 | frost walks out over the ground; wings, a ring of spires and three ice flowers | frost, iris, pulse | 85 / 141 |
| `REL_SHIRAYUKI` | 48 | 15 | a white circle is drawn on the ground by one stroke and settles | white iris | 47 / 108 |
| `REL_HAKKA` | 76 | 22 | a long stillness; a white ground dome that holds, then cracks at 48 | frost, iris, pulse | 66 / 345 |
| `REL_ZABIMARU` | 42 | 13 | segments lock out one by one, then one whip sweep round the wielder | fangs | 42 / 296 |
| `REL_HIHIO_ZABIMARU` | 80 | 20 | vertebrae coil up, the skull appears, and it roars | fangs, pulse | 79 / 499 |
| `REL_RYUJIN_JAKKA` | 52 | 10 | a wide, short pillar of fire inside a wall of flame | heat, pulse | 128 / 181 |
| `REL_ZANKA` | 78 | 24 | every flame is swallowed; a charred blade; heat with no fire | shimmer | 66 / 142 |
| `REL_SHINSO` | 30 | 5 | no wind-up: one line out and back | speed lines | 25 / 120 |
| `REL_KAMISHINI` | 62 | 14 | a line 44 blocks long, then a flat 130 degree sweep | speed lines, pulse | 49 / 448 |
| `REL_BENIHIME` | 46 | 12 | a standing crescent inside a dome of mist | mist | 60 / 368 |
| `REL_BENIHIME_ARATAME` | 84 | 26 | stitches run along six seams in the ground, a figure rises behind, the seams open | crack, mist, pulse | 189 / 374 |
| `REL_SUZUMEBACHI` | 30 | 6 | a helix round the arm, the stinger and the crest | rays | 15 / 156 |
| `REL_JAKUHO_RAIKOBEN` | 74 | 19 | plates converge on the arm, the missile, a back-blast and reticle rings | rays, pulse | 71 / 193 |
| `REL_QUINCY` | 42 | 13 | Reishi lines drawn in; the bow stands up with the cross | lightfall | 37 / 260 |
| `REL_VOLLSTANDIG` | 76 | 26 (light from 12) | a shaft of light from above; halo, cross and wings | lightfall, pulse, iris | 88 / 408 |
| `REL_FULLBRING` | 40 | 12 | square steps underfoot; one plate locks on | pixels | 21 / 188 |
| `REL_FULLBRING_COMPLETE` | 66 | 21 | plates converge in four waves; the core lights | pixels, pulse | 50 / 672 |

Peak cost is for one instance seen from close by. Beyond 24 blocks the layers marked `sec` are not played (roughly half the cost); the right-hand frame of each sheet row shows the release from 40 blocks.

### Attacks rebuilt in pass 4

`SLASH`, `SHUNPO`, `GETSUGA_TRAIL`, `GETSUGA_BLACK_TRAIL`, `GETSUGA_IMPACT`, `GETSUGA_BLACK_IMPACT`, `CERO_CHARGE`, `CERO_TRAIL`, `CERO_IMPACT`, `PETAL_CONE`, `PETAL_STORM`, `SENKEI_AURA`, `SENKEI_CAST`, `ICE_DRAGON_TRAIL`, `RYUSENKA_TRAIL`, `ICE_IMPACT`, `FREEZE_ENCASE`, `TSUKISHIRO`, `HAKUREN`, `HAKKA_NO_TOGAME`, `ZABIMARU_LASH`, `HIKOTSU_TAIHO_CHARGE`, `HIKOTSU_TAIHO_BEAM`, `HIKOTSU_TRAIL`, `HIKOTSU_IMPACT`, `FLAME_WAVE_TRAIL`, `FLAME_IMPACT`, `KYOKUJITSUJIN`, `SHINSO_EXTEND`, `KAMISHINI_EXTEND`, `NAKE_TRAIL`, `NAKE_IMPACT`, `BLOOD_MIST_SHIELD`, `FLASH_STING`, `RAIKOBEN_LAUNCH`, `RAIKOBEN_EXPLOSION`, `HOMONKA_MARK`, `HOMONKA_TRIGGER`. Definitions: `ModSource/tools/vfx/vfx_attacks.py`. Not rebuilt (pass 2 and 3 definitions): `RESTRUCTURE`, `RAIKOBEN_TRAIL`, `ZANKA_HEAT`, `ICE_WINGS`, the Quincy and Fullbringer attacks, mask, gates and the other non-combat kinds.

Each hit has an impact frame (a white point for one or two ticks before the shape), a world-space shape, two or three sounds, a short shake for cameras nearby and a mark left behind.

### New kinds (pass 4): what `Vfx.play(level, pos, kind, direction, scale, color)` means

`color` -1 uses the effect's own colour.

| Kind | pos | direction | scale / color |
| --- | --- | --- | --- |
| `REL_*` | the wielder's feet | - | colour ignored |
| `GETSUGA_BLACK_TRAIL`, `RYUSENKA_TRAIL`, `HIKOTSU_TRAIL`, `NAKE_TRAIL` | segment start | travel per tick | size (the client attaches these to projectiles itself) |
| `FLASH_STING` | start of the dash, 1 block up | **the dash (length = distance)** | - |
| `FLAME_IMPACT`, `HIKOTSU_IMPACT` | hit point | travel | size |
| `RAIKOBEN_LAUNCH` | muzzle | aim | size |
| `SENKEI_CAST` | the wielder's feet | - | size |
| `KAMISHINI_EXTEND` | hand | **length = reach in blocks** | width |
| `FREEZE_ENCASE` | middle of the target | - | target height / 2 |
| `TERRAIN_DEBRIS` | where the ground broke | - | size; colour = the block's or the attack's |
| `TERRAIN_DUST` | on the ground | - | radius / 2; colour = the dust's |
| `TERRAIN_CUT` | middle of the gouge, on the ground | along the gouge | half its length; colour = the attack's |
| `TERRAIN_SCORCH` | on the ground | - | radius / 2 (lasts 8 s) |
| `SCORCH_EMBERS` | on the ground | - | radius / 2 (3 s; call again to keep it) |
| `TERRAIN_FROST` | on the ground | - | radius / 2 (lasts 7 s) |
| `FROST_SPREAD` | on the ground | - | final radius / 4 |
| `ICE_ERUPTION` | base of the spike, on the ground | - | height / 3 |
| `ICE_SHATTER` | centre of the block | - | size |
| `PETAL_SETTLE` | on the ground | - | radius / 3 |

### Screen effects: the rule

The middle 60 percent of the view is never covered. Every treatment is pixel art drawn at the borders, from textures whose central 60 percent is asserted transparent by `tools/vfx/draw_screen.py`. The one exception is the **pulse**: a fill of at most 22 percent for 2 ticks (`VfxTune.PULSE_MAX_ALPHA`, `PULSE_TICKS`), which then lives on as an edge glow. Nothing lingers: every treatment has a length and fades. The old full-screen flash is now the pulse. The big-moment pass's scene dimming and white-out are confined to the border as well (the white-out keeps the same 2-tick pulse in the middle), and `screenEffects` 0 switches them and the colour split off.

| Treatment | Looks like | Used by |
| --- | --- | --- |
| `pulse` | two ticks of faint tint, then an edge glow | the release tick of most swords, large impacts |
| `iris` | a glow in the four corners | Kageyoshi, Daiguren, Shirayuki, Hakka, Vollstandig |
| `frost` | fern frost creeping in from the corners | Hyorinmaru, Daiguren, Hakka, Tsukishiro |
| `ink` | black pools crackling at the border, red-edged | Tensa Zangetsu, black Getsuga impact |
| `petals` | cherry petals crossing the borders | Senbonzakura, Kageyoshi, Senkei, the petal storm |
| `heat` | flame along the bottom edge | Ryujin Jakka, flame impact, Raikoben explosion |
| `shimmer` | pale heat bands top and bottom, no flame | Zanka no Tachi, Kyokujitsujin |
| `speed` | speed lines from the borders | Zangetsu, Shinso, Kamishini, Shunpo |
| `mist` | blood-mist in the corners and low edge | Benihime, Nake impact |
| `crack` | seams cracking in from the edges | Benihime Aratame |
| `rays` | gold rays from the border | Suzumebachi, Raikoben, Flash Sting |
| `lightfall` | bars of light coming down from the top edge | Quincy, Vollstandig |
| `fangs` | teeth closing from top and bottom | Zabimaru, Hihio Zabimaru, Hikotsu Taiho |
| `pixels` | squares flickering at the borders | Fullbring |

Options (client config): `screenEffects` 0 draws nothing, 1 draws every treatment at half strength and no pulse, 2 is full. `reducedMotion` turns the transient treatments, shake and FOV beats off. Debug: `/bleachvfx screen <treatment>`.

### Tools and files (pass 4)

- `tools/vfx/vfx_releases.py`, `tools/vfx/vfx_attacks.py`: the pass 4 definitions; `vfx_defs.py` merges them over the older ones by kind.
- Mesh layers: `blade` (a curved blade with core and rim, optionally sweeping round a pivot or following the wielder), `helix` (a ribbon wound round an axis that reveals along its length), `dome` (a rim-lit shell), `screen`, `sound`, `shake`, `fov`, `big`. Layer flags `once` (first cycle of a loop) and `nofirst` (not for the wielder in first person).
- `python tools/vfx/preview_vfx.py --sheets` renders the four sheets; `--screen` only the screen sheet; a kind name renders one strip to `tools/preview/vfx/`.

### Sound

A `sound` layer names a sound id: `bleachmod:technique.<name>` (the Sound Designer's one-shots; `gen_vfx.py` checks the name against `assets/bleachmod/sounds.json`) or a bare vanilla sound event id (checked against `SoundEvents.java`). `VfxSound` plays at most 6 sounds a tick.

- **Every Shikai** cues `technique.shikai`, **every Bankai** `technique.bankai`, each with the sword's element sound: `petal_swarm` (Senbonzakura), `ice_crack` / `ice_freeze` / `ice_shatter` (Hyorinmaru, Shirayuki), `flame_whoosh` / `flame_roar` (Ryujin Jakka), `chain_lash` (Zabimaru), `lance_extend` (Shinso), `sting_hit` / `homonka_toll` (Suzumebachi), `missile_launch` / `missile_blast` (Raikoben), `getsuga_launch` / `getsuga_impact` / `slash` (Zangetsu), `pressure_drone` / `pressure_heartbeat` (Tensa Zangetsu), `cero_charge` / `cero_fire` / `cero_impact` (Cero, Hikotsu Taiho), `shunpo` (flash step, Flash Sting).
- **Cue ahead of the beat.** A one-shot whose own peak is some ticks into the file is cued that many ticks early, so the peak lands on the effect's beat: `technique.bankai` detonates 9 ticks in and is cued at the release tick minus 9. `technique.shikai` blooms 29 ticks in, later than any Shikai's release tick, so it is cued at tick 0 and pitched to 1.9 to 2.0.
- **Sounds by size.** `snd(..., min_scale=s)` plays only when the effect's scale is at least `s`: `TERRAIN_DEBRIS` adds `technique.getsuga_impact` from scale 2 (a crater), not for a chipped block.
- **Vanilla sounds kept** (nothing in the technique set fits): dragon growl and wing flap (ice dragons), `conduit.activate` and powder snow (Hakka), `ravager.roar` and bone (Hihio Zabimaru, Hikotsu Taiho), basalt, fire and lava hiss (Zanka, Kyokujitsujin), `vex.charge`, brewing and bell (Benihime), `warden.sonic_boom` and `trident.return` (Shinso, Kamishini), anvil, pling and netherite (Raikoben), chimes, beacon and bell (Quincy, Vollstandig, Kageyoshi), sculk and respawn anchor (Fullbring), and the block-break sounds of the terrain kinds (stone, gravel, powder snow, cherry leaves, fire hiss).
- The combat and creature lanes play their own sounds for some of the same moments; where a lane starts playing one of these kinds it should drop its own sound for that moment, or the two double.

### Screenshot run (testing every effect in the real client)

`client/vfx/VfxShots.java`, armed by `VfxClientHooks.armShotsIfAsked()` only in a development run and only when `ModSource/run/vfxshots/script.txt` exists. Without the file nothing is registered and the class is never loaded; in the shipped jar the check is skipped altogether.

Start it with `gradlew runClient`. It waits for the title screen, deletes and recreates the flat creative world `bleach_vfxshots`, stops time and weather, puts an armour stand down as the stand-in wielder, then for every `VfxKind` (taken from the enum) plays the effect and saves pictures of its start, peak and tail from a fixed camera with the HUD hidden; a midnight pass saves each peak again; a first-person pass plays every kind that touches the screen on the player and every screen treatment and pressure level on its own. It writes `run/vfxshots/out/report.txt` and quits.

| Script line | Meaning |
| --- | --- |
| `window <w> <h>` | size of the game window, so of the pictures |
| `time noon` / `time midnight` | a world pass at that time (noon: three pictures per kind; midnight: the peak only) |
| `self on` / `off` | first-person pass of the kinds (default on) |
| `screen on` / `off` | screen-treatment pass (default on) |
| `only KIND,KIND` | only these kinds |
| `shot KIND a b c` | effect ages in ticks to photograph for that kind |
| `floor <block id>` | replaces the grass under the stage |
| `keep` | leave the game open at the end |

Picture moments come from each effect's own graph (its strongest shake is the beat: half way up the wind-up, two ticks after the beat, well into the afterglow), with hand-set exceptions in the `AGES` table of `VfxShots` and the script's `shot` lines. Files: `<kind>_1..3.png`, `<kind>_night_1.png`, `<kind>_self_1..2.png`, `screen_<treatment>_1..3.png`, `screen_pressure_<level>_1.png`.

One report line per job: `KIND pass=noon|night|self|screen peakParticles=.. peakEffects=.. peakMeshes=.. worstFrameMs=.. shots=.. ages=.. sounds=.. error=none|<exception>`. The peaks are the counters of `/bleachvfx stats`. `worstFrameMs` is the most work one frame took while the effect played (that frame's client ticks plus its draw call, without the wait for vsync), to be read against the baseline line at the top. A sound id that is not registered is marked `(MISSING)`. A failure in this lane's tick or draw hooks is caught, written on that line, and the run goes on. The last two lines are the totals and `VFXSHOTS DONE`.

## The big-moment director (`client/vfx/VfxMoment.java`)

Not the big-moment pass. The pass (`VfxBigMoment`) is the full-screen shader that draws a pillar, sphere or crescent. The director stages the moment around an effect: camera, letterbox bars, name card, rings on the ground and sound, all timed against the effect's **hit**. The hit is the effect graph's strongest shake; with no shake, its first screen, big, flash or pressure layer after the start. The effect's own graph still draws the move. Numbers are the four columns of the `MOMENT_*` tables in `VfxTune`; the table below copies them as they stand on 2026-12-04, and `VfxTune` has the last word.

| | Technique | Shikai | Mask | Bankai |
| --- | --- | --- | --- | --- |
| Kinds (`VfxMoment.tier`) | `HAKKA_NO_TOGAME`, `KYOKUJITSUJIN`, `RAIKOBEN_EXPLOSION`, `BOSS_ROAR`, and `CERO_IMPACT` when its colour is dark (Cero Oscuras) | `RELEASE_SHIKAI`, the nine Shikai `REL_*`, `REL_QUINCY`, `REL_FULLBRING` | `MASK_ON` | `RELEASE_BANKAI`, the nine Bankai `REL_*`, `REL_VOLLSTANDIG`, `REL_FULLBRING_COMPLETE`, `RESURRECCION` |
| Letterbox bars (share of the screen's height) | none | 0.075 | 0.09 | 0.125 |
| Name card | none | command and name | none | label and name, larger |
| Border darkens in the wind-up | no | 0.55 | 0.7 | 0.85 |
| FOV: tighten before the hit, punch out on it | 0, +0.04 | -0.04, +0.07 | -0.05, +0.08 | -0.08, +0.12 |
| Ring drawn in along the ground (blocks) | none | 4.5 | 4 | 7 |
| Hit-stop (ticks) | 1 | 2 | 3 | 4 |
| View kick, shake, shake length (ticks) | 0.8, 0.7, 10 | 1.6, 1.3, 14 | 2.2, 1.7, 18 | 3.6, 2.6, 28 |
| Edge flash: strength, ticks | 0.45, 3 | 0.75, 4 | 0.85, 5 | 1.0, 6 |
| Shock ring on the ground, pressure wave in the air (blocks) | 5, none | 7.5, 4.5 | 8, 5 | 14, 10 |
| Border keeps the moment's colour (ticks) | 14 | 32 | 36 | 64 |
| Bars hold after the hit (ticks) | | 30 | 26 | 46 |
| Bystanders within (blocks, times the effect's scale) | 16 | 20 | 20 | 32 |

The three parts:

1. **Wind-up** (start to hit). The bars slide in over 8 ticks and the release command types itself into the top bar. The border of the view darkens. The FOV tightens for the local player. A ring is drawn in along the ground when the wind-up is at least 6 ticks long. A rising tone is cued so that it ends on the hit (none at the technique tier).
2. **Hit.** A short hit-stop: this lane's effects stand still for the ticks in the table, on the client only. The centre pulse and a hard edge flash. A kick of the view and a shake. The FOV punches out. The name slams into the bottom bar. A shock ring rolls out along the ground and a pressure wave through the air. A two-layer boom.
3. **Aftermath.** The border keeps the moment's colour and eases back. The bars hold, then slide away in 10 ticks. A low tail sound 16 ticks after the hit.

Who sees what: the world part (rings, wave, dust) is drawn on every client that plays the effect. The camera and screen part is for the player it happens to. Bystanders inside the radius get a weaker shake and edge treatment, no FOV change and no bars. The exception is a Bankai-tier release called by the server (a boss): everyone near sees its bars and card. At most 4 moments run at once.

Options: `bigMoments` off leaves a plain shake and pulse at 0.6 strength. `reducedMotion` drops the shake, kick, FOV, flashes, dimming and hit-stop; the bars and card stay and fade instead of sliding. `screenEffects` 0 drops everything on the screen. Card text: `bleachmod.vfx.card.*` in `tools/lang/vfx.json`.

A new kind joins a tier by one line in `VfxMoment.tier` (and one in the card table if it has a card). Nothing else is needed: the director reads the hit from the kind's own graph.

## Hollow path: the effects it needs (designed and built 2026-12-04)

For the fourth player path (`Paths.md`, "Hollow (Arrancar)"). Kinds are appended to `VfxKind`; graphs go in `tools/vfx/`. The path's colours are already in the palette: `HOLLOW_BONE`, `HOLLOW_RED`, `HOLLOW_EYE`, `CERO_RED`, `CERO_BLACK`. Its look in one line: bone white and dried-blood red, hard edges, dry sounds; nothing glows blue and nothing leaves an afterimage.

**As built:** the graphs are in `tools/vfx/vfx_hollow.py`; the preview sheet is `tools/preview/hollow_path_vfx.png` (`python tools/vfx/preview_hollow.py`). Two colours were added to the palette (`VfxTune`): `HIERRO_STEEL` (pale steel, Hierro's default) and `CHAIN_RUST` (the Encroachment's links). One new sprite family, `hollowmark` (11 frames, all drawn by `draw_particles.py`): 0 claw rake, 1 four-point star, 2 shoulder plate, 3 forearm blade, 4 half-helm with one horn, 5 chain link, 6 spine ridge, 7 to 10 four slices of a standing figure (Sonído). A particle layer can now `home`: its attraction point is the far end of the direction instead of the spawn point (used by `DEVOUR`).

**Reused as they are, no new kind:**

| Moment | Kind | Note |
| --- | --- | --- |
| Cero (stage 2 and up) | `CERO_CHARGE`, `CERO_TRAIL`, `CERO_IMPACT` in `CERO_RED` | the trail is attached to `ProjectileKind.CERO` already |
| Descorrer | `GARGANTA_OPEN`, `GARGANTA_DRIFT` | `Rifts.openRift` plays them itself |
| Becoming a Hollow (the Encroachment succeeds, or the pack's roll) | `MASK_ON` at the head, colour `HOLLOW_BONE` | white matter pours over the face; it is a mask-tier big moment already |
| Reaching stage 3 (the mask breaks) | `MASK_BREAK` at the head, then `LEVEL_UP` | |
| Resurrección ends | `RELEASE_SEAL` | |
| Crater of Gran Rey Cero | `TERRAIN_SCORCH`, `SCORCH_EMBERS`, `TERRAIN_DEBRIS` | called by Combat with the crater, as for a black Cero |

**New kinds:**

| Kind | When | pos | direction | scale / color | Build-up | Hit | Aftermath | Starts from | Size |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `HOLLOW_LUNGE` | Lunge (V, stages 1 and 2) | start | **to the end point** | - | 1 tick: a dust ring kicked up at the feet | a low dark-red streak along the path, close to the ground, with three bone-white scratch lines beside it | a landing scuff and dust for 8 ticks | `SHUNPO` without its afterimage; the `HIRENKYAKU` call shape | Small |
| `REND` | Rend | the player's chest (0.7 of its height) | facing | reach / 3.5 | 2 ticks: one glint at the drawn-back hand | three parallel bone-white claw arcs sweep 90 degrees in 3 ticks, each with a dark-red trailing edge | a three-score claw rake (one `hollowmark` sprite) hangs in the air for 8 ticks and fades | `SLASH` (three `arc` layers side by side) | Small |
| `BALA_TRAIL` | while a Bala flies (player's or the Arrancar mob's) | segment start | travel per tick | size | first tick only: a flat ring 0.4 blocks wide at the fist | a short hard bolt: white core, `CERO_RED` shell, a tail tapering over 1.5 blocks, no smoke | none | `QUINCY_ARROW_TRAIL`; the client attaches it to `ProjectileKind.BALA` | Small |
| `BALA_IMPACT` | a Bala hits | hit point | travel | size | 1 tick: a white point | a four-point red star 0.6 blocks across and six sparks | gone in 5 ticks; no scorch, no decal | `NAKE_IMPACT`, smaller | Small (fired twice a second) |
| `SONIDO` | Sonído (V, stage 3 and up) | start | **to the end point** | - | none: it is instant | the body shears into four flat slices that slide apart for 2 ticks; a hard thin pressure ring at the start, a thin dark-red line to the end point for 2 ticks, a smaller ring at the end. A dry crack, not a whoosh. `speed` lines for the stepping player, 3 ticks | bone-white grit falls at both ends for 6 ticks | `HIRENKYAKU` | Small |
| `HIERRO_ON` | Hierro is turned on | the player's feet | - | size; colour `Vfx.DEFAULT_COLOR` = `HIERRO_STEEL` | none | a pale steel sheen runs from the feet to the head in 6 ticks; a plate-shaped flash at the chest; a dull clang | grit falls from the shoulders | `BLUT_VENE` | Small |
| `HIERRO_BLOCK` | a blow or shot lands on Hierro (the caller sends at most 4 a second) | the body's middle, 0.4 blocks toward the attacker | from the attacker to the victim (zero when there is no direct attacker) | size; colour default (`HIERRO_STEEL`) | none | 1 tick: a pale flat plate facing the attacker, and a fan of five pale sparks thrown back along the blow; a metal tick | none | `BLUT_VENE`, one layer | Small |
| `DEVOUR` | a Hollow player's kill is eaten | the dead Hollow's middle | **to the player's chest (length = distance)** | colour: `HOLLOW_RED`; pale gold for a Plus soul | 2 ticks: the remains break into 12 motes | the motes are pulled along a curve into the player's chest over 10 ticks (a `home` layer) | a red flash on the chest at tick 12 | `HOLLOW_PURIFY` turned round: pulled in instead of rising | Small |
| `ENCROACHMENT` | the Broken Chain trial, every 40 ticks for its 60 s | the player's chest | **up, its length = how far the trial has run, 0 to 1; `VfxKind.ENCROACHMENT_FAILED` (2) = it failed** | scale 1 (scale would shrink the links); colour default (`CHAIN_RUST`) | loops 2 s a call: three rust-grey chain links circle the chest, and black motes are drawn into one point on it | the links circle tighter and faster as progress rises (variants `ENCROACHMENT_MID` from 0.34, `ENCROACHMENT_LATE` from 0.67, with a red pulse) | on failure (`ENCROACHMENT_FAIL`, length 2) the links fall and break into grey sparks | `SENKEI_AURA` (each call plays 2 s) | Continuous |
| `GRAN_REY_CERO_CHARGE` | the 1.5 s charge | the open hand | aim | size | ticks 0 to 8: dark-red drops rise from the hand into one point (the blood price). Ticks 8 to 24: the orb grows to 0.9 blocks: crimson with a spinning `CERO_BLACK` band and two thin counter-turning rings; dust and small debris are drawn in along the ground. Ticks 24 to 30: stillness, the orb shrinks by a third, one glint | (the shot itself is the trail) | none | `CERO_CHARGE`, 30 ticks instead of 20 | Medium |
| `GRAN_REY_CERO_TRAIL` | while it flies | segment start | travel per tick | size | none | a bolt twice a Cero's width: white-hot core, crimson body, a `CERO_BLACK` helix wound round it; a ripple ring shed at ticks 0, 4 and 8 of each 12-tick cycle | the rings hang 6 ticks | `CERO_TRAIL`; attached to Gran Rey Cero's own `ProjectileKind` | Medium |
| `GRAN_REY_CERO_IMPACT` | it lands | hit point | travel | scale 1 = blast radius 5 | 2 ticks: a white point (the impact frame) | a crimson `dome` of radius 5 with a black rim that holds 6 ticks and collapses; a flat shock ring out to 8 blocks and a second, slower, dark ring; screen `pulse` and `ink` | red-black wisps rise for 3 s over the scorch | `CERO_IMPACT` in its Cero Oscuras size | Large; a big moment at the **technique** tier |
| `REL_RESURRECCION` | a Hollow player releases (Sneak + Z) | the player's feet | - | colour ignored | see the release row below | | | the boss kind `RESURRECCION` stays as it is for mobs | Huge; a big moment at the **Bankai** tier |
| `RESURRECCION_FORM` | client-driven while a Hollow-path player is in release 2, starting 36 ticks after the release (`VfxTune.RESURRECCION_FORM_DELAY`, when its plates have locked on) | - | - | - | first cycle (`once`): the plates snap on | body-attached planes: shoulder plates, a spine ridge, forearm blades, a half-helm with one horn over the mask remnant, a faint red glow at the eyes | later cycles: two red wisps a second off the shoulders | `FULLBRING_CLAD` | Continuous |

The release, in the pass 4 table's form:

| Kind | Ticks | Release at | What it is, without its colour | Screen treatment | Peak particles / mesh quads |
| --- | --- | --- | --- | --- | --- |
| `REL_RESURRECCION` | 78 | 24 | The blade is held point down before the chest. Reiatsu is drawn in along a helix round it (ticks 0 to 18). Six still ticks, one glint at the guard. At 24 the blade bursts into a dense column 1.5 blocks wide and 8 high with one flat shock ring. Bone plates fly in out of the column and lock onto the body in three waves (ticks 26, 30, 34); a 2-tick yellow glint at the eyes (`HOLLOW_EYE`). Bone dust settles, red wisps cling to the limbs, a crack decal stays 4 s. | fangs, pulse | target: at most 200 / 500 |

Rules for the VFX Artist:

- **Resurrección is the path's top tier.** `REL_RESURRECCION` goes in the Bankai column of `VfxMoment.tier`. Its card is the label `bleachmod.vfx.card.resurreccion` (it exists already) with no name line: a player's release has no name of its own. `GRAN_REY_CERO_IMPACT` goes in the technique column, next to Cero Oscuras. Nothing else on the path is a big moment: Bala, Sonído, Rend and Hierro are used many times a fight and must stay small.
- **Release kind for the path.** `VfxWatch` plays `REL_RESURRECCION` when a `PATH_HOLLOW` player's release goes to 2, and `RELEASE_SEAL` when it leaves it. While it is 2 the form effect is `RESURRECCION_FORM` in place of the plain `AURA`, the way a Quincy gets `VOLLSTANDIG_WINGS` and a Fullbringer `FULLBRING_CLAD`. Drawing the Sealed Blade is not a release and plays nothing.
- **Sonído is not Shunpo.** Shunpo blurs and leaves an afterimage. Sonído cuts: slices, a ring, a crack of sound, and the player is simply somewhere else.
- **Sounds** follow the pass 4 rules. From the existing set: `technique.cero_charge`, `cero_fire` and `cero_impact` for Bala (pitched up, short) and Gran Rey Cero (pitched down, with `pressure_heartbeat` under the charge); `technique.slash` pitched down for Rend; `technique.shunpo` pitched up with a short low thud for Sonído. New one-shots, synthesised by `tools/vfx/synth_moments.py` (2026-12-04): `technique.sonido` (dry crack, 3 variants), `technique.hierro` (dull clang, 2), `technique.devour` (bone crunch and a low swallow, 2); `HIERRO_BLOCK` uses `technique.hierro` pitched up.
- **Screen effects** obey the middle-60-percent rule. Only three kinds touch the screen: `SONIDO` (`speed`, 3 ticks, the stepping player only), `GRAN_REY_CERO_IMPACT` (`pulse`, `ink`) and `REL_RESURRECCION` (`fangs`, `pulse`).
- Every new kind is found by the screenshot run and the `/test` gallery from the enum; no list needs editing.
- **Empowered hit, role 5.** `EMPOWERED_HIT` with `VfxKind.HIT_HOLLOW` plays the variant `EMPOWERED_HIT_HOLLOW`: a dark `CERO_RED` heart under a bone-white rim, a three-score claw rake across it, a thin ring, sparks and a fleck of bone.
- **Hierro has no continuous sheen.** It is server-only with no synced flag, so only `HIERRO_ON` and `HIERRO_BLOCK` show it.

## Budget

| Effect size | Max particles at once per instance | Max life |
| --- | --- | --- |
| Small (slash, level up, mask break) | 20 | 1 s |
| Medium (Getsuga, Cero, Shunpo, Konso, gates) | 80 | 2 s |
| Large (releases, boss roar) | 200 | 3 s |
| Huge (Bankai releases, the Raikoben explosion) | 320 | 4 s |
| Continuous (aura, open rift) | 12 per second per source | 1.5 s each |

Pass 4 mesh pools: 24 blades, 8 domes (a blade is about 140 quads, a dome 180 per pass). Meshes are not drawn beyond 64 blocks.

Meshes are pooled: 64 ribbons, 24 beams, 48 rings, 48 arcs, 64 decals (the oldest decal gives way). At most 96 effects run at once, 2400 VFX particles live, and 4 big moments. Effects more than 48 blocks from the camera are skipped; between 24 and 48 blocks, secondary layers are skipped. Honour the game's particle setting (All / Decreased / Minimal).

## How other lanes use it

- Server side: `Vfx.play(level, position, VfxKind, direction, scale)` sends the effect to nearby clients.
- Form changes, auras and mask effects need no call: the client watches each visible player's synced `SoulData`.
- Projectile trails: the client attaches trails to projectile entities by their kind.

## Empowered hits (`EMPOWERED_HIT`, 2026-12-04)

The strike stance ("Reiatsu Empowered Hits", key R) used to borrow big effects for every punch (a Slash and a Getsuga impact for a Soul Reaper, Licht Regen and Blut Vene for a Quincy, Bringer Light and Bringer Blast for a Fullbringer). A Getsuga on every swing cheapened the real technique. Now every empowered hit plays one small effect of its own, sized like Upgrade Arsenal's cursed-energy punch: about half a block at the stance's scale, gone in 8 ticks.

- **Call** (combat lane, `Stances.impact`): `Vfx.play(level, contact, EMPOWERED_HIT, dir.scale(role), size, color)`. `contact` = the target's surface facing the attacker (chest height minus half its width along the hit); `dir` = eye to target, unit; `size` = `STRIKE_VFX_BASE + bonus * STRIKE_VFX_PER_BONUS` (about 0.55 to 0.9).
- **Role = the direction's length** (`VfxKind.HIT_*`, read back with `VfxKind.hitRole`; `VfxTimeline.graphFor` picks the graph): 1 Soul Reaper, 2 Soul Reaper masked, 3 Quincy, 4 Fullbringer, 5 the playable Hollow (its own `EMPOWERED_HIT_HOLLOW` variant: dark Cero-red heart, bone-white rim, a claw rake). The `/test` gallery shows role 1.
- **Skeleton, every role:** a tight flare at the contact (two ticks of white), the role's mark flat across the hit, one thin shock ring facing along the hit, a few short sparks thrown on through the target. A hair of shake (0.3 degrees, only within 5 blocks of the contact, falling off with distance). No flash, no screen treatment, no FOV, no hit-stop, no sound of its own (the stance plays the hit sound); `VfxMoment` does not treat it as a moment.

| Role | Variant | Look |
| --- | --- | --- |
| Soul Reaper | `EMPOWERED_HIT` | the player's spirit colour; a clean crescent nick across the flare, at a random angle, like a sword's edge |
| Soul Reaper, mask on | `EMPOWERED_HIT_MASKED` | black core under a red rim, the same nick and ring in red, a breath of black Reiatsu |
| Quincy (Blut Arterie) | `EMPOWERED_HIT_QUINCY` | pale blue-white; an upright five-point cross flashing open, hard faceted Reishi shards flying on |
| Fullbringer (Bringer strike) | `EMPOWERED_HIT_BRINGER` | green; a hexagonal ring (a second, smaller one turned half a side), a quick Bringer Light skid back along the fist's path |

Files: definitions `ModSource/tools/vfx/vfx_hits.py` (merged by `vfx_defs.py`); the new sprite family `hitmark` (nick, five-point cross, hexagon, Reishi shard; hard edges, no falloff) drawn by `draw_particles.py`; close-up preview `ModSource/tools/vfx/preview_hits.py` writes `ModSource/tools/preview/empowered_hit.png`.

## Pass 5: charges that follow their caster, an effect of its own for every move, the Cero after the anime (2026-12-04)

### Charges (`Vfx.charge`)

`Delayed.charge` now calls `Vfx.charge(level, caster, kind, ticks, scale, color)` (old `Vfx.play` calls still work; protocol "2", the payload carries the caster's entity id + 1 and the wind-up ticks, both 0 for a plain play). On the client `VfxTimeline.playCharge`:

- **Learns the length.** Every charge graph is written over 20 ticks of wind-up with its release beat on tick 20 (`E(..., charge=20)`; Gran Rey Cero 30). The client runs the graph's ticks 0 to `charge` over the move's real wind-up (`rate = charge / ticks`), re-timing particle life, speed, drag, gravity, pull and orbit and mesh lives while stretched, so the release lands on the tick the shot leaves. After the release it runs at normal speed.
- **Follows the caster.** The origin is the caster's charge point every tick: eye + look x 0.9, 0.2 down (`VfxTune.CHARGE_REACH`, `CHARGE_DROP`; in first person 0.3 right and 0.32 down). Everything emitted before the release is carried with the caster (pull and orbit centres turn with it); follow-blades sit on the point. The charge ends at once if the caster dies or is removed.
- **New particle flag `swell`:** the size is picked by wind-up progress at emission, so a shape re-emitted every few ticks grows on the point and turns with the look.
- **Beats in every family:** gather (things drawn in), swell (the family's shape grows on the point), tighten (two or three thin hard rings close), stillness (two ticks, one glint), release (white impact frame, a recoil ring thrown forward, sparks along the look, a touch of shake on the caster).

| Kind | Used by | Look |
| --- | --- | --- |
| `CERO_CHARGE` (rebuilt) | Hollow Cero, masked Cero, mob Ceros | crimson sphere with a white-pink core, a flat planet ring, a thin vertical spike, red streaks drawn in, the air darkening to deep red |
| `GETSUGA_CHARGE` | Tensa Zangetsu's black Getsuga | a black crescent with a red edge growing on the blade, black Reiatsu licking off it |
| `ICE_CHARGE` | Ryusenka, Sennen Hyoro | flakes drift in, six crystal shards stand round the point and close, cracked outward at the release |
| `FIRE_CHARGE` | Tenchi Kaijin | flame tongues sucked in, embers spiral, the core goes orange to white |
| `REISHI_CHARGE` | Licht Regen, Sankt Zwinger | straight blue-white lines converge, a five-point cross swells and turns |
| `BRINGER_CHARGE` | Bringer (completed), El Directo, La Muerte | a green hexagon with a black edge swells on the fist |
| `KIDO_CHARGE` | Sokatsui | a ring drawn round the palm in one stroke, a kanji-free sigil (two rings, six-point star) inside it |
| `RAIKOBEN_CHARGE` | Jakuho Raikoben | three gold reticles along the line of fire narrowing on it |
| `HIKOTSU_TAIHO_CHARGE`, `GRAN_REY_CERO_CHARGE` | (kept) | now stretched and carried like the rest |

### Moves with their own effect (pass 5)

| Kind | Position / direction / scale (as Combat plays it) | Look |
| --- | --- | --- |
| `KIDO_BYAKURAI` | eye / to the end (length = reach) / 1 | a white lightning line with a hard core, jagged forks |
| `SOKATSUI_WAVE` | feet / flat look / 1 | a wall of blue fire rolling out along the ground |
| `KIDO_ROPE` | eye / to the target's eyes / 1 | a gold rope of light thrown out, a sigil where it lands |
| `KIDO_BIND` | target middle / none / height / 2 | gold bands close round the target over a sigil (Sai, Hainawa, Rikujokoro share it) |
| `SEELE_SLASH` | chest / look / 1 | a thin blue-white Reishi blade cut |
| `QUINCY_CAGE` | target middle / none / height / 2 | five pillars of Reishi on a pentagon, a ring over them |
| `ZWINGER_MARK` | the spot / none / radius / 2.5 | a ring drawn round the spot, a five-point seal, eight thin pillars standing |
| `ZWINGER_PULSE` | 4 above the spot / down / radius / 2.5 | a hard ring flares round the prison, three cuts flash across it, Reishi rains in |
| `HOLLOW_ROAR` | mouth / look / 1 or 1.6 | hard rings of sound stepping out along a cone, dust torn up |
| `CERO_DOBLE_OPEN` | mouth / look / 0.7 | a red spiral opening at the mouth, waiting to swallow a shot |
| `DIRTY_BOOTS` | feet / none / radius / 3 | a green hexagon stamped on the ground, earth kicked up in a ring |
| `EL_DIRECTO` | eye / look (unit) / 1 | a 12-block green beam with hexagon rings along it |
| `FULLBRING_IMPACT` | the hit / travel / 1 | a green hexagon flare with a black edge, a thin ring, sparks |
| `LA_MUERTE` | the spot / none / radius / 2.5 | a green column driven into the ground, hexagons, a brief pixel pulse on screen (r 6) |
| `JUJISHO_CUT` | 2 ahead of the chest / look (reversed for the second) / 0.9 | a crimson-black cross cut, one stroke per call |

Still stand-ins after pass 5: the moves listed under pass 6, which gave each its own kind (none remain).

### The Cero in flight (after the anime)

`CERO_TRAIL` and `GRAN_REY_CERO_TRAIL` (attached by `VfxTrails`, scale = the shot's synced size, so a grown Cero grows its trail): a straight column behind the ball as wide as the ball at the head (ribbon half width 0.5 x size), white-pink core, crimson body, a hard dark outline on both edges, thinning and fading over about 8 blocks (a point lives 4 ticks at 2 blocks a tick); a thin spiral ribbon wound round the first third; thin rings shed along it; sparks off the edges; a dark rim, crimson body and white heart drawn over the ball. Gran Rey Cero: wider, the spiral doubled, the body mottled with near-black blue blots (`VfxTune.GRAN_REY_SWIRL`), a black outline. `CERO_IMPACT` gained stray thin red lines criss-crossing the blast.

### Budgets and files

`CERO_CHARGE`, `ICE_CHARGE`, `FIRE_CHARGE`, `RAIKOBEN_CHARGE` and `HIKOTSU_TAIHO_CHARGE` are Large: at Medium their gather spent the 80 before the release beat, which then never showed. The `hitmark` sprite family has four new frames: 4 Kido sigil, 5 reticle, 6 rod of light, 7 five-point star in a ring. Definitions: `ModSource/tools/vfx/vfx_pass5.py`. Preview sheets (`python ModSource/tools/vfx/preview_pass5.py [charges|moves|trails]`): `Design/sheets/vfx_charges.png`, `vfx_moves_pass5.png`, `vfx_cero_trail.png`.

## Pass 6: no stand-ins left, Shakkaho's own ball, harder impacts, two screen passes (2026-12-04)

### Moves with their own effect (pass 6)

| Kind | Position / direction / scale (as Combat plays it) | Look |
| --- | --- | --- |
| `COUNTER_GUARD` | feet / none / 1 | a steel blade-glint up the sword line, a thin ring settling round the feet for the window |
| `COUNTER_FLASH` | defender's chest / toward the attacker / 1 | a hard glint where the blow is turned, a ring thrown at the attacker, sparks (plus `ZANJUTSU_CUT` at the attacker) |
| `ZANJUTSU_CUT` | chest / look / 1.1 | one heavy steel crescent, white edge, a ring cut in the air, sparks along the swing |
| `SENKA_STRIKE` | start / the step / 1 | an afterimage along the step, two crossed pierce flashes at the foe's back a tick apart |
| `RUSHING_CUT` | start / the dash / 1 | a straight cut in the blade's colour along the dash, rings punched along it (plus `ZANJUTSU_CUT` at the end) |
| `TSURARA_VOLLEY` | feet / flat look / 1 | a narrow fan of icicles and a hard frost arc, three volleys |
| `SENNEN_HYORO_MARK` | the spot / none / radius / 2.5 | a frost ring drawn on the ground, ice stubs round it, mist pulled in |
| `SENNEN_HYORO_CLOSE` | the spot / none / radius / 2 | eight ice pillars shoot up and slam shut under a dome, white flash, shards, frost |
| `SHIRAFUNE_BLADE` | eye / to the end / 1 | a white ice blade extending along the reach, cyan rim, frost flaking, ice at the tip |
| `GOKEI_SPHERE` | the spot / none / radius | a sphere of petals closing on the spot three times, a pink flash at each close |
| `WHIP_SWEEP` | chest / look / reach / 3.5 | the segmented blade in a wide flat red arc, bone segments along it, dust off the end |
| `HIGA_ZEKKO` | 1 above the spot / none / 0.8 | bone segments raining in like fangs, a red ground ring and splinters at each bite |
| `JOKAKU_ENJO` | centre / none / radius / 3 | a standing wall of flame in a ring, renewed every second |
| `TENCHI_KAIJIN_CUT` | chest / to the end / 1.2 | one white-hot cut with a char rim along the whole line, shimmer and ash (plus `FLAME_IMPACT` at the end) |
| `EXTENDING_SWEEP` | eye / to an edge's end / 1 (played at both edges) | a hair of white shot out, a silver sweep turning through the arc |
| `NIGEKI_FIRST` | the target / none / 1 | a white needle, the Homonka crest flashing onto the target and staying |
| `NIGEKI_SECOND` | the target / none / 1 | the crest flashes white a second time, turns black and bursts in a gold ring |
| `SHUNKO_STRIKE` | feet / flat look / 1.2 | force bursting off the back and shoulders, hard ground ring, wind streaks, lightning |
| `SHAKKAHO_TRAIL` | (rides `ProjectileKind.SHAKKAHO`) | red ball, orange-white heart, dark rim, a short hard tail of fire |
| `SHAKKAHO_IMPACT` | where it lands | white frame, red fireball dome with a dark rim, hard ring, embers, glowing scorch |
| `REISHI_IMPACT` | where an arrow hit / its flight | blue-white star, thin ring, Reishi shards (every Heilig Pfeil, so every arrow of Licht Regen) |

Shakkaho has its own projectile now: `ProjectileKind.SHAKKAHO` (same numbers as the Nake shot it borrowed; display item `bleachmod:shakkaho`, texture drawn by `tools/textures/projectiles.py`). `VfxTrails` also plays `FULLBRING_IMPACT` (Bringer blast and blade) and `REISHI_IMPACT` (Heilig Pfeil) when such a projectile goes while touching a block or a living thing; a shot that runs out of range in the air shows nothing.

### Punch for the big impacts

`vfx_pass6.augment` adds to `GETSUGA_IMPACT`, `GETSUGA_BLACK_IMPACT`, `ICE_IMPACT` (dragon, Ryusenka), `HIKOTSU_IMPACT`, `RAIKOBEN_EXPLOSION`, `KAMISHINI_EXTEND` (at the far end), `KYOKUJITSUJIN`, `FULLBRING_IMPACT`, `CERO_IMPACT` and `GRAN_REY_CERO_IMPACT`: a hard thin shock ring facing along the hit and a flat one after it (white leading edge, the move's dark trailing edge), eight shards in the move's material (ice blades, bone segments, black slivers, green hex chips), and where there was none a lingering mark (red embers over the black Getsuga's scar).

### Two screen passes (in `shaders/post/big_moment.fsh`, through `VfxBigMoment`)

- **Flag 16, pressure ripple:** one hard-edged ring running out from the middle of the screen over 0.9 s that bends the picture a hair along the radius and splits red outward, blue inward. On every Bankai release (`REL_*` of a Bankai), `RELEASE_BANKAI`, `RESURRECCION`, `REL_RESURRECCION`, `RESURRECCION_FORM` and `REL_VOLLSTANDIG`.
- **Flag 32, inverted frame:** the scene's colours inverted (85 %) for the first 0.06 s of `GETSUGA_BLACK_IMPACT` and `GRAN_REY_CERO_IMPACT`. Never white.
- Both are off under reduced motion and when screen effects are off (the pass's `Params.w`), and the whole pass is skipped under Iris or Oculus. Not compiled offline; written as small as possible.

Preview sheets (`python ModSource/tools/vfx/preview_pass6.py [moves|swords|impacts]`): `Design/sheets/vfx_moves_pass6.png`, `vfx_swords_pass6.png`, `vfx_impacts_pass6.png`. Budgets: `REISHI_CHARGE` and `BRINGER_CHARGE` are now Large and `CERO_DOBLE_OPEN` Medium (they reached their old caps).

## Pass 7: the weather a Bankai brings (2026-12-04)

The owner asked for aura effects for the Bankai that need them: "petals floating around you in a wide range", but not a circle around the player. Each such Bankai now has an **ambient field**, played in addition to the body aura (`AURA`, or `ZANKA_HEAT` for Ryujin Jakka) while that Bankai is out. It reads as weather the Bankai brings with it, not as an emblem on the player. Client only (`client/vfx/VfxAmbient.java`, driven by `VfxWatch` from the synced `release` and the held sword's `bleachmod:spirit` component); no packet and no `VfxKind` (the fields are graph variants run under `AURA`).

| Bankai | Field (`vfx_pass7.py`) | Look |
| --- | --- | --- |
| Senbonzakura Kageyoshi | `AMBIENT_KAGEYOSHI` | the showcase: tumbling pink petals in loose drifting swarms over about 10 blocks, fast white-edged blade-petals streaming in tight ribbons through the outer field, darker magenta petals for depth, a few loitering close, white glints flashing on edges |
| Daiguren Hyorinmaru | `AMBIENT_DAIGUREN` | snow and small ice crystals falling and swirling over about 9 blocks, a pale mist creeping over the ground in patches, now and then a larger crystal turning and glinting |
| Hakka no Togame | `AMBIENT_HAKKA` | white frost haze rolling outward along the ground and pulled into long uneven tongues downwind, haze lying flat where it settled, fine quiet snow; lower, whiter and mistier than Hyorinmaru, no crystals |
| Zanka no Tachi | `AMBIENT_ZANKA` | no flame: embers and grey ash lifting off the ground over a wide area, the air shimmering, red smouldering patches with char marks and threads of smoke near the wielder |
| Tensa Zangetsu | `AMBIENT_TENSA` | tighter: ragged black Reiatsu wisps with crimson edges torn upward and streaming back (against the facing) off the wielder, black flecks and a few red sparks rising from the ground within about 3 blocks |
| Hihio Zabimaru | none | the Bankai is the bone snake itself; weather around the wielder adds nothing |
| Kamishini no Yari | none | an instant extending blade with no presence in the air |
| Benihime Aratame | none | its look is what it remakes and the figure behind the wielder, not the air around them |
| Jakuho Raikoben | none | a launcher; anything in the air would cheapen the one explosion |

### The field emitter (`VfxGraph.FIELD`, `client/vfx/VfxField.java`)

`shape=("field", spread, radius)`: five cluster centres wander on slow Lissajous paths around an **anchor that chases the wielder with a lag** (`FIELD_LAG` 0.06 a tick, about a second; it jumps beyond `FIELD_SNAP` 16 blocks). Each cluster swells and fades on its own beat (weights 1 / 0.75 / 0.55 / 0.4 / 0.3, spreads x1.2 / 0.8 / 1.0 / 0.6 / 0.9); 12 % of samples (`FIELD_LOOSE`) scatter loose over the field. The centres shift upwind (`FIELD_SKEW` -0.25 of the radius at full gust) and every sample is pulled downwind by `l = (min, max)` blocks, so the drift carries the field across the wielder and stretches it into streams. `h` is the height; with `ground` every particle sits on the ground under its own spot (none where there is no ground). Radial speed `v` is outward from the wielder, `vf` along the facing. Particles live in the world (never `follow`), so a running wielder leaves the field behind and it re-forms round them as the anchor catches up. Nothing is spawned on a ring.

**Shared wind:** one gusting vector for the whole client (`VfxField.wind`: heading `WIND_BASE` turning slowly by two sines, gust 0.1 to 1, a lift of `WIND_LIFT` in gusts). A layer's `wind` weight pushes its particles by it each tick (`BleachParticle.wind`), so a whole field drifts and turns together.

**First person:** nothing is spawned within `FIELD_CLEAR_FP` 1.8 blocks (horizontally) of the wielder, the close layers are `noFirst`, and the own field runs at `AMBIENT_FP_DENSITY` 0.6.

### Budget, start and stop (numbers in `VfxTune`)

| Number | Value |
| --- | --- |
| `BUDGET_AMBIENT` (spawns per second per field at full density) | 140 (Kageyoshi uses 108, Daiguren 56, Hakka 40, Zanka 76, Tensa 88) |
| Live particles per field, near, steady | about 240 Kageyoshi, 170 Daiguren, 135 Hakka, 180 Zanka, 115 Tensa (previewer peaks) |
| `AMBIENT_MAX_SOURCES` (fields running at once, the nearest) | 6 |
| `AMBIENT_SHARE` (fields at full density together; with more, each gets SHARE / count) | 2 |
| Distance | full to `AMBIENT_FULL_DISTANCE` 12 blocks, linearly down to `AMBIENT_FAR_DENSITY` 0.3 at the cull distance (48); secondary layers off beyond 24 |
| Reduced motion | x `AMBIENT_REDUCED_DENSITY` 0.6, and the fast streams (`reduced` layers) are dropped |
| Particle setting | All / Decreased / Minimal as everywhere (Minimal also drops secondary layers) |
| Option `bankaiWeather` (client config) | 0 off, 1 light (half), 2 full |
| Start / stop | starts `AMBIENT_DELAY` 24 ticks after the release (the burst reads first), fades in over `AMBIENT_FADE_IN` 22 ticks, thins over `AMBIENT_FADE_OUT` 20 when the form drops; what is in the air lives out its life where it is |

Worst case with many wielders in view: the crowd share keeps the summed density at about 2 fields, so about 280 spawns a second and 500 to 700 live particles in all, against the 2399 global cap.

Files: definitions `ModSource/tools/vfx/vfx_pass7.py` (merged by `vfx_defs.py` as variants); the emitter and wind in `VfxField.java`, mirrored in `preview_vfx.py` (`field_sample`, `wind_at`). Preview: `python ModSource/tools/vfx/preview_pass7.py` writes `Design/sheets/vfx_bankai_auras.png` (side views over time, two top-down views on a 1-block grid with the wielder and the anchor marked, the wielder's first-person view, and Senbonzakura with the wielder sprinting).

## Pass 8: an attack effect for every mob, and one Cero in every colour (2026-12-04)

The 41 kinds of `Design/MobAttacks.md` section 5 are appended to `VfxKind` in that order (append only; the ordinal goes over the wire). Every kind takes its colour from the call (`$c` and its shades); **direction length = reach** for attacks that run "along" something, and **scale 1 = a person-sized mob**. Dashes take position = the start at the body's middle. Ground kinds snap to the ground themselves. No sound layers: mobs play `CreatureSounds` (MobAttacks says no new sounds). Definitions: `ModSource/tools/vfx/vfx_pass8.py`; previews: `python ModSource/tools/vfx/preview_pass8.py` writes `Design/sheets/vfx_mob_attacks_1.png` (regular mobs), `_2.png` (Vasto Lordes and captains), `_3.png` (Espada and Privaron) and `vfx_mob_cero.png`.

### Wiring: `Vfx.play(level, pos, kind, direction, scale, color)`

| Kind | Position | Direction | Duration |
| --- | --- | --- | --- |
| `MOB_CLEAVER_SHOCK` | slam point | flat, length = reach (laid flat) | 20 t (1 s) |
| `MOB_LEG_STAB_RING` | landing point | - | 16 t |
| `MOB_ACID_SPLASH` | where it lands | - | 80 t (4 s) |
| `MOB_SCREECH_RING` | the mouth | - | 20 t |
| `MOB_HAIR_TENDRIL` | the head | to the target, length = reach | 22 t |
| `MOB_STOMP_QUAKE` | the foot | - (scale = radius / 6) | 32 t |
| `MOB_TONGUE_SPEAR` | the mouth | to the target, length = reach | 16 t |
| `MOB_ABYSS_BREATH` | the eye | the cone, length = reach | 32 t |
| `MOB_SAND_HAND` | the target's feet | toward the caster | 36 t |
| `MOB_PANTHER_STREAK` | start, body middle | the spring, length = reach | 16 t |
| `MOB_LONG_RAKE` | the shoulder | facing | 16 t |
| `MOB_CHARGE_DUST` | the feet | the run (play every 2 ticks while charging) | 12 t |
| `MOB_HORN_IMPACT` | the hit | the run | 12 t |
| `MOB_KICK_BURST` | the hit | the kick | 12 t |
| `MOB_COIL_BIND` | target's middle | - | 40 t (2 s) |
| `MOB_AXE_SLAM` | where the axes land | facing | 28 t |
| `BOSS_OLA_AZUL` | start | flat, length = reach | 22 t |
| `BOSS_CASCADA` | target spot | - | 44 t; tell from 0, hit at **24** |
| `BOSS_RESPIRA` | the mouth | the cone, length = reach | 40 t |
| `BOSS_SENESCENCIA` | centre | - (scale = radius / 8) | 100 t (5 s) |
| `BOSS_WING_DIVE` | start | the dive, length = reach | 16 t |
| `BOSS_BLADE_RUSH` | start, body middle | the dash, length = reach | 16 t |
| `BOSS_BLADE_SWEEP` | chest | facing | 14 t |
| `BOSS_SONIDO_CUT` | target's chest | the cut | 12 t |
| `BOSS_BLADE_THROW` | the hand | the throw, length = reach (goes out and back) | 18 t |
| `BOSS_BYAKURAI` | fingertip | to the end, length = reach | 12 t |
| `BOSS_SENNEN_HYORO` | target spot | - | 50 t; tell from 0, crush at **24** |
| `BOSS_KENDO_CLEAVE` | blade on the ground | flat, length = reach | 26 t |
| `BOSS_REIATSU_FLARE` | the feet | - (scale 1 = 7 blocks) | 36 t |
| `BOSS_FLAME_PILLAR` | a circle's centre (one call per circle) | - | 48 t; tell from 0, pillar at **24** |
| `BOSS_DESGARRON` | the claws | the swipe, length = reach | 16 t |
| `BOSS_CHAIN_AXE` | the hand | the throw, length = reach (out and back) | 16 t |
| `BOSS_LANZA` | where it lands | - | 40 t |
| `BOSS_WOLF` | the wolf | its run (play every 4 ticks) | 6 t |
| `BOSS_WOLF_BURST` | the wolf | - | 20 t |
| `BOSS_CYCLONE` | the cyclone's foot | - (play every 20 ticks) | 22 t |
| `BOSS_SPIN_KICK` | start, body middle | through the target, length = reach | 16 t |
| `BOSS_DISC` | the disc | its flight (play every 2 ticks) | 4 t |
| `BOSS_FEATHER_FAN` | chest | the throw | 18 t |
| `BOSS_PUNCH_FLURRY` | target's chest | the punches | 22 t |
| `BOSS_DRAGON_FIST` | the fist | the punch, length = reach | 24 t |

Budgets: the repeated kinds are cheap per call (`BOSS_WOLF` 4 particles, `BOSS_DISC` 2, `MOB_CHARGE_DUST` 5, `BOSS_CYCLONE` peak 8); the largest single call is `BOSS_SENESCENCIA` (165 spawned over 5 s) and `BOSS_REIATSU_FLARE` (128). Previewer peaks are printed on each sheet row.

### New graph features

| Feature | Meaning |
| --- | --- |
| Effect `travel=(from, out, back)` | the effect's origin runs exactly the reach (direction length) from tick `from` to `out`, and back by `back` if set; meshes interpolate along it |
| Effect `flat=True` | the direction is laid flat (y = 0), its length kept |
| P / M `turn` | degrees about world up, toward the side axis (fans, the Senescencia hand) |
| M `end=True` | the mesh sits at the far end of the reach |
| LINE window | both `l` negative: particles fill only from -l0 to -l1 of the reach |
| Deep colours | a colour whose brightest channel is under 72 is dark: core black, edge = the hue brightened to 230 (`0x0E3A1E` reads as black with a green edge), beside the old rule (r+g+b < 90: crimson edge) |
| Sprite `MOBMARK` (8 frames) | 0 wolf head, 1 clawed hand, 2 fist, 3 ring blade, 4 feather blade, 5 double crescent axe, 6 barbed spear tip, 7 bat wing; drawn by `draw_particles.py`, hard-edged |

### One Cero for every mob

`Projectiles.ceroCharge` plays `CERO_CHARGE` in place over the caller's ticks; `shootCero` / `shootGranReyCero` fire the ordinary `BleachProjectile` with a synced **tint** (0 or -1 = the kind's own colour; the player's red normalises to -1). The trail (`VfxTrails`), the impact and the crater debris and dust take the tint, so a mob's Cero is the player's Cero in another colour: same orb, flash, beam trail and impact. A tinted Cero-family shot hides its red item sprite (`BleachProjectile.shouldRender`) and the trail's drawn ball shows instead. `Hollow.cero()` goes through `shootCero` with the player's red, so the player's Cero is unchanged.

## Pass 9: attacks that change the picture, like the Orbital Railgun's strike (2026-12-04)

The owner: "can we have the attacks also affect the shaders like the orbital laser railgun thing ... and the other attacks in general", then "player attacks from the Bleach part", then "a hybrid VFX approach: keep what you have now but enhance the shader effects". So every effect keeps every particle and mesh layer of passes 1 to 8; pass 9 only **appends** shader layers, timed to each move's peak (`tools/vfx/vfx_pass9.py`, `augment(EFFECTS)` at the end of `vfx_defs.py`). Nothing in `entity/` or `combat/` server code changed for it; the effect packets stay gated, so only players who perceive the source see any of it.

### Two tiers

| Tier | What it is | Where |
| --- | --- | --- |
| **A**, rare | One big-moment slot per move at its peak (`M("big", ...)`), the railgun look: the scene dims toward the border and **drains of colour away from the strike** (flag `desat` 64), a **hard white-hot core** down a pillar or crescent with a stronger coloured bloom round the shape (`core` 256), a **refraction shock ring** that runs out from the source's place on the screen and bends the picture, sized by distance to match the terrain rings (`shock` 128), the shock rings over the terrain (`rings` 8), a short **flash** of the rim colour (`flash` 1024, 0.32 at most, 0.1 under reduced motion), then an **afterglow**: the surfaces round the source lit in the rim colour, fading slowly (`glow` 512). Releases add the pass-6 pressure ripple (`ripple` 16); the black Getsuga and Gran Rey Cero keep the inverted frame (`invert` 32). | `VfxBigMoment` + `shaders/post/big_moment.fsh` (4 slots, unchanged; the UBO gained one vec4 array: each source's screen position and distance) |
| **B**, common | An **attack light** (`M("light", ...)`): the world near the attack lit in its colour (a tinted call, such as a mob's Cero, in its tint; black energy in its edge colour), **shaped**: `point` (rides a projectile with `follow` and lights the ground under it as it flies; held at full while a held trail runs), `cone` along the heading with a hard edge at its half-angle (`span`), `ring` running out over the ground for area moves, `line` along the reach (beams, thrusts, cuts). A squared ramp over `grow` ticks (a charge builds over its wind-up; charges are stretched like the rest of the graph) and a squared, crisp fade over `life`. The falloff is crisp: a short hard edge at the radius and a few soft steps inside, never a smeared glow; a small hard-cored `halo` marks a charge at the hand. | `client/vfx/VfxLight.java` + `shaders/post/attack_light.fsh` |
| (rest) | particles and at most a small shake, as before | |

A tier-A layer that finds no free slot (or runs with big moments off) still gives its afterglow as a tier-B point light, so the ground lights up either way. Tier A stays rare: one slot per move, only on Bankai / Resurreccion / Vollstandig-level releases and each role's biggest moves (long cooldowns), so two players fighting do not fill the 4 slots; a fifth simply plays its particles and its light.

### Wiring and budget

- `VfxLight`: a pool of 32 lights (`POOL`); each frame the 8 that matter most to the camera (`SLOTS`: nearest edge, larger and brighter first) go to **one** full-screen pass for all of them, in `RenderLevelStageEvent.AfterLevel` before the big-moment pass, wired exactly like `VfxBowLight` (main colour copied to its own target, main depth sampled, a `MappableRingBuffer` uniform block written every frame, `registerOptionalPipeline`). No live light: no copy and no pass. A full pool gives the weakest light's place to the new one. Lights past the cull distance + 16 are not drawn.
- Layer keys (`gen_vfx.py`): `light` with `fx` = point / cone / ring / line, `r=(0, radius)`, `alpha` = power, `grow`, `life`, `halo`, `span` (cone half-angle, degrees), `len` (line length; default the reach), `follow`, `once`, `at`, `end`; `min` = the smallest effect scale the layer plays at (also on `big`). The radius grows with the effect's scale up to `VfxTune.LIGHT_SCALE_MAX` 2.5 times.
- Kept in `VfxBigMoment.start` (they need the call's colour or scale): `RELEASE_BANKAI`, `RESURRECCION` (railgun flags added), **Cero Oscuras** (now edged in its own green) and **any Cero impact of scale >= `VfxTune.BIG_CERO_SCALE` 1.9** in its own colour (a Gillian's, the stage-4 Hollow's 1.95), `HAKKA_NO_TOGAME`, `KYOKUJITSUJIN`, `RESURRECCION_FORM` (ripple). The Bankai releases' ripple, the inverted frames and Raikoben's sphere moved into the data at the peak (Raikoben had two slots before, now one).
- Options (`config/bleachmod-vfx-client.toml`): `bigMoments` (tier A, as before) and the new **`attackLights`** (tier B, default on; lang `bleachmod.configuration.attackLights`). Both are skipped under Iris or Oculus and turn themselves off for the session if their pipeline fails. **Reduced motion:** lights at 0.55 brightness (`VfxTune.LIGHT_REDUCED`) and half halo; tier A keeps the desaturation, afterglow, core and terrain rings, drops the shock ring, border dimming, white-out, colour split and ripple, and the flash falls to 0.1. `/bleachvfx stats` prints the live lights.

### Every player move and its tier

Keys: Z release, V special, B step, N the fourth key; "Sneak" = with sneak. A = big moment (and its afterglow light), B = attack light, b = a small quick light (light moves, so a fight does not flicker).

| Role | Move (key, stage) | Effect kinds | Tier |
| --- | --- | --- | --- |
| all | Empowered Hit (strike stance) | `EMPOWERED_HIT` | b (2.5 blocks, 4 ticks) |
| Soul Reaper | Shunpo (B) | `SHUNPO` | b |
| Soul Reaper | Counter Stance (Z while sealed) / its counter | `COUNTER_GUARD` / `COUNTER_FLASH` + `ZANJUTSU_CUT` | b / B |
| Soul Reaper | Zanjutsu Cut (V sealed), Senka (Sneak V sealed) | `ZANJUTSU_CUT`, `SENKA_STRIKE` | B |
| Soul Reaper | Kido (N): Byakurai, Sai, Shakkaho, Hainawa, Sokatsui, Rikujokoro | `KIDO_BYAKURAI` (line), `KIDO_BIND`, `SHAKKAHO_TRAIL` (rides the ball) + `SHAKKAHO_IMPACT`, `KIDO_ROPE` (line), `KIDO_CHARGE` (ramp) + `SOKATSUI_WAVE` (cone) | B |
| Soul Reaper | Shikai release (Z), each sword | `REL_ZANGETSU`, `REL_SENBONZAKURA`, `REL_HYORINMARU`, `REL_SHIRAYUKI` (ring), `REL_ZABIMARU`, `REL_RYUJIN_JAKKA`, `REL_SHINSO`, `REL_BENIHIME`, `REL_SUZUMEBACHI`, `RELEASE_SHIKAI` | B (10 blocks at the peak) |
| Soul Reaper | Bankai release (Z), each sword | `REL_TENSA_ZANGETSU` (sphere), `REL_KAGEYOSHI`, `REL_DAIGUREN`, `REL_HIHIO_ZABIMARU`, `REL_ZANKA`, `REL_JAKUHO_RAIKOBEN` (pillars), `REL_HAKKA`, `REL_BENIHIME_ARATAME` (spheres), `REL_KAMISHINI` (no body + a 48-block line light), `RELEASE_BANKAI` | **A** (ripple folded in) |
| Soul Reaper | Hollow mask on / broken (Sneak Z) | `MASK_ON`, `MASK_BREAK` | B |
| Soul Reaper | the mask's Cero (V masked) | `CERO_CHARGE` (ramp, halo), `CERO_TRAIL` (rides), `CERO_IMPACT` | B |
| Soul Reaper | Shunko Strike (V with the wraps; Suzumebachi Bankai Sneak V) | `SHUNKO_STRIKE` (ring), `SHUNKO_BURST` | B |
| Zangetsu | Getsuga Tensho (Shikai V), Rushing Cut (Sneak V) | `GETSUGA_TRAIL` (rides), `GETSUGA_IMPACT`; `RUSHING_CUT` (line) + `ZANJUTSU_CUT` | B |
| Zangetsu | black Getsuga (Bankai V), Getsuga Jujisho (Sneak V) | `GETSUGA_CHARGE` (ramp), `GETSUGA_BLACK_TRAIL` (rides), `GETSUGA_BLACK_IMPACT`; `JUJISHO_CUT` x2 | **A** (impact, inverted frame kept); B (charge, trail, Jujisho) |
| Hyorinmaru | Hyoten Hyakkaso dragon (Shikai V), Guncho Tsurara (Sneak V) | `ICE_DRAGON_TRAIL` (rides), `ICE_IMPACT`; `TSURARA_VOLLEY` (cone) | B |
| Hyorinmaru | Ryusenka (Bankai V), Sennen Hyoro (Sneak V) | `ICE_CHARGE`, `RYUSENKA_TRAIL`, `ICE_IMPACT`; `SENNEN_HYORO_MARK` (ring) + `SENNEN_HYORO_CLOSE` | B; **A** (Sennen Hyoro's close: pillar, white-out) |
| Sode no Shirayuki | Tsukishiro, Hakuren (Shikai) | `TSUKISHIRO` (ring + point), `HAKUREN` (cone) | B |
| Sode no Shirayuki | Hakka no Togame (Bankai V), Shirafune (Sneak V) | `HAKKA_NO_TOGAME`; `SHIRAFUNE_BLADE` (line) | **A** (in code); B |
| Senbonzakura | Scatter (Shikai V), Gokei (Sneak V) | `PETAL_CONE` (cone); `GOKEI_SPHERE` (three closes) | B |
| Senbonzakura | Kageyoshi storm (Bankai V), Senkei (Sneak V) | `PETAL_STORM`; `SENKEI_CAST` (ring) | **A** (storm start, no body); B |
| Zabimaru | Howl (Shikai V), Whip Sweep (Sneak V) | `ZABIMARU_LASH` (line); `WHIP_SWEEP` | B |
| Zabimaru | Hikotsu Taiho (Bankai V), Higa Zekko (Sneak V) | `HIKOTSU_TAIHO_CHARGE` (ramp), `HIKOTSU_TRAIL` (rides), `HIKOTSU_IMPACT`; `HIGA_ZEKKO` | **A** (impact); B |
| Ryujin Jakka | Flame wave (Shikai V), Jokaku Enjo (Sneak V) | `FLAME_WAVE_TRAIL` (rides), `FLAME_IMPACT`; `JOKAKU_ENJO` (ring) | B |
| Ryujin Jakka | Kyokujitsujin (Bankai V), Tenchi Kaijin (Sneak V) | `KYOKUJITSUJIN`; `FIRE_CHARGE` + `TENCHI_KAIJIN_CUT` (line + end) + `FLAME_IMPACT` | **A** (in code, crescent); B (strong) |
| Shinso | Shoot to Kill (Shikai V), Extending Sweep (Sneak V) | `SHINSO_EXTEND`, `EXTENDING_SWEEP` (lines) | B |
| Shinso | Kamishini no Yari (Bankai V), Buto (Sneak V, three thrusts) | `KAMISHINI_EXTEND` (line) | B (strong; Buto fires three, so not A) |
| Benihime | Nake (Shikai V and Bankai Sneak V), Chikasumi no Tate (Sneak V) | `NAKE_TRAIL` (rides), `NAKE_IMPACT`; `BLOOD_MIST_SHIELD` | B |
| Benihime | Restructure (Bankai V) | `RESTRUCTURE` | **A** (sphere at the second ring) |
| Suzumebachi | Flash Sting (Shikai V), Nigeki Kessatsu (Sneak V) | `FLASH_STING` (line); `NIGEKI_FIRST`, `NIGEKI_SECOND`, `HOMONKA_TRIGGER` | B |
| Suzumebachi | Jakuho Raikoben (Bankai V) | `RAIKOBEN_CHARGE`, `RAIKOBEN_LAUNCH`, `RAIKOBEN_TRAIL` (rides) / `RAIKOBEN_EXPLOSION` | B / **A** |
| Quincy | Heilig Pfeil (Z bow), Pfeil Burst (V stage 1) | the bow's own charge light (`VfxBowLight`); `QUINCY_ARROW_TRAIL` (rides), `REISHI_IMPACT` | b per arrow |
| Quincy | Licht Regen (V stage 2-3) / in Vollstandig (V stage 4, scale 2) | `REISHI_CHARGE` (ramp), `LICHT_REGEN` (cone), every arrow b | B / **A** (`min` scale 1.9: no body, desaturate, shock, flash) |
| Quincy | Seele Schneider shot / Seele Slash (Sneak V) | `QUINCY_ARROW_TRAIL`; `SEELE_SLASH` | b / B |
| Quincy | Hirenkyaku (B), Blut Vene (N) | `HIRENKYAKU`, `BLUT_VENE` | b |
| Quincy | Heizen (Sneak B stage 2), Gritz (Sneak N) | the Ginto vial's `QUINCY_ARROW_TRAIL`; `QUINCY_CAGE` | b / B |
| Quincy | Sankt Zwinger (Sneak B stage 3+) | `ZWINGER_MARK` (ring) / `ZWINGER_PULSE` | B / **A** (pillar) |
| Quincy | release 1 / Vollstandig (Sneak Z stage 4) | `REL_QUINCY` / `REL_VOLLSTANDIG` | B / **A** (existing pillar upgraded) |
| Quincy | Sklaverei (Sneak N in Vollstandig) | `SKLAVEREI` (new kind): threads of blue-white light torn along the ground and off everything near, drawn into the chest; a sigil under the feet, ground rings closing in, a core that swells. One `Vfx.play` in `Quincy.sklaverei`, sent to players who perceive the user | B (ring at the feet + a point at the chest that builds over 2 s; tier B because Vollstandig's release already took the tier-A beat) |
| Fullbringer | Bringer Light (B) | `BRINGER_LIGHT` | b |
| Fullbringer | Bringer Blast / Blade (V stage 1 / 2), Completed blade (V stage 3+) | `BRINGER_BLAST`, `BRINGER_CHARGE` (ramp), `GETSUGA_TRAIL` in green / bone (rides), `FULLBRING_IMPACT` | B |
| Fullbringer | Soul Pull (Sneak V) | the thrown block's `QUINCY_ARROW_TRAIL` (rides) | b |
| Fullbringer | Dirty Boots, El Directo (N), La Muerte (N stage 3+) | `DIRTY_BOOTS` (ring), `BRINGER_CHARGE` + `EL_DIRECTO` (line) + `FULLBRING_IMPACT`; `LA_MUERTE` | B; **A** (sphere) |
| Fullbringer | Clad (Z) / Completed Fullbring (Z stage 3+) | `REL_FULLBRING` / `REL_FULLBRING_COMPLETE` | B / **A** (pillar) |
| Hollow | Lunge (B stages 1-2), Sonido (B stage 3+), Descorrer (Sneak B) | `HOLLOW_LUNGE`, `SONIDO`; the rift's `GARGANTA_OPEN` (played by `world/Rifts`; its existing big moment: portal, dim) | b; A (existing) |
| Hollow | Rend (V stage 1, Sneak V stage 2), Pounce (Sneak N stages 1-2) | `REND`; `HOLLOW_LUNGE` + `REND` | B |
| Hollow | Acid Spit (N stages 1-2), Hollow Roar | the spit's `QUINCY_ARROW_TRAIL` in acid green; `HOLLOW_ROAR` (cone) | b; B |
| Hollow | Cero (V stage 2+), Cero Doble (Sneak N stage 3+) | `CERO_CHARGE`, `CERO_TRAIL`, `CERO_IMPACT`; `CERO_DOBLE_OPEN` | B; **A** at the stage-4 size 1.95 (in code) |
| Hollow | Bala (Sneak V stage 3+ / in Resurreccion), Hierro (N stage 3+) | `BALA_TRAIL`, `BALA_IMPACT`; `HIERRO_ON` | b |
| Hollow | Resurreccion (Sneak Z stage 3+) | `REL_RESURRECCION` (+ `RESURRECCION_FORM` ripple) | **A** (existing pillar upgraded) |
| Hollow | Gran Rey Cero (V in Resurreccion) | `GRAN_REY_CERO_CHARGE` (ramp, halo), `GRAN_REY_CERO_TRAIL` (rides), `GRAN_REY_CERO_IMPACT` | B; **A** (impact, inverted frame kept) |

Mobs and bosses (spec list): tier A on a big Cero (scale >= 1.9: Gillians), Cero Oscuras, Gran Rey Cero, `BOSS_LANZA`, Raikoben, `BOSS_FLAME_PILLAR` (Ennetsu Jigoku: five calls, so four slots and the fifth falls back to its light), `BOSS_CASCADA`, `BOSS_REIATSU_FLARE`, `BOSS_DRAGON_FIST` (Rugir del Dragon), `PETAL_STORM` (Kageyoshi), `BOSS_SENESCENCIA`; tier B on every Cero charge, flight and impact in its tint, the ice dragon, flame waves, `BOSS_OLA_AZUL`, `BOSS_BYAKURAI`, `BOSS_DESGARRON`, `BOSS_WOLF_BURST`, `BOSS_RESPIRA`, `BOSS_SENNEN_HYORO`, `BOSS_KENDO_CLEAVE`. The other `MOB_*` kinds keep their particles.

### Preview

`python ModSource/tools/vfx/preview_pass9.py` writes `Design/sheets/vfx_attack_shaders.png`: 21 rows (7 tier A, the rest tier B, most of them player moves; Hakuren and Dirty Boots before and after the weak-points fix at night, Sklaverei and an Empowered Hit at night), each as particles only, then the same frame with the shaders, then a later frame (afterglow and fade). The scene is ray-cast (blocks at dusk, so every pixel has a world position, normal and depth); the shaders are numpy ports of `attack_light.fsh` and `big_moment.fsh` reading the same layers, envelopes and flags. It is a faithful mock, **not** an in-game capture: the shaders have not been seen in the game yet.

Also in this pass: `vfx_defs.E` no longer shadows its `flat` argument (every effect had been emitted with `.flat()`; now only the three pass-8 kinds that ask for it); a tinted Cero hides its item sprite only while `VfxTrails` actually draws its trail (`BleachProjectile.trailShown`), so a shot beyond the trail's cull distance or past its cap is never invisible; a Cero impact (and its crater dust) is drawn at the larger of its blast's scale and the shot's drawn size, so a giant Gillian's Cero with a small damage blast still lands big (the player's Cero is unchanged: the two are equal for it).

### Weak points fixed (2026-12-04)

- **Faint tier-B lights.** `HAKUREN`'s cone was lost at night: power 1.2 to 2.1, life 16 to 22, a halo at the blade, and a second point light on the ground where the ice lands (6 forward, radius 7.5). `DIRTY_BOOTS`' ring was a thin line: radius 3 to 4.2, power 1 to 1.9, a halo, and the kick's flash at the feet. The other cones were raised a step (`LICHT_REGEN` 1.2 to 1.8 with a halo, `HOLLOW_ROAR` 0.7 to 1.1). Quick moves (Empowered Hit, arrows, steps) are unchanged. The sheet shows both before (`vfx_pass9.BEFORE_LIGHTS`, not generated) and after at night, and after at dusk; the night scene is the same blocks under a cold moon.
- **Dark Ceros.** A dark tint (the Horned Hollow's black-red `0x14080F`, Cero Oscuras' black-green `0x0E3A1E`) now charges and lands as a black body with an edge in its colour, as it already flew. New layer field `tone` (`"dark"` / `"bright"`; `VfxGraph.DARK_ONLY` / `BRIGHT_ONLY`, decided by `VfxGraph.dark`, the same test as `resolve`): `CERO_CHARGE` gets an alpha-blended black orb, a coloured ring for its edge, a ring of crackle and the spike in the edge colour, and a black release frame ringed in colour; `CERO_IMPACT` gets a black frame, a black heart for 8 ticks, a blended dark dome with a coloured rim and a dark inner shell, and `ink` at the screen edges. The layers that lit the middle (the orb's additive colour, the white spike, the white frames, the white inner shell) are `tone="bright"`: a bright Cero is exactly as before. Sheet: `vfx_mob_cero.png` (`preview_pass8.py cero`).
- **Sklaverei** has its own effect (`SKLAVEREI`, above).

## Pass 10: a release and an attack look of its own for every Shikai (2026-12-05)

The owner asked for "the same visual expansion" the Bankai got in pass 9 for the Shikai releases and attacks. Each Shikai release and each main Shikai attack now has its own big-moment shape in `big_moment.fsh` (shapes 17 to 32), from `tools/vfx/vfx_pass10.py`. They are smaller than the Bankai bursts (radius 1 to 2.6 blocks, shorter lives, never `grand`). Shapes that ride their shot (`gRides`, bit 2 of `Extra.w`) follow the projectile; a standing aimed shape tilts with the aim. Offline sheets: `ToTest/shikai_bursts.png`, `ToTest/shikai_attacks.png` (`preview_pass10.py`).

| Kind | Big at tick | Shape | What it is |
|---|---|---|---|
| `REL_ZANGETSU` | 12 | 17 zangetsu r1.1 h7.5, 1.3 s | blue-white Reiatsu column with flickering tongues; the dark cleaver rises at his side |
| `REL_SENBONZAKURA` | 13 | 18 sakura r1.4 h3.4, 1.5 s | the blade comes apart into 3 pink petal streams that spiral up, then scatter |
| `REL_HYORINMARU` | 13 | 19 dragon r1.2 h5.5, 1.5 s | water dragon coils up round him, rears its horned head, freezes from 0.4 s |
| `REL_SHIRAYUKI` | 5 | 20 moon r2.4 h3.0, 1.7 s | moon circle drawn on the ground; a pale wall of light rises at 0.5 s |
| `REL_ZABIMARU` | 12 | 21 fangs r1.0 h2.0, 1.0 s | 8 fanged segments lash out, the tip sweeps round him at chest height |
| `REL_RYUJIN_JAKKA` | 10 | 22 flame r1.0 h6.0, 1.4 s | the blade stands, then bursts into a pillar of flame |
| `REL_SHINSO` | 5 | 23 extend r1.0 len 13, 0.5 s | one flat blade shoots out along his facing and back; a ring off the hilt |
| `REL_BENIHIME` | 12 | 24 net r2.6 hemisphere, 1.4 s | crimson diamond-lattice net thrown up round her |
| `REL_SUZUMEBACHI` | 6 | 25 sting r1.0 h1.1, 0.7 s | striped stinger at the hand; a 4-petal crest flashes open at its point |
| `GETSUGA_TRAIL` / `GETSUGA_IMPACT` | 0 | 26 getsuga | slanted crescent riding the shot; on landing it widens and thins, with an arc and a ground ring |
| `PETAL_CONE` | 0 | 27 petals reach 8.5 | 4 petal streams wound round the aim |
| `ICE_DRAGON_TRAIL` / `ICE_IMPACT` | 0 | 28 ice_dragon, 29 ice_bloom | ice dragon riding the shot; on landing an ice bloom of 7 spikes that cracks at 0.35 s |
| `TSUKISHIRO` | 0 | 20 moon r2.5 h9 | moon circle at the target, a wall of cold light at tick 10 |
| `ZABIMARU_LASH` | 0 | 30 whip, len = reach | segmented whip out along the aim and back |
| `FLAME_WAVE_TRAIL` / `FLAME_IMPACT` | 0 | 31 flame_wave, 22 flame | curved wall of flame riding the shot; a small flame pillar where it lands |
| `SHINSO_EXTEND` | 0 | 23 extend, len = reach | the blade extends to the target and back |
| `NAKE_TRAIL` / `NAKE_IMPACT` | 0 | 32 nake, 24 net sphere | crimson diamond bolt shedding rings; a crimson net bursting into a sphere |
| `FLASH_STING` | end | 25 sting | stinger and crest where the dash ends |

## Pass 11: real 3D ice for Hyorinmaru (2026-12-05)

The owner asked for "actual 3d blocks of ice". `client/vfx/VfxIce.java` draws translucent box and prism meshes with the vanilla ice, packed ice and blue ice sprites (entity-translucent on the block atlas), shaded per face, block light at least 8, with a glint pass (a highlight streak toward a sky light and a cyan rim on faces seen edge-on). Fixed pools (320 pieces, 8 dragons, 8 wing pairs), aged on the client tick, held during hit-stop. Triggered from `VfxTimeline.play`, the payload handler and `VfxClient.preview`; the same kind at the same spot plays once per tick. Tuning: the `ICE_*` constants in `VfxTune`. Debug: `/bleachvfx ice <dragon|lance|shards|pillars|mark|spires|coil|wings|tsurara|encase|eruption|all>`.

| Trigger | 3D ice |
|---|---|
| ice dragon projectile (`bleachmod:spirit_projectile` showing `ice_dragon`) | 22 tumbling ice blocks along its path with a serpent sway and crystal spines, a head built of blocks (skull, snout, opening jaw, horns, barbels, crest); breaks into cube shards when the shot ends |
| Ryusenka projectile | spinning crystal lance with 4 fins and 8 trailing blocks; an 8-petal ice flower where it lands, shattering after 26 ticks |
| `ICE_IMPACT` | 14 cubes and splinters that fall, bounce and fade (skipped where a dragon just broke) |
| `ICE_SHATTER` | 7 cube shards out of the spirit-ice block's own volume |
| `ICE_ERUPTION` | shards thrown up and 5 crystal stubs (the server's spike blocks are unchanged) |
| `SENNEN_HYORO_MARK` | 10 ice stubs round the ring |
| `SENNEN_HYORO_CLOSE` / `BOSS_SENNEN_HYORO` | 8 hexagonal pillars slam out of the ground, lean in until their points meet over the target, hold 34 ticks, shatter |
| `FREEZE_ENCASE` | crystals close round the frozen target, break after 40 ticks |
| `TSURARA_VOLLEY` | 7 icicles fly in a fan and shatter on the first block or at the end of their range |
| `REL_HYORINMARU` | the block dragon coils up round the wielder and breaks at the top |
| `REL_DAIGUREN` | a ring of 10 spires rising one after another, and the wings |
| `ICE_WINGS`, or holding `daiguren_hyorinmaru` | two fans of 8 flat crystal feathers that unfold and flap, a 5-link swaying ice tail; fold and shatter when put away; hidden in the wielder's own first person |

## Pass 7b: the Bankai weather changes the sky (2026-12-05)

Pass 7 was only a particle field, and it never played for Tensa Zangetsu or for a Bankai sword without the `bleachmod:spirit` component (creative tab, `/give`, `/test`): `VfxWatch.spirit()` now falls back to the item id, as the server's `ZanpakutoItem.spiritOf` does. The weather now also changes the sky, clouds and fog and brings real precipitation (`client/vfx/VfxWeather.java`): sky and cloud colour through `ExtractLevelRenderStateEvent` (overworld skies, scaled by daylight), fog colour through `ViewportEvent.ComputeFogColor` (open air only), fog distance through `ViewportEvent.RenderFog` (atmospheric fog only, only ever closer), and vanilla snow columns added to the extracted weather state, in any biome. Strength = the field's eased fade x distance to the wielder (full to 16, none at 48) x `bankaiWeather` (1 = half). The wielder in first person gets their own fog at 0.55 strength, never ending nearer than 44 blocks. Each field also runs denser, plus a wider copy within 24 blocks (not Tensa). Debug: `/bleachvfx weather <daiguren|hakka|kageyoshi|zanka|tensa|off> [seconds]`; screenshot script line `weather NAME`.

| Bankai | Sky / clouds | Fog (colour, start to end at full) | Precipitation | Field |
|---|---|---|---|---|
| Daiguren Hyorinmaru | grey `0x8A949F` (85 %), sun, moon and stars 90 % hidden, clouds grey | cold blue-white `0xB4C8DC`, 2 to 36 | vanilla snow within 12 blocks of the wielder, thinning to none at 20; rain there turns to snow | x1.7, wider copy x1.9 |
| Hakka no Togame | pale `0xDDE5EC` (80 %), clouds white | white `0xEEF3F8`, 0 to 18 | fine still snow (45 % of columns, 0.3x fall speed) | x1.8, wider copy x1.8 |
| Senbonzakura Kageyoshi | slight pink `0xF2B4C8` (22 %) | pink haze `0xF0C2D2`, 20 to 110 | none | x1.6, wider copy x1.75 |
| Zanka no Tachi | orange `0xE08646` (55 %) | dry orange haze `0xD48A52`, 8 to 64 | rain and snow stop within 12 blocks | x1.5, wider copy x1.7 |
| Tensa Zangetsu | dark red-black `0x2C080B` (85 %), 80 % hidden | dark `0x180507`, 2 to 30 | none | x1.4, no wider copy |

Not done yet: Hyoten Hyakkaso's ring-shaped hole in the clouds; a real heat-shimmer distortion for Zanka. Vanilla draws snow columns only within 16 blocks of the camera, so a viewer farther off sees the sky and fog only.

## Pressure aura (2026-12-05)

The owner, with the goggles on: the aura "looks the same as the fullbring_clad vfx just like stacked on each other". Cause: Reikaku and the goggles (`Stances.render`) send a plain `AURA` for every being every 20 ticks, and the client played the Shikai flame aura for each call: a new looping copy every time, unattached, kept 40 ticks (so two or three copies at once, `peakEffects=3`), with every size multiplied by the call's scale (2.6 at rating 80), so the flame tongues (`WISP`, the same sprite and ring-and-curl motion as `FULLBRING_CLAD`) grew huge and piled up.

Now a server `AURA` with no direction (Reikaku, the goggles, the guard shimmer, the awakening) is the **pressure aura** (`client/vfx/VfxPressure.java`); the Shikai/Bankai form aura (`VfxWatch`) and the Kakaku cannon glow (which sends a direction) keep the flame look. A first version (strands of particles in a column with a ground ring) read too sparse; the owner asked for an aura "like in frieren or dbz", so the aura is now one shell.

- **One per being.** The call is attached to the living thing at its position; the next call only keeps it alive (`PRESSURE_KEEP` 45 ticks) and takes its colour. A lighter call for a being that already shows a heavier aura is ignored; a heavier one grows the same shell into the new class. Never two auras on one body. A call with nobody this client can see there draws nothing.
- **The shell.** Camera-facing quads (turned about Y) stood at the being's feet, textured with the flipbook `textures/particle/mesh/aura_shell.png` (`draw_particles.write_aura_sheet`, 3 rows of 8 frames, 32 x 64, hard alpha steps, sampled NEAREST): one plane just behind the body (the shell; Heavy and up also its one-pixel hot rim near-white), one fainter in front of it (mirrored, half a loop on), so the body stands inside the light. Additive (alpha-blended when fancyGlow is off). 2 or 3 quads per being, no particles, no mesh pool used. Not drawn round the camera in the wearer's own first person.
- **Tiers.** The call's scale is read back through Reikaku's size curve into a rating, and the goggles' words pick the class. Numbers in `VfxTune.PRESSURE_*`:

| Class | Sheet row | Height (x body) | Alpha | Flicker | Frame ticks | Under it (`PRESSURE_AURA_n`, `tools/vfx/vfx_pressure.py`) |
| --- | --- | --- | --- | --- | --- | --- |
| Faint | thin outline | 1.3 | 0.45 | 0 | 3 | nothing |
| Present | thin outline | 1.4 | 0.65 | 0.04 | 3 | a mote now and then |
| Heavy | shell + rim | 1.7 | 0.75 | 0.08 | 2 | rising sparks, motes |
| Crushing | shell + rim | 1.9 | 0.88 | 0.14 | 2 | ground ripple, more sparks |
| Overwhelming | shell + rim | 2.1 | 1.0 | 0.2 | 1 | wide ground ripple, dust, sparks |

  The quad is half as wide as tall (square pixels); the whole shell scales with the body (`max(width / 0.6, height / 1.8)`, 0.6 to 3). It fades in over 6 ticks and out over 8.
- **Budget.** The shell is a handful of quads; the graphs under it spend at most about 10 spawns a second (`BUDGET_PRESSURE` 12, the Continuous row). Their steady layers use `n` (a chance per tick), not `rate`.
- **Engine note.** Layers with `rate` share one carry-over per instance (`VfxInstance.take`), so when the rates of an effect add up to a round number every spawn can land on its last layer (a first try of the Crushing column drew only motes). Other effects with several `rate` layers may skew the same way; not changed.
- **Screenshots.** Script line `pressure R R ..` in the `VfxShots` harness stands in for the server's pass at that rating (`pressure_<R>_1..3.png`). Pictures in `ToTest/shots/aura/`: `before_*` the stacked flames, `aura2_before_*` the strand column, `aura2_after_*` the shell.

## The caster's own first-person view (2026-12-05)

The owner's video: firing Gran Rey Cero from Resurrección in first person, a huge pale-red disc with a black and white segmented ring filled the screen for seconds while charging and holding, and the release washed the screen white-red. Cause: the effects were sized for a watcher a few blocks off, and the caster's own camera sits inside them. The held charge rode 0.9 blocks in front of the eyes at full size; the charge's camera-facing rings (`MRING`) and its domes wrapped the camera; the big-moment pass drew the charge vortex and, after firing, the grand beam (shape 16) with its own radius from the eye outward, so the beam was seen end-on as a disc; the trail's helix ribbons were wound round the camera; the white-out, dim and desaturate ran at full strength for the caster. The same held for every charge, shot and release that rides its own caster (Cero, Getsuga, ice and fire charges, Kido, Bala, releases).

Now an effect belongs to the **own view** (`client/vfx/VfxOwnView.java`, flag `VfxInstance.own`) when the camera entity is in first person and the effect follows it, is a projectile it owns, was played with it as the shooter (`VfxTimeline.nextShooter`), or is a server effect at its feet (within `OWN_FEET` 0.6). Third person and other players see exactly what they saw before. Numbers in `VfxTune.OWN_*`:

| Rule | What |
|---|---|
| Charge point | held charges ride `OWN_CHARGE_REACH` 1.7 ahead and `OWN_CHARGE_DOWN` 0.55 below the crosshair (square to the aim), at `OWN_CHARGE_SCALE` 0.5 |
| Particles, ribbons | fade out nearer than `OWN_NEAR_FULL` 2 blocks, gone at `OWN_NEAR_HIDE` 0.5; half size at most `OWN_SIZE_FIT` 0.15 x distance |
| Rings, arcs | facing the camera or in its plane (`OWN_RING_PLANE` 0.6): shrunk to fit `OWN_MESH_FIT` 0.2 x distance, alpha x `OWN_MESH_THIN` 0.6; skipped nearer than `OWN_MESH_SKIP` 1 when they would wrap the camera |
| Domes | skipped while the camera is within `OWN_DOME_CLEAR` 1.2 x radius, else fitted as rings |
| Beams, helixes | skipped while their axis passes within `OWN_BEAM_HALO` 2.4 x half width (helix: radius + `OWN_HELIX_CLEAR` 0.6) of the eye |
| Flying crescents | (Getsuga in flight) hidden nearer than `OWN_BLADE_HIDE` 0.8 x radius, whole from `OWN_BLADE_FULL` 2.2 x radius; cuts round the wielder unchanged |
| Screen tints, flashes | alpha x `OWN_SCREEN_STRENGTH` 0.55, at most `OWN_SCREEN_TICKS` 8 |
| Big moment | vortex radius x `OWN_VORTEX` 0.35; no grand beam; the shot's beam starts at the held orb (the charge point) and runs up into the head on the crosshair, radius x `OWN_BEAM_RADIUS` 0.2, at most `OWN_BEAM_FIT` 0.06 x the head's distance and `OWN_BEAM_TAIL_FIT` 0.08 x its near end's distance, so it reads as the shot leaving under the crosshair toward the aim; in the shader a circle round the crosshair is kept clear (cover x 0.3 at the middle), dim x 0.5, desaturate x 0.6, flash x 0.6, white-out edge x 0.4 |

Harness: `selfhold KIND scale colour fire SHOT shotScale ages..` plays a held charge on the camera player and fires its shot (owned by the player); `ownview both` takes every first-person job twice, `_before` with the own rules off; `time none` skips the world pass. Pictures in `ToTest/shots/granrey_fp/` (`sheet_granrey_cero_getsuga.png`, `sheet_cero_bala_resurreccion.png`).

## Pass 12: Acid Spit, and the weakest player moves (2026-12-05)

The owner found Acid Spit "lack lustre": it flew as the Quincy arrow streak tinted green and had no impact at all (the server sends none). Now it has its own look, drawn hard-edged like the rest:

- **Sprites.** `acid` (7 frames, `draw_particles.acid`): 0 the glossy gob (yellow crown, green body, dark rim, a white glint), 1 a drip, 2 droplets, 3 the splash star, 4 the ragged stain, 5 a bubble ring, 6 the spray. Colours `ACID` (green), `ACID_YELLOW` `0xD8E04A`, `ACID_DEEP` `0x2E4A10`.
- **`ACID_TRAIL`** (SMALL, moving): the gob facing its flight and riding the projectile, a faint glow, a thin slimy ribbon, drips that fall off it, spatter to the sides, a little fume, a point light. Peak 16 particles.
- **`ACID_SPLASH`** (MEDIUM, 4 s, played by the client when the spit lands, `VfxTrails.landed`): a green-white pop, the splash star in the air and flat on the ground, 12 droplets thrown up and raining back, a stain that eats in and dries over 76 ticks with an acid scorch decal under it (90 ticks), bubbles that swell and pop, white flecks, a thin fume; slime squish and a lava hiss. Peak 27 particles.
- **`ACID_MUZZLE`** (SMALL): on the shot's first ticks, a spray flung along the shot, 10 droplets, a small wet ring and a puff at the mouth (the shooter's own, so faded near the camera in first person).

The review (every player-facing kind in the noon harness pass, `ToTest/shots/vfx_pass12/report_before.txt`) found these the weakest, now upgraded within their budgets:

| Kind | Was | Now |
|---|---|---|
| `REND` | three thin arcs, a small mark, 7 particles | broader arcs (w 0.2, 95 degrees, 10 ticks), a big claw rake, glow, 8 sparks, bone chips, dark-red mist, light, a little more shake; 18 particles |
| `BALA_TRAIL` | a thin bolt | thicker ribbon, a white core and a red star riding the shot, sparks shed behind |
| `BALA_IMPACT` | a white point and a tiny star | a bigger star and glow, a shock ring facing the shot, 10 sparks, a red light; still no decal |
| `HIERRO_ON` | a ring and a small plate | a steel band closing at the feet, a bigger chest plate with a ripple ring, a cold light |
| `HIERRO_BLOCK` | one plate, five sparks | a bigger plate with a white pin, a steel ring, nine sparks, a blink of light |
| `QUINCY_ARROW_TRAIL` | a thin streak | a hard white arrowhead riding the arrow, a blue bloom, more motes (also Leech Bomb's trail) |
| `REISHI_IMPACT` | a small star | bigger star, glow, ring, 7 shards, motes, a light |
| `EMPOWERED_HIT` (all roles) | about two thirds of a block | the shared skeleton about four fifths of a block: larger flare and ring, 7 streaks |

Not changed but noted: the sound ids `bleachmod:technique.hierro` and `technique.sonido` are not in `sounds.json` (the harness marks them MISSING). Pictures: `ToTest/shots/vfx_pass12/`.
