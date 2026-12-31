# Afterglow: handoff for Gemini (updated Dec 30, 2026)

You are helping with the art, and later the music. Claude writes the code and is the only one who edits this file. Read `STYLE.md` too; it has the colors and sizes.

## The game
A cozy pixel art game for two players, each on their own computer, sharing one world. They play faeries (singular: faerie) in an enchanted valley. Faeries visit the village, the players get to know them and build them homes, and the village grows. Faeries learn better magic as they go.

A faerie is about the size of a basketball and clearly bigger than a firefly.

## Where things stand
- Decided: the look (Petalstorm), day and night lighting, sizes, screen layout.
- Not built yet: the game itself.
- Now: **one art test**. Please don't make more art until it has worked in the game.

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

## The test: one faerie
Two pictures.

**Picture 1, the faerie without wings.** Standing, facing the viewer, arms a little away from the body, feet level, mouth closed. About 64 game pixels tall, with a head about a third of the height.

**Picture 2, one wing.** The left one as the viewer sees it, open, at the same scale. Claude mirrors it and makes it flutter.

Message to use, with the paper drawing plus `sizes.png`, `palette.png` and `scene-day.png` attached:

> Turn my drawing into a pixel art game character, keeping my design. The style, sizes and colors to match are in the other three pictures; the faeries in them are only placeholders, so don't copy them. Draw the faerie as if on a grid 64 squares wide and 80 squares tall, about 64 squares from head to feet, then enlarge it so each square is a crisp block of one flat color. Front view, standing, arms slightly away from the body, no wings. Plain even daylight from the upper left, no glow and no shadow on the ground. One-pixel outlines in a dark shade of the color they surround, not black. Flat pure blue #0000ff background with nothing else in it.

Then, in the same chat:

> Now draw just the left wing from my drawing, in the same style and at the same scale, on the same flat blue background.

## What passes the test
- It still looks like the paper drawing.
- The face reads clearly at 64 pixels tall.
- The pixels sit on one even grid.
- It fits beside the placeholder scene by day and at night.

## After the test passes
Not yet, but good to know:
- Both player faeries share one body shape and one set of poses. Hair, outfit and wings become separate layers, so a character creator can be added later.
- Then come back and side views, a short walk, a portrait, and flowers with their glowing parts as separate pictures.
- Music: three different directions get compared before one is picked.

## Please don't
- Edit the code or suggest new game features as if they were decided.
- Copy characters or art from existing games.
- Put real names or photos of real people in anything meant for this public folder.
