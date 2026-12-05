# UsableModpack

The finished modpack, ready to install. Written by `python Pack/tools/build_packs.py` only (it also keeps a copy in
`Pack/out/`). The mod jar on its own is in `UsableMod/`.

| File | For |
|---|---|
| `Shonen-Awakening-<version>-CurseForge.zip` | CurseForge app: Create Custom Profile > Import, pick the zip |
| `Shonen-Awakening-<version>.mrpack` | Modrinth App, Prism Launcher, ATLauncher: Add Instance > Import |
| `Shonen-Awakening-<version>-Server.zip` | A dedicated server: unzip into the server folder (read `SERVER-README.txt` inside). Built by `python Pack/tools/build_server_pack.py` from the `.mrpack`: the server mods only, no client-only mods |
| `Shonen-Awakening-<version>-Server.mrpack` | A server host that installs from a Modrinth pack (Modrinth's server hosting): upload it as the server's modpack. Same builder: the index with only server files, no client-only bundled jars |

The two client files hold the same pack: the Bleach mod jar, the patched Upgrade Arsenal jar, the pack's config files and the list of
mods the launcher downloads.

The pack files are over GitHub's 100 MB limit for a file, so they are git-ignored here and attached to the GitHub
release of the same version instead: https://github.com/bndt-net/upgrade-anything-bleach/releases

What to try in the game after installing is in `ToTest/README.md`.
