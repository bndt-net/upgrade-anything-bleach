// Grimmjow, Resurreccion Pantera, remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\espada_grimmjow_released.js
//
// A lean panther-man in smooth white armour: a chest plate round a real Hollow hole through the abdomen, a hip
// belt, rounded shoulder guards, knee plates; black hands and feet with pale claws; curved blade ridges raking back
// from the forearms and the calves. Long teal hair falls from the crown to the waist and flares out (on
// hair_back_1 / hair_back_2 so it sways), swept-back cat ears rise beside a bone forehead plate (no jaw), green
// markings run from the eyes down to the jaw and up to the ear tips, a fanged snarl, black paws, and a whip of a
// tail on the seven tail bones that is longer than he is tall (per BlockbenchRemake/references.md).
// Bones and pivots are the current model's, so its animations fit.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const L = require(path.resolve('BlockbenchRemake/scripts/lib_arrancar.js'))(kit)

kit.start('espada_grimmjow_released', { px: 2 })
const F = { hip: 11.4, shoulder: 20.9, neck: 22.8, armX: 4.75, legX: 1.9 }
const n = F.neck

// ---------------------------------------------------------------------------------------------- materials
const SKIN = '#e3b994', HAIR = '#52b9d6', MARK = '#2fb36a', WHITE = '#e9ecef'
const seams = (p) => {
	// armour seams: thin dark lines between smooth plates
	const u = p.face == 'front' || p.face == 'back' ? p.x : p.z
	if (p.face != 'up' && p.face != 'down' && ((p.y + 20) % 3.3) < 0.18) return '#9aa3b2'
	if ((p.face == 'front' || p.face == 'back') && Math.abs(Math.abs(u) - 2.1) < 0.07) return '#a4acba'
	return undefined
}
const armour = kit.surface((p) => seams(p) || WHITE, { noise: 0.02, rim: 0.1, shade: (p) => 0.9 + Math.min(0.12, p.y / 200) })
const plate = kit.surface('#f4f5f3', { noise: 0.02, rim: 0.14 })
const black = kit.surface('#1a1a21', { noise: 0.04, rim: 0.12 })
const claw = kit.surface('#d9d6cc', { noise: 0.02, rim: 0.05 })
const blade = kit.surface((p) => (p.face == 'left' || p.face == 'right') && p.i == 0 ? '#ffffff' : '#e8e6de', { noise: 0.02, rim: 0.06 })
const hair = L.hair(HAIR, { seed: 9, dark: '#2c7f9f', light: '#93dbef' })
const teeth = kit.surface('#faf8f0', { noise: 0.02, rim: 0.05 })

// ---------------------------------------------------------------------------------------------- bones
const root = kit.bone('root', [0, 0, 0])
const body = kit.bone('body', [0, F.hip, 0], root)
const head = kit.bone('head', [0, n, 0], body)
const arms = { right: kit.bone('right_arm', [-F.armX, F.shoulder, 0], body), left: kit.bone('left_arm', [F.armX, F.shoulder, 0], body) }
const legs = { right: kit.bone('right_leg', [-F.legX, F.hip, 0], root), left: kit.bone('left_leg', [F.legX, F.hip, 0], root) }
const hair1 = kit.bone('hair_back_1', [0, 24.7, 4.66], head)
const hair2 = kit.bone('hair_back_2', [0, 18.05, 4.66], hair1)
const tails = []
const tz = [2.66, 6.08, 9.36, 12.49, 15.48, 18.34, 21.04, 23.6]
for (let i = 0; i < 7; i++) tails.push(kit.bone(`tail_${i + 1}`, [0, 11.97, tz[i]], i ? tails[i - 1] : body, i ? [7, 0, 0] : [-12, 0, 0]))

// ---------------------------------------------------------------------------------------------- legs
kit.sides((s, side) => {
	const leg = legs[side], x = s * F.legX
	kit.taper(leg, 'thigh', armour, { a: [x + s * 0.15, F.hip + 0.6, 0], b: [x + s * 0.05, 6.2, -0.1], ra: [3.4, 3.6], rb: [2.6, 2.8], steps: 3, bevel: 0.7, curve: 0.35 })
	kit.ball(leg, 'knee', [x, 6.3, -1.15], [1.35, 1.3, 0.75], plate, { slices: 3, flat: 0.4 })
	kit.taper(leg, 'shin', armour, { a: [x, 6.4, 0], b: [x, 1.6, 0.2], ra: [2.5, 2.7], rb: [1.9, 2.1], steps: 3, bevel: 0.55, curve: 0.4 })
	// calf blade: rakes back and up from the calf
	kit.arc(leg, 'calf_blade', blade, { at: [x, 2.8, 1.0], plane: 'yz', angle: -28, bend: -16, count: 4, len: 1.45, size: [0.45, 1.7], size_end: [0.25, 0.4], overlap: 0.25 })
	kit.round(leg, 'foot', [x - 1.2, 0, -3.0], [x + 1.2, 1.9, 1.2], black, { bevel: [0.4, 0.5, 0.6] })
	// a paw: three rounded toes in front of the pad, each with a claw
	for (const t of [-0.75, 0, 0.75]) kit.ball(leg, `toe_${t}`, [x + t, 0.75, -3.05], [0.45, 0.75, 0.6], black, { slices: 2, flat: 0.4 })
	for (const t of [-0.75, 0, 0.75]) kit.arc(leg, `toe_claw_${t}`, claw, { at: [x + t, 0.8, -3.45], plane: 'yz', angle: 100, bend: 35, count: 2, len: 0.75, size: [0.45, 0.5], size_end: [0.2, 0.2] })
})

// ---------------------------------------------------------------------------------------------- torso
const prof = L.prof(0.9, 0.92, 3.85)
L.torso(body, 'torso', armour, { y0: F.hip + 0.4, y1: n - 0.1, steps: 5, prof, hole: { y: 15.1, r: 0.9 }, rim: plate })
// chest plate over the pecs, abdominal plates, hip belt
kit.sides((s, side) => kit.round(body, `pec_${side}`, [s * 0.35, 18.0, -2.62], [s * 3.2, 21.0, -1.5], plate, { bevel: [0.5, 0.5, 0.3] }))
kit.sides((s, side) => { for (let k = 0; k < 2; k++) kit.box(body, `ab_${side}_${k}`, [s * 0.4, 16.25 + k * 0.85, -2.38], [s * 1.6, 16.95 + k * 0.85, -1.6], plate) })
kit.round(body, 'belt', [-3.35, F.hip - 0.1, -2.25], [3.35, F.hip + 1.1, 2.2], kit.surface('#cfd3da', { noise: 0.03, rim: 0.12 }), { bevel: 0.6, axes: 'xz' })
kit.round(body, 'buckle', [-0.8, F.hip - 0.25, -2.55], [0.8, F.hip + 1.25, -1.9], plate, { bevel: 0.25 })
kit.sides((s, side) => kit.box(body, `hip_plate_${side}`, [s * 2.4, F.hip - 1.6, -1.8], [s * 3.55, F.hip + 0.6, 1.6], plate, { rot: [0, 0, s * 8], pivot: [s * 3.0, F.hip + 0.6, 0] }))
kit.round(body, 'neck_guard', [-1.9, n - 0.7, -1.6], [1.9, n + 0.4, 1.9], armour, { bevel: 0.4, axes: 'xz' })

// ---------------------------------------------------------------------------------------------- arms
kit.sides((s, side) => {
	const arm = arms[side], x0 = s * (F.armX + 0.4), x1 = s * (F.armX + 0.8), x2 = s * (F.armX + 0.95)
	kit.ball(arm, 'guard', [s * (F.armX + 0.55), F.shoulder + 0.2, 0], [2.0, 1.4, 2.0], plate, { slices: 3, flat: 0.45 })
	kit.arc(arm, 'guard_fin', plate, { at: [s * (F.armX + 1.6), F.shoulder + 0.6, 0.4], plane: 'xy', angle: s * 70, bend: s * 30, count: 2, len: 1.2, size: [0.8, 2.6], size_end: [0.4, 1.4] })
	kit.taper(arm, 'upper', armour, { a: [x0, F.shoulder - 0.7, 0], b: [x1, 16.1, 0.15], ra: [2.5, 2.6], rb: [2.2, 2.3], steps: 2, bevel: 0.5, curve: 0.3 })
	kit.taper(arm, 'fore', armour, { a: [x1, 16.4, 0.15], b: [x2, 12.7, -0.05], ra: [2.4, 2.5], rb: [1.9, 2.0], steps: 2, bevel: 0.5, curve: 0.2 })
	// forearm blade: from the outside of the forearm, raking back toward the elbow
	const bladeBone = kit.bone(`fore_blade_${side}`, [x2 + s * 0.9, 13.6, 0.4], arm, [0, 0, s * 12])
	kit.arc(bladeBone, 'blade', blade, { at: [x2 + s * 0.9, 13.4, 0.4], plane: 'yz', angle: -12, bend: -18, count: 4, len: 1.5, size: [0.45, 1.7], size_end: [0.25, 0.4], overlap: 0.25 })
	kit.box(arm, 'gauntlet', [x2 - 1.1, 12.5, -1.15], [x2 + 1.1, 13.3, 1.05], black)
	L.hand(arm, s, [x2, 12.7, -0.05], black, { claws: claw })
})

// ---------------------------------------------------------------------------------------------- head
L.head(head, {
	n, skin: SKIN, mouth: 'none', lip: '#8d5446',
	eyes: { iris: '#36d6ea', style: 'narrow', glow: true, lid: '#123044', outerLid: true },
	brows: { color: '#2c7f9f', tilt: -16, y: 4.0, h: 0.3 },
	face: (p, y) => {
		const x = Math.abs(p.x)
		// long markings from the outer eye corners down to the jaw
		const k = (x - 1.3) * 0.9
		if (x > 1.25 && x < 2.3 && y > 2.6 - k && y < 3.05 - k) return { c: MARK, glow: true }
		if (x > 1.85 && x < 2.2 && y > 1.0 && y < 2.7) return { c: MARK, glow: true }
		// and up from the outer corners toward the ears
		if (x > 1.95 && x < 2.3 && y > 2.9 && y < 4.7) return { c: MARK, glow: true }
		// snarl: open mouth with fangs
		if (Math.abs(p.x) < 1.0 && y > 1.85 && y < 2.4) return x > 0.55 && x < 0.8 && y < 2.3 ? '#f8f6ef' : '#3a1618'
		return undefined
	},
})
kit.sides((s, side) => kit.box(head, `fang_${side}`, [s * 0.5, n + 1.75, -3.02], [s * 0.85, n + 2.35, -2.8], teeth))
// forehead plate with a short crest
kit.round(head, 'forehead_plate', [-2.4, n + 4.55, -3.3], [2.4, n + 6.0, -2.4], plate, { bevel: [0.4, 0.3, 0.25] })
kit.box(head, 'crest', [-0.35, n + 5.4, -3.45], [0.35, n + 7.4, -2.6], plate, { rot: [-18, 0, 0], pivot: [0, n + 5.4, -3] })
kit.sides((s, side) => kit.box(head, `plate_wing_${side}`, [s * 2.3, n + 4.6, -2.9], [s * 2.85, n + 5.6, -0.6], plate))
// pointed cat ears, swept back, the green markings running up to their tips
kit.sides((s, side) => {
	const ear = kit.bone(`cat_ear_${side}`, [s * 1.9, n + 6.6, 0.2], head, [-28, 0, s * 18])
	const earPaint = kit.surface((p) => (p.face == 'front' || p.face == 'up') && Math.abs(p.x - s * 1.93) < 0.32 ? { c: MARK, glow: true } : '#f4f5f3', { noise: 0.02, rim: 0.14 })
	kit.taper(ear, 'ear', earPaint, { a: [s * 1.9, n + 6.4, 0.2], b: [s * 1.95, n + 10.6, 0.6], ra: [2.6, 1.4], rb: [0.4, 0.4], steps: 4 })
	kit.box(ear, 'ear_inner', [s * 1.45, n + 6.6, -0.42], [s * 2.35, n + 8.0, -0.02], kit.surface('#e7a6a8', { noise: 0.03, rim: 0 }), { hide: ['back'] })
})
// hair: cap, locks swept back from the plate, side locks over the ears, and the long fall on hair_back_1/2
L.hairCap(head, n, hair, { back: 1.4, sideLow: 2.6, front: 5.6 })
L.backFall(head, n, hair, 'swept', { xs: [-2.2, -1.1, 0, 1.1, 2.2], z: -2.2, top: 7.0, angle: -78, bend: 24, count: 5, len: 1.4, size: [1.15, 1.0], size_end: [0.6, 0.5] })
kit.sides((s, side) => L.sideSweep(head, n, hair, `side_${side}`, { dir: s, x: s * 2.0, top: 6.6, zs: [-1.6, -0.5, 0.6, 1.7], angle: 150, bend: 6, count: 4, len: 1.3, size: [0.75, 1.0], size_end: [0.45, 0.6] }))
for (let i = 0; i < 7; i++) {
	const x = -3.0 + i
	L.lock(hair1, `fall_${i}`, hair, { at: [x, 25.6, 4.6 + Math.abs(x) * -0.15], plane: 'xy', angle: 180 - x * 2.5, bend: -x * 0.6, count: 3, len: 2.6, size: [1.25, 1.1], size_end: [1.15, 0.9], overlap: 0.2 })
}
for (let i = 0; i < 8; i++) {
	const x = -3.5 + i
	L.lock(hair2, `flare_${i}`, hair, { at: [x * 1.05, 18.6, 4.7], plane: 'xy', angle: 180 - x * 6, bend: -x * 2.5, count: 4, len: 2.0, size: [1.2, 1.0], size_end: [0.4, 0.35], overlap: 0.25 })
}

// ---------------------------------------------------------------------------------------------- tail
tails.forEach((t, i) => {
	const r = 0.85 - i * 0.07
	const end = i == 6 ? 29.0 : tz[i + 1] + 0.1
	kit.box(t, 'tail', [-r / 2, 11.97 - r / 2, tz[i] - 0.05], [r / 2, 11.97 + r / 2, end], armour)
	if (i < 6) kit.box(t, 'tail_ring', [-r / 2 - 0.12, 11.97 - r / 2 - 0.12, tz[i + 1] - 0.4], [r / 2 + 0.12, 11.97 + r / 2 + 0.12, tz[i + 1] - 0.05], plate)
})

// the whip runs on past the last bone: longer than he is tall, thinning to a black tip
const whip = tails[6]
kit.box(whip, 'whip', [-0.2, 11.77, 28.8], [0.2, 12.17, 33.4], armour)
kit.box(whip, 'whip_tip', [-0.14, 11.83, 33.2], [0.14, 12.11, 35.8], black)

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish()
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
