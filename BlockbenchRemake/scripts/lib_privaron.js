// Shared person builder for the Privaron Espada remakes (Dordoni, Cirucci, Gantenbainne and their releases).
//
//   const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
//   const L = require(path.resolve('BlockbenchRemake/scripts/lib_privaron.js'))(kit)
//   const me = L.person({ ...spec })
//
// L.person builds a human figure on the bones the mod's current Privaron models use (root, body, head,
// right_arm / left_arm, right_leg / left_leg) with the pivots it is given, so the current animations fit:
// tapered rounded limbs, a torso with a waist and chest, the white Arrancar uniform with black trim (or a dress,
// suit or bare chest, by spec), hands with a thumb, and a head with a real face (brow ridge, nose, jaw, ears,
// eyes as small raised boxes with a glowing iris, mouth and markings painted). Each character's script then adds
// hair, its mask fragment, weapon and released-form shapes on the bones it gets back.
module.exports = function (kit) {
	const L = {}
	const C = L.C = {
		white: '#ebe9e2', black: '#18171c', bone: '#efe9da', shoe: '#221f26', inside: '#4a4846', steel: '#b8c2cc',
	}

	// ------------------------------------------------------------------------------------------- materials
	/** White (or any) cloth with soft vertical folds. o.trim(p) -> true (black) or a colour for trim pixels. */
	L.cloth = function (base, o = {}) {
		return kit.surface((p) => {
			const t = o.trim ? o.trim(p) : null
			if (t) return t === true ? C.black : t
			if (o.inside && p.face == 'down') return C.inside
			const n = kit.noise(p.x * 1.4 + p.z * 1.1, p.y * 0.22, 0, o.fold || 1.6, o.seed || 3)
			if (n > 0.68) return kit.scale(base, 0.9)
			if (n > 0.6) return kit.scale(base, 0.95)
			if (n < 0.26) return kit.scale(base, 1.03)
			return base
		}, { noise: 0.02, rim: o.rim ?? 0.08, shade: o.shade, light: o.light })
	}
	L.skin = (c, extra) => kit.surface((p) => (extra && extra(p)) || c, { noise: 0.018, rim: 0.06 })
	L.flat = (c, noise = 0.03, rim = 0.08) => kit.surface(c, { noise, rim })
	/** Bone (mask) with faint mottling. */
	L.bone = kit.surface((p) => kit.mix(C.bone, '#d9d1bd', kit.noise(p.x, p.y, p.z, 2.2, 21) * 0.6), { noise: 0.025, rim: 0.1 })
	/** Hair with strands. across: the axis the strands are laid across ('x' for hair combed front to back). */
	L.hair = function (c, o = {}) {
		const hi = kit.scale(c, o.shine || 1.45), lo = kit.scale(c, 0.7)
		const tone = (p) => {
			const q = o.across == 'y' ? p.y : o.across == 'z' ? p.z : p.x
			const n = kit.noise(q * 3.2, (p.y + p.z) * 0.3, 0, 1, o.seed || 9)
			return n > 0.68 ? hi : n < 0.3 ? lo : c
		}
		const paint = kit.surface(tone, { noise: 0.04, rim: 0.1 })
		paint.tone = tone
		return paint
	}

	/** Tightly curled hair: small dark hollows and light tufts scattered in 3D. */
	L.curly = function (c) {
		const tone = (p) => {
			const n = kit.noise(p.x * 2.1, p.y * 2.1, p.z * 2.1, 1, 17), m = kit.noise(p.x, p.y, p.z, 2.5, 5)
			if (n < 0.3) return kit.scale(c, 0.68)
			if (n > 0.7) return kit.scale(c, 1.2)
			return m > 0.6 ? kit.scale(c, 1.07) : m < 0.35 ? kit.scale(c, 0.9) : c
		}
		const paint = kit.surface(tone, { noise: 0.05, rim: 0.12 })
		paint.tone = tone
		return paint
	}

	// ------------------------------------------------------------------------------------------- person
	/**
	 * spec:
	 *   hip, neck            y of the body and head pivots
	 *   sh: [x, y]           shoulder pivot (arms), legx: leg pivot x
	 *   waist, chest: [half width, half depth]; hipw: half width of the pelvis
	 *   u                    head scale (1 = a 6.2 unit tall head)
	 *   skin, iris, brow, lips   colours
	 *   torso(p)             colour of the torso at p (default: crossover jacket); torsoTrim(p) extra
	 *   collar               'flare' | 'stand' | 'frill' | 'lapel' | 'none'
	 *   sleeves              'long' | 'short' | 'puff' | 'fitted'
	 *   legs                 'hakama' | 'stockings' | 'suit'
	 *   flaps                {back: bone name, top, bottom, flare, hem}   (jacket skirt / dress skirt bones)
	 *   hairCap(p, F)        true where the cranium is hair; hairTone(p) its colour
	 *   face(fx, fy, p)      paint on the face front (fx, fy in head units from the chin centre) or null
	 *   eye                  {lid: rows of lid 0..1, lash: colour, shape}
	 * Returns the bones and the head frame F: {head, u, y0 (chin), fz (face front z), Y(f), top}.
	 */
	L.person = function (P) {
		const H = P.hip, N = P.neck, [Sx, Sy] = P.sh, Lx = P.legx
		const [ww, wd] = P.waist, [cw, cd] = P.chest
		const hipw = P.hipw || ww + 0.4
		const root = kit.bone('root', [0, 0, 0])
		const body = kit.bone('body', [0, H, 0], root)
		const skin = L.skin(P.skin)
		const me = { root, body, skin, H, N, Sx, Sy, Lx, ww, wd, cw, cd, hipw }

		// ------------------------------------------------------------------- legs
		me.legs = {}
		kit.sides((s, side) => {
			const leg = kit.bone(`${side}_leg`, [s * Lx, H, 0], root)
			me.legs[side] = leg
			const lx = s * (Lx + (P.legSpread ?? 0.3))
			if ((P.legs || 'hakama') == 'hakama') {
				const lw = P.legw || 3.4
				const hak = L.cloth(C.white, { seed: 5 + s, inside: true, trim: (p) => {
					if (p.y < 1.75 && p.face != 'up') return kit.scale(C.white, 0.82)
					const q = p.face == 'front' || p.face == 'back' ? p.x : p.face == 'left' || p.face == 'right' ? p.z : null
					if (q !== null && ((q * 1.25 + 40) % 1.0) < 0.2) return kit.scale(C.white, 0.84)
					return null
				} })
				kit.taper(leg, 'hakama', hak, { a: [s * (Lx + 0.1), H + 0.6, 0], b: [lx + s * 0.2, 1.3, -0.1], ra: [lw, lw * 1.0], rb: [lw * 1.3, lw * 1.22], steps: 3, bevel: 0.6, curve: 0.2 })
				kit.round(leg, 'shoe', [lx - 1.25, 0, -3.1], [lx + 1.25, 1.5, 1.5], L.flat(C.shoe, 0.03, 0.14), { bevel: [0.45, 0.5, 0.7] })
				kit.box(leg, 'sole', [lx - 1.3, 0, -3.0], [lx + 1.3, 0.35, 1.45], L.flat('#0e0d10', 0.02, 0), { hide: ['down'] })
			} else if (P.legs == 'suit') {
				const lw = P.legw || 3.0
				const suit = L.cloth(C.white, { seed: 5 + s, inside: true })
				kit.taper(leg, 'thigh', suit, { a: [s * (Lx + 0.1), H + 0.6, 0], b: [lx, 6, 0], ra: [lw, lw], rb: [lw * 0.85, lw * 0.9], steps: 2, bevel: 0.6, curve: 0.3 })
				if (!P.bootsCover) kit.taper(leg, 'shin', suit, { a: [lx, 6.4, 0], b: [lx, 1.3, 0.1], ra: [lw * 0.85, lw * 0.9], rb: [lw * 0.72, lw * 0.76], steps: 2, bevel: 0.5, curve: 0.3 })
			} else {
				// bare thighs, garter straps, bunched leg warmers round the knee, knee-high heeled boots
				const lw = P.legw || 2.3, K = H * 0.5
				kit.taper(leg, 'thigh', skin, { a: [s * (Lx + 0.05), H + 0.4, 0], b: [lx, K + 0.6, 0], ra: [lw, lw * 1.05], rb: [lw * 0.72, lw * 0.76], steps: 2, bevel: 0.45, curve: 0.25 })
				const strap = L.flat('#16131a', 0.03, 0)
				kit.box(leg, 'garter', [lx - 0.2, K + 1.6, -lw * 0.5 - 0.06], [lx + 0.2, H - 0.2, -lw * 0.5 + 0.5], strap, { rot: [-4, 0, 0], pivot: [lx, H, -lw * 0.45] })
				kit.box(leg, 'garter_side', [lx + s * lw * 0.42, K + 1.6, -0.2], [lx + s * (lw * 0.5 + 0.08), H - 0.2, 0.2], strap, { rot: [0, 0, s * 3], pivot: [lx + s * lw * 0.45, H, 0] })
				const warm = kit.surface((p) => {
					const rib = p.face == 'up' || p.face == 'down' ? false : ((p.face == 'left' || p.face == 'right' ? p.z : p.x) * 2 + 20) % 1 < 0.45
					const band = ((p.y * 1.6) % 1 + 1) % 1 < 0.25
					return band ? '#2d2436' : rib ? '#463a52' : '#3a3044'
				}, { noise: 0.04, rim: 0.15 })
				kit.taper(leg, 'warmer', warm, { a: [lx, K + 1.9, -0.05], b: [lx, K - 1.7, 0.05], ra: [lw * 0.86, lw * 0.9], rb: [lw * 0.95, lw * 0.98], steps: 2, bevel: 0.35, curve: 0.25 })
				const boot = kit.surface((p) => kit.mix('#1a1720', '#302a38', kit.noise(p.x, p.y, p.z, 1.2, 8) * 0.6), { noise: 0.03, rim: 0.18 })
				kit.taper(leg, 'boot', boot, { a: [lx, K - 1.5, 0.05], b: [lx, 1.0, 0.25], ra: [lw * 0.7, lw * 0.76], rb: [lw * 0.58, lw * 0.64], steps: 2, bevel: 0.3, curve: 0.2 })
				kit.round(leg, 'foot', [lx - 0.65, 0.3, -2.4], [lx + 0.65, 1.5, 0.7], boot, { bevel: [0.25, 0.3, 0.4] })
				kit.box(leg, 'toe', [lx - 0.45, 0.25, -2.75], [lx + 0.45, 0.95, -2.1], boot)
				kit.box(leg, 'heel', [lx - 0.35, 0, 0.0], [lx + 0.35, 1.1, 0.65], L.flat('#0b0a0d', 0, 0))
			}
		})

		// ------------------------------------------------------------------- torso
		const grad = (p) => 0.9 + 0.1 * Math.max(0, Math.min(1, (p.y - H) / (Sy - H)))
		const jacket = P.torso ? kit.surface(P.torso, { noise: 0.02, rim: 0.08, shade: grad }) : L.cloth(C.white, {
			seed: 11, shade: grad, trim: (p) => {
				if (P.torsoTrim) return P.torsoTrim(p)
				if (p.face != 'front' || p.z > 0) return null
				const t = Math.max(0, Math.min(1, (Sy + 1 - p.y) / (Sy + 1 - H - 2)))
				const edge = 0.5 - 2.3 * t
				return Math.abs(p.x - edge) < 0.32 ? true : null
			},
		})
		me.jacket = jacket
		if (P.legs != 'stockings') kit.round(body, 'pelvis', [-hipw, H - 1.0, -wd * 0.95], [hipw, H + 2.0, wd * 0.95], L.cloth(C.white, { seed: 2 }), { bevel: 0.7, hide: ['down'] })
		kit.taper(body, 'belly', jacket, { a: [0, H + 1.5, 0], b: [0, Sy - 1.0, 0.05], ra: [2 * ww, 2 * wd], rb: [2 * cw, 2 * cd], steps: 3, bevel: 0.8, curve: P.belly ?? 0.25 })
		kit.round(body, 'chest', [-cw - 0.1, Sy - 1.4, -cd - 0.05], [cw + 0.1, Sy + 0.7, cd + 0.05], jacket, { bevel: [0.9, 0.6, 0.7] })
		kit.round(body, 'yoke', [-(Sx + 0.1), Sy - 0.6, -cd * 0.85], [Sx + 0.1, Sy + 1.0, cd * 0.9], jacket, { bevel: [1.1, 0.6, 0.7] })
		kit.taper(body, 'traps', jacket, { a: [0, Sy + 0.6, 0.25], b: [0, N + 0.35, 0.3], ra: [2 * cw * 0.72, 2 * cd * 0.78], rb: [3.0 * (P.u || 1), 2.8 * (P.u || 1)], steps: 2, bevel: 0.5 })
		if (P.sash !== false) {
			const sash = L.flat(P.sashColor || C.black, 0.05, 0.12)
			kit.round(body, 'sash', [-(ww + 0.55), H + 1.1, -(wd + 0.5)], [ww + 0.55, H + 2.6, wd + 0.5], sash, { bevel: 0.4, axes: 'xz' })
			kit.box(body, 'sash_knot', [ww - 0.6, H + 0.9, -(wd + 0.8)], [ww + 0.6, H + 2.4, -(wd + 0.45)], sash)
			kit.box(body, 'sash_end', [ww - 0.2, H - 1.6, -(wd + 0.72)], [ww + 0.45, H + 1.0, -(wd + 0.52)], sash, { rot: [0, 0, 8], pivot: [ww, H + 1.0, 0] })
		}

		// ------------------------------------------------------------------- collar
		const col = L.cloth(C.white, { seed: 17, trim: (p) => p.face == 'back' && p.z > 0 ? null : null })
		const colEdge = L.cloth(C.white, { seed: 17, trim: (p) => (p.face == 'front' || p.face == 'back' || p.face == 'left' || p.face == 'right') && p.j <= 0 ? true : null })
		if (P.collar == 'flare') {
			// tall collar standing open behind the head, flared outward
			// plates in a horseshoe round the back of the neck, each leaning outward; black lining inside
			const top = P.collarTop || 5.0, R = P.collarR || 2.9, cz0 = 0.5
			const plate = L.cloth(C.white, { seed: 17, trim: (p) => (p.face != 'up' && p.face != 'down' && p.j <= 0) ? true : (p.face == 'front' ? C.black : null) })
			const n = 9
			for (let k = 0; k < n; k++) {
				const a = -112 + 224 * k / (n - 1)   // 0 = straight behind
				const rad = a * Math.PI / 180
				const cx = Math.sin(rad) * R, cz = cz0 + Math.cos(rad) * R
				const h = top - Math.abs(a) / 112 * 1.6
				const w = 2 * Math.PI * R * (224 / 360) / (n - 1) + 0.25
				kit.box(body, `collar_${k}`, [cx - w / 2, Sy + 0.3, cz - 0.22], [cx + w / 2, Sy + h, cz + 0.22], plate, { rot: [-26, a, 0], pivot: [cx, Sy + 0.3, cz] })
			}
		} else if (P.collar == 'stand') {
			kit.round(body, 'collar', [-2.1, N - 0.4, -1.7], [2.1, N + 1.3, 1.9], colEdge, { bevel: 0.6, axes: 'xz' })
		} else if (P.collar == 'frill') {
			// a ring of standing frills round the throat
			const frill = kit.surface((p) => (p.face != 'up' && p.face != 'down' && p.j == 0 && (p.i % 2 == 0)) ? null : (p.j >= p.h - 1 ? C.black : '#f4f2ee'), { noise: 0.02, rim: 0.05 })
			const n = 10, R = 1.75 * (P.u || 1)
			for (let k = 0; k < n; k++) {
				const a = (k / n) * 360
				const rad = a * Math.PI / 180
				const cx = Math.sin(rad) * R, cz = -Math.cos(rad) * R + 0.3
				kit.box(body, `frill_${k}`, [cx - 0.65, N - 0.6, cz - 0.15], [cx + 0.65, N + 1.6, cz + 0.15], frill, { rot: [0, -a, 0], pivot: [cx, N, cz] })
			}
		} else if (P.collar == 'lapel') {
			// an open jacket: turned-back lapels with black edges down the chest
			const lap = L.cloth(C.white, { seed: 19, trim: (p) => p.face == 'front' && Math.abs(Math.abs(p.x) - (P.openW || 1.6) - 0.15) < 0.32 ? true : null })
			kit.sides((s) => {
				kit.box(body, 'lapel', [s * (P.openW || 1.6), H + 2.5, -cd - 0.35], [s * ((P.openW || 1.6) + 1.5), Sy + 0.4, -cd + 0.2], lap, { rot: [0, 0, s * 6], pivot: [s * (P.openW || 1.6), Sy, -cd] })
				kit.box(body, 'lapel_top', [s * (P.openW || 1.6 - 0.2), Sy + 0.2, -cd - 0.1], [s * 2.9, Sy + 1.4, cd * 0.6], col, { rot: [0, 0, s * -10], pivot: [s * 2.0, Sy + 0.8, 0] })
			})
		}

		// ------------------------------------------------------------------- skirts and flaps
		if (P.flaps) {
			const F = P.flaps, top = F.top, bot = F.bottom, fl = F.flare || 6
			const hemPaint = F.paint || L.cloth(C.white, { seed: 23, inside: true, trim: (p) => p.y < bot + (F.hem || 0.55) && p.face != 'up' ? true : (p.face == 'front' && Math.abs(p.x) < 0.45 && p.z < 0 ? true : null) })
			const fz = -(wd + (F.gap || 0.6))
			kit.sides((s, side) => {
				const flap = kit.bone(`skirt_front_${side}`, [s * (F.px || 2.8), top, fz], body)
				const w = F.width || hipw + 0.6
				kit.box(flap, 'flap_top', [s * 0.15, (top + bot) / 2, fz - 0.25], [s * w, top, fz + 0.25], hemPaint, { rot: [-fl * 0.5, 0, 0], pivot: [0, top, fz] })
				kit.box(flap, 'flap_low', [s * 0.15, bot, fz - 0.25 - 0.02], [s * (w + 0.35), (top + bot) / 2 + 0.2, fz + 0.25 + 0.02], hemPaint, { rot: [-fl, 0, 0], pivot: [0, top, fz] })
				me[`flap_${side}`] = flap
			})
			const back = kit.bone(F.back, [0, top, -fz], body)
			me.flap_back = back
			const w = F.width || hipw + 0.6
			kit.box(back, 'flap_top', [-w, (top + bot) / 2, -fz - 0.25], [w, top, -fz + 0.25], hemPaint, { rot: [fl * 0.5, 0, 0], pivot: [0, top, -fz] })
			kit.box(back, 'flap_low', [-(w + 0.35), bot, -fz - 0.27], [w + 0.35, (top + bot) / 2 + 0.2, -fz + 0.27], hemPaint, { rot: [fl, 0, 0], pivot: [0, top, -fz] })
			if (F.sides) kit.sides((s) => {
				kit.box(back, 'flap_side', [s * (w - 0.1), bot + 0.4, fz + 0.5], [s * (w + 0.35), top, -fz - 0.5], hemPaint, { rot: [0, 0, s * -fl], pivot: [s * w, top, 0] })
			})
		}

		// ------------------------------------------------------------------- arms
		me.arms = {}
		const W = P.wrist ?? H + 1.5
		me.W = W
		kit.sides((s, side) => {
			const arm = kit.bone(`${side}_arm`, [s * Sx, Sy, 0], body)
			me.arms[side] = arm
			const ax = s * (Sx + 0.45), hx = s * (Sx + 0.95)
			const sl = P.sleeves || 'long'
			const cuffTrim = (y) => (p) => p.y < y && p.face != 'up' && p.face != 'down' ? true : null
			if (sl == 'long') {
				kit.ball(arm, 'cap', [ax, Sy + 0.1, 0], [1.5, 1.4, 1.55], jacket, { slices: 3, flat: 0.4 })
				const sleeve = L.cloth(C.white, { seed: 31 + s, inside: true, trim: cuffTrim(W + 1.4) })
				kit.taper(arm, 'sleeve', sleeve, { a: [ax, Sy + 0.2, 0], b: [s * (Sx + 0.9), W + 0.8, -0.1], ra: [2.5, 2.6], rb: [3.3, 3.2], steps: 3, bevel: 0.5, curve: 0.2 })
			} else if (sl == 'short' || sl == 'bare') {
				if (sl == 'short') {
					kit.ball(arm, 'cap', [ax, Sy + 0.1, 0], [1.65, 1.45, 1.7], jacket, { slices: 3, flat: 0.4 })
					const sleeve = L.cloth(C.white, { seed: 31 + s, inside: true, trim: cuffTrim(Sy - 4.0) })
					const ak = P.armk || 1
					kit.taper(arm, 'sleeve', sleeve, { a: [ax, Sy + 0.2, 0], b: [s * (Sx + 0.65), Sy - 4.6, 0], ra: [2.9 * ak, 3.0 * ak], rb: [3.3 * ak, 3.3 * ak], steps: 2, bevel: 0.5 })
				} else if (P.deltoid !== false) {
					kit.ball(arm, 'deltoid', [ax, Sy + 0.05, 0], [1.85, 1.6, 1.85], skin, { slices: 3, flat: 0.35 })
				}
				const ak = P.armk || 1
				kit.taper(arm, 'biceps', skin, { a: [ax, sl == 'short' ? Sy - 3.0 : Sy - 0.5, 0], b: [s * (Sx + 0.65), Sy - 4.9, 0.05], ra: [2.6 * ak, 2.7 * ak], rb: [2.3 * ak, 2.4 * ak], steps: 2, bevel: 0.5, curve: 0.35 })
				if (P.forearm !== false) kit.taper(arm, 'forearm', skin, { a: [s * (Sx + 0.65), Sy - 4.6, 0.05], b: [hx, W + 0.2, -0.1], ra: [2.5 * ak, 2.6 * ak], rb: [1.9 * ak, 2.0 * ak], steps: 3, bevel: 0.45, curve: 0.35 })
				const wb = 0.95 * ak + 0.25
				if (P.wristband !== false) kit.round(arm, 'wristband', [hx - wb, W - 0.1, -wb - 0.1], [hx + wb, W + 1.3, wb - 0.1], L.flat(C.black, 0.05, 0.14), { bevel: 0.3, axes: 'xz' })
			} else if (sl == 'puff') {
				kit.ball(arm, 'puff', [ax + s * 0.2, Sy - 0.3, 0], [2.0, 2.2, 2.05], L.cloth('#f2f0eb', { seed: 41, fold: 0.9 }), { slices: 4, flat: 0.2 })
				const sleeve = L.cloth(C.white, { seed: 31 + s, inside: true, trim: cuffTrim(W + 1.1) })
				kit.taper(arm, 'sleeve', sleeve, { a: [s * (Sx + 0.5), Sy - 2.0, 0], b: [hx, W + 0.5, -0.1], ra: [2.0, 2.1], rb: [2.5, 2.5], steps: 3, bevel: 0.4, curve: 0.15 })
			} else if (sl == 'puffglove') {
				// a big puffed sleeve that stops at the shoulder, bare upper arm, a long fingerless black glove
				kit.ball(arm, 'puff', [ax + s * 0.25, Sy - 0.2, 0], [2.1, 2.0, 2.1], L.cloth('#f3f1ec', { seed: 41, fold: 0.8, trim: (p) => p.y < Sy - 1.85 && p.face != 'up' ? '#18151c' : null }), { slices: 4, flat: 0.2 })
				kit.taper(arm, 'upper', skin, { a: [s * (Sx + 0.55), Sy - 1.5, 0], b: [s * (Sx + 0.7), Sy - 3.6, 0], ra: [1.7, 1.8], rb: [1.6, 1.7], steps: 1, bevel: 0.35 })
				const glove = kit.surface((p) => p.y > Sy - 3.7 ? '#2c2632' : kit.mix('#15121a', '#241f2a', kit.noise(p.x, p.y, p.z, 1.3, 6) * 0.6), { noise: 0.03, rim: 0.16 })
				kit.taper(arm, 'glove', glove, { a: [s * (Sx + 0.7), Sy - 3.2, 0], b: [hx, W + 0.3, -0.1], ra: [1.85, 1.95], rb: [1.55, 1.65], steps: 3, bevel: 0.35, curve: 0.2 })
				me.palm = glove
			} else if (sl == 'fitted') {
				kit.ball(arm, 'cap', [ax, Sy + 0.1, 0], [1.6, 1.45, 1.65], jacket, { slices: 3, flat: 0.4 })
				const sleeve = L.cloth(C.white, { seed: 31 + s, trim: cuffTrim(W + 0.9) })
				kit.taper(arm, 'sleeve', sleeve, { a: [ax, Sy, 0], b: [hx, W + 0.4, -0.1], ra: [2.6, 2.7], rb: [2.1, 2.2], steps: 3, bevel: 0.45, curve: 0.25 })
			}
			if (P.hands !== false) L.hand(arm, s, hx, W, skin, P.handScale || 1, me.palm)
		})

		// ------------------------------------------------------------------- head
		me.F = L.head(P, body)
		return me
	}

	/** A hand hanging at the side: palm, curled fingers with gaps painted, and a thumb toward the front. */
	L.hand = function (bone, s, hx, W, skin, k = 1, palm) {
		const hs = skin
		kit.round(bone, 'palm', [hx - 0.7 * k, W - 1.7 * k, -0.95 * k], [hx + 0.7 * k, W + 0.6, 0.85 * k], palm || hs, { bevel: 0.3 })
		kit.box(bone, 'fingers', [hx - 0.6 * k, W - 2.65 * k, -0.85 * k], [hx + 0.6 * k, W - 1.6 * k, 0.65 * k], L.fingerPaint(hs), { rot: [10, 0, 0], pivot: [hx, W - 1.6 * k, 0] })
		kit.box(bone, 'thumb', [hx - s * 0.25 - 0.3 * k, W - 1.9 * k, -1.45 * k], [hx - s * 0.25 + 0.3 * k, W - 0.3, -0.85 * k], hs, { rot: [-14, 0, s * 10], pivot: [hx, W - 0.4, -1.0] })
	}
	L.fingerPaint = (skinPaint) => function (p) {
		const c = skinPaint(p)
		if ((p.face == 'left' || p.face == 'right' || p.face == 'down') && p.i % 2 == 1) return kit.scale(c, 0.8)
		return c
	}

	// ------------------------------------------------------------------------------------------- head
	L.head = function (P, body) {
		const u = P.u || 1, N = P.neck, y0 = N + 0.9 * u
		const head = kit.bone('head', [0, N, 0], body)
		const Y = (f) => y0 + f * u
		const F = { head, u, y0, Y, fz: -2.5 * u, top: Y(6.15), cz: 0.35 * u }
		const skinC = P.skin
		const skin = L.skin(skinC)
		const hairTone = P.hairTone || (() => '#1e1a1f')
		const cap = P.hairCap || ((p) => (p.y - y0) / u > 4.5 - Math.max(0, p.z / u + 1.0) * 1.25)
		const cranium = kit.surface((p) => cap(p, F) ? hairTone(p) : skinC, { noise: 0.03, rim: 0.07 })
		// neck
		kit.taper(head, 'neck', skin, { a: [0, N - 1.6, 0.3], b: [0, Y(1.1), 0.45 * u], ra: [2.2 * u, 2.1 * u], rb: [1.9 * u, 1.9 * u], steps: 2, bevel: 0.45 })
		kit.ball(head, 'cranium', [0, Y(3.4), F.cz], [2.45 * u, 2.75 * u, 2.7 * u], cranium, { slices: 5, flat: 0.3 })
		// face plate, painted
		const lips = P.lips || kit.scale(skinC, 0.72)
		const faceArt = kit.surface((p) => {
			if (p.face == 'front') {
				const fx = p.x / u, fy = (p.y - y0) / u
				const r = P.face ? P.face(fx, fy, p) : null
				if (r) return r
				if (Math.abs(fx) < 0.62 - Math.abs(fy - 1.62) * 1.5 && Math.abs(fy - 1.62) < 0.2) return Math.abs(fy - 1.66) < 0.06 ? kit.scale(lips, 0.6) : lips
				// shading: under the brow, beside the nose, the cheeks' sides
				let f = 1
				if (fy > 3.3 && fy < 3.6 && Math.abs(fx) > 0.35) f *= 0.9
				if (Math.abs(fx) > 1.45) f *= 0.93
				if (fy < 1.3) f *= 0.95
				return kit.scale(skinC, f)
			}
			if (cap({ ...p, z: p.z }, F) && p.y > Y(4.3)) return hairTone(p)
			return skinC
		}, { noise: 0.015, rim: 0.03 })
		kit.box(head, 'face', [-1.8 * u, Y(1.0), F.fz], [1.8 * u, Y(4.7), -0.8 * u], faceArt, { px: 4 })
		// jaw and chin
		kit.taper(head, 'jaw', skin, { a: [0, Y(1.4), -0.95 * u], b: [0, Y(0.05), -1.15 * u], ra: [3.9 * u, 2.6 * u], rb: [P.chin || 2.0 * u, 1.9 * u], steps: 2, bevel: 0.35 })
		// cheekbones
		kit.sides((s) => kit.box(head, 'cheek', [s * 1.15 * u, Y(2.1), F.fz - 0.12], [s * 1.75 * u, Y(2.7), F.fz + 0.3], skin, { rot: [0, s * 10, 0], pivot: [s * 1.45 * u, Y(2.4), F.fz] }))
		// nose
		kit.box(head, 'nose', [-0.32 * u, Y(2.0), F.fz - 0.5 * u], [0.32 * u, Y(3.15), F.fz + 0.15], L.skin(skinC, (p) => p.face == 'down' ? kit.scale(skinC, 0.7) : null), { rot: [-12, 0, 0], pivot: [0, Y(3.15), F.fz], px: 4 })
		kit.box(head, 'nose_tip', [-0.42 * u, Y(1.95), F.fz - 0.62 * u], [0.42 * u, Y(2.35), F.fz + 0.1], L.skin(skinC, (p) => p.face == 'down' ? kit.scale(skinC, 0.55) : null), { px: 4 })
		// ears
		kit.sides((s) => kit.box(head, 'ear', [s * 2.3 * u, Y(2.3), -0.5 * u], [s * 2.72 * u, Y(3.5), 0.55 * u], L.skin(skinC, (p) => (p.face == 'left' || p.face == 'right') && p.i > 0 && p.j > 0 && p.i < p.w - 1 && p.j < p.h - 1 ? kit.scale(skinC, 0.78) : null), { px: 4, rot: [0, s * -12, 0], pivot: [s * 2.3 * u, Y(2.9), 0.55 * u] }))
		// brow ridge and brows
		kit.box(head, 'brow_ridge', [-1.65 * u, Y(3.45), F.fz - 0.16], [1.65 * u, Y(3.75), F.fz + 0.3], skin)
		const browC = P.brow || hairTone({ x: 0, y: 0, z: 0, face: 'front' })
		kit.sides((s) => {
			const arch = P.browArch ?? -8
			kit.box(head, 'brow', [s * 0.3 * u, Y(3.62), F.fz - 0.3], [s * 1.6 * u, Y(3.92), F.fz + 0.1], L.flat(browC, 0.05, 0), { rot: [0, 0, -s * arch], pivot: [s * 0.95 * u, Y(3.77), F.fz] })
		})
		// eyes
		kit.sides((s) => {
			const x0 = 0.42 * u, x1 = (P.eyeW || 1.45) * u, ytop = Y(P.eyeTop || 3.4), ybot = Y(P.eyeBot || 2.82)
			kit.box(head, 'eye', [s * x0, ybot, F.fz - 0.1], [s * x1, ytop, F.fz + 0.2], L.eyePaint(P, s, x0, x1, ybot, ytop), { px: 8, hide: ['back'] })
		})
		return F
	}

	/** Eye: white, a glowing iris with a dark pupil and a highlight, an upper lid and lashes. */
	L.eyePaint = function (P, s, x0, x1, ybot, ytop) {
		const E = P.eye || {}
		const iris = P.iris || '#5a4a3a', lash = E.lash || '#120f12', lidC = E.lidColor || kit.scale(P.skin, 0.85)
		return function (p) {
			if (p.face != 'front') return p.face == 'up' ? lash : kit.scale(P.skin, 0.8)
			const ex = (Math.abs(p.x) - x0) / (x1 - x0), ey = (ytop - p.y) / (ytop - ybot) // 0..1 inner->outer, top->bottom
			const lid = E.lid ?? 0.2
			if (ey < lid) return ey < lid - 0.12 ? lidC : lash
			if (E.lashOuter && ex > 0.78 && ey < lid + 0.3) return lash
			// almond: cut the corners
			const mid = (ey - lid) / (1 - lid)
			const half = 0.5 - Math.abs(mid - 0.45) * (E.almond ?? 0.6)
			if (Math.abs(ex - 0.5) > half + 0.08) return ey > 0.7 ? kit.scale(P.skin, 0.92) : lidC
			const ix = (ex - (E.look ?? 0.47)) * (x1 - x0) / (ytop - ybot) * 0.9, iy = mid - 0.45
			const d = Math.sqrt(ix * ix + iy * iy)
			if (d < 0.18) return { c: E.pupil || '#0c0a10', glow: '#000000' }
			if (d < (E.irisSize ?? 0.42)) return (ix < -0.05 && iy < -0.1 && d < 0.3) ? { c: '#ffffff', glow: true } : { c: d < 0.3 ? kit.scale(iris, 1.25) : iris, glow: true }
			return E.sclera || '#f1eee6'
		}
	}

	// ------------------------------------------------------------------------------------------- pieces
	/** A row of hair locks: each an arc; list of {at, plane, angle, bend, count, len, size, size_end}. */
	L.locks = function (bone, name, paint, list) {
		list.forEach((o, k) => kit.arc(bone, `${name}_${k}`, paint, { overlap: 0.35, ...o }))
	}
	/**
	 * A lock that hugs the head: short boxes along an ellipse round the head in the yz plane at a given x.
	 *   F       the head frame from L.head; x: where across the head; from, to: angles in degrees (0 = top of the
	 *           head, -90 = the forehead, 90 = the back of the head); count; size [width, thickness]; size_end
	 *   lift    how far outside the skull (default 0.2); flick: {angle, bend, count, len} a free end after it
	 */
	L.hug = function (F, bone, name, paint, o) {
		const u = F.u, rx = 2.45 * u + 0.3
		const k = 0.3 + 0.7 * Math.sqrt(Math.max(0, 1 - (o.x / rx) ** 2))
		const lift = o.lift ?? 0.2
		const ry = (2.75 * u) * k + lift, rz = (2.7 * u) * k + lift, cy = F.Y(3.4) + (o.dy || 0), cz = F.cz + (o.dz || 0)
		const D = Math.PI / 180, n = o.count
		const pt = (phi) => [o.x, cy + ry * Math.cos(phi * D), cz + rz * Math.sin(phi * D)]
		const end = o.size_end || o.size
		let last
		for (let i = 0; i < n; i++) {
			const t = n > 1 ? i / (n - 1) : 0
			const a = pt(o.from + (o.to - o.from) * i / n), b = pt(o.from + (o.to - o.from) * (i + 1) / n)
			const dy = b[1] - a[1], dz = b[2] - a[2], len = Math.hypot(dy, dz)
			const ang = Math.atan2(-dz, dy) / D
			const w = o.size[0] + (end[0] - o.size[0]) * t, th = o.size[1] + (end[1] - o.size[1]) * t
			kit.box(bone, `${name}_${i}`, [o.x - w / 2, a[1] - 0.15, a[2] - th / 2], [o.x + w / 2, a[1] + len + 0.15, a[2] + th / 2], paint, { rot: [ang, 0, 0], pivot: a })
			last = { at: b, angle: ang, w, th }
		}
		if (o.flick) kit.arc(bone, `${name}_flick`, paint, { at: last.at, plane: 'yz', angle: o.flick.angle ?? last.angle, bend: o.flick.bend || 0, count: o.flick.count || 2, len: o.flick.len || 0.8, size: [last.w, last.th], size_end: [last.w * 0.5, last.th * 0.6] })
		return last
	}
	/** A five-pointed star of boxes lying in the face plane, centred at c, facing front. */
	L.star = function (bone, name, c, r, paint, depth = 0.35) {
		kit.box(bone, `${name}_core`, [c[0] - r * 0.36, c[1] - r * 0.34, c[2]], [c[0] + r * 0.36, c[1] + r * 0.34, c[2] + depth + 0.1], paint)
		for (let k = 0; k < 5; k++) {
			const a = k * 72
			kit.box(bone, `${name}_ray_${k}`, [c[0] - r * 0.2, c[1], c[2] + 0.06], [c[0] + r * 0.2, c[1] + r, c[2] + depth], paint, { rot: [0, 0, a], pivot: [c[0], c[1], c[2]] })
			kit.box(bone, `${name}_tip_${k}`, [c[0] - r * 0.09, c[1] + r * 0.6, c[2] + 0.1], [c[0] + r * 0.09, c[1] + r * 1.12, c[2] + depth - 0.04], paint, { rot: [0, 0, a], pivot: [c[0], c[1], c[2]] })
		}
	}
	/**
	 * A sheathed katana lying along +Z from `at` (the hilt end, toward -Z): hilt, guard, scabbard.
	 */
	L.katana = function (bone, at, len = 13) {
		const [x, y, z] = at
		const wrap = kit.surface((p) => ((Math.floor(p.z * 2.2) + Math.floor(p.y * 2.2)) % 2 == 0) ? '#2a2131' : '#e8e2d2', { noise: 0.03, rim: 0.1 })
		const scab = kit.surface((p) => kit.mix('#24212b', '#3a3545', kit.noise(p.x, p.y, p.z, 2, 7) * 0.5), { noise: 0.03, rim: 0.15 })
		const gold = L.flat('#b8963e', 0.05, 0.15)
		kit.box(bone, 'pommel', [x - 0.45, y - 0.45, z - 0.4], [x + 0.45, y + 0.45, z], gold)
		kit.box(bone, 'hilt', [x - 0.38, y - 0.38, z], [x + 0.38, y + 0.38, z + 3.0], wrap, { px: 4 })
		kit.round(bone, 'guard', [x - 0.95, y - 0.95, z + 3.0], [x + 0.95, y + 0.95, z + 3.4], gold, { bevel: [0.3, 0.3, 0], axes: 'xy' })
		kit.box(bone, 'collar', [x - 0.48, y - 0.5, z + 3.4], [x + 0.48, y + 0.5, z + 3.9], gold)
		kit.taper(bone, 'scabbard', scab, { axis: 'z', a: [x, y, z + 3.9], b: [x, y - 0.1, z + 3.9 + len], ra: [0.8, 1.0], rb: [0.7, 0.85], steps: 3 })
		kit.box(bone, 'chape', [x - 0.42, y - 0.55, z + 3.9 + len - 0.2], [x + 0.42, y + 0.4, z + 4.4 + len], gold)
	}
	// ------------------------------------------------------------------------------------------- characters
	/** Dordoni: the person spec shared by both forms. */
	L.dordoniSpec = () => {
		const hair = L.hair('#1c181e', { across: 'x', shine: 1.9 })
		return {
			hip: 12, neck: 24, sh: [4.7, 22], legx: 1.88,
			waist: [2.9, 1.95], chest: [3.8, 2.3], hipw: 3.5, u: 1.1,
			skin: '#d9a982', iris: '#5b3a1e', lips: '#a8705a', browArch: 14, chin: 1.8, sashColor: '#b3221c',
			// front openings: a V down the chest showing the black undershirt, edged in black trim
			torsoTrim: (p) => {
				if (p.face != 'front' || p.z > 0) return null
				const t = Math.max(0, Math.min(1, (p.y - 14.4) / (22.6 - 14.4)))
				const w = 0.2 + 1.5 * t, ax = Math.abs(p.x)
				if (ax < w) return '#141216'
				if (ax < w + 0.3) return '#2c2a30'
				return null
			},
			eye: { lid: 0.45, almond: 0.7, look: 0.42 },
			hairTone: hair.tone, hairPaint: hair,
			hairCap: (p, F) => {
				const fy = (p.y - F.y0) / F.u
				return fy > 4.3 - Math.max(0, p.z / F.u + 1.0) * 1.3 + (p.face == 'front' ? 0 : 0)
			},
			face: (fx, fy) => {
				// widow's peak, a smirk (one corner up), a shadow of beard on the chin
				if (fy > 4.25 + Math.min(Math.abs(fx), 0.9) * 0.4) return hair.tone({ x: fx, y: fy, z: 0 })
				const m = fx * 0.12 + 1.62
				if (Math.abs(fx) < 0.65 && Math.abs(fy - m) < 0.07) return '#6e4234'
				if (Math.abs(fx) < 0.5 && fy > m - 0.22 && fy < m - 0.07) return '#b7806a'
				if (fy < 1.15 && Math.abs(fx) < 0.5) return '#b58a6e'
				return null
			},
		}
	}
	/** Dordoni's hair, moustache, goatee and horned forehead plate. hornLen: 3 (sealed) or 5 (released). */
	L.dordoniHead = function (F, P, hornCount = 3) {
		const { head, u, Y, fz } = F
		const hair = P.hairPaint
		// slicked straight back: locks from the hairline over the crown, flicking up at the nape
		for (const x of [-2.1, -1.1, 0, 1.1, 2.1]) {
			const edge = Math.abs(x) > 2
			L.hug(F, head, `slick_${x}`, hair, { x, from: edge ? -55 : -62 + Math.abs(x) * 4, to: edge ? 125 : 150, count: edge ? 5 : 6, size: [1.3, 0.55], size_end: [1.05, 0.5], lift: 0.12,
				flick: { angle: -150, bend: -35, count: 2, len: 0.85 } })
		}
		// the hair rises into a pair of small horns on top
		kit.sides((s) => kit.arc(head, 'hair_horn', hair, { at: [s * 1.15 * u, Y(5.7), F.cz - 0.6], plane: 'xy', angle: s * 24, bend: s * 14, count: 3, len: 1.25, size: [1.8, 1.9], size_end: [0.35, 0.45] }))
		// an earring in the right ear (-X)
		kit.box(head, 'earring', [-2.62 * u, Y(1.75), -0.05], [-2.42 * u, Y(2.35), 0.25], L.flat('#d8b23e', 0.05, 0.1))
		kit.box(head, 'earring_gem', [-2.66 * u, Y(1.55), 0.0], [-2.38 * u, Y(1.8), 0.2], kit.surface(() => ({ c: '#e33b3b', glow: true }), { noise: 0, rim: 0 }))
		if (P.frame) {
			// released: the mask spreads down both sides of the face, framing it
			kit.sides((s) => kit.round(head, 'frame', [s * 1.8 * u, Y(1.1), fz - 0.2], [s * 2.35 * u, Y(4.6), fz + 1.6], L.bone, { bevel: [0.12, 0.2, 0.2], rot: [0, s * 12, 0], pivot: [s * 1.8 * u, Y(3), fz] }))		}
		// sideburns
		kit.sides((s) => kit.box(head, 'sideburn', [s * 2.2 * u, Y(1.9), -1.35 * u], [s * 2.58 * u, Y(3.9), -0.3 * u], hair, { rot: [0, s * -8, 0], pivot: [s * 2.3 * u, Y(3), -0.8 * u] }))
		// two thin curled strands over the forehead
		kit.sides((s) => kit.arc(head, 'curl', hair, { at: [s * 0.4 * u, Y(4.45), fz - 0.42], plane: 'yz', angle: 188, bend: -55, count: 3, len: 0.6, size: [0.3, 0.28], size_end: [0.22, 0.22], overlap: 0.2 }))
		// moustache, thin and curled up at the ends
		kit.sides((s) => kit.arc(head, 'moustache', L.flat('#1c161b', 0.04, 0), { plane: 'xy', at: [s * 0.08, Y(1.88), fz - 0.12], angle: s * 100, bend: s * -36, count: 3, len: 0.6, size: [0.3, 0.28], size_end: [0.16, 0.2], overlap: 0.15 }))
		// pointed goatee
		kit.arc(head, 'goatee', L.flat('#1c161b', 0.05, 0.08), { at: [0, Y(0.75), fz + 0.3], plane: 'yz', angle: 172, bend: 6, count: 3, len: 0.6, size: [0.75, 0.55], size_end: [0.25, 0.3], overlap: 0.15 })
		// the mask fragment: a low flat bone plate across the forehead, a short horn jutting out from each end
		kit.round(head, 'plate', [-1.25 * u, Y(4.35), fz - 0.32], [1.25 * u, Y(5.05), fz + 0.6], L.bone, { bevel: [0.2, 0.2, 0.15] })
		kit.sides((s) => {
			kit.round(head, 'plate_side', [s * 1.1 * u, Y(4.3), fz - 0.3], [s * 2.35 * u, Y(5.0), fz + 0.5], L.bone, { bevel: [0.15, 0.2, 0.15], rot: [0, s * 28, 0], pivot: [s * 1.15 * u, Y(4.6), fz + 0.1] })
			const horn = kit.bone(`horn_${s < 0 ? 'right' : 'left'}`, [s * 2.2 * u, Y(4.65), fz + 0.95], head)
			kit.arc(horn, 'horn', L.bone, { at: [s * 2.05 * u, Y(4.65), fz + 0.95], plane: 'xy', angle: s * 78, bend: s * (hornCount > 3 ? -16 : -22), count: hornCount, len: hornCount > 3 ? 1.15 : 0.95, size: [0.7, 0.7], size_end: [0.25, 0.25] })
		})
	}
	/** Gantenbainne: the person spec shared by both forms. open: half width of the bare chest (0 = closed). */
	L.gantSpec = (bare) => {
		const skinC = '#5b3b29'
		const afro = L.curly('#c2561e')
		const openW = bare ? 99 : 2.3
		const Sy = 22.88, H = 12.48
		const chest = (p) => {
			// bare chest: pectorals, a line down the sternum, abdominal rows; a white jacket outside it
			const inside = (p.face == 'front' && p.z < -0.6 && Math.abs(p.x) < openW) || (p.face == 'up' && p.z < -0.6 && Math.abs(p.x) < Math.min(openW, 2.6)) || bare
			if (!inside) {
				const n = kit.noise(p.x * 1.4 + p.z * 1.1, p.y * 0.22, 0, 1.6, 3)
				return n > 0.68 ? kit.scale(C.white, 0.9) : n > 0.6 ? kit.scale(C.white, 0.95) : C.white
			}
			if (p.face != 'front') return skinC
			const ax = Math.abs(p.x)
			if (p.y > Sy - 3.0 && p.y < Sy - 2.6 && ax > 0.3 && ax < 3.2) return kit.scale(skinC, 0.72)
			if (ax < 0.15 && p.y < Sy - 0.8) return kit.scale(skinC, 0.75)
			if (p.y < Sy - 3.2 && p.y > H + 2.5 && ax < 1.6 && (p.y % 1.3 + 1.3) % 1.3 < 0.25) return kit.scale(skinC, 0.78)
			if (p.y > Sy - 2.6) return kit.scale(skinC, 1.08)
			return skinC
		}
		return {
			hip: H, neck: 24.96, sh: [5.4, Sy], legx: 2.16, legw: 3.8,
			waist: [3.4, 2.2], chest: [4.6, 2.7], hipw: 3.9, u: 1.12, belly: 0.1, armk: 1.15, handScale: 1.15,
			skin: skinC, iris: '#3a2412', lips: '#3b2218', browArch: 6, chin: 2.4,
			brow: '#1a120e', eye: { lid: 0.24, almond: 0.25, look: 0.5, irisSize: 0.6, sclera: '#ddd5c6' },
			torso: chest, openW,
			hairTone: afro.tone, hairPaint: afro,
			hairCap: (p, F) => (p.y - F.y0) / F.u > 4.6 - Math.max(0, p.z / F.u + 1.2) * 1.6,
			face: (fx, fy) => {
				// a broad confident grin: white teeth in a dark mouth curving up at the corners
				const m = 1.6 + fx * fx * 0.3
				const ax = Math.abs(fx)
				if (ax < 1.15 && Math.abs(fy - m) < 0.36 - ax * 0.15) {
					if (Math.abs(fy - m) > 0.27 - ax * 0.15) return '#2a140e'
					return Math.abs(fy - m) < 0.03 || (ax * 7) % 1 < 0.12 ? '#b8b0a2' : '#f4efe4'
				}
				if (ax < 1.0 && fy > m + 0.2 && fy < m + 0.34) return '#3b2218'
				return null
			},
		}
	}
	/** Gantenbainne's afro, sideburns and goatee, and the sunglasses-shaped mask plate with its blue star. */
	L.gantHead = function (F, P, released) {
		const { head, u, Y, fz } = F
		const afro = P.hairPaint
		// the afro: a big round dome standing clear of the head, with curls in its surface
		const c = [0, Y(6.1), 1.5], r = [4.6, 4.5, 4.6]
		kit.ball(head, 'afro', c, r, afro, { slices: 7, flat: 0.12 })
		for (let k = 0; k < 16; k++) {
			const a = kit.rand(k, 1, 2, 7) * Math.PI * 2, b = (kit.rand(k, 3, 4, 7) * 1.1 - 0.35) * Math.PI / 2
			const nx = Math.cos(b) * Math.sin(a), ny = Math.sin(b), nz = Math.cos(b) * Math.cos(a)
			if (nz < -0.55 && ny < 0.3) continue   // keep the face clear
			const p = [c[0] + nx * r[0] * 0.93, c[1] + ny * r[1] * 0.93, c[2] + nz * r[2] * 0.93]
			const sz = 1.3 + kit.rand(k, 5, 6, 7) * 0.8
			kit.box(head, `curl_${k}`, p.map((v) => v - sz / 2), p.map((v) => v + sz / 2), afro, { rot: [kit.rand(k, 1, 1, 9) * 40 - 20, kit.rand(k, 2, 2, 9) * 90, 0], pivot: p })
		}
		const beardC = '#1b120d'
		const beard = L.hair(beardC, { across: 'y', shine: 1.6 })
		kit.sides((s) => kit.box(head, 'sideburn', [s * 2.2 * u, Y(1.0), -1.6 * u], [s * 2.6 * u, Y(3.9), -0.2 * u], beard, { rot: [0, s * -10, 0], pivot: [s * 2.3 * u, Y(2.5), -0.9 * u] }))
		// a short pointed goatee on the chin
		kit.arc(head, 'goatee', beard, { at: [0, Y(0.85), fz + 0.35], plane: 'yz', angle: 174, bend: 4, count: 3, len: 0.6, size: [1.2, 0.7], size_end: [0.45, 0.4], overlap: 0.15 })
		// the mask fragment: a plate shaped like sunglasses, four teeth along the lower rim of each lens, a blue
		// star on the bridge. Sealed it sits on the forehead; released it is pulled down over the eyes.
		const vy = released ? 2.55 : 4.05, vz = fz - 0.3
		kit.sides((s) => {
			kit.round(head, 'lens', [s * 0.3 * u, Y(vy), vz], [s * 2.05 * u, Y(vy + 1.0), vz + 1.0], L.bone, { bevel: [0.3, 0.25, 0.12], rot: [0, s * 8, 0], pivot: [s * 0.3 * u, Y(vy + 0.5), vz] })
			kit.box(head, 'temple_arm', [s * 2.0 * u, Y(vy + 0.55), vz + 0.6], [s * 2.35 * u, Y(vy + 0.9), vz + 2.6], L.bone)
			for (let t = 0; t < 4; t++) {
				const tx = s * (0.55 + t * 0.4) * u
				kit.box(head, `tooth_${t}`, [tx - 0.13, Y(vy) - 0.42 + (t % 2) * 0.1, vz + 0.1 + t * 0.06], [tx + 0.13, Y(vy) + 0.05, vz + 0.4 + t * 0.06], L.bone, { rot: [0, s * 8, 0], pivot: [s * 0.3 * u, Y(vy + 0.5), vz] })
			}
		})
		kit.box(head, 'bridge', [-0.45 * u, Y(vy + 0.3), vz + 0.1], [0.45 * u, Y(vy + 0.85), vz + 0.8], L.bone)
		L.star(head, 'star', [0, Y(vy + 0.55), vz - 0.4], 0.9, L.flat('#2f68d8', 0.04, 0.12), 0.45)
		if (released) {
			// bone horn plates sweeping back from the temples
			kit.sides((s, side) => {
				const hb = kit.bone(`horn_${side}`, [s * 2.4 * u, Y(4.3), -0.8], head, [0, 0, s * 20])
				kit.arc(hb, 'horn', L.bone, { at: [s * 2.4 * u, Y(4.2), -0.8], plane: 'yz', angle: -35, bend: -14, count: 4, len: 1.4, size: [0.45, 1.6], size_end: [0.3, 0.4] })
			})
		}
	}
	/** Cirucci: the person spec shared by both forms. */
	L.ciruSpec = () => {
		const hair = L.hair('#5d2c72', { across: 'x', shine: 1.55, seed: 4 })
		const lace = (p) => {
			// the bodice: black lacing criss-crossing down the front, black edges at the waist
			if (p.face == 'front' && p.z < 0) {
				const ax = Math.abs(p.x)
				if (ax < 0.8 && p.y > 11.6 && p.y < 18.2) {
					// a black corset panel laced with white cord in crosses
					const t = ((p.y * 1.1) % 1 + 1) % 1
					if (Math.abs(ax - 0.6 * Math.abs(t - 0.5) * 2) < 0.14) return '#e8e4ee'
					return '#17141b'
				}
			}
			if (p.y < 11.6 && p.y > 10.9) return '#17141b'
			const n = kit.noise(p.x * 1.4 + p.z * 1.1, p.y * 0.3, 0, 1.4, 3)
			return n > 0.66 ? '#dcd8d2' : '#f2f0ec'
		}
		return {
			hip: 10.32, neck: 20.64, sh: [4.3, 18.92], legx: 1.72, legSpread: 0.15, legw: 2.2,
			waist: [1.95, 1.45], chest: [2.7, 1.7], hipw: 2.5, u: 0.98, belly: 0.1, handScale: 0.85,
			skin: '#f0d3c2', iris: '#9b4fd6', lips: '#5c2445', brow: '#3b1a4a', browArch: 10, chin: 1.6,
			eyeTop: 3.55, eyeBot: 2.7, eyeW: 1.5,
			eye: { lid: 0.16, almond: 0.35, look: 0.5, irisSize: 0.55, lash: '#1c0f24', lashOuter: true },
			torso: lace, legs: 'gothic', sash: false,
			hairTone: hair.tone, hairPaint: hair,
			hairCap: (p, F) => (p.y - F.y0) / F.u > 3.9 - Math.max(0, p.z / F.u + 1.0) * 2.0,
			face: (fx, fy) => {
				const ax = Math.abs(fx)
				// purple teardrop marks under the eyes
				const dx = ax - 0.95, dy = fy - 2.4
				if (dy < 0.22 && dy > -0.3 && Math.abs(dx) < 0.13 - dy * 0.25) return '#c79be3'
				// straight fringe shadow, dark full lips
				if (fy > 3.95) return hair.tone({ x: fx, y: fy, z: 0 })
				if (ax < 0.42 - Math.abs(fy - 1.62) * 1.2 && Math.abs(fy - 1.62) < 0.16) return Math.abs(fy - 1.64) < 0.04 ? '#2e0f22' : '#5c2445'
				return null
			},
		}
	}
	/** Cirucci's short hair: locks over the crown, a straight fringe, short side locks; the hairpin or the beak. */
	L.ciruHead = function (F, P, released) {
		const { head, u, Y, fz } = F
		const hair = P.hairPaint
		for (const x of [-1.7, -0.6, 0.6, 1.7]) L.hug(F, head, `crown_${x}`, hair, { x, from: -40, to: 150, count: 6, size: [1.3, 0.5], size_end: [1.3, 0.45], lift: 0.15,
			flick: Math.abs(x) > 1 ? { angle: -150, bend: -40, count: 2, len: 0.8 } : null })
		// the fringe, cut straight across above the brows
		kit.round(head, 'fringe', [-2.15 * u, Y(3.98), fz - 0.38], [2.15 * u, Y(5.4), fz + 1.4], kit.surface((p) => p.face == 'front' && p.j == p.h - 1 ? kit.scale('#5d2c72', 0.6) : hair.tone(p), { noise: 0.04, rim: 0.08 }), { bevel: [0.3, 0.2, 0.3] })
		// short locks framing the face, turning in at the jaw
		kit.sides((s) => kit.arc(head, 'side_lock', hair, { at: [s * 2.25 * u, Y(4.6), fz + 0.9], plane: 'xy', angle: 180 - s * 4, bend: s * -14, count: 3, len: 1.2, size: [0.85, 1.1], size_end: [0.5, 0.7] }))
		// hair filling out the back of the head, where the short side tufts (tail bones) hang
		kit.sides((s) => kit.box(head, 'bunch', [s * 1.6, Y(4.4), 0.6], [s * 3.3, Y(5.9), 3.0], hair, { rot: [0, 0, s * 14], pivot: [s * 1.6, Y(5.2), 1.8] }))
		if (!released) {
			// the mask fragment: a spiked bone hairpin above the left side of the forehead
			const pin = [1.15 * u, Y(5.35), fz + 0.5]
			kit.box(head, 'pin_bar', [pin[0] - 0.9, pin[1] - 0.25, pin[2] - 0.3], [pin[0] + 0.9, pin[1] + 0.3, pin[2] + 0.3], L.bone, { rot: [0, 0, -14], pivot: pin })
			for (let k = 0; k < 4; k++) kit.arc(head, `pin_spike_${k}`, L.bone, { at: [pin[0] - 0.7 + k * 0.47, pin[1] + 0.1 - k * 0.1, pin[2]], plane: 'xy', angle: -25 + k * 20, bend: 6, count: 2, len: 0.8 - Math.abs(k - 1.5) * 0.12, size: [0.42, 0.42], size_end: [0.14, 0.14] })
		} else {
			// the mask becomes a beak-like headpiece: a bird's crown over the head, a hooked beak over the brow
			const bonep = L.bone
			kit.ball(head, 'helm', [0, Y(4.9), F.cz - 0.1], [2.75 * u, 1.9 * u, 3.0 * u], bonep, { slices: 3, flat: 0.35 })
			kit.taper(head, 'beak', bonep, { axis: 'z', a: [0, Y(5.0), fz + 0.6], b: [0, Y(4.6), fz - 2.6], ra: [2.0, 1.5], rb: [0.5, 0.5], steps: 3 })
			kit.arc(head, 'beak_hook', bonep, { at: [0, Y(4.7), fz - 2.45], plane: 'yz', angle: 140, bend: 30, count: 2, len: 0.7, size: [0.5, 0.5], size_end: [0.2, 0.2], overlap: 0.2 })
			kit.sides((s) => kit.box(head, 'helm_eye', [s * 0.7, Y(4.85), fz - 0.2], [s * 1.5, Y(5.25), fz + 0.3], kit.surface(() => ({ c: '#b57af0', glow: true }), { noise: 0, rim: 0 })))
			// a crest of feathers sweeping back off the crown
			for (let k = 0; k < 3; k++) kit.arc(head, `crest_${k}`, L.feather, { at: [(k - 1) * 1.1, Y(6.4) - Math.abs(k - 1) * 0.3, 0.4], plane: 'yz', angle: -45 - Math.abs(k - 1) * 8, bend: -16, count: 3, len: 1.5, size: [0.8, 0.35], size_end: [0.35, 0.2] })
		}
	}
	/**
	 * Cirucci's side tufts on the tail bones (the mod's rig has twin-tail bones, the reference shows short hair):
	 * sealed, each tail_<side>_1 carries a short tuft flicking out at the back of the head and _2, _3 stay empty;
	 * released, the three bones carry the feathery mane that runs from the headpiece down past the legs.
	 */
	L.ciruTails = function (P, head, released) {
		const hair = P.hairPaint
		kit.sides((s, side) => {
			const piv = [[s * 3.956, 26.66, 2.236], [s * 3.956, 21.5, 2.236], [s * 3.956, 16.34, 2.236]]
			let parent = head
			for (let k = 0; k < 3; k++) {
				const b = kit.bone(`tail_${side}_${k + 1}`, piv[k], parent, k == 0 ? [-10, 0, s * -24] : null)
				const [x, y, z] = piv[k]
				if (!released) {
					if (k == 0) {
						kit.round(b, 'tuft', [x - s * 0.2 - 0.8, y - 2.4, z - 0.8], [x - s * 0.2 + 0.8, y + 0.4, z + 0.8], hair, { bevel: 0.3 })
						kit.arc(b, 'flick', hair, { at: [x - s * 0.2, y - 2.2, z], plane: 'xy', angle: 180, bend: s * -50, count: 2, len: 0.8, size: [1.1, 1.1], size_end: [0.5, 0.5] })
					}
				} else {
					// mane: layered feathers hanging from each bone, longest at the bottom
					for (let f = 0; f < 2; f++) {
						const fz = z - 0.8 + f * 1.6
						kit.arc(b, `plume_${f}`, L.feather, { at: [x + s * f * 0.3, y + 0.4, fz], plane: 'yz', angle: 178 - f * 8, bend: f ? -3 : 3, count: 2, len: k == 2 ? 4.6 : 2.9, size: [2.3, 0.5], size_end: [1.3, 0.35], overlap: 0.1 })
					}
				}
				parent = b
			}
		})
	}
	L.feather = kit.surface((p) => (p.face == 'front' || p.face == 'back') && p.i == Math.floor(p.w / 2) ? '#d6d4de' : '#faf9f7', { noise: 0.02, rim: 0.1 })
	/**
	 * A flared skirt of panels round the waist. panels at angles (0 = straight behind, 90 = the mob's left);
	 * bone(a) picks the bone a panel goes on. top, bottom: y; R: radius at the top; tilt: flare in degrees.
	 */
	L.skirt = function (name, o) {
		const n = o.n, len = o.top - o.bottom
		const Rb = o.R + len * Math.sin(o.tilt * Math.PI / 180)
		for (let k = 0; k < n; k++) {
			const a = -180 + (360 / n) * (k + 0.5)
			const rad = a * Math.PI / 180
			const cx = (o.cx || 0) + Math.sin(rad) * o.R, cz = (o.cz || 0) + Math.cos(rad) * o.R
			const w = 2 * Math.PI * (o.R + Rb) / 2 / n + 0.35
			const b = o.bone(a)
			if (!b) continue
			kit.box(b, `${name}_${k}`, [cx - w / 2, o.bottom, cz - 0.16], [cx + w / 2, o.top, cz + 0.16], o.paint, { rot: [o.tilt, a, 0], pivot: [cx, o.top, cz] })
		}
	}
	return L
}
