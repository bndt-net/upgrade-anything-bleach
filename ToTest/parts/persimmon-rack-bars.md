# Persimmon tree, drying rack and Sekkiseki bars (new looks)

The persimmon tree has its own wood and a new shape, its leaves carry real fruit and take the biome's colour, the
drying rack is a lashed bamboo frame and the Sekkiseki bars are a stone lattice. All of it was checked in drawn
pictures only; none has been seen in a running game. The two portals are in `mob-models-and-portals.md`.

Everything is in the Bleach creative tab, or use the `/give` ids below.

## Persimmon tree grows and looks right

- Get: `/give @s bleachmod:persimmon_sapling`, plant it on grass with open sky and use bone meal until it grows.
  Grow three or four, they differ.
- Should happen: a short trunk of dark, plated bark that forks into two or three limbs, with a round head of leaves on
  each limb, low and wide. The sapling is a thin stem with four broad leaves, one of them orange.
- Failure: the sapling never grows (or the log shows an error on world load naming `persimmon_tree`), the trunk is
  oak, limbs float apart from the trunk, or leaves start to decay on a tree nobody touched.

## Leaves: see-through, biome colour, fruit

- Get: stand under a grown tree next to a vanilla oak. For every stage at once:
  `/setblock ~ ~2 ~ bleachmod:persimmon_leaves[fruit=0,persistent=true]`, then the same with `fruit=1`, `2` and `3`
  on neighbouring blocks.
- Should happen: you can see sky through the leaves about as much as through oak leaves, and they are the same green
  as the oak beside them. Take a sapling to a swamp or a jungle: they change colour with the oak there too.
  `fruit=1` shows small cream flowers standing just off the leaves, `fruit=2` small green fruit, `fruit=3` orange fruit
  with a green cap. The fruit are little solid bodies hanging under the block and sticking out of its sides, and they
  keep their own colour.
- Do: right-click a block with ripe fruit.
- Should happen: one or two persimmons drop and the block goes back to bare leaves.
- Failure: leaves are solid with no gaps, grey or white, a different green from oak leaves, or pink and black; the
  fruit or flowers are tinted green; fruit is painted flat on the block instead of standing out; every block shows the
  fruit in exactly the same places.
- Also look at: Persimmon Leaves in your hand and in the inventory should be green, not grey.

## Persimmon wood

- Get: `/give @s bleachmod:persimmon_log 16`, an axe.
- Do: place logs upright and on their side; use the axe on one; craft a log into planks; place the planks.
- Should happen: bark of dark square plates, a pale end with a black star-shaped heart; stripping gives pale wood with
  black streaks; one log makes 4 Persimmon Planks, pale boards with black figure. Planks craft into sticks and a
  crafting table like any planks. All three burn and break fastest with an axe.
- Failure: a missing name or picture, the log does not strip, no planks recipe, or the side-lying log shows its end
  on the wrong faces.

## Drying rack

- Get: `/give @s bleachmod:drying_rack`, a few persimmons (`bleachmod:persimmon`). Place racks facing all four ways.
- Should happen: two crossed bamboo legs at each end tied with dark rope, a bamboo pole resting in the two forks, a
  low rail on each side, and four short cords tied round the pole.
- Do: hang four persimmons on it (use them on the rack).
- Should happen: each fruit hangs directly under one of the four cords, between the two end frames.
- Failure: fruit hangs beside the cords or inside a leg, the legs or pole are missing or badly twisted, the rack is
  pink and black, or it looks the same as before (two plain posts and a bar).
- Known: the rack's picture in the inventory still shows the old two-post rack.

## Sekkiseki bars

- Get: `/give @s bleachmod:sekkiseki_bars 32`. Build a straight run five long and two high, a corner, a T, and leave
  one standing alone.
- Should happen: pale stone, three thin square bars to each block, evenly spaced along the whole run with no wider gap
  where two blocks meet; a rail near the top and one near the bottom of every block; a small dressed block where the
  rails meet the middle bar; a dark band with a lilac inlay round every bar at half height. You can see through
  between the bars. A single block alone is one bar with its band and two blocks. The inventory picture is the
  lattice seen from the front.
- Failure: it looks like iron bars in another colour, pieces are missing at corners or where a run meets a wall, the
  rails stop short of the next block, or surfaces flicker.
- Say if: two rails close together where one block sits on another look too heavy; they can be thinned.
