# Art files

Each faerie folder has `front.png`, `side.png` (facing right; the game mirrors it for left) and `back.png`, without wings. Feet sit 4 pixels above the bottom of a 64 by 80 frame, centered.

`wings/` has the matching wings for each view: 32 frames side by side, each 108 by 96, both wings in place. Draw them centered on the faerie with the feet at height 84. Wings go behind the body for front and side, and in front of it for back.

`walk/` has the approved walk for each view: 8 frames side by side, each 64 by 80, with the feet on the same line as the standing art. `walk.json` has the timing. The walk is made from the standing art by `tools/walk.py`, which writes its strips to a folder of your choice as `walk-front.png` and so on.

`wings/trail-front.png`, `trail-side.png` and `trail-back.png` are the same wings sitting a little farther back, used while moving. They have three rows, from a slight trail to a full one. Don't place wings on a walking faerie by hand: `game/faerie-rig.js` does it, so they follow the back in every frame.

## Places, plants and buildings

Every picture is at true size and stands on its bottom edge. A file ending in `-glow.png` is the same size and holds only the parts that light up at night. Sizes are in `STYLE.md`.

- `valley/`: the great blossom tree, blossom trees, waterfall (12 pictures that repeat, about one second in all), bridges, gate and entrances. `entrances.json` says which entrance pictures to use and where each doorway meets the ground. Each bridge has a `-front.png` the same size, drawn over the faeries. `mist-wisp.png` can drift across the misty forest opening.
- `village/`: the three cottages, and `lamp/`, the lamp flower that opens at dusk (`lamp.json` has the timing). `acorn-options/`, `lamp-options/` and `before-doors/` are earlier versions, not used in the game.
- `lake/`: the giant water plants around the royal lake entrance, made by `tools/gemini_lake_plants.py`. Each has a mirrored copy.
- `source/`: what the finished pictures were made from. `gemini/` has Gemini's original sheets; `tools/gemini_lamp_gate.py` makes the twelve lamp pictures, `tools/gemini_valley_gate.py` the gate and `tools/gemini_misty_walls.py` the misty forest edge. `gemini-flowers/` has Gemini's six flowers at full size, and `flowers-v1/` the earlier flowers whose colors are reused. `tools/gemini_flowers.py` turns them into all sixteen flowers.
- `flowers/`, `pond/` and `forest/`: plants, stones, crystals and trees. `forest/` is for the misty forest, but its trees are used in the valley too.
- There are no pictures for grass, paths or water. `game-parts/ground.js` paints them.
