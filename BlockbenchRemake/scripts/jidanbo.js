// Jidanbo Ikkanzaka, the giant gatekeeper of the White Road Gate, remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\jidanbo.js
//
// A giant of 3.2 blocks, built wider than a man (the whole figure is 1.22 times wider than it is scaled, and the head
// larger still): a red hat with a knob and a gold tassel at each side, a big round face with heavy brows over small
// eyes, a big raised nose, ruddy cheeks, long sideburns tied off into small tufts, a short beard, and a ponytail
// hanging from the back of the head to the waist. A rough grey-brown gi worn off the left shoulder, so the left of
// the chest is bare; a short wide right sleeve over a wrapped forearm; iron armour (pauldron, three lames, an arm
// guard) on the left shoulder and upper arm; a thick twisted rope belt, gi-coloured hakama and straw sandals. In
// each hand a huge axe held forward, its broad blade hanging below the haft. Bones and pivots are the mod's;
// forearm, hakama wall, ponytail and hat-part bones are new.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const lib = require(path.resolve('BlockbenchRemake/scripts/lib_soul_society.js'))(kit)

const S = 19.2 / 11.4, WX = 9.75 / (4.75 * S)
const skin = '#d9a27a'
const P = lib.person({
	id: 'jidanbo', S, WX, WZ: 1.08, headScale: 1.2,
	skin, hair: '#2b1f17', iris: '#2a1d14', brow: '#2b1f17', lips: '#8e4c40',
	kosode: '#7d7062', hakama: '#6e6253', juban: '#b6ab98', tabi: '#d8d0bc',
	build: { chest: 8.3, waist: 8.0, depth: 5.0 },
	neckline: { angle: 30, bottom: 15.6 },
	chestPaint: (q, c) => {
		const ax = Math.abs(q.x)
		if (Math.abs(q.y - (19.8 - ax * 0.2)) < 0.25 && ax < 3 && ax > 0.4) return kit.scale(c, 0.82)
		if (q.y < 18.4 && Math.abs(q.x) < 0.25 && q.y > 16.5) return kit.scale(c, 0.8) // navel line
		return c
	},
	arms: { right: 'short_wrapped', left: 'bare' }, bareSide: 1,
	face: { eyes: 'narrow', brows: 6, browSize: [2.05, 0.75], browY: 27.85, mouth: 'plain', mouthWidth: 1.0, blush: 0.35, nose: [0.75, 1.55, 0.95] },
})
const { head, body, right_arm, left_arm } = P.bones
const H = P.H, T = P.T

// ---------------------------------------------------------------------------------------------- belly and rope belt
T.ball(body, 'belly', [0, 16.6, -1.55], [3.4, 2.3, 1.45], P.M.torso, { slices: 3, flat: 0.4 })
const rope = T.surf((q) => {
	const m = (((q.x * 1.4 + q.y * 2.2 + q.z * 1.4) % 1) + 1) % 1
	return m < 0.35 ? '#8f7a52' : '#cdb784'
}, { noise: 0.04, rim: 0.12 })
const { ww, dp } = P.dims
T.round(body, 'rope', [-(ww / 2 + 0.5), 13.2, -(dp / 2 + 0.55)], [ww / 2 + 0.5, 14.7, dp / 2 + 0.5], rope, { bevel: [0.5, 0.35, 0.5] })
T.round(body, 'rope_knot', [-1.9, 12.7, -(dp / 2 + 0.95)], [-0.5, 14.5, -(dp / 2 + 0.35)], rope, { bevel: 0.3 })
kit.sides((s) => T.box(body, 'rope_end', [-1.4 + s * 0.35 - 0.25, 10.3, -(dp / 2 + 0.85)], [-1.4 + s * 0.35 + 0.25, 12.8, -(dp / 2 + 0.5)], rope, { rot: [0, 0, s * 6], pivot: [-1.4, 12.8, 0] }))

// ---------------------------------------------------------------------------------------------- hair, beard, cap
const hair = P.M.hairH
lib.hairCap(P, head, { top: 30.0, bottom: 26.4 })
H.round(head, 'hair_back', [-3.45, 24.9, 0.6], [3.45, 28.6, 3.8], hair, { bevel: 0.6 })
const tie = kit.surface((p) => p.face == 'up' ? '#e0d6c0' : '#c9bfa6', { noise: 0.03, rim: 0.12 })
kit.sides((s) => {
	// long sideburns, tied off into small tufts below the jaw
	H.round(head, 'sideburn', [s * 2.75, 23.6, -2.4], [s * 3.4, 28.2, 0.3], hair, { bevel: 0.25 })
	H.box(head, 'sideburn_tie', [s * 2.7, 22.8, -1.7], [s * 3.45, 23.35, -0.6], tie, { inflate: 0.05 })
	lib.lock(P, head, 'sideburn_tuft', { at: [s * 3.07, 22.9, -1.15], plane: 'xy', angle: s * 172, bend: s * 10, count: 3, len: 0.6, size: [0.65, 0.9], size_end: [0.25, 0.35] })
})
H.round(head, 'beard', [-2.6, 22.9, -3.5], [2.6, 24.45, -0.4], hair, { bevel: [0.5, 0.4, 0.5] })
for (let k = 0; k < 5; k++) lib.lock(P, head, 'beard_tuft', { at: [-1.6 + k * 0.8, 23.1, -3.3], plane: 'yz', angle: 176, count: 2, len: 0.5, size: [0.7, 0.6], size_end: [0.35, 0.3] })
// the ponytail: tied high at the back of the head, hanging down to the waist
const tail = H.bone('ponytail', [0, 29.6, 3.2], head)
H.round(tail, 'ponytail_tie', [-0.9, 28.9, 3.4], [0.9, 30.2, 4.5], tie, { bevel: 0.3 })
lib.lock(P, tail, 'ponytail', { at: [0, 29.4, 3.7], plane: 'yz', angle: 185, bend: -3, count: 8, len: 1.75, size: [1.5, 1.3], size_end: [0.9, 0.7] })
// a red hat with a knob and a tassel hanging at each side
const cap = H.bone('hat', [0, 30.4, 0], head)
const red = H.surf((q) => {
	const c = kit.mix('#8e2620', '#bd3a2e', kit.noise(q.x * 2, q.y, q.z * 2, 1.5, 71))
	return q.y < 30.5 && q.face != 'up' ? kit.scale(c, 0.8) : c
}, { noise: 0.03, rim: 0.1 })
H.taper(cap, 'cap', red, { a: [0, 29.6, 0.15], b: [0, 33.0, 0.15], ra: [7.4, 7.3], rb: [6.8, 6.7], steps: 3, bevel: 1.2 })
H.round(cap, 'cap_band', [-3.85, 29.5, -3.55], [3.85, 30.4, 3.85], H.surf(() => '#5e1914', { noise: 0.03, rim: 0.1 }), { bevel: 1.2 })
H.ball(cap, 'cap_knob', [0, 33.5, 0.15], [0.7, 0.65, 0.7], H.surf(() => '#1d1414', { noise: 0.03, rim: 0.1 }), { slices: 3 })
const tassel = kit.surface((p) => p.face == 'up' ? '#f0cb50' : '#d6a536', { noise: 0.04, rim: 0.12 })
kit.sides((s) => {
	lib.lock(P, cap, 'tassel_cord', { at: [s * 3.75, 30.0, -0.2], plane: 'yz', angle: 180, count: 2, len: 0.7, size: [0.25, 0.25], paint: tassel })
	H.taper(cap, 'tassel', tassel, { a: [s * 3.75, 28.7, -0.2], b: [s * 3.75, 26.9, -0.2], ra: [0.5, 0.5], rb: [0.9, 0.9], steps: 2 })
})

// ---------------------------------------------------------------------------------------------- armour on the left shoulder
const iron = T.surf((q) => {
	const c = kit.mix('#3c3a40', '#5d5a64', kit.noise(q.x * 2, q.y * 2, q.z * 2, 1.4, 91))
	return q.face != 'up' && q.face != 'down' && ((q.y % 1.1) + 1.1) % 1.1 < 0.18 ? '#c9a54a' : c
}, { noise: 0.03, rim: 0.14 })
const larm = P.bones.left_arm
T.ball(larm, 'pauldron', [5.0, 22.3, 0.1], [1.9, 1.3, 2.3], iron, { slices: 3, flat: 0.35 })
for (let k = 0; k < 3; k++) {
	T.round(larm, 'lame', [4.2 + k * 0.12, 21.6 - k * 1.15, -2.3 - k * 0.05], [6.55 + k * 0.12, 22.6 - k * 1.15, 2.45 + k * 0.05], iron, { bevel: [0.25, 0.2, 0.4], rot: [0, 0, 22], pivot: [4.2, 22.4, 0] })
}
T.round(larm, 'arm_guard', [3.95, 17.3, -1.4], [6.1, 19.6, 1.45], iron, { bevel: 0.35 })

// ---------------------------------------------------------------------------------------------- axes
const steel = kit.surface((p) => {
	if (p.face == 'up' || p.face == 'down') return '#6f7480'
	return kit.mix('#8e95a2', '#b8bfca', kit.noise(p.x, p.y, p.z, 4, 81))
}, { noise: 0.03, rim: 0.12 })
const edge = kit.surface('#e9edf2', { noise: 0.02, rim: 0 })
const haftWood = T.surf((q) => kit.mix('#4b3220', '#7a5534', kit.noise(q.x * 3, q.y * 3, q.z * 0.4, 1.5, 83)), { noise: 0.04, rim: 0.12 })
const wrapCloth = T.surf((q) => ((q.z * 2.2 % 1) + 1) % 1 < 0.3 ? '#6a5a44' : '#b09a76', { noise: 0.03, rim: 0.1 })
kit.sides((s, side) => {
	const axe = T.bone(`axe_${side}`, [s * 5.695, 12.83, 0], P.bones[`${side}_arm`], [-8, 0, 0])
	const x = s * 5.6
	T.round(axe, 'haft', [x - 0.36, 12.35, -14.6], [x + 0.36, 13.25, 2.6], haftWood, { bevel: 0.15, axes: 'xy' })
	T.round(axe, 'grip_wrap', [x - 0.42, 12.28, -1.6], [x + 0.42, 13.32, 1.4], wrapCloth, { bevel: 0.12, axes: 'xy' })
	T.round(axe, 'butt', [x - 0.5, 12.15, 2.5], [x + 0.5, 13.45, 3.1], steel, { bevel: 0.15 })
	// the head: a socket round the haft and a broad crescent blade below it, thick at the back, thin at the edge
	T.round(axe, 'socket', [x - 0.55, 11.9, -14.3], [x + 0.55, 13.7, -11.2], steel, { bevel: 0.2 })
	// the blade: one broad plate with a curved, bright cutting edge in front
	const bladePaint = T.surf((q) => q.z < -14.6 + 0.25 * Math.abs(q.y - 9.2) ** 1.2 * 0.3 ? '#eef1f5' : steel(q), { noise: 0.02, rim: 0.08 })
	T.round(axe, 'blade', [x - 0.22, 6.2, -15.4], [x + 0.22, 12.0, -11.4], bladePaint, { bevel: [0, 1.0, 1.0], axes: 'yz' })
	T.box(axe, 'blade_neck', [x - 0.3, 10.6, -13.6], [x + 0.3, 12.0, -11.3], steel)
})

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish()
await lib.closeup(bb, 'jidanbo', { y: 46, d: 40 })
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
