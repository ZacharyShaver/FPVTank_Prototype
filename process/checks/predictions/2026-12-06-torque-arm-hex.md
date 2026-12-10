# Predictions: the hex torque arm (2026-12-06)

Written before the print. Test 3 of the Mule Test Day: the first arm's PLA D-bore rounded out at full power (it held 158 g at the tooth at
1400 µs, 0.116 N m, and let go near 388 g, about 0.29 N m). This arm (`builds/twin/torque_arm_hex.py`, K72) fits over the wheel's brass
coupling, a hex 12 across the flats and 6 long (his caliper), held by the wheel's own screw through a 2.0 cap. Two arms on one plate:
arm A, the pocket 0.10 a side (one notch at the tip), arm B 0.15 (two notches). Draft PLA, cap face down, no supports, no brim.

The load, named: the motor's stall torque, at least 0.29 N m and maybe the sim's 1.0, goes set screw, brass hex, then the six PLA flats of
the pocket; the reaction is the scale's push on the tooth 75 out, bending the arm. The screw only holds the arm on; it carries no torque.

| # | Observable | Expected | Confidence | Rests on |
|---|---|---|---|---|
| 1 | Both arms, cap face down, no supports | print clean; the pockets' six walls straight | 90 % | overhangs.py: 0 overhang, 0 bridge |
| 2 | Arm A (0.10) onto the coupling by hand | slides over the collar and onto the hex with a little push, no wobble on the hex | 65 % | the 0.10 small square seat; a 12 hex in PLA is new; the D-bores at 0.10 and 0.15 were "a pita to get on" (11-30) |
| 3 | Arm B (0.15) onto the coupling | slides on easily, a little play | 70 % | the same |
| 4 | The wheel's screw through the cap into the coupling | tightens, the cap pulls flat onto the coupling's end | 80 % | his "about 6" of thread: about 4 left past the 2.0 cap |
| 5 | The full-power stall (1000 µs on that side, 3 s, the tooth at 75 on the kitchen scale, arm level) | the arm holds: the encoder on that shaft moves under 50 counts, the scale holds a steady number | 70 % | six flats instead of one; the set screw already drives the wheel at full power |
| 6 | That steady number | 0.4 to 0.8 kg (0.3 to 0.6 N m) | 50 % | the 1400 run's 0.116 N m at a fifth of the throttle range; a stalled brushed motor's push rises with the throttle, short of linear at the top (the pack sags) |
| 7 | The same stall three times | within 15 % of each other | 70 % | the pack steady; the motor cooled between |
| 8 | After the three stalls | no new play on the hex; the flats not rounded | 70 % | the hex spreads the load over six faces 6 long |

## Scored 2026-12-06 (test day, the arm on the front-left coupling)

| # | Result |
|---|---|
| 5 | **Pass**: the arm held at full power, six runs: its shaft moved 18, -8, -9, then 0, 1, 0 counts while the free rear-left turned 13,000+ |
| 6 | **Just over**: "first topped out at 838, second 870" (Zach), 0.62-0.64 N m, against 0.4-0.8 kg predicted. The first set "around 800" |
| 7 | **Pass** on the two read: 838 and 870 are within 4 %; the third run not read (the phone app won't send videos that long) |
| 2 | not tested: he used arm B, "didnt realize they were different" (Zach 12-06); arm A untried |

| 1 | **Pass**: "hex arm printed clean" (Zach 12-06) |
| 3 | **Pass**: "arm slid on clean" (arm B, 0.15 a side) |
| 4 | **Pass, with a note**: "screw is slightly curved going up so it wasnt exactly flat but it did push it in flat". The wheel's screw is slightly bent; the cap still pulled down flat |
| 8 | **Pass**: "no rounding as far as i can tell", after the six full-power stalls |
