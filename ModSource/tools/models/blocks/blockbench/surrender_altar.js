// The Altar of Surrender, the heart of the Shrine of Surrender, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\blocks\blockbench\surrender_altar.js -- [--pictures <folder>]
//
// A low black-lacquer altar: a stepped plinth, a body with a gold-framed panel and a gold crest on its front, a top
// board with a gold edge, a white cloth laid across it and hanging over the front, and a two-post sword rest (katana
// kake) on top. The offered sword lies across the rest at y 11.5, where SurrenderAltarRenderer draws it. Drawn
// facing north (its front, toward the kneeling player, at z = 0); the blockstate turns it.
const path = require('node:path')
const kit = require(path.join(path.resolve('ModSource/tools/models/blocks/blockbench'), 'blockkit.js'))(bb)
const o = kit.options(args)

await kit.start('surrender_altar', {
	lacquer: 'bleachmod:block/black_lacquer_planks', gold: 'bleachmod:block/gold_leaf_trim', cloth: 'minecraft:block/white_wool',
	red: 'minecraft:block/red_wool',
}, { ao: false, particle: 'lacquer' })

// plinth and body
kit.box('plinth', [0.5, 0, 1.5], [15.5, 1, 14.5], 'lacquer')
kit.box('plinth_trim', [0.25, 1, 1.25], [15.75, 1.5, 14.75], 'gold')
kit.box('body', [2, 1.5, 3], [14, 5.5, 13], 'lacquer')
// the front panel: a gold frame with a red silk ground and a gold crest (a four-petal mon) in its middle
kit.box('panel_top', [3.5, 4.25, 2.75], [12.5, 4.75, 3], 'gold')
kit.box('panel_bottom', [3.5, 2.25, 2.75], [12.5, 2.75, 3], 'gold')
kit.box('panel_left', [3.5, 2.75, 2.75], [4, 4.25, 3], 'gold')
kit.box('panel_right', [12, 2.75, 2.75], [12.5, 4.25, 3], 'gold')
kit.box('panel_silk', [4, 2.75, 2.9], [12, 4.25, 3], { north: 'red' })
kit.box('crest_h', [7, 3.25, 2.6], [9, 3.75, 2.75], 'gold')
kit.box('crest_v', [7.75, 2.75, 2.6], [8.25, 4.25, 2.75], 'gold')
// top board with a gold edge
kit.box('top_trim', [0.75, 5.5, 1.75], [15.25, 6, 14.25], 'gold')
kit.box('top', [1, 6, 2], [15, 7.5, 14], 'lacquer')
// the white cloth: laid across the top from back to front and hanging over the front edge
kit.box('cloth', [4.5, 7.5, 1.75], [11.5, 7.75, 14.25], 'cloth')
kit.box('cloth_drape', [4.5, 4.5, 1.5], [11.5, 7.75, 1.75], 'cloth')
kit.box('cloth_hem', [4.5, 4.25, 1.4], [11.5, 4.5, 1.85], 'red')
// the sword rest: two posts with a notch for the blade, gold caps
for (const x of [2.5, 12]) {
	kit.box('rest_foot', [x - 0.5, 7.5, 5.5], [x + 2, 8.25, 10.5], 'lacquer')
	kit.box('rest_post', [x, 8.25, 6.5], [x + 1.5, 11, 9.5], 'lacquer')
	kit.box('rest_prong_front', [x, 11, 6.5], [x + 1.5, 12.5, 7.25], 'lacquer')
	kit.box('rest_prong_back', [x, 11, 8.75], [x + 1.5, 12.5, 9.5], 'lacquer')
	kit.box('rest_cap_front', [x - 0.1, 12.5, 6.4], [x + 1.6, 12.85, 7.35], 'gold')
	kit.box('rest_cap_back', [x - 0.1, 12.5, 8.65], [x + 1.6, 12.85, 9.6], 'gold')
}
return await kit.finish(o)
