# Afterglow

A cozy two-player faerie village game. Nothing playable yet.

- `STYLE.md`: how the game looks
- `HANDOFF.md`: instructions for making the art
- `map/`: the approved valley layout. `valley-map.png` is the picture, `valley.json` holds the positions
- `game/`: code and settings for the game itself. So far only the walking, winged faeries (`faerie-rig.js`, with every tunable number in `faerie-rig.json`)
- `prototypes/walk-test.html`: a small meadow to walk both faeries around in
- `tools/`: scripts that make and check the art. `walk.py` makes the walk, `walk-rig/` joins the wings to it, `walk-test/` builds the meadow page, `valley-map/` draws the map
- `art/reference/`: pictures to match, including `asset-sheet.png`, which shows every finished picture
