// Apacci (Adjuchas): the white deer, remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\adjuchas_apacci.js
//
// Design/HollowRoster.md: "Deer quadruped. Antlers. Fast kicks, Cero from antlers." BlockbenchRemake/references.md
// (from the Bleach Wiki): deer-like, a horn on the forehead as well as large antlers, grey skin with a brown coat
// of fur over the back half of the body.
// A slender deer: a deep chest and a slim waist lofted from rounded slices, a long neck rising forward, thin legs
// with real joints (the hind leg bends back at the hock) and small split dark hooves. The skin is grey; from the
// middle of the back a shaggy brown coat covers the hindquarters, the tops of the hind legs and the tail, with a
// raised edge and tufts hanging along its lower rim. Bone plates run down the front half of the back, a Hollow
// hole sits on each flank in front of the coat. The white skull mask has a brow ridge, pink eyes on the sides of
// the head, a long muzzle with a dark nose and a separate jaw; leaf ears stand out sideways. A single horn rises
// from the forehead; tall antlers rise up and back behind it, each with three forward tines, their tips glowing
// pink where the Cero gathers (cero_origin between them). Bones, pivots and the locator are those of the mod's
// current model (legs sit 0.6 wider).
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const lib = require(path.resolve('BlockbenchRemake/scripts/lib_adjuchas.js'))(kit)

kit.start('adjuchas_apacci', { px: 2 })

// ---------------------------------------------------------------------------------------------- shape
// [z, centre y, width, height]
const BODY = [
	[-9.4, 19.0, 6.4, 5.6], [-8.0, 18.6, 9.2, 7.6], [-5.6, 18.4, 10.4, 8.4], [-2.6, 18.7, 9.8, 7.4],
	[0.4, 19.1, 8.6, 6.0], [3.4, 19.3, 9.2, 6.2], [6.4, 19.5, 10.0, 6.8], [8.8, 19.7, 9.0, 6.2], [10.4, 20.0, 6.0, 4.2],
]
const HOLE = { z: -2.6, y: 18.4, r: 1.15 }
const COAT_Z = 0.6
const PINK = '#ff6fbf'

// ---------------------------------------------------------------------------------------------- materials
const WHITE = '#f1eee8', HIDE = '#8f9199', HIDE_L = '#a7a9b1', FUR = '#7b5333', FUR_D = '#573a23'
// shaggy brown fur: streaks that run down the body, darker in the gaps
const furColour = (p) => { const n = kit.noise(p.x * 2.2, p.y * 0.5, p.z * 2.2, 2, 17); return n > 0.62 ? kit.scale(FUR, 1.15) : n < 0.35 ? FUR_D : FUR }
const fur = kit.surface(furColour, { noise: 0.06, rim: 0.12, shade: (p) => 0.86 + 0.14 * Math.min(1, p.y / 20) })
const hide = kit.surface((p) => {
	if (p.face == 'left' || p.face == 'right') {
		const d = Math.hypot(p.z - HOLE.z, p.y - HOLE.y)
		if (d < HOLE.r) return d < HOLE.r - 0.45 ? '#07060a' : '#1d1a22'
		if (d < HOLE.r + 0.4) return '#ffffff'
	}
	if (p.face == 'down' || p.y < 16.4) return kit.scale(HIDE, 0.94)
	return kit.mix(HIDE, HIDE_L, kit.noise(p.x, p.y, p.z, 3, 2))
}, { noise: 0.04, rim: 0.08, shade: (p) => 0.84 + 0.16 * Math.min(1, p.y / 20) })
const armour = lib.plates(WHITE, { axis: 'z', period: 2.2, seam: '#9a9488' })
const bone = lib.bone(WHITE)
const leg = kit.surface((p) => kit.mix(HIDE, HIDE_L, kit.noise(p.x, p.y, p.z, 2, 4)), { noise: 0.03, rim: 0.1, shade: lib.ground(16, 0.76) })
const hoof = lib.flat('#26222a', { noise: 0.05 })
const dark = lib.flat('#121016')
const antler = kit.surface((p) => kit.mix('#f4f1ea', '#d8d2c6', kit.noise(p.x, p.y, p.z, 2, 8)), { noise: 0.03, rim: 0.06 })
const tip = kit.surface((p) => ({ c: p.face == 'up' || p.j < 1 ? '#ffd6f0' : PINK, glow: true }), { noise: 0, rim: 0 })
const eyeSide = (face) => lib.eye(PINK, { face, core: '#ffe4f4', edge: '#9a2a68', sy: 1.3 })

// ---------------------------------------------------------------------------------------------- bones
const root = kit.bone('root', [0, 0, 0])
const body = kit.bone('body', [0, 17, 0], root)

// ---------------------------------------------------------------------------------------------- torso
lib.loft(body, 'torso', hide, BODY)
lib.loft(body, 'chest', hide, [[-8.8, 15.4, 4.4, 2.0], [-6.6, 14.6, 5.4, 2.2], [-3.6, 15.0, 5.0, 2.0], [-1.4, 15.8, 3.6, 1.6]], { bevel: 0.35 })
kit.sides((s) => {
	kit.ball(body, `shoulder_${s}`, [s * 3.9, 20.0, -5.4], [1.4, 2.4, 2.4], hide, { slices: 3, flat: 0.35 })
	kit.ball(body, `haunch_${s}`, [s * 3.9, 19.8, 6.8], [1.6, 2.8, 3.0], fur, { slices: 3, flat: 0.35 })
})
// bone strip along the front half of the back, from the withers to the coat
for (let i = 0; i < 4; i++) {
	const z = -7.6 + i * 2.2, s = lib.at(BODY, z + 1.1), top = s.y + s.h / 2, w = 3.4 - Math.abs(i - 3) * 0.2
	kit.round(body, `back_plate_${i}`, [-w / 2, top - 0.5, z], [w / 2, top + 0.45, z + 2.5], armour, { axes: 'xy', bevel: [0.6, 0.3, 0], rot: [-6, 0, 0], pivot: [0, top, z] })
}
// a bone collar around the base of the neck
kit.round(body, 'collar', [-3.6, 19.6, -10.2], [3.6, 22.2, -8.2], armour, { bevel: [0.8, 0.5, 0.4], rot: [-30, 0, 0], pivot: [0, 21, -9.2] })

// the brown coat over the back half: a shell a little larger than the body, with a raised front edge and
// tufts hanging along its lower rim
const COAT = BODY.filter(st => st[0] >= COAT_Z - 0.01).map(([z, y, w, h]) => [z, y + 0.35, w + 0.9, h + 0.5])
COAT.unshift([COAT_Z, ...(() => { const a = lib.at(BODY, COAT_Z); return [a.y + 0.35, a.w + 0.9, a.h + 0.5] })()])
lib.loft(body, 'coat', fur, COAT)
for (let i = 0; i < 5; i++) {
	const z = COAT_Z + 0.4 + i * 2.1, st = lib.at(COAT, z + 0.5), low = st.y - st.h / 2 + 0.6
	kit.sides((s) => kit.box(body, `tuft_${s}_${i}`, [s * (st.w / 2 - 0.6), low - 1.1 - (i % 2) * 0.4, z], [s * (st.w / 2 - 0.05), low, z + 1.2], fur, { rot: [-8, 0, 0], pivot: [0, low, z] }))
}
for (let i = 0; i < 3; i++) {
	const st = lib.at(COAT, COAT_Z), top = st.y + st.h / 2, w = st.w * (0.9 - i * 0.25)
	kit.box(body, `ruff_${i}`, [-w / 2, top - 0.5 - i * 0.6, COAT_Z - 0.6 + i * 0.1], [w / 2, top + 0.3 - i * 0.6, COAT_Z + 0.4], fur, { rot: [-20, 0, 0], pivot: [0, top, COAT_Z] })
}

// ---------------------------------------------------------------------------------------------- legs
function hooves(bone_, x, z, name) {
	kit.sides((t) => kit.round(bone_, `${name}_${t}`, [x + t * 0.08, 0, z - 1.4], [x + t * 0.85, 1.4, z + 0.9], hoof, { bevel: [0.2, 0.2, 0.35] }))
}
kit.sides((s, side) => {
	const X = s * 3.3
	const fu = kit.bone(`leg_front_${side}`, [s * 2.2, 15.6, -5.4], body)
	lib.seg(fu, 'upper', leg, [X, 17.0, -5.4], [X, 8.4, -5.0], [2.6, 3.6], [1.5, 1.7], { steps: 3, curve: 0.35 })
	const fl = kit.bone(`leg_front_${side}_lower`, [s * 2.3, 8.4, -5], fu)
	lib.joint(fl, 'knee', leg, [X, 8.4, -5.1], [0.85, 0.9, 0.9])
	lib.seg(fl, 'cannon', leg, [X, 8.4, -5.0], [X, 1.3, -5.3], [1.35, 1.45], [1.15, 1.25], { steps: 2, bevel: 0.2 })
	kit.ball(fl, 'fetlock', [X, 1.9, -5.2], [0.75, 0.7, 0.8], leg, { slices: 3 })
	hooves(fl, X, -5.4, 'hoof')
	const bu = kit.bone(`leg_back_${side}`, [s * 2.3, 17.4, 7], body)
	lib.seg(bu, 'thigh', kit.surface((p) => p.y > 13.4 ? furColour(p) : kit.mix(HIDE, HIDE_L, kit.noise(p.x, p.y, p.z, 2, 4)), { noise: 0.05, rim: 0.1 }), [X, 18.8, 6.6], [X, 12.2, 6.2], [2.8, 5.0], [2.0, 2.6], { steps: 2, curve: 0.5 })
	lib.seg(bu, 'gaskin', leg, [X, 12.6, 6.2], [X, 7.6, 9.6], [1.8, 2.2], [1.3, 1.5], { steps: 2 })
	const bl = kit.bone(`leg_back_${side}_lower`, [s * 2.4, 7.6, 9.6], bu)
	lib.joint(bl, 'hock', leg, [X, 7.6, 9.7], [0.8, 0.85, 0.95])
	lib.seg(bl, 'cannon', leg, [X, 7.8, 9.6], [X, 1.3, 8.8], [1.3, 1.4], [1.15, 1.25], { steps: 2, bevel: 0.2 })
	kit.ball(bl, 'fetlock', [X, 1.9, 8.8], [0.75, 0.7, 0.8], leg, { slices: 3 })
	hooves(bl, X, 8.6, 'hoof')
})

// ---------------------------------------------------------------------------------------------- neck and head
const neck = kit.bone('neck', [0, 19, -6.8], body)
lib.seg(neck, 'neck', hide, [0, 18.8, -7.6], [0, 27.6, -10.8], [4.8, 5.6], [3.0, 3.4], { steps: 4, curve: 0.2 })
for (let i = 0; i < 3; i++) kit.round(neck, `throat_${i}`, [-1.3, 20.4 + i * 2.2, -11.0 + i * 0.6], [1.3, 22.4 + i * 2.2, -10.2 + i * 0.6], lib.plates('#f6f3ee', { axis: 'y', period: 2.2, seam: '#b9b2a6' }), { bevel: 0.3, rot: [-20, 0, 0], pivot: [0, 21 + i * 2.2, -10.6 + i * 0.6] })

const head = kit.bone('head', [0, 27, -10.4], neck)
kit.ball(head, 'skull', [0, 28.7, -11.9], [2.7, 2.3, 2.8], bone, { slices: 3, flat: 0.35 })
const browPaint = kit.surface((p) => p.face == 'front' && Math.abs(p.x) + Math.abs(p.y - 30.1) * 0.8 < 0.55 ? PINK : kit.mix(WHITE, '#d8d2c6', kit.noise(p.x, p.y, p.z, 2, 3)), { noise: 0.03, rim: 0.06 })
kit.round(head, 'brow', [-2.6, 29.6, -14.3], [2.6, 30.8, -12.6], browPaint, { bevel: [0.5, 0.3, 0.3], rot: [10, 0, 0], pivot: [0, 30, -13.3] })
lib.seg(head, 'muzzle', bone, [0, 28.4, -13.0], [0, 27.4, -18.4], [3.4, 3.0], [2.0, 2.0], { steps: 3, bevel: 0.35 })
kit.round(head, 'nose', [-0.9, 27.5, -18.7], [0.9, 28.5, -18.0], dark, { bevel: 0.2 })
kit.sides((s, side) => {
	kit.box(head, `eye_${side}`, [s * 2.35, 28.3, -13.4], [s * 2.8, 29.3, -12.0], eyeSide(s > 0 ? 'left' : 'right'), { rot: [0, s * 14, 0], pivot: [s * 2.6, 28.8, -12.7] })
	kit.box(head, `cheek_${side}`, [s * 1.3, 26.8, -15.4], [s * 2.2, 28.4, -12.6], bone, { rot: [0, s * -10, 0], pivot: [s * 1.8, 27.6, -14] })
	kit.box(head, `cheek_mark_${side}`, [s * 1.7, 27.3, -15.0], [s * 2.0, 27.7, -13.0], lib.flat(PINK), { rot: [0, s * -10, 0], pivot: [s * 1.8, 27.6, -14] })
	const ear = kit.bone(`ear_${side}`, [s * 1.8, 29.2, -10.6], head)
	kit.arc(ear, 'ear', bone, { at: [s * 1.9, 29.4, -10.6], plane: 'xy', angle: s * 62, bend: s * 12, count: 3, len: 1.3, size: [1.4, 0.6], size_end: [0.6, 0.4] })
	kit.box(ear, 'ear_inner', [s * 2.4, 29.6, -11.0], [s * 3.4, 30.4, -10.85], lib.flat('#f2b6d6'), { rot: [0, 0, -s * 62], pivot: [s * 1.9, 29.4, -10.6] })
})

// antlers: the main beam rises up and back, leaning out; three tines reach forward from it
kit.sides((s, side) => {
	const a = kit.bone(`antler_${side}`, [s * 1.3, 30.2, -12.0], head, [0, 0, s * 22])
	kit.ball(a, 'burr', [s * 1.3, 30.4, -12.0], [0.8, 0.5, 0.8], antler, { slices: 2 })
	let at = [s * 1.3, 30.4, -12.0], ang = -8
	const beam = [[3, 1.4, 0.9], [3, 1.3, 0.75], [3, 1.2, 0.6]]
	beam.forEach(([count, len, size], k) => {
		const end = kit.arc(a, `beam_${k}`, antler, { at, plane: 'yz', angle: ang, bend: -6, count, len, size: [size, size], size_end: [size * 0.85, size * 0.85] })
		at = end.at; ang = end.angle
		const tine = kit.arc(a, `tine_${k}`, antler, { at: [at[0], at[1] - 0.3, at[2]], plane: 'yz', angle: 58 - k * 8, bend: -18, count: 3, len: 1.5 - k * 0.15, size: [0.7, 0.7], size_end: [0.4, 0.4] })
		kit.box(a, `tine_tip_${k}`, [tine.at[0] - 0.16, tine.at[1] - 0.2, tine.at[2] - 0.16], [tine.at[0] + 0.16, tine.at[1] + 0.35, tine.at[2] + 0.16], tip, { rot: [tine.angle, 0, 0], pivot: tine.at })
	})
	kit.box(a, 'beam_tip', [at[0] - 0.22, at[1] - 0.2, at[2] - 0.22], [at[0] + 0.22, at[1] + 0.6, at[2] + 0.22], tip, { rot: [ang, 0, 0], pivot: at })
})
// the single horn on the forehead, in front of the antlers
kit.ball(head, 'horn_base', [0, 30.6, -13.4], [0.8, 0.5, 0.8], antler, { slices: 2 })
kit.arc(head, 'horn', antler, { at: [0, 30.6, -13.4], plane: 'yz', angle: 24, bend: -7, count: 5, len: 1.25, size: [1.1, 1.1], size_end: [0.3, 0.3] })
kit.locator('cero_origin', head, [0, 41, -9])
kit.bone('cero', [0, 41, -9], head)

const jaw = kit.bone('jaw', [0, 26.6, -11.8], head)
lib.seg(jaw, 'jaw', bone, [0, 27.0, -12.6], [0, 26.7, -17.3], [2.4, 1.0], [1.5, 0.8], { steps: 2, bevel: 0.2 })
kit.box(jaw, 'teeth', [-0.6, 27.45, -17.2], [0.6, 27.75, -16.0], lib.flat('#fbf8f0'))

// ---------------------------------------------------------------------------------------------- tail
const t1 = kit.bone('tail_1', [0, 20, 9.4], body)
const t2 = kit.bone('tail_2', [0, 21, 11], t1)
lib.chain([t1, t2], [[0, 20, 9.4], [0, 21, 11]], [0, 23.0, 12.0], fur, (t) => [2.4 - 1.2 * t, 1.8 - 0.8 * t], { name: 'tail' })
kit.box(t2, 'tail_tuft', [-0.65, 22.4, 11.3], [0.65, 23.6, 12.5], fur, { rot: [-30, 0, 0], pivot: [0, 22.6, 11.8] })

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish()
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
