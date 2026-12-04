// The Menos cloak, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\armor\blockbench\menos_cloak.js [--pictures <folder>]
//
// The black shroud of a Menos Grande: a ragged black wrap over the torso and the arms, a mantle round the
// shoulders hung with a row of white bone teeth, as round a Gillian's neck, and a long cape down the back in
// three hinged lengths, its hem torn. The torn edges are cut out of the cloth pixel by pixel (see-through), by a
// fixed pattern. Square-cut boxes, 2 texture pixels a unit, flat tones.
const path = require('node:path'), fs = require('node:fs')
const o = bb.parseArgs(args, { value: ['pictures'] })
const here = path.resolve('ModSource/tools/models/armor/blockbench')
if (!fs.existsSync(path.join(here, 'kit.js'))) bb.fail('Run this from the project folder (the one that holds ModSource).')
const kit = require(path.join(here, 'kit.js'))(bb)
const garb = require(path.join(here, 'garb.js'))(kit)
const pal = require(path.join(here, 'palettes.js'))
const { pick, px, mod, span, fold } = garb
const K = pal.BLACK, N = pal.BONE

const RAG = [0, 3, 1, 4, 2, 0, 3, 1, 5, 2, 0, 4, 1, 3, 0, 2, 5, 1, 3]       // pixel rows torn out of a hem, column by column
/** Whether the pixel at (t, y) is torn away from a hem that ends at height low. */
const torn = (t, y, low, deep = 1) => px(y) - px(low) < RAG[mod(px(t) + 500, RAG.length)] * deep
/** Black cloth: flat, a darker fold line every 3 units, a lighter top row. */
const cloth = (t, y, top, base = 3) => pick(K, y > top - 0.5 ? base - 1 : base + fold(t + 0.5))
/** The bone teeth that hang from height y1: 3 pixels wide, 4 long, tapering, one every 2 units. */
function tooth(t, y, y1) {
	const row = px(y1) - 1 - px(y), c = mod(px(t) + 500, 4)
	if (row < 0 || row > 3 || c == 3) return null
	if (row >= 2 && c != 1) return null
	return pick(N, c == 2 ? 3 : row == 3 ? 2 : 1)
}

kit.start('menos_cloak', 256, 128)
const body = garb.root('Body')
const TOP = 24.5, MANTLE = 19.5, TEETH = 23.5

// ---------------------------------------------------------------- the wrap
kit.box(body, 'torso', [-4.5, 12, -2.5], [4.5, TOP, 2.5], (face, x, y, z) => {
	if (face == 'up') return pick(K, 2)
	const t = face == 'front' || face == 'back' ? x + (face == 'back' ? 3 : 0) : z + 7
	if (torn(t, y, 12)) return null
	return cloth(t, y, TOP)
}, ['front', 'back', 'right', 'left', 'up'], 0.05)

// ---------------------------------------------------------------- the mantle and its teeth
const mantle = (t, y, low) => {
	if (torn(t + 2, y, low, 0.6)) return null
	return tooth(t, y, TEETH) || pick(K, y > TOP - 0.5 ? 1 : y >= TEETH ? 2 : 2 + fold(t, 8, 5))
}
kit.box(body, 'mantle_front', [-4.3, MANTLE, -3.15], [4.3, TOP, -2.85],
	(face, x, y, z) => face == 'front' ? mantle(x, y, MANTLE) : pick(K, 4), ['front', 'right', 'left'])
// behind, the mantle is as thick as the gap to the cape, which hangs clear of a hakama's back (3.31)
kit.box(body, 'mantle_back', [-4.3, MANTLE, 2.6], [4.3, TOP, 3.4], (face, x, y, z) => {
	if (face == 'up') return pick(K, 1)
	if (face == 'down') return pick(K, 4)
	return face == 'back' ? pick(K, 3) : pick(K, y > TOP - 0.5 ? 1 : 2)
}, ['back', 'right', 'left', 'up', 'down'])

// ---------------------------------------------------------------- the cape
const WIDE = [4.3, 4.4, 4.9]                      // half width of each length: narrow beside the arms, wider under the hands
garb.hang(body, 'menos_cloak_back', [[24.25, 17.25], [17.25, 10.25], [10.25, 3]], 3.45, (bone, y1, y0, k, d) => {
	const w = WIDE[k], last = k == 2
	kit.box(bone, 'cape', [-w, y0, 3.45 + d], [w, y1, 3.7 + d], (face, x, y, z) => {
		if (face == 'up' || face == 'down') return pick(K, 4)
		if (last && torn(x + 1, y, y0, 1.5)) return null
		if (face == 'back' && k == 0) return tooth(x, y, TEETH) || cloth(x + 1.5, y, 99, y >= TEETH ? 2 : 3)
		return face == 'back' ? cloth(x + 1.5, y, 99) : pick(K, 4)
	}, ['back', 'front', 'right', 'left', 'up'].concat(last ? ['down'] : []))
})

// ---------------------------------------------------------------- the arms
for (const s of [-1, 1]) {
	const d = garb.side(s)
	const arm = kit.bone(`menos_cloak_collar_arm_${d.tag}`, [s * 5, 22, 0], garb.root(d.Name + 'Arm'))
	const [u0, u1] = span(s, 3.65, 8.35)
	kit.box(arm, 'sleeve', [u0, 14, -2.35], [u1, 24.4, 2.35], (face, x, y, z) => {
		if (face == 'up') return pick(K, 2)
		const t = face == d.outer || face == d.inner ? z + 5 : Math.abs(x) + 11
		if (torn(t, y, 14)) return null
		return face == d.inner ? pick(K, 4) : cloth(t, y, 24.4)
	}, ['front', 'back', d.outer, d.inner, 'up'])
	const [c0, c1] = span(s, 4.7, 8.75)
	kit.box(arm, 'cap', [c0, 20.5, -3], [c1, TOP, 3], (face, x, y, z) => {
		if (face == 'up') return pick(K, 1)
		if (face == 'down' || face == d.inner) return pick(K, 4)
		const t = face == d.outer ? z + 0.5 : Math.abs(x)
		if (torn(t + 4, y, 20.5, 0.6)) return null
		return tooth(t, y, TEETH) || pick(K, y > TOP - 0.5 ? 1 : 2)
	})
}
return await kit.finish(here, o.pictures && path.resolve(String(o.pictures)))
