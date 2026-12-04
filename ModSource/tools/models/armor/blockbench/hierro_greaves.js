// The Hierro greaves, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\armor\blockbench\hierro_greaves.js [--pictures <folder>]
//
// White uniform trousers with black straps, bone plates over the thigh and the shin (gold rivets), a stepped knee
// cop with a spur, a black sash with a bone buckle, and a bone tasset on each side that hangs below the hand and
// turns with its leg. The waist is the hip part of garb.js's layers (4.4 x 2.4); the sash lies over a top (4.7 x 2.9).
const path = require('node:path'), fs = require('node:fs')
const o = bb.parseArgs(args, { value: ['pictures'] })
const here = path.resolve('ModSource/tools/models/armor/blockbench')
if (!fs.existsSync(path.join(here, 'kit.js'))) bb.fail('Run this from the project folder (the one that holds ModSource).')
const kit = require(path.join(here, 'kit.js'))(bb)
const garb = require(path.join(here, 'garb.js'))(kit)
const pal = require(path.join(here, 'palettes.js'))
const { pick, px, span, side, fold } = garb
const B = pal.BONE, W = pal.WHITE, K = pal.BLACK, V = pal.VOID, G = pal.GOLD

const BELT = [11.75, 14.25], TROUSERS = [3.5, 11.85]
const STRAPS = [8.25, 5.25]                         // black straps round the leg, behind the plates

kit.start('hierro_greaves', 128, 128)
const body = garb.root('Body')
const plate = (y, top, bottom, base = 2) => pick(B, y > top - 0.5 ? 0 : y < bottom + 0.5 ? base + 2 : base)

// ---------------------------------------------------------------- the waist: hips under the top, the sash over it
const belt = kit.bone('hierro_belt', [0, 24, 0], body)
kit.box(belt, 'hips', [-4.4, 11.25, -2.4], [4.4, 14.5, 2.4], (face, x, y, z) => {
	if (face == 'down') return pick(W, 4)
	return pick(W, y < 11.75 ? 3 : 2)
}, ['front', 'back', 'right', 'left', 'down'])
kit.box(belt, 'sash', [-4.65, BELT[0], -2.85], [4.65, BELT[1], 2.85], (face, x, y, z) => {
	if (face == 'up') return pick(K, 1)
	if (face == 'down') return pick(K, 4)
	if (y > BELT[1] - 0.5) return pick(K, 1)
	if (y < BELT[0] + 0.5) return pick(K, 4)
	return pick(K, px(y) == px(13) ? 3 : 2)
}, null, 0.05)
// the buckle: a bone plate with a hole, like a little mask
kit.box(belt, 'buckle', [-1.25, 12, -3.3], [1.25, 14, -2.9], (face, x, y, z) => {
	if (face == 'front' && Math.abs(x) < 0.5 && Math.abs(y - 13) < 0.5) return pick(V, 3)
	if (face == 'up') return pick(B, 0)
	if (face == 'down') return pick(B, 4)
	return plate(y, 14, 12, 1)
}, ['front', 'right', 'left', 'up', 'down'])

// ---------------------------------------------------------------- tassets, hinged on the body beside each thigh
for (const s of [-1, 1]) {
	const d = side(s)
	const tasset = kit.bone(`hierro_tasset_${d.tag}`, [s * 5, 11.5, 0], body)
	const [t0, t1] = span(s, 4.85, 5.35), [u0, u1] = span(s, 5.0, 5.6)
	kit.box(tasset, 'tasset', [t0, 8.75, -2.5], [t1, 11.5, 2.5], (face, x, y, z) => {
		if (face == 'up') return pick(B, 0)
		if (face == d.outer && Math.abs(z) > 1.5 && Math.abs(z) < 2 && px(y) == px(10.75)) return pick(G, 1)
		if (face == d.inner) return pick(B, 4)
		return plate(y, 11.5, 8.75, 1)
	}, ['front', 'back', d.outer, d.inner, 'up', 'down'])
	kit.box(tasset, 'tasset_low', [u0, 6.75, -2.25], [u1, 9.0, 2.25], (face, x, y, z) => {
		if (face == 'down') return pick(K, 3)
		if (y < 7.25) return pick(K, 2)                                                // the black lower edge
		if (face == d.inner) return pick(B, 4)
		return plate(y, 9.0, 7.25, 2)
	}, ['front', 'back', d.outer, d.inner, 'up', 'down'])
}

// ---------------------------------------------------------------- legs
for (const s of [-1, 1]) {
	const d = side(s)
	const leg = kit.bone(`hierro_greave_${d.tag}`, [s * 2, 12, 0], garb.root(d.Name + 'Leg'))
	// the trousers: their outer side is 4.625 out on both legs in game (legs stand 0.1 nearer the middle), between
	// a top's torso (4.55) and a sash (4.7), which it meets when the body tips forward to sneak
	const [p0, p1] = span(s, -0.3, 4.725 - d.lift)
	kit.box(leg, 'trousers', [p0, TROUSERS[0], -2.6], [p1, TROUSERS[1], 2.6], (face, x, y, z) => {
		if (face == 'up') return pick(W, 3)
		if (face == 'down') return pick(W, 4)
		if (STRAPS.some((v) => px(y) == px(v))) return pick(K, 2)
		if (face == d.inner) return pick(W, 3)
		if (face == d.outer && px(z) == 0) return pick(W, 3)
		return pick(W, 1 + fold(face == 'front' || face == 'back' ? x - s * 2 + 0.5 : z + 0.5, 6, 3))
	}, null, d.lift)
	// the thigh plate
	const [a0, a1] = span(s, 0.25, 3.75)
	kit.box(leg, 'thigh', [a0, 8.5, -2.9], [a1, 11.25, -2.65], (face, x, y, z) => {
		if (face == 'front' && Math.abs(x - s * 2) > 1.0 && Math.abs(x - s * 2) < 1.5 && px(y) == px(10.5)) return pick(G, 1)
		return face == 'up' ? pick(B, 0) : face == 'down' ? pick(B, 4) : plate(y, 11.25, 8.5, 2)
	}, ['front', 'right', 'left', 'up', 'down'], d.lift)
	// the knee cop: a plate, a raised boss on it and a spur from the boss, each a step further forward
	const [k0, k1] = span(s, 0.5, 3.5), [b0, b1] = span(s, 1.25, 2.75), [c0, c1] = span(s, 1.75, 2.25)
	kit.box(leg, 'knee', [k0, 6.0, -3.15], [k1, 8.25, -2.65], (face, x, y, z) =>
		face == 'up' ? pick(B, 0) : face == 'down' ? pick(B, 4) : plate(y, 8.25, 6.0, 2), ['front', 'right', 'left', 'up', 'down'], d.lift)
	kit.box(leg, 'knee_boss', [b0, 6.5, -3.4], [b1, 7.75, -3.15], (face, x, y, z) =>
		pick(B, face == 'up' ? 0 : face == 'down' ? 4 : 1), ['front', 'right', 'left', 'up', 'down'], d.lift)
	kit.box(leg, 'knee_spur', [c0, 6.75, -4.0], [c1, 7.25, -3.4], (face, x, y, z) =>
		pick(B, face == 'up' ? 0 : face == 'down' ? 4 : 2), ['front', 'right', 'left', 'up', 'down'], d.lift)
	// the shin plate, with a rivet at each upper corner and a black edge at the foot
	kit.box(leg, 'shin', [a0, 4.5, -2.9], [a1, 5.75, -2.65], (face, x, y, z) => {
		if (face == 'front' && Math.abs(Math.abs(x - s * 2) - 1.25) < 0.25 && px(y) == px(5.25)) return pick(G, 1)
		if (face == 'down') return pick(K, 3)
		if (y < 5) return pick(K, 2)
		return face == 'up' ? pick(B, 0) : plate(y, 5.75, 5, 2)
	}, ['front', 'right', 'left', 'up', 'down'], d.lift)
}
return await kit.finish(here, o.pictures && path.resolve(String(o.pictures)))
