// Hexapodus, remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\hexapodus.js
//
// Bleach Wiki (BlockbenchRemake/references.md): a large six-legged insect; grey-green skin, orange joints and
// orange spots on the back; a plain white mask with a human-like face, framed by two tufts of brown hair, with a
// purple forelock falling over the top of the mask. (Design/HollowRoster.md has a dark purple-brown body and a
// round grinning mask; the remake follows the wiki.) A low insect body: a small thorax and a segmented abdomen
// tilted up behind, ending in a blunt point, with the Hollow hole on top; six long jointed legs whose knees rise
// above the back and whose tips stab the ground well out to the sides. Bones and pivots are those of the mod's
// current model; every leg segment carries its shape on an extra, turned bone (leg_*_aim), so the shape can
// point anywhere while the animated bones keep their names and pivots.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const lib = require(path.resolve('BlockbenchRemake/scripts/lib_tier1.js'))(kit)

kit.start('hexapodus', { px: 2 })
const D = 180 / Math.PI

// ---------------------------------------------------------------------------------------------- materials
// grey-green skin; the back carries rows of orange spots, the abdomen is ringed in segments
const spots = (p) => {
	if (p.face != 'up' || p.y < 14) return null
	const n = kit.noise(p.x, 0, p.z, 1.3, 27)
	return n > 0.62 ? { c: '#e5801f', t: 1 } : n > 0.57 ? { c: '#a2601f', t: 0.7 } : null
}
const chitin = lib.hide('#6f7a66', { dark: '#454e40', light: '#8c977f', seed: 21, top: 22, low: 0.78, blob: 2.6, stripe: spots })
const segments = lib.hide('#6f7a66', {
	dark: '#454e40', light: '#8c977f', seed: 24, top: 22, low: 0.78, blob: 2.6,
	stripe: (p) => { const u = ((p.z - 0.4) % 2.4 + 2.4) % 2.4; return u < 0.35 ? { c: '#2f362b', t: 0.75 } : spots(p) },
})
const leg_paint = lib.hide('#5f6a58', { dark: '#3c4437', light: '#7a8670', seed: 22, top: 22, low: 0.8 })
const joint = lib.hide('#d8782a', { dark: '#a9551a', light: '#f09a45', seed: 23, top: 22, low: 0.9 })
const mask = lib.bone({ base: '#f1eee6', grime: '#c4bcaa' })
const teeth = lib.teeth
const claw = lib.claw('#4a5244', '#1f231c')
const hair = kit.surface((p) => kit.mix('#5a3b22', '#7c5634', kit.noise(p.x * 2, p.y, p.z * 2, 1.2, 25)), { noise: 0.06, rim: 0.08 })
const forelock = kit.surface((p) => kit.mix('#4c2a6e', '#7444a0', kit.noise(p.x * 2, p.y, p.z, 1.2, 26)), { noise: 0.05, rim: 0.08 })
// almond eyes: a dark opening with a small red light in it
const eye = (s) => lib.eye(s * 2.1, 15.9, '#ff3a2a', { rx: 0.5, ry: 0.32 })

// ---------------------------------------------------------------------------------------------- bones
const root = kit.bone('root', [0, 0, 0])
const body = kit.bone('body', [0, 12, 0], root)

// ---------------------------------------------------------------------------------------------- thorax
kit.ball(body, 'thorax', [0, 12.2, 0.2], [5.0, 3.6, 4.8], chitin, { slices: 4, flat: 0.3 })
kit.ball(body, 'collar', [0, 13.0, -3.4], [5.2, 3.6, 1.8], chitin, { slices: 3, flat: 0.35, axis: 'z' })
// three plates down the back of the thorax
for (let i = 0; i < 3; i++) kit.round(body, `plate_${i}`, [-2.6 + i * 0.3, 15.3 - i * 0.2, -2.8 + i * 2.0], [2.6 - i * 0.3, 16.1 - i * 0.2, -0.8 + i * 2.0], chitin, { bevel: 0.35 })
// sockets the legs come out of
kit.sides((s) => { for (const z of [-3.6, 0.4, 4.2]) kit.ball(body, `hip_${s}_${z}`, [s * 4.4, 12.8, z], [1.6, 1.5, 1.6], joint, { slices: 3 }) })

// ---------------------------------------------------------------------------------------------- abdomen
const abdomen = kit.bone('abdomen', [0, 13, 5], body)
const shell = kit.bone('abdomen_shell', [0, 15, 11], abdomen, [-20, 0, 0])
kit.ball(shell, 'abdomen', [0, 15, 11], [6.8, 5.4, 7.4], segments, { slices: 6, flat: 0.25 })
kit.ball(shell, 'waist', [0, 14.0, 4.6], [3.4, 2.8, 2.0], leg_paint, { slices: 3, axis: 'z' })
// the Hollow hole on top, with a pale rim
kit.box(shell, 'hole', [-1.7, 20.15, 9.2], [1.7, 20.85, 12.6], lib.dark)
for (const [n, lo, hi] of [['rim_front', [-2.2, 20.1, 8.7], [2.2, 21.0, 9.2]], ['rim_back', [-2.2, 20.1, 12.6], [2.2, 21.0, 13.1]],
	['rim_left', [1.7, 20.1, 9.2], [2.2, 21.0, 12.6]], ['rim_right', [-2.2, 20.1, 9.2], [-1.7, 21.0, 12.6]]]) kit.box(shell, n, lo, hi, joint)
// the abdomen narrows to a blunt insect's point
kit.taper(shell, 'abdomen_tip', segments, { axis: 'z', a: [0, 14.6, 17.6], b: [0, 14.2, 20.6], ra: [6.0, 5.0], rb: [2.0, 1.8], steps: 3, bevel: 0.6 })

// ---------------------------------------------------------------------------------------------- legs
// hip, knee and foot of every leg; hip and knee are the current model's pivots
const LEGS = [
	{ n: 1, hip: [4.2, 12.6, -3.6], knee: [10.2622, 19.8, -7.1], foot: [14.0, 0, -12.5] },
	{ n: 2, hip: [4.2, 12.6, 0.4], knee: [11.2, 20.4, 0.4], foot: [16.0, 0, 0.6] },
	{ n: 3, hip: [4.2, 12.6, 4.2], knee: [10.1363, 19.76, 7.9094], foot: [14.0, 0, 13.0] },
]
// a straight segment from a to b, built along a turned bone so it can point anywhere
const segment = function (parent, name, s, a, b, o) {
	const dx = (b[0] - a[0]) * s, dy = b[1] - a[1], dz = b[2] - a[2]
	const h = Math.hypot(dx, dz), L = Math.hypot(h, dy)
	const aim = kit.bone(`${name}_aim`, a, parent, [0, s * Math.atan2(-dz, dx) * D, 0])
	const n = o.count, len = (L + (n - 1) * 0.3 * Math.min(...o.size_end)) / n
	kit.arc(aim, name, o.paint, { at: a, plane: 'xy', angle: Math.atan2(s * h, dy) * D, count: n, len, size: o.size, size_end: o.size_end, overlap: 0.3 })
	return aim
}
kit.sides((s, side) => {
	for (const L of LEGS) {
		const at = (v) => [s * v[0], v[1], v[2]]
		const upper = kit.bone(`leg_${side}_${L.n}`, at(L.hip), body)
		segment(upper, `leg_${side}_${L.n}`, s, at([L.hip[0] + 0.6, L.hip[1], L.hip[2]]), at(L.knee), { paint: leg_paint, count: 3, size: [1.8, 1.8], size_end: [1.3, 1.3] })
		const lower = kit.bone(`leg_${side}_${L.n}_lower`, at(L.knee), upper)
		kit.ball(lower, 'knee', at(L.knee), [1.1, 1.0, 1.1], joint, { slices: 3, flat: 0.45 })
		// the knee spur points up and out
		kit.arc(lower, 'spur', claw, { at: at([L.knee[0], L.knee[1] + 0.8, L.knee[2]]), plane: 'xy', angle: s * 30, count: 2, len: 0.9, size: [0.5, 0.5], size_end: [0.2, 0.2] })
		const ankle = [L.knee[0] + (L.foot[0] - L.knee[0]) * 0.82, L.knee[1] + (L.foot[1] - L.knee[1]) * 0.82, L.knee[2] + (L.foot[2] - L.knee[2]) * 0.82]
		segment(lower, `leg_${side}_${L.n}_shin`, s, at(L.knee), at(ankle), { paint: leg_paint, count: 4, size: [1.3, 1.3], size_end: [0.85, 0.85] })
		kit.ball(lower, 'ankle', at(ankle), [0.65, 0.65, 0.65], joint, { slices: 3 })
		segment(lower, `leg_${side}_${L.n}_tip`, s, at(ankle), at(L.foot), { paint: claw, count: 2, size: [0.8, 0.8], size_end: [0.3, 0.3] })
	}
})

// ---------------------------------------------------------------------------------------------- mask
const head = kit.bone('head', [0, 12.5, -3.5], body)
// an oval mask, taller than wide: a human face
kit.ball(head, 'mask', [0, 15.7, -6.6], [5.2, 4.6, 2.8], mask, { slices: 3, flat: 0.2, axis: 'z' })
kit.box(head, 'brow', [-3.8, 16.9, -9.75], [3.8, 17.5, -9.0], mask)
kit.sides((s) => {
	kit.box(head, `eye_${s}`, [s * 1.0, 15.45, -9.7], [s * 3.2, 16.35, -9.3], eye(s), { rot: [0, 0, s * 6], pivot: [s * 2.1, 15.9, -9.5], hide: ['back'] })
	kit.box(head, `cheekbone_${s}`, [s * 2.2, 13.4, -9.65], [s * 4.2, 14.6, -8.8], mask, { rot: [0, s * -14, 0], pivot: [s * 3.2, 14.0, -9.2] })
})
// a straight nose with two nostrils, and a closed human mouth over a row of small even teeth
kit.box(head, 'nose', [-0.5, 12.6, -10.1], [0.5, 16.2, -9.1], mask, { rot: [8, 0, 0], pivot: [0, 14.4, -9.6] })
kit.box(head, 'nose_tip', [-0.9, 12.4, -10.3], [0.9, 13.2, -9.2], mask)
kit.sides((s) => kit.box(head, `nostril_${s}`, [s * 0.25, 12.3, -10.15], [s * 0.7, 12.5, -9.6], lib.dark))
kit.box(head, 'mouth', [-2.3, 10.5, -9.0], [2.3, 11.35, -5.4], lib.mouth)
for (let i = 0; i < 6; i++) {
	const x = -1.75 + i * 0.7
	kit.box(head, `tooth_up_${i}`, [x - 0.3, 10.85, -9.2], [x + 0.3, 11.35, -8.9], teeth)
}
// hair: a tuft of brown locks on each side of the mask, and a purple forelock falling over its top
kit.sides((s) => {
	for (let k = 0; k < 4; k++) {
		kit.arc(head, `hair_${s}_${k}`, hair, { at: [s * 5.0, 18.2 - k * 1.3, -7.6 + k * 0.9], plane: 'xy', angle: s * (150 + k * 6), bend: s * (8 - k * 3), count: 3, len: 1.7 + (k == 1 ? 0.5 : 0), size: [1.6, 1.6], size_end: [0.5, 0.5], overlap: 0.35 })
	}
})
for (let k = 0; k < 7; k++) {
	const x = -2.7 + k * 0.9
	kit.arc(head, `forelock_${k}`, forelock, { at: [x, 19.8, -6.0 + Math.abs(x) * 0.25], plane: 'yz', angle: 80 + Math.abs(x) * 4, bend: 30, count: 6, len: 1.5 - Math.abs(x) * 0.15, size: [1.5, 1.2], size_end: [0.5, 0.45], overlap: 0.35 })
}
const jaw = kit.bone('jaw', [0, 11.6, -4], head)
// the chin: narrower than the face, rounded, with a lower lip
kit.ball(jaw, 'jaw', [0, 8.9, -6.6], [4.0, 1.7, 2.6], mask, { slices: 3, flat: 0.3, axis: 'z' })
kit.box(jaw, 'lip', [-2.0, 10.1, -9.6], [2.0, 10.6, -8.6], mask)
for (let i = 0; i < 5; i++) {
	const x = -1.4 + i * 0.7
	kit.box(jaw, `tooth_low_${i}`, [x - 0.3, 10.55, -9.15], [x + 0.3, 10.85, -8.8], teeth)
}
kit.locator('cero_origin', jaw, [0, 10.4, -10])
kit.bone('cero', [0, 12, -10], jaw)

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish()
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
