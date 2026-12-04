# Where the two mods meet

Fixes from a read-only audit of play across the Bleach mod and Upgrade Arsenal (2026-12-04, after
`v0.1.0-preview4`). Nobody has played any of this, and the new pack hooks have only been compiled. All of it needs
the pack; a Reiatsu player means a player whose power is one of the four Bleach roles.

## 1. Pack content opens to a Reiatsu player

- Get there: take any role (the Awaken screen, or `/bleach path quincy`), then raise the spirit level
  (`/bleach level 30`). Test the gates in survival: Creative skips some of them.
- Do: light a story arc frame and enter; open a Domain gate; look at a level goal in the pack's quest screen.
- Should happen: the level the pack shows and checks is your Bleach level counted in pack levels (spirit level 50
  at stage 4 is pack level 28), not 0. Arcs, Domain trials, the Hunter arena's top floors, veil walls and relic
  gates open at the level a sorcerer would need.
- Failure: a gate that still treats you as level 0, a gate that opens for a level 1 Reiatsu player, a sorcerer's
  gates changing at all.
- Known: New Game Plus still refuses a Reiatsu player ("This power belongs to another path"); the seal is kept.

## 2. Pack rewards pay spirit XP

- Do: finish a pack quest step, clear a town or a veil, hit the training doll.
- Should happen: where a sorcerer gets renown you get spirit XP, 3 for each point of renown.
- Failure: nothing paid; a kill paying twice (kills are paid by the Bleach mod alone, see 3).

## 3. Titans count

- Do: kill a Titan through the nape with a Zanpakuto.
- Should happen: spirit XP once when it starts to evaporate, and the quest "Blade against a giant" counts it.
- Failure: no XP, XP more than once for one Titan, XP for a Titan removed with `/kill`.

## 4. Spiritual pressure and pack mobs

- Do: at spirit level 20 with Shikai walk up to ordinary curses (a `curse_mourner`), then to a quest boss.
- Should happen: a 140-health curse is no longer slowed, weakened and scared off as if it were a zombie; weak
  grunts still are. Anything the pack treats as a boss is never slowed, scared or frozen solid by an ice technique.
- Also changed without the pack: plain vanilla monsters now feel pressure at all (they were rated 0 by a bug).
- Failure: a boss frozen in place, a strong curse fleeing, zombies ignoring a Bankai player.

## 5. Sight both ways

- Do: a sorcerer turns on Cursed Sight (J) near a Reiatsu player; a Reiatsu player turns on Reikaku near a
  sorcerer of level 20 or more.
- Should happen: the sorcerer sees an aura on the Reiatsu player about as strong as a sorcerer of the same
  standing, and none while that player sneaks. Reikaku reads the sorcerer as a real presence, not as nothing.
- Failure: no aura, an aura on a sneaking player, a level 30 sorcerer reading as "faint".

## 6. Titan form seals Bleach powers

- Do: a Reiatsu player who can shift becomes a Titan and presses Z, V, B, N.
- Should happen: "Your Reiatsu cannot reach through a Titan's body", the sealed sign on the HUD, released forms
  drop, Reiatsu stops regenerating. Everything returns when the form ends (up to half a second late).
- Failure: a Cero or a guard as a Titan; powers staying sealed after the form ends.

## 7. Friends are spared

- Do: fire a Cero or an area technique into a group with a pack recruit, a Kin resident, your own and another
  player's pet or shikigami.
- Should happen: only enemies are hurt. A pack character that has turned hostile is hurt like any enemy.
- Failure: a friend hurt by splash; an enemy that can no longer be hit by anything but a direct blow.

## 8. Death keeps your power

- Do: in survival die as a Soul Reaper with your bound Zanpakuto, and as a Quincy with the Cross, with charms on.
- Should happen: the sword, the Cross and the charms are back on you after respawn; everything else drops as
  usual. Another player's Zanpakuto you were carrying drops.
- Failure: the sword on the ground and a second one in the inventory; charms lost.

## 9. Recall Talisman

- Do: try to bind and to use it inside a story arc world, and within 16 blocks of a pack boss.
- Should happen: both refused with a message; elsewhere it works as before.
- Failure: leaving an arc or a boss fight with it.

## 10. Structures

- Do: use a pack technique that carves terrain (or TNT) on the Urahara Shop or a Seireitei building.
- Should happen: the blocks Bleach protects from its own Cero stay; the ground around still craters.
- Failure: a hole in a protected building; a pack technique that no longer carves anything anywhere.
