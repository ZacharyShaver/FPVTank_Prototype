# Predictions: the overnight plate (2026-11-22)

Written before the start. One plate on the new PEI, no brim: the PCA box again (`pca_through.py`, the box only: the first fused to its
inside supports), the ESP32 box and top (`esp_through.py`), and two vented pack boxes with their tops (`pack_vent_box.py`). The boxes
print floor down with no pegs (`floor_down.py`): nothing hangs inside them and no support goes in. Tops print face down with a little
support in their head pockets. The Pi box was taken off the plate (Zach, 2026-11-22: "start without"): its gate wants a photo of his Pi
stack first; it waits for the next plate.

| # | Observable | Expected | Confidence | Rests on |
|---|---|---|---|---|
| 1 | The boxes, floor down | come off clean, nothing inside them to pick out; the floors flat | 80 % | overhangs.py reads nothing hanging on all three; the IMU cradle printed this way |
| 2 | Each box on the floor piece by its screws alone, no pegs | lines up on the holes and won't budge once tight | 75 % | the IMU cradle's two screws ("no way its going any where") |
| 3 | His PCA case into the new PCA box | presses past the ridges by hand, as the 11-10 box | 80 % | the same inside |
| 4 | His ESP32 pins up, plugs on, top down | rests flat on its module and USB; the plug rows pass the 3.4 slots | 70 % | his sheet; the jumper photo (no tab) |
| 5 | Each pack box and its new top, a pack in | slides in by hand; the top sits flat on the clips | 70 % | 138 inside, tested 11-15; the clips' 2.6 room |
| 6 | The tops' head pockets | the M3 x 10 heads sink flush; the pocket supports pick out | 70 % | as the ESC tops |
| 7 | A long print on the new plate, no brim | nothing lifts overnight | 80 % | the cradle, PCA and earlier prints on it |

## Scored 2026-11-27 (Zach on the bench)

Printed 11-22 20:18 to 11-23 01:14 (4 h 52 min).

| # | Result |
|---|---|
| 1 | **pass**: "They came off cleanly. Bottoms are clean enough", floors flat. His note: the pegs may not be needed with a print this clean, "especially for ones that are normally going to be stacking on top of something" |
| 2 | **pass**: "Yes, it does that" |
| 3 | not tested: no case base on hand (it gets stuck once pressed in, "impossible to remove"). Zach: the base stays a separate piece, since the board's screws go into it; "it's fine if it sticks" |
| 4 | **pass** on the rest and the top ("It fits all right", width fine); **fail** on the hold: "about 2 millimeters off going back to front", it shakes about. The model reads 1.5: the USB socket sits inside the 13 mm cable window, so at that end the board stops on its bare edge, 1.25 short of the wall (0.25 meant). Escape C30 |
| 5 | **pass**: the pack slides in by hand; the top sits flat |
| 6 | **pass**: the heads sink flush |
| 7 | **pass**: finished, nothing lifted (the new PEI plate) |
