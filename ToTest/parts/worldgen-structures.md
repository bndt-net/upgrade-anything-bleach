# Structures and world generation (2026-12-05)

Owner report: a modded structure "loaded in even though its chunk was already loaded".

What was found by reading the code and the owner's own save (`Shonen-Awakening-2.5.2 (1)`, world "New World"):

- Every structure of Upgrade Arsenal (78 structures in 36 sets) and of Bleach (24) is normal world generation: built
  with its chunk, saved in the chunk, found by `/locate structure`. None is built later by a timer.
- The far terrain is drawn by Distant Horizons. In the owner's Overworld 86 % of it (23,764 of 27,648 squares of 64
  blocks) is its quick "rough surface" pass, which has no trees and no structures of any mod, vanilla ones included.
  Coming closer, the rough square is replaced by the real chunk, and the structure appears with it. That is the pop-in.
- In the detailed far terrain the pack's structures are there like vanilla ones (checked against the structures the
  save lists for places nobody has walked to: caverns, watchtower, Bleach's Hueco Mundo places, monuments, shipwrecks).
  One exception, cause not found: Sunken Shrines were missing from the far terrain in 6 of 9 cases.
- One real case was fixed (Upgrade Arsenal patch 0032): the shifter altar of a Fallen District was put on its square
  a few seconds after a player came near. It now generates with the district.

Nothing below has been seen in the game.

## 1. Fallen District altar (riskiest: it is the only code change)

- New world, creative. `/locate structure upgradearsenal:titan_district`, teleport there, fly to the open paved
  square inside the walls (17 x 17 blocks, south-west of the middle before the town's turn).
- Should see: the shifter altar already standing in the middle of the square when you arrive.
- Failure: an empty square, an altar that appears a few seconds after you arrive (old behaviour), or a second altar.
- The altar still sleeps until the district is cleared of Titans.

## 2. Structures in the far terrain (Distant Horizons)

This is a setting, not a code change, and it is the owner's choice: nothing was changed in the pack.

- In `config/DistantHorizons.toml` (or the Distant Horizons options screen, world generator section):
  - `generatorPlan = "CHUNKS_ONLY"` drops the rough pass: far terrain appears later but with trees and structures.
  - `chunkGeneratorMode = "INTERNAL_SERVER"` makes the far terrain with the game's own generator: always the same as
    the real chunks, slower, and the world folder grows because those chunks are saved.
- Try one of them in a new world: fly towards a village and towards `/locate structure upgradearsenal:watchtower`
  from 500 blocks away.
- Should see: the building is already in the far terrain before the real chunks reach it.
- Failure: far terrain that never fills in, or a frame rate you do not accept. Then go back to the old values
  (`SURFACE_THEN_CHUNKS`, `FEATURES`).

## 3. Still appearing while you watch, on purpose

- People and bosses of a place (Scout HQ crew, Jujutsu High cast, kin villagers, Hunter x Hunter residents, town
  Titans, lair bosses) are put in when a player first comes near, so that they can come back after being beaten.
- Chimera Ant nests (one hive block and two soldiers) are founded near a player in warm land every so often: an
  infestation that spreads, with a cap in the Hunter config.
- Story arcs are built in their own dimension when a player enters one.
