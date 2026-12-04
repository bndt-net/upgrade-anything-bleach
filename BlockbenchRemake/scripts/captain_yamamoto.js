// Captain-Commander Genryusai Shigekuni Yamamoto (1st Division), remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\captain_yamamoto.js
//
// Old and broad. Bald, with two crossing scars above the right eye, deep lines on the brow and a hooked nose;
// eyes squeezed shut under long white brows whose ends droop past the eyes; a white moustache drooping to the jaw
// and a long white beard to the hips, tied with a purple band. Shihakusho with wide sleeves and hakama; the
// long white haori with 一 on the back is worn draped over the shoulders, its empty sleeves hanging behind the
// arms. His gnarled wooden staff (Ryujin Jakka sealed) is held upright in the right hand. Bones and pivots are the
// mod's; the forearm and hakama wall bones are new.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const lib = require(path.resolve('BlockbenchRemake/scripts/lib_soul_society.js'))(kit)

const skin = '#e6bf98'
const P = lib.person({
	id: 'captain_yamamoto', S: 1, bald: true,
	skin, hair: '#eeeeea', brow: '#f2f2ee', lips: '#a76e60',
	build: { chest: 8.0, waist: 7.0, depth: 4.4 },
	reach: { right: 32 },
	face: {
		eyes: 'closed', brows: -16, browSize: [2.1, 0.55], browY: 27.85, mouth: 'none', nose: [0.45, 1.7, 0.75],
		marks: (q) => {
			// two crossing scars above the right eye (-X)
			if (q.face == 'front' && q.y > 28.0 && q.y < 30.6) {
				const u = q.x + 1.35, v = q.y - 29.25
				if ((Math.abs(v - u * 1.1) < 0.17 || Math.abs(v + u * 1.1) < 0.17) && Math.abs(u) < 1.0) return '#a86a58'
			}
			if (q.face == 'front' && q.y > 28.5 && Math.abs(q.x) < 2.2 && [28.75, 29.25].some(y => Math.abs(q.y - y) < 0.09)) return kit.scale(skin, 0.86)
			if (q.face == 'front' && q.y > 26.5 && q.y < 27.6 && Math.abs(Math.abs(q.x) - 2.25) < 0.1) return kit.scale(skin, 0.86) // crow's feet
			return null
		},
	},
	koshiita: false,
})
const { head, right_arm } = P.bones
const H = P.H, T = P.T
const white = H.surf(lib.hairFn('#ecece8', { dark: 0.2, shine: '#ffffff' }), { noise: 0.03, rim: 0.1 })

// ---------------------------------------------------------------------------------------------- haori, draped
lib.haori(P, { kind: 'draped', hem: 2.5, kanji: '一', kanjiY: 18.8 })

// ---------------------------------------------------------------------------------------------- brows, moustache
kit.sides((s) => {
	lib.lock(P, head, 'brow_tuft', { at: [s * 2.3, 28.0, -3.55], plane: 'xy', angle: s * 140, bend: s * 14, count: 3, len: 0.7, size: [0.55, 0.45], size_end: [0.3, 0.3], paint: white })
	lib.lock(P, head, 'moustache', { at: [s * 0.25, 25.45, -3.82], plane: 'xy', angle: s * 110, bend: s * 22, count: 4, len: 0.75, size: [0.6, 0.55], size_end: [0.35, 0.35], paint: white })
})

H.box(head, 'nose_hook', [-0.38, 25.45, -4.3], [0.38, 26.0, -3.7], P.M.face, { px: 4, rot: [-25, 0, 0], pivot: [0, 26.0, -4.0] })

// ---------------------------------------------------------------------------------------------- beard
const beard1 = H.bone('beard_1', [0, 22.99, -4.18], head)
H.round(beard1, 'beard_cheeks', [-2.55, 23.0, -3.45], [2.55, 25.4, -1.0], white, { bevel: 0.5 })
H.taper(beard1, 'beard_upper', white, { a: [0, 24.2, -3.55], b: [0, 16.0, -3.75], ra: [4.6, 1.9], rb: [3.3, 1.5], steps: 4, bevel: 0.35 })
for (let k = 0; k < 4; k++) lib.lock(P, beard1, 'beard_strand', { at: [-1.5 + k, 23.4, -4.5], plane: 'yz', angle: 182, count: 3, len: 2.3, size: [0.55, 0.35], size_end: [0.4, 0.25], paint: white })
const beard2 = H.bone('beard_2', [0, 15.865, -4.18], beard1)
H.taper(beard2, 'beard_lower', white, { a: [0, 16.4, -3.75], b: [0, 10.2, -3.75], ra: [3.1, 1.45], rb: [1.4, 0.9], steps: 3, bevel: 0.3 })
const purple = kit.surface((p) => p.face == 'up' || p.face == 'down' ? '#3c2458' : '#5f3c8c', { noise: 0.03, rim: 0.15 })
H.round(beard2, 'beard_band', [-1.55, 13.2, -4.6], [1.55, 14.2, -2.9], purple, { bevel: 0.2 })
lib.lock(P, beard2, 'beard_tip', { at: [0, 10.4, -3.75], plane: 'yz', angle: 175, count: 2, len: 0.8, size: [0.7, 0.6], size_end: [0.3, 0.3], paint: white })

// ---------------------------------------------------------------------------------------------- staff
const staff = T.bone('staff', [-5.7, 12.825, -3.515], right_arm)
const wood = T.surf((q) => {
	const n = kit.noise(q.x * 3, q.y * 0.6, q.z * 3, 1.0, 51)
	return kit.mix('#4e3521', '#8a6440', n)
}, { noise: 0.05, rim: 0.12 })
const top = T.arc(staff, 'staff', wood, { at: [-5.55, 0.25, -2.55], plane: 'yz', angle: 0, bend: (k) => (k % 2 ? 4 : -4), count: 8, len: 2.3, size: [1.05, 1.05], size_end: [0.95, 0.95], overlap: 0.1 })
for (let k = 1; k < 8; k += 2) T.box(staff, 'knot', [-5.55 - 0.65, 0.25 + k * 2.2, -2.55 - 0.65], [-5.55 + 0.65, 0.85 + k * 2.2, -2.55 + 0.65], wood, { rot: [0, k * 20, 0], pivot: [-5.55, 1, -2.55] })
T.ball(staff, 'staff_head', [top.at[0], top.at[1] + 0.55, top.at[2]], [0.9, 0.95, 0.9], wood, { slices: 3 })

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish()
await lib.closeup(bb, 'captain_yamamoto', { y: 26, d: 26 })
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
