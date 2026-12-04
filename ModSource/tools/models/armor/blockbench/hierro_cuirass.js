// The Hierro cuirass, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\armor\blockbench\hierro_cuirass.js [--pictures <folder>]
//
// Arrancar plate over the white uniform: a bone breastplate with a raised chest plate and a Hollow hole in it,
// two abdominal lames that step in, a back plate with a ridge, stepped pauldrons of three lames on the arms,
// white sleeves with bone vambraces (gold rivets) and black cuffs, and the uniform's coat tails behind, hinged.
const path = require('node:path'), fs = require('node:fs')
const o = bb.parseArgs(args, { value: ['pictures'] })
const here = path.resolve('ModSource/tools/models/armor/blockbench')
if (!fs.existsSync(path.join(here, 'kit.js'))) bb.fail('Run this from the project folder (the one that holds ModSource).')
const kit = require(path.join(here, 'kit.js'))(bb)
const garb = require(path.join(here, 'garb.js'))(kit)
const pal = require(path.join(here, 'palettes.js'))
const { pick, px, span, side, fold, hang } = garb
const B = pal.BONE, W = pal.WHITE, K = pal.BLACK, V = pal.VOID, G = pal.GOLD

// ---------------------------------------------------------------- sizes (a top's torso is 4.55 x 2.55 in garb.js's layers)
const HX = 4.5, HZ = 2.5, TOP = 24.5, LOW = 12
const HOLE = [0, 21]                       // the Hollow hole, in the middle of the chest

kit.start('hierro_cuirass', 256, 128)
const body = garb.root('Body')
const plate = (y, top, bottom, base = 2) => pick(B, y > top - 0.5 ? 0 : y < bottom + 0.5 ? base + 2 : base)
const rivet = (x, y, at) => at.some(([a, b]) => px(x) == px(a) && px(y) == px(b))

// ---------------------------------------------------------------- the uniform and the plates on the body
const bp = kit.bone('hierro_breastplate', [0, 24, 0], body)
kit.box(bp, 'uniform', [-HX, LOW, -HZ], [HX, TOP, HZ], (face, x, y, z) => {
	if (face == 'up') return pick(W, Math.abs(x) < 2 && Math.abs(z) < 2 ? 3 : 1)
	if (y > TOP - 0.5) return pick(K, 2)                                             // the black edge of the collar
	if (y < LOW + 0.5) return pick(K, 3)                                             // and of the hem
	if (face == 'front' && (px(x) == 0 || px(x) == -1)) return pick(K, 2)           // the front opening's black trim
	if (face == 'back') return pick(W, (px(x) == 0 || px(x) == -1) ? 3 : 1 + fold(x + 0.5))
	return pick(W, px(z) == 0 ? 3 : 2)
}, ['front', 'back', 'right', 'left', 'up'], 0.05)
// the breastplate and the raised plate over the chest, which carries the hole
kit.box(bp, 'breastplate', [-4.25, 17, -3.0], [4.25, 23.75, -2.6], (face, x, y, z) => {
	if (face == 'up') return pick(B, 0)
	if (face == 'down') return pick(B, 4)
	if (face == 'front' && rivet(x, y, [[-3.75, 23.25], [3.5, 23.25], [-3.75, 17.5], [3.5, 17.5]])) return pick(G, 1)
	if (face == 'front' && (px(x) == 0 || px(x) == -1) && y < 19.5) return pick(B, 3)   // the ridge down the middle
	return plate(y, 23.75, 17, 2)
}, ['front', 'right', 'left', 'up', 'down'])
kit.box(bp, 'chest', [-3.5, 19.5, -3.25], [3.5, 23.25, -3.0], (face, x, y, z) => {
	if (face == 'front') {
		// the hole: a pixel circle (4 x 4 less its corners), void, darkest inside, in a dark rim that follows it
		const dx = Math.abs(x - HOLE[0]), dy = Math.abs(y - HOLE[1])
		if (dx < 1 && dy < 1 && !(dx > 0.5 && dy > 0.5)) return pick(V, dx < 0.5 && dy < 0.5 ? 4 : 2)
		if (dx < 1.5 && dy < 1.5 && !(dx > 1 && dy > 1) && !(dx > 0.5 && dy > 1) && !(dx > 1 && dy > 0.5)) return pick(B, 5)
		if (dx < 1.5 && dy < 1.5 && !(dx > 1 && dy > 1)) return pick(B, 4)
		return plate(y, 23.25, 19.5, 1)
	}
	return pick(B, face == 'up' ? 0 : face == 'down' ? 4 : 2)
}, ['front', 'right', 'left', 'up', 'down'])
// two lames over the belly, each narrower and nearer the body, black along the lower edge
;[[15.75, 17.25, 4.0, -2.9], [14.5, 16.0, 3.75, -2.8]].forEach(([y0, y1, w, z0]) => {
	kit.box(bp, 'lame', [-w, y0, z0], [w, y1, -2.6], (face, x, y, z) => {
		if (face == 'up') return pick(B, 1)
		if (face == 'down') return pick(K, 3)
		if (y < y0 + 0.5) return pick(K, 2)
		if (face == 'front' && rivet(x, y, [[-w + 0.5, y0 + 0.75], [w - 0.75, y0 + 0.75]])) return pick(G, 1)
		return pick(B, y > y1 - 0.5 ? 1 : 2)
	}, ['front', 'right', 'left', 'down'])
})
// the back plate and its ridge
kit.box(bp, 'backplate', [-4.25, 16.5, 2.6], [4.25, 23.75, 2.95], (face, x, y, z) => {
	if (face == 'up') return pick(B, 0)
	if (face == 'down') return pick(K, 3)
	if (y < 17) return pick(K, 2)
	return plate(y, 23.75, 17, 2)
}, ['back', 'right', 'left', 'up', 'down'])
kit.box(bp, 'ridge', [-0.5, 17.5, 2.95], [0.5, 23.25, 3.25], (face, x, y, z) =>
	pick(B, face == 'up' ? 0 : face == 'back' ? (y > 22.75 ? 0 : 1) : 3), ['back', 'right', 'left', 'up', 'down'])

// ---------------------------------------------------------------- coat tails, hinged behind the legs
const tail = (face, x, y, z, last) => {
	if (face == 'up') return pick(W, 1)
	if (face == 'down') return pick(K, 3)
	if (y < 5) return pick(K, y < 4.5 ? 3 : 2)                                        // the black hem
	if (face == 'back' && (px(x) == 0 || px(x) == -1)) return pick(K, 3)            // the split up the middle
	if (face == 'front') return pick(W, 3)
	return pick(W, 1 + fold(x + 0.5, 6, 2))
}
hang(body, 'hierro_coat_tails', [[12.4, 8.5], [8.5, 4.25]], 3.0, (bone, top, bottom, k, d) => {
	kit.box(bone, 'tail', [-4.5 - d, bottom, 3.0 + d], [4.5 + d, top, 3.35 + d], (f, x, y, z) => tail(f, x, y, z, k == 1),
		['front', 'back', 'right', 'left'].concat(k == 1 ? ['down'] : []))
})

// ---------------------------------------------------------------- arms: sleeve, vambrace, cuff, pauldron
for (const s of [-1, 1]) {
	const d = side(s)
	const arm = kit.bone(`hierro_arm_${d.tag}`, [s * 5, 22, 0], garb.root(d.Name + 'Arm'))
	const [a0, a1] = span(s, 3.65, 8.4)
	kit.box(arm, 'sleeve', [a0, 14.5, -2.4], [a1, 24.35, 2.4], (face, x, y, z) => {
		if (face == 'up') return pick(W, 1)
		if (face == d.inner) return pick(W, 3)
		if (face == d.outer && px(z) == 0) return pick(W, 3)
		return pick(W, 2)
	}, ['front', 'back', d.outer, d.inner, 'up'])
	const [c0, c1] = span(s, 3.55, 8.5)
	kit.box(arm, 'cuff', [c0, 12.75, -2.6], [c1, 14.75, 2.6], (face, x, y, z) => {
		if (face == 'up') return pick(K, 1)
		if (face == 'down') return pick(K, 4)
		return pick(K, y > 14.25 ? 1 : y < 13.25 ? 3 : 2)
	})
	const [v0, v1] = span(s, 3.5, 8.6)
	kit.box(arm, 'vambrace', [v0, 15, -2.7], [v1, 18, 2.7], (face, x, y, z) => {
		if (face == 'up') return pick(B, 0)
		if (face == 'down') return pick(B, 4)
		if (face == d.outer && Math.abs(z) > 0.75 && Math.abs(z) < 1.25 && (px(y) == px(15.75) || px(y) == px(17.25))) return pick(G, 1)
		if (face == d.inner) return pick(B, 3)
		return plate(y, 18, 15, 2)
	})
	// the pauldron: three lames, each lower one further out and deeper, so they step like pixel art
	const lames = [[4.25, 8.75, 23.25, 24.45, 2.75], [4.75, 9.0, 21.75, 23.5, 2.9], [5.25, 9.25, 20.25, 22.0, 3.05]]
	lames.forEach(([i, u, y0, y1, hz], k) => {
		const [p0, p1] = span(s, i, u)
		kit.box(arm, 'pauldron', [p0, y0, -hz], [p1, y1, hz], (face, x, y, z) => {
			if (face == 'up') return pick(B, k == 0 ? 1 : 2)
			if (face == 'down') return pick(K, 3)
			if (k == 2 && y < y0 + 0.5) return pick(K, 2)                          // the lowest lame has a black edge
			if (face == d.outer && k == 0 && rivet(z, y, [[-1.75, 23.75], [1.5, 23.75]])) return pick(G, 1)
			return plate(y, y1, y0, k == 0 ? 1 : 2)
		}, ['front', 'back', d.outer, d.inner, 'up', 'down'])
	})
	// a short spur that steps up from the top of the pauldron
	const [h0, h1] = span(s, 7.25, 8.5), [j0, j1] = span(s, 7.75, 8.25)
	kit.box(arm, 'spur', [h0, 24.45, -0.5], [h1, 25.25, 0.5], (face, x, y, z) => pick(B, face == 'up' ? 0 : 2),
		['front', 'back', d.outer, d.inner, 'up'])
	kit.box(arm, 'spur_tip', [j0, 25.25, -0.25], [j1, 25.75, 0.25], (face, x, y, z) => pick(B, face == 'up' ? 0 : 1),
		['front', 'back', d.outer, d.inner, 'up'])
}
return await kit.finish(here, o.pictures && path.resolve(String(o.pictures)))
