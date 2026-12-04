// Hollow Bone cuirass, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\armor\blockbench\bone_cuirass.js [--pictures <folder>]
//
// A ribcage of Hollow bone worn over a dark hide jerkin: collar bones, a sternum and four pairs of ribs that step
// down and out round the chest, a spine with a spur on each vertebra and two shoulder blades on the back. On each
// arm a hide sleeve, three stepped bone lames over the shoulder with a spike, and a bone bracer with a spur.
// The shoulder pieces are on the arm bones, so they move with the arm and never cut into the chest.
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

kit.start('bone_cuirass', 256, 128)
const body = kit.bone('bone_ribs', [0, 24, 0], garb.root('Body'))

// ---------------------------------------------------------------- the hide jerkin (a top's torso: 4.55 x 2.55)
plate.plate(body, 'jerkin', [-4.5, 12, -2.5], [4.5, 24.5, 2.5], H, {
	seen: ['front', 'back', 'right', 'left', 'up'], inflate: 0.05,
	mark: (face, x, y, z) => {
		if (face == 'up') return pick(H, 1)
		const t = face == 'front' || face == 'back' ? x : z
		if (y < 13) return pick(H, y < 12.5 ? 4 : 3)                      // the hem
		if ((face == 'right' || face == 'left') && px(t) == 0) return pick(H, 3)   // the side seam
		if (face == 'front' || face == 'back') {
			if (mod(px(t), 4) == 1 && mod(px(y), 4) == 2) return pick(H, 3)  // stitches
		}
	},
})

// ---------------------------------------------------------------- the ribcage on the front
plate.plate(body, 'collar_bones', [-4.2, 23.0, -3.0], [4.2, 24.2, -2.45], B, {
	base: 1, seen: ['front', 'right', 'left', 'up', 'down'],
	mark: (face, x, y, z) => face == 'front' && Math.abs(x) < 0.75 ? pick(B, 3) : undefined,
})
plate.plate(body, 'sternum', [-0.75, 14.5, -3.25], [0.75, 23.4, -2.45], B, {
	seen: ['front', 'right', 'left', 'up', 'down'],
	mark: (face, x, y, z) => face == 'front' && mod(px(y), 4) == 0 ? pick(B, 4) : undefined,   // its segments
})
plate.plate(body, 'xiphoid', [-0.5, 13.75, -3.1], [0.5, 14.75, -2.6], B, { base: 3, seen: ['front', 'right', 'left', 'down'] })
const RIBS = [22.0, 20.25, 18.5, 16.75]
RIBS.forEach((yt, i) => {
	for (const s of [-1, 1]) {
		const d = garb.side(s)
		const [a0, a1] = span(s, 0.5, 2.75), [b0, b1] = span(s, 2.5, 4.4)
		const lvl = 1 + (i > 1 ? 1 : 0)
		plate.plate(body, `rib_${i + 1}${d.tag}_a`, [a0, yt - 1, -3.1], [a1, yt, -2.45], B, { base: lvl, seen: ['front', d.outer, 'up', 'down'] })
		plate.plate(body, `rib_${i + 1}${d.tag}_b`, [b0, yt - 1.5, -3.0], [b1, yt - 0.5, -2.45], B, { base: lvl + 1, seen: ['front', d.outer, d.inner, 'up', 'down'] })
	}
})

// ---------------------------------------------------------------- the spine and shoulder blades on the back
plate.plate(body, 'spine', [-0.5, 13, 2.45], [0.5, 23.75, 2.85], B, { base: 3, seen: ['back', 'right', 'left', 'up', 'down'] })
for (let k = 0; k < 5; k++) {
	const y0 = 13.5 + 2 * k
	plate.plate(body, `vertebra_${k + 1}`, [-0.9, y0, 2.45], [0.9, y0 + 1.25, 3.05], B, { base: 2, seen: ['back', 'right', 'left', 'up', 'down'] })
	plate.stack(body, `spur_${k + 1}`, [
		[[-0.45, y0 + 0.5, 2.9], [0.45, y0 + 1.5, 3.75]],
		[[-0.3, y0 + 1.0, 3.5], [0.3, y0 + 1.85, 4.3]],
	], B, { seen: ['back', 'right', 'left', 'up', 'down'] })
}
for (const s of [-1, 1]) {
	const d = garb.side(s)
	const [x0, x1] = span(s, 1.25, 3.6)
	plate.plate(body, `blade_${d.tag}`, [x0, 18.75, 2.45], [x1, 22.5, 2.9], B, {
		seen: ['back', 'right', 'left', 'up', 'down'],
		mark: (face, x, y, z) => {
			if (face != 'back') return
			// narrower at the bottom: the blade is a triangle point down
			if (y < 19.75 && Math.abs(Math.abs(x) - 2.425) > 0.75) return null
			if (px(y) == px(21.5) && Math.abs(Math.abs(x) - 2.425) < 0.9) return pick(B, 4)   // the ridge across it
		},
	})
}

// ---------------------------------------------------------------- the arms
for (const s of [-1, 1]) {
	const d = garb.side(s)
	const arm = kit.bone(`bone_pauldron_${d.tag}`, [s * 5, 22, 0], garb.root(d.Name + 'Arm'))
	// arm skin x 4..8 (3 wide on a slim arm), its second layer 0.25 off
	const [h0, h1] = span(s, 3.6, 8.4)
	plate.plate(arm, 'sleeve', [h0, 15, -2.4], [h1, 23.75, 2.4], H, {
		base: 2, seen: ['front', 'back', d.outer, d.inner], rim: false,
		mark: (face, x, y, z) => (face == d.outer || face == d.inner) && px(z) == 0 ? pick(H, 3) : undefined,
	})
	const [r0, r1] = span(s, 3.45, 8.55)
	plate.plate(arm, 'bracer', [r0, 14, -2.65], [r1, 17.25, 2.65], B, {
		base: 2,
		mark: (face, x, y, z) => {
			if (face == 'down') return Math.abs(z) < 2 && Math.abs(x - s * 6) < 2 ? pick(H, 4) : pick(B, 4)
			if (face == 'up') return
			if (y > 15.25 && y < 15.75) return pick(H, 2)                 // a hide strap round it
		},
	})
	plate.stack(arm, `bracer_spur`, plate.mirror(s, [
		[[8.4, 15, -0.5], [9.25, 16.25, 0.5]],
		[[9.1, 15.75, -0.3], [9.75, 16.75, 0.3]],
	]), B, { seen: ['front', 'back', d.outer, 'up', 'down'] })
	// three lames over the shoulder, each lower one further out
	const lames = [[4.25, 8.6, 22.9, 24.4, 2.9, 1], [5.5, 9.0, 22.0, 23.75, 3.1, 2], [6.25, 9.25, 20.5, 22.25, 2.85, 3]]
	lames.forEach(([a, b, y0, y1, hz, lvl], k) => {
		const [x0, x1] = span(s, a, b)
		plate.plate(arm, `lame_${k + 1}`, [x0, y0, -hz], [x1, y1, hz], B, {
			base: lvl,
			mark: (face, x, y, z) => face == 'up' && k == 0 && Math.abs(Math.abs(x) - 6.25) > 1.75 ? pick(B, 1) : undefined,
		})
	})
	plate.stack(arm, 'spike', plate.mirror(s, [
		[[6.75, 24.5, -0.75], [8.0, 26.0, 0.75]],
		[[7.5, 25.75, -0.5], [8.5, 27.0, 0.5]],
		[[8.0, 26.75, -0.3], [8.75, 27.5, 0.3]],
	]), B, { base: (k) => 2 - k, seen: ['front', 'back', 'right', 'left', 'up', 'down'] })
}
return await kit.finish(here, o.pictures && path.resolve(String(o.pictures)))
