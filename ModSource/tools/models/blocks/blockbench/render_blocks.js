// Pictures of block models (vanilla Java block JSON), for looking them over.
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\blocks\blockbench\render_blocks.js -- <out folder> <model> [<model> ...]
//
// <model> is a block model name under assets/bleachmod/models/block (soul_forge_4) or a path to a .json/.bbmodel.
// Writes <out>/<name>.png (four views side by side: front-right, back-left, front, top) per model.
const path = require('node:path'), fs = require('node:fs')
const here = path.resolve('ModSource/tools/models/blocks/blockbench')
if (!fs.existsSync(here)) bb.fail('Run this from the project folder (the one that holds ModSource).')
const assets = path.resolve(here, '../../../../src/main/resources/assets/bleachmod')
const list = args.filter(a => a != '--')
const out = path.resolve(list.shift() || bb.fail('Give an output folder.'))
fs.mkdirSync(out, { recursive: true })
const CELL = 360, VIEWS = ['isometric_right', 'isometric_left', 'north', 'top']
const done = []
for (const m of list) {
	const file = fs.existsSync(m) ? path.resolve(m) : path.join(assets, 'models', 'block', m + '.json')
	await bb.open(file)
	const canvas = document.createElement('canvas')
	canvas.width = CELL * VIEWS.length; canvas.height = CELL
	const ctx = canvas.getContext('2d')
	ctx.fillStyle = '#8f97a6'; ctx.fillRect(0, 0, canvas.width, canvas.height)
	for (let i = 0; i < VIEWS.length; i++) {
		const r = await bb.render({ width: CELL, height: CELL, angle: VIEWS[i], margin: 1.25 })
		const img = new Image(); img.src = 'data:image/png;base64,' + r.png.toString('base64')
		await new Promise((ok, no) => { img.onload = ok; img.onerror = no })
		ctx.drawImage(img, i * CELL, 0)
	}
	const name = path.basename(file).replace(/\.(json|bbmodel)$/, '')
	const target = path.join(out, name + '.png')
	fs.writeFileSync(target, Buffer.from(canvas.toDataURL('image/png').split(',')[1], 'base64'))
	done.push(target)
}
return done.join('\n')
