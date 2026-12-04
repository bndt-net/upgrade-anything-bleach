// Gillian (Menos Grande), remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\gillian.js
//
// Design/HollowRoster.md: "Towering biped (about 12 blocks). Black cloak body, white mask with long pointed nose,
// white spike collar, white hands and feet. Red Cero." Hitbox 4.0 x 10.0.
// A bell of black cloak made of slanted panels that stand out as folds, closing into narrow sloping shoulders; a
// ring of white spikes round the neck; a black hood with a white mask on its front: round hollow eyes under a
// brow ridge, cheek planes, a long beak of a nose pointing forward and a little down, a jagged slit of a mouth on a
// separate jaw. Long thin arms hang beside the cloak and end in big white hands; only the pointed white feet show
// under the hem. Bones and pivots are those of the mod's current model (body, cloak_1, cloak_2, head, jaw, cero,
// arm_*(_lower), leg_*(_lower)), so its animations fit.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const lib = require(path.resolve('BlockbenchRemake/scripts/lib_menos.js'))(kit)

kit.start('gillian', { px: 1 })

const rx = (y) => 14 + 20 * Math.pow(1 - y / 126, 1.6)
const g = lib.buildGillian({
	cloak: '#1b1920',
	rx, rz: (y) => rx(y) * 0.86,
	arm: { pivot: [13, 123, 0], shoulder: [15, 121.5, 0], elbow: [20, 94, -2], lowerPivot: [19, 94, -1.5], wrist: [24, 58, -7], hand: 1.55 },
	head: [0, 132, 0], jaw: [0, 138.5, -5], cero: [0, 137.5, -18],
	hood: { c: [0, 146.5, 1.5], r: [11, 13.4, 11] },
	collar: { y: 129.5, r: 11, n: 18, len: 4.2, count: 3, pitch: 58, w: 2.6 },
	tongue: { at: [0, 138.4, -10.6] },
})
const { s, B } = g
const { white } = g.paints
const dark = lib.flat('#0a080c')
const teeth = lib.boneWhite('#f6f3ea', { rim: 0 })
const eye = kit.surface((p) => {
	if (p.face != 'front') return '#07050a'
	const d = Math.hypot(p.x - Math.sign(p.x) * 4.6, p.y - 146.2)
	return d < 0.6 ? { c: '#ff6a50', glow: true } : '#07050a'
}, { noise: 0, rim: 0 })

// ---------------------------------------------------------------------------------------------- mask
const H = B.head
s.taper(H, 'face', white, { a: [0, 139, -7.25], b: [0, 156.5, -7.25], ra: [14.5, 7.5], rb: [19, 7.5], steps: 4, bevel: 2.2, curve: 1.2 })
s.round(H, 'forehead', [-7.5, 150.5, -11.8], [7.5, 157.5, -6], white, { bevel: [2.2, 2.4, 1.6] })
kit.sides((m) => {
	// brow ridges sloping up to the temples, eyes sunk below them, cheek planes under the eyes
	s.round(H, `brow_${m}`, [m * 1.2, 148.6, -13.2], [m * 8.4, 150.6, -9.5], white, { bevel: 0.7, rot: [0, 0, -m * 9], pivot: [m * 4.8, 149.6, -11] })
	s.round(H, `eye_${m}`, [m * 2.3, 143.9, -11.6], [m * 6.9, 148.5, -10.7], eye, { bevel: 0.8, axes: 'xy' })
	s.round(H, `cheek_${m}`, [m * 2.6, 141.0, -12.2], [m * 8.6, 144.3, -8], white, { bevel: 0.9, rot: [0, m * -14, 0], pivot: [m * 5.6, 142.6, -10] })
})
// the long pointed nose, rising from a ridge between the eyes
s.round(H, 'bridge', [-1.8, 144.5, -13.0], [1.8, 150.0, -10], white, { bevel: 0.6 })
s.ray(H, 'nose', white, { at: [0, 146.0, -11.5], pitch: 97, yaw: 0, count: 7, len: 4.4, size: [4.2, 4.8], size_end: [0.8, 0.9], bend: 1.2, overlap: 0.6 })
// mouth: a dark slit with a jagged row of teeth above
s.box(H, 'mouth', [-6.8, 138.3, -10.9], [6.8, 139.6, -6], dark)
for (let i = 0; i < 8; i++) {
	const x = -6.1 + i * 1.74, l = i % 2 ? 1.2 : 1.6
	s.box(H, `tooth_up_${i}`, [x - 0.55, 139.4 - l, -11.25], [x + 0.55, 139.6, -10.6], teeth)
}
// jaw: the lower part of the mask, hinged behind the mouth
s.round(B.jaw, 'jaw', [-7.6, 132.6, -10.8], [7.6, 138.3, -3.8], white, { bevel: [2.2, 1.5, 1.6] })
s.round(B.jaw, 'chin', [-4, 131.6, -10.2], [4, 133.2, -5.5], white, { bevel: 0.6 })
for (let i = 0; i < 7; i++) {
	const x = -5.2 + i * 1.74, l = i % 2 ? 1.0 : 1.4
	s.box(B.jaw, `tooth_low_${i}`, [x - 0.5, 138.2, -10.75], [x + 0.5, 138.2 + l, -10.2], teeth)
}

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish()
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
