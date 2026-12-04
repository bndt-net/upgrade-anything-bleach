// Shared helpers for the armour that is built in Blockbench (GeckoBench) by the scripts in this folder.
//
//   const kit = require(path.join(here, 'kit.js'))(bb)
//
// Everything is given in the model file's own terms, as GeckoLib reads it: the wearer faces -Z, the wearer's
// right side is -X, Y is up, 16 units make one block. The body: head 24..32, torso x -4..4, y 12..24, z -2..2,
// right arm x -8..-4 (pivot -5, 22, 0), legs y 0..12 (pivots -2 and 2, 12, 0). Faces are named for the wearer:
// front, back, right, left, up, down. The texture has 2 pixels per unit, like the other armour; a box side
// thinner than half a unit still gets one pixel.
//
// Rules that keep the result clean in game (armour is drawn without back-face culling, so every face counts):
//   * sizes and places are multiples of 0.25, nothing is turned, so every edge is crisp;
//   * two faces never lie in the same plane where both can be seen;
//   * a face nobody can see is left out with `seen`.
//
// A script writes the plain texture (2 pixels per unit). Afterwards run the high-detail pass on the item:
//   python ModSource/tools/models/armor/hd_armor.py <item>
module.exports = function (bb) {
	const fs = require('node:fs'), path = require('node:path')
	const PX = 2
	const FACES = { front: 'north', back: 'south', right: 'east', left: 'west', up: 'up', down: 'down' }
	const kit = { PX }
	let id, TW, TH, canvas, ctx, pack

	/** Start an empty GeckoLib project with a texture of this size. */
	kit.start = function (name, tw, th) {
		id = name; TW = tw; TH = th
		bb.newProject('geckolib_model', { name, model_identifier: name, texture_width: tw, texture_height: th, box_uv: false })
		canvas = document.createElement('canvas')
		canvas.width = tw; canvas.height = th
		ctx = canvas.getContext('2d')
		pack = { x: 1, y: 1, row: 0 }
	}
	/** A bone. pivot in file terms; parent: a bone made earlier. */
	kit.bone = function (name, pivot, parent) {
		const group = new Group({ name, origin: [-pivot[0], pivot[1], pivot[2]] })
		if (parent) group.addTo(parent)
		return group.init()
	}
	/** The two bones GeckoLib's armour renderer moves with a body part, e.g. roots('bipedBody', 'armorBody', [0, 24, 0]). */
	kit.roots = function (biped, armor, pivot) {
		return kit.bone(armor, pivot, kit.bone(biped, pivot))
	}
	function place(w, h) {
		if (pack.x + w + 1 > TW) { pack.x = 1; pack.y += pack.row + 1; pack.row = 0 }
		if (pack.y + h + 1 > TH) throw new Error(`The ${TW} x ${TH} texture is too small.`)
		const spot = [pack.x, pack.y]
		pack.x += w + 1
		pack.row = Math.max(pack.row, h)
		return spot
	}
	/**
	 * A box from lo to hi (file terms) on a bone. paint(face, x, y, z) gives the colour of the pixel whose
	 * middle is at x, y, z on that face ('#rrggbb'), or null for a hole. seen: the faces to draw (default all).
	 * inflate: grow (or, below zero, shrink) the box by this much on every side without touching its picture;
	 * 0.05 is enough to lift a face out of a plane it would otherwise share, for instance with the second
	 * layer of the wearer's skin, which stands 0.25 off the body and 0.5 off the head.
	 */
	kit.box = function (bone, name, lo, hi, paint, seen, inflate) {
		// Blockbench's own space has X the other way round
		const x0 = -hi[0], x1 = -lo[0], y0 = lo[1], y1 = hi[1], z0 = lo[2], z1 = hi[2]
		const faces = {}
		for (const [mine, theirs] of Object.entries(FACES)) {
			if (seen && !seen.includes(mine)) { faces[theirs] = { texture: null, uv: [0, 0, 0, 0] }; continue }
			const level = mine == 'up' || mine == 'down', across = mine == 'front' || mine == 'back'
			const width = level || across ? x1 - x0 : z1 - z0, height = level ? z1 - z0 : y1 - y0
			const w = Math.max(1, Math.round(width * PX)), h = Math.max(1, Math.round(height * PX))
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
				const c = paint(mine, -x, y, z)
				if (!c) continue
				ctx.fillStyle = c
				ctx.fillRect(u + i, v + j, 1, 1)
			}
		}
		const cube = new Cube({ name, from: [x0, y0, z0], to: [x1, y1, z1], origin: bone.origin.slice(), box_uv: false, faces, inflate: inflate || 0 }).addTo(bone).init()
		cube.autouv = 0
		return cube
	}
	/**
	 * Write the Blockbench project beside the scripts and the two files the game reads, check them with
	 * GeckoLib's loader, and (pictures: a folder) draw the model from six sides.
	 */
	kit.finish = async function (here, pictures) {
		const assets = path.resolve(here, '../../../../src/main/resources/assets/bleachmod')
		await bb.addTexture(`${id}.png`, canvas)
		const project = path.join(here, `${id}.bbmodel`)
		const geo = path.join(assets, 'geckolib', 'models', 'armor', `${id}.geo.json`)
		const png = path.join(assets, 'textures', 'armor', `${id}.png`)
		bb.save(project)
		bb.exportGeo(geo)
		bb.exportTexture(png)
		const check = bb.check([geo], { strict: true })
		if (pictures) {
			fs.mkdirSync(pictures, { recursive: true })
			for (const angle of ['isometric_right', 'isometric_left', 'north', 'south', 'east', 'top']) {
				await bb.render({ output: path.join(pictures, `${id}_${angle}.png`), width: 560, height: 560, angle, background: '#8f97a6' })
			}
		}
		const m = bb.measure()
		return `${id}: ${m.bones} bones, ${m.cubes} cubes, texture ${TW} x ${TH}, used to row ${pack.y + pack.row}; GeckoLib loader: ${check.errors} errors, ${check.warnings} warnings`
	}
	/** Where the scripts are: beside this file. */
	kit.here = __dirname
	return kit
}
