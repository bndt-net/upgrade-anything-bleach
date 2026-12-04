// Helpers for hard armour (bone plates, horns, claws) and ragged fur, built on kit.js and garb.js.
//
//   const kit = require(path.join(here, 'kit.js'))(bb)
//   const garb = require(path.join(here, 'garb.js'))(kit)
//   const plate = require(path.join(here, 'plate.js'))(kit, garb)
//
// Everything is in the model file's terms (see kit.js). Shading is flat pixel art: a light up face and a light
// top row on the side faces, a dark bottom row (the hem) and a dark down face, the plain level in between. No
// noise, no gradients. Palettes are lists light to dark, as in palettes.js.
module.exports = function (kit, garb) {
	const p = {}
	const { pick, px, mod } = garb

	// colours the shared palettes do not have
	p.HIDE = ['#6e5848', '#523f33', '#3c2d25', '#2b1f1a', '#1c1411']      // dark hide and leather under the bone
	p.VOID = ['#3a2530', '#1e1218', '#0e080b']                           // the dark in a Hollow's eye holes and mouth
	p.BLOOD = ['#e85a4a', '#b8302c', '#82201e']                          // the red marks on an Adjuchas mask

	/**
	 * A box shaded as a plate. o: base (plain level, default 2), mark(face, x, y, z) -> a colour, null (a hole) or
	 * undefined (plain shading), rim (light top row, default true), hem (dark bottom row, default true),
	 * seen, inflate (as kit.box).
	 */
	p.plate = function (bone, name, lo, hi, pal, o = {}) {
		const base = o.base == null ? 2 : o.base
		const top = hi[1], bot = lo[1], tall = top - bot
		return kit.box(bone, name, lo, hi, (face, x, y, z) => {
			if (o.mark) {
				const c = o.mark(face, x, y, z)
				if (c !== undefined) return c
			}
			if (face == 'up') return pick(pal, base - 1)
			if (face == 'down') return pick(pal, base + 2)
			if (o.rim !== false && tall >= 1 && y > top - 0.5) return pick(pal, base - 1)
			if (o.hem !== false && tall >= 1.5 && y < bot + 0.5) return pick(pal, base + 2)
			return pick(pal, base)
		}, o.seen, o.inflate)
	}

	/**
	 * A stack of boxes that step, like pixel art in 3D: a horn, a claw, a spike. boxes: [[lo, hi], ...] from the
	 * root to the tip; each should overlap the one before by a little and share none of its side planes.
	 * o as p.plate; o.base may be a function of the step k. The tip is one level lighter than the root.
	 */
	p.stack = function (bone, name, boxes, pal, o = {}) {
		boxes.forEach(([lo, hi], k) => {
			const base = typeof o.base == 'function' ? o.base(k, boxes.length) : (o.base == null ? 2 : o.base) - (k == boxes.length - 1 && k > 0 ? 1 : 0)
			p.plate(bone, `${name}_${k + 1}`, lo, hi, pal, Object.assign({}, o, { base, hem: false }))
		})
	}

	/** Mirror a stack given for the wearer's left side (x > 0) to side s. */
	p.mirror = (s, boxes) => boxes.map(([lo, hi]) => {
		const [x0, x1] = garb.span(s, lo[0], hi[0])
		return [[x0, lo[1], lo[2]], [x1, hi[1], hi[2]]]
	})

	/** Ragged fur: how many pixels (0..3) are torn off the hem at pixel column c. Fixed, not random. */
	const RAG = [0, 2, 1, 3, 0, 1, 2, 0, 3, 1, 0, 2, 1, 0, 3, 2]
	p.rag = (c) => RAG[mod(c, RAG.length)]
	/**
	 * Fur: flat tones with a dark strand line every few pixels, staggered by row so the lines read as tufts,
	 * a light top row; t runs along the face. Returns null below a ragged hem when bottom is given.
	 */
	p.fur = function (pal, t, y, top, bottom, base = 2) {
		const c = px(t)
		if (bottom != null) {
			const torn = p.rag(c)
			if (px(y) < px(bottom) + torn) return null
			if (px(y) == px(bottom) + torn) return pick(pal, base + 2)
		}
		if (y > top - 0.5) return pick(pal, base - 1)
		const r = px(y)
		if (mod(c + (mod(Math.floor(r / 3), 2) ? 2 : 0), 4) == 1) return pick(pal, base + 1)
		if (mod(c, 7) == 4 && mod(r, 3) == 0) return pick(pal, base - 1)
		return pick(pal, base)
	}
	return p
}
