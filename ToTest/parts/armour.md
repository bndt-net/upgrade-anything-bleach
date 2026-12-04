# Worn armour (Blockbench rebuild and the GeckoLib armour session before it)

All 40 armour pieces are new models with textures four times finer than before. They were checked by a script and in
drawn pictures only; none has been worn in a running game. Pictures of how each set should look when worn are in
`ModSource/tools/preview/blockbench/<set>.png`.

Getting the pieces: `/test kit` puts shulker boxes with every item of the mod in your inventory (the armour is in the
box named for armour), or `/give @s bleachmod:<id>` with the ids given below. Look at yourself with F5 (press twice
for the front).

## Every piece shows at all

- Get: `/test kit`, then put on each set in turn. Or `/test items` (then `/test confirm` if asked), which builds the
  gallery with one armour stand per set.
- Do: look at each set from the front, the back and both sides.
- Should happen: every piece is a solid 3D garment with sharp, finely drawn cloth, plate or fur.
- Failure: a piece is invisible, flat like ordinary armour, pink and black, or its picture is scrambled (stripes or
  patches in the wrong place, only a corner of the drawing stretched over the whole piece). Note which piece.

## Flicker against your own skin

- Get: any set, on a skin that has a second layer (jacket, sleeves, trouser legs switched on in Skin Customisation).
- Do: stand still, then walk and turn the camera slowly round yourself.
- Should happen: armour surfaces are steady.
- Failure: a surface shimmers or flashes between two colours, most likely at the waist, the outer side of the legs,
  under the feet or at the neck. Note the piece and the place.

## Captain's Haori (`captains_haori`, worn over `shihakusho_hakama` and `shihakusho_waraji`)

- Do: walk, sprint, sneak, jump, and swing a sword while watching in F5.
- Should happen: the white skirts hang to the shin in three lengths; the two front halves follow their own leg, the
  back swings behind; the black lozenges run along the hem and the sleeve ends; the mark sits in a rhombus on the back.
- Failure: a leg or the hakama comes through the skirt, the skirt lengths come apart leaving gaps, the skirt bends up
  into the chest, or it stays stiff as a board while you run.
- Known and accepted: with an arm raised or swung across, the wide sleeve passes into the coat's chest a little.
  Say if it looks bad enough to need fixing.

## Arrancar Uniform (`arrancar_jacket`, `arrancar_hakama`)

- Do: walk, sprint, sneak, swing.
- Should happen: white jacket with black edges, a black sash, two front flaps and a two-length coat tail that swing;
  white cuffs with black edges.
- Failure: the tails or flaps pass through the legs, or the cuffs and the sash read as one black belt.
- Known and accepted: both arms forward (sprinting) push the sleeves into the jacket's chest a little.

## Menos Cloak (`menos_cloak`)

- Do: stand in daylight and in front of a bright background, then run.
- Should happen: a black cloak with a ragged, torn hem you can see through between the tatters, and a bone-toothed
  mantle on the shoulders; the back hangs in three lengths that trail when you run.
- Failure: the torn hem shows as solid black or white squares instead of gaps, or the cloak cuts through the legs.

## Tentoken (`tentoken`)

- Do: put it on over another outfit and over a bare skin; run and jump.
- Should happen: a cloud collar, cloud caps on the shoulders and a long cape. It is a cloak only, so the body under
  it shows.
- Failure: the cape goes through the legs or the shoulder caps cut into the head when you look round. Also say if a
  cloak with nothing over the chest looks too bare.

## Kido Corps (`kido_hood`, `kido_robe`, `kido_sash`)

- Do: turn your head fully left and right, look straight up and down, sneak, sprint.
- Should happen: a pointed hood with a seal cloth in front and a short flap at the nape; white sash tails hanging at
  the back that swing.
- Failure: the hood cuts into the shoulders or sleeves when you look up or sneak, the face cloth sinks into the
  chest when you look down, or the sash tails pass through the legs.

## Quincy Uniform (`quincy_mantle`, `quincy_tunic`, `quincy_trousers`)

- Do: sprint and sneak; turn your head; look at the boots.
- Should happen: white hood on the head with a short cape fixed to the back, a tabard front and back that swings,
  blue-trimmed cuffs and boot cuffs.
- Failure: the tabard and the boot cuffs flash against each other in a sprint, the cape's clasp flickers at the
  neck, or the hood leaves the head when you look round.

## Royal Guard Robes (`royal_guard_robe`, `royal_guard_hakama`, `royal_guard_zori`)

- Do: turn your head fully to each side, raise an arm (swing), sprint.
- Should happen: white robe with gold bands, a mantle over the shoulders with a crest and jewel, lacquered sandals.
- Failure: the shoulder mantle cuts into the head when it turns, or stands away from the arm when the arm lifts.

## Urahara's outfit (`urahara_hat`, `urahara_haori`, `urahara_samue`, `urahara_geta`)

- Do: walk on flat ground and look at the feet from the side; swing a sword.
- Should happen: striped hat, dark haori, green samue, wooden geta standing on two teeth.
- Failure: the underside of the geta flickers against the foot or the ground, or the trouser legs shimmer at the hip.
- Known and accepted: the haori's body meets its sleeves and your arms a little when the arms move.

## Hakama sets (Shihakusho, Academy Uniform)

- Ids: `shihakusho_kosode`, `shihakusho_hakama`, `shihakusho_waraji`; `academy_kosode`, `academy_hakama`.
- Do: sprint and sneak.
- Should happen: wide pleated trouser legs that move with each leg, hanging sleeve bags that swing under the arms.
- Failure: the two trouser legs flicker where they meet in the middle, or the sleeve bags stand out stiffly.

## Onmitsukido (`onmitsu_hood`, `onmitsu_garb`, `onmitsu_leggings`, `onmitsu_tabi`)

- Do: turn the head, sprint.
- Should happen: a close black suit with a hood and face cover; nothing loose.
- Failure: the hood cuts into the shoulders when the head turns, or skin shows through at the waist or ankles.

## Plate and hide sets (Hollow Bone, Adjuchas Hide, Hierro, Crown of Hueco Mundo)

- Ids: `bone_helm`, `bone_cuirass`, `bone_greaves`, `bone_sabatons`; `adjuchas_mask`, `adjuchas_mantle`,
  `adjuchas_leggings`, `adjuchas_claws`; `hierro_helm`, `hierro_cuirass`, `hierro_greaves`, `hierro_sabatons`;
  `crown_of_hueco_mundo`.
- Do: turn the head, look up and down, sprint, sneak.
- Should happen: stepped plates, horns and fur that stay fixed to their body part.
- Failure: a horn, pauldron or fur ruff cuts into the head or an arm when it moves, or a helmet's face plate
  flickers against the face.

## Armour on a slim-armed skin

- Get: any sleeved set (Shihakusho, Captain's Haori) on a slim (Alex-type) skin.
- Should happen: sleeves sit on the arm.
- Failure: the sleeve hangs off the arm with a visible gap, or the arm pokes through it.

## Armour on other bodies

- Get: `/test items` gallery, or put a set on an armour stand yourself.
- Should happen: the stand wears the same 3D model as a player.
- Failure: the stand shows nothing or a flat ordinary-armour shape.
