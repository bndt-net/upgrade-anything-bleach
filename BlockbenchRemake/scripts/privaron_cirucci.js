// Cirucci Sanderwicci, Privaron Espada 105 (sealed), remade in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\privaron_cirucci.js
//
// Matched to BlockbenchRemake/references.md: a slight gothic-lolita figure with short purple hair (a straight
// fringe, short locks turning in at the jaw, tufts flicking out at the back), large lashed purple eyes, a light
// purple teardrop on each cheek, dark lips; her mask fragment a spiked bone hairpin above the LEFT side of the
// forehead. A white frilly dress: laced bodice, a ring of standing frills at the throat, big puffed sleeves that stop
// at the shoulder, a two-tier flared skirt with a black hem and a white frill; long black fingerless gloves; bare
// thighs, garter straps down to bunched leg warmers, knee-high heeled boots; small wings on her back; her coiled
// whip-sword at the right hip. Bones and pivots are the current model's. The rig has twin-tail bones but the
// reference shows short hair: tail_<side>_1 carries a short tuft, tail_<side>_2 and _3 are kept empty.
const path = require('node:path')
const kit = require(path.resolve('BlockbenchRemake/scripts/kit.js'))(bb)
const L = require(path.resolve('BlockbenchRemake/scripts/lib_privaron.js'))(kit)

kit.start('privaron_cirucci', { px: 2 })

const P = L.ciruSpec()
const me = L.person({ ...P, collar: 'frill', sleeves: 'puffglove' })
L.ciruHead(me.F, P, false)
L.ciruTails(P, me.F.head, false)
const { body, H, Sy } = me

// ---------------------------------------------------------------------------------------------- skirt
const tier = (bot, frill) => kit.surface((p) => {
	if (p.face == 'up' || p.face == 'down') return '#3a3640'
	const d = p.y - bot
	if (frill && d < 0.5) return (p.i % 2 == 0 && p.j == p.h - 1) ? null : '#faf9f6'
	if (d < (frill ? 1.1 : 0.55)) return '#16131a'
	const n = kit.noise(p.x * 2 + p.z * 2, p.y * 0.2, 0, 1, 9)
	return n > 0.62 ? '#d9d5cf' : '#f3f1ec'
}, { noise: 0.02, rim: 0.05 })
// upper tier on the body, lower tier on the three skirt bones (so the current animations still swing it)
L.skirt('upper', { n: 10, top: H + 1.5, bottom: H - 2.0, R: 2.3, tilt: 28, paint: tier(H - 2.0, false), bone: () => body })
const front_left = kit.bone('skirt_front_left', [2.58, 10.664, -3.0], body)
const front_right = kit.bone('skirt_front_right', [-2.58, 10.664, -3.0], body)
const back = kit.bone('skirt_back', [0, 10.664, 3.0], body)
L.skirt('lower', { n: 12, top: H + 0.3, bottom: 5.3, R: 2.6, tilt: 24, paint: tier(5.3, true), bone: (a) => Math.abs(a) < 112 ? back : a > 0 ? front_left : front_right })
kit.round(body, 'waist_band', [-2.3, H + 0.9, -1.8], [2.3, H + 1.7, 1.8], L.flat('#16131a', 0.03, 0.1), { bevel: 0.4, axes: 'xz' })

// ---------------------------------------------------------------------------------------------- small wings
kit.sides((s) => {
	for (let k = 0; k < 3; k++) {
		kit.arc(body, `wing_${k}`, L.feather, { at: [s * 0.8, Sy - 0.6 - k * 0.7, 1.75], plane: 'xy', angle: s * (40 + k * 22), bend: s * 10, count: 2, len: 1.7 - k * 0.25, size: [0.8, 0.3], size_end: [0.4, 0.25] })
	}
})

// ---------------------------------------------------------------------------------------------- whip-sword
const whip = kit.bone('whip', [-4.3, 12.04, 0], body)
const steel = kit.surface((p) => (p.j == 0 ? '#e6edf2' : kit.mix('#a9b4be', '#7d8994', kit.noise(p.x, p.y, p.z, 1, 3))), { noise: 0.03, rim: 0.1 })
const c = [-3.55, 10.6, 2.35], R = 1.45
for (let ring = 0; ring < 2; ring++) {
	kit.arc(whip, `coil_${ring}`, steel, { at: [c[0] - ring * 0.32, c[1] - R, c[2] - 0.05], plane: 'yz', angle: 90, bend: -45, count: 8, len: R * 0.82, size: [0.3, 0.38], overlap: 0.05 })
}
kit.box(whip, 'grip', [c[0] - 0.3, c[1] + R - 0.2, c[2] - 0.3], [c[0] + 0.3, c[1] + R + 1.9, c[2] + 0.3], L.flat('#3a2346', 0.04, 0.1), { rot: [-20, 0, 0], pivot: [c[0], c[1] + R, c[2]] })
kit.box(whip, 'guard', [c[0] - 0.45, c[1] + R - 0.25, c[2] - 0.6], [c[0] + 0.45, c[1] + R + 0.15, c[2] + 0.6], steel)

const borrowed = kit.borrow()
const summary = await kit.finish({ poses: [['move.fly', 0.3], ['attack.strike', 0.3]] })
return summary + (borrowed.dropped.length ? `\n  animation tracks left out (no such bone): ${borrowed.dropped.join(', ')}` : '')
