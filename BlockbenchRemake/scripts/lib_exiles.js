// Shared person builder for the trader / mod soul remakes (exile_chispa, exile_caparazon, exile_pinto,
// expedition_survivor, rukongai_merchant, mod_soul, mod_soul_kon).
//
//   const lib = require(path.resolve('BlockbenchRemake/scripts/lib_exiles.js'))(kit)
//
// Everything is designed on one BASE person 1.8 blocks tall (the mod's humanoid template: hip 11.04, neck 22.08,
// shoulders +-4.6 at 20.24, legs +-1.84) and scaled by a "space": k (uniform), kx / kz (width / depth), and a head
// space that may grow about the neck (hs). Scripts give every coordinate in base units; paint functions receive
// base coordinates too, so one face or pattern fits every size.
module.exports = function (kit) {
	const L = {}
	const AX = { x: 0, y: 1, z: 2 }
	const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v))
	L.clamp = clamp

	// ------------------------------------------------------------------------------------------- spaces
	/** A coordinate space: final = A + (base - a) * s. Every kit builder, taking base coordinates. */
	L.space = function (s, a = [0, 0, 0], A = [0, 0, 0]) {
		const f = (p) => p.map((v, i) => A[i] + (v - a[i]) * s[i])
		const g = (q) => q.map((v, i) => a[i] + (v - A[i]) / s[i])
		const m = (s[0] + s[1] + s[2]) / 3
		const wrap = (paint) => (p) => { const q = g([p.x, p.y, p.z]); return paint({ ...p, x: q[0], y: q[1], z: q[2] }) }
		const opt = (o = {}) => {
			const r = { ...o }
			if (o.pivot) r.pivot = f(o.pivot)
			if (o.inflate) r.inflate = o.inflate * m
			if (o.bevel != null) r.bevel = Array.isArray(o.bevel) ? o.bevel.map((v, i) => v * s[i]) : [o.bevel * s[0], o.bevel * s[1], o.bevel * s[2]]
			return r
		}
		const S = {
			f, g, s, m, a, A,
			sub: (scale, anchor) => L.space(s.map((v, i) => v * (Array.isArray(scale) ? scale[i] : scale)), anchor, f(anchor)),
			bone: (name, pivot, parent, rot) => kit.bone(name, f(pivot), parent, rot),
			box: (bone, name, lo, hi, paint, o) => kit.box(bone, name, f(lo), f(hi), wrap(paint), opt(o)),
			round: (bone, name, lo, hi, paint, o) => kit.round(bone, name, f(lo), f(hi), wrap(paint), opt(o)),
			taper: (bone, name, paint, o) => {
				const ai = AX[o.axis || 'y'], others = [0, 1, 2].filter(k => k != ai)
				return kit.taper(bone, name, wrap(paint), { ...opt(o), a: f(o.a), b: f(o.b), ra: o.ra.map((v, j) => v * s[others[j]]), rb: o.rb.map((v, j) => v * s[others[j]]), curve: (o.curve || 0) * m })
			},
			ball: (bone, name, c, r, paint, o) => kit.ball(bone, name, f(c), r.map((v, i) => v * s[i]), wrap(paint), opt(o)),
			arc: (bone, name, paint, o) => {
				const plane = o.plane || 'yz'
				const cross = plane == 'xz' ? [0, 1] : [0, 2]
				const sz = (v) => v && [v[0] * s[cross[0]], v[1] * s[cross[1]]]
				const len = typeof o.len == 'function' ? (k) => o.len(k) * m : o.len * m
				const r = kit.arc(bone, name, wrap(paint), { ...opt(o), at: f(o.at), size: sz(o.size), size_end: sz(o.size_end), len })
				return { at: g(r.at), angle: r.angle }
			},
		}
		return S
	}

	// ------------------------------------------------------------------------------------------- paint
	/** Mix toward dirt where noise is high; more near the ground (below `low`). */
	L.dirt = function (c, p, amount = 0.3, col = '#a8916a', low = 4, seed = 21) {
		const n = kit.noise(p.x, p.y, p.z, 1.6, seed) + (p.y < low ? (low - p.y) / low * 0.45 : 0)
		const t = clamp((n - (1 - amount)) * 2.2)
		return t > 0 ? kit.mix(c, col, t * 0.75) : c
	}
	/** Cloth: soft creases running mostly along y, a deeper fold here and there. fn: colour or (p) => colour. */
	L.fabric = function (fn, o = {}) {
		const seed = o.seed || 7, fold = o.fold ?? 1
		return kit.surface((p) => {
			let c = typeof fn == 'function' ? fn(p) : fn
			if (!c || typeof c == 'object') return c
			const n = kit.noise(p.x * 1.7, p.y * 0.35, p.z * 1.7, 2, seed)
			let f = 1 + (n - 0.5) * 0.22 * fold
			if (n < 0.2) f *= 1 - 0.13 * fold
			if (o.dirt) c = L.dirt(c, p, o.dirt, o.dirtColor, o.dirtLow)
			return kit.scale(c, f)
		}, { noise: o.noise ?? 0.035, rim: o.rim ?? 0.1, shade: o.shade, light: o.light })
	}
	L.skin = (tone, o = {}) => kit.surface(tone, { noise: 0.02, rim: o.rim ?? 0.06, shade: o.shade })
	L.flat = (c) => kit.surface(c, { noise: 0, rim: 0 })
	/** Hair: streaks along the lock, a darker root. */
	L.hairPaint = (base, seed = 3) => kit.surface((p) => {
		const n = kit.noise(p.x * 2.5, p.y * 0.6, p.z * 2.5, 1.2, seed)
		return kit.scale(base, 0.82 + n * 0.32)
	}, { noise: 0.04, rim: 0.12 })
	/** Bone / mask white with faint mottling. */
	L.bonePaint = (base = '#ece6d8', o = {}) => kit.surface((p) => {
		let c = kit.scale(base, 1 - 0.1 * kit.noise(p.x, p.y, p.z, 2.5, o.seed || 5))
		if (o.cracks && kit.noise(p.x * 3, p.y * 3, p.z * 3, 1.5, 41) > 0.82) c = kit.scale(c, 0.62)
		return c
	}, { noise: 0.03, rim: o.rim ?? 0.1, shade: o.shade })
	L.wood = (base = '#7a5534', seed = 9) => kit.surface((p) => {
		const g = Math.sin((p.x + p.z) * 3 + kit.noise(p.x, p.y, p.z, 2, seed) * 5)
		return kit.scale(base, 0.88 + 0.12 * g)
	}, { noise: 0.05, rim: 0.12 })
	L.straw = (base = '#c9a85c', o = {}) => kit.surface((p) => {
		const along = o.along == 'x' ? p.x : o.along == 'z' ? p.z : p.y
		const across = o.along == 'x' ? p.y + p.z : p.x + p.z
		const weave = (Math.floor(along * 2) + Math.floor(across * 2)) % 2 == 0 ? 1.06 : 0.92
		return kit.scale(base, weave * (0.9 + 0.2 * kit.noise(p.x, p.y, p.z, 1.5, 13)))
	}, { noise: 0.05, rim: 0.12 })

	// ------------------------------------------------------------------------------------------- face
	/**
	 * A face painter for the front faces of a head (base coordinates). o:
	 *   skin, shade      skin colour; shade(p) -> factor for the skin only
	 *   eye              {x, y, w, h, iris, irisR, pupil, look, lookY, lid, white, style: open|closed|narrow|round, glint}
	 *   eyes             [left, right] overrides merged into eye per side (index 0 = the mob's right, x < 0)
	 *   mouth(p)         colour or null
	 *   extra(p, c)      last word: freckles, blush, stubble ... returns colour
	 */
	L.face = function (o) {
		const base = o.skin
		return (p) => {
			let c = base
			if (o.shade) c = kit.scale(c, o.shade(p))
			if (p.face == 'front' && o.eye) {
				for (const [k, s] of [[0, -1], [1, 1]]) {
					const e = Object.assign({ x: 1.2, y: 26.9, w: 0.75, h: 0.45, iris: '#3b5a2e', irisR: 0.36, pupil: '#120c0a', look: 0, lookY: -0.03, lid: '#2a1a14', white: '#f3eee4', style: 'open', glint: true }, o.eye, o.eyes ? o.eyes[k] : {})
					const dx = p.x - s * e.x, dy = p.y - e.y
					if (e.ring && Math.abs(dx) < e.w + 0.1 && dy < -e.h * 0.4 && dy > -e.h - e.ring) c = kit.mix(c, '#5a3f46', 0.35)
					if (e.style == 'closed') {
						const curve = e.h * 0.9 * (1 - (dx / e.w) ** 2)
						if (Math.abs(dx) < e.w && Math.abs(dy - curve + e.h * 0.3) < 0.14) return e.lid
						continue
					}
					const r = (dx / e.w) ** 2 + (dy / e.h) ** 2
					if (r < 1) {
						if (dy > e.h * (e.style == 'narrow' ? 0.25 : 0.55)) return e.lid
						const ix = dx - e.look, iy = dy - e.lookY
						const ir = Math.hypot(ix, iy * 0.9)
						if (e.glint && ix > -e.irisR * 0.85 && ix < -e.irisR * 0.2 && iy > e.irisR * 0.1 && iy < e.irisR * 0.75) return { c: '#ffffff', glow: false }
						if (ir < e.irisR * 0.45) return e.pupil
						if (ir < e.irisR) return e.iris
						return e.white
					}
					if (r < 1.5 && dy > e.h * 0.3 && Math.abs(dx) < e.w * 1.15) return kit.mix(c, e.lid, 0.6)
				}
			}
			if (p.face == 'front' && o.mouth) { const m = o.mouth(p); if (m) return m }
			if (o.extra) c = o.extra(p, c)
			return c
		}
	}

	// ------------------------------------------------------------------------------------------- person
	/**
	 * Build the base person and its bones (root, body, head, right_arm, left_arm, right_leg, left_leg).
	 * spec:
	 *   k, kx, kz, hs      scales (hs: head size about the neck)
	 *   skin               skin colour
	 *   face               options for L.face (minus skin)
	 *   torso              paint for pelvis / waist / chest;  torsoShape: {chest, waist, depth} widths
	 *   upper, fore        paints for upper arm and forearm (default: torso / skin)
	 *   hand               paint for hands (default skin);  mitt: true for a plush paw
	 *   thigh, shin        paints for legs;  foot: 'shoe' | 'bare' | 'sandal' | 'boot' | 'none';  footPaint
	 *   headShape          {w, d, top, chin, round} tweak the head (base 6.2 wide, 6.3 deep)
	 *   brow               paint for the brow ridge (hair colour) or null for none; browRot [right, left] degrees
	 *   nose               false for none;  ears: false for none
	 */
	L.person = function (spec) {
		const k = spec.k || 1, kx = spec.kx || 1, kz = spec.kz || 1, hs = spec.hs || 1
		const B = L.space([k * kx, k, k * kz])
		const NECK = [0, 22.08, 0]
		const H = L.space([k * hs * (spec.hx || 1), k * hs, k * hs], NECK, B.f(NECK))
		const skinTone = spec.skin || '#e8c4a0'
		const skin = L.skin(skinTone)
		const torso = spec.torso || L.fabric('#555555')
		const P = { B, H, k, spec, skin }
		P.root = kit.bone('root', [0, 0, 0])
		P.body = B.bone('body', [0, 11.04, 0], P.root)
		P.head = H.bone('head', NECK, P.body)
		const ts = Object.assign({ chest: 7.8, waist: 6.6, hip: 6.8, depth: 4.4 }, spec.torsoShape)

		// legs
		kit.sides((s, side) => {
			const leg = B.bone(`${side}_leg`, [s * 1.84, 11.04, 0], P.root)
			P[`${side}_leg`] = leg
			if (spec.noLegs) return
			B.taper(leg, 'thigh', spec.thigh || torso, { a: [s * 1.9, 11.7, 0], b: [s * 1.85, 6.0, -0.1], ra: [3.4, 3.6], rb: [2.8, 3.0], steps: 3, bevel: 0.6, curve: 0.2 })
			B.taper(leg, 'shin', spec.shin || spec.thigh || torso, { a: [s * 1.85, 6.3, -0.1], b: [s * 1.85, 1.2, 0.2], ra: [2.8, 3.0], rb: [2.1, 2.3], steps: 3, bevel: 0.5, curve: 0.3 })
			L.foot(B, leg, s, spec.foot || 'shoe', spec.footPaint, skin)
		})

		// torso
		if (!spec.noTorso) {
			B.round(P.body, 'pelvis', [-ts.hip / 2, 10.3, -ts.depth / 2 + 0.1], [ts.hip / 2, 13.3, ts.depth / 2 - 0.1], torso, { bevel: 0.8 })
			B.taper(P.body, 'waist', torso, { a: [0, 13.1, 0], b: [0, 17.2, 0], ra: [ts.waist, ts.depth - 0.4], rb: [ts.chest - 0.6, ts.depth], steps: 2, bevel: 0.8 })
			B.round(P.body, 'chest', [-ts.chest / 2, 17.0, -ts.depth / 2 - 0.1], [ts.chest / 2, 21.6, ts.depth / 2], torso, { bevel: [1.0, 0.9, 0.8] })
			B.round(P.body, 'neck', [-1.15, 21.2, -1.1], [1.15, 23.4, 1.1], spec.neckPaint || skin, { bevel: 0.35, axes: 'xz' })
		}

		// arms
		kit.sides((s, side) => {
			const arm = B.bone(`${side}_arm`, [s * 4.6, 20.24, 0], P.body)
			P[`${side}_arm`] = arm
			if (spec.noArms) return
			const up = spec[side + 'Upper'] || spec.upper || torso, fore = spec[side + 'Fore'] || spec.fore || skin
			B.ball(arm, 'deltoid', [s * 4.5, 20.3, 0], [1.55, 1.35, 1.6], up, { slices: 3, flat: 0.4 })
			B.taper(arm, 'upper', up, { a: [s * 4.65, 20.5, 0], b: [s * 4.85, 15.5, 0.1], ra: [2.6, 2.7], rb: [2.2, 2.35], steps: 2, bevel: 0.5, curve: 0.2 })
			B.taper(arm, 'fore', fore, { a: [s * 4.85, 15.75, 0.1], b: [s * 5.0, 11.2, -0.1], ra: [2.3, 2.4], rb: [1.75, 1.95], steps: 3, bevel: 0.45, curve: 0.2 })
			if (!spec.noHands) L.hand(B, arm, s, spec.hand || skin, spec.mitt)
		})

		// head
		if (!spec.noHead) L.head(P, spec)
		return P
	}

	/** Foot at the bottom of a leg (base coordinates, ankle at x = s * 1.85). */
	L.foot = function (B, leg, s, type, paint, skin) {
		const x = s * 1.85
		if (type == 'none') return
		if (type == 'shoe' || type == 'boot') {
			const p = paint || kit.surface('#5a3a24', { noise: 0.03, rim: 0.12 })
			B.round(leg, 'shoe', [x - 1.25, 0.3, -3.3], [x + 1.25, 1.8, 1.5], p, { bevel: [0.45, 0.5, 0.6] })
			B.box(leg, 'sole', [x - 1.3, 0, -3.4], [x + 1.3, 0.35, 1.6], L.flat('#2a1d14'))
			if (type == 'boot') B.round(leg, 'boot_top', [x - 1.25, 1.6, -1.3], [x + 1.25, 4.2, 1.35], p, { bevel: 0.35, axes: 'xz' })
		} else if (type == 'bare' || type == 'sandal') {
			B.round(leg, 'foot', [x - 1.05, type == 'sandal' ? 0.35 : 0, -2.7], [x + 1.05, 1.35, 1.2], skin, { bevel: [0.35, 0.4, 0.45] })
			for (let t = 0; t < 4; t++) {
				const tx = x - s * 0.75 + s * t * 0.5, len = [0.75, 0.6, 0.5, 0.4][t]
				B.round(leg, `toe_${t}`, [tx - 0.22, type == 'sandal' ? 0.35 : 0, -2.7 - len], [tx + 0.22, (type == 'sandal' ? 0.35 : 0) + 0.6 - t * 0.04, -2.5], skin, { bevel: 0.12 })
			}
			if (type == 'sandal') {
				const straw = paint || L.straw('#c8a862', { along: 'z' })
				B.box(leg, 'sandal', [x - 1.2, 0, -3.65], [x + 1.2, 0.35, 1.4], straw)
				B.box(leg, 'strap_toe', [x - 0.1, 0.3, -2.75], [x + 0.1, 1.4, -2.45], L.flat('#7a3a28'), { rot: [0, 0, 0] })
				B.box(leg, 'strap_a', [x - 1.12, 0.3, -1.9], [x + 1.12, 1.15, -1.65], L.flat('#7a3a28'))
				B.box(leg, 'strap_b', [x - 1.12, 0.3, 0.6], [x + 1.12, 1.55, 0.85], L.flat('#7a3a28'))
			}
		}
	}

	/** Hand at the end of an arm: palm, finger block with painted gaps, a thumb toward the front. */
	L.hand = function (B, arm, s, paint, mitt) {
		const x = s * 5.0
		if (mitt) {
			B.ball(arm, 'paw', [x, 10.0, -0.05], [1.1, 1.35, 1.15], paint, { slices: 3, flat: 0.45 })
			B.arc(arm, 'thumb', paint, { at: [x - s * 0.25, 10.6, -0.8], plane: 'yz', angle: 150, bend: 20, count: 2, len: 0.75, size: [0.7, 0.7], size_end: [0.55, 0.55] })
			return
		}
		B.round(arm, 'palm', [x - 0.6, 9.7, -0.95], [x + 0.6, 11.5, 0.95], paint, { bevel: 0.28 })
		const fp = kit.surface((p) => {
			const gap = (p.face == 'left' || p.face == 'right' || p.face == 'down') && [-0.45, 0.02, 0.48].some(z => Math.abs(p.z - z) < 0.12)
			return gap ? '#b08566' : null
		}, { noise: 0, rim: 0 })
		const handPaint = (p) => fp(p) || paint(p)
		B.round(arm, 'fingers', [x - 0.5, 8.5, -0.9], [x + 0.5, 9.9, 0.88], handPaint, { bevel: 0.22, rot: [0, 0, s * 6], pivot: [x, 9.9, 0] })
		B.arc(arm, 'thumb', paint, { at: [x - s * 0.2, 10.9, -0.85], plane: 'yz', angle: 158, bend: 14, count: 2, len: 0.8, size: [0.5, 0.52], size_end: [0.42, 0.42] })
	}

	/** Head: cranium, jaw, cheeks, nose, brow, ears; the face painted at 4 pixels per unit. */
	L.head = function (P, spec) {
		const H = P.H, head = P.head
		const hsp = Object.assign({ w: 6.0, d: 6.2, top: 29.2, chin: 22.5, z: 0.05 }, spec.headShape)
		const eyeY = (spec.face && spec.face.eye && spec.face.eye.y) || 26.7
		const tone = spec.skin || '#e8c4a0'
		const facePaint = L.face(Object.assign({ skin: tone }, spec.face))
		const skinFace = kit.surface(facePaint, { noise: 0.015, rim: 0.05, light: { front: 1.02 } })
		const W = hsp.w / 2, D = hsp.d / 2, zc = hsp.z
		P.headBox = { W, D, top: hsp.top, front: zc - D, back: zc + D }
		const hb = hsp.bevel || 0.9
		H.round(head, 'cranium', [-W, 23.5, zc - D], [W, hsp.top, zc + D], skinFace, { bevel: [hb * 0.95, hb * 1.05, hb * 0.95], px: 4 })
		H.round(head, 'jaw', [-W + 0.55, hsp.chin, zc - D + 0.3], [W - 0.55, 25.0, zc + D - 1.6], skinFace, { bevel: [0.75, 0.5, 0.6], px: 4 })
		if (spec.cheeks !== false) kit.sides((s) => H.round(head, `cheek_${s}`, [s * (W - 0.85), 24.3, zc - D + 0.15], [s * (W - 0.3), 26.0, zc - D + 1.2], skinFace, { bevel: 0.25, px: 4 }))
		if (spec.nose !== false) {
			H.box(head, 'nose_bridge', [-0.32, 25.5, zc - D - 0.4], [0.32, 27.0, zc - D + 0.1], skinFace, { px: 4, hide: ['back'] })
			H.round(head, 'nose_tip', [-0.55, 25.15, zc - D - 0.55], [0.55, 25.85, zc - D + 0.1], skinFace, { px: 4, bevel: 0.15, hide: ['back'] })
		}
		if (spec.brow !== null) {
			const bp = spec.brow || kit.surface('#3a2618', { noise: 0.03, rim: 0 })
			const rot = spec.browRot || [0, 0]
			const by = eyeY + 0.62
			kit.sides((s, side) => H.box(head, `brow_${side}`, [s * 0.3, by, zc - D - 0.3], [s * 2.15, by + 0.45, zc - D + 0.15], bp,
				{ px: 4, hide: ['back'], rot: [0, 0, (side == 'right' ? rot[0] : rot[1]) * s], pivot: [s * 1.25, by + 0.2, zc - D] }))
		}
		if (spec.ears !== false) kit.sides((s) => H.round(head, `ear_${s}`, [s * (W - 0.1), 25.2, zc - 0.1], [s * (W + 0.35), 26.9, zc + 1.0], L.skin(kit.scale(tone, 0.93)), { bevel: 0.12, px: 4 }))
	}

	// ------------------------------------------------------------------------------------------- dressing
	/** Many small hair locks; each is {at, plane, angle, bend, count, len, size}; seeded jitter on angle. */
	L.locks = function (S, bone, name, paint, list, seed = 1) {
		list.forEach((o, i) => {
			const j = (kit.rand(i, 3, 7, seed) - 0.5) * (o.jitter ?? 10)
			S.arc(bone, `${name}_${i}`, paint, { overlap: 0.35, ...o, angle: o.angle + j })
		})
	}
	/** A tattered hem: a row of short strips with random lengths hanging from y along a line from p0 to p1. */
	L.fringe = function (S, bone, name, paint, p0, p1, n, o = {}) {
		const lens = o.len || [0.6, 1.6], thick = o.thick || 0.3
		for (let i = 0; i < n; i++) {
			const t = (i + 0.5) / n
			const c = p0.map((v, k) => v + (p1[k] - v) * t)
			const len = lens[0] + (lens[1] - lens[0]) * kit.rand(i, 11, 5, o.seed || 2)
			const w = Math.hypot(p1[0] - p0[0], p1[2] - p0[2]) / n * 0.92
			const alongX = Math.abs(p1[0] - p0[0]) > Math.abs(p1[2] - p0[2])
			const hx = alongX ? w / 2 : thick / 2, hz = alongX ? thick / 2 : w / 2
			S.box(bone, `${name}_${i}`, [c[0] - hx, c[1] - len, c[2] - hz], [c[0] + hx, c[1] + 0.2, c[2] + hz], paint, { rot: o.rot, pivot: o.rot ? c : undefined })
		}
	}
	return L
}
