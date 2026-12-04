// Pinto, the leader of the wandering exiles, remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\exile_pinto.js
//
// npc_exile_pinto.py: a spotted giant 3.2 blocks tall. A huge round egg of a body in yellow hide covered in brown
// polka dots, a pale belly patch with a small Hollow hole at the navel, thick short arms with big round mitt hands,
// tiny stubby legs with round feet. His face is a tiki-like bone mask over the whole head: a tall carved plank with a
// heavy brow, round deep-set eyes with gold pupils, a broad flat nose, a wide rectangular grin full of square teeth,
// red-brown carved lines, and a fan crest of five carved plumes on top. A bone-bead necklace, a woven strap across
// the belly with a gourd and a pouch. Not the person template: his own shape, in the file's own units. Bones and
// pivots are the current model's.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const L = require(path.resolve('BlockbenchRemake/scripts/lib_exiles.js'))(kit)

kit.start('exile_pinto', { px: 2 })

// ---------------------------------------------------------------------------------------------- materials
const YELLOW = '#e2b43e', SPOT = '#7b4a22', BELLY = '#f1e2b4', CARVE = '#8c3a24'
const spotAt = (p) => {
	const C = 4.6, cx = Math.floor(p.x / C), cy = Math.floor(p.y / C), cz = Math.floor(p.z / C)
	for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) for (let k = -1; k <= 1; k++) {
		const a = cx + i, b = cy + j, c = cz + k
		if (kit.rand(a, b, c, 3) < 0.35) continue
		const q = [(a + 0.2 + 0.6 * kit.rand(a, b, c, 4)) * C, (b + 0.2 + 0.6 * kit.rand(a, b, c, 5)) * C, (c + 0.2 + 0.6 * kit.rand(a, b, c, 6)) * C]
		const r = 1.1 + 0.7 * kit.rand(a, b, c, 7)
		if (Math.hypot(p.x - q[0], p.y - q[1], p.z - q[2]) < r) return true
	}
	return false
}
const BODY_C = [0, 24.2, 0.4], BODY_R = [9.6, 15.6, 8.5]
const hideFn = (p) => {
	// pale belly patch on the front of the body, with the Hollow hole at the navel
	if (p.name && p.name.startsWith('egg') && p.z < -2) {
		const e = (p.x / 6.2) ** 2 + ((p.y - 22.5) / 8.6) ** 2
		if (e < 1) {
			const h = Math.hypot(p.x, p.y - 21.2)
			if (h < 1.05) return '#0b0808'
			return kit.scale(BELLY, 0.96 + 0.06 * kit.noise(p.x, p.y, p.z, 2, 8))
		}
	}
	return spotAt(p) ? SPOT : kit.scale(YELLOW, 0.95 + 0.08 * kit.noise(p.x, p.y, p.z, 3, 9))
}
const hide = kit.surface(hideFn, { noise: 0.03, rim: 0.08, shade: (p) => 0.85 + Math.min(0.18, p.y / 160) })
const mask = kit.surface((p) => {
	let c = kit.scale('#ebe3cf', 0.94 + 0.08 * kit.noise(p.x, p.y, p.z, 2.5, 5))
	if (p.face == 'front' && p.name.startsWith('plank')) {
		// carved red-brown lines: a border, chevrons on the cheeks, bands on the forehead
		const ax = Math.abs(p.x)
		if (ax > 4.2 && ax < 4.55 && p.y > 36 && p.y < 49.5) return CARVE
		if (p.y > 46.6 && p.y < 49.2 && (Math.abs(((p.y - 46.6) % 1.3) - 0.2) < 0.18)) return CARVE
		if (ax > 3.0 && ax < 4.1 && p.y > 38.6 && p.y < 41.2 && Math.abs((p.y - 38.6) - Math.abs(ax - 3.55) * 1.6) < 0.25) return CARVE
		// the deep-set eyes: dark sockets with gold pupils
		for (const s of [-1, 1]) {
			const d = Math.hypot(p.x - s * 2.35, p.y - 42.7)
			if (d < 0.6) return { c: '#ffcf3a', glow: true }
			if (d < 0.85) return { c: '#a8740e', glow: true }
			if (d < 1.55) return '#21140c'
			if (d < 1.85) return CARVE
		}
		// the grin: a dark rectangle behind the teeth
		if (ax < 4.0 && p.y > 36.2 && p.y < 38.5) return '#1c100a'
	}
	return c
}, { noise: 0.02, rim: 0.1 })
const tooth = kit.surface('#f7f2e4', { noise: 0.03, rim: 0.12 })
const plume = kit.surface((p) => Math.abs(((p.y + p.x * 0.3) % 1.2 + 1.2) % 1.2 - 0.6) < 0.12 ? CARVE : kit.scale('#ebe3cf', 0.95 + 0.07 * kit.noise(p.x, p.y, p.z, 2, 6)), { noise: 0.02, rim: 0.1 })
const bead = L.bonePaint('#efe8d6', { seed: 4 })
const weave = kit.surface((p) => (Math.floor(p.x * 1.6 + p.y * 1.6) + Math.floor(p.x * 1.6 - p.y * 1.6)) % 2 == 0 ? '#a47a40' : '#7a5628', { noise: 0.04, rim: 0.06 })
const gourdPaint = kit.surface((p) => kit.mix('#c69a4a', '#8a5e28', kit.noise(p.x, p.y, p.z, 1.5, 4)), { noise: 0.05, rim: 0.12 })
const leather = kit.surface((p) => kit.scale('#6a4428', 0.9 + 0.2 * kit.noise(p.x, p.y, p.z, 1.5, 5)), { noise: 0.04, rim: 0.12 })

// ---------------------------------------------------------------------------------------------- bones
const root = kit.bone('root', [0, 0, 0])
const body = kit.bone('body', [0, 18, 0], root)
const head = kit.bone('head', [0, 36, 0], body)

// ---------------------------------------------------------------------------------------------- body
const EGG_SLICES = 10, EGG_FLAT = 0.3
kit.ball(body, 'egg', BODY_C, BODY_R, hide, { slices: EGG_SLICES, flat: EGG_FLAT })
// where the front of the egg is at (x, y): matches kit.ball's slices and their cut corners
const eggFront = (x, y) => {
	const t = (y - BODY_C[1]) / BODY_R[1]
	const k = Math.min(EGG_SLICES - 1, Math.max(0, Math.floor((t + 1) / 2 * EGG_SLICES)))
	const tm = -1 + (2 * k + 1) / EGG_SLICES
	const s = Math.sqrt(Math.max(0, 1 - tm * tm)) * (1 - EGG_FLAT) + EGG_FLAT
	const hx = BODY_R[0] * s, hz = BODY_R[2] * s
	return BODY_C[2] - (Math.abs(x) < hx * 0.7 ? hz : hz * 0.7)
}
// the rim of the navel hole
{
	const z = eggFront(0, 21.2)
	for (const [n, lo, hi] of [['t', [-1.4, 22.25, z - 0.35], [1.4, 22.6, z + 0.2]], ['b', [-1.4, 19.8, z - 0.35], [1.4, 20.15, z + 0.2]],
		['l', [1.05, 20.15, z - 0.35], [1.4, 22.25, z + 0.2]], ['r', [-1.4, 20.15, z - 0.35], [-1.05, 22.25, z + 0.2]]]) kit.box(body, `hole_rim_${n}`, lo, hi, bead, { hide: ['back'] })
}

// the woven strap from the left shoulder down to the right hip, laid on the egg in short pieces
const A = [7.4, 34.2], Bp = [-7.6, 15.8]
const ang = Math.atan2(A[0] - Bp[0], A[1] - Bp[1]) * 180 / Math.PI
const N = 12
for (let i = 0; i < N; i++) {
	const t = (i + 0.5) / N, x = Bp[0] + (A[0] - Bp[0]) * t, y = Bp[1] + (A[1] - Bp[1]) * t
	const z = eggFront(x, y)
	const half = Math.hypot(A[0] - Bp[0], A[1] - Bp[1]) / N / 2 + 0.15
	kit.box(body, `strap_${i}`, [x - 0.85, y - half, z - 0.4], [x + 0.85, y + half, z + 0.25], weave, { rot: [0, 0, ang], pivot: [x, y, z], hide: ['back'] })
}
// gourd and pouch hanging from the strap at the hip
kit.box(body, 'gourd_cord', [-8.35, 13.0, -5.2], [-8.05, 16.2, -4.9], weave)
kit.ball(body, 'gourd_low', [-8.2, 10.6, -5.0], [1.9, 2.0, 1.8], gourdPaint, { slices: 3, flat: 0.4 })
kit.ball(body, 'gourd_high', [-8.2, 13.3, -5.0], [1.15, 1.0, 1.1], gourdPaint, { slices: 3, flat: 0.4 })
kit.box(body, 'gourd_stopper', [-8.55, 14.1, -5.35], [-7.85, 14.9, -4.65], leather)
kit.round(body, 'pouch', [-5.6, 11.4, -7.1], [-2.6, 14.6, -5.2], leather, { bevel: 0.45 })
kit.box(body, 'pouch_flap', [-5.7, 13.6, -7.25], [-2.5, 14.75, -5.1], kit.surface('#553620', { noise: 0.03, rim: 0.1 }))

// the bone-bead necklace, dipping on the chest below the mask
for (let i = 0; i < 18; i++) {
	const a = i / 18 * Math.PI * 2, sx = Math.sin(a), cz = -Math.cos(a)
	const y = 37.0 - 3.2 * Math.max(0, -cz) ** 1.5
	const t = (y - BODY_C[1]) / BODY_R[1], s = Math.sqrt(Math.max(0, 1 - t * t)) * (1 - EGG_FLAT) + EGG_FLAT
	const r = 0.55 + (i % 3 == 0 ? 0.25 : 0)
	const x = sx * (BODY_R[0] * s * 0.82 + 0.35), z = BODY_C[2] + cz * (BODY_R[2] * s * 0.95 + 0.35)
	kit.ball(body, `bead_${i}`, [x, y, z], [r, r * 1.2, r], bead, { slices: 2, flat: 0.5 })
}

// ---------------------------------------------------------------------------------------------- legs
kit.sides((s, side) => {
	const leg = kit.bone(`${side}_leg`, [s * 3.8, 18, 0], root)
	kit.taper(leg, 'leg', hide, { a: [s * 4.0, 12.5, 0.2], b: [s * 4.2, 2.4, -0.4], ra: [5.8, 6.0], rb: [5.0, 5.2], steps: 2, bevel: 1.0, curve: 0.6 })
	kit.ball(leg, 'foot', [s * 4.2, 1.4, -1.6], [3.0, 1.4, 3.8], hide, { slices: 3, flat: 0.5 })
	for (const t of [-1.6, 0, 1.6]) kit.ball(leg, `toe_${t}`, [s * 4.2 + t, 0.75, -5.2], [0.75, 0.75, 0.7], hide, { slices: 2, flat: 0.55 })
})

// ---------------------------------------------------------------------------------------------- arms
kit.sides((s, side) => {
	const arm = kit.bone(`${side}_arm`, [s * 13.3, 33, 0], body)
	kit.ball(arm, 'shoulder', [s * 11.6, 32.6, 0.2], [2.9, 2.9, 3.1], hide, { slices: 3, flat: 0.45 })
	kit.taper(arm, 'arm', hide, { a: [s * 12.6, 32.4, 0.2], b: [s * 13.8, 23.0, -0.4], ra: [4.6, 4.8], rb: [4.0, 4.2], steps: 3, bevel: 0.9, curve: 0.5 })
	kit.ball(arm, 'mitt', [s * 14.0, 20.0, -0.6], [2.6, 3.0, 2.8], hide, { slices: 3, flat: 0.45 })
	kit.arc(arm, 'thumb', hide, { at: [s * 13.0, 21.6, -2.6], plane: 'yz', angle: 150, bend: 18, count: 2, len: 1.5, size: [1.6, 1.6], size_end: [1.2, 1.2] })
})

// ---------------------------------------------------------------------------------------------- head and mask
kit.ball(head, 'skull', [0, 42.2, 1.0], [6.1, 6.6, 5.6], hide, { slices: 5, flat: 0.4 })
kit.round(head, 'plank', [-5.1, 35.6, -7.0], [5.1, 50.0, -4.2], mask, { bevel: [0.6, 0.6, 0.4] })
kit.round(head, 'brow', [-5.4, 44.5, -7.9], [5.4, 46.1, -6.4], mask, { bevel: 0.45 })
kit.round(head, 'nose', [-1.7, 39.0, -8.0], [1.7, 42.6, -6.5], mask, { bevel: [0.5, 0.3, 0.4] })
kit.sides((s) => kit.box(head, `nostril_${s}`, [s * 0.5, 39.0, -8.05], [s * 1.2, 39.45, -7.95], kit.surface('#3a2416', { noise: 0, rim: 0 }), { hide: ['back'] }))
for (let i = 0; i < 6; i++) {
	const x0 = -3.75 + i * 1.27
	kit.box(head, `tooth_up_${i}`, [x0, 37.45, -7.25], [x0 + 1.07, 38.35, -6.85], tooth, { hide: ['back'] })
	kit.box(head, `tooth_low_${i}`, [x0 + 0.1, 36.35, -7.2], [x0 + 1.0, 37.25, -6.85], tooth, { hide: ['back'] })
}
kit.sides((s) => kit.round(head, `ear_plate_${s}`, [s * 5.0, 38.5, -6.0], [s * 6.2, 46.0, -4.6], mask, { bevel: 0.3 }))
// the fan crest of five carved plumes
for (let i = 0; i < 5; i++) {
	const a = (i - 2) * 24
	kit.arc(head, `plume_${i}`, plume, { at: [(i - 2) * 1.5, 49.4, -5.4], plane: 'xy', angle: a * 1.15, bend: (i - 2) * 3, count: 3, len: 2.0, size: [1.7, 1.0], size_end: [2.3, 0.8], overlap: 0.2 })
}

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish({ poses: [['move.walk', 0.3]] })
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
