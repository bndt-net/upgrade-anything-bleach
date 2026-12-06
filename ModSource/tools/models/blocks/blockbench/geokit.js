// Helpers for the GeckoLib models of built multiblocks (a picture of the whole structure once it is complete),
// made in Blockbench (GeckoBench). The block models in this folder use blockkit.js instead.
//
//   const geo = require(path.join(here, 'geokit.js'))(bb)
//
// Coordinates are the world's, in pixels, as Blockbench shows them: the origin is the middle of the bottom of the
// controller block, X east, Y up, Z south (so -Z is north), 16 to a block. Rotations are Blockbench's, in degrees
// about those axes; give a bone one axis only and nest bones for more. The texture is one pixel per unit, so the model
// matches the blocks around it; faces are packed into the sheet by themselves. A face is painted by a function
// paint(face, x, y, z) giving the colour of the pixel whose middle is at x, y, z: '#rrggbb', [r, g, b, a], null for a
// hole, or { c: colour, glow: true } for a pixel that also goes on the glow mask (<name>_glowmask.png, drawn full
// bright by GeckoLib's AutoGlowingGeoLayer). Faces are named front (north), back (south), right (east), left (west),
// up, down. geo.sample(png) makes a paint function that reads a block texture by the face's place in the world, the
// way a block's own faces line up.
module.exports = function (bb) {
	const fs = require('node:fs'), path = require('node:path')
	const FACES = { front: 'north', back: 'south', right: 'east', left: 'west', up: 'up', down: 'down' }
	const geo = {}
	let id, TW, TH, canvas, ctx, glowCanvas, glowCtx, glowUsed, pack

	geo.start = function (name, tw, th) {
		id = name; TW = tw; TH = th
		bb.newProject('geckolib_model', { name, model_identifier: name, texture_width: tw, texture_height: th, box_uv: false, model_type: 'block' })
		canvas = document.createElement('canvas')
		canvas.width = tw; canvas.height = th
		ctx = canvas.getContext('2d')
		glowCanvas = document.createElement('canvas')
		glowCanvas.width = tw; glowCanvas.height = th
		glowCtx = glowCanvas.getContext('2d')
		glowUsed = false
		pack = { x: 1, y: 1, row: 0 }
	}
	/** A bone; rotation in degrees [x, y, z] about its pivot. */
	geo.bone = function (name, pivot, parent, rotation) {
		const group = new Group({ name, origin: pivot.slice(), rotation: rotation ? rotation.slice() : [0, 0, 0] })
		if (parent) group.addTo(parent)
		return group.init()
	}
	function place(w, h) {
		if (pack.x + w + 1 > TW) { pack.x = 1; pack.y += pack.row + 1; pack.row = 0 }
		if (pack.y + h + 1 > TH) throw new Error(`The ${TW} x ${TH} texture is too small.`)
		const spot = [pack.x, pack.y]
		pack.x += w + 1
		pack.row = Math.max(pack.row, h)
		return spot
	}
	const css = (c) => (Array.isArray(c) ? `rgba(${Math.round(c[0])},${Math.round(c[1])},${Math.round(c[2])},${(c[3] ?? 255) / 255})` : c)
	/** A box from lo to hi on a bone. seen: the faces to draw (default all). */
	geo.box = function (bone, name, lo, hi, paint, seen) {
		const [x0, y0, z0] = lo, [x1, y1, z1] = hi
		const faces = {}
		for (const [mine, theirs] of Object.entries(FACES)) {
			if (seen && !seen.includes(mine)) { faces[theirs] = { texture: null, uv: [0, 0, 0, 0] }; continue }
			const level = mine == 'up' || mine == 'down', across = mine == 'front' || mine == 'back'
			const width = level || across ? x1 - x0 : z1 - z0, height = level ? z1 - z0 : y1 - y0
			const w = Math.max(1, Math.round(width)), h = Math.max(1, Math.round(height))
			const [u, v] = place(w, h)
			faces[theirs] = { uv: [u, v, u + w, v + h] }
			for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
				const a = (i + 0.5) / w * width, b = (j + 0.5) / h * height
				let x, y, z
				if (theirs == 'north') { x = x1 - a; y = y1 - b; z = z0 }
				else if (theirs == 'south') { x = x0 + a; y = y1 - b; z = z1 }
				else if (theirs == 'east') { x = x1; y = y1 - b; z = z1 - a }
				else if (theirs == 'west') { x = x0; y = y1 - b; z = z0 + a }
				else if (theirs == 'up') { x = x0 + a; y = y1; z = z0 + b }
				else { x = x0 + a; y = y0; z = z1 - b }
				let c = paint(mine, x, y, z)
				if (!c) continue
				const glow = !Array.isArray(c) && typeof c == 'object' && c.glow
				if (!Array.isArray(c) && typeof c == 'object') c = c.c
				ctx.fillStyle = css(c)
				ctx.fillRect(u + i, v + j, 1, 1)
				if (glow) { glowCtx.fillStyle = css(c); glowCtx.fillRect(u + i, v + j, 1, 1); glowUsed = true }
			}
		}
		const cube = new Cube({ name, from: [x0, y0, z0], to: [x1, y1, z1], origin: bone.origin.slice(), box_uv: false, faces }).addTo(bone).init()
		cube.autouv = 0
		return cube
	}
	/** Pixels of a PNG as a function (u, v) -> [r, g, b, a], wrapping. */
	geo.image = async function (file) {
		const img = new Image()
		img.src = 'data:image/png;base64,' + fs.readFileSync(file).toString('base64')
		await new Promise((ok, no) => { img.onload = ok; img.onerror = no })
		const c = document.createElement('canvas'); c.width = img.width; c.height = img.height
		const g = c.getContext('2d'); g.drawImage(img, 0, 0)
		const d = g.getImageData(0, 0, img.width, img.height).data
		const W = img.width, H = img.width                 // first frame of an animated strip
		return (u, v) => {
			const x = ((Math.floor(u) % W) + W) % W, y = ((Math.floor(v) % H) + H) % H, k = (y * W + x) * 4
			return [d[k], d[k + 1], d[k + 2], d[k + 3]]
		}
	}
	/** A paint function reading a block texture by the face's place in the world. */
	geo.sample = function (px) {
		return (face, x, y, z) => {
			if (face == 'up' || face == 'down') return px(x, z)
			if (face == 'front' || face == 'back') return px(x, -y)
			return px(z, -y)
		}
	}
	/**
	 * Keyframe times in time order, each written with a decimal point ("2.0"). A JavaScript object lists keys like
	 * "2" and "24" before "1.99" whatever order they were added in, and GeckoLib reads keyframes in file order.
	 */
	function ordered(o) {
		if (!o || typeof o != 'object' || Array.isArray(o)) return o
		const keys = Object.keys(o)
		if (keys.length && keys.every((k) => k !== '' && !isNaN(Number(k)))) {
			const out = {}
			for (const k of keys.sort((a, b) => Number(a) - Number(b))) {
				const n = Number(k)
				out[Number.isInteger(n) ? n.toFixed(1) : String(n)] = ordered(o[k])
			}
			return out
		}
		const out = {}
		for (const k of keys) out[k] = ordered(o[k])
		return out
	}
	const png = (c, file) => fs.writeFileSync(file, Buffer.from(c.toDataURL('image/png').split(',')[1], 'base64'))
	/**
	 * Write the project beside the scripts, the .geo.json, the texture and its glow mask into the mod, and check them.
	 * animations: the content of <name>.animation.json (written as given), or nothing.
	 */
	geo.finish = async function (here, assets, animations) {
		await bb.addTexture(`${id}.png`, canvas)
		const file = path.join(assets, 'geckolib', 'models', 'block', `${id}.geo.json`)
		const tex = path.join(assets, 'textures', 'block', `${id}.png`)
		fs.mkdirSync(path.dirname(file), { recursive: true })
		bb.save(path.join(here, `${id}.bbmodel`))
		bb.exportGeo(file)
		bb.exportTexture(tex)
		const files = [file]
		if (glowUsed) png(glowCanvas, path.join(assets, 'textures', 'block', `${id}_glowmask.png`))
		if (animations) {
			const anim = path.join(assets, 'geckolib', 'animations', 'block', `${id}.animation.json`)
			fs.mkdirSync(path.dirname(anim), { recursive: true })
			fs.writeFileSync(anim, JSON.stringify(ordered(animations), null, '\t') + '\n')
			files.push(anim)
		}
		const check = bb.check(files, { strict: true })
		const m = bb.measure()
		return `${id}: ${m.bones} bones, ${m.cubes} cubes, texture ${TW} x ${TH} (used to row ${pack.y + pack.row}); GeckoLib loader: ${check.errors} errors, ${check.warnings} warnings`
	}
	return geo
}
