# Mechanics and fit of FDM-printed parts: reusable data, rules and tools

Context for the writer: the project prints PLA (tests), ASA (outdoor) and TPU 95A (bumpers, clips) on a Creality K2 Pro.
It currently uses a flat 25 MPa isotropic crack stress for PLA in a voxel FEM (a known guess). It has its own measured
fits: a 5 mm printed peg wants a 5.1 hole, and M3 holes drawn at 2.5 were too tight. It has seen PLA threads loosen with
reuse and a post snap in a drop. Researched 2026-11-21; source dates are given inline.

## Q1. Open datasets for PLA, ASA and TPU strength by print orientation and layer adhesion

### Takeaway
Every credible source agrees that strength across the layers (Z) is the weak direction. For PLA it is roughly 17-40 MPa
against about 50-60 MPa along the roads, depending on the test and the nozzle temperature. A single isotropic 25 MPa is
too low for in-plane loads and too high for a pure interlayer peel (Prusament's own interlayer test reads 17 ± 3 MPa).
ASA and TPU data by orientation are thinner and mostly come from manufacturer datasheets or conference papers.

### Cited Findings
**PLA, systematic hobby tests (CNC Kitchen):**
- CNC Kitchen, "The Influence of Extrusion Temperature on Layer Adhesion" (2020-12-19), Prusa MK3, dasFilament PLA, mini
  dogbones, 4 standing samples per temperature, flow re-tuned so every sample weighed within ±1%. **Standing (load across
  layers) tensile strength: 20 MPa at 190 °C (under-extruded), 37 at 200, 39 at 210, ~40 at 230, 37 at 250, 32 at 270 °C.
  Lying reference about 60 MPa.** PETG standing: 18/22/30/32/24 MPa at 200/215/230/245/260 °C against 55 lying; at best
  about 60% of lying. Too hot hurts adhesion as much as too cold (suspected moisture/bubbles). Layer height not stated. —
  [CNC Kitchen](https://www.cnckitchen.com/blog/the-influence-of-extrusion-temperature-on-layer-adhesion)
- CNC Kitchen's annealing post found heat treatment did not improve PLA layer adhesion (per search summary; not fetched). —
  [CNC Kitchen annealing](https://cnckitchen.com/blog/better-performing-3d-prints-with-annealing-but-part-1-pla?format=amp)

**PLA, manufacturer datasheet with a separate interlayer test:**
- Prusament PLA datasheet v1.1 (last updated July 2022, mirrored by MatterHackers): filament yield 57 ± 1 MPa (ISO 527);
  printed specimens yield 51 ± 3 MPa "horizontal" and 59 ± 2 MPa "vertical (xz)" (ISO 527-1); **interlayer adhesion
  17 ± 3 MPa**. "Vertical xz" appears to mean printed on edge, not standing upright, so it is not the Z value; the
  separate interlayer row is the Z number. Labels are ambiguous and the PDF text could not be extracted here, so verify
  against Prusa's official sheet. — [Prusament PLA TDS (MatterHackers mirror)](https://www.matterhackers.com/r/xFvGl8);
  interlayer figure seen in [search summary of Prusa forum/TDS](https://forum.prusa3d.com/forum/original-prusa-i3-mk3s-mk3-general-discussion-announcements-and-releases/undestanding-prusament-techsheets)

**PLA, peer-reviewed / academic:**
- One PLA study reports 57.7 MPa loaded along the print direction and 30.8 MPa perpendicular (about 47% lower). — [PMC6414919](https://pmc.ncbi.nlm.nih.gov/articles/PMC6414919)
  (number from search summary; full table not fetched)
- A review states Z-direction strength is significantly lower than in-plane, "sometimes by an order of magnitude" (across
  materials, not PLA-specific). — [par.nsf.gov 10293259](https://par.nsf.gov/servlets/purl/10293259)
- Fayazbakhsh, Movahedi, Kalman (2019) and Chacón et al. (2017) give orientation-dependent PLA values in tables (not
  extracted here). — [Fayazbakhsh et al. 2019 PDF](https://www.torontomu.ca/content/dam/frames/publications/Fayazbakhsh_Movahedi_Kalman_2019.pdf)
- A 2024 PLA paper (Li, Xu & Fang) finds the anisotropy from the interlayer bond is larger than within a layer, so a
  transversely isotropic model about the road axis is questionable for PLA. — [UTS repository PDF](https://opus.lib.uts.edu.au/bitstream/10453/186075/2/1-s2.0-S026382312400243X-main.pdf)

**ASA:**
- Stratasys FDM ASA spec sheet: ultimate tensile about 30 MPa; orientation table about 29 MPa XZ (on edge) and 27 MPa ZX
  (upright). Industrial printer, tuned process; datasheet notes values vary with build conditions. — [Stratasys ASA (UConn mirror)](https://pocc.techpark.uconn.edu/wp-content/uploads/sites/2880/2020/10/MDS_FDM_ASA_0920a.pdf)
- A third-party hobby ASA datasheet lists tensile 43.8 ± 0.8 MPa (X-Y) vs 32.0 ± 0.5 MPa (Z), about 73% retention (brand
  not identified in the summary; one of the ASA TDS hits). — [search results, e.g. PolyLite ASA TDS](https://polymaker.com/wp-content/uploads/lana-downloads/PolyLite_ASA_TDS_EN_V5.4.pdf)
- A Prusa forum user notes Prusament ASA's Z-axis yield and elongation look very low (user reading, not official). — [Prusa forum](https://forum.prusa3d.com/forum/original-prusa-i3-mk3s-mk3-general-discussion-announcements-and-releases/undestanding-prusament-techsheets)
- Rapid Prototyping Journal study (ASA, PC-ABS, ULTEM 9085): on-edge specimens beat flat; best raster ±45° at solid infill.
  ASA-specific MPa not extracted. — [RPJ-06-2023-0204](https://emerald.com/insight/content/doi/10.1108/RPJ-06-2023-0204/full/html)

**TPU:**
- ETS Montréal conference paper (TPU, raster angle and layer height): 0° raster about 9.5 MPa with >250% elongation; planar
  tests ~20 MPa at 0° vs ~5 MPa at 90°; 90° weakest, attributed to interlayer bonding; 0.18 vs 0.24 mm layers strengthened
  interlayer bonds. — [ETS espace PDF](https://espace2.etsmtl.ca/id/eprint/32382/1/166%20-%20Effect%20of%20raster%20angles%20on%20the%20ani.pdf)
- UltiMaker TPU 95A TDS (v2.01, 2025-09-15) states Z interlayer strength is typically the lowest property. — [UltiMaker TPU 95A TDS](https://um-support-files.ultimaker.com/materials/2.85mm/tds/TPU-95A/TDS-TPU95A-V2.01-250915.pdf)
- Hohimer et al.: a negative air gap gave nearly isotropic TPU (reported via the ETS paper); Filaflex 70A paper: 90°
  unidirectional builds without outline contours delaminated. — [Springer s40964-023-00418-7](https://link.springer.com/article/10.1007/s40964-023-00418-7)

**Impact by orientation (relevant to the drop snap):**
- FDM PLA Charpy across published work: 2.5 to 25.9 kJ/m² at 100% infill depending on orientation; upright is the lowest
  in every case in one conference paper; flat vs on-edge order varies by study. Standards differ (ISO 179, ASTM D256/D6110),
  so absolute values do not compare. — [Desu et al. 2020 PDF](https://www.torontomu.ca/content/dam/frames/publications/Desu_Rossi_Mankoo_Fayazbakhsh_Fawaz_2020.pdf); [MDPI Eng. Proc.](https://www.mdpi.com/2673-4591/121/1/14/xml)
- One ISO 179-1 PLA study: 7.61 kJ/m² (Y) best, 4.21 kJ/m² (Z) worst. — [scindeks PDF](https://scindeks-clanci.ceon.rs/data/pdf/proc-0070/2025/proc-00702501076J.pdf)

**Open datasets (raw data):**
- Mendeley "FDM 3D Printing Dataset: printer type, materials, process parameters, tensile, hardness, roughness" (v2). —
  [Mendeley zd6td6svd6](https://data.mendeley.com/datasets/zd6td6svd6/2)
- A Data-in-Brief style set of 11 CSV files of raw load/extension/stress curves (material and orientation not confirmed). — [PMC11099124](https://pmc.ncbi.nlm.nih.gov/articles/PMC11099124)
- NSF PAR: tensile data for ASTM D638 specimens with embedded internal features. — [par.nsf.gov 10540142](https://par.nsf.gov/biblio/10540142)
- Hugging Face "Inova-Mk1-ASTM" dataset. — [ppak10/Inova-Mk1-ASTM](https://huggingface.co/datasets/ppak10/Inova-Mk1-ASTM)

### Inferences
- For the voxel FEM, a two-number PLA card beats one: about 50 MPa along the roads and about 17-25 MPa across layers
  (Prusament interlayer 17 ± 3; CNC Kitchen standing 37-40 at a well-tuned temperature). The current 25 MPa sits between,
  so it is unsafe for any feature loaded across its layers (a vertical post bent at its root) and over-conservative in plane.
  A post printed standing and snapped in a drop is the textbook case: the root bends across the layer seams.
- The spread between sources (17 vs 40 MPa across layers) is mostly process: nozzle temperature, flow, cooling, moisture.
  The K2's own number has to come from a bench test; no dataset transfers directly.
- ASA in Z keeps about 70-90% of XY in the industrial and hobby datasheets found; treat 30 MPa in plane and 20-25 MPa across
  layers as a starting guess only.
- TPU's interlayer weakness matters less for bumpers in compression and more for clips that bend open; orient clips so the
  bend runs along the roads.

### Gaps
- No peer-reviewed PLA Z-tensile value was extracted from a full text in this pass (only search summaries); Fayazbakhsh 2019
  and Chacón 2017 tables still need reading.
- No Creality K2 or high-speed-printer data: CNC Kitchen's numbers are from a Prusa MK3 at moderate speed. Fast printing
  with strong cooling is known to lower layer bonding (Tymrak et al., per search summary), but no number for K2-class speeds was found.
- No TPU 95A interlayer (Z) tensile value was found.
- No systematic drop test of printed enclosures or brackets was found; only Charpy coupons.
- Prusament ASA official Z numbers not retrieved.

## Q2. Screw pull-out, self-tapping into PLA, thread wear with reuse, heat-set inserts vs printed threads, hole sizes

### Takeaway
In pure pull-out, a screw cut straight into a properly undersized PLA hole performs close to a good heat-set insert
(CNC Kitchen: 163 kg tapped vs 205 kg insert in PLA; another test: all M3 methods about 120 kg). The insert's real win is
torque and reuse: in CNC Kitchen's torque tests no insert was the weak link (the M3 bolt failed), and every source agrees
plastic threads survive only a few assembly cycles. No published cycle-count data for PLA was found. M3 heat-set inserts
want about a 4.0 mm hole, 1 mm deeper than the insert.

### Cited Findings
- CNC Kitchen pull-out in PLA (as reported by Hackaday): threaded inserts 205 kg, tapped holes 163 kg. — [Hackaday 2022-11-01](https://hackaday.com/2022/11/01/the-best-threaded-holes-for-resin-parts)
- CNC Kitchen insert comparison (Hackaday, 2019-12-12): three press-in M3 insert styles from ~1 cent to 25 cents each; the
  cheapest were far worse in pull-out than an M3 screw threaded into an undersized printed hole; mid-price beat the most
  expensive; in torque, none of the inserts was the weak point (the M3 bolt failed every time), and any insert beat threading
  straight into plastic. No numbers in the article. — [Hackaday](https://hackaday.com/2019/12/12/are-you-getting-your-moneys-worth-from-threaded-inserts/)
- CNC Kitchen 2019 M5 comparison (printed threads, tapped/screw-cut threads, heat-set inserts), 50 test parts, horizontal
  and vertical holes; no numbers in the article; video holds them. — [Hackaday 2019-03-26](https://hackaday.com/2019/03/26/threaded-3d-printed-part-comparison)
- Embedded Computing test: M3 pull-out showed very little difference between a screw driven directly, a heat-set insert and
  a Helicoil; all failed around 120 kg. — [Embedded Computing](https://www.embeddedcomputing.com/guest-blogs/3d-printed-fasteners-part-1-inserts)
- CNC Kitchen heat-set insert guide (2021-10-01): iron 10-20 °C above print temperature (PLA about 225 °C); melt ~90% in,
  press flush with a flat tool and hold; blind hole about 1 mm deeper than the insert; the M3 test part spans 4.0-4.4 mm holes
  in three orientations; choose the smallest hole that takes the insert without a burr. — [CNC Kitchen](https://www.cnckitchen.com/blog/tipps-amp-tricks-fr-gewindeeinstze-im-3d-druck-3awey)
- Insert maker chart: most M3 brass heat-set inserts need a 4.0 mm (−0/+0.1) pilot in PLA, PETG, ABS; depth at least insert
  length (4.7 mm for that part). — [accu-components](https://accu-components.com/us/p/488-threaded-insert-hole-size-charts-for-3d-printing-pla-petg-resin)
- McMaster flanged M3 heat-set insert: max hole 4 mm, min material thickness 6.5 mm. — [McMaster 94459A769](https://www.mcmaster.com/product/94459A769/)
- PEM press-in M3 pull-out benchmark: about 556 N in ABS, 1245 N in polycarbonate (moulded plastic, different insert type). —
  [search summary of PEM/accu tables](https://www.pemnet.com/de/products/product-finder/nfpa-m3/)
- Sculpteo (MJF PA12): insert pull-out from 477 N (M2 short) to over 1800 N (M5, M6) with recommended housing geometry. —
  [Sculpteo](https://www.sculpteo.com/en/3d-learning-hub/design-guidelines/pull-out-resistance-of-threaded-inserts-testing-and-results/)
- Reuse: Formlabs says self-tapping screws in prints won't hold up as well as metal to assembly/disassembly cycles; Sculpteo's
  auto-tapping test found the method very sensitive to repetitions; Hubs says self-tapping is not suited to regular
  disassembly. — [Formlabs](https://formlabs.com/global/blog/adding-screw-threads-3d-printed-parts/); [Sculpteo blog](https://www.sculpteo.com/blog/2017/03/29/3d-printed-screw-threads-which-material-which-design/); [Hubs](https://www.hubs.com/knowledge-base/how-assemble-3d-printed-parts-threaded-fasteners/)
- Hubs: start with a pilot giving roughly 75-80% thread engagement. — [Hubs](https://www.hubs.com/knowledge-base/how-assemble-3d-printed-parts-threaded-fasteners/)
- MakerWorld guide (Bambu community) has hole tables by screw type, material (PLA, PETG, HF PETG) and print orientation; it
  warns black PLA Basic shrinks differently; Bambu forum gives 5 mm engagement for M3 in PLA. — [MakerWorld post 1182854](https://makerworld.com/en/community/post/1182854); [Hackaday 2026-05-07 on it](https://hackaday.com/2026/05/07/how-to-avoid-failed-screw-holes-in-3d-printed-parts/); [Bambu forum](https://forum.bambulab.com/t/how-to-design-screw-holes-for-3d-printing/217352)
- Anecdotal hole sizes from Hackaday comments: M3 at 2.8 mm, M2 at 1.8 mm (unverified reader comment); another commenter: plastic
  threads usually survive one assembly in PLA/PETG/PCTG. — [Hackaday 2019 comments](https://hackaday.com/2019/03/26/threaded-3d-printed-part-comparison); [Hackaday 2026 comments](https://hackaday.com/2026/05/07/how-to-avoid-failed-screw-holes-in-3d-printed-parts/)
- Hackaday commenter: sheet-metal screws push plastic aside; screws made for plastic cut cleaner and survive "a handful" of
  cycles. — [Hackaday](https://hackaday.com/?p=810591)
- Relaxation over time: self-tapping screws in glass-filled PEI lost 13.4-17.8% of tightening torque to relaxation (moulded
  PEI, not printed PLA). — [Aalto PDF](https://acris.aalto.fi/ws/portalfiles/portal/128779050/s11665-023-08278-6.pdf)
- PLA creeps measurably well below its glass transition; ±45° infill relaxed least in one study. — [arXiv 2302.11240](https://arxiv.org/pdf/2302.11240); [PMC9147248](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9147248/)
- Printed PLA screws: torque failures as low as 1.24 N·m (11 in-lb); one horizontal screw reached 145 in-lb (about 16 N·m). —
  [Hackaday 2024-12-03](https://hackaday.com/2024/12/03/torque-testing-3d-printed-screws)

### Inferences
- The project's "M3 at 2.5 too tight" matches the community range (2.8 mm reader figure; 75-80% engagement rule). 2.5 is
  about the tap-drill size for a metal thread, too small for plastic that also shrinks inward.
- The loosening with reuse is expected, not a fault in the screw plate: every source says plastic threads are a one-to-few
  cycle joint. For any joint that comes apart more than a few times, a heat-set insert (4.0 mm hole, depth insert + 1 mm,
  wall ≥ about 1.5-2 mm) is the standard answer. Pull-out was never the problem; torque and reuse are.
- Creep explains loss of clamp between sessions even without reuse; PLA is the worst of the three materials for this.

### Gaps
- No published cycle-count curve (strip torque vs number of reassemblies) for M2/M3 in PLA or ASA was found.
- No Ruthex datasheet numbers were retrieved (pull-out N, hole sizes); CNC Kitchen's own insert pull-out N values sit in videos.
- No M2 heat-set insert hole size from a primary source was retrieved.

## Q3. Open tools, calculators, anisotropic material cards and fit/tolerance calibration

### Takeaway
There is no mature, open, Python-first "printed-part strength calculator". What exists: parametric fit-test generators
(OpenSCAD, MIT-style hobby repos), published orthotropic/transversely isotropic modelling approaches with lamina constants
in papers, and a few raw tensile datasets. The project's own fit tests (5.1 hole for a 5 mm peg) are already the right kind
of tool; the generators mainly save drawing time.

### Cited Findings
- argoolsbee/tolerance-test-parametric (GitHub): OpenSCAD recreation of a tolerance test; you set size and offsets in
  `tolerance_test.scad`; print with the real part's settings and filament. License/date not verified. — [GitHub](https://github.com/argoolsbee/tolerance-test-parametric)
- glsorre gist: printer-agnostic OpenSCAD clearance test; pass a list of clearances to the main module. — [Gist](https://gist.github.com/glsorre/aecdf84179a1fd6706fed2924907d7bc)
- Printables "quick and simple customizable tolerance test generator" and "Printer Tolerance Test" (10116); MakerWorld
  customizable tester (start tolerance, step, count; 3-hole quick or 10-hole board). — [Printables 239020](https://printables.com/model/239020-quick-and-simple-customizable-tolerance-test-gener); [Printables 10116](https://www.printables.com/model/10116-printer-tolerance-test); [MakerWorld 2460582](https://www.makerworld.com/en/models/2460582)
- Ed Nisley's OpenSCAD fit test blocks (2014), clearance adjustable per printer. — [softsolder.com](https://softsolder.com/2014/06/10/fit-test-blocks-for-3d-printers-openscad-version/)
- All3DP overview of tolerance tests and improving them. — [All3DP](https://all3dp.com/2/3d-printing-tolerances-test-fdm/)
- Anisotropic modelling: transversely isotropic model (fewer constants than orthotropic) used for FDM parts; E1/E2 from 0° and
  90° single-layer tests, G12 per ASTM D3518 (Materials & Design 2016); CLT with lamina E1, E2, ν12, G12 predicts build-orientation
  effects (Springer s00170-020-06138-4); Torre & Brischetto (2022) characterise and FE-validate orthotropic PLA; Bonada et al. use a
  transversely isotropic FE model with infill effects. — [Poliba preprint](https://iris.poliba.it/retrieve/handle/11589/58649/329641/Pre_Print%20Materials%20and%20Design%2090%20(2016)%20453%BF458.pdf); [Springer](https://link.springer.com/10.1007/s00170-020-06138-4); [PoliTo PDF](https://iris.polito.it/bitstream/11583/2955150/3/16_Torre_Brischetto_3x3_Rev_04.pdf); [PMC8468210](https://pmc.ncbi.nlm.nih.gov/articles/PMC8468210)
- Li, Xu & Fang (2024) argue the interlayer direction dominates anisotropy in PLA, so a model with a distinct Z (layer-normal)
  axis is needed. — [UTS PDF](https://opus.lib.uts.edu.au/bitstream/10453/186075/2/1-s2.0-S026382312400243X-main.pdf)
- Raw-data sources usable for fitting a card: see Q1 datasets (Mendeley, PMC CSVs, NSF PAR, Hugging Face Inova-Mk1-ASTM).

### Inferences
- The cheapest upgrade to the voxel FEM is not a full orthotropic stiffness matrix but an anisotropic failure check: tag each
  voxel's layer-normal direction (it is just the print Z after the part is oriented) and compare the stress normal to the layers
  against a Z allowable (about 17-25 MPa PLA) and in-plane stress against about 50 MPa. Stiffness can stay isotropic for a prototype.
- Fit generators would replace hand-drawn calibration plates; the project's measured 5.0 peg / 5.1 hole (0.05 per side) is
  consistent with the per-side numbers it already uses (0.10-0.15 for slides and drop-in pockets). No generic printer-class table
  beats a test on the K2 with the exact filament and color.

### Gaps
- No open Python strength calculator for printed parts was found; license and maintenance status of the OpenSCAD generators not checked.
- No published numeric E1/E2/G12 lamina set for PLA was extracted (the papers above hold them).
- No free tool found that maps slicer road directions into an FE model (Ansys/Digimat-style tools are paid).
- No published fit/clearance table "by printer class" with numbers was found; the guides recommend testing your own printer.

## Q4. How each find replaces or checks a guess, and the bench test to confirm it on the K2

### Takeaway
Each external number should enter the project as a prediction with a small K2 bench test attached, matching the project's
"measured before printed" rule. Five short tests cover most of the guesses: a layer-adhesion pair, a peg/hole ladder, an M3
self-tap ladder with reuse counting, an insert ladder, and a drop/bend of a standing post.

### Cited Findings
- CNC Kitchen's method (standing vs lying dogbones, weigh-matched samples, temperature sweep) is the template for a layer-adhesion
  test. — [CNC Kitchen](https://www.cnckitchen.com/blog/the-influence-of-extrusion-temperature-on-layer-adhesion)
- CNC Kitchen's insert method (hole ladder 4.0-4.4 mm in three orientations, smallest hole without a burr). — [CNC Kitchen](https://www.cnckitchen.com/blog/tipps-amp-tricks-fr-gewindeeinstze-im-3d-druck-3awey)
- Hole-size guides tell users to validate per filament and color (black PLA shrinks differently). — [MakerWorld post 1182854](https://makerworld.com/en/community/post/1182854)
- Insert makers recommend pull-out and torque tests in the final plastic to fix the hole diameter. — [SIMAF/SERPLAST PDF](https://cdn.shopify.com/s/files/1/0609/7869/2270/files/SIMAF-plastiques_uk7V2en.pdf)

### Inferences (proposed bench tests; none run yet)
- **Layer adhesion (replaces the 25 MPa guess).** Print 3 standing and 3 lying bars of the same section on the K2 with the
  production PLA profile. Load each as a cantilever with a luggage scale or hang weights until it snaps; compute bending stress
  at the root. Expect lying about 50-60 MPa and standing 17-40 MPa. Use the standing number as the Z allowable. Negative
  control: a standing bar printed 20 °C colder should read clearly lower (CNC Kitchen: 190 °C gave half of 230 °C). Repeat
  for ASA once outdoor parts are drawn.
- **Peg/hole ladder (checks the 0.05-per-side rule outside 5 mm).** One of the OpenSCAD generators, or the project's own plate,
  at 3, 5 and 8 mm with holes in 0.05 mm steps, printed in both orientations. Confirms whether 0.05 per side holds at other
  sizes and in vertical holes.
- **M3 self-tap ladder with reuse count (fixes the 2.5 mm hole and names the loosening).** Bosses at 2.5, 2.6, 2.7, 2.8, 2.9 mm,
  5 mm engagement. For each: does the screw start without cracking the boss, then drive in and out N times and note the cycle
  at which it spins freely. Expect 2.7-2.8 to work and a few cycles before loosening. Negative control: 2.5 should crack or
  bind as already seen.
- **Heat-set insert ladder (if inserts are adopted).** Holes 3.9-4.3 mm in 0.1 steps, depth insert + 1 mm, horizontal and
  vertical. Pick the smallest without a burr; then a hand pull/torque check against a self-tapped boss at the chosen size.
  Requires buying inserts (confirm what he has on hand first).
- **Standing-post drop (checks the snap).** Print the snapped post's root section standing and lying (or with the post turned
  so the bending load runs along the roads); drop each from the same height a fixed number of times. Expect the lying one to
  survive far longer; that confirms the failure is interlayer, not overall strength.

### Gaps
- Whether a hand cantilever with a luggage scale is accurate enough to separate 17 from 40 MPa was not checked against a reference;
  it should be, given the factor-of-two gap, but this is an inference.
- No source gives a drop-height-to-failure relation for printed parts, so the drop test is comparative only.
