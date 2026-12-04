// Shared materials for the tier 1 Hollow remakes (fishbone_d, hexapodus, acidwire, shrieker, grand_fisher).
//
//   const lib = require(path.resolve('BlockbenchRemake/scripts/lib_tier1.js'))(kit)
//
// Only paint functions live here; every mob builds its own shape.
module.exports = function (kit) {
	const lib = {}

	/** Hide: a base colour broken by soft blotches, darker toward the ground, an optional paler belly. */
	lib.hide = function (base, o = {}) {
		const dark = o.dark || kit.scale(base, 0.72), light = o.light || kit.scale(base, 1.18)
		return kit.surface((p) => {
			const n = kit.noise(p.x, p.y, p.z, o.blob || 3.5, o.seed || 1)
			let c = n < 0.35 ? kit.mix(dark, base, n / 0.35) : n > 0.68 ? kit.mix(base, light, (n - 0.68) / 0.32) : base
			if (o.belly && o.belly(p)) c = kit.mix(c, o.belly_colour || '#b9b48f', 0.55)
			if (o.stripe) { const s = o.stripe(p); if (s) c = kit.mix(c, s.c, s.t ?? 1) }
			return c
		}, { noise: o.noise ?? 0.05, rim: o.rim ?? 0.12, shade: (p) => (o.low ?? 0.8) + Math.min(1 - (o.low ?? 0.8), p.y / (o.top || 40)) })
	}

	/** Bone of a mask: off-white, faint cracks and grime in hollows. */
	lib.bone = function (o = {}) {
		const base = o.base || '#ebe6d6'
		return kit.surface((p) => {
			let c = kit.mix(base, o.grime || '#bdb39b', Math.max(0, kit.noise(p.x, p.y, p.z, 2.2, 7) - 0.55) * 1.6)
			if (o.mark) { const m = o.mark(p); if (m) return m }
			return c
		}, { noise: o.noise ?? 0.03, rim: o.rim ?? 0.1, shade: o.shade })
	}

	lib.teeth = kit.surface('#f6f2e6', { noise: 0.02, rim: 0.06 })
	lib.dark = kit.surface('#0b0809', { noise: 0, rim: 0 })
	lib.mouth = kit.surface((p) => kit.mix('#2a0d10', '#4a1418', kit.noise(p.x, p.y, p.z, 2, 4)), { noise: 0.03, rim: 0 })

	/** A glowing eye: the pixels near `centre` (in the face's own x, y) glow, the rest is the dark socket. */
	lib.eye = function (cx, cy, colour, o = {}) {
		const rx = o.rx || 0.5, ry = o.ry || 0.4, deep = kit.scale(colour, 0.55)
		return kit.surface((p) => {
			if (p.face != (o.face || 'front')) return '#0b0809'
			const u = o.face == 'left' || o.face == 'right' ? p.z : p.x
			const d = Math.hypot((u - cx) / rx, (p.y - cy) / ry)
			return d < 0.6 ? { c: kit.scale(colour, 1.15), glow: true } : d < 1 ? { c: deep, glow: true } : '#0b0809'
		}, { noise: 0, rim: 0 })
	}

	/** Claws, horn tips: bone shading to a darker point along the chain. */
	lib.claw = (from = '#e2dccb', to = '#6d6252') => kit.surface((p) => kit.mix(from, to, Math.min(1, (p.j + 0.5) / Math.max(1, p.h) * 0.5 + (p.name.match(/_(\d+)$/) ? +p.name.match(/_(\d+)$/)[1] * 0.25 : 0))), { noise: 0.02, rim: 0.05 })

	return lib
}
