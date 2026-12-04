// Cirucci, Resurreccion Golondrina, remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\privaron_cirucci_released.js
//
// Matched to BlockbenchRemake/references.md: the mask becomes a beak-like headpiece (a bone crown over the head, a
// hooked beak over the brow, glowing eye slits, a crest of feathers) with a big feathery mane: white plumes hang from
// the head down both sides (on the rig's twin-tail bones) and a cape of long feathers runs down the back past the
// legs. Two great wings, each with ten steel crescent blades in place of feathers (six on the inner bone, four on
// the outer) under a bone spar and a covert of small white feathers; large disc armour round the shoulders; long
// slender arms in steel forearm guards ending in three large hooked claws; a fitted feather bodice over a skirt of
// pointed feathers; a long swallow tail. Bones and pivots are the current model's.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const L = require(path.resolve('BlockbenchRemake/scripts/lib_privaron.js'))(kit)

kit.start('privaron_cirucci_released', { px: 2 })

const P = L.ciruSpec()
const scales = (p) => {
	// a bodice of small overlapping white feathers
	const row = Math.floor(p.y / 0.9), q = ((p.face == 'left' || p.face == 'right' ? p.z : p.x) + row * 0.45) / 0.9
	const f = ((q % 1) + 1) % 1, g = ((p.y / 0.9) % 1 + 1) % 1
	if (g < 0.18 && Math.abs(f - 0.5) > 0.25) return '#c9c4d2'
	return g > 0.75 ? '#fbfaf8' : '#ecebf0'
}
const me = L.person({ ...P, torso: scales, collar: 'none', sleeves: 'fitted', hands: false })
L.ciruHead(me.F, P, true)
L.ciruTails(P, me.F.head, true)
const { body, H, Sx, Sy, W, cd } = me

const steel = kit.surface((p) => {
	if (p.face != 'up' && p.face != 'down' && p.i == 0) return '#f2f7fa'
	return kit.mix('#b9c4ce', '#7f8b97', kit.noise(p.x, p.y, p.z, 1.2, 13) * 0.8)
}, { noise: 0.03, rim: 0.12 })
const claw = L.flat('#e9e4d6', 0.03, 0.1)

// ---------------------------------------------------------------------------------------------- arms
kit.sides((s, side) => {
	const arm = me.arms[side], hx = s * (Sx + 0.95)
	// disc armour round the shoulder: a thick round plate standing out from the shoulder
	kit.round(arm, 'disc', [s * (Sx + 1.6), Sy - 2.3, -2.6], [s * (Sx + 2.25), Sy + 2.9, 2.6], steel, { bevel: [0, 1.4, 1.4], axes: 'yz' })
	kit.box(arm, 'disc_boss', [s * (Sx + 2.2), Sy - 0.3, -0.8], [s * (Sx + 2.55), Sy + 1.0, 0.8], L.bone)
	// long steel forearm guard running past the wrist, three large hooked claws
	kit.taper(arm, 'guard', steel, { a: [hx, Sy - 4.2, -0.05], b: [hx, 9.6, -0.2], ra: [2.3, 2.4], rb: [1.6, 1.8], steps: 3, bevel: 0.4 })
	for (let k = 0; k < 3; k++) kit.arc(arm, `claw_${k}`, claw, { at: [hx + s * (k - 1) * 0.15, 9.8, -0.7 + k * 0.6], plane: 'yz', angle: 172 + (k - 1) * 4, bend: -38, count: 2, len: 1.5, size: [0.55, 0.6], size_end: [0.18, 0.2] })
})

// ---------------------------------------------------------------------------------------------- mane down the back
for (let row = 0; row < 2; row++) for (let k = 0; k < 4; k++) {
	const x = (k - 1.5) * 1.35
	kit.arc(body, `cape_${row}_${k}`, L.feather, { at: [x, Sy + 1.2 - row * 6.5, cd + 0.4 + row * 0.35], plane: 'yz', angle: 176 - row * 3, bend: -2, count: 2, len: row ? 4.4 : 3.6, size: [1.6, 0.35], size_end: [1.0, 0.3], overlap: 0.1 })
}

// ---------------------------------------------------------------------------------------------- skirt of pointed feathers
const point = (bot) => kit.surface((p) => {
	if (p.face == 'up' || p.face == 'down') return '#cfcad8'
	const d = (p.y - bot) / 1.4, half = (p.w - 1) / 2
	if (d < 1 && Math.abs(p.i - half) > d * (half + 0.5)) return null
	return (p.face == 'front' || p.face == 'back') && Math.abs(p.i - half) < 0.6 ? '#d2cdda' : '#f7f6f4'
}, { noise: 0.02, rim: 0.05 })
L.skirt('upper', { n: 10, top: H + 1.4, bottom: H - 1.8, R: 2.2, tilt: 26, paint: point(H - 1.8), bone: () => body })
const front_left = kit.bone('skirt_front_left', [2.58, 12.9, -3.2], body)
const front_right = kit.bone('skirt_front_right', [-2.58, 12.9, -3.2], body)
const back = kit.bone('skirt_back', [0, 12.9, 3.1], body)
L.skirt('lower', { n: 10, top: H + 0.4, bottom: 5.0, R: 2.5, tilt: 20, paint: point(5.0), bone: (a) => Math.abs(a) < 110 ? back : a > 0 ? front_left : front_right })

// ---------------------------------------------------------------------------------------------- swallow tail
const t1 = kit.bone('tail_1', [0, 11.352, 2.924], body, [-28, 0, 0])
kit.taper(t1, 'stem', L.feather, { axis: 'z', a: [0, 11.35, 2.4], b: [0, 10.4, 6.3], ra: [2.0, 1.0], rb: [1.6, 0.8], steps: 1 })
const t2 = kit.bone('tail_2', [0, 10.32, 6.02], t1, [-8, 0, 0])
kit.taper(t2, 'stem', L.feather, { axis: 'z', a: [0, 10.35, 5.9], b: [0, 9.3, 9.3], ra: [1.6, 0.8], rb: [1.3, 0.7], steps: 1 })
const t3 = kit.bone('tail_3', [0, 9.288, 9.116], t2, [-8, 0, 0])
for (const [k, a, len] of [[0, -16, 4.2], [1, -6, 3.4], [2, 6, 3.4], [3, 16, 4.2]]) {
	kit.arc(t3, `tail_feather_${k}`, L.feather, { at: [(k - 1.5) * 0.4, 9.3, 9.0], plane: 'xz', angle: a, bend: a > 0 ? 3 : -3, count: 3, len, size: [1.0, 0.35], size_end: [0.4, 0.25], overlap: 0.1 })
}

// ---------------------------------------------------------------------------------------------- wings
const crescent = (bone, name, at, s, len) => {
	// a steel crescent hanging from the spar: widening, then narrowing to a point, curved outward
	kit.arc(bone, name, steel, { at, plane: 'xy', angle: s * 185, bend: s * -24, count: 3, len: len / 3, size: [1.7, 0.22], size_end: [0.35, 0.2], overlap: 0.15 })
}
kit.sides((s, side) => {
	const inner = kit.bone(`wing_${side}`, [s * 1.548, 18.576, 3.096], body, [0, 0, s * -24])
	kit.taper(inner, 'spar', L.bone, { axis: 'x', a: [s * 1.5, 18.6, 3.1], b: [s * 12.0, 18.6, 3.1], ra: [1.1, 0.9], rb: [0.8, 0.7], steps: 2 })
	for (let k = 0; k < 3; k++) kit.box(inner, `covert_${k}`, [s * (2.6 + k * 3.0), 17.4, 2.85], [s * (5.6 + k * 3.0), 19.4, 3.35], L.feather, { rot: [0, 0, s * 8], pivot: [s * (2.6 + k * 3.0), 18.6, 3.1] })
	for (let k = 0; k < 6; k++) crescent(inner, `blade_${k}`, [s * (3.0 + k * 1.6), 18.2, 3.1 + (k % 2) * 0.3], s, 6.0 + k * 0.4)
	const outer = kit.bone(`wing_${side}_outer`, [s * 11.868, 18.576, 3.096], inner, [0, 0, s * 34])
	kit.taper(outer, 'spar', L.bone, { axis: 'x', a: [s * 11.8, 18.6, 3.1], b: [s * 20.0, 18.6, 3.1], ra: [0.8, 0.7], rb: [0.45, 0.45], steps: 2 })
	for (let k = 0; k < 2; k++) kit.box(outer, `covert_${k}`, [s * (12.5 + k * 3.2), 17.6, 2.88], [s * (15.5 + k * 3.2), 19.3, 3.32], L.feather, { rot: [0, 0, s * 8], pivot: [s * (12.5 + k * 3.2), 18.6, 3.1] })
	for (let k = 0; k < 4; k++) crescent(outer, `blade_${k}`, [s * (12.8 + k * 1.9), 18.2, 3.1 + (k % 2) * 0.3], s, 8.0 - k * 0.6)
})

const borrowed = kit.borrow()
const summary = await kit.finish({ poses: [['move.fly', 0.3], ['attack.strike', 0.3]] })
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
