// The Onmitsukido garb, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\armor\blockbench\onmitsu_garb.js [--pictures <folder>]
//
// The stealth force's close black top: a crossed collar (the wearer's left lies over the right), tight sleeves to
// the wrist with dark bracers bound in yellow, and a yellow sash knotted at the front left. Nothing hangs, so
// nothing swings: every part rides rigid on the body part it covers.
const path = require('node:path'), fs = require('node:fs')
const o = bb.parseArgs(args, { value: ['pictures'] })
const here = path.resolve('ModSource/tools/models/armor/blockbench')
if (!fs.existsSync(path.join(here, 'kit.js'))) bb.fail('Run this from the project folder (the one that holds ModSource).')
const kit = require(path.join(here, 'kit.js'))(bb)
const garb = require(path.join(here, 'garb.js'))(kit)
const pal = require(path.join(here, 'palettes.js'))
const { pick, px, span, side } = garb
const K = pal.NINJA, Y = pal.YELLOW

// ---------------------------------------------------------------- sizes (garb.js's layers: a top's torso 4.55 x 2.55, a sash over it 4.7 x 2.9)
const HX = 4.5, HZ = 2.5, TOP = 24.5, LOW = 12
const SASH = [11.75, 14.25]

kit.start('onmitsu_garb', 128, 128)
const body = garb.root('Body')

// ---------------------------------------------------------------- the jacket
const jacket = kit.bone('onmitsu_jacket', [0, 24, 0], body)
/** The collar edges: the upper (wearer's left) side runs from the throat down to the right hip. */
const upper = (y) => 1.5 - (TOP - y) * 0.5
const under = (y) => -1.5 + (TOP - y) * 0.5
kit.box(jacket, 'torso', [-HX, LOW, -HZ], [HX, TOP, HZ], (face, x, y, z) => {
	const top = y > TOP - 0.5
	if (face == 'up') return pick(K, Math.abs(x) < 2 && Math.abs(z) < 2 ? 3 : 1)
	if (face == 'front') {
		const e = upper(y), f = under(y)
		if (x >= e && x < e + 1) return pick(K, top ? 0 : 1)              // the collar band of the upper side
		if (x >= e - 0.5 && x < e) return pick(K, 4)                       // its shadow on the under side
		if (x < e && x >= f - 1 && x < f && y > 21.5) return pick(K, 1)    // the under side's collar, at the throat
		if (x < e && x >= f && y > 21.5) return pick(K, 3)                 // the inner layer in the V
		return pick(K, top ? 1 : 2)
	}
	if (face == 'back') return pick(K, top ? 1 : px(x) == 0 || px(x) == -1 ? 3 : 2)
	return pick(K, top ? 1 : px(z) == 0 ? 3 : 2)                           // under the arms: the side seam
}, ['front', 'back', 'right', 'left', 'up'], 0.05)

// ---------------------------------------------------------------- the sash
const sash = kit.bone('onmitsu_sash', [0, 24, 0], body)
kit.box(sash, 'sash', [-4.65, SASH[0], -2.85], [4.65, SASH[1], 2.85], (face, x, y, z) => {
	if (face == 'up') return pick(Y, 1)
	if (face == 'down') return pick(Y, 3)
	if (y > SASH[1] - 0.5) return pick(Y, 0)
	if (y < SASH[0] + 0.5) return pick(Y, 3)
	if (px(y) == px(13)) return pick(Y, 2)                                   // the fold along the middle
	return pick(Y, 1)
}, null, 0.05)
// the knot at the front left and its two ends; the knot's back lies on the sash, so it is not drawn
const KX = [1.25, 3.0]
kit.box(sash, 'knot', [KX[0], 12, -3.35], [KX[1], 13.75, -2.9], (face, x, y, z) => {
	if (face == 'up') return pick(Y, 0)
	if (face == 'down') return pick(Y, 3)
	if (face == 'front' && px(x) == px(2.1)) return pick(Y, 3)               // where the knot is pulled tight
	return pick(Y, y > 13.25 ? 0 : 1)
}, ['front', 'right', 'left', 'up', 'down'])
for (const [x0, x1, y0] of [[1.5, 2.0, 11.3], [2.25, 2.75, 11.6]]) {
	kit.box(sash, 'knot_end', [x0, y0, -3.2], [x1, 12.25, -2.95], (face, x, y, z) =>
		pick(Y, face == 'down' ? 3 : y < y0 + 0.5 ? 3 : 2), ['front', 'right', 'left', 'down'])
}

// ---------------------------------------------------------------- sleeves and bracers
for (const s of [-1, 1]) {
	const d = side(s)
	const sleeve = kit.bone(`onmitsu_sleeve_${d.tag}`, [s * 5, 22, 0], garb.root(d.Name + 'Arm'))
	const [a0, a1] = span(s, 3.65, 8.4)
	kit.box(sleeve, 'sleeve', [a0, 16.5, -2.4], [a1, 24.4, 2.4], (face, x, y, z) => {
		if (face == 'up') return pick(K, 1)
		if (y > 23.9) return pick(K, 1)
		if (face == d.inner) return pick(K, 3)
		if (px(y) == px(21.25)) return pick(K, 3)                            // the shoulder seam
		if (face == d.outer && px(z) == 0) return pick(K, 3)                 // the seam down the outside
		return pick(K, 2)
	}, ['front', 'back', d.outer, d.inner, 'up'])
	// the bracer over the forearm: darker, it stops a little above the hand
	const [b0, b1] = span(s, 3.55, 8.5)
	kit.box(sleeve, 'bracer', [b0, 12.75, -2.55], [b1, 17, 2.55], (face, x, y, z) => {
		if (face == 'up') return pick(K, 2)
		if (face == 'down') return pick(K, 4)
		if (y > 16.5) return pick(K, 2)
		if (y < 13.25) return pick(K, 4)
		return pick(K, face == d.inner ? 4 : 3)
	})
	// two yellow bindings that stand proud of the bracer
	const [c0, c1] = span(s, 3.45, 8.6)
	for (const yb of [13.5, 15.5]) {
		kit.box(sleeve, 'binding', [c0, yb, -2.65], [c1, yb + 0.75, 2.65], (face, x, y, z) => {
			if (face == 'up') return pick(Y, 0)
			if (face == 'down') return pick(Y, 3)
			return pick(Y, y > yb + 0.5 ? 1 : 2)
		})
	}
}
return await kit.finish(here, o.pictures && path.resolve(String(o.pictures)))
