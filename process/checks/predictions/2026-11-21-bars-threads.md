# Predictions: bars and threads (`builds/twin/bars_threads.py`, 2026-11-21)

Written before the start. Three prints: six bars solid at 220 C (3 lying, 3 standing; 1 h 26 min, 44 g), the screw ladder at his
everyday settings (18 min, 7 g), three standing bars solid at 190 C, notched (50 min, 22 g). Each bar is clamped by its block flat on
the bench edge, bed side down, and loaded at the V groove 30 mm out until it snaps; 1 kg there is about 8 MPa at the root.
Each ladder hole takes one M3 x 10 button head in until snug and out, counted, until it spins.
The confidence column is new (reuse survey: score it later with a Brier score).

| # | Observable | Expected | Confidence | Rests on |
|---|---|---|---|---|
| 1 | Lying bars, load at break | 5-8 kg (40-65 MPa), at the root | 70 % | published PLA along the lines, 50-60 MPa |
| 2 | Standing bars, load at break | 2-5 kg (17-40 MPa), clean break on a layer line at the root | 75 % | published PLA across layers; L27's post |
| 3 | Cold standing bars (190 C) | clearly weaker than #2: under 70 % of its average | 70 % | CNC Kitchen: about half at 190 C. If not weaker, the test can't see layer adhesion |
| 4 | Lying / standing ratio | at least 1.5 | 75 % | the two ranges above |
| 5 | Upright holes, uses before it spins | 2.9 and 3.0 hard to start or crack the hole; 3.1 lasts the most; 3.3 spins within 3 | 50 % | his plate: 3.1 the only M3 tap that fit |
| 6 | Sideways holes | fit tighter than the upright hole of the same size (the roof sags) | 60 % | printed arches with no supports (Orca put none) |
| 7 | Any hole, uses before it spins | under 15 | 65 % | every source: plastic threads last "one to a few" cycles; no published count |

## Scored 2026-11-22: tabled (Zach)

Zach: "lets table these tests for now for the layer adhesion breaking. We should just start getting all the boxes printed for
the parts we have today". The six 220 C bars printed (brim and a 55 C bed, after two starts lost to a worn plate) and were never
broken; the cold bars and the ladder were not printed. The FEM keeps its flat 25 MPa guess.

| # | Result |
|---|---|
| 1-4 | not tested: tabled by Zach 2026-11-22 (the 220 C bars are printed and kept; the 190 C control never printed) |
| 5-7 | not printed: tabled by Zach 2026-11-22; heat-set inserts may replace printed threads (his test, same day) |
