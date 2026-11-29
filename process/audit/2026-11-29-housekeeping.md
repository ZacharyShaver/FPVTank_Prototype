# Housekeeping, 2026-11-29

Zach: "lets do the housekeeping we have neglected". A pass over the timeline, the scoring, the check library and the repo against
CLAUDE.md and the skills, with how much the checks have helped so far and what to add. Chart: `2026-11-29-checks-over-time.png`.

## Fixed in this pass

- **Escapes traced.** The audit flagged 17 bench faults that had passed a check without a note on the check that missed them. Two
  were passes logged as faults (L32, L35: relabelled). Seven already had notes that didn't name them (C04, C05, C12-C15 now do; C30,
  C31 now name L33, L36). Six got new notes, C32-C37 (P05, P12, P26, L07, L16, L31). The checks that now catch four old failures cite
  them (hole walls K49: C21, C32; overhangs K51: C23; ESP32 box K63: C31; and K05, K27, K36, K37 for C33-C36). K63's born_from had a
  typo ("L20 L33"). Audit flags: 32 to 12, no blocks, its control still flags 9 of 9.
- **Timeline.** Every published page has a row. Two pages had two rows each (ESP32 Box, Pi Box): merged, newest kept. Two prints had no
  result (the 11-15 pack box, the 11-22 IMU cradle): filled from their scored predictions. Two workflow changes were missing (a mixed
  plate passes every part's gate, 11-22; Pi bench tests over ssh, 11-29).
- **Scoring.** No predictions file has an open row (`print_gate.py --open`: 0). Today's plate, tips and heat test are scored.
- **The mule floor's manifest** (`process/checks/measures/mule_floor.csv`) didn't exist though `mule_fit.py` was drawn on the motor,
  wheel and bracket (design-part step 1: start the manifest with the part). Written from his 176 caliper, the listing and the two sheets;
  `print_gate.py mule_floor` blocks on exactly the sheets' letters, so the sheets ask the right things. The motor sheet's F was already
  known (six holes, 32 centre to centre, M3).
- **The Pi** ran at a forgotten 3.0 GHz with force_turbo (L38). Set back to stock on his word; re-tested: a flat 65 C against a creeping
  78.5, the fan with room left.
- Memory: the audit path (docs/audit is now process/audit), the mule floor's arrived parts, and how Pi tests run.

## Open, his call

1. **Commit and push.** The branch `brain-box` is 17 commits ahead of origin, and 22 tracked files are changed and 73 untracked. Only
   predictions files have been committed since 11-22 (the standing OK). The brain box's own generators (`pi_through.py`,
   `esp_through.py`, `imu_through.py`, `pca_through.py`, `esc_through.py`, `mule_fit.py`, `brain_planner.py` and their page templates)
   and every measurement photo since 11-22 exist only on this disk.
2. **Nine check failures with no check that catches them**, so the audit keeps flagging them: C01, C03, C06-C08 (September and
   October method failures, fixed by lessons and new methods), C22 (a post over the floor's rounded corner), C28, C29 (the vent sim's own
   bugs, fixed in place), C37 (the sacrificial skins, a design choice). Each wants a check or a recorded "no check, because" (the audit
   can't take one yet; see below).
3. **K65** (the mule fit) was born from his request, not a fault, so the audit flags its born_from. It is a planning sim more than a gate.
4. Untested rows that could still be asked: the IMU cradle's M2 reuse and drop (#7, #8, 11-22).

## How the checks have done

72 findings since July (`research/data/iterations*.csv`), 117 print-gate runs since 11-14 (`process/checks/gate_log.csv`).

- **The old kinds of escape stopped recurring.** September and October's escapes were geometric: pair checks read zero on parts that
  couldn't be assembled (P01), cuts that cleared alone but not together (P02), a hub flush on a fixed ring (P12), a pilot in air (P05),
  floating ledges (P26). Each became a lesson and a check; none of those kinds has come back in the brain box.
- **The escapes since are new kinds:** forces (a slide, a snapped post, threads loosening, clips warping tops), print noise on
  friction pegs, and a real part's feature the model didn't have (the pack's leads, the ESP32's USB socket and the plug's body). Each
  became a rule: name the load, two pegs and a spring, the gate's four questions.
- **Parts settle in fewer prints.** The head took 11 print sets before the roll question was asked. The brain box: the IMU cradle passed
  on its first print, the ESC box on its first, the Pi box in two (the second for a hold-down predicted by the first), the ESP32 box in
  three, the pack box in about five.
- **The gate mostly enforces the order of the loop.** Of 62 blocks before today, 57 were "score the last print first" or "write the
  predictions first", and 5 stopped a number that wasn't measured (the pack's lead corner, the hedged 139 (140?), the strap's guessed size, an
  unseen Dupont photo, an unseen Pi stack photo). No print has bypassed it. Every printed part's predictions are now scored.
- **What the record can't show: what the checks prevented.** After October no finding is logged as "caught before printing", but the
  checks did catch things while drawing (11-27: the hole-wall check broke the first 7.1 fingers; the solid-top check moved them off the
  slots). Those catches are fixed in place and never logged, so the chart undercounts the checks' main job.

## What to add

Each comes from a real failure, per "stay light".

1. **Log design-time catches.** One ledger row when a check fails on a draft and the draft changes (found_by "check"). The cost is a
   line; without it the checks' value can't be measured. (The gap above.)
2. **A plug is a real part.** For every socket a box exposes, the mating plug's body goes in the model and slides in along its path, as
   parts do in assembly. Born from L36 / C31 (the USB plug met the floor) and L23 (the pack's leads). The ESP32 box now does this by
   hand; make it a library check.
3. **Everything that stands off a plate stands on solid plate.** Posts, bosses and fingers: their whole footprint over solid, as printed.
   Born from C22 / L27 (the post that snapped in a drop). `pi_through.py` has it for the fingers; lift it into the library.
4. **Scoring a plate as results arrive.** Rule G blocks a print once its predictions file is scored, so the tips printed with the ESP32
   box's answers written under a "Bench" heading instead of "Scored". Let a Scored table be partial (rows answered so far) and block
   only on the rows the next print covers.
5. **"No check, because".** A check-failure row should be able to say why no check is needed (a design choice, a fixed sim bug) and
   clear its audit flag. Otherwise the 9 flags above stay up forever and hide new ones.
6. **The Pi's settings before any Pi test.** Read config.txt and the clocks over ssh first (overclock, force_turbo, throttle history).
   Born from L38. Cheap, read-only.
7. **Heat for every powered box.** The Pi is now measured. The ESCs, packs and regulator sit in vented boxes whose vent sim has never
   met a reading. When the drive runs, log the ESC and pack temperatures (a probe or the INA219) for one test drive.
8. **Measurement sheets on the timeline.** Today's sheets went to his phone as PNGs and aren't on the timeline, which lists only published
   pages. List `process/measure-sheets/` images there too, or publish each sheet (design-part says to).

## Repo state

- Paths in CLAUDE.md and the skills all exist. `builds/head-v2/NOTES.md` was last touched 11-11 (the head is shelved; fine).
- The registry: 11 active, 36 dormant, 9 legacy, 1 broken, 1 watch, 2 proposed. Most active checks have never met a planted fault
  (K55-K65); the adversary harness last ran in October.
- Uncommitted work is the main risk (above).
