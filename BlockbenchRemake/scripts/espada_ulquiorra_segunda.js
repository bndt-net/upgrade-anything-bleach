// Ulquiorra, Resurreccion Segunda Etapa, remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\espada_ulquiorra_segunda.js
//
// From BlockbenchRemake/references.md: the coat is gone, leaving a bare, slender white torso with a larger Hollow
// hole (a real hole, right through) and a black mark running down from it; black fur over the waist (fur_skirt),
// the arms and the legs, flaring at the ankles over taloned feet; claw-like fingers; a long thin tail edged with
// fur and ending in a tuft; the black bat wings, larger than in the first release; very heavy dark tear lines,
// long black hair and two long horns from the temples (horns from memory). Head and hair are L.ulquiorra in
// lib_arrancar.js; bones and pivots are the current model's, so its animations (with move.fly) fit.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const L = require(path.resolve('BlockbenchRemake/scripts/lib_arrancar.js'))(kit)

kit.start('espada_ulquiorra_segunda', { px: 2 })
const { F, B, n, SKIN, bone } = L.ulquiorra({ form: 'segunda' })

// ---------------------------------------------------------------------------------------------- materials
const fur = L.fur('#1b1a20', 11)
const furHi = L.fur('#2a2830', 12)
const claw = kit.surface('#d6d3cb', { noise: 0.02, rim: 0.05 })
const skin = kit.surface((p) => {
	const x = Math.abs(p.x)
	if (p.face == 'front' && p.y < 17.0 && x < 0.45 + (17.0 - p.y) * 0.05) return '#121116' // the mark running down from the hole
	if (p.face == 'front' && p.y > 19.9 && p.y < 20.2 && x > 0.4 && x < 2.6) return '#dcd9d2' // collarbones
	if (p.face == 'front' && p.y > 15.0 && p.y < 16.8 && x > 1.4 && x < 1.6) return '#dedbd4'
	return SKIN
}, { noise: 0.02, rim: 0.05 })

// ---------------------------------------------------------------------------------------------- legs: shaggy black fur, taloned feet
kit.sides((s, side) => {
	const leg = B[`${side}_leg`], x = s * F.legX
	kit.taper(leg, 'thigh', fur, { a: [x + s * 0.15, F.hip + 0.5, 0], b: [x + s * 0.1, 5.8, -0.1], ra: [3.4, 3.6], rb: [2.8, 3.0], steps: 3, bevel: 0.6, curve: 0.3 })
	kit.taper(leg, 'shin', fur, { a: [x + s * 0.1, 6.0, 0], b: [x + s * 0.2, 1.3, 0.1], ra: [2.7, 2.9], rb: [3.6, 3.8], steps: 3, bevel: 0.5 })
	for (let i = 0; i < 5; i++) {
		const a = (i / 5) * Math.PI * 2
		kit.arc(leg, `ankle_fur_${i}`, i % 2 ? furHi : fur, { at: [x + Math.cos(a) * 1.6, 2.4, Math.sin(a) * 1.6], plane: Math.abs(Math.cos(a)) > 0.5 ? 'xy' : 'yz', angle: 180 + (Math.abs(Math.cos(a)) > 0.5 ? Math.sign(Math.cos(a)) * -18 : Math.sign(Math.sin(a)) * -18), count: 2, len: 0.9, size: [0.9, 0.9], size_end: [0.35, 0.35] })
	}
	kit.round(leg, 'foot', [x - 1.05, 0, -2.5], [x + 1.05, 1.4, 1.2], kit.surface('#18161d', { noise: 0.04, rim: 0.1 }), { bevel: 0.4 })
	for (const t of [-0.7, 0, 0.7]) kit.arc(leg, `talon_${t}`, claw, { at: [x + t, 0.75, -2.4], plane: 'yz', angle: 95, bend: 40, count: 3, len: 0.7, size: [0.4, 0.45], size_end: [0.15, 0.15] })
	kit.arc(leg, 'talon_back', claw, { at: [x, 0.75, 1.1], plane: 'yz', angle: -95, bend: -40, count: 2, len: 0.7, size: [0.4, 0.45], size_end: [0.15, 0.15] })
})

// ---------------------------------------------------------------------------------------------- torso: bare, with the larger hole
const prof = L.prof(0.86, 0.86, 3.65)
L.torso(B.body, 'torso', skin, { y0: F.hip + 1.0, y1: n - 0.1, steps: 5, prof, hole: { y: 18.1, r: 0.95, rimW: 0.3 }, rim: kit.surface('#e2ded4', { noise: 0.02, rim: 0.1 }) })
kit.round(B.body, 'neck_base', [-1.5, n - 0.9, -1.3], [1.5, n + 0.2, 1.5], skin, { bevel: 0.4, axes: 'xz' })
// the fur at the waist on fur_skirt: a ring with tufts hanging from it
const skirt = kit.bone('fur_skirt', [0, 10.8, 0], B.body)
kit.round(skirt, 'fur_belt', [-3.45, 10.4, -2.3], [3.45, 12.4, 2.35], fur, { bevel: 0.7, axes: 'xz' })
for (let k = 0; k < 12; k++) {
	const a = (k / 12) * Math.PI * 2, x = Math.cos(a) * 3.1, z = Math.sin(a) * 2.1
	const side = Math.abs(Math.cos(a)) > 0.7
	kit.arc(skirt, `tuft_${k}`, k % 2 ? furHi : fur, { at: [x, 11.0, z], plane: side ? 'xy' : 'yz', angle: 180 + (side ? -Math.sign(x) * 14 : -Math.sign(z) * 14), count: 2, len: 1.4, size: [1.3, 1.1], size_end: [0.5, 0.4] })
}

// ---------------------------------------------------------------------------------------------- arms: black fur, claws
kit.sides((s, side) => L.arm(B[`${side}_arm`], s, F, { sleeve: fur, cuff: null, handPaint: kit.surface('#18161d', { noise: 0.04, rim: 0.08 }), claws: claw }))
kit.sides((s, side) => { for (let i = 0; i < 3; i++) kit.arc(B[`${side}_arm`], `arm_tuft_${i}`, furHi, { at: [s * (F.armX + 1.9 + F.armIn), 16.5 - i * 1.6, 0.2], plane: 'xy', angle: s * 150, bend: s * 10, count: 2, len: 0.8, size: [0.7, 1.0], size_end: [0.3, 0.3] }) })

// ---------------------------------------------------------------------------------------------- horns from the temples
kit.sides((s, side) => {
	const horn = kit.bone(`horn_${side}`, [s * 2.3, n + 5.4, -0.6], B.head, [0, 0, s * 28])
	kit.round(horn, 'horn_root', [s * 1.9, n + 4.8, -1.4], [s * 2.9, n + 6.0, 0.2], bone, { bevel: 0.3 })
	kit.arc(horn, 'horn', bone, { at: [s * 2.4, n + 5.6, -0.6], plane: 'yz', angle: -4, bend: -5, count: 7, len: 1.55, size: [1.1, 1.2], size_end: [0.28, 0.28] })
})

// ---------------------------------------------------------------------------------------------- tail: thin, fur-edged, tufted
const tz = [2.61, 6.39, 10.17, 13.95, 17.73, 22.2]
const tails = []
for (let i = 0; i < 5; i++) tails.push(kit.bone(`tail_${i + 1}`, [0, 9.9, tz[i]], i ? tails[i - 1] : B.body, i ? [6, 0, 0] : [-35, 0, 0]))
tails.forEach((t, i) => {
	const r = 0.8 - i * 0.06
	kit.box(t, 'tail', [-r / 2, 9.9 - r / 2, tz[i] - 0.05], [r / 2, 9.9 + r / 2, tz[i + 1] + 0.05], kit.surface('#1c1b21', { noise: 0.04, rim: 0.1 }))
	kit.box(t, 'tail_fur', [-0.12, 9.9 - r / 2 - 0.5, tz[i] + 0.2], [0.12, 9.9 - r / 2 + 0.05, tz[i + 1] - 0.2], furHi)
})
const tip = tails[4]
for (let k = 0; k < 5; k++) kit.arc(tip, `tuft_${k}`, k % 2 ? furHi : fur, { at: [(k - 2) * 0.35, 9.9 + ((k % 2) - 0.5) * 0.4, 21.4], plane: 'xz', angle: (k - 2) * 12, count: 2, len: 1.2, size: [0.6, 0.6], size_end: [0.2, 0.2] })

// ---------------------------------------------------------------------------------------------- wings: larger
kit.sides((s, side) => {
	const inner = kit.bone(`wing_${side}`, [s * 1.44, 19.8, 3.6], B.body, [0, 0, -s * 22])
	const outer = kit.bone(`wing_${side}_outer`, [s * 15.84, 19.8, 3.6], inner, [0, 0, s * 30])
	L.batWing(inner, outer, s, { Y: 19.8, X0: 1.44, X1: 15.84, X2: 28.9, z: 3.6, drop: [6.5, 10.5, 13.0], ribs1: 3, ribs2: 3, thick: 1.1, scallop: 2.0 })
})

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish({ poses: [['move.walk', 0.3], ['move.fly', 0.3], ['attack.strike', 0.3]] })
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
