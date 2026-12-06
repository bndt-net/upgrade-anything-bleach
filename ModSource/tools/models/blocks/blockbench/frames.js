// Still frames of a block model's animations on one sheet, from one fixed camera, to check how they move.
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\blocks\blockbench\frames.js -- <name> <out.png> <animation>:<t,t,...> ... [--angle <a>] [--size <px>]
//
// <name>: a model in geckolib/models/block (its texture, glow mask and animations are found beside it). One row per
// animation, one picture per time in seconds. --zoom <n> and --focus <x,y,z> (model pixels, as the scripts here count
// them) frame a close-up. Nothing is written into the mod.
const path = require('node:path'), fs = require('node:fs')
const here = path.resolve('ModSource/tools/models/blocks/blockbench')
const assets = path.resolve(here, '../../../../src/main/resources/assets/bleachmod')
const o = bb.parseArgs(args.filter((a) => a != '--'), { value: ['angle', 'size', 'zoom', 'focus'] })
const [name, out, ...rows] = o._
if (!name || !out || !rows.length) bb.fail('Usage: frames.js -- <name> <out.png> <animation>:<t,t,...> ...')
await bb.open(path.join(assets, 'geckolib', 'models', 'block', name + '.geo.json'))
const size = o.size || 420, angle = o.angle || 'isometric_right'
const camera = (await bb.render({ width: size, height: size, angle, margin: 1.1 })).camera
if (o.zoom) camera.zoom *= o.zoom
if (o.focus) {
	const f = String(o.focus).split(',').map(Number), d = [0, 1, 2].map((i) => f[i] - camera.target[i])
	camera.target = f; camera.position = camera.position.map((v, i) => v + d[i])
}
const plan = rows.map((r) => { const [a, ts] = r.split(':'); return { a, ts: ts.split(',').map(Number) } })
const cols = Math.max(...plan.map((p) => p.ts.length))
const canvas = document.createElement('canvas')
canvas.width = cols * size; canvas.height = plan.length * size
const ctx = canvas.getContext('2d')
ctx.fillStyle = '#8f97a6'; ctx.fillRect(0, 0, canvas.width, canvas.height)
ctx.font = 'bold 18px sans-serif'
for (let r = 0; r < plan.length; r++) for (let c = 0; c < plan[r].ts.length; c++) {
	const shot = await bb.render({ width: size, height: size, camera, fit: false, animation: plan[r].a, time: plan[r].ts[c] })
	const img = new Image(); img.src = 'data:image/png;base64,' + shot.png.toString('base64')
	await new Promise((ok, no) => { img.onload = ok; img.onerror = no })
	ctx.drawImage(img, c * size, r * size)
	ctx.fillStyle = '#1d2230'; ctx.fillText(`${plan[r].a} ${plan[r].ts[c]} s`, c * size + 8, r * size + 22)
}
fs.mkdirSync(path.dirname(path.resolve(out)), { recursive: true })
fs.writeFileSync(path.resolve(out), Buffer.from(canvas.toDataURL('image/png').split(',')[1], 'base64'))
return path.resolve(out)
