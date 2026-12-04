// Ulquiorra Cifer, Cuarta Espada (sealed), remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\espada_ulquiorra.js
//
// Slender, average height (BlockbenchRemake/references.md): chalk-white skin, short messy black hair with a lock
// between the eyes, thick black brows, large green eyes with slit pupils under heavy black lids, teal tear lines
// running down the cheeks, a black upper lip; the broken horned helmet on the top-left of the head. White coat
// with a high standing collar, a black centre line and long coat-tails to the knee, open in a small V down to the
// Hollow hole on the sternum (raised rim); black sash, white hakama, dark shoes; hands in his pockets (the
// forearms hang from new child bones bent at the elbow); Murcielago sheathed at the left hip (green grip).
// Head and hair are L.ulquiorra in lib_arrancar.js; bones and pivots are the current model's.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const L = require(path.resolve('BlockbenchRemake/scripts/lib_arrancar.js'))(kit)

kit.start('espada_ulquiorra', { px: 2 })
const { F, B, n, SKIN, bone } = L.ulquiorra({ form: 'sealed' })
const back = kit.bone('jacket_back', [0, 12.06, 2.97], B.body)
const skirts = { right: kit.bone('skirt_front_right', [-2.7, 12.06, -3.38], B.body), left: kit.bone('skirt_front_left', [2.7, 12.06, -3.38], B.body) }
const scabbard = kit.bone('scabbard_left', [4.86, 10.98, -2.34], B.body, [-24, 0, 0])

// ---------------------------------------------------------------------------------------------- legs, coat
kit.sides((s, side) => L.hakamaLeg(B[`${side}_leg`], s, F))
kit.round(B.body, 'hakama_waist', [-3.45, F.hip - 0.9, -2.15], [3.45, F.hip + 1.4, 2.25], L.cloth(L.C.white, { seed: 8 }), { bevel: 0.7, axes: 'xz' })
const COAT = '#e9ebf0'
const prof = L.prof(0.9, 0.9, 3.75)
const coat = L.jacket({ base: COAT, closed: true, open: (y) => y > 17.0 ? 0.25 + (y - 17.0) * 0.38 : 0, inner: L.flat(SKIN), seed: 33 })
L.torso(B.body, 'torso', coat, { y0: F.hip + 0.9, y1: n - 0.1, steps: 5, prof, hole: { y: 18.1, r: 0.6, backed: true, back: '#b9bcc4' }, rim: bone })
L.sash(B.body, F.hip + 0.8, 3.35, 2.25, { knot: 1 })
L.collar(B.body, n, L.jacket({ base: COAT, extra: (p) => p.y > n + 1.9 ? L.C.trim : undefined }), { r: 1.7, h: 2.7, open: 0.55, below: 0.6 })
const tail = (seed, edge) => L.panelPaint({ base: COAT, bottom: 4.4, edgeX: edge, seed })
kit.sides((s, side) => L.panel(skirts[side], 'tail', tail(35 + s, s * 0.3), { x0: s * 0.15, x1: s * 3.6, top: 12.4, bottom: 4.4, z: -2.6, thick: 0.45, flare: 0.9, drift: s * 0.4, zEnd: -0.3, steps: 3 }))
L.panel(back, 'tail_back', tail(38), { x0: -3.6, x1: 3.6, top: 12.4, bottom: 4.4, z: 2.7, thick: 0.45, flare: 1.6, zEnd: 0.5, steps: 3 })
kit.sides((s) => L.panel(back, `tail_side_${s}`, tail(39), { x0: s * 3.45, x1: s * 3.9, top: 12.4, bottom: 5.2, z: 0.1, thick: 4.8, flare: 0.5, drift: s * 0.3, steps: 2 }))
// pocket slits where the hands go in
kit.sides((s, side) => kit.box(skirts[side], 'pocket', [s * 2.2, 9.4, -3.0], [s * 3.4, 9.65, -2.8], L.dark()))

// ---------------------------------------------------------------------------------------------- arms: hands in pockets
kit.sides((s, side) => L.arm(B[`${side}_arm`], s, F, { sleeve: L.cloth(COAT, { seed: 40 + s }), skin: SKIN, bend: [-14, 0, s * 22], fist: true }))

// ---------------------------------------------------------------------------------------------- the broken helmet
// a dome over the top-left of the skull, its broken edge stepping down toward the middle, and one horn
const H = B.head
kit.round(H, 'helm', [0.2, n + 5.6, -3.3], [2.95, n + 7.45, 1.6], bone, { bevel: [0.5, 0.5, 0.5] })
kit.box(H, 'helm_step', [-0.55, n + 6.7, -3.2], [0.4, n + 7.35, 0.4], bone)
kit.box(H, 'helm_brow', [0.45, n + 5.3, -3.45], [2.75, n + 5.75, -2.95], bone)
kit.box(H, 'helm_side', [2.6, n + 4.6, -2.9], [3.05, n + 6.0, 1.0], bone)
kit.box(H, 'helm_crack', [1.4, n + 6.2, -3.36], [1.55, n + 7.2, -3.29], L.flat('#7d776a'))
kit.arc(H, 'horn', bone, { at: [1.85, n + 7.2, -0.9], plane: 'xy', angle: 22, bend: -9, count: 4, len: 1.05, size: [1.1, 1.1], size_end: [0.3, 0.3] })

// ---------------------------------------------------------------------------------------------- Murcielago
L.sheathedSword(scabbard, [4.3, 10.98, -0.4], { wrap: '#2f7a4f', sheath: '#e6e6e0', guard: '#2a3a30' })

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish()
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '') + '\n  new bones: right_forearm, left_forearm (bent at the elbow, hands in pockets)'
