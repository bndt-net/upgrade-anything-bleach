# Other paths: Quincy, Fullbringer and Hollow

The spec for the two paths besides Soul Reaper. A player picks a path by binding its first item; one path per player. Stage numbers, level requirements, Reiatsu, spirit XP and the ability keys are shared with the Soul Reaper path (`Progression.md`): Z release or form, X special, C the fourth key (Kido, Blut Vene, the Fullbring's heavy blow, Hierro), V flash step, Sneak + C charms. Only a Soul Reaper has a second set of moves on the same keys (a toggle, below). Only what each key does changes; the built key table is "Keys by role" below. The numbers below are the built ones (`combat/PathStats.java`); `Balance.md` has the last word.

A fourth path, the **Hollow**, is in the section "Hollow (Arrancar)" below. It was designed and built on 2026-12-04; its numbers are the built ones in `combat/PathStats.java`.

## Keys by role (built 2026-12-04, one set a path since 2026-12-05)

The pack binds the four move keys as **Z** (release, the doc's Z), **V** (special, the doc's X), **B** (flash step, the doc's V) and **N** (the fourth key, the doc's C). Every key does something for every role at every stage and form. The routing is in `combat/Abilities.java` (Soul Reaper), `Quincy.java`, `Fullbring.java` and `Hollow.java`, and the HUD reads the same methods (`combat/KeySlots.java`), so it always shows what each key does now. Numbers are in `Balance.md`, "Key powers".

**One set of keys a path (owner ruling 2026-12-05: "not all of them need two abilities, it is confusing").** The Quincy, the Fullbringer and the Hollow have four keys and four moves. What a key does follows the stage, the form the player is in, and what is in the main hand; a newer move takes the place of a weaker one. Nothing is on Sneak, and for them a tap of Sneak is only a crouch. **Only the Soul Reaper keeps a second set**, because it has more moves than keys (two techniques a sword, Hado and Bakudo, the Visored's mask): a tap of Sneak (or the "switch ability set" key) switches between set I and set II and it stays; the HUD shows I or II. `KeySlots.twoSets(player)` is the one test.

Soul Reaper (S = Shikai or Bankai sword in hand and released; "off" = no released sword of one's own in hand). Set II is the Sneak-tap toggle:

| Stage, form | Z | Set II Z | V | Set II V | B | N | Set II N |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Counter Stance (release once earned) | as Z | Zanjutsu Cut | Senka | Shunpo | Byakurai | Sai |
| 2 | release / seal | as Z | off: Zanjutsu Cut; S: the form's technique | off: Senka; S: the form's second technique | Shunpo | Shakkaho | Hainawa |
| 3 | release / seal | as Z | as stage 2 | as stage 2 | Shunpo | Sokatsui | Rikujokoro |
| 4 | release / seal | Hollow Mask on or off | masked: Cero | masked: Cero | Shunpo | Sokatsui | Rikujokoro |

Quincy (one set):

| Stage, form | Z | V | B | N |
| --- | --- | --- | --- | --- |
| 1 | bow (draw, dismiss) | Pfeil Burst | Hirenkyaku | Heizen (Blut Vene from level 20) |
| 2 | bow (draw, dismiss) | Licht Regen | Hirenkyaku | Blut Vene |
| 3 and 4 | bow; with the bow in hand: **Vollständig** | Licht Regen | Hirenkyaku | Blut Vene |
| 3 and 4, Vollständig | with the bow in hand: Vollständig off | Licht Regen (24) | Hirenkyaku | **Sankt Zwinger** |
| any, a Seele Schneider in the main hand | | **Seele Schneider Slash** | | |

- **Sklaverei** (stage 4) has no key: entering Vollständig starts it whenever it is rested (once a minute) and its 30 Reiatsu can be paid, a tick after the form.
- Blut Vene is also the guard key (`Stances`), which is how it is reached in Vollständig.
- Gritz and (from level 20) Heizen are the Ginto tubes only; the bow is dismissed from stage 3 by leaving its hotbar slot.

Fullbringer (one set; the Fullbring Focus must be carried). Out of a form the moves are the same for everyone; in a form V and N are the player's own Fullbring ("Fullbringer" below):

| Stage, form | Z | V | B | N |
| --- | --- | --- | --- | --- |
| 1 | Dirty Boots | Bringer Blast | Bringer Light | Soul Pull |
| 2 to 4, out of a form | the form on (Clad at 2, Completed from 3) | Bringer Blast | Bringer Light | Soul Pull |
| in a form, Cross of Scaffold | form off | blade wave | Bringer Light | Scaffold Rush |
| in a form, Brazo Derecha de Gigante | form off | El Directo | Bringer Light | La Muerte |
| in a form, Dirty Boots | form off | Dirty Kick | Bringer Light | the stomp (Dirty Boots) |

Hollow (one set; nothing is carried):

| Stage, form | Z | V | B | N |
| --- | --- | --- | --- | --- |
| 1 Hollow | Roar | Rend | Lunge | Acid Spit |
| 2 Adjuchas | Roar | Cero | Lunge | Pounce |
| 3 Arrancar | Sealed Blade (draw, dismiss) | bare fist: Bala; blade drawn: Cero | Sonído | Hierro |
| 4 | Sealed Blade (draw); with the blade in hand: **Resurrección** | as stage 3 | Sonído | Hierro |
| 4, Resurrección | Resurrección off | Gran Rey Cero | Sonído | Bala |

- Using the Sealed Blade (right click): **Cero Doble**: for 1.5 s a shot that hits is swallowed and fired back as a Cero (x 1.2, 17.12 to 42.8). If nothing is swallowed, the gathered Cero leaves along the look when the window closes, 12.84 damage (owner request 2026-12-05). Sneaking and using it: **Descorrer**.
- Off the keys since 2026-12-05: Rend at stage 2 (Cero takes V), Acid Spit at stage 2 (Pounce takes N), the Roar from stage 3, Hierro in Resurrección (the form has its own armour; entering it ends Hierro).

Attack powers on the keys: Soul Reaper 5 at stage 1 (Counter Stance, Zanjutsu Cut, Senka, Byakurai, Sai), 5 at stage 2 sealed and 7 with a released sword, the same at stage 3 with Sokatsui and Rikujokoro, and the Cero at stage 4; Quincy 2 at stage 1 (Pfeil Burst, Heizen; the drawn bow and the Seele Schneider besides), Licht Regen at stage 2, Sankt Zwinger in Vollständig, Sklaverei with it at stage 4; Fullbringer 3 at stage 1 (Dirty Boots, Bringer Blast, Soul Pull), 4 from stage 2 (two out of a form, two in it); Hollow 3 at stage 1 (Roar, Rend, Acid Spit), 3 at stage 2 (Roar, Cero, Pounce), 2 on the keys at stage 3 (Cero or Bala) with Cero Doble on the blade, Gran Rey Cero and Bala in Resurrección.

| | Soul Reaper | Quincy | Fullbringer | Hollow |
| --- | --- | --- | --- | --- |
| Starts with | Asauchi (quest, shrines) | **Quincy Cross** (Quincy Ruins) | **Memento** (Xcution Hideout, Abandoned Clinic) + 8 Hollow Fragments | **Broken Chain** (Soul Burial Ground den) + one Hollow kill; nothing is carried after |
| Stage 1 | Soul Reaper | Quincy | Fullbringer | Hollow |
| Stage 2 (level 10) | Shikai | Ginrei Kojaku | Clad Fullbring | Adjuchas |
| Stage 3 (level 30) | Bankai | Vollständig | Completed Fullbring | Arrancar |
| Stage 4 (level 40) | Visored | Quincy: Letzt Stil | True Fullbring | Resurrección |
| Fights best at | melee | range | mobility, and the range its own Fullbring gives | close range, and feeding on Hollows to keep going |
| Weak at | range | melee (no sword until Seele Schneider) | no one stage is the strongest; its power is spread over armour, speed and moves | Soul Society (hunted there), heavy armour against its small shots |

## Quincy

- **Quincy Cross** (`quincy_cross`, never craftable). Using it the first time makes a Human a Quincy. While it is in the inventory, use it (or press Z) to draw **Kojaku**, a bow of blue-white Reishi that lives in the main hand slot while held and vanishes when unselected. No arrows needed: each shot costs Reiatsu.
- **Heilig Pfeil** (holy arrow): draw and release like a bow. Cost 2. Damage 8.56 at full draw (stage 1), 11.77 (stage 2), 19.26 (stage 3 and 4) (raised 2026-12-05, `Balance.md` 16; the drawn arrow is the Quincy's basic attack and does not grow with technique power). Arrows fly straight, no gravity for 40 blocks. In Hueco Mundo Quincy techniques cost 20% less (Reishi-dense air).
- Stage 2, **Ginrei Kojaku** (level 10 and 500 arrows landed): the bow becomes the wide spider-web bow. Special (X) **Licht Regen**: a volley of 12 arrows in a cone, 2 damage each since the balance pass of 2026-12-05 (every arrow now lands), cost 20.
- **Hirenkyaku** (V): the Quincy flash step. Same as Shunpo but rides a platform of Reishi: can cross gaps and water, 10 blocks, cost 8.
- **Blut Vene** (C, from level 20): toggled. While on: 50% less damage taken, drains 5 Reiatsu per second, and you cannot shoot (canon: Vene and Arterie share one system).
- Stage 3, **Vollständig** (level 30 and the flag for killing a Vasto Lorde or an Espada; Z with the bow in hand): wings of light and a halo. Slow fall, double jump as flight hops, arrows pierce, Licht Regen 24 arrows. Drains 4 per second in all (no regeneration); cost 40 to enter.
- Stage 4, **Letzt Stil** (level 40 and kill the Horned Hollow): entering Vollständig opens with **Sklaverei**, absorbing Reishi from the world (cost 30, when it is rested and can be paid): 10 seconds of free arrows and +50% arrow damage (arrows only), then no Reiatsu regeneration for 30 s (60 s cooldown). It has no key of its own since 2026-12-05.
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

Reworked 2026-12-05 (owner: "the Fullbringer is not even comparable to the anime", "all the Fullbringers had different moves"). `combat/Fullbring.java`, `combat/FullbringKind.java`; every number is in `combat/PathStats.java`, Fullbringer block, and `Balance.md` has the last word. Damage figures below are the built ones (after the +7%).

Fullbring pulls on the soul that sits in matter. Every Fullbringer can do the basics with the ground, the air and loose objects; the power that is their own is tied to one object of deep attachment, and it is different for each of them.

- **Memento** (`memento`, never craftable): a keepsake. Using it with 8 Hollow Fragments in the inventory makes a Human a Fullbringer and turns the Memento into the player's **Fullbring Focus** (`fullbring_focus`, soulbound, kept on death). The Focus must be carried for the keys to work.
- **Passives, every stage** (the soul of matter answers you): no fall damage below 10 blocks, +20% mining speed, a higher jump (about two blocks: the ground pushes back), and running on water for 2 seconds at a time when sprinting.
- **Bringer Light** (B): the signature step, pulled out of the ground's soul. 8 blocks, cost 4, 0.5 s cooldown (0.4 until 2026-12-05: the 0.5 s floor, `Balance.md` 16.4), 3 steps in the air before the ground is needed again. In a form: 9 / 10 / 12 blocks and 4 / 5 / 5 air steps (Clad / Completed / True).
- A Fullbringer can use any vanilla weapon; the form adds its bonuses on top.

### The basics (out of a form, the same for everyone)

| Key | Move | Reiatsu | Cooldown | What it does |
| --- | --- | --- | --- | --- |
| Z, stage 1 only | **Dirty Boots** (`dirty_boots`): a stomp through the ground's soul | 10 | 3 s | 12.84 (10.7 until 2026-12-05) to everything within 4 blocks, thrown upward; x 1.25 when it lands on dirt, mud, sand or gravel |
| V | **Bringer Blast** (`bringer_blast`): a black-edged green wave | 12 | 1.5 s | 12.84, first foe, knocks back |
| N | **Soul Pull** (`soul_pull`): the block looked at (up to 10 away) is thrown at what stands between | 8 | 1.5 s | 11.77 (10.7 for 10 until 2026-12-05); uses up the block if it is dirt, stone, sand or gravel, else a Reishi copy flies |
| Z, from stage 2 | the form on or off | 10 Clad, 40 Completed | 1 s | below |

### The forms

Z puts the Fullbring on: **Clad** at stage 2, **Completed** from stage 3, and at stage 4 the Completed form is **True Fullbring**. In a form V and N are the Fullbring's own moves.

| Form | Stage | Deed | Armour | Damage taken | Speed | Melee, any weapon | Upkeep |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Clad Fullbring | 2 (level 10) | 50 Hollow Fragments absorbed (use them with the Focus) | +4 | 10% less | +10% | +2.14 | 1.5 a second in all, regeneration still running |
| Completed Fullbring | 3 (level 30) | a Vasto Core used on the Focus | +6 | 20% less | +20% | +4.28 | 4 a second in all, no regeneration (the same as Bankai) |
| True Fullbring | 4 (level 40) | kill the Horned Hollow (`FLAG_INNER_HOLLOW`, as the Quincy and the Hollow) | +8 | 25% less | +25% | +6.42 | as Completed |

The melee figure is Cross of Scaffold's; the other two Fullbrings get half of it (they are not blades).

### The three Fullbrings (`FullbringKind`)

Each Fullbringer has one. Until it is chosen it follows the player's id, so players differ from the first day; it is named in chat when the path begins. **Sneak and use the Focus, out of a form, to take the next one**: free at stage 1, and from stage 2 it empties the Reiatsu bar (the Focus is poured out and filled again). In Creative it is always free. Saved on the player (`CombatAttachments.FULLBRING_KIND`), synced, kept through death and through leaving the path.

Costs and damage are Clad / Completed / True.

| Fullbring | After | V in a form | N in a form | Passive |
| --- | --- | --- | --- | --- |
| **Cross of Scaffold** (`scaffold`): the Focus as a great blade | Ginjo, Ichigo's badge | **Blade wave** (`bringer_blast`): a crescent, 16.05 for 15, first foe; from Completed gathered 8 ticks and piercing, 25.68 / 32.1 for 25. 1.5 s | **Scaffold Rush** (`scaffold_rush`): a Bringer Light step of 8 blocks with the blade out; 14.98 / 21.4 / 27.82 to everything on the path, for 15 / 22 / 22. 3 s | the full melee bonus; from Completed it takes what it cuts: 2 / 4 Reiatsu back for each foe a technique hurts, 1 / 2 for a melee blow (at most twice a second), taken out of a player's bar |
| **Brazo Derecha de Gigante** (`giant`): the Focus as an armoured arm | Chad | **El Directo** (`el_directo`): a gathered punch (10 ticks) whose blast flies 12 blocks and hits everything on the line; 17.12 / 23.54 / 29.96 for 14 / 20 / 20, knockback 1.6. 3 s | **La Muerte** (`la_muerte`): the fist into the ground 6 blocks ahead (14 ticks); 21.4 / 32.1 / 38.52 in radius 3.5 for 25 / 35 / 35, crater 1.5 / 2.5 / 2.5. 12 s | +2 armour, 5% less damage again, knockback resistance 0.3 |
| **Dirty Boots** (`boots`): the Focus as boots | Jackie Tristan | **Dirty Kick** (`dirty_kick`): a leap onto the foe in sight within 10 blocks and a kick that sends it flying; 16.05 / 23.54 / 29.96 for 14 / 20 / 20. 2.5 s | **the stomp** (`dirty_boots`, grown up): 14.98 / 21.4 / 27.82 in radius 4 / 5 / 5 for 12 / 20 / 20, thrown upward, x 1.25 on dirt. 3 s | Bringer Light costs 3, goes 2 blocks further and chains once more, in or out of a form; +10% more speed in a form |

- Not included: Book of the End (rewriting memory is not a game mechanic), Dollhouse, Time Tells No Lies, Invaders Must Die, Jackpot Knuckle. A fourth Fullbring would be a new `FullbringKind` and two moves.
- **Quests.** A form's V move counts for the shared `shikai_special` counter in Clad and `bankai_special` in Completed; the N move of a Completed form also counts as `la_muerte`, so the chapter's last quest can be finished with any Fullbring (`Fullbring.formQuests`). The Quest Engineer may want that quest's text to name "your Fullbring's heavy blow" instead of La Muerte.
- **Looks.** The forms still draw as before (`REL_FULLBRING`, `REL_FULLBRING_COMPLETE`, `FULLBRING_CLAD`). The three Fullbrings have no looks of their own yet; the moves reuse `BRINGER_LIGHT`, `BRINGER_BLAST`, `FULLBRING_IMPACT`, `EL_DIRECTO`, `LA_MUERTE`, `DIRTY_BOOTS`.
- **Creative.** The form stands for the stage: no form is stage 1, Clad stage 2, Completed is True Fullbring. Release cycles Clad, Completed, off.

## Hollow (Arrancar)

Designed and built 2026-12-04. `combat/PathStats.java` and `Balance.md` have the last word on every number in this section. Path constant `SoulData.PATH_HOLLOW = 4`, path key `hollow`, stage names `stage.bleachmod.hollow.1` to `.4`.

The player is a Hollow that climbs by eating. First a beast with claws, then an Adjuchas with a Cero, then an Arrancar whose mask has broken and whose power is sealed in a sword, and last the sword's release. The Gillian step is left out: a player cannot be a twelve-block giant. Lunge and Rend are our own designs for the beast stages; the other names are the anime's.

### Becoming a Hollow, and its items

- **In the pack**: by the role roll (`Progression.md`, "One ability path in the pack"). The roll hands over nothing (owner ruling 2026-12-05: a Hollow is born with its mask) and the trial below is skipped.
- **Standalone: the Encroachment.** **Broken Chain** (`broken_chain`, never craftable): a few rusted links of a Chain of Fate. A Human with no path uses it, and the chain starts to eat at them for 60 seconds. Kill any Hollow (`ModKeys.HOLLOWS`) in that time and the player becomes a Hollow: the chain is used up. Nothing is given: the mask grows on the face. If the time runs out: 6 damage (never the killing blow), the chain is kept and cannot be used again for 5 minutes. The trial is held in memory only; logging out ends it with no penalty. Nothing is crafted and the role is earned by a kill, so discipline 10 holds.
- Proposed sources of the Broken Chain (the Structure Builder decides): the chest in the den under the Soul Burial Ground 100%, Menos Pit 25%, Hollow Den 10%. It is a key item like the Quincy Cross (loot tier T3 in `Balance.md` section 14).
- **Bound Mask** (`bound_mask`): **retired on 2026-12-05.** It was the path's carried item; the owner ruled that a Hollow does not get a mask handed to it. Nothing gives it, no key asks for it (`Hollow.key`, `PathKit`), and a mask left in a survival inventory or charm slot by an older save removes itself. The item stays registered as a Creative tool: held in the main hand in Creative it lends the Hollow keys at the stage-2 set.
- **Sealed Blade** (`arrancar_zanpakuto`, never craftable, never loot, not in the `bleachmod:zanpakuto` tag): the Arrancar's sword, from stage 3. Z draws it into the main hand when the selected slot is empty. It lives there while held and vanishes when unselected, the way Kojaku does. Used (right click) it opens Cero Doble; sneaking and used, Descorrer.
- **Worn look** (drawn from the synced path, stage and release, not from an armour slot). Stages 1 and 2: the whole bone-white mask over the face (our own design: a rounded skull plate, two narrow eye slits, a row of teeth, one dark-red stripe through the left eye). Stages 3 and 4: only the remnant, a jaw piece with three teeth along the left cheek (the client's `face_left` anchor). In Resurrección: bone plates over the body (`VFX.md`, `RESURRECCION_FORM`). No Hollow hole is cut into the player model.

### Stages

Level gates are the shared ones (`Stage.LEVEL_REQUIRED`). The deed is checked once a second through `Paths.advance`, as for the Quincy.

| Stage | Name | Level | Deed | What it gives |
| --- | --- | --- | --- | --- |
| 1 | Hollow | 0 | become a Hollow (the Encroachment, or the pack's roll) | claws, Lunge, Rend, devouring |
| 2 | Adjuchas | 10 | 30 Devoured points (table below) | stronger claws, Cero; lesser Hollows stop attacking |
| 3 | Arrancar | 30 | devour a Vasto Lorde or an Espada (`FLAG_VASTO_SLAIN`). The mask breaks. | Sealed Blade, Bala, Sonído, Hierro, Descorrer, stronger Cero |
| 4 | Resurrección | 40 | kill the Horned Hollow (`FLAG_INNER_HOLLOW`) | the release, Gran Rey Cero |

The two flags are the ones the Quincy's stages 3 and 4 already use. `PathEvents.onDeath` grants them to Quincy and Fullbringers today; it must grant them to a Hollow too.

### Keys and numbers

**Keys since 2026-12-05: one set** ("Keys by role" above has the table). Where a row below still says Sneak, read it so: Rend is V at stage 1 only; Bala is V from the bare fist at stages 3 and 4 and N in Resurrección, and costs 6; Cero is V at stage 2 and V with the Sealed Blade drawn after; Descorrer is sneak + use of the Sealed Blade and Cero Doble its plain use; Resurrección is Z with the Sealed Blade in hand at stage 4, and Z again ends it. The Roar leaves the keys at stage 3 and Hierro is not available in Resurrección.

All of the path's numbers are in this table and the two after it. In code they are named constants in `PathStats`. Costs and cooldowns go through `PathTechniques.use`, so suppression, skill bonuses, Creative and the `ABILITY <id>` quest trigger work as for the other paths.

**Claws.** With the main hand empty a Hollow strikes with claws. They are attribute modifiers on the player (attack damage and attack speed), added while the hand is empty and taken off when it is not.

| Weapon | Damage / attack speed | When |
| --- | --- | --- |
| Claws | 6 / 1.6 | stage 1 |
| Claws | 8 / 1.6 | stage 2 and up |
| Sealed Blade | 11 / 1.6 | stage 3 and up, drawn with Z |
| Resurrección claws | 15 / 1.8 | in Resurrección |

Cero, Bala, Rend and Gran Rey Cero need the main hand empty or holding the Sealed Blade. A Hollow may hold any vanilla weapon, but then only Lunge, Sonído, Hierro and Descorrer answer.

| Key | Stage | Technique (id) | Reiatsu | Cooldown | Damage | Range, size | Drawback, notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| V | 1 and 2 | **Lunge** (`hollow_lunge`): a beast's leap, the flash step of the first two stages | 6, double in the air | 1 s | none | 6 blocks | shorter than Shunpo (8) |
| X at stage 1, Sneak + X at stage 2 | 1 and 2 | **Rend** (`rend`): a claw sweep that hits every foe in front | 6 | 3 s | 10.7 (12.84 at stage 2; 6.42 and 8.56 for 8 until 2026-12-05) | cone 3.5 blocks long, 90° wide | gone at stage 3; the sword replaces it |
| X | 2 and up | **Cero** (`cero`): the red Cero the mod already has (`ProjectileKind.CERO`), growing with the stage (table below) | 30 at every stage | 2.5 s | 20 / 26 / 30 at stages 2 / 3 / 4 | blast 2.5 / 3.4 / 4.25, crater 2 / 2.7 / 3.4 | a 0.5 to 0.7 s wind-up; not while Hierro is on |
| Z | 3 and up | draw or dismiss the **Sealed Blade** | 0 | 1 s | 11 / 1.6 in melee | | no upkeep: a drawn sword is not a release |
| Sneak + X | 3 and up | **Bala** (`bala`): a fast hardened bolt from the fist (`ProjectileKind.BALA`) | 4 | 0.5 s | 8 | 24 blocks, no burst, no crater | loses most to heavy armour |
| V | 3 and up | **Sonído** (`sonido`): the Arrancar flash step | 9, double in the air | 0.75 s | none | 9 blocks | not while Hierro is on |
| C | 3 and up | **Hierro** (`hierro`): toggled iron skin, the counterpart of Blut Vene | 5 a second, regeneration still running | 1 s | 40% less damage from melee blows and projectiles; nothing off magic, fire, falls or explosions | | while on: no Cero of any kind and no Sonído. Claws, sword and Bala still work. Ends at 0 Reiatsu. Kept in memory like Blut Vene. |
| Sneak + V | 3 and up | **Descorrer** (`descorrer`): tears a Garganta without a shard | 60 | 3 minutes | none | the same rift a Garganta Shard tears (`Rifts.openRift`), and only where a shard would work | fires `OPEN_GATE garganta` like a shard |
| Sneak + Z | 4 | **Resurrección** (`resurreccion`): the release, held as `SoulData.release = 2` | 40 to enter, then 6 a second in all with no regeneration | 1 s | claws 15 / 1.8 | +4 armour, +20% move speed, pressure rating +25 (the shared rule for release 2) | the Sealed Blade must be in hand; it is taken into the body for the form. Ends on Sneak + Z, at 0 Reiatsu, on death or under Sekkiseki suppression. |
| X in Resurrección | 4 | **Gran Rey Cero** (`gran_rey_cero`): takes the place of Cero while released | 60, and 4 health as a blood price | 20 s | 36 | blast radius 5, crater 4 (`CERO_CRATER_BLACK`), 48 blocks; drawn at size 2 | 1.5 s charge, rooted while charging. Refused at 4 health or less. The health is taken when the charge starts and is not given back if the charge is broken. |

**The Cero by stage** (`PathStats.HOLLOW_CERO_*`). Size scales the drawn shot, its trail, the charge effect, the burst radius and the crater; craters still go through the `ceroCraters` and `craterSize` config and the `WorldDamage` caps, and Sekkiseki still stops every one. The masked Soul Reaper's Cero keeps size 1 and 20 damage. Mob Ceros are unchanged.

| Stage | Size | Damage | Blast | Crater | Wind-up |
| --- | --- | --- | --- | --- | --- |
| 2 Adjuchas | 1.2 | 20 | 3.0 | 2.4 | 10 ticks |
| 3 Arrancar | 1.6 | 26 | 4.0 | 3.2 | 12 ticks |
| 4 (not released) | 1.95 | 30 | 4.9 | 3.9 | 14 ticks |
| Gran Rey Cero (released) | 2.4 (drawn only) | 36 | 5 | 4 | 30 ticks, rooted |

The cost stays 30 at every stage: the balance check below rests on Bala, not Cero (Cero at stage 4 is 1 damage a Reiatsu before armour, Bala 2), so the bigger Cero buys area, not single-target damage, and Gran Rey Cero stays the strongest shot on every count.

**Wind-ups.** A Cero, like Gran Rey Cero, is gathered before it leaves: cost and cooldown are taken at the press, the charge effect and a rising sound play, and the shot leaves along the look the player has at the release (they may move and turn meanwhile). The charge is lost, with no refund, if the player dies, leaves the level, is Bound or is suppressed. The quest triggers fire when the shot leaves. Lunge, Rend, Bala, Sonído, Hierro, Descorrer and Resurrección stay instant.

- Resurrección's drain: `Progression` already takes 4 a second with no regeneration at `release = 2`. Combat adds the other 2 through `Paths.extraDrain(player, data, 6, false)`. With no techniques the form lasts about 110 s at level 40 and 127 s at level 50 (pool 700 and 800, less the 40 to enter).
- In Resurrección N is Bala, V (the doc's flash step) is still Sonído and Z ends the form. There is no ordinary Cero and no Hierro in the form.
- Each blow or shot that lands on Hierro fires `Quests.trigger(player, ABILITY, "hierro_block", 1)` and plays the `HIERRO_BLOCK` effect, at most 4 times a second.
- Every technique's look is in `VFX.md`, "Hollow path: the effects it needs".
- Cero is the existing `ProjectileKind.CERO` and Bala the existing `ProjectileKind.BALA`: nothing new. Gran Rey Cero needs one more `ProjectileKind` value (and its projectile item), so the client can tell it from a Cero and give it its own trail; it uses the existing Cero code, blast and crater rules.

**Devouring.** Killing a Hollow feeds a Hollow. The kill hook is the one `PathEvents.onDeath` already has (killing blow, or last hurt by the player).

| Eaten | Reiatsu back | Health back | Devoured points |
| --- | --- | --- | --- |
| Hollow (tier 1) | 6 | 2 | 1 |
| Gillian class (tier 2) | 20 | 4 | 4 |
| Adjuchas class, Arrancar, Privaron (tier 3) | 40 | 6 | 10 |
| Vasto Lorde class, Espada (tier 4) | 100 | 10 | 40 |
| Plus soul (use on it with an empty hand; not in Soul Society) | 10 | 0 | 1, and 10 spirit XP |

**Souls (owner request 2026-12-05).** The meal is no longer instant. Every kill a Hollow-path player makes, of any living creature (players only through the normal PvP rules), leaves a soul where it died: a small wisp of soul fire (`HollowSoul`) that lasts 45 s. Only the killer can eat it for the first 5 s, then any Hollow-path player. Walking into it eats it: the meal in the table above (a Hollow by its class; any other creature by max health, 40 / 120 / 300 / 800 = tier 1 / 2 / 3 / 4; under 40 a small meal of half a tier 1 meal and no Devoured points), 2 hunger, and spirit XP of 0.75 x the kill ladder (Hollows by class, others by max health as `PackKillXp`; under 10 health 3, under 40 health 10), so a Hollow levels about 1.75 x as fast from the same kills. No soul from /test exhibits (`bleachmod.gallery`), Upgrade Arsenal Domain mobs, Proving Pit fighters, or deaths without a player killer. Numbers: `HollowSoul`. Plus souls are still eaten by hand, as before.

Devoured points are one more counter in the Combat lane's `PathData`, next to the Quincy's arrows landed. Each meal fires `Quests.trigger(player, ABILITY, "devour", 1)`. There is no hunger penalty: eating is a bonus, never a need.

### Path rules

- **Hollows.** From stage 2, Hollows below tier 3 never start a fight with the player. It is the same rule the Crown of Hueco Mundo already gives (`SpiritSense.crownSpares`), so the hook only needs "or the player is a Hollow of stage 2 or more". Adjuchas, Arrancar, Vasto Lordes and Espada always fight. At stage 1 every Hollow still hunts the player: Hollows eat each other.
- **Plus souls** flee a Hollow player, as they flee a Quincy.
- **Soul Society.** The `soul_reaper` mobs attack a Hollow player on sight. Jidanbo never lets one pass. Ranks and captain duels are closed (they are Soul Reaper only already).
- **Senkaimon.** A Hell Butterfly never guides a Hollow, so walking through a Senkaimon always drops them into the Dangai, the existing no-butterfly branch. The Garganta is the Hollow's road, and from stage 3 Descorrer opens it.
- **Cannot:** perform Konso, earn Imprint, bind or use an Asauchi or a Zanpakuto, wear the Visored's Hollow Mask. No XP bonus from Hollows (that is the Quincy's). Ginto works at half effect, as for any non-Quincy.
- **Is not a mob.** A Hollow player is not in `ModKeys.HOLLOWS`. Konso, purification and other players' anti-Hollow bonuses do not apply to them.
- **Spiritual pressure** follows the shared formula: level, +5 a stage, +25 in Resurrección. Sekkiseki suppresses a Hollow like anyone else.
- **The pack's shared power keys** (`combat/Stances.java`): Strike is named "Hollow Strike"; Guard stays the ordinary Reiatsu Guard; Sense is named "Pesquisa". Hierro and the Guard never run together: turning one on turns the other off (the same kind of rule as Blut Vene and Blut Arterie). Stance colour: Cero red.
- **Skill tree.** Claw and Sealed Blade blows count as sword blows for the Zankensoki tab, not as bare-handed ones: the sword nodes apply, the Hakuda fist nodes do not. The path's own tab is in `SkillTree.md`, "Hollow (Hollow path)": 9 nodes, 18 points.
- **Creative.** Holding the retired Bound Mask or the Sealed Blade lends the Hollow's keys to anyone (`Progression.md`, "Creative mode").
- **Leaving the path** (the pack's Fate Die, or a switch item): `Progression.forsake` as for every path; in addition a drawn Sealed Blade (and any retired Bound Mask) is removed and Devoured points go back to 0.

### Balance check

Same model as `Balance.md` sections 5 to 7: one target, melee at the full swing rate plus the best technique the Reiatsu allows, damage a second after armour. Nothing here is play-tested.

| Stage | Hollow | Soul Reaper (average) | Quincy | Fullbringer |
| --- | --- | --- | --- | --- |
| 1 (level 0, no armour) | claws 9.6 + Rend 1.1 = 10.7 | 8 to 11 | bow 7 | 9.6 + Bringer Blast |
| 2 (level 20, 10 armour) | claws 12.8 + Rend and Cero 4.4 = 17.2 (97%) | 17.8 | 15.9 (89%) | 18 (100%) |
| 3 (level 40, 18 armour) | Sealed Blade 13.9 + Bala 6.6 = 20.5 (88%) | 23.2 in Bankai | 17.7 (76%) | 25 (108%) |
| 4 (level 40, 18 armour) | Resurrección 22.6 + Bala 4.6 = 27.2 (117%) | 23.2 in Bankai, 34.8 with the mask (150%) | 17.7, × 1.5 for 10 s a minute | True Fullbring since 2026-12-05 (not modelled here; `Balance.md`, "Balance pass") |

- Stage 3 is below a Bankai on purpose: the Arrancar pays no upkeep, so it holds 88% for as long as it likes, where Bankai lasts 162 s. Its 7.5 Reiatsu a second of regeneration is all free to spend, which is why Bala adds more here than in the release.
- Stage 4 sits between a Bankai and a Bankai with the mask. It lasts 110 s against the masked Bankai's 65 s, and it costs health to use its big shot.
- Bala is the best single-target technique on paper (0.9 damage a Reiatsu at 18 armour). Gran Rey Cero is worse on one target (30.8 after armour for 60 Reiatsu) and is there for groups and for the crater.
- Hierro next to Blut Vene: 40% against 50%, and only against blows and shots, but the Hollow can still fight in melee while it is on. A Quincy in Blut Vene cannot shoot at all.
- These figures leave out the pack's shared power keys, as `Balance.md` section 7 does. Finding P2 there (pack attack bonuses multiply fast forms) applies to Resurrección's 1.8 swings too.

### Build list

In order. Each lane edits only its own paths; paths are under `ModSource/src/main/java/com/bleachmod/` unless they start with another folder.

| # | Lane | What | Where |
| --- | --- | --- | --- |
| 1 | Systems Engineer | `PATH_HOLLOW = 4` and `isHollow()`; stage cap 4 for the path; path key `hollow`; `choosePath` accepts it; `/bleach path` knows it | `progression/SoulData.java`, `progression/Progression.java` (`MAX_STAGE_BY_PATH`, `PATH_KEYS`) |
| 2 | Systems Engineer | the skill tab and its 9 nodes; claws count as sword blows | `skill/SkillBranch.java` (`TABS`), `skill/SkillTree.java`, `skill/SkillEffects.java` |
| 3 | Combat Designer | the key set, the Encroachment, the three items, claws, devouring, the stage ladder, Hierro, Resurrección; numbers as constants; Creative lending | new `combat/Hollow.java`; `PathTechnique.java`, `PathStats.java`, `PathData.java`, `Paths.java` (`PATH_KEYS`), `Abilities.java`, `Unbound.java`, `PathEvents.java` (flags, devour, soulbound mask), `Stances.java` (names, colour, Hierro and Guard); item JSON; `ModSource/tools/lang/combat.json` |
| 4 | Systems Engineer | the role roll's fourth row and the four-role weights, after step 3 has the starter and the clear-out to call | `compat/arsenal/RoleRoll.java`, `compat/arsenal/PathBridge.java` (card text), `ModSource/tools/lang/paths.json` |
| 5 | VFX Artist | the new kinds and the release's big moment (`VFX.md`, "Hollow path") | `vfx/VfxKind.java` (append), `ModSource/tools/vfx/`, `client/vfx/VfxMoment.java` (tier), `client/vfx/VfxWatch.java`, `ModSource/tools/lang/vfx.json` |
| 6 | Creature Engineer | lesser Hollows spare a Hollow player of stage 2 or more; `soul_reaper` mobs and Jidanbo treat one as an enemy; Plus souls flee | `entity/SpiritSense.java` and the mobs' target goals |
| 7 | World Builder | a Hollow through a Senkaimon always lands in the Dangai; confirm `Rifts.openRift` can be called for Descorrer | `world/` |
| 8 | Structure Builder | Broken Chain in the three chests | `resources/data/bleachmod/loot_table/chests/` |
| 9 | Client Engineer | path name, stage names and key names on the HUD; a Hierro pip; the pack HUD's path switch | `client/hud/PackHud.java`, `client/hud/StanceTags.java`, `client/hud/AbilityKeys.java` |
| 10 | Quest Engineer | the Hollow chapter (`Quests.md`, chapter 15) | `quest/`, `ModSource/tools/lang/quest.json` |
| 11 | Artist | item textures: Broken Chain, Bound Mask (whole and remnant), Sealed Blade; the worn mask and remnant textures | `ModSource/tools/` texture scripts |
| 12 | Modeler | the Sealed Blade's held model; the worn mask, the remnant and the Resurrección plates, if they are models and not flat planes | `ModSource/tools/` model scripts |
| 13 | Lore Keeper | optional: one history book on how a Hollow becomes an Arrancar. The existing books already cover the classes and the Espada. | `ModSource/tools/books/` |
| 14 | Test Engineer | nothing: the gallery finds the new items and effects from the registries | |

## Shared rules

- A player on one path cannot bind another path's first item ("Your soul already has a shape").
- Asauchi, Zanpakuto and Hollow Mask do nothing for non-Soul Reapers; Kojaku does nothing for others.
- The Senkaimon lets any awakened path through; ranks and captain duels are Soul Reaper only. Espada, the Dangai and the Royal Palace are open to all paths.
- Quests: each path gets its own short chapter mirroring chapters 1 and 2 of the Soul Reaper line (see `Quests.md` when added).
- Hollow path: the Sealed Blade does nothing for the other paths, and the other paths' items do nothing for a Hollow. One exception to the Senkaimon rule above: a Hollow is never guided by a Hell Butterfly and always falls into the Dangai.
