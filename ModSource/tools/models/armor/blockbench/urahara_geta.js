// Urahara's geta, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\armor\blockbench\urahara_geta.js [--pictures <folder>]
//
// One wooden sandal on each leg: a board that reaches past the toes, two teeth under it, and a black thong
// that comes up between the toes and runs back along both sides of the foot. Each board stops short of the
// body's centre line, so the pair never overlaps.
const path = require('node:path'), fs = require('node:fs')
const o = bb.parseArgs(args, { value: ['pictures'] })
const here = path.resolve('ModSource/tools/models/armor/blockbench')
if (!fs.existsSync(path.join(here, 'kit.js'))) bb.fail('Run this from the project folder (the one that holds ModSource).')
const kit = require(path.join(here, 'kit.js'))(bb)
const id = 'urahara_geta'

const WOOD = ['#e2c08a', '#c9a26a', '#ab8450', '#8a683c', '#6a4e2c']
const BLACK = ['#3c3c44', '#2a2a30', '#1c1c22']
const px = (v) => Math.floor(v * 2 + 1000) - 1000

kit.start(id, 128, 64)
for (const s of [-1, 1]) {
	const side = s < 0 ? 'Right' : 'Left', outer = s < 0 ? 'right' : 'left', inner = s < 0 ? 'left' : 'right'
	const boot = kit.roots(`biped${side}Leg`, `armor${side}Boot`, [s * 2, 12, 0])
	const geta = kit.bone(`${id}_${s < 0 ? 'r' : 'l'}`, [s * 2, 12, 0], boot)
	const X = (a, b) => [Math.min(s * a, s * b), Math.max(s * a, s * b)]
	const wood = (face, x, y, z) => {
		if (face == 'up') return WOOD[px(z) % 3 == 0 ? 1 : 0]                     // the grain runs along the foot
		if (face == 'down') return WOOD[3]
		return WOOD[y > 1.25 ? 1 : 2]
	}
	const [b0, b1] = X(0.25, 4.5)
	kit.box(geta, 'board', [b0, 1, -3], [b1, 1.5, 2.5], wood)
	// the teeth and the thong stand clear of the leg and of the second skin layer round it (0.25 off the leg)
	const [t0, t1] = X(0.5, 4.5)
	for (const [z0, z1] of [[-2.5, -1.5], [1.5, 2.5]]) {
		kit.box(geta, 'tooth', [t0, 0, z0], [t1, 1, z1], (face, x, y, z) => WOOD[face == 'down' ? 4 : (y < 0.5 ? 3 : 2)],
			['front', 'back', 'right', 'left', 'down'])
	}
	const strap = (face, x, y, z) => BLACK[face == 'up' ? 0 : 1]
	const [p0, p1] = X(1.75, 2.25)
	kit.box(geta, 'thong_post', [p0, 1.5, -2.75], [p1, 2.5, -2.5], strap, ['front', 'right', 'left', 'up'])
	const [k0, k1] = X(0.25, 4.5)
	kit.box(geta, 'thong', [k0, 2, -2.5], [k1, 2.5, 0.5], strap, ['front', 'back', outer, 'up', 'down'])
}
return await kit.finish(here, o.pictures && path.resolve(String(o.pictures)))
