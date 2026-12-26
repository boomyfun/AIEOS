# Session a8e50aac, stretch to D-11612 (UTC+7, 2026-12-26): M8, TASK-350, three verdict steps in the CI workflow

> - **Status:** working record, non-authoritative; text by the decision agent (D-11612) from the decision files, carried by the records commit; a claim, not evidence. The time in the file name keeps the order of the pages; it is not a clock time. Owner decisions are in `docs/pre-genesis/decision-matrix.md` (DM). Every D- decision below is decided by: decision agent (A41, A51), delegated, not an owner decision.

## What happened
- D-11597 to D-11599: the contract of TASK-350, its correction before any push, and the documents push to main.
- D-11601 to D-11605: the workflow commit under its own decision (DM A66), the test commit and two mends.
- D-11607 to D-11609: the first branch push, the stop after it, the same four trees committed again with the task line, and the push of the new branch; its CI judged the task and passed.
- D-11610 and D-11611: the acceptance (advisory; no human reviewed the change) and the landing on main; main's CI read, mismatches 0.
- D-11612: these records, and the form of the next task.

## Stops and slips
- D-11598: the push was held because one criterion of the contract could not be met under a rule of the CI.
- D-11600 and D-11606: two calls refused by the guard before they ran.
- D-11604: the push was held because the suite was red on the third commit.
- D-11608: the four commits lacked the task line, so a green run had judged nothing of the task. Neither the worker nor the decision agent had seen it; the check script of the CI read caught it.

## Next
The task that makes the CI workflow read path names unquoted and mends its collect step: its contract, then the workflow change as its own decision (DM A66). Then the revision of specifications 4 and 7 with the repair page. What D-11404 lists under NEXT 4 stays owed, and the memory index.
Full account: `docs/runs/TASK-350-acceptance.md` and `docs/tasks/TASK-350.yaml`.
