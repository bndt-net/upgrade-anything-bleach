// The Hierro sabatons, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\armor\blockbench\hierro_sabatons.js [--pictures <folder>]
//
// Plated boots: a bone boot on a black sole, a toe cap that steps forward with a ridge down it, a heel plate, and
// a black cuff round the ankle with gold rivets on the outside.
const path = require('node:path'), fs = require('node:fs')
const o = bb.parseArgs(args, { value: ['pictures'] })
const here = path.resolve('ModSource/tools/models/armor/blockbench')
if (!fs.existsSync(path.join(here, 'kit.js'))) bb.fail('Run this from the project folder (the one that holds ModSource).')
const kit = require(path.join(here, 'kit.js'))(bb)
const garb = require(path.join(here, 'garb.js'))(kit)
const pal = require(path.join(here, 'palettes.js'))
const { pick, px, span, side } = garb
const B = pal.BONE, K = pal.BLACK, G = pal.GOLD

const SOLE = [-0.6, -0.1], BOOT = 3.25, CUFF = [3.0, 4.25]

kit.start('hierro_sabatons', 128, 64)
const plate = (y, top, bottom, base = 2) => pick(B, y > top - 0.5 ? 0 : y < bottom + 0.5 ? base + 2 : base)
for (const s of [-1, 1]) {
	const d = side(s)
	const foot = kit.bone(`hierro_sabaton_${d.tag}`, [s * 2, 12, 0], garb.root(d.Name + 'Leg', 'feet'))
	// the sole: its faces clear of the foot's underside (0) and of its second skin layer (-0.25)
	const [l0, l1] = span(s, -0.45, 4.9)
	kit.box(foot, 'sole', [l0, SOLE[0], -3.55], [l1, SOLE[1], 2.9], (face, x, y, z) =>
		pick(K, face == 'up' ? 2 : face == 'down' ? 4 : 3), null, d.lift)
	const [b0, b1] = span(s, -0.3, 4.55)
	kit.box(foot, 'boot', [b0, SOLE[1], -2.8], [b1, BOOT, 2.75], (face, x, y, z) => {
		if (face == d.inner) return pick(B, 4)
		if (face == d.outer && px(z) == 0) return pick(B, 4)                          // the seam down the side
		return plate(y, BOOT, SOLE[1], 2)
	}, ['front', 'back', d.outer, d.inner], d.lift)
	// the toe cap, a step forward, and its ridge, another step
	const [t0, t1] = span(s, 0, 4.25), [r0, r1] = span(s, 1.75, 2.5)
	kit.box(foot, 'toe', [t0, SOLE[1], -3.4], [t1, 2.0, -2.8], (face, x, y, z) =>
		face == 'up' ? pick(B, 1) : plate(y, 2.0, SOLE[1], 2), ['front', 'right', 'left', 'up'], d.lift)
	kit.box(foot, 'toe_ridge', [r0, 0.25, -3.65], [r1, 2.25, -3.4], (face, x, y, z) =>
		pick(B, face == 'up' ? 0 : face == 'front' ? (y > 1.75 ? 0 : 1) : 3), ['front', 'right', 'left', 'up', 'down'], d.lift)
	// the heel plate
	const [h0, h1] = span(s, 0, 4.25)
	kit.box(foot, 'heel', [h0, SOLE[1], 2.75], [h1, 1.5, 3.1], (face, x, y, z) =>
		face == 'up' ? pick(B, 1) : plate(y, 1.5, SOLE[1], 3), ['back', 'right', 'left', 'up'], d.lift)
	// the black cuff round the ankle
	const [c0, c1] = span(s, -0.45, 4.95)
	kit.box(foot, 'cuff', [c0, CUFF[0], -2.95], [c1, CUFF[1], 2.9], (face, x, y, z) => {
		if (face == 'up') return pick(K, 1)
		if (face == 'down') return pick(K, 4)
		if (face == d.outer && Math.abs(z) > 1.25 && Math.abs(z) < 1.75 && px(y) == px(3.5)) return pick(G, 1)
		return pick(K, y > CUFF[1] - 0.5 ? 1 : y < CUFF[0] + 0.5 ? 3 : 2)
	}, null, d.lift)
}
return await kit.finish(here, o.pictures && path.resolve(String(o.pictures)))
