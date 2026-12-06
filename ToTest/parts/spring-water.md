# To test: the White Bone Hell spring and Spring Water potions (5 December 2026)

Nothing below has been played. Checked so far: `gradlew compileJava` passes. The potion effects have no icons yet
(they come with the texture redesign): a missing icon in the effect list is expected for now.

Reach the Kirinden on the Royal Palace with the Kakaku Cannon, or place `bleachmod:healing_spring` from the creative
tab (a few side by side make a pool).

## 1. The spring

- Expect: a milky pool you wade into up to the waist, the water 2 pixels under the rim, no see-through walls between
  spring blocks placed side by side. A slow steam column and a low mist over the surface, bubbles now and then, a
  quiet simmer. Standing in it still heals and clears bad effects.
- Failure: you sink to the floor or float on top, see-through seams between blocks, no steam, a loud or constant sound.

## 2. Bottling

- Use a glass bottle on the spring. Expect: the bottle-fill sound, a puff of steam, a "Spring Water" potion (milky
  white) in your inventory; in Survival one bottle used up. The spring never runs dry.
- Failure: nothing happens, a plain Water Bottle, the bottle not used up in Survival.

## 3. Drinking and brewing

In a brewing stand (blaze powder as fuel):

| Brew | Expect |
|---|---|
| Drink Spring Water | White Bone Hell for 1 minute: slow healing, Reiatsu refills faster, bad effects gone at once |
| Spring Water + redstone | the same for 3 minutes |
| Spring Water + glowstone | White Bone Hell II for 30 seconds, faster healing |
| Spring Water + Reishi Dust | Reishi Infusion: drink with low Reiatsu, about a fifth of the bar comes back at once (two fifths with glowstone) |
| Spring Water + Hollow Fragment | Hollow Ward for 3 minutes (8 with redstone): Hollow hits and Hollow shots hurt about a fifth less |
| any of them + gunpowder, then + dragon's breath | the splash and the lingering form; lingering + arrows in a crafting table make tipped arrows |

- Plain water bottles can't be brewed into Spring Water: it comes from the spring only.
- Failure: the brewing stand refuses an ingredient, a potion with a raw name like `item.minecraft.potion.effect...`,
  a splash potion that does nothing, Reishi Infusion giving Reiatsu to a player who hasn't awakened.
