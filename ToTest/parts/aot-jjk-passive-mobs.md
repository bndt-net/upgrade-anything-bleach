# Passive mobs for Attack on Titan and Jujutsu Kaisen (Upgrade Arsenal)

Okapi and Paradis Gull (Attack on Titan, module `Wild8Aot`), Kogane and Takeru (Jujutsu Kaisen, module `Wild8Jjk`).
The code compiles. **Nothing here has been seen in the game**, only in rendered pictures
(`UpgradeArsenal/tools/wild8/preview/_all.png`), and the self-test has not been run.

Needs an Upgrade Arsenal jar built from the working copy (the changes are not committed). Use a creative world with
cheats, by day. The Okapi and gull eggs are in the Attack on Titan creative tab, the Kogane and Takeru eggs in the
Jujutsu Kaisen tab; or summon with `/summon upgradearsenal:okapi`, `paradis_gull`, `kogane`, `takeru`.

## 1. Does the world still load, and do they show up (riskiest)

- Start the game and open a world. The four new spawn tables are data files that the game reads at world load.
- Failure: the world refuses to load or the log names `wild8_okapi`, `wild8_paradis_gull`, `wild8_kogane` or
  `wild8_takeru` (a biome list the game does not accept).
- Place one of each from its spawn egg on flat ground.
- Should see: a brown horse-sized animal with a long neck and white-striped haunches and legs; a white gull with grey
  wings; a small white skull with wings and a black looped tail, hovering at about head height; a small yellow doll
  with pointed ears and a red tie. Each has its own egg picture and name.
- Failure: a crash on placing an egg; an invisible mob (shadow only); a black-and-purple checkerboard; a mob lying on
  its side or sunk into the ground; Kogane lying on the ground or drifting up and away; an egg in the wrong tab.

## 2. Okapi: shy unless you sneak or hold leaves

- In survival, walk towards it.
- Should see: at about 10 blocks it walks away from you, and trots off fast if you get close. Sneak and it stays put;
  hold any leaves and it stays put and follows you. Standing alone it lowers its head to browse now and then.
- Feed two of them leaves: hearts, then a small okapi.
- Failure: it never moves away, or it flees from a sneaking player; it runs with the walking animation (legs barely
  moving while it travels fast) or walks with the galloping one; the calf is full size.
- Killed, it drops 1 to 2 leather.

## 3. Paradis Gull: the circle over the water, and the scarf

- Place two or three on a beach and step back at least 6 blocks (or sneak).
- Should see: they stand and walk about. Within a minute one takes off, climbs, and glides round a circle about 8
  blocks above the water with its wings held out, then comes down on dry ground. Walk straight at one on the ground:
  it takes off before you reach it.
- The scarf: give yourself `upgradearsenal:mikasa_scarf`, stand still within 16 blocks of a gull on the ground. Within
  a few seconds it should fly to you, land just in front of you, and a white message says it tugs the scarf, with
  hearts. With the scarf in your inventory you can walk right up to gulls.
- Failure: a gull hangs in the air and never lands; it lands on the water and stays there; it flies in a straight
  line away for ever; it flaps while circling (the glide animation is not used) or glides while climbing; nothing
  happens with the scarf.

## 4. Kogane: declare, score, ask, withdraw

- In survival, right-click a wild Kogane.
- Should see: a white message that you have declared participation; its jaw clacks; from then on it floats behind
  your right shoulder and keeps up when you walk, sprint or fly. Go more than 24 blocks away quickly (an ender
  pearl): it appears beside you.
- Kill a zombie: "+1 point. Total 1." Right-click the Kogane: it tells you your total. Hit it: no damage from you.
  Sneak and right-click: participation withdrawn, and it stops following.
- With a second player: killing them gives 5 points; their click on your Kogane says it answers to another player.
- Leave the world and come back: it is still there and still has your score.
- Failure: it does not follow, lags far behind, or jitters at the shoulder; it blocks your view or your clicks;
  kills give no points or passive animals give points; the score is 0 after a reload; a second wild Kogane can be
  bound while the first is beside you.
- Known: it does not follow through a portal. It waits where you left it.

## 5. Takeru: the cheer

- Place two in a forest. They toddle about and sometimes sit with their legs out.
- Lose some health, then right-click one with an empty hand.
- Should see: it turns to you, throws both arms up and bounces; hearts; a green message; Regeneration for 10
  seconds. Click the same one again straight away: it cheers (yellow message) but gives no Regeneration for 2 minutes.
- Failure: it walks off while cheering; it stays sitting for ever, or slides along the ground while sitting; no
  Regeneration the first time; Regeneration every click.
- Hit it: a wool sound, and it runs. It drops at most one yellow wool.

## 6. Spawning in new terrain

- In newly generated chunks look by day: okapis in jungles and dark forests (uncommon, 1 or 2 together); gulls on
  beaches and stony shores; Takeru in forests in twos and threes (uncommon); a lone Kogane hovering in the open
  (rare).
- Failure: herds of okapis; a Kogane every few chunks; forests full of dolls; gulls far inland; none of a kind after
  a long search of the right biome.

## 7. The guide

- Open the Grand Compendium, Bestiary, Wildlife.
- Should see: two new pages, "Okapis and Paradis Gulls" and "Kogane and Takeru", and the four mobs and their spawn
  eggs listed under Wildlife with a "where" line.
- Failure: the pages or mobs are missing, or a page shows raw `#` marks.

## Known limits

- The Attack on Titan pair is looser canon than the Jujutsu Kaisen pair. The series shows a bird fixing Mikasa's
  scarf but names no species: the gull and the name "Paradis Gull" are ours. The okapi itself never appears, only a
  Beast Titan shaped like one.
- Kogane's points are its own count: nothing else in the mod reads them, and 100 points only earns a message.
- Kogane's points count a player as 5 and anything hostile as 1; the mod's Jujutsu Kaisen sorcerer characters count
  as whatever they are to the game (hostile ones 1, friendly ones 0).
- The gull's call is a parrot's, pitched down; the okapi is silent except when hurt (a horse's sound, pitched down).
