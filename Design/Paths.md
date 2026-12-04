# Other paths: Quincy and Fullbringer

The spec for the two paths besides Soul Reaper. A player picks a path by binding its first item; one path per player. Stage numbers, level requirements, Reiatsu, spirit XP and the ability keys are shared with the Soul Reaper path (`Progression.md`): Z release or form, X special, Sneak + X second technique, C mask or Blut Vene, V flash step, Sneak + C charms. Only what each key does changes. The numbers below are the built ones (`combat/PathStats.java`); `Balance.md` has the last word.

| | Soul Reaper | Quincy | Fullbringer |
| --- | --- | --- | --- |
| Starts with | Asauchi (quest, shrines) | **Quincy Cross** (Quincy Ruins) | **Memento** (Xcution Hideout, Abandoned Clinic) + 8 Hollow Fragments |
| Stage 1 | Soul Reaper | Quincy | Fullbringer |
| Stage 2 (level 10) | Shikai | Ginrei Kojaku | Clad Fullbring |
| Stage 3 (level 30) | Bankai | Vollständig | Completed Fullbring |
| Stage 4 (level 40) | Visored | Quincy: Letzt Stil | (none: Fullbring ends at stage 3) |
| Fights best at | melee | range | mobility and utility |
| Weak at | range | melee (no sword until Seele Schneider) | raw damage |

## Quincy

- **Quincy Cross** (`quincy_cross`, never craftable). Using it the first time makes a Human a Quincy. While it is in the inventory, use it (or press Z) to draw **Kojaku**, a bow of blue-white Reishi that lives in the main hand slot while held and vanishes when unselected. No arrows needed: each shot costs Reiatsu.
- **Heilig Pfeil** (holy arrow): draw and release like a bow. Cost 2. Damage 7 at full draw (stage 1), 11 (stage 2), 16 (stage 3 and 4). Arrows fly straight, no gravity for 40 blocks. In Hueco Mundo Quincy techniques cost 20% less (Reishi-dense air).
- Stage 2, **Ginrei Kojaku** (level 10 and 500 arrows landed): the bow becomes the wide spider-web bow. Special (X) **Licht Regen**: a volley of 12 arrows in a cone, 4 damage each, cost 20.
- **Hirenkyaku** (V): the Quincy flash step. Same as Shunpo but rides a platform of Reishi: can cross gaps and water, 10 blocks, cost 8.
- **Blut Vene** (C, from level 20): toggled. While on: 50% less damage taken, drains 5 Reiatsu per second, and you cannot shoot (canon: Vene and Arterie share one system).
- Stage 3, **Vollständig** (level 30 and the flag for killing a Vasto Lorde or an Espada): wings of light and a halo. Slow fall, double jump as flight hops, arrows pierce, Licht Regen 24 arrows. Drains 4 per second in all (no regeneration); cost 40 to enter.
- Stage 4, **Letzt Stil** (level 40 and kill the Horned Hollow): X becomes **Sklaverei**, absorbing Reishi from the world (cost 30): 10 seconds of free arrows and +50% damage, then no Reiatsu regeneration for 30 s (60 s cooldown).
- **Seele Schneider** (`seele_schneider`, craftable: 2 iron + Reishi Crystal + Spirit Thread): a thin blue blade that can be swung as a sword (7 damage / 1.8 speed, each hit steals 3 Reiatsu from the target into you) or fired from Kojaku as a piercing arrow (16 damage; it drops where it lands).
- **Ginto** (silver tubes of stored Reishi, `combat/GintoItem.java`, `GintoSpell.java`, numbers in `PathStats`; the full item table is `Expansion.md` 14):
  - **Empty tube** (`ginto`, craftable: iron nugget + glass bottle + Reishi Dust → 2). Use it aimed at a water source while holding 10 or more Reiatsu (not spent): the whole stack becomes **filled tubes** (`ginto_filled`). Quincy Ruins chests hold empty tubes, so they are filled the same way.
  - **Filled tube**: the base the four spell tubes are crafted from (shapeless: 2 filled tubes + 1 Reishi Crystal + one extra item per spell).
  - **Heizen** (`ginto_heizen`, + quartz): cast from the hand; a flat blade of light 10 blocks long, 10 damage to every foe on it, stopped by the first solid block (Sekkiseki included).
  - **Gritz** (`ginto_gritz`, + iron bars): thrown; a five-point cage holds the first foe within 2.5 blocks of where it breaks for 4 s (a boss for 1.5 s).
  - **Wolke** (`ginto_wolke`, + white wool): thrown; a cushion of radius 4 for 5 s: no fall damage inside, and it eats one Cero that enters it.
  - **Sprenger** (`ginto_sprenger`, 4 filled tubes + Seele Schneider + gunpowder → 5; the blade is set down and taken back: it returns in the grid worn by 20 of its 100 durability, so one blade makes five batches): place five on the ground (use on the top of a block) within 8 blocks of the first and within a minute; the fifth closes the pentagon and 3 s later everything inside it (3 blocks up or down) takes 24 damage. No block damage.
  - Anyone may use them, but a non-Quincy gets half of every effect (damage, hold time, cushion time). Sekkiseki binding or suppression stops them. Nothing breaks blocks; the user, allies and pets are never hurt.
- A Quincy destroys a Hollow instead of purifying it: +25% spirit XP from Hollows, but no Konso, no Imprint, and Plus souls nearby flee. Killing more than 30 Hollows per in-game day as a Quincy makes Hollow spawn rates near you rise by 50% for a day (the balance of souls).
- Gear: **Quincy Uniform** (white tunic, trousers, mantle; armour like chain, +10% arrow damage for the set; craftable from white wool and blue dye and Spirit Thread).

## Fullbringer

- **Memento** (`memento`, never craftable): a keepsake. Using it with 8 Hollow Fragments in the inventory makes a Human a Fullbringer and turns the Memento into the player's **Fullbring Focus** (`fullbring_focus`, soulbound, kept on death).
- Stage 1 passives (the soul of matter answers you): no fall damage below 10 blocks, +20% mining speed, can stand on water for 2 seconds at a time when sprinting.
- **Bringer Light** (V): flash step with a green flash; 6 blocks, cost 5, half the cooldown of Shunpo; can be chained 3 times in the air.
- Special (X) **Bringer Blast**: a black-edged green wave, 8 damage, knocks back. Cost 12.
- Stage 2, **Clad Fullbring** (level 10 and 50 Hollow Fragments absorbed by using them on the Focus): Z toggles a clad form (cost 10): bone-white energy armour over the body (+4 armour, 10% less damage taken, +10% speed), drains 1.5 per second in all, regeneration still running. X becomes a blade wave, 12 damage.
- Stage 3, **Completed Fullbring** (level 30 and a Vasto Core used on the Focus): Z's form becomes the full white bone suit with black markings (cost 40): +6 armour, 20% less damage taken, +20% speed, +4 melee damage with any weapon or fist, drains 4 per second in all with no regeneration (the same as Bankai, `Balance.md` section 11). X: 18 damage, piercing.
- Sneak + X, from stage 2, **Book of the End**-style trick is NOT included (memory rewriting is not a game mechanic); instead **Soul Pull** (cost 10): pull the block you look at (up to 8 away) toward you as a thrown projectile: 10 damage, uses up the block if it is dirt, stone, sand or gravel.
- A Fullbringer can use any vanilla weapon; the Focus adds its bonuses on top.

## Shared rules

- A player on one path cannot bind another path's first item ("Your soul already has a shape").
- Asauchi, Zanpakuto and Hollow Mask do nothing for non-Soul Reapers; Kojaku does nothing for others.
- The Senkaimon lets any awakened path through; ranks and captain duels are Soul Reaper only. Espada, the Dangai and the Royal Palace are open to all paths.
- Quests: each path gets its own short chapter mirroring chapters 1 and 2 of the Soul Reaper line (see `Quests.md` when added).
