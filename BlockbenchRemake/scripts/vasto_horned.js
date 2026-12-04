// The Horned Hollow (Vasto Lorde, final boss), remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\vasto_horned.js
//
// Design/HollowRoster.md: "Humanoid. White body, red fur at neck/wrists/ankles, long orange hair, horned mask with
// black stripes. Cero between horns, teleport dash."
// A lean, long-limbed figure with chalk-white skin and a Hollow hole in the middle of the chest. Ragged red fur rings
// the neck, the wrists and the ankles. The whole head is a white skull mask: a heavy brow, sockets of black with
// yellow irises, a grin of teeth across a separate jaw, and two black stripes running from the crown down over the
// eyes to the chin. Two long horns leave the temples, sweep out sideways and turn forward, tipped darker; the Cero
// gathers between their tips. Very long, ragged orange hair falls from the back of the mask to the waist, in four
// sections that swing. Bones and pivots are those of the mod's current model.
// Corrected 2026-12-04 to BlockbenchRemake/references.md: black markings spread from the chest hole.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const lib = require(path.resolve('BlockbenchRemake/scripts/lib_vasto.js'))(kit)

kit.start('vasto_horned', { px: 2 })

// ---------------------------------------------------------------------------------------------- materials
const WHITE = '#f3f1ea'
const skin = kit.surface((p) => kit.mix(WHITE, '#d9d6cc', kit.noise(p.x, p.y, p.z, 3, 3) * 0.8), { noise: 0.015, rim: 0.12, shade: (p) => 0.9 + Math.min(0.1, p.y / 300) })
const skin_dk = kit.surface('#d2cfc5', { noise: 0.02, rim: 0.08 })
// black markings spreading from the chest hole: a dark rim round it and jagged rays reaching over the chest
const marked = (p) => {
	if (p.face != 'front' && !(p.z < -1.2 && (p.face == 'left' || p.face == 'right' || p.face == 'up'))) return false
	const dx = p.x, dy = p.y - 20.6, r = Math.hypot(dx, dy * 0.9), t = Math.atan2(dy, dx)
	const ray = Math.pow(Math.max(0, Math.cos(3 * t + 0.6 * Math.sin(r * 1.3))), 6)
	return r < 2.0 + 0.5 * kit.noise(p.x, p.y, 0, 0.8, 7) + 3.2 * ray
}
const chest_skin = kit.surface((p) => marked(p) ? (kit.noise(p.x, p.y, 1, 0.7, 3) > 0.75 ? '#2a2628' : '#0d0b0d') : kit.mix(WHITE, '#d9d6cc', kit.noise(p.x, p.y, p.z, 3, 3) * 0.8), { noise: 0.015, rim: 0.12 })
// the mask: bone white, with the two black stripes wherever they cross a face that looks forward or up
const stripe = (p) => {
	const d = Math.abs(Math.abs(p.x) - 1.3)
	const facing = p.face == 'front' || p.face == 'up' || p.face == 'down' || (p.z < -1.5 && (p.face == 'left' || p.face == 'right'))
	return facing && d < 0.32 && p.z < 1.2
}
const mask = kit.surface((p) => stripe(p) ? '#141214' : kit.mix('#f6f3ea', '#dcd6c6', kit.noise(p.x, p.y, p.z, 2.2, 6) * 0.8), { noise: 0.02, rim: 0.1 })
const teeth = kit.surface('#fbf9f2', { noise: 0.015, rim: 0 })
const dark = kit.surface('#09080a', { noise: 0, rim: 0 })
const eye = (s) => kit.surface((p) => {
	if (p.face != 'front') return '#09080a'
	const d = Math.hypot(p.x - s * 1.3, (p.y - 30.0) * 1.3)
	return d < 0.32 ? { c: '#fff0a0', glow: true } : d < 0.62 ? { c: '#f2c21b', glow: true } : '#09080a'
}, { noise: 0, rim: 0 })
const horn = kit.surface((p) => {
	const tip = Math.min(1, Math.max(0, (Math.abs(p.x) - 9) / 4))
	return kit.mix(kit.mix('#f1ede2', '#d6cfbd', kit.noise(p.x, p.y, p.z, 2, 4)), '#2b2125', tip)
}, { noise: 0.02, rim: 0.12 })
const red = kit.surface((p) => {
	const n = kit.noise(p.x * 3, p.y * 3, p.z * 3, 1, 15)
	return n < 0.3 ? '#6e0d14' : n > 0.7 ? '#d8343a' : '#a8181f'
}, { noise: 0.08, rim: 0.08 })
const hair = kit.surface((p) => {
	const n = kit.noise(p.x * 3, p.y * 0.25, p.z * 3, 1.1, 6)
	return n < 0.32 ? '#b54a14' : n > 0.68 ? '#ffb05a' : '#ee7a26'
}, { noise: 0.03, rim: 0.1 })
const nail = kit.surface('#1d1a1c', { noise: 0.02, rim: 0 })

// ---------------------------------------------------------------------------------------------- bones
const root = kit.bone('root', [0, 0, 0])
const body = kit.bone('body', [0, 14.9614, 0], root)

// a fluffy ring of fur round a point: soft lumps all round, and ragged tufts hanging from every other one
const D = Math.PI / 180
function furRing(b, name, c, rx, rz, n, len, lump = 1) {
	for (let k = 0; k < n; k++) {
		const a = k * 360 / n, x = c[0] + Math.sin(a * D) * rx, z = c[2] + Math.cos(a * D) * rz
		const y = c[1] + (k % 2) * 0.25
		kit.box(b, `${name}_lump_${k}`, [x - 0.75 * lump, y - 0.55 * lump, z - 0.5 * lump], [x + 0.75 * lump, y + 0.55 * lump, z + 0.5 * lump], red, { rot: [0, a, 0], pivot: [x, y, z] })
		if (k % 2) continue
		const tb = kit.bone(`${name}_${k}`, [x, y, z], b, [0, a, 0])
		kit.arc(tb, 'tuft', red, { at: [x, y - 0.3 * lump, z + 0.25 * lump], plane: 'yz', angle: -172 + (k % 3) * 6, bend: 8, count: 2, len: len * (0.8 + 0.4 * kit.rand(k, 4, 1, n)), size: [1.2 * lump, 0.55], size_end: [0.5, 0.3], overlap: 0.2 })
	}
}

// ---------------------------------------------------------------------------------------------- legs
kit.sides((s, side) => {
	const thigh = kit.bone(`leg_${side}`, [s * 2.3822, 14.9614, 0], root)
	kit.taper(thigh, 'thigh', skin, { a: [s * 2.4, 15.4, 0], b: [s * 2.25, 8.1, -0.35], ra: [3.4, 3.6], rb: [2.4, 2.6], steps: 3, bevel: 0.6, curve: 0.35 })
	const shin = kit.bone(`leg_${side}_lower`, [s * 2.2378, 8.248, -0.348], thigh)
	kit.ball(shin, 'knee', [s * 2.25, 8.3, -0.7], [1.3, 1.15, 1.2], skin, { slices: 3 })
	kit.taper(shin, 'shin', skin, { a: [s * 2.25, 8.0, -0.3], b: [s * 2.2, 2.4, 0.0], ra: [2.5, 2.7], rb: [1.7, 1.8], steps: 3, bevel: 0.5, curve: 0.4 })
	furRing(shin, `ankle_fur_${side}`, [s * 2.2, 3.0, 0.0], 1.05, 1.1, 8, 1.0, 0.9)
	kit.round(shin, 'ankle', [s * 2.2 - 0.85, 0.9, -0.9], [s * 2.2 + 0.85, 2.7, 0.9], skin, { bevel: 0.3 })
	kit.round(shin, 'foot', [s * 2.2 - 1.15, 0, -3.3], [s * 2.2 + 1.15, 1.25, 1.2], skin, { bevel: [0.35, 0.3, 0.45] })
	for (const t of [-0.75, 0, 0.75]) kit.arc(shin, `toe_${t}`, nail, { at: [s * 2.2 + t, 0.35, -3.2], plane: 'yz', angle: 100, bend: 24, count: 2, len: 0.55, size: [0.45, 0.45], size_end: [0.22, 0.22] })
})

// ---------------------------------------------------------------------------------------------- torso
kit.round(body, 'pelvis', [-3.8, 13.3, -2.0], [3.8, 16.0, 2.0], skin, { bevel: [0.8, 0.6, 0.7] })
kit.taper(body, 'waist', chest_skin, { a: [0, 15.8, 0], b: [0, 18.4, -0.1], ra: [5.4, 3.3], rb: [6.6, 3.9], steps: 2, bevel: 0.8 })
for (let i = 0; i < 2; i++) kit.box(body, `ab_${i}`, [-1.8 + i * 0.2, 16.0 + i * 1.0, -2.0 + i * 0.12], [1.8 - i * 0.2, 16.7 + i * 1.0, -1.4], skin_dk, { hide: ['back'] })
// the chest round the hole: 2.4 wide, 2.4 high, centre y 20.6
kit.sides((s) => kit.round(body, `chest_${s}`, [s * 1.2, 18.3, -2.4], [s * 4.7, 23.2, 2.3], chest_skin, { bevel: [0.9, 0.7, 0.8] }))
kit.box(body, 'chest_top', [-1.2, 21.8, -2.15], [1.2, 23.2, 2.05], chest_skin, { hide: ['left', 'right'] })
kit.box(body, 'chest_bottom', [-1.2, 18.3, -2.15], [1.2, 19.4, 2.05], chest_skin, { hide: ['left', 'right'] })
kit.sides((s) => kit.box(body, `pec_${s}`, [s * 1.25, 21.0, -2.65], [s * 4.2, 23.0, -2.0], chest_skin, { rot: [10, 0, 0], pivot: [s * 2.6, 23, -2.3] }))
kit.round(body, 'shoulders', [-5.6, 22.2, -1.9], [5.6, 24.2, 1.9], chest_skin, { bevel: [1.2, 0.6, 0.8] })
kit.round(body, 'neck', [-1.35, 23.8, -1.3], [1.35, 26.0, 1.3], skin, { bevel: 0.4, axes: 'xz' })
furRing(body, 'neck_fur', [0, 24.4, 0.1], 2.35, 2.2, 12, 1.6, 1.6)
for (let i = 0; i < 4; i++) kit.box(body, `vertebra_${i}`, [-0.4, 17.0 + i * 1.3, 2.0], [0.4, 17.7 + i * 1.3, 2.35], skin_dk)

// ---------------------------------------------------------------------------------------------- arms
kit.sides((s, side) => {
	const upper = kit.bone(`arm_${side}`, [s * 5.9193, 23.9765, 0], body)
	kit.ball(upper, 'shoulder', [s * 5.9, 23.4, 0], [1.55, 1.4, 1.55], skin, { slices: 3 })
	kit.taper(upper, 'upper', skin, { a: [s * 6.1, 23.0, 0], b: [s * 6.55, 19.3, 0.35], ra: [2.4, 2.5], rb: [1.9, 2.0], steps: 2, bevel: 0.5, curve: 0.3 })
	const lower = kit.bone(`arm_${side}_lower`, [s * 6.6412, 19.5649, 0.348], upper)
	kit.taper(lower, 'forearm', skin, { a: [s * 6.65, 19.7, 0.35], b: [s * 7.0, 14.0, -0.05], ra: [2.0, 2.1], rb: [1.5, 1.6], steps: 3, bevel: 0.4, curve: 0.25 })
	furRing(lower, `wrist_fur_${side}`, [s * 6.95, 14.9, 0.0], 1.0, 1.05, 8, 1.0, 0.9)
	lib.hand(lower, 'hand', s, [s * 7.05, 14.1, -0.05], skin, { size: [1.7, 1.5, 1.2], finger: [0.95, 0.42], nail: nail, claw: true })
})

// ---------------------------------------------------------------------------------------------- head: the mask
const head = kit.bone('head', [0, 24.9356, 0], body)
kit.ball(head, 'cranium', [0, 30.0, 0.2], [3.1, 2.9, 3.4], mask, { slices: 5, flat: 0.28 })
kit.round(head, 'brow', [-3.0, 30.5, -3.75], [3.0, 31.6, -2.4], mask, { bevel: 0.35, rot: [10, 0, 0], pivot: [0, 31, -3] })
kit.sides((s) => {
	kit.round(head, `socket_${s}`, [s * 0.4, 29.2, -3.55], [s * 2.3, 30.6, -2.6], eye(s), { bevel: 0.25, axes: 'xy' })
	kit.box(head, `cheek_${s}`, [s * 1.6, 27.5, -3.5], [s * 3.0, 29.3, -1.0], mask, { rot: [0, s * 10, s * -8], pivot: [s * 2.3, 28.4, -2] })
	kit.box(head, `brow_spike_${s}`, [s * 2.3, 30.6, -3.6], [s * 3.2, 31.3, -2.8], mask, { rot: [0, 0, s * -20], pivot: [s * 2.6, 31, -3.2] })
})
kit.box(head, 'nose', [-0.45, 28.7, -3.75], [0.45, 29.5, -3.3], dark, { hide: ['back'] })
kit.round(head, 'muzzle', [-2.2, 27.4, -3.8], [2.2, 28.7, -1.6], mask, { bevel: 0.35 })
kit.box(head, 'mouth', [-2.0, 27.05, -3.55], [2.0, 27.45, -1.7], dark)
lib.teeth(head, 'tooth_up', teeth, { x0: -2.05, x1: 2.05, y: 27.45, z: -3.85, count: 8, len: 0.6, depth: 0.35, dir: -1 })
// hair spills from the back of the mask
kit.round(head, 'hair_crown', [-2.8, 27.0, 1.3], [2.8, 31.8, 3.9], hair, { bevel: [0.7, 0.6, 0.6] })
kit.sides((s) => kit.arc(head, `side_hair_${s}`, hair, { at: [s * 2.9, 29.8, 1.2], plane: 'yz', angle: -168, bend: 4, count: 3, len: 1.6, size: [1.0, 1.8], size_end: [0.5, 0.8], overlap: 0.2 }))

const jaw = kit.bone('jaw', [0, 27.928, -0.324], head)
kit.round(jaw, 'jaw', [-2.15, 25.5, -3.6], [2.15, 27.05, -0.8], mask, { bevel: 0.4 })
kit.taper(jaw, 'chin', mask, { a: [0, 25.6, -2.6], b: [0, 24.9, -2.8], ra: [3.0, 1.6], rb: [1.4, 1.0], steps: 2 })
kit.sides((s) => kit.box(jaw, `jaw_hinge_${s}`, [s * 1.9, 25.9, -1.4], [s * 2.6, 28.0, 0.2], mask))
lib.teeth(jaw, 'tooth_low', teeth, { x0: -1.95, x1: 1.95, y: 27.05, z: -3.55, count: 7, len: 0.55, depth: 0.35, dir: 1 })

// the horns: out sideways from the temples, then forward, a little upward
kit.sides((s, side) => {
	const b = kit.bone(`horn_${side}`, [s * 3.465, 30.5749, -0.486], head, [-6, 0, 0])
	kit.ball(b, 'horn_root', [s * 3.0, 30.6, -0.5], [1.1, 1.15, 1.2], horn, { slices: 3 })
	kit.arc(b, 'horn', horn, { at: [s * 3.3, 30.6, -0.5], plane: 'xz', angle: s * 88, bend: (k) => s * (6 + k * 2.2), count: 8, len: 1.75, size: [1.45, 1.5], size_end: [0.35, 0.35], overlap: 0.3 })
})
kit.locator('cero_origin', head, [0, 30.8051, -8.4519])
kit.bone('cero', [0, 30.8051, -8.4519], head)

// ---------------------------------------------------------------------------------------------- long hair
// ragged locks in two layers; each section starts a little inside the one above it so nothing shows a gap
function mane(b, name, y0, y1, z0, z1, w0, w1, ragged) {
	const n = 7
	for (let layer = 0; layer < 2; layer++) {
		for (let k = 0; k < n; k++) {
			const t = (k + 0.5) / n, x = (t - 0.5) * w0, xe = (t - 0.5) * w1 * (1 + 0.08 * layer)
			const drop = ragged ? 1.6 * kit.rand(k, layer, 9, y0 | 0) : 0.4 * kit.rand(k, layer, 3, y0 | 0)
			const dz = (layer ? 0.55 : -0.1) + (k % 2) * 0.12, curve = -Math.abs(x) * 0.18
			kit.taper(b, `${name}_${layer}_${k}`, hair, { a: [x, y0, z0 + dz + curve], b: [xe, y1 - drop, z1 + dz + curve], ra: [w0 / n + 0.35, 0.8], rb: [w1 / n + 0.2 - (ragged ? 0.25 : 0), 0.6], steps: 1 })
		}
	}
}
const hair_1 = kit.bone('hair_1', [0, 28.7335, 3.2327], head)
mane(hair_1, 'hair1', 29.4, 24.0, 3.3, 3.9, 6.0, 7.6, false)
const hair_2 = kit.bone('hair_2', [0, 24.2695, 3.7187], hair_1)
mane(hair_2, 'hair2', 24.6, 19.6, 3.8, 4.2, 7.6, 7.4, false)
const hair_3 = kit.bone('hair_3', [0, 19.8055, 4.1237], hair_2)
mane(hair_3, 'hair3', 20.1, 15.1, 4.15, 4.55, 7.4, 6.6, false)
const hair_4 = kit.bone('hair_4', [0, 15.3415, 4.5287], hair_3)
mane(hair_4, 'hair4', 15.6, 10.6, 4.5, 5.0, 6.6, 4.8, true)

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish({ poses: [['move.walk', 0.3], ['attack.strike', 0.3], ['attack.cast', 0.6]] })
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
