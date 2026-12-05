# Spiritual pressure readout, redesigned (2026-12-05, fourth look: the flame)

The red triangle over a row of dots is gone. Every pressure mark now says how that being compares to **you** with
one icon, a reiatsu flame: its **colour** carries the strength (blue-grey Weaker, white Even, yellow Stronger, orange
Far stronger, red-orange Crushing, deep red pulsing Overwhelming), it **grows taller** with the gap, and each level has
its own small mark (a still ember; a steady teardrop; one lick; two tongues; three tongues and sparks; a wide flame
with a white-hot core and sparks). The Reiatsu Goggles panel shows the same flame. The code compiles.
**Nothing here has been seen in the game**, only in drawn mock-ups: `ToTest/shots/pressure_hud/` (`before.png` is
your screenshot, `v4_*.png` the new look; `v3_*.png` are the shapes you turned down).

Needs a jar built from the working copy. Creative world, cheats on, a character with the Reiatsu awakening (a Soul
Reaper, say) and low spirit level, so most Bleach mobs outrank you.

## 1. Over the head and under the crosshair (riskiest: drawing positions)

- Summon a few beings of different strength 5 to 20 blocks away (for example a Hollow, an Arrancar,
  `/summon bleachmod:captain_kenpachi`) and look around without looking straight at them.
- Should see: one small flame above each stronger being's head, crisp (no blur), smaller and fainter the farther it
  is; bigger, wilder and redder the stronger the being; the deep red one pulses. Nothing over beings weaker than or
  equal to you.
- Look straight at one: its over-head flame goes away and under the crosshair you see the flame (full size) and the
  words in the same colour: "Stronger than you" / "Far stronger than you" / "Crushing pressure" /
  "Overwhelming pressure".
- Failure: flames blurred or doubled; a flame left over the head while the crosshair marker shows the same being;
  flames drifting off the heads when you turn; anything shown before the awakening.

## 2. Goggles panel

- Wear the Reiatsu Goggles and look at Urahara or a captain, then at a weak Hollow, then at a pig.
- Should see, right of the crosshair: the being's flame on the left; beside it the name, one line
  "80 · Overwhelming pressure" in the relation colour, and one thin bar in that colour. A weak Hollow shows the small
  blue-grey ember and "8 · Weaker than you". A pig reads "No pressure" with no flame. No marker under the crosshair and
  no over-head flame for the being in the panel.
- Failure: the panel's flame or words disagreeing with the same being's over-head flame.

## 3. Being pressed

- Stand within 8 blocks of something "Far stronger" or more.
- Should see: under the marker, "Spiritual pressure weighs on you" (no repeated tier word); with nothing under the
  crosshair, the same line with the flame of what is pressing you. Within 16 blocks of an Overwhelming being when not
  pressed, the thin red pulsing screen edge.

## 4. Settings (new)

- Mods > Shonen Awakening: Bleach > Config: there is now a config screen for the whole mod. Open "Spiritual pressure
  HUD" (the file `config/bleachmod-hud-client.toml`).
- Try: over-head icons off; icon size 25 and 100; icon distance 8 (flames beyond 8 blocks vanish); crosshair marker
  off (the looked-at being then keeps its over-head flame); words off (flame only); the "weighs on you" line off; the
  red edge off.
- Also check the other sections open (Effects, Power poses, Stage looks, Balance) and that a changed client value
  sticks after closing the screen.
- Failure: the Config button greyed out or crashing; a setting that does nothing.
