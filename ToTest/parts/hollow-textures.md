# High-detail Hollow textures and four remodelled creatures (Modeler)

The 21 roster Hollows were repainted 2 to 3 times finer on the same models, the Vasto Lorde got markings, and
Runuganga, Hooleer, Harribel and the Bawabawa mount were modelled again from scratch. All of it has only been seen in
still renders, never in play. (Harribel and five reshaped Hollows were touched again later by the Blockbench remake
session; see `mob-models-and-portals.md` for those shapes.)

Setup for all groups: creative mode, daytime. Summon a figure that stands still with
`/summon bleachmod:<id> ~ ~ ~ {NoAI:1b}`, or build the whole row with `/test mobs`.
Pictures to compare against: `ModSource/tools/preview/hd/_roster_before_after.png`,
`ModSource/tools/preview/hd/_vasto_before_after.png`, `ModSource/tools/preview/redesign/_four_before_after.png`.

## 1. The texture sits on the model correctly

- Summon `hexapodus`, `acidwire`, `grand_fisher`, `gillian`, `adjuchas_grimmjow` and `vasto_white`; walk round each.
- Should look like: the same creature as before, only sharper: plates and seams on hide, cracks and stains on bone
  masks, strands in fur, folds in the Gillian's cloak.
- Failure: a scrambled or shifted skin, a part showing a tiny copy of the whole texture, pink and black squares.
  `vasto_white`, `vasto_horned`, `vasto_ulquiorra`, `vasto_baraggan` and `adjuchas_shawlong` are the ones to check
  hardest: their models were reshaped by hand and the new texture was painted for the unreshaped layout.

## 2. Eyes still glow

- At night or in a dark room look at `fishbone_d`, `shrieker`, `adjuchas_shawlong`, `vasto_baraggan`, `hooleer`.
- Should look like: the irises glow exactly where they are drawn (yellow, purple for Baraggan, orange for Hooleer).
- Failure: dark eyes, glow shifted off the eye, or the whole body glowing.

## 3. Vasto Lorde markings

- `vasto_horned`: black lines from the chest hole to the shoulders and down the flanks, a black band above each red
  cuff. Known weak spot: the lines break where the chest steps in and out; say if that reads as a glitch.
- `vasto_ulquiorra`: three black drips under the chest hole, veins in the wings.
- `vasto_baraggan`: gold stays yellow (not orange), engraved bands on the crown, a paler dusty hem on the cloak.
- Failure: markings on the wrong body part, or smeared across the sides.

## 4. The four remodelled creatures

- `runuganga`: a hunched sand giant rising from a dune, spine fins, sand pouring from elbows and shoulder. Let it
  attack (no `NoAI`): the hands should close into a grab. Failure: arms or fingers detached, model sunk in or
  floating above the ground, hits landing far from what you see (hitbox is 6 x 8 blocks).
- `hooleer`: a sagging black mass, one lidded eye, a jaw that opens, long arms with thin fingers. Let it use its
  breath and its Gillian summon. Failure: the jaw or eyelids do not move, arms stick out stiff, fingers poke far
  outside the 8 x 9 hitbox (they reach about half a block past it by design).
- `vasto_harribel`: visible face with green eyes, layered blonde hair, shark-fin shoulders, blade on her right
  forearm. Watch her walk and slash. Failure: the blade arm reads as a shield, hair clips through the back, legs
  slide.
- `bawabawa`: tame it with 3 Hollow Bait and ride it across sand. Should look like: you sit on the woven blanket,
  not inside the body or above it; the body waves as it moves; the tail fin lifts. Failure: rider offset from the
  blanket, body segments separating in the wave, reins stretched oddly.

## 5. Shimmer and speed

- Back away from `gillian`, `runuganga` and `grand_fisher` to 20 and 40 blocks and strafe.
- Should look like: the surface settles into calm tones with distance.
- Failure: sparkle or crawling stripes. These textures are up to 1536 x 1536; also say if the game stutters the
  first time many Hollows come on screen in Hueco Mundo.
