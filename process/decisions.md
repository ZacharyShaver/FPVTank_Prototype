# Decisions

Why each design went the way it did. Newest first. A reversed decision stays here, marked
**superseded**.

## 2026-12-13: Turns stop on the encoders; skid slip leaves about ±8 %

After the button game's "37 point turn", on his "give it a try": Control's `bench.py turn --deg N` (`tests/hw/turn.py`,
Control `1219d15`) turns in place while it reads the four encoder counts, and stops at the target. It doesn't run on a
timer. Progress is the mean of left wheels forward and right wheels back, so it rides over one wheel slipping. Tested on
the main room's wood floor at steer 0.5, and measured against the camera.

- **Calibration: 28.3 counts per degree.** A full turn took about 10,200 counts. The circle was closed by matching the
  start photo, and the end view sat within about 0.4°. After neutral it coasts a steady 100–125 counts (about 4°), so it
  stops 4° early.
- **Small turns land.** Five 20° turns each stopped within about 30 counts. The camera read them as 18–21° (landmark
  shifts at ~31 px a degree). The game's open-loop turns swept 20–90° for one command.
- **Big turns drift.** Four 90° turns came to about 390°, though their counts summed to the same full circle that had
  closed before. Counts per degree varies about ±8 % from run to run. The counts show why: turns alternate between the
  RR+FL and RL+FR diagonal pairs doing most of the work, and which wheels grip sets how far the body turns per count.
  The encoders measure the wheels, not the body.
- **What next:** turn in steps of about 30° or less, and re-aim with the camera between them. For accurate large
  turns, a gyro (MPU6050 or BNO085) measures the body's rotation, so slip stops mattering. The 28.3 is for this floor
  only; concrete will differ.
- Image phase correlation (the scratch `shift.py`) gave wrong signs on plain walls, so the angles were read from
  landmarks by eye. That's not a check to reuse without a textured scene.

## 2026-12-13: The camera end is the front; steering had been mirrored since 12-05

Found in his button game: the robot looked for a red e-stop button he'd hidden, driving itself in short bursts from camera photos.
It found the button both times: round 1 by the white cabinet's leg, round 2 on the floor just inside the open door to the next room.

- **The front.** Every "forward" drove away from where the camera looks: the drive code took the Pi end as the front (12-06), and the
  camera looks out of the other end. He said it "was literally going backwards into a wall", and the wheels stalled there (12 counts
  on a 2 s command). On his "make the camera end the front", the front is now the camera end.
- **Steering.** After that change, steer + still turned the robot left. A turn's direction seen from above doesn't depend on which end
  is the front, so steering had been mirrored since 12-05: the 12-05 ESC labels had the sides crossed, and only straight runs were
  checked then. In Control's `movement/config.py`, seen from the camera end: **left ESC on channel 1, right on 2 (the plugs didn't
  move), left forward above neutral (`ESC_LEFT_MOTOR_REVERSED = False`), right forward below (`ESC_RIGHT_MOTOR_REVERSED = True`)**, and
  the crawl numbers stay with the ESC they were measured on. The 12-05 flags (left True, right False) are **superseded**.
- **Encoders.** `firmware/esp32_encoders/main.py` is reflashed: each wheel is named from the camera end, the columns still read RL RR FL
  FR, and every column counts up when its wheel rolls toward the camera. The 12-06 names and signs are **superseded**.
- **Checked on the floor** (encoders): throttle 0.15 for 2 s, all four +1878 to +1906, and the room got closer; steer +0.4, left wheels
  forward and right back, and the scene slid left (a right turn). Control's unit tests: the same 8 failures as before, less 4 that now
  pass, and none new.
- **Turning is uneven:** at steer 0.5 for 1 s, a turn swept anywhere from about 15° to 90°. That needs measuring before the sim match.
- Still open from the morning: reverse runs about 40 % faster than forward at the same throttle.
- **Round 3 went to him.** The button was on the floor behind the right-hand dumbbell, between the tray's back corner and the block wall.
  The robot searched the utility room for about 80 photos. It named "behind the dumbbells" once, then wrote the tray off as flush to the
  wall. In the end he carried the robot to the tray's right end, and the photo showed the button. His hints were the weights photo
  ("the warmest") and his arm's shadow on the wall, pointing down at that dumbbell. What it showed about the robot:
  - **Turns can't be aimed.** The same steer command swept anywhere from about 20° to 90°, so each aim took several corrections (his
    "37 point turn"). A turn should stop on an encoder or IMU reading, not on time.
  - **Turns stall near obstacles.** By the door and the furnace one diagonal wheel pair barely moved (e.g. -119, 1308, -1210, 246). The
    counts can flag a stall. Behind the furnace it wedged, and he pulled it out.
  - **Floor-height camera.** A 10 cm tray hid everything behind it from the front and from the left end. Low views can't see "behind"
    spots, which is one more reason for the parked pan-tilt (ceiling or mast) camera.
  - In the dark room the photos needed a fixed exposure (250 ms shutter, gain 8). Auto exposure gave black frames.

## 2026-12-13: The assembled mule drives on all four wheels; the new camera is an IMX219

Zach assembled the mule and swapped in a different camera. The Pi was run over ssh.

- **Power.** The Pi powers only through its USB-C port: the bank on a USB-A port powered nothing (those ports only give power out). The
  bank's USB-C plug stopped the cover going on; **his fix: flip the cover**, and the plug now clears it. On the bank the Pi reads
  4.92 V, and its low-voltage flag (`0x50000`) is set at boot on most starts. So today's drive runs can't show whether the motors pull
  the Pi's voltage down: that needs a boot with the flag clear (the 12-11 power question).
- **Camera.** It's a small generic board with a 15-pin connector and a pinhole lens, with an **IMX219** sensor (the Camera Module 2's),
  answering on the Pi 5's **CAM/DISP 0** socket. Auto-detect doesn't find it at boot, so on his yes `/boot/firmware/config.txt` got
  `dtoverlay=imx219,cam0` (after the last `[all]`) and `camera_auto_detect=0`. Backups: `config.txt.bak-2026-12-13-ov5647` and
  `-autodetect`. The old OV5647 overlay is commented out (**superseded**). Each sensor driver was loaded on each socket: none answered on
  the long ribbon in all four orientations, and the IMX219 answered on his shorter ribbon. The long ribbon is dead. Loose, before the cover, its photo came
  out a quarter-turn off. Mounted in the assembled cover, it sees upright and level, at floor height, with no cover edge in the frame.
- **ESC plugs.** The first runs moved nothing. The right ESC's plug was in backward again (PWM on ground, as on 12-05). Then the left
  plug was on channel 0, and after it moved the two were swapped: every wheel ran backward, because each side got the other's pulse.
  Swapped back, **the 12-05 layout stands: left ESC on channel 1, right on 2, channel 0 empty, orange on PWM.** No code changed.
  (The plugs stand; which side is "left" changed that evening: see the entry above.)
- **The run** (`bench.py drive`, 2 s, encoders logged; `~/bench-scratch/enc_straight_1213d_*.txt` on the Pi): at throttle 0.1, all four
  wheels roll toward the Pi end, 1257-1452 counts; at -0.1, all four away, 1872-2065. The sides are within 10 % forward and 3 % in
  reverse. **Reverse runs about 40 % faster than forward** at the same throttle, on every wheel: the ESCs' asymmetry, to even out in the
  drive settings before the sim-match runs.
- The desk mic didn't pick up the ESCs' no-signal beeps, so his ear judged the neutral-hold test.

## 2026-12-11: For today's tests the pack rides on the ESCs; the power question is tomorrow's

With the 12-10 weights, the two packs differ by 125 g (drive 254, Pi bank 129). Offered: keep two packs and balance them with the ESCs and
the PCA, or run the Pi from the drive pack through the Mini560 Pro (he has the right-voltage one now; it needs the 11-10 tests: 5.0-5.25 V
with no load, then the Pi's undervoltage flag over ssh while the motors drive hard from a part-drained pack). He picked "A", then made it
narrower: "not for the whole time but for these tests". The weight shouldn't affect today's tests, so **the pack sits on top of the ESCs as
it did last time**, no boxes rearranged. **Tomorrow:** test the regulator's voltage and decide one pack or two ("its either figure that out
or have the other pack in there"). The 11-08 entry (one pack for the motors, one for the Pi) stands until then.

## 2026-12-11: The printed song is parked

`tools/print_song.py` re-timed the hidden infill so the X/Y motors would hum Ode to Joy: on the head plate (12-10) and the tag
(12-11, with a `PAUSE` before the first play so he could stand at the printer). He couldn't name it: "you can maybe hear it. its
hard to tell". His 2.5 min phone recording of the tag shows no steady tones in the tune's range, and the predicted tune matches it
no better than a wrong version of it (the control). A guess, unconfirmed: the K2's X/Y motors are closed-loop and run too smooth
to sing. His call: "cool little experiment but yeah we can mess with it later". The tool stays, its stop on by default.

## 2026-12-10: First weights of the mule's parts

His scale, 2026-12-10 (`process/measure-sheets/2026-12-10-mule-weights.csv`): Pi 98 (model 145, a guess), Pi shelf with the Pi 89
(less than the Pi alone; what was on the scale is open), motor with head on 162 (table 140), wheel 34 (the sim's 76.5), PCA9685 11
(guess 20), battery 259 (listings 250), steel motor bracket 31 (33 at first; the model's 85 came from the listing drawing's volume, a 3.2 plate; his are about 1.5), ESC 48 each (guess 55; soldered into the wire bundle, so some lead rides along), ESP32 10 (guess 10). The whole mule was already weighed on 12-06 (`2026-12-06-test-day-readings.md`): 2,100 g with the drive pack, 1,993 without it (so that pack about 107 g by difference, against the 259 battery here, which would be the drive pack; the Pi bank is 129). **His word: "those two readings were off they both are around 255ish ones 256 ones 252"**: the two 2S packs weigh 256 and 252, and the 12-06 pair (1,993 / 2,100) is off, so the whole mule wants a fresh weigh, with the cover on.

**In the model the same day** (his ask: "update the model with the new weights"): `brain_planner.units` (Pi 98, ESC 48, PCA 11, ESP32 10,
each pack box 191.5, the mean of the drive pack 254 and the Pi bank 129, since which box holds which is open) and `mule_fit` (motor 162,
bracket 31, the thick floor 122 from Orca, the wheel 34 with its inertia scaled from the Trainer wheel's); the old numbers are kept as
superseded comments. `mule_fit.py` re-run: B is **1,978 g** without the cover (was 2,639), its balance point 4.6 mm toward the Pi end
(was 2.2), 41.8 up (was 45.2). The test day's 54.5 % on the Pi end (about 9 mm) reads closer than before, but that day's scale is in
doubt. The cover adds 470 g as solid PLA (about 400 printed): about 2.4 kg in all, more with wires, screws and couplings, none of
them in the model. **Prediction for the first weigh with the cover on: 2.4-2.6 kg.** Still on the thin floor's geometry (2.6 thick;
the thick floor is 8.6), so the height is a few mm low. The re-run also moved the IMU cradle on paper (onto the rear ESC box, from
the old saved file's corner spot); the old masses give the same layout, so the code had changed since the file was last written, not
the weights. The IMU is 3 g.; it was asked again on 12-10 by mistake. The model still reads 2,639 g and is not updated yet.

## 2026-12-09: A Yahboom 4-channel encoder board for the next iteration, not the first mule

His call: "ill get the yahboom one" ([RobotShop RM-YAHB-0C7](https://www.robotshop.com/products/yahboom-4-channel-encoder-motor-drive-module-modulecopper-pillardata-linepower-line), $20.50).
The 12-01 hope, "a better thing to replace ESC's in the future", is now this board. Four channels, one a motor. Each motor's 6-pin cable
plugs in whole. An onboard STM32F103 reads the encoders. It talks to the Pi over serial or I2C. Weighed the same day: the XiaoR TB6612
quad (1 A continuous a channel, under the about 1.3 A stall on 2S), two Cytron MDD3As (3 A, but split cables and two boards), and two
Pololu Motoron M2T256s (1.8 A, I2C, split cables). Picked for the fewest wires: it retires both ESCs, the PCA's drive channels and the
ESP32's encoder counting.
- **Open until it arrives:** the current per channel (not listed), whether the plug's pin order matches his motors' cable, its size and
  holes (caliper before a box), and the supply (Yahboom suggests 12.6 V for 520 motors; the mule runs 2S).
- **Not for the first mule** (Zach, same day: "this will not be used in the initial mule this and a future battery will be for the next
  iteration"). The first mule keeps its two ESCs, the PCA channels 1 and 2, and the ESP32 counting the encoders. The board and a new
  battery (not yet chosen) are for the next robot.

## 2026-12-09: The camera posts move to his board's corner holes

His camera on the caliper (photo `process/measure-sheets/2026-12-09-camera-board-caliper.jpg`) has three holes a side, not the listing's two: four corners 21.2 across, 8.55 and 22.45 from the cable edge, and a middle pair by the lens. The drawn posts (the Pi camera v2's 21 x 12.5, the lens in line with the far pair) sat about 6 off both corner pairs: the screws would have missed, on a 12-hour shell. `mule_body.py` now carries his numbers (board 25.2 x 23.75, lens 15 from the cable edge, 6.4 square, tip 4.0 off the board); the listing's pattern stays as `cam_holes_listing`, the control for a new check that each M2 passes its board hole into its post. The lens centred across is still a pick. The second time a camera's posts came off a listing (the head's cost a reprint).

## 2026-12-09: The beetle stays the cover

His pick of the four looks: "The beetle". The floor droid, dome turret and rover (12-08, `builds/twin/mule_looks.py`) are set aside, not built. The beetle shell (`builds/twin/mule_cover.py`) goes to the print gate next; it still waits on the floor's length, photos of the wires, and the camera calipered (sheet `process/measure-sheets/2026-12-09-beetle-shell.html`).

## 2026-12-09: The rim test passes; the shell keeps its sides

All seven predictions pass (`process/checks/predictions/2026-12-08-mule-cover-rim.md`): both Us go over his 151 floor by hand with about
1 mm of play or less, the strips sit on the lips with no gap, the nuts drop in ("nice design") and the screws snug up with no cracks.
So the shell keeps 0.5 a side. One finding: the front U alone is floppy and doesn't stay seated by itself; the shell's deck and side
screws are what hold it, so it doesn't block the shell. Stringing came from wet filament (rainy days), not the part.

## 2026-12-08: Three new looks for the cover, to pick from

His ask: "make a cool designs for the mule. search photos online of robot designs and star wars robots ... keep it relatively simple".
Three concepts on the beetle's bottom, so the rim test and the step and wheel clearances carry over (`builds/twin/mule_looks.py`, page
"Mule Looks"): a **floor droid** (black, a cab over the Pi, the back deck down to 104, grey panels, a red light bar; camera unmoved), a
**dome turret** (white, deck 106, a round-topped turret over the Pi, the camera up to 120 in one red-ringed eye), a **rover** (grey, flat
deck, a black solar-cell grid, a red side stripe, the camera on a mast at about 177). Each borrows a style, not a character. All clear
every box by 5, the Pi box by 5 or more, his tallest thing, and the wheels' faces; the turret's corners first came 3.6 off the Pi box
(radius 20 to 12). No bosses, vents or camera posts drawn yet. Nothing changes until he picks; the beetle stays the cover meanwhile.

## 2026-12-08: Nut pockets: shallow wells and longer screws

The thick floor's rebuild: its nut pockets (5.9 across the flats, 6 deep) let a screw from above push the nut back out of reach, so it
didn't catch, and the nuts fell out upside down. **His rule: "a better solution would have been to call for longer screws and a more
shallow well"**, so a finger holds the nut while the screw starts; the width tighter than 5.9, tried on a test piece first. The floor
holds and isn't reprinted. The cover's lips already hold their nuts: the slot opens up and the screw comes in sideways, 0.2 of play.
Lesson: `process/lessons/2026-12-08-a-deep-nut-pocket-pushes-the-nut-away.md`. Also: no brims on the new plate, "the plate us sticking
very well" (the 11-22 rule, which his words had called skirts).

## 2026-12-08: The cover's rim test

His call: "i guess we can do the rim test". The shell's bottom 16 mm (`builds/twin/mule_cover_rim.py`), cut from the shell and printed
rim up as the shell prints, comes off as four pieces (the coupling slots run open down through it): the U's test the walls' 0.5 a side
over his 151 and the back's chin, the strips the side screws into the lips' nuts. Draft, no brim, no supports: 34 min, 30 g. Gate passes;
predictions `process/checks/predictions/2026-12-08-mule-cover-rim.md`. The 100 mm wheel's nine predictions scored "not printed" (no
wheel in the K2's history); it waits on where the coupling ends.

## 2026-12-08: The cover on the print gate; the deck stays at 127

The cover had no manifest (only the belly's, superseded 12-06), so the gate wasn't checking it: now
`process/checks/measures/mule_cover.csv`. He gave the tallest thing on the mule as "about 5-10mm above the top of the duponts going off
the top of the pi"; the deck's underside is 10.7 over them in the middle, the shield's four screw bosses 6.7. Offered: raise the deck
about 8, or measure. **His call: the deck stays**: "visually looking through the see through thing on the model i can see there is
enough space" (his waiver on that row). The shell's first fit on the mule checks it. Still holding the cover: the floor's printed width,
photos of the mule, the camera's caliper and its cable (the shell can't lift off with it plugged in), the sideways taps and the 0.3 a
side slip (the rim test first), the 100 mm wheel's unscored predictions, and the cover's own predictions.

## 2026-12-06: The 100 mm wheel drawn on the hex arm's drive

He asked for "pla attachment for the wheels ... you should have the numbers for the hex insert off the arms", to queue parts for next week.
`builds/twin/mule_wheel_100.py`: a PLA hub carrying arm B's tested joint (pocket 0.15 a side, 2.0 cap, the kit screw), a disc and rim 27
wide at the kit wheel's inner face, and a TPU tyre (100 across, bore 91 on a 92 seat, two 1.5 lips, eight ribs). 80 g a wheel against the
kit's 76.5; 56 min of PLA and 4 h 36 m of TPU each. The first draft's inner lip was a solid cone and closed the cup; the overhang reader
caught it, and a check with that draft as its control now reads the cup open. One wheel first: the tyre's hold is untested. The gate
blocks on where the coupling's end sits (sheet A): up to 3 nearer the bracket still clears the cover. Page: Mule 100 mm Wheel.

## 2026-12-06: No charge ports on the mule's cover

Asked which plugs and whether he charges in place. **His call: the cover comes off to charge for now**: "its just the mule so it shouldnt
be to intricate yet its purpose is to solve the numbers we need for the sim really", "and look cool". Nothing drawn; revisit on the real robot.

## 2026-12-06: The cover's nose curved round the 100 mm wheels

He circled the front's lower corner (the straight wall's step at the rim): "make that a curve", then "curve should be behind the wheels so
they can properly touch a lip". On the kit wheels the middle can't be both closed and behind the wheel (the Pi box stands past the floor and
the shell lifts straight off). **His call: shape it for "The 100 mm wheels".** The nose's lower front is now an arc round the front axle,
6 inside the 100 mm tyre (`_nose`, `NOSE_GAP`), from the chamfer down to the rim; the straight wall (`FRONT_Z`) **superseded**. A lip up
to 50 meets the 100 mm wheels first both ways; on the kit wheels a lip over 7 meets the front first, as before. The page shows the 100 mm
wheels, with a button for the kit ones. The shell slices 11 h 47 m, 356 g.

## 2026-12-06: The cover's ends closed by shape

He still saw in under the head and tail (the ends were cut open below z 12, `END_OPEN`, now **superseded**). **His call: "you should be
able to achieve that with a better shape not a cut".** The back curves under along a kit wheel's path, 1.5 inside it, to the floor's end
(`_chin`, `back_trim`): backing up, the wheel meets a 34 mm step first. The front can't tuck in: the Pi box (259.6) and shelf (260.6) stand
past the floor's end and the shell lifts straight off, so the front wall comes straight down to the floor's top. On the 100 mm wheels a
30 mm step meets the wheels first both ways. On the kit wheels, forward, a step over 7 mm meets the shell's low side corners first, as it
did before. The step check now follows the edge round the wheel as it climbs: the old one read only the first touch and called the open
shell good for 21 mm, while riding round the wheel the open shell's corners were hit near 7 mm too (an escape of the check, not a print).
The shell slices 11 h 41 m, 353 g.

## 2026-12-06: The cover's wheel arches closed

He saw into the mule through the arches beside the wheels. They were the beetle's wells (6 round each tyre, 80 across), carried over after
the sides moved inside the wheels, where only the brass couplings (16 across) pass the wall. **His call: "close those up".** Each is now a
slot 18 across round its coupling, open down so the shell still lowers on (`SLOT_R`; `WELL_R` as a cut **superseded**). The shell slices
11 h 34 m, 343 g (was 11 h 11 m, 311). He also raised charge ports on the back: open, waiting on which plugs.

## 2026-12-06: The cover sliced, on the thick floor

He asked for the cover's print time before the next run. Three jobs, Orca draft, no brim: the shell (red) 11 h 11 m, 311 g, deck down;
the black plates (head, tail, shield, two seam pieces) on one plate 1 h 0 m, 35 g; the tag 34 m, 21 g, with a pause at 3.0 mm to swap to
white. 12 h 45 m and 367 g in all. The page's "no supports predicted" was wrong: deck down, the back's slope is 6 degrees off flat
(a 146 x 134 overhang by `overhangs.py`), so the shell slices with tree supports from the bed only, on its outside face. The cover page
now stands on the thick floor (the belly **superseded**). Not printed; `mule_cover.py cover` writes the print-oriented STLs.

## 2026-12-06: The quarter box comes out

He asked what the middle box was: the quarter box (`coin_box.py`), ballast placed 11-29 on the fit's word that B was tail-heavy. The
test day's scale read 54.5 % on the Pi end, the balance about 9 mm that way, so the quarters were pulling the wrong way. **His call:
"Yes, drop it".** `mule_fit.BALLAST` is now empty (the 11-29 setting marked **superseded**) and the box is out of the saved layout, every
other box where it was. The sim's mule spec still carries the 11-29 mass (2,639 g with the quarters); the test day's route replaces it
with his 2,100 g.

## 2026-12-06: A thick floor replaces the floor and the belly

Zach: "the plate sags, it bends inwards a bit and kinda folds slightly we need a better bottom for this thing". A beam estimate agrees: the
2.6 plate spans the 210 between the axles with about 10 N on it and reads 3.4-3.6 mm in the middle at E 2500, and each row of 5.1 holes
is a hinge. Offered a thick floor or ribs under the old one, **his call: "Thick floor"**.

- `builds/twin/mule_floor_thick.py`: the old floor's top kept exactly (every hole, z 2.6; the check compares the skins), grown down to
  the belly's bottom (z -6), 8.6 thick; sag 0.09 mm at the weakest row by the same estimate (40x the stiffness). The belly's outline,
  ledge and lips are built in, so the cover's shell seats and screws on as it did. Ground clearance stays 5.15.
- **No heat-set inserts** (I first said inserts; his insert plate failed them 11-22, "nut was better"): a 5.9 hex pocket, 6 deep, under
  every hole, the 2.6 over it, so every screw on the mule keeps its length: the brackets' M3 x 8 into nuts in the pockets (up to an M3 x
  10 ends inside), the shelf's M3 x 12 up from heads in them. The roofs bridge in two 0.2 steps (a slot, then a square).
- Checks pass with controls; mesh clean (299 cm3); draft slice 4 h 29 m, 127 g, but the slicer put tree supports in the pockets for the
  0.4-1.0 ledges of the bridging steps (overhangs.py flags 620 patches, the largest 5.8 mm2). **His call: "Supports off"**: 3 h 58 m,
  123 g in draft. The gate still holds it on one nut's caliper and the hex arm's four unscored predictions.
- **Superseded:** the 2.6 floor (`mule_floor.py`, 11-29) and the belly (`mule_cover.belly`, 12-05). Predictions:
  `process/checks/predictions/2026-12-06-mule-floor-thick.md`.

## 2026-12-06: Bigger wheels, not lower axles, buy back the belly's clearance

The cover's belly took the ground clearance from 11.15 to 5.15. Zach asked whether to leave the cover and print bigger wheels after the
tests, or keep the wheels and lower them. Compared on the "Mule Wheels" page (`builds/twin/mule_wheels.py`), with the test day's numbers
(2,100 g, 0.63 N m a motor at stall, 218 rpm free):

- **Lowering tops out near 7 mm** (clearance about 12): the shaft already sits in the steel bracket's lower hole, so it takes printed
  brackets carrying the full stall torque and every drop, and the gearbox is 8.5 over the floor; past that, a new floor with slots.
- **Bigger wheels change nothing else.** The cover stays inside the wheels' inner faces (82.25) at any size. 100 mm: 21.4 clearance, a step
  of about 31 (the sim's ratio, untested), 1.14 m/s free, 50 N push at stall, still above grip (μ 0.6-0.9 a guess, grip unmeasured).
  Near 120 mm the motor, not grip, starts to set the hill.
- **Wheels after the sim match:** this week's readings are all on the 67.5 kit wheel; a new wheel afterwards changes one sim input, the radius.
- **His call: "100 mm".** The cover is unchanged. The wheel's manifest is started (`process/checks/measures/mule_wheel_100.csv`): its hub
  is the hex arm's (0.15 a side, held at full stall 12-06); the gate holds it on three estimates (where the coupler ends, where the kit
  tyre's inner face sits, the wheel screw), asked on "Wheel 100: Measure Sheet" (`process/measure-sheets/2026-12-06-wheel-100.html`). **His
  call on the tread: "TPU tyres on PLA"**, printed apart (TPU 95A, his stock). Loads named: stall through the hex, the robot's weight and drops on the spokes, and each
  spin in place dragging the tread sideways along the axle.

## 2026-12-05: All four motors on the mule, first drive on the bench

The mule assembled (motors bolted to the brackets, no wheels), the Pi on wall power, both ESCs on the drive pack's Y-harness. Run
from the Pi over ssh, the ESP32 counting all four encoders, a desk mic (JLab Talk Go on the PC, ffmpeg) as a third witness.

- **The ESC leads sit on channels 1 (left) and 2 (right); channel 0 is empty.** His call: "just use channel 1 and 2", so Control's
  `CH_ESC_LEFT = 1`, `CH_ESC_RIGHT = 2` (on the Pi and in his local Control). The wiring page's ch 0 / ch 1 is **superseded**.
- The right ESC's plug was in backward on channel 2; turned round, it ran. The rear-right motor's screws were too tight to turn it.
- The rear-right encoder counted backward while its shaft turned with the front-right's (his eye): its A and B are read as 19 and 18
  in `firmware/esp32_encoders/main.py`, reflashed. No rewire.
- 1600 on both: left 24-25 rpm, right 28 rpm, bare shafts (left 10-15 % slower). His eye: the left wheel tops went toward the Pi,
  the right ones away. So `ESC_LEFT_MOTOR_REVERSED = True` (the 12-01 plan to flip the right flag is **superseded**: the bullets
  were made since). Reverse at 1400 on the left: both shafts the same way, 28 rpm.
- `bench.py drive --throttle 0.05` (left 1340 / right 1660, 3 s): all four tops away from the Pi, his eye; the encoders read the
  sides opposite in sign, about 55 rpm. Forward on the mule: left counts up, right counts down.

Then, on his "do both": the crawl numbers and the stop.

- Ladder per side, 25 us rungs from rest, bare shafts, counts/s over each burst's last 1.7 s. First pulse that moved: left 1575
  above / 1450 below; right 1550 above / 1425 below. One rung past each is the crawl (a first mover is a twitch, Control's 08-02
  lesson): `ESC_LEFT_FWD/REV_MIN_MOVING_US` 1600 / 1425, right 1575 / 1400 (the names mean above / below neutral; the left flag sends
  its forward below). The old tank's 1625-1650 / 1350 are **superseded**. Throttle 0.03 now sends 1417 / 1583: all four turned,
  about 20 rpm, the sides within 1 %. Bare shafts only: re-ladder on the floor, where load moves the crawl out.
- Stop: the gate locked about 1 s into a throttle-0.1 drive (the drive tool still commanding). All four stopped 0.26-0.51 s after
  the lock and stayed stopped, coasting 32-215 counts (under a fifth of a turn).
- The rear-right ran at 200-240 counts/s against the front-right's 590 in that drive, though it matched at 1600 alone and at
  throttle 0.03. Still binding at times (its screws were too tight this morning), or a joint: to watch on the floor.
  **Explained:** he was loosening that bracket during the run. His report: "Its either lose, or it wont turn"; he mounted the motors
  with the shaft at the slot's end nearest the ground, the drawing's other way round, which may be part of it. "as long as the
  brackets act like this we have a random unknown friction being added to every turn". Turn them round or new brackets: open.
- **The binding was the screws, not the brackets.** A friction meter: all four at 1600 for 2.5 s, counts/s per motor, the other three
  as controls. One rear-right screw snug: RR 0 (stalled; FR on the same ESC sagged 9 %). A quarter turn back (about 0.13 mm): RR
  577-602, its baseline, with nothing between, so a screw tip on a gear inside, not a squeezed cover. "most mounts do this": he
  fitted shorter screws on all four. Every screw snug: FR 606-618, FL 536-555, RR 592-610, RL 557-574 counts/s, all at baseline
  (566-601 before). The brackets stay as they are. Lesson: `process/lessons/2026-12-05-a-screw-tip-in-the-gearbox.md`.
- **On the floor, on a phone power bank** (the Pi's pack not wired yet): 4.88-5.01 V, no under-voltage flag through 31 min of
  driving. Throttle 0.03 for 2 s: all four within 2 % (about 7 cm, 9 rpm under load). Throttle 0.1: both sides about 450 counts/s,
  so the bench's 10 % left lag doesn't show on the floor; "if there is a drift to one side its pretty small".
- **Driven by hand** with a WASD script (`~/bench-scratch/wasd.py` on the Pi, not in Control yet): W/S latch a direction while
  any key keeps arriving (a terminal can't see two held keys, so W then A would drop W), A/D arc while moving, speed 0.05-0.60.
  His call: "flip controls", and he left it with **the Pi end as the front** after trying it up to 0.60: "this is very cool". The
  beetle concept puts its head (the camera) away from the Pi: to settle when the body comes back.
- **The front, corrected.** A swap of the channels to make the Pi end the front drove it away from the Pi on the floor: the
  bench's "tops away from the Pi" had been read backward. Reverted to the committed config, whose forward goes toward the Pi;
  the WASD script no longer flips. The encoder names are still the wiring plan's: a hand turn of one named wheel would settle them.
- **Free speed on 2S, wheels up**, both ESCs at one pulse, counts/s over the last 1.7 s of 2.5 s (four motors within 5 %):
  1600: 560 · 1650: 1,100 · 1700: 1,650 · 1750: 2,130 · 1800: 2,600 · 1850: 3,090 · 1900: 3,640 · 1950: 4,180 · 2000: 4,730,
  about 10 counts/s per us past 1550 and still straight at 2000. At 2000: **218 rpm, 0.77 m/s** on 67.5 wheels: the listing's
  330 rpm at 12 V scaled to about 8 V. The sim's 330 rpm is 1.5 times fast for this pack. The drive code's cap (1850) gives 141 rpm;
  WASD's 0.60 (about 1750) gives about 100 rpm, 0.35 m/s. Stall torque still unmeasured (the sim's 1.0 N m against the table's 0.22).
- His calls at the end: "raise both" (the drive's cap to 1000/2000, WASD to 1.0; `bench.py wasd`); a spin in place on the floor, one
  turn in about 3.7 s (his video). Then an assessment of the whole project and a plan for Sunday: the page "Mule Test Day"
  (`process/plans/2026-12-06-mule-test-day.html`): eight input tests with predictions written first, the route from bench readings to
  the sim (inputs, one at a time, replay, predict with a spread, score with one gauge held out), and the cover put back to its
  requirements with three questions before any sketch (his: "the previous ones were pretty ugly"). Two more lessons:
  `2026-12-05-direction-by-eye-on-a-spinning-wheel.md`, `2026-12-05-the-first-run-reads-the-plugs.md`.
- **The cover's references** (his answer to the first question): three working ground robots, a yellow industrial UGV with a red
  stop button, an olive one with roof rails, a black rover with a camera bar on a short mast
  (`process/measure-sheets/2026-12-05-cover-references/`). What they share: a slab-sided box, its top edge chamfered at the ends, a
  flat top deck to mount things on, big exposed wheels outside the body, one strong colour with black trim, a few real-looking
  details (stop button, rails or handles, lights). The opposite of the 12-02 cute shell and the beetle, which are **superseded** as
  directions.
- **Then his colour call: "a mix of yellow and black make it beetle like".** So the beetle comes back as the character and the
  colours, not the round shell: `builds/twin/mule_cover.py`, a concept for the look (not for the printer), on the "Mule Cover" page.
  Three prisms intersected (cross-section, side profile, plan), so every face is flat and the wall 2.0 throughout: slab sides, a belt
  over the wheels as fenders, 45 degree chamfers, a back sloping from the deck's flat (127, over the Pi box) to 110 at the tail, the
  back corners narrowed as wing-cover tips. Yellow shell as the wing covers; black plates as the head (camera eye, two eye-spots),
  the pronotum (the shield over the Pi box, vented), the seam down the back and the tail, M3 tapped into PLA bosses. A first try with
  one wide black plate down a flat deck read as a yellow toaster. Both ends stop at z 12 so a 21 mm step meets the wheels first
  (forward and backing up; the Pi shelf at 260.6 leaves no room for a skirt at the front). 38 checks pass with controls; the check
  found the lens module's base standing 1.2 into the front wall (pocketed). Open before any print: what stands on the real mule
  (wires, plugs, the power bank), the camera's caliper and cable, how the colours print, the sideways screw bosses (untested).
- **The fenders came off** (his call: "remove the parts that hang over the sides and wheels as they block our ability to put on
  larger wheels for more future tests"). The cover now stays inside the wheels' inner faces (82.25): slab sides at 78 down to the
  rim, an arch round each hub, the back corner starting behind the brackets' screw heads. The fender section above is **superseded**
  and kept in the generator as the control for a new check: nothing within 1 of the inner faces, so a band 130 tall the whole length
  (a bigger wheel or a track) touches nothing (the fenders reached 960 cm3 into it). 41 checks pass. 156 wide, 386 g with the plates.
- **Rounded plates and a tag on top** (his: "more rounded shapes over hard corners for the black plates. give it a qr code like
  pattern that can be printed in another color to fit the top"). Plates now rounded in outline (r 8; the shield's back corners 18)
  and along their top edges (1.2). The pattern is a real one: AprilTag 36h11 #0 (the robot world's QR code), so the ceiling camera
  can track the mule for the sim-vs-reality runs. 80 square on the back slope, a black plate with the white standing 0.6 proud: a
  filament swap at that layer, no multi-colour unit. Bits made by OpenCV 4.6 on the Pi; the tag rendered from the built white layer
  reads as #0 on the Pi's detector, its mirror image doesn't. A black frame round a thin white ring didn't read at all (the detector
  took the frame for a second square), so the white runs out to the plate's edge. The seam is now two pieces either side of it.
  43 checks pass.
- **He finds the clips at the bottom brittle and wants two pieces, one under, one above**, which also stops the nuts under the floor
  dragging when it goes over things. His answer on the nuts: "none of the screws should pass nuts very far maybe a mm at most", one or
  two too long that he'll take out (an estimate). The six clips are **superseded**. Drawn: a belly under the floor (2 plate, rounded,
  ramped edges) with 4.0 of room for the nuts (2.4 nut + his 1, 0.6 spare), pads up to the floor at its eight screws, and lips outside
  the floor's edges between the wheels. Belly to floor: M3 x 10 up through the floor's only free lattice holes (7.5 and 22.5, +-22.5;
  nothing in or over them in the fit's layout) with nuts on top, and the Pi shelf's four feet (their M3 x 12 become x 14); heads
  flush in counterbores. Shell to belly: four M3 x 6 from outside between the wheels into nuts dropped in slots in the lips. The cost:
  ground clearance 11.15 -> 5.15. Screws from his kit (memory, not asked again). 56 checks pass.
- **Colours: he has black, white, grey and red, no yellow, no CFS.** The page shows the shell red, with a switch (grey, white,
  yellow); his pick is open. **His pick: red** ("red for tonight print the grey floor if you can. if you need more measurements
  it can wait"). The belly is exported and sliced in grey (1 h 57 m, 76 g, draft, no brim, no supports). The print gate holds it on
  the desk clamp's unanswered predictions and seven estimates (screw ends, floor width, the back holes, screws on hand, the nut), asked
  on the "Mule Belly: Measure Sheet" page; it prints once those are in.

## 2026-12-02: The mule's body becomes a beetle (a concept)

The first look (below) was turned down: "lets see some quick sketches of alternatives i dont like this". From six directions and
three droid bugs (sketches in builds/twin/out/sketches/): "more of a cyborg than one eye, more dog like, smooth as one continuous
piece as the edges in the corners are jaring, a simpler shape. simple and star wars ish. i do like a beetle or small bug", then "i
like the visor face" and "keep it buggy and make sure it the wheels are under it ... it should fit". Hanging the motors under the
floor was weighed: with the packs in a drawer under it the body is 11 shorter, but the gearboxes sit 8 off the ground; with the packs
on top, 176 tall. His call: "try 1 with cutouts for the wheels and a more curved beetle shape" (today's drive, the shelf kept).

`builds/twin/mule_beetle.py` (page "Mule Beetle"): one loft through beetle sections, 296 x 232, its top rising from a low head
(the visor plate, the camera in its middle) to the back over the Pi box; each wheel in a well 6 round its tyre; six clips. A concept
for the look: 390 g as solid PLA, not sliced (a round top prints rim down with supports inside). The engraved seam down the back
is left off: its cut went wrong on one side. OCC cut one well wrong until each well's seam pointed under the rim, and CadQuery's
own mesher drew the body 4 off (tessellate() takes a tolerance relative to the face's size).

**Superseded** for the look, by the beetle above: the first look below. Its generator stays (`mule_body.py`).

## 2026-12-02: A body for the mule, a first look

Zach: "show me what kind of body you would make for the mule ... Send me your design for the mule and if its good enough well
keep it. Make it cute so my wife likes it", then "dont forget a spot for the camera". A cover had been left off on 12-01 ("Leave it
open" until the mule drives); this is his ask, a design to judge, not a print.

The body (`builds/twin/mule_body.py`, K70; page "Mule Body"): one rounded shell over the whole floor, 269 x 148, 2.0 walls. The steel
brackets fill the floor's corners and the Pi box hangs past its back, so it wraps the whole floor: past the 250 set for the
Scorpion's body, inside the K2's 300. Two big eyes; the right one holds his IMX219 (decisions, C8) in a 60 degree funnel, the lens
in its throat, the board on four M2 posts, the cable toward the middle. The left eye is the same and empty, for a second camera
(the Pi 5 has two sockets). Ears glued into pockets on top, a smile, diamond vents on the cheeks and over the Pi box, a heart on the
back. Eight clips hook under the floor's edge with a 60 degree catch: they print without support and let go with a firm pull. It
prints top down (shoulders that start at 45 degrees) in 7 h 15 m, 299 g, no supports; rim down it was 24 h and 573 g, mostly
support. Sliced grams put the mule at 2.95 kg, its balance point 4.3 mm higher (45 to 50), the tilt before it tips sideways 65 to
63 degrees. The first loft rang between its sections (`process/lessons/2026-12-02-a-loft-rang-between-its-sections.md`).

Open before any print: the camera's board, holes and lens height are its listing's (a sheet to send); a 500 mm camera cable so the
body lifts off with it plugged in (the listing's is 200); M2 x 5 on hand?; the wheels' coupling (16 drawn). The rim test (the
front's and one side's bottom 12 mm, 26 min) goes first. No predictions file or manifest yet: he hasn't said keep.

## 2026-12-01: A desk clamp for the bench, on a printed screw

Zach: "design a nice clamp for me that fits the front part of the bench so i can clamp it to my desk". Offered an M3 x 20 and nut (tested
parts) or a big printed screw (untested), he first picked the M3, then "big screw actually". His desk, from a lettered sheet
(`process/measure-sheets/2026-12-01-desk-clamp-sheet.png`): "A is 15mm B is zero the space under it is about half a foot tall".

The clamp (`builds/twin/desk_clamp.py`, K69): a C, 42 wide, printed on its side, whose top jaw lies on the floor's front strip between
the front brackets and under the motors; the lower jaw sits under the top with a slot for a square nut; a printed thumbscrew (14 x 3,
45 degree flanks, `builds/twin/print_thread.py`) comes up from below. The floor rests on the M3 nuts under it, so a loose 2.4 shim with two
5.0 pegs goes under its front strip, or the clamp would bend it. The nut prints in 0.20, 0.30 and 0.40 a side, so the clamp is its own
thread test; the separate thread test piece (screw and a bar of three nuts) is kept in `print_thread.py` but not printed. One plate,
1 h 57 m, 60 g. Blocked at the gate on two asks: his caliper of the gap under the floor's front edge (the shim), and whether the space
under the desk's front edge is open with no rail across it (my reading of his answer).

The first thread build lost its core in an OCC fuse and passed every fit check (`process/lessons/2026-12-01-a-thread-lost-its-core.md`).

Printed 2026-12-02. Zach, in another session, said to print it ("the beds clear measurement gates are auto approved and fine"); a relayed
waiver wasn't accepted, so he answered in this session: "good enough im not reading all that thanks". Both blocked rows (shim 2.4, the desk
open under its front edge) are waived on that; the filament wasn't named, so the job ran on what the sensor read in, PLA from the last job.
Re-sliced with no brim (the new plate's rule). Predictions committed first (e3dd8c7).

On the bench, 2026-12-02: "i used the 2 point it was very smooth and came out very nicely". The 0.30 a side nut is now the tested fit for a
printed thread (`print-on-k2` section 5); the 0.20 and 0.40 nuts weren't reported. The design: "beautify simple i like this, the swappable
sizes for screw as extras all and all a very good looking design".

## 2026-12-01: The floor and shelf on the bench

The reprint came off clean. Zach: "no corners lifted everything bit in well feels very sturdy arms fit but are a pita to get on". His photos
show every box on its spots as the fit laid them out and the Pi box on its shelf. The pack's leads turn back inside its box to the ESC, so
they don't need room toward the front motor (my worry from the first photo: the box ends 3 mm short of that gearbox); to see again with
that motor on its bracket. The photographed new motor reads "DC:12V RPM:330". Scored: 9 rows pass, the arms' fit half (L40: both bores
tight; 0.20 a side next time for a part that comes off by hand); the bracket, drop, stall and shelf-on-bracket rows wait for the brackets
(Saturday) and the scale (Wednesday). The spin check waits for the bench to be put together.

A cover for the mule, asked the same day: none is planned (each box has had its own screwed top since 11-14). His call: "Leave it open"
until the mule drives; a cover starts from what it's for (wires out of the wheels, a flip, dirt, the pitch's look, camera mounts).

The bench wiring, the same evening. The new motors take their power on the thin red and white of the encoder's 6-pin cable;
the ESCs' thick blue and yellow end in the old 540 motors' plug. His call: cut the ESCs' plugs, not the 540s' leads (he won't
destroy those), and not wait for mating leads: "ill probably have to cut the esc's although i dont like that. I think were going to end
up getting a better thing to replace ESC's in the future." Twisted joints for the bench; the 2 mm bullets on the ESC side for the mule,
so the motors unplug from whatever drives them later. The encoder pins moved to the ESP32's module-end corner (23 and 22), since his
first wiring sat on the rows' end pins (photo `process/measure-sheets/2026-12-01-bench-wiring-check.png`).

First motion on the mule bench, the same night, from the Pi over ssh (`bench.py esc`, 2.5 s bursts, 3 s neutral to arm). Two runs on
channel 1 did nothing: the ESC kept its no-signal beeps. His photos showed the lead on channel 0 (the board's 12-15 labels at the
motor end), orange on PWM and brown on GND as they should be; the guide says 1. On channel 0 (the tool's "left"): "ohhh something
spun!!!!", and on a repeat, first motion at the 2nd burst, 1550 us (1525 didn't turn it; the 540s started at 1550-1600), clockwise
looking at the shaft's end. That motor is the front right, shaft outward, so clockwise from outside rolls the wheel forward: above
neutral is forward with the motor's red and white as they are now on the ESC's blue and yellow. Reverse, from a stop, 1475 down to
1400: "nothing moved that time". (A first log here read 1450, counter-clockwise: that was a reply button I had pre-filled with a
guess, and it came back as his answer. Corrected on his next message.) The old 540s needed 1350 in reverse against 1625-1650
forward, so this ESC may simply need more throw below neutral; the next ladder goes 1375 to 1300. The stop behaviour and the free
speed (row 26) still to run.

Then his idea: "you want the esp hooked up so you can get some better data back". On his yes, MicroPython 1.29.0 went onto the ESP32
from the Pi (esptool and mpremote in the Pi's venv; the chip is an ESP32-D0WD with 4 MB) with a hardware-counter script
(`FPVTank_Control/firmware/esp32_encoders/main.py`, 4 edges a pulse, 20 readings a second). The encoder: blue on 3V3 and black on
GND at the module-end corners, yellow on GPIO 23, green on 22 (the pins drawn on his photo,
`process/measure-sheets/2026-12-01-esp32-encoder-pins.png`; his board is the 38-pin layout, so the 30-pin diagrams online that put
3V3 and GND by the USB don't apply). Both signal pins read high even under the ESP32's pull-down, against an unwired pin's low:
the encoder drives them. Turned by hand "a few times each way": the count swung between +1677 and -1382 and back, 1353 changes
in 3 minutes. Counts a turn (row 27) need one marked turn.

The ladders again with the counter recording (data: `process/measure-sheets/2026-12-01-esc-ladder/`, counts a second over the
last 1.7 s of each 2.5 s burst). Forward counts down, reverse up.

| Pulse | Counts a second | | Pulse | Counts a second |
|---|---|---|---|---|
| 1525 | 0 | | 1475 | 0 |
| 1550 | 0 (one count) | | 1450 | 0 (a 40-count twitch) |
| 1575 | 396 | | 1425 | 319 |
| 1600 | 717 | | 1400 | 629 |
| | | | 1375 | 803 |
| | | | 1350 | 1189 |
| | | | 1325 | 1306 |
| | | | 1300 | 1741 |

So reverse works and the band is about even: the shaft turns from 1575 and from 1425, and at 1550 or 1450 it may or may not (his
eye saw 1550 turn it on the second forward run; the counter saw it hold on this one). The reverse that "nothing moved" saw at 1425
and 1400 turned at 319 and 629 counts a second, about 15 and 29 rpm at the shaft if the 330's 1,320 counts a turn hold (not yet
measured): slow enough to miss on a bare shaft, or the ESC behaved differently on that first reverse run; the counter can't say
which. After each burst the shaft stops within a fraction of a second (60 to 330 counts in the 1 s gap). For the drive code, the
number that always moves it is the crawl, 1575 and 1425, not the twitch (config.py's 2026-08-02 lesson).

He filmed the forward run with the torque arm on (`arm-forward-1575-1600.mov` in the same folder; the phone's clock runs about
0.65 s behind the Pi's). From the arm's rests, about 11:30 before and 12 o'clock after, over 2562 counts: two turns less a little,
so about 1,300 counts a turn, a 330 (row 27 passes). The 1600 burst turns the shaft about 33 rpm, 1300 in reverse about 80. The
video shows the arm going counter-clockwise from the camera's side, the shaft-end side (12, 11, 10 o'clock in turn), where his
eye called the 1550 run clockwise: if the video is right, above neutral rolls the front-right wheel backward with the wires as they
are. To settle with a wheel on; either way it is the drive code's polarity flag, not a rewire. Plain `python` on the Pi lacks Blinka: Control's tools run with `.venv/bin/python`.

Settled that evening (pack 8.14 V on his new meter, the ESC lead moved to channel 1, the torque arm on in place of a wheel, his
call: "can i use the part thats on there already"). 1600 on the right ESC, twice (the first he heard but didn't watch): the arm's top
went "towards the pi", the back. So above neutral rolls the front-right wheel backward, as the video said: the right side's drive
flag flips (`ESC_RIGHT_MOTOR_REVERSED`), no rewire. The encoder read -1,555 and -1,573 counts for those bursts, about 26 rpm at 1600,
so with the flag flipped, forward on the front-right reads positive counts.

The speed curve, straight after (`run_speed_171331.*`), rpm from the encoder's rate over each burst's last 1.7 s at 1,300 counts a
turn, the arm on, 8.14 V:

| above neutral | 1600 | 1700 | 1800 | 1900 | 2000 |
|---|---|---|---|---|---|
| rpm | 31 | 71 | 129 | 161 | 232 |
| **below neutral** | **1400** | **1300** | **1200** | **1100** | **1000** |
| rpm | 29 | 70 | 132 | 159 | 235 |

The two directions match within a few rpm. The curve is close to straight up to 1900 / 1100, then jumps about 70 rpm to full: the
ESC goes to full throttle somewhere past 1900. In the 1 s at neutral after a burst the shaft turns at most
about 0.8 of a turn, even from full speed: the drag brake stops it in a fraction of a second. Free speed scores row 26 (a 330).

Then both stops, never before tried under a turning motor (`run_stops_171748.*`), at 1700, about 82 rpm, the arm on:
- **E-stop** (`movement.killswitch` from a second shell, 2.5 s into the burst): still by 0.88 s, about 1,000 counts (three-quarters
  of a turn) after the cut.
- **Gate lock** (`bench.py gate-failsafe`, the code still asking for 1700 after the lock): still by 0.88 s, about 970 counts. So the
  output-enable wire and its pull-up do stop a turning motor; the white jumper's pin, unread in the photo, is right.

Both coast, as the tool predicts for a lost signal: from 1700 the drag brake at neutral stops it in about 440 counts, these in about
1,000. A dead stop would have meant the cut wasn't what stopped it. Both pass the week plan's "within about 1 s".

All four motors, through the same ESC and plug, the 6-pin plug moved motor to motor: two of four done before he called it a day.
The front-left first stalled: it whined with the ESC's light on and twitched 4 counts each way, and its arm was "much stiffer" by
hand. I had told him to push the torque arm all the way on, and its hub was pressed against the gearbox (his "it was too tight on
there"); backed off 1-2 mm, it ran. **A part pressed onto a gearmotor's shaft must stand clear of the gearbox's boss**: the hub rubs
a part that doesn't turn, and a small motor stalls on it. The wheel's coupling the same on Saturday.

| rpm | 1600 | 1800 | 1400 | 1200 |
|---|---|---|---|---|
| front-right | 31 | 129 | 29 | 132 |
| front-left | 34 | 118 | 31 | 119 |

Same sign of count for the same pulse, so the same turn seen from each shaft's end; mounted mirror-image, the front-left should roll
forward above neutral, so the left side's flag stays as it is (an inference, to see on the first drive). The front-left is about 8 %
slower at 1800 / 1200: motor spread, the pack a little lower, or the arm still touching; the encoders can trim it. The rear two wait
for Saturday, before assembly. The front-left and stop-test logs are still on the Pi (`~/esp32-fw/run_motorFL_*`, `run_stops_*`): it
went off before they were copied.

## 2026-11-29 (overnight): The floor, the shelf and two torque arms on one plate

Zach asked what could print this week and said an overnight print was doable. The mule floor was drawn for it (`builds/twin/mule_floor.py`,
K67): a 2.6 plate, the modular floor's 5.1 holes from 7.5, 4.0 holes for the brackets from his sheet, 3.5 for the shelf's feet; every box's
spot in the fit's layout lands on a hole. The bracket coupon folds into it ("a model that fails quick"): its stall, pull, drop and run are
rows in the plate's predictions. Then: "please add in an additional piece. it can be literally whatever you want": my pick, two torque arms
(`builds/twin/torque_arm.py`, K68) to read the motors' stall torque at a known radius (the sim's 1.0 N m against the table's 0.22, L39),
their free speed and, from it, whether they are 330s or 176s. His shaft's flat: "its 5.5". One plate, draft PLA, no brim, the bed at 60:
3 h 42 m, 127 g. All three parts passed the gate; started 2026-11-29 evening on "pla is loaded plates cleaned off". Predictions:
`process/checks/predictions/2026-11-29-mule-floor+pi-shelf+torque-arm.md` (30 rows).

2026-11-30: it printed air. Zach: "no print? i think it failed, must not have been fully loaded". The job ran 3 h 36 m to "completed" with
no error in the log; before it the screen ran seven unloads and three loads in two hours. Nothing on the K2 notices filament that isn't
feeding, so the start question now also asks whether plastic came out of the nozzle after a load (print-on-k2). The predictions stand
unscored for the reprint, same file, same G-code. Reloaded until it purged ("Guess i need to load it twice i wasnt paying attention");
restarted 2026-11-30, all three parts passing the gate again.

## 2026-11-29 (late night): The bracket on the caliper

Zach filled the bracket sheet (its database, read with ArtifactData): A 47, B 40, C ~1.5, D ~14, E 13, F ~40, G 40, H 3.5, J 34, K 27.7,
L 6.3, M 3.4, N 28; the motor bolts on with every screw by hand, the face flat, the shaft at either end of the slot; the bracket's own
screws came ("extremely shitty and Chinese. the holes are m3"); an M3 goes "about 12 mm" into a gearbox face hole; the plug "points
slightly to the side" (photo of a motor on a bracket, kept). The drawing's 43 deep base and 3.2 plate are superseded: 40 and about 1.5.
A 47 and G 40 put the round end's centre, so the gearbox's, at 27 up: the shelf's 1.5 over the gearboxes stands on his caliper now.
K, L and M equal the listing's to 0.1, and J and M disagree by 0.8 on the base holes' centres across: the floor's bracket holes take
4.0, so either fits. The thinner plate moves the motors and wheels 1.7 out (218 across the tyres). The fit's lead-turn check is
retired (the plug points sideways). Shelf checks all pass; the fit passes. Still open for the shelf's gate: the M3 x 12 for its feet,
and the Pi box's and screws' bookkeeping rows.

## 2026-11-29 (night, end): Keep it simple; the shelf loses its lips; the plug points sideways

Zach: "you can keep the design we have now, we dont need to optimize before we made a working model. It can be crappy its the whole
point right now we want a model that fails quick and is easy to measure. Simple is good with the shelf". So the brackets stay on the
floor (the hung-under idea below is not pursued) and the propped shelf stays. One simplification that also fixed a clash: the lips are
off (`pi_shelf.LIPS`): the face's top is round and two motor screws sit 30 degrees either side of it, where the lips hung (the
check's control rebuilds them and reads the clash). The deck sits on the two round tops; the front legs locate it. The quarter box
is optional, his call after the bench. His two photos of a motor's back: the white plug's wires leave along the encoder board, out of
one edge, so nothing has to turn between the two motors across. That motor's label reads JGB37-520 DC12V 176RPM: asked whether it is
one of the new four.

## 2026-11-29 (night, last): The bracket has a slot; the brackets could hang under the floor (not pursued: "keep the design we have now")

Zach sent two photos of a motor against a bracket, the shaft at each end: "it appears that you dont have to mount it that way btw".
The face has a slot the shaft's boss sits in at either end (the motor turns half a turn), not the two holes I had drawn; its far end
is round about the gearbox, and no screw hole sits at the very top. The bracket sheet is redrawn (slot ends D and F, slot width E).
What it opens up: with the brackets standing on the floor only the slot's near end works (the far end puts the floor 3 mm below the
ground with 67.5 wheels). Bolted upside down under the floor with the shaft at the far end, the motors and axles stay where they are
and the floor goes over them: floor 68 off the ground, lowest point about 21 (the brackets' round ends), every box on the floor with
no shelf, no quarters and the pack lids free, but everything on the floor rides about 57 higher (the balance point about 20 higher).
Asked whether to try it in the fit. Also found: the shelf's deck rests on a round end, so on one point a side, and two screw heads at
30 degrees from the top sit where its lips are; to fix if the brackets stay on the floor.

## 2026-11-29 (night, later): Ballast up front; a bracket sheet

Zach: "Yes, add ballast". The quarter box (coin_box.py) is placed and filled by search in B only (`mule_fit.ballast`), with the IMU and
INA219 lifted off first and put back after: the first try left those two on the only front spots and parked the full box in the
middle (6.1 -> 5.8 mm). Now: all 36 quarters (228 g) on the front ESC box, the balance 2.7 mm toward the rear, 0.6 across by hand
(sim 3.1 / 0.7), the mule 2,639 g. Halving the tail-heaviness costs 228 g on motors whose table torque is already a fifth of the sim's
(L39); fewer quarters trade the other way. Mid-turn: "give me a bracket sheet i can measure a lot of this": the sheet is
`process/measure-sheets/2026-11-29-bracket-sheet.html` (.png), letters A-N and W, the shelf's four (A, D, E, F) starred, five
questions with a motor bolted on.

## 2026-11-29 (night): The shelf propped on the rear brackets; the packs one a side

On the first look's layout Zach: "theres no fucking way that balance is right lmfao". The sums were right for that layout, and the
layout was wrong: the auto-packer had stacked both 313 g pack boxes on one side (8.7 mm across, 6.7 back). Then: "that shelf looks
unstable and irritating to print ... you probably could make it easier to print better design". Asked where the Pi box goes (a bridge
across the packs, the rear shelf propped, or back to C), his pick: **"Rear shelf, propped"**.
- **Packs:** a pack box stays on the floor, one each side (`mule_fit.FLOOR_ONLY`, checked with a control). Boxes may still ride on a
  pack's top (the PCA and the ESP32 do).
- **The shelf** (`pi_shelf.py`, K66): the deck now rests on the two rear steel brackets' top edges (the listing's 47 tall), 1.5 over
  the gearboxes, with short lips hanging outside the brackets' faces (none within 9 of the axle, where a motor screw's head may sit). In
  front, two leg boxes, one each side, screwed up from under the floor; the middle stays open for an ESC box and the rear motors' leads.
  No cantilever. One part, deck down, no supports: 52.9 g, 1 h 28 m draft.
- **Balance:** 5.3 mm toward the rear, 0.7 across on the page (sim 6.1 / 0.8); 125 tall. The tail-heaviness is the shelf's, as said
  before his pick; ballast up front would trim it. C's layout now reads 10 mm back on its packer start (C is not the pick).
- The first look's single leg box across the floor and its cantilevered deck are **superseded** (the control in the check builds it).

## 2026-11-29 (late): The Pi box's shelf, a first look (superseded the same night: the propped shelf above)

Zach: "Yes, draw it". B's floor has no place for the Pi box, so it rides on a shelf over the rear motors (`builds/twin/pi_shelf.py`):
a 6.5 deck 2 mm over the rear gearboxes' tops (48.1, from the bracket drawing; the brackets' faces stand outside the deck's width), on a
leg box (four walls and two ribs, a closed tube, after L27's post that snapped at the floor) in the strip between the packs' rear ends
and the rear brackets. Four M3 x 12 come up from under the floor into tapped 3.1 columns (the tested tap, 9.4 deep); the Pi box screws
onto the deck as it does onto the floor, its M3 x 8 into tapped holes (6.2 deep, shallower than tested). A 28 x 20 notch, open at the
floor, lets the rear motors' leads through both walls. It prints deck down with no supports (no overhang), 48 g, 1 h 20 m draft.
- **The floor's holes start 7.5 from its front edge** (were 0, 15, ...): on the old rows the packs could end no nearer than 191; now
  183.5, which leaves the leg box its 24 mm. A pick for the mule floor, which isn't drawn yet.
- **The Pi box hangs 9.6 past the floor's rear edge**, inside the wheels (13.6 past). A shelf over the packs' ends would cover their lids.
- Every box now places in B; the mule is 127 tall (the 11-27 stand-in shelf over the INA219: 143). The auto-packer stacked the two
  packs on one side, so the balance reads 11 mm off the middle on the page and the sim CoM 10 mm to one side: a layout to fix
  by hand before the next drive run, not the shelf's.
- Checks (K66): clear of the rear drive, deck 2.0 over the gearboxes, the Pi box's spots on the deck's holes, hole walls, the leads'
  notch open, feet on the floor's rows, screw bites; each with a control. The print gate blocks it, as it should: the gearboxes'
  height is the bracket drawing's, the screws on hand and the plugs' direction are unasked. Not for the printer before the coupon.

## 2026-11-29 (late): The 330 motor on the caliper

Zach's answers to the motor sheet: "A. 46mm B. 10.5mm C. about 150 mm D. the shaft has a small knob there, btw 20mm E. 5mm F. 33".
- **Length:** 46 from the gearbox face to the encoder board's back, the plug 10.5 more: 56.5 in all. The drawing's 55.5 is superseded (1 short).
- **Shaft:** 20 face to tip, with a small boss at its root (the drawing's 15.5 superseded). E, 5 from the rim, read as to the boss (12
  across in the drawing): the shaft 7.5 off centre, so the drawing's 7 and his "use the drawing" stand. Read to the shaft itself it would
  be 10.5, which the bracket's two shaft holes (14 apart) couldn't take.
- **Face holes:** 33 outside edge to outside edge, so about 30 centre to centre; the drawings say 31, his 176 read 32. B doesn't hang on
  it: the steel bracket's holes are made for the motor.
- **Lead:** about 150, an estimate. Not answered: which way the plug points, the thread depth, the bracket bolted on, the wheel gap
  checked, the photos (all on Monday's numbers task). Weight on Wednesday.
The mule fit (`builds/twin/mule_fit.py`) now draws the wheel at 67.5, the motor to its plug, the bracket at the drawing's 43 x 47 and
the wheel 14 off the gearbox face (was 3 off the bracket). The drive readings on its page are still the 11-27 run on the listing's sizes.

## 2026-11-29 (night): The goal and this week's plan

Zach: "Im kinda missing the mental model of where things are going somewhat", and asked for a week plan with graphics and a checklist
of what each test needs. His answers that set it:
- **The next demo:** "Mule drives + sim match": the plain mule driving under its own control, with the sim's push, step, hills and
  turning checked against it. The shaped Scorpion body comes after.
- **Motors:** "B: brackets inside" (the steel brackets through the floor). B left no room for the Pi box in the fit, so it gets a shelf.
- **On hand:** a multimeter. No clamp or threadlocker; the scale comes Wednesday (its kind not yet said).
- **Drive code:** "Partly, old tank code": it needs updating for four motors on two ESCs (the Control repo).
The plan is the page "Mule Week Plan" (`process/plans/2026-11-30-mule-week.html`): the roadmap (brain box done, mule rolls this week,
then drives, then the sim meets the bench, then the body, then learned behaviour), the process loop with its new steps, drawings of
the spin check, stall pull and coupon test, and ten tasks with their needs. His ticks are kept in the page's database.

## 2026-11-29 (evening): The mule's motor from its listing; the sim's motor may be 5 times too strong

The 330 motors and the wheels came. Zach measured the wheel kit: 67-68 across, 27 wide, the coupling 18 long and 12 across, about 14 from
the gearbox face to the wheel. He asked whether the AliExpress page had the rest; its description carries a motor drawing, a bracket
drawing and a spec table. They match his 176 where he had measured it (37 face, 6 shaft, six M3, and a 24 gearbox for its ratio), so
Zach: "Yes, use the drawing" for the shaft offset (7) and the motor length (55.5 behind the face). Still his to measure: the plug and
lead, the face holes' thread depth, the weight, and the face-hole circle (31 in the drawings, his 32). The table's stall torque for the
330 ratio is 0.22 N m at 12 V against the sim's 1.0 (L39): the mule's gauge readings wait on a stall pull with the luggage scale.
The mule floor's interface table and pre-mortem are drafted (`process/checks/interfaces/2026-11-29-mule-floor.md`,
`process/checks/premortem.py`): the first prototype's drivetrain faults (E01-E06) came back into view.

## 2026-11-29: The hold-down holds; the fingers keep their offsets

The Pi top with fingers and TPU tips holds the stack: shaken with the top on, it doesn't move "as far as i can tell" (L37 fixed). The top seats
flat and screws down without force; nothing touches the plugs or ribbons. The tips printed stringy (his photo), and one of the four is
"slightly to small and fall out" of its finger. Asked why the fingers sit 2.5-3.0 off the HAT screws (the GPIO plugs end 3.6 from two of
the screws, and the camera slot 1.6 from a third), Zach: "Keep the offsets". He found the camera slot "too wide": drawn at 11.7 (1 past
each socket, both sockets kept for the tail camera), not printed. ESP32 box with the 15 wide USB window: all six rows pass, his bulky cable
plugs in (L36 fixed); the board slides slightly end to end, "the rubber top holds it in place well enough".

Later the same day, Zach: "Lets leave the pi box, its working well". He hot-glued the TPU tips into their fingers: "they stay a lot better.
That kinda just needed glue tighter parts would have caused issues getting it in if we overcorrected glues simpler." So no tip resize and
no reprint; the 11.7 camera slot is parked and the generator is back at the printed 15.7. The PCA case base "printed clean thats good to
go". The Pi is plugged in; his question: can its heat soften the hot glue? The heat test (10 minutes under load, top on) answers it.

The heat test, run from here over ssh at his ask ("id rather you run this so you can pipe in some of the data"): top on, 10 minutes of all
four cores busy, never throttled, but the chip reached 78.5 C (it slows at 80) with the fan at its top from minute 4 (L38). The Pi runs
at 3.0 GHz with force_turbo, set by hand in config.txt in January; Zach: "i dont remember overclocking the thing". The same run with the
top off plateaus at the same 77-78.5 C, so the box is not what limits it: a better case or more vents would not help. The lever is the
clock (stock 2.4 GHz, or at least no force_turbo). Zach: "Yes, back to stock". The three lines were commented out on the Pi (backup
config.txt.bak-2026-11-29-overclock) and it rebooted at 2.4 GHz. The same run, top off: a flat 65 C (peak 67), 13 under where it slows, the
fan at about 7100 rpm with room left, and it now idles at 1500 MHz instead of holding 3000 (L38 fixed).

## 2026-11-27 (evening): The Pi box on the bench; the stack needs holding down

The Pi box and top (2 h 12) pass nine of ten predictions: the stack seats on the rings, the floor screws line up, the PCIe ribbon, the
camera cable through the new slot, the Dupont plugs and the ports all clear, the heads sink flush, and the floor-down print came out well
("supports were a bit stiff but its fine"). As predicted, nothing holds the stack down but the top 6 mm over the HAT: "theres a good chunk of
space you can move it up and down" (L37). It can't screw to the floor: "the standoffs for the hat take up the spot". His idea: "maybe some
parts that reach down on the lid portion". The heat test (10 minutes under load, top on) waits: his offer, "with the next print or try it
out now". Predictions `2026-11-27-pi-through.md`, scored.

**The hold-down, drawn the same evening** (Zach: "Yes, fingers + TPU tips"). His caliper: the HAT's four corner screw heads sit 10.0 under the
rim, 4.1-4.25 across; the model had 6 to the HAT, because his 25 runs to the Hailo card's top. Four PLA fingers under the top (7.0 long,
7.9 across), each 2.5-3.0 off its head toward solid top, since two heads are 2 from the header slot's ends and one 1.6 from the camera slot's;
a TPU tip plugs up into each: the ESC clip's prong and one of its blades, leaning back over the head, pressed 0.75 of its 1.5 travel. The press
goes down the standoffs onto the rings. Checked: each blade presses its head, the tips' bodies stop 0.75 over them, tips and fingers clear the
plugs, camera column, HAT, Pi and box, every finger stands on solid top (control: fingers over their heads stand over the slots), the prong
holes keep their walls. A solid TPU pad was set aside: the 11-15 clips that pressed hard warped their tops (L30). The top and his PCA case base
go on one PLA plate (his "pla is still loaded ... throw in a pca bottom part"), 36 min; the tips in TPU, 6.5 min. **Supersedes** this
morning's top. The ESP32 box with the bigger USB slot joins the PLA plate (Zach: "the esp box can go on sure"). Predictions `2026-11-27-pi-through-hold+esp-through-usb.md`; the case base's and the ESP32 box's rows moved there.

## 2026-11-27 (afternoon): The mule floor is next; motors inside or outside, fit then drive

Zach, asked what to design while the Pi box and case base print: the mule's floor (the plate every box screws into, with the four
JGB37s under or beside it), a plain box, floor first. None of the 330s, their brackets or the wheels has come ("most should be arriving
tomorrow"); his 176 spare is on hand. Its tonight's measuring sheet (`process/measure-sheets/2026-11-27-mule-motor.png`): the gearbox face
to the encoder's back, the plug's stand-out and direction, the lead.

- **The sim's plain box isn't this robot.** It is the Trainer's bounding box: 328 x 279 x 167, 110 mm wheels, 3.2 kg. Every sim body put
  its motors in printed pods outside the side wall (chassis-v2 `wheels.py`, `sim/gauges/body.py`), and its mount rule can't take 65 mm
  wheels (the axle needs 28 over the belly; it ran 70-150 mm wheels). Sketches of three places for the motors: A under the floor, B on the
  floor inside, C in pods outside (`process/measure-sheets/2026-11-27-mule-sim-way.png`).
- **His call:** "were just gonna have to redo it anyways since the wheels are still different sizes. Lets make a sim for fitting whichever
  decsion im leaning b or c", then "Fit, then drive". `builds/twin/mule_fit.py` (K65) packs every box into B and C around the motors at
  the listing's sizes (search over 600 packing orders and corners, then the planner's balance climb), and builds each as a sim robot;
  `sim/gauges/mule.py` reads B, C and C low (C's floor at B's height) on every gauge, five reads each (noisy.py's wrong builds). Controls
  pass: the box reads exactly as the noisy run on the same seeds; B with 1 kg high reads lower on the hills (45/50 against 55/60). Page:
  "Mule Fit".
- **Result.** Fit: C holds all nine boxes, 117 tall over the ground; B has no place for the Pi box (the motors take both floor ends;
  holds with no encoder length at all), so it needs a shelf, 143 tall. Worst of the wrong builds, B / C / C low: upright 0.61 / 0.48 /
  0.49 (C lands upside down in about 45 % of falls, wide and flat); step 21 / 31 / 12 mm; ridge 5 / 10 / 5 degrees; push 0 / 2 / 1.5 kg
  (B rides up over the load at the higher grips; not traced); hills 55 up, 60 down for all; turn room and tow even inside the noise.
  Not decided: B or C is his call. Everything rests on listing sizes and guessed masses (the page's list) until tomorrow's parts are
  measured; the sim's gearmotor is a datasheet guess scaled to 2S.

## 2026-11-27: The overnight plate and the ESC boxes on the bench; the ESP32 loose along its length

The overnight plate (floor down, no pegs, no brim, the new PEI plate) finished and nothing lifted. Each box lines up on the floor by its
screws alone, the pack boxes take a pack by hand, their tops sit flat and the heads sink flush. The ESC boxes: the ESCs go in by hand, the
tops sit flat screwed down, the supports poke out with a pin, and the diamond vents print clean. L35.

- **The ESP32 box is about 2 mm loose along the board** (Zach; width fine). The model reads 1.5: the USB socket sits inside the 13 mm cable
  window, so at that end the board stops on its bare edge, 1.25 short of the wall. The fit check's control grew a board-sized box out to
  the socket's tip, which met the wall beside the window, so it passed a loose fit (L33, C30). Proposed: stops beside the window at the
  board's height, 0.25 off its edge. **Drawn the same day** (his "Yes, draw them"): four stops, two each end, catch the board by its
  own edge (his 54), 0.25 off, rising to 1.0 over the board; at the module end 1.5 clear of the module. The check now slides the real
  board each way: 0.25 every way, the box without stops 1.25 (the control). Box only, floor down, 17 min, 8.6 g; the 11-22 top goes
  back on. **Supersedes** the 11-22 ESP32 box. Predictions `2026-11-27-esp-through.md`.
- **The PCA case base stays a separate piece** (Zach: the board's screws go into it; it gets stuck once pressed in, "impossible to remove",
  and "it's fine if it sticks"). None was on hand, so the case wasn't tried in the new box (L34). His 11-22 "it basically fused to the
  other part" may have meant this base stuck in the box, not the box fused to its supports (my reading then); floor down stands either way.
- **No drop test for now** (Zach: he doesn't want to risk the battery). The ESC boxes' drop prediction stays untested.
- **The insert iron test is parked** (Zach: "I'd rather just screw them in"). The boxes stay on screws into plastic and nuts.
- **Pi box: his photos of the stack** (`process/measure-sheets/2026-11-27-pi-stack-*.jpg`), the gate's missing photo row. They match the
  model (Pi 5, stacking header, M.2 HAT+ with the Hailo, a second header with long pins, Dupont plugs on the far end of the header, nothing
  in the USB or Ethernet ports). Two exits the model doesn't have, now gate rows: how the Pi gets its 5 V (USB-C or the GPIO pins), and
  where the IMX219's 200 mm cable leaves the box from the camera sockets by the Ethernet port. Asked. His second set (every side): USB-C and the
  HDMIs are empty; the camera sockets sit on the HDMI-side edge by the Ethernet, open upward through a notch in the HAT, so a slot in the
  top over them is the short route (proposed). New: the HAT's PCIe ribbon bends out past the SD-end edge into a 2.85 gap to the base's end
  wall (photo reads about 2); a gate row until he calipers it. The Active Cooler sits under the HAT. Power settled (Zach: "Yes, GPIO pins"): the Mini560 Pro feeds pins 2/4 and 6,
  so USB-C needs no opening. The camera cable goes up through a slot in the top (Zach: "Yes, top slot"), drawn the same day:
  15.7 across both sockets (read off his Pi model), 3 of room each side, 2 past their inner end, open to the HDMI-side edge so the top
  drops on round a plugged-in cable. Checked: the cable's column is open from the sockets up; the top without the slot closes it (the
  control); the top's 5.1 holes near it are dropped and the rest keep their walls. Predictions `2026-11-27-pi-through.md`. The print waits
  on his caliper of the PCIe ribbon and on the ESP32 box's bench.
- **The ESP32 runs off USB from the Pi** (Zach: "USB from the Pi"): one cable from a Pi USB port to its micro-USB carries its power and
  the encoder counts as serial. About 0.1-0.3 A with four encoders, inside the 600 mA a GPIO-fed Pi 5 allows its USB ports. The encoders
  take the ESP32's 3.3 V. The ESP32 box's window already passes the plug; the Pi box's USB end now has a plug and cable standing out of
  it, so a layout must leave room at both ends of that cable. Not decided before today.
- **The ESP32 box with end stops, on the bench** (printed 11-27): "good enough ... it could use like a tiny bit of move either way, but it
  should be fine". The micro-USB goes in only with the board bent up on its TPU clip: "not going to be easy ... but it's possible" (L36;
  likely the plug's body meeting the floor at the window, which the window check never looked at, C31). His call: fine for now.
- **The Pi box's PCIe ribbon, waived** (Zach: "PCIe ribbon is flexible enough to be pushed into the wall if it were to sit into something"):
  no caliper needed; the Pi box's gate is clear. The Pi box and top went to the printer (2 h 6 min).
- **Next prints** (Zach: "print the PCA case base next, and see if you can make a quick revision to the esp box to give it a bit more room
  for a micro usb to go in. It should attempt to fit most sizes of micro usb sleve and give a generous slot for it"):
  - his PCA9685 case base as downloaded, 11 min, uploaded to follow the Pi box (no gate: nothing new is drawn; predictions
    `2026-11-27-pca-case-base.md`);
  - the ESP32 box's USB window 13 -> 15 wide (the most the end blocks' pilot rings allow) with the floor under it slotted through, so a plug
    body up to 14 x 10 centred on the socket slides straight in (common ones 10-12 x 6.5-8.5). Checked with three plug bodies, the 11-22
    window as the control (stops a 12 x 8.5) and a body 2 wider (meets the box). 17 min. **Supersedes** the end-stop box printed this
    morning. Its gate waits on the Pi box's and the case base's bench (the gate's rule I).

## 2026-11-24: The insert verdict reopened: set with a glue gun, not an iron

Zach: "the inserts were made with a hot glue gun. that effected it, need to test with soldering iron". The insert plate's fails
(2026-11-22) tested the glue gun, not the inserts: the plan was an iron at about 220 C. The 11-22 verdict ("boxes stay on nuts") stands
for now, since nuts work; inserts are back on trial. Next: an iron test of the 4.0-4.4 wells, the ones the first try used up.

## 2026-11-22 (night, latest): Boxes print floor down, no pegs; the overnight plate

The PCA box "basically fused to the other part" (Zach): printed mouth down, its floor bridged over trees grown up inside it, and they
fused (my reading). `builds/twin/floor_down.py`: the PCA, ESP32 and pack boxes lose their pegs and print floor down, as the IMU cradle (passed,
screws alone) and the Pi box: nothing hangs inside, no support goes in. The screws locate the box now. The ESC boxes already printed the old
way (not yet reported). `tools/k2.py start --part a,b,c` gates every part on a mixed plate. Overnight (his "load it up"): Pi box and top,
the PCA box, the ESP32 box and top, one vented pack box and top, 5 h 5 min, 134 g; a second pack box didn't fit the plate. The Pi box waits
on one gate row: a photo of his Pi stack.

**Superseded the same night:** Zach chose "start without" the Pi box. With it off, a second vented pack box fit: the plate printed is the
PCA box, the ESP32 box and top, and two vented pack boxes and tops, 4 h 57 min, 135 g (predictions
`2026-11-22-overnight-pca-through+esp-through+pack-vent-box.md`). The Pi box still waits for the photo.

## 2026-11-22 (night, later): A brain box planner

Zach: "lets make the master graphic. A little program that we can use to see all of the parts we have with current design inside the
brain box, with different arrangements. After everything is printed we can work on sim and weight arrangement options."
`builds/twin/brain_planner.py` exports each box from its own generator (vented pack x2, ESC x2, PCA, Pi, ESP32, IMU cradle, the INA219
as a placeholder) into one page, "Brain Box Planner": drag on the floor, snap to its holes, quarter turns, overlaps and the 250 x 139.5
cap in red, a rough balance ball, named layouts saved to the page's database for later sim and weight work. Found on the way: on one
floor the boxes don't all fit the cap; the auto-packer places 6 of 9 (the PCA box, one ESC box and the IMU cradle left out). Their
footprints add to 87 % of the cap, so a second level or smaller boxes will be needed.

Zach: "need to be stackable". The planner stacks: a box rests on another's top when every one of its screw and peg spots lands on a free
5.1 hole in that top (the pack, ESC and PCA tops carry; the Pi and ESP32 tops don't, their plugs stand through them; the IMU cradle has
none). The auto-packer then places all 9 inside the cap, 3 stacked (the PCA box and the IMU cradle on one pack box, an ESC box on the
other), 103 tall at the highest. The nut under a top for a stacked box's screw was drawn for the pack box (pack_tall.py); the ESC and PCA
tops' room for it is not checked yet.

Two sessions wrote the planner's files at once on 11-22 (a fork's template overwrote the stacking one and was published by mistake;
restored the same evening). Zach split the work: the "Brain box" session owns the planner (`brain_planner*`), the fork owns the sim
(`sim/gauges/`, `pack_vent*`, `drop_fem`); the planner asks the sim session for any solve.

**Balance, and a quarter box** (Zach: "can it be organized to balance, just with what we have as a test ... couldnt you make a quarter
box. to offset weight"). `builds/twin/coin_box.py`: two wells of 18 US quarters (5.67 g each, 204 g full), on today's pattern, 43 min,
not printed. The planner's "Balanced" layout hill-climbs from the auto-packed one (moves, turns, stacks, swaps, the quarter box's place and
fill), keeping a move only if everything still fits: best of 40 runs, 0.1 mm from the cap's middle with 29 quarters (164 g) on an ESC box,
120 tall, 1270 g; without the quarters the searches stopped at 4-9 mm. All on listing weights and guesses (the packs at 250 g from Zeee's
listings): nothing is weighed, so the 0.1 is a test of the method, not the robot.

## 2026-11-22 (night): The ESP32 box; the IMU cradle on the new plate; the ESC boxes printed

The new PEI plate is on (Zach). The ESC boxes finished at 14:57; he moved on before the bench ("put the inu on for print and start drawing
the esp"), so their predictions read "not tested" until he reports. The IMU cradle printed first on the new plate (17:08, 9 min).

`builds/twin/esp_through.py` (K63) from his sheet (answers in `process/measure-sheets/2026-11-22-esp32-ina219-answers.json`) and photo. His
board is 54 x 26, not the listing's: the module nearly flush (1 over), 19 pins a row at 22.86, holes small and right in the corners (photo:
case B), so no screws through it. Pins up (his "no preference"; pins down has no edge to hold, the strips run to 0.3 of the edges): it lies
on its module and USB, plugs stand up through two slots in the top, a TPU clip presses the bare board between the rows. Two floor screws on a
diagonal, four pegs; end blocks for the top as the ESC box; a 13-wide USB window open at the top. No diamonds fit (14 tall in all). 41 min.

The cradle printed clean on the new plate (17:07-17:18). On the bench: "pretty much perfect no way its going any where"; screws, jumpers and the floor all
"yes ... that was your first one shot", the first part to pass on its first print. Zach: "stop using skirts to get it to stick this new bed is working well": the
queue (ESP32 40 min, PCA 1 h 20, pack 2 h 40) is resliced with no brim; `print-on-k2` notes it.

## 2026-11-22 (evening, later): IMU cradle; a Pi box draft; the ESP32/INA219 sheet

Three helpers ran in parallel (Zach: "Agents !"). The IMU holder (`builds/twin/imu_through.py`, K62) was drawn two ways; Zach: "cradles
fine i dont think anything is going to be stacked on that tiny thing". The board on four M2 x 6 through its own holes into 2.1 pilots on
pads clear of its solder stubs; the cradle on two M3 x 8 into nuts, no pegs (no free grid spot), printed mouth up since its bottom is
flat; no vents (it makes almost no heat). 9 min, queued. The ESP32/INA219 measuring sheet is out
(`process/measure-sheets/2026-11-22-esp32-ina219.html`); it flags the INA219's default 0x40 against the PCA9685's.

The Pi box: Zach said the 11-08 bottom "worked really well" and asked for "a quick redesign on what you think i would want ... Update it
to fit our new standards". `builds/twin/pi_through.py` (a first look, not gated): the Pi on the tested bored rings in a box on today's
pattern, three port windows open at the top, a GPIO slot in the top, 3.0 over the HAT for a clip, 36 diamonds. Waits on his look and
photos of the plugged-in stack.

**Redrawn the same evening** (Zach: "it looks like you compeltely missed the bottom section that we made previously. It was a good fit"):
the first draft had plain rings on a flat floor. The box is now his bored rpi5 base itself (`pi_box_base_bored.stl`, whose bottom 9 mm
is the 11-08 ring test), unchanged inside (checked: only the four floor pockets differ), with a 0.7 plate under it, four floor screws,
four posts flush to its inner wall faces, and a sunk-head top. No pegs: it prints floor down, as the ring test did. The base's mesh is
two watertight bodies meeting at z 28.5, so the joins run on manifold3d; OCC booleans on the 62k-triangle solid sewn from it gave wrong
volumes (a control cut read as untouched), so every check on the box runs on the manifold too. Located, not a fault: the Pi model's USB
housings touch the base's USB window edges by 0.1 (0.18 mm3), the window his Pi used.

## 2026-11-22 (evening): The PCA box screwed down; the Pi ring test

`builds/twin/pca_through.py` (K61), Zach's pick of the next box: the 11-10 PCA box's inside (75.5 x 30.5 round his case, the snap
ridges, four wire windows open at the top) on the pack box's hold, with six peg spots (four screws, two locating) and a top on four
M3 x 10 sunk into 8.5 corner posts. No diamond vents fit: the wall the windows leave carries the ridges or stands in front of the posts,
so the windows (about 3000 mm2) are the vents. His 11-11 call to fuse his case's base into the box isn't done: the box prints mouth
down, where the base's standoffs would hang. Box and top 1 h 21 min, queued behind the ESC boxes.

The Pi box: Zach, "pi box print failed i think. that was a couple weeks ago", then: "the literal print failed for that, its also really
out of date as for now based on what i saw last". So the 11-09 sleeve print itself failed on the printer (the log says completed; about
half its plastic was tree support filling the tube), and the friction-peg sleeve design is retired. The Pi box is redrawn from scratch on
today's pattern once his stack is photographed and its exits measured.

## 2026-11-22 (later still): Sunk heads on the tops; top screws stay in plastic; the vented pack box

Zach asked for "slots for the screws to go in at the top" (his pick: head pockets) and "a place for some heated inserts". Asked whether
inserts are weaker than screws in plastic: good ones aren't (about the same pull-out, better torque and reuse), but cheap ones can be worse
(Hackaday 2019), and his 4 mm inserts broke loose by hand on the insert plate. His condition ("If not then continue with the heated insert
plan") isn't met for these inserts, and he'd said "lets run it in the plastic for now": top screws stay in 3.1 pilots; inserts wait for a
standard M3 x 5.7 insert (4.0 hole, 1.8 of wall).

Every top from here sinks its screw heads: 6.4 x 1.9 pockets, the M3 x 10 head 0.25 under the face, 8.9 of thread (was 9.0 with the
M3 x 12). The pockets need 1.0 of wall, so the screws move in and their blocks grow: the ESC box's end blocks 6.2 -> 7.25 (59.5 long), the
pack box's corner posts 6.2 -> 8.5 (43.5 wide). The ESC print running since 12:33 has the first top and stays as a fit test.

The second pack box is the vented one (`builds/twin/pack_vent_box.py`, K57): the tall box with the sim's least-loaded 75 % of windows
(138; weakest landing 46 g against 49 solid), the bigger posts and a new top; his 11-15 top no longer fits it. Box and top 2 h 43 min. It
waits on the ESC bench (one open print at a time). Supersedes the solid tall box (`pack_tall.py`, not printed).

## 2026-11-22 (later): The ESC boxes screwed down

First of the boxes for the parts on hand (Zach: "Yes, ESC boxes"). `builds/twin/esc_through.py` keeps the 11-10 box's inside
(45.0 x 24.5, the lead window, the ridges) and the spring stack's 3.0 of clip room, and takes the pack box's hold: four M3 x 8 down
through the corner peg spots into nuts under the floor, the two middle pegs left to locate. The box floor goes 2.0 -> 3.7 for the head
pockets, which print on supports (no skins). The top screws down with four M3 x 12 into blocks across the box's ends, not posts on its
sides, so the finned face and its window stay clear and the box stays 28.5 wide (57.4 long, 43.7 tall with the top). Two boxes and two
tops: 2 h 9 min, 47 g. **Heat vents** (Zach: "heat vents should be going on the parts please", "we should have a good idea from our
simulations what a decent heat vent is going to be like"): the vented pack box's diamonds as its sim settled them (10 pitch, 7 across, corner
up, 2.1 struts, 2.5 off the floor and corners), every site open, 34 in all: the back wall, under the lead window, both ends clear of the
top's pilots. Not re-solved: the ESC is far lighter than the 300 g pack that lost 16 % with every window open. Vents go on every box from
here. Supersedes, for the ESCs: `partbox_esc_box`/`partbox_esc_top` and the spring stack's ESC box (printed, kept).

## 2026-11-22: Bar tests tabled; box every part on hand; heat-set inserts on trial

Zach: "lets table these tests for now for the layer adhesion breaking. We should just start getting all the boxes printed for the
parts we have today, and just make some movement on the damn thing. The design of the box for the batteries has probably told us
enough about how we need to accomplish this." The six 220 C bars printed on 11-21 and are kept unbroken; the cold bars and the
thread ladder are not printed (predictions scored as tabled). The FEM keeps its flat 25 MPa guess.

The pack box's pattern carries to the other boxes: a calipered slide fit, M3 screws down through the box's own peg spots into the
floor's 5.1 holes, open head pockets on supports (no skins), the top screwed at its corners. A box's screw only passes through it,
so nuts or inserts change the floor piece, not the box.

Heat-set inserts: the 300 M3*4*5 that came on 11-21 "fit into the size of the peg holes pretty well". He is pressing a few in
himself and will report; "this is probably the new meta if it works well". Pressed into a 5.1 peg hole, one was "slightly too
large", so the insert plate (`builds/twin/insert_plate.py`, K59) tests wells 4.0-5.1 and pulls an insert against a nut under a 2.6
tab. The floor's 5.1 holes stay: an insert's own hole goes in the box. Washers under the nut (more plastic under the squeeze)
were raised and dropped: "most of those get outdone by a strong twist of my wrist. Lets stick with our current idea."

**Result, same day: nuts stay.** Every well needed the heat; the first three he tried "were breakable by my hand", and the "nut was
better". His call: "Lets stick with that, im not ruling out a washer under the nut in the future but i dont have one now and we can
procede without it for the time being." The inserts are off the boxes; the bigger wells weren't pulled.

## 2026-11-20 (afternoon): Vented pack box, and the stress sim off the GPU

Zach asked for the tall box opened up to let heat out, support-free, and its strength checked "as a screwed in part into a larger
thing with the force going on to the larger shape". `builds/twin/pack_vent.py` cuts 45° diamond windows (no supports) in the long
walls and opens the least-loaded first (soft kill). The hold model clamps the four screw heads, holds the two pegs sideways, lets the
floor piece push but not pull, and throws the 300 g pack (a guess) at each face. Weakest landing: solid 49 g, 75 % of windows (31 % of
the long walls) 46 g, all windows 41 g, where a side hit cracks the wall through its windows. Up to 75 % the end wall by the lead slot
limits it, not the windows. 75 % is proposed, not chosen: 53 g against 60, 2 h 21 min against 1 h 53. The slit control's first
version wanted both side hits weaker; the hit on the other wall rightly read the same, so the check was rewritten (slit wall weaker,
other wall the same). Not printed. The floor piece is taken as rigid, though it is what cracked on the bench.

A rerun on the GPU crashed the PC (`process/lessons/2026-11-20-a-gpu-solve-can-take-the-pc-down.md`). The solve now runs on the CPU, and
pyamg is on trial as its solver (`research/existing-tools/README.md`, the survey Zach asked for the same day).

The overnight CPU run (`builds/twin/pack_vent_run.py`, log in `out/pack_vent_run.log`): pyamg matched the morning's GPU numbers on all
six cases of the solid box (worst 0.00 %), so it is the solver for this model now. The slit control passed: 66 -> 17 g with the pack on
the slit wall, 66 -> 64 g on the other. Page: "Pack Box Vent" (https://claude.ai/artifact/CgcUZrU5nc23WfBXffFow6). The 0.6 mm repeat
was broken by its own load: the push missed the wall's face at that grid (check_failures C29). Fixed with the 0.75 numbers unchanged;
the repeat (`pack_vent_run06.py`, the solid's two sides as its control) was killed by a Windows Update restart at 23:29 before it
saved anything; Zach: rerun it "Later" (2026-11-21).

Zach, 2026-11-21, on what the bench can test: in the robot the box sits inside the body, held by the floor piece, so nothing but its
mounts ever touches it. A drop or kick on the bench where the ground hits the box is a different load from the sim's; it still counts
if the box breaks where predicted. Testing the floor plate with force put into the plate is a separate test. The page's limits and
bench text now say so. Every run hit the 400-step CG cap on some
pass; the 0.75 parity says the final answers converged, and the rerun logs each case's last solve.

## 2026-11-20: A taller pack box in place of thin clips

Zach reversed the thin clips before they printed. A taller box "give[s] more room for the nut to sit under the head there for stacked
parts", and "the tpu standoffs we have today gives enough room for them i think. It would be good to maybe find a screw that fits this
perfectly". His M3 nuts measure 2.1-2.3 tall. `builds/twin/pack_tall.py` raises the 11-15 box's rim 1.3, to 53.7, which leaves 2.6 over
the pack: today's clips (2.1 solid, 3.0 free) clear by 0.5 and press about 0.4, and the top's 1.5 ring clears by 1.1. The 11-15 ring
had pressed the pack's edges by 0.2. The snap ridges are dropped, because they would meet the ring. The screw is his M3 x 8: a part
stacked on this box needs 2.7 of floor under its heads, so the screw ends flush with the nut, 0.3 over the pack. His other call: "Tree
supports" for the four head pockets, in place of skins. The slicer supports the whole floor bridge, about 9 g of trees. His printed top,
floor piece, screws and nuts are reused. Supersedes the 11-15 box and the thin-clip strip (**superseded**, not printed).

## 2026-11-15 (evening, later): Thin clips under the pack top (**superseded 2026-11-20**: not printed)

Zach's caliper (`process/measure-sheets/2026-11-15-clip-gap.html`): 1.3 from the rim down to the pack (drawn 3.0; the pack
stands about 1.7 over his model's 45.7). The old clip's printed solid part is 2.1, so it jammed 0.8 and bowed the top. Asked to
choose between thinner clips and a box 1.7 taller, he said "Thinner clips". `builds/twin/pack_clips.py` keeps the prongs, drops the solid
part to 0.8 and uses 0.8 blades at 45°. One TPU strip carries three free heights, 1.8, 2.0 and 2.2. It supersedes the spring stack's
clip under this box's top. Every other box script still draws the pack 45.7 tall.

## 2026-11-15 (evening): The through-peg pack box holds; no more sacrificial skins

Zach's bench: the pack slides in by hand at 138 inside, "essentially perfect", with no rattle upside down. The four M3 screws
through the end peg spots into nuts won't budge, and four is plenty on the bottom. His call: **no sacrificial skins in future**.
He had to punch the pocket skins out with an Allen key, so a pocket stays open, with supports where it hangs. The TPU clips are
far too tall and bend the top (L30, open). The floor piece cracked in the drops, but it was his old, already-cracked plate.
Scored: `process/checks/predictions/2026-11-15-pack-through.md`.

## 2026-11-15 (night): The check library's first audit; checks relabelled

Zach asked when the auditor last ran: never, since the library began on 10-24. Its first run (the `auditor` agent) found the
audit script sound (its control flags 7 of 7), forces as the faults the checks keep missing, no planted fault added since
10-13, and the gate passing the 140 pack box on "139 (140?)" logged as a caliper reading. Zach: "relabel". 43 rows of
`process/checks/registry.csv` moved, each with its reason in its notes: the four replaced pack-box designs superseded, the
screw-pad test retired, the friction-peg box check broken (L18), the spring stack's on watch (L30), and the 36 camera-head,
chassis-v2 and drop-sim checks dormant. No check is active now. The gate refuses the five superseded or retired parts and
still passes the through-peg box. Review doc: "Check Labels Review". Still his call: a checking rule for forces, and the
audit's bookkeeping fixes.


The same night, his OK on the audit's other two calls ("all three of those rules provided seem pretty useful"):
- **Rules** (CLAUDE.md Checking rules, design-part section 3): name the load on every joint, since a geometric pass says
  nothing about force; hole sizes from the screw plate's tested fits; a real part's model is checked only for what it
  carries; for a fit under 0.5 a side his caliper wins and a hedged reading is an estimate; every hole keeps its wall
  (his addition: only 3 of 10 brain-box scripts with holes ran `hole_walls.walls()`).
- **Bookkeeping:** K47-K54 runners rewritten as `path::function` (the audit now reads 0 BLOCK); the audit flags any
  escape past a passing check with no check-failure row (16 surfaced; C24-C27 written for L18, L25, L29, L30; the 12
  older ones stay flagged); the print gate counts a trusted number with "?" as an estimate (reason C; it now catches
  the pack stack's "139 (140?)"); print-on-k2 asks whether the plate was washed. Controls: the audit 9 of 9, the gate
  every planted fault, the tests pass.
- **Asked, not decided:** a library of features (a hole, a peg, a cut) that carry their own checks and their own
  planted faults, so every part gets them; and a gate that requires a part's checks to catch its planted faults.
## 2026-11-15 (evening): An umbrella layout; scripts find the repo root by looking

Zach's rule: "Top level folders should encapsulate multiple ideas, it makes it easier on both of us and others." He moved the
folders by hand that morning; the move broke every script (`tools/config.py` exits on import) and left the third-party files
unignored, so it was put back the same day and planned instead (`docs/reorg-2026-11/PLAN.md`). His three calls: `process/` is all
of how the work is done (`checks/`, plus `decisions.md`, `lessons/`, `audit/`, `timeline/` and `measure-sheets/` out of `docs/`);
`twin/` goes to `builds/` whole, because it is the parts he prints; `reference/` stays at the top level. The root goes from 13
folders to 7. Phase 1 is done and nothing has moved: 120 lines that found `tools/` by counting folders now walk up until they see
`tools/config.py`, and every folder another folder reaches into has a name there. It turned up that the import order had hung on
how a script spelled `tools/` (`gauges/` and `tools/` both have an `export.py`); `config.py` now always puts its three folders
first. Proof: the head-v2 hand-off and the six gate parts rebuild byte for byte, the regression and the gate verdicts are the same,
and all 225 guarded scripts load the same files as before.

Phase 2, the same evening, at his word ("Yes, move them"): the folders moved with `git mv`, and the old paths in live files
were rewritten by `docs/reorg-2026-11/proof/pathmap.py` (942 in 203 files). The dated records, this one included, keep the
paths they were written with, and `PLAN.md`'s table maps them. The same checks read the same at the new paths. An empty
`oneclick/` stays at the root until Windows lets it go.

## 2026-11-15 (afternoon, later): Screws through the end peg spots; the pack box 138 inside

Zach: "a hole straight through the middle of the peg into the floor. if it completely removes the peg its fine ... try to find an
optimal placement". `twin/pack_through.py` ranks every 2, 3 and 4 of the 10 peg spots by the worst screw pull in each landing: four at
the end pegs (±60, both rows) win, and the other six pegs stay, two locating 62 apart. In the stress solver the box cracks at 183 g
upside down, 69 g side, 48 g end, against the corner plates' 143 / 60 / 48. Two screws drop the upside-down number to 113 or 75. The
head sinks in a pocket, so the box floor goes 3.7; mouth down, each pocket is sealed by two 0.2 skins (K51 found the open pockets
leave bridge lines ending in air). Nut, not a thread in the floor: the screw pad test showed PLA threads lose their clamp with each
use and let the coupon turn, and a nut stopped both. Inside length 138, Zach's word ("ive done this before and can somewhat eyeball
these things"); his 11-14 caliper read the pack 139 (140?), so #1 may come out tight.

## 2026-11-15 (afternoon): No new print while an old print's question is open; the corner-plate box not printed

Zach: "A new gate should exist to ensure that before we move on we answer questions about the print, or why it was not
assembled/printed." The print gate (K46) gains reason I: it blocks any start while any predictions file but this print's own has a
row with no result, "not reported", "open", or a bare "not tested". A row is answered by a result, or by "not printed: why",
"not assembled: why", "not tested: why", "carried into ...", or "waived by Zach: ...". `checks/print_gate.py --open` lists them.
The first run found 21 open, 8 of them the corner-plate box's.

The corner-plate box (`twin/pack_corners.py`) is not printed: the drop sim cracks its plate roots at 27-60 g of landing. Zach asked
for the screws through the box's own peg spots instead (`twin/pack_through.py`: four M3 x 8 at the end pegs, nuts under the floor;
not yet shown or printed). He has no M3 washers, so the nut bears on 0.2 of floor per flat, the weak point.

## 2026-11-15 (late morning): The floor is a spec; boxes screw down at corner plates with nuts under it

Zach: the screw pads and their 6.3 holes "break the modular floor design as well", a thing "going wrong pretty frequently". A check
now reads every design against the floor's spec (2.6 plate, 5.1 holes every 15 mm; `twin/modular_floor.py`, K52): the 11-14 rig,
the screwed box and the strap patch all fail it. His fix: "make the corners of the bottom of boxes ... a place for one of your
square plates. put a nut under the floor and screw it in" (his photo: an M3 and nut seat on a standard hole). `twin/pack_corners.py`:
a 3.0 plate at each bottom corner over the nearest grid hole outside, M3 x 10 down into a nut; the box prints mouth up, so nothing
hangs and supports stay off; the pegs go, the screws locate. Supersedes the screwed box (above, "Support what hangs": its supports
question is moot). Open: the 159 x 54 footprint, his OK.

## 2026-11-15 (morning): Support what hangs

The screw pad test's rings drooped into their holes (L28). Zach: "you must use supports for sections like this." Supports are now
on for the pad test and the screwed box's plates. `tools/orca.py` refuses supports off over an overhang (`tools/overhangs.py`,
K51) unless he gives his word. This narrows the set-6 rule ("nothing may need support inside a bore or a pocket"): a hole open to
the bed takes a support he pushes out; a closed bore still doesn't. Cost on the screwed box: Orca fills the box with tree support,
2 h 12 min and 71 g against 1 h 39 min and 60 g. Open: supports, or turn the floor screws so they go in from under the floor and
the box has nothing hanging (his call).

## 2026-11-14 (late night): Boxes screwed down; the rig loses its posts

Zach's calls tonight, in order: the brain box's lid can't press boxes of different heights, so each box holds itself; straps were
weighed (a slot-and-lane floor patch drawn, `twin/strap_patch.py`, not printed) and set aside for "what about the inside of the peg having
a lip a screw could be put through"; "test with what we have now today" (the screw pad test, `twin/screw_pad_test.py`, printed); "for
the new ones lets please try to have a screw hole on the corners of the normal lid"; and after one drop snapped a rig post at its root
(L27), "drop the posts". The next rig is a floor strip with the box screwed to it and its top screwed to the box. **Supersedes** the
11-11 rig (posts and a screwed lid over TPU clips) and 11-09's "the lid holds" for the pack stack.

Bench, same night: the 140 box fits the pack and its leads; the rig lid's M3 x 12 screws "fit quite well"; the lid's corner holes broke
out at its R6 corners (L26, new check K49 hole walls, on Zach's ask "a hole should not be broken by chafer or other cuts").

## 2026-11-14 (night): Most of the layouts' boxes have nothing pressing them

Zach: "the lids have to essentially be held on by pressure right. so in the brain box graphic there are a lot of lids that arent
covered by anything per the design." Right: the holders are held by pegs sideways and the brain box's lid from above, through stacks
of box tops and TPU clips, and the three options were drawn with one flat lid over boxes of different heights. New check
`brain_box_options.loose()` (a box is pressed if what sits on it, or the lid, is within the clip's 3.0, and that is pressed; control:
option 1's PCA box 5 mm shorter reads loose). Unpressed: option 1, 4 of 12 (the Pi box, regulator, INA219: 21 under the lid; IMU 28);
option 2, 9 of 12; option 3, all 12 (its deck isn't fastened to anything). The pack box shortened to his caliper, 140 (L25), the
same night; box plate printed, rig printing.

## 2026-11-14 (evening): A print gate on real measurements; the process audited against the paper; a timeline page

Zach asked for a pass over the recent work against the paper, and then: "we need to gate it to ENSURE that the right things are
measured before we go to a print. One of the bigger issues we are having is that i am not giving you enough information to make
prints that fit reality ... gate prints on real measurements if they require them."

- **The audit** (`docs/audit/2026-11-14-process-audit.md`): the brain box prints follow the paper's cheap half (a control on
  every check, predictions on disk, the ledger) and not the half that makes a check trustworthy (predictions committed before
  the print, a judge outside the designer, a gate). Each fault from L18 to L24 got a lesson; two got a runnable check. One kind
  of fault, a part drawn from something other than the real thing, has come back six times with its lesson already written.
- **The print gate** (`checks/print_gate.py`, K46; R11 in `checks/README.md`). `tools/k2.py start` now needs `--part` and refuses
  a BLOCKED part. A part's manifest (`checks/measures/<part>.csv`) lists every number and fact it rests on with its source. A
  number the fit hangs on must be his caliper, his model, a tested fit or his word; a photo, a listing, his "about" or a guess
  blocks unless he waives the row in his own words. Every real part is asked four things whether or not the model shows them:
  its outline, where its leads leave, what stands proud, which way round it goes. A photo must have been looked at, the
  predictions written and unscored, the check registered. It fails closed. Control: a clean part and a waived row pass, and 17
  planted faults each block.
- **Its first real run blocked the pack stack**, whose box plate was already printing: which corner the leads are on was read
  off his photo and never confirmed. The rig plate stays blocked until he looks or waives it.
- **Known weak point:** the designer writes the manifest and marks which rows the fit hangs on. The gate prints every unmeasured
  row it lets through, for Zach to overrule. The adversary agent still hasn't run on a twin part.
- **The timeline** (`tools/timeline.py`, `docs/timeline/`, artifact "Scorpion Timeline"): every published page one click away,
  grouped by area, and a dated feed of decisions (this file, each entry readable in place), workflow changes
  (`docs/timeline/workflow.csv`) and findings (the two ledgers). A new page gets a row in `docs/timeline/graphics.csv`.
- **Asked, not answered yet:** whether photos he sends may be kept in the repo (it's public); whether a predictions-only commit
  may go in before each print without asking; what else the timeline should carry.

## 2026-11-14 (later): The pack's leads leave at a corner; measurement sheets

Zach, with a photo of the pack's lead end: "looks like the bottom wall would cover the cord out for this". It did, and more: the
pack box's lead window was 18 wide, centred, from 10 mm up, but both leads leave through notches at one corner, open to the side
face. His caliper, off a sheet drawn from the photo (`docs/measure-sheets/2026-11-14-pack-end.html`, artifact "Pack End
Measurements"): main notch 8 wide, 5 to 16 down from the top; balance notch 5 wide, 5 to 11 up from the bottom; no end cap
standing proud; the main pair 9 across; straight run before a bend about 10 (main) and 5 (balance), both "maybe"; balance plug
25 long, 9 wide, 12 tall (for the charge port).
- **`pack_stack.py`:** each end of the pack box has a slot at one corner, 9 in from the side face (the notch + 1), open at the top
  and down to 2 over the bottom; on opposite corners (+y at +x, -y at -x), so the pack goes in either end first with its main lead
  up. Which corner is read off the photo (main lead up, notches on the right), not measured: if it only fits one way round, that's
  the reading to check. The rig's posts lose their end leg at those two corners, where it stood 2 mm in front of the main lead.
  Checks pass; controls: the old window covers the balance lead (57.9 mm3) and part of the main one, the old leg blocks the main
  lead, and the pack still meets an end wall 0.3 along. Plates: box + top 1 h 20 min, 55 g; rig 1 h 23 min, 45 g. **Supersedes**
  the 11-11 plate (both the box and the rig). part_boxes.py's pack box and brain_box.py keep the old window until they're next used.
- **Bed grip on the long plates** (Zach: corners warping on the 11-11 plate). Re-sliced with a 60 C bed (was 50), an 8 mm brim
  (was 5), a 225 C first layer at 35 mm/s, and no fan for the first 3 layers: box + top 1 h 22 min, rig 1 h 24 min. His old plate
  passed 10 % flat ("10% works"), then was cancelled for these. Box + top started on his word ("beds clear"); the rig waits. If they
  print flat, these go into `print-on-k2` as the settings for long flat parts.
- **Logged through the check library** (Zach: "follow the process for our printing skill and the checks please note the found
  issue, with its cause"). L23, the lead blockage. Its cause: the pack model has no leads, so the window was a guess, and its
  check tested the guess, not the leads; C20 records the false pass. L24, the corner lift: long flat footprints on a 50 C bed
  with the fan at full from layer 2, and the plate's cleanliness, not yet told apart. The pack stack's checks were never
  registered: now K44, fixed with the old window as a control. K45 (lead exits measured) is proposed by the rule of two,
  after the ESC frame's squashed lead (11-08). The 11-11 predictions are scored as superseded. Today's are in
  `checks/predictions/2026-11-14-pack-corner-slots.md`, written after the start: R5 slipped, and so did the filament half of
  the bed question. `print-on-k2` now asks for both, and carries the grip settings as untested.
- **Measurement sheets go into the design process** (Zach: "these sheets are very useful put them in our design process for
  measuring parts"): `design-part` step 1.4.

## 2026-11-14: The brain box packed three ways, with its centre of gravity

Zach asked to see "the full brain box, with the components inside, maybe a couple packing options and a little sphere for the
position of the center of gravity". `twin/brain_box_options.py`, artifact "Brain Box Options": today's parts in the plain 250 x
139.5 box, each holder drawn as its outline, checked for clashes with a control. Option 1 is brain_box.py's 11-08 layout, and
options 2 and 3 are grid_layouts' D and C redrawn round today's boxes. CoG over the box's underside, with the holders and the
printed box counted: 1 (packs on the walls) 32.1 mm up, 9.6 mm ahead of the middle; 2 (packs down the middle) 29.6 up, 0.5 off;
3 (packs flat, deck over) 36.2 up, with a box 32 mm taller. The parts alone read 27.5 / 26.3 / 26.3 mm up. So option 3's lower
packs are cancelled by the Pi riding on the deck. Nothing decided; the layouts are still on hold behind the holders (11-08).

## 2026-11-11 (late): The screw plate read: M3 3.1 tap, 3.5 pass; M2 2.1 tap, 2.5 pass

Zach, once "tap" was explained (the screw cuts its own thread in the hole): "m3 tap fits only 3.1, m2 tap fits only 2.3 and
2.1, m2 passes at 2.5, m3 passes at 3.5". His first reading of the pass rows ("M3 passes 3.1 and 3.3 others are too big",
M2 2.1 and 2.3) came before the explanation and is superseded. **Every M3 tap hole drawn so far (2.5) was too tight**, which
is the walled bay's "biggest issue" (L22). The sizes hold for vertical holes in normal PLA; `print-on-k2` section 5 carries
them. Old generators (the head's `pan_coil_b`, `tree_parts`, `walled_bay`) keep their old numbers until they're next printed.
Next plate: bigger or raised labels ("its hard to read them when printed").

## 2026-11-11 (night, later): The pack stack: no walls

Zach: "no walls feels right to me too". The floor stays a plain pegged plate and nothing is fused to it or to a box below.
Charging: the pack has "a seperate little plug for the charging" (its balance lead); a JST balance extension "seems fine",
and "for now i dont mind just unscrewing it to charge it". So no charge port yet; its slot waits on his caliper of the plug.

`twin/pack_stack.py`, artifact "Pack Stack": part_boxes.py's pack box on the spring stack's joint (two 4.6 locating pegs,
4.0 backups, 5.1 holes), its rim lowered to 50.7 so the clips get the ESC box's 3.0 of room; two TPU clips under the top
(x ±45) and two on it (x ±15); no side windows, since the box prints mouth down and they'd be 54 mm bridges. A bench rig
(floor strip, rounded corners after the bay's patch broke at one, four corner posts 2.0 off the box, a lid on four M3 × 12)
tests the pegs alone: a box found against a post means the pegs failed. Checks pass with controls. Plates: box + top
1 h 21 min, 54 g (can print now); rig 1 h 25 min, 46 g (its screw holes wait on the screw plate). Predictions in
`checks/predictions/2026-11-11-pack-stack.md`. **After the screw plate:** the rig's holes set to 3.1 tap and 3.5 pass, its
posts 6.2 thick (1.55 of wall); the screw check now reads plastic all round each tap hole, since a printed hole comes out
under its drawn size. Zach: "its good to print now queue it up". One plate, all four pieces: 2 h 45 min, 102 g, started on his word ("Bed clear, start").

## 2026-11-11 (night): The walled bay on the bench; the screw plate

**The bay** (Zach): "it lasted 5 drops and one pretty hard kick, broke some of the plastic on the coner of the plate, and the
pca9865's top slid off a bit but it was still contained in its box ... The stack didnt move at all, so that portion is solid."
Walls fix L20's sideways slide (K43's need is real; the walls answer it). He then corrected it: "a corner for the actual floor
broke the actual box was fine", so the break was the loose patch's own corner, not at a post. Scored in
`checks/predictions/2026-11-11-walled-bay.md`: the stack and the posts held (hits); the screws missed.

**Screw holes** (Zach): "The biggest issue is the screw holes. We have done a lot of printing and i should have given this
feedback earlier but these holes most of the time dont fit the screw type that you plan." Every part so far drew M3 at a
2.5 tapping hole and a 3.4 clearance hole, never tested on the K2. His fix: "print me a screw plate with portions for m2 and
m3 screws with small variations in size that are labled". `twin/screw_plate.py`, artifact "Screw Plate": four rows, holes
through, engraved sizes in 0.2 steps (M3 tap 2.3-3.1 in 10 mm, M2 tap 1.5-2.3 in 6, M3 pass 3.1-3.9 and M2 pass 2.1-2.9 in 3).
Sliced normal PLA, no supports: 35 min, 14 g. Started on his word ("beds clear looks good"). Until it's read, every screw
hole is a guess.

**His design calls, for the next revision:**
- **The PCA tray goes into the PCA box:** "lay the part as a part of the box not a seperate one, the bottom portion where the
  pca sits in. That part is essentially fused in with the fit it gives anyways at this point."
- **Corner columns belong to the biggest box, not the floor:** "the legs or corners ... are fused to the box [floor]. This means
  that a floor thats supposed to be modular is not limited when we want to stack ... if we want stacking parts we can put the
  larger parts on the bottom and fuse the corner columns to that part instead of the floor part in the future." The floor
  stays a plain pegged plate; the bottom (largest) box carries the walls for what stacks on it. **Then, the same evening:**
  "maybe fusing to the bottom piece is a bad move … stacking would be nice but idk if its the best solution." Open.

**The packs** (Zach): "we have a model of the batteries thats been calipered in the past and worked find and use that model."
That's `chassis-v1/from_fusion/TEST-PRINT-2_Configuration 1_LeftBattery.stl`, a plain box 141 x 45.7 x 26 with no leads. The
twin's "not calipered" notes on it were wrong. **Charging:** "packs should be able to be charged in place, id prefer us being
able to maybe buy a little extension that can go to some kind of mount hole for charging maybe." So the pack box has a charge
port: an extension lead's plug held in a hole in a wall you can reach with the lid on.

## 2026-11-11 (evening): The walled bay, in place of the hoop

Zach's pick for the next print: "Walled bay". `twin/walled_bay.py`, artifact "Walled Bay": his floor patch reprinted with an
L-shaped post at each corner of the PCA box (0.4\* off its faces, 5.8\* thick, legs 12\*), the middle of every side open for
wires, and a 3 mm lid on the posts at the hoop's top-bar height (the same 0.75 squeeze), held by four M3 × 12 (Zach: "I have
M3x12's use that") in 2.5\* pilots, 9 mm into bare PLA. The boxes, tops and clips are reused. Checks, all with controls: the
posts clear every piece and every piece comes down between them in order; the pegs (0.25 of room) locate before a post
(0.4); the ESC's lead window and the PCA's ends stay open; the lid squeezes the clip 0.75; the screws thread 9.0 with 1.65
of wall. Registered as part of K38's scope; predictions in `checks/predictions/2026-11-11-walled-bay.md`. Sliced together,
draft, no supports, 5 mm brim: 1 h 35 min, 50 g. Uploaded as `walled_bay_orca_PLA_1h35m.gcode` and started on his word ("Bed clear, start").

## 2026-11-11 (later): The TPU clips on the bench; one design workflow

**The clips** (Zach): "tpu print went well. I noticed that the little square parts lock into the top very well. The part is
quite solid when assembled. It survived about 5 drops, then i kicked it kinda hard across the floor. Under enough force it
will slide to the left or right across the belt thing and this could maybe lead to it falling out."
- **Held:** the first TPU print from `tools/orca.py --material TPU` printed well; the prongs (3.0 x 4.6 in a 5.1 hole) lock
  in; the stack survives about 5 drops.
- **Not reported:** the grams per blade (the scale test), and which blade was in.
- **New:** a hard kick slides the stack sideways along the hoop. The hoop has no end stops, so along it only the clip's
  friction holds; in the robot the floor is fixed and neighbours and walls stand there. His reading: "the boxes well end
  up benefiting from sitting on a wall. That or we design wider boxes, but these fit well. Some of this error is in part to
  the belt moving a lot more then a box would." So: what stops a stack sideways is now an open requirement.
- **TPU is done for now:** 12 clips printed, 2 in use. PLA goes back on.

**One workflow** (Zach: "theres two methods for a workflow for designing prints. One has been added in skills and one is
chasis-v2 checks ... the two dont really talk about eachother ... Lets consolidate this into one thing"). The second one is
the check library in `checks/` (draft 1, 2026-10-24: registry, agents, predictions, ledger). Found: nothing since 10-24 had
used it. No twin part had a registry row, `checks/predictions/` didn't exist, and the findings ledger stopped at L17
(10-17). Consolidated: the `design-part` skill is the one workflow, and each of its steps reads or writes the library.
`checks/README.md` is the library's reference. The twin checks got registry rows (K38-K42, legacy), the sideways stop a
proposed row (K43), today's spring stack results are ledger rows L18-L20, and its predictions are the first file in
`checks/predictions/`, scored. The ledger's gap from 10-17 to 11-09 isn't backfilled.

## 2026-11-11: The spring stack's clips, in TPU

Zach: "alright lets try the tpu". The PLA plate finished overnight.
- **The PLA stack goes together** (Zach, once he'd seen how the hoop goes on: "the whole thing fits"). His bench, on both ESC
  boxes, the PCA box and the hoop:
  - the boxes drop onto the patch with **"no force, slightly loose"**;
  - seated, they move sideways **"about 1-3/10 mm"** (drawn: 0.25 of room a side on the two 4.6 locating pegs in 5.1 holes,
    so up to 0.5 end to end; the checks slid 0.26 before a peg touched);
  - **both ESCs go into both boxes** ("both work"). The first box plates had an ESC top "a tax too tight"; the pad it hit is
    gone.
  - the PCA box's two peg sizes surprised him ("has both sizes on it. kinda works though. they definitely dont stick but
    thats by design i assume"). It is by design: two 4.6 pegs locate, two 4.0 stand clear, and nothing grips with the lid
    off (his call, 2026-11-09). The pictures hadn't said why the pegs differ.
  So the two-peg joint is tested on these three boxes: 4.6 locating and 4.0 backup pegs in 5.1 holes, PLA, draft settings.
  The noise screen had said 94 % and 88 % would go together at 0.10 mm of error; all of them did. The other boxes (pack, Pi,
  ESP32) still carry friction pegs. The hold (the TPU clips) is still printing.
- **The hoop wasn't explained** (Zach: "theres no stubs or a place to take them on it", so he couldn't say what the plate
  showed). It has none by design: it's a belt that slides along the stack, round the floor patch too, and only the top clip's
  squeeze holds it; with no clip it hangs 3 mm loose. The plate's picture said "slide the hoop on" and no more. Now drawn:
  `twin/out/hoop_how.png`. How the real lid fastens is still not designed.
- **Two skills carry the lessons now** (Zach: show "a model visual of the print before we go to the printer"; "update the
  print skill with things that we have found from the log and decisions"; "formalize a design skill with lessons learned").
  `print-on-k2` requires a 3D model view before any upload or bed question, and gained section 5: the fits that have been on
  the bench with what each was tested on, how to shape a part for the printer, and what to do before a plate. The new
  `design-part` skill is the order of work for a part, with the failure behind each step. Both were collected from this log,
  `docs/lessons/` and CLAUDE.md, and each line was checked back against its entry; CLAUDE.md points at the new skill.
- **The strip is twelve clips now**, four of each blade (0.8, 1.2, 1.6), up from six: a stack with two ESCs takes three clips of
  the blade he picks, and the filament swap is the costly part. `spring_stack.py`'s checks rerun: all pass, with controls.
- **First TPU slice from here.** `tools/orca.py --material TPU` loads Creality's Generic TPU preset for the K2 Pro (230 then
  220 C, bed 40 C, 2 mm3/s, retraction 1.2) and runs the start's purge line at that flow; the PLA start pushed it at about
  10 mm3/s. The PLA path renders as before. Sliced with four walls (solid), no supports, no brim: 38 min, 3.9 g. Read back
  from the G-code: peak flow 2.00 mm3/s. Uploaded as `spring_clips_orca_TPU_38m.gcode` and started on his word ("Bed clear,
  start"); picture `twin/out/spring_clips.png`.
- **The scale test changed.** A clip alone on a scale stands on its prongs and its thin floor bends, not the blades. So: the
  stack on the scale, zeroed, and the upper clip pressed flat with a ruler.
- **Predictions, before the print** (TPU stiffness guessed at 40 MPa, so half to double): pressed flat, about 420 g (0.8),
  870 g (1.2), 1370 g (1.6). The prongs (3.0 x 4.6 in a 5.1 hole) go in by hand and stay in when the top is turned over.
  The 1.2 blade stops the rattle under the hoop.

## 2026-11-10: After the review: a mule first; the spring stack's PLA parts queued

Zach asked for a whole-project review (`docs/audit/2026-11-10-fable-review.md`), then, on its proposals:
- **A mule first** (his words: "i was planning on building a simple shape first like a mule. we also have the square control box
  thats been used in ever test ... so id use that or t3"). The mule's shape is the gauges' plain box or T3: **not chosen yet**. Not
  drawn. The review's case for the box: the sim has read it every run, so every gauge already has a prediction to check.
- **"youre right bench hours are limited."**
- **The spring stack's PLA parts, queued** ("queue up a longer print for the redesigns pla parts only. show me a graphic first"). One
  draft plate: two ESC boxes and two ESC tops (he has two ESCs, and swapping them shows whether a tight fit follows the ESC or the
  box), the PCA box and the hoop. 1 h 41 min, 61 g, no supports, 5 mm brim. `spring_stack.py`'s checks were rerun first: all pass,
  with controls. Uploaded as `spring_plate_orca_PLA_1h41m.gcode` and started the same evening on his word ("Bed clear, start"); its
  picture is `twin/out/spring_plate.png`.
- **The TPU clips wait** ("switching to tpu is a pita"). Foam where the clips go stands in, or the stack is shaken without them.
  The hoop's height still assumes the clip.
- **Shopping list:** the "Scorpion Parts List" page, from `gauges/SHOPPING.md`, grouped by what each part unlocks. The two MDD3A
  drivers are on it as an optional hedge, from the review; not decided.
- **The review corrected:** it said no motor was ordered. One is on its way (2026-11-07). It is the **330 rpm** ratio (Zach,
  2026-11-10, after asking whether the motors were 76 rpm), the one `wheels3.MOTOR` already models (w0 330 rpm), so no gauge
  needs re-reading for it.
- **Everything on the parts list is ordered** (Zach, 2026-11-10: "everything is ordered now we wait"), after an AliExpress pass
  that put a link and an option on every row (about $90-150). **The MDD3A drivers were skipped** ("skipped on the esc thing for
  now"): the drive stays two RC ESCs, two motors in parallel on each. The pass also found the list's Y-harness link was a
  series adapter, which can't split one pack; it now names a parallel one. **The 5 V regulator is the Mini560 Pro** (Zach:
  "got the mini for now"); the Pololu is the fallback. Before the Pi rides on it: meter it with no load (5.0-5.25 V; the same
  board is sold in 9 and 12 V), then run the Pi on it from a low pack and read the Pi's own undervoltage flag
  (`vcgencmd get_throttled`) under load.

## 2026-11-09: The box prints on the bench; rigid fits sit inside the printer's noise

Printed so far: `stack_test`, `rest1_esc_esp`, `rest5_small`, `rest4_pi_sleeve`. `rest3_floor` and `rest2_packs` are uploaded and **on hold**: they carry the joints that failed. Zach's bench findings:

- **ESC tops:** "the height is a tax too tight, one fits perfect the other the esc is just barely too tall". The top's pad was drawn 0.3 over his 34.0 caliper. The box prints upside down, so the bottom's inside face is a bridge, and any sag comes off that 0.3. Whether the tight one follows the ESC or the box isn't known yet.
- **ESP32 box:** "open and not a good part ... it can fly around in there and eventually out nothing holds it in". It was drawn round a typical board, not his. Needs a redraw from his own board or case.
- **Pegs and holes:** "the pla inside of the connection holes and stubs can warp or have defects rendering it impossible to assemble".
- **His proposal:** carry the noisy-copies idea (`gauges/noisy.py`, from ST5) over to prints: "simulating these objects and attempting to assemble them might help us avoid this in the future potentially. that or we design around that. lets try screening them or discussing a solution".

**The screen** (`twin/print_noise.py`, geometry and dice, no physics): each printed peg and hole is moved and resized by a random error of sd s, and the box hunts for its best seat. With friction pegs in 5.1 holes and a guessed 0.05 of hand press, at s 0.05 a 4-peg joint goes together 10 % of the time, 6 pegs 1 %, 8 and 10 pegs never; at s 0.02 the 10-peg pack box still only 30 %. Opening the holes to 5.4 helps less than cutting the count: at s 0.10 two loose pegs seat 82 %, ten loose pegs never. s isn't measured on his printer, and the press limit is a guess, so the table isn't placed yet; his count of which joints went together is the reading that places it.

**What it says about the design:** every hold drawn so far is rigid on rigid with a window of about 0.1 mm (his bench: 5.1 snaps, 5.3 falls out), which is the size of the printer's noise, and every extra peg is another chance to jam. Proposed, not decided: locate each box on two pegs, let the rest clear, and get the hold from something that flexes further than the noise. The pegs are 2.4 long, too short to flex themselves. Not drawn yet.

**His call, same day:** "yes draw it no boxes dont have to hold without a lid". So the lid is the hold, and a box with the lid off only has to sit there. This **replaces** "it stays in flipped and shaken with no lid" as the test of a holder.

**Drawn** (`twin/spring_stack.py`, artifact "Spring Stack"), on one stack, ESC + PCA, on the patch he has. Nothing printed.
- **Locate:** two 4.6 pegs on one diagonal in the 5.1 holes (0.25 a side); the other pegs are 4.0 and stand 0.55 clear. Picked on the screen: at 0.10 of error the ESC box goes together 94 % of the time, against 0 % for six friction pegs. A first pick of 4.7 and 4.4 read 60 %.
- **Hold:** a soft clip in TPU, two blades at 45 degrees over a solid body, plugged into two holes. One on the stack, squeezed 0.75 by a flat lid; the same clip under the ESC's top, in place of the rigid pad. Travel 1.5, then the body is the stop; the pegs' straight part is 2.0.
- **Test:** a hoop round the patch stands in for the lid. A strip of six clips, blades 0.8, 1.2 and 1.6, for a kitchen scale.
- **Guessed:** every clip number. Force about 4 N as drawn on a guessed 40 MPa for printed 95A; half to double. TPU hasn't been printed on the K2 from here.
- **Would supersede, if he takes it:** `partbox_esc_box`, `partbox_esc_top`, `partbox_pca_box`. `partbox_pca_top` and his case are reused. The pack, Pi and ESP32 boxes wait for this stack's bench test. The lid's own fastening isn't designed: it needs his screw list.
- **Lid screws, his answer:** "screws m3 probably m2 also works". So M3 for the lid, M2 where space is tight. Lengths, and whether they go into nuts, inserts or bare plastic, are still to ask. Nothing drawn.

## 2026-11-08 (later): One pack for the motors, one for the Pi

Zach: "For now lets stick with using one for the motors one for the pi. This is probably subject to change in the future. We
really just need a working robot for pitching the sim vs reality not something fully optimized yet." This takes the robot off
the wall and **supersedes** C1's two packs with the Pi tethered (2026-11-07), and, for now, the three-pack plan of 2026-10-11.
FPVTank_Control's `HARDWARE.md` still shows that plan.
- **Drive:** one Zeee 2S 5200 runs both ESCs through the T-plug Y-harness. No selector. The BEC and servo wiring don't change.
- **C2, the kill: a button on the OE gate** (Zach: "shouldnt that physical button be something the pi can control?", then "Button
  on the gate"). This **supersedes** C2's selector as the e-stop, and brings back the sims' separate button. A latching, normally
  closed button goes in the wire from GPIO 17 to the PCA's OE, so motors run only if the Pi drives the line low and the button
  is out; the existing 1 kΩ pull-up locks the outputs otherwise, including on a broken wire. GPIO 27 (pin 13) reads the OE line
  through 1 kΩ\*, so the Pi can see a press. It has to: the ESC resumes as soon as signal returns, so on a press the Pi runs the
  full-off latch, and nothing moves until the control program restarts. If the Pi is hung, stop the program before releasing the
  button. The ESCs' switches stay as the hard power cut. The button needs a recessed collar, so a roll can't press it. Still to do:
  the code in Control, and a wheels-up test that it stops the new motors.
- **Pi:** the other 5200 through the Pololu D36V50F5, 5 V, into the header: physical pins 2 and 4 for +5 V, 6 and 14 for ground,
  all free (the PCA uses 1, 3, 5, 9, 11 and 17). A second pin each way shares the 2.5 A across the Dupont contacts.
- **Low end:** Pololu's graph, read by eye, gives about 0.9 V of dropout at 2.5 A, so it holds 5 V down to about 5.9 V in. The
  alarm goes at 7.0 V (3.5 V a cell), well before that.
- **Off switch:** a small switch from the Pololu's EN pin to ground puts it to sleep, in place of a switch carrying the Pi's
  current. EN needs testing on the bench: Pololu says the board is on by default but not what a floating EN does. A sleeping
  board still draws a little, so unplug the pack to store it.
- **C4, the tail's servo power:** confirmed (Zach: "Yes, keep the slot"). Nothing is bought now. A 48 x 30 x 15\* slot, the sims'
  size for an 8 A BEC, stays open at the back of the box, and the real BEC comes with the tail's servos.
- **C5, the IMU: buy it now, on its own serial wire** (Zach: "Serial, own wire"). This narrows the 2026-11-07 "yes". Adafruit lists
  the BNO085 as troublesome on I2C. If it hung the PCA's bus, the PCA would keep sending its last throttle, the Pi couldn't change
  it, and the software kill would go too; only OE or the stop button would still work. So it runs in UART-RVC, a one-way stream of
  yaw, pitch, roll and acceleration, with no raw gyro. SDA to Pi pin 10, ground to pin 20, VIN off the Pololu's 5 V, P0 to the
  board's own 3 V (Adafruit ties it to the Pi's 3 V, so bench-check it). Also from memory, to check on the bench: about 100 Hz, and
  the Pi 5 needing `dtparam=uart0`. Besides the tail, it lets a real run log pitch, roll and heading beside the sim's.
- **C6, the INA219: buy it now** (Zach: "Buy it now"). This **supersedes** "the INA219 waits" from earlier the same day, which was
  left over from when the Pi was tethered. It's how the Pi sees its own pack: the Pololu has no cutoff and the alarm only beeps.
  Solder A0 to move it to 0x41, clear of the PCA's 0x40. Its power and I2C come off the PCA's far header, and pack + runs through
  it to the Pololu's VIN (`twin/brain_box_review.html`, "What the INA219 is"). Wire it and write the shutdown program once the robot
  drives; until then the alarm is the only protection. Its 0.1 ohm resistor costs about 0.2 V at 2 A, so the Pololu holds 5 V down to
  about 6.1 V in.
- **C7, no WiFi dongle, now measured** (Zach: "Test it first"; `twin/wifi_test.py`, `twin/README.md`). The 2026-11-07 call stands, with
  numbers behind it. July measured about 2.6 Mbps inside the old chassis, and off the wall WiFi is the only link. Now: 180-188 Mbps
  on 5 GHz and 41-45 on 2.4 GHz in the open, and 47-48 on 2.4 GHz inside PLA, against a bar of 6. Not tested: a pack each side, and
  the far end of the driving area. Run the test again there on the first drive; an MT7612U dongle is the fallback. The box keeps a
  USB port reachable.
- **C8, the IR camera and its lights go on the tail** (Zach: "the ir camera and the lights should just be on the tail with its camera
  for now well keep this very simple"). This **supersedes** C8's pods in the nose (2026-11-07) and the fixed headlights of 2026-09-14.
  The pods aren't assembled yet. The tail comes later, so the first robot has no IR.
- **The nose camera is the IMX219 8MP 120-degree module he owns** (Zach: "matches it exactly on google images"), so the M12 pinhole lens
  is off the list. The listings are Waveshare's Pi5-IMX219-120: board 25 x 24, lens 6.5 x 6.5, 1.79 mm focal length, F2.0, 200 mm
  Pi 5 cable, and mounting holes that carry 3.3 V. None of this is calipered. The focal length works out to about 92 x 75 degrees
  before distortion, so 120 is probably the diagonal.
  - **A lens that wide can't sit behind a true pinhole.** A round opening has to be 6.5 + 3.46 x the set-back to clear 120 degrees:
    about 10 mm at 1 mm back, 13.5 at 2, 17 at 3. So the nose gets a small funnel, not a pinhole. Pick when the nose is designed.
  - **The Pi is set up for the old camera:** its config has `dtoverlay=ov5647` and `camera_auto_detect=0`, so this one won't show up
    until that changes.
- **The HC-SR04 stays off the robot** (Zach: "Keep it off"). It gives one distance reading, not a depth image, and it would put two
  exposed cans in the nose. Idea, not tried: on a stand at the end of a test lane it could read the body's real speed, which encoders
  can't when the wheels slip.
- **C9, plain vents** (Zach: "Plain vents"). This **supersedes** the filtered vent of 2026-11-07. Slots in and out, past the Pi box's
  own lid vents, with the lid's TPU pads clear of them; a filter only if dust becomes a problem. By a rough sum, 15 W in a sealed
  250 x 140 x 50 box sits 20-25 C over the room, with PLA softening near 55-60 C. To do once box v2 is printed: five minutes of full
  load with the lid on, watching temperature and throttling. At idle the Pi read 47.7 C with its fan off, which says little.
- **The Pi dying while the drive runs:** this case comes back with the Pi's own pack (HARDWARE.md, "Shutdown ORDER"). From the
  wiring, not tested: the PCA's logic and OE's pull-up run off the Pi's 3.3 V, so a Pi that loses power takes the PCA with it, the
  signal stops and the ESCs cut within 0.1 s. A crashed Pi with its rails still up leaves the PCA on its last throttle, and only
  the button stops it. To do: with the wheels up and a motor running, pull the Pi's pack; the motor must stop.
- **Why the third pack went:** the plan was made for 540 crawler motors. The gearmotors stall at about 2 A each (listing), so
  they should barely dip a 50C pack. A third 5200 doesn't fit either: 141 mm against 126 across the back.
- **Later, by Zach's note:** "a battery that can actually fit the voltage that the motors need". 2S runs the 12 V motors at
  about 0.62 of rated speed. Series was ruled out for now: the ESCs are probably 2-3S.

## 2026-11-08 (later still): Holders first; "the lid holds it" withdrawn

Zach: "the design is getting away from us floor pegboard and we need to finish the rest of the fits for the parts the esc already can fall out
in all those designs. the holding components are not set it yet". **Layouts A to D are on hold.** A holder is done when the part fits, stays in
when flipped and shaken with no lid, and the holder stays in the floor. That's a bench test, so it needs no new sim.

**"The lid holds it" (`retention.py frames`) is withdrawn; it isn't a result.** Every frame is welded to the floor, so peg pull-out was never in
it. The lid presses through solid TPU columns counted at 1 g each: about 109 g if solid, at the sim's lid height of 56.5. Over a Pi on a flat floor
(lid about 75), the ESC's column would be about 39 mm tall and the PCA's about 60. C10 stays open, and that evidence no longer backs one lid.

Then Zach: "generate one for each please i want to inspect them ... we may need to cap these some how. for them to truly be held on all sides there
has to be some kind of ceiling. maybe we set a block height. all parts must be able to be printed with a lid part that snaps into another lid maybe? im
iffy because some parts can actually be securely enclosed like the pi". Built as `twin/holders.py` for inspecting, **not decided and not printed**:
a tray and snap cap for the ESC, pack, Pi, PCA and ESP32, block height 48 (set by the pack), and the Pi's box left as it is with straps holding it down.
Open: what "snaps into another lid" means for the main lid. I read it as each cap's top meeting one ceiling, and that's what I asked him.

**Then he replaced the caps** (**supersedes** `holders.py`, nothing printed): "set the section heigh much smaller the battery should be multiple boxes high. they
should be peg boards on the top of these to allow stacking. the top should not be a plat with legs but a few blocks on top of things. think like a lego block
kinda. there can be spacer legos placed on top essentially". Built as `twin/bricks.py`, **not decided and not printed**: one section of 12 mm (my pick, for him to OK), trays,
spacers and top blocks, all on one peg joint. I read "multiple boxes high" as a one-section tray plus tall spacers, not four full-walled rings, and asked him.

**Then he looked at them:** "this mostly works although its kinda flimsy looking ... look into gridfinity more most o the boxes fit the whole part that snaps in and it usually has a flat
bottom to allow for more pegs to be placed on it for stability or one larger peg. potentially pegs are too small. run the sim if its nessesary but eyeballing this it looks very thin", and
"the spacers on the pca are way too tall too". Built as `twin/part_boxes.py` (**supersedes** `bricks.py`, nothing printed, **not decided**): whole-part boxes, flat bottoms, walls 2.0, pegboard lids,
the boards one section tall with no spacers, and the Pi's box in a sleeve. **The drop sim wasn't run:** it holds holders rigid and read 0 of 80 on the thin version, so it can't see flimsy. Its loads sized the pegs.
This is the fourth holder shape (frame, caps, bricks, boxes) with only the frame printed, so the working rule's stop applies: print one and test it before a fifth drawing.

**Then, on how they stack:** "notice how gridfinity bins stack. thats the concept we are missing. some bins can be as tall as two seperate ones stacked, but each one has a piece on top to stack another like a lego brick. the pi
one does not stack neither does the pac9865. also you could reuse our pac9865 holder". `part_boxes.py` redrawn in place, still **not printed and not decided**: heights in 7 mm units (ESC 6, Pi 6, pack 8, PCA 5, ESP32 5; 11 units is where the stacks meet), a top with the floor's holes on every box, the Pi's box in a tube with a pegboard top, and his PCA case unchanged inside a box. Checked against the Adafruit model: only a 0.1 mm clamp at his lid's corner blocks.
I kept 5 mm pegs, my pick; he hasn't chosen between those and 8 mm. Whether `PCA9685_Simple_Case` is the holder he meant is unconfirmed.

**Then:** "alright show a fully assembled brain box now". `twin/brain_box.py`, the "Brain Box" artifact: one layout, **not decided**, to react to. It fits a 250 x 139.5 x 82 body with no overlaps. Pack, Pi, pack in one row can't land on the 15 mm grid in that width, so the Pi goes crosswise at the back. The camera's 200 mm cable comes up 26 short on the drawn route; the robot's centre moves about 4.4 mm back. This layout **supersedes** A to D as the working sketch, since those predate the boxes.

**Checked against the sims** (Zach: "see how the size and height fit designs"; balance later, "the parts can be moved"): `twin/sim_fit.py`, geometry only. Height is no limit. The contents fit 24 of 25 realistic and tow finalists, but those bodies are all over the 250 mm cap. Of 394 random capped bodies, 3 hold them; the median miss is 14 mm, on length. I read that as a layout problem, and sent the print, because the ESC and PCA boxes don't depend on the layout.

**The first box plate printed** (2026-11-09): `stack_test`, Zach: "it went well". He'd allowed watching it and cancelling if it went wrong; his interrupt came before I saw anything, so I didn't watch it. He then asked to "queue up the remaining parts": five plates uploaded, none started, since the bed can't be seen. The five small boxes are held until their parts arrive. All of it is ahead of the bench test on the first plate, at his call.
What a holder has to do: stay in the floor and keep its part in when flipped and shaken, let the wires and air out, let a pack swap by hand, and make a fit change a small reprint.

## 2026-11-08 (later): The modular floor's first test print

`twin/peg_test.py` printed on draft settings in black PLA, on a 2.6 mm floor with holes 5.1 to 5.4 for a 5 mm peg. The floor itself isn't
decided yet (`twin/README.md`, "A modular floor"). Zach:
- **The hole is 5.1, 0.05 a side:** "it fits best in 5.1. I like it slightly tight ... Tight enough to give a little snap". 5.2 "works as
  well although a bit loser"; 5.3 and 5.4 "will fall out when tipped". This **supersedes** my pick of 5.3, his 0.15 a side slide rule, for
  these pegs. It doesn't change the lid: the drop test still has the lid doing the holding.
- **ESC frame:** "works pretty well", but "a bit of a pressure fit on the length side", with "a bit shorter height on the box maybe". It has
  "a tiny bit of room to rock", so "we should hold it in place from the other side". Frame v2 takes the length to zero clearance and the walls
  from 17 to 12\*. I read "the other side" as from the top, the lid's TPU pad.
- **Blocks:** "will not break from my thumb whatsoever". The sim's worst case is about 22 kg sideways, so this isn't a verdict yet.
- **Frame v2:** "this fits fine enough ... This is good". Open, with no lid, it holds partly because "a corner of one of the wires" is "being
  smashed into the side portion"; "theres ways you can place the wires in it that actually make this a pretty tight fit". I hadn't sized for
  that: the slot is his 24 plus 0.25 a side, with no wires modelled. Which part of the ESC sets his 24 is still unmeasured, a question I noted on
  2026-10-11 and never asked.
- **The sim can't see this**, as he said: its ESC is a bare box. Its no-lid ESC count (33 and 31 of 80 out of place) is for a part with no wires,
  and the lid's result doesn't depend on them. No wire model: a real shake and drop with the leads on is the test.
- **Wire lengths set how far apart parts can sit** (Zach): "Boxes have a length they can sit from another box. Wire length, determines that."
  ESC red and black about 90, yellow and blue 105, the Zeee pack's lead 120, Duponts as long as needed. `grid_layouts.py` now checks them. Nothing
  is out of reach, but I'd drawn the packs' lead ends about 3 mm from the ESCs. So A's ESCs moved 19.5 back, B's and C's packs 20 forward, and C's deck
  came off its ESCs. This **supersedes** B at 197 long (now 217) and C at 201 (now 249). A has 62 to 139 mm a battery run to tuck away, D almost none.

## 2026-11-08: The Pi's box is the one from the last robot

Zach, on the friction box he used before: "take that body and the top from the updated one to keep the slot for the gpio
pins to go through". He found the source, the Printables `rpi5 base` and `rpi5 lid` (link not recorded). His printed
version is in the G-code `robot_top_plate_and_pi_case` (the same box merged onto a top plate) and `raspberry_pi_top` (the
lid). His Fusion body carries a compartment with the same 91 mm opening at the back. `twin/pi_box.py` builds it.
- **Body:** `rpi5 base`, as downloaded but for its rings (below). 98.5 x 65.6 x 36.5 outside, 91.5 x 59.6 inside. It fits the 71.3 mm bay between the
  ridge walls with 2.85 a side.
- **Top:** only his updated lid's G-code survives, so the lid is the download plus a 56 x 9.6 notch through one long edge,
  with the vents it reaches stopped at 14.6, read off the toolpaths. 0.0% of the printed wall misses the rebuild; 6.3% misses
  the bare download (the control).
- **The notch goes over the pins (Zach: "notch over the pins"):** with the clips latched, the printed notch runs 33.0 to 89.0
  along the box and the header 14.1 to 64.9, so the printed lid covers pins 1 to 16. `pi_box_lid_over_header.stl` moves the same
  56 mm notch to 11.5 to 67.5, 2.6 past the header at each end (plugs overlap the lid 279 mm3 as printed, 0 moved). The header's
  place is read off his Pi model, seated by its holes on the box's rings (within 0.06 mm; turned round reads 20 mm).
- **Superseded the same morning:** a notch mirrored end for end, 10.5 to 66.5 (`twin/out/pi-box-superseded/`), built on Zach's
  comment "flip it", which he then took back. It left only 1.6 at the USB end.
- **Snap-ins:** Zach recalled the lid he'd been printing having its snap-ins cut off. Both G-code lids still carry all three
  clips (`raspberry_pi_top` matches the download's clips layer for layer), so any cut isn't in these files. The new lid keeps them.
- **The rings get bored (Zach: the board sits "slightly too tall"):** the download's rings have 3 mm holes, for a longer screw
  coming in from outside the box. The HAT kit's screws stay in the Pi, so their heads, about 4.25 wide and 3 tall, sit on the
  rings; he reads the board about 2 mm high (rough). `pi_box_base_bored.stl` bores the rings through to 4.75 (0.25\* a side) and
  grows them from 5.8 to 6.75 (1.0\* of wall), so the board rests on the rings as the download meant and its ports line up with
  the windows. Heads clear by 0.25; the download reads -0.65 (the control). The vertices are moved, not cut: the download's 54
  four-face edges at z 28.5 make it an invalid exact solid. `pi_box_ring_test.stl` is the bottom 9 mm, to test the seat: 33 min,
  17 g, no supports, a 5 mm brim. **Printed 2026-11-08. Zach: "perfect fit, the little button to reset it even matches right on
  the tab to press it".** A 3 mm head that lifts only 2 doesn't add up; a domed head dipping into the 3 mm hole would explain it. The
  bores go right through, so either way it fits.
- **Heights, from his caliper:** 25 from the bottom of the board to the top of the HAT, 55 from the screw head to the top of
  the Dupont plugs, 23 for the whole HAT post, bottom screw to top screw. With the rings bored the HAT clears the lid by 3.0, the
  post tops are 8.0 under it, and the plugs stand 21 above it. (With the heads on the rings at a 2 mm\* guess it was 1.0 and 24:
  superseded.)
- **What it changes:** with 15 mm\* for the wires to bend, the stack needs 72.5 from the box's underside, or 73.5 if the head is
  really 2. On the tunnel ridge that's 95.7 from the tub's underside, against 56.5 for the brain box lid in
  `twin/retention.py`. On the tub's floor it's 75.1. Not settled.

\* = a guess.

## 2026-11-07 (evening): What goes in the brain box

The parts review (`twin/brain_box_review.html`, the "Brain Box Parts Review" page) found 11 conflicts between what Zach
owns (FPVTank_Control `HARDWARE.md`), the power plan of 2026-10-11 and the sims' parts. Zach, on the picks: "good picks
on those for the conflicts it looks sensible and what id do for now". So:
- **C1, packs:** three if the Pi comes off the wall supply now (two drive on the selector, pack C for the Pi); two and
  tethered if not. The pick was conditional: still to say which.
- **C2:** the Carling selector's centre-off is the e-stop, outside the box within reach; no separate button; the ESCs'
  own switches stay on, inside.
- **C3:** the Pololu D36V50F5 for the Pi, plus a small inline switch.
- **C4:** a slot for a separate servo BEC, bought with the tail's servos.
- **C5:** buy an IMU (the sims' BNO085) before the tail; check its I2C address against the PCA9685's 0x40.
- **C6:** an INA219 with address jumpers, moved off 0x40.
- **C7:** no WiFi dongle for now; a USB port reachable, the lid radio-clear over the Pi.
- **C8:** the IR LED pods either side of the pinhole in the nose. **Superseded** 2026-11-08 (above): on the tail, with the IR camera.
- **C9:** a filtered vent across the Pi's cooler; the box closed to parts, not to air. **Superseded** 2026-11-08 (above): plain vents.
- **C10:** a battery door over the pack bays, apart from the electronics lid.
- **C11:** encoders decided when the motor arrives; room for a Pico beside the PCA. **Superseded** the same evening (below):
  his ESP32 reads them, so no Pico.

The sims' separate e-stop, Pi switch, 45 mm UBEC and WiFi dongle are superseded by these. HARDWARE.md (Control) still has
the 2026-10-11 plan without the inline Pi switch or the IMU.

**Later that evening, Zach:** "battery unification is not really necessary yet". So **C1: two packs, one per ESC, as built;
the Pi stays tethered.** The selector (and with it C2's e-stop), the Y-harness, the Pololu, the alarm, the INA219 and the
Pi's switch wait for the Pi's own pack. Until then the e-stop stays as built: the software kill, the OE failsafe and
the ESCs' power switches. The ESP32 he owns reads the encoders (C11). The drive: four JGB37-520s, two a side in parallel
on the two ESCs (`gauges/SHOPPING.md`, "Driving four motors with two ESCs").

**Drive, confirmed** (Zach: "lets just do A for now. as time goes on we can do more with looking into that"): plan A,
two motors a side in parallel on each ESC; the Pi through the PCA9685 as now. His ESP32 is an ESP32-WROOM-32 dev board
with factory headers (an original ESP32: 8 hardware pulse counters), and it reads the four encoders. Per-wheel drivers
(plan B, 2 x Cytron MDD3A) stay the upgrade.

**The Pi is held by a friction-fit box, not standoffs** (Zach: "a friction box is what i used on the last robot. the box
held pretty well. the standoffs cause the holes to be taken up that are needed by the hat standoffs"). The Pi stack
and the PCA sit in pockets 0.3 mm bigger than each board, on TPU pads, and the lid's TPU pads press them down. In the
drop test (`twin/retention.py pibox`, 80 drops) the Pi moved at most 0.5 mm and the PCA 0.7 mm. The pocket's height takes
the header extensions, the Dupont plugs on them and the wires' bend. (The HAT's holes could be shared, with M2.5
male-female standoffs in place of the HAT kit's bottom screws, but they aren't needed.)

## 2026-11-07 (later): A pinhole camera in the nose; a tail camera later

After the head options page (`gauges/head_options.py`: only roll hoops or a fixed camera keep the head from landing
first in a roll), Zach: "we might just have to keep it as a pin hole in the front. later on a tail camera is going to be
a must."
- **The front camera is a fixed pinhole in the nose** (his "might": leaning, not final). The pan-tilt head comes off the
  body; head-v2 is shelved, not deleted.
- **A camera on the tail is a must, later.** The tail will carry a camera's mass at or near its tip and its cable
  through the turntable.
- The 250 mm run still seats the head on top (`head_f`); it isn't run yet, so it changes before it runs.

## 2026-11-07: Bodies capped at 250 mm; the head is its own module

- **The cap** (Zach): the body and wheels are at most 250 mm; the claws and the tail don't count. He first said 300 (the
  K2's bed), then lowered it: "Longer prints are easy on pla, if we want better materials it gets more risky depending
  on how long it prints for. TPU and PETG can be a bitch to print large things." Kept simple: one piece, no splitting.
- **The head comes out of the body box** (Zach: "Theres a good chance that is going to be blocked in some way for most
  bodies. We would want the flexibility to be able to move that somewhere else"). This supersedes the head inside the
  skin ("inside, for now", `gauges/search.py`, 2026-10-26). Without it the inside parts span 239 mm, not 270, so a
  250 mm body holds them as laid out. The runs before keep the head inside their skins.
- **The 250 mm run** (Zach: "Yes, do it"): the head sits on the body's top at a new knob, `head_f`; the cap refuses a
  body print over 250 mm; every body is a skin; the size knobs are narrowed to what 250 mm holds
  (`gauges/README.md`, "The 250 mm run"). Wired and smoke-tested, not run.

## 2026-10-30: The drive motor is the JGB37-520; one-piece bodies capped and on bumpers

- **The drive motor** (Zach: "put JGB37-520"): the cheaper of chassis-v2's two 37 mm gearmotors, 12 V 333 rpm with an
  encoder, about 200 rpm on the 2S packs. Buy one and caliper it before the pods are sized to it
  (`gauges/SHOPPING.md`).
- **The two RC ESCs stay** (Zach: "Keep the ESCs"): each side's motors in parallel on that side's ESC, skid steering
  as the rover does; the Control code and wiring don't change. Per-wheel drivers stay an option for later.
- **One-piece bodies** (Zach: "Yes, do that"): growth answers the wheel landings alone, the falls are the verdict, the
  printed shape is capped at 2 kg, and soft TPU bumpers are always on. Falls past PLA's strength: 71 of 288 -> 8
  (`gauges/README.md`, "One-piece bodies"). Growing against the falls is superseded: it made warts and broke more.

## 2026-10-28 (evening): Designs are sampled as one body; the capability search runs again strict

Zach, on the capability page's shapes: "a lot of floating parts ... some of the shapes are impossible to make", and
asked that the body "morph towards the wheel base" to loose parts, that the push plate merge in smoothly, that the
wheels clear the skin, and that wheel size be limited to what a motor can move.

- **One body** (`gauges/README.md`, "One body"): a part touches the body or stands off it on at most a 10 mm bracket.
  Strict sampling grows the body's hull to any loose part and fairs the push plate in. A drive that can't hold the
  robot on a 30° slope at a third of its stall torque is refused, which caps the wheel's size by the motor and gearing.
  Every tyre gets a 5 mm well in the drawn body. The thresholds are guesses for Zach to set.
- **The first capability run is superseded for its numbers, not deleted:** 55 % of its designs had a loose part, and
  two of its champions among them. `SCORPION_CAP=capability_strict` reruns it with the same space, seeds and protocol.
- **The drive motors stay the stock 37 mm** in the strict run (Zach: "hold the drive motors at the stock 37 mm size").
  The first run's champions had grown them 1.3-2x; the gearing still searches.
- **Front flippers** are a knob (`robots.add_flippers`). Hand-set moves gained nothing on T3, so their settings
  search (`gauges/flippers.py`), against the same budget without them.

## 2026-10-28: G4-G7 on the scorecard; two dead knobs dropped

Zach adopted the hills, crest and push gauges with targets on 2026-10-27, and asked for them on the scorecard. The page
now shows the shape study's finalists and T3 with its tail mount raised to 170 mm, which with T5 on the Trainer's body
meets every target with a number (`gauges/README.md`, "Targets").

- **Two knobs dropped** (Zach: "yes"): the skin's height above its middle (cu) and its top's squareness (qu) moved no
  gauge over their whole range. With the tail righting the robot, the top of the body is free. New searches hold them
  at T3's.
- **Fourteen "settled" knobs not frozen:** one at a time, each only cost when moved off T3's value. Held together,
  they cost the best design 17 mm of turn: the free search narrowed tyres, track and skin at once
  (`gauges/knobs.py freeze`; `docs/lessons/2026-10-28-small-effects-add-up.md`). The check's control failed (holding
  the levers lost nothing on step and turn), so it says nothing about the levers.
- **Found:** G3 (turn-around space) reads mostly the centre of mass's fore-aft offset from the wheels' centre, 12-15 mm
  of circle per millimetre, because the spin is open-loop. The T designs' lead on it is half shape, half a centre of
  mass placed to the millimetre. G6 (crest) moved by up to 15° on a re-read with fresh seeds.

## 2026-10-27: The gauge search runs lean; a new step reflex; the body's shape searched

A review of the drive search found that 39 % of its random draws couldn't be built, that its screen read upright
0.05 high, and that half its refinement idled. Zach asked for the fixes (`gauges/README.md`, "The lean search"). The
wheels are now drawn as a centre and a tyre gap. Falls are screened at x1.5 and x0.65, and a design is cut once it
can't make the bar. Refinement runs stop after 3 generations without a gain. The search took 1,354 s against 2,252,
and the screen-to-final drift in upright fell from -0.057 to -0.011.

- **Not done, with evidence:** the review proposed freezing 14 knobs a random forest ranked as dead. Redrawn together
  near the front they cost T10 as much as the tail control did. Only three were dead, and only they are frozen; the
  skin's shape is held at T5's by choice (`docs/lessons/2026-10-27-dead-on-average-is-not-dead-at-the-front.md`).
  Bisecting the climb ladder was dropped too: 12 of 42 final ladders pass above a height they fail.
- **Found:** those ladder gaps are the scripted push's (the stall trigger never fires at 40-50 mm, and at 60-70 mm the
  push is too weak). G2 reads the controller as much as the body. Changing the reflex is a gauge change, Zach's call.
- Unseeded, the lean search didn't reach T10's corner. Seeded with the drive search's designs, it found nothing
  better, so T10 (T12 in the lean finals, 0.945 / 100 / 405) is still the all-rounder. (**Superseded** the same day:
  see the next two points.)
- **G2's step reflex changed** (Zach: "fix and rerun"). Stalled now means under 15 mm of travel in 0.3 s. Nose up
  past 12°, the tail pushes; level, it kicks for 0.3 s to free a nose caught on the lip, then looks again. On the
  drive finalists, worst over the band, T1 went 50 -> 100 mm, T2 and T7 50 -> 90, T8 60 -> 100. Designs without a
  limb read identically. It is still a script; a learned policy would replace it.
- **The body's shape is a knob again.** Zach noted the finalists all wore the same body unless skinned, though the
  shape could be turned. The body search frees the skin's eight shape knobs. The search alone kept the Trainer's
  body; a refinement held to skinned designs found T5: 0.96 / 150 mm / 403 mm, a 732 g domed skin with a 279 mm tail.
  It climbs 50 mm more than the best skinless design in the same turn, and is the all-rounder now.
- **Then the body's shape alone** (Zach: "lock some knobs at a constant since were testing how a new shape effects
  this"). On T5's platform, wheels, drive and tail held and the tail's mount pinned, the shape study found T3:
  1.00 / 150 mm / 381 mm with a 485 g skin, low and no wider than the wheels. It beats T5's own skin on all three. The
  same platform on the Trainer's body reads 1.00 / 90 / 441. Climb hangs on how far the nose reaches. T3's nose is
  within 10 mm of the point where the climb falls to 50-100 mm, so a real one wants margin.
- **Hills, proposed as G4 and G5** (Zach: "how far of a hill it can climb/descend before falling"). Read as the
  steepest slope before tipping, on grippy ground. On the band's floors every design slides first, at 25° up and 30°
  down, the box included. T3 reads 35° up and 45° down against the box's 45° and 50°. Its tail braced behind
  like a wheelie bar takes it to 50° up; nothing helps it down. The shape moves the hills only about ±5°. A
  sharp-turn rollover test was checked and dropped: a skid-steer turn tilts even a fast, top-weighted control under 1°.
  (The numbers are **superseded** the same day: the 300 mm hill passed designs that were toppling slowly. See the next
  point.)
- **Hills with the wheels and packs unlocked** (Zach: "unlock those yes"). The hill went to 2.5 m first: on 300 mm
  and then 800 mm, designs just past their tip angle passed by toppling slowly, and the search found that gap. Every
  stowed reading is now held to its static tip angle, the exact limit at constant speed. On it T3 reads 35° / 40°,
  the box 45° / 45°. The tail braced behind gives T3 45° / 45° at no cost. Hardware past that costs: 50° down takes
  210 mm more turn (H2), 60° the step as well (H4); keeping T3's step and turn it buys 5° up, nothing down (H5,
  bigger wheels). On ordinary ground every design is tyre-limited at 35-40°. The finding: T3's platform can stay, and
  hills can be the tail's job; G4 and G5's targets are still Zach's call (`gauges/README.md`, "The hills run").

## 2026-10-26: The Scorpion's requirements are gauges with levers, three to start

After the paper went in, Zach restarted the design from requirements: nothing built so far is final. His framing:
each requirement is a reliable test that reads a number, and the number to reach is a lever he sets each iteration,
because the levers conflict (the E4 shell's righting cost it maneuverability). Real experiments prove a gauge when a
decision needs it. He chose to start with few gauges, so fewer things are tested and a failure is easier to trace:
upright after a fall, step up and turn-around space, his three named levers. `gauges/README.md` holds the cards.

- Every reading is the worst over a friction band, and a plain box (the Trainer's parts) is read every time as the
  baseline. Each gauge has a control that must read worse.
- The purpose behind them: AI embodiment, a robot dropped anywhere that survives, gets where it needs to and moves
  things. Indoors and out, up to tall rocks. Learned policies first, scripted moves for fast reflexes.
- Constraints this iteration: every part fits the K2 Pro's bed (hard), his servos and batteries (softer), and about
  $50-100 of new parts.
- Targets (Zach, same day): G1 upright at least 0.75; G2 step up and G3 turn-around space as far as they go. G3 is
  "a meh gauge but fine for now". A generative search over 18 knobs (`gauges/search.py`) found one shape that meets all
  three (S1: 0.96 / 40 mm / 442 mm against the box's 0.61 / 30 / 594), but only with a shell of about 0.8 kg, and no
  shape-only design climbs past 50 mm. The next lever is a limb. (**Superseded** the same day: that shell lay over
  the whole body, counting the walls twice.)
- Then Zach asked for a limb in the family: a tail that pushes on steps and rights the robot instead of a shell. He
  also asked why the model had both a shell and a body: it shouldn't, so the shell became the body (the Trainer's
  walls out, the parts inside one skin; the head inside for now, his call). With the tail, the finals beat every
  tail-less design on all three gauges: T12 reads 0.91 / 100 mm / 424 mm with a 287 mm tail on 2.8 N m servos and no
  skin, and T14 climbs the ladder's top, 150 mm. With the tail limp, the best climber drops from 0.85 / 150 to
  0.41 / 50 (numbers after the 10 s righting cap was fixed).
- Zach then asked for track width, motor size and gearing as knobs (2026-10-27). The search kept the 37 mm 30:1 motor
  and a track a few mm narrower than the Trainer's: the drive guess isn't the bottleneck, the tail is. T10 reads
  0.97 / 100 mm / 404 mm. The search dropped the skin almost everywhere once a tail could right it.
- Building the step gauge found that chassis3's sharp step edge acts as a wall to a cylinder tyre
  (`docs/lessons/2026-10-26-a-sharp-step-edge-is-a-wall.md`). chassis3's climb numbers carry it; its step-down numbers
  haven't been rechecked.

## 2026-10-26: This repo is public, its history rewritten first

Zach chose to make the repo public, the leak audit's option B. Before it went public the history was rewritten:
- every commit's author and committer email became his GitHub noreply address;
- the old Wi-Fi name and password, four private IPs and his Windows user name were scrubbed from 25 files and one
  commit message;
- the third-party files not cleared for sharing were removed from every commit. They stay on disk, gitignored, and
  `THIRD_PARTY.md` records them.

The old history is archived, still private, as `ZacharyShaver/FPVTank_Prototype-private-old`, and backed up locally in
`FPVTank_Prototype-backup-2026-10-26`. The new public repo took the old name, so no old commit is reachable from it.
Every commit hash changed: an old hash, such as the one in the gallery's first commit message, points only into the
archive. Any other clone must be cloned again rather than pulled.

## 2026-10-26: The gallery is public; this repo stays private (**superseded** the same day: see above)

Zach asked for the visuals to be published on GitHub Pages. The gallery goes out from a separate public repo,
`ZacharyShaver/scorpion-gallery` (https://zacharyshaver.github.io/scorpion-gallery/). `tools/gallery/build.py` builds it from
this repo, and `tools/gallery/publish.py --yes` pushes it. ~~This repo stays private, and its history stays as it is: the
leak audit's option A (`docs/audit/2026-10-25-leak-report.md`).~~ Superseded: the repo went public after a history rewrite.

- The build is gated: every link resolves, sizes are under GitHub's limits, external loads come only from the allowed CDNs,
  no file goes out unlinked, and `leakscan` finds nothing in the built site.
- The public commits carry Zach's GitHub noreply address, never the personal one.
- The 14 chassis and head 3D pages are held. They embed third-party part meshes: FPV-Rover V2.0 (CC BY-NC-SA 4.0), a
  PCA9685 board whose licence isn't recorded, and an MG90S whose origin isn't recorded. Publishing them is Zach's
  licensing call. Releasing one means removing its `"hold"` in `tools/gallery/manifest.json`, adding a `"licence"`, and
  rerunning `publish.py --yes`.

## 2026-10-12: Bench stand v2, and the head's pocket in the body (nose section)

Zach: "more room for the gears on height and a spot to pin the black wires to the base so they dont fly in the gears"
(the tilt servo's wires, out of the bottom of the pan axis since set 10), then "the stand should be like a section out of"
the body. Stand v2 (`head-v2/fixes/bench_stand.py`, `RAISED`): the head 12 up on a hollow riser; the floor plate on a
ledge chamfered 30 deg underneath; a slotted post under the axis (bore r 2.4, inside the M3 heads' sweep from r 3.05)
takes the wires straight down; a door at its foot, an arch toward +X (the servo side, his PCA9685), a V cleat. The
ledge is trimmed clear of the M3 heads (they turn 0.35 inside the floor plate's 18.7 hole and read 0.59 off v1's ledge).
Printed 2026-10-12 (1 h 7 m). The screws are reached by lifting the head out now. Marching cubes made zero-area folds
where v2's planes fell on grid nodes, so its grid is offset 0.0371 and its print mesh isn't decimated.

The body (`chassis-v2/nose.py`, the Trainer: rugged.py on wheels) stands the base on the nose floor, so it needs the same
pocket. Two ways drawn: A, the pocket hangs 12 under the nose floor (the belly under the head 30 off the ground, was
42; level with the pack bays' 32) and the wires come up a chimney aft of the base; B, the head 12 higher on the pocket.
He said print it, so A's tub forward of X 26 prints first. Holding the head for a tumble: the turret deck ring gets a
1.8 lip over the base's rim (the bearing seat's ring) and four M3 x 12 into posts from the nose floor. Found on the way:
rugged.tub()'s turret-deck ledges floated 4.2 over the walls (the deck rose 10 with the head, the walls didn't);
nose.py raises the walls forward of the glacis to the deck. A vs B is still open.

## 2026-10-12: The shelf ring goes back into the base (set 11)

Set 10 assembled, the pan turned its full sweep at the bench ("We fixed it!", a video of 500 <-> 2500 us). Zach then
asked to merge "the piece for the cable wrap" (set 7's drop-in shelf ring) into the base: it "has a chance of falling
out of its lock if its gone upside down" (the base goes upside down for the small gear and the floor plate, and only a
2.5 mm rib keyed it), and it "doesnt need to be an extra piece if the wire just runs through the bottom now". And close
the wires' old exit hole on the outside.

Set 7 split the ring off only because the lane under the shelf needed supports that couldn't be got out. Set 10 emptied
the lane, so it fills solid up to the ribbon's floor (Z -20) and nothing overhangs inside the can; the ring's cup wall
stands on the fill, its ribbon notch and the slit unchanged. The rib, the boss at -145 deg and the exit hole go. The 6704
(27 across) still drops in from above before the drum, so the fill leaves a 27.5 hole round the drum (0.25 a side of the
bearing; 1.75 off the drum's face, where the ring's shelf left 0.6). The ribbon's bottom edge stands 1.0 over the floor
and its inner wrap rides on the drum. Set 10's drum, small gear and floor plate are unchanged; only the base reprints
(1 h 21 m, 39 g, supports on; none land inside the can).

He also wrote "im going to leave the well off for this one". Read as: he's leaving the loose ring out of this build. The
ribbon's cup wall is kept (the coil is sized to it); if he meant that wall, dropping it is the `cup` line in `_well_set7`.

Checks (`pan_coil_b_check.py`): `merged_shelf` (the floor, the old lane and the cup solid; the exit hole filled; the boss
gone; control: set 10's base reads no floor and the hole open), and the 6704's way down through the shelf in the
assembly order. **Superseded:** `shelf_ring` as a part (`RING_PART`; `SHELF_MERGED = False` gets set 10 back), the rib
(`KEY_*`), the boss and `BASE_WIRE`'s hole. `checks/wire_route.py` checks the lane route of set 10 and before.

## 2026-10-11: The servo wires go straight down the pan axis (set 10)

Set 9 at the bench: meshed, the pan moved only over 500..800 us; bare, the servo turned its full 180 deg, so the drag
is the head's. Zach found the jumper wires squashed in the lane once everything was screwed down, and the jumpers
spring back like solid wire. He asked why the wires leave the drum sideways at all, and proposed moving the axis
screw out to several screws round a plate the gear bolts to.

Both earlier rejections of the axis route fall together: set 8's (the gear's M3 sat on the axis) and set 9's of a
6704 (its 20 mm barrel ran into set 8's off-axis wire hole). The 688 was the bottleneck: hollowed out, its 7.9
barrel left no wall for screws. So the 688 becomes a 6704 (20 × 27 × 4; he has ~6) at the same height, the barrel
19.9 and hollow, a 6 mm hole from the cone's point straight down through the barrel, the small gear and the floor
plate's existing hole. The gear bolts to the barrel's end on three M3 × 16 at r 5.9. It carries a solid hub on top (22.4 across) that meets
the barrel's end face to face 0.4 under the 6704's inner ring, which is what keeps the drum in the base now; the
button heads sit under the gear and turn in an 18.7 mm hole in the floor plate. The first draft, the same day and never
printed, sank the heads into the gear (0.9 of wall to the wire hole and the teeth) and centred it with a 1.1 collar;
Zach: "the connection for the gear looks extremely flimsy". Now every hole has ~1.4 of wall for the gear's full 8.7.
M3 × 16 because he has few M2 left and "quite a few" of those: 7.3 of thread in the barrel. The wire hole is 5.5. The 6704 can't pass the shelf ring's 25.2 hole, so it goes in first.
The lane, shelf ring and exit hole stay, empty. Zach is also buying 28 AWG silicone wire to replace the springy
jumpers.

Checks (`pan_coil_b_check.py`): `wire_axis` (control: set 9 blocked by the drum and the M3), `races_6704` (control:
the lip in to r 10.0), `screw_threads_6704` (control: an M3 × 12 reads 3.3), the 6704 rows and the assembly order.
**Superseded:** the 688 (`BARREL_688`), the square stub and the axis M3 (`SEAT_SQUARE`, `SCREW_THRU`), set 8's
straight hole and groove (`STRAIGHT_WIRE`); `HOLLOW_AXIS = False` gets set 9 back. `checks/wire_route.py` still
checks the lane route.

## 2026-10-10: The input gear carries the servo's horn; the barrel runs in a 688 (set 9)

First bench run of the v2 head (FPVTank_Control `docs/bench/2026-10-10-v2-head-first-power.md`): tilt works, but the
pan servo can't turn the drum. Bare, it turns its full travel (5 teeth per 500 µs), so the fault is mechanical. Zach
found five things by hand: the input gear slips on the spline (the screw turns, the gear doesn't); it rubs the wall
above it, more as its screw tightens; there's more drag when the head leans; the drum isn't bearing-smooth with the
6809ZZ in; and every screw trades drag for slip.

**Input gear.** Set 6's press bore wore smooth: PLA doesn't hold a metal spline. And the screw set the gear's height:
set 6's own note expected the real 9.0 spline (1.0 shorter than his MG90S model) to let the screw pull the gear 1.0 up
"with room for it", but the gear's top was 0.5 under the servo's block, so the screw clamped the gear against the
servo. Now the servo's own double-arm horn sits in a pocket of its exact outline (Arm02 from Zach's measured MG90S
model; his caliper matched its length, arms, hub and height), at zero offset, the 2026-09-19 rule, which prefers
gripping the arms to the shaft. The spline stops on the horn's web, which sets the height; the gear's top is 1.0
under the block. One M2 × 6 comes up through the gear's floor and the horn's web, 3.1 mm into the spline. The gear is
an exact solid (`fixes/gear_horn_set9.py`): the generator's tooth formula, extruded, with the horn's outline cut
in OCC. Sewing the generator's mesh into a solid came out invalid, and the cut silently did nothing; the control
(the blank against the horn) caught it. **Superseded:** set 6's spline in the gear (`HORN_GEAR = False`).

**Barrel.** It ran in a PLA journal, 0.25 a side, and bore on it as the head leaned. Now it runs through a 688
(8 × 16 × 5; he has many) seated in the base, its top level with the lane's floor, on a lip under its outer ring.
The drum's underside stays 0.4 clear, so the 6809 still carries the drum and the 688 only keeps it upright. The drum
goes in from above through the bearing, so everything below it has to pass the 8 mm bore: the barrel is 7.9 and set
8's 7.0 square stub is 6.0 (corners r 3.91). Rejected: a 6704 (it needs a 20 mm barrel, which runs into the drum's
wire hole 8 mm off the axis). **Superseded:** the journal (`BARREL_688 = False`) and the 7.0 square.

Checks: `pan_coil_b_check.block_air()` (control: set 6's gear pulled 1.0 up reads −0.5) and `races_688()`.

**Reprinted the same day.** The 0.05 small gear was so tight on the 6.0 square that pulling it off tore the square
off the drum; the 0.10 was "not that bad", so 0.10 is the fit (`SQ_FIT`). The zero-offset horn pocket was so tight the
horn flew out of it and hit Zach in the eye: the pocket grows 0.10 a side now, with a 0.15 gear to try
(`HORN_FITS`). It is the horn's whole outline carried 3.4 mm deep through PLA, not the shallow pocket the zero-offset
rule was found on. And the horn kit's own screw (3 mm head, 5 long) couldn't get through the gear's floor: the floor
is open under the horn's centre now (5.0 across), the screw seats on the horn's web as designed, 4.5 mm into the
spline, and nothing clamps the gear (the floor plate sits 0.5 under it). **Superseded:** zero offset on this pocket,
the M2 × 6 under a 1.5 floor, and the 0.05 small gear.

2026-10-11, Zach: the 688 "fits beautifully, feeling very smooth"; the 0.10 pocket "fits well enough with still
being a bit tight, which is good"; the 0.15 is too loose. 0.10 is the fit, and CLAUDE.md's zero-offset rule now names
this exception.

## 2026-10-09: The small gear's screw threads above the step; a square seat; a straight wire hole (set 8)

Zach: the seat at the end of the drum's barrel "keeps snapping", when he tightens the screw (his photo: the broken
seat still on the screw inside the small gear). The M3 × 8 had 4.2 of its 6.2 mm of thread in the seat, below the
step the gear pushes up on. So tightening pulled the seat off the barrel across its layers (the drum prints upside
down) at a sharp corner. Now the seat has a clear hole, and an M3 × 12 threads 5.8 mm into the barrel above the step:
tightening squeezes the step. `pan_coil_b_check.screw_threads()` checks it, with set 7's drum as its control.
Rejected: a fillet at the step (the gear's bore would need a matching chamfer, and the seat would still be in tension).

He asked for "a square going in so it grips better". The gear could turn 7.5° on the D before its flat bit; a
square 7.0 across with r 0.8 corners turns 2.2° at 0.05 a side. The corners reach r 4.62, so the step stays all round
and the seat still passes down the journal. Two gears to try, 0.05 and 0.10 a side.

Threading was "a massive pain", stuck at the cone: set 6's hole started at the cone's point and bent from straight
down to sideways out of sight. Now a straight vertical hole starts under where the wires already come down the notch
(r 8, −127°, behind the ribbon) and leaves through the drum's underside, where an open groove takes them to the lane.
Rejected: running the wires straight down the pan axis through a hollow barrel (kinder to solid wire than the
rolling loop, but the gear's screw sits on that axis, and the screw is what keeps the drum in the base). Moving the
exit also fixed the loop's range: with 74 mm in the lane, set 6's exit let the head turn only 150° one way, however
the loop was laid; set 8's allows 214° and 325°. **Superseded:** the D seat (`SEAT_SQUARE = False`), the pilot from the
seat's end with an M3 × 8 (`SCREW_THRU = False`), and set 6's curved hole (`STRAIGHT_WIRE = False`).

## 2026-10-05: Wheels for training, at least for now; the fenders go

Zach: "the side portions covering the top of the tracks have to go. for training the robot. at least for now. we
have to use wheels tracks get too complicated and we need to be able to run en mass to train." A track in a
simulator is a closed loop of links (the v2 design: ~120 bodies and ~70 contacts); four wheels are four hinges and
four contacts, so many copies can run at once, and the real robot has to match what was trained. The chassis
brainstorm now builds the rugged body on four identical corner modules (`chassis-v2/wheels.py`, `trainer.py`): each
gearmotor rides outside the hull in a printed pod, because the nose holds the head and the packs, with a dish wheel
over it. No fenders, no suspension. The v2 tracks (`legs_v2.py`) are on hold, not dropped.

## 2026-10-04: The shelf drops into the base (set 7)

Zach: Orca's supports in the base's wire lane, under the shelf, are impossible to get out. With his settings Orca
filled the lane all round (3850 support moves): the shelf stuck 8.4 mm in over a 3.5 mm lane. He wants that
overhang support-free. A slope can't carry the shelf: at his 30° off vertical, crossing the lane needs 14.5 mm of
drop, and the lane is 3.5 tall with the ribbon's floor on top of it. He agreed to a drop-in shelf.

So the shelf and the ribbon cup's wall left the base as one part, `shelf_ring`. It prints shelf face down with no
overhang and drops in from above onto a 1.5 mm ledge on the lane wall, with a 0.15 slide. A notch in its shelf's rim
fits a rib on the ledge, which keys it against the ribbon's drag and lines its ribbon notch up with the base's slit. Its cup wall
is 0.3 wider (18.3), so the drum's flange keeps 0.45 with the ring fully off centre. For the ring to pass, the deck
ring's hole widened to r 22.65. That also took the deck ring out from under the drum's hub, which had sat flush on
it at r 19.5–20.4 since set 2: the relief stopped at r 20.5. Found the same day after Zach called the pan finicky
(he also had no 6809 in it at all). `pan_coil_b_check.hub_face()` now checks for this, with set 5 as its control.

The deck ring now stands on a skirt, with a cone 30° off vertical under its outer part, so the supports outside the
cup are gone too. The first slices still had supports under the old 17.6 window's roof, in the wires' 5 mm exit hole,
and then under the cone's free edge over a channel for a key tab. Past the ring's notch the ribbon only runs straight
out, on edge, so it leaves the base by a 2 mm slit with a pointed roof (open to the top under the bearing's inner
race, where the deck is relieved anyway), the key became a rib on the ledge, and the exit hole has a pointed top. The
boss round the hole grew 3 mm so that point stays inside it. Rejected: one piece
with a breakaway wall under the shelf's edge (bridges to 34 mm, and a cleanup edge 0.6 from the turning drum), and
printing the base upside down (the deck ring and the servo tower would start in mid-air). Not changed: the supports
under the gear bay's ceiling and round the journal, which come out from below, and over the servo pocket, which
come out through its window. **Superseded:** set 5's well (`INSERT = False` still builds it).

## 2026-10-03: The drum's bore floor is a cone; the input gear takes the spline straight in (set 6)

Zach assembled set 5. **Drum:** it prints top face down, so the bore's flat floor was an 18 mm ceiling, and
the tree supports under it couldn't be got out. He asked for it "circular at an angle no greater than
30deg". The floor is now a cone 30° off vertical, 15.6 deep. A cone that steep can't fit under set 5's hole,
whose mouth sat in the floor near the wall, so the hole now starts at the cone's point and leaves into the lane
where set 5's did. The cone is the funnel: wherever the wires drop, they slide to the hole. The notch floor
went from 55° to 60° from horizontal (30° off vertical) and now meets the cone's rim. Orca with his
settings: the bore's ceiling contacts are gone (set 5: 188), and the drum slices to 35 min with supports
off. What's still over air is the ribbon slot's roof (a 17 mm bridge, open to the side) and the 5 mm hole's
arch. The slot's roof can't slope at 30° inside the drum's height without opening the slot into the wire lane.
**Superseded:** set 5's flat floor and its funnel (`DRUM_WIRE_PTS_SET5`, `HANDOVER_PTS_SET5`). The hole from
the cone's point is itself **superseded 2026-10-09 (set 8)**: the wires jammed in its bend.

**Input gear:** "no screw long enough to reach". The horn pocket was always a placeholder of generic numbers,
to be re-cut in Fusion with his horn, and his MG90S's shaft ran 0.8 mm into its roof, so the gear hung low.
No horn model of his was found on the machine, and he said to do the usual boolean fit, "whatever". So the
spline presses straight into the gear, as it does into post v3: post v3's bore (2.22, the flats of his
faceted 4.5), a 1.5 lip under the spline's tip, and the screw through the lip from a 5.2 counterbore. This
grips the shaft, not the horn's arms (the 2026-09-19 rule's preference). The tilt post has always done the
same, and he chose speed here. If the spline strips or the head wobbles, a horn pocket cut from his real
horn model is the next step. The gear prints bottom face down (`pan_coil_b_print.WAY_UP`), so no support
can land in the bore. **Superseded:** the placeholder horn pocket (`SPLINE_GEAR = False` still builds it).

## 2026-10-03: The +Y hub becomes a sleeve, so the ball drops in

Zach: the cradle's +Y arm "keeps snapping. it has to be bent for it to fit". His ball_plus's hub (r 8.0..9.95,
the ring the +Y 6704 rides on) stood from the ball's flat face at Y 24.5 out to 30.3, while the collar's face
is at Y 25.1. The −Y side gives under 1 mm, so the arm spread ~5 mm every time the ball went in.

His idea was to move the bearing into a cup inside ball_plus, as on −Y. It doesn't fit round the servo: the
gear tower fills the axis out to Y ≈ 26 with its gear bump at r 8.9, and the 6704's bore is r 10, so the post
can't pass between them; the servo would have moved back ~6 mm. A split collar with a cap would have put a
joint where the arm breaks. **Chosen (his pick): the hub is its own part.** It is cut off his ball, leaving a
1.5 mm socket keyed by a flat on the lens side, and printed as a sleeve with his hub's sizes and notch. The
sleeve goes in from outside after the ball, like the −Y stub, then the 6704 and post v3 as before. Cradle,
post, servo and bearings are unchanged (`fixes/plus_sleeve.py`, `checks/plus_sleeve_fit.py`).
The sleeve is a press fit in the 6704 (20.0 and 20.1 to try), stopped by a lip on its outer end that
touches only the inner ring: on the 19.9 slip of his hub the sleeve just turned inside a still inner ring.
**Superseded the same day:** the first, slip-fit sleeve (never printed), and its socket: 2.0 deep left 0.19 of
plate at the bottom of the face, and its gaps were under his 0.15 slide rule (now 1.5 deep, 0.15 a side, 0.3
to the floor; `checks/plus_sleeve_fit.py` rows 6 and 7).

Found on the way, not changed: the collar's shoulder (r 10.45 out) faces the 6704's turning inner ring as
well as the outer one; and the ribbon track's top lip reaches ~1 mm over the ball's widest point at the back.

## 2026-10-02: The cradle's wire ridge blends into the wall (looks only)

The round 1 cradle printed well. As a final touch Zach asked to even out the "snickers vein": the conduit
round the wire hole stood out of the −Y wall as a narrow ridge, with a notch where it left the collar. Its
smooth-union radius (`tree_parts_b.CONDUIT_K`) went 1.5 → 6 mm, so the ridge swells into the wall, and its
+Y twin follows. Every hole and clearance is cut after the blend, so none of them moved. It adds 720 mm³ on
the outsides, the surface moving out 1.1 mm at most, and removes nothing (`fixes/cradle_blend.py` lists each
lump). `wire_tube` gained a `pad`: its shortcut for far points sat 1 mm out and cut a crease into a wider
blend.

## 2026-10-02: Set 5's drum takes the wires round the ribbon's edge

Zach saw that the wires had nowhere good to go out of the cradle. The cradle's hole (round 1) lets them
out in front of the ribbon, where the ribbon bends down into the drum's bore. Set 4's drum hole starts
behind it. The 18 mm bore leaves the 16 mm ribbon only 0.7 mm at each edge, so the wires couldn't get
round. The cradle is printed and threads well, so the fix goes in the drum:
- **A notch in the bore wall** on −Y, from −150° to −72°. The wires pass the ribbon's edge there.
  ~~Out to r 12.3, flat floor at Z 3~~ **superseded the same day, before printing:** out to r 14, its
  floor sloping 55° down to the bore. The cradle's 22 mm groove lets the 16 mm ribbon sit 3 mm off
  centre, and at r 12.3 that left room for only a 1.4 mm bundle. The flat floor was also a 3.3 mm
  overhang, since the drum prints upside down.
- **A funnel** on the drum hole's mouth (7 mm across, 2 mm deep), following the hole's own line. The
  first cut was centred on the mouth and left a 0.26 mm ledge lower down.
- **Threading before the cradle is bolted down,** by eye. This replaces "thread last, blind".

Rejected: starting the drum's hole on its top face, outside the bore. Claude suggested it first. The
bore floor's edge and the chamber's top leave 3.0 mm, and the hole is 5 mm. Check: `wire_route.py`
row 7, a flood fill for the widest bundle that gets through. Lesson: `docs/lessons/2026-09-27-two-clear-cuts-need-not-meet.md`, second section.

## 2026-10-02: Test prints in PLA, the final head and drum in ASA

Every print so far has been PLA, and PLA stays for test prints. The final head and pan drum will be ASA,
for outdoor driving. An Ashby-style comparison of printable filaments found that stiffness per gram
barely differs between them (about ±20%). Heat, UV and impact toughness are what decide:
- PLA sags at about 55 °C. PETG (about 70 °C) sits just outside what sun plus the Pi's heat needs.
- ABS meets the heat and toughness needs but degrades in sunlight.
- ASA meets all three and prints well on Zach's enclosed Creality K2 Pro. At 1.07 g/cm³ it is about 20%
  lighter than the PETG-GF the sim assumes.
- PC and nylon-CF were rejected as harder to print, and nylon goes soft when damp.

Every tested fit (the zero-offset horn pocket, 0.15 per side on the 21 mm slide) was found in PLA. ASA
shrinks more, so print an ASA test piece of those fits before any final part. The sim still weighs parts
as PETG-GF; Zach said to leave that for now.

## 2026-10-02: The tilt servo's wires get their own route (round 1: stub and cradle hole)

Taping the tilt servo's lead to the ribbon spoiled the ribbon's fold (Zach). The lead gets its own hidden
way down instead:
- **The servo's own lead and plug stay coiled inside the ball,** behind the camera board on the −Y side
  (about 17 cm³ free, measured). Zach's Dupont jumper wires plug into it, and only they run down. This
  was his idea. ~~His plug has no visible latches, so it can't be depinned~~ **superseded 2026-10-02:** the
  Dupont-style split works on his servo's plug too, so its own wires can come out of the housing and
  might run down without jumpers (lead length unmeasured). This avoids cutting the
  lead. It replaced the plan to cut, solder and use a printed joint cover.
- **On the tilt axis:** a fixed hollow stub (`tree_parts_b.stub`) replaces both the −Y axle and the end
  cap. The ball turns on it, and the wires run through its middle, so they twist instead of bending.
  His socket is r 10.04 and the axle was r 9.95; that 0.09 mm is why the axle "doesn't fit". The stub
  is r 9.80. It is held by 3 × M2 × 6 in the cap's old holes, which also clock its wire hole.
- **The −Y bearing moved into the ball** (same day). Zach caught it: with the stub screwed down, nothing
  turned in the collar's 6704 seat, so a bearing there was dead weight. His fix: "a small divot inside of
  the minus of the ball to catch it", for "same bearing as the other side" (a 6704; he has 10 now). A cup
  inside his ball_minus's flat face holds the outer ring, which turns with the ball. The bearing presses
  in from outside until it stops on a lip. The stub runs through the inner ring and shoulders on it, and
  the collar is a plain bore (`fixes/ball_minus_cup.py`: `ADD_minus_bearing_cup`,
  `CUT_minus_bearing_pocket`). The cup stops 0.9 short of the camera board. The turning ring keeps 1.5
  off the stub and 1.2 off the cradle; the fixed ring keeps 0.55 off the ball.
- **A 5 mm hole down inside the cradle's −Y wall** (`WIRE_PTS`, `wire_tube`). It passes under the drum
  screw's head and ends in the plug chute's mouth above the drum's bore. The wall is only ~5.8 mm thick
  across its slope, so a 1.6 mm conduit ridge grows on its outside. A solid mirror of the ridge sits on
  the +Y wall, for looks (Zach: "for the sake of visuals ... put one on the other side as well").
- **The holes are sized for a bare Dupont pin beside two wires** (the shell comes off the threaded end).
  With the shells on, the 14 mm rigid housings won't take the bends in a hole that fits the wall.
- **Round 2 (pan coil set 4, built the same day at Zach's "lets do the next round"):** the wires roll in
  their own lane under the ribbon (`pan_coil_b.LANE_*`, `SHELF_T`, `DRUM_WIRE_PTS`, `BASE_WIRE_PTS`).
  - The lane is 3.5 tall, with its own wall at r 21, a 9 mm gap. So the moving U is ~3.6 mm radius
    instead of ~2 (Zach OK'd).
  - The ribbon sits on a fixed 0.8 shelf over the lane.
  - The floor drops 4.3. The bay's roof under the can was 7.6 thick, so the gears, the servo, the floor
    plate and the tab block don't move. The barrel's journal grows from 5 to 6.6.
  - The drum reaches down to be the lane's inner wall, standing 0.4 off the floor (set 3's touched it). A
    5 mm hole runs down its core.
  - The wires exit through a boss at −145°, 3 mm off the ribbon's slot.
  - 74 mm of wire in the lane gives the ribbon's 540° of travel.

Check: `head-v2/checks/wire_route.py`. Hand-off: `head-v2/fixes/wire_route_r1.py`. The fit view draws the
route (`fixes/cable_idea.py`).

## 2026-09-28: Pan coil set 3 is built on Zach's MG90S model

Zach printed set 2: "servo does not fit in there". The pan servo was the datasheet box: its length
(22.8) used as its height, a 4 mm shaft stub, and nothing past the case face. He then sent the MG90S
model he has been using ("it matches well", `head-v2/generator/pan-coil-b/MG90S.3MF`):
- the case is 22.4 tall;
- a 15 × 12.2 block, 6.0 tall, sits on the shaft end of the case face;
- the shaft tip is 10.0 past the face;
- the tabs' shaft-side face is 1.9 below the case face, and the tab screws are 26.86 apart.

The base and drum follow it (`pan_coil_b.SV_*`, `TAB_*`):
- **The gear plane sits 0.5 under the block,** 5.6 lower than set 2, as Zach suggested ("make the barrel
  a bit taller or send the stem lower"). The drum's barrel and the bay grow; the gears and floor keep
  their shape.
- **The tab shelf is at the model's tabs, 4.6 higher than the datasheet guess.**
- **The block and the shaft get a pocket and a channel out through the side window.**
- **The drum's side slot top goes from Z 0.5 to 2.0,** for Zach's servo connector (14 × 8, calipered).
  It jammed at 3.0 thick turning from the bore into the slot; 2.0 passes 3.5.

**The servo's +Y tab gets a slide-in tab block** (2026-09-29, Zach: "change that now please"). The
servo slides in through the window at that end, so there was no plastic under that tab, and its M2
pilot was cut in air (0% plastic round it, set 2 as well). A 15.4 × 6.7 × 5 block
(`pan_coil_b.tab_block`) follows the servo in on two rails, in grooves in the pocket's side walls that
end blind as its stop. The tab's own M2 × 6 then goes into it: 89% plastic round the screw, 3 mm of
thread. Control: rails 0.5 too wide for the grooves read BLOCKED.

Check: `head-v2/checks/pan_servo_fit.py`, with his mesh as the servo, seated and sliding in. Controls: the
servo 4.6 higher, and 1.5 lower while sliding in.

**Superseded:**
- set 2's base and drum;
- set 3's first cut, made the same day from the tilt servo's measured numbers (a Ø6.9 boss 5.0 tall,
  tabs 6.5 below the face): its tab shelf would have held his servo 4.6 too high.

Both are in `out/print-pan/superseded - */`.

## 2026-09-27: The cradle gets a plug chute and a 4 mm groove

Zach found the cradle's way down into the drum had no room for the ribbon and the tilt servo's plug
together. Measured:
- **The groove never opened into the ribbon track.** They met at a corner, with 0.00 mm of opening
  (`docs/lessons/2026-09-27-two-clear-cuts-need-not-meet.md`).
- **A rigid plug can't turn the groove's 6.3 mm bend at any slot thickness,** 3 or 4.

The fix (generator, `tree_parts_b.py`: `CHUTE_T`, `chute()`):
- **The groove is 4.0 thick** (Zach: "wire bundle is 3mm lets make it 4 so the head comes through").
  It keeps its curve, so the ribbon still lands on the drum's axis, where the 18 bore is wide enough
  for 16 mm.
- **A straight 4.0 chute runs beside it**, 50° from vertical and 22 wide. It goes from the bowl's
  floor behind the ball into the drum's bore, exiting at X −1.5. The plug is fed down it with the ball
  out. At 40–46° the two cuts left a fin between them, held only at the sides; 50° leaves none.
- **The chute leaves the groove's inner wall**, the one the ribbon bends round, as it was.
- **`TROUGH_T` stays 3.0**, because it also sizes the ball's ribbon slot.
- Cradle volume 55.61 → 55.02 cm³.

Check: `head-v2/checks/plug_passage.py`. With the plug's thickness taken as 3.0 plus the 0.2 ribbon,
a plug up to 18 long passes the cradle. The drum then limits it to 13 long, where its bore turns into
the side slot. Raising the side slot's top from Z 0.5 to 3.0 would pass 18. That drum change is not
made: set 2 may be printing, and the plug hasn't been calipered.

**Superseded:** the cradle with the 3.0 groove (set 1 and set 2's `cradle.stl`), kept in
`out/print-pan/superseded - cradle before plug chute/`.

## 2026-09-27: Head rev 2: the lens is centred on the board's holes

Zach's Fusion rev 2 (`head-v2/fusion/rev2-2026-09-27/`) booleans in the shipped fixes. It also:
- moves both camera-post tubes up 2.00 mm;
- removes the rib between them;
- reshapes the IR opening.

He explained the move: "the lens is directly center to the posts, your camera model had it sitting off
center", centred by hand.
- **The camera model's lens is centred on its holes** (`camera_dummy.py`, `LENS_OFF` 0). The photo
  value, 1.6, is kept as `LENS_OFF_PHOTO` for `camera_dummy.*`, because the rev-1 regression rows were
  run with it. New checks use `kit.camera(centred=True)`.
- **The pins place the board**, so the lens sits 0.40 above the tilt axis. The tubes are not nudged
  to fix that: it is inside his by-hand margin, and the lens clears the nest by 1.83 (was 1.95).
- **Tube axes: Z from fitting the tube tools, Y from his wall holes** (Y 14.70, Z 37.95 / 66.85).
- **The camera posts are regenerated** (`fixes/campost_rev2.py`). The pin tip steps down to 1.48
  inside his 1.78 wall holes.
- **The IR cutout is extended 2.0 toward +Y** at his request ("about 2 mm short on the left side",
  the post side). It is his 32 mm circle shifted, trimmed to Z 42.4–62.4 so it stays 1 mm off both
  tubes (`fixes/ball_plus_rev2.py`, `CUT_plus_ir_extend`).
- His export's 11 self-intersections and 8 non-manifold edges ship as they are, and are located in
  the README. Repairing them in pymeshlab opened a hole every time.

**Superseded:** the rev-1 camera posts (`head-v2-snap`), made for tubes 2 mm lower.

## 2026-09-27: The pan coil comes apart to go together (print set 2)

Zach asked how the small gear gets into its hole. It couldn't. Set 1 (the first pan-coil print set) had
the drum's gear moulded on, 22.6 mm across, below a 10.5 mm journal and a 17.2 mm bay top hole. The
gear bay was a closed box, so the 43.3 mm input gear couldn't get in either. Every pair check read zero.
In `head-v2/generator/generators/pan_coil_b.py`:
- **The small gear is its own part** (`gear_out`). The barrel steps from r 5 to a D-shaped r 4 seat
  below the journal (flat at 3.2, 0.15 slide per side). The gear pushes up onto it from below, clamped
  to the step by one M3 × 8 button head through a 1.5 mm web. **Superseded 2026-10-09 (set 8):** the seat
  snapped when the screw was tightened; it's a square now, and an M3 × 12 threads above the step.
- **The gear bay's floor is a separate plate** (`floor`, below Z −32) on 4 × M2 × 6 into corner bosses.
  Both gears go in from underneath. Holes under both axes: the M3 head turns in one, and a driver
  reaches the horn screw through the other.
- **The well and the gear bay print as one part** (`base`). Zach picked this over keeping them
  separate: nothing on the well (2 mm walls, the coil behind them) could take a screw. The bay's cuts
  are applied to the bay alone, so the servo pocket doesn't bite the bearing seat.

Print-in-place (Zach's suggestion) doesn't work for the drum: the 6809 has to go onto the drum from below
before the drum enters the well. The input gear's horn needs the open bottom anyway.

Found in the same pass, before set 2 printed, and fixed:
- **The gear pair had zero play.** It was drawn at exactly the pitch centre distance, with teeth
  touching both flanks at every angle. `GEAR_GAP` takes 0.3 off the small gear only, so a printed
  set-1 input gear still meshes: 1.9° of drum play as drawn.
- **The 6809's inner race sat on the fixed ledge.** The deck ring's top was solid under both races.
  It is relieved 0.4 deep from r 20.5 to 26.0, so only the outer race lands.
- **Bearing fits: seat 58.1, hub 44.9.** Both were drawn at exactly 58 and 45. The values follow the
  6704 tilt seats' +0.1 / −0.1 precedent. Untested on this bearing.
- **The drum's bearing shoulder is a sharp step.** A 1.5 blend at the hub-to-disc corner stood ~1 mm
  proud all the way round, where the 6809's bore edge seats (30 mm³, the first time the bearing was
  checked against the drum).

`pan_coil_b_check.py` now slides each part in along its real path (`assembly()`), and measures gear
play (`gear_play()`) and what each race sits on (`bearing_races()`). Its negative
control, `--broken`, puts the gear back on the drum and the floor back in the bay.

**Superseded:** set 1's separate well and gear bay, and the drum with its gear moulded on
(`head-v2/out/print-pan/superseded - set 1, can't assemble/`).

## 2026-09-27: MuJoCo for simulating the head, not Isaac Sim (for now)

For moving the pan/tilt head by hand and later training on it, the head is modelled in MuJoCo
(`sim/mujoco/`). Isaac Sim was the other candidate: Control's roadmap plans a ROS 2 twin in it.
- **Isaac Sim pins old NVIDIA drivers**, rolling the machine's driver back about ten versions. Zach
  doesn't want that. MuJoCo needs only OpenGL, and the pip install touched nothing already installed.
- **It's light.** It runs on the CPU and is quick to fiddle with. The RTX 5070 has 12 GB, which is
  tight for camera-based training in Isaac.
- **Isaac isn't ruled out.** The same joints, masses and meshes can become a URDF for Isaac Sim when
  learning from rendered camera images needs it.

The first model is two servo joints plus the 2:1 pan gear pair. Its masses are guesses until the
slicer gives PETG-GF grams. A finding from it: the tilt piece balances within about 1 mm of the tilt
axis, so gravity costs the tilt servo almost nothing.

## 2026-09-27: Seam pins and camera posts are medium

Zach doesn't need the stiffness test: medium, for the seam pins and the camera posts both. The 3MF
plates already carried medium (`PIN` in `fixes/plate3mf.py`, `PIN` and `CAM` in
`fixes/plate_campost.py`), so nothing was rebuilt. The soft and firm STLs still build; they're just not
the pick.

## 2026-09-27: The cradle bolts onto the 360° pan coil's drum

The cradle (`fork`) no longer sits on a pan-servo pedestal (`roots`): it bolts straight onto the pan
coil drum's mounting disc (both Ø51, meeting at Z 10.5). In `head-v2/generator/generators/tree_parts_b.py`
(`PAN_COIL = True`):
- **3 × M3 × 12** at r 20, 0/120/240°: a 3.4 clearance through the bottom 5.5 mm, and a 6.4 head recess
  opening into the bowl. They are driven from above before the ball goes in. The cradle is 15–16 mm
  thick there and open above (probed).
- **The ribbon groove comes down on the centre line** into the drum's 18 mm bore. It used to land 9 mm
  forward, at the bore's edge. The bend finishes inside the bore, at a tightest radius of 6.3 mm, safe
  even if the ribbon calipers at 0.3. The ribbon's full 16 mm width is clear along the whole path
  (probed).
- **The pan-horn pocket and the Ø5.6 shaft hole are gone.**

Checks: `build_b.py --check` is green, including ball vs nest at every tilt. `pan_coil_b_check.py`
reads 0 clashes. The bolt and ribbon probes read open on the new cradle and closed on the old one,
their negative control.

**The ribbon needs no twist.** It lies across Y all the way down, and one soft 45° fold at the drum's
side slot turns it on edge. The fold is made by hand with the drum out. The pan-coil brief's §5.0
twist problem assumed no folds at all. The drum goes on with its side slot facing forward (+X): the
bolt pattern allows three ways round.

**Superseded:** the pedestal cradle, with the pan horn pocketed in its underside (`PAN_COIL = False`
rebuilds it).

## 2026-09-27: Mid-cable folds in the camera ribbon are allowed

Zach, clarifying what he meant on 2026-09-18 when he turned down a 45° fold. The rule is about where
a fold goes, not about folds as such:
- **Never fold the stiffened end,** the connector section with the plastic backing that must stay
  straight to plug in.
- **Don't design a fold that has to be made first and then threaded through a tight space.**
- **A fold in the middle of the cable is fine,** made in place where there is room. Keep it soft
  (rounded, not pressed flat), and only where the cable never flexes: never in the tilt loop behind
  the ball or in the pan coil.

This matters for the 360° pan coil. The ribbon has to turn from flat to on edge between the ball and
the coil, and a quarter twist wants ~40 mm of run where only 21 mm exists (pan-coil brief §5.0). A
mid-cable fold in the stretch that turns with the head does the same job in almost no length.

**Superseded:** "no folds in the flat cable, ever" (2026-09-18, in `docs/lessons/2026-09-18-flat-cable-and-driver-access.md`
rule 1 and the variant-B notes). That over-read his objection, which was about folding the stiffened
end to fit it through a hole.

## 2026-09-26: Camera board held by snap posts pushed in from outside

Zach's rev 1 holds the camera board with two screws from outside, through tubes to the board's two +Y
outer holes. The heads would have stood proud of the ball, like the seam screws that jammed it. Two
snap posts now fill those tubes instead. Each is a 1.8 pin through the board, a shoulder that presses
the board onto his wall, barbs that click behind a step in a thickened tube, and a head cut to the
sphere 0.2 under the surface (the nest is 1.5 out). The long (upper) post is 0.4 thicker, so it can't
go in the lower hole, where it would stand ~1 mm proud. (`head-v2/fixes/campost.py`)

He asked twice for other ways. What was checked:
- **A pin from inside, behind the wall:** it can only push the board forward, off the wall, onto the
  tube ends, so the board isn't clamped flat. Its snap socket would be a 7 mm cantilever off the wall,
  which can't print seam-down without a fin. And it is ~15 mm deep past the servo box to reach.
- **Posts fixed on the wall, board snapped over them:** with the front tubes and rail removed, the
  board can come ~2 mm forward (measured). But a snap tip that passes the board's 2.0 holes has
  prongs ~0.6 mm thick, too thin for FDM. This reopens if the holes calliper at 2.5 or more.
- The outside holes aren't new: they are his screw tubes, now filled flush.

## 2026-09-26: ball_plus ships as a sewn STEP

The finished parts ship as STEP solids so Fusion opens them as bodies. ball_plus's exact BREP (his
facets fused with the tubes' exact surfaces) loses 490 mm3 through ShapeFix and every STEP reader.
The ball_plus STEP is therefore sewn from the checked STL, all planar facets like his own export. It
round-trips exactly. The other parts write straight from their BREPs. (`head-v2/fixes/step_models.py`)

## 2026-09-26: Seam-pin STLs dropped onto the bed

`print_export.py` sized the pins with `BRepBndLib.Add_s`, which gives a loose box on their curved
noses. The pins shipped 0.50-0.59 mm above z = 0. `fixes/pins_on_bed.py` moves them down; new code
sizes with `AddOptimal_s`. The shapes are unchanged.

## 2026-09-26: The CAD moves out of FPVTank_Control

The Pi `git pull`s Control. Its `docs/chassis/` held 115 MB of CAD, against under 1 MB of robot code,
and every regenerated mesh rode along to the Pi. Physical design now lives in this repo; Control
keeps the code and the robot docs. The plan is in `docs/reorg-2026-09/MOVE-PLAN.md`. Done 2026-09-27
(phase B): the generator is in `head-v2/generator/`, the chassis parts are in `chassis-v1/`, and
Control holds no CAD.

## 2026-09-25: Post v3, with a stop plate and the servo's centre screw

Nothing held the ball along the tilt axis: it slides about 0.6 mm either way between the cradle's
collars. Pressing Zach's post on pushed the ball away, and only 2.1 mm of the servo's 4 mm spline got
into the post.

Post v3 reaches 0.76 mm further in and has a 1.5 mm stop plate. The servo's centre screw pulls the
spline onto the plate, which centres the ball: 3.5 mm of spline in the post, and the post's end 0.5 mm
off the servo's head. (`head-v2/fixes/post3.py`)

## 2026-09-25: The snap pins get a stop

Zach found on the test block that the first pins could slide 0.75 mm deeper after clicking. One could
end up too deep in the first half and never click into the second. The pins now have a round nose that
reaches the end of the hole. Only the pins changed; the sockets didn't.

**Superseded:** the first pins, still kept as `snap.pin(nose=False)`. They are the negative control in
`checks/freeplay.py`.

## 2026-09-25: Snap pins replace the seam screws (ball rev 2)

The ball curves away under each screw head. A head's outer edge stood about 2 mm proud of the ball,
with the nest only 1.5 mm away, so the screws jammed the ball. The screw holes are now plugged.
Three separate pins, printed lying down, snap into sockets in both halves and pull apart by hand.

**Superseded:** rev 1, seam screws plus a front M3 post (`archive/head-v2-rev1-screws/`).

## 2026-09-25: Zach's Fusion model is the source of truth for the ball

His revision (exported 2026-09-24):
- turned the tilt servo 90° and boxed it in plates;
- stops the servo's case top on a plate at Y 21.24;
- puts the camera board on the front of his wall, at X 10.5.

Fixes are applied to his STLs as exact booleans, and handed back as named tool bodies he can apply in
Fusion. The generator (`tree_parts_b.py`) doesn't have his revision. Porting it in was offered and
hasn't been answered.

## 2026-09-19: Horn pockets use zero offset

This is Zach's bench result: subtract the model of the horn he owns with no size change, and leave
1–2 mm for the screw. It prints as a tight fit. It applies to horn pockets only; a 21 mm slide needs
0.15 per side.

**Superseded:** "+0.2 mm all round", from the ball-head validation handoff. It was never tested.

## 2026-09-18: Head v2 is variant B, the ball in a nest

There were three forks:
- A: the tilt servo in an arm (`tree_parts.py`);
- B: the tilt servo inside the ball (`tree_parts_b.py`);
- C: a fixed hood (`tree_hood.py`).

Zach picked B. A and C are superseded, not deleted. Two standing constraints from him:
- No folds in the camera's flat cable, ever. Every turn is a drawn-out curve.
- The cable is paper thin, so give it space. The 8 mm rolling-loop gap is deliberate.

## 2026-08-03: Fusion for design, Blender only for mesh surgery

Zach chose Fusion 360 over Blender for the v2 design. Blender stays for editing downloaded STLs.
