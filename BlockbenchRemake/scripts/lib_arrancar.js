// Shared person builder for the Arrancar and Espada remakes (arrancar, espada_grimmjow*, espada_nnoitra*,
// espada_starrk*, espada_ulquiorra*). Used only by those scripts.
//
//   const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
//   const L = require(path.resolve('BlockbenchRemake/scripts/lib_arrancar.js'))(kit)
//
// Coordinates follow kit.js: 16 units = 1 block, Y up, the front is -Z, the mob's right is -X.
// A body is described by a frame F = {hip, shoulder, neck, armX, legX} taken from the current model's pivots,
// so the borrowed animations fit. Every part builder takes the bone it goes on.
module.exports = function (kit) {
	const L = {}

	// ------------------------------------------------------------------------------------------- colours
	L.C = {
		white: '#ecebe6', shadow: '#a9aebd', black: '#1b1a20', trim: '#16151b',
		skin: '#eccaa6', bone: '#f2eee2', bone_shadow: '#c9c1ad', shoe: '#232229', hole: '#120c10',
	}

	// ------------------------------------------------------------------------------------------- paint
	/** Cloth: soft vertical folds (darker toward `shadow`), optional pattern(p) that may return another colour. */
	L.cloth = function (base, o = {}) {
		const shadow = o.shadow || kit.mix(base, '#4d5366', 0.38)
		const seed = o.seed || 1
		return kit.surface((p) => {
			let c = o.pattern ? o.pattern(p) : undefined
			if (c === null) return null
			if (c !== undefined && c !== base) return c
			c = base
			if (p.face == 'up' || p.face == 'down') return c
			const u = (p.face == 'front' || p.face == 'back') ? p.x : p.z
			const f = kit.noise(u * 2.2 + 40, p.y * 0.3, p.face == 'back' ? 9 : p.face == 'front' ? 0 : 4, o.fold || 2.4, seed)
			if (f > 0.64) c = kit.mix(c, shadow, Math.min(0.75, (f - 0.64) * 2.4))
			else if (f < 0.32) c = kit.scale(c, 1.035)
			if (o.crease) {
				const k = ((u * 0.9 + kit.noise(u, p.y, 0, 3, seed + 3) * 0.8) % 1 + 1) % 1
				if (k < 0.1) c = kit.mix(c, shadow, 0.45)
			}
			return c
		}, { noise: o.noise ?? 0.025, rim: o.rim ?? 0.035, shade: o.shade, light: o.light })
	}
	/** A flat colour with light noise (skin, leather, fur base). */
	L.flat = (c, o = {}) => kit.surface(c, { noise: o.noise ?? 0.03, rim: o.rim ?? 0.06, shade: o.shade })
	/** Hair: strands running along `dir` ('y' falling, 'z' swept back), darker in the gaps. */
	L.hair = function (base, o = {}) {
		const dark = o.dark || kit.scale(base, 0.62), light = o.light || kit.scale(base, 1.22)
		return kit.surface((p) => {
			const a = p.face == 'front' || p.face == 'back' ? p.x : p.z
			const b = p.face == 'up' || p.face == 'down' ? p.x : a
			const v = kit.noise(b * 3.2, p.y * 0.4, p.z * (p.face == 'up' ? 0.4 : 3), 1.2, o.seed || 5)
			return v > 0.68 ? light : v < 0.3 ? dark : base
		}, { noise: 0.04, rim: o.rim ?? 0.1 })
	}
	/** White mask bone with soft mottling and darker cracks. */
	L.bonePaint = function (o = {}) {
		const base = o.base || L.C.bone
		return kit.surface((p) => {
			if (o.pattern) { const c = o.pattern(p); if (c !== undefined) return c }
			const n = kit.noise(p.x, p.y, p.z, 1.6, o.seed || 7)
			return n > 0.72 ? kit.mix(base, L.C.bone_shadow, 0.5) : base
		}, { noise: 0.025, rim: 0.1 })
	}
	/** Black trim and other flat dark cloth. */
	L.dark = (c = L.C.black) => kit.surface(c, { noise: 0.03, rim: 0.12 })
	L.glowFlat = (c) => kit.surface(() => ({ c, glow: true }), { noise: 0, rim: 0 })

	// ------------------------------------------------------------------------------------------- torso with a hole
	/**
	 * A torso from y0 to y1 built as slabs. prof(t) gives [halfWidth, halfDepth, zCentre] at t = 0..1 (bottom..top).
	 *   hole  {y, r, backed}: a real square hole through the body around y (half size r). backed: a thin panel
	 *         closes the back (a coat behind the hole); otherwise it goes right through.
	 *   rim   paint for a raised rim around the hole (front, and back too if not backed)
	 */
	L.torso = function (bone, name, paint, o) {
		const ys = []
		const n = o.steps || 5
		for (let k = 0; k <= n; k++) ys.push(o.y0 + (o.y1 - o.y0) * k / n)
		const h = o.hole
		const edges = h ? [h.y - h.r, h.y + h.r] : []
		const keep = ys.filter((v, i) => i == 0 || i == n || !edges.some(e => Math.abs(e - v) < 0.4))
		const all = [...keep, ...edges].sort((a, b) => a - b)
		const clean = all.filter((v, i) => i == 0 || v - all[i - 1] > 0.05)
		const bev = o.bevel ?? 0.8
		const inner = h ? kit.surface(h.inner || L.C.hole, { noise: 0.05, rim: 0 }) : null
		const backIn = h ? kit.surface(h.back || '#8d8f98', { noise: 0.05, rim: 0.2 }) : null
		const holePaint = h ? (p) => {
			if (Math.abs(p.x) < h.r + 0.01 && (p.face == 'up' || p.face == 'down') && Math.abs(Math.abs(p.y - h.y) - h.r) < 0.02) return inner(p)
			if (Math.abs(Math.abs(p.x) - h.r) < 0.02 && Math.abs(p.y - h.y) < h.r && (p.face == 'left' || p.face == 'right')) return inner(p)
			return paint(p)
		} : paint
		let front = 0
		for (let k = 0; k < clean.length - 1; k++) {
			const ya = clean[k], yb = clean[k + 1], t = ((ya + yb) / 2 - o.y0) / (o.y1 - o.y0)
			const [hw, hd, zc] = o.prof(Math.max(0, Math.min(1, t)))
			const inHole = h && ya >= h.y - h.r - 0.01 && yb <= h.y + h.r + 0.01
			if (!inHole) {
				kit.round(bone, `${name}_${k}`, [-hw, ya, zc - hd], [hw, yb, zc + hd], holePaint, { axes: 'xz', bevel: bev })
				continue
			}
			front = Math.min(front, zc - hd)
			kit.sides((s) => {
				const b = Math.min(bev, hw - h.r - 0.3)
				kit.box(bone, `${name}_${k}_${s}`, [s * h.r, ya, zc - hd], [s * (hw - b), yb, zc + hd], holePaint)
				kit.box(bone, `${name}_${k}_${s}e`, [s * (hw - b), ya, zc - hd + b], [s * hw, yb, zc + hd - b], holePaint, { hide: [s > 0 ? 'right' : 'left'] })
			})
			if (h.backed) kit.box(bone, `${name}_${k}_back`, [-h.r, ya, zc + hd - 0.6], [h.r, yb, zc + hd], (p) => p.face == 'front' ? backIn(p) : paint(p), { hide: ['left', 'right'] })
			h._z0 = zc - hd; h._z1 = zc + hd
		}
		if (h && o.rim) {
			const w = h.rimW || 0.4
			const sets = [[h._z0 - 0.25, h._z0 + 0.25]]
			if (!h.backed) sets.push([h._z1 - 0.25, h._z1 + 0.25])
			sets.forEach(([z0, z1], i) => {
				kit.box(bone, `${name}_rim_top${i}`, [-h.r - w, h.y + h.r, z0], [h.r + w, h.y + h.r + w, z1], o.rim)
				kit.box(bone, `${name}_rim_bot${i}`, [-h.r - w, h.y - h.r - w, z0], [h.r + w, h.y - h.r, z1], o.rim)
				kit.sides((s) => kit.box(bone, `${name}_rim_${s}${i}`, [s * h.r, h.y - h.r, z0], [s * (h.r + w), h.y + h.r, z1], o.rim))
			})
		}
		return { front }
	}

	/**
	 * Jacket paint for a torso: white cloth; on the front an opening |x| < open(y) shows `inner` (skin, chest),
	 * edged by black trim `edge` wide; a closed front gets a black centre line (closed: true).
	 */
	L.jacket = function (o = {}) {
		const base = o.base || L.C.white, trim = o.trim || L.C.trim, edge = o.edge ?? 0.32
		const inner = o.inner
		return L.cloth(base, {
			shadow: o.shadow, seed: o.seed, crease: o.crease,
			pattern: (p) => {
				if (p.face == 'front' && o.open) {
					const half = o.open(p.y)
					if (half > 0) {
						const d = Math.abs(p.x) - half
						if (d < 0) return inner ? inner(p) : L.C.skin
						if (d < edge) return trim
					}
				}
				if (o.closed && p.face == 'front' && Math.abs(p.x - (o.closedX || 0)) < 0.16) return trim
				if (o.extra) return o.extra(p)
				return undefined
			},
		})
	}

	// ------------------------------------------------------------------------------------------- face
	/**
	 * Head on bone `head` with the neck at y = n: neck, skull, face plate, jaw, nose, ears, eyes and brows.
	 *   skin       skin colour
	 *   face       extra front paint (p, y relative to n) => colour | undefined  (mouth, marks, stubble)
	 *   eyes       {iris, style: 'normal' | 'sleepy' | 'narrow' | 'wide', lid, skip: 'left' | 'right', pupil}
	 *   brows      {color, tilt (deg, > 0 angry, < 0 drooping), y}
	 *   width      half width of the skull (default 2.6)
	 * Returns {n, top, front, eyeY}.
	 */
	L.head = function (head, o) {
		const n = o.n, W = o.width || 2.6, skin = o.skin || L.C.skin
		const skinP = L.flat(skin, { noise: 0.02, shade: (p) => p.y < n + 1.2 ? 0.9 : 1 })
		const shadeSkin = kit.scale(skin, 0.86), lip = o.lip || kit.mix(skin, '#8a4b45', 0.45)
		const facePaint = kit.surface((p) => {
			if (p.face != 'front') return skin
			const y = p.y - n, x = p.x
			if (o.face) { const c = o.face(p, y); if (c !== undefined) return c }
			const mouth = o.mouth || 'line'
			if (mouth == 'line' && Math.abs(x) < 0.75 && y > 2.05 && y < 2.3) return lip
			if (mouth == 'small' && Math.abs(x) < 0.45 && y > 2.05 && y < 2.3) return lip
			if (mouth == 'smirk' && y > 1.95 && y < 2.45 && x > -0.9 && x < 1.0) {
				const yy = 2.12 + Math.max(0, x) * 0.2
				if (Math.abs(y - yy) < 0.12) return lip
				if (x > 0.2 && y > yy && y < yy + 0.25) return '#f8f6ef'
			}
			// soft shading: under the brow, beside the nose, at the cheek edges
			if (y > 3.95 && y < 4.15) return shadeSkin
			if (Math.abs(x) > W - 0.6) return kit.scale(skin, 0.93)
			if (Math.abs(x) > 0.3 && Math.abs(x) < 0.55 && y > 2.5 && y < 3.4) return kit.scale(skin, 0.94)
			return skin
		}, { noise: 0.015, rim: 0.04 })
		kit.taper(head, 'neck', skinP, { a: [0, n - 1.4, 0.2], b: [0, n + 1.4, 0.25], ra: [2.3, 2.3], rb: [2.0, 2.0], steps: 2, bevel: 0.5 })
		kit.round(head, 'skull', [-W, n + 2.3, -2.6], [W, n + 6.7, 2.9], skinP, { bevel: 0.8 })
		kit.box(head, 'face', [-(W - 0.35), n + 1.95, -2.95], [W - 0.35, n + 4.95, -2.35], facePaint, { px: 4, hide: ['back'] })
		kit.round(head, 'jaw', [-(W - 0.6), n + 0.75, -2.72], [W - 0.6, n + 2.4, 1.3], facePaint, { bevel: 0.5, px: 4 })
		kit.box(head, 'nose', [-0.3, n + 2.55, -3.3], [0.3, n + 3.55, -2.9], kit.surface((p) => p.face == 'down' ? shadeSkin : skin, { noise: 0.01, rim: 0.05 }), { px: 4, rot: [-8, 0, 0], pivot: [0, n + 3.55, -3.0] })
		kit.sides((s, side) => kit.round(head, `ear_${side}`, [s * (W - 0.1), n + 2.9, -0.4], [s * (W + 0.35), n + 4.3, 0.7], skinP, { bevel: 0.15 }))
		const e = o.eyes || {}
		kit.sides((s, side) => {
			if (e.skip == side) return
			kit.box(head, `eye_${side}`, [s * 0.4, n + 3.3, -3.07], [s * 1.6, n + 3.95, -2.9], L.eyePaint(s, e, skin), { px: 6, hide: ['back'] })
		})
		const b = o.brows
		if (b) kit.sides((s, side) => {
			if (b.skip == side) return
			const y = n + (b.y || 4.0)
			kit.box(head, `brow_${side}`, [s * 0.3, y, -3.15], [s * 1.85, y + (b.h || 0.3), -2.8], L.flat(b.color, { noise: 0.02 }), { rot: [0, 0, s * (b.tilt || 0)], pivot: [s * 1.0, y, -3.0] })
		})
		return { n, top: n + 6.7, front: -2.95, eyeY: n + 3.6 }
	}
	/** Paint for one eye box (s = -1 right, 1 left). */
	L.eyePaint = function (s, e, skin) {
		const iris = e.iris || '#3a6fb0', pupil = e.pupil || '#0d0d14', lid = e.lid || '#1c1416'
		const white = e.white || '#f6f4ee', style = e.style || 'normal'
		return kit.surface((p) => {
			if (p.face != 'front') return skin
			const rows = p.h, r = p.j
			const t = (Math.abs(p.x) - 1.0) * s * s // distance from the eye's middle, outward positive
			const lidRows = style == 'sleepy' ? 2 : 1
			if (r < lidRows) return style == 'sleepy' && r == 1 ? kit.scale(skin, 0.8) : lid
			if (style == 'narrow' && r == rows - 1) return kit.scale(skin, 0.85)
			const w = style == 'wide' ? 0.4 : 0.28
			const off = Math.abs(p.x) - 1.0
			if (Math.abs(off - (e.look || 0)) < w) {
				if (Math.abs(off - (e.look || 0)) < 0.1 && (e.slit || r >= rows - 2) && e.pupil !== false) return pupil
				return { c: iris, glow: !!e.glow }
			}
			if (Math.abs(off) > 0.5 && r == lidRows && e.outerLid) return lid
			return white
		}, { noise: 0, rim: 0 })
	}

	// ------------------------------------------------------------------------------------------- hair
	/** A cap of hair over the skull top and back (hairline in front at n + front). */
	L.hairCap = function (head, n, paint, o = {}) {
		const W = (o.width || 2.6) + 0.3
		kit.round(head, 'hair_top', [-W, n + (o.front ?? 4.95), -3.05], [W, n + 7.15, 3.25], paint, { bevel: [0.9, 0.7, 0.9] })
		kit.round(head, 'hair_back', [-(W - 0.05), n + (o.back ?? 1.6), -0.7], [W - 0.05, n + 5.2, 3.3], paint, { bevel: 0.6 })
		if (o.sides !== false) kit.sides((s, side) => kit.box(head, `hair_side_${side}`, [s * (W - 0.4), n + (o.sideLow ?? 3.2), -2.2], [s * (W + 0.05), n + 5.3, 0.2], paint))
	}
	/**
	 * Locks that start on the crown and hug the skull as they fall to one side (dir -1: the mob's right, 1: left),
	 * one per z in zs. Options: x (start), top (y above n), count, len, bend, size, size_end, extra (len of the tip).
	 */
	L.sideSweep = function (head, n, paint, name, o) {
		o.zs.forEach((z, i) => {
			const k = typeof o.count == 'function' ? o.count(i) : (o.count || 4)
			L.lock(head, `${name}_${i}`, paint, { at: [o.x ?? 0, n + (o.top ?? 7.0), z], plane: 'xy', angle: o.dir * (o.angle ?? 80), bend: o.dir * (o.bend ?? 30), count: k, len: o.len || 1.35, size: o.size || [0.9, 1.05], size_end: o.size_end || [0.45, 0.6], overlap: 0.3 })
		})
	}
	/** Locks from the crown over the back of the head and down (one per x in xs); count sets the length. */
	L.backFall = function (head, n, paint, name, o) {
		o.xs.forEach((x, i) => {
			const k = typeof o.count == 'function' ? o.count(i) : (o.count || 4)
			L.lock(head, `${name}_${i}`, paint, { at: [x, n + (o.top ?? 7.0), o.z ?? 0.6], plane: 'yz', angle: o.angle ?? -80, bend: typeof o.bend == 'function' ? o.bend : -(o.bend ?? 30), count: k, len: o.len || 1.4, size: o.size || [1.05, 0.9], size_end: o.size_end || [0.6, 0.45], overlap: 0.3 })
		})
	}
	/** A lock of hair: kit.arc with sensible defaults. */
	L.lock = function (bone, name, paint, o) {
		return kit.arc(bone, name, paint, Object.assign({ count: 3, len: 1.3, size: [0.9, 0.8], size_end: [0.35, 0.3], bend: 0, overlap: 0.35 }, o))
	}

	// ------------------------------------------------------------------------------------------- limbs
	/** Hakama leg on bone `leg` (s = side): a wide pleated trouser leg and a dark shoe. */
	L.hakamaLeg = function (leg, s, F, o = {}) {
		const paint = o.paint || L.cloth(o.color || L.C.white, {
			seed: 3 + s, crease: true,
			pattern: (p) => (p.face == 'front' || p.face == 'back') && (((p.x * 0.85 + 7) % 1 + 1) % 1) < 0.13 ? kit.mix(o.color || L.C.white, L.C.shadow, 0.55) : undefined,
			shade: (p) => 0.92 + Math.min(0.1, p.y / 110),
		})
		const x = s * (F.legX + 0.1), hip = F.hip
		if (o.boot) {
			// hakama tucked into long boots with curved, upturned toes
			const bt = o.boot.top, boot = L.flat(o.boot.color || '#1f1e25', { noise: 0.04 }), fx = s * (F.legX + 0.3)
			kit.taper(leg, 'hakama', paint, { a: [x, hip + 0.6, 0], b: [s * (F.legX + 0.3), bt - 0.4, -0.05], ra: [3.6, 4.4], rb: [3.4, 3.7], steps: 4, bevel: 0.7, curve: 0.55 })
			kit.round(leg, 'boot_top', [fx - 1.55, bt - 0.9, -1.65], [fx + 1.55, bt + 0.25, 1.6], boot, { bevel: 0.4, axes: 'xz' })
			kit.taper(leg, 'boot', boot, { a: [fx, bt - 0.6, 0], b: [fx, 0.9, 0.1], ra: [2.7, 2.8], rb: [2.2, 2.4], steps: 2, bevel: 0.45 })
			kit.round(leg, 'boot_foot', [fx - 1.1, 0, -2.6], [fx + 1.1, 1.5, 1.3], boot, { bevel: [0.4, 0.45, 0.5] })
			kit.arc(leg, 'boot_toe', boot, { at: [fx, 0.55, -2.4], plane: 'yz', angle: 92, bend: -30, count: 3, len: 0.9, size: [1.6, 1.0], size_end: [0.5, 0.4] })
			return
		}
		kit.taper(leg, 'hakama', paint, { a: [x, hip + 0.6, 0], b: [s * (F.legX + 0.35), 1.5, -0.1], ra: [3.75, 4.6], rb: [4.3, 5.0], steps: 4, bevel: 0.7, curve: 0.25 })
		kit.round(leg, 'hem', [s * (F.legX + 0.35) - 2.25, 1.15, -2.65], [s * (F.legX + 0.35) + 2.25, 1.75, 2.45], paint, { bevel: 0.6, axes: 'xz' })
		const shoe = o.shoe || L.flat(L.C.shoe, { noise: 0.04 })
		const fx = s * (F.legX + 0.3)
		kit.round(leg, 'shoe', [fx - 1.25, 0, -3.3], [fx + 1.25, 1.35, 1.3], shoe, { bevel: [0.45, 0.45, 0.6] })
		kit.round(leg, 'ankle', [fx - 1.0, 1.0, -1.2], [fx + 1.0, 2.2, 1.1], shoe, { bevel: 0.3, axes: 'xz' })
	}

	/** A slim trouser leg (paint `cloth`), with an optional fur legging from the knee down and a dark shoe. */
	L.slimLeg = function (leg, s, F, o = {}) {
		const x = s * F.legX, cloth = o.cloth
		kit.taper(leg, 'thigh', cloth, { a: [x + s * 0.15, F.hip + 0.6, 0], b: [x + s * 0.05, 6.0, -0.1], ra: [3.4, 3.6], rb: [2.6, 2.8], steps: 3, bevel: 0.6, curve: 0.3 })
		kit.taper(leg, 'shin', cloth, { a: [x, 6.2, 0], b: [x, 1.3, 0.15], ra: [2.5, 2.6], rb: [2.0, 2.1], steps: 2, bevel: 0.5, curve: 0.3 })
		if (o.fur) {
			kit.taper(leg, 'legging', o.fur, { a: [x, 6.9, 0], b: [x, 1.0, 0.15], ra: [3.2, 3.3], rb: [2.9, 3.0], steps: 3, bevel: 0.6, curve: 0.4 })
			for (let i = 0; i < 5; i++) {
				const a = (i / 5) * Math.PI * 2
				kit.arc(leg, `legging_tuft_${i}`, o.fur, { at: [x + Math.cos(a) * 1.3, 7.4, Math.sin(a) * 1.3], plane: 'yz', angle: 180 + Math.sin(a) * -20, count: 2, len: 0.8, size: [0.9, 0.8], size_end: [0.35, 0.3] })
			}
		}
		const shoe = o.shoe || L.flat(L.C.shoe, { noise: 0.04 })
		kit.round(leg, 'shoe', [x - 1.15, 0, -3.0], [x + 1.15, 1.3, 1.3], shoe, { bevel: [0.4, 0.45, 0.6] })
	}
	/**
	 * Sleeved arm on bone `arm` (s = side). Returns the wrist point.
	 *   sleeve   paint; cuff: paint for the black cuff band (null for none); wide: extra flare at the cuff
	 *   hand     'hand' | 'glove' | 'none'; handPaint
	 */
	L.arm = function (arm, s, F, o = {}) {
		const top = F.shoulder, L0 = (F.armLen || 10.5) / 10.5
		const d = F.armIn || 0, x0 = s * (F.armX + 0.45 + d), x1 = s * (F.armX + 0.95 + d), x2 = s * (F.armX + 1.1 + d)
		const sleeve = o.sleeve || L.cloth(L.C.white, { seed: 11 + s })
		if (o.shoulder !== false) kit.ball(arm, 'shoulder', [x0, top - 0.3, 0], [1.85, 1.5, 1.85], sleeve, { slices: 3, flat: 0.4 })
		const elbow = top - 4.7 * L0, wrist = top - 8.3 * L0
		kit.taper(arm, 'upper', sleeve, { a: [x0 + s * 0.1, top - 0.6, 0], b: [x1, elbow, 0.15], ra: [2.9, 3.0], rb: [2.5, 2.6], steps: 2, bevel: o.bevel ?? 0.6, curve: 0.15 })
		const wide = o.wide || 0
		if (o.bend) {
			// the forearm on a child bone bent at the elbow (hands in pockets)
			const sideName = s < 0 ? 'right' : 'left'
			arm = kit.bone(`${sideName}_forearm`, [x1, elbow + 0.2, 0.15], arm, o.bend)
		}
		if (o.fore) {
			// a bare or fur-covered forearm (o.fore is its paint); o.roll paints a rolled-up sleeve at the elbow
			const fr = o.foreSize || [2.2, 2.3], fb = o.foreEnd || [1.8, 1.9]
			kit.taper(arm, 'fore', o.fore, { a: [x1, elbow + 0.3, 0.15], b: [x2, wrist, -0.05], ra: fr, rb: fb, steps: 2, bevel: 0.45, curve: o.foreCurve ?? 0.25 })
			if (o.roll) kit.round(arm, 'roll', [x1 - 1.5, elbow - 0.5, 0.15 - 1.55], [x1 + 1.5, elbow + 0.6, 0.15 + 1.55], o.roll, { bevel: 0.45, axes: 'xz' })
		} else kit.taper(arm, 'fore', sleeve, { a: [x1, elbow + 0.3, 0.15], b: [x2, wrist, -0.05], ra: [2.3, 2.4], rb: [2.8 + wide, 2.9 + wide], steps: 2, bevel: o.bevel ?? 0.55 })
		if (o.cuff !== null && !o.fore) {
			const c = o.cuff || L.dark()
			const hw = (2.8 + wide) / 2 + 0.1
			kit.box(arm, 'cuff', [x2 - hw, wrist - 0.05, -0.05 - hw - 0.05], [x2 + hw, wrist + 0.45, -0.05 + hw + 0.05], c, { hide: ['up'] })
		}
		if (o.hand != 'none') L.hand(arm, s, [x2, wrist + 0.2, -0.1], o.handPaint || L.flat(o.skin || L.C.skin, { noise: 0.02 }), o)
		return [x2, wrist, -0.05]
	}
	/** A hand hanging from `at` (wrist): palm, curled fingers and a thumb pointing forward. claws: paint for nails. */
	L.hand = function (bone, s, at, paint, o = {}) {
		const [x, y, z] = at
		kit.round(bone, 'wrist', [x - 0.7, y - 0.9, z - 0.75], [x + 0.7, y + 0.3, z + 0.75], paint, { bevel: 0.25, axes: 'xz' })
		const fx = x - s * 0.05
		if (o.fist) {
			// a closed fist: palm, the curled fingers as one block on the inner side, knuckles forward
			kit.box(bone, 'palm', [x - 0.55, y - 2.3, z - 0.95], [x + 0.55, y - 0.6, z + 0.95], paint)
			kit.box(bone, 'fingers', [x - s * 0.2 - 0.5, y - 2.5, z - 1.0], [x - s * 0.2 + 0.5, y - 0.9, z + 0.85], paint)
			kit.box(bone, 'knuckles', [x - 0.5, y - 2.35, z - 1.15], [x + 0.5, y - 1.05, z - 0.9], paint)
			kit.arc(bone, 'thumb', paint, { at: [x - s * 0.35, y - 0.9, z - 0.85], plane: 'yz', angle: 160, bend: 30, count: 2, len: 0.7, size: [0.5, 0.5], size_end: [0.4, 0.4] })
			return
		}
		kit.round(bone, 'palm', [x - 0.55, y - 2.3, z - 0.95], [x + 0.55, y - 0.6, z + 0.95], paint, { bevel: 0.25 })
		for (let k = 0; k < 4; k++) {
			const zz = z - 0.75 + k * 0.5
			const end = kit.arc(bone, `finger_${k}`, paint, { at: [fx, y - 2.1, zz], plane: 'xy', angle: 180 + s * 12, bend: s * 22, count: 2, len: k == 0 || k == 3 ? 0.75 : 0.9, size: [0.5, 0.45], size_end: [0.42, 0.4], overlap: 0.3 })
			if (o.claws) kit.arc(bone, `claw_${k}`, o.claws, { at: end.at, plane: 'xy', angle: end.angle, bend: s * 15, count: 2, len: 0.55, size: [0.35, 0.35], size_end: [0.15, 0.15] })
		}
		kit.arc(bone, 'thumb', paint, { at: [x - s * 0.15, y - 0.9, z - 0.85], plane: 'yz', angle: 150, bend: 18, count: 2, len: 0.8, size: [0.5, 0.5], size_end: [0.4, 0.4] })
	}

	// ------------------------------------------------------------------------------------------- clothes
	/** The black sash round the waist with a knot on side `knot` (1 left, -1 right, 0 none) and two hanging ends. */
	L.sash = function (bone, y, hw, hd, o = {}) {
		const p = o.paint || L.cloth(L.C.black, { shadow: '#050507', seed: 21 })
		kit.round(bone, 'sash', [-hw, y, -hd], [hw, y + (o.h || 1.0), hd], p, { axes: 'xz', bevel: 0.6 })
		const k = o.knot ?? 1
		if (!k) return
		const kx = k * (hw - 0.6), kz = -hd + 0.6
		kit.round(bone, 'knot', [kx - 0.6, y - 0.05, kz - 0.75], [kx + 0.6, y + 1.05, kz + 0.25], p, { bevel: 0.25 })
		kit.arc(bone, 'sash_end_a', p, { at: [kx - 0.2, y + 0.1, kz - 0.35], plane: 'xy', angle: 180 - k * 8, bend: k * 3, count: 3, len: 1.3, size: [0.8, 0.25], size_end: [0.65, 0.2] })
		kit.arc(bone, 'sash_end_b', p, { at: [kx + k * 0.35, y + 0.1, kz - 0.1], plane: 'xy', angle: 180 + k * 18, bend: k * 4, count: 3, len: 1.1, size: [0.75, 0.25], size_end: [0.6, 0.2] })
	}
	/** A hanging cloth panel (coat tail, skirt) from y top to bottom at depth z: front-facing, flaring. */
	L.panel = function (bone, name, paint, o) {
		const xm = (o.x0 + o.x1) / 2, w = Math.abs(o.x1 - o.x0), t = o.thick || 0.5
		kit.taper(bone, name, paint, { a: [xm, o.top, o.z], b: [xm + (o.drift || 0), o.bottom, o.z + (o.zEnd || 0)], ra: [w, t], rb: [w + (o.flare || 0), t], steps: o.steps || 3, hide: o.hide })
	}
	/** Paint for a coat panel: folds, a black hem `hem` units high at the bottom, optional torn rows. */
	L.panelPaint = function (o = {}) {
		const base = o.base || L.C.white
		return L.cloth(base, {
			seed: o.seed || 31, crease: true,
			pattern: (p) => {
				if (o.bottom !== undefined && p.y < o.bottom + (o.hem ?? 0.45) && p.face != 'up') {
					if (o.torn && kit.rand(Math.round(p.x * 4), Math.round(p.z * 4), 3, o.seed || 1) > 0.8 && p.y < o.bottom + 0.2) return null
					return o.hemColor || L.C.trim
				}
				if (o.edgeX !== undefined && Math.abs(p.x - o.edgeX) < 0.3 && p.face == 'front') return L.C.trim
				if (o.tears && (p.face == 'front' || p.face == 'back')) {
					const k = kit.rand(Math.round(p.x * 2), Math.round(p.y * 0.7), 5, o.seed || 1)
					if (k > 0.985) return kit.mix(base, '#59616f', 0.6)
				}
				return undefined
			},
		})
	}
	/** A standing collar round the neck at y (open at the front by `open`). */
	L.collar = function (bone, n, paint, o = {}) {
		const r = o.r || 1.75, h = o.h || 1.9, y0 = n - (o.below ?? 0.7), t = o.t || 0.45, open = o.open ?? 0.7, zc = o.z ?? 0.2
		kit.box(bone, 'collar_back', [-r, y0, zc + r - t], [r, y0 + h, zc + r], paint)
		kit.sides((s, side) => {
			kit.box(bone, `collar_${side}`, [s * (r - t), y0, zc - r + 0.05], [s * r, y0 + h, zc + r - t], paint)
			kit.box(bone, `collar_front_${side}`, [s * open, y0, zc - r], [s * (r - t), y0 + h * 0.85, zc - r + t], paint)
		})
	}
	/** A sheathed sword lying front to back on the scabbard bone (hilt toward -Z). */
	L.sheathedSword = function (bone, at, o = {}) {
		const [x, y, z] = at
		const wrap = o.wrap || '#30323a', sheath = o.sheath || '#ece9e0', guard = o.guard || '#2c2a2e'
		const wrapP = kit.surface((p) => (((p.z * 2.2) % 1 + 1) % 1) < 0.5 ? wrap : kit.scale(wrap, 0.6), { noise: 0.02, rim: 0.05 })
		kit.round(bone, 'sheath', [x - 0.5, y - 0.45, z - 2.0], [x + 0.5, y + 0.45, z + 12.5], L.flat(sheath, { noise: 0.03 }), { bevel: 0.2, axes: 'xy' })
		kit.box(bone, 'sheath_tip', [x - 0.55, y - 0.5, z + 12.3], [x + 0.55, y + 0.5, z + 12.9], L.flat(o.tip || '#3a3840'))
		kit.box(bone, 'sheath_mouth', [x - 0.58, y - 0.53, z - 2.2], [x + 0.58, y + 0.53, z - 1.6], L.flat(o.tip || '#3a3840'))
		if (o.guardShape) o.guardShape(bone, [x, y, z - 2.3])
		else kit.box(bone, 'tsuba', [x - 1.0, y - 1.0, z - 2.55], [x + 1.0, y + 1.0, z - 2.25], L.flat(guard, { noise: 0.04 }))
		kit.box(bone, 'grip', [x - 0.42, y - 0.42, z - 6.1], [x + 0.42, y + 0.42, z - 2.5], wrapP)
		kit.box(bone, 'pommel', [x - 0.48, y - 0.48, z - 6.5], [x + 0.48, y + 0.48, z - 6.05], L.flat(guard))
	}

	/** Standard torso profile for an Arrancar: waist, chest, shoulders. Scaled by sx (width) and sd (depth). */
	L.prof = (sx = 1, sd = 1, chest = 4.1) => (t) => {
		const hw = t < 0.7 ? 3.4 + (chest - 3.4) * Math.sin(t / 0.7 * Math.PI / 2) : chest - (chest - 3.5) * ((t - 0.7) / 0.3) ** 2
		const hd = t < 0.75 ? 2.1 + 0.45 * Math.sin(t / 0.75 * Math.PI / 2) : 2.55 - 0.5 * ((t - 0.75) / 0.25) ** 2
		return [hw * sx, hd * sd, 0.1]
	}

	// ------------------------------------------------------------------------------------------- Nnoitra
	/**
	 * Nnoitra Gilga, sealed (o.released false) or Santa Teresa (true): very tall and thin, long closed jacket with
	 * tails to the knee, black shoulder-length hair, eyepatch over the left eye, one narrow eye and a huge grin.
	 * Builds every bone of the current model and returns them.
	 */
	L.nnoitra = function (o = {}) {
		const F = { hip: 14.4, shoulder: 26.4, neck: 28.8, armX: 4.5, legX: 1.8, armLen: 12.6, armIn: -0.45 }
		const n = F.neck, SKIN = '#e4c8ac', HAIR = '#1c1b22'
		const hair = L.hair(HAIR, { seed: 12, dark: '#0c0b10', light: '#3a3c4c' })
		const B = {}
		B.root = kit.bone('root', [0, 0, 0])
		B.body = kit.bone('body', [0, F.hip, 0], B.root)
		B.head = kit.bone('head', [0, n, 0], B.body)
		B.right_arm = kit.bone('right_arm', [-F.armX, F.shoulder, 0], B.body)
		B.left_arm = kit.bone('left_arm', [F.armX, F.shoulder, 0], B.body)
		B.right_leg = kit.bone('right_leg', [-F.legX, F.hip, 0], B.root)
		B.left_leg = kit.bone('left_leg', [F.legX, F.hip, 0], B.root)
		B.back = kit.bone('jacket_back', [0, 16.08, 2.97], B.body)
		B.skirt_right = kit.bone('skirt_front_right', [-2.7, 16.08, -3.38], B.body)
		B.skirt_left = kit.bone('skirt_front_left', [2.7, 16.08, -3.38], B.body)
		B.hair1 = kit.bone('hair_back_1', [0, 29.52, 4.28], B.head)
		B.hair2 = kit.bone('hair_back_2', [0, 22.32, 4.28], B.hair1)

		// legs and waist
		kit.sides((s, side) => L.hakamaLeg(B[`${side}_leg`], s, F, { boot: { top: 6.6 } }))
		kit.round(B.body, 'hakama_waist', [-3.35, F.hip - 0.9, -2.15], [3.35, F.hip + 1.5, 2.25], L.cloth(L.C.white, { seed: 8 }), { bevel: 0.7, axes: 'xz' })
		// a long jacket open from the neck down over the midsection, closed at the waist
		const prof = L.prof(0.86, 0.86, 3.85)
		const midriff = kit.surface((p) => {
			const x = Math.abs(p.x)
			if (x < 0.1 && p.y < 25.5) return kit.scale(SKIN, 0.86)
			if (p.y > 25.3 && p.y < 25.55 && x < 2.0) return kit.scale(SKIN, 0.84)
			if (p.y < 24.5 && p.y > 18.5 && x > 0.5 && x < 1.4 && ((p.y - 18.5) % 1.5) < 0.2) return kit.scale(SKIN, 0.88)
			return SKIN
		}, { noise: 0.02, rim: 0.03 })
		const jacket = L.jacket({ closed: true, open: (y) => y > F.hip + 3.0 ? 0.35 + (y - F.hip - 3.0) * 0.15 : 0, inner: midriff, seed: 14 })
		L.torso(B.body, 'torso', jacket, { y0: F.hip + 1.0, y1: n - 0.1, steps: 6, prof })
		L.sash(B.body, F.hip + 0.95, 3.25, 2.2, { knot: 1 })
		const tail = (seed, edge) => L.panelPaint({ bottom: 7.7, edgeX: edge, seed, tears: true })
		kit.sides((s, side) => L.panel(B[`skirt_${side}`], 'tail', tail(5 + s, s * 0.3), { x0: s * 0.15, x1: s * 3.45, top: 16.6, bottom: 7.7, z: -2.55, thick: 0.45, flare: 0.9, drift: s * 0.45, zEnd: -0.25, steps: 3 }))
		L.panel(B.back, 'tail_back', tail(9), { x0: -3.45, x1: 3.45, top: 16.6, bottom: 7.7, z: 2.65, thick: 0.45, flare: 1.6, zEnd: 0.5, steps: 3 })
		kit.sides((s) => L.panel(B.back, `tail_side_${s}`, tail(12), { x0: s * 3.3, x1: s * 3.75, top: 16.6, bottom: 8.6, z: 0.1, thick: 4.7, flare: 0.5, drift: s * 0.3, steps: 2 }))
		L.collar(B.body, n, L.jacket({ extra: (p) => p.y > n + 1.2 ? L.C.trim : undefined }), { r: 1.65, h: 2.1, open: 0.6 })

		// arms: long and thin
		kit.sides((s, side) => {
			const [x, y, z] = L.arm(B[`${side}_arm`], s, F, { skin: SKIN, fist: true })
			// three rings on each wrist
			for (let i = 0; i < 3; i++) kit.box(B[`${side}_arm`], `wrist_ring_${i}`, [x - 0.84, y - 0.8 + i * 0.3, z - 0.97], [x + 0.84, y - 0.6 + i * 0.3, z + 0.97], kit.surface('#d3bb63', { noise: 0.03, rim: 0.2 }))
		})

		// head: one narrow eye, an eyepatch over the left, a huge toothy grin
		L.head(B.head, {
			n, skin: SKIN, width: 2.5, mouth: 'none',
			eyes: { iris: '#6a5a7a', style: 'narrow', lid: '#100f14', skip: 'left', outerLid: true },
			brows: { color: HAIR, tilt: -12, y: 4.0, h: 0.25, skip: 'left' },
			face: (p, y) => {
				const x = Math.abs(p.x), t = Math.min(1, x / 1.85)
				// released: a golden marking from the forehead down through the right eye to below it
				if (o.released && Math.abs(p.x + 1.0) < 0.2 && y > 2.55 && y < 5.0) return { c: '#e6be3c', glow: true }
				if (x > 1.85) return undefined
				const top = 2.5 + 0.15 * t * t, bot = 1.55 + 0.75 * t * t
				if (y > bot && y < top) {
					if (y > top - 0.12 || y < bot + 0.12) return '#3a1c1c'
					// the upper teeth fill the top of the grin, the mouth is dark below them
					if (y < (top + bot) / 2 - 0.05) return '#2a1212'
					return (((p.x + 5) * 4) % 1 + 1) % 1 < 0.22 ? '#b9b2a0' : '#f4f1e6'
				}
				return undefined
			},
		})
		// eyepatch and its strap
		// a large white eyepatch over the LEFT eye (+X), a black strap
		const patch = kit.surface('#18181c', { noise: 0.03, rim: 0.12 })
		kit.round(B.head, 'eyepatch', [0.2, n + 2.6, -3.25], [2.45, n + 4.75, -2.75], L.bonePaint({ base: '#f1efe8', seed: 13 }), { bevel: [0.35, 0.35, 0.1] })
		kit.box(B.head, 'strap_up', [0.9, n + 4.5, -3.12], [1.25, n + 6.9, -2.9], patch, { rot: [0, 0, -24], pivot: [1.1, n + 4.5, -3] })
		kit.box(B.head, 'strap_side', [2.6, n + 3.6, -2.5], [2.9, n + 4.0, 2.4], patch)
		// hair: straight, black, to the shoulders; parted bangs
		L.hairCap(B.head, n, hair, { width: 2.5, back: 1.2, sideLow: 2.0, front: 5.3 })
		L.backFall(B.head, n, hair, 'crown', { xs: [-2.0, -1.0, 0, 1.0, 2.0], z: -0.3, top: 6.95, angle: -95, bend: 34, count: 5, len: 1.4, size: [1.1, 0.9], size_end: [1.0, 0.6] })
		kit.sides((s, side) => {
			L.sideSweep(B.head, n, hair, `side_${side}`, { dir: s, x: s * 1.3, top: 7.0, zs: [-2.4, -1.2, 0.0, 1.3], angle: 96, bend: 30, count: (i) => (i < 1 ? 3 : 4), len: 1.35, size: [0.85, 1.05], size_end: [0.6, 0.9] })
			for (let i = 0; i < 3; i++) L.lock(B.head, `hang_${side}_${i}`, hair, { at: [s * 2.95, n + 4.2, -1.7 + i * 1.6], plane: 'xy', angle: 180 - s * 4, count: 3, len: 1.5, size: [0.6, 1.2], size_end: [0.45, 0.9] })
			if (s > 0) for (let i = 0; i < 3; i++) L.lock(B.head, `veil_${i}`, hair, { at: [1.45 + i * 0.55, n + 6.0, -3.35 + i * 0.1], plane: 'yz', angle: 176 + i * 2, bend: 1, count: 4, len: 1.35, size: [0.6, 0.45], size_end: [0.45, 0.35] })
			for (let i = 0; i < 3; i++) L.lock(B.head, `bang_${side}_${i}`, hair, { at: [s * (0.25 + i * 0.6), n + 6.6, -3.15], plane: 'xy', angle: s * (120 + i * 12), bend: s * 12, count: 2, len: 1.0, size: [0.55, 0.45], size_end: [0.3, 0.3] })
		})
		for (let i = 0; i < 6; i++) L.lock(B.hair1, `fall_${i}`, hair, { at: [-2.5 + i, 29.9, 3.65], plane: 'yz', angle: 182, count: 3, len: 2.0, size: [1.1, 0.9], size_end: [0.9, 0.6], overlap: 0.2 })
		for (let i = 0; i < 5; i++) L.lock(B.hair2, `tip_${i}`, hair, { at: [-2.0 + i, 25.0, 3.55], plane: 'yz', angle: 186, count: 2, len: 1.2, size: [0.9, 0.6], size_end: [0.3, 0.3] })
		return { F, B, n, SKIN }
	}
	/** A crescent blade in the xy plane on bone b centred at [x, y, z]: horns toward d (-1 or 1), r = half height. */
	L.crescent = function (b, name, paint, at, d, o = {}) {
		const [x, y, z] = at, k = o.count || 5, len = o.len || 1.5, bend = o.bend || 16, t = o.t || 0.5
		kit.arc(b, `${name}_up`, paint, { at: [x, y, z], plane: 'xy', angle: d * 8, bend: d * bend, count: k, len, size: [o.w || 1.6, t], size_end: [0.3, t * 0.7], overlap: 0.35 })
		kit.arc(b, `${name}_down`, paint, { at: [x, y + 0.2, z], plane: 'xy', angle: 180 - d * 8, bend: -d * bend, count: k, len, size: [o.w || 1.6, t], size_end: [0.3, t * 0.7], overlap: 0.35 })
	}

	// ------------------------------------------------------------------------------------------- Starrk
	/** Fur paint: grey-brown strands. */
	L.fur = (base = '#8b7b69', seed = 3) => kit.surface((p) => {
		const a = p.face == 'front' || p.face == 'back' ? p.x : p.z
		const v = kit.noise(a * 3, p.y * 0.8, p.face == 'up' ? p.z * 3 : 0, 1, seed)
		return v > 0.66 ? kit.scale(base, 1.25) : v < 0.3 ? kit.scale(base, 0.68) : base
	}, { noise: 0.06, rim: 0.12 })
	/**
	 * Coyote Starrk, sealed (o.released false) or in Los Lobos (true). Both: a lazy slouch, wavy dark brown hair to
	 * the base of the neck parted in the middle, sleepy blue-grey eyes, a faded goatee, the fanged lower-jaw
	 * fragment lying along the neck and the Hollow hole on the sternum below it. Sealed: white jacket outlined in
	 * black with an upturned collar, a wide matador sash, hakama, white gloves. Released: dark tight trousers with
	 * grey fur leggings, a dark double-breasted vest, grey fur armbands from elbow to wrist, black gloves (the
	 * jacket, eyepiece and pistols are added by the script). Builds the shared bones and returns them.
	 */
	L.starrk = function (o = {}) {
		const F = { hip: 11.4, shoulder: 20.9, neck: 22.8, armX: 4.75, legX: 1.9 }
		const n = F.neck, SKIN = '#e9c8a6', HAIR = '#4e3322'
		const hair = L.hair(HAIR, { seed: 21, dark: '#2f1e13', light: '#6e4c33' })
		const mask = L.bonePaint({ seed: 3 })
		const teeth = kit.surface('#faf8f0', { noise: 0.02, rim: 0.05 })
		const fur = L.fur('#9a958e', 8)
		const B = {}
		B.root = kit.bone('root', [0, 0, 0])
		B.body = kit.bone('body', [0, F.hip, 0], B.root)
		B.head = kit.bone('head', [0, n, 0], B.body)
		B.right_arm = kit.bone('right_arm', [-F.armX, F.shoulder, 0], B.body)
		B.left_arm = kit.bone('left_arm', [F.armX, F.shoulder, 0], B.body)
		B.right_leg = kit.bone('right_leg', [-F.legX, F.hip, 0], B.root)
		B.left_leg = kit.bone('left_leg', [F.legX, F.hip, 0], B.root)

		// legs and waist
		if (o.released) {
			const trousers = L.cloth('#2c2b33', { seed: 25, shadow: '#141318' })
			kit.sides((s, side) => L.slimLeg(B[`${side}_leg`], s, F, { cloth: trousers, fur }))
			kit.round(B.body, 'hips', [-3.5, F.hip - 0.9, -2.2], [3.5, F.hip + 1.5, 2.3], trousers, { bevel: 0.7, axes: 'xz' })
			kit.round(B.body, 'belt', [-3.6, F.hip + 0.6, -2.3], [3.6, F.hip + 1.3, 2.4], L.dark('#3a2c22'), { bevel: 0.5, axes: 'xz' })
		} else {
			kit.sides((s, side) => L.hakamaLeg(B[`${side}_leg`], s, F))
			kit.round(B.body, 'hakama_waist', [-3.75, F.hip - 0.9, -2.35], [3.75, F.hip + 1.5, 2.45], L.cloth(L.C.white, { seed: 8 }), { bevel: 0.7, axes: 'xz' })
		}
		// a slouch: the chest and shoulders sit forward of the hips
		const base = L.prof(1.03, 1.02, 4.15)
		const prof = (t) => { const [hw, hd, zc] = base(t); return [hw, hd, zc - 0.5 * t * t] }
		const chest = kit.surface((p) => Math.abs(p.x) < 0.1 && p.y < 21 ? kit.scale(SKIN, 0.88) : SKIN, { noise: 0.02, rim: 0.03 })
		const hole = { y: 19.1, r: 0.6, backed: true, back: o.released ? '#2a2930' : '#b9bcc4', rimW: 0.3 }
		if (o.released) {
			// dark double-breasted vest: two rows of buttons, open in a V over the hole
			const vest = L.cloth('#34323c', { seed: 27, shadow: '#17161c', pattern: (p) => {
				if (p.face != 'front') return undefined
				const x = Math.abs(p.x), open = p.y > 18.2 ? 0.2 + (p.y - 18.2) * 0.4 : 0
				if (x < open) return chest(p)
				if (x < open + 0.25) return '#15141a'
				if (Math.abs(x - 1.5) < 0.2 && ((p.y - 13) % 1.8 + 1.8) % 1.8 < 0.4 && p.y < 18.4) return '#c9b67a'
				return undefined
			} })
			L.torso(B.body, 'torso', vest, { y0: F.hip + 1.0, y1: n - 0.1, steps: 5, prof, hole, rim: mask })
		} else {
			// white jacket outlined in black, a V at the throat down to the hole, a wide matador sash
			const open = (y) => y > 18.2 ? 0.25 + (y - 18.2) * 0.42 : 0
			L.torso(B.body, 'torso', L.jacket({ open, inner: chest, seed: 23, edge: 0.4 }), { y0: F.hip + 1.0, y1: n - 0.1, steps: 5, prof, hole, rim: mask })
			const sash = L.cloth(L.C.black, { shadow: '#050507', seed: 22 })
			kit.round(B.body, 'matador_sash', [-4.05, F.hip + 0.7, -2.65], [4.05, F.hip + 3.3, 2.6], sash, { axes: 'xz', bevel: 0.7 })
			kit.round(B.body, 'sash_knot', [2.1, F.hip + 1.2, -3.15], [3.5, F.hip + 2.9, -2.2], sash, { bevel: 0.3 })
			kit.arc(B.body, 'sash_end', sash, { at: [2.9, F.hip + 1.4, -2.75], plane: 'xy', angle: 172, bend: 3, count: 3, len: 1.5, size: [1.1, 0.3], size_end: [0.9, 0.25] })
			// upturned collar, white outside with a black edge
			const col = L.jacket({ extra: (p) => p.y > n + 1.3 ? L.C.trim : undefined })
			kit.sides((s, side) => kit.box(B.body, `collar_${side}`, [s * 1.5, n - 0.9, -2.0], [s * 2.0, n + 1.7, 1.6], col, { rot: [0, 0, s * 14], pivot: [s * 1.7, n - 0.9, 0] }))
			kit.box(B.body, 'collar_back', [-1.95, n - 0.9, 1.25], [1.95, n + 1.9, 1.75], col, { rot: [-10, 0, 0], pivot: [0, n - 0.9, 1.5] })
		}
		// the fanged lower jaw lying along the neck: a U of bone round the front of the neck, fangs pointing up
		const jy = n + 0.35
		kit.round(B.body, 'jaw_front', [-1.4, jy - 0.6, -1.85], [1.4, jy + 0.05, -0.85], mask, { bevel: 0.2 })
		kit.sides((s, side) => kit.box(B.body, `jaw_side_${side}`, [s * 1.05, jy - 0.55, -1.4], [s * 1.5, jy + 0.0, 0.8], mask))
		for (let i = 0; i < 5; i++) kit.box(B.body, `jaw_tooth_${i}`, [-0.95 + i * 0.42, jy, -1.8], [-0.7 + i * 0.42, jy + (i == 0 || i == 4 ? 0.7 : 0.35), -1.55], teeth)

		// arms: gloves; released: fur armbands from elbow to wrist
		const glove = L.flat(o.released ? '#1d1c22' : '#f1f0ea', { noise: 0.03 })
		kit.sides((s, side) => L.arm(B[`${side}_arm`], s, F, o.released
			? { handPaint: glove, fist: true, fore: fur, foreSize: [2.9, 3.0], foreEnd: [2.6, 2.7], foreCurve: 0.3, sleeve: L.cloth('#f2f1ec', { seed: 61 }) }
			: { handPaint: glove }))

		// head: sleepy, a faded goatee
		L.head(B.head, {
			n, skin: SKIN, mouth: 'line', lip: '#9a6656',
			eyes: { iris: '#7d93a8', style: 'sleepy', lid: '#2a1c14' },
			brows: { color: '#3e2819', tilt: 11, y: 4.05, h: 0.28 },
			face: (p, y) => {
				const x = Math.abs(p.x)
				if (y > 1.35 && y < 2.0 && x < 0.4) return kit.mix(SKIN, '#3e2819', 0.6) // faded goatee
				if (y < 2.2 && x > 0.55 && kit.rand(Math.round(p.x * 4), Math.round(y * 4), 2) > 0.7) return kit.mix(SKIN, '#6a5240', 0.3)
				return undefined
			},
		})
		// wavy hair to the base of the neck, parted in the middle
		const wave = (k) => (k % 2 ? 14 : -10)
		L.hairCap(B.head, n, hair, { back: 1.0, sideLow: 2.4, front: 5.3 })
		kit.sides((s, side) => {
			L.sideSweep(B.head, n, hair, `side_${side}`, { dir: s, x: s * 0.5, top: 7.05, zs: [-2.3, -1.3, -0.3, 0.7, 1.7, 2.6], angle: 82, bend: 32, count: (i) => (i < 1 ? 4 : 5), len: 1.35, size: [0.9, 1.05], size_end: [0.6, 0.75] })
			for (let i = 0; i < 3; i++) L.lock(B.head, `wave_${side}_${i}`, hair, { at: [s * 3.0, n + 3.0, -1.5 + i * 1.5], plane: 'xy', angle: 180 - s * 8, bend: (k) => s * wave(k), count: 2, len: 1.25, size: [1.0, 1.3], size_end: [0.6, 0.8] })
			if (s > 0) for (let i = 0; i < 3; i++) L.lock(B.head, `veil_${i}`, hair, { at: [1.45 + i * 0.55, n + 6.0, -3.35 + i * 0.1], plane: 'yz', angle: 176 + i * 2, bend: 1, count: 4, len: 1.35, size: [0.6, 0.45], size_end: [0.45, 0.35] })
			for (let i = 0; i < 3; i++) L.lock(B.head, `bang_${side}_${i}`, hair, { at: [s * (0.3 + i * 0.7), n + 6.5, -3.15], plane: 'xy', angle: s * (150 + i * 8), bend: (k) => s * wave(k + i), count: 3, len: 0.8, size: [0.6, 0.45], size_end: [0.3, 0.3] })
		})
		L.backFall(B.head, n, hair, 'back', { xs: [-2.3, -1.15, 0, 1.15, 2.3], z: 0.5, top: 7.0, angle: -95, bend: (k) => (k < 2 ? -30 : wave(k)), count: 5, len: 1.35, size: [1.2, 0.95], size_end: [0.8, 0.55] })
		return { F, B, n, SKIN, hair, mask, fur }
	}

	/**
	 * A coat shell over a torso, open at the front: per slab a back half and two front halves, `pad` outside the
	 * torso profile prof (as L.torso). open(y) is the half width of the front opening.
	 */
	L.shell = function (bone, name, paint, o) {
		const n = o.steps || 4, pad = o.pad ?? 0.35
		for (let k = 0; k < n; k++) {
			const ya = o.y0 + (o.y1 - o.y0) * k / n, yb = o.y0 + (o.y1 - o.y0) * (k + 1) / n
			const [hw, hd, zc] = o.prof(((ya + yb) / 2 - o.y0) / (o.y1 - o.y0))
			const W = hw + pad, D = hd + pad, op = o.open((ya + yb) / 2)
			kit.round(bone, `${name}_${k}_back`, [-W, ya, zc], [W, yb, zc + D], paint, { axes: 'xz', bevel: 0.6, hide: ['front'] })
			kit.sides((s) => kit.box(bone, `${name}_${k}_${s}`, [s * op, ya, zc - D], [s * W, yb, zc + 0.05], paint, { hide: ['back'] }))
		}
	}
	// ------------------------------------------------------------------------------------------- bat wings
	/**
	 * A bat wing on two bones (inner from the shoulder blade, outer from the wrist joint): a black spar along the
	 * top, finger ribs fanning down and a membrane with a scalloped lower edge (cut out of the paint).
	 *   s     side (-1 right, 1 left); Y the spar height; X0, X1, X2 where the inner bone, joint and tip are
	 *   drop  [at the body, at the joint, at the tip]: how far the membrane hangs below the spar
	 */
	L.batWing = function (inner, outer, s, o) {
		const { Y, X0, X1, X2 } = o, z = o.z ?? 3.6, drop = o.drop
		const black = kit.surface('#18161d', { noise: 0.04, rim: 0.12 })
		const claw = kit.surface('#d9d6cc', { noise: 0.02, rim: 0.05 })
		const membrane = (xa, xb, da, db, ribs, seed) => kit.surface((p) => {
			const u = (Math.abs(p.x) - xa) / (xb - xa)
			const low = Y - (da + (db - da) * u)
			const f = ((u * ribs) % 1 + 1) % 1
			const edge = low + (o.scallop ?? 1.6) * Math.sin(Math.PI * f)
			if (p.y < edge) return null
			const v = kit.noise(p.x * 2, p.y * 0.6, 0, 1.4, seed)
			return v > 0.7 ? '#2a2632' : v < 0.25 ? '#0e0d12' : '#1b1920'
		}, { noise: 0.03, rim: 0 })
		const part = (bone, name, xa, xb, da, db, ribs, seed) => {
			kit.taper(bone, `${name}_spar`, black, { axis: 'x', a: [s * xa, Y, z], b: [s * xb, Y, z], ra: [o.thick || 0.9, 0.75], rb: [(o.thick || 0.9) * 0.7, 0.6], steps: 2 })
			kit.box(bone, `${name}_membrane`, [s * (xa + 0.1), Y - Math.max(da, db) - 0.1, z - 0.12], [s * xb, Y, z + 0.12], membrane(xa, xb, da, db, ribs, seed), { hide: ['up', 'down', 'left', 'right'] })
			for (let k = 1; k <= ribs; k++) {
				const x = xa + (xb - xa) * (k / ribs), d = da + (db - da) * (k / ribs)
				kit.arc(bone, `${name}_rib_${k}`, black, { at: [s * (x - 0.3), Y, z], plane: 'xy', angle: s * 168, count: 2, len: d / 2 + 0.25, size: [0.4, 0.4], size_end: [0.2, 0.3], overlap: 0.1 })
			}
		}
		part(inner, 'wing', X0, X1, drop[0], drop[1], o.ribs1 || 2, 3)
		part(outer, 'wing_outer', X1 - 0.2, X2, drop[1], drop[2], o.ribs2 || 3, 4)
		kit.ball(outer, 'wing_wrist', [s * X1, Y, z], [0.7, 0.7, 0.55], black, { slices: 3 })
		kit.arc(outer, 'wing_thumb', claw, { at: [s * X1, Y + 0.4, z], plane: 'xy', angle: s * -10, bend: s * 25, count: 2, len: 0.8, size: [0.45, 0.45], size_end: [0.2, 0.2] })
		kit.arc(outer, 'wing_tip', black, { at: [s * (X2 - 0.3), Y, z], plane: 'xy', angle: s * 100, bend: s * 25, count: 2, len: 1.0, size: [0.5, 0.45], size_end: [0.2, 0.2] })
		kit.box(inner, 'wing_root', [s * 1.0, Y - 1.4, 2.1], [s * (X0 + 0.9), Y + 0.5, z + 0.3], black)
	}

	// ------------------------------------------------------------------------------------------- Ulquiorra
	/**
	 * Ulquiorra Cifer: o.form 'sealed', 'released' or 'segunda'. Chalk-white skin, green slit-pupil eyes, thick
	 * brows, a black upper lip, teal tear lines; builds the bones every form shares and the form's head and body.
	 */
	L.ulquiorra = function (o = {}) {
		const form = o.form || 'sealed'
		const F = { hip: 10.8, shoulder: 19.8, neck: 21.6, armX: 4.5, legX: 1.8, armLen: 10.2, armIn: -0.2 }
		const n = F.neck, SKIN = '#f3f1ec', HAIR = '#121116', TEAR = form == 'segunda' ? '#1e6a55' : '#1d9e8a'
		const hair = L.hair(HAIR, { seed: 31, dark: '#050407', light: '#2c2d38' })
		const bone = L.bonePaint({ base: '#f4f1e6', seed: 6 })
		const B = {}
		B.root = kit.bone('root', [0, 0, 0])
		B.body = kit.bone('body', [0, F.hip, 0], B.root)
		B.head = kit.bone('head', [0, n, 0], B.body)
		B.right_arm = kit.bone('right_arm', [-F.armX, F.shoulder, 0], B.body)
		B.left_arm = kit.bone('left_arm', [F.armX, F.shoulder, 0], B.body)
		B.right_leg = kit.bone('right_leg', [-F.legX, F.hip, 0], B.root)
		B.left_leg = kit.bone('left_leg', [F.legX, F.hip, 0], B.root)
		const tw = form == 'sealed' ? 0.26 : form == 'released' ? 0.45 : 0.62
		// ---- head
		L.head(B.head, {
			n, skin: SKIN, width: 2.45, mouth: 'none',
			eyes: { iris: '#3cc46e', style: 'wide', glow: true, lid: '#08080a', outerLid: true, slit: true, white: '#f8f8f4' },
			brows: { color: HAIR, tilt: 0, y: 4.0, h: 0.4 },
			face: (p, y) => {
				const x = Math.abs(p.x)
				if (Math.abs(x - 1.0) < tw / 2 && y > 1.0 && y < 3.35) return { c: TEAR, glow: true }
				if (x < 0.55 && y > 2.2 && y < 2.36) return '#121116' // black upper lip
				if (x < 0.42 && y > 2.06 && y < 2.2) return form == 'sealed' ? '#c9b8b4' : '#3a3036'
				return undefined
			},
		})
		// ---- hair: short and messy with a lock between the eyes (longer when released)
		const long = form != 'sealed'
		L.hairCap(B.head, n, hair, { width: 2.45, back: long ? 1.0 : 1.6, sideLow: 2.2, front: 5.2 })
		kit.sides((s, side) => {
			L.sideSweep(B.head, n, hair, `side_${side}`, { dir: s, x: s * 0.3, top: 7.0, zs: [-2.3, -1.3, -0.3, 0.7, 1.7, 2.6], angle: 88, bend: 34, count: (i) => (i < 2 ? 4 : 5), len: 1.3, size: [0.85, 1.0], size_end: [0.3, 0.35] })
			for (let i = 0; i < 2; i++) L.lock(B.head, `bang_${side}_${i}`, hair, { at: [s * (0.75 + i * 0.75), n + 6.2, -3.15], plane: 'xy', angle: s * (165 + i * 6), bend: -s * 6, count: 3, len: 0.85, size: [0.6, 0.45], size_end: [0.2, 0.2] })
		})
		L.lock(B.head, 'centre_lock', hair, { at: [0, n + 6.2, -3.2], plane: 'yz', angle: 178, bend: -3, count: 3, len: 1.05, size: [0.65, 0.45], size_end: [0.2, 0.25] })
		L.backFall(B.head, n, hair, 'back', { xs: [-2.0, -1.0, 0, 1.0, 2.0], z: 0.6, top: 6.95, angle: -95, bend: (k) => (k < 2 ? -32 : -4), count: 5, len: 1.3, size: [1.1, 0.9], size_end: [0.35, 0.3] })
		if (long) {
			B.hair1 = kit.bone('hair_back_1', [0, 22.5, 4.32], B.head)
			B.hair2 = kit.bone('hair_back_2', [0, form == 'segunda' ? 14.4 : 15.3, 4.32], B.hair1)
			const y2 = form == 'segunda' ? 14.4 : 15.3
			for (let i = 0; i < 6; i++) L.lock(B.hair1, `fall_${i}`, hair, { at: [-2.5 + i, 23.4, 3.4 + Math.abs(-2.5 + i) * -0.12], plane: 'yz', angle: 181, bend: 0.5, count: 3, len: (23.6 - y2) / 3 + 0.3, size: [1.1, 0.8], size_end: [1.0, 0.65], overlap: 0.2 })
			for (let i = 0; i < 6; i++) L.lock(B.hair2, `tip_${i}`, hair, { at: [(-2.5 + i) * 1.1, y2 + 0.5, 3.35], plane: 'xy', angle: 180 + (-2.5 + i) * -5, count: 3, len: form == 'segunda' ? 2.2 : 1.5, size: [1.0, 0.7], size_end: [0.3, 0.3] })
		}
		return { F, B, n, SKIN, hair, bone, TEAR }
	}

	return L
}
