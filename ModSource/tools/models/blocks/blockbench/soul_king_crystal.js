// The Soul King sealed in his crystal (block bleachmod:soul_king_crystal, the heart of the Royal Palace), as one
// animated GeckoLib block model, made in Blockbench (GeckoBench). Self-contained: it copies the few helpers it needs
// (box painting, texture packing, keyframe ordering) so it depends on no other script here.
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\blocks\blockbench\soul_king_crystal.js
//
// Writes geckolib/models/block/soul_king_crystal.geo.json, geckolib/animations/block/soul_king_crystal.animation.json,
// textures/block/soul_king_crystal.png and _glowmask.png, and soul_king_crystal.bbmodel beside this script.
//
// Look (Bleach Wiki, "Soul King", Appearance and Trivia; the owner's still of the anime scene where Yhwach reaches him;
// Research/ResearchLibrary.md): the Soul King has no arms or legs, dark slicked-back hair and no eyebrows, and is
// sealed in a crystal hung by four wires in a large room. In that scene the crystal is a long hexagonal bipyramid (a
// six-sided prism with long points above and below), glowing crimson, hot pink where thinnest, cloudy with darker
// blotches, and he is only a dark upright shape inside; sharp red shards float round it. So: that gem, built of flat
// facets turned into place, hanging clear of the floor on four thin wires in two pairs that pierce the upper slopes
// of its top point and run nearly straight up to the top of the block's 6-block-high box, where the palace's
// ceiling holds them. No dais. Inside, filling most of its height, the Soul King as a dim figure: closed eyes only
// just seen, hair combed back to the shoulders, a high collar, a dark robe, empty sleeves hanging limp, the robe
// tapering to a ragged hem where legs would be. A ragged patch of the front face is a little clearer and the back
// face glows, so his shape shows. The crystal's pixels are partly transparent, so the block entity renderer draws it
// with RenderTypes.entityTranslucent(texture). Rims, bright blotches, streaks and the shards are on the glow mask.
//
// Coordinates: pixels, the origin is the middle of the bottom of the block, X east, Y up, -Z north (the figure faces
// north). Within 3 x 3 blocks and 6 high. One texture pixel per unit, hard-edged pixel art.
//
// Animation:
//   idle  loop, 16 s  the shards orbit once, bob and spin; the crystal's glow shell breathes twice; he is still.
const fs = require('node:fs'), path = require('node:path')
const here = path.resolve('ModSource/tools/models/blocks/blockbench')
const assets = path.resolve(here, '../../../../src/main/resources/assets/bleachmod')
const ID = 'soul_king_crystal', TW = 512, TH = 512

// ================================================================ the kit (after geokit.js, copied, not shared)
const FACES = { front: 'north', back: 'south', right: 'east', left: 'west', up: 'up', down: 'down' }
bb.newProject('geckolib_model', { name: ID, model_identifier: ID, texture_width: TW, texture_height: TH, box_uv: false, model_type: 'block' })
const canvas = document.createElement('canvas'); canvas.width = TW; canvas.height = TH
const ctx = canvas.getContext('2d')
const glowCanvas = document.createElement('canvas'); glowCanvas.width = TW; glowCanvas.height = TH
const glowCtx = glowCanvas.getContext('2d')
const pack = { x: 1, y: 1, row: 0 }
function bone(name, pivot, parent, rotation) {
	const g = new Group({ name, origin: pivot.slice(), rotation: rotation ? rotation.slice() : [0, 0, 0] })
	if (parent) g.addTo(parent)
	return g.init()
}
function place(w, h) {
	if (pack.x + w + 1 > TW) { pack.x = 1; pack.y += pack.row + 1; pack.row = 0 }
	if (pack.y + h + 1 > TH) throw new Error(`The ${TW} x ${TH} texture is too small.`)
	const spot = [pack.x, pack.y]
	pack.x += w + 1
	pack.row = Math.max(pack.row, h)
	return spot
}
const css = (c) => (Array.isArray(c) ? `rgba(${Math.round(c[0])},${Math.round(c[1])},${Math.round(c[2])},${(c[3] ?? 255) / 255})` : c)
/** A box from lo to hi; paint(face, x, y, z, lo, hi) -> colour, [r, g, b, a], null (a hole) or {c, glow}. */
function box(b, name, lo, hi, paint, seen) {
	const [x0, y0, z0] = lo, [x1, y1, z1] = hi
	const faces = {}
	for (const [mine, theirs] of Object.entries(FACES)) {
		if (seen && !seen.includes(mine)) { faces[theirs] = { texture: null, uv: [0, 0, 0, 0] }; continue }
		const level = mine == 'up' || mine == 'down', across = mine == 'front' || mine == 'back'
		const width = level || across ? x1 - x0 : z1 - z0, height = level ? z1 - z0 : y1 - y0
		const w = Math.max(1, Math.round(width)), h = Math.max(1, Math.round(height))
		const [u, v] = place(w, h)
		faces[theirs] = { uv: [u, v, u + w, v + h] }
		for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
			const a = (i + 0.5) / w * width, bb_ = (j + 0.5) / h * height
			let x, y, z
			if (theirs == 'north') { x = x1 - a; y = y1 - bb_; z = z0 }
			else if (theirs == 'south') { x = x0 + a; y = y1 - bb_; z = z1 }
			else if (theirs == 'east') { x = x1; y = y1 - bb_; z = z1 - a }
			else if (theirs == 'west') { x = x0; y = y1 - bb_; z = z0 + a }
			else if (theirs == 'up') { x = x0 + a; y = y1; z = z0 + bb_ }
			else { x = x0 + a; y = y0; z = z1 - bb_ }
			let c = paint(mine, x, y, z, lo, hi)
			if (!c) continue
			const glow = !Array.isArray(c) && typeof c == 'object' && c.glow
			if (!Array.isArray(c) && typeof c == 'object') c = c.c
			ctx.fillStyle = css(c)
			ctx.fillRect(u + i, v + j, 1, 1)
			if (glow) { glowCtx.fillStyle = css(c); glowCtx.fillRect(u + i, v + j, 1, 1) }
		}
	}
	const cube = new Cube({ name, from: [x0, y0, z0], to: [x1, y1, z1], origin: b.origin.slice(), box_uv: false, faces }).addTo(b).init()
	cube.autouv = 0
	return cube
}
function ordered(o) {                                                 // keyframe times in time order, "2.0" style
	if (!o || typeof o != 'object' || Array.isArray(o)) return o
	const keys = Object.keys(o)
	if (keys.length && keys.every((k) => k !== '' && !isNaN(Number(k)))) {
		const out = {}
		for (const k of keys.sort((a, b) => Number(a) - Number(b))) {
			const n = Number(k)
			out[Number.isInteger(n) ? n.toFixed(1) : String(n)] = ordered(o[k])
		}
		return out
	}
	const out = {}
	for (const k of keys) out[k] = ordered(o[k])
	return out
}
const hash = (x, y, z) => {
	let h = Math.imul(Math.floor(x * 2) + 0x9e37, 73856093) ^ Math.imul(Math.floor(y * 2) + 77, 19349663) ^ Math.imul(Math.floor(z * 2) + 5, 83492791)
	h = Math.imul(h ^ (h >>> 13), 0x5bd1e995)
	return ((h ^ (h >>> 15)) >>> 0) / 4294967296
}
const hex = (s, a = 255) => [parseInt(s.slice(1, 3), 16), parseInt(s.slice(3, 5), 16), parseInt(s.slice(5, 7), 16), a]
/** The face's own coordinates: u across (left to right as seen), v up, and their ranges. */
function faceUV(face, x, y, z, lo, hi) {
	const flat = face == 'up' || face == 'down', across = face == 'front' || face == 'back'
	return {
		u: flat || across ? x : z, u0: flat || across ? lo[0] : lo[2], u1: flat || across ? hi[0] : hi[2],
		v: flat ? z : y, v0: flat ? lo[2] : lo[1], v1: flat ? hi[2] : hi[1],
	}
}
const pick = (ramp, x, y, z) => { const h = hash(x, y, z); return h < 0.18 ? ramp[0] : h < 0.82 ? ramp[1] : ramp[2] }

// ================================================================ materials
// He is a dark shape seen through red crystal: everything low and dim, the gold and white only just there.
const SKIN = ['#5a3e44', '#4c343a', '#3e2a30', '#2c1c22'].map((s) => hex(s))       // a dim face, half lost
const HAIR = ['#2e2026', '#180f14', '#0c070a'].map((s) => hex(s))                   // sheen, dark, deepest
const R_HI = hex('#2c1820'), R_MID = hex('#1c0e14'), R_NOISE = hex('#221118'), R_LO = hex('#12070c'), R_CREASE = hex('#0a0306')
const VOID = hex('#050204')                                                         // inside an empty sleeve or hem
const TRIM = hex('#3a2020'), TRIM_D = hex('#2c1818')                                 // the robe's edge, barely lighter
const PLUM = hex('#2a1018'), PLUM_HI = hex('#361420')
const WHITE = hex('#462e34'), WHITE_SH = hex('#38242a')                             // the under-kimono, dimmed
const RED = {                                                                       // the crystal (anime: red when Yhwach reaches it)
	rim: [255, 150, 184, 235], spark: [255, 214, 226, 255], hot: [255, 120, 160, 160],
	bright: [255, 70, 112, 150], mid: [236, 38, 76, 140], deep: [204, 22, 60, 150], blotch: [134, 10, 40, 180],
}
const METAL = [hex('#9a9ca6'), hex('#74767f'), hex('#5a5c64')]

/**
 * The outer robe: near-black indigo with a crease every 4 pixels and a lit fold beside it. o.open: the bottom is a
 * dark hole (nothing inside); o.cuff: a gold edge and a plum band at the bottom; o.tatter: the hem is ragged.
 */
function robe(o = {}) {
	return (f, x, y, z, lo, hi) => {
		if (f == 'down') return o.open ? VOID : R_LO
		const { u, u0, u1, v, v0, v1 } = faceUV(f, x, y, z, lo, hi)
		if (f == 'up') return hash(x, y, z) < 0.2 ? R_HI : R_MID
		if (o.tatter) {
			const tail = Math.floor(hash(Math.floor(u) + (f == 'back' ? 31 : f == 'left' ? 57 : f == 'right' ? 83 : 0), 0, 7) * 3)
			if (v - v0 < 2 - tail) return null
			if (v - v0 < 3 - tail) return R_LO
		}
		if (o.cuff && v < v0 + 1) return TRIM
		if (o.cuff && v < v0 + 2.5) return v > v0 + 2 ? PLUM_HI : PLUM
		const k = ((Math.floor(u) % 4) + 4) % 4
		let c = k == 0 ? R_CREASE : k == 1 ? R_HI : hash(x, y, z) < 0.15 ? R_NOISE : R_MID
		if (o.inner && f == o.inner) c = k == 0 ? R_CREASE : R_LO                      // the side that faces his body
		if (u1 - u0 >= 3 && (u < u0 + 1 || u > u1 - 1)) c = R_CREASE                    // a crisp dark outline
		if (o.lit && v > v1 - 1) c = R_HI
		return c
	}
}
/** The white under-kimono showing in a V that opens upward from the sash to the collar, with a gold edge. */
const vHalf = (y) => 0.8 + (y - 30) * 0.24
function vNeck(base) {
	return (f, x, y, z, lo, hi) => {
		if (f != 'front') return base(f, x, y, z, lo, hi)
		const d = Math.abs(x), w = vHalf(y)
		if (y > 30 && d < w) {
			if (d > w - 1) return TRIM
			if (d > w - 2.2) return WHITE
			return y > 45 ? SKIN[1] : WHITE_SH                                           // the throat, then the crossing collars
		}
		return base(f, x, y, z, lo, hi)
	}
}
/** The robe's front edge, right over left, running down from the V to the hem. */
function seam(base) {
	return (f, x, y, z, lo, hi) => {
		const c = base(f, x, y, z, lo, hi)
		if (f != 'front' || !c) return c
		if (x >= 0.5 && x < 1.5) return TRIM
		if (x >= 1.5 && x < 2.5) return R_LO
		return c
	}
}

// ================================================================ the Soul King (still: nothing animates him)
const root = bone(ID, [0, 0, 0])
const king = bone('soul_king', [0, 15, 0], root)

// the face: 11 x 11, row 0 at the top; closed eyes, no brows, a thin mouth, hollow cheeks
const FACE = (face, x, y, z, lo, hi) => {
	if (face != 'front') return face == 'up' ? HAIR[1] : pick(SKIN, x, y, z)
	const row = Math.floor(hi[1] - y), col = Math.floor(x - lo[0])
	const eye = (col >= 2 && col <= 4) || (col >= 6 && col <= 8)
	if (row == 0) return HAIR[1]                                                     // the hairline, combed straight back
	if (row == 1 && (col <= 1 || col >= 9)) return HAIR[1]
	if (row == 1 && (col == 2 || col == 8)) return HAIR[0]
	if (row == 3 && (col == 1 || col == 9)) return SKIN[2]                           // the temples; no brows
	if (row == 4 && eye) return col == 2 || col == 8 ? SKIN[2] : SKIN[0]             // the upper lid
	if (row == 5 && eye) return SKIN[3]                                              // shut, only just seen
	if (row == 6 && (col == 2 || col == 8)) return SKIN[3]                           // the sockets sink
	if (row == 6 && col == 5) return SKIN[0]
	if (row == 7 && (col == 4 || col == 6)) return SKIN[3]
	if (row == 7 && col == 5) return SKIN[2]
	if ((row == 7 || row == 8) && (col == 1 || col == 9)) return SKIN[3]             // hollow cheeks
	if (row == 9 && col >= 4 && col <= 6) return SKIN[3]                             // a thin closed mouth
	if (row == 9 && (col == 3 || col == 7)) return SKIN[2]
	if (row == 10) return col == 5 ? SKIN[0] : col <= 1 || col >= 9 ? SKIN[3] : SKIN[2]
	if (col == 0 || col == 10) return SKIN[2]
	return row == 2 ? SKIN[0] : SKIN[1]
}
// hair: dark, combed back in lines, hanging straight to the shoulders behind
const HAIR_PAINT = (f, x, y, z, lo, hi) => {
	const across = f == 'up' || f == 'down' || f == 'front' || f == 'back' ? x : z
	const line = ((Math.floor(across + 0.5) % 3) + 3) % 3 == 0
	if (f == 'front') return ((Math.floor(x + 0.5) % 3) + 3) % 3 == 0 ? HAIR[0] : HAIR[1]
	if (f == 'down') return HAIR[2]
	return line ? HAIR[0] : hash(x, y, z) < 0.25 ? HAIR[2] : HAIR[1]
}
// the robe, from the ragged hem up; no legs below it, no hands in the sleeves
box(king, 'hem', [-6, 15, -3.2], [6, 22, 4.2], seam(robe({ open: true, tatter: true })))
box(king, 'skirt', [-7, 22, -3.6], [7, 28, 4.6], seam(robe({ open: true })))
box(king, 'body', [-7.5, 28, -4], [7.5, 42, 5], vNeck((f, x, y, z, lo, hi) => {
	if (f != 'up' && f != 'down' && y < 30) return y > 29 ? PLUM_HI : PLUM               // the sash
	return seam(robe())(f, x, y, z, lo, hi)
}))
for (const s of [1, -1]) {
	const side = s > 0 ? 'l' : 'r'
	const hang = bone(`sleeve_${side}`, [s * 8.6, 43, 0], king, [0, 0, s * 4])        // hangs limp, a little out from the body
	const lo = [s > 0 ? 7.4 : -10.0, 22, -4.6], hi = [s > 0 ? 10.0 : -7.4, 43, 4.2]
	const plain = robe({ open: true, cuff: true, inner: s > 0 ? 'left' : 'right' })
	box(hang, 'sleeve', lo, hi, (f, x, y, z, lo_, hi_) => {
		const c = plain(f, x, y, z, lo_, hi_)
		if (f == 'front' && c && y > 24.5 && (s > 0 ? x < lo_[0] + 1 : x > hi_[0] - 1)) return R_CREASE   // the gap to the body
		return c
	})
}
box(king, 'shoulders', [-9.6, 42, -4.3], [9.6, 48, 5.3], vNeck(robe({ lit: true })))
box(king, 'shoulder_top', [-8, 48, -3.8], [8, 49, 4.8], robe(), ['front', 'back', 'right', 'left', 'up'])
// the high stand-up collar framing his head from the sides and behind
const COLLAR = (inner) => (f, x, y, z, lo, hi) => {
	if (f == 'up' || y > hi[1] - 1) return TRIM
	if (f == inner) return y > hi[1] - 2 ? PLUM_HI : PLUM
	if (f == 'front') return TRIM_D
	return robe()(f, x, y, z, lo, hi)
}
box(king, 'collar_l', [6.0, 46, -2.6], [7.2, 54, 6.3], COLLAR('left'))
box(king, 'collar_r', [-7.2, 46, -2.6], [-6.0, 54, 6.3], COLLAR('right'))
box(king, 'collar_back', [-7.2, 46, 6.3], [7.2, 55, 7.4], COLLAR('front'))
box(king, 'neck', [-2.2, 48, -2.4], [2.2, 53, 2.0], (f, x, y, z) => (f == 'front' && y < 50 ? SKIN[2] : SKIN[1]))
box(king, 'head', [-5.5, 53, -4.6], [5.5, 64, 4.4], FACE)
box(king, 'hair_cap', [-5.8, 63.2, -4.4], [5.8, 65.0, 5.6], HAIR_PAINT)
box(king, 'hair_crown', [-5.0, 65.0, -2.6], [5.0, 65.8, 5.2], HAIR_PAINT, ['front', 'back', 'right', 'left', 'up'])
box(king, 'hair_back', [-5.9, 47, 4.4], [5.9, 63.2, 6.3], HAIR_PAINT)
box(king, 'hair_side_l', [5.5, 51.5, -0.8], [6.0, 63.2, 4.4], HAIR_PAINT)
box(king, 'hair_side_r', [-6.0, 51.5, -0.8], [-5.5, 63.2, 4.4], HAIR_PAINT)

// ================================================================ the crystal: a long six-sided gem, pointed above and below
// Built of flat facets (zero-thickness planes, painted on their outer side): six upright faces of the prism and six
// triangles for each point, turned into place by bones. A flat face looks north. Hard pixel edges throughout.
const SIDE = 19.5, APO = SIDE * Math.sqrt(3) / 2                                  // hexagon side and apothem, pixels
const TIP0 = 4, TIP1 = 90, MID0 = 25.5, MID1 = 68.5                               // tips, and the prism between: points a quarter
                                                                                    // each; widest (2 x SIDE) : height = 1 : 2.2
const crystal = bone('crystal', [0, 0, 0], root)
/** Value noise on a coarse grid (cell pixels), 0..1, so blotches come out as large clusters with hard pixel edges. */
function cloud(u, v, cell, seed) {
	const gu = Math.floor(u / cell), gv = Math.floor(v / cell), fu = u / cell - gu, fv = v / cell - gv
	const n = (i, j) => hash(gu + i + seed * 7.3, gv + j, seed)
	const top = n(0, 0) * (1 - fu) + n(1, 0) * fu, bot = n(0, 1) * (1 - fu) + n(1, 1) * fu
	return top * (1 - fv) + bot * fv
}
/**
 * Red spirit crystal, lit from inside: mid-to-bright crimson, hot pink along the rims and toward the thin points, a few
 * large cloudy maroon blotches. Nearly all of it is on the glow mask. k seeds each facet's own pattern; tip: a point
 * (up or down); window 'front': a ragged patch over him is clearer and does not glow, so his shadow shows.
 */
function RUBY(k, o = {}) {
	return (face, x, y, z, lo, hi) => {
		if (face != 'front') return null
		const u = x, v = y
		const t = o.tip == null ? -1 : o.up ? (y - lo[1]) / (hi[1] - lo[1]) : (hi[1] - y) / (hi[1] - lo[1])
		if (t >= 0 && Math.abs(x) > (SIDE / 2) * (1 - t) + 0.01) return null               // the triangle of a point
		const half = t >= 0 ? (SIDE / 2) * (1 - t) : SIDE / 2
		const rim = x > half - 1                                                       // one edge per facet: thin, never doubled
		if (o.shell) return rim ? { c: [255, 120, 160, 90], glow: true } : null
		if (rim) return { c: RED.rim, glow: true }
		const clear = o.window == 'front' && (u / 9) ** 2 + ((v - 41) / 27) ** 2 + (cloud(u + 40, v, 3, 5) - 0.5) * 0.6 < 1
		let n = cloud(u + 40, v, 7, k) * 0.75 + cloud(u + 40, v, 3, k + 40) * 0.25
		if (t >= 0) n += 0.3 * t + 0.1                                                  // brighter where it is thinnest
		if (o.window == 'back') n += 0.15
		let c = n < 0.3 ? RED.blotch : n < 0.45 ? RED.deep : n < 0.72 ? RED.mid : n < 0.9 ? RED.bright : RED.hot
		if (hash(x + k * 13, y, k) < 0.002) c = RED.spark
		if (clear) return c == RED.bright || c == RED.hot ? { c: [c[0], c[1], c[2], 110], glow: true } : [c[0], c[1], c[2], Math.round(c[3] * 0.6)]
		return c == RED.blotch ? c : { c, glow: true }
	}
}
const TIP_H = MID0 - TIP0, TOP_H = TIP1 - MID1
const slantUp = Math.hypot(APO, TOP_H), tiltUp = (Math.atan2(APO, TOP_H) * 180) / Math.PI
const slantDown = Math.hypot(APO, TIP_H), tiltDown = (Math.atan2(APO, TIP_H) * 180) / Math.PI
function gem(parent, prefix, grow, paint) {
	const a = APO + grow, s = SIDE * (a / APO)
	for (let k = 0; k < 6; k++) {
		const turn = bone(`${prefix}_${k}`, [0, 0, 0], parent, [0, k * 60, 0])
		box(turn, 'face', [-s / 2, MID0, -a], [s / 2, MID1, -a], paint(k, {}), ['front'])
		if (grow) continue
		const top = bone(`${prefix}_${k}_top`, [0, MID1, -a], turn, [tiltUp, 0, 0])
		box(top, 'point', [-s / 2, MID1, -a], [s / 2, MID1 + slantUp, -a], paint(k + 6, { tip: true, up: true }), ['front'])
		const bot = bone(`${prefix}_${k}_bottom`, [0, MID0, -a], turn, [-tiltDown, 0, 0])
		box(bot, 'point', [-s / 2, MID0 - slantDown, -a], [s / 2, MID0, -a], paint(k + 12, { tip: true, up: false }), ['front'])
	}
}
gem(crystal, 'facet', 0, (k, o) => RUBY(k, { ...o, window: k == 0 ? 'front' : k == 3 ? 'back' : null }))
// a bright core behind him, in hard steps, so his shape stands dark against it (breathes)
const core = bone('heart_light', [0, 45, 8], crystal)
const CORE = (face, x, y, z, lo, hi) => {
	const r = Math.hypot(x / 9.5, (y - 45) / 21) + (cloud(x + 40, y, 3, 77) - 0.5) * 0.12
	if (r > 1) return null
	return { c: r < 0.45 ? [255, 190, 206, 210] : r < 0.75 ? [255, 120, 156, 170] : [246, 60, 100, 120], glow: true }
}
box(core, 'core', [-9.5, 24, 7.8], [9.5, 66, 7.8], CORE, ['front'])
// the glow shell: the rims and a few sparks, a little outside the prism; it swells and settles (breathes)
const shell = bone('crystal_glow', [0, (MID0 + MID1) / 2, 0], crystal)
gem(shell, 'glow', 0.7, (k, o) => RUBY(k, { ...o, shell: true }))

// ================================================================ four thin wires, in two pairs, from the upper slopes of
// the top point nearly straight up to the top of the block's box (6 blocks), where the palace's ceiling holds them
const TOP = 96, AT_Y = 80
const wires = bone('wires', [0, 0, 0], root)
const WIRE = (f, x, y) => (f == 'up' || f == 'down' ? METAL[1] : Math.floor(y) % 4 == 0 ? METAL[0] : Math.floor(y) % 4 == 2 ? METAL[2] : METAL[1])
for (const deg of [60, 120, 240, 300]) {
	const phi = (deg * Math.PI) / 180, r = APO * (1 - (AT_Y - MID1) / TOP_H) - 0.4   // just inside the facet it pierces
	const px = -Math.sin(phi) * r, pz = -Math.cos(phi) * r
	const qx = px * 1.25, qz = pz * 1.25                                           // the top end, a little further out
	const dx = qx - px, dz = qz - pz, rise = TOP - AT_Y
	const len = Math.hypot(dx, dz, rise), tilt = (Math.atan2(Math.hypot(dx, dz), rise) * 180) / Math.PI
	const turn = (Math.atan2(dx, dz) * 180) / Math.PI
	const tag = `${pz < 0 ? 'n' : 's'}${px < 0 ? 'w' : 'e'}`
	const yaw = bone(`wire_${tag}`, [px, AT_Y, pz], wires, [0, turn, 0])
	const lean = bone(`wire_${tag}_lean`, [px, AT_Y, pz], yaw, [tilt, 0, 0])
	box(lean, 'wire', [px - 0.3, AT_Y, pz - 0.3], [px + 0.3, AT_Y + len, pz + 0.3], WIRE)
}

// ================================================================ sharp red shards floating round it (they orbit and bob)
const orbit = bone('orbit', [0, 0, 0], root)
const SHARDS = [                                                                   // [angle, radius, height, length]
	[20, 22.5, 31, 7], [140, 22.5, 53, 8], [260, 22.5, 41, 7], [90, 22.5, 62, 6],
	[80, 17, 12, 6], [200, 16, 82, 7], [320, 17, 86, 6], [300, 15, 8, 5], [170, 19, 16, 6], [40, 15, 80, 5],
]
const SHARD = (f, x, y, z, lo, hi) => {
	const { u, u0, u1, v, v0, v1 } = faceUV(f, x, y, z, lo, hi)
	const tt = (v - v0) / (v1 - v0), w = (u1 - u0) / 2, cu = (u0 + u1) / 2
	const reach = w * (tt < 0.3 ? tt / 0.3 : (1 - tt) / 0.7)                       // a sliver: short below, long point above
	const d = (f == 'back' ? -1 : 1) * (u - cu)
	if (Math.abs(u - cu) > reach + 0.3) return null
	return { c: d > reach - 0.9 || tt > 0.8 ? RED.rim : d < 0 ? RED.mid : RED.bright, glow: true }
}
SHARDS.forEach(([deg, R, y, len], k) => {
	const a = (deg * Math.PI) / 180, x = Math.sin(a) * R, z = -Math.cos(a) * R
	const m = bone(`shard_${k}`, [x, y, z], orbit)
	const spin = bone(`shard_${k}_spin`, [x, y, z], m, [0, deg * 1.7 % 90, 0])
	const tilt = bone(`shard_${k}_tilt`, [x, y, z], spin, [0, 0, (k % 2 ? -1 : 1) * (25 + (k * 11) % 30)])
	const w = Math.max(2, len * 0.36)
	box(tilt, 'sliver', [x - w / 2, y - len / 2, z - 0.25], [x + w / 2, y + len / 2, z + 0.25], SHARD, ['front', 'back'])
})

// ================================================================ animation
const t = (s) => String(Math.round(s * 1000) / 1000)
const key = (v, easing) => (easing ? { vector: v, easing } : { vector: v })
// Bedrock animation files turn x and y the other way from Blockbench and count x the other way; R and P convert.
const R = (x, y, z) => [-x || 0, -y || 0, z || 0], P = (x, y, z) => [-x || 0, y || 0, z || 0]
const LOOP = 16
const idle = {}
idle.orbit = { rotation: { '0': key(R(0, 0, 0)), [t(LOOP)]: key(R(0, 360, 0)) } }
const wave = (period, amp, make, phase = 0) => {                       // keys at the extremes of a sine, eased, looping
	const out = {}
	const n = Math.round(LOOP / (period / 2))
	for (let i = 0; i <= n; i++) out[t(i * period / 2)] = key(make(((i + phase) % 2) ? amp : -amp), i ? 'easeInOutSine' : undefined)
	return out
}
SHARDS.forEach((_, k) => {
	idle[`shard_${k}`] = { position: wave(k % 2 ? 8 : 16, 1.2, (a) => P(0, a, 0), k % 2) }
	idle[`shard_${k}_spin`] = { rotation: { '0': key(R(0, 0, 0)), [t(LOOP)]: key(R(0, (k % 2 ? -1 : 1) * 360, 0)) } }
})
idle.heart_light = { scale: { '0': key([0.94, 0.96, 1]), [t(LOOP / 4)]: key([1.04, 1.03, 1], 'easeInOutSine'), [t(LOOP / 2)]: key([0.94, 0.96, 1], 'easeInOutSine'),
	[t(LOOP * 3 / 4)]: key([1.04, 1.03, 1], 'easeInOutSine'), [t(LOOP)]: key([0.94, 0.96, 1], 'easeInOutSine') } }
idle.crystal_glow = { scale: { '0': key([1, 1, 1]), [t(LOOP / 4)]: key([1.02, 1.01, 1.02], 'easeInOutSine'), [t(LOOP / 2)]: key([1, 1, 1], 'easeInOutSine'),
	[t(LOOP * 3 / 4)]: key([1.02, 1.01, 1.02], 'easeInOutSine'), [t(LOOP)]: key([1, 1, 1], 'easeInOutSine') } }

const animations = { format_version: '1.8.0', animations: { idle: { loop: true, animation_length: LOOP, bones: idle } } }

// ================================================================ write and check
const png = (c, file) => fs.writeFileSync(file, Buffer.from(c.toDataURL('image/png').split(',')[1], 'base64'))
await bb.addTexture(`${ID}.png`, canvas)
const geoFile = path.join(assets, 'geckolib', 'models', 'block', `${ID}.geo.json`)
const animFile = path.join(assets, 'geckolib', 'animations', 'block', `${ID}.animation.json`)
const texFile = path.join(assets, 'textures', 'block', `${ID}.png`)
fs.mkdirSync(path.dirname(geoFile), { recursive: true })
fs.mkdirSync(path.dirname(animFile), { recursive: true })
bb.save(path.join(here, `${ID}.bbmodel`))
bb.exportGeo(geoFile)
bb.exportTexture(texFile)
png(glowCanvas, path.join(assets, 'textures', 'block', `${ID}_glowmask.png`))
fs.writeFileSync(animFile, JSON.stringify(ordered(animations), null, '\t') + '\n')
const check = bb.check([geoFile, animFile], { strict: true })
const m = bb.measure()
return `${ID}: ${m.bones} bones, ${m.cubes} cubes, texture ${TW} x ${TH} (used to row ${pack.y + pack.row}); size ${JSON.stringify(m.blocks ?? m)}; GeckoLib loader: ${check.errors} errors, ${check.warnings} warnings`
