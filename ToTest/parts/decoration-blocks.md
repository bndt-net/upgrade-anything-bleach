# Decoration blocks and building materials

Nothing here has been opened in the game yet. It compiles, the data pack loads on a test server, and the shaped pieces were only looked at in an offline render. The giant groves (first section) are in Upgrade Arsenal, not in the Bleach mod; they passed a self-test on a test server and were never seen in a real world.

Where to find everything: creative tab **Bleach: Building & Furnishings** (the new blocks are at the end of the building list and the end of the furnishing list). Or `/give @s bleachmod:<id>`, for example `/give @s bleachmod:gotei_banner`.

## Giant groves (Upgrade Arsenal, Overworld)

Needs an Upgrade Arsenal jar built with the grove files; the jar from 10:41 on 2026-12-04 does not have them. Only chunks generated after that jar is in get groves, so use a new world or land nobody has visited. The tall Forest of Giant Trees with its Scout camp is a separate thing and should be unchanged.

- Finding one: fly in creative over forest or taiga (Terralith's forests too). A grove is 10 to 20 giant trees, 50 to 85 blocks across, with no camp and no chests; expect about three per square kilometre of forest. There is no `/locate` for it. For exact places, type `/seed`, then from `UpgradeArsenal/` run `python tools/giant_grove_preview.py where <seed> <x> <z>` with your position; it prints `/tp` lines for the eight nearest grove places. A place is empty if it is not forest or a structure stands there, so try the next line.
- Height: at the tallest tree of a grove, compare your Y at the foot and at the top leaf (F3). No tree should be more than 40 blocks tall. Trees at the edge of a grove are lower than those in the middle.
- Shape: trunks 5 to 7 blocks thick with roots spreading at the foot, bare but for a few dead stubs for the first 10 to 18 blocks, then boughs with leaf clumps. About one tree in twenty is a dead, broken stump.
- Where they must not be: no trunk or bough through a village house, a pack structure or a Bleach structure (a grove may have a gap there); none in plains, deserts, water or on bare stone.
- The big forest: `/locate structure upgradearsenal:giant_tree_camp` and look. Its trees should still be 46 to 80 blocks tall, with no small grove trees mixed in.
- Wood and leaves: a cut trunk drops spruce wood and dark oak wood. The leaves do not decay on their own (same as the big forest).
- Speed: fly fast through new forest chunks. Loading should feel the same as before.
- Fail if: a tree is taller than 40 blocks; a crown ends in a flat wall of leaves at a chunk border; a tree floats or is buried up to its boughs; a trunk cuts a building; trees stand in water; the big forest has changed; the game stalls when a grove comes into view; the log shows "Detected setBlock in a far chunk"; or several kilometres of new forest hold no grove at all.

## Banners (Upgrade Arsenal style)

Ids: `gotei_banner`, `quincy_banner`, `las_noches_banner`, `urahara_shop_banner`, `shiba_banner`, `substitute_banner`, `hell_butterfly_banner`.

- Place one against the side of a wall, two blocks up. It should hang from a wooden rail with brass ends, the cloth about two blocks tall with a V cut at the bottom.
- Place one on the ground. It should stand on a pole with a stone foot, the cloth hanging in front of the pole and reaching into the block above.
- Walk through both kinds. You should pass straight through.
- Look at the back of the cloth. The crest should be there too, mirrored.
- Gotei 13 banner: right-click it with an empty hand. The numeral should step 1 to 13 and wrap round, with "Division N" above the hotbar. Sneak and right-click: it steps back.
- Break a Gotei banner showing, say, 7 and place it again. It should still show 7.
- Break the block behind a wall banner. The banner should pop off and drop.
- Fail if: the cloth is a black and purple checker, upside down, blank on one side, the cut-out at the bottom shows as a solid colour, the banner floats away from its rail, or the inventory icon is missing.

## Wall pieces and the curtain

Ids: `hanging_scroll`, `shop_signboard`, `noren`.

- Click a Hanging Scroll and a Shop Signboard onto a wall from each of the four sides. Each should sit flat against that wall, picture facing out.
- Place a Noren Curtain in a doorway and walk through it. It should hang in the top half of the block, across the doorway, and not stop you.
- Fail if: a piece faces into the wall, sits on the wrong side of the block, or the curtain's slits show as solid colour.

## Furniture and props

Ids: `andon`, `tansu`, `dagashi_shelf`, `scroll_shelf`, `sake_barrel`, `clay_jar`, `bone_pile`, `stepping_stones`, `straw_mat`, `rice_bale`.

- Place an Andon Lamp in a dark room. It should light the room about as well as a torch.
- Place a Tansu Chest, a Sweet Shop Shelf and a Bone Pile from different sides. The drawers, the shelves and the skull should face you each time. The chest is decoration only: right-click does nothing.
- Place Stepping Stones and a Straw Mat on the floor and walk over them. No tripping, no jump needed.
- Craft 9 rice into a Rice Bale, then put the bale back in the grid. You should get 9 rice back. Place a bale against a wall: it should lie on its side like a log.
- Fail if: any piece shows the checker texture, a piece looks stretched or see-through where it should not, or you get stuck on the mat or the stones.

## Lattice and blind

Ids: `pine_lattice`, `bamboo_blind`.

- Place several in a row and round a corner. They should join up like glass panes.
- Look through the Pine Lattice. You should see through the gaps between the bars.
- Fail if: the lattice gaps are black or white instead of open, or the panes do not join.

## Stairs, slabs, walls, fence, pillars

Try at least one family in each look: Seireitei Bricks, Las Noches Bricks, Hueco Rock Bricks, Bone Bricks, Quincy Bricks, Thatch, Earthen Plaster, and the Rukon stairs, slab and fence.

- Stairs: place a run and a corner. Corners should turn. Slabs: place two on each other to make a full block.
- Walls: place a line next to a full block and next to a fence gate. They should connect, with posts where expected. The Rukon Fence should join other wooden fences.
- Pillars (`seireitei_pillar`, `las_noches_pillar`, `quincy_pillar`): place on the floor and against a wall. They should stand up or lie along the wall.
- `lined_asphalt`: lay a row walking forward. The white line should run along the way you walk.
- Mine a stone kind with a pickaxe, a Rukon piece with an axe, thatch with a hoe. Each should drop itself (a double slab drops 2). Stone kinds broken by hand should drop nothing, as vanilla stone does.
- Stand next to Sekkiseki Brick stairs or walls. They should not suppress your spirit pressure (only the full Sekkiseki block does).
- Fail if: a shape has the checker texture, a wall or fence refuses to connect, or a block drops nothing with the right tool.

## Recipes

- Stonecutter: put in Seireitei Wall, Las Noches Stone, Hueco Rock, Hueco Sandstone, Quincy Stone and a bone block. Each should offer its stairs, slab, wall and the brick, pillar, tile or chiseled kinds.
- Furnace: Hueco Sandstone should smelt to Smooth Hueco Sandstone.
- Crafting table, a few to spot-check:
  - 8 any planks round 1 brown dye gives 8 Rukon Planks.
  - 4 wheat in a square gives 2 Thatch; 2 wheat side by side gives 3 Straw Mats.
  - 8 diorite round 1 lapis gives 8 Quincy Stone.
  - 3 gravel and 1 coal (any order) gives 4 Asphalt.
  - Banner: 3 sticks across the top, wool / black dye / wool in the middle, 1 wool bottom centre (white wool) gives 2 Gotei 13 Banners.
- Check the pack's recipe viewer shows a recipe for the blocks you care about.
- Fail if: a recipe gives a different item than expected (another mod claiming the same ingredients), or a block has no recipe at all.

## Names and tab

- Hover the new items. Each should have a proper name, not `block.bleachmod.something`.
- Fail if: a raw id shows as a name, or new items are scattered in the wrong tab.
