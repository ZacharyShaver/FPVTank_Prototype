# Predictions: the ESP32 box with end stops (2026-11-27)

Written before the print. The 11-22 box (overnight plate) let the board slide about 2 mm along its length (Zach, L33): the USB socket
sits inside the cable window, so that end stopped only on the wall 1.25 past the board's edge. This box adds four stops on the board's own
end edges, 0.25 off them, rising from the floor to 1.0 over the board (`esp_through.py`, `stops()`), so the board locates on its 54 length
at both ends. Printed floor down, no pegs, no supports (`floor_down.py`: `esp_box_floordown.stl`). The top doesn't change: the 11-22 top
goes back on. **Supersedes** the 11-22 ESP32 box.

| # | Observable | Expected | Confidence | Rests on |
|---|---|---|---|---|
| 1 | His ESP32, pins up, into the new box | drops in by hand, no force; slides about 0.5 end to end, as across it | 75 % | his 54 caliper; the walls' 0.25 on this board's width ("fine", 11-27) |
| 2 | Shaken along the board, top on | no knock end to end | 70 % | 0.25 a side, as the width |
| 3 | The USB cable, board seated | plugs in past the stops beside the window | 80 % | the window unchanged; the stops 1.5 off a 10-wide plug |
| 4 | The module end | the module clears its stops; the board's edge bears on them | 80 % | 1.5 clear of the listing's 18 (his photo about 18.6) |
| 5 | Floor down, no supports | the stops print clean, nothing inside to pick out | 85 % | overhangs.py: none; the overnight boxes printed this way |
| 6 | The 11-22 top on the new box | screws down as before | 90 % | the top is unchanged; the stops end 2 under its ring |
| 7 | With a TPU clip under the top, shaken upside down | no rattle up and down | 60 % | the clip's 3.0 room, as the ESC box; not yet tried in this box |

## Scored 2026-11-27 (Zach on the bench)

His verdict: "the ESP32 box was good enough. I think that it could use like a tiny bit of move either way, but it should be fine."

| # | Result |
|---|---|
| 1 | **pass**: in by hand; snug, "could use like a tiny bit of move either way, but it should be fine" (the 2 mm of 11-22 gone) |
| 2 | not tested: not checked on its own; his verdict on the box, "good enough ... it should be fine" |
| 3 | **hard**: "I don't think it's going to be easy to plug a micro USB into this thing, but it's possible. The play from the rubber piece on top lets it like bend enough to where you can fit a USB in there." Likely cause (my reading, not measured): the socket sits on the floor at the window, and a plug's body is taller than its socket, so the plug meets the floor unless the board tips up on the clip. L36. His call: "it's fine for now" |
| 4 | not tested: not checked on its own; his verdict on the box, "good enough" |
| 5 | not tested: not checked on its own; no fault named |
| 6 | **pass**: the top and its TPU clip were on ("the rubber piece on top") |
| 7 | not tested: not checked on its own; he named no rattle |
