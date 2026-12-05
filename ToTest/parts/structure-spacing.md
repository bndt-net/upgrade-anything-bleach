# Structures further apart (structure spacing session)

Before testing: use a **new world** or fly to land nobody has visited. Only chunks generated with this build follow the
new distances; places already generated stay where they are.

What changed: a common place of Bleach or Upgrade Arsenal (roadside shrine, Hollow den, torii shrine, wayside ruin,
watchtower and the like) is not built within about 130 blocks of another structure, and a rare or quest place not
within about 80. "Another structure" now includes villages, mansions, outposts, pyramids, jungle temples, swamp huts,
igloos and every other mod's structures. Before, Bleach sites only kept away from each other.

## Bleach and Upgrade Arsenal places keep clear of everything

- Get there: creative, new world, fly over land for a few minutes (JourneyMap open helps).
- Do: every time you see a Bleach site (roadside shrine, Hollow den, torii shrine, Urahara's Shop, clinic, burial
  ground) or an Upgrade Arsenal place, look at what stands next to it.
- Should happen: open ground around it. Nothing of another kind within about 5 chunks of a rare site and about 8 chunks
  of a common one, measured middle to middle.
- Failure: a Bleach or Upgrade Arsenal place touching, overlapping or standing a few chunks from a village, a temple
  or another mod's ruin. Note the coordinates of both (F3) and the seed (`/seed`).
- Not a failure: two structures of **other** mods close together (a Dungeons and Taverns well beside a Terralith ruin,
  a Towns and Towers tower beside a village). Only our two mods can give way. Say if this still bothers you: fixing it
  means changing how those mods place their structures.

## There are still enough of them

- Do: `/locate structure bleachmod:urahara_shop`, then the same for `bleachmod:hollow_den`, `bleachmod:roadside_shrine`,
  `bleachmod:soul_burial_ground`, `bleachmod:xcution_hideout`, `bleachmod:visored_warehouse`.
- Should happen: each answers within a few seconds. Expect a Hollow den or roadside shrine within about 1,000 blocks
  and the rare sites within a few thousand.
- Failure: "could not find", a wait of more than half a minute, or a place that is not there when you arrive.
- Judge: common Bleach sites are now about a third as frequent as before in the full pack (the other mods already put
  about 12 structures on every square kilometre). Say if dens and shrines feel too rare; the distance can come down or
  their grid can be tightened.

## Cavern entrances

- Do: `/locate structure upgradearsenal:odm_workshop` and `upgradearsenal:reiss_chapel`, go there, look at the hut or
  church on the surface.
- Should happen: the building stands clear of other structures (about 2 chunks of open ground at least).
- Failure: the building inside or against another structure.

## The pack setting that makes the new grid count

- Do: after the first launch of the installed pack, open `config/cristellib/auto_config_settings.json5`.
- Should happen: the line `"blacklistedMods": ["bleachmod", "upgradearsenal"]`.
- Failure: an empty list. Then Cristel Lib has frozen the old structure grid of both mods and the rare Bleach sites
  are rarer than intended.

## Soul Society: fewer structures (2026-12-04, after you said they were too common)

- Do: in a new world, go through a Senkaimon and fly over Rukongai for a few minutes, away from the Seireitei.
- Should happen: about half as many Rukongai villages, Academy dojos, Senkaimon shrines and Shiba houses as before.
  A village every 500 blocks or so; a dojo, shrine or Shiba house is a find, not something on every horizon.
- Failure: still a village in sight wherever you look, or `/locate structure bleachmod:rukongai_village` (run in Soul
  Society) finds nothing. Only chunks generated with this build change: use a new world or go far into new land.
- Judge: say if it is now too empty; the grid is in `worldgen/structure_set/` and easy to move again.
