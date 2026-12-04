// Spirit Koi, remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\spirit_koi.js
//
// Design/HollowRoster.md, passive creatures: a fat pond koi of Soul Society's gardens.
// A deep, round body built of bevelled sections (thickest just behind the gills), a blunt snout with fleshy lips
// and two pairs of barbels, gold-ringed eyes that stand out of the head, a gill-cover line; a long dorsal fin with
// a high front, broad paddle pectoral fins, small pelvic and anal fins, a slim tail stalk and a broad, forked tail
// fin with rays. Painted kohaku: pearl white with a fine scale net and big red patches on the head and back.
// Only the red-and-white texture is made here; the mod's `gold` and `kuchiki` variants are not.
// Bones and pivots are the current model's (no `head` bone on purpose), so its animations fit.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const lib = require(path.resolve('BlockbenchRemake/scripts/lib_wildlife.js'))(kit)

kit.start('spirit_koi', { px: 4 })
const Y = 3.2

// ---------------------------------------------------------------------------------------------- materials
const WHITE = '#f3efe6', BELLY = '#fbf8f0', RED = '#d4401e', DEEP = '#b22b17'
const scaleNet = (p) => {
	const a = ((p.z * 1.5 + p.y * 0.9) % 1 + 1) % 1, b = ((p.z * 1.5 - p.y * 0.9) % 1 + 1) % 1
	return a < 0.16 || b < 0.16 ? 0.9 : 1
}
const redAt = (p) => {
	// kohaku: a cap on the head and two big patches over the back, never on the belly
	const n = kit.noise(p.x * 0.5, p.y * 0.7, p.z, 1.6, 17)
	const top = p.y - Y
	if (p.z < -5.75 || p.z > 3.3) return false
	if (p.z < -4.1) return top > 0.1 + (n - 0.5) * 1.0 && Math.abs(p.x) < 1.7
	// irregular patches whose lower edge wanders down the flanks; a white saddle between head and back
	const saddle = Math.exp(-Math.pow((p.z + 3.6) / 0.6, 2)) * 2.4
	return top > -0.1 + (0.5 - n) * 3.2 + saddle + Math.max(0, p.z - 1.5) * 0.8
}
const hide_paint = kit.surface((p) => {
	let c = p.y < Y - 1.2 ? BELLY : WHITE
	if (redAt(p)) c = kit.noise(p.x, p.y, p.z, 1.5, 3) > 0.6 ? DEEP : RED
	// gill cover line
	if (p.z > -4.05 && p.z < -3.8 && p.y < Y + 1.4 && p.y > Y - 1.6 && (p.face == 'left' || p.face == 'right')) c = kit.scale(c, 0.8)
	// a faint pearl sheen along the back
	if (p.y > Y + 2.0) c = kit.mix(c, '#ffffff', 0.08)
	return kit.scale(c, p.z > -4 ? scaleNet(p) : 1)
}, { noise: 0.03, rim: 0.06, shade: (p) => p.y < Y - 1.5 ? 0.92 : 1 })
const lips = kit.surface('#e9a28c', { noise: 0.03, rim: 0 })
const barbel = kit.surface('#efc6b2', { noise: 0, rim: 0 })
const mouth = kit.surface('#3d1d18', { noise: 0, rim: 0 })
const eye = (s) => kit.surface((p) => {
	if (p.face != (s > 0 ? 'left' : 'right')) return '#d7a22f'
	const r = Math.hypot(p.y - 3.65, p.z + 4.6)
	return r < 0.17 ? '#111014' : r < 0.32 ? { c: '#f0c040', glow: false } : '#a77420'
}, { noise: 0, rim: 0 })
// fins: white, faintly see-through looking, with rays fanning from where the fin is fixed
const fin = (origin, rays, tint) => kit.surface((p) => {
	const ang = Math.atan2(p.y - origin[1], (p.z - origin[2]) + (Math.abs(p.x) - origin[0]))
	const ray = Math.abs(((ang * rays) % 1 + 1) % 1 - 0.5) > 0.36
	let c = ray ? '#dcd6ca' : '#f6f3ec'
	if (tint && tint(p)) c = kit.mix(c, RED, 0.75)
	return c
}, { noise: 0.03, rim: 0 })

// ---------------------------------------------------------------------------------------------- body
const root = kit.bone('root', [0, 0, 0])
const body = kit.bone('body', [0, Y, -2], root)
lib.body(body, 'head', [
	[-6.35, -5.85, 0.95, 0.95, 2.95],
	[-5.85, -5.0, 1.5, 1.55, 3.02],
	[-5.0, -4.0, 1.95, 2.05, 3.12],
	[-4.0, -2.8, 2.25, 2.42, 3.2],
	[-2.8, -1.4, 2.4, 2.58, 3.24],
	[-1.4, -0.2, 2.38, 2.55, 3.24],
], hide_paint)
// lips, mouth and barbels
kit.round(body, 'lips', [-0.65, 2.2, -6.75], [0.65, 2.95, -6.2], lips, { bevel: [0.2, 0.15, 0] , axes: 'xy' })
kit.box(body, 'mouth', [-0.4, 2.42, -6.82], [0.4, 2.72, -6.7], mouth, { hide: ['back'] })
kit.sides((s) => {
	kit.arc(body, `barbel_long_${s}`, barbel, { at: [s * 0.6, 2.35, -6.35], plane: 'yz', angle: -155, bend: -18, count: 3, len: 0.42, size: [0.14, 0.14], size_end: [0.08, 0.08], overlap: 0 })
	kit.arc(body, `barbel_short_${s}`, barbel, { at: [s * 0.35, 2.6, -6.6], plane: 'yz', angle: -165, bend: -10, count: 2, len: 0.32, size: [0.1, 0.1], overlap: 0 })
	kit.box(body, `eye_${s}`, [s * 1.7, 3.3, -4.95], [s * 2.08, 4.0, -4.25], eye(s), { hide: [s > 0 ? 'right' : 'left'] })
})

const rear = kit.bone('body_rear', [0, Y, -0.2], body)
lib.body(rear, 'rear', [
	[-0.2, 1.0, 2.12, 2.28, 3.22],
	[1.0, 2.0, 1.7, 1.86, 3.22],
	[2.0, 2.9, 1.2, 1.36, 3.24],
], hide_paint)
const t1 = kit.bone('tail_1', [0, Y, 2.9], rear)
lib.body(t1, 'stalk', [[2.9, 3.5, 0.82, 0.98, 3.26], [3.5, 4.0, 0.58, 0.78, 3.28]], hide_paint)
const t2 = kit.bone('tail_2', [0, Y, 4], t1)
lib.body(t2, 'stalk2', [[4.0, 4.6, 0.42, 0.62, 3.3], [4.6, 5.1, 0.3, 0.5, 3.3]], hide_paint)
const t3 = kit.bone('tail_3', [0, Y, 5], t2)
// the tail fin: two broad lobes and a fork, laid out in strips from top to bottom
const forkBack = (dy) => { const a = Math.abs(dy) / 2.9; return 6.1 + 1.6 * Math.pow(a, 0.75) - (a > 0.93 ? (a - 0.93) * 9 : 0) }
const forkFront = (dy) => 4.95 + 1.3 * Math.pow(Math.abs(dy) / 2.9, 1.8)
lib.sheet(t3, 'caudal', fin([0, 3.3, 4.6], 6, (p) => p.y > 4.8 && p.z > 6.4), {
	along: 'y', across: 'z', t0: 0.35, t1: 6.25, step: 0.25, at: 0, thick: 0.16,
	span: (y) => { const dy = y - 3.3; const f = forkFront(dy), b = forkBack(dy); return b - f > 0.1 ? [f, b] : null },
})

// ---------------------------------------------------------------------------------------------- fins
const dorsal = kit.bone('fin_dorsal', [0, 5.4, -1.6], rear)
const dTop = lib.curve([[-2.7, 5.6], [-2.2, 7.0], [-1.3, 7.15], [0.4, 6.75], [1.6, 6.05], [2.4, 5.2]])
const dBottom = lib.curve([[-2.7, 5.5], [-1.4, 5.5], [-0.2, 5.4], [1.0, 5.1], [2.0, 4.7], [2.4, 4.5]])
lib.sheet(dorsal, 'dorsal', fin([0, 5.4, -3.0], 5), {
	along: 'z', across: 'y', t0: -2.7, t1: 2.4, step: 0.25, at: 0, thick: 0.18,
	span: (z) => [dBottom(z) - 0.25, dTop(z)],
})
const anal = lib.curve([[1.3, 1.4], [1.7, 0.55], [2.4, 0.7], [2.9, 1.55]])
lib.sheet(rear, 'anal', fin([0, 1.5, 1.3], 4), {
	along: 'z', across: 'y', t0: 1.3, t1: 2.9, step: 0.25, at: 0, thick: 0.14,
	span: (z) => [anal(z), lib.curve([[1.3, 1.45], [2.0, 1.6], [2.9, 2.1]])(z)],
})
kit.sides((s, side) => {
	const pec = kit.bone(`fin_${side}`, [s * 1.75, 1.55, -3.3], body, [0, -s * 6, s * 32])
	const pf = lib.curve([[0, -3.6], [1.2, -3.55], [2.1, -3.1], [2.6, -2.4]])
	const pb = lib.curve([[0, -2.75], [0.9, -1.75], [1.9, -1.3], [2.6, -2.1]])
	lib.sheet(pec, 'pectoral', fin([1.75, 1.55, -3.3], 5), {
		along: 'x', across: 'z', t0: s * 1.55, t1: s * 4.35, step: 0.25, at: 1.55, thick: 0.14,
		span: (x) => { const u = Math.abs(x) - 1.75; return [pf(u), pb(u)] },
	})
	const pel = kit.bone(`fin_pelvic_${side}`, [s * 1.1, 1.2, 0.3], rear, [0, 0, s * 30])
	const vf = lib.curve([[0, 0.15], [1.2, 0.55]]), vb = lib.curve([[0, 1.0], [0.7, 1.45], [1.2, 0.95]])
	lib.sheet(pel, 'pelvic', fin([1.1, 1.2, 0.2], 4), {
		along: 'x', across: 'z', t0: s * 0.95, t1: s * 2.3, step: 0.25, at: 1.2, thick: 0.12,
		span: (x) => { const u = Math.abs(x) - 1.1; return [vf(u), vb(u)] },
	})
})

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish({ poses: [['move.swim', 0.3], ['misc.flop', 0.3]] })
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
