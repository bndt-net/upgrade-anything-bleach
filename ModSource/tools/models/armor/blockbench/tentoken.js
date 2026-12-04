// The Tentoken, the Heavenly Cloak, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\armor\blockbench\tentoken.js [--pictures <folder>]
//
// A cloak and nothing else: what is worn under it shows. A collar of white cloud round the shoulders, open at
// the throat, a bank of cloud on each shoulder that goes with the arm, and from the collar a long sky-blue cape in three hinged lengths with a bank of cloud along its hem:
// painted puffs with a scalloped edge (cut out pixel by pixel) and three that stand out of the cloth.
// Square-cut boxes, 2 texture pixels a unit, flat tones.
const path = require('node:path'), fs = require('node:fs')
const o = bb.parseArgs(args, { value: ['pictures'] })
const here = path.resolve('ModSource/tools/models/armor/blockbench')
if (!fs.existsSync(path.join(here, 'kit.js'))) bb.fail('Run this from the project folder (the one that holds ModSource).')
const kit = require(path.join(here, 'kit.js'))(bb)
const garb = require(path.join(here, 'garb.js'))(kit)
const pal = require(path.join(here, 'palettes.js'))
const { pick, px, mod, span, fold } = garb
const S = pal.SKY, C = pal.CLOUD

kit.start('tentoken', 256, 128)
const body = garb.root('Body')
const TOP = 24.25, COLLAR = 19.5

/** A cloud's scalloped lower edge at height low: bumps 4 pixels wide. True = cut away. */
const scallop = (t, y, low) => px(y) == px(low) && [0, 3].includes(mod(px(t) + 400, 4))
const cloud = (y, low, top) => pick(C, y > top - 0.5 ? 0 : y < low + 1 ? 3 : 1)

// ---------------------------------------------------------------- the collar
for (const s of [-1, 1]) {
	const d = garb.side(s)
	const [x0, x1] = span(s, 0.75, 4.3)
	kit.box(body, 'collar_front_' + d.tag, [x0, COLLAR, -2.7], [x1, TOP, -2.4], (face, x, y, z) => {
		if (face != 'front') return pick(C, face == 'up' ? 0 : 4)
		return scallop(Math.abs(x), y, COLLAR) ? null : cloud(y, COLLAR, TOP)
	}, ['front', d.inner, d.outer, 'up'])
	const [p0, p1] = span(s, 1.75, 3.75)
	kit.box(body, 'collar_puff_' + d.tag, [p0, 20.75, -3], [p1, 23.25, -2.7],
		(face, x, y, z) => pick(C, face == 'up' ? 0 : face == 'down' ? 4 : y > 22.75 ? 0 : y < 21.25 ? 2 : 1), ['front', 'right', 'left', 'up', 'down'])
	// the bank of cloud on the shoulder: a cap over the bare arm, scalloped below, and a puff on its outer side
	const cap = kit.bone(`tentoken_collar_arm_${d.tag}`, [s * 5, 22, 0], garb.root(d.Name + 'Arm'))
	const [c0, c1] = span(s, 3.6, 8.5)
	kit.box(cap, 'cap', [c0, 20.5, -2.6], [c1, 24.5, 2.6], (face, x, y, z) => {
		if (face == 'up') return pick(C, 0)
		if (face == d.inner) return pick(C, 4)
		const t = face == d.outer ? z + 0.5 : Math.abs(x)
		return scallop(t, y, 20.5) ? null : cloud(y, 20.5, 24.5)
	}, ['front', 'back', d.outer, d.inner, 'up'])
	const [q0, q1] = span(s, 8.5, 8.85)
	kit.box(cap, 'puff', [q0, 21.5, -1.5], [q1, 23.75, 1.5],
		(face, x, y, z) => pick(C, face == 'up' ? 0 : face == 'down' ? 4 : y > 23.25 ? 0 : y < 22 ? 2 : 1), [d.outer, 'front', 'back', 'up', 'down'])
}
// behind, the collar is as thick as the gap to the cape, which hangs clear of a hakama's back (3.31)
kit.box(body, 'collar_back', [-4.3, COLLAR, 2.4], [4.3, TOP, 3.4], (face, x, y, z) => {
	if (face == 'up') return pick(C, 0)
	if (face == 'down') return pick(C, 4)
	return cloud(y, COLLAR, TOP)
}, ['back', 'right', 'left', 'up', 'down'])

// ---------------------------------------------------------------- the cape
const WIDE = [4.3, 4.4, 5]                        // half width of each length: narrow beside the arms, wider under the hands
const LOW = 4.5, BANK = 2                         // the hem; how high the bank of cloud stands on it
garb.hang(body, 'tentoken_cloak', [[24, 17.5], [17.5, 11], [11, LOW]], 3.45, (bone, y1, y0, k, d) => {
	const w = WIDE[k], last = k == 2
	const zi = 3.45 + d, zo = 3.7 + d
	kit.box(bone, 'cape', [-w, y0, zi], [w, y1, zo], (face, x, y, z) => {
		if (face == 'up') return pick(S, 1)
		if (face == 'down') return pick(C, 4)
		if (face != 'back') return last && y < LOW + BANK ? pick(C, 3) : pick(S, 4)
		if (last) {
			const c = mod(px(x) + 400, 6)
			if (scallop(x + 1, y, LOW)) return null
			if (y < LOW + BANK) return pick(C, y < LOW + 1 ? 3 : 1)
			if (y < LOW + BANK + 1 && c < 4) return pick(C, c == 0 || c == 3 ? 1 : 0)       // the tops of the puffs
			if (y < LOW + BANK + 1.5 && (c == 1 || c == 2)) return pick(C, 0)
		}
		return pick(S, k == 0 && y > 23.5 ? 1 : 2 - fold(x + 1.5, 8, 3) + (px(x) == 0 || px(x) == -1 ? 1 : 0))   // light streaks, a seam
	}, ['back', 'front', 'right', 'left', 'up'].concat(last ? ['down'] : []))
	if (last) {
		for (const cx of [-3.5, 0, 3.5]) {
			kit.box(bone, 'puff', [cx - 1.25, LOW + 0.5, zo], [cx + 1.25, LOW + 2.25, zo + 0.3],
				(face, x, y, z) => pick(C, face == 'up' ? 0 : face == 'down' ? 4 : y > LOW + 1.75 ? 0 : y < LOW + 1 ? 2 : 1), ['back', 'right', 'left', 'up', 'down'])
		}
	}
})
return await kit.finish(here, o.pictures && path.resolve(String(o.pictures)))
