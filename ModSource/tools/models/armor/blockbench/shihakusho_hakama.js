// The Shihakusho's hakama, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\armor\blockbench\shihakusho_hakama.js [--pictures <folder>]
//
// Black pleated hakama under a white obi, black ties knotted in front, the stiff board at the small of the back.
// The garment itself is garb.hakama; this file gives its colours.
const path = require('node:path'), fs = require('node:fs')
const o = bb.parseArgs(args, { value: ['pictures'] })
const here = path.resolve('ModSource/tools/models/armor/blockbench')
if (!fs.existsSync(path.join(here, 'kit.js'))) bb.fail('Run this from the project folder (the one that holds ModSource).')
const kit = require(path.join(here, 'kit.js'))(bb)
const garb = require(path.join(here, 'garb.js'))(kit)
const pal = require(path.join(here, 'palettes.js'))

kit.start('shihakusho_hakama', 128, 128)
garb.hakama('shihakusho', { CLOTH: pal.BLACK, OBI: pal.WHITE, TIE: pal.BLACK_BAND, BOARD: pal.BLACK_BAND, knot: 1 })
return await kit.finish(here, o.pictures && path.resolve(String(o.pictures)))
