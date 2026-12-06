# Predictions: the mule floor, the Pi shelf and two torque arms, one plate (2026-11-29)

Written before the print. Zach: "what can you send as a print for this week the base plate and shelf ? ... an overnight print is doable
tonighy", after "we want a model that fails quick and is easy to measure". The floor (`builds/twin/mule_floor.py`, K67) is a 2.6 plate,
250 x 139.5: the modular floor's 5.1 holes every 15 from 7.5 off the front edge; four 4.0 holes under each steel bracket from his bracket
sheet (J 34, K 27.7, L 6.3, M 3.4); 3.5 holes for the shelf's feet; no 5.1 hole under a bracket or too near an edge. The bracket coupon
folds into it: the coupon's stall, pull, drop and run are rows here, on the real floor. One plate with the shelf (its rows are 13-23 below; one file
for the plate, so each part's gate passes the other's): draft PLA, no supports, no brim, the bed at 60 and a slow first layer, 3 h 22 m, 117 g.

The loads, named: each motor's stall reaction (the table's 0.22 N m at 12 V, about 0.14 at 2S) twists its bracket on four M3 through the
plate; a drop lands through the wheels into the brackets and bends the 2.6 plate between its ends, four 140 g motors at the corners; a
side pull on a wheel levers the bracket's base off the floor at its back holes; reversals work the nuts loose (L29: nuts, not PLA threads).

| # | Observable | Expected | Confidence | Rests on |
|---|---|---|---|---|
| 1 | The plate on the new PEI, no brim, 250 long | prints flat; no corner lifts | 75 % | the 11-22 overnight plate: nothing lifted; this is the longest flat part since L24 |
| 2 | A steel bracket on its four 4.0 holes | an M3 x 8 goes through bracket and floor by hand at all four, at all four brackets | 85 % | his J, K, L, M; 0.75 of slack against his 0.4 spread |
| 3 | Each box on its spots in the fit's layout (packs one a side, ESCs down the middle) | its screws find holes; the nuts go on under the floor | 85 % | the floor's check: 34 spots, all on 5.1 holes |
| 4 | The shelf's four M3 x 12 through the 3.5 holes | pass by hand and pull the legs down tight; the heads sit flat under the floor | 85 % | the tested M3 pass, 3.5 |
| 5 | The bare plate on a flat table | rocks less than 1 mm | 70 % | prints flat (#1) |
| 6 | The mule built, on a flat table | all four wheels touch at once | 65 % | the plate flat; the four brackets the same height (one measured, A 47) |
| 7 | Each motor stalled by hand at its wheel | its bracket doesn't shift or creak on the floor | 80 % | four M3 and nuts a bracket; the stall about 0.14 N m at 2S |
| 8 | A side pull on a wheel, 2 kg on the luggage scale | the bracket stays put; no crack at the base's back holes | 70 % | the base's back holes 8.05 in from its edge; the hole walls whole |
| 9 | Dropped 15 cm onto its wheels (the gauge drop) | no crack at a bracket hole; the floor springs back flat | 75 % | the hole walls; L27 snapped a post in one drop, here the plate is the post |
| 10 | Dropped 30 cm onto its wheels | no crack | 60 % | the same; the FEM is unvalidated, so this is a guess |
| 11 | Five minutes of hard reversals, a paint mark across each bracket nut | no nut turns | 70 % | nuts under the floor, not PLA threads (L29) |
| 12 | The floor's middle with the mule standing, a straightedge across | sags less than 1 mm | 70 % | 2.6 plate, the motors at its ends, about 2.4 kg |

## The Pi shelf (`builds/twin/pi_shelf.py`, K66), on the same plate

Carried from its queued file of 2026-11-29 (commit 136a1a1), rows renumbered 13-23.

Written before the print. B's floor has no place for the Pi box, so it rides on a shelf over the rear motors (`builds/twin/pi_shelf.py`,
K66). Zach picked "Rear shelf, propped", then "Simple is good with the shelf": the deck rests on the two rear steel brackets' round tops
(his A 47), 1.5 over the gearboxes, with no lips; in front it stands on two leg boxes, one each side, four M3 x 12 up from under the floor
into tapped columns; the middle stays open. The Pi box screws onto the deck as onto the floor, its M3 x 8 into tapped holes. One part,
deck down, no supports: about 53 g, 1 h 28 m draft. Every number its fit hangs on is his caliper, a tested fit or his word (the gate's
rows in `process/checks/measures/pi_shelf.csv`).

The loads, named: the Pi box's weight and a landing's push go through the deck into the steel brackets at the back and the leg boxes in
front; an upside-down landing lands on the Pi box (the mule's top) and pulls on the four feet screws and the four deck threads; a side
kick on the Pi box has only the front legs' screws to stop it, since the deck rests on the brackets with nothing hooking them.

| # | Observable | Expected | Confidence | Rests on |
|---|---|---|---|---|
| 13 | Deck down on the bed, no supports | prints clean; the tapped holes round, the columns' tops flat | 85 % | overhangs.py: none; the boxes' own prints |
| 14 | Lowered straight down over the rear motors | the deck lands on both brackets' round tops and the legs on the floor together; it rocks under 1 mm | 60 % | his A 47 on one bracket; the floor flat; both brackets the same height (one measured) |
| 15 | The four M3 x 12 up from under the floor | each bites its column and pulls the legs down tight, by hand with a hex key | 85 % | the tested tap, 3.1 through 10 mm vertical; 9.4 of thread |
| 16 | The Pi box's four M3 x 8 into the deck | they bite and hold; the box doesn't rock | 80 % | the tested tap, here 6.2 deep (shallower than tested) |
| 17 | With the shelf on, each rear wheel turned by hand | turns free; nothing touches the gearboxes | 75 % | the deck 1.5 over them, from his A and G; the plate his "~1.5" |
| 18 | A hand pressed hard down on the Pi box (a landing's push) | nothing bends that the eye can see; nothing creaks | 75 % | steel at the back, closed leg boxes in front (after L27) |
| 19 | The mule upside down, shaken | the shelf and the Pi box stay put | 85 % | four feet screws, four deck threads; about 250 g hanging |
| 20 | The mule dropped 15 cm onto its wheels (the gauge drop) | the shelf stays seated; no crack at the legs' feet | 70 % | the load through the steel at the back; L27's post snapped at the floor in one drop |
| 21 | A sideways push on the Pi box (a kick) | the back of the deck shifts less than 1 mm on the bracket tops and comes back | 55 % | no lips (his "simple" call): only the front legs' screws hold it across |
| 22 | The rear motors' leads, forward to the ESCs | pass the open middle between the legs without pinching | 85 % | his photos: the wires leave sideways off the boards' edges |
| 23 | The ESC box under the deck's front edge | goes in and out with the shelf on | 70 % | the fit's layout: 3.3 clear under the deck; the ESC box drawn 46.3 tall |

## The torque arms (`builds/twin/torque_arm.py`, K68), on the same plate

Added at Zach's word: "please add in an additional piece. it can be literally whatever you want ... use this as a chance to test something
you want to test". My pick: how strong the motors are. The seller's table gives 0.22 N m at stall at 12 V for the 330 ratio; the sim uses
1.0 (L39). Two arms that slide onto the D-shaft (arm A, one notch at the tip: 0.10 a side; arm B, two notches: 0.15), holes at 25, 50 and
75 mm from the shaft's centre, a tooth at 75 for a kitchen scale's pan. The file was renamed from `2026-11-29-mule-floor+pi-shelf.md`
(commit 697f252) to cover the third part. Rows 28-30 wait for the scale (Wednesday); 24-27 can run as soon as it prints.

How to run them: the motor on its bracket, bolted to the new floor at the bench's edge, the arm on its shaft. Power: a charged 2S pack
straight to the motor's two power wires (the week plan's stall task: jumpers on the JST tap), its voltage read first. Stalls 3 seconds at
most, then let it cool. The load on the arm: the stall's torque on the D-flat, about 11 MPa on the PLA at the sim's 1.0 N m.

| # | Observable | Expected | Confidence | Rests on |
|---|---|---|---|---|
| 24 | Both arms, flat on the bed, no supports | print clean; the D-bores and holes round | 90 % | overhangs.py: none |
| 25 | Each arm onto a motor's shaft by hand | arm A slides on and sits with no wobble; arm B slides on with a little play | 70 % | 0.10 a side: the tested small square seat; a D on a round shaft is new |
| 26 | Free speed at 2S, the arm on, filmed in slow motion (turns in 10 s) | a 330 near 200 rpm (330 x 7.4 / 12), a 176 near 110; the reading says which the four new motors are | 75 % | the listing's no-load speeds, scaled by the voltage |
| 27 | One turn of the arm by hand, the ESP32 counting the encoder (if its counter is running; else "not tested") | 11 pulses a motor turn, times 4 edges, times the ratio: about 1,300 for a 330, about 2,500 for a 176 | 60 % | the encoder table's 11; some listings say 20 |
| 28 | The stall pull at the 50 hole (a string to a hanging scale), or the tooth at 75 on a kitchen scale | for a 330: 0.2-0.6 kg at the 50 hole (0.15-0.4 kg on the kitchen scale); the sim's motor would read about 1.3 kg (0.85): I expect the table's side | 70 % | the table's 0.22 N m at 12 V, about 0.14 at 2S |
| 29 | The same stall three times | within 15 % of each other | 70 % | the pack's voltage steady; the motor cooled between |
| 30 | After five stalls | the bore still locks on the flat, no new play | 75 % | about 11 MPa on the D-flat at the sim's torque, under half that at the table's |


## Scored 2026-12-01 (Zach on the bench, two photos)

The first start printed air (2026-11-30: the filament wasn't fed); the reprint is what's scored. His words: "no corners lifted everything
bit in well feels very sturdy arms fit but are a pita to get on". The brackets and motors aren't on the floor yet, so the rows that need them
wait for the assembly (the week plan's Saturday); each gets its result in this table when it runs.

| # | Result |
|---|---|
| 1 | **pass**: "no corners lifted" |
| 2 | not assembled: the brackets aren't on the floor yet |
| 3 | **pass**: "everything bit in well"; every box on its spots as the fit laid them out (his photos) |
| 4 | **pass**: "everything bit in well" |
| 5 | not tested: the boxes went on before the bare plate was checked; row 12's straightedge covers the plate |
| 6 | not assembled: no brackets, motors or wheels yet |
| 7 | not assembled: no brackets or motors yet |
| 8 | not assembled: no brackets or motors yet |
| 9 | not assembled: no brackets or motors yet |
| 10 | not assembled: no brackets or motors yet |
| 11 | not assembled: no brackets or motors yet |
| 12 | not assembled: the mule isn't standing on its wheels yet |
| 13 | **pass**: it went together and holds the Pi box (his photos); no complaint about the print |
| 14 | not assembled: no rear brackets, so the deck has nothing under its back yet |
| 15 | **pass**: "everything bit in well" |
| 16 | **pass**: "bit in well", "feels very sturdy" |
| 17 | not assembled: no rear motors yet |
| 18 | not assembled: the deck's back rests on the brackets, not on yet |
| 19 | not assembled: wait for the brackets, which carry the deck's back |
| 20 | not assembled: no wheels yet |
| 21 | not assembled: the deck's back rests on the brackets, not on yet |
| 22 | not assembled: no rear motors yet |
| 23 | not tested: the ESC box sits in its spot with the shelf on (his photos), but taking it in and out wasn't tried |
| 24 | **pass**: both printed and fit the shaft |
| 25 | **half**: both fit, but "are a pita to get on": tighter than the predicted slide-on by hand, at 0.10 and at 0.15 a side. A D-bore printed vertical in an 8 thick arm on his 6 mm shaft (flat 5.5) wants more than 0.15 to go on by hand. Fits table, print-on-k2 section 5 |
| 26 | **pass** (12-01 evening, a variant: the encoder's rate, not a slow-motion film): at 2000 µs, pack 8.14 V, the arm on, 5,030 counts a second, about 232 rpm (1,300 counts a turn); 235 at 1000 in reverse. A 330 at 8.14 V scales to 224; a 176 would read about 120. The prediction's 200 was scaled from 7.4 V. Earlier: the bench needed assembly first (his words), and the motor's label read "DC:12V RPM:330". `process/measure-sheets/2026-12-01-esc-ladder/run_speed_171331.*` |
| 27 | **pass** (12-01, a variant): not one turn by hand but his video of the arm under the 1575 and 1600 bursts, against the ESP32's count. The arm went from about 11:30 to rest at 12 o'clock over 2562 counts, two turns less a little: about 1,300 counts a turn (1,280-1,310). The 330's 1,320, not the 176's 2,500. `process/measure-sheets/2026-12-01-esc-ladder/` |
| 28 | **not settled** (12-06, test day, arm A on the front-right, the tooth at 75 on the kitchen scale, arm level): at 1400 µs it held 158 g (0.116 N m); at full power (1000 µs on that side) the scale peaked at 388 g and fell to 200 as **the shaft turned inside the bore** (the encoder counted 10,163 in 3 s). The stall is above 0.29 N m, inside the predicted 0.15-0.4 kg only because the arm let go there. Readings: `process/measure-sheets/2026-12-06-test-day-readings.md` |
| 29 | **fail** (12-06): all three full-power runs slipped (10,163, 11,004, 11,335 counts) |
| 30 | **fail** (12-06): the D-bore rounded out on the first full-power stall (Zach: "lol it rounded that thing out"). A PLA D on the 6 mm shaft's flat, 0.10 a side, 8 deep, passes about 0.29 N m at most. Superseded for the stall by the hex arm (`builds/twin/torque_arm_hex.py`), which grips the brass coupling |
