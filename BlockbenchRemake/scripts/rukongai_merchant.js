// Rukongai merchant, remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\rukongai_merchant.js
//
// npc_rukongai_merchant.py: a cheerful peasant trader from the outer districts. A wide conical straw kasa on a
// chin cord, a round friendly face with closed-crescent happy eyes, rosy cheeks, a little moustache and a big open
// smile; a patched brown kimono (sleeves tied up with a cord, patches in blue and ochre), a dark indigo apron with a
// white mark, indigo leggings, straw sandals; on his back a wooden pack frame loaded with cloth-wrapped bundles, a
// rolled straw mat and a little iron pot hanging from it. Built on the shared person in lib_exiles.js; bones and
// pivots are the current model's.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const L = require(path.resolve('BlockbenchRemake/scripts/lib_exiles.js'))(kit)

kit.start('rukongai_merchant', { px: 2 })

// ---------------------------------------------------------------------------------------------- materials
const BROWN = '#7c5636', INDIGO = '#2c3352', SKIN = '#e6b98e'
const patches = (p, base) => {
	// square patches in blue and ochre on a 3-unit grid, each with a stitched border
	const cx = Math.floor(p.x / 3), cy = Math.floor(p.y / 3), cz = Math.floor(p.z / 3)
	const r = kit.rand(cx, cy, cz, 31)
	if (r > 0.8) {
		const fx = ((p.x % 3) + 3) % 3, fy = ((p.y % 3) + 3) % 3, fz = ((p.z % 3) + 3) % 3
		const inside = [fx, fy, fz].filter(v => v > 0.5 && v < 2.6).length >= 2
		if (inside) {
			const edge = [fx, fy, fz].some(v => v < 0.75 || v > 2.35)
			const c = r > 0.9 ? '#4b6a8c' : '#be8a38'
			return edge ? kit.scale(c, 0.72) : c
		}
	}
	return base
}
const kimono = L.fabric((p) => patches(p, BROWN), { seed: 3, dirt: 0.15 })
const indigo = L.fabric(INDIGO, { seed: 4, fold: 1.2, dirt: 0.2, dirtLow: 6 })
const apronPaint = L.fabric((p) => {
	if (p.face == 'front') {
		const d = Math.hypot(p.x, p.y - 10.2)
		if (d > 0.95 && d < 1.3) return '#e8e4d8'
		if (d < 0.95 && (Math.abs(p.x) < 0.14 || Math.abs(p.y - 10.2) < 0.14)) return '#e8e4d8'
	}
	return p.y < 6.0 ? kit.scale(INDIGO, 0.8) : INDIGO
}, { seed: 5, dirt: 0.15 })
const sash = L.fabric('#3a2a1e', { seed: 6, fold: 0.6 })
const under = L.fabric('#d8cfb8', { seed: 7, fold: 0.5 })
const collar = L.fabric('#5e3e26', { seed: 8, fold: 0.4 })
const cord = kit.surface('#c9b88a', { noise: 0.06, rim: 0 })
const hair = L.hairPaint('#2a211b', 5)
const wood = L.wood('#8a6038', 4)
const strawHat = L.straw('#d1ae62')
const strawMat = L.straw('#bf9c55', { along: 'x' })
const iron = kit.surface((p) => kit.scale('#3a3a3e', 0.85 + 0.3 * kit.noise(p.x, p.y, p.z, 1.2, 8)), { noise: 0.04, rim: 0.12 })

// ---------------------------------------------------------------------------------------------- body
const P = L.person({
	kx: 4.8 / 4.6,
	skin: SKIN,
	torso: kimono, upper: kimono, fore: L.skin(SKIN), thigh: indigo, foot: 'sandal',
	torsoShape: { chest: 7.8, waist: 7.4, hip: 7.4, depth: 4.8 },
	headShape: { w: 6.4, d: 6.2, top: 29.0, chin: 22.4, bevel: 1.3 },
	brow: kit.surface('#2a211b', { noise: 0, rim: 0 }), browRot: [-10, 10],
	face: {
		eye: { x: 1.3, y: 26.6, w: 0.8, h: 0.45, style: 'closed', lid: '#3a2418' },
		mouth: (p) => {
			if (p.face != 'front') return null
			const top = 24.25 - 0.05 * p.x * p.x, bottom = 23.15 + 0.2 * p.x * p.x
			if (Math.abs(p.x) < 1.6 && p.y < top && p.y > bottom) {
				if (p.y > top - 0.2) return '#f6f2e6'
				if (Math.hypot(p.x * 0.7, p.y - 23.35) < 0.4) return '#c85a5a'
				return '#5a2018'
			}
			return null
		},
		extra: (p, c) => {
			const b = Math.min(Math.hypot(p.x - 2.0, p.y - 25.4), Math.hypot(p.x + 2.0, p.y - 25.4))
			return b < 0.55 ? kit.mix(c, '#e07a6a', 0.55 * (1 - b / 0.55) + 0.2) : c
		},
	},
})
const { B, H, body, head } = P

// kimono: crossed collar (left over right) with the undergarment showing, an obi, a tucked-up skirt
B.box(body, 'under_collar', [-1.3, 18.5, -2.55], [1.3, 21.5, -2.3], under, { hide: ['back'] })
kit.sides((s, side) => {
	B.box(body, `collar_${side}`, [s * 0.75, 17.3, -2.75], [s * 1.6, 21.9, -2.4], collar, { hide: ['back'], rot: [0, 0, s * 18], pivot: [s * 1.35, 21.9, -2.5] })
})
B.taper(body, 'obi', sash, { a: [0, 12.6, 0], b: [0, 14.6, 0], ra: [7.7, 5.0], rb: [7.9, 5.1], steps: 1, bevel: 0.6 })
B.box(body, 'obi_knot', [-0.8, 13.0, 2.4], [0.8, 14.3, 2.95], sash, { hide: ['front'] })
// skirt: back and sides only; the apron covers the front
B.box(body, 'skirt_back', [-3.9, 7.2, 1.9], [3.9, 13.0, 2.6], kimono, { hide: ['up'] })
kit.sides((s) => B.box(body, `skirt_side_${s}`, [s * 3.5, 7.4, -2.2], [s * 4.0, 13.0, 1.95], kimono, { hide: ['up'] }))
L.fringe(B, body, 'skirt_hem', kit.surface(kit.scale(BROWN, 0.85), { noise: 0.04, rim: 0 }), [-3.8, 7.3, 2.25], [3.8, 7.3, 2.25], 8, { len: [0.2, 0.6], thick: 0.6, seed: 4 })
// the apron on its own bone
const apron = B.bone('apron', [0, 13.432, -3.168], body)
B.box(apron, 'apron', [-3.3, 5.4, -2.95], [3.3, 13.2, -2.55], apronPaint, { hide: ['back', 'up'] })
B.box(apron, 'tie', [-3.85, 12.9, -2.75], [3.85, 13.4, 2.65], cord, { hide: ['up', 'down'] })
// sleeves tucked up: a bunched puff over each upper arm, the tasuki cord crossing the back
kit.sides((s, side) => {
	const arm = P[`${side}_arm`]
	B.ball(arm, 'puff', [s * 4.85, 17.6, 0.1], [1.75, 1.6, 1.85], kimono, { slices: 3, flat: 0.45 })
	B.taper(arm, 'roll', kimono, { a: [s * 4.88, 16.4, 0.1], b: [s * 4.9, 15.6, 0.1], ra: [2.9, 3.0], rb: [2.8, 2.9], steps: 1 })
	B.box(arm, 'cord', [s * 3.2, 18.5, -1.5], [s * 6.5, 18.9, 1.5], cord, { hide: ['up', 'down'] })
	B.box(body, `tasuki_${side}`, [-0.25, 13.6, 2.45], [0.25, 21.8, 2.7], cord, { hide: ['front'], rot: [0, 0, s * 32], pivot: [0, 17.7, 2.55] })
})
// straps of the pack frame over the shoulders
kit.sides((s) => {
	B.box(body, `strap_top_${s}`, [s * 1.6, 21.45, -1.5], [s * 2.6, 21.75, 2.8], cord)
	B.box(body, `strap_front_${s}`, [s * 1.6, 15.5, -2.75], [s * 2.6, 21.6, -2.45], cord, { hide: ['back'] })
})

// ---------------------------------------------------------------------------------------------- head
H.round(head, 'hair_back', [-3.3, 23.6, -0.4], [3.3, 28.6, 3.35], hair, { bevel: 0.8 })
kit.sides((s) => H.box(head, `sideburn_${s}`, [s * 2.95, 25.4, -1.9], [s * 3.3, 28.4, -0.3], hair))
// little moustache: two tufts drooping from under the nose
kit.sides((s) => H.box(head, `moustache_${s}`, [s * 0.05, 24.55, -3.35], [s * 1.25, 24.95, -2.9], kit.surface('#2a211b', { noise: 0.05, rim: 0 }), { rot: [0, 0, s * 14], pivot: [0, 24.75, -3.1], hide: ['back'] }))
// the kasa: a wide shallow cone of octagonal rings on the hat bone, its cord round the chin
const hat = H.bone('hat', [0, 29.44, 0], head)
const rings = 7
for (let i = 0; i < rings; i++) {
	const t0 = i / rings, r = 7.0 * (1 - t0) + 0.7 * t0
	const y0 = 28.5 + i * 0.6, y1 = y0 + (i == 0 ? 0.45 : 0.7)
	H.round(hat, `kasa_${i}`, [-r, y0, -r + 0.1], [r, y1, r + 0.1], strawHat, { bevel: r * 0.29, axes: 'xz' })
}
H.box(hat, 'kasa_tip', [-0.5, 32.5, -0.4], [0.5, 33.1, 0.6], wood)
kit.sides((s) => H.arc(hat, `chin_cord_${s}`, cord, { at: [s * 3.0, 28.6, -0.6], plane: 'xy', angle: 180 - s * 22, bend: s * -6, count: 3, len: 2.05, size: [0.2, 0.2], overlap: 0.1 }))

// ---------------------------------------------------------------------------------------------- pack
const pack = B.bone('pack', [0, 16.56, 2.88], body)
kit.sides((s) => {
	B.box(pack, `pole_${s}`, [s * 3.0 - 0.4, 7.4, 2.75], [s * 3.0 + 0.4, 27.2, 3.55], wood)
	B.box(pack, `shelf_arm_${s}`, [s * 3.0 - 0.38, 7.45, 3.5], [s * 3.0 + 0.38, 8.2, 7.8], wood)
	B.box(pack, `leg_${s}`, [s * 3.0 - 0.3, 6.2, 7.2], [s * 3.0 + 0.3, 7.5, 7.8], wood)
})
for (const y of [9.0, 15.5, 21.5, 26.5]) B.box(pack, `bar_${y}`, [-3.4, y, 2.85], [3.4, y + 0.6, 3.45], wood)
B.box(pack, 'shelf', [-3.4, 7.6, 3.6], [3.4, 8.1, 7.7], wood)
// cloth bundles, each tied with a knot on top
const bundle = (name, c, r, col, seed) => {
	const paint = L.fabric((p) => {
		const n = kit.noise(p.x, p.y, p.z, 1.5, seed)
		return n > 0.62 ? kit.scale(col, 1.25) : col
	}, { seed })
	B.ball(pack, name, c, r, paint, { slices: 3, flat: 0.55 })
	B.round(pack, `${name}_knot`, [c[0] - 0.7, c[1] + r[1] - 0.3, c[2] - 0.6], [c[0] + 0.7, c[1] + r[1] + 0.6, c[2] + 0.6], paint, { bevel: 0.2 })
}
bundle('bundle_a', [-1.3, 10.9, 5.6], [2.4, 2.7, 2.1], '#6f3b3b', 11)
bundle('bundle_b', [1.6, 10.5, 5.6], [1.9, 2.3, 1.9], '#3f5d4c', 12)
bundle('bundle_c', [0.2, 16.4, 5.3], [3.0, 2.6, 1.9], '#8a6e3e', 13)
bundle('bundle_d', [-0.8, 21.2, 5.0], [2.3, 2.1, 1.6], '#4a4f6e', 14)
// rolled straw mat across the top, tied twice
B.taper(pack, 'mat', strawMat, { axis: 'x', a: [-4.6, 24.6, 5.0], b: [4.6, 24.6, 5.0], ra: [2.5, 2.5], rb: [2.5, 2.5], steps: 1, bevel: 0.7 })
kit.sides((s) => B.taper(pack, `mat_tie_${s}`, cord, { axis: 'x', a: [s * 2.9, 24.6, 5.0], b: [s * 3.4, 24.6, 5.0], ra: [2.65, 2.65], rb: [2.65, 2.65], steps: 1, bevel: 0.7 }))
kit.sides((s) => B.box(pack, `mat_end_${s}`, [s * 4.6 - 0.05, 23.6, 4.0], [s * 4.6 + 0.05, 25.6, 6.0], kit.surface((p) => (Math.hypot(p.y - 24.6, p.z - 5.0) % 0.5) < 0.22 ? '#8a7038' : '#c9a85c', { noise: 0.04, rim: 0 })))
// the little iron pot on a cord from the shelf corner
const pot = B.bone('pot', [3.456, 7.36, 7.296], pack)
B.box(pot, 'pot_cord', [3.38, 5.5, 7.22], [3.54, 7.5, 7.38], cord)
B.ball(pot, 'pot', [3.456, 3.9, 7.3], [1.35, 1.1, 1.35], iron, { slices: 3, flat: 0.4 })
B.round(pot, 'pot_rim', [3.456 - 1.15, 4.8, 7.3 - 1.15], [3.456 + 1.15, 5.25, 7.3 + 1.15], iron, { bevel: 0.3, axes: 'xz' })
B.arc(pot, 'pot_handle', iron, { at: [3.456 - 1.0, 5.1, 7.3], plane: 'xy', angle: 30, bend: 40, count: 4, len: 0.65, size: [0.18, 0.18] })

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish({ poses: [['move.walk', 0.3]] })
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
