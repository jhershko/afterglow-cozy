# Why the art doesn't hold together

See `sheet.png` (worst clashes) and `try.png` (a test of code fixes; top is now, bottom is the test).

**What the cottages and faeries share:** round, chunky shapes; a one-pixel dark berry or brown outline; soft steps of light; a few strokes inside each shape; calm areas beside detailed ones; warm leaf green, honey brown, cream and pink.

**Pixel size is not the problem.** Everything in the game sits on the same grid.

## 1. Root causes, worst first

1. **The greens disagree.** Cottage leaves and grass are warm green. Trees, lake plants and flower leaves are blue-green with navy shadows. Trees cover about 24% of the map (19% green, 5% pink), so a warm village sits inside a cold forest. Night makes it stronger: navy trees on brown grass.
2. **The ground competes with what stands on it.** Grass is as strongly colored as the pink petal roof, and little marks cover it evenly, so the eye never rests. The square is worse: neighboring pixels differ more there than on any cottage.
3. **The landmarks come in two opposite finishes.** Too flat: great tree, lotus, waterfall rocks, misty mushrooms. Too realistic: gate, cliff, current hollow. The cottages sit between.
4. **Some shapes and angles don't fit.** Claw-like roots, twiggy young trees and thin vines are spiky. The gate is drawn on a slant, while the cottages face us.

## 2. Every group

Clash: 0 none, 3 severe.

| Group | What clashes | Clash | Cheapest fix that works |
|---|---|---|---|
| Cottages, faeries | Nothing | 0 | Keep |
| Grass | Too strong, marks everywhere | 2 | Adjust by code: softer color, about half the small tufts |
| Town square | Too much contrast, small stones | 3 | Adjust by code: larger stones, closer shades, less moss |
| Path | Fits; a few too many petals | 1 | Adjust by code: fewer petals |
| River | Flat cobalt, camouflage-like patches | 2 | Recolor by code toward teal, soften patches |
| Mature green trees | Color only; leaf texture matches the cottages | 2 | Recolor by code |
| Mature pink trees | Slightly purple; clawed roots | 1 | Recolor slightly; round root tips by code |
| Forked trees | Speckled lollipop tops, teal vines | 2 | Recolor; rebuild tops from mature tree tufts |
| Young trees | Thin, twiggy, dotted | 2 | Rebuild from mature tree pieces, or remove (only 23) |
| Great tree | Flat bands; lumps twice ordinary size; turns muddy brown when see-through | 3 | Try softer bands and leaf strokes by code; otherwise Gemini redraws the leaves. Keep the trunk |
| Lotus | Bold outline, smooth fills, no strokes | 3 | Gemini redraw |
| Lake plants | Blue, blotchy, navy gaps | 2 | Recolor first. If still blotchy, Gemini redraw |
| Current hollow | Fussy, thin vines, realistic stump | 3 | Gemini redraw |
| New hollow | Right shapes, warmth and bark | 1 | Gemini redraws it finer |
| Gate | Realistic carving, gray-brown, slanted | 3 | Gemini redraw |
| Cliff | Weak outline, painted rock | 2 | Recolor and add outline by code; redraw only if that fails |
| Waterfall | Rocks like striped eggs; water is fine | 2 | Rebuild rocks by code, based on the Blossom cottage's stones |
| Misty forest | Flat mushrooms; cold on purpose | 1 | Redo mushroom shading by code |
| Bridges | Flat planks; the left-right one reads like a fence | 1 | Shade by code |
| Flowers | Blossoms good; leaves too teal | 1 | Recolor leaves |
| Lamp | Slightly grainy | 0 | Keep |
| Fog | Smeary overlaps | 1 | Keep for now |

**About the new hollow.** It is the closest of the three entrances to the cottages. At true size it is 114 by 86 and its doorway is about 46 by 49, too small for a 54-tall faerie. Doubling it would make its pixels twice as big as everyone else's. Ask for the same picture, larger, with pixels 4 wide instead of 8.

**Where code can't help.** Code can change color, contrast and outlines. It can't invent good petal strokes or turn the gate to face us. I tried covering the great tree with tufts from the pink tree: it became busy and lost its big round shapes (`great-cmp.png`). Softer bands are untested.

## 3. Order

1. **Ground and green trees together.** Ground shows on about 67% of the map and green trees on 19%. Yes, the ground is part of the problem. Tune them as a pair: when I matched the leaves to the cottage moss exactly, the trees vanished into the grass. Leaves need to stay darker and slightly cooler than grass, with dark edges. In the second test they sat well beside the cottage. My test grass may be a little too quiet; the owner should choose the strength.
2. **Town square.** Every game starts here.
3. **Flower leaves, lake plants, river.** The same color pass.
4. **Great tree**, including its see-through color.
5. **Lotus and hollow**, redrawn using the cottages as the reference picture.
6. **Forked and young trees, waterfall rocks.**
7. **Gate and cliff.** Most work, seen in one corner.
8. **Mushrooms, bridges.**

After step 1, rebuild the misty forest picture, since it is made from the ordinary trees. Check every step at night.

**To prevent this happening again:** add no new art until steps 1 to 3 are done. Then put each new picture beside a cottage and a faerie, on real grass, before it goes in.

## 4. Don't change

- Cottages and faeries. Don't adjust them to suit anything else.
- The faerie's teal dress. Once the trees are warmer, it will stand out.
- Leaf texture on the mature trees.
- Pink as the valley's main accent, flower blossoms, lamps.
- The great tree's trunk and heart.
- The misty forest's cold mood.
- The night glow.
