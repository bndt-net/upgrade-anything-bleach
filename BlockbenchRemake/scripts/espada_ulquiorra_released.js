// Ulquiorra, Resurreccion Murcielago, remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\espada_ulquiorra_released.js
//
// From BlockbenchRemake/references.md (from memory there): large black bat wings, a long white robe closed to the
// neck, the helmet complete with two long horns, longer hair, wider teal tear lines. The robe reaches the ankles,
// has a high collar, a black centre line and wide sleeves flaring at the wrist; the small hole at the throat shows
// above the closing. The wings hang from the shoulder blades on wing_* / wing_*_outer: a black spar, finger ribs
// and a membrane with a scalloped edge cut out of the paint. Head and hair are L.ulquiorra in lib_arrancar.js;
// bones and pivots are the current model's, so its animations (with move.fly) fit.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const L = require(path.resolve('BlockbenchRemake/scripts/lib_arrancar.js'))(kit)

kit.start('espada_ulquiorra_released', { px: 2 })
const { F, B, n, SKIN, bone } = L.ulquiorra({ form: 'released' })
const back = kit.bone('jacket_back', [0, 12.06, 2.97], B.body)
const skirts = { right: kit.bone('skirt_front_right', [-2.7, 12.06, -3.38], B.body), left: kit.bone('skirt_front_left', [2.7, 12.06, -3.38], B.body) }

// ---------------------------------------------------------------------------------------------- legs, robe
kit.sides((s, side) => L.hakamaLeg(B[`${side}_leg`], s, F))
kit.round(B.body, 'hakama_waist', [-3.45, F.hip - 0.9, -2.15], [3.45, F.hip + 1.4, 2.25], L.cloth(L.C.white, { seed: 8 }), { bevel: 0.7, axes: 'xz' })
const ROBE = '#eceef2'
const robe = L.jacket({ base: ROBE, closed: true, open: (y) => y > 19.4 ? 0.2 + (y - 19.4) * 0.35 : 0, inner: L.flat(SKIN), seed: 43 })
L.torso(B.body, 'torso', robe, { y0: F.hip + 0.9, y1: n - 0.1, steps: 5, prof: L.prof(0.92, 0.92, 3.8), hole: { y: 20.25, r: 0.5, backed: true, back: '#b9bcc4', rimW: 0.3 }, rim: bone })
L.sash(B.body, F.hip + 0.8, 3.4, 2.3, { knot: 0 })
L.collar(B.body, n, L.jacket({ base: ROBE, extra: (p) => p.y > n + 2.2 ? L.C.trim : undefined }), { r: 1.75, h: 3.1, open: 0.45, below: 0.7 })
const tail = (seed, edge) => L.panelPaint({ base: ROBE, bottom: 1.4, edgeX: edge, seed })
kit.sides((s, side) => L.panel(skirts[side], 'robe', tail(45 + s, s * 0.2), { x0: s * 0.1, x1: s * 3.7, top: 12.4, bottom: 1.4, z: -2.6, thick: 0.45, flare: 1.3, drift: s * 0.6, zEnd: -0.5, steps: 4 }))
L.panel(back, 'robe_back', tail(48), { x0: -3.7, x1: 3.7, top: 12.4, bottom: 1.4, z: 2.7, thick: 0.45, flare: 2.2, zEnd: 0.6, steps: 4 })
kit.sides((s) => L.panel(back, `robe_side_${s}`, tail(49), { x0: s * 3.5, x1: s * 3.95, top: 12.4, bottom: 1.4, z: 0.1, thick: 4.9, flare: 0.6, drift: s * 0.8, steps: 3 }))

// ---------------------------------------------------------------------------------------------- arms in wide sleeves
kit.sides((s, side) => L.arm(B[`${side}_arm`], s, F, { sleeve: L.cloth(ROBE, { seed: 50 + s, crease: true }), skin: SKIN, wide: 1.6 }))

// ---------------------------------------------------------------------------------------------- the full helmet
const H = B.head
kit.round(H, 'helm', [-2.85, n + 5.55, -3.3], [2.85, n + 7.5, 1.7], bone, { bevel: [0.6, 0.5, 0.6] })
kit.box(H, 'helm_brow', [-2.6, n + 5.25, -3.45], [2.6, n + 5.7, -2.95], bone)
kit.box(H, 'helm_ridge', [-0.25, n + 5.4, -3.55], [0.25, n + 7.3, -3.2], bone)
kit.sides((s, side) => {
	kit.box(H, `helm_cheek_${side}`, [s * 2.55, n + 3.9, -2.8], [s * 3.0, n + 5.9, 0.9], bone)
	const horn = kit.bone(`horn_${side}`, [s * 2.4, n + 6.5, -0.6], H, [0, 0, s * 20])
	kit.arc(horn, 'horn', bone, { at: [s * 2.4, n + 6.3, -0.6], plane: 'yz', angle: -8, bend: -4, count: 6, len: 1.55, size: [1.15, 1.25], size_end: [0.3, 0.3] })
})

// ---------------------------------------------------------------------------------------------- wings
kit.sides((s, side) => {
	const inner = kit.bone(`wing_${side}`, [s * 1.44, 18.9, 3.6], B.body, [0, 0, -s * 22])
	const outer = kit.bone(`wing_${side}_outer`, [s * 13.14, 18.9, 3.6], inner, [0, 0, s * 30])
	L.batWing(inner, outer, s, { Y: 18.9, X0: 1.44, X1: 13.14, X2: 23.5, z: 3.6, drop: [5.5, 8.5, 11.0], ribs1: 2, ribs2: 3 })
})

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish({ poses: [['move.walk', 0.3], ['move.fly', 0.3], ['attack.strike', 0.3]] })
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
