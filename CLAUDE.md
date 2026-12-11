# FPVTank_Prototype: the physical design of the Scorpion robot

Fusion exports, fixes, fit checks and print sets. The robot's code is `../FPVTank_Control`, which the
Pi pulls, so no CAD goes there. This repo is never deployed, so it may hold binaries; only regenerable
output (`**/out/`, `reference/downloads/`) stays untracked. Layout and commands: `README.md`.

## Zach

- Talk to him in the second person. Documents and commit messages stay third person.
- He's a software engineer of many years, not a mechanical one. Programming terms and analogies are
  fine (diff, regression test, negative control, refactor). Define mechanical terms inline the first
  time they come up ("spline, the ridged metal stub the horn grips"). Be brief: lead with the finding
  or the action.
- Show a new or changed design as an interactive 3D model before he prints it (the fit view,
  `builds/head-v2/fixes/fit_view.py`). Put beside it the list of every guessed number in the part, for him to
  OK or measure. For quick change summaries, use pictures and graphics.
- It's a prototype phase. Find failures; don't chase precision. Keep the process light too: add a check
  only where a real failure happened, and keep the writing short.
- He designs in **Fusion now; his model is the source of truth** for the ball and the post. The cradle
  and the pan coil are generator parts, edited here: he found the cradle blank too inaccurate to edit.
  Blender is only for mesh surgery on downloaded STLs.
- **Don't design around a datasheet or photo number when he may own the part.** Ask for his model
  (he had the MG90S all along) or a caliper number. Set 2's servo (a datasheet box) and the camera
  posts (a photo's lens offset) both cost a reprint.
- Start a session by asking what the last print showed, before touching anything it covers. If a
  part still has open guesses, say so before he prints it, so he can print the settled parts first.
- When one of his rules blocks the design, ask what exactly he rejected before designing around it.
  "No folds, ever" was really "not the connector end, and not pre-folded through a gap".
- Trust his caliper numbers over anything read off a photo. Tell his measurements apart from offhand
  guesses, and don't build on the guesses.
- "Ish" means fill in the exact value yourself: measure the feature, pick the number, and say what you
  measured.
- His tested horn-pocket rule is **zero offset**: subtract his real horn model as-is, and leave 1–2 mm
  of roof for the screw. Grip the arms, not the shaft. It applies to horn pockets only; a 21 mm slide
  needs 0.15 per side. **Exception (pan set 9, 2026-10-11):** a pocket of the horn's whole outline, carried
  straight through the part so the horn drops in, needs **0.10 per side**: zero threw the horn out, 0.15 was
  loose. If the horn's own screw has to reach it, open the floor under the horn's centre instead of a roof.
- He does booleans in Fusion himself. Give him the position, depth and orientation, or named tool
  bodies (Deliverables).
- He edits between sessions. Check file dates before trusting anything derived, and re-run the checks
  rather than trusting an earlier pass.
- **Before designing any screwed or bearing joint, ask him what screws and bearings he has on hand**,
  and size the part to those. Stock changes, so ask each time rather than trusting an old list.
- A print is almost always running. Before changing a part, ask what he's printed or is printing, and
  mark what the change supersedes.

## Frame (head v2)

- X points toward the lens, Y along the tilt axis (+Y toward the post), Z up.
- The tilt axis is at X 0, Z 52 (`B.H` in the generator).
- Units are mm.

## Checking rules

- Every zero needs a negative control: the same check must read nonzero on the broken version.
- Before judging a revision, place parts where *his* geometry puts them: slice or ray every new
  feature first. Rev 1's first review got three verdicts wrong by assuming the old model.
- Check the hardware as well as the parts: screw heads, pins, the real servo and camera solids. The
  seam screws jammed because the pocket rule ignored the ball's curve under the head. Hole sizes come from the
  screw plate's tested fits (`print-on-k2` section 5): every M3 hole drawn at 2.5 before it was too tight. A real
  part's model is checked only for what it carries: measure its leads, plugs and anything proud before checking
  against it (the pack model had no leads, and the box covered them).
- **Name the load.** For each joint, say what force it takes (a drop, a kick, screw torque, reuse, a clip's squeeze)
  and which part takes it. A geometric pass says nothing about it; until the bench tests it, it's a prediction,
  not a check. Most faults past a passing check since 10-24 were forces: the stack slid when kicked, a post
  snapped in a drop, PLA threads loosened with reuse, the clips squeezed hard enough to warp the tops (first
  audit, 2026-11-15).
- Every hole keeps its wall: run `builds/twin/hole_walls.walls()` on every hole a part has, the plates' own included, with
  2 mm of wall (`WALL_LOAD`) on any part that takes load and 1 mm only on cosmetic ones (12-11: 0.6 at a shield's corner); its own mouth chamfer
  excepted. A chamfer, fillet, slot or edge that bites into the ring round a hole is a break (11-14: the rig
  lid's corner holes broke out).
- Zero overlap isn't a fit. Where parts join, also probe the bolt axes, bores and cable paths for open
  space, with the old version as the control (`process/lessons/2026-09-27-zero-overlap-is-not-a-fit.md`).
- Seated isn't assembled. Slide each part in along its real path, in assembly order; measure gear
  play; check that each bearing's turning race touches only turning parts
  (`process/lessons/2026-09-27-seated-is-not-assembled.md`).
- Place a part by the feature it actually has to pass through, measured directly (the pin in the wall
  hole), not by a proxy fit. For a fit under 0.5 mm a side, his caliper of the real part wins over any model, and
  a reading he hedged ("139 (140?)") is an estimate: the pack box was sized from a model's 141, then from that.
- Locate a small nonzero overlap before calling it anything. 3.8 mm³ dismissed as "skin" was the servo
  tabs hitting the seam posts.
- Use exact OCC booleans on his STLs (`tools/kit.py`), not voxels, for anything you ship.
- A cut must overrun the face it passes through. No coincident same-part faces.
- Run the mesh report (`export.health`) on every export. Run the needle repair (`export.tidy`) when
  his Fusion export carries degenerate triangles.

## Working rules

From the 2026-11-08 audit of `process/decisions.md`. Zach: the sim "ran away way too far vs what we can test".

- **The sim stays within reach of a test.** Before a new search, gauge or knob, name the real test that will
  check it. If nothing owned or on order can run that test, park the work. A search needs one real reading on
  each gauge it ranks by. By 2026-11-08 the runs had screened about 23,000 designs with no gauge read on a
  full-size robot.
- **No winner without a spread.** Read a design with at least two seed sets and run `sim/gauges/noisy.py` before
  reporting it, and give the spread with the number. T3 read 50, 90 or 150 mm on the same step.
- **Three sets on one subsystem means stop patching.** Redraw from the requirement and ask what forces the route.
  Don't reject an option because of something that option would remove. The wire lane ran six sets.
- **Requirement before part.** Before a subsystem's first print, write what the robot needs from it, why, and
  what would kill it. The head had 11 print sets before the roll question was asked.
- **A rule carries what it was tested on.** Past that range it's a guess: small test piece first, and glasses on
  for press fits. A zero-offset horn pocket threw the horn into his eye.
- **Answer his plain questions before showing a design:** how does it get in, why does it go this way, what
  happens upside down, what holds it? They caught what the checks missed.
- **Ask for the goal first, and bring at most three calls at once.** Of 11 picks approved together, 8 changed
  within a day.
- **Measured before printed** (2026-11-14). A part goes to the printer only through the print gate (`process/checks/print_gate.py`,
  run by `tools/k2.py start`): every number its fit hangs on is his caliper, his model, a tested fit or his word. Ask with a
  measurement sheet (a lettered 2D drawing; `process/measure-sheets/`), and look at a photo of the real part. Six parts were
  drawn from a datasheet, a photo or a guess before this (`process/audit/2026-11-14-process-audit.md`).
- **Keep the log current.** At the end of a session, log his calls, mark the old entry and any test that no longer
  covers the design, and ask whether to commit.

## Deliverables

Every hand-off has:
- print-oriented STLs in `out/print/` (halves seam face down, post flange down, pins flat);
- a 3MF plate;
- a Fusion STEP of named `ADD_*` / `CUT_*` tool bodies, in his coordinates, for HIS Fusion parts only (ball,
  post). Generator parts (cradle, pan coil) can't be imported into his Fusion as solids, so skip their tool bodies;
- a picture sheet;
- a README.

Mark superseded files; don't silently replace them.

## History

- Never delete a reversed decision; mark it superseded (`process/decisions.md`, `builds/archive/`).
- Lessons go in `process/lessons/`. `builds/head-v2/NOTES.md` is the live state: drained, not grown.
- Commit only when asked. Never push without asking.

## Where things are

- `tools/config.py` holds every path. The generator is in `builds/head-v2/generator/` (moved from Control in
  phase B, 2026-09-27). No CAD goes back into Control.
- A script finds `tools/` with the walk-up line at its top (copy it from any script), never by counting `..`, and
  reaches another folder by its `config` name, never by spelling the folder. Then a folder move edits one file
  (the 2026-11-15 move: `docs/reorg-2026-11/PLAN.md`).
- Each top-level folder holds several related things: `builds/` (parts that get printed), `sim/`, `process/` (checks,
  the print gate, decisions, lessons), `research/`, `reference/`, `tools/`, `docs/`. A new project goes under the one
  it belongs to, never at the top (Zach, 2026-11-15).
- Run with `python` (3.10; it has cadquery). `python builds/head-v2/fixes/build_all.py` regenerates the
  hand-off; `python builds/head-v2/checks/regression.py` must reproduce its table.
- Designing or changing a part: the `design-part` skill (the order of work, and the lesson behind each step).
- Reviewing a new Fusion revision: the `review-revision` skill.
- Slicing and printing on his K2 Pro: the `print-on-k2` skill (`tools/orca.py`, `tools/k2.py`).
- The head's MuJoCo model is in `sim/mujoco/` (`build_head.py`; rebuild it after a CAD change).
