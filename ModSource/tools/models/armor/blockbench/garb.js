// Garments that several armour sets share, built on kit.js: the kosode (kimono top), the hakama, sandals.
//
//   const kit = require(path.join(here, 'kit.js'))(bb)
//   const garb = require(path.join(here, 'garb.js'))(kit)
//
// Everything is in the model file's terms (see kit.js): the wearer faces -Z, the wearer's right is -X, Y is up.
// Palettes are lists of '#rrggbb', light to dark; a "level" is a place in such a list.
//
// How the pieces are layered, so that no two faces share a plane whatever is worn together (half widths):
//   the wearer's second skin layer   body 4.25 x 2.25, arms and legs 0.25 off, head 0.5 off
//   a legs piece worn under the top  4.4 x 2.4        (trousers, leggings)
//   a top's torso                    4.55 x 2.55      (box 4.5 x 2.5, inflate 0.05)
//   a hakama's waist, over the top   4.6 x 2.9
//   a coat worn over all of it       4.68 x 3.1, its skirts 3.5 and more from the middle (captains_haori.js)
// A box fixed to the body may reach 0.8 into an arm, which leans 0.05 rad at rest: 4.68 is as wide as a torso gets.
// A hakama's legs are 3.06 deep and 4.81 wide at the thigh, 3.31 and 5.21 at the hem: what a coat's skirt must clear.
// Pieces on the left leg and the left foot are grown by LIFT: the two legs overlap in the middle of the body
// (each covers the inner side of its own leg), and their fronts, backs and soles would otherwise share planes.
module.exports = function (kit) {
	const g = {}
	const LIFT = g.LIFT = 0.06
	const px = g.px = (v) => Math.floor(v * 2 + 1000) - 1000          // which texture pixel a place falls in
	const pick = g.pick = (pal, level) => pal[Math.max(0, Math.min(pal.length - 1, Math.round(level)))]
	const mod = g.mod = (n, m) => ((n % m) + m) % m
	/** From a to b on side s (-1: the wearer's right, 1: left), smaller first. */
	const span = g.span = (s, a, b) => [Math.min(s * a, s * b), Math.max(s * a, s * b)]
	const side = g.side = (s) => ({
		s, Name: s < 0 ? 'Right' : 'Left', tag: s < 0 ? 'r' : 'l',
		outer: s < 0 ? 'right' : 'left', inner: s < 0 ? 'left' : 'right', lift: s < 0 ? 0 : LIFT,
	})
	/** A pressed fold: one dark pixel every `every` pixels along the cloth. */
	const fold = g.fold = (t, every = 6, at = 2) => mod(px(t), every) == at ? 1 : 0
	/** The body-part roots, made once each. */
	const roots = {}
	g.root = function (part, slot) {
		const key = part + (slot || '')
		if (roots[key]) return roots[key]
		const pivots = { Head: [0, 24, 0], Body: [0, 24, 0], RightArm: [-5, 22, 0], LeftArm: [5, 22, 0], RightLeg: [-2, 12, 0], LeftLeg: [2, 12, 0] }
		const armor = slot == 'feet' && part.endsWith('Leg') ? `armor${part.replace('Leg', 'Boot')}` : `armor${part}`
		return roots[key] = kit.roots(`biped${part}`, armor, pivots[part])
	}
	/**
	 * A chain of hinged lengths hanging from a body part: bones name, name_s2, name_s3, each a child of the one
	 * above with its pivot on the cut. lengths: [[top, bottom], ...] heights; pivot(k) gives [x, z] of hinge k
	 * (a number: z, x = 0); build(bone, top, bottom, k, d) adds the boxes of length k, d = k * LIFT being how
	 * far that length should stand out from the one above so the two never share a plane when the cloth bends.
	 */
	g.hang = function (parent, name, lengths, pivot, build) {
		lengths.forEach(([y1, y0], k) => {
			const p = typeof pivot == 'function' ? pivot(k) : pivot
			const [x, z] = Array.isArray(p) ? p : [0, p]
			parent = kit.bone(name + (k ? '_s' + (k + 1) : ''), [x, y1, z], parent)
			build(parent, y1, y0, k, k * LIFT)
		})
	}

	// ------------------------------------------------------------------------------------------ kosode
	/**
	 * A kimono top: the torso with its crossed front (the wearer's left side lies on top, on a board that
	 * stands proud), the white under-kimono showing in the V, and a wide sleeve on each arm whose lower half
	 * (the tamoto) is hinged so it lags behind the swinging arm.
	 *   prefix   bone names: <prefix>_sleeve_r|l, <prefix>_tamoto_r|l
	 *   CLOTH, BAND (the collar band), UNDER (the under-kimono), LINING (inside the sleeve)
	 *   base     the level of plain cloth (default 2)
	 *   cuff     optional [palette, level, pixel rows] band round the sleeve opening
	 *   back(x, y) optional: a colour to put on the back (a crest), or null
	 *   torso    false: sleeves only (for a robe that brings its own torso)
	 */
	g.kosode = function (prefix, o) {
		const { CLOTH, BAND, UNDER, LINING } = o
		const base = o.base == null ? 2 : o.base
		const HX = 4.5, HZ = 2.5, TOP = 24.5, LOW = 12
		const lapL = (y) => 2 - (TOP - y) * 0.45, lapR = (y) => -2 + (TOP - y) * 0.45
		const plain = (t, y) => pick(CLOTH, y > TOP - 0.5 ? base - 1 : base + fold(t + 0.5))
		/** The front: over = the board with the upper (wearer's left) side, else the torso under it. */
		function front(x, y, over) {
			const eL = lapL(y), eR = lapR(y)
			if (x >= eL) {
				if (!over) return pick(CLOTH, base + 2)
				if (x < eL + 1) return pick(BAND, y > TOP - 0.5 ? 0 : 1)
				return plain(x, y)
			}
			if (over) return null
			if (x > eR) {
				if (x >= eL - 0.5) return pick(UNDER, 1)
				if (x <= eR + 0.5) return pick(UNDER, 2)
				return null                                   // the wearer's own neck shows in the V
			}
			if (x > eR - 1) return pick(BAND, 2)
			return plain(x, y)
		}
		const body = g.root('Body')
		if (o.torso !== false) {
			kit.box(body, 'torso', [-HX, LOW, -HZ], [HX, TOP, HZ], (face, x, y, z) => {
				if (face == 'front') return front(x, y, false)
				if (face == 'back') {
					const c = o.back && o.back(x, y)
					if (c) return c
					return pick(CLOTH, y > TOP - 0.5 ? base - 1 : px(x) == 0 ? base + 1 : base + fold(x + 0.5))
				}
				if (face == 'up') return pick(CLOTH, base - 1)
				return pick(CLOTH, base + 1)                      // under the arms
			}, ['front', 'back', 'right', 'left', 'up'], 0.05)
			// the upper side of the front stands proud of the under side; its outer edge is level with the torso's
			kit.box(body, 'front_left', [-HX, LOW, -HZ - 0.3], [HX + 0.05, TOP, -HZ - 0.05],
				(face, x, y, z) => face == 'front' ? front(Math.min(x, HX - 0.01), y, true) : pick(CLOTH, base + 1), ['front', 'left'])
		}
		for (const s of [-1, 1]) {
			const d = side(s)
			const arm = g.root(d.Name + 'Arm')
			const sleeve = kit.bone(`${prefix}_sleeve_${d.tag}`, [s * 5, 22, 0], arm)
			const cloth = (face, x, y, z) => {
				if (face == 'up') return pick(CLOTH, base - 1)
				let level = base + fold(face == d.outer || face == d.inner ? z + 0.5 : Math.abs(x))
				if (y > 24.25) level = base - 1
				if (face == d.inner) level = base + 1
				return pick(CLOTH, level)
			}
			const [u0, u1] = span(s, 3.5, 8.5)
			kit.box(sleeve, 'sleeve', [u0, 18.5, -2.75], [u1, 24.75, 2.75], cloth, ['front', 'back', d.outer, d.inner, 'up'])
			// the hanging half: wider, one hinge under the upper sleeve, and it reaches a little up over it
			const tamoto = kit.bone(`${prefix}_tamoto_${d.tag}`, [s * 6, 18.5, 0], arm)
			const LOWT = 13.5
			const [t0, t1] = span(s, 3.4, 9)
			kit.box(tamoto, 'tamoto', [t0, LOWT, -3.25], [t1, 19, 3.25], (face, x, y, z) => {
				if (face == 'down') {
					const hole = Math.abs(z) < 2 && Math.abs(x - s * 6) < 2
					return hole ? pick(LINING, 4) : Math.abs(z) > 2.75 || Math.abs(x - s * 6.25) > 2.25 ? pick(CLOTH, base + 2) : pick(LINING, 2)
				}
				if (face == 'up') return pick(CLOTH, base - 1)
				if (o.cuff && y < LOWT + o.cuff[2] / 2) return pick(o.cuff[0], o.cuff[1] + (y < LOWT + 0.5 ? 1 : 0))
				if (y < LOWT + 0.5) return pick(CLOTH, base + 2)
				if (y > 18.5) return pick(CLOTH, base - 1)            // the lip that lies over the upper sleeve
				return cloth(face, x, y, z)
			})
		}
	}

	// ------------------------------------------------------------------------------------------ hakama
	/**
	 * A divided hakama: the waist over the top (obi, ties, the board on the back) and a wide pleated leg on each
	 * leg, in two tiers that flare. The two legs overlap in the middle, so standing it reads as one skirt.
	 *   prefix   bone names: <prefix>_waist, <prefix>_hakama_r|l
	 *   CLOTH    the hakama; OBI the sash above it; TIE the ties and their knot; BOARD the back board (or null)
	 *   base     level of plain cloth; knot: x of the knot on the front
	 *   trim     optional [palette, level, pixel rows] along the hem
	 */
	g.hakama = function (prefix, o) {
		const { CLOTH, OBI, TIE } = o
		const base = o.base == null ? 2 : o.base
		const HEM = 1, KNEE = 6.5, HIP = 12.4        // the top is clear of the leg's own top (12) and its second layer (12.25)
		const trimmed = (y, c) => o.trim && y < HEM + o.trim[2] / 2 ? pick(o.trim[0], o.trim[1]) : y < HEM + 0.5 && !o.trim ? pick(CLOTH, base + 2) : c
		/** Pleated cloth: a dark line with a light edge beside it, every 3 units, mirrored about the middle. */
		const pleat = (t) => { const m = mod(px(Math.abs(t)), 6); return m == 5 ? 1 : m == 0 ? -1 : 0 }
		const body = g.root('Body')
		const waist = kit.bone(prefix + '_waist', [0, 24, 0], body)
		kit.box(waist, 'waist', [-4.6, 11.5, -2.9], [4.6, 15.5, 2.9], (face, x, y, z) => {
			if (face == 'up') return pick(OBI, 1)
			if (face == 'down') return pick(CLOTH, base + 2)
			if (y >= 14) return pick(OBI, y > 15 ? 0 : y > 14.5 ? 1 : 2)
			if (y >= 13) return pick(TIE, y > 13.5 ? 1 : 2)                        // the ties wound round the waist
			const t = face == 'front' || face == 'back' ? x : z
			return pick(CLOTH, base + (y > 12.5 ? 1 : 0) + Math.max(0, pleat(t)))
		}, ['front', 'back', 'right', 'left', 'up', 'down'])
		const kx = o.knot == null ? 1 : o.knot
		kit.box(waist, 'knot', [kx - 0.75, 12.75, -3.25], [kx + 0.75, 14.25, -2.9],
			(face, x, y, z) => pick(TIE, face == 'front' ? (Math.abs(x - kx) < 0.25 ? 2 : 0) : 1), ['front', 'right', 'left', 'up', 'down'])
		kit.box(waist, 'knot_tail', [kx - 1.25, 11.75, -3.2], [kx - 0.25, 12.75, -2.9],
			(face, x, y, z) => pick(TIE, face == 'front' ? 1 : 2), ['front', 'right', 'left', 'down'], -0.01)
		if (o.BOARD) {
			// the koshiita: a stiff board at the small of the back, narrower at the top
			kit.box(waist, 'board', [-2.5, 13, 2.9], [2.5, 16.5, 3.25], (face, x, y, z) => {
				if (face != 'back') return pick(o.BOARD, 3)
				const half = 2.5 - (y - 13) * 0.25
				if (Math.abs(x) > half) return null
				return pick(o.BOARD, Math.abs(x) > half - 0.5 || y > 16 ? 1 : 2)
			}, ['back', 'right', 'left', 'up'])
		}
		for (const s of [-1, 1]) {
			const d = side(s)
			const leg = kit.bone(`${prefix}_hakama_${d.tag}`, [s * 2, 12, 0], g.root(d.Name + 'Leg'))
			const cloth = (face, x, y, z) => {
				if (face == 'up') return pick(CLOTH, base + 1)
				if (face == 'down' || face == d.inner) return pick(CLOTH, base + 2)
				if (face == d.outer) {
					// the opening at the hip (momodachi) and the seam under it
					if (y > 9 && Math.abs(z) < (y - 9) * 0.5) return pick(CLOTH, base + 2)
					return trimmed(y, pick(CLOTH, base + (px(z) == 0 || px(z) == -1 ? 1 : 0)))
				}
				return trimmed(y, pick(CLOTH, base + pleat(x - s * 0.1)))
			}
			const [a0, a1] = span(s, -0.3, 4.85)
			kit.box(leg, 'thigh', [a0, KNEE, -3], [a1, HIP, 3], cloth, ['front', 'back', d.outer, d.inner, 'up'], d.lift)
			const [b0, b1] = span(s, -0.3, 5.25)
			kit.box(leg, 'hem', [b0, HEM, -3.25], [b1, KNEE, 3.25], cloth, null, d.lift)
		}
	}

	// ------------------------------------------------------------------------------------------ sandals
	/**
	 * A sandal over a sock on each foot: sole, sock, a thong from between the toes and a tie round the ankle.
	 *   prefix: bones <prefix>_r|l.  SOLE, SOCK, STRAP palettes.  thick: height of the sole.
	 */
	g.sandals = function (prefix, o) {
		const { SOLE, SOCK, STRAP } = o
		const thick = o.thick || 0.5       // the sole starts half a unit under the foot: clear of the foot's own underside
		for (const s of [-1, 1]) {
			const d = side(s)
			const foot = kit.bone(`${prefix}_${d.tag}`, [s * 2, 12, 0], g.root(d.Name + 'Leg', 'feet'))
			const [x0, x1] = span(s, -0.35, 4.5)
			kit.box(foot, 'sole', [x0, -0.5, -3.25], [x1, thick, 2.5], (face, x, y, z) => {
				if (face == 'up') return pick(SOLE, mod(px(z), 2) ? 1 : 0)                 // woven rows
				if (face == 'down') return pick(SOLE, 4)
				return pick(SOLE, mod(px(face == 'front' || face == 'back' ? x : z), 2) ? 2 : 3)
			}, null, d.lift)
			kit.box(foot, 'sock', [x0, thick, -2.5], [x1, 3, 2.5], (face, x, y, z) => {
				if (face == 'up') return pick(SOCK, 1)
				if (face == d.inner) return pick(SOCK, 3)
				const t = face == 'front' || face == 'back' ? x - s * 2 : z
				if (y > 2 && y < 2.5) return pick(STRAP, 1)                                  // the tie round the ankle
				if (face == 'front' && Math.abs(t) < 0.5 && y < 2) return pick(STRAP, 2)       // the thong
				if (face == 'front' && px(t) == (s < 0 ? 0 : -1) && y < 1.5) return pick(SOCK, 3)   // the split toe
				if ((face == d.outer) && z < 0 && Math.abs((thick + 1.5 - y) - (z + 2.5) * 0.6) < 0.3) return pick(STRAP, 2)
				return pick(SOCK, y < thick + 0.5 ? 3 : y > 2.5 ? 1 : 2)
			}, ['front', 'back', d.outer, d.inner, 'up'], d.lift)
		}
	}
	return g
}
