# One Seireitei, one Royal Palace, one Las Noches; locator talismans; people in five sites

Structure lane, 2026-12-05. Compiles; game tests `unique/sets`, `unique/start_rule`, `unique/talisman_dimension` check
the rules. **Nobody has walked a new world or used a talisman yet.** Spec: `Design/Structures.md` ("One per world",
"Locator talismans", "People in the sites"). Use a **new world** (old chunks keep what they generated).

## 1. One Seireitei, one Las Noches (riskiest)

`/execute in bleachmod:soul_society run tp @s 8 120 8`: Seireitei stands there. `/locate structure bleachmod:seireitei`
from (5000, 5000) in Soul Society should name the one at the origin, or nothing (too far), never a second city. Same for
Las Noches in Hueco Mundo (`bleachmod:hueco_mundo`). Failure: a second Seireitei or Las Noches anywhere.

## 2. One Royal Palace

In Soul Society fly to (512, 270, 512): the palace landing is there. Fly to (1536, 270, 1536): empty sky (before this
change a palace hung there). Known gap: a Kakaku Cannon in a Shiba House outside x 0..1023 / z 0..1023 still fires you
to its own region's centre, onto a small stand-in platform, until the World lane points the cannon at the one palace.

## 3. The talismans

`/give @s bleachmod:seireitei_talisman`, `royal_palace_talisman`, `las_noches_talisman` (also craftable, see the
recipe book). In the Overworld each says "This talisman stirs only in Soul Society" (or Hueco Mundo) and nothing happens.
In its own dimension: the action bar gives the distance and compass point (the palace also "blocks up"), an orange,
gold or teal dust trail points the way, a chime, 2 s cooldown. Walk the way it points: you should reach the site. In
the middle of Seireitei it says you stand in it. Failure: wrong direction, no message, works in the wrong dimension.

## 4. People in five sites

Soul Society: an Academy dojo has 2 Soul Reapers (one inside before the dummies, one at the makiwara); a Senkaimon
shrine 2 Soul Reaper guards in front of the gate; a Shiba House 2 Plus souls at the front walk. Hueco Mundo: a Las
Noches outpost has an Arrancar in the domed chamber (hostile) besides its 2 Adjuchas. Overworld: an abandoned clinic
has a Plus soul in the waiting room about half the time. They stay near their spot, do not despawn, and do not double
when you leave and come back. A Hollow-path player is attacked by the Soul Reapers (they hunt Hollows).
