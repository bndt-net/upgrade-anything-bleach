// The Quincy mantle, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\armor\blockbench\quincy_mantle.js [--pictures <folder>]
//
// A white hood with a blue edge round the face and a blue stripe over the crown, and on the shoulders a short
// white cape edged in blue: two boards in front held by a silver clasp, one behind with the Quincy cross.
// The cape stops short of the arms, which move under it. Square-cut boxes, 2 texture pixels a unit, flat tones.
const path = require('node:path'), fs = require('node:fs')
const o = bb.parseArgs(args, { value: ['pictures'] })
const here = path.resolve('ModSource/tools/models/armor/blockbench')
if (!fs.existsSync(path.join(here, 'kit.js'))) bb.fail('Run this from the project folder (the one that holds ModSource).')
const kit = require(path.join(here, 'kit.js'))(bb)
const garb = require(path.join(here, 'garb.js'))(kit)
const pal = require(path.join(here, 'palettes.js'))
const { pick, px, span } = garb
const W = pal.WHITE, B = pal.QBLUE, S = pal.SILVER

// ---------------------------------------------------------------- the hood (sizes as the Kido cowl: kido_hood.js)
const H = 4.75, JAW = 25.75, TOP = 32.75, LOW = 24.05
const FACE = [26, 31.25, 3.5]
kit.start('quincy_mantle', 128, 128)
const head = kit.bone('quincy_hood', [0, 24, 0], garb.root('Head'))
const stripe = (x) => px(x) == 0 || px(x) == -1
kit.box(head, 'hood', [-H, JAW, -H], [H, TOP, H], (face, x, y, z) => {
	const top = y > TOP - 0.5, hem = y < JAW + 0.5
	if (face == 'down') return pick(W, 4)
	if (face == 'up') return stripe(x) ? pick(B, 2) : pick(W, Math.abs(x) > H - 0.5 || Math.abs(z) > H - 0.5 ? 0 : 1)
	if (face == 'front') {
		if (y >= FACE[0] && y < FACE[1] && Math.abs(x) < FACE[2]) return null                 // the face looks out here
		if (y >= FACE[0] - 0.5 && y < FACE[1] + 0.5 && Math.abs(x) < FACE[2] + 0.5) return pick(B, 2)   // the blue edge
		return pick(W, top ? 0 : hem ? 3 : 1)
	}
	if (face == 'back') return stripe(x) ? pick(B, hem ? 3 : 2) : pick(W, top ? 0 : hem ? 3 : 1)
	if (px(z) == -4 && y > 27) return pick(W, 3)                                             // the fold beside the face
	return pick(W, top ? 0 : hem ? 3 : 1)
}, ['front', 'back', 'right', 'left', 'up', 'down'])
kit.box(head, 'nape', [-4.45, LOW, 1.5], [4.45, JAW, 4.65],
	(face, x, y, z) => face == 'back' && stripe(x) ? pick(B, 3) : pick(W, y < LOW + 0.5 ? 3 : 2), ['back', 'right', 'left', 'front'])

// ---------------------------------------------------------------- the cape
// Over a top's torso (2.55 deep, a kosode's front board to 2.8); it stops at 4.3, short of the arms.
const CX = 4.3, CTOP = 24.25, FRONT = 19.5, BACK = 16.5, IN = 2.95, T = 0.25
const cape = kit.bone('quincy_cape', [0, 24, 0], garb.root('Body'))
const hem = (y, low) => y < low + 0.5 ? pick(B, 3) : y < low + 1 ? pick(B, 2) : pick(W, y > CTOP - 0.5 ? 0 : 1)
for (const s of [-1, 1]) {
	const d = garb.side(s)
	const [x0, x1] = span(s, 1, CX)
	kit.box(cape, 'front_' + d.tag, [x0, FRONT, -IN - T], [x1, CTOP, -IN],
		(face, x, y, z) => face == 'down' ? pick(B, 4) : face == 'front' && Math.abs(x) < 1.5 ? pick(B, 2) : hem(y, FRONT),
		['front', d.inner, d.outer, 'up', 'down'])
}
kit.box(cape, 'clasp', [-1, 22.25, -IN - T - 0.1], [1, 23.25, -IN - 0.05], (face, x, y, z) => {
	if (face != 'front') return pick(S, face == 'up' ? 0 : 3)
	return px(x) == 0 || px(x) == -1 ? pick(B, 2) : pick(S, y > 22.75 ? 0 : 2)
}, ['front', 'right', 'left', 'up', 'down'])
kit.box(cape, 'back', [-CX, BACK, IN], [CX, CTOP, IN + T], (face, x, y, z) => {
	if (face == 'down') return pick(B, 4)
	if (face != 'back') return hem(y, BACK)
	if (y >= 18.5 && y < 23.5 && stripe(x)) return pick(B, 2)                       // the cross: its long stroke
	if (y >= 21 && y < 22 && Math.abs(x) < 2) return pick(B, 2)                     // and its bar
	return hem(y, BACK)
}, ['back', 'right', 'left', 'up', 'down'])
return await kit.finish(here, o.pictures && path.resolve(String(o.pictures)))
