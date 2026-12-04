// Adjuchas mantle, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\armor\blockbench\adjuchas_mantle.js [--pictures <folder>]
//
// A pelt worn as a coat: a fur jerkin with a hide belt, a ragged fur ruff round the neck with a string of
// bone fangs hanging on the chest, ragged fur over each shoulder and down the arm to a bone wrist guard with
// two hooked claws, and a fur cape down the back in three hinged lengths (Sway.CAPE) that ends in a torn hem.
// The shoulder fur is on the arm bones; the cape is narrower than the body, so a swinging arm never meets it.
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

kit.start('adjuchas_mantle', 256, 128)
const root = garb.root('Body')
const body = kit.bone('adjuchas_fur_mantle', [0, 24, 0], root)

// ---------------------------------------------------------------- jerkin, belt, ruff and fangs
kit.box(body, 'jerkin', [-4.5, 12, -2.5], [4.5, 24.5, 2.5], (face, x, y, z) => {
	if (face == 'up') return pick(F, 2)
	if (y < 12.5) return pick(F, 4)
	return plate.fur(F, face == 'front' || face == 'back' ? x : z, y, 24.5, null, 3)
}, ['front', 'back', 'right', 'left', 'up'], 0.05)
plate.plate(body, 'belt', [-4.65, 12.75, -2.75], [4.65, 14.25, 2.75], H, {
	base: 2, seen: ['front', 'back', 'right', 'left', 'up', 'down'],
	mark: (face, x, y, z) => {
		if (face == 'front' && Math.abs(x) < 0.75) return pick(B, y > 13.75 ? 1 : 2)     // a bone buckle
		if (face != 'up' && face != 'down' && (y < 13.25 || y > 13.75)) return pick(H, y > 13.75 ? 1 : 3)
	},
})
const RUFF = 22.0
kit.box(body, 'ruff', [-4.7, RUFF, -2.9], [4.7, 24.4, 2.9], (face, x, y, z) => {
	if (face == 'up') return pick(F, 1)
	return plate.fur(F, face == 'front' || face == 'back' ? x : z, y, 24.4, RUFF, 1)
}, ['front', 'back', 'right', 'left', 'up'])
for (const [k, cx, long] of [[1, -3.0, 0], [2, -1.5, 0.5], [3, 0, 1.0], [4, 1.5, 0.5], [5, 3.0, 0]]) {
	plate.stack(body, `fang_${k}`, [
		[[cx - 0.45, 20.5 - long, -3.3], [cx + 0.45, 22.25, -2.75]],
		[[cx - 0.25, 19.5 - long, -3.2], [cx + 0.25, 20.75 - long, -2.85]],
	], B, { base: (j) => 2 - j, seen: ['front', 'right', 'left', 'down'] })
}

// ---------------------------------------------------------------- the cape down the back: three hinged lengths
const CZ = 3.0, CT = 0.5, HALF = 3.5
garb.hang(root, 'adjuchas_fur_cape', [[24.4, 20.0], [20.0, 15.5], [15.5, 10.5]], CZ, (bone, y1, y0, k, d) => {
	const last = k == 2
	kit.box(bone, 'cape', [-HALF - d, y0, CZ + d], [HALF + d, y1, CZ + CT + d], (face, x, y, z) => {
		if (face == 'up') return pick(F, 1)
		if (face == 'front') return last ? plate.fur(F, x, y, y1 + 1, y0, 4) : pick(F, 4)    // the inside of the pelt
		const t = face == 'back' ? x : z
		const c = plate.fur(F, t, y, k == 0 ? y1 : y1 + 1, last ? y0 : null, 2)
		if (c && face == 'back' && px(x) == 0 && !last) return pick(F, 3)                   // the spine of the pelt
		return c
	}, ['front', 'back', 'right', 'left'].concat(k == 0 ? ['up'] : []))
})

// ---------------------------------------------------------------- the arms
for (const s of [-1, 1]) {
	const d = garb.side(s)
	const arm = kit.bone(`adjuchas_fur_mantle_arm_${d.tag}`, [s * 5, 22, 0], garb.root(d.Name + 'Arm'))
	// arm skin x 4..8, its second layer 3.75..8.25; the cape stops at 3.5, the shoulder fur starts at 3.7
	const [u0, u1] = span(s, 3.7, 8.75)
	kit.box(arm, 'shoulder', [u0, 19.5, -3.0], [u1, 24.4, 3.0], (face, x, y, z) => {
		if (face == 'up') return pick(F, Math.abs(x) > 8.25 || Math.abs(z) > 2.5 ? 0 : 1)
		return plate.fur(F, face == 'front' || face == 'back' ? x : z, y, 24.4, 19.5, 1)
	}, ['front', 'back', 'right', 'left', 'up'])
	const [v0, v1] = span(s, 3.6, 8.4)
	kit.box(arm, 'sleeve', [v0, 15.0, -2.4], [v1, 20.0, 2.4], (face, x, y, z) =>
		plate.fur(F, face == 'front' || face == 'back' ? x : z, y, 21, null, 3), ['front', 'back', 'right', 'left'])
	const [w0, w1] = span(s, 3.45, 8.55)
	plate.plate(arm, 'wrist_guard', [w0, 14.0, -2.65], [w1, 15.5, 2.65], B, {
		base: 2,
		mark: (face, x, y, z) => {
			if (face == 'down') return Math.abs(z) < 2 && Math.abs(x - s * 6) < 2 ? pick(F, 5) : pick(B, 4)
			if (face != 'up' && mod(px(face == 'front' || face == 'back' ? x : z), 4) == 0) return pick(B, 3)
		},
	})
	for (const [k, z0] of [[1, -1.25], [2, 0.5]]) {
		plate.stack(arm, `claw_${k}`, plate.mirror(s, [
			[[8.4, 14.25, z0], [9.0, 15.25, z0 + 0.75]],
			[[8.85, 13.75, z0 + 0.15], [9.35, 14.5, z0 + 0.6]],
		]), B, { base: (j) => 2 - j, seen: ['front', 'back', d.outer, 'up', 'down'] })
	}
}
return await kit.finish(here, o.pictures && path.resolve(String(o.pictures)))
