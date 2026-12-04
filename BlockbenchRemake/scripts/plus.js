// The Plus (a wandering human soul), remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\plus.js
//
// Design/HollowRoster.md: "passive wandering soul: pale, translucent-looking human with a broken chain on the
// chest". Not a Hollow: an ordinary person a little shorter than a player, drawn washed-out blue-grey like a
// ghost, in a loose untucked shirt with a collar, buttons and rolled cuffs, plain trousers with a belt, and
// shoes; short untidy hair and a tired, gentle face. The Chain of Fate is rooted in a socket in the middle of the
// chest and hangs in three real links (each a ring of four bars, turned alternately), the last one broken open.
// Bones and pivots are those of the mod's current model.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const lib = require(path.resolve('BlockbenchRemake/scripts/lib_vasto.js'))(kit)

kit.start('plus', { px: 2 })

// ---------------------------------------------------------------------------------------------- materials
// everything a little blue and washed out, lighter toward the head, as a ghost
const ghost = (p) => 0.9 + Math.min(0.14, p.y / 200)
const SKIN = '#d5dde4'
const skin = kit.surface(SKIN, { noise: 0.02, rim: 0.1, shade: ghost })
const shirt = kit.surface((p) => {
	// soft cloth creases running down
	const crease = kit.noise(p.x * 1.5, p.y * 0.4, p.z * 1.5, 1.3, 4)
	return crease > 0.68 ? '#9eabba' : crease < 0.28 ? '#c9d3de' : '#b7c3d0'
}, { noise: 0.03, rim: 0.1, shade: ghost })
const shirt_dk = kit.surface('#9aa6b5', { noise: 0.03, rim: 0.08, shade: ghost })
const trousers = kit.surface((p) => kit.noise(p.x * 1.5, p.y * 0.4, p.z * 1.5, 1.3, 7) > 0.66 ? '#5f6a7a' : '#717d8e', { noise: 0.03, rim: 0.1, shade: ghost })
const belt = kit.surface('#4b5361', { noise: 0.02, rim: 0.05 })
const shoe = kit.surface('#454c58', { noise: 0.03, rim: 0.1 })
const sole = kit.surface('#2e333c', { noise: 0.02, rim: 0 })
const hair = kit.surface((p) => kit.noise(p.x * 3, p.y * 1.5, p.z * 3, 1, 5) > 0.6 ? '#6c7686' : '#535c6b', { noise: 0.04, rim: 0.12 })
const metal = kit.surface((p) => kit.mix('#a3aab3', '#6c737d', kit.noise(p.x, p.y, p.z, 0.8, 3)), { noise: 0.05, rim: 0.12 })
const button = kit.surface('#e6ecf2', { noise: 0, rim: 0 })
const face = kit.surface((p) => {
	if (p.face != 'front') return SKIN
	for (const s of [-1, 1]) {
		const dx = p.x - s * 0.85, dy = p.y - 25.4
		// a calm eye: one row of white two pixels wide with a soft grey-blue iris on its inner pixel, a faint brow above
		if (Math.abs(dx) < 0.5 && dy >= -0.25 && dy < 0.25) return dx * s < 0 ? '#4b5a70' : '#eef2f6'
		if (Math.abs(dx) < 0.5 && dy >= 0.25 && dy < 0.5) return '#b4bec9'
		if (Math.abs(dx) < 0.75 && dy >= 0.75 && dy < 1.0) return '#7d8796'
	}
	if (Math.abs(p.x) < 0.5 && p.y > 23.75 && p.y < 24.2) return '#8d8fa0'
	return SKIN
}, { noise: 0.01, rim: 0.06, shade: ghost })

// ---------------------------------------------------------------------------------------------- bones
const root = kit.bone('root', [0, 0, 0])
const body = kit.bone('body', [0, 13.65, 0], root)

// ---------------------------------------------------------------------------------------------- legs
kit.sides((s, side) => {
	const thigh = kit.bone(`leg_${side}`, [s * 1.3716, 13.65, 0], root)
	kit.taper(thigh, 'thigh', trousers, { a: [s * 1.35, 14.0, 0], b: [s * 1.3, 7.4, -0.2], ra: [2.45, 2.7], rb: [2.05, 2.25], steps: 3, bevel: 0.45, curve: 0.15 })
	const shin = kit.bone(`leg_${side}_lower`, [s * 1.2884, 7.525, -0.2188], thigh)
	kit.taper(shin, 'shin', trousers, { a: [s * 1.3, 7.7, -0.2], b: [s * 1.3, 2.0, 0.0], ra: [2.05, 2.25], rb: [1.95, 2.1], steps: 3, bevel: 0.4 })
	kit.round(shin, 'hem', [s * 1.3 - 1.1, 1.1, -1.15], [s * 1.3 + 1.1, 2.3, 1.2], trousers, { bevel: 0.3, axes: 'xz' })
	// shoe: a rounded toe, a sole and a heel
	kit.round(shin, 'shoe', [s * 1.3 - 0.95, 0.35, -2.7], [s * 1.3 + 0.95, 1.6, 1.15], shoe, { bevel: [0.35, 0.3, 0.5] })
	kit.box(shin, 'sole', [s * 1.3 - 1.0, 0, -2.8], [s * 1.3 + 1.0, 0.4, 1.25], sole)
	kit.box(shin, 'lace', [s * 1.3 - 0.45, 1.55, -1.7], [s * 1.3 + 0.45, 1.7, -0.6], button, { rot: [-14, 0, 0], pivot: [s * 1.3, 1.6, -1.1] })
})

// ---------------------------------------------------------------------------------------------- torso
kit.round(body, 'hips', [-2.65, 12.4, -1.55], [2.65, 14.9, 1.6], trousers, { bevel: [0.6, 0.4, 0.5] })
kit.round(body, 'belt', [-2.72, 14.3, -1.62], [2.72, 14.9, 1.67], belt, { bevel: 0.2, axes: 'xz' })
// the shirt: a body that widens to the shoulders, its hem hanging loose over the belt
kit.taper(body, 'shirt', shirt, { a: [0, 14.6, 0], b: [0, 21.4, -0.05], ra: [5.1, 3.0], rb: [5.6, 3.1], steps: 3, bevel: 0.7, curve: 0.2 })
kit.round(body, 'shirt_hem', [-2.95, 13.6, -1.8], [2.95, 15.0, 1.85], shirt, { bevel: [0.5, 0.2, 0.5], axes: 'xz' })
kit.round(body, 'shoulders', [-3.3, 20.6, -1.5], [3.3, 22.15, 1.55], shirt, { bevel: [0.9, 0.5, 0.6] })
kit.sides((s) => kit.box(body, `collar_${s}`, [s * 0.15, 22.2, -1.55], [s * 1.5, 23.0, 0.4], shirt_dk, { rot: [-18, s * -12, s * 12], pivot: [s * 0.8, 22.4, -1] }))
kit.box(body, 'placket', [-0.3, 13.8, -1.68], [0.3, 21.8, -1.6], shirt_dk, { hide: ['back'] })
for (let i = 0; i < 4; i++) kit.box(body, `button_${i}`, [-0.15, 15.0 + i * 1.8, -1.78], [0.15, 15.3 + i * 1.8, -1.66], button, { hide: ['back'] })
kit.round(body, 'neck', [-0.9, 22.0, -0.85], [0.9, 24.0, 0.95], skin, { bevel: 0.3, axes: 'xz' })
// the socket of the chain: a ragged ring of skin where it grows out of the chest
kit.round(body, 'chain_root', [-0.55, 18.0, -2.25], [0.55, 19.1, -1.55], metal, { bevel: 0.2 })
kit.box(body, 'chain_socket', [-0.85, 17.75, -1.85], [0.85, 19.35, -1.62], kit.surface('#7c8798', { noise: 0.03, rim: 0 }), { hide: ['back'] })

// ---------------------------------------------------------------------------------------------- arms
kit.sides((s, side) => {
	const upper = kit.bone(`arm_${side}`, [s * 3.4081, 21.875, 0], body)
	kit.ball(upper, 'shoulder', [s * 3.6, 21.4, 0], [1.15, 1.05, 1.2], shirt, { slices: 3 })
	kit.taper(upper, 'sleeve', shirt, { a: [s * 3.65, 21.2, 0], b: [s * 3.85, 17.6, 0.2], ra: [1.9, 2.0], rb: [1.7, 1.8], steps: 2, bevel: 0.4 })
	const lower = kit.bone(`arm_${side}_lower`, [s * 3.8237, 17.85, 0.2188], upper)
	kit.taper(lower, 'sleeve_lower', shirt, { a: [s * 3.85, 18.0, 0.2], b: [s * 3.95, 15.2, 0.0], ra: [1.75, 1.85], rb: [1.6, 1.7], steps: 2, bevel: 0.35 })
	kit.round(lower, 'cuff', [s * 3.95 - 0.95, 14.6, -0.95], [s * 3.95 + 0.95, 15.6, 0.95], shirt_dk, { bevel: 0.25, axes: 'xz' })
	kit.taper(lower, 'wrist', skin, { a: [s * 3.95, 14.8, 0.0], b: [s * 3.98, 13.4, -0.05], ra: [1.2, 1.3], rb: [1.1, 1.2], steps: 1 })
	lib.hand(lower, 'hand', s, [s * 4.0, 13.5, -0.05], skin, { size: [1.3, 1.2, 0.95], finger: [0.65, 0.32] })
})

// ---------------------------------------------------------------------------------------------- head
const head = kit.bone('head', [0, 22.75, 0], body)
kit.round(head, 'face', [-1.85, 23.4, -2.05], [1.85, 27.5, 1.95], face, { bevel: [0.5, 0.6, 0.5] })
kit.taper(head, 'jaw', skin, { a: [0, 23.6, -0.2], b: [0, 23.1, -0.4], ra: [3.0, 3.0], rb: [1.6, 2.0], steps: 1 })
kit.box(head, 'nose', [-0.22, 24.6, -2.3], [0.22, 25.35, -2.0], skin, { hide: ['back'] })
kit.sides((s) => kit.box(head, `ear_${s}`, [s * 1.85, 24.7, -0.3], [s * 2.2, 26, 0.6], skin, { hide: [s > 0 ? 'right' : 'left'] }))
// short untidy hair
kit.ball(head, 'hair_cap', [0, 27.1, 0.25], [2.1, 1.55, 2.3], hair, { slices: 3, flat: 0.35 })
kit.round(head, 'hair_back', [-2.0, 24.4, 0.9], [2.0, 27, 2.25], hair, { bevel: [0.4, 0.3, 0.4] })
kit.sides((s) => kit.box(head, `sideburn_${s}`, [s * 1.75, 24.9, -0.9], [s * 2.05, 26.8, 0.9], hair, { hide: [s > 0 ? 'right' : 'left'] }))
const tufts = [[-1.3, 140.4, 0.6], [-0.4, 150.4, 0.7], [0.5, 156.4, 0.55], [1.35, 144.4, 0.6]]
tufts.forEach(([x, a, l], k) => kit.arc(head, `fringe_${k}`, hair, { at: [x, 28, -1.6], plane: 'yz', angle: a, bend: 10, count: 2, len: l, size: [0.95, 0.6], size_end: [0.45, 0.35], overlap: 0.2 }))
for (const [x, z, a] of [[-0.9, 1, -40], [0.5, 0, -25], [1.2, 1.8, -60], [-0.2, 2.2, -75]]) kit.arc(head, `tuft_${x}`, hair, { at: [x, 28.4, z], plane: 'yz', angle: a, bend: -15, count: 2, len: 0.6, size: [0.8, 0.7], size_end: [0.35, 0.3] })

// ---------------------------------------------------------------------------------------------- the chain of fate
// each link is a ring of four bars; they turn alternately (facing front, then sideways) and hang into each other
function link(b, name, c, w, h, t, plane, broken) {
	const [x, y, z] = c
	if (plane == 'xy') {
		kit.box(b, `${name}_top`, [x - w / 2, y + h / 2 - t, z - t / 2], [x + w / 2, y + h / 2, z + t / 2], metal)
		if (!broken) kit.box(b, `${name}_bottom`, [x - w / 2, y - h / 2, z - t / 2], [x + w / 2, y - h / 2 + t, z + t / 2], metal)
		kit.box(b, `${name}_left`, [x + w / 2 - t, y - h / 2 + t, z - t / 2], [x + w / 2, y + h / 2 - t, z + t / 2], metal)
		kit.box(b, `${name}_right`, [x - w / 2, y - h / 2 + (broken ? h * 0.35 : t), z - t / 2], [x - w / 2 + t, y + h / 2 - t, z + t / 2], metal)
	} else {
		kit.box(b, `${name}_top`, [x - t / 2, y + h / 2 - t, z - w / 2], [x + t / 2, y + h / 2, z + w / 2], metal)
		kit.box(b, `${name}_bottom`, [x - t / 2, y - h / 2, z - w / 2], [x + t / 2, y - h / 2 + t, z + w / 2], metal)
		kit.box(b, `${name}_front`, [x - t / 2, y - h / 2 + t, z - w / 2], [x + t / 2, y + h / 2 - t, z - w / 2 + t], metal)
		kit.box(b, `${name}_back`, [x - t / 2, y - h / 2 + t, z + w / 2 - t], [x + t / 2, y + h / 2 - t, z + w / 2], metal)
	}
}
const chain_1 = kit.bone('chain_1', [0, 18.5, -2.4062], body)
link(chain_1, 'link1', [0, 17.85, -2.45], 0.95, 1.55, 0.26, 'yz')
const chain_2 = kit.bone('chain_2', [0, 17.25, -2.4062], chain_1)
link(chain_2, 'link2', [0, 16.65, -2.45], 0.95, 1.55, 0.26, 'xy')
const chain_3 = kit.bone('chain_3', [0, 16, -2.4062], chain_2)
link(chain_3, 'link3', [0, 15.45, -2.45], 0.95, 1.55, 0.26, 'yz', false)
// the broken end: a link snapped open, its two ends bent apart
kit.box(chain_3, 'snap_a', [-0.13, 14.25, -2.85], [0.13, 14.85, -2.6], metal, { rot: [25, 0, 0], pivot: [0, 14.8, -2.7] })
kit.box(chain_3, 'snap_b', [-0.13, 14.25, -2.3], [0.13, 14.85, -2.05], metal, { rot: [-30, 0, 0], pivot: [0, 14.8, -2.2] })

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish({ poses: [['move.walk', 0.3], ['misc.konso', 0.8]] })
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
