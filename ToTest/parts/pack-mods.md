# To test: structures spawned by Test Instance Blocks (4 December 2026)

Nothing below has been played. It was only checked on a server with no screen, where all 23 structures built with their mobs. It needs the rebuilt Bleach jar, a creative world and cheats on. The mod pack changes that began in this session (the extra mod set, the patched Chunks Fade In) are covered by the "Chunks Fade In fix" session's own part, not here.

## 1. `/test structures` builds every structure through a test block

- Stand on open flat ground and run `/test structures` (or `/test` for the whole gallery).
- Expect: one chat line saying structures are spawned by Test Instance Blocks. Then the structures appear one after another, each on its own plot with a sign, standing at floor level like the rest of the gallery.
- Expect: no invisible walls around a finished structure. You can walk straight in.
- Expect: each plot has a ladder shaft at its corner. At the bottom is the Test Instance Block.
- Failure: a structure floating on a block of ground or sunk into the floor, an invisible wall you bump into, a plot left empty, a red "Building ... failed" line in chat, or the gallery never finishing.

## 2. Las Noches and Seireitei

- These two are by far the biggest (261 and 163 blocks wide). Watch them in step 1, or run them alone as in step 5.
- Expect: the game stops for a moment when each one starts, then keeps running while it builds. Both finish whole: the Las Noches dome and towers, the Seireitei walls and barracks.
- Failure: a freeze longer than about half a minute, a crash, a cut-off slice (a straight edge where the building just stops), or the server kicking you for a timeout.

## 3. Mobs and people inside the structures

- Walk through a few finished structures: Urahara Shop (1 resident), Hollow Den (3), Soul Burial Ground (5), Seireitei (24), Las Noches (10).
- Expect: the residents are there and behave normally. Chests have loot.
- Failure: an empty structure that should have someone in it, residents standing outside the walls, or two of everyone after rebuilding (step 4).

## 4. Rebuild and clear one structure by looking at it

- Look at a finished structure and run `/test resetthat`. Then look at the same spot and run `/test runthat`.
- Expect: reset empties the plot. Run builds the structure again in the same place with its residents, once.
- Failure: nothing happens, the wrong plot reacts, old mobs stay and new ones are added on top, or the ladder shaft and floor around the plot are left broken with holes.

## 5. One structure anywhere with `/test run`

- Away from the gallery, run `/test run bleachmod:site/urahara_shop`. Try `bleachmod:site/hollow_den` too.
- Expect: the structure is built near you and chat says the test passed. A structure with a cellar or cave stands on a block of ground as tall as that underground part. That is intended here; only the gallery sinks it to floor level.
- Failure: "test not found", a failed test, a box of invisible walls left behind, or a structure with fences, walls and stairs that do not join their neighbours.

## 6. The Test Instance Block's own screen

- Climb down a ladder shaft in the gallery and right-click the block.
- Expect: its screen opens and names the test as `bleachmod:site/<name>`, with a line like "Site: <name>". The Reset and Run buttons do the same as step 4.
- Try one rebuild with a different rotation set on that screen. This has never been run at all.
- Failure: the screen shows an unknown or missing test, Run does nothing, or the rotated structure comes out cut off or partly outside its plot.

## 7. `/test clear` with test-block structures

- Run `/test clear` once while the structures are still being built, and once after they are all finished.
- Expect: building stops, the structures and their residents are removed, and the ground is left clean. Running `/test structures` again afterwards works.
- Failure: a structure keeps building after the clear, mobs are left behind, invisible walls remain, or the second run builds nothing.
