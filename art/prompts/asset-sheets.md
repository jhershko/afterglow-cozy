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

## Valley gate and the barrier it is part of, four ideas (Jan 1)

The finished gate looks wrong standing against trees, so the barrier and the gate get designed together. Attach `village-day.png`, then `palette.png`. Don't attach the old gate. After a favorite is picked, ask for its finished version plus wall pieces to repeat.

```
I'm making a cozy pixel art game about small faeries who live in an enchanted valley. The first picture is a screenshot of the game, for its look and its camera angle. The second is the game's color palette: use these colors, and don't draw the palette or its labels.

I need the gate at the edge of the valley. It is the only way out into the huge outside world, and it is closed. It must make sense as part of a tall natural barrier that goes all the way around the valley, so the barrier matters as much as the gate. A gate standing alone, or stuck onto some trees, is exactly what I don't want.

Draw four very different ideas in one picture, in a 2 by 2 arrangement. In every one, the barrier runs straight across from left to right, is clearly taller and thicker than the gate, and the gate is built right into it, so you can see what holds it up. The barrier keeps going past both sides, so end it raggedly there, with no finished end.
1. Top left: two colossal ancient trees whose roots have grown together into a high living wall. The gate fills the gap between two huge roots.
2. Top right: a mossy rock cliff with ivy, ferns and small ledges. The gate is set deep into an arch carved in the rock.
3. Bottom left: a towering old hedge of woven thorny branches as thick as tree trunks, covered in wild pink roses. The gate closes a tunnel through it.
4. Bottom right: a very old wall of giant round mossy stones, half swallowed by roots and flowers, with a heavy carved stone arch around the gate.

The gate in all four: tall wooden double doors, shut, with a big heart-shaped leaf carved across both. Seen from the front, slightly from above, like the cottages in the screenshot. Old, grand and a little mysterious, but welcoming, not scary.

Rules:
- Real pixel art made of clean square blocks, all the same size. No blur, no smooth edges.
- A complete dark outline, one block thick, around each idea, tinted to match what it surrounds. Never black.
- Light from the upper left. Shadows lean berry, highlights lean warm cream.
- Plain daylight. No glow, no sparkles, no shadow on the ground.
- Flat #0000ff background, never used inside a drawing. A wide blue gap between the four, and nothing touching the picture's edge.
- No text, labels, borders, people or animals.
```

## Misty forest wall pieces (Jan 1)

Attach `misty-entrance.png`, `misty-view.png`, then `palette.png`.

```
I'm making a cozy pixel art game about small faeries who live in an enchanted valley. The first picture is the finished entrance to our misty forest. The second shows it in the game: ordinary round trees stand behind it in a row, with grass between their trunks, so the tunnel looks like it leads nowhere. The third is the game's color palette: use these colors, and don't draw the palette or its labels.

I need pieces to build the edge of the misty forest around that entrance. It should look like a different, much older and darker forest than the trees in the screenshot, so thick that the tunnel is clearly the only way in. I will repeat the pieces side by side and in rows to make a solid wall.

Draw four pieces in one picture, in a 2 by 2 arrangement, in exactly the style, colors and block size of the first picture. Don't draw the entrance again.
1. Top left: a huge gnarled ancient tree with a wide twisted trunk, deep teal leaves that come down low, and shelf mushrooms on its bark.
2. Top right: another ancient tree, clearly different: leaning, with two trunks wound together and curtains of hanging moss.
3. Bottom left: a dense thicket as tall as the trees: giant red and amber mushrooms packed between thick roots and ferns.
4. Bottom right: a low, wide front piece, about half as tall: arching roots, ferns and small mushrooms, to cover the feet of the wall.

Each of the first three fills its whole space from top to ground. Between trunks, roots and leaves show only deep plum and dark teal shadow, never an open gap, so nothing can be seen through the wall.

Rules:
- Real pixel art made of clean square blocks, all the same size. No blur, no smooth edges.
- A complete dark outline, one block thick, around each piece, tinted to match what it surrounds. Never black.
- Light from the upper left. Shadows lean berry, highlights lean warm cream.
- Plain daylight. No glow, no mist, no sparkles, no shadow on the ground.
- Flat #0000ff background, never used inside a piece. A wide blue gap between the four, and nothing touching the picture's edge.
- No text, labels, borders, paths, people or animals.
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
