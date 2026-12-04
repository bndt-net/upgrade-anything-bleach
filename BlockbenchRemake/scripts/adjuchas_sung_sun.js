// Sung-Sun (Adjuchas): the long white snake, remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\adjuchas_sung_sun.js
//
// Design/HollowRoster.md: "Serpent. Long white snake, pink markings." BlockbenchRemake/references.md (from the
// Bleach Wiki): a large snake, light grey body, white underbelly, three pink dots on each side of the head, the
// mask sitting on top of the head with three pearl-like earrings at its sides.
// A thick light grey snake lying in a spiral: an outer loop on the ground and an inner loop riding on it, every
// turn a rounded, tapering segment on its own bone (coil_1..14) with a rounded joint, so it slithers. The white
// underbelly shows as banded plates along the lower sides of the coil and down the front of the raised neck,
// which rises in an S like a cobra, with a Hollow hole through the throat. The head is a grey snake head with
// three pink dots on each side, pink eyes, nostrils, two fangs and a separate toothed jaw; the white bone mask is
// a plate sitting on top of it (brow ridges, a crest) with three pearls hanging from short strings on each side.
// Bones, pivots and the locator are those of the mod's current model (the inner loop's segments sit 1.2 higher
// than their pivots so they rest on the outer loop).
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const lib = require(path.resolve('BlockbenchRemake/scripts/lib_adjuchas.js'))(kit)

kit.start('adjuchas_sung_sun', { px: 2 })

// ---------------------------------------------------------------------------------------------- materials
const WHITE = '#f4f2ee', GREY = '#d3d4da', GREY_D = '#bdbec6', PINK = '#ff69b4', BELLY = '#f6f4ef'
const tex = (p) => (p.i + p.j) % 2 ? GREY : kit.mix(GREY, GREY_D, 0.5)
/** Scales for a segment that runs along `along` ('z' for the flat coil, 'y' for the neck); u0 keeps the bands running. */
const scales = (A, u0, along, front) => kit.surface((p) => {
	const u = u0 + (along == 'z' ? p.z - A[2] : p.y - A[1])
	const belly = along == 'z' ? 'down' : 'front'
	const band = ((u % 1.4) + 1.4) % 1.4
	if (p.face == belly || (front && p.face == 'front')) return band < 0.25 ? '#d6d2c8' : BELLY
	// the white underbelly wraps the lower part of the coil's sides
	if (along == 'z' && (p.face == 'left' || p.face == 'right') && p.y - A[1] < -0.15 * (p.h / 2)) return band < 0.25 ? '#d6d2c8' : BELLY
	return tex(p)
}, { noise: 0.03, rim: 0.1, shade: (p) => 0.9 + 0.1 * kit.noise(p.x, p.y, p.z, 3, 4) })
const bone = lib.bone(WHITE)
const greyJoint = lib.flat(GREY_D, { rim: 0.08 })
const dark = lib.flat('#0b080c')
const teeth = lib.flat('#fbf8f0')
const eyeSide = (face) => lib.eye(PINK, { face, core: '#ffe2f2', edge: '#8d1f5c', sy: 1.2 })

// ---------------------------------------------------------------------------------------------- coil
const root = kit.bone('root', [0, 0, 0])
const COIL = [[0, 2.9, -4.4], [-4.201, 2.909, -2.518], [-6.297, 2.935, 1.262], [-5.708, 2.978, 5.29], [-2.965, 3.039, 7.963],
	[0.607, 3.117, 8.386], [3.502, 3.212, 6.663], [4.662, 3.325, 3.739], [3.856, 3.455, 0.925], [1.671, 3.603, -0.679],
	[-0.825, 3.767, -0.613], [-2.591, 3.95, 0.837], [-3.045, 4.149, 2.863], [-2.238, 4.366, 4.551]]
const n = COIL.length
const lift = (k) => k >= 9 ? Math.min(1, (k - 8) / 2) * 1.2 : 0
const size = (k) => { const t = k / n; return [5.8 - 4.2 * t, 5.4 - 3.8 * t] }
const coils = []
COIL.forEach((p, k) => coils.push(kit.bone(`coil_${k + 1}`, p, k ? coils[k - 1] : root)))
let u = 0
for (let k = 0; k < n; k++) {
	const A = COIL[k].slice(), next = k + 1 < n ? COIL[k + 1] : null
	A[1] += lift(k)
	let B
	if (next) B = [next[0], next[1] + lift(k + 1), next[2]]
	else { const prev = COIL[k - 1], d = [A[0] - prev[0], A[2] - prev[2]], L = Math.hypot(...d); B = [A[0] + d[0] / L * 3.4, A[1] - 0.6, A[2] + d[1] / L * 3.4] }
	// height: the bottom of the outer loop on the ground
	const [w0, h0] = size(k), [w1, h1] = next ? size(k + 1) : [0.6, 0.6]
	if (k < 9) A[1] = h0 / 2
	if (k + 1 < 9) B[1] = h1 / 2
	const L = Math.hypot(B[0] - A[0], B[2] - A[2])
	// reach a little past the next pivot so the bend stays closed
	const ext = next ? 0.4 : 0
	const B2 = [B[0] + (B[0] - A[0]) / L * ext, B[1], B[2] + (B[2] - A[2]) / L * ext]
	lib.flatSeg(coils[k], `coil`, scales(A, u, 'z'), A, B2, [w0, h0], [w1, h1], { steps: next ? 2 : 3 })
	// a rounded joint at the start of every segment
	if (k > 0) kit.round(coils[k], 'joint', [A[0] - w0 / 2 + 0.3, A[1] - h0 / 2 + 0.15, A[2] - w0 / 2 + 0.3], [A[0] + w0 / 2 - 0.3, A[1] + h0 / 2 - 0.25, A[2] + w0 / 2 - 0.3], lib.flat(GREY_D, { rim: 0.08 }), { axes: 'xz', bevel: w0 * 0.32 })
	u += L
}

// ---------------------------------------------------------------------------------------------- raised neck
const NECK = [[0, 2.6, -4.4], [0, 8.4, -5.6], [0, 14, -4.8], [0, 18.6, -3.6]]
const necks = []
NECK.forEach((p, k) => necks.push(kit.bone(`neck_${k + 1}`, p, k ? necks[k - 1] : root)))
const nsize = (t) => [5.6 - 1.8 * t, 5.0 - 1.4 * t]
const THROAT = { y: 14.4 }
for (let k = 0; k < 4; k++) {
	const A = NECK[k], B = k < 3 ? NECK[k + 1] : [0, 21.4, -5.4]
	const L = Math.hypot(B[1] - A[1], B[2] - A[2])
	const B2 = [0, B[1] + (B[1] - A[1]) / L * 0.5, B[2] + (B[2] - A[2]) / L * 0.5]
	const base = scales(A, k * 5.6, 'y', true)
	const paint = k == 2 ? (p) => {
		// the Hollow hole through the throat, on the front and the back
		if (p.face == 'front' || p.face == 'back') {
			const d = Math.hypot(p.x, p.y - (A[1] + 1.6))
			if (d < 1.0) return '#08060a'
			if (d < 1.4) return '#ffffff'
		}
		return base(p)
	} : base
	const s0 = nsize(k / 4), s1 = nsize((k + 1) / 4)
	lib.seg(necks[k], 'neck', paint, k == 0 ? [0, 1.0, -4.4] : A, B2, s0, s1, { steps: 2 })
	if (k > 0) lib.joint(necks[k], 'joint', greyJoint, [A[0], A[1], A[2]], [s0[0] / 2 - 0.1, 0.9, s0[1] / 2 - 0.1])
}
// ---------------------------------------------------------------------------------------------- head
const head = kit.bone('head', [0, 21.4, -5.4], necks[3])
// the grey head: three pink dots along each side
const DOTS = [-9.8, -11.6, -13.4]
const headPaint = kit.surface((p) => {
	// the snout is built backward and turned half round, so its picture runs the other way
	const z = p.name.startsWith('snout') ? 2 * -9.4 - p.z : p.z
	if ((p.face == 'left' || p.face == 'right') && DOTS.some(d => Math.hypot(z - d, p.y - 21.9) < 0.55)) return PINK
	if (p.face == 'down') return BELLY
	return kit.mix(GREY, GREY_D, kit.noise(p.x, p.y, p.z, 2.5, 6) * 0.8)
}, { noise: 0.03, rim: 0.08 })
kit.ball(head, 'skull', [0, 22.4, -7.6], [3.4, 1.9, 3.4], headPaint, { slices: 3, flat: 0.35 })
lib.flatSeg(head, 'snout', headPaint, [0, 22.2, -9.4], [0, 22.0, -15.0], [5.6, 2.8], [3.2, 2.0], { steps: 3, bevel: 0.5 })
kit.sides((s, side) => {
	kit.box(head, `eye_${side}`, [s * 2.55, 22.7, -11.6], [s * 3.05, 23.6, -10.0], eyeSide(s > 0 ? 'left' : 'right'), { rot: [0, s * -14, 0], pivot: [s * 2.8, 23.1, -10.8] })
	kit.box(head, `nostril_${side}`, [s * 0.5, 22.4, -15.2], [s * 1.1, 22.8, -14.9], dark, { hide: ['back'] })
	kit.arc(head, `fang_${side}`, teeth, { at: [s * 1.1, 21.2, -14.0], plane: 'yz', angle: 176, bend: -10, count: 2, len: 1.0, size: [0.5, 0.55], size_end: [0.25, 0.25] })
})
// the mask: a bone plate sitting on top of the head, from behind the skull to over the eyes
const maskPaint = lib.plates(WHITE, { axis: 'z', period: 2.4, seam: '#a7a196' })
kit.round(head, 'mask', [-3.3, 24.0, -12.2], [3.3, 25.2, -4.0], maskPaint, { bevel: [0.9, 0.35, 0.8] })
kit.round(head, 'mask_crest', [-0.6, 25.1, -11.4], [0.6, 25.9, -4.8], bone, { bevel: 0.25 })
kit.sides((s, side) => {
	kit.box(head, `mask_brow_${side}`, [s * 1.0, 23.7, -12.8], [s * 3.6, 24.6, -11.6], bone, { rot: [0, 0, s * 10], pivot: [s * 1.0, 24.1, -12.2] })
	kit.box(head, `mask_rim_${side}`, [s * 3.0, 23.6, -11.6], [s * 3.6, 24.4, -4.6], bone)
	// three pearl earrings hanging from the mask's side on short strings
	for (let i = 0; i < 3; i++) {
		const z = -8.8 + i * 2.2, x = s * 3.85
		kit.box(head, `string_${side}_${i}`, [x - 0.1, 21.1, z - 0.1], [x + 0.1, 23.8, z + 0.1], lib.flat('#8b8f9c'))
		kit.ball(head, `pearl_${side}_${i}`, [x, 20.5, z], [0.75, 0.8, 0.75], kit.surface((p) => p.face == 'up' || (p.j == 0 && p.face != 'down') ? '#ffffff' : kit.mix('#f3eef6', '#d8cfe0', (p.i + p.j) % 3 / 3), { noise: 0.02, rim: 0 }), { slices: 3, flat: 0.2 })
	}
})
kit.box(head, 'palate', [-2.0, 20.95, -14.2], [2.0, 21.25, -7.0], lib.flat('#4a2238'))

const jaw = kit.bone('jaw', [0, 21.2, -6.4], head)
lib.flatSeg(jaw, 'jaw', bone, [0, 20.3, -6.6], [0, 20.4, -14.2], [4.6, 1.4], [2.6, 1.0], { steps: 3, bevel: 0.3 })
kit.box(jaw, 'tongue', [-0.5, 20.95, -14.6], [0.5, 21.15, -9.0], lib.flat('#d0306f'))
for (let i = 0; i < 4; i++) kit.sides((s) => kit.box(jaw, `tooth_${s}_${i}`, [s * (1.5 - i * 0.25), 20.9, -12.8 + i * 1.4], [s * (1.1 - i * 0.25), 21.5, -12.4 + i * 1.4], teeth))
kit.locator('cero_origin', jaw, [0, 21.4, -15.5])
kit.bone('cero', [0, 21.4, -15.5], jaw)

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish()
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
