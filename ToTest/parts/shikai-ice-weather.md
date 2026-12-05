# Shikai looks, Hyorinmaru ice, Bankai weather (VFX passes 10, 11, 7b)

What changed: every Shikai release and main Shikai attack has its own big effect. Hyorinmaru's attacks are built from
real 3D ice blocks. A Bankai now changes the sky, fog and weather around its wielder. Pictures from the game:
`ingame_shikai_releases.png`, `ingame_shikai_attacks.png`, `ingame_ice.png`, `ingame_hyorinmaru_release.png`,
`ingame_bankai_weather.png` (this folder).

## Shikai releases and attacks

- Get there: creative, take each Shikai-capable sword from the creative tab, release Shikai, use its attacks.
- Should happen: Zangetsu a blue-white column, Senbonzakura petals spiralling up, Hyorinmaru an ice-block dragon
  coiling up, Sode no Shirayuki a moon circle and a wall of light, Zabimaru a lashing segmented blade, Ryujin Jakka a
  pillar of flame, Shinso a blade shooting out, Benihime a crimson net, Suzumebachi a stinger flash. Getsuga Tensho
  flies as a slanted crescent, Nake as a crimson bolt that bursts into a net.
- Failure: a release that only shows the plain pillar, a pale box around the petals, two dragons at once, a frame
  drop when Senbonzakura releases.

## Hyorinmaru ice

- Do: fire the ice dragon, Ryusenka, Sennen Hyoro, Tsurara; hold Daiguren Hyorinmaru.
  `/bleachvfx ice all` shows them all at once.
- Should happen: a dragon of tumbling ice blocks with a block head that breaks into ice cubes where it lands; cube
  shards that bounce and fade; 8 ice pillars closing over the target; crystal-feather wings and an ice tail on the
  wielder (not in your own first person).
- Failure: ice that is black, fully opaque, missing faces, or left floating after the attack.

## Bankai weather

- Do: release each Bankai (or `/bleachvfx weather <daiguren|hakka|kageyoshi|zanka|tensa>`), look around and at the
  sky, in first and third person; have a second player watch from 10, 30 and 60 blocks.
- Should happen: Daiguren grey clouds, real snow in any biome and cold fog; Hakka thick white fog and slow snow;
  Zanka orange haze and no rain near the wielder; Tensa Zangetsu dark red sky and fog; Kageyoshi a pink haze. Gone
  past about 48 blocks. Config `bankaiWeather` 1 halves it, 0 turns it off.
- Failure: the wielder blinded by fog in first person, weather that stays after the Bankai ends, weather with shader
  packs that looks broken.
