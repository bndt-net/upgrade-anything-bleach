// The Kido Corps sash and hakama, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\armor\blockbench\kido_sash.js [--pictures <folder>]
//
// Black pleated hakama with a white hem, under a white band and the violet sash wound below it, knotted in front
// (its long tails hang down the back: they are part of the robe). The garment itself is garb.hakama.
const path = require('node:path'), fs = require('node:fs')
const o = bb.parseArgs(args, { value: ['pictures'] })
const here = path.resolve('ModSource/tools/models/armor/blockbench')
if (!fs.existsSync(path.join(here, 'kit.js'))) bb.fail('Run this from the project folder (the one that holds ModSource).')
const kit = require(path.join(here, 'kit.js'))(bb)
const garb = require(path.join(here, 'garb.js'))(kit)
const pal = require(path.join(here, 'palettes.js'))

kit.start('kido_sash', 128, 128)
garb.hakama('kido', { CLOTH: pal.BLACK, OBI: pal.WHITE, TIE: pal.VIOL, BOARD: null, knot: 0, trim: [pal.WHITE, 2, 2] })
return await kit.finish(here, o.pictures && path.resolve(String(o.pictures)))
