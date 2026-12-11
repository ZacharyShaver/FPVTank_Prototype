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
