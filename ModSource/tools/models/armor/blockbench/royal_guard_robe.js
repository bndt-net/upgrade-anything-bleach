// The Royal Guard robe, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\armor\blockbench\royal_guard_robe.js [--pictures <folder>]
//
// A white kosode with a gold collar band, violet under it and gold round the sleeve openings (garb.kosode), and
// over the shoulders a short white mantle edged in gold: two boards in front that leave the collar open, a cap on
// each arm that goes with the arm, and a board behind that carries the great crest, a gold sun with a violet
// jewel at its heart standing out of it in two steps. Square-cut boxes, 2 texture pixels a unit, flat tones.
const path = require('node:path'), fs = require('node:fs')
const o = bb.parseArgs(args, { value: ['pictures'] })
const here = path.resolve('ModSource/tools/models/armor/blockbench')
if (!fs.existsSync(path.join(here, 'kit.js'))) bb.fail('Run this from the project folder (the one that holds ModSource).')
const kit = require(path.join(here, 'kit.js'))(bb)
const garb = require(path.join(here, 'garb.js'))(kit)
const pal = require(path.join(here, 'palettes.js'))
const { pick, px, span } = garb
const W = pal.WHITE, G = pal.GOLD, V = pal.VIOL

kit.start('royal_guard_robe', 256, 128)
garb.kosode('royal_guard', { CLOTH: W, BAND: G, UNDER: V, LINING: V, base: 1, cuff: [G, 2, 3] })

// ---------------------------------------------------------------- the mantle
// It lies over the kosode's torso (4.55 x 2.55, its upper front board to 2.8) and its sleeves (2.75 deep).
const TOP = 24.5, FRONT = 19.5, BACK = 17.5
const MX = 4.3                                   // the boards stop short of the sleeves (3.5), which swing past them
const body = garb.root('Body')
/** Mantle cloth: white, a gold edge of two rows along the bottom (low), a light top row. */
const mantle = (y, low) => y < low + 0.5 ? pick(G, 3) : y < low + 1 ? pick(G, 1) : pick(W, y > TOP - 0.5 ? 0 : 1)
for (const s of [-1, 1]) {
	const d = garb.side(s)
	const [x0, x1] = span(s, 1.25, MX)
	kit.box(body, 'mantle_front_' + d.tag, [x0, FRONT, -3.15], [x1, TOP, -2.85], (face, x, y, z) => {
		if (face == 'down') return pick(G, 4)
		if (face == 'front' && Math.abs(x) < 1.75) return pick(G, 2)             // gold down the opening
		return mantle(y, FRONT)
	}, ['front', d.inner, d.outer, 'down'])
	// the cap on the arm, outside the sleeve
	const cap = kit.bone(`royal_guard_mantle_arm_${d.tag}`, [s * 5, 22, 0], garb.root(d.Name + 'Arm'))
	const [c0, c1] = span(s, 4.7, 8.75)
	kit.box(cap, 'cap', [c0, 20.5, -3], [c1, 24.5, 3], (face, x, y, z) => {          // under the head, which turns over it
		if (face == 'up') return pick(W, 0)
		if (face == 'down') return pick(G, 4)
		if (face == d.inner) return pick(W, 3)
		return y < 21 ? pick(G, 3) : y < 21.5 ? pick(G, 1) : pick(W, y > 24 ? 0 : 1)
	})
}
kit.box(body, 'mantle_back', [-MX, BACK, 2.6], [MX, TOP, 2.9], (face, x, y, z) => {
	if (face == 'down') return pick(G, 4)
	if (face != 'back') return mantle(y, BACK)
	// the crest: a gold sun, eight rays round a disc
	const dx = Math.abs(px(x) + 0.5), dy = Math.abs(px(y) + 0.5 - 42.5)
	const r = Math.hypot(dx, dy)
	if (r < 3.6) return pick(G, r < 2.6 ? 1 : 3)
	if (r < 5.6 && (dx < 1 || dy < 1 || Math.abs(dx - dy) < 1)) return pick(G, 2)
	return mantle(y, BACK)
}, ['back', 'right', 'left', 'down'])
// the heart of the crest stands out of the board in two steps
kit.box(body, 'crest', [-1.5, 19.75, 2.9], [1.5, 22.75, 3.2], (face, x, y, z) => {
	if (face != 'back') return pick(G, face == 'up' ? 0 : 3)
	return pick(G, Math.abs(x) > 1 || Math.abs(y - 21.25) > 1 ? 2 : 1)
}, ['back', 'right', 'left', 'up', 'down'])
kit.box(body, 'jewel', [-0.5, 20.75, 3.2], [0.5, 21.75, 3.45],
	(face, x, y, z) => pick(V, face == 'back' ? (y > 21.25 && x > 0 ? 0 : 1) : face == 'up' ? 0 : 3), ['back', 'right', 'left', 'up', 'down'])
return await kit.finish(here, o.pictures && path.resolve(String(o.pictures)))
