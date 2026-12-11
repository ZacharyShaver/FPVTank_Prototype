# Predictions: the cover's tag, with the song and two stops (2026-12-11)

Written before the print. The tag (AprilTag 36h11 #0 on the back's slope, `cover_tag.stl`, `builds/twin/mule_cover.py`) prints alone,
outer face up, Orca draft, no brim: black to 3.0 mm, then white for the last three layers (3.2 to 3.6), the cells raised 0.6. Sliced 12-10
(`cover_tag_orca_PLA_33m.gcode`, 33 m, 18 layers); the file sent is its `_song` copy.

New on this print, both stops in the G-code as `PAUSE`:
- before the song's first play (layer 4, 0.8 mm up), so he can stand at the printer: the head plate's tune (12-11) went unheard from across the room;
- before the 3.2 mm layer, to swap black for white. The 12-10 slice had no stop for it: the swap was planned (12-06) but never put in.

`tools/print_song.py --every 3` plays Ode to Joy four times, on layers 4, 7, 10 and 13 (about 0.8, 1.4, 2.0 and 2.6 mm up), 12.8 s each, in the
sparse infill. Checked: total extrusion and every endpoint equal to the plain slice; a copy with one line deleted reads different (the control).

The load: none new. The tag's four M3 into the deck's vertical bosses are the deck plates' row (2026-12-10-mule-cover-head-plate.md #11).

| # | Observable | Expected | Confidence | Rests on |
|---|---|---|---|---|
| 1 | The print | finishes; flat, no corner lift | 85 % | the 12-06 black plates and the 12-11 head plate printed the same way |
| 2 | The first stop, at 0.8 mm | the printer parks and waits; after resume, no blob or gap shows on the finished tag | 80 % | the stop is in hidden infill under the top layers; the K2's own PAUSE/RESUME macros |
| 3 | The song, standing at the printer | a tune he can name by ear, four times | 50 % | the full-step model; never heard on this printer (12-11: missed) |
| 4 | The swap stop at 3.0 mm | the printer parks; he swaps to white and resumes; the white lands on the black square's top with no shift | 75 % | the K2's PAUSE; the head stays homed through a pause |
| 5 | The white, once done | white cells crisp; the first white layer may be grey-tinged where black was still in the nozzle | 60 % | how much purge the load runs (he ran two loads to clear red, 12-11) |
| 6 | The tag read by the Pi's OpenCV detector (a phone photo or the camera) | reads as 36h11 #0 | 70 % | the white layer rendered from the built solid read as #0 (12-05); 0.6 raised cells, untested in print |
| 7 | The lens in the eye, in the camera's own picture | no edge of the hole in the frame | 60 % | carried from 2026-12-10-mule-cover-head-plate.md #10; down from 65 %: by his eye (12-11) "the camera is sitting a tad low" |
| 8 | The tag's four M3 into the deck's vertical bosses | tap and hold snug | 80 % | carried from 2026-12-10-mule-cover-head-plate.md #11; down from 85 %: the sideways 3.1 taps barely held (12-11), these are vertical like the screw plate's |
| 9 | With the side screws out and the camera unplugged | the shell lifts straight off in one move | 80 % | carried from 2026-12-10-mule-cover-head-plate.md #12 |

## Scored 2026-12-11

| # | Result |
|---|---|
| 1 | **pass**: finished; sits flat on the deck, all four screws in (his photo) |
| 2 | **pass**: the first stop left no mark on the face (his photo) |
| 3 | **fail**: "you can maybe hear it. its hard to tell"; his 2.5 min recording has no steady tones in the tune's range, and the tune matches it no better than a wrong one. The song is parked (decisions, 12-11) |
| 4 | **pass**: the white lands square on the black, no shift at the swap (his photos) |
| 5 | **partly**: edges crisp, no grey first layer; but the three white layers (0.6) are "slightly see through causing a dimmed effect". His call: "another layer or two"; TAG_RAISE 0.6 -> 1.0 in mule_cover.py, not regenerated |
| 6 | **pass**: OpenCV 5.1's AprilTag 36h11 detector (on this PC; the Pi was off) reads id 0 in his full photo, all 16 white cells as drawn. Control: still 0 with 1 or 3 white cells painted dark (the code corrects them), nothing with 6. His close-up, with the tag cut by the frame, reads nothing |
| 7 | not tested: the camera's cable isn't in the Pi yet (12-11); his eye says the lens sits "a tad low". Ask again when it is |
| 8 | **pass**: "they hold snug, no spinning, fit perfect this time": 3.1 taps in bosses printed upright, the screw plate's own case, against the head plate's sideways ones that barely held (L42) |
| 9 | **pass**: "shell will lift off with the screws out yes" |
