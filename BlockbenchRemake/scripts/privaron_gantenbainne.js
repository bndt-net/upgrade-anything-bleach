// Gantenbainne Mosqueda, Privaron Espada 107 (sealed), remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\privaron_gantenbainne.js
//
// Matched to BlockbenchRemake/references.md: tall and broad, dark brown skin, a huge round burnt-orange afro
// (a dome with curls pushed out of its surface), thick sideburns, a short pointed goatee, a broad grin. His mask
// fragment is a bone plate shaped like sunglasses on the forehead, four teeth along the lower rim of each lens and a
// BLUE star on the bridge. A white jacket open over a bare muscled chest (pectorals and abdominal rows raised and
// painted), black-edged lapels, a large ruffled collar standing round the back of the neck, short sleeves over thick
// forearms with black wristbands, a black sash, a short jacket skirt, large ruffles round the thighs, white hakama
// and dark shoes. Bones and pivots are the current model's.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const L = require(path.resolve('BlockbenchRemake/scripts/lib_privaron.js'))(kit)

kit.start('privaron_gantenbainne', { px: 2 })

const P = L.gantSpec(false)
const me = L.person({
	...P, collar: 'lapel', sleeves: 'short',
	flaps: { back: 'jacket_back', top: 13.94, bottom: 10.6, flare: 7, gap: 1.2, px: 3.24, sides: true },
})
L.gantHead(me.F, P, false)

// pectorals and abdominals, raised from the bare chest
const skin = me.skin, Sy = me.Sy, cd = me.cd
kit.sides((s) => kit.round(me.body, 'pec', [s * 0.2, Sy - 3.0, -cd - 0.42], [s * 2.25, Sy - 0.7, -cd + 0.4], skin, { bevel: [0.3, 0.35, 0.2], rot: [0, 0, s * 4], pivot: [s * 1.2, Sy - 1.8, -cd] }))
for (let k = 0; k < 3; k++) kit.sides((s) => kit.box(me.body, `ab_${k}`, [s * 0.18, Sy - 4.6 - k * 1.35, -2.73 - 0.12 + k * 0.05], [s * 1.25, Sy - 3.55 - k * 1.35, -2.0], skin))

// large frills: a ruffled collar standing round the back of the neck, and a ruffle round each thigh
const ruffle = kit.surface((p) => {
	if (p.face == 'up' || p.face == 'down') return '#dedbd3'
	if (p.j == 0 && p.i % 2 == 1 && p.h > 2) return null
	return (p.i % 3 == 0) ? '#d3d0c8' : '#f5f3ee'
}, { noise: 0.02, rim: 0.04 })
const ruffleLow = kit.surface((p) => {
	if (p.face == 'up' || p.face == 'down') return '#dedbd3'
	if (p.j == p.h - 1 && p.i % 2 == 1) return null
	return (p.i % 3 == 0) ? '#d3d0c8' : '#f5f3ee'
}, { noise: 0.02, rim: 0.04 })
for (let k = 0; k < 9; k++) {
	const a = -120 + 240 * k / 8, rad = a * Math.PI / 180, R = 3.1
	const cx = Math.sin(rad) * R, cz = 0.4 + Math.cos(rad) * R, w = 2.5
	kit.box(me.body, `ruff_${k}`, [cx - w / 2, Sy + 0.4, cz - 0.2], [cx + w / 2, Sy + 3.6 - Math.abs(a) / 120 * 0.9, cz + 0.2], ruffle, { rot: [-30, a, 0], pivot: [cx, Sy + 0.4, cz] })
}
kit.sides((s, side) => L.skirt(`thigh_ruff_${side}`, { n: 7, top: 10.4, bottom: 8.6, R: 2.05, tilt: 38, cx: s * (me.Lx + 0.15), paint: ruffleLow, bone: () => me.legs[side] }))

const borrowed = kit.borrow()
const summary = await kit.finish()
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
