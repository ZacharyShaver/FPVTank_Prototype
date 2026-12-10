# Predictions: the mule's thick floor (2026-12-06)

Written before the print. The 2.6 floor sags between the axles and folds slightly along a row of holes (Zach, 12-06). This floor
(`builds/twin/mule_floor_thick.py`) keeps the old one's top exactly and grows down into the belly's space to 8.6, with a hex nut pocket
under every hole (5.9 across the flats, 6 deep, the 2.6 roof over it bridged in two 0.2 steps). It supersedes the old floor and the belly.
Printed bottom down, PLA, his settings.

The loads, named: the boxes, Pi and packs (about 10 N) bending it between the axles, which the slab's depth takes; each motor's stall
(0.63 N m) and every drop going through a bracket's four M3 x 8 into nuts in pockets, which the 2.6 roof under the bracket takes in
crush and the hex walls take in torque as the screws are tightened; the shelf's four screws as before.

| # | Observable | Expected | Confidence | Rests on |
|---|---|---|---|---|
| 1 | The print, bottom down, no supports | prints flat; no corner lifts off the bed | 75 % | a 250 x 156 slab is the biggest flat print yet; the 2.6 floor printed flat (11-29) |
| 2 | The pocket roofs | each hole round and open over its pocket; no strings or droop inside a pocket that stop a nut seating | 70 % | the two-step bridge; untested on the K2 |
| 3 | An M3 nut into a pocket from below | drops in by hand or a light push; can't turn with a screw driven into it | 75 % | 5.9 over the ISO 5.5 flats; his nuts not calipered |
| 4 | A bracket's four M3 x 8 into nuts in the pockets | tighten fully; the nut seats against the roof, the screw's end inside the pocket | 85 % | 1.5 base + 2.6 roof + 2.4 nut = 6.5 of the 8 |
| 5 | The shelf's four M3 x 12 up from heads in pockets | the shelf screws down as on the old floor | 85 % | the same 2.6 under the head, the same 9.4 into the foot |
| 6 | Every box onto its holes | drops on as on the old floor | 85 % | the top's skin matches the old floor's in the check |
| 7 | The sag: a straight edge along the floor between the axles, every box on | no gap a sheet of paper (0.1) can't fill; the old plate visibly more | 70 % | the beam estimate, 0.09 against 3.4 mm, E 2500 a guess for both |
| 8 | The 15 and 30 cm gauge drops | no crack from a bracket hole or a pocket | 70 % | 8.6 of slab against 2.6; untested |
| 9 | Ground clearance under the middle | 5 to 6 mm | 85 % | the floor's bottom at the belly's; the wheels unchanged |

## First attempt, stopped by Zach (2026-12-06)

Stopped after the first layer: "the hex marks had a few that didnt come out cleanly with some parts of them leaving residue or dragged
and deformed". The nut pockets' outlines on the first layer smeared, not the slab: no lifting ("it was a massive pain to get off of
there"). He reran the printer's full calibration from its own screen, which "usually fixes things like that", and restarted it.
Row 1 is scored on the second attempt.

## Scored 2026-12-06 (the second attempt, off the bed)

| # | Result |
|---|---|
| 1 | **Pass**: "floor came out super clean, no lifting anywhere perfect print imo" (Zach) |
| 2 | **Pass**: "super clean"; the nuts seat, so no droop in the pockets stops them. The two-step bridge works on the K2 |
| 3 | **Pass on the fit**: "The hex nuts fit in well also". Whether a nut turns with a screw driven in: not tested yet, the brackets go on in tonight's rebuild |
| 4 | not tested yet: the brackets go on in tonight's rebuild |
| 5 | not tested yet: the shelf goes on in tonight's rebuild |
| 6 | not tested yet: the boxes go on in tonight's rebuild |
| 7 | not tested yet: the straight edge needs every box on, after the rebuild |
| 8 | not tested yet: the gauge drops come after the rebuild |
| 9 | not tested yet: needs the mule on its wheels, after the rebuild |

## Scored 2026-12-08 (the rebuild, his report)

| # | Result |
|---|---|
| 3 | **Fail on the hold**: "it was sligltly too large as well, causing the nut to fall out when upside down". The turn wasn't seen, but "the nuts could also strip the hex shape although it doesnt matter much for stabulity as it does for ever getting that nut out" (Zach) |
| 4 | **Held, but a fail on assembly**: the pocket was too deep. "when the screw goes on on top it pushes the nut back. that causes it not to catch and headaches with pushing it in with the back of another piece. if it were more shallow my finger could hold it in place" (Zach). His fix: "longer screws and a more shallow well" |
