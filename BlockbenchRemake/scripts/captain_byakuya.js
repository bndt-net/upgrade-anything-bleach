// Captain Byakuya Kuchiki (6th Division), remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\captain_byakuya.js
//
// Pale and calm: half-lidded grey eyes under thin level brows, a small closed mouth. Long straight black hair in
// locks to the shoulders, a strand falling between the eyes, white kenseikan tubes: three on top of the head, two on
// its right side.
// The pale silver scarf (Ginpaku Kazahana no Usuginu) wound twice round the neck with its long end down the back.
// A short-sleeved white haori with 六 on the back over the black shihakusho, fingerless white guards on the backs
// of the hands. Senbonzakura sealed: bronze
// guard, lavender grip, white scabbard. Bones and pivots are the mod's; the forearm bones and the hakama wall
// bones are new.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const lib = require(path.resolve('BlockbenchRemake/scripts/lib_soul_society.js'))(kit)

const P = lib.person({
	id: 'captain_byakuya', S: 1,
	skin: '#f4dac4', hair: '#15141c', iris: '#6c7080', brow: '#15141c', lips: '#c99a8e',
	build: { chest: 7.4, waist: 6.4, depth: 4.0 },
	face: { eyes: 'half', brows: 1, browSize: [1.75, 0.3], mouth: 'plain', mouthWidth: 0.6, nose: [0.32, 1.3, 0.45] },
	koshiita: false,
})
const { head, body, right_arm } = P.bones
const H = P.H, T = P.T

// ---------------------------------------------------------------------------------------------- haori
lib.haori(P, { kind: 'short', hem: 3.0, kanji: '六', kanjiY: 18.6 })

// ---------------------------------------------------------------------------------------------- hair
lib.hairCap(P, head, { top: 30.5, bottom: 26.0 })
H.round(head, 'hair_back', [-3.5, 22.2, 0.9], [3.5, 29.2, 3.95], P.M.hairH, { bevel: [0.6, 0.4, 0.6] })
for (let i = 0; i < 7; i++) {
	const x = -3.0 + i * 1.0
	lib.lock(P, head, 'back_tip', { at: [x, 22.6, 3.2 + (i % 2) * 0.25], plane: 'yz', angle: 180 + (i % 3 - 1) * 4, count: 2, len: 0.7 + (i % 2) * 0.4, size: [1.05, 0.9], size_end: [0.6, 0.5] })
}
kit.sides((s) => {
	// curtains framing the face, in front of and behind the ears
	lib.lock(P, head, 'side_front', { at: [s * 3.05, 29.4, -2.35], plane: 'yz', angle: 180, bend: 0, count: 4, len: 1.55, size: [0.8, 1.2], size_end: [0.6, 0.8] })
	lib.lock(P, head, 'side_mid', { at: [s * 3.3, 29.2, -0.7], plane: 'yz', angle: 182, count: 4, len: 1.6, size: [0.7, 1.6], size_end: [0.55, 1.1] })
	lib.lock(P, head, 'side_back', { at: [s * 3.35, 29.0, 1.2], plane: 'yz', angle: 184, count: 4, len: 1.6, size: [0.7, 1.6], size_end: [0.55, 1.1] })
	// the fringe parts and falls to the sides
	for (let k = 0; k < 3; k++) {
		lib.lock(P, head, 'fringe', { at: [s * (0.7 + k * 0.85), 30.1, -2.9], plane: 'xy', angle: s * (168 - k * 6), bend: s * -4, count: 2, len: 0.95 + k * 0.2, size: [0.9, 0.6], size_end: [0.55, 0.4] })
	}
})
// the strand between the eyes
lib.lock(P, head, 'strand', { at: [0.25, 30.0, -3.25], plane: 'xy', angle: 184, bend: -3, count: 4, len: 0.85, size: [0.35, 0.3], size_end: [0.25, 0.25] })

const ivory = kit.surface((p) => (p.face == 'left' || p.face == 'right' || p.face == 'up') && p.j == 0 ? '#ffffff' : '#e9e7e1', { noise: 0.02, rim: 0.1 })
// kenseikan: three white tubes clipped on top of the head, two hanging on its right side (-X)
for (let k = 0; k < 3; k++) {
	const x = -1.35 + k * 1.15
	H.round(head, 'kenseikan', [x - 0.36, 30.45, -2.1 + k * 0.3], [x + 0.36, 31.3, 0.6 + k * 0.3], ivory, { bevel: 0.12, rot: [-8, 0, 0], pivot: [x, 30.5, -0.5] })
}
for (let k = 0; k < 2; k++) {
	const z = -1.3 + k * 1.2
	H.round(head, 'kenseikan_side', [-4.45, 26.8 + k * 0.3, z - 0.36], [-3.75, 29.9 + k * 0.3, z + 0.36], ivory, { bevel: 0.12, rot: [0, 0, -6], pivot: [-4.1, 29.9, z] })
}

// fingerless white guards (tekko) on the backs of the hands
kit.sides((s, side) => {
	const fore = P.bones[`${side}_forearm`]
	const tekko = T.surf((q) => q.y > 13.25 ? '#d9d8d2' : '#f4f3ee', { noise: 0.02, rim: 0.12 })
	T.round(fore, 'tekko', [s * 5.95, 11.75, -1.0], [s * 6.25, 13.4, 0.8], tekko, { bevel: 0.1 })
	T.round(fore, 'tekko_cuff', [s * 4.55, 13.25, -1.05], [s * 6.3, 14.3, 0.95], tekko, { bevel: 0.2 })
})

// ---------------------------------------------------------------------------------------------- scarf
const silk = T.surf((q) => {
	const n = kit.noise(q.x * 1.5, q.y * 0.4, q.z * 1.5, 1.4, 41)
	return kit.mix('#c2d6cf', '#eef5f2', n)
}, { noise: 0.02, rim: 0.08 })
const { dp } = P.dims, hd = dp / 2 + 0.42
// two turns round the neck, over the haori collar
T.round(body, 'scarf_turn', [-2.6, 21.9, -(hd + 0.35)], [2.6, 23.4, 2.95], silk, { bevel: [0.55, 0.35, 0.6] })
T.round(body, 'scarf_turn', [-2.15, 23.2, -2.0], [2.15, 24.1, 2.55], silk, { bevel: [0.5, 0.3, 0.5] })
// a fold falling at the front left
T.box(body, 'scarf_fold', [0.5, 20.4, -(hd + 0.4)], [1.6, 22.4, -(hd + 0.1)], silk, { rot: [0, 0, -10], pivot: [1, 22.4, -hd] })
const scarf1 = T.bone('scarf_1', [0.95, 22.325, 3.8], body)
T.box(scarf1, 'scarf_end', [1.85, 16.8, hd + 0.08], [3.65, 22.6, hd + 0.4], silk, { rot: [6, 0, 0], pivot: [2.75, 22.6, hd] })
const scarf2 = T.bone('scarf_2', [0.95, 17.575, 3.8], scarf1)
T.box(scarf2, 'scarf_end', [1.9, 10.6, hd + 0.62], [3.55, 17.2, hd + 0.92], T.surf((q) => q.y < 11.1 ? '#a9bdb6' : silk(q), { noise: 0, rim: 0.06 }), { rot: [3, 0, 0], pivot: [2.75, 17.2, hd + 0.7] })

// ---------------------------------------------------------------------------------------------- Senbonzakura
const sword = T.bone('sword', [-5.7, 12.825, 0], right_arm, [-12, 0, 0])
lib.katana(P, sword, { x: -5.6, y: 12.8, z0: 2.3, grip: 4.2, bladeLen: 13.4, guard: 'quatrefoil', guardColour: '#a88440', wrap: '#8f7cb4', base: '#e9e4f2', bend: 0.9 })
const scabbard = T.bone('scabbard_left', [5.13, 11.97, -2.47], body, [-24, 0, 0])
lib.saya(P, scabbard, { x: 4.35, y: 11.97, z0: -2.7, len: 12.4, colour: '#efeee9', mouth: '#a88440', tip: '#a88440', cord: '#8f7cb4' })

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish()
await lib.closeup(bb, 'captain_byakuya', { y: 27, d: 26 })
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
