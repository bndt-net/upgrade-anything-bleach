# To test: audit findings (4 December 2026)

The audit only read the code. No fix was made from it, so there is no audit fix to play. Each item below is a defect the code says is there (re-checked against the code on 4 December); playing it confirms it or rules it out. "Failure" means the defect is real. Use a test world with cheats. Quests show in the pack's quest screen, or in the Soul Reaper's Handbook without the pack.

## 1. Mastery of the Mask cannot be finished

- Get there: a Visored who has finished Visored and Garganta (real kills are needed for the chapter 4 and 5 quests; `/bleach stage 4` alone does not finish them).
- Kill 10 Hollows with the mask on, until the first "mask mastery" message.
- Expect: The Mask Holds completes and Mastery of the Mask shows 1 of 60.
- Failure: Mastery of the Mask shows 0 of 60. Only 60 mastery seconds exist and the first one is spent on The Mask Holds, so it can never pass 59.

## 2. The summoning circle pays back its own offering

- Get there: build a Summoning Circle (brazier in the middle of a 5x5, bone blocks touching it, a Spirit Lantern on each corner). `/give @s bleachmod:vasto_core`.
- Use the Vasto Core on the brazier and kill the Vasto Lorde that comes. Note spirit XP and Kan before and after with `/bleach info`.
- Expect: a summoned Hollow pays little or nothing.
- Failure: it drops a Vasto Core again, with full spirit XP, Kan and Garganta Shards, so one core repeats forever. A summoned Horned Hollow dropping a Hollow Mask each time is the same defect.

## 3. Privaron Espada come out of the circle

- Get there: the same circle. `/give @s bleachmod:adjuchas_fang 16`.
- Offer 2 Adjuchas Fangs, several times (about 3 summons in 8 can be a Privaron).
- Expect: only Adjuchas appear.
- Failure: Cirucci, Dordoni or Gantenbainne appears. If one does, kill it, then come back a real day later: a Privaron standing at the circle again is the second half of the defect.

## 4. Recall Talisman bound inside the Dangai

- Get there: `/give @s bleachmod:recall_talisman`, open a Senkaimon and step into the Dangai.
- Sneak and use the talisman inside the Dangai. Finish the crossing, then use the talisman in the Overworld.
- Expect: binding is refused in the Dangai.
- Failure: it binds there, and the recall drops you back in the Dangai with no crossing running. Do this in creative so you can leave.

## 5. Quest book on a path other than Soul Reaper

- Get there: new player, `/bleach path quincy` (then again with `fullbringer`).
- Play to level 10 or so, then travel to Soul Society and Hueco Mundo.
- Expect: The Gate Between Worlds, Rukongai and Garganta can be completed.
- Failure: A Blade of Your Own never completes (it needs an Asauchi), so chapters 3, 4, 8, 9 and 14 stay locked: 42 of 111 quests.

## 6. Every Blend loses a tea drunk too early

- Get there: new player. `/give @s bleachmod:cup_of_green_tea 2`.
- Drink one cup before The First Pot is complete. Finish The First Pot, then drink the second cup.
- Expect: the green tea line of Every Blend ticks.
- Failure: it stays empty. Each blend counts once per player, ever, so that player can never finish the quest.

## 7. Bandage and Hilt Wrap Blank share a recipe; Bokken and the wooden sword too

- Put 2 Spirit Thread in a crafting grid. Then put plank, plank, stick in one column.
- Expect: each item can be crafted.
- Failure: only one result shows for each (Bandage or Hilt Wrap Blank; Bokken or Wooden Sword) and the other cannot be made. Note which one wins in the pack.

## 8. The pack's boss setting does not reach Espada, Privaron or Arrancar

- Get there: in the mod's balance config set `npcHealth` to 2.0 and restart. `/summon bleachmod:captain_byakuya` and `/summon bleachmod:espada_grimmjow`.
- Read each one's health (boss bar, or `/data get entity @e[type=bleachmod:espada_grimmjow,limit=1] Health`), and compare with `npcHealth` at 1.0.
- Expect: both double.
- Failure: the captain doubles and the Espada does not (it follows `hollowHealth` instead).

## 9. A second sword releases Bankai at once

- Get there: `/bleach stage 3`, `/give @s bleachmod:asauchi`, and imprint the new Asauchi until it becomes a Zanpakuto.
- Try Shikai and Bankai with the new sword.
- Expect (your call): a new sword has to earn its releases.
- Failure: both release at once, because the unlock is kept on the player and not on the sword.

## 10. Meditation Mat makes Jinzen free

- Get there: `/bleach level 7`, `/give @s bleachmod:meditation_mat`, hold an Asauchi.
- Do Jinzen on the mat for two minutes and watch the Reiatsu bar.
- Expect: Reiatsu falls and Jinzen ends when it runs out.
- Failure: the bar holds or rises, so Imprint grows while away from the keyboard.

## 11. Espada Sigil 5 stops starvation, drowning and poison

- Get there: survival, `/give @s bleachmod:espada_sigil_5`, put it in a charm slot.
- Stay under water until the bubbles are gone; then `/effect give @s minecraft:poison 30`.
- Expect: you lose health.
- Failure: health never drops (every hit under 3 damage is cancelled, whatever its cause).

## 12. The Proving Pit pays twice

- Get there: a Proving Pit, 15 Kan, `/bleach info` before ringing the gong for tier I.
- Clear tier I and read `/bleach info` again.
- Expect: the clear reward only (35 Kan, or 70 on the first clear of the day, and one tier 1 XP payment).
- Failure: spirit XP and XP orbs also came from every Hollow killed in the pit.

## 13. A repeat Privaron kill pays more than the first

- Get there: `/summon bleachmod:privaron_dordoni`, kill it, note the XP gained with `/bleach info`; summon and kill it again the same day.
- Expect: the second kill pays less.
- Failure: the first pays 250 and the second 375 (before multipliers).

## 14. The Las Noches vault can be looted again and again

- Get there: Hueco Mundo, `/locate structure bleachmod:las_noches`, `/give @s bleachmod:exile_key`.
- Open the vault seal with the key. Check the key is still in your hand, then locate the next Las Noches and open its vault with the same key.
- Expect (your call): one key, one vault.
- Failure: the key is never used up and another fortress is about 96 chunks away, each with a Hogyoku vault.

## 15. What the Vault Keeps on a server (needs two players)

- Both players have the quest open and a Hogyoku. One opens the vault seal.
- Expect: both complete the quest.
- Failure: only the player who opened the seal gets credit, and the seal cannot be opened again.
