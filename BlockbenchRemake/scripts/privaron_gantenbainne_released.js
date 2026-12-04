// Gantenbainne, Resurreccion Dragra, remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\privaron_gantenbainne_released.js
//
// Matched to BlockbenchRemake/references.md: the same head (burnt-orange afro, sideburns, goatee, grin) with the
// sunglasses-shaped mask plate pulled down over the eyes and bone horn plates sweeping back from the temples. The
// jacket is gone: a bare dark chest; armadillo armour, overlapping curved bands of bone plate down the back that end
// in a long tail of shrinking plates with a ridge of spines (tail_1..5); long arms sheathed in dome-shaped plates
// from a big shoulder dome to the wrist; in each fist a punch dagger shaped like a dragon head, its snout and open
// toothed jaws pointing down along the punch, glowing eyes and swept horns. Plated hip guards over the hakama and
// armoured shins. Bones and pivots are the current model's; horn_left / horn_right and dagger_left / dagger_right
// are new.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const L = require(path.resolve('BlockbenchRemake/scripts/lib_privaron.js'))(kit)

kit.start('privaron_gantenbainne_released', { px: 2 })

const P = L.gantSpec(true)
const me = L.person({ ...P, collar: 'none', sleeves: 'bare', hands: false, wristband: false, deltoid: false, forearm: false })
L.gantHead(me.F, P, true)
const { body, Sx, Sy, H, cd, cw, W, skin } = me

// ---------------------------------------------------------------------------------------------- materials
const plate = kit.surface((p) => {
	const n = kit.noise(p.x, p.y, p.z, 2.2, 41)
	const edge = p.face != 'up' && p.face != 'down' && p.j >= p.h - 1
	return edge ? '#a9a191' : kit.mix('#f2eee2', '#d6cebb', n * 0.8)
}, { noise: 0.025, rim: 0.12 })
const dark = L.flat('#1d1416', 0.03, 0)
const tooth = L.flat('#fbf8ef', 0.02, 0.05)
const glowEye = kit.surface((p) => p.face == 'front' ? { c: '#ffbf3a', glow: true } : '#7a3d10', { noise: 0, rim: 0 })

// ---------------------------------------------------------------------------------------------- chest muscles
kit.sides((s) => kit.round(body, 'pec', [s * 0.2, Sy - 3.0, -cd - 0.42], [s * 2.4, Sy - 0.7, -cd + 0.4], skin, { bevel: [0.3, 0.35, 0.2], rot: [0, 0, s * 4], pivot: [s * 1.2, Sy - 1.8, -cd] }))
for (let k = 0; k < 3; k++) kit.sides((s) => kit.box(body, `ab_${k}`, [s * 0.18, Sy - 4.6 - k * 1.35, -2.85 + k * 0.05], [s * 1.3, Sy - 3.55 - k * 1.35, -2.0], skin))

// ---------------------------------------------------------------------------------------------- back armour
// bands from the shoulders to the waist, each overlapping the one below like an armadillo's shell
for (let k = 0; k < 5; k++) {
	const y1 = Sy + 1.4 - k * 2.0, y0 = y1 - 2.4, w = cw + 0.3 - k * 0.35, z = cd + 0.15 + k * 0.02
	kit.box(body, `band_${k}`, [-w * 0.55, y0, z], [w * 0.55, y1, z + 0.6], plate, { rot: [10, 0, 0], pivot: [0, y1, z] })
	kit.sides((s) => kit.box(body, `band_side_${k}`, [s * w * 0.5, y0 + 0.1, z - 0.15], [s * (w + 0.35), y1 - 0.1, z + 0.45], plate, { rot: [10, s * 38, 0], pivot: [s * w * 0.5, y1, z] }))
}

// ---------------------------------------------------------------------------------------------- arms
kit.sides((s, side) => {
	const arm = me.arms[side], hx = s * (Sx + 0.95)
	// the arm sheathed in dome-shaped plates, from a big dome on the shoulder down to the wrist
	kit.ball(arm, 'shoulder_dome', [s * (Sx + 0.7), Sy + 0.3, 0], [2.5, 1.7, 2.6], plate, { slices: 2, flat: 0.35 })
	const domes = [[Sy - 2.3, 1.85], [Sy - 4.3, 1.8], [Sy - 6.3, 1.75], [Sy - 8.1, 1.7]]
	domes.forEach(([y, r], k) => {
		const x = s * (Sx + 0.6 + k * 0.1)
		kit.round(arm, `dome_${k}`, [x - r, y - 1.0, -r - 0.05], [x + r, y + 1.0, r], plate, { bevel: [r * 0.45, 0.45, r * 0.45] })
	})
	// the fist, closed round the grip of the punch dagger
	kit.round(arm, 'fist', [hx - 1.0, W - 1.9, -0.95], [hx + 1.0, W + 0.1, 0.95], skin, { bevel: 0.35, axes: 'xz' })
	// the punch dagger: a dragon head below the fist, its snout and open jaws pointing down along the punch
	const g = kit.bone(`dagger_${side}`, [hx, W - 1.0, 0], arm)
	kit.box(g, 'grip', [hx - 1.3, W - 1.4, -0.35], [hx + 1.3, W - 0.6, 0.35], L.flat('#3a2a22', 0.04, 0.1))
	kit.round(g, 'skull', [hx - 1.55, W - 4.7, -1.7], [hx + 1.55, W - 1.8, 1.6], plate, { bevel: 0.5 })
	const up = { rot: [-14, 0, 0], pivot: [hx, W - 4.4, -0.9] }, low = { rot: [14, 0, 0], pivot: [hx, W - 4.4, 0.9] }
	kit.taper(g, 'upper_jaw', plate, { a: [hx, W - 4.3, -0.95], b: [hx, W - 7.4, -1.15], ra: [2.8, 1.5], rb: [1.6, 1.0], steps: 2, bevel: 0.3, ...up })
	kit.taper(g, 'lower_jaw', plate, { a: [hx, W - 4.3, 0.95], b: [hx, W - 6.7, 1.1], ra: [2.4, 1.2], rb: [1.5, 0.9], steps: 2, bevel: 0.25, ...low })
	kit.box(g, 'mouth', [hx - 1.0, W - 5.0, -0.35], [hx + 1.0, W - 4.3, 0.35], dark, { hide: ['up'] })
	for (let t = 0; t < 3; t++) {
		const tx = hx - 0.7 + t * 0.7
		kit.box(g, `fang_up_${t}`, [tx - 0.15, W - 7.0 + (t == 1 ? 0.4 : 0), -0.45], [tx + 0.15, W - 5.9, -0.15], tooth, up)
		kit.box(g, `fang_low_${t}`, [tx - 0.15, W - 6.5, 0.15], [tx + 0.15, W - 5.7 - (t == 1 ? 0.3 : 0), 0.45], tooth, low)
	}
	kit.sides((e) => {
		kit.box(g, 'eye', [hx + e * 0.35, W - 3.2, -1.82], [hx + e * 1.2, W - 2.65, -1.6], glowEye, { hide: ['back'] })
		kit.box(g, 'brow', [hx + e * 0.25, W - 2.65, -2.05], [hx + e * 1.45, W - 2.2, -1.4], plate, { rot: [0, 0, e * 14], pivot: [hx + e * 0.85, W - 2.4, -1.7] })
		kit.arc(g, 'horn', plate, { at: [hx + e * 1.3, W - 2.4, -0.4], plane: 'xy', angle: e * 35, bend: e * -10, count: 3, len: 0.9, size: [0.65, 0.65], size_end: [0.2, 0.2] })
	})
})

// ---------------------------------------------------------------------------------------------- legs
kit.sides((s, side) => {
	const leg = me.legs[side], lx = s * (me.Lx + 0.3)
	// hip guard: a curved plate over the front and outside of the thigh
	kit.box(leg, 'hip_guard', [s * (me.Lx - 1.2), H - 4.2, -2.75], [s * (me.Lx + 1.6), H + 0.6, -2.15], plate, { rot: [-6, 0, 0], pivot: [0, H + 0.6, -2.4] })
	kit.box(leg, 'hip_guard_side', [s * (me.Lx + 1.9), H - 4.0, -2.4], [s * (me.Lx + 2.5), H + 0.6, 1.8], plate, { rot: [0, 0, s * -6], pivot: [s * (me.Lx + 2.2), H + 0.6, 0] })
	kit.box(leg, 'hip_guard_corner', [s * (me.Lx + 1.2), H - 4.1, -2.6], [s * (me.Lx + 2.4), H + 0.6, -2.0], plate, { rot: [0, s * 40, 0], pivot: [s * (me.Lx + 1.8), H, -2.3] })
	// armoured shins and knee
	kit.taper(leg, 'greave', plate, { a: [lx + s * 0.15, 6.6, -0.1], b: [lx + s * 0.2, 1.25, -0.1], ra: [4.9, 4.8], rb: [5.4, 5.2], steps: 2, bevel: 0.6 })
	kit.box(leg, 'knee', [lx - 1.4, 6.0, -3.0], [lx + 1.4, 8.4, -1.7], plate, { rot: [-8, 0, 0], pivot: [lx, 7.2, -2.3] })
})

// ---------------------------------------------------------------------------------------------- tail
const pivots = [[0, 13.52, 3.604], [0, 12.584, 8.056], [0, 11.648, 12.084], [0, 10.712, 15.688], [0, 9.776, 18.868], [0, 8.9, 22.4]]
let parent = body
for (let k = 0; k < 5; k++) {
	const [, y0, z0] = pivots[k], [, y1, z1] = pivots[k + 1]
	const tb = kit.bone(`tail_${k + 1}`, pivots[k], parent, k == 0 ? [-22, 0, 0] : [7, 0, 0])
	const w = 4.4 - k * 0.65, h = 3.4 - k * 0.42
	kit.taper(tb, 'seg', plate, { axis: 'z', a: [0, y0, z0 - (k == 0 ? 1.4 : 0.5)], b: [0, y1, z1 + 0.3], ra: [w, h], rb: [w * 0.86, h * 0.88], steps: 1, bevel: 0.5 })
	kit.arc(tb, 'spine', plate, { at: [0, (y0 + y1) / 2 + h * 0.4, (z0 + z1) / 2], plane: 'yz', angle: -40, bend: -12, count: 2, len: 0.9 - k * 0.08, size: [0.55, 0.7], size_end: [0.2, 0.25] })
	if (k == 4) kit.arc(tb, 'tip', plate, { at: [0, y1, z1 + 0.2], plane: 'yz', angle: -95, bend: 8, count: 2, len: 1.0, size: [1.2, 1.1], size_end: [0.3, 0.3] })
	parent = tb
}

const borrowed = kit.borrow()
const summary = await kit.finish()
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
