# Power keys (key wiring session)

Before testing: the Upgrade Arsenal jar must be rebuilt from `UpgradeArsenal/` (branch `bleach-addons`). The jar in
`ModSource/libs` is from before this work; with it, most of what is below does nothing.

Default keys: Z V B N moves 1 to 4, M use selected move, H next move, Y previous move, Left Alt (hold) move wheel,
K skill tree, J sight, R Empowered Hits, `[` guard.

## Empowered Hits for Reiatsu (R)

- Get there: be an awakened Soul Reaper, Quincy or Fullbringer in survival, with some Reiatsu.
- Do: press R, then hit a mob with a normal swing. Press R again.
- Should happen: "Reiatsu Empowered Hits ON" with a cost and a damage bonus; a tag "REIATSU EMPOWERED HITS" under the
  crosshair; each hit lands harder, shows a flare on the target and takes a little Reiatsu; R again says OFF and the
  tag goes.
- Should happen: when Reiatsu runs out it turns itself off with a message.
- Failure: no tag, no extra damage, Reiatsu not going down, a technique (not a swing) also costing the hit price.
- Judge the look: the Soul Reaper hit shakes the camera and leaves debris and a crack on every hit. Say if that is
  too much for something that happens every swing.

## Guard for Reiatsu (`[`)

- Do: as a Soul Reaper or Fullbringer press `[`, let a mob hit you, hold it for 20 seconds, press `[` again.
- Should happen: a guard message with a percent, a tag under the crosshair, clearly less damage taken, less
  knockback, Reiatsu draining and draining faster the longer it is up; "released" when turned off.
- Do: as a Quincy press `[`.
- Should happen: Blut Vene goes up (the same as move 4). There is no second guard for a Quincy.
- Do: as a Quincy turn on Empowered Hits (R) while Blut Vene is up, then raise Blut Vene while the hits are on.
- Should happen: each one turns the other off, with a message saying so.
- Failure: both on at once; guard staying up at zero Reiatsu; knockback resistance staying after the guard drops.

## Reikaku, spirit sense (J)

- Do: press J near Hollows, Plus souls and another awakened player; walk around; press J again.
- Should happen: "Reikaku: open", an aura on each of them (bigger for stronger ones, red for Hollows), the
  nearest-Hollow marker; only you see the auras; J again closes it.
- Failure: other players see your auras; auras on plain animals; nothing shown at all.
- Known: an aura stays where the mob stood for about two seconds, so it trails behind a moving mob. Say if that
  bothers you.

## Picking the move M casts (H, Y, Left Alt wheel) for Reiatsu

- Do: as an awakened Reiatsu user look at the four move slots in the power HUD. Press H and Y.
- Should happen: one slot is marked (ring and glow, lifted a little); H and Y move the mark, skipping empty slots;
  the move's name pops up briefly.
- Do: hold Left Alt, point at a wedge, let go.
- Should happen: a wheel with your four Bleach moves; the one you pointed at becomes the marked one. Nothing is cast.
- Do: press M after each pick.
- Should happen: M casts the marked move. On a fresh login the mark starts on move 2 (the special).
- Failure: the wheel stays open after letting go; M always casting the same move; the mark on an empty slot.

## Empowered Hits for Nen and Heaven's Pact (R)

- Do: as a Nen user press R and hit a mob. Then raise Ken.
- Should happen: "Nen Empowered Hits ON", tag "NEN EMPOWERED HITS", harder hits with a flare in your Nen type's
  colour and a ring, aura spent per hit. Raising Ken turns the hits off; turning the hits on drops Ken.
- Do: with a Heaven's Pact press R. Hit once with a fully charged swing and once by spamming clicks.
- Should happen: "Heavenly Empowered Hits ON"; only the charged swing gets the pale dust burst, a short camera
  shake, extra knockback and more damage; hunger goes down faster; at 3 drumsticks or less it turns itself off.
- Do: with cursed energy press R.
- Should happen: the same as before this change, now named "Cursed Energy Empowered Hits", tag "CE EMPOWERED HITS".
- Failure: R doing nothing for Nen or the pact; spam clicks getting the pact bonus; Ken and the hits on together.

## Key names in Controls

- Get there: Options > Controls > Key Binds.
- Should happen: one section "Shonen Awakening" with "Power: Move 1" to "Power: Move 4", "Power: Use Selected Move",
  "Power: Next Move", "Power: Previous Move", "Power: Move Wheel (Hold)", "Power: Skill Tree / Awakening",
  "Power: Sight On or Off", "Power: Empowered Hits On or Off", "Power: Guard On or Off", and the squad keys starting
  with "Squad:". No Bleach section in the pack.
- Failure: a raw name like `key.upgradearsenal.move_1`; a Bleach key section showing in the pack.

## Creative with no power

- Get there: a Creative player who never awakened, holding a Zanpakuto.
- Do: press Z, V, B, N, M, R, `[`, J.
- Should happen: Bleach answers each key (release, special, Shunpo, the fourth move, and the three toggles), free of cost. No
  "Awaken first" message from the other powers on top of it.
- Do: in survival with no power press R.
- Should happen: "Awaken first (K): your fists carry no power yet."
- Failure: two messages fighting over the same line; a key doing nothing.

## Keys of other mods are left alone

- Do: start a profile where another mod still shares a key with a power key (voice chat on V, for one).
- Should happen: nothing is changed for you. No chat line about moved keys, no `bleachmod-pack-keys.properties` in
  the config folder. Both things fire on that key until you rebind one yourself.
- Failure: any key binding changing by itself.

## Bleach without the pack (only if you run it alone)

- Should happen: nine unbound keys under "Shonen Awakening: Bleach" (release, special, Shunpo, the fourth move, Empowered Hits,
  guard, Reikaku, skill tree, charms) and one chat line at login saying they are not set. After binding them, the
  three toggles work and their tags show under the crosshair.
