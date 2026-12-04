// The Royal Guard zori, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\armor\blockbench\royal_guard_zori.js [--pictures <folder>]
//
// Thick dark lacquered soles under white socks, the thong and the ankle tie in gold. The sandal itself is
// garb.sandals; this file gives its colours.
const path = require('node:path'), fs = require('node:fs')
const o = bb.parseArgs(args, { value: ['pictures'] })
const here = path.resolve('ModSource/tools/models/armor/blockbench')
if (!fs.existsSync(path.join(here, 'kit.js'))) bb.fail('Run this from the project folder (the one that holds ModSource).')
const kit = require(path.join(here, 'kit.js'))(bb)
const garb = require(path.join(here, 'garb.js'))(kit)
const pal = require(path.join(here, 'palettes.js'))

kit.start('royal_guard_zori', 128, 64)
garb.sandals('royal_guard_zori', { SOLE: pal.LACQUER, SOCK: pal.WHITE, STRAP: pal.GOLD, thick: 1 })
return await kit.finish(here, o.pictures && path.resolve(String(o.pictures)))
