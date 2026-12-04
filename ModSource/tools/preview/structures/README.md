Offline structure preview: runs a layout through `Builder` headless (no game, no server) and draws two isometric views and floor plans to `<id>.png`.
Compile first (`.\gradlew.bat compileJava` with JAVA_HOME set), then from `ModSource`: `python tools/preview/structures/render_structures.py urahara_shop` (or `overworld`, `all`, or several ids).
Options: `--seed N` (layout variants), `--terrain slope` (ground tilted to the site's `steep` limit), `--out DIR`, `--no-record` (redraw cached data), `--refresh-classpath`.
Blue hatching marks covered floor at block light 0; gold squares are chests, dots are mobs (red hostile) and lights. Unknown blocks draw magenta and are listed.
`before/` holds the renders from before the 2026-12 overworld rebuild; `slope/` and `seed*/` hold variant renders.
