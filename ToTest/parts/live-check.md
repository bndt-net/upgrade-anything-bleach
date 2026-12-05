# Live check of the whole pack (automated)

Run 2026-12-04 on the build after `v0.1.0-preview4`, with all 106 mods of the Shonen Awakening profile plus the new
Bleach and Upgrade Arsenal builds. Nobody played this: a stand-in operator player typed the commands on a headless copy
of the pack, and a scripted client opened the screens and took screenshots. What is left below is what only a person
at the keyboard can judge.

## What was checked, and passed

- **The pack starts.** The client reaches the title screen and loads a world with every mod. The server copy (the 62
  mods that run on a server) starts with no errors from either mod.
- **Every command of both mods (about 340).** `/bleach`, `/test` (`/bleachtest`) and all 21 Upgrade Arsenal roots ran
  in one world: reads, wrong arguments, player changes, spawns, the horror events, the full `/test` gallery (it builds
  all 2472 steps), its teleports, its animation and effect loops, and `/test clear`. No command crashed or logged an
  error.
  - Wrong arguments give a clear message. Mob and boss spawns work, and the follow-up commands (`pose`, `act`, `phase`,
    `free`, `clear`) find their mob.
  - `/bleach spirit <id>` works while an Asauchi is held.
  - `/test anim` plays on 24 gallery mobs.
- **Screens (24 screenshots):**
  - The Awakening card screen.
  - For each of the four roles, the HUD and the skill tree.
  - The Upgrade Arsenal quest screen, the Artifacts screen, the squad map and team screens, the creative inventory,
    the Grand Compendium and the Soul Reaper's Handbook.
  - The `/bleach info` and `/bleach pressure` replies.
  - The Reiatsu Goggles worn by a player with no awakening: the Fishbone D shows with its panel "8 Faint", and the
    goggles show on the head in third person.

## Fixed by this check

- **`/titan spawn` never worked.** Every kind answered "The Titan could not be spawned there", although the Titan was
  made. Fixed in Upgrade Arsenal `TitanMobs`; all kinds now spawn. Failure: that message again, or two Titans from
  one command.
- **Artifacts screen:** the "Enhance x1" and "To next level" labels ran into each other. Labels too wide for their
  button are now drawn smaller; this applies to every Upgrade Arsenal button.
- **Chat on joining:** Distant Horizons put a five-line "G1 Garbage collector detected" warning in chat. The pack now
  ships a Distant Horizons default with that chat warning off, through Default Options. It only takes effect on a
  fresh install, like the key defaults.

## Still for a person

- **Power wheel:** hold Left Alt. A scripted press cannot hold a key.
- **Pause menu:** Escape opens it, and the Mods list shows both mods.
- **Goggles:** the aura look and the faint teal edge tint (too subtle to judge in a small screenshot), and Hidden on a
  sneaking second player.
- **Charm slots:** the survival inventory toggle. Creative opens the creative tabs instead.
- **Moves in play:** everything in `mob-attacks-and-goggles.md` and `powers-and-looks.md`.
- **Your existing Modrinth profile:** JourneyMap still says "Press [J]", and J is also spirit sense. The pack's
  defaults move JourneyMap to 0 only on a fresh install; in an existing profile press Reset on that key.

## How to run it again

From `ModSource`, with `JAVA_HOME` set as in the project notes:

1. Copy the profile's mods into `run-pack/mods` (client) and `run-pack-server/mods` (server, without client-only mods).
   Both folders are git-ignored.
2. Commands: `.\gradlew.bat runPackServer -Pcmdcheck=<list.txt>`. Each line is a command, `#wait N` waits N ticks.
   Results go to `<list.txt>.results.tsv` (`devtest/CommandCheck`).
3. Screens: set `JAVA_TOOL_OPTIONS` to `-Dupgradearsenal.shots=<folder> -Dupgradearsenal.shots.script=<script.txt>`,
   then `.\gradlew.bat runPackClient`. `bkey key.keyboard.k` presses a key (`client/devtest/ShotKeys`).
