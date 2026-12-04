# Four powers on every key (Combat lane, 2026-12-04)

Every role now has a move on each of Z, V, B and N at every stage, and Sneak changes most of them. None of it has been
played. The full key table is in `Design/Paths.md`, "Keys by role"; the numbers are in `Design/Balance.md`, "Key powers".
The pack HUD's four move slots should change name and icon as you change stage, form or hold Sneak, and each slot should
show its own cooldown.

Quick setup: the role roll or the path's first item to pick a role; Creative opens every stage gate (hold a Zanpakuto for
the Soul Reaper keys, a Quincy Cross for the Quincy's, the Fullbring Focus for the Fullbringer's, the Bound Mask for the
Hollow's stage-2 set). Test in Survival too, since Creative makes everything free.

## Soul Reaper

- With no released sword: Z is the Counter Stance (get hit by a zombie within a second: the hit is cancelled and the
  zombie is cut and thrown back). V is the Zanjutsu Cut, Sneak + V is Senka (you appear behind the mob and slow it).
- N is Kido: Byakurai at stage 1 (white line), Shakkaho at stage 2 (red ball that bursts), Sokatsui at stage 3 (blue
  charge, then a wide wave). Sneak + N is Bakudo: Sai, Hainawa (pulls the mob in), Rikujokoro (longest hold).
- **The Hollow Mask moved to Sneak + Z** (stage 4, or any stage in Creative). N no longer puts it on.
- Every released sword has a Sneak + V technique now (Rushing Cut, Getsuga Jujisho, Guncho Tsurara, Sennen Hyoro,
  Shirafune, Gokei, Whip Sweep, Higa Zekko, Jokaku Enjo, Tenchi Kaijin, Extending Sweep, Nigeki Kessatsu, Shunko).
  Try each once.

## Quincy

- Stage 1: V is Pfeil Burst (three arrows, no bow needed), Sneak + V the Seele Schneider Slash, N Heizen until level 20,
  Sneak + N Gritz (cage on the mob you look at).
- Stage 2: Sneak + B is Heizen. Stage 3: Sneak + B is Sankt Zwinger (a prison of light on a spot that cuts for 5 s).
- Stage 4 in Vollständig: Sklaverei is now on **Sneak + N** (it used to be V).
- The guard key still toggles Blut Vene.

## Fullbringer

- Stage 1: Z and Sneak + Z are Dirty Boots (stomp, mobs thrown up). N and Sneak + N are El Directo (charged punch down a
  line). Stage 3 (or Completed in Creative): N is La Muerte (charged ground punch, small crater).

## Hollow

- Stages 1-2: Z is the Roar (slow and weaken in a cone), N Acid Spit, Sneak + N Pounce (leap onto the mob you look at).
- Stage 3+: Sneak + Z is the Roar (stage 3), Sneak + N is Cero Doble (have a skeleton shoot you within 1.5 s: the arrow
  is swallowed and a Cero flies back at the skeleton). In Resurrección Z is a bigger Roar.

## Look for

- Any key that says "nothing" or "locked" for a role that has chosen a path.
- HUD slots that show the wrong name, the wrong icon, or no cooldown after use.
- Sekkiseki Cuffs or suppression: every new move must refuse.
- All effects are stand-ins (existing effects in the move's colour) until the VFX lane draws the real ones.
