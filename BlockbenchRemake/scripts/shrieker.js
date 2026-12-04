// Shrieker, remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\shrieker.js
//
// Bleach Wiki (BlockbenchRemake/references.md): ape-like, usually on all fours; shaggy black fur round the neck and
// shoulders and in two lines arcing toward the middle of the chest; large black wings joined to the hands; a long,
// narrow mask with thick bare teeth framed by black flame-like markings, a skull-like nose, a large round chin and
// a half-circle notch at the top of the forehead; a long tongue split into two ends that form a circle; the hole
// in the middle of the chest. (Design/HollowRoster.md has a squat olive flier with a wide grin; the remake follows
// the wiki but keeps the mod's size, legs and wing bones.) A hunched ape: barrel chest, short bowed legs, long
// heavy arms whose knuckles reach the ground, black bat wings with finger bones and a scalloped membrane (cut-out
// pixels). Leeches, the bombs it throws, cling to its back. Bones, pivots and the wings' rest turns are those of
// the mod's current model; the tuft bone now carries the fur behind the mask.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const lib = require(path.resolve('BlockbenchRemake/scripts/lib_tier1.js'))(kit)

kit.start('shrieker', { px: 2 })

// ---------------------------------------------------------------------------------------------- materials
const hide = lib.hide('#5d5c3a', { dark: '#3a3922', light: '#76744c', seed: 41, top: 22, low: 0.78, blob: 2.4 })
const hide_dark = lib.hide('#46452b', { dark: '#2c2b19', light: '#5d5c3a', seed: 42, top: 22 })
const fur = kit.surface((p) => kit.mix('#0e0d0f', '#2a272b', kit.noise(p.x * 2, p.y * 0.6, p.z * 2, 1.1, 44)), { noise: 0.06, rim: 0.08 })
// the mask: bone, with black flame-like marks licking up from the upper teeth and down from the lower ones
const flame = (p, base, dir) => {
	const ax = Math.abs(p.x)
	if (p.face != 'front' || ax > 3.5) return false
	const tongue = 0.15 + 2.0 * Math.pow(Math.abs(Math.sin(ax * 2.6 + 0.4)), 2) * (1 - ax / 5)
	const d = (p.y - base) * dir
	return d >= 0 && d < tongue && ax > 0.15
}
const mask = lib.bone({ base: '#efeadb', grime: '#aaa088', mark: (p) => flame(p, 16.2, 1) ? '#0d0b0c' : null })
const chin = lib.bone({ base: '#efeadb', grime: '#aaa088', mark: (p) => flame(p, 14.0, -1) ? '#0d0b0c' : null })
const teeth = kit.surface((p) => p.face == 'front' && (p.i == 0 || p.i == p.w - 1) ? '#c9c1ab' : '#f7f3e8', { noise: 0.02, rim: 0.04 })
const tongue = kit.surface((p) => kit.mix('#8e2234', '#b8384c', kit.noise(p.x, p.y, p.z, 1, 45)), { noise: 0.04, rim: 0.08 })
const claw = lib.claw('#d8d0bb', '#3b3428')
const wing_bone = kit.surface((p) => kit.mix('#121012', '#242024', kit.noise(p.x, p.y, p.z, 1.5, 43)), { noise: 0.04, rim: 0.1 })
const leech = kit.surface((p) => {
	const band = ((p.x + p.z) * 1.6 % 1 + 1) % 1
	return band < 0.2 ? '#3c1730' : kit.mix('#6e2a55', '#8e3a6e', kit.noise(p.x, p.y, p.z, 1, 5))
}, { noise: 0.04, rim: 0.1 })
const leech_glow = kit.surface(() => ({ c: '#ff7ad1', glow: true }), { noise: 0, rim: 0 })
const eye = (s) => lib.eye(s * 1.6, 20.5, '#ffd42a', { rx: 0.8, ry: 0.3 })

/**
 * A wing membrane: a thin box in the X-Y plane whose pixels are kept only inside `poly` (points [|x|, y]).
 * The sides of the box are hidden; both big faces are painted the same way, so the wing reads from either side.
 */
const inside = (poly, x, y) => {
	let c = false
	for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
		const [xi, yi] = poly[i], [xj, yj] = poly[j]
		if ((yi > y) != (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi) c = !c
	}
	return c
}
const membrane = (poly, ribs) => kit.surface((p) => {
	const x = Math.abs(p.x)
	if (!inside(poly, x, p.y)) return null
	const near = Math.min(...ribs.map(([a, b]) => {
		const dx = b[0] - a[0], dy = b[1] - a[1], t = Math.max(0, Math.min(1, ((x - a[0]) * dx + (p.y - a[1]) * dy) / (dx * dx + dy * dy)))
		return Math.hypot(x - a[0] - dx * t, p.y - a[1] - dy * t)
	}))
	return kit.mix('#0c0b0d', '#2b2730', Math.min(1, near / 3) * 0.7 + kit.noise(p.x, p.y, 0, 2, 12) * 0.3)
}, { noise: 0.04, rim: 0, light: { front: 0.95, back: 0.9 } })

// a tuft of fur leaving the surface at `at`, pointing out to one side (s = -1 or 1) or back (s = 0) and drooping
const shag = (bone, name, at, s, o = {}) => kit.arc(bone, name, fur, {
	at, plane: s ? 'xy' : 'yz', angle: s ? s * (o.angle ?? 130) : -(o.angle ?? 130), bend: s ? s * 18 : -18,
	count: 2, len: o.len || 1.2, size: [o.size || 1.5, o.size || 1.5], size_end: [0.4, 0.4], overlap: 0.4,
})

// ---------------------------------------------------------------------------------------------- bones
const root = kit.bone('root', [0, 0, 0])
const body = kit.bone('body', [0, 8, 1], root)

// ---------------------------------------------------------------------------------------------- legs
kit.sides((s, side) => {
	const thigh = kit.bone(`leg_${side}`, [s * 3.4, 7.4, 1], root)
	kit.taper(thigh, 'thigh', hide, { a: [s * 3.6, 8.2, 1.0], b: [s * 4.8, 4.0, -0.4], ra: [3.6, 3.8], rb: [2.6, 2.8], steps: 2, bevel: 0.6, curve: 0.3 })
	const shin = kit.bone(`leg_${side}_lower`, [s * 4.8, 4.2, -0.6], thigh)
	kit.ball(shin, 'knee', [s * 5.0, 4.3, -0.8], [1.4, 1.3, 1.4], hide_dark, { slices: 3 })
	kit.taper(shin, 'shin', hide, { a: [s * 5.0, 4.2, -0.6], b: [s * 4.5, 1.0, 0.2], ra: [2.4, 2.5], rb: [1.8, 1.9], steps: 2, bevel: 0.5 })
	kit.round(shin, 'foot', [s * 4.5 - 1.5, 0, -1.8], [s * 4.5 + 1.5, 1.4, 1.2], hide_dark, { bevel: 0.4 })
	for (const t of [-1.0, 0, 1.0]) kit.arc(shin, `toe_${t}`, claw, { at: [s * 4.5 + t, 0.7, -1.6], plane: 'yz', angle: 100, bend: 32, count: 2, len: 0.9, size: [0.55, 0.6], size_end: [0.25, 0.25] })
})

// ---------------------------------------------------------------------------------------------- body
// an ape's barrel chest leaning forward over a smaller belly
kit.ball(body, 'belly', [0, 9.4, 1.6], [5.8, 3.4, 5.0], hide, { slices: 3, flat: 0.3 })
kit.ball(body, 'chest', [0, 14.2, 0.6], [7.6, 4.6, 6.0], hide, { slices: 5, flat: 0.24, rot: [16, 0, 0], pivot: [0, 14.2, 0.6] })
kit.ball(body, 'back', [0, 16.0, 3.6], [6.4, 3.2, 3.8], hide_dark, { slices: 3, flat: 0.3, rot: [-14, 0, 0], pivot: [0, 16.0, 3.6] })
// the Hollow hole in the middle of the chest, under the chin
kit.box(body, 'hole', [-1.3, 8.9, -4.65], [1.3, 10.7, -3.7], lib.dark, { hide: ['back'] })
for (const [n, lo, hi] of [['hole_top', [-1.8, 10.7, -4.8], [1.8, 11.2, -3.6]], ['hole_low', [-1.8, 8.4, -4.8], [1.8, 8.9, -3.6]],
	['hole_l', [1.3, 8.9, -4.8], [1.8, 10.7, -3.6]], ['hole_r', [-1.8, 8.9, -4.8], [-1.3, 10.7, -3.6]]]) kit.box(body, n, lo, hi, hide_dark)
// shaggy black fur over the shoulders and round the neck...
kit.sides((s) => {
	kit.ball(body, `shoulder_${s}`, [s * 6.2, 16.2, 0.2], [2.8, 2.4, 3.0], fur, { slices: 3, flat: 0.35 })
	for (let i = 0; i < 5; i++) shag(body, `shoulder_shag_${s}_${i}`, [s * (6.4 + (i % 2) * 0.6), 17.6 - i * 0.9, -2.0 + i * 1.0], s, { angle: 120 + i * 8, len: 1.3, size: 1.7 })
	// ...and in two lines arcing down toward the middle of the chest
	for (let i = 0; i < 6; i++) {
		const t = i / 5, x = s * (5.6 - t * 4.0), y = 15.2 - t * 4.6 + t * t * 1.2, z = -4.0 - t * 1.3
		kit.arc(body, `chest_fur_${s}_${i}`, fur, { at: [x, y, z], plane: 'yz', angle: 150, bend: 12, count: 2, len: 0.9, size: [1.5, 1.2], size_end: [0.4, 0.4], overlap: 0.4 })
	}
})
// the leeches it throws, clinging to its back, each with a glowing spot
const LEECHES = [[[-4.6, 17.2, 4.6], 30], [[4.2, 14.4, 6.2], -40], [[0.8, 11.0, 6.6], 0]]
LEECHES.forEach(([c, turn], k) => {
	kit.ball(body, `leech_${k}`, c, [1.1, 1.0, 1.6], leech, { slices: 3, axis: 'z', rot: [0, turn, 0], pivot: c })
	kit.box(body, `leech_spot_${k}`, [c[0] - 0.3, c[1] + 0.85, c[2] - 0.3], [c[0] + 0.3, c[1] + 1.15, c[2] + 0.3], leech_glow, { rot: [0, turn, 0], pivot: c })
})

// ---------------------------------------------------------------------------------------------- arms
// long, heavy ape arms: the knuckles reach the ground
kit.sides((s, side) => {
	const upper = kit.bone(`arm_${side}`, [s * 6, 13.6, -1.2], body)
	kit.taper(upper, 'upper', hide, { a: [s * 6.6, 15.0, -0.8], b: [s * 7.6, 10.0, -3.0], ra: [3.2, 3.2], rb: [2.6, 2.6], steps: 2, bevel: 0.6, curve: 0.4 })
	const lower = kit.bone(`arm_${side}_lower`, [s * 7.6, 10, -3], upper)
	kit.ball(lower, 'elbow', [s * 7.6, 10.1, -2.9], [1.4, 1.3, 1.4], hide_dark, { slices: 3 })
	kit.taper(lower, 'forearm', hide, { a: [s * 7.6, 10.2, -3.0], b: [s * 8.3, 3.0, -4.6], ra: [2.8, 2.8], rb: [2.2, 2.3], steps: 3, bevel: 0.5, curve: 0.5 })
	kit.round(lower, 'hand', [s * 8.3 - 1.4, 0.4, -6.0], [s * 8.3 + 1.4, 3.2, -3.4], hide_dark, { bevel: 0.45 })
	for (const t of [-0.8, 0, 0.8]) kit.arc(lower, `claw_${t}`, claw, { at: [s * 8.3 + t, 1.0, -5.7], plane: 'yz', angle: 120, bend: 30, count: 2, len: 0.8, size: [0.5, 0.5], size_end: [0.22, 0.22] })
	// the trailing edge of the wing comes down to the wrist: a strip of black membrane along the forearm
	kit.box(lower, 'wing_web', [s * 8.85, 3.4, -3.6], [s * 9.15, 10.2, -1.0], kit.surface((p) => (p.z - -3.6) > (p.y - 3.4) * 0.38 + 0.2 ? null : kit.mix('#0c0b0d', '#25222a', kit.noise(p.y, p.z, 0, 1.5, 46)), { noise: 0.03, rim: 0 }), { hide: ['up', 'down', 'front', 'back'] })
})

// ---------------------------------------------------------------------------------------------- wings
kit.sides((s, side) => {
	const inner = kit.bone(`wing_${side}`, [s * 3, 16.6, 5.2], body, [0, s * -22, s * -8])
	kit.arc(inner, 'arm', wing_bone, { at: [s * 3.2, 16.6, 5.2], plane: 'xy', angle: s * 66, count: 3, len: 3.6, size: [1.3, 1.1], size_end: [0.9, 0.85] })
	const poly_in = [[3, 17.2], [12.4, 21.3], [12.4, 8.6], [9.5, 10.2], [7.0, 8.2], [3, 9.0]]
	kit.box(inner, 'membrane', [s * 3.0, 8.0, 5.05], [s * 12.4, 21.4, 5.35], membrane(poly_in, [[[3, 16.6], [12, 20.6]], [[12, 20.6], [12, 9]]]), { hide: ['up', 'down', 'left', 'right'] })
	const outer = kit.bone(`wing_${side}_outer`, [s * 12, 20.6, 5.4], inner, [0, 0, s * -8])
	kit.ball(outer, 'wrist', [s * 12, 20.6, 5.2], [0.9, 0.9, 0.9], wing_bone, { slices: 2, flat: 0.5 })
	kit.arc(outer, 'thumb', claw, { at: [s * 12, 21.3, 5.2], plane: 'xy', angle: s * -10, bend: s * -30, count: 2, len: 1.0, size: [0.55, 0.55], size_end: [0.2, 0.2] })
	// four finger bones fanning out from the wrist, and the membrane between them, scalloped between the tips
	const TIPS = [[24.0, 24.0], [24.0, 15.4], [20.6, 9.2], [15.6, 7.0]]
	for (let k = 0; k < TIPS.length; k++) {
		const [x, y] = TIPS[k], dx = x - 12, dy = y - 20.6, L = Math.hypot(dx, dy)
		kit.arc(outer, `finger_${k}`, wing_bone, { at: [s * 12, 20.6, 5.2], plane: 'xy', angle: s * Math.atan2(dx, dy) * 180 / Math.PI, count: 3, len: L / 3 + 0.15, size: [0.8, 0.8], size_end: [0.35, 0.35] })
	}
	const poly_out = [[11.6, 21.2], [24.2, 24.4], [21.4, 19.6], [24.2, 15.2], [20.4, 13.0], [20.8, 9.0], [17.2, 9.8], [15.6, 6.8], [13.6, 9.0], [11.6, 8.4]]
	kit.box(outer, 'membrane', [s * 11.6, 6.6, 5.05], [s * 24.4, 24.6, 5.35], membrane(poly_out, TIPS.map(t => [[12, 20.6], t])), { hide: ['up', 'down', 'left', 'right'] })
	kit.arc(outer, 'tip_claw', claw, { at: [s * 23.7, 23.9, 5.2], plane: 'xy', angle: s * 70, bend: s * 40, count: 2, len: 0.8, size: [0.45, 0.45], size_end: [0.18, 0.18] })
})

// ---------------------------------------------------------------------------------------------- mask
const head = kit.bone('head', [0, 15, -1], body)
// long and narrow, from the mouth to the notched forehead
kit.ball(head, 'mask', [0, 19.0, -5.4], [3.4, 3.5, 2.4], mask, { slices: 3, flat: 0.22, axis: 'z' })
kit.ball(head, 'skull', [0, 19.4, -2.6], [3.0, 3.6, 2.2], mask, { slices: 3, flat: 0.3, axis: 'z' })
// the forehead rises in two lobes round a half-circle notch
kit.sides((s) => {
	for (const [x0, y0, y1] of [[0.7, 22.2, 22.8], [1.05, 22.8, 23.4], [1.5, 23.4, 23.9]]) {
		kit.box(head, `brow_lobe_${s}_${y0}`, [s * x0, y0, -7.6], [s * (3.2 - (y0 - 22.2) * 0.7), y1, -3.8], mask)
	}
	kit.box(head, `eye_${s}`, [s * 0.6, 20.15, -7.95], [s * 2.6, 20.85, -7.55], eye(s), { rot: [0, 0, s * -8], pivot: [s * 1.6, 20.5, -7.75], hide: ['back'] })
	kit.box(head, `brow_${s}`, [s * 0.4, 21.0, -8.0], [s * 3.0, 21.6, -7.2], mask, { rot: [0, 0, s * -8], pivot: [s * 1.7, 21.3, -7.6] })
})
// a skull's nose: a dark heart-shaped opening
kit.box(head, 'nose', [-0.7, 18.2, -7.95], [0.7, 19.4, -7.6], lib.dark, { hide: ['back'] })
kit.box(head, 'nose_tip', [-0.35, 17.8, -7.95], [0.35, 18.2, -7.6], lib.dark, { hide: ['back'] })
// thick, bare upper teeth across the mouth
kit.box(head, 'mouth', [-3.0, 15.2, -7.4], [3.0, 16.3, -3.6], lib.mouth)
for (let i = 0; i < 6; i++) {
	const x = -2.5 + i * 1.0
	kit.box(head, `tooth_up_${i}`, [x - 0.45, 15.0, -8.05 + Math.abs(x) * 0.08], [x + 0.45, 16.3, -7.3], teeth)
}
// the tuft bone carries the shaggy fur round the back of the head and neck
const tuft = kit.bone('tuft', [0, 20.6, -1], head)
for (let k = 0; k < 9; k++) {
	const a = (-0.8 + k / 8 * 1.6) * Math.PI / 2, x = Math.sin(a) * 3.4, z = -1.2 + Math.cos(a) * 2.2
	const side = Math.abs(x) > 2.2 ? Math.sign(x) : 0
	shag(tuft, `mane_${k}`, [x, 21.6 - Math.abs(x) * 0.4, z], side, { angle: side ? 150 : 155, len: 1.6, size: 1.9 })
}
const jaw = kit.bone('jaw', [0, 14.6, -2], head)
// a large round chin under thick lower teeth
kit.ball(jaw, 'chin', [0, 12.6, -5.2], [3.3, 2.4, 2.5], chin, { slices: 3, flat: 0.15, axis: 'z' })
kit.ball(jaw, 'jaw_back', [0, 13.6, -2.8], [2.6, 1.4, 1.6], chin, { slices: 2, flat: 0.35, axis: 'z' })
for (let i = 0; i < 5; i++) {
	const x = -2.0 + i * 1.0
	kit.box(jaw, `tooth_low_${i}`, [x - 0.45, 14.3, -7.85 + Math.abs(x) * 0.08], [x + 0.45, 15.2, -7.1], teeth)
}
// the long tongue hangs from the mouth and splits into two ends that curl round into a circle
kit.box(jaw, 'tongue', [-0.55, 12.6, -8.55], [0.55, 14.6, -7.75], tongue, { rot: [-8, 0, 0], pivot: [0, 14.6, -8.1] })
kit.sides((s) => kit.arc(jaw, `tongue_end_${s}`, tongue, { at: [0, 12.8, -8.3], plane: 'xy', angle: s * 120, bend: s * 34, count: 5, len: 0.95, size: [0.55, 0.55], size_end: [0.4, 0.4], overlap: 0.4 }))
kit.locator('cero_origin', jaw, [0, 15.0, -8.8])
kit.bone('cero', [0, 14.6, -9], jaw)

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish({ poses: [['move.fly', 0.1], ['attack.cast', 0.6], ['move.walk', 0.3]] })
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
