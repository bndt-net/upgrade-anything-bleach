// Harribel (Vasto Lorde), remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\vasto_harribel.js
//
// Design/HollowRoster.md: "Humanoid. White bone armour, shark-fin shoulder, broad blade arm, blonde hair."
// A sturdy, feminine figure in tan skin and white bone armour: a breastplate shaped over the bust with a row of
// shark teeth along its lower edge, a bare midriff with the Hollow hole low on the belly, a bone belt with a loin
// plate and layered tassets, bare thighs, spiked kneecaps, greaves and pointed sabatons. Shark-fin pauldrons (the
// right one taller). The lower face is hidden by a shark-jaw collar with a row of teeth on its top edge (the jaw
// bone, so it opens). Short messy blonde hair with a fringe over green eyes, side locks over the cheeks and three
// braids down the back. The right forearm is a bone gauntlet that grows a broad shark-fin blade reaching below the
// knee. Bones and pivots are those of the mod's current model; fin_left/fin_right are new and only carry the fins.
// Corrected 2026-12-04 to BlockbenchRemake/references.md: the face and most of the body are white bone (only the
// short blonde hair, three braided locks, aqua-green eyes and a little olive skin show), the mask wraps round the
// head, a very long thin shark tail hangs from the back of the head (new bone shark_tail), spikes on shoulders and
// elbows, grooved leg bone.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const lib = require(path.resolve('BlockbenchRemake/scripts/lib_vasto.js'))(kit)

kit.start('vasto_harribel', { px: 2 })

// ---------------------------------------------------------------------------------------------- materials
const SKIN = '#b39a66', ARMOUR = '#efe9da'
const skin = kit.surface(SKIN, { noise: 0.025, rim: 0.1, shade: (p) => 0.92 + 0.08 * kit.noise(p.x, p.y, p.z, 4, 2) })
const armour = kit.surface((p) => {
	// bone: soft cloudy shading, a fine darker line every few units like growth rings
	const line = lib.band(p.y + kit.noise(p.x, p.y, p.z, 3, 8) * 0.8, 2.2) < 0.1
	return line ? '#cfc6b2' : kit.mix(ARMOUR, '#d9d0bd', kit.noise(p.x, p.y, p.z, 2.5, 4))
}, { noise: 0.02, rim: 0.12 })
const armour_dk = kit.surface('#bdb29b', { noise: 0.03, rim: 0.08 })
// the leg bone: deep grooves running down it
const grooved = kit.surface((p) => {
	const along = p.face == 'front' || p.face == 'back' ? p.x : p.z
	if (p.face != 'up' && p.face != 'down' && lib.band(along + 0.35, 1.1) < 0.22) return '#a99e86'
	return kit.mix(ARMOUR, '#d9d0bd', kit.noise(p.x, p.y, p.z, 2.5, 4))
}, { noise: 0.02, rim: 0.12 })
const teeth = kit.surface('#fbf8f0', { noise: 0.015, rim: 0 })
const dark = kit.surface('#1c120c', { noise: 0, rim: 0 })
const hair = kit.surface((p) => {
	// strands: thin darker lines running down, lighter tips
	const strand = kit.noise(p.x * 3, p.y * 0.3, p.z * 3, 1.2, 6)
	return strand < 0.35 ? '#c99a2c' : strand > 0.7 ? '#fbe7a0' : '#efc95a'
}, { noise: 0.03, rim: 0.12 })
const braid = kit.surface((p) => lib.band(p.y * 1.4 + (p.x + p.z) * 0.9, 1.2) < 0.3 ? '#bf8f26' : '#eec454', { noise: 0.03, rim: 0.05 })
const tie = kit.surface('#8d6b2a', { noise: 0.02, rim: 0 })
const blade_paint = kit.surface((p) => {
	// a pale bone blade with a brighter bevelled edge
	return kit.mix('#ece6d6', '#cbc2ad', kit.noise(p.x, p.y, p.z, 3, 9))
}, { noise: 0.02, rim: 0.08 })
const edge = kit.surface('#ffffff', { noise: 0.01, rim: 0 })
// the face is the mask: white bone with two openings that show olive skin and aqua-green eyes
const face = kit.surface((p) => {
	const bone = kit.mix(ARMOUR, '#d9d0bd', kit.noise(p.x, p.y, p.z, 2.5, 4))
	if (p.face != 'front') return bone
	for (const s of [-1, 1]) {
		const dx = p.x - s * 1.2, dy = p.y - 29.35
		if (Math.abs(dx) < 0.95 && Math.abs(dy) < 0.45) {
			if (Math.abs(dy) < 0.28 && Math.abs(dx - s * 0.05) < 0.3) return { c: '#43e6c8', glow: true }
			if (Math.abs(dy) < 0.28 && Math.abs(dx) < 0.75) return '#f3efe6'
			return dy > 0 ? '#2a2018' : SKIN
		}
		// a groove running back from the outer corner of each eye
		if (Math.abs(dy + 0.1) < 0.12 && dx * s >= 0.95 && dx * s < 1.5) return '#b9af98'
	}
	return bone
}, { noise: 0.02, rim: 0.08 })

// ---------------------------------------------------------------------------------------------- bones
const root = kit.bone('root', [0, 0, 0])
const body = kit.bone('body', [0, 14.734, 0], root)

// ---------------------------------------------------------------------------------------------- legs
kit.sides((s, side) => {
	const thigh = kit.bone(`leg_${side}`, [s * 2.438, 14.734, 0], root)
	kit.taper(thigh, 'thigh', grooved, { a: [s * 2.45, 15.4, 0], b: [s * 2.25, 7.9, -0.3], ra: [4.3, 4.4], rb: [3.0, 3.1], steps: 4, bevel: 0.8, curve: 0.45 })
	const shin = kit.bone(`leg_${side}_lower`, [s * 2.173, 7.95, -0.318], thigh)
	// kneecap with a forward spike
	kit.ball(shin, 'knee', [s * 2.2, 8.0, -1.65], [1.45, 1.25, 0.9], armour, { slices: 3 })
	kit.arc(shin, 'knee_spike', armour, { at: [s * 2.2, 8.2, -2.3], plane: 'yz', angle: 60, bend: 14, count: 3, len: 0.8, size: [1.0, 0.9], size_end: [0.3, 0.3] })
	kit.taper(shin, 'calf', grooved, { a: [s * 2.2, 7.7, 0.1], b: [s * 2.2, 6.2, 0.0], ra: [2.6, 2.6], rb: [2.3, 2.3], steps: 1, bevel: 0.5 })
	// greave with a front ridge
	kit.taper(shin, 'greave', grooved, { a: [s * 2.2, 6.9, -0.25], b: [s * 2.15, 1.8, 0.0], ra: [2.9, 2.9], rb: [2.4, 2.5], steps: 3, bevel: 0.6, curve: 0.3 })
	kit.box(shin, 'greave_ridge', [s * 2.2 - 0.35, 2.4, -1.75], [s * 2.2 + 0.35, 6.7, -1.2], armour_dk, { rot: [-2, 0, 0], pivot: [s * 2.2, 4.5, -1.4] })
	kit.box(shin, 'greave_lip', [s * 2.2 - 1.55, 6.6, -1.8], [s * 2.2 + 1.55, 7.2, 1.5], armour_dk)
	// pointed sabaton: low at the toe, a raised instep
	kit.taper(shin, 'sabaton', armour, { axis: 'z', a: [s * 2.15, 1.05, 1.5], b: [s * 2.15, 0.35, -4.4], ra: [2.6, 2.1], rb: [0.9, 0.7], steps: 5 })
	kit.box(shin, 'sabaton_ridge', [s * 2.15 - 0.3, 1.2, -3.2], [s * 2.15 + 0.3, 1.75, 0.6], armour_dk, { rot: [-9, 0, 0], pivot: [s * 2.15, 1.4, -1.2] })
})

// ---------------------------------------------------------------------------------------------- hips and belt
kit.round(body, 'hips', [-4.4, 13.3, -2.4], [4.4, 15.9, 2.5], armour, { bevel: [0.9, 0.7, 0.9] })
kit.round(body, 'belt', [-4.0, 15.6, -2.55], [4.0, 16.4, 2.65], armour_dk, { bevel: 0.3 })
kit.round(body, 'belt_buckle', [-0.9, 15.4, -2.95], [0.9, 16.6, -2.4], armour_dk, { bevel: 0.25 })
// front and back loin plates
kit.taper(body, 'loin_front', armour, { a: [0, 16.0, -2.7], b: [0, 10.6, -2.85], ra: [3.0, 0.5], rb: [1.6, 0.4], steps: 3 })
kit.box(body, 'loin_front_tip', [-0.45, 10.0, -3.0], [0.45, 10.8, -2.65], armour, { rot: [0, 0, 45], pivot: [0, 10.6, -2.8] })
kit.taper(body, 'loin_back', armour, { a: [0, 16.0, 2.8], b: [0, 11.2, 3.2], ra: [3.6, 0.5], rb: [2.0, 0.4], steps: 3 })
// tassets: two layered plates on each hip, tipped out
kit.sides((s) => {
	for (let k = 0; k < 2; k++) {
		const y1 = 16.0 - k * 1.7, y0 = y1 - 2.6
		kit.round(body, `tasset_${k}`, [s * 3.4, y0, -2.3 + k * 0.2], [s * (4.9 + k * 0.15), y1, 2.2 - k * 0.2], k ? armour_dk : armour, { bevel: [0.2, 0.3, 0.5], rot: [0, 0, s * (14 + k * 6)], pivot: [s * 4.1, y1, 0] })
	}
})

// ---------------------------------------------------------------------------------------------- midriff with the hole
// the hole sits low on the belly: 2.0 wide, 1.7 high, centre y 17.55
kit.sides((s) => kit.round(body, `waist_${s}`, [s * 1.0, 16.2, -2.1], [s * 3.3, 19.8, 2.2], armour, { bevel: [0.7, 0.3, 0.7], axes: 'xz' }))
kit.box(body, 'waist_top', [-1.0, 18.4, -1.9], [1.0, 19.8, 2.0], armour, { hide: ['left', 'right'] })
kit.box(body, 'waist_bottom', [-1.0, 16.2, -1.9], [1.0, 16.7, 2.0], armour, { hide: ['left', 'right'] })
// a little darker skin just inside the hole
kit.box(body, 'hole_shade', [-1.0, 16.7, -1.85], [1.0, 16.75, 1.95], dark, { hide: ['down', 'front', 'back', 'left', 'right'] })
// abdominal shading lines above the hole

// ---------------------------------------------------------------------------------------------- chest
kit.round(body, 'ribs', [-3.9, 19.4, -2.3], [3.9, 21.2, 2.4], armour, { bevel: [0.8, 0.3, 0.7] })
kit.round(body, 'chest', [-4.4, 21.0, -2.5], [4.4, 24.3, 2.6], armour, { bevel: [0.9, 0.6, 0.9] })
kit.sides((s) => kit.ball(body, `bust_${s}`, [s * 1.85, 21.7, -2.45], [1.8, 1.55, 1.0], armour, { slices: 3, axis: 'z', flat: 0.4 }))
kit.box(body, 'cleft', [-0.18, 20.6, -3.25], [0.18, 23.2, -2.6], armour_dk)
// shark teeth pointing down along the breastplate's lower edge
lib.teeth(body, 'chest_tooth', teeth, { x0: -3.5, x1: 3.5, y: 19.55, z: -2.65, count: 7, len: 0.6, depth: 0.35, dir: -1 })
// rib plates on the sides
kit.sides((s) => {
	for (let k = 0; k < 3; k++) kit.box(body, `rib_${k}`, [s * 3.75, 19.6 + k * 1.15, -1.6], [s * 4.25, 20.3 + k * 1.15, 1.6], armour_dk, { rot: [0, 0, s * -10], pivot: [s * 4, 20 + k * 1.15, 0] })
})
// back plate spine ridge
for (let i = 0; i < 5; i++) kit.box(body, `spine_${i}`, [-0.45, 19.6 + i * 0.95, 2.4 + (i == 4 ? 0.05 : 0.1)], [0.45, 20.3 + i * 0.95, 3.05], armour_dk)
kit.round(body, 'neck', [-1.3, 24.0, -1.2], [1.3, 25.6, 1.3], skin, { bevel: 0.4, axes: 'xz' })
// collar bone ridge across the top of the chest
kit.sides((s) => kit.box(body, `collar_${s}`, [s * 1.0, 24.1, -2.2], [s * 4.0, 24.7, 2.1], armour, { rot: [0, 0, s * -10], pivot: [s * 1.0, 24.3, 0] }))

// ---------------------------------------------------------------------------------------------- arms
kit.sides((s, side) => {
	const upper = kit.bone(`arm_${side}`, [s * 5.724, 23.638, 0], body)
	kit.ball(upper, 'shoulder', [s * 5.9, 23.3, 0], [1.6, 1.4, 1.6], skin, { slices: 3 })
	kit.ball(upper, 'pauldron', [s * 6.3, 24.0, 0.1], [2.25, 1.6, 2.4], armour, { slices: 4, flat: 0.2 })
	kit.box(upper, 'pauldron_lip', [s * 6.3 - 2.0, 22.4, -2.3], [s * 6.3 + 2.0, 23.0, 2.5], armour_dk, { rot: [0, 0, s * 18], pivot: [s * 6.3, 23.0, 0] })
	// the shark fin: tall, leaning back, the right one taller
	const fin = kit.bone(`fin_${side}`, [s * 6.4, 25.2, 0.2], upper, [-12, 0, 0])
	const tall = side == 'right'
	kit.arc(fin, 'fin', armour, { at: [s * 6.0, 25.0, 0.3], plane: 'xy', angle: s * 16, bend: s * 9, count: tall ? 5 : 4, len: tall ? 1.6 : 1.3, size: [3.6, 0.7], size_end: [0.5, 0.35], overlap: 0.15 })
	kit.box(fin, 'fin_base', [s * 4.6, 24.7, -0.3], [s * 7.6, 25.5, 0.9], armour_dk)
	kit.taper(upper, 'upper', skin, { a: [s * 6.25, 23.0, 0], b: [s * 6.4, 19.2, 0.3], ra: [2.5, 2.6], rb: [2.1, 2.2], steps: 3, bevel: 0.5, curve: 0.3 })
	const lower = kit.bone(`arm_${side}_lower`, [s * 6.36, 19.292, 0.318], upper)
	kit.arc(lower, 'elbow_spike', armour, { at: [s * 6.4, 19.3, 1.2], plane: 'yz', angle: -115, bend: -12, count: 3, len: 0.9, size: [0.9, 0.9], size_end: [0.25, 0.25] })
	if (side == 'left') {
		kit.taper(lower, 'forearm', skin, { a: [s * 6.4, 19.5, 0.3], b: [s * 6.6, 14.2, 0.0], ra: [2.2, 2.3], rb: [1.6, 1.7], steps: 3, bevel: 0.4, curve: 0.2 })
		kit.taper(lower, 'bracer', armour, { a: [s * 6.45, 18.0, 0.25], b: [s * 6.6, 14.4, 0.0], ra: [2.5, 2.6], rb: [2.1, 2.2], steps: 2, bevel: 0.4 })
		kit.arc(lower, 'bracer_spike', armour, { at: [s * 7.4, 16.6, 0.4], plane: 'xy', angle: s * 120, bend: s * 15, count: 2, len: 0.9, size: [0.7, 0.7], size_end: [0.25, 0.25] })
		lib.hand(lower, 'hand', s, [s * 6.6, 14.4, -0.05], skin, { size: [1.7, 1.6, 1.25], finger: [0.8, 0.42] })
	} else {
		// the gauntlet that grows the blade
		kit.taper(lower, 'gauntlet', armour, { a: [s * 6.45, 19.6, 0.3], b: [s * 6.7, 14.4, 0.0], ra: [2.6, 2.7], rb: [2.9, 3.2], steps: 3, bevel: 0.5 })
		kit.round(lower, 'fist', [s * 6.7 - 1.0, 13.0, -1.2], [s * 6.7 + 1.0, 14.5, 1.0], armour_dk, { bevel: 0.35 })
		const blade = kit.bone('blade', [-6.784, 15.264, -0.212], lower)
		// a broad flat blade in the YZ plane: straight spine at the back, a curved edge at the front, bevelled
		const top = 16.0, bottom = 3.4, n = 16, h = (top - bottom) / n
		const X = -7.35, T = 0.7
		for (let k = 0; k < n; k++) {
			const t = (k + 0.5) / n, y1 = top - k * h, y0 = y1 - h
			const back = 1.5 - t * 0.6
			const width = 2.3 + 2.0 * Math.sin(Math.PI * Math.min(1, t * 1.35)) - (t > 0.75 ? (t - 0.75) * 9 : 0)
			const front = back - Math.max(0.8, width)
			kit.box(blade, `blade_${k}`, [X - T / 2, y0, front + 0.5], [X + T / 2, y1, back], blade_paint)
			kit.box(blade, `edge_${k}`, [X - 0.15, y0 + 0.02, front], [X + 0.15, y1 - 0.02, front + 0.55], edge)
			if (k % 2 == 0) kit.box(blade, `spine_${k}`, [X - 0.5, y0, back - 0.45], [X + 0.5, y1, back + 0.05], armour_dk)
		}
		kit.box(blade, 'blade_tip', [X - 0.25, bottom - 0.9, 0.5], [X + 0.25, bottom + 0.1, 0.9], edge, { rot: [-20, 0, 0], pivot: [X, bottom, 0.7] })
		kit.locator('cero_origin', blade, [-7.5284, 2.7749, -1.2752])
		kit.bone('cero', [-7.5284, 2.7749, -1.2752], blade)
	}
})

// ---------------------------------------------------------------------------------------------- head
const head = kit.bone('head', [0, 24.592, 0], body)
kit.round(head, 'face', [-2.75, 26.2, -2.9], [2.75, 31.4, 2.4], face, { bevel: [0.8, 0.9, 0.8] })
kit.box(head, 'nose', [-0.3, 28.3, -3.2], [0.3, 30.6, -2.85], armour, { hide: ['back'] })
// hair: a cap over the top and back, a fringe, side locks over the cheeks
kit.ball(head, 'hair_cap', [0, 30.4, 0.35], [3.15, 2.3, 3.2], hair, { slices: 5, flat: 0.2 })
// the mask wraps round the back of the head
kit.round(head, 'mask_back', [-2.9, 26.0, 0.6], [2.9, 29.5, 3.35], armour, { bevel: [0.7, 0.4, 0.6] })
const fringe = [[-2.3, 15, 4], [-1.4, 4, 5], [-0.5, -6, 5], [0.45, 7, 4], [1.35, -4, 5], [2.25, -14, 4]]
fringe.forEach(([x, tilt, n], k) => {
	const lock = kit.bone(`fringe_${k}`, [x, 32.0, -2.4], head, [0, 0, tilt])
	kit.arc(lock, 'lock', hair, { at: [x, 32.3, -2.2], plane: 'yz', angle: 160, bend: 6, count: 2, len: n * 0.22, size: [1.15, 0.8], size_end: [0.45, 0.45], overlap: 0.2 })
})
kit.sides((s, side) => {
	// the mask's side plates over the temples, with a fin-like crest
	kit.round(head, `temple_${side}`, [s * 2.6, 27.6, -2.2], [s * 3.15, 31.0, 1.6], armour, { bevel: [0.15, 0.4, 0.5] })
	kit.arc(head, `temple_fin_${side}`, armour, { at: [s * 3.0, 30.2, 0.4], plane: 'yz', angle: -70, bend: -10, count: 3, len: 0.9, size: [0.4, 1.4], size_end: [0.25, 0.4] })
	// a spiky tuft over each ear sticking out
	kit.arc(head, `tuft_${side}`, hair, { at: [s * 2.9, 30.4, 0.9], plane: 'xy', angle: s * 125, bend: s * 10, count: 2, len: 0.9, size: [1.0, 1.2], size_end: [0.4, 0.5] })
})
// messy spikes all round the crown, pointing out and down
for (let k = 0; k < 9; k++) {
	const t = k / 8, ang = -150 + t * 300, rad = ang * Math.PI / 180
	const x = Math.sin(rad) * 2.9, z = Math.cos(rad) * 2.9 + 0.35
	const spike = kit.bone(`spike_${k}`, [x, 31.6, z], head, [0, ang, 0])
	kit.arc(spike, 'spike', hair, { at: [x, 31.8, z], plane: 'yz', angle: -110, bend: -18, count: 2, len: 1.0, size: [1.3, 0.8], size_end: [0.5, 0.4], overlap: 0.25 })
}
for (const [x, a] of [[-1.6, -18], [0, -26], [1.6, -18]]) kit.arc(head, `crown_${x}`, hair, { at: [x, 32.0, 1.0], plane: 'yz', angle: a - 60, bend: -15, count: 2, len: 1.0, size: [1.2, 0.9], size_end: [0.5, 0.4] })

// the shark-jaw collar over the lower face (the jaw bone, so it opens)
const jaw = kit.bone('jaw', [0, 27.984, 0.636], head)
kit.round(jaw, 'collar_front', [-2.75, 24.7, -3.45], [2.75, 27.8, -1.3], armour, { bevel: [0.6, 0.3, 0.5] })
kit.taper(jaw, 'chin', armour, { a: [0, 24.75, -2.5], b: [0, 23.9, -2.7], ra: [3.4, 1.6], rb: [1.2, 0.9], steps: 2 })
kit.sides((s) => {
	kit.round(jaw, 'cheek_guard', [s * 2.35, 24.9, -2.9], [s * 3.2, 28.6, 1.3], armour, { bevel: [0.25, 0.4, 0.5], rot: [0, s * -8, 0], pivot: [s * 2.8, 26.5, -1] })
	kit.box(jaw, 'collar_side', [s * 1.8, 24.6, -1.4], [s * 3.0, 26.2, 2.6], armour_dk)
})
kit.round(jaw, 'collar_back', [-2.4, 24.6, 1.8], [2.4, 26.4, 3.0], armour_dk, { bevel: 0.3 })
// the flared ring behind: plates leaning back and out
for (let k = 0; k < 5; k++) {
	const a = (k - 2) * 28
	kit.box(jaw, `ring_${k}`, [-0.8, 25.4, 2.4], [0.8, 28.3, 2.9], armour, { rot: [-22, a, 0], pivot: [0, 25.6, 0.6] })
}
lib.teeth(jaw, 'tooth', teeth, { x0: -2.55, x1: 2.55, y: 27.8, z: -3.4, count: 8, len: 0.75, depth: 0.35, dir: 1, vary: true, seed: 3 })
kit.sides((s) => lib.teeth(jaw, `side_tooth_${s}`, teeth, { x0: s > 0 ? 2.45 : -3.1, x1: s > 0 ? 3.1 : -2.45, y: 28.6, z: -2.6, count: 1, len: 0.6, depth: 0.4 }))
kit.box(jaw, 'mouth_line', [-2.6, 27.15, -3.5], [2.6, 27.3, -3.4], armour_dk, { hide: ['back'] })

// braids: three short plaits from the back of the hair
for (const [k, x] of [[1, -1.643], [2, 0], [3, 1.643]]) {
	const b = kit.bone(`braid_${k}`, [x, 27.348, 3.339], head)
	const end = kit.arc(b, 'plait', braid, { at: [x, 29.4, 2.9], plane: 'yz', angle: 205, bend: -6, count: k == 2 ? 4 : 3, len: 1.25, size: [1.1, 1.1], size_end: [0.8, 0.8], overlap: 0.25 })
	const t = kit.arc(b, 'tie', tie, { at: end.at, plane: 'yz', angle: end.angle, count: 1, len: 0.4, size: [0.85, 0.85] })
	kit.arc(b, 'tail', hair, { at: t.at, plane: 'yz', angle: end.angle, bend: 0, count: 2, len: 0.7, size: [1.0, 1.0], size_end: [0.4, 0.4], overlap: 0.1 })
}

// the extremely long, thin shark tail that hangs from the back of the head, down past the knees and away behind,
// ending in a forked fin (a new bone on the head, so it follows the head)
const shark_tail = kit.bone('shark_tail', [0, 27.6, 3.3], head)
const te = kit.arc(shark_tail, 'tail', armour, { at: [0, 27.6, 3.1], plane: 'yz', angle: 194, bend: (k) => k < 9 ? -1.2 : 7, count: 15, len: 2.0, size: [1.5, 1.2], size_end: [0.35, 0.3], overlap: 0.2 })
kit.arc(shark_tail, 'fin_top', armour, { at: te.at, plane: 'yz', angle: te.angle - 40, bend: -10, count: 2, len: 1.1, size: [0.3, 0.9], size_end: [0.15, 0.3] })
kit.arc(shark_tail, 'fin_low', armour, { at: te.at, plane: 'yz', angle: te.angle + 40, bend: 10, count: 2, len: 0.9, size: [0.3, 0.8], size_end: [0.15, 0.3] })

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish()
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
