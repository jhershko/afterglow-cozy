# Afterglow

A cozy two-player faerie village game. Playable so far: walking the whole valley alone, by day and night, at https://jhershko.github.io/afterglow-cozy/

- `STYLE.md`: how the game looks
- `HANDOFF.md`: instructions for making the art
- `map/`: the approved valley layout. `valley-map.png` is the picture, `valley.json` holds the positions, `scenery.json` lists every tree and flower (made by `tools/valley-build/build.js`, so change `valley.json` and run that again)
- `index.html`: the game's page
- `version.json`: made by `tools/stamp.py`. Run that before every push, so browsers never mix old and new files
- `game/`: the game's code and settings
  - `settings.json`: zoom, walking speed, camera. `things.json`: for each picture, where feet can't go, its shadow, and how entrances and the see-through tree behave
  - `time.json`: how long day, night, dusk and dawn last, and the night colors. `clock.js`: the time of day, which only moves while the game is open. `light.js`: tints each picture for dusk and night. `glow.json`: what glows and how strongly. `glow.js`: the glowing flowers, windows, entrances, lamps and wings, and the light they throw. `fireflies.json` and `fireflies.js`: how many fireflies, where, and how they drift and blink
  - `main.js`: loading, keys, moving, camera, drawing. `world.js`: what stands where and what blocks you. `land.js`: the shape of paths, water and woods. `ground-view.js` and `ground-worker.js`: paint the ground in the background. `debug.js`: the debug menu
  - `faerie-rig.js`, `faerie-rig.json`: the walking, winged faeries
- `prototypes/walk-test.html`: a small meadow to walk both faeries around in
- `tools/`: scripts that make and check the art. `walk.py` makes the walk, `walk-rig/` joins the wings to it, `walk-test/` builds the meadow page, `valley-map/` draws the map, `valley-build/` places the trees and flowers, `valley-test/` walks the valley and reports problems
- `art/reference/`: pictures to match, including `asset-sheet.png`, which shows every finished picture
