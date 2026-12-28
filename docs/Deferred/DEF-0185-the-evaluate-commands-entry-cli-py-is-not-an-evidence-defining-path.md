# DEF-0185: cli.py, which feeds the evaluate command, is not an evidence-defining path

- Status: open
- Opened: 2026-12-06 (session 3f15befe; TASK-223; the limit AC7 (2) of its contract)
- Deferred by: decision agent (A41, A51), the decision that accepts TASK-223
- Decision group: A (adding a path to EVIDENCE_DEFINING_PATHS only widens; the CI EVALUATOR lists already cover src/aieos_bootstrap/**)
- Blocks v0.1: no (the CI step reports and passes and covers cli.py through src/aieos_bootstrap/**, and the governor's row 4 floor treats a change under src/ as touching it)
- Scheduled in: v0.2 or later (concept section 16): the answer for cli.py is wrong but has no effect: governor.py :69 and :690-:694 keep every path under src/ from automatic acceptance; due before that list is widened (master plan section 6 point (6) (f))

## What
src/aieos_bootstrap/cli.py is imported by no listed module, so TASK-223's closure leaves it out. Its evaluate command reads the CI data from standard input and the reviews file and passes them, with the recorder and the clock, to evaluate_command.evaluate. So evidence_comparison answers {weakens: false} for a change of cli.py alone, although such a change can change what an evaluation reads.

If this is not done: a change of how the evaluate command feeds the evaluation is not seen by evidence_comparison.

## Why deferred
TASK-223 closed DEF-0154, whose points are the import closure and the documents; cli.py is a caller, not an import of a listed module, and listing it needs its own reading of governor-spec :44.

## Resume when
At the next change of cli.py's evaluate command or of EVIDENCE_DEFINING_PATHS.

## Depends on
TASK-223; DEF-0154.

## Log
- 2026-12-06: opened (session 3f15befe), in the records commit of TASK-223.
- 2026-12-07 (session 3f15befe; decided by: decision agent (A41, A51), D-9191 C8, recorded in the records commit of TASK-230): closure finding of the scoping round of D-9191: the item was not taken as a clean-up closure. src/aieos_bootstrap/cli.py imports evaluate_command, execution, held_decision_record and launcher (cli.py:174-177); adding cli.py to the evidence-defining paths would bring 18 more modules into the list by their imports, so the change is not a small one and is withdrawn as a planned item (D-9191). Status and schedule unchanged.
- 2026-12-28 (session 4f6b121c; decided by: decision agent (A41, A51), D-11831): moved from M8 to v0.2 or later: the answer for cli.py is wrong but has no effect: governor.py :69 and :690-:694 keep every path under src/ from automatic acceptance; due before that list is widened. No new finding; the item stays open.
