// The Academy uniform's hakama, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\armor\blockbench\academy_hakama.js [--pictures <folder>]
//
// Blue pleated hakama under a navy obi, navy ties knotted to the wearer's right, a blue board at the small of
// the back. The garment itself is garb.hakama; this file gives its colours.
const path = require('node:path'), fs = require('node:fs')
const o = bb.parseArgs(args, { value: ['pictures'] })
const here = path.resolve('ModSource/tools/models/armor/blockbench')
if (!fs.existsSync(path.join(here, 'kit.js'))) bb.fail('Run this from the project folder (the one that holds ModSource).')
const kit = require(path.join(here, 'kit.js'))(bb)
const garb = require(path.join(here, 'garb.js'))(kit)
const pal = require(path.join(here, 'palettes.js'))
const NAVY = ['#4a66b0', '#3a5698', '#283e74', '#1e2f5c', '#152244']

kit.start('academy_hakama', 128, 128)
garb.hakama('academy', { CLOTH: pal.ABLUE, OBI: NAVY, TIE: NAVY.slice(1), BOARD: pal.ABLUE, knot: -1 })
return await kit.finish(here, o.pictures && path.resolve(String(o.pictures)))
