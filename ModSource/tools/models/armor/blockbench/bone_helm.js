// Hollow Bone helm, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\armor\blockbench\bone_helm.js [--pictures <folder>]
//
// A Hollow's skull worn as a helmet: a bone cap over the top of the head, a mask over the face with dark eye
// holes and a row of teeth, a brow ridge and a crest of teeth along the top, cheek plates and a neck guard,
// and a horn on each side that steps out, up and forward. All square-cut boxes, 2 texture pixels per unit.
const path = require('node:path'), fs = require('node:fs')
const o = bb.parseArgs(args, { value: ['pictures'] })
const here = path.resolve('ModSource/tools/models/armor/blockbench')
if (!fs.existsSync(path.join(here, 'kit.js'))) bb.fail('Run this from the project folder (the one that holds ModSource).')
const kit = require(path.join(here, 'kit.js'))(bb)
const garb = require(path.join(here, 'garb.js'))(kit)
const plate = require(path.join(here, 'plate.js'))(kit, garb)
const pal = require(path.join(here, 'palettes.js'))
const { pick, px, span } = garb
const B = pal.BONE, V = plate.VOID

kit.start('bone_helm', 128, 128)
const helm = kit.bone('bone_helm', [0, 24, 0], garb.root('Head'))

// the head is 24..32 and 8 wide; its second skin layer stands 0.5 off it (x, z +-4.5, y 23.5..32.5)
plate.plate(helm, 'skull', [-4.75, 28.5, -4.75], [4.75, 32.75, 4.75], B, {
	seen: ['front', 'back', 'right', 'left', 'up'],
	mark: (face, x, y, z) => {
		if (face == 'up') return pick(B, Math.max(Math.abs(x), Math.abs(z)) > 4.25 ? 1 : 2)
		// a seam where the two halves of the skull meet, down the back
		if (face == 'back' && px(x) == 0 && y < 32.25) return pick(B, 4)
		if (face == 'right' || face == 'left') {
			if (y < 29) return pick(B, 3)
			if (px(z) == px(2.25) && y < 31.5) return pick(B, 4)      // a crack behind the horn
		}
	},
})
// the mask over the face; the jaw below it is narrower
const eye = (x, y) => {
	const a = Math.abs(x)
	if (y < 27 || y > 28.75 || a < 0.75 || a > 3.25) return false
	if (y > 28.25 && a < 1.5) return false                         // the inner corner slants down: a hard stare
	if (y < 27.5 && a > 2.75) return false
	return true
}
plate.plate(helm, 'mask', [-4.6, 26.25, -5.25], [4.6, 31.25, -4.85], B, {
	seen: ['front', 'right', 'left', 'up', 'down'],
	mark: (face, x, y, z) => {
		if (face != 'front') return
		if (eye(x, y)) return y > 28.25 ? V[0] : V[1]
		if (eye(x, y + 0.5) || eye(x + Math.sign(x) * 0.5, y)) return pick(B, 4)     // the rim of the eye hole
		if (Math.abs(x) < 0.75 && y > 26.25 && y < 27) return px(x) == 0 || px(x) == -1 ? V[1] : undefined  // nose holes
		if (y > 30.75) return pick(B, 1)
		if (y < 26.75) return pick(B, 3)
	},
})
plate.plate(helm, 'jaw', [-3.75, 24.25, -5.15], [3.75, 26.5, -4.85], B, {
	seen: ['front', 'right', 'left', 'down'],
	mark: (face, x, y, z) => {
		if (face != 'front' && face != 'right' && face != 'left') return
		const t = face == 'front' ? x : z
		if (y > 25 && y < 26.25) return garb.mod(px(t), 2) ? pick(B, 1) : V[1]       // teeth
		if (y >= 26.25) return pick(B, 4)
	},
})
plate.plate(helm, 'brow', [-4.25, 28.75, -5.6], [4.25, 29.5, -5.1], B, { base: 1, seen: ['front', 'right', 'left', 'up', 'down'] })
plate.plate(helm, 'nose_ridge', [-0.75, 27.25, -5.75], [0.75, 30.75, -5.15], B, {
	base: 1, seen: ['front', 'right', 'left', 'up', 'down'],
	mark: (face, x, y, z) => face == 'front' && px(x) == 0 ? pick(B, 2) : undefined,
})
// the crest along the top: a low ridge and three teeth on it
plate.plate(helm, 'crest', [-0.75, 32.6, -4.0], [0.75, 33.5, 4.25], B, { base: 2, seen: ['front', 'back', 'right', 'left', 'up'] })
for (const [k, z0] of [[1, -3.0], [2, -0.5], [3, 2.25]]) {
	plate.stack(helm, `crest_tooth_${k}`, [
		[[-0.5, 33.25, z0], [0.5, 34.5, z0 + 1.25]],
		[[-0.3, 34.25, z0 + 0.5], [0.3, 35.25 + (k == 2 ? 0.5 : 0), z0 + 1.15]],
	], B, { seen: ['front', 'back', 'right', 'left', 'up'] })
}
for (const s of [-1, 1]) {
	const d = garb.side(s)
	// cheek plates: down the side of the face to the jaw, clear of the shoulder plates under them
	const [c0, c1] = span(s, 4.65, 5.25)
	plate.plate(helm, `cheek_${d.tag}`, [c0, 25.5, -4.7], [c1, 29.25, 1.0], B, {
		seen: ['front', 'back', d.outer, 'up', 'down'],
		mark: (face, x, y, z) => face == d.outer && z > -1 && z < -0.5 && y < 28.5 ? pick(B, 4) : undefined,
	})
	// the horn: out of the side of the skull, up, then forward at the tip
	plate.stack(helm, `horn_${d.tag}`, plate.mirror(s, [
		[[4.6, 29.5, -2.75], [6.25, 31.0, -1.0]],
		[[5.5, 30.75, -2.6], [7.0, 32.5, -1.15]],
		[[6.0, 32.25, -2.85], [7.25, 34.0, -1.4]],
		[[5.75, 33.75, -3.4], [6.75, 35.25, -2.15]],
		[[5.5, 35.0, -3.9], [6.25, 36.0, -3.0]],
	]), B, { base: (k, n) => k == 0 ? 3 : k == n - 1 ? 0 : k == 1 ? 2 : 1 })
}
// the neck guard down the back of the head
plate.plate(helm, 'neck_guard', [-4.4, 24.5, 4.85], [4.4, 28.75, 5.35], B, {
	seen: ['back', 'right', 'left', 'up', 'down'],
	mark: (face, x, y, z) => face == 'back' && y < 28 && garb.mod(px(y), 3) == 0 ? pick(B, 4) : undefined,   // lames
})
return await kit.finish(here, o.pictures && path.resolve(String(o.pictures)))
