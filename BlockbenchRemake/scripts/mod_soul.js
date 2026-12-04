// Mod soul in its borrowed body, remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\mod_soul.js
//
// npc_mod_soul.py: a plain teenager in a school uniform - grey blazer worn open (lapels, breast pocket, cuffs) over a
// white shirt with a loose collar and a red tie pulled askew, grey trousers, brown shoes; messy chestnut hair with a
// cowlick; a face of pure mischief: one eyebrow cocked, narrowed eyes glancing sideways, a lopsided grin.
// Built on the shared person in lib_exiles.js; bones and pivots are the current model's.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const L = require(path.resolve('BlockbenchRemake/scripts/lib_exiles.js'))(kit)

kit.start('mod_soul', { px: 2 })

// ---------------------------------------------------------------------------------------------- materials
const GREY = '#6d7079', SHIRT = '#eeeeea', TIE = '#b3242b', TROUSER = '#575a62'
const tieX = (y) => 0.25 + (21 - y) * 0.13
const front = (p) => {
	if (p.face == 'front' && p.y > 13.4 && p.y < 21.7) {
		const open = 1.0 + (21.7 - p.y) * 0.02
		if (Math.abs(p.x - tieX(p.y)) < 0.32 + (21 - p.y) * 0.035 && p.y > 15.2) return TIE
		if (Math.abs(p.x) < open) return Math.abs(p.x + 0.0) < 0.06 && Math.round(p.y * 2) % 3 == 0 ? '#b9b9b4' : SHIRT
	}
	// breast pocket on the left chest
	if (p.face == 'front' && p.x > 1.6 && p.x < 3.3 && Math.abs(p.y - 19.4) < 0.1) return kit.scale(GREY, 0.7)
	return GREY
}
const blazer = L.fabric(front, { seed: 3 })
const sleeve = L.fabric((p) => p.y < 12.6 ? kit.scale(GREY, 0.8) : GREY, { seed: 4 })
const trousers = L.fabric((p) => p.y > 10.6 && p.y < 11.3 ? '#2b241e' : TROUSER, { seed: 5, fold: 1.2 })
const shirt = L.fabric(SHIRT, { seed: 6, fold: 0.6 })
const tie = L.fabric(TIE, { fold: 0.4 })
const hair = L.hairPaint('#7b4426', 8)
const skinTone = '#efc9a4'

// ---------------------------------------------------------------------------------------------- body
const P = L.person({
	skin: skinTone,
	torso: blazer, upper: sleeve, fore: sleeve, thigh: trousers,
	foot: 'shoe', footPaint: kit.surface('#6a4127', { noise: 0.03, rim: 0.14 }),
	torsoShape: { chest: 7.6, waist: 6.4, hip: 6.8, depth: 4.2 },
	brow: kit.surface('#5e321b', { noise: 0, rim: 0 }), browRot: [-14, 4],
	face: {
		eye: { x: 1.25, y: 26.6, w: 0.92, h: 0.46, iris: '#6b4a2a', irisR: 0.36, look: 0.32, style: 'narrow', lid: '#3a2216' },
		eyes: [{ h: 0.52, y: 26.65 }, { h: 0.4 }],
		mouth: (p) => {
			if (p.face != 'front' || p.x < -1.35 || p.x > 1.55) return null
			const up = 24.0 + 0.17 * p.x, low = up - 0.36 * (1 - ((p.x - 0.2) / 1.4) ** 2)
			if (p.y < up + 0.06 && p.y > low) {
				if (p.x > 0.35 && p.x < 0.7 && p.y > up - 0.2) return '#fbf8f0'
				return p.y > up - 0.08 ? '#5a2620' : '#7a2f2a'
			}
			// a dimple at the raised corner
			if (Math.hypot(p.x - 1.65, p.y - 24.35) < 0.12) return '#c99a7a'
			return null
		},
	},
})
const { B, H, body, head } = P

// shirt collar, loose, and the tie knot
kit.sides((s) => B.box(body, `collar_${s}`, [s * 0.35, 21.1, -1.75], [s * 1.75, 22.1, -1.2], shirt, { rot: [-18, s * -22, s * -16], pivot: [s * 1, 21.6, -1.4] }))
B.box(body, 'tie_knot', [0.05, 20.5, -2.45], [0.75, 21.25, -2.1], tie, { hide: ['back'] })
// the open blazer: lapels, side panels, front and back hems
kit.sides((s, side) => {
	B.box(body, `lapel_${side}`, [s * 0.95, 17.2, -2.5], [s * 2.0, 21.4, -2.15], kit.surface(kit.scale(GREY, 1.06), { noise: 0.03, rim: 0.15 }), { hide: ['back'], rot: [0, 0, s * 14], pivot: [s * 1.5, 21.4, -2.3] })
	B.box(body, `notch_${side}`, [s * 1.6, 20.4, -2.45], [s * 2.6, 21.4, -2.2], kit.surface(kit.scale(GREY, 1.06), { noise: 0.03, rim: 0.15 }), { hide: ['back'], rot: [0, 0, s * -20], pivot: [s * 2.1, 20.9, -2.3] })
	B.box(body, `side_${side}`, [s * 3.35, 10.1, -2.2], [s * 3.65, 13.6, 2.2], blazer, { hide: ['up'] })
	const flap = B.bone(`skirt_front_${side}`, [s * 2.76, 12.512, -3.082], body)
	B.box(flap, 'hem', [s * 0.95, 10.0, -2.55], [s * 3.75, 13.6, -2.2], blazer, { hide: ['up', 'back'] })
	B.box(flap, 'pocket', [s * 1.6, 11.6, -2.7], [s * 3.3, 11.85, -2.5], kit.surface(kit.scale(GREY, 0.75), { noise: 0, rim: 0 }), { hide: ['back'] })
})
const tail = B.bone('blazer_back', [0, 12.512, 2.99], body)
B.box(tail, 'hem', [-3.75, 10.0, 2.15], [3.75, 13.6, 2.5], blazer, { hide: ['up', 'front'] })
B.box(tail, 'vent', [-0.06, 10.0, 2.5], [0.06, 12.0, 2.53], L.flat(kit.scale(GREY, 0.6)))
// cuffs with the shirt peeking out
kit.sides((s, side) => {
	B.taper(P[`${side}_arm`], 'cuff', sleeve, { a: [s * 5.0, 12.9, -0.08], b: [s * 5.0, 11.6, -0.1], ra: [2.15, 2.3], rb: [2.2, 2.35], steps: 1 })
	B.box(P[`${side}_arm`], 'shirt_cuff', [s * 5.0 - 0.95, 11.2, -1.05], [s * 5.0 + 0.95, 11.7, 0.95], shirt)
})
// trouser hems over the shoes
kit.sides((s, side) => B.taper(P[`${side}_leg`], 'hem', trousers, { a: [s * 1.85, 2.4, 0.15], b: [s * 1.85, 1.3, 0.2], ra: [2.45, 2.65], rb: [2.6, 2.8], steps: 1 }))

// ---------------------------------------------------------------------------------------------- hair
H.round(head, 'hair_top', [-3.3, 27.9, -3.35], [3.3, 29.95, 3.45], hair, { bevel: 0.85 })
H.round(head, 'hair_back', [-3.3, 24.6, -0.6], [3.3, 29.0, 3.5], hair, { bevel: 0.8 })
kit.sides((s) => H.box(head, `hair_side_${s}`, [s * 2.95, 26.2, -1.7], [s * 3.35, 28.4, -0.2], hair))
const locks = []
// fringe falling over the forehead, swept to one side
for (let i = 0; i < 6; i++) locks.push({ at: [-2.5 + i * 1.0, 28.8, -3.2], plane: 'xy', angle: 160 + i * 6, bend: 18, count: 2, len: 1.1 - (i == 2 ? 0 : 0.2), size: [1.0, 0.6], size_end: [0.45, 0.45] })
// messy spikes over the crown and back
for (let i = 0; i < 7; i++) locks.push({ at: [-2.7 + i * 0.9, 29.6, -1.4 + (i % 2) * 2.2], plane: 'yz', angle: -50 - (i % 3) * 20, bend: -22, count: 2, len: 0.85, size: [1.1, 1.0], size_end: [0.4, 0.4], jitter: 18 })
for (let i = 0; i < 5; i++) locks.push({ at: [-2.4 + i * 1.2, 26.0, 3.3], plane: 'yz', angle: -165, bend: 8, count: 2, len: 0.9, size: [1.1, 0.6], size_end: [0.5, 0.4], jitter: 14 })
// side tufts over the ears
kit.sides((s) => { locks.push({ at: [s * 3.1, 28.3, -1.4], plane: 'xy', angle: s * 150, bend: s * 10, count: 2, len: 1.0, size: [0.6, 1.0], size_end: [0.35, 0.5] }) })
L.locks(H, head, 'lock', hair, locks, 4)
// the cowlick: curls up and forward off the crown
H.arc(head, 'cowlick', hair, { at: [0.6, 29.8, 0.4], plane: 'yz', angle: -10, bend: 45, count: 4, len: 0.65, size: [0.9, 0.7], size_end: [0.35, 0.35] })

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish()
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
