// The summoning circle's brazier, built in Blockbench (GeckoBench). Writes summoning_brazier and summoning_brazier_lit.
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\blocks\blockbench\summoning_brazier.js -- [--pictures <folder>]
//
// An iron bowl held up by a ribbed bone stem: four claw feet on a stepped iron base, iron rings binding the bone, a
// cup under the bowl, the bowl's rim with its row of blue teeth, and four bone claws at the corners curling up past
// the rim. Lit, the coals glow and soul fire stands in the bowl. Keeps SummoningBrazierBlock's three columns
// (base 12 wide to y 3, stem 6 wide to y 9, bowl 14 wide to y 14); only the claw tips and the flames rise past them.
// The textures are painted in bands (tools/textures/combat_new.py): side rows 2-6 the bowl, 7-12 bone, 13-15 iron.
const path = require('node:path')
const kit = require(path.join(path.resolve('ModSource/tools/models/blocks/blockbench'), 'blockkit.js'))(bb)
const o = kit.options(args)

const B = (name) => 'bleachmod:block/' + name
const report = []
for (const lit of [false, true]) {
	const name = lit ? 'summoning_brazier_lit' : 'summoning_brazier'
	await kit.start(name, {
		side: B('summoning_brazier_side'), bottom: B('summoning_brazier_bottom'),
		top: B(lit ? 'summoning_brazier_top_lit' : 'summoning_brazier_top'), ...(lit ? { fire: 'minecraft:block/soul_fire_0' } : {}),
	}, { ao: false, particle: 'side' })
	const iron = { sides: { t: 'side', v: [13, 16] }, ends: 'bottom' }
	const bone = { sides: { t: 'side', v: [8, 13] }, ends: { t: 'side', uv: [3, 9, 5, 11] } }
	// claw feet and the stepped base
	for (const [x, z] of [[2, 2], [11.5, 2], [2, 11.5], [11.5, 11.5]]) kit.box('foot', [x, 0, z], [x + 2.5, 1.5, z + 2.5], iron)
	kit.box('base', [3, 0.5, 3], [13, 2, 13], iron)
	kit.box('base_step', [4.5, 2, 4.5], [11.5, 3, 11.5], iron)
	// the bone stem and its iron rings
	kit.box('stem', [6, 3, 6], [10, 9, 10], { sides: { t: 'side', v: [7, 13] }, ends: 'bottom' })
	for (const y of [4, 7.5]) kit.box('ring', [5.5, y, 5.5], [10.5, y + 1, 10.5], { sides: { t: 'side', v: [13, 14] }, ends: 'bottom' })
	// cup and bowl: walls round a bed of coals at y 12.5
	kit.box('cup', [3.5, 9, 3.5], [12.5, 10.5, 12.5], { sides: { t: 'side', v: [5, 7] }, ends: 'bottom' })
	const wall = { sides: { t: 'side', v: [2, 5.5] }, up: { t: 'side', v: [2, 3] }, down: 'bottom' }
	kit.box('wall_north', [1, 10.5, 1], [15, 14, 2.5], { ...wall, south: { t: 'side', v: [3.5, 7] } })
	kit.box('wall_south', [1, 10.5, 13.5], [15, 14, 15], { ...wall, north: { t: 'side', v: [3.5, 7] } })
	kit.box('wall_west', [1, 10.5, 2.5], [2.5, 14, 13.5], { ...wall, east: { t: 'side', v: [3.5, 7] }, north: null, south: null })
	kit.box('wall_east', [13.5, 10.5, 2.5], [15, 14, 13.5], { ...wall, west: { t: 'side', v: [3.5, 7] }, north: null, south: null })
	kit.box('bowl_floor', [2.5, 10.5, 2.5], [13.5, 12.5, 13.5], { up: { t: 'top', uv: [2.5, 2.5, 13.5, 13.5] } }, lit ? { glow: 12 } : {})
	// bone claws at the corners, bent in over the rim
	for (const [x, z] of [[0.5, 0.5], [13.5, 0.5], [0.5, 13.5], [13.5, 13.5]]) {
		kit.box('claw', [x, 9.5, z], [x + 2, 15, z + 2], bone)
		const dx = x < 8 ? 1 : -1, dz = z < 8 ? 1 : -1
		kit.box('claw_tip', [x + 0.5 + dx * 0.75, 15, z + 0.5 + dz * 0.75], [x + 1.5 + dx * 0.75, 16.5, z + 1.5 + dz * 0.75], bone)
	}
	if (lit) {
		const flat = { shade: false, glow: 15, cull: false }
		const f = { t: 'fire', uv: [0, 0, 16, 16] }
		kit.box('fire_x', [3, 12.5, 8], [13, 22.5, 8], { north: f, south: f }, flat)
		kit.box('fire_z', [8, 12.5, 3], [8, 22.5, 13], { east: f, west: f }, flat)
	}
	report.push(await kit.finish(o))
}
return report.join('\n')
