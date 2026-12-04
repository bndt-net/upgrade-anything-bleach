# Key conflicts session

The pack now ships key defaults so that no other mod's action sits on an Upgrade Arsenal key. None of it has been played. It needs the rebuilt pack: the new mod (Default Options) and three new config files are only in a new build.

**Which install to use.** The new keys apply by themselves only on a **fresh install** of the rebuilt pack. Your existing Modrinth profile keeps its old keys, so there the checks from "Power keys" down will fail until you do the "Existing install" step first.

## The pack still starts (new mod: Default Options)

- How: install the rebuilt pack as a new instance and start it.
- Should happen: you reach the title screen. Default Options is in the Mods list.
- Failure: a crash, an error screen that names Default Options or Balm, or the game not reaching the title screen. This is the riskiest item: the mod has never been loaded in this pack.

## Power keys do only their power

- How: in a world, with a power awakened (press K to pick one if you have none).
- Do: press Z, V, B, N, M, H and J one at a time, then hold Left Alt, then press R and `[`.
- Should happen: only the Upgrade Arsenal action each time (technique, next technique, Cursed Sight, wheel, punch, Reinforcement).
- Failure: anything else also happens. Examples: the JourneyMap map or a waypoint window opens, a backpack opens, the voice chat menu opens, a microphone or voice chat message appears, the minimap changes, an item-inspect animation plays, the mouse comes free.

## O opens Artifacts

- How: in a world, no screen open, press O.
- Should happen: the Artifacts screen.
- Failure: Minecraft's friends list or its "enable friends" question opens, or nothing happens.

## Sprinting and pressing B leaves the narrator alone

- How: fresh install. Hold Left Ctrl to sprint and press B.
- Should happen: technique 3 (or Shunpo), and no narrator.
- Failure: a "Narrator" message appears or a voice starts reading. On an existing install this is expected until you turn off Options > Accessibility Settings > Narrator Hotkey.

## The moved actions work on their new keys

- 0: JourneyMap's full map opens. 0 again closes it.
- Ctrl+0: the minimap hides, then shows.
- F7: JourneyMap's new-waypoint window opens.
- `]` while wearing a Traveler's Backpack: the backpack opens.
- F9: the voice chat menu opens. Check that it has buttons for mute, disable voice chat and hide icons, because those three no longer have keys.
- Inside the full map, press B: a new-waypoint window opens there too.
- Failure: a key does nothing, does a second thing as well, or the voice chat menu lacks those buttons.

## Quests, ping and Quick Actions are clean

- I: only the Quests screen. Failure: your held item also plays an inspect animation.
- `` ` `` (hold): only the squad ping. Failure: a Spatial GUI picker opens.
- G: only Minecraft's Quick Actions. Failure: an inspect animation plays, or names appear or vanish on the minimap.

## The Controls screen shows the new keys

- How: fresh install, Options > Controls > Key Binds.
- Should happen: JourneyMap full map on 0, minimap on Ctrl+0, create waypoint on F7; Traveler's Backpack open on `]`; Voice Chat on F9. No red entry on any Upgrade Arsenal key. Minecraft's Friends, Jacaranda, Punchy!'s inspect keys and Spatial GUI's two keys show no key.
- Failure: an Upgrade Arsenal entry is red, or one of the keys above still shows its old letter.

## Existing install: Reset gives the pack's key, and your own keys stay

- How: your current profile, updated to the rebuilt pack. Options > Controls > Key Binds.
- Do: press Reset on JourneyMap's full map entry.
- Should happen: it becomes 0, not J. Nothing else changed by itself: every key you set before is as you left it.
- Then: set any key to a choice of your own, close the game, start it again.
- Should happen: your choice is still there, and Punchy!'s two sword inspect keys show no key.
- Failure: Reset gives J, your own keys were changed by the update, or your choice is gone after the restart.
