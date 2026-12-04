// Urahara's bucket hat, built in Blockbench (GeckoBench) rather than by the armour generator.
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\armor\blockbench\urahara_hat.js [--pictures <folder>]
//
// Writes the Blockbench project beside this script (urahara_hat.bbmodel, open it with "geckobench app"), and
// the two files the game reads: geckolib/models/armor/urahara_hat.geo.json and textures/armor/urahara_hat.png.
// Both are listed in ModSource/tools/handmade.txt, so geo_armor.py leaves them alone.
//
// Shape: square-cut, every size a whole number of texture pixels (2 pixels per model unit, like the other
// armour). A crown that covers the top of the head, a cap one pixel smaller on top, and a brim in two steps
// that comes down to just above the eyes, its corners notched. Nothing is turned, so no two faces can flicker.
// Stripes: green and white, 2 units wide, running up the crown, in over the top and out over the brim. A green
// stripe sits in the middle of each side and one wraps each corner, so the pattern is the same from every side.
const path = require('node:path'), fs = require('node:fs')
const o = bb.parseArgs(args, { value: ['pictures'] })
const here = __dirname && fs.existsSync(path.join(__dirname, 'urahara_hat.js')) ? __dirname : path.resolve('ModSource/tools/models/armor/blockbench')
const assets = path.resolve(here, '../../../../src/main/resources/assets/bleachmod')
const id = 'urahara_hat'
const PX = 2                       // texture pixels per model unit
const TW = 128, TH = 128

// ---------------------------------------------------------------- sizes (model units; the head is 8 wide, its top at 32)
const CROWN = 5.0, CROWN_Y = [30.0, 33.0]
const CAP = 4.5, CAP_Y = [33.0, 33.5]
const STEP = 6.0, STEP_Y = [30.0, 30.5]            // upper step of the brim
const BRIM = 7.5, NOTCH = 6.5, BRIM_Y = [29.5, 30.0]

// ---------------------------------------------------------------- colours, light to dark
const GREEN = ['#7cc090', '#55986a', '#3c7650', '#2a5a3a', '#1b3f28']
const WHITE = ['#fbfbf6', '#e9ece4', '#ced3cb', '#adb4ad', '#8d948f']

/** Stripe at a place along a side: [is green, is the edge pixel of a green stripe]. */
function stripe(t) {
	t = Math.abs(t)
	const green = Math.floor((t + 1) / 2) % 2 == 0
	const into = (t + 1) % 2                       // 0..2 across the stripe
	return [green, green && (into < 0.5 || into > 1.5)]
}
/** Which way the stripes run on a level face: toward the nearer side. */
const along = (x, z) => Math.abs(z) >= Math.abs(x) ? x : z
const reach = (x, z) => Math.max(Math.abs(x), Math.abs(z))

/** Colour of one pixel. part: crown, cap, step, brim; face: north, south, east, west, up, down. */
function colour(part, face, x, y, z) {
	const level_face = face == 'up' || face == 'down'
	const t = level_face ? along(x, z) : (face == 'north' || face == 'south' ? x : z)
	const [green, edge] = stripe(t)
	let level = 1
	const r = reach(x, z)
	if (part == 'crown') {
		if (face == 'up') level = 0                                   // the shoulder round the cap
		else if (y > CROWN_Y[1] - 0.5) level = 0                                  // top row catches the light
		else if (y < 31.0) level = 2                                  // in the shadow of nothing, but it grounds the crown
	} else if (part == 'cap') {
		level = face == 'up' ? (r > 4.0 ? 0 : 1) : 1
	} else if (part == 'step') {
		if (face == 'up') level = r < 5.5 ? 2 : 1                     // dark where the brim meets the crown
		else if (face == 'down') level = 3
		else level = 2
	} else if (part == 'brim') {
		if (face == 'up') {
			level = r > BRIM - 0.5 ? 2 : 1                            // the rolled rim
			if (r > BRIM - 1.0 && r < BRIM - 0.5 && Math.floor(Math.abs(t) * 2) % 2 == 1) level = 2      // a row of stitches inside it
		} else if (face == 'down') level = r > BRIM - 0.5 ? 2 : 3
		else level = 2
	}
	if (edge) level += 1
	return (green ? GREEN : WHITE)[Math.min(level, 4)]
}

// ---------------------------------------------------------------- build
bb.newProject('geckolib_model', { name: id, model_identifier: id, texture_width: TW, texture_height: TH, box_uv: false })
function bone(name, origin, parent) {
	const group = new Group({ name, origin })
	if (parent) group.addTo(parent)
	return group.init()
}
const biped = bone('bipedHead', [0, 24, 0])
const armor = bone('armorHead', [0, 24, 0], biped)
const hat = bone(id, [0, 24, 0], armor)

const canvas = document.createElement('canvas')
canvas.width = TW; canvas.height = TH
const ctx = canvas.getContext('2d')
const pack = { x: 1, y: 1, row: 0 }
function place(w, h) {
	if (pack.x + w + 1 > TW) { pack.x = 1; pack.y += pack.row + 1; pack.row = 0 }
	if (pack.y + h + 1 > TH) throw new Error('The texture is too small.')
	const spot = [pack.x, pack.y]
	pack.x += w + 1
	pack.row = Math.max(pack.row, h)
	return spot
}
const ALL = ['north', 'south', 'east', 'west', 'up', 'down']
/** One box. faces: the faces that can be seen; the others get no texture and are not written. */
function box(name, part, from, to, seen) {
	const [x0, y0, z0] = from, [x1, y1, z1] = to
	const faces = {}
	for (const face of ALL) {
		if (!seen.includes(face)) { faces[face] = { texture: null, uv: [0, 0, 0, 0] }; continue }
		const side = face == 'north' || face == 'south', level = face == 'up' || face == 'down'
		const w = Math.round((side || level ? x1 - x0 : z1 - z0) * PX)
		const h = Math.round((level ? z1 - z0 : y1 - y0) * PX)
		const [u, v] = place(w, h)
		faces[face] = { uv: [u, v, u + w, v + h] }
		for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
			const a = (i + 0.5) / PX, b = (j + 0.5) / PX
			let x, y, z
			if (face == 'north') { x = x1 - a; y = y1 - b; z = z0 }
			else if (face == 'south') { x = x0 + a; y = y1 - b; z = z1 }
			else if (face == 'east') { x = x1; y = y1 - b; z = z1 - a }
			else if (face == 'west') { x = x0; y = y1 - b; z = z0 + a }
			else if (face == 'up') { x = x0 + a; y = y1; z = z0 + b }
			else { x = x0 + a; y = y0; z = z1 - b }
			ctx.fillStyle = colour(part, face, x, y, z)
			ctx.fillRect(u + i, v + j, 1, 1)
		}
	}
	const cube = new Cube({ name, from, to, origin: hat.origin.slice(), box_uv: false, faces }).addTo(hat).init()
	cube.autouv = 0
	return cube
}
const SIDES = ['north', 'south', 'east', 'west']
box('crown', 'crown', [-CROWN, CROWN_Y[0], -CROWN], [CROWN, CROWN_Y[1], CROWN], [...SIDES, 'up'])
box('cap', 'cap', [-CAP, CAP_Y[0], -CAP], [CAP, CAP_Y[1], CAP], [...SIDES, 'up'])
box('brim_step', 'step', [-STEP, STEP_Y[0], -STEP], [STEP, STEP_Y[1], STEP], [...SIDES, 'up', 'down'])
box('brim', 'brim', [-NOTCH, BRIM_Y[0], -BRIM], [NOTCH, BRIM_Y[1], BRIM], [...SIDES, 'up', 'down'])
box('brim_east', 'brim', [NOTCH, BRIM_Y[0], -NOTCH], [BRIM, BRIM_Y[1], NOTCH], ['north', 'south', 'east', 'up', 'down'])
box('brim_west', 'brim', [-BRIM, BRIM_Y[0], -NOTCH], [-NOTCH, BRIM_Y[1], NOTCH], ['north', 'south', 'west', 'up', 'down'])
await bb.addTexture(`${id}.png`, canvas)

// ---------------------------------------------------------------- write
bb.save(path.join(here, `${id}.bbmodel`))
const geo = path.join(assets, 'geckolib', 'models', 'armor', `${id}.geo.json`)
const png = path.join(assets, 'textures', 'armor', `${id}.png`)
bb.exportGeo(geo)
bb.exportTexture(png)
const report = bb.check([geo], { strict: true })
if (o.pictures) {
	const dir = path.resolve(String(o.pictures))
	fs.mkdirSync(dir, { recursive: true })
	for (const angle of ['isometric_right', 'isometric_left', 'north', 'east', 'top', 'bottom']) {
		await bb.render({ output: path.join(dir, `hat_${angle}.png`), width: 560, height: 420, angle, background: '#8f97a6' })
	}
}
return { geo, png, project: path.join(here, `${id}.bbmodel`), size: bb.measure(), check: report }
