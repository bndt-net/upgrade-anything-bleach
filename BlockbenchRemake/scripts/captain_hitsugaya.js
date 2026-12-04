// Captain Toshiro Hitsugaya (10th Division), remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\captain_hitsugaya.js
//
// A child of 1.4 blocks with a slightly larger head: spiky white hair as many separate spikes that stand up and
// out all round the head, a few locks falling over the forehead, large teal eyes under scowling brows, a frown.
// Shihakusho under a sleeveless white haori with 十 on the back. Hyorinmaru sealed on his back (hilt over the
// right shoulder): light-blue grip, a four-pointed star guard, dark-blue scabbard, held by the green sash that runs
// over the right shoulder, across the chest to the left hip and back up behind, pinned on the chest with a round
// star-like clip. Bones and pivots are the mod's;
// the forearm, hakama wall, hair spike and sword-part bones are new.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const lib = require(path.resolve('BlockbenchRemake/scripts/lib_soul_society.js'))(kit)

const S = 8.4 / 11.4
const P = lib.person({
	id: 'captain_hitsugaya', S, headScale: 1.18,
	skin: '#f3d3b4', hair: '#e9eef2', iris: '#2fb3ad', brow: '#cfd8de', lips: '#b9776c',
	build: { chest: 7.2, waist: 6.4, depth: 4.0 },
	face: { eyes: 'open', brows: 14, browSize: [1.8, 0.38], mouth: 'frown', mouthWidth: 0.6 },
	koshiita: false,
})
const { head, body } = P.bones
const H = P.H, T = P.T

// ---------------------------------------------------------------------------------------------- haori
lib.haori(P, { kind: 'sleeveless', hem: 3.6, kanji: '十', kanjiY: 19.2 })

// ---------------------------------------------------------------------------------------------- hair
const white = H.surf(lib.hairFn('#e6ecf0', { dark: 0.22, shine: '#ffffff' }), { noise: 0.03, rim: 0.12 })
lib.hairCap(P, head, { top: 30.4, bottom: 26.2, paint: white })
H.round(head, 'hair_back', [-3.45, 25.2, 0.7], [3.45, 28.8, 3.85], white, { bevel: 0.6 })
// spikes all round: [yaw, elevation, length per box, boxes, bend]
const spikes = [
	[0, 15, 1.2, 3, -6], [30, 20, 1.25, 3, -4], [-30, 20, 1.25, 3, -4], [62, 22, 1.2, 3, -2], [-62, 22, 1.2, 3, -2],
	[95, 28, 1.15, 3, 0], [-95, 28, 1.15, 3, 0], [125, 45, 1.1, 3, 4], [-125, 45, 1.1, 3, 4],
	[0, 50, 1.25, 3, -6], [45, 58, 1.2, 3, -5], [-45, 58, 1.2, 3, -5], [90, 62, 1.15, 3, -4], [-90, 62, 1.15, 3, -4],
	[150, 68, 1.15, 3, 6], [-150, 68, 1.15, 3, 6], [180, 72, 1.1, 3, 8], [0, 80, 1.1, 2, -8], [110, 78, 1.0, 2, 0], [-110, 78, 1.0, 2, 0],
	[18, -5, 1.0, 3, -10], [-18, -5, 1.0, 3, -10], [0, -18, 0.9, 3, -12],
]
spikes.forEach(([yaw, elev, len, count, bend], k) => {
	lib.spike(P, head, `spike_${k}`, { yaw, elev, r: 2.6, cy: 27.9, cz: 0.2, len: len * 1.15, count, bend, size: [1.25, 1.2], size_end: [0.35, 0.35], paint: white })
})
// locks over the forehead and beside the face
for (let k = 0; k < 5; k++) {
	const x = -2.2 + k * 1.1
	lib.lock(P, head, 'fringe', { at: [x, 30.1, -3.25], plane: 'yz', angle: 165 + (k % 2) * 10, bend: 5, count: 3, len: 0.95 + (k == 2 ? 0.3 : 0), size: [1.15, 0.65], size_end: [0.3, 0.3], paint: white })
}
kit.sides((s) => {
	H.round(head, 'hair_side', [s * 2.95, 26.0, -1.7], [s * 3.65, 29.0, 1.2], white, { bevel: 0.3 })
	lib.lock(P, head, 'side_lock', { at: [s * 3.05, 28.6, -2.2], plane: 'yz', angle: 182, bend: 3, count: 3, len: 1.0, size: [0.7, 1.1], size_end: [0.3, 0.4], paint: white })
	lib.lock(P, head, 'side_flare', { at: [s * 3.4, 28.4, -0.2], plane: 'xy', angle: s * 150, bend: s * -8, count: 3, len: 0.9, size: [1.1, 1.6], size_end: [0.3, 0.4], paint: white })
})

// ---------------------------------------------------------------------------------------------- green sash
const { dp } = P.dims, hd = dp / 2 + 0.42
const green = T.surf((q) => kit.mix('#2f7a3e', '#4b9c57', kit.noise(q.x * 2, q.y * 0.5, q.z * 2, 1.4, 17)), { noise: 0.03, rim: 0.12 })
for (const [z0, z1] of [[-(hd + 0.42), -(hd + 0.1)], [hd + 0.1, hd + 0.42]]) {
	T.box(body, 'sash', [-0.6, 12.6, z0], [0.6, 23.6, z1], green, { rot: [0, 0, -36], pivot: [0.1, 18.1, 0] })
}
T.box(body, 'sash_shoulder', [-3.75, 23.0, -(hd + 0.3)], [-2.45, 23.75, hd + 0.3], green, { rot: [0, 0, 18], pivot: [-3.1, 23.3, 0] })
// the round, star-like clip that pins the sash on the chest
const clip = T.surf((q) => {
	const dx = q.x + 1.35, dy = q.y - 20.0
	const r = Math.hypot(dx, dy), a = Math.atan2(dy, dx)
	if (q.face != 'front') return '#9aa6b2'
	return r < 0.25 + 0.4 * Math.abs(Math.cos(2 * a)) ** 3 ? '#f4f8fc' : '#8fa0b4'
}, { noise: 0.02, rim: 0.15 })
T.round(body, 'sash_clip', [-2.15, 19.2, -(hd + 0.72)], [-0.55, 20.8, -(hd + 0.35)], clip, { bevel: [0.4, 0.4, 0], axes: 'xy', px: 4 })
T.box(body, 'sash_knot', [2.4, 12.9, -(hd + 0.55)], [3.6, 14.1, -(hd + 0.2)], green)

// ---------------------------------------------------------------------------------------------- Hyorinmaru
const back = T.bone('back_sword', [0, 17.1, 4.37], body, [0, 0, -38])
const G = [0, 24.3, 3.15] // the guard, on the sash at the back
const hilt = T.bone('back_sword_hilt', G, back, [90, 0, 0])
lib.katana(P, hilt, { x: 0, y: G[1], z0: G[2] + 4.7, grip: 4.3, guard: 'star', guardColour: '#d8b450', wrap: '#7cc5ea', base: '#e6f4fb' })
const sheath = T.bone('back_sword_sheath', G, back, [-90, 0, 0])
lib.saya(P, sheath, { x: 0, y: G[1], z0: G[2] + 0.45, len: 15.2, colour: '#1f2b5c', mouth: '#d8b450', tip: '#d8b450', bend: 0.6 })

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish()
await lib.closeup(bb, 'captain_hitsugaya', { y: 20.5, d: 22 })
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
