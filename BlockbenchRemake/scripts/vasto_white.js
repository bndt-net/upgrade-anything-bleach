// White (Vasto Lorde), remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\vasto_white.js
//
// Design/HollowRoster.md: "Humanoid. Black armoured body, white horned mask, blade arm, hole in chest."
// Matched to BlockbenchRemake/references.md: almost completely black; a white skull mask with narrow slanted
// eye slits, a toothed jaw, a forehead ridge and two long horns that leave the sides of the head and point
// forward; light, white hair down to the middle of the back; a Hollow hole in the upper chest that is red and
// filled in; a bone blade in place of BOTH forearms. Bones and pivots are those of the mod's current model, so
// its animations fit; horn_left, horn_right, blade_left and the hair bones are new.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)

kit.start('vasto_white', { px: 2 })

// ---------------------------------------------------------------------------------------------- materials
const plates = (p) => {
	// hide in overlapping plates: a dark seam every few units, a soft sheen on each plate's upper part
	const band = ((p.y + kit.noise(p.x, 0, p.z, 5, 3) * 1.2) % 2.4 + 2.4) % 2.4
	let c = '#1f1e27'
	if (band < 0.3) c = '#0b0a0f'
	else if (band > 1.7) c = '#2c2a36'
	if (kit.noise(p.x, p.y, p.z, 2.5, 11) > 0.7) c = kit.scale(c, 1.18)
	return c
}
const hide = kit.surface(plates, { noise: 0.04, rim: 0.14, shade: (p) => 0.86 + Math.min(0.2, p.y / 120) })
const bone = kit.surface('#ece8dd', { noise: 0.03, rim: 0.09, shade: (p) => 1 - 0.1 * kit.noise(p.x, p.y, p.z, 3, 5) })
const teeth = kit.surface('#f8f5ec', { noise: 0.02, rim: 0 })
const hair = kit.surface((p) => kit.mix('#fbfaf6', '#d9d6cf', kit.noise(p.x * 3, p.y * 0.4, p.z * 3, 1.5, 21)), { noise: 0.02, rim: 0.05 })
const filled = kit.surface((p) => {
	const d = Math.hypot(p.x, p.y - 22.0)
	return { c: kit.mix('#c2182a', '#5e0a14', Math.min(1, d / 1.7)), glow: d < 0.9 }
}, { noise: 0, rim: 0 })
const dark = kit.surface('#07050a', { noise: 0, rim: 0 })
const blade_paint = kit.surface((p) => (p.face == 'left' || p.face == 'right') && p.i <= 1 ? '#ffffff' : kit.mix('#e9e4d6', '#cfc8b6', kit.noise(p.x, p.y, p.z, 3, 9)), { noise: 0.02, rim: 0.05 })
const eye = (s) => kit.surface((p) => {
	if (p.face != 'front') return '#07050a'
	const d = Math.abs(p.x - s * 1.35)
	return d < 0.3 ? { c: '#ffd23a', glow: true } : d < 0.55 ? { c: '#a8780f', glow: true } : '#07050a'
}, { noise: 0, rim: 0 })

// ---------------------------------------------------------------------------------------------- bones
const root = kit.bone('root', [0, 0, 0])
const body = kit.bone('body', [0, 14.04, 0], root)

// ---------------------------------------------------------------------------------------------- legs
kit.sides((s, side) => {
	const thigh = kit.bone(`leg_${side}`, [s * 2.5121, 14.04, 0], root)
	kit.taper(thigh, 'thigh', hide, { a: [s * 2.6, 14.4, 0], b: [s * 2.4, 7.6, -0.3], ra: [4.0, 4.3], rb: [3.1, 3.3], steps: 3, bevel: 0.8, curve: 0.35 })
	const shin = kit.bone(`leg_${side}_lower`, [s * 2.3599, 7.74, -0.35], thigh)
	kit.ball(shin, 'knee', [s * 2.4, 7.9, -1.7], [1.35, 1.3, 1.0], hide, { slices: 3 })
	kit.taper(shin, 'shin', hide, { a: [s * 2.4, 7.9, -0.1], b: [s * 2.3, 2.0, 0.25], ra: [3.0, 3.2], rb: [2.2, 2.4], steps: 3, bevel: 0.6, curve: 0.45 })
	kit.round(shin, 'foot', [s * 2.3 - 1.35, 0, -3.5], [s * 2.3 + 1.35, 2.1, 1.7], hide, { bevel: [0.5, 0.6, 0.7] })
	for (const t of [-0.85, 0, 0.85]) {
		kit.arc(shin, `toe_${t}`, bone, { at: [s * 2.3 + t, 0.9, -3.3], plane: 'yz', angle: 100, bend: 28, count: 2, len: 1.0, size: [0.55, 0.6], size_end: [0.3, 0.3] })
	}
})

// ---------------------------------------------------------------------------------------------- torso
kit.round(body, 'pelvis', [-4.1, 13.0, -2.3], [4.1, 16.2, 2.3], hide, { bevel: 0.9 })
kit.taper(body, 'waist', hide, { a: [0, 16.2, 0], b: [0, 19.2, -0.1], ra: [6.2, 3.8], rb: [8.4, 4.8], steps: 2, bevel: 0.9 })
for (let i = 0; i < 3; i++) kit.box(body, `ab_${i}`, [-2.3 + i * 0.25, 16.5 + i * 0.95, -2.75 + i * 0.12], [2.3 - i * 0.25, 16.9 + i * 0.95, -1.5], kit.surface('#33313f', { noise: 0.03, rim: 0.1 }), { hide: ['back'] })
// the chest is built around a real hole
kit.sides((s) => kit.round(body, `chest_${s}`, [s * 1.3, 19.2, -3.0], [s * 5.5, 24.7, 2.8], hide, { bevel: [1.0, 0.9, 0.9] }))
kit.box(body, 'chest_top', [-1.3, 23.3, -2.6], [1.3, 24.7, 2.4], hide, { hide: ['left', 'right'] })
kit.box(body, 'chest_bottom', [-1.3, 19.2, -2.6], [1.3, 20.6, 2.4], hide, { hide: ['left', 'right'] })
// the hole is filled in, red, and shows on the chest and on the back
kit.box(body, 'hole', [-1.3, 20.6, -2.85], [1.3, 23.3, 2.65], filled, { hide: ['left', 'right', 'up', 'down'] })
kit.round(body, 'neck', [-1.4, 24.5, -1.4], [1.4, 26.0, 1.3], hide, { bevel: 0.4, axes: 'xz' })

// ---------------------------------------------------------------------------------------------- arms
kit.sides((s, side) => {
	const upper = kit.bone(`arm_${side}`, [s * 6.2422, 22.5, 0], body)
	kit.ball(upper, 'shoulder', [s * 6.6, 23.5, 0], [1.9, 1.5, 2.0], hide, { slices: 3, flat: 0.35 })
	kit.taper(upper, 'upper', hide, { a: [s * 6.6, 22.8, 0], b: [s * 7.0, 18.2, 0.3], ra: [2.8, 2.9], rb: [2.3, 2.4], steps: 2, bevel: 0.6, curve: 0.3 })
	const lower = kit.bone(`arm_${side}_lower`, [s * 7.0035, 18.36, 0.35], upper)
	kit.taper(lower, 'forearm', hide, { a: [s * 7.0, 18.5, 0.3], b: [s * 7.3, 13.4, -0.2], ra: [2.4, 2.5], rb: [1.9, 2.0], steps: 3, bevel: 0.5, curve: 0.35 })
	// each forearm grows into a blade; the right one sits on the mod's `blade` bone, the left on a new one
	kit.round(lower, 'guard', [s * 7.3 - 1.3, 13.0, -1.6], [s * 7.3 + 1.3, 14.2, 1.1], bone, { bevel: 0.4 })
	const blade = kit.bone(side == 'right' ? 'blade' : 'blade_left', [s * 7.4603, 14.67, -0.28], lower)
	const end = kit.arc(blade, 'blade', blade_paint, { at: [s * 7.5, 16.6, -1.0], plane: 'yz', angle: 173, bend: -1, count: 5, len: 2.9, size: [0.5, 2.3], size_end: [0.4, 1.0], overlap: 0.2 })
	kit.arc(blade, 'tip', blade_paint, { at: end.at, plane: 'yz', angle: end.angle, bend: 0, count: 2, len: 1.1, size: [0.35, 0.7], size_end: [0.25, 0.3], overlap: 0.2 })
})

// ---------------------------------------------------------------------------------------------- mask
const head = kit.bone('head', [0, 23.4, 0], body)
kit.ball(head, 'skull', [0, 27.9, -0.1], [2.9, 2.9, 3.1], bone, { slices: 5, flat: 0.3 })
kit.box(head, 'brow', [-2.6, 28.3, -3.5], [2.6, 29.0, -2.7], bone, { rot: [14, 0, 0], pivot: [0, 28.6, -3.1] })
kit.box(head, 'ridge', [-0.4, 28.7, -3.55], [0.4, 30.6, -2.6], bone, { rot: [-16, 0, 0], pivot: [0, 28.7, -3.0] })
kit.sides((s) => kit.box(head, `eye_${s}`, [s * 0.45, 27.35, -3.32], [s * 2.35, 27.95, -2.9], eye(s), { rot: [0, 0, s * 13], pivot: [s * 1.4, 27.65, -3.1], hide: ['back'] }))
kit.sides((s) => kit.box(head, `cheek_${s}`, [s * 1.7, 25.9, -3.3], [s * 2.7, 27.2, -1.2], bone, { rot: [0, 0, s * 10], pivot: [s * 2.2, 26.5, -2] }))
kit.round(head, 'muzzle', [-1.8, 25.7, -3.75], [1.8, 27.1, -1.5], bone, { bevel: 0.45 })
kit.box(head, 'mouth', [-1.5, 25.25, -3.5], [1.5, 25.75, -1.6], dark)
for (let i = 0; i < 6; i++) kit.box(head, `tooth_up_${i}`, [-1.5 + i * 0.52, 25.2, -3.72], [-1.1 + i * 0.52, 25.75, -3.42], teeth)
const jaw = kit.bone('jaw', [0, 26.1945, -0.322], head)
kit.round(jaw, 'jaw', [-1.65, 24.35, -3.5], [1.65, 25.25, -0.9], bone, { bevel: 0.4 })
for (let i = 0; i < 5; i++) kit.box(jaw, `tooth_low_${i}`, [-1.24 + i * 0.52, 25.2, -3.47], [-0.84 + i * 0.52, 25.6, -3.2], teeth)
kit.locator('cero_origin', jaw, [0, 26.2, -4.2])
kit.bone('cero', [0, 26.1945, -6.44], jaw)
// horns: each sits on a bone that leans outward, and curls forward in that bone's own plane
kit.sides((s, side) => {
	const horn = kit.bone(`horn_${side}`, [s * 2.3, 28.7, -0.4], head, [0, 0, s * 38])
	kit.arc(horn, 'horn', bone, { at: [s * 2.3, 28.5, -0.4], plane: 'yz', angle: 8, bend: 24, count: 5, len: 1.7, size: [1.35, 1.35], size_end: [0.35, 0.35] })
})

// hair: white, from the back of the skull down to the middle of the back, in locks on two bones
const hair_top = kit.bone('hair', [0, 29.6, 2.2], head)
const hair_low = kit.bone('hair_lower', [0, 24.4, 3.4], hair_top)
kit.box(hair_top, 'hair_cap', [-2.5, 28.6, 0.4], [2.5, 30.95, 3.2], hair, { hide: ['front', 'down'] })
for (let i = 0; i < 7; i++) {
	const x = -2.4 + i * 0.8, long = 1 - Math.abs(i - 3) * 0.08
	const mid = kit.arc(hair_top, `lock_${i}`, hair, { at: [x, 30.4 - Math.abs(i - 3) * 0.25, 2.5], plane: 'yz', angle: -152, bend: -9, count: 3, len: 2.3, size: [0.86, 0.9], size_end: [0.82, 0.7] })
	kit.arc(hair_low, `lock_low_${i}`, hair, { at: mid.at, plane: 'yz', angle: mid.angle, bend: 3, count: 3, len: 2.2 * long, size: [0.82, 0.7], size_end: [0.74, 0.5] })
}
kit.sides((s) => kit.arc(hair_top, `side_lock_${s}`, hair, { at: [s * 2.75, 29.4, 0.6], plane: 'yz', angle: -170, bend: -3, count: 3, len: 2.0, size: [0.6, 1.4], size_end: [0.4, 0.5] }))

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish()
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
