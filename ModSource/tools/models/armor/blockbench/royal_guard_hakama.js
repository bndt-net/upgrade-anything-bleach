// The Royal Guard hakama, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\armor\blockbench\royal_guard_hakama.js [--pictures <folder>]
//
// Violet pleated hakama with a gold hem, under a white obi and gold ties knotted in front, a violet board at the
// small of the back. The garment itself is garb.hakama; this file gives its colours.
const path = require('node:path'), fs = require('node:fs')
const o = bb.parseArgs(args, { value: ['pictures'] })
const here = path.resolve('ModSource/tools/models/armor/blockbench')
if (!fs.existsSync(path.join(here, 'kit.js'))) bb.fail('Run this from the project folder (the one that holds ModSource).')
const kit = require(path.join(here, 'kit.js'))(bb)
const garb = require(path.join(here, 'garb.js'))(kit)
const pal = require(path.join(here, 'palettes.js'))

kit.start('royal_guard_hakama', 128, 128)
garb.hakama('royal_guard', { CLOTH: pal.VIOL, OBI: pal.WHITE, TIE: pal.GOLD, BOARD: pal.VIOL, knot: 0, trim: [pal.GOLD, 2, 2] })
return await kit.finish(here, o.pictures && path.resolve(String(o.pictures)))
