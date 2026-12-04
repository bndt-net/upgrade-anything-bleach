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

## Budget

| Effect size | Max particles at once per instance | Max life |
| --- | --- | --- |
| Small (slash, level up, mask break) | 20 | 1 s |
| Medium (Getsuga, Cero, Shunpo, Konso, gates) | 80 | 2 s |
| Large (releases, boss roar) | 200 | 3 s |
| Continuous (aura, open rift) | 12 per second per source | 1.5 s each |

Meshes are pooled: 64 ribbons, 24 beams, 48 rings, 48 arcs, 64 decals (the oldest decal gives way). At most 96 effects run at once, 2400 VFX particles live, and 4 big moments. Effects more than 48 blocks from the camera are skipped; between 24 and 48 blocks, secondary layers are skipped. Honour the game's particle setting (All / Decreased / Minimal).

## How other lanes use it

- Server side: `Vfx.play(level, position, VfxKind, direction, scale)` sends the effect to nearby clients.
- Form changes, auras and mask effects need no call: the client watches each visible player's synced `SoulData`.
- Projectile trails: the client attaches trails to projectile entities by their kind.
