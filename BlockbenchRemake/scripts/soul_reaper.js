// Unseated Soul Reaper, remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\soul_reaper.js
//
// The plain shihakusho everyone else is measured against: a black kosode crossed over the white juban collar,
// wide open sleeves with the white under-sleeve at the cuff, a white obi, black hakama in pleats that flare to the
// ankle, white tabi in straw zori. Short dark cropped hair (an uneven fringe, short sideburns, a tidy nape), a plain
// young face. A plain katana (black wrap, square guard) in the right hand, the empty black scabbard through the
// obi on the left hip. Bones and pivots are the mod's; right_forearm / left_forearm are new.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const lib = require(path.resolve('BlockbenchRemake/scripts/lib_soul_society.js'))(kit)

const P = lib.person({
	id: 'soul_reaper', S: 1,
	skin: '#efc6a0', hair: '#2a2420', iris: '#4a3626', brow: '#231c18',
	face: { eyes: 'open', brows: 3, mouth: 'plain' },
})
const { head, body, right_arm } = P.bones

// ---------------------------------------------------------------------------------------------- hair
lib.hairCap(P, head, { top: 30.55 })
for (let i = 0; i < 6; i++) {
	const x = -2.5 + i * 1.0
	lib.lock(P, head, 'fringe', { at: [x, 29.9, -2.85], plane: 'yz', angle: 158 + (i % 2) * 10, bend: 6, count: 2, len: 0.75 + (i % 3) * 0.15, size: [1.05, 0.55], size_end: [0.5, 0.35] })
}
kit.sides((s) => {
	lib.lock(P, head, 'sideburn', { at: [s * 3.1, 26.6, -1.15], plane: 'yz', angle: 180, count: 2, len: 0.6, size: [0.5, 0.8], size_end: [0.4, 0.5] })
})
P.H.round(head, 'hair_back', [-3.45, 25.3, 0.6], [3.45, 28.9, 3.8], P.M.hairH, { bevel: 0.5 })
for (let i = 0; i < 6; i++) {
	const x = -2.6 + i * 1.04
	lib.lock(P, head, 'nape', { at: [x, 25.7, 3.35], plane: 'yz', angle: 188 - (i % 2) * 10, count: 2, len: 0.6, size: [1.05, 0.55], size_end: [0.6, 0.35] })
}

// ---------------------------------------------------------------------------------------------- sword and scabbard
const sword = P.T.bone('sword', [-5.7, 12.825, 0], right_arm, [-12, 0, 0])
lib.katana(P, sword, { x: -5.6, y: 12.8, z0: 2.3, grip: 4.1, bladeLen: 13.2, guard: 'square', wrap: '#17151c', bend: 1.0 })
const scabbard = P.T.bone('scabbard_left', [5.035, 11.97, -2.47], body, [-24, 0, 0])
lib.saya(P, scabbard, { x: 4.25, y: 11.97, z0: -2.7, len: 12.2, colour: '#151318', cord: '#3a3550' })

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish()
await lib.closeup(bb, 'soul_reaper', { y: 27, d: 26 })
await lib.closeup(bb, 'soul_reaper', { y: 12, d: 40, name: 'body' })
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
