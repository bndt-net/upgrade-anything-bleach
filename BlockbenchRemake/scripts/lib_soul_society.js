// Shared builder for the people of Soul Society, remade in Blockbench (GeckoBench).
//
//   const lib = require(path.resolve('BlockbenchRemake/scripts/lib_soul_society.js'))(kit)
//   const P = lib.person({ id: 'soul_reaper', S: 1, ... })
//
// Everything is written for a "base" person 1.9 blocks (30.4 units) tall whose bones sit where the mod's
// soul_reaper bones sit (hips 11.4, neck 22.8, shoulders +-4.75 at 20.9). A transform (P.T) scales those base
// coordinates to the character: S for the whole figure, WX / WZ to make it wider or deeper (Jidanbo). P.H is the
// head's own transform (a child can get a bigger head with headScale). Characters add their hair, haori, swords
// and other parts with P.T / P.H and the helpers below.
//
// Conventions are kit.js's: -Z is the front, -X is the mob's right; kit.sides gives s = -1 (right), +1 (left).
const AXIS = { x: 0, y: 1, z: 2 }

module.exports = function (kit) {
	const L = {}

	// ------------------------------------------------------------------------------------------- transforms
	/** actual = O + K * base, per axis. */
	function makeT(O, K) {
		const T = { O, K }
		const map = (p) => [O[0] + K[0] * p[0], O[1] + K[1] * p[1], O[2] + K[2] * p[2]]
		const avg = (K[0] + K[1] + K[2]) / 3
		T.v = map
		T.s = avg
		T.inv = (p) => ({ x: (p.x - O[0]) / K[0], y: (p.y - O[1]) / K[1], z: (p.z - O[2]) / K[2] })
		const opts = (o = {}) => {
			const r = { ...o }
			if (o.pivot) r.pivot = map(o.pivot)
			if (o.inflate) r.inflate = o.inflate * avg
			if (o.bevel !== undefined) r.bevel = Array.isArray(o.bevel) ? o.bevel.map((v, j) => v * K[j]) : K.map(k => o.bevel * k)
			return r
		}
		T.box = (bone, name, lo, hi, paint, o) => kit.box(bone, name, map(lo), map(hi), paint, opts(o))
		T.round = (bone, name, lo, hi, paint, o) => kit.round(bone, name, map(lo), map(hi), paint, opts(o))
		T.taper = (bone, name, paint, o) => {
			const ai = AXIS[o.axis || 'y'], others = [0, 1, 2].filter(j => j != ai)
			return kit.taper(bone, name, paint, {
				...opts(o), a: map(o.a), b: map(o.b),
				ra: o.ra.map((v, j) => v * K[others[j]]), rb: o.rb.map((v, j) => v * K[others[j]]), curve: (o.curve || 0) * avg,
			})
		}
		T.ball = (bone, name, c, r, paint, o = {}) => kit.ball(bone, name, map(c), r.map((v, j) => v * K[j]), paint, opts(o))
		T.arc = (bone, name, paint, o) => {
			const pl = o.plane || 'yz', ax = pl == 'xz' ? [0, 1] : [0, 2]
			const sz = (s) => s && [s[0] * K[ax[0]], s[1] * K[ax[1]]]
			const len = typeof o.len == 'function' ? (k) => o.len(k) * avg : o.len * avg
			const r = kit.arc(bone, name, paint, { ...opts(o), at: map(o.at), len, size: sz(o.size), size_end: sz(o.size_end) })
			return { at: [0, 1, 2].map(j => (r.at[j] - O[j]) / K[j]), angle: r.angle }
		}
		T.bone = (name, pivot, parent, rot) => kit.bone(name, map(pivot), parent, rot)
		T.locator = (name, bone, at) => kit.locator(name, bone, map(at))
		/** A transform for parts scaled by f about the base point c (a bigger head). */
		T.sub = (c, f) => makeT([0, 1, 2].map(j => O[j] + K[j] * c[j] * (1 - f)), K.map(k => k * f))
		/** A paint function whose pattern is given in base coordinates: fn(q), q = p with x, y, z in base units. */
		T.surf = (fn, o) => kit.surface((p) => fn(Object.assign({}, p, T.inv(p))), o)
		return T
	}
	L.makeT = makeT

	// ------------------------------------------------------------------------------------------- colour patterns
	/** Cloth: soft folds that run down the length (long noise along y), darker in the creases. */
	L.cloth = function (base, o = {}) {
		const dk = kit.mix(base, '#000000', o.dark ?? 0.32), lt = kit.mix(base, o.lightTo || '#9098aa', o.light ?? 0.16)
		return (q) => {
			const n = kit.noise(q.x * 2.2, q.y * 0.45, q.z * 2.2, 2.0, o.seed || 1)
			let c = n < 0.5 ? kit.mix(dk, base, n * 2) : kit.mix(base, lt, (n - 0.5) * 2)
			if (o.hem !== undefined && q.y < o.hem && q.face != 'up') c = kit.scale(c, 0.82)
			return c
		}
	}
	/** Hakama: pleats (a dark crease and a lit fold) down the front, back and sides. */
	L.pleats = function (base, o = {}) {
		const f = L.cloth(base, o)
		return (q) => {
			let c = f(q)
			if (q.face != 'up' && q.face != 'down') {
				const u = q.face == 'left' || q.face == 'right' ? q.z : q.x
				const m = ((u / (o.period || 1.5)) % 1 + 1) % 1
				if (m < 0.3) c = kit.scale(c, 0.66)
				else if (m < 0.6) c = kit.mix(c, '#9aa0b4', 0.1)
			}
			return c
		}
	}
	/** Hair: fine streaks along the lock with a sheen. */
	L.hairFn = function (base, o = {}) {
		const dk = kit.mix(base, '#000000', o.dark ?? 0.35), lt = kit.mix(base, o.shine || '#ffffff', o.light ?? 0.22)
		return (q) => {
			const n = kit.noise(q.x * 3.2, q.y * 0.6, q.z * 3.2, 1.2, o.seed || 7)
			return n < 0.45 ? kit.mix(dk, base, n / 0.45) : n > 0.75 ? kit.mix(base, lt, (n - 0.75) * 4) : base
		}
	}

	// ------------------------------------------------------------------------------------------- flared tube
	/**
	 * A garment that flares toward the hem (a hakama leg, a skirt): four walls of pleat strips, each wall on its
	 * own small bone tipped outward, each strip fanned so the hem is wider than the top. Faces of neighbouring
	 * strips sit 0.12 apart, like real pleats, so nothing flickers.
	 *   top, bottom  centre of the top and of the hem, [x, y, z]; ht, hb  half sizes [x, z] there
	 *   n            strips across the front and back (default 3); ns  strips on each side (default 2)
	 *   th           wall thickness (default 0.4); walls  which to build (default all: front, back, left, right)
	 */
	L.tube = function (T, parent, name, paint, o) {
		const D = 180 / Math.PI, th = o.th ?? 0.4
		const [cxt, yt, czt] = o.top, [cxb, yb, czb] = o.bottom
		const len = yt - yb, n = o.n || 3, ns = o.ns || 2
		const walls = o.walls || ['front', 'back', 'left', 'right']
		for (const wall of walls) {
			if (wall == 'front' || wall == 'back') {
				const dz = wall == 'front' ? -1 : 1
				const zt = czt + dz * o.ht[1], zb = czb + dz * o.hb[1]
				const b = T.bone(`${name}_${wall}`, [cxt, yt, zt], parent, [Math.atan((zb - zt) / len) * D, 0, 0])
				const Lf = Math.hypot(len, zb - zt)
				for (let k = 0; k < n; k++) {
					const u = ((k + 0.5) / n) * 2 - 1, xt = cxt + u * o.ht[0], xb = cxb + u * o.hb[0]
					const w = 2 * o.hb[0] / n + 0.2, off = k % 2 ? 0.12 : 0
					T.box(b, `${name}_${wall}_${k}`, [xt - w / 2, yt - Lf, zt + dz * off - dz * th], [xt + w / 2, yt, zt + dz * off], paint,
						{ rot: [0, 0, -Math.atan((xb - xt) / Lf) * D], pivot: [xt, yt, zt] })
				}
			} else {
				const dx = wall == 'right' ? -1 : 1
				const xt = cxt + dx * o.ht[0], xb = cxb + dx * o.hb[0]
				const b = T.bone(`${name}_${wall}`, [xt, yt, czt], parent, [0, 0, -Math.atan((xb - xt) / len) * D])
				const Ls = Math.hypot(len, xb - xt)
				for (let k = 0; k < ns; k++) {
					const u = ((k + 0.5) / ns) * 2 - 1, zt = czt + u * o.ht[1], zb = czb + u * o.hb[1]
					const w = 2 * o.hb[1] / ns + 0.2, off = k % 2 ? 0.1 : 0
					T.box(b, `${name}_${wall}_${k}`, [xt + dx * off - dx * th, yt - Ls, zt - w / 2], [xt + dx * off, yt, zt + w / 2], paint,
						{ rot: [Math.atan((zb - zt) / Ls) * D, 0, 0], pivot: [xt, yt, zt] })
				}
			}
		}
	}

	// ------------------------------------------------------------------------------------------- division numbers
	const GLYPHS = {
		'一': ['........', '........', '........', '########', '########', '........', '........', '........'],
		'二': ['........', '.######.', '.######.', '........', '........', '........', '########', '########'],
		'六': ['...##...', '....##..', '########', '........', '..#..#..', '.##..##.', '##....##', '#......#'],
		'十': ['...##...', '...##...', '...##...', '########', '########', '...##...', '...##...', '...##...'],
		'十一': ['...##...', '...##...', '########', '########', '...##...', '...##...', '...##...', '...##...', '........', '........', '........', '########', '########', '........'],
	}
	/**
	 * Is the base point (x, y) on the back of a haori part of the division number? Centre cx, cy; one glyph pixel
	 * is `cell` units. Seen from behind, the mob's left (+X) is on the viewer's left, so column 0 is at +X.
	 */
	L.kanji = function (glyph, x, y, cx, cy, cell = 0.5) {
		const rows = GLYPHS[glyph]
		if (!rows) return false
		const W = rows[0].length, H = rows.length
		const c = Math.floor((cx + W * cell / 2 - x) / cell), r = Math.floor((cy + H * cell / 2 - y) / cell)
		return r >= 0 && r < H && c >= 0 && c < W && rows[r][c] == '#'
	}

	// ------------------------------------------------------------------------------------------- the person
	/**
	 * Build the body every Soul Reaper shares, on the mod's standard bones. cfg:
	 *   id, S (1 = 1.9 blocks), WX, WZ (extra width / depth), headScale
	 *   skin, hair, iris, brow, lash, lips      colours of the face
	 *   kosode, hakama, obi, juban              colours of the clothes
	 *   build {chest, waist, depth}             torso size (base units)
	 *   neckline {angle, bottom}                the V of the collar (degrees from vertical; where it closes)
	 *   chestPaint(q, skin)                     paint of the bare chest inside the V (open-chested characters)
	 *   arms 'wide' | 'bare_guard' | 'short_wrapped' ; sleeve {bottom, colour}
	 *   reach {right, left}                     degrees the forearm points forward at rest (to hold a staff)
	 *   feet 'zori' | 'geta' ; hakamaWidth (flare at the hem), hakamaHem (y of the hem)
	 *   face {eyes: 'open'|'narrow'|'half'|'closed', brows: degrees (+ angry, - drooping), mouth: 'plain'|'frown'|'smirk'|'grin'|'none',
	 *         blush, stubble, marks(q) -> colour|null}
	 *   koshiita (default true): the stiff board at the back of the hakama (hidden under a haori anyway)
	 * Returns P with P.T, P.H, P.bones, P.M (materials), P.cfg.
	 */
	L.person = function (cfg) {
		const S = cfg.S || 1, WX = cfg.WX || 1, WZ = cfg.WZ || 1
		kit.start(cfg.id, { px: cfg.px || 2 })
		const T = makeT([0, 0, 0], [S * WX, S, S * WZ])
		const H = T.sub([0, 22.8, 0], cfg.headScale || 1)
		const P = { T, H, cfg, bones: {}, M: {} }
		const M = P.M
		const B = cfg.build || {}
		const cw = B.chest ?? 7.6, ww = B.waist ?? 6.7, dp = B.depth ?? 4.2
		P.dims = { cw, ww, dp }

		// ---------------------------------------------------------------- materials
		const skin = cfg.skin || '#f1c9a3'
		M.skin = T.surf(() => skin, { noise: 0.02, rim: 0.08 })
		M.kosode = T.surf(L.cloth(cfg.kosode || '#1e1d26', { seed: 3 }), { noise: 0.03, rim: 0.1 })
		M.hakama = T.surf(L.pleats(cfg.hakama || '#1b1a22', { seed: 5, hem: (cfg.hakamaHem ?? 1.5) + 0.45 }), { noise: 0.03, rim: 0.1 })
		const hemY = (cfg.hakamaHem ?? (cfg.feet == 'geta' ? 2.6 : 1.5)) + 0.45
		M.pleat = T.surf((q) => {
			let c = L.cloth(cfg.hakama || '#1b1a22', { seed: 5 })(q)
			if (q.face == 'up' || q.face == 'down') return kit.scale(c, 0.7)
			if (q.i == 0) c = kit.scale(c, 0.62)
			else if (q.i == 1) c = kit.mix(c, '#a0a6ba', 0.12)
			if (q.y < hemY) c = kit.scale(c, 0.84)
			return c
		}, { noise: 0.03, rim: 0.04 })
		M.juban = T.surf(L.cloth(cfg.juban || '#efeee8', { seed: 9, dark: 0.12, light: 0.2, lightTo: '#ffffff' }), { noise: 0.02, rim: 0.05 })
		M.obi = T.surf((q) => {
			const c = L.cloth(cfg.obi || '#ecebe4', { seed: 4, dark: 0.15, lightTo: '#ffffff' })(q)
			return q.face != 'up' && q.face != 'down' && Math.abs(q.y - 13.95) < 0.18 ? kit.scale(c, 0.85) : c
		}, { noise: 0.02, rim: 0.12 })
		M.tabi = T.surf(() => cfg.tabi || '#f4f3ee', { noise: 0.02, rim: 0.1 })
		M.zori = T.surf((q) => (q.face == 'up' ? kit.mix('#cfb37a', '#b89a5e', kit.noise(q.x * 3, 0, q.z, 1, 2)) : '#6e5638'), { noise: 0.05, rim: 0.12 })
		M.strap = T.surf(() => cfg.strap || '#2a2228', { noise: 0, rim: 0 })
		M.hair = T.surf(L.hairFn(cfg.hair || '#24222a'), { noise: 0.03, rim: 0.1 })
		M.hairH = H.surf(L.hairFn(cfg.hair || '#24222a'), { noise: 0.03, rim: 0.1 })
		M.dark = kit.surface('#0b0a10', { noise: 0, rim: 0 })
		M.metal = kit.surface('#9aa2ae', { noise: 0.03, rim: 0.1 })
		M.gold = kit.surface('#c99a3a', { noise: 0.04, rim: 0.12 })

		// ---------------------------------------------------------------- bones
		const root = P.bones.root = T.bone('root', [0, 0, 0])
		const body = P.bones.body = T.bone('body', [0, 11.4, 0], root)

		// ---------------------------------------------------------------- legs
		const feetX = 2.15, footY = cfg.feet == 'geta' ? 1.55 : 0.45
		const hem = cfg.hakamaHem ?? (footY + 1.05)
		const flare = cfg.hakamaWidth ?? [5.0, 6.0]
		kit.sides((s, side) => {
			const leg = P.bones[`${side}_leg`] = T.bone(`${side}_leg`, [s * 1.9, 11.4, 0], root)
			L.tube(T, leg, `hakama_${side}`, M.pleat, { top: [s * 1.8, 12.6, 0], bottom: [s * 2.3, hem, 0.15], ht: [1.8, 2.1], hb: [flare[0] / 2, flare[1] / 2], inner: s })
			T.round(leg, 'thigh', [s * 1.8 - 1.7, 9.5, -1.95], [s * 1.8 + 1.7, 12.5, 1.95], M.hakama, { bevel: 0.4, axes: 'xz' })
			T.round(leg, 'ankle', [s * feetX - 0.85, footY + 0.4, -0.9], [s * feetX + 0.85, hem + 0.9, 0.85], M.tabi, { bevel: 0.3, axes: 'xz' })
			const fpaint = T.surf((q) => {
				const seam = s * (feetX - 0.38)
				if ((q.face == 'front' || q.face == 'up') && Math.abs(q.x - seam) < 0.15 && q.z < -1.5) return '#a9a8a2'
				return cfg.tabi || '#f4f3ee'
			}, { noise: 0.02, rim: 0.1 })
			const foot = cfg.footBone ? cfg.footBone(s, side, leg, T) : leg
			T.round(foot, 'foot', [s * feetX - 1.05, footY, -3.05], [s * feetX + 1.05, footY + 0.95, 1.05], fpaint, { bevel: [0.35, 0.3, 0.45] })
			if (cfg.feet == 'geta') {
				const wood = T.surf((q) => kit.mix('#8a6440', '#6e4c2e', kit.noise(q.x * 4, q.y, q.z * 0.6, 1.2, 4)), { noise: 0.05, rim: 0.12 })
				T.round(foot, 'geta', [s * feetX - 1.25, 1.05, -3.4], [s * feetX + 1.25, 1.55, 1.4], wood, { bevel: [0.25, 0.1, 0.35] })
				for (const z of [-2.5, 0.35]) T.box(foot, 'geta_tooth', [s * feetX - 1.15, 0, z], [s * feetX + 1.15, 1.08, z + 0.6], wood)
			} else if (cfg.feet == 'shoes') {
				// flat cloth shoes over the white socks
				const shoe = T.surf((q) => q.y < 0.3 ? '#3a3640' : '#141218', { noise: 0.03, rim: 0.12 })
				T.round(foot, 'shoe', [s * feetX - 1.15, 0, -3.25], [s * feetX + 1.15, 0.95, 1.2], shoe, { bevel: [0.35, 0.15, 0.45] })
			} else {
				T.round(foot, 'zori', [s * feetX - 1.2, 0, -3.35], [s * feetX + 1.2, 0.45, 1.3], M.zori, { bevel: [0.35, 0.1, 0.45] })
			}
			// the thong straps from the toe split to both sides of the foot
			const seam = s * (feetX - 0.38)
			if (cfg.feet != 'shoes') for (const a of [32, -32]) T.box(foot, 'strap', [seam - 0.12, footY + 0.85, -2.7], [seam + 0.12, footY + 1.1, -1.15], M.strap, { rot: [0, a, 0], pivot: [seam, footY + 0.95, -2.7] })
		})

		// ---------------------------------------------------------------- torso
		const ang = (cfg.neckline && cfg.neckline.angle) ?? 21, vy0 = (cfg.neckline && cfg.neckline.bottom) ?? 18.3
		const tan = Math.tan(ang * Math.PI / 180)
		P.vInside = (q) => (q.y - vy0) * tan - Math.abs(q.x)
		const bare = cfg.bareSide || 0 // +1: the gi is off the left shoulder, the left of the chest bare
		P.isBare = (q) => bare && q.y > 14.8 && q.x * bare > -0.9 + (22.7 - q.y) * 0.5
		M.torso = T.surf((q) => {
			if (P.isBare(q)) return cfg.chestPaint ? cfg.chestPaint(q, skin) : skin
			if (q.face == 'front' && q.y > vy0 + 0.6 && P.vInside(q) > 0.25) return cfg.chestPaint ? cfg.chestPaint(q, skin) : skin
			return L.cloth(cfg.kosode || '#1e1d26', { seed: 3 })(q)
		}, { noise: 0.03, rim: 0.1 })
		T.round(body, 'waist', [-(ww / 2 + 0.1), 10.9, -(dp / 2 + 0.12)], [ww / 2 + 0.1, 13.45, dp / 2 + 0.12], M.hakama, { bevel: 0.5 })
		T.round(body, 'obi', [-(ww / 2 + 0.25), 13.2, -(dp / 2 + 0.3)], [ww / 2 + 0.25, 14.75, dp / 2 + 0.3], M.obi, { bevel: [0.35, 0.2, 0.35] })
		T.round(body, 'hakama_tie', [-0.85, 12.5, -(dp / 2 + 0.5)], [0.85, 13.35, -(dp / 2 + 0.15)], M.hakama, { bevel: 0.2 })
		if (cfg.koshiita !== false) T.box(body, 'koshiita', [-2.0, 12.5, dp / 2 + 0.2], [2.0, 14.6, dp / 2 + 0.55], M.hakama, { rot: [-6, 0, 0], pivot: [0, 12.5, dp / 2] })
		T.taper(body, 'torso', M.torso, { a: [0, 14.6, 0], b: [0, 21.9, 0], ra: [ww - 0.1, dp], rb: [cw, dp + 0.25], steps: 3, bevel: 0.7, curve: 0.18 })
		T.round(body, 'yoke', [-(cw / 2 - 0.05), 21.3, -(dp / 2 - 0.15)], [cw / 2 - 0.05, 22.7, dp / 2 + 0.05], bare ? M.torso : M.kosode, { bevel: [0.7, 0.5, 0.5] })
		T.round(body, 'neck', [-1.15, 22.2, -1.0], [1.15, 24.9, 1.3], M.skin, { bevel: 0.35, axes: 'xz' })
		// the collar: the white juban under-collar inside the black kosode lapel, crossing at the bottom of the V
		const lenV = (22.75 - vy0) / Math.cos(ang * Math.PI / 180)
		const zf = dp / 2 + 0.08
		kit.sides((s) => {
			if (s == bare) return
			const dz = s > 0 ? 0.06 : 0 // the left panel lies over the right one
			const piv = [0, vy0, -zf]
			T.box(body, 'juban_collar', [-s * 0.12, vy0, -(zf + 0.28 + dz)], [s * 0.42, vy0 + lenV, -(zf - 0.25)], M.juban, { rot: [0, 0, s * ang], pivot: piv })
			if (!cfg.noLapel) T.box(body, 'lapel', [s * 0.42, vy0 - 0.5, -(zf + 0.2 + dz)], [s * 1.05, vy0 + lenV, -(zf - 0.25)], M.kosode, { rot: [0, 0, s * ang], pivot: piv })
			T.box(body, 'collar_side', [s * 1.35, 22.35, -1.7], [s * 2.15, 23.25, 1.75], M.kosode, { rot: [0, 0, s * 10], pivot: [s * 1.7, 22.4, 0] })
		})
		T.box(body, 'collar_back', [-1.9, 22.3, 1.15], [1.9, 23.45, 1.95], T.surf((q) => q.y > 23.1 ? '#efeee8' : (cfg.kosode || '#1e1d26'), { noise: 0.02, rim: 0 }))

		// ---------------------------------------------------------------- arms
		kit.sides((s, side) => {
			const arms = typeof cfg.arms == 'object' ? cfg.arms[side] : (cfg.arms || 'wide')
			const arm = P.bones[`${side}_arm`] = T.bone(`${side}_arm`, [s * 4.75, 20.9, 0], body)
			const reach = (cfg.reach && cfg.reach[side]) || 0
			const fore = P.bones[`${side}_forearm`] = T.bone(`${side}_forearm`, [s * 5.3, 17.0, 0], arm, reach ? [-reach, 0, 0] : undefined)
			if (arms == 'wide') {
				T.round(arm, 'shoulder', [s * 3.4, 19.4, -1.85], [s * 6.15, 23.05, 1.9], M.kosode, { bevel: [0.75, 0.75, 0.6] })
				const sb = (cfg.sleeve && cfg.sleeve.bottom) ?? 13.7
				const spaint = cfg.sleeve && cfg.sleeve.paint || T.surf((q) => {
					// the open cuff: dark inside, the white juban sleeve at the edge
					if (q.face == 'down') return Math.abs(q.x - s * 5.3) < 0.75 && q.z < 1.6 ? '#07060a' : (cfg.kosode || '#1e1d26')
					return L.cloth(cfg.kosode || '#1e1d26', { seed: 3, hem: sb + 0.35 })(q)
				}, { noise: 0.03, rim: 0.1 })
				T.round(arm, 'sleeve', [s * 4.05, sb, -2.85], [s * 6.55, 20.9, 3.05], spaint, { bevel: [0.35, 0.45, 0.75] })
				T.box(arm, 'sleeve_juban', [s * 4.3, sb - 0.2, -2.2], [s * 6.3, sb + 0.3, 1.2], M.juban, { hide: ['up'] })
			} else if (arms == 'short_wrapped') {
				T.round(arm, 'shoulder', [s * 3.3, 19.6, -2.0], [s * 6.3, 23.1, 2.0], M.kosode, { bevel: 0.75 })
				T.round(arm, 'sleeve', [s * 3.9, 17.3, -2.6], [s * 6.7, 21.0, 2.7], M.kosode, { bevel: [0.35, 0.4, 0.6] })
				T.taper(arm, 'upper', M.skin, { a: [s * 5.2, 19.0, 0], b: [s * 5.3, 16.8, 0], ra: [2.3, 2.4], rb: [2.1, 2.2], steps: 2, bevel: 0.4 })
			} else { // bare shoulder (and a long arm guard for 'bare_guard')
				T.ball(arm, 'shoulder', [s * 4.85, 21.7, 0], [1.25, 1.3, 1.25], M.skin, { slices: 3 })
				T.taper(arm, 'upper', M.skin, { a: [s * 5.0, 21.6, 0], b: [s * 5.25, 18.4, 0], ra: [2.0, 2.1], rb: [1.75, 1.85], steps: 2, bevel: 0.45 })
			}
			// forearm and hand
			const guard = arms == 'bare_guard', wrapped = arms == 'short_wrapped'
			const fpaint = guard ? T.surf(L.cloth(cfg.guard || '#17161c', { seed: 8 }), { noise: 0.03, rim: 0.12 })
				: wrapped ? T.surf((q) => ((q.y * 2.2 + q.z * 0.6 + (q.face == 'left' || q.face == 'right' ? 0 : q.x * 0.6)) % 1 + 1) % 1 < 0.22 ? '#a9a089' : '#d9d2bd', { noise: 0.03, rim: 0.1 })
				: M.skin
			if (guard) T.taper(fore, 'guard', fpaint, { a: [s * 5.25, 18.9, 0], b: [s * 5.45, 13.6, -0.1], ra: [2.05, 2.15], rb: [1.75, 1.85], steps: 3, bevel: 0.4, curve: 0.15 })
			else T.taper(fore, 'forearm', fpaint, { a: [s * 5.3, 17.2, 0], b: [s * 5.45, 13.3, -0.1], ra: [1.9, 1.95], rb: [1.55, 1.6], steps: 3, bevel: 0.35, curve: 0.12 })
			const hpaint = T.surf((q) => {
				if (guard && q.y > 12.2 && q.face != 'down') return cfg.guard || '#17161c'
				// knuckles and the gaps between the fingers
				if ((q.face == 'front' || q.face == 'down' || q.face == (s > 0 ? 'right' : 'left')) && q.y < 12.3) {
					if (q.face == 'front' && ((q.x * s * 2.4) % 1 + 1) % 1 < 0.2) return kit.scale(skin, 0.8)
				}
				return q.y < 11.5 ? kit.scale(skin, 0.94) : skin
			}, { noise: 0.02, rim: 0.12 })
			T.round(fore, 'hand', [s * 4.95, 11.15, -1.05], [s * 6.05, 13.35, 0.85], hpaint, { bevel: 0.3 })
			T.round(fore, 'thumb', [s * 4.6, 11.85, -1.35], [s * 5.2, 12.95, -0.55], M.skin, { bevel: 0.18, rot: [0, 0, s * -12], pivot: [s * 4.9, 12.9, -1] })
		})

		// ---------------------------------------------------------------- head
		const head = P.bones.head = T.bone('head', [0, 22.8, 0], body)
		L.face(P, head)
		return P
	}

	// ------------------------------------------------------------------------------------------- face
	/** Skull, face plate, jaw, ears, nose, brows and eyes on the head bone, with H (the head's transform). */
	L.face = function (P, head) {
		const H = P.H, cfg = P.cfg, f = cfg.face || {}
		const skin = cfg.skin || '#f1c9a3'
		const lips = cfg.lips || kit.mix(skin, '#7a3a34', 0.45)
		const facePaint = H.surf((q) => {
			let c = skin
			if (q.face == 'front' || q.face == 'down') {
				const ax = Math.abs(q.x)
				if (q.face == 'front' && q.y > 26.6 && q.y < 28.0 && ax > 0.4 && ax < 2.4) c = kit.scale(c, 0.94) // eye sockets
				if (f.blush && ax > 1.2 && ax < 2.5 && q.y > 25.0 && q.y < 26.2) c = kit.mix(c, '#e8908a', f.blush)
				if (f.stubble && (q.y < 24.45 || (ax > 1.5 && q.y < 25.3)) && kit.rand(Math.round(q.x * 8), Math.round(q.y * 8), 3, 2) < 0.4) c = kit.mix(c, f.stubble, 0.3)
				// mouth
				const m = f.mouth || 'plain'
				if (q.face == 'front' && m != 'none' && m != 'grin') {
					const w = f.mouthWidth ?? 0.85
					let my = 24.75
					if (m == 'frown') my -= Math.max(0, ax - 0.35) * 0.35
					if (m == 'smirk') my += (q.x < 0 ? Math.max(0, -q.x - 0.2) * 0.35 : 0)
					if (ax < w && Math.abs(q.y - my) < 0.16) c = lips
					else if (ax < w * 0.7 && q.y < my - 0.16 && q.y > my - 0.45) c = kit.scale(c, 0.95)
				}
				if (q.y < 24.0) c = kit.scale(c, 0.96)
			}
			if (f.marks) { const k = f.marks(q); if (k) c = k }
			return c
		}, { noise: 0.015, rim: 0 })
		P.M.face = facePaint
		// the back of the skull, the face plate with its rounded cheeks, and the jaw
		if (cfg.bald) H.ball(head, 'skull', [0, 27.15, 0.45], [3.3, 3.05, 3.05], facePaint, { slices: 6, flat: 0.3 })
		else H.round(head, 'skull', [-3.25, 24.45, -2.5], [3.25, 30.05, 3.35], facePaint, { bevel: 1.0 })
		H.round(head, 'face', [-2.95, 24.25, -3.4], [2.95, 29.15, -0.5], facePaint, { bevel: [0.75, 0.75, 0], axes: 'xy', px: 4 })
		H.round(head, 'jaw', [-2.05, 23.1, -3.15], [2.05, 24.6, 0.2], facePaint, { bevel: [0.6, 0.45, 0.5], px: 4 })
		H.round(head, 'chin', [-1.2, 22.95, -3.25], [1.2, 23.6, -1.6], facePaint, { bevel: 0.25, px: 4 })
		const eo = cfg.bald ? 0.35 : 0
		kit.sides((s) => H.round(head, 'ear', [s * (2.9 + eo), 25.55, -0.7], [s * (3.5 + eo), 27.45, 0.65], facePaint, { bevel: 0.2 }))
		const nose = f.nose || [0.38, 1.35, 0.55] // half width, length, how far it stands out
		H.box(head, 'nose', [-nose[0], 25.65, -3.4 - nose[2]], [nose[0], 25.65 + nose[1], -3.3], H.surf((q) => q.face == 'down' ? kit.scale(skin, 0.75) : q.face == 'front' ? kit.scale(skin, 1.03) : kit.scale(skin, 0.93), { noise: 0, rim: 0.05 }), { px: 4 })
		// eyes: a little relief in front of the face plate, painted at 4 pixels a unit
		const iris = cfg.iris || '#3b2a20', lash = cfg.lash || '#120e12'
		const eyes = f.eyes || 'open'
		kit.sides((s) => {
			const paint = H.surf((q) => {
				if (q.face != 'front') return q.face == 'up' ? lash : skin
				const top = q.j == 0, rows = q.h
				if (eyes == 'closed') return q.j == rows - 1 ? lash : skin
				if (eyes == 'half' && q.j == 0) return kit.scale(skin, 0.9)
				if ((eyes == 'half' && q.j == 1) || (eyes != 'half' && top)) return lash
				const d = (q.x - s * 1.18) * s // toward the outside of the face
				if (Math.abs(d) < 0.32) {
					if (q.j == (eyes == 'half' ? 2 : 1) && d < 0 && f.glint !== false) return { c: '#ffffff' }
					return Math.abs(d) < 0.14 && q.j > 1 ? kit.scale(iris, 0.45) : iris
				}
				return d > 0.55 ? '#d9d4cc' : '#f3f0ea'
			}, { noise: 0, rim: 0 })
			const h = eyes == 'closed' ? 0.3 : eyes == 'narrow' ? 0.55 : eyes == 'half' ? 0.8 : 0.8
			H.box(head, 'eye', [s * 0.55, 27.0, -3.52], [s * 2.05, 27.0 + h, -3.32], paint, { px: 4, hide: ['back'] })
			// brows: + tilts the inner end down (a scowl), - the outer end down
			const tilt = f.brows ?? 4, bw = f.browSize || [1.85, 0.42]
			const by = f.browY ?? 27.95
			H.box(head, 'brow', [s * 0.4, by, -3.62], [s * (0.4 + bw[0]), by + bw[1], -3.3], H.surf(() => cfg.brow || cfg.hair || '#24222a', { noise: 0.05, rim: 0 }),
				{ rot: [0, 0, -s * tilt], pivot: [s * 1.3, by + 0.2, -3.45], px: 4, hide: ['back'] })
		})
		return head
	}

	// ------------------------------------------------------------------------------------------- hair
	/** The mass of hair over the skull (leaves the face, the ears and the nape free). */
	L.hairCap = function (P, head, o = {}) {
		const H = P.H, paint = o.paint || P.M.hairH
		const top = o.top ?? 30.6, front = o.front ?? -3.05
		H.round(head, 'hair_cap', [-3.55, o.bottom ?? 26.3, front], [3.55, top, 3.7], paint, { bevel: o.bevel ?? 1.15 })
		return head
	}
	/** A lock of hair: kit.arc on the head transform with hair paint. */
	L.lock = function (P, bone, name, o) { return P.H.arc(bone, name, o.paint || P.M.hairH, o) }
	/**
	 * A lock that leaves the head in any direction: a small bone at the head centre turned by yaw (degrees about Y,
	 * + toward the mob's right) carrying an arc in its own YZ plane that starts at the back of the skull.
	 *   yaw, elev (0 = straight back, 90 = straight up), r (start distance from the centre), y (height of the centre)
	 */
	L.spike = function (P, head, name, o) {
		const H = P.H, cy = o.cy ?? 27.6, cz = o.cz ?? 0.4
		const b = H.bone(name, [0, cy, cz], head, [0, o.yaw || 0, 0])
		const e = (o.elev ?? 30) * Math.PI / 180, r = o.r ?? 2.8
		const at = [o.x || 0, cy + Math.sin(e) * r, cz + Math.cos(e) * r]
		const end = H.arc(b, name, o.paint || P.M.hairH, { at, plane: 'yz', angle: -(90 - (o.elev ?? 30)), bend: o.bend ?? 0, count: o.count || 3, len: o.len || 1.4, size: o.size || [1.1, 1.1], size_end: o.size_end || [0.3, 0.3], overlap: o.overlap })
		return { bone: b, end }
	}

	// ------------------------------------------------------------------------------------------- haori
	/**
	 * A captain's white haori on the bones haori / haori_back / skirt_front_left / skirt_front_right.
	 *   kind 'long' (long sleeves on the arms), 'sleeveless', 'draped' (worn over the shoulders, empty sleeves
	 *   hanging behind the arms); hem: y of the hem; kanji: the division number; torn: ragged hem; colour; parent.
	 */
	L.haori = function (P, o) {
		const T = P.T, { cw, dp } = P.dims
		const colour = o.colour || '#f1f0ea', lining = o.lining || kit.mix(colour, '#000000', 0.15)
		const hw = cw / 2 + 0.35, hd = dp / 2 + 0.42, hem = o.hem ?? 3.0
		const torn = o.torn ? (q) => q.y < hem + 3.2 * Math.pow(kit.rand(Math.floor((q.x + q.z) * 1.6), 0, 7, 21), 1.5) : null
		const cl = { seed: 13, dark: 0.2, lightTo: o.lightTo || '#ffffff', light: o.light ?? 0.25 }
		const fabric = (extra) => T.surf((q) => {
			if (torn && torn(q)) return null
			if (extra) { const c = extra(q); if (c) return c }
			if (o.pattern) { const c = o.pattern(q); if (c) return c }
			let c = L.cloth(colour, cl)(q)
			if (q.y < hem + 0.45 && q.face != 'up' && !o.pattern) c = kit.mix(c, '#b9bcc8', 0.25)
			return c
		}, { noise: 0.02, rim: 0.08 })
		const plain = fabric()
		const inside = T.surf(() => lining, { noise: 0.02, rim: 0 })
		const back = fabric((q) => q.face == 'back' && o.kanji && L.kanji(o.kanji, q.x, q.y, 0, o.kanjiY ?? 19.0, o.kanjiCell ?? 0.5) ? '#121117' : null)
		const parent = o.parent || P.bones.body
		const ob = o.bones || {}
		const top = P.bones.haori = ob.top || T.bone('haori', [0, 22.8, 0], parent)
		// the shell over the torso: back, sides, open front panels, shoulders, and the collar band down the front
		T.box(top, 'haori_back', [-hw, 12.0, hd - 0.4], [hw, 23.0, hd], back)
		kit.sides((s) => {
			T.box(top, 'haori_side', [s * (hw - 0.4), 12.0, -hd + 0.4], [s * hw, 22.95, hd - 0.4], plain)
			T.box(top, 'haori_front', [s * 2.05, 12.0, -hd], [s * hw, 22.95, -hd + 0.4], plain)
			T.round(top, 'haori_shoulder', [s * 1.6, 22.55, -hd], [s * (hw + 0.05), 23.35, hd], plain, { bevel: [0, 0.3, 0.3], axes: 'yz' })
			T.box(top, 'haori_collar', [s * 1.85, 11.95, -(hd + 0.18)], [s * 2.6, 23.4, -(hd - 0.15)], plain, { rot: [0, 0, s * 2], pivot: [s * 2.2, 12, -hd] })
		})
		T.box(top, 'haori_collar_back', [-2.0, 22.55, 0.9], [2.0, 23.75, hd - 0.05], plain)
		// skirts: they flare out and away from the legs
		const back_bone = P.bones.haori_back = ob.back || T.bone('haori_back', [0, 11.97, 3.2775], top)
		const len = 12.1 - hem, tilt = o.tilt ?? 8
		T.box(back_bone, 'skirt_back', [-2.8, hem, hd - 0.42], [2.8, 12.1, hd - 0.02], fabric(), { rot: [tilt, 0, 0], pivot: [0, 12.1, hd] })
		kit.sides((s) => T.box(back_bone, 'skirt_back_side', [s * 2.6, hem + 0.2, hd - 0.5], [s * (hw + 0.45), 12.1, hd - 0.1], fabric(), { rot: [tilt, 0, -s * 6], pivot: [s * 2.6, 12.1, hd] }))
		kit.sides((s, side) => {
			const fb = P.bones[`skirt_front_${side}`] = ob.front ? ob.front(s, side) : T.bone(`skirt_front_${side}`, [s * 2.85, 11.97, -3.8], top)
			T.box(fb, 'skirt_front', [s * 2.0, hem + 0.2, -hd], [s * (hw + 0.45), 12.1, -hd + 0.4], fabric(), { rot: [-tilt, 0, -s * 5], pivot: [s * 2.0, 12.1, -hd] })
			T.box(fb, 'skirt_collar', [s * 1.9, hem + 0.2, -(hd + 0.15)], [s * 2.6, 12.1, -(hd - 0.15)], fabric(), { rot: [-tilt, 0, -s * 5], pivot: [s * 2.0, 12.1, -hd] })
		})
		// sleeves
		if (o.kind == 'long' || o.kind == 'short') {
			kit.sides((s, side) => {
				const arm = ob.sleeve ? ob.sleeve(s, side) : P.bones[`${side}_arm`]
				T.round(arm, 'haori_shoulder_cap', [s * 3.3, 19.3, -2.0], [s * 6.35, 23.25, 2.05], plain, { bevel: [0.8, 0.8, 0.65] })
				const sb = o.sleeveBottom ?? (o.kind == 'short' ? 17.6 : 14.4)
				T.round(arm, 'haori_sleeve', [s * 3.9, sb, -3.15], [s * 6.75, 21.0, 3.3], T.surf((q) => {
					if (torn && q.face != 'up' && q.y < sb + 1.8 * Math.pow(kit.rand(Math.floor((q.x + q.z) * 1.8), 3, 7, 23), 1.3)) return null
					if (q.face == 'down') return Math.abs(q.x - s * 5.3) < 0.8 && q.z < 1.8 ? '#07060a' : lining
					if (o.pattern) { const c = o.pattern(q); if (c) return c }
					return L.cloth(colour, { ...cl, seed: 14, hem: sb + 0.35 })(q)
				}, { noise: 0.02, rim: 0.08 }), { bevel: [0.35, 0.45, 0.8] })
			})
		} else if (o.kind == 'draped') {
			// the empty sleeves hang from the shoulders behind the arms
			kit.sides((s) => {
				T.round(top, 'haori_shoulder_cap', [s * 3.2, 21.1, -1.9], [s * 6.5, 23.45, 2.3], plain, { bevel: [0.7, 0.7, 0.7] })
				T.round(top, 'haori_sleeve', [s * 4.6, 12.4, 0.4], [s * 7.15, 22.2, 4.1], T.surf((q) => q.face == 'down' ? lining : L.cloth(colour, { seed: 15, dark: 0.2, lightTo: '#ffffff', light: 0.25, hem: 12.9 })(q), { noise: 0.02, rim: 0.08 }),
					{ bevel: [0.35, 0.5, 0.8], rot: [-6, 0, -s * 4], pivot: [s * 5.5, 22.2, 1.5] })
			})
		} else {
			// sleeveless: a finished edge at the shoulder
			kit.sides((s) => T.round(top, 'haori_armhole', [s * (hw - 0.55), 19.0, -hd - 0.05], [s * (hw + 0.12), 23.2, hd + 0.05], plain, { bevel: [0.15, 0.3, 0.3], axes: 'yz' }))
		}
		return top
	}

	// ------------------------------------------------------------------------------------------- swords
	/**
	 * A katana lying along Z with the edge down, the pommel at z0 and the blade pointing toward -Z (forward).
	 *   x, y, z0      where the pommel is; grip, blade   lengths; bend  curve of the blade (degrees per segment)
	 *   wrap, base    colours of the grip's wrap and of the ray skin under it; guard 'round' | 'square' | 'star' | 'quatrefoil'
	 *   guardColour, bladeWidth, notched, edge (glow colour for a glowing edge), back (true: the blade points +Z)
	 */
	L.katana = function (P, bone, o) {
		const T = P.T, d = o.back ? 1 : -1, x = o.x, y = o.y, z0 = o.z0
		const grip = o.grip ?? 4.0, wrap = o.wrap || '#1a1820', base = o.base || '#ecebe4'
		const gripPaint = T.surf((q) => {
			if (q.face == 'up' || q.face == 'down' || q.face == 'left' || q.face == 'right') {
				const u = q.z * 1.6, v = (q.face == 'up' || q.face == 'down') ? q.x * 1.6 : (q.y - y) * 1.6
				const m1 = ((u + v) % 1 + 1) % 1, m2 = ((u - v) % 1 + 1) % 1
				return m1 < 0.3 || m2 < 0.3 ? wrap : base
			}
			return wrap
		}, { noise: 0.03, rim: 0.05 })
		const za = z0, zg = z0 + d * grip
		T.round(bone, 'kashira', [x - 0.5, y - 0.55, za - d * 0.05], [x + 0.5, y + 0.55, za + d * 0.35], P.M.dark, { bevel: 0.15, px: 4 })
		T.box(bone, 'tsuka', [x - 0.42, y - 0.48, za + d * 0.3], [x + 0.42, y + 0.48, zg], gripPaint, { px: 4 })
		const gc = o.guardColour || '#2a2a30'
		const gpaint = kit.surface(gc, { noise: 0.05, rim: 0.15 })
		if (o.guard == 'star') {
			// four points: a cross of tapering arms
			T.box(bone, 'tsuba', [x - 0.55, y - 0.55, zg], [x + 0.55, y + 0.55, zg + d * 0.4], gpaint)
			for (const [ax, ay] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) T.box(bone, 'tsuba_point', [x + ax * 0.5 - (ax ? 0 : 0.3) - (ax < 0 ? 0.9 : 0), y + ay * 0.5 - (ay ? 0 : 0.3) - (ay < 0 ? 0.9 : 0), zg + d * 0.05], [x + ax * 0.5 + (ax ? 0 : 0.3) + (ax > 0 ? 0.9 : 0), y + ay * 0.5 + (ay ? 0 : 0.3) + (ay > 0 ? 0.9 : 0), zg + d * 0.35], gpaint)
		} else if (o.guard == 'square') {
			T.round(bone, 'tsuba', [x - 1.05, y - 1.1, zg], [x + 1.05, y + 1.1, zg + d * 0.4], gpaint, { bevel: [0.25, 0.25, 0], axes: 'xy' })
		} else if (o.guard == 'quatrefoil') {
			T.round(bone, 'tsuba', [x - 1.2, y - 0.8, zg], [x + 1.2, y + 0.8, zg + d * 0.4], gpaint, { bevel: [0.3, 0.3, 0], axes: 'xy' })
			T.round(bone, 'tsuba', [x - 0.8, y - 1.2, zg + d * 0.02], [x + 0.8, y + 1.2, zg + d * 0.38], gpaint, { bevel: [0.3, 0.3, 0], axes: 'xy' })
		} else {
			T.round(bone, 'tsuba', [x - 1.15, y - 1.15, zg], [x + 1.15, y + 1.15, zg + d * 0.4], gpaint, { bevel: [0.45, 0.45, 0], axes: 'xy' })
		}
		T.box(bone, 'habaki', [x - 0.24, y - 0.6, zg + d * 0.4], [x + 0.24, y + 0.6, zg + d * 0.85], P.M.gold, { px: 4 })
		if (o.bladeLen) {
			const bw = o.bladeWidth || 1.0, n = o.segments || 5, seg = o.bladeLen / n
			const notch = o.notched
			const bpaint = kit.surface((p) => {
				if (p.face != 'left' && p.face != 'right') return '#c9ced8'
				const t = p.face == 'left' ? p.i / Math.max(1, p.w - 1) : (p.w - 1 - p.i) / Math.max(1, p.w - 1) // 0 edge .. 1 back
				if (notch && t < 0.3 && kit.rand(p.j, p.name.length, Math.round(p.y * 3), 5) < 0.18) return null
				if (t < 0.2) return o.edge ? { c: o.edge, glow: true } : '#f4f7fb'
				if (t < 0.42) return (p.j % 3 == 0) ? '#e4e9f0' : '#d8dee8'
				return t > 0.85 ? '#6c727e' : '#a8afbc'
			}, { noise: 0.02, rim: 0 })
			const start = [x, y - 0.05 + (o.bladeDrop || 0), zg + d * 0.85]
			const end = T.arc(bone, 'blade', bpaint, { at: start, plane: 'yz', angle: d < 0 ? 90 : -90, bend: d < 0 ? -(o.bend ?? 1.2) : (o.bend ?? 1.2), count: n, len: seg, size: [0.26, bw], size_end: [0.22, bw * 0.88], overlap: 0.05, px: 4 })
			T.arc(bone, 'kissaki', bpaint, { at: end.at, plane: 'yz', angle: end.angle + (d < 0 ? -6 : 6), count: 2, len: bw * 0.55, size: [0.2, bw * 0.7], size_end: [0.16, bw * 0.25], overlap: 0.05, px: 4 })
			return end
		}
	}
	/**
	 * A scabbard lying along Z from its mouth at z0 back (+Z) by len. x, y, colour, mouth colour, bend, cord colour.
	 */
	L.saya = function (P, bone, o) {
		const T = P.T, x = o.x, y = o.y
		const c = o.colour || '#18161c'
		const paint = T.surf((q) => {
			const n = kit.noise(q.x * 3, q.y * 3, q.z * 0.5, 1.5, 31)
			return kit.mix(c, kit.mix(c, '#ffffff', 0.25), n * 0.7)
		}, { noise: 0.02, rim: 0.12 })
		T.round(bone, 'koiguchi', [x - 0.55, y - 0.68, o.z0], [x + 0.55, y + 0.68, o.z0 + 0.5], o.mouth ? kit.surface(o.mouth, { noise: 0.03, rim: 0.12 }) : P.M.dark, { bevel: 0.15 })
		const n = o.segments || 4
		const end = T.arc(bone, 'saya', paint, { at: [x, y, o.z0 + 0.45], plane: 'yz', angle: -90, bend: o.bend ?? 1.2, count: n, len: o.len / n, size: [0.88, 1.15], size_end: [0.82, 1.0], overlap: 0.05 })
		T.arc(bone, 'kojiri', o.tip ? kit.surface(o.tip, { noise: 0.03, rim: 0.12 }) : P.M.dark, { at: end.at, plane: 'yz', angle: end.angle, count: 1, len: 0.5, size: [0.9, 1.05] })
		if (o.cord) T.box(bone, 'sageo', [x - 0.5, y - 0.2, o.z0 + 1.0], [x + 0.5, y + 0.2, o.z0 + 1.6], kit.surface(o.cord, { noise: 0.05, rim: 0 }), { inflate: 0.02 })
		return end
	}

	// ------------------------------------------------------------------------------------------- close-up
	/**
	 * A close-up sheet of one part (front, three-quarter, side and back) written to pictures/<id>/<name>.png.
	 * Call after kit.finish. y: height to look at (actual units), d: camera distance.
	 */
	L.closeup = async function (bb, id, o) {
		const fs = require('node:fs'), path = require('node:path')
		const y = o.y, d = o.d || 22, size = 420
		const views = [[0, -1], [-0.72, -0.72], [-1, 0], [0, 1]]
		const images = []
		for (const [vx, vz] of views) {
			const r = await bb.render({ width: size, height: size, fit: false, background: '#8f97a6',
				camera: { position: [vx * d, y + d * 0.12, vz * d], target: [0, y, 0], projection: 'perspective', fov: 30 } })
			images.push(await bb.toImage(r.png))
		}
		const sheet = document.createElement('canvas')
		sheet.width = size * images.length; sheet.height = size
		const ctx = sheet.getContext('2d')
		images.forEach((im, k) => ctx.drawImage(im, k * size, 0))
		fs.writeFileSync(path.join(kit.ROOT, 'pictures', id, `${o.name || 'face'}.png`), Buffer.from(sheet.toDataURL().split(',')[1], 'base64'))
	}

	return L
}
