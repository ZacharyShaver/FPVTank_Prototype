# Prompt for Fable: an architecture pass on FPVTank_Prototype

Drafted 2026-11-15. Paste everything below the rule into a new Fable session started in this repo.

---

You're doing an architecture pass on FPVTank_Prototype, the physical-design repo for Zach's Scorpion robot. It holds CAD
generators, fit checks, a MuJoCo sim with requirement gauges, research runs, and the print pipeline for his Creality K2
Pro. You reviewed this project once before (`docs/audit/2026-11-10-fable-review.md`). This pass starts from §6 of that
review, the code-quality list.

## Read first

1. `CLAUDE.md`: the rules. They bind you, the Checking rules and Working rules most of all.
2. `README.md`: the layout as documented before the draft move below.
3. `docs/reorg-2026-09/HANDOFF.md` and `MOVE-PLAN.md`: the last reorg and how it was proved (a byte-identical rebuild
   and the regression table). Hold this one to the same standard.
4. `docs/audit/2026-11-10-fable-review.md` §6 and `docs/audit/2026-11-14-process-audit.md`.
5. `tools/config.py`: meant to be the one file to edit when a path moves. It isn't. Over 100 scripts find `tools/` through
   `..` chains, `builds/checks/print_gate.py` takes its root as its parent folder, and `research/harness/run.py` and
   `research/tumble/*.py` reach into `../head-v2` and `../chassis-v2`.

## The goal

Zach's rule (2026-11-15): **each top-level folder should hold several related ideas.** Today the root has 14 folders, one
idea apiece: `head-v2`, `chassis-v1`, `chassis-v2`, `gauges`, `twin`, `checks`, `reference` and the rest. A few umbrella
folders would make the repo easier to find your way around, for him, for Claude and for anyone else who opens it (the
repo is public, and the project is heading for a pitch). In practice:
- Someone opening the repo sees within a minute where the parts he prints are, where the simulation is, where the
  research is, and where the process that gates a print is.
- Each umbrella has one plain idea, said in a line of `README.md`. Nothing at the top level is a single project.
- Every path is defined once, so a future move means editing one file.

Out of scope: the `guess()`/`measured()` registry, the shared 3D viewer, unit boundaries, code style, the dead
generator flags (§6, items 1–3 and 5–9). Propose them in the plan if they shape the layout. Don't do them.

## Zach's draft layout, 2026-11-15

He moved the folders by hand in Explorer, and the same day they were put back, because the move broke every script and
left third-party files unignored. The draft is still the direction he wants, so build the plan from it. Keep his
umbrellas unless you have a reason to change one, and give that reason when you do. Only what he names as fixed stays
fixed.

| Was | His draft | Known so far |
|---|---|---|
| `head-v2/` | `builds/head-v2/` | the camera head, shelved since 2026-11-07 (head off, pinhole camera in the nose) |
| `chassis-v1/`, `chassis-v2/` | `builds/chassis-v1/`, `builds/chassis-v2/` | |
| `archive/` | `builds/archive/` | |
| `checks/` | `builds/checks/` | the project-wide check library, the print gate, measurement manifests, predictions, gate log. He also made an empty `process/` |
| `reference/` | `builds/chassis-v2/reference/` | third-party models, read by chassis-v1, chassis-v2 and twin. Probably dropped there by accident |
| `gauges/` | `sim/gauges/` | |
| `twin/` | `sim/twin/` | holds the brain-box parts he's printing now (pack stack, screw pads, spring stack, Pi box) as well as sim-fit code |
| `sim/mujoco/`, `research/`, `tools/`, `docs/`, `site/`, `oneclick/` | unchanged | |

Open calls for Zach (bring at most three at once): what `process/` is for; whether `twin/` is a build or a sim, or should
be split; where `reference/` goes.

**State when this was written:** the tree is at the old paths and runs. `regression.py` reproduces all 33 rows (it takes
about 9 minutes, so run it in the background), and every third-party file is ignored. Other sessions' brain-box work is
uncommitted in the tree. Check `git status` and ask Zach to commit it first, so the move commit holds only renames.

## Constraints

- It's a prototype phase. Find failures, don't chase precision, and keep things light. Add no structure the project doesn't need yet.
- Windows 11, with `python` meaning 3.10 with cadquery. Zach, the agents and the `oneclick/*.bat` files all run scripts as
  `python path/to/script.py` from any folder, so they must keep working that way.
- The GitHub repo is public. Third-party files stay local and ignored (`THIRD_PARTY.md` and the block in `.gitignore`).
  `.gitignore` paths are anchored at the repo root, so every one has to move with its folder.
- His Fusion exports (`*/fusion/`, `chassis-v1/from_fusion/`) are the source of truth. Move them; never change them.
- Never delete a reversed decision or superseded work. Archive it or mark it superseded. Whether dead *code* may be
  deleted, with a git tag naming it, is Zach's call (your §6.3). Don't assume it.
- Don't rename the repo folder. Claude's memory is keyed by its path.
- Everything that names a path moves with that path: `tools/config.py`, the script-relative `sys.path` lines,
  `.gitignore`, `.claude/launch.json`, `.claude/skills/*/SKILL.md`, `.claude/agents/*.md`, `oneclick/*.bat`, `README.md`,
  `CLAUDE.md`, `tools/k2.py` (it runs the print gate by path), and `tools/leakscan_allow.txt`. Dated records keep the
  paths they were written with, because they are history: `docs/decisions.md`, `docs/lessons/`, old audits, the
  `NOTES.md` history. Write one old-to-new path map for them.
- Other sessions share this checkout. Before moving anything, check `list_sessions` and the file modification times.
  Don't move files under a live session.
- A print is usually running. Don't touch the printer. Run only the read-only `tools/k2.py` commands.
- Commit only when Zach says so. Never push.

## How to work

**Phase 0, no moves.** Take an inventory. For each top-level folder, record what it is, who reads it (grep), its size, and
whether it is tracked or regenerable. Write `docs/reorg-2026-11/PLAN.md` with:
- the target tree;
- one line on why each folder goes where it does;
- the old-to-new path map;
- how a script will find the repo root without `..` chains, so the next move edits one file;
- the proof below.

Show the old and new trees side by side. Bring Zach at most three calls, then stop until he OKs the plan.

**Phase 1, the move.** Use `git mv` only, plus the path edits, in one commit of pure renames and path fixes. No behaviour
changes. `git status` must show renames (R), not deletions plus untracked files (D and ??).

**Phase 2, separate commits, only on his OK:** root resolution, for example `tools/config.py` found by walking up from
the script, so `sys.path` lines stop counting folders.

## The proof

Under `CLAUDE.md`, every zero needs a negative control. Run each check on the baseline and again after the move:

1. `build_all.py` regenerates the head-v2 hand-off byte for byte, ignoring the timestamps inside the STEP and 3MF.
2. `regression.py` reproduces its table.
3. The print gate gives the same verdict, with the same reason letters, for every part in `measures/index.csv`. Call
   `print_gate.gate(part)` from Python: the command line appends a row to `checks/gate_log.csv` on every run, even
   `--help`, and that log is Zach's record. `tools/k2.py` must find the gate at its new path. Check only that the path
   resolves, and start no print.
4. Every module imports: a smoke import of each script.
5. Every `launch.json` server folder and every path in `oneclick/*.bat` exists.
6. A scan for old paths outside the history files reads zero. It reads nonzero when you plant one stale path (the control).
7. `git check-ignore` passes on every third-party file, on `reference/downloads/` and on the generator `print/` folders.
   A `.pdf` you plant in the new reference folder is also ignored (the control).
8. `python tools/leakscan.py --staged` is clean on the move commit. The hook isn't enabled in this clone
   (`core.hooksPath` is unset), so run it by hand.

Report a table with these columns: check, baseline, after, control.

## Talking to Zach

Talk to him in the second person. Be brief and lead with the finding. He's a software engineer of many years, so
architecture terms are fine. Prefer pictures to prose.
