// The Quincy tunic, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\armor\blockbench\quincy_tunic.js [--pictures <folder>]
//
// A close white tunic with the Quincy cross in blue down its front, a blue stand collar, a blue belt with a
// silver buckle, close sleeves ending in a wide blue cuff. Below the belt it hangs as a tabard: a short band, a
// panel over each thigh (each follows its own leg) and one behind in two hinged lengths, all edged in blue.
// Square-cut boxes, 2 texture pixels a unit, flat tones.
const path = require('node:path'), fs = require('node:fs')
const o = bb.parseArgs(args, { value: ['pictures'] })
const here = path.resolve('ModSource/tools/models/armor/blockbench')
if (!fs.existsSync(path.join(here, 'kit.js'))) bb.fail('Run this from the project folder (the one that holds ModSource).')
const kit = require(path.join(here, 'kit.js'))(bb)
const garb = require(path.join(here, 'garb.js'))(kit)
const pal = require(path.join(here, 'palettes.js'))
const { pick, px, span, fold } = garb
const W = pal.WHITE, B = pal.QBLUE, S = pal.SILVER

// ---------------------------------------------------------------- sizes: a top's torso (garb.js), worn over trousers (2.46 deep)
const HX = 4.5, HZ = 2.5, GROW = 0.05, TOP = 24.5, WAIST = 12
const BELT = [12.75, 14.25, 4.62, 2.65]          // from, to, half width, half depth
// The tabard, as the skirts of the captain's haori: a fixed band, then lengths that turn about a line at hip
// height just in front of (behind) the hips' own axis, so each stays on the leg it follows. The further that line
// is from the hips' axis, the more a panel sinks toward a raised leg (by AXIS x (1 - cos)): close trousers need
// it near. The front panels stop above a boot's cuff (7.75).
const HIP = 10.5, AXIS = 0.2, T = 0.25
const BAND = 2.7, PANEL = 2.75, REACH = 4.2      // inner faces of the band and of the panels; how far out a panel reaches
const FRONT_LOW = 8, BACK = [[HIP, 8.75], [8.75, 6.75]]

const cloth = (t, y) => pick(W, 1 + 2 * fold(t + 0.5))
/** A hanging panel: white, blue along its bottom (low) and where `edge` says. */
const panel = (t, y, low, edge) => y < low + 0.5 ? pick(B, 3) : y < low + 1 || edge ? pick(B, 2) : cloth(t, y)

kit.start('quincy_tunic', 256, 128)
const body = garb.root('Body')

kit.box(body, 'torso', [-HX, WAIST, -HZ], [HX, TOP, HZ], (face, x, y, z) => {
	if (face == 'up') return pick(W, 0)
	if (y > 23.5) return pick(B, y > 24 ? 1 : 2)                               // the stand collar
	if (face == 'front') {
		if (px(x) == 0 || px(x) == -1) return pick(B, 2)                         // the cross: its long stroke
		if (y >= 19.5 && y < 20.5 && Math.abs(x) < 2.5) return pick(B, 2)        // and its bar
		return cloth(Math.abs(x) + 1, y)
	}
	if (face == 'back') return cloth(x + 1.5, y)
	return pick(W, y < 13 ? 3 : 2)
}, ['front', 'back', 'right', 'left', 'up'], GROW)
kit.box(body, 'belt', [-BELT[2], BELT[0], -BELT[3]], [BELT[2], BELT[1], BELT[3]], (face, x, y, z) => {
	if (face == 'up') return pick(B, 1)
	if (face == 'down') return pick(B, 4)
	return pick(B, y > BELT[1] - 0.5 ? 1 : y < BELT[0] + 0.5 ? 3 : 2)
})
kit.box(body, 'buckle', [-1, 12.5, -BELT[3] - 0.3], [1, 14.5, -BELT[3]], (face, x, y, z) => {
	if (face != 'front') return pick(S, face == 'up' ? 0 : 3)
	const edge = Math.abs(x) > 0.5 || y > 14 || y < 13
	return edge ? pick(S, y > 14 ? 0 : 2) : pick(B, 3)
}, ['front', 'right', 'left', 'up', 'down'])

// the band under the belt, in front and behind
for (const f of [-1, 1]) {
	const [z0, z1] = span(f, BAND, BAND + T)
	kit.box(body, f < 0 ? 'band_front' : 'band_back', [-REACH - 0.25, HIP, z0], [REACH + 0.25, WAIST, z1], (face, x, y, z) => {
		if (face == 'up') return pick(W, 0)
		if (face != (f < 0 ? 'front' : 'back')) return pick(W, 3)
		if (f < 0 && (px(x) == 0 || px(x) == -1)) return pick(B, 2)
		return cloth(f < 0 ? Math.abs(x) + 1 : x + 1.5, y)
	}, ['front', 'back', 'right', 'left', 'up'])
}
// the panels
for (const s of [-1, 1]) {
	const d = garb.side(s)
	const bone = kit.bone(`quincy_tunic_front_${d.tag}`, [0, WAIST, -AXIS], body)
	const [x0, x1] = span(s, 0.06, REACH)
	kit.box(bone, 'panel', [x0, FRONT_LOW, -PANEL - T], [x1, HIP, -PANEL], (face, x, y, z) => {
		if (face != 'front') return pick(face == 'down' ? B : W, 3)
		return panel(Math.abs(x) + 1, y, FRONT_LOW, Math.abs(x) < 0.5 || Math.abs(x) >= REACH - 0.5)
	}, ['front', 'back', d.inner, d.outer, 'up', 'down'])
}
let back = body
BACK.forEach(([y1, y0], k) => {
	const f = PANEL + k * 0.1, w = REACH - k * 0.06
	back = kit.bone('quincy_tunic_back' + (k ? '_s' + (k + 1) : ''), k ? [0, y1, f] : [0, WAIST, AXIS], back)
	kit.box(back, 'panel', [-w, y0, f], [w, y1, f + T], (face, x, y, z) => {
		if (face != 'back') return pick(face == 'down' ? B : W, 3)
		return panel(x + 1.5, y, k ? y0 : -99, Math.abs(x) >= REACH - 0.56)
	}, ['back', 'front', 'right', 'left', 'up', 'down'])
})

// ---------------------------------------------------------------- sleeves
for (const s of [-1, 1]) {
	const d = garb.side(s)
	const sleeve = kit.bone(`quincy_cuff_${d.tag}`, [s * 5, 22, 0], garb.root(d.Name + 'Arm'))
	const [u0, u1] = span(s, 3.65, 8.35)
	kit.box(sleeve, 'sleeve', [u0, 14.75, -2.35], [u1, 24.4, 2.35], (face, x, y, z) => {
		if (face == 'up') return pick(W, 0)
		if (face == d.inner) return pick(W, 3)
		if (y > 23.9) return pick(W, 0)
		if (face == d.outer && (px(z) == 0 || px(z) == -1)) return pick(B, 2)     // a blue stripe down the arm
		return cloth(face == d.outer ? z + 0.5 : Math.abs(x), y)
	}, ['front', 'back', d.outer, d.inner, 'up'])
	const [c0, c1] = span(s, 3.6, 8.6)
	kit.box(sleeve, 'cuff', [c0, 12.5, -2.6], [c1, 15, 2.6], (face, x, y, z) => {
		if (face == 'down') return Math.abs(z) < 2 && Math.abs(x - s * 6) < 2 ? null : pick(B, 4)       // the hand comes out here
		if (face == 'up') return pick(B, 1)
		if (y > 14.5) return pick(W, 1)
		return pick(B, y < 13 ? 3 : 2)
	})
}
return await kit.finish(here, o.pictures && path.resolve(String(o.pictures)))
