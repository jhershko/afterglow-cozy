# Gemini requests: asset sheets

Several things in one picture, so more art gets done for each Gemini picture. Small things go six to a sheet, medium things two, and big things get a picture of their own, because Gemini has only so much detail to spread around.

How it works:
1. Start a new Gemini chat. Attach the sheet's picture from `art/reference/gemini-sheets/`, plus `art/reference/village-day.png` for the look and `art/reference/palette.png` for the colors.
2. Paste "The rules" and then that sheet's list, in one message.
3. Give the result to Claude. Claude cuts it apart with `tools/split_sheet.py`, cleans each piece, and makes the night glow.

If one thing on a sheet is weak, ask Gemini: "Redo only the daisy. Keep everything else exactly the same."

The great blossom tree and the waterfall stay with Claude: the waterfall moves, and the tree is too big for Gemini's pixels. The lamp moves too, so Gemini draws four stages of it opening and Claude makes the steps in between.

**Block size:** the rules say 4 by 4, which is right for sheets 1, 3 and 8. For sheets 4, 5, 6 and 7 change it to 3 by 3. Gemini drew sheet 1 with 4 by 4 blocks when the draft had 8 by 8, so its flowers came out twice as big as asked.

**Order:** everything is done except sheet 4, the bridges. Skip sheet 2 for now, because the valley has no pond. The flowers come first because they are everywhere in the game, then the gate, hollow and lake, which are the roughest. Sheets 3, 6 and 7 now show the angled versions the game uses.

## The rules

```
I'm making a cozy pixel art game about small faeries in an enchanted valley. The first picture is a sheet of rough drafts on a flat blue background. The second shows the game's look. The third is the game's color palette: use these colors, and don't draw the palette or its labels.

Redraw every item on the sheet as finished art. Same number of items, each in the same spot, at the same size, facing the same way, standing on the same ground line. Make each one prettier and more detailed than my draft, with its own personality. Don't just copy the draft.

Rules for the whole sheet:
- Real pixel art. My draft is made of square blocks, each 4 by 4 in a 1024 by 1024 picture. Use blocks of exactly that size, on that same grid, everywhere. Never use smaller blocks to add detail. No blur, no smooth edges.
- A complete dark outline, one block thick, around every item, with no gaps, tinted to match what it surrounds (dark berry on pink, dark teal green on leaves, plum brown on wood). Never black.
- About six shades for each color. Light comes from the upper left. Shadows lean berry, highlights lean warm cream.
- Plain daylight. No glow, no sparkles, no shadow on the ground.
- Flat #0000ff background everywhere, also between leaves and through openings. Never use that blue inside an item. Keep a wide blue gap between items so nothing touches.
- No text, labels, borders, grid lines or extra items.
```

## Sheet 1: village flowers (`1-flowers.png`)

```
This sheet has six small flowers on a 128 by 128 pixel grid, each about 18 to 30 pixels wide and 24 to 28 tall. The bloom is the star, and each needs its own clear shape.
Top row, left to right: 1. a pink tulip. 2. a little clump of three white daisies. 3. a golden flower spire, like a small lupine.
Bottom row: 4. a round, ruffled coral peony. 5. an arching stem with three butter yellow bellflowers. 6. a low patch of tiny pink meadow flowers in grass.
```

## Sheet 2: pond plants (`2-pond.png`), not needed yet

```
This sheet has four pond plants on a 128 by 128 pixel grid, seen from above at an angle.
Top row, left to right: 1. a pink water lily open on its leaf. 2. a large lily pad with a notch.
Bottom row: 3. a stand of cattails. 4. a small lily pad with a notch.
```

## Sheet 3: valley gate (`3-gate.png`)

```
This sheet has one big item on a 256 by 256 pixel grid, about 157 pixels wide and 187 tall: the closed gate of the valley. It is turned at an angle, because players walk up to it from the right. The right edge is nearer the back and the bottom edge slopes up to the right. Keep that angle and slope exactly. Two old, living trees curve together into an arch with leaves and pink blossoms, around tall wooden double doors with a big heart-shaped leaf carved across both. Small plain black hinges. Welcoming, not scary. Where my draft looks jagged from being slanted, draw it clean.
```

## Valley gate, done (Jan 1)

Made by `tools/gemini_valley_gate.py` from a page of four ideas (`art/source/gemini/3-valley-gate-ideas.png`): a gate built into roots, a cliff, a rose hedge or a stone wall. The prompt asked for a front view by mistake, and the road reaches the gate from the right, so the tool slants the picture to face the road. That worked well enough to skip another Gemini picture. Run it with `cliff` or `roots`.

## Misty forest edge, done without Gemini (Jan 1)

Built from the game's own trees, stones and log by `tools/misty_forest.py`. Gemini's forest scenes (`art/source/gemini/5-misty-forest-walls.png`) were tried first and looked too much like AI art.

## Great blossom tree, done (Jan 1)

The first prompts written with the "calm art" rules in `STYLE.md`. Two pictures, because a whole tree of this size would need pixels smaller than the game's, and that is where the speckle came from. Claude builds the tree from the parts. For both: a new Gemini chat, attach `calm-style.png`, then `palette.png`. Check what comes back with `tools/art_check.py`.

Trunk:

```
You're making pixel art for a cozy game about small faeries. The first picture shows finished art from the game. Match that style exactly: one bold, simple idea for each thing, a clear outline, big calm surfaces, and just a few well-placed details. The second picture is the game's color palette: use these colors, and don't draw the palette or its labels.

Draw one thing: the bare trunk of the great blossom tree, the oldest and largest tree in the valley. Only the trunk. I'll add the blossoms myself from another picture.

THE IDEA: a wide, friendly, sturdy trunk with one heart-shaped hollow in the middle. The heart is the only special detail.

THE SHAPE
- Short and very wide, like a bell: thick in the middle, spreading into five or six fat, rounded roots at the bottom.
- At the top it splits into four thick, simple branches that reach up and out like an open hand. They end in plain blunt ends near the top of the picture, because blossoms will cover them.
- Seen from the front and slightly from above, like the cottages.

THE SURFACE
- Warm brown bark in six flat shades. Big, smooth areas of plain color, with about ten long, curved bark lines that follow the trunk. Leave the space between the lines empty.
- Two soft patches of moss where the roots begin. Nothing else grows on it.
- Light comes from the upper left: a broad light side, a broad dark side, one clean edge between them.

THE PIXELS
- A square picture on a grid of 256 by 256 squares. Every square is one flat color and the same size. Draw directly on that grid, as if placing each square by hand.
- The trunk is about 230 squares wide and 235 tall, centered.
- Put colors down in chunky patches of at least six squares. No single stray squares, no speckle, no fine texture.
- An outline one square wide all the way around, in dark plum brown.
- Plain flat #0000ff background, never used inside the trunk.
- No leaves, flowers, vines, mushrooms, animals, sparkles, glow, ground, shadow or text.
```

Blossoms:

```
You're making pixel art for a cozy game about small faeries. The first picture shows finished art from the game. Match that style exactly: one bold, simple idea for each thing, a clear outline, big calm surfaces, and just a few well-placed details. Look closely at the pink tree in it: I want the same kind of blossoms, bigger and softer. The second picture is the game's color palette: use these colors, and don't draw the palette or its labels.

Draw four separate clumps of pink blossoms in one picture, in a 2 by 2 arrangement. I'll copy and overlap them to build the crown of a giant blossom tree. Each is a soft, puffy cloud of flowers, seen from the front and slightly from above.
1. Top left: a wide, low mound, about 115 squares wide and 75 tall.
2. Top right: a round, full puff, about 95 wide and 80 tall.
3. Bottom left: a small round puff, about 65 wide and 55 tall.
4. Bottom right: a wide clump with three short, rounded tassels of blossoms hanging from its bottom edge, about 105 wide and 90 tall.

HOW TO SHADE THEM
- Six flat shades, from pale warm pink to deep berry pink. Light comes from the upper left.
- Each clump is one simple ball of light: a big pale area at the upper left, a big middle pink area, and a berry pink shadow along the lower right. The edges between those areas are scalloped like rounded petals.
- Inside each area, only five or six small petal shapes. The rest stays plain.
- The outside edge is made of round, petal-sized bumps of different sizes.

THE PIXELS
- A square picture on a grid of 256 by 256 squares. Every square is one flat color and the same size. Draw directly on that grid, as if placing each square by hand.
- Put colors down in chunky patches of at least six squares. No single stray squares, no speckle, no fine texture.
- An outline one square wide around each clump, in dark berry.
- Plain flat #0000ff background, never used inside a clump. Keep a wide blue gap between the four.
- No branches, leaves, separate flowers, sparkles, glow, falling petals, shadow or text.
```

Both came back exactly on the grid and passed the check. `tools/great_tree.py` builds the tree. The blossom clumps are the template for redoing the mature trees later: the same kind of clumps in green, on a simple trunk.

## Royal lake lotus, calm version

Same setup: a new chat, `calm-style.png`, then `palette.png`.

```
You're making pixel art for a cozy game about small faeries. The first picture shows finished art from the game. Match that style exactly: one bold, simple idea for each thing, a clear outline, big calm surfaces, and just a few well-placed details. The second picture is the game's color palette: use these colors, and don't draw the palette or its labels.

Draw one thing: a giant pink lotus flower that is the doorway to the royal lake.

THE IDEA: one huge open lotus with a round doorway in its heart.

THE SHAPE
- Eight or nine very large, plain petals in two layers around a tall, rounded opening. The petals are as thick and simple as the petal roof of the first cottage.
- The flower is turned so the opening faces the lower left, because players walk up to it from the left.
- The opening is about 50 squares wide and 75 tall. Inside is only soft, pale blue-green mist, in three flat shades.
- In front of the opening, at its foot, lies one big round lily pad, flat and plain, to step onto.
- Behind the flower, three large, plain lily pads at different heights. Nothing else.

THE SURFACE
- Pink petals in six flat shades: pale warm pink at the upper left, deep berry pink at the lower right. One or two long curved lines on each petal. The rest stays plain.
- Lily pads in five flat greens, each with one notch and four or five simple veins.
- Light comes from the upper left: a broad light side, a broad dark side, clean edges between them.

THE PIXELS
- A square picture on a grid of 256 by 256 squares. Every square is one flat color and the same size. Draw directly on that grid, as if placing each square by hand.
- The whole thing is about 240 squares wide and 215 tall, centered.
- Put colors down in chunky patches of at least six squares. No single stray squares, no speckle, no fine texture.
- An outline one square wide all the way around, and between petals, in dark berry or dark green.
- Plain flat #0000ff background, never used inside the drawing.
- No curly vines, water drops, buds, small flowers, sparkles, glow, water, ground, shadow or text.
```

## Firefly hollow, calm version

```
You're making pixel art for a cozy game about small faeries. The first picture shows finished art from the game. Match that style exactly: one bold, simple idea for each thing, a clear outline, big calm surfaces, and just a few well-placed details. The second picture is the game's color palette: use these colors, and don't draw the palette or its labels.

Draw one thing: a giant fallen hollow log that is the doorway to the firefly hollow.

THE IDEA: a huge, mossy hollow log you can walk into, with one big flower beside the opening.

THE SHAPE
- A short, very thick log lying on the ground. Its round open end faces us and slightly to the left, because players walk up to it from the left. The rest of the log runs back to the right and ends in a chunky broken stump.
- The opening is a wide, friendly circle with a thick, smooth rim of pale wood, about 75 squares wide and 80 tall. Its bottom is level with the ground, so it's easy to walk in. Inside it is plain dark plum, in three flat shades.
- One thick blanket of moss over the top of the log, with a soft, scalloped lower edge.
- One very large pink flower with five plain petals at the upper left of the rim. Two big, plain leaves under it. Nothing else.

THE SURFACE
- Warm brown bark in six flat shades. Big, smooth areas of plain color, with about ten long, curved bark lines along the log. Leave the space between the lines empty.
- Moss in four flat greens: one big light area and one big dark area.
- Light comes from the upper left: a broad light side, a broad dark side, clean edges between them.

THE PIXELS
- A square picture on a grid of 256 by 256 squares. Every square is one flat color and the same size. Draw directly on that grid, as if placing each square by hand.
- The whole log is about 240 squares wide and 170 tall, centered.
- Put colors down in chunky patches of at least six squares. No single stray squares, no speckle, no fine texture.
- An outline one square wide all the way around, in dark plum brown.
- Plain flat #0000ff background, never used inside the drawing.
- No vines, ferns, ivy, mushrooms, small flowers, fireflies, sparkles, glow, ground, shadow or text.
```

## Sheet 4: bridges (`4-bridges.png`)

```
This sheet has two wooden bridges on a 341 by 341 pixel grid, both seen from above at an angle, made of the same warm wood.
Left: 1. a bridge that is walked from left to right, with one railing of twisted living branches along the far side only and none along the near side.
Right: 2. a bridge that is walked from bottom to top, with railings of twisted living branches along both sides.
Keep the walking surface of each one clear and flat.
```

## Sheet 5: misty forest entrance, done

Made by `tools/gemini_mushrooms.py` straight from the page of four ideas (`art/source/gemini/5-misty-forest-ideas.png`).

## Sheet 6: firefly hollow entrance, done

Redrawing our draft kept too much of it. What worked: first a picture with four very different ideas (no draft attached, only `village-day.png` and `palette.png`), then a finished version that combined the favorites. Do the same for other big places. Gemini's blocks came out 2.909 wide instead of 4, which was fine; `tools/gemini_hollow.py` handles it.

## Sheet 7: royal lake entrance, done

Made by `tools/gemini_lotus.py` straight from the page of four ideas (`art/source/gemini/7-royal-lake-ideas.png`), which had more detail than the game needs. No finished version from Gemini was needed.

## Sheet 8: lamp post (`8-lamp.png`)

```
This sheet has the same lamp post four times on a 256 by 256 pixel grid, each about 43 pixels wide and 105 tall. It is a pink flower bud on a tall stem, and it opens at dusk to show a light bulb inside. The four pictures are steps of one animation, left to right: 1. the bud fully closed, no bulb showing. 2. the petals just starting to loosen. 3. the bud half open, with the top of the bulb showing. 4. the flower wide open, like a water lily, with the whole round bulb in the middle.
The stem, the two leaves, the green leaves under the bud and the stones at the bottom must be exactly the same in all four, pixel for pixel, at the same height. Only the petals and the bulb change. Keep the same number of petals in every step, each with its own clear outline, so each petal can be followed from step to step. The bulb is a plain warm cream yellow, switched off, with no glow and no rays.
```
