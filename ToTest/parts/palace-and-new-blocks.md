# To test: 20 new blocks, 5 decorations, 3 trees, the bigger Royal Palace, Squad Zero, the Soul King's Crystal (5 December 2026)

Nothing below has been played. Checked so far: `gradlew build` passes, the GeckoLib loader accepts every new model,
and the textures, models and structure layouts were looked at in drawn pictures:
`ModSource/tools/preview/expansion_blocks.png` (textures), `ModSource/tools/preview/models/_squad_zero_sheet.png`
(NPCs and crystal), `ModSource/tools/preview/structures/<id>.png` (structures; the preview tool draws vanilla
stand-ins for the new blocks, so judge their look in game only). Structures change only in newly generated chunks:
use a new world.

## 1. The new blocks in the creative tab

- Find and place: Ishidatami Paving (+ Slab, Stairs), River Stone (+ Wall), Weathered Plaster, Vermilion Planks,
  Vermilion Pillar, Black Lacquer Planks, Soul King Marble, Gold Leaf Trim, Cedar Log, Cedar Planks, Cedar Leaves,
  Cedar Sapling, Maple Log, Maple Leaves, Maple Sapling, Ginkgo Leaves, Ginkgo Sapling.
- Expect: every block has its texture (no purple-and-black squares), slabs and stairs join like vanilla ones, the
  pillar and logs turn with the face you place them on.
- Build a 5 x 5 wall of Weathered Plaster: most blocks show only cracks, about one in four a patch of fallen plaster
  with lath behind; the cracks don't line up in a grid.
- Recipes in the recipe book: stonecutter shapes for ishidatami, river stone and marble; maple logs craft into Rukon
  Planks (maple has no planks of its own).
- Failure: a missing texture, an item with no name, a block that drops nothing when broken with the right tool.

## 2. The five decorations

- Taiko Drum: use it with an empty hand, a deep drum sound and a note.
- Incense Burner: gives light and a thin wisp of smoke.
- Sword Rack, Byobu Screen: turn to face you when placed; the sword lies on the rack, the screen zig-zags.
- Shishi-odoshi: placed near you, it clacks every 15 to 25 seconds; walk 30 blocks away and it stops.
- Failure: a model that floats, sticks out of its block or shows the wrong side; a hitbox that doesn't match.

## 3. The three trees

- Bone-meal each sapling on grass. Cedar: tall narrow cone, 12 to 20 high. Maple: small wide red tree, 6 to 8.
  Ginkgo: upright golden tree on a grey trunk, 9 to 13.
- In a new Soul Society world: cedar groves in the Rukongai hills, maples scattered in the plains and hills, a rare
  lone ginkgo in the plains.
- Leaves decay when the trunk is cut and drop saplings and sticks.

## 4. The structures' new look (new world)

Layouts are unchanged; only materials, trees and decorations are new. Visit with `/locate structure`:
- Seireitei: paved avenues, river stone footings, vermilion gate posts, ginkgo in the shop streets, cedars on Sokyoku
  Hill, black lacquer and folding screens in the First Division and Kuchiki manor, shishi-odoshi by the ponds.
- Torii shrine and roadside shrines: vermilion torii, paved approach, incense burners.
- Rukongai village, Shiba House, burial ground: river stone footings and weathered plaster.
- Academy dojo, Urahara shop camp, Visored warehouse: taiko drum, sword racks.
- Failure: a fallback block that looks out of place (a barrel where a drum should be), a tree growing through a roof.

## 5. The Royal Palace, bigger (new world; reach it with the Kakaku Cannon)

- Expect: you still land on the landing disc. The whole palace is about a quarter bigger every way (about 247 x 192):
  bigger islands, longer bridges, the castle grown with its island. White marble and gold trim, vermilion and black
  lacquer inside, golden ginkgo trees, a taiko drum at the landing gate.
- All four chests are still there (shrine, Gatonden, Hooden, Senjuden) and the Reforging Pool at Hooden.
- `/locate structure bleachmod:royal_palace` now points about 64 blocks south of the landing (the structure starts
  there so it can reach its far islands). That is expected.
- Failure: landing in the air or off the disc, an island cut off at a chunk edge, a bridge that stops short.

## 6. Squad Zero

- At their stations: Ichibe Hyosube (temple), Tenjiro Kirinji (Kirinden spring), Kirio Hikifune (Gatonden hall),
  Oetsu Nimaiya (Hooden forge), Senjumaru Shutara (Senjuden weaving hall). Also from their spawn eggs (white with
  gold spots).
- Expect: each stands at its post and turns to look at you within 8 blocks. Using one with an empty hand gets one of
  four lines about its station. They can't be hurt (even in Creative), pushed or provoked; Hollows ignore them; their
  pressure never slows you and yours never scares them.
- They have no attacks, by your choice.
- Failure: a Soul Reaper look instead of their own, Steve, a missing texture, one wandering off, one taking damage.

## 7. The Soul King's Crystal

- On the castle's top tier, or from the creative tab.
- Expect (redesigned the same day after the anime): a glowing crimson six-sided crystal with long points top and
  bottom, hanging just off the floor on four thin wires that run up to a ceiling 6 blocks above. Inside, the Soul
  King as a dark limbless silhouette; thin red shards orbit it and the core glow breathes. It can't be broken in
  Survival.
- Look at it from several sides and through other glass or water: the see-through crystal is the newest render
  setting and the most likely to look wrong (the figure vanishing, faces drawn in the wrong order).
- Failure: an invisible block, a crystal you can see only from one side, the figure not showing through.
