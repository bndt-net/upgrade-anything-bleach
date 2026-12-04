// Shared helpers for the mob models that are remade in Blockbench (GeckoBench) by the scripts in this folder.
//
//   const path = require('node:path')
//   const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
//
// Run every script from the project folder (the one that holds ModSource):
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\<id>.js
//
// Nothing here writes into ModSource. A script writes
//   BlockbenchRemake\projects\<id>.bbmodel                      the Blockbench project
//   BlockbenchRemake\resources\assets\bleachmod\...             the files the game would read (mod layout)
//   BlockbenchRemake\pictures\<id>\                             compare.png (current above, remake below), poses
//
// Everything is given in the model file's own terms, as GeckoLib reads it:
//   * 16 units make one block; Y is up; the ground is Y = 0;
//   * the mob faces -Z (its front is the 'front' face, toward smaller Z);
//   * the mob's RIGHT side is -X, its LEFT side is +X.
// Rotations are in degrees, as written in a .geo.json:
//   * [a, 0, 0]  tips the top of a part toward the FRONT (a > 0) or the back (a < 0);
//   * [0, a, 0]  turns the front of a part toward the mob's RIGHT (a > 0);
//   * [0, 0, a]  tips the top of a part toward the mob's LEFT, +X (a > 0).
// Always look at the picture after turning something; do not trust a sign you have not seen.
//
// Two visible faces must never lie in the same plane on top of each other: they flicker in game. Offset one of
// them by 0.05 or more, or give its box `inflate`.
module.exports = function (bb) {
	const fs = require('node:fs'), path = require('node:path')
	const ROOT = path.resolve(__dirname, '..')
	const MOD = path.resolve(ROOT, '..', 'ModSource', 'src', 'main', 'resources', 'assets', 'bleachmod')
	const FACES = { front: 'north', back: 'south', right: 'east', left: 'west', up: 'up', down: 'down' }
	const AXIS = { x: 0, y: 1, z: 2 }
	const kit = { ROOT, MOD }
	let id, PX, todo, hidden

	// ------------------------------------------------------------------------------------------- colours
	/** '#rrggbb' to [r, g, b]. */
	kit.rgb = (hex) => [1, 3, 5].map(i => parseInt(hex.slice(i, i + 2), 16))
	kit.hex = (rgb) => '#' + rgb.map(v => Math.max(0, Math.min(255, Math.round(v))).toString(16).padStart(2, '0')).join('')
	/** A colour made lighter (f > 1) or darker (f < 1). */
	kit.scale = (hex, f) => kit.hex(kit.rgb(hex).map(v => v * f))
	/** Between two colours: t = 0 gives a, t = 1 gives b. */
	kit.mix = (a, b, t) => { const p = kit.rgb(a), q = kit.rgb(b); return kit.hex(p.map((v, i) => v + (q[i] - v) * t)) }
	/** A repeatable random number from 0 to 1 for whole numbers a, b, c (and a seed). */
	kit.rand = function (a, b, c, seed = 0) {
		let h = (Math.imul(a | 0, 374761393) + Math.imul(b | 0, 668265263) + Math.imul(c | 0, 2147483647) + Math.imul(seed | 0, 1274126177)) | 0
		h = Math.imul(h ^ (h >>> 13), 1274126177)
		return ((h ^ (h >>> 16)) >>> 0) / 4294967295
	}
	/** Smooth noise from 0 to 1 at a point; size is how many units one blob covers. */
	kit.noise = function (x, y, z, size = 4, seed = 0) {
		const fx = x / size, fy = y / size, fz = z / size
		const x0 = Math.floor(fx), y0 = Math.floor(fy), z0 = Math.floor(fz)
		const s = (t) => t * t * (3 - 2 * t)
		const tx = s(fx - x0), ty = s(fy - y0), tz = s(fz - z0)
		let v = 0
		for (let i = 0; i < 8; i++) {
			const dx = i & 1, dy = (i >> 1) & 1, dz = (i >> 2) & 1
			v += kit.rand(x0 + dx, y0 + dy, z0 + dz, seed) * (dx ? tx : 1 - tx) * (dy ? ty : 1 - ty) * (dz ? tz : 1 - tz)
		}
		return v
	}
	/**
	 * A paint function for a material. base: '#rrggbb', or a function (p) => '#rrggbb' | null | {c, glow: true}
	 * for patterns (p is described at kit.box). Options:
	 *   noise  0.05   random lighter and darker pixels (0 for none)
	 *   rim    0.07   the top row of every side face a little lighter, the other edge pixels darker, so a box
	 *                 reads as rounded (0 for none)
	 *   light  {up, down, front, back, left, right}  brightness of each face; the game shades faces too, keep it mild
	 *   shade  (p) => factor   anything else, e.g. darker toward the feet or under an overhang
	 */
	kit.surface = function (base, o = {}) {
		const noise = o.noise ?? 0.05, rim = o.rim ?? 0.07
		const light = Object.assign({ up: 1.05, down: 0.8, front: 1, back: 0.94, left: 0.97, right: 0.97 }, o.light)
		const face_no = { up: 1, down: 2, front: 3, back: 4, left: 5, right: 6 }
		return function (p) {
			let c = typeof base == 'function' ? base(p) : base
			if (!c) return null
			let glow = false
			if (typeof c == 'object') { glow = c.glow; c = c.c }
			if (glow) return { c, glow }
			let f = light[p.face] ?? 1
			if (noise) f *= 1 + (kit.rand(Math.round(p.x * 4), Math.round(p.y * 4), Math.round(p.z * 4), face_no[p.face]) - 0.5) * 2 * noise
			if (rim && p.w >= 3 && p.h >= 3) {
				const side = p.face != 'up' && p.face != 'down'
				if (side && p.j == 0) f *= 1 + rim * 0.7
				else if (p.i == 0 || p.j == 0 || p.i == p.w - 1 || p.j == p.h - 1) f *= 1 - rim
			}
			if (o.shade) f *= o.shade(p)
			return kit.scale(c, f)
		}
	}

	// ------------------------------------------------------------------------------------------- building
	/** Start an empty GeckoLib project. px: texture pixels per model unit (1 for most mobs, 2 for small ones). */
	kit.start = function (name, options = {}) {
		id = name; PX = options.px || 1; todo = []; hidden = []
		bb.newProject('geckolib_model', { name, model_identifier: name, texture_width: 64, texture_height: 64, box_uv: false, modid: 'bleachmod' })
	}
	const flipRot = (v) => [-v[0], -v[1], v[2]], flipPos = (v) => [-v[0], v[1], v[2]]
	const group = (which) => which instanceof Group ? which : bb.bone(which)

	/** A bone. pivot: the point it turns about. parent: a bone (or its name) made earlier. rot: its rest rotation. */
	kit.bone = function (name, pivot, parent, rot) {
		const g = new Group({ name, origin: flipPos(pivot), rotation: rot ? flipRot(rot) : [0, 0, 0] })
		if (parent) g.addTo(group(parent))
		return g.init()
	}
	/** A named point on a bone that code can ask for (where a Cero starts, where a blade tip is). */
	kit.locator = (name, bone, at) => bb.addLocator(name, group(bone), { position: flipPos(at) })

	/**
	 * A box from lo to hi on a bone.
	 * paint(p) gives the colour of one texture pixel: '#rrggbb', null for a hole, or {c: '#rrggbb', glow: true}
	 * for a pixel that also goes on the glow mask (drawn at full brightness in the dark: eyes, Cero, markings).
	 *   p.face   'front', 'back', 'left', 'right', 'up' or 'down'
	 *   p.x, p.y, p.z   where the middle of the pixel is on the box (before the box is turned)
	 *   p.i, p.j, p.w, p.h   the pixel's column and row on the face (0, 0 is top left) and the face's size in pixels
	 * Options:
	 *   rot, pivot   turn the box by rot about pivot (default pivot: the bone's)
	 *   inflate      grow the box on every side without changing its picture
	 *   hide         faces not to draw, e.g. ['down', 'back'] where they can never be seen
	 *   px           pixels per unit for this box, if it needs finer or coarser paint than the rest
	 */
	kit.box = function (bone, name, lo, hi, paint, o = {}) {
		bone = group(bone)
		lo = lo.slice(); hi = hi.slice()
		for (let k = 0; k < 3; k++) if (lo[k] > hi[k]) [lo[k], hi[k]] = [hi[k], lo[k]]
		const x0 = -hi[0], x1 = -lo[0], y0 = lo[1], y1 = hi[1], z0 = lo[2], z1 = hi[2]
		const px = o.px || PX
		const faces = {}, mine_faces = []
		for (const [mine, theirs] of Object.entries(FACES)) {
			if (o.hide && o.hide.includes(mine)) { faces[theirs] = { texture: null, uv: [0, 0, 0, 0] }; continue }
			const level = mine == 'up' || mine == 'down', across = mine == 'front' || mine == 'back'
			const width = level || across ? x1 - x0 : z1 - z0, height = level ? z1 - z0 : y1 - y0
			const w = Math.max(1, Math.round(width * px)), h = Math.max(1, Math.round(height * px))
			faces[theirs] = { uv: [0, 0, w, h] }
			mine_faces.push({ mine, theirs, width, height, w, h })
		}
		const cube = new Cube({
			name, from: [x0, y0, z0], to: [x1, y1, z1], box_uv: false, faces, inflate: o.inflate || 0,
			origin: o.pivot ? flipPos(o.pivot) : bone.origin.slice(), rotation: o.rot ? flipRot(o.rot) : [0, 0, 0],
		}).addTo(bone).init()
		cube.autouv = 0
		for (const f of mine_faces) todo.push({ ...f, cube, name, paint, box: [x0, y0, z0, x1, y1, z1] })
		for (const mine of o.hide || []) hidden.push([cube, FACES[mine]])
		return cube
	}

	/**
	 * A box with its edges cut off (five boxes that do not overlap), so it reads as rounded.
	 *   bevel   how much is cut from each edge: a number or [x, y, z] (default 1)
	 *   axes    'xyz' (default: every edge) or two letters for the edges that run along the third axis only:
	 *           'xz' rounds a standing limb or torso, 'xy' something that points front to back
	 * Other options as kit.box.
	 */
	kit.round = function (bone, name, lo, hi, paint, o = {}) {
		lo = lo.slice(); hi = hi.slice()
		for (let k = 0; k < 3; k++) if (lo[k] > hi[k]) [lo[k], hi[k]] = [hi[k], lo[k]]
		const raw = o.bevel ?? 1
		const b = (Array.isArray(raw) ? raw : [raw, raw, raw]).map((v, k) => Math.max(0, Math.min(v, (hi[k] - lo[k]) / 2 - 0.01)))
		const axes = (o.axes || 'xyz').split('').map(c => AXIS[c])
		const made = []
		const part = (suffix, shrink, band) => {
			const l = lo.slice(), h = hi.slice()
			for (const k of shrink) { l[k] += b[k]; h[k] -= b[k] }
			if (band) { const [k, top] = band; if (top) l[k] = hi[k] - b[k]; else h[k] = lo[k] + b[k] }
			if (l.some((v, k) => h[k] - v <= 0)) return
			made.push(kit.box(bone, name + suffix, l, h, paint, o))
		}
		if (axes.length == 3) {
			part('', [1, 2])
			part('_top', [0, 2], [1, true]); part('_bottom', [0, 2], [1, false])
			part('_front', [0, 1], [2, false]); part('_back', [0, 1], [2, true])
		} else {
			const [u, v] = axes
			part('', [v])
			part('_a', [u], [v, false]); part('_b', [u], [v, true])
		}
		return made
	}

	/**
	 * A limb or body that changes size along its length: `steps` boxes stacked along an axis.
	 *   axis    'y' (default), 'x' or 'z': the direction it runs in
	 *   a, b    the centre of each end, [x, y, z]; the ends may be offset sideways, which slants the limb in steps
	 *   ra, rb  the full size at each end across the other two axes, in x, y, z order without the axis
	 *           (axis 'y': [width x, depth z]; axis 'z': [width x, height y]; axis 'x': [height y, depth z])
	 *   steps   how many boxes (default 3)
	 *   bevel   cut the edges that run along the limb by this much (default 0: plain boxes)
	 *   curve   0 (default) changes size evenly; above 0 bulges in the middle (a muscle), by that many units
	 * Other options as kit.box.
	 */
	kit.taper = function (bone, name, paint, o) {
		const ai = AXIS[o.axis || 'y'], others = [0, 1, 2].filter(k => k != ai)
		const n = o.steps || 3, made = []
		for (let k = 0; k < n; k++) {
			const t0 = k / n, t1 = (k + 1) / n, tm = (t0 + t1) / 2
			const bulge = (o.curve || 0) * Math.sin(Math.PI * tm)
			const size = [0, 1].map(j => o.ra[j] + (o.rb[j] - o.ra[j]) * tm + bulge)
			const lo = [0, 0, 0], hi = [0, 0, 0]
			lo[ai] = o.a[ai] + (o.b[ai] - o.a[ai]) * t0
			hi[ai] = o.a[ai] + (o.b[ai] - o.a[ai]) * t1
			others.forEach((axis, j) => {
				const c = o.a[axis] + (o.b[axis] - o.a[axis]) * tm
				lo[axis] = c - size[j] / 2; hi[axis] = c + size[j] / 2
			})
			if (o.bevel) made.push(...kit.round(bone, `${name}_${k}`, lo, hi, paint, { ...o, axes: 'xyz'.split('').filter((c, i) => i != ai).join(''), bevel: o.bevel }))
			else made.push(kit.box(bone, `${name}_${k}`, lo, hi, paint, o))
		}
		return made
	}

	/**
	 * A rounded lump (head, belly, shoulder, eye): slices stacked along an axis, each cut at the corners.
	 *   c       the centre, [x, y, z]
	 *   r       the half size on each axis, [rx, ry, rz]
	 *   slices  how many (default: about one for every 1.5 units, at least 3)
	 *   axis    the axis the slices are stacked along (default 'y')
	 *   flat    0 to 1: how square the lump stays (0 = a true ball, 0.5 = a soft box; default 0.25)
	 * Other options as kit.box.
	 */
	kit.ball = function (bone, name, c, r, paint, o = {}) {
		const ai = AXIS[o.axis || 'y'], others = [0, 1, 2].filter(k => k != ai)
		const n = o.slices || Math.max(3, Math.round(2 * r[ai] / 1.5)), flat = o.flat ?? 0.25
		const made = []
		for (let k = 0; k < n; k++) {
			const t0 = -1 + 2 * k / n, t1 = -1 + 2 * (k + 1) / n, tm = (t0 + t1) / 2
			const s = Math.sqrt(Math.max(0, 1 - tm * tm)) * (1 - flat) + flat
			const lo = [0, 0, 0], hi = [0, 0, 0]
			lo[ai] = c[ai] + r[ai] * t0; hi[ai] = c[ai] + r[ai] * t1
			for (const axis of others) { lo[axis] = c[axis] - r[axis] * s; hi[axis] = c[axis] + r[axis] * s }
			const least = Math.min(...others.map(axis => r[axis] * s))
			if (least >= 1.5) made.push(...kit.round(bone, `${name}_${k}`, lo, hi, paint, { ...o, axes: 'xyz'.split('').filter((ch, i) => i != ai).join(''), bevel: others.map(axis => r[axis] * s * 0.3).reduce((list, v, j) => { list[others[j]] = v; return list }, [0, 0, 0]) }))
			else made.push(kit.box(bone, `${name}_${k}`, lo, hi, paint, o))
		}
		return made
	}

	/**
	 * A curved chain of short boxes in one plane: a horn, tusk, tail, spine, hair lock or claw.
	 *   at      where it starts, [x, y, z]
	 *   plane   'yz' (default) curves front to back: angle 0 points up, 90 to the front, -90 to the back, 180 down
	 *           'xy' curves side to side: angle 0 points up, 90 to the mob's left (+X), -90 to its right
	 *           'xz' lies flat: angle 0 points back (+Z), 90 to the mob's left, 180 to the front
	 *   angle   the direction of the first box, in degrees
	 *   bend    degrees added at every further box: a number, or (k) => degrees
	 *   count   how many boxes
	 *   len     the length of each box: a number, or (k) => length
	 *   size    [a, b] thickness of the first box; size_end: of the last one (default: the same)
	 *   overlap how far each box reaches into the one before (default 0.3 of its thickness)
	 * Returns {at, angle}: where the chain ended, to hang something on its tip. Other options as kit.box.
	 * To aim a chain out of its plane, put it on a bone of its own and turn the bone.
	 */
	kit.arc = function (bone, name, paint, o) {
		const plane = o.plane || 'yz', n = o.count, D = Math.PI / 180
		let at = o.at.slice(), angle = o.angle || 0
		const end = o.size_end || o.size
		for (let k = 0; k < n; k++) {
			const t = n > 1 ? k / (n - 1) : 0
			const a = o.size[0] + (end[0] - o.size[0]) * t, b = o.size[1] + (end[1] - o.size[1]) * t
			const len = typeof o.len == 'function' ? o.len(k) : o.len
			let lo, hi, rot, dir
			if (plane == 'yz') {
				lo = [at[0] - a / 2, at[1], at[2] - b / 2]; hi = [at[0] + a / 2, at[1] + len, at[2] + b / 2]
				rot = [angle, 0, 0]; dir = [0, Math.cos(angle * D), -Math.sin(angle * D)]
			} else if (plane == 'xy') {
				lo = [at[0] - a / 2, at[1], at[2] - b / 2]; hi = [at[0] + a / 2, at[1] + len, at[2] + b / 2]
				rot = [0, 0, angle]; dir = [Math.sin(angle * D), Math.cos(angle * D), 0]
			} else {
				lo = [at[0] - a / 2, at[1] - b / 2, at[2]]; hi = [at[0] + a / 2, at[1] + b / 2, at[2] + len]
				rot = [0, angle, 0]; dir = [Math.sin(angle * D), 0, Math.cos(angle * D)]
			}
			kit.box(bone, `${name}_${k}`, lo, hi, paint, { ...o, rot, pivot: at.slice() })
			const step = len - (o.overlap ?? 0.3) * Math.min(a, b)
			at = at.map((v, i) => v + dir[i] * step)
			angle += typeof o.bend == 'function' ? o.bend(k) : (o.bend || 0)
		}
		return { at, angle }
	}

	/** Build both sides: fn(-1, 'right') then fn(1, 'left'). Multiply every x by the first argument. */
	kit.sides = (fn) => { fn(-1, 'right'); fn(1, 'left') }

	// ------------------------------------------------------------------------------------------- animations
	/** A new animation. loop: 'loop', 'once' or 'hold' (stays on the last frame, e.g. misc.die). */
	kit.anim = (name, loop, length) => bb.addAnimation(name, { loop, length })
	/** A keyframe, in the file's terms. channel: 'rotation' (degrees), 'position' or 'scale'. easing: e.g. 'easeInOutSine'. */
	kit.key = function (animation, bone, channel, time, v, easing) {
		const value = channel == 'rotation' ? flipRot(v) : channel == 'position' ? flipPos(v) : v
		return bb.addKeyframe(animation, group(bone), channel, time, value, easing ? { easing } : {})
	}
	/**
	 * Take the animations of the mod's current model of this mob (or of `from`, another mob's id) and put them on
	 * this one. A track moves the bone of the same name; map: {old_name: 'new_name'} renames, and a track whose
	 * bone this model does not have is left out and listed in the result.
	 *   only, skip   lists of animation names
	 *   pos          position keyframes are multiplied by this (a number, or {bone: number}) when the remake is
	 *                bigger or smaller than the current model
	 * Returns {animations: [...], dropped: [bone names]}. Add or replace animations afterwards with kit.anim.
	 */
	kit.borrow = function (o = {}) {
		const file = path.join(MOD, 'geckolib', 'animations', 'entity', `${o.from || id}.animation.json`)
		if (!fs.existsSync(file)) bb.fail(`No animation file to borrow from: ${file}`)
		const dropped = new Set(), names = []
		for (const [aname, a] of Object.entries(JSON.parse(fs.readFileSync(file, 'utf-8')).animations)) {
			if (o.only && !o.only.includes(aname)) continue
			if (o.skip && o.skip.includes(aname)) continue
			const loop = a.loop === true || a.loop == 'loop' ? 'loop' : a.loop == 'hold_on_last_frame' ? 'hold' : 'once'
			const animation = bb.addAnimation(aname, { loop, length: a.animation_length || 0 })
			for (const [old, channels] of Object.entries(a.bones || {})) {
				const name = (o.map && o.map[old]) || old
				const g = Group.all.find(x => x.name == name)
				if (!g) { dropped.add(old); continue }
				const k = typeof o.pos == 'number' ? o.pos : (o.pos && (o.pos[name] ?? o.pos[old])) || 1
				for (const [channel, frames] of Object.entries(channels)) {
					const list = Array.isArray(frames) || typeof frames != 'object' || frames.vector || frames.post ? { 0: frames } : frames
					for (const [time, raw] of Object.entries(list)) {
						let v = Array.isArray(raw) ? raw : typeof raw == 'object' ? (raw.vector || raw.post) : [raw, raw, raw]
						if (channel == 'rotation') v = flipRot(v)
						else if (channel == 'position') v = flipPos(v).map(n => typeof n == 'number' ? n * k : n)
						bb.addKeyframe(animation, g, channel, parseFloat(time), v)
					}
				}
			}
			if (!animation.calculateSnappingFromKeyframes()) animation.snapping = 120
			animation.length = a.animation_length || animation.length
			names.push(aname)
		}
		return { animations: names, dropped: [...dropped] }
	}

	// ------------------------------------------------------------------------------------------- finishing
	const SIZES = [[64, 64], [128, 64], [128, 128], [256, 128], [256, 256], [512, 256], [512, 512], [1024, 512], [1024, 1024], [2048, 1024], [2048, 2048]]
	function pack(W, H) {
		let x = 0, y = 0, row = 0
		for (const f of todo) {
			if (f.w > W) return false
			if (x + f.w > W) { x = 0; y += row; row = 0 }
			if (y + f.h > H) return false
			f.u = x; f.v = y
			x += f.w; row = Math.max(row, f.h)
		}
		return true
	}
	async function paintTexture() {
		todo.sort((p, q) => q.h - p.h || q.w - p.w)
		const size = SIZES.find(([W, H]) => pack(W, H))
		if (!size) bb.fail('The model needs a texture larger than 2048 x 2048. Use fewer or coarser faces (px).')
		const [TW, TH] = size
		const canvas = document.createElement('canvas'), glow = document.createElement('canvas')
		canvas.width = glow.width = TW; canvas.height = glow.height = TH
		const ctx = canvas.getContext('2d'), gctx = glow.getContext('2d')
		let glowing = 0
		for (const f of todo) {
			const [x0, y0, z0, x1, y1, z1] = f.box
			for (let j = 0; j < f.h; j++) for (let i = 0; i < f.w; i++) {
				const a = (i + 0.5) / f.w * f.width, b = (j + 0.5) / f.h * f.height
				let x, y, z
				if (f.theirs == 'north') { x = x1 - a; y = y1 - b; z = z0 }
				else if (f.theirs == 'south') { x = x0 + a; y = y1 - b; z = z1 }
				else if (f.theirs == 'east') { x = x1; y = y1 - b; z = z1 - a }
				else if (f.theirs == 'west') { x = x0; y = y1 - b; z = z0 + a }
				else if (f.theirs == 'up') { x = x0 + a; y = y1; z = z0 + b }
				else { x = x0 + a; y = y0; z = z1 - b }
				let c = f.paint({ face: f.mine, x: -x, y, z, i, j, w: f.w, h: f.h, name: f.name })
				if (!c) continue
				let lit = false
				if (typeof c == 'object') { lit = c.glow; c = c.c }
				ctx.fillStyle = c
				ctx.fillRect(f.u + i, f.v + j, 1, 1)
				if (lit) { gctx.fillStyle = typeof lit == 'string' ? lit : c; gctx.fillRect(f.u + i, f.v + j, 1, 1); glowing++ }
			}
			f.cube.faces[f.theirs].uv = [f.u, f.v, f.u + f.w, f.v + f.h]
		}
		Project.texture_width = TW; Project.texture_height = TH
		await bb.addTexture(`${id}.png`, canvas)
		for (const [cube, face] of hidden) cube.faces[face].texture = null
		if (glowing) await bb.loadGlowmask(glow)
		Canvas.updateAll()
		return { size, glowing }
	}
	const toPng = (canvas) => Buffer.from(canvas.toDataURL().split(',')[1], 'base64')

	/**
	 * Paint and pack the texture, save the Blockbench project, export the files the game reads, check them with
	 * GeckoLib's loader and draw the pictures. Returns a text summary; print it with `return`.
	 *   poses   [[animation, seconds], ...] extra pictures of the remake in a pose (default: walk and strike if present)
	 *   compare false to skip the picture against the current model
	 */
	kit.finish = async function (o = {}) {
		const painted = await paintTexture()
		const project = path.join(ROOT, 'projects', `${id}.bbmodel`)
		const out = path.join(ROOT, 'resources', 'assets', 'bleachmod')
		const geo = path.join(out, 'geckolib', 'models', 'entity', `${id}.geo.json`)
		const anim = path.join(out, 'geckolib', 'animations', 'entity', `${id}.animation.json`)
		const files = [geo]
		bb.save(project)
		bb.exportGeo(geo)
		bb.exportTexture(path.join(out, 'textures', 'entity', `${id}.png`))
		if (painted.glowing) bb.exportGlowmask(path.join(out, 'textures', 'entity', `${id}_glowmask.png`))
		if (Animation.all.length) { bb.exportAnimations(anim); files.push(anim) }
		const check = bb.check(files)
		const problems = check.results.flatMap(r => [...r.errors, ...r.warnings].map(e => `${path.basename(r.file)}: ${e}`))
		const now = bb.measure()
		const pictures = path.join(ROOT, 'pictures', id)
		fs.mkdirSync(pictures, { recursive: true })
		const BG = '#8f97a6'
		const shots = async (scale) => ({
			front: await bb.toImage((await bb.renderFlat({ view: 'front', scale })).png),
			side: await bb.toImage((await bb.renderFlat({ view: 'left', scale })).png),
			back: await bb.toImage((await bb.renderFlat({ view: 'back', scale })).png),
			iso: await bb.toImage((await bb.render({ width: 520, height: 520, angle: 'isometric_right' })).png),
		})
		let before = null, old = null, mine
		const original = path.join(MOD, 'geckolib', 'models', 'entity', `${id}.geo.json`)
		const tall = (m) => Math.max(m.blocks.height, m.blocks.width, m.blocks.depth)
		if (o.compare !== false && fs.existsSync(original)) {
			await bb.open(original)
			before = bb.measure()
			const scale = Math.max(10, Math.min(260, Math.round(500 / Math.max(tall(before), tall(now)))))
			old = await shots(scale)
			await bb.close()
			if (!Project || bb.resourceName() != id) await bb.open(project)
			mine = await shots(scale)
		} else {
			mine = await shots(Math.max(10, Math.min(260, Math.round(500 / tall(now)))))
		}
		// a large picture of the remake alone, for looking at detail
		await bb.render({ output: path.join(pictures, 'detail.png'), width: 1000, height: 1000, angle: 'isometric_right', background: BG })
		const rows = old ? [['current', old], ['Blockbench remake', mine]] : [['Blockbench remake', mine]]
		const cols = ['front', 'side', 'back', 'iso']
		const widths = cols.map(c => Math.max(...rows.map(r => r[1][c].width)) + 16)
		const heights = rows.map(r => Math.max(...cols.map(c => r[1][c].height)) + 30)
		const sheet = document.createElement('canvas')
		sheet.width = widths.reduce((a, b) => a + b, 0); sheet.height = heights.reduce((a, b) => a + b, 0)
		const ctx = sheet.getContext('2d')
		ctx.fillStyle = BG; ctx.fillRect(0, 0, sheet.width, sheet.height)
		ctx.font = '16px sans-serif'; ctx.fillStyle = '#10131a'
		let y = 0
		rows.forEach(([label, set], r) => {
			let x = 0
			ctx.fillText(`${id}: ${label}`, 8, y + 20)
			cols.forEach((c, k) => {
				const image = set[c]
				ctx.drawImage(image, x + Math.round((widths[k] - image.width) / 2), y + heights[r] - image.height)
				x += widths[k]
			})
			y += heights[r]
		})
		fs.writeFileSync(path.join(pictures, 'compare.png'), toPng(sheet))
		const poses = o.poses || [['move.walk', 0.3], ['attack.strike', 0.3]].filter(([name]) => Animation.all.find(a => a.name == name))
		for (const [name, time] of poses) {
			await bb.render({ output: path.join(pictures, `pose_${name.replace(/\W/g, '_')}.png`), width: 520, height: 520, angle: 'isometric_right', animation: name, time, background: BG })
		}
		bb.pose(null)
		const dims = (m) => `${m.blocks.height} high x ${m.blocks.width} wide x ${m.blocks.depth} deep, ${m.bones} bones, ${m.cubes} cubes`
		return [
			`${id}: ${dims(now)}, texture ${painted.size.join(' x ')}${painted.glowing ? ', glow mask' : ''}, ${Animation.all.length} animations`,
			before ? `  current model: ${dims(before)}` : '  no current model to compare with',
			`  GeckoLib loader: ${check.errors} errors, ${check.warnings} warnings${problems.length ? '\n    ' + problems.join('\n    ') : ''}`,
			`  pictures: ${path.join(pictures, 'compare.png')}`,
		].join('\n')
	}
	return kit
}
