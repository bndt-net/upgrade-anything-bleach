// Yylfordt (Adjuchas): the white armoured bull, remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\adjuchas_yylfordt.js
//
// Design/HollowRoster.md: "Bull quadruped. White armoured bull, long horns. Charge that knocks back."
// BlockbenchRemake/references.md (from the Bleach Wiki): in the anime a large humanoid with a bull's look, long
// blond hair, large armoured shoulders, large horns from either side of the mask. The mod keeps him four-legged,
// so this is the bull with those three features.
// A wedge-shaped bull: massive, deep forequarters under a tall shoulder hump, the back falling to lighter
// hindquarters, the head hung low and forward on a thick neck. White bone armour covers the hump in overlapping
// ridged bands; each shoulder carries a huge pauldron of three stacked plates with a spike, standing out past the
// body. The hide below is a warm grey, with a Hollow hole on each flank. Thick tapered legs with knee plates and
// cloven dark hooves. Long blond hair falls from the top of the head back over the neck and down beside the
// face. The skull mask has a heavy brow, red eyes under it, a broad muzzle with two dark nostrils and a separate
// toothed jaw; large horns leave the sides of the mask, sweep forward and up and darken to the tips (each on a
// new bone, horn_left / horn_right). The tail ends in a blond tuft. Bones, pivots and the locator are those of
// the mod's current model.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const lib = require(path.resolve('BlockbenchRemake/scripts/lib_adjuchas.js'))(kit)

kit.start('adjuchas_yylfordt', { px: 2 })

// ---------------------------------------------------------------------------------------------- shape
// [z, centre y, width, height]
const BODY = [
	[-13.6, 18.6, 12.0, 11.0], [-11.6, 19.2, 17.0, 15.0], [-8.6, 19.6, 19.0, 16.6], [-5.4, 19.6, 18.6, 16.0],
	[-2.2, 19.4, 17.0, 13.8], [1.0, 19.4, 15.4, 12.2], [4.2, 19.6, 14.8, 11.4], [7.4, 19.8, 15.0, 11.2],
	[10.4, 19.8, 14.6, 10.8], [13.2, 20.0, 12.4, 9.6], [15.2, 20.4, 8.4, 7.0],
]
const HOLE = { z: 2.6, y: 18.6, r: 1.9 }

// ---------------------------------------------------------------------------------------------- materials
const WHITE = '#efebe1', HIDE = '#a89f96', HOOF = '#2a2420'
const hide = kit.surface((p) => {
	if (p.face == 'left' || p.face == 'right') {
		const d = Math.hypot(p.z - HOLE.z, p.y - HOLE.y)
		if (d < HOLE.r) return d < HOLE.r - 0.6 ? '#070508' : '#1f1a1d'
		if (d < HOLE.r + 0.5) return '#fbf9f2'
	}
	return kit.mix(HIDE, '#bcb4ab', kit.noise(p.x, p.y, p.z, 3, 2))
}, { noise: 0.04, rim: 0.08, shade: (p) => 0.78 + 0.22 * Math.min(1, p.y / 24) })
const armour = lib.plates(WHITE, { axis: 'z', period: 3.0, seam: '#7f7a72' })
const armourY = lib.plates(WHITE, { axis: 'y', period: 2.0, seam: '#7f7a72' })
const bone = lib.bone(WHITE)
const leg = kit.surface((p) => kit.mix(HIDE, '#b9b1a7', kit.noise(p.x, p.y, p.z, 2.5, 4)), { noise: 0.04, rim: 0.1, shade: lib.ground(16, 0.72) })
const hoof = lib.flat(HOOF, { noise: 0.05 })
const dark = lib.flat('#120d10')
const teeth = lib.flat('#f8f4ea')
const hair = kit.surface((p) => { const n = kit.noise(p.x * 3, p.y * 0.6, p.z * 3, 2, 21); return n > 0.6 ? '#f5dc86' : n < 0.35 ? '#b8903c' : '#e2bd5c' }, { noise: 0.05, rim: 0.1 })
const horn = kit.surface((p) => kit.mix('#f2eee4', '#3b3029', Math.max(0, Math.min(1, (Math.abs(p.x) - 12) / 6))), { noise: 0.03, rim: 0.06 })
const eye = lib.eye('#ff3a2a', { core: '#ffd0b0', edge: '#8a1410', sy: 1.6 })

// ---------------------------------------------------------------------------------------------- bones
const root = kit.bone('root', [0, 0, 0])
const body = kit.bone('body', [0, 18, 0], root)

// ---------------------------------------------------------------------------------------------- torso
lib.loft(body, 'torso', hide, BODY)
lib.loft(body, 'dewlap', hide, [[-13.4, 12.6, 7.0, 2.4], [-11.0, 11.0, 10.0, 2.6], [-7.6, 10.8, 10.0, 2.4], [-4.4, 11.8, 8.0, 2.0]], { bevel: 0.35 })
// the hump: overlapping white bands from behind the head to the middle of the back, each with a raised ridge
for (let i = 0; i < 7; i++) {
	const z = -12.8 + i * 2.6, s = lib.at(BODY, z + 1.4)
	const top = s.y + s.h / 2, w = s.w * (0.86 - i * 0.03)
	kit.round(body, `hump_band_${i}`, [-w / 2, top - 2.2, z], [w / 2, top + 0.7, z + 3.0], armour, { axes: 'xy', bevel: [1.6, 1.0, 0], rot: [-9, 0, 0], pivot: [0, top, z] })
	kit.box(body, `hump_ridge_${i}`, [-0.8, top + 0.6, z + 0.3], [0.8, top + 1.6 - i * 0.08, z + 2.4], bone, { rot: [-9, 0, 0], pivot: [0, top, z] })
}
// lighter plates along the lower back to the tail
for (let i = 0; i < 3; i++) {
	const z = 5.6 + i * 2.8, s = lib.at(BODY, z + 1.4), top = s.y + s.h / 2, w = s.w * 0.55
	kit.round(body, `back_plate_${i}`, [-w / 2, top - 0.8, z], [w / 2, top + 0.5, z + 3.0], armour, { axes: 'xy', bevel: [0.8, 0.4, 0], rot: [-5, 0, 0], pivot: [0, top, z] })
}
// shoulder armour: a big curved plate over each shoulder, two short ribs behind it
kit.sides((s) => {
	// a huge pauldron: three plates stacked down the shoulder, each wider than the one above
	for (let k = 0; k < 3; k++) {
		const y = 27.2 - k * 2.6, x0 = s * (5.2 + k * 1.4), x1 = s * (10.4 + k * 0.9)
		kit.round(body, `pauldron_${s}_${k}`, [x0, y - 2.0, -13.2 + k * 0.4], [x1, y + 0.6, -3.0 - k * 0.4], armourY, { bevel: [0.6, 0.5, 0.9], rot: [0, 0, s * -(18 + k * 10)], pivot: [s * 6, y, -8] })
	}
	kit.arc(body, `shoulder_horn_${s}`, bone, { at: [s * 8.6, 27.4, -8.0], plane: 'xy', angle: s * 40, bend: s * -14, count: 4, len: 1.6, size: [1.6, 1.6], size_end: [0.4, 0.4] })
	for (let k = 0; k < 2; k++) {
		const z = -3.0 + k * 1.6, st = lib.at(BODY, z)
		kit.box(body, `rib_${s}_${k}`, [s * (st.w / 2 - 0.3), st.y - 2.6, z], [s * (st.w / 2 + 0.3), st.y + st.h / 2 - 2.6, z + 0.8], bone, { rot: [-12, 0, 0], pivot: [s * st.w / 2, st.y, z] })
	}
	kit.ball(body, `hip_${s}`, [s * 6.2, 22.4, 10.0], [1.6, 2.2, 3.0], armour, { slices: 3, flat: 0.45, axis: 'x' })
})

// ---------------------------------------------------------------------------------------------- legs
function hooves(bone_, x, z, name) {
	kit.sides((t) => kit.round(bone_, `${name}_${t}`, [x + t * 0.12, 0, z - 2.1], [x + t * 1.85, 2.2, z + 1.5], hoof, { bevel: [0.35, 0.3, 0.5] }))
	kit.round(bone_, `${name}_cuff`, [x - 1.9, 2.0, z - 1.8], [x + 1.9, 3.0, z + 1.7], lib.flat('#5f5650', { noise: 0.05 }), { bevel: 0.35 })
}
kit.sides((s, side) => {
	const X = s * 5.8
	const fu = kit.bone(`leg_front_${side}`, [s * 5.4, 15, -7], body)
	lib.seg(fu, 'upper', leg, [X, 17.0, -7.4], [X, 7.6, -7.4], [5.2, 6.4], [3.7, 3.9], { steps: 3, curve: 0.6 })
	const fl = kit.bone(`leg_front_${side}_lower`, [s * 5.6, 7.6, -7.4], fu)
	kit.ball(fl, 'knee', [X, 7.8, -7.6], [1.9, 1.8, 2.0], leg, { slices: 3, flat: 0.35 })
	kit.round(fl, 'knee_plate', [X - 1.7, 6.6, -9.95], [X + 1.7, 9.4, -9.15], armourY, { bevel: 0.35 })
	lib.seg(fl, 'shin', leg, [X, 7.8, -7.4], [X, 2.6, -7.6], [3.4, 3.6], [2.9, 3.1])
	hooves(fl, X, -7.8, 'hoof')
	const X2 = s * 4.9
	const bu = kit.bone(`leg_back_${side}`, [s * 4.6, 17, 10], body)
	lib.seg(bu, 'thigh', leg, [X2, 18.6, 9.6], [X2, 8.2, 13.0], [5.2, 8.0], [3.4, 3.6], { steps: 3, curve: 0.8 })
	const bl = kit.bone(`leg_back_${side}_lower`, [s * 4.9, 8.2, 13], bu)
	kit.ball(bl, 'hock', [X2, 8.2, 13.2], [1.7, 1.7, 1.9], leg, { slices: 3, flat: 0.35 })
	lib.seg(bl, 'cannon', leg, [X2, 8.2, 13.0], [X2, 2.6, 12.0], [2.9, 3.1], [2.7, 2.9])
	hooves(bl, X2, 11.8, 'hoof')
})

// ---------------------------------------------------------------------------------------------- neck and head
const neck = kit.bone('neck', [0, 21, -10], body)
lib.seg(neck, 'neck', hide, [0, 21.0, -10.6], [0, 18.0, -17.0], [11.0, 11.6], [8.4, 9.0], { steps: 3, curve: 0.4 })
for (let i = 0; i < 2; i++) kit.round(neck, `neck_plate_${i}`, [-3.8, 25.4 - i * 1.6, -14.4 + i * 2.4], [3.8, 26.6 - i * 1.6, -11.6 + i * 2.4], armour, { axes: 'xy', bevel: [1.0, 0.4, 0], rot: [24, 0, 0], pivot: [0, 26, -13] })

const head = kit.bone('head', [0, 18.5, -15], neck)
// broad skull, a flat forehead plate under a heavy brow, a wide muzzle
kit.ball(head, 'skull', [0, 19.6, -19.0], [5.0, 4.4, 4.4], bone, { slices: 4, flat: 0.35 })
kit.round(head, 'forehead', [-4.6, 15.6, -23.8], [4.6, 23.6, -21.6], bone, { bevel: [1.0, 0.8, 0.5], rot: [-16, 0, 0], pivot: [0, 19, -22.6] })
kit.sides((s) => kit.round(head, `brow_${s}`, [s * -0.4, 19.4, -24.9], [s * 5.0, 21.0, -22.6], armourY, { bevel: [0.5, 0.4, 0.4], rot: [0, 0, -s * 14], pivot: [0, 19.8, -23.6] }))
kit.round(head, 'brow_mid', [-1.2, 19.0, -25.0], [1.2, 21.4, -23.0], bone, { bevel: 0.4 })
kit.round(head, 'poll', [-4.6, 22.4, -21.0], [4.6, 23.8, -16.4], bone, { bevel: [0.8, 0.5, 0.6] })
kit.sides((s, side) => {
	kit.box(head, `socket_${side}`, [s * 1.6, 17.6, -24.5], [s * 4.4, 19.7, -23.6], dark, { rot: [0, 0, -s * 12], pivot: [s * 3, 18.6, -24] })
	kit.box(head, `eye_${side}`, [s * 2.0, 18.05, -24.75], [s * 4.0, 19.15, -24.35], eye, { rot: [0, 0, -s * 12], pivot: [s * 3, 18.6, -24.5], hide: ['back'] })
	kit.box(head, `cheek_${side}`, [s * 3.6, 13.8, -23.6], [s * 5.0, 18.4, -17.6], bone, { rot: [0, s * -8, s * -6], pivot: [s * 4.3, 16, -20.6] })
})
lib.seg(head, 'muzzle', bone, [0, 16.0, -22.2], [0, 15.0, -27.6], [8.2, 6.4], [7.2, 4.8], { steps: 2, bevel: 0.8 })
kit.round(head, 'nose_pad', [-3.4, 13.0, -28.0], [3.4, 17.0, -27.2], lib.bone('#d9d3c7'), { bevel: 0.4 })
kit.sides((s) => kit.box(head, `nostril_${s}`, [s * 1.2, 14.9, -28.15], [s * 2.2, 15.7, -27.85], dark, { hide: ['back'] }))
for (let i = 0; i < 6; i++) kit.box(head, `tooth_up_${i}`, [-2.9 + i * 1.0, 12.7, -27.5], [-2.2 + i * 1.0, 13.5, -26.9], teeth)
kit.box(head, 'palate', [-3.0, 13.0, -26.9], [3.0, 13.4, -19.0], lib.flat('#3b2228'))
kit.sides((s, side) => {
	const ear = kit.bone(`ear_${side}`, [s * 4.6, 19.4, -16.6], head)
	kit.arc(ear, 'ear', leg, { at: [s * 4.4, 19.4, -16.8], plane: 'xy', angle: s * 105, bend: s * 10, count: 2, len: 1.6, size: [1.6, 1.0], size_end: [1.0, 0.6] })
})
// long blond hair: locks from the top of the head lying back along the top of the neck, and longer locks
// falling down beside the face and the neck
for (let i = 0; i < 6; i++) {
	const x = -3.0 + i * 1.2
	kit.arc(head, `hair_${i}`, hair, { at: [x, 23.9, -18.8 + Math.abs(x) * 0.25], plane: 'yz', angle: -60, bend: (k) => k < 2 ? 0 : -10, count: 5, len: 2.3, size: [1.8, 1.3], size_end: [1.0, 0.6] })
}
kit.sides((s) => {
	for (let i = 0; i < 3; i++) kit.arc(head, `hair_side_${s}_${i}`, hair, { at: [s * (5.4 + i * 0.45), 23.4 - i * 0.2, -18.4 + i * 1.3], plane: 'yz', angle: -156, bend: 3, count: 6 - (i == 1 ? 0 : 1), len: 2.1, size: [1.3, 1.5], size_end: [0.6, 0.7] })
})
kit.sides((s, side) => {
	const h = kit.bone(`horn_${side}`, [s * 4.6, 22.2, -19.6], head, [0, s * 30, 0])
	kit.ball(h, 'horn_base', [s * 5.0, 22.2, -19.6], [1.9, 2.2, 2.2], bone, { slices: 3 })
	kit.arc(h, 'horn', horn, { at: [s * 5.4, 21.8, -19.6], plane: 'xy', angle: s * 98, bend: (k) => s * (k < 3 ? -4 : -22), count: 7, len: 2.8, size: [3.2, 3.2], size_end: [0.7, 0.7] })
})

const jaw = kit.bone('jaw', [0, 13.6, -18], head)
lib.seg(jaw, 'jaw', bone, [0, 12.8, -18.4], [0, 12.4, -27.0], [6.4, 2.0], [5.6, 1.6], { steps: 2, bevel: 0.45 })
kit.box(jaw, 'tongue', [-2.2, 13.5, -25.8], [2.2, 13.8, -19.6], lib.flat('#6a3442'))
for (let i = 0; i < 5; i++) kit.box(jaw, `tooth_low_${i}`, [-2.4 + i * 1.0, 13.4, -26.8], [-1.8 + i * 1.0, 14.0, -26.25], teeth)
kit.locator('cero_origin', jaw, [0, 13.6, -29])
kit.bone('cero', [0, 13.6, -29], jaw)

// ---------------------------------------------------------------------------------------------- tail
const TAIL = [[0, 23.6, 14.6], [0, 21.8, 17], [0, 18.4, 17.8], [0, 15, 17.6]]
const tails = []
TAIL.forEach((p, k) => tails.push(kit.bone(`tail_${k + 1}`, p, k ? tails[k - 1] : body)))
lib.chain(tails, TAIL, [0, 11.2, 17.8], leg, (t) => [2.0 - 0.9 * t, 2.0 - 0.9 * t], { name: 'tail' })
kit.ball(tails[3], 'tuft', [0, 10.6, 17.9], [1.4, 2.4, 1.4], hair, { slices: 3, flat: 0.3 })

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish()
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
