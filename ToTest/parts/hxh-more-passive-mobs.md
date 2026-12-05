# Four more Hunter x Hunter creatures (Upgrade Arsenal)

Bubble Horse, Hemotropic Butterfly, Small-billed Swan and Fisher Bird: four real animals of the series, added to
Upgrade Arsenal (module `Wild7Hxh`). The code compiles. **Nothing here has been seen in the game**, only in rendered
pictures (`UpgradeArsenal/tools/wild7_hxh/preview/_all.png`), and the self-test has not been run.

Needs an Upgrade Arsenal jar built from the working copy (the changes are not committed). Use a creative world with
cheats, by day. Spawn eggs are in the Hunter x Hunter creative tab; or summon with
`/summon upgradearsenal:bubble_horse`, `hemotropic_butterfly`, `small_billed_swan`, `fisher_bird`.

## 1. Do they show up at all (riskiest)

- Place one of each from its spawn egg on flat ground (the swan on or beside water).
- Should see: a pale mint horse with a red zigzag on its face, a tube muzzle and a pale cloud tail, about as tall as
  a player; a small crimson butterfly fluttering; a white swan with a long thin tan bill; a small blue bird with a
  crest. Each has its own spawn egg picture and its name in the tooltip.
- Failure: a crash on placing the egg; an invisible mob (shadow only); a black-and-purple checkerboard; a mob lying
  on its side or sunk into the ground; the butterfly or the bird far too big (they are drawn at 0.6 and 0.75 of
  their model size); an egg with no name or a missing-texture icon; eggs missing from the Hunter x Hunter tab.

## 2. Bubble Horse: the bubbles and the catch

- Walk up to it from the front in the open.
- Should see: at about 9 blocks it throws its head up and blows (red and white puffs at the muzzle), a cloud of red
  and white specks hangs between you and it for about 6 seconds, then it gallops off at about twice sprinting
  speed. Run into the cloud: a loud bang, a burst of bubbles, a red message, and in survival a few seconds of heavy
  slowness. Sneak through the cloud: nothing bursts.
- The catch: sneak up from **behind** until you touch it and right-click with an empty hand. It should vanish in a
  puff and a gold message names the Greed Island card you got (rank C or lower); with a binder in the inventory
  the card is filed there, otherwise a card item is handed to you.
- Sneaking up from the front should fail: it notices you at about 6 blocks.
- Failure: it never notices you, or notices a sneaking player behind it from far away (uncatchable); it stands
  frozen after blowing; it runs in place; the cloud never appears or never goes; no card is given, or the card is
  rarer than C; the blow animation loops forever.
- Killed, it drops 0 to 1 leather and no card.

## 3. Hemotropic Butterfly: finding the wounded

- By day, place three or four butterflies, then switch to survival and punch a cow three or four times (below four
  fifths of its health).
- Should see: the butterflies fly to the cow and settle on it with their wings folding open and shut, and ride
  along as it walks: about one butterfly for the first wound and one more for each fifth of its health gone. Hurt
  yourself (a fall) below four fifths and some settle on you; they leave once you heal above nine tenths.
- Hitting the cow again should hit the cow, not the butterflies sitting on it. Hitting a flying butterfly scatters
  or kills it (2 health).
- At night they fade away within a minute or so unless named with a name tag. A creative-mode player and the undead
  (zombies, skeletons) do not draw them.
- Failure: they ignore a wounded animal 10 blocks away; all of them pile on one barely scratched animal; a settled
  butterfly hangs in the air where the animal used to be, or jitters wildly as the animal moves; they block your
  hits on the animal; they sink to the ground or fly straight up and away.

## 4. Small-billed Swan: water, ore and the dawn flight

- Place two or three on a pond or river under open sky.
- Should see: they float low in the water and paddle about, walk on the bank, and sometimes preen. Wheat seeds or
  seagrass make them follow you and breed; the cygnet is a small white swan.
- The dawn flight: run `/time set 23300` and wait up to 20 seconds. Each grown swan under open sky should take off
  one after another, climb, fly one wide circle out to the **east** about 10 blocks up, and land where it started
  (about 20 seconds in all). It happens once per day: `/time set 23300` again on the same day does nothing; use
  `/time add 24000` first to test again. Sleeping through the night should also set them off as you wake.
- In the wild: look along rivers, in swamps and in badlands. A flock of 2 to 4 only settles where ore lies within
  12 blocks under the bank, so they are uncommon; dig under one to check for ore.
- Failure: a swan sinks or bobs wildly; it will not enter water; after the flight it stays hanging in the air,
  drops like a stone and dies, or ends far from where it started; it flies with its wings folded (the swim or walk
  animation in the air); swans everywhere on every river (the ore rule is not working) or none found after a long
  look along several rivers.

## 5. Fisher Bird: take the fish while it is in its beak

- Place one on ground beside open water, then back off or sneak (it flies from anyone walking within 5 blocks).
- Should see: it sits and looks about with an occasional hop. Every 15 to 35 seconds it flies out over the water,
  dives straight down with a small splash, and flies back to where it sat. For about 8 seconds after that, water
  drips from its beak.
- The catch: sneak close, wait for the dive, and right-click the bird with an empty hand while it drips. A raw cod
  (sometimes a raw salmon) goes to your inventory with a blue message, and the bird flies off unharmed. With an
  empty beak the same click gives a grey message and no fish. Hitting it while it holds a fish drops the fish.
- Walk straight at it: it should take off, fly 10 to 14 blocks away and land on dry ground, then carry on fishing
  from there if water is in reach.
- Failure: it never dives though water is within 8 blocks; it dives into the ground; it hangs in the air and never
  lands; it lands on the water and floats; it cannot be approached even when sneaking; a fish every click with no
  dive in between.

## 6. Spawning in new terrain

- In a new world (or newly generated chunks) look by day: a lone Bubble Horse in badlands, savanna or hills (rare,
  at most 2 close together) and one near the Greed Island ruins; butterflies in forests and jungles; fisher birds
  on river banks; swans as in section 4.
- Failure: herds of horses; clouds of butterflies with nothing wounded about; none of the four after a long search
  of the right biomes.

## 7. The guide

- Open the Grand Compendium, Bestiary, Wildlife.
- Should see: two new pages, "Bubble Horses and Hemotropic Butterflies" and "Small-billed Swans and Fisher Birds",
  and the four mobs and their spawn eggs listed under Wildlife with a "where" line.
- Failure: the pages or mobs are missing, or a page shows raw `#` marks.

## Known limits

- The Bubble Horse gives a random Greed Island card of rank C or lower, not its own card: the card table has 36
  invented cards and the binder assumes exactly those (the canon Bubble Horse is card No. 585).
- The fish in the Fisher Bird's beak is not drawn; the dripping water is the only sign.
- The swan has no call (the game has no fitting sound); its hurt sound is a parrot's, pitched down.
