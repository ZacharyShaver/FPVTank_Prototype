# Print-farm tooling and prediction tracking for the Scorpion robot (researched 2026-11-21)

Context the notes map onto: `tools/k2.py` already calls stock Moonraker on the K2 Pro at port 7125: `/printer/objects/query`,
`/server/files/list`, `/server/files/upload`, `/server/history/list`, `/printer/print/start` and `/printer/print/{pause,resume,cancel}`.
`tools/orca.py` slices headless. The repo's own survey (`research/existing-tools/README.md`, 2026-11-20) already lists pymoonraker and
moonraker-api as "worth knowing, not now" and the print gate, predictions and timeline as "nothing found does this". House rule: no
calibration, leveling or raw G-code sent by automation.

## Klipper/Moonraker ecosystem: clients, farm managers, filament, queue, history, timelapse, and K2-specific tools (with risks on a stock printer)

### Takeaway
Most of the ecosystem's value on a stock K2 Pro is already in reach through Moonraker's own HTTP API, which `k2.py` uses: history, metadata,
and the job queue if Creality's build enabled it. Nearly every add-on (Spoolman, timelapse, Obico, OctoEverywhere, SimplyPrint's direct
route, the Creality Helper Script, HelixScreen) needs root SSH or a `moonraker.conf` edit. The stock K2's HTTP file API can't reach
`moonraker.conf`, so each of those breaks the stock-printer constraint and should be flagged as a risk.

### Cited Findings
**Stock K2 facts**
- Stock K2 series runs Moonraker on port 7125 (direct) and 4408 (nginx proxy serving Fluidd). Moonraker's config file is outside the file API,
  so HTTP can't edit it. A `moonraker.conf` under the writable root is never read. Stock UI, Creality's AI spaghetti detection, Moonraker and
  Fluidd all run by default. — [HelixScreen K2 page](https://helixscreen.org/dev/printers/creality-k2/)
- The page lists the CFS as RS-485, 4 spools a unit, up to 4 units. Its protocol is in Creality's closed-source Cython module, and Klipper
  exposes it as `box`, `filament_rack` and `motor_control` objects. The K2 CPU is a dual Cortex-A7 the page calls "very" limited, and stock has
  no curl, only BusyBox wget without HTTPS. K2 Pro listed "community-confirmed running", 2026-09. — [HelixScreen K2 page](https://helixscreen.org/dev/printers/creality-k2/)
- Root is enabled from the touchscreen (Settings, "Root account information", a disclaimer and a 30 s wait) and gives SSH as root.
  — [HelixScreen K2 page](https://helixscreen.org/dev/printers/creality-k2/); [OctoEverywhere K2 Plus blog](https://blog.octoeverywhere.com/?p=6702)
- Stock firmware updates go by USB .img through the screen. An outdated CFS firmware is "automatically and forcibly upgraded" during a K2 Pro
  firmware upgrade. — [Creality wiki, K2 Pro CFS firmware guide](https://wiki.creality.com/en/k2-flagship-series/k2-pro/k2pro-cfs-firmware-upgrade-guide)

**K2 root mods (risk: all need root)**
- Creality Helper Script for K2 (bbraeu fork). Needs root SSH. v2.0.0 swaps in upstream Moonraker, keeping Creality's build as a fallback.
  A leftover Creality boot script could start a second Moonraker that takes port 7125. Before v2.1.0 it edited `box.cfg`, `gcode_macro.cfg`
  and `printer.cfg` on every boot without asking. One release moved Entware because it could fill the 240 MB system partition.
  — [bbraeu/Creality-Helper-Script-K2](https://github.com/bbraeu/Creality-Helper-Script-K2); [v2.0.0](https://github.com/bbraeu/Creality-Helper-Script-K2/releases/tag/v2.0.0); [v2.1.0](https://github.com/bbraeu/Creality-Helper-Script-K2/releases/tag/v2.1.0); [v2.2.0](https://github.com/bbraeu/Creality-Helper-Script-K2/releases/tag/v2.2.0)
- A user report says a Helper-Script macro overrode Creality's CFS macros and broke filament load and unload mid-print.
  — [Guilouz wiki discussion #797](https://github.com/Guilouz/Creality-Helper-Script-Wiki/discussions/797)
- HelixScreen (replacement touch UI) stops and disables the stock `/etc/init.d/app`, and with it Creality's spaghetti-detection loop, so
  detection becomes yours. The stock stop routine's `killall -9` can also take down the LAN `web-server`. It replaces the stock `wifi-server`.
  — [HelixScreen K2 page](https://helixscreen.org/dev/printers/creality-k2/)
- Jacobean's Kalico port replaces Creality's firmware completely. It is not stock. — [HelixScreen K2 page](https://helixscreen.org/dev/printers/creality-k2/)
- Other K2 root-mod repos exist: [jamincollins/k2-improvements](https://github.com/jamincollins/k2-improvements) and the
  [sw3defy K2 Plus Helper Script wiki](https://sw3defy.github.io/Creality-Helper-Script-Wiki-K2-Plus/helper-script/). Not read in detail.

**Moonraker's own APIs (stock, no install)**
- History: `/server/history/list` (limit, start, since, before, order) and `/server/history/totals`. — [Moonraker history API](https://moonraker.readthedocs.io/en/latest/external_api/history/)
- Job queue: `GET /server/job_queue/status`, `POST/DELETE /server/job_queue/job`, `POST /server/job_queue/{pause,start,jump}`. FIFO with duplicates
  allowed. Enqueueing a missing file fails the whole request, and unknown IDs are silently ignored on delete. `automatic_transition: false`
  pauses after each job. `job_transition_gcode` is a config option that runs G-code between jobs. — [Moonraker job queue API](https://moonraker.readthedocs.io/en/latest/external_api/job_queue/)
- File metadata: `GET /server/files/metadata` returns `estimated_time` (s), `filament_weight_total` (g), `slicer` and `thumbnails` (width, height,
  size, relative_path). `POST /server/files/metascan` forces a rescan. `GET /server/files/thumbnails` lists thumbnail paths relative to the
  gcodes root. Fields the parser can't read are omitted. — [Moonraker file manager API](https://moonraker.readthedocs.io/en/latest/external_api/file_manager/)

**Python clients**
- A search found no clear, maintained Python wrapper for history and queue. Most people call the REST or websocket API directly.
  — [search summary of Moonraker docs](https://moonraker.readthedocs.io/en/latest/web_api/). The repo survey already names
  [pymoonraker](https://pypi.org/project/pymoonraker/) and [moonraker-api](https://pypi.org/project/moonraker-api/2.0.3/). Their PyPI pages didn't
  load this session (see Gaps).

**Filament: Spoolman**
- Spoolman is a self-hosted spool database. Moonraker has a native `[spoolman]` section (server URL required, `sync_rate`) that subtracts used
  filament from the active spool. It has an API to get and set the active spool, and null means tracking is off. Supported front-ends are
  Moonraker, Fluidd, KlipperScreen and Mainsail. — [Moonraker integrations](https://moonraker.readthedocs.io/en/latest/external_api/integrations/); [Spoolman](https://github.com/Donkie/Spoolman); [Mainsail spool management](https://docs.mainsail.xyz/features/spool-management/)
- A Spoolman discussion notes that Spoolman doesn't itself know the active spool (Moonraker does), and recorded weights drift from the real reel.
  — [Spoolman discussion #272](https://www.github.com/Donkie/Spoolman/discussions/272)

**Failure detection and remote access**
- Obico: open source client to server, including the AI failure detection. The self-hosted server runs on Docker or docker-compose (web UI on port 3334),
  and `moonraker-obico` installs on the Klipper host. — [obico-server](https://www.github.com/TheSpaghettiDetective/obico-server); [Obico Klipper setup](https://obico.io/docs/user-guides/klipper-setup); [Fluidd docs on Obico](https://docs.fluidd.xyz/configuration/obico_for_remote_access)
- OctoEverywhere on the K2 Plus is installed over root SSH, or as Helper Script option 13. — [OctoEverywhere K2 Plus blog](https://blog.octoeverywhere.com/?p=6702); [sw3defy wiki](https://sw3defy.github.io/Creality-Helper-Script-Wiki-K2-Plus/helper-script/)
- SimplyPrint (a hosted service, not local): the direct-Klipper route on the K2 requires root access. Through Klipper it can't map or sync CFS
  slots, and print start options are missing. The alternative "SimplyPrint Client" app runs on another device on the LAN.
  — [SimplyPrint K2 Pro setup](https://simplyprint.io/setup-guide/creality/k2-pro/on-printer); [SimplyPrint K2 Plus setup](https://simplyprint.io/setup-guide/creality/k2-plus); [SimplyPrint client](https://simplyprint.io/setup-guide/creality/k2-plus/client/connect)
- 3DPrinterOS (cloud) has a help article on connecting K1 Max / K2 Pro / K2 Plus printers. — [3DPrinterOS help](https://intercom.help/3DPrinterOS/en/articles/9681279-how-to-connect-a-creality-3v3-ke-k1-max-k2-pro-plus-to-3dprinteros) (title only, not read)

**Timelapse**
- Creality's built-in K2 Plus time-lapse is on by default, uses the chamber camera at 30 fps, and skips clips under 1 s. — [Creality wiki K2 Plus timelapse](https://wiki.creality.com/en/k2-flagship-series/k2-plus/time-lapse-photography)
- moonraker-timelapse on the K2 Plus comes through the Helper Script (root). It needs "Camera Support" first and a go2rtc snapshot on port 4409.
  It captures on layer change through slicer G-code hooks, and output goes to `/mnt/UDISK/printer_data/timelapse/`.
  — [sw3defy wiki: moonraker-timelapse K2 Plus](https://sw3defy.github.io/Creality-Helper-Script-Wiki-K2-Plus/helper-script/moonraker-timelapse-k2plus/)

### Inferences
- **Maps to `k2.py`:** keep it. No found client adds anything `k2.py` needs, and a wrapper would add a dependency over 6-8 endpoints.
  Cheap wins inside it: `/server/history/totals`, `/server/files/metadata` (time and grams before a start), and `/server/job_queue/status`.
  *Parity test:* run `k2.py history` against `GET /server/history/list` from Fluidd's history tab (port 4408) for the last 10 jobs. Filenames,
  status and durations should match.
- **Job queue:** possibly present on stock, untested. *Probe:* `GET /server/job_queue/status` read-only. A 404 means the component isn't loaded,
  and enabling it needs a `moonraker.conf` edit, so root. Never set `job_transition_gcode`: it is raw G-code from automation. With one printer
  and a person clearing the bed, a queue adds little. The memory rule "ask bed clear before start" argues against automatic transition.
- **Spoolman (maps to `hardware-on-hand` for filament):** useful in principle, but it needs a `[spoolman]` block in `moonraker.conf`,
  unreachable on stock (inference from the HelixScreen page). It also probably doesn't see CFS slots, since the CFS is in closed Creality code.
  A rootless alternative is to run Spoolman locally and have `k2.py` post `filament_weight_total` from the metadata after each job.
  *Parity test:* weigh one spool before and after a print, and compare with Spoolman's decrement.
- **Obico / OctoEverywhere / SimplyPrint / Helper Script / HelixScreen:** reject on the stock-printer rule. All need root, and HelixScreen
  removes the K2's own AI detection, which the "don't babysit prints" memory relies on. The stock Creality detection already covers Obico's job.
- **Timelapse:** use Creality's built-in one, if the K2 Pro matches the K2 Plus. The `timelapse` folder might be reachable through
  `/server/files/list`. *Probe:* list roots with `GET /server/files/roots` (read-only).

### Gaps
- No K2 Pro-specific confirmation of which Moonraker components (job_queue, history, spoolman, timelapse) the stock build loads. Ask the
  printer with `GET /server/config` or `/server/info` (read-only) to settle it.
- pymoonraker and moonraker-api versions, licenses and maintenance status: their PyPI pages didn't render.
- Obico on a stock K2: no source found. Assumed root-only, like OctoEverywhere.
- No found source says whether Creality's K2 Pro time-lapse files are exposed through Moonraker's file roots.
- Fluidd and Mainsail as farm managers: the stock K2 already serves Fluidd on 4408. No multi-printer farm manager is needed for one printer.
  None was researched further.

## Print metadata: time and gram estimates, and thumbnails from headless OrcaSlicer

### Takeaway
Stock K2 Moonraker doesn't recognise OrcaSlicer G-code, so metadata (time, grams, thumbnail) comes back empty. The fix is a root-only patch to
Moonraker's `metadata.py`. The rootless route is to read the numbers from the slicer output on the PC: `slice_info.config` in an exported 3MF, or
the G-code header comments. Headless thumbnails may come out blank.

### Cited Findings
- On a stock K2, OrcaSlicer files show "Slicer: Unknown" in Fluidd with no thumbnail and a filename-guessed time. The page says Moonraker's
  `metadata.py` has no OrcaSlicer entry in its identifier dict. Their fix is to add an `OrcaSlicer` alias (as for PrusaSlicer, SuperSlicer and
  BambuStudio) and restart Moonraker. Creality's Moonraker snapshot is said to predate OrcaSlicer's wide adoption, and the patch is lost on
  reflash. Bambu Studio files should already parse. Published 2026-05-09. — [Harktech K2 OrcaSlicer metadata fix](https://harktech.co.uk/help/k2-orcaslicer-metadata-unknown-fix)
- OrcaSlicer CLI: `--export-3mf` writes the sliced project, `--export-slicedata` writes a slice cache for reuse (not a report), and flag names have
  shifted across versions. — [OrcaSlicer wiki CLI actions](https://www.orcaslicer.com/wiki/cli/cli_actions); [Printago Orca CLI reference](https://printago.io/blog/orca-slicer-cli-reference)
- In a Bambu/Orca 3MF, `Metadata/slice_info.config` holds per-plate print time (s) and filament weight (g). Plate previews are
  `Metadata/plate_N.png`. One source reports the PNG is blank when sliced headlessly. — [dev.to: what's inside a Bambu/Orca 3MF](https://dev.to/joyfunc/whats-actually-inside-a-bambuorca-3mf-24p0); [Printago 3MF format](https://printago.io/blog/3mf-file-format)
- fabprint (PyPI): a headless pipeline that arranges, orients, slices and sends to a printer from a TOML config. Not evaluated. — [fabprint 0.1.61](https://pypi.org/project/fabprint/0.1.61/)

### Inferences
- **Maps to `orca.py` / `k2.py`:** parse time and grams on the PC from the G-code header or `slice_info.config`, print them before `k2.py start`,
  and log them per print (`process/timeline/prints.csv`). That gives an estimate-vs-actual pair against `/server/history/list`'s duration and
  filament_used. Don't patch `metadata.py`: it needs root.
- *Parity test:* slice one part both in the Orca GUI and through `orca.py`. Header time and grams should match the GUI's figures, and the history
  entry's `print_duration` should land within roughly 10 % of the estimate (tolerance is a guess; set it after one reading).
- Thumbnails only matter for the touchscreen and Fluidd. Since Moonraker won't parse Orca files on stock anyway, skip them, or render a PNG
  from the STL on the PC for the timeline page.

### Gaps
- Not confirmed which Orca version `orca.py` uses, or whether its headless thumbnail is blank on this setup. Check one output.
- The exact OrcaSlicer G-code header keys for weight were not read from a primary source.

## Experiment tracking and prediction scoring for hardware iteration

### Takeaway
Nothing found does "written predictions before a print, scored after the bench" for hardware as a product. The closest practices are science
pre-registration (commit before data, the commit timestamp as evidence: what the repo already does) and proper scoring rules (Brier) from
forecasting. Small Python scorers exist (predictionscorer, calikit, properscoring). ML trackers (DVC, MLflow) track params and metrics files, not
pass/fail predictions about physical fits.

### Cited Findings
- Pre-registration means recording predictions before seeing results, and can be done right before the next round of data collection.
  — [Center for Open Science, prereg](https://www.cos.io/initiatives/prereg)
- A 2023 paper proposes two-step pre-registration for predictive modelling (before training, before testing). It warns that the act alone is not
  a stamp of good science. — [arXiv 2311.18807](https://arxiv.org/abs/2311.18807v1); [Gelman blog discussion](https://statmodeling.stat.columbia.edu/2023/12/06/exploring-pre-registration-for-predictive-modeling/)
- A solo researcher commits hypotheses and scoring rules to git before running. Their caveat: "A Git commit isn't proof against tampering, it's
  proof that tampering would show up in the log." — [dev.to pre-registered hypothesis](https://dev.to/yuhaolin2005/i-pre-registered-a-hypothesis-600-api-calls-later-the-data-killed-it-1aec)
- The Brier score is the mean squared difference between forecast probabilities and the 0/1 outcomes. — [UVA Library: A brief on Brier scores](https://library.virginia.edu/data/articles/a-brief-on-brier-scores)
- predictionscorer (Python): Brier, log, practical and quadratic rules, with a 0-2 Brier range in its convention. — [PyPI predictionscorer](https://pypi.org/project/predictionscorer/); [GitHub](https://www.github.com/yhoiseth/python-prediction-scorer)
- calikit: zero-dependency calibration audit (Brier, log loss, ECE, reliability diagram), binary outcomes only. — [PyPI calikit](https://pypi.org/project/calikit/)
- properscoring: older proper-scoring-rules package. — [SciPy-User announcement, 2015](https://www.python.org/pipermail/scipy-user/2015-November/036767.html)
- A paper on calibration scoring rules for practical prediction training. — [arXiv 1808.07501](https://arxiv.org/pdf/1808.07501)
- DVC experiments are git refs (`.git/refs/exps`), local with no server. It tracks params, metrics and plots from YAML, JSON or CSV files, and
  `dvc exp show` compares them. — [DVC experiment management](https://DVC.org/doc/user-guide/experiment-management); [DVC experiment tracking](https://doc.dvc.org/start/experiments/experiment-tracking)
- In a typical pairing, DVC versions large files and MLflow tracks params, metrics and artifacts per run with a UI. — [Chicago AI Science: MLflow + DVC](https://chicago-aiscience.github.io/mlflow-dvc)

### Inferences
- **Maps to predictions (`process/checks/predictions/*.md`):** keep the git-committed markdown. It already is pre-registration with commit
  timestamps. Adding a probability to each prediction ("p = 0.8 the box slides in by hand") would let a Brier score per print and per check
  family be computed in about 10 lines, or with calikit. The score would show whether the checks are overconfident. *Parity test:* hand-score
  the last 3 prints' predictions, then run the scorer. It must reproduce the hand scores, and on a negative control where every outcome is
  flipped it must read worse.
- **Maps to the ledger (`research/data/*.csv`) and `iterations_live.csv`:** DVC could index these CSVs as "metrics" and diff them across
  commits (`dvc metrics diff`), but the repo isn't an ML pipeline. Adopting DVC adds a tool for a `git diff` the CSVs already get. MLflow adds a
  server and UI for a single person. Not worth it at this scale. *Parity test, if tried:* `dvc metrics show` on `check_failures.csv` reproduces
  the counts `process/checks/audit.py` prints.
- Sim runs (`sim/gauges/noisy.py` seed spreads) are the one ML-shaped piece. DVC or MLflow would fit there, but searches are parked by the
  working rules.

### Gaps
- Weights & Biases, Aim, Sacred and Jupyter lab-notebook templates were not researched this session (budget). From prior knowledge, W&B is
  cloud-first (it can self-host), and Aim and Sacred are local ML trackers. All are ML-run-centred. Unverified here.
- Kanban/Notion templates: not researched (not local-first; Notion needs OAuth here).
- No source found on pre-registration or Brier scoring applied to mechanical prototyping specifically.

## Gates that block manufacture until measurements are recorded (stage-gate, FMEA, QMS/PLM, InvenTree)

### Takeaway
InvenTree (MIT, self-hosted, Python API) is the closest open tool. Part "test templates" can be marked required, and reports check
`passedAllRequiredTests`. That is a stock-item acceptance gate after manufacture, not a gate before printing on design numbers. Open FMEA tools
are small and immature. Nothing found reproduces the print gate's "every fit-critical number has a provenance" rule.

### Cited Findings
- InvenTree test templates are defined on the Part. Stock items record results against them. A template can be marked required ("essential for
  accepting a stock item"), require a value, or require an attachment. Deleting a template deletes its results, so disable instead. The latest
  result per test name decides pass or fail. Results go in via the REST API or the Python interface. Reports use
  `passedAllRequiredTests`. — [InvenTree docs: stock test results](https://docs.inventree.org/en/stable/stock/test/); [part test templates](https://docs.inventree.org/en/latest/part/test/); [test reports](https://docs.inventree.org/en/stable/report/test/)
- InvenTree is MIT-licensed. — [inventree/InvenTree](https://github.com/inventree/InvenTree). Python client `inventree` on PyPI (MIT). The search showed versions 0.17.1 and 0.23.2,
  current not confirmed. — [PyPI inventree](https://pypi.org/project/inventree/)
- inventree-test-statistics plugin: statistics on test data. Its settings are listed as TODO, so it is not an enforcer. — [PyPI inventree-test-statistics](https://pypi.org/project/inventree-test-statistics/)
- Open FMEA tools: FMEAApp (dromation/open-fmea, Python/Tkinter, saves text/JSON/XML/SQL), with no review workflow shown. — [open-fmea](https://github.imc.re/dromation/open-fmea).
  RAMSTK (ReliaQual, Python reliability toolkit). — [RAMSTK](https://github.com/reliaqualassociates/ramstk). NASA has an FMEA tool (MSC-25379-1).
  — [NASA software catalog](https://software.nasa.gov/software/MSC-25379-1). DLR graFMECA visualises an FMECA table from CSV. — [DLR graFMECA](https://www.dlr.de/en/rm/research/publications-and-downloads/software/grafmeca)

### Inferences
- **Maps to the print gate (`process/checks/print_gate.py`, `process/checks/measures/*.csv`):** keep it. InvenTree's required-test model checks a
  *built item* against tests, and the gate checks a *design's inputs* for provenance before the build. They are complementary. InvenTree's
  test templates could hold the bench results (fit by hand, wiggle in mm), but that duplicates the ledger in a Django server.
- **Maps to the hardware-on-hand list (memory `hardware-on-hand.md`):** InvenTree is the natural fit if the stock list grows: screws,
  bearings, servos and filament as stock with locations and quantities, and its API readable by `print_gate.py` (for example, "is the M3 x 10
  button in stock?"). The cost is a Docker or Django server to run. *Parity test:* load the current hardware list, have a script reproduce it from
  the API, and have the gate refuse a part whose screw count is 0 in InvenTree (negative control: set the count to 0).
- **Maps to the check registry (`process/checks/registry.csv` with negative controls):** FMEA tables are the engineering analogue (failure mode,
  effect, detection). The found tools are small desktop apps with no git-native format or gating, so they add nothing over the CSV.
  The registry's "detection" column plays the role of FMEA's detection rating.
- **Timeline page:** nothing found to replace it. ML trackers' UIs (MLflow) are run tables, not print histories with pictures.

### Gaps
- Stage-gate (Cooper) process literature and OpenPLM were not researched this session. No source cited; the OpenPLM project status is unknown.
- I didn't find any open QMS/PLM that blocks a manufacturing step on recorded measurement provenance.
- Whether InvenTree can run lightly enough (SQLite, no Docker) for one user wasn't checked.
