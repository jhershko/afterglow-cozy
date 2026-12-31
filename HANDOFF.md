# Afterglow: handoff for Gemini (updated Dec 30, 2026)

You are helping with the art, and later the music. Claude writes the code and is the only one who edits this file. Read `STYLE.md` too; it has the colors and sizes.

## The game
A cozy pixel art game for two players, each on their own computer, sharing one world. They play faeries (singular: faerie) in an enchanted valley. Faeries visit the village, the players get to know them and build them homes, and the village grows. Faeries learn better magic as they go.

A faerie is about the size of a basketball and clearly bigger than a firefly.

## Where things stand
- Decided: the look (Petalstorm), day and night lighting, sizes, screen layout.
- **The first faerie passed her test** and is finished from the front. See `faerie-1.png`.
- Not built yet: the game itself.
- Now: the second faerie, then side and back views of both.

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

## Next, in this order

**1. The second faerie, front view.** A new paper drawing, turned into pixels. Attach the drawing plus `faerie-1.png` and `palette.png`, then use:

> Turn my drawing into a pixel art game character, keeping my design. Match the style, pixel size, height and pose of the finished faerie in the other picture, but don't copy her hair, face or clothes. Draw it on a grid 64 squares wide and 80 squares tall, with the character about 54 squares from head to feet, then enlarge it so each square is a crisp block of one flat color. Front view, standing, arms slightly away from the body, no wings. Plain even daylight from the upper left, no glow and no shadow on the ground. One-pixel outlines in a dark shade of the color they surround, not black. Flat pure blue #0000ff background with nothing else in it.

**2. Side view of each faerie.** Attach that faerie's finished front picture. Claude mirrors it for the other direction.

> This is my finished game character. Draw the same character from the side, facing right, standing, with exactly the same height, proportions, colors, clothes and pixel size. No wings. Same flat blue background, nothing else in it.

**3. Back view of each faerie.** In the same chat:

> Now draw the same character from behind, standing, with the same height, colors, clothes and pixel size. No wings. Same flat blue background.

Walking frames come after these work in the game.

## What passes
- It still looks like the paper drawing, and side and back views are clearly the same character.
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
