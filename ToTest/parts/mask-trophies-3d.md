# To test: the Hollow mask trophies as 3D masks (5 December 2026)

Nothing below has been played. Checked so far: the 40 block models were drawn by two renderers (the model script and
Blockbench), and `compileJava` passes. Pictures: `ModSource/tools/preview/models/_mask_blocks.png` (each Hollow's head,
the floor trophy, the wall trophy) and `_mask_blocks_items.png` (inventory icons).

All 20 mask trophies (`<hollow>_mask`, from the creative tab or the bosses' drops) are now a 3D model of that Hollow's
own mask, built from the mob's head: horns, teeth, crest, eye colour and markings.

## 1. Placing them

- Place a few on the floor and a few on a wall (click the side of a block).
- Expect: on the floor, the mask sits on a small wooden stand facing you. On a wall, the back of the mask is flush on a
  wooden plaque. Horns and antlers may stick out past the block by up to half a block (Apacci, Yylfordt, the Vasto
  Lorde), like a dragon head.
- Ulquiorra's horns sweep back. On a wall their tips go into the wall and are hidden: expected.
- Failure: a missing-texture (purple and black) mask, a mask facing the wrong way, a mask floating off its plaque.

## 2. Clicking and breaking

- The outline and hitbox now cover the mask's face, not just the thin old plaque. Clicking the mask hits it; horns
  outside the block don't.
- Failure: clicks passing through the mask, an outline far from the mask.

## 3. The item

- In the inventory, in the hand and in an item frame, each shows the 3D mask, turned slightly like a mob head.
- Failure: a flat square icon, a mask cut off or far too small in its slot.

## Known choices

- Hooleer has no clear mask of its own: its trophy is the small horned skull from the top of its body.
- Harribel's trophy is only her jaw mask, because that is all her mask is.
- Baraggan keeps his gold crown.
