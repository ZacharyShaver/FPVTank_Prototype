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

## Bench, 2026-11-27 evening: the ESP32 box (#12-17)

His answers, before the tips print. They move into the Scored table with the top's and the case base's rows (a Scored heading now
would mark this file scored and block the tips, which print from it).

- #12 pass. "yes it does theres a good amount of space"
- #13 pass. "the cable i used is actually very bulky and fit so its good": the cable in #12 was already a bulky one
- #14 pass, better than the end-stop box. "still slight amount of slide back and forth, its better but the rubber top holds it in place
  well enough to prevent that": the TPU clip in the top takes the end-to-end hold
- #15 pass, with a shift. "moves the direction you are pulling very slightly": the board stays in, inside the stops' 0.25 a side of play
- #16 pass. "yes"
- #17 pass. "yes"

## Scored 2026-11-29

| # | Result |
|---|---|
| 1 | pass. "yes they do" |
| 2 | pass, 3 of 4. "3/4 do one is slightly to small and fall out": three tips hold; the fourth's prong is slightly small (one tiny TPU part's print noise; they printed stringy, his photo `process/measure-sheets/2026-11-29-pi-hold-tips-side.jpg`) |
| 3 | pass, 3 of 4: the same tip falls out of its finger |
| 4 | pass. "yes to both": the blades meet the screws at the end; the top seats flat and screws down without force |
| 5 | pass. "yes, also dumb question, of course if its larger than the pi hats hole": whatever clears the HAT's own notch clears the top |
| 6 | pass. "not as far as i can tell": the stack no longer moves up and down with the top on (L37 fixed) |
| 7 | pass, narrowly (2026-11-29, run from here over ssh at his ask): 10 minutes of all four cores busy, never throttled (0x0), the clock held at 3000 MHz (his overclock; stock is 2400). The chip peaked at 78.5 C, 1.5 under where it starts slowing (80), and was still creeping up; the fan reached its top, about 9200 rpm, at 4 minutes. The Hailo card was idle; the top was on (Zach). Data and chart: process/measure-sheets/2026-11-29-pi-heat.* |
| 8-11 | pass, by his word: "PCA box printed clean thats good to go" (2026-11-29) |
| 12-17 | pass: his answers in the bench notes above (2026-11-27 evening) |

Zach 2026-11-29, before the test: the fingers keep their offsets ("Keep the offsets"), after asking why they sit 2.5-3.0 off the screws.

The loose tip (#2, #3): Zach hot-glued the tips into their fingers, "they stay a lot better ... tighter parts would have caused issues getting it in if we overcorrected glues simpler". He leaves the Pi box as it is: "its working well". The 11.7 camera slot is parked. Open: will the Pi's heat soften the glue (#7, the heat test)?
