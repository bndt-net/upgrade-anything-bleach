// Bawabawa (mount), remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\bawabawa.js
//
// After BlockbenchRemake/references.md: a giant, EYELESS, snake-like worm. The mask is a simple plate on the head
// with a pair of horns; large pink lips and equally large teeth; a smooth, solid back and a segmented, lighter
// underside. Here: a thick worm lying on the sand, rising into a broad hump where the rider sits and tapering to a
// rounded tail; a rounded snake head with a white mask plate over the crown and two horns sweeping back, thick pink
// lips round a wide mouth with big square teeth in both jaws and a dark gullet behind.
// The rider's touch (the mod's own, kept simple): a teal blanket with one orange band held by a rope girth, and a
// rope bit through the mouth corners with reins running back along the neck.
// Bones, pivots and the rider locator are the mod's current model's, so its animations fit. The bones
// barbel_left/right and fin_left/right are kept empty: the reference has no barbels or fins, but the animations
// still name them.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const lib = require(path.resolve('BlockbenchRemake/scripts/lib_wildlife.js'))(kit)

kit.start('bawabawa', { px: 2 })

// ---------------------------------------------------------------------------------------------- the spine
// (z, centre y, width, height) at every joint, head to tail; the body lies on the sand and rises to the hump
const NODES = [
	[-17.0, 11.0, 14.0, 13.0],
	[-11.0, 11.4, 15.6, 15.2],
	[-5.5, 11.6, 18.6, 18.6],
	[0.0, 11.6, 21.0, 20.0],
	[5.5, 11.0, 19.6, 18.6],
	[11.0, 9.2, 16.6, 15.4],
	[16.5, 7.2, 13.4, 12.8],
	[21.5, 5.7, 11.0, 10.4],
	[26.0, 4.7, 8.8, 8.2],
	[30.0, 4.2, 6.6, 6.2],
	[33.6, 4.6, 4.4, 4.0],
]
const at = (z, k) => {
	if (z <= NODES[0][0]) return NODES[0][k]
	for (let i = 1; i < NODES.length; i++) if (z <= NODES[i][0]) {
		const a = NODES[i - 1], b = NODES[i], t = (z - a[0]) / (b[0] - a[0])
		return a[k] + (b[k] - a[k]) * t
	}
	return NODES[NODES.length - 1][k]
}
// where a point sits within its segment: 0 at a joint, 1 in the middle
const segPhase = (z) => {
	for (let i = 1; i < NODES.length; i++) if (z <= NODES[i][0]) return Math.sin(Math.PI * (z - NODES[i - 1][0]) / (NODES[i][0] - NODES[i - 1][0]))
	return 0
}

// ---------------------------------------------------------------------------------------------- materials
const SAND = '#c9ad7e', UNDER = '#efe3c4', SEAM = '#cdbb94'
const hide = kit.surface((p) => {
	const cy = at(p.z, 1), hh = at(p.z, 3) / 2
	const v = (p.y - cy) / hh
	// the underside: lighter, in plates with a seam every two units
	if (v < -0.38 && p.face != 'up') return (((p.z + 60) % 2.0) < 0.35) ? SEAM : UNDER
	if (v < -0.25) return kit.mix(SAND, UNDER, 0.5)
	// the back: smooth and solid, only a soft mottling
	return kit.mix(SAND, '#b89b6c', kit.noise(p.x, p.y, p.z, 3, 9) * 0.6)
}, { noise: 0.03, rim: 0, shade: (p) => 0.88 + 0.12 * Math.min(1, Math.max(0, p.y / 14)) })
const mask = kit.surface((p) => kit.mix('#f3efe5', '#dcd5c6', kit.noise(p.x, p.y, p.z, 2.5, 5) * 0.7), { noise: 0.03, rim: 0.08 })
const horn = kit.surface((p) => kit.mix('#ece4d2', '#cfc4ab', kit.noise(p.x, p.y, p.z, 1.2, 6)), { noise: 0.03, rim: 0.06 })
const lips = kit.surface((p) => kit.mix('#e88d9c', '#d67384', kit.noise(p.x, p.y, p.z, 1.5, 2)), { noise: 0.03, rim: 0.1 })
const teeth = kit.surface('#faf6ec', { noise: 0.02, rim: 0.06 })
const gullet = kit.surface((p) => p.face == 'front' ? '#3a1416' : '#250c0e', { noise: 0.04, rim: 0 })
const TEAL = '#2b7f86', ORANGE = '#e2783c'
const blanket = kit.surface((p) => (Math.abs(p.z) < 1.3 ? ORANGE : Math.abs(p.z) > 3.9 ? '#f1e4c6' : TEAL), { noise: 0.04, rim: 0.1 })
const rope = kit.surface((p) => ((Math.floor((p.x + p.y + p.z) * 2)) % 2 ? '#b0884e' : '#8f6a38'), { noise: 0.03, rim: 0 })
// ---------------------------------------------------------------------------------------------- body chain
const root = kit.bone('root', [0, 0, 0])
// a stretch of body between two joints, in sections; the back stays smooth (no bulges, no plates)
function segment(bone, name, i, o = {}) {
	const [z0] = NODES[i], [z1] = NODES[i + 1]
	const n = o.steps || 3, sections = []
	for (let k = 0; k < n; k++) {
		const a = z0 + (z1 - z0) * k / n, b = z0 + (z1 - z0) * (k + 1) / n, m = (a + b) / 2
		sections.push([a, b, at(m, 2) / 2, at(m, 3) / 2, at(m, 1)])
	}
	lib.body(bone, name, sections, hide, { ring: true })
	if (o.reins) for (let k = 0; k < n; k++) {
		const [a, b, rx, , y] = sections[k]
		kit.sides((s) => kit.box(bone, `${name}_rein_${k}_${s}`, [s * (rx - 0.2), y - 0.2, a], [s * (rx + 0.45), y + 0.5, b], rope))
	}
	return sections
}

const body = kit.bone('body', [0, 13.3, 0], root)
const bodySections = [...segment(body, 'hump_front', 2), ...segment(body, 'hump_back', 3)]
kit.bone('seat', [0, 24, 0], body)
kit.locator('rider', body, [0, 24, 0])

const neck1 = kit.bone('neck_1', [0, 12.8, -5.5], body)
segment(neck1, 'neck_1', 1, { reins: true })
const neck2 = kit.bone('neck_2', [0, 11.4, -11], neck1)
segment(neck2, 'neck_2', 0, { reins: true })
const tails = []
let parent = body
const TAIL_PIVOTS = [[12.7, 5.5], [10.6, 11], [8, 16.5], [6, 21.5], [4.7, 26], [4.5, 30]]
TAIL_PIVOTS.forEach(([y, z], k) => {
	const t = kit.bone(`tail_${k + 1}`, [0, y, z], parent)
	segment(t, `tail_${k + 1}`, 4 + k, { steps: k < 3 ? 3 : 2 })
	tails.push(t); parent = t
})
// a rounded tail tip
kit.ball(tails[5], 'tail_tip', [0, 4.6, 34.4], [2.0, 1.9, 1.4], hide, { axis: 'z', slices: 2, flat: 0.5 })

// ---------------------------------------------------------------------------------------------- blanket
// over the hump: a cloth that follows the body's twelve-sided section step by step, and a rope girth
{
	const under = bodySections.filter(s => s[1] > -4.6 && s[0] < 4.6)
	const rx = Math.max(...under.map(s => s[2])), ry = Math.max(...under.map(s => s[3])), cy = 11.6
	const top = cy + ry
	const drape = (name, out, z0, z1, paint, lowest) => {
		kit.box(body, `${name}_top`, [-(rx * 0.58 + out), top, z0], [rx * 0.58 + out, top + out, z1], paint)
		kit.sides((s) => {
			kit.box(body, `${name}_upper_${s}`, [s * (rx * 0.58 - 0.1), cy + ry * 0.84, z0], [s * (rx * 0.88 + out), top + out - 0.15, z1], paint)
			kit.box(body, `${name}_mid_${s}`, [s * (rx * 0.88 - 0.1), cy + ry * 0.56, z0], [s * (rx + out), cy + ry * 0.84 + out - 0.15, z1], paint)
			kit.box(body, `${name}_side_${s}`, [s * (rx - 0.1), lowest, z0], [s * (rx + out), cy + ry * 0.56 + 0.1, z1], paint)
		})
	}
	drape('blanket', 0.6, -4.4, 4.4, blanket, cy - ry * 0.1)
	drape('girth', 0.95, -0.45, 0.45, rope, cy - ry * 0.75)
}

// ---------------------------------------------------------------------------------------------- head
const head = kit.bone('head', [0, 9.8, -17], neck2)
// a rounded snake head, no eyes
const SKULL = { c: [0, 12.6, -24.5], r: [8.6, 5.4, 7.2], n: 6, flat: 0.4 }
kit.ball(head, 'skull', SKULL.c, SKULL.r, hide, { axis: 'z', slices: SKULL.n, flat: SKULL.flat })
// the mask: a plate over the crown that follows the skull's slices, and a pair of horns
for (let k = 0; k < SKULL.n - 1; k++) {
	const t0 = -1 + 2 * k / SKULL.n, t1 = -1 + 2 * (k + 1) / SKULL.n, tm = (t0 + t1) / 2
	const s = Math.sqrt(1 - tm * tm) * (1 - SKULL.flat) + SKULL.flat
	const top = SKULL.c[1] + SKULL.r[1] * s, hx = SKULL.r[0] * s
	const z0 = SKULL.c[2] + SKULL.r[2] * t0 - (k == 0 ? 0.35 : 0), z1 = SKULL.c[2] + SKULL.r[2] * t1
	kit.box(head, `mask_${k}`, [-(hx * 0.74), top - 0.4, z0], [hx * 0.74, top + 0.55, z1], mask)
	if (k == 0) kit.box(head, 'mask_brow', [-(hx * 0.74), top - 2.6, z0], [hx * 0.74, top - 0.4, z0 + 0.6], mask)
}
kit.sides((s, side) => {
	kit.arc(head, `horn_${side}`, horn, { at: [s * 3.6, 17.6, -24.8], plane: 'yz', angle: -28, bend: -13, count: 5, len: 2.2, size: [1.7, 1.7], size_end: [0.5, 0.5] })
})
// thick pink lips round a wide mouth
kit.round(head, 'lip_front', [-7.0, 8.0, -33.2], [7.0, 10.0, -30.6], lips, { bevel: [1.2, 0.7, 0.7] })
kit.sides((s) => kit.round(head, `lip_side_${s}`, [s * 6.6, 8.1, -31.6], [s * 8.8, 9.9, -21.6], lips, { bevel: [0.6, 0.6, 0.8] }))
kit.box(head, 'gullet', [-6.8, 5.3, -31.2], [6.8, 8.2, -21.2], gullet)
// big square teeth, upper row hanging from the lip
for (let k = 0; k < 5; k++) {
	const x = -4.4 + k * 2.2
	kit.box(head, `tooth_up_${k}`, [x - 0.7, 6.2, -32.8], [x + 0.7, 8.1, -31.8], teeth)
}
kit.sides((s) => {
	for (const [k, z] of [[0, -29.6], [1, -27.0], [2, -24.4]]) kit.box(head, `tooth_up_side_${s}_${k}`, [s * 6.9, 6.4, z], [s * 7.9, 8.2, z + 1.3], teeth)
})

const jaw = kit.bone('jaw', [0, 6, -19.5], head)
kit.round(jaw, 'jaw', [-8.4, 2.4, -32.0], [8.4, 5.4, -19.6], hide, { bevel: [1.8, 1.0, 1.4] })
kit.round(jaw, 'lip_low_front', [-6.6, 3.6, -33.0], [6.6, 5.6, -30.6], lips, { bevel: [1.2, 0.7, 0.7] })
kit.sides((s) => kit.round(jaw, `lip_low_side_${s}`, [s * 6.4, 3.8, -31.4], [s * 8.6, 5.5, -22.0], lips, { bevel: [0.6, 0.5, 0.8] }))
for (let k = 0; k < 4; k++) {
	const x = -3.3 + k * 2.2
	kit.box(jaw, `tooth_low_${k}`, [x - 0.65, 5.5, -32.4], [x + 0.65, 7.2, -31.6], teeth)
}
kit.sides((s) => {
	for (const [k, z] of [[0, -28.3], [1, -25.7]]) kit.box(jaw, `tooth_low_side_${s}_${k}`, [s * 6.8, 5.4, z], [s * 7.7, 7.1, z + 1.2], teeth)
})

// rope bit through the mouth corners; the reins run back to the neck
kit.box(head, 'bit', [-9.2, 7.5, -23.0], [9.2, 8.1, -22.4], rope)
kit.sides((s) => {
	kit.box(head, `bit_ring_${s}`, [s * 8.8, 7.0, -23.2], [s * 9.4, 8.6, -22.2], rope)
	kit.box(head, `rein_head_${s}`, [s * 7.9, 7.6, -22.6], [s * 8.5, 8.2, -15.9], rope, { rot: [-30, 0, 0], pivot: [s * 8.2, 7.9, -22.6] })
})
// the mod's animations still move these bones; the reference creature has no barbels or fins
kit.sides((s, side) => {
	kit.bone(`barbel_${side}`, [s * 9.2, 9.0, -29.8], head)
	kit.bone(`fin_${side}`, [s * 9.2, 8.4, -19.2], head)
})
// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish({ poses: [['move.walk', 0.35], ['misc.sit', 2.0]] })
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
