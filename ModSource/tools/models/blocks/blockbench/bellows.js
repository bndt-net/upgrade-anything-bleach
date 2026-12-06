// The Great Forge's bellows, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\blocks\blockbench\bellows.js -- [--pictures <folder>]
//
// A pair of tapered wooden boards on two runners with a pleated leather body between them (the pleats stand in and
// out, an accordion), an iron nozzle at the narrow end (north, z = 0) and a lever on a post at the back that works
// the upper board, hung from it by a short chain. Drawn with the nozzle north; the blockstate turns it.
const path = require('node:path')
const kit = require(path.join(path.resolve('ModSource/tools/models/blocks/blockbench'), 'blockkit.js'))(bb)
const o = kit.options(args)

const B = (name) => 'bleachmod:block/' + name
await kit.start('bellows', {
	board: B('bellows_top'), leather: B('bellows_side'), nozzle: B('bellows_nozzle'), iron: B('forge_iron'),
	wood: B('quench_trough'), dark: B('soul_forge_inner'),
}, { ao: false, particle: 'leather' })

// runners
for (const x of [2.5, 11.5]) kit.box('runner', [x, 0, 3], [x + 2, 1.5, 15], 'wood')
// a tapered board: body, shoulder and nose
const board = (name, y0, y1) => {
	kit.box(`${name}`, [2, y0, 6], [14, y1, 15], { all: 'board' })
	kit.box(`${name}_shoulder`, [3.5, y0, 3.5], [12.5, y1, 6], { all: 'board', south: null })
	kit.box(`${name}_nose`, [5.5, y0, 2], [10.5, y1, 3.5], { all: 'board', south: null })
	kit.box(`${name}_handle`, [6.5, y0, 15], [9.5, y1, 16], { all: 'board', north: null })
}
board('lower_board', 1.5, 2.5)
// leather: four pleats, wide and narrow in turn, tapering toward the nozzle like the boards
const PLEATS = [[2.5, 3.5, 0], [3.5, 4.5, 1], [4.5, 5.5, 0], [5.5, 6.5, 1]]
for (const [y0, y1, inset] of PLEATS) {
	const i = inset * 0.75
	kit.box('pleat', [2.75 + i, y0, 6.25 + i], [13.25 - i, y1, 14.5 - i], { sides: 'leather', ends: null })
	kit.box('pleat_shoulder', [4.25 + i, y0, 3.5 + i], [11.75 - i, y1, 6.25 + i], { sides: 'leather', ends: null, south: null })
}
board('upper_board', 6.5, 7.5)
// iron straps across the upper board and the nozzle with its collar
for (const z of [7, 12]) kit.box('strap', [1.75, 7.5, z], [14.25, 7.75, z + 1], { all: 'iron', down: null })
kit.box('collar', [6, 3, 1], [10, 6, 2.5], { all: 'iron' })
kit.box('nozzle', [7, 3.5, 0], [9, 5.5, 1], { sides: 'iron', ends: 'iron', north: 'dark' })
kit.box('nozzle_lip', [6.5, 3, 0], [9.5, 3.5, 1], 'iron')
// the lever: a post at the back, an arm sloping over the board, a chain down to the middle strap
kit.box('post', [7, 0, 14.5], [9, 13, 16], { all: 'wood' })
kit.box('post_cap', [6.5, 13, 14], [9.5, 14, 16], 'iron')
kit.box('arm', [7.25, 12, 4], [8.75, 13, 15.5], { all: 'wood' }, { rot: { axis: 'x', angle: -22.5, origin: [8, 12.5, 15] } })
kit.box('chain', [7.75, 7.75, 9.25], [8.25, 10, 9.75], 'iron')
return await kit.finish(o)
