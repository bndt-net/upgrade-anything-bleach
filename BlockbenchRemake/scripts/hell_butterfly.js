// Hell Butterfly (Jigokucho), remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\hell_butterfly.js
//
// Design/HollowRoster.md, passive creatures: a small black swallowtail, Soul Society's messenger.
// A slim, completely black body: a round head with big eyes and a coiled proboscis, a furry thorax, a ringed abdomen
// tapering to a point; clubbed antennae and six hair-thin legs that reach the ground. Each wing is a flat sheet
// cut into thin strips so its outline is curved: long pointed forewings, scalloped hindwings with spatulate
// swallowtail tails. Painted after BlockbenchRemake/references.md: purple wings with a black outline and darker veins.
// Bones and pivots are the current model's (no `head` bone on purpose), so its animations fit.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const lib = require(path.resolve('BlockbenchRemake/scripts/lib_wildlife.js'))(kit)

kit.start('hell_butterfly', { px: 4 })

// ---------------------------------------------------------------------------------------------- materials
// BlockbenchRemake/references.md: the body is completely black; the wings are purple with a black outline.
const PURPLE = '#7a3fb0', DEEP = '#55287f', LIGHT = '#9a62cc', OUTLINE = '#0c090e'
const fur = kit.surface((p) => kit.mix('#0d0b0f', '#1a171d', kit.noise(p.x * 3, p.y * 3, p.z * 3, 1, 4)), { noise: 0.1, rim: 0 })
const rings = kit.surface((p) => (((p.z + 4) * 2.6) % 1 < 0.3 ? '#1b181e' : '#0b0a0d'), { noise: 0.05, rim: 0 })
const eye = kit.surface((p) => (p.face == 'up' || p.y > 1.52) ? '#2a2730' : '#08070a', { noise: 0.05, rim: 0 })
const leg = kit.surface('#0e0c10', { noise: 0, rim: 0 })
const club = kit.surface('#141217', { noise: 0.05, rim: 0 })

// A wing: u is the distance from the wing root outward, front(u) and back(u) its outline (z).
// Purple all over with a black outline round the whole wing and thin darker veins fanning from the root.
function wingPaint(rootX, front, back, uMax, hind) {
	return kit.surface((p) => {
		const u = Math.abs(p.x) - rootX, z = p.z
		const d = Math.min(z - front(u), back(u) - z, (uMax - u) * 1.4)
		const under = p.face == 'down'
		if (d < 0.36 || u < 0.12) return OUTLINE
		const ang = Math.atan2(z - (hind ? -0.2 : -0.75), u + 0.3)
		const vein = Math.abs(((ang * (hind ? 4.2 : 5.0)) % 1 + 1) % 1 - 0.5) > 0.41 && u > 0.35
		let c = vein ? DEEP : kit.mix(PURPLE, LIGHT, kit.noise(u, 0, z, 1.4, hind ? 3 : 5) * 0.5)
		if (u < 0.8) c = kit.mix(DEEP, c, u / 0.8)            // darker toward the body
		return under ? kit.scale(c, 0.8) : c
	}, { noise: 0.04, rim: 0 })
}
// ---------------------------------------------------------------------------------------------- body
const root = kit.bone('root', [0, 0, 0])
const body = kit.bone('body', [0, 1.3, -0.6], root)
kit.ball(body, 'thorax', [0, 1.3, -0.55], [0.5, 0.5, 0.72], fur, { axis: 'z', slices: 3, flat: 0.35 })
kit.ball(body, 'head', [0, 1.38, -1.62], [0.38, 0.36, 0.36], fur, { axis: 'z', slices: 2, flat: 0.5 })
kit.sides((s) => kit.ball(body, `eye_${s}`, [s * 0.33, 1.42, -1.7], [0.16, 0.2, 0.2], eye, { axis: 'x', slices: 2, flat: 0.4 }))
// coiled proboscis under the head
kit.arc(body, 'proboscis', leg, { at: [0, 1.08, -1.85], plane: 'yz', angle: 165, bend: -70, count: 3, len: 0.22, size: [0.07, 0.07] })
kit.taper(body, 'abdomen', rings, { axis: 'z', a: [0, 1.24, 0.12], b: [0, 1.08, 2.75], ra: [0.66, 0.62], rb: [0.16, 0.16], steps: 6, curve: 0.08 })
// six thin legs from under the thorax
kit.sides((s) => {
	for (const [k, z] of [[0, -0.95], [1, -0.6], [2, -0.25]]) {
		kit.arc(body, `leg_${s}_${k}`, leg, { at: [s * 0.25, 0.95, z], plane: 'xy', angle: s * 125, bend: s * 38, count: 2, len: (j) => j ? 0.78 : 0.62, size: [0.08, 0.08], overlap: 0 })
	}
})

// ---------------------------------------------------------------------------------------------- antennae
kit.sides((s, side) => {
	const a = kit.bone(`antenna_${side}`, [s * 0.15, 1.6, -2.05], body, [0, 0, s * 18])
	const end = kit.arc(a, 'antenna', leg, { at: [s * 0.15, 1.55, -1.95], plane: 'yz', angle: 42, bend: 6, count: 4, len: 0.62, size: [0.08, 0.08], overlap: 0 })
	kit.ball(a, 'club', [end.at[0], end.at[1] + 0.05, end.at[2] - 0.05], [0.11, 0.17, 0.11], club, { slices: 2, flat: 0.5 })
})

// ---------------------------------------------------------------------------------------------- wings
// forewing: long and pointed, the apex angled forward
const fFront = lib.curve([[0, -1.3], [1.5, -1.75], [3.0, -2.5], [4.25, -3.3]])
const fBack = lib.curve([[0, -0.25], [1.2, -0.05], [2.2, 0.05], [3.3, -1.2], [4.25, -2.9]])
// hindwing: rounded, scalloped, with a spatulate tail
const hFront = lib.curve([[0, -0.55], [2.0, -0.35], [2.7, -0.05], [3.15, 0.8]])
const hLobe = lib.curve([[0, 1.5], [0.8, 2.55], [1.6, 2.85], [2.4, 2.55], [2.9, 1.8], [3.2, 0.85]])
const hBack = (u) => {
	let z = hLobe(u) - 0.18 * Math.abs(Math.sin(u * Math.PI / 0.5))
	// the swallowtail: a narrow stalk that widens into a spoon
	if (u > 1.55 && u < 1.76) z = 3.45
	else if (u > 1.76 && u < 1.98) z = 3.95
	else if (u > 1.98 && u < 2.2) z = 3.55
	return z
}
kit.sides((s, side) => {
	const fore = kit.bone(`wing_fore_${side}`, [s * 0.35, 1.62, -0.75], body, [0, 0, -s * 35])
	lib.sheet(fore, 'fore', wingPaint(0.35, fFront, fBack, 4.25, false), {
		along: 'x', across: 'z', t0: s * 0.35, t1: s * 4.6, step: 0.25, at: 1.63, thick: 0.08,
		span: (x) => { const u = Math.abs(x) - 0.35; return [fFront(u), fBack(u)] },
	})
	const hind = kit.bone(`wing_hind_${side}`, [s * 0.35, 1.54, -0.35], body, [0, 0, -s * 35])
	lib.sheet(hind, 'hind', wingPaint(0.35, hFront, hBack, 3.2, true), {
		along: 'x', across: 'z', t0: s * 0.35, t1: s * 3.55, step: 0.22, at: 1.47, thick: 0.08,
		span: (x) => { const u = Math.abs(x) - 0.35; return [hFront(u), hBack(u)] },
	})
})

// ---------------------------------------------------------------------------------------------- animations
const borrowed = kit.borrow()
const summary = await kit.finish({ poses: [['move.fly', 0.2], ['misc.idle', 2.0]] })
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
