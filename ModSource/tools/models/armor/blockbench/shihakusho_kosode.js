// The Shihakusho's kosode, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\armor\blockbench\shihakusho_kosode.js [--pictures <folder>]
//
// The black kimono top of a Soul Reaper: crossed front with the white under-kimono showing in the V, wide
// sleeves whose lower half lags behind the arm. The garment itself is garb.kosode; this file gives its colours.
const path = require('node:path'), fs = require('node:fs')
const o = bb.parseArgs(args, { value: ['pictures'] })
const here = path.resolve('ModSource/tools/models/armor/blockbench')
if (!fs.existsSync(path.join(here, 'kit.js'))) bb.fail('Run this from the project folder (the one that holds ModSource).')
const kit = require(path.join(here, 'kit.js'))(bb)
const garb = require(path.join(here, 'garb.js'))(kit)
const pal = require(path.join(here, 'palettes.js'))

kit.start('shihakusho_kosode', 128, 128)
garb.kosode('shihakusho', { CLOTH: pal.BLACK, BAND: pal.BLACK_BAND, UNDER: pal.WHITE, LINING: pal.BLACK })
return await kit.finish(here, o.pictures && path.resolve(String(o.pictures)))
