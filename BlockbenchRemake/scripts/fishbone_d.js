// Fishbone D, remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\fishbone_d.js
//
// Design/HollowRoster.md: "Hunched biped, long arms. Dull green body, fish-skeleton mask with jagged teeth.
// Heavy claw swipe." A wide, hunched brute: a hump of back and shoulders higher than the head, the head thrust
// forward and low between the shoulders, long heavy arms whose claws reach the ground, short bent legs. The
// mask is a fish skull: a long flat snout, deep sockets with yellow eyes, a crest of fin spines along the top,
// gill ribs on the cheeks and a mouth full of uneven jagged teeth on a separate jaw. Bones and pivots are those
// of the mod's current model, so its animations fit.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const lib = require(path.resolve('BlockbenchRemake/scripts/lib_tier1.js'))(kit)

kit.start('fishbone_d', { px: 2 })

// ---------------------------------------------------------------------------------------------- materials
// dark grey stripes all over the body, wavy like the bands of a fish's scales
function stripes(p) {
	const u = ((p.y + Math.sin((p.x + p.z) * 0.45) * 0.9) % 3.0 + 3.0) % 3.0
	return u < 1.0 ? { c: '#3b3f3f', t: 0.78 } : u < 1.25 ? { c: '#262a2a', t: 0.6 } : null
}
const skin = lib.hide('#5e6b48', {
	dark: '#36402a', light: '#77845a', seed: 3, top: 40,
	belly: (p) => p.face == 'front' || p.face == 'down', belly_colour: '#8f9470',
	stripe: stripes,
})
const skin_dark = lib.hide('#4a553a', { dark: '#2b3322', light: '#5f6c49', seed: 5, top: 40, stripe: stripes })
const mask = lib.bone({ base: '#e9e3d0', grime: '#a99f86' })
const gill = lib.bone({
	base: '#ddd5bf', grime: '#8f846c',
	mark: (p) => (p.face == 'left' || p.face == 'right') && ((p.z % 1.6) + 1.6) % 1.6 < 0.35 ? '#8a7f68' : null,
})
const teeth = lib.teeth
// the bone plating on shoulders and arms: the mask's bone in overlapping plates with a dark seam between them
const plating = lib.bone({ base: '#e6e0cc', grime: '#a99f86', mark: (p) => ((p.y % 2.8) + 2.8) % 2.8 < 0.4 ? '#7f7663' : null })
// the dorsal fin: a sheet of bone with darker rays, cut to shape (points are [z, y])
const FIN = [[-3.6, 37.0], [-1.0, 41.8], [2.0, 44.6], [5.0, 44.2], [8.0, 41.6], [10.6, 37.6], [11.2, 33.6], [6.0, 36.6], [0.0, 37.6]]
const in_fin = (z, y) => { let c = false; for (let i = 0, j = FIN.length - 1; i < FIN.length; j = i++) { const [zi, yi] = FIN[i], [zj, yj] = FIN[j]; if ((yi > y) != (yj > y) && z < (zj - zi) * (y - yi) / (yj - yi) + zi) c = !c } return c }
const fin_paint = kit.surface((p) => {
	if (!in_fin(p.z, p.y)) return null
	const ray = ((Math.atan2(p.z - 3.5, p.y - 33) * 180 / Math.PI) % 14 + 14) % 14
	return ray < 2.6 ? '#b8ae96' : kit.mix('#ece6d4', '#d4ccb6', kit.noise(p.y, p.z, 0, 2, 17))
}, { noise: 0.03, rim: 0 })
const claw = lib.claw('#d9d2bf', '#4a4236')
const eye = (s) => lib.eye(0, 31.6, '#ffd02e', { face: s < 0 ? 'right' : 'left', rx: 0.9, ry: 0.65 })
const eye_front = (s) => lib.eye(s * 4.3, 31.6, '#ffd02e', { rx: 0.8, ry: 0.65 })

// ---------------------------------------------------------------------------------------------- bones
const root = kit.bone('root', [0, 0, 0])
const body = kit.bone('body', [0, 15, 3], root)

// ---------------------------------------------------------------------------------------------- legs
kit.sides((s, side) => {
	const thigh = kit.bone(`leg_${side}`, [s * 6.5, 15, 3.5], root)
	kit.taper(thigh, 'thigh', skin, { a: [s * 6.6, 16.5, 3.5], b: [s * 7.6, 8.6, -1.2], ra: [6.4, 7.0], rb: [5.0, 5.4], steps: 3, bevel: 1.1, curve: 0.8 })
	const shin = kit.bone(`leg_${side}_lower`, [s * 7.8, 8.2, -2], thigh)
	kit.ball(shin, 'knee', [s * 7.8, 8.6, -2.2], [2.6, 2.4, 2.6], skin_dark, { slices: 3 })
	kit.taper(shin, 'shin', skin, { a: [s * 7.8, 8.4, -1.6], b: [s * 8.0, 2.2, 1.0], ra: [4.6, 4.8], rb: [3.6, 3.8], steps: 3, bevel: 0.9, curve: 0.5 })
	kit.round(shin, 'heel', [s * 8 - 2.4, 0, -1.2], [s * 8 + 2.4, 2.6, 3.0], skin_dark, { bevel: [0.7, 0.8, 0.8] })
	kit.round(shin, 'foot', [s * 8 - 3.0, 0, -5.0], [s * 8 + 3.0, 2.2, -0.8], skin, { bevel: [0.7, 0.7, 0.7] })
	for (const t of [-1.9, 0, 1.9]) kit.arc(shin, `toe_${t}`, claw, { at: [s * 8 + t, 1.2, -4.6], plane: 'yz', angle: 95, bend: 30, count: 2, len: 1.5, size: [0.9, 0.9], size_end: [0.45, 0.45] })
})

// ---------------------------------------------------------------------------------------------- torso
// hips, gut, chest and the hump of back above the head, each lump leaning forward a little more
kit.ball(body, 'hips', [0, 17, 3.5], [8.2, 3.6, 6.2], skin, { slices: 3, flat: 0.35 })
kit.ball(body, 'gut', [0, 22.2, 1.6], [9.6, 5, 7.6], skin, { slices: 4, flat: 0.3, rot: [14, 0, 0], pivot: [0, 22.2, 1.6] })
kit.ball(body, 'chest', [0, 28.2, -0.6], [12.2, 5.4, 8.2], skin, { slices: 4, flat: 0.3, rot: [24, 0, 0], pivot: [0, 28.2, -0.6] })
kit.ball(body, 'hump', [0, 33.4, 2.4], [10.6, 5.2, 7.4], skin_dark, { slices: 4, flat: 0.28, rot: [-8, 0, 0], pivot: [0, 33.4, 2.4] })
kit.ball(body, 'nape', [0, 32.4, -4.6], [6.8, 3.4, 4.6], skin, { slices: 3, flat: 0.3, rot: [30, 0, 0], pivot: [0, 32.4, -4.6] })
kit.sides((s) => kit.ball(body, `trapezius_${s}`, [s * 7.4, 34.2, -0.2], [4.6, 3.2, 5.4], plating, { slices: 3, flat: 0.3, rot: [0, 0, s * -18], pivot: [s * 7.4, 34.2, -0.2] }))
// one tall dorsal fin of bone along the spine, its foot sunk into the hump, with a thicker leading ray
kit.box(body, 'dorsal_fin', [-0.3, 33.4, -3.8], [0.3, 44.8, 11.4], fin_paint, { hide: ['up', 'down', 'front', 'back'] })
kit.arc(body, 'fin_ray', plating, { at: [0, 37.0, -3.2], plane: 'yz', angle: -28, bend: -14, count: 4, len: 2.2, size: [1.0, 1.0], size_end: [0.6, 0.6] })
// the Hollow hole, low on the gut, seen from the front
kit.box(body, 'hole', [-2.0, 20.8, -6.25], [2.0, 23.9, -5.2], lib.dark, { hide: ['back'] })
for (const [n, lo, hi] of [['hole_top', [-2.5, 23.9, -6.4], [2.5, 24.4, -5.0]], ['hole_low', [-2.5, 20.3, -6.4], [2.5, 20.8, -5.0]],
	['hole_l', [2.0, 20.8, -6.4], [2.5, 23.9, -5.0]], ['hole_r', [-2.5, 20.8, -6.4], [-2.0, 23.9, -5.0]]]) kit.box(body, n, lo, hi, skin_dark)

// ---------------------------------------------------------------------------------------------- arms
kit.sides((s, side) => {
	const upper = kit.bone(`arm_${side}`, [s * 12.5, 31, -0.5], body)
	kit.ball(upper, 'shoulder', [s * 13.0, 32.2, -0.4], [4.4, 4.4, 5.0], plating, { slices: 4, flat: 0.3 })
	kit.taper(upper, 'upper', plating, { a: [s * 13.4, 30.5, -0.8], b: [s * 15.6, 19.8, -3.2], ra: [6.4, 6.6], rb: [5.0, 5.2], steps: 3, bevel: 1.1, curve: 0.9 })
	// overlapping plates stepping down the outside of the shoulder
	for (let i = 0; i < 3; i++) kit.box(upper, `plate_${i}`, [s * (12.4 + i * 1.4), 35.6 - i * 0.9, -2.2], [s * (14.0 + i * 1.4), 36.3 - i * 0.9, 1.8], plating, { rot: [0, 0, s * -(18 + i * 14)], pivot: [s * (13.2 + i * 1.4), 36 - i * 0.9, 0] })
	const lower = kit.bone(`arm_${side}_lower`, [s * 16, 19, -3.5], upper)
	kit.ball(lower, 'elbow', [s * 16, 19.2, -2.8], [2.8, 2.6, 2.8], skin_dark, { slices: 3 })
	kit.taper(lower, 'forearm', plating, { a: [s * 16.1, 19.0, -3.4], b: [s * 16.9, 7.0, -6.2], ra: [5.6, 5.8], rb: [4.2, 4.6], steps: 4, bevel: 1.0, curve: 1.0 })
	// a ridge of bone spurs on the outside of the forearm
	for (let i = 0; i < 3; i++) kit.arc(lower, `spur_${i}`, claw, { at: [s * (18.8 + i * 0.25), 16 - i * 3.0, -4.2 - i * 0.7], plane: 'xy', angle: s * 100, bend: s * 20, count: 2, len: 1.2, size: [0.9, 0.9], size_end: [0.4, 0.4] })
	kit.round(lower, 'hand', [s * 17 - 3.0, 3.6, -9.0], [s * 17 + 3.0, 7.6, -4.0], skin_dark, { bevel: [0.8, 0.9, 0.9] })
	for (const t of [-2.0, -0.6, 0.8, 2.1]) {
		kit.arc(lower, `claw_${t}`, claw, { at: [s * 17 + t * (s < 0 ? -1 : 1), 4.4, -8.4], plane: 'yz', angle: 160, bend: -22, count: 3, len: 1.6, size: [1.0, 1.0], size_end: [0.35, 0.4] })
	}
	kit.arc(lower, 'thumb', claw, { at: [s * 14.4, 5.6, -7.4], plane: 'yz', angle: 150, bend: -25, count: 2, len: 1.5, size: [0.9, 0.9], size_end: [0.4, 0.4] })
})

// ---------------------------------------------------------------------------------------------- mask
const head = kit.bone('head', [0, 29, -7.5], body)
// the back of the skull, wide and low
kit.ball(head, 'skull', [0, 31.0, -10.2], [5.8, 4.2, 4.8], mask, { slices: 4, flat: 0.32 })
// brow ridges over deep sockets
kit.sides((s) => {
	kit.box(head, `brow_${s}`, [s * 1.0, 33.0, -14.4], [s * 6.0, 34.2, -11.0], mask, { rot: [0, 0, s * -14], pivot: [s * 3.5, 33.6, -12.7] })
	kit.box(head, `socket_${s}`, [s * 2.9, 30.6, -14.0], [s * 5.6, 32.7, -11.4], lib.dark)
	kit.box(head, `eye_${s}`, [s * 3.3, 30.9, -14.15], [s * 5.4, 32.4, -13.95], eye_front(s), { hide: ['back'] })
	kit.box(head, `cheek_${s}`, [s * 3.4, 28.0, -15.0], [s * 6.0, 30.7, -9.2], mask, { rot: [0, s * 10, s * 8], pivot: [s * 4.6, 29.4, -12] })
	// gill ribs curving down the side of the skull
	for (let i = 0; i < 3; i++) kit.arc(head, `gill_${s}_${i}`, gill, { at: [s * (5.9 + i * 0.2), 32.6 - i * 0.3, -9.6 + i * 1.6], plane: 'xy', angle: s * 168, bend: s * -16, count: 3, len: 1.4, size: [0.6, 0.6], size_end: [0.4, 0.4] })
})
// the snout: long, flat and narrowing, with a keel along the top
kit.taper(head, 'snout', mask, { axis: 'z', a: [0, 30.0, -12.5], b: [0, 28.8, -23.5], ra: [9.0, 5.0], rb: [5.2, 3.0], steps: 5, bevel: 1.0 })
kit.taper(head, 'keel', mask, { axis: 'z', a: [0, 32.8, -12.0], b: [0, 30.4, -23.0], ra: [1.4, 1.3], rb: [0.8, 0.8], steps: 3 })
kit.box(head, 'nostril_l', [0.8, 29.6, -23.6], [1.8, 30.2, -23.2], lib.dark, { hide: ['back'] })
kit.box(head, 'nostril_r', [-1.8, 29.6, -23.6], [-0.8, 30.2, -23.2], lib.dark, { hide: ['back'] })
// crest: fin spines running back over the skull
for (let i = 0; i < 5; i++) kit.arc(head, `crest_${i}`, mask, { at: [0, 34.0 - i * 0.2, -13.0 + i * 1.5], plane: 'yz', angle: -35, bend: -12, count: 2, len: 1.6 - i * 0.12, size: [0.6, 1.1], size_end: [0.3, 0.5] })
// inside of the mouth
kit.box(head, 'throat', [-3.8, 26.6, -22.4], [3.8, 27.6, -10.6], lib.mouth, { hide: ['up'] })
// upper teeth: an uneven jagged row round the snout's edge
const upper_teeth = []
for (let i = 0; i < 7; i++) upper_teeth.push([-(4.0 - i * 0.2), -12.6 - i * 1.5], [4.0 - i * 0.2, -12.6 - i * 1.5])
upper_teeth.push([-1.5, -23.0], [0, -23.3], [1.5, -23.0])
upper_teeth.forEach(([x, z], k) => {
	const len = 1.8 + kit.rand(k, 3, 7) * 2.0
	kit.arc(head, `tooth_up_${k}`, teeth, { at: [x, 28.0, z], plane: 'yz', angle: 180 + (kit.rand(k, 1, 1) - 0.5) * 28, count: 2, len: len / 2, size: [1.0, 1.0], size_end: [0.35, 0.35], overlap: 0.15 })
})
const jaw = kit.bone('jaw', [0, 27.2, -12], head)
kit.taper(jaw, 'jaw', mask, { axis: 'z', a: [0, 25.6, -10.2], b: [0, 25.6, -22.8], ra: [8.6, 2.6], rb: [4.8, 2.0], steps: 5, bevel: 0.7 })
kit.taper(jaw, 'chin', mask, { axis: 'z', a: [0, 24.4, -12], b: [0, 24.8, -22], ra: [3.0, 1.4], rb: [1.6, 1.0], steps: 2 })
kit.box(jaw, 'tongue', [-3.0, 26.9, -21.0], [3.0, 27.0, -11.0], lib.mouth, { hide: ['down'] })
for (let i = 0; i < 6; i++) for (const s of [-1, 1]) {
	const x = s * (3.6 - i * 0.3), z = -11.8 - i * 1.8, len = 1.5 + kit.rand(i, s + 2, 9) * 1.6
	kit.arc(jaw, `tooth_low_${s}_${i}`, teeth, { at: [x, 26.6, z], plane: 'yz', angle: (kit.rand(i, s, 2) - 0.5) * 34, count: 2, len: len / 2, size: [0.9, 0.9], size_end: [0.3, 0.3], overlap: 0.15 })
}
kit.locator('cero_origin', jaw, [0, 27, -25])
kit.bone('cero', [0, 27, -25], jaw)

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish()
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
