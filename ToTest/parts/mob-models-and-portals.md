# Reshaped Hollow models and the two portals

From the "Blockbench remake" session and the portal session it started (closed). Nothing here has been seen in game.

## Senkaimon gate: its own blocks, sliding doors

- Get the parts in Creative (Bleach tab): Senkaimon Threshold, Senkaimon Pillar, Senkaimon Lintel, Shoji Door, two
  Spirit Lanterns, a Hell Butterfly. Or `/locate structure bleachmod:senkaimon_shrine` for a ready gate.
- Build an upright rectangle: Threshold along the bottom, a Pillar column on each side, Lintel across the top, inside
  2 to 5 wide and 3 to 5 tall. Fill the inside with Shoji Doors. Stand two Spirit Lanterns within 3 blocks.
- Use the Hell Butterfly on a door.
- Should happen: the doors slide open and the inside becomes the gate's own surface, not a recoloured Nether portal.
  The butterfly is not used up. Walking in takes you to Soul Society, with a return gate there.
- Also try: leave out one lantern. The message should name what is missing.
- Also try: walk through without a Hell Butterfly in the inventory. You should land in the Dangai tunnel instead.
- Also try: break one frame block of an open gate. The inside should turn back into Shoji Doors.
- Failure: the gate looks like a purple Nether portal, the frame blocks have missing (pink and black) textures, the
  gate does not light, or the lintel faces the wrong way.

## Garganta rift

- Get a Garganta Shard in Creative and use it.
- Should happen: the shard is used up and a rift 1 wide and 3 tall tears open two blocks in front of you, stays about
  20 seconds, then closes. It should look like a black tear in the air, not a portal block in a frame.
- Walk in: you arrive on the surface in Hueco Mundo. Use another shard there to come back.
- Failure: the rift looks like a Nether portal, is see-through from one side only, never closes, or drops you into the
  ground or the air.

## The six reshaped Hollows

These six were "too tall, too narrow" and were reshaped: Shawlong, White, the Horned Vasto Lorde, Vasto Lorde
Ulquiorra and Baraggan in Blockbench, and Harribel again afterwards by her model script.

- `/summon bleachmod:adjuchas_shawlong`, `bleachmod:vasto_white`, `bleachmod:vasto_horned`,
  `bleachmod:vasto_ulquiorra`, `bleachmod:vasto_harribel`, `bleachmod:vasto_baraggan` (or find them in `/test`).
- Look at each one standing, walking and attacking.
- Should happen: each one looks stocky enough for its hitbox (F3+B shows it), the limbs stay joined to the body while
  it moves, and the Cero comes out of the mouth or hand, not from empty air.
- Failure: a limb, wing or tail floats away from the body or spins around the wrong point, a part pokes far outside
  the hitbox, the model sinks into the ground or hovers above it, or a part is untextured.

## Not for testing

The 56 Blockbench remakes in `BlockbenchRemake/` are a comparison set. None of them is in the mod.
