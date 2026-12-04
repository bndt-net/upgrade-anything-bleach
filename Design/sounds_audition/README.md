# Sound audition

One file per sound (variant 1 of each), for judging by ear. The game also has 1 to 3 more variants of each, in
`ModSource/src/main/resources/assets/bleachmod/sounds/`. Every file is synthesized from maths by
`ModSource/tools/sounds/synth_sounds.py`. Nothing is recorded, sampled or downloaded. Re-running the script rewrites
these files.

In game, the creature's voice pitch also scales these files (for example Gillian 1.0, Hooleer 0.8, Harribel 1.1), so
a given creature can sound a little higher or lower than the file.

| File | Variants | What it is | Event(s) |
|---|---|---|---|
| `hollow.wail.ogg` | 4 | Ordinary Hollow call: sliding 'oo-AAH-oo' howl, octave-down double, bone-mask cavity, echo tail | `entity.hollow.wail` |
| `hollow.hurt.ogg` | 4 | Ordinary Hollow hurt: short torn shriek through the mask | `entity.hollow.hurt` |
| `hollow.death.ogg` | 3 | Ordinary Hollow death: long falling cry that stutters apart into hiss and crackle | `entity.hollow.death` |
| `hollow.roar.ogg` | 3 | Hollow roar (Adjuchas roar, charge): lower torn 'AAAH', period-doubled | `entity.hollow.roar` |
| `hollow.bite.ogg` | 3 | Hollow bite: bone jaws clacking shut with a crunch | `entity.hollow.bite` |
| `hollow.shriek.ogg` | 3 | Shrieker: piercing ring-modulated 'ee' screech with a fast trill | `entity.shrieker.shriek` |
| `menos.moan.ogg` | 4 | Menos Grande call: five-throat low fog-horn drone through a pipe, huge open-air tail | `entity.menos.moan` |
| `menos.hurt.ogg` | 3 | Menos hurt: short heavy torn bellow | `entity.menos.hurt` |
| `menos.death.ogg` | 3 | Menos death: moan sinking for seconds, breaking up into ground rumble | `entity.menos.death` |
| `menos.roar.ogg` | 3 | Menos roar: the drone forced open into an enormous 'AAAH' | `entity.menos.roar` |
| `menos.step.ogg` | 3 | Menos footfall: deep falling thump, crunch and rolling tail | `entity.menos.step` |
| `menos.sand.ogg` | 3 | Moving sand: low grinding rumble with gritty hiss (mixed with vanilla sand steps) | `entity.sand.rumble` |
| `menos.kototsu_roar.ogg` | 2 | Kototsu roar: low engine-like bellow with a ringing metal comb | `entity.kototsu.roar` |
| `adjuchas.growl.ogg` | 4 | Adjuchas: variants 1-2 chest growls, 3-4 open snarls through teeth | `entity.adjuchas.growl` |
| `vasto.breath.ogg` | 3 | Vasto Lorde idle: slow thin cold breath, faint high shimmer | `entity.vasto.breath` |
| `vasto.hurt.ogg` | 3 | Vasto Lorde hurt: clipped nearly-human grunt | `entity.vasto.hurt` |
| `vasto.death.ogg` | 2 | Vasto Lorde death: quiet falling 'aah' into breath, cold glass scattering | `entity.vasto.death` |
| `vasto.roar.ogg` | 2 | Vasto Lorde roar: controlled human shout, sub-bass swell, cold shimmer | `entity.vasto.roar` |
| `technique.slash.ogg` | 3 | Sword arc: fast rising air cut with a faint steel ring | `technique.slash` |
| `technique.getsuga_launch.ogg` | 2 | Getsuga launch: energy buzz surge and rising crescent of wind | `technique.getsuga_launch` |
| `technique.getsuga_impact.ogg` | 2 | Getsuga impact: heavy boom, burst and debris | `technique.getsuga_impact` |
| `technique.ice_crack.ogg` | 3 | Ice cracking: accelerating glassy splits | `entity.release.hyorinmaru`, `technique.ice_crack` |
| `technique.ice_freeze.ogg` | 2 | Freezing over: rising crystalline shimmer, crackle, settling clink | `technique.ice_freeze` |
| `technique.ice_shatter.ogg` | 3 | Ice shattering: bright burst and a spray of ringing shards | `technique.ice_shatter` |
| `technique.flame_roar.ogg` | 2 | Fire roar: turbulent low rush, bright licks, popping embers | `entity.release.ryujin_jakka`, `technique.flame_roar` |
| `technique.flame_whoosh.ogg` | 3 | Flame whoosh: short swelling gout of fire | `technique.flame_whoosh` |
| `technique.petal_swarm.ogg` | 2 | Petal swarm: thousands of tiny blades, dense metallic tick cloud over a hiss | `entity.release.senbonzakura`, `technique.petal_swarm` |
| `technique.chain_lash.ogg` | 3 | Whip-chain lash: accelerating swish, crack, jangling links | `technique.chain_lash` |
| `technique.lance_extend.ogg` | 2 | Thrust / lance: fast rising swish into a bright metal 'shing' | `technique.lance_extend` |
| `technique.sting_hit.ogg` | 3 | Sting hit: needle prick, thin bright ring, brief wasp buzz | `entity.release.suzumebachi`, `technique.sting_hit` |
| `technique.homonka_toll.ogg` | 2 | Homonka: one dark ominous bell toll with a buzzing undertone | `technique.homonka_toll` |
| `technique.missile_launch.ogg` | 2 | Missile launch: ignition pop, rocket rush, rising whistle | `technique.missile_launch` |
| `technique.missile_blast.ogg` | 2 | Missile blast: bright explosion with long debris crackle | `technique.missile_blast` |
| `technique.cero_charge.ogg` | 2 | Cero charge: climbing three-voice buzz chord, tremolo speeding up | `entity.cero.charge`, `technique.cero_charge` |
| `technique.cero_fire.ogg` | 3 | Cero fire: hard blast, torn falling beam-roar, high whine | `entity.cero.fire`, `technique.cero_fire` |
| `technique.cero_impact.ogg` | 2 | Cero impact: explosion with a ringing energy hum tail | `technique.cero_impact` |
| `technique.shunpo.ogg` | 4 | Shunpo / Sonido: split-second air 'fwip' and foot tap | `entity.npc.flash_step`, `technique.shunpo` |
| `technique.pressure_heartbeat.ogg` | 2 | Pressure heartbeat: deep felt 'lub-dub' | `technique.pressure_heartbeat` |
| `technique.pressure_drone.ogg` | 2 | Pressure drone: beating sub-bass swell, faint high ring | `entity.reiatsu.pressure`, `technique.pressure_drone` |
| `technique.shikai.ogg` | 2 | Shikai release: reverse swell and rising tone blooming into a chime | `technique.shikai` |
| `technique.bankai.ogg` | 2 | Bankai release: swell, detonation, wall of wind, hanging low drone | `technique.bankai` |

## What to listen for

- **Hollow wail**: should read as a masked monster howl with an echo, not a ghast's thin wavering cry.
- **Menos**: should feel enormous and slow, like a fog horn, and clearly lower and longer than any Hollow.
- **Adjuchas**: should be an animal growl or snarl, rough and close, with no echo.
- **Vasto Lorde**: should be quiet, cold and almost human.
- Anything that sounds buzzy, harsh or "computer-made" in a bad way: note the file name. The script can be retuned.
