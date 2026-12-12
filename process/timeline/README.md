# The timeline page

One page with every published graphic a click away, and the project's decisions, workflow changes and findings in date
order (Zach, 2026-11-14). It is the artifact "Scorpion Timeline": https://claude.ai/artifact/LPsW6UyToZVUL6UU4DTC5B

```
python tools/timeline.py      # writes process/timeline/out/timeline.html
```

Then republish that file with the Artifact tool, passing the URL above as `url`, so the link stays the same.

| Source | What it gives | When to touch it |
|---|---|---|
| `graphics.csv` | every published page: date, title, url, area, kind, one line on what it shows | add a row when a page is published; change the date when it's republished |
| `photos.csv`, `photos/` | the robots so far, oldest first, as a photo strip at the top (2026-12-11); pictures about 900 px | add a row for each new robot |
| `workflow.csv` | each change to how the work is done: date, change, why, where it's written | add a row when a skill, CLAUDE.md or the check library changes |
| `process/decisions.md` | every `## date: title` entry, readable in place | nothing: it's read as it is |
| `research/data/iterations*.csv` | the findings (P and L rows) | nothing |

Areas are assigned by keyword in `tools/timeline.py` (`AREAS`); nothing before 2026-11-03 is filed under the brain box.

Prints: `python tools/print_history.py` pulls the K2's job history into `prints.csv` (read-only; only the robot's prints), keeping
every result already written. Write a print's result in its row when the bench reports it, then rebuild.
