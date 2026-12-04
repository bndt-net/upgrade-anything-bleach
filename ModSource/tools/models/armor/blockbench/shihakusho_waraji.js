// The Shihakusho's waraji, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\armor\blockbench\shihakusho_waraji.js [--pictures <folder>]
//
// Straw sandals over white tabi: a woven sole, a straw thong and a straw tie round the ankle.
const path = require('node:path'), fs = require('node:fs')
const o = bb.parseArgs(args, { value: ['pictures'] })
const here = path.resolve('ModSource/tools/models/armor/blockbench')
if (!fs.existsSync(path.join(here, 'kit.js'))) bb.fail('Run this from the project folder (the one that holds ModSource).')
const kit = require(path.join(here, 'kit.js'))(bb)
const garb = require(path.join(here, 'garb.js'))(kit)
const pal = require(path.join(here, 'palettes.js'))

kit.start('shihakusho_waraji', 128, 64)
garb.sandals('shihakusho_waraji', { SOLE: pal.STRAW, SOCK: pal.WHITE, STRAP: pal.STRAW })
return await kit.finish(here, o.pictures && path.resolve(String(o.pictures)))
