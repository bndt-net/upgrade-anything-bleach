// Adjuchas leggings, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\armor\blockbench\adjuchas_leggings.js [--pictures <folder>]
//
// Fur leggings whose shaggy lower half flares out to a torn hem above the ankle, a bone knee cop with a spike
// that steps forward, and a bone plate on the outside of the thigh. Rigid on each leg.
const path = require('node:path'), fs = require('node:fs')
const o = bb.parseArgs(args, { value: ['pictures'] })
const here = path.resolve('ModSource/tools/models/armor/blockbench')
if (!fs.existsSync(path.join(here, 'kit.js'))) bb.fail('Run this from the project folder (the one that holds ModSource).')
const kit = require(path.join(here, 'kit.js'))(bb)
const garb = require(path.join(here, 'garb.js'))(kit)
const plate = require(path.join(here, 'plate.js'))(kit, garb)
const pal = require(path.join(here, 'palettes.js'))
const { pick, px, span, mod } = garb
const F = pal.FUR, B = pal.BONE, H = plate.HIDE

kit.start('adjuchas_leggings', 128, 128)
for (const s of [-1, 1]) {
	const d = garb.side(s)
	const leg = kit.bone(`adjuchas_leg_${d.tag}`, [s * 2, 12, 0], garb.root(d.Name + 'Leg'))
	const L = d.lift
	const along = (face, x, z) => face == 'front' || face == 'back' ? x : z
	// the leg is x 0..4 from the middle; the legging reaches over the middle to 0.3
	const [c0, c1] = span(s, -0.3, 4.4)
	kit.box(leg, 'legging', [c0, 1.25, -2.4], [c1, 12.4, 2.4], (face, x, y, z) => {
		if (face == 'up') return pick(F, 3)
		if (face == 'down') return pick(F, 5)
		if (y > 10.25 && y < 11) return pick(H, 2)                              // a hide thong round the thigh
		return plate.fur(F, along(face, x, z), y, 13, null, 3)
	}, null, L)
	const [f0, f1] = span(s, -0.2, 4.8)
	kit.box(leg, 'shag', [f0, 3.25, -2.85], [f1, 7.25, 2.85], (face, x, y, z) => {
		if (face == 'up') return pick(F, 1)
		return plate.fur(F, along(face, x, z) + 0.5, y, 7.25, 3.25, 2)
	}, ['front', 'back', d.outer, 'up'], L)
	const [k0, k1] = span(s, 0.5, 3.5)
	plate.plate(leg, 'knee', [k0, 6.75, -3.1], [k1, 9.0, -2.3], B, {
		inflate: L, base: 2, seen: ['front', 'right', 'left', 'up', 'down'],
		mark: (face, x, y, z) => face == 'front' && y < 7.25 ? pick(B, 4) : undefined,
	})
	plate.stack(leg, 'knee_spike', plate.mirror(s, [
		[[1.4, 7.0, -3.6], [2.6, 8.25, -3.0]],
		[[1.65, 7.25, -4.25], [2.35, 8.0, -3.5]],
	]), B, { inflate: L, base: (j) => 2 - j, seen: ['front', 'right', 'left', 'up', 'down'] })
	const [p0, p1] = span(s, 4.25, 4.85)
	plate.plate(leg, 'thigh_plate', [p0, 8.25, -1.5], [p1, 11.5, 1.5], B, {
		inflate: L, base: 2, seen: ['front', 'back', d.outer, 'up', 'down'],
		mark: (face, x, y, z) => face == d.outer && px(z) == 0 ? pick(B, 4) : undefined,
	})
}
return await kit.finish(here, o.pictures && path.resolve(String(o.pictures)))
