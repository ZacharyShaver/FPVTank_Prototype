# FPVTank_Prototype

The physical design of the Scorpion robot (FPVTank): Zach's Fusion exports, the fixes applied to them,
the fit checks, and the print sets. The robot's code is the sibling repo `../FPVTank_Control`. This repo
is never deployed to the Pi.

It began in 2024 as the first tank: an FPV-Rover V2.0 print driven over Wi-Fi. That download is now
`reference/fpv-rover-v2/`, and its code is in `builds/archive/v1-2024/`.

## Layout

Each top-level folder holds several related things (Zach's rule, 2026-11-15; `docs/reorg-2026-11/PLAN.md` has the
move and its proof). A new project goes under the folder it belongs to, not at the top.

| Folder | What's there |
|---|---|
| `builds/` | **parts that get printed**, one folder per design |
| `builds/head-v2/` | the pan/tilt camera head, v2 (shelved 2026-11-07). `NOTES.md` is its live state; `fusion/` holds Zach's exports, the source of truth; `fixes/` turns them into the hand-off; `checks/` are its fit checks (`regression.py` runs them); `generator/` builds the cradle and the pan coil |
| `builds/chassis-v1/` | the chassis parts as used on the robot; `from_fusion/` holds Zach's newest body exports |
| `builds/chassis-v2/` | the Scorpion body designs: the hull, the Trainer, the tail arms. `README.md` is its live state |
| `builds/twin/` | the parts he's printing now: the brain box, the pack boxes, the Pi box, the tub, and the checks that hold them against the sim (`README.md`) |
| `builds/archive/` | superseded work worth keeping: the 2024 code, the August 2026 pan/tilt, head-v2 rev 1 |
| `sim/` | **the robot in simulation** |
| `sim/mujoco/` | the head as a MuJoCo physics model: servo sliders, shove it by hand, a camera at the lens |
| `sim/gauges/` | the Scorpion's requirements as fixed tests that read a number off any design (`README.md`: the cards and the targets) |
| `sim/oneclick/` | double-click launchers for the gauge runs |
| `process/` | **how the work is done and recorded** |
| `process/checks/` | the check library: every check's registry row, the print gate and the measurements it reads, the predictions, the rot audit (`README.md`) |
| `process/decisions.md` | why each design went the way it did |
| `process/lessons/`, `process/audit/` | lessons, and the reviews of the project and its process |
| `process/measure-sheets/`, `process/timeline/` | the sheets the print gate asks Zach with; the timeline page and its data |
| `research/` | the tumble study, the paper *Checks That Can Fail*, its data and the mutation harness |
| `reference/` | third-party models (FPV-Rover V2.0, Pi 5, PCA9685) and fit-check dummies; `downloads/` is untracked (`THIRD_PARTY.md`) |
| `tools/` | shared Python: paths (`config.py`), STL to exact solid, booleans, probes, renders, export, the slicer and printer drivers, the leak scan |
| `docs/` | photos, the reorganisation records (`reorg-2026-09/`, `reorg-2026-11/`) and older plans |
| `.claude/` | the agents (adversary, gatekeeper, bench intake, auditor) and the skills (design-part, print-on-k2, review-revision) |
| `CLAUDE.md` | the rules: frame, fits, how every change is checked |

## The current print set

Head v2, ball rev 2: Zach's Fusion rev 1 plus snap pins plus post v3 (delivered 2026-09-25), plus the
camera snap posts and the finished parts as STEP solids (2026-09-26). The set is in
`Downloads/head-v2-snap/`; its `README.txt` says what to print first and how to put it together.
This repo regenerates the set into `builds/head-v2/out/`, byte for byte for the STLs, the 3MF plates' meshes
and the pictures. The STEP files differ only in metadata (timestamp, assembly ids, colour order); their
solids match.

## Running the tools

Use `python`. On Zach's machine that's the Microsoft Store Python 3.10, which has cadquery (OCP),
pymeshlab and the rest (`tools/requirements.txt`). Every script finds `tools/config.py` by walking up from its own
folder and takes every other path from it, so it runs from any folder, and a folder move edits that one file:

```
python builds/head-v2/fixes/build_all.py      # about 3 min: halves, post, camera posts, meshes, STEP, print set, 3MF, pictures
python builds/head-v2/checks/regression.py    # about 6 min: the checks, and the table they must reproduce
python builds/head-v2/checks/reeval.py        # a revision as drawn, before any fix
python builds/head-v2/checks/plug_passage.py  # about 1 min: can the servo plug and the ribbon get from the bowl into the coil
python builds/head-v2/checks/wire_route.py    # ~3 min: tilt servo wires' own route (stub + cradle hole): passage, walls, stub fit
python builds/head-v2/checks/plus_sleeve_fit.py # ~10 s: the +Y hub as a sleeve: ball drops in, sleeve fits and slides in
python tools/orca.py PART.stl [--set key=value]   # ~5 s: slice headless in OrcaSlicer, Zach's K2 settings, into builds/head-v2/out/gcode/
python tools/k2.py status | upload F | start F --bed-clear | pause | resume | cancel | watch   # the K2 Pro, over its Moonraker API
```

The generator lives in `builds/head-v2/generator/` (since phase B, 2026-09-27). FPVTank_Control holds no CAD.

## Git on Windows

Commits before the 2026-09-26 reorganisation contain `3D - Model Tank/3D Printed FPV Rover V2.0 : 11
Steps (with Pictures) - Instructables.pdf`. Windows can't create a file with a colon in its name, so it
can't check those commits out.

The reorganisation renamed that file to `reference/fpv-rover-v2/FPV Rover V2.0 - Instructables guide.pdf`,
so everything since checks out normally. To check out an older commit, first skip that one file with a
sparse checkout:

```
git sparse-checkout set --no-cone "/*" "!/3D - Model Tank/*Instructables.pdf"
```
