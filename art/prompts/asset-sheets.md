# Gemini requests: asset sheets

Several things in one picture, so more art gets done for each Gemini picture. Small things go six to a sheet, medium things two, and big things get a picture of their own, because Gemini has only so much detail to spread around.

How it works:
1. Start a new Gemini chat. Attach the sheet's picture from `art/reference/gemini-sheets/`, plus `art/reference/village-day.png` for the look and `art/reference/palette.png` for the colors.
2. Paste "The rules" and then that sheet's list, in one message.
3. Give the result to Claude. Claude cuts it apart with `tools/split_sheet.py`, cleans each piece, and makes the night glow.

If one thing on a sheet is weak, ask Gemini: "Redo only the daisy. Keep everything else exactly the same."

The great blossom tree and the waterfall stay with Claude: the waterfall moves, and the tree is too big for Gemini's pixels. The lamp moves too, so Gemini draws four stages of it opening and Claude makes the steps in between.

**Block size:** the rules say 4 by 4, which is right for sheets 1, 3 and 8. For sheets 4, 5, 6 and 7 change it to 3 by 3. Gemini drew sheet 1 with 4 by 4 blocks when the draft had 8 by 8, so its flowers came out twice as big as asked.

**Order:** 1, 8, 3, 6, 7, 5, 4. Skip sheet 2 for now, because the valley has no pond. The flowers come first because they are everywhere in the game, then the gate, hollow and lake, which are the roughest. Sheets 3, 6 and 7 now show the angled versions the game uses.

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

## Sheet 4: bridges (`4-bridges.png`)

```
This sheet has two wooden bridges on a 341 by 341 pixel grid, both seen from above at an angle, made of the same warm wood.
Left: 1. a bridge that is walked from left to right, with one railing of twisted living branches along the far side only and none along the near side.
Right: 2. a bridge that is walked from bottom to top, with railings of twisted living branches along both sides.
Keep the walking surface of each one clear and flat.
```

## Sheet 5: misty forest entrance (`5-misty-forest.png`)

```
This sheet has one big item on a 341 by 341 pixel grid: the way in to a misty forest. Two ancient trees lean together into an archway. Through it you only see darkness, faint tree trunks and bands of pale mist. Moss, hanging vines, tiny mint mushrooms and periwinkle flowers at the roots. Draw only the entrance, not the forest beyond it.
```

## Sheet 6: firefly hollow entrance (`6-firefly-hollow.png`)

```
This sheet has one big item on a 341 by 341 pixel grid, about 272 pixels wide and 285 tall: the way in to a firefly hollow. An old tree grows on top of a mound. Thick roots frame a round, very dark opening on the left side of the mound, turned toward the left, because players walk into it from the left. Keep the opening in that exact spot, at that angle, and big enough to walk into. A few tiny yellow fireflies in the dark. Golden mushrooms and moss at the roots. Draw only the entrance, not the hollow inside it.
```

## Sheet 7: royal lake entrance (`7-royal-lake.png`)

```
This sheet has one big item on a 341 by 341 pixel grid, about 176 pixels wide and 259 tall: the way in to a royal lake. A pale stone archway with two pillars, turned at an angle, with a pink water lily crown and a teal gem at the top, teal gems on the pillars, hanging vines, moss and small white flowers. Its bottom step slopes up to the right, and pale mist spreads along the ground in front of it. Keep the angle, the slope and both pillars exactly where they are. The opening is empty and must show the flat blue background, because players walk through it. Where my draft looks jagged from being slanted, draw it clean. Draw only the archway, not the lake.
```

## Sheet 8: lamp post (`8-lamp.png`)

```
This sheet has the same lamp post four times on a 256 by 256 pixel grid, each about 43 pixels wide and 105 tall. It is a pink flower bud on a tall stem, and it opens at dusk to show a light bulb inside. The four pictures are steps of one animation, left to right: 1. the bud fully closed, no bulb showing. 2. the petals just starting to loosen. 3. the bud half open, with the top of the bulb showing. 4. the flower wide open, like a water lily, with the whole round bulb in the middle.
The stem, the two leaves, the green leaves under the bud and the stones at the bottom must be exactly the same in all four, pixel for pixel, at the same height. Only the petals and the bulb change. Keep the same number of petals in every step, each with its own clear outline, so each petal can be followed from step to step. The bulb is a plain warm cream yellow, switched off, with no glow and no rays.
```
