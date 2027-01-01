# Afterglow: handoff for Gemini (updated Jan 1, 2027)

You are helping with the art, and later the music. Claude writes the code and is the only one who edits this file. Read `STYLE.md` too; it has the colors and sizes.

## The game
A cozy pixel art game for two players, each on their own computer, sharing one world. They play faeries (singular: faerie) in an enchanted valley. Faeries visit the village, the players get to know them and build them homes, and the village grows. Faeries learn better magic as they go.

A faerie is about the size of a basketball and clearly bigger than a firefly.

## Where things stand
- Decided: the look (Petalstorm), day and night lighting, sizes, screen layout.
- **Both player faeries are finished from the front, side and back.** See `faerie-1.png` and `faerie-2.png`.
- Not built yet: the game itself. Claude is working on walking around the valley next.
- **Now: materials for the misty forest.** The full request is in `art/prompts/misty-forest.md`. The first set is done: see `forest-set.png`. The extra versions are done too, so the forest is complete for now. 
- **Next: three starting cottages** (Blossom, Toadstool, Acorn), all the same size. The full request is in `art/prompts/cottages.md`.
- The misty forest gets a new, randomly made layout every day. It's one of the main places players collect materials such as flowers, stone, wood and crystals. The details are still open.

**Every finished picture is in `art/reference/asset-sheet.png`,** at the same scale, with a list of what's still needed.

## How art gets made
1. The person draws something on paper and gives you a photo of it.
2. You turn it into pixel art, keeping their design. Ask rather than invent when something is unclear.
3. They bring your picture to Claude, who shrinks it to true game pixels, matches the colors, removes the background and puts it in the game.

## Rules for every picture
- One subject per picture, whole and centered, with space around it.
- Flat, solid background in pure blue `#0000ff`. No checkerboard, ground, scenery, text or border. Don't use that blue in the subject.
- Crisp square pixels, all the same size, lined up on one grid. No blur, no soft edges, no half-size pixels.
- Plain, even daylight from the upper left. **No glow, sunbeams, colored light or shadow on the ground.** The code adds those, so the same art works by day and by night.
- Outlines are a dark shade of the color beside them, not black.
- Use the colors in `palette.png`.
- PNG, as large as you can make it.
- **No wings.** Claude draws and animates all wings.
- One picture for each request, so every pixel block stays the same size.

## Adding another view of a finished character
Attach the finished front picture and use:

> This is my finished game character. Draw the same character from the side, facing right, standing, on the same grid of 64 by 80 squares. The character must be exactly 54 squares from head to feet, the same as in the picture, with the same short body and legs. Same colors, clothes and pixel size. No wings. Same flat blue background, nothing else in it.

Last time the side and back views came out about 67 squares tall, with longer bodies and legs. Claude could fix it, but please check the height.

## What passes
- Side and back views are clearly the same character as the front.
- The face reads clearly at 54 pixels tall.
- The pixels sit on one even grid.
- It fits in the valley by day and at night.

## Later
- Both player faeries share one body shape and one set of poses. Hair and outfit become separate layers, so a character creator can be added.
- Portraits, and flowers with their glowing parts as separate pictures.
- Music: three different directions get compared before one is picked.

## Please don't
- Edit the code or suggest new game features as if they were decided.
- Copy characters or art from existing games.
- Put real names or photos of real people in anything meant for this public folder.
