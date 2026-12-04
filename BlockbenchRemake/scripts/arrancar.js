// Arrancar grunt of Las Noches, remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\arrancar.js
//
// A lean soldier in the white uniform: jacket with a standing collar, open in a narrow V at the throat where the
// Hollow hole goes right into the chest (raised bone rim), black cuffs, a black sash knotted on the left, short
// jacket tails over pleated white hakama, dark shoes. Dark teal hair swept hard to his right from a parting over
// a broken mask fragment on the left of the forehead (with a small horn); a hard face with narrow yellow eyes and a red marking down the right cheek;
// a sheathed sword at the left hip. Bones and pivots are the current model's, so its animations fit.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const L = require(path.resolve('BlockbenchRemake/scripts/lib_arrancar.js'))(kit)

kit.start('arrancar', { px: 2 })
const F = { hip: 11.4, shoulder: 20.9, neck: 22.8, armX: 4.75, legX: 1.9 }
const n = F.neck

// ---------------------------------------------------------------------------------------------- materials
const skin = '#e6c39e'
const HAIR = '#1f5058'
const hair = L.hair(HAIR, { seed: 4 })
const mask = L.bonePaint({ pattern: (p) => p.face == 'down' ? L.C.bone_shadow : undefined })
const jacket = L.jacket({ open: (y) => y > 19.4 ? 0.25 + (y - 19.4) * 0.42 : 0, inner: L.flat(skin), seed: 2 })

// ---------------------------------------------------------------------------------------------- bones
const root = kit.bone('root', [0, 0, 0])
const body = kit.bone('body', [0, F.hip, 0], root)
const head = kit.bone('head', [0, n, 0], body)
const arms = { right: kit.bone('right_arm', [-F.armX, F.shoulder, 0], body), left: kit.bone('left_arm', [F.armX, F.shoulder, 0], body) }
const legs = { right: kit.bone('right_leg', [-F.legX, F.hip, 0], root), left: kit.bone('left_leg', [F.legX, F.hip, 0], root) }
const back = kit.bone('jacket_back', [0, 12.73, 3.13], body)
const skirts = { right: kit.bone('skirt_front_right', [-2.85, 12.73, -3.56], body), left: kit.bone('skirt_front_left', [2.85, 12.73, -3.56], body) }
const scabbard = kit.bone('scabbard_left', [5.13, 11.59, -2.47], body, [-24, 0, 0])

// ---------------------------------------------------------------------------------------------- legs
kit.sides((s, side) => L.hakamaLeg(legs[side], s, F))

// ---------------------------------------------------------------------------------------------- torso
kit.round(body, 'hakama_waist', [-3.75, F.hip - 0.9, -2.35], [3.75, F.hip + 1.5, 2.45], L.cloth(L.C.white, { seed: 8 }), { bevel: 0.7, axes: 'xz' })
L.torso(body, 'torso', jacket, {
	y0: F.hip + 1.0, y1: n - 0.1, steps: 5, prof: L.prof(1, 1, 4.0),
	hole: { y: 21.25, r: 0.7, backed: true }, rim: L.bonePaint(),
})
L.sash(body, F.hip + 0.95, 3.6, 2.4, { knot: 1 })
L.collar(body, n, L.jacket({ extra: (p) => p.y > n + 0.95 ? L.C.trim : undefined }), { r: 1.75, h: 1.85, open: 0.75 })
// jacket tails: short, black hem
kit.sides((s, side) => L.panel(skirts[side], 'tail', L.panelPaint({ bottom: 10.3, edgeX: s * 0.35, seed: 5 + s }), { x0: s * 0.2, x1: s * 3.75, top: 13.0, bottom: 10.3, z: -2.75, thick: 0.45, flare: 0.5, drift: s * 0.25, steps: 2 }))
L.panel(back, 'tail_back', L.panelPaint({ bottom: 10.3, seed: 9 }), { x0: -3.75, x1: 3.75, top: 13.0, bottom: 10.3, z: 2.85, thick: 0.45, flare: 0.8, zEnd: 0.25, steps: 2 })
kit.sides((s) => L.panel(back, `tail_side_${s}`, L.panelPaint({ bottom: 10.3, seed: 12 }), { x0: s * 3.7, x1: s * 4.15, top: 13.0, bottom: 10.5, z: 0.1, thick: 5.1, flare: 0.3, steps: 1 }))

// ---------------------------------------------------------------------------------------------- arms
kit.sides((s, side) => L.arm(arms[side], s, F, { skin }))

// ---------------------------------------------------------------------------------------------- head
L.head(head, {
	n, skin, mouth: 'line', lip: '#9c6b5c',
	eyes: { iris: '#e8c23a', style: 'narrow', glow: true, lid: '#14201f' },
	brows: { color: HAIR, tilt: 9, y: 4.0, h: 0.28 },
	// a coloured Hollow marking: a red stripe running down the right cheek from under the eye
	face: (p, y) => (p.face == 'front' && p.x > -1.6 && p.x < -1.25 && y > 1.3 && y < 2.85 ? '#b8314f' : undefined),
})
L.hairCap(head, n, hair, { back: 2.0, sideLow: 3.3 })
// the parting is over the fragment (x = +1.2); everything is swept hard to his right (-X) and hugs the skull
L.sideSweep(head, n, hair, 'sweep', { dir: -1, x: 1.1, top: 7.0, zs: [-2.5, -1.75, -1.0, -0.25, 0.5, 1.25, 2.0, 2.7], count: (i) => (i < 2 ? 4 : 5), len: 1.35, bend: 34 })
// left of the parting: short, lying back behind the fragment
L.sideSweep(head, n, hair, 'short', { dir: 1, x: 1.3, top: 6.9, zs: [0.3, 1.1, 1.9, 2.6], count: 3, len: 1.2, bend: 36 })
L.backFall(head, n, hair, 'back', { xs: [-2.2, -1.3, -0.4, 0.5, 1.4, 2.2], z: 1.0, top: 6.9, count: 4, len: 1.4, bend: 30 })
// long fringe over the right brow
for (let i = 0; i < 4; i++) {
	L.lock(head, `fringe_${i}`, hair, { at: [0.2 - i * 0.6, n + 6.1, -3.15], plane: 'xy', angle: -172 + i * 5, bend: 7, count: 3, len: 0.85 + i * 0.15, size: [0.75, 0.45], size_end: [0.3, 0.3] })
}

// mask fragment over the left forehead, broken along its lower edge, with a small horn
const jag = L.bonePaint({ pattern: (p) => (p.face == 'front' || p.face == 'left') && p.j >= p.h - 2 && kit.rand(p.i, 7, 3) > 0.5 ? null : undefined })
kit.box(head, 'frag_front', [0.2, n + 4.5, -3.4], [2.9, n + 6.4, -2.95], jag)
kit.box(head, 'frag_brow', [0.35, n + 4.35, -3.55], [2.55, n + 4.75, -3.1], mask, { rot: [0, 0, 6], pivot: [1.4, n + 4.5, -3.3] })
kit.box(head, 'frag_cheek', [2.55, n + 4.35, -3.0], [3.15, n + 6.4, -1.4], jag)
kit.box(head, 'frag_top', [0.4, n + 6.35, -3.3], [2.95, n + 7.1, -1.6], mask)
kit.box(head, 'frag_crack', [1.2, n + 5.2, -3.47], [1.35, n + 6.2, -3.4], L.flat('#6f6656'))
kit.arc(head, 'horn', mask, { at: [1.9, n + 6.9, -2.4], plane: 'xy', angle: 18, bend: -12, count: 3, len: 1.0, size: [0.8, 0.8], size_end: [0.3, 0.3] })

// ---------------------------------------------------------------------------------------------- sword
L.sheathedSword(scabbard, [4.55, 11.6, -0.4], { wrap: '#2c2f3a' })

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish()
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
