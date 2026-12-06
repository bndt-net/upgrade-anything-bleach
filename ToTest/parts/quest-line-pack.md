# Reiatsu quest line: rewards by path and bosses (2026-12-05)

The Bleach quest line in Upgrade Arsenal's quest screen (the "Reiatsu" tab) now pays each path its own gear and has boss steps. Pictures: `ToTest/shots/quests/`.

## Rewards by path

1. New world in the pack. Pick the Reiatsu card and land on **Quincy** (or `/bleach path quincy`). Kill one Hollow and claim **Something in the Dark** in the quest screen: you get 4 Onigiri and a **Spirit Arrow Quiver**, not an Asauchi. Chat names the path item ("For your path: ...").
2. Reach stage 1 and claim **The Soul Answers**: Quincy Tunic, Trousers and Mantle instead of the shihakusho; the badge and 3 Soul Candy as before.
3. Do the same as a **Fullbringer** (Shunko Wraps, chainmail) and a **Hollow** (2 Healing Salve; Arrancar Jacket and Hakama, 1 Healing Salve).
4. As a **Soul Reaper** nothing changed: Asauchi, shihakusho, Tempering Stones.
5. A Quincy, Fullbringer or Hollow claiming **A Second Shape** gets no Tempering Stone but more spirit XP (300 more).
6. Pick **Cursed Energy** (or Nen, Titan) instead of Reiatsu, then kill a Hollow and claim Something in the Dark: an Iron Sword and 4 Onigiri, and a little **renown** (about a third of the quest's spirit XP); no Soul Candy anywhere (Golden Carrots instead). Kan is the same for everyone.
7. The step's reward panel shows the shared items as icons and three lines: "+N items fitted to your path", "+N spirit XP (renown on another path)", "+N Kan".
8. Pay once: claim a quest in the quest screen, then try again there: refused. Old world where you claimed quests in the handbook before: they show as claimed in the quest screen and pay nothing again.

## Bosses

1. **Menos Grande**, **Adjuchas**, **Vasto Lorde** (Hueco Mundo chapter) and **The Other Me** are now boss steps: the boss's model is drawn on the node and the panel names it. Take the **Trial Seal** and use it on the ground: a Gillian (or an Adjuchas / Vasto Lorde of a random kind) appears. Kill it: the quest completes and pays once.
2. New steps in **The Hunt**: The Grand Fisher, The Caller of Menos (Hooleer), The Sand Giant (Runuganga). Each can be called with a Trial Seal, or killed where it spawns.
3. New steps in **The Endless Night**: The Sexta, Quinta, Cuarta and Primera Espada. Their Trial Seal stays shut with "No Trial Seal: fight it in Las Noches". Kill the Espada in its hall in Las Noches: the step completes. **The Privaron** is a boss step the same way.
4. New Soul Reaper steps in **Soul Society**: a duel step for each captain (Soi Fon, Byakuya, Hitsugaya, Kenpachi, Yamamoto). Win the duel (the captain yields): the step completes. The Trial Seal stays shut ("challenge the captain in the Seireitei").
5. Without Upgrade Arsenal (standalone mod): the same quests are in the handbook, and the handbook shows the rewards of your own path.

Report anything that pays twice, pays the wrong path's gear, or a boss step that never completes.

## Boss rewards (audit 2026-12-05)

Boss steps now pay about what Upgrade Arsenal's boss steps pay: diamonds (2 to 8), netherite for Starrk, Yamamoto and the Privaron, and skill points (an Awakening Insight in the quest screen: 1 for Adjuchas, Vasto Lorde, the Horned Hollow, the Privaron, each Espada and captain; 2 for Starrk and Yamamoto). Claim one and use the Insight: a Reiatsu player gets a point in the Bleach skill tree.

## Pictures

From `ModSource`, with the merged Upgrade Arsenal jar in `run-pack/mods`:

    $env:JAVA_HOME="$env:USERPROFILE\.jdks\jdk-25.0.5.1+2"; $env:JAVA_TOOL_OPTIONS="-Dupgradearsenal.shots=C:\Users\angel\Documents\ModPacks\BleachModProject\ToTest\shots\quests -Dupgradearsenal.shots.script=C:\Users\angel\Documents\ModPacks\BleachModProject\ToTest\shots\quests\quest_shots.txt"; .\gradlew.bat runPackClient --console=plain; Remove-Item Env:JAVA_TOOL_OPTIONS