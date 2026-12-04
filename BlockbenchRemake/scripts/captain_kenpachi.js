// Captain Kenpachi Zaraki (11th Division), remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\captain_kenpachi.js
//
// Tall and broad (2.1 blocks). Black hair set in long stiff spikes all round the head, each tipped with a small
// gold bell. A black eyepatch over the right eye on a strap, a long scar down over the left eye, narrow fierce
// eyes under hard brows and a wide grin of teeth. The kosode hangs open to the obi over a scarred chest, white
// bandages wound round the midsection; wide sleeves, hakama. A short-sleeved haori torn ragged at the sleeve ends
// and the hem, with 十一 written down the back. A long, notched, plain sword.
// Bones and pivots are the mod's; the forearm, hakama wall and hair spike bones are new.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const lib = require(path.resolve('BlockbenchRemake/scripts/lib_soul_society.js'))(kit)

const S = 12.72 / 11.4
const skin = '#e3b48c'
const P = lib.person({
	id: 'captain_kenpachi', S,
	skin, hair: '#18171d', iris: '#c9b040', brow: '#18171d', lips: '#8a4a40',
	build: { chest: 8.5, waist: 7.1, depth: 4.6 },
	neckline: { angle: 33, bottom: 14.9 },
	chestPaint: (q, c) => {
		const ax = Math.abs(q.x)
		if (q.y < 17.9) {
			// white bandages wound round the midsection
			const m = (((q.y + q.x * 0.12) * 1.5) % 1 + 1) % 1
			return m < 0.14 ? '#b8b4a8' : m < 0.5 ? '#f1eee6' : '#e2ded3'
		}
		if (Math.abs(q.y - (19.6 - ax * 0.25)) < 0.22 && ax < 2.9 && ax > 0.3) return kit.scale(c, 0.78) // under the pectorals
		if (ax < 0.18 && q.y < 21) return kit.scale(c, 0.85)
		if (q.y < 18.6 && ((q.y % 1.2) + 1.2) % 1.2 < 0.25 && ax < 1.6) return kit.scale(c, 0.85) // abdomen
		if (Math.abs(q.x - 0.5 + (q.y - 18) * 0.7) < 0.15 && q.y > 15.5 && q.y < 21.5) return '#c98f74' // an old scar
		return c
	},
	face: {
		eyes: 'narrow', brows: 16, browSize: [1.9, 0.45], mouth: 'grin', nose: [0.42, 1.4, 0.6],
		marks: (q) => q.face == 'front' && Math.abs(q.x - (1.55 + (q.y - 27) * 0.12)) < 0.13 && q.y > 25.2 && q.y < 29.2 ? '#b37a66' : null,
	},
	koshiita: false,
})
const { head, body, right_arm } = P.bones
const H = P.H, T = P.T

// ---------------------------------------------------------------------------------------------- haori
lib.haori(P, { kind: 'short', sleeveBottom: 18.0, hem: 4.4, kanji: '十一', kanjiY: 18.4, kanjiCell: 0.45, torn: true })

// ---------------------------------------------------------------------------------------------- face extras
// the grin: teeth in relief
H.box(head, 'grin', [-1.35, 24.4, -3.52], [1.35, 25.1, -3.36], kit.surface((p) => {
	if (p.face != 'front') return '#2a1514'
	if (p.j == 0 || p.j == p.h - 1) return '#4a2420'
	return p.i % 3 == 2 ? '#8c8478' : '#f4efe2'
}, { noise: 0, rim: 0 }), { px: 4 })
// eyepatch over the right eye and its strap round the head
const black = kit.surface('#101015', { noise: 0.03, rim: 0.1 })
H.round(head, 'eyepatch', [-2.4, 26.6, -3.68], [-0.35, 28.15, -3.38], black, { bevel: [0.25, 0.25, 0], axes: 'xy', px: 4 })
H.box(head, 'strap', [-3.4, 27.9, -3.05], [3.4, 28.3, 3.65], black, { rot: [0, 0, -12], pivot: [0, 28.1, 0] })

// ---------------------------------------------------------------------------------------------- hair spikes with bells
const hair = P.M.hairH
lib.hairCap(P, head, { top: 30.5, bottom: 26.3 })
H.round(head, 'hair_back', [-3.45, 25.2, 0.7], [3.45, 28.9, 3.85], hair, { bevel: 0.6 })
const bell = kit.surface((p) => p.face == 'down' ? '#5a4010' : '#e2b23a', { noise: 0.04, rim: 0.15 })
const spikes = [ // [yaw, elevation, boxes, bend]
	[0, 70, 4, -4], [60, 62, 4, 0], [-60, 62, 4, 0], [120, 58, 4, 4], [-120, 58, 4, 4], [180, 64, 4, 6],
	[25, 30, 4, 0], [-25, 30, 4, 0], [75, 22, 4, 0], [-75, 22, 4, 0], [128, 20, 4, 0], [-128, 20, 4, 0],
	[0, 2, 4, 2], [45, -8, 3, 2], [-45, -8, 3, 2],
]
spikes.forEach(([yaw, elev, count, bend], k) => {
	const { bone, end } = lib.spike(P, head, `spike_${k}`, { yaw, elev, r: 2.7, cy: 27.9, cz: 0.4, len: 1.35, count, bend, size: [1.3, 1.3], size_end: [0.4, 0.4] })
	H.box(bone, 'bell', [end.at[0] - 0.35, end.at[1] - 0.35, end.at[2] - 0.35], [end.at[0] + 0.35, end.at[1] + 0.35, end.at[2] + 0.35], bell, { px: 4 })
})
// a few short strands over the brow
for (let k = 0; k < 4; k++) lib.lock(P, head, 'fringe', { at: [-1.8 + k * 1.2, 30.1, -2.95], plane: 'yz', angle: 160 + (k % 2) * 12, bend: 6, count: 2, len: 0.9, size: [0.9, 0.6], size_end: [0.3, 0.3] })

// ---------------------------------------------------------------------------------------------- sword
const sword = T.bone('sword', [-5.646, 12.825, 0], right_arm, [-12, 0, 0])
lib.katana(P, sword, { x: -5.6, y: 12.8, z0: 2.4, grip: 4.4, bladeLen: 16.0, segments: 6, bladeWidth: 1.15, notched: true, guard: 'round', guardColour: '#3a3a40', wrap: '#2c2a30', base: '#9a968c', bend: 0.5 })

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish()
await lib.closeup(bb, 'captain_kenpachi', { y: 30.5, d: 30 })
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
