// The Great Forge's soul forge (hearth), built in Blockbench (GeckoBench). Writes soul_forge_0 .. soul_forge_4.
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\blocks\blockbench\soul_forge.js -- [--pictures <folder>]
//
// A brick hearth on a dressed stone plinth, with an iron ash door, an iron sill and lintel framing the fire mouth on
// the front (north), brick cheeks and back wall, and a stepped iron hood that narrows to a smoke hole at the top: the
// Great Forge keeps the block above the hearth empty and builds its brick chimney over that, so the flames rise
// through the hole into the open cell. The bed of coals stays at y 7, where SoulForgeBlockEntity.pieceHeight (0.45)
// lays the workpiece. Model n is the fuel level the blockstate gives it: 0 cold ash, 1 to 4 ever taller soul fire.
const path = require('node:path')
const kit = require(path.join(path.resolve('ModSource/tools/models/blocks/blockbench'), 'blockkit.js'))(bb)
const o = kit.options(args)

const FIRE = [0, 3.5, 5.5, 8, 10.5]            // flame height above the coals for each model
const BED = 7, HOOD = 13                       // top of the coals; underside of the hood
const report = []
for (let n = 0; n < FIRE.length; n++) {
	await kit.start(`soul_forge_${n}`, {
		side: 'bleachmod:block/soul_forge_side', top: 'bleachmod:block/soul_forge_top', inner: 'bleachmod:block/soul_forge_inner',
		iron: 'bleachmod:block/forge_iron', ...(n ? { coals: 'bleachmod:block/soul_forge_coals', fire: 'minecraft:block/soul_fire_0' } : {}),
	}, { ao: false, particle: 'side' })
	const bed = n ? 'coals' : 'inner'              // a cold forge shows grey ash
	// plinth, hearth and ash door
	kit.box('plinth', [0, 0, 0], [16, 2, 16], 'top')
	kit.box('hearth', [1, 2, 1], [15, 6, 15], { sides: 'side', ends: 'top' })
	kit.box('ash_door', [5.5, 2.5, 0.5], [10.5, 5, 1], { sides: 'iron', ends: 'iron', south: null })
	kit.box('ash_slot', [6.5, 3.5, 0.49], [9.5, 4, 0.49], { north: 'inner' })
	kit.box('sill', [2, 5.5, 0.25], [14, 6.5, 2.5], { all: 'iron' })
	// the bed of coals
	kit.box('coals', [4, 6, 2.5], [12, BED, 12], { all: bed }, n ? { glow: 9 } : {})
	// cheeks, back wall and lintel: the fire mouth is x 4..12, y 7..12, framed by iron posts
	kit.box('cheek_west', [1, 6, 1], [4, HOOD, 15], { sides: 'side', east: 'inner', ends: 'top' })
	kit.box('cheek_east', [12, 6, 1], [15, HOOD, 15], { sides: 'side', west: 'inner', ends: 'top' })
	kit.box('back_wall', [4, 6, 12], [12, HOOD, 15], { sides: 'side', north: 'inner', ends: 'top' })
	kit.box('lintel', [1, 12, 0.5], [15, HOOD, 2.5], { all: 'iron', down: 'inner' })
	kit.box('post_west', [2.5, 6.5, 0.5], [3.75, 12, 2], { all: 'iron', up: null })
	kit.box('post_east', [12.25, 6.5, 0.5], [13.5, 12, 2], { all: 'iron', up: null })
	for (const x of [1.5, 13.5]) kit.box('lintel_rivet', [x, 12.25, 0.25], [x + 1, 12.75, 0.5], { all: 'iron', south: null })
	// the stepped hood, open in the middle
	const ring = (name, y0, y1, a, b, c, d, z0, z1) => {
		// outer x a..d, hole x b..c; outer z z0..z1 with the same margins
		const m0 = z0 + (b - a), m1 = z1 - (d - c)
		const face = { all: 'iron' }
		kit.box(`${name}_front`, [a, y0, z0], [d, y1, m0], { ...face, south: 'inner' })
		kit.box(`${name}_back`, [a, y0, m1], [d, y1, z1], { ...face, north: 'inner' })
		kit.box(`${name}_west`, [a, y0, m0], [b, y1, m1], { ...face, east: 'inner', north: null, south: null })
		kit.box(`${name}_east`, [c, y0, m0], [d, y1, m1], { ...face, west: 'inner', north: null, south: null })
	}
	ring('hood', HOOD, 14.5, 1.5, 4.5, 11.5, 14.5, 1.5, 14.5)
	ring('collar', 14.5, 16, 3, 5.5, 10.5, 13, 3, 13)
	// soul fire: two crossed planes, wide in the mouth and narrowed where they pass up through the hood
	const h = FIRE[n]
	if (h) {
		const top = BED + h, low = Math.min(top, HOOD), split = 16 * (1 - (low - BED) / h)
		const fire = (uv) => ({ t: 'fire', uv })
		const flat = { shade: false, glow: 15, cull: false }
		kit.box('fire_x', [4, BED, 8], [12, low, 8], { north: fire([0, split, 16, 16]), south: fire([0, split, 16, 16]) }, flat)
		kit.box('fire_z', [8, BED, 4], [8, low, 12], { east: fire([0, split, 16, 16]), west: fire([0, split, 16, 16]) }, flat)
		if (top > HOOD) {
			const u0 = (6 - 4) * 2, u1 = (10 - 4) * 2
			kit.box('flame_x', [6, HOOD, 8], [10, top, 8], { north: fire([u0, 0, u1, split]), south: fire([u0, 0, u1, split]) }, flat)
			kit.box('flame_z', [8, HOOD, 6], [8, top, 10], { east: fire([u0, 0, u1, split]), west: fire([u0, 0, u1, split]) }, flat)
		}
	}
	report.push(await kit.finish(o))
}
return report.join('\n')
