// Caparazon, the knight of the wandering exiles, remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\exile_caparazon.js
//
// npc_exile_caparazon.py: a tall, stiff Arrancar whose mask is a beetle's head - a domed helm over the crown with
// a visor slit (two amber eyes glow in it), mandible guards curving round the jaw and one great curved horn rising
// forward from the brow with a forked tip. Below the mask a weathered jaw and a set mouth. A white plated tunic:
// overlapping shell bands down the chest, a beetle's split wing-case over the back, layered rounded pauldrons, a dark
// sash, plated tassets over white hakama, greaves and sabatons. A long lance with a cone guard slung across his back.
// Built on the shared person in lib_exiles.js; bones and pivots are the current model's.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const L = require(path.resolve('BlockbenchRemake/scripts/lib_exiles.js'))(kit)

kit.start('exile_caparazon', { px: 2 })

const K = 12 / 11.04
// ---------------------------------------------------------------------------------------------- materials
const WHITE = '#e9e4d6', SKIN = '#cbb59c'
const shell = kit.surface((p) => {
	// beetle shell: faint growth lines and a darker lower edge on every plate
	let c = kit.scale(WHITE, 0.94 + 0.08 * kit.noise(p.x, p.y, p.z, 2, 3))
	if (kit.noise(p.x * 2, p.y * 0.5, p.z * 2, 1.5, 4) > 0.72) c = kit.scale(c, 0.94)
	if (p.j == p.h - 1 && p.face != 'up' && p.face != 'down') c = kit.scale(c, 0.72)
	return c
}, { noise: 0.02, rim: 0.12 })
const shellDark = kit.surface(kit.scale(WHITE, 0.8), { noise: 0.03, rim: 0.1 })
const cloth = L.fabric(kit.scale(WHITE, 0.97), { seed: 4, fold: 1.1, dirt: 0.15, dirtColor: '#a8987a' })
const sash = L.fabric('#2c2b38', { seed: 5, fold: 0.7 })
const seam = kit.surface('#3a3530', { noise: 0, rim: 0 })
const visor = kit.surface((p) => {
	if (p.face == 'front' && p.y > 26.5 && p.y < 27.1) {
		for (const s of [-1, 1]) {
			const d = Math.hypot((p.x - s * 1.25) / 0.55, (p.y - 26.8) / 0.26)
			if (d < 0.6) return { c: '#ffd35a', glow: true }
			if (d < 1) return { c: '#d0861c', glow: true }
		}
		return '#100c0a'
	}
	let c = kit.scale(WHITE, 0.95 + 0.07 * kit.noise(p.x, p.y, p.z, 2, 6))
	if (p.face == 'front' && Math.abs(p.x) < 0.1) c = kit.scale(c, 0.8)
	return c
}, { noise: 0.02, rim: 0.12 })
const wood = L.wood('#6e4a2c', 7)
const steel = kit.surface((p) => kit.scale('#b8bcc2', 0.85 + 0.25 * kit.noise(p.x, p.y, p.z, 1.5, 9)), { noise: 0.03, rim: 0.15 })
const grip = kit.surface((p) => Math.floor(p.y * 2.5) % 2 == 0 ? '#3a2a20' : '#5a4030', { noise: 0.03, rim: 0 })

// ---------------------------------------------------------------------------------------------- body
const P = L.person({
	k: K,
	skin: SKIN,
	torso: cloth, upper: cloth, fore: cloth, thigh: cloth, foot: 'shoe', footPaint: shell,
	torsoShape: { chest: 7.8, waist: 6.4, hip: 6.8, depth: 4.4 },
	headShape: { w: 5.8, d: 6.0, top: 29.0, chin: 22.4 },
	brow: null, ears: false,
	face: {
		mouth: (p) => p.face == 'front' && Math.abs(p.x) < 0.95 && Math.abs(p.y - 23.7) < 0.08 ? '#5a3a30' : null,
		extra: (p, c) => {
			// weathered: a scar across the chin, a few lines
			if (Math.abs((p.y - 23.0) - (p.x - 0.6) * 0.8) < 0.08 && p.x > 0.2 && p.x < 1.4) return kit.scale(c, 0.78)
			return kit.scale(c, 0.95 + 0.06 * kit.noise(p.x * 3, p.y * 3, 0, 1, 12))
		},
	},
})
const { B, H, body, head } = P

// chest: overlapping shell bands, each tipped back at the top like shingles
for (let i = 0; i < 4; i++) {
	const y1 = 21.5 - i * 1.85, y0 = y1 - 2.15, w = 3.95 - i * 0.28
	B.round(body, `band_${i}`, [-w, y0, -2.65 - i * 0.04], [w, y1, -1.6], shell, { bevel: [0.6, 0.3, 0.3], rot: [-7, 0, 0], pivot: [0, y1, -2.0], hide: ['back'] })
}
// back: the split wing-case, two domes with a dark seam between
kit.sides((s, side) => B.ball(body, `elytron_${side}`, [s * 2.0, 17.6, 2.15], [1.95, 4.4, 0.95], shell, { slices: 3, flat: 0.55 }))
B.box(body, 'elytra_seam', [-0.06, 13.4, 2.0], [0.06, 21.8, 3.0], seam)
// dark sash with a hanging end
B.taper(body, 'sash', sash, { a: [0, 12.5, 0], b: [0, 14.3, 0], ra: [7.1, 4.8], rb: [7.4, 5.0], steps: 1, bevel: 0.6 })
B.box(body, 'sash_end', [2.0, 9.4, -2.75], [2.9, 12.8, -2.45], sash, { hide: ['back'], rot: [0, 0, 6], pivot: [2.45, 12.8, -2.6] })
// a gorget of two shell rings round the neck
B.taper(body, 'gorget', shell, { a: [0, 21.2, 0], b: [0, 22.6, 0], ra: [4.6, 4.4], rb: [3.4, 3.2], steps: 2, bevel: 0.5 })

// tassets: two plates on each front flap, one at the back
kit.sides((s, side) => {
	const t = B.bone(`skirt_front_${side}`, [s * 3 / K, 13.4 / K, -3.9 / K], body)
	B.box(t, 'tasset_a', [s * 0.4, 10.4, -2.75], [s * 3.7, 13.0, -2.3], shell, { rot: [6, 0, s * -4], pivot: [s * 2, 13, -2.5] })
	B.box(t, 'tasset_b', [s * 0.5, 8.4, -2.95], [s * 3.9, 10.8, -2.45], shell, { rot: [8, 0, s * -6], pivot: [s * 2, 10.8, -2.7] })
})
const tb = B.bone('tasset_back', [0, 13.4 / K, 3.6 / K], body)
B.box(tb, 'tasset_a', [-3.6, 10.3, 2.3], [3.6, 13.0, 2.75], shell, { rot: [-6, 0, 0], pivot: [0, 13, 2.5] })
B.box(tb, 'tasset_b', [-3.7, 8.4, 2.45], [3.7, 10.7, 2.95], shell, { rot: [-8, 0, 0], pivot: [0, 10.7, 2.7] })

// pauldrons: three rounded plates stepping down each shoulder; bracers on the forearms
kit.sides((s, side) => {
	const arm = P[`${side}_arm`]
	B.round(arm, 'pauldron_a', [s * 2.7, 20.0, -2.3], [s * 6.8, 22.0, 2.3], shell, { bevel: [0.8, 0.5, 0.8] })
	B.round(arm, 'pauldron_b', [s * 3.4, 18.9, -2.15], [s * 7.1, 20.5, 2.15], shell, { bevel: [0.7, 0.4, 0.7], rot: [0, 0, s * 14], pivot: [s * 5.2, 19.7, 0] })
	B.round(arm, 'pauldron_c', [s * 3.9, 17.9, -1.95], [s * 7.2, 19.3, 1.95], shell, { bevel: [0.6, 0.35, 0.6], rot: [0, 0, s * 24], pivot: [s * 5.5, 18.6, 0] })
	B.taper(arm, 'bracer', shell, { a: [s * 4.92, 15.0, 0.05], b: [s * 5.0, 11.7, -0.08], ra: [2.55, 2.65], rb: [2.15, 2.3], steps: 2, bevel: 0.45 })
	B.round(arm, 'bracer_ridge', [s * 4.9 - 0.3, 12.0, -1.45], [s * 4.9 + 0.3, 14.8, -1.05], shellDark, { bevel: 0.12, hide: ['back'] })
})
// hakama flaring over the legs, greaves on the shins, plated sabatons
kit.sides((s, side) => {
	const leg = P[`${side}_leg`]
	B.taper(leg, 'hakama', cloth, { a: [s * 1.95, 11.6, 0], b: [s * 2.0, 5.6, 0], ra: [3.8, 4.1], rb: [4.3, 4.6], steps: 2, bevel: 0.5 })
	B.round(leg, 'greave', [s * 1.85 - 1.35, 1.6, -1.75], [s * 1.85 + 1.35, 6.2, 1.55], shell, { bevel: [0.5, 0.2, 0.5] })
	B.round(leg, 'knee', [s * 1.85 - 1.1, 5.4, -2.25], [s * 1.85 + 1.1, 7.2, -1.3], shell, { bevel: 0.35 })
	for (let i = 0; i < 2; i++) B.box(leg, `toe_plate_${i}`, [s * 1.85 - 1.2, 1.2 - i * 0.35, -2.2 - i * 0.9], [s * 1.85 + 1.2, 1.95 - i * 0.35, -1.0 - i * 0.9], shell)
})

// ---------------------------------------------------------------------------------------------- the beetle helm
// domed helm over the crown, a visor with a glowing slit, cheek plates, mandible guards curving round the jaw
H.ball(head, 'dome', [0, 28.3, 0.25], [3.45, 2.05, 3.6], shell, { slices: 3, flat: 0.45 })
H.round(head, 'visor', [-3.05, 25.95, -3.6], [3.05, 28.3, -2.4], visor, { bevel: [0.5, 0.3, 0.3], px: 4 })
H.round(head, 'brow_ridge', [-3.2, 27.9, -3.85], [3.2, 28.55, -2.8], shell, { bevel: 0.25 })
kit.sides((s) => H.round(head, `cheek_plate_${s}`, [s * 2.55, 24.6, -2.6], [s * 3.3, 28.0, 1.8], shell, { bevel: 0.3 }))
H.round(head, 'neck_guard', [-3.1, 24.4, 1.0], [3.1, 27.6, 3.65], shell, { bevel: 0.6 })
kit.sides((s, side) => {
	H.arc(head, `mandible_${side}`, shell, { at: [s * 3.05, 24.55, -0.2], plane: 'xz', angle: 180, bend: s * 24, count: 3, len: 1.2, size: [0.75, 1.0], size_end: [0.35, 0.45] })
	H.arc(head, `mandible_low_${side}`, shellDark, { at: [s * 2.85, 23.55, -0.6], plane: 'xz', angle: 182, bend: s * 28, count: 2, len: 1.1, size: [0.55, 0.6], size_end: [0.25, 0.3] })
})
// the great horn: rises forward from the brow and curls back, forked at the tip
const horn = H.bone('horn', [0, 22.08 + (30.4 - 24) / K, -5.2 / K], head)
const tip = H.arc(horn, 'horn', shell, { at: [0, 28.1, -3.4], plane: 'yz', angle: 32, bend: -11, count: 6, len: 1.45, size: [1.55, 1.6], size_end: [0.7, 0.75] })
kit.sides((s) => H.arc(horn, `fork_${s}`, shell, { at: tip.at, plane: 'xy', angle: s * 32, bend: s * -14, count: 2, len: 0.9, size: [0.5, 0.5], size_end: [0.25, 0.25] }))

// ---------------------------------------------------------------------------------------------- the lance
// slung on its own bone across the back; its local frame is upright, the bone leans it
const lance = B.bone('lance', [0, 18 / K, 5.4 / K], body, [0, 0, -32])
const lz = 5.4 / K
B.box(lance, 'butt', [-0.5, -0.4, lz - 0.5], [0.5, 0.4, lz + 0.5], steel)
B.box(lance, 'grip', [-0.45, 0.3, lz - 0.45], [0.45, 5.2, lz + 0.45], grip)
for (let i = 0; i < 4; i++) {
	const r = 2.5 - i * 0.55
	B.round(lance, `vamplate_${i}`, [-r, 5.0 + i * 0.85, lz - r], [r, 5.95 + i * 0.85, lz + r], steel, { bevel: r * 0.3, axes: 'xz' })
}
B.taper(lance, 'shaft', wood, { a: [0, 8.4, lz], b: [0, 31.0, lz], ra: [1.0, 1.0], rb: [0.6, 0.6], steps: 3 })
B.taper(lance, 'head', steel, { a: [0, 30.8, lz], b: [0, 35.5, lz], ra: [1.1, 1.1], rb: [0.2, 0.2], steps: 4 })
B.box(body, 'lance_strap', [-3.4, 15.5, 2.7], [3.4, 16.2, 3.4], kit.surface('#5a3e28', { noise: 0.04, rim: 0 }), { rot: [0, 0, -32], pivot: [0, 16.56, 3.0] })

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish({ poses: [['move.walk', 0.3]] })
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
