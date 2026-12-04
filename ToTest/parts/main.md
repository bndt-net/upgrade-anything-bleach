# Pack integration, terrain marks, far terrain (main Bleach session)

From the session "Bleach Minecraft mod". Everything here was built for preview 3 or found today and has only been
checked by automated runs (compile, game tests on a server with no player, one bot flight for the far terrain).
Nobody has played it. Structure spacing has its own file, `structure-spacing.md`. The power keys and the role roll are
in `key-wiring.md` and `create-style-multiblock.md` and are not repeated here.

Use a creative world with cheats on. Bleach items are in the Bleach creative tab.

## 1. Far terrain (Distant Horizons) needs about three minutes of standing still

- Get there: a new world, render distance as the pack sets it.
- Do: fly fast in one direction for two minutes, then stop and stand still for **four minutes**. Watch the horizon.
- Should happen: while you fly, only the normal chunks around you exist and the far distance is empty or fog. After
  you stop, nothing changes for two to three minutes (the game is still finishing the chunks around you), then far
  low-detail terrain rises piece by piece out to the horizon.
- Failure: still no far terrain after five minutes of standing still, or far terrain that never appears in a second
  world opened without restarting the game. Note the time you stopped and keep `logs/latest.log`.
- Judge: if a three-minute wait is too long for you, say so. It is Distant Horizons' own behaviour; its settings can
  trade frame rate for a faster build.

## 2. Techniques mark the world

- Get there: an open field with some trees and a hillside, away from anything you want to keep. Take Hyorinmaru,
  Sode no Shirayuki, Zangetsu, Ryujin Jakka, Senbonzakura, Suzumebachi, Shinso and Zabimaru from the creative tab.
- Do: release each one and use its technique on the ground, on a wall and on trees.
- Should happen: Hyorinmaru freezes the ground and raises ice spikes that break by themselves after a while;
  its Bankai raises a field of ice and a pillar. Sode no Shirayuki raises columns and ridges. Getsuga Tensho gouges
  ground and walls. Ryujin Jakka scorches, melts and turns sand to glass. Senbonzakura shreds leaves and grass and
  leaves petals. The others leave craters, bores and chips. Nothing drops as an item.
- Failure: a chest, bedrock, obsidian or a block of a Bleach structure is damaged; ice that never goes away; blocks
  dropping as items; a clear frame-rate drop while a mark is made; a mark far bigger than the attack looked.
- Then: `/gamerule bleachmod:zanpakuto_terrain false` and repeat two of them. Should happen: no mark at all, the
  attack still hits mobs.

## 3. Bleach quests inside the pack's quest screen

- Get there: awaken with the Reiatsu card (K), then open the pack's quest screen.
- Do: find the Bleach path. Finish one or two early steps (the first Handbook quests), claim them, close and reopen
  the world, look again.
- Should happen: one Bleach path with the Handbook's quests; progress moves as you play; a claim pays Kan and XP
  once (10 Kan and 20 XP at the lowest tier, more further on). Only the pack's tracker and pop-ups show; Bleach's
  own tracker and toasts stay away.
- Failure: two trackers or two pop-ups for the same quest; a reward paid twice (claim, relog, claim again); a
  finished quest that cannot be claimed; the Bleach path missing.

## 4. Reiatsu in the pack's energy display

- Get there: awakened with Reiatsu, a Zanpakuto in hand.
- Do: look at the pack's energy cluster on the HUD. Use a technique, wait, release Shikai.
- Should happen: Reiatsu is drawn where the pack draws its other energies, with your form and level and the four
  technique slots. It drains when you use a technique and refills. Bleach's own bar is not drawn as well.
- Also try: a Quincy and a Fullbringer. Each has a bar too.
- Failure: two Reiatsu bars; no bar; numbers that do not move; the bar drawn over another part of the HUD.

## 5. Charm slots in the inventory

- Get there: survival or creative inventory (E). Take two or three charms from the Bleach creative tab.
- Do: press the small toggle beside the player preview. Put charms in, take them out, shift-click them, close and
  reopen the inventory, die and respawn.
- Should happen: the armour column swaps for three charm slots with a faint picture showing which charm goes
  where. A charm works while it sits in its slot. The toggle swaps back to armour.
- Failure: a charm lost or doubled; a charm accepted in the wrong slot; armour vanishing after the swap; the
  toggle hidden under another mod's button (several inventory mods are new in the pack: say which screen).

## 6. The Reiatsu card alone does not draw Hollows

- Get there: a new player (or after a reset), night time, near a Hollow den.
- Do: pick the Reiatsu card on the Awaken screen and do nothing else. Walk around Hollows.
- Should happen: you have spirit power but no discipline yet (not a Soul Reaper, Quincy or Fullbringer), and
  Hollows do not come for you because of it.
- Failure: you are made a Soul Reaper at once, or Hollows hunt a card-only player the way they hunt a Soul Reaper.

## 7. Held weapons as 3D models

- Get there: creative tab, every Zanpakuto and release form, the Quincy bows, the Asauchi.
- Do: hold each in first person and third person (F5), swing, drop one on the ground, put one in an item frame.
- Should happen: a sword of real length sitting in the hand, the edge forward. Senbonzakura's petals, Hakka no
  Togame's mist and Ryujin Jakka's flames move and are bright from every side, also at night.
- Failure: a sword through the arm or pointing backwards, a flat picture instead of a model, a glowing part that
  is dark from one side, a purple-and-black model. Name the item.

## 8. The mod's own sounds

- Do: stand near a Hollow, a Menos, an Adjuchas and a Vasto Lorde (spawn eggs). Release a Zanpakuto, use a slash,
  an ice technique, a fire technique, Senbonzakura, a Cero (let a Menos fire) and flash step.
- Should happen: each has its own sound. No Hollow sounds like a ghast any more.
- Failure: silence where a sound belongs, a sound far too loud or harsh, a sound that keeps looping, a "missing
  sound" line in the log. All 110 sounds are synthesized; say which ones are unpleasant.

## 9. One boss bar per boss

- Do: spawn a captain or an Espada, and then a second boss next to it. Fight, walk away, come back.
- Should happen: one long plain bar per boss with its name; the bar goes when the boss dies or you leave.
- Failure: two bars for one boss, a bar that stays after the boss is gone, bars stacked over the HUD.

## 10. Bleach loot only in Bleach places

- Do: open chests in two or three Bleach structures (`/locate structure bleachmod:urahara_shop` and others) and
  in a few Upgrade Arsenal and vanilla structures.
- Should happen: Bleach chests hold Bleach and vanilla items only. No Asauchi or other Bleach item in an Upgrade
  Arsenal or vanilla chest.
- Failure: a Bleach item outside a Bleach structure, or another mod's item in a Bleach chest. Name both.

## 11. Handbook build pages

- Do: open the Soul Reaper Handbook at a page that shows something to build (the Senkaimon gate is one).
- Should happen: a small 3D scene that builds the thing step by step, with a view of the finished whole.
- Failure: an empty box, blocks in the wrong place, a crash or freeze when the page opens.

## 12. A refused path switch costs nothing

- Do: as a Soul Reaper, use a Quincy Cross; use a Memento as well.
- Should happen: the switch is refused and the item stays in your hand.
- Failure: the item is used up although nothing changed.
