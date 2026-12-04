// Coyote Starrk, Primera Espada (sealed), remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\espada_starrk.js
//
// Following BlockbenchRemake/references.md: a lazy slouch (chest and shoulders forward of the hips), wavy dark
// brown hair to the base of the neck parted in the middle, heavy sleepy lids over blue-grey eyes, drooping brows,
// a faded goatee; the fanged lower-jaw mask fragment lying along his neck and the Hollow hole on the sternum below
// it (a real hole, in the V of the jacket); a white jacket outlined in black with an upturned collar, a wide black
// sash knotted like a matador's, white gloves, jacket tails over white hakama, a plain sword at the left hip. The shared body is L.starrk in
// lib_arrancar.js; bones and pivots are the current model's, so its animations fit.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const L = require(path.resolve('BlockbenchRemake/scripts/lib_arrancar.js'))(kit)

kit.start('espada_starrk', { px: 2 })
const { B, n } = L.starrk()
const back = kit.bone('jacket_back', [0, 12.73, 3.13], B.body)
const skirts = { right: kit.bone('skirt_front_right', [-2.85, 12.73, -3.56], B.body), left: kit.bone('skirt_front_left', [2.85, 12.73, -3.56], B.body) }
const scabbard = kit.bone('scabbard_left', [5.13, 11.59, -2.47], B.body, [-24, 0, 0])

// ---------------------------------------------------------------------------------------------- jacket tails
kit.sides((s, side) => L.panel(skirts[side], 'tail', L.panelPaint({ bottom: 9.9, edgeX: s * 0.35, seed: 5 + s }), { x0: s * 0.2, x1: s * 3.75, top: 13.0, bottom: 9.9, z: -2.75, thick: 0.45, flare: 0.6, drift: s * 0.25, steps: 2 }))
L.panel(back, 'tail_back', L.panelPaint({ bottom: 9.9, seed: 9 }), { x0: -3.75, x1: 3.75, top: 13.0, bottom: 9.9, z: 2.85, thick: 0.45, flare: 0.9, zEnd: 0.25, steps: 2 })
kit.sides((s) => L.panel(back, `tail_side_${s}`, L.panelPaint({ bottom: 10.1, seed: 12 }), { x0: s * 3.7, x1: s * 4.15, top: 13.0, bottom: 10.1, z: 0.1, thick: 5.1, flare: 0.3, steps: 1 }))

// ---------------------------------------------------------------------------------------------- sword
L.sheathedSword(scabbard, [4.55, 11.6, -0.4], { wrap: '#5a4636', sheath: '#e6e2d6', guard: '#8a7a52' })

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish()
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
