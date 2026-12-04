// Nnoitra Gilga, Quinta Espada (sealed), remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\espada_nnoitra.js
//
// Very tall and thin (2.35 blocks): long legs in white hakama, a long closed jacket with a black centre line and
// tails to the knee (torn hems), long thin arms, the jacket collar rising behind the head into a big spoon-shaped
// hood. Straight black hair to the shoulders with parted bangs, a black eyepatch over the left eye (his Hollow
// hole lies under it), one narrow eye and a huge toothy grin. Santa Teresa, sealed, stands in his right fist: a
// long dark pole with two steel crescent blades back to back at the top, gold fittings and a chain at the butt.
// The body is L.nnoitra in lib_arrancar.js; bones and pivots are the current model's, so its animations fit.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const L = require(path.resolve('BlockbenchRemake/scripts/lib_arrancar.js'))(kit)

kit.start('espada_nnoitra', { px: 2 })
const { B, n } = L.nnoitra()

// ---------------------------------------------------------------------------------------------- hood
// the collar rises behind the head into a spoon: a back plate that widens and rounds off, with raised rims
const hood = kit.bone('hood', [0, 28.8, 3.24], B.body)
const hoodPaint = L.cloth(L.C.white, { seed: 41, pattern: (p) => (p.face == 'front' && p.z < 4.3) ? L.C.trim : undefined })
const rimPaint = L.cloth(L.C.white, { seed: 42, pattern: (p) => p.face == 'front' ? L.C.trim : undefined })
const W = (y) => y < 34 ? 1.9 + (y - 26.5) * 0.32 : 4.3 * Math.sqrt(Math.max(0, 1 - ((y - 34) / 7.2) ** 2))
for (let y = 26.5, k = 0; y < 40.8; y += 1.2, k++) {
	const w = Math.max(1.0, W(y + 0.6))
	kit.box(hood, `plate_${k}`, [-w, y, 4.4], [w, y + 1.25, 4.9 + (k % 2) * 0.05], hoodPaint)
	if (y > 28 && y < 39.5) kit.sides((s) => kit.box(hood, `rim_${k}_${s}`, [s * (w - 0.45), y, 3.0 + Math.max(0, y - 34) * 0.15], [s * w, y + 1.25, 4.45], rimPaint, { hide: ['back'] }))
}
kit.box(hood, 'neck_join', [-1.9, 26.0, 2.0], [1.9, 28.0, 4.5], L.cloth(L.C.white, { seed: 43 }))

// ---------------------------------------------------------------------------------------------- Santa Teresa
const weapon = kit.bone('weapon', [-5.4, 16.2, -3.24], B.right_arm)
const steel = kit.surface((p) => p.face == 'front' || p.face == 'back' ? kit.mix('#c8ced4', '#eef2f5', kit.noise(p.x, p.y, 0, 2, 3)) : '#f4f8fa', { noise: 0.02, rim: 0.12 })
const gold = kit.surface('#d8b040', { noise: 0.04, rim: 0.15 })
const pole = kit.surface((p) => ((p.y * 1.4) % 1 + 1) % 1 < 0.15 ? '#3a3a44' : '#26262c', { noise: 0.03, rim: 0.1 })
const px = -5.15, pz = -1.95
kit.box(weapon, 'pole', [px - 0.35, 3.2, pz - 0.35], [px + 0.35, 40.8, pz + 0.35], pole)
kit.box(weapon, 'butt', [px - 0.5, 2.6, pz - 0.5], [px + 0.5, 3.4, pz + 0.5], gold)
kit.box(weapon, 'collar_low', [px - 0.5, 38.4, pz - 0.5], [px + 0.5, 39.2, pz + 0.5], gold)
kit.round(weapon, 'hub', [px - 1.0, 40.2, pz - 0.6], [px + 1.0, 42.6, pz + 0.6], gold, { bevel: 0.3 })
kit.box(weapon, 'cap', [px - 0.3, 42.5, pz - 0.3], [px + 0.3, 43.6, pz + 0.3], gold)
kit.sides((s) => L.crescent(weapon, `blade_${s}`, steel, [px + s * 0.7, 41.2, pz], s, { count: 5, len: 1.35, bend: 19, w: 1.7, t: 0.4 }))
// the chain at the butt
for (let i = 0; i < 4; i++) {
	const y = 2.3 - i * 0.55
	if (i % 2 == 0) kit.box(weapon, `link_${i}`, [px - 0.3, y - 0.6, pz - 0.08], [px + 0.3, y, pz + 0.08], gold)
	else kit.box(weapon, `link_${i}`, [px - 0.08, y - 0.6, pz - 0.3], [px + 0.08, y, pz + 0.3], gold)
}

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish()
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
