// The spirit lantern (the lights of the Great Forge, the summoning circle, the surrender ring and the Senkaimon),
// built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\blocks\blockbench\spirit_lantern.js -- [--pictures <folder>]
//
// A standing paper lantern (andon): a turned foot and plinth, a wooden frame of four corner posts between a bottom
// and a top rail, the glowing paper panels set just inside the posts, and a little roof with overhanging eaves and a
// finial. Stays in SpiritLanternBlock's shape (6 wide foot, 8 wide body to y 13, 6 wide top to y 15) apart from the
// eaves, which reach a pixel further.
const path = require('node:path')
const kit = require(path.join(path.resolve('ModSource/tools/models/blocks/blockbench'), 'blockkit.js'))(bb)
const o = kit.options(args)

const B = (name) => 'bleachmod:block/' + name
await kit.start('spirit_lantern', { paper: B('spirit_lantern_paper'), wood: B('spirit_lantern_wood') }, { ao: false, particle: 'paper' })
kit.box('foot', [5, 0, 5], [11, 1, 11], 'wood')
kit.box('plinth', [4.5, 1, 4.5], [11.5, 2, 11.5], 'wood')
kit.box('rail_bottom', [4, 2, 4], [12, 3, 12], 'wood')
for (const [x, z] of [[4, 4], [11, 4], [4, 11], [11, 11]]) kit.box('post', [x, 3, z], [x + 1, 12, z + 1], { sides: 'wood', ends: null })
kit.box('paper', [4.5, 3, 4.5], [11.5, 12, 11.5], { sides: 'paper' }, { glow: 12 })
kit.box('rail_top', [4, 12, 4], [12, 13, 12], 'wood')
kit.box('eaves', [3, 13, 3], [13, 13.75, 13], 'wood')
kit.box('roof', [4.5, 13.75, 4.5], [11.5, 14.75, 11.5], 'wood')
kit.box('finial', [7, 14.75, 7], [9, 16, 9], 'wood')
return await kit.finish(o)
