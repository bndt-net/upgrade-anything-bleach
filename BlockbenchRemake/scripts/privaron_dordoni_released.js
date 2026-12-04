// Dordoni, Resurreccion Giralda, remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\privaron_dordoni_released.js
//
// Matched to BlockbenchRemake/references.md: the same head (hair horns, moustache, goatee, earring) with longer
// horns on the forehead plate and the mask spreading down both sides to frame the face. A fitted white suit with a
// standing collar; layered bone-white shoulder armour with a large horn rising from each shoulder; armour that starts
// at the feet as huge boots (toe cap, knee guard, glowing vent ports up the back), runs up the outside of the thighs
// and juts out at the waist in two spikes. A spout on each boot pours out a whirlwind that spirals up and out,
// widening and twisting, and ends in a bird head of wind with a hooked beak, a glowing eye and a swept crest: the two
// cyclone birds. Bones and pivots are the current model's; horn_left / horn_right are new.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const L = require(path.resolve('BlockbenchRemake/scripts/lib_privaron.js'))(kit)

kit.start('privaron_dordoni_released', { px: 2 })

const P = L.dordoniSpec()
const suit = (p) => {
	// fitted suit: a black seam down the front, black piping at the sides
	if (p.face == 'front' && p.z < 0 && Math.abs(p.x) < 0.22) return L.C.black
	const n = kit.noise(p.x * 1.2 + p.z, p.y * 0.2, 0, 1.6, 13)
	return n > 0.66 ? '#d8d6cf' : '#ecebe5'
}
const me = L.person({ ...P, collar: 'stand', sleeves: 'fitted', legs: 'suit', legw: 3.1, bootsCover: true, torso: suit, sash: false })
L.dordoniHead(me.F, { ...P, frame: true }, 5)

// ---------------------------------------------------------------------------------------------- armour
const armour = kit.surface((p) => {
	const band = ((p.y * 1.0) % 1.6 + 1.6) % 1.6
	return band < 0.22 ? '#b9b3a4' : kit.mix('#f3efe4', '#ddd6c5', kit.noise(p.x, p.y, p.z, 2, 31) * 0.7)
}, { noise: 0.025, rim: 0.12 })
const vent = kit.surface((p) => p.face == 'back' && p.i > 0 && p.j > 0 && p.i < p.w - 1 && p.j < p.h - 1 ? { c: '#9fe6f0', glow: true } : null, { noise: 0, rim: 0 })
const ventPaint = (p) => vent(p) || armour(p)
// the leg armour juts out at the waist in two spikes
kit.sides((s) => {
	kit.box(me.body, 'hip_plate', [s * (me.ww - 0.4), P.hip - 0.6, -2.2], [s * (me.ww + 0.9), P.hip + 2.4, 2.0], armour, { rot: [0, 0, s * -10], pivot: [s * me.ww, P.hip + 2.4, 0] })
	kit.arc(me.body, 'waist_spike', armour, { at: [s * (me.ww + 0.3), P.hip + 1.6, -1.8], plane: 'yz', angle: 62, bend: -16, count: 3, len: 1.4, size: [1.5, 1.5], size_end: [0.3, 0.3] })
})

kit.sides((s, side) => {
	const arm = me.arms[side], Sx = me.Sx, Sy = me.Sy
	// three layered plates over the shoulder, smallest on top
	for (let k = 0; k < 3; k++) {
		const cx = s * (Sx + 0.75 - k * 0.2), y = Sy - 0.9 + k * 1.15, rx = 2.5 - k * 0.5, rz = 2.75 - k * 0.45
		kit.round(arm, `pauldron_${k}`, [cx - rx, y, -rz], [cx + rx, y + 1.25, rz], armour, { bevel: [0.6, 0.45, 0.6], rot: [0, 0, s * -14], pivot: [cx, y, 0] })
	}
	// a large horn rising from each shoulder, curving out and up
	kit.arc(arm, 'shoulder_horn', armour, { at: [s * (Sx + 1.0), Sy + 2.4, 0.2], plane: 'xy', angle: s * 40, bend: s * -16, count: 5, len: 1.5, size: [1.7, 1.7], size_end: [0.35, 0.35] })
	// armoured boots
	const leg = me.legs[side], lx = s * (me.Lx + 0.3)
	kit.taper(leg, 'boot', armour, { a: [lx, 8.0, 0.1], b: [lx, 1.2, 0.0], ra: [3.6, 3.8], rb: [4.4, 4.6], steps: 2, bevel: 0.7, curve: 0.3 })
	const footPaint = kit.surface((p) => p.y < 0.45 && p.face != 'up' ? '#2a2730' : armour(p), { noise: 0, rim: 0 })
	kit.round(leg, 'boot_foot', [lx - 2.1, 0, -4.2], [lx + 2.1, 2.4, 2.3], footPaint, { bevel: [0.6, 0.6, 0.8] })
	kit.round(leg, 'toe_cap', [lx - 1.6, 0.08, -5.0], [lx + 1.6, 1.8, -3.6], footPaint, { bevel: [0.5, 0.5, 0.4] })
	kit.round(leg, 'knee_guard', [lx - 1.7, 7.0, -2.6], [lx + 1.7, 10.0, -1.4], armour, { bevel: [0.45, 0.45, 0], axes: 'xy', rot: [-10, 0, 0], pivot: [lx, 8.5, -2.0] })
	// the armour runs on up the outside of the thigh to the waist
	kit.box(leg, 'thigh_plate', [lx + s * 0.9, 7.6, -1.5], [lx + s * 1.9, P.hip + 0.4, 1.5], armour, { rot: [0, 0, s * -3], pivot: [lx + s * 1.4, 8, 0] })
	// the spout on the boot that the cyclone pours out of
	kit.round(leg, 'spout', [lx + s * 0.5, 1.4, 1.4], [lx + s * 2.5, 3.4, 3.4], armour, { bevel: 0.35 })
	kit.box(leg, 'spout_mouth', [lx + s * 0.8, 3.35, 1.7], [lx + s * 2.2, 3.55, 3.1], kit.surface(() => ({ c: '#9fe6f0', glow: true }), { noise: 0, rim: 0 }), { hide: ['down'] })
	for (let k = 0; k < 3; k++) {
		kit.box(leg, `port_${k}`, [lx - 0.75, 2.3 + k * 1.8, 1.9 + k * 0.08], [lx + 0.75, 3.5 + k * 1.8, 2.7 + k * 0.08], ventPaint)
	}

	// ------------------------------------------------------------------------------------- the cyclone
	const cyc = kit.bone(`cyclone_${side}`, [s * 3.008, 3, 0.752], leg, [-6, 0, s * 10])
	const A = [s * 3.2, 2.4, 1.6], B = [s * 8.8, 20.6, 2.4]
	// wind: pale, with a darker helical streak and a thin glowing edge along it
	const wind = (seed) => kit.surface((p) => {
		const q = p.face == 'left' || p.face == 'right' ? p.z * s : p.face == 'front' ? -p.x : p.x
		const t = ((p.y * 0.8 + q * 0.7) % 1.9 + 1.9) % 1.9
		if (t < 0.45) return '#8cc5d3'
		if (t < 0.6) return { c: '#d6fbff', glow: true }
		const n = kit.noise(p.x, p.y, p.z, 1.6, seed)
		return n > 0.62 ? '#f4fbfc' : n < 0.32 ? '#bfe0e7' : '#dff1f4'
	}, { noise: 0.03, rim: 0.12 })
	const n = 8
	for (let k = 0; k < n; k++) {
		const t0 = k / n, t1 = (k + 1) / n, tm = (t0 + t1) / 2
		const c = A.map((v, i) => v + (B[i] - v) * (tm * (i == 0 ? (0.6 + 0.4 * tm) : 1)))
		c[0] += s * 0.7 * Math.sin(tm * Math.PI * 2); c[2] -= 1.0 * Math.sin(tm * Math.PI)
		const w = 1.6 + 2.2 * tm, h = (B[1] - A[1]) / n + 0.5
		kit.box(cyc, `whirl_${k}`, [c[0] - w / 2, c[1] - h / 2, c[2] - w / 2], [c[0] + w / 2, c[1] + h / 2, c[2] + w / 2], wind(k), { rot: [0, k * 24 * s, 0], pivot: c })
		// a ribbon of wind trailing off some turns
		if (k == 3) {
			const r = w / 2 - 0.1
			kit.arc(cyc, `gust_${k}`, wind(k + 50), { at: [c[0] - s * r, c[1] - h * 0.3, c[2]], plane: 'xz', angle: 180 - s * 20, bend: s * -32, count: 3, len: 1.3, size: [0.45, 0.5], size_end: [0.2, 0.25], overlap: 0.1 })
		}
	}
	// the bird head of wind, beak forward
	const hb = kit.bone(`cyclone_${side}_head`, [s * 8.836, 20.6, 2.256], cyc)
	const hx = s * 8.8, hy = 23.4, hz = 1.4
	kit.taper(hb, 'neck', wind(92), { a: [hx, 19.6, 2.4], b: [hx, 22.4, 1.8], ra: [3.6, 3.6], rb: [3.0, 3.2], steps: 2, bevel: 0.6 })
	kit.ball(hb, 'skull', [hx, hy, hz], [2.15, 2.2, 2.7], wind(91), { slices: 3, flat: 0.4 })
	const beak = kit.surface((p) => kit.mix('#f6efd6', '#cdbf96', kit.noise(p.x, p.y, p.z, 1, 4)), { noise: 0.03, rim: 0.12 })
	// a wedge of a beak with a hooked tip, and a shorter lower jaw
	kit.taper(hb, 'beak', beak, { axis: 'z', a: [hx, 23.9, hz - 1.9], b: [hx, 23.4, hz - 5.0], ra: [1.9, 1.5], rb: [0.6, 0.7], steps: 3 })
	kit.arc(hb, 'hook', beak, { at: [hx, 23.5, hz - 4.85], plane: 'yz', angle: 125, bend: 35, count: 2, len: 0.7, size: [0.6, 0.6], size_end: [0.3, 0.3], overlap: 0.2 })
	kit.taper(hb, 'jaw', beak, { axis: 'z', a: [hx, 22.55, hz - 1.9], b: [hx, 22.75, hz - 3.9], ra: [1.4, 0.7], rb: [0.5, 0.4], steps: 2 })
	kit.sides((e) => {
		kit.box(hb, 'brow', [hx + e * 1.0, 24.5, hz - 2.4], [hx + e * 2.1, 25.0, hz - 0.6], wind(97), { rot: [0, 0, e * -14], pivot: [hx + e * 1.5, 24.7, hz] })
		kit.box(hb, 'eye', [hx + e * 1.75, 23.6, hz - 1.7], [hx + e * 2.2, 24.4, hz - 0.6], kit.surface(() => ({ c: '#5ff0ff', glow: true }), { noise: 0, rim: 0 }))
	})
	for (let k = 0; k < 3; k++) {
		kit.arc(hb, `crest_${k}`, wind(95 + k), { at: [hx + (k - 1) * 0.7, 25.0, hz + 0.6], plane: 'yz', angle: -50 - k * 6, bend: -22, count: 2, len: 2.0 - k * 0.25, size: [0.75, 0.75], size_end: [0.25, 0.25] })
	}
})

const borrowed = kit.borrow()
const summary = await kit.finish()
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
