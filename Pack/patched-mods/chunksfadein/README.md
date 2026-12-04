# Chunks Fade In 3.0.29, patched for Distant Horizons 3.4.0

Chunks Fade In 3.0.29 (the newest release for Minecraft 26.3) crashes the client on joining a world when Distant
Horizons 3.4.0 is installed. This folder holds a rebuilt jar that fixes it, and the source it was built from.

| File | What it is |
|---|---|
| `chunksfadein-neoforge-3.0.29-26.3-dh340fix.jar` | The patched NeoForge jar. Mod id `chunksfadein`, version `3.0.29-26.3-dh340fix`. sha1 `a836ef28459b12bbccd2bd99b2491a4bb138469b`. |
| `chunksfadein-dh340fix.patch` | The change, as a diff against upstream. Apply with `git apply`. |
| `chunksfadein-3.0.29-26.3-dh340fix-source.zip` | The complete patched source tree (upstream plus the patch). |
| `LICENSE-GPL-3.0.txt` | Upstream's licence. |

- Upstream: https://github.com/kerudion/chunksfadein, branch `26.3`, commit `1a3d480c79c7e48e459cb3498f75b3b67e635e51`
  (tag `v3.0.29-26.3`). Author: kerudion (koteinik).
- Licence: GPL-3.0-only. Anyone who gets the jar must be able to get the source, so **ship the patch or the source zip
  wherever the jar goes** (a link to this folder in the pack's notes is enough if the folder is public).
- This is not an official build. Do not report problems with it to the Chunks Fade In author; when upstream releases
  a build that supports Distant Horizons 3.4, switch back to the Modrinth file and delete this one.

## What was wrong

Distant Horizons 3.4.0 moved its renderers behind a new public API (`api.interfaces.render.renderDef`). Chunks Fade In
hooks into those renderers with mixins written for the 3.3.x layout:

| Distant Horizons 3.3.x | 3.4.0 |
|---|---|
| `LodBufferContainer.minCornerBlockPos` is a `DhBlockPos`; constructor `(long, DhBlockPos)` | `DhApiVec3i`; constructor `(long, DhBlockPos, EDhApiTerrainVertexFormat)` |
| `RenderParams` | `RenderParam` / `DhApiRenderParam` |
| `BlazeDhTerrainRenderer.render(RenderParams, boolean, SortedArraySet<LodBufferContainer>, IProfilerWrapper)`, `init` flag, `tryInit()` | `render(DhApiRenderParam, EDhApiTerrainRenderPass, IDhApiReadOnlyList<IDhApiTerrainBufferContainer>)`, `currentRenderDef`, `tryInit(RenderParam)` |
| Blaze terrain vertex shader inputs `vPosition`, `meta`, `irisMaterial`, `irisNormal`, `textureTile`; varyings at locations 0 to 6 | Packed inputs `vPositionAndMeta`, `materialNormalTile`, `offsetData`, `uvNormal`; varyings at locations 0 to 8 |
| `LodRenderer.metaRenderer` field, `IDhMetaRenderer`, `IDhTerrainRenderer` | Gone: the renderers come from the render definition per frame |

The first mismatch is the crash (`InvalidMixinException` in `BlazeLodBufferContainerMixin`).

## What the patch does

- Ports the six Blaze3D hooks (`compat/dh/mixin/blaze/`) to the 3.4.0 layout. Distant Horizons uses Blaze3D by default
  on 26.3 when Iris is absent, which is this pack's case.
- Shader injection: reads the material from `materialNormalTile.x`, moves the mod's varyings to location 9 and up so
  they no longer collide with the two new Distant Horizons varyings, and declares `cfi_material` as `uint` on both
  sides (it was `uint` out, `int` in).
- Skips the Blaze3D hooks on Distant Horizons older than 3.4.0 instead of crashing.
- **Leaves the OpenGL hooks (`compat/dh/mixin/ogl/`, 13 mixins) out of the build.** They are used only when Distant
  Horizons runs its OpenGL engine (Iris installed, or `renderingEngine = OPEN_GL` in `DistantHorizons.toml`). They
  need a larger rework and Iris 1.11.7 cannot run with Distant Horizons 3.4.0 anyway. With the OpenGL engine this
  build still loads; chunks fade in, the distant LODs do not.

## Tested (2026-12-04)

Client, NeoForge 26.3.0.118, the 2.5.0-preview-bleach profile jars plus the 96-mod extra set (Sodium 0.9.3, Distant
Horizons 3.4.0, no Iris), 112 jars:

- joins a world and stays up for 90 s; no crash report, no mixin error, no shader or pipeline error in the log (the
  same log lines as the run without Chunks Fade In);
- with `mixin.debug.export`, all six targets were transformed and loaded with the injected handlers:
  `BlazeDhTerrainRenderer` (6 injection points in `tryInit`/`render`), `LodBufferContainer`, `BlazeDhMetaRenderer`,
  `RenderPassWrapper`, `RenderPipelineBuilderWrapper`, `ShaderManager.Configs`.

Not tested: nobody has looked at the picture (the run was unattended, in a flat test world), the Fabric build, a
dedicated server with the jar present, the OpenGL engine.

## Rebuilding

Java 25. In the unpacked source: `gradlew :neoforge:build`; the jar lands in `neoforge/build/libs/`.

## Using it in the pack

It is not a Modrinth or CurseForge download, so `extra_mods.json` cannot list it. To ship it, bundle the jar under
`overrides/mods/` (client side only: on Modrinth the mod is client-required, server-unsupported) and keep the Modrinth
`chunks-fade-in` entry out of the list.
