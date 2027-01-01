# Art files

Each faerie folder has `front.png`, `side.png` (facing right; the game mirrors it for left) and `back.png`, without wings. Feet sit 4 pixels above the bottom of a 64 by 80 frame, centered.

`wings/` has the matching wings for each view: 32 frames side by side, each 108 by 96, both wings in place. Draw them centered on the faerie with the feet at height 84. Wings go behind the body for front and side, and in front of it for back.

`walk/` has the approved walk for each view: 8 frames side by side, each 64 by 80, with the feet on the same line as the standing art. `walk.json` has the timing. The walk is made from the standing art by `tools/walk.py`, which writes its strips to a folder of your choice as `walk-front.png` and so on.

`wings/trail-front.png`, `trail-side.png` and `trail-back.png` are the same wings sitting a little farther back, used while moving. They have three rows, from a slight trail to a full one. Don't place wings on a walking faerie by hand: `game/faerie-rig.js` does it, so they follow the back in every frame.
