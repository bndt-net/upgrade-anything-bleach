// Shawlong (Adjuchas): the tall, thin biped, remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\adjuchas_shawlong.js
//
// Design/HollowRoster.md: "Tall thin biped. Long-reach claws." BlockbenchRemake/references.md (from the Bleach
// Wiki): tall and slim, a light purple body with two black lines running down it, a mask like a medieval knight's
// helmet with a very long claw-tipped tail coming from its back, armour on the chest, skeletal arms with long
// sharp claw hands, slim skeletal legs and feet.
// A slim light purple figure. Two black lines run down the front and back of the body from the collar to the
// hips and on down the front of each leg. A white breastplate in overlapping plates covers the chest round a
// Hollow hole with a white rim, with a collar and small shoulder caps. The arms are skeletal: thin bones with
// knobbed elbows and wrists, ending in four long jointed fingers with white hooked claws (the long reach). The
// legs are slim and skeletal with knee knobs, and the feet are long thin toes with a heel spur. The mask is a
// knight's helm: a rounded dome with a crest, a front plate folded to a ridge, a glowing yellow eye slit,
// breathing holes, a chin guard on the jaw bone, and from the back of the helm a very long segmented bone tail
// that sweeps down behind it to the ground and ends in a three-hooked claw (new bone mask_tail, on head, not
// animated). Bones, pivots and the locator are those of the mod's current model, at its current (shortened)
// size; cero_origin stays where the current model has it, ahead of the face.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const lib = require(path.resolve('BlockbenchRemake/scripts/lib_adjuchas.js'))(kit)

kit.start('adjuchas_shawlong', { px: 2 })

// ---------------------------------------------------------------------------------------------- materials
const WHITE = '#eeeadf', PURPLE = '#b9a2d6', PURPLE_D = '#9a82ba', LINE = '#15111b'
/** Light purple skin; lines: x positions of black lines down the front and back faces. */
const purple = (lines = [], half = 0.3) => kit.surface((p) => {
	if ((p.face == 'front' || p.face == 'back') && lines.some(x => Math.abs(p.x - x) < half)) return LINE
	return kit.mix(PURPLE, PURPLE_D, kit.noise(p.x, p.y, p.z, 2.5, 3) * 0.8)
}, { noise: 0.04, rim: 0.12, shade: (p) => 0.84 + Math.min(0.18, p.y / 160) })
const skin = purple([-1.75, 1.75])
const limb = purple()
const armour = lib.plates(WHITE, { axis: 'y', period: 1.8, seam: '#8c877c' })
const bone = lib.bone(WHITE)
const claw = kit.surface((p) => kit.mix('#f4f1e8', '#cfc8b6', kit.noise(p.x, p.y, p.z, 2, 9)), { noise: 0.02, rim: 0.05 })
const dark = lib.flat('#09070c')
const slit = kit.surface((p) => p.face == 'front' ? (p.j == 0 ? { c: '#ffe27a', glow: true } : { c: '#e0a514', glow: true }) : '#09070c', { noise: 0, rim: 0 })
const helm = kit.surface((p) => {
	// breathing holes: two columns of dots low on the front plate
	if (p.face == 'front' && p.y < 32.0 && p.y > 30.4 && Math.abs(Math.abs(p.x) - 0.9) < 0.6 && (p.i + p.j) % 2 == 0) return '#2a2730'
	return kit.mix(WHITE, '#d7d1c4', kit.noise(p.x, p.y, p.z, 2.5, 5) * 0.8)
}, { noise: 0.03, rim: 0.1 })

// ---------------------------------------------------------------------------------------------- bones
const root = kit.bone('root', [0, 0, 0])

// ---------------------------------------------------------------------------------------------- legs
kit.sides((s, side) => {
	const X = s * 2.8
	const leg = purple([X], 0.2)
	const thigh = kit.bone(`leg_${side}`, [s * 2.625, 17, 0], root)
	kit.ball(thigh, 'hip', [X, 16.8, 0], [1.4, 1.3, 1.4], limb, { slices: 3 })
	lib.seg(thigh, 'thigh', leg, [X, 16.8, 0], [X, 9.2, -0.8], [2.3, 2.4], [1.5, 1.6], { steps: 3, curve: 0.3 })
	const shin = kit.bone(`leg_${side}_lower`, [s * 2.875, 9.01, -0.77], thigh)
	kit.ball(shin, 'knee', [X, 9.1, -1.0], [1.1, 1.2, 1.1], bone, { slices: 3 })
	lib.seg(shin, 'shin', leg, [X, 9.1, -0.8], [X, 1.6, -0.2], [1.5, 1.6], [1.0, 1.1], { steps: 3, curve: 0.2 })
	kit.ball(shin, 'ankle', [X, 1.4, -0.2], [0.9, 0.8, 0.9], limb, { slices: 3 })
	// skeletal feet: three long thin toes and a heel spur
	for (const t of [-0.75, 0, 0.75]) {
		const toe = kit.arc(shin, `toe_${t}`, limb, { at: [X + t * 0.8, 0.8, -0.6], plane: 'yz', angle: 100, bend: 3, count: 2, len: 1.7, size: [0.55, 0.55], size_end: [0.45, 0.45] })
		kit.arc(shin, `toe_claw_${t}`, claw, { at: toe.at, plane: 'yz', angle: 105, bend: 28, count: 2, len: 0.7, size: [0.4, 0.4], size_end: [0.2, 0.2] })
	}
	kit.arc(shin, 'heel', claw, { at: [X, 0.9, 0.3], plane: 'yz', angle: -110, bend: -15, count: 2, len: 0.9, size: [0.5, 0.5], size_end: [0.25, 0.25] })
})

// ---------------------------------------------------------------------------------------------- torso
const body = kit.bone('body', [0, 17, 0], root)
kit.round(body, 'pelvis', [-3.3, 15.6, -1.8], [3.3, 18.6, 1.8], skin, { bevel: 0.8 })
kit.taper(body, 'waist', skin, { a: [0, 18.4, 0.1], b: [0, 21.8, 0], ra: [4.6, 2.8], rb: [6.8, 3.6], steps: 3, bevel: 0.6 })
for (let i = 0; i < 4; i++) kit.box(body, `vertebra_${i}`, [-0.45, 18.4 + i * 1.0, 1.6], [0.45, 19.0 + i * 1.0, 2.3], bone)
// the chest, built around a real hole
kit.sides((s) => kit.round(body, `chest_${s}`, [s * 1.2, 21.6, -2.3], [s * 4.8, 27.6, 2.2], skin, { bevel: [1.0, 0.9, 0.9] }))
kit.box(body, 'chest_top', [-1.2, 25.9, -2.0], [1.2, 27.6, 1.9], skin, { hide: ['left', 'right'] })
kit.box(body, 'chest_bottom', [-1.2, 21.6, -2.0], [1.2, 23.1, 1.9], skin, { hide: ['left', 'right'] })
for (const [z0, z1] of [[-2.75, -2.35], [2.15, 2.55]]) {
	kit.box(body, 'rim_top', [-1.6, 25.9, z0], [1.6, 26.3, z1], bone)
	kit.box(body, 'rim_bottom', [-1.6, 22.7, z0], [1.6, 23.1, z1], bone)
	kit.box(body, 'rim_left', [1.2, 23.1, z0], [1.6, 25.9, z1], bone)
	kit.box(body, 'rim_right', [-1.6, 23.1, z0], [-1.2, 25.9, z1], bone)
}
// chest armour: overlapping plates on each side of the hole, a plate over the breastbone, a collar
kit.sides((s) => {
	for (let i = 0; i < 3; i++) {
		const y = 27.3 - i * 1.75
		kit.round(body, `breast_${s}_${i}`, [s * 1.9, y - 1.6, -3.0 + i * 0.05], [s * (4.9 - i * 0.35), y, -2.2], armour, { bevel: 0.35, rot: [8, 0, s * -6], pivot: [s * 1.9, y, -2.6] })
	}
	kit.ball(body, `shoulder_cap_${s}`, [s * 5.4, 27.3, 0.1], [1.4, 1.0, 1.6], bone, { slices: 3, flat: 0.35 })
})
kit.round(body, 'collar', [-3.2, 27.4, -2.3], [3.2, 28.4, 2.1], bone, { bevel: 0.45 })
kit.round(body, 'neck', [-1.2, 27.9, -1.2], [1.2, 30.0, 1.1], limb, { bevel: 0.4, axes: 'xz' })

// ---------------------------------------------------------------------------------------------- arms
kit.sides((s, side) => {
	const upper = kit.bone(`arm_${side}`, [s * 5.75, 26.86, 0.22], body)
	kit.ball(upper, 'shoulder', [s * 6.0, 26.6, 0.2], [1.1, 1.1, 1.1], limb, { slices: 3 })
	kit.taper(upper, 'humerus', limb, { a: [s * 6.2, 26.4, 0.2], b: [s * 6.75, 20.2, 0.6], ra: [1.3, 1.4], rb: [1.0, 1.1], steps: 2, bevel: 0.3, curve: 0.25 })
	const lower = kit.bone(`arm_${side}_lower`, [s * 6.75, 19.72, 0.66], upper)
	kit.ball(lower, 'elbow', [s * 6.75, 19.8, 0.8], [0.9, 0.9, 0.9], bone, { slices: 3 })
	// two thin forearm bones side by side
	for (const t of [-0.35, 0.35]) kit.taper(lower, `forearm_${t}`, limb, { a: [s * 6.75, 19.6, 0.6 + t], b: [s * 6.9, 14.2, 0.2 + t], ra: [0.75, 0.7], rb: [0.6, 0.6], steps: 2 })
	kit.ball(lower, 'wrist', [s * 6.9, 13.9, 0.2], [0.85, 0.75, 0.95], bone, { slices: 3 })
	kit.round(lower, 'palm', [s * 6.9 - 0.7, 11.8, -0.9], [s * 6.9 + 0.7, 13.6, 1.3], limb, { bevel: 0.3 })
	// four long jointed fingers ending in hooked claws: the long reach
	for (const [t, n] of [[-0.75, 3], [-0.25, 4], [0.25, 4], [0.75, 3]]) {
		const f = kit.arc(lower, `finger_${t}`, limb, { at: [s * 6.9, 12.1, 0.2 + t * 1.1], plane: 'yz', angle: 176, bend: 2, count: n, len: 1.5, size: [0.45, 0.45], size_end: [0.35, 0.35] })
		kit.arc(lower, `claw_${t}`, claw, { at: f.at, plane: 'yz', angle: f.angle, bend: 14, count: 3, len: 1.1, size: [0.35, 0.5], size_end: [0.15, 0.2] })
	}
	kit.arc(lower, 'thumb', limb, { at: [s * 6.9, 12.6, -0.9], plane: 'yz', angle: 150, bend: 10, count: 2, len: 1.2, size: [0.45, 0.45], size_end: [0.3, 0.3] })
})

// ---------------------------------------------------------------------------------------------- helm
const head = kit.bone('head', [0, 28.39, 0], body)
kit.ball(head, 'dome', [0, 32.3, 0.3], [2.7, 3.1, 2.8], helm, { slices: 5, flat: 0.3 })
// the front plate folds to a ridge down the middle of the face
kit.sides((s) => kit.round(head, `visor_${s}`, [s * 0.05, 29.9, -3.3], [s * 2.6, 34.6, -2.4], helm, { bevel: [0.3, 0.4, 0.2], rot: [0, s * -18, 0], pivot: [0, 32, -3.0] }))
kit.box(head, 'visor_ridge', [-0.3, 29.9, -3.65], [0.3, 34.9, -3.0], bone)
kit.box(head, 'eye_slit', [-2.3, 32.6, -3.75], [2.3, 33.2, -3.15], slit, { hide: ['back'] })
kit.box(head, 'brow_band', [-2.7, 33.3, -3.5], [2.7, 33.9, -2.2], bone, { rot: [4, 0, 0], pivot: [0, 33.6, -3] })
lib.seg(head, 'crest', bone, [0, 35.6, -2.4], [0, 35.0, 3.0], [0.6, 1.4], [0.4, 0.8], { steps: 3, bevel: 0 })
kit.sides((s) => kit.round(head, `cheek_guard_${s}`, [s * 2.1, 29.6, -2.6], [s * 2.9, 32.6, 1.4], helm, { bevel: 0.25 }))
// the long tail from the back of the helm, down to the ground behind, ending in a claw
const tail = kit.bone('mask_tail', [0, 32.4, 2.8], head)
kit.ball(tail, 'tail_root', [0, 32.4, 2.9], [1.2, 1.2, 0.9], bone, { slices: 3 })
const ringed = lib.plates(WHITE, { axis: 'y', period: 1.6, width: 0.3, seam: '#8c877c' })
const end = kit.arc(tail, 'tail', ringed, { at: [0, 32.4, 2.9], plane: 'yz', angle: -112, bend: (k) => k < 7 ? -6 : k < 11 ? 4 : 12, count: 14, len: 2.4, size: [1.7, 1.7], size_end: [0.7, 0.7] })
for (const [t, a] of [[-0.45, -30], [0, 0], [0.45, 30]]) {
	const c = kit.bone(`mask_tail_claw_${t}`, end.at, tail, [0, 0, a])
	kit.arc(c, 'claw', claw, { at: end.at, plane: 'yz', angle: end.angle, bend: 24, count: 3, len: 1.3, size: [0.7, 0.8], size_end: [0.25, 0.3] })
}

const jaw = kit.bone('jaw', [0, 29.512, -0.968], head)
// the chin guard of the helm, which drops open with the jaw
kit.round(jaw, 'bevor', [-2.4, 28.4, -3.3], [2.4, 30.0, 0.6], helm, { bevel: [0.5, 0.4, 0.5] })
kit.box(jaw, 'bevor_ridge', [-0.3, 28.4, -3.6], [0.3, 30.0, -3.1], bone)
kit.locator('cero_origin', jaw, [0, 28.951, -13.31])
kit.bone('cero', [0, 28.951, -13.31], jaw)

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish()
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
