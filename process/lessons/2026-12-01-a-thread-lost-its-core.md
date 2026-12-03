# A thread lost its core, and its fit checks passed (2026-12-01)

**What happened.** The first printed thread (`builds/twin/print_thread.py`, for the desk clamp) swept a tooth along a helix and fused it
with a core cylinder. OCC's exact fuse kept the tooth alone: the rod held 838 mm3 where its core and tooth make about 3,460. The screw
would have printed as a hollow spring on its knob. Every fit check passed on it: no overlap with the nut, the least gap the flank's
0.141, both controls failing as they should. They looked at the flanks, and the flanks were all there.

Across six lengths and three fuse tolerances the same fuse gave the right solid, the tooth alone, or two separate solids, with no error.
Moving the tooth's root corners off the core's surface helped, and still left three lengths of seven wrong.

**What caught it.** The screw's height check read 31.90 where 32 was drawn, and chasing that 0.1 found the missing core.

**What changed.**
- The thread is now one twisted extrusion of its cross-section (`threaded()`): no boolean, the right volume at every length.
- `print_thread.check()` compares the rod's volume with the hand figure (core plus tooth by Pappus), with a lost core as the control.
- The fits are read off horizontal slices of the built solids against the drawing's radius at each angle. The exact overlap of two
  threads 0.2 apart ran past ten minutes (two near-parallel helical faces).

**A second trap, the same day.** `Workplane.section(z)` slices at z above the workplane's own origin, not at absolute z. A rod built on
a workplane at z -1 sliced 1 mm off and read a third of a turn out of phase. I blamed `twistExtrude` until a control built on a raised
workplane read in phase. `print_thread.polar()` now slices at absolute z. Nothing else in the repo calls `section()`.

**The rule.** A check that measures one feature passes a part that lost a different one. For a boolean of swept or lofted solids,
check the result's volume against a figure worked out by hand.
