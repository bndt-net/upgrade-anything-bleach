// Shared helpers for the five Adjuchas remakes (adjuchas_*.js). Used as
//   const lib = require(path.resolve('BlockbenchRemake/scripts/lib_adjuchas.js'))(kit)
// Coordinates as in kit.js: Y up, ground Y = 0, the mob faces -Z, its right side is -X.
module.exports = function (kit) {
	const lib = {}
	const D = 180 / Math.PI

	// ------------------------------------------------------------------------------------------- materials
	/**
	 * White bone armour in plates: a dark seam every `period` units along `axis`, a soft sheen on the upper part
	 * of each plate and a faint grain. base: the bone colour; seam: the seam colour.
	 */
	lib.plates = function (base = '#eeeadf', o = {}) {
		const axis = o.axis || 'z', period = o.period || 2.6, width = o.width ?? 0.35, seam = o.seam || kit.scale(base, 0.62)
		const off = o.offset || 0
		return kit.surface((p) => {
			const t = (((p[axis] + off + kit.noise(p.x, p.y, p.z, 4, 7) * 0.5) % period) + period) % period
			if (t < width) return seam
			let c = base
			if (t < width + 0.5) c = kit.scale(base, 0.9)
			else if (t > period - 0.6) c = kit.scale(base, 1.04)
			if (kit.noise(p.x, p.y, p.z, 2, 13) > 0.72) c = kit.scale(c, 0.95)
			return c
		}, { noise: o.noise ?? 0.03, rim: o.rim ?? 0.1, shade: o.shade })
	}
	/** Plain bone with a soft blotchy grain. */
	lib.bone = (base = '#eeeadf', o = {}) => kit.surface((p) => kit.mix(base, kit.scale(base, 0.86), kit.noise(p.x, p.y, p.z, 3, o.seed || 5) * 0.8), { noise: 0.03, rim: o.rim ?? 0.09, shade: o.shade })
	/** A flat colour with little noise (mouths, holes, claws). */
	lib.flat = (c, o = {}) => kit.surface(c, { noise: o.noise ?? 0.02, rim: o.rim ?? 0, shade: o.shade })
	/** Darker toward the ground: a shade function for limbs and bellies. */
	lib.ground = (top = 18, low = 0.8) => (p) => low + (1 - low) * Math.min(1, Math.max(0, p.y / top))

	/**
	 * An eye slot box: dark, with a glowing iris across the front face (or the side face for side eyes).
	 *   face   which face carries the iris ('front', 'left', 'right')
	 */
	lib.eye = function (iris, o = {}) {
		const face = o.face || 'front', dark = o.dark || '#0a080d', edge = o.edge || kit.scale(iris, 0.55)
		return kit.surface((p) => {
			if (p.face != face) return dark
			const u = (p.i + 0.5) / p.w, v = (p.j + 0.5) / p.h
			const d = Math.hypot((u - (o.cu ?? 0.5)) * (o.sx ?? 1), (v - 0.5) * (o.sy ?? 1.4))
			return d < 0.28 ? { c: o.core || '#ffffff', glow: true } : d < 0.5 ? { c: iris, glow: true } : d < 0.62 ? { c: edge, glow: true } : dark
		}, { noise: 0, rim: 0 })
	}

	// ------------------------------------------------------------------------------------------- shapes
	/**
	 * A tapered limb segment from A to B in the side (YZ) plane, as turned boxes, not steps.
	 * ra, rb: [width x, depth] at each end. Other options as kit.taper (steps, bevel, curve) and kit.box.
	 * A and B should share the same x.
	 */
	lib.seg = function (bone, name, paint, A, B, ra, rb, o = {}) {
		const dy = B[1] - A[1], dz = B[2] - A[2], L = Math.hypot(dy, dz)
		let ang, end
		if (dy <= 0) { ang = Math.atan2(dz, -dy) * D; end = [B[0], A[1] - L, A[2]] }
		else { ang = Math.atan2(-dz, dy) * D; end = [B[0], A[1] + L, A[2]] }
		return kit.taper(bone, name, paint, { steps: 2, bevel: Math.min(ra[0], ra[1], rb[0], rb[1]) * 0.22, ...o, a: A, b: end, ra, rb, rot: [ang, 0, 0], pivot: A.slice() })
	}

	/**
	 * A tapered segment from A to B lying flat (in the XZ plane, with B's height reached in steps), as turned boxes.
	 * ra, rb: [width, height] at each end. A paint function sees the box before it is turned: p.z - A[2] is the
	 * distance along the segment, p.x - A[0] the distance across it.
	 */
	lib.flatSeg = function (bone, name, paint, A, B, ra, rb, o = {}) {
		const dx = B[0] - A[0], dz = B[2] - A[2], L = Math.hypot(dx, dz), ang = Math.atan2(dx, dz) * D
		return kit.taper(bone, name, paint, { steps: 2, bevel: Math.min(ra[0], ra[1], rb[0], rb[1]) * 0.28, ...o, axis: 'z', a: A, b: [A[0], B[1], A[2] + L], ra, rb, rot: [0, ang, 0], pivot: A.slice() })
	}

	/**
	 * A body lofted along Z through stations [z, centre y, width, height] (and optionally centre x): one rounded
	 * slice between each pair of stations. o.bevel: fraction of the smaller size cut from the edges (default 0.28).
	 */
	lib.loft = function (bone, name, paint, st, o = {}) {
		const made = []
		for (let k = 0; k + 1 < st.length; k++) {
			const [z0, y0, w0, h0, x0 = 0] = st[k], [z1, y1, w1, h1, x1 = 0] = st[k + 1]
			const y = (y0 + y1) / 2, w = (w0 + w1) / 2, h = (h0 + h1) / 2, x = (x0 + x1) / 2
			const bev = Math.min(w, h) * (o.bevel ?? 0.28)
			made.push(...kit.round(bone, `${name}_${k}`, [x - w / 2, y - h / 2, z0], [x + w / 2, y + h / 2, z1], paint, { ...o, axes: 'xy', bevel: [bev, bev * (o.ybevel ?? 1), 0] }))
		}
		return made
	}
	/** The centre y, width and height of a loft at z (linear between stations). */
	lib.at = function (st, z) {
		if (z <= st[0][0]) return { y: st[0][1], w: st[0][2], h: st[0][3] }
		for (let k = 0; k + 1 < st.length; k++) {
			const a = st[k], b = st[k + 1]
			if (z <= b[0]) { const t = (z - a[0]) / (b[0] - a[0]); return { y: a[1] + (b[1] - a[1]) * t, w: a[2] + (b[2] - a[2]) * t, h: a[3] + (b[3] - a[3]) * t } }
		}
		const l = st[st.length - 1]
		return { y: l[1], w: l[2], h: l[3] }
	}
	/** A rounded joint ball. */
	lib.joint = (bone, name, paint, c, r, o = {}) => kit.ball(bone, name, c, r, paint, { slices: 3, flat: 0.35, ...o })

	/**
	 * A chain of bones that already exist (tail_1..n): one tapered segment on each, from its pivot to the next
	 * pivot; the last reaches `tip`. pivots: [[x, y, z], ...]; thick: (k, t) => [w, d] at the start of segment k.
	 */
	lib.chain = function (bones, pivots, tip, paint, thick, o = {}) {
		const pts = [...pivots, tip]
		for (let k = 0; k < bones.length; k++) {
			const n = bones.length, A = pts[k], B = pts[k + 1]
			// reach a little past the next pivot so the joint stays closed when the chain bends
			const L = Math.hypot(B[1] - A[1], B[2] - A[2]) || 1, ext = k + 1 < n ? (o.reach ?? 0.5) : 0
			const B2 = [B[0], B[1] + (B[1] - A[1]) / L * ext, B[2] + (B[2] - A[2]) / L * ext]
			lib.seg(bones[k], `${o.name || 'seg'}_${k}`, paint, A, B2, thick(k / n), thick((k + 1) / n), { steps: 1, ...o.seg })
		}
	}
	return lib
}
