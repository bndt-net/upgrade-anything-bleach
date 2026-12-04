// Grimmjow Jaegerjaquez, Sexta Espada (sealed), remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\espada_grimmjow.js
//
// Following BlockbenchRemake/references.md: a short white jacket with a ragged hem, worn wide open with turned-back
// lapels and a popped collar lined in black, sleeves rolled up to the elbow; a bare, muscled chest crossed by a
// long scar; the Hollow hole goes right through the abdomen (raised bone rim) and shows the jacket behind it.
// Black sash, white hakama, dark shoes, Pantera sheathed at the left hip (teal grip). Light-blue hair swept back
// in spiky locks with a few strands falling over the forehead, cyan eyes with green markings under the outer
// corners, an angry brow and a toothy smirk, and the jaw-bone mask fragment along his right cheek.
// Bones and pivots are the current model's, so its animations fit.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const L = require(path.resolve('BlockbenchRemake/scripts/lib_arrancar.js'))(kit)

kit.start('espada_grimmjow', { px: 2 })
const F = { hip: 11.4, shoulder: 20.9, neck: 22.8, armX: 4.75, legX: 1.9 }
const n = F.neck

// ---------------------------------------------------------------------------------------------- materials
const SKIN = '#e3b994', HAIR = '#6fc3e4', MARK = '#2fb36a'
const hair = L.hair(HAIR, { seed: 6, dark: '#3f8fb8', light: '#a8e4f6' })
const mask = L.bonePaint()
const teeth = kit.surface('#faf8f0', { noise: 0.02, rim: 0.05 })
const chest = kit.surface((p) => {
	const x = Math.abs(p.x), y = p.y
	// the long scar across the chest, from his right shoulder down to his left hip
	if (p.face == 'front' && y > 12.6 && y < 20.4 && Math.abs(p.x - (-2.7 + (20.4 - y) * 0.72)) < 0.26) return '#a35f55'
	if (y > 19.0 && y < 19.35 && x < 2.6) return kit.scale(SKIN, 0.8) // under the pecs
	if (x < 0.12 && y < 19.0) return kit.scale(SKIN, 0.84) // centre line
	if (y < 19.0 && y > 13.0 && x < 1.6 && x > 0.15) {
		if (((y - 13.0) % 1.5) < 0.22) return kit.scale(SKIN, 0.86) // abs
	}
	if (x > 1.9 && x < 2.2 && y > 15 && y < 18.5) return kit.scale(SKIN, 0.9) // flank
	return SKIN
}, { noise: 0.02, rim: 0.03 })
const open = (y) => y < F.hip + 0.6 ? 0 : 1.25 + (y - F.hip) * 0.11
const prof = L.prof(1.02, 1, 4.15)
// a ragged black hem: a sawtooth of torn cloth along the bottom of the jacket
const tear = (p) => { const u = p.x * 0.55 + p.z * 0.55; return 1.7 + Math.abs(((u % 1) + 1) % 1 - 0.5) * 2.6 + (Math.floor(u) % 3 == 0 ? 0.5 : 0) }
const jacket = L.jacket({ open, inner: chest, seed: 3, extra: (p) => p.y < F.hip + tear(p) && p.face != 'up' && p.face != 'down' ? L.C.trim : undefined })

// ---------------------------------------------------------------------------------------------- bones
const root = kit.bone('root', [0, 0, 0])
const body = kit.bone('body', [0, F.hip, 0], root)
const head = kit.bone('head', [0, n, 0], body)
const arms = { right: kit.bone('right_arm', [-F.armX, F.shoulder, 0], body), left: kit.bone('left_arm', [F.armX, F.shoulder, 0], body) }
const legs = { right: kit.bone('right_leg', [-F.legX, F.hip, 0], root), left: kit.bone('left_leg', [F.legX, F.hip, 0], root) }
const scabbard = kit.bone('scabbard_left', [5.13, 11.59, -2.47], body, [-24, 0, 0])

// ---------------------------------------------------------------------------------------------- legs
kit.sides((s, side) => L.hakamaLeg(legs[side], s, F))

// ---------------------------------------------------------------------------------------------- torso
kit.round(body, 'hakama_waist', [-3.75, F.hip - 0.9, -2.35], [3.75, F.hip + 1.5, 2.45], L.cloth(L.C.white, { seed: 8 }), { bevel: 0.7, axes: 'xz' })
L.torso(body, 'torso', jacket, {
	y0: F.hip + 1.0, y1: n - 0.1, steps: 5, prof,
	hole: { y: 15.4, r: 0.85, backed: true, back: '#9a9ca6' }, rim: L.bonePaint(),
})
L.sash(body, F.hip + 0.95, 3.6, 2.4, { knot: -1 })
// turned-back lapels on the chest (wide at the top, narrowing to the waist) and a popped collar that flares out
kit.sides((s, side) => {
	for (let k = 0; k < 4; k++) {
		const y0 = F.hip + 2.0 + k * 2.2, y1 = y0 + 2.3, w = 0.55 + k * 0.32
		const x = open((y0 + y1) / 2), zf = 0.1 - prof(((y0 + y1) / 2 - (F.hip + 1.0)) / (n - 0.1 - F.hip - 1.0))[1]
		kit.box(body, `lapel_${side}_${k}`, [s * (x - 0.05), y0, zf - 0.3], [s * (x + w), y1, zf + 0.4], L.jacket({ extra: (p) => p.face == 'front' && Math.abs(p.x) < x + 0.25 ? L.C.trim : undefined }), { hide: ['back'] })
	}
	kit.box(body, `collar_${side}`, [s * 1.4, n - 0.8, -1.9], [s * 1.9, n + 2.0, 2.0], L.jacket({ extra: (p) => p.y > n + 1.6 ? L.C.trim : undefined }), { rot: [0, 0, s * 16], pivot: [s * 1.6, n - 0.8, 0] })
	kit.box(body, `collar_wing_${side}`, [s * 1.6, n - 0.6, -2.7], [s * 2.05, n + 1.7, -1.85], L.jacket(), { rot: [0, s * 25, s * 16], pivot: [s * 1.6, n - 0.6, -1.9] })
})
kit.box(body, 'collar_back', [-1.85, n - 0.8, 1.6], [1.85, n + 2.2, 2.1], L.jacket({ extra: (p) => p.y > n + 1.8 ? L.C.trim : undefined }), { rot: [-12, 0, 0], pivot: [0, n - 0.8, 1.8] })
// the popped collar is lined in black: a dark layer just inside each piece
const lining = L.dark('#17171c')
kit.sides((s, side) => kit.box(body, `collar_lining_${side}`, [s * 1.22, n - 0.6, -1.75], [s * 1.5, n + 1.85, 1.85], lining, { rot: [0, 0, s * 16], pivot: [s * 1.6, n - 0.8, 0] }))
kit.box(body, 'collar_lining_back', [-1.7, n - 0.6, 1.42], [1.7, n + 2.05, 1.7], lining, { rot: [-12, 0, 0], pivot: [0, n - 0.8, 1.8] })

// ---------------------------------------------------------------------------------------------- arms
// sleeves rolled up to the elbow over bare forearms
const forearm = kit.surface(SKIN, { noise: 0.02, rim: 0.04 })
kit.sides((s, side) => L.arm(arms[side], s, F, { skin: SKIN, fore: forearm, roll: L.cloth(L.C.white, { seed: 21 + s }) }))

// ---------------------------------------------------------------------------------------------- head
L.head(head, {
	n, skin: SKIN, mouth: 'smirk', lip: '#8d5446',
	eyes: { iris: '#36d6ea', style: 'narrow', glow: true, lid: '#123044', outerLid: true },
	brows: { color: '#3f8fb8', tilt: -14, y: 4.0, h: 0.3 },
	face: (p, y) => {
		const x = Math.abs(p.x)
		// teal markings under the outer corners of both eyes, slanting down and out
		const k = (x - 1.25) * 0.55
		if (x > 1.25 && x < 2.2 && y > 2.95 - k && y < 3.25 - k) return { c: MARK, glow: true }
		return undefined
	},
})
L.hairCap(head, n, hair, { back: 2.2, sideLow: 3.6, front: 5.1 })
// swept back from the hairline in spiky locks that lift off the back of the head
L.backFall(head, n, hair, 'swept', { xs: [-2.3, -1.4, -0.45, 0.45, 1.4, 2.3], z: -2.75, top: 6.7, angle: -70, bend: (k) => (k < 2 ? -14 : 14), count: 5, len: 1.45, size: [1.1, 1.1], size_end: [0.3, 0.25] })
L.backFall(head, n, hair, 'crown', { xs: [-1.85, -0.6, 0.6, 1.85], z: -0.4, top: 7.05, angle: -84, bend: (k) => (k < 2 ? -20 : 16), count: 4, len: 1.45, size: [1.1, 1.1], size_end: [0.3, 0.25] })
L.backFall(head, n, hair, 'spike', { xs: [-1.5, 0, 1.5], z: -1.2, top: 7.2, angle: -48, bend: -12, count: 3, len: 1.35, size: [1.0, 1.0], size_end: [0.25, 0.25] })
L.backFall(head, n, hair, 'nape', { xs: [-2.0, -0.7, 0.7, 2.0], z: 2.6, top: 5.6, angle: -150, bend: 10, count: 3, len: 1.1, size: [1.1, 0.8], size_end: [0.35, 0.3] })
kit.sides((s, side) => {
	const temple = kit.bone(`temple_${side}`, [s * 2.75, n + 5.3, -1.8], head, [0, 0, s * -8])
	L.backFall(temple, n, hair, `side_${side}`, { xs: [s * 2.75, s * 2.65], z: -1.9, top: 5.4, angle: -95, bend: -14, count: 4, len: 1.2, size: [0.7, 0.9], size_end: [0.3, 0.3] })
})
// a few strands falling forward over the forehead
const strands = [[-0.9, 0], [0.1, 1], [0.8, 2]]
for (const [x, i] of strands) L.lock(head, `strand_${i}`, hair, { at: [x, n + 6.5, -3.2], plane: 'yz', angle: 168 - i * 5, bend: -10, count: 3, len: 0.85, size: [0.55, 0.45], size_end: [0.25, 0.25] })

// the jaw-bone fragment along his right cheek: a strip of bone on the jaw line carrying a row of teeth
kit.box(head, 'jawbone_front', [-2.55, n + 0.85, -3.02], [-1.15, n + 1.35, -2.7], mask, { rot: [0, 0, -10], pivot: [-1.8, n + 1.1, -2.85] })
kit.box(head, 'jawbone_side', [-2.42, n + 0.9, -2.75], [-2.02, n + 1.45, 0.9], mask)
kit.box(head, 'jawbone_hinge', [-2.5, n + 1.35, 0.05], [-2.05, n + 2.75, 0.95], mask)
for (let i = 0; i < 3; i++) kit.box(head, `fang_${i}`, [-2.45 + i * 0.42, n + 1.3, -3.0], [-2.15 + i * 0.42, n + 1.8 - i * 0.08, -2.78], teeth, { rot: [0, 0, -10], pivot: [-1.8, n + 1.1, -2.85] })
for (let i = 0; i < 4; i++) kit.box(head, `molar_${i}`, [-2.4, n + 1.4, -2.55 + i * 0.8], [-2.07, n + 1.85, -2.05 + i * 0.8], teeth)

// ---------------------------------------------------------------------------------------------- Pantera, sheathed
L.sheathedSword(scabbard, [4.55, 11.6, -0.4], {
	wrap: '#2f8fb2', sheath: '#e9e6dc',
	guardShape: (b, [x, y, z]) => {
		kit.box(b, 'tsuba', [x - 0.95, y - 0.75, z - 0.25], [x + 0.95, y + 1.25, z + 0.05], L.flat('#25313a'))
		kit.box(b, 'tsuba_hook', [x - 0.35, y + 1.2, z - 0.25], [x + 0.35, y + 1.6, z + 0.05], L.flat('#25313a'))
	},
})

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish()
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
