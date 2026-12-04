// Adjuchas mask, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\armor\blockbench\adjuchas_mask.js [--pictures <folder>]
//
// A beast's bone mask with a muzzle and a row of teeth, dark eye holes and red marks, under a hood of grey fur
// that comes down to a ragged edge over the sides and the back of the neck, and two ram horns that step out,
// up, back and down. All square-cut boxes, 2 texture pixels per unit.
const path = require('node:path'), fs = require('node:fs')
const o = bb.parseArgs(args, { value: ['pictures'] })
const here = path.resolve('ModSource/tools/models/armor/blockbench')
if (!fs.existsSync(path.join(here, 'kit.js'))) bb.fail('Run this from the project folder (the one that holds ModSource).')
const kit = require(path.join(here, 'kit.js'))(bb)
const garb = require(path.join(here, 'garb.js'))(kit)
const plate = require(path.join(here, 'plate.js'))(kit, garb)
const pal = require(path.join(here, 'palettes.js'))
const { pick, px, span, mod } = garb
const M = pal.MASK, F = pal.FUR, B = pal.BONE, V = plate.VOID, R = plate.BLOOD

kit.start('adjuchas_mask', 128, 128)
const head = kit.bone('adjuchas_mask', [0, 24, 0], garb.root('Head'))

// ---------------------------------------------------------------- the fur hood (head 24..32, second layer 0.5 off)
const HX = 4.85, TOP = 32.85, HEM = 26.5
kit.box(head, 'hood', [-HX, HEM, -4.75], [HX, TOP, HX], (face, x, y, z) => {
	if (face == 'up') return pick(F, Math.max(Math.abs(x), Math.abs(z) ) > 4.35 ? 1 : mod(px(x) + px(z), 5) == 0 ? 3 : 2)
	if (face == 'front') {
		// only a frame round the mask shows; behind the mask it is open
		if (Math.abs(x) < 4.6 && y < 31.25) return null
		return pick(F, y > TOP - 0.5 ? 1 : 3)
	}
	const t = face == 'back' ? x : z
	return plate.fur(F, t, y, TOP, HEM)
}, ['front', 'back', 'right', 'left', 'up'])
kit.box(head, 'mane', [-4.25, 24.25, 4.6], [4.25, HEM + 0.5, 5.3], (face, x, y, z) =>
	plate.fur(F, face == 'back' ? x + 0.5 : z, y, HEM + 0.5, 24.25, 3), ['back', 'right', 'left'])

// ---------------------------------------------------------------- the mask
const eye = (x, y) => {
	const a = Math.abs(x)
	if (y < 28.25 || y > 29.75 || a < 1.0 || a > 3.25) return false
	if (y > 29.25 && a < 1.75) return false
	return true
}
plate.plate(head, 'mask', [-4.6, 25.75, -5.25], [4.6, 31.25, -4.85], M, {
	base: 1, seen: ['front', 'right', 'left', 'up', 'down'],
	mark: (face, x, y, z) => {
		if (face != 'front') return
		if (eye(x, y)) return y > 29.25 ? V[0] : V[1]
		if (eye(x, y + 0.5)) return pick(M, 4)
		const a = Math.abs(x)
		if (a > 1.75 && a < 2.25 && y > 29.75 && y < 31) return R[1]          // a red stripe up from each eye
		if (a > 2.75 && a < 3.25 && y > 29.75 && y < 30.5) return R[2]
		if (y > 30.75) return pick(M, 0)
	},
})
plate.plate(head, 'bridge', [-2.25, 26.75, -6.0], [2.25, 28.25, -5.1], M, {
	base: 1, seen: ['front', 'right', 'left', 'up'],
	mark: (face, x, y, z) => face == 'front' && px(x) == 0 ? pick(M, 2) : undefined,
})
plate.plate(head, 'muzzle', [-3.25, 24.25, -6.5], [3.25, 27.25, -5.0], M, {
	base: 2, seen: ['front', 'right', 'left', 'up', 'down'],
	mark: (face, x, y, z) => {
		if (face == 'down') return pick(M, 4)
		if (face == 'up') return Math.abs(x) < 0.75 && z < -6 ? V[1] : pick(M, 1)       // nostrils
		const t = face == 'front' ? x : z
		if (y < 25.5) {
			// the teeth: a dark gap line with fangs that cross it
			if (y > 24.75 && y < 25.25) return Math.abs(Math.abs(t) - 2.25) < 0.3 && face == 'front' ? pick(B, 1) : V[1]
			return mod(px(t), 2) ? pick(B, 1) : pick(B, 2)
		}
		if (face == 'front' && Math.abs(Math.abs(x) - 2.25) < 0.3 && y > 25.75 && y < 26.75) return R[1]   // a mark on each cheek
		if (y > 26.75) return pick(M, 1)
	},
})

// ---------------------------------------------------------------- ram horns: out, up, back and down
for (const s of [-1, 1]) {
	const d = garb.side(s)
	plate.stack(head, `horn_${d.tag}`, plate.mirror(s, [
		[[3.75, 31.5, -3.0], [5.25, 33.25, -1.5]],
		[[4.5, 33.0, -2.25], [6.25, 34.75, -0.25]],
		[[5.25, 34.25, -0.5], [6.75, 35.5, 1.75]],
		[[5.5, 33.0, 1.5], [7.0, 34.5, 3.25]],
		[[5.75, 31.5, 3.0], [6.75, 33.25, 4.25]],
		[[6.0, 30.75, 3.75], [6.5, 31.75, 4.75]],
	]), B, {
		base: (k, n) => [3, 2, 2, 1, 1, 0][k],
		mark: (face, x, y, z) => face != 'up' && face != 'down' && mod(px(y) + px(z), 3) == 0 ? pick(B, 4) : undefined,   // ridges
	})
}
return await kit.finish(here, o.pictures && path.resolve(String(o.pictures)))
