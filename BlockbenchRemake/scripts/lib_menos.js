// Shared code for the Menos-class remakes (gillian, forest_gillian, evolving_gillian, hooleer, runuganga).
//
//   const lib = require(path.resolve('BlockbenchRemake/scripts/lib_menos.js'))(kit)
//
// sk(S): a scaled view of kit. Every length handed to it is multiplied by S, so a variant can be built in the
//   Gillian's own units and come out at its own size (forest 0.95, evolving 1.05). Paint functions still see the
//   scaled coordinates.
// ray(): a chain of boxes pointing in any direction (yaw about Y, pitch away from straight up), bending as it goes.
// band(): one ring of slanted panels round an ellipse: the way a cloak, a blob or a dune is built here.
// buildGillian(): the shared Menos Grande body (cloak, arms, hands, feet, spike collar, black hood); the caller adds
//   the mask and anything special.
module.exports = function (kit) {
	const D = Math.PI / 180
	const lib = {}

	// ------------------------------------------------------------------------------------------- scaling
	lib.sk = function (S) {
		const v = (a) => a.map(n => n * S)
		const n = (x) => typeof x == 'number' ? x * S : Array.isArray(x) ? v(x) : x
		const opt = (o = {}) => {
			const r = { ...o }
			if (o.pivot) r.pivot = v(o.pivot)
			if (o.inflate) r.inflate = o.inflate * S
			if (o.bevel !== undefined) r.bevel = n(o.bevel)
			return r
		}
		const s = { S }
		s.bone = (name, pivot, parent, rot) => kit.bone(name, v(pivot), parent, rot)
		s.locator = (name, bone, at) => kit.locator(name, bone, v(at))
		s.box = (bone, name, lo, hi, paint, o) => kit.box(bone, name, v(lo), v(hi), paint, opt(o))
		s.round = (bone, name, lo, hi, paint, o) => kit.round(bone, name, v(lo), v(hi), paint, opt(o))
		s.ball = (bone, name, c, r, paint, o) => kit.ball(bone, name, v(c), v(r), paint, opt(o))
		s.taper = (bone, name, paint, o) => kit.taper(bone, name, paint, { ...opt(o), a: v(o.a), b: v(o.b), ra: v(o.ra), rb: v(o.rb), curve: (o.curve || 0) * S })
		s.arc = (bone, name, paint, o) => {
			const r = kit.arc(bone, name, paint, { ...opt(o), at: v(o.at), size: v(o.size), size_end: o.size_end && v(o.size_end), len: typeof o.len == 'function' ? (k) => o.len(k) * S : o.len * S })
			return { at: r.at.map(x => x / S), angle: r.angle }
		}
		s.ray = (bone, name, paint, o) => lib.ray(bone, name, paint, { ...o, S })
		s.limb = (bone, name, paint, o) => lib.limb(bone, name, paint, { ...o, S })
		s.band = (bone, name, paint, o) => lib.band(bone, name, paint, { ...o, S })
		return s
	}

	// ------------------------------------------------------------------------------------------- shapes
	/** Unit direction of a part turned by pitch (0 up, 90 to the front, 180 down) then yaw (> 0 toward the right). */
	lib.dir = (pitch, yaw) => [-Math.sin(pitch * D) * Math.sin(yaw * D), Math.cos(pitch * D), -Math.sin(pitch * D) * Math.cos(yaw * D)]

	/**
	 * A tapering chain of boxes from `at`, first pointing (pitch, yaw), each further box turned by bend (added to
	 * pitch) and twist (added to yaw). len: per box (number or k => n); size [a, b] at the start, size_end at the tip.
	 * Returns {at, pitch, yaw} of the tip.
	 */
	lib.ray = function (bone, name, paint, o) {
		const S = o.S || 1
		let at = o.at.map(x => x * S), pitch = o.pitch, yaw = o.yaw || 0
		const n = o.count, end = o.size_end || o.size
		for (let k = 0; k < n; k++) {
			const t = n > 1 ? k / (n - 1) : 0
			const a = (o.size[0] + (end[0] - o.size[0]) * t) * S, b = (o.size[1] + (end[1] - o.size[1]) * t) * S
			const len = (typeof o.len == 'function' ? o.len(k) : o.len) * S
			kit.box(bone, `${name}_${k}`, [at[0] - a / 2, at[1], at[2] - b / 2], [at[0] + a / 2, at[1] + len, at[2] + b / 2], paint,
				{ ...o, rot: [pitch, yaw, 0], pivot: at.slice(), inflate: o.inflate })
			const d = lib.dir(pitch, yaw), step = len - (o.overlap ?? 0.3) * Math.min(a, b)
			at = at.map((x, i) => x + d[i] * step)
			pitch += typeof o.bend == 'function' ? o.bend(k) : (o.bend || 0)
			yaw += o.twist || 0
		}
		return { at: at.map(x => x / S), pitch, yaw }
	}

	/**
	 * A straight limb from a to b made of `steps` turned, rounded sections (no stair steps on a slanted limb).
	 * ra, rb: [width, depth] at each end; bevel: edge cut; curve: bulge in the middle (units). Other options as box.
	 */
	lib.limb = function (bone, name, paint, o) {
		const S = o.S || 1, a = o.a.map(x => x * S), b = o.b.map(x => x * S)
		const d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], L = Math.hypot(...d)
		const pitch = Math.acos(d[1] / L) / D
		const yaw = Math.abs(Math.sin(pitch * D)) < 1e-6 ? 0 : Math.atan2(-d[0], -d[2]) / D
		const n = o.steps || 2, made = []
		for (let k = 0; k < n; k++) {
			const t = (k + 0.5) / n, bulge = (o.curve || 0) * S * Math.sin(Math.PI * t)
			const w = (o.ra[0] + (o.rb[0] - o.ra[0]) * t) * S + bulge, h = (o.ra[1] + (o.rb[1] - o.ra[1]) * t) * S + bulge
			const y0 = a[1] + L * k / n - (k ? 0.4 * S : 0), y1 = a[1] + L * (k + 1) / n
			made.push(...kit.round(bone, `${name}_${k}`, [a[0] - w / 2, y0, a[2] - h / 2], [a[0] + w / 2, y1, a[2] + h / 2], paint,
				{ ...o, bevel: (o.bevel ?? 1) * S, axes: 'xz', rot: [pitch, yaw, 0], pivot: a.slice() }))
		}
		return made
	}

	/**
	 * One ring of panels round an ellipse, from y0 to y1.
	 *   r0, r1   [rx, rz] at the bottom and the top;  c0, c1 [cx, cz] centre at the bottom and the top (default 0)
	 *   n        panels in the ring;  thick  panel thickness (inward);  ext  extra length at each end (overlap)
	 *   push     (k, angle) => units a panel stands out (folds), default 0
	 *   skip     (k, angle) => true to leave a panel out (a split in a cloak)
	 *   start    angle of the first panel's middle, degrees (0 = straight in front)
	 *   cut      (k) => [extra at the bottom, extra at the top] added to the panel length (ragged hems)
	 * The angle passed is the panel's direction from the centre: 0 front, 90 the mob's right (-X), 180 back.
	 */
	lib.band = function (bone, name, paint, o) {
		const S = o.S || 1, n = o.n, th = o.thick ?? 2.5, ext = o.ext ?? 0.8
		const c0 = o.c0 || [0, 0], c1 = o.c1 || c0
		const P = (t, r, c) => [c[0] - r[0] * Math.sin(t), c[1] - r[1] * Math.cos(t)]
		const made = []
		for (let k = 0; k < n; k++) {
			const mid = (o.start || 0) * D + 2 * Math.PI * k / n, ta = mid - Math.PI / n, tb = mid + Math.PI / n
			if (o.skip && o.skip(k, mid / D)) continue
			const push = o.push ? o.push(k, mid / D) : 0
			const b0 = P(ta, o.r0, c0), b1 = P(tb, o.r0, c0), t0 = P(ta, o.r1, c1), t1 = P(tb, o.r1, c1)
			const mb = [(b0[0] + b1[0]) / 2, (b0[1] + b1[1]) / 2], mt = [(t0[0] + t1[0]) / 2, (t0[1] + t1[1]) / 2]
			const dx = b1[0] - b0[0], dz = b1[1] - b0[1], dl = Math.hypot(dx, dz)
			// outward normal of the bottom segment (points away from the centre)
			let nx = -dz / dl, nz = dx / dl
			const cc = [mb[0] - c0[0], mb[1] - c0[1]]
			if (nx * cc[0] + nz * cc[1] < 0) { nx = -nx; nz = -nz }
			const yaw = Math.atan2(-nx, -nz) / D
			const w = Math.max(dl, Math.hypot(t1[0] - t0[0], t1[1] - t0[1])) * (o.widen ?? 1.12)
			const dn = (mt[0] - mb[0]) * nx + (mt[1] - mb[1]) * nz, dy = o.y1 - o.y0
			const tilt = Math.atan2(dn, dy) / D, L = Math.hypot(dn, dy)
			const [e0, e1] = o.cut ? o.cut(k) : [0, 0]
			const cx = (mb[0] + mt[0]) / 2 + nx * push, cz = (mb[1] + mt[1]) / 2 + nz * push, cy = (o.y0 + o.y1) / 2
			const lo = [cx - w / 2, cy - L / 2 - ext - e0, cz], hi = [cx + w / 2, cy + L / 2 + ext + e1, cz + th]
			made.push(kit.box(bone, `${name}_${k}`, lo.map(x => x * S), hi.map(x => x * S), paint,
				{ ...o, rot: [tilt, yaw, 0], pivot: [cx * S, cy * S, cz * S] }))
		}
		return made
	}

	// ------------------------------------------------------------------------------------------- materials
	/** Heavy cloth: each panel lighter in the middle and darker at its sides, so the panels read as folds. */
	lib.cloth = (base, o = {}) => kit.surface((p) => {
		if (p.face == 'back' && !o.solid) return kit.scale(base, 0.45)
		let f = 1
		if (p.face == 'front') { const u = Math.abs(2 * (p.i + 0.5) / p.w - 1); f *= 1.12 - 0.42 * u * u }
		f *= 0.9 + 0.2 * kit.noise(p.x, p.y * 0.25, p.z, 3, o.seed || 7)
		if (o.ground) f *= 0.75 + 0.25 * Math.min(1, p.y / o.ground)
		let c = kit.scale(base, f)
		if (o.tint) c = o.tint(p, c) || c
		return c
	}, { noise: 0.04, rim: 0.05, light: { up: 1.1, down: 0.6 } })
	lib.boneWhite = (base = '#ece7da', o = {}) => kit.surface((p) => kit.scale(base, 1 - 0.09 * kit.noise(p.x, p.y, p.z, 2.5, o.seed || 3)), { noise: 0.025, rim: 0.08, ...o })
	lib.flat = (c) => kit.surface(c, { noise: 0, rim: 0 })
	lib.glow = (c) => () => ({ c, glow: true })

	// ------------------------------------------------------------------------------------------- Gillian body
	/**
	 * The Menos Grande body shared by the three Gillians. Units are the Gillian's (160 high); o.S scales.
	 *   cloak       base colour of the cloak;  tint (p, c) => colour  for patterns
	 *   rx, rz, cz  (y) => half width, half depth and z centre of the cloak at height y (y 0 to 126)
	 *   top         height where the cloak closes into the shoulders (126)
	 *   skip        (y0, angle) => true to leave a cloak panel out
	 *   cut         hem raggedness
	 *   arm         {shoulder, elbow, wrist} points for the left arm (mirrored for the right)
	 *   head, jaw, cero   pivots
	 *   hood        {c, r} black hood behind the mask (head bone)
	 *   collar      {y, r, n, len, pitch}  spike ring (on the body)
	 * Returns {s, bones, paints}.
	 */
	lib.buildGillian = function (o) {
		const s = lib.sk(o.S || 1)
		const cloth = lib.cloth(o.cloak, { ground: 40, tint: o.tint, seed: 7 })
		const mass = lib.cloth(o.cloak, { tint: o.tint, seed: 7, solid: true })
		const lining = kit.surface(kit.scale(o.cloak, 0.35), { noise: 0.03, rim: 0 })
		const white = lib.boneWhite(o.white || '#ece7da')
		const limb = kit.surface((p) => kit.scale(o.limb || kit.scale(o.cloak, 0.8), 0.9 + 0.2 * kit.noise(p.x, p.y, p.z, 3, 4)), { noise: 0.04, rim: 0.12 })
		const nail = lib.boneWhite('#fbfaf4', { rim: 0.04 })
		// bandage wraps: grey seams running round the foot at a slant
		const bandage = kit.surface((p) => (((p.z * 0.8 + p.y * 1.6 + p.x * 0.3) % 3.2) + 3.2) % 3.2 < 0.5 ? '#b3ad9f' : kit.scale('#eee9dc', 1 - 0.08 * kit.noise(p.x, p.y, p.z, 2, 8)), { noise: 0.03, rim: 0.08 })
		const B = {}
		B.root = s.bone('root', [0, 0, 0])
		B.body = s.bone('body', [0, 84, 0], B.root)
		B.cloak_1 = s.bone('cloak_1', [0, 84, 0], B.root)
		B.cloak_2 = s.bone('cloak_2', [0, 42, 0], B.cloak_1)

		// ---- the cloak: rings of slanted panels, every other one standing out as a fold
		const rx = o.rx, rz = o.rz, cz = o.cz || (() => 0)
		const top = o.top || 126
		const levels = o.levels || [0, 14, 28, 42, 56, 70, 84, 98, 112, top]
		const n = o.panels || 16
		for (let b = 0; b < levels.length - 1; b++) {
			const y0 = levels[b], y1 = levels[b + 1], bone = y0 < 42 ? B.cloak_2 : y0 < 84 ? B.cloak_1 : B.body
			s.band(bone, `cloak_${b}`, cloth, {
				y0, y1, r0: [rx(y0), rz(y0)], r1: [rx(y1), rz(y1)], c0: [0, cz(y0)], c1: [0, cz(y1)], n, thick: 2.6, ext: 0.9,
				start: b % 2 ? 180 / n : 0,
				push: (k) => (k + b) % 2 ? 0.0 : 0.9 * (0.5 + 0.5 * (1 - y0 / top)),
				skip: o.skip ? (k, a) => o.skip(y0, a) : undefined,
				cut: b == 0 && o.cut ? o.cut : b == 0 ? (k) => [0, 0] : undefined,
			})
			// the inside, dark, so nothing shows through gaps between panels
			const ry = (y0 + y1) / 2
			// (a box inside an ellipse: corners at 0.7 of the radius stay inside)
			if (!(o.noLining && o.noLining(y0))) s.taper(bone, `lining_${b}`, lining, { a: [0, y0 + 0.5, cz(y0)], b: [0, y1, cz(y1)], ra: [rx(y0) * 1.3 - 3, rz(y0) * 1.3 - 3], rb: [rx(y1) * 1.3 - 3, rz(y1) * 1.3 - 3], steps: 1, hide: ['up', 'down'] })
		}
		// the hem's underside
		s.box(B.cloak_2, 'underside', [-rx(0) * 0.68, 0.6, cz(0) - rz(0) * 0.68], [rx(0) * 0.68, 1.2, cz(0) + rz(0) * 0.68], lining, { hide: ['up'] })
		// shoulders close the cloak
		s.ball(B.body, 'shoulders', [0, top - 1, cz(top)], [rx(top) + 0.8, 5, rz(top) + 0.6], mass, { slices: 4, flat: 0.45 })

		// ---- spike collar
		const col = o.collar || { y: 129, r: 11, n: 12, len: 4, count: 3, pitch: 62 }
		for (let k = 0; k < col.n; k++) {
			const a = 360 * k / col.n + (col.offset || 0)
			const len = col.len * (k % 2 ? 0.8 : 1)
			const at = [-col.r * Math.sin(a * D) * (col.sx || 1), col.y - (k % 2 ? 0.8 : 0), cz(top) - col.r * Math.cos(a * D) * (col.sz || 1)]
			s.ray(B.body, `spike_${k}`, white, { at, pitch: col.pitch + (k % 2 ? -8 : 0), yaw: a, count: k % 2 ? Math.max(2, col.count - 1) : col.count, len, size: [col.w || 4, col.w || 4], size_end: [0.8, 0.8], bend: -9, overlap: 0.5 })
		}
		// ring the spikes grow from
		s.band(B.body, 'collar', lib.boneWhite(o.white || '#ece7da', { rim: 0 }), { y0: col.y - 2.5, y1: col.y + 1.5, r0: [col.r * (col.sx || 1) + 1.2, col.r * (col.sz || 1) + 1.2], r1: [col.r * (col.sx || 1) - 0.5, col.r * (col.sz || 1) - 0.5], c0: [0, cz(top)], n: 12, thick: 2.5, ext: 0.2 })

		// ---- arms: thin, black, long; big white hands
		const arm = o.arm
		kit.sides((m, side) => {
			const X = (p) => [p[0] * m, p[1], p[2]]
			const upper = s.bone(`arm_${side}`, X(arm.pivot), B.body)
			s.ball(upper, 'shoulder', X(arm.shoulder), [4.2, 4.2, 4.6], mass, { slices: 2, flat: 0.5 })
			s.limb(upper, 'upper', limb, { a: X(arm.shoulder), b: X(arm.elbow), ra: [4.6, 4.6], rb: [3.6, 3.6], steps: 2, bevel: 0.9 })
			const lower = s.bone(`arm_${side}_lower`, X(arm.lowerPivot), upper)
			s.round(lower, 'elbow', X([arm.elbow[0] - 2.1, arm.elbow[1] - 2.1, arm.elbow[2] - 2.1]), X([arm.elbow[0] + 2.1, arm.elbow[1] + 2.1, arm.elbow[2] + 2.1]), limb, { bevel: 0.6, axes: 'xz' })
			s.limb(lower, 'forearm', limb, { a: X(arm.elbow), b: X(arm.wrist), ra: [3.6, 3.6], rb: [3.0, 3.0], steps: 2, bevel: 0.8 })
			// white hand: a long palm and four long fingers, curling in toward the cloak
			const w = arm.wrist, h = arm.hand || 1
			s.taper(lower, 'wrist', white, { a: X([w[0], w[1] + 1.5, w[2]]), b: X([w[0], w[1] - 1.5, w[2]]), ra: [3.4, 3.6], rb: [3.6, 4.6], steps: 1, bevel: 0.6 })
			s.round(lower, 'palm', X([w[0] - 1.6 * h, w[1] - 1.5, w[2] - 3.2 * h]), X([w[0] + 1.6 * h, w[1] - 8 * h, w[2] + 3.2 * h]), white, { bevel: [0.7, 1.4, 1.1] })
			for (let f = 0; f < 4; f++) {
				const z = w[2] - 2.4 * h + f * 1.6 * h
				const lf = [3.0, 3.5, 3.3, 2.6][f] * h
				const tip = s.ray(lower, `finger_${f}`, white, { at: X([w[0], w[1] - 7.4 * h, z]), pitch: 180 - (f - 1.5) * 4, yaw: m * 90, count: 2, len: lf * 1.25, size: [1.5 * h, 1.4 * h], size_end: [1.1 * h, 1.0 * h], bend: -12, overlap: 0.4 })
				// a long, sharp white nail
				s.ray(lower, `nail_${f}`, nail, { at: tip.at, pitch: tip.pitch, yaw: tip.yaw, count: 3, len: 1.6 * h, size: [1.0 * h, 0.9 * h], size_end: [0.25, 0.25], bend: -10, overlap: 0.3 })
			}
			const th = s.ray(lower, 'thumb', white, { at: X([w[0] - 0.6 * h, w[1] - 3 * h, w[2] - 3 * h]), pitch: 160, yaw: m * 60 + 0, count: 2, len: 2.6 * h, size: [1.5 * h, 1.5 * h], size_end: [1.1, 1.1], bend: -18 })
			s.ray(lower, 'thumb_nail', nail, { at: th.at, pitch: th.pitch, yaw: th.yaw, count: 2, len: 1.6 * h, size: [0.9 * h, 0.9 * h], size_end: [0.25, 0.25], bend: -12, overlap: 0.3 })
		})

		// ---- legs: hidden stubs, only the pointed white feet show under the hem
		kit.sides((m, side) => {
			const leg = s.bone(`leg_${side}`, [9 * m, 64, -2], B.root)
			const low = s.bone(`leg_${side}_lower`, [9 * m, 32, -2], leg)
			const fx = (o.foot && o.foot.x || 9) * m, fz = o.foot && o.foot.z || 0
			// large pointed feet wrapped in white bandages
			s.taper(low, 'foot', bandage, { axis: 'z', a: [fx, 4.0, -10 + fz], b: [fx, 2.0, -46 + fz], ra: [12, 8], rb: [3.4, 3.2], steps: 4, bevel: 1.2 })
			s.ray(low, 'toe', bandage, { at: [fx, 1.2, -45 + fz], pitch: 78, yaw: 0, count: 3, len: 2.8, size: [3.0, 2.6], size_end: [0.6, 0.6], bend: -16, overlap: 0.4 })
		})

		// ---- head and hood (the mask is the caller's)
		B.head = s.bone('head', o.head, B.body)
		B.jaw = s.bone('jaw', o.jaw, B.head)
		s.locator('cero_origin', B.jaw, o.cero)
		B.cero = s.bone('cero', o.cero, B.jaw)
		// the long tongue hanging out over the chin
		if (o.tongue) s.ray(B.jaw, 'tongue', kit.surface((p) => kit.mix('#6e1621', '#9a2d38', kit.noise(p.x, p.y, p.z, 2, 14)), { noise: 0.04, rim: 0.12 }), { at: o.tongue.at, pitch: o.tongue.pitch || 150, yaw: 0, count: o.tongue.count || 6, len: o.tongue.len || 2.8, size: o.tongue.size || [3.2, 1.0], size_end: [1.6, 0.7], bend: 6, overlap: 0.4 })
		if (o.hood) s.ball(B.head, 'hood', o.hood.c, o.hood.r, mass, { slices: o.hood.slices || 8, flat: 0.3 })
		return { s, B, paints: { cloth, mass, white, lining, limb } }
	}
	return lib
}
