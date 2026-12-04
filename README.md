# Bleach Mod Project

Everything for the Bleach: Soul Reaper mod (Minecraft 26.3, NeoForge) lives in this folder.

| Folder | What's in it | Who changes it |
| --- | --- | --- |
| `UsableMod/` | The finished, working mod jar. Copy it into a `mods` folder to play. Refreshed by every successful build. | The build only |
| `ModSource/` | The mod's source: code and game assets in `src/`, texture and model generators in `tools/`, build files. | Agents, by role (see `CLAUDE.md`) |
| `Design/` | What the mod should do: progression, items, Hollow roster, dimensions, quests. | Lore Keeper + whoever owns the feature |
| `Research/` | What we learned and where from. Start with `ResearchLibrary.md`. | Anyone, when a finding shapes a decision |
| `References/` | Outside material, read-only: the modpacks, downloaded modding docs, Upgrade Anything source. | Nobody (re-download instead) |
| `CLAUDE.md` | Roles and working rules for agents. | Project owner |

## Build

From `ModSource`:

```powershell
$env:JAVA_HOME = "$env:USERPROFILE\.jdks\jdk-25.0.5.1+2"; .\gradlew.bat build --console=plain
```

The jar appears in `UsableMod/`.
