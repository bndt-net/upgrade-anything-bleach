// The Crown of Hueco Mundo, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\armor\blockbench\crown_of_hueco_mundo.js [--pictures <folder>]
//
// A king's crown of Hollow bone that sits on top of the head: a band with a row of dark red studs, a lip that
// stands out over it, and points that step up from the lip, tallest at the front over a crimson stone, two
// jade stones beside it. The band and lip are each one box whose top and bottom are open rings.
const path = require('node:path'), fs = require('node:fs')
const o = bb.parseArgs(args, { value: ['pictures'] })
const here = path.resolve('ModSource/tools/models/armor/blockbench')
if (!fs.existsSync(path.join(here, 'kit.js'))) bb.fail('Run this from the project folder (the one that holds ModSource).')
const kit = require(path.join(here, 'kit.js'))(bb)
const garb = require(path.join(here, 'garb.js'))(kit)
const plate = require(path.join(here, 'plate.js'))(kit, garb)
const pal = require(path.join(here, 'palettes.js'))
const { pick, px, mod } = garb
const B = pal.BONE, RED = pal.CRIMSON, JADE = pal.JADE

kit.start('crown_of_hueco_mundo', 128, 128)
const crown = kit.bone('crown_of_hueco_mundo', [0, 24, 0], garb.root('Head'))
const reach = (x, z) => Math.max(Math.abs(x), Math.abs(z))

// the head is 24..32, its second skin layer 0.5 off it: the band stands 0.5 clear of that
const BAND = 5.0, LIP = 5.25, INNER = 4.6
plate.plate(crown, 'band', [-BAND, 30.75, -BAND], [BAND, 32.75, BAND], B, {
	seen: ['front', 'back', 'right', 'left', 'down'],
	mark: (face, x, y, z) => {
		if (face == 'down') return reach(x, z) < INNER ? null : pick(B, 4)
		const t = face == 'front' || face == 'back' ? x : z
		if (y < 31.25) return pick(B, 4)
		// a dark red stud every 2.5 units, a diamond 3 pixels across
		const c = mod(px(t) + 2, 5), r = px(y) - px(31.75)
		if (c >= 1 && c <= 3 && Math.abs(c - 2) + Math.abs(r) <= 1) return pick(RED, Math.abs(c - 2) + Math.abs(r) == 0 ? 3 : 4)
		return pick(B, y > 32.25 ? 2 : 3)
	},
})
plate.plate(crown, 'lip', [-LIP, 32.6, -LIP], [LIP, 33.25, LIP], B, {
	base: 1,
	mark: (face, x, y, z) => {
		if (face == 'up') return reach(x, z) < INNER ? null : pick(B, reach(x, z) > LIP - 0.5 ? 0 : 1)
		if (face == 'down') return reach(x, z) < BAND ? null : pick(B, 3)
		return pick(B, 1)
	},
})
/** A stone set in the band: a light pixel at the top left, darker to the bottom right. */
function stone(name, cx, cy, size, P) {
	const h = size / 2
	plate.plate(crown, name, [cx - h, cy - h, -5.4], [cx + h, cy + h, -4.9], P, {
		seen: ['front', 'right', 'left', 'up', 'down'],
		mark: (face, x, y, z) => {
			if (face != 'front') return pick(P, 3)
			const i = px(x - (cx - h)), j = px(cy + h - y)
			return pick(P, i + j == 0 ? 0 : i + j <= 1 ? 1 : i + j >= 3 ? 3 : 2)
		},
	})
}
stone('stone_crimson', 0, 31.75, 1.5, RED)
stone('stone_jade_r', -3.0, 31.75, 1.0, JADE)
stone('stone_jade_l', 3.0, 31.75, 1.0, JADE)

// the points, from the lip up
plate.stack(crown, 'point_front', [
	[[-1.0, 33.0, -5.15], [1.0, 34.75, -4.35]],
	[[-0.65, 34.5, -5.0], [0.65, 36.5, -4.5]],
	[[-0.35, 36.25, -4.9], [0.35, 37.75, -4.6]],
], B, { base: (k) => [2, 1, 0][k], seen: ['front', 'back', 'right', 'left', 'up'] })
plate.stack(crown, 'point_back', [
	[[-0.75, 33.0, 4.4], [0.75, 34.5, 5.15]],
	[[-0.4, 34.25, 4.55], [0.4, 35.75, 5.0]],
], B, { base: (k) => 2 - k, seen: ['front', 'back', 'right', 'left', 'up'] })
for (const s of [-1, 1]) {
	const d = garb.side(s)
	plate.stack(crown, `point_front_${d.tag}`, plate.mirror(s, [
		[[2.5, 33.0, -5.1], [4.0, 34.5, -4.4]],
		[[2.85, 34.25, -4.95], [3.65, 35.75, -4.55]],
		[[3.05, 35.5, -4.85], [3.45, 36.5, -4.65]],
	]), B, { base: (k) => [2, 1, 0][k], seen: ['front', 'back', 'right', 'left', 'up'] })
	plate.stack(crown, `point_side_${d.tag}`, plate.mirror(s, [
		[[4.4, 33.0, -1.75], [5.15, 34.25, -0.25]],
		[[4.55, 34.0, -1.4], [5.0, 35.25, -0.6]],
	]), B, { base: (k) => 2 - k, seen: ['front', 'back', 'right', 'left', 'up'] })
	plate.stack(crown, `point_back_${d.tag}`, plate.mirror(s, [
		[[2.75, 33.0, 4.4], [3.75, 34.0, 5.1]],
		[[3.0, 33.75, 4.55], [3.5, 34.75, 4.95]],
	]), B, { base: (k) => 2 - k, seen: ['front', 'back', 'right', 'left', 'up'] })
}
return await kit.finish(here, o.pictures && path.resolve(String(o.pictures)))
