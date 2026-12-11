# Predictions: the cover's last black plates (2026-12-11)

Written before the print. The shield over the Pi box (`cover_pronotum.stl`), the seam's two pieces either side of the tag
(`cover_seam.stl`) and the tail plate (`cover_tail.stl`), from `builds/twin/mule_cover.py` (12-09), on one plate, black, Orca
draft, no brim: `cover_plates_black_orca_PLA_39m.gcode`, 39 m, 21.5 g, 15 layers, 3.0 mm, no supports. The 12-06 slice of the
black plates (`cover_plates_black_orca_PLA_1h0m.gcode`) is superseded: its parts predate the 12-09 changes, and the head plate
has printed on its own since.

The loads: each M3's torque into its boss, once; a knock on the deck plates. The shield's four and the seam's two screws go
into bosses printed upright (the tag's four held "snug, no spinning", 12-11). The tail's four go into bosses printed sideways,
like the head's, which barely held (L42).

| # | Observable | Expected | Confidence | Rests on |
|---|---|---|---|---|
| 1 | The print | finishes; every piece flat, no corner lifts, the small seam piece stays down | 80 % | the 12-11 head plate and tag printed the same way; the seam piece is about 20 x 13, the smallest on the plate |
| 2 | The shield's four M3 x 8 into the deck | tap and hold snug | 85 % | the tag's upright 3.1 taps on the same shell (12-11) |
| 3 | The seam pieces, one M3 each | each holds snug and straight along the deck's middle; turned hard by hand, it can swing on its one screw | 60 % | one screw a piece and no key: the design, not a test |
| 4 | The tail plate's four M3 into the back bosses | barely hold, as the head's did; longer screws driven through the bosses' roofs hold it | 75 % | the head plate, 12-11 (L42): the same sideways 3.1 taps |
| 5 | The shield's vents line up with the shell's | each diamond over its diamond, open through both | 80 % | both cut from the same vents() in the generator; the plate's place is set by its four screws |

## Scored 2026-12-11 (partly)

| # | Result |
|---|---|
| 2 | **fail**: the shield's upright taps were "having trouble locking in". Cause (L44): about 5 mm of thread against the tested 10; the same driver held in the brain box's 10 mm plastic taps |
| 4 | **pass**: the tail plate "did not go in well, and spun in place after screwed in most of the time", as predicted; the cause is the short thread (L44), not the sideways print |
| 1 | **pass**: all flat (Zach) |
| 3 | **pass**: the seam pieces sit straight (Zach) |
| 5 | **pass**: "vents lined up literally perfect". He also found the shield's back screw holes too near its rounded corners: 0.6 mm of plastic at the thinnest (L45) |
