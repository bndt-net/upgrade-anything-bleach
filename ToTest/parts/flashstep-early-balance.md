# Flash steps at any height, a stronger early game, the 0.5 s cooldown floor

Combat lane, 2026-12-05. The code compiles and the game tests pass (six new ones place a player next to a ledge, a
drop, a wall, a lava pool, solid stone and in mid-jump, and check where the step lands). **Nothing here has been played
in the game.** Numbers and reasons: `Design/Balance.md` section 16.

Use a survival world with cheats; get each path to stage 1 (Soul Reaper with a
sealed sword, Quincy with the Cross, Fullbringer with the Focus, Hollow).

## 1. Flash steps go up and down (riskiest)

Shunpo (Soul Reaper), Hirenkyaku (Quincy), Bringer Light (Fullbringer), Lunge and Sonido (Hollow) all follow one rule now.
Try each on the flash-step key (B):

- Look level at a ledge one, two and three blocks high a few blocks ahead. Should see: you land on top of it.
- Stand on a ledge two to five blocks high and look level off it. Should see: you land on the ground below, the full
  distance away, with no fall damage.
- Look a little down while walking on flat or hilly ground. Should see: the step still goes nearly its full length (it
  used to refuse with "No room to flash step").
- Look at a tall wall (five blocks or more) a few blocks away. Should see: you stop just in front of it.
- Look over a lava pool, a cactus patch, a campfire or a cliff into a deep ravine. Should see: you stop short of it.
- Stand in a one-block-wide hole or face solid stone from up close. Should see "Nowhere to stand within reach of a step"
  and no Reiatsu taken.
- Jump, then step forward over flat ground: you land on the ground. Jump off a high tower and step: you may still end
  in the air (the old air step), never over the void in the End.
- Failure: ending inside a block (suffocation damage, pushed out sideways); passing through a wall or a floor into a
  room or a cave on the other side; landing in lava or fire; a step that refuses on open ground; a noticeable freeze on
  pressing the key; falling damage after a step down.

The dashes and leaps that use the same rule: Senka, Rushing Cut (Zangetsu Shikai), Flash Sting (Suzumebachi),
Scaffold Rush (Cross of Scaffold), Pounce (Hollow stage 2), Dirty Kick (Dirty Boots). Use them at a foe standing on a
ledge or below you. Should see: you land on the footing next to it. Failure: as above.

## 2. The early game hits harder

- Soul Reaper, stage 1: Byakurai, Zanjutsu Cut and Senka about 13 each now (Byakurai was 9.6), Byakurai and Senka cost
  8 Reiatsu. A zombie (20 health) should drop to two of them.
- Quincy: a full-draw arrow about 8.6 (was 7.5); Pfeil Burst three arrows of about 4.3.
- Fullbringer: Dirty Boots about 12.8 in a ring (16 on dirt), Bringer Blast costs 10, Soul Pull 11.8 for 8.
- Hollow: Rend about 10.7 for 6 Reiatsu (was 6.4 for 8), Acid Spit 8.6 plus poison, the Roar 5.4.
- The Asauchi swings for 6.42 + 1 (was 5.35 + 1): a little above an iron sword.
- Every technique grows 2.5% a spirit level up to level 10 (x 1.25), then stays. At level 10 Byakurai should deal about
  16. The Quincy's drawn arrows do not grow this way (they are its basic attack).
- Empowered strikes and the guard now reach their top (+120%, 60%) at level 30 instead of 50. The message when turning
  strikes on shows the bonus: about +60% at level 10, +90% at 20.
- Failure: a move that deals its old number; a technique that deals far more than the numbers above (for example 25 or
  more from Byakurai at level 5); damage that changes between Survival and Creative for the same level.

## 3. Nothing fires faster than 0.5 s

- Bringer Light: press B as fast as possible. Should see: a step every half second at most (was 0.4 s). The move slot's
  cooldown shade should show it.
- With skill-tree nodes or a menuki that shorten Shunpo or technique cooldowns, a cooldown never shows under half a
  second.
- Failure: two steps or two techniques of one kind inside half a second; a move slot that shows no cooldown for a move
  that has one.

## 4. Nothing else moved

- Shikai, Bankai, Vollstandig, Completed Fullbring and Resurreccion cost, last and hit as before; only techniques at
  level 10 and up are x 1.25 (so a Getsuga at level 20 deals about 18.7 instead of 15).
- Failure: a form that drains faster or a form technique far above that.
