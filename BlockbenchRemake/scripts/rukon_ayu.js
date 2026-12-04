// Rukongai Sweetfish (ayu), remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\rukon_ayu.js
//
// Design/HollowRoster.md, passive creatures: the small slim schooling food fish of Rukongai's streams.
// A slender torpedo of bevelled sections with a pointed snout and a slightly underslung mouth, a dark eye with a
// silver ring, a gill-cover line and the ayu's yellow spot just behind it; an olive back shading into silver flanks
// and a pale belly, a darker dorsal fin with a small adipose fin behind it, small yellow-edged pectoral, pelvic and
// anal fins, and a deeply forked tail fin.
// Bones and pivots are the current model's (no `head` bone on purpose), so its animations fit.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const lib = require(path.resolve('BlockbenchRemake/scripts/lib_wildlife.js'))(kit)

kit.start('rukon_ayu', { px: 4 })
const Y = 2.07

// ---------------------------------------------------------------------------------------------- materials
const BACK = '#4f5a34', OLIVE = '#8f9a6c', SILVER = '#cfd3cc', BELLY = '#eef0e6', SPOT = '#f2c332'
const skin = kit.surface((p) => {
	const h = (p.y - Y) / 1.15 + (kit.noise(p.x, p.y, p.z, 1.2, 8) - 0.5) * 0.25        // -1 belly .. 1 back
	let c = h > 0.62 ? BACK : h > 0.3 ? kit.mix(OLIVE, BACK, (h - 0.3) / 0.32) : h > -0.35 ? kit.mix(SILVER, OLIVE, Math.max(0, (h + 0.05) / 0.35)) : BELLY
	const side = p.face == 'left' || p.face == 'right'
	// the yellow spot behind the gill cover, and the gill line in front of it
	if (side && Math.hypot((p.z + 1.6) / 0.42, (p.y - Y - 0.25) / 0.3) < 1) c = SPOT
	if (side && p.z > -2.3 && p.z < -2.1 && Math.abs(p.y - Y) < 0.8) c = kit.scale(c, 0.72)
	// a fine scale shimmer on the flanks
	if (side && h < 0.4 && h > -0.4 && ((p.z * 3 + p.y * 2) % 1 + 1) % 1 < 0.2) c = kit.mix(c, '#ffffff', 0.35)
	return c
}, { noise: 0.03, rim: 0.05 })
// yellow(p): true where the fin's free edge is, painted yellowish
const fin = (yellow, dark) => kit.surface((p) => {
	if (yellow && yellow(p)) return kit.mix('#d9b84e', '#efd77a', kit.noise(p.x, p.y, p.z, 0.5, 6))
	return dark ? kit.mix('#4c5532', '#6b7448', kit.noise(p.x, p.y, p.z, 0.6, 2)) : kit.mix('#c9cbbd', '#e7e2c8', kit.noise(p.x, p.y, p.z, 0.6, 2))
}, { noise: 0.03, rim: 0 })
const eye = (s) => kit.surface((p) => {
	if (p.face != (s > 0 ? 'left' : 'right')) return '#a9ad9c'
	const r = Math.hypot(p.y - 2.34, p.z + 3.1)
	return r < 0.11 ? '#0c0c0e' : r < 0.2 ? '#e6e8df' : '#7c8166'
}, { noise: 0, rim: 0 })
const mouth = kit.surface('#3f3a2c', { noise: 0, rim: 0 })

// ---------------------------------------------------------------------------------------------- body
const root = kit.bone('root', [0, 0, 0])
const body = kit.bone('body', [0, 2.05, -1.4], root)
lib.body(body, 'head', [
	[-3.75, -3.35, 0.28, 0.3, 1.96],
	[-3.35, -2.75, 0.52, 0.62, 2.0],
	[-2.75, -2.0, 0.72, 0.9, 2.04],
	[-2.0, -1.2, 0.83, 1.08, 2.06],
	[-1.2, -0.4, 0.86, 1.14, 2.07],
], skin)
kit.box(body, 'mouth', [-0.22, 1.66, -3.82], [0.22, 1.8, -3.5], mouth)
kit.sides((s) => kit.box(body, `eye_${s}`, [s * 0.42, 2.14, -3.3], [s * 0.64, 2.54, -2.9], eye(s), { px: 10, hide: [s > 0 ? 'right' : 'left'] }))

const rear = kit.bone('body_rear', [0, 2.05, -0.4], body)
lib.body(rear, 'rear', [
	[-0.4, 0.6, 0.8, 1.08, 2.07],
	[0.6, 1.4, 0.62, 0.88, 2.07],
	[1.4, 2.0, 0.44, 0.66, 2.07],
], skin)
const t1 = kit.bone('tail_1', [0, 2.05, 2], rear)
lib.body(t1, 'stalk', [[2.0, 2.4, 0.32, 0.5, 2.07], [2.4, 2.85, 0.24, 0.4, 2.07]], skin)
const t2 = kit.bone('tail_2', [0, 2.05, 2.75], t1)
// a deeply forked tail: two pointed lobes, laid out in strips from top to bottom
const forkFront = (dy) => 2.72 + 1.0 * Math.pow(Math.abs(dy) / 1.75, 1.6)
const forkBack = (dy) => { const a = Math.abs(dy) / 1.75; return 3.0 + 1.55 * Math.pow(a, 0.7) - (a > 0.9 ? (a - 0.9) * 8 : 0) }
lib.sheet(t2, 'caudal', fin((p) => p.z > forkBack(p.y - 2.07) - 0.45, false), {
	along: 'y', across: 'z', t0: 0.3, t1: 3.85, step: 0.25, at: 0, thick: 0.12,
	span: (y) => { const dy = y - 2.07, f = forkFront(dy), b = forkBack(dy); return b - f > 0.1 ? [f, b] : null },
})

// ---------------------------------------------------------------------------------------------- fins
const dorsal = kit.bone('fin_dorsal', [0, 3.3, -0.8], rear)
const dTop = lib.curve([[-1.5, 3.3], [-1.25, 4.05], [-0.85, 4.1], [-0.3, 3.7], [0.1, 3.25]])
const dBottom = lib.curve([[-1.5, 3.0], [-0.4, 3.0], [0.1, 2.95]])
lib.sheet(dorsal, 'dorsal', fin(false, true), {
	along: 'z', across: 'y', t0: -1.5, t1: 0.1, step: 0.25, at: 0, thick: 0.12,
	span: (z) => [dBottom(z), dTop(z)],
})
lib.sheet(rear, 'adipose', fin(false, true), {
	along: 'z', across: 'y', t0: 1.15, t1: 1.85, step: 0.25, at: 0, thick: 0.12,
	span: (z) => [2.55, lib.curve([[1.15, 3.05], [1.45, 3.3], [1.85, 3.0]])(z)],
})
lib.sheet(rear, 'anal', fin((p) => p.y < 0.75, false), {
	along: 'z', across: 'y', t0: 0.55, t1: 1.6, step: 0.25, at: 0, thick: 0.12,
	span: (z) => [lib.curve([[0.55, 0.55], [0.9, 0.42], [1.6, 0.85]])(z), lib.curve([[0.55, 1.3], [1.6, 1.55]])(z)],
})
kit.sides((s, side) => {
	const pec = kit.bone(`fin_${side}`, [s * 0.72, 1.35, -2.15], body, [0, -s * 8, s * 18])
	const pf = lib.curve([[0, -2.3], [1.0, -2.0]]), pb = lib.curve([[0, -1.85], [0.6, -1.25], [1.0, -1.55]])
	lib.sheet(pec, 'pectoral', fin((p) => Math.abs(p.x) > 1.4, false), {
		along: 'x', across: 'z', t0: s * 0.42, t1: s * 1.72, step: 0.25, at: 1.35, thick: 0.1,
		span: (x) => { const u = Math.abs(x) - 0.72; return [pf(u), pb(u)] },
	})
	const pel = kit.bone(`fin_pelvic_${side}`, [s * 0.45, 0.85, 0], rear, [0, 0, s * 25])
	lib.sheet(pel, 'pelvic', fin((p) => Math.abs(p.x) > 0.9, false), {
		along: 'x', across: 'z', t0: s * 0.35, t1: s * 1.15, step: 0.25, at: 0.95, thick: 0.1,
		span: (x) => { const u = Math.abs(x) - 0.45; return [-0.1 + u * 0.3, 0.5 + u * 0.2 - u * u * 0.6] },
	})
})

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish({ poses: [['move.swim', 0.15], ['misc.flop', 0.2]] })
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
