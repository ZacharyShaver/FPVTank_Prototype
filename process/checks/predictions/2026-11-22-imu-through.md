# Predictions: the BNO085 IMU holder, box or cradle (`builds/twin/imu_through.py`, 2026-11-22)

DRAFT, not scored, not yet a print: Zach picks a variant first, and two guessed numbers (a solder stub's width, a jumper plug's width
across a row) want his caliper before the print gate can pass. Not in `measures/index.csv` or `registry.csv` yet.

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
| 4 | Box variant: the top down over the plugs | passes over a full row of plugs per slot; sits flat on the box | 60 % | plug 2.54 across, a guess; slots 0.4 a side |
| 5 | Holder on the floor, two M3 x 8 and nuts | won't budge by hand, no twist | 70 % | the pack box's screws ("wont budge"), but only two and no pegs here |
| 6 | Box variant: the top's head pockets (printed face down on supports) | supports pick out; heads sit flush or under | 70 % | the ESC top's pockets (unscored there) |
| 7 | An M2 screw out and back in three times | still tightens on the third | 60 % | PLA threads loosen with reuse (L29); nothing tested on M2 reuse |
| 8 | A drop or kick with jumpers on | the board stays put; a jumper may pop off its pin (the holder doesn't hold them) | 50 % | Dupont friction only; the box's slots stop sideways swing, not a pull |

Loads, named: screw torque on the M2 pilots (#1, #7); a drop's inertia on a ~3 g board (tiny, #2); the jumpers' wire tug, taken by the
pins and the plugs' grip, not by the holder (#8); a kick on the holder, taken by two M3 clamps with nothing pegging it (#5).

## Scored

Not a score: these lines keep the draft from reading as an unanswered print to every other part's gate (rule I). When Zach picks a
variant and it goes to the printer, delete this section (or write that print's own file).

| # | Result |
|---|---|
| 1 | not printed: the cradle is queued behind the ESC boxes (one open print at a time); its print gets its own predictions file |
| 2 | not printed: the cradle is queued behind the ESC boxes (one open print at a time); its print gets its own predictions file |
| 3 | not printed: the cradle is queued behind the ESC boxes (one open print at a time); its print gets its own predictions file |
| 4 | not printed: Zach picked the cradle ("cradles fine i dont think anything is going to be stacked on that tiny thing", 2026-11-22) |
| 5 | not printed: the cradle is queued behind the ESC boxes (one open print at a time); its print gets its own predictions file |
| 6 | not printed: Zach picked the cradle ("cradles fine i dont think anything is going to be stacked on that tiny thing", 2026-11-22) |
| 7 | not printed: the cradle is queued behind the ESC boxes (one open print at a time); its print gets its own predictions file |
| 8 | not printed: the cradle is queued behind the ESC boxes (one open print at a time); its print gets its own predictions file |
