// Kon (the mod soul as his lion plush), remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\mod_soul_kon.js
//
// Matched to the anime reference note (BlockbenchRemake/references.md, "Others"): light tan with seams, four flat
// white claws on each arm and leg, a button on the belly (instead of the script's cream belly patch), beady black
// eyes, small ears pink inside, a head flat from the side, a brown spiky mane, a small tail.
// npc_mod_soul_kon.py: the mod soul's body proportions, but all soft orange-tan plush with a cream belly patch and
// cream paw pads, stitched seams, a shaggy brown mane collar standing round the neck, two round ears, a short tufted
// tail; a plush face - big round black eyes with a white glint, a cream muzzle, a brown nose and a wide open grin
// with a red tongue. Built on the shared person in lib_exiles.js; bones and pivots are the current model's.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const L = require(path.resolve('BlockbenchRemake/scripts/lib_exiles.js'))(kit)

kit.start('mod_soul_kon', { px: 2 })

// ---------------------------------------------------------------------------------------------- materials
const TAN = '#e8c48c', CREAM = '#f6ead2', MANE = '#7a4620', STITCH = '#8a6038', PINK = '#eba3a6'
const fuzz = (c, p) => kit.scale(c, 0.95 + 0.09 * kit.noise(p.x * 1.5, p.y * 1.5, p.z * 1.5, 1.4, 17))
const stitch = (v) => Math.abs(v) < 0.09
const dash = (v) => Math.floor(v * 3) % 2 == 0
const plushFn = (p) => {
	// centre seam down the front and back, stitched
	if ((p.face == 'front' || p.face == 'back') && stitch(p.x) && dash(p.y)) return STITCH
	return fuzz(TAN, p)
}
const plush = kit.surface(plushFn, { noise: 0.02, rim: 0.04 })
const limb = kit.surface((p) => {
	if ((p.face == 'left' || p.face == 'right') && stitch(p.z) && dash(p.y)) return STITCH
	return fuzz(TAN, p)
}, { noise: 0.02, rim: 0.04 })
const paw = kit.surface((p) => p.face == 'down' || (p.face == 'front' && p.y < 9.9) ? fuzz(CREAM, p) : fuzz(TAN, p), { noise: 0.02, rim: 0.14 })
const cream = kit.surface((p) => fuzz(CREAM, p), { noise: 0.02, rim: 0.12 })
const mane = kit.surface((p) => kit.scale(MANE, 0.8 + 0.35 * kit.noise(p.x * 2, p.y * 2, p.z * 2, 1, 23)), { noise: 0.05, rim: 0.14 })
const black = kit.surface('#1a1412', { noise: 0, rim: 0 })
const claw = kit.surface('#fbfaf4', { noise: 0.02, rim: 0.05 })

// ---------------------------------------------------------------------------------------------- body
const P = L.person({
	skin: TAN,
	torso: plush, upper: limb, fore: limb, thigh: limb, hand: paw, mitt: true,
	foot: 'none', neckPaint: plush,
	torsoShape: { chest: 7.4, waist: 7.0, hip: 7.2, depth: 4.6 },
	headShape: { w: 6.8, d: 4.4, top: 29.0, chin: 22.6, bevel: 1.2 },
	brow: null, nose: false, ears: false, cheeks: false,
	face: {
		eye: { x: 1.5, y: 26.75, w: 0.5, h: 0.55, white: '#141010', iris: '#141010', pupil: '#141010', lid: '#141010', irisR: 0.4, look: 0, lookY: 0, style: 'round' },
		mouth: (p) => {
			if (p.face != 'front') return null
			const top = 24.45 + 0.12 * p.x * p.x, bottom = 23.25 + 0.05 * p.x * p.x
			if (Math.abs(p.x) < 1.75 && p.y < top && p.y > bottom) {
				if (Math.hypot(p.x * 0.8, p.y - 23.5) < 0.62) return '#d9505c'
				return '#4c1414'
			}
			return null
		},
		extra: (p, c) => fuzz(c, p),
	},
})
const { B, H, body, head } = P

// paws for feet: round, cream soles
kit.sides((s, side) => {
	const leg = P[`${side}_leg`]
	B.ball(leg, 'foot', [s * 1.85, 0.95, -0.8], [1.45, 0.95, 2.1], paw, { slices: 3, flat: 0.5 })
	B.box(leg, 'sole', [s * 1.85 - 0.9, 0, -2.3], [s * 1.85 + 0.9, 0.1, 0.6], cream)
	for (let c = 0; c < 4; c++) { const cx = s * 1.85 - 0.9 + c * 0.6; B.box(leg, `claw_${c}`, [cx - 0.2, 0.15, -3.25], [cx + 0.2, 0.45, -2.55], claw) }
})
// four flat white claws on each paw, and the button on the belly
kit.sides((s, side) => {
	for (let c = 0; c < 4; c++) { const z = -0.85 + c * 0.57; B.box(P[`${side}_arm`], `claw_${c}`, [s * 5.0 - 0.32, 8.4, z - 0.17], [s * 5.0 + 0.32, 8.85, z + 0.17], claw) }
})
B.round(body, 'button', [-0.75, 15.6, -2.7], [0.75, 17.1, -2.15], kit.surface((p) => p.face == 'front' && [[-0.25, 16.1], [0.25, 16.1], [-0.25, 16.6], [0.25, 16.6]].some(([x, y]) => Math.hypot(p.x - x, p.y - y) < 0.13) ? '#2a1a10' : '#6a3e22', { noise: 0.02, rim: 0.15 }), { bevel: 0.2, hide: ['back'] })
// seam rings where the arms and legs are sewn on
kit.sides((s, side) => B.taper(P[`${side}_arm`], 'cuff_seam', kit.surface((p) => dash(p.x + p.z) ? STITCH : TAN, { noise: 0, rim: 0 }), { a: [s * 4.98, 11.75, -0.1], b: [s * 4.98, 11.45, -0.1], ra: [1.9, 2.1], rb: [1.9, 2.1], steps: 1 }))

// ---------------------------------------------------------------------------------------------- head
// cream muzzle with a brown nose; round ears with cream insides
H.ball(head, 'muzzle', [0, 25.15, -2.05], [1.75, 0.72, 0.7], cream, { slices: 3, flat: 0.5 })
H.round(head, 'nose', [-0.55, 25.45, -2.95], [0.55, 26.0, -2.5], kit.surface('#5a3018', { noise: 0.02, rim: 0.1 }), { bevel: 0.15, hide: ['back'] })
kit.sides((s, side) => {
	H.ball(head, `ear_${side}`, [s * 2.5, 29.1, 0.1], [0.85, 0.8, 0.4], kit.surface((p) => p.face == 'front' && Math.hypot(p.x - s * 2.5, p.y - 29.15) < 0.45 ? PINK : fuzz(TAN, p), { noise: 0.02, rim: 0.1 }), { slices: 3, axis: 'z', flat: 0.4 })
})
// a tuft of mane between the ears
for (let i = 0; i < 3; i++) H.arc(head, `forelock_${i}`, mane, { at: [-0.7 + i * 0.7, 28.6, -1.5], plane: 'yz', angle: 25 - i * 10, bend: 25, count: 2, len: 0.8, size: [0.7, 0.6], size_end: [0.3, 0.3] })

// ---------------------------------------------------------------------------------------------- mane
// rings of standing tufts: one round the neck on the body, and on the head round the jaw, cheeks and back of the
// skull (never over the face), so the head turns inside its own mane
const ring = (S, bone, name, y, rx, rz, n, o = {}) => {
	const D = Math.PI / 180
	for (let i = 0; i < n; i++) {
		const a = (i + (o.phase || 0)) / n * 360, sx = Math.sin(a * D), cz = Math.cos(a * D)
		if (o.skipFront && cz < -0.55) continue
		const at = [sx * rx, y + (kit.rand(i, 4, 2, o.seed || 1) - 0.5) * 0.5, cz * rz]
		const lift = o.lift ?? 60, j = (kit.rand(i, 9, 3, o.seed || 1) - 0.5) * 16
		const side = Math.abs(sx) > Math.abs(cz)
		const opt = { at, count: o.count || 2, len: o.len || 1.0, size: o.size || [1.7, 1.5], size_end: [0.35, 0.3], overlap: 0.45 }
		if (side) S.arc(bone, `${name}_${i}`, mane, { ...opt, plane: 'xy', angle: Math.sign(sx) * (lift + j), bend: Math.sign(sx) * 18 })
		else S.arc(bone, `${name}_${i}`, mane, { ...opt, plane: 'yz', angle: (cz < 0 ? 1 : -1) * (lift + j), bend: (cz < 0 ? 1 : -1) * 18 })
	}
}
ring(B, body, 'collar', 21.4, 2.9, 2.6, 20, { lift: 72, len: 1.1 })
ring(H, head, 'mane_low', 23.2, 3.1, 2.1, 20, { phase: 0.5, lift: 75, seed: 2, skipFront: true })
ring(H, head, 'mane_mid', 25.4, 3.2, 2.15, 18, { skipFront: true, lift: 70, seed: 3 })
ring(H, head, 'mane_high', 27.5, 3.1, 2.1, 14, { skipFront: true, phase: 0.5, lift: 45, seed: 4, size: [1.6, 1.5] })
// ---------------------------------------------------------------------------------------------- tail
const t1 = B.bone('tail_1', [0, 12.512, 2.024], body, [-30, 0, 0])
B.round(t1, 'tail', [-0.5, 12.05, 2.0], [0.5, 12.95, 4.95], limb, { bevel: 0.25 })
const t2 = B.bone('tail_2', [0, 12.512, 4.784], t1, [-20, 0, 0])
B.round(t2, 'tail', [-0.45, 12.1, 4.7], [0.45, 12.95, 6.4], limb, { bevel: 0.2 })
B.ball(t2, 'tuft', [0, 12.55, 7.0], [0.95, 0.95, 1.0], mane, { slices: 3, flat: 0.4 })
for (const [a, b] of [[30, 0], [-30, 1], [0, 2]]) B.arc(t2, `tuft_${b}`, mane, { at: [0, 12.55, 7.6], plane: 'xz', angle: a, bend: 0, count: 1, len: 0.9, size: [0.5, 0.5] })

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish()
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
