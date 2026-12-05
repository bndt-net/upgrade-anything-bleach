# Fullbringer rework, one set of keys, no Hollow mask item (Combat lane, 2026-12-05)

Nobody has played any of this. Checked: the mod compiles; the game-test server ran (61 of 62 pass; the one failure is a
skill-tree check, `unawakened_purchase_refused`, in code this session did not touch). The key tables are in
`Design/Paths.md`, "Keys by role"; the numbers in `Design/Balance.md`, "Balance pass".

This replaces the Fullbringer, Quincy and Hollow parts of `key-powers.md` where they speak of Sneak or "set II".

Setup: `/bleach path fullbringer` (or quincy, hollow), `/bleach stage 1..4`. Test in Survival: Creative makes things
free. The pack HUD's four move slots must always name what the key does right now.

## 1. Only a Soul Reaper has ability set II

- As a Quincy, Fullbringer or Hollow, tap Sneak. Nothing switches: no "Ability set II" line, no "II" mark on the HUD,
  the four slots stay as they were. Sneak only crouches.
- As a Soul Reaper, a tap of Sneak still switches set I and II (second technique, Bakudo, the mask at stage 4).
- Failure: any path but Soul Reaper showing "II", or a key doing something the HUD slot does not name.

## 2. Fullbringer

1. Stage 1. Chat names your Fullbring once ("Your Fullbring: ..."). Z Dirty Boots (stomp; stand on dirt or sand and it
   hits harder), V Bringer Blast, N Soul Pull (look at a block within 10), B Bringer Light.
2. Bringer Light should feel fast: 8 blocks, about two steps a second, 3 steps in the air, 4 Reiatsu. You also jump
   about two blocks high and take no fall damage under 10 blocks.
3. Sneak and use (right click) the Focus: the next Fullbring, named in chat. Three in all: Cross of Scaffold, Brazo
   Derecha de Gigante, Dirty Boots. At stage 2 or more this empties the Reiatsu bar; in a form it is refused.
4. Stage 2. Z puts Clad Fullbring on; Z again takes it off. Out of the form V and N are still Bringer Blast and Soul
   Pull. In the form they are your Fullbring's:
   - Cross of Scaffold: V a blade crescent, N Scaffold Rush (a step of 8 blocks that cuts everything it passes).
   - Brazo Derecha de Gigante: V El Directo (a short wind-up, then a line 12 blocks long), N La Muerte (a crater).
   - Dirty Boots: V Dirty Kick (needs a foe in sight within 10: you leap to it and kick it away), N the stomp.
     Bringer Light costs 3 and goes further.
5. Stage 3. The form is Completed Fullbring: the same keys hit harder and cost more (the HUD slot shows the cost).
   The Scaffold crescent now pierces. With Cross of Scaffold, hits give a little Reiatsu back.
6. Stage 4 (new; reached by killing the Horned Hollow at level 40). The stage is named True Fullbring; the Completed
   form is stronger again (Bringer Light 12 blocks).
7. Compare with a Shikai and a Bankai on the Training Dummy: a form's V should land near Getsuga Tensho (stage 2) and
   Black Getsuga (stage 3).

Failure: a form whose V and N are the same for two different Fullbrings; a move that costs something other than the HUD
shows; Dirty Kick moving you with no target; the Fullbring changing on its own after a relog or a death; the last quest
of the Fullbringer chapter ("La Muerte" three times) not counting the N move of a Completed form of another Fullbring.

## 3. Quincy (one set)

- Z draws the bow. From stage 3, Z again with the bow in hand enters Vollständig, and again leaves it.
- V: Pfeil Burst (stage 1), Licht Regen (stage 2 and up). Hold a Seele Schneider in the main hand: V is its slash.
- N: Blut Vene (Heizen below level 20). In Vollständig N is Sankt Zwinger; Blut Vene is still on the guard key.
- Stage 4: entering Vollständig starts Sklaverei by itself (a second line, the Sklaverei effect), once a minute.
- Licht Regen at point-blank range on the dummy: about 26 in all (it was 51), 51 in Vollständig.
- Failure: no way to reach Vollständig or to leave it; Sklaverei never starting at stage 4.

## 4. Hollow (one set, and no mask item)

- A new Hollow (role roll, Broken Chain, or `/bleach path hollow`) gets no item. Every key works with an empty
  inventory. A Bound Mask from an older save disappears from the inventory within a second (in Creative it stays).
- Stage 1: Z Roar, V Rend, B Lunge, N Acid Spit. Stage 2: V Cero, N Pounce.
- Stage 3: Z draws the Sealed Blade. Bare fist: V is Bala. Blade drawn: V is Cero. N Hierro, B Sonído.
  Right click with the blade: Cero Doble. Sneak and right click: Descorrer (a Garganta).
- Stage 4: Z with the blade in hand is Resurrección; Z again ends it. In it V is Gran Rey Cero and N is Bala.
- Failure: "Without your Bound Mask..." ever appearing; the worn mask on the face missing; no way to do Descorrer.

## 5. Balance pass

Dummy checks: Zanjutsu Cut costs 8; Flame Wave about 13; Shunko (Jakuho Raikoben's second) about 21; Pfeil Burst
costs 8 for about 11; Bala costs 6. Fang Necklace on a Hollow: +2 on each sword blow, but only +2 on a whole Licht
Regen volley.
