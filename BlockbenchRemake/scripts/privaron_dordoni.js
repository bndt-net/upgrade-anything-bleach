// Dordoni Alessandro Del Socaccio, Privaron Espada 103 (sealed), remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\privaron_dordoni.js
//
// Matched to BlockbenchRemake/references.md: tall and broad. Black hair slicked back that rises into a pair of
// small horns on top, two thin curls over the forehead, long sideburns, a thin curled moustache and a pointed goatee;
// heavy-lidded smug eyes under arched brows; an earring in the RIGHT ear. His mask fragment is a small bone plate
// across the forehead with a short horn at each end, mirroring the hair. White Arrancar uniform with front openings
// showing a black undershirt, shoulder pads, wide sleeves with black cuffs and fringes hanging from the forearms, a
// low flared collar, a RED sash, a short jacket skirt, white hakama, dark shoes; the sealed katana at the left hip.
// Bones and pivots are the current model's; horn_left / horn_right are new.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const L = require(path.resolve('BlockbenchRemake/scripts/lib_privaron.js'))(kit)

kit.start('privaron_dordoni', { px: 2 })

const P = L.dordoniSpec()
const me = L.person({
	...P, collar: 'flare', collarTop: 3.9, sleeves: 'long', legs: 'hakama', legw: 3.5,
	flaps: { back: 'jacket_back', top: 13.4, bottom: 9.2, flare: 7, gap: 1.0, sides: true },
})
L.dordoniHead(me.F, P, 3)

// shoulder pads, and fringes hanging from the forearms of the sleeves
const pad = L.cloth(L.C.white, { seed: 51, trim: (p) => p.face != 'up' && p.face != 'down' && p.j >= p.h - 1 ? true : null })
const fringe = kit.surface((p) => (p.face == 'up' || p.face == 'down') ? null : (p.j >= p.h - 2 && p.i % 2 == 1) ? null : (p.j < 1 ? '#18171c' : '#e6e4dd'), { noise: 0.02, rim: 0 })
kit.sides((s, side) => {
	const arm = me.arms[side], Sx = me.Sx, Sy = me.Sy, W = me.W
	kit.round(arm, 'pad', [s * (Sx - 0.9), Sy + 0.6, -2.0], [s * (Sx + 2.4), Sy + 1.75, 2.0], pad, { bevel: [0.5, 0.3, 0.5], rot: [0, 0, s * -16], pivot: [s * Sx, Sy + 1, 0] })
	const cx = s * (Sx + 0.9), y0 = W - 0.3, y1 = W + 1.4, hw = 1.78, hd = 1.72
	kit.box(arm, 'fringe_front', [cx - hw, y0, -hd - 0.12], [cx + hw, y1, -hd + 0.02], fringe, { rot: [-8, 0, 0], pivot: [cx, y1, -hd] })
	kit.box(arm, 'fringe_back', [cx - hw, y0, hd - 0.22], [cx + hw, y1, hd - 0.08], fringe, { rot: [8, 0, 0], pivot: [cx, y1, hd] })
	kit.box(arm, 'fringe_out', [cx + s * (hw + 0.02), y0, -hd], [cx + s * (hw + 0.16), y1, hd], fringe, { rot: [0, 0, s * 8], pivot: [cx + s * hw, y1, 0] })
})

// the sealed sword, hilt forward, tucked in the sash at the left hip
const scab = kit.bone('scabbard_left', [4.75, 12.6, -2.6], me.body, [-24, 0, 0])
L.katana(scab, [4.75, 12.6, -6.4], 11.5)

const borrowed = kit.borrow()
const summary = await kit.finish()
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
