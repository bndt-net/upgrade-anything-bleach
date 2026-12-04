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
