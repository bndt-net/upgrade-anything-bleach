// The Great Forge's quench trough, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\blocks\blockbench\quench_trough.js -- [--pictures <folder>]
//
// A plank trough on two trestle feet: thick end boards standing proud of the long sides, a capped rim, two hammered
// iron hoops round the sides, a dark wet line and the quenching water standing a pixel under the rim. It keeps the
// old footprint (x 0..16, z 2..14, nine pixels high) so QuenchTroughBlock's shape still fits. Drawn facing north;
// the blockstate turns it.
const path = require('node:path')
const kit = require(path.join(path.resolve('ModSource/tools/models/blocks/blockbench'), 'blockkit.js'))(bb)
const o = kit.options(args)

const B = (name) => 'bleachmod:block/' + name
await kit.start('quench_trough', {
	wood: B('quench_trough'), water: B('quench_trough_water'), iron: B('forge_iron'), dark: B('soul_forge_inner'),
}, { ao: false, particle: 'wood' })

// trestle feet across the trough
for (const x of [1.5, 12.5]) kit.box('foot', [x, 0, 1.5], [x + 2, 1.5, 14.5], 'wood')
kit.box('bottom', [0.5, 1.5, 2.5], [15.5, 2.5, 13.5], 'wood')
// long sides and the end boards, which stand a pixel taller and wider
kit.box('side_north', [1, 2.5, 2], [15, 8, 3.5], { all: 'wood', up: null })
kit.box('side_south', [1, 2.5, 12.5], [15, 8, 14], { all: 'wood', up: null })
kit.box('end_west', [0, 1.5, 2], [1.5, 9, 14], 'wood')
kit.box('end_east', [14.5, 1.5, 2], [16, 9, 14], 'wood')
// the rim caps on the long sides
kit.box('rim_north', [1.5, 8, 1.75], [14.5, 8.75, 3.75], 'wood')
kit.box('rim_south', [1.5, 8, 12.25], [14.5, 8.75, 14.25], 'wood')
// iron hoops round the sides (outside faces only, a quarter pixel proud), riveted at the rim
for (const x of [3.5, 11]) {
	kit.box('hoop_north', [x, 2.5, 1.75], [x + 1.5, 8, 2], { north: 'iron', east: 'iron', west: 'iron' })
	kit.box('hoop_south', [x, 2.5, 14], [x + 1.5, 8, 14.25], { south: 'iron', east: 'iron', west: 'iron' })
	kit.box('hoop_under', [x, 1.25, 1.75], [x + 1.5, 2.5, 14.25], { all: 'iron' })
}
// water a pixel under the rim, with a dark wet line on the boards just above it
kit.box('wet_north', [1.5, 7, 3.5], [14.5, 7.5, 3.55], { south: 'dark' })
kit.box('wet_south', [1.5, 7, 12.45], [14.5, 7.5, 12.5], { north: 'dark' })
kit.box('water', [1.5, 2.5, 3.5], [14.5, 7, 12.5], { up: 'water' })
return await kit.finish(o)
