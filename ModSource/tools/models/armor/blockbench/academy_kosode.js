// The Academy uniform's kosode, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\armor\blockbench\academy_kosode.js [--pictures <folder>]
//
// The Shin'o Academy's white kosode: a blue collar band, a blue under-kimono in the V, a blue band round each
// sleeve opening. The garment itself is garb.kosode; this file gives its colours.
const path = require('node:path'), fs = require('node:fs')
const o = bb.parseArgs(args, { value: ['pictures'] })
const here = path.resolve('ModSource/tools/models/armor/blockbench')
if (!fs.existsSync(path.join(here, 'kit.js'))) bb.fail('Run this from the project folder (the one that holds ModSource).')
const kit = require(path.join(here, 'kit.js'))(bb)
const garb = require(path.join(here, 'garb.js'))(kit)
const pal = require(path.join(here, 'palettes.js'))

kit.start('academy_kosode', 128, 128)
garb.kosode('academy', { CLOTH: pal.WHITE, BAND: pal.ABLUE, UNDER: pal.ABLUE.slice(1), LINING: pal.ABLUE, base: 1, cuff: [pal.ABLUE, 2, 3] })
return await kit.finish(here, o.pictures && path.resolve(String(o.pictures)))
