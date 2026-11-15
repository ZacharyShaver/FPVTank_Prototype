# Supports off was copied, and a ring was called a bridge (2026-11-15)

**What happened.** The screw pad test's floor printed with strands drooping into its three hollow-peg holes
(`docs/photos/2026-11-15-screw-pad-rings-drooped.jpg`, L28). Each pad starts as a flat ring, 3.1 to 6.3 across, over the hole,
and nothing held its inner edge. Zach: "you must use supports for sections like this."

**Why it got through, and would again.**
1. *A switch copied forward.* Nine twin scripts slice with `enable_support=0`. It began with the part boxes: they print mouth
   down, their only ceiling is a bridge across the walls, and with supports on Orca fills that ceiling with tree supports anyway
   (10.7 g inside the 140 box, `bridge_no_support` or not). Each new script copied the line from the last.
2. *A rule past its range.* Prediction #5 named the ring and expected "a little sag, no support needed", resting on "small
   bridges elsewhere". Those were blind pilot ends: discs anchored all round. A ring round a hole hangs free on its inner edge.
   The skill's older rule, "nothing may need support inside a bore or a pocket", was about supports he can't get out; it was
   read as "supports off".
3. *Nothing read the part as it sits on the bed.* Every check worked in the assembly's frame.

**What changed.**
- `tools/overhangs.py` (K51) reads a print-oriented STL: each downward patch, its anchored edges, straight bridges tried every
  15 degrees, a 0.5 mm ledge allowed. Set on two prints: the 140 box's lead-slot tops (3.5 mm2 unreached, printed clean) and
  these rings (7.5, drooped). The line is 4.
- `tools/orca.py` runs it whenever supports are off, and refuses an overhang unless `--overhangs-ok` carries Zach's words.
- Supports on is not proof of support. On 11-15 the G-code's support paths were mapped back onto each overhang: Orca put
  0.1-0.2 g of tree support up to 0.2 under each ring.
- A support is fine where it can be pushed out from the bed side (a hole open to the bed). It still is not, inside a closed
  bore or lane.

**Found by the same check:** the 11-14 rig's post bases standing over the floor's rounded corners (L27, the post that snapped),
and the screwed box's two head pockets, which make Orca fill the box with 18 g of support.
