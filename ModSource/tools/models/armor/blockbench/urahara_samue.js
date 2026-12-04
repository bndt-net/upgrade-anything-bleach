// Urahara's samue trousers, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\armor\blockbench\urahara_samue.js [--pictures <folder>]
//
// Loose dark green work trousers on a drawstring, cropped above the ankle with the hem turned up, so the geta
// show under them. Worn under the haori (4.5 x 2.5): a little shallower than other legs pieces.
// Square-cut boxes, 2 texture pixels a unit, flat tones.
const path = require('node:path'), fs = require('node:fs')
const o = bb.parseArgs(args, { value: ['pictures'] })
const here = path.resolve('ModSource/tools/models/armor/blockbench')
if (!fs.existsSync(path.join(here, 'kit.js'))) bb.fail('Run this from the project folder (the one that holds ModSource).')
const kit = require(path.join(here, 'kit.js'))(bb)
const garb = require(path.join(here, 'garb.js'))(kit)
const pal = require(path.join(here, 'palettes.js'))
const { pick, px, span } = garb
const G = ['#62a476', '#47845c', '#356a48', '#264f35', '#193625']         // the jacket's green (urahara_haori.js)

const HX = 4.4, HZ = 2.35, LOW = 2.75                                      // the hem: above the geta's thong (2.5)
kit.start('urahara_samue', 128, 128)
// the seat starts above the legs' own tops, whose fronts are in its plane
kit.box(garb.root('Body'), 'seat', [-HX, 12.4, -HZ], [HX, 14.75, HZ], (face, x, y, z) => {
	if (y > 14.25) return pick(G, 2)                                           // the drawstring's channel
	if (face == 'front' && (px(x) == 0 || px(x) == -1) && y > 13.25) return pick(G, 1)     // its ends, tied
	return pick(G, 3)
}, ['front', 'back', 'right', 'left'])
for (const s of [-1, 1]) {
	const d = garb.side(s)
	const [x0, x1] = span(s, -0.3, HX)
	kit.box(garb.root(d.Name + 'Leg'), 'leg', [x0, LOW, -HZ], [x1, 12.4, HZ], (face, x, y, z) => {
		if (face == 'up') return pick(G, 3)
		if (face == 'down' || face == d.inner) return pick(G, 4)
		if (y < LOW + 0.5) return pick(G, 1)                                     // the turned-up hem
		if (y < LOW + 1) return pick(G, 2)
		const t = face == 'front' || face == 'back' ? x - s * 2 : z
		if (px(t) == 0) return pick(G, 4)                                        // the crease
		if (face == 'front' && y > 6.5 && y < 7 && Math.abs(t) < 1.5) return pick(G, 4)   // a fold at the knee
		return pick(G, 3)
	}, ['front', 'back', d.outer, d.inner, 'up', 'down'], d.lift)
}
return await kit.finish(here, o.pictures && path.resolve(String(o.pictures)))
