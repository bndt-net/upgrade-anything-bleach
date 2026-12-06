// The Shrine of Surrender once it is built (consecrated), as one animated GeckoLib model, made in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\blocks\blockbench\surrender_shrine.js
//
// Writes geckolib/models/block/surrender_shrine.geo.json, geckolib/animations/block/surrender_shrine.animation.json
// and textures/block/surrender_shrine.png (+ _glowmask). It is drawn over the blocks of a complete shrine
// (combat/SurrenderShrine: the altar at the origin facing south, the incense burner and the meditation mat in front of
// it, four vermilion pillars with spirit lanterns at the corners of a 5 x 5 stone floor):
//   * a torii tie beam (nuki) between the two back pillars with a black plaque and a glowing sigil behind the altar;
//   * shimenawa ropes along the two sides and the front, sagging between the pillars, with shide on the sides;
//   * a ring of eight paper talismans (ofuda) slowly circling above the sword on the altar;
//   * a circle of pale light round the mat and a path of light from the mat to the altar;
//   * the chain of the soul's bond, from the sword to the kneeling player's chest, shown only during the ritual
//     (SurrenderAltarRenderer hides the bone `chain` otherwise), where it breaks link by link.
// Coordinates: see geokit.js (world pixels; the origin is the middle of the bottom of the altar; the floor's top is
// y 0; +Z south, toward the mat at block z 2).
//
// Animations (each on bones the others leave alone):
//   idle      loop, 16 s   talismans circle and bob, shide sway, the light circle breathes
//   ritual    10 s         the chain's links fade from the sword end one by one, the talismans speed up
//   sever     1.5 s        the talismans burst outward and come back, the sigil flares
//   assemble  3 s          the light, beam, ropes and talismans appear when the shrine is completed
const path = require('node:path')
const here = path.resolve('ModSource/tools/models/blocks/blockbench')
const geo = require(path.join(here, 'geokit.js'))(bb)
const assets = path.resolve(here, '../../../../src/main/resources/assets/bleachmod')

geo.start('surrender_shrine', 512, 256)
const tex = (n) => path.join(assets, 'textures', 'block', n + '.png')
const mul = (c, f) => [Math.min(255, c[0] * f), Math.min(255, c[1] * f), Math.min(255, c[2] * f), c[3] ?? 255]
const VERMILION = geo.sample(await geo.image(tex('vermilion_planks')))
const LACQUER = geo.sample(await geo.image(tex('black_lacquer_planks')))
const GOLD = geo.sample(await geo.image(tex('gold_leaf_trim')))
const STRAW = (f, x, y, z) => ['#e8d89a', '#d2bd76', '#ad9550'][Math.floor(x + z + y * 2 + 64) % 4 == 0 ? 2 : Math.floor(x + z + y + 64) % 4 < 2 ? 0 : 1]
const PAPER = (f, x, y, z) => (f == 'front' || f == 'back' || f == 'right' || f == 'left' ? (Math.floor(y) % 3 == 0 ? '#d8d6cc' : '#f6f4ec') : '#c8c6bc')
const LIGHT = () => ({ c: [255, 238, 190, 255], glow: true })
const SOFT = () => ({ c: [224, 200, 140, 255], glow: true })
const SPECTRAL = (f, x, y, z) => ({ c: (Math.floor(x + y + z) % 3 == 0) ? [255, 255, 255, 255] : [170, 226, 255, 255], glow: true })

/** A box with a crisp painted bevel: top row lit, bottom row and side columns shaded (on faces 3 px or more). */
function part(bone, name, lo, hi, mat, seen) {
	const paint = (face, x, y, z) => {
		let c = mat(face, x, y, z)
		if (!c || (typeof c == 'object' && !Array.isArray(c))) return c
		if (typeof c == 'string') c = [parseInt(c.slice(1, 3), 16), parseInt(c.slice(3, 5), 16), parseInt(c.slice(5, 7), 16), 255]
		const flat = face == 'up' || face == 'down', across = face == 'front' || face == 'back'
		const u = flat || across ? x : z, u0 = flat || across ? lo[0] : lo[2], u1 = flat || across ? hi[0] : hi[2]
		const v = flat ? z : y, v0 = flat ? lo[2] : lo[1], v1 = flat ? hi[2] : hi[1]
		if (u1 - u0 < 3 || v1 - v0 < 3) return c
		if (v > v1 - 1) return mul(c, flat ? 0.8 : 1.2)
		if (v < v0 + 1) return mul(c, flat ? 1.15 : 0.7)
		if (u < u0 + 1 || u > u1 - 1) return mul(c, 0.85)
		return c
	}
	return geo.box(bone, name, lo, hi, paint, seen)
}
const root = geo.bone('surrender_shrine', [0, 0, 0])
const asm = (name, pivot, parent) => geo.bone('asm_' + name, pivot, parent || root)

// ---------------------------------------------------------------- the torii beam and the plaque behind the altar
const BACK = -16                                                      // the back pillars' middle line
const torii = asm('torii', [0, 24, BACK])
part(torii, 'nuki', [-24, 22, BACK - 2], [24, 26, BACK + 2], VERMILION)
for (const x of [-24, 24]) part(torii, 'wedge', [x - 1.5, 21, BACK - 2.5], [x + 1.5, 27, BACK + 2.5], LACQUER)
const plaque = geo.bone('plaque', [0, 22, BACK], torii)
part(plaque, 'plaque_hanger', [-0.5, 19, BACK - 0.5], [0.5, 22, BACK + 0.5], LACQUER)
part(plaque, 'plaque_frame', [-6, 8, BACK - 1], [6, 19, BACK + 1], GOLD)
part(plaque, 'plaque', [-5, 9, BACK - 1.25], [5, 18, BACK + 1.25], LACQUER)
// the sigil: a sword laid down inside a broken circle, cut in light on the plaque's south face
const sigil = geo.bone('sigil', [0, 13.5, BACK + 1.3], plaque)
const SIGIL = [
	'..####..',
	'.#....#.',
	'#......#',
	'#.####.#',
	'#......#',
	'.#....#.',
	'..#..#..',
]
SIGIL.forEach((row, j) => [...row].forEach((c, i) => {
	if (c != '#') return
	const x = -4 + i, y = 17 - j
	geo.box(sigil, 'sigil_px', [x, y - 1, BACK + 1.25], [x + 1, y, BACK + 1.45], LIGHT, ['back'])
}))

// ---------------------------------------------------------------- shimenawa: the two sides and the front
const ropes = asm('ropes', [0, 30, 16])
function rope(name, from, to, sagDepth, shide) {
	// from / to: [x, y, z]; the rope sags by sagDepth in the middle; drawn as straight pieces
	const N = 6, pts = []
	for (let i = 0; i <= N; i++) {
		const t = i / N
		pts.push([from[0] + (to[0] - from[0]) * t, from[1] + (to[1] - from[1]) * t - sagDepth * 4 * t * (1 - t), from[2] + (to[2] - from[2]) * t])
	}
	const along = Math.abs(to[0] - from[0]) > Math.abs(to[2] - from[2]) ? 'x' : 'z'
	for (let i = 0; i < N; i++) {
		const [a, b] = [pts[i], pts[i + 1]]
		const run = along == 'x' ? b[0] - a[0] : b[2] - a[2], rise = b[1] - a[1]
		const len = Math.hypot(run, rise), ang = Math.atan2(rise, run) * 180 / Math.PI
		const seg = geo.bone(`${name}_${i}`, a, ropes, along == 'x' ? [0, 0, ang] : [-ang, 0, 0])
		if (along == 'x') geo.box(seg, 'rope', [a[0] - 0.5, a[1] - 1.5, a[2] - 1.5], [a[0] + len + 0.5, a[1] + 1.5, a[2] + 1.5], STRAW)
		else geo.box(seg, 'rope', [a[0] - 1.5, a[1] - 1.5, a[2] - 0.5], [a[0] + 1.5, a[1] + 1.5, a[2] + len + 0.5], STRAW)
	}
	if (!shide) return
	for (const t of [0.3, 0.7]) {
		const i = Math.floor(t * N), k = t * N - i
		const p = pts[i].map((v, n) => v + (pts[i + 1][n] - v) * k)
		const s = geo.bone(`${name}_shide_${t * 10}`, [p[0], p[1] - 1.5, p[2]], ropes)
		let top = p[1] - 1.5
		for (let step = 0; step < 4; step++) {
			const off = (step % 2) * 1.5
			if (along == 'z') geo.box(s, 'shide', [p[0] - 0.25, top - 3, p[2] - 1.25 + off], [p[0] + 0.25, top, p[2] + 1.25 + off], PAPER)
			else geo.box(s, 'shide', [p[0] - 1.25 + off, top - 3, p[2] - 0.25], [p[0] + 1.25 + off, top, p[2] + 0.25], PAPER)
			top -= 3
		}
	}
}
for (const s of [-1, 1]) {
	rope(`rope_side_${s < 0 ? 'w' : 'e'}`, [s * 32, 30, -8], [s * 32, 30, 40], 4, true)
	geo.box(ropes, 'knot', [s * 32 - 2.5, 27, -10.5], [s * 32 + 2.5, 32, -6], STRAW)
	geo.box(ropes, 'knot', [s * 32 - 2.5, 27, 38], [s * 32 + 2.5, 32, 42.5], STRAW)
}
rope('rope_front', [-24, 31, 48], [24, 31, 48], 3, false)

// ---------------------------------------------------------------- the talismans circling above the sword
const OY = 26, OR = 9
const ofuda = asm('ofuda', [0, OY, 0])
const rush = geo.bone('ofuda_rush', [0, OY, 0], ofuda)               // ritual: faster
const burst = geo.bone('ofuda_burst', [0, OY, 0], rush)              // sever: out and back
const spin = geo.bone('ofuda_spin', [0, OY, 0], burst)               // idle: slow circling
const SEAL = (f, x, y, z) => {
	if (f != 'right' && f != 'left' && f != 'front' && f != 'back') return '#d8d4c4'
	const v = Math.floor(OY + 3.5 - y)                                 // rows from the top of the strip
	if (v == 1 || v == 5) return '#b02020'                              // two red seal bars
	if (v == 3) return '#2a1c1c'                                        // an ink stroke
	return '#f4f0e2'
}
for (let k = 0; k < 8; k++) {
	const slot = geo.bone(`ofuda_slot_${k}`, [0, OY, 0], spin, [0, k * 45, 0])
	const bob = geo.bone(`ofuda_${k}`, [0, OY, OR], slot)
	geo.box(bob, 'ofuda', [-1.25, OY - 3.5, OR - 0.15], [1.25, OY + 3.5, OR + 0.15], SEAL)
}

// ---------------------------------------------------------------- light on the floor: a circle round the mat and a path to the altar
const MAT = 40
const light = asm('light', [0, 0, MAT])
const breathe = geo.bone('light_breathe', [0, 0, MAT], light)
for (let k = 0; k < 12; k++) {
	const seg = geo.bone(`light_ring_${k}`, [0, 0, MAT], breathe, [0, k * 30, 0])
	geo.box(seg, 'ring', [-2.6, 0, MAT + 9.25], [2.6, 0.3, MAT + 10.25], LIGHT, ['up'])
	if (k % 3 == 0) geo.box(seg, 'mark', [-0.75, 0, MAT + 6.5], [0.75, 0.3, MAT + 8], SOFT, ['up'])
}
geo.box(light, 'path', [-1, 0, 9], [1, 0.3, MAT - 10.25], SOFT, ['up'])

// ---------------------------------------------------------------- the chain of the bond: sword (on the rest) to the kneeling chest
const C0 = [0, 12, 1], C1 = [0, 17, 34]
const chainLen = Math.hypot(C1[1] - C0[1], C1[2] - C0[2]), chainPitch = Math.atan2(C1[1] - C0[1], C1[2] - C0[2]) * 180 / Math.PI
const chain = geo.bone('chain', C0, root)
const tilt = geo.bone('chain_tilt', C0, chain, [-chainPitch, 0, 0])
const LINKS = 9, step = chainLen / LINKS
for (let k = 0; k < LINKS; k++) {
	const z0 = C0[2] + k * step, mid = z0 + step / 2
	const link = geo.bone(`link_${k}`, [0, C0[1], mid], tilt)
	const L = step / 2 + 0.6, W = 1.4, T = 0.4                         // half length, half width, half thickness
	if (k % 2 == 0) {                                                  // a link standing up (in the y-z plane)
		geo.box(link, 'link', [-T, C0[1] + W - T * 2, mid - L], [T, C0[1] + W, mid + L], SPECTRAL)
		geo.box(link, 'link', [-T, C0[1] - W, mid - L], [T, C0[1] - W + T * 2, mid + L], SPECTRAL)
		geo.box(link, 'link', [-T, C0[1] - W, mid - L], [T, C0[1] + W, mid - L + T * 2], SPECTRAL)
		geo.box(link, 'link', [-T, C0[1] - W, mid + L - T * 2], [T, C0[1] + W, mid + L], SPECTRAL)
	} else {                                                           // a link lying flat (in the x-z plane)
		geo.box(link, 'link', [W - T * 2, C0[1] - T, mid - L], [W, C0[1] + T, mid + L], SPECTRAL)
		geo.box(link, 'link', [-W, C0[1] - T, mid - L], [-W + T * 2, C0[1] + T, mid + L], SPECTRAL)
		geo.box(link, 'link', [-W, C0[1] - T, mid - L], [W, C0[1] + T, mid - L + T * 2], SPECTRAL)
		geo.box(link, 'link', [-W, C0[1] - T, mid + L - T * 2], [W, C0[1] + T, mid + L], SPECTRAL)
	}
}

// ================================================================ animations
// Bedrock animation files turn x and y the other way from Blockbench and count x the other way; R and P convert.
const R = (x, y, z) => [-x || 0, -y || 0, z || 0], P = (x, y, z) => [-x || 0, y || 0, z || 0]
const key = (v, easing) => (easing ? { vector: v, easing } : { vector: v })
const t = (s) => String(Math.round(s * 1000) / 1000)
const LOOP = 16
const idle = {}, ritual = {}, sever = {}, assemble = {}
const wave = (period, amp, make) => {
	const out = {}
	for (let i = 0; i * period / 2 <= LOOP + 1e-6; i++) out[t(i * period / 2)] = key(make(i % 2 ? amp : -amp), i ? 'easeInOutSine' : undefined)
	return out
}
idle.ofuda_spin = { rotation: { '0': key(R(0, 0, 0)), [t(LOOP)]: key(R(0, 360, 0)) } }
for (let k = 0; k < 8; k++) {
	const out = {}
	for (let i = 0; i * 2 <= LOOP + 1e-6; i++) out[t(i * 2)] = key(P(0, (i + k) % 2 ? 0.8 : -0.8, 0), i ? 'easeInOutSine' : undefined)
	idle[`ofuda_${k}`] = { position: out }
}
for (const name of ['rope_side_w_shide_3', 'rope_side_w_shide_7', 'rope_side_e_shide_3', 'rope_side_e_shide_7']) {
	idle[name] = { rotation: wave(4, 6, (a) => R(0, 0, name.includes('_w_') ? a : -a)) }
}
idle.light_breathe = { scale: wave(4, 0.03, (a) => [1 + a, 1, 1 + a]) }

const RITUAL = 10
ritual.ofuda_rush = { rotation: { '0': key(R(0, 0, 0)), [t(RITUAL)]: key(R(0, 1080, 0), 'easeInQuad') } }
for (let k = 0; k < LINKS; k++) {                                     // the bond breaks from the sword toward the kneeler
	const at = 1 + k * (RITUAL - 1.5) / (LINKS - 1)
	ritual[`link_${k}`] = { scale: { '0': key([1, 1, 1]), [t(at - 0.25)]: key([1, 1, 1]), [t(at)]: key([1.35, 1.35, 1.35], 'easeOutQuad'), [t(at + 0.2)]: key([0, 0, 0], 'easeInQuad') } }
}
sever.ofuda_burst = { scale: { '0': key([1, 1, 1]), '0.25': key([2.2, 1.4, 2.2], 'easeOutQuad'), '0.9': key([0.001, 0.001, 0.001], 'easeInQuad'), '1.1': key([0.001, 0.001, 0.001]), '1.5': key([1, 1, 1], 'easeOutCubic') } }
sever.sigil = { scale: { '0': key([1, 1, 1]), '0.2': key([1.5, 1.5, 1]), '1.5': key([1, 1, 1], 'easeInOutSine') } }

const grow = (bone, from, to, axes) => {
	const start = [1, 1, 1], over = [1, 1, 1]
	for (const a of axes || [0, 1, 2]) { start[a] = 0.001; over[a] = 1.08 }
	const scale = {}
	if (from > 0) { scale['0'] = key([0, 0, 0]); scale[t(from - 0.01)] = key([0, 0, 0]) }
	scale[t(from)] = key(start)
	scale[t(to)] = key(over, 'easeOutCubic')
	scale[t(to + 0.15)] = key([1, 1, 1], 'easeInOutSine')
	assemble[bone] = { scale }
}
grow('asm_light', 0, 0.6, [0, 2])
grow('asm_torii', 0.5, 1.1, [0])
grow('plaque', 1.0, 1.4, [1])
grow('asm_ropes', 1.2, 1.9, [0, 2])
grow('asm_ofuda', 1.8, 2.6)

const animations = {
	format_version: '1.8.0',
	animations: {
		idle: { loop: true, animation_length: LOOP, bones: idle },
		ritual: { animation_length: RITUAL, bones: ritual },
		sever: { animation_length: 1.5, bones: sever },
		assemble: { animation_length: 2.75, bones: assemble },
	},
}
return await geo.finish(here, assets, animations)
