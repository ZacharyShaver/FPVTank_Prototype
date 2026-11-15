# Predictions: the pack stack with corner lead slots (`twin/pack_stack.py`, 2026-11-14)

**Written after the start, not before** (R5 slipped: the box plate was started on Zach's "beds clear", and
this file followed in the same session, before any result). The rig plate hasn't started.

The 11-11 pack stack with each end's lead window moved to a corner slot from his caliper (L23), the rig's posts without an
end leg at the lead corners, and both plates sliced for grip (L24): bed 60 C, brim 8, first layer 225 C at 35 mm/s, fan
off for 3 layers. Plates: box + top 1 h 22 min, 56 g (printing); rig + lid 1 h 24 min, 46 g (uploaded).

| # | Observable | Expected | Rests on |
|---|---|---|---|
| 1 | The first layers, both plates | corners stay down; no lift at the box rim's ends or the rig's corners | the grip settings, untested; his plate washed |
| 2 | The pack goes in, main lead up, either end first | yes; both leads drop into the corner slot | which corner, read off his photo (main lead up, notches on the right), not measured |
| 3 | The leads leave the box and the rig | straight out, not pinched, past the posts, with no bend forced in the first 10 (main) or 5 (balance) | his notch caliper; his "maybe" on the straight runs |
| 4 | The pack along its length | stopped by the end walls (16 mm of wall left across it); no more play than the 0.25 a side | the end walls standing beside the slots |
| 5 | The slot's bridge (9.75 over the slot, the box printed mouth down) | prints clean or with a little sag | the ESC boxes' bridges |
| 6 | After drops and a hard kick | the box still on its holes, never against a post (2.0 off) | pegs 4.6 in 5.1, 0.25 of play (from 11-11 #2) |
| 7 | Upside down, shaken | the pack doesn't rattle | the clips' 0.75 squeeze (from 11-11 #3) |
| 8 | The rig's lid screws, M3 x 12 | thread by hand into 3.1, pass 3.5, hold | the screw plate (from 11-11 #4) |

## Scored 2026-11-14 (box plate; Zach: "everything fits well but the part is slightly too long ... about 3 mm of space")

| # | Result |
|---|---|
| 1 | **pass**: corners stayed down (Zach 2026-11-15: "on everything lately"; the hot-water wash) |
| 2 | **pass**: the pack and its leads fit |
| 3 | pass (his "everything fits well") |
| 4 | **fail**: about 3 mm of play along the length, not 0.5. Cause: the length is his model's bounding box (141), never calipered here; `part_boxes.py` had flagged it "Not calipered", and the 11-11 manifest took his "calipered in the past" as the source. The gate row is now an estimate until the body is calipered |
| 5 | **pass, slight sag**: "about 2 layers taller in the middle of that sag than the rest" (about 0.4 mm) |
| 6-8 | rig plate not printed |
