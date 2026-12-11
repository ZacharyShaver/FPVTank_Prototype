# Predictions: the cover's head plate, with a song in its infill (2026-12-10)

Written before the print. The head plate (the beetle's face, `cover_head.stl`, `builds/twin/mule_cover.py`) prints alone, outer face
up, black, Orca draft, no brim: 22 m, 13.9 g, 15 layers, 3.0 mm. Its fit on the shell is row 7 of `2026-12-09-mule-cover.md`.

New on this print: `tools/print_song.py` re-timed its sparse infill so the X/Y motors hum Ode to Joy (layers 3, 6 and 9, about 13 s
each). Only feedrates change: the same paths and the same extrusion (checked: total E and every endpoint equal to the plain slice;
a copy with one line deleted reads different, the control). Infill runs 37 to 157 mm/s while it plays, against 233.

The load: none new. The plate's fit and screws are the cover's predictions; the song touches only hidden infill.

| # | Observable | Expected | Confidence | Rests on |
|---|---|---|---|---|
| 1 | The print | finishes; flat, no corner lift, face clean | 85 % | the 12-06 black plates printed the same way |
| 2 | Layers 3, 6, 9 (about 1, 2 and 2.5 mm up) | a tune he can name by ear, in stretches between the walls | 60 % | the model: a motor hums at its full-step rate (5 steps per mm of belt); never heard on this printer |
| 3 | Its key | the .wav's key, or an octave off | 50 % | the full-step model; if off, `--octave` moves it |
| 4 | The plate, compared to a plain one | no visible difference; infill is hidden under 3 top layers | 90 % | only infill speed changed, and slower |
| 5 | The head plate's four M3 into the front bosses (and the tail's into the back) | each taps the 3.1 hole printed sideways and holds the plate snug, no stripping on first tightening | 70 % | carried from the shell's #7 (2026-12-09-mule-cover.md): the 3.1 tap tested vertical only (screw plate 11-11); the bosses' pointed roofs |
| 6 | The camera on its four posts, M2 x 5 from behind | each screw goes through the board's corner hole and threads into its post by hand driver; the board sits flat on all four | 70 % | carried from the shell's #5: his caliper (12-09), the hole's width from "m2 fits" (+-0.1); the posts' 2.1 taps, tested vertical only |
| 7 | The shell lowered over the floor, straight down | goes on by hand; the rim sits on the lips all round; about 1 mm of play or less side to side | 80 % | carried from the shell's #2 |
| 8 | The four side screws into the lips' nuts | the nuts drop in, the screws find them and pull the shell down flat | 85 % | carried from the shell's #3 |
| 9 | Inside, once on | the shell touches no box, plug or wire; nothing has to be pushed down to get it on | 70 % | carried from the shell's #4 |
| 10 | The lens in the eye, seen from the front | centred in the hole; no edge of the hole in the picture | 65 % | carried from the shell's #6 |
| 11 | The deck plates' M3 x 8 into the vertical bosses | tap and hold snug | 85 % | carried from the shell's #8 |
| 12 | With the side screws out and the camera unplugged | the shell lifts straight off in one move | 80 % | carried from the shell's #9 |
| 13 | Any crack after one assembly | none in the walls, posts or bosses | 80 % | carried from the shell's #10 |

Rows 5 to 13 were added 2026-12-11, before this print: the shell's assembly predictions (written 12-09, before the shell printed),
carried here because the shell came off the printer and the cover is assembled with this plate.

## Scored 2026-12-11

| # | Result |
|---|---|
| 1 | **pass**: "came out clean, clean face mostly" |
| 2 | not tested: he wasn't near the printer, though he heard "some unusual sounds"; carried into 2026-12-11-mule-cover-tag.md #3, with a stop before the song |
| 3 | not tested: as #2; carried into 2026-12-11-mule-cover-tag.md #3 |
| 4 | **pass**, by his eye: "probably" no difference |
| 5 | **fail**: the 3.1 taps printed sideways "barely hold the face plate"; he used longer screws and drove them through the bosses' roofs (his photo: the tips stand out of all four teardrop tops). The 3.1 tap was tested vertical only (screw plate, 11-11): past that range it was a guess, and this is the reading |
| 6 | **pass**: the four M2 threaded in by hand; the board sits flat on its posts (his photo) |
| 7 | **pass**: "shell goes on by hand and fits" |
| 8 | **pass**: "all the side screws went in quite well", "worked perfect" |
| 9 | not tested: the floor was empty (his photo, 12-11): no boxes, Pi or wires in it yet |
| 10 | carried into 2026-12-11-mule-cover-tag.md #7: by his eye "the camera is sitting a tad low"; the picture test waits for the cable in the Pi |
| 11 | carried into 2026-12-11-mule-cover-tag.md #8 |
| 12 | carried into 2026-12-11-mule-cover-tag.md #9 |
| 13 | **pass**: no crack in the walls, posts or bosses after the longer screws went through (his photo) |
