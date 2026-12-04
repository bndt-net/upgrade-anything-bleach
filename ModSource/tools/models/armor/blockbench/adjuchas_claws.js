// Adjuchas claws, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\armor\blockbench\adjuchas_claws.js [--pictures <folder>]
//
// A beast's paw over each foot: a fur boot with a ragged ruff at the ankle, a dark pad at the toes, three bone
// claws that step forward and down to the ground and a dew claw that hooks out of the heel.
const path = require('node:path'), fs = require('node:fs')
const o = bb.parseArgs(args, { value: ['pictures'] })
const here = path.resolve('ModSource/tools/models/armor/blockbench')
if (!fs.existsSync(path.join(here, 'kit.js'))) bb.fail('Run this from the project folder (the one that holds ModSource).')
const kit = require(path.join(here, 'kit.js'))(bb)
const garb = require(path.join(here, 'garb.js'))(kit)
const plate = require(path.join(here, 'plate.js'))(kit, garb)
const pal = require(path.join(here, 'palettes.js'))
const { pick, px, span, mod } = garb
const F = pal.FUR, B = pal.BONE

kit.start('adjuchas_claws', 128, 128)
for (const s of [-1, 1]) {
	const d = garb.side(s)
	const foot = kit.bone(`adjuchas_claws_${d.tag}`, [s * 2, 12, 0], garb.root(d.Name + 'Leg', 'feet'))
	const L = d.lift
	const along = (face, x, z) => face == 'front' || face == 'back' ? x : z
	// the paw starts half a unit under the foot, clear of the foot's own underside
	const [p0, p1] = span(s, -0.35, 4.5)
	kit.box(foot, 'paw', [p0, -0.5, -2.75], [p1, 3.0, 2.65], (face, x, y, z) => {
		if (face == 'down') return pick(F, 5)
		if (face == 'up') return pick(F, 2)
		if (y < 0) return pick(F, 4)
		return plate.fur(F, along(face, x, z), y, 4, null, 3)
	}, ['front', 'back', d.outer, d.inner, 'down'], L)
	const [r0, r1] = span(s, -0.45, 4.65)
	kit.box(foot, 'ruff', [r0, 2.25, -3.0], [r1, 4.25, 2.95], (face, x, y, z) => {
		if (face == 'up') return pick(F, 1)
		return plate.fur(F, along(face, x, z), y, 4.25, 2.25, 1)
	}, ['front', 'back', d.outer, d.inner, 'up'], L)
	const [t0, t1] = span(s, -0.2, 4.35)
	plate.plate(foot, 'toe_pad', [t0, -0.4, -3.5], [t1, 1.5, -2.6], F, {
		inflate: L, base: 4, seen: ['front', 'right', 'left', 'up', 'down'],
		mark: (face, x, y, z) => face == 'down' ? pick(F, 5) : undefined,
	})
	for (const [k, cx] of [[1, 0.75], [2, 2.0], [3, 3.25]]) {
		plate.stack(foot, `claw_${k}`, plate.mirror(s, [
			[[cx - 0.4, 0.6, -4.25], [cx + 0.4, 1.6, -3.4]],
			[[cx - 0.3, 0.2, -4.9], [cx + 0.3, 1.0, -4.1]],
			[[cx - 0.2, -0.35, -5.3], [cx + 0.2, 0.45, -4.75]],
		]), B, { inflate: L, base: (j) => [3, 2, 1][j], seen: ['front', 'right', 'left', 'up', 'down'] })
	}
	plate.stack(foot, 'dew_claw', plate.mirror(s, [
		[[1.6, 1.25, 2.5], [2.4, 2.1, 3.4]],
		[[1.75, 0.6, 3.25], [2.25, 1.5, 4.0]],
	]), B, { inflate: L, base: (j) => 2 - j, seen: ['back', 'right', 'left', 'up', 'down'] })
}
return await kit.finish(here, o.pictures && path.resolve(String(o.pictures)))
