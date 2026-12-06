# To test

What the owner should try in the game, collected from every session on 2026-12-04 for release `v0.1.0-preview4`.
**Nobody has played any of this.** What has been checked is automated: both mods compile, the data loads on a server
with no player, and models and textures were looked at in drawn pictures.

- The lists themselves are in `parts/`, one file per session, each with: how to get there, what to do, what should
  happen, what counts as a failure.
- Tell any session what you saw. Results are written down in `Results.md`, and a failure goes back to the session
  that owns the feature.
- A session that finishes something nobody has played adds it to its own file in `parts/`.

## Which install to use

Install the new pack as a **fresh instance** from `UsableModpack/` (or from the GitHub release): the CurseForge zip in
the CurseForge app, or the `.mrpack` in the Modrinth App or Prism. The new key defaults apply by themselves only on a
fresh install; an existing profile keeps its old keys. Use a creative world with cheats on unless a step says
survival.

If the game crashes, note what you were doing and keep `logs/latest.log` and the newest file in `crash-reports/`.

## Start here (about 15 minutes)

These decide whether anything else can be tested. Stop and report at the first failure.

1. **The pack starts.** Reach the title screen with no error screen. "Default Options" is in the Mods list; it has
   never been loaded in this pack before. (`parts/key-conflicts.md`, `parts/create-style-multiblock.md` 1)
2. **A world loads** and you can fly around for a minute without holes in the terrain or a crash.
   (`parts/chunks-fade-in.md` 1)
3. **Controls screen.** Options > Controls > Key Binds: one section "Shonen Awakening" with "Power: Move 1" and so
   on, no Bleach section, no red entry on a power key. (`parts/key-wiring.md`, `parts/key-conflicts.md`)
4. **Awaken.** Press K, pick the Reiatsu card. The role names spin and land on one role, and you get that role's
   item and one Fate Die. (`parts/create-style-multiblock.md` 2)
5. **The power keys.** Z releases, V technique, B step, N mask, M casts the marked move, K opens the Bleach skill
   tree, R turns Empowered Hits on, `[` guards, J opens spirit sense. One key press does one thing.
   (`parts/key-wiring.md`, `parts/create-style-multiblock.md` 12)
6. **The gallery.** On open ground far from spawn run `/test`, then `/test here confirm`, and wait 2 to 4 minutes.
   Every mob, item, effect and structure of the Bleach mod is laid out. Most of the "looks" lists below can be
   judged from here. (`parts/mod-files-error-check.md` 1, `parts/pack-mods.md`)

## Then, in this order

| # | Area | File in `parts/` | Features |
|---|---|---|---|
| 1 | Roles, role roll, Fate Die, resets, skill tree, Creative attacks, big moments, Hollow Mask on the face, the Hollow role (20 to 24) | `create-style-multiblock.md` | 24 |
| 2 | Power keys: Empowered Hits, guard, spirit sense, move wheel, key names | `key-wiring.md` | 9 |
| 3 | Other mods' keys moved off the power keys | `key-conflicts.md` | 8 |
| 4 | Senkaimon gate, Garganta rift, the six reshaped Hollows | `mob-models-and-portals.md` | 3 |
| 5 | Worn armour: all 40 pieces | `armour.md` | 15 |
| 6 | Hollow textures and four remodelled creatures | `hollow-textures.md` | 5 |
| 7 | NPC textures: captains, Espada and the rest | `npc-textures.md` | 8 |
| 8 | Giant groves in Overworld forests; decoration blocks, banners, building materials and their recipes | `decoration-blocks.md` | 8 |
| 9 | Persimmon tree, drying rack, Sekkiseki bars | `persimmon-rack-bars.md` | 5 |
| 10 | Structures built by `/test structures` | `pack-mods.md` | 7 |
| 11 | Passive wildlife: eleven creatures | `passive-mobs.md` | 12 |
| 12 | Hunter x Hunter mobs as 3D models | `hxh-mob-skins.md` | 7 |
| 13 | ODM gear: winch, steering, auto refuel, 3D model | `odm-gear.md` | 6 |
| 14 | The extra mod set, the effects switched off (Chunks Fade In since removed: skip its section) | `chunks-fade-in.md` | 4 |
| 15 | `/test` gallery on a server, Gigai Charm after quitting on the death screen | `mod-files-error-check.md` | 2 |
| 16 | Suspected defects found by reading the code; playing confirms or clears each | `audit.md` | 15 |
| 17 | The Great Forge once built: the animated machine over it, the new forge brick | `great-forge-machine.md` | 6 |
| 17 | Structures further apart, and still enough of them (needs a new world) | `structure-spacing.md` | 4 |
| 18 | Pack integration (quests, HUD, charm slots), terrain marks, far terrain wait, held weapons, sounds, boss bars, loot rule | `main.md` | 12 |
| 19 | Shikai release and attack looks, Hyorinmaru's 3D ice, Bankai weather (sky, fog, snow) | `shikai-ice-weather.md` | 3 |
| 20 | 20 new blocks, 5 decorations, 3 trees, structures' new look, the bigger Royal Palace, Squad Zero, the Soul King's Crystal (needs a new world) | `palace-and-new-blocks.md` | 7 |
| 21 | The White Bone Hell spring: bottling Spring Water, its potions and brews | `spring-water.md` | 3 |
| 22 | The 20 Hollow mask trophies as 3D masks: floor and wall, hitbox, item | `mask-trophies-3d.md` | 3 |
| 22 | Spiritual pressure readout: the six reiatsu flames, goggles panel, HUD config | `pressure-hud.md` | 4 |
| 23 | Fullbringer rework, one set of keys, the Hollow without a mask item | `fullbring-rework.md` | 5 |
| 24 | Own first-person view of charges and shots, Acid Spit, stronger small moves | `vfx-firstperson-acid.md` | 3 |
| 25 | Passive animals at vanilla-like spawn rates, no big clusters | `passive-spawns.md` | 4 |
| 26 | Structures generate with the world, the district shifter altar (needs a new world) | `worldgen-structures.md` | 3 |
| 27 | The Shrine of Surrender: the altar, the shrine's animated look, the kneeling ritual | `surrender-shrine.md` | 6 |
| 28 | Flash steps up and down ledges for every path, stronger stage-1 moves, the 0.5 s cooldown floor | `flashstep-early-balance.md` | 4 |
| 29 | The skill tree rebuilt: four arts in the Common Tree, the Soul Reaper tab's Zanpakuto line, Visored only at stage 4, Quincy, Fullbringer and Hollow tabs in stage sections, refunds on login | `soul-reaper-skill-tree.md` | 6 |

Not in this version: `hxh-contents.md` has nothing to test, six lists are new in `v0.1.0-preview5`
(the release after `v0.1.0-preview4`), and two are newer still (listed after them):

- `new-structures.md`: four new structures, one per anime (the Menos Rift, Yasohachi Bridge, Kite's Survey Camp, the
  Cadet Corps Training Ground), and the skill tree without its inventory icon.
- `key-powers.md`: a move on each of Z, V, B and N for every role at every stage, with Sneak variants.
- `powers-and-looks.md`: the Cero by stage, charge-ups, the crosshair text that fades, the Hollow stage look, the
  role roll on the pack's card reel, the redrawn 3D Quincy bows and their charge light, new effects and impacts,
  attack poses, and the screen fixes from the UI check.
- `pack-seams.md`: where the two mods meet. Pack gates and rewards for a Reiatsu player, Titan kills, pressure on
  pack mobs, sight both ways, Titan form, friends spared, death, the Recall Talisman, protected structures.
- `live-check.md`: an automated run of every command of both mods and a screenshot tour of the screens in the full
  pack. What passed, the three defects it fixed (`/titan spawn`, the Artifacts buttons, a chat warning on joining),
  and what is still for a person.
- `mob-attacks-and-goggles.md`: the Reiatsu Goggles, a mob's Cero drawn like the player's in its own colour, one
  unique attack for each regular Hollow, two signatures and a regular attack for each of the 17 bosses, all with
  wind-ups, animations and effects.

New in `v0.1.0-preview6` (Shonen Awakening 2.5.2):

- `hxh-more-passive-mobs.md`: four new passive Hunter x Hunter creatures (Bubble Horse, Hemotropic Butterfly,
  Small-billed Swan, Fisher Bird).
- `aot-jjk-passive-mobs.md`: four new passive creatures, two from Attack on Titan (Okapi, Paradis Gull) and two from
  Jujutsu Kaisen (Kogane, Takeru).
- `powers-and-looks.md` sections 13 to 15: the ground marks of about 30 more attacks, the held Cero (hold up to 3
  seconds, power by charge), each Bankai's own burst, and the Cero as a comet beam with a spiral charge.
  `bankai_cero_ingame.png` shows what they should look like.
- `structure-spacing.md`, last section: fewer structures in Soul Society (use a new world).
- Nen (Upgrade Arsenal): damaging Nen moves now also hit passive mobs and villagers, and strikes leave craters. Your
  pets, allies and players outside PvP are still spared.

With that later build three statements above and in `create-style-multiblock.md` change: N is no longer the mask
(the Hollow Mask is Sneak + Z; N is each role's fourth move), the role roll plays the card reel instead of spinning
names, and the skill tree in Creative shows your own role's branch only.

## Known before you start

- **Hollow role.** Finished at 11:05 and the newest thing here: sections 20 to 24 of `create-style-multiblock.md`.
  Known gaps: no HUD mark for Hierro, no 3D held model for the Sealed Blade, cooldowns not shown on the move slots.
- **Far terrain.** Distant Horizons needs about three minutes of standing still before far terrain shows
  (`main.md` 1). That wait is not a failure.
- **Structure spacing** shows only in chunks generated with this build: use a new world.
- **Awakening in the log.** The automated tests logged "could not record the Reiatsu path" for their stand-in
  players. If step 4 above gives no role, no item or no HUD, say so and keep `logs/latest.log`.
- **Existing profile.** The moved keys of JourneyMap, Traveler's Backpack and voice chat show up only on a fresh
  install, or after pressing Reset on each entry.
- **Needs two players or a server:** `audit.md` 15, `mod-files-error-check.md` 1.
- **Not in the mod:** the 56 models in `BlockbenchRemake/` are a comparison set only.
