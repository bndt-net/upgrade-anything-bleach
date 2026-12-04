// Ulquiorra (Vasto Lorde: Resurreccion Segunda Etapa), remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\vasto_ulquiorra.js
//
// Design/HollowRoster.md: "Winged humanoid. All-white body, black bat wings, mouthless mask."
// A lean, human-proportioned figure, chalk white and smooth all over, with a small Hollow hole at the base of
// the throat and clawed feet. The head is a full white mask: mouthless, large green eyes with dark lids and dark
// tear lines down the cheeks, a line up the middle that splits into three over the top, and two long horns from
// the sides of the head at ear level. Two great black bat wings from the lower back, each an arm bone to a wrist
// with a hook claw, then four finger bones with scalloped membrane between them. Bones and pivots are those of
// the mod's current model (no jaw: the face has no mouth), except the wing roots, see below.
// Corrected 2026-12-04 to BlockbenchRemake/references.md: a full white mask over the whole head (no hair) with a
// line up the middle that splits into three over the top, horns from the sides of the head at ear level, an
// all-white body (no fur), and the wings mounted on the LOWER back (wing_left/right pivots moved down from
// y 21.648 to 16.2). The tail_1..8 and hair_1..3 bones are kept without cubes so the animations still load.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const lib = require(path.resolve('BlockbenchRemake/scripts/lib_vasto.js'))(kit)

kit.start('vasto_ulquiorra', { px: 2 })

// ---------------------------------------------------------------------------------------------- materials
const WHITE = '#f1f0ec'
const white = kit.surface((p) => kit.mix(WHITE, '#d6d6d2', kit.noise(p.x, p.y, p.z, 3, 2) * 0.8), { noise: 0.015, rim: 0.12, shade: (p) => 0.9 + Math.min(0.1, p.y / 300) })
const white_dk = kit.surface('#cfcfcb', { noise: 0.02, rim: 0.08 })
const black = kit.surface((p) => kit.mix('#111114', '#26262c', kit.noise(p.x, p.y, p.z, 2, 4)), { noise: 0.04, rim: 0.12 })
const fur = kit.surface((p) => {
	const n = kit.noise(p.x * 3, p.y * 0.8, p.z * 3, 1, 9)
	return n < 0.35 ? '#060607' : n > 0.7 ? '#33333b' : '#17171b'
}, { noise: 0.08, rim: 0.1 })
const membrane = kit.surface((p) => {
	// thin dark skin with faint veins
	const v = kit.noise(p.x * 1.5, p.y * 1.5, p.z, 1.5, 12)
	return v > 0.62 && v < 0.67 ? '#2b2733' : '#0f0e13'
}, { noise: 0.03, rim: 0.05 })
const wingbone = kit.surface('#2e2d35', { noise: 0.03, rim: 0.12 })
const claw = kit.surface('#e9e8e2', { noise: 0.02, rim: 0.05 })
const hair = kit.surface((p) => kit.noise(p.x * 3, p.y * 0.25, p.z * 3, 1.1, 6) > 0.6 ? '#2a2a33' : '#0b0b0e', { noise: 0.03, rim: 0.1 })
const hole = kit.surface('#050507', { noise: 0, rim: 0 })
// the line up the middle of the mask that splits into three over the top of the head
const maskLine = (p) => {
	if (p.y < 26.75 || p.face == 'down' || p.face == 'back') return false
	if (p.z < -0.6) return Math.abs(p.x) < 0.14 && (p.face == 'front' || p.face == 'up')
	return [-1, 0, 1].some(k => Math.abs(p.x - k * (p.z + 0.6) * 0.6) < 0.14) && (p.face == 'up' || p.y > 27.6)
}
const mask = kit.surface((p) => maskLine(p) ? '#1b1b20' : kit.mix(WHITE, '#d6d6d2', kit.noise(p.x, p.y, p.z, 3, 2) * 0.8), { noise: 0.015, rim: 0.12 })
const face = kit.surface((p) => {
	if (maskLine(p)) return '#1b1b20'
	if (p.face != 'front') return WHITE
	for (const s of [-1, 1]) {
		const dx = p.x - s * 1.0, dy = p.y - 25.95
		// an almond eye: a dark upper lid line, white, a green iris
		if (Math.abs(dx) < 0.6 && dy >= 0.25 && dy < 0.5) return '#0c0c10'
		if (Math.abs(dx) < 0.6 && Math.abs(dy) < 0.25) return Math.abs(dx) < 0.3 ? { c: '#38e07a', glow: true } : '#fbfbf7'
		// the tear line: from under the eye straight down the cheek
		if (Math.abs(p.x - s * 1.0) < 0.15 && dy <= -0.25 && dy > -2.2) return '#1d5a3a'
	}
	return kit.mix(WHITE, '#e0e0dc', kit.noise(p.x, p.y, 0, 2, 1))
}, { noise: 0.01, rim: 0.06 })

// ---------------------------------------------------------------------------------------------- bones
const root = kit.bone('root', [0, 0, 0])
const body = kit.bone('body', [0, 13.728, 0], root)

// ---------------------------------------------------------------------------------------------- legs
kit.sides((s, side) => {
	const thigh = kit.bone(`leg_${side}`, [s * 2.145, 13.728, 0], root)
	kit.taper(thigh, 'thigh', white, { a: [s * 2.15, 14.3, 0], b: [s * 2.0, 7.5, -0.3], ra: [3.1, 3.3], rb: [2.3, 2.5], steps: 3, bevel: 0.6, curve: 0.3 })
	const shin = kit.bone(`leg_${side}_lower`, [s * 2.015, 7.568, -0.325], thigh)
	kit.ball(shin, 'knee', [s * 2.0, 7.6, -0.6], [1.25, 1.1, 1.25], white, { slices: 3 })
	kit.taper(shin, 'shin', white, { a: [s * 2.0, 7.2, -0.2], b: [s * 2.0, 1.6, 0.1], ra: [2.5, 2.6], rb: [1.7, 1.8], steps: 3, bevel: 0.45, curve: 0.35 })
	kit.round(shin, 'foot', [s * 2.0 - 1.1, 0, -2.4], [s * 2.0 + 1.1, 1.3, 1.1], white, { bevel: [0.35, 0.3, 0.4] })
	for (const t of [-0.75, 0, 0.75]) {
		kit.arc(shin, `toe_${t}`, white, { at: [s * 2.0 + t, 0.45, -2.2], plane: 'yz', angle: 92, bend: 0, count: 1, len: 1.2, size: [0.55, 0.6] })
		kit.arc(shin, `claw_${t}`, claw, { at: [s * 2.0 + t, 0.5, -3.3], plane: 'yz', angle: 110, bend: 30, count: 2, len: 0.75, size: [0.45, 0.5], size_end: [0.2, 0.22] })
	}
	kit.arc(shin, 'spur', claw, { at: [s * 2.0, 0.7, 1.1], plane: 'yz', angle: -120, bend: -25, count: 2, len: 0.7, size: [0.45, 0.45], size_end: [0.2, 0.2] })
})

// ---------------------------------------------------------------------------------------------- torso
kit.round(body, 'pelvis', [-3.6, 12.4, -1.9], [3.6, 15.0, 1.9], white, { bevel: [0.8, 0.6, 0.7] })
kit.taper(body, 'waist', white, { a: [0, 14.8, 0], b: [0, 17.6, -0.1], ra: [5.0, 3.1], rb: [6.0, 3.6], steps: 3, bevel: 0.8 })
kit.round(body, 'chest', [-3.8, 17.4, -2.15], [3.8, 21.4, 2.05], white, { bevel: [1.0, 0.7, 0.9] })
kit.sides((s) => kit.box(body, `pec_${s}`, [s * 0.25, 19.2, -2.4], [s * 3.1, 21.0, -1.7], white, { rot: [8, 0, 0], pivot: [s * 2, 21, -2.2] }))
for (let i = 0; i < 3; i++) kit.box(body, `ab_${i}`, [-1.9 + i * 0.2, 15.3 + i * 0.95, -2.12 + i * 0.12], [1.9 - i * 0.2, 15.95 + i * 0.95, -1.4], white_dk, { hide: ['back'] })
kit.round(body, 'shoulders', [-4.8, 20.6, -1.6], [4.8, 22.2, 1.6], white, { bevel: [1.1, 0.6, 0.7] })
// the neck with the hole through its base
kit.sides((s) => kit.box(body, `neck_${s}`, [s * 0.55, 21.3, -1.3], [s * 1.5, 24.0, 1.3], white))
kit.box(body, 'neck_back', [-0.55, 21.3, 0.6], [0.55, 24.0, 1.3], white, { hide: ['left', 'right'] })
kit.box(body, 'neck_top', [-0.55, 23.0, -1.3], [0.55, 24.0, 0.6], white, { hide: ['left', 'right', 'back'] })
kit.box(body, 'hole_back', [-0.55, 21.9, 0.55], [0.55, 23.0, 0.6], hole, { hide: ['back', 'left', 'right', 'up', 'down'] })

// ---------------------------------------------------------------------------------------------- arms
kit.sides((s, side) => {
	const upper = kit.bone(`arm_${side}`, [s * 5.33, 22, 0], body)
	kit.ball(upper, 'shoulder', [s * 5.4, 21.5, 0], [1.4, 1.3, 1.4], white, { slices: 3 })
	kit.taper(upper, 'upper', white, { a: [s * 5.55, 21.2, 0], b: [s * 5.95, 17.7, 0.3], ra: [2.2, 2.3], rb: [1.8, 1.9], steps: 2, bevel: 0.45, curve: 0.25 })
	const lower = kit.bone(`arm_${side}_lower`, [s * 5.98, 17.952, 0.325], upper)
	kit.taper(lower, 'forearm', white, { a: [s * 6.0, 18.2, 0.3], b: [s * 6.4, 12.6, -0.1], ra: [1.9, 2.0], rb: [1.4, 1.5], steps: 3, bevel: 0.4, curve: 0.25 })
	lib.hand(lower, 'hand', s, [s * 6.45, 12.7, -0.1], white, { size: [1.5, 1.3, 1.1], finger: [0.75, 0.38], nail: black })
	if (side == 'right') {
		kit.locator('cero_origin', lower, [-6.565, 10.56, -1.04])
		kit.bone('cero', [-6.565, 10.56, -1.04], lower)
	}
})

// ---------------------------------------------------------------------------------------------- head
const head = kit.bone('head', [0, 22.88, 0], body)
kit.round(head, 'face', [-2.3, 23.4, -2.45], [2.3, 27.6, 2.0], face, { bevel: [0.45, 0.6, 0.5] })
kit.taper(head, 'chin', white, { a: [0, 23.6, -1.0], b: [0, 22.9, -1.1], ra: [2.6, 2.4], rb: [1.3, 1.6], steps: 2 })
kit.box(head, 'nose', [-0.25, 24.9, -2.62], [0.25, 25.6, -2.35], mask, { hide: ['back'] })
kit.sides((s) => kit.box(head, `brow_${s}`, [s * 0.3, 26.45, -2.65], [s * 1.95, 26.7, -2.3], white_dk, { rot: [0, 0, s * -8], pivot: [s * 1, 26.55, -2.4], hide: ['back'] }))
// the mask is the whole head: the face, a smooth dome over the top and back, cheek plates over the ears,
// and two long horns from the sides of the head at ear level, sweeping out and up and leaning back
kit.ball(head, 'dome', [0, 27.5, 0.2], [2.55, 1.45, 2.6], mask, { slices: 3, flat: 0.3 })
kit.round(head, 'mask_back', [-2.15, 23.6, 0.3], [2.15, 27.3, 2.45], mask, { bevel: [0.5, 0.4, 0.5] })
kit.sides((s, side) => {
	kit.round(head, `ear_plate_${side}`, [s * 2.2, 24.3, -1.0], [s * 2.7, 26.9, 1.4], mask, { bevel: [0.15, 0.4, 0.4] })
	const horn = kit.bone(`horn_${side}`, [s * 2.6, 25.8, 0.2], head, [-22, 0, 0])
	kit.arc(horn, 'horn', white, { at: [s * 2.5, 25.8, 0.2], plane: 'xy', angle: s * 82, bend: s * -15, count: 7, len: 1.55, size: [1.3, 1.2], size_end: [0.3, 0.3], overlap: 0.25 })
})
// the rig's hair bones are kept, empty: the Hollow form has no hair
const hair_1 = kit.bone('hair_1', [0, 25.916, 2.99], head)
const hair_2 = kit.bone('hair_2', [0, 22.6776, 4.0365], hair_1)
kit.bone('hair_3', [0, 19.4392, 4.3355], hair_2)

// ---------------------------------------------------------------------------------------------- tail
const tail_pivots = [[0, 14.608, 2.34], [0, 12.5923, 5.5946], [0, 10.362, 8.4622], [0, 8.0987, 11.1287], [0, 5.984, 13.78], [0, 4.1993, 16.6019], [0, 2.926, 19.7803], [0, 2.3457, 23.501]]
let parent = body
// the rig's tail bones are kept, empty: the Hollow form has no tail
tail_pivots.forEach((P, k) => { parent = kit.bone(`tail_${k + 1}`, P, parent) })

// ---------------------------------------------------------------------------------------------- wings
// in the wing bones' own frame (before their rest turn): the left wing lies in the plane z = 3, from the back
// toward +X. Membrane is a row of thin strips between a top line and a scalloped trailing edge.
const lerp = (a, b, t) => a + (b - a) * t
function edgeY(points, x) {
	// a scalloped edge through the points (sorted by x): straight between them, raised in the middle of each span
	for (let k = 0; k < points.length - 1; k++) {
		const [x0, y0] = points[k], [x1, y1] = points[k + 1]
		if (x >= x0 && x <= x1) { const t = (x - x0) / (x1 - x0); return lerp(y0, y1, t) + 1.3 * Math.sin(Math.PI * t) }
	}
	return points[points.length - 1][1]
}
function membraneStrips(b, name, s, x0, x1, top, bottom, z) {
	const n = Math.round((x1 - x0) / 1.0)
	for (let k = 0; k < n; k++) {
		const a = x0 + (x1 - x0) * k / n, c = x0 + (x1 - x0) * (k + 1) / n, m = (a + c) / 2
		const y1 = top(m), y0 = bottom(m)
		if (y1 - y0 < 0.3) continue
		kit.box(b, `${name}_${k}`, [s * a, y0, z], [s * c, y1, z + 0.3], membrane)
	}
}
kit.sides((s, side) => {
	// mounted on the lower back: the wing bone's pivot is moved down from 21.648 to the root at 16.2
	const inner = kit.bone(`wing_${side}`, [s * 1.69, 16.2, 2.99], body, [0, s * -26, s * -6])
	const W = [14.7, 27.25], R = [1.9, 16.2]
	kit.round(inner, 'root_socket', [s * 1.1, 15.2, 1.3], [s * 2.7, 17.3, 3.5], white, { bevel: 0.4 })
	// the arm bone along the top
	lib.stick(inner, 'arm', [s * R[0], R[1], 3.15], [s * W[0], W[1], 3.15], wingbone, [1.0, 1.0], [0.75, 0.75], { count: 3 })
	kit.ball(inner, 'root', [s * 1.9, 16.2, 3.15], [0.9, 0.9, 0.9], wingbone, { slices: 3 })
	const innerEdge = [[1.9, 14.4], [14.7, 18.0]]
	membraneStrips(inner, 'skin', s, 2.2, 14.7, (x) => lerp(R[1], W[1], (x - R[0]) / (W[0] - R[0])) - 0.15, (x) => edgeY(innerEdge, x), 3.0)
	const outer = kit.bone(`wing_${side}_outer`, [s * 14.69, 27.248, 3.19], inner, [0, 0, s * -10])
	kit.ball(outer, 'wrist', [s * 14.7, 27.25, 3.2], [0.8, 0.8, 0.8], wingbone, { slices: 3 })
	kit.arc(outer, 'thumb_claw', claw, { at: [s * 14.7, 27.9, 3.2], plane: 'xy', angle: s * -20, bend: s * -40, count: 2, len: 0.9, size: [0.5, 0.5], size_end: [0.2, 0.2] })
	const tips = [[28.6, 31.8], [27.2, 21.6], [22.2, 15.8], [16.4, 16.9]]
	tips.forEach(([x, y], k) => lib.stick(outer, `finger_${k}`, [s * 14.7, 27.25, 3.3], [s * x, y, 3.3], wingbone, [0.65, 0.65], [0.35, 0.35], { count: 3 }))
	// the membrane between the fingers, below the first finger
	const outerEdge = [[14.7, 18.0], [16.4, 16.9], [22.2, 15.8], [27.2, 21.6], [28.6, 31.8]]
	const f1 = (x) => lerp(27.25, 31.8, (x - 14.7) / (28.6 - 14.7)) - 0.15
	membraneStrips(outer, 'skin', s, 14.7, 28.4, f1, (x) => Math.min(edgeY(outerEdge, x), f1(x)), 3.2)
})

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish({ poses: [['move.walk', 0.3], ['move.fly', 0.2], ['attack.cast', 0.5]] })
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
