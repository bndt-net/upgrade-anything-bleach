// The Kido Corps robe, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\armor\blockbench\kido_robe.js [--pictures <folder>]
//
// A black kosode with a white collar band and white cuffs (garb.kosode), and on the back the sash's knot with its
// two long tails: white cloth with a violet stripe, in three hinged lengths that stream behind like a cape.
const path = require('node:path'), fs = require('node:fs')
const o = bb.parseArgs(args, { value: ['pictures'] })
const here = path.resolve('ModSource/tools/models/armor/blockbench')
if (!fs.existsSync(path.join(here, 'kit.js'))) bb.fail('Run this from the project folder (the one that holds ModSource).')
const kit = require(path.join(here, 'kit.js'))(bb)
const garb = require(path.join(here, 'garb.js'))(kit)
const pal = require(path.join(here, 'palettes.js'))
const { pick, px, span } = garb
const W = pal.WHITE, V = pal.VIOL

kit.start('kido_robe', 128, 128)
garb.kosode('kido', { CLOTH: pal.BLACK, BAND: W, UNDER: pal.VIOL, LINING: pal.BLACK, cuff: [W, 1, 2] })

// ---------------------------------------------------------------- the knot and the tails
// They stand behind a hakama's waist (2.9) and its legs (3.31 at the hem); every length a step further out.
const KNOT = [13, 14.75], Z0 = 3.35, T = 0.25
const body = garb.root('Body')
kit.box(body, 'knot', [-1.5, KNOT[0], 2.6], [1.5, KNOT[1], Z0 + T + 0.2], (face, x, y, z) => {
	if (face == 'up') return pick(V, 0)
	if (face == 'down') return pick(V, 4)
	if (face == 'back') return pick(V, Math.abs(x) < 0.5 ? 3 : y > KNOT[1] - 0.5 ? 0 : 1)
	return pick(V, 2)
}, ['back', 'right', 'left', 'up', 'down'])
garb.hang(body, 'kido_sash_tails', [[13.25, 10], [10, 6.75], [6.75, 3.5]], Z0, (bone, y1, y0, k, d) => {
	for (const s of [-1, 1]) {
		const [x0, x1] = span(s, 0.5 + k * 0.25, 2.5 + k * 0.25)            // the tails part as they fall
		kit.box(bone, 'tail_' + garb.side(s).tag, [x0, y0, Z0 + d], [x1, y1, Z0 + T + d], (face, x, y, z) => {
			if (face != 'back') return pick(W, 3)
			if (k == 2 && y < 4) return pick(V, 2)                             // the violet end
			const t = px(Math.abs(x) - k * 0.25)
			return t == 2 ? pick(V, 1) : pick(W, y > y1 - 0.5 && k ? 0 : 1)   // the stripe down the middle
		}, ['back', 'front', 'right', 'left'].concat(k == 2 ? ['down'] : []))
	}
})
return await kit.finish(here, o.pictures && path.resolve(String(o.pictures)))
