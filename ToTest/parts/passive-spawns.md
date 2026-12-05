# To test: passive animal spawn rates (5 December 2026)

Owner report: the modded animals rarely spawn, and the ones that do come in clusters (7 Great Stamps counted). Upgrade Arsenal patch `0031` gives its land animals vanilla-like weights and groups and holds every kind to one herd. Nobody has played it. It was checked on a server with no player (numbers in `Pack/upgradearsenal/README.md`).

**Use a new world, or fly to land nobody has visited.** Animals are placed when a chunk is first generated, as in vanilla, so explored land keeps what it has.

## 1. They are there (about 10 minutes of flying)

Fly low over each biome for a minute or two and count herds. A modded herd should turn up about as often as a herd of cows or pigs.

| Biome | Should turn up | Group |
|---|---|---|
| Plains, forest | Paradis Boar (as common as pigs), Wall Stag (as common as cows) | 2 to 4 |
| Taiga | Great Stamp, Wall Stag | Stamp 2 to 3, Stag 2 to 4 |
| Swamp | Great Stamp, Crane | Stamp 2 to 3, Crane 1 to 3 |
| Mountains, meadow, windswept hills | Mountain Ram (like goats: less common) | 2 to 3 |
| River banks, beaches | Crane | 1 to 3 |
| Savanna, badlands, hills | Bubble Horse (uncommon, like horses) | 1 to 2 |
| Jungle, dark forest | Okapi (uncommon) | 1 to 2 |
| Forest | Foxbear mother with cub (rare, on purpose) | 2 |

- Failure: ten minutes over plains and forest without one boar or stag, while cows, pigs and sheep are everywhere.
- Failure the other way: boars or stags clearly outnumber the vanilla animals.

## 2. No big clusters

- Count the animals of one kind standing together. Expect 4 or fewer for every Upgrade Arsenal animal; Great Stamps 3 or fewer per group and never more than 4 close together.
- Known exception: the herd beside the Hunter Exam site (`/locate structure upgradearsenal:hxh_exam_site`) is its own 2 to 4, placed only when no Great Stamp is within 48 blocks.
- Vanilla animals are unchanged and can still bunch up (two groups of 4 cows side by side is normal).
- Animals you breed are yours: breeding can take a herd past 4.
- Failure: 7 or more Great Stamps, boars, stags, rams or cranes together in land you just discovered. Note the biome and the coordinates (F3).

## 3. They stay

- Find a herd, fly 200 blocks away, come back: it is still there (land animals never despawn, like cows).
- Crows, gulls, fisher birds, butterflies, fireflies and moths are different on purpose: they come and go like bats. Crows now land 2 to 4 at a time instead of 3 to 6.

## 4. Other mods

- Friends & Foes (new config in the pack, applies on a fresh install): penguins in groups of 2 to 4 instead of 4 to 8; Maulers in savanna and badlands about as common as an armadillo instead of the most common animal there.
- Naturalist, Ecologics and the duck mod are unchanged (see `Pack/README.md`). Say so if one of them is the animal that is too rare or too bunched: Naturalist's and Ecologics' numbers are fixed inside the mods and need a data pack to change.
