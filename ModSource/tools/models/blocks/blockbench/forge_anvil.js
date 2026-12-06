// The Great Forge's anvil, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\blocks\blockbench\forge_anvil.js -- [--pictures <folder>]
//
// A smith's anvil on four squat feet: a stepped base, a narrow waist that flares under the face, a hardened steel
// face with a horn tapering out to the west and a heel with its hardy hole to the east. The face stays at y 11, where
// ForgeAnvilBlockEntity.pieceHeight (0.72) lays the workpiece. Drawn facing north; the blockstate turns it.
const path = require('node:path')
const kit = require(path.join(path.resolve('ModSource/tools/models/blocks/blockbench'), 'blockkit.js'))(bb)
const o = kit.options(args)

await kit.start('forge_anvil', {
	side: 'bleachmod:block/forge_anvil', top: 'bleachmod:block/forge_anvil_top', iron: 'bleachmod:block/forge_iron',
	dark: 'bleachmod:block/soul_forge_inner',
}, { ao: false, particle: 'side' })

// feet and base
for (const [x0, z0] of [[2, 3], [11, 3], [2, 10], [11, 10]]) kit.box('foot', [x0, 0, z0], [x0 + 3, 2, z0 + 3], 'iron')
kit.box('base', [3, 0.5, 4], [13, 3, 12], { sides: 'side', ends: 'iron' })
kit.box('base_step', [4, 3, 5], [12, 4, 11], 'iron')
// waist
kit.box('waist', [5, 4, 5.5], [11, 7, 10.5], { sides: 'side', ends: 'iron' })
kit.box('waist_flare', [4, 7, 5], [12, 8, 11], 'iron')
// face block
kit.box('body', [4, 8, 4], [13.5, 10.5, 12], { sides: 'side', down: 'iron', up: 'top' })
kit.box('face', [3.5, 10.5, 3.5], [14, 11, 12.5], { sides: 'iron', down: 'iron', up: 'top' })
// horn: a cone in three steps out to the west, its top polished like the face and dipping toward the tip
const polished = (u0, u1) => ({ t: 'top', uv: [u0, 5, u1, 11] })
kit.box('horn_root', [2, 8.5, 5], [3.5, 11, 11], { sides: 'iron', up: polished(3, 5), down: 'iron' })
kit.box('horn_mid', [0.75, 9, 6], [2, 10.75, 10], { sides: 'iron', up: { t: 'top', uv: [4, 6, 6, 10] }, down: 'iron' })
kit.box('horn_tip', [0, 9.5, 7], [0.75, 10.5, 9], { sides: 'iron', up: { t: 'top', uv: [5, 7, 6, 9] }, down: 'iron' })
kit.box('horn_under', [2.5, 7.5, 6.5], [4, 8.5, 9.5], 'iron')
// heel with the hardy hole and the round pritchel hole
kit.box('heel', [14, 9, 5], [15.5, 11, 11], { sides: 'iron', up: 'top', down: 'iron' })
kit.box('hardy_hole', [13, 11.01, 7], [14.5, 11.01, 8.5], { up: 'dark' })
kit.box('pritchel_hole', [12, 11.01, 9.5], [13, 11.01, 10.5], { up: 'dark' })
return await kit.finish(o)
