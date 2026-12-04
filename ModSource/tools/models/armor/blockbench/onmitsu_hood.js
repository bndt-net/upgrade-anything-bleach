// The Onmitsukido hood, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\armor\blockbench\onmitsu_hood.js [--pictures <folder>]
//
// A close black hood over the whole head: a slit left open for the eyes, a brow band over it, a mask that covers
// the mouth and nose and wraps round the cheeks, a knot at the nape, and two scarf tails that hang down the back
// (on the body, hinged, they stream behind like a cape). Square-cut boxes, 2 texture pixels a unit, flat tones.
const path = require('node:path'), fs = require('node:fs')
const o = bb.parseArgs(args, { value: ['pictures'] })
const here = path.resolve('ModSource/tools/models/armor/blockbench')
if (!fs.existsSync(path.join(here, 'kit.js'))) bb.fail('Run this from the project folder (the one that holds ModSource).')
const kit = require(path.join(here, 'kit.js'))(bb)
const garb = require(path.join(here, 'garb.js'))(kit)
const pal = require(path.join(here, 'palettes.js'))
const { pick, px, hang } = garb
const K = pal.NINJA

// ---------------------------------------------------------------- sizes (the head is 24..32, 8 wide; its second layer 0.5 off)
const H = 4.75, LOW = 24.4, TOP = 32.75          // the hood: clear of the head's skin (4, 32) and second layer (4.5, 32.5)
const JAW = 25.5                                  // under this the hood is narrower (4.55 x 4.65): looking down, it
                                                  // must not sink into the shoulders, and the upper part stays clear
const SLIT = [26.75, 29]                          // the eye slit
const MASK = 4.65                                 // the mask's half width; its front stands 0.2 proud of the hood

kit.start('onmitsu_hood', 128, 64)
const head = kit.bone('onmitsu_hood', [0, 24, 0], garb.root('Head'))

// Under the wide part, the hood comes down further only in front (the mask) and behind (this flap over the nape).
// Over the middle of each side it stops at the jaw line: looking down or up, anything there dips into the
// shoulder, and it cannot be both clear of the head's second layer (4.5) and shallow enough there.
kit.box(head, 'hood_nape', [-4.6, LOW, 1.5], [4.6, JAW, 4.65], (face, x, y, z) => {
	if (face == 'back' && (px(x) == 0 || px(x) == -1)) return pick(K, 4)
	return pick(K, y < LOW + 0.5 ? 3 : 2)
}, ['back', 'right', 'left', 'front'])
kit.box(head, 'hood', [-H, JAW, -H], [H, TOP, H], (face, x, y, z) => {
	const top = y > TOP - 0.5, hem = y < JAW + 0.5
	if (face == 'down') return pick(K, 4)
	if (face == 'up') {
		if (px(x) == 0 || px(x) == -1) return pick(K, 3)                        // the seam over the crown
		return pick(K, Math.abs(x) > H - 0.5 || Math.abs(z) > H - 0.5 ? 1 : 2)
	}
	if (face == 'front') {
		if (y >= SLIT[0] && y < SLIT[1] && Math.abs(x) < 3.75) return null    // the eyes look out here
		if (y < SLIT[0]) return pick(K, 3)                                       // under the mask
		return pick(K, top ? 1 : 2)
	}
	if (face == 'back') {
		if (px(x) == 0 || px(x) == -1) return pick(K, hem ? 4 : 3)
		return pick(K, top ? 1 : hem ? 3 : 2)
	}
	// the sides: a seam down from the crown to the ear
	if (px(z) == 1 && y > 27) return pick(K, 3)
	return pick(K, top ? 1 : hem ? 3 : 2)
}, ['front', 'back', 'right', 'left', 'up', 'down'])

// the band over the brow: it frames the eye slit from above
kit.box(head, 'brow', [-4.95, SLIT[1], -4.95], [4.95, SLIT[1] + 0.75, -4.25], (face, x, y, z) => {
	if (face == 'up') return pick(K, 1)
	if (face == 'down') return pick(K, 4)
	return pick(K, y > SLIT[1] + 0.5 ? 0 : 2)
}, ['front', 'right', 'left', 'up', 'down'])

// the mask over the mouth and nose, round the cheeks to below the ears
kit.box(head, 'mask', [-MASK, LOW, -4.95], [MASK, SLIT[0], -1.5], (face, x, y, z) => {
	if (face == 'up') return pick(K, 0)
	if (face == 'down') return pick(K, 4)
	if (y > SLIT[0] - 0.5) return pick(K, 0)                                     // the top edge catches the light
	if (y < LOW + 0.5) return pick(K, 3)                                         // the hem
	if (face == 'front' && (px(x) == 0 || px(x) == -1) && y > LOW + 1) return pick(K, 2)   // the fold over the nose
	if (face != 'front' && px(z) == -6) return pick(K, 2)                        // the fold at the cheek
	return pick(K, 1)
}, ['front', 'right', 'left', 'up', 'down'])

// the knot at the nape
kit.box(head, 'knot', [-1, JAW, H], [1, 27, 5.4], (face, x, y, z) => {
	if (face == 'up') return pick(K, 0)
	if (face == 'back' && (px(x) == 0 || px(x) == -1)) return pick(K, 3)
	return pick(K, y > 26.5 ? 0 : 1)
}, ['back', 'right', 'left', 'up', 'down'])

// ---------------------------------------------------------------- scarf tails, on the body, hinged under the hood
// Two tails from the knot: the longer on the wearer's left reaches the sash, the shorter stops above it.
const Z0 = 3.0, Z1 = 3.4
const tail = (face, x, y, z, end) => {
	if (face == 'front') return pick(K, 3)                                       // the side against the back
	if (face == 'down') return pick(K, 4)
	if (y < end + 0.5) return px(x) % 2 ? null : pick(K, 3)                      // the frayed end, every other thread
	if (y < end + 1) return pick(K, 3)
	if (face == 'back' && px(x) == px(x < 0 ? -0.75 : 1)) return pick(K, 2)       // the fold down the middle
	return pick(K, face == 'back' ? 1 : 2)
}
hang(garb.root('Body'), 'onmitsu_scarf_tail', [[23.9, 18.5], [18.5, 12.5]], Z0, (bone, top, bottom, k, d) => {
	const last = k == 1
	const faces = ['front', 'back', 'right', 'left'].concat(last ? ['down'] : [])
	kit.box(bone, 'tail_long', [0.25 - d, bottom, Z0 + d], [1.75 + d, top, Z1 + d], (f, x, y, z) => tail(f, x, y, z, 12.5), faces)
	kit.box(bone, 'tail_short', [-1.5 - d, last ? 15.5 : bottom, Z0 + d], [-0.25 + d, top, Z1 + d], (f, x, y, z) => tail(f, x, y, z, 15.5), faces)
})
return await kit.finish(here, o.pictures && path.resolve(String(o.pictures)))
