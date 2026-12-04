// Hollow Bone greaves, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\armor\blockbench\bone_greaves.js [--pictures <folder>]
//
// Dark hide leggings with bone strapped over them: a thigh plate, a knee cop with a spike that steps forward,
// a shin plate, and two stepped plates down the outside of the hip. Everything is rigid on its own leg (the old
// hinged thigh guards are gone), so nothing passes through the arms or the other leg's plates.
const path = require('node:path'), fs = require('node:fs')
const o = bb.parseArgs(args, { value: ['pictures'] })
const here = path.resolve('ModSource/tools/models/armor/blockbench')
if (!fs.existsSync(path.join(here, 'kit.js'))) bb.fail('Run this from the project folder (the one that holds ModSource).')
const kit = require(path.join(here, 'kit.js'))(bb)
const garb = require(path.join(here, 'garb.js'))(kit)
const plate = require(path.join(here, 'plate.js'))(kit, garb)
const pal = require(path.join(here, 'palettes.js'))
const { pick, px, span, mod } = garb
const B = pal.BONE, H = plate.HIDE

kit.start('bone_greaves', 128, 128)
for (const s of [-1, 1]) {
	const d = garb.side(s)
	const leg = kit.bone(`bone_knee_${d.tag}`, [s * 2, 12, 0], garb.root(d.Name + 'Leg'))
	const L = d.lift
	// the leg is x 0..4 from the middle (y 0..12, z -2..2); the cover reaches over the middle to 0.3
	const [c0, c1] = span(s, -0.3, 4.4)
	plate.plate(leg, 'legging', [c0, 1.25, -2.4], [c1, 12.4, 2.4], H, {
		inflate: L, rim: false,
		mark: (face, x, y, z) => {
			if (face == 'up') return pick(H, 2)
			if (face == 'down') return pick(H, 4)
			if (y < 1.75) return pick(H, 4)
			const t = face == 'front' || face == 'back' ? x : z
			if (y > 9.25 && y < 10) return pick(H, 3)                    // a strap round the thigh
			if (y > 4.25 && y < 4.75) return pick(H, 3)                  // and one under the knee
			if (face == d.outer && px(t) == 0) return pick(H, 3)         // the outer seam
			if (face == 'back' && mod(px(y), 3) == 0 && Math.abs(Math.abs(x) - 2) < 0.5) return pick(H, 3)   // lacing
		},
	})
	const [t0, t1] = span(s, 0.25, 3.75)
	plate.plate(leg, 'thigh_plate', [t0, 8.5, -2.9], [t1, 11.5, -2.2], B, {
		inflate: L, base: 2, seen: ['front', 'right', 'left', 'up', 'down'],
		mark: (face, x, y, z) => face == 'front' && y > 9.25 && y < 10 ? pick(H, 2) : undefined,   // under the strap
	})
	const [k0, k1] = span(s, 0.5, 3.5)
	plate.plate(leg, 'knee', [k0, 5.75, -3.1], [k1, 8.0, -2.2], B, { inflate: L, base: 1, seen: ['front', 'right', 'left', 'up', 'down'] })
	plate.stack(leg, 'knee_spike', plate.mirror(s, [
		[[1.25, 6.25, -3.6], [2.75, 7.5, -2.9]],
		[[1.6, 6.5, -4.1], [2.4, 7.25, -3.5]],
	]), B, { inflate: L, seen: ['front', 'right', 'left', 'up', 'down'] })
	const [n0, n1] = span(s, 0.75, 3.25)
	plate.plate(leg, 'shin', [n0, 3.1, -2.85], [n1, 5.9, -2.2], B, {
		inflate: L, base: 2, seen: ['front', 'right', 'left', 'down'],
		mark: (face, x, y, z) => face == 'front' && px(x) == px(s * 2) && y < 5.5 ? pick(B, 3) : undefined,   // the ridge of the shin
	})
	// down the outside of the hip, clear of the hand above it
	plate.stack(leg, 'hip', plate.mirror(s, [
		[[4.2, 7.75, -1.75], [4.75, 11.5, 1.75]],
		[[4.3, 6.0, -1.25], [4.95, 8.0, 1.25]],
	]), B, { inflate: L, base: (k) => 2 + k, seen: ['front', 'back', d.outer, 'up', 'down'] })
}
return await kit.finish(here, o.pictures && path.resolve(String(o.pictures)))
