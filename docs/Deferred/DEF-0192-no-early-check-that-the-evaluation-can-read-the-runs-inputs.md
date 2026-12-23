# DEF-0192: No check before a launch that the evaluation can read the run's inputs

- Status: done
- Opened: 2026-12-07 (../History/2026-12/2026-12-07-2355-m8-fourth-real-run-ended-with-no-evaluation-3f15befe.md)
- Deferred by: decision agent (A41, A51), D-9357
- Decision group: A
- Blocks v0.1: no (a safeguard; the open real-run criterion is carried by master-plan.md section 7)
- Scheduled in: M8, before a further real run is prepared

## What
Two inputs of `aieos evaluate` are first checked when the evaluation runs, after the contracts, the paid launches, the task-branch CI and the reviews:

1. A traced document of a contract needs a version that the intent mapper can read from a decision-matrix row (src/aieos_bootstrap/intent_map.py: for an F row, "`path`, revision N" before "SHA-256 value"). Rows F126 to F129, written for the third and fourth runs, have the path with no "revision N", so no document they name has a readable version. The rows are not edited; a correction is a new row by its own decision.
2. The task-branch CI must be saved as run-<id>-<attempt>.api.json, .view.json and .log (the second run record's A7; src/aieos_bootstrap/evaluation_intake.py).

Wanted: before any launch of a run, the planned traced documents are mapped with the mapper's own function against the decision matrix of the base commit; and the saved CI data is read with the intake's own function when it is saved, not at the evaluation. Whether `aieos run` or the approval should itself refuse a traced document with no readable version is a question for the design of that task.

## Why deferred
Found when the fourth real run's evaluation refused (docs/runs/fourth-real-run-result.md R8 to R10).

## Resume when
Before a further real run is prepared.

## Depends on
Nothing.

## Log
- 2026-12-07: opened.
- 2026-12-07: D-9362 approved the plan. Part 1 becomes a refusal of `aieos run --trace` (specification 7 revision 23, then a self-build task). Part 2 stays a procedure: the pre-run record of a further run orders each task branch's CI saved in the form of the second record's A7 and read with evaluation_intake.read_ci_data right after the CI read, before any review; and a run contract not made by `aieos run --trace`, if there is one, has its intent_versions mapped with intent_map.map_intent_versions on the decision matrix of its base commit before its approval.
- 2026-12-07 (TASK-239, acceptance D-9376; docs/runs/TASK-239-acceptance.md): Part 1 is built: `aieos run --trace` makes no contract when the decision matrix of the base commit gives the traced files no version. Specification 7 revision 23 still says "not built at this revision"; its next revision states that TASK-239 built it. Status stays open for Part 2, the procedure of a further real run.
- 2026-12-22 (session a8e50aac; roadmap T5; decided by: decision agent (A41, A51), D-11251 and D-11252): Part 2 is not yet carried out, since no further real run has been prepared since D-9362. It is carried by the pre-run record of the next real run (roadmap T6), which orders the procedure of the line of D-9362 above; the decision that approves that record checks this. Status and Blocks are unchanged.
- 2026-12-23 (session a8e50aac; decided by: decision agent (A41, A51), D-11374 (10), recorded under D-11386): done. Part 1 was built by TASK-239. Part 2 was carried out for the seventh real run: both contracts were made by `aieos run --trace`, and each branch's CI was saved and read before any review (docs/runs/seventh-real-run-pre-run-record.md :16 and :123; docs/runs/seventh-real-run-result.md R16). What specification 7 still says about part 1 is corrected with its revision 39, under its own decision.
