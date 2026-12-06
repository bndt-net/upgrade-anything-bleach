// The Great Forge once it is built (the Heart kindled), as one animated GeckoLib model, made in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\blocks\blockbench\great_forge.js
//
// Writes geckolib/models/block/great_forge.geo.json, geckolib/animations/block/great_forge.animation.json and
// textures/block/great_forge.png (+ _glowmask). It is drawn over the blocks of a complete forge, not instead of them,
// and turns the loose stations into one working machine:
//   * a drop hammer: a gantry of two posts north and south of the anvil, a crosshead over it, and a spirit steel ram
//     that hangs over the anvil and falls with every hammer blow of the smith;
//   * a winch on the east side: a great cogwheel between the east pillars turning a pinion and a chain drum, the chain
//     running up to the crosshead;
//   * a soul core on top of the crosshead: three gimbal rings tumbling round a crystal, held by four rafters from the
//     pillars;
//   * a seal of soul light in the floor round the Heart, veins from it to the four pillars and up them to the
//     lanterns, with sparks of light travelling along them;
//   * the timber tie beams, the shimenawa with its shide, the iron flue with a banded, glowing chimney, and a rack of
//     smith's tools under the west beam.
// Coordinates: see geokit.js (world pixels; the origin is the middle of the bottom of the Heart; -Z is north, where
// GreatForge puts the hearth in rotation 0; the bellows are at x -1). Textures are sampled from the blocks' own, one
// pixel to a unit, so it sits with the blocks.
//
// Animations (all on bones nothing else moves, so the three controllers never fight):
//   idle      loop, 24 s   cogs, rings, crystal, seal, sparks, swaying shide and tools, the ram breathing
//   strike    0.75 s       the ram falls on the anvil and is hauled back; the core flares; the cogs jolt
//   assemble  3.9 s        everything grows out of the floor and the pillars, the core lights, the ram seals it
const path = require('node:path')
const here = path.resolve('ModSource/tools/models/blocks/blockbench')
const geo = require(path.join(here, 'geokit.js'))(bb)
const assets = path.resolve(here, '../../../../src/main/resources/assets/bleachmod')

geo.start('great_forge', 1024, 512)
const tex = (n) => path.join(assets, 'textures', 'block', n + '.png')

// ---------------------------------------------------------------- materials
const mul = (c, f) => [Math.min(255, c[0] * f), Math.min(255, c[1] * f), Math.min(255, c[2] * f), c[3] ?? 255]
const hash = (x, y, z) => {
	let h = Math.imul(Math.floor(x * 2) + 0x9e37, 73856093) ^ Math.imul(Math.floor(y * 2) + 77, 19349663) ^ Math.imul(Math.floor(z * 2) + 5, 83492791)
	h = Math.imul(h ^ (h >>> 13), 0x5bd1e995)
	return ((h ^ (h >>> 15)) >>> 0) / 4294967296
}
const WOOD = geo.sample(await geo.image(tex('quench_trough')))
const IRON = geo.sample(await geo.image(tex('forge_iron')))
const STEEL = geo.sample(await geo.image(tex('spirit_steel_block')))
const TIMBER = (...a) => mul(WOOD(...a), 0.74)                       // the darker, heavier wood of the machine
const GOLD = (f, x, y, z) => { const h = hash(x, y, z); return h < 0.22 ? [244, 216, 128, 255] : h < 0.78 ? [204, 164, 76, 255] : [146, 108, 44, 255] }
const CHAIN = (f, x, y, z) => (Math.floor(y / 1.5) % 2 == 0 ? [150, 156, 170, 255] : [58, 62, 74, 255])
const LIGHT = (f, x, y, z) => ({ c: hash(x, y, z) < 0.3 ? [236, 253, 255, 255] : [96, 220, 244, 255], glow: true })
const WHITE = () => ({ c: [240, 254, 255, 255], glow: true })
const STRAW = (f, x, y, z) => ['#e8d89a', '#d2bd76', '#ad9550'][Math.floor(x + y * 2 + 64) % 4 == 0 ? 2 : Math.floor(x + y + 64) % 4 < 2 ? 0 : 1]
const PAPER = (f, x, y, z) => (f == 'front' || f == 'back' ? (Math.floor(y) % 3 == 0 ? '#d8d6cc' : '#f6f4ec') : '#c8c6bc')

/**
 * A box with a crisp bevel painted on: on every face at least 3 pixels each way the top row is lit, the bottom row
 * shaded and the two side columns a little darker, so parts read as separate pieces. o.bevel false: plain.
 */
function part(bone, name, lo, hi, mat, o = {}) {
	const paint = (face, x, y, z) => {
		let c = mat(face, x, y, z)
		if (!c || o.bevel === false || (typeof c == 'object' && !Array.isArray(c))) return c
		if (typeof c == 'string') c = [parseInt(c.slice(1, 3), 16), parseInt(c.slice(3, 5), 16), parseInt(c.slice(5, 7), 16), 255]
		const flat = face == 'up' || face == 'down', across = face == 'front' || face == 'back'
		const u = flat || across ? x : z, u0 = flat || across ? lo[0] : lo[2], u1 = flat || across ? hi[0] : hi[2]
		const v = flat ? z : y, v0 = flat ? lo[2] : lo[1], v1 = flat ? hi[2] : hi[1]
		if (u1 - u0 < 3 || v1 - v0 < 3) return c
		if (v > v1 - 1) return mul(c, flat ? 0.78 : 1.22)
		if (v < v0 + 1) return mul(c, flat ? 1.16 : 0.68)
		if (u < u0 + 1 || u > u1 - 1) return mul(c, 0.84)
		return c
	}
	return geo.box(bone, name, lo, hi, paint, o.seen)
}
/** A flat plate with a pattern cut out of it: rows of text, '#' a pixel. Stands in the x-y plane (z thin) or the z-y plane. */
function emblem(bone, name, at, rows, mat, plane) {
	const h = rows.length, w = rows[0].length
	const lo = plane == 'zy' ? [at[0] - 0.15, at[1] - h / 2, at[2] - w / 2] : [at[0] - w / 2, at[1] - h / 2, at[2] - 0.15]
	const hi = plane == 'zy' ? [at[0] + 0.15, at[1] + h / 2, at[2] + w / 2] : [at[0] + w / 2, at[1] + h / 2, at[2] + 0.15]
	const paint = (face, x, y, z) => {
		const col = Math.floor((plane == 'zy' ? z - lo[2] : x - lo[0])), row = Math.floor(hi[1] - y)
		return rows[Math.min(h - 1, Math.max(0, row))][Math.min(w - 1, Math.max(0, col))] == '#' ? mat(face, x, y, z) : null
	}
	return geo.box(bone, name, lo, hi, paint, plane == 'zy' ? ['right', 'left'] : ['front', 'back'])
}
const DIAMOND = ['..#..', '.###.', '##.##', '.###.', '..#..']

const root = geo.bone('great_forge', [0, 0, 0])
/** A bone whose only job is to be grown or shown by the assemble animation. */
const asm = (name, pivot, parent) => geo.bone('asm_' + name, pivot, parent || root)

// ---------------------------------------------------------------- the seal in the floor and the veins to the pillars
const FLOOR = 16
const seal = asm('seal', [0, FLOOR, 0])
const sealOuter = geo.bone('seal_outer', [0, FLOOR, 0], seal)
for (let k = 0; k < 16; k++) {
	const seg = geo.bone(`seal_outer_${k}`, [0, FLOOR, 0], sealOuter, [0, k * 22.5, 0])
	geo.box(seg, 'ring', [-8, FLOOR, 39], [8, FLOOR + 0.4, 41], LIGHT, ['up'])
	if (k % 2 == 0) geo.box(seg, 'tick', [-1, FLOOR, 34.5], [1, FLOOR + 0.4, 39], LIGHT, ['up'])
}
const sealInner = geo.bone('seal_inner', [0, FLOOR, 0], seal)
for (let k = 0; k < 12; k++) {
	const seg = geo.bone(`seal_inner_${k}`, [0, FLOOR, 0], sealInner, [0, k * 30, 0])
	geo.box(seg, 'ring', [-6, FLOOR, 21], [6, FLOOR + 0.4, 22.5], LIGHT, ['up'])
	if (k % 3 == 0) geo.box(seg, 'dot', [-1.5, FLOOR, 26], [1.5, FLOOR + 0.4, 29], LIGHT, ['up'])
}
const veins = asm('veins', [0, FLOOR, 0])
const CORNER = 40 * Math.SQRT2                                        // a pillar's inner corner, measured along the diagonal
for (let k = 0; k < 4; k++) {
	const vein = geo.bone(`vein_${k}`, [0, FLOOR, 0], veins, [0, 45 + k * 90, 0])
	geo.box(vein, 'vein', [23, FLOOR, -0.75], [CORNER, FLOOR + 0.4, 0.75], LIGHT, ['up'])
	const inlay = geo.bone(`inlay_${k}`, [CORNER, FLOOR, 0], vein)
	geo.box(inlay, 'inlay', [CORNER - 0.45, FLOOR, -0.6], [CORNER + 0.6, 64, 0.6], LIGHT, ['left', 'front', 'back'])
	const spark = geo.bone(`spark_${k}`, [24, FLOOR + 0.8, 0], vein)
	geo.box(spark, 'spark', [22.5, FLOOR + 0.4, -1.25], [25.5, FLOOR + 1.3, 1.25], WHITE)
}

// ---------------------------------------------------------------- tie beams between the pillars, with knee braces
const Y0 = 54, Y1 = 62, HALF = 3
const beams = geo.bone('beams', [0, 0, 0], root)
for (const [side, s] of [['n', -1], ['s', 1]]) {
	const b = asm('beam_' + side, [0, 58, s * 48], beams)
	part(b, 'beam', [-40, Y0, s * 48 - HALF], [40, Y1, s * 48 + HALF], WOOD, { seen: ['front', 'back', 'up', 'down'] })
	for (const x of [-28, -12, 12, 28]) part(b, 'strap', [x - 1, Y0 - 0.5, s * 48 - HALF - 0.5], [x + 1, Y1 + 0.5, s * 48 + HALF + 0.5], IRON)
}
for (const [side, s] of [['w', -1], ['e', 1]]) {
	const b = asm('beam_' + side, [s * 48, 58, 0], beams)
	part(b, 'beam', [s * 48 - HALF, Y0, -40], [s * 48 + HALF, Y1, 40], WOOD, { seen: ['right', 'left', 'up', 'down'] })
	for (const z of [-28, -12, 12, 28]) part(b, 'strap', [s * 48 - HALF - 0.5, Y0 - 0.5, z - 1], [s * 48 + HALF + 0.5, Y1 + 0.5, z + 1], IRON)
}
for (const sx of [-1, 1]) for (const sz of [-1, 1]) {
	const tag = `${sx < 0 ? 'w' : 'e'}${sz < 0 ? 'n' : 's'}`
	const bx = geo.bone(`brace_x_${tag}`, [sx * 40, 46, sz * 48], beams, [0, 0, sx * 45])
	geo.box(bx, 'brace', [sx * 40 - 1.5, 46, sz * 48 - 1.5], [sx * 40 + 1.5, 58, sz * 48 + 1.5], WOOD)
	const bz = geo.bone(`brace_z_${tag}`, [sx * 48, 46, sz * 40], beams, [-sz * 45, 0, 0])
	geo.box(bz, 'brace', [sx * 48 - 1.5, 46, sz * 40 - 1.5], [sx * 48 + 1.5, 58, sz * 40 + 1.5], WOOD)
}

// ---------------------------------------------------------------- shimenawa on the south beam, shide hanging from it
const rope = asm('rope', [0, 58, 53], root)
const RZ = 48 + HALF + 2
const PTS = [[-40, 55], [-24, 51], [-8, 49.5], [8, 49.5], [24, 51], [40, 55]]
for (let i = 0; i < PTS.length - 1; i++) {
	const [xa, ya] = PTS[i], [xb, yb] = PTS[i + 1]
	const len = Math.hypot(xb - xa, yb - ya), ang = Math.atan2(yb - ya, xb - xa) * 180 / Math.PI
	const seg = geo.bone(`rope_${i}`, [xa, ya, RZ], rope, [0, 0, ang])
	geo.box(seg, 'rope', [xa - 0.5, ya - 1.75, RZ - 1.75], [xa + len + 0.5, ya + 1.75, RZ + 1.75], STRAW)
}
for (const x of [-40, 40]) geo.box(rope, 'knot', [x - 2.5, 52, RZ - 2.5], [x + 2.5, 58, RZ + 2.5], STRAW)
const sag = (x) => { for (let i = 0; i < PTS.length - 1; i++) if (x <= PTS[i + 1][0]) { const t = (x - PTS[i][0]) / (PTS[i + 1][0] - PTS[i][0]); return PTS[i][1] + t * (PTS[i + 1][1] - PTS[i][1]) } return PTS.at(-1)[1] }
const SHIDE = [-30, -12, 10, 28]
SHIDE.forEach((x0, n) => {
	let top = sag(x0 + 1) - 1.75
	const shide = geo.bone(`shide_${n}`, [x0 + 1.25, top, RZ], rope)
	for (let k = 0; k < 4; k++) {                                     // the zigzag: four steps, each shifted a pixel and a half
		const x = x0 + (k % 2) * 1.5
		geo.box(shide, 'shide', [x, top - 3, RZ - 0.25], [x + 2.5, top, RZ + 0.25], PAPER)
		top -= 3
	}
})

// ---------------------------------------------------------------- the flue (hearth hood to chimney) and the chimney's iron
const flue = asm('flue', [0, 32, -32], root)
const F = [-4, 4], FZ = [-36, -28]
part(flue, 'flue_north', [F[0], 32, FZ[0]], [F[1], 48, FZ[0] + 1], IRON)
part(flue, 'flue_south', [F[0], 32, FZ[1] - 1], [F[1], 48, FZ[1]], IRON)
part(flue, 'flue_west', [F[0], 32, FZ[0] + 1], [F[0] + 1, 48, FZ[1] - 1], IRON, { seen: ['right', 'left'] })
part(flue, 'flue_east', [F[1] - 1, 32, FZ[0] + 1], [F[1], 48, FZ[1] - 1], IRON, { seen: ['right', 'left'] })
for (const y of [35, 43]) part(flue, 'flue_band', [F[0] - 0.5, y, FZ[0] - 0.5], [F[1] + 0.5, y + 1.5, FZ[1] + 0.5], IRON)
part(flue, 'flue_skirt', [-5.5, 32, -37.5], [5.5, 33.5, -26.5], IRON)
part(flue, 'damper_rod', [F[1], 39.5, -32.5], [F[1] + 3, 40.5, -31.5], IRON)
part(flue, 'damper_handle', [F[1] + 3, 38, -33.5], [F[1] + 4, 42, -30.5], IRON)
for (const y of [50, 68, 86]) part(flue, 'chimney_band', [-8.6, y, -40.6], [8.6, y + 2.5, -23.4], IRON)
part(flue, 'chimney_rim', [-9.2, 93.5, -41.2], [9.2, 96, -22.8], IRON)
const VENT = ['#.#', '#.#', '#.#', '#.#', '#.#', '#.#']                // slits the soul fire shows through
for (const y of [61, 79]) {
	emblem(flue, 'vent_south', [0, y, -23.85], VENT.map((r) => r + '.#'), LIGHT, 'xy')
	emblem(flue, 'vent_north', [0, y, -40.15], VENT, LIGHT, 'xy')
	emblem(flue, 'vent_east', [8.15, y, -32], VENT, LIGHT, 'zy')
	emblem(flue, 'vent_west', [-8.15, y, -32], VENT, LIGHT, 'zy')
}

// ---------------------------------------------------------------- the drop hammer: gantry, crosshead, ram
const gantry = asm('gantry', [0, FLOOR, 0], root)
for (const s of [-1, 1]) {
	const z0 = s < 0 ? -14 : 10, z1 = z0 + 4                           // posts north and south of the anvil
	part(gantry, 'foot', [-4.5, FLOOR, z0 - 2.5], [4.5, FLOOR + 1.5, z1 + 2.5], IRON)
	part(gantry, 'post', [-2, FLOOR + 1.5, z0], [2, 70, z1], TIMBER)
	for (const y of [24, 44, 63]) part(gantry, 'post_strap', [-2.5, y, z0 - 0.5], [2.5, y + 2, z1 + 0.5], IRON)
	const inner = s < 0 ? z1 : z0 - 0.75
	part(gantry, 'rail', [-1, 28, inner], [1, 68, inner + 0.75], STEEL, { bevel: false })
	// a strut from the foot out to the post, east and west
	for (const e of [-1, 1]) {
		const st = geo.bone(`strut_${s < 0 ? 'n' : 's'}_${e < 0 ? 'w' : 'e'}`, [e * 2, 30, (z0 + z1) / 2], gantry, [0, 0, e * 28])
		geo.box(st, 'strut', [e * 2 - 0.75, 15.5, (z0 + z1) / 2 - 0.75], [e * 2 + 0.75, 30, (z0 + z1) / 2 + 0.75], IRON)
	}
}
part(gantry, 'crosshead', [-3, 70, -20], [3, 76, 17], TIMBER)
for (const [a, b] of [[-20.5, -17], [-4, 4], [14, 17.5]]) part(gantry, 'crosshead_strap', [-3.5, 69.5, a], [3.5, 76.5, b], IRON)
part(gantry, 'pulley', [-1.5, 64.5, -2.5], [1.5, 70, 2.5], IRON)
part(gantry, 'sheave', [3.5, 70.5, -20.5], [5.5, 75.5, -17.5], IRON)
part(gantry, 'pedestal', [-6, 76, -6], [6, 78, 6], STEEL)
part(gantry, 'pedestal_rim', [-4, 78, -4], [4, 79, 4], GOLD)

const ram = geo.bone('ram', [0, 53, 0], gantry)                       // strike moves this
const ramSeal = geo.bone('ram_seal', [0, 53, 0], ram)                 // the assemble animation's last blow
const ramBob = geo.bone('ram_bob', [0, 53, 0], ramSeal)               // idle breathing
part(ramBob, 'ram_body', [-7, 48, -8.5], [7, 58, 8.5], STEEL)
part(ramBob, 'ram_band_top', [-7.5, 56, -9], [7.5, 58.5, 9], IRON)
part(ramBob, 'ram_band_low', [-7.5, 47.5, -9], [7.5, 50, 9], IRON)
part(ramBob, 'ram_die', [-4, 43, -5], [4, 47.5, 5], IRON)
part(ramBob, 'ram_face', [-3, 42, -4], [3, 43, 4], STEEL)
part(ramBob, 'ram_shackle', [-1.25, 58.5, -1.25], [1.25, 60, 1.25], IRON)
geo.box(ramBob, 'ram_chain', [-0.75, 60, -0.75], [0.75, 77, 0.75], CHAIN)
emblem(ramBob, 'ram_mark_east', [7.2, 53, 0], DIAMOND, LIGHT, 'zy')
emblem(ramBob, 'ram_mark_west', [-7.2, 53, 0], DIAMOND, LIGHT, 'zy')

// ---------------------------------------------------------------- the crown: four rafters from the pillars to the crosshead
const crown = geo.bone('crown', [0, 0, 0], root)
const ARM_FROM = [CORNER, 60], ARM_TO = [7.5, 76.5]
const armLen = Math.hypot(ARM_FROM[0] - ARM_TO[0], ARM_TO[1] - ARM_FROM[1])
const armPitch = Math.atan2(ARM_TO[1] - ARM_FROM[1], ARM_FROM[0] - ARM_TO[0]) * 180 / Math.PI
for (let k = 0; k < 4; k++) {
	const yaw = geo.bone(`rafter_yaw_${k}`, [0, 0, 0], crown, [0, 45 + k * 90, 0])
	const shoe = asm(`shoe_${k}`, [CORNER, 60, 0], yaw)
	part(shoe, 'rafter_shoe', [CORNER - 3.5, 57, -2.5], [CORNER + 0.4, 63, 2.5], IRON)
	const arm = geo.bone(`rafter_${k}`, [ARM_FROM[0], ARM_FROM[1], 0], yaw, [0, 0, -armPitch])
	part(arm, 'rafter', [ARM_FROM[0] - armLen, ARM_FROM[1] - 1.5, -1.5], [ARM_FROM[0], ARM_FROM[1] + 1.5, 1.5], TIMBER)
	part(arm, 'rafter_band', [ARM_FROM[0] - armLen * 0.5 - 1, ARM_FROM[1] - 2, -2], [ARM_FROM[0] - armLen * 0.5 + 1, ARM_FROM[1] + 2, 2], IRON)
	part(arm, 'rafter_cap', [ARM_FROM[0] - armLen - 0.5, ARM_FROM[1] - 2, -2], [ARM_FROM[0] - armLen + 2, ARM_FROM[1] + 2, 2], GOLD)
}

// ---------------------------------------------------------------- the soul core: a crystal in three gimbal rings
const CY = 87.5
const core = asm('core', [0, CY, 0], root)
const pulse = geo.bone('core_pulse', [0, CY, 0], core)
const crystalBob = geo.bone('crystal_bob', [0, CY, 0], pulse)
const crystalSpin = geo.bone('crystal_spin', [0, CY, 0], crystalBob)
const tilt1 = geo.bone('crystal_tilt_a', [0, CY, 0], crystalSpin, [0, 0, 45])
const tilt2 = geo.bone('crystal_tilt_b', [0, CY, 0], tilt1, [35.26, 0, 0])
geo.box(tilt2, 'crystal', [-2, CY - 2, -2], [2, CY + 2, 2], (f, x, y, z) => ({ c: f == 'up' || f == 'right' || f == 'front' ? [240, 254, 255, 255] : hash(x, y, z) < 0.5 ? [150, 232, 250, 255] : [96, 220, 244, 255], glow: true }))
function ring(name, radius, axis, mat) {
	const spin = geo.bone(name, [0, CY, 0], pulse)
	const half = radius * Math.tan(Math.PI / 8) + 0.25, r0 = radius - 0.6, r1 = radius + 0.6
	for (let k = 0; k < 8; k++) {
		const rot = [0, 0, 0]
		rot[axis] = k * 45
		const seg = geo.bone(`${name}_${k}`, [0, CY, 0], spin, rot)
		const lo = axis == 2 ? [-half, CY + r0, -0.6] : axis == 1 ? [-half, CY - 0.6, r0] : [-0.6, CY + r0, -half]
		const hi = axis == 2 ? [half, CY + r1, 0.6] : axis == 1 ? [half, CY + 0.6, r1] : [0.6, CY + r1, half]
		geo.box(seg, 'ring', lo, hi, k % 2 == 0 ? mat : (f, x, y, z) => mul(mat(f, x, y, z), 0.82))
		if (k % 4 == 0) {                                               // a stud of light on the ring
			const radial = axis == 1 ? 2 : 1, mid = axis == 0 ? 2 : 0
			const slo = lo.map((v, i) => v - (i == axis ? 0.25 : i == radial ? 0.2 : 0)), shi = hi.map((v, i) => v + (i == axis ? 0.25 : i == radial ? 0.2 : 0))
			slo[mid] = -0.75; shi[mid] = 0.75
			geo.box(seg, 'stud', slo, shi, WHITE)
		}
	}
	return spin
}
ring('ring_a', 7.1, 2, GOLD)                                          // stands in the x-y plane, tumbles round y
ring('ring_b', 5.6, 1, STEEL)                                         // lies flat, tumbles round x
ring('ring_c', 4.1, 0, GOLD)                                          // stands in the z-y plane, tumbles round z

// ---------------------------------------------------------------- the winch on the east side: cogwheel, pinion, drum, chain
const engine = asm('engine', [46, FLOOR, 0], root)
const CX = 46, COG = [37, 0], PIN = [26, -19]                         // [y, z] of the two axles
function stand(bone, x0, x1, y, z) {
	part(bone, 'stand_foot', [x0 - 1.5, FLOOR, z - 4], [x1 + 1.5, FLOOR + 1.5, z + 4], IRON)
	part(bone, 'stand_post', [x0, FLOOR + 1.5, z - 2], [x1, y + 1, z + 2], TIMBER)
	part(bone, 'stand_bearing', [x0 - 0.5, y - 2.5, z - 2.5], [x1 + 0.5, y + 2.5, z + 2.5], IRON)
}
stand(engine, 38, 41, COG[0], COG[1]); stand(engine, 51, 54, COG[0], COG[1])
stand(engine, 26, 29, PIN[0], PIN[1]); stand(engine, 40.5, 42.5, PIN[0], PIN[1]); stand(engine, 51, 54, PIN[0], PIN[1])
function cog(name, y, z, teeth, rimIn, rimOut, tip, phase) {
	const kick = geo.bone(name + '_kick', [CX, y, z], engine)
	const wheel = geo.bone(name, [CX, y, z], kick)
	const step = 360 / teeth, half = rimOut * Math.tan(Math.PI / teeth) + 0.2
	for (let k = 0; k < teeth; k++) {
		const seg = geo.bone(`${name}_tooth_${k}`, [CX, y, z], wheel, [k * step + phase, 0, 0])
		part(seg, 'rim', [CX - 2, y + rimIn, z - half], [CX + 2, y + rimOut, z + half], IRON, { bevel: false })
		part(seg, 'tooth', [CX - 1.5, y + rimOut, z - 1.6], [CX + 1.5, y + tip, z + 1.6], k % 2 ? IRON : (...a) => mul(IRON(...a), 1.25), { bevel: false })
	}
	return wheel
}
const big = cog('cog', COG[0], COG[1], 12, 11.3, 13.5, 16, 0)
for (let k = 0; k < 3; k++) {
	const spoke = geo.bone(`cog_spoke_${k}`, [CX, COG[0], COG[1]], big, [k * 60, 0, 0])
	part(spoke, 'spoke', [CX - 1, COG[0] - 11.5, COG[1] - 1.25], [CX + 1, COG[0] + 11.5, COG[1] + 1.25], WOOD)
}
part(big, 'cog_hub', [CX - 2.75, COG[0] - 3.5, COG[1] - 3.5], [CX + 2.75, COG[0] + 3.5, COG[1] + 3.5], STEEL)
emblem(big, 'cog_mark_west', [CX - 2.95, COG[0], COG[1]], DIAMOND, LIGHT, 'zy')
emblem(big, 'cog_mark_east', [CX + 2.95, COG[0], COG[1]], DIAMOND, LIGHT, 'zy')
part(big, 'cog_axle', [37, COG[0] - 1, COG[1] - 1], [55, COG[0] + 1, COG[1] + 1], IRON, { bevel: false })
const pinion = cog('pinion', PIN[0], PIN[1], 6, 4.2, 6.1, 8.6, 30)
part(pinion, 'pinion_hub', [CX - 2.5, PIN[0] - 2.5, PIN[1] - 2.5], [CX + 2.5, PIN[0] + 2.5, PIN[1] + 2.5], STEEL)
part(pinion, 'pinion_axle', [25, PIN[0] - 1, PIN[1] - 1], [55, PIN[0] + 1, PIN[1] + 1], IRON, { bevel: false })
part(pinion, 'drum', [30.5, PIN[0] - 3, PIN[1] - 3], [39, PIN[0] + 3, PIN[1] + 3], (f, x, y, z) => (Math.floor(x / 1.5) % 2 ? [150, 156, 170, 255] : [58, 62, 74, 255]), { bevel: false })
for (const x of [29.5, 39]) part(pinion, 'drum_flange', [x, PIN[0] - 4.5, PIN[1] - 4.5], [x + 1, PIN[0] + 4.5, PIN[1] + 4.5], IRON)
// the chain from the drum up to the sheave on the crosshead
const C0 = [34.5, PIN[0] + 3], C1 = [4.5, 73]
const chainLen = Math.hypot(C1[0] - C0[0], C1[1] - C0[1]), chainLean = Math.atan2(C0[0] - C1[0], C1[1] - C0[1]) * 180 / Math.PI
const haul = geo.bone('haul_chain', [C0[0], C0[1], PIN[1]], root, [0, 0, chainLean])
geo.box(haul, 'chain', [C0[0] - 0.6, C0[1], PIN[1] - 0.6], [C0[0] + 0.6, C0[1] + chainLen, PIN[1] + 0.6], CHAIN)

// ---------------------------------------------------------------- the tool rack under the west beam
const tools = asm('tools', [-48, 54, 0], root)
part(tools, 'rack_rail', [-48.5, 50.5, -21], [-47.5, 51.5, 21], IRON, { bevel: false })
for (const z of [-20, 0, 20]) part(tools, 'rack_hanger', [-48.5, 51.5, z - 0.5], [-47.5, 54, z + 0.5], IRON, { bevel: false })
const TOOLS = [-14, -5, 5, 14]
TOOLS.forEach((z, n) => {
	const t = geo.bone(`tool_${n}`, [-48, 50.5, z], tools)
	if (n == 0 || n == 3) {                                             // a hammer, head down
		part(t, 'handle', [-48.5, 37, z - 0.5], [-47.5, 50.5, z + 0.5], WOOD, { bevel: false })
		part(t, 'head', [-49.5, 33, z - (n ? 2 : 3)], [-46.5, 37, z + (n ? 2 : 3)], n ? STEEL : IRON)
	} else {                                                            // tongs
		part(t, 'tong', [-48.4, 34, z - 1.4], [-47.6, 50.5, z - 0.5], IRON, { bevel: false })
		part(t, 'tong', [-48.4, 34, z + 0.5], [-47.6, 50.5, z + 1.4], IRON, { bevel: false })
		part(t, 'tong_rivet', [-48.7, 40, z - 1], [-47.3, 42, z + 1], STEEL, { bevel: false })
		part(t, 'tong_jaw', [-48.4, 32, z - 0.9], [-47.6, 34, z + 0.9], IRON, { bevel: false })
	}
})

// ================================================================ animations
// Bedrock animation files turn x and y the other way from Blockbench and count x the other way; R and P convert.
const R = (x, y, z) => [-x || 0, -y || 0, z || 0], P = (x, y, z) => [-x || 0, y || 0, z || 0]
const key = (v, easing) => (easing ? { vector: v, easing } : { vector: v })
const t = (s) => String(Math.round(s * 1000) / 1000)
const LOOP = 24
const idle = {}, strike = {}, assemble = {}
const turn = (bone, axis, turns) => { const a = [0, 0, 0]; a[axis] = turns * 360; idle[bone] = { rotation: { '0': key(R(0, 0, 0)), [t(LOOP)]: key(R(...a)) } } }
turn('cog', 0, 2); turn('pinion', 0, -4)
turn('ring_a', 1, 3); turn('ring_b', 0, 4); turn('ring_c', 2, 6)
turn('crystal_spin', 1, -2)
turn('seal_outer', 1, 1); turn('seal_inner', 1, -2)
const wave = (period, amp, make) => {                                 // keyframes at the extremes of a sine, eased
	const out = {}
	for (let i = 0; i * period / 2 <= LOOP + 1e-6; i++) out[t(i * period / 2)] = key(make(i % 2 ? amp : -amp), i ? 'easeInOutSine' : undefined)
	return out
}
idle.crystal_bob = { position: wave(4, 0.6, (a) => P(0, a, 0)) }
idle.ram_bob = { position: wave(3, 0.5, (a) => P(0, a, 0)) }
SHIDE.forEach((_, n) => { idle[`shide_${n}`] = { rotation: wave(3, 5, (a) => R((n % 2 ? -1 : 1) * a, 0, 0)) } })
TOOLS.forEach((_, n) => { idle[`tool_${n}`] = { rotation: wave(4, 2.5, (a) => R((n % 2 ? -1 : 1) * a, 0, 0)) } })
for (let k = 0; k < 4; k++) {                                         // a spark out along the vein and up the pillar, every 4 s
	const pos = {}, scale = {}
	const run = CORNER - 24, rise = 64 - FLOOR - 1.5
	for (let c = 0; c < LOOP / 4; c++) {
		const s = c * 4 + k * 0.5
		pos[t(s)] = key(P(0, 0, 0)); scale[t(s)] = key([0, 0, 0])
		scale[t(s + 0.15)] = key([1, 1, 1])
		pos[t(s + 1.2)] = key(P(run, 0, 0), 'easeInQuad')
		pos[t(s + 2.1)] = key(P(run, rise, 0), 'easeOutQuad')
		scale[t(s + 2.0)] = key([1, 1, 1]); scale[t(s + 2.15)] = key([0, 0, 0])
		pos[t(s + 2.2)] = key(P(0, 0, 0))
	}
	if (!scale['0']) { scale['0'] = key([0, 0, 0]); pos['0'] = key(P(0, 0, 0)) }
	idle[`spark_${k}`] = { position: pos, scale }
}

const DROP = 13                                                       // the ram's fall on to the piece on the anvil
strike.ram = { position: { '0': key(P(0, 0, 0)), '0.1': key(P(0, -DROP, 0), 'easeInQuad'), '0.24': key(P(0, -DROP, 0)), '0.66': key(P(0, 0.8, 0), 'easeInOutSine'), '0.75': key(P(0, 0, 0), 'easeInOutSine') } }
strike.core_pulse = { scale: { '0': key([1, 1, 1]), '0.08': key([1, 1, 1]), '0.16': key([1.5, 1.5, 1.5], 'easeOutQuad'), '0.6': key([1, 1, 1], 'easeInOutSine') } }
strike.cog_kick = { rotation: { '0': key(R(0, 0, 0)), '0.12': key(R(-22, 0, 0), 'easeOutQuad'), '0.7': key(R(0, 0, 0), 'easeInOutSine') } }
strike.pinion_kick = { rotation: { '0': key(R(0, 0, 0)), '0.12': key(R(44, 0, 0), 'easeOutQuad'), '0.7': key(R(0, 0, 0), 'easeInOutSine') } }

/** Hidden until `from`, then grown along `axes` (0 x, 1 y, 2 z; none: all three) until `to`, with a little overshoot. */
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
grow('asm_seal', 0, 0.5, [0, 2])
grow('asm_veins', 0.35, 0.9, [0, 2])
grow('asm_gantry', 0.7, 1.5, [1])
grow('asm_engine', 1.0, 1.7, [1])
grow('haul_chain', 1.7, 2.1, [1])
grow('asm_beam_n', 1.4, 1.9, [0]); grow('asm_beam_s', 1.5, 2.0, [0]); grow('asm_beam_w', 1.45, 1.95, [2]); grow('asm_beam_e', 1.55, 2.05, [2])
for (const tag of ['wn', 'ws', 'en', 'es']) { grow(`brace_x_${tag}`, 2.0, 2.2); grow(`brace_z_${tag}`, 2.05, 2.25) }
for (let k = 0; k < 4; k++) { grow(`asm_shoe_${k}`, 2.0 + k * 0.05, 2.2 + k * 0.05); grow(`rafter_${k}`, 2.1 + k * 0.05, 2.6 + k * 0.05, [0]); grow(`inlay_${k}`, 0.9, 1.4, [1]) }
grow('asm_flue', 2.2, 2.6, [1])
grow('asm_rope', 2.5, 2.9, [1])
grow('asm_tools', 2.6, 3.0, [1])
grow('asm_core', 2.7, 3.05)
assemble.ram_seal = { position: { '0': key(P(0, 0, 0)), '3.15': key(P(0, 0, 0)), '3.27': key(P(0, -DROP, 0), 'easeInQuad'), '3.42': key(P(0, -DROP, 0)), '3.82': key(P(0, 0.8, 0), 'easeInOutSine'), '3.9': key(P(0, 0, 0), 'easeInOutSine') } }
assemble.core_pulse = { scale: { '0': key([1, 1, 1]), '3.25': key([1, 1, 1]), '3.34': key([1.7, 1.7, 1.7], 'easeOutQuad'), '3.85': key([1, 1, 1], 'easeInOutSine') } }

const animations = {
	format_version: '1.8.0',
	animations: {
		idle: { loop: true, animation_length: LOOP, bones: idle },
		strike: { animation_length: 0.75, bones: strike },
		assemble: { animation_length: 3.9, bones: assemble },
	},
}
return await geo.finish(here, assets, animations)
