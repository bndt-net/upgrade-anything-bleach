// The bamboo drying rack, built in Blockbench (GeckoBench). Replaces the model tools/persimmon_data.py used to write
// (that script now leaves models/block/drying_rack.json alone; it still writes the blockstate).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\blocks\blockbench\drying_rack.js -- [--pictures <folder>]
//
// Two bamboo A-frames, each two culms crossing under the ridge pole and lashed there with hemp, a brace tied across
// each frame half way up, a low rail tied along both sides, and four hanging cords with a wooden toggle where the
// goods hang. The cords stay at x 3.5, 6.5, 9.5 and 12.5 and the toggles just above y 9.5 (HOOK_X and HANG_Y in
// goods/client/DryingRackRenderer), and nothing leaves DryingRackBlock's shape by more than a pixel. Drawn facing
// north (the frames stand across z); the blockstate turns it.
const path = require('node:path')
const kit = require(path.join(path.resolve('ModSource/tools/models/blocks/blockbench'), 'blockkit.js'))(bb)
const o = kit.options(args)

const B = (name) => 'bleachmod:block/' + name
await kit.start('drying_rack', {
	bamboo: B('drying_rack_bamboo'), end: B('drying_rack_bamboo_end'), lashing: B('drying_rack_lashing'), cord: B('drying_rack_rope'),
}, { ao: false, particle: 'bamboo' })

const LEAN = 22.5, CROSS = 13.4, POLE = [13.55, 15.05], HOOKS = [3.5, 6.5, 9.5, 12.5]
const tan = Math.tan(LEAN * Math.PI / 180), cos = Math.cos(LEAN * Math.PI / 180)
const r = (v) => Math.round(v * 1000) / 1000
/** A bamboo culm along an axis: the culm runs up the texture's columns, its cut ends show the end grain. */
function culm(name, from, to, along, opts) {
	const d = [to[0] - from[0], to[1] - from[1], to[2] - from[2]]
	const len = Math.min(16, d['xyz'.indexOf(along)])
	const side = (w, rot) => ({ t: 'bamboo', uv: [0, 0, r(Math.min(w, 16)), r(len)], ...(rot ? { rot } : {}) })
	const faces = {}
	if (along == 'y') Object.assign(faces, { north: side(d[0]), south: side(d[0]), east: side(d[2]), west: side(d[2]), up: 'end', down: 'end' })
	if (along == 'x') Object.assign(faces, { north: side(d[1], 90), south: side(d[1], 90), up: side(d[2], 90), down: side(d[2], 90), east: 'end', west: 'end' })
	if (along == 'z') Object.assign(faces, { east: side(d[1], 90), west: side(d[1], 90), up: side(d[0]), down: side(d[0]), north: 'end', south: 'end' })
	for (const f of ['up', 'down', 'north', 'south', 'east', 'west']) if (faces[f] == 'end') faces[f] = { t: 'end', uv: [0, 0, 2, 2] }
	kit.box(name, from.map(r), to.map(r), faces, opts)
}
const tie = (name, from, to, tex = 'lashing') => kit.box(name, from.map(r), to.map(r), { all: { t: tex, uv: [0, 0, 4, 4] } }, { cull: false })

const below = CROSS / cos, above = (15.9 - CROSS) / cos
for (const [xo, xm, xi] of [[0.25, 1.5, 2.75], [15.75, 14.5, 13.25]]) {
	const [a0, a1] = [Math.min(xo, xm), Math.max(xo, xm)], [b0, b1] = [Math.min(xm, xi), Math.max(xm, xi)]
	const left = Math.min(a0, b0), right = Math.max(a1, b1), mid = (left + right) / 2
	// the two legs stand side by side and lean opposite ways, crossing under the pole
	for (const [[x0, x1], angle] of [[[a0, a1], LEAN], [[b0, b1], -LEAN]]) {
		culm('leg', [x0, CROSS - below, 7.25], [x1, CROSS + above, 8.75], 'y', { rot: { axis: 'x', angle, origin: [r((x0 + x1) / 2), CROSS, 8] } })
	}
	tie('crossing_lashing', [left - 0.15, CROSS - 0.9, 7.0], [right + 0.15, CROSS + 0.5, 9.0])
	// a brace across the frame half way up, tied to both legs
	const y = 6, reach = (CROSS - y - 0.5) * tan
	culm('brace', [mid - 0.5, y, 8 - reach - 0.6], [mid + 0.5, y + 1, 8 + reach + 0.6], 'z')
	for (const s of [-1, 1]) tie('brace_tie', [left - 0.1, y - 0.25, 8 + s * reach - 0.7], [right + 0.1, y + 1.25, 8 + s * reach + 0.7])
}
culm('pole', [0, POLE[0], 7.25], [16, POLE[1], 8.75], 'x')
// a low rail along each side, tied to the legs at both ends
const railY = 2.2, railZ = (CROSS - (railY + 0.5)) * tan
for (const s of [-1, 1]) {
	const z = 8 + s * railZ
	culm('rail', [1.5, railY, z - 0.5], [14.5, railY + 1, z + 0.5], 'x')
	for (const x of [0.6, 13.4]) tie('rail_tie', [x, railY - 0.25, z - 0.7], [x + 2, railY + 1.25, z + 0.7])
}
// the hanging cords: a loop round the pole, the cord, a wooden toggle at its end
for (const hx of HOOKS) {
	tie('cord_loop', [hx - 0.5, POLE[0] - 0.2, 7.05], [hx + 0.5, POLE[1] + 0.2, 8.95], 'cord')
	kit.box('cord', [hx - 0.25, 11.1, 7.75], [hx + 0.25, POLE[0] - 0.2, 8.25], { all: { t: 'cord', uv: [0, 0, 1, 4] } })
	kit.box('toggle', [hx - 0.75, 10.4, 7.6], [hx + 0.75, 11.1, 8.4], { all: { t: 'end', uv: [0, 0, 2, 1] } })
}
return await kit.finish(o)
