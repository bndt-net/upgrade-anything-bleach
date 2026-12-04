# Upgrade Arsenal: bleach-addons

One commit on top of Upgrade Arsenal 1.5.0 (`main` at `a3592df`). It lets another mod add its own chapters to the
Grand Compendium. Bleach: Soul Reaper uses it to add five chapters after Upgrade Arsenal's own.

## What it changes

- New class `com.upgradearsenal.GuideAddons`.
- `GuideData` and `GuideBook` look up an item's own namespace instead of assuming `upgradearsenal`.
- `ClientGuideUses` shows the addon mod's name, and `GuideTest` also checks the addon's links and creatures.
- About 160 changed lines in 5 files. No new dependencies.
- If no addon registers, the book is exactly as before: same chapters, same page keys, so saved pages and links still work.
- The Upgrader's "win it" line still comes from the live catalog for every item. The written Upgrader line in "How to
  get it" only shows for an addon item if the addon's own `sources.json` has a `default` list. Bleach has none.
  Recipe pages work for every namespace.

## Apply it on the other machine

Either of these:

```
git checkout -b bleach-addons main
git am 0001-Grand-Compendium-GuideAddons-pages-of-other-mods-nam.patch
```

```
git pull bleach-addons.bundle bleach-addons      # needs a3592df in the repository
```

## The API in five lines

```java
// COMMON, during mod construction or common setup, on both sides:
GuideAddons.register("mymod", sourcesJson, topicsJson);   // the same schema as guide/sources.json and topics.json
// Item ids, icons and links in the data carry their namespace ("mymod:thing", "item:mymod:thing").
// "mobs" keys are entity paths of "mymod"; their pages are "mob:mymod:<path>".
// Addon chapters come after Upgrade Arsenal's; an addon page never falls into an Upgrade Arsenal chapter.
```

## Without the patch

Bleach: Soul Reaper works with a stock Upgrade Arsenal (1.5.0-preview, 1.4.1). It checks for `GuideAddons` before using
it. Without the patch, its Compendium chapters are simply missing. Its quest path in the Upgrade Arsenal quest screen
does not need this patch.
