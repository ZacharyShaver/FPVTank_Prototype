# Predictions: the Pi box's hold-down top and tips, his PCA case base, and the ESP32 box with a bigger USB slot (2026-11-27)

Written before the print. The Pi box printed today fit everywhere, but the stack moved up and down under its top (L37). Zach: "Yes, fingers
+ TPU tips". His caliper: the HAT's four corner screw heads sit 10.0 under the base's rim, 4.1-4.25 across (the model had 6 to the HAT: his
25 runs to the Hailo card's top). The new top (`pi_through.py`, `pi_top_hold.stl`) has four PLA fingers, 7.0 long and 7.9 across, each
2.5-3.0 off its head toward solid top (two heads are 2 from the header slot's ends, one 1.6 from the camera slot's). A TPU tip plugs up into
each finger's 5.1 hole: the ESC clip's prong (3.0 x 4.6) and one of its blades (1.2 at 45 degrees, 1.5 of travel), leaning back over the head,
pressed 0.75 when the top is screwed down. **Supersedes** the top printed this morning; the box stays.

Plates: the top (face down, supports in its head pockets), the ESP32 box (floor down, no supports) and his `PCA9685_Simple_Case-2.stl` base, PLA (Zach: "pla is still loaded. If you
are reprinting please throw in a pca bottom part for me"); the four tips in TPU 95A on the side spool, lying on their side. The case base's
rows come from `2026-11-27-pca-case-base.md`, which was written for it alone. The ESP32 box with the 15 wide USB window and the slotted
floor joins the PLA plate (Zach: "the esp box can go on sure"); its rows (#12-17) come from `2026-11-27-esp-through-usb.md`. Its 11-22 top goes
back on.

Named load: a flip or a shake upside down. The stack (about 145 g, a guess) pushes up on the four blades, then on the tips' bodies and the
fingers. No check reads it.

| # | Observable | Expected | Confidence | Rests on |
|---|---|---|---|---|
| 1 | The top, face down | prints as this morning's; the fingers stand straight up off it, their 5.1 holes open and round at the ends | 80 % | this morning's top; the fingers are plain posts with nothing hanging (overhangs.py) |
| 2 | The tips in TPU, on their side | print whole; each blade stands free of its body | 75 % | the spring stack clips printed this way (11-11); one blade on its own is new |
| 3 | A tip's prong pushed up into a finger | goes in by hand and stays when the top is turned over | 80 % | the prong "lock into the top very well" (11-11), the same 5.1 hole |
| 4 | The top lowered onto the box, tips in | the blades meet the corner screws in the last bit; the top seats flat and screws down without force; the top doesn't bow | 70 % | his 10.0, all four; 0.75 of squeeze in 1.5 of travel; about 2 N a tip (E a guess) |
| 5 | The plugs, the camera cable and the PCIe ribbon with the top on | nothing touches a finger or a tip | 80 % | the checks: plugs 0.8 clear at the nearest tip, the camera column 2 |
| 6 | Shaken upside down, top on | no rattle up and down; the stack can't lift more than the 0.75 left before the blades fold | 65 % | the blades' stop; nothing presses the stack sideways but the rings and nubs, as before |
| 7 | Heat: 10 minutes of load with the top on (`vcgencmd get_throttled`) | not throttled | 50 % | the Active Cooler under the HAT; the slots in the base and top are the air path; not modelled |
| 8 | His PCA case base: the print | prints clean, nothing to pick out | 85 % | case base #1: overhangs.py finds none; he printed it before |
| 9 | His PCA board on its standoffs | screws in as before | 85 % | case base #2 |
| 10 | Base and board into the 11-22 PCA box | press past the ridges by hand, as the 11-10 box | 75 % | case base #3: the box's inside unchanged since 11-10 |
| 11 | Once in | it sticks, hard to get out again | 80 % | case base #4: his report, "impossible to remove"; his call, fine if it sticks |
| 12 | ESP32 box: His micro-USB cable, board seated, top on | plugs straight in without bending the board | 80 % | the 14 x 10 envelope passes; his plug about 6 x 10 (his estimate) |
| 13 | ESP32 box: A bulkier cable, if he has one | plugs in too | 65 % | most bodies 10-12 x 6.5-8.5; none of his calipered |
| 14 | ESP32 box: The board, end to end | the same snug fit as the end-stop box ("good enough") | 80 % | stops unchanged at 0.25 |
| 15 | ESP32 box: Pulling the cable out | the board stays seated: the USB-end stops hold it | 75 % | 5.75 of stop on the board edge each side of the window (the load: a cable pull) |
| 16 | ESP32 box: Floor down, no supports | prints clean, the floor slot clean-edged | 85 % | overhangs.py: none |
| 17 | ESP32 box: The box on the floor piece | the two floor screws hold it as before | 85 % | unchanged |
