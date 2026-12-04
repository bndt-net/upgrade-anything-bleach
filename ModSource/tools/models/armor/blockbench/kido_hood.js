// The Kido Corps hood, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\armor\blockbench\kido_hood.js [--pictures <folder>]
//
// A black cowl with a white edge round the face, its point folded back over the crown in three steps, and the
// Corps' seal cloth hung over the lower face: a red ring with a white stripe above it. Square-cut boxes, 2 texture
// pixels a unit, flat tones.
const path = require('node:path'), fs = require('node:fs')
const o = bb.parseArgs(args, { value: ['pictures'] })
const here = path.resolve('ModSource/tools/models/armor/blockbench')
if (!fs.existsSync(path.join(here, 'kit.js'))) bb.fail('Run this from the project folder (the one that holds ModSource).')
const kit = require(path.join(here, 'kit.js'))(bb)
const garb = require(path.join(here, 'garb.js'))(kit)
const pal = require(path.join(here, 'palettes.js'))
const { pick, px } = garb
const K = pal.BLACK, KB = pal.BLACK_BAND, W = pal.WHITE, R = pal.RED

// ---------------------------------------------------------------- sizes (the head is 24..32, 8 wide; its second layer 0.5 off)
const H = 4.75, JAW = 25.75, TOP = 32.75        // the cowl: clear of the head's second layer (4.5, 32.5)
const LOW = 24.05                                 // under the jaw line only the nape flap and the seal cloth come down:
                                                  // anything at the sides there dips into the shoulders when looking down
const FACE = [26.5, 31, 3.5]                      // the opening: from, to, half width
const SEAL = 28.25                                // the seal cloth hangs from here

kit.start('kido_hood', 128, 64)
const head = kit.bone('kido_hood', [0, 24, 0], garb.root('Head'))

kit.box(head, 'cowl', [-H, JAW, -H], [H, TOP, H], (face, x, y, z) => {
	const top = y > TOP - 0.5, hem = y < JAW + 0.5
	if (face == 'down') return pick(K, 4)
	if (face == 'up') return pick(K, Math.abs(x) > H - 0.5 || Math.abs(z) > H - 0.5 ? 1 : 2)
	if (face == 'front') {
		if (y >= FACE[0] && y < FACE[1] && Math.abs(x) < FACE[2]) return null                 // the face looks out here
		if (y >= FACE[0] - 0.5 && y < FACE[1] + 0.5 && Math.abs(x) < FACE[2] + 0.5) return pick(W, 2)   // the white edge
		return pick(K, top ? 1 : hem ? 3 : 2)
	}
	if (face == 'back') return pick(K, top ? 1 : hem ? 3 : px(x) == 0 || px(x) == -1 ? 3 : 2)
	if (px(z) == -4 && y > 27) return pick(K, 3)                                             // the fold beside the face
	return pick(K, top ? 1 : hem ? 3 : 2)
}, ['front', 'back', 'right', 'left', 'up', 'down'])
kit.box(head, 'nape', [-4.45, LOW, 1.5], [4.45, JAW, 4.65],          // narrow: looking up, it dips between the shoulders
	(face, x, y, z) => pick(K, y < LOW + 0.5 ? 3 : 2), ['back', 'right', 'left', 'front'])

// the point of the cowl, folded back: three steps, each shorter and further back
const steps = [[3.25, 33.75, -2.5, 5.25], [2.25, 34.5, 0, 5.75], [1.25, 35, 2.5, 6.5]]
let under = TOP
steps.forEach(([hw, top, z0, z1], k) => {
	kit.box(head, 'point_' + (k + 1), [-hw, under, z0], [hw, top, z1], (face, x, y, z) => {
		if (face == 'up') return pick(K, Math.abs(x) > hw - 0.5 ? 1 : 2)
		if (face == 'down') return pick(K, 4)
		if (face == 'back') return pick(K, px(x) == 0 || px(x) == -1 ? 4 : 3)
		return pick(K, face == 'front' ? 1 : 2)
	}, ['front', 'back', 'right', 'left', 'up', 'down'])
	under = top
})

// the brim over the brow
kit.box(head, 'brim', [-4.95, FACE[1], -5.25], [4.95, FACE[1] + 0.75, -4.25], (face, x, y, z) => {
	if (face == 'up') return pick(K, 1)
	if (face == 'down') return pick(K, 4)
	return pick(KB, y > FACE[1] + 0.5 ? 0 : 2)
}, ['front', 'right', 'left', 'up', 'down'])

// the seal cloth over the lower face
kit.box(head, 'seal', [-3.75, LOW, -5.2], [3.75, SEAL, -4.95], (face, x, y, z) => {
	if (face != 'front') return pick(KB, face == 'up' ? 0 : 3)
	if (y > SEAL - 0.5) return pick(W, 1)                                     // the band it hangs from
	if (y < LOW + 0.5) return pick(KB, 4)
	const dx = px(x) + 0.5, dy = px(y) - px(26)
	const r = Math.hypot(dx, dy)
	if (r < 1 || (r >= 2 && r < 3.1)) return pick(R, 2)                       // the ring and its heart
	if (Math.abs(dx) < 1 && dy > 3) return pick(W, 1)                         // the stripe above it
	return pick(KB, Math.abs(x) > 3.25 ? 3 : 2)
}, ['front', 'right', 'left', 'up', 'down'])
return await kit.finish(here, o.pictures && path.resolve(String(o.pictures)))
