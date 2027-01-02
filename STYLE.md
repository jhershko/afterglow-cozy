# Afterglow style guide

Picked Dec 30, 2026: the **Petalstorm** look, with talking shown in a **band across the bottom**. Music and sound are not decided yet.

Pictures to compare against are in `art/reference/`: `scene-day.png`, `scene-night.png`, `sizes.png`, `palette.png`. The plants, buildings and ground in them are placeholders. The color, light and sizes are the target.

## Feeling
An enchanted valley at peak bloom. Whimsical, lush and a little moody, most of all at night. Blossom in the trees, petals in the air, sunrays through the forest, flowers that glow after dark, fireflies.

## Drawing
- Pixel art, seen from above at an angle, like Stardew Valley but with about twice the detail.
- Light comes from the upper left.
- Outlines are one pixel wide and take a dark shade of the color they surround. Never plain black.
- Six shades per color. Shadows lean berry (`#4d1545`), highlights lean butter (`#fff5c8`).
- A little dotted shading is fine on big surfaces. Keep faces clean.
- Rounded, petal-like shapes. Buildings borrow from flowers, seed pods and acorns.

## Sizes, in game pixels
The art is drawn at these sizes no matter how far the camera is zoomed out. The camera starts at about 960 by 540 game pixels, which shows more of the valley than the reference scenes (640 by 360). The final zoom gets picked by trying it in the game.

| Thing | Size |
|---|---|
| Ground tile | 32 by 32 |
| Faerie | about 54 tall without wings, inside a 64 wide by 80 tall frame, feet 4 pixels above the bottom |
| Firefly | 6 tall, not counting its glow |
| Flower | 18 to 28 wide, 24 to 28 tall |
| Lamp post | 43 by 105, a flower that opens at dusk in 12 pictures; timing is in art/village/lamp/lamp.json |
| Lily pads | 23 by 12 and 15 by 8; water lily 25 by 20; cattails 34 by 48 |
| Great blossom tree | 503 by 437 |
| Misty forest entrance | no picture: the path walks off the top edge of the map. Misty versions of our trees (`tools/misty_trees.py`) take over from the ordinary ones, the ground darkens, and banks of fog lie between the trunks. Settings: `mistyForest` and `edges` in `map/valley.json`, `fog` in `game/things.json` |
| Firefly hollow entrance | 333 by 214, a hollow log overgrown with giant flowers; faeries walk in under its front layer |
| Royal lake entrance | 243 by 212, one giant lotus with a misty doorway and a lily pad to step onto; the petals glow at night |
| Waterfall | 244 by 208, 12 pictures that repeat |
| Valley gate | part of a cliff 344 wide and about 1,160 tall against the map's left edge, cut into 7 pictures. Doors 86 by 110, two lanterns |
| Bridge, left to right | 184 by 128, walk on 4,33 to 180,97; draw the -front picture over the faeries |
| Bridge, up and down | 104 by 176, walk on 16,24 to 88,164; draw the -front picture over the faeries |
| Tree trunk | 24 to 40 wide |
| Mossy boulder | 50 by 36 |
| Tall mossy boulder | 46 by 58 |
| Small mossy stone | 31 by 22 |
| Crystal cluster | 24 by 30 |
| Rare forest flower | 39 by 59 |
| Common forest flower | 18 by 27 |
| Fallen log | 66 by 38 |
| Young forest tree | 66 by 98 |
| Mature forest tree | 136 by 176 |
| Forked mature tree | 142 by 176 |
| Starting cottage | Blossom 149 by 170, Toadstool 161 by 159, Acorn 142 by 167; all share one door, 42 by 59 in the middle, with two small black hinges and its own carving at the top center (flower, mushroom, oak leaf) |
| Portrait | 112 by 112, head and shoulders |

Inside the valley, plants and trees are to a faerie what they are to a human. Anything outside the valley is much bigger.

## Light
The code does all lighting: day and night, glow, sunrays and shadows on the ground. So the art itself is drawn in plain daylight.

- Day light `#d6c3cc`, sun patches `#fff3c9`, sunrays `#fff0b8`
- Night light in the valley `#412959`, even across the screen, with a faint touch of moonlight `#8d4c86` in the middle. It started as the color of `art/reference/valley-night.png` and was then made darker twice. The older test pages used a darker `#542a68` with strong moonlight, which turned wide paths hot pink
- A day is 15 minutes and a night is 7, with 30 seconds of dusk and 30 seconds of dawn inside them. The last 3 minutes of the night, until dawn, are much darker: `#2c1a42`. Timing and night colors are in `game/time.json`
- Flower glow: pink `#ff5fa8`, gold `#ffd84a`, mint `#7dffb4`
- Faerie wings glow softly at night and light their owner and the ground nearby: `#ffc6ee`, reaching about 58 game pixels
- Glow strengths are in `game/glow.json`. Each thing's light takes the color of its own glowing parts. Lamps open one after another around the village green halfway through dusk, and close the same way at dawn
- Small flowers glow softly, at about half strength. Mature trees (green and pink) have small baby blue dots `#7cc4f2` floating around them. Each dot circles the tree slowly, some out past the leaves, passes behind it and comes back around, and takes 2 seconds to brighten and 2 to dim at its own moment. Young trees never glow. The great blossom tree keeps its own pink lights
- The Blossom cottage glows only from under its lowest petals, down onto the wall, never on the roof. `tools/blossom_underglow.py` makes that picture
- Fireflies wake one by one at dusk and light the ground below them. Most gather at the hollow, the meadow and the river, and some drift in and out of the hollow log. Numbers are in `game/fireflies.json`
- Lamps `#ffd76a`, fireflies `#fff27a`, drifting petals `#ffb3d0`

## Wings and idle movement
- Claude draws and animates wings with `tools/wing_flap.py`. The first faerie's are heart-shaped pink petals on top, with lower petals that narrow into a hanging tail. The second faerie's are long and swept, from peach at the shoulder to evening blue, with gold tips.
- Top and bottom wings must look like a pair. Each wing is one shape, moved by one smooth rule. The bottom follows just after the top.
- One flap takes about 1.1 seconds. Wings never reach the ground.
- Idle movement is small and slow: one gentle float, an occasional blink, no jiggle or flickering pixels.

## Screen
- Talking: a band across the bottom in `#ffd9d6` with a petal edge. The portrait rises out of it on the left, words in the middle, replies on the right. The chosen reply is `#d92f63` with `#fff6e6` text.
- Spells: petal-shaped tabs down the left edge.
- Day and time: a small leaf-shaped tag at the top left.
- Text color `#4f1236`.
- Lettering: Sansita Swashed for titles and names, Delius for everything people read.
- Avoid: Inter, Roboto, Arial, Space Grotesk, system fonts, purple gradients, cream with serif and terracotta, black with neon, grids of identical rounded cards, all-caps mini labels, emoji as art.

## Colors, dark to light
The fourth shade is the main color. New colors can be added; build their shades the same way.

| Color | 1 | 2 | 3 | Main | 5 | 6 |
|---|---|---|---|---|---|---|
| Grass | #593646 | #685e46 | #798d47 | #8abb48 | #b2cf74 | #d5e09a |
| Leaves | #4c314b | #4a5253 | #48795b | #46a064 | #85bd86 | #bcd6a4 |
| Blossom | #6f2d5a | #984974 | #c76a92 | #f78bb0 | #faafb8 | #fccfbf |
| Bark | #5b214a | #6c3050 | #7f4158 | #93525f | #b88983 | #d8baa2 |
| Dirt path | #6d3755 | #936068 | #bf907e | #ecc094 | #f2d2a6 | #f8e2b5 |
| Stone | #653059 | #835071 | #a5758c | #c79aa8 | #dab9b3 | #ebd4bc |
| Water | #4d3761 | #4d6082 | #4c90a8 | #4cc0cf | #89d2cd | #bfe2cb |
| Walls | #713f5c | #9b7178 | #cdab98 | #ffe6b8 | #ffebbd | #fff0c2 |
| Red roof | #6e2250 | #95325d | #c2456d | #f0587c | #f58d96 | #fabcad |
| Wood | #5f2144 | #743042 | #8c4241 | #a5533f | #c48a6e | #dfbb97 |
| Coral flower | #71244f | #9b375b | #cd4c69 | #ff6277 | #ff9493 | #ffc0ab |
| Yellow flower | #713941 | #9b643c | #cd9737 | #ffc931 | #ffd864 | #ffe592 |
| Pink flower | #713161 | #9b5283 | #cd78ab | #ff9fd2 | #ffbccf | #ffd6cc |
| Dark hair | #4e1844 | #501b42 | #521e41 | #54223f | #8e6a6e | #c1a997 |
| Red hair | #692541 | #8b393b | #b24f35 | #d9662f | #e69763 | #f1c291 |
| Fair hair | #713c53 | #9b6b63 | #cda277 | #ffd98a | #ffe39f | #ffebb2 |
| Teal cloth | #4a3453 | #475863 | #438377 | #3fae8a | #80c69f | #badbb2 |
| Orange cloth | #71294a | #9b424f | #cd5e56 | #ff7b5c | #ffa481 | #ffc9a1 |
| Gold cloth | #713843 | #9b6140 | #cd923d | #ffc23a | #ffd36a | #ffe395 |
| Skin light | #6e3958 | #96646f | #c59789 | #f3c9a4 | #f7d8b0 | #fbe5bb |
| Skin mid | #6c3553 | #915b64 | #bd8778 | #e8b48c | #f0caa0 | #f7deb2 |
| Skin deep | #5f2746 | #753d48 | #8f564a | #a86f4c | #c69d76 | #e0c59b |
| Wings | #713e68 | #9b7091 | #cda9c2 | #ffe3f2 | #ffe9e4 | #ffefd7 |
| Lamp light | #713c4c | #9b6a55 | #cda160 | #ffd76a | #ffe18a | #ffeaa6 |

## Ground
- Paths are soft, warm dirt with drifting pink petals and a few patches of grass. No stones on the dirt: mossy rocks sit in the grass beside it. No grass clumps around the town square
- Only the town square is stone: small fitted stones in rose, cream and lilac with moss between them, with an uneven edge
- Stepping stones join each building's door to the path: wide, flat, pale slabs with clear strips of grass between them, set a little left and right like footsteps, with tiny purple flowers around them. They only ever sit on grass, never touching the dirt
- Grass is made of little fans of blades, with clover and tiny flowers. Light and dark patches are round and gentle
- All of it is painted by code from `game-parts/ground.json` and `map/valley.json`

## Entrances are gaps in a wall of forest
An entrance never stands in the open. Dense trees close in right behind it, above it and on both sides, so it is clear where you are going. The path ends at its doorway and never shows behind it. The shapes are `forestWalls` in `map/valley.json`. There is no lake in the valley; it is only found through the lotus. Around the lotus the wall is giant water plants (`art/lake/`) instead of trees, calmer and darker than the lotus so the entrance stands out. Other special places can have their own wall plants too.

## Entrances: which way they face
Each entrance is drawn for the direction its path arrives from. The misty forest is walked up into. The hollow and the lake use the `-angled` pictures, and the gate is built in layers (tools/gemini_valley_gate.py) so its stone shows the sides you would see coming from the right. Some ways out have no entrance at all: a clear path simply walks off the edge of the map, and the surroundings say where it leads. An entrance with a picture must always look like part of something bigger (a cliff, a forest, the river), never like a door leaned on the trees. `art/valley/entrances.json` says which picture to use and where each doorway meets the ground. The older front-facing versions are kept in case a path changes. The gate, hollow, lake and misty forest pictures were drawn with Gemini on Jan 1, 2027.

## One style: the cottages (Jan 1, this comes before the calm art rules below)

`STYLE-RECIPE.md` has the measured recipe with exact colors. In short: parts 12 to 22 pixels wide, each a small finished object (dark tinted line, darker root, plain middle, a few soft streaks along the form, pale edge), light from the upper left, plum or blue-green shadows, peach and butter lights.

New big things come from Gemini with the cottage recipe: one thing per picture, a 256 grid, about 1.25 times bigger than the game needs, described with warmth and one or two charming touches, `cottage-finish.png` attached as the quality to match, then shrunk with `tools/resize_lines.py`. The leafy puff trees (`tools/puff_trees.py`) are the example. Other colors of the same thing are made by code. Put every new picture beside a cottage and a faerie on real grass before it goes in.

## Calm art: how to avoid the AI look

**Newer rule (Jan 2), which wins where the two disagree:** calm means few ideas, not flat shading. Rules 2, 3 and 4 below made Gemini's art too flat. Big things are now drawn about 1.25 times bigger than the game needs, shaded as richly as the cottages, and shrunk with `tools/resize_lines.py`. See "Back to the cottage recipe" in `art/prompts/asset-sheets.md`.

The cottages are the standard. What sets them apart from art that looks like AI, measured and read up on Jan 1:

1. **One idea each.** A flower roof. A mushroom cap. An acorn. Say it in five words. If a thing needs a list, take things off the list.
2. **Empty space.** At least half of it is plain surface. Detail goes only where the eye should land, such as the door.
3. **Draw at game size.** Gemini must draw on a grid where one square is one game pixel. Shrinking a finer picture turns its detail into speckle.
4. **Patches, not specks.** Few colors, in patches big enough to see. No stray single pixels.
5. **Clear light.** One light side, one dark side, bright highlights, warm color. Not an even gray-green haze.
6. **A clear outline** and a shape you'd recognize filled in with one color.
7. **Big things come from Gemini at 256 by 256, or from our own pieces.** The royal lake lotus (243 by 212) is the example for entrances.
8. **(Older rule, for the old trees) Trunks are a few bold patches** in five browns, never fine bark lines (`tools/simple_trunks.py`).
9. **Build big things from our own pieces** (trees, clumps, stones) before asking for a new picture. The great blossom tree is the example: one trunk and four clumps of blossoms, overlapped (`tools/great_tree.py`).

10. **The foot of a tree stays quiet.** The trunk widens and grows out of the ground, with one low root on one side at most, then uneven moss and a few grass tufts. Never a row of separate, equal roots: they look like toes (`planted` in `tools/puff_trees.py`).

`tools/art_check.py` finds speckle and mush. `tools/declutter.py` cleans leaves and plants well, but it can't rescue a crowded design: that needs a new, simpler drawing.
