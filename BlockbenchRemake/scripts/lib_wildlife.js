// Shared helpers for the small wildlife remakes (hell_butterfly, spirit_koi, rukon_ayu) and the bawabawa.
//
//   const lib = require(path.resolve('BlockbenchRemake/scripts/lib_wildlife.js'))(kit)
//
// Coordinates are kit's: 16 units = 1 block, Y up, the front is -Z, the mob's left is +X.
module.exports = function (kit) {
	const AX = { x: 0, y: 1, z: 2 }
	const FACE = { x: ['left', 'right'], y: ['up', 'down'], z: ['front', 'back'] }
	const lib = {}

	/**
	 * A thin flat sheet with a curved outline (a wing, a fin), cut into strips.
	 *   along   the axis the strips are laid along ('x', 'y' or 'z'); t runs from t0 to t1 in steps of `step`
	 *   across  the axis the outline spans; span(t) => [lo, hi] (or null for no strip at t)
	 *   at      the centre of the sheet on the third (thin) axis; thick: its thickness
	 * The faces between strips are hidden (edge-on, they would only flicker), except the two outer ends.
	 */
	lib.sheet = function (bone, name, paint, o) {
		const a = AX[o.along], c = AX[o.across], thin = [0, 1, 2].find(k => k != a && k != c)
		const made = []
		const n = Math.max(1, Math.round(Math.abs(o.t1 - o.t0) / o.step))
		for (let k = 0; k < n; k++) {
			const t0 = o.t0 + (o.t1 - o.t0) * k / n, t1 = o.t0 + (o.t1 - o.t0) * (k + 1) / n
			const span = o.span((t0 + t1) / 2)
			if (!span || span[1] - span[0] < 0.02) continue
			const lo = [0, 0, 0], hi = [0, 0, 0]
			lo[a] = t0; hi[a] = t1
			lo[c] = span[0]; hi[c] = span[1]
			lo[thin] = o.at - o.thick / 2; hi[thin] = o.at + o.thick / 2
			const hide = (o.hide || []).slice()
			if (k > 0) hide.push(t0 < t1 ? FACE[o.along][dirLow(o.along)] : FACE[o.along][dirHigh(o.along)])
			if (k < n - 1) hide.push(t0 < t1 ? FACE[o.along][dirHigh(o.along)] : FACE[o.along][dirLow(o.along)])
			made.push(kit.box(bone, `${name}_${k}`, lo, hi, paint, { ...o, hide }))
		}
		return made
	}
	// which kit face sits at the low / high end of an axis: x: right (-X) / left (+X); y: down / up; z: front / back
	const dirLow = (ax) => ax == 'x' ? 1 : ax == 'y' ? 1 : 0
	const dirHigh = (ax) => ax == 'x' ? 0 : ax == 'y' ? 0 : 1

	/**
	 * A rounded body along Z from sections [z0, z1, half width, half height, centre y]: each section a bevelled box.
	 * The front and back faces that lie inside the next larger section are hidden.
	 */
	lib.body = function (bone, name, sections, paint, o = {}) {
		const made = []
		sections.forEach(([z0, z1, rx, ry, y], k) => {
			const bevel = [rx * (o.bevel ?? 0.32), ry * (o.bevel ?? 0.32), 0]
			const prev = sections[k - 1], next = sections[k + 1]
			const hide = []
			if (prev && prev[2] >= rx && prev[3] >= ry && Math.abs(prev[1] - z0) < 1e-6) hide.push('front')
			if (next && next[2] >= rx && next[3] >= ry && Math.abs(next[0] - z1) < 1e-6) hide.push('back')
			if (o.ring) {
				// a rounder, twelve-sided section: five boxes that do not overlap
				const band = (tag, x, ya, yb) => made.push(kit.box(bone, `${name}_${k}${tag}`, [-x, y + ya, z0], [x, y + yb, z1], paint, { ...o, hide }))
				band('', rx, -ry * 0.56, ry * 0.56)
				band('_up', rx * 0.88, ry * 0.56, ry * 0.84); band('_down', rx * 0.88, -ry * 0.84, -ry * 0.56)
				band('_top', rx * 0.58, ry * 0.84, ry); band('_bottom', rx * 0.58, -ry, -ry * 0.84)
			} else made.push(...kit.round(bone, `${name}_${k}`, [-rx, y - ry, z0], [rx, y + ry, z1], paint, { ...o, bevel, axes: 'xy', hide }))
		})
		return made
	}

	/** Smoothly interpolated table: pts = [[t, v], ...] sorted by t; outside the ends it holds the end value. */
	lib.curve = (pts) => (t) => {
		if (t <= pts[0][0]) return pts[0][1]
		for (let k = 1; k < pts.length; k++) if (t <= pts[k][0]) {
			const [ta, va] = pts[k - 1], [tb, vb] = pts[k]
			const f = (t - ta) / (tb - ta), s = f * f * (3 - 2 * f)
			return va + (vb - va) * s
		}
		return pts[pts.length - 1][1]
	}
	return lib
}
