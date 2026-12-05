# Powers, looks and the role roll (2026-12-04, after `v0.1.0-preview4`)

Nothing here has been seen in the game. Both mods compile; the stage looks, the role emblems, the bow and the
attack poses were looked at in drawn pictures only (`ModSource/tools/preview/looks/`, `roles/`, `quincy_bow/`,
`anim/`). The roll reel needs a new Upgrade Arsenal jar in the pack. The four powers on every key have their own
list: `key-powers.md`.

Useful commands (cheats on): `/bleach path <soul_reaper|quincy|fullbringer|hollow>`, `/bleach stage <0-4>`,
`/bleach refill`, `/bleach info`.

## 1. Cero grows with the stage

- Get there: `/bleach path hollow`, then `/bleach stage 2`, `3`, `4` in turn. Hold the Bound Mask. Press V.
- Should happen: the Cero is clearly bigger at each stage (about 1.2x, 1.6x and 1.95x the size it had in `v0.1.0-preview4`) and hits harder
  (20, 26, 30). Each one gathers in front of you first: about half a second at stage 2, a little longer at 3 and 4.
  In Resurrección the Gran Rey Cero is twice the width and takes a second and a half to gather.
- Failure: the three stages look the same, the beam leaves from your feet or from where you stood when you pressed
  the key, the Cero fires though you were stunned or killed during the gathering, Reiatsu is taken twice.

## 2. Charge-ups

- These moves now gather before they fire: masked Cero, Bankai Getsuga Tensho, Ryusenka, Raikoben, Hikotsu Taiho,
  Sennen Hyoro, Tenchi Kaijin, Sokatsui, Licht Regen, Sankt Zwinger, the Completed Fullbring blast, El Directo,
  La Muerte.
- Should happen: a growing glow at your hand or blade for the wind-up, then the move. Moving during the wind-up is
  allowed. The quest for using the move counts when it fires, not when the key is pressed.
- Failure: the glow stays in the air where you started, the move never fires, the wind-up feels too long to use in
  a fight (say which move).

## 3. The text under the crosshair goes away

- Press R (Empowered Hits), `[` (guard), J (spirit sense).
- Should happen: the line under the crosshair ("REIATSU EMPOWERED HITS" and the others) shows for about two and a
  half seconds, fades and is gone. It shows again only when you switch the stance off and on. The stance itself
  stays on; the HUD icon still shows it.
- Failure: the text stays, never shows at all, or flickers back by itself.

## 4. Empowered hits are larger

- With Empowered Hits on, hit a mob.
- Should happen: the burst on the hit is about 15% larger than in `v0.1.0-preview4`.
- Say: whether it now covers too much of the screen in first person.

## 5. The stage shows on your body (Hollow)

- Get there: `/bleach path hollow`, third-person view (F5), then stages 1 to 4. A second player sees the same.
- Should happen: stage 1 a full bone mask and a broken chain on the chest; stage 2 (Adjuchas) the mask with horns
  and a beast jaw, shoulder spikes, clawed gauntlets, spines down the back and a tail; stage 3 (Arrancar) only a
  jaw remnant of the mask and a sheathed sword at the hip (the hilt leaves the sheath while you hold the Sealed
  Blade); stage 4 the same plus half a helm. In Resurrección: a helm, ribs and a spine, a tail, shoulder plates,
  arm blades and shin plates. Changing stage takes a bit over half a second: the old pieces shrink into the body
  and the new ones grow out. A helmet or any head item hides the head pieces.
- Off switch: `config/bleachmod-look-client.toml`, `stageLook = false`.
- Known before you start: the sheath overlaps the left arm when the arm swings. The other three roles have no stage
  look yet.
- Failure: pieces floating beside the body, pieces that do not follow the head or arms, pieces showing in first
  person in front of the camera, pieces staying after `/bleach reset`, armour drawn through them in an ugly way
  (say which piece).

## 6. The role roll plays the pack's card reel

- Needs the new Upgrade Arsenal jar. Get there: a player with no power, K, the Reiatsu card. Again with a Fate Die.
- Should happen: the same reel the pack plays for a Cursed Technique roll: cards slide past, slow down and stop on
  your role. The four cards show a drawn emblem and the role's name; under the result is one line about the role.
- Without a Fate Die you can look at it with `/ui screen reveal_outside 0` to `3` (the pack's test command).
- Failure: the old flickering title plays instead, the reel stops on a different role than the one you get, the
  emblems are missing or pink and black, the role item arrives before the reel has stopped.

## 7. The Quincy bow

- Get there: `/bleach path quincy`, hold the Quincy Cross, press Z. At stage 2 the bow becomes the Ginrei Kojaku.
- Should happen: the bow is a 3D model in the hand (first and third person); in the inventory it stays a flat
  icon. Holding use draws it in steps. While you draw, motes of light stream into the bow and a glow grows on it;
  from about half draw the ground and walls around you are lit blue-white and your picture brightens and cools, as
  with the pack's orbital cannon. Held at full draw it pulses. On release: a short flash, a ring and sparks, and
  the arrow carries a ribbon of light that is wider and longer the fuller the draw was. The Ginrei Kojaku does all
  of this bigger.
- The arrow in flight points where it flies, from every side, also when shot straight up or down. The same now
  holds for the Seele Schneider, Bala, the bone spear, Hikotsu Taiho, the Raikoben missile and the ice dragon.
- The look, redrawn from references: Kojaku is one thick crescent about 2.2 blocks tall, a clean white inner
  arc with blue flame tongues trailing off the outer edge and a white burst at the fist. The Ginrei Kojaku is a
  tall eight-pointed web: two octagonal rings, eight spokes running on as spikes, the top and bottom ones longest
  (2.4 blocks). As you draw, the limbs bend back, a thread of light runs to the nock and the arrow grows from a
  spark to a full lance.
- Known before you start: both bows are much bigger than before, so watch that neither covers the crosshair in
  first person or clips into your body in third person. The light on the world needs the pack's
  dynamic lights mod; the screen brightening has never been compiled outside the game, so it is the likeliest
  thing here to be wrong. If the screen turns black or pink while drawing, say so and keep `logs/latest.log`.
- Failure: the bow held backwards or through the hand, the arrow flying sideways or spinning, the light staying
  after you put the bow away, a frame drop while drawing.

## 8. Attack poses

- Get there: any role, third person (F5), use each move. A second player sees the same.
- Should happen: the body takes a pose for every move and goes back to walking afterwards. A charged move holds
  its wind-up pose for the whole charge (palm out for a Cero, blade overhead for the black Getsuga, blade at the
  hip for Ryusenka), then snaps to the release. Kido has its own hand poses, a Hollow roars with its head back,
  Dirty Boots stomps, a flash step leans. Sword cuts with a released Zanpakuto, the Sealed Blade or claws cycle
  through three different cuts instead of the one vanilla swing. Legs keep walking under every pose.
- First person: only the main hand moves (raised, pulled in, driven forward). On a long charge the view pushes in
  slowly and kicks on release.
- Off switch: `config/bleachmod-anim-client.toml`, `poseAnimations = false`. Reduced motion turns the camera part
  off.
- Known before you start: the cape and elytra do not follow the pose. Picture of all 20 poses:
  `ModSource/tools/preview/anim/poses.png`.
- Failure, most important first: the player model missing, pink, or wearing no armour (the poses replace the
  player model; if that fails the log says so once); an arm through the head or body; a pose that never ends;
  armour, the held sword or the Hollow stage pieces not following the arm; another mod's player animation (the
  pack's Titan form, emotes) broken while this is on; the bow draw disturbed.

## 9. Quests for all four roles

- Get there: one world per role is quickest (`/bleach path quincy` and so on), then the quest screen and the
  Soul Reaper's Handbook.
- Should happen: the pack's quest tab is named "Reiatsu". The main line no longer stops at "A Blade of Your Own"
  for a Quincy, Fullbringer or Hollow: it runs Something in the Dark, Substitute, then a step that asks for your
  role's second stage, then the Garganta, Menos Grande, Adjuchas, Vasto Lorde and ends at the third-stage step.
  The sword quests (Jinzen, the blade of your own, the mask) are for Soul Reapers only.
- New chapters: "The Last Quincy" (the cross, 50 arrows, Ginrei Kojaku, Licht Regen and Blut Vene, Vollständig,
  Sklaverei) and "The Soul of Things" for the Fullbringer (the memento, Dirty Boots and Bringer Light, Clad, Soul
  Pull, Completed, La Muerte). The Hollow chapter is now the Hollow's alone.
- In the Handbook you see only the shared quests and your own role's. In the pack's quest screen another role's
  quests show as locked, with "Quincy only" (or the other role) as the reason.
- Also new in the pack: killing a curse, a Chimera Ant or a Titan gives spirit XP (10 for a grunt up to 750 for a
  boss).
- Failure: a quest of another role that can be completed or blocks the line, a chapter with no quests showing, a
  quest counting progress for the wrong role, an old save losing finished quests, no XP line in chat or on the bar
  after killing a pack boss.

## 10. Effects pass 6: every move its own effect, harder impacts

- Get there: any role in Creative; the `/test` gallery's effect row shows each one alone.
- Should happen: no two moves share an effect any more. New ones to look at: the Counter Stance guard and its
  flash, Zanjutsu Cut, Senka, Rushing Cut, the icicle volley, Sennen Hyoro's pillars, Shirafune, Gokei, the whip
  sweep, Higa Zekko, the Jokaku Enjo ring of fire, Tenchi Kaijin's cut, the Extending Sweep, Suzumebachi's two
  stings (a crest on the target, then a burst), the Shunko strike.
- Shakkaho is its own red shot with a trail and an impact (it used to borrow another move's shot).
- Impacts: Getsuga (both), the ice dragon and Ryusenka, Hikotsu Taiho, Raikoben, Kamishini no Yari, Cero and Gran
  Rey Cero, and Fullbring hits end in a hard ring, shards and a mark that lingers. A Quincy arrow that hits
  something shows a small star; one that runs out in the air shows nothing.
- Two screen effects: a ripple across the picture on a Bankai, Resurreccion or Vollstandig release, and one
  inverted frame when the black Getsuga or Gran Rey Cero lands. Both are off with reduced motion or screen effects
  off, and are skipped when a shader pack is running.
- Known before you start: the screen effects were never compiled outside the game. If the picture goes black or
  pink at a release, say so and keep `logs/latest.log`. The Cero's spiral and rings still stay where they were
  shed instead of riding the shot. Pictures: `Design/sheets/vfx_moves_pass6.png`, `vfx_swords_pass6.png`,
  `vfx_impacts_pass6.png`.
- Failure: a move with no effect at all, an impact in the wrong place or the wrong colour, the inverted frame
  lasting longer than a blink, a frame drop on Licht Regen (every arrow now shows a hit).

## 11. Screen fixes from the UI check

- Skill tree (K with a role): the Cross-Art row has a silver-blue cross icon, not a pink and black square. The
  stage name and the spirit XP text on the header do not touch, also for "COMPLETED FULLBRING" and "RESURRECCION".
  At level 50 the level text does not run into "POINTS". In Creative with no role every discipline row shows.
- Grand Compendium, creature pages: boss names are short with the rank underneath ("Genryusai Yamamoto" /
  "Captain-Commander, 1st Division"; the Espada page is "Grimmjow" / "Sexta Espada"). No name ends in "...".
  The role page is "One role per player".
- Crosshair: look at a stronger being while a stance tag, "REINFORCED" or "PVP" shows. The pressure marker and its
  word sit below those rows and below the sword's charge indicator. F1 and any open screen hide it.
- HUD: a Soul Reaper before Shikai holding Sneak sees a chain icon on slot 4 (Sai), not the letters "Sa". Open
  and close the inventory after half a second: the old Bleach bar does not flash. The Hollow-sense skull is drawn
  over the hotbar and boss bars, not under them.
- Inventory in a window 1280 wide at GUI scale 3: open the recipe book. The pack's Guide and Quests buttons at the
  left edge disappear while its tabs would cover them and come back when it closes.
- Failure: any of the old overlaps, a cut name, a button that is visible but cannot be clicked.

## 12. Bankai weather

- Get there: Creative, a Zanpakuto of each spirit, release to Bankai. Look in third person (F5) and from a second
  player if you can.
- Should happen: about a second after the release burst, five Bankai bring weather with them, on top of the body
  aura. Senbonzakura Kageyoshi: pink petals drifting in loose swarms over about 10 blocks, with fast ribbons of
  them further out. Daiguren Hyorinmaru: falling snow and ice crystals with patches of mist on the ground. Hakka no
  Togame: white frost haze along the ground and fine snow. Zanka no Tachi: embers and ash rising, smouldering
  patches near you, no flames. Tensa Zangetsu: black wisps with crimson edges streaming back off you, close in.
- The shape: from above it is clumps, gaps and streaks pushed by a wind that slowly turns, never a ring or an even
  disc around you. When you run the field stays behind and re-forms around you after about a second.
- First person: the space in front of you stays clear enough to fight.
- When the form drops, the field thins out over about a second.
- No weather, on purpose: Hihio Zabimaru, Kamishini no Yari, Benihime's Bankai, Jakuho Raikoben.
- Switch: client option "Bankai weather" (0 off, 1 light, 2 full). Reduced motion and the particle setting thin it.
- Known before you start: sizes were judged in a small offline render, so petals, embers and flecks may be too big
  or too small at real distances. Frame rate with several players in Bankai has not been measured. Picture:
  `Design/sheets/vfx_bankai_auras.png`.
- Failure: a visible ring or circle, the field sliding rigidly with you, particles hanging in mid-air over a cliff
  edge, the view blocked in first person, a frame drop, weather staying after the Bankai ends.
