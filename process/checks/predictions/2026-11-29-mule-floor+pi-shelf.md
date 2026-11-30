# Predictions: the mule floor and the Pi shelf, one plate (2026-11-29)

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
