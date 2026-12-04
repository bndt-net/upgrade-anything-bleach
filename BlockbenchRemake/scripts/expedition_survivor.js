// The expedition survivor, remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\expedition_survivor.js
//
// npc_expedition_survivor.py: the last Soul Reaper of a lost camp in Hueco Mundo. A torn, sand-stained shihakusho
// (black faded to dusty grey-brown, sand caked along the hems): the right sleeve ripped off at the shoulder and that
// arm bandaged from shoulder to wrist (a stain on the upper arm), the left sleeve ragged, the hakama hems in
// tatters; a sand-coloured scarf wound round the neck with a tail down the back; messy dark hair with a dirty
// headband; a tired, hollow-cheeked face with dark rings under the eyes and stubble. A battered water gourd and his
// sheathed katana at the hip. Built on the shared person in lib_exiles.js; bones and pivots are the current model's.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const L = require(path.resolve('BlockbenchRemake/scripts/lib_exiles.js'))(kit)

kit.start('expedition_survivor', { px: 2 })

const K = 11.4 / 11.04
// ---------------------------------------------------------------------------------------------- materials
const FADED = '#4f4842', SAND = '#b9a27a', SKIN = '#d8b08a'
const shihakusho = L.fabric((p) => {
	// white under-collar showing in the V of the kosode
	if (p.face == 'front' && p.y > 17.4 && Math.abs(Math.abs(p.x) - (21.8 - p.y) * 0.34) < 0.3) return '#c9c0ad'
	return FADED
}, { seed: 3, dirt: 0.35, dirtColor: SAND, dirtLow: 14 })
const hakama = L.fabric((p) => {
	// pleats down the front
	if (p.face == 'front' && Math.abs(((p.x + 10) % 1.2) - 0.6) < 0.08) return kit.scale(FADED, 0.75)
	return FADED
}, { seed: 4, fold: 1.3, dirt: 0.45, dirtColor: SAND, dirtLow: 6 })
const tatter = kit.surface((p) => L.dirt(kit.scale(FADED, 0.95), p, 0.6, SAND, 6), { noise: 0.05, rim: 0 })
const bandage = kit.surface((p) => {
	let c = '#d5ccb6'
	if ((((p.y * 1.1 + p.x * 0.6 + p.z * 0.6) % 0.85) + 0.85) % 0.85 < 0.13) c = '#a99f88'
	if (p.y > 16.8 && p.y < 19.2 && kit.noise(p.x * 2, p.y * 2, p.z * 2, 1.4, 6) > 0.5) c = kit.mix(c, '#8a4a36', 0.6)
	return L.dirt(c, p, 0.25, SAND)
}, { noise: 0.04, rim: 0.08 })
const scarf = L.fabric(SAND, { seed: 5, fold: 1.4, dirt: 0.2, dirtColor: '#8a7656' })
const scarfFringe = kit.surface(kit.scale(SAND, 0.9), { noise: 0.06, rim: 0 })
const hair = L.hairPaint('#26211e', 9)
const band = L.fabric('#8c8c86', { seed: 7, fold: 0.6, dirt: 0.5, dirtColor: '#7a6a50' })
const obi = L.fabric('#d8d2c2', { seed: 8, fold: 0.5, dirt: 0.4, dirtColor: SAND })
const gourdPaint = kit.surface((p) => kit.mix('#b88a46', '#7a5426', kit.noise(p.x, p.y, p.z, 1.3, 4)), { noise: 0.05, rim: 0.12 })
const black = kit.surface('#1b1a1c', { noise: 0.04, rim: 0.1 })
const wrap = kit.surface((p) => (Math.floor((p.z + p.y) * 2.4) % 2 == 0 ? '#2a2420' : '#c8bc9a'), { noise: 0.03, rim: 0 })
const guard = kit.surface('#8a7440', { noise: 0.05, rim: 0.12 })

// ---------------------------------------------------------------------------------------------- body
const P = L.person({
	k: K,
	skin: SKIN,
	torso: shihakusho, upper: shihakusho, fore: L.skin(SKIN), rightUpper: bandage, rightFore: bandage, thigh: hakama, foot: 'sandal',
	torsoShape: { chest: 7.6, waist: 6.4, hip: 6.8, depth: 4.2 },
	headShape: { w: 5.9, d: 6.1, top: 29.1, chin: 22.4 },
	brow: kit.surface('#26211e', { noise: 0, rim: 0 }), browRot: [6, -6],
	face: {
		eye: { x: 1.2, y: 26.6, w: 0.82, h: 0.38, iris: '#4a3a2a', irisR: 0.3, look: 0, lookY: -0.08, style: 'narrow', lid: '#2a1c16', ring: 0.4 },
		mouth: (p) => {
			if (p.face != 'front') return null
			if (Math.abs(p.x) < 1.0 && Math.abs(p.y - (23.75 - 0.08 * p.x * p.x)) < 0.09) return '#6a3a2e'
			return null
		},
		extra: (p, c) => {
			// hollow cheeks and stubble
			const ax = Math.abs(p.x)
			if (ax > 1.4 && ax < 2.6 && p.y > 24.2 && p.y < 25.9) c = kit.scale(c, 0.86)
			if (p.y < 24.6 && p.y > 22.9 && kit.rand(Math.round(p.x * 4), Math.round(p.y * 4), Math.round(p.z * 4), 77) > 0.62) c = kit.mix(c, '#4a3a30', 0.38)
			return L.dirt(c, p, 0.12, '#9a8466', 0)
		},
	},
})
const { B, H, body, head } = P

// kosode: crossed collar, a dirty obi, the open side of the top hanging over the hakama
kit.sides((s, side) => B.box(body, `collar_${side}`, [s * 0.8, 17.0, -2.4], [s * 1.6, 21.9, -2.05], tatter, { hide: ['back'], rot: [0, 0, s * 18], pivot: [s * 1.2, 21.9, -2.2] }))
B.taper(body, 'obi', obi, { a: [0, 12.3, 0], b: [0, 13.9, 0], ra: [7.0, 4.6], rb: [7.2, 4.7], steps: 1, bevel: 0.5 })
B.box(body, 'obi_tail', [-1.6, 11.0, -2.55], [-0.9, 12.6, -2.3], obi, { hide: ['back'] })
// hakama: wide, flaring legs with tattered hems, on the leg bones
kit.sides((s, side) => {
	const leg = P[`${side}_leg`]
	B.taper(leg, 'hakama', hakama, { a: [s * 1.95, 11.6, 0], b: [s * 2.05, 3.2, 0], ra: [3.9, 4.3], rb: [4.7, 5.1], steps: 3, bevel: 0.5 })
	const x = s * 2.05
	L.fringe(B, leg, 'hem_front', tatter, [x - 2.3, 3.3, -2.45], [x + 2.3, 3.3, -2.45], 4, { len: [0.4, 1.6], seed: s + 3 })
	L.fringe(B, leg, 'hem_back', tatter, [x - 2.3, 3.3, 2.45], [x + 2.3, 3.3, 2.45], 4, { len: [0.4, 1.8], seed: s + 5 })
	L.fringe(B, leg, 'hem_side', tatter, [x + s * 2.25, 3.3, -2.1], [x + s * 2.25, 3.3, 2.1], 3, { len: [0.4, 1.4], seed: s + 7 })
})
// right arm: sleeve ripped off at the shoulder (a torn edge), the arm bandaged to the wrist
const la = P.left_arm


L.fringe(B, body, 'torn_edge', tatter, [-3.9, 21.1, -1.6], [-3.9, 21.1, 1.6], 4, { len: [0.4, 1.0], thick: 0.4, seed: 9 })
// left arm: a wide, ragged sleeve hanging from the upper arm
B.box(la, 'sleeve', [3.7, 14.6, -1.8], [6.35, 20.8, 2.6], shihakusho, { hide: ['up'] })
L.fringe(B, la, 'sleeve_hem', tatter, [3.75, 14.7, 2.55], [3.75, 14.7, -1.75], 5, { len: [0.3, 1.5], thick: 0.3, seed: 11 })
L.fringe(B, la, 'sleeve_hem_out', tatter, [6.3, 14.7, 2.55], [6.3, 14.7, -1.75], 5, { len: [0.4, 1.9], thick: 0.3, seed: 12 })
L.fringe(B, la, 'sleeve_hem_back', tatter, [3.8, 14.7, 2.5], [6.3, 14.7, 2.5], 3, { len: [0.4, 2.4], thick: 0.3, seed: 13 })
L.fringe(B, la, 'sleeve_hem_front', tatter, [3.8, 14.7, -1.75], [6.3, 14.7, -1.75], 3, { len: [0.3, 1.2], thick: 0.3, seed: 14 })

// ---------------------------------------------------------------------------------------------- scarf
B.taper(body, 'scarf_wrap', scarf, { a: [0, 20.7, 0.1], b: [0, 23.1, 0.1], ra: [5.0, 4.6], rb: [3.7, 3.6], steps: 3, bevel: 0.8, curve: 0.4 })
B.round(body, 'scarf_knot', [0.4, 20.6, 1.6], [2.2, 22.2, 2.7], scarf, { bevel: 0.3 })
const s1 = B.bone('scarf_1', [1.33 / K, 22.08, 3.23 / K], body)
B.box(s1, 'tail', [0.5, 17.2, 2.35], [2.1, 21.2, 2.75], scarf, { rot: [-6, 0, 0], pivot: [1.3, 21.2, 2.5] })
const s2 = B.bone('scarf_2', [1.33 / K, 18.05 / K, 3.23 / K], s1)
B.box(s2, 'tail', [0.55, 13.6, 2.55], [2.05, 17.6, 2.95], scarf)
L.fringe(B, s2, 'fringe', scarfFringe, [0.6, 13.7, 2.75], [2.0, 13.7, 2.75], 5, { len: [0.4, 1.0], thick: 0.3, seed: 15 })

// ---------------------------------------------------------------------------------------------- head
H.round(head, 'hair_top', [-3.25, 27.9, -3.3], [3.25, 29.9, 3.35], hair, { bevel: 0.8 })
H.round(head, 'hair_back', [-3.25, 24.4, -0.6], [3.25, 29.2, 3.35], hair, { bevel: 0.7 })
kit.sides((s) => H.box(head, `sideburn_${s}`, [s * 2.88, 25.9, -1.1], [s * 3.2, 28.1, -0.2], hair))
const locks = []
for (let i = 0; i < 6; i++) locks.push({ at: [-2.5 + i, 28.0, -3.25], plane: 'yz', angle: 165 + (i % 2) * 10, bend: 12, count: 2, len: 0.55, size: [1.0, 0.6], size_end: [0.4, 0.4], jitter: 20 })
for (let i = 0; i < 7; i++) locks.push({ at: [-2.8 + i * 0.93, 29.6, -1.5 + (i % 3) * 1.4], plane: i % 2 ? 'xy' : 'yz', angle: i % 2 ? (i < 4 ? -55 : 55) : -60, bend: i % 2 ? (i < 4 ? -20 : 20) : -20, count: 2, len: 1.0, size: [1.0, 0.9], size_end: [0.4, 0.4], jitter: 26 })
kit.sides((s) => locks.push({ at: [s * 3.0, 28.0, -1.2], plane: 'xy', angle: s * 160, bend: s * 12, count: 2, len: 0.9, size: [0.5, 0.9], size_end: [0.3, 0.4] }))
L.locks(H, head, 'lock', hair, locks, 6)
// the short tail of hair at the nape
const ht = H.bone('hair_tail', [0, 22.08 + (26.6 - 22.8) / K, 5.13 / K], head)
for (let i = 0; i < 3; i++) H.arc(ht, `tail_${i}`, hair, { at: [-0.6 + i * 0.6, 26.0, 3.1], plane: 'yz', angle: -160 + i * 8, bend: 10, count: 3, len: 0.9, size: [0.8, 0.8], size_end: [0.35, 0.35] })
// the dirty headband with its knot and tails at the back
H.taper(head, 'headband', band, { a: [0, 27.85, 0.03], b: [0, 28.55, 0.03], ra: [7.0, 7.2], rb: [7.0, 7.2], steps: 1, bevel: 1.0 })
H.round(head, 'band_knot', [0.3, 27.7, 3.55], [1.5, 28.7, 4.05], band, { bevel: 0.2 })
const hb = H.bone('headband_tail', [0.95 / K, 22.08 + (29.45 - 22.8) / K, 4.75 / K], head)
H.box(hb, 'tail_a', [0.5, 25.6, 3.55], [1.0, 28.0, 3.75], band, { rot: [-12, 0, 6], pivot: [0.75, 28.0, 3.65] })
H.box(hb, 'tail_b', [1.1, 26.0, 3.5], [1.6, 28.0, 3.7], band, { rot: [-18, 0, -8], pivot: [1.35, 28.0, 3.6] })

// ---------------------------------------------------------------------------------------------- gourd and katana
const gb = B.bone('gourd', [-4.37 / K, 13.87 / K, -0.57 / K], body)
B.box(gb, 'cord', [-3.95, 12.2, -1.75], [-3.75, 13.6, -1.55], kit.surface('#7a6040', { noise: 0.05, rim: 0 }))
B.ball(gb, 'gourd_low', [-3.85, 9.9, -1.65], [1.2, 1.25, 1.15], gourdPaint, { slices: 3, flat: 0.4 })
B.ball(gb, 'gourd_high', [-3.85, 11.65, -1.65], [0.75, 0.7, 0.75], gourdPaint, { slices: 3, flat: 0.4 })
B.box(gb, 'gourd_neck', [-4.15, 12.1, -1.95], [-3.55, 12.5, -1.35], gourdPaint)
B.box(gb, 'stopper', [-4.05, 12.45, -1.85], [-3.65, 12.95, -1.45], kit.surface('#5a3e24', { noise: 0.05, rim: 0.1 }))
B.box(gb, 'dent', [-3.6, 9.4, -2.84], [-3.0, 10.0, -2.74], kit.surface('#6a4820', { noise: 0, rim: 0 }), { hide: ['back'] })
const sb = B.bone('scabbard_left', [5.035 / K, 11.97 / K, -2.47 / K], body, [-24, 0, 0])
const sx = 4.05
B.round(sb, 'saya', [sx - 0.38, 11.25, -2.2], [sx + 0.38, 12.05, 11.0], black, { bevel: [0.15, 0.2, 0], axes: 'xy' })
B.box(sb, 'kojiri', [sx - 0.42, 11.2, 10.8], [sx + 0.42, 12.1, 11.4], guard)
B.round(sb, 'tsuba', [sx - 0.95, 10.75, -2.75], [sx + 0.95, 12.55, -2.35], guard, { bevel: 0.3, axes: 'xy' })
B.box(sb, 'tsuka', [sx - 0.33, 11.3, -6.6], [sx + 0.33, 12.0, -2.7], wrap)
B.box(sb, 'kashira', [sx - 0.38, 11.25, -6.9], [sx + 0.38, 12.05, -6.55], guard)

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow({ pos: 1 })
const summary = await kit.finish({ poses: [['move.walk', 0.3]] })
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
