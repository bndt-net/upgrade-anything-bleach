// The Onmitsukido tabi, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\armor\blockbench\onmitsu_tabi.js [--pictures <folder>]
//
// Black split-toe tabi on a thin dark sole: the big toe and the other four are two boxes with a gap between, and
// gold clasps (kohaze) close the back of the ankle.
const path = require('node:path'), fs = require('node:fs')
const o = bb.parseArgs(args, { value: ['pictures'] })
const here = path.resolve('ModSource/tools/models/armor/blockbench')
if (!fs.existsSync(path.join(here, 'kit.js'))) bb.fail('Run this from the project folder (the one that holds ModSource).')
const kit = require(path.join(here, 'kit.js'))(bb)
const garb = require(path.join(here, 'garb.js'))(kit)
const pal = require(path.join(here, 'palettes.js'))
const { pick, px, span, side } = garb
const K = pal.NINJA, G = pal.GOLD

const SOLE = [-0.4, 0.4], SOCK = 3.25, TOE = 1.6
const SPLIT = 1.0                         // the big toe: from the inner side of the foot to here

kit.start('onmitsu_tabi', 128, 64)
for (const s of [-1, 1]) {
	const d = side(s)
	const foot = kit.bone(`onmitsu_tabi_${d.tag}`, [s * 2, 12, 0], garb.root(d.Name + 'Leg', 'feet'))
	const [l0, l1] = span(s, -0.35, 4.55)
	kit.box(foot, 'sole', [l0, SOLE[0], -2.9], [l1, SOLE[1], 2.7], (face, x, y, z) => {
		if (face == 'up') return pick(K, 3)
		return pick(K, 4)
	}, null, d.lift)
	const [k0, k1] = span(s, -0.3, 4.5)
	kit.box(foot, 'sock', [k0, SOLE[1], -2.6], [k1, SOCK, 2.5], (face, x, y, z) => {
		if (face == 'up') return pick(K, 3)
		if (y > SOCK - 0.5) return pick(K, 1)                                    // the top edge of the cuff
		if (face == 'front' && y < TOE) return pick(K, 4)                         // behind the toes and in the split
		if (face == 'back' && Math.abs(x - s * 3) < 0.5 && (px(y) == px(1.25) || px(y) == px(2.25))) return pick(G, 1)
		if (face == 'back' && px(x - s * 3) == (s < 0 ? -2 : 1)) return pick(K, 3)   // the opening the clasps close
		if (face == d.inner) return pick(K, 3)
		return pick(K, 2)
	}, ['front', 'back', d.outer, d.inner, 'up'], d.lift)
	// the toes: the big toe on the inner side, a gap, then the other four
	for (const [a, b] of [[-0.25, SPLIT], [SPLIT + 0.25, 4.45]]) {
		const [t0, t1] = span(s, a, b)
		kit.box(foot, 'toe', [t0, SOLE[1], -2.75], [t1, TOE, -2.55], (face, x, y, z) => {
			if (face == 'up') return pick(K, 1)
			return pick(K, y > TOE - 0.5 ? 1 : 2)
		}, ['front', 'right', 'left', 'up'], d.lift)
	}
}
return await kit.finish(here, o.pictures && path.resolve(String(o.pictures)))
