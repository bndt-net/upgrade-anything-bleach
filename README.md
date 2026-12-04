# Bleach Mod Project

Everything for the mod Shonen Awakening: Bleach (mod id `bleachmod`, formerly "Bleach: Soul Reaper"; Minecraft 26.3,
NeoForge) lives in this folder.

| Folder | What's in it | Who changes it |
| --- | --- | --- |
| `UsableMod/` | The finished, working mod jar. Copy it into a `mods` folder to play. Refreshed by every successful build. | The build only |
| `UsableModpack/` | The finished pack files (CurseForge zip and `.mrpack`) for a fresh install. Not in the repository (over 100 MB); also attached to the GitHub release. | `Pack/tools/build_packs.py` only |
| `ToTest/` | What to try in the game. `README.md` is the list to follow; `Results.md` records what was seen. | Every session, its own file in `parts/` |
| `ModSource/` | The mod's source: code and game assets in `src/`, texture and model generators in `tools/`, build files. | Agents, by role (see `CLAUDE.md`) |
| `Design/` | What the mod should do: progression, items, Hollow roster, dimensions, quests. | Lore Keeper + whoever owns the feature |
| `Research/` | What we learned and where from. Start with `ResearchLibrary.md`. | Anyone, when a finding shapes a decision |
| `Pack/` | The modpack side: pack overrides, the extra mod list, the builder (`tools/build_packs.py`), and the Upgrade Arsenal changes as patches (`upgradearsenal/`). See `Pack/README.md`. | Whoever owns the pack change |
| `CHANGELOG.md` | What changed from release to release, including which modpack files changed. | Whoever cuts a release |
| `References/` | Outside material, read-only: the modpacks, downloaded modding docs, Upgrade Anything source. | Nobody (re-download instead) |
| `CLAUDE.md` | Roles and working rules for agents. | Project owner |

## Releases

The pack files (`Shonen-Awakening-<version>-CurseForge.zip`, `.mrpack`) and the mod jar are attached to the GitHub
releases; they are too large for the repository. [`CHANGELOG.md`](CHANGELOG.md) lists every release, what changed in
the mod, in Upgrade Arsenal and in the pack, and the modpack files that changed since the release before.

## Build

From `ModSource`:

```powershell
$env:JAVA_HOME = "$env:USERPROFILE\.jdks\jdk-25.0.5.1+2"; .\gradlew.bat build --console=plain
```

The jar appears in `UsableMod/`.
