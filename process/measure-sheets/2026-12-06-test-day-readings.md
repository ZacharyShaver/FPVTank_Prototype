# Mule Test Day readings, 2026-12-06

Zach's readings as he gave them, test by test (`process/plans/2026-12-06-mule-test-day.html`).

## Before anything
- Drive pack: 8.0 V (2S, full is 8.4): no charge needed.
- Scales: both arrived. The kitchen scale tops out at 11 lb (about 5 kg); it takes tests 2 and 3, the hanging scale takes test 8.

## 1. Which wheel is which
Each wheel turned by hand toward the Pi end (Pi end facing him). Log: `2026-12-06-enc-wheelnames.txt` (columns in the old names FR FL RR RL).

| Robot wheel | Pins (A/B) | Old name | Sign forward |
|---|---|---|---|
| front-right | 25/26 | RL | + |
| front-left | 19/18 | RR | − |
| rear-right | 32/33 | FL | + |
| rear-left | 23/22 | FR | − |

The old names were turned half round (from before the Pi end became the front). Turning the front-right wheel dragged the rear-right
about a quarter turn: the two motors on a side, in parallel on one ESC, back-drive each other with the power off.
Fixed in `FPVTank_Control/firmware/esp32_encoders/main.py` (names, left side's sign flipped), flashed on his yes; check: the
front-left rolled forward by hand read +676, the only column that moved.

## 2. Weigh and balance
- Whole mule, Pi bank in, drive pack out: 1,993 g. With the drive pack: **2,100 g** (pack about 107 g). Prediction 2.5-2.8 kg: missed
  low. The sim has 2,452 g.
- Pi end's wheels on the scale (a larger plate on it, centred and zeroed), the far end on a book: **about 1,144 g**, 54.5 % on the Pi
  end. Prediction "a little over half on the Pi end": held.
- Axle to axle: "about 190", then "205 mm?" by tape-less eye (estimates). By caliper: the gap between the two tyres on one side at axle
  height, **142**, plus the wheel's 67.5 diameter (the model's) = **209.5**; the floor drawing has 210.
- Balance point: 54.5 % of 209.5 = **114 mm from the far axle** (95 from the Pi end's axle), about 9 mm toward the Pi end from the middle.

## 3. Stall pull (front-right shaft, torque arm level, tooth at 75 mm on the kitchen scale)
- The drive code's ESC "right" turns the robot's **left** with the Pi end in front, and its "left" the right: the ESC side names are
  turned half round too (found by the encoders on the first nudge). On the code's "left", forward (toward the Pi) is **below** 1500:
  1600 turned the right wheels backward 500 counts and lifted the arm.
- First tries: the first video came through at 480 x 360, too small to read the scale; I then read a photo from above as the arm
  hanging down, which it wasn't (his side photo: level, the scale flat on the table). Readings below are with the arm level.
- 1400 us, 3 s (video 20261206_130348): the scale read 121 rising, **160 peak, held 158 g**, 139 as power fell, back to 0. The arm's
  shaft moved 3 counts (held); the free rear-right spun 1,544. Torque: 0.158 kg x 9.81 x 0.075 m = **0.116 N m at 1400 us**.
- 1000 us (full forward on this side), 3 s, three runs (video 20261206_130559, the first run): the scale read 68, **388 peak**, then
  303, 278, 298, 249, 244, 233, 222, 211 and **200 held** to the end, 0 after. The arm stayed level in the video, but the encoder on its
  shaft counted 10,163, 11,004 and 11,335 on the three runs (about 8 turns in 3 s; the free rear wheel 14,000 a run): **the shaft
  turned inside the arm's D-bore.** So the 200 g hold is the bore's rubbing, not the motor's stall. Full-power stall is above what the
  arm could pass: at least the peak's 0.388 x 9.81 x 0.075 = **0.29 N m** (that peak may hold some knock as the push arrived).
  Prediction (0.20 kg at 75 mm, 0.15 N m from the seller's table scaled to 8 V): beaten. The sim's 1.0 N m is neither confirmed nor ruled out: this is a floor, not the stall.
- The listing, read by Zach on his phone (12-06): "Robust 1.5 NM Rated Torque". 1.5 N m from a 37 mm motor at 330 rpm would be about 50 W
  of output, several times what the motor can give: almost surely **1.5 kg cm = 0.15 N m, rated (all-day) torque**, not stall. Stall is
  usually several times rated, so 0.45-0.75 N m at 12 V, about 0.3-0.5 at 8 V: the 0.29 floor fits. The 0.22 N m "stall" taken from the
  listing's table on 11-29 may be the same kind of number. The hex arm's run settles it.
- **The hex arm** (`torque_arm_hex.py`, arm B (two notches, 0.15 a side), on the front-left coupling, pointing past the Pi end, tooth down on the kitchen scale at 75):
  - 1600 us, 3 s: **136 g held** (138 to 135), 0.100 N m. The free rear-left turned only 35 counts: with its partner stalled, this
    channel at crawl barely moves the pair (this morning, both free, 413 counts in 1 s).
  - 2000 us (full), 3 s, three runs, then three more: the arm held (its shaft 18, -8, -9, then 0, 1, 0 counts); the free rear-left
    13,060-13,730 counts a run. Zach: "getting around 800", then, the second set, "first topped out at 838, second 870" (the third not
    read; his phone app won't send videos that long). **0.838 and 0.870 kg x 9.81 x 0.075 = 0.62 and 0.64 N m per motor at 2S.**
  - Against: the hex arm's prediction 0.4-0.8 kg (just over); the listing's rated 0.15 N m (about 4x: rated, not stall); the sim's
    1.0 N m (L39): the real motor is about 0.63, **the sim about 1.6x strong**. At 0.63 N m and a 33.75 radius each wheel pushes about
    19 N, four about 75 N (7.6 kgf) against the grip's 1.2-1.9 kgf on a 2.1 kg robot: on the flat the mule is grip-limited.

## Test 4: straight runs

- Pack 8.0 V on the drive; Pi on its own bank (it was off and rebooted before run 1; `vcgencmd get_throttled` 0x0 before and after every run).
- Method (Zach's floor, 12-06): a tape line on the robot's left. Start with both left wheels flush to its edge; after the run, measure the
  gap from the edge to the front-left and rear-left wheels, and the rear-left wheel centre's travel (tape measure, along the tape).
  Equal gaps would be a crooked start; unequal is a turn: (front - rear) / 209.5 wheelbase. He puts the tape at about +-4 mm.
- Convention settled with him: the Pi end is the head; left and right are the robot's, standing behind it facing where the Pi looks.
- Encoder names checked by hand: he spun the front-left (left side, Pi end) forward; FL +2,275, RL +101 (back-driven), right side 0.
- Runs, 2 s each, `~/bench-scratch/straight.sh` (logs `enc_straight_<tag>.txt` on the Pi):

| run | throttle | counts RL RR FL FR | right over left | tape (rear-left centre) | rear gap | front gap | turn |
|---|---|---|---|---|---|---|---|
| t30a | 0.3 | 2870 2916 2883 2910 | +1.3 % | 17.9 in = 455 mm | 6.9 | 12.5 | 1.5 deg right |
| t60a | 0.6 | 5458 5604 5511 5600 | +2.1 % | 34 in = 864 mm | 35 | 53 | 4.9 deg right |
| t100a | 1.0 | 9106 9369 9191 9369 | +2.4 % | 57.2 in = 1,453 mm | 105.4 | 134 | 7.8 deg right |

- Distance: run 1 sets the scale, 0.158 mm a count (left side); it then predicted run 2 at 868 (tape 864) and run 3 at 1,447 (tape 1,453):
  **the left encoders read distance within 1 %**. That is a 64.6 effective wheel diameter at 1,300 counts a turn (model 67.5), or the counts a turn are a little off.
- Drift: always right. First read as slip growing with power; but the runs also grew in length, and per metre the turn is 3.3, 5.7 and
  5.4 deg (run 1's 5.6 mm gap difference sits inside his +-4 mm, so it is 1.5 +- 1.5 deg). Within the tape's error **the turn is a steady
  ~5.5 deg a metre, at every power**: that fits a fixed geometric cause as well as slip. Zach's suspicion (12-06): the floor's sag. The 2.6
  floor sags between the axles and folds along a row of holes (his, 12-06), which tilts the motor brackets and can toe a wheel. The right
  side counting 1.3-2.4 % more while losing ground fits either. The test: the same full-power run on the thick floor
  (`mule_floor_thick.py`, prediction 7 there); if the turn drops, it was the sag. The rear gaps match a pure curve from a square start
  (run 3: 99 expected, 105 read). Encoders alone mis-read the heading: they'd say a left turn.
- Page prediction at full (1.1-1.4 m, drift under 5 cm): distance just over (1.45), drift far over (134 mm at the front-left).
