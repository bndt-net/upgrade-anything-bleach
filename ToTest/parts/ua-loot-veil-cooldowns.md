# Upgrade Arsenal: loot, veils, cooldowns, balance and Domains (2026-12-05)

Upgrade Arsenal patches 0033 to 0042 (`Pack/upgradearsenal/README.md`). The self-tests pass for every part below; none
of it has been played. Most important first.

## 1. Domain Pouch (new item, new roll)

- Clear a Domain (any difficulty), pick a set on the reward screen. Should see: a **Domain Pouch** in your inventory,
  its cloth in the Domain's colour with a gold charm; the tooltip names the Domain, difficulty and set, lists the odds
  and ends with "Use to open".
- Right-click it. Should see: shutter doors in front of you, the action bar reels `[ 3 | ? | 8 ]` spinning with
  ticking sounds for about a second, then the pieces one by one (a burst in their star colour and a bell; a chat line
  each). About 2 to 3 seconds in all.
- A carried relic in the pouch: JACKPOT title, the gold Idle Death Gamble burst and the fanfare.
  Quick way to see one: `/artifact pouch shrine_of_severance 8 open 0` (seed 0 holds a relic).
  `/artifact pouch <domain> <difficulty>` gives a pouch to try with.
- Right-click a second pouch while the first is opening: "Your other pouch is still opening", nothing used.
- Inventory full: the pouch, and any piece, lands at your feet.
- Log out in the middle of a roll and back in: everything left in the pouch is in your inventory.
- Failure: no pouch, a purple-black missing texture, the same colour for every Domain, pieces given all at once,
  a second pouch used up while the first opens, items lost on logout, a jackpot without a relic.

## 2. Domain clears (multiplayer, if possible)

- Two or more players. One dies during the trial, the others clear it. Should see: everyone, the dead one too, gets
  "Domain cleared ... +N renown" and the set choice. N: I 28, II 50, III 95, IV 150, V 205, VI 230, VII 275, VIII 320
  (a little more after New Game Plus).
- A player who still has this Domain's cooldown joins someone else's trial: they get the reward too (before, they got
  nothing). They still cannot start a trial there themselves until the cooldown ends (or with a Binding Vow Seal).
- A player who walks onto the floor while the trial runs is sealed in and gets the reward.
- The waves and the guardian drop nothing (no rotten flesh, no relic, no finger), only experience.
- Health: each extra player adds 80% of the solo health to every enemy and the guardian (x1.8 for two, x3.4 for four).
- Failure: a player left without the reward screen, renown missing, an item drop from a trial mob.

## 3. Technique cooldowns and balance

- Every technique and Hatsu move waits at least 0.5 s before it can be cast again, even right after a cooldown reset.
  Toggles (Ren, Zetsu, Gyo and the like) and "cast again to end" moves are not held back.
- The strongest kits (Projection, Dabura, Shizuku, Granite Blast, Star Rage, Disaster Flames, Gon, Copy, and lighter for
  Tides, Uvogin, Amber, Shrine, Straw Doll, Deadly Sentencing) cost more energy and wait 0.25 to 0.5 s longer on
  their short moves. The weakest damage kits (Limitless, Cat's Cradle, Cursed Spirit Manipulation, Jinichi, Black
  Bird, Hisoka, Angel, Ice Formation, Cursed Speech) cost less or recover sooner. Damage and range are unchanged.
- Failure: a move castable twice within half a second, a toggle that cannot be switched off quickly, a weak kit that
  still feels far behind, a strong one that still empties a mob in one burst.

## 4. Veils, walls and domes (looks)

- Geto (Cursed Spirit Manipulation), Spirit Wall: should look like a dark curtain of spirits and smoke around you, open
  at the top, standing on the ground. Before: a bright white-lilac hex shield centred at your chest.
- Feitan's Umbrella Shield, Netero's dome: their ground circles lie on the ground. Before: a ring cut through your waist.
- Pictures: `Pack/upgradearsenal/shots/spirit_wall_*`, `feitan_shield_*`.
- Failure: the wall covering the first-person view, a ring at waist height, the effect not following you.

## 5. Juzo's curtain (Jujutsu menagerie)

- The curtain stands while its three stakes stand. Hit a stake or shoot it with an arrow: it shatters (no drop), and
  with all three gone the curtain falls. Before: the stakes could not be hit at all.

## 6. Loot

- Loot chests are per player: two players opening the same chest get their own rolls; Greed Island cards are part of
  each player's own roll (before, one listener put cards into the shared chest).
- Fingers, relics, Six Eyes pieces, boss weapons and Titan fluid drop 14% less often (numbers in the README).
