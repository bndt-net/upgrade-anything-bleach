# Mob attacks and the Reiatsu Goggles

Owner's request, 2026-12-04: every true boss has two signature attacks and one regular attack, each with its own
animation and effect; every regular hostile mob has one unique attack with its own animation, different from every
other mob's; a mob's Cero looks exactly like the player's Cero in another colour; and a pair of Reiatsu Goggles shows
anyone the spiritual pressure of players and mobs.

This file is the contract between the lanes that build it. Names in `code font` are exact: the animation names, the
effect kinds and the method names must be spelled the same in the Java code, the animation files and the effect
generator. Numbers (damage, cooldown, range) are the Creature lane's and live in `HollowKind` and `NpcKind`.

## 1. Rules for every attack

- **A tell before the hit.** No signature lands on the tick it starts. The animation and the effect start, the hit
  comes at the hit tick, and a player who moves out in time is not hit. Timing classes:

| Class | Hit at | Animation length | Use |
|---|---|---|---|
| Quick | tick 8 (0.4 s) | 16 ticks (0.8 s) | fast strikes, bites, kicks |
| Heavy | tick 16 (0.8 s) | 28 ticks (1.4 s) | slams, sweeps, thrown weapons |
| Channel | tick 24 (1.2 s) | 40 ticks (2.0 s) | big area moves, beams, summons |
| Motion | the pose holds while the body moves | 20 ticks, last pose held | leaps, charges, dashes, dives |

- **Animation names.** Regular attack `attack.strike`. Ranged shot `attack.cast` (charge pose held until the shot
  leaves). First signature `attack.special`. Second signature `attack.special2` (new; `Anim.A_SPECIAL2`, falls back to
  `attack.special` on a model that lacks it). A regular mob's unique attack is `attack.special`.
- **Every pose is the character's own.** Two mobs never share a signature animation, and no signature is the strike
  animation played again. A released form's model file carries the same names as the sealed one for every attack that
  form can use.
- **Effects.** Every attack plays at least one effect at the hit, in the mob's colour, through
  `Vfx.play(level, pos, kind, direction, scale, color, seenBy)` with `seenBy = p -> SpiritSense.perceives(p, mob)`.
  Unless a row says otherwise: `pos` is where the effect starts, `direction` points along the attack and its length is
  the reach in blocks, `scale` 1 is the size drawn for a person-sized mob.
- **Regular attacks** play `attack.strike` and a tinted `SLASH` (or the fitting existing hit effect) at the target.
- **Bosses choose.** Each signature has its own cooldown. A boss never uses the same signature twice in a row while the
  other is ready.
- **Server decides** every hit; effects and animations only show it.
- **No new sounds** in this pass: reuse the cues in `CreatureSounds`.

## 2. A mob's Cero is the player's Cero

One code path fires every Cero. The charge orb, the muzzle flash, the beam trail, the spiral, the impact and the
crater dust are the ones the Hollow player's Cero uses, drawn in the colour passed in.

Added to `combat/Projectiles` (Effects lane does this first, before anything else):

```java
/** The charge-up of the player's Cero at `at`, for `ticks`, in `rgb`. Call once when the charge starts. */
public static void ceroCharge(ServerLevel level, LivingEntity shooter, Vec3 at, Vec3 direction, int ticks, int rgb,
                              float size, Predicate<ServerPlayer> seenBy)
/** Fires a Cero that looks like the player's in `rgb`. size 1 = the player's stage-1 Cero. */
public static @Nullable BleachProjectile shootCero(LivingEntity shooter, Vec3 from, Vec3 direction, float damage,
                                                    int rgb, float size)
/** The same for a Gran Rey Cero. */
public static @Nullable BleachProjectile shootGranReyCero(LivingEntity shooter, Vec3 from, Vec3 direction,
                                                           float damage, int rgb, float size)
```

Cero colours:

| Who | Colour | Size |
|---|---|---|
| Gillian, Menos Forest Gillian, Evolving Gillian | red `0xE0162B` | by body (`HollowMoves.ceroScale`), up to 4 |
| Apacci (Adjuchas) | red `0xE0162B`, from between the antlers | 0.8 |
| Harribel (Vasto Lorde) | yellow `0xF2D23A` | 1.2 |
| Ulquiorra (Vasto Lorde and Espada) | green `0x3CFF6A`, from the fingertip | 1.2 |
| Ulquiorra, Cero Oscuras (released) | black with a green edge `0x0E3A1E` | 1.8 |
| White | crimson `0xC0102A`, from between the horns | 1.4 |
| Horned Hollow | black-red `0x14080F`, from between the horns | 2.0 |
| Grimmjow, Gran Rey Cero | blue `0x3FA9FF` | 1.6 |
| Nnoitra | gold `0xE8C547`, from the tongue | 1.3 |
| Starrk | pale blue `0x7FB8FF` | 1.0; Metralleta shots 0.5 |
| Dordoni (released) | pale green `0x9FE09F` | 1.0 |

## 3. Regular hostile mobs: one unique attack each

| Mob | Attack | Timing | What happens | Effect |
|---|---|---|---|---|
| `fishbone_d` | Skull Cleaver | Heavy | Rears up, both long arms overhead, slams: a shock runs 4 blocks straight ahead and throws up whoever stands on it | `MOB_CLEAVER_SHOCK` |
| `hexapodus` | Skitter Leap | Motion | Legs coil, high arc at the target; on landing the six legs stab everything within 2 blocks | `MOB_LEG_STAB_RING` at the landing point |
| `acidwire` | Acid Spray | Quick | Neck rears and spits an arcing glob; where it lands a bubbling pool poisons for 4 s | `MOB_ACID_SPLASH` (lasts 4 s) |
| `shrieker` | Detonating Screech | Heavy | Lobs three leeches in a spread, then screeches: every leech near it bursts at once | `MOB_SCREECH_RING` on the Shrieker |
| `grand_fisher` | Hair Lash | Heavy | Hair shoots out up to 12 blocks, wraps the target and drags it in | `MOB_HAIR_TENDRIL` from the head to the target |
| `gillian` | Cero | Channel | Mask opens, a red Cero gathers at the mouth and fires (section 2). Its only move besides the stomp of its walk | the Cero |
| `forest_gillian` | Quake Stomp | Heavy | One foot raised high and driven down: a ring of cracks 6 blocks out, knock-up | `MOB_STOMP_QUAKE` (scale = radius / 6) |
| `evolving_gillian` | Tongue Spear | Quick | Mask splits, the tongue stabs up to 10 blocks and heals it for part of the damage | `MOB_TONGUE_SPEAR` |
| `hooleer` | Abyssal Breath | Channel | The great eye narrows, a cone of black fog 14 blocks long that withers | `MOB_ABYSS_BREATH` |
| `runuganga` | Sand Grab | Heavy | A hand of sand rises under the target, holds and drags it toward the body | `MOB_SAND_HAND` at the target |
| `adjuchas_grimmjow` | Panther Pounce | Motion | Flat fast spring that knocks one target down, then three rapid bites | `MOB_PANTHER_STREAK` along the spring |
| `adjuchas_shawlong` | Reaching Rake | Heavy | One long claw arm swept flat through 120 degrees, 5 blocks out; cuts bleed (short damage over time) | `MOB_LONG_RAKE` |
| `adjuchas_yylfordt` | Bull Charge | Motion | Head down, paws the ground, runs through whatever is in the way | `MOB_CHARGE_DUST` every 2 ticks, `MOB_HORN_IMPACT` on a hit |
| `adjuchas_apacci` | Buck Kick | Quick | Spins and kicks with both hind legs: big knockback and a short stagger (her antler Cero stays her ranged shot) | `MOB_KICK_BURST` |
| `adjuchas_sung_sun` | Constrict | Channel | Coils round the target: held in place 2 s, crushed each half second, poisoned | `MOB_COIL_BIND` on the target (lasts 2 s) |
| `arrancar` | Bala Volley | Quick | Three Bala punched out one after another | the existing Bala shot and trail |
| `jidanbo` | Banzai Jidanda Matsuri | Heavy | Both axes brought down together: 4.5 block burst | `MOB_AXE_SLAM` |
| `soul_reaper` | Hado 31: Shakkaho | Heavy | Palm out, a red fireball (when it fights at range) | the existing Shakkaho shot |

The exiles, Bawabawa, the Mod Souls and the traders do not fight. Kototsu is a hazard, not a fighter.

## 4. True bosses: two signatures and a regular attack each

"Sealed" and "released" are the phases a boss already has. Where a row names only one phase, the other phase's
signature for that slot is given in the next row.

### Vasto Lordes

| Boss | Slot | Attack | Timing | What happens | Effect |
|---|---|---|---|---|---|
| `vasto_harribel` | regular | Blade-arm cut | Quick | Broad blade arm, diagonal | `SLASH`, yellow-white |
| | special | Ola Azul | Heavy | A crescent of water flies 18 blocks along the ground and cuts everything on it | `BOSS_OLA_AZUL` |
| | special2 | Cascada | Channel | A torrent drops on the target's position (3 block radius): heavy hit, pushed outward | `BOSS_CASCADA` at the spot (tell ring first) |
| `vasto_baraggan` | regular | Axe swing | Heavy | Great axe, overhead | `SLASH`, purple-black |
| | special | Respira | Channel | Creeping black-purple miasma, cone 10 blocks: Wither, and worn armour loses durability | `BOSS_RESPIRA` |
| | special2 | Senescencia | Channel | Time slows in 8 blocks for 5 s: heavy Slowness and Mining Fatigue | `BOSS_SENESCENCIA` (scale = radius / 8, lasts 5 s) |
| `vasto_ulquiorra` | regular | Hand thrust | Quick | Straight stab with the fingers | `SLASH`, green |
| | special | Black Wing Dive | Motion | Rises, folds the wings, dives through the target | `BOSS_WING_DIVE` along the dive |
| | special2 | Luz de la Luna | Heavy | A green javelin formed in the hand and thrown | the existing `LUZ_DE_LA_LUNA` shot |
| `vasto_white` | regular | Blade-arm cut | Quick | | `SLASH`, crimson |
| | special | Blade Rush | Motion | Dashes 12 blocks blade first through everything | `BOSS_BLADE_RUSH` |
| | special2 | Kill Sweep | Heavy | Full spin with the blade arm: everything within 4 blocks | `BOSS_BLADE_SWEEP` |
| `vasto_horned` | regular | Sword cut | Quick | | `SLASH`, black-red |
| | special | Sonido Strike | Quick | Vanishes, reappears behind the target and cuts | `SHUNPO` at both ends, `BOSS_SONIDO_CUT` at the hit |
| | special2 | Thrown Blade | Heavy | Throws the sword 14 blocks and wrenches it back by its chain: hits out and back | `BOSS_BLADE_THROW` |

### Captains

| Boss | Slot | Attack | Timing | What happens | Effect |
|---|---|---|---|---|---|
| `captain_soi_fon` | regular | Palm strike | Quick | | `SLASH`, gold |
| | special | Nigeki Kessatsu | Quick | Lunging sting. The first leaves the crest; a second sting on the crest hits for triple | `HOMONKA_MARK`, `HOMONKA_TRIGGER` |
| | special2 | Jakuho Raikoben | Channel | Rare, below half health: the missile. Huge blast; the recoil throws her back | the Raikoben shot, `RAIKOBEN_TRAIL`, `RAIKOBEN_EXPLOSION` |
| `captain_byakuya` | regular | Sword cut | Quick | | `SLASH`, pink-white |
| | special | Senbonzakura (sealed) / Kageyoshi storm (released) | Heavy / Channel | The petal cone; released, the storm that follows the target | `PETAL_CONE`, `PETAL_STORM` |
| | special2 | Hado 4: Byakurai | Quick | Two fingers pointed, a pale lightning lance 20 blocks long | `BOSS_BYAKURAI` |
| `captain_hitsugaya` | regular | Sword cut, chills | Quick | | `SLASH`, ice blue |
| | special | Hyorinmaru (sealed) / Ryusenka (released) | Heavy | The ice dragon; released, the stab that bursts into ice | the existing `ICE_DRAGON` and `RYUSENKA` shots |
| | special2 | Sennen Hyoro | Channel | Ice pillars rise in a ring around the target and close in: 3 s to walk out, then they crush | `BOSS_SENNEN_HYORO` at the target (scale = ring radius / 5) |
| `captain_kenpachi` | regular | One-handed cut | Quick | | `SLASH`, yellow |
| | special | Two-handed strike | Heavy | Both hands on the hilt, straight down: a split 10 blocks long | `BOSS_KENDO_CLEAVE` |
| | special2 | Reiatsu flare | Channel | His pressure erupts: everyone within 7 blocks thrown back and slowed. Always when the eyepatch comes off | `BOSS_REIATSU_FLARE` |
| `captain_yamamoto` | regular | Burning cut | Quick | | `SLASH`, orange |
| | special | Taimatsu | Heavy | Three waves of fire in a fan | the existing `FLAME_WAVE` shot |
| | special2 | Ennetsu Jigoku | Channel | Five marked circles around the target; a second later a pillar of fire from each | `BOSS_FLAME_PILLAR` at each circle (tell, then pillar) |

### Espada and Privaron Espada

| Boss | Slot | Attack | Timing | What happens | Effect |
|---|---|---|---|---|---|
| `espada_grimmjow` | regular | Punch, kick (sealed) / claws (released) | Quick | | `SLASH`, blue |
| | special | Gran Rey Cero | Channel | Cuts the palm, blue Gran Rey Cero | section 2 |
| | special2 | Rush combo (sealed) / Desgarrón (released) | Motion / Heavy | Sealed: flash step in and four fast blows. Released: five claw blades of light 16 blocks long | `SHUNPO`; `BOSS_DESGARRON` |
| `espada_nnoitra` | regular | Crescent axe sweep (six sweeps released) | Heavy | | `SLASH`, gold |
| | special | Chain axe | Heavy | Santa Teresa thrown on its chain, 10 blocks, and pulled back | `BOSS_CHAIN_AXE` |
| | special2 | Tongue Cero | Channel | Gold Cero from the tip of the tongue | section 2 |
| `espada_ulquiorra` | regular | Hand thrust | Quick | | `SLASH`, green |
| | special | Cero (sealed) / Cero Oscuras (released) | Channel | From the fingertip | section 2 |
| | special2 | Luz de la Luna (three when released) / Lanza del Relámpago (Segunda Etapa) | Heavy / Channel | Javelins; in Segunda Etapa the lance that blows up where it lands | the existing shot; `BOSS_LANZA` |
| `espada_starrk` | regular | Lazy backhand | Quick | | `SLASH`, pale blue |
| | special | Cero, fired without a stance (sealed) / Cero Metralleta (released) | Quick / Channel | Released: a stream of ten small Ceros | section 2 |
| | special2 | Counter step (sealed) / Wolves (released) | Quick / Channel | Sealed: sidesteps a blow and answers with a point-blank Cero. Released: three wolves of blue fire that chase and burst | `SHUNPO`; `BOSS_WOLF` on each wolf every 4 ticks, `BOSS_WOLF_BURST` |
| `privaron_dordoni` | regular | Kick combo | Quick | | `SLASH`, pale green |
| | special | Remolino | Heavy | A cyclone (two when released) that drifts at the target, lifts and throws | `BOSS_CYCLONE` at the cyclone every 20 ticks |
| | special2 | Unico Tiro | Motion | Spinning flying kick straight through the target | `BOSS_SPIN_KICK` |
| `privaron_cirucci` | regular | Disc whip | Quick | | `SLASH`, violet |
| | special | Golondrina | Heavy | The disc blade out on its cord and back | `BOSS_DISC` at the disc every 2 ticks |
| | special2 | Disc guard (sealed) / Ala Cortadora (released) | Channel / Heavy | Sealed: the disc circles her for 3 s and cuts whoever comes near. Released: a fan of nine feather blades | `BOSS_DISC`; `BOSS_FEATHER_FAN` |
| `privaron_gantenbainne` | regular | Punch flurry | Quick | | `SLASH`, orange |
| | special | Uno Dos Cientos | Motion | Dash in and a hundred punches | `SHUNPO`, `BOSS_PUNCH_FLURRY` |
| | special2 | Rugir del Dragon | Channel | A dragon-headed beam of force along the punch (half size while sealed) | `BOSS_DRAGON_FIST` |

## 5. New effect kinds (append to `VfxKind` in this order)

`MOB_CLEAVER_SHOCK`, `MOB_LEG_STAB_RING`, `MOB_ACID_SPLASH`, `MOB_SCREECH_RING`, `MOB_HAIR_TENDRIL`,
`MOB_STOMP_QUAKE`, `MOB_TONGUE_SPEAR`, `MOB_ABYSS_BREATH`, `MOB_SAND_HAND`, `MOB_PANTHER_STREAK`, `MOB_LONG_RAKE`,
`MOB_CHARGE_DUST`, `MOB_HORN_IMPACT`, `MOB_KICK_BURST`, `MOB_COIL_BIND`, `MOB_AXE_SLAM`, `BOSS_OLA_AZUL`,
`BOSS_CASCADA`, `BOSS_RESPIRA`, `BOSS_SENESCENCIA`, `BOSS_WING_DIVE`, `BOSS_BLADE_RUSH`, `BOSS_BLADE_SWEEP`,
`BOSS_SONIDO_CUT`, `BOSS_BLADE_THROW`, `BOSS_BYAKURAI`, `BOSS_SENNEN_HYORO`, `BOSS_KENDO_CLEAVE`,
`BOSS_REIATSU_FLARE`, `BOSS_FLAME_PILLAR`, `BOSS_DESGARRON`, `BOSS_CHAIN_AXE`, `BOSS_LANZA`, `BOSS_WOLF`,
`BOSS_WOLF_BURST`, `BOSS_CYCLONE`, `BOSS_SPIN_KICK`, `BOSS_DISC`, `BOSS_FEATHER_FAN`, `BOSS_PUNCH_FLURRY`,
`BOSS_DRAGON_FIST`.

Each takes its colour from the call (a mob's own colour), so one kind serves any caller. An effect with a tell
(`BOSS_CASCADA`, `BOSS_SENNEN_HYORO`, `BOSS_FLAME_PILLAR`) draws the warning on the ground first and the strike at the
hit tick of its timing class, from one call made when the move starts.

## 6. Reiatsu Goggles (`bleachmod:reiatsu_goggles`)

An Urahara Shop gadget. Worn on the head, no armour value, Uncommon. Craftable (it is a tool, not an earned thing).
Works for every player, with or without the Reiatsu awakening, and in the pack for players on any other path.

While worn:

1. **Sight.** The wearer sees Hollows and Plus souls (they are sent to that player). Sight is not contact: a player
   Hollows cannot notice still cannot touch them or be touched.
2. **Auras.** Every living thing within 28 blocks that has spiritual pressure shows an aura for the wearer only, sized
   by its pressure: the Reikaku view, with no key, no cost and no awakening needed.
3. **True depth.** The goggles read the real rating. A player who is hiding their pressure (sneaking, suppressed,
   a Gigai) still shows; their aura is drawn in a paler colour and the readout says "hidden", so the wearer can tell
   it is being held back. In the pack a player of another path reads by `SpiritPressure.outsideRating`.
4. **Readout.** Looking at a living thing within 32 blocks shows a small panel beside the crosshair: its name, its
   pressure as a number, a word for it (Faint, Present, Heavy, Crushing, Overwhelming) and whether it is hidden. The
   server works the reading out and sends it; the client only draws.
5. **Lens.** A faint tint at the edges of the screen in first person, so it is clear the goggles are on.

Look: round twin lenses in a brass frame on a dark strap, teal glass that glows faintly. An original design in
Urahara's style, drawn and modelled by script.
