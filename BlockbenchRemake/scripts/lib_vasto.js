// Small shared helpers for the Vasto Lorde and Plus remakes (vasto_harribel, vasto_baraggan, vasto_ulquiorra,
// vasto_horned, plus). Built only on kit.js; nothing here writes files.
//
//   const lib = require(path.resolve('BlockbenchRemake/scripts/lib_vasto.js'))(kit)
module.exports = function (kit) {
	const lib = {}

	/**
	 * A hand hanging down from a wrist: a rounded palm, four fingers that curl a little toward the front and a thumb
	 * on the inner side. s: -1 right, 1 left. at: the middle of the wrist, [x, y, z].
	 *   size     [width, palm length, depth] (default [1.9, 1.7, 1.4])
	 *   finger   [length of one joint, thickness] (default [0.9, 0.5])
	 *   nail     paint for the finger tips (claws); default: the hand's own paint
	 *   claw     true: the last joint is a long pointed claw
	 */
	lib.hand = function (bone, name, s, at, paint, o = {}) {
		const [w, h, d] = o.size || [1.9, 1.7, 1.4]
		const [len, t] = o.finger || [0.9, 0.5]
		const [x, y, z] = at
		kit.round(bone, `${name}_palm`, [x - w / 2, y - h, z - d / 2], [x + w / 2, y, z + d / 2], paint, { bevel: Math.min(0.35, d / 4) })
		const step = (w - t) / 3
		for (let k = 0; k < 4; k++) {
			const fx = x - w / 2 + t / 2 + k * step
			const f = kit.arc(bone, `${name}_finger${k}`, paint, { at: [fx, y - h + 0.2, z - d / 2 + t * 0.7], plane: 'yz', angle: 176, bend: -14, count: 2, len: len - (k == 0 || k == 3 ? 0.15 : 0), size: [t, t], size_end: [t * 0.85, t * 0.85] })
			if (o.nail || o.claw) kit.arc(bone, `${name}_nail${k}`, o.nail || paint, { at: f.at, plane: 'yz', angle: f.angle, bend: -18, count: o.claw ? 2 : 1, len: o.claw ? 0.8 : 0.35, size: [t * 0.75, t * 0.75], size_end: [t * 0.3, t * 0.3] })
		}
		// the thumb on the side toward the body, pointing down and to the front
		const inner = x - s * (w / 2 - 0.1)
		const th = kit.box(bone, `${name}_thumb`, [inner - 0.3, y - h * 0.85, z - d / 2 - 0.6], [inner + 0.3, y - h * 0.2, z - d / 2 + 0.4], paint, { rot: [-25, 0, 0], pivot: [inner, y - h * 0.5, z - d / 2] })
		return th
	}

	/**
	 * A row of teeth along X: count teeth from x0 to x1, pointing up (dir 1) or down (dir -1) from height y, at the
	 * front face z (each tooth is depth deep behind z). Two cubes each: a base and a narrower point.
	 */
	lib.teeth = function (bone, name, paint, o) {
		const { x0, x1, y, z, count, len = 0.6, depth = 0.4, dir = 1, gap = 0.08 } = o
		const w = (x1 - x0) / count
		for (let k = 0; k < count; k++) {
			const a = x0 + k * w + gap / 2, b = a + w - gap
			const l = len * (o.vary ? 0.8 + 0.4 * kit.rand(k, 3, 7, o.seed || 0) : 1)
			const y1 = y + dir * l * 0.55, y2 = y + dir * l
			kit.box(bone, `${name}_${k}`, [a, y, z], [b, y1, z + depth], paint)
			const m = (b - a) * 0.28
			kit.box(bone, `${name}_${k}_tip`, [a + m, y1, z + 0.04], [b - m, y2, z + depth - 0.04], paint)
		}
	}

	/** A square rim of four boxes round an opening (a Hollow hole), in a plane facing Z: centre [cx, cy], inner half size [hw, hh], frame thickness t, z from z0 to z1. */
	lib.rim = function (bone, name, paint, cx, cy, hw, hh, t, z0, z1) {
		kit.box(bone, `${name}_top`, [cx - hw - t, cy + hh, z0], [cx + hw + t, cy + hh + t, z1], paint)
		kit.box(bone, `${name}_bottom`, [cx - hw - t, cy - hh - t, z0], [cx + hw + t, cy - hh, z1], paint)
		kit.box(bone, `${name}_left`, [cx + hw, cy - hh, z0], [cx + hw + t, cy + hh, z1], paint)
		kit.box(bone, `${name}_right`, [cx - hw - t, cy - hh, z0], [cx - hw, cy + hh, z1], paint)
	}

	/**
	 * A straight rod from point P to point Q that lie in one plane: 'xy' (same z) or 'yz' (same x). thick: [a, b]
	 * at P, end: at Q (default the same). Built as one arc box, so it is turned, not stepped.
	 */
	lib.stick = function (bone, name, P, Q, paint, thick, end, o = {}) {
		const dx = Q[0] - P[0], dy = Q[1] - P[1], dz = Q[2] - P[2]
		const plane = Math.abs(dx) >= Math.abs(dz) ? 'xy' : 'yz'
		const len = Math.hypot(dx, dy, dz)
		const angle = plane == 'xy' ? Math.atan2(dx, dy) * 180 / Math.PI : Math.atan2(-dz, dy) * 180 / Math.PI
		const n = o.count || 1
		return kit.arc(bone, name, paint, { ...o, at: P, plane, angle, bend: 0, count: n, len: len / n + (n > 1 ? 0.15 : 0), size: thick, size_end: end || thick, overlap: n > 1 ? 0.15 / Math.min(...thick) : 0 })
	}

	/** A stripe pattern along a direction: returns 0..1 how far into a band of the given period the point is. */
	lib.band = (v, period) => ((v % period) + period) % period / period

	return lib
}
