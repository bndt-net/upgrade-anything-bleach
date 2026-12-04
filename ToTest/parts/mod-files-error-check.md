# To test: error-check session (gallery freeze fix, Gigai Charm after a restart)

This session tested the mod inside the pack and fixed the `/test` gallery shutdown. Two things below still need a person in the game. Everything else from this session was checked on a server without a player or is not visible in play (see the last section).

## 1. `/test` gallery builds without freezing or stopping the server

Riskiest: the fix was only run on a server with no real player, and the gallery was reworked after it.

- Where: best on a dedicated or dev server, because the shutdown only ever happened there. Single-player also works as a check for freezes.
- Get there: be an operator (cheats on), fly to open ground far from spawn that has never been loaded, then run `/test` and after it `/test here confirm`.
- Do: stay near the gallery and keep moving and looking around while it builds. It takes about 2 to 4 minutes. It builds in this order: spawn pad, mobs, items, effects, structures.
- Expect: the game keeps answering the whole time. Short hitches are normal while structures appear. The build reaches the end and every structure plot has a sign with its name and size.
- Then run `/test clear` and build again with `/test here confirm` in the same place. Expect the same result.
- Failure: the server stops or you are disconnected (a crash report that says "A single server tick took 60.00 seconds"), the game stands still for more than about 15 seconds, the build never finishes, or a structure sign says it failed.
- Known from the run without a player on commit a4d84a8: the build finished, but two single freezes of 11 and 14 seconds happened while a lot of new terrain was generating beside the gallery. The cause was not found. If you see a freeze, note what the gallery was building at that moment.

## 2. Gigai Charm keeps your items when you quit on the death screen

This is the one case of the charm that was not tested. Dying and respawning straight away was tested and works.

- Get there: survival mode, `/gamerule keep_inventory false`, `/gamerule immediate_respawn false`. Give yourself `bleachmod:gigai_charm`, a few ordinary items (for example 7 emeralds) and `bleachmod:fullbring_focus`.
- Do: die (`/kill` works). On the death screen do not respawn. Leave the world (single-player: "Title Screen"; on a server: disconnect, and if you can, restart the server). Join again and respawn.
- Expect: the emeralds and the Fullbring Focus are back in your inventory. The Gigai Charm is gone (used up). Nothing lies on the ground where you died.
- Then die once more without a charm. Expect: the ordinary items drop as usual, the Fullbring Focus stays, nothing is doubled.
- Failure: items lost, items both in the inventory and on the ground, the charm still there, or the charm used up with nothing kept.

## Nothing to test in game for the rest

- The quest reward fix (a reward naming an item that makes no stack no longer loops forever) and the handbook data fix (a resource pack with wrongly shaped handbook files gives an empty book, not a crash) cannot be reached in normal play.
- Checked on a server without a player, on commit a4d84a8: clean start with the pack mods, terrain in all four dimensions, all 23 structures found by `/locate`, 51 mobs summon, fight and die, 222 loot tables roll, every item model, texture, font and lore-book cover in the jar resolves. Not repeated on the preview3 jar.
