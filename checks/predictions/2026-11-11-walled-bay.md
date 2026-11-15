# Predictions: the walled bay (`twin/walled_bay.py`, sliced 2026-11-11, before printing)

Floor patch with four corner posts (0.4 off the PCA box) and a lid on four M3 × 12 into bare PLA. Reuses the spring
stack's printed boxes, tops and TPU clips. Tests ledger L20 (a kick slid the stack along the hoop) and registry K43.

| # | Observable | Expected | Rests on |
|---|---|---|---|
| 1 | Each piece comes down between the posts by hand, in order | yes, no force | wall gap 0.4: guess |
| 2 | The lid sits on the posts and the four screws pull it down | yes; the screws bite and hold | 2.5 pilot in PLA: untested |
| 3 | Drops, then a hard kick as before | the stack doesn't slide out; it moves at most about 0.4 mm sideways | wall gap; peg room 0.25 |
| 4 | Where the posts meet the 2.6 mm floor | no crack or visible bend after the kick | post on a thin floor: untested |
| 5 | The wires (ESC leads, PCA ends) | leave through the open sides | the ESC's real leads aren't modelled |

## Scored 2026-11-11 (Zach at the bench)

"better than last time, it lasted 5 drops and one pretty hard kick, broke some of the plastic on the coner of the plate, and the
pca9865's top slid off a bit but it was still contained in its box. The biggest issue is the screw holes ... The stack didnt
move at all, so that portion is solid."

| # | Score | What he saw |
|---|---|---|
| 1 | **hit** | "yes quite well" (Zach 2026-11-15) |
| 2 | **missed** | "the biggest issue is the screw holes", and holes "most of the time dont fit the screw type that you plan" across past prints. How the 2.5 pilots failed (tight, stripped, loose) not said; the screw plate (`twin/screw_plate.py`) measures it |
| 3 | **hit** | "the stack didnt move at all". Not predicted: the PCA top slid off a bit, still inside its box |
| 4 | **hit** | the posts and boxes were fine. Not predicted: a corner of the floor patch itself broke ("a corner for the actual floor broke the actual box was fine"); the posts stand 9 mm or more in from the patch's corners. A loose 2.6 mm patch is the rig's floor, not the robot's |
| 5 | not tested | no wires were in |
