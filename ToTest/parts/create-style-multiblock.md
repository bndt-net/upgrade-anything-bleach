# To test: roles, roll, skill tree, previews, keys, effects (4 December 2026)

Nothing below has been played. All of it needs the rebuilt Bleach jar and the rebuilt Upgrade Arsenal jar together. Pack keys named here are the defaults: Z release, V technique, B step, N mask, M cast selected, K skill tree, R empowered hits.

## 1. The pack starts with the new jars

- Start the rebuilt pack and reach the title screen.
- Expect: no error screen. "Default Options" is in the Mods list (new mod, never loaded in this pack before).
- In the log, one line each: "optional hooks linked [...], missing [...]" and "Upgrade Arsenal client hooks: keys ..., spare ..., hud ...".
- Failure: a crash, a missing-class error, or anything listed under "missing" in those two lines.

## 2. Rolling a Bleach role

- New player, press K, pick the Reiatsu card.
- Expect: the card text says the role is rolled and names Soul Reaper, Fullbringer, Quincy and Hollow. The names spin and land on one role with "N% of awakenings". You get that role's item (bound Asauchi, Fullbring Focus, Quincy Cross or Bound Mask) and one Fate Die.
- Try with a full inventory: the item drops at your feet.
- Log out during the spin and back in: the role is kept, nothing rolls twice.
- Failure: no spin, no item, two roles, or a role with no item (a rolled Hollow has no mask until the Hollow attacks are built: see 20).

## 3. Fate Die on a Bleach role

- Use the Fate Die once (one click, no confirm; this is intended).
- Expect: a different role every time. The old role's items are gone, also from charm slots. Spirit level and XP are kept. You are at stage 1 with a full pool, Bleach skill points refunded, the new item given, the spin plays, one die used.
- Use it during a spin: refused, die kept.
- Failure: the same role again, old items left behind, level lost, or the die used up with no reroll.

## 4. `/arsenal reset` and the switch items on a Reiatsu player

- `/arsenal reset <player>` on a player of each Bleach role. Also try a Cursed Womb or Hunter's Awakening.
- Expect: K offers every path again, the HUD stops showing Reiatsu, the role's items are gone (Cross, Focus, bound swords, Bound Mask), spirit level kept. Picking Reiatsu again rolls a fresh role.
- `/arsenal reset` on a cursed energy, pact or Nen player: works as before.
- Failure: Reiatsu comes straight back, or the player keeps an item that lets them take the same role without rolling.

## 5. `/bleach` commands and the pack stay in step

- Take the Reiatsu card, then `/bleach reset`. Repeat with `/bleach path none` and `/bleach stage 0`.
- Expect: K and the HUD no longer show Reiatsu, the pack's own paths are offered, and relogging does not roll a new role.
- As a fresh Human: `/bleach path quincy`. The pack HUD and K switch to Reiatsu without relogging.
- Failure: the pack still says Reiatsu after a Bleach reset, or a new role appears at next login.

## 6. Every player-shaped NPC wears its own skin

- Find or spawn Scouts, Kin residents, Attack on Titan and Hunter x Hunter arc characters, and the Jujutsu Kaisen NPCs (Yuji, Megumi, Gojo, Panda, Todo, Maki).
- Expect: each has its own skin, never Steve. Women residents have slim arms. Held items sit in the hand. Jujutsu NPCs show their hair pieces, Panda's ears, and Gojo switches to his unveiled look in a fight. The hearts line still shows under a resident's name.
- Failure: Steve skin, an invisible or untextured body, arms or held items in the wrong place.

## 7. Compendium previews

- Open the Compendium. Look at the King White Stag Beetle, each Attack on Titan ally, and several item pages (Jujutsu High Flag, Hunter License, a sword, a block).
- Expect: the beetle stands upright. Each ally shows its own skin and its own health (Erwin 70, Levi 64, Historia 30). Items stand upright in the middle of the box, turn steadily, and are never cut off.
- Flip through the whole Bestiary once.
- Failure: any mob or item that is tilted, lying on the floor of the box, cut off, far too big, or upside down. Note which page.

## 8. Creative tabs and tooltip labels by series

- Open the creative inventory.
- Expect: four tabs after the vanilla ones, "Shonen Awakening: JJK", "HxH", "AOT", "Arsenal", each item in exactly one. No "Upgrade Arsenal" tab.
- Hover items: the last italic line reads the series ("Shonen Awakening: AOT" and so on). Bleach items read "Shonen Awakening: Bleach", with no creative-tab line above it. In the search tab the label shows once, not twice.
- Failure: an item in the wrong series (tell me which), an item missing from every tab, or a doubled label.

## 9. Bleach skill tree

- As a Bleach player press K.
- Expect: it looks like the pack's skill tree. Two tabs only: "COMMON TREE x/y" and "<YOUR ROLE> BRANCH x/y". A player with no role sees only the common tree. Tab switches between them. Pan, zoom, learn a node, reset.
- In Creative: every role's branch shows and every node can be bought for free.
- Failure: another role's branch showing in Survival, tabs wider than the panel, text over text, nodes drawn outside the tree area.

## 10. Every attack in Creative

- Creative, any role. Hold a Quincy Cross: Z draws the bow, sneak+Z Vollständig, V Sklaverei, sneak+V with the bow Licht Regen, B Hirenkyaku, N Blut Vene.
- Hold the Fullbring Focus: Z cycles Clad, Completed, off; V differs in each form; sneak+V at dirt is Soul Pull; B Bringer Light.
- Expect: no Reiatsu cost, no stage locks. Switching hotbar slot ends a borrowed form at once. Going back to Survival ends anything your stage has not earned. The quest book counts nothing from borrowed attacks.
- Survival players of each role: everything exactly as before.
- Failure: a "locked" or "not enough Reiatsu" message in Creative, a borrowed form that stays in Survival, or quest progress from Creative.

## 11. Empowered hits (R)

- Press R, then hit a mob, as: a Soul Reaper (bare hand and holding a Shikai sword), a masked Soul Reaper, a Quincy, a Fullbringer, a Nen user, a Heaven's Pact user, a cursed energy user.
- Expect: a small quick effect on the mob's near side, different per power: crescent nick in your sword's colour, black and red when masked, a five-point cross for Quincy, a green hexagon for Fullbringer, a flare in the Nen type's colour, a pale dust burst for the pact. No flash, no freeze. Other players see it.
- Failure: a Getsuga-sized effect on every punch, the effect inside the mob's body, lag when spamming hits, or no effect.

## 12. Bleach on the pack's keys

- Options > Controls: no Bleach key group. The pack's group is called "Shonen Awakening" and its keys are named for any power ("Power: Move 1" and so on).
- As a Bleach player: Z releases, V technique (sneak+V the second), B step, N mask (Blut Vene for a Quincy), M technique, K the Bleach skill tree, Left Alt the technique wheel.
- Rebind "Power: Move 1": the Bleach release moves with it and the HUD key caps follow.
- Bleach no longer moves any other mod's keys by itself: bind another mod to Z, restart, and it must still be on Z.
- Failure: two actions on one key press, a key that does nothing, or a binding that changed without you.

## 13. Other mods' key defaults (fresh install only)

- On a fresh install of the rebuilt pack: JourneyMap full map is 0, minimap Ctrl+0, create waypoint F7; backpack `]`; voice chat F9. No red entry on any power key.
- O opens Artifacts, not the friends prompt. Sprint+B does not start the narrator.
- An existing install keeps its own keys.
- Failure: a red clash on Z, V, B, N, M, H, J, K, R, `[` or Left Alt in a fresh install.

## 14. Mouse clicks: charm slots, quest book, build view

- Survival inventory: the charm toggle opens the slots; left-click places a carried charm, right-click works, shift-click equips. Same toggle in the creative inventory.
- Quest book and the multiblock build view: buttons, drag and the progress bar answer a left-click.
- Failure: a click that does nothing.

## 15. Hollow Mask on the face

- Put the Hollow Mask in the head slot; also Hollowfy with nothing on the head.
- Expect: a fitted mask on the face in first and third person, gone when the mask ends. In the hand and inventory it looks as before.
- Failure: a flat plate in front of the face, or the mask floating off the head.

## 16. Big moments

- Bankai, Hollowfication, Vollständig, a boss-tier Cero.
- Expect: a build-up, a hit (shake, flash, sound) and an aftermath, clearly bigger than a Shikai. Small abilities are not slowed down.
- Failure: doubled sounds, a freeze that feels like lag, or every small attack treated as a big one.

## 17. Bleach bosses in the pack

- Kill a Vasto Lorde or Espada a few times; kill one of the pack's own bosses.
- Expect: Bleach bosses give no guaranteed Greed Island card and no Void Shards, but still scale and give triple renown. The pack's own bosses drop as before.
- Failure: a guaranteed card from a Vasto Lorde, or a pack boss that lost its drops.

## 18. Spiritual pressure and friends

- As a strong released player stand near pack NPCs (Netero, Gojo, Scout recruits, Kin residents), your own summons, and a tamed wolf.
- Expect: none slowed, weakened or fleeing. Titans, curses and hostile mobs are still pressed.
- Failure: a friendly NPC or pet running away or slowed.

## 19. Two powers at once (Creative and operators)

- Creative player with cursed energy binds an Asauchi.
- Expect: they can use the sword, the pack still reports cursed energy only, and one key press fires one action.
- Holding cursed energy in Survival: try a Quincy Cross (refused), then right-click an old bound Asauchi within 10 s: nothing happens. Try the Cross again within 10 s: it switches.

## 20. Hollow role: becoming one

- Roll many times: Hollow comes up about one time in five, and a rolled Hollow gets a Bound Mask. `/bleach path hollow`, then `/bleach`: path "Hollow", stage "Hollow"; `/bleach stage 3` shows "Arrancar".
- The other way in, as a Survival Human: find a Broken Chain (always in a Soul Burial Ground chest; sometimes in a Menos Pit or Hollow Den chest), use it, and kill any Hollow within 60 s.
- Expect: you become a Hollow, the chain is used up, the Bound Mask is given and the mask effect plays.
- Let the 60 s run out: 6 damage (never kills you), the chain stays and shows a 5-minute cooldown. Logging out during the trial gives no penalty.
- In the pack, holding another power: the chain refuses first; a second use within 10 s confirms the switch.
- Existing Soul Reaper, Quincy and Fullbringer saves load unchanged.
- Failure: no mask given, the chain lost on a failed trial, or a death from the trial.

## 21. Hollow role: attacks by stage

The Bound Mask must be carried (inventory or charm slot) for any key to work. Use `/bleach stage N` and the flag commands to move between stages.

- Stage 1 (Hollow): empty-hand claws hit for 6. V is Rend (a short cone in front), B is Lunge (costs double in the air). Put the mask in a chest: the keys refuse.
- Kill Hollows: Reiatsu and health come back and a "Devoured +N (total)" line shows. At 30 points and spirit level 10 you reach stage 2 (Adjuchas).
- Empty-hand use on a Plus soul eats it (+1 point and XP). Refused in Soul Society. A Hollow cannot perform Konso.
- Stage 2: V is Cero, sneak+V is Rend, claws hit for 8.
- Stage 3 (Arrancar, after killing a Vasto Lorde): the mask breaks with an effect and a chat line, and the item now shows as "Mask Remnant". Z draws the Sealed Blade into an empty slot and it vanishes when you switch away; claws stop while it is held. Sneak+V is Bala (fast small shots), B is Sonído, sneak+B is Descorrer (opens a Garganta rift; refunded when there is no room), N is Hierro.
- Hierro: melee blows and arrows hurt 40% less; fire, explosions, falls and magic are not reduced. While it is on there is no Cero and no Sonído. Turning on the Guard stance ends Hierro, and the other way round.
- Stage 4: sneak+Z with the blade in hand enters Resurrección. The blade is used up, claws hit for 15, you get armour and speed, and Reiatsu drains with no regeneration. V is now Gran Rey Cero: it takes 4 health, roots you for 1.5 s, then leaves a large crater. Z alone does nothing in the form; running out of Reiatsu or dying ends it.
- Death keeps the Bound Mask (back on respawn) and drops no Sealed Blade.
- Creative: holding the Bound Mask gives the stage-2 keys, holding the Sealed Blade gives the stage-4 keys, all free. Switching the held item ends a borrowed form.
- Failure: a key that does nothing with the mask carried, a Sealed Blade left in the inventory or dropped on death, Hierro and Cero working together, or Resurrección that never ends.
- Known limit: a Bound Mask kept in a charm slot keeps its whole-mask look at stage 3 until it is moved to the inventory once.

## 22. Hollow role: HUD, skill branch and quests

- Pack HUD as a stage-1 Hollow carrying the mask: "Hollow · Devoured n/30" with a bone-white bar; the move slots show Rend and Lunge. Drop the mask: the slots turn unusable.
- Stage 2 reads "Adjuchas" and holding sneak changes the Cero slot to Rend. Stage 3 reads "Arrancar" and shows Sealed Blade, Cero (sneak: Bala), Sonído (sneak: Descorrer) and Hierro. In Resurrección the bar turns red, the label reads "Resurrección: Released" and a red edge pulses on screen.
- Stance tags read HOLLOW STRIKE / REIATSU GUARD / PESQUISA in red.
- Skill tree (K) as a Survival Hollow: two tabs, "COMMON TREE x/y" and "HOLLOW BRANCH x/y", nine nodes with their own icons and a red broken-mask seal. In Creative: five tabs in one row, keys 1 to 5 each open one.
- Try the nodes: Devourer (more back from a meal), High-Speed Regeneration (heals after 5 s unhurt), Gonzui (stronger blows and cheaper Cero for 8 s after a meal), Descorrer cooldown halved.
- Quest screen: a side chapter "The Hollow Road" with 11 quests. "The Chain Breaks" completes at once for a Hollow. Then: devour 5, Rend 20, reach Adjuchas, Cero 10, reach Arrancar, Sonído 25, take 30 blows under Hierro, open a rift with Descorrer (a Garganta Shard must not count), enter Resurrección (chapter end, doubled reward), fire 3 Gran Rey Cero.
- Failure: a Soul Reaper stage name on a Hollow ("Shikai", "Bankai"), a missing icon (purple and black square), tabs that overflow the panel, a quest that advances for another role or from unearned Creative attacks.
- Known limits: the HUD cannot show Hierro as on, and technique cooldowns do not show on the slots (same as Quincy and Fullbringer).

## 23. Hollow role: the world reacts

- Stage 1: lesser Hollows still hunt you. Stage 2 and up: tier 1 and 2 Hollows ignore you, even next to you; hit one and it fights back. Adjuchas-class Hollows, Arrancar and Espada still attack.
- Plus souls run from a Hollow player within about 12 blocks (not from one in Creative).
- Soul Reaper NPCs attack a Hollow player on sight and call the others; Jidanbo attacks one at his gate whatever their rank.
- Senkaimon: a Hollow passes any open gate without a Reishi Converter and always falls into the Dangai, even with a Hell Butterfly. A Quincy without a converter is still pushed back.
- Descorrer is refused in the sealed Arcs dimension.
- Failure: a friendly shop or quest NPC turning hostile, a lesser Hollow that never fights back when hit, or a Hollow arriving in Soul Society directly.

## 24. Hollow role: attack effects

Picture of every effect: `ModSource/tools/preview/hollow_path_vfx.png`.

- Lunge: a short red streak along the dash. Sonído: after-image slices and speed lines; the speed lines on screen show only for the player who stepped.
- Rend: three claw arcs at chest height, covering the range that actually hits.
- Bala: a thin red trail and a small star burst where it lands.
- Hierro: a steel sheen when turned on, and a plate with sparks and a clang on each blocked blow (check the clang is not too loud).
- Devouring: motes curve from the body into your chest, red for a Hollow and pale gold for a Plus soul.
- Broken Chain trial: chain links circle your chest, tighter and faster in three steps over the 60 s; on failure the links fall and break.
- Gran Rey Cero: a ringed charge at the eye, a heavy red-and-white beam, a dome blast with a big-moment card.
- Resurrección: a release burst with a pillar of light and a card, at the same scale as a Bankai; body plates appear after the burst and stay until the form ends.
- Empowered hit (R) as a Hollow: a dark red heart with a bone rim and a claw rake.
- Failure: an effect from another role (a Shunpo blur, a Blut Vene net), an effect far from the body, doubled sounds, or plates that stay after Resurrección ends.
- Known limit: Hierro has no lasting glow while it is on, only the turn-on sheen and the block plate.
