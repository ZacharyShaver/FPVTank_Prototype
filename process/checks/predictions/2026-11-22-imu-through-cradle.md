# Predictions: the BNO085 IMU cradle, the print (`builds/twin/imu_through.py`, 2026-11-22)

Written before the start (2026-11-22, the second file for this part: the first held the draft's two variants, scored when Zach picked
the cradle). Zach's caliper since: the widest solder stub 2.1, so the pads keep 0.26 of clearance. Cradle only, 9 min, 3.4 g, on the new
PEI plate.

Both variants hold the board the same way: four M2 x 6 button heads through its own 2.5 corner holes into 2.1 pilots in four corner
pads, 2.5 over a 3.7 box floor, clear of its 1.25 solder stubs; the walls stand 0.25 off each edge. The holder is held to the floor by
two M3 x 8 through head pockets into nuts, at x 0 on both rows; no locating pegs (no free grid spot). Both print mouth up on their flat
bottoms, with nothing hanging.
- Box: 40.4 x 27.4 x 16.2 with its top; box and top on one plate, draft, 23 min, 9.1 g. The top on four M3 x 10 into end blocks,
  heads sunk 1.9; two 16.0 x 3.3 slots let the Dupont plugs stand up through it. No vents fit (3.4 of wall).
- Cradle: 29.9 x 27.4 x 7.8, walls to the board's top face, no top; draft, 9.5 min, 3.4 g.

| # | Observable | Expected | Confidence | Rests on |
|---|---|---|---|---|
| 1 | Board onto the pads, four M2 x 6 driven tight | each screw bites and tightens; the board sits flat, no rock on the solder stubs | 75 % | M2 tap 2.1 on the screw plate (through 6 mm); stubs 1.25 (caliper), their width a guess (0.41 clearance) |
| 2 | The board, held and shaken, upright and upside down | no click, no play felt (it moves only with the holder) | 80 % | four screws clamping; no slide fit carries the load |
| 3 | Jumpers onto both rows, straight up | all go on; no plug touches an M2 head | 75 % | heads 0.79 off the end plugs (ISO head, plug width guessed) |
| 5 | Holder on the floor, two M3 x 8 and nuts | won't budge by hand, no twist | 70 % | the pack box's screws ("wont budge"), but only two and no pegs here |
| 7 | An M2 screw out and back in three times | still tightens on the third | 60 % | PLA threads loosen with reuse (L29); nothing tested on M2 reuse |
| 8 | A drop or kick with jumpers on | the board stays put; a jumper may pop off its pin (the holder doesn't hold them) | 50 % | Dupont friction only; the box's slots stop sideways swing, not a pull |

Loads, named: screw torque on the M2 pilots (#1, #7); a drop's inertia on a ~3 g board (tiny, #2); the jumpers' wire tug, taken by the
pins and the plugs' grip, not by the holder (#8); a kick on the holder, taken by two M3 clamps with nothing pegging it (#5).

## Scored 2026-11-22: printed, not yet on the bench

Printed 17:07-17:18 on the new PEI plate, no brim trouble. Zach cleared it and moved on ("beds clear"). Score when he reports.

| # | Result |
|---|---|
| 1 | **pass**: all four M2 x 6 bit and tightened; the board sits flat, no rock on the 2.1 stubs (Zach: "yes") |
| 2 | **pass**: "pretty much perfect no way its going any where" |
| 3 | **pass**: jumpers go on every pin, clear of the screw heads (Zach: "yes") |
| 5 | **pass**: screwed to the floor piece, it doesn't budge or twist on two screws (Zach: "yes") |
| 7 | not tested: printed 17:18, Zach moved on before the bench (2026-11-22); score when he reports |
| 8 | not tested: printed 17:18, Zach moved on before the bench (2026-11-22); score when he reports |

Zach on the bench, 2026-11-22: "it seems pretty much perfect no way its going any where and a quick print too". #2 (no play) reads
as a **pass** on his word; the other rows wait on the questions asked the same evening (screws, jumpers, the floor).

Zach: "yes to all three that was your first one shot": the first part to pass its bench on its first print. #7 (M2 reuse) and #8
(a drop) not tried.
