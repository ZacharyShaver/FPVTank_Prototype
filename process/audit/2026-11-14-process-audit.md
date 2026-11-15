# Process audit, 2026-11-14: does the brain box work follow the paper?

Zach asked for a pass over the recent work: what *Checks That Can Fail* (`research/paper/`, v6) says about processes like
these, whether the prints follow it, and whether new faults change the process. Scope: the twin and brain box prints,
2026-11-08 to 11-14 (ledger L18 to L24), read against the paper and `checks/README.md`.

## What the paper says a print should go through

| # | The paper's idea | Where it says it |
|---|---|---|
| 1 | Every check ships with a negative control it must flag | section 2, "Finding" |
| 2 | Predictions are committed to version control before the test | section 3 |
| 3 | A check is judged by something outside it: a second agent, blind to the designer, writes the planted faults | Aim 1; "none was caught by the check itself" |
| 4 | Each escape becomes a planted fault and a check. A lesson alone doesn't stop a fault's kind; a lesson with a check does | section 2, "Escapes" |
| 5 | No change is accepted until its checks catch its planted faults and a person has reviewed it | section 7 |
| 6 | The bench is the arbiter, and it calibrates the model | Aim 2, H3 |
| 7 | Measure prevention apart from detection: faults designed per change, and the share caught before hardware | Aim 3 |

## What the recent prints did

| # | Followed? | Evidence |
|---|---|---|
| 1 | **Yes.** | Every twin check prints its controls (K38 to K44), and today's fix made the old lead window a control. |
| 2 | **No.** | Predictions were written for four prints, but only one file was ever committed, after its bench (afd0e59). Commits wait for Zach's word, so nothing is on record before a print. Today's file was written after the start. |
| 3 | **No.** | The adversary and gatekeeper agents have not run on any twin part. All of K38 to K44 read "unscored: never run against mutants". Every control was written by the designer of the part. |
| 4 | **Half.** | Each fault got a lesson in a skill. Two got a runnable check (L18: the print-noise screen; L23: the old window as a control). Two got a proposed check with no runner (K43, K45). L22 (screw holes) and L24 (warping) got none. |
| 5 | **Half.** | Zach reviews a 3D view and a guess list before each print. No gate report exists: `checks/README.md` itself said "Nothing gates a print yet". |
| 6 | **Yes.** | Every finding in L18 to L24 came from his bench or his hands, and each was logged with his words. |
| 7 | **No.** | Nothing counts faults per change for the twin. By hand: 7 findings in a week, 5 of them faults. None was caught by a check: 4 at the printer or the bench, and L23 in his hand. |

So the cheap half is in use (controls, predictions on disk, the ledger) and the half that makes a check trustworthy
is not (an outside judge, a commit before the test, a gate).

## The fault kind that keeps coming back

One kind has now recurred six times, each time with a lesson already written:

| When | What was drawn from something other than the real part | Cost |
|---|---|---|
| 09-27 (P03, set 2) | The pan servo, from datasheet sizes | a reprint |
| September | The camera posts, from a photo's lens offset | a reprint |
| 11-03 | The ESC bay, from the sim's 18 mm ESC (his is 24) | a loose bay |
| 11-09 (L18) | The ESP32 box, round "a typical board" | a part that holds nothing |
| 11-11 (L22) | Every M3 hole at 2.5 and 3.4, never tried on the K2 | "these holes most of the time dont fit" |
| 11-14 (L23) | The pack box's lead window, from a model with no leads | caught in his hand before printing |

The rule against it has been in CLAUDE.md since September and in `design-part` since 11-11. It kept failing for two reasons:

1. **A guess list hands Zach a judgment, not a job.** The 11-11 pack page listed "Lead ends: both open, 18 wide. Your model
   has no leads, so either end works", and the print was approved. Neither of us read it as a risk. Today's measurement
   sheet did the opposite: lettered arrows, one answer each, no deciding. It got eleven numbers in one message.
2. **The missing number wasn't wrong; the question was never asked.** No check can flag a lead that isn't in the model.
   This is the paper's own blind spot: its checks compare the model with itself. The measured part plays the role the
   bench plays for the simulator in H3.

## What changed today

- **A print gate** (`checks/print_gate.py`, K46), run by `tools/k2.py start`, which now refuses without it. Each part has a
  manifest of the numbers and facts it rests on, each with its source. A number the fit hangs on must be his caliper, his
  model, a tested fit or his word. For every real part it asks four questions whether or not the model shows them: its
  outline, where its leads leave, what stands proud, which way round it goes. It needs a photo looked at, predictions
  written, and a registered check. It fails closed, and its control plants 17 faults: all block.
- **It blocked a real case on its first run:** the pack box printing today rests on which corner the leads are on, read off
  a photo. Under the gate that print would have waited for Zach to look.
- **Measurement sheets** are how a blocked number gets measured (`design-part` 1.4; `print_gate.py PART --sheet` lists what
  to ask).
- **Would it have caught the six?** Five of them: any fit number sourced from a datasheet, a photo, a listing or a guess
  blocks (C), and the pack's leads block as a question nobody asked (D). It would not have caught the ESC bay, which was a
  sim number in a test print of the sim's own tub, printed on purpose.

## Still open

- **Predictions before the print, on record.** The paper commits them. Here that needs Zach's standing OK for a
  predictions-only commit before each start. Asked 2026-11-14.
- **An outside judge.** The gate's manifest is still written by the designer, who decides which rows the fit hangs on. The
  gate prints those calls for Zach to overrule. The adversary agent has not been run on the twin; the pack stack is the
  first candidate.
- **K43 and K45** are proposed with no runner. **L22** has no check: old generators keep their 2.5 holes until next
  printed, and now nothing but the gate's fastener rows would catch one.
- **L24** waits on the print in progress.
