// Grand Fisher, remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\grand_fisher.js
//
// Bleach Wiki (BlockbenchRemake/references.md): like a giant hamster; red, bird-like hands and feet; a red
// tentacle hangs from the forehead like an anglerfish's lure, ending in a lure about human-sized and shaped like a
// young girl. Design/HollowRoster.md adds the brown fur, the round grinning mask and the hair tendrils. A round,
// hamster-shaped mass of shaggy brown fur: the core is covered in rows of tapered tufts that point outward and
// droop, longer locks hang as a fringe round the bottom, and a mane of tufts frames the mask. The mask is big,
// round and white, with narrow amber eyes under a heavy brow and a wide grin of flat, square teeth on a separate
// jaw. Thick furred arms end in red bird's hands with long thin fingers, red scaly bird's feet carry it, and
// four braided hair tendrils hang down its back. Bones and pivots are those of the mod's current model.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const lib = require(path.resolve('BlockbenchRemake/scripts/lib_tier1.js'))(kit)

kit.start('grand_fisher', { px: 1 })
const D = 180 / Math.PI

// ---------------------------------------------------------------------------------------------- materials
// fur: brown with lighter streaks running along each lock, darker toward the roots and the ground
const fur = kit.surface((p) => {
	const streak = kit.noise(p.x * 2.2, p.y * 0.4, p.z * 2.2, 1.4, 51)
	let c = kit.mix('#5a3d23', '#7d5a36', streak)
	if (streak > 0.72) c = kit.mix(c, '#9a7448', 0.6)
	if (p.j == 0 && p.face != 'up' && p.face != 'down') c = kit.scale(c, 0.78)
	return c
}, { noise: 0.06, rim: 0.05, shade: (p) => 0.78 + Math.min(0.24, p.y / 160) })
const fur_dark = kit.surface((p) => kit.mix('#3a2616', '#563a22', kit.noise(p.x, p.y, p.z, 2, 52)), { noise: 0.05, rim: 0.06, shade: (p) => 0.85 + Math.min(0.15, p.y / 200) })
const braid = kit.surface((p) => (((p.y + p.z) % 2 + 2) % 2) < 0.6 ? '#3a2616' : kit.mix('#6a4a2c', '#83603a', kit.noise(p.x, p.y, p.z, 1.5, 53)), { noise: 0.04, rim: 0.08 })
const mask = lib.bone({ base: '#efebdf', grime: '#b0a68f' })
const teeth = kit.surface((p) => p.face == 'front' && (p.i == 0 || p.i == p.w - 1) ? '#c9c2ae' : '#f7f4ea', { noise: 0.02, rim: 0.04 })
const claw = lib.claw('#d6cebb', '#3a3127')
// red, scaly bird's skin for the hands, feet and the lure tentacle
const scaly = lib.hide('#9c2a22', { dark: '#661711', light: '#bd4232', seed: 54, top: 40, low: 0.88,
	stripe: (p) => (((p.y + p.z * 0.3) % 1.2) + 1.2) % 1.2 < 0.25 ? { c: '#4e100c', t: 0.55 } : null })
const tentacle = lib.hide('#a82a24', { dark: '#6e1813', light: '#c8473a', seed: 55, top: 50, low: 0.95,
	stripe: (p) => (((p.y - p.z) % 1.8) + 1.8) % 1.8 < 0.35 ? { c: '#d9786a', t: 0.5 } : null })
const skin = kit.surface('#f0d4bf', { noise: 0.02, rim: 0.05 })
const girl_hair = kit.surface((p) => kit.mix('#1d1714', '#3a2d24', kit.noise(p.x * 2, p.y * 0.5, p.z * 2, 1, 56)), { noise: 0.04, rim: 0.06 })
const dress = kit.surface((p) => (((p.y % 2.2) + 2.2) % 2.2) < 0.25 ? '#c9c6d6' : '#ecebf3', { noise: 0.03, rim: 0.07 })
const shoes = kit.surface('#3a2a24', { noise: 0.03, rim: 0.05 })
const eye = (s) => lib.eye(s * 4.4, 31.7, '#ffb52a', { rx: 1.6, ry: 0.35 })

// a tuft that leaves the surface at `at`, pointing out along the normal n = [nx, ny, nz] and drooping
const tuft = function (bone, name, at, n, o = {}) {
	const droop = o.droop ?? 18, len = o.len || 2.6, size = o.size || 3.4, count = o.count || 2
	if (Math.abs(n[0]) > Math.abs(n[2])) {
		const s = Math.sign(n[0]), up = Math.atan2(Math.abs(n[0]), n[1]) * D
		kit.arc(bone, name, o.paint || fur, { at, plane: 'xy', angle: s * Math.min(178, up + 20), bend: s * droop, count, len, size: [size, size * 0.9], size_end: [size * 0.35, size * 0.35], overlap: 0.45 })
	} else {
		const s = Math.sign(n[2]) || 1, up = Math.atan2(Math.abs(n[2]), n[1]) * D
		kit.arc(bone, name, o.paint || fur, { at, plane: 'yz', angle: -s * Math.min(178, up + 20), bend: -s * droop, count, len, size: [size * 0.9, size], size_end: [size * 0.35, size * 0.35], overlap: 0.45 })
	}
}

// ---------------------------------------------------------------------------------------------- bones
const root = kit.bone('root', [0, 0, 0])
const body = kit.bone('body', [0, 9, 3], root)

// ---------------------------------------------------------------------------------------------- legs
kit.sides((s, side) => {
	const thigh = kit.bone(`leg_${side}`, [s * 8, 9, 4], root)
	kit.taper(thigh, 'thigh', fur_dark, { a: [s * 8, 11, 4], b: [s * 8.6, 4.6, 2.6], ra: [6.0, 6.0], rb: [4.4, 4.4], steps: 2, bevel: 1.0 })
	const shin = kit.bone(`leg_${side}_lower`, [s * 8.6, 5, 2.5], thigh)
	kit.taper(shin, 'shin', scaly, { a: [s * 8.6, 5.2, 2.5], b: [s * 8.8, 1.4, 1.6], ra: [3.2, 3.2], rb: [2.8, 2.8], steps: 2, bevel: 0.6 })
	kit.round(shin, 'ankle', [s * 8.8 - 2.0, 0, -0.6], [s * 8.8 + 2.0, 2.2, 3.0], scaly, { bevel: 0.6 })
	// three long toes forward and one back, bird-like
	for (const [t, yaw] of [[-1.5, -1], [0, 0], [1.5, 1]]) {
		kit.arc(shin, `toe_${t}`, scaly, { at: [s * 8.8 + t, 0.9, -0.2], plane: 'yz', angle: 92, count: 2, len: 2.2, size: [1.1, 1.1], size_end: [0.8, 0.8] })
		kit.arc(shin, `talon_${t}`, claw, { at: [s * 8.8 + t, 0.9, -3.9], plane: 'yz', angle: 100, bend: 35, count: 2, len: 1.1, size: [0.9, 0.9], size_end: [0.35, 0.35] })
	}
	kit.arc(shin, 'hind_toe', claw, { at: [s * 8.8, 0.9, 2.8], plane: 'yz', angle: -95, bend: -30, count: 2, len: 1.2, size: [1.0, 1.0], size_end: [0.4, 0.4] })
})

// ---------------------------------------------------------------------------------------------- body
const C = [0, 22.5, 3.5], R = [17.0, 13.5, 13.5]
kit.ball(body, 'core', C, R, fur_dark, { slices: 7, flat: 0.14 })
// rows of tufts all over the core; none behind the mask
const ROWS = [[0.86, 0.6, 6], [0.6, 0.85, 11], [0.3, 1.0, 14], [0.0, 1.05, 15], [-0.32, 1.1, 14]]
ROWS.forEach(([lat, reach, count], r) => {
	for (let k = 0; k < count; k++) {
		const lon = (k + (r % 2) * 0.5) / count * Math.PI * 2
		const cl = Math.sqrt(1 - lat * lat)
		const n = [Math.sin(lon) * cl, lat, Math.cos(lon) * cl]
		const at = [C[0] + n[0] * R[0] * 0.93, C[1] + n[1] * R[1] * 0.93, C[2] + n[2] * R[2] * 0.93]
		if (n[2] < -0.45 && Math.abs(at[0]) < 11 && at[1] > 16) continue
		tuft(body, `tuft_${r}_${k}`, at, n, { size: 5.0 + (r == 0 ? -0.8 : 0), len: 2.8 + reach * 1.0, droop: 18 + r * 4 })
	}
})
// the fringe: long locks hanging straight down round the bottom
for (let k = 0; k < 14; k++) {
	const lon = (k + 0.25) / 14 * Math.PI * 2, x = Math.sin(lon) * R[0] * 0.8, z = C[2] + Math.cos(lon) * R[2] * 0.8
	const front = Math.cos(lon) < -0.6 && Math.abs(x) < 7
	kit.arc(body, `fringe_${k}`, fur, { at: [x, 13.5, z], plane: Math.abs(Math.sin(lon)) > 0.7 ? 'xy' : 'yz', angle: 180 + (kit.rand(k, 5, 5) - 0.5) * 12, count: 3, len: front ? 1.8 : 2.6, size: [4.4, 4.4], size_end: [1.2, 1.2], overlap: 0.3 })
}

// ---------------------------------------------------------------------------------------------- tendrils
// four braided hair tendrils down the back; each bone carries the stretch to the next one
const TENDRILS = {
	a: [[-5.5, 38, 9], [-5.775, 35.5, 16], [-6.05, 31, 20.5], [-6.16, 25.5, 22.6], [-6.05, 19.5, 23.2], [-5.9, 13.0, 22.6]],
	b: [[5.5, 38, 9], [5.775, 35.5, 16], [6.05, 31, 20.5], [6.16, 25.5, 22.6], [6.05, 19.5, 23.2], [5.9, 13.0, 22.6]],
	c: [[-11, 33, 12], [-11.55, 30.5, 16], [-12.1, 26, 20.5], [-12.32, 20.5, 22.6], [-12.1, 14.5, 23.2], [-11.9, 8.5, 22.4]],
	d: [[11, 33, 12], [11.55, 30.5, 16], [12.1, 26, 20.5], [12.32, 20.5, 22.6], [12.1, 14.5, 23.2], [11.9, 8.5, 22.4]],
}
for (const [letter, P] of Object.entries(TENDRILS)) {
	let parent = body
	for (let k = 0; k < 5; k++) {
		const a = P[k], b = P[k + 1], bone = kit.bone(`tendril_${letter}_${k + 1}`, a, parent)
		parent = bone
		const dy = b[1] - a[1], dz = b[2] - a[2], L = Math.hypot(dy, dz)
		const w0 = 3.4 - k * 0.5, w1 = 3.4 - (k + 1) * 0.5
		kit.arc(bone, 'braid', braid, { at: [a[0], a[1], a[2]], plane: 'yz', angle: Math.atan2(-dz, dy) * D, count: 2, len: L / 2 + 0.5, size: [w0, w0], size_end: [w1 + 0.2, w1 + 0.2], overlap: 0.25 })
		if (k == 4) kit.arc(bone, 'tip', fur, { at: [b[0], b[1] + 0.4, b[2]], plane: 'yz', angle: 180, count: 2, len: 1.3, size: [1.6, 1.6], size_end: [0.5, 0.5] })
	}
}

// ---------------------------------------------------------------------------------------------- arms
kit.sides((s, side) => {
	const upper = kit.bone(`arm_${side}`, [s * 14, 25, -5], body)
	kit.taper(upper, 'upper', fur_dark, { a: [s * 14.6, 25.5, -5], b: [s * 18.4, 14.4, -8.8], ra: [8.0, 8.0], rb: [6.6, 6.6], steps: 2, bevel: 1.6, curve: 0.8 })
	for (let i = 0; i < 3; i++) tuft(upper, `shag_${i}`, [s * (18.2 - i * 0.5), 24 - i * 3.2, -5.6 - i * 1.1], [s, -0.2, 0.1], { size: 4.0, len: 2.4, droop: 22 })
	const lower = kit.bone(`arm_${side}_lower`, [s * 18.5, 14, -9], upper)
	kit.taper(lower, 'forearm', fur_dark, { a: [s * 18.5, 14.6, -9], b: [s * 19.4, 6.4, -12.6], ra: [6.6, 6.6], rb: [5.6, 5.6], steps: 2, bevel: 1.3, curve: 0.6 })
	// a cuff of fur at the wrist
	for (let i = 0; i < 4; i++) {
		const a = (i + 0.5) / 4 * Math.PI * 2
		kit.arc(lower, `cuff_${i}`, fur, { at: [s * 19.4 + Math.sin(a) * 2.8, 8.6, -12.4 + Math.cos(a) * 2.8], plane: Math.abs(Math.sin(a)) > 0.7 ? 'xy' : 'yz', angle: 180, count: 2, len: 1.8, size: [3.0, 3.0], size_end: [0.9, 0.9] })
	}
	// a red bird's hand: a narrow scaly palm and four long thin jointed fingers ending in hooked claws
	kit.round(lower, 'hand', [s * 19.4 - 2.2, 4.4, -14.4], [s * 19.4 + 2.2, 7.4, -10.8], scaly, { bevel: 0.7 })
	for (const t of [-1.8, -0.6, 0.6, 1.8]) {
		const end = kit.arc(lower, `finger_${t}`, scaly, { at: [s * 19.4 + t, 5.4, -13.8], plane: 'yz', angle: 125, bend: 14, count: 3, len: 1.7, size: [0.85, 0.85], size_end: [0.65, 0.65] })
		kit.arc(lower, `claw_${t}`, claw, { at: end.at, plane: 'yz', angle: end.angle, bend: 28, count: 2, len: 0.9, size: [0.6, 0.6], size_end: [0.22, 0.22] })
	}
	kit.arc(lower, 'thumb', scaly, { at: [s * (19.4 - 2.2), 6.4, -12.4], plane: 'xy', angle: s * -150, bend: s * -15, count: 2, len: 1.5, size: [0.8, 0.8], size_end: [0.5, 0.5] })
})

// ---------------------------------------------------------------------------------------------- mask
const head = kit.bone('head', [0, 26, -6], body)
kit.ball(head, 'mask', [0, 30.6, -12.8], [10.2, 7.0, 4.2], mask, { slices: 4, flat: 0.18, axis: 'z' })
kit.ball(head, 'dome', [0, 31.4, -16.9], [7.4, 5.2, 0.6], mask, { slices: 1, flat: 0.3, axis: 'z' })
kit.ball(head, 'forehead', [0, 36.2, -12.2], [5.4, 1.8, 3.0], mask, { slices: 3, flat: 0.35, axis: 'z' })
kit.sides((s) => {
	// a heavy brow over narrow eyes that turn up at the outer ends
	kit.box(head, `brow_${s}`, [s * 1.0, 33.1, -18.0], [s * 7.6, 34.4, -16.6], mask, { rot: [0, 0, s * -10], pivot: [s * 4.3, 33.7, -17.3] })
	kit.box(head, `eye_${s}`, [s * 2.4, 31.2, -17.75], [s * 6.4, 32.2, -17.3], eye(s), { rot: [0, 0, s * -12], pivot: [s * 4.4, 31.7, -17.5], hide: ['back'] })
	kit.ball(head, `cheek_${s}`, [s * 7.0, 26.6, -15.4], [2.6, 2.2, 1.8], mask, { slices: 3, flat: 0.35, axis: 'z' })
})
kit.box(head, 'nose_l', [0.5, 28.6, -17.8], [1.5, 29.6, -17.3], lib.dark, { hide: ['back'] })
kit.box(head, 'nose_r', [-1.5, 28.6, -17.8], [-0.5, 29.6, -17.3], lib.dark, { hide: ['back'] })
// the grin: wide, dark, turned up at the corners, full of flat square teeth
kit.box(head, 'mouth', [-7.0, 20.2, -15.7], [7.0, 24.6, -11.0], lib.mouth)
kit.sides((s) => kit.box(head, `mouth_corner_${s}`, [s * 6.6, 22.4, -15.5], [s * 8.4, 24.2, -11.4], lib.mouth, { rot: [0, 0, s * 28], pivot: [s * 6.6, 23.3, -13] }))
for (let i = 0; i < 9; i++) {
	const x = -6.4 + i * 1.6, drop = Math.abs(x) > 5 ? 0.5 : 0
	kit.box(head, `tooth_up_${i}`, [x - 0.7, 22.2 + drop, -16.9 + Math.abs(x) * 0.08], [x + 0.7, 24.6, -15.9 + Math.abs(x) * 0.08], teeth)
}
// mane: tufts all round the mask
for (let k = 0; k < 14; k++) {
	const a = (k + 0.5) / 14 * Math.PI * 2, x = Math.sin(a) * 10.6, y = 29.4 + Math.cos(a) * 7.6
	if (y < 22) continue
	kit.arc(head, `mane_${k}`, fur, { at: [x, y, -10.2], plane: 'xy', angle: a * D + Math.sign(x || 1) * 18, bend: Math.sign(x || 1) * 14, count: 2, len: 2.6, size: [3.2, 3.2], size_end: [1.0, 1.0], overlap: 0.45 })
}
const jaw = kit.bone('jaw', [0, 24.8, -9], head)
kit.ball(jaw, 'jaw', [0, 18.6, -12.4], [8.2, 2.2, 3.9], mask, { slices: 3, flat: 0.25, axis: 'z' })
kit.ball(jaw, 'chin', [0, 16.8, -12.8], [5.2, 1.0, 3.0], mask, { slices: 2, flat: 0.35, axis: 'z' })
for (let i = 0; i < 8; i++) {
	const x = -5.6 + i * 1.6
	kit.box(jaw, `tooth_low_${i}`, [x - 0.7, 20.4, -16.2 + Math.abs(x) * 0.08], [x + 0.7, 22.1, -15.3 + Math.abs(x) * 0.08], teeth)
}
kit.locator('cero_origin', jaw, [0, 22.4, -19])
kit.bone('cero', [0, 23.5, -19.5], jaw)

// ---------------------------------------------------------------------------------------------- lure
// a red tentacle from the forehead, arching forward; the girl-shaped lure hangs from its end
const LURE = [[0, 38.5, -11], [0, 44, -12.5], [0, 47, -17], [0, 46, -22.5]]
let stalk = head
for (let k = 0; k < 3; k++) {
	const a = LURE[k], b = LURE[k + 1]
	stalk = kit.bone(`lure_${k + 1}`, a, stalk)
	const dy = b[1] - a[1], dz = b[2] - a[2], L = Math.hypot(dy, dz)
	kit.arc(stalk, 'stalk', tentacle, { at: [0, a[1] - (k == 0 ? 2.4 : 0), a[2]], plane: 'yz', angle: Math.atan2(-dz, dy) * D, count: 2, len: (L + (k == 0 ? 2.4 : 0)) / 2 + 0.4, size: [1.6 - k * 0.3, 1.6 - k * 0.3], size_end: [1.3 - k * 0.3, 1.3 - k * 0.3] })
}
const decoy = kit.bone('lure_4', LURE[3], stalk)
// the tentacle's end comes down into the back of the lure's head
kit.arc(decoy, 'stalk_end', tentacle, { at: [0, 46.4, -22.5], plane: 'yz', angle: 160, count: 2, len: 1.6, size: [0.9, 0.9], size_end: [0.7, 0.7] })
// the lure: a young girl about as tall as a person's chest, hanging limp, in a pale dress
kit.ball(decoy, 'girl_head', [0, 41.4, -24.0], [1.7, 1.9, 1.7], skin, { slices: 3, flat: 0.4 })
kit.sides((s) => kit.box(decoy, `girl_eye_${s}`, [s * 0.4, 41.2, -25.85], [s * 1.0, 41.7, -25.55], lib.dark, { hide: ['back'] }))
kit.box(decoy, 'girl_hair_back', [-1.95, 37.6, -23.6], [1.95, 43.6, -22.0], girl_hair)
kit.box(decoy, 'girl_fringe', [-1.95, 42.5, -25.95], [1.95, 43.6, -23.6], girl_hair)
kit.sides((s) => kit.box(decoy, `girl_lock_${s}`, [s * 1.6, 38.4, -25.2], [s * 2.15, 42.6, -23.6], girl_hair))
kit.box(decoy, 'girl_neck', [-0.5, 38.9, -24.5], [0.5, 39.8, -23.5], skin)
kit.taper(decoy, 'girl_dress', dress, { a: [0, 39.2, -24.0], b: [0, 31.0, -24.0], ra: [3.0, 2.0], rb: [4.4, 3.0], steps: 4 })
kit.sides((s) => {
	kit.box(decoy, `girl_arm_${s}`, [s * 1.4, 33.4, -24.45], [s * 2.3, 38.9, -23.55], skin, { rot: [0, 0, s * 8], pivot: [s * 1.6, 38.7, -24] })
	kit.box(decoy, `girl_leg_${s}`, [s * 0.25, 28.4, -24.45], [s * 1.15, 31.2, -23.55], skin)
	kit.box(decoy, `girl_shoe_${s}`, [s * 0.2, 27.6, -24.9], [s * 1.2, 28.4, -23.5], shoes)
})

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish()
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
