# CAD assembly checking, headless printability and mesh repair (survey, 2026-11-21)

Context for the writer: the repo already has exact OCC booleans (`tools/kit.py`), manifold3d + trimesh adopted 2026-11-21
(`tools/fast.py`, 100-500x faster overlaps, parity passed within 0.04 mm³), slide-in checks (a boolean per step along the
insertion path), `builds/twin/hole_walls.walls()`, `tools/overhangs.py` on print-oriented STLs, `export.health` (mesh report)
and `export.tidy` (needle repair for Fusion exports), and OrcaSlicer driven headless by `tools/orca.py`. The existing survey
(`research/existing-tools/README.md`) already lists augura (BREP printability for build123d) and bd_warehouse; not repeated here.

## Q1. Assembly interference, clearance, insertion paths, stack-up and joints from Python/OCC

### Takeaway
The useful new piece is a minimum-distance (clearance) query, which the repo's overlap-volume checks cannot give: OCC's
`BRepExtrema_DistShapeShape` (already installed via OCP) is exact, and python-fcl is the fast mesh equivalent. Research
assembly planners (Assemble Them All, ASAP) do exactly the "slide each part out" job but are research code built for
datasets, not a drop-in check; build123d joints only position parts and do not detect collisions. No mature open
tolerance stack-up library exists.

### Cited Findings
**Clearance / minimum distance**
- OCC `BRepExtrema_DistShapeShape` computes the minimum distance between two shapes of any type (compound, solid, shell, face, edge, vertex); usage is construct, `Perform()`, `Value()`; `PointOnShape1/2(N)` give the closest points and `NbSolution()` the number of minimal solutions — [OCCT 7.9 reference](https://dev.opencascade.org/doc/refman/html/class_b_rep_extrema___dist_shape_shape.html); OCP exposes it (Debian packages `python-ocp` 7.8.1.2 stubs) — [OCP stubs](https://sources.debian.org/src/python-ocp/7.8.1.2-1/OCP/OCP-stubs/BRepExtrema/__init__.pyi)
- `InnerSolution()` flags when one shape lies inside a solid — [OCCT 7.8 reference](https://dev.opencascade.org/doc/occt-7.8.0/refman/html/classBRepExtrema__DistShapeShape.html)
- Known pitfalls: an OCCT bug report shows non-zero distance returned for shapes that actually intersect — [OCCT Mantis 27666](https://dev.opencascade.org/doc/mantis-archive/27666/index.html); users report it hanging/slow on some shapes, `SetDeflection` is the knob — [OCC forum](https://dev.opencascade.org/content/performance-issues-brepextremadistshapeshape)
- CadQuery has no wrapper; a CadQuery discussion shows calling the OCP class on CadQuery objects directly — [CadQuery discussion #1450](https://www.github.com/CadQuery/cadquery/discussions/1450)
- python-fcl (Python bindings of the Flexible Collision Library): latest 0.7.0.10, released 2025-10-22, Windows in its classifiers; `fcl.distance(o1, o2, request, result)` returns min distance and closest points, negative when in collision — [PyPI python-fcl](https://pypi.org/project/python-fcl), [CERN PyPI mirror 0.7.0.10](https://simple-repository.app.cern.ch/project/python-fcl); an older GitHub issue reports failure compiling on Windows — [issue #67 mirror](https://skwrus.duckdns.org/BerkeleyAutomation/python-fcl/issues/67) (source is a mirror, old; Windows wheel availability not confirmed)
- hpp-fcl (now "coal", LAAS) is an FCL fork using GJK and variants for collision and distance — [PyPI hpp-fcl](https://pypi.org/project/hpp-fcl), [coal repo](https://gepgitlab.laas.fr/coal-library/coal/-/tree/7d2661acf5faf975ba19a97f30833af611879b42)
- Open3D `RaycastingScene` gives unsigned/signed distance and occupancy queries on meshes; signed distance and occupancy are valid only for watertight meshes — [Open3D distance queries](https://www.open3d.org/html/tutorial/geometry/distance_queries.html); PyVista has a surface-to-surface distance example — [PyVista](https://docs.pyvista.org/examples/01-filter/distance_between_surfaces)

**Insertion / disassembly path planning**
- Assemble Them All (Tian et al., SIGGRAPH Asia 2022, ACM TOG 41(6) art. 278; MIT CSAIL + Autodesk): plans assembly by disassembling the CAD model in a custom physics sim; handles rotational assemblies (screws, puzzles) and 80-part assemblies in minutes; code + dataset public; conda env, entry `examples/run_joint_plan.py` with planners `bfs` (theirs) and `bk-rrt` — [GitHub yunshengtian/Assemble-Them-All](https://github.com/yunshengtian/assemble-them-all), [paper](https://arxiv.org/abs/2211.03977v1), [project page](https://assembly.csail.mit.edu)
- ASAP (Tian et al., ICRA 2024, MIT + Autodesk): sequence planning with gravity stability of each sub-assembly, tree search guided by heuristics or a GNN, physics sim for collision-free paths; code repo `makolon/ASAP` calls itself the official code (personal account; canonical status unconfirmed) — [arXiv 2309.16909](https://arxiv.org/abs/2309.16909), [project](https://asap.csail.mit.edu), [GitHub makolon/ASAP](https://github.com/makolon/ASAP)

**Joints / kinematics**
- build123d `RevoluteJoint` takes `angular_range` (default 0-360); `connect_to(other: RigidJoint, *, angle=...)` raises `ValueError` outside the range and defaults to the range minimum; tutorial covers rigid, revolute, linear and cylindrical joints — [build123d joints source](https://build123d.readthedocs.io/en/stable/_modules/joints.html), [joint tutorial](https://build123d.readthedocs.io/en/latest/tutorial_joints.html). Nothing found saying joints check collisions; they place parts.

**Tolerance stack-up**
- stackcore: "lightweight" Python tolerance stack-up package with a Monte Carlo engine (numba variant) — [PyPI stackcore](https://pypi.org/project/stackcore/); license and maintenance not found
- Tol-Ninja: Monte Carlo stack-up GUI app (NumPy/SciPy), not a library — [GitHub](https://github.com/slehmann1/Tol-Ninja); mcerp: generic Latin-hypercube Monte Carlo error propagation — [PyPI mcerp](https://pypi.python.org/pypi/mcerp/0.9.4); `stackups` on PyPI asks for payment, not clearly open — [PyPI stackups](https://pypi.python.org/pypi/stackups)

### Inferences
- **Clearance gap (biggest win).** The CLAUDE.md rule "zero overlap isn't a fit; probe for open space" is done today by hand probes. `BRepExtrema_DistShapeShape` reports the actual gap and where it is, with no new install. Parity test: on a pair with a known gap (e.g. a 0.15-per-side slide, or a pin in its wall hole drawn at a known diameter) it must read the drawn clearance within 0.01 mm; negative control: an overlapping pair must be caught by the boolean first, since BRepExtrema can report non-zero on intersecting shapes (Mantis 27666). Use it only after the overlap check says zero.
- **Fast sweeps.** For slide-ins and tilt sweeps the adopted manifold3d booleans already give 0.03 s per 25-step slide; python-fcl would add min-distance per step (clearance along the path), and continuous collision. Adopt only if `pip install python-fcl` gets a Windows wheel for 3.10 (unconfirmed). Parity: the servo slide's per-step overlap zeros/non-zeros match `kit.py`, and its min-distance matches BRepExtrema within mesh deflection.
- **Assembly planners are reading, not tools.** Assemble Them All automates "seated isn't assembled" (find a disassembly path per part), but it is a conda research environment with its own sim and dataset format; parts here are few and the paths are known. A plausible parity test, if ever tried: feed the head-v2 parts and check it finds the same insertion order and direction the README states, and fails (no path) on a known-blocked revision. Not worth it at prototype scale.
- **Joints:** build123d joints would replace hand placement transforms but add a second CAD stack (same objection as bd_warehouse). CadQuery's own `Assembly` with constraints was not researched in this pass.
- **Stack-up:** nothing mature; a 20-line NumPy Monte Carlo or worst-case sum is as good as stackcore. And CLAUDE.md says his caliper wins under 0.5 mm, so stack-up is low value now.

### Gaps
- Whether python-fcl 0.7.0.10 ships a Windows cp310 wheel (only the OS classifier was seen). Star counts for python-fcl, Assemble Them All, ASAP not retrieved.
- Licenses of Assemble Them All and ASAP repos not checked.
- CadQuery `Assembly.solve()` constraint capabilities and any CadQuery/OCP swept-volume collision tool (e.g. `BRepOffsetAPI_MakePipe` sweeps) not researched.
- pybullet/MuJoCo as an assembly-path collision checker: not researched (repo already has MuJoCo in `sim/mujoco/`).

## Q2. Wall-thickness analysis

### Takeaway
No turnkey open wall-thickness checker fits better than the repo's hole-specific `hole_walls.walls()`. The candidates are
ray-based or shape-diameter fields (PyMeshLab SDF, trimesh rays, MeshLib "Wall Thickness"), all whole-part per-vertex maps,
useful as a general thin-wall scan, not as a replacement for the ring-around-a-hole check.

### Cited Findings
- PyMeshLab filters `compute_scalar_by_shape_diameter_function_per_vertex` (CPU, rays shot inward) and `..._gpu` (depth peeling) give a per-vertex thickness proxy — [PyMeshLab filter list](https://pymeshlab.readthedocs.io/en/latest/filter_list.html)
- trimesh has no built-in thickness function; the usual method is an inward ray along the normal to the opposing surface, which over-reads where no opposing surface lies along the normal; trimesh supplies ray hits with distances and `signed_distance` (sign valid only if watertight) — [trimesh spatial queries (third-party mirror)](https://tessl.io/registry/tessl/pypi-trimesh/files/docs/spatial-queries.md), [Process-aware thickness analysis, arXiv 2609.15245](https://arxiv.org/pdf/2609.15245); edge hits can double-count and flip sign in ray-based distance — same search, [pysdf](https://libraries.io/pypi/pysdf)
- MeshLib lists "Wall Thickness: measure the thickness of a part at every vertex" — [MeshLib features](https://meshlib.io/feature/); no Python example for it was found. MeshLib is source-available, free for non-commercial and educational use, paid for commercial; 848 GitHub stars; pip install, Windows supported — [GitHub MeshInspector/MeshLib](https://github.com/MeshInspector/MeshLib), [PyPI meshlib](https://pypi.org/project/meshlib/)
- Commercial DFM thickness analyzers exist (CADEX MTK wall thickness analyzer) — [CADEX docs](https://docs.cadexsoft.com/mtkpython/mtk_wall_thickness_analyzer_example) — not free

### Inferences
- `hole_walls.walls()` checks a specific failure (a chamfer/slot biting the ring round a hole, 11-14 rig lid). Per-vertex thickness maps answer a broader question (any wall under N mm), which is closer to the overhang scan in kind. A PyMeshLab SDF or a ~30-line trimesh inward-ray scan could be a "thin wall anywhere" report. Parity test: on the 11-14 rig lid with its corner chamfer, the map's minimum near the broken holes must read below the wall rule, and on the fixed lid above it (negative control built in).
- Prefer trimesh rays (already installed, MIT) over MeshLib, whose non-commercial licence is fine for a hobby repo but is not "open" in the usual sense.

### Gaps
- PyMeshLab version, licence and Windows/3.10 wheel status not checked in this pass.
- MeshLib's Python thickness function name/signature not found.
- No open-source DFM checker for FDM (min wall vs nozzle, min hole) was found.

## Q3. Headless printability (orientation, overhang, bridging, slicer analysis) and mesh repair

### Takeaway
OrcaSlicer, already driven headless here, has CLI reports (`--info`, `--export-statistics`, `--inspect-mesh`) that are a
free second opinion on mesh health and print stats. Tweaker-3 is the only open auto-orienter, but is stale. For repair,
pymeshfix (active, 0.18.1 April 2026) removes degenerate elements and self-intersections; PyMeshLab exposes the selection
filters needed to *find* needles and self-intersections; manifold3d merges by tolerance but is not a general repair tool.

### Cited Findings
**Slicer CLI analysis**
- OrcaSlicer/Bambu Studio `--info` prints per object: size and bounds, `number_of_facets`, `manifold` (yes/no), `non_manifold_edges`/`non_manifold_vertices`, `open_edges`, and when non-zero `degenerate_facets`, `edges_fixed`, `facets_removed`, `facets_reversed`, `backwards_edges`, plus `number_of_parts` and `volume` (mm³); computed on the unrepaired mesh (load-time fixes still apply); other flags: `--export-statistics` (per-plate JSON stats), `--inspect-mesh` (JSON geometry summary), `--orient`, `--arrange`, `--repair`, `--export-slicedata` — [Printago slicer CLI reference](https://printago.io/slicer-cli/info) (third-party reference; verify against his Orca build)
- PrusaSlicer man page only says `--info` writes model information to the console — [Ubuntu manpage](https://manpages.ubuntu.com/manpages/jammy/man1/prusa-slicer.1.html); one user reports `--repair` not recognised after 2.9.1 — [Prusa forum](https://forum.prusa3d.com/forum/prusaslicer/possible-bug-command-line-repair-merge-switches-no-longer-work)
- OrcaSlicer has an auto-orient feature — [Orca wiki](https://www.orcaslicer.com/wiki/print_prepare/prepare_auto_orient)

**Auto-orientation**
- Tweaker-3 (Christoph Schranz): Python auto-rotation with evolutionary-trained parameters; optimises volume by default, `-min sur` to minimise support surface; extended mode recommended; install via `pip install git+https://github.com/ChristophSchranz/Tweaker-3.git`; Cura plugin and OctoPrint PrePrint Service; latest release v3.9.1 (Oct 2021), ~94 stars, GPL-3.0, last push over three years ago — [Tweaker-3 summary](https://kandi.openweaver.com/python/ChristophSchranz/Tweaker-3), [Salzburg Research](https://www.salzburgresearch.at/en/?p=17279), [OctoPrint plugin](https://plugins.octoprint.org/plugins/preprintservice/) (stats from a search summary; not read on GitHub directly)

**Mesh repair**
- pymeshfix (PyVista; wraps Marco Attene's MeshFix 2.1): "all the singularities, self-intersections and degenerate elements are removed", defect-free regions left unmodified; `clean_from_arrays(v, f)`; releases 0.18.0 (2026-01-28) and 0.18.1 (2026-04-23) — [PyPI pymeshfix](https://pypi.org/project/pymeshfix), [piwheels](https://www.piwheels.org/project/pymeshfix/), [GitHub pyvista/pymeshfix](https://github.com/pyvista/pymeshfix), [docs](https://pymeshfix.pyvista.org/)
- PyMeshLab detection filters: `compute_selection_bad_faces` (low aspect ratio, inverted normals, folds), `compute_scalar_by_aspect_ratio_per_face` (per-face quality: area/max side, inradius/circumradius, mean ratio), `compute_selection_by_scalar_per_face`, `compute_selection_by_edge_length`, `compute_selection_by_non_manifold_edges_per_face`, `compute_selection_by_non_manifold_per_vertex`, `compute_selection_by_self_intersections_per_face`, `compute_selection_by_small_disconnected_components_per_face`, `compute_selection_by_angle_with_direction_per_face` (normal vs a direction, the overhang selector) — [PyMeshLab filter list](https://pymeshlab.readthedocs.io/en/latest/filter_list.html) (the repair-side filter names, e.g. null-face removal and hole closing, were in an unread part of the page)
- MeshLib: mesh repair for self-intersections and degeneracies, `fixMeshDegeneracies` named in its README; non-commercial licence — [GitHub MeshLib](https://github.com/MeshInspector/MeshLib)
- manifold3d: building a Manifold uses a tolerance (max of given and a bounding-box baseline) and may collapse edges shorter than it; a MeshGL helper merges open-edge vertices within tolerance; no guarantee the result is manifold for arbitrary input — [Manifold JS docs, Mesh](https://manifoldcad.org/jsdocs/classes/manifold.Mesh.html), [Manifold wiki](https://github.com/elalish/manifold/wiki/Manifold-Library); a user saw tolerance collapse move vertices and drop triangles on thin surfaces — [discussion #549](https://github.com/elalish/manifold/discussions/549?sort=top)

### Inferences
- **Mesh report (`export.health`):** run Orca `--info` on every export as a second reader, it already exists in the toolchain. Parity test: on a Fusion export known to carry needles (one `export.tidy` was written for), `--info` should report `degenerate_facets` > 0 or a repair count, and 0 after `export.tidy`; facet count and volume should match `export.health` within 0.1 %.
- **Needle repair (`export.tidy`):** pymeshfix is the strongest open candidate (active, MeshFix pedigree, handles self-intersections that `tidy` may not). Risk: MeshFix rewrites near defects, so it can move geometry; for fit-critical faces that matters. Parity test: on the same needle export, (a) PyMeshLab `compute_selection_bad_faces` / aspect-ratio count goes to zero, (b) volume changes less than 0.01 %, (c) the `regression.py` overlaps still reproduce within 0.1 mm³, (d) control: the untidied mesh fails (a). manifold3d tolerance merge should not be the repair step (it collapses edges silently).
- **Overhangs (`tools/overhangs.py`):** PyMeshLab `compute_selection_by_angle_with_direction_per_face` with direction -Z and 45° is the same test; parity is face-for-face agreement on a known overhang part. Little gain over the home-grown script. Orca's own support generation (`--export-statistics` support/filament figures, if present) is the real arbiter of "needs supports".
- **Auto-orientation:** Tweaker-3 works headless but is GPL and unmaintained since 2021; Orca's `--orient` covers the same job inside the slicer already used. CLAUDE.md fixes orientations by rule (seam face down, flange down), so auto-orient is low value. Parity if tried: it must pick the seam-face-down orientation for the head halves.
- **Bridging detection:** no standalone open tool found; only the slicer knows bridges (from its toolpaths).

### Gaps
- Whether `--export-statistics` includes support volume and whether `--inspect-mesh` exists in his installed Orca version: not verified (source is a third-party page covering Orca and Bambu Studio).
- admesh (and its Python bindings) not researched.
- pymeshfix/PyMeshLab behaviour on specifically Fusion "needle" triangles: no source found; only a trial on his export can show it.
- Star counts and licences for pymeshfix and PyMeshLab not retrieved in this pass.

## Q4. Maturity, licence, mapping to home-grown checks, and the parity test (summary table)

### Takeaway
Two cheap tries are worth a parity test: OCC BRepExtrema for clearance (no install) and Orca `--info` as a second mesh
reader (no install). pymeshfix is the one install worth trialling for repair. Everything else is reference.

### Cited Findings
| Tool | Maps to | Maturity / licence (as found) | Parity test |
|---|---|---|---|
| OCC `BRepExtrema_DistShapeShape` via OCP | new: clearance, the "zero overlap isn't a fit" probe | part of OCCT 7.8/7.9, already installed — [OCCT](https://dev.opencascade.org/doc/refman/html/class_b_rep_extrema___dist_shape_shape.html) | read a drawn gap within 0.01 mm; only after overlap = 0 (Mantis 27666) |
| python-fcl | slide-in sweeps with min distance | 0.7.0.10, Oct 2025, Windows classifier — [PyPI](https://pypi.org/project/python-fcl) | per-step zeros match `kit.py`; distance matches BRepExtrema |
| Assemble Them All / ASAP | slide-in / assembly order | research code, 2022 / 2024 — [ATA](https://github.com/yunshengtian/assemble-them-all), [ASAP](https://github.com/makolon/ASAP) | same order/direction as the README; no path on a blocked revision |
| build123d joints | placing parts at a joint angle | range-checked, no collision — [source](https://build123d.readthedocs.io/en/stable/_modules/joints.html) | n/a (second CAD stack) |
| stackcore | tolerance stack-up | Monte Carlo, licence unknown — [PyPI](https://pypi.org/project/stackcore/) | n/a |
| PyMeshLab SDF / trimesh rays | `hole_walls` (broader thin-wall scan) | — [PyMeshLab](https://pymeshlab.readthedocs.io/en/latest/filter_list.html) | 11-14 rig lid reads thin at broken holes, fixed lid passes |
| MeshLib | thickness, repair | 848 stars, non-commercial licence — [GitHub](https://github.com/MeshInspector/MeshLib) | as above |
| OrcaSlicer `--info` | `export.health` | already in toolchain — [CLI ref](https://printago.io/slicer-cli/info) | degenerate count >0 on needle export, 0 after `tidy`; volume within 0.1 % |
| pymeshfix | `export.tidy` | 0.18.1, Apr 2026 — [PyPI](https://pypi.org/project/pymeshfix) | bad faces to 0, volume Δ < 0.01 %, regression overlaps within 0.1 mm³ |
| PyMeshLab angle-with-direction | `tools/overhangs.py` | — [filter list](https://pymeshlab.readthedocs.io/en/latest/filter_list.html) | face-for-face agreement on a known overhang part |
| Tweaker-3 | orientation | v3.9.1 Oct 2021, ~94 stars, GPL-3.0, inactive — [summary](https://kandi.openweaver.com/python/ChristophSchranz/Tweaker-3) | picks seam-face-down for head halves |

### Inferences
- Under the repo's working rules (add a check only where a real failure happened; sim within reach of a test), clearance via
  BRepExtrema is the only item tied to a recorded failure mode (zero overlap that wasn't a fit). The repair swap is tied to
  `export.tidy`'s reason for existing (Fusion needles). The rest has no failure to answer yet.

### Gaps
- No trial was run in this pass; all parity tests above are proposals.
- Activity status as of late 2026 confirmed only for pymeshfix (0.18.1, 2026-04) and python-fcl (0.7.0.10, 2025-10); others are as of the last data found.
