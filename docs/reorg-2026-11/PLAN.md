# Umbrella layout: the plan

Written 2026-11-15 by the architecture pass (`FABLE-PROMPT.md`). **Status: done, 2026-11-15.** Phase 1 (scripts find the root by looking) and phase 2 (the move) are both in, with their
results at the end. The table below is the old-to-new map for every dated record that keeps the old paths.

The goal is Zach's rule: each top-level folder holds several related ideas. The root goes from 13 tracked folders to 7.

## The target tree

| Now | After | Why it goes there |
|---|---|---|
| `head-v2/` | `builds/head-v2/` | a printed design (shelved 2026-11-07, kept whole) |
| `chassis-v1/` | `builds/chassis-v1/` | a printed design |
| `chassis-v2/` | `builds/chassis-v2/` | the Scorpion body designs |
| `twin/` | `builds/twin/` | Zach's call: the printed parts he's working on now. Moved whole, name kept |
| `archive/` | `builds/archive/` | his draft. Two of its three folders are old builds, and no live code imports it |
| `gauges/` | `sim/gauges/` | his draft: requirement tests that run in the simulator |
| `sim/mujoco/` | `sim/mujoco/` | unchanged |
| `oneclick/` | `sim/oneclick/` | all six `.bat` files run `gauges/tomorrow.py`. Not in his draft: say if they should stay at the root |
| `checks/` | `process/checks/` | Zach's call: `process/` is all of how the work is done |
| `docs/measure-sheets/` | `process/measure-sheets/` | the sheets the print gate asks him with |
| `docs/decisions.md` | `process/decisions.md` | the decision log |
| `docs/lessons/` | `process/lessons/` | |
| `docs/audit/` | `process/audit/` | |
| `docs/timeline/` | `process/timeline/` | the timeline page's data and template |
| `docs/photos/`, `docs/reorg-*/`, `docs/superpowers/` | unchanged | `docs/` keeps photos, reorg notes and plans |
| `research/` | unchanged | the tumble study, the paper, its data and harness |
| `reference/` | unchanged | Zach's call: third-party models stay at the top, where `THIRD_PARTY.md` points |
| `tools/` | unchanged | shared Python, the slicer and printer drivers, the leak scan |
| `site/` | unchanged | untracked output only, so it isn't in git's tree |

## What the inventory found

- **Paths are written in far more places than `tools/config.py`.**
  - 119 lines in the 295 tracked scripts find `tools/` by counting folders (`'..', 'tools'` or `'..', '..', 'tools'`).
    They come in 8 spellings.
  - 10 scripts set their own `ROOT` the same way.
  - Three live data files hold paths: `checks/registry.csv` (52 runner paths), `checks/measures/index.csv` (the six
    generator paths the print gate opens) and `tools/gallery/manifest.json` (60 page paths).
  - `launch.json` (5 of 7 servers), the six `.bat` files, three skills, four agents, `README.md`, `CLAUDE.md`,
    `THIRD_PARTY.md` and 7 `.gitignore` rules.
- **Six module names exist in more than one folder** (`build`, `concept`, `export`, `probe`, `snap`, `surrogate`). An
  import of one is settled by `sys.path` order, so that order must not change.
- **`twin/` can't be split by moving files.** Its four sim-side scripts import the part scripts, and two part scripts
  import them back.
- **`tools/stamp.py` keys its code stamps by repo path.** After the move, a resumed gauge run will refuse its old
  results file, and `--resume-anyway` is the way through. 11 stamped results files are on disk, and none is in use.
- **Outside the repo:** 28 of Claude's memory files and one bench note in `FPVTank_Control` name old paths. Memory gets
  one new entry holding the path map. The Control note is dated history and stays.
- **The head-v2 baseline holds today.** `build_all.py` and `regression.py` were both run on 2026-11-15 at the old paths
  (results under The proof).

## The order of work, and one change to it

The prompt put the move first and the root lookup second. This plan swaps them, because then the move commit touches
almost no Python.

**Phase 1: every script finds the repo root by looking, not counting. No file moves.**
- The 119 folder-counting lines become one identical line that walks up from the script until it finds
  `tools/config.py`:
  ```python
  import sys, pathlib; sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()) / 'tools'))
  ```
- `tools/config.py` gets a name for every folder another folder reaches into (`CHECKS`, `CHASSIS2`, `REFERENCE`,
  `RESEARCH`, `PROCESS` and so on). The 10 home-made `ROOT`s and the cross-folder joins use those names.
- Nothing else changes. The proof below runs before and after, at the old paths.

**Phase 2: the move.** `git mv` for each row of the table, then the path map applied to `config.py` (about 12 lines),
the three data files, `.gitignore`, `launch.json`, the `.bat` files, the skills and agents, `README.md`, `CLAUDE.md` and
`THIRD_PARTY.md`. It is one commit, and `git status` must show renames only.

**Phase 3:** a memory entry with the path map, and a status line here.

Dated records keep the paths they were written with: `decisions.md`, the lessons, old audits, `NOTES.md` history, the
predictions, the research data. The table above is their old-to-new map.

Before phase 2 starts:
- no other session is running in this checkout, and the tree is clean;
- every preview server is stopped. Windows won't rename a folder while a process holds a file in it;
- nothing is pushed until Zach says so.

## The proof

Each check is read before and after, and each zero has a control that must read nonzero.

| # | Check | Control |
|---|---|---|
| 1 | `build_all.py` rebuilds every STL, BREP and picture in `head-v2/out/` with the same bytes. STEP and 3MF files are left out of the byte comparison: they are written from those solids, and they differ between two runs of the same code | change one dimension in a scratch copy: the hashes differ |
| 2 | `regression.py` reproduces all 33 rows | its table carries a control column already |
| 3 | The six print-gate parts rebuild the same STLs, and `print_gate.gate(part)` gives the same verdict and reason letters. Called from Python, so nothing is written to `gate_log.csv` | `print_gate.py --control` plants 17 faults and each must block |
| 4 | Import map: for every script, each repo module it imports resolves to the same file as before | swap two `sys.path` lines in one scratch script: the map differs |
| 5 | `checks/audit.py` finds every runner path in the registry, and every `launch.json` folder and `.bat` path exists | plant one stale path: it is reported |
| 6 | A scan for old paths outside the dated records reads zero | plant one old path: it reads one |
| 7 | `git check-ignore` passes on every third-party file, `reference/downloads/` and the generator `print/` folders | a tracked file reads as not ignored; a `.pdf` planted in `reference/` reads as ignored |
| 8 | `tools/leakscan.py --staged` is clean on each commit, and `pytest tools/tests` passes | the scanner's own tests |

**Baseline, 2026-11-15, old paths:**
- Check 2: all 33 rows reproduce (9 min 20 s).
- Check 1: `build_all.py` ran in 177 s. Of 386 files in `head-v2/out/`, it rewrote 39 with the same bytes they had
  from the 2026-09-27 build (every STL and BREP). 16 changed: 13 STEP and 2 3MF files, and `post_reach.png`.
  - A second run of `fusion_step.py` changed its STEP again: the timestamp, and the order of the colour entries. So
    STEP and 3MF can't be compared by bytes.
  - `post_reach.png` differs from the September file but is the same on two runs today. The baseline is today's.
- Check 3: all five indexed parts read BLOCKED before the move, for reasons unrelated to it (open predictions).

## Guesses in this plan

Both were tested in phase 1 and are closed.
- The six twin generators write the same bytes on every run: yes. Two runs into a scratch folder gave 26 identical
  files, and the 19 STLs match the ones in the real `twin/out/print/`.
- The one-line root lookup keeps `sys.path` order: not by itself. See "What phase 1 turned up".

## Phase 1 results, 2026-11-15

132 Python files changed, about one line each. No file moved. The proof scripts are in `proof/`.

**What changed**
- 120 lines that found `tools/` by counting folders are now the walk-up line. (Four more than the inventory's search
  saw: three scripts spelled it `sys.path[:0] = [...]`, and one went through a `PROTO` variable.)
- `tools/config.py` names every folder another folder reaches into: `HEAD`, `GENERATOR`, `HEAD_CHECKS`, `CHASSIS1`,
  `CHASSIS2`, `RESEARCH`, `CHECKS`, `DECISIONS`, `TIMELINE`. 57 joins that spelled a folder's name now use those.
- Eight scripts that never imported `config` now do: `checks/audit.py`, `checks/print_gate.py`,
  `checks/backtests/blind.py`, `research/harness/run.py`, three in `research/tumble/` and `tools/timeline.py`.
- After the move, the only Python file phase 2 has to edit for paths is `tools/config.py`.

**What phase 1 turned up**
- **The import order hung on how a script spelled `tools/`.** `config.py` put `tools/`, the generator and `fixes/`
  ahead of everything only when its exact string wasn't on `sys.path` yet. A script that wrote `HERE/../tools` got
  `tools/` first; one that wrote the absolute path got it third. With the walk-up line every script would have fallen
  in the second group, and in `gauges/` and `twin/` that flips `import export` from `tools/export.py` to
  `gauges/export.py`. `config.py` now always moves its three folders to the front, which is what those scripts had.
- Five scripts put `gauges/` or `research/tumble/` on the path before importing `config`. They now insert them right
  beside their own folder (`sys.path.index(HERE)`), which gives the old order both when run and when imported.

**The checks, before and after**

| # | Check | Before | After | Control |
|---|---|---|---|---|
| 1 | `build_all.py`, `head-v2/out/` by sha256 | 386 files | 371 the same, 40 of them rewritten with identical bytes (every STL, BREP and picture). The 15 that differ are the STEP and 3MF files | the comparison flags those 15, which differ on every run |
| 2 | `regression.py` | all 33 rows | all 33 rows | the table's own control column |
| 3 | The six gate parts, built into a scratch folder | 26 files | 26 identical | two runs before the edits were identical too, so a difference would have meant something |
| 3 | Gate verdicts, read with `print_gate.gate()` | PASS, CGI, GI, FGI, GI, PASS | the same | `print_gate.py --control`: every planted fault blocked |
| 4 | Real imports: every guarded script loaded, and each repo module's file recorded (225 scripts) | | 0 modules from a different file, 0 no longer loaded; `config` newly loaded in 14 | pushing a script's own folder ahead of `tools/` flips `export` to `gauges/export.py` |
| 5 | `checks/audit.py` output | 70 lines | identical | `--control`: 7 of 7 planted faults flagged |
| 5 | Timeline page | built from the last commit | byte-identical | |
| 6 | Lines that climb out of their folder to reach another one | 156 in 126 files | 0 | the "before" count is the control |
| 8 | Unit tests (`python -m unittest discover -s tools/tests -t tools`) | 366 pass | 366 pass | |

Not run: the long gauge searches, the MuJoCo head model and `research/harness/run.py`. Check 4 loaded each of them
and their imports resolve as before, but none was run to the end.

## Phase 2 results, 2026-11-15

The move: 539 tracked files moved with `git mv`. Git pairs 537 of them as renames. Two tiny files, a `.bat` launcher and
the gate's `index.csv`, whose path edits are most of their text, show as a delete and an add. Then:
- `tools/config.py`: eight folder names. It is the only Python file whose code changed for paths.
- `proof/pathmap.py apply` rewrote 942 old paths in 203 live files: data (`registry.csv`, the gate's `measures/index.csv`,
  the gallery manifest), the skills and agents, `README.md`, `CLAUDE.md`, `THIRD_PARTY.md`, `launch.json`, the leak-scan
  allow list, and docstrings and help text. The dated records keep their old paths.
- By hand: four `.gitignore` rules; the `.bat` launchers (two folders up now, `sim\gauges	omorrow.py`); the adversary's
  future `checks/mutants/` folder; one test that spelled `'head-v2'` (it had started skipping); the README's layout table.
- `oneclick/` went file by file: Windows refused to rename the folder, and an empty `oneclick/` stays at the root until
  whatever holds it (an Explorer window?) lets go. It's empty and untracked, so `rmdir oneclick` then.

| # | Check | After the move | Control |
|---|---|---|---|
| 1 | `build_all.py`, `builds/head-v2/out/` | 371 files the same, 40 rewritten with identical bytes; the 15 STEP and 3MF differ, as on every run | as phase 1 |
| 2 | `regression.py` | all 33 rows reproduce | the table's own control column |
| 3 | The six gate parts, built into scratch | 20 STLs identical; the six view pages differ only in their help text (`builds/twin/...`) | |
| 3 | Gate verdicts | PASS, CGI, GI, FGI, GI, PASS, as before | `--control`: every planted fault blocked |
| 4 | Imports, all 287 scripts by lookup and 225 by real loading | 0 resolve to a different file; `sys.path` order the same once folder names are mapped | as phase 1 |
| 5 | Registry audit | identical once folder names are mapped (70 lines) | `--control`: 7 of 7 flagged |
| 5 | Timeline page; `launch.json` folders; `.bat` paths | page identical but for its help text; all 7 server folders and the launchers' script exist | |
| 6 | Old paths in live files (`proof/pathmap.py scan`) | 0 | a planted old path reads 1 |
| 7 | Ignore rules | all 20 third-party files and output folders ignored | a tracked file reads not ignored; a new file in `builds/twin/out/` reads ignored |
| 8 | Unit tests; leak scan | 366 pass, 0 skipped; leak scan of the staged move: 0 blocking | the scanner's own tests |

**Before resuming an old gauge run:** `tools/stamp.py` keys its stamps by repo path, so a run stamped before the move
refuses to resume. `--resume-anyway` is the way through; none was in use.

## Not in this pass

Renaming `twin/`, splitting it, moving the print pipeline (`k2.py`, `orca.py`) out of `tools/`, a Python package, the
`guess()`/`measured()` registry, the shared viewer, deleting dead code.
