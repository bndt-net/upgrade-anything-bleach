// Grimmjow (Adjuchas): the white armoured panther, remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\adjuchas_grimmjow.js
//
// Design/HollowRoster.md: "Panther quadruped. White armoured panther, pale blue eyes. Pounce, rapid bites."
// A long, low big cat: a deep chest and a tucked waist lofted from rounded slices, the back dipping behind the
// shoulder blades and rising over the haunches, the head carried forward at shoulder height. Overlapping white
// bone plates run along the back (each with a small spine), over the shoulders (each with a backward spike) and
// down the chest; the hide under them is a cooler white with a blue-grey seam stripe and a Hollow hole on each
// flank. Muscular tapered legs with real paws and dark claws, a long tail in seven bones that ends in a bone
// barb. The skull mask has a brow ridge, slanted pale blue eyes, cheek plates, a narrow muzzle, a separate jaw and
// long upper fangs. Bones, pivots and the locator are those of the mod's current model (legs sit 0.7 wider).
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const lib = require(path.resolve('BlockbenchRemake/scripts/lib_adjuchas.js'))(kit)

kit.start('adjuchas_grimmjow', { px: 2 })

// ---------------------------------------------------------------------------------------------- body shape
// [z, centre y, width, height]
const BODY = [
	[-11.6, 11.8, 7.0, 7.0], [-10.2, 11.4, 9.6, 9.0], [-8.0, 11.2, 11.2, 9.8], [-5.5, 11.4, 11.4, 9.6],
	[-3.0, 11.8, 10.2, 8.4], [-0.5, 12.2, 9.0, 6.8], [2.0, 12.4, 8.6, 6.3], [4.5, 12.6, 9.4, 7.0],
	[7.0, 12.7, 10.2, 7.6], [9.5, 12.7, 10.2, 7.6], [11.6, 12.9, 8.4, 6.4], [13.0, 13.2, 5.4, 4.2],
]
const HOLE = { z: 1.0, y: 12.0, r: 1.25 }

// ---------------------------------------------------------------------------------------------- materials
const WHITE = '#f1eee6', HIDE = '#d6d9e0', STRIPE = '#6e8db3', CLAW = '#23232c'
const hide = kit.surface((p) => {
	const s = lib.at(BODY, p.z)
	if (p.face == 'left' || p.face == 'right') {
		const d = Math.hypot(p.z - HOLE.z, p.y - HOLE.y)
		if (d < HOLE.r) return d < HOLE.r - 0.5 ? '#07060a' : '#1d1b26'
		if (d < HOLE.r + 0.45) return '#ffffff'
		if (Math.abs(p.y - (s.y + 0.2)) < 0.4 && p.z > -9 && p.z < 12) return STRIPE
	}
	if (p.face == 'down') return kit.scale(HIDE, 0.92)
	return kit.mix(HIDE, '#e6e8ee', kit.noise(p.x, p.y, p.z, 3, 2))
}, { noise: 0.03, rim: 0.08, shade: (p) => 0.82 + 0.18 * Math.min(1, p.y / 15) })
const armour = lib.plates(WHITE, { axis: 'z', period: 2.4, seam: '#8f97a8' })
const armourY = lib.plates(WHITE, { axis: 'y', period: 1.8, seam: '#8f97a8' })
const bone = lib.bone(WHITE)
const limb = kit.surface((p) => kit.mix(HIDE, '#eceef2', kit.noise(p.x, p.y, p.z, 2.5, 4)), { noise: 0.03, rim: 0.1, shade: lib.ground(14, 0.78) })
const claw = lib.flat(CLAW, { noise: 0.04 })
const mouth = lib.flat('#16101a')
const gums = lib.flat('#3a1f2c')
const teeth = lib.flat('#fbf8f0')
const eye = lib.eye('#9fe6ff', { core: '#e9fbff', sy: 1.8 })

// ---------------------------------------------------------------------------------------------- bones
const root = kit.bone('root', [0, 0, 0])
const body = kit.bone('body', [0, 12.5, 0], root)

// ---------------------------------------------------------------------------------------------- torso
lib.loft(body, 'torso', hide, BODY)
// a belly line: the chest drops below the ribs, the waist tucks up
lib.loft(body, 'brisket', hide, [[-10.6, 8.4, 5.0, 2.4], [-8.0, 7.6, 6.4, 2.6], [-5.0, 8.0, 6.0, 2.6], [-2.6, 9.2, 4.4, 2.0]], { bevel: 0.35 })
// shoulder blades stand above the back line, the haunches swell
kit.sides((s) => {
	kit.ball(body, `blade_${s}`, [s * 3.1, 15.6, -6.6], [1.9, 1.3, 2.8], hide, { slices: 3, flat: 0.3, rot: [-14, 0, 0], pivot: [s * 3.1, 15.6, -6.6] })
	kit.ball(body, `haunch_${s}`, [s * 3.7, 13.2, 8.4], [1.7, 3.0, 3.4], hide, { slices: 4, flat: 0.3 })
})

// back plates: overlapping, each tipped back, with a small spine
for (let i = 0; i < 9; i++) {
	const z = -8.6 + i * 2.35, s = lib.at(BODY, z + 1.2)
	const top = s.y + s.h / 2, w = s.w * 0.66
	kit.round(body, `back_plate_${i}`, [-w / 2, top - 0.5, z], [w / 2, top + 0.55, z + 2.7], armour, { axes: 'xy', bevel: [0.6, 0.3, 0], rot: [-7, 0, 0], pivot: [0, top, z] })
	if (i < 8) kit.arc(body, `spine_${i}`, bone, { at: [0, top + 0.35, z + 0.8], plane: 'yz', angle: -38, bend: -18, count: 2, len: 0.9, size: [0.5, 0.7], size_end: [0.25, 0.3] })
}
// chest plates: three overlapping bands down the front of the chest
for (let i = 0; i < 3; i++) {
	const y = 13.6 - i * 2.1
	kit.round(body, `chest_plate_${i}`, [-3.6 + i * 0.5, y - 1.3, -12.3 + i * 0.2], [3.6 - i * 0.5, y + 0.9, -10.6], armourY, { bevel: [0.6, 0.3, 0.3], rot: [12, 0, 0], pivot: [0, y, -11] })
}
// shoulder armour with a backward spike, and a plate over each haunch
kit.sides((s) => {
	kit.ball(body, `pauldron_${s}`, [s * 5.4, 13.6, -7.0], [1.4, 2.6, 2.9], armour, { slices: 3, flat: 0.4, axis: 'x' })
	kit.arc(body, `pauldron_spike_${s}`, bone, { at: [s * 5.6, 15.2, -5.4], plane: 'yz', angle: -62, bend: -10, count: 3, len: 1.3, size: [0.9, 1.0], size_end: [0.3, 0.3] })
	kit.ball(body, `hip_plate_${s}`, [s * 4.6, 14.6, 8.6], [0.9, 1.6, 3.0], armour, { slices: 3, flat: 0.45, axis: 'x' })
	// flank ribs: three thin bone bands curving down behind the shoulder
	for (let k = 0; k < 3; k++) {
		const z = -3.2 + k * 1.3, st = lib.at(BODY, z)
		kit.box(body, `rib_${s}_${k}`, [s * (st.w / 2 - 0.25), st.y - 0.4, z], [s * (st.w / 2 + 0.25), st.y + st.h / 2 - 1.2, z + 0.55], bone, { rot: [-10, 0, 0], pivot: [s * st.w / 2, st.y, z] })
	}
})

// ---------------------------------------------------------------------------------------------- legs
function paw(bone_, s, x, z, name) {
	kit.round(bone_, `${name}_pad`, [x - 1.65, 0, z - 2.0], [x + 1.65, 1.6, z + 1.4], limb, { bevel: [0.5, 0.5, 0.6] })
	for (const t of [-1.05, 0, 1.05]) {
		kit.box(bone_, `${name}_toe_${t}`, [x + t - 0.5, 0, z - 2.75], [x + t + 0.5, 1.3, z - 1.9], limb)
		kit.arc(bone_, `${name}_claw_${t}`, claw, { at: [x + t, 1.0, z - 2.6], plane: 'yz', angle: 115, bend: 30, count: 2, len: 0.7, size: [0.35, 0.4], size_end: [0.18, 0.2] })
	}
}
kit.sides((s, side) => {
	const X = s * 4.0
	// front: a heavy upper arm under the pauldron, a straight forearm, a broad paw
	const fu = kit.bone(`leg_front_${side}`, [X, 12.2, -6.6], body)
	lib.seg(fu, 'upper', limb, [X, 13.8, -6.9], [X, 6.8, -5.4], [3.4, 4.4], [2.6, 2.9], { curve: 0.5 })
	const fl = kit.bone(`leg_front_${side}_lower`, [X, 6.8, -5.4], fu)
	lib.joint(fl, 'elbow', limb, [X, 6.9, -5.2], [1.35, 1.3, 1.45])
	lib.seg(fl, 'forearm', limb, [X, 6.9, -5.4], [X, 1.4, -6.0], [2.5, 2.7], [2.0, 2.2], { curve: 0.25 })
	kit.round(fl, 'bracer', [X - 1.45, 3.1, -7.25], [X + 1.45, 5.6, -5.95], armourY, { bevel: 0.35, rot: [-4, 0, 0], pivot: [X, 4, -6] })
	paw(fl, s, X, -6.4, 'paw')
	// back: a big thigh, a long shank back to the hock, a near-upright foot
	const bu = kit.bone(`leg_back_${side}`, [X, 13.4, 9], body)
	lib.seg(bu, 'thigh', limb, [X, 14.0, 9.2], [X, 8.2, 6.6], [3.5, 5.6], [2.7, 3.0], { curve: 0.6 })
	const bl = kit.bone(`leg_back_${side}_lower`, [X, 8.2, 6.6], bu)
	lib.joint(bl, 'stifle', limb, [X, 8.2, 6.7], [1.4, 1.35, 1.45])
	lib.seg(bl, 'shank', limb, [X, 8.3, 6.6], [X, 3.6, 10.6], [2.4, 2.6], [1.9, 2.0])
	lib.joint(bl, 'hock', limb, [X, 3.6, 10.6], [1.05, 1.05, 1.15])
	kit.arc(bl, 'hock_spur', bone, { at: [X, 3.9, 11.4], plane: 'yz', angle: -120, bend: 10, count: 2, len: 0.8, size: [0.6, 0.6], size_end: [0.25, 0.25] })
	lib.seg(bl, 'foot', limb, [X, 3.8, 10.6], [X, 1.2, 9.9], [1.8, 1.9], [1.7, 1.8], { steps: 1 })
	paw(bl, s, X, 9.4, 'paw')
})

// ---------------------------------------------------------------------------------------------- neck and head
const neck = kit.bone('neck', [0, 13.4, -9], body)
lib.seg(neck, 'neck', hide, [0, 12.2, -9.4], [0, 15.6, -14.2], [6.6, 6.4], [5.0, 4.8], { steps: 3, curve: 0.3 })
for (let i = 0; i < 3; i++) kit.round(neck, `neck_plate_${i}`, [-2.4 + i * 0.3, 15.6 - i * 0.2, -10.8 - i * 1.6], [2.4 - i * 0.3, 16.5 - i * 0.2, -8.8 - i * 1.6], armour, { bevel: [0.5, 0.3, 0.4], rot: [-18, 0, 0], pivot: [0, 16, -9.8 - i * 1.6] })

const head = kit.bone('head', [0, 15.6, -13], neck)
// cranium and the bone mask over it
kit.ball(head, 'skull', [0, 16.9, -16.3], [3.3, 2.6, 3.3], bone, { slices: 4, flat: 0.32 })
kit.round(head, 'mask_top', [-2.9, 18.6, -19.4], [2.9, 19.5, -14.2], bone, { bevel: [0.8, 0.3, 0.6], rot: [6, 0, 0], pivot: [0, 19, -16] })
kit.box(head, 'brow', [-3.0, 18.0, -20.0], [3.0, 18.9, -19.2], bone, { rot: [16, 0, 0], pivot: [0, 18.4, -19.6] })
kit.arc(head, 'crest', bone, { at: [0, 19.2, -18.6], plane: 'yz', angle: -60, bend: -10, count: 4, len: 1.3, size: [0.6, 1.2], size_end: [0.3, 0.5] })
kit.sides((s, side) => {
	kit.box(head, `eye_${side}`, [s * 0.75, 16.9, -19.9], [s * 2.55, 17.75, -19.45], eye, { rot: [0, 0, s * -14], pivot: [s * 1.65, 17.3, -19.7], hide: ['back'] })
	kit.box(head, `socket_${side}`, [s * 0.6, 16.6, -19.75], [s * 2.8, 18.05, -19.2], lib.flat('#1b1820'), { rot: [0, 0, s * -14], pivot: [s * 1.65, 17.3, -19.6], hide: ['back'] })
	kit.box(head, `cheek_${side}`, [s * 2.0, 14.6, -19.0], [s * 3.4, 16.9, -14.6], bone, { rot: [0, s * 12, s * 6], pivot: [s * 2.7, 15.6, -17] })
	kit.box(head, `cheek_line_${side}`, [s * 3.05, 15.6, -18.4], [s * 3.5, 15.95, -15.6], lib.flat(STRIPE), { rot: [0, s * 12, s * 6], pivot: [s * 2.7, 15.6, -17] })
})
// muzzle narrowing to a dark nose, upper lip with a row of teeth and two long fangs
lib.seg(head, 'muzzle', bone, [0, 15.9, -18.2], [0, 15.5, -22.6], [4.6, 2.8], [3.0, 2.2], { steps: 3, bevel: 0.45 })
kit.round(head, 'nose', [-0.9, 16.2, -22.8], [0.9, 17.0, -22.0], lib.flat('#2a2933'), { bevel: 0.25 })
kit.box(head, 'palate', [-1.7, 14.45, -22.2], [1.7, 14.9, -17.2], gums)
for (let i = 0; i < 5; i++) kit.box(head, `tooth_up_${i}`, [-1.35 + i * 0.6, 14.1, -21.9 + Math.abs(i - 2) * 0.35], [-0.95 + i * 0.6, 14.5, -21.5 + Math.abs(i - 2) * 0.35], teeth)
kit.sides((s) => kit.arc(head, `fang_${s}`, teeth, { at: [s * 1.45, 14.6, -21.5], plane: 'yz', angle: 172, bend: -12, count: 2, len: 1.1, size: [0.5, 0.6], size_end: [0.25, 0.25] }))
kit.sides((s, side) => {
	const ear = kit.bone(`ear_${side}`, [s * 2, 18.4, -15], head)
	kit.arc(ear, 'ear', bone, { at: [s * 2.1, 18.6, -15.0], plane: 'yz', angle: -16, bend: -6, count: 3, len: 1.0, size: [1.5, 1.2], size_end: [0.45, 0.5] })
	kit.box(ear, 'ear_inner', [s * 1.75, 19.0, -15.75], [s * 2.45, 20.4, -15.55], lib.flat('#9eb3cf'), { rot: [-12, 0, 0], pivot: [s * 2.1, 18.8, -15.6] })
})

const jaw = kit.bone('jaw', [0, 15, -15], head)
lib.seg(jaw, 'jaw', bone, [0, 14.1, -15.4], [0, 13.9, -22.0], [4.4, 1.6], [2.8, 1.2], { steps: 3, bevel: 0.35 })
kit.box(jaw, 'tongue', [-1.3, 14.45, -21.0], [1.3, 14.75, -16.4], lib.flat('#5b2d3e'))
for (let i = 0; i < 4; i++) kit.box(jaw, `tooth_low_${i}`, [-1.15 + i * 0.6, 14.4, -21.7 + Math.abs(i - 1.5) * 0.3], [-0.8 + i * 0.6, 14.9, -21.35 + Math.abs(i - 1.5) * 0.3], teeth)
kit.locator('cero_origin', jaw, [0, 15, -23])
kit.bone('cero', [0, 15, -23], jaw)

// ---------------------------------------------------------------------------------------------- tail
const TAIL = [[0, 14.4, 11.6], [0, 13.972, 14.215], [0, 13.131, 16.647], [0, 12.028, 19.01], [0, 10.813, 21.415], [0, 9.636, 23.973], [0, 8.648, 26.798]]
const tails = []
TAIL.forEach((p, k) => tails.push(kit.bone(`tail_${k + 1}`, p, k ? tails[k - 1] : body)))
const tailPaint = lib.plates(HIDE, { axis: 'y', period: 1.5, width: 0.3, seam: '#8f97a8' })
lib.chain(tails, TAIL, [0, 8.0, 29.4], tailPaint, (t) => [3.0 - 2.0 * t, 3.0 - 2.0 * t], { name: 'tail' })
kit.arc(tails[6], 'tail_barb', bone, { at: [0, 8.1, 29.1], plane: 'yz', angle: -110, bend: 8, count: 3, len: 1.0, size: [0.9, 0.9], size_end: [0.25, 0.25] })

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish()
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
