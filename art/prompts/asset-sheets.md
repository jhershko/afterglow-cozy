# Gemini requests: asset sheets

**Read this first (Jan 2).** The prompts that work are from "Back to the cottage recipe" down. Everything above that is history: those prompts gave us flat art or art that looked like AI. What we still want from Gemini, the prompt rules, and how much fits in one picture are in the project notes (`claude/afterglow-notes.md`, "Gemini: what we still want" and "Gemini: prompt rules"). The misty forest no longer needs an entrance picture; the path walks off the map (`tools/misty_trees.py`).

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

## Royal lake lotus, calm version, done (Jan 1)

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

Made by `tools/gemini_lotus.py` straight from the page of four ideas (`art/source/gemini/7-royal-lake-ideas.png`). Replaced later by the calm version.

## Sheet 8: lamp post (`8-lamp.png`)

```
This sheet has the same lamp post four times on a 256 by 256 pixel grid, each about 43 pixels wide and 105 tall. It is a pink flower bud on a tall stem, and it opens at dusk to show a light bulb inside. The four pictures are steps of one animation, left to right: 1. the bud fully closed, no bulb showing. 2. the petals just starting to loosen. 3. the bud half open, with the top of the bulb showing. 4. the flower wide open, like a water lily, with the whole round bulb in the middle.
The stem, the two leaves, the green leaves under the bud and the stones at the bottom must be exactly the same in all four, pixel for pixel, at the same height. Only the petals and the bulb change. Keep the same number of petals in every step, each with its own clear outline, so each petal can be followed from step to step. The bulb is a plain warm cream yellow, switched off, with no glow and no rays.
```

## Back to the cottage recipe (Jan 1)

Why the calm prompts came out flat: they asked for "flat shades", "big plain areas" and patches of at least six squares, and were drawn exactly at game size. The cottages were made differently. They were drawn one per picture, about 1.28 times bigger than the game needs, described with warmth and little touches, and then shrunk with `tools/resize_lines.py`, which protects the outlines. That gives them their richness. Do the same for everything big: one thing per picture, 256 grid, about 1.28 times too big, `cottage-finish.png` attached as the quality to match.

### Tree, leafy puffs, done (Jan 1)

Attach `cottage-finish.png`, `tree-shape.png`, `palette.png`.

```
You're the pixel artist for a cozy game about small faeries in an enchanted valley. You already drew these three cottages and this character for it (first picture), and they are the best art in the game. Now draw a tree that stands right beside them and was clearly made by the same artist, with the same care, warmth and richness.

ATTACHED PICTURES
- cottage-finish.png: the quality to match. Look at how the petals, roof scales, wood, moss and stones are shaded: small finished shapes, soft steps of light, warm highlights, plum shadows, and little handmade touches.
- tree-shape.png: my rough sketch. Use it only for the general shape: six soft, round puffs of leaves on a sturdy trunk. It is far too plain. Don't copy its flat shading. Make it beautiful.
- palette.png: the colors to use. Don't draw the palette or its labels.

THE TREE
- A friendly old storybook tree, full and round, about as tall as the cottages.
- The leaves: soft puffs built from overlapping, rounded leaves, in the same warm greens as the moss on the cottages. Each leaf is a small finished shape, like the petals on the pink roof: darker where it tucks under, lighter along its edge. Each puff is clearly round, bright at the upper left and deep blue-green underneath. Let some leaves catch the light and let others melt together in the shade, so the eye can rest.
- The trunk: short, sturdy and smooth, with the same warm wood and gentle grain as the cottage doors, and five plump, rounded roots. A little moss at the roots. Two short branches disappear up into the leaves.
- One or two small charming touches, like the ones on the cottages: a tiny knot hole, a few pale blossoms tucked among the leaves.

RULES
1. One tree, whole and centered. No ground, grass, people, text or border.
2. Flat, solid pure blue background, #0000ff. Never use that blue in the tree.
3. Make a square picture on a grid 256 squares wide and 256 squares tall. Every square is a crisp block of one flat color, and all blocks are the same size. No blur.
4. The whole tree is about 190 squares wide and 225 squares tall.
5. Seen from the front and slightly from above, like the cottages.
6. Plain, even daylight from the upper left. No glow, light beams, or shadow on the ground.
7. Outlines are one square wide, in a dark shade of the color beside them. Never black.
8. About 5 to 7 shades per color. Shadows lean toward plum or blue-green, and highlights lean toward butter yellow.
9. No twisted, muscle-like bark, no claw-like roots, no spiky leaves, no speckled noise.
10. An original design. Don't copy art from other games.
```

### Royal lake entrance, four new ideas (the lotus is dropped)

Attach `cottage-finish.png`, `lake-spot.png`, `palette.png`. After a favorite is picked, ask for it alone, at 256, like the tree.

```
You're the pixel artist for a cozy game about small faeries in an enchanted valley. You already drew these three cottages and this character for it (first picture), and they are the best art in the game. Everything new must look like it was made by the same artist, with the same care, warmth and richness.

ATTACHED PICTURES
- cottage-finish.png: the style and quality to match.
- lake-spot.png: where this goes. The river flows in from the left and ends at the right edge. A path runs beside it. The pink flower there now will be taken away. Don't draw anything like it.
- palette.png: the colors to use. Don't draw the palette or its labels.

WHAT I NEED
The way to the Royal Lake, a hidden and magical place. Players walk along the river from the left and leave the valley here. It has to make sense at the end of a river, and feel a little royal, but humble and handmade like the cottages. Each cottage is one simple idea from nature (a flower, a mushroom, an acorn), and this should be too.

Draw four very different ideas in one picture, in a 2 by 2 arrangement:
1. Top left: a giant seashell. A big, pearly spiral shell lying on the bank, with its round opening as the doorway.
2. Top right: a willow curtain. A grand old weeping willow whose long, soft, leafy branches hang down like a curtain, parted in the middle.
3. Bottom left: a little boat landing. A short wooden dock with a small canopy and a boat made from a curled leaf, waiting to carry someone down the river.
4. Bottom right: a river gate. A low, round stone arch over the water with moss on top, and small open wooden gates below it.

RULES
1. Four separate drawings with a wide blue gap between them. Nothing touches the edge of the picture.
2. Flat, solid pure blue background, #0000ff. Never use that blue in the drawings.
3. Each one is about as big as a cottage, and its opening is a bit taller and wider than the character, so she can walk in.
4. Seen from the front and slightly from above, like the cottages. The opening faces us, turned a little to the left.
5. Crisp pixel blocks, all the same size. No blur.
6. Plain, even daylight from the upper left. No glow, sparkles, or shadow on the ground.
7. Outlines are one block wide, in a dark shade of the color beside them. Never black.
8. About 5 to 7 shades per color. Shadows lean toward plum, and highlights lean toward butter yellow.
9. No people, animals, text or borders.
10. Original designs. Don't copy art from other games.
```

### Three more puff trees

**Old: use "Four trees in one picture" at the bottom.** If you come back to this one, take its roots from there. These roots looked like toes.

Attach `puff-tree.png`, `cottage-finish.png`, `palette.png`. Save them as `11-puff-tree-2.png`, `-3` and `-4` in `art/source/gemini/` and run `tools/puff_trees.py`; it also makes the pink and the shaded ones.

```
You're the pixel artist for a cozy game about small faeries in an enchanted valley. You drew everything in these pictures. The tree in the first picture is approved and perfect, and now the forest needs three more trees from the same family.

ATTACHED PICTURES
- puff-tree.png: the approved tree. Match it exactly in style: the same rounded leaves, the same greens, the same wood, the same moss, the same light, the same outlines, the same size of squares.
- cottage-finish.png: the cottages and character they stand beside.
- palette.png: the colors to use. Don't draw the palette or its labels.

THE THREE NEW TREES, IN ORDER
Each one needs its own shape, easy to tell apart even as a plain silhouette.
1. The tall one: slimmer and a little taller than the approved tree. Five puffs stacked like a soft tower, each a different size, slightly off center. A longer, slimmer trunk with a gentle lean to the right. No knot hole.
2. The wide one: lower and broader. Seven puffs spread out like an umbrella, with the largest in the middle. A short, thick trunk that divides into three strong branches. A few small mushrooms on one root.
3. The round one: a younger tree, about three quarters as tall. Three big puffs close together in one cozy ball. A short, smooth trunk with three plump roots, and one tiny branch with a single leaf sticking out of the side.

Put the pale blossoms in different places on each tree, and leave some puffs without any.

RULES
1. One tree per picture, whole and centered. No ground, grass, people, text or border.
2. Flat, solid pure blue background, #0000ff. Never use that blue in the tree.
3. A square picture on a grid 256 squares wide and 256 squares tall, with every square a crisp block of one flat color, exactly like the approved tree. No blur.
4. Sizes in squares: the approved tree is 169 wide and 206 tall. The tall one is about 145 wide and 228 tall. The wide one is about 210 wide and 195 tall. The round one is about 130 wide and 155 tall. Keep the leaves and the outline the same size as on the approved tree. Only the tree changes size.
5. Seen from the front and slightly from above. Plain daylight from the upper left. No glow or shadow on the ground.
6. No twisted bark, no claw-like roots, no spiky leaves, no speckled noise.

HOW WE'LL WORK
Make only tree 1 now, then stop. I'll say "next" for the second and the third, or tell you what to change.
```

### Study step, added to the end of every prompt (Jan 2)

```
BEFORE YOU DRAW ANYTHING
Study cottage-finish.png closely. Then answer in a short list, and stop:
1. How are the petals, roof scales, door wood and stones each shaded, from their dark side to their light edge?
2. Where did the artist leave surfaces plain, and where did they put detail?
3. What is the one idea behind each cottage?
4. What would give away a picture as typical AI art next to these, and how will you avoid it here?
Don't make a picture yet. I'll read your answers and say "go".

WHEN YOU DRAW
- One clear idea. If something isn't in my description, leave it out. Don't fill empty areas with extra vines, ferns, flowers, ropes, grass tufts, sparkles or clutter.
- Detail belongs in one or two places. Everything else stays calm.
- Draw it like a person placing each square on purpose: every leaf, plank and scale is a whole shape with a beginning and an end. Nothing melts into the thing beside it.
- Repeated parts vary a little in size and tilt. Nothing is perfectly mirrored.
- Not a painting, not a realistic picture, not concept art. A game sprite.
```

### Royal lake: dock and leaf boat, simpler version (Jan 2)

The first version of this prompt asked for too many things (crown, ropes, stepping stones, two lanterns). Attach only `cottage-finish.png` and `palette.png`, then add the study step. `dock-idea.png` stays out: its slant, ropes and string lights would come along.

```
You're the pixel artist for a cozy game about small faeries in an enchanted valley. You already drew the three cottages and the character in the first picture, and they are the best art in the game. Now draw the way to the Royal Lake: a simple little dock, and a boat made from a leaf.

ATTACHED PICTURES
- cottage-finish.png: the quality to match. Use the same wood as the cottage doors and the same roof scales as the acorn cottage.
- palette.png: the colors to use. Don't draw the palette or its labels.

WE'LL MAKE TWO PICTURES, ONE AT A TIME

PICTURE 1: THE DOCK
The one idea: a wooden dock with a giant leaf for a roof.
- It runs straight and level from left to right, because players walk onto it from the left. Seen from the front and slightly from above, like the cottages. Not at a slant.
- A wide, clear deck of warm planks, about 34 squares deep from its front edge to its back edge. Nothing stands on it.
- Over the middle, one big, simple green leaf forms a gently curved roof. It rests on four smooth, rounded posts, two behind the deck and two in front. The space between deck and leaf is at least 75 squares tall, so a character can walk under it.
- One small lantern hangs from the front edge of the leaf, unlit, with pale butter yellow glass.
- Plump, rounded support posts under the front edge, ending cleanly at the bottom.
- About 236 squares wide and 170 tall.

PICTURE 2: THE BOAT
The one idea: a boat that is one curled green leaf.
- The leaf's middle rib is its keel, its stem curls up at the back, and its tip is the front.
- It points to the right, seen from the side and slightly from above, so you can see inside. Two plain wooden seats. Nothing else.
- About 170 squares wide and 75 tall.

RULES FOR BOTH
1. One thing per picture, whole and centered. No water, ground, grass, people, text or border. The game adds the water.
2. Flat, solid pure blue background, #0000ff, also between the posts and under the roof. Never use that blue in the drawing.
3. A square picture on a grid 256 squares wide and 256 squares tall, with every square a crisp block of one flat color and the same size. No blur.
4. Plain, even daylight from the upper left. No glow or shadow on the ground.
5. Outlines are one square wide, in a dark shade of the color beside them. Never black.
6. About 5 to 7 shades per color. Shadows lean toward plum, and highlights lean toward butter yellow.
7. Round and chunky shapes.

After you've studied and I've said "go", make only picture 1, then stop. I'll say "next" for the boat, or tell you what to change.
```

### Four trees in one picture (Jan 2, a test, use this before "Three more puff trees")

**On hold:** `tools/more_trees.py` now builds a tall, a wide and a round tree from the pieces of the first one. Send this only if those turn out not to be good enough.

Downloads come out 1024 wide, so to fit more in, these are drawn at the exact size the game uses, with squares of 3 pixels instead of 4. Attach `puff-tree-small.png` (our tree at that size and grid), `cottage-finish.png`, `palette.png`. Save the result as `13-four-trees.png` in `art/source/gemini/`. Cut it apart, clean each tree at block size 3, and don't shrink them. If the trees come out poorer than `tree-puff-1`, go back to one per picture. If it works, do the dock, boat and bridges the same way.

```
You're the pixel artist for a cozy game about small faeries in an enchanted valley. You drew everything in these pictures. The tree in the first picture is approved and perfect. Now the forest needs four more trees from the same family, all in one picture.

ATTACHED PICTURES
- puff-tree-small.png: the approved tree at the exact size the game uses. Match its style: the same rounded leaves, greens, wood, light and outlines, and the same quiet foot where the trunk meets the grass. Also match its pixels: your squares, leaves and outlines must be exactly as big as they are here. Don't copy its shape or its position.
- cottage-finish.png: the cottages and character the trees stand beside. Match their care and richness, not their size.
- palette.png: the colors to use. Don't draw the palette or its labels.

THE FOUR TREES
Arrange them 2 by 2. Each needs its own shape, easy to tell apart even as a plain silhouette. Sizes are in squares; the approved tree is 135 wide and 158 tall.
1. Top left, the tall one: about 114 wide and 178 tall. Five puffs of different sizes stacked like a soft tower, slightly off center. A longer, slimmer trunk with a gentle lean to the right. No knot hole.
2. Top right, the wide one: about 164 wide and 156 tall. Seven puffs spread out like an umbrella, the largest in the middle. A short, thick trunk that divides into three strong branches. Two small mushrooms in the grass at its foot.
3. Bottom left, the young one: about 62 wide and 90 tall. Clearly a child, not a small copy of the others: a thin, straight, smooth trunk, and two small puffs. It goes straight into the grass with no roots showing. No moss, no knot hole.
4. Bottom right, the round one: about 100 wide and 112 tall. Three big puffs close together in one cozy ball. A short, smooth trunk, and one tiny branch with a single leaf sticking out of the side.

THE FOOT OF EACH TREE (very important)
The trunk widens gently and grows out of the ground. It does not stand on top of it. Show very little root: one low, soft root on one side at most, a different side on each tree, and nothing matching on the other side. Never a row or fan of separate roots, never roots of equal size or spacing, never tips that look like toes, fingers or claws. An uneven bit of moss and two or three small tufts of grass hide the rest.

Put a few pale blossoms in different places on trees 1, 2 and 4. Leave some puffs without any.

RULES
1. A square picture on a grid 341 squares wide and 341 squares tall, so each square is 3 pixels in a 1024 picture. Every square is a crisp block of one flat color, all the same size. No blur, and no smaller squares for extra detail.
2. Flat, solid pure blue background, #0000ff, also between the branches. Never use that blue in a tree.
3. Each tree is whole, with a wide blue gap around it. Nothing touches another tree or the edge of the picture.
4. All four come from the same hand: the same leaf size, outline and light. Give the small trees as much care as the big ones. A smaller tree has fewer leaves, not smaller leaves.
5. Seen from the front and slightly from above. Plain daylight from the upper left. No glow, and no shadow on the ground.
6. Outlines are one square wide, in a dark shade of the color beside them. Never black.
7. No ground or grass except the small tufts at each foot. No people, text, labels or borders.
8. No twisted bark, claw-like roots, spiky leaves or speckled noise.

BEFORE YOU DRAW ANYTHING
Study the approved tree and the cottages closely. Then answer in a short list, and stop:
1. How are the leaves, petals, roof scales and wood each shaded, from their dark side to their light edge?
2. Where did the artist leave surfaces quiet, and where did they put detail?
3. What one idea makes each of the four new trees different?
4. What would give away a picture as typical AI art next to these, and how will you avoid it here?
Don't make a picture yet. I'll read your answers and say "go".

WHEN YOU DRAW
- If something isn't in my description, leave it out. Don't fill empty areas with extra vines, ferns, flowers or sparkles.
- Draw it like a person placing each square on purpose: every leaf is a whole shape with a beginning and an end. Nothing melts into the thing beside it.
- Repeated parts vary a little in size and tilt. Nothing is perfectly mirrored.
- Not a painting, not a realistic picture, not concept art. A game sprite.
```
