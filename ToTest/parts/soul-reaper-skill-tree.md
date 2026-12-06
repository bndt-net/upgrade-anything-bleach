# The Soul Reaper branch of the skill tree, rebuilt

Systems lane (skill tree), 2026-12-05. The code compiles and the game tests pass (five skill tests: the table is
sound, stage gates hold, every node changes what it says, the Soul Reaper nodes act, an old save is repaired). The
screens below were photographed by the harness; **nobody has played the new nodes in a fight.** Spec:
`Design/SkillTree.md`. Pictures: `ToTest/shots/skilltree/` (`before/`, `after/`, `before_diagram.png`,
`after_diagram.png`).

Use a survival world with cheats, a Soul Reaper at stage 1 with a sealed sword (Asauchi or Zanpakuto). Open the tree
with the Skills button on the inventory or the Skill Tree key.

## 1. An old world keeps its points (riskiest)

Load a world where a Soul Reaper had bought nodes on the old Hollowfication tab (Hollow Instinct, Devour) or Danku or
Kaido. Should see: on joining, one chat line "The skill tree has changed: N points returned to you ...", and the
returned points show as free skill points. Danku is kept only if Reiraku was bought, Kaido only if Danku is kept.
Everything else you had stays bought. Failure: points lost (free + spent less than before), negative points, the
message every login, or a crash on joining.

## 2. The Soul Reaper branch at each stage

The tab has three sword sections side by side, each under its own seal: Asauchi, Shikai, Bankai (16 nodes).

- Stage 1: the whole tab fits on screen when it opens. Asauchi nodes are buyable (Jinzen, Asauchi Bond, Sealed Edge,
  then Light Blade at level 5 and Inner World at level 8). Shikai and Bankai nodes show a stage badge; hovering one
  says "Needs the Shikai stage" and clicking buys nothing. No Hollow or mask nodes anywhere.
- `/bleach stage 2`, then `/bleach stage 3`: the Shikai section, then the Bankai section, become buyable.
- `/bleach stage 4` (Visored): a fourth seal, Visored, appears to the right with seven mask nodes, and the side panel
  lists it as its own discipline. Should see all four sections on the tab without scrolling.
- Creative: every node and the Visored section show at any stage; prerequisites and points still apply.

## 3. The new effects

- Jinzen (2 ranks): sneak and stand still with the sealed sword in hand. Reiatsu climbs about 1 a second faster.
- Asauchi Bond: an Asauchi's Imprint grows faster (30% at 3 ranks) when you kill with it.
- Sealed Edge and Light Blade: with the Asauchi or sealed sword in hand, blows hit a little harder and the swing bar
  refills a little faster (8% at 2 ranks). Both stop the moment you release.
- Inner World: drop under a quarter of your health with the sword in hand. Should see "Your sword's spirit holds you
  up" and Resistance for 5 s; not again for 90 s.
- Shikai section, in Shikai only: Shikai drains slower (Shikai Control), techniques hit harder and cost less (Shikai
  Technique, Shikai Economy), Shunpo costs less (Released Shunpo). Seal the sword and the numbers go back.
- Call the Name: release the sword; for 6 s white sparks and melee blows about 15% harder.
- Bankai section, in Bankai only: slower drain, harder techniques, +10% run speed at 2 ranks of Bankai Speed, 12% less
  damage taken (Bankai Mastery).
- Bankai Burst: release Bankai with zombies around you. Should see an explosion puff and sound, foes within 5 blocks
  take 8 damage and fly back; a second release within 30 s does nothing extra. Failure: hits you or your tamed
  animals, fires on Shikai, fires every tick.

## 4. The Common Tree

Four columns, Hoho, Zanjutsu, Hakuda, Kido, no gold Cross-Art nodes. Senka sits at the bottom of Hoho (needs Long
Stride), Shunko at the bottom of Hakuda (needs Throw). The Kido doctrines read Kansho (damage) and Eishohaki (cost);
buying one locks the other. Danku now follows Reiraku, Kaido follows Danku. Failure: a link line crossing through
another node, a name overlapping another.

## 5. The Quincy, Fullbringer and Hollow tabs (added later the same day)

Each of the other paths' tabs now has 16 nodes in sections side by side under their own seals, like the Soul Reaper's:
Quincy: Heilig Bogen, Blut, Vollstandig. Fullbringer: Soul of Matter, Clad Fullbring, Completed Fullbring. Hollow:
Hollow, Adjuchas, Arrancar, Resurreccion. Game tests cover the numbers and keystones; nobody has played them. Use
`/bleach path quincy` (or `fullbringer`, `hollow`) and `/bleach stage 2`, `3`, `4`.

- Old world (riskiest): a Quincy, Fullbringer or Hollow who had bought Blut Vene, Clad Armour, Bala or Gran Rey Cero
  before reaching the stage those now wait for. Should see the "N points returned" chat line once and those points
  free again. Failure: points lost, the message every login.
- Each stage: the whole tab fits when it opens; a section waiting for its stage badges its nodes with the path's own
  stage name ("Ginrei Kojaku", "Clad", "Adjuchas"), and hovering says "Needs the Ginrei Kojaku stage", never
  "Shikai".
- Quincy: Ginrei Kojaku keystone, shoot one zombie with Heilig Pfeil five times in a row; the fifth hits about 10%
  harder. Sklaverei: enter Vollstandig with zombies within 6 blocks; they take 4 damage each and your Reiatsu bar
  rises; not again for a minute.
- Fullbringer: Own Fullbring in Clad: Scaffold reaches a little farther, Giant has more armour toughness, Boots runs
  faster (F3 shows the attribute). Fragment Hunter: kill a Hollow, Reiatsu +8. True Fullbring: enter the Completed
  form hurt; you heal 4 and get yellow Absorption hearts.
- Hollow: Pesquisa, at the Arrancar stage hostile mobs within 32 blocks glow, refreshed every 5 s. Ravenous: kill a
  Hollow under half health, heal 4. Release Roar: enter Resurreccion with zombies around; a ravager roar, they take
  6 damage and are slowed.
- The second-release nodes (Halo, Mantle of Light, Completed Will, Hardened Form, Unchained Form, the speed nodes)
  only count in that form: leave it and the run speed drops back.

Pictures: `ToTest/shots/skilltree/after/screenshots/tree_quincy_*.png`, `tree_fullbringer_*.png`,
`tree_hollow_*.png`, and the bottom three panels of `after_diagram.png`.

## Known

The 15 new Soul Reaper nodes, the 25 new Quincy, Fullbringer and Hollow nodes, and the new section seals borrow other
nodes' icons until the Artist draws their own (`SkillTree.ICON_STAND_IN` lists them).
