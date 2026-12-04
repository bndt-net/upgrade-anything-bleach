// Starrk, Resurreccion Los Lobos, remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\espada_starrk_released.js
//
// Following BlockbenchRemake/references.md: a white jacket lined with grey fur (fur collar and fur along the open
// front and the hem of its tails) over a dark double-breasted vest; dark skin-tight trousers with grey knee-high
// fur leggings; grey fur armbands from elbow to wrist; two bandoliers crossing the chest; black gloves closed on
// two ornate pistols (gold-trimmed); a bone eyepiece with a flame pattern over the LEFT eye, joined to a mask
// piece round the back of the head and held by two chains. The jaw fragment on the neck, the hole on the sternum,
// the slouch, hair and face are L.starrk in lib_arrancar.js. Bones and pivots are the current model's (haori,
// haori_back, skirt_front_* under haori, pistol_*), so its animations fit.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const L = require(path.resolve('BlockbenchRemake/scripts/lib_arrancar.js'))(kit)

kit.start('espada_starrk_released', { px: 2 })
const { F, B, n, mask, fur } = L.starrk({ released: true })
const haori = kit.bone('haori', [0, 22.8, 0], B.body)
const back = kit.bone('haori_back', [0, 11.97, 3.28], haori)
const skirts = { right: kit.bone('skirt_front_right', [-2.85, 11.97, -3.8], haori), left: kit.bone('skirt_front_left', [2.85, 11.97, -3.8], haori) }

// ---------------------------------------------------------------------------------------------- materials
const COAT = '#f0efea'
const furDark = L.fur('#7e7a74', 9)
const leather = L.dark('#4a3626')
const brass = kit.surface('#c9a95a', { noise: 0.04, rim: 0.15 })

// ---------------------------------------------------------------------------------------------- the jacket
const base = L.prof(1.03, 1.02, 4.15)
const prof = (t) => { const [hw, hd, zc] = base(t); return [hw, hd, zc - 0.5 * t * t] }
const open = (y) => 1.7 + Math.max(0, y - 17) * 0.1
const coat = L.cloth(COAT, { seed: 61, crease: true })
L.shell(haori, 'jacket', coat, { y0: 11.9, y1: 22.5, steps: 4, prof, pad: 0.4, open })
const panel = (s) => L.cloth(COAT, { seed: 62 + s, crease: true })
kit.sides((s, side) => L.panel(skirts[side], 'tail', panel(s), { x0: s * 1.8, x1: s * 4.7, top: 12.3, bottom: 6.6, z: -3.15, thick: 0.45, flare: 0.7, drift: s * 0.4, zEnd: -0.15, steps: 2 }))
L.panel(back, 'tail_back', panel(3), { x0: -4.6, x1: 4.6, top: 12.3, bottom: 6.6, z: 3.25, thick: 0.45, flare: 1.2, zEnd: 0.4, steps: 2 })
kit.sides((s, side) => L.panel(back, `tail_side_${side}`, panel(4), { x0: s * 4.45, x1: s * 4.9, top: 12.3, bottom: 6.6, z: 0.4, thick: 5.4, flare: 0.3, drift: s * 0.4, steps: 2 }))
// grey fur lining showing along the open front and the hem
kit.sides((s, side) => {
	for (let i = 0; i < 4; i++) kit.ball(haori, `front_fur_${side}_${i}`, [s * (open(13 + i * 2.6) + 0.35), 13.0 + i * 2.6, -2.75 + i * -0.15], [0.55, 1.35, 0.5], i % 2 ? furDark : fur, { slices: 3, flat: 0.45 })
	for (let i = 0; i < 2; i++) kit.ball(skirts[side], `hem_fur_${i}`, [s * (2.5 + i * 1.6), 6.8, -3.3], [0.95, 0.6, 0.5], i % 2 ? furDark : fur, { slices: 3, flat: 0.4 })
	kit.ball(back, `hem_fur_side_${side}`, [s * 5.25, 6.8, 0.5], [0.5, 0.6, 2.8], fur, { slices: 3, flat: 0.4 })
})
for (let i = 0; i < 5; i++) kit.ball(back, `hem_fur_back_${i}`, [-4.0 + i * 2.0, 6.8, 3.85], [1.1, 0.6, 0.5], i % 2 ? furDark : fur, { slices: 3, flat: 0.4 })
// a fur collar, open at the front
for (let k = 0; k < 9; k++) {
	const a = (-50 + k * 35) * Math.PI / 180
	kit.ball(haori, `collar_fur_${k}`, [Math.cos(a) * 3.2, n - 0.5 + (k % 2) * 0.25, Math.sin(a) * 2.5 - 0.4], [1.35, 1.0, 1.3], k % 2 ? furDark : fur, { slices: 3, flat: 0.45 })
}
// two bandoliers crossing the chest, with brass cartridge pouches
kit.sides((s, side) => {
	const dz = s > 0 ? 0.1 : 0
	const strap = kit.bone(`bandolier_${side}`, [0, 17.0, -2.7], haori, [0, 0, s * 38])
	kit.box(strap, 'strap', [-0.45, 11.8, -3.15 - dz], [0.45, 22.2, -2.75 - dz], leather)
	for (let i = 0; i < 4; i++) kit.box(strap, `pouch_${i}`, [-0.35, 13.2 + i * 2.1, -3.45 - dz], [0.35, 14.3 + i * 2.1, -3.1 - dz], brass)
})

// ---------------------------------------------------------------------------------------------- eyepiece and mask
// a bone eyepiece over the LEFT eye (+X) with a flame pattern, joined to a band round the back of the head
const H = B.head
const flame = L.bonePaint({ seed: 9, pattern: (p) => {
	if (p.face != 'front' && p.face != 'left' && p.face != 'back') return undefined
	const u = p.face == 'left' ? p.z : p.x, v = p.y - n
	const k = Math.sin(u * 5.5) * 0.25 + Math.sin(u * 13) * 0.1
	return v > 4.3 + k && v < 4.55 + k ? '#2d2a30' : undefined
} })
kit.box(H, 'eyepiece_top', [0.15, n + 3.95, -3.38], [2.15, n + 4.9, -2.95], flame)
kit.box(H, 'eyepiece_bottom', [0.3, n + 2.95, -3.38], [1.85, n + 3.3, -2.95], mask)
kit.box(H, 'eyepiece_inner', [0.15, n + 3.3, -3.38], [0.35, n + 3.95, -2.95], mask)
kit.box(H, 'eyepiece_outer', [1.7, n + 3.0, -3.38], [2.15, n + 3.95, -2.95], mask)
kit.box(H, 'mask_side', [2.65, n + 3.6, -2.95], [3.15, n + 4.9, 2.95], flame)
kit.box(H, 'mask_back', [-3.1, n + 3.6, 2.95], [3.15, n + 4.9, 3.45], flame)
kit.box(H, 'mask_side_right', [-3.1, n + 3.6, 0.2], [-2.65, n + 4.9, 2.95], mask)
for (const [i, y] of [[0, 3.1], [1, 3.6]]) {
	for (let k = 0; k < 4; k++) kit.box(H, `chain_${i}_${k}`, [2.2 + k * 0.05, n + y - 0.12 - k * 0.12, -2.8 + k * 0.75], [2.4 + k * 0.05, n + y + 0.12 - k * 0.12, -2.25 + k * 0.75], L.flat('#8c8f96'))
}

// ---------------------------------------------------------------------------------------------- ornate pistols
const steel = kit.surface((p) => kit.mix('#aeb3bc', '#dfe3e8', kit.noise(p.x, p.y, p.z, 1.5, 2)), { noise: 0.03, rim: 0.14 })
const dark = kit.surface('#2a2a31', { noise: 0.04, rim: 0.12 })
kit.sides((s, side) => {
	const g = kit.bone(`pistol_${side}`, [s * 5.7, 12.35, -0.95], B[`${side}_arm`])
	const x = s * (F.armX + 1.1)
	kit.box(g, 'grip', [x - 0.35, 9.4, -0.85], [x + 0.35, 11.4, 0.1], dark, { rot: [-12, 0, 0], pivot: [x, 11.4, -0.4] })
	kit.box(g, 'grip_plate', [x - 0.4, 9.7, -0.7], [x + 0.4, 10.9, -0.05], brass, { rot: [-12, 0, 0], pivot: [x, 11.4, -0.4] })
	kit.round(g, 'frame', [x - 0.45, 11.2, -2.7], [x + 0.45, 12.5, 0.3], steel, { bevel: 0.15 })
	kit.round(g, 'cylinder', [x - 0.65, 11.35, -2.4], [x + 0.65, 12.55, -1.0], steel, { bevel: 0.25, axes: 'xy' })
	kit.box(g, 'cylinder_band', [x - 0.7, 11.75, -2.0], [x + 0.7, 12.15, -1.4], brass)
	kit.box(g, 'barrel', [x - 0.33, 11.7, -6.6], [x + 0.33, 12.35, -2.6], steel)
	kit.box(g, 'barrel_rib', [x - 0.15, 12.3, -6.4], [x + 0.15, 12.6, -2.8], brass)
	kit.box(g, 'muzzle', [x - 0.45, 11.62, -6.9], [x + 0.45, 12.43, -6.45], brass)
	kit.box(g, 'hammer', [x - 0.15, 12.4, 0.0], [x + 0.15, 13.2, 0.4], dark, { rot: [-25, 0, 0], pivot: [x, 12.4, 0.2] })
	kit.box(g, 'guard', [x - 0.12, 10.65, -1.95], [x + 0.12, 11.25, -1.75], brass)
	kit.box(g, 'guard_low', [x - 0.12, 10.55, -1.95], [x + 0.12, 10.75, -0.95], brass)
	kit.box(g, 'ring', [x - 0.1, 8.7, -0.8], [x + 0.1, 9.5, 0.05], brass)
})

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish()
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
