# Game parts

Finished pieces of code, ready for the game to use.

## The ground: `ground.js` and `ground.json`

Draws grass, petal paths, the stone town square, stepping stones and water at true size. There are no ground tile pictures. The painter makes the ground from the map, so everything can take any shape, with soft, rounded edges. Colors and amounts (how much grass, how many petals, how big the square's stones are) are in `ground.json`.

How to use it:

1. `const map = AfterglowGround.tiles(rows, 'P')` turns a tile map (a list of strings, one letter per 32 by 32 tile) into an edge function for paths. Do the same for water with its own letter.
2. `const g = AfterglowGround.painter(settings)`, where `settings` is the contents of `ground.json`.
3. `g.paint(x, y, width, height, {path, water, square, steps})` returns `data` (the picture) and `wet` (1 where water shows). Neighboring pieces line up exactly, so draw the map in pieces, such as 512 by 512, when they come near the screen, and keep them.
4. For moving water, call `g.ripple(x, y, width, height, wet, water, t, out)` with `t` going from 0 to 1. It repeats smoothly. Make 24 pictures ahead of time and show them over 3.6 seconds; do not run it every frame.

Notes:
- A 640 by 384 piece took about 0.3 seconds to paint on the test computer. Paint pieces before they are needed.
- A path 1 tile wide comes out 28 to 36 pixels wide; 2 tiles wide comes out 58 to 70. The wobble is on purpose.
- The far bank of water is 6 pixels tall. The picture decides where water shows, so use `wet` or the edge function for where faeries can walk.
- Bridges, the waterfall and the entrances are pictures in `art/valley/`, drawn on top of the painted ground.

The game does not use `tiles()` for the valley. `game/land.js` gives the painter smooth edges straight from the shapes in `map/valley.json`. To join a new building to the path, add a line to `steppingStones` there, from its door to just inside the path, then run `tools/valley-build/build.js` so no flowers grow on the stones.
