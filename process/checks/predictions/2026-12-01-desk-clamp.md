# Predictions: the desk clamp for the one-wheel bench (2026-12-01)

Written before the print. Zach: "design a nice clamp for me that fits the front part of the bench so i can clamp it to my desk"; the
screw: "big screw actually". His desk: "A is 15mm B is zero the space under it is about half a foot tall". The clamp
(`builds/twin/desk_clamp.py`, K69) is a C, 42 wide, printed on its side: its top jaw lies on the floor's front strip between the front
brackets, 8 tall so it stays under the motors; its spine runs down the desk's front face; its lower jaw sits under the top with a slot
for a square nut. A printed thumbscrew (14 x 3, 45 degree flanks, `builds/twin/print_thread.py`) comes up from below with a 40 knob. A
loose 2.4 shim with two 5.0 pegs goes under the floor's front strip into its front holes: the floor rests on the M3 nuts under it, so the
strip would otherwise bend when clamped. The nut prints in all three clearances (0.20, 0.30, 0.40 a side; one to three notches), so the
clamp is its own thread test: no printed thread had been tried on the K2. One plate, draft PLA, no supports.

The loads, named: the squeeze, his hand on the 40 knob, about 100-200 N along the screw, bends the C at its corners (about 6 MPa at
200 N, along its layers since it prints on its side) and loads 3.3 turns of printed thread and the nut's 5 mm floor in the slot. The
bench: a motor's stall twist (0.14 N m at 2S by the seller's table, up to 1.0 by the sim) and the torque arm pulled on the luggage scale
(3-13 N) go through the floor into the shim's pegs and the clamp's grip. Reuse wears the printed thread; a nut reprints in minutes. One
clamp at the front's middle holds the bench's yaw by friction only: a sideways shove at its far end has a 250 mm lever.

| # | Observable | Expected | Confidence | Rests on |
|---|---|---|---|---|
| 1 | The screw into the one-notch nut (0.20) by hand, off the clamp | turns the whole 10 by fingers; firm, no binding past the first turn | 55 % | the first printed thread on the K2; 0.20 is the tight end of the bracket |
| 2 | The screw into the two-notch nut (0.30) | turns freely by fingers, a little wobble | 80 % | 0.30 a side over the tested 0.15 slide; 45 degree flanks print clean upright |
| 3 | The screw into the three-notch nut (0.40) | turns freely, wobbles more, still pulls tight | 80 % | the same; loose is the safe side for a clamp |
| 4 | The nut he picks, the clamp tightened hard by hand on the desk, three times | no skipped thread, no crack in nut or screw | 75 % | 3.3 turns, 45 degree flanks, PLA; the knob's 40 limits hand torque |
| 5 | The nut into its slot from the side | drops in by hand, no force; can't turn in the slot | 80 % | 0.2 a side; the tested slide is 0.15 at 21 mm |
| 6 | The shim's two pegs up into the floor's front holes | click in as the 11-08 peg test did | 85 % | tested: a 5.0 upright peg in the floor's 5.1 hole |
| 7 | The C slid on from the front, the screw backed off | goes on without lifting the bench; the top jaw passes under the motor's can and between the brackets | 85 % | the check: 3.25 to the nearest motor or bracket; 8 of room under the desk |
| 8 | Clamped, a straightedge along the floor's front edge | dips less than 0.5 between the brackets | 55 % | the shim's 2.4 is a nut's thickness, not his caliper of the gap |
| 9 | The frame after tightening hard | no crack at the C's corners; it springs back when loosened | 85 % | about 6 MPa at 200 N, along the layers |
| 10 | The motor reversed hard for a minute, a tape mark across the knob | the knob doesn't turn; the floor doesn't move at the clamp | 75 % | the squeeze and the shim's pegs |
| 11 | The stall pull at the torque arm's 75 hole (Wednesday's) | the floor doesn't shift at its front edge (a pencil line) | 85 % | 3-13 N against the pegs and the grip |
| 12 | A sideways shove by hand at the bench's far end | it swings round the clamp: one clamp doesn't hold yaw | 60 % | friction round the clamp gives under 1 N m; a shove at 250 mm gives several |

Note: sliced normal, not draft (four walls, 30 % infill, no brim), 1 h 57 m, 60 g; started 2026-12-02.

## Scored (2026-12-02)

Zach: "i used the 2 point it was very smooth and came out very nicely".

| # | Result |
|---|---|
| 2 | **Pass.** The two-notch nut (0.30 a side) "very smooth"; it's the one he uses. Wobble: he didn't mention it |
| 1 | not tested: only the 0.30 nut was tried (Zach 12-06) |
| 3 | not tested: only the 0.30 nut was tried (Zach 12-06) |
| 4 | **Pass** (12-06): "tightened hard nothings slipping"; no crack reported |
| 5 | **Pass**: "the nut dropped in by hand" |
| 6 | **Pass**: "pegs went in" (he didn't mention a click) |
| 7 | reported, unclear: "it slides like a little bit" (read as: it slid on; the bench not lifted isn't said) |
| 8 | not tested: no straightedge check (Zach 12-06: "the rest weren't tested") |
| 9 | **Pass**: "frame has not cracked" |
| 10 | not tested: no reversal run with a tape mark (Zach 12-06) |
| 11 | **Pass** (12-06, the test-day stall pulls, the old arm at 1400 and 1000 µs): "the mule stayed put" |
| 12 | not tested: no sideways shove (Zach 12-06) |

Zach 2026-12-06: "only tried the 0.30, the rest weren't tested. The clamp is working fine its tightened hard nothings slipping, the nut dropped in by hand pegs went in it slides like a little bit, frame has not cracked and the mule stayed put"
