// Evolving Gillian, remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\evolving_gillian.js
//
// Design/HollowRoster.md: "As Gillian, unique horned mask with red markings. Faster Cero, eats other Hollows to
// heal." Hitbox 4.0 x 10.5.
// The Gillian body (lib_menos.js) at 1.05, but the black cloak is split down the front and shows the white body
// forming inside: a sternum, ribs curving round it, and a Hollow hole ringed in bone; a half-grown bony arm reaches
// out of the split. Bone spurs break through both shoulders. The mask is its own: a long shield, wide at the brow
// and narrowing to a jagged chin, with red chevrons on the brow, glowing red eyes with red stripes running down
// from them, a short hooked nose, a fanged grin and two horns that rise from the temples with red tips. Bones and
// pivots as the current model; the inner arm is part of the body bone.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const lib = require(path.resolve('BlockbenchRemake/scripts/lib_menos.js'))(kit)

kit.start('evolving_gillian', { px: 1 })
const S = 1.05
const RED = '#c8141c'

// the split: how far round from the front (degrees) the cloak is open at each band
const OPEN = { 56: 12, 70: 24, 84: 24, 98: 12 }
const rx = (y) => 14 + 20 * Math.pow(1 - y / 126, 1.6)
const g = lib.buildGillian({
	S, cloak: '#18161d',
	rx, rz: (y) => rx(y) * 0.86,
	skip: (y0, a) => OPEN[y0] !== undefined && Math.min(a, 360 - a) < OPEN[y0],
	arm: { pivot: [13, 123, 0], shoulder: [15, 121.5, 0], elbow: [20, 94, -2], lowerPivot: [19, 94, -1.5], wrist: [24, 58, -7], hand: 1.6 },
	head: [0, 132, 0], jaw: [0, 138.5, -5], cero: [0, 137.5, -18],
	hood: { c: [0, 147.5, 2], r: [10.8, 12.4, 10.5] },
	collar: { y: 129.5, r: 11, n: 18, len: 4.2, count: 3, pitch: 58, w: 2.6 },
	tongue: { at: [0, 138.2, -10.4] },
})
const { s, B } = g
const { white } = g.paints
const dark = lib.flat('#0a080c')
const teeth = lib.boneWhite('#f6f3ea', { rim: 0 })
const inner = lib.boneWhite('#e9e3d3', { seed: 9 })

// the mask's paint: red chevrons on the brow and red stripes down from the eyes, both glowing
const maskPaint = kit.surface((p) => {
	const x = p.x / S, y = p.y / S, ax = Math.abs(x)
	const base = kit.scale('#eeeadf', 1 - 0.08 * kit.noise(x, y, p.z, 2.5, 5))
	if (p.face == 'front' || p.face == 'up') {
		for (const y0 of [151.0, 153.4]) if (ax < 7.5 && Math.abs(y - (y0 + 0.55 * ax)) < 0.6) return { c: RED, glow: true }
		if (Math.abs(ax - 4.6) < 0.55 && y > 133 && y < 144.4) return { c: RED, glow: true }
		if (Math.abs(ax - 6.2) < 0.45 && y > 136.5 && y < 144.2) return { c: kit.scale(RED, 0.85), glow: true }
	}
	return base
}, { noise: 0.025, rim: 0.08 })
const eye = kit.surface((p) => p.face == 'front' ? { c: p.j == 0 ? '#ff3b2e' : '#ff8a6a', glow: true } : '#07050a', { noise: 0, rim: 0 })
const horn = kit.surface((p) => {
	const k = parseInt((p.name.match(/_(\d+)$/) || [0, 0])[1])
	if (k >= 6) return { c: RED, glow: true }
	if (k == 5) return kit.mix('#e6dfcf', RED, 0.6)
	return kit.scale('#e6dfcf', 1 - 0.1 * kit.noise(p.x, p.y, p.z, 2, 4))
}, { noise: 0.03, rim: 0.1 })

// ---------------------------------------------------------------------------------------------- the body inside
const Y = B.body
s.ball(Y, 'torso', [0, 92, -1], [11.5, 25, 9.5], inner, { slices: 6, flat: 0.3 })
s.round(Y, 'sternum', [-1.5, 80, -12.2], [1.5, 99.6, -9.5], inner, { bevel: 0.5 })
for (const [i, y] of [80.5, 85, 89.5, 94].entries()) {
	kit.sides((m) => s.ray(Y, `rib_${i}_${m}`, inner, { at: [m * 1.2, y, -11.0], pitch: 96, yaw: -m * 72, twist: -m * 30, count: 3, len: 4.4 - i * 0.2, size: [1.7, 1.5], size_end: [1.2, 1.1], overlap: 0.4 }))
}
// the Hollow hole, ringed in bone, above the ribs
s.ball(Y, 'hole', [0, 104.5, -10.2], [3.4, 3.4, 0.7], dark, { slices: 3, axis: 'z', flat: 0.3 })
for (let k = 0; k < 10; k++) {
	const a = k * 36 * Math.PI / 180
	s.box(Y, `hole_rim_${k}`, [Math.sin(a) * 4 - 0.9, 104.5 + Math.cos(a) * 4 - 0.9, -11.6], [Math.sin(a) * 4 + 0.9, 104.5 + Math.cos(a) * 4 + 0.9, -10], inner, { rot: [0, 0, k * 36], pivot: [Math.sin(a) * 4, 104.5 + Math.cos(a) * 4, -10.8] })
}
kit.sides((m) => s.ray(Y, `clavicle_${m}`, inner, { at: [m * 1.5, 111, -10.0], pitch: 92, yaw: -m * 76, twist: -m * 26, count: 2, len: 3.4, size: [1.8, 1.6], overlap: 0.4 }))
// the half-grown arm reaching out of the split, with a three-fingered claw
const reach = s.ray(Y, 'inner_arm', inner, { at: [-5.5, 92, -9.5], pitch: 118, yaw: 28, count: 4, len: 4.4, size: [2.6, 2.6], size_end: [1.8, 1.8], bend: 6, overlap: 0.5 })
s.ball(Y, 'inner_hand', reach.at, [1.9, 1.6, 1.9], inner, { slices: 3 })
for (const t of [-1, 0, 1]) s.ray(Y, `inner_claw_${t}`, inner, { at: [reach.at[0] + t * 1.1, reach.at[1] - 0.6, reach.at[2] - 0.8], pitch: 140, yaw: 20 - t * 22, count: 3, len: 2.0, size: [0.9, 0.9], size_end: [0.4, 0.4], bend: 16, overlap: 0.3 })

// bone spurs breaking through the shoulders
kit.sides((m) => {
	s.ray(Y, `spur_a_${m}`, white, { at: [m * 12, 124, 3], pitch: 32, yaw: -m * 120, count: 3, len: 4.2, size: [3.4, 3.4], size_end: [0.8, 0.8], bend: -8, overlap: 0.5 })
	s.ray(Y, `spur_b_${m}`, white, { at: [m * 14.5, 121, -2], pitch: 55, yaw: -m * 95, count: 3, len: 3.4, size: [2.6, 2.6], size_end: [0.6, 0.6], bend: -10, overlap: 0.5 })
	s.ray(Y, `spur_c_${m}`, white, { at: [m * 13.5, 116, 6], pitch: 70, yaw: -m * 140, count: 2, len: 3.0, size: [2.2, 2.2], size_end: [0.6, 0.6], overlap: 0.5 })
})

// ---------------------------------------------------------------------------------------------- mask
const H = B.head
// the upper shield: wide at the brow, narrowing down to the mouth
s.taper(H, 'face', maskPaint, { a: [0, 138.6, -7.4], b: [0, 157.5, -7.4], ra: [14, 7.4], rb: [19.5, 7.4], steps: 5, bevel: 2.0, curve: 0.8 })
s.ball(H, 'crown', [0, 157.2, -7.2], [9.6, 2.6, 3.6], maskPaint, { slices: 3, flat: 0.4 })
kit.sides((m) => {
	s.round(H, `brow_${m}`, [m * 1.4, 148.4, -12.6], [m * 8.6, 150.0, -9.6], maskPaint, { bevel: 0.6, rot: [0, 0, -m * 14], pivot: [m * 5, 149.2, -11] })
	s.box(H, `socket_${m}`, [m * 2.2, 145.4, -11.45], [m * 7.6, 147.8, -10.6], dark, { rot: [0, 0, -m * 14], pivot: [m * 4.9, 146.6, -11], hide: ['back'] })
	s.box(H, `eye_${m}`, [m * 2.8, 146.0, -11.65], [m * 7.0, 147.2, -10.8], eye, { rot: [0, 0, -m * 14], pivot: [m * 4.9, 146.6, -11], hide: ['back'] })
	s.round(H, `cheek_${m}`, [m * 2.4, 140.4, -11.9], [m * 7.4, 143.6, -9], maskPaint, { bevel: 0.7, rot: [0, m * -12, 0], pivot: [m * 4.9, 142, -10.5] })
	// horns from the temples: out, then up, red at the tips
	s.ray(H, `horn_${m}`, horn, { at: [m * 8.2, 153.5, -5], pitch: 42, yaw: -m * 90, count: 8, len: 3.8, size: [3.6, 3.6], size_end: [0.7, 0.7], bend: -8, overlap: 0.5 })
})
// short hooked nose
s.ray(H, 'nose', maskPaint, { at: [0, 145.2, -11.3], pitch: 88, yaw: 0, count: 3, len: 2.6, size: [3.0, 3.4], size_end: [1.1, 1.2], bend: 34, overlap: 0.5 })
// the grin: a wide dark mouth with fangs
s.box(H, 'mouth', [-6.4, 137.9, -10.9], [6.4, 139.4, -6], dark)
kit.sides((m) => s.box(H, `mouth_corner_${m}`, [m * 5.6, 138.6, -10.85], [m * 7.9, 139.6, -6], dark, { rot: [0, 0, m * 24], pivot: [m * 6, 139, -8] }))
for (let i = 0; i < 7; i++) {
	const x = -5.4 + i * 1.8, fang = i == 1 || i == 5
	s.ray(H, `tooth_up_${i}`, teeth, { at: [x, 139.5, -10.9], pitch: 180, count: fang ? 2 : 1, len: fang ? 1.6 : 1.1, size: [fang ? 1.3 : 1.0, 0.7], size_end: [0.5, 0.5], overlap: 0.3 })
}
// jaw: the lower point of the shield, ending in a jagged chin
const J = B.jaw
s.taper(J, 'jaw', maskPaint, { a: [0, 138.3, -7.6], b: [0, 131.2, -7.8], ra: [13.6, 7.0], rb: [5.6, 6.0], steps: 4, bevel: 1.4 })
for (const [t, l] of [[-2.2, 2.0], [0, 3.0], [2.2, 2.0]]) s.ray(J, `chin_${t}`, maskPaint, { at: [t, 132.0, -8.4], pitch: 180 + t * 6, count: 2, len: l, size: [1.8, 2.2], size_end: [0.6, 0.7], overlap: 0.4 })
for (let i = 0; i < 6; i++) {
	const x = -4.5 + i * 1.8, fang = i == 1 || i == 4
	s.ray(J, `tooth_low_${i}`, teeth, { at: [x, 137.9, -10.4], pitch: 0, count: 1, len: fang ? 2.0 : 1.2, size: [fang ? 1.2 : 0.9, 0.7], size_end: [0.5, 0.5] })
}

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish()
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
