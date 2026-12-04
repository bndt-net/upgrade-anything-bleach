// Nnoitra, Resurreccion Santa Teresa, remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\espada_nnoitra_released.js
//
// Following BlockbenchRemake/references.md: the very tall, thin sealed body (L.nnoitra in lib_arrancar.js: jacket
// open over the midriff, hakama in long curved-toe boots, rings on the wrists, black hair over the left side of
// the face, white eyepatch, grin of upper teeth), plus one extra pair of insect arms in pale carapace with clawed
// hands (on arm2_*; arm3_* stays empty), a mantis-limb scythe with a gold tassel in every hand, crescent-moon
// horns with the LEFT longer, a golden marking from the forehead down through the right eye, and white tendrils
// spiralling round the torso. Bones and pivots are the current model's, so its animations fit.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const L = require(path.resolve('BlockbenchRemake/scripts/lib_arrancar.js'))(kit)

kit.start('espada_nnoitra_released', { px: 2 })
const { B, F, n, SKIN } = L.nnoitra({ released: true })

// ---------------------------------------------------------------------------------------------- materials
const steel = kit.surface((p) => p.face == 'front' || p.face == 'back' || p.face == 'left' || p.face == 'right' ? kit.mix('#c8ced4', '#eef2f5', kit.noise(p.x, p.y, p.z, 2, 3)) : '#f4f8fa', { noise: 0.02, rim: 0.14 })
const gold = kit.surface('#d8b040', { noise: 0.04, rim: 0.15 })
const horn = L.bonePaint({ seed: 4 })

// ---------------------------------------------------------------------------------------------- arms
// one extra pair of insect arms (on arm2_*): pale carapace plates with dark joints and clawed
// hands. The rig's arm3_* bones are kept (the animations move them) but carry nothing: the reference has one pair.
const carapace = kit.surface((p) => (((p.y + 40) % 1.6) < 0.22) ? '#6d6a63' : kit.mix('#e9e4d6', '#c9c2b0', kit.noise(p.x, p.y, p.z, 1.5, 5)), { noise: 0.03, rim: 0.16 })
const claw = kit.surface('#2a2830', { noise: 0.03, rim: 0.05 })
const arms = { right: [B.right_arm], left: [B.left_arm] }
kit.sides((s, side) => {
	const y = 24.6, z = 2.6
	const bone = kit.bone(`arm2_${side}`, [s * F.armX, y, z], B.body, [13.6, 0, -s * 40])
	kit.bone(`arm3_${side}`, [s * F.armX, 22.8, 2.52], B.body, [19.2, 0, -s * 46])
	kit.taper(bone, 'root', carapace, { a: [s * 3.4, y + 0.2, z], b: [s * (F.armX + 0.2), y - 0.5, z], ra: [1.9, 2.0], rb: [2.3, 2.3], steps: 2, axis: 'x' })
	const wrist = L.arm(bone, s, { shoulder: y, armX: F.armX, armLen: 11.4, armIn: -0.55 }, { sleeve: carapace, shoulder: false, cuff: null, handPaint: carapace, fist: true, bevel: 0.4 })
	for (const t of [-0.5, 0.3]) kit.arc(bone, `claw_${t}`, claw, { at: [wrist[0], wrist[1] - 2.4, wrist[2] - 0.6 + t], plane: 'yz', angle: 160, bend: 30, count: 2, len: 0.6, size: [0.3, 0.3], size_end: [0.12, 0.12] })
	bone._wrist = wrist
	arms[side].push(bone)
})
// a mantis-limb scythe in each fist: a gold-bound haft, a long blade rising and hooking forward, a gold tassel
const tassel = kit.surface('#e0b93e', { noise: 0.05, rim: 0.1 })
function scythe(bone, s, wrist) {
	const [x, y, z] = wrist
	const at = [x - s * 0.05, y - 1.4, z - 0.2]
	kit.box(bone, 'haft', [at[0] - 0.3, at[1] - 0.3, at[2] - 1.9], [at[0] + 0.3, at[1] + 0.3, at[2] + 1.3], gold)
	const end = kit.arc(bone, 'blade', steel, { at: [at[0], at[1] + 0.2, at[2] - 1.8], plane: 'yz', angle: 14, bend: 27, count: 6, len: 1.45, size: [0.3, 1.5], size_end: [0.25, 0.35], overlap: 0.35 })
	for (let k = 0; k < 3; k++) kit.box(bone, `serration_${k}`, [at[0] - 0.12, at[1] + 1.2 + k * 1.1, at[2] - 1.2], [at[0] + 0.12, at[1] + 1.5 + k * 1.1, at[2] - 0.85], steel, { rot: [-30, 0, 0], pivot: [at[0], at[1] + 1.3 + k * 1.1, at[2] - 1.0] })
	kit.box(bone, 'tassel_knot', [at[0] - 0.35, at[1] - 0.35, at[2] + 1.25], [at[0] + 0.35, at[1] + 0.35, at[2] + 1.7], tassel)
	for (const t of [-0.15, 0.15]) kit.arc(bone, `tassel_${t}`, tassel, { at: [at[0] + t, at[1] - 0.2, at[2] + 1.5], plane: 'yz', angle: 175, count: 2, len: 0.8, size: [0.2, 0.2], size_end: [0.3, 0.3] })
	return end
}
kit.sides((s, side) => {
	scythe(B[`${side}_arm`], s, [s * (F.armX + 1.1 + F.armIn), F.shoulder - 8.3 * F.armLen / 10.5, -0.05])
	for (const bone of arms[side].slice(1)) scythe(bone, s, bone._wrist)
})

// ---------------------------------------------------------------------------------------------- horns
// a crescent moon of horn: each point leaves the temple, sweeps out and curls up and in; the LEFT (+X) is longer
kit.sides((s, side) => {
	const base = kit.bone(`horn_${side}`, [s * 1.9, n + 6.2, -0.6], B.head)
	kit.round(base, 'root', [s * 1.2, n + 5.6, -1.6], [s * 2.8, n + 7.0, 0.4], horn, { bevel: 0.35 })
	kit.arc(base, 'horn', horn, { at: [s * 2.3, n + 6.6, -0.6], plane: 'xy', angle: s * 62, bend: (k) => -s * (k < 2 ? 8 : 17), count: s > 0 ? 9 : 5, len: 1.55, size: [1.5, 1.3], size_end: [0.3, 0.35], overlap: 0.35 })
})
kit.round(B.head, 'horn_band', [-2.3, n + 5.75, -3.3], [2.3, n + 6.45, -2.6], horn, { bevel: 0.2 })

// ---------------------------------------------------------------------------------------------- tendrils
// white tendril-like growths spiralling round the torso: short segments laid on an ellipse, rising as they go
const tendril = kit.surface('#f3f1e9', { noise: 0.03, rim: 0.12 })
for (const [i, y0, a0, dir] of [[0, 18.6, -90, 1], [1, 22.0, -60, -1], [2, 25.2, -110, 1]]) {
	for (let k = 0; k < 9; k++) {
		const th = (a0 + dir * k * 32) * Math.PI / 180, rx = 4.3, rz = 3.1
		const x = rx * Math.cos(th), z = rz * Math.sin(th) + 0.1, y = y0 + k * 0.28
		const tx = -rx * Math.sin(th), tz = rz * Math.cos(th)
		const yaw = -Math.atan2(tz, tx) * 180 / Math.PI
		kit.box(B.body, `tendril_${i}_${k}`, [x - 0.85, y - 0.22, z - 0.22], [x + 0.85, y + 0.22, z + 0.22], tendril, { rot: [0, yaw, 0], pivot: [x, y, z] })
	}
}

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish()
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
