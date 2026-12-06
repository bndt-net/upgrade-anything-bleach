// The Sekkiseki bars, built in Blockbench (GeckoBench). Writes sekkiseki_bars_post and sekkiseki_bars_arm; the
// blockstate (a multipart like iron bars) is still written by tools/sekkiseki_bars_data.py, which now leaves these two
// models alone.
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\blocks\blockbench\sekkiseki_bars.js -- [--pictures <folder>]
//
// A cell lattice cut from the pale spirit-sealing stone, not iron bars: square stone shafts three pixels thick, each
// with a carved band of darker stone round its waist. The post (always drawn) stands on a dressed base and carries a
// capital; each arm (drawn toward every neighbour it joins) runs a foot rail and a head rail out to the block's edge,
// set into the post's base and capital, with one more banded shaft standing in them a third of a block out, so a run
// of blocks is one even lattice, three shafts to the block.
const path = require('node:path')
const kit = require(path.join(path.resolve('ModSource/tools/models/blocks/blockbench'), 'blockkit.js'))(bb)
const o = kit.options(args)

const B = (name) => 'bleachmod:block/' + name
const TEX = { bar: B('sekkiseki_bar'), rail: B('sekkiseki_rail'), stone: B('sekkiseki'), seal: B('sekkiseki_seal'), joint: B('sekkiseki_joint') }
const HALF = 1.5                               // half a shaft's thickness
const ARM_BAR = 8 - 16 / 3                     // centre of the arm's shaft, from the block's north edge
const FOOT = [1, 3.5], HEAD = [12.5, 15]       // rails (y)

/** A full-height shaft centred on (cx, cz): its sides show the bar sheet's lit, face and shaded strips. */
function shaft(name, cx, cz) {
	const side = { t: 'bar', uv: [0, 0, 3, 16] }
	kit.box(name, [8 - HALF, 0, cz - HALF], [8 + HALF, 16, cz + HALF],
		{ sides: side, up: { t: 'joint', uv: [8, 0, 11, 3] }, down: { t: 'joint', uv: [8, 0, 11, 3] } })
	// the carved band: half a pixel proud of the shaft
	kit.box(`${name}_band`, [8 - HALF - 0.5, 7, cz - HALF - 0.5], [8 + HALF + 0.5, 9, cz + HALF + 0.5],
		{ sides: { t: 'seal', uv: [0, 0, 3, 2] }, ends: { t: 'seal', uv: [0, 4, 3, 7] } })
}

const report = []
await kit.start('sekkiseki_bars_post', TEX, { ao: false, particle: 'stone' })
shaft('shaft', 8, 8)
kit.box('base', [5.75, 0, 5.75], [10.25, 4, 10.25], { all: 'stone' })
kit.box('base_step', [6.25, 4, 6.25], [9.75, 4.5, 9.75], { all: 'stone', down: null })
kit.box('capital', [5.75, 12, 5.75], [10.25, 16, 10.25], { all: 'stone' })
kit.box('capital_step', [6.25, 11.5, 6.25], [9.75, 12, 9.75], { all: 'stone', up: null })
report.push(await kit.finish(o))

await kit.start('sekkiseki_bars_arm', TEX, { ao: false, particle: 'stone' })
for (const [name, [y0, y1]] of [['foot_rail', FOOT], ['head_rail', HEAD]]) {
	// from the block's north edge into the post's base or capital
	kit.box(name, [6.75, y0, 0], [9.25, y1, 5.75], {
		east: { t: 'rail', uv: [0, 0, 5.75, 2.5] }, west: { t: 'rail', uv: [0, 0, 5.75, 2.5] },
		up: { t: 'bar', uv: [0, 0, 2.5, 5.75] }, down: { t: 'bar', uv: [0, 0, 2.5, 5.75] },
		north: { t: 'joint', uv: [8, 0, 10.5, 2.5] },
	})
}
shaft('shaft', 8, ARM_BAR)
report.push(await kit.finish(o))
return report.join('\n')
