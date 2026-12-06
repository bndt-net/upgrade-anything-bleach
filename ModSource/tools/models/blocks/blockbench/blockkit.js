// Shared helpers for the block models built in Blockbench (GeckoBench) by the scripts in this folder.
//
//   const kit = require(path.join(here, 'blockkit.js'))(bb)
//
// The models are vanilla Java block models (Blockbench's "Java Block/Item" format), not GeckoLib: the blocks have no
// GeckoLib renderer. Coordinates are the block model's own: 0..16 on each axis, Y up, the model drawn for a block
// facing north (its front at z = 0) unless the script says otherwise; the blockstate turns it.
//
//   kit.start(name, textures, {particle, ao})   empty project; textures = {key: 'bleachmod:block/x', ...}
//   kit.box(name, from, to, faces, opts)        one element
//   await kit.finish({pictures})                 writes <name>.bbmodel here, models/block/<name>.json, pictures
//
// faces: a texture key (all six faces, UV taken from the element's place in the block, as vanilla does), or an
// object whose keys are applied in this order: all, sides (n/s/e/w), ends (up/down), then single faces.
// A value is a key, {t: key, uv: [u0, v0, u1, v1], rot: 90, cull: 'north'} or null (no face); {t, v: [v0, v1]}
// keeps the automatic columns and takes the texture's rows v0..v1 (for textures painted in bands).
// opts: rot: {axis, angle, origin}; shade: false (written as shade_direction_override 'up'); glow: 0..15 (light_emission); cull: false (no automatic cullface).
// A face that lies on the block's boundary gets a cullface on its own (not for turned elements).
module.exports = function (bb) {
	const fs = require('node:fs'), path = require('node:path')
	const here = __dirname
	const assets = path.resolve(here, '../../../../src/main/resources/assets/bleachmod')
	const vanilla = path.resolve(here, '../../../../../References/ModdingDocs/minecraft-sources-26.3/assets/minecraft')
	const SIDES = ['north', 'south', 'east', 'west'], ENDS = ['up', 'down'], ALL = SIDES.concat(ENDS)
	const kit = { here, assets }
	let id, texs, keys, refs, extras, opts

	function textureFile(ref) {
		const [ns, rest] = ref.includes(':') ? ref.split(':') : ['minecraft', ref]
		if (ns == 'bleachmod') return path.join(assets, 'textures', rest + '.png')
		return path.join(vanilla, 'textures', rest + '.png')
	}
	/** Start an empty Java block project. textures: {key: 'namespace:block/name'}. */
	kit.start = async function (name, textures, options = {}) {
		id = name; texs = {}; keys = Object.keys(textures); refs = textures; extras = []; opts = options
		if (Project) await Project.close(true)
		bb.newProject('java_block', { name })
		const seen = new Set()
		for (const [key, ref] of Object.entries(textures)) {
			if (seen.has(ref)) throw new Error(`${name}: ${ref} is given twice (Blockbench keeps one texture per file); use one key`)
			seen.add(ref)
			const file = textureFile(ref)
			if (!fs.existsSync(file)) throw new Error(`${name}: texture ${ref} not found at ${file}`)
			const t = await bb.loadTexture(file)
			t.id = key
			texs[key] = t
		}
		const p = options.particle || keys[0]
		texs[p].particle = true
	}
	/** The UV vanilla gives a face by default: the face's own place in the block. */
	function autoUV(face, f, t) {
		const [x1, y1, z1] = f, [x2, y2, z2] = t
		switch (face) {
			case 'down': return [x1, 16 - z2, x2, 16 - z1]
			case 'up': return [x1, z1, x2, z2]
			case 'north': return [16 - x2, 16 - y2, 16 - x1, 16 - y1]
			case 'south': return [x1, 16 - y2, x2, 16 - y1]
			case 'west': return [z1, 16 - y2, z2, 16 - y1]
			case 'east': return [16 - z2, 16 - y2, 16 - z1, 16 - y1]
		}
	}
	/** Shift a UV rectangle back into 0..16 when the element pokes outside the block. */
	function wrapUV(uv) {
		let [u0, v0, u1, v1] = uv
		const du = u0 < 0 ? -Math.floor(Math.min(u0, u1) / 16) * 16 : Math.max(u0, u1) > 16 ? -Math.floor((Math.min(u0, u1)) / 16) * 16 : 0
		const dv = v0 < 0 ? -Math.floor(Math.min(v0, v1) / 16) * 16 : Math.max(v0, v1) > 16 ? -Math.floor((Math.min(v0, v1)) / 16) * 16 : 0
		;[u0, u1, v0, v1] = [u0 + du, u1 + du, v0 + dv, v1 + dv]
		const clamp = (v) => Math.max(0, Math.min(16, v))
		return [clamp(u0), clamp(v0), clamp(u1), clamp(v1)]
	}
	function onBoundary(face, f, t) {
		return (face == 'down' && f[1] == 0) || (face == 'up' && t[1] == 16) || (face == 'north' && f[2] == 0) ||
			(face == 'south' && t[2] == 16) || (face == 'west' && f[0] == 0) || (face == 'east' && t[0] == 16)
	}
	/** One element. See the top of the file. */
	kit.box = function (name, from, to, faces, o = {}) {
		const spec = {}
		if (typeof faces == 'string') faces = { all: faces }
		for (const group of ['all', 'sides', 'ends']) {
			if (!(group in faces)) continue
			for (const f of group == 'all' ? ALL : group == 'sides' ? SIDES : ENDS) spec[f] = faces[group]
		}
		for (const f of ALL) if (f in faces) spec[f] = faces[f]
		const out = {}
		for (const f of ALL) {
			let s = spec[f]
			if (s === undefined || s === null) { out[f] = { texture: null, uv: [0, 0, 0, 0] }; continue }
			if (typeof s == 'string') s = { t: s }
			if (!texs[s.t]) throw new Error(`${id}/${name}: no texture "${s.t}"`)
			let uv = s.uv == 'full' ? [0, 0, 16, 16] : (s.uv || wrapUV(autoUV(f, from, to)))
			if (s.v) uv = [uv[0], s.v[0], uv[2], s.v[1]]          // keep the place across, take these rows
			const face = { texture: texs[s.t].uuid, uv }
			if (s.rot) face.rotation = s.rot
			if (s.cull) face.cullface = s.cull
			else if (!o.rot && o.cull !== false && onBoundary(f, from, to)) face.cullface = f
			out[f] = face
		}
		const data = { name, from: from.slice(), to: to.slice(), faces: out, autouv: 0, box_uv: false }
		if (o.rot) {
			const r = [0, 0, 0]
			r['xyz'.indexOf(o.rot.axis)] = o.rot.angle
			data.rotation = r
			data.origin = o.rot.origin
		} else data.origin = [8, 8, 8]
		const cube = new Cube(data).addTo().init()
		cube.autouv = 0
		extras.push({ shade: o.shade, glow: o.glow })
		return cube
	}
	/** Several boxes from one list: [[name, from, to, faces, opts], ...]. */
	kit.boxes = function (list) { for (const b of list) kit.box(...b) }

	function fmt(v) {
		// readable JSON: numbers and number lists inline, faces one per line
		const num = (n) => String(Math.round(n * 1000) / 1000)
		const line = (o) => '{' + Object.entries(o).map(([k, x]) => JSON.stringify(k) + ': ' +
			(Array.isArray(x) ? '[' + x.map(num).join(', ') + ']' : typeof x == 'number' ? num(x) : JSON.stringify(x))).join(', ') + '}'
		let s = '{\n'
		const top = Object.entries(v)
		top.forEach(([k, x], i) => {
			const comma = i < top.length - 1 ? ',' : ''
			if (k == 'textures') {
				s += '  "textures": {\n' + Object.entries(x).map(([a, b]) => `    ${JSON.stringify(a)}: ${JSON.stringify(b)}`).join(',\n') + '\n  }' + comma + '\n'
			} else if (k == 'elements') {
				s += '  "elements": [\n' + x.map((e) => {
					const parts = []
					for (const [a, b] of Object.entries(e)) {
						if (a == 'faces') {
							parts.push('      "faces": {\n' + Object.entries(b).map(([f, d]) => `        ${JSON.stringify(f)}: ${line(d)}`).join(',\n') + '\n      }')
						} else if (a == 'rotation') parts.push(`      "rotation": ${line(b)}`)
						else parts.push(`      ${JSON.stringify(a)}: ${Array.isArray(b) ? '[' + b.map(num).join(', ') + ']' : JSON.stringify(b)}`)
					}
					return '    {\n' + parts.join(',\n') + '\n    }'
				}).join(',\n') + '\n  ]' + comma + '\n'
			} else s += `  ${JSON.stringify(k)}: ${JSON.stringify(x)}${comma}\n`
		})
		return s + '}\n'
	}
	/** The model as the game reads it. */
	kit.model = function () {
		const raw = Codecs.java_block.compile({ raw: true })
		const textures = { particle: raw.textures.particle || refs[opts.particle || keys[0]] }
		for (const k of keys) textures[k] = raw.textures[k] || refs[k]
		const used = new Set()
		const elements = raw.elements.map((e, i) => {
			const x = extras[i] || {}
			const out = { name: e.name, from: e.from, to: e.to }
			if (e.rotation && e.rotation.angle) out.rotation = { angle: e.rotation.angle, axis: e.rotation.axis, origin: e.rotation.origin }
			// 26.3 dropped "shade": false; this is its replacement (shade as if facing up: full brightness)
			if (x.shade === false) out.shade_direction_override = 'up'
			if (x.glow) out.light_emission = x.glow
			out.faces = e.faces
			for (const f of Object.values(e.faces)) {
				if (f.texture == '#missing') throw new Error(`${id}/${e.name}: a face has no texture`)
				used.add(f.texture.slice(1))
			}
			return out
		})
		for (const k of keys) if (!used.has(k) && k != (opts.particle || keys[0])) delete textures[k]
		for (const k in textures) if (!textures[k].includes(':')) textures[k] = 'minecraft:' + textures[k]   // Blockbench leaves it off
		const model = { parent: 'minecraft:block/block' }
		if (opts.ao === false) model.ambientocclusion = false
		model.textures = textures
		model.elements = elements
		return model
	}
	const VIEWS = ['isometric_right', 'isometric_left', 'north', 'top']
	/** Four views side by side in one picture. */
	kit.picture = async function (file, cell = 360) {
		const canvas = document.createElement('canvas')
		canvas.width = cell * VIEWS.length; canvas.height = cell
		const ctx = canvas.getContext('2d')
		ctx.fillStyle = '#8f97a6'; ctx.fillRect(0, 0, canvas.width, canvas.height)
		for (let i = 0; i < VIEWS.length; i++) {
			const r = await bb.render({ width: cell, height: cell, angle: VIEWS[i], margin: 1.25 })
			const img = new Image(); img.src = 'data:image/png;base64,' + r.png.toString('base64')
			await new Promise((ok, no) => { img.onload = ok; img.onerror = no })
			ctx.drawImage(img, i * cell, 0)
		}
		fs.mkdirSync(path.dirname(file), { recursive: true })
		fs.writeFileSync(file, Buffer.from(canvas.toDataURL('image/png').split(',')[1], 'base64'))
	}
	/** Write the project beside the scripts, the model into the mod, and (pictures: a folder) its picture. */
	kit.finish = async function (o = {}) {
		const model = kit.model()
		bb.save(path.join(here, `${id}.bbmodel`))
		const file = path.join(assets, 'models', 'block', `${id}.json`)
		fs.writeFileSync(file, fmt(model))
		if (o.pictures) await kit.picture(path.join(o.pictures, `${id}.png`))
		return `${id}: ${model.elements.length} elements -> ${path.relative(path.resolve(here, '../../../..'), file)}`
	}
	/** Arguments every script takes: --pictures <folder>. */
	kit.options = function (args) {
		const o = bb.parseArgs(args.filter((a) => a != '--'), { value: ['pictures'] })
		return { pictures: o.pictures && path.resolve(String(o.pictures)) }
	}
	return kit
}
