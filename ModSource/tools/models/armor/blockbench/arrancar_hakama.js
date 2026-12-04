// The Arrancar hakama, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\armor\blockbench\arrancar_hakama.js [--pictures <folder>]
//
// White pleated hakama under the black sash, its knot on the wearer's left hip. The garment itself is
// garb.hakama; this file gives its colours.
const path = require('node:path'), fs = require('node:fs')
const o = bb.parseArgs(args, { value: ['pictures'] })
const here = path.resolve('ModSource/tools/models/armor/blockbench')
if (!fs.existsSync(path.join(here, 'kit.js'))) bb.fail('Run this from the project folder (the one that holds ModSource).')
const kit = require(path.join(here, 'kit.js'))(bb)
const garb = require(path.join(here, 'garb.js'))(kit)
const pal = require(path.join(here, 'palettes.js'))

kit.start('arrancar_hakama', 128, 128)
garb.hakama('arrancar', { CLOTH: pal.WHITE, OBI: pal.BLACK, TIE: pal.BLACK_BAND, BOARD: null, knot: 3.25, trim: [pal.BLACK, 2, 1] })
return await kit.finish(here, o.pictures && path.resolve(String(o.pictures)))
