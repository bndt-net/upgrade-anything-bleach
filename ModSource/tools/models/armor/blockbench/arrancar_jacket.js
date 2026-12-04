// The Arrancar jacket, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\armor\blockbench\arrancar_jacket.js [--pictures <folder>]
//
// A white coat closed down the front on a black edge line, a black-edged yoke round the shoulders that opens at
// the throat, the black sash wound over it with its bow on the wearer's left hip, close sleeves ending in a wide
// black-edged cuff. Below the sash a band round the hips, a short flap over each thigh (each follows its own leg) and
// two swallow tails down the back in two hinged lengths. Square-cut boxes, 2 texture pixels a unit, flat tones.
const path = require('node:path'), fs = require('node:fs')
const o = bb.parseArgs(args, { value: ['pictures'] })
const here = path.resolve('ModSource/tools/models/armor/blockbench')
if (!fs.existsSync(path.join(here, 'kit.js'))) bb.fail('Run this from the project folder (the one that holds ModSource).')
const kit = require(path.join(here, 'kit.js'))(bb)
const garb = require(path.join(here, 'garb.js'))(kit)
const pal = require(path.join(here, 'palettes.js'))
const { pick, px, span, fold } = garb
const id = 'arrancar'
const W = pal.WHITE, K = pal.BLACK, KB = pal.BLACK_BAND

// ---------------------------------------------------------------- sizes: a coat worn over everything (garb.js)
const HX = 4.63, HZ = 3.1, GROW = 0.05           // the torso box and how much it is inflated
const SX = HX + GROW
const TOP = 24.5, WAIST = 12
const SASH = [13, 15], YOKE = 21.75
// Below the waist, as on the captain's haori: a fixed band, then lengths that turn about a line at hip height
// just in front of (behind) the hips' own axis. Every side face has a plane of its own.
const HIP = 10.25, AXIS = 0.5, T = 0.25
const BAND = [3.45, 4.9, 5.09]                   // the band: inner face in front and behind, inner and outer face at the sides
const FLAP = [8.25, 3.5, 4.97]                   // a front flap: bottom, inner face, how far out it reaches
const TAILS = [[HIP, 7.25, 3.5, 0.25, 4.915], [7.25, 4.25, 3.6, 1, 4.25]]     // top, bottom, inner face, from x, to x

/** White cloth: a grey pressed fold every 3 units. */
const cloth = (t, y) => pick(W, 1 + 2 * fold(t + 0.5))
/** The sash where it crosses a face. */
const sash = (y) => y >= SASH[0] && y < SASH[1] ? pick(K, y >= SASH[1] - 0.5 ? 1 : y < SASH[0] + 0.5 ? 3 : 2) : null

kit.start('arrancar_jacket', 256, 128)
const body = garb.root('Body')

// ---------------------------------------------------------------- torso
kit.box(body, 'torso', [-HX, WAIST, -HZ], [HX, TOP, HZ], (face, x, y, z) => {
	if (face == 'up') return pick(W, Math.abs(x) < 2 && Math.abs(z) < 2 ? 3 : 0)
	const s = sash(y)
	if (s) return s
	if (face == 'front') {
		if (px(x) == 0) return pick(K, 2)                               // the edge the coat closes on
		if (px(x) == 1) return pick(W, 0)
		return cloth(Math.abs(x), y)
	}
	if (face == 'back') return px(x) == 0 || px(x) == -1 ? pick(W, 3) : cloth(x + 1.5, y)
	return pick(W, y < 13 ? 3 : 2)                                      // under the arms
}, ['front', 'back', 'right', 'left', 'up'], GROW)

// the yoke: it stands proud of the coat, black along its lower edge, and opens at the throat
const yoke = (t, y, open) => y < YOKE + 0.5 ? pick(K, 2) : open ? pick(K, 1) : pick(W, y > TOP - 0.5 ? 0 : 1)
for (const s of [-1, 1]) {
	const d = garb.side(s)
	const [x0, x1] = span(s, 0.75, SX)
	kit.box(body, 'yoke_front_' + d.tag, [x0, YOKE, -HZ - GROW - T], [x1, TOP, -HZ - GROW], (face, x, y, z) => {
		if (face != 'front') return pick(face == 'down' ? K : W, 2)
		return yoke(x, y, Math.abs(x) < 0.75 + (y - YOKE) * 0.45 + 0.5)     // the black edge of the opening, widening upward
	}, ['front', d.inner, d.outer, 'down'])
}
kit.box(body, 'yoke_back', [-SX, YOKE, HZ + GROW], [SX, TOP, HZ + GROW + T],
	(face, x, y, z) => face == 'back' ? yoke(x, y, false) : pick(face == 'down' ? K : W, 2), ['back', 'right', 'left', 'down'])

// the sash's bow on the wearer's left hip, and its two ends
kit.box(body, 'bow', [2.75, 12.75, -HZ - GROW - 0.45], [4.25, 15.25, -HZ - GROW], (face, x, y, z) => {
	if (face == 'front') return Math.abs(y - 14) < 0.25 && Math.abs(x - 3.5) < 0.25 ? pick(KB, 3) : pick(KB, y > 14.75 ? 0 : 1)
	return pick(KB, face == 'up' ? 0 : face == 'down' ? 4 : 2)
}, ['front', 'right', 'left', 'up', 'down'])
kit.box(body, 'bow_ends', [3, 10.75, -HZ - GROW - 0.3], [4, 12.75, -HZ - GROW],
	(face, x, y, z) => pick(KB, face == 'front' ? (px(x) == 7 ? 3 : y < 11.25 ? 2 : 1) : 3), ['front', 'right', 'left', 'down'])

// ---------------------------------------------------------------- the band round the hips
const hem = (t, y, inside) => inside ? pick(W, 3) : y > WAIST - 0.5 ? pick(W, 0) : cloth(t, y)
kit.box(body, 'hip_front', [-BAND[2], HIP, -BAND[0] - T], [BAND[2], WAIST, -BAND[0]],
	(face, x, y, z) => face == 'front' && px(x) == 0 ? pick(K, 2) : hem(Math.abs(x), y, face != 'front' && face != 'up'),
	['front', 'back', 'right', 'left', 'up'])
for (const s of [-1, 1]) {
	const d = garb.side(s)
	const [s0, s1] = span(s, BAND[1], BAND[2])
	kit.box(body, 'hip_' + d.outer, [s0, HIP, -BAND[0]], [s1, WAIST, BAND[0]], (face, x, y, z) => {
		if (face == 'down') return pick(K, 2)
		if (face == d.outer && y < HIP + 0.5) return pick(K, 2)            // the band ends here: a black edge
		return hem(z, y, face != d.outer && face != 'up')
	}, [d.outer, 'up', 'down'])
}
kit.box(body, 'hip_back', [-BAND[2], HIP, BAND[0]], [BAND[2], WAIST, BAND[0] + T],
	(face, x, y, z) => hem(x + 1.5, y, face != 'back' && face != 'up'), ['back', 'front', 'right', 'left', 'up'])

// ---------------------------------------------------------------- the flaps and the tails
/** Hanging cloth with a black edge along its bottom (low) and along the given sides. */
const edged = (t, y, low, black) => black || y < low + 0.5 ? pick(K, 2) : cloth(t, y)
for (const s of [-1, 1]) {
	const d = garb.side(s)
	const flap = kit.bone(`${id}_front_${d.tag}`, [0, WAIST, -AXIS], body)
	const [x0, x1] = span(s, 0.06, FLAP[2])
	kit.box(flap, 'flap', [x0, FLAP[0], -FLAP[1] - T], [x1, HIP, -FLAP[1]], (face, x, y, z) => {
		if (face != 'front') return pick(face == 'down' ? K : W, face == 'down' ? 2 : 3)
		return edged(Math.abs(x), y, FLAP[0], s > 0 ? px(x) == 0 : Math.abs(x) > FLAP[2] - 0.5 && false)
	}, ['front', 'back', d.inner, d.outer, 'up', 'down'])
}
let tail = body
TAILS.forEach(([y1, y0, f, a, b], k) => {
	tail = kit.bone(`${id}_coat_tails` + (k ? '_s' + (k + 1) : ''), k ? [0, y1, f] : [0, WAIST, AXIS], tail)
	for (const s of [-1, 1]) {
		const d = garb.side(s)
		const [x0, x1] = span(s, a, b)
		kit.box(tail, 'tail_' + d.tag, [x0, y0, f], [x1, y1, f + T], (face, x, y, z) => {
			if (face != 'back') return pick(face == 'down' ? K : W, face == 'down' ? 2 : 3)
			const low = k == TAILS.length - 1 ? y0 : -99
			return edged(Math.abs(x) + 1, y, low, Math.abs(x) < a + 0.5 || Math.abs(x) >= b - 0.5)       // black down both edges
		}, ['back', 'front', 'right', 'left', 'up', 'down'])
	}
})

// ---------------------------------------------------------------- sleeves
for (const s of [-1, 1]) {
	const d = garb.side(s)
	const sleeve = kit.bone(`${id}_sleeve_${d.tag}`, [s * 5, 22, 0], garb.root(d.Name + 'Arm'))
	const [u0, u1] = span(s, 3.65, 8.35)
	kit.box(sleeve, 'sleeve', [u0, 14.75, -2.35], [u1, 24.4, 2.35], (face, x, y, z) => {
		if (face == 'up') return pick(W, 0)
		if (face == d.inner) return pick(W, 3)
		if (y > 23.9) return pick(W, 0)
		if (y > 21.75 && y < 22.25) return pick(K, 2)                      // the yoke's edge carried over the shoulder
		return cloth(face == d.outer ? z + 0.5 : Math.abs(x), y)
	}, ['front', 'back', d.outer, d.inner, 'up'])
	const [c0, c1] = span(s, 3.45, 8.6)
	kit.box(sleeve, 'cuff', [c0, 12.5, -2.6], [c1, 15, 2.6], (face, x, y, z) => {
		if (face == 'down') return Math.abs(z) < 2 && Math.abs(x - s * 6) < 2 ? null : pick(K, 4)       // the hand comes out here
		if (face == 'up') return pick(W, 0)
		if (y > 14.5 || y < 13) return pick(K, 2)                          // black along both edges of the cuff
		return pick(W, face == d.inner ? 3 : 1)
	})
}
return await kit.finish(here, o.pictures && path.resolve(String(o.pictures)))
