// Runuganga, remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\runuganga.js
//
// Design/HollowRoster.md: "Colossal torso rising from sand. White sand body, flat mask. Sand grab; takes extra
// damage in water/rain." Hitbox 6.0 x 8.0.
// A hunched giant of pale sand with no legs: a wide dune slumped on the ground with drifts trailing behind, a cone
// of sagging sand narrowing to a waist, then a torso that widens and leans forward into a ribcage of hardened sand
// round a Hollow hole, under a heavy back carved by the wind into ridges. The shoulders are layered shelves of sand,
// high and forward of the hips; the right one is cracked and breaking apart. The head hangs low and forward on a
// thick neck: a round skull of sand behind a flat, wide bone mask with a heavy angry brow, glowing eye slits sunk
// under it, cheek bars, side plates and a row of separate teeth over a hinged jaw. Huge arms with thick forearms
// end in big hands resting on the sand, four fingers and a thumb each. Curtains of sand stream from under the arms,
// from the elbows, down the back and off the broken shoulder. Bones, pivots and locators are those of the current
// model, so its animations fit.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const lib = require(path.resolve('BlockbenchRemake/scripts/lib_menos.js'))(kit)

kit.start('runuganga', { px: 1 })
const D = Math.PI / 180

// ---------------------------------------------------------------------------------------------- materials
const sandColour = (p, hard) => {
	let c = kit.mix('#8d8a84', '#b8b5ae', Math.min(1, Math.max(0, p.y / 100)))
	if (hard) c = kit.mix(c, '#76726b', 0.55)
	// wind streaks: thin, mostly level bands
	const w = kit.noise(p.x * 0.35, p.y * 2.2, p.z * 0.35, 3, 17)
	if (w > 0.66) c = kit.scale(c, 0.9)
	else if (w < 0.3) c = kit.scale(c, 1.04)
	if (kit.rand(Math.round(p.x * 3), Math.round(p.y * 3), Math.round(p.z * 3), 5) > 0.97) c = kit.scale(c, 0.86)
	return c
}
const sand = kit.surface((p) => p.face == 'back' ? '#55524c' : sandColour(p), { noise: 0.03, rim: 0.06, light: { up: 1.08, down: 0.72 } })
const sandSolid = kit.surface((p) => sandColour(p), { noise: 0.03, rim: 0.1 })
const hard = kit.surface((p) => sandColour(p, true), { noise: 0.03, rim: 0.14 })
const shadow = lib.flat('#34322e')
const hole = lib.flat('#0b0806')
const mask = kit.surface((p) => kit.mix('#f5f1e8', '#ddd6c6', kit.noise(p.x, p.y, p.z, 2.5, 23)), { noise: 0.025, rim: 0.1 })
const tooth = lib.boneWhite('#efe8d6', { rim: 0.04 })
const eyeGlow = kit.surface((p) => p.face == 'front' ? { c: p.j == 0 || p.j == p.h - 1 ? '#f39a2a' : '#ffe08a', glow: true } : '#120d08', { noise: 0, rim: 0 })
const crack = (base) => kit.surface((p) => {
	// cracked shoulder: dark zig-zag fissures
	const v = kit.noise(p.x, p.y, p.z, 3, 29)
	if (Math.abs(v - 0.5) < 0.018 && p.face != 'down') return '#6b5a3c'
	return base(p)
}, { noise: 0.03, rim: 0.12 })
const cracked = kit.surface((p) => kit.scale(sandColour(p, true), p.face == 'up' && Math.abs(((p.x * 0.7 + p.z * 0.4) % 5 + 5) % 5 - 2.5) < 0.35 ? 0.6 : 1), { noise: 0.04, rim: 0.14 })
// the bracelets: hammered bronze with two bands and a row of studs
const bracelet = kit.surface((p) => {
	if (p.face == 'up' || p.face == 'down') return '#5e4520'
	if (p.j == 1 || p.j == p.h - 2) return '#4a3415'
	if (p.j == Math.floor(p.h / 2) && p.i % 3 == 1) return '#f0d27a'
	return kit.mix('#9c7432', '#c29a4c', kit.noise(p.x, p.y, p.z, 2, 71))
}, { noise: 0.03, rim: 0.12 })
// the low-slung cloth round the waist: faded, frayed at the hem
const cloth = kit.surface((p) => {
	if (p.face == 'up' || p.face == 'down') return '#3a2a22'
	const jag = 1 + Math.floor(kit.rand(Math.round(p.x * 3 + p.z * 5), p.i, 4, 81) * 3)
	if (p.h - 1 - p.j < jag && p.i % 2 == 0) return null
	if (p.face == 'back') return '#3a2a22'
	const u = Math.abs(2 * (p.i + 0.5) / p.w - 1)
	return kit.scale(kit.mix('#6e4a36', '#8a5f45', kit.noise(p.x, p.y * 0.4, p.z, 3, 82)), 1.08 - 0.3 * u * u)
}, { noise: 0.04, rim: 0 })
// a stream of falling sand: grainy, streaked, thinning out toward the bottom
const stream = kit.surface((p) => {
	if (p.face == 'up' || p.face == 'down') return null
	const t = p.j / Math.max(1, p.h - 1)
	const r = kit.rand(Math.round(p.x * 4 + p.z * 7), p.i, Math.floor(p.j / 2), 61)
	if (r < t * 0.55 || (p.i % 4 == 3 && r < 0.6)) return null
	return kit.mix('#bdbab3', '#96928a', kit.noise(p.x * 2, p.y * 0.2, p.z * 2, 2, 62))
}, { noise: 0.05, rim: 0 })

// ---------------------------------------------------------------------------------------------- bones
const root = kit.bone('root', [0, 0, 0])
const mound = kit.bone('mound', [0, 0, 4], root)
const body = kit.bone('body', [0, 20, 8], root)
const head = kit.bone('head', [0, 77, -17], body)
const jaw = kit.bone('jaw', [0, 86, -25], head)
kit.locator('cero_origin', jaw, [0, 83, -45])
kit.bone('cero', [0, 83, -45], jaw)

// ---------------------------------------------------------------------------------------------- the dune
const ring = (bone, name, paint, y0, y1, r0, r1, c0, c1, n, o = {}) => lib.band(bone, name, paint, { y0, y1, r0, r1, c0, c1, n, thick: o.thick || 5, ext: 0.8, start: o.start || 0, push: o.push, skip: o.skip, hide: ['back'] })
const DUNE = [[0, 50, 46, 10], [6.5, 46, 41, 10], [14.5, 36, 32, 9], [23, 27, 24, 8]]
for (let i = 0; i < DUNE.length - 1; i++) {
	const [y0, rx0, rz0, z0] = DUNE[i], [y1, rx1, rz1, z1] = DUNE[i + 1]
	ring(mound, `dune_${i}`, sand, y0, y1, [rx0, rz0], [rx1, rz1], [0, z0], [0, z1], i < 2 ? 18 : 16, { start: i % 2 ? 10 : 0, push: (k) => kit.rand(k, i, 2) * (2.5 - i * 0.5) })
	const r = Math.min(rx1, rz1) * 1.3
	kit.box(mound, `dune_core_${i}`, [-r / 2, y0 + 0.5, z1 - r / 2], [r / 2, y1, z1 + r / 2], shadow, { hide: ['up', 'down'] })
}
// drifts trailing off behind, streaked by the wind
for (const [x, len, w] of [[-24, 26, 15], [3, 34, 18], [27, 22, 13]]) {
	kit.taper(mound, `drift_${x}`, sandSolid, { axis: 'z', a: [x, 3.6, 34], b: [x * 1.15, 1.0, 34 + len], ra: [w, 7.2], rb: [w * 0.45, 2], steps: 2, bevel: 1.2 })
}

// ---------------------------------------------------------------------------------------------- the body
// a cone of sand to the waist, then the torso widens and leans forward: [y, half width, z of the centre]
const LV = [[20, 27, 9], [33, 22, 7], [45, 18, 5], [57, 27, 1], [70, 33, -3], [82, 34, -5], [92, 26, -6]]
const DZ = 0.82
const at = (y, k) => {
	for (let i = 0; i < LV.length - 1; i++) if (y <= LV[i + 1][0]) { const t = (y - LV[i][0]) / (LV[i + 1][0] - LV[i][0]); return LV[i][k] + (LV[i + 1][k] - LV[i][k]) * t }
	return LV[LV.length - 1][k]
}
const Rt = (y) => at(y, 1), Ct = (y) => at(y, 2)
for (let i = 0; i < LV.length - 1; i++) {
	const [y0, r0, z0] = LV[i], [y1, r1, z1] = LV[i + 1]
	const chest = y0 >= 45 && y0 < 70
	ring(body, `torso_${i}`, i < 2 ? sand : sandSolid, y0, y1, [r0, r0 * DZ], [r1, r1 * DZ], [0, z0], [0, z1], i < 3 ? 16 : 18, {
		start: i % 2 ? 10 : 0, push: (k) => i < 3 ? (k % 2 ? 1.4 : 0) : 0,
		// the Hollow hole is in the chest
		skip: chest ? (k, a) => Math.min(a, 360 - a) < 14 : undefined,
	})
	const r = Math.min(r0, r1) * 1.25
	kit.box(body, `torso_core_${i}`, [-r / 2, y0, (z0 + z1) / 2 - r * DZ / 2], [r / 2, y1, (z0 + z1) / 2 + r * DZ / 2], shadow, { hide: ['up', 'down'] })
}
// the top of the torso, under the hump
kit.ball(body, 'chest_top', [0, 92, -5], [24, 4, 19], sandSolid, { slices: 3, flat: 0.45 })
// the heavy hunched back, carved into ridges by the wind
kit.ball(body, 'back', [0, 90, 6], [25, 14, 18], sandSolid, { slices: 5, flat: 0.15 })
for (let i = 0; i < 4; i++) {
	const y = 60 + i * 6.5, r = Rt(y) + 1.0
	lib.band(body, `ridge_${i}`, hard, { y0: y, y1: y + 2.2, r0: [r + 0.6, (r + 0.6) * DZ], r1: [r, r * DZ], c0: [0, Ct(y)], n: 16, thick: 3, ext: 0.2, start: 11.25, skip: (k, a) => Math.abs(a - 180) > 58 })
}
// the ribcage of hardened sand round the Hollow hole
const HOLE_Y = 58, HOLE_Z = Ct(HOLE_Y) - Rt(HOLE_Y) * DZ
kit.ball(body, 'hole', [0, HOLE_Y, HOLE_Z + 1.4], [6.4, 6.4, 1.6], hole, { slices: 3, axis: 'z', flat: 0.3 })
for (const [i, y, gap] of [[0, 46.5, 0], [1, 50.5, 9], [2, 63, 9], [3, 67.5, 0], [4, 72, 0], [5, 76.5, 0]]) {
	const r = Rt(y + 1.3) + 1.2
	lib.band(body, `rib_${i}`, hard, { y0: y, y1: y + 2.6, r0: [r, r * DZ], r1: [r, r * DZ], c0: [0, Ct(y + 1.3)], n: 20, thick: 3, ext: 0.2, start: 9, skip: (k, a) => { const d = Math.min(a, 360 - a); return d > 68 || d < gap } })
}
kit.round(body, 'sternum', [-2.2, 65, Ct(72) - Rt(72) * DZ - 1.8], [2.2, 79, Ct(72) - Rt(72) * DZ + 3], hard, { bevel: 0.8, axes: 'xz' })
for (let k = 0; k < 8; k++) {
	const a = k * 45 * D, x = Math.sin(a) * 7.4, y = HOLE_Y + Math.cos(a) * 7.4
	kit.box(body, `hole_rim_${k}`, [x - 2.9, y - 1.4, HOLE_Z - 1.6], [x + 2.9, y + 1.4, HOLE_Z + 3], hard, { rot: [0, 0, k * 45 + 90], pivot: [x, y, HOLE_Z] })
}
// a low-slung cloth round the waist, hanging lower in front
lib.band(body, 'cloth', cloth, { y0: 27, y1: 43, r0: [Rt(27) + 3.2, (Rt(27) + 3.2) * DZ], r1: [Rt(43) + 1.6, (Rt(43) + 1.6) * DZ], c0: [0, Ct(27)], c1: [0, Ct(43)], n: 16, thick: 1.2, ext: 0.3, hide: ['up'],
	cut: (k) => { const a = Math.min(k * 22.5, 360 - k * 22.5); return [Math.max(0, 6 - a / 15) + kit.rand(k, 3, 3) * 2, 0] } })
lib.band(body, 'belt', hard, { y0: 41.5, y1: 45, r0: [Rt(42) + 2.2, (Rt(42) + 2.2) * DZ], r1: [Rt(45) + 2, (Rt(45) + 2) * DZ], c0: [0, Ct(43)], n: 16, thick: 2.5, ext: 0.2, start: 11.25 })
// the thick neck reaching forward to the head
kit.taper(body, 'neck', sandSolid, { axis: 'z', a: [0, 86, -6], b: [0, 84, -20], ra: [22, 17], rb: [18, 15], steps: 2, bevel: 3 })

// ---------------------------------------------------------------------------------------------- the head and mask
// the head is a sand castle: a keep with battlements, two corner towers and arrow slits, the mask on its front
kit.round(head, 'keep', [-15, 79, -34], [15, 103, -9], sandSolid, { bevel: [1.6, 1, 1.6] })
for (let k = 0; k < 4; k++) {
	const x = -12 + k * 8
	kit.box(head, `merlon_back_${k}`, [x - 2, 103, -13.4], [x + 2, 107, -9.6], hard)
}
kit.sides((m) => {
	for (let k = 0; k < 2; k++) kit.box(head, `merlon_${m}_${k}`, [m * 11.4, 103, -28 + k * 8], [m * 14.6, 107, -24 + k * 8], hard)
	kit.taper(head, `tower_${m}`, sandSolid, { a: [m * 13.5, 96, -30], b: [m * 13.5, 113, -30], ra: [9, 9], rb: [8, 8], steps: 2, bevel: 1.6 })
	for (const [dx, dz] of [[-3, -3], [3, -3], [-3, 3], [3, 3]]) kit.box(head, `tower_merlon_${m}_${dx}_${dz}`, [m * 13.5 + dx - 1.3, 113, -30 + dz - 1.3], [m * 13.5 + dx + 1.3, 116, -30 + dz + 1.3], hard)
	kit.box(head, `slit_${m}`, [m * 13 - 0.7, 104, -34.7], [m * 13 + 0.7, 109, -34.3], shadow)
})
kit.box(head, 'gate_slit', [-1, 104.5, -13], [1, 106.5, -8.8], shadow)
kit.round(head, 'mask', [-16, 81, -40], [16, 101, -32.5], mask, { bevel: [3, 2.6, 1.8] })
kit.sides((m) => {
	// the angry brow: two heavy bars meeting low in the middle
	kit.round(head, `brow_${m}`, [m * 0.6, 93.4, -43.2], [m * 15, 97.4, -38.5], mask, { bevel: 1, rot: [0, 0, m * 13], pivot: [m * 7.5, 95.4, -41] })
	kit.box(head, `eye_${m}`, [m * 3.4, 89.6, -40.6], [m * 12.6, 91.4, -39.6], eyeGlow, { rot: [0, 0, m * 9], pivot: [m * 8, 90.5, -40], hide: ['back'] })
	kit.box(head, `socket_${m}`, [m * 2.6, 88.4, -40.3], [m * 13.8, 92.6, -39.6], shadow, { rot: [0, 0, m * 9], pivot: [m * 8, 90.5, -40], hide: ['back'] })
	kit.round(head, `cheek_${m}`, [m * 2.4, 84.6, -43.4], [m * 14.2, 87.6, -38.8], mask, { bevel: 0.8, rot: [0, m * -8, 0], pivot: [m * 8.3, 86, -41] })
	kit.round(head, `plate_${m}`, [m * 15.4, 81, -37], [m * 17.6, 98, -27], mask, { bevel: 0.8, rot: [0, m * 22, 0], pivot: [m * 16.5, 89, -32] })
})
kit.round(head, 'nose_ridge', [-2, 86.4, -42.4], [2, 93.8, -39], mask, { bevel: 0.7 })
kit.box(head, 'mouth', [-12.6, 79.6, -39.4], [12.6, 82.2, -30], hole)
for (let i = 0; i < 9; i++) {
	const x = -11 + i * 2.75
	kit.box(head, `tooth_up_${i}`, [x - 1.05, 78.6 + (i % 2) * 0.8, -40.4], [x + 1.05, 82, -38.4], tooth)
}
kit.round(jaw, 'jaw', [-13.8, 73.5, -41.5], [13.8, 79.8, -27], mask, { bevel: [2.2, 1.6, 1.6] })
kit.round(jaw, 'chin', [-8, 72.6, -42.2], [8, 75, -33], mask, { bevel: 0.8 })
for (let i = 0; i < 8; i++) {
	const x = -9.6 + i * 2.75
	kit.box(jaw, `tooth_low_${i}`, [x - 1, 79.6, -41.2], [x + 1, 81.8 - (i % 2) * 0.7, -39.4], tooth)
}

// ---------------------------------------------------------------------------------------------- arms
kit.sides((m, side) => {
	const X = (p) => [p[0] * m, p[1], p[2]]
	const upper = kit.bone(`arm_${side}`, X([33, 76, -6]), body)
	// shoulders: shelves of sand stacked one on another; the right one is cracked and falling apart
	const broken = side == 'right'
	const shelfPaint = broken ? cracked : hard
	for (let i = 0; i < 3; i++) {
		const y = 82 + i * 4.2, w = 13 - i * 2.6, d = 12 - i * 2.2, cx = 37 - i * 1.2 + (broken && i == 2 ? 3 : 0)
		kit.round(upper, `shelf_${i}`, X([cx - w, y, -6 - d]), X([cx + w, y + 4.6, -6 + d]), shelfPaint, { bevel: [2.6, 1.2, 2.6], rot: broken ? [i * 4, 0, m * (6 + i * 7)] : [0, 0, m * -4], pivot: X([cx, y, -6]) })
	}
	if (broken) {
		for (const [x, y, z, r] of [[-50, 88, -12, 20], [-48, 92, 2, -15], [-53, 80, -4, 35]]) kit.round(upper, `chunk_${x}_${y}`, [x - 2.4, y - 2, z - 2.2], [x + 2.4, y + 2.2, z + 2.2], shelfPaint, { bevel: 0.6, rot: [r, r * 0.5, r], pivot: [x, y, z] })
	}
	lib.limb(upper, 'upper', sandSolid, { a: X([37, 82, -6]), b: X([49, 50, -2]), ra: [12, 11.5], rb: [10, 9.6], steps: 2, bevel: 2.6, curve: 0.8 })
	const lower = kit.bone(`arm_${side}_lower`, X([49, 48, -1]), upper)
	kit.ball(lower, 'elbow', X([49.5, 49, -1.5]), [7.4, 7, 7.4], hard, { slices: 3 })
	lib.limb(lower, 'forearm', sandSolid, { a: X([49, 49, -2]), b: X([43, 14, -33]), ra: [16, 15.5], rb: [19, 18.5], steps: 3, bevel: 4.2, curve: 3.5 })
	// a decorated bracelet round the wrist
	const P = (t) => X([49 + (43 - 49) * t, 49 + (14 - 49) * t, -2 + (-33 + 2) * t])
	lib.limb(lower, 'bracelet', bracelet, { a: P(0.8), b: P(0.93), ra: [22.4, 22], rb: [22.2, 21.8], steps: 1, bevel: 2.2 })
	const hand = kit.bone(`hand_${side}`, X([42, 17, -31]), lower)
	kit.round(hand, 'palm', X([33, 2, -47]), X([52, 17, -28]), sandSolid, { bevel: [3, 3.5, 3] })
	for (let f = 1; f <= 4; f++) {
		const x = [34.6, 39.5, 44.5, 49.4][f - 1]
		const finger = kit.bone(`finger_${side}_${f}`, X([x, 7, -47.5]), hand)
		lib.ray(finger, 'finger', sandSolid, { at: X([x, 6.4, -46]), pitch: 88, yaw: m * (2.5 - f) * 3, count: 3, len: f == 1 || f == 4 ? 3.6 : 4.2, size: [4.4, 4.6], size_end: [3.2, 3.2], bend: 22, overlap: 0.8 })
	}
	const thumb = kit.bone(`thumb_${side}`, X([33.5, 7, -38]), hand)
	lib.ray(thumb, 'thumb', sandSolid, { at: X([34, 7, -38]), pitch: 96, yaw: m * 50, count: 3, len: 4, size: [4.6, 4.6], size_end: [3.2, 3.2], bend: 16, overlap: 0.8 })
})

// ---------------------------------------------------------------------------------------------- curtains of sand
const curtain = (bone, name, top, bottom, width, z, yaw = 0) => {
	for (let k = 0; k < 3; k++) {
		const w = width * (1 - k * 0.25), len = (top[1] - bottom) * (1 - k * 0.18)
		const x = top[0] + (k - 1) * width * 0.22
		kit.box(bone, `${name}_${k}`, [x - w / 2, top[1] - len, top[2] - 0.6 + k * 1.3 + z], [x + w / 2, top[1], top[2] + 0.6 + k * 1.3 + z], stream, { rot: [0, yaw, 0], pivot: [top[0], top[1], top[2]] })
	}
}
kit.sides((m, side) => {
	const upper = Group.all.find(g => g.name == `arm_${side}`), lower = Group.all.find(g => g.name == `arm_${side}_lower`)
	const pour = kit.bone(`pour_${side == 'left' ? 1 : 2}`, [m * 31.3, 61.6, -3], upper)
	curtain(pour, 'pour', [m * 34.5, 61.6, -3], 28, 10, 0, m * 20)
	const pour2 = kit.bone(`pour_${side == 'left' ? 3 : 4}`, [m * 46.5, 41, 1.5], lower)
	curtain(pour2, 'pour', [m * 49, 41, 4.5], 25, 8, 0, m * -30)
})
for (const [n, x] of [[5, -8], [6, 8]]) {
	const pour = kit.bone(`pour_${n}`, [x, 84, 20], body)
	curtain(pour, 'pour', [x * 1.6, 84, 25], 52, 11, 0)
}
const pour7 = kit.bone('pour_7', [-46, 80, -2], Group.all.find(g => g.name == 'arm_right'))
curtain(pour7, 'pour', [-49, 82, -2], 50, 9, 0, 70)

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish()
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
