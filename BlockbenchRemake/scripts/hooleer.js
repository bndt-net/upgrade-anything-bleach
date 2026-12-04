// Hooleer, remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\hooleer.js
//
// Design/HollowRoster.md: "Colossal blob. Black mass, one huge eye, small mask above. Breath attack, spawns
// Gillians." Hitbox 8.0 x 9.0.
// A pear-shaped mountain of black tar: four rolls of flesh, each sagging over the one below (rings of slanted
// panels, so the outline is smooth), the lowest spreading on the ground as a skirt of drooping lobes, wet drips
// hanging from every overhang. The front is one enormous bloodshot eye with a glowing orange iris and a black slit
// pupil, sunk in a socket under a heavy upper lid and a brow fold, bags below; under it a wide mouth with thick
// lips, red gums, a ragged row of teeth above and below, a dark throat and a tongue on a hinged jaw. A small white
// skull mask with two curling horns sits on the crown, far too small for the body. Two long boneless arms sag from
// the flanks in three segments to limp hands whose thin fingers drag on the ground. A Hollow hole in the left
// flank. Bones and pivots are those of the current model.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const lib = require(path.resolve('BlockbenchRemake/scripts/lib_menos.js'))(kit)

kit.start('hooleer', { px: 1 })
const D = Math.PI / 180

// ---------------------------------------------------------------------------------------------- materials
const tar = kit.surface((p) => {
	if (p.face == 'back') return '#07060a'
	let c = kit.mix('#110f15', '#1e1b25', kit.noise(p.x * 0.6, p.y * 0.15, p.z * 0.6, 4, 2))
	// a wet sheen on the upper part of every panel, and glossy specks
	if (p.face == 'front' && p.j < p.h * 0.28) c = kit.mix(c, '#3a3646', 0.55 * (1 - p.j / (p.h * 0.28)))
	if (kit.rand(Math.round(p.x * 2), Math.round(p.y * 2), Math.round(p.z * 2), 41) > 0.994) c = '#34303f'
	return c
}, { noise: 0.04, rim: 0.05, light: { up: 1.15, down: 0.65 } })
const tarSolid = kit.surface((p) => kit.mix('#121016', '#221f2a', kit.noise(p.x, p.y * 0.3, p.z, 3, 6)), { noise: 0.05, rim: 0.12 })
const drip = kit.surface((p) => p.j > p.h * 0.6 ? '#3b3747' : '#17141c', { noise: 0.03, rim: 0 })
const flesh = kit.surface((p) => kit.mix('#2b0b11', '#4a1219', kit.noise(p.x, p.y, p.z, 3, 8)), { noise: 0.05, rim: 0.08 })
const gum = kit.surface((p) => kit.mix('#8a1d28', '#b5404a', kit.noise(p.x, p.y, p.z, 2, 9)), { noise: 0.05, rim: 0.1 })
const tongue = kit.surface((p) => kit.mix('#9a3340', '#c25a63', kit.noise(p.x, p.y, p.z, 3, 10)), { noise: 0.04, rim: 0.12 })
const throat = lib.flat('#08040a')
const tooth = kit.surface((p) => kit.mix('#ddd5bd', '#b9ac8b', kit.noise(p.x, p.y, p.z, 1.5, 11) * (p.j / Math.max(1, p.h))), { noise: 0.04, rim: 0.06 })
const white = lib.boneWhite('#ece7da')
// a tiny Gillian mask: white with two hollow eyes and a slit mouth
const nailMask = kit.surface((p) => {
	if (p.face == 'front') {
		if (p.j == 1 && (p.i == 0 || p.i == p.w - 1)) return '#0b090c'
		if (p.j == p.h - 1 && p.i > 0 && p.i < p.w - 1) return '#3a3530'
	}
	return '#ece7da'
}, { noise: 0.02, rim: 0 })
const EYE_Y = 77.5, EYE_Z = -33
const eyeball = kit.surface((p) => {
	const dx = p.x, dy = p.y - EYE_Y, d = Math.hypot(dx, dy)
	if (p.face == 'front') {
		if (Math.abs(dx) < 1.8 * Math.sqrt(Math.max(0, 1 - (dy / 9.5) ** 2)) + 0.2 && Math.abs(dy) < 9.5) return '#050304'
		if (d < 10.5) return { c: kit.mix('#fff7a0', '#f2b400', d / 10.5), glow: true }
		if (d < 11.7) return '#6a4a06'
	}
	// bloodshot white: thin red veins where the noise crosses a level
	const v = kit.noise(p.x, p.y, p.z, 3.5, 13)
	if (Math.abs(v - 0.5) < 0.03 && d > 12.5) return '#9a6a0a'
	return kit.mix('#f4d84a', '#b98a10', Math.min(1, Math.max(0, (d - 11) / 9)))
}, { noise: 0.02, rim: 0 })

// ---------------------------------------------------------------------------------------------- bones
const root = kit.bone('root', [0, 0, 0])
const body = kit.bone('body', [0, 20, 0], root)
const skirt = kit.bone('skirt', [0, 0, 0], root)
const lobeL = kit.bone('lobe_left', [40, 64, -4], body)
const lobeR = kit.bone('lobe_right', [-40, 64, -4], body)
const eye = kit.bone('eye', [0, EYE_Y, EYE_Z], body)
const ball = kit.bone('eyeball', [0, EYE_Y, EYE_Z], eye)
const lidU = kit.bone('lid_upper', [0, EYE_Y, EYE_Z], eye)
const lidL = kit.bone('lid_lower', [0, EYE_Y, EYE_Z], eye)
const jaw = kit.bone('jaw', [0, 44, -22], body)
kit.locator('cero_origin', jaw, [0, 45, -54])
kit.bone('cero', [0, 45, -54], jaw)
const head = kit.bone('head', [0, 114, -12], body)

// ---------------------------------------------------------------------------------------------- the mass
// profile: half width at each height; four rolls, each tucked in under its own sagging bottom
const PROFILE = [[8, 62], [20, 65], [34, 59], [42, 50], [47, 58], [66, 46], [70, 42], [76, 49], [94, 37], [98, 33], [103, 37.5], [114, 32], [121, 21.5], [126, 11]]
const R = (y) => {
	for (let i = 0; i < PROFILE.length - 1; i++) {
		const [y0, r0] = PROFILE[i], [y1, r1] = PROFILE[i + 1]
		if (y <= y1) return r0 + (r1 - r0) * Math.max(0, (y - y0) / (y1 - y0))
	}
	return PROFILE[PROFILE.length - 1][1]
}
const DEPTH = 0.9, CZ = 3
const N = 14
// the face takes the front: no panels where the eye and the mouth are
const openAt = (y0, y1) => (y1 > 57 && y0 < 101 ? 33 : 0) || (y1 > 30 && y0 < 57 ? 40 : 0)
for (let i = 0; i < PROFILE.length - 1; i++) {
	const [y0, r0] = PROFILE[i], [y1, r1] = PROFILE[i + 1]
	const open = openAt(y0, y1)
	lib.band(body, `roll_${i}`, tar, {
		y0, y1, r0: [r0, r0 * DEPTH], r1: [r1, r1 * DEPTH], c0: [0, CZ], n: N, thick: 4, ext: 1.0, start: i % 2 ? 180 / N : 0,
		push: (k) => (k + i) % 3 == 0 ? 1.2 : 0, hide: ['back'],
		skip: open ? (k, a) => Math.min(a, 360 - a) < open : undefined,
	})
}
// the core, so nothing shows through
for (const [y0, y1] of [[6, 40], [40, 70], [70, 98], [98, 124]]) {
	const r = Math.min(R(y0), R(y1)) * 1.3
	kit.box(body, `core_${y0}`, [-r / 2, y0, CZ - r * DEPTH / 2], [r / 2, y1, CZ + r * DEPTH / 2], throat, { hide: ['up', 'down'] })
}
kit.ball(body, 'crown', [0, 124.5, CZ], [15, 4.5, 14], tarSolid, { slices: 3, flat: 0.45 })
// the skirt: drooping lobes spreading on the ground
lib.band(skirt, 'skirt', tar, { y0: 0, y1: 12, r0: [68, 68 * DEPTH], r1: [62, 62 * DEPTH], c0: [0, CZ], n: 14, thick: 4, ext: 0.5, push: (k) => k % 2 ? 2.4 : 0, cut: (k) => [0, kit.rand(k, 2, 3, 4) * 3], hide: ['back'] })
for (let k = 0; k < 7; k++) {
	const a = (k + 0.5) * 360 / 7 * D, r = 64
	const x = -Math.sin(a) * r, z = CZ - Math.cos(a) * r * DEPTH
	kit.round(skirt, `lobe_${k}`, [x - 9, 0, z - 7], [x + 9, 7 + kit.rand(k, 1, 1) * 3, z + 7], tarSolid, { bevel: [3, 2.5, 3], axes: 'xz', rot: [0, (k + 0.5) * 360 / 7, 0], pivot: [x, 0, z] })
}
// long tufts of hair on the back, the colour of the skin, hanging down from the upper rolls
const hair = kit.surface((p) => {
	const strand = (p.i % 3 == 0) ? 0.75 : (p.i % 3 == 1 ? 1.1 : 0.95)
	return kit.scale(kit.mix('#1c1922', '#3a3545', kit.noise(p.x, p.y * 0.2, p.z, 3, 44)), strand)
}, { noise: 0.04, rim: 0.05 })
for (const [y, angles, len] of [[120, [150, 180, 210], 7], [104, [130, 165, 195, 230], 6.4], [84, [140, 180, 220], 5.6]]) {
	for (const a of angles) {
		const r = R(y) + 0.5
		lib.ray(body, `tuft_${y}_${a}`, hair, { at: [-Math.sin(a * D) * r, y, CZ - Math.cos(a * D) * r * DEPTH], pitch: 128, yaw: a, count: 5, len: len * 1.1, size: [7, 3.4], size_end: [1.6, 1.2], bend: 9, overlap: 0.6 })
	}
}
// flank lumps over the shoulders of the arms
kit.ball(lobeL, 'lobe', [44, 66, -3], [9, 12, 12], tarSolid, { slices: 3, flat: 0.3 })
kit.ball(lobeR, 'lobe', [-44, 66, -3], [9, 12, 12], tarSolid, { slices: 3, flat: 0.3 })
// the Hollow hole in the left flank
kit.ball(body, 'hole', [44.6, 87, 6], [1.2, 7, 7], throat, { slices: 3, axis: 'x', flat: 0.3 })
for (let k = 0; k < 6; k++) {
	const a = k * 60 * D, y = 87 + Math.cos(a) * 8.2, z = 6 + Math.sin(a) * 8.2
	kit.box(body, `hole_rim_${k}`, [43.4, y - 3.3, z - 1.2], [46.6, y + 3.3, z + 1.2], tarSolid, { rot: [k * 60, 0, 0], pivot: [45, y, z] })
}

// ---------------------------------------------------------------------------------------------- the eye
kit.round(eye, 'socket', [-25, 57, -37], [25, 98, -24], flesh, { bevel: [7, 7, 3] })
const ring = (bone, name, paint, r, from, to, step, size, z0, z1, back = 0) => {
	for (let t = from, k = 0; t <= to + 0.01; t += step, k++) {
		const x = Math.sin(t * D) * r, y = EYE_Y + Math.cos(t * D) * r, dz = back * Math.max(0, Math.cos(t * D))
		kit.box(bone, `${name}_${k}`, [x - size[0] / 2, y - size[1] / 2, z0 + dz], [x + size[0] / 2, y + size[1] / 2, z1 + dz], paint, { rot: [0, 0, t], pivot: [x, y, (z0 + z1) / 2 + dz] })
		if (size[2]) kit.box(bone, `${name}_${k}_roll`, [x - size[0] / 2 + 0.8, y - size[1] / 2 + 0.8, z0 + dz - 1.2], [x + size[0] / 2 - 0.8, y + size[1] / 2 - 0.8, z0 + dz], paint, { rot: [0, 0, t], pivot: [x, y, (z0 + z1) / 2 + dz] })
	}
}
ring(eye, 'brow', tarSolid, 27, -75, 75, 25, [15, 7, 1], -45, -31, 9)
ring(eye, 'bag', tarSolid, 25.5, 130, 230, 25, [13, 5], -45, -34)
kit.ball(ball, 'eyeball', [0, EYE_Y, EYE_Z], [19, 19, 18.5], eyeball, { slices: 8, axis: 'z', flat: 0.2 })
ring(lidU, 'lid', tarSolid, 19.5, -80, 80, 20, [8.6, 7, 1], -51, -38)
ring(lidL, 'lid', tarSolid, 20.5, 115, 245, 26, [10, 4.6], -49.5, -38)

// ---------------------------------------------------------------------------------------------- the mouth
const lip = kit.surface((p) => {
	let c = kit.mix('#24141b', '#3a2029', kit.noise(p.x, p.y, p.z, 3, 12))
	if (p.face == 'up' || (p.face == 'front' && p.j == 0)) c = kit.scale(c, 1.35)
	return c
}, { noise: 0.04, rim: 0.08 })
const front = (r, a, y) => [-Math.sin(a * D) * r, y, CZ - Math.cos(a * D) * r * DEPTH]
const only = (half) => (k, a) => Math.min(a, 360 - a) >= half
const ellipse = (r) => [r, r * DEPTH]
lib.band(body, 'lip_upper', lip, { y0: 49.2, y1: 55, r0: ellipse(R(49) + 3.2), r1: ellipse(R(55) + 1.4), c0: [0, CZ], n: 22, thick: 6, ext: 0.3, start: 180 / 22, skip: only(45) })
lib.band(body, 'gum_upper', gum, { y0: 46.8, y1: 49.6, r0: ellipse(R(48) - 1.4), r1: ellipse(R(48) - 1.0), c0: [0, CZ], n: 22, thick: 5, ext: 0.2, start: 180 / 22, skip: only(42) })
kit.box(body, 'throat', [-31, 34, -44], [31, 48, -26], throat)
for (let a = -36, k = 0; a <= 36.1; a += 7.2, k++) {
	const at = front(R(48) - 3.0, a, 47.4)
	lib.ray(body, `tooth_up_${k}`, tooth, { at, pitch: 180 + (kit.rand(k, 4, 1) - 0.5) * 16, yaw: a, count: 2, len: 2.2 + kit.rand(k, 5, 1) * 2.4, size: [3.4, 2.6], size_end: [1.0, 0.9], overlap: 0.4 })
}
// jaw: the chin follows the body's curve
lib.band(jaw, 'chin', tar, { y0: 22, y1: 36, r0: ellipse(R(22) + 0.8), r1: ellipse(R(36) + 2), c0: [0, CZ], n: N, thick: 6, ext: 0.6, skip: only(41) })
lib.band(jaw, 'lip_lower', lip, { y0: 34.6, y1: 38.6, r0: ellipse(R(36) + 3.4), r1: ellipse(R(38) + 3.2), c0: [0, CZ], n: 22, thick: 6, ext: 0.3, start: 180 / 22, skip: only(45) })
lib.band(jaw, 'gum_lower', gum, { y0: 36.4, y1: 39.6, r0: ellipse(R(38) - 0.2), r1: ellipse(R(38) - 0.6), c0: [0, CZ], n: 22, thick: 5, ext: 0.2, start: 180 / 22, skip: only(42) })
kit.round(jaw, 'tongue', [-13, 36, -44], [13, 39.4, -27], tongue, { bevel: [3, 1, 3], axes: 'xz' })
for (let a = -32.4, k = 0; a <= 32.5; a += 7.2, k++) {
	const at = front(R(38) - 2.4, a, 39.2)
	lib.ray(jaw, `tooth_low_${k}`, tooth, { at, pitch: (kit.rand(k, 6, 1) - 0.5) * 18, yaw: a, count: 2, len: 1.6 + kit.rand(k, 7, 1) * 2.0, size: [3.0, 2.4], size_end: [0.9, 0.9], overlap: 0.4 })
}

// ---------------------------------------------------------------------------------------------- the mask on the crown
kit.round(head, 'stalk', [-9, 112, -18], [9, 124, -4], tarSolid, { bevel: [3, 2, 3] })
kit.round(head, 'mask', [-7.5, 113.5, -21.5], [7.5, 127, -15], white, { bevel: [2, 2.4, 1.5] })
kit.round(head, 'mask_brow', [-6.8, 122.8, -22.6], [6.8, 124.6, -19], white, { bevel: 0.6 })
kit.sides((m) => {
	kit.box(head, `mask_eye_${m}`, [m * 1.4, 119.6, -21.9], [m * 5.2, 122.4, -21], kit.surface((p) => p.face == 'front' && p.i > 0 && p.i < p.w - 1 && p.j == 1 ? { c: '#ffa040', glow: true } : '#08060a', { noise: 0, rim: 0 }), { hide: ['back'] })
	lib.ray(head, `horn_${m}`, white, { at: [m * 6.2, 125.5, -16.5], pitch: 55, yaw: -m * 90, count: 6, len: 2.8, size: [2.8, 2.8], size_end: [0.6, 0.6], bend: -24, twist: m * 10, overlap: 0.5 })
})
kit.box(head, 'mask_mouth', [-4.5, 114.6, -21.8], [4.5, 116.0, -20], throat)
for (let i = 0; i < 5; i++) kit.box(head, `mask_tooth_${i}`, [-4 + i * 2 - 0.5, 114.7, -22.1], [-4 + i * 2 + 0.5, 116.2, -21.6], white)

// ---------------------------------------------------------------------------------------------- the arms
kit.sides((m, side) => {
	const X = (p) => [p[0] * m, p[1], p[2]]
	const a1 = kit.bone(`arm_${side}_1`, X([49, 64, -7]), body)
	lib.limb(a1, 'arm', tarSolid, { a: X([47, 68, -6]), b: X([63, 49, -15]), ra: [15, 15], rb: [12.5, 12.5], steps: 2, bevel: 3.2, curve: 1 })
	const a2 = kit.bone(`arm_${side}_2`, X([61, 50, -14]), a1)
	kit.round(a2, 'sag', X([56, 43, -22]), X([70, 56, -8]), tarSolid, { bevel: 3, axes: 'xz' })
	lib.limb(a2, 'arm', tarSolid, { a: X([63, 51, -15]), b: X([68, 29, -24]), ra: [12.5, 12.5], rb: [10.5, 10.5], steps: 2, bevel: 2.8, curve: 1 })
	const a3 = kit.bone(`arm_${side}_3`, X([65, 31, -22]), a2)
	kit.round(a3, 'sag', X([62, 25, -30]), X([74, 36, -18]), tarSolid, { bevel: 2.6, axes: 'xz' })
	lib.limb(a3, 'arm', tarSolid, { a: X([68, 32, -24]), b: X([63, 8, -38]), ra: [10.5, 10.5], rb: [9, 9], steps: 2, bevel: 2.4, curve: 1 })
	const hand = kit.bone(`hand_${side}`, X([61, 13, -35]), a3)
	kit.round(hand, 'palm', X([55, 1, -52]), X([70, 10, -33]), tarSolid, { bevel: [3, 2.5, 3] })
	for (let f = 0; f < 5; f++) {
		const x = 56.5 + f * 3
		const tip = lib.ray(hand, `finger_${f}`, tarSolid, { at: X([x, 3.0, -50]), pitch: 92, yaw: m * (f - 2) * -6, count: 2, len: 6.0 + (f == 0 || f == 4 ? -1.6 : 0.8), size: [2.4, 2.2], size_end: [1.8, 1.8], bend: 1, overlap: 0.4 })
		// each fingernail is a small Gillian mask, its long nose pointing on
		const n = tip.at
		kit.round(hand, `nail_mask_${f}`, [n[0] - 1.6, 1.0, n[2] - 2.2], [n[0] + 1.6, 5.0, n[2] + 0.6], nailMask, { bevel: 0.5, axes: 'xy' })
		lib.ray(hand, `nail_nose_${f}`, white, { at: [n[0], 3.0, n[2] - 2.0], pitch: 96, yaw: 0, count: 2, len: 1.8, size: [1.0, 1.1], size_end: [0.3, 0.3], overlap: 0.3 })
	}
	lib.ray(hand, 'thumb', tarSolid, { at: X([55.5, 4, -40]), pitch: 95, yaw: m * 60, count: 3, len: 3.6, size: [2.4, 2.4], size_end: [1, 1], overlap: 0.4 })
})

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish()
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
