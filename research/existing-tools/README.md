# What already exists (survey, 2026-11-20)

Zach: "search github, and the internet in general and see if theres anything were reinventing here and what we can use that
already exists". A one-afternoon web survey, not a trial of each tool. Each row names what the repo built, what exists, and what
would prove the swap. Nothing here is adopted until its parity test passes, except where the status says so. Trials run in a throwaway venv so his CadQuery
environment is untouched; the scripts are in `trials/`.

**Deeper search, 2026-11-21:** `reports/Reusable tools for the Scorpion robot.md` (notes in `research_notes/`): printed-part strength and
threads, clearance and mesh repair, MuJoCo's own motor model and fitter, co-designed robots that were built, printer add-ons and
prediction scoring.

## Adopt or try

| Repo's own | Exists | Status | Parity test before adopting |
|---|---|---|---|
| `sim/gauges/fem.py`'s geometric multigrid, run on the GPU (it crashed the PC on 2026-11-20) | [pyamg](https://github.com/pyamg/pyamg): smoothed-aggregation multigrid on the CPU, near-nullspace = the six rigid-body modes ([FEniCSx demo](https://docs.fenicsproject.org/dolfinx/main/python/_sources/demos/demo_pyamg.md.txt)) | **Adopted for the vent hold model (2026-11-20 night).** `fem.Mesh.solve_amg`. Full solid box, six cases: same g as the GPU sweep (worst 0.00 %), about 30 min a box on the CPU at h 0.75. `pack_vent.SOLVER` still defaults to the old multigrid; the run scripts set `'amg'` | The solid vent box's six cases against the morning's GPU sweep, within 2 % (`builds/twin/pack_vent_run.py` step 1) |
| The same solver plus the hand-written floor contact (active set) | [FElupe](https://felupe.readthedocs.io/en/stable/examples/ex12_foot-bone.html): voxel hexahedra and `ContactRigidPlane` (a part resting on a floor) built in; CPU, pypardiso | Not tried. The bigger move: stop owning an FE code | The same six cases; and the slit control |
| Screws, nuts and inserts drawn by hand in each part script (`kit.py`, the box scripts) | [cq_warehouse](https://cq-warehouse.readthedocs.io/en/latest/fastener.html) (GitHub only now) and its successor [bd_warehouse](https://bd-warehouse.readthedocs.io/) (PyPI, build123d): ISO screws, nuts, heat-set inserts by brand, as solids | **Tried 2026-11-21: back pocket, not adopted.** bd_warehouse 0.4.0 builds valid solids in 0.4 s that load into the main env by STEP. Its M3 button head is 5.7 x 1.65 and its nut 5.5 x 2.4: the ISO numbers the scripts already use, so it adds no accuracy. His nuts are 2.1-2.3 tall, thinner than its 2.4. Its M3 tap hole is 2.5, the size that was too tight on his prints; its clearance holes are 3.2 / 3.4 / 3.6. It needs build123d, a second CAD stack beside CadQuery. Worth it later for heat-set inserts (CNC Kitchen, ruthex) if PLA threads keep loosening | Its M3 button head and nut against his caliper. Hole sizes stay his tested fits (`print-on-k2` section 5), not its tables |
| Overlap volumes by OCC booleans on sewn STLs (`tools/kit.py`, `tools/occ_load.py`) | [manifold3d](https://github.com/elalish/manifold) through [trimesh](https://pypi.org/project/trimesh/): guaranteed-manifold mesh booleans, much faster | **Adopted 2026-11-21 (Zach: "install it")**: `tools/fast.py`, `kit.overlap_fast`; `python tools/fast.py` reruns the parity (PASS). Installed: manifold3d 3.5.5, trimesh 5.2.1. `check_snap.py`'s 11 overlaps, controls included, from STLs (his parts as he sent them, generated solids meshed at 0.005 mm): every one within 0.04 mm³ of OCC (camera vs his ball 39.50 / 39.46, pin preload 0.122 / 0.119, the zeros zero); part volumes within 0.02 %. 100-500 times faster: a pair in 1-9 ms against 0.2-0.6 s, the 25-step servo slide 0.03 s against 15 s. Fits the checks that repeat a boolean many times (slide-ins, tilt sweeps, clash scans); OCC stays the reference for what ships. Trial: `trials/m3d_export.py`, `trials/m3d_run.py` | `kit.py`'s regression overlaps (`builds/head-v2/checks/regression.py`) reproduced to within 0.1 mm³: **passed** |

## Worth knowing, not now

- [Optuna](https://optuna.readthedocs.io/en/stable/tutorial/20_recipes/002_multi_objective.html): multi-objective search (NSGA-II),
  [resume from SQLite](https://optuna.readthedocs.io/en/latest/tutorial/20_recipes/001_rdb.html). Covers `search.py`'s Sobol plus
  cross-entropy and `tools/stamp.py`'s resume. The searches are parked until a real test reads a gauge (CLAUDE.md, working rules).
- [torch-fem](https://pypi.org/project/torch-fem/): GPU FE in PyTorch with topology optimisation and voxel meshes. The GPU is the
  crash risk, and no floor contact was found.
- [RoboGrammar](https://people.csail.mit.edu/jiex/papers/robogrammar/) (MIT, SIGGRAPH Asia 2020): robot structures searched against
  terrains with a physics sim and MPC. The same idea as the gauge search; reading, not code.
- [augura](https://pypi.org/project/augura/): BREP-exact printability (overhangs, orientation) for build123d. `tools/overhangs.py`
  already does the job on STLs.
- [pymoonraker](https://pypi.org/project/pymoonraker/), [moonraker-api](https://pypi.org/project/moonraker-api/2.0.3/): Moonraker clients.
  `tools/k2.py` is small and works.
- Printed-part strength from the toolpath: only papers ([Bologna, G-code to STEP for FEA](https://cris.unibo.it/bitstream/11585/896484/8/Manuscript_for_IRIS.pdf))
  and a commercial engine ([Stratasys/GrabCAD Print Pro](https://www.stratasys.com/en/resources/blog/additive-manufacturing-simulation-fdm/)).
  The repo's flat 25 MPa crack stays a guess.

## Keep the repo's own

- **The modular floor** (15 mm grid, 5.1 holes). [openGrid](https://github.com/openGrid-3D/openGrid-docs) (28 mm, CC-BY) and Gridfinity
  ([cq-gridfinity](https://pypi.org/project/cqgridfinity/) in CadQuery) are the common grids; one blog uses openGrid as a robot baseplate.
  Zach's floor is a fixed spec, so these are reference only.
- **The box scripts.** [YAPP_Box](https://github.com/mrWheel/YAPP_Box) is the established parametric box generator, in OpenSCAD, sized
  from a PCB; it knows nothing of the floor or the measured parts.
- **The print gate, measurement sheets, predictions and timeline.** Nothing found does this.
- **Part models:** [Adafruit_CAD_Parts](https://github.com/adafruit/Adafruit_CAD_Parts) is already used (the BNO085).
