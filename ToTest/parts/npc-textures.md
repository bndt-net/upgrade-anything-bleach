# High-detail NPC textures (Modeler)

The 31 player-shaped NPCs (captains, Espada, Arrancar, Privaron, exiles, Soul Reaper, Jidanbo, merchant, survivor,
mod soul) were repainted 4 times finer on the same models. Until now they were only seen in still renders, never in
play.

Setup for all groups: creative mode, daytime. Summon a figure that stands still with
`/summon bleachmod:<id> ~ ~ ~ {NoAI:1b}`, or build the whole row with `/test mobs`.
Before and after pictures to compare against: `ModSource/tools/preview/hd/_npc_before_after.png`.

## 1. The texture sits on the model correctly

- Summon `captain_byakuya`, `espada_ulquiorra`, `jidanbo` and `soul_reaper` and walk round each.
- Should look like: the same character as before, only sharper. Face on the front of the head, collar at the neck,
  sash at the waist, sandals on the feet.
- Failure: a scrambled or shifted figure, the face on the wrong side, a body part showing a tiny copy of the whole
  texture, see-through holes that were not there before, pink and black squares.

## 2. Glowing parts line up

- Summon `exile_caparazon` and `exile_pinto`, and `privaron_gantenbainne` with `{NoAI:1b,bleachmod_phase:2}`.
  Look at them at night or in a dark room.
- Should look like: the bright parts glow exactly where they are drawn, with sharp edges.
- Failure: glow shifted off its part, glow over the whole body, or no glow at all.

## 3. Shimmer when you walk away

- Stand next to `captain_hitsugaya` (white coat) and `soul_reaper` (black robe), then back away to 10, 20 and 40
  blocks, and strafe left and right.
- Should look like: the cloth settles into a calm flat tone with distance.
- Failure: the cloth sparkles, crawls or shows moving stripes as you move. This is the most likely thing to look
  wrong in play, because the fine weave pattern was only judged in still pictures.

## 4. Faces stay clean

- Stand 3 to 5 blocks in front of `captain_soi_fon`, `captain_kenpachi`, `espada_starrk`, `privaron_dordoni` and
  `rukongai_merchant`.
- Should look like: clear eyes with a pupil and one small white glint, clean brows and mouth, smooth skin with a
  few hard shadow steps (under the hair, under the chin).
- Failure: speckled or dirty skin, eyes that look crossed or blind, a glint in the wrong place, a face that is
  harder to read than before.

## 5. Cloth: folds, hems, pleats

- Look at `captain_byakuya` and `captain_yamamoto` (white haori over black), `arrancar` and `espada_starrk`
  (white uniform), `soul_reaper` (black hakama).
- Should look like: crisp vertical folds, a stitched hem along the lower edge of coats and sleeves, pressed pleats
  on the hakama. White stays white and black stays black.
- Failure: white coats that look stained, grey or marbled; folds that run sideways across the chest; black robes
  that are one flat colour; detail that looks blurry instead of pixel-sharp.

## 6. Hair

- Look from above and from behind at `soul_reaper`, `espada_starrk`, `captain_kenpachi` and `captain_hitsugaya`.
- Should look like: strands that run along each lock, and fan out from one point on top of the head.
- Failure: a flat cap of one colour, strands that run across a lock, noisy speckle.

## 7. Released forms and swords

- Summon `espada_grimmjow`, `espada_nnoitra`, `espada_starrk`, `privaron_dordoni` and `privaron_cirucci` with
  `{NoAI:1b,bleachmod_phase:2}`, and `espada_ulquiorra` with `bleachmod_phase:2` and then `3`. If a figure still
  comes out in its sealed form, fight it to half health instead.
- Should look like: the released form with the same level of detail as the sealed one; bone and armour parts
  lightly marked, not stained. Sword blades show a dark back, a ridge line and a bright cutting edge.
- Failure: a released form that is plainly blurrier or dirtier than the sealed one; a blade that is one flat grey.

## 8. In their real places

- Visit one captain in the Seireitei barracks, the Rukongai merchant, and the expedition survivor in Hueco Mundo.
  Use a Mod Soul pill (`bleachmod:mod_soul_pill`) to see the mod soul.
- Should look like: they fit in beside the Hollows and the blocks around them, in daylight and under torches.
- Failure: a figure that looks out of place next to the others (much noisier, much flatter, or too dark indoors).

## Not mine to judge here

- Urahara's hat, haori and sandals now come from the armour work, not from this painting. Judge only his face and
  hair under this file.
