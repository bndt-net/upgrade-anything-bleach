// The Quincy trousers, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\armor\blockbench\quincy_trousers.js [--pictures <folder>]
//
// Close white trousers tucked into tall white boots: a blue-edged cuff turned down at the knee, a blue sole.
// Square-cut boxes, 2 texture pixels a unit, flat tones.
const path = require('node:path'), fs = require('node:fs')
const o = bb.parseArgs(args, { value: ['pictures'] })
const here = path.resolve('ModSource/tools/models/armor/blockbench')
if (!fs.existsSync(path.join(here, 'kit.js'))) bb.fail('Run this from the project folder (the one that holds ModSource).')
const kit = require(path.join(here, 'kit.js'))(bb)
const garb = require(path.join(here, 'garb.js'))(kit)
const pal = require(path.join(here, 'palettes.js'))
const { pick, px, span } = garb
const W = pal.WHITE, B = pal.QBLUE

// a legs piece worn under a top (garb.js): 4.4 x 2.4
const HX = 4.4, HZ = 2.4, BOOT = 6.5, CUFF = [6, 7.75]
kit.start('quincy_trousers', 128, 128)
// the seat: it starts above the legs' own tops, whose fronts are in its plane
kit.box(garb.root('Body'), 'seat', [-HX, 12.4, -HZ], [HX, 14.75, HZ],
	(face, x, y, z) => pick(W, y > 14.25 ? 1 : px(x) == 0 && face != 'left' && face != 'right' ? 3 : 2), ['front', 'back', 'right', 'left'])
for (const s of [-1, 1]) {
	const d = garb.side(s)
	const leg = kit.bone(`quincy_boot_cuff_${d.tag}`, [s * 2, 12, 0], garb.root(d.Name + 'Leg'))
	const [x0, x1] = span(s, -0.3, HX)
	kit.box(leg, 'leg', [x0, -0.35, -HZ], [x1, 12.4, HZ], (face, x, y, z) => {
		if (face == 'up') return pick(W, 2)
		if (face == 'down') return pick(B, 4)
		if (y < 0.15) return pick(B, 3)                                            // the sole, under the foot's own (and its second layer's, -0.25)
		if (y < BOOT) {
			if (face == 'front' && y < 1.5) return pick(W, 0)                         // the toe cap
			if (face == d.inner) return pick(W, 3)
			return pick(W, y < 0.75 ? 3 : 1)
		}
		if (face == d.inner) return pick(W, 4)
		const t = face == 'front' || face == 'back' ? x - s * 2 : z
		return pick(W, px(t) == 0 ? 3 : 2)                                          // the crease down the middle
	}, ['front', 'back', d.outer, d.inner, 'up', 'down'], d.lift)
	const [c0, c1] = span(s, -0.35, HX + 0.2)
	kit.box(leg, 'cuff', [c0, CUFF[0], -HZ - 0.2], [c1, CUFF[1], HZ + 0.2], (face, x, y, z) => {
		if (face == 'up') return pick(W, 0)
		if (face == 'down') return pick(B, 4)
		return y > CUFF[1] - 0.5 ? pick(B, 1) : y < CUFF[0] + 0.5 ? pick(B, 3) : pick(W, 1)
	}, ['front', 'back', d.outer, d.inner, 'up', 'down'], d.lift)
}
return await kit.finish(here, o.pictures && path.resolve(String(o.pictures)))
