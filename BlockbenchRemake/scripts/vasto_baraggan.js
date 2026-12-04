// Baraggan (Vasto Lorde), remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\vasto_baraggan.js
//
// Design/HollowRoster.md: "Humanoid. Crowned skeleton, dark fur-trimmed cloak, gold chains."
// The skeleton king: a skull with deep sockets and a faint violet light in them, a crack across the right socket,
// cheekbones, a nasal cavity, rows of teeth and a separate mandible (the jaw bone), under an ornate gold crown with
// red gems. A spine, an open rib cage round a dark core (the Hollow hole is the empty chest), a pelvis and long
// thin limb bones with knobbed joints, bony feet and long finger bones. A heavy dark cloak hangs from the shoulders
// behind the arms in folds that widen to the ground, with a thick pale fur collar, fur down both front edges and
// along the hem. Gold chains hang in loops across the ribs. Bones and pivots are those of the mod's current
// model; the cloak panels hang on cloak_back, cloak_left and cloak_right.
// Corrected 2026-12-04 to BlockbenchRemake/references.md: a purple cloak with a pitch-black tattered fur collar and
// fringes, gold armbands with chains hanging from them, an eye pendant at the top of the chest, white pointed-toe
// boots, an ornate crown with four tall points, and a crack across the right eye socket.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const lib = require(path.resolve('BlockbenchRemake/scripts/lib_vasto.js'))(kit)

kit.start('vasto_baraggan', { px: 2 })

// ---------------------------------------------------------------------------------------------- materials
const bone = kit.surface((p) => {
	// old bone: yellowed in the hollows, a few hairline cracks
	let c = kit.mix('#ebe3cc', '#c9bc98', kit.noise(p.x, p.y, p.z, 2.2, 5) * 0.9)
	if (kit.noise(p.x * 2, p.y * 2, p.z * 2, 1.0, 21) > 0.83) c = '#8f8166'
	return c
}, { noise: 0.03, rim: 0.12 })
const bone_dk = kit.surface('#b5a785', { noise: 0.03, rim: 0.08 })
const skull = kit.surface((p) => cracked(p) ? '#4a3d2c' : kit.mix('#ebe3cc', '#c9bc98', kit.noise(p.x, p.y, p.z, 2.2, 5) * 0.9), { noise: 0.03, rim: 0.12 })
const boot = kit.surface((p) => kit.mix('#f6f4ee', '#d9d5ca', kit.noise(p.x, p.y, p.z, 2, 8)), { noise: 0.02, rim: 0.12 })
const pendant = kit.surface((p) => {
	if (p.face != 'front') return '#c99a2c'
	const d = Math.hypot(p.x, (p.y - 25.55) * 1.6)
	return d < 0.25 ? { c: '#c48cff', glow: '#5a2a88' } : d < 0.55 ? '#f4f0e6' : '#e8b843'
}, { noise: 0.02, rim: 0.1 })
const teeth = kit.surface('#f4eedc', { noise: 0.02, rim: 0 })
const socket = kit.surface('#0d0810', { noise: 0, rim: 0 })
// the crack across the right eye socket (the mob's right, -X): a jagged line from the brow down to the cheek
const cracked = (p) => p.z < -1.2 && p.y > 30.6 && p.y < 35.2 && Math.abs(p.x + 1.35 - 0.32 * (p.y - 32.8) - 0.15 * Math.sin(p.y * 4)) < 0.16
const eye = kit.surface((p) => {
	if (cracked(p)) return '#2a2018'
	if (p.face != 'front') return '#0d0810'
	const d = Math.hypot(p.x - Math.sign(p.x) * 1.35, p.y - 32.75)
	return d < 0.35 ? { c: '#d9a6ff', glow: true } : d < 0.7 ? { c: '#6f2fa8', glow: true } : '#0d0810'
}, { noise: 0, rim: 0 })
const core = kit.surface((p) => kit.noise(p.x, p.y, p.z, 1.2, 3) > 0.6 ? { c: '#4a1a6e', glow: true } : '#120a18', { noise: 0, rim: 0 })
const gold = kit.surface((p) => {
	const k = parseInt((p.name.match(/_(\d+)$/) || [0, 0])[1])
	return k % 2 ? '#b8841f' : '#f0c24a'
}, { noise: 0.04, rim: 0.12 })
const gold_plain = kit.surface((p) => kit.mix('#f2c64e', '#b5821c', kit.noise(p.x, p.y, p.z, 1.5, 7)), { noise: 0.04, rim: 0.15 })
const gem = kit.surface((p) => p.face == 'front' ? { c: '#e0283a', glow: '#7a0f1a' } : '#8e0f1d', { noise: 0, rim: 0 })
const cloak = kit.surface((p) => {
	// heavy dark cloth: long vertical folds, a little lighter on the ridges
	const fold = kit.noise(p.x * 0.6, p.y * 0.12, p.z * 0.6, 1.5, 13)
	return kit.mix('#2c123f', '#62318a', fold)
}, { noise: 0.03, rim: 0.12, shade: (p) => 0.85 + Math.min(0.2, p.y / 150) })
const fur = kit.surface((p) => {
	const n = kit.noise(p.x * 2.5, p.y * 2.5, p.z * 2.5, 1, 17)
	return n < 0.3 ? '#030304' : n > 0.72 ? '#2a2830' : '#111114'
}, { noise: 0.08, rim: 0.1 })

// ---------------------------------------------------------------------------------------------- bones
const knob = (b, name, c, r) => kit.ball(b, name, c, r, bone, { slices: 3 })
const root = kit.bone('root', [0, 0, 0])
const body = kit.bone('body', [0, 15.7872, 0], root)

// ---------------------------------------------------------------------------------------------- legs
kit.sides((s, side) => {
	const thigh = kit.bone(`leg_${side}`, [s * 2.47, 15.7872, 0], root)
	knob(thigh, 'hip_knob', [s * 2.5, 15.6, 0], [1.2, 1.1, 1.2])
	kit.taper(thigh, 'femur', bone, { a: [s * 2.5, 15.0, 0], b: [s * 2.4, 9.6, -0.3], ra: [1.3, 1.3], rb: [1.05, 1.05], steps: 3 })
	const shin = kit.bone(`leg_${side}_lower`, [s * 2.34, 8.7032, -0.405], thigh)
	knob(shin, 'knee', [s * 2.35, 8.8, -0.4], [1.3, 1.1, 1.2])
	kit.box(shin, 'kneecap', [s * 2.35 - 0.6, 8.2, -1.75], [s * 2.35 + 0.6, 9.4, -1.3], bone_dk)
	kit.taper(shin, 'tibia', bone, { a: [s * 2.25, 8.0, -0.6], b: [s * 2.25, 2.1, -0.3], ra: [1.1, 1.1], rb: [0.85, 0.85], steps: 3 })
	kit.taper(shin, 'fibula', bone_dk, { a: [s * 2.95, 7.6, 0.15], b: [s * 2.85, 2.4, 0.2], ra: [0.5, 0.5], rb: [0.4, 0.4], steps: 2 })
	// white boots with long pointed toes that curl up a little
	kit.taper(shin, 'boot_shaft', boot, { a: [s * 2.3, 5.6, -0.3], b: [s * 2.3, 1.0, 0.0], ra: [2.0, 2.2], rb: [1.8, 2.1], steps: 2, bevel: 0.4 })
	kit.round(shin, 'boot_cuff', [s * 2.3 - 1.15, 5.0, -1.5], [s * 2.3 + 1.15, 5.9, 1.0], boot, { bevel: 0.3, axes: 'xz' })
	kit.taper(shin, 'boot_foot', boot, { axis: 'z', a: [s * 2.3, 0.8, 1.2], b: [s * 2.3, 0.45, -3.3], ra: [2.0, 1.6], rb: [1.1, 0.9], steps: 3 })
	kit.arc(shin, 'boot_toe', boot, { at: [s * 2.3, 0.45, -3.1], plane: 'yz', angle: 95, bend: -14, count: 3, len: 0.8, size: [0.9, 0.75], size_end: [0.2, 0.2], overlap: 0.2 })
})

// ---------------------------------------------------------------------------------------------- pelvis and spine
kit.box(body, 'sacrum', [-1.2, 14.2, 0.2], [1.2, 17.2, 1.6], bone_dk, { rot: [-12, 0, 0], pivot: [0, 15.5, 0.9] })
kit.sides((s) => {
	// the hip wings flare out and back
	kit.round(body, `ilium_${s}`, [s * 1.0, 15.0, -1.6], [s * 3.9, 18.0, 1.3], bone, { bevel: [0.4, 0.5, 0.4], rot: [0, s * 18, s * -16], pivot: [s * 2.2, 16.0, 0] })
	kit.box(body, `pubis_${s}`, [s * 0.2, 14.4, -2.0], [s * 1.9, 15.3, -1.1], bone, { rot: [0, s * -20, 0], pivot: [s * 1, 14.8, -1.5] })
})
for (let i = 0; i < 9; i++) {
	const y = 17.0 + i * 1.22, z = 1.1 + 0.35 * Math.sin(i / 8 * Math.PI)
	kit.box(body, `vertebra_${i}`, [-0.7, y, z - 0.7], [0.7, y + 0.7, z + 0.7], bone)
	kit.box(body, `process_${i}`, [-0.25, y + 0.05, z + 0.6], [0.25, y + 0.55, z + 1.45], bone_dk, { rot: [-25, 0, 0], pivot: [0, y + 0.3, z + 0.7] })
}

// ---------------------------------------------------------------------------------------------- rib cage
// ribs leave the spine, sweep round the sides and come forward, short of the sternum: the cage is the hole
kit.box(body, 'sternum', [-0.6, 21.2, -3.7], [0.6, 26.2, -3.1], bone, { rot: [-8, 0, 0], pivot: [0, 26.2, -3.4] })
kit.box(body, 'xiphoid', [-0.3, 20.2, -3.5], [0.3, 21.3, -3.05], bone_dk, { rot: [-8, 0, 0], pivot: [0, 21.3, -3.3] })
kit.ball(body, 'core', [0, 23.0, -0.6], [1.7, 1.9, 1.5], core, { slices: 4 })
for (let k = 0; k < 6; k++) {
	const y = 25.6 - k * 1.05, width = [0.85, 1.0, 1.07, 1.1, 1.06, 0.98][k]
	kit.sides((s) => {
		const rib = kit.bone(`rib_${k}_${s > 0 ? 'l' : 'r'}`, [s * 0.7, y, 1.4], body, [0, 0, s * 8])
		kit.arc(rib, 'rib', k < 4 ? bone : bone_dk, { at: [s * 0.7, y, 1.4], plane: 'xz', angle: s * 72, bend: s * 33 * width, count: 4, len: 1.65 * width, size: [0.55, 0.55], size_end: [0.42, 0.42], overlap: 0.15 })
	})
}
// collar bones and shoulder blades
kit.sides((s) => {
	kit.arc(body, `clavicle_${s}`, bone, { at: [s * 0.4, 26.4, -3.2], plane: 'xz', angle: s * 62, bend: s * 6, count: 3, len: 1.85, size: [0.55, 0.55], overlap: 0.1 })
	kit.box(body, `scapula_${s}`, [s * 1.6, 22.4, 1.9], [s * 4.4, 26.6, 2.5], bone, { rot: [8, s * -18, 0], pivot: [s * 3, 24.5, 2.2] })
})
kit.round(body, 'neck', [-0.75, 26.5, -0.3], [0.75, 29.3, 1.2], bone, { bevel: 0.2, axes: 'xz' })

// a gold chain round the neck with the eye pendant at the top of the chest
kit.arc(body, 'necklace', gold, { at: [-2.4, 27.6, -2.55], plane: 'xy', angle: 135, bend: -15.6, count: 7, len: 0.9, size: [0.45, 0.45], overlap: 0.05 })
kit.round(body, 'pendant', [-0.85, 24.7, -4.0], [0.85, 26.4, -3.45], pendant, { bevel: 0.25, axes: 'xy' })
kit.box(body, 'pendant_loop', [-0.2, 26.3, -3.85], [0.2, 26.95, -3.6], gold_plain)

// ---------------------------------------------------------------------------------------------- fur collar
const D0 = Math.PI / 180
for (let k = 0; k < 13; k++) {
	const a = (k / 13) * Math.PI * 2, x = Math.sin(a) * 4.6, z = Math.cos(a) * 3.7 + 0.4
	const front = Math.cos(a) < -0.55
	if (front && Math.abs(x) < 1.6) continue
	const cy = 28.0 + (front ? -0.3 : 0.3)
	kit.round(body, `collar_${k}`, [x - 1.6, cy - 1.2, z - 1.5], [x + 1.6, cy + 1.2, z + 1.5], fur, { bevel: [0.6, 0.5, 0.6], axes: 'xz', rot: [0, k * 360 / 13, 0], pivot: [x, cy, z] })
}

for (let k = 0; k < 13; k += 2) {
	const ang = (k / 13) * 360, x = Math.sin(ang * D0) * 4.9, z = Math.cos(ang * D0) * 4.0 + 0.4
	if (Math.cos(ang * D0) < -0.55 && Math.abs(x) < 1.6) continue
	const tb = kit.bone(`collar_tuft_${k}`, [x, 27.0, z], body, [0, ang, 0])
	kit.arc(tb, 'tuft', fur, { at: [x, 27.2, z], plane: 'yz', angle: -168, bend: 7, count: 2, len: 1.1, size: [1.3, 0.6], size_end: [0.5, 0.3], overlap: 0.2 })
}

// ---------------------------------------------------------------------------------------------- cloak
// vertical panels round the back and sides, each turned to face out, flaring from the shoulders to the hem
const D = Math.PI / 180
const radius = (yaw, rx, rz) => { const dx = Math.sin(yaw * D), dz = Math.cos(yaw * D); return 1 / Math.hypot(dx / rx, dz / rz) }
function panel(b, name, yaw, paint, o) {
	const dir = [-Math.sin(yaw * D), 0, -Math.cos(yaw * D)]
	const rt = radius(yaw, 6.9, 4.4) + (o.out || 0), rb = radius(yaw, 9.6, 6.8) + (o.out || 0)
	const P = [dir[0] * rt, o.top, 0.6 + dir[2] * rt]
	const flare = rb - rt
	kit.taper(b, name, paint, { a: P, b: [P[0], o.bottom, P[2] - flare], ra: [o.wt, o.th], rb: [o.wb, o.th], steps: 3, rot: [0, yaw, 0], pivot: P })
	// a tattered black fur fringe along the hem: three ragged strips of different lengths
	if (o.hem) for (let j = 0; j < 3; j++) {
		const x0 = P[0] - o.wb / 2 - 0.1 + j * (o.wb + 0.2) / 3, x1 = x0 + (o.wb + 0.2) / 3
		const drop = 0.5 + 1.1 * kit.rand(j, Math.round(yaw), 4), d = o.th / 2 + 0.35 + (j % 2) * 0.12
		kit.box(b, `${name}_fringe_${j}`, [x0, Math.max(0.05, o.bottom - drop), P[2] - flare - d], [x1, o.bottom + 1.0, P[2] - flare + d], fur, { rot: [0, yaw, 0], pivot: P })
	}
}
const cloak_back = kit.bone('cloak_back', [0, 27.324, 2.16], body)
const cloak_left = kit.bone('cloak_left', [5.98, 27.324, 0], body)
const cloak_right = kit.bone('cloak_right', [-5.98, 27.324, 0], body)
for (let k = 0; k <= 10; k++) {
	const yaw = -112 - k * 13.6
	const b = k <= 3 ? cloak_left : k >= 7 ? cloak_right : cloak_back
	panel(b, `cloak_${k}`, yaw, cloak, { top: 28.6, bottom: 1.6 + (k % 2) * 0.5, wt: 2.2, wb: 3.1, th: 0.7, out: (k % 2) * 0.35, hem: true })
}
// the fur down each front edge of the cloak
kit.sides((s, side) => panel(side == 'left' ? cloak_left : cloak_right, 'edge_fur', s * -104, fur, { top: 28.2, bottom: 2.4, wt: 1.6, wb: 1.9, th: 1.5, out: 0.2 }))

// ---------------------------------------------------------------------------------------------- arms
kit.sides((s, side) => {
	const upper = kit.bone(`arm_${side}`, [s * 5.72, 26.9192, 0], body)
	knob(upper, 'shoulder', [s * 5.6, 26.6, 0], [1.4, 1.2, 1.4])
	kit.taper(upper, 'humerus', bone, { a: [s * 5.9, 26.0, 0.1], b: [s * 6.45, 21.5, 0.4], ra: [1.2, 1.2], rb: [0.95, 0.95], steps: 3 })
	const lower = kit.bone(`arm_${side}_lower`, [s * 6.5, 20.8472, 0.405], upper)
	knob(lower, 'elbow', [s * 6.5, 20.9, 0.45], [1.05, 0.95, 1.05])
	kit.taper(lower, 'ulna', bone, { a: [s * 6.75, 20.4, 0.6], b: [s * 6.85, 15.4, 0.35], ra: [0.75, 0.75], rb: [0.6, 0.6], steps: 2 })
	kit.taper(lower, 'radius', bone_dk, { a: [s * 6.2, 20.2, 0.05], b: [s * 6.55, 15.4, -0.15], ra: [0.65, 0.65], rb: [0.6, 0.6], steps: 2 })
	kit.round(lower, 'wrist', [s * 6.7 - 0.85, 14.6, -0.6], [s * 6.7 + 0.85, 15.6, 0.85], bone, { bevel: 0.25 })
	lib.hand(lower, 'hand', s, [s * 6.7, 14.7, 0.1], bone, { size: [1.6, 1.0, 1.0], finger: [0.85, 0.35], claw: true, nail: bone_dk })
	// gold armbands on the upper arm and the wrist, with lengths of gold chain hanging from them
	kit.round(upper, 'armband', [s * 6.1 - 0.95, 23.3, -0.75], [s * 6.1 + 0.95, 24.3, 1.05], gold_plain, { bevel: 0.2, axes: 'xz' })
	kit.arc(upper, 'band_chain', gold, { at: [s * 7.05, 23.4, -0.6], plane: 'yz', angle: 188, bend: 22, count: 8, len: 0.62, size: [0.35, 0.35], overlap: 0.05 })
	kit.box(lower, 'cuff', [s * 6.7 - 1.0, 15.6, -0.75], [s * 6.7 + 1.0, 16.3, 1.0], gold_plain)
	kit.arc(lower, 'cuff_chain', gold, { at: [s * 7.65, 15.7, 0.1], plane: 'xy', angle: s * 170, bend: s * 4, count: 5, len: 0.62, size: [0.35, 0.35], overlap: 0.05 })
})

// ---------------------------------------------------------------------------------------------- skull
const head = kit.bone('head', [0, 28.5384, 0], body)
kit.ball(head, 'cranium', [0, 33.7, 0.4], [3.0, 2.8, 3.3], skull, { slices: 5, flat: 0.25 })
kit.round(head, 'face', [-2.6, 30.3, -3.1], [2.6, 33.6, 0.5], skull, { bevel: [0.6, 0.4, 0.5] })
kit.box(head, 'brow', [-2.75, 33.3, -3.55], [2.75, 34.1, -2.6], skull, { rot: [12, 0, 0], pivot: [0, 33.7, -3.0] })
kit.sides((s) => {
	// deep round sockets with a faint violet light
	kit.round(head, `socket_${s}`, [s * 0.45, 31.9, -3.25], [s * 2.25, 33.6, -2.3], eye, { bevel: 0.3, axes: 'xy' })
	kit.box(head, `cheekbone_${s}`, [s * 1.6, 30.9, -3.3], [s * 3.0, 31.8, -0.8], skull, { rot: [0, s * 12, s * -6], pivot: [s * 2.3, 31.3, -2] })
	kit.box(head, `temple_${s}`, [s * 2.4, 31.0, -1.2], [s * 3.05, 33.2, 1.6], bone_dk)
})
kit.box(head, 'nose', [-0.5, 30.9, -3.2], [0.5, 31.95, -2.9], socket, { hide: ['back'] })
kit.box(head, 'nose_ridge', [-0.15, 31.4, -3.25], [0.15, 31.95, -3.18], bone_dk, { hide: ['back'] })
kit.round(head, 'maxilla', [-2.0, 29.9, -3.35], [2.0, 30.95, -1.0], bone, { bevel: 0.3 })
lib.teeth(head, 'tooth_up', teeth, { x0: -1.85, x1: 1.85, y: 29.95, z: -3.4, count: 7, len: 0.6, depth: 0.45, dir: -1, vary: true, seed: 2 })
// the crown: a gold band of plates, seven points, red gems
for (let k = 0; k < 10; k++) {
	const yaw = k * 36, a = yaw * D, x = -Math.sin(a) * 2.95, z = 0.4 - Math.cos(a) * 3.25
	kit.box(head, `crown_band_${k}`, [x - 1.05, 35.0, z - 0.3], [x + 1.05, 36.4, z + 0.3], gold_plain, { rot: [0, yaw, 0], pivot: [x, 35.7, z] })
}
// four tall, elegant points (front, back and sides), each with two curled side scrolls and a gem; small studs between
for (let k = 0; k < 8; k++) {
	const yaw = k * 45, a = yaw * D, x = -Math.sin(a) * 3.05, z = 0.4 - Math.cos(a) * 3.35
	const pb = kit.bone(`crown_point_${k}`, [x, 36.3, z], head, [0, yaw, 0])
	kit.box(pb, 'gem', [x - 0.35, 35.35, z - 0.45], [x + 0.35, 36.05, z - 0.25], gem)
	if (k % 2) { kit.arc(pb, 'stud', gold_plain, { at: [x, 36.3, z], plane: 'yz', angle: -4, count: 2, len: 0.45, size: [0.6, 0.45], size_end: [0.25, 0.3] }); continue }
	const tip = kit.arc(pb, 'point', gold_plain, { at: [x, 36.3, z], plane: 'yz', angle: -5, bend: 0, count: 4, len: 0.72, size: [1.0, 0.5], size_end: [0.2, 0.3], overlap: 0.1 }).at
	kit.box(pb, 'orb', [x - 0.3, tip[1] - 0.15, tip[2] - 0.3], [x + 0.3, tip[1] + 0.45, tip[2] + 0.3], gold_plain)
	for (const side of [-1, 1]) kit.arc(pb, `scroll_${side}`, gold_plain, { at: [x + side * 0.45, 36.4, z - 0.25], plane: 'xy', angle: side * 50, bend: side * -35, count: 3, len: 0.55, size: [0.4, 0.4], size_end: [0.25, 0.3] })
}
kit.ball(head, 'crown_top', [0, 36.3, 0.4], [2.2, 0.45, 2.5], kit.surface('#5a1420', { noise: 0.05, rim: 0.1 }), { slices: 2, flat: 0.4 })

// the mandible (jaw bone)
const jaw = kit.bone('jaw', [0, 30.1677, 0], head)
kit.round(jaw, 'mandible', [-1.9, 28.3, -3.2], [1.9, 29.4, -1.0], bone, { bevel: 0.3 })
kit.box(jaw, 'chin', [-0.9, 27.9, -3.25], [0.9, 28.5, -2.0], bone)
kit.sides((s) => kit.box(jaw, `ramus_${s}`, [s * 1.75, 28.6, -1.6], [s * 2.35, 31.0, -0.4], bone_dk, { rot: [-8, 0, 0], pivot: [s * 2, 29, -1] }))
lib.teeth(jaw, 'tooth_low', teeth, { x0: -1.7, x1: 1.7, y: 29.35, z: -3.15, count: 6, len: 0.55, depth: 0.45, dir: 1, vary: true, seed: 5 })
kit.locator('cero_origin', jaw, [0, 29.4694, -6.21])
kit.bone('cero', [0, 29.4694, -6.21], jaw)

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish()
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
