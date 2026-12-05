# Chunks Fade In, the extra mod set, and the effects switched off

From the session "Chunks Fade In fix for Distant Horizons 3.4.0". So far only a bot has run this: it joined a world,
stood still for 90 seconds and took three screenshots. Nobody has played it.

**Where:** Modrinth App, profile `Upgrade-Anything-2.5.0-preview-bleach-0.1.0`. Everything below is already installed
there (112 mods, 4 resource packs). A pack built from the new zip or `.mrpack` should behave the same.

**If the game crashes:** note what you were doing and keep `logs/latest.log` and the newest file in `crash-reports/`
from the profile folder.

## 1. Chunks Fade In with Distant Horizons (the patched mod)

**Skip this section: Chunks Fade In was taken out of the pack on 2026-12-05 (Distant Horizons only).**

- **Join a world.**
  - Should happen: the world loads normally. This is where the unpatched mod crashed.
  - Failure: crash or a frozen loading screen.
- **Fly in a straight line for two minutes** (creative or spectator, sprint-fly), looking ahead.
  - Should happen: new terrain appears softly (a short fade) instead of popping in, and the far-away low-detail
    terrain turns into real terrain without you noticing where.
  - Failure: holes you can see the sky through, a flickering or flashing strip where near and far terrain meet,
    far terrain drawn on top of near terrain, or chunks that pop in with no fade at all.
- **Look at water, clouds and leaves near the edge of the real terrain.**
  - Failure: water or leaves that flash, vanish, or look see-through in a band.
- **Change render distance while in the world** (Video Settings: 16 to 8, back to 16).
  - Should happen: terrain reloads and fades back in.
  - Failure: crash, or terrain that stays missing.
- **Press F3 + A** (reload chunks).
  - Should happen: everything fades back in within a few seconds.
- **Go to another dimension and back** (Nether portal, and Hueco Mundo or Soul Society if you can get there).
  - Failure: crash on arrival, or holes in the terrain after coming back.
- **Play for 15 minutes or more.** The bot only stayed 90 seconds.
  - Failure: crash, or frame rate that keeps dropping the longer you play.

## 2. The two effects you asked to have off

- **Open the inventory (E), a chest and the crafting table.**
  - Should happen: flat, normal screens. No tilting, floating or 3D camera move (Spatial GUI is off).
- **Hold an enchanted sword and a rare item, in first person and in third person (F5), in daylight and in the dark.**
  - Should happen: no glow around the item or your arm (Punchy! glow and Jacaranda's held-item effect are off).
    The same item in the inventory, on armour, dropped on the ground or in an item frame still has its effect.
  - Failure: a glow is still there while holding it. Say which item, and first or third person.
- **Tell me if these were the effects you meant.** If the "inventory and camera thing" or the "glow" is still
  there, describe what you see; the next suspects are CameraOverhaul (camera tilts when you turn or strafe),
  Immersive UI, Inventory Particles and LambDynamicLights (held items light up the ground).

## 3. The extra mod set as a whole (96 new mods, 4 resource packs)

- **Start the game and reach a world.**
  - Should happen: main menu, then a world, with no error screen about missing or clashing mods.
- **Frame rate.** Compare with how the pack ran before.
  - Failure: clearly lower frame rate standing still in a normal area.
- **Hold a Zanpakuto and an Asauchi, first person and third person; swing, block, use an ability.**
  - Should happen: the sword sits in the hand, your own body looks right when you look down, swings look normal.
    Several new mods change how the player's arms and body are drawn (Punchy!, First-person Model, Not Enough
    Animations, Fresh Animations Player).
  - Failure: a second pair of arms, the sword floating or pointing the wrong way, a missing swing, a body part
    missing or stretched.
- **Look at mobs:** villagers, zombies, a few animals, and two or three Hollows.
  - Should happen: vanilla mobs move with the new animations; Hollows look as they did before.
  - Failure: a mob with parts missing, twisted or frozen in a stiff pose.
- **In a NEW world, find a Bleach structure** (`/locate structure bleachmod:` and pick one) **and a village.**
  - Should happen: both are found and stand complete. New village, town and dungeon mods now share the terrain.
  - Failure: a Bleach structure cut into by another building, or `/locate` finding none.
- **Place a few Macaw's blocks** (a path, a fence, a lamp, a roof piece) from the creative tabs.
  - Failure: purple-and-black blocks, or missing names.
- **Listen for a minute outdoors and in a cave.**
  - Failure: sounds cutting out, stuttering or far too loud (three sound mods are new).

## 4. Only if you test the CurseForge zip

- **Import the zip in the CurseForge app.**
  - Should happen: all mods download by themselves. Jacaranda arrives as 1.0.7 there (1.0.8 in the `.mrpack`);
    that is expected.
  - Failure: the app lists files it could not download or asks you to fetch some by hand. Tell me which.
