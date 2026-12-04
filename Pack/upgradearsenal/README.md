# Upgrade Arsenal: bleach-addons

Five patches on top of Upgrade Arsenal 1.5.0 (`main` at `a3592df`), branch `bleach-addons` (tip `a9db380`). The first
two and the Scaling change are additive hooks that Bleach: Soul Reaper uses; with nothing registered, Upgrade Arsenal
behaves exactly as before. `0003` to `0005` are changes to the pack's own look and organisation, made on 2026-12-03 and
2026-12-04. The patches carry their textures, so they are large (about 3 MB together).

- `0003` **Boss bars**: every Upgrade Arsenal boss gets a bar of its own (48 designs), drawn by
  `tools/gen_bossbars.py`. New `ClientBossBar*` classes and `BossBarMark`. This set is being redesigned (plainer,
  Souls-style frames with nothing on the ends); expect a `0006`.
- `0004` **Awaken screen**: animated emblems (frame strips), painted two-layer card backdrops with parallax, no
  subtitles, and a card for each outside path next to the pack's three. `AwakenPaths.look(id, emblem, sound, pitch)`
  is new; `subtitle` is gone. Cards never clip with an empty scissor (that crashed the client). The owner has since
  asked for the original cards back with only the animated emblems; expect a `0006`.
- `0005` **Pack integration**: the Compendium knows its own chapter and synonyms for addon pages
  (`GuideBook.ourChapter`, `synonyms`); Squads places and map icons for other mods' structures (`SquadPlaces`);
  structure rates for the whole pack from one table (`StructureRates`, `tools/structure_rates.py`,
  `resources/structure_rates/`); the Scaling hooks described below; names for sixteen structures that had none; and
  small fixes from the self-test (3250 pass, 90 fail, the same failures as before the changes).

1. `0001` **GuideAddons**: another mod adds its pages to the Grand Compendium, inside Upgrade Arsenal's own chapters
   where one fits and in chapters of its own otherwise. Bleach adds one chapter, "Bleach", next to Jujutsu and Attack on
   Titan; its armor, tools, food, ores and forge, Hollows, bosses and places sit in the book's existing chapters, after
   Upgrade Arsenal's pages, under groups that name the series.
2. `0002` **AwakenPaths**: another mod adds its ability path to the awakening, and a player holds one path in the pack.
   Bleach adds "Reiatsu" (Soul Reaper, Quincy, Fullbringer) next to Cursed Energy, Heaven's Pact and Nen.
3. **Scaling** (in `0005`): another mod's path counts as strength, so the mobs of the whole pack grow for its players as they do
   for Upgrade Arsenal's own, and the other mod can give its own mobs the same buff. Bleach reports a Soul Reaper's
   spirit level and stage as Upgrade Arsenal levels, buffs its Hollows from Upgrade Arsenal's numbers and marks its
   bosses as Upgrade Arsenal bosses.

## What 0001 changes

- New class `com.upgradearsenal.GuideAddons`.
- `GuideData` and `GuideBook` look up an item's own namespace instead of assuming `upgradearsenal`.
- An addon's topic, item (in `items` or `patterns`) or creature may name one of Upgrade Arsenal's chapters by id
  (`start`, `metals`, `tools`, `armor`, `arsenal`, `jujutsu`, `curses`, `bosses`, `titans`, `structures`, `commands`)
  as its home. There the addon's groups come after Upgrade Arsenal's (in the order of the addon's own `groups` list for
  that chapter id), and in a group both use the addon's pages come after Upgrade Arsenal's. Creatures join the
  bestiary chapters (`curses`, `bosses`) the same way.
- An addon's own chapters are placed after Upgrade Arsenal's last series chapter (`"series": true` in its
  `guide/topics.json`, now set on Jujutsu and Attack on Titan), not after everything.
- Safe by construction: an unknown chapter id sends the page to the addon's fallback chapter and logs a warning once
  (`GuideTest` reports it); an addon cannot replace or remove a page of ours (chapter ids, topic ids and keys we use
  stay ours; it lists only items and creatures of its own namespace). Search, the index, back-links, the previous and
  next links, "uses" pages and the home counters (items, creatures, pages per chapter) count what is in the book, so
  without the addon its pages and their share of every count are simply gone. The book keeps no read or completion
  progress.
- The item page names the addon's mod next to its group, as `ClientGuideUses` already did. `GuideTest` also checks the
  addon's links and creatures.
- About 310 changed lines in 6 Java files (`GuideAddons`, `GuideData`, `GuideBook`, `GuideTest`, `ClientGuideUses`,
  `ClientGuideScreen`) and `guide/topics.json` (two `"series": true`). No new dependencies.
- If no addon registers, the book is exactly as before: same chapters, same order, same page keys, so saved pages and
  links still work.
- An addon whose data names Upgrade Arsenal chapters, run against an older `GuideAddons` (before chapter homes), still
  works: those pages fall back to the addon's own chapter.
- The Upgrader's "win it" line still comes from the live catalog for every item. The written Upgrader line in "How to
  get it" only shows for an addon item if the addon's own `sources.json` has a `default` list. Bleach has none.
  Recipe pages work for every namespace.

## What 0002 changes

- New class `com.upgradearsenal.AwakenPaths`. New saved field `PlayerData.outside` (`outside_path`, copied on death).
  The client learns it from an `Ext.extra` line (`outside_path=<id>`): no new payload, protocol unchanged.
- While an outside path is a player's only path, Upgrade Arsenal's own paths are refused (Awaken screen, the retired
  scrolls, `Nen.awaken` without wipe) with a message naming it. The confirm-then-wipe switch items (Cursed Womb,
  Hunter's Awakening, Wing at Heavens Arena and in the Hunter quest) now also warn about and end the outside path.
  Commands stay unrestricted; `/arsenal reset` also clears the stored outside id.
- Awaken screen: each outside path is a button in a row under the three cards ("Also in this pack:"). Choosing it opens
  a plain card drawn with the screen's own helpers (panel frame, colour tint, the icon item, text; no painted art) and
  the usual confirm panel. A player whose path is an outside one sees that card when they press the path key.
- "Press K to awaken" refusals (`Arts`, `SkillTree`, `Ascension`, `TreeCommon`, `Domains`, `Reinforce`, `Sight`,
  `Punch`, the Fate Die) tell an outside-path player their path instead; the login reminder skips them.
- A player who holds one of ours and an outside path (worlds from before) keeps both; the switch items then only wipe ours.
- About 310 changed lines in 17 files. No new dependencies.

## What the Scaling change does

- `Scaling` only (and its self-test `ScalingTest`). About 100 added lines. No new dependencies, nothing saved, protocol
  unchanged.
- The model itself is unchanged. Strength S = level + gear (0 to 10: +1 per 4 extra max health, per 5 armour, per 4
  toughness) + 5 per New Game Plus tier. Every hostile mob (`Mob` and `Enemy`, not a boss, not an ally, pet, prop or
  minion) is buffed once, a tick after it appears and never when loaded from disk, from the nearest player within 128
  blocks: max health +5% per S (cap +150%, +50% per tier), attack +3% per S (cap +90%, +30% per tier), armour + S / 10
  (cap 4 + tier), knockback resistance + S / 100 (cap 0.3). A mob carrying the tag `upgradearsenal.scaled` is skipped
  (the module adds the tag itself when it judges a mob). Bosses (tag `upgradearsenal.boss`, Disasters, the dragon, the
  Wither) are never buffed: per person, a boss hits a player g times as hard and takes 1 / g of that player's damage,
  g = 0.6 at S 0, 1.0 at S 15, 1.83 at S 40, x (1 + 0.12 per tier), always within 0.6 to 3.0. Grade-weighted spawns
  lean toward the player's grade. Kills pay renown from the unbuffed health.
- New: `Scaling.addStrength(id, levels)`. The module's level for a player is now `Scaling.level(p)`: the player's own
  level or the highest answer of a registered mod, whichever is higher (never the sum: a player holds one path), at
  most 30. It feeds all three rules: the mob buff (`strength`), the boss factor (`bossFactor`) and the grade-weighted
  picks (`power`, whole levels). An addon that throws is logged and skipped; NaN and negative answers count as 0.
- New: `Scaling.buffAt(level, pos)` returns the buff a hostile mob appearing there would get right now
  (`Scaling.Buff`: strength, health, damage, armor, knockback), or null (nobody near, no strength, module off). For a
  mod whose mobs deal damage that does not come from the attack attribute: it keeps `upgradearsenal.scaled` on its
  mobs from the start, asks once, a tick after the mob joins, and applies the numbers itself. `apply` uses the same
  record, so the two can never differ.
- `ScalingTest` checks: no addon changes nothing; own level wins when higher; an outside path raises strength, boss
  factor and grade; part levels; the cap at 30; nonsense ignored; a failing addon skipped; a path worth 20 equals a
  level 20 player of ours; `buffAt` equals what a zombie gets; a mob tagged from the start is left alone; the off
  switch.

## Apply it on the other machine

Either of these:

```
git checkout -b bleach-addons main
git am 000*.patch
```

```
git pull bleach-addons.bundle bleach-addons      # needs a3592df in the repository
```

## The APIs

```java
// COMMON, during mod construction or common setup, on both sides:
GuideAddons.register("mymod", sourcesJson, topicsJson);   // the same schema as guide/sources.json and topics.json
// Item ids, icons and links in the data carry their namespace ("mymod:thing", "item:mymod:thing").
// "mobs" keys are entity paths of "mymod"; their pages are "mob:mymod:<path>".
// A page's "chapter" is one of the addon's own chapter ids or one of Upgrade Arsenal's ("armor", "curses", ...):
//   topics.json  {"id": "mymod_masks", "chapter": "curses", "group": "My spirits", ...}
//   sources.json "items": {"bone_helm": {"chapter": "armor", "group": "Bone armor"}},
//                "mobs":  {"ghoul": {"chapter": "curses", "group": "My spirits"}},
//                "groups": {"armor": ["Bone armor"], "curses": ["My spirits"], "mymod": ["Guide", ...]}
// Its groups follow Upgrade Arsenal's in that chapter; its own chapters sit after the last series chapter.
// An unknown chapter id falls back to the addon's "fallback" chapter, with a warning.

AwakenPaths.register("reiatsu", "Reiatsu", List.of("line one", "line two"), 0x5FB8E8, "mymod:icon_item",
        p -> mineSaysAwakened(p),   // has: the other mod already counts this player as awakened
        p -> tellHowToBegin(p),     // chosen: the player picked the card (server)
        p -> takeMyPowerAway(p));   // wipe: the player is switching to one of Upgrade Arsenal's paths (server)
AwakenPaths.current(p);   // "energy", "pact", "nen", an outside id, or ""
AwakenPaths.outside(p);   // the outside id the player holds (stored, or by has), or ""
AwakenPaths.claim(p, id); // store an outside id after the other mod's own awakening (no-op if one is stored)
AwakenPaths.wipeOwn(p);   // clear Upgrade Arsenal's path like its switch items do, so the other mod can switch a player in

// Scaling. COMMON, during mod construction or common setup:
Scaling.addStrength("mymod", p -> myLevelsFor(p));   // which Upgrade Arsenal level (0..30) this player's progress in
                                                     // "mymod" equals; 0 = nothing. Gear is read by Upgrade Arsenal.
Scaling.level(p);       // the level the module counts: own level or the highest registered answer
Scaling.strength(p);    // S = level + gear + 5 per New Game Plus tier
Scaling.bossFactor(p);  // g of this player, 0.6 .. 3.0
// A hostile mob of "mymod" is buffed like any other. To have a boss scaled per person, give it the entity tag
// "upgradearsenal.boss" (Mobs.BOSS_TAG) before it has been in the world for a tick.
// A mob that deals damage outside the attack attribute: addTag("upgradearsenal.scaled") in its constructor, then once,
// a tick after it joins a level (not when loaded from disk):
Scaling.Buff b = Scaling.buffAt(serverLevel, mob.position());   // null: leave the mob as it is
// b.health() and b.damage() are shares of base (0.5 = +50%), b.armor() and b.knockback() are added.
```

## Without the patches

Bleach: Soul Reaper works with a stock Upgrade Arsenal (1.5.0-preview, 1.4.1). It checks for each class before using it.

- No `GuideAddons`: its Compendium pages are simply missing. Its quest path in the Upgrade Arsenal quest screen does
  not need either patch.
- No `AwakenPaths`: one direction only. A player with an Upgrade Arsenal path cannot awaken spiritual pressure (read from
  the public `PlayerData.path`); there is no card and no switching.
- No Upgrade Arsenal at all: no rule.
- No `Scaling.addStrength` (a stock 1.5.0 has `Scaling` without it; 1.4.1 has no `Scaling`): Bleach scales its own
  mobs by its own copy of the curve from spirit level, stage and gear (`core/Balance`), its mobs still carry
  `upgradearsenal.scaled` so Upgrade Arsenal leaves them alone, its bosses are scaled per person by Bleach, and a Soul
  Reaper counts in Upgrade Arsenal only through gear, as before.
