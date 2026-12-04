// The Onmitsukido leggings, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\armor\blockbench\onmitsu_leggings.js [--pictures <folder>]
//
// Close black trousers and, from the knee down, cloth wrapped round the shin (drawn as stepped turns), tied
// off under the knee. The waist is the hip part of garb.js's layers (4.4 x 2.4), worn under any top.
const path = require('node:path'), fs = require('node:fs')
const o = bb.parseArgs(args, { value: ['pictures'] })
const here = path.resolve('ModSource/tools/models/armor/blockbench')
if (!fs.existsSync(path.join(here, 'kit.js'))) bb.fail('Run this from the project folder (the one that holds ModSource).')
const kit = require(path.join(here, 'kit.js'))(bb)
const garb = require(path.join(here, 'garb.js'))(kit)
const pal = require(path.join(here, 'palettes.js'))
const { pick, px, span, side, mod } = garb
const K = pal.NINJA

// ---------------------------------------------------------------- sizes
const HIP = [11.25, 14.5]                 // on the body: it reaches 0.75 into the legs, under the top's hem
const PANTS = [6.5, 11.85], WRAP = [1.75, 7.25]     // the wraps stop clear of the tabi's toes (up to 1.6)

kit.start('onmitsu_leggings', 128, 128)
const hips = kit.bone('onmitsu_hips', [0, 24, 0], garb.root('Body'))
kit.box(hips, 'hips', [-4.4, HIP[0], -2.4], [4.4, HIP[1], 2.4], (face, x, y, z) => {
	if (face == 'down') return pick(K, 4)
	if (y > HIP[1] - 1) return pick(K, y > HIP[1] - 0.5 ? 1 : 3)                // the waistband and the row under it
	if (face == 'front' && (px(x) == 0 || px(x) == -1)) return pick(K, 3)       // the seam down the front
	return pick(K, y < HIP[0] + 0.5 ? 3 : 2)
}, ['front', 'back', 'right', 'left', 'down'])

for (const s of [-1, 1]) {
	const d = side(s)
	const leg = kit.bone(`onmitsu_legs_${d.tag}`, [s * 2, 12, 0], garb.root(d.Name + 'Leg'))
	// the trousers, from the hip to under the knee, where they go into the wraps
	// The outer side stands where, with the legs 0.1 nearer the middle in game, it is 4.625 out on both legs:
	// between the top's torso (4.55) and a sash (4.7), which it meets when the body tips forward to sneak.
	const [p0, p1] = span(s, -0.3, 4.725 - d.lift)
	kit.box(leg, 'trousers', [p0, PANTS[0], -2.6], [p1, PANTS[1], 2.6], (face, x, y, z) => {
		if (face == 'up') return pick(K, 3)
		if (face == 'down') return pick(K, 4)
		if (face == d.inner) return pick(K, 3)
		if (face == d.outer && px(z) == 0) return pick(K, 3)                    // the outer seam
		if ((face == 'front' || face == 'back') && px(x - s * 2) == 0) return pick(K, 3)   // the crease
		return pick(K, 2)
	}, null, d.lift)
	// the wraps: grey cloth turned round the shin; each turn is a dark line that climbs one pixel per pixel
	const [w0, w1] = span(s, -0.4, 4.6)
	kit.box(leg, 'wraps', [w0, WRAP[0], -2.75], [w1, WRAP[1], 2.75], (face, x, y, z) => {
		if (face == 'up') return pick(K, 3)
		if (face == 'down') return pick(K, 4)
		if (y > WRAP[1] - 0.5) return pick(K, 3)                                 // the tie under the knee
		if (y > WRAP[1] - 1) return pick(K, 0)
		if (y < WRAP[0] + 0.5) return pick(K, 3)                                 // the hem over the foot
		// one running coordinate round the leg, so the turns meet at the corners
		const t = face == 'front' ? x * s : face == 'back' ? -x * s + 20 : face == d.outer ? z + 10 : -z + 30
		// a turn is three rows (light edge, cloth, dark line under the next turn) and climbs one row every 4 pixels
		const m = mod(px(y) + Math.floor(px(t) / 4), 3)
		return pick(K, m == 0 ? 3 : m == 2 ? 0 : 1)
	}, null, d.lift)
}
return await kit.finish(here, o.pictures && path.resolve(String(o.pictures)))
