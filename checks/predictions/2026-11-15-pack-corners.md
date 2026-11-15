# Predictions: the pack box on corner plates (`twin/pack_corners.py`, 2026-11-15)

Written before the start. The 140 box printed mouth up with a 3.0 plate at each bottom corner over the grid hole (±75, ±22.5); M3 x 10
down through each plate and the floor's own 5.1 hole into a nut under the floor; no pegs. Top as the screwed box: four M3 x 12 into
corner posts. Plates: box + top 1 h 31 min, 59 g, supports off (K51 finds nothing hanging); floor piece 43 min, 22 g.

| # | Observable | Expected | Rests on |
|---|---|---|---|
| 1 | The box on the floor, four screws and nuts tight | no slide by hand; after drops and a kick, still where it was | clamping alone: the screws have 1.05 a side in the 5.1 holes. Untested |
| 2 | The corner plates | no crack at the post or wall when tightened or dropped | nothing tested: a 3.0 plate off a post |
| 3 | The nuts | seat on the 5.1 holes and don't pull in when tight | Zach's photo 11-15 (one nut, hand tight) |
| 4 | The pack along its length | 0.5 to 1.5 mm of play; in without force | 140.5 inside, his caliper 139/140 (the 11-14 box's play not yet reported) |
| 5 | Nothing sags: slot tops, post pilots, ridges, plate edges | clean, no strands | K51: no overhang on the box, top or floor piece |
| 6 | First layers, mouth up | corners stay down | the grip settings (not yet scored, L24) |
| 7 | Upside down, shaken | the pack doesn't rattle; the box doesn't move | the clips' 0.75 squeeze; #1 |
| 8 | Drops with the pack in (`twin/drop_fem.py`, a 300 g pack, not weighed) | upright: nothing. Side or upside down: the first crack at a corner plate's root, where it meets the post; then a post's foot; then the long wall along the floor. Breaks from about 27-60 g of landing (thin skins to solid): a 30 cm drop onto a hard floor is roughly 60-300 g, so expect a plate root to crack | voxel FEM (beam-theory checked); the top piece and the screws' slip not modelled; landing g not measured |

## Scored 2026-11-15, afternoon: not printed

The plate was sliced but never started. The drop sim (#8, `twin/drop_fem.py`) cracks a corner plate at its root at about 27-60 g
of landing, under what a 30 cm drop onto a hard floor gives (roughly 60-300 g). Zach then asked for the screws to go through the
box's own peg spots instead (`twin/pack_through.py`, an M3 x 8 down through the peg spot into a nut under the floor).

| # | Result |
|---|---|
| 1-7 | not printed: replaced by the screws through the peg spots after the drop sim (#8) |
| 8 | not printed: the drop sim's own verdict (plate roots first, 27-60 g) is why; no bench reading |
