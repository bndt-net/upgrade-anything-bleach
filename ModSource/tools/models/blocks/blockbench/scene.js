// Pictures of several block models standing together, as a built multiblock looks in the world.
//
//   D:\ResourceLibraries\geckobench.cmd run ModSource\tools\models\blocks\blockbench\scene.js -- <scene> <out.png>
//
// <scene>: great_forge, sekkiseki_bars, senkaimon, surrender_shrine (and *_formed: with the built model drawn over it). Each placement is a block model (models/block/<name>.json, with
// its parents) at a block position, turned by y like a blockstate variant. Nothing is written into the mod.
const path = require('node:path'), fs = require('node:fs')
const here = path.resolve('ModSource/tools/models/blocks/blockbench')
const assets = path.resolve(here, '../../../../src/main/resources/assets')
const vanilla = path.resolve(here, '../../../../../References/ModdingDocs/minecraft-sources-26.3/assets')
const list = args.filter((a) => a != '--')
const [which, out] = list
if (!which || !out) bb.fail('Usage: scene.js -- <scene> <out.png>')

const S = {}
S.great_forge = () => {
	const p = []
	for (let x = -3; x <= 3; x++) for (let z = -3; z <= 3; z++) p.push([x || z ? 'forge_brick' : 'forge_heart_kindled', x, 0, z])
	p.push(['soul_forge_4', 0, 1, -2, 180], ['forge_anvil', 0, 1, 0, 90], ['quench_trough', 0, 1, 2], ['bellows', -1, 1, -2, 90])
	for (const sx of [-3, 3]) for (const sz of [-3, 3]) {
		for (let y = 1; y <= 3; y++) p.push(['forge_brick', sx, y, sz])
		p.push(['spirit_lantern', sx, 4, sz])
	}
	for (let y = 3; y <= 5; y++) p.push(['forge_brick', 0, y, -2])
	return p
}
S.sekkiseki_bars = () => {
	// a wall of three blocks with a corner, and one block standing alone
	const p = []
	const bars = (x, z, sides) => {
		p.push(['sekkiseki_bars_post', x, 0, z])
		for (const [side, y] of [['north', 0], ['east', 90], ['south', 180], ['west', 270]]) if (sides.includes(side)) p.push(['sekkiseki_bars_arm', x, 0, z, y])
	}
	bars(0, 0, ['east']); bars(1, 0, ['east', 'west']); bars(2, 0, ['west', 'south']); bars(2, 1, ['north'])
	bars(-2, 1, [])
	return p
}
S.senkaimon = () => {
	// a 2 wide, 3 high gate along x, as SenkaimonShape builds it: threshold under, pillars at the sides, lintel over
	const p = []
	for (let x = -1; x <= 2; x++) p.push(['senkaimon_threshold', x, -1, 0])
	for (let y = 0; y < 3; y++) for (const x of [-1, 2]) {
		p.push(['senkaimon_frame', x, y, 0])
		if (y == 0) p.push(['senkaimon_frame_base', x, y, 0])
		if (y == 2) p.push(['senkaimon_frame_cap', x, y, 0])
	}
	for (let x = -1; x <= 2; x++) {
		p.push(['senkaimon_lintel', x, 3, 0])
		if (x == -1) p.push(['senkaimon_lintel_tip', x, 3, 0])
		if (x == 2) p.push(['senkaimon_lintel_tip', x, 3, 0, 180])
	}
	for (let y = 0; y < 3; y++) for (const x of [0, 1]) p.push([which.endsWith('closed') ? 'shoji_door' : 'senkaimon_light', x, y, 0])
	return p
}
S.senkaimon_closed = S.senkaimon
S.surrender_shrine = () => {
	// SurrenderShrine in rotation 0, the altar at the origin facing south, toward the mat the player kneels on
	const p = []
	for (let x = -2; x <= 2; x++) for (let z = -1; z <= 3; z++) p.push(['ishidatami', x, -1, z])
	p.push(['surrender_altar', 0, 0, 0, 180], ['incense_burner', 0, 0, 1], ['meditation_mat', 0, 0, 2])
	for (const x of [-2, 2]) for (const z of [-1, 3]) p.push(['vermilion_pillar', x, 0, z], ['vermilion_pillar', x, 1, z], ['spirit_lantern', x, 2, z])
	return p
}
S.surrender_shrine_formed = S.surrender_shrine
S.great_forge_formed = S.great_forge
S.layout = S.great_forge
// GeckoLib models drawn over a scene: [geo name, block x, block y, block z] (origin: the middle of that block's bottom)
const OVERLAY = { great_forge_formed: [['great_forge', 0, 0, 0]], surrender_shrine_formed: [['surrender_shrine', 0, 0, 0]] }
if (which.startsWith('only:')) S[which] = () => [[which.slice(5), 0, 0, 0, 90]]   // one model, for checking
if (!S[which]) bb.fail(`No scene ${which}`)

function modelFile(ref) {
	const [ns, rest] = ref.includes(':') ? ref.split(':') : ['minecraft', ref]
	const root = ns == 'bleachmod' ? assets : vanilla
	return path.join(root, ns, 'models', rest + '.json')
}
function load(ref) {
	// elements from the nearest model that has them, textures merged down the parent chain
	let textures = {}, elements = null, cur = ref
	while (cur) {
		const file = modelFile(cur)
		if (!fs.existsSync(file)) break
		const m = JSON.parse(fs.readFileSync(file, 'utf8'))
		textures = { ...(m.textures || {}), ...textures }
		if (!elements && m.elements) elements = m.elements
		cur = m.parent
	}
	const name = (t) => (t && typeof t == 'object' ? t.sprite : t)      // a texture may be {sprite, force_translucent}
	const resolve = (t) => { let n = 0; t = name(t); while (t && t.startsWith('#') && n++ < 8) t = name(textures[t.slice(1)]); return t }
	return { elements: elements || [], resolve }
}
bb.newProject('free', { name: which })
const texCache = {}
async function texture(ref) {
	if (!ref) return null
	if (texCache[ref]) return texCache[ref]
	const [ns, rest] = ref.includes(':') ? ref.split(':') : ['minecraft', ref]
	const file = path.join(ns == 'bleachmod' ? assets : vanilla, ns, 'textures', rest + '.png')
	if (!fs.existsSync(file)) return null
	texCache[ref] = await bb.loadTexture(file)
	return texCache[ref]
}
const missing = new Set()
for (const [name, bx, by, bz, ry] of S[which]()) {
	const m = load('bleachmod:block/' + name)
	if (!m.elements.length) missing.add(name)
	const group = new Group({ name: `${name}_${bx}_${by}_${bz}`, origin: [bx * 16 + 8, by * 16 + 8, bz * 16 + 8] }).init()
	// turn the model by y (quarter turns clockwise seen from above, like a blockstate) by moving its elements
	const turns = (((ry || 0) / 90) % 4 + 4) % 4
	const turnPoint = (v) => { let [x, y, z] = v; for (let i = 0; i < turns; i++) [x, z] = [16 - z, x]; return [x, y, z] }
	const NEXT = { north: 'east', east: 'south', south: 'west', west: 'north', up: 'up', down: 'down' }
	for (const e of m.elements) {
		const faces = { north: null, south: null, east: null, west: null, up: null, down: null }
		for (const f of Object.keys(faces)) {
			const d = e.faces[f]
			const t = d && await texture(m.resolve(d.texture))
			let g = f
			for (let i = 0; i < turns; i++) g = NEXT[g]
			let rot = (d && d.rotation) || 0
			if (f == 'up') rot = (rot + turns * 90) % 360
			if (f == 'down') rot = (rot + 360 - turns * 90) % 360
			faces[g] = d && t ? { uv: d.uv || [0, 0, 16, 16], texture: t.uuid, rotation: rot } : { texture: null, uv: [0, 0, 0, 0] }
		}
		const p0 = turnPoint(e.from), p1 = turnPoint(e.to)
		const lo = [0, 1, 2].map((i) => Math.min(p0[i], p1[i])), hi = [0, 1, 2].map((i) => Math.max(p0[i], p1[i]))
		const off = (v) => [v[0] + bx * 16, v[1] + by * 16, v[2] + bz * 16]
		const data = { name: e.name || 'element', from: off(lo), to: off(hi), faces, autouv: 0, box_uv: false }
		if (e.rotation) {
			let axis = e.rotation.axis, angle = e.rotation.angle
			for (let i = 0; i < turns; i++) {
				if (axis == 'x') axis = 'z'
				else if (axis == 'z') { axis = 'x'; angle = -angle }
			}
			const r = [0, 0, 0]
			r['xyz'.indexOf(axis)] = angle
			data.rotation = r
			data.origin = off(turnPoint(e.rotation.origin))
		}
		const cube = new Cube(data).addTo(group).init()
		cube.autouv = 0
	}
}
for (const [name, bx, by, bz] of OVERLAY[which] || []) {
	// a .geo.json read by hand, the way Blockbench's Bedrock import reads it (x mirrored)
	const g = JSON.parse(fs.readFileSync(path.join(assets, 'bleachmod', 'geckolib', 'models', 'block', name + '.geo.json'), 'utf8'))['minecraft:geometry'][0]
	const t = await texture('bleachmod:block/' + name)
	t.uv_width = g.description.texture_width; t.uv_height = g.description.texture_height
	const [ox, oy, oz] = [bx * 16 + 8, by * 16, bz * 16 + 8]
	const groups = {}
	for (const b of g.bones) {
		const r = b.rotation || [0, 0, 0]
		const grp = new Group({ name: b.name, origin: [ox - b.pivot[0], oy + b.pivot[1], oz + b.pivot[2]], rotation: [-r[0], -r[1], r[2]] })
		if (b.parent && groups[b.parent]) grp.addTo(groups[b.parent])
		groups[b.name] = grp.init()
		for (const c of b.cubes || []) {
			const from = [ox - (c.origin[0] + c.size[0]), oy + c.origin[1], oz + c.origin[2]]
			const to = [from[0] + c.size[0], from[1] + c.size[1], from[2] + c.size[2]]
			const faces = {}
			for (const f of ['north', 'south', 'east', 'west', 'up', 'down']) {
				const d = c.uv && c.uv[f]
				faces[f] = d ? { uv: [d.uv[0], d.uv[1], d.uv[0] + d.uv_size[0], d.uv[1] + d.uv_size[1]], texture: t.uuid } : { texture: null, uv: [0, 0, 0, 0] }
			}
			const cube = new Cube({ name: 'geo', from, to, faces, autouv: 0, box_uv: false, origin: grp.origin.slice() }).addTo(grp).init()
			cube.autouv = 0
		}
	}
}
const pictures = []
const ANGLES = { layout: ['top', 'north'], great_forge_formed: ['isometric_right', 'isometric_left', 'north'], great_forge: ['isometric_right', 'isometric_left', 'north'],
	surrender_shrine: ['isometric_right', 'isometric_left', 'south'], surrender_shrine_formed: ['isometric_right', 'isometric_left', 'south'] }
for (const angle of ANGLES[which] || ['isometric_right', 'isometric_left']) {
	const r = await bb.render({ width: 900, height: 900, angle, margin: 1.15 })
	pictures.push(r.png)
}
const canvas = document.createElement('canvas')
canvas.width = 900 * pictures.length; canvas.height = 900
const ctx = canvas.getContext('2d')
ctx.fillStyle = '#8f97a6'; ctx.fillRect(0, 0, canvas.width, 900)
for (let i = 0; i < pictures.length; i++) {
	const img = new Image(); img.src = 'data:image/png;base64,' + pictures[i].toString('base64')
	await new Promise((ok, no) => { img.onload = ok; img.onerror = no })
	ctx.drawImage(img, i * 900, 0)
}
fs.mkdirSync(path.dirname(path.resolve(out)), { recursive: true })
fs.writeFileSync(path.resolve(out), Buffer.from(canvas.toDataURL('image/png').split(',')[1], 'base64'))
return `${which}: ${path.resolve(out)}` + (missing.size ? `; no elements: ${[...missing].join(', ')}` : '')
