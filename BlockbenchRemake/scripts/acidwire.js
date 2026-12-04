// Acidwire, remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\acidwire.js
//
// Bleach Wiki (BlockbenchRemake/references.md): a naga, a humanoid torso on a serpent tail. Shoulder-length black
// hair, a skull-like mask with narrow yellow eyes and no horns, a muscular dark brown body, deep red arms, a thick
// black saw-blade strip from the small of the back down the whole tail to a black tip, and the Hollow hole in the
// middle of the chest near the collarbones. (Design/HollowRoster.md has brown-green scales and a horned mask; the
// remake follows the wiki.) The serpent body rises in an S from a coil, with pale belly plates; long clawed arms
// hang forward; the jaw is separate and drips acid. Bones and pivots are those of the mod's current model; the
// tail is a chain of eight bones lying in a curve behind it.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const lib = require(path.resolve('BlockbenchRemake/scripts/lib_tier1.js'))(kit)

kit.start('acidwire', { px: 2 })
const D = 180 / Math.PI

// ---------------------------------------------------------------------------------------------- materials
// scales on the serpent part: small diamonds with a dark edge
const scales = (dark) => (p) => {
	const u = p.face == 'front' || p.face == 'back' || p.face == 'up' || p.face == 'down' ? p.x : p.z
	const a = ((u + p.y) % 2.4 + 2.4) % 2.4, b = ((u - p.y) % 2.4 + 2.4) % 2.4
	return a < 0.45 || b < 0.45 ? { c: dark, t: 0.35 } : null
}
// the saw-blade strip: black down the middle of the back, with a pale-edged zigzag
const saw = (p, cx) => {
	const d = Math.abs(p.x - cx), zig = 0.6 + Math.abs(((p.y + p.z) % 1.6 + 1.6) % 1.6 - 0.8) * 0.9
	return d < zig ? { c: '#0f0c0b', t: 1 } : d < zig + 0.25 ? { c: '#2a1f19', t: 0.8 } : null
}
const BROWN = { dark: '#2c1d14', light: '#694836', top: 40 }
const hide = lib.hide('#4b3426', { ...BROWN, seed: 31, low: 0.8, stripe: (p) => (p.face == 'back' && p.y < 21.5 ? saw(p, 0) : null) || scales('#1e130c')(p) })
// muscle: no scales, a darker groove between the big muscle masses
const muscle = (base, dark, light, seed) => lib.hide(base, { dark, light, seed, top: 40, low: 0.82, blob: 2.2 })
const torso = muscle('#4b3426', '#2c1d14', '#6d4b37', 32)
const torso_dark = muscle('#3b281d', '#24170f', '#4b3426', 34)
const red = muscle('#7a1d17', '#4a0f0c', '#9a2d22', 35)
const red_dark = muscle('#5c1511', '#360a08', '#7a1d17', 36)
const belly = kit.surface((p) => (((p.y % 1.4) + 1.4) % 1.4) < 0.25 ? '#7a6248' : kit.mix('#b89e78', '#a28866', kit.noise(p.x, p.y, p.z, 2, 4)), { noise: 0.03, rim: 0.08 })
const black = kit.surface((p) => kit.mix('#0f0c0b', '#231b17', kit.noise(p.x, p.y, p.z, 1.5, 37)), { noise: 0.04, rim: 0.08 })
const hair = kit.surface((p) => kit.mix('#0d0b0c', '#2a2628', kit.noise(p.x * 2, p.y * 0.5, p.z * 2, 1.2, 38)), { noise: 0.05, rim: 0.06 })
const mask = lib.bone({ base: '#e7e1cd', grime: '#9f9476' })
const claw = lib.claw('#d0c7ad', '#3a3226')
const teeth = lib.teeth
const acid = kit.surface(() => ({ c: '#9cff2a', glow: true }), { noise: 0, rim: 0 })
const eye = (s) => lib.eye(s * 1.55, 35.2, '#ffd21f', { rx: 0.85, ry: 0.22 })

// ---------------------------------------------------------------------------------------------- bones
const root = kit.bone('root', [0, 0, 0])
const body = kit.bone('body', [0, 4, 0], root)

// ---------------------------------------------------------------------------------------------- serpent body
kit.ball(body, 'coil', [0, 2.8, 1.8], [6.6, 2.8, 6.4], hide, { slices: 3, flat: 0.3 })
// the serpent rises in an S: forward from the coil, then back under the chest
const RISE = [[4.6, 2.8, 7.0, 7.4], [13.0, -1.8, 6.0, 6.2], [20.5, 0.6, 7.2, 6.2]]
kit.taper(body, 'rise_low', hide, { a: [0, RISE[0][0], RISE[0][1]], b: [0, RISE[1][0], RISE[1][1]], ra: [RISE[0][2], RISE[0][3]], rb: [RISE[1][2], RISE[1][3]], steps: 4, bevel: 1.5, curve: -0.3 })
kit.taper(body, 'rise_high', hide, { a: [0, RISE[1][0], RISE[1][1]], b: [0, RISE[2][0], RISE[2][1]], ra: [RISE[1][2], RISE[1][3]], rb: [RISE[2][2], RISE[2][3]], steps: 4, bevel: 1.4 })
// pale belly plates up the front of the rise, each laid on the slope of the part it sits on
for (let i = 1; i < 9; i++) {
	const y = 1.6 + i * 2.05, yc = Math.max(y + 1, RISE[0][0])
	const [A, B] = yc < RISE[1][0] ? [RISE[0], RISE[1]] : [RISE[1], RISE[2]]
	const t = Math.min(1, (yc - A[0]) / (B[0] - A[0])), zc = A[1] + (B[1] - A[1]) * t, d = A[3] + (B[3] - A[3]) * t
	const front = (i == 0 ? 1.8 - 6.4 * 0.95 : zc - d / 2), w = 4.8 - Math.abs(i - 4) * 0.15
	const slope = i == 0 ? 0 : Math.atan2(-(B[1] - A[1]), B[0] - A[0]) * 180 / Math.PI
	kit.box(body, `belly_${i}`, [-w / 2, y, front - 0.6], [w / 2, y + 1.85, front + 0.6], belly, { rot: [slope, 0, 0], pivot: [0, y + 0.9, front], hide: ['back'] })
}

// ---------------------------------------------------------------------------------------------- torso
kit.ball(body, 'waist', [0, 21.4, 0.2], [5.4, 2.4, 4.2], torso, { slices: 3, flat: 0.3 })
kit.ball(body, 'chest', [0, 25.6, -0.4], [7.0, 4.4, 4.8], torso, { slices: 4, flat: 0.28, rot: [12, 0, 0], pivot: [0, 25.6, -0.4] })
// pectorals and a row of abdominal muscles
kit.sides((s) => kit.ball(body, `pec_${s}`, [s * 3.2, 25.2, -4.4], [2.9, 1.9, 1.2], torso, { slices: 3, flat: 0.35, axis: 'z', rot: [12, 0, 0], pivot: [0, 25.6, -0.4] }))
for (let i = 0; i < 3; i++) kit.sides((s) => kit.round(body, `ab_${s}_${i}`, [s * 0.25, 20.6 + i * 1.3, -4.6 + i * 0.1], [s * 1.75, 21.7 + i * 1.3, -3.6], torso_dark, { bevel: 0.3, hide: ['back'] }))
// the Hollow hole in the middle of the chest, up by the collarbones
kit.box(body, 'hole', [-1.4, 26.4, -5.15], [1.4, 28.4, -4.4], lib.dark, { rot: [12, 0, 0], pivot: [0, 25.6, -0.4], hide: ['back'] })
for (const [n, lo, hi] of [['hole_top', [-1.9, 28.4, -5.3], [1.9, 28.9, -4.3]], ['hole_low', [-1.9, 25.9, -5.3], [1.9, 26.4, -4.3]],
	['hole_l', [1.4, 26.4, -5.3], [1.9, 28.4, -4.3]], ['hole_r', [-1.9, 26.4, -5.3], [-1.4, 28.4, -4.3]]]) kit.box(body, n, lo, hi, torso_dark, { rot: [12, 0, 0], pivot: [0, 25.6, -0.4] })
kit.sides((s) => kit.box(body, `collarbone_${s}`, [s * 2.2, 29.0, -3.4], [s * 6.0, 29.6, -2.6], torso_dark, { rot: [0, 0, s * -10], pivot: [s * 2.2, 29.3, -3.0] }))
kit.sides((s) => kit.ball(body, `trap_${s}`, [s * 3.6, 29.6, 0.6], [3.4, 1.8, 3.4], torso, { slices: 3, flat: 0.35, rot: [0, 0, s * -15], pivot: [s * 3.6, 29.6, 0.6] }))
kit.ball(body, 'neck', [0, 31.0, -0.2], [2.4, 1.8, 2.4], torso_dark, { slices: 3 })
// the saw-blade strip: black teeth from the small of the back down the rise to the coil
for (let i = 0; i < 12; i++) {
	const y = 21.0 - i * 1.6
	if (y < 3.0) break
	const [A, B] = y < RISE[1][0] ? [RISE[0], RISE[1]] : [RISE[1], RISE[2]]
	const t = Math.max(0, Math.min(1, (y - A[0]) / (B[0] - A[0])))
	const z = A[1] + (B[1] - A[1]) * t + (A[3] + (B[3] - A[3]) * t) / 2 - 0.35
	kit.arc(body, `saw_${i}`, black, { at: [0, y, z], plane: 'yz', angle: -58, count: 2, len: 0.8, size: [1.6, 1.4], size_end: [0.5, 0.4], overlap: 0.2 })
}

// ---------------------------------------------------------------------------------------------- tail
// the pivots of the current tail bones, and a tip beyond the last one
const P = [[0, 3.2, 2], [-0.4336, 3.116, 5.4492], [-1.5938, 3.0156, 8.2188], [-3.2695, 2.9012, 10.1914], [-5.25, 2.775, 11.25],
	[-7.3242, 2.6395, 11.2773], [-9.2812, 2.4969, 10.1562], [-10.9102, 2.3496, 7.7695], [-11.9, 2.2, 5.1]]
let parent = root
for (let k = 0; k < 8; k++) {
	const a = P[k], b = P[k + 1]
	const t = kit.bone(`tail_${k + 1}`, a, parent)
	parent = t
	const w = 7.2 - k * 0.72, h = 5.8 - k * 0.55, w2 = 7.2 - (k + 1) * 0.72, h2 = 5.8 - (k + 1) * 0.55
	const angle = Math.atan2(b[0] - a[0], b[2] - a[2]) * D, len = Math.hypot(b[0] - a[0], b[2] - a[2]) + 0.9
	const start = [a[0] - Math.sin(angle / D) * 0.45, h / 2, a[2] - Math.cos(angle / D) * 0.45]
	// the black saw-blade strip runs along the top of every segment; the last one is black all over
	const paint = k == 7 ? black : lib.hide('#4b3426', { ...BROWN, seed: 33, low: 0.85,
		stripe: (p) => p.face == 'down' ? { c: '#a28866', t: 0.8 } : (p.face == 'up' ? saw(p, start[0]) : null) || scales('#1e130c')(p) })
	kit.arc(t, 'seg', paint, { at: start, plane: 'xz', angle, count: 1, len, size: [w, h * 0.72], size_end: [w2, h2 * 0.72] })
	kit.arc(t, 'top', paint, { at: [start[0], h / 2 + 0.05, start[2]], plane: 'xz', angle, count: 1, len: len - 0.1, size: [w * 0.66, h], size_end: [w2 * 0.66, h2] })
	// two saw teeth on each segment, leaning back along the tail
	for (const [n, f] of [[1, 0.3], [2, 0.75]]) {
		const x = a[0] + (b[0] - a[0]) * f, z = a[2] + (b[2] - a[2]) * f, hh = h + (h2 - h) * f
		const tooth = kit.bone(`tail_${k + 1}_saw_${n}`, [x, hh, z], t, [0, angle, 0])
		kit.arc(tooth, 'saw', black, { at: [x, hh - 0.4, z], plane: 'yz', angle: -55, count: 2, len: 0.75 - k * 0.04, size: [1.4 - k * 0.1, 1.3 - k * 0.08], size_end: [0.4, 0.35], overlap: 0.2 })
	}
}
// the tail ends in a short barb
const tip = P[8], back = P[7]
kit.arc(parent, 'barb', black, { at: [tip[0], 0.9, tip[2]], plane: 'xz', angle: Math.atan2(tip[0] - back[0], tip[2] - back[2]) * D, bend: 20, count: 3, len: 1.2, size: [1.4, 1.2], size_end: [0.3, 0.3] })

// ---------------------------------------------------------------------------------------------- arms
kit.sides((s, side) => {
	const upper = kit.bone(`arm_${side}`, [s * 6.4, 29, 0.6], body)
	kit.ball(upper, 'shoulder', [s * 6.6, 28.9, 0.4], [2.8, 2.6, 2.9], red, { slices: 3, flat: 0.3 })
	kit.taper(upper, 'upper', red, { a: [s * 6.8, 28.4, 0.4], b: [s * 8.3, 21.4, -0.6], ra: [3.4, 3.5], rb: [2.6, 2.8], steps: 3, bevel: 0.7, curve: 0.4 })
	const lower = kit.bone(`arm_${side}_lower`, [s * 8.4, 21.2, -0.8], upper)
	kit.ball(lower, 'elbow', [s * 8.4, 21.3, -0.6], [1.5, 1.5, 1.5], red_dark, { slices: 3 })
	kit.taper(lower, 'forearm', red, { a: [s * 8.4, 21.2, -0.9], b: [s * 8.9, 13.6, -4.2], ra: [3.0, 3.1], rb: [2.2, 2.4], steps: 3, bevel: 0.6, curve: 0.4 })
	kit.round(lower, 'hand', [s * 8.9 - 1.5, 11.4, -6.2], [s * 8.9 + 1.5, 13.8, -3.2], red_dark, { bevel: 0.5 })
	for (const t of [-1.0, 0, 1.0]) kit.arc(lower, `claw_${t}`, claw, { at: [s * 8.9 + t, 11.8, -5.6], plane: 'yz', angle: 165, bend: -24, count: 3, len: 1.4, size: [0.65, 0.7], size_end: [0.22, 0.25] })
	kit.arc(lower, 'thumb', claw, { at: [s * 8.9 - s * 1.5, 12.6, -5.6], plane: 'yz', angle: 150, bend: -28, count: 2, len: 1.2, size: [0.6, 0.6], size_end: [0.25, 0.25] })
})

// ---------------------------------------------------------------------------------------------- mask
const head = kit.bone('head', [0, 31.2, -0.6], body)
kit.ball(head, 'cranium', [0, 35.0, 0.2], [3.5, 3.2, 3.6], mask, { slices: 4, flat: 0.3 })
kit.box(head, 'brow', [-3.4, 35.9, -3.85], [3.4, 37.0, -2.6], mask, { rot: [10, 0, 0], pivot: [0, 36.4, -3.2] })
kit.sides((s) => {
	kit.box(head, `eye_${s}`, [s * 0.6, 34.9, -3.75], [s * 2.5, 35.5, -3.35], eye(s), { rot: [0, 0, s * -12], pivot: [s * 1.55, 35.25, -3.5], hide: ['back'] })
	kit.box(head, `cheek_${s}`, [s * 2.0, 32.4, -3.6], [s * 3.4, 34.6, -0.6], mask, { rot: [0, s * 12, 0], pivot: [s * 2.7, 33.5, -2.1] })
})
kit.taper(head, 'muzzle', mask, { axis: 'z', a: [0, 33.1, -2.6], b: [0, 32.7, -6.4], ra: [4.6, 2.8], rb: [3.0, 2.0], steps: 3, bevel: 0.5 })
kit.sides((s) => kit.box(head, `nostril_${s}`, [s * 0.4, 33.0, -6.5], [s * 1.0, 33.4, -6.3], lib.dark, { hide: ['back'] }))
kit.box(head, 'mouth', [-1.2, 31.2, -5.8], [1.2, 31.8, -1.8], lib.mouth, { hide: ['up'] })
kit.sides((s) => {
	kit.arc(head, `fang_${s}`, teeth, { at: [s * 1.25, 31.9, -6.0], plane: 'yz', angle: 180, count: 2, len: 0.9, size: [0.6, 0.6], size_end: [0.25, 0.25] })
	for (let i = 0; i < 2; i++) kit.arc(head, `tooth_up_${s}_${i}`, teeth, { at: [s * 1.6, 31.8, -4.8 + i * 1.1], plane: 'yz', angle: 180, count: 1, len: 0.7, size: [0.45, 0.45] })
})
// shoulder-length black hair: a cap over the back of the skull and locks hanging to the shoulders
kit.ball(head, 'hair_cap', [0, 36.0, 1.0], [3.9, 2.6, 3.4], hair, { slices: 3, flat: 0.3 })
for (let k = 0; k < 11; k++) {
	const lon = (-0.62 + k / 10 * 1.24) * Math.PI, x = Math.sin(lon) * 3.6, z = 0.8 + Math.cos(lon) * 3.3
	const side = Math.abs(Math.sin(lon)) > 0.75
	kit.arc(head, `hair_${k}`, hair, { at: [x, 37.0, z], plane: side ? 'xy' : 'yz', angle: side ? Math.sign(x) * 172 : -172, bend: side ? Math.sign(x) * -3 : 3, count: 3, len: 2.3 + kit.rand(k, 1, 3) * 0.5, size: [1.7, 1.5], size_end: [0.8, 0.6], overlap: 0.3 })
}
const jaw = kit.bone('jaw', [0, 31.6, -2.4], head)
kit.taper(jaw, 'jaw', mask, { axis: 'z', a: [0, 30.4, -1.4], b: [0, 30.5, -6.0], ra: [3.8, 1.6], rb: [2.6, 1.3], steps: 3, bevel: 0.35 })
kit.sides((s) => {
	kit.arc(jaw, `fang_${s}`, teeth, { at: [s * 0.8, 31.0, -6.1], plane: 'yz', angle: 0, count: 2, len: 0.65, size: [0.5, 0.5], size_end: [0.2, 0.2] })
	kit.arc(jaw, `tooth_low_${s}`, teeth, { at: [s * 1.4, 31.0, -4.0], plane: 'yz', angle: 0, count: 1, len: 0.6, size: [0.45, 0.45] })
})
// acid dripping from the jaw
kit.box(jaw, 'drip_a', [-0.3, 28.4, -5.6], [0.15, 30.0, -5.2], acid)
kit.box(jaw, 'drip_b', [0.8, 28.9, -4.9], [1.15, 30.0, -4.55], acid)
kit.box(jaw, 'drip_c', [-1.3, 29.2, -4.4], [-1.0, 30.0, -4.1], acid)
kit.locator('cero_origin', jaw, [0, 31.4, -7.2])
kit.bone('cero', [0, 31.6, -7.4], jaw)

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish()
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
