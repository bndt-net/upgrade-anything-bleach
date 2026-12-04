// The captain's haori, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\armor\blockbench\captains_haori.js [--pictures <folder>]
//
// A white coat worn open over the black kosode (which shows in the opening, with the white obi under it): two
// front boards that stand proud, skirts to the shin in three hinged lengths (front right, front left, back;
// each front takes half of its side, so the coat splits at the hip when the legs move), each length a step
// wider than the one above so the coat flares clear of a hakama, wide sleeves ending in a bell. Black lozenges
// run along the hem and round the sleeve ends; the division's mark stands in a rhombus on the back.
const path = require('node:path'), fs = require('node:fs')
const o = bb.parseArgs(args, { value: ['pictures'] })
const here = path.resolve('ModSource/tools/models/armor/blockbench')
if (!fs.existsSync(path.join(here, 'kit.js'))) bb.fail('Run this from the project folder (the one that holds ModSource).')
const kit = require(path.join(here, 'kit.js'))(bb)
const garb = require(path.join(here, 'garb.js'))(kit)
const pal = require(path.join(here, 'palettes.js'))
const { pick, px, mod, span, fold } = garb
const id = 'captains_haori'
const W = pal.WHITE, K = pal.BLACK, KB = pal.BLACK_BAND

// ---------------------------------------------------------------- sizes: a coat worn over everything (garb.js)
const HX = 4.63, HZ = 3.1, GROW = 0.05           // the torso box and how much it is inflated
const SX = HX + GROW, SZ = HZ + GROW             // where its sides and its front really are
const PROUD = 3.7, T = 0.25                      // the boards on the front and the back stand out to here, a gap behind them
const TOP = 24.5, WAIST = 12, OPEN = 1.5
// Below the waist: a fixed band round the hips, then three hinged lengths. The top length turns about a line at
// hip height just in front of (behind) the hips' own axis, so it stays on the leg it follows without sinking
// into it, and it starts under the band, so its top never turns up into the body.
const HIP = 10.25, AXIS = 0.5
const LENGTHS = [[HIP, 8.5], [8.5, 6.5], [6.5, 4]], HEM = 4
const BAND = [3.45, 4.9, 5.09]                   // the band: inner face in front and behind, inner and outer face at the sides
const FRONTS = [3.5, 3.6, 3.7]                   // inner face of each hinged length, front and back
// Sides: inner and outer face of each length. No two of these, the band's or a hakama leg's sides (4.75, 4.81,
// 5.15, 5.21) are within 0.05: a pitch keeps a side in its plane, so any two that agree would flicker in a stride.
const SIDES = [[4.86, 4.97], [5.03, 5.33], [5.39, 5.64]]
// The top length is kept thin and close: it is the one that turns up beside a hanging hand.
const BACKS = [4.915, 5.51, 5.7]                 // half width of each length of the back, in planes of its own

/** White cloth: a grey pressed fold every 3 units. */
const cloth = (t, y) => pick(W, 1 + 2 * fold(t + 0.5))
/** A row of black lozenges, 5 pixels wide and tall, one pixel apart, standing on height y0. */
const lozenge = (t, y, y0) => {
	const col = mod(px(t), 6), row = px(y) - px(y0)
	return row >= 0 && row < 5 && col < 5 && Math.abs(col - 2) + Math.abs(row - 2) <= 2
}

kit.start(id, 256, 128)
const body = garb.root('Body')
const torso = body                                 // the fixed parts sit on the body part itself

// ---------------------------------------------------------------- torso
kit.box(torso, 'torso', [-HX, WAIST, -HZ], [HX, TOP, HZ], (face, x, y, z) => {
	if (face == 'front') {
		if (Math.abs(x) >= OPEN) return pick(W, 3)
		// what the coat is worn over: the kosode's crossed collar, the obi, the top of the hakama
		if (y < 14) return pick(K, px(x) == 1 && y > 13 ? 0 : y > 13.5 ? 1 : 2)
		if (y < 15.5) return pick(W, y > 15 ? 1 : 2)
		const eL = 1.5 - (TOP - y) * 0.3, eR = -eL
		if (x >= eL) return pick(x < eL + 0.5 ? KB : K, x < eL + 0.5 ? 1 : 2)
		if (x > eR) return x >= eL - 0.5 || x <= eR + 0.5 ? pick(W, 1) : null
		return pick(x > eR - 0.5 ? KB : K, 2)
	}
	if (face == 'up') return pick(W, Math.abs(x) < 2 && Math.abs(z) < 2 ? 3 : 0)
	return pick(W, y < 13 ? 3 : 2)                                    // under the arms
}, ['front', 'back', 'right', 'left', 'up'], GROW)
const edge = (face, y) => pick(W, face == 'up' ? 0 : 2)
for (const s of [-1, 1]) {
	const d = garb.side(s)
	const [x0, x1] = span(s, OPEN, SX)
	kit.box(torso, 'front_' + d.outer, [x0, WAIST, -PROUD], [x1, TOP, -PROUD + T], (face, x, y, z) => {
		if (face != 'front') return edge(face, y)
		if (Math.abs(x) < OPEN + 0.5) return pick(W, 3)                 // the edge band of the opening
		if (Math.abs(x) < OPEN + 1) return pick(W, 0)
		return y > TOP - 0.5 ? pick(W, 0) : cloth(Math.abs(x), y)
	}, ['front', 'back', 'up', d.inner, d.outer])
}
kit.box(torso, 'back', [-SX, WAIST, PROUD - T], [SX, TOP, PROUD], (face, x, y, z) => {
	if (face != 'back') return edge(face, y)
	// the division's mark in a rhombus
	const dx = Math.abs(px(x) + 0.5), dy = Math.abs(px(y) - px(19.5))
	const r = dx + dy
	if (r >= 6 && r < 7.5) return pick(K, 2)
	if ((dx < 1 && dy <= 3) || (dy == 1 && dx < 3 && px(y) > px(19.5))) return pick(K, 2)
	return pick(W, y > TOP - 0.5 ? 0 : 1 + 2 * fold(x + 1.5))
}, ['back', 'front', 'up', 'right', 'left'])

// ---------------------------------------------------------------- the band round the hips
const band = (t, y, inside) => inside ? pick(W, 3) : y > WAIST - 0.5 ? pick(W, 0) : cloth(t, y)
for (const s of [-1, 1]) {
	const d = garb.side(s)
	const [x0, x1] = span(s, OPEN, BAND[2])
	kit.box(torso, 'hip_front_' + d.outer, [x0, HIP, -BAND[0] - T], [x1, WAIST, -BAND[0]],
		(face, x, y, z) => face == 'front' && Math.abs(x) < OPEN + 0.5 ? pick(W, 3) : band(Math.abs(x), y, face != 'front' && face != 'up'),
		['front', 'back', d.inner, d.outer, 'up'])
	const [s0, s1] = span(s, BAND[1], BAND[2])
	kit.box(torso, 'hip_' + d.outer, [s0, HIP, -BAND[0]], [s1, WAIST, BAND[0]],
		(face, x, y, z) => band(z, y, face != d.outer && face != 'up'), [d.outer, 'up'])
}
kit.box(torso, 'hip_back', [-BAND[2], HIP, BAND[0]], [BAND[2], WAIST, BAND[0] + T],
	(face, x, y, z) => band(x + 1, y, face != 'back' && face != 'up'), ['back', 'front', 'right', 'left', 'up'])

// ---------------------------------------------------------------- skirts
/** Cloth of a skirt: folds, a dark hem and the row of lozenges above it. t runs along the cloth. */
function skirt(t, y, inside) {
	if (inside) return pick(W, 3)
	if (y < HEM + 0.5) return pick(W, 3)
	if (lozenge(t, y, HEM + 0.5)) return pick(K, 2)
	return y < HEM + 3 ? pick(W, 1) : cloth(t, y)
}
/** The bones of one skirt: f = -1 in front, 1 behind. build(bone, top, bottom, k). */
function lengths(name, f, build) {
	let parent = body
	LENGTHS.forEach(([y1, y0], k) => {
		parent = kit.bone(name + (k ? '_s' + (k + 1) : ''), k ? [0, y1, f * FRONTS[k]] : [0, WAIST, f * AXIS], parent)
		build(parent, y1, y0, k)
	})
}
const lowest = LENGTHS.length - 1
// Each front carries the whole of its side: a front follows its own leg, so the side never meets that leg, and
// when the leg goes forward the side's rear end dips, away from the arm. The back is a flat board.
for (const s of [-1, 1]) {
	const d = garb.side(s)
	lengths(`${id}_front_${d.tag}`, -1, (bone, y1, y0, k) => {
		const f = FRONTS[k], [w0, w1] = SIDES[k]
		const [x0, x1] = span(s, OPEN + (k + 1) * 0.06, w1)
		kit.box(bone, 'front', [x0, y0, -f - T], [x1, y1, -f],
			(face, x, y, z) => face == 'front' && Math.abs(x) < OPEN + 0.56 && y >= HEM + 3 ? pick(W, 3) : skirt(Math.abs(x), y, face != 'front' && face != 'up'),
			['front', 'back', d.inner, d.outer, 'up'].concat(k == lowest ? ['down'] : []))
		const [s0, s1] = span(s, w0, w1)
		kit.box(bone, 'side', [s0, y0, -f], [s1, y1, k ? f : f - 0.06],          // the top one stops short of the back, which is narrower than it
			(face, x, y, z) => skirt(z, y, face != d.outer && face != 'up'), [d.outer, d.inner, 'back', 'up'].concat(k == lowest ? ['down'] : []))
	})
}
lengths(`${id}_back`, 1, (bone, y1, y0, k) => {
	const f = FRONTS[k], w = BACKS[k]
	kit.box(bone, 'back', [-w, y0, f], [w, y1, f + T],
		(face, x, y, z) => face == 'back' && px(x) == 0 && y >= HEM + 3 ? pick(W, 3) : skirt(x + 1, y, face != 'back' && face != 'up'),
		['back', 'front', 'right', 'left', 'up'].concat(k == lowest ? ['down'] : []))
})

// ---------------------------------------------------------------- sleeves
for (const s of [-1, 1]) {
	const d = garb.side(s)
	const sleeve = kit.bone(`${id}_sleeve_${d.tag}`, [s * 5, 22, 0], garb.root(d.Name + 'Arm'))
	const paint = (face, x, y, z) => {
		if (face == 'up') return pick(W, 0)
		if (face == d.inner) return pick(W, 3)
		if (y > 24.25) return pick(W, 0)
		return cloth(face == d.outer ? z : Math.abs(x), y)
	}
	const [u0, u1] = span(s, 3.5, 8.5)
	kit.box(sleeve, 'sleeve', [u0, 17.5, -2.75], [u1, 24.75, 2.75], paint, ['front', 'back', d.outer, d.inner, 'up'])
	const [b0, b1] = span(s, 3.4, 9)
	kit.box(sleeve, 'bell', [b0, 14, -3.25], [b1, 17.5, 3.25], (face, x, y, z) => {
		if (face == 'down') return Math.abs(z) < 2 && Math.abs(x - s * 6) < 2 ? pick(K, 4) : pick(K, 2)       // the black lining
		if (face == 'up' || face == d.inner) return paint(face, x, y, z)
		if (y < 14.5) return pick(W, 3)
		const t = face == d.outer ? z + 0.25 : Math.abs(x) - 0.25
		return lozenge(t, y, 14.5) ? pick(K, 2) : pick(W, 1)
	})
}
return await kit.finish(here, o.pictures && path.resolve(String(o.pictures)))
