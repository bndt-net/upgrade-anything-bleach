# To test: the Great Forge as one machine (5 December 2026)

Nobody has played this. The model and its three animations were checked in pictures
(`ToTest/shots/forge/great_forge_formed.png`, `frames.png`, `frames_ram.png`, `frames_sparks.png`) and pass GeckoLib's
own loader; the code compiles. It has not been seen in the game, so the side the machine stands on in each rotation is
the main thing to check.

How to get there: Creative, build the Great Forge from the handbook's Structures page (or `/test`), with the hearth
on each of the four sides in turn. A quick way: build it once, then build it again turned a quarter.

## 1. It assembles when the last block goes in

- Place the last block. Expect: the Heart lights, the release burst and the beacon sound play, and the machine grows
  out of the floor in about 4 seconds: the light seal in the floor first, then the hammer gantry and the cog winch,
  the beams, the rafters, the chimney bands, the rope and the tools, the core last; then the hammer drops once.
- Failure: nothing appears, it appears at once without growing, or it grows somewhere other than inside the forge.

## 2. It stands the right way round in all four rotations

- The hammer hangs over the anvil, the chimney bands sit on the brick chimney over the hearth, the cog winch is on
  the side away from the bellows, the rope with the paper zigzags hangs on the trough's side.
- Do this for the hearth to the north, east, south and west.
- Failure: the bands floating beside the chimney, the winch through the bellows, or the gantry through the hearth.
  Say which way the hearth faced.

## 3. It keeps moving

- Watch for half a minute. Expect: the big cog and the small one turn opposite ways, the three rings round the core
  crystal tumble, the floor seal turns slowly, sparks of light run out along the four veins and up the pillars, the
  paper zigzags and the tools sway. Soul smoke and blue flames rise from the chimney top; small motes drift round the
  core.
- Failure: a frozen model, parts jumping back at the end of a loop (every 24 s), or smoke coming out of the wrong
  place.

## 4. The hammer falls with every strike

- Forge a piece on the anvil (heat it, put it on the anvil, strike with the hammer).
- Expect: on every judged strike (perfect, good or miss) the steel ram drops on to the piece, the core flares and the
  cogs jolt; another player standing by sees it too.
- Failure: no fall, a fall when nothing was struck, or the ram stopping above or sinking into the anvil.

## 5. It goes away when the forge breaks

- Break one pillar brick. Expect: the beacon-off sound and the whole machine disappears within a second. Put it back:
  it assembles again.
- Failure: the machine stays on a broken forge.

## 6. Light and the new brick

- Look at it by day, at night, and with a torch-lit room around it. Expect: the machine is lit like the blocks
  around it (not black, not full bright); the seal, veins, core and chimney vents glow in the dark.
- The forge brick is redrawn without the bright blue mortar. Expect: the floor and pillars read calm and the blue
  light stands out.
- Failure: a black or flickering model, or glow parts that do not glow at night. Say if the new brick still looks
  wrong.
- The Forge Heart is redrawn: an iron frame with a diamond core and four veins to the corners. Look at it in the
  inventory and placed before the anvil goes on top; the core is dim when cold and white-hot once the forge is
  kindled (`ToTest/shots/forge/forge_heart_old_new.png`). Failure: the old cracked-vein look, or the kindled core
  not brighter than the cold one.
