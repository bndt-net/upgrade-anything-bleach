// Captain Soi Fon (2nd Division), remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\captain_soi_fon.js
//
// Small (1.7 blocks) and slim. Sharp grey eyes under thin high brows, a small set mouth. A short blue-black cut
// with a blunt fringe straight across the brow and the ears showing; two long braids wrapped in white cloth come
// from behind the ears, over the shoulders and down the front, each ending in a large gold ring. The sleeveless black
// Onmitsukido-style shihakusho with bare shoulders and long black arm guards, a yellow sash tied in a bow at the
// back, slim hakama, flat black shoes over white socks, a short sleeveless white haori with 二 on the back, and Suzumebachi sealed lying across the
// small of the back. Bones and pivots are the mod's; forearm, hakama wall and sword-part bones are new.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const lib = require(path.resolve('BlockbenchRemake/scripts/lib_soul_society.js'))(kit)

const S = 10.2 / 11.4
const P = lib.person({
	id: 'captain_soi_fon', S,
	skin: '#f2d0b2', hair: '#1a1d2b', iris: '#5d6272', brow: '#1a1d2b', lips: '#c4857c',
	build: { chest: 6.6, waist: 5.6, depth: 3.7 },
	neckline: { angle: 18, bottom: 19.6 },
	arms: 'bare_guard', guard: '#141319',
	obi: '#e2b62c', hakamaWidth: [4.3, 5.2], feet: 'shoes',
	face: { eyes: 'open', brows: 4, browSize: [1.5, 0.22], browY: 28.15, mouth: 'plain', mouthWidth: 0.5, blush: 0.12, nose: [0.3, 1.1, 0.4] },
	koshiita: false,
})
const { head, body } = P.bones
const H = P.H, T = P.T
const { dp } = P.dims, hd = dp / 2 + 0.42

// ---------------------------------------------------------------------------------------------- haori
lib.haori(P, { kind: 'sleeveless', hem: 6.3, kanji: '二', kanjiY: 18.8 })

// ---------------------------------------------------------------------------------------------- yellow bow at the back
const yellow = T.surf((q) => kit.mix('#c99a1c', '#f2cb48', kit.noise(q.x * 2, q.y, q.z * 2, 1.2, 9)), { noise: 0.03, rim: 0.14 })
T.round(body, 'sash_band', [-(hd * 0 + 3.55), 13.3, -(hd + 0.12)], [3.55, 14.65, hd + 0.12], yellow, { bevel: [0.3, 0.2, 0.3] })
T.round(body, 'bow_knot', [-0.6, 13.3, hd + 0.05], [0.6, 14.7, hd + 0.65], yellow, { bevel: 0.2 })
kit.sides((s) => {
	T.round(body, 'bow_loop', [s * 0.45, 13.55, hd + 0.15], [s * 2.6, 15.2, hd + 0.55], yellow, { bevel: [0.3, 0.3, 0.1], rot: [0, 0, s * 18], pivot: [s * 0.5, 14.0, hd] })
	T.box(body, 'bow_tail', [s * 0.15, 10.6, hd + 0.25], [s * 1.05, 13.6, hd + 0.5], yellow, { rot: [8, 0, -s * 12], pivot: [s * 0.5, 13.6, hd] })
})

// ---------------------------------------------------------------------------------------------- hair
lib.hairCap(P, head, { top: 30.35, bottom: 26.4 })
H.round(head, 'hair_back', [-3.5, 24.6, 0.4], [3.5, 29.0, 3.85], P.M.hairH, { bevel: 0.6 })
// the blunt fringe: a straight-cut block across the brow
H.round(head, 'fringe', [-2.95, 28.45, -3.72], [2.95, 30.3, -2.6], H.surf((q) => {
	const c = lib.hairFn('#1a1d2b')(q)
	return q.face == 'front' && q.y < 28.75 ? kit.scale(c, 0.7) : c
}, { noise: 0.03, rim: 0.08 }), { bevel: [0.35, 0.3, 0.3] })
kit.sides((s) => {
	// short locks in front of the ears, the ear left free behind them
	lib.lock(P, head, 'side', { at: [s * 3.05, 29.3, -2.2], plane: 'yz', angle: 180, count: 3, len: 1.0, size: [0.6, 1.0], size_end: [0.5, 0.7] })
	H.round(head, 'hair_side_back', [s * 2.95, 25.0, 0.5], [s * 3.6, 28.9, 2.6], P.M.hairH, { bevel: 0.25 })
})
for (let i = 0; i < 6; i++) lib.lock(P, head, 'nape', { at: [-2.6 + i * 1.04, 25.0, 3.3], plane: 'yz', angle: 186, count: 1, len: 0.6, size: [1.05, 0.6] })

// the braids: from behind the ears over the shoulders, then down the front on braid_*_1 and braid_*_2
const wrap = H.surf((q) => {
	// white cloth wound round the braid, the black hair showing between the turns
	const m = (((q.y * 0.9 + q.z * 0.45) % 1) + 1) % 1
	return m < 0.3 ? '#1a1d2b' : m < 0.38 ? '#a9aab0' : '#f1f0ea'
}, { noise: 0.02, rim: 0.1 })
const gold = kit.surface((p) => p.face == 'up' ? '#f4d77a' : '#d4a637', { noise: 0.03, rim: 0.15 })
kit.sides((s, side) => {
	const b1 = H.bone(`braid_${side}_1`, [s * 4.275, 23.37, -3.42], head)
	// over the shoulder: from behind the ear forward and down to the pivot
	H.box(b1, 'braid_root', [s * 3.2 - 0.5, 25.4, 0.0], [s * 3.2 + 0.5, 26.4, 1.0], P.M.hairH)
	const over = lib.lock(P, b1, 'braid_over', { at: [s * 3.75, 25.9, 0.5], plane: 'yz', angle: 125, bend: 12, count: 3, len: 1.55, size: [0.95, 0.95], paint: wrap })
	lib.lock(P, b1, 'braid_upper', { at: [s * 4.275, over.at[1] + 0.2, over.at[2]], plane: 'yz', angle: 180, count: 4, len: 1.45, size: [0.95, 0.95], paint: wrap })
	const b2 = H.bone(`braid_${side}_2`, [s * 4.275, 17.67, -3.42], b1)
	const low = lib.lock(P, b2, 'braid_lower', { at: [s * 4.275, 17.9, over.at[2]], plane: 'yz', angle: 180, count: 4, len: 1.55, size: [0.9, 0.9], size_end: [0.8, 0.8], paint: wrap })
	// a large gold ring at the end of each braid, hanging flat like a hoop
	const y = low.at[1] + 0.1, z = low.at[2], R = 1.15, w = 0.32
	const ring = H.bone(`ring_${side}`, [s * 4.275, y, z], b2)
	H.box(ring, 'ring_top', [s * 4.275 - w / 2, y - 0.1, z - R], [s * 4.275 + w / 2, y + 0.3, z + R], gold, { px: 4 })
	H.box(ring, 'ring_bottom', [s * 4.275 - w / 2, y - 2 * R - 0.1, z - R], [s * 4.275 + w / 2, y - 2 * R + 0.3, z + R], gold, { px: 4 })
	H.box(ring, 'ring_front', [s * 4.275 - w / 2, y - 2 * R + 0.3, z - R], [s * 4.275 + w / 2, y - 0.1, z - R + 0.4], gold, { px: 4 })
	H.box(ring, 'ring_back', [s * 4.275 - w / 2, y - 2 * R + 0.3, z + R - 0.4], [s * 4.275 + w / 2, y - 0.1, z + R], gold, { px: 4 })
	})

// ---------------------------------------------------------------------------------------------- Suzumebachi across the back
const wak = T.bone('wakizashi', [0, 12.35, 4.18], body)
const G = [-2.4, 11.9, hd + 0.75]
const hilt = T.bone('wakizashi_hilt', G, wak, [0, -90, 0])
lib.katana(P, hilt, { x: G[0], y: G[1], z0: G[2] + 3.2, grip: 3.0, guard: 'square', guardColour: '#c9a54a', wrap: '#d9b94a', base: '#2a281e' })
const sheath = T.bone('wakizashi_sheath', G, wak, [0, 90, 0])
lib.saya(P, sheath, { x: G[0], y: G[1], z0: G[2] + 0.45, len: 7.4, segments: 3, colour: '#1c1a22', mouth: '#c9a54a', tip: '#c9a54a', bend: 0 })

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish()
await lib.closeup(bb, 'captain_soi_fon', { y: 22.5, d: 26 })
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
