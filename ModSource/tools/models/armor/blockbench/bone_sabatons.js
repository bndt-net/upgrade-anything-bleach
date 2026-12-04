// Hollow Bone sabatons, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\armor\blockbench\bone_sabatons.js [--pictures <folder>]
//
// A hide boot on a thick bone sole, a bone toe cap with three claws that step forward and down, a bone cuff
// round the ankle and a spur that steps out of the heel.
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

kit.start('bone_sabatons', 128, 128)
for (const s of [-1, 1]) {
	const d = garb.side(s)
	const foot = kit.bone(`bone_sabaton_${d.tag}`, [s * 2, 12, 0], garb.root(d.Name + 'Leg', 'feet'))
	const L = d.lift
	// the sole starts half a unit under the foot, clear of the foot's own underside
	const [s0, s1] = span(s, -0.4, 4.6)
	plate.plate(foot, 'sole', [s0, -0.5, -3.5], [s1, 0.5, 2.75], B, {
		inflate: L, base: 3, rim: false,
		mark: (face, x, y, z) => face == 'down' ? pick(B, 5) : face == 'up' ? pick(B, 3) : undefined,
	})
	const [b0, b1] = span(s, -0.35, 4.5)
	plate.plate(foot, 'boot', [b0, 0.5, -2.75], [b1, 3.5, 2.65], H, {
		inflate: L, seen: ['front', 'back', d.outer, d.inner, 'up'], hem: false,
		mark: (face, x, y, z) => face == 'up' ? pick(H, 2) : (face == d.outer && px(z) == 0 ? pick(H, 3) : undefined),
	})
	const [t0, t1] = span(s, -0.1, 4.25)
	plate.plate(foot, 'toe_cap', [t0, 0.25, -3.75], [t1, 2.25, -2.5], B, {
		inflate: L, base: 1, seen: ['front', 'right', 'left', 'up'],
		mark: (face, x, y, z) => face == 'front' && y < 0.75 ? pick(B, 3) : undefined,
	})
	for (const [k, cx] of [[1, 0.65], [2, 2.0], [3, 3.35]]) {
		plate.stack(foot, `claw_${k}`, plate.mirror(s, [
			[[cx - 0.4, 0.5, -4.5], [cx + 0.4, 1.5, -3.5]],
			[[cx - 0.25, 0.15, -5.1], [cx + 0.25, 0.85, -4.35]],
		]), B, { inflate: L, base: (j) => 1 - j + 1, seen: ['front', 'right', 'left', 'up', 'down'] })
	}
	const [c0, c1] = span(s, -0.45, 4.6)
	plate.plate(foot, 'cuff', [c0, 2.75, -2.9], [c1, 3.75, 2.8], B, {
		inflate: L, base: 2,
		mark: (face, x, y, z) => {
			if (face == 'down') return pick(B, 4)
			if (face == 'up') return pick(B, 1)
			const t = face == 'front' || face == 'back' ? x : z
			return mod(px(t), 3) == 0 ? pick(B, 3) : pick(B, y > 3.25 ? 1 : 2)   // ridged like a vertebra
		},
	})
	plate.stack(foot, 'heel_spur', plate.mirror(s, [
		[[1.5, 1.0, 2.5], [2.5, 2.0, 3.5]],
		[[1.75, 1.5, 3.4], [2.25, 2.25, 4.0]],
	]), B, { inflate: L, seen: ['back', 'right', 'left', 'up', 'down'] })
}
return await kit.finish(here, o.pictures && path.resolve(String(o.pictures)))
