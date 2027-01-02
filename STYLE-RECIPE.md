# What makes the cottages and faeries look the way they do

Brightness runs 0 to 255. "Shade" means one color in a dark-to-light set. All sizes are game pixels.

**The one idea: every part is a small, finished object.** Each petal, scale or stone gets a dark line, a shadowed root or side, one plain main shade, a few streaks or marks, and a light edge. Flat art stops at the line and one or two shades. Busy art piles on more kinds of parts.

## 1. Build in three sizes
- **Big:** one shape you can name (flower, mushroom, acorn).
- **Middle:** parts 12 to 22 wide. Petals about 20, scales 13 by 9, stones 7 to 14, planks 7 to 13, cap spots 5 to 16.
- **Small:** marks 1 to 2 wide, 3 to 12 long. Single-pixel sparkle only on eyes, hinges and the door handle.
- No empty stretch over about 15 inside a part. A large smooth surface (cap, wall) needs spots, windows or a door to break it.
- Repeat parts in overlapping rows, each row shifted half a part. Vary size and angle about 10 to 20%. Stones vary most. Mirror nothing exactly. Ends are round; only leaf tips are pointed.
- The eye goes to the door and lit windows: the finest detail and strongest contrast sit there, beside plain wall.

## 2. Lines
- Outside line: 1 pixel, unbroken on over 90% of the edge, same darkness on the lit side. Brightness 45 to 66 (walls and faerie skin about 80). Its hue follows its material: plum for pink and red, blue-green for green, red-brown for wood, violet for stone, mauve `#68424c` for walls.
- Lines between parts: 1 pixel, widening to 2 or 3 where parts meet. Slightly lighter than the outside line (petals 75, stone 74 to 85, planks about 83). Acorn scales use the outside color.
- A line is 60 to 100 darker than the surface beside it. Planks only 35 to 45.

## 3. Light and shade
- Light comes from the upper left. Just inside the line, the left edge of the Blossom cottage measures 159 and the right 105. On the acorn roof, 169 and 75.
- Shade each part, then shift whole parts 1 or 2 shades darker across the building to the right.
- **Petal or leaf, root to tip:** shadow 2 to 4 pixels; main shade by a quarter of the way down; lighter patch in the lower half; pale lip 1 pixel at the sides, 3 to 5 in the middle.
- **Scale:** light left, main middle, dark right, and a 1-pixel light edge directly above the bottom line.
- **Stone:** light crescent upper left, plain middle, dark crescent lower right. Bands curve with the outline.
- **Under a roof:** shadow on the wall 5 to 8 deep, fading in 3 to 6 steps (122, 150, 170, 190, 210, 235).
- **Near the ground:** the Toadstool wall darkens over its last 10 to 15 pixels. The Blossom wall barely does.
- No checkerboard dotting (under 1% almost everywhere). Shades meet in little fingers, 1 to 3 wide and 2 to 6 long, pointing along the form.

## 4. Texture: rich, not speckled, not flat
- Neighboring shades differ by 8 to 28. Marks are 1 or 2 shades from their base, never a new hue.
- **Every mark follows the form:** root to tip on petals, up and down on planks. Marks that point everywhere look like fur (our forest tree).
- Marks away from the local main shade cover:

| Surface | Covered by marks |
|---|---|
| Mushroom cap, smooth wall | 13 to 14% |
| Blossom wall | 28% |
| Scales, planks, acorn wall, moss | 35 to 46% |
| Stone | 44% |
| Petals, including lip and shadow | 51% |
| Too flat: lake petals, great tree blossoms | 9 to 14% |
| Too busy: hollow greenery | 69% |

- So 14% suits a spotted cap but not a petal.
- Petal: one center vein 2 wide, running 60 to 70% of the length, plus 2 to 4 shorter side veins. Scale: 1 or 2 streaks. Plank: about one streak per 2 pixels of width. Plaster: a faint chip every 15 to 20 pixels, one shade darker.

## 5. What a program can check
Run `check_style.py` at game size. "Change" is the share of touching pixels at least 8 apart. Squares are 12 by 12: "empty" has under 15% change, "packed" over 55%. "Lone" pixels differ from all four neighbors. "Direction" runs 0 (marks point everywhere) to 1.

| | Too flat (lake, great tree) | Right (cottages) | Too busy (hollow) |
|---|---|---|---|
| Change | 16 to 17% | 32 to 48% | 51% |
| Empty squares | 49 to 53% | 1 to 17% | 3% |
| Packed squares | 0% | 7 to 23% | 37% |
| Lone pixels | 1 to 2% | 5 to 11% | 14% |

Direction: cottages 0.55 to 0.67, forest tree 0.36. Warn below 0.40.

**Trust eyes here.** Flat is easy to catch. Busy is not: Blossom's roof scores close to the hollow. But the roof repeats one part; the hollow mixes flowers, vines, curls and bark. Use three or four kinds of parts at most.

Faeries score 45 to 60% change because they are small, so these limits don't apply to them.

## 6. Colors
Shadows turn toward plum (greens toward blue-green). Lights turn toward yellow (pinks toward peach). Color is strongest in the darks and middles and fades in the lights. Use 5 to 8 shades. **Bold is the main shade.**

| Material | Line | Dark to light |
|---|---|---|
| Petal | `#702042` `#862e48` | `#ae4262` `#c24d69` `#d55872` `#e96d80` **`#f7828e`** `#fc9ea1` `#feb2b4` `#ffc6c4` |
| Cap | `#702042` | `#762240` `#8f2d53` `#9b2f53` `#b93959` **`#cf4661`** `#e05b73` |
| Cap spots | `#702042` | `#6e9886` `#7abaa2` `#8dd3b3` **`#a4eac3`** `#d3f6df` |
| Acorn scale | `#43222c` | `#713a36` `#8d4c3b` **`#a86243`** `#c27d50` `#d99c68` |
| Twig, bark | `#3f2530` | `#6a3f38` `#8a5740` **`#a8734c`** `#c4935f` |
| Plaster | `#68424c` | `#c5977a` `#d4af8a` `#debb95` `#f0d8ac` **`#f9e6bc`** |
| Door wood | `#54291f` `#62352d` | `#7c4735` `#8d5136` `#9b5d3d` **`#a96b47`** `#bd805a` |
| Stone | `#423248` `#59424d` | `#765b65` `#7e656f` `#8e7274` **`#9e8c86`** `#b9a599` |
| Moss, leaves | `#26403a` `#2f4c40` | `#3c5f45` `#4f7a45` **`#6a9443`** `#8aae4c` `#a9c65c` |
| Window glass | `#54291f` | `#efb050` `#e9b66d` **`#f5cd81`** `#fadc95` `#fee8a9` |
| Red hair | `#580c2e` | `#760b37` **`#9a193d`** `#cb364e` |
| Brown hair | `#461c42` | `#5a2d30` **`#75453a`** `#ab684d` |
| Skin | `#983358` | `#e28876` **`#fdc094`** `#fddbc3` |
| Teal cloth | `#22475b` | `#2b7c79` **`#37af85`** |
| Coral skirt | `#7a2449` | `#e65463` **`#fe8477`** |
| Purple vest | `#461c42` | `#5b2755` **`#7e2e6d`** |

## 7. Cottages and faeries
**Shared:** tinted 1-pixel lines, plum shadows, peach lights, rounded petal shapes, streaks that follow the form (hair locks act like petals).

**Different:** faeries use 2 to 4 shades per material, not 5 to 8, with steps of 20 to 70. Faces and cloth are almost plain. Front views are lit evenly, not from the left. Anything under about 60 tall should follow the faeries; anything larger, the cottages.

## The five that matter most
1. Build from parts 12 to 22 wide, each a finished object.
2. Give each part the same light: dark root, plain middle, pale edge, upper left.
3. Keep small marks few, soft and along the form.
4. Use tinted 1-pixel lines, never black, never missing.
5. Shift hue: plum or blue-green shadows, peach or yellow lights.

## How the samples did
`swatches.png`: stone, leaves, planks and bark are close. The large petal is not finished: its pale lip is missing because of a mistake in `swatches.py` line 45, where a note swallowed the command that draws it. All samples score cleaner than the cottages (0 to 4% lone pixels), so they look slightly stiff.
