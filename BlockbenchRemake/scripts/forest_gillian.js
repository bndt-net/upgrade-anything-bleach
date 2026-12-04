// Menos Forest Gillian, remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\forest_gillian.js
//
// Design/HollowRoster.md: "As Gillian, mask with downturned jaw; grey-black cloak." Hitbox 4.0 x 9.0.
// The Gillian body (lib_menos.js) built at 0.95 and hunched: the cloak leans forward toward the top, a hump rises
// behind the shoulders and the head is thrust forward and down in front of it. The cloak is an ash grey-green,
// ragged: the hem uneven and torn strips hanging over the middle and the hem. Pale quartz branches grow from the
// shoulders and the hump (it lives in the Menos Forest). Long arms droop to the knees. The mask is broad and flat:
// a heavy brow over slanted glowing slit eyes, a short broken-off nose, a crack running across it, and a
// downturned, cracked lower jaw with two tusks rising from its corners. Bones and pivots as the current model.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const lib = require(path.resolve('BlockbenchRemake/scripts/lib_menos.js'))(kit)

kit.start('forest_gillian', { px: 1 })
const S = 0.95

// a crack across the mask, in the Gillian's own units (x, y on the front of the mask)
const CRACK = [[-12, 139.5], [-7.5, 136.2], [-4.5, 137.4], [-1, 133.2], [2.5, 134.4], [5.5, 130.6], [8, 129.2], [7, 125.5], [9.5, 122.5]]
const nearCrack = (x, y) => {
	let best = 99
	for (let i = 0; i < CRACK.length - 1; i++) {
		const [ax, ay] = CRACK[i], [bx, by] = CRACK[i + 1]
		const t = Math.max(0, Math.min(1, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)))
		best = Math.min(best, Math.hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay)))
	}
	return best
}
const maskWhite = kit.surface((p) => {
	const x = p.x / S, y = p.y / S
	const base = kit.scale('#e4e0d2', 1 - 0.12 * kit.noise(x, y, p.z, 2.5, 21))
	if (p.face == 'front' || p.face == 'up') {
		const d = nearCrack(x, y)
		if (d < 0.55) return '#1c1a18'
		if (d < 1.2) return kit.scale(base, 0.8)
	}
	return base
}, { noise: 0.03, rim: 0.09 })

const rx = (y) => 15 + 20.5 * Math.pow(Math.max(0, 1 - y / 120), 1.7)
const cz = (y) => -7 * Math.pow(y / 120, 2.2)
const g = lib.buildGillian({
	S, cloak: '#3d4239', white: '#e4e0d2', limb: '#26291f',
	rx, rz: (y) => rx(y) * 0.86, cz, top: 120, levels: [0, 14, 28, 42, 56, 70, 84, 98, 110, 120],
	// a ragged hem: every panel ends at its own height
	cut: (k) => [-(kit.rand(k, 3, 1, 5) * 3.2), 0],
	arm: { pivot: [13, 123, 0], shoulder: [15.2, 118.5, -5], elbow: [21, 94, -6], lowerPivot: [19, 94, -1.5], wrist: [29, 33, -12], hand: 1.6 },
	head: [0, 120, -13], jaw: [0, 129, -15.5], cero: [0, 128, -27.5],
	hood: { c: [0, 131, -10.5], r: [11, 9.6, 10.5], slices: 7 },
	collar: { y: 121.5, r: 11.5, n: 18, len: 4.2, count: 3, pitch: 58, w: 2.6, sz: 0.9 },
	tongue: { at: [0, 126.8, -22.6], pitch: 160 },
	foot: { z: -3 },
})
const { s, B } = g
const { cloth, mass, white } = g.paints
const dark = lib.flat('#0d0c0b')
const teeth = lib.boneWhite('#efeadb', { rim: 0 })
const slit = kit.surface((p) => p.face == 'front' ? { c: p.i > 0 && p.i < p.w - 1 ? '#ffd2a0' : '#ff7a3c', glow: true } : '#0b0a09', { noise: 0, rim: 0 })
const quartz = kit.surface((p) => {
	const f = { up: 1.12, front: 1.0, left: 0.9, right: 0.82, back: 0.78, down: 0.7 }[p.face]
	const vein = (p.i + p.j) % 5 == 0 ? 1.08 : 1
	return kit.scale(kit.mix('#dfeae6', '#b8cbc8', kit.noise(p.x, p.y, p.z, 2, 31)), f * vein)
}, { noise: 0.02, rim: 0.12, light: { up: 1, down: 1, front: 1, back: 1, left: 1, right: 1 } })
// torn strips: the bottom rows of each strip are cut away in a jagged line
const tatter = (base) => kit.surface((p) => {
	if (p.face == 'up' || p.face == 'down') return kit.scale(base, 0.6)
	const jag = 1 + Math.floor(kit.rand(Math.round(p.x * 3 + p.z * 5), p.i, 9, 77) * 4)
	if (p.h - 1 - p.j < jag && p.i % 3 != 1) return null
	if (p.face == 'back') return kit.scale(base, 0.45)
	const u = Math.abs(2 * (p.i + 0.5) / p.w - 1)
	return kit.scale(base, (1.08 - 0.35 * u * u) * (0.9 + 0.2 * kit.noise(p.x, p.y * 0.3, p.z, 3, 8)))
}, { noise: 0.04, rim: 0 })

// ---------------------------------------------------------------------------------------------- hunch and tatters
// the hump behind the shoulders, and the neck reaching forward and down to the head
s.ball(B.body, 'hump', [0, 120, 4], [14.5, 13, 12.5], mass, { slices: 7, flat: 0.3 })
s.ball(B.body, 'hump_top', [0, 132, 3.5], [10.5, 6.5, 9.5], mass, { slices: 4, flat: 0.35 })
s.taper(B.body, 'neck', mass, { axis: 'z', a: [0, 123.5, -2], b: [0, 124.5, -12], ra: [14, 10], rb: [12, 10], steps: 2, bevel: 2 })
const torn = tatter('#4f5648')
for (const [bone, y0, y1, seed] of [[B.cloak_1, 46, 62, 1], [B.cloak_1, 70, 82, 2], [B.cloak_2, 14, 26, 3]]) {
	s.band(bone, `tatters_${seed}`, torn, {
		y0, y1, r0: [rx(y0) + 1.9, rx(y0) * 0.86 + 1.9], r1: [rx(y1) + 1.9, rx(y1) * 0.86 + 1.9], c0: [0, cz(y0)], c1: [0, cz(y1)],
		n: 18, thick: 0.8, ext: 0, start: 10 * seed, widen: 0.55, hide: ['up'],
		skip: (k) => kit.rand(k, seed, 4, 12) < 0.45,
		cut: (k) => [Math.min(y0 - 1, 3 + kit.rand(k, seed, 5, 13) * 7), 0],
	})
}

// ---------------------------------------------------------------------------------------------- quartz branches
const branch = (name, at, pitch, yaw, count, len, size) => {
	const tip = s.ray(B.body, name, quartz, { at, pitch, yaw, count, len, size: [size, size], size_end: [size * 0.35, size * 0.35], bend: -7, overlap: 0.5 })
	return tip
}
kit.sides((m) => {
	const t = branch(`quartz_shoulder_${m}`, [m * 12.5, 124, 0], 34, -m * 115, 4, 5.6, 4.2)
	s.ray(B.body, `quartz_twig_${m}`, quartz, { at: [m * 16, 131, 3], pitch: 10, yaw: -m * 60, count: 3, len: 3.6, size: [2.2, 2.2], size_end: [0.6, 0.6], overlap: 0.5 })
	branch(`quartz_hump_${m}`, [m * 5, 134, 6], -24, -m * 25, 4, 5.8, 4.0)
	s.ray(B.body, `quartz_spur_${m}`, quartz, { at: [m * 8, 133, 12], pitch: -8, yaw: -m * 80, count: 3, len: 3.4, size: [2.0, 2.0], size_end: [0.6, 0.6], overlap: 0.5 })
})
branch('quartz_back', [0, 124, 15], -58, 0, 4, 5.6, 4.0)
s.ray(B.body, 'quartz_back_twig', quartz, { at: [0, 128, 21], pitch: -15, yaw: 20, count: 3, len: 3.4, size: [2.0, 2.0], size_end: [0.6, 0.6], overlap: 0.5 })

// ---------------------------------------------------------------------------------------------- mask
const H = B.head
// a broad, flat face plate
s.taper(H, 'face', maskWhite, { a: [0, 128, -19.6], b: [0, 141.5, -19.4], ra: [24, 7.2], rb: [26, 7.2], steps: 3, bevel: 2.0 })
// heavy brow, straight across, with a notch in the middle
kit.sides((m) => {
	s.round(H, `brow_${m}`, [m * 0.9, 136.6, -24.6], [m * 11.2, 139.4, -21], maskWhite, { bevel: 0.8, rot: [0, 0, m * 6], pivot: [m * 6, 138, -22] })
	// slanted slit eyes, sunk under the brow
	s.box(H, `eye_${m}`, [m * 2.4, 134.4, -23.55], [m * 8.4, 135.6, -22.6], slit, { rot: [0, 0, m * 12], pivot: [m * 5.4, 135, -23], hide: ['back'] })
	s.box(H, `socket_${m}`, [m * 1.8, 133.4, -23.35], [m * 9.2, 136.4, -22.6], dark, { rot: [0, 0, m * 12], pivot: [m * 5.4, 135, -23], hide: ['back'] })
	// flat cheek planes beside the nose
	s.round(H, `cheek_${m}`, [m * 3.2, 128.6, -24.1], [m * 10.6, 132.6, -21], maskWhite, { bevel: 0.7, rot: [0, m * -10, 0], pivot: [m * 7, 130.6, -22.5] })
})
// short nose, broken off
s.ray(H, 'nose', maskWhite, { at: [0, 133.6, -23.2], pitch: 100, yaw: 0, count: 2, len: 3.4, size: [4.4, 4.6], size_end: [3.6, 3.8], overlap: 0.5 })
s.box(H, 'nose_break', [-1.8, 131.3, -29.6], [0.6, 132.6, -28.2], maskWhite, { rot: [0, 0, 18], pivot: [0, 132, -29] })
// upper teeth
s.box(H, 'mouth', [-8.6, 127.0, -23.1], [8.6, 128.4, -18], dark)
for (let i = 0; i < 9; i++) {
	const x = -7.6 + i * 1.9, l = i % 2 ? 1.0 : 1.5
	s.box(H, `tooth_up_${i}`, [x - 0.6, 128.3 - l, -23.45], [x + 0.6, 128.4, -22.8], teeth)
}
// the downturned, cracked jaw, hinged behind the mouth, with tusks rising from its corners
const J = B.jaw
s.taper(J, 'jaw', maskWhite, { a: [0, 127.2, -19.3], b: [0, 121.0, -19.8], ra: [19.5, 7.0], rb: [13.5, 6.6], steps: 3, bevel: 1.6 })
s.round(J, 'chin', [-5.5, 119.4, -23.4], [5.5, 121.6, -17], maskWhite, { bevel: 0.7 })
s.box(J, 'chip', [2.5, 119.0, -23.0], [5.2, 120.2, -19.5], dark)
for (let i = 0; i < 8; i++) {
	const x = -6.6 + i * 1.9, l = i % 2 ? 0.9 : 1.3
	s.box(J, `tooth_low_${i}`, [x - 0.55, 127.1, -23.2], [x + 0.55, 127.1 + l, -22.6], teeth)
}
kit.sides((m) => {
	s.round(J, `corner_${m}`, [m * 7.6, 122.4, -23.2], [m * 10.8, 127.2, -17.5], maskWhite, { bevel: 0.7 })
	s.ray(J, `tusk_${m}`, teeth, { at: [m * 10.4, 125.0, -24.9], pitch: 10, yaw: -m * 90, count: 5, len: 3.0, size: [2.8, 2.8], size_end: [0.7, 0.7], bend: -3, overlap: 0.5 })
})

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish()
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
