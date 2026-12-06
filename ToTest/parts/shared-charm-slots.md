# Shared charm slots (Upgrade Arsenal owns them; Bleach charms and UA relics share them)

Systems lane, 2026-12-05. **Needs the Upgrade Arsenal build from branch `charm-slots`** (worktree
`UpgradeArsenal-charms`, jar `UpgradeArsenal-charms\build\libs\upgradearsenal-1.5.0.jar`). With an older Upgrade
Arsenal, Bleach keeps its own 3 slots exactly as before. Self-tests pass on both sides, but **nobody has played both
mods together in one client yet**.

## 1. Where the slots are (riskiest)

Open the inventory. There are 4 charm slots in a panel to the **left** of the inventory. Armour, offhand, Guide, Quests
and the recipe book keep their usual places. Shift-click a Bleach charm (for example the Soul Chain Link) or an Upgrade
Arsenal relic: it goes into a free slot. Open the recipe book: the panel steps aside and a small charm button opens the
charm screen. Failure: something covers the armour slots, or a click on the panel throws the held item.

## 2. Old Bleach slots move over once

Use a world where the old Bleach charm slots held charms, then log in with the new Upgrade Arsenal. The charms appear in
the new panel, and nothing is doubled. If they do not fit, the rest goes to the inventory or drops at your feet. Log
out and back in: nothing moves again.

## 3. Relics work only from a slot

A relic carried in the bag does nothing. Its tooltip reads "Relic · equip in a charm slot". Put it in a slot and its
bonus applies (Brass Knuckle: more attack). On the first login, chat tells you this once.

## 4. Death

On a normal death the charm slots drop. (Before this change the pack kept Bleach charms. Turn on
`keepCharmsOnDeath = true` in `upgradearsenal-charms-synced.toml` to bring that back.) Worn Soul Chain Link: it
breaks, one random other charm stays, and the rest drop. Gigai Charm (in a slot or in the bag): the inventory and all
charm slots are kept, and one Gigai Charm is used up.

## 5. Worn on the body

Bleach charms show on the body where they did before (hip, belt). Relics sit on the belt. Check in third person, with
both the wide and the slim skin.
