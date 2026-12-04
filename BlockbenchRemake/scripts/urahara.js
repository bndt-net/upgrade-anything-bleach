// Kisuke Urahara, shopkeeper, remade in Blockbench (GeckoBench) as one complete model.
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\urahara.js
//
// The green-and-white striped bucket hat with its brim drooping all round, shaggy blond hair falling over the eyes
// from under it, grey half-lidded eyes in the brim's shadow, stubble and a lazy smirk. A dark green-black kosode and
// hakama (his work suit) under a long-sleeved black coat with white diamonds over its bottom half, tall wooden geta,
// his cane (Benihime sealed) planted in the right hand and an open fan in the left. Every bone of the mod's model (with the separate hat,
// haori and geta bones) is kept with its pivot; the clothes sit on those bones. The forearm and hakama wall bones
// are new.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const lib = require(path.resolve('BlockbenchRemake/scripts/lib_soul_society.js'))(kit)

const S = 11.7 / 11.4
const skin = '#f0cfac'
const P = lib.person({
	id: 'urahara', S,
	skin, hair: '#e2c56c', iris: '#7d898e', brow: '#c9a84e', lips: '#b07a6c',
	kosode: '#1b241e', hakama: '#19201b', obi: '#3a3a30', juban: '#9da596',
	build: { chest: 7.6, waist: 6.6, depth: 4.1 },
	feet: 'geta', reach: { right: 30 },
	footBone: (s, side, leg, T) => T.bone(`urahara_geta_${s < 0 ? 'r' : 'l'}`, [s * 1.9, 11.4, 0], leg),
	face: {
		eyes: 'half', brows: 2, browSize: [1.7, 0.3], mouth: 'smirk', mouthWidth: 0.75, stubble: '#8a7050',
		marks: (q) => q.face == 'front' && q.y > 28.4 ? kit.scale(skin, 0.78) : null, // the brim's shadow
	},
	koshiita: false,
})
const { head, body, right_arm, left_arm } = P.bones
const H = P.H, T = P.T

// ---------------------------------------------------------------------------------------------- haori
const B = {
	back: T.bone('haori_back', [0, 11.4, 2.375], body),
	front: {},
}
kit.sides((s, side) => { B.front[side] = T.bone(`skirt_front_${side}`, [s * 2.85, 11.4, -2.375], body) })
const top = T.bone('urahara_haori_body', [0, 22.8, 0], body)
const chain = (first, parent, z) => {
	const a = T.bone(first, [0, 11.4, z], parent)
	const b = T.bone(`${first}_s2`, [0, 9.025, z], a)
	T.bone(`${first}_s3`, [0, 7.125, z], b)
	return a
}
const backChain = chain('urahara_haori_back', B.back, 2.375)
const frontChain = { right: chain('urahara_haori_front_r', B.front.right, -2.375), left: chain('urahara_haori_front_l', B.front.left, -2.375) }
const sleeves = {
	right: T.bone('urahara_haori_sleeve_r', [-4.75, 20.9, 0], right_arm),
	left: T.bone('urahara_haori_sleeve_l', [4.75, 20.9, 0], left_arm),
}
const hem = 4.4
lib.haori(P, {
	kind: 'long', hem, colour: '#1d1d22', lining: '#121216', lightTo: '#7a7a88', light: 0.2,
	bones: { top, back: backChain, front: (s, side) => frontChain[side], sleeve: (s, side) => sleeves[side] },
	pattern: (q) => {
		// white diamonds over the bottom half of the coat, in staggered rows
		if (q.face == 'up' || q.face == 'down' || q.y > 8.6) return null
		const u = q.face == 'left' || q.face == 'right' ? q.z : q.x
		const row = Math.floor((q.y - hem) / 1.4), v = ((q.y - hem) % 1.4) - 0.7
		const m = (((u + (row % 2) * 1.2) % 2.4) + 2.4) % 2.4 - 1.2
		return Math.abs(m) + Math.abs(v) * 1.3 < 0.85 ? '#ecebe2' : null
	},
})

// ---------------------------------------------------------------------------------------------- hat
const hat = H.bone('hat', [0, 29.45, -0.95], head)
const uhat = H.bone('urahara_hat', [0, 22.8, 0], hat)
const stripes = (q, flat) => {
	if (q.face == 'up' && !flat) return '#2c5637'
	const u = q.face == 'left' || q.face == 'right' ? q.z : q.x
	return Math.floor((u + 20) / 0.95) % 2 ? '#2f5c3b' : '#e4e4d6'
}
const crown = H.surf((q) => kit.mix(stripes(q), '#000000', q.face == 'down' ? 0.5 : 0), { noise: 0.03, rim: 0.1 })
// a soft crown that narrows a little toward the top
H.taper(uhat, 'crown', crown, { a: [0, 28.9, 0.1], b: [0, 31.9, 0.1], ra: [8.3, 8.3], rb: [7.3, 7.3], steps: 3, bevel: 1.2 })
H.round(uhat, 'crown_top', [-3.2, 31.7, -3.1], [3.2, 32.3, 3.3], crown, { bevel: 0.7 })
// the brim: eight plates round the crown, each drooping, the stripes running out to the edge
const brim = H.surf((q) => q.face == 'down' ? '#1c3423' : stripes(q, true), { noise: 0.03, rim: 0.08 })
for (let k = 0; k < 8; k++) {
	const b = H.bone(`brim_${k}`, [0, 28.8, 0.1], uhat, [0, k * 45, 0])
	const droop = k == 0 ? 22 : k == 4 ? 14 : 17
	H.box(b, 'brim', [-2.55, 28.55, -6.4], [2.55, 28.98, -3.7], brim, { rot: [droop, 0, 0], pivot: [0, 28.8, -3.7] })
}

// ---------------------------------------------------------------------------------------------- hair
lib.hairCap(P, head, { top: 30.3, bottom: 26.4 })
H.round(head, 'hair_back', [-3.5, 24.3, 0.6], [3.5, 29.0, 3.9], P.M.hairH, { bevel: 0.6 })
for (let k = 0; k < 7; k++) {
	// shaggy fringe hanging into the eyes
	const x = -2.7 + k * 0.9
	lib.lock(P, head, 'fringe', { at: [x, 29.3, -3.35], plane: 'yz', angle: 172 + ((k * 7) % 3 - 1) * 9, bend: 4, count: 3, len: 0.7 + ((k * 5) % 3) * 0.25, size: [0.85, 0.5], size_end: [0.3, 0.3] })
}
kit.sides((s) => {
	lib.lock(P, head, 'side_front', { at: [s * 3.05, 28.8, -2.2], plane: 'yz', angle: 180, bend: 3, count: 4, len: 0.95, size: [0.7, 1.0], size_end: [0.35, 0.5] })
	lib.lock(P, head, 'side_back', { at: [s * 3.4, 28.6, 0.3], plane: 'xy', angle: s * 170, bend: s * -3, count: 4, len: 1.0, size: [0.8, 2.2], size_end: [0.4, 1.0] })
})
for (let k = 0; k < 6; k++) lib.lock(P, head, 'nape', { at: [-2.6 + k * 1.04, 24.6, 3.35], plane: 'yz', angle: 184 - (k % 2) * 9, count: 2, len: 0.7, size: [1.0, 0.6], size_end: [0.4, 0.3] })

// ---------------------------------------------------------------------------------------------- fan
// an open folding fan in the left hand: white paper on dark ribs, spread upward beside the hip
const fanPaper = kit.surface((p) => p.face == 'front' || p.face == 'back' ? (p.j == 0 ? '#3a4a3c' : '#f1efe6') : '#3a2a20', { noise: 0.02, rim: 0 })
const lfore = P.bones.left_forearm
for (let k = 0; k < 7; k++) {
	T.arc(lfore, 'fan_blade', fanPaper, { at: [5.75, 12.2, -1.15 - k * 0.07], plane: 'xy', angle: -55 + k * 18, count: 1, len: 3.0, size: [0.95, 0.05] })
}
T.box(lfore, 'fan_rivet', [5.55, 12.0, -1.3], [5.95, 12.4, -0.9], kit.surface('#c9a54a', { noise: 0, rim: 0 }))

// ---------------------------------------------------------------------------------------------- cane
const staff = T.bone('staff', [-5.7, 12.825, -3.8], right_arm)
const cane = T.surf((q) => kit.mix('#3a281c', '#5e4230', kit.noise(q.x * 3, q.y * 0.5, q.z * 3, 1.2, 61)), { noise: 0.04, rim: 0.12 })
const shaft = T.arc(staff, 'cane', cane, { at: [-5.55, 0, -2.45], plane: 'yz', angle: 0, count: 6, len: 2.15, size: [0.75, 0.75], overlap: 0.05 })
T.arc(staff, 'crook', cane, { at: shaft.at, plane: 'yz', angle: 0, bend: 55, count: 3, len: 0.85, size: [0.75, 0.75], overlap: 0.15 })
T.box(staff, 'ferrule', [-5.55 - 0.42, 0, -2.45 - 0.42], [-5.55 + 0.42, 0.5, -2.45 + 0.42], kit.surface('#8d8878', { noise: 0.03, rim: 0.1 }))

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish({ poses: [['move.walk', 0.3], ['misc.trade', 0.5]] })
await lib.closeup(bb, 'urahara', { y: 28.5, d: 28 })
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
