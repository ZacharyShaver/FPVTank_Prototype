# Predictions: the cover's rim test (2026-12-08)

Written before the print. The cover's shell (`builds/twin/mule_cover.py`) is a 12-hour print; this is its bottom 16 mm
(`builds/twin/mule_cover_rim.py`), cut from the shell itself and printed rim up as the shell prints (deck down), draft PLA, no brim, no
supports: 34 min, 30 g. The coupling slots run open down through it, so it comes off as four pieces: a front U (the 4 mm front wall), a
back U (the chin) and two side strips. His caliper puts the floor at 151 across its sides (drawn 151.4), so the walls (152 inside) have
0.5 a side, less whatever the band shrinks.

The loads, named: lowering by hand; the side screws' torque, which the nut in the lip's slot takes against the 2 mm wall; a U spread by
the floor if it's tight, which its own wall takes in bending. A pass on 3, 4 and 6 lets the shell print with its sides as drawn; a fail
on 3 or 4 widens the shell's inside first.

| # | Observable | Expected | Confidence | Rests on |
|---|---|---|---|---|
| 1 | The print, rim up, no brim | all four pieces stay down; the strips' ends don't lift | 70 % | 2 mm walls on the new plate without a brim (his rule, 11-22); the longest standing wall yet (192) |
| 2 | An M3 through each side hole, printed sideways | passes by hand; the hole's top may droop a little but nothing needs drilling | 75 % | 3.5 passes when printed vertical (screw plate 11-11); sideways untested |
| 3 | The front U lowered over the floor's front end | goes down by hand, no force; a little side-to-side play once on, under 1 mm in all | 75 % | his 151 and 0.5 a side; the band's own shrink unknown (the floor came out 0.26 % small) |
| 4 | The back U lowered over the floor's back end | goes down by hand; its chin passes the floor's end without catching | 70 % | the chin 0.5 off the end, drawn; the end's corners rounded |
| 5 | Each strip against its side, rim on the lip | the rim sits on the lip along its length; no gap over 0.5 under it | 70 % | the lip's width is his estimate (B); the strip may bow over 192 |
| 6 | Each strip's two screws into nuts in the lips | the nut drops into its slot, the screw finds it without hunting and tightens; the strip pulls flat to the lip | 75 % | the slot 5.9 (the floor's pockets "fit in well"); the hole and the nut drawn at the same height (z 4) |
| 7 | The strip at the screw, tightened snug | no crack in the 2 mm wall round the hole | 80 % | the hole keeps a full wall (checked); PLA, one tightening |

## Scored 2026-12-09 (off the bed, his report)

| # | Result |
|---|---|
| 1 | **Pass**: "they stayed down". "lots of stringing bc its been rainy" (Zach): wet filament, not the part |
| 2 | **Pass**, read from 6 and 7: the screws went through the sideways holes and tightened; no drilling reported |
| 3 | **Pass on the fit, with a finding**: it goes on with no force, "probably a mm or less gap". But "it doesnt stick on ... its very flexable and does not sit on it naturally" (Zach): the 16 mm U on its own is floppy and nothing holds it seated. In the shell the deck ties the walls and the side screws hold it, so this doesn't block the shell |
| 4 | **Pass**: "yeah" |
| 5 | **Pass**: "no gap cant fit a nail under" |
| 6 | **Pass**: "nuts go in easy nice design" |
| 7 | **Pass**: "snug no cracks" |

3, 4 and 6 pass, so the shell keeps its sides as drawn (0.5 a side over 151).
