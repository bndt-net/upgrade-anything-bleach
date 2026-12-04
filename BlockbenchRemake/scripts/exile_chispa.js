// Chispa, the child of the wandering exiles, remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\exile_chispa.js
//
// npc_exile_chispa.py: a small masked Arrancar child about 1.3 blocks tall with an oversized head. A cracked bone
// skull-cap mask covers the crown and brow, a chunk broken off over the right eye, a little horn nub on top; huge
// round green-gold eyes under it, freckles and a gap-toothed grin; scruffy sand-coloured hair poking out at the
// sides; an oversized ragged green robe: sleeves far too long (they hang past the hands), the hem dragging round the
// ankles, a rope belt with a bone bead charm; bare feet. Built on the shared person in lib_exiles.js (scaled to a
// child, head grown 1.3x about the neck); bones and pivots are the current model's.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const L = require(path.resolve('BlockbenchRemake/scripts/lib_exiles.js'))(kit)

kit.start('exile_chispa', { px: 2 })

const K = 7.2 / 11.04, KX = 3.3 / (4.6 * K)
// ---------------------------------------------------------------------------------------------- materials
const GREEN = '#4f6c3a', SKIN = '#e6c49c', SAND = '#cdb27c'
const robePaint = (p) => {
	let c = GREEN
	// a darker patch sewn on here and there, and a lighter worn band
	const n = kit.noise(p.x, p.y, p.z, 2.5, 19)
	if (n > 0.78) c = '#435d33'
	else if (n < 0.16) c = '#5c7845'
	return c
}
const robe = L.fabric(robePaint, { seed: 3, fold: 1.4, dirt: 0.25, dirtColor: '#a8936a', dirtLow: 4 })
const rag = kit.surface((p) => L.dirt(kit.scale(GREEN, 0.9), p, 0.35, '#a8936a', 3), { noise: 0.06, rim: 0 })
const rope = kit.surface((p) => (Math.floor((p.x + p.z) * 3 + p.y * 3) % 2 == 0 ? '#b89a62' : '#8e7444'), { noise: 0.03, rim: 0 })
const mask = L.bonePaint('#ede7d8', { cracks: true, seed: 8 })
const crack = kit.surface('#5a5248', { noise: 0, rim: 0 })
const hair = L.hairPaint(SAND, 4)

// ---------------------------------------------------------------------------------------------- body
const P = L.person({
	k: K, kx: KX, hs: 1.36,
	skin: SKIN,
	torso: robe, upper: robe, fore: robe, thigh: L.skin(SKIN), foot: 'bare', noHands: true,
	torsoShape: { chest: 7.4, waist: 7.0, hip: 7.0, depth: 4.6 },
	headShape: { w: 6.4, d: 6.3, top: 29.3, chin: 22.6, bevel: 1.2 },
	brow: null, nose: false,
	face: {
		eye: { x: 1.42, y: 26.25, w: 1.05, h: 0.95, iris: '#9ab83a', irisR: 0.66, pupil: '#1c2410', look: 0.05, lookY: -0.05, lid: '#2a2016', style: 'round' },
		mouth: (p) => {
			if (p.face != 'front') return null
			const top = 24.15 + 0.06 * p.x * p.x, bottom = 23.45 + 0.22 * p.x * p.x
			if (Math.abs(p.x) < 1.45 && p.y < top && p.y > bottom) {
				// teeth along the top with a gap in the middle
				if (p.y > top - 0.28 && Math.abs(p.x) > 0.16 && Math.abs(p.x) < 1.1) return '#fbf8ee'
				return '#5a2420'
			}
			return null
		},
		extra: (p, c) => {
			// freckles across the cheeks and nose
			if (p.face == 'front' && p.y > 24.6 && p.y < 25.6 && Math.abs(p.x) > 0.4 && Math.abs(p.x) < 2.5 && kit.rand(Math.round(p.x * 4), Math.round(p.y * 4), 0, 51) > 0.8) return kit.mix(c, '#a86a40', 0.6)
			return c
		},
	},
})
const { B, H, body, head } = P

// a small button nose
H.round(head, 'nose', [-0.4, 25.05, -3.45], [0.4, 25.6, -2.95], L.skin(kit.scale(SKIN, 0.97)), { bevel: 0.15, hide: ['back'], px: 4 })

// the robe: crossed collar, rope belt with the bone charm, a long hem flaring to the ankles
kit.sides((s, side) => B.box(body, `collar_${side}`, [s * 0.6, 16.4, -2.6], [s * 1.6, 21.6, -2.25], kit.surface(kit.scale(GREEN, 0.75), { noise: 0.04, rim: 0.1 }), { hide: ['back'], rot: [0, 0, s * 20], pivot: [s * 1.1, 21.6, -2.4] }))
B.taper(body, 'belt', rope, { a: [0, 12.6, 0], b: [0, 13.4, 0], ra: [7.5, 5.1], rb: [7.5, 5.1], steps: 1, bevel: 0.6 })
B.round(body, 'belt_knot', [0.7, 12.3, -2.95], [1.9, 13.6, -2.45], rope, { bevel: 0.2 })
kit.sides((s) => B.box(body, `belt_end_${s}`, [1.0 + s * 0.25, 10.4, -2.85], [1.35 + s * 0.25, 12.5, -2.6], rope, { rot: [0, 0, s * 8], pivot: [1.2, 12.4, -2.7] }))
const charm = B.bone('charm', [1.584 / (K * KX), 8.64 / K, -2.376 / K], body)
B.box(charm, 'cord', [2.15, 10.6, -3.0], [2.35, 12.8, -2.8], rope)
for (let i = 0; i < 3; i++) B.ball(charm, `bead_${i}`, [2.25, 12.2 - i * 0.62, -2.9], [0.3, 0.28, 0.3], mask, { slices: 1 })
B.arc(charm, 'fang', mask, { at: [2.25, 10.6, -2.9], plane: 'yz', angle: 180, bend: 18, count: 2, len: 0.8, size: [0.45, 0.45], size_end: [0.2, 0.2] })

kit.sides((s, side) => {
	const f = B.bone(`skirt_front_${side}`, [s * 1.98 / (K * KX), 7.56 / K, -2.508 / K], body)
	const dz = s > 0 ? 0.1 : 0
	B.box(f, 'hem', [s * -0.6, 1.1, -2.95 - dz], [s * 4.15, 12.6, -2.55 - dz], robe, { hide: ['up', 'back'], rot: [-3.5, 0, s * -2], pivot: [s * 2.0, 12.6, -2.75] })
	L.fringe(B, f, 'rags', rag, [s * -0.5, 1.25, -3.55], [s * 4.3, 1.25, -3.5], 4, { len: [0.3, 0.9], thick: 0.4, seed: 2 + s, rot: [-3.5, 0, s * -2] })
	B.box(body, `side_${side}`, [s * 3.55, 1.1, -3.35], [s * 3.95, 12.6, 3.35], robe, { hide: ['up'], rot: [0, 0, s * -6], pivot: [s * 3.75, 12.6, 0] })
})
const back = B.bone('robe_back', [0, 7.56 / K, 2.31 / K], body)
B.box(back, 'hem', [-4.15, 0.9, 2.55], [4.15, 12.6, 2.95], robe, { hide: ['up', 'front'], rot: [3.5, 0, 0], pivot: [0, 12.6, 2.75] })
L.fringe(B, back, 'rags', rag, [-4.2, 1.05, 3.5], [4.2, 1.05, 3.5], 5, { len: [0.3, 1.0], thick: 0.4, seed: 7 })

// sleeves far too long: bell-shaped tubes from the elbow to below where the hands would be, ragged at the end
kit.sides((s, side) => {
	const arm = P[`${side}_arm`]
	B.taper(arm, 'sleeve', robe, { a: [s * 4.9, 17.2, 0.1], b: [s * 5.35, 7.6, -0.1], ra: [2.9, 3.0], rb: [3.8, 3.8], steps: 3, bevel: 0.4 })
	B.box(arm, 'sleeve_inside', [s * 5.35 - 1.45, 7.7, -1.45], [s * 5.35 + 1.45, 7.75, 1.45], kit.surface('#1c2416', { noise: 0, rim: 0 }))
	L.fringe(B, arm, 'sleeve_rags', rag, [s * 5.35 - 1.85, 7.7, -1.85], [s * 5.35 + 1.85, 7.7, -1.85], 3, { len: [0.3, 0.8], thick: 0.3, seed: 11 + s })
})

// ---------------------------------------------------------------------------------------------- mask and hair
// the skull cap: a dome over the crown, a brow band broken away over the right eye, cracks and a horn nub
H.ball(head, 'cap', [0, 28.55, 0.15], [3.45, 1.35, 3.5], mask, { slices: 3, flat: 0.55 })
H.round(head, 'brow_left', [-0.45, 27.1, -3.55], [3.4, 28.6, -1.0], mask, { bevel: [0.35, 0.3, 0.3] })
H.round(head, 'brow_right', [-3.4, 27.85, -3.5], [-0.35, 28.6, -1.0], mask, { bevel: [0.25, 0.2, 0.3] })
H.box(head, 'brow_right_tip', [-3.4, 27.25, -3.45], [-2.55, 27.9, -1.5], mask)
H.box(head, 'break', [-2.5, 27.8, -3.56], [-0.4, 27.88, -3.4], crack, { hide: ['back'] })
H.box(head, 'crack_a', [0.9, 27.6, -3.6], [1.0, 28.6, -3.5], crack, { hide: ['back'] })
H.box(head, 'crack_b', [1.0, 28.35, -3.6], [1.9, 28.45, -3.5], crack, { hide: ['back'] })
H.arc(head, 'horn_nub', mask, { at: [0.6, 29.6, -0.6], plane: 'yz', angle: 12, bend: 22, count: 2, len: 0.75, size: [0.9, 0.9], size_end: [0.45, 0.45] })
// scruffy sand hair under the cap: tufts out at the sides and down the back
H.round(head, 'hair_back', [-3.35, 24.5, -0.2], [3.35, 28.1, 3.45], hair, { bevel: 0.7 })
const locks = []
kit.sides((s) => {
	for (let i = 0; i < 3; i++) locks.push({ at: [s * 3.2, 27.7 - i * 0.75, -1.8 + i * 1.3], plane: 'xy', angle: s * (115 + i * 12), bend: s * 14, count: 2, len: 0.8, size: [0.7, 1.0], size_end: [0.35, 0.45], jitter: 16 })
})
for (let i = 0; i < 4; i++) locks.push({ at: [-2.2 + i * 1.45, 25.0, 3.3], plane: 'yz', angle: -150, bend: -12, count: 2, len: 0.8, size: [1.1, 0.6], size_end: [0.45, 0.35], jitter: 18 })
L.locks(H, head, 'tuft', hair, locks, 3)

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish({ poses: [['move.walk', 0.3]] })
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
