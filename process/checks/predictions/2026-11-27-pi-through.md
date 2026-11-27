# Predictions: the Pi box (2026-11-27)

Written before the print. The box is his bored rpi5 base from the last robot, unchanged inside (its bottom 9 mm is the 11-08 ring test),
with a 0.7 plate under it, four floor screws into nuts, four posts and a sunk-head top (`pi_through.py`). New today, from his photos: a
slot in the top for the IMX219 camera cable, over both camera sockets and open to the HDMI-side edge; no USB-C opening (the Mini560 Pro
feeds GPIO pins 2/4 and 6, his word). Box floor down, no pegs; top face down with supports in its head pockets.

The HAT's PCIe ribbon past the SD-end edge (the wall is 2.85 off it) is waived by Zach, 2026-11-27: "PCIe ribbon is flexible enough to be
pushed into the wall if it were to sit into something".

| # | Observable | Expected | Confidence | Rests on |
|---|---|---|---|---|
| 1 | The Pi stack drops onto the rings | seats as in the ring test, heads in the bores, no rock | 85 % | the ring test, "perfect fit" (11-08) |
| 2 | The box on the floor piece, four M3 x 8 into nuts | lines up on the holes and won't budge | 80 % | the overnight boxes and the IMU cradle on screws alone |
| 3 | The HAT's PCIe ribbon at the SD end | clears the end wall, or flexes against it with the Pi still seated flat | 75 % | his word: it flexes; the photo reads about 2 against 2.85 |
| 4 | The camera cable plugged in, top lowered | the cable slides into the top's slot from the edge, rises straight, no crease at the connector end | 75 % | the slot 3 clear of the sockets each side, open to the edge |
| 5 | The Dupont plugs, power on pins 2/4 and 6 among them | stand up through the header slot; the wires leave to the GPIO side | 80 % | the slot over his header, as the 11-08 lid's notch |
| 6 | USB and Ethernet | reachable through the base's own windows | 85 % | the base his last robot used |
| 7 | Printing the box floor down | the base's vent slots and port windows print with supports he can pick out; nothing inside to clear | 65 % | overhangs.py lists the slot tops (5.6 mm2 each) and two HDMI-side window tops; not printed whole before at this height |
| 8 | The top's head pockets (under test) | the M3 x 10 heads sink flush; the pocket supports pick out | 75 % | as the ESC and pack tops (11-27: flush) |
| 9 | Upside down, top on | the stack lifts up to 6 mm onto the top and rattles | 60 % | nothing holds it down but the top, 6 over the HAT (named load: a flip) |
| 10 | Heat, Pi under load with the top on | not throttled in a 10 minute load (`vcgencmd get_throttled`) | 50 % | the Active Cooler under the HAT; the base's slots and the two top slots are the air path; not modelled |

## Scored 2026-11-27 (Zach on the bench)

| # | Result |
|---|---|
| 1 | **pass**: "yes" |
| 2 | **pass**: "yes" |
| 3 | **pass**: "yes" |
| 4 | **pass**: "yes" |
| 5 | **pass**: "yes" |
| 6 | **pass**: "yes" |
| 7 | **pass**: "came out well supports were a bit stiff but its fine" |
| 8 | **pass**: "yes" |
| 9 | **as predicted, and a fault**: "theres a good chunk of space you can move it up and down". It can't be screwed to the floor: "the standoffs for the hat take up the spot". His fix: "It will need to actually be held down in some way or something maybe some parts that reach down on the lid portion." L37 |
| 10 | not tested: his offer, "We can do a throttle and heat test with the next print or try it out now" |
