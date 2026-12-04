# Hunter x Hunter mob skins (the 20 mobs as 3D models)

The 20 Hunter x Hunter mobs of Upgrade Arsenal used to be the plain player shape with a flat skin. Each is now a
3D model with its own hair, clothes and gear, and its own animations. None of this has been seen in the game yet,
only in rendered pictures (`UpgradeArsenal/tools/hxh_models/preview/models/_hxh_contact_sheet.png`).

Needs the `upgradearsenal-1.5.0.jar` (or newer) in the instance's `mods` folder. Use a creative world with cheats.
Summon with `/summon upgradearsenal:hxh_<name>`. The names:

- Friendly: `gon`, `killua`, `kurapika`, `leorio`, `netero`, `bisky`, `wing`, `zushi`, `satotz`, `hanzo`, `mito`, `komugi`
- Bosses: `hisoka`, `illumi`, `uvogin`, `chrollo`, `genthru`, `neferpitou`, `meruem`
- Hostile soldier: `chimera_ant`

## 1. Do they show up at all (riskiest)

- Run `/summon upgradearsenal:hxh_leorio`, then one boss (`hxh_hisoka`) and `hxh_chimera_ant`.
- Should see: the character standing there in full, with 3D hair and clothes, breathing gently.
- Failure: the game crashes or freezes on summon; the mob is invisible (only a shadow or a name); it shows as the
  old flat player skin; it is a black-and-purple checkerboard; it lies flat in the ground or floats above it.

## 2. Animations

- Walking: summon a friendly one (`hxh_gon`) and let it wander, or push it. Legs and arms should swing; hanging
  parts (Kurapika's tabard and chains, Illumi's long hair, Mito's and Komugi's skirts) should sway.
  Failure: it slides without moving its legs, or the legs swing while it stands still.
- Getting hit: punch any of them. It should flinch once.
- Attacking: in survival, let a boss (`hxh_uvogin`) or `hxh_chimera_ant` hit you. The arm should swing as the blow
  lands. Bosses should also wind up before a special move and then play a bigger move when it fires.
  Failure: damage arrives with no movement at all, or the mob freezes in one pose and never returns to standing.
- Dying: kill one (`/kill @e[type=upgradearsenal:hxh_hanzo]`). It should fall by its own animation and vanish
  after about two seconds.
  Failure: it tips over sideways like a vanilla mob and turns red-flat, vanishes instantly, or stays lying
  forever.

## 3. Head turning

- Stand near a friendly one and walk around it.
- Should see: the head turns to follow you, up to a natural limit, while the body stays.
- Failure: the head spins backwards or upside down, tilts the wrong way when you fly above it, or hair and
  glasses stay behind when the head turns.

## 4. Size, hit box and shadow

- Summon `hxh_zushi`, `hxh_gon`, `hxh_leorio`, `hxh_uvogin` and `hxh_meruem` side by side. Press F3+B to show hit
  boxes.
- Should see: children clearly shorter than adults, Leorio tall, Uvogin and Meruem big. Feet on the ground.
- Failure: someone is giant or tiny, sunk into the floor, or the hit box is far off the body (hits miss a mob
  you are clearly touching).
- Walk away about 40 blocks and look at the edge of the screen: a mob must not pop out of view while part of it
  is still on screen.

## 5. Does each one look like the character

Summon each name from the lists above and look at front, side and back. The ones I am least sure of:

- `hxh_satotz`: the moustache should read as a moustache, not a purple smile.
- `hxh_meruem`: the head is boxy; say if it does not read as Meruem.
- `hxh_hanzo`: the plainest model; say if it looks unfinished.
- `hxh_hisoka`: the hair may read as a crest from the front; cards in the hand should be visible.
- `hxh_gon`: the spiky hair is tall; say if it is too much.
- `hxh_chrollo`: the forehead cross may be too thick.
- `hxh_kurapika`: the two chains on the right hand should hang and swing, not stick out stiff.
- `hxh_komugi`: she should hold a cane with its tip on the ground.

General failures for any of them: bare skin showing through gaps in clothes or hair, parts flickering where two
surfaces overlap, hair or clothes cutting through the arms when they swing, colours looking smeared or blurry.

## 6. Glow

- Summon `hxh_chimera_ant` at night or in a dark room.
- Should see: its red eyes glow in the dark.
- Failure: the whole ant glows, or nothing does. The other 19 have no glow and must look normal in the dark
  (not fully bright, not invisible).

## 7. Where they normally appear

- Visit a Hunter x Hunter place that already had these mobs (for example Whale Island or the exam site) or use
  whatever spawned them before.
- Should see: the same mobs as before, now with the new models; trading, talking and quests work as before.
- Failure: a mob there still has the old flat look, is missing, or no longer reacts to a right-click.
