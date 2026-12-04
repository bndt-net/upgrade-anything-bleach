// The Hierro helm, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\armor\blockbench\hierro_helm.js [--pictures <folder>]
//
// Arrancar plate: a bone-white cap with a stepped plate and a low crest on top, a black band over the brow, a
// guard round the ears and the nape, and a Hollow mask fragment: a toothed jaw over the right half of the mouth,
// a plate up the right cheek, and a horn stub that steps up from the left of the brow. Square-cut boxes only.
const path = require('node:path'), fs = require('node:fs')
const o = bb.parseArgs(args, { value: ['pictures'] })
const here = path.resolve('ModSource/tools/models/armor/blockbench')
if (!fs.existsSync(path.join(here, 'kit.js'))) bb.fail('Run this from the project folder (the one that holds ModSource).')
const kit = require(path.join(here, 'kit.js'))(bb)
const garb = require(path.join(here, 'garb.js'))(kit)
const pal = require(path.join(here, 'palettes.js'))
const { pick, px } = garb
const B = pal.BONE, K = pal.BLACK, V = pal.VOID, G = pal.GOLD

// ---------------------------------------------------------------- sizes (the head is 24..32, 8 wide; its second layer 0.5 off)
const CAP = 4.75, BAND = [28.25, 29.5], TOP = 32.75, LOW = 24.4

kit.start('hierro_helm', 128, 128)
const head = kit.bone('hierro_helm', [0, 24, 0], garb.root('Head'))
/** Plate: bone, a light row on its top edge, a darker row at its lower edge. */
const plate = (y, top, bottom, base = 2) => pick(B, y > top - 0.5 ? 0 : y < bottom + 0.5 ? base + 2 : base)

// the cap: from the band up over the crown
kit.box(head, 'cap', [-CAP, 29, -CAP], [CAP, TOP, CAP], (face, x, y, z) => {
	if (face == 'up') return pick(B, Math.abs(x) > CAP - 0.5 || Math.abs(z) > CAP - 0.5 ? 1 : 3)
	if ((face == 'right' || face == 'left') && px(z) == 2) return pick(B, 3)      // the seam over the ear
	if (face == 'back' && (px(x) == 0 || px(x) == -1)) return pick(B, 3)
	return plate(y, TOP, 29)
}, ['front', 'back', 'right', 'left', 'up'])
// the plate on top, a step smaller, and the crest along it
kit.box(head, 'crown', [-3.75, TOP, -3.75], [3.75, 33.25, 4], (face, x, y, z) =>
	pick(B, face == 'up' ? (Math.abs(x) > 3.25 || Math.abs(z + 0.125) > 3.5 ? 1 : 2) : 3), ['front', 'back', 'right', 'left', 'up'])
kit.box(head, 'crest', [-0.5, 33.25, -3.25], [0.5, 33.75, 3.5], (face, x, y, z) =>
	pick(B, face == 'up' ? 0 : face == 'front' ? 1 : 2), ['front', 'back', 'right', 'left', 'up'])
kit.box(head, 'crest_top', [-0.25, 33.75, -2.5], [0.25, 34.25, 2.25], (face, x, y, z) =>
	pick(B, face == 'up' ? 0 : 1), ['front', 'back', 'right', 'left', 'up'])

// the black band over the brow, with a gold rivet at each temple
kit.box(head, 'band', [-4.9, BAND[0], -4.9], [4.9, BAND[1], 4.9], (face, x, y, z) => {
	if (face == 'up') return pick(K, 1)
	if (face == 'down') return pick(K, 4)
	if (face == 'front' && Math.abs(Math.abs(x) - 3.75) < 0.5 && y > 28.5 && y < 29.25) return pick(G, 1)
	return pick(K, y > BAND[1] - 0.5 ? 1 : 3)
})

// the guard round the ears and the nape, behind the cheeks (looking down or up, nothing over the middle of the
// sides may come lower: it would dip into the shoulders)
kit.box(head, 'nape_guard', [-4.6, LOW, 1.5], [4.6, BAND[0], 4.9], (face, x, y, z) => {
	if (y < LOW + 0.5) return pick(K, 3)                                            // black trim along the lower edge
	if (face == 'back' && (px(x) == 0 || px(x) == -1)) return pick(B, 4)
	if (face == 'front') return pick(B, 4)
	return plate(y, BAND[0], LOW + 0.5, 2)
}, ['front', 'back', 'right', 'left', 'down'])

// ---------------------------------------------------------------- the mask fragment
// the jaw over the right half of the mouth, its teeth bared
kit.box(head, 'jaw', [-4.85, LOW, -4.95], [-0.25, 26.5, -1.5], (face, x, y, z) => {
	if (face == 'up') return pick(B, 1)
	if (face == 'down') return pick(B, 4)
	if (face == 'front') {
		if (y > 25 && y < 26) return px(x) % 2 ? pick(V, 2) : pick(B, 0)            // the teeth
		if (y >= 26) return pick(B, 1)
		return pick(B, 3)
	}
	return plate(y, 26.5, LOW, 2)
}, ['front', 'right', 'left', 'up', 'down'])
// the plate up the right cheek to the band
kit.box(head, 'cheek', [-4.85, 26.5, -4.65], [-4.55, BAND[0], -1.5], (face, x, y, z) => {
	if (face == 'right' && px(y) == px(27.25)) return pick(B, 4)                    // the cheekbone ridge's shadow
	return pick(B, face == 'front' ? 1 : 2)
}, ['front', 'right', 'left'])
kit.box(head, 'cheekbone', [-5.1, 27.5, -4.4], [-4.85, 28, -1.75], (face, x, y, z) =>
	pick(B, face == 'up' ? 0 : face == 'down' ? 3 : 1), ['front', 'back', 'right', 'up', 'down'])

// the horn stub over the left of the brow: three boxes, each smaller and further back
const horn = [[[2.75, 32.75, -4.0], [4.25, 34, -2.5]], [[3.0, 34, -3.5], [4.0, 35, -2.0]], [[3.25, 35, -3.0], [3.75, 36, -1.75]]]
horn.forEach(([lo, hi], k) => {
	kit.box(head, 'horn', lo, hi, (face, x, y, z) => {
		if (face == 'up') return pick(B, 0)
		if (face == 'back' || face == 'right') return pick(B, 3)
		return pick(B, y > hi[1] - 0.5 ? 1 : 2)
	}, ['front', 'back', 'right', 'left', 'up'].concat(k ? ['down'] : []))
})
return await kit.finish(here, o.pictures && path.resolve(String(o.pictures)))
