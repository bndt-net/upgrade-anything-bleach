# Mob attacks and the Reiatsu Goggles

Built 2026-12-04 for the version after `v0.1.0-preview4`. Nobody has played any of this. What has been checked: the mod
compiles, every animation file loads in the GeckoLib checker, and the poses and effects were looked at in drawn
pictures (`Design/sheets/attack_poses_hollows.png`, `attack_poses_npcs.png`, `vfx_mob_attacks_1.png` to `_3.png`,
`vfx_mob_cero.png`, `reiatsu_goggles.png`). The full list of who has which attack is `Design/MobAttacks.md`.

Use a creative world with cheats. Spawn a mob with its spawn egg or `/summon bleachmod:<id>` (for example
`/summon bleachmod:fishbone_d`). To be attacked, switch to survival (`/gamemode survival`) with a role taken, or the
Hollows cannot notice you. Good armour and `/effect give @s minecraft:resistance 600 2` let you watch without dying.

## 1. Reiatsu Goggles

- Get there: creative tab, or craft: leather on top; glass pane, Reishi Crystal, glass pane across the middle; an iron
  or copper ingot below. Use a player who has NOT picked the Reiatsu card.
- Do: put them in the helmet slot. Stand near a Hollow and a Plus soul (spawn them first with another, awakened
  player or in Creative), a zombie, and another player. Look at each one. Take the goggles off again.
- Should happen: with the goggles on, the Hollow and the Plus soul appear within a second; each living thing with
  spiritual pressure gets an aura sized by its strength; looking at one shows a panel right of the crosshair with its
  name, a number and a word (a zombie 3 "Faint", a Gillian 22 "Present", an Espada 55 or more "Overwhelming"). A faint
  teal tint sits at the screen edges. The goggles show on your head in third person. With them off, all of it goes
  within a second and the Hollow vanishes again.
- Also: have the other player sneak. Their aura turns pale grey-white and the panel adds "Hidden".
- Also: in survival without Reiatsu, walk into the Hollow. It must not target you or hurt you, and your hits must
  pass through it.
- Failure: no Hollow visible, a Hollow that attacks a player with no Reiatsu, two auras on one mob (try with Reikaku
  on as an awakened player), the panel stuck on screen after looking away or taking the goggles off, the panel over
  the crosshair text or the pack HUD, the goggles drawn as a flat item on the head or facing backwards.

## 2. A mob's Cero is the player's Cero

- Do: as a Hollow player fire your own Cero once to compare. Then let these fire at you: a Gillian (red), Harribel
  (yellow), a Vasto Lorde Ulquiorra (green), the Horned Hollow (black-red), Grimmjow (blue, Gran Rey Cero), Nnoitra
  (gold), Starrk (pale blue).
- Should happen: the same gathering orb, the same beam with its trail and spiral, the same impact as yours, only in
  the mob's colour. A Gillian's is much bigger. Your own Cero is exactly as it was.
- Failure: a mob Cero that is a plain ball or an item sprite, one that is invisible but still hurts, a red one where
  the list above says another colour, your own Cero changed in look, cost or damage.
- Also: the two dark ones (Horned Hollow, Ulquiorra's Cero Oscuras) charge as a black orb in a coloured ring and land
  as a black flash and a dark dome with a coloured rim. Failure: a dark Cero whose middle glows bright red or green.

## 3. Wind-ups

- Do: fight any Hollow and any boss and watch when the damage lands.
- Should happen: every unique attack and signature starts with a pose and an effect, and the hit comes 0.4, 0.8 or
  1.2 seconds later. Stepping out of the marked place in time means no damage. The mob stands still while it winds up
  (bosses keep walking during their plain regular attack).
- Failure: damage the instant the move starts, damage after you clearly left, a mob frozen in a pose for good, a mob
  that slides around while winding up a signature.

## 4. Regular Hollows: one unique attack each

Spawn each and wait for its move (about every 5 to 7 seconds while it has a target).

| Mob | What you should see |
|---|---|
| `fishbone_d` | Rears, slams both arms: a shock line 4 blocks ahead that throws you up |
| `hexapodus` | Coils, leaps in a high arc; six stab marks where it lands |
| `acidwire` | Spits an arcing glob; a bubbling green pool stays 4 seconds and poisons |
| `shrieker` | Lobs three leeches, then screeches (rings from the mouth) and they all burst |
| `grand_fisher` | Hair shoots out and drags you in; stopped by a wall |
| `gillian` | Mask opens, red Cero |
| `forest_gillian` | Lifts a foot and stomps: a ring of cracks 6 blocks out |
| `evolving_gillian` | Mask splits, a long tongue stabs up to 10 blocks and it heals |
| `hooleer` | A cone of black fog 14 blocks long that withers |
| `runuganga` | A hand of sand rises under you, holds and drags |
| `adjuchas_grimmjow` | Flat fast pounce with a blue streak, then three bites |
| `adjuchas_shawlong` | One long arm swept flat, three claw lines, then you bleed for 5 seconds |
| `adjuchas_yylfordt` | Paws the ground, charges with a dust trail, big knockback |
| `adjuchas_apacci` | Spins and kicks with both hind legs; also a small red Cero from the antlers |
| `adjuchas_sung_sun` | Coils round you: held 2 seconds, crushed four times, poisoned |

- Failure: two mobs doing the same move, a move with no effect or with plain vanilla particles, an animation that
  does not match what hits you, Sung-Sun's hold that does not let go when she dies or is hit hard, being dragged
  through a wall.

## 5. Regular fighters

- `arrancar`: three Bala punched out one after another. `jidanbo`: both axes down together, a 4.5 block burst.
  `soul_reaper` (when hostile and at range): palm out, a red Shakkaho fireball.

## 6. Vasto Lordes: two signatures and a regular attack

Each should use both signatures in a fight and not repeat one while the other is ready.

| Boss | Regular | Signature 1 | Signature 2 |
|---|---|---|---|
| `vasto_harribel` | Blade-arm cut | Ola Azul: a water crescent along the ground, 18 blocks | Cascada: a warning ring, then a torrent drops on it |
| `vasto_baraggan` | Axe swing (slow) | Respira: black-purple miasma cone, withers, wears your armour | Senescencia: a dome 8 blocks wide, heavy slowness for 5 s, no damage |
| `vasto_ulquiorra` | Hand thrust | Black Wing Dive: rises and dives through you | Luz de la Luna: a green javelin |
| `vasto_white` | Blade-arm cut | Blade Rush: a 12 block dash | Kill Sweep: a full spin, 4 blocks around |
| `vasto_horned` | Sword cut | Sonido Strike: vanishes, cuts from behind | Thrown Blade: out 14 blocks and wrenched back |

- Also: Baraggan always holds his axe; the Horned Hollow's sword appears only while it attacks and is gone again after.
  Failure: a weapon floating away from the hand, or the sword left visible when it stands still.

## 7. Captains (duel them as a Soul Reaper of enough rank)

| Boss | Signature 1 | Signature 2 |
|---|---|---|
| Soi Fon | Nigeki Kessatsu: a lunging sting that leaves the crest; a second sting on it hits for triple | Above half health a flash-step sting from behind; below half, Jakuho Raikoben: a long wind-up, a missile, she is thrown back |
| Byakuya | The petal cone; in Bankai the petal storm that follows you | Byakurai: two fingers, a pale lightning lance 20 blocks long |
| Hitsugaya | The ice dragon; in Bankai Ryusenka | Sennen Hyoro: ice pillars rise in a ring around you and close in 1.2 s |
| Kenpachi | Two hands on the hilt, straight down: a split 10 blocks long | Reiatsu flare: thrown back and slowed within 7 blocks; always right after the eyepatch comes off |
| Yamamoto | Taimatsu: three waves of fire | Ennetsu Jigoku: five marked circles, then a pillar of fire from each |

- Check the duel still works around it: the ring, yielding, forfeiting by leaving, the rewards.
- Also: Soi Fon's Raikoben launcher appears on her arm only for that move. Hitsugaya's sword leaves its sheath during
  attacks: check it sits in his hand and goes back. Nnoitra's long tongue shows only while he fires his Cero from it.

## 8. Espada and Privaron Espada

Fight each past half health so the released form shows its own moves.

| Boss | Sealed | Released |
|---|---|---|
| Grimmjow | Blue Gran Rey Cero; a flash-step rush of four blows | Gran Rey Cero; Desgarrón: five long claw blades of light |
| Nnoitra | Chain axe thrown 10 blocks and pulled back (it pulls you in); gold Cero from the tongue | The same, with six sweeps on the regular attack |
| Ulquiorra | Green Cero from the fingertip; one green javelin | Three javelins; in Segunda Etapa Cero Oscuras and the Lanza, which glows where it will land and then blows up |
| Starrk | A Cero fired without a stance; when you hit him in melee he sidesteps and fires point-blank | Cero Metralleta: ten small Ceros; three blue fire wolves that chase and burst |
| Dordoni | Remolino cyclone; Unico Tiro spinning flying kick | Two cyclones; also a pale green Cero |
| Cirucci | Golondrina disc out and back; the disc circling her for 3 s | Golondrina; Ala Cortadora: a fan of nine feather blades |
| Gantenbainne | Dash and a flurry of punches; a half-size dragon beam | The same with the full dragon-headed beam, 20 blocks |

- Failure for sections 6 to 8: a boss that only ever uses one signature, the same signature twice in a row with the
  other ready, a boss stuck after its release pose, an attack with no animation (the body just stands), an effect in
  the wrong place (behind the boss, underground, pointing the wrong way) or at the wrong time (a pillar of fire a
  second after the damage), anything that kills you from full health in fitting gear without a long, clear warning.

## 9. The gallery

- Do: `/test`, `/test here confirm`, and look at the animation rows of the mobs.
- Should happen: every boss lists `attack.special2`, and each attack animation plays.
- Failure: a missing animation (the model stands in its bind pose), a model whose attack makes limbs fly apart.

## 10. Attacks change the picture (shader layer)

Added on top of every existing effect; nothing was taken away. Needs no shader pack: with Iris or Oculus loaded this
layer turns itself off. Options: "Big moments" (the large ones) and "Attack lights" (the rest), both in the mod's
client settings.

- Do: as each role fire the moves you have: an Empowered Hit, a Getsuga Tensho, a Cero (watch it fly at night), a
  Quincy arrow, a Kido, a Bankai release. Then let a Gillian fire a Cero, Harribel use Cascada and Yamamoto use
  Ennetsu Jigoku.
- Should happen: every hit or shot lights the ground and walls near it in its colour for a moment (a Cero lights the
  ground under it as it flies; a beam lights a line; a charge-up glows brighter until release). Bankai releases, the
  black Getsuga, Gran Rey Cero, a stage-4 Cero, Sankt Zwinger, La Muerte and the big boss moves also darken and drain
  the colour of the scene around them, send a shock ring that bends the picture, flash, and leave an afterglow.
- Also: turn each option off; the particles stay and only the shader layer goes. Turn on reduced motion: lights dimmer,
  no shock ring.
- Failure: the screen goes black, white or flickers; a light in the wrong place (it follows the camera, or sits
  away from the hit); a big moment that covers the whole screen for long; frame rate dropping hard in a busy fight;
  anything at all drawn while Iris or Oculus is loaded.
- Also: Hakuren lights a cone and the ground where the ice lands; Dirty Boots lights a wide ring and flashes at the
  feet. Sklaverei (Quincy, after Vollstandig) pulls threads of light along the ground into you for about 2.5 seconds,
  with a ring of light at your feet. Hakuren hitting a wall leaves a round spot of light there; that is intended.
- Known: the lights were tuned from drawn previews only, so night and day brightness still need judging in game.
