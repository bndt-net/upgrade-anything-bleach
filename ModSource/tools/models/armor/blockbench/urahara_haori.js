// Urahara's haori, built in Blockbench (GeckoBench).
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\armor\blockbench\urahara_haori.js [--pictures <folder>]
//
// A dark coat worn open over the green jacket: the torso, two front boards that stand a quarter unit proud so
// the opening has depth, skirts to the shin in three hinged lengths (front right, front left, back; each takes
// half of the side, so the coat splits at the hip when the legs move), and wide sleeves that end in a bell
// above the hand. White lozenges run along the hem. The bone names are the ones ArmorParts.java moves.
const path = require('node:path'), fs = require('node:fs')
const o = bb.parseArgs(args, { value: ['pictures'] })
const here = path.resolve('ModSource/tools/models/armor/blockbench')
if (!fs.existsSync(path.join(here, 'kit.js'))) bb.fail('Run this from the project folder (the one that holds ModSource).')
const kit = require(path.join(here, 'kit.js'))(bb)
const id = 'urahara_haori'

const COAT = ['#4c5c54', '#38463f', '#29342f', '#1c2521', '#121916']       // light to dark
const GREEN = ['#62a476', '#47845c', '#356a48', '#264f35', '#193625']
const WHITE = '#eef0e8'
const pick = (pal, level) => pal[Math.max(0, Math.min(4, level))]
const px = (v) => Math.floor(v * 2 + 1000) - 1000          // which texture pixel a place falls in
/** A dark pressed fold every 3 units along the cloth. */
const fold = (t) => ((px(t) % 6) + 6) % 6 == 2 ? 1 : 0

// ---------------------------------------------------------------- sizes
const HX = 4.5, FRONT = -2.5, BACK = 2.75, T = 0.25             // torso half width, its front and back, cloth thickness
const TOP = 24.5, WAIST = 12, OPEN = 1.5                        // the opening is 3 wide
const LENGTHS = [[12, 9.5], [9.5, 7.5], [7.5, 4.5]]                 // the three lengths of skirt
const HEM = 4.5

kit.start(id, 128, 128)
const body = kit.roots('bipedBody', 'armorBody', [0, 24, 0])
const torso = kit.bone(id + '_body', [0, 24, 0], body)

// ---------------------------------------------------------------- torso
kit.box(torso, 'torso', [-HX, WAIST, FRONT], [HX, TOP, BACK], (face, x, y, z) => {
	if (face == 'front') {
		if (Math.abs(x) >= OPEN) return pick(COAT, 3)
		// the jacket: a V collar with a light band, the left side wrapped over the right below it
		const v = OPEN * (y - 19.5) / (TOP - 19.5)
		if (y > 19.5 && Math.abs(x) < v - 0.5) return pick(GREEN, 4)
		if (y > 19.5 && Math.abs(x) < v) return pick(GREEN, 0)
		if (y <= 19.5 && px(x) == 0) return pick(GREEN, 3)
		if (px(y) == px(14.5)) return pick(GREEN, 3)             // the tie at the waist
		return pick(GREEN, y > 23.5 ? 1 : 2 - (px(x) == -2 ? 1 : 0))
	}
	if (face == 'back') {
		let level = 1 + fold(x + 0.5)
		if (y > TOP - 0.5) level = 0
		if (px(x) == 0) level = 2                                 // the seam down the middle
		return pick(COAT, level)
	}
	if (face == 'up') return pick(COAT, Math.abs(x) < 2 && Math.abs(z) < 2 ? 3 : 1)
	return pick(COAT, 2 + (y < 13 ? 1 : 0))                       // under the arms
}, ['front', 'back', 'right', 'left', 'up'], 0.05)       // clear of the head's second skin layer, which is as wide
for (const s of [-1, 1]) {
	const lo = [Math.min(s * OPEN, s * HX), WAIST, FRONT - T], hi = [Math.max(s * OPEN, s * HX), TOP, FRONT]
	kit.box(torso, s < 0 ? 'front_right' : 'front_left', lo, hi, (face, x, y, z) => {
		if (face != 'front') return pick(COAT, face == 'up' ? 0 : 2)
		let level = 1 + fold(Math.abs(x) + 0.5)
		if (Math.abs(x) < OPEN + 0.5) level = 0                   // the edge of the opening
		if (y > TOP - 0.5) level = Math.min(level, 0)
		return pick(COAT, level)
	}, ['front', 'up', s < 0 ? 'left' : 'right', s < 0 ? 'right' : 'left'], 0.05)
}

// ---------------------------------------------------------------- skirts
/** Cloth of a skirt: folds, a dark hem and the row of white lozenges above it. t runs along the cloth. */
function skirt(t, y, inside) {
	if (inside) return pick(COAT, 3)
	if (y < HEM + 0.5) return pick(COAT, 3)
	if (y < HEM + 3) {
		// a lozenge 5 pixels wide and 5 tall, one pixel apart
		const col = ((px(t) % 6) + 6) % 6, row = px(y) - px(HEM + 0.5)
		return col < 5 && Math.abs(col - 2) + Math.abs(row - 2) <= 2 ? WHITE : pick(COAT, 2)
	}
	return pick(COAT, 1 + fold(t + 0.5))
}
/** Each length stands this much further out than the one above it. When the cloth bends, two lengths overlap
 * at the hinge; were their faces in one plane there, they would flicker. */
const STEP = 0.06
function hang(name, pz, build) {
	let parent = body
	LENGTHS.forEach(([y1, y0], k) => {
		parent = kit.bone(name + (k ? '_s' + (k + 1) : ''), [0, y1, pz], parent)
		build(parent, y0, y1, k, k * STEP)
	})
}
for (const s of [-1, 1]) {
	hang(`${id}_front_${s < 0 ? 'r' : 'l'}`, FRONT, (bone, y0, y1, k, d) => {
		const outer = s < 0 ? 'right' : 'left', inner = s < 0 ? 'left' : 'right'
		kit.box(bone, 'front', [Math.min(s * (OPEN + d), s * (HX + T + d)), y0, FRONT - T - d], [Math.max(s * (OPEN + d), s * (HX + T + d)), y1, FRONT - d],
			(face, x, y, z) => face == 'front' && Math.abs(x) < OPEN + 0.5 && y >= HEM + 3 ? pick(COAT, 0) : skirt(Math.abs(x), y, face != 'front'),
			['front', 'back', inner, outer].concat(k == 2 ? ['down'] : []))
		kit.box(bone, 'side', [Math.min(s * (HX + d), s * (HX + T + d)), y0, FRONT - d], [Math.max(s * (HX + d), s * (HX + T + d)), y1, 0],
			(face, x, y, z) => skirt(z, y, face != outer), [outer, inner, 'back'].concat(k == 2 ? ['down'] : []))
	})
}
hang(`${id}_back`, 2.5, (bone, y0, y1, k, d) => {
	kit.box(bone, 'back', [-(HX + T + d), y0, BACK - T + d], [HX + T + d, y1, BACK + d],
		(face, x, y, z) => face == 'back' && px(x) == 0 && y >= HEM + 3 ? pick(COAT, 2) : skirt(x, y, face != 'back'),
		['back', 'front', 'right', 'left'].concat(k == 2 ? ['down'] : []))
	for (const s of [-1, 1]) {
		const outer = s < 0 ? 'right' : 'left', inner = s < 0 ? 'left' : 'right'
		kit.box(bone, 'side', [Math.min(s * (HX + d), s * (HX + T + d)), y0, 0], [Math.max(s * (HX + d), s * (HX + T + d)), y1, BACK - T + d],
			(face, x, y, z) => skirt(z, y, face != outer), [outer, inner, 'front'].concat(k == 2 ? ['down'] : []))
	}
})

// ---------------------------------------------------------------- sleeves
for (const s of [-1, 1]) {
	const side = s < 0 ? 'Right' : 'Left', outer = s < 0 ? 'right' : 'left', inner = s < 0 ? 'left' : 'right'
	const arm = kit.roots(`biped${side}Arm`, `armor${side}Arm`, [s * 5, 22, 0])
	const sleeve = kit.bone(`${id}_sleeve_${s < 0 ? 'r' : 'l'}`, [s * 5, 22, 0], arm)
	const cloth = (face, x, y, z) => {
		if (face == 'up') return pick(COAT, 0)
		if (face == 'down') return pick(GREEN, 3)                 // the lining
		let level = 1 + fold(face == outer || face == inner ? z + 0.5 : Math.abs(x))
		if (y > 24.25) level = 0
		if (face == inner) level = 3
		return pick(COAT, level)
	}
	kit.box(sleeve, 'sleeve', [Math.min(s * 3.5, s * 8.5), 17.5, -2.5], [Math.max(s * 3.5, s * 8.5), 24.75, 2.5], cloth,
		['front', 'back', outer, inner, 'up'])
	kit.box(sleeve, 'bell', [Math.min(s * 3.5, s * 9), 14, -3], [Math.max(s * 3.5, s * 9), 17.5, 3],
		(face, x, y, z) => y < 14.5 && face != 'down' && face != 'up' ? pick(COAT, 3) : cloth(face, x, y, z))
}
return await kit.finish(here, o.pictures && path.resolve(String(o.pictures)))
