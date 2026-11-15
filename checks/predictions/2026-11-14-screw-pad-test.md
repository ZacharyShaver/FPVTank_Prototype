# Predictions: screw pads (`twin/screw_pad_test.py`, 2026-11-14, night)

Written and committed before the start. His M3 button heads cut their own thread in 3.1 holes in pads under a 2.6 floor; no nuts.
Plate: strip + 4 coupons, 27 min, 12 g, grip settings.

| # | Observable | Expected | Rests on |
|---|---|---|---|
| 1 | B12 (7.4 of thread) and A8 (6.0) | thread by hand, pull the coupon snug, survive a hard pull and twist and three times out and in | the screw plate's 3.1 holes (10 mm deep there) |
| 2 | B8 (3.4 of thread) | threads, holds a hand pull, but strips if overtightened or after three times out and in | nothing tested this short |
| 3 | The 6 mm hollow peg in its 6.3 hole | drops in by hand with a little play; the 1.25 wall doesn't crack when the screw is tightened | peg_test's 6 mm row, not benched |
| 4 | The head on the 2.0 lip | doesn't pull through | the box's floor thickness |
| 5 | The overhang where each B pad meets its 6.3 hole (a 1.6 ring, printed upside down) | prints with a little sag, no support needed | small bridges elsewhere |

## Scored 2026-11-15 (#5 morning, from Zach's photo; #1-4 afternoon, his bench)

| # | Result |
|---|---|
| 5 | **fail**: strands drooped into all three 6.3 holes (photo `docs/photos/2026-11-15-screw-pad-rings-drooped.jpg`). The ring is not a bridge: its inner edge hangs free (L28, C23). Zach: "you must use supports for sections like this." |
| 1 | **partly**: B12 and A8 thread by hand ("threads pretty well") and hold a pull. Not predicted: every coupon **turns by hand** on its screw; how far depends on how tight it was driven. One with a nut behind it can't be turned |
| 2 | **missed (held better)**: B8 didn't strip; "they all held" three times out and in |
| 3 | **pass**, from his assembly: every coupon went on and nothing cracked ("they all held"); the peg drop-in wasn't asked by name |
| 4 | **pass**: "the head stays pressed to the lip" |

Also found (Zach, 2026-11-15): each time out and in, the screw sits less tight at full turn ("after the first time screws will not sit
as tight"), so a thread cut in PLA loses its clamp with use; a nut stops that ("nut helps that a lot"). This backs the nut under the
floor (`twin/pack_through.py`) over a screw threaded into the floor.

